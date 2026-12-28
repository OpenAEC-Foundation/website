"""Deel I, plaat 40: kleine vensters, omlijstingen en ronde ramen, met een doorsnede en een plattegrond."""
from i_10_kelder import *
from snede import diamantblok
from klei import Klei


# ---- Randen, koorden en ronde ramen ----
def nokkop(g, v, p, q, uit, hoog, mat=N):
    """Een diamantkop met een nok op een naar onderen smaller vlak; v = linksboven, rechtsboven, rechtsonder, linksonder en p-q is de nok."""
    a, b, c, d = v; vlakken = []
    for (x0, y0), (x1, y1), top in ((d, c, [q]), (c, b, [p, q]), (b, a, [p]), (a, d, [q, p])):
        l = math.hypot(x1-x0, y1-y0); ux, uz = (x1-x0)/l, (y0-y1)/l; op = [((x-x0)*ux+(y0-y)*uz, -(x-x0)*uz+(y0-y)*ux) for x, y in top]; h = sum(z for _, z in op)/len(op)
        vlakken.append({'g': [[mat, 0, round(-uit, 2), round(1-uit, 2), [0, 0, round(l, 2), 0, *[round(w, 2) for k in op for w in k]], round(-hoog/h, 4), 0, 1]], 'm': [round(ux, 5), 0, round(-uz, 5), round(x0, 2), 0, 1, 0, 0, round(uz, 5), 0, round(ux, 5), round(g.H-y0, 2)]})
    g.b.d.append({'g': vlakken})


def rand_(g, v, leden_, uit=0, binnen=1, mat=N, zak=2):
    """Een gesloten lijst om een vak; de leden gaan naar binnen, of met binnen=0 naar buiten."""
    q = g.vorm(v).exterior; p = list(q.coords)[:-1]; g.lijst(p[::-1] if q.is_ccw == bool(binnen) else p, leden_, uit, 1, mat, zak)


def treden_(g, p, stappen, mat=N, onder=None):
    """Een rand in platte lagen langs een veld met scherpe punten: stappen = [(breedte vanaf de rand, voorvlak), ...]; de lagen volgen de rand tot in de punt."""
    d = 0
    for e, u in stappen:
        r = p.buffer(-d, join_style=2, mitre_limit=8).difference(p.buffer(-e, join_style=2, mitre_limit=8)); d = e
        for q in delen(r): q.area > .5 and g.vlak(q.simplify(.03), u, 1 if onder is None else u-onder, mat)


def oren(c, w, y0, y1, dx, dy, bx, by, by1=None, dy1=None):
    """De omtrek van een lijst met oren: buitenmaat w aan weerszijden van c; tussen de oren springt de zijkant dx en de boven- en onderkant dy terug.
    `bx` en `by` zijn de breedte en hoogte van een oor."""
    by1 = by if by1 is None else by1; dy1 = dy if dy1 is None else dy1
    l = [(c, y0+dy), (c-w+bx, y0+dy), (c-w+bx, y0), (c-w, y0), (c-w, y0+by), (c-w+dx, y0+by), (c-w+dx, y1-by1), (c-w, y1-by1), (c-w, y1), (c-w+bx, y1), (c-w+bx, y1-dy1), (c, y1-dy1)]
    return [q for i, q in enumerate(l+[(2*c-x, y) for x, y in l[::-1]][1:-1]) if not i or q != (l+[(2*c-x, y) for x, y in l[::-1]][1:-1])[i-1]]


def touw(g, weg, r, steek, uit, mat=N):
    """Een gedraaid koord langs een pad."""
    def maak():
        l = LineString(g.weg(weg)); n = max(1, round(l.length/steek)); d = l.length/n
        for i in range(n): p, q = [l.interpolate(max(0, (i+.5)*d+e)) for e in (-.3, .3)]; bol(g, (p.x+q.x)/2, (p.y+q.y)/2, d*.58, r*1.25, r*1.25, richting((p.x, p.y), (q.x, q.y))+48, r*.9, uit, mat=mat)
    g.samen(maak)


def parels(g, weg, steek, r, uit, lang=.32, mat=N, eind=1):
    """Langwerpige kralen met schijfjes ertussen, langs een pad; elk recht stuk krijgt een heel aantal kralen."""
    def maak():
        p = g.weg(weg); stukken = [LineString(p)] if len(p) > 12 else [LineString(v) for v in zip(p, p[1:])]
        for l in stukken:
            n = max(1, round(l.length/steek)); d = l.length/n
            for i in range(n+eind):
                for t, a, w in (((i+.5)*d, d*lang, 1), (i*d-r*.55, r*.42, .92), (i*d+r*.55, r*.42, .92)):
                    if not -.01 <= t <= l.length+.01: continue
                    u, v = l.interpolate(max(0, t-.3)), l.interpolate(min(l.length, t+.3)); bol(g, (u.x+v.x)/2, (u.y+v.y)/2, r*w, a, a, richting((u.x, u.y), (v.x, v.y)), r*.9, uit, mat=mat)
    g.samen(maak)


def rondgaand(cx, cy, r, ry=None, stap=6): return cirkelboog(cx, cy, r, 360, 0, ry, stap=stap)[:-1]


def kring(g, cx, cy, r, leden_, uit=0, mat=N, zak=2): g.lijst(rondgaand(cx, cy, r), leden_, uit, 1, mat, zak)


def hoepel(g, cx, cy, r0, r1, uit=0, dik=2., mat=STAAL): staven(g, Point(cx, cy).buffer(r1, quad_segs=14).difference(Point(cx, cy).buffer(r0, quad_segs=14)), uit, dik, mat)


def wig(cx, cy, r0, r1, a, b0, b1=None):
    """Een steen in een kring: hoek a (0 is omhoog, met de klok mee), b0 en b1 zijn de halve breedten binnen en buiten."""
    b1 = b0 if b1 is None else b1; t = math.radians(a); X = lambda u, v: (cx+u*math.cos(t)+v*math.sin(t), cy+u*math.sin(t)-v*math.cos(t)); return [X(-b0, r0), X(-b1, r1), X(b1, r1), X(b0, r0)]


def ruit(g, v, uit=-12, hout=0, mat=HOUT):
    """Een glasruit in een opening, met een raamhout van `hout` breed."""
    q = g.vorm(v); g.vlak(q, uit-(2 if hout else 0), 14, GLAS)
    if hout: [g.vlak(d, uit, 16, mat) for d in delen(q.difference(q.buffer(-hout, join_style=2)))]


def rondom(g, cx, cy, graden, doe):
    """Teken iets en draai het in het gevelvlak om (cx, cy), met de klok mee."""
    i = len(g.b.d); doe(); d = g.b.d[i:]; del g.b.d[i:]; a = math.radians(graden); c, s_, z = math.cos(a), math.sin(a), g.H-cy; g.b.d.append({'g': d, 'm': [round(v, 5) for v in (c, 0, s_, cx-c*cx-s_*z, 0, 1, 0, 0, -s_, 0, c, z+s_*cx-c*z)]})


def rondkap(g, x0, x1, y, top, binnen, sima, uit, veld=0, mat=N, diep=14):
    """Een segmentvormig fronton op een kroonlijst: `binnen` zijn de leden onder de sima, x0, x1 en `top` horen bij de lijn daaronder; de voet van de leden loopt in de kroonlijst weg."""
    cx, h, f = (x0+x1)/2, (x1-x0)/2, y-top; R = (h*h+f*f)/2/f; a = math.degrees(math.asin(h/R)); p = cirkelboog(cx, top+R, R, 90+a, 90-a, stap=4); q = leden(binnen); L, W = q[-1]
    g.lijst(p, [(u-L, w) for u, w in q], uit, 0, mat, 3); g.lijst(p, leden(sima, W), uit, 2, mat, 3); g.vlak(Polygon([*p, (x1, y+9), (x0, y+9)]).buffer(1-L, join_style=2).intersection(box(x0, 0, x1, y+.4)), veld, diep, mat)


def stut(g, x0, x1, vorm_, terug_=1, mat=N):
    """Een blok met een eigen zijaanzicht: `vorm_` = [(uitsprong, y), ...] van boven naar beneden."""
    q = [(-u, g.H-y) for u, y in vorm_]; g.zet(mat, 1, round(x0, 2), round(x1, 2), rond(Polygon([*q, (terug_, q[-1][1]), (terug_, q[0][1])]).buffer(0)))


def wigsteen(g, xb, xo, vorm_, terug_=12, mat=N):
    """Een sluitsteen die naar onderen smaller wordt: `xb` en `xo` zijn de linker- en rechterkant boven en onder, `vorm_` is het zijaanzicht."""
    q = [(-u, g.H-y) for u, y in vorm_]; z1, z0 = q[0][1], q[-1][1]; k = [(xb[i]-xo[i])/(z1-z0) for i in (0, 1)]; g.zet(mat, 1, round(xo[0]-k[0]*z0, 3), round(xo[1]-k[1]*z0, 3), rond(Polygon([*q, (terug_, z0), (terug_, z1)]).buffer(0)), round(k[0], 5), round(k[1], 5), 1)


def schubben_(g, x0, x1, y0, y1, nx, ny, uit, u1=None, mat=N):
    """Een veld met schubben op een vlak dat van `uit` boven naar `u1` onder loopt."""
    def maak():
        w, h = (x1-x0)/nx, (y1-y0)/ny; u = lambda y: uit+((u1 if u1 is not None else uit)-uit)*(y-y0)/(y1-y0)
        for j in range(ny):
            for i in range(nx+(j % 2)):
                x = x0+w*(i+(.5 if j % 2 == 0 else 0)); half = j % 2 and i in (0, nx); y = y0+h*(j+.45)
                bol(g, x+(w*.24 if i == 0 else -w*.24) if half else x, y, w*(.24 if half else .46), h*.3, h*.85, 180, 1.5, u(y), .35, mat)
    g.samen(maak)


# ---- Beeldhouwwerk ----
def loofblad(g, weg, n, b, uit=0, kant=0, mat=N, hoog=2.6, top=1, smal=.45):
    """Een acanthusblad langs een gebogen nerf: n lobben per zijde (kant 1 rechts, -1 links, 0 beide), naar de top kleiner."""
    def maak():
        p = LineString(g.weg(weg)); L = p.length; steel(g, list(p.coords), b*.07+.4, .4, uit+hoog*.35, 1.2, mat)
        for i in range(n):
            t = (i+.35)/n; a, e = (p.interpolate(max(0, min(1, t+d)), normalized=True) for d in (-.03, .03)); k = richting((a.x, a.y), (e.x, e.y)); l = b*(1-(1-smal)*t)*(.82+.18*math.sin(math.pi*min(1, t*1.6)))
            for s_ in ((-1, 1) if not kant else (kant,)): bloemblad(g, (a.x+e.x)/2, (a.y+e.y)/2, l, L/n*1.12, k+s_*(58-24*t), hoog, uit, .45, mat, .62)
        if top: a, e = (p.interpolate(v, normalized=True) for v in (.8, 1)); bloemblad(g, a.x, a.y, L*.2+b*.55*smal, L/n*1.05, richting((a.x, a.y), (e.x, e.y)), hoog*1.1, uit, .5, mat, .62)
    g.samen(maak)


def staafkoord(g, weg, steek, r, uit, mat=N):
    """Een rand van ronde staafjes met telkens een stuk gedraaid koord ertussen."""
    def maak():
        p = g.weg(weg); stukken = [LineString(p)] if len(p) > 14 else [LineString(v) for v in zip(p, p[1:])]
        for l in stukken:
            n = max(1, round(l.length/steek)); d = l.length/n
            for i in range(n):
                P = lambda t: l.interpolate(max(0, min(l.length, (i+t)*d))).coords[0]; q = [P(.2+.6*j/6) for j in range(7)]; k = r/d*.9; q = [P(t) for t in [.2+k+(.6-2*k)*j/4 for j in range(5)]]; steel(g, q, r, r, uit, .85, mat); [bol(g, *e, r, r, r, hoog=r*.85, uit=uit, mat=mat) for e in (q[0], q[-1])]
                for t in (-.13, -.045, .045, .13):
                    if i == 0 and t < 0 and len(stukken) > 1: continue
                    a, e = P(t-.02), P(t+.02); a, e = (a, e) if a != e else (P(t), P(t+.05)); bol(g, (a[0]+e[0])/2, (a[1]+e[1])/2, d*.05, r*1.25, r*1.25, richting(a, e)+40, r*.8, uit, mat=mat)
    g.samen(maak)


def dolfijn(g, uit):
    """Een geschubde dolfijn met de kop naar links, een bladkraag en de staart in een krul (fig. 3)."""
    v = vloei([(613, 116.5), (624, 112.5), (640, 118), (658, 127), (680, 133.6), (700, 135.4), (715, 129), (720.6, 118), (714, 108.6), (705, 108.4), (700.6, 114), (704, 118.6), (708, 116.4)], 5)
    r_ = (7.2, 9, 9.6, 10.4, 9.8, 8.2, 6.2, 4.6, 3.7, 3.1, 2.5, 1.9, 1.2); R = lambda i: r_[min(12, i//5)]+(r_[min(12, i//5+1)]-r_[min(12, i//5)])*(i % 5)/5
    for i in range(0, len(v)-1, 5): q = v[i:i+6]; steel(g, q, R(i), R(min(len(v)-1, i+5)), uit, .62, N)
    for i in range(17, 40):
        a = richting(v[i], v[i+1]); r = R(i)
        for o in ((-.1, .3, .7) if i % 2 else (.1, .5, .88)): w = math.radians(a+90); bol(g, v[i][0]+math.sin(w)*o*r, v[i][1]-math.cos(w)*o*r, r*.21, 2.6, 1.1, a-90, 1.2, uit+r*.62*math.sqrt(max(0, 1-o*o))-.5, .3)
    bloemblad(g, 616, 117, 23, 7, 272, 4.6, uit+1, .5); bloemblad(g, 619, 124, 21, 4.4, 266, 3, uit, .7); bol(g, 595.6, 114.6, 2.4, 3, hoog=3, uit=uit+1); bol(g, 619.6, 117.6, 2.7, 2.7, hoog=2, uit=uit+4.6); bol(g, 619.6, 117.6, 1.5, 1.5, hoog=2, uit=uit+5.6)
    loofblad(g, '622,108 B634,108,644,113,660,124', 5, 9, uit+5.2, 1, hoog=2.2); loofblad(g, '628,120 B636,120,643,122,652,130', 3, 8, uit+4.8, 1, hoog=2); loofblad(g, '640,126 B644,131,646,137,645.6,143.6', 3, 7, uit+1, 0, hoog=2.4)
    steel(g, '640,106.6 B648,111,656,114.6,660,113.6', 1.8, 1.4, uit+2, 1.2); krul(g, 660.4, 109.4, 4.2, -1, 270, 1.15, .3, uit=uit+2); loofblad(g, '668,126 B670,118,676,112,686,109', 4, 8, uit+2.4, 0, hoog=2.4); loofblad(g, '680,127 B688,125,694,117,693,107', 4, 7.4, uit+2.4, 0, hoog=2.4)


def onderrank(g, uit):
    """De linkerhelft van de rank onder fig. 3."""
    steel(g, '736,331 B733,344,722,349,708,349', 2.6, 3.4, uit, 1); steel(g, '708,349 B690,348,672,341,652,334.4', 3.4, 1.4, uit, 1); krul(g, 727.4, 325, 9.4, -1, 70, 1.4, .26, uit=uit)
    k = Klei((632, 313.4, 722, 352), .5)
    for rib, lobben in (([(710, 346), (697, 338), (685, 324)], ((0, 719, 339), (.12, 714, 331), (.3, 707, 325.6), (.52, 698.6, 321.6), (.74, 690, 319.4), (.86, 683, 320.6), (.62, 681.6, 328), (.4, 683.6, 335), (.2, 690, 342.4))), ([(684, 343), (668, 332), (650, 318)], ((0, 685, 334), (.14, 682, 326), (.32, 677, 319.6), (.52, 668, 315.4), (.74, 658, 314.6), (.88, 649, 315.6), (.72, 646.6, 322), (.5, 650.6, 328.6), (.28, 659, 335.6), (.1, 672, 342))), ([(656, 336), (648, 336), (639, 338)], ((.1, 650, 331), (.4, 642, 330.6), (.7, 636, 335), (.8, 635.6, 341), (.5, 640, 347.6), (.2, 648, 344)))):
        l = LineString(rib); vlees = Polygon([rib[0], *[(p.x*.3+x*.7, p.y*.3+y*.7) for v, x, y in lobben for p in [l.interpolate(v, normalized=True)]]]).buffer(1.6); [k.vorm(d, 2.6, 1.6) for d in delen(vlees)]
        for v, x, y in lobben: p = l.interpolate(v, normalized=True); k.blad([(p.x, p.y), ((p.x*1.1+x*.9)/2, (p.y*1.1+y*.9)/2-.6), (x, y)], 8, 5.8, 0, 1.1).bol(p.x*.12+x*.88, p.y*.12+y*.88, 2.9, 2.9, 4.4)
        k.streng(rib, 2.6, 5.8, 0, .9)
    k.klaar(g, uit, N, .4)
    steel(g, '638,336.6 622,336.4 B614,337,612.6,346,617.4,347.4 B621.4,347.4,621.6,342.6,618.4,342.4', 1.2, .8, uit, 1.2); steel(g, '633,326.8 B615,327,603.6,334,603.4,343.6 B604,357,622.6,357.6,625,346 B625.4,342,624,339,621,336.8', 1.5, 1.2, uit, 1.3); bol(g, 618.4, 344.4, 1.4, 1.4, hoog=1.6, uit=uit)
    steel(g, '733,317 B737,316,741,320,742,325', 1.8, 1.4, uit, 1.3)


def krulrand(g, c, y0, y1, w, uit, dik=1.5, mat=N, hart=1):
    """Een hangende krulrand onder een venster: van een krul aan het einde (halve breedte w) in een S naar twee krullen in het midden."""
    h = y1-y0; r = h*.22; q = h*.27
    def maak():
        steel(g, [*voluut(c-w+r, y0+r, r, -1, 90, 1.1, 22, .24)[::-1], *pad(f'{c-w+r},{y0} B{c-w*.62},{y0+h*.05},{c-w*.5},{y0+h*.82},{c-q*1.1},{y0+h*.8}')[1:], *voluut(c-q*1.12, y0+h*.8-q, q, -1, 270, 1.2, 26, .24)], dik, dik*.7, uit, 1.3, mat)
    beide(g, c, maak)
    if hart: [bloemblad(g, c, y0+h*.62, h*.4, h*.16, a, h*.1, uit+.4, .8, mat) for a in (180, 152, 208)]


krul_r, bloemblad_r, loofblad_r, bloem_r, acanthus_r, palmet_r, masker_r, slinger_r, rankwerk_r = map(rijker, (krul, bloemblad, loofblad, bloem, acanthus, palmet, masker_, slinger, rankwerk)); rand_r = rijker(rand_, 2)


def fig_1_6(g):
    # 1: rechthoekige omlijsting met oren; links blokjes en een koord, rechts een gedraaid koord in de groef.
    c = 175.5; P = Polygon(oren(c, 109, 102.6, 272.8, 6.6, 4.2, 33.5, 32)); O = box(101, 135, 251, 241); g.vlak(P, 0, 14, N, [O]); groef = box(89.4, 124, 262, 252).difference(box(95.4, 130, 256, 246)).intersection(box(0, 0, c, 900)); g.vlak(P.buffer(-9.8, join_style=2).difference(groef), 3, 1, N, [O]); o = lambda d, k: [(x, y) for x, y in list(P.buffer(-d, join_style=2).exterior.coords)[:-1] if (x < c if k < 0 else x > c)]
    P0 = oren(c, 109, 102.6, 272.8, 6.6, 4.2, 33.5, 32); L = P0[:12]; R = [(2*c-x, y) for x, y in L]; g.lijst(L, 'r3.4+3.4 r1-1.2 r4.6-1.6 r.8+2.4', 0, 0, N, 1); g.lijst(R[::-1], 'r3.4+3.4 r1-1.2 r4.6-1.6 r.8+2.4', 0, 0, N, 1)
    d6 = P.buffer(-6.7, join_style=2).exterior; q = [p for p in list(d6.coords)[:-1]]; q = q if not d6.is_ccw else q[::-1]; rechts = sorted([p for p in q if p[0] > c], key=lambda p: math.atan2(p[0]-c, p[1]-187.7)); rechts = [(c, rechts[0][1])]+rechts+[(c, rechts[-1][1])]; rijker(touw)(g, rechts, 2.2, 5.2, 1.4)
    for i in range(7): [g.vlak((92+12.4*i, y, 98.4+12.4*i, y+4), 4.4, 1) for y in (125, 247)]
    for i in range(9): g.vlak((90.4, 131.6+12.6*i, 94.6, 138+12.6*i), 4.4, 1)
    rijker(touw)(g, [(c, 133), (99, 133), (99, 243), (c, 243)], 1.8, 4.2, 3); g.lijst([(c, 135), (251, 135), (251, 241), (c, 241)], 'r1.4+2 r2.6-1', 3, 0); ruit(g, O, -8, 4)

    # 2: rond venster in een vierkante lijst met bladeren in de hoeken en krullen op de vier zijden.
    cx, cy = 439.5, 197.5; rnd = Point(cx, cy).buffer(50, quad_segs=16); g.vlak((357, 115, 522, 280), 2, 14, N, [rnd]); rand_(g, (357, 115, 522, 280), 'r5+1', 2); rand_(g, (362.6, 120.6, 516.4, 274.4), 'r2.4+3 r1.4-1 h3.4-2.4 r1.6-1 r2', 2); kring(g, cx, cy, 50, 'r1.4+7 r8-3.4 r1.4+3 k3.2+2.4 r1.2 r1-1 r5.4-1.4 k2-2', 2, zak=1); ruit(g, rnd, -9, 3.4)
    for i in range(44): g.vlak(Polygon([*cirkelboog(cx, cy, 52, 360*i/44, 360*i/44+5, stap=2.5), *cirkelboog(cx, cy, 58.6, 360*i/44+5, 360*i/44, stap=2.5)]), 8, 1)
    def zij():
        def half(): steel(g, [*pad('413,115.6 B424,112,428,105,440,106')[:-1], (438, 106)], 1.4, 1.6, 3, 1.3); krul(g, 433.4, 112, 4.4, 1, 90, 1.2, .3, uit=3); bloemblad(g, 428, 113.6, 13, 3.6, 262, 2.4, 3, .8)
        beide(g, cx, half); bloemblad(g, cx, 112, 9, 4, 0, 3, 4, .3)
    def hoek_():
        for a, l, w in ((-45, 31, 9), (-24, 27, 7), (-66, 27, 7)): bloemblad(g, 388, 146, l, w, a, 3.6, 4, .6)
        for q in ((388, 144, 390.6, 119.6, 1), (386, 146, 361.6, 148.6, -1)): bloemblad(g, q[0], q[1], math.dist(q[:2], q[2:4]), 6.4, richting(q[:2], q[2:4]), 3.6, 4.4, .8)
        steel(g, '388,146 B391,138,400,134,412,134', 2.6, .8, 5, 1.2); steel(g, '388,146 B380,149,376,158,376,170', 2.6, .8, 5, 1.2); krul(g, 394.4, 139.4, 4.4, 1, 180, 1.3, .32, uit=6); krul(g, 381.4, 152.4, 4.4, -1, 270, 1.3, .32, uit=6); [bloemblad(g, 388, 146, 11, 4, a, 3, 5, .6) for a in (118, 135, 152)]; bol(g, 388, 146, 3.6, 3.6, hoog=4.6, uit=5)
    for i in range(4): rondom(g, cx, cy, 90*i, zij); rondom(g, cx, cy, 90*i, hoek_)

    # 3: groot liggend venster met parelranden, dolfijnen en een vaas erboven en een rank eronder.
    c = 748.5; P = Polygon(oren(c, 160, 128.4, 327, 14.8, 15.4, 52, 52, dy1=14)); stad = lambda w, h, rx, n=6: [*cirkelboog(c-w+rx, 228.5, rx, 270, 90, h, stap=n), *cirkelboog(c+w-rx, 228.5, rx, 90, -90, h, stap=n)]; O = Polygon(stad(109, 47.5, 50)); band = oren(c, 151.5, 138, 319, 14.4, 13.4, 32, 32); bl = LineString([*band, band[0]]); ov = stad(120, 59, 55)
    bl2 = LineString([*ov, ov[0]]); groef = unary_union([bl.buffer(3.1, join_style=2), bl2.buffer(3.1)]); g.vlak(P, 1, 14, N, [O]); g.vlak(P.difference(groef), 4.4, 1, N, [O]); [rijker(staafkoord)(g, q, 23, 2.5, .8) for q in ([*band, band[0]], [*ov, ov[0]])]; ruit(g, O, -8, 4)
    beide(g, c, lambda: dolfijn(g, 0)); g.vlak((c-15, 137, c+15, 144), 7, 1); g.draai(c, 138, 10, 'r1.4+2 h5-3 r1.4+1 k7+12 r1 r5.4+1 r1-1 k3-6 h7-7 r1.4+4 k3 r1.4-2 k4-4', 4); [bol(g, c-12+6*i, 121, 2.2, 2.2, hoog=2, uit=4+21*math.sqrt(1-((i-2)*6/21)**2)) for i in range(5)]
    beide(g, c, lambda: onderrank(g, 0)); g.vlak((c-12, 325, c+12, 331), 5, 1); [bloemblad(g, c, 325, l, 5, a, 3, 1, .3) for a, l in ((0, 11), (-32, 11), (32, 11))]; [bloemblad(g, c, 332, l, 4.6, a, 3, 1, .5) for a, l in ((180, 16), (205, 17), (155, 17), (228, 15), (132, 15))]

    # 4 en 5: bovendorpels met een paneel, krulconsoles en een kroonlijst.
    for c, Y, F, top, onder in ((970, 130.6, 160.6, 178, 203), (968.4, 258.6, 282.6, 299, 342)):
        g.vlak((c-42, Y, c+42, F+.4), 0, 14); g.kroon(c-42, c+42, Y+.4, 'r1.6+1 k3.8+6 r6+3.4 r1.2+1 o3.6+2.6' if Y < 200 else 'r1.2+1 k3+5.4 r5+3.4 r1+1 o2.6+2.6', 0, links=2, rechts=2, diep=14); y0, y1 = Y+6, F-4.6; rand_(g, (c-37, y0, c+37, y1), 'r1.2+1.4 k1.8-1.4', 0); diamantblok(g, c-33.6, c+33.6, y0+3.2, y1-3.2, 0, 4.4)
        def zijde():
            z = g.vorm(f'{c-42},{Y+4} {c-47.6},{Y+4} {c-47.6},{Y+8} B{c-45},{Y+14},{c-51.4},{F-12},{c-50.6},{F-3.4} B{c-50},{F},{c-46},{F},{c-42},{F}'); g.vlak(z, 1, 12); krul(g, c-46.6, F-5, 3.6, 1, 90, 1.2, .3, uit=1); steel(g, f'{c-45},{Y+6} B{c-43.4},{Y+13},{c-48},{F-14},{c-49.4},{F-6}', .9, .8, 1)
        beide(g, c, zijde); O = box(c-31.5, top, c+31.5, onder+1); g.vlak((c-50, F, c+50, onder), 0, 14, N, [O]); g.lijst([(c-42.4, onder), (c-42.4, F+7.4), (c+42.4, F+7.4), (c+42.4, onder)], 'r1.4+1.4 r1.6 k2+1.6 r2.4', 0, 0); dag(g, (c-29.5, top+2, c+29.5, onder), 2, 3); ruit(g, (c-30, top+1, c+30, onder), -8, 3)
    c = 970
    def krullen():
        steel(g, [*voluut(c-10, 106.4, 6.4, 1, 270, 1.3, 26, .22)[::-1], *pad(f'{c-10},112.8 {c-10},112.8')[1:]], 1.4, 1.5, 6, 1.3); steel(g, [*pad(f'{c-11},100 B{c-24},100,{c-28},111,{c-42},111.4'), *voluut(c-45.4, 106.6, 5, 1, 270, .9, 20, .3)], 1.5, 1.1, 6, 1.3); steel(g, f'{c-9},100 B{c-7},93,{c-4},91,{c},90', 1.3, 1.5, 6, 1.3); [bloemblad(g, x, 112, 6, 2.4, a, 1.6, 6, .8) for x, a in ((c-20, -40), (c-25, -50), (c-17, -15))]
    beide(g, c, krullen); g.vlak((c-7, 99, c+7, 113.4), 6, 1); [bloemblad(g, c, 107, 12, 3.4, a, 2, 6.6, .3) for a in (-34, 0, 34)]
    c = 968.4; rondkap(g, c-52, c+52, 246.4, 224.6, 'r1.2+1 k2.8+2 r7+2.4', 'r1 o3+3', 2.4, 1.6)

    # 6: rond venster in een krans van lichte en donkere stenen in een bakstenen muur.
    cx, cy = 967, 399; m = Muur(g, (917, 349.4, 1019, 448.6), 16, 20, BAK); m.gat.append(Point(cx, cy).buffer(45.2, quad_segs=16)); m.klaar(14); g.vlak(Point(cx, cy).buffer(45, quad_segs=16).difference(Point(cx, cy).buffer(26.6, quad_segs=16)), -.8, 12, MORTEL)
    for i in range(40):
        a = 9*i; dik = [((26.8, 35), ZWART, 1), ((35, 44.8), BAK, .6)] if i % 2 == 0 else [((26.8, 44.8), N, 1)]
        for (r0, r1), mt, u in dik: t = math.radians(4.4); g.vlak(Polygon(wig(cx, cy, r0+.2, r1-.3, a, r0*math.sin(t)-.35, r1*math.sin(t)-.35)), u, 12, mt)
    kring(g, cx, cy, 23.6, 'r1+2 r1.6-1 r.8', 0, HOUT, 8); g.vlak(Point(cx, cy).buffer(24, quad_segs=14), -6, 10, GLAS); hoepel(g, cx, cy, 8, 10, -4, 2.4, HOUT); staven(g, unary_union([box(*v) for v in ((cx-.6, cy-24, cx+.6, cy-9), (cx-.6, cy+9, cx+.6, cy+24), (cx-24, cy-.6, cx-9, cy+.6), (cx+9, cy-.6, cx+24, cy+.6))]), -4, 1.8, HOUT)


def fig_7_10(g):
    # 7: groot venster in baksteen: kroonlijst op schubconsoles, een lijst met oren, en een opengewerkte borstwering.
    c = 181; m = Muur(g, (62, 300, 300, 865), 78, 23, BAK); lijf = Polygon([(104.5, 337), (257.5, 337), (257.5, 450), (249, 450), (249, 865), (113, 865), (113, 450), (104.5, 450)]); m.gat.append(lijf); O = box(138, 424, 224, 759); veld = Polygon([(140, 346), (222, 346), (222, 392.5), (215.4, 392.5), (215.4, 399.6), (146.6, 399.6), (146.6, 392.5), (140, 392.5)]); onder = box(147, 795, 215, 865); m.gat.append(box(c-83, 314, c+83, 338)); m.gat.append(box(c-83, 764, c+83, 785.6))
    g.vlak(lijf, 6, 16, N, [O, veld, onder]); g.vlak(veld.buffer(.6), 0, 14); g.kroon(c-76.5, c+76.5, 346, 'k8.6+9 r8.6+3.4 r1+1 o6+5 r1.4+1 r5.4', 6, links=2, rechts=2, diep=14); m.klaar(14)
    def frieskop(): stut(g, 111, 140, [(16, 346), (16, 350), (13, 372), (8, 390), (8, 393)], 1); schubben_(g, 114.6, 136, 354, 391, 3, 6, 15.4, 8); bol(g, 125.4, 351, 3.6, 3.6, hoog=3.6, uit=15); g.lijst([(113.4, 392), (113.4, 349)], 'r1.4+1', 15, 0); g.lijst([(137.4, 349), (137.4, 392)], 'r1.4+1', 15, 0)
    beide(g, c, frieskop); P = [(119, 759), (119, 444), (111, 444), (111, 399.4), (139.6, 399.4), (139.6, 406), (222.4, 406), (222.4, 399.4), (251, 399.4), (251, 444), (243, 444), (243, 759)]; g.lijst(P[::-1], 'r1.6+3.4 r1-1 h3.6-1.4 r1.6-.6', 6, 1); dag(g, (146, 432, 216, 759), 8, 10, 6)
    venster_(g, None, (146, 432, 216, 752), [(152.4, 438, 209.6, 490), (152.4, 510, 209.6, 741)], -6); g.kroon(146, 216, 509, 'r2+1 r1.6+1.4 r11-1.4 k2+2.4 r1', -5, links=0, rechts=0, diep=6, mat=HOUT); g.vlak((155, 495.6, 172, 502.4), -2.4, 1, HOUT); g.vlak((190, 495.6, 207, 502.4), -2.4, 1, HOUT); kring(g, c, 499, 3.6, 'r1.6+1.4', -4, HOUT); g.vlak((146, 742, 216, 759.5), -2, 14, HOUT); g.lijst([(146, 754), (216, 754)], 'r1.6+1.4 r2-.6', -2, 0, HOUT)
    beide(g, c, lambda: g.vlak((143, 740, 148, 765), 8, 1)); g.vlak((138, 757.6, 224, 765), 6, 16); g.kroon(c-68, c+68, 795, 'k9.4+13 r10+1.8 r1+1 o3.6+5 r6+1.4', 6, links=2, rechts=2, diep=14)
    def stijl_():
        g.vlak((113, 795, 146, 813), 8, 1); rand_(g, (117, 798, 141, 810.6), 'r1.2+1 k1.4-1', 8); diamantblok(g, 119.6, 138.4, 800.6, 808, 8, 3); g.kroon(113, 146, 816, 'r1.2+1 r1.4+1.4 r1', 8, links=1, rechts=1); g.pijpen((113, 816, 146, 865), 5, 8, 2)
    beide(g, c, stijl_); H_ = unary_union([affinity.scale(Polygon([(-30, 7), (-22, 7), (-22, 2.5), (-16, 2.5), (-3, 15), (-3, 22), (-8, 22), (-8, 28), (-20, 28), (-23.4, 20.6), (-30, 18)]).difference(Point(0, 0).buffer(18.6, quad_segs=12)), a, e, origin=(0, 0)) for a in (1, -1) for e in (1, -1)])
    g.vlak(onder.buffer(.5), -6, 14); g.vlak((146, 795, 216, 865), 4, 1, N, [affinity.translate(H_, c, 830)]); kring(g, c, 830, 12, 'r1.6+2.4 r1.4-1', 4); bloem(g, c, 830, 8.8, 10, 4, lagen_=1)
    g.kroon(62, 300, 884, 'r7.6+11 r3-2 o4.4-4 r2-1 r2-2', 6, links=0, rechts=0, diep=16)

    # 8: rond venster met smeedwerk in een krans van rode wigstenen en vier blokken.
    cx, cy = 440, 327; m = Muur(g, (390, 290.6, 490, 363.4), 20, 13, BAK); K = [wig(cx, cy, 19.4, r, 90*i, 4.6, 7) for i, r in enumerate((36.4, 34.6, 36.4, 34.6))]; krans_ = Point(cx, cy).buffer(34.6, quad_segs=14); m.gat += [krans_, *[Polygon(k).buffer(.3) for k in K]]; m.klaar(14)
    g.vlak(krans_.difference(Point(cx, cy).buffer(19.6, quad_segs=14)), -.6, 12, MORTEL); [g.vlak(Polygon(k), 2, 14) for k in K]
    for q in range(4):
        for i in range(11): a = 90*q+12.4+65.2*(i+.5)/11; t = math.radians(65.2/22); g.vlak(Polygon(wig(cx, cy, 19.6, 34.3, a, 19.6*math.sin(t)-.22, 34.3*math.sin(t)-.22)), .8, 12, BAK, klein=1)
    kring(g, cx, cy, 17.4, 'r2+1.6 r.6', -1, STAAL, 6); g.vlak(Point(cx, cy).buffer(18.4, quad_segs=12), -9, 14, GLAS)
    def boogje(): ijzer(g, [(cx-1.1, cy-17), *pad(f'{cx-1.1},{cy-13} B{cx-2},{cy-5},{cx-5},{cy-2},{cx-13},{cy-1.1}'), (cx-17, cy-1.1)], .8, -3); ijzer(g, [(cx-1.1, cy-15.4), *voluut(cx-5, cy-14, 2.6, 1, 20, .9, 14, .3)], .75, -3, .5); ijzer(g, [(cx-15.4, cy-1.1), *voluut(cx-14, cy-5, 2.6, -1, 250, .9, 14, .3)], .75, -3, .5)
    [rondom(g, cx, cy, 90*i, boogje) for i in range(4)]; hoepel(g, cx, cy, 2, 3.4, -3, 2); bol(g, cx, cy, 1.2, 1.2, hoog=1.6, uit=-3, mat=STAAL); g.zet(STAAL, 4, [round(v, 1) for x, z in ((cx-6, g.H-cy), (cx, g.H-cy-6), (cx+6, g.H-cy), (cx, g.H-cy+6)) for v in (x, z)], 1, [0, 2, 0, 3.6, .9, 3.6, .9, 2])

    # 9: venster met geblokte stijlen, een lijst met oren en een diamantkop als sluitsteen.
    c = 449; m = Muur(g, (357, 370, 541, 780), 58, 23, BAK); B_ = (443.4, 499, 555, 611, 667); m.gat += [box(357, 385, 541, 406.4), box(372.5, 405, 525.5, 444), box(381, 443, 517, 724), box(361, 727.6, 537, 753), box(378, 722, 520, 753), box(378, 751, 520, 781), *[box(377, y, 521, y+20.6) for y in B_]]; m.klaar(26)
    sl = Polygon([(433, 385), (465, 385), (458.6, 443.4), (439.4, 443.4)]); g.vlak((357, 385.4, 541, 406), 1, 26, N, [sl]); kopstuk = Polygon([(372.6, 406), (408, 406), (408, 410), (490, 410), (490, 406), (525.4, 406), (525.4, 443.2), (372.6, 443.2)]); g.vlak(kopstuk, 5, 26, N, [sl]); w = [(386.4, 443), (386.4, 436.4), (378.6, 436.4), (378.6, 412), (403, 412), (403, 419.4)]
    for q in (w+[(437.4, 419.4)], [(2*c-x, y) for x, y in (w+[(437.4, 419.4)])][::-1]): g.lijst(q[::-1], 'r1.2+2 r1.6+1.6 h2.4-2.4 r1', 5, 0)
    beide(g, c, lambda: (g.vlak((385, 419.4, 395.4, 430), 6, 1), diamantblok(g, 385, 395.4, 419.4, 430, 6, 3), g.lijst([(438, 437), (403, 437), (403, 443)], 'r1.4+1.6 r2-1', 5, 0)))
    wigsteen(g, (434, 464), (439.8, 458.2), [(11, 385), (11, 421), (10, 426), (4, 443.6)], 26); g.vlak((408, 405.6, 490, 411), 0, 26, N, [sl]); rand_(g, [(436.6, 388), (461.4, 388), (457.4, 419), (440.6, 419)], 'r1.4+1.4 r1-1', 11); nokkop(g, [(439, 390.4), (459, 390.4), (455.4, 416.8), (442.6, 416.8)], (449, 398.6), (449, 410.4), 11, 7)
    def stijlen_():
        for y in B_: plan(g, [(377, -12), (388, -12), (411.4, -3), (411.4, 26), (377, 26)], y+20.6, y)
        S_ = [(381.6, -8), (386, -8), (387.4, -5.4), (389.4, -4.6), (391, -2.6), (404, -2.6), (405.4, -.6), (409, -.6), (409, 26), (381.6, 26)]; [plan(g, S_, b, a) for a, b in zip([y+20.6 for y in B_], [*B_[1:], 723])]; plan(g, [(377, -12), (388, -12), (412.4, -2), (412.4, 26), (377, 26)], 729.6, 723); g.vlak((408.6, 443, 414.4, 723), -24, 40, HOUT)
    beide(g, c, stijlen_); venster_(g, None, (412, 443, 486, 503), [(420.4, 454, 477.6, 498)], -28); venster_(g, None, (412, 512, 486, 723), [(420.4, 520, 477.6, 709)], -34); g.kroon(412, 486, 520, 'r2 k2.4+3 r1.6+1 r9.4-2 r1+2 p3.6-2', -27, links=0, rechts=0, diep=36, mat=HOUT); [bol(g, 424+5*i, 508.8, 2, 2, hoog=2, uit=-22, mat=HOUT) for i in range(11)]; g.kroon(412, 486, 723.6, 'r2+2 r1.6+1 p4-3', -32, links=0, rechts=0, diep=44, mat=HOUT)
    dorpel(g, 361, 537, 743.4, 730.6, 724, 29, 26, N, 27); g.kroon(378, 520, 752.4, 'r1+11 k3.4+3 r1+1 h3.4+4 r1', 3, links=2, rechts=2, diep=26); g.vlak((378, 752, 520, 780.4), 3, 26)
    def voet_():
        stut(g, 378, 411.6, [(15, 752), (11.4, 766), (5.4, 776), (4, 780.4)], 1); schubben_(g, 382, 407.6, 757, 778.6, 3, 4, 13.6, 5); bol(g, 394.8, 756, 3, 3, hoog=3, uit=13); g.vlak((376.4, 779.6, 413.2, 782.4), 6, 1); [bloemblad(g, 378.8+4*i, 781.6, 9, 4.6, 180, 2.6, 3, .5, N, .55) for i in range(9)]
        q = Polygon([(417.6, 757), (437, 757), *cirkelboog(441.4, 766.4, 7, 125, 235, 10, stap=14), (437, 776), (417.6, 776), *cirkelboog(413.2, 766.4, 7, 305, 415, 10, stap=14)]).buffer(0); treden_(g, q, [(1.4, 4.6), (2.4, 3.6)]); piramide(g, (420.4, 759.4, 434, 773.6), 3, 4)
    beide(g, c, voet_); kring(g, c+.4, 766, 9.6, 'r1.4+2 r1.6-1', 3); bloem(g, c+.4, 766, 6.6, 8, 3, lagen_=1); g.kroon(357, 541, 857.4, 'r1+13 k3+6 r1+2 h4+7 r3+2 r16 p4-20 r14 r1-1 h5-4 r1-1 o4-3 r21.4', 3, links=0, rechts=0, diep=30)
    # 9: de doorsnede.
    snit(g, '633,370 633,406 608,406 608,370', '', BAK, 0); snit(g, '587,370 607.6,370 607.6,442 597,442 597,390 587,390'); snit(g, '608,406.4 642,406.4 642,418 636,425 634,441.6 608,441.6'); snit(g, '633,385 644.4,385 644.4,388 653.6,398 650,410 645,417.6 644,426 637,443 634.4,443 636.4,425 642.4,418 642.4,406 633.4,406', '', N, 2)
    for i, y in enumerate(B_):
        snit(g, f'610,{y} 637.4,{y} 637.4,{y+20.6} 610,{y+20.6}'); snit(g, f'637.8,{y} 645,{y} 645,{y+20.6} 637.8,{y+20.6}', '', N, 1); e = [*B_[1:], 723][i]; y += 21
        for a, b_, u in ((610, 633.4, 0), (633.4, 637, -4), (637, 640.6, -1), (640.6, 643, -4)): snit(g, f'{a},{y} {b_},{y} {b_},{e-.4} {a},{e-.4}', '', N, u)
    for v, mt, u in (('597,442.4 604,442.4 604,450 597,450', HOUT, 1), ('600,450 601.4,450 601.4,499 600,499', GLAS, 0), ('597,500 603,499 604,501 610,502.4 608.4,506 610,512 609,515 606,513 596,513 594,509.4 597,507', HOUT, 1), ('588,512 591,507 596.6,506 594,510 594,518 588,518', HOUT, 1), ('590.4,518 591.8,518 591.8,709 590.4,709', GLAS, 0), ('588,709 594,709 597,713 601,716 598,718 600.6,722 586,722 586,714', HOUT, 1), ('580.4,418 587,418 587,713.6 580.4,713.6', HOUT, -1), ('566.6,415 573,415 573,713.6 566.6,713.6', HOUT, -1), ('567,411 570,407.6 580,407.6 580,412 573.4,412 573.4,418 570.6,415', HOUT, 1), ('573.4,417.6 587,417.6 587,427 573.4,427', HOUT, 1), ('560,716.4 563,714 586,714 586,719 563,719', HOUT, 2), ('566.4,719.4 573.4,719.4 573.4,727 570,729 570,734 575,734 575,739 567.6,739 569,731 566.4,728', HOUT, 0), ('580.4,370 587,370 587,417 580.4,417', N, -2), ('597,723.4 645,723.4 645,731 612,728 597,726.6', N, 1), ('584,727 600,727 662,731.4 662,743 656.4,743 654,747 650,749 648,751.4 584,751.4', N, 0), ('575,740 583.6,740 583.6,752 617,752 617,827 605,827 605,857.4 575,857.4', BAK, 0), ('617.4,752 634,752 634,780 617.4,780', N, 0), ('634.4,752 648,752 644.4,764 638,776 635.4,780 634.4,780', N, 2), ('617.4,780.4 634,780.4 634,798 636,802 639.6,806 644.4,810 644,813 645,813 645,826.6 617.4,826.6', N, 0), ('605.4,827 645,827 667,830.6 667,846 661,846 658,850 652,854 648,857.4 605.4,857.4', N, 0)): snit(g, v, '', mt, u)
    [snit(g, f'573.4,{370+9.6*i} 580,{370+9.6*i} 580,{373+9.6*i} 573.4,{373+9.6*i}', '', HOUT, 0) for i in range(4)]
    # 9: de plattegrond.
    def helft():
        for v, mt, u in (('382.4,915.4 397,915.4 409,917.6 409,942 401,944 391,944 386,950 382.4,950', N, 5), ('377,942 382.2,942 382.2,950.4 386.2,950.4 391.4,944.4 401,944.4 409.2,942.4 409.2,918 412.4,918 412.4,944 388,954 377,954', N, 2), ('412.4,891 420.4,897 420.4,902 412.4,902', HOUT, 5), ('375,883.4 377,878 380,876 383,877.4 386,881 398,881 398,883.4', HOUT, 5), ('394,871 397,871 397,880.6 394,880.6', HOUT, 5), ('394,883.8 398,883.8 398,892.6 394,892.6', HOUT, 5), ('397,891 412,891 412,893 397,893', HOUT, 6), ('402.6,896 407,896 407,905 402.6,905', LOOD, 3)): g.vlak(v, u, 14, mt)
        g.vlak('397,893.4 412,893.4 412,902.4 414,902.4 414,917.6 409.4,917.2 397,915', 5, 14, HOUT, [box(400.6, 894.4, 409, 907)]); g.vlak('362,942.4 376.6,942.4 376.6,954.4 388.2,954.4 412.8,944.4 449.2,944.4 449.2,970 362,970', -1, 14); g.vlak('357,883.8 393.6,883.8 393.6,893 396.6,893 396.6,915 382,915 382,941.6 357,941.6', 3, 14, BAK)
    beide(g, 449.2, helft); g.vlak((397.4, 871, 501, 874), 5, 14, HOUT); g.vlak((420.6, 898.4, 477.8, 900), 4, 14, GLAS)

    # 10: roosvenster met acht blokken en een profiel ertussen.
    cx, cy = 747, 400
    for i in range(8): r = 46 if i % 2 == 0 else 43; g.vlak(Polygon(wig(cx, cy, 27.2, r, 45*i, 5, 7.8 if i % 2 == 0 else 8.4)), 7, 14)
    for i in range(8):
        a = 45*i+22.5; q = Polygon([*cirkelboog(cx, cy, 27, a-24, a+24, stap=6), *cirkelboog(cx, cy, 36, a+24, a-24, stap=6)]).buffer(0); g.vlak(q, 2, 14); g.lijst(cirkelboog(cx, cy, 36, a+15, a-15, stap=5), 'r1.4+2 r1.4+1 r1.8-1.6', 2, 0, N, 14)
    kring(g, cx, cy, 23, 'r1.2 k2+2.4 r1.2', 0, N, 12); M = Point(cx, cy).buffer(23.4, quad_segs=16); lobben_ = [(cx, cy-14), (cx+14, cy), (cx, cy+14), (cx-14, cy)]; g.vlak(M.difference(unary_union([*[Point(p).buffer(7.6, quad_segs=10) for p in lobben_], *[box(cx+s_*13-3.4, cy+t*13-3.4, cx+s_*13+3.4, cy+t*13+3.4) for s_ in (1, -1) for t in (1, -1)]])), -5, 14); g.vlak(M, -10, 14, GLAS)
    for i, p in enumerate(lobben_): kring(g, *p, 7.6, 'r1.6+2 r.8-1', -5, N, 6); [bloemblad(g, *p, l, 3, 90*i+a, 2, -6, .5) for a, l in ((0, 7), (180, 6), (70, 6.4), (-70, 6.4))]
    [piramide(g, (cx+s_*13-2.8, cy+t*13-2.8, cx+s_*13+2.8, cy+t*13+2.8), -7, 2.4) for s_ in (1, -1) for t in (1, -1)]; g.vlak(Point(cx, cy).buffer(6.4, quad_segs=8), -4, 1); bloem(g, cx, cy, 7.4, 8, -4, lagen_=1)


def kantel(g, y, doe):
    """Teken iets en zet het ondersteboven, gespiegeld in de hoogte y."""
    i = len(g.b.d); doe(); d = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': d, 'm': [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, -1, round(2*(g.H-y), 2)]})


def rankkroon(g, c, y, uit, schelp_=1):
    """De bekroning van fig. 11: een schelp boven twee S-krullen met bloemen; `y` is de bovenkant van de lijst."""
    def half():
        steel(g, pad(f'{c-14},{y-27} B{c-28},{y-26},{c-42},{y-13},{c-61},{y-8}'), 3.2, 1.6, uit, 1); krul_r(g, c-14, y-17, 8.6, 1, 90, 1.3, .3, uit=uit); steel(g, f'{c-77},{y-.6} B{c-91},{y-4},{c-92},{y-22},{c-79},{y-22.6} B{c-69},{y-22},{c-68.6},{y-10.6},{c-77},{y-10} B{c-82.6},{y-10.6},{c-82},{y-16.6},{c-78.4},{y-17}', 1.7, 1, uit, 1.3)
        loofblad_r(g, f'{c-60},{y-7} B{c-66},{y-7},{c-70},{y-9},{c-73},{y-14}', 3, 5, uit, 0, hoog=1.8); steel(g, f'{c-59},{y-3} B{c-46},{y-8},{c-36},{y-12},{c-26},{y-20}', 1.3, 1, uit, 1.2); loofblad_r(g, f'{c-23},{y-20} B{c-27},{y-13},{c-25},{y-5},{c-14},{y-3}', 5, 7.6, uit, 0, hoog=2.2); bloem_r(g, c-43, y-5, 4, 5, uit, lagen_=1); [bloemblad_r(g, c-35, y-10, l, 3.4, a, 1.8, uit, .6) for a, l in ((-150, 8), (-110, 7), (170, 8))]
    beide(g, c, half); g.vlak((c-9.4, y-21, c+9.4, y-15.4), uit+4.4, 1-uit)
    if schelp_:
        g.samen(lambda: [bloemblad_r(g, c+i*.9, y-28, (32-1.1*abs(i)**1.55), 8.4, 25*i, 3.4, uit, -.5, N, .68) for i in range(-4, 5)]); bloemblad_r(g, c, y-21, 12, 7, 0, 3.6, uit+1, .6)
    [bloemblad_r(g, c, y-15, 11 if not a else 8, 5, 180+a, 3, uit, .5) for a in (0, 40, -40)]


def urntje(g, x, uit):
    """De siervaas naast het fronton van fig. 12, op een schijf met een kruis."""
    g.draai(x, 600, 3.4, 'k2+1.4 r1 h3-3.4 r1+1 k7+3.4 r8+1 r1+1.6 r1.6 k2-4 h5-2.6 r2+.6', uit); g.samen(lambda: [bol(g, x+3*math.cos(a), 570.6-1.6*math.sin(2*a), 2.6, 2.6, hoog=2.6, uit=uit+2.4) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.2)]); bol(g, x, 567, 3, 4, hoog=3, uit=uit)
    kring(g, x, 607, 5.4, 'r1+1 r1.4+1 h.6-1', uit-3, zak=uit); g.vlak(Point(x, 607).buffer(5.6, quad_segs=8), uit-3, 4-uit); [bol(g, x+2.4*a, 607+2.4*e, 1.9, 1.9, hoog=1.6, uit=uit-3) for a in (1, -1) for e in (1, -1)]


def fig_11_12(g):
    # 11: rijke dubbele omlijsting met oren, een schelpkroon en een hangende rank.
    c = 834; P = oren(c, 141.5, 467.6, 888, 6.4, 5.4, 51.5, 65); O = box(735, 509.4, 933, 846); g.vlak(Polygon(P), 0, 14, N, [O]); g.lijst(P, 'r1+2.6 r2.4+1.4 h2.6-2.4 r3 k3+2.4 h2-2.6 r3', 0, 1); rand_(g, (724.6, 498.6, 943.6, 857), 'r1+1.6 r2.4+1.4 h2.4-2 r4.6', 0)
    rankkroon(g, c, 473, 1); kantel(g, 882.4, lambda: rankkroon(g, c-1, 882.4, 1, 0))
    def ruitje(): rand_(g, (c-9.4, 868.6, c+7.4, 885.4), 'r1.6+3 r1-1', 5); bloem_r(g, c-1, 877, 6, 8, 5, lagen_=1)
    rondom(g, c-1, 877, 45, ruitje); [bloemblad_r(g, c-1, 897, l, 5, a, 2.6, 1, .5) for a, l in ((0, 13), (32, 15), (-32, 15), (62, 14), (-62, 14))]; [bol(g, c-1+s_*10.6, 882.6, 2.6, 2.6, hoog=3, uit=4) for s_ in (1, -1)]

    # 12: venster met pilasters, een klaverbladvormig fronton met vazen, en geblokte zijkanten in baksteen.
    c = 832.6; m = Muur(g, (740, 540, 925, 837), 53, 19, BAK); T = ((612, 632.6, 88), (632.6, 685.6, 82.4), (685.6, 711, 78.6), (711, 749, 74.6), (749, 776, 78.6), (776, 797.6, 81.6), (797.6, 831.6, 86.4)); O = box(797, 685, 868.2, 798); m.gat += [box(c-w, a, c+w, e) for a, e, w in T]
    for a, e, w in T: [g.vlak(d, 0, 14) for d in delen(box(c-w, a, c+w, e).buffer(-.35, join_style=2).difference(O))]
    g.vlak(box(c-74, 613, c+74, 831).difference(O), -.8, 14); g.lijst([(797, 797.6), (797, 685), (868.2, 685), (868.2, 797.6)], 'r2.8+1.6 r5.8+1 k2.4+2.4 r2.2+1', 0, 0); ruit(g, O, -7, 4)
    for s_ in (1, -1): voeglijn(g, (c+s_*23.4, 633), (c+s_*17.4, 684), 3.2, .5)
    g.kroon(781, 884.2, 671.6, 'r3+1 r4.4+1 r6.4+1 k3.6+2.2 r2.2+.6', 2, links=0, rechts=0, diep=1); g.vlak((781, 633, 884.2, 652.4), 3, 1, N); g.kroon(781, 884.2, 632.8, 'k4.6+4 r1+1 r6+4 k2.8+3 r3.8+1', 3, links=0, rechts=0, diep=1)
    [voeglijn(g, (c+s_*22.6, 634), (c+s_*20.6, 651), 3.2, .5) for s_ in (1, -1)]
    def zij():
        g.kroon(761.6, 782, 671.6, 'r3+1 r4.4+1 r6.4+1 k3.6+2.2 r2.2+.6', 8, links=2, rechts=2, diep=1); g.vlak((762, 633, 781.6, 652.4), 9, 1); g.kroon(762, 781.6, 632.8, 'k4.6+6 r1+1 r6+5 k2.8+4 r3.8+1', 9, links=2, rechts=2, diep=1)
        g.vlak((762, 692, 781.4, 787), 7, 1); g.kroon(762, 781.4, 797.6, 'r3.4+4 k2.4-.8 r1-1.2 r1.4 k2.2-1 r.8-1', 7, links=2, rechts=2, diep=1); g.kroon(762, 781.4, 693, 'k1.6+1', 7, links=2, rechts=2); g.vlak((762.6, 674, 780.8, 692), 7, 1); g.kroon(759, 784.4, 675.4, 'h2.4+2.6 r1.4', 9, links=2, rechts=2, diep=1)
        for x, a in ((771.7, 0), (764.6, -8), (778.8, 8)): loofblad_r(g, [(x, 691.4), (x+a*.05, 684), (x+a*.1, 679.4)], 3, 5, 7, 0, hoog=2)
        krul_r(g, 758.8, 681, 5, -1, 40, 1.35, .32, uit=8.4); krul_r(g, 784.6, 681, 5, 1, 140, 1.35, .32, uit=8.4); bloem_r(g, 771.7, 677, 3, 5, 9, lagen_=1)
        g.kroon(757, 786.4, 815, 'r8+2 r1+1 h3.6+4 r1+1 r3.6+2', 7, links=2, rechts=2, diep=1); g.vlak((756, 814.6, 787.4, 817), 10, 1)
        for x in (761, 771.6, 782.4): stut(g, x-1.9, x+1.9, [(9, 816.6), (9, 821), (6, 826), (2, 829.6)], 1)
        for x in (766.3, 777): stut(g, x-3.6, x+3.6, [(6.4, 816.6), (6.4, 822), (4, 826)], 1); bol(g, x, 827, 3.8, 1.8, hoog=3, uit=1.6)
    beide(g, c, zij); g.kroon(786, 879.2, 815, 'r8 r1+1 h3.6+3 r1+1 r3.6+2', 3, links=0, rechts=0, diep=1); g.kroon(740, 925, 837, 'r5.4+3', 0, links=0, rechts=0, diep=14)
    kl = unary_union([Point(c, 591).buffer(20, quad_segs=14), *[Point(c+s_*21, 614).buffer(25, quad_segs=14) for s_ in (1, -1)], box(c-20, 592, c+20, 614)]).intersection(box(0, 0, 2000, 614)); W = [q for q in kl.exterior.coords[:-1]]; i = max(range(len(W)), key=lambda k: (W[k][1] > 613.9, -W[k][0])); W = W[i:]+W[:i]; W = W if W[1][1] < 613 else [W[0]]+W[1:][::-1]; knik = [q for q in W if all(abs(math.dist(q, (x, y))-r) < .35 for x, y, r in ((c, 591, 20), (c+(21 if q[0] > c else -21), 614, 25)))]; W = [q for q in W if q in knik or all(math.dist(q, k) > 6 for k in knik)]; W = [q for i, q in enumerate(W) if not i or math.dist(q, W[i-1]) > 1]; m.gat.append(kl.buffer(8))
    g.vlak(kl.buffer(1), 2, 12); g.lijst(W, 'k2.4+2.6 r1.6+1 r2.6+1 k1.8+2 r1.2', 3, 0, N, 14); g.vlak('823,577 843,577 848,586 846,599 852,606 843,613 833,614 823,613 814,606 820,599 818,586', 5, 1); bol(g, c, 596, 11, 16, hoog=4, uit=4); [krul_r(g, c+s_*13, 582, 4, s_, 90, 1.1, .34, uit=4) for s_ in (1, -1)]
    def tak():
        steel(g, '818,603 B812,617,805,608,811,598 B813,589,801,590,801,599 B804,610,798,613,792,613.6', 1.8, 1.5, 2, .8); steel(g, f'786,590 B785,566,792,558.6,804,559 B812,560,818,563,{c-7},559.4', 2.3, 2, 2, 1); krul_r(g, 801.6, 569, 7.6, 1, 60, 1.4, .3, uit=2); loofblad_r(g, '790,585 B794,577,800,574,808,577', 4, 6.4, 2, 0, hoog=2); urntje(g, 774.8, 7)
    beide(g, c, tak); g.draai(c, 561, 7.6, 'r2+1 r1.6-1 h3+1.6 k3+4 r1.6+1 r1-1.6', 5); beide(g, c, lambda: krul_r(g, c-12.4, 552, 3.6, -1, 60, 1.2, .34, uit=8)); [bol(g, c+x, y, 3, 3, hoog=3.4, uit=6+u) for x, y, u in ((-7, 546, 3), (0, 546.6, 5), (7, 546, 3), (-3.6, 542.6, 4), (3.6, 542.6, 4), (0, 539.4, 3), (-7.6, 541.4, 0), (7.6, 541.4, 0))]; m.klaar(14)


def fig_13_20(g):
    # 13: rond venster in een lijst met oren en vier knoppen, in een muur van bergsteen.
    cx, cy = 157.6, 1010; vk = (72, 952, 243, 1067); natuur(g, vk, rijen_van(vk, (981.5, 1010, 130), (1010, 1038.4, 150), (1038.4, 1067, 130)), box(99.6, 952, 215.4, 1067), 0, diep=14); rnd = Point(cx, cy).buffer(33, quad_segs=14); g.vlak((99.6, 952.4, 215.4, 1066.6), 1.6, 14, N, [rnd]); p = Polygon(oren(cx, 56.6, 954.6, 1065.4, 4.8, 4.6, 25, 24)); g.vlak(p, 4, 1, N, [rnd]); g.vlak(p.buffer(-5, join_style=2), 5.6, 1, N, [rnd])
    kring(g, cx, cy, 33, 'r1.4+2.4 k2+2.4 r1.4 h2.2-2 r1-.6', 5.6, zak=1); ruit(g, rnd, -7, 0); [g.knop(cx+a*44, cy+e*43, 5.2, 'k1.6+1.6 h1.4+.8 r2.2+.2', 5.6) for a in (1, -1) for e in (1, -1)]

    # 14 en 18: ronde vensters met blokken, kleine cirkels en smeedwerk.
    for cx, cy, R1 in ((292.5, 969.4, 26.4), (630.4, 906.6, 26.4)):
        achter_ = Point(cx, cy).buffer(R1+.4, quad_segs=14); g.vlak(achter_.difference(Point(cx, cy).buffer(13 if cx < 400 else 17.6, quad_segs=10)), -1, 12, MORTEL)
        for i in range(4):
            q = Polygon([*cirkelboog(cx, cy, 18.4, 90*i+45, 90*i-45, stap=9), *cirkelboog(cx, cy, R1, 90*i-45, 90*i+45, stap=9)]).buffer(-.35, join_style=2); t = math.radians(90*i); X = (cx+22.4*math.cos(t), cy-22.4*math.sin(t)); [g.vlak(d, .6, 12, klein=1) for d in delen(q.difference(Point(X).buffer(4.4, quad_segs=8)))]; g.knop(*X, 3.9, 'k1+1.2 h1.2+.8 r1.6+.2', .2)
    cx, cy = 292.5, 969.4; A = Polygon([(cx-13.6, cy-38), (cx+13.6, cy-38), (cx+37.6, cy-13), (cx+37.6, cy+13), (cx+13.6, cy+37), (cx-13.6, cy+37), (cx-37.6, cy+13), (cx-37.6, cy-13)]); K = [Polygon(wig(cx, cy, 25.6, 44, 90*i, 4.6, 8.4)) for i in range(4)]; g.vlak(A.difference(Point(cx, cy).buffer(26.4, quad_segs=14)), 0, 14, N, K); [g.vlak(k, 3.4, 14) for k in K]
    for i in range(4): g.lijst(cirkelboog(cx, cy, 26.4, 90*i+77, 90*i+13, stap=6), 'r1.4+1.6 k2.4+2 r1.2-1.6 r1.6', 0, 0)
    kring(g, cx, cy, 13, 'r3.6+.6 r1.6-.4', 0, zak=12); g.vlak(Point(cx, cy).buffer(13.6, quad_segs=10), -7, 12, GLAS); [g.vlak(q, .9, 1, klein=.5) for q in (box(cx-.4, cy-18.4, cx+.4, cy-13), box(cx-.4, cy+13, cx+.4, cy+18.4), box(cx-18.4, cy-.4, cx-13, cy+.4), box(cx+13, cy-.4, cx+18.4, cy+.4))]; hoepel(g, cx, cy, 11.6, 13.2, -3, 2.4)
    def slag_(): ijzer(g, [(cx, cy), (cx, cy-6), *pad(f'{cx},{cy-6} B{cx-.6},{cy-12},{cx-10},{cy-13},{cx-10.4},{cy-6}')[1:], *voluut(cx-6.4, cy-6, 4, -1, 180, 1.2, 20, .24)], .9, -3, .7)
    [rondom(g, cx, cy, 90*i, slag_) for i in range(4)]
    cx, cy = 630.4, 906.6
    for i in range(20): g.boogstenen(cx, cy, 27, 42.4, 1, 2, 9+18*i, 27+18*i, 1.7, N, 12)
    g.vlak(Point(cx, cy).buffer(42, quad_segs=16).difference(Point(cx, cy).buffer(26, quad_segs=16)), -1.4, 12, MORTEL); kring(g, cx, cy, 26, 'k1.4+2.4 r.6', 1); kring(g, cx, cy, 17, 'r1.4+1.2', 0, zak=12); g.vlak(Point(cx, cy).buffer(18, quad_segs=12), -7, 12, GLAS); hoepel(g, cx, cy, 5.8, 7, -3, 2.4); staven(g, unary_union([box(cx-.6, cy-17.6, cx+.6, cy-6.4), box(cx-.6, cy+6.4, cx+.6, cy+17.6), box(cx-17.6, cy-.6, cx-6.4, cy+.6), box(cx+6.4, cy-.6, cx+17.6, cy+.6)]), -3)

    # 15: boogvenster met een driehoekig fronton in een muur van bergsteen.
    c = 156.4; vk = (75, 1092, 238, 1386); lijf = Polygon([(98, 1151), (158, 1108), (218, 1151), (218, 1165), (208, 1165), (208, 1386), (104.8, 1386), (104.8, 1165), (98, 1165)]); O = Polygon([(c-33.6, 1386), *cirkelboog(c, 1229, 33.6, 180, 0, stap=6), (c+33.6, 1386)])
    natuur(g, vk, [(137, 1092, 142, 1121), (177, 1092, 172, 1121), (91.4, 1092, 91.4, 1121), (221, 1092, 221, 1121), (75, 1121, 91.4, 1121), (221, 1121, 238, 1121), (91.4, 1121, 116, 1152), (221, 1121, 197, 1152), *[l for y in (1150, 1211, 1236, 1264, 1292, 1319, 1346, 1373) for l in ((75, y, 105, y), (207.6, y, 238, y))]], lijf, 0, diep=14)
    bin_ = [Polygon([(107.4, 1184), (148.4, 1184), (149.6, 1190), *cirkelboog(c, 1229, 39.8, 101, 175, stap=8), (107.4, 1225.6)])]; bin_ += [affinity.scale(bin_[0], -1, 1, origin=(c, 0))]; paneel_ = [box(107.4, 1242, 116, 1369), box(2*c-116, 1242, 2*c-107.4, 1369)]; g.vlak(lijf, 3, 14, N, [O, *bin_, *paneel_]); [g.vlak(q.buffer(.6), .6, 1) for q in (*bin_, *paneel_)]; [treden_(g, q, [(1, 3.8), (2, 3), (2.8, 2.6), (3.6, 1.8)], onder=0) for q in bin_]; [rand_(g, q, 'r1 k1.6-1.8', 3) for q in paneel_]; [g.vlak((x-1, 1246, x+1, 1368), 2.4, 1) for x in (111.7, 2*c-111.7)]
    [g.knop(x, 1194.6, 5.4, 'k1.8+2 h1.6+1 r2+.2', .6) for x in (120, 2*c-120)]; g.lijst([*cirkelboog(c, 1229, 33.6, 180, 0, stap=6)], 'r1+1.4 k1.4+1.2 r1.6-1 r1.6', 3, 0); wigsteen(g, (c-8.4, c+8.4), (c-5.6, c+5.6), [(9, 1181), (9, 1186), (7, 1194)], 1)
    for a, e in ((101.8+3, c-33.6), (c+33.6, 208)): g.kroon(a, e, 1237.6, 'r1.4+1 k2+2 r3.4+1 r1.6-1', 3, links=1 if a < c else 0, rechts=0 if a < c else 1); g.kroon(a, e, 1242, 'r1+1', 3, links=1 if a < c else 0, rechts=0 if a < c else 1)
    g.kroon(104.8, 208, 1181.6, 'r1+1 k2.4+2 r1.8+1', 3, links=2, rechts=2, diep=14); rand_(g, (107.4, 1167, 205.4, 1175.6), 'r1 h1.4-1.4', 3); g.kroon(104.8, 208, 1165, 'r1+1 k2.4+2.4 r1+1 r5+3.4 o3.4+3.4 r1.4+1', 3, links=2, rechts=2, diep=14); g.geveltop(105, 208, 1151, 1116.4, 'r1+1 k2+2 r4+2', 'r1 o2.4+2.4 r1', 4, 2); g.vlak([(98, 1151), (157, 1110), (216, 1151)], 1, 14)
    bloem(g, 157, 1140, 9.4, 12, 2, lagen_=1); kring(g, 157, 1140, 10, 'r1.4+2.4', 2)
    beide(g, 157, lambda: (steel(g, '146,1149 B138,1149,136,1143,129,1144', 1.2, .9, 2, 1.2), krul(g, 127.4, 1147, 3.4, -1, 90, 1.2, .34, uit=2), loofblad(g, '146,1149 B142,1147,140,1143,141,1138.6', 3, 5, 2, 0, hoog=1.8), [bloemblad(g, 137, 1149, 6, 3, a, 1.6, 2, .5) for a in (-40, 20)])); ruit(g, O, -8, 4)
    g.kroon(102, 211, 1403, 'r1+7 r8.6+3 p2.4-3 r4.6-5.6', 2, links=1, rechts=1, diep=14); krulrand(g, 154.8, 1403, 1424, 54, 2, 1.6); beide(g, 154.8, lambda: (loofblad(g, '148,1418 B140,1414,134,1409,126,1406', 5, 7, 2, 0, hoog=2), krul(g, 147, 1414, 4, 1, 90, 1.2, .32, uit=2))); [bloemblad(g, 154.8, 1410, 11, 4, a, 2.4, 3, .5) for a in (0, 180)]

    # 17: klein venster met een segmentvormig fronton, een lijst met oren en een krulrand.
    c = 521.6; P = oren(c, 42, 1013.6, 1091, 3, 0, 40, 13); g.vlak(Polygon(P), 0, 14, N, [box(493, 1024.4, 551, 1081)]); g.lijst(P, 'r1+2 k2+1.6 r1-1 r1', 0, 1); rand_(g, (488.6, 1020.4, 555, 1084.4), 'r1+1 r3.2 h1-1', 0); ruit(g, (493, 1024.4, 551, 1081), -7, 3)
    g.vlak((482, 1009, 561.4, 1015), 0, 14); g.kroon(482, 561.4, 1010.4, 'r1+1 k2+2 r2.6+1.4 r1.4+.6', 0, links=2, rechts=2, diep=14); rondkap(g, 478, 565, 1003.6, 984.6, 'r1.2+.8 r3.6+.6 k2+1 r1.6+.4', 'r1 o2.4+3', 1, 1); krulrand(g, c, 1092, 1106, 42, 1, 1.1)
    beide(g, c, lambda: krul(g, c-7, 1098, 4.6, 1, 270, 1.4, .3, uit=1.6))

    # 16: venster met een gebroken krulfronton in baksteen.
    c = 370.4; m = Muur(g, (284, 1018.6, 457, 1370.4), 34, 33, BAK); st = Polygon([(298, 1083), *pad('298,1083 B322,1084,336,1058,353,1058'), *[(2*c-x, y) for x, y in pad('298,1083 B322,1084,336,1058,353,1058')[::-1]], (443, 1083), (443, 1100), (428.4, 1121), (428.4, 1151), (425, 1151), (425, 1290), (428.4, 1290), (428.4, 1350.6), (312.4, 1350.6), (312.4, 1290), (315.8, 1290), (315.8, 1151), (312.4, 1151), (312.4, 1121), (298, 1100)]).buffer(0); m.gat.append(st); m.gat.append(Point(c, 1060).buffer(17)); O = box(349, 1153, 391.8, 1282); m.klaar(14); g.vlak(st, 0, 14, N, [O])
    def helft():
        krul(g, 352, 1073, 15.4, 1, 100, 1.75, .3, uit=5); steel(g, '300,1083.4 B322,1084,336,1058.4,352,1058', 2, 2.2, 3, 1.2); g.vlak('304,1090 304,1086 B322,1085,336,1062,352,1061 366,1070 366,1090', 4, 1); g.vlak((298, 1083, 303, 1090), 6, 1)
        for w, n, b_ in (('362,1086 B352,1092,342,1088,336,1078', 4, 7), ('358,1088 B350,1092,342,1092,334,1085', 3, 6), ('364,1086 B366,1080,368,1078,370,1072', 3, 5)): loofblad(g, w, n, b_, 6.4, 0, hoog=2)
        g.vlak((318.4, 1146, 344.6, 1290), 2, 1); g.vlak((323, 1147, 344.6, 1290), 4, 1)
        steel(g, '364,1331 B352,1328,352,1314,340,1315.6', 1.6, 1, 10, 1.1); krul(g, 345, 1319, 3.4, 1, 90, 1.2, .34, uit=10); bol(g, 361, 1316, 2.6, 2.6, hoog=2, uit=10); steel(g, '361,1318 362,1325', .8, .8, 10)
    beide(g, c, helft); g.samen(lambda: [bol(g, c+(i-(3-j*.5)*.5+.0)*5.2+0, 1044+5*j, 2.8, 3.4, 3.4, 0, 3, 8-abs(i-(3-j*.5)*.5)*1.6, .3) for j in range(4) for i in range(int(4-j*.5))]); bol(g, c, 1052, 15, 13, hoog=9, uit=2); beide(g, c, lambda: [bloemblad(g, c-6, 1070, l, 6, a, 3, 4, .6) for a, l in ((-24, 24), (-48, 20), (-4, 14))]); g.vlak((c-6, 1062, c+6, 1074), 6, 1)
    g.kroon(318, 422.8, 1119, 'r1+1 k5+4 r1.4+1 r7+3 o9+9 r1.4+1 r4.6', 4, links=2, rechts=2, diep=14); g.vlak((318, 1118, 422.8, 1147), 5, 14); wigsteen(g, (358.4, 382.4), (361.6, 379.2), [(12, 1112), (12, 1120), (9, 1148.4)], 1)
    g.lijst([(349, 1282), (349, 1153), (391.8, 1153), (391.8, 1282)], 'r1+3 k2+1.6 r1-1 r1.4-1.6', 2, 0); g.vlak(box(343.6, 1144, 397.2, 1290).difference(O), 2.4, 14); dorpel(g, 343.6, 397.2, 1290, 1285.6, 1281, 7, 7); ruit(g, O, -7, 3); g.kroon(320, 420.8, 1312.6, 'r1.4+2 h4+2 r1+.6 r15.6', 5, links=2, rechts=2, diep=14)
    g.vlak(unary_union([Polygon(pad('321.6,1312 321.6,1324 B336,1318,346,1332,364,1336 B366,1342,368,1346,370.4,1346.4')+[(c, 1312)]), Polygon([(2*c-x, y) for x, y in pad('321.6,1312 321.6,1324 B336,1318,346,1332,364,1336 B366,1342,368,1346,370.4,1346.4')+[(c, 1312)]])]).buffer(.05), 8, 1); kring(g, c, 1325, 6.4, 'r1.8+2.4', 8); [g.vlak(Polygon(wig(c, 1325, 1, 7, 60*i, .8)), 9.4, 1, klein=.5) for i in range(6)]; bol(g, c, 1325, 1.6, 1.6, hoog=2, uit=9)

    # 27: liggend paneel met halve balusters opzij.
    g.kroon(288, 448, 1457, 'r6.4', 6, links=0, rechts=0, diep=14); g.vlak((303, 1384, 434, 1450), 0, 14); g.kroon(303, 434.4, 1387.4, 'r1+1 o2.6+3 r2+1', 0, links=2, rechts=2, diep=14); g.kroon(303, 434.4, 1450.4, 'r2.6+5 o2.6-3 r1-1', 0, links=2, rechts=2, diep=14)
    rand_(g, (317.4, 1393.6, 419, 1438.4), 'r1+2 k2+1.6 r1-1.4 h1.4-1.6 r1', 0); g.lijst([(309.6, 1438), (309.6, 1394)][::1], 'r1+1 k2+1.6 r1.4', 0, 0); g.lijst([(428, 1394), (428, 1438)], 'r1+1 k2+1.6 r1.4', 0, 0); [g.vlak((x-4, y, x+4, y+5.4), 3, 1) for x in (302, 435.4) for y in (1395, 1432.6)]; [g.draai(x, 1432.6, 2.6, 'r1+1 h5+1.6 k6-2.6 r1+1.4 t2+.6 r1-.6 r1-1.4 k6+2.6 h6-2 r2.4+1', 0, 1400.4) for x in (302, 435.4)]

    # 19: smal venster met een kroonlijst en een golvende onderrand in baksteen.
    c = 629.6; m = Muur(g, (590, 953.4, 669, 1080.4), 25, 14, BAK); st = Polygon([(600, 963.6), (659.2, 963.6), (659.2, 969), (658, 989), (655.6, 989), (655.6, 1046), (658, 1046), (658, 1070), (601, 1070), (601, 1046), (603.6, 1046), (603.6, 989), (601, 989), (600, 969)]); m.gat.append(st); m.klaar(14); O = box(620, 989, 639, 1044); g.vlak(st, 0, 14, N, [O]); g.kroon(604, 655.4, 975.4, 'k1.4+1.4 r2.6+1.4 h3+2.6 r1+1 r3.4', 2, links=2, rechts=2, diep=14); g.vlak((604, 975, 655.4, 987.6), 2, 14); wigsteen(g, (c-6, c+6), (c-4, c+4), [(6, 975), (6, 979), (5, 988.6)], 1)
    beide(g, c, lambda: (g.vlak((606.4, 988, 617.6, 1046), 2, 1), g.lijst([(618, 988), (618, 1046)], 'r1.6+3', 0, 0))); g.vlak((618, 1043.6, 641.4, 1046.4), 3, 14); ruit(g, O, -6, 2.4); halve = pad('604,1046 604,1057 612,1058 B618,1054,622,1057,626,1060 B627,1064,628.6,1065,629.6,1065'); g.vlak(Polygon([*halve, *[(2*c-x, y) for x, y in halve[::-1]]]), 3, 1); beide(g, c, lambda: (steel(g, pad('605,1057.6 612,1057.6 B618,1053,622,1056,627,1059.6'), 1, .8, 3, 1.2), krul(g, 625, 1055, 3, -1, 90, 1.2, .34, uit=3))); bol(g, c, 1051.6, 2, 2.4, hoog=2, uit=3); bol(g, c, 1062, 2.4, 2.4, hoog=2, uit=3)

    # 20: smalle spleet met een geknikte waterlijst en donkere stenen in lichte baksteen.
    c = 709.4; m = Muur(g, (674, 936, 744.8, 1106.6), 40, 14, GEEL); L_ = m.h; Y = lambda i: 936+i*L_
    for i, w in enumerate((9.6, 4.6, 9.6, 4.6, 9.6)): m.zone((c-w, Y(i), c+w, Y(i+1)), mat=ZWART, uit=.6); m.zone((c-w, Y(39-i), c+w, Y(40-i)), mat=ZWART, uit=.6)
    O = Polygon([(700.6, Y(32)), (700.6, Y(12)), (705.4, Y(12)), (705.4, Y(11)), (713.4, Y(11)), (713.4, Y(12)), (718.2, Y(12)), (718.2, Y(32))]); m.gat.append(O); m.zone((690, Y(9), 728.8, Y(12)), mat=ZWART, uit=.6); [m.zone((690, Y(12+2*i+(0 if i else 0)), 700.6, Y((15 if not i else 13+2*i))), (718.2, Y(12+2*i), 728.8, Y((15 if not i else 13+2*i))), mat=ZWART, uit=.6) for i in (0, 2, 3, 4, 5, 6, 7, 8, 9)]
    kap = [(680, 970), (690.6, 970), (c, 961.6), (728.2, 970), (738.8, 970)]; m.gat.append(LineString(kap).buffer(4.4, cap_style=2, join_style=2)); g.lijst([(x, y+4) for x, y in kap], 'k1.6+2 r1.6+1 r2.6+2 h1+1 r1', 0, 0, N, 14); g.vlak([(690.6, 974), (c, 965.6), (728.2, 974)], .6, 14, ZWART); m.gat.append(Polygon([(690.6, 974.4), (c, 965), (728.2, 974.4)]))
    sl = Polygon([(695, Y(32)), (724, Y(32)), (724, Y(35)), (695, Y(35))]); m.gat.append(sl); g.vlak(sl, 1, 14, MORTEL); [g.vlak((695+3.63*i+.25, Y(32)+.3, 695+3.63*(i+1)-.25, Y(35)-.3), 3, 14, ZWART) for i in range(8)]; m.klaar(14); g.vlak(O.buffer(.4), -10, 14, GLAS)


def fig_21_24(g):
    # 21: venster met kruiskozijn, een lijst met oren, colonnetten en consoles met druppels, in baksteen.
    c = 833; m = Muur(g, (750, 926, 916, 1181), 56, 16, BAK); T = ((941, 954, 71.6), (954, 963.4, 62), (963.4, 978, 70), (978, 1010, 65), (1010, 1038, 59), (1038, 1070, 65), (1070, 1104, 62), (1104, 1131, 65), (1131, 1145, 70.6)); O = box(794, 977.6, 872, 1131); m.gat += [box(c-w, a, c+w, e) for a, e, w in T]; m.gat += [box(769, 1144, 796.4, 1172), box(2*c-796.4, 1144, 2*c-769, 1172)]; m.klaar(14)
    for a, e, w in T: [g.vlak(d, 0, 14) for d in delen(box(c-w, a, c+w, e).buffer(-.35, join_style=2).difference(O))]
    g.vlak(box(c-58, 942, c+58, 1144).difference(O), -.8, 14); g.kroon(771, 895, 954.4, 'k2+2 r2.4+1.4 r1.4+1 k3+3 r1+1 r3.6+1', 1, links=2, rechts=2, diep=14); g.vlak((771, 954, 895, 963.4), 1, 14); P = [(771, 963.4), (895, 963.4), (895, 991), (886, 991), (886, 1104), (895, 1104), (895, 1131), (771, 1131), (771, 1104), (780, 1104), (780, 991), (771, 991)]
    g.vlak(Polygon(P), 2, 1, N, [O]); g.lijst(P, 'r1.2+2.4 r1.6-1 h2.6-1.2 r.6', 2, 1); [g.lijst(q, 'r1.2+1.6 h2.4-1.8', 2, 0) for q in ([(794, 981.6), (782, 981.6), (782, 975), (884, 975), (884, 981.6), (872, 981.6)][::-1],)]; beide(g, c, lambda: rand_(g, (781.6, 1113.6, 794, 1121.4), 'r1+1.4 k1.6-1.2', 2))
    def zij():
        for a, e in ((978, 1027), (1041, 1130)): g.draai(798.6, e, 3.1, 'r1.4+1.4 t1.6-.6 r.6-.6 r1-.2', -5, a+4); g.kroon(795.4, 801.8, a+4, 'k2+1.4 r2+.6', -2.6, links=2, rechts=2, diep=6)
        steel(g, [*voluut(772.6, 995, 2.4, -1, 100, .8, 12, .3)[::-1], (774, 992), (777.4, 994), (779, 998)], .9, 1.1, .4, 1.3); krul_r(g, 777.4, 999, 2, 1, 0, .9, .4, uit=.4); steel(g, [*voluut(776.4, 1086, 2.4, -1, 180, .9, 12, .3)[::-1], (774.4, 1088), *pad('774.4,1088 B780,1092,770,1096,772,1100')[1:], *voluut(775, 1099.6, 2.8, -1, 180, .9, 14, .3)], 1, 1.1, .4, 1.3)
        g.vlak((769, 1144.4, 796.4, 1172), 0, 14); stut(g, 771.6, 774.6, [(10, 1145), (10, 1152), (6, 1164), (5, 1168)], 1); stut(g, 790.6, 793.6, [(10, 1145), (10, 1152), (6, 1164), (5, 1168)], 1); stut(g, 774.6, 790.6, [(8.6, 1145), (8.6, 1152), (4.6, 1164), (3.6, 1168)], 1); g.vlak([*cirkelboog(782.6, 1149, 7.4, 0, -180, stap=15)], 10.4, 1); [bol(g, x, 1168, 3.2, 3, hoog=4.6, uit=1) for x in (775, 790.4)]; bol(g, 782.6, 1166, 2, 4.4, hoog=5, uit=1.4)
        g.kroon(772, 793.6, 1145, 'h3.6+3 r1+1 r5+1 r1+1 k3.4+1.6', 8, links=2, rechts=2, diep=1)
    beide(g, c, zij); g.kroon(794, 872, 1145, 'h3.6+2 r1+1 r5+1 r1+1 k3.4+1.6', 3, links=0, rechts=0, diep=14); venster_(g, None, (802, 977.6, 864, 1028), [(808, 981.6, 858, 1023)], -8); venster_(g, None, (802, 1036, 864, 1131), [(808, 1041.4, 858, 1126)], -8); g.vlak((793, 977, 873, 1132), -8.4, 13, N, [box(801.6, 976, 864.4, 1133)]); g.kroon(794, 872, 1038, 'h2+2 r1+1 r5 r1+1 k2.6+1.6', -5, links=0, rechts=0, diep=8); [g.vlak((x, 1030.6+2*j, x+1.6, 1032+2*j), -1, 2, klein=.5) for j in (0, 1) for x in (828, 831, 834, 837)]

    # 22: liggende omlijsting met krullen in de band.
    cx, cy = 969.8, 926.8; g.vlak((930, 896, 1009.6, 957.6), 0, 14, N, [box(947.4, 912.6, 992.2, 941)]); g.vlak((947, 912, 992.6, 941.4), -2, 14); rand_(g, (930, 896, 1009.6, 957.6), 'r1.4+3 r1.4-1 h1.6-2', 0); rand_(g, (943, 908.8, 996.6, 944.8), 'r1.4+2.4 r1.4-1 h1.6-2.4', 0)
    def kwart():
        steel(g, [*voluut(937.4, 901.6, 3, 1, 270, 1, 16, .3)[::-1], *pad('937.4,904.6 B948,903,956,899.8,964,899.6 B967.4,899.8,967.4,903.4,969.6,903.8')[1:]], .8, .8, 0, 1.3); steel(g, [(935, 903.6), *pad('935,903.6 B934,909,938,914,939.6,920')[1:], *voluut(936.4, 921.4, 3, 1, 0, 1, 16, .3)], .8, .8, 0, 1.3)
    def boven_(): beide(g, cx, kwart)
    boven_(); kantel(g, cy, boven_)

    # 23: smal venster met een zware sluitsteen en donkere stenen in baksteen.
    c = 969.4; m = Muur(g, (928, 978, 1012, 1183.4), 52, 13, BAK); O = box(952, 1021.6, 987, 1132); sl = [(956.4, 978), (983.4, 978), (977, 1021.8), (962, 1021.8)]; m.gat += [O, Polygon(sl), box(933.6, 1002, 1005, 1027), box(933.4, 1132, 1005.4, 1156), box(957.6, 1155, 983, 1181.4)]; [m.zone((942, 1026.4+7.9*i, 952, 1030.3+7.9*i), (987, 1026.4+7.9*i, 996.6, 1030.3+7.9*i), mat=ZWART, uit=.6) for i in range(13)]; m.klaar(14)
    [g.vlak(d, 1, 14) for d in delen(box(933.8, 1002.2, 1005, 1026.8).difference(unary_union([O, Polygon(sl)])))]; wigsteen(g, (956.6, 983.2), (962.2, 976.8), [(6, 978.2), (6, 1021.8)], 14); rand_(g, [(960.4, 981.4), (979.6, 981.4), (975, 1019), (964.6, 1019)], 'r1+1.4 h1.6-1.2', 6); g.vlak([(963, 984), (977, 984), (973.2, 1016.4), (966.6, 1016.4)], 7.4, 1)
    g.vlak((933.4, 1132.2, 1005.4, 1156), 1, 14); g.vlak((957.6, 1156, 983, 1181.4), 1, 14); g.knop(970.2, 1167.6, 8, 'k1.6+2 h1.4+1 r3+.4', 1); dorpel(g, 943, 999.4, 1149, 1139, 1132, 9, 6, N, 8); g.kroon(947, 995.4, 1150, 'k3+6', 2, links=2, rechts=2); ruit(g, O, -8, 3.4)

    # 24: rijke omlijsting met een gebroken fronton, een cartouche, festoenen en vleugelstukken.
    c = 628.4; O = box(551.6, 1205, 705.2, 1317); L_ = pad('518,1187 B514,1191,511,1190,510,1194 B500,1197,502,1209,511.6,1208 B512,1213,508,1213,507.6,1216.6 B526,1217,526,1252,512,1273 B508,1282,504,1290,499.6,1298 B501,1301,504,1301,503.4,1304 B493,1312,496,1330,511.6,1333 B512,1340,517,1339,517.6,1349 533,1349 B540,1336,560,1336,580,1348 B596,1355,606,1357,628.4,1356')
    romp = Polygon([*L_, *[(2*c-x, y) for x, y in L_[::-1]]]).buffer(0).difference(O); H_ = [Polygon(pad('517.6,1209 B521,1206,523,1204,524.4,1201 525.6,1219.6 B524,1213,521,1212,517.6,1209')), Polygon(pad('511.6,1298 524.4,1271.6 524.4,1303.6 B521,1298,517,1297,511.6,1298')), Polygon(pad('569.6,1335.4 611,1335.4 B604,1337,601,1340,599.6,1344.6 B589,1342,580,1339,569.6,1335.4')), Point(514.4, 1201.6).buffer(3, quad_segs=8), Point(527, 1337).buffer(4.8, quad_segs=8)]; H_ += [affinity.scale(h, -1, 1, origin=(c, 0)) for h in H_]
    g.samen(lambda: g.vlak(romp, 3, 1, N, [unary_union(H_)])); g.vlak(romp.buffer(-.2), 0, 14); g.vlak(box(534.6, 1186, 722.2, 1318).difference(O), 5, 1)
    g.lijst([(551.6, 1317), (551.6, 1205), (705.2, 1205), (705.2, 1317)], 'r1.8+1.4 r1.4+1 h8.6+4 r1.6+1', 5, 0)
    def bladrand():
        def rij(n, X, a):
            for i in range(n): x, y = X(i); bloemblad_r(g, x, y, 8, 5.4, a, 2, 7.6, 1.6, N, .6); q = X(i+.5); bloemblad_r(g, *q, 6, 1.8, a, 1.6, 8, 1.4) if i < n-1 else None
        rij(17, lambda i: (548.6, 1209.6+6.2*i), 270); rij(17, lambda i: (708.2, 1209.6+6.2*i), 90); rij(25, lambda i: (554.4+6.17*i, 1202), 0); [bloemblad_r(g, x, 1202, 11, 5.6, a, 2, 7.8, 1.4) for x, a in ((548.6, -45), (708.2, 45))]
    g.samen(bladrand)
    g.vlak((520, 1168, 737, 1187.4), 4, 14); g.kroon(520, 736.8, 1170.6, 'k2+1.6 r1+1 k2.6+2 r1+1 r1.6 r4+4 r1+1 k2+1.6', 4, links=2, rechts=2, diep=14)
    def zij():
        g.vlak((518, 1170, 534.6, 1188.4), 7, 1); g.pijpen((520, 1174.6, 532.6, 1185), 3, 8.4, 1.4, .14); g.kroon(518, 534.6, 1174.6, 'r1+1 r1.4+1', 7, links=2, rechts=2); g.kroon(518, 534.6, 1188.6, 'r1+1.4 r1.4+.4', 7, links=2, rechts=2)
        steel(g, '524.4,1326 B510,1326,506,1318,507,1312 B509,1303,520,1304,519,1311 B517,1314,513,1312,514,1309', 1.8, 1, 3, 1.2); [bloemblad_r(g, x, y, l, 4, a, 2, 3, .6) for x, y, l, a in ((511, 1314, 9, 100), (515, 1322, 9, 60), (521, 1325, 10, 8))]
        steel(g, '534,1348 B541,1337.6,560,1338.4,580,1348.6 B594,1354.6,606,1356,612,1354.4', 1, 2, 3, 1.2); krul_r(g, 612, 1349, 5.4, -1, 270, 1.35, .32, uit=4); steel(g, '620,1344 B616,1341.6,612,1342,608,1343.6', 1.4, 1, 4, 1.3); [bloemblad_r(g, 624, 1350, l, 5.4, a, 2.6, 4, .5) for a, l in ((-45, 13), (-80, 8), (-118, 15), (-150, 12))]
        steel(g, '546,1167 B550,1175,556,1179,562,1181', 1.3, 1.3, 5, 1.2); steel(g, '600,1181 B608,1178,614,1174,619,1167', 1.3, 1.3, 5, 1.2); slinger_r(g, 560, 1180, 602, 1180, 3, 12, 4.6); bol(g, 543, 1163, 5, 5.6, hoog=6, uit=14); [bloemblad_r(g, 543, 1164, l, 4.4, a, 2.6, 13, .5) for a, l in ((180, 10), (205, 14), (20, 9), (-20, 9))]; steel(g, '539,1168 B536,1174,540,1180,536,1185', 1.6, 1.2, 6, .8)
        steel(g, '590,1141 B588,1150,592,1153,601,1154.4', 1.2, 1.2, 5, 1.2)
    beide(g, c, zij); g.geveltop(504.6, 752.2, 1154.6, 1120.4, 'h7+2.4 r1+1 r4+1 k2.8+2 r1+1 r2.6', 'r1+1 o4+3 r1+1', 6, 2, gat=(601, 655.8))
    def loof(): [bloemblad_r(g, 533+6.6*i, 1154.6-(533+6.6*i-504.6)*.276+9.6, 6.4, 5, 344, 1.8, 7.4, .8, N, .6) for i in range(10)]
    beide(g, c, loof); g.vlak('586,1155 590,1140 B600,1136,606,1132,612,1130 645,1130 B651,1132,657,1136,667,1140 671,1155', 4, 1)
    schild = pad('628.4,1101.6 B624,1103,621,1107,620.6,1111 616.6,1111 B611,1116,609,1121,607.6,1126 603,1131 B609,1134,611.6,1140,611,1147 B616,1150,620,1153,622,1161 628.4,1162'); g.vlak([*schild, *[(2*c-x, y) for x, y in schild[::-1]]], 10, 1); ov = cirkelboog(c, 1131.6, 8.4, 360, 0, 13.4, stap=12)[:-1]; g.lijst(ov, 'r1.4+2 r1.6-1', 10, 1); bol(g, c, 1131.6, 7.4, 12.4, hoog=4, uit=10); bol(g, c-.4, 1154.4, 2, 3, hoog=2, uit=10)
    def rolwerk():
        steel(g, '628.4,1101.6 B624,1103,621,1107,620.6,1111', 1.4, 1.4, 10, 1.3); krul_r(g, 619, 1113, 2.6, 1, 90, 1, .4, uit=10); steel(g, '617,1111 B611,1116,609,1121,607.6,1126 603.4,1131', 1.6, 1.8, 10, 1.3); loofblad_r(g, '609,1127 B611,1121,613,1117,617,1113', 4, 6, 10, 0, hoog=2); steel(g, '603.4,1131 B609,1134,611.6,1140,610.6,1147', 1.6, 1.6, 10, 1.3); krul_r(g, 605.4, 1148.6, 4, -1, 60, 1.3, .34, uit=10.4); loofblad_r(g, '610,1147 B617,1148,621,1154,622,1163', 4, 7, 10, 0, hoog=2.4)
    beide(g, c, rolwerk); [bloemblad_r(g, c, 1165, l, 6, a, 3.4, 15, .5) for a, l in ((90, 13), (-90, 13), (55, 12), (-55, 12), (125, 11), (-125, 11), (0, 9))]; bol(g, c, 1165, 4, 4, hoog=6, uit=15); tros(g, c, 1170, 1196, 22, 7); [bol(g, c+x, y, 3.6, 3.6, hoog=5, uit=9) for x, y in ((-6, 1180), (5, 1178), (0, 1184), (-3, 1189), (5, 1187), (0, 1175))]
    g.kroon(533, 723.8, 1329, 'r1+2 h5.4+3 r1+1 p5.6-3', 5, links=2, rechts=2, diep=1); [bloemblad_r(g, c, 1349, l, w, a, 3, 5, .5) for a, l, w in ((0, 17, 6), (24, 13, 5), (-24, 13, 5))]; loofblad_r(g, [(c, 1354), (c, 1363), (c, 1371)], 5, 9, 5, 0, hoog=3); bol(g, c, 1349.6, 3, 3, hoog=5, uit=5); ruit(g, O, -8, 5)


def fig_25_29(g):
    # 25: nis met een schelp, geblokte stijlen en een voetstuk met een paneel.
    c = 811; r = 28.6; O = Polygon([(c-r, 1356), *cirkelboog(c, 1264.6, r, 180, 0, stap=6), (c+r, 1356)]); lijf = box(764.6, 1210, 857.4, 1356); zwik = Polygon([(771.6, 1218), (802, 1218), *cirkelboog(c, 1264.6, 45.6, 101.4, 150.4, stap=7), (771.6, 1240)]); zwik = [zwik, affinity.scale(zwik, -1, 1, origin=(c, 0))]
    g.vlak(lijf, 0, 1, N, [O, *zwik]); [g.vlak(z.buffer(.5), -2.4, 1) for z in zwik]; g.vlak(lijf, -.6, 30, N, [Polygon([(c-r-1, 1357), *cirkelboog(c, 1264.6, r+1, 180, 0, stap=6), (c+r+1, 1357)]), *[z.buffer(.3) for z in zwik]]); [g.vlak(z.buffer(1), -4, 30) for z in zwik]; [treden_(g, z, [(1, 1.2), (2, .4), (2.7, -.5), (3.4, -1.4)], onder=-3) for z in zwik]
    def zij():
        krul_r(g, 777, 1224, 3.4, 1, 180, 1.3, .32, uit=-2.4); [bloemblad_r(g, x, y, l, 3, a, 1.6, -2.4, .6) for x, y, l, a in ((779, 1221, 10, 86), (780, 1226, 8, 120), (774, 1227, 9, 176), (786, 1221, 9, 95), (777, 1230, 7, 200))]
        for i in range(6): y = 1265.4+15.2*i; [g.vlak((769.4, a, 779.4, b_), 3, 1) for a, b_ in ((y+.6, y+7), (y+8.4, y+14.4))]
        g.lijst([(768, 1355), (768, 1264.6)], 'r1+1.4', 0, 0); g.lijst([(781, 1264.6), (781, 1355)], 'r1+1.4', 0, 0)
        g.kroon(764.6, 780, 1364, 'k3+3 r1+1 r2.6+1 k2+1.4', 3, links=2, rechts=0, diep=1); [stut(g, x-1.6, x+1.6, [(6.4, 1364), (6.4, 1368), (3.4, 1386), (2.6, 1390)], 1) for x in (769.6, 773.2, 776.8)]; stut(g, 768, 778.4, [(5, 1364), (5, 1368), (2.4, 1386), (1.6, 1391)], 1)
    beide(g, c, zij); [voeglijn(g, (c+s_*a, y), (c+s_*b_, y), .1, .7) for s_ in (1, -1) for y in [1265+15.2*i for i in range(6)] for a, b_ in ((r, 30), (31, 42.6), (43.4, 46.2))]
    g.lijst(cirkelboog(c, 1264.6, 42.6, 180, 0, stap=6), 'r1+2 k1.6-.6', 0, 0); g.lijst(cirkelboog(c, 1264.6, r, 180, 0, stap=6), 'r1.4+1.4 k1.6-1', 0, 0)
    for i in range(17):
        a = 180-180*(i+.5)/17
        if abs(a-90) > 12: g.boogstenen(c, 1264.6, 32.6, 42, 1, 3, a+4.7, a-4.7, .6, N, 1)
    wigsteen(g, (800.6, 821.4), (805.4, 816.6), [(9, 1211), (9, 1216), (6, 1234)], 1); g.lijst([(809, 1231), (807.4, 1214)], 'r1+1.4', 8, 0); g.lijst([(814.6, 1214), (813, 1231)], 'r1+1.4', 8, 0)
    n = 6; h_ = (1356-1264.6)/n; R_ = [[(c+q*math.cos(math.radians(10*k)), q*.8*math.sin(math.radians(10*k))) for k in range(19)] for q in (r, r+4)]; [plan(g, R_[0]+R_[1][::-1], 1264.6+h_*(i+1)-.3, 1264.6+h_*i+.3) for i in range(n)]; schelp(g, c, 1264.6, r, 9, -.4, -r*.8); bol(g, c, 1262, 4, 4, hoog=6, uit=-r*.78)
    g.kroon(764.6, 857.4, 1211.6, 'k2.6+3 r1+1 r4+4 k2.4+2 r1+1 o3.4+3 r1.4', 0, links=2, rechts=2, diep=30); g.vlak((764.6, 1356, 857.4, 1399), 0, 30); g.kroon(780, 842, 1364, 'k3+3 r1+1 r2.6+1 k2+1.4', 0, links=0, rechts=0, diep=1)
    rand_(g, (782, 1367, 839, 1395.4), 'r1+2.6 k2.6-1.4 r1-1', 0); rand_(g, (789, 1373.6, 832, 1388.4), 'r1+1.2 r1-.4', 0); g.vlak((791, 1375.6, 830, 1386.4), 1.4, 1); g.kroon(764.6, 857.4, 1412, 'r7.6+6 r1-1 h4-3.6 r1-1', 0, links=2, rechts=2, diep=30); g.vlak((760, 1411, 862, 1412.6), 4, 30)

    # 26: omlijsting met oren en een driehoekig fronton.
    c = 925; O = box(893.4, 1269, 956.6, 1388); P = oren(c, 48.8, 1252.4, 1404, 4.6, 5, 32.4, 32); g.vlak(Polygon(P), 0, 14, N, [O]); g.lijst(P, 'r1.4+2.4 r1.4+1 h2.4-2 r1', 0, 1); g.lijst([(893.4, 1388), (893.4, 1269), (956.6, 1269), (956.6, 1388)], 'r3.6+1.6 r1+.8', 0, 1); ruit(g, O, -8, 4)
    g.vlak((881, 1244, 969.6, 1260), -.5, 14); g.kroon(881, 969.6, 1245.6, 'k3+3 r1+1 r1.4+1 r4+4.4 r1.4+1 k2+1.6', 0, links=2, rechts=2, diep=14); g.geveltop(871, 979.6, 1232.8, 1208.6, 'r1.4+1 r4.4 k2+2 r4.6+1', 'r1+1 k2+2 r1+1', 3, 0)

    # 28: rond venster in een lijst met oren onder een fronton, met een krulrand eronder.
    c = 552.6; P = oren(c, 39.4, 1373.6, 1447.6, 3, 0, 36, 13.6); rnd = Point(c, 1410).buffer(20.4, quad_segs=14); g.vlak(Polygon(P), 0, 14, N, [rnd]); g.lijst(P, 'r1+2.4 k2+1 r1-1.4 r.8', 0, 1); kring(g, c, 1410, 20.4, 'r4 r1+1 k1.6+2 r1', 0); ruit(g, rnd, -7, 2.4)
    g.vlak((c-37, 1370, c+37, 1375), 0, 14); g.kroon(c-37, c+37, 1371.4, 'k1.6+2 r1.6+3 r1+1', 1, links=2, rechts=2, diep=14); g.geveltop(c-43.6, c+43.6, 1367, 1352.6, 'r1+1 r3 k1.6+1.6 r1.4+1', 'r1 k1.8+2 r1', 3, 0); krulrand(g, c, 1448, 1458, 34, 1, 1.1); beide(g, c, lambda: krul_r(g, c-5, 1451, 3.2, 1, 270, 1.3, .32, uit=1.6))

    # 29: rond venster in een krans van koppen met zes blokken van baksteen.
    cx, cy = 703.4, 1411; kring(g, cx, cy, 26.6, 'k1.4+2 r1.6', 0, N, 12); ruit(g, Point(cx, cy).buffer(26.8, quad_segs=14), -7, 0); K = [60*i for i in range(6)]
    for a in K:
        R = 48 if a else 47; w0, w1 = 5.6, 8.6; g.vlak(Polygon(wig(cx, cy, 29.8, R, a, w0, w1)), 1, 12, MORTEL)
        for j in range(3):
            f = lambda t, u: (w0+(w1-w0)*(u-29.8)/(R-29.8))*(2*t/3-1); d = 40 if j != 1 else 36
            for u0, u1 in ((29.8, d), (d, R)):
                t = math.radians(a); X = lambda v, u: (cx+u*math.sin(t)+v*math.cos(t), cy-u*math.cos(t)+v*math.sin(t)); g.vlak(Polygon([X(f(j, u0), u0), X(f(j, u1), u1), X(f(j+1, u1), u1), X(f(j+1, u0), u0)]).buffer(-.3, join_style=2), 2.4, 12, BAK, klein=1)
        for i in range(8): b_ = a+30+(i-3.5)*5; g.boogstenen(cx, cy, 29.8, 38.4, 1, .8, 90-b_+2.5, 90-b_-2.5, .6, BAK, 12)
        g.vlak(Polygon([*cirkelboog(cx, cy, 29.8, 90-a-9, 90-a-51, stap=7), *cirkelboog(cx, cy, 38.2, 90-a-51, 90-a-9, stap=7)]), -.6, 11, MORTEL)
    for y0, y1, xs in ((1358.8, 1363.2, (694.4, 712.6)), (1354.4, 1358.8, (689.6, 698.6, 708, 717)), (1350, 1354.4, (685, 703, 721.8)), (1345.6, 1350, (698.6, 708))): [g.vlak((a+.25, y0+.25, b_-.25, y1-.25), 2.4, 12, BAK) for a, b_ in zip(xs, xs[1:])]; g.vlak((xs[0]+.3, y0, xs[-1]-.3, y1), 1, 12, MORTEL)


@blad('043L', 'Kleine vensters: negenentwintig omlijstingen, ronde ramen en vensters met kroon, krul en console', (16, -6), 1490)
def _(b, H):
    g = Gevel(b, H); fig_1_6(g); fig_7_10(g); fig_11_12(g); fig_13_20(g); fig_21_24(g); fig_25_29(g)
