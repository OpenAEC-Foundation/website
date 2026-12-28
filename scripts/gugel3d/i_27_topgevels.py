"""Deel I, plaat 56: topgevels. Zestien trapgevels, tuitgevels en klokbekroningen in baksteen en bergsteen,
met op grotere schaal de naald, de kogel en de dekstenen a tot en met g."""
from i_26_zuilenorden import *


# ---- Hulpen ----
def _blokwerk(g, vak, lijnen, gat=None, uit=0, voeg=1.5, diep=14):
    """Muurwerk van bergsteen met goed zichtbare, terugliggende voegen."""
    m = box(*vak) if not hasattr(vak[0], '__len__') else Polygon(vak); m = m.difference(gat) if gat is not None else m
    [g.vlak(d, uit, diep) for q in stenen_uit(vak, lijnen, gat) for d in delen(q.buffer(-voeg/2, join_style=2))]; [g.vlak(d, uit-3, diep-1, MORTEL) for d in delen(m.buffer(-.4, join_style=2))]


def _diep(k, vast=14):
    """Rek de diepte van een hele figuur k keer op; het vlak `vast` achter de muur blijft op zijn plaats, zodat lijsten en panelen beter uitkomen."""
    def om(doe):
        def teken(g): i = len(g.b.d); doe(g); d = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': d, 'm': [1, 0, 0, 0, 0, k, 0, round(vast*(1-k), 3), 0, 0, 1, 0]})
        return teken
    return om


def mets(g, v, gaten=(), laag=3., strek=9.8, uit=0, diep=14, banden=(), baan=.5):
    """Baksteen in halfsteensverband binnen een omtrek; `banden` = [(y0, y1)] zijn doorgaande lagen bergsteen."""
    v = g.vorm(v); x0, y0, x1, y1 = v.bounds; weg = unary_union([g.vorm(q) for q in gaten]) if gaten else Polygon(); y = y0
    for a, e in [*sorted(banden), (y1, y1)]:
        for p in delen(v.intersection(box(x0-1, y, x1+1, a))) if a-y > 1 else (): b = p.bounds; n = max(1, round((b[3]-b[1])/laag)); g.baksteen(b, n, strek, [weg] if not weg.is_empty else (), uit, .6, BAK, diep, buiten=p, rest=.05)
        if e > a: [g.vlak(d, uit+baan, diep) for d in delen(v.intersection(box(x0-1, a+.3, x1+1, e-.3)).difference(weg)) if d.area > 4]
        y = e


def waaier_(g, cx, cy, r0, r1, n, a0, a1, uit=.8, diep=12, mat=BAK, voeg=.6, wissel=None, buiten=None):
    """Een boog van stenen op hun kant met de specie erachter."""
    g.boogstenen(cx, cy, r0, r1, n, uit, a0, a1, voeg, mat, diep, wissel, buiten=buiten); q = Polygon([*cirkelboog(cx, cy, r1-.5, a0-1, a1+1, stap=5), *cirkelboog(cx, cy, r0+.7, a1+1, a0-1, stap=5)]).buffer(0) if a0-a1 < 359 else Point(cx, cy).buffer(r1-.5, quad_segs=14).difference(Point(cx, cy).buffer(r0+.7, quad_segs=14))
    g.vlak(q if buiten is None else q.intersection(g.vorm(buiten)), uit-1, diep-1, MORTEL)


def segment(x0, x1, y, top): a, h = (x1-x0)/2, y-top; r = (a*a+h*h)/2/h; return (x0+x1)/2, top+r, r, math.degrees(math.asin(min(1, a/r)))


def anker(g, x, y0, y1, *kruis, uit=0, mat=STAAL):
    """Een smeedijzeren gevelanker: een staaf met ruitvormige armen; `kruis` = (y, halve breedte)."""
    def maak():
        g.vlak([(x, y0), (x+.9, y0+2), (x+.7, y1-2), (x, y1), (x-.7, y1-2), (x-.9, y0+2)], uit+1.6, -uit-.2, mat)
        for y, w in kruis: g.vlak([(x-w, y-w*.34), (x-w*.62, y-w*.5), (x, y-w*.22), (x+w*.62, y-w*.5), (x+w, y-w*.34), (x+w*.86, y), (x+w, y+w*.34), (x+w*.62, y+w*.5), (x, y+w*.22), (x-w*.62, y+w*.5), (x-w, y+w*.34), (x-w*.86, y)], uit+2, -uit-.2, mat)
    g.samen(maak)


def windvaan(g, x, uit, y0, y1, ya, l, kant=1, mat=STAAL):
    """Een windwijzer op een ijzeren spil."""
    steel(g, [(x, y0), (x, y1)], .7, .5, uit, 1.2, mat); bol(g, x, y0, .9, 1.4, hoog=1, uit=uit, mat=mat); steel(g, [(x-kant*l*.6, ya), (x+kant*l, ya)], .55, .55, uit, 1.2, mat); g.vlak([(x+kant*l*.35, ya-.4), (x+kant*l, ya-.9), (x+kant*l*.8, ya+1.8), (x+kant*l*.55, ya+3.4), (x+kant*l*.4, ya+2)], uit+.5, .3-uit, mat); g.vlak([(x-kant*l*.6-2.2, ya), (x-kant*l*.6, ya-1.3), (x-kant*l*.6, ya+1.3)], uit+.5, .3-uit, mat)


ROMEINS = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']


def klok_(g, cx, cy, r, uit=0, uur=(300, .5), minuut=(60, .78), r1=.66, mat=N, plaat=WIT, cijfer=ZWART, open_=0):
    """Een wijzerplaat met Romeinse cijfers tussen twee ringen en twee wijzers (hoek met de klok mee, lengte)."""
    if not open_: g.vlak(Point(cx, cy).buffer(r+.3, quad_segs=16), uit, 4, plaat)
    kring(g, cx, cy, r-.2, f'r{r*.03:.2f}+{r*.03:.2f} k{r*.05:.2f}+{r*.03:.2f} r{r*.04:.2f}-{r*.02:.2f}', uit, mat)
    for q in (r*.96, r*r1): hoepel(g, cx, cy, q-r*.018, q+r*.018, uit+.4, .8, cijfer)
    b = r*(.92-r1); m = r*(.92+r1)/2
    def teken(i):
        t = ROMEINS[i]; w = {'I': .2, 'V': .46, 'X': .46}; W = sum(w[k] for k in t); s = min(b*.92, b*1.05/W*.8); x = -W*s/2; h = b*.4; d = max(.22, b*.055); l = []
        for k in t:
            e = x+w[k]*s
            if k == 'I': l.append(box((x+e)/2-d, cy-m-h, (x+e)/2+d, cy-m+h))
            else: l += [LineString([(x+.1*s, cy-m-h), (((x+e)/2) if k == 'V' else e-.1*s, cy-m+h)]).buffer(d, cap_style=2), LineString([(e-.1*s, cy-m-h), (((x+e)/2) if k == 'V' else x+.1*s, cy-m+h)]).buffer(d*.7, cap_style=2)]
            x = e
        for p in delen(unary_union([affinity_(q, cx) for q in l])): staven(g, p, uit+.4, .8, cijfer)
    for i in range(12): rondom(g, cx, cy, 30*i, lambda i=i: teken(i))
    for (h, l), w in ((uur, .075), (minuut, .05)): rondom(g, cx, cy, h, lambda l=l, w=w: g.vlak([(cx-w*r*.5, cy+r*.16), (cx-w*r*.7, cy-l*r*.62), (cx-w*r*1.5, cy-l*r*.74), (cx, cy-l*r), (cx+w*r*1.5, cy-l*r*.74), (cx+w*r*.7, cy-l*r*.62), (cx+w*r*.5, cy+r*.16)], uit+1.7, -uit-1, cijfer))
    bol(g, cx, cy, r*.07, r*.07, hoog=r*.07, uit=uit+1.7, mat=cijfer)


def affinity_(q, cx):
    from shapely import affinity
    return affinity.translate(q, cx, 0)


def ruitjes_(g, vak, nx, ny, uit, dik=.7, mat=LOOD):
    """Glas met een net van dunne roeden."""
    x0, y0, x1, y1 = vak; g.vlak(vak, uit-1, 4, GLAS); staven(g, unary_union([*[box(x0+(x1-x0)*i/nx-dik/2, y0, x0+(x1-x0)*i/nx+dik/2, y1) for i in range(1, nx)], *[box(x0, y0+(y1-y0)*i/ny-dik/2, x1, y0+(y1-y0)*i/ny+dik/2) for i in range(1, ny)]]), uit, 1, mat)


def dekrand(g, p, q, dik, leden_, uit=0, diep=14, mat=N, zak=2):
    """Een schuin dekstuk langs de helling van p (onder) naar q (boven): een band met leden op de buitenkant."""
    L = math.hypot(q[0]-p[0], q[1]-p[1]); n = ((q[1]-p[1])/L, -(q[0]-p[0])/L); n = n if n[1] > 0 else (-n[0], -n[1]); v = [p, q, (q[0]+n[0]*dik, q[1]+n[1]*dik), (p[0]+n[0]*dik, p[1]+n[1]*dik)]; g.vlak(v, uit, diep, mat)
    weg = [p, q] if q[0] < p[0] else [q, p]; g.lijst(weg, leden_, uit, 2, mat, zak)


def naaldje(g, x, uit, punten, mat=N): piron(g, x, uit, punten, mat)


def kruisblok(g, x, y, r, uit=0):
    """Een blok bergsteen met een puntige bos, zoals naast de vensters van figuur 3."""
    g.vlak((x-r, y-r, x+r, y+r), uit+.6, 12); diamantblok(g, x-r*.8, x+r*.8, y-r*.8, y+r*.8, uit+.6, r*.6)


def spitslijn(c, w, geb, top, m=9):
    """De punten van een spitsboog, van de linker voet over de punt naar de rechter voet."""
    h = geb-top; R = (w*w+h*h)/(2*w); a = math.atan2(h, R-w) if R > w else math.pi/2; k = [(c-w+R-R*math.cos(a*i/m), geb-R*math.sin(a*i/m)) for i in range(m+1)]; return [*k[:-1], (c, top), *[(2*c-x, y) for x, y in k[:-1][::-1]]]


def spitsring(g, c, geb, w0, t0, w1, t1, n, uit=1.2, diep=14, mat=N):
    """Een spitsboog van n blokken tussen de buitenlijn (w0, t0) en de binnenlijn (w1, t1). Geeft de vormen van buiten- en binnenlijn."""
    a, b = [LineString(spitslijn(c, *v)) for v in ((w0, geb, t0), (w1, geb, t1))]; P = [[q.interpolate(j/n, normalized=True) for j in range(n+1)] for q in (a, b)]
    for j in range(n): t = [(v.x, v.y) for v in (P[0][j], P[0][j+1], P[1][j+1], P[1][j])]; t = [t[0], (c, t0), t[1], t[2], (c, t1), t[3]] if n % 2 and j == n//2 else t; g.vlak(Polygon(t).buffer(-.3, join_style=2), uit, diep, mat)
    return Polygon(a.coords).buffer(0), Polygon(b.coords).buffer(0)


# ---- Figuur 1 ----
def fig_1(g):
    # 1: trapgevel met een rond venster, ankers, een schildhouder op de top en een gevlochten fries.
    c = 196; O = Point(c, 298).buffer(26.4, quad_segs=16); T = 'r1+1 o3.2+4 r2.6+2'
    mets(g, (c-8, 152, c+8, 180), banden=[(165, 169)], uit=1.5); kap_(g, c-8, c+8, 152.4, T, 1.5, 14)
    mets(g, (c-29.5, 187, c+29.5, 227), [box(c-8, 187, c+8, 227)], banden=[(204.6, 210)]); mets(g, (c-8, 187, c+8, 227), banden=[(204.6, 210)], uit=1.5); kap_(g, c-29.5, c+29.5, 187, T, 0, 14); anker(g, c, 188, 225, (197, 4.4), (207, 6.4), uit=1.6)
    cons = box(c-8, 233.6, c+8, 246); mets(g, (c-50.7, 234, c+50.7, 274), [cons], banden=[(251.6, 257)]); kap_(g, c-50.7, c+50.7, 234, T, 0, 14); g.vlak(cons, 2, 14); rand_(g, cons, 'r1+1 r.8-.6', 2); masker_(g, c, 239.6, 9.4, 2); [anker(g, c+s*24.4, 236, 283, (241, 4), (248, 6.4)) for s in (-1, 1)]
    mets(g, (c-72.2, 274, c+72.2, 320.6), [O, box(c+46.8, 270, c+90, 280.6), box(c-90, 270, c-46.8, 280.6)], banden=[(274, 280.4), (298.8, 303.6)]); [kap_(g, a, e, 280.8, T, 0, 14, links=2, rechts=2) for a, e in ((c-72.2, c-54), (c+54, c+72.2))]
    waaier_(g, c, 298, 21.4, 26.2, 46, 450, 90, 1.2); hoepel(g, c, 298, 18.4, 21.6, -3, 6, N); g.vlak(Point(c, 298).buffer(18.8, quad_segs=14), -7, 10, GLAS); staven(g, unary_union([*[box(c+a-.7, 270, c+a+.7, 330) for a in (-13, -4.4, 4.4, 13)], *[box(c-30, 298+a-.7, c+30, 298+a+.7) for a in (-11, -3.6, 3.8, 11.4)]]).intersection(Point(c, 298).buffer(18.8, quad_segs=14)), -5, 1.2, LOOD)
    # Het venster met de strek van bergsteen en baksteen, een kruis en luiken.
    boven = [-47, -37, -25, -14.6, -4.6, 4.6, 14.6, 25, 37, 47]; onder = [v*.83 for v in boven]; St = Polygon([(c-47, 327.4), (c+47, 327.4), (c+39, 343.4), (c-39, 343.4)]); V = box(c-30.6, 348.6, c+30.6, 411); K = [box(c+s*30.6-(w if s < 0 else 0), a, c+s*30.6+(w if s > 0 else 0), e) for s in (-1, 1) for w, a, e in ((9.4, 348.6, 357.4), (5, 357.4, 370.6), (9.4, 370.6, 379), (5, 379, 385.4), (9.4, 385.4, 391), (5, 391, 402.6), (9.4, 402.6, 411))]
    mets(g, (c-93.5, 327, c+93.5, 372), [St, V, *K], banden=[(343.4, 348.6), (366, 372)]); kap_(g, c-93.5, c+93.5, 327.4, T, 0, 14); [g.vlak(k.buffer(-.25, join_style=2), 1, 14) for k in K]
    for i in range(9):
        a, e, p, q = boven[i], boven[i+1], onder[i], onder[i+1]; n = 1 if i % 2 == 0 else 4
        for j in range(n): f = lambda u, v, t: c+u+(v-u)*t; g.vlak(Polygon([(f(a, e, j/n), 327.6), (f(a, e, (j+1)/n), 327.6), (f(p, q, (j+1)/n), 343.2), (f(p, q, j/n), 343.2)]).buffer(-.3, join_style=2), 1.4 if n == 1 else .8, 14, N if n == 1 else BAK)
    g.vlak(St.buffer(-.5), 0, 13, MORTEL); g.vlak((c-3.4, 348.6, c+3.4, 379), -1, 12); g.vlak((c-31, 378.4, c+31, 383.6), 1, 12); g.kroon(c-31, c+31, 379.6, 'r1+1 r1.4-.6', 1, diep=2, links=2, rechts=2)
    for s in (-1, 1): L = box(min(c+s*3.4, c+s*30.6), 348.6, max(c+s*3.4, c+s*30.6), 379); g.vlak(L, -3, 8, HOUT, [L.buffer(-1.6, join_style=2)]); b = L.buffer(-1.4, join_style=2).bounds; ruitjes_(g, b, 4, 4, -5, 1)
    for i in range(8): g.vlak((c-30.6+7.65*i+.2, 383.4, c-30.6+7.65*(i+1)-.2, 411), -2, 8, HOUT)
    g.vlak((c-.5, 383.6, c+.5, 411), -1.2, 3, HOUT)
    for s in (-1, 1): [g.vlak([(c+s*32, y-.9), (c+s*14.6, y-.6), (c+s*13, y), (c+s*14.6, y+.6), (c+s*32, y+.9)], -.8, 2, STAAL) or nop(g, c+s*31, y, 1.8, -.8) for y in (387.4, 406.4)]
    [anker(g, c+s*55, 329, 371, (337.4, 4), (345.6, 5.4)) for s in (-1, 1)]
    dor = box(c-36, 410.6, c+36, 417); mets(g, (c-125.5, 372, c+125.5, 416.4), [box(c-40, 370, c+40, 411), dor], banden=[(392, 397)]); [mets(g, (min(c+s*30.6, c+s*41), 372, max(c+s*30.6, c+s*41), 411), K, banden=[(392, 397)]) for s in (-1, 1)]; g.vlak(dor, 2, 14); [kap_(g, a, e, 372.4, T, 0, 14) for a, e in ((c-125.5, c-94.4), (c+94.4, c+125.5))]
    [anker(g, c+s*76.4, 375, 414, (382, 4), (388.6, 6)) for s in (-1, 1)]
    # Kroonlijst, het gevlochten fries met drie maskerblokken en de onderlijst.
    kap_(g, c-125, c+125, 431.4, 'r1+1 k3+3.4 r1+1 r4.6+5 r1+1.6 r1.4-.6 k4+4 r1.6+1', 0, 16); B = [box(c-125, 431.4, c-109.6, 453), box(c-7.4, 431.4, c+7.4, 453), box(c+109.6, 431.4, c+125, 453)]
    for b in B: g.vlak(b, 1, 16); rand_(g, b, 'r1.2+1.2 r1-.8', 1); x = (b.bounds[0]+b.bounds[2])/2; masker_(g, x, 440, 13, 1)
    g.vlak((c-125, 431.4, c+125, 453), -1.4, 16, MORTEL)
    for a, e in ((c-109.6, c-7.4), (c+7.4, c+109.6)):
        n = 5; w = (e-a)/n
        for r_ in range(4):
            y = 431.8+5.3*r_
            for j in range(n+1):
                x = a+w*(j-(.5 if r_ % 2 else 0)); q = [(x+.2, y+k*1.7, x+w*.74, y+k*1.7+1.4) for k in range(3)]+[(x+w*.74+k*w*.085+.2, y, x+w*.74+(k+1)*w*.085, y+4.9) for k in range(3)]
                for k, v in enumerate(q): d = box(*v).intersection(box(a, 430, e, 453)); d.area > .6 and g.vlak(d, .4 if k < 3 else 1.4, 8, BAK, klein=.5)
    kap_(g, c-125, c+125, 460.4, 'k3+1.6 r1+1 r3+1.4', 0, 16); mets(g, (c-124, 460.4, c+124, 470), banden=())
    # De zittende leeuw met het schild.
    U = -5
    def leeuwtje():
        bol(g, c-1, 130, 7, 13, 11, hoog=8, uit=U); bol(g, c+4.6, 139, 4.6, 5.6, hoog=8, uit=U); bol(g, c-6, 139, 4, 5.6, hoog=7, uit=U); steel(g, vloei([(c+5, 121), (c+7, 130), (c+5.6, 142)], 4), 2.4, 1.8, U+6, 1.3); steel(g, vloei([(c-6, 121), (c-8.4, 128), (c-7, 136)], 4), 2.2, 1.6, U+6, 1.3); steel(g, vloei([(c-9, 143), (c-13, 138), (c-14.4, 131), (c-11.4, 129.4)], 4), 1.3, 1, U+1, 1.3); bol(g, c-11, 130, 1.6, 2.4, hoog=2, uit=U+1)
        bol(g, c, 113, 9.6, 11, 12, hoog=9, uit=U)
    g.samen(leeuwtje); leeuwenkop(g, c-1, 110.6, .3, U+6, 0, .5); q = Polygon(pad('191,123 202,123 B203.4,132,201,138,196.4,142 B191.6,138,189.4,132,191,123')); g.vlak(q, U+10, 0); rand_(g, q.simplify(.05), 'r.8+1 r.6-.6', U+10); g.vlak((c-11, 141.6, c+9, 145.4), 3, 8)


# ---- Figuur 2 ----
def fig_2(g):
    # 2: Renaissance-geveltop in twee verdiepingen met rolwerk, naalden en een kleine aedicula als spits.
    c = 374; W = [box(c+s*41-21.6, 296, c+s*41+21.6, 318) for s in (-1, 1)]; g.vlak((c-86.6, 286, c+86.6, 316), 0, 14, N, [w.intersection(box(0, 0, 999, 316.1)) for w in W])
    for s in (-1, 1):
        x = c+s*41; g.vlak([(x-28.6, 290.6), (x+28.6, 290.6), (x+28.6, 296.6), (x+24, 296.6), (x+24, 316), (x+21.6, 316), (x+21.6, 295.6), (x-21.6, 295.6), (x-21.6, 316), (x-24, 316), (x-24, 296.6), (x-28.6, 296.6)], 1.6, 0); g.raam((x-21.6, 295.6, x+21.6, 317), [x-10.8, x-.01, x+10.8], [309.6], 4, -3, dikte=4, roede=1.4); g.vlak((x-4.4, 295.6, x+4.4, 316), -1, 5, HOUT)
    def onder():
        for x0, x1 in ((c-86.6, c-78.6),): g.vlak((x0, 297, x1, 316), 3, 0); g.pijpen((x0+.6, 298, x1-.6, 316), 2, 3, 1, .2); kap_(g, x0, x1, 297.4, 'r1+.6 k3+1.6 r3+1', 3, 1); g.vlak((x0, 276, x1, 286), 2, 0)
        # Het rolwerk aan de zijkant.
        k = pad('286,316 270.6,316 B271,303,276,300,278.6,296 B276,290,280,286,284.4,287.6 B289,290,286,297,283,301 B280,306,284,312,286,316'); g.vlak(k, 0, 12); krul(g, 278.4, 311, 6, 1, 180, 1.6, .24, uit=0); krul(g, 281.6, 293, 5.4, 1, 180, 1.4, .26, uit=0)
        # Rolwerk naast de bovenste verdieping, met de naald op de hoek.
        g.vlak((321, 231, 328, 271), 0, 12); v = pad('321,271 295,271 295,262 B296,256,302,256,306,258 306,254.6 300,254.6 300,248.6 313,248.6 B311,242,312,236,319,236 B318,230,323,228,326,231 326,271'); g.vlak(Polygon(v).buffer(0), 0, 11)
        krul(g, 302, 265, 6.6, 1, 180, 1.7, .22, vloei([(313, 252), (312, 260), (309, 267), (302, 271.4)], 4), 0); krul(g, 317.4, 243, 4.6, -1, 0, 1.5, .26, uit=0); krul(g, 322.4, 233, 3, -1, 0, 1.3, .3, uit=0); g.vlak((301, 249.4, 313, 253.6), 1.6, 0); [nop(g, 319.6, y, r, 0, N) for y, r in ((253.4, 4.8), (265.6, 4.4))]; g.vlak((318.4, 247, 320.8, 270), 1, 0); [g.vlak((x, 231, x+1.4, 271), 1.4, 0) for x in (323.4, 326)]
        naaldje(g, 290.8, -3, [(5.6, 271), (5.6, 269), (4, 266.6), (3.6, 262), (4.8, 259), (4.8, 256), (5.4, 254.6), (5.4, 252.6), (3, 251), (2.2, 247), (3, 245.6), (3, 241), (2, 239.6), (1.9, 234.6), (2.8, 232), (2.4, 229), (.8, 226), (0, 223.4)])
        # Pilaster en naald van de bovenste verdieping.
        x0, x1 = 328, 335; g.vlak((x0, 230, x1, 271), 3, 0); g.pijpen((x0+.5, 237.6, x1-.5, 268), 2, 3, 1, .2); kap_(g, x0, x1, 236.6, 'r1+.6 k3+1.4 r2.6+1', 3, 1); kap_(g, x0, x1, 271, 'r1.6+1 r1.4-.6', 3, 1); g.vlak((x0, 217, x1, 227), 2, 0); bol(g, 326.4, 222, 2.4, 2.4, hoog=2, uit=0)
        g.vlak((326.6, 202, 335, 212.4), 0, 9); kap_(g, 326.8, 335, 204.4, 'r1+1 r1.4+1', 0, 9); kap_(g, 327.8, 334, 212.4, 'r1.6+1 r1.4-1', 0, 9); obelisk(g, 330.8, -4, 1.5, 179, 3, 201, dik=1); bol(g, 330.8, 176.4, 3.2, 3.6, 3, hoog=3.2, uit=-3.4)
    beide(g, c, onder)
    kap_(g, c-86.6, c+86.6, 290, 'r2+1 r2.6+1 r1.4+1', 0, 14); g.vlak((c-86.6, 277, c+86.6, 286), 0, 14); g.vlak((c-4, 276, c+4, 286), 2, 0); g.vlak((c-4, 290, c+4, 316), 3, 0); g.pijpen((c-3.4, 298, c+3.4, 316), 2, 3, 1, .2); kap_(g, c-4, c+4, 297.4, 'r1+.6 k3+1.6 r3+1', 3, 1); kap_(g, c-86.6, c+86.6, 278.4, 'r1+1 k2.6+2.6 r1.4+1 r2+1.6 r1+1', 0, 14)
    V = box(c-21, 235, c+21, 271); g.vlak((c-46, 217, c+46, 271.6), 0, 13, N, [V]); g.raam(V, [c-10.6, c-.01, c+10.6], [247.8, 258.4], 4.6, -3, dikte=4, roede=1.4); g.vlak((c-5, 235, c+5, 271), -1, 5, HOUT); g.vlak([(c-29, 230.6), (c+29, 230.6), (c+29, 236), (c+25, 236), (c+25, 271), (c+22, 271), (c+22, 235), (c-22, 235), (c-22, 271), (c-25, 271), (c-25, 236), (c-29, 236)], 1.6, 0)
    kap_(g, c-46, c+46, 230.4, 'r1.6+1 r2+.8 r1+1', 0, 13); kap_(g, c-46, c+46, 218.6, 'r1+1 k2+2 r1+1 r1.6+1.4', 0, 13)
    # De aedicula met rolwerk, een open fries, een driehoekig fronton en de spil.
    g.vlak((c-14, 175, c+14, 212.6), -2, 8, N, [poort(c-8, c-1.6, 212, 206, 200.6), poort(c+1.6, c+8, 212, 206, 200.6), box(c-8, 187, c-1.6, 196), box(c+1.6, 187, c+8, 196)]); nop(g, c, 198, 3.6, -1.6, N); [g.zuil(c+s*10.6, 212, 186, 1.6, 'toscaans', 0) for s in (-1, 1)]
    def top():
        k = pad('361,212.4 341,212.4 B339,204,344,199.6,349,200.4 B354,201,354,196,352,193 B348,189,352,184.4,357,186 B361,188,360,196,361,200'); g.vlak(Polygon(k).buffer(0), -3, 8); krul(g, 347.6, 206, 6, 1, 180, 1.7, .24, vloei([(359.6, 194), (358.6, 202), (355, 209), (347.6, 212)], 4), -3); krul(g, 355.6, 190.4, 4.6, 1, 180, 1.3, .3, uit=-3); bol(g, 343.6, 200, 1.8, 1.8, hoog=2, uit=-3); bol(g, 356, 198.4, 2, 2, hoog=2, uit=-2)
        krul(g, 358.6, 154, 3.4, 1, 180, 1.3, .34, [(357, 164), (355.6, 159)], -3); krul(g, 366, 151.6, 2.8, 1, 180, 1.3, .34, uit=-3); g.vlak([(361, 168), (357, 160), (361, 156), (366, 153), (371, 148), (c, 146), (c, 168)], -4, 7)
    beide(g, c, top); kap_(g, c-14, c+14, 187, 'r1+1 k2+1 r2-1.4 r2 r1+1', 0, 8); g.tanden(c-13, c+13, 176.4, 181, 7, 1.6, 2.4); kap_(g, c-14, c+14, 176, 'r1.4+1 k3+3 r1+1 r1.6+1', 0, 8)
    g.geveltop(c-18, c+18, 168.4, 146, 'r1+1 r3+.6', 'r1+.6 k1.6+1', 0, -3); g.vlak([(c-6.4, 167), (c+6.4, 167), (c, 158.4)], -2.4, 3, ZWART); g.vlak([(c-3.6, 150), (c+3.6, 150), (c+2.6, 142), (c-2.6, 142)], -1, 6)
    hoepel(g, c, 135.4, 2.8, 4.8, -3, 3, N); naaldje(g, c, -3, [(2, 143), (4.6, 141), (4.6, 139.6), (1.6, 139)]); naaldje(g, c, -3, [(2.4, 131), (3.8, 128), (3.6, 124), (2, 122.4), (3.8, 121), (3.6, 119), (1.6, 118), (2.6, 116), (1.6, 114), (2, 111.4), (.8, 109)]); steel(g, [(c, 110), (c, 76)], .8, .5, -3, 1.2, STAAL)
    [steel(g, [(c, 95), (c+s*5.4, 95+t*5.4)], 1.4, 1.1, -3, 1.2, STAAL) or bol(g, c+s*5.4, 95+t*5.8, 1.6, 1.6, hoog=1.4, uit=-3, mat=STAAL) for s in (-1, 1) for t in (-1, 1)]; nop(g, c, 95, 3.2, -2); bol(g, c, 84.4, 2, 2, hoog=1.8, uit=-3, mat=STAAL); bol(g, c, 79.4, 1.4, 1.8, hoog=1.4, uit=-3, mat=STAAL)


# ---- Figuur 3 ----
def pijnappel(g, x, voet, uit, h):
    """De naald van figuur 3: een geribde kegel op een vaas; h is de hoogte van de punt tot de voet."""
    k = h/76; P = lambda *l: [(r*k, voet-y*k) for r, y in l]; naaldje(g, x, uit, P((6, 0), (6, 4.6), (4.6, 5.6), (4.4, 14), (6, 15), (6, 18), (5, 20), (2.4, 22.4), (5, 24.6), (7, 27.6), (7, 29.6), (4.8, 31)))
    g.draai(x, voet-30.6*k, 0, [((y-30.6)*k, r*k) for r, y in ((4.6, 30.6), (5, 33), (4.4, 40), (4.2, 41), (4, 47), (3.5, 48.6), (3.2, 54), (2.8, 56), (2.4, 61), (1.4, 67), (1, 72), (0, 76))], uit, None, (8, .16)); [nop(g, x, voet-9.6*k, 2.6*k, uit+4.2*k, N)]


def balletje(g, x, voet, uit, h):
    """Een bol op een voetstuk (figuur 3)."""
    k = h/30; g.vlak((x-4.4*k, voet-12*k, x+4.4*k, voet), uit+4.4*k, -uit+4.4*k); naaldje(g, x, uit, [(r*k, voet-y*k) for r, y in ((5.2, 12), (5.2, 13.4), (4, 14.4), (3.8, 17), (2.4, 19.4), (1.2, 21), (1.6, 22))]); bol(g, x, voet-26*k, 4.4*k, 4.4*k, hoog=4.4*k, uit=uit); nop(g, x, voet-6.4*k, 2.6*k, uit+4.4*k, N)


def rondraam(g, x, y0, y1, r, uit=0, ring=5.2, vast=1):
    """Een rondgesloten venster met een boog van baksteen, een kruisroede en een dorpel."""
    cy = y0+r; q = poort(x-r, x+r, y1, cy, y0); g.raam(q, [x], [cy+2.6], 1.4, -4, dikte=4, roede=1.2); waaier_(g, x, cy, r+.2, r+ring, 17, 180, 0, 1); g.vlak((x-r-.6, y1, x+r+.6, y1+5), 1.4, 12); return unary_union([Polygon(cirkelboog(x, cy, r+ring+.2, 180, 0, stap=6)), q.buffer(.2), box(x-r-.6, y1, x+r+.6, y1+5)])


def fig_3(g):
    # 3: symmetrische gevel met drie verdiepingen, schuine vleugels, een klok op consoles en een spits.
    c = 544.4; K = 'r1+1 k2.4+2.4 r1+1 r2+1.8 r1.6+1'; A = 'r1.4+1 r2.4+.8 r1.2+1'
    def helft():
        G = []; G.append(rondraam(g, c-134.4, 543.6, 583.6, 9.6)); G.append(rondraam(g, c-82, 449.6, 489, 9.6))
        # Het grote venster beneden.
        V = box(458, 530, 522.4, 582); G.append(box(451.6, 525.6, 528.6, 588)); g.vlak((452.4, 525.6, 527.8, 582.4), 1, 12, N, [V]); [g.raam((a, 530, a+31.6, 582), [a+15.8], [556.4], 2, -4, dikte=4, roede=1.6) for a in (458, 490.8)]; g.vlak((489, 530, 491.4, 582), -1, 6); [g.vlak((x, a, x+6.6, e), 2.4, 12) for x in (451.6, 522) for a, e in ((534, 542.4), (574, 582.4))]; kap_(g, 454, 526, 588, 'r1.6+1 r1-.6 k2+1.6 r1+1', 1, 12)
        # De ovale opening tussen de buitenste pijlers.
        x = 349; E = Polygon([*cirkelboog(x, 551.4, 14.6, 180, 0, stap=7.5), *cirkelboog(x, 577.4, 14.6, 0, -180, stap=7.5)]); G.append(E.buffer(5)); g.vlak(E.buffer(.4), -5, 10, GLAS); rand_(g, E.buffer(.2), 'r1.6+1.4', -4.4, 1, HOUT)
        waaier_(g, x, 551.4, 14.8, 19.6, 26, 180, 0, 1); waaier_(g, x, 577.4, 14.8, 19.6, 26, 0, -180, 1); g.vlak([(x-4.8, 527), (x+4.8, 527), (x+3, 537.6), (x-3, 537.6)], 2.4, 12); g.vlak([(x-3, 591), (x+3, 591), (x+4.8, 601), (x-4.8, 601)], 2.4, 12); [g.vlak((x+s*17.2-2.4, 551, x+s*17.2+2.4, 578), .6, 12) for s in (-1, 1)]
        G += [box(x-5, 526, x+5, 540), box(x-5, 588, x+5, 602)]; bl = [(x+s*19.6, y) for s in (-1, 1) for y in (544.6, 564, 582.6)]+[(421.4, 474), (410.6, 493)]; G += [box(a-4, y-4, a+4, y+4) for a, y in bl]; [kruisblok(g, a, y, 4) for a, y in bl]; [kruisblok(g, a, y, 3.6) for a, y in ((475.4, 380), (465, 398.4), (518.4, 304))]
        # Muren: de zijvleugel, de schuine stukken en de wand onder de hoofdlijst.
        mets(g, (312, 527, c, 600), [*G, box(484, 500, 530, 526)]); mets(g, [(392, 506), (430, 441), (430, 506)], G); mets(g, [(442, 411.6), (484, 341), (484, 411.6)], [box(a-3.6, y-3.6, a+3.6, y+3.6) for a, y in ((475.4, 380), (465, 398.4))]); mets(g, (430, 433, c, 528), [*G, box(505, 440, c, 512)])
        # Pijlers met hun kapitelen en voeten.
        for x0, x1, y0, y1 in ((311.6, 320, 528, 600), (377.6, 386.4, 528, 600), (430.6, 439, 434, 505), (484, 492.4, 339, 411)): g.vlak((x0, y0, x1, y1), 4, 12); kap_(g, x0, x1, y1+.4, 'r3+2.4 k2.6-1.6 r1.4-.8', 4, 1); kap_(g, x0, x1, y0+8, 'r1+.6 r2-.4 k3+1.6 r2+1', 4, 1); [g.vlak((x0+1+2.3*i, y0+2.4, x0+2.4+2.3*i, y0+5), 6.4, 0) for i in range(3)]
        # Hoofdgestellen per trap.
        for x0, x1, y, r_ in ((311.6, 440, 528, 0), (430.6, 494, 434, 0)):
            kap_(g, x0, x1, y, A, 4, 12, rechts=2); g.vlak((x0, y-14.4, x1, y-4), 3, 12); [g.vlak((a, y-14, a+8.4, y-5), 4.6, 0) for a in (x0, x1-8.4, *((377.6,) if x0 < 400 else ()))]; kap_(g, x0, x1, y-13.4, K, 4, 12, rechts=2); g.consool(x1-8, x1-.4, y, y+7.4, 6, 3, 0)
        # Schuine dekstukken.
        for p, q in (((388.6, 506), (428.6, 437)), ((440.4, 411.4), (482.4, 339.6))): dekrand(g, p, q, 4.4, 'r1.2+1.4 r1.6-.8', 2, 13); L = math.hypot(q[0]-p[0], q[1]-p[1]); n = (-(q[1]-p[1])/L, (q[0]-p[0])/L); dekrand(g, (p[0]+n[0]*5, p[1]+n[1]*5), (q[0]+n[0]*5, q[1]+n[1]*5), 3.4, 'r.8+.8', .6, 12)
        # Kleine topgevel boven de buitenste travee.
        x = 347.6; O = Point(x, 495).buffer(11.6, quad_segs=10); mets(g, [(x-24, 506), (x, 466), (x+24, 506)], [O]); waaier_(g, x, 495, 6.8, 11.4, 22, 450, 90, 1); g.vlak(Point(x, 495).buffer(7, quad_segs=10), -5, 9, GLAS); [dekrand(g, (x+s*27, 506), (x, 460.4), 5, 'r1+1.2 r1.2-.6', 2.4, 13) for s in (-1, 1)]
        g.vlak(Polygon([(x-10, 477), (x-10, 463), (x-6, 459), (x-5, 451), (x+5, 451), (x+6, 459), (x+10, 463), (x+10, 477), (x, 460.6)]).buffer(0), 0, 10); [krul(g, x+s*7.8, 460, 2.8, -s, 90, 1.3, .32, uit=0) for s in (-1, 1)]; nop(g, x, 455, 1.8, 0, N); pijnappel(g, x, 452, -4, 55); pijnappel(g, 433.8, 412, -4, 76); [balletje(g, a, 506, -4, 30) for a in (314.6, 381)]; balletje(g, 487.8, 317.4, -4, 32)
    beide(g, c, helft)
    # De bovenste verdieping met het drielicht en de topgevel.
    G3 = [rondraam(g, c+d, 352, 395, 9) for d in (-24.6, 0, 24.6)]; mets(g, (c-54, 338.6, c+54, 440), [*G3, box(c-38.6, 395, c+38.6, 401.6), Polygon([(c-40, 446), (c-40, 440), (c, 414), (c+40, 440), (c+40, 446)])]); g.vlak((c-38.6, 395, c+38.6, 401.6), 1.6, 12); [g.zuil(c+s*12.3, 395, 368, 1.7, 'toscaans', -1) for s in (-1, 1)]
    kap_(g, c-63.4, c+63.4, 339, A, 2, 12); g.vlak((c-62, 325, c+62, 334), 1.6, 12); [g.vlak((c+s*57.6-4.2, 325.6, c+s*57.6+4.2, 334), 4, 0) for s in (-1, 1)]; kap_(g, c-63, c+63, 326.4, K, 2, 12)
    O = Point(c, 290).buffer(15.6, quad_segs=12); mets(g, [(c-44, 317.6), (c, 242), (c+44, 317.6)], [O]); waaier_(g, c, 290, 10, 15.4, 28, 450, 90, 1); g.vlak(Point(c, 290).buffer(10.2, quad_segs=12), -5, 9, GLAS); hoepel(g, c, 290, 8.6, 10.2, -3.6, 2, HOUT); [dekrand(g, (c+s*48.6, 317.6), (c, 232.6), 6.4, 'r1.4+1.4 r1.6-.8', 2.4, 13) for s in (-1, 1)]; kruisblok(g, c, 258.6, 4)
    g.vlak(Polygon([(c-14, 257), (c-14, 236), (c-7.4, 230), (c-7.4, 221), (c+7.4, 221), (c+7.4, 230), (c+14, 236), (c+14, 257), (c, 232.6)]).buffer(0), 0, 12); [krul(g, c+s*10, 233.4, 4.6, -s, 90, 1.4, .28, uit=0) for s in (-1, 1)]
    naaldje(g, c, -6, [(7.6, 222), (7.6, 218), (10.4, 216), (10.4, 214), (7, 212), (6.6, 206), (6.6, 204), (9.6, 201), (10.2, 198), (9.4, 195.4), (6.8, 194.6)]); obelisk(g, c, -6, 2.6, 157, 6.4, 195, dik=2); g.vlak([(c, 177), (c+1.8, 184), (c, 191), (c-1.8, 184)], .2, 3, ZWART); naaldje(g, c, -6, [(4, 157), (5.2, 153.6), (5, 151), (3, 149.4), (4.4, 146), (6.8, 142), (6.4, 138.6), (3.6, 135), (3.6, 133), (1.4, 131)]); windvaan(g, c, -6, 82, 134, 112, 26, 1); naaldje(g, c, -6, [(1, 104), (2.6, 99), (1.6, 93), (.4, 80)], STAAL)
    # De klok in een kast met zuiltjes, een fronton en consoles.
    g.vlak((c-33, 446, c+33, 504), 6, 8); klok_(g, c, 475, 30, 8, (262, .5), (68, .72), .62, STAAL, N, STAAL); [g.vlak(Polygon([(c+s*33, 475+t*29), (c+s*33, 475+t*14), (c+s*14, 475+t*29)]), 7.6, 0) or nop(g, c+s*28, 475+t*24.6, 2.6, 7.6, N) for s in (-1, 1) for t in (-1, 1)]
    kap_(g, c-36, c+36, 447.6, 'r1+1 k2+2.4 r1.6+1', 8, 10); g.geveltop(c-41, c+41, 443.4, 418.4, 'r1+1 r2.6+.8', 'r1+.6 k2+1.6 r.8+.4', 9, 6); g.vlak([(c-14, 424), (c-14, 418), (c-9, 416), (c-9, 409), (c-5, 407), (c-5, 401), (c+5, 401), (c+5, 407), (c+9, 409), (c+9, 416), (c+14, 418), (c+14, 424), (c, 419)], 7, 4); nop(g, c, 412, 2.8, 7, N); naaldje(g, c, 3, [(5, 402), (5, 400.4), (3, 399), (1.6, 397.4)]); bol(g, c, 392.4, 5, 5, hoog=5, uit=3); [balletje(g, c+s*34, 445, 5, 20) for s in (-1, 1)]
    for s in (-1, 1): g.draai(c+s*33.4, 503, 0, [(0, 3), (3, 3), (3.4, 2.2), (10, 2.8), (22, 2.2), (23, 3), (26, 3), (27, 2.2), (34, 2.6), (46, 2), (47, 2.8), (50, 3.2), (56, 3.4)], 9); g.consool(c+s*33.4-3, c+s*33.4+3, 509, 516, 10, 6, 0)
    kap_(g, c-36, c+36, 509.4, 'k2.6+2 r1+1 r1+.6 r2+2', 8, 10); [krul(g, c+s*10, 515, 4, s, 180 if s < 0 else 0, 1.5, .26, vloei([(c+s*27, 510.6), (c+s*22, 513), (c+s*17, 518), (c+s*10, 519)], 4), 1) for s in (-1, 1)]; g.vlak((c-4.6, 509, c+4.6, 520), 8, 8); rand_(g, (c-4.6, 509.6, c+4.6, 520), 'r1+1', 8); g.vlak([(c-4.6, 520), (c+4.6, 520), (c+3.4, 524), (c-3.4, 524)], 6, 8)
    # Doorgaande voetlijst met een triglievenfries.
    kap_(g, c-233, c+233, 608, 'r1.6+1 r2-1 r1.4+2.4 r2+1.4', 4, 16); kap_(g, c-233, c+233, 614, 'k2+1.6 r1+1 r2.4+1.4', 4, 16); g.vlak((c-233, 600, c+233, 627), 3, 16)
    for i in range(14): x = c-226.6+i*453.2/13; g.vlak((x-3.6, 614, x+3.6, 621.4), 5, 0)
    kap_(g, c-233, c+233, 627, 'r1.4+1 r1-.4 k2+1.4 r1+1', 3, 16)


# ---- Figuur 4 ----
def fig_4(g):
    # 4: tuitgevel in bergsteen met vlechtingen langs de dakrand, een schoorsteen en een gekoppeld venster onder een spitse ontlastingsboog.
    c = 713.4; x0, x1 = 632.6, 794.2; om = Polygon([(x0, 320), (x0, 296), (626, 292), (626, 275), (635, 275), (c-11, 134), (c+11, 134), (791.8, 275), (800.8, 275), (800.8, 292), (x1, 296), (x1, 320)]); lagen_ = [134+7.36*i for i in range(26)]
    bo, bi = spitsring(g, c, 238, 28, 204, 20.6, 211.6, 13, 1.4); V = box(c-23.6, 245, c+23.6, 296); lat, dw = box(c-30.4, 238, c+30.4, 245), box(c-30.4, 275, c+30.4, 283)
    # Voegen: de lagen lopen tot de vlechting langs de helling; de stootvoegen verspringen.
    kant = lambda y, s: c+s*(11+(y-134)*69.4/141-11.6); L = []
    for i, y in enumerate(lagen_):
        L.append((620, y, 806, y)); y2 = y+7.36; w = 17
        if y < 275: L += [(kant(y, s)-s*(2 if i % 2 else 6), y, kant(y, s)-s*(2 if i % 2 else 6), y2) for s in (-1, 1)]
        x = c-119+(w/2 if i % 2 else 0)
        while x < c+100: (abs(x-c) < abs(kant(y, 1)-c)-9 or y >= 275) and L.append((x, y, x, y2)); x += w
    _blokwerk(g, list(om.exterior.coords)[:-1], L, unary_union([bo, V, lat, dw]))
    g.vlak(bi, -3, 12)
    for x in (c-9.6, c-4.6, c+4.6, c+9.6): g.vlak(box(x-.7, 205, x+.7, 238).intersection(bi.buffer(-.4)), -1.6, 2)
    g.vlak((c-19, 226.6, c+19, 228), -1.8, 2); [g.vlak(v.buffer(-.2, join_style=2), 2, 14) for v in (lat, dw)]
    li = [(c-20.4, c-9.6), (c-5.2, c+5.2), (c+9.6, c+20.4)]; g.vlak(V, 0, 14, N, [dw, *[poort(p, q, 275, 249, 245.6) for p, q in li], *[box(p, 283, q, 293) for p, q in li]])
    for p, q in li: g.raam((p, 245.4, q, 275), [], [254], 1, -4, dikte=4, roede=1); g.raam((p, 283, q, 293), [], [], 1, -4, dikte=4)
    # De gebroken daklijn en de dekstenen.
    for s in (-1, 1):
        g.lijst([(c-4, 131), (c-78, 291)] if s < 0 else [(c+78, 291), (c+4, 131)], 'r1.4+3 r2.4 r1.4-1', 0, 0, N); g.vlak((min(c+s*87.4, c+s*79), 275, max(c+s*87.4, c+s*79), 291.6), 1.4, 14); g.vlak([(c+s*87.4, 291.6), (c+s*80.8, 303), (c+s*80.8, 306), (c+s*72, 306), (c+s*72, 291.6)][::1], .7, 14)
    g.vlak((c-11, 95, c+11, 134), 1, 15); kap_(g, c-11, c+11, 100, 'r1+1 r2.4+1 r1-.6', 1, 15); kap_(g, c-11, c+11, 117.4, 'r1.4+1 r2.4 r1-.6', 1, 15, links=2, rechts=2); [voeglijn(g, p, q, 1.2, .5) for p, q in (((c-11, 122), (c+11, 122)), ((c, 117.4), (c, 122)))]


# ---- Figuur 5 ----
def torentje(g, x, y0, y1, r, uit, spits_, voet=1):
    """Een hangtorentje van drie ronde staven met een kap, een windwijzer en een kraagsteen."""
    [mets_staaf(g, x+d*r, y0, y1, r*.42, uit+(1.6 if not d else 0)) for d in (-.62, 0, .62)]
    naaldje(g, x, uit-2, [(r+1.2, y0+1), (r+1.6, y0-1.6), (r+.6, y0-3), (r*.62, y0-5.6), (1.6, y0-8.4), (1.2, y0-11), (2.2, y0-13), (.8, y0-15.6)]); windvaan(g, x, uit-2, spits_, y0-10, spits_+7, 6)
    if voet: g.draai(x, y1+8, 0, [(0, .6), (1.4, 1.8), (3, 2), (4, r*.7), (7, r+.6), (8.4, r+1.4), (9.4, r+1.4)], uit-1)


def mets_staaf(g, x, y0, y1, r, uit): g.zet(BAK, 6, round(x, 1), round(-uit, 1), [round(v, 1) for i in range(int((y1-y0)/3)) for v in (r, g.H-y1+3*i+.2, r, g.H-y1+3*i+2.6, r-.3, g.H-y1+3*i+2.7, r-.3, g.H-y1+3*i+3.1)])


def fig_5(g):
    # 5: trapgevel met hangtorentjes, een gekoppeld venster, blinde bogen en gemetselde nissen.
    c = 892.6; T = 'r1+.8 k2+1.4 r1.4+.6'; trap = [(14, 154.6, 187.4), (32, 187, 218.4), (50, 218, 249.4), (72, 249, 320.4), (93.6, 320, 352.4), (115.6, 352, 386)]
    om = unary_union([box(c-w, a, c+w, e) for w, a, e in trap]+[box(c-137, 386, c+137, 418)]); W = box(c-21.4, 293, c+21.4, 364); bg = segment(c-24.6, c+24.6, 288, 275)
    boog_ = lambda cx, cy, r, a, d: Polygon([*cirkelboog(cx, cy, r+d, 90+a, 90-a, stap=4), *cirkelboog(cx, cy, r, 90-a, 90+a, stap=4)]).buffer(0)
    cx, cy, R, a = bg; B0 = boog_(cx, cy, R-1, a, 9.4); veld = Polygon([*cirkelboog(cx, cy, R-1, 90+a, 90-a, stap=4), (c+21.4, 293), (c-21.4, 293)]); kl = [(c+s*59.4, 1) for s in (-1, 1)]
    zij = [box(c+s*59.4-9, 331, c+s*59.4+9, 366) for s in (-1, 1)]; zb = [segment(c+s*59.4-10.6, c+s*59.4+10.6, 331, 326.6) for s in (-1, 1)]; ZB = [boog_(*z, 6) for z in zb]; nis = [c+d for d in (-94, -55.6, -16.8, 18.8, 57.8, 95.4)]; N_ = [box(x-6, 368.6, x+6, 382) for x in nis]; topje = poort(c-5.6, c+5.6, 270, 256, 251.6)
    bw = [(c+d, segment(c+d-25.4, c+d+25.4, 409, 400)) for d in (-91.6, -31.4, 33.4, 94.4)]; BW = [boog_(*z, 8.6) for _, z in bw]
    mets(g, om, [W, B0, veld, *zij, *ZB, *N_, topje, *BW, box(c-26, 288, c-21, 297), box(c+21, 288, c+26, 297), *[box(c+s*24-3, y, c+s*24+3, y+7) for s in (-1, 1) for y in (358,)]], banden=())
    [kap_(g, p, q, y, T, 0, 14) for p, q, y in ((c-14, c-8, 154.8), (c+8, c+14, 154.8), (c-32, c+32, 187.2), (c-50, c-31, 218.4), (c+31, c+50, 218.4), (c-72, c+72, 249.2), (c-93.6, c+93.6, 320.2), (c-115.6, c-92, 352.4), (c+92, c+115.6, 352.4), (c-137, c+137, 386.2), (c-137, c+137, 419))]
    waaier_(g, cx, cy, R-.6, R+8, 30, 90+a, 90-a, 1); g.vlak(veld, -2, 12, BAK)
    [waaier_(g, z[0], z[1], z[2]+.2, z[2]+5.8, 15, 90+z[3], 90-z[3], 1) for z in zb]; [waaier_(g, z[0], z[1], z[2]+.2, z[2]+8.4, 34, 90+z[3], 90-z[3], 1) for _, z in bw]
    # Het hoofdvenster met witte hoekblokken.
    [g.raam((p, y, q, e), [], [], 1.6, -4, dikte=4) for p, q in ((c-17.6, c-2.6), (c+2.6, c+17.6)) for y, e in ((293, 314.6), (321, 364))]; g.vlak(W, -1, 13, N, [poort(p, q, 314.6, 298, 295) for p, q in ((c-17.6, c-2.6), (c+2.6, c+17.6))]+[poort(p, q, 364, 325, 322) for p, q in ((c-17.6, c-2.6), (c+2.6, c+17.6))]); [g.vlak((c+s*24-3.4, y, c+s*24+3.4, y+6), 1, 13) for s in (-1, 1) for y in (291.4, 358.6)]; g.vlak((c-24, 364, c+24, 368), 2.4, 14)
    for x, z in zip((c-59.4, c+59.4), zij): g.raam((x-8.6, 334, x+8.6, 364.6), [], [346], 1.6, -4, dikte=4); g.vlak(z, -1, 12, BAK, [box(x-8.6, 336, x+8.6, 364.6)]); g.vlak((x-10.4, 364.6, x+10.4, 368), 2, 14)
    g.vlak(topje.buffer(.2), -6, 10, GLAS); g.vlak((c-8, 270, c+8, 273.6), 1.6, 14)
    for x in nis: q = poort(x-2.6, x+2.6, 382, 374, 371.4); g.vlak((x-6, 368.6, x+6, 382), 0, 12, WIT, [q]); g.vlak(q.buffer(.2), -5, 9, GLAS); [voeglijn(g, (x+s*3, 372), (x+s*5.4, 369.6), .1, .4) for s in (-1, 1)]
    [anker(g, x, y, y+20, (y+5, 5.4), (y+11, 3)) for x, y in ((c-42, 254), (c+42, 254), (c-63.4, 391), (c, 391), (c+64, 391))]
    # De torentjes: in het midden en op de hoeken.
    mets(g, (c-8, 139, c+8, 219), uit=1.6); [mets_staaf(g, c+d, 140, 217, 2.4, 2.4) for d in (-5.8, 0, 5.8)]; g.draai(c, 229, 0, [(0, .6), (1.4, 2), (4, 2.6), (6, 5), (9, 8.6), (10.6, 10), (12, 10)], 0); naaldje(g, c, -4, [(9, 141), (10, 139), (9.6, 137), (7, 134.6), (2.4, 132), (1.4, 129), (3.4, 126.6), (3, 124.6), (1, 122)]); windvaan(g, c, -4, 92, 124, 100.6, 9); bol(g, c-2.6, 116.4, 2.6, 2.6, hoog=2, uit=-4, mat=STAAL); bol(g, c+2.6, 116.4, 2.6, 2.6, hoog=2, uit=-4, mat=STAAL)
    [torentje(g, c+s*60.8, 239, 292, 8.6, 3, 203) for s in (-1, 1)]; [torentje(g, c+s*126, 374, 417, 9, 3, 338) for s in (-1, 1)]
    # Beneden: de aanzet van de vensters onder de bogen.
    P = [(c-137, c-117.4), (c-73, c-53.4), (c-8.6, c+8.6), (c+53.4, c+73), (c+117.4, c+137)]
    for p, q in P: mets(g, (p, 419, q, 437)); [g.vlak((min(x, x+s*4), 419, max(x, x+s*4), 422.6), 1.4, 13) for x, s in ((p, -1), (q, 1)) if abs(x-c) < 130]
    for (_, p), (q, _) in zip(P, P[1:]): m = (p+q)/2; g.vlak((p, 419, q, 437), -1.4, 12, N, [poort(p+3, m-2.4, 437.1, 425, 422), poort(m+2.4, q-3, 437.1, 425, 422)]); [g.raam((x0, 421.6, x1, 437), [], [], 1.4, -4.6, dikte=4) for x0, x1 in ((p+3, m-2.4), (m+2.4, q-3))]


# ---- Figuur 6 ----
def zuiltop(g, x, voet, uit, h, r):
    """Een kort zuiltje met een spiraalgroef en een kegelvormige punt (figuur 6)."""
    k = h/32; g.vlak((x-r*1.4, voet-7*k, x+r*1.4, voet), uit+r*1.4, -uit+r*1.4); naaldje(g, x, uit, [(r*1.4, voet-7*k), (r*1.3, voet-8.6*k), (r*1.05, voet-10*k), (r*1.1, voet-11.6*k), (r*.86, voet-12.4*k)])
    g.draai(x, voet-12*k, 0, [(0, r*.86), (13*k, r*.86), (13.4*k, r*1.1), (16*k, r*1.14), (17*k, r), (20*k, r*.4), (21*k, 0)], uit, None, (8, .1)); [steel(g, [(x-r*.7, voet-(13+4*i)*k), (x+r*.7, voet-(16+4*i)*k)], .5, .5, uit+r*.6, 1.2) for i in range(3)]


def fig_6(g):
    # 6: bergstenen tuitgevel met schouders, een rond venster onder een spitsboog en gekoppelde lichten.
    c = 154.4; om = [(143.6, 521), (143.6, 497), (165, 497), (165, 521), (188, 567), (184, 571), (184, 666), (148, 667), (148, 681), (139, 681), (139, 687), (134, 687), (126, 700), (124, 727), (66, 727), (66, 697), (61, 693), (61, 660), (77, 660), (102, 606), (102, 583), (114, 583)]
    R = Point(c, 579.6); bo, bi = spitsring(g, c, 594, 28.4, 546.4, 21, 555.4, 17); st = Polygon([(c-21, 598), (c+21, 598), (c+21, 608), *cirkelboog(c, 660, 57, 111.6, 68.4, stap=4)[::-1], (c-21, 608)]).buffer(0); V = box(c-20.4, 602, c+20.4, 662); B2, b2 = spitsring(g, 105, 680, 20.6, 648.4, 14, 656, 11); D = box(92, 693, 119.4, 727)
    L = []
    for i in range(41):
        y = 497+5.62*i; L.append((56, y, 192, y)); x = 57+(6.5 if i % 2 else 0)
        while x < 192: L.append((x, y, x, y+5.62)); x += 13
    _blokwerk(g, om, L, unary_union([bo, st, V, B2, box(98, 680.6, 113, 686), box(91, 686, 120.4, 693.4), D]))
    g.vlak(bi, -1, 12, N, [R.buffer(12.6, quad_segs=12)]); kring(g, c, 579.6, 12.4, 'r1.4-1 k2+2 r2+.6 r1.4-1', -.4); g.vlak(R.buffer(12.8, quad_segs=12), -6, 10, GLAS); hoepel(g, c, 579.6, 10.6, 12.8, -4, 3, HOUT); g.vlak((c-23, 593.4, c+23, 598), 1.2, 14)
    for j in range(11): a0, a1 = 111.6-43.2*j/11, 111.6-43.2*(j+1)/11; q = Polygon([(c+57*math.cos(math.radians(a)), 660-57*math.sin(math.radians(a))) for a in (a0, a1)]+[(c-21+42*(j+1)/11, 598.2), (c-21+42*j/11, 598.2)]); g.vlak(q.buffer(-.3, join_style=2), 1, 14)
    kop_ = lambda x: Polygon([(x-7.6, 657), (x-7.6, 621), (x-7, 616.6), (x-4, 614.4), (x-3.4, 612), *cirkelboog(x, 611, 3.4, 180, 0, stap=20), (x+3.4, 612), (x+4, 614.4), (x+7, 616.6), (x+7.6, 621), (x+7.6, 657)]).buffer(0); O = [kop_(c-9.8), kop_(c+9.8)]
    g.vlak(V.difference(Polygon(cirkelboog(c, 660, 57, 111.6, 68.4, stap=4)+[(c+21, 600), (c-21, 600)]).buffer(0)), -.6, 13, N, O); [g.vlak(o.buffer(.3), -6, 10, GLAS) or rand_(g, o.buffer(.1), 'r1.2+1', -5.6, 1, HOUT) or g.vlak((o.bounds[0], 620.6, o.bounds[2], 622), -4.4, 4, HOUT) for o in O]; g.vlak((c-1.2, 626, c+1.2, 657), 1, 6); kap_(g, c-21, c+21, 665.6, 'r1.4+1 r1-.4 k2+1.4 r2+1', 0, 14)
    g.vlak(b2, -.6, 12); g.vlak([(98, 681), (113, 681), (117, 686), (94, 686)], 1, 14); [g.vlak(Polygon([(91+29.4*j/7, 686.2), (91+29.4*(j+1)/7, 686.2), (92+27.4*(j+1)/7, 693.2), (92+27.4*j/7, 693.2)]).buffer(-.3, join_style=2), 1, 14) for j in range(7)]; g.vlak(D, -7, 11, HOUT); [g.vlak((x, 694, x+.8, 727), -6, 2, HOUT) for x in (98, 105, 112)]
    # Dekstenen, schouders en de drie zuiltjes.
    dekrand(g, (114, 583), (143, 521), 5.4, 'r1.2+1.4 r1.6-.6', 1.4, 14); dekrand(g, (188.4, 567), (165.6, 521), 5.4, 'r1.2+1.4 r1.6-.6', 1.4, 14); dekrand(g, (77.4, 660), (101.6, 606), 5.4, 'r1.2+1.4 r1.6-.6', 1.4, 14)
    g.vlak((102, 583, 107.4, 607), 1.4, 14); kap_(g, 102, 117, 587, 'r1.4+1 r1.8+1', 1, 14, rechts=0); kap_(g, 61, 80, 664, 'r1.4+1 r2+1', 1, 14, rechts=0); [g.vlak((a, 497, a+4.4, 521), 1.6, 14) for a in (143.6, 160.6)]; kap_(g, 143.6, 165, 500.6, 'r1.4+1 r2+1', 1.4, 14); g.vlak([(61, 688), (61, 693), (66, 697), (72, 697), (72, 688)], 1, 14)
    zuiltop(g, 154.4, 497, -7, 34, 5); zuiltop(g, 108.4, 583, -7, 32, 3.7); zuiltop(g, 68.6, 660, -7, 32, 3.7)


# ---- Figuur 7 ----
def speld(g, x, Y, uit=-5):
    """De naald met bol en ijzeren spits van figuur 7; Y is het hart van het blokje eronder."""
    g.vlak((x-5.4, Y-14.4, x+5.4, Y-12), uit+5.4, -uit+5.4); obelisk(g, x, uit, 1.4, Y-39, 4.6, Y-14, dik=1); naaldje(g, x, uit, [(5, Y-12), (3, Y-10), (2.6, Y-8.4), (4.8, Y-6), (4.8, Y-4)]); naaldje(g, x, uit, [(1.6, Y-39), (1.2, Y-46), (3, Y-49), (3, Y-52), (1, Y-55), (.8, Y-59)]); bol(g, x, Y-61, 2.3, 2.3, hoog=2.3, uit=uit); steel(g, [(x, Y-63), (x, Y-80)], .5, .25, uit, 1.2, STAAL)


def zijrol(g, x, y, onder, muur, boven, vx, vy, r):
    """Het bandwerk naast een trap van figuur 7: een blokje onder de naald, een ring, een krul naar buiten en een band naar de muur."""
    X, Y = x+14, y+16; B = lambda p, b=5.6: LineString(p).buffer(b/2, cap_style=2, join_style=1); w = vloei(boven, 5)
    q = unary_union([box(x-5, y-5, x+5, y+5), Point(x-5.6, y).buffer(2.4), box(x, y-2.8, muur, y+2.8), box(x-2.8, y, x+2.8, Y), box(x-4, Y-2.8, X, Y+2.8), box(X-2.8, Y-10, X+2.8, onder), Point(X, Y).buffer(5), B(w)]).difference(unary_union([Point(X, Y).buffer(2.6)]))
    for d in delen(q.intersection(box(0, 0, muur, onder))): g.vlak(d, -1, 10); rand_(g, d.buffer(-.01).simplify(.04), 'r.8+.9', -1)
    kring(g, X, Y, 2.5, 'r1.4+1.2 r.8-.6', -1); g.piramide([(x-3, y-3), (x+3, y-3), (x+3, y+3), (x-3, y+3)], 1, 2) if hasattr(g, 'piramide') else piramide(g, [(x-3, y-3), (x+3, y-3), (x+3, y+3), (x-3, y+3)], -1, 2.4); krul(g, vx, vy, r, -1, 90, 1.6, .34, vloei([(x-2, Y), (x-6, Y-.6), (vx+1, vy-r)], 4), -2)


def fig_7(g):
    # 7: het slot met de klok: vier trappen met bandwerk en naalden, een klokkenstoel onder een open segment en een balustrade met jaartallen.
    c = 242; B4 = 'r1+1 k2+2 r1+1 r1.6+1.6'
    # De klokkenstoel.
    P = poort(c-11.6, c+11.6, 685, 633, 621.4); w_ = box(225, 604, 259, 633).difference(Point(c, 633).buffer(11.6, quad_segs=12)); W = Polygon([(224, 604), (260, 604), (254.6, 628), (229.4, 628)]); ban = [(634.4, 638), (648.6, 653.4), (663.6, 669)]
    mets(g, (209, 608, 275, 685), [P, W], banden=ban); waaier_(g, c, 633, 12, 34, 19, 168, 12, .8, 13, buiten=W.difference(Point(c, 633).buffer(12, quad_segs=12)))
    for x0, x1 in ((209, 216.4), (222.6, 229.6), (254.4, 261.4), (267.6, 275)): mets(g, (x0, 609, x1, 682), banden=ban, uit=2.6, diep=0, strek=7.4); kap_(g, x0, x1, 685, 'r2.6+1.4 r1.4-.6', 2.6, 1)
    kap_(g, 209, 275, 609, 'r1+1 r1.4-.6 k2.4+2.4 r1.4+1', 2, 14); kap_(g, 209, 275, 601.4, 'r1.4+1 r1.4+.8 k2+1.4 r1+.6', 1, 14); g.vlak((210.4, 583, 273.6, 596), 0, 14); mets(g, (224.6, 584, 259.4, 595.4), uit=1, diep=0)
    for s in (-1, 1): q = (c+s*24.6-7, 584, c+s*24.6+7, 595.4); g.vlak(q, 2, 0); rand_(g, q, 'r1+.8', 2); [nop(g, c+s*24.6+a, 589.7+e, r, 2, N) for a, e, r in ((0, 0, 2.6), (-4.4, -3.4, 1), (4.4, -3.4, 1), (-4.4, 3.4, 1), (4.4, 3.4, 1))]
    kap_(g, 210.4, 273.6, 583.4, 'r1+1 k2.4+3 r1+1 r1.6+2 r1.6+1', 0, 14); hals(g, c, 7, [(9.6, 638), (9.4, 636.6), (6.6, 632), (5, 626), (4.4, 621.6), (2.6, 619), (1.6, 617.6), (1.6, 615)], STAAL, 3); g.vlak((c-1, 610, c+1, 617), -6, 8, STAAL); bol(g, c, 639, 1.8, 1.8, hoog=1.8, uit=-7, mat=STAAL)
    def segment7():
        bg = vloei([(200.6, 576), (203.6, 568), (208.6, 560.6), (215, 555.6), (221, 553.6), (225.4, 553)], 4); g.lijst(bg, 'r1+1 r2.4+1 r1.6+.8', 1, 0, N, 10); krul(g, 225.6, 557, 4.2, 1, 90, 1.5, .3, uit=1)
        ty = Polygon([*[(x+1, y+1.4) for x, y in bg], (227, 562), *vloei([(222, 561), (221.4, 566), (226, 570.4), (232, 569.6), (235.4, 564), (235.6, 559)], 4), (c, 559), (c, 576.4), (201, 576.4)]).buffer(0); g.vlak(ty, 0, 10); g.lijst(vloei([(221.8, 561.4), (221.4, 566), (226, 570.4), (232, 569.6), (235.4, 564), (235.6, 559)], 4)[::-1], 'r1+.8', 0, 0)
    beide(g, c, segment7); g.vlak((c-5, 552, c+5, 576), 1.4, 12); [g.vlak((c-5, y, c+5, y+1.4), 2.6, 0) for y in (561, 564)]; kap_(g, c-5, c+5, 554, 'r1+1 k1.6+2 r1.4+1', 1.4, 11, links=2, rechts=2); naaldje(g, c, -5, [(5, 550), (5, 547), (3, 546), (2, 543.4), (4, 541), (9, 538.4), (10, 536.4), (10, 535), (3.4, 534), (1.6, 532.6), (3, 530.6), (2, 529.6)])
    def vaan(x, y, r, h):
        bol(g, x, y, r, r, hoog=r, uit=-5); [steel(g, [(x+a*r, y+e*r), (x+a*(r+h), y+e*(r+h))], .5, .5, -5, 1.2, STAAL) or steel(g, [(x+a*(r+h-3), y+e*(r+h-3)), (x+a*(r+h+1), y+e*(r+h+1))], 1.5, .2, -5, 1, STAAL) for a, e in ((-1, 0), (1, 0), (0, -1))]
    vaan(c, 525.4, 4.6, 6)
    # De drie trappen met hun bandwerk, hoekblokken en ankers.
    T = [(63.4, 690, 745, [(690, 704.6), (714, 720), (728, 734.6)], 8.6), (96.4, 750, 806, [(750, 753), (761, 767), (776, 782), (792, 797.6)], 9), (128.6, 811, 868, [(820, 826), (836.6, 842), (852, 857)], 9)]; kl = box(c-41, 767, c+41, 857.6); hang = [box(c+s*23.4-6, 699, c+s*23.4+6, 722) for s in (-1, 1)]
    for w, y0, y1, bd, q in T:
        z = []; y = y0
        for a, e in [*bd, (y1, y1)]: z += [(y, a)] if a-y > 1 else []; y = e
        H = [box(min(c+s*w, c+s*(w-q+i%2*2)), a, max(c+s*w, c+s*(w-q+i%2*2)), e) for s in (-1, 1) for i, (a, e) in enumerate(z)]; [g.vlak(h.buffer(-.3, join_style=2), .5, 14) for h in H]
        mets(g, (c-w, y0, c+w, y1), [*H, *([kl] if y0 > 740 else hang)], banden=bd)
    kap_(g, c-63.4, c+63.4, 692, B4, 1, 14); [kap_(g, *((c-w-1, c-w+a) if s < 0 else (c+w-a, c+w+1)), y, 'r1+1 k2.4+3 r1.6+1.6', 1, 14) for w, a, y in ((96.4, 42, 751), (128.6, 40, 812)) for s in (-1, 1)]
    for a, e in ((-53.4, -33.4), (-30.4, -16), (-12, 13.4), (17, 31), (34, 53)): q = (c+a, 693.4, c+e, 698); g.vlak(q, 1.4, 0); rand_(g, q, 'r1+1', 1.4)
    for x in (c-23.4, c+23.4):
        g.vlak((x-8, 699, x+8, 704), 6, 8); kap_(g, x-7, x+7, 707, 'k2.6+2 r1+1 r1.6+1', 4, 8); wigsteen(g, (x-8, x+8), (x-4.6, x+4.6), [(7, 705), (6, 710), (2, 716)], 3); naaldje(g, x, 0, [(0, 722), (1.4, 720.6), (2.6, 718), (3.6, 715.6), (3.6, 714.6)]); g.vlak([(x-2, 723.6), (x+2, 723.6), (x+.7, 745), (x-.7, 745)], 2, 8, STAAL)
    def rechts_():
        zijrol(g, 185.5, 651, 685, 209.4, [(199.5, 661), (199.5, 648), (203, 638), (209.4, 634.6)], 183.4, 675, 9); speld(g, 185.5, 651)
        zijrol(g, 153.6, 718.4, 745.6, 179, [(167.6, 728), (166.6, 713), (173, 703), (176.6, 694)], 148.6, 738, 7.4); speld(g, 153.6, 718.4); krul(g, 178.4, 694.6, 3, 1, 180, 1.3, .32, uit=-1)
        zijrol(g, 121.4, 779, 806.4, 146, [(135.4, 789), (134.4, 774), (140, 765), (141, 757)], 117, 799, 7.4); speld(g, 121.4, 779); krul(g, 143, 757, 3, 1, 180, 1.3, .32, uit=-1); g.consool(104, 112, 811, 819, 4, 1, 0)
        for x, y0, y1 in ((c-58.4, 759, 806), (c-77, 818, 858)):
            h = y1-y0; anker(g, x, y0, y1, uit=1); [bol(g, x+a*r, y0+t*h, r*.8, r, hoog=1.6, uit=2, mat=STAAL) for t, r in ((.1, 2.6), (.24, 3.6), (.52, 4.2), (.88, 2.8)) for a in (-1, 1)]; [krul(g, x+s_*3, y0+h*.36, 3, s_, 270, 1.2, .3, uit=2, mat=STAAL) for s_ in (-1, 1)]
        # De hoeknaald op de balustrade.
        x = 91; g.vlak((82.6, 860, 99.4, 867.4), 4, 13); naaldje(g, x, -4, [(8, 860), (7, 857), (4, 853), (3.6, 851), (8, 850), (13.6, 847.6), (15.4, 844.6), (15.4, 842.4), (9, 841), (7.6, 838), (8.4, 836)]); [bloemblad(g, x+15*math.sin(math.radians(a)), 849.6, 7.4, 4, 0, 1, -4+13*math.cos(math.radians(a)), .1) for a in range(-75, 76, 25)]; obelisk(g, x, -4, 3, 787, 7, 832.6, dik=2); g.vlak((x-8, 832.4, x+8, 836), 4, 12); kring(g, x, 812.4, 3.4, 'r1+1.4 r1-.6', 2); g.vlak([(x-1.6, 791), (x+1.6, 791), (x+2.6, 806), (x-2.6, 806)], 2, 1); g.vlak([(x-3.2, 819), (x+3.2, 819), (x+4.4, 829), (x-4.4, 829)], 2.4, 1); naaldje(g, x, -4, [(3.4, 788), (3.4, 786), (1.8, 784.6), (1.8, 782.4)]); vaan(x, 778, 4.4, 4.4)
    beide(g, c, rechts_)
    # Het klokpaneel met schelp, slingers en een gevleugeld kopje.
    K = Polygon([(c-41, 767), (c-24, 767), (c-24, 771.6), (c+24, 771.6), (c+24, 767), (c+41, 767), (c+41, 857.4), (c-41, 857.4)]); g.vlak(K, 2, 12); rand_(g, K, 'r1.4+1.6 r1.4-1 r1.6+1 r1-1', 2); klok_(g, c+1.4, 814, 28, 3.4, (302, .52), (184, .72), .7)
    kring(g, c+1.4, 814, 28, 'k1.6+1.4 r1', 3); g.samen(lambda: [slinger(g, c+s*34, 773.6, c+s*8, 772, 8, 4, 3) for s in (-1, 1)]); waaierblad(g, c, 768, 14, 7, 5, 0, 3); bol(g, c, 772, 5, 5, hoog=5, uit=4); [krul(g, c+s*5.6, 767.6, 3, s, 270, 1.2, .3, uit=4) for s in (-1, 1)]; [krul(g, c+s*37, y, 3.4, s, b if s > 0 else 180-b, 1.2, .3, uit=4) for s in (-1, 1) for y, b in ((810, 90), (820, 270))]
    [steel(g, vloei([(c+s*38, 826), (c+s*33, 842), (c+s*22, 855), (c+s*8, 862)], 5), 1.6, 1, 3, 1.3) for s in (-1, 1)]; g.samen(lambda: [vleugel(g, c+s*7, 848, 24, 12, s, 4, 22, rijen=2) for s in (-1, 1)]); kop(g, c+1, 849, 13, 6, 'krul')
    # De balustrade met drie opschriften en vier panelen van bandwerk.
    pan = [box(c+d-7.4, 875, c+d+7.4, 909) for d in (-150, -48.4, 51.6, 154.4)]; naam = box(c-34, 874, c+41, 909.4)
    mets(g, (73, 873.6, 415.6, 909.6), [*pan, naam], laag=3.4); kap_(g, 73, 415.6, 875, 'r1+1 k2+2 r1+1 r3+1.4', 0, 14); kap_(g, 73, 415.6, 913, 'r1.6+1.6 r2-.8', 0, 14); g.vlak((70, 912.6, 418, 934), 1.4, 14); [voeglijn(g, (x, 913), (x, 932), 1.5, .5) for x in (81, 103.6, 182.6, 206, 283.6, 307, 385.6, 408.6)]; kap_(g, 70, 418, 940, 'r1.4+2 r2-1 r1.4+1.4 r1-1', 1, 14)
    for q in pan:
        x = (q.bounds[0]+q.bounds[2])/2; g.vlak(q, .6, 12); v = unary_union([Point(x, y).buffer(r, quad_segs=8) for y, r in ((881, 3.6), (892, 4.4), (903, 3.6))]+[LineString([(x+s*a, y0), (x+s*e, y1)]).buffer(1.1) for s in (-1, 1) for a, y0, e, y1 in ((6, 876.4, 2, 881), (5, 886.4, 2.4, 890), (5, 897.4, 2.4, 894), (6, 907.6, 2, 903), (0, 877, 0, 907), (6, 886.4, 6, 897.4))]).difference(unary_union([Point(x, y).buffer(r) for y, r in ((881, 1.4), (892, 2), (903, 1.4))])).intersection(q); [g.vlak(d, 2, 0) for d in delen(v)]
    for x, t in ((143, '1876'), (345, '1879')):
        T7 = unary_union([box(x-21, 885.4, x+21, 899.4), Point(x-22, 892.4).buffer(5, quad_segs=6), Point(x+22, 892.4).buffer(5, quad_segs=6)]); g.vlak(T7, 1.6, 0); rand_(g, T7.simplify(.02), 'r1+1', 1.6); schrift(g, t, x-11.4, x+11.4, 896.4, 8, 1.6, .9, ZWART); waaierblad(g, x, 885, 6, 5, 1.6); [krul(g, x+s*9, 882.6, 2.6, -s, 90, 1.2, .3, [(x+s*20, 884.6), (x+s*14, 882)], 1.6) or krul(g, x+s*5, 902, 2.4, s, 270, 1.2, .3, [(x+s*15, 900.6), (x+s*10, 903)], 1.6) for s in (-1, 1)]
    x = c+2.6; g.vlak(naam, .8, 12); T7 = unary_union([box(x-26, 883.4, x+26, 899.6), Point(x-26.6, 891.5).buffer(4.6, quad_segs=6), Point(x+26.6, 891.5).buffer(4.6, quad_segs=6)]); g.vlak(T7, 2.4, 0); rand_(g, T7.simplify(.02), 'r1.4+1.6', 2.4); schrift(g, 'OUD WASSENAAR', x-24.4, x+24.4, 894.6, 6.6, 2.4, .9, ZWART); waaierblad(g, x, 883, 8.6, 7, 2.4)
    for s in (-1, 1):
        steel(g, vloei([(x+s*16, 878), (x+s*22, 878.6), (x+s*29, 877), (x+s*34, 881), (x+s*31, 886.6), (x+s*34, 894), (x+s*31, 903), (x+s*26, 909)], 5), 1.4, 1.6, 1, 1.3); bol(g, x+s*31, 879, 5, 3, 3, s*20, hoog=4, uit=1); bol(g, x+s*37, 877, 2.4, 1.2, 1.2, -s*30, hoog=2, uit=1); krul(g, x+s*33, 887.6, 3.6, -s, 270, 1.3, .3, uit=1); krul(g, x+s*8, 905, 3, s, 180 if s > 0 else 0, 1.3, .3, [(x+s*27, 906.6), (x+s*18, 903.4)], 1.4); slinger(g, x+s*27, 911, x+s*3, 911, 11, 6, 2); [bol(g, x+s*27, 915+4*i, 2.6-.5*i, 3, hoog=2.4, uit=2) for i in range(4)]
    [bol(g, x, 914+4*i, 2.6-.4*i, 3, hoog=2.4, uit=2) for i in range(4)]


# ---- Figuur 9 ----
def vlechting(g, p, q, breed, steen, uit=0, diep=12):
    """Vlechtwerk: een strook baksteen haaks op de helling van p (onder) naar q (boven), aan de rechterkant ervan."""
    L = math.dist(p, q); d = ((q[0]-p[0])/L, (q[1]-p[1])/L); n = (-d[1], d[0]); n = n if n[0] > 0 else (-n[0], -n[1]); m = round(L/steen); f = lambda a, e: (p[0]+d[0]*a+n[0]*e, p[1]+d[1]*a+n[1]*e); s_ = L/m
    for i in range(m):
        for a, e in (((0, breed),) if i % 2 else ((0, breed/2), (breed/2, breed))): g.vlak([f(i*s_+.3, a+.3), f((i+1)*s_-.3, a+.3), f((i+1)*s_-.3, e-.3), f(i*s_+.3, e-.3)], uit, diep, BAK)
    v = [f(0, .4), f(L, .4), f(L, breed-.4), f(0, breed-.4)]; g.vlak(v, uit-1, diep-1, MORTEL); return Polygon([f(-1, 0), f(L+1, 0), f(L+1, breed), f(-1, breed)])


def masker_9(g, x, top, voet, uit):
    """Het grijnzende bladmasker in de bekroning van figuur 9."""
    m = (top+voet)/2-1; k = Klei((x-15, top-1, x+15, voet+1), .5)
    for a, l in ((-150, 17), (150, 17), (-172, 20), (172, 20), (180, 22), (-120, 15), (120, 15), (-90, 13), (90, 13), (-60, 14), (60, 14), (-32, 18), (32, 18), (-10, 19), (10, 19)):
        w = math.radians(a); k.blad(vloei([(x+5*math.sin(w), m-7*math.cos(w)), (x+l*.62*math.sin(w), m-l*.8*math.cos(w)), (x+(l*.8)*math.sin(w+.12), m-l*1.1*math.cos(w+.12))], 4), 6.4, 4.6, 1)
    k.bol(x, m, 9.4, 12, 8, 0, 0, .45).gezicht(x, m-9, m+10, 9, 0); [k.bol(x+s*4.4, m-5.6, 3.6, 1.6, 9.4, s*18, 0, .7).bol(x+s*5, m+3.4, 3, 2.6, 8.6, 0, 0, .7) for s in (-1, 1)]; [k.streng(vloei([(x+s*1.4, m+5), (x+s*5, m+6), (x+s*9, m+3.6)], 4), 2.6, 8.8, 0, 1.6) for s in (-1, 1)]; k.klaar(g, uit, N, .5)


def fig_9(g):
    # 9: baksteengevel met vlechtwerk langs een zware deklijst, een bekroning met segment en smeedwerk; de rechterhelft is weggelaten zoals op de plaat.
    c = 846.4; pb, qb = (712.4, 846), (818, 656); pv, qv = (722.4, 851), (829.6, 659.6)
    V = vlechting(g, (716.4, 848), (822.6, 657), 13.4, 3.3); deur = Polygon([(816, 762), (816, 710), (870, 680), (870, 762), (828, 762), (828, 800), (817.4, 800), (817.4, 762)]); paneel = box(759.4, 796, 815.6, 824); band = Polygon([(770, 751), (816, 751), (816, 764), (763, 764)])
    muur = Polygon([(818, 672), (866, 672), (866, 708), (862, 712), (862, 800), (818, 800), (814, 830), (806, 861), (716, 861)]); bk = box(676.6, 868, 714, 936); links = box(714, 861, 734, 936); strek_ = Polygon([(720, 906), (764, 906), (764, 921), (733, 921)])
    kr = Point(755, 884).buffer(17, quad_segs=10); mets(g, unary_union([muur, box(724, 861, 806, 862)]).buffer(0), [V, deur, paneel, band], laag=3.6); mets(g, (714, 862, 735, 936), [strek_], laag=3.6); g.vlak(band, 1, 12)
    # De deklijst met het blok halverwege.
    for p, q in (((711.6, 846), (752.4, 772.6)), ((763.8, 752), (817, 656.4))): dekrand(g, p, q, 5, 'r1.6+1.6 r1.8 r1.4-.8', 3, 14)
    blok = Polygon([(755, 745), (763, 744.4), (772.6, 750), (767, 762), (763.6, 762), (755, 757)]); g.vlak(blok, 5, 14); rand_(g, blok, 'r1.2+1 r1-.6', 5); g.vlak((755, 738.6, 767, 745), 4, 12); kap_(g, 755.4, 766.6, 741, 'r1.4+1', 4, 12); naaldje(g, 761.4, -2, [(3, 740), (3.4, 738), (2, 737), (2.4, 735)]); bol(g, 761.4, 727.6, 7.4, 7.4, hoog=7.4, uit=-2); naaldje(g, 761.4, -2, [(3.4, 720.6), (3.4, 719.4), (2.8, 718.6), (0, 695)])
    # De bekroning.
    P = box(829.6, 586.4, 863.4, 638); g.vlak((822, 580, 870.6, 645), 1, 14, N, [P.buffer(-.5)]); g.vlak(P, -1.4, 10); rand_(g, P, 'r1+1.4 r1.6-.8 r1.4+.6 r1-1.4', 1); masker_9(g, c, 589, 635, -1.4)
    g.vlak((821, 645, 871.6, 649.6), 1.6, 14); Q = box(826.6, 650, 867.4, 672.6); g.vlak(Q, 2, 14); rand_(g, Q, 'r1.2+1 r1-1.6', 2); kring(g, c, 662, 5.4, 'r1.4+1.6 r1-.8', 1); [krul(g, c+s*11, 658, 4, s, 270, 1.3, .3, uit=1) or bloemblad(g, c+s*7, 667, 10, 5, s*60, 1.8, 1) or bloemblad(g, c+s*8, 655, 9, 4, s*110, 1.6, 1) for s in (-1, 1)]
    for s in (-1, 1): krul(g, c+s*28.6, 641.4, 5, -s, 0 if s > 0 else 180, 1.5, .26, vloei([(c+s*28, 664), (c+s*29, 656), (c+s*33.4, 648)], 4), 0)
    kap_(g, 822, 870.6, 580.6, 'r1+1 k3+3 r1+1 r2+1.4 r1+1 r2.4+2', 1, 14); f = segment(c-31, c+31, 571, 555.4); bg = cirkelboog(f[0], f[1], f[2], 90+f[3], 90-f[3], stap=4); g.lijst(bg, 'r1+1 r2.4+1 r1+.8', 4, 3, N, 16); h = segment(c-24, c+24, 571, 561.4); g.vlak(Polygon([*bg, (c+31, 571.4), (c-31, 571.4)]).buffer(0), 2, 13); g.lijst(cirkelboog(h[0], h[1], h[2], 90+h[3], 90-h[3], stap=5), 'r1.4+1.4 r1-1', 2, 3)
    for s in (-1, 1):
        steel(g, vloei([(c+s*16, 552), (c+s*15.6, 541), (c+s*13, 531), (c+s*6, 523), (c, 517)], 6), .9, .9, -4, 1.2, STAAL); krul(g, c+s*7.6, 543.6, 5, -s, 90, 1.6, .2, vloei([(c, 536), (c+s*3, 538.6)], 3), -4, STAAL); krul(g, c+s*21.6, 549, 3.4, s, 180 if s > 0 else 0, 1.4, .24, [(c+s*15.6, 553)], -4, STAAL); [bloemblad(g, c, 540, l, 3, s*a, 1, -3.6, .4, STAAL) for l, a in ((12, 14), (9, 40))]; steel(g, vloei([(c+s*1, 516), (c+s*5, 512), (c+s*8, 514), (c+s*13, 509)], 4), .6, .3, -4, 1.2, STAAL)
    steel(g, [(c, 553), (c, 462)], .9, .7, -4, 1.2, STAAL); bloemblad(g, c, 551, 18, 5, 0, 1.6, -3.4, .5, STAAL); bol(g, c, 517, 2.8, 2, hoog=2, uit=-4, mat=STAAL); kring(g, c, 492, 1.8, 'r1.2+1', -3.4, STAAL); [g.vlak(p, -3, 4, STAAL) for p in ([(c-22, 464.6), (c+22, 464.6), (c+22, 466.4), (c-22, 466.4)], [(c+22, 463.4), (c+29, 465.6), (c+22, 467.6)], [(c-9, 466), (c+14, 466), (c+14, 475.6), (c-9, 475.6)])]
    # Deuromlijsting met een klein fronton, afgebroken waar de plaat ophoudt.
    g.vlak((816, 727, 862, 751), 2, 12); g.vlak([(819, 729), (846.6, 713), (862, 722), (862, 729)], 2.2, 12); g.lijst([(817, 729.6), (846.6, 712.6), (862, 721.4)], 'r1+.8 r2+.8 r1+.8 r1.6+.8', 3, 6, N, 14); kap_(g, 819, 862, 734, 'r1+1 k2+2 r1.6+1', 3, 12, links=2, rechts=0); g.vlak((824, 739.6, 862, 761), 2.6, 12); g.lijst([(824, 800), (824, 762), (862, 762)], 'r1.4+1.6 r2-.6 r1.4+1.4 r1.6-1', 1, 0, N, 3); rand_(g, (831, 744, 860, 756), 'r1+1.2 r1-.6', 2.6); [krul(g, 838+a, 750, 2.6, k, 90, 1.3, .3, uit=2.6) for a, k in ((0, 1), (8, -1))]; g.vlak((816, 751, 824, 800), .6, 12)
    # Het paneel met de guirlande.
    g.vlak(paneel, -1.4, 12); rand_(g, paneel, 'r1+1.6 r1-.8', 0); slinger(g, 768, 803, 806, 803, 11, 6, -.6); [strik(g, x, 802, 10, 6, 1.4, -.4) or [bol(g, x+.6*(-1)**i, 807+3*i, 2.4-.2*i, 2.4, hoog=2, uit=-.6) for i in range(4)] for x in (768, 806)]
    # De hoekpijler met kroonlijst en het afgebroken venster ernaast.
    g.vlak((681, 837, 708, 843.6), 4, 14); kap_(g, 677, 712, 849.6, 'r3+1.4 r1.6-.8', 4, 14); g.vlak([*vloei([(677.6, 849), (677, 855), (672.6, 859.6), (668, 862)], 4), *vloei([(722, 862), (716, 859.6), (712.4, 855), (711.4, 849)], 4)], 3, 14); g.vlak(bk, 1, 14); kap_(g, 676.6, 714, 877.4, 'r1.4+1 r1.6+1 r1+1 k3.6+4 r1+1 r2+2.4 r1+1 r3+2 r1+1', 1, 14); g.tanden(675, 715, 873.4, 876.6, 13, 4.6, 2)
    p = box(679.6, 880, 711.4, 893.6); g.vlak(p, 1.6, 1); rand_(g, p, 'r1+1.4', 1); kap_(g, 676.6, 714, 901, 'r1+1 r1.4+1 r2+1 r1+.6', 1, 14); kap_(g, 676.6, 714, 911, 'r1.4+1 r2+.6 r1.6+1', 1, 14)
    for x in (679, 695.4, 711.6): g.vlak((x-2.4, 911, x+2.4, 936), 2.6, 1); kap_(g, x-2.4, x+2.4, 914.4, 'k1.6+1.4 r1+.6', 2.6, 1)
    [g.vlak(poort(x0, x1, 936, 915, 912.6), -2, 11) for x0, x1 in ((681.6, 693), (697.8, 709.2))]; g.vlak((681, 923, 710, 925), 2, 1)
    [g.vlak(q, .8, 12, BAK) for q in [Polygon([(722+4.6*i+a*(1-i/9), 906.4), (722+4.6*(i+1)+a*(1-(i+1)/9)-.5, 906.4), (734+3.4*(i+1)-.5, 920.6), (734+3.4*i, 920.6)]).buffer(0) for i in range(9) for a in (0,)]]; g.vlak(strek_.buffer(-.5), 0, 11, MORTEL); g.lijst([(733, 936), (733, 921), (764, 921)], 'r1.4+1.6 r2-.6 r1.4-1', -1, 0, N, 3)
    g.vlak((734.6, 862, 764, 906), 1, 12, N, [Point(755, 884).buffer(13.4, quad_segs=12)]); g.lijst(cirkelboog(755, 884, 13.6, 300, 40, stap=10), 'r1.4+1.6 r2-.6', 1, 0); krul(g, 735.6, 898.6, 3.6, 1, 90, 1.3, .3, vloei([(748, 901), (741, 902)], 3), 1); g.vlak(Point(755, 884).buffer(13.6, quad_segs=12).intersection(box(734, 860, 764, 906)), -3, 9)


# ---- Figuur 10 ----
def fig_10(g):
    # 10: bergstenen trapgevel met een klok, een kruisvenster, een schild en een gesmede kroon.
    c = 988.4; P = 11.66; y_ = lambda i: 601+P*i; om = unary_union([box(969, 567, 1006, 604), box(954, 601, 1022, 694), box(914.6, 672, 1034, 764), box(876.4, 743, 1034, 834), box(837, 812.6, 1034, 857.6), box(856, 850, 1034, 904)]).difference(unary_union([box(943.6, 670, 954, 693.6), box(904.6, 740, 914.6, 763.6), box(865, 810, 876.4, 833.6), box(1022, 600, 1040, 693.6), box(830, 857.4, 878, 910)])); om = unary_union([om, box(878, 850, 1034, 904)]).buffer(0)
    K = Point(989, 761).buffer(38.4, quad_segs=16); kopb = Polygon([(957.4, 799), (957.4, 793), (969, 783.4), (1009, 783.4), (1020.6, 793), (1020.6, 799)]); V = box(961.4, 798, 1017.6, 902); dat = box(966.6, 652.6, 1009.4, 669.6); L = []
    for i in range(-3, 27):
        y = y_(i); L.append((830, y, 1040, y)); x = 836+(i*37 % 23)
        while x < 1034: x += 22+(i*7+int(x)) % 11; L.append((x, y, x, y+P))
    _blokwerk(g, list(om.exterior.coords)[:-1], L, unary_union([K, kopb, V, dat]))
    # Dekstenen met een donkere holte eronder, en de verscherpte hoekstukken.
    for x0, x1, y in ((969, 1006, 575.6), (914.6, 943.6, 680.4), (876.4, 904.6, 751.4), (837, 865, 820.6)): kap_(g, x0, x1, y+4, 'r1.6+1.4 h2.4+1.6', 0, 14); g.vlak((x0-3, y-8.4, x1+3, y), 3, 17)
    for x0, x1, y in ((954, 970, 601), (1006, 1022, 601), (943.6, 954, 693.6), (1022, 1033, 693.6), (904.6, 914.6, 763.6), (865, 876.4, 833.6)): kap_(g, x0, x1, y+11.6, 'r1.4+1.4 h1.8+1.4', 0, 14, links=0 if x0 in (1006, 1022) or x0 < 950 else 2, rechts=0 if x0 != 1006 else 2) ; helt(g, (x0, y, x1, y+8.4), y+8.4, 2.8, y, .4)
    n = 21
    for i in range(n): a0, a1 = 218-256*i/n, 218-256*(i+1)/n; g.vlak(ringsteen(989, 761, 27.6, 38, a0, a1, .4), 1, 14)
    g.vlak(kopb.difference(Point(989, 761).buffer(27.8, quad_segs=16)), 1.4, 14)
    kring(g, 989, 761, 27.6, 'r1.4+1 k2.6+2 r1.4+.6 r1-1.6 h2-1', .4); g.vlak(Point(989, 761).buffer(28, quad_segs=14), -1.4, 12); [bol(g, 989+17*math.cos(math.radians(22.5*i)), 761+17*math.sin(math.radians(22.5*i)), 2.6, 2.6, hoog=1.6, uit=-1.4) for i in range(16)]; klok_(g, 989, 761, 14, .4, (180, .44), (200, .6), .58, N, ZWART, WIT)
    li = [(967.6, 987), (993, 1012.4)]; g.vlak(V, 0, 14, N, [box(p, a, q, e) for p, q in li for a, e in ((799, 826.4), (834, 889))]); [g.raam((p, a, q, e), [], [], 1.4, -4, dikte=4) for p, q in li for a, e in ((799, 826.4), (834, 889))]; g.vlak((961.4, 827.6, 1017.6, 833), 2, 14); g.vlak((961.4, 890, 1017.6, 902), 1, 14); [voeglijn(g, (x, 891), (x, 902), 1.1, .5) for x in (967.6, 987.4, 993, 1012.4)]
    for p, q in li:
        x = (p+q)/2; k = unary_union([Point(x, 790).buffer(3.6, quad_segs=6), Point(x-4.4, 795.6).buffer(3.6, quad_segs=6), Point(x+4.4, 795.6).buffer(3.6, quad_segs=6), box(x-8, 796, x+8, 799)]); g.vlak(k, 1.6, 0, ZWART); rand_(g, k.buffer(.4).simplify(.05), 'r1+1', 1.6, 0)
    g.vlak(dat, .6, 14); rand_(g, dat, 'r1.6+1.6 r1-.8', .6); schrift(g, '1877', 972, 1004, 665.4, 8.6, .6, 1, ZWART); kap_(g, 885, 1034, 908, 'r1.2+2 r1.4-1 r1.4+1.4', 0, 14, links=0, rechts=0)
    # Het schuine schild met de leeuw.
    def schild():
        q = [(-9.6, -15), (9.6, -15), (9.6, 4), (6, 11), (0, 15), (-6, 11), (-9.6, 4)]; v = Polygon([(917.4+a, 851+e) for a, e in q]); g.vlak(v, 3, 0); rand_(g, v, 'r1+1 r.8-.5', 3); g.vlak((909, 845, 926, 846), 3.8, 0); [schrift(g, 'F', 911+5*i, 914+5*i, 843.6, 5.6, 3, .8) for i in range(3)]; standleeuw(g, 917.4, 850, 12, 1, 2.6)
    rondom(g, 917.4, 851, -37, schild)
    # De gesmede kroon, de windvaan en de makelaar.
    for s in (-1, 1): X = 987.6; steel(g, vloei([(X+s*17, 567), (X+s*17, 556), (X+s*13, 547), (X+s*6, 542), (X, 541)], 6), 1, .9, -5, 1.2, STAAL); krul(g, X+s*7, 559, 5, -s, 90, 1.7, .2, vloei([(X, 550), (X+s*3, 553.4)], 3), -5, STAAL); steel(g, vloei([(X, 552), (X+s*3, 546), (X+s*11, 539)], 4), .8, 1.3, -5, 1.2, STAAL); steel(g, vloei([(X, 529), (X+s*4, 526), (X+s*8, 520)], 4), .8, 1.5, -5, 1.2, STAAL); steel(g, [(X-s*3.4, 501), (X+s*3.4, 508)], .6, .6, -5, 1.2, STAAL)
    steel(g, [(987.6, 567), (987.6, 460)], 1.1, .6, -5, 1.2, STAAL); g.vlak((988, 468, 1001.6, 482), -4.4, 5.4, STAAL); schrift(g, 'RA', 989.6, 1000, 479, 8, -4.4, .5, WIT); g.vlak((972, 481.6, 988, 483), -4.4, 5.4, STAAL); g.vlak([(971, 482.3), (976, 480), (976, 484.6)], -4.4, 5.4, STAAL); [bol(g, x, y, 1.4, 1.4, hoog=1.2, uit=-4.6, mat=STAAL) for x, y in ((987.6, 468.4), (1001.6, 468.4), (1001.6, 482.4), (987.6, 482.4))]


# ---- Figuur 11 ----
def fig_11(g):
    # 11: gemetselde dakvensterkap met afgeronde dekstenen, een blinde boog met vijf blokken en een bol op de spits.
    c = 850; T = lambda x0, x1, y: kap_(g, x0, x1, y, 'k1.6+2.4 r2.2+1 k1.8-2', 0, 14); y0 = 1050
    f = lambda k: Polygon([(c-34-k, y0), *[(c-(34+k)*math.cos(math.radians(a)), y0-(33.6+k*.95)*math.sin(math.radians(a))) for a in range(0, 181, 6)], (c+34+k, y0)]); bi, bu = f(0), f(14.4); nis = unary_union([bi, box(c-34, y0-.5, c+34, 1156)])
    om = unary_union([box(c-10.6, 917, c+10.6, 944), box(c-28, 943, c+28, 970), box(c-44.4, 968, c+44.4, 996), box(c-63, 994, c+63, 1032), Polygon([(c-63, 1031), (c+63, 1031), (c+56.6, 1038), (c+56.6, 1118), (c+63, 1125), (c+63, 1158), (c-63, 1158), (c-63, 1125), (c-56.6, 1118), (c-56.6, 1038)])]); lat = box(c-37, 1060, c+37, 1067)
    ln = [box(c-7, 941, c+7, 947), box(c-23, 967.4, c+23, 973), box(c-40, 993.6, c+40, 999.4)]; mets(g, om, [bu, nis, lat, *ln], laag=3.2, strek=10.4); mets(g, nis.difference(lat), [box(c-28.4, 1066, c+31.4, 1157)], laag=3.2, strek=10.4, uit=-3, diep=11); [g.vlak(q, .6, 14) for q in (*ln, lat)]; [voeglijn(g, (c+a, 967.6), (c+a, 972.8), .7, .5) for a in (-19, 19)]
    for w0, w1, y in ((5.6, 28, 947), (22.4, 44.4, 973.4), (39.6, 63, 999.6)): [T(min(c+s*w0, c+s*w1), max(c+s*w0, c+s*w1), y) for s in (-1, 1)]
    # De ellipsvormige boog: rollaag met vijf blokken.
    pt = lambda k, a: (c-(34+k)*math.cos(math.radians(a)), y0-(33.6+k*.95)*math.sin(math.radians(a))); a = 0; g.vlak(bu.buffer(-.6).difference(bi.buffer(.7)), -.2, 13, MORTEL)
    for b0, b1 in ((4, 8), (46, 54), (86, 94), (126, 134), (172, 176)):
        b0, b1 = (b0-4, b1+3) if b0 == 4 else (b0-3, b1+4) if b0 == 172 else (b0, b1); m = max(1, round((b0-a)/3.8))
        for j in range(m if b0 > a else 0): g.vlak(Polygon([pt(.2, a+(b0-a)*j/m), pt(14.2, a+(b0-a)*j/m), pt(14.2, a+(b0-a)*(j+1)/m), pt(.2, a+(b0-a)*(j+1)/m)]).buffer(-.25, join_style=2), 1, 13, BAK)
        q = Polygon([pt(-.6, b0), pt(15, b0), pt(15, b1), pt(-.6, b1)]).buffer(-.2, join_style=2); g.vlak(q, 2.6, 14); mx, my = (q.centroid.x, q.centroid.y); piramide(g, [(mx+(x-mx)*.62, my+(y-my)*.62) for x, y in list(q.exterior.coords)[:-1]], 2.6, 2.4); a = b1
    # Het venster, de dorpel en de aansluitende goot.
    g.raam((c-28.4, 1066, c+31.4, 1157), [c+1.6], [1097.4], 3, -4.6, dikte=5, roede=6); [g.vlak((x0, 1126, x1, 1129.6), -5, 5, HOUT) for x0, x1 in ((c-25, c-1.4), (c+5, c+28.4))]
    g.vlak((c-42, 1156, c+49, 1162.4), 5, 14); mets(g, [(c-49.6, 1160), (c+55, 1160), (c+55, 1180), (c-49.6, 1180)], laag=3.2, uit=1.4); mets(g, (764.6, 1181, 939, 1199.4), laag=3.2, uit=0)
    for s, x0, x1 in ((-1, 764.6, 805), (1, 899, 939)): g.vlak((x0, 1157, x1, 1168), 0, 14); kap_(g, x0, x1, 1181.4, 'r2.4+1.4 r1.4-.4 k3.6+3 r1+1 r3+1 r2-1', 1, 14, links=0 if s < 0 else 2, rechts=2 if s < 0 else 0)
    [g.consool(x, x+8, 1181, 1191, 5, 2, 0) for x in (788, 908.6)]
    # De top: een blok met vier kleine geveltjes en een bol.
    g.vlak((c-14, 891.6, c+13.4, 917.6), 3.6, 17); d = Polygon([(c-13, 916.6), (c+12.4, 916.6), (c-.4, 893)]); g.vlak(d, 5.4, 0); rand_(g, d, 'r1.6+1.6 r1.4-1.2', 5.4); g.vlak(d.buffer(-4.2, join_style=2), 5.6, 0, ZWART); naaldje(g, c-.6, -5, [(7, 892), (7, 888), (6, 887), (7.4, 886), (7.4, 885), (4, 884), (4, 881), (3, 880)]); bol(g, c-.6, 873, 8.4, 8.4, hoog=8.4, uit=-5)
    anker(g, c, 949, 991, uit=.6); [krul(g, c+s*4, y, 3.6, k*s, 270 if k > 0 else 90, 1.3, .3, [(c, 969.6)], .6, STAAL) for s in (-1, 1) for y, k in ((964.4, -1), (975, 1))]


# ---- Figuur 12 ----
def fig_12(g):
    # 12: trapgevel in afwisselend hoge en lage lagen bergsteen, met een segmentboog boven het venster en een galerij beneden; links afgebroken.
    Y = [940, 947.4, 960, 966, 977.4, 983.4, 994, 1004, 1010, 1020.4, 1026.4, 1035, 1047.4, 1052.6, 1063, 1069.4, 1079.6, 1090, 1100.6, 1111.6, 1121.4, 1132, 1142.6, 1153.6, 1163, 1173, 1182]
    om = unary_union([box(923, 940, 961.6, 996), box(918, 994, 988.6, 1037), box(918, 1026, 1015.6, 1082), box(919, 1069, 1041.6, 1130), box(919, 1128, 1038, 1182)]).difference(unary_union([box(961.6, 930, 999, 983.4), box(988.6, 983, 1020, 1026.4), box(1015.6, 1026, 1050, 1069.4)])); om = unary_union([om, box(955, 983.4, 988.6, 1000)]).buffer(0)
    b1, b2 = segment(923, 965.6, 1049, 1042), segment(915.6, 972.6, 1044, 1031.6); r1, r2 = (948.4, 1196.7, 69.6), (948.4, 1196.7, 80.7); L = []; zuil = []
    for i, (a, e) in enumerate(zip(Y, Y[1:])):
        L.append((900, a, 1050, a)); R = 961.6 if a < 983 else 988.6 if a < 1026 else 1015.6 if a < 1069 else 1041.6 if a < 1121 else 1038; h_ = e-a > 7.4 and (a < 1079 or i % 2)
        L += [(R-q, a, R-q, e) for q in (((11.6, 26) if h_ else (16, 21.4)) if a < 983 else (13.6, 41, 66) if h_ else (20, 53, 80))]
    S1 = Polygon([(915, 1044.6), *cirkelboog(b2[0], b2[1], b2[2], 90+b2[3], 90-b2[3], stap=6), (965.6, 1050), *cirkelboog(b1[0], b1[1], b1[2], 90-b1[3], 90+b1[3], stap=6)]).buffer(0); V = box(913.6, 1049.6, 974, 1111.6); bg = ringsteen(948.4, 1196.7, 69.6, 80.7, 113.6, 50.6); G = Polygon([(919, 1182), (919, 1146), (1000, 1146), (1000, 1182)])
    _blokwerk(g, list(om.exterior.coords)[:-1], L, unary_union([S1, V, bg.buffer(.2), G]))
    for x0, x1, y in ((923, 961.6, 947.4), (961.6, 988.6, 990), (988.6, 1015.6, 1033.4), (1015.6, 1041.6, 1076.6)): g.vlak((x0-2, y-7.2, x1+2, y+.2), 3, 16); kap_(g, x0, x1, y+4.4, 'r1.4+1.2 h3+1.4', 0, 14, links=2 if x0 < 930 else 0, rechts=2)
    for i in range(8):
        t = lambda b, j: math.radians(90+b[3]-2*b[3]*j/8); q = [(b[0]+b[2]*math.cos(t(b, j)), b[1]-b[2]*math.sin(t(b, j))) for b, j in ((b1, i), (b2, i), (b2, i+1), (b1, i+1))]; g.vlak(Polygon(q).buffer(-.3, join_style=2), 1.4, 14)
    [g.vlak(ringsteen(948.4, 1196.7, 69.6, 80.7, 113.6-63*i/11, 113.6-63*(i+1)/11, .35), 1.4, 14) for i in range(11)]
    g.vlak((913.6, 1049.6, 974, 1055), 2.4, 14); g.vlak((917, 1055, 971.6, 1101.6), .6, 14, N, [box(923, 1056, 943, 1101), box(948, 1056, 966, 1101)]); [g.raam((p, 1056, q, 1101), [], [1070, 1085.6], 1.6, -4, dikte=4, roede=1.2) for p, q in ((923, 943), (948, 966))]; [g.zuil(x, 1101.4, 1056, 1.7, 'toscaans', 1.4) for x in (919.6, 945.4, 969)]; g.vlak((914, 1102, 974, 1107.6), 2.4, 14); kap_(g, 916, 972, 1112, 'r1.4+1 r1+.6 r2+1', 1, 14)
    P = [(922, 940.6), (949.6, 968.4), (976.6, 995.4)]; ps = [poort(p, q, 1183, 1153.4, 1148.6) for p, q in P]; g.vlak(G, .8, 14, N, ps)
    for (p, q), v in zip(P, ps): f = segment(p-1, q+1, 1153.4, 1148); g.lijst(cirkelboog(f[0], f[1], f[2], 90+f[3], 90-f[3], stap=8), 'r1.6+1.6 r1-.6', .8, 0); g.raam((p, 1148.6, q, 1182), [], [1160, 1171], 1.6, -5, dikte=4, roede=1.2); [g.lijst([(x, 1181.6), (x, 1154)][::s_], 'r1.4+1.2 r1-.4', .8, 0) for x, s_ in ((p, 1), (q, -1))]


# ---- Figuur 13 ----
def pijler_13(g, x, w, top, voet, panelen, ring, uit=4):
    """Een sierpijler met een palmet op de dekplaat, twee verdiepte panelen en een ring ertussen."""
    g.vlak((x-w/2, top+4, x+w/2, voet), uit, 14); kap_(g, x-w/2, x+w/2, top+19, 'k1.6+1.4 r1.4 k1.4-1.2', uit, 14); kap_(g, x-w/2, x+w/2, top+12, 'r1+1 h2+1.4 r1.4+.6 r1+1 k3+2.6 r1.4+.6 h2-3', uit, 14)
    waaierblad(g, x, top+.6, 8, 5, uit-2, 0, 2); [krul(g, x+s*6, top-1.6, 2.4, s, 270, 1.2, .3, uit=uit-2) for s in (-1, 1)]; bol(g, x, top-7.6, 2, 2, hoog=2, uit=uit-2)
    for a, e in panelen: v = Polygon([(x-w/2+2.6, a), (x+w/2-2.6, a), (x+w/2-2.6, e), (x-w/2+2.6, e)]).difference(Point(x, ring).buffer(6.4)) if ring else box(x-w/2+2.6, a, x+w/2-2.6, e); rand_(g, v.buffer(0).simplify(.05), 'r1+1.2 r1-.7', uit); g.vlak(v.buffer(-2.4, join_style=2), uit+.5, 0)
    ring and kring(g, x, ring, 3.6, 'r1.2+1.4 r1-.8', uit)


def fig_13(g):
    # 13: baksteengevel met deklijsten, vier sierpijlers en een rondboogvenster.
    c = 220.2; h = 1.372; lijn = lambda x, d=0: 1015.6+d+abs(x-c)*h
    kop_ = Polygon([(c-6, 1023), (c+6, 1023), (c+16, 1036), (c-16, 1036)]); bg = lambda r: Polygon([(c-r, 1193), *cirkelboog(c, 1137.6, r, 180, 0, stap=6), (c+r, 1193)]); kl = [box(c+d-8.6, a, c+d+8.6, e) for d, a, e in ((.2, 1056, 1093), (-74.6, 1157, 1193), (76.4, 1157, 1193))]
    om = Polygon([(c, lijn(c, 4)), (c+98.6, lijn(c+98.6, 4)), (c+98.6, 1200), (c-98.6, 1200), (c-98.6, lijn(c-98.6, 4))]); ring_ = bg(26.8).intersection(box(0, 0, 999, 1137.6)); mets(g, om, [*kl, bg(22), ring_, kop_, *[box(c+s*46-6.8, 1030, c+s*46+6.8, 1200) for s in (-1, 1)]], laag=3.3)
    for s in (-1, 1):
        for a, e in ((99.4, 52), (39.6, .3)): p, q = (c+s*a, lijn(c+a)), (c+s*e, lijn(c+e)); dekrand(g, p, q, 4.6, 'r1.4+1.6 r1.8+.6 r1.2-1', 3, 14, zak=4); dekrand(g, (p[0], p[1]+5.6), (q[0], q[1]+5.6), 2.6, 'r.8+.8', 1, 13)
    g.vlak(kop_, 1, 14)
    # Het rondboogvenster.
    waaier_(g, c, 1137.6, 22.4, 26.6, 41, 180, 0, 1.4); g.vlak(bg(22.2).difference(bg(16.4)), .6, 14); g.lijst([(c-16.6, 1174), *cirkelboog(c, 1137.6, 16.6, 180, 0, stap=6), (c+16.6, 1174)], 'r1.4+1.4 r1.6-.6 r1.4+1', .6, 0); g.vlak(box(c-17, 1174, c+17, 1193).difference(box(c-13.2, 1174, c+13.2, 1182.4)), .6, 14); g.vlak((c-13.2, 1182.4, c+13.2, 1190), 2.4, 13); g.raam(bg(16.6).intersection(box(0, 0, 999, 1182.4)), [c], [1140, 1160], 2.4, -5, dikte=4, roede=1.4)
    # De drie kleine vensters met een geprofileerde dagkant en een consoletje.
    for q in kl:
        x0, y0, x1, y1 = q.bounds; m = (x0+x1)/2; o = box(m-3.2, y0+4, m+3.2, y0+24); g.vlak(q, 1, 14, N, [o]); g.lijst([(m-3.4, y0+22), (m-3.4, y0+3.6), (m+3.4, y0+3.6), (m+3.4, y0+22)], 'r1+.6 r1.4+.8 r1-1', 1, 0); g.vlak(o.buffer(.2), -5, 10, GLAS); rand_(g, q, 'r1+.8', 1); g.vlak((m-3.4, y0+24, m+3.4, y0+27), 2.2, 0); [voeglijn(g, (m+s*3.4, y0+27), (m+s*3.4, y1), 1.1, .5) for s in (-1, 1)]
    # Pijlers, voet en de kroonlijst eronder.
    for s in (-1, 1): x = c+s*46; pijler_13(g, x, 13.4, 1034, 1122, [(1051, 1077), (1089, 1116.6)], 1083); kap_(g, x-6.7, x+6.7, 1123, 'r1.6+.8 k2+1.6 r1.4+.6', 2, 14); [bol(g, x+a, 1121.4, 1.2, 1.2, hoog=1.2, uit=4) for a in (-4, 0, 4)]; mets(g, (x-6.7, 1123, x+6.7, 1200), laag=3.3, uit=2, banden=[(1142, 1156), (1176.6, 1181.6), (1190, 1200)]); g.vlak([*vloei([(x-6.6, 1194), (x-7.4, 1199.6), (x-10.6, 1205.4)], 4), *vloei([(x+10.6, 1205.4), (x+7.4, 1199.6), (x+6.6, 1194)], 4)], 3, 14)
    for s in (-1, 1): x = c+s*111.6; pijler_13(g, x, 14.6, 1127.6, 1184, [(1145, 1157), (1170, 1181)], 1164); g.vlak([(x-7.3, 1182), (x-7.3, 1184), (x-12.8, 1189.6), (x-12.8, 1200), (x+12.8, 1200), (x+12.8, 1189.6), (x+7.3, 1184), (x+7.3, 1182)], 3, 14); g.vlak([*vloei([(x-12.8, 1199.4), (x-14, 1203), (x-17, 1205.4)], 3), *vloei([(x+17, 1205.4), (x+14, 1203), (x+12.8, 1199.4)], 3)], 3.4, 14)
    g.vlak((c-98.8, 1199.6, c+98.8, 1206), 1, 14); kap_(g, c-124, c+124, 1217, 'r1.6+1 r2-.4 k3+3 r1+1 r2.4+2 r1+1.4 r1.4-.6', 1, 14); mets(g, (c-98, 1217, c+98, 1231), laag=3.3)
    for s in (-1, 1): x0, x1 = sorted((c+s*99.4, c+s*124)); [g.vlak(v.buffer(-.3, join_style=2), .6, 14) for v in (box(x0, 1217, x1, 1227), box(x0 if s < 0 else x0+6, 1227.4, x1-6 if s < 0 else x1, 1238.6))]
    # Het eigen dakje met het segment en de makelaar.
    g.vlak([(c-10, 984), (c+10, 984), (c+10, 1016), (c+15.4, 1022), (c+15.4, 1034), (c, 1013.6), (c-15.4, 1034), (c-15.4, 1022), (c-10, 1016)], 1, 14); q = box(c-7, 988, c+7, 1013); g.vlak(Polygon([(c-7, 988), (c+7, 988), (c+7, 1013), (c-7, 1013)]), 1.4, 0); rand_(g, q, 'r1+1 r1-.6', 1); kap_(g, c-10, c+10, 987, 'k1.6+1.4 r1.4 k1.4-1', 1, 14); kap_(g, c-10, c+10, 981, 'r1.4+1 h2+1.4 r1+.6 k3+3 r1.4+.6 r2-.6', 1, 14)
    g.vlak(Polygon(cirkelboog(c, 972, 11, 180, 0, stap=8)), 2, 12); g.boog(c, 972, 8.6, 'r1+1 r1.4-.6 r1+1', 2, 180, 0); g.vlak(Polygon(cirkelboog(c, 972, 6, 180, 0, stap=10)), 2.6, 0, ZWART); steel(g, [(c, 961), (c, 912)], .7, .5, -5, 1.2, STAAL); [bol(g, c+s*2, y, 1.4, 1.4, hoog=1.4, uit=-5, mat=STAAL) for s in (-1, 1) for y in (942, 946)]; bol(g, c, 949.4, 1.4, 1.6, hoog=1.4, uit=-5, mat=STAAL); [bloemblad(g, c, 924, 11, 3.4, a, 1.2, -5, .5, STAAL) for a in (-26, 0, 26)]


# ---- De details a tot en met g ----
def details(g):
    # a: de naald met gevulde panelen en een rozet.
    c = 446.7; g.vlak((431.6, 772, 462.6, 780), 13, 17); kap_(g, 432, 461.6, 772.4, 'r3.4-.6 r1.6-1.4', 13, 17); g.vlak((435, 755, 459, 769), 10, 14); [piramide_zij(g, c+s*12, 757, 768, s) for s in (-1, 1)]
    q = box(438, 757.6, 455.6, 764.6); rand_(g, q, 'r1.2+1.2 r1-.8', 10); diamantblok(g, 440.6, 453, 759.6, 762.8, 10, 2); kap_(g, 435.4, 458.4, 756, 'r1.6+1 h3.4+2.6 r1+.6 r3+.8 r1.4-1.4', 9.6, 14); obelisk(g, c, -2, 7, 680, 11.6, 744, dik=3)
    vl = lambda y: 7+(y-680)*4.6/64
    n = len(g.b.d)
    for y0, y1 in ((682, 711.6), (727.6, 742)): v = Polygon([(c-vl(y0)+2.8, y0), (c+vl(y0)-2.8, y0), (c+vl(y1)-2.8, y1), (c-vl(y1)+2.8, y1)]).difference(Point(c, 720).buffer(8.6)); g.vlak(v, .2, 1, ZWART); rand_(g, v.simplify(.05), 'r1+1.4 r.8-.6', 0); [bol(g, c+(i*7 % 5-2)*1.5, y0+2.6+i*(y1-y0-5)/9, .9, .9, hoog=.8, uit=.2) for i in range(10)]
    kring(g, c, 720, 6, 'r1.4+1.4 r1-.8', 0); bloem(g, c, 720, 5.6, 8, .2); scheef(g, n, 680, 5, 744, 9.6); kap_(g, c-6.4, c+6.4, 680.4, 'r1+.8 r2.4-1.6', 4.6, 9); naaldje(g, c, -2, [(4.6, 677), (4, 675.4), (3, 674.4), (4.4, 672), (6.6, 668), (7, 665), (6, 661), (3.6, 658), (2.4, 655.6), (2.2, 653.4)]); [bloemblad(g, c+a*.5, 672, 14, 6, a*3, 1.4, 4-abs(a)*.5, .8) for a in (-6, 0, 6)]
    # b: de vaas op de schuine deksteen.
    c = 694.5; U = -4; g.vlak([(668.8, 765), (720, 765), (720, 792), (668.8, 770.4)], 14, 22); g.vlak([(660, 766.4), (668.8, 770), (720, 792), (732, 797), (732, 799), (660, 768.6)], 16, 24)
    kap_(g, 669, 720, 766, 'r1.2+.6', 14, 22); naaldje(g, c, U, [(25, 765), (22, 763), (15, 760), (11, 756), (9.4, 753.4), (11, 753), (11.6, 751), (11.4, 748.6), (10, 748)]); hals(g, c, U, [(10, 749), (16, 745), (22, 737), (25.4, 727), (25.6, 717), (23, 706), (18, 698), (11, 693.4), (9.4, 692)], N, 4); naaldje(g, c, U, [(9, 692.6), (10, 688), (13.4, 684), (13.4, 681), (10, 679.4), (9, 677), (9.4, 674.6), (6, 673), (3, 668), (2.6, 664), (4, 662.6), (4, 660)]); bol(g, c, 651, 9, 9, hoog=9, uit=U); naaldje(g, c, U, [(1.8, 642.4), (1.4, 632), (0, 616)])
    [krul(g, c+s*9.6, 703.6, 5, -s, 90, 1.4, .3, uit=U+18) for s in (-1, 1)]; g.samen(lambda: [bloemblad(g, c, 731, l, 5, a, 1.4, U+24, .5) for l, a in ((20, 0), (12, -58), (12, 58), (9, -120), (9, 120))]); kring(g, c, 733, 3, 'r1.4+1.4', U+24)
    # c: de aanzet van de deksteen op een kraagsteen.
    D = 26; g.vlak([(77, 1044.6), (87.4, 1035.4), (97.4, 1035.4), (104.6, 1045.4), (107, 1050.4), (89, 1050.4), (86, 1048.6), (81, 1048.4)], 5, D+3); a, e = (97.4, 1035.4), (108, 1018.6); g.vlak([a, e, (121, 1026.4), (104.4, 1045)], 4.4, D+2); g.vlak([(108.4, 1018), (117, 1003), (129.6, 1005), (121.6, 1025.6)], 4.4, D+2); g.vlak([(105, 1045.8), (129.6, 1005), (133.6, 1006.4), (107.6, 1050)], 2, D)
    for v in ([(89, 1051), (108, 1051), (122, 1027), (122, 1057.6), (89, 1057.6)], [(122.4, 1027), (154, 1027), (143, 1057.6), (122.4, 1057.6)], [(89, 1058.2), (108.8, 1058.2), (108.8, 1080.6), (89, 1080.6)], [(109.4, 1058.2), (142, 1058.2), (134, 1080.6), (109.4, 1080.6)], [(89, 1081.4), (134, 1081.4), (128, 1090), (89, 1090)]): g.vlak(v, 0, D)
    g.vlak((89, 1065, 100.6, 1090), 1.6, 2); g.vlak([(90.4, 1065.6), (99.2, 1065.6), (94.8, 1070.8)], 3.4, 0, STAAL)
    # d: een gemetselde pijler halverwege de helling met een kap van vier geveltjes.
    lk = [(286, 996), (318.8, 1043), (318.8, 1068), (289, 1085), (268, 1080), (270, 1040), (266, 1006)]; mets(g, Polygon([(272, 978), (318.8, 1042), (318.8, 1068.4), (342.8, 1068.4), (362, 1100), (300, 1104), (289, 1086), (290, 1040), (266, 1000)]).buffer(0), laag=3.6, diep=12); mets(g, (319, 1012, 342.8, 1069), laag=3.6, uit=6, diep=12); dekrand(g, (318.6, 1037), (274.6, 975), 4, 'r1.4+1.4 r1.4-.6', 3, 14); dekrand(g, (364.6, 1099), (343.4, 1068), 4, 'r1.4+1.4 r1.4-.6', 3, 14)
    mets(g, (314, 985, 346.4, 1008.6), laag=3.6, uit=9, diep=15); g.vlak((313.6, 1008, 346.8, 1012.4), 10.4, 16); d = Polygon([(316, 1008), (344, 1008), (330, 987.4)]); g.vlak(d, 10, 0); rand_(g, d, 'r2+2 r1-1', 10); kap_(g, 314, 346.4, 985.4, 'r1.6+1', 9, 15)
    # e, f en g: doorsneden van de deklijsten op de muur, als korte stukken van de strekkende lijst.
    for p, m in (([(289.3, 1313.2), (305.4, 1289.4), (345.2, 1307.8), (344.2, 1322), (298.4, 1322), (298, 1318.6), (295.6, 1317.6), (295, 1315), (292, 1315.6)], (300.8, 1322.4, 344, 1346)), ([(756.4, 1276.3), (788.8, 1244), (821, 1276.3), (818, 1280), (813.6, 1280), (812.6, 1283), (811, 1286), (766.6, 1286), (766, 1283), (764.6, 1280), (760, 1280)], (766.8, 1286.4, 811, 1310)), ([(756, 1333), (766, 1326), (776, 1322), (806.6, 1333), (806.6, 1342.4), (765, 1342.4), (765.6, 1339), (763, 1336.4), (759.6, 1336.6)], (770, 1342.8, 806.6, 1364))):
        g.vlak(p, 14, 26); x0, y0, x1, y1 = m; mets(g, m, laag=3.3, strek=10, uit=13, diep=25)
    g.vlak((767, 1342.8, 769.6, 1362), 12.4, 24, WIT)


def piramide_zij(g, x, y0, y1, s):
    """Een diamantkop op de zijkant van een blok, naar links (-1) of rechts (1)."""
    m = (y0+y1)/2; g.zet(N, 0, -7, 7, [round(q, 1) for q in ((x, g.H-y1, x+5.4, g.H-m, x, g.H-y0) if s > 0 else (x, g.H-y1, x, g.H-y0, x-5.4, g.H-m))])


# ---- Beelden in klei ----
def plooien(k, wegen, b=1.8, diep=1.8):
    """Plooien in een doek: zachte ruggen met een groef ernaast."""
    for w in wegen: w = vloei(w, 5); k.rug(w, b*2, diep*.7, b).groef([(x+b*.9, y+b*.3) for x, y in w], b, diep*.8)
    return k


LOK = [(-.95, -.3, .34), (-.9, -.7, .36), (-.6, -1, .36), (-.2, -1.14, .36), (.2, -1.14, .36), (.6, -1, .36), (.9, -.7, .36), (.95, -.3, .34), (-1, .1, .28), (1, .1, .28)]


def hoofd_(k, x, y, w, h, top, kijk=0, draai=0, haar=(), baard=0):
    """Een hoofd op een beeld: schedel, gezicht en lokken; (x, y) is het midden van het gezicht, w en h de halve maten."""
    k.bol(x, y-h*.12, w*1.12, h*1.12, top-2, draai).bol(x, y, w, h, top, draai, 0, .42); k.gezicht(x, y-h*.62, y+h*.94, w*.92, kijk)
    for a, e, r in haar: k.bol(x+a*w, y+e*h, r*w, r*w*1.05, top-1.4+(e < -.8)*-1.6, 0, 0, .6)
    if baard: [k.bol(x+a*w, y+h*(.86-.2*a*a), w*.26, h*.26, top-.6, 0, 0, .6) for a in (-.6, -.3, 0, .3, .6)]; [k.bol(x+a*w, y+h*(1.1-.2*abs(a)), w*.24, h*.26, top-1.4, 0, 0, .6) for a in (-.4, 0, .4)]
    return k


def bustebeeld(g, x, top, h, uit, kant=1, vrouw=1, armen=0):
    """Een halffiguur op een herme: hoofd, blote romp en een doek om de heup. `armen` = over elkaar geslagen."""
    s = h/44; P = lambda *q: [(x+kant*a*s, top+y*s) for a, y in q]; k = Klei((x-13*s, top-2*s, x+13*s, top+46*s), .5); d = .36*s+.3
    k.vorm(Polygon(vloei(P((-4, 13), (-10, 16), (-11.4, 21), (-9.6, 28), (-7, 33), (-9, 41), (0, 44), (9, 41), (7, 33), (9.6, 28), (11.4, 21), (10, 16), (4, 13), (-4, 13)), 4)).buffer(0), 13*d, 6*s); k.streng(P((0, 18), (0, 10)), 7*s, 12*d)
    [k.bult(x+t*4.8*s, top+(22 if vrouw else 20.6)*s, (4 if vrouw else 5)*s, (4 if vrouw else 3.6)*s, (6 if vrouw else 2.6)*d) for t in (-1, 1)]; k.groef(P((0, 17), (0, 30), (0, 37)), 1.6*s, 1.6*d).bult(x, top+33*s, 1.2*s, 1.2*s, -2*d)
    if armen: k.streng(vloei(P((-10, 18), (-12, 26), (-4, 29), (6, 26)), 4), 5*s, 17*d, 0, 3.6*s).streng(vloei(P((10, 18), (12, 27), (3, 31), (-7, 28)), 4), 5*s, 18*d, 0, 3.6*s)
    hoofd_(k, x, top+6*s, 4.4*s, 6*s, 19*d, .14*kant, 0, LOK, not vrouw); plooien(k, [P((-9, 36), (0, 40), (9, 36)), P((-8.4, 39.6), (0, 43), (8.4, 39.6))], 1.8*s, 3*d); k.klaar(g, uit, N, .5)


def gewaadbeeld(g, x, top, voet, uit):
    """Een staand beeld in een lang gewaad, een arm voor de borst."""
    s = (voet-top)/60; P = lambda *q: [(x+a*s, top+y*s) for a, y in q]; k = Klei((x-12*s, top-2*s, x+12*s, voet), .5)
    k.vorm(Polygon(vloei(P((-3, 10), (-7.6, 13), (-9, 19), (-7.6, 28), (-7, 40), (-8, 60), (8.4, 60), (8, 42), (9, 28), (9, 18), (7, 13), (3, 10), (-3, 10)), 4)).buffer(0), 11, 6*s); k.streng(P((0, 15), (0, 8)), 5.6*s, 10)
    k.streng(vloei(P((-8, 14), (-9.4, 24), (-7, 33)), 4), 5*s, 11, 0, 3.6*s).streng(vloei(P((8, 14), (10, 22), (3, 24), (-2, 20)), 4), 5*s, 14, 0, 3.4*s); hoofd_(k, x+.4*s, top+5.4*s, 3.7*s, 5.2*s, 14, .2, 0, LOK)
    plooien(k, [P((-3, 12), (1, 17), (6, 14)), P((-6, 26), (0, 30), (8, 27)), P((-6, 30), (0, 35), (8, 31)), P((-5, 34), (-5.4, 46), (-5.6, 59)), P((-1.6, 37), (-2, 48), (-2, 59)), P((2, 37), (2, 48), (1.8, 59)), P((5.6, 34), (5.4, 46), (5.6, 59))], 1.9*s, 2.2); k.klaar(g, uit, N, .5)


def klimmer(g, X, uit, k_):
    """De twee naakte kinderen in het rolwerk opzij van figuur 8: een bovenaan, een klimmend met de hand aan de krul."""
    P = lambda *q: [(X(a), y) for a, y in q]; x0, x1 = sorted((X(378), X(440))); k = Klei((x0, 938, x1, 1020), .5)
    k.streng(vloei(P((404, 984), (401, 991), (400, 998)), 4), 9.6, 9, 0, 7.6).streng(vloei(P((400, 998), (393, 1002), (389, 1008)), 4), 6, 8.4, 0, 4).streng(vloei(P((389, 1008), (393, 1012), (392, 1016)), 4), 4, 7, 0, 2.8).streng(vloei(P((401, 999), (404, 1006), (401, 1015)), 4), 6, 9, 0, 3.4)
    k.streng(vloei(P((406, 985), (412, 983), (416, 979)), 4), 4.4, 10, 0, 2.8).streng(vloei(P((400, 986), (394, 992), (388, 998)), 4), 4.4, 9, 0, 2.8); hoofd_(k, X(402.4), 977.6, 4, 5, 11, .3*k_, 0, LOK)
    k.streng(vloei(P((421, 953), (426, 960), (432, 966)), 4), 9, 9, 0, 7).streng(vloei(P((432, 966), (430, 974), (433, 982)), 4), 6, 7.6, 0, 3).streng(vloei(P((420, 955), (414, 960), (411, 967)), 4), 4.2, 8.4, 0, 2.8).streng(vloei(P((425, 953), (430, 948), (433, 942)), 4), 4, 8, 0, 2.6); hoofd_(k, X(418.6), 947, 4, 5, 11, -.3*k_, 0, LOK); k.klaar(g, uit, N, .5)


# ---- Figuur 8 ----
def pinakel_8(g, x, Y, uit=-4):
    """De slanke pinakel van figuur 8: spits, bol, twee banden en een vaas op een dekplaat; Y is de onderkant van de plaat."""
    naaldje(g, x, uit, [(5, Y), (6, Y-1.6), (10.6, Y-4.6), (11, Y-6.4), (7.8, Y-7), (7.8, Y-8.6), (3, Y-9.6), (2.8, Y-11), (5, Y-12.6), (7.2, Y-15), (7.2, Y-17.4), (4, Y-18.6), (3.4, Y-21), (4, Y-22), (4, Y-26.4), (2.8, Y-27.4), (2.6, Y-35.6), (3, Y-36), (3, Y-39), (2.2, Y-39.6), (1.4, Y-54)]); bol(g, x, Y-56.4, 2.4, 2.4, hoog=2.4, uit=uit); naaldje(g, x, uit, [(.9, Y-58.4), (0, Y-67)])


def spits_8(g, x, Y, uit=-5):
    """De zwaardere, versierde hoeknaald: Y is de bovenkant van de kroonlijst waar hij op staat."""
    g.vlak((x-7.4, Y-11, x+7.4, Y), uit+7.4, -uit+7.4); naaldje(g, x, uit, [(9, Y-10.6), (9.6, Y-13), (12.4, Y-18), (12.4, Y-20), (9, Y-21), (8, Y-22), (7.4, Y-23.6), (7.4, Y-29), (6, Y-30.6), (5.6, Y-33), (5, Y-38), (5.2, Y-39), (5.2, Y-43), (4.4, Y-44.6), (4.2, Y-50), (4.6, Y-51), (4.6, Y-54), (3.8, Y-56), (3.4, Y-64), (3.8, Y-65), (3.8, Y-68), (2.6, Y-70), (1.6, Y-79)])
    bol(g, x, Y-81.4, 2.7, 2.7, hoog=2.7, uit=uit); naaldje(g, x, uit, [(1, Y-84), (0, Y-94)]); [bol(g, x+a, Y-26, 1.8, 1.8, hoog=1.8, uit=uit+7) for a in (-3.6, 3.6)]; [krul(g, x+s*10.6, y, 3.4, s, b if s > 0 else 180-b, 1.3, .3, uit=uit) for s in (-1, 1) for y, b in ((Y-12.6, 90), (Y-4, 270))]


def bandpaneel(g, x0, y0, x1, y1, uit, r=4.6, mat=N):
    """Een vulling van bandwerk: een ruitvormig schild met een bol en vier krullen in de hoeken."""
    cx, cy = (x0+x1)/2, (y0+y1)/2; a, b = (x1-x0)/2, (y1-y0)/2; g.vlak((x0, y0, x1, y1), uit, 1)
    q = Polygon(vloei([(cx, cy-b*.92), (cx+a*.2, cy-b*.5), (cx+a*.52, cy-b*.3), (cx+a*.44, cy), (cx+a*.52, cy+b*.3), (cx+a*.2, cy+b*.5), (cx, cy+b*.92), (cx-a*.2, cy+b*.5), (cx-a*.52, cy+b*.3), (cx-a*.44, cy), (cx-a*.52, cy-b*.3), (cx-a*.2, cy-b*.5), (cx, cy-b*.92)], 3)).buffer(0); g.vlak(q, uit+1.4, 0, mat); rand_(g, q.simplify(.08), 'r.8+.8 r.8-.5', uit+1.4, 1, mat); g.knop(cx, cy, r, f'r1+1.4 r.8-.8 k{r-1.8:.1f}+{r*.5:.1f}', uit+1.4, mat)
    for s in (-1, 1): [krul(g, cx+s*a*.8, cy+t*b*.62, min(a*.17, b*.3), s*t, 90 if t > 0 else 270, 1.4, .3, vloei([(cx+s*a*.6, cy+t*b*.05), (cx+s*a*.68, cy+t*b*.24)], 3), uit) for t in (-1, 1)]; bol(g, cx+s*a*.62, cy, 1.2, 1.2, hoog=1.2, uit=uit)


def herm_8(g, x, top, voet, uit=3, kant=1, vrouw=1):
    """Een herme: buste met kapiteelplaat, een versierde taps toelopende schacht en een voet."""
    g.vlak((x-9.4, top, x+9.4, voet), uit-2, 14); kap_(g, x-8.6, x+8.6, top+6, 'r1+1 k2+2 r1+1 r1+1', uit, 1); bustebeeld(g, x, top+6, 41, uit-1, kant, vrouw, not vrouw)
    wigsteen(g, (x-7.4, x+7.4), (x-5.4, x+5.4), [(uit+3, top+46), (uit+3, voet-15)], 1); masker_(g, x, top+56, 9, uit+3, .6); klokjes(g, x, top+64, voet-18, 5.4, 2.4, 4, uit+3); [steel(g, [(x+s*6.6, top+48), (x+s*4.9, voet-16)], .7, .7, uit+3, 1.2) for s in (-1, 1)]
    kap_(g, x-6, x+6, voet-11, 't2.4+2 r1-.8 k1.4-1', uit, 1); g.vlak((x-8.6, voet-11, x+8.6, voet), uit+2, 1)


@_diep(1.6)
def fig_8(g):
    # 8: rijke Renaissancetop met een beeld, pinakels, hermen, rolwerk, een balustrade en een fries met leeuwenkoppen.
    c = 549.5; m = 548.4
    # Het beeld op zijn voetstuk, tussen de zwanenhalzen.
    gewaadbeeld(g, m, 636.6, 697.4, -6); g.vlak((m-7.4, 697, m+7.4, 705), 2, 12); rand_(g, (m-6.6, 698, m+6.6, 704), 'r.8+.8 r.8-.5', 2); kap_(g, m-7, m+7, 711, 'k2.4+2.4 r1+1 r1+.8 r1.4-1', 2, 12)
    g.vlak((m-6, 710, m+6, 746), 0, 12); [krul(g, m+s*5.6, 714.6, 3.6, s, 270, 1.4, .3, uit=2) for s in (-1, 1)]; bol(g, m, 715, 3, 2.6, hoog=3, uit=1); kap_(g, m-6, m+6, 724, 'r1+1 k1.6+1 r1-.4', 2, 12); g.vlak((m-7.2, 723.6, m+7.2, 731.4), 4, 12); sch = Polygon(vloei([(m-6, 733), (m, 731.6), (m+6, 733), (m+5.4, 739), (m, 745), (m-5.4, 739), (m-6, 733)], 4)).buffer(0); g.vlak(sch, 3, 1); rand_(g, sch.simplify(.05), 'r1+1.2 r.8-.6', 3); bol(g, m, 736, 2.6, 2.8, hoog=2, uit=3)
    for s in (-1, 1):
        w = vloei([(m-6.6, 726.6), (m-10, 725), (m-15, 729), (m-20, 737), (m-26, 742.6), (m-33, 742)], 5); w = [(m+s*(x-m), y) for x, y in w]; g.lijst(w[::1] if s > 0 else w[::-1], 'r1.4+1.4 r1.6-.6 r1.4+1.4 r1-1', 2, 0, N, 14); krul(g, m+s*33.4, 737.6, 5.6, -s, 270, 1.8, .24, uit=1); ty = Polygon([*w, (m+s*33, 746), (m+s*6, 746)]).buffer(0); g.vlak(ty, 0, 12); [bol(g, m+s*11, y, 1, 1, hoog=1, uit=0) for y in (737, 742)]
        g.vlak([(m+s*30, 728), (m+s*37.6, 728), (m+s*39, 732), (m+s*39, 746), (m+s*28, 746)], -.4, 12); pinakel_8(g, m+s*33.4, 728.6)
    # Het bovenste hoofdgestel en de verdieping met twee cartouches.
    kap_(g, c-43, c+43, 752, 'r1+1 k2+2 r1+1 r1.6+1.6 r1.4+1', 2, 14); g.vlak((c-43, 751.6, c+43, 760.6), 1, 14); triglief(g, m-4.6, m+4.6, 752.4, 760, 3); [rand_(g, (c+s*35.4-5, 752.6, c+s*35.4+5, 759.4), 'r1+1.2 r1-.6', 1.6) for s in (-1, 1)]; [schulp(g, c+s*18, 752.6, 7, 1) for s in (-1, 1)]; kap_(g, c-42, c+42, 767.6, 'r1.6+1 r2+.8 r1.4+1 r2-.6', 2, 14)
    g.vlak((c-40, 767, c+40, 860), -1, 13)
    for s in (-1, 1):
        x = c+s*32; g.zuil(x, 828, 768, 4.6, 'korinthisch', 0, 14); g.vlak((x-5.6, 828, x+5.6, 859), 3.6, 1); kap_(g, x-5.6, x+5.6, 830, 'r1+.6 r1+.6', 3.6, 1); masker_(g, x, 838, 9, 3.6, .8); klokjes(g, x, 844, 857, 4, 6, 2, 3.6); [g.vlak((min(x+s*a, x+s*(a+1.6)), 768, max(x+s*a, x+s*(a+1.6)), 859), 0, 1) for a in (6.4,)]
    v = box(c-25, 768.6, c+25, 808.6).buffer(-3).buffer(3); g.vlak(v, 0, 1); rand_(g, v.simplify(.02), 'r1.4+1.4 r1.2-1.2', 0); t = Polygon(vloei([(m-15.6, 780), (m-6, 780.6), (m, 776), (m+6, 780.6), (m+15.6, 780), (m+15, 785), (m+18.4, 789.4), (m+15, 794), (m+15.6, 799.4), (m+5, 799), (m, 803), (m-5, 799), (m-15.6, 799.4), (m-15, 794), (m-18.4, 789.4), (m-15, 785), (m-15.6, 780)], 3)).buffer(0); g.vlak(t, 1.6, 1); rand_(g, t.simplify(.06), 'r1+1 r1-.6', 1.6); g.vlak((m-11.6, 783.4, m+11.6, 796), 2, 0, ZWART); rand_(g, (m-13, 782, m+13, 797.4), 'r1.4+1.4 r.8-.6', 1.6); schrift(g, '1612', m-9.4, m+9.4, 793.6, 8, 2, .9)
    for s in (-1, 1): krul(g, m+s*11, 774, 4, s, 270, 1.4, .3, vloei([(m+s*2, 771.4), (m+s*6, 770.4)], 3), 0); krul(g, m+s*20, 777, 4, -s, 270, 1.4, .3, uit=0); krul(g, m+s*20, 802, 4, s, 90, 1.4, .3, [(m+s*22.6, 790), (m+s*22, 796)], 0); krul(g, m+s*10.6, 804, 3.4, -s, 90, 1.4, .3, uit=0); bloemblad(g, m+s*18, 783, 7, 4, s*30, 1.6, 0, .5); bloemblad(g, m+s*4, 802, 8, 4, s*130, 1.6, 0, .5)
    g.vlak((c-26, 809.6, c+26, 818.6), 2, 14); kap_(g, c-26, c+26, 811.4, 'r1+1 r.8-.4', 2, 1); [g.vlak([(c-24+3.45*i, 811.8), (c-22.2+3.45*i, 811.8), (c-22.8+3.45*i, 817.6), (c-24.2+3.45*i, 817.6)], 3.2, 0) for i in range(14)]
    v = box(c-25, 819.6, c+25, 858.4); g.vlak(v, 0, 1); rand_(g, v, 'r1+1.4 r1-1', 0); y = 838.6; q = Polygon(vloei([(m, 823), (m+4, 829), (m+10, 833), (m+18, y), (m+10, 844.4), (m+4, 849), (m, 855), (m-4, 849), (m-10, 844.4), (m-18, y), (m-10, 833), (m-4, 829), (m, 823)], 4)).buffer(0); g.vlak(q, 1.4, 1); rand_(g, q.simplify(.06), 'r1+1 r1-.6', 1.4); g.knop(m, y, 8.6, 'r1.4+1.6 r1-1.2 k6.2+1.4', 1.4); [bol(g, m+a, y+e, 1.2, 1.2, hoog=1.2, uit=1.4) for a, e in ((0, -11), (0, 11), (-12, 0), (12, 0))]
    for s in (-1, 1): krul(g, m+s*15, 829, 5, -s, 90, 1.5, .28, vloei([(m+s*4, 821.4), (m+s*9, 822)], 3), 0); krul(g, m+s*16, 850, 5, s, 270, 1.5, .28, vloei([(m+s*4, 856.6), (m+s*9, 856)], 3), 0); bloemblad(g, m+s*19, 838, 11, 5, s*160, 1.8, 0, .5); bloemblad(g, m+s*19, 836, 9, 5, s*20, 1.8, 0, .5); bloemblad(g, m+s*10, 851, 8, 4, s*-60, 1.6, 0, .5)
    kap_(g, c-42, c+42, 867, 'k2+2 r1.6-1 r1+1.6 r2.4+1', 2, 14)
    # Vogelkoppen opzij van de verdieping.
    for s in (-1, 1):
        x = c+s*41; V = Polygon([(x, 808), (x+s*4, 812), (x+s*8, 817), (x+s*13.4, 820.6), (x+s*13, 825), (x+s*8, 823.6), (x+s*4.6, 828), (x+s*8, 836), (x+s*11, 845), (x+s*10, 850), (x, 850)]); g.vlak(V.buffer(0), -4, 8); bol(g, x+s*4.6, 819, 4.4, 4.6, hoog=4, uit=-3.4); bloemblad(g, x+s*7, 820.4, 8, 4, s*105, 2.4, -3, .6); [bloemblad(g, x+s*(1.6+i*1.7), 824, 20+3*i, 4.4, s*(178-9*i), 2, -4+.3*i, .5) for i in range(4)]; krul(g, x+s*5, 846, 4.4, s, 90, 1.3, .3, uit=-4)
    # Het attiek ertussen met het opschrift, en het rolwerk met een kopje onder de tweede pinakel.
    g.vlak((c-41, 866.6, c+41, 902), 0, 14); [bandpaneel(g, a, 871, e, 898, 1, 2.6) for a, e in ((c-39, c-26), (c+26, c+39))]; [g.samen(lambda a=a: [bloem(g, c+a, y, 3.6, 6, 1) for y in (876, 885, 894)]) for a in (-19.6, 19.6)]
    q = (c-14, 872, c+14, 898); g.vlak(q, 1.6, 1); rand_(g, q, 'r1.4+1.4 r1-.8', 1.6); q = (c-9.6, 880, c+9.6, 889); g.vlak(q, 3, 0); rand_(g, q, 'r1+1', 3); [krul(g, c+s*7, y, 3, s if y < 880 else -s, 270 if y < 880 else 90, 1.3, .3, [(c+s*2, y)], 1.6) for s in (-1, 1) for y in (876.4, 893.6)]
    for s in (-1, 1):
        x = c+s*71; P8 = Polygon([(c+s*41, 852), (c+s*49, 850), (c+s*56, 855), (c+s*59, 864), (x-s*8, 864), (x+s*8, 864), (x+s*9.6, 870), (x+s*8, 880), (x+s*4, 886), (x+s*10, 892), (x+s*15, 900.6), (c+s*41, 900.6)]).buffer(0); g.vlak(P8, -5, 8, N, [Polygon(vloei([(c+s*53, 860), (c+s*49, 868), (c+s*52, 878), (c+s*57, 871), (c+s*53, 860)], 4)).buffer(0)])
        pinakel_8(g, x, 865); krul(g, c+s*52, 872, 6, s, 180 if s < 0 else 0, 1.5, .28, vloei([(c+s*41, 856), (c+s*48, 853), (c+s*55, 858), (c+s*58, 868)], 4), -4); krul(g, x+s*13.6, 894, 7, s, 180 if s < 0 else 0, 1.6, .26, vloei([(x+s*3, 884), (x+s*10, 881), (x+s*18, 884), (x+s*20.4, 890)], 4), -4); krul(g, x+s*6, 877, 4.6, -s, 90, 1.4, .3, uit=-4); kop(g, x-s*2, 877, 10, -3, 'golf'); [bloemblad(g, x-s*(5+3*i), 880+3*i, 15, 6, s*(200+18*i), 2.4, -4+.4*i, .5) for i in range(4)]; acanthus(g, x-s*1, 887, 900, 8, -4, 3); [bol(g, x-s*(12+5*i), 898.6-abs(i-1.5), 2.4, 1.8, hoog=1.6, uit=-4) for i in range(4)]
        spits_8(g, c+s*101.6, 903)
    # Het grote hoofdgestel met een fries van bogen.
    kap_(g, c-112, c+112, 912, 'r1.4+1 r1.6+.8 k2+2.6 r1.4+1 r2+1.6', 2, 14); g.vlak((c-112, 911.6, c+112, 926), 0, 14); blk = [(c+d, 8) for d in (-101.6, -32, 32, 101.6)]
    for x, w in blk: q = (x-w, 912.4, x+w, 924); g.vlak(q, 2, 0); rand_(g, q, 'r1.4+1.2 r1-.7', 2); diamantblok(g, x-4, x+4, 916, 920.6, 2, 1.8)
    triglief(g, c-5, c+5, 912.4, 924, 2)
    for a, e in ((c-93.4, c-40.4), (c-23.6, c-5.6), (c+5.6, c+23.6), (c+40.4, c+93.4)):
        n = round((e-a)/6); d = (e-a)/n; [g.lijst([(a+d*i+.6, 924), *cirkelboog(a+d*(i+.5), 917, d/2-.6, 180, 0, stap=20), (a+d*(i+1)-.6, 924)][::-1], 'r1+1.2', 0, 0) for i in range(n)]
    kap_(g, c-112, c+112, 932, 'r1.6+1 r1.6+.6 r1.4+1 r2-1', 1, 14)
    # De hoofdverdieping: hermen, panelen en gladde muurvlakken.
    H8 = [c-100, c-32, c+31.6, c+100.4]; g.vlak((c-111, 931, c+111, 1031), 0, 14); [herm_8(g, x, 928, 1031, 2, 1 if x < c else -1, w_) for x, w_ in zip(H8, (1, 1, 1, 0))]; [bandpaneel(g, a, 934, e, 960, .6, 5) for a, e in ((c-89, c-42.6), (c-21.4, c+21), (c+42.4, c+89.6))]
    for a, e in ((c-90, c-42), (c-22, c+22), (c+42, c+90.6)): kap_(g, a, e, 974, 'r1+1 r1.4-.4 k3+2 r1+1 r1.6+1 r1.4-.6', 1, 1, links=0, rechts=0); n = round((e-a)/3.4); [bol(g, a+(e-a)*(i+.5)/n, 968.6, 1, 1.4, hoog=1.2, uit=2.6) for i in range(n)]; kap_(g, a, e, 1031, 'r1.4+1 r1.6-.4', 0, 1, links=0, rechts=0)
    # De grote rolwerkvleugels met vogelkoppen.
    for s in (-1, 1):
        X = lambda x: c+s*(549.5-x); W8 = Polygon([(X(438), 928), (X(434), 929), (X(431), 936), (X(425), 944), (X(417), 943), (X(414), 950), (X(420), 957), (X(411), 964), (X(406), 968), (X(400), 971), (X(397), 977), (X(401), 984), (X(394), 990), (X(388), 996), (X(384), 1004), (X(377), 1008), (X(375), 1016), (X(379), 1023), (X(377), 1028), (X(438), 1028)]).buffer(0)
        o = [Polygon(vloei([(X(a), b) for a, b in p], 4)).buffer(0) for p in ([(407, 1000), (403, 1008), (396, 1014), (404, 1022), (414, 1018), (411, 1008), (407, 1000)], [(432, 940), (427, 950), (430, 962), (435, 952), (432, 940)], [(405, 985), (412, 996), (424, 995), (426, 986), (414, 990), (405, 985)], [(424, 1006), (420, 1016), (426, 1023), (432, 1014), (424, 1006)])]; g.vlak(W8, -5, 8, N, o)
        krul(g, X(387), 1013, 10.4, -1 if s < 0 else 1, 90, 1.8, .24, vloei([(X(408), 984), (X(399), 990), (X(391), 997)], 4), -4); krul(g, X(417), 977, 11.4, 1 if s < 0 else -1, 180 if s < 0 else 0, 1.8, .24, vloei([(X(432), 1000), (X(420), 996), (X(408), 988)], 4), -4); krul(g, X(410), 1014, 7, 1 if s < 0 else -1, 90, 1.4, .28, None, -4)
        steel(g, vloei([(X(436), 929), (X(432), 940), (X(424), 952), (X(414), 963)], 5), 2, 1.6, -4, 1.3); steel(g, vloei([(X(434), 1026), (X(426), 1014), (X(430), 1002), (X(434), 986)], 5), 1.8, 1.6, -4, 1.3); [bloemblad(g, X(436-3.4*i), 936+8*i, 19, 6, s*(200-8*i), 2, -4+.3*i, .5) for i in range(4)]
        klimmer(g, X, -4, 1 if s < 0 else -1); [bol(g, X(a), e, 1.8, 1.8, hoog=1.8, uit=-4) for a, e in ((388, 1026), (412, 1017), (434, 1017), (417, 993), (435, 973))]
    # De balustrade: taps toelopende stijlen, vier brede pijlers met groeven, en schelpen met draperieën ertussen.
    g.vlak((375, 1031, 725, 1041.6), 4, 14); kap_(g, 375, 725, 1034.4, 'r1+1 r1+.6 r2+1', 4, 14); g.vlak((375, 1089.6, 725, 1096.6), 5, 14)
    def stijl8(x, u=0): wigsteen(g, (x-5.4, x+5.4), (x-3.4, x+3.4), [(u+6, 1047), (u+3.6, 1084)], 6); g.vlak((x-4, 1041, x+4, 1044), u+3, 6); kap_(g, x-5.4, x+5.4, 1047, 'k1.6-.6 r1.4-1', u+6, 6); kap_(g, x-4, x+4, 1090, 'r3+1.4 k2-1.4 r1-.4', u+3.6, 6)
    [stijl8(x) for x in (391.4, 414.4, 708.6, 686.6)]; [stijl8(c+s*d, 0) for s in (-1, 1) for d in (64.4, 0) if d]; stijl8(c); g.vlak((c-114, 1041, c+114, 1090), -3, 10)
    for x in H8:
        g.vlak([(x-14, 1041), (x+14, 1041), (x+11, 1090), (x-11, 1090)], 2, 6); kap_(g, x-13.4, x+13.4, 1048.6, 'r1+.6 k3+1.4 r1.6+1', 4, 1); [bol(g, x-12+4*i, 1046.6, 1.3, 1.3, hoog=1.4, uit=4.6) for i in range(7)]; [g.vlak([(x+a*1.12-1.5, 1050), (x+a*1.12+1.5, 1050), (x+a*.88+1.2, 1083), (x+a*.88-1.2, 1083)], 4, 0) for a in (-10, -5, 5, 10)]; g.samen(lambda x=x: [bol(g, x, 1051+3.1*i, 1.2, 1.4, hoog=1.4, uit=2) for i in range(11)]); kap_(g, x-11.6, x+11.6, 1090, 'r3+1.4 k2-1.4', 4, 1)
    for x in (c-76, c-52, c-13, c+13, c+52, c+76.6):
        w = 7.4 if abs(x-c) > 20 else 6.4; schulp(g, x, 1043, w, -2, 16); g.samen(lambda x=x, w=w: [steel(g, vloei([(x-w+2*w*i/8, 1060+4*math.sin(math.pi*i/8)), (x-w*.94+2*w*.94*i/8+(-1)**i*.6, 1074), (x-w+2*w*i/8, 1088)], 4), 1.1, 1.3, -2.6+(i % 2)*.8, 1.2) for i in range(9)])
    # De onderste kroonlijst: tanden, een fries met leeuwenkoppen en maskers, de architraaf en de steenlagen.
    kap_(g, 375, 725, 1113, 'r2+1.4 r1.6-.8 r1.4+1 k3+4 r1+1 r3.4+2 r1.6+1 r2.4-1', 0, 14, links=0, rechts=0); g.vlak((375, 1112.6, 725, 1149), 0, 14); g.vlak((375, 1112.8, 725, 1114.6), 2.6, 0); [g.vlak((384.6+18.45*i, 1115.4, 394+18.45*i, 1123.4), 3.4, 0) for i in range(18)]; [rand_(g, (384.6+18.45*i, 1115.4, 394+18.45*i, 1123.4), 'r1.2+1 r1-1.4', 3.4) for i in range(18)]; kap_(g, 375, 725, 1126, 'r1.4+1.4', 0, 1, links=0, rechts=0)
    for x in (c-100, c+100.6): g.vlak((x-10, 1116, x+10, 1150), 3, 1); leeuwenkop(g, x, 1132, .5, 3, 1, .55); g.vlak([(x-9, 1150), (x+9, 1150), (x+7, 1156), (x+3, 1160), (x-3, 1160), (x-7, 1156)], 6, 1)
    for x in (c-32, c+32): g.vlak((x-7, 1118, x+7, 1150), 3, 1); kop(g, x, 1128, 13, 3, 'blad', vrouw=0); g.samen(lambda x=x: [bloemblad(g, x, 1136, 13, 5, 180+a, 2, 3, .5) for a in (-28, 0, 28)]); g.vlak([(x-7, 1150), (x+7, 1150), (x+3, 1158), (x-3, 1158)], 5, 1)
    for a, e in ((c-88, c-41), (c-24, c+24), (c+41, c+89)): x = (a+e)/2; kop(g, x, 1137, 11, 1, 'krul'); g.samen(lambda x=x: [vleugel(g, x+s*5, 1138, 16, 11, s, .6, 12, rijen=2) for s in (-1, 1)]); [krul(g, x+s*17, 1133, 5, -s, 90, 1.5, .28, None, .4) or bloemblad(g, x+s*17, 1141, 9, 5, s*70, 1.6, .4, .5) for s in (-1, 1)]
    g.samen(lambda: [rankwerk(g, a, e, 1127, 1148, 4, .4, bloemen=4) for a, e in ((377, 437), (663, 723))]); kap_(g, 375, 725, 1159, 'r1.6+1 r1+.6 r1.6+.8 r1+.6 k3+2 r1.4+1', 0, 14, links=0, rechts=0)
    natuur(g, (378, 1159.4, 725, 1172), [(370, 1165.6, 730, 1165.6), *[(383+11.6*i, 1159, 383+11.6*i, 1165.6) for i in range(30)], *[(389+26 *i, 1165.6, 389+26*i, 1173) for i in range(13)]], None, 0, 1.2, 14)


def schulp(g, x, y, r, uit, hoog=0):
    """Een hangende schelp: een waaier van ribben vanuit een bovenrand."""
    h = hoog or r; g.samen(lambda: [bloemblad(g, x, y, math.hypot(r*math.sin(a), h*math.cos(a))*.98, r*.42, 180-math.degrees(math.atan2(r*math.sin(a), h*math.cos(a))), 1.8, uit, .1, N, .8) for a in (math.radians(-78+26*i) for i in range(7))]); bol(g, x, y+.6, r*.24, r*.2, hoog=2, uit=uit)


# ---- Figuur 14 ----
def segmentgevel(g, c, h, y, top, uit, diep=14, leden_='r1.2+1 k2.4+2 r1.2+1 r1.6+1', veld=0):
    """Een segmentvormig fronton op de lijst y, met de binnenlijst en het veld."""
    f = segment(c-h, c+h, y, top); bg = cirkelboog(f[0], f[1], f[2], 90+f[3], 90-f[3], stap=3); g.lijst(bg, leden_, uit, 3, N, diep+uit); g.vlak(Polygon([*bg, (c+h, y+.4), (c-h, y+.4)]).buffer(0), veld, diep); k = segment(c-h+9, c+h-9, y, top+7); g.lijst(cirkelboog(k[0], k[1], k[2], 90+k[3], 90-k[3], stap=4), 'r1.2+1.4 r1-.7', veld, 3); return f


@_diep(1.8)
def fig_14(g):
    # 14: het klokhuis met "DEPART.": pilasters, een segmentvormig fronton met een monogram en twee halve frontons met rolwerk.
    c = 190.4; g.vlak((c-51, 1280, c+51, 1381), 0, 14)
    segmentgevel(g, c, 60, 1266, 1228.6, 3); kap_(g, c-51.4, c+51.4, 1281, 'r1.4+1 k3.4+3.4 r1+1 r1.6+1.4 r3+1.6 r2.4+1.4 r1.6+.8', 1, 14); g.vlak((c-54, 1266, c+54, 1272), 4, 14)
    g.samen(lambda: [bloemblad(g, c+s*(22+5.6*i), 1262-1.4*(i % 2), 13-2*i, 5, s*(10+14*i), 1.8, .4, .5) for s in (-1, 1) for i in range(4)]); [krul(g, c+s*27, 1258, 4.4, -s, 90, 1.4, .3, uit=.4) for s in (-1, 1)]
    # Het schild met het monogram op een console.
    q = Polygon(vloei([(c-21.6, 1225), (c-14, 1229), (c-16.4, 1240), (c-15.6, 1254), (c-7, 1263), (c, 1268), (c+7, 1263), (c+15.6, 1254), (c+16.4, 1240), (c+14, 1229), (c+21.6, 1225), (c+22, 1234), (c+18, 1250), (c+9, 1266), (c, 1272), (c-9, 1266), (c-18, 1250), (c-22, 1234), (c-21.6, 1225)], 4)).buffer(0); q = unary_union([q, Point(c, 1247.6).buffer(15), box(c-14, 1226, c+14, 1240)]); g.vlak(q, 6, 16); [krul(g, c+s*20, 1230, 5, s, 180 if s > 0 else 0, 1.3, .3, uit=6) for s in (-1, 1)]
    g.knop(c, 1247.6, 14, 'r1.6+1.6 r1.6-.8 k3+1.6 r1-1.4 h1-1', 6); g.knop(c, 1247.6, 8.6, 'k7+1', 6); [g.lijst(ellips_(c+a, 1247.6, 2.4, 6), 'r1+1.2', 7, 1) for a in (-1.6, 1.6)]
    P = Polygon(vloei([(c-6, 1231), (c-9, 1224), (c-14, 1221), (c-12, 1214.6), (c-5, 1216), (c, 1212.6), (c+5, 1216), (c+12, 1214.6), (c+14, 1221), (c+9, 1224), (c+6, 1231), (c-6, 1231)], 4)).buffer(0); g.vlak(P, 3, 13); g.samen(lambda: [bloemblad(g, c, 1230, l, 6, a, 2.4, 4, .5) for l, a in ((13, -44), (13, 44), (16, -22), (16, 22), (18, 0))]); [krul(g, c+s*11, 1217.6, 3.4, s, 270, 1.4, .3, uit=4) for s in (-1, 1)]; [bloemblad(g, c+s*14, 1231, 9, 4, s*170, 1.6, 6, .5) for s in (-1, 1)]; g.samen(lambda: [bloemblad(g, c, 1262, l, 4.6, 180+a, 2, 6, .4) for l, a in ((12, 0), (10, -30), (10, 30))])
    # Fries, pilasters en de klok in haar kader.
    kap_(g, c-50, c+50, 1286, 'r1+.6 r3.6-.4 r1+.6', .6, 14)
    for s in (-1, 1):
        x = c+s*40.6; g.pilaster(x-6.6, x+6.6, 1354, 1286, 4, 't2.4+2 r1-.8 k1.4-1', '', 5, 14, N); acanthus(g, x, 1288, 1300, 14, 4, 3); [krul(g, x+t*6.6, 1289, 3, t, 270, 1.3, .3, uit=5) for t in (-1, 1)]; g.vlak((x-10, 1284.6, x+10, 1287), 7, 1); g.vlak((x-8.4, 1353, x+8.4, 1358), 6, 1)
    F = box(c-31.6, 1290, c+31.6, 1353); g.vlak(F, 0, 1); rand_(g, F, 'r1.4+2 r1-1', 0); g.vlak(Point(c, 1321.6).buffer(28.4, quad_segs=16), 3, 0, ZWART); g.samen(lambda: [bol(g, c+r*math.sin(math.radians(a)), 1321.6-r*math.cos(math.radians(a)), .8+r*.022, .9+r*.03, None, a, hoog=.8, uit=3, mat=WIT) for r in (10, 13.4, 17, 21.6) for a in range(0, 360, 15)]); wijzer = [(c-1.6, 1327), (c+1.6, 1327), (c+1.2, 1314), (c-1.2, 1314)]; kring(g, c, 1321.6, 28, 'r1.4+1.6 k1.6-1', 1.4); g.samen(lambda: [bol(g, c+26*math.cos(math.radians(a)), 1321.6+26*math.sin(math.radians(a)), .8, .8, hoog=.8, uit=3.4) for a in range(0, 360, 10)]); g.vlak(Point(c, 1321.6).buffer(7, quad_segs=8), 3.8, 0, WIT); rondom(g, c, 1321.6, -28, lambda: g.vlak(wijzer, 4.4, 0, ZWART))
    for s in (-1, 1):
        for t in (-1, 1): v = Polygon([(c+s*29, 1321.6+t*29), (c+s*29, 1321.6+t*15.6), (c+s*15.6, 1321.6+t*29)]); rand_(g, v, 'r1+1.2 r1-.7', .4); bol(g, c+s*25.6, 1321.6+t*25.6, 1.4, 1.4, hoog=1.4, uit=.4)
    kop(g, c, 1289.6, 9, 4, 'blad'); g.samen(lambda: [bloemblad(g, c, 1348, l, 5, 180+a, 2, 4, .5) for l, a in ((10, 0), (9, -40), (9, 40))])
    # De holle zijkanten, het voetstuk met het jaartal en de halve frontons.
    for s in (-1, 1): g.vlak([(c+s*49, 1285), (c+s*50, 1285), *vloei([(c+s*50.4, 1330), (c+s*52, 1337), (c+s*58, 1343), (c+s*64.6, 1348)], 5), (c+s*64.6, 1356), (c+s*49, 1356)], -2, 12)
    g.vlak((c-50.6, 1357, c+50.6, 1381), 2, 14); kap_(g, c-49, c+49, 1361.6, 'r1+1.6 r1.4+1 r1.6-1', 2, 14); g.vlak((c-50.6, 1372.6, c+50.6, 1374.4), 3, 0); [voeglijn(g, (c+a, y0), (c+a, y1), 2.1, .5) for a, y0, y1 in ((-32.6, 1361, 1373), (32.6, 1361, 1373), (-32.6, 1374, 1381), (-13.4, 1374, 1381), (13.4, 1374, 1381), (32.6, 1374, 1381))]; q = (c-10, 1360.6, c+10, 1372.8); g.vlak(q, 4, 0, ZWART); rand_(g, q, 'r1.4+1.4 r1-.6', 3); schrift(g, '1847', c-7.4, c+7.4, 1370.4, 6.6, 4, .8); [bloemblad(g, c+s*14, 1362, 12, 5, s*120, 2, 2, .5) or bloemblad(g, c+s*15, 1361, 9, 4, s*160, 2, 2, .5) for s in (-1, 1)]
    for s in (-1, 1):
        bg = vloei([(c+s*101, 1379.4), (c+s*92, 1369), (c+s*82, 1361), (c+s*72, 1356.4), (c+s*63, 1355)], 5); g.lijst(bg if s < 0 else bg[::-1], 'r1.2+1 k2+1.4 r1.4+1', 2, 0, N, 14); q = Polygon([*bg, (c+s*56, 1360), (c+s*51, 1368), (c+s*53, 1381), (c+s*101, 1381)]).buffer(0); g.vlak(q, 0, 12); krul(g, c+s*61.6, 1365, 10, -s, 90, 1.3, .24, [bg[-2]], 1); bloem(g, c+s*61.6, 1365, 6.4, 8, 1.4); krul(g, c+s*76.8, 1373.4, 4.6, s, 180 if s > 0 else 0, 1.6, .28, None, .4); bloemblad(g, c+s*80, 1377, 12, 4, s*96, 1.6, .4, .5)
    # De onderbouw: kroonlijst, pilasters met panelen en het opschrift.
    kap_(g, c-91, c+91, 1399, 'r2+1 h9.6+6 r1.4+1.4 r1+1 r3+1.4 r1.6+1', 0, 14); g.vlak((c-91, 1398, c+91, 1446), 0, 14)
    for s in (-1, 1): x = c+s*78; g.vlak((x-13, 1398, x+13, 1446), 3, 0); kap_(g, x-13, x+13, 1408.6, 'r1.4+.8 r2.4-.2 r1.4+1 r2-.4 r1.8+1.6', 3, 1); q = (x-11, 1410, x+11, 1444); rand_(g, q, 'r2.6+1.6 r1.4-1.2 r1.2+.8', 3); g.vlak((x-5.4, 1415.6, x+5.4, 1438.6), 4, 0)
    q = (c-60, 1402.4, c+61.6, 1442.4); rand_(g, q, 'r1.2+1.4 r1.4-.7 r1.6+1 r1-1.2', 0); q = (c-52, 1411, c+53.4, 1433.6); rand_(g, q, 'r2+2 r1.2-1.2', 0); g.vlak((c-50, 1413, c+51.4, 1431.6), .8, 0); schrift(g, 'DEPART.', c-36, c+43.6, 1428.4, 12.4, .8, 1.2, ZWART)
    for x0, x1 in ((72.4, 100), (281.6, 309)): kap_(g, x0, x1, 1430, 'r1.6-.4 r1.6+1 r2+1 r3.4+1.4', 0, 14, links=0, rechts=0); g.vlak((x0, 1429.6, x1, 1446), 0, 14); L_ = [(x0, 1432.6), (x1-3, 1432.6), (x1-3, 1442.4), (x0, 1442.4)] if x0 < 200 else [(x1, 1442.4), (x0+3, 1442.4), (x0+3, 1432.6), (x1, 1432.6)]; g.lijst(L_[::-1], 'r1.4+1.4 r1-.7', 0, 0)
    for y0, y1, u in ((1445, 1451, 3), (1451, 1458.6, 1.4), (1458.6, 1463, 3), (1463, 1471, 5), (1471, 1478, 6.4), (1478, 1483.4, 5.4), (1483.4, 1489.6, 8)): g.vlak((72, y0, 309, y1), u, 14)
    [voeglijn(g, (x, 1451.4), (x, 1458.4), 1.5, .5) for x in (96.4, 129.6, 252, 285)]; kap_(g, 72, 309, 1451, 'r1.4+1 r3+.6 r1.4-1', 3, 1, links=0, rechts=0)


def ellips_(cx, cy, a, b, n=20): return [(cx+a*math.cos(2*math.pi*i/n), cy-b*math.sin(2*math.pi*i/n)) for i in range(n)][::-1]


# ---- Figuur 15 ----
def atlant(g, x, uit, kant):
    """Een atlant van voren: hoofd met baard, een arm achter het hoofd, de andere omlaag, een lendendoek en een tapse schacht."""
    X = lambda a: x+kant*a; k = Klei((x-32, 1280, x+32, 1364), .6); P = lambda *q: [(X(a), y) for a, y in q]
    k.vorm(Polygon(vloei(P((-4, 1305), (-14, 1309), (-18, 1315), (-14, 1326), (-12, 1336), (-14, 1344), (14, 1344), (13, 1334), (16, 1322), (18, 1313), (13, 1308), (5, 1305), (-4, 1305)), 4)).buffer(0), 11, 9)
    k.streng(P((0, 1312), (0, 1302)), 10, 10.6); [k.bult(X(s*7), 1317, 8, 6, 3).bult(X(s*4), 1328, 4.4, 3.4, 1.3).bult(X(s*4), 1335, 4.4, 3.6, 1.3).bult(X(s*7.4), 1320, 1.2, 1.2, .8) for s in (-1, 1)]; k.groef(P((0, 1312), (0, 1326), (0, 1341)), 1.8, 1.2).groef(P((-14, 1322), (-7, 1323.6), (0, 1321), (7, 1323.6), (14, 1322)), 1.6, 1.2).bult(X(0), 1334, 1.2, 1.4, -1.6)
    k.streng(vloei(P((-16, 1313), (-20, 1326), (-22, 1340), (-22.6, 1352)), 5), 8.4, 10, 0, 5).bol(X(-22.6), 1355, 3.4, 4.6, 7, 0, 0, .6); [k.groef(P((-24.4+1.4*i, 1354), (-24+1.4*i, 1358.6)), .9, 1.4) for i in range(3)]
    k.streng(vloei(P((16, 1312), (22, 1319), (24.6, 1325)), 4), 8.6, 10, 0, 6.6).streng(vloei(P((24.6, 1326), (24, 1312), (15, 1301), (8, 1293)), 5), 6.8, 12, 0, 5)
    hoofd_(k, X(-1), 1296, 7.6, 10.4, 17, .12*kant, 0, LOK, 1)
    k.vorm(Polygon(vloei(P((-14, 1343), (-4, 1346), (8, 1342), (18, 1334), (18.6, 1340), (15, 1350), (16, 1359), (8, 1357), (0, 1362), (-10, 1357), (-15, 1352), (-14, 1343)), 4)).buffer(0), 13, 5); plooien(k, [P((-14, 1346), (-2, 1350), (9, 1346), (18, 1337)), P((-14, 1350), (-2, 1354), (8, 1350), (17, 1342)), P((-12, 1354), (-2, 1358), (6, 1354), (15, 1348)), P((13, 1348), (14, 1353), (15, 1358))], 1.8, 1.8); k.klaar(g, uit, N, .5)
    wigsteen(g, (x-12, x+12), (x-7, x+7), [(uit+5, 1356), (uit+5, 1409)], 2); [steel(g, [(x+s*8.4, 1360), (x+s*4.4, 1406)], .8, .8, uit+5, 1.2) for s in (-1, 1)]; g.vlak((x-7, 1405, x+7, 1409), uit+6, 2)


def zij_atlant(g, x, uit, kant):
    """De buitenste atlant, driekwart van opzij gezien, met de arm over het hoofd."""
    X = lambda a: x+kant*a; P = lambda *q: [(X(a), y) for a, y in q]; k = Klei((x-24, 1278, x+24, 1372), .6)
    k.vorm(Polygon(vloei(P((-2, 1306), (-9, 1312), (-12, 1322), (-11, 1334), (-13, 1345), (6, 1350), (9, 1334), (12, 1318), (12, 1308), (4, 1304), (-2, 1306)), 4)).buffer(0), 11, 9); k.bult(X(-4), 1318, 7, 6, 3).bult(X(-3), 1333, 6, 6, 1.6).bult(X(-7), 1332, 1.2, 1.4, -1.4).groef(P((-11, 1323), (-4, 1325), (3, 1322)), 1.6, 1.2)
    k.streng(vloei(P((-7, 1311), (-14, 1317), (-19, 1319)), 4), 8, 10, 0, 6.4).streng(vloei(P((-19, 1320), (-18, 1308), (-14, 1298), (-7, 1291)), 5), 6.4, 11, 0, 4.6); k.streng(vloei(P((8, 1312), (4, 1300), (2, 1290), (4, 1284)), 5), 8.4, 9, 0, 6)
    hoofd_(k, X(-7), 1297, 6.6, 9.4, 15, -.4*kant, 0, [q for q in LOK if q[0]*kant > -1.2], 1); k.streng(vloei(P((-16, 1300), (-13, 1291), (-6, 1287.6)), 4), 5, 16, 0, 4)
    k.vorm(Polygon(vloei(P((-14, 1342), (-4, 1340), (8, 1334), (10, 1346), (0, 1352), (-10, 1352), (-13, 1360), (-14, 1368), (-10, 1369), (-14.6, 1356), (-14, 1342)), 4)).buffer(0), 12, 4); plooien(k, [P((-13, 1346), (-2, 1345), (8, 1339)), P((-12, 1350), (-2, 1349), (8, 1343)), P((-13, 1352), (-12, 1360), (-12, 1367))], 1.8, 1.8); k.klaar(g, uit, N, .5)
    g.vlak([*P((-11, 1352), (8, 1350), (9, 1409), (0, 1409))], uit+5, 7); g.vlak([*P((-7, 1358), (4, 1358), (5.4, 1404), (2, 1404))], uit+6, 0)


def liggende(g, X, uit):
    """Het naakt in het fronton: zittend op de lijst, de rug naar buiten en de hand op het schild."""
    P = lambda *q: [(X(a), y) for a, y in q]; x0, x1 = sorted((X(498), X(548))); k = Klei((x0, 1204, x1, 1266), .6)
    k.vorm(Polygon(vloei(P((519, 1219), (509, 1226), (504, 1237), (506, 1249), (514, 1256), (525, 1254), (526, 1244), (522, 1232), (524, 1222), (519, 1219)), 4)).buffer(0), 10, 9); k.streng(vloei(P((515, 1224), (524, 1236), (534, 1243), (540, 1245)), 5), 8, 12, 0, 4).streng(vloei(P((512, 1250), (524, 1250), (534, 1249)), 4), 13, 13, 0, 9).streng(vloei(P((534, 1249), (538, 1255), (543, 1262)), 4), 8.4, 11, 0, 5).streng(vloei(P((522, 1254), (528, 1257), (534, 1261)), 4), 8, 8, 0, 5).bol(X(544.6), 1262.4, 3.6, 2.4, 6)
    k.groef(P((511, 1228), (508, 1238), (511, 1248)), 2, 1.4).bult(X(518), 1238, 5, 7, 1.4).groef(P((523, 1240), (529, 1243), (534, 1246)), 1.4, 1.4); hoofd_(k, X(523.4), 1214.6, 6, 7.4, 14, .5 if X(1) > X(0) else -.5, 0, LOK); k.streng(vloei(P((527, 1218), (533, 1220), (536, 1226)), 4), 4, 9, 0, 3); k.klaar(g, uit, N, .5)


def vrouw_l(g, uit):
    # De zittende vrouw links: de arm op een blok, een hamer in de schoot en een schild achter de rug.
    B = lambda *q: Polygon(vloei([*q, q[0]], 4)).buffer(0); k = Klei((326, 1316, 444, 1428), .65); k.bol(364, 1385, 16, 20, 5, -14, 0, .3).bol(364, 1385, 12, 16, 6.4, -14, 0, .3)
    k.vorm(B((394, 1342), (384, 1346), (382, 1356), (388, 1366), (384, 1378), (398, 1388), (412, 1384), (416, 1370), (414, 1356), (420, 1350), (412, 1342), (403, 1340)), 14, 11).streng([(403, 1348), (404, 1338)], 9, 13)
    k.vorm(B((384, 1376), (374, 1384), (362, 1396), (350, 1406), (341, 1411), (350, 1417), (372, 1418), (392, 1416), (406, 1419), (414, 1412), (416, 1398), (412, 1386), (398, 1378)), 16, 13); k.streng(vloei([(400, 1384), (386, 1392), (366, 1404), (348, 1412)], 5), 17, 17, 0, 9).streng(vloei([(408, 1388), (404, 1398), (400, 1408), (397, 1416)], 4), 15, 19, 0, 9)
    k.streng(vloei([(348, 1411), (340, 1416), (332, 1420.6)], 4), 6, 8, 0, 3.6).streng(vloei([(398, 1412), (396, 1417), (394, 1420.6)], 3), 6, 13, 0, 4)
    k.streng(vloei([(388, 1347), (378, 1358), (368, 1365)], 4), 9.4, 13, 0, 7).streng(vloei([(368, 1365), (361, 1370), (359.6, 1378)], 4), 6.6, 10, 0, 4.4); k.bult(393, 1360, 6, 6, 3).bult(407, 1360, 6, 6, 3).groef([(385, 1366), (399, 1369), (412, 1365)], 1.8, 1.6)
    k.streng(vloei([(415, 1347), (426, 1354), (432, 1364)], 4), 10, 13, 0, 7.6).streng(vloei([(432, 1366), (420, 1367), (406, 1364.6)], 4), 7.4, 15, 0, 4.6).bol(404, 1364.4, 3.6, 2.8, 11); k.streng([(411, 1368), (419, 1400)], 3, 20, 0, 3).streng([(414, 1400), (424, 1402)], 6.4, 20, 0, 6.4)
    hoofd_(k, 403.6, 1331.4, 7.2, 9, 21, .2, 0, [(-1, -.2, .36), (-.9, .2, .3), (1, -.2, .3), (-1.1, .6, .3)]); k.streng(vloei([(394, 1330), (397, 1323), (405, 1321.6), (413, 1325), (415, 1331)], 5), 5, 21, 0, 4.4).streng(vloei([(393, 1333), (394, 1338), (391, 1342)], 3), 4, 12, 0, 2.6)
    plooien(k, [[(386, 1380), (374, 1390), (360, 1402), (346, 1411)], [(392, 1382), (384, 1394), (374, 1404), (362, 1413)], [(400, 1386), (394, 1396), (384, 1406), (378, 1415)], [(384, 1376), (396, 1382), (410, 1394), (416, 1396)], [(406, 1396), (404, 1406), (406, 1416)], [(396, 1398), (393, 1407), (390, 1416)], [(390, 1346), (393, 1352), (400, 1354)], [(412, 1346), (408, 1352), (402, 1354)]], 2.2, 2.2); k.klaar(g, uit, N, .55)
    g.vlak((418.6, 1381, 438.6, 1394.6), uit+4, 12); g.vlak((414, 1395, 439.6, 1414), uit+4, 12); g.vlak((410, 1414.6, 446, 1421), uit+6, 14); kap_(g, 420, 437, 1382, 't3+1.4 r5+.4 k4-1.6', uit+4, 12)


def vrouw_r(g, uit):
    # De zittende vrouw rechts: een passer in de hand, een mantel over de knie en een schild achter haar.
    B = lambda *q: Polygon(vloei([*q, q[0]], 4)).buffer(0); k = Klei((664, 1314, 782, 1434), .65); k.bol(764, 1405, 13, 15, 5, 20, 0, .3).bol(764, 1405, 9.6, 11.6, 6.4, 20, 0, .3)
    k.vorm(B((697, 1341), (688, 1346), (686, 1356), (692, 1366), (690, 1378), (706, 1384), (720, 1378), (720, 1364), (724, 1352), (718, 1343), (708, 1340)), 14, 11).streng([(706, 1348), (705, 1338)], 9, 13)
    k.vorm(B((690, 1376), (691, 1392), (694, 1406), (700, 1418), (716, 1419), (724, 1412), (732, 1418), (737, 1427), (746, 1420), (756, 1414), (768, 1412), (758, 1394), (746, 1380), (734, 1373), (718, 1374)), 14, 12); k.streng(vloei([(702, 1382), (718, 1388), (730, 1390)], 4), 17, 17, 0, 13).streng(vloei([(730, 1390), (730, 1406), (735, 1420)], 4), 13, 18, 0, 8).streng(vloei([(700, 1384), (702, 1396), (706, 1412)], 4), 15, 17, 0, 9)
    k.streng(vloei([(735, 1418), (737, 1423), (737, 1428)], 3), 6, 12, 0, 3.4).streng(vloei([(705, 1410), (709, 1416), (714, 1420)], 3), 6.4, 13, 0, 3.6); k.bult(698, 1360, 6, 6, 3).bult(712, 1360, 6, 6, 3).groef([(691, 1366), (704, 1369), (718, 1366)], 1.8, 1.6)
    k.streng(vloei([(691, 1347), (684, 1360), (679, 1374)], 4), 10, 12, 0, 7).streng(vloei([(679, 1374), (676, 1384), (679, 1391)], 4), 6.6, 11, 0, 4.4).streng([(677, 1384), (684, 1417)], 3, 14, 0, 2.4)
    k.streng(vloei([(719, 1346), (729, 1356), (735, 1368)], 4), 10.6, 13, 0, 7.6).streng(vloei([(735, 1370), (727, 1374), (717, 1372)], 4), 7, 15, 0, 4.4)
    hoofd_(k, 704.6, 1330.6, 7, 9, 21, -.2, 0, [(1, -.1, .36), (1.1, .3, .34), (1.5, -.1, .34), (.8, -.7, .4), (-.9, -.5, .34)]); k.streng(vloei([(697, 1326), (701, 1321), (709, 1321), (716, 1326)], 5), 5, 21, 0, 5)
    plooien(k, [[(722, 1346), (730, 1356), (734, 1370)], [(736, 1376), (746, 1388), (754, 1404)], [(738, 1382), (742, 1398), (744, 1414)], [(700, 1386), (697, 1398), (700, 1412)], [(712, 1392), (708, 1402), (710, 1414)], [(722, 1396), (720, 1406), (724, 1412)], [(692, 1380), (704, 1384), (720, 1380)], [(690, 1348), (694, 1354), (702, 1355)], [(716, 1346), (712, 1353), (704, 1355)]], 2.2, 2.2); k.klaar(g, uit, N, .55)
    g.vlak((665, 1392, 694, 1396), uit+6, 14); g.vlak((667.4, 1396, 692, 1414), uit+4, 12); g.vlak((665, 1414, 696, 1421), uit+6, 14)


def fig_15(g):
    # 15: groot klokhuis met vier atlanten, een segmentvormig fronton met een stadskroon en twee zittende vrouwen op het voetstuk.
    c = 552; K = Polygon([(c-91, 1255), *cirkelboog(*segment(c-91, c+91, 1254, 1200)[:3], 151, 29, stap=3), (c+91, 1255)]); g.vlak(K.intersection(box(c-91, 1190, c+91, 1256)).buffer(0), 0, 14)
    f = segment(c-91, c+91, 1254, 1200); bg = lambda d: [(x, y) for x, y in cirkelboog(f[0], f[1], f[2]-d, 90+f[3]+1, 90-f[3]-1, stap=3)]; g.lijst(cirkelboog(f[0], f[1], f[2], 90+f[3], 90-f[3], stap=3), 'r1.2+1 k2+1.6 r1+1 r1.4+.6', 4, 3, N, 18)
    for d, t in ((8, 'r1.4+1.6 r1.4-1'), (16, 'r1.2+1.2 r1.2-.8')): a = [p for p in bg(d) if p[1] < 1254 and abs(p[0]-c) > (22 if d == 8 else 50)]; [g.lijst(w, t, 0, 0) for w in ([p for p in a if p[0] < c], [p for p in a if p[0] > c])]
    kap_(g, c-107, c+107, 1269, 'r1+1 r1.4-.4 r1.6+2.4 k3+3 r5+3 r1.6+1 r3.4+2 r2+1.6 r2+1.4', 2, 16); g.vlak((c-107, 1268, c+107, 1286), 2, 16); kap_(g, c-107, c+107, 1280, 'r1+.6 r2+1 r1.4+.6', 2, 16); kap_(g, c-107, c+107, 1287, 'r1.4+.8', 2, 16)
    # Schild met ovaal, stadskroon, bloemen en de twee naakten.
    S15 = Polygon(vloei([(c-13, 1204), (c-16, 1212), (c-11, 1218), (c-17, 1228), (c-18, 1240), (c-14, 1252), (c-7, 1262), (c, 1265), (c+7, 1262), (c+14, 1252), (c+18, 1240), (c+17, 1228), (c+11, 1218), (c+16, 1212), (c+13, 1204), (c-13, 1204)], 5)).buffer(0); g.vlak(S15, 8, 10); rand_(g, S15.simplify(.08), 'r1.2+1.4 r1-.8', 8); o = Polygon(ellips_(c-.4, 1237, 11, 15, 32)).buffer(0); rand_(g, o, 'r1.4+2 r1.2-1.4', 8, 0); g.vlak(o, 9, 0); [krul(g, c+s*10.6, 1219, 4, s, 90, 1.4, .3, [(c+s*14, 1208)], 9) for s in (-1, 1)]
    g.vlak((c-17, 1194.6, c+17, 1203.4), 4, 13); kap_(g, c-17, c+17, 1204.4, 'r1.6+1', 4, 13)
    for a in (-13, 0, 13): w = 4.8; g.vlak((c+a-w, 1191.6, c+a+w, 1203), 6.4, 14); g.vlak((c+a-w-1, 1190.4, c+a+w+1, 1194), 7.4, 15); [g.vlak((c+a+e-1.3, 1188, c+a+e+1.3, 1191), 7.4, 15) for e in (-4.4, 0, 4.4)]; g.vlak((c+a-1, 1197, c+a+1, 1203), 6.8, 0, ZWART)
    masker_(g, c, 1211, 10, 9, .3, vrouw=0); g.samen(lambda: [bloemblad(g, c+a, 1254+abs(a)*.3, 8, 3.4, 180, 2, 9, .4) for a in (-5, 0, 5)])
    for s in (-1, 1): X = lambda x, s=s: c-s*(x-c) if s > 0 else x; liggende(g, X, 3); bloem(g, c+s*50.6, 1219, 6.4, 7, 2); g.samen(lambda s=s: [bloemblad(g, c+s*(56+3*i), 1220+4*i, 9, 5, s*(60+14*i)*1, 2, .6, .5) for i in range(4)]); g.samen(lambda s=s: [bloemblad(g, c+s*(45-3*i), 1216-1.6*i, 8, 4, -s*(70-4*i), 2, .6, .5) for i in range(4)]); [steel(g, vloei([(c+s*(52+5*i), 1228+4*i), (c+s*(57+4*i), 1240), (c+s*(54+5*i), 1253)], 4), 1.5, 1.1, 0, 1.2) for i in range(3)]
    # De pijnappels op de hoeken.
    for s in (-1, 1):
        x = c+s*99.4; g.vlak((x-10, 1236.6, x+10, 1248), 4, 16); g.vlak((x-8.4, 1229, x+8.4, 1237), 2.4, 14); kap_(g, x-8.4, x+8.4, 1230, 'r1.6+1 r1.4-1.4', 2.4, 14); naaldje(g, x, -6, [(7, 1227), (4.6, 1223), (3.4, 1219.6), (4.4, 1219), (4.4, 1216.6), (3, 1215.6), (4, 1213), (6.4, 1211.6), (6.4, 1210), (4.6, 1208), (2.4, 1205.6), (0, 1204.4)]); g.samen(lambda x=x: [bloemblad(g, x+4.6*math.sin(math.radians(a)), 1214, 6, 3, a*.4, 1.2, -6+4*math.cos(math.radians(a)), .4) for a in (-60, -20, 20, 60)])
    # Het middendeel: penanten achter de atlanten, de klok in haar kader en guirlandes.
    g.vlak((c-107, 1286, c+107, 1410), -4, 10); [g.vlak((c+s*72-19, 1286, c+s*72+19, 1409), 0, 1) for s in (-1, 1)]; [g.vlak((min(c+s*52, c+s*91), 1402, max(c+s*52, c+s*91), 1404.4), 1.6, 0) for s in (-1, 1)]
    for s in (-1, 1): atlant(g, c+s*72.6, 2, 1 if s < 0 else -1); zij_atlant(g, c+s*103, -9, 1 if s < 0 else -1)
    k15 = Polygon([(c-50, 1288), (c-40, 1288), (c-40, 1291), (c+40, 1291), (c+40, 1288), (c+50, 1288), (c+50, 1374), (c+51, 1374), (c+51, 1396), (c-51, 1396), (c-51, 1374), (c-50, 1374)]); g.vlak(k15, 1, 1); rand_(g, k15, 'r1.4+1.6 r1.6-.8 r1.2+.8', 1); q = box(c-39, 1302, c+39, 1380); g.vlak(q, 2, 0); rand_(g, q, 'r1.6+1.6 r1.2-.8', 2); [nop(g, c+s*44.6, 1297, 2.4, 1, N) for s in (-1, 1)]
    kring(g, c, 1341, 33.6, 'k3+2.6 r1-.6 r1.4+.6', 2); g.samen(lambda: [bloemblad(g, c+31.4*math.sin(math.radians(a)), 1341-31.4*math.cos(math.radians(a)), 6.4, 3, a+100, 1.4, 3.6, .3) for a in range(0, 360, 10)]); klok_(g, c, 1341, 27.6, 4, (90, .5), (180, .76), .36, N, WIT, ZWART); kring(g, c, 1341, 9.6, 'r1+1', 4, STAAL)
    for s in (-1, 1): [rand_(g, Polygon([(c+s*36, 1341+t*36), (c+s*36, 1341+t*21), (c+s*21, 1341+t*36)]), 'r1+1.2 r1-.7', 2) or bloemblad(g, c+s*34, 1341+t*34, 11, 4.4, -s*45 if t > 0 else -s*135, 1.6, 2, .5) for t in (-1, 1)]; hoekblad(g, c+s*43, 1341, 5, 3); krul(g, c+s*42.6, 1390, 4, s, 90, 1.4, .3, [(c+s*46, 1378)], 3); slinger(g, c+s*41, 1390, c+s*9, 1390, 8, 8, 2); g.vlak((min(c+s*12, c+s*38), 1384, max(c+s*12, c+s*38), 1386), 2.6, 0)
    leeuwenkop(g, c, 1293, .4, 4, 0, .5); kop(g, c, 1394, 12, 4, 'blad'); g.samen(lambda: [bloemblad(g, c, 1391, l, 5, a, 2, 4, .4) for l, a in ((13, -40), (13, 40), (15, -18), (15, 18), (15, 0))])
    # Het voetstuk met panelen, ringen en palmetten.
    n_ = len(g.b.d)
    g.vlak((c-102, 1409, c+102, 1421.6), 5, 16); kap_(g, c-102, c+102, 1414.4, 'r1.6+1 r1.4-.4 r2+1', 5, 16); g.vlak((315, 1421, 791, 1453), 4, 26); kap_(g, 315, 791, 1430, 'r1.4+1 r1.4+1 r2.4+1.4 r3.6-1', 4, 26, links=0, rechts=0)
    for x0, x1, m_ in ((346, 457.6, 401), (503.6, 600.4, c), (650.6, 760.6, 705.4)):
        for s in (-1, 1): v = box(*sorted((m_+s*3, x0 if s < 0 else x1))[:1], 1432.6, sorted((m_+s*3, x0 if s < 0 else x1))[1], 1450).difference(Point(m_, 1441).buffer(11.6, quad_segs=10)); rand_(g, v.simplify(.02), 'r1+1.4 r1-.8', 4)
        kring(g, m_, 1441, 7, 'r1.6+1.6 r1-.8', 4)
    for x in (c-72.4, c+75.4): g.vlak((x-20, 1430, x+20, 1453), 6, 1); [g.vlak((x+s*11-1, 1430.6, x+s*11+1, 1446), 7, 0) for s in (-1, 1)]; waaierblad(g, x, 1447, 14.6, 9, 6, 0, 2.6); [krul(g, x+s*9.4, 1449.4, 3.4, s, 270, 1.4, .3, uit=6.6) for s in (-1, 1)]; g.vlak((x-17.6, 1452, x+17.6, 1458), 8, 1); g.vlak([*vloei([(x-15, 1457), (x-17, 1462), (x-26, 1467)], 4), *vloei([(x+26, 1467), (x+17, 1462), (x+15, 1457)], 4)], 7, 1); g.vlak((x-27, 1466.4, x+27, 1482), 9.4, 1)
    for y0, y1, u in ((1452.4, 1455, 5), (1455, 1459.6, 6), (1459.6, 1466.4, 3.6), (1466.4, 1470, 6), (1470, 1473.6, 7.4), (1473.6, 1481, 6), (1481, 1489, 9)): g.vlak((315, y0, 791, y1), u, 26)
    [voeglijn(g, (x, 1474), (x, 1480.6), 6.1, .5) for x in (380, 640, 720)]; [voeglijn(g, (x, 1421.6), (x, 1425.6), 4.1, .5) for x in (348, 455, 466, 603, 614, 641, 651, 760)]
    d_ = g.b.d[n_:]; del g.b.d[n_:]; g.b.d.append({'g': d_, 'm': [1, 0, 0, 0, 0, 1.8, 0, 2, 0, 0, 1, 0]})      # lijsten en panelen van het voetstuk met meer diepte
    vrouw_l(g, -4); vrouw_r(g, -4)


# ---- Figuur 16 ----
@_diep(1.8)
def fig_16(g):
    # 16: het klokhuis met de gekroonde N: gegroefde pilasters, een nis met een wapen en lage vleugels met hermen.
    c = 916; g.vlak((c-40, 1262, c+40, 1364), 0, 14); segmentgevel(g, c, 46.6, 1258.6, 1236, 3, 14, 'r1+1 k1.6+1.6 r1+1 r1.4+.8'); g.samen(lambda: [bloemblad(g, c+s*(20+4.4*i), 1258, 9-1.4*i, 4, s*(4+14*i), 1.6, .4, .5) for s in (-1, 1) for i in range(4)])
    kap_(g, c-41, c+41, 1277, 'r1.4+1 r1.6-.4 r1+.8 k2.4+2.4 r3+1 r1+1.4 k2+2 r3+2 r1.4+1.4 r2.6+1', 0, 14); g.tanden(c-44, c+44, 1268, 1271, 30, 4.6, 1.6); g.vlak((c-42, 1276.6, c+42, 1288.6), 1.6, 14); kap_(g, c-42, c+42, 1278.6, 'r1.4+1', 1.6, 1); kap_(g, c-42, c+42, 1288.6, 'r1+.6 r1.4-.6', 1.6, 14); [bol(g, c-41+2.93*i, 1285.6, .9, .9, hoog=1, uit=1.8) for i in range(29)]
    waaierblad(g, c, 1284, 7, 5, 1.6); [krul(g, c+s*(9+10*i), 1281.6, 3.2, s*(-1)**i, 270 if i % 2 == 0 else 90, 1.4, .3, uit=1.6) or bloemblad(g, c+s*(14+10*i), 1284, 6, 3, s*20, 1.4, 1.6, .5) for s in (-1, 1) for i in range(3)]
    # Schild met de N en de kroon.
    sch = Polygon(vloei([(c-14, 1233), (c-9, 1237), (c-13, 1246), (c-17, 1249), (c-11, 1254), (c-7, 1262), (c-4, 1266), (c+4, 1266), (c+7, 1262), (c+11, 1254), (c+17, 1249), (c+13, 1246), (c+9, 1237), (c+14, 1233), (c+15, 1240), (c+16, 1244), (c+18, 1250), (c+12, 1258), (c+8, 1268), (c-8, 1268), (c-12, 1258), (c-18, 1250), (c-16, 1244), (c-15, 1240), (c-14, 1233)], 3)).buffer(0); sch = unary_union([sch, box(c-12, 1234, c+12, 1262)]); g.vlak(sch, 6, 16); [krul(g, c+s*12.6, 1235, 3.4, s, 270, 1.4, .3, uit=6) or krul(g, c+s*13.6, 1249, 3, -s, 90, 1.3, .3, uit=6) for s in (-1, 1)]; q = Polygon([(c-7, 1241), (c+7, 1241), (c+7, 1253), *vloei([(c+7, 1253), (c+4, 1256), (c, 1257.4), (c-4, 1256), (c-7, 1253)], 4)]).buffer(0); g.vlak(q, 7.6, 0); rand_(g, q.simplify(.04), 'r1+1.2', 7.6); schrift(g, 'N', c-4, c+4, 1253.4, 9, 7.6, 1, ZWART)
    kroon_(g, c, 1233, 9.4, 21.6, 4)
    # Pilasters en het kader met de klok.
    for s in (-1, 1): x = c+s*31; g.vlak((x-7, 1288, x+7, 1340), 2, 1); g.pijpen((x-6.6, 1289.4, x+6.6, 1338), 5, 4, 2, .14); g.vlak((min(c+s*38.6, c+s*40), 1288, max(c+s*38.6, c+s*40), 1340), 1, 0)
    F = box(c-24, 1289, c+24, 1339); g.vlak(F, 0, 1); rand_(g, F, 'r1.4+1.8 r1-1', 0); kring(g, c, 1314, 21.6, 'r1.4+2 k2-1 r1-.6', 1); g.vlak(Point(c, 1314).buffer(21.8, quad_segs=14), 1, 0, ZWART); klok_(g, c, 1314, 14.6, 2.4, (0, .5), (150, .8), .6, N, ZWART, WIT); [rand_(g, Polygon([(c+s*22, 1314+t*23), (c+s*22, 1314+t*12.6), (c+s*11.6, 1314+t*23)]), 'r1+1 r1-.6', .4) for s in (-1, 1) for t in (-1, 1)]
    kap_(g, c-40, c+40, 1346.4, 'k3+1.4 r3+.8', 0, 14); g.vlak([(c-40.6, 1345.6), (c+40.6, 1345.6), (c+45, 1353), (c-45, 1353)], 1.4, 14); kap_(g, c-42.6, c+42.6, 1360.6, 'r1.6+1 r1.6+1 r2+1 r2.6+1', 1, 14); [voeglijn(g, (c+a, y0), (c+a, y1), 1.5, .5) for a, y0, y1 in ((-24, 1346.6, 1350), (24, 1346.6, 1350))]
    # De boognis met het gekroonde wapen.
    nis = poort(c-20.4, c+20.4, 1440, 1391, 1370.6); g.vlak((c-41.6, 1360, c+41.6, 1440), 0, 14, N, [nis]); g.vlak(nis.buffer(.3), -5, 11); g.lijst([(c-20.6, 1402), *cirkelboog(c, 1391, 20.6, 180, 0, stap=6), (c+20.6, 1402)], 'r1.2+1 r1-.6 k2.4+1.6 r1+1', 0, 0); g.samen(lambda: [bol(g, c+23*math.cos(math.radians(a)), 1391-23*math.sin(math.radians(a)), .9, .9, hoog=1, uit=1.2) for a in range(6, 180, 8)]); g.consool(c-3, c+3, 1360, 1373, 6, 3, 0)
    [rand_(g, Polygon([(c+s*36.6, 1364), (c+s*36.6, 1386), *[(c+s*29.4*math.cos(math.radians(a)), 1391-29.4*math.sin(math.radians(a))) for a in range(12, 67, 6)]]).buffer(0).simplify(.05), 'r1+1.2 r1-.7', 0) or bloemblad(g, c+s*34.6, 1367, 15, 6, s*-118 if s > 0 else 118, 1.8, .2, .5) or krul(g, c+s*32.6, 1378, 3.4, -s, 90, 1.4, .3, uit=.2) for s in (-1, 1)]; [g.vlak((min(c+s*37.4, c+s*39), 1363, max(c+s*37.4, c+s*39), 1392), 1, 0) for s in (-1, 1)]
    w = Polygon(vloei([(c-13, 1394), (c, 1392.6), (c+13, 1394), (c+12.4, 1402), (c+12, 1416), (c+8, 1427), (c, 1431), (c-8, 1427), (c-12, 1416), (c-12.4, 1402), (c-13, 1394)], 5)).buffer(0); g.vlak(w, 2, 8); rand_(g, w.simplify(.06), 'r1.4+1.4 r1-1', 2); g.vlak((c-12.4, 1399, c+12.4, 1400.4), 3, 0); kroon_(g, c, 1392, 12, 17, 0)
    g.samen(lambda: [vleugel(g, c+s*2, 1412, 9, 8, s, 2.4, 24, rijen=2) for s in (-1, 1)]); bol(g, c, 1413, 3, 6, hoog=3.4, uit=2.4); profielkop(g, c, 1404.6, 4.4, -1, 3, 0); g.samen(lambda: [bloemblad(g, c, 1417, 8, 3, 180+a, 1.4, 2.4, .4) for a in (-30, 0, 30)])
    for s in (-1, 1): g.samen(lambda s=s: [bloemblad(g, c+s*(13+3.6*math.sin(i*.52)), 1428-5*i, 12, 6, s*(22-6*i), 2, 1.4+.2*i, .5) for i in range(7)]); steel(g, vloei([(c+s*4, 1436), (c+s*14, 1430), (c+s*19, 1416), (c+s*18, 1400), (c+s*16, 1388)], 5), 1, .5, 2.4, 1.2); steel(g, vloei([(c+s*17, 1424), (c+s*12, 1432), (c+s*4, 1435), (c, 1432)], 4), 1.8, 1.6, 2, 1.3); krul(g, c+s*7, 1445, 3.6, s, 90, 1.4, .3, [(c+s*8, 1436)], 5)
    g.vlak([(c-7, 1433), (c+7, 1433), (c+4, 1443), (c+6, 1448), (c+2, 1449), (c+4.6, 1457), (c-4.6, 1457), (c-2, 1449), (c-6, 1448), (c-4, 1443)], 5, 6); bol(g, c, 1432.6, 2.8, 2.6, hoog=2.6, uit=5)
    # De voluten naast de nis en de palmetten op de vleugels.
    for s in (-1, 1):
        X = lambda a, s=s: c+s*a; v = Polygon([(X(41), 1360), (X(47), 1361), *vloei([(X(47.6), 1366), (X(47), 1373), (X(54), 1379), (X(62), 1380), (X(66), 1385), (X(62), 1390)], 4), (X(41), 1390)]).buffer(0); g.vlak(v, -2, 11); krul(g, X(60), 1384.4, 5, s, 270, 1.6, .28, vloei([(X(46), 1370), (X(50), 1376), (X(55), 1379)], 4), -1); krul(g, X(45.6), 1364, 2.8, s, 180 if s > 0 else 0, 1.3, .32, uit=-1); krul(g, X(46), 1381, 3, -s, 270, 1.3, .3, uit=-1)
        waaierblad(g, X(76.4), 1388, 12.6, 7, -4, 0, 2.6); g.vlak((min(X(69), X(84)), 1388.4, max(X(69), X(84)), 1393), 0, 13)
        # Vleugel: kroonlijst, twee panelen, een herme en het onderste paneel.
        a, e = sorted((X(20.8), X(86.4))); kap_(g, a, e, 1401, 'r1+1 k2+2 r1.4+1 r2+1.4 r1.6+1', 1, 14, links=0 if s > 0 else 2, rechts=2 if s > 0 else 0); g.vlak((a, 1400, e, 1440), 0, 14); g.vlak((a, 1401.4, e, 1403.4), 1.6, 0)
        q = (*sorted((X(69.6), X(82.6)))[:1], 1404.6, sorted((X(69.6), X(82.6)))[1], 1437.4); g.vlak(q, .6, 0); rand_(g, q, 'r1.4+1.4 r2-.8 r1+.8', .6); m_ = X(76.1); g.vlak((m_-2.4, 1410, m_+2.4, 1432), 2, 0); rand_(g, (m_-2.4, 1410, m_+2.4, 1432), 'r.8+.8', 2)
        q = (*sorted((X(43.4), X(66)))[:1], 1404.6, sorted((X(43.4), X(66)))[1], 1437.4); g.vlak(q, .6, 0); rand_(g, q, 'r1.4+1.4 r2-.8 r1+.8', .6); m_ = X(54.7); q = (m_-6, 1410, m_+6, 1432); g.vlak(q, 2, 0); rand_(g, q, 'r1.4+1.2 r1.2-.8', 2); [bol(g, m_+i*5, y, 1.3, 1.3, hoog=1.2, uit=2.8) for i in (-1, 1) for y in (1411.4, 1430.6)]
        # De kleine herme.
        x = X(32); g.vlak((x-8, 1400, x+8, 1457), 1, 14); g.vlak((x-6, 1400, x+6, 1404), 4, 1); bustebeeld(g, x, 1402.6, 32, 1, s, 0); wigsteen(g, (x-4, x+4), (x-2, x+2), [(5, 1434), (5, 1455)], 1)
        # Het rolwerk op het lagere voetstuk opzij.
        krul(g, X(96), 1429.6, 4.6, s, 180 if s > 0 else 0, 1.5, .28, None, -3); g.vlak(Polygon([(X(86), 1401), (X(89), 1404), (X(88), 1420), *vloei([(X(88), 1422), (X(94), 1424), (X(100), 1427), (X(101.6), 1432)], 4), (X(102), 1438), (X(86), 1438)]).buffer(0), -4, 11); [bloemblad(g, X(87.6), 1405+5*i, 6, 3.4, s*150, 1.4, -3.6, .4) for i in range(4)]
    # Het doorlopende voetstuk.
    g.vlak((798.6, 1438, 1039, 1458), 1, 14); kap_(g, 798.6, 1039, 1444, 'r1.4+.8 r1.4+.6 r2.6+1.4', 1, 14, links=0, rechts=0)
    for x0, x1 in ((800, 812), (833.4, 846.4), (851, 873.6), (958.6, 981), (985.6, 998.6), (1023, 1038)): q = (x0, 1446, x1, 1454.6); rand_(g, q, 'r1.6+1.4 r1-.6', 1); g.vlak((x0+2.6, 1448.6, x1-2.6, 1452), 2, 0)
    for y0, y1, u in ((1457, 1461, 3), (1461, 1469, 2), (1469, 1472, 3.4), (1472, 1476.4, 5), (1476.4, 1481, 6.4), (1481, 1484, 5.6), (1484, 1489, 8)): g.vlak((798.6, y0, 1039, y1), u, 14)
    [voeglijn(g, (x, 1461.6), (x, 1468.6), 2.1, .5) for x in (810.6, 826.4, 852, 875, 893, 936.6, 954.6, 983.6, 1007, 1026)]


def kroon_(g, x, y, r, h, uit):
    """Een beugelkroon van voren: een band met parels, vijf bladen en beugels naar een bol; y is de onderkant."""
    g.draai(x, y, 0, [(0, r*.86), (h*.1, r*.9), (h*.1, r), (h*.2, r), (h*.2, r*.92), (h*.3, r*.96)], uit-r*.4); [bol(g, x+r*math.sin(math.radians(a)), y-h*.15, 1, 1, hoog=1, uit=uit-r*.4+r*math.cos(math.radians(a))) for a in range(-75, 76, 25)]
    for a in (-72, -36, 0, 36, 72): X, U = x+r*1.02*math.sin(math.radians(a)), uit-r*.4+r*.9*math.cos(math.radians(a)); bloemblad(g, X, y-h*.26, h*.42, r*.44, a*.3, 1.6, U, .4); bol(g, X*1.0+a*.012, y-h*.68, .9, .9, hoog=1, uit=U)
    [steel(g, vloei([(x+s*r*.95, y-h*.5), (x+s*r*1.02, y-h*.66), (x+s*r*.6, y-h*.78), (x, y-h*.74)], 4), .9, .8, uit+u, 1.2) for s in (-1, 1) for u in (0,)]; steel(g, vloei([(x, y-h*.6), (x, y-h*.8)], 3), .9, .8, uit+r*.3, 1.2); bol(g, x, y-h*.86, h*.07, h*.07, hoog=h*.07, uit=uit); g.vlak([(x-.6, y-h), (x+.6, y-h), (x+.6, y-h*.9), (x-.6, y-h*.9)], uit+.6, .6-uit); g.vlak((x-1.6, y-h*.98, x+1.6, y-h*.94), uit+.6, .6-uit)


@blad('059L', 'Topgevels: trapgevels, tuitgevels en klokbekroningen in baksteen en bergsteen', (18, 5), 1543)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, details): f(g)
