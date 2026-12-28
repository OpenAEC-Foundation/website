"""Deel I, plaat 50: deuren en poortdeuren uit de romantische school, met de profielen van de dagkanten."""
from i_20_poorten import *


# ---- Hulpen ----
def staand(g, p, y0, y1, mat=N):
    """Een staand stuk met een plattegrond: `p` = [(x, uit), ...], van hoogte y0 tot y1."""
    for d in delen(Polygon([(x, -u) for x, u in p]).buffer(0)): g.zet(mat, 2, round(g.H-y1, 1), round(g.H-y0, 1), rond(d))


def schuin(g, p, a, e, diep=30, mat=N):
    """Een vlak dat naar achteren helt: op hoogte a[0] staat het a[1] voor de muur, op hoogte e[0] e[1]."""
    k = (a[1]-e[1])/(e[0]-a[0])*-1; za = g.H-a[0]; q = g.vorm(p)
    for d in delen(q): g.zet(mat, 0, round(-a[1]-k*za, 3), round(diep, 1), rond(Polygon([(x, g.H-y) for x, y in d.exterior.coords])), round(k, 5), 0, 1)


def rib(g, x, y0, y1, b, uit, hoog, punt=None, mat=HOUT):
    """Een driekante deklat met schuin toelopende einden."""
    t = b if punt is None else punt; staand(g, [(x-b/2, uit-.4), (x+b/2, uit-.4), (x+b/2, uit), (x, uit+hoog), (x-b/2, uit)], y0+t, y1-t, mat)
    for y, k in ((y0, 1), (y1, -1)): piramide(g, [(x, y), (x+b/2, y+k*t), (x, y+2*k*t), (x-b/2, y+k*t)], uit, hoog, mat)


def deklat(g, x, y0, y1, r0, r1, b, uit, hoog=2.6):
    """Een platte lat over de naad met een driekante rug tussen r0 en r1."""
    g.vlak((x-b/2, y0, x+b/2, y1), uit+.9, -uit+1, HOUT); rib(g, x, r0, r1, b-.8, uit+.9, hoog, b*.8)


def planken(g, xs, y0, y1, uit, afs=1.1, mat=HOUT, diep=5):
    """Losse planken met afgeschuinde kanten."""
    for a, e in xs: staand(g, [(a, uit-afs), (a+afs, uit), (e-afs, uit), (e, uit-afs), (e, uit-diep), (a, uit-diep)], y0, y1, mat)


def sleutelplaat(g, x, y, r, uit, punten=5, langer=1.5):
    p = [(x+(r*(langer if i == 0 else 1) if i % 2 == 0 else r*.52)*math.sin(math.pi*i/punten), y+(r*(langer if i == 0 else 1) if i % 2 == 0 else r*.52)*math.cos(math.pi*i/punten)) for i in range(2*punten)]
    g.vlak(Polygon(p), uit+.9, 1-uit, STAAL, [Point(x, y-r*.1).buffer(r*.2, quad_segs=3).union(box(x-r*.1, y, x+r*.1, y+r*.45))], klein=1)


def kruk(g, x, y, x1, y1, r, uit):
    """Een kruk met een rozet: van (x, y) naar het eind op (x1, y1)."""
    bloem(g, x, y, r, 8, uit, STAAL, 1); steel(g, vloei([(x, y), ((x*2+x1)/3, (y*2+y1)/3+r*.12), (x1, y1)], 4), r*.3, r*.24, uit+r*.62, 1.1, STAAL); bol(g, x1, y1, r*.42, r*.36, hoog=r*.7, uit=uit+r*.4, mat=STAAL)


def lager(l, d): return [(w, u-d) for w, u in l]


def maal(l, w, u): return [(round(a*w, 2), round(b*u, 2)) for a, b in l]


def boogstuk(g, cx, cy, r, l, a, e, voeg=.8, mat=BAK, voor=(), na=()):
    """Een boogsteen; `voor` en `na` zijn punten van een recht stuk dat eraan vastzit."""
    d = math.degrees(voeg/2/r); g.lijst([*voor, *cirkelboog(cx, cy, r, a-(0 if voor else d), e+(0 if na else d), stap=max(2.2, abs(a-e)/2+.01)), *na], l, 0, 0, mat)


def profielboog(g, cx, cy, r, l, n, a0, a1, voeg=.8, mat=BAK):
    """Een gemetselde boog waarvan elke steen het hele profiel `l` = [(breedte, voorvlak), ...] heeft."""
    [boogstuk(g, cx, cy, r, l, a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n, voeg, mat) for i in range(n)]; g.lijst(cirkelboog(cx, cy, r+.4, a0+.7*(1 if a0 > a1 else -1), a1-.7*(1 if a0 > a1 else -1), stap=5), lager(l, .8), 0, 0, MORTEL)


def profielstijl(g, x, k, y0, y1, n, l, voeg=.8, mat=BAK):
    """Een dagkant in lagen steen met het profiel `l`; k = -1 links en 1 rechts van de opening."""
    h = (y1-y0)/n; w = lambda a, e, d=0: [(x+k*d, e), (x+k*d, a)] if k < 0 else [(x+k*d, a), (x+k*d, e)]
    [g.lijst(w(y0+i*h+voeg/2, y0+(i+1)*h-voeg/2), l, 0, 0, mat) for i in range(n)]; g.lijst(w(y0+.3, y1-.3, .4), lager(l, .8), 0, 0, MORTEL)


def baksteen_(g, vak, x, laag, strek, gaten, uit=0, voeg=.9, diep=30):
    """Halfsteensverband met een stootvoeg op x in de eerste laag."""
    x0, y0, x1, y1 = vak; a = x-math.ceil((x-x0)/strek+1)*strek; n = round((y1-y0)/laag); g.baksteen((a, y0, x1, y1), n, strek, gaten, uit, voeg, BAK, diep, buiten=box(*vak), rest=.03)


def gehengsel(g, x0, x1, y, h, uit, nagels, bloei=1):
    """Een gehengsel van x0 naar de punt x1, met een lelie (bloei=1) of een ruit als einde."""
    k = 1 if x1 > x0 else -1; L = abs(x1-x0)
    if bloei:
        g.vlak(Polygon([(x0+k*a, y+b*h/2) for a, b in ((0, -1), (L-12, -1), (L-9, -.5), (L-9, .5), (L-12, 1), (0, 1))]), uit+1, 1-uit, STAAL)
        for t in (1, -1): loofblad(g, vloei([(x0+k*(L-10), y+t*h*.1), (x0+k*(L-5), y+t*h*.3), (x0+k*(L-1), y+t*h*1.1)], 4), 4, h*.42, uit+.6, 0, STAAL, 1.4)
        bol(g, x0+k*(L-7), y, 3.4, h*.2, hoog=1.6, uit=uit+.6, mat=STAAL)
    else:
        p = [(0, 1)]; [p.extend([(abs(q-x0)-3.6, .55), (abs(q-x0)-1.8, 1), (abs(q-x0)+1.8, 1), (abs(q-x0)+3.6, .55)]) for q in nagels]; p = sorted(set(p)); p = [q for q in p if 0 <= q[0] < L-4]+[(L-3.4, .4), (L-2.4, .85)]; p = [(x0+k*a, y-b*h/2) for a, b in p]+[(x1, y)]+[(x0+k*a, y+b*h/2) for a, b in p[::-1]]; g.vlak(Polygon(p).buffer(0), uit+1, 1-uit, STAAL)
    [g.knop(q, y, h*.24, f'k{h*.24:.2f}+{h*.2:.2f}', uit+1, ZWART) for q in nagels]


# ---- 1: deur in een natuurstenen kozijn, links en rechts met een ander profiel ----
I_ = [(0, -20.4), (3.2, -17.8), (4.8, -14.3), (1.6, -13.5), (0, -10), (.9, -5.8), (4.8, -3.6), (8, -5.6), (8, -8.3), (9.6, -10), (13.6, -8.7), (15.2, -5), (16, -2), (18.5, 0)]
K_ = [(0, -20.4), (0, -13), (.8, -9.8), (3.3, -8.4), (5.8, -9.8), (6.6, -13), (8, -13), (9.4, -7), (12, -2.8), (14.5, -1.6), (14.5, 0)]
NAGELS = ((231.6, 89, 122.6, 158, 170.6, 190), (249.4, 103.4, 138.6, 158, 170.6, 205.4), (266, 89.4, 123.4, 158.6, 190.4), (282.6, 104, 139, 170.6, 206), (299.8, 90, 123.8, 158.8, 190.6), (317, 104.4, 139.6, 171, 206.4), (334, 104.4, 124, 139.8, 159.4, 191.4), (354, 105.4, 140, 171.4, 206.8), (371, 91.4, 124.8, 160, 191.8, 207), (389, 105.4, 141, 172.2, 207.4), (405, 92, 125.6, 160.2, 192.2), (423, 105.8, 141.2, 172.4, 208), (442.4, 93, 125.6, 161, 193), (463.6, 106.8, 141.8, 173.4, 208), (473.6, 93.6, 126, 161, 193))


def fig_1(g):
    c = 149.5; U = -18
    for y0, y1, xs in ((143.6, 152, [93.5, 154.5, 169, 183, 212, 240.5]), (152, 160, [85, 103, 134, 197, 228, 244]), (160, 172, [75.5, 85.5, 121, 156, 183.6, 211.6, 243])): [g.vlak((p+.45, y0+.45, q-.45, y1-.45), 0, 14, BAK) for p, q in zip(xs, xs[1:])]; g.vlak((xs[0]+1, y0, xs[-1]-1, y1), -1, 13, MORTEL)
    g.samen(lambda: g.vlak((51.5, 172, 254.5, 224.1), 0, 22, N, [box(64.5, 204, c, 999), box(c-.1, 208, 230, 999)])); g.vlak((60.5, 224.8, 64.5, 437), 0, 22); g.vlak((230, 224.8, 248, 437), 0, 22)
    for a, b in ((51.5, 60.5), (248, 254.5)): baksteen_(g, (a, 225, b, 436), a+4, 10.55, 22, ())
    g.lijst([(83, 446), (83, 222.5), (c, 222.5)], I_, 0); g.lijst([(c, 222.5), (215.5, 222.5), (215.5, 404)], K_, 0)
    # de staven die elkaar in de hoek kruisen
    g.samen(lambda: (staand(g, [(230.4, -1), (230.4, .6), (232.6, 4), (237.8, 4), (240, .6), (240, -1)], 187, 412), wigsteen(g, (c, 249), (c, 249), [(.6, 193.8), (4, 196), (4, 201), (.6, 203.2)], 1), g.vlak((230.4, 193.8, 240, 203.2), 5, 0)))
    # rechts onder: het profiel loopt dood op een schuine kant
    F = lambda u, y0, y1, k, x1=248: staand(g, [(215.5+k, u), (x1, u), (x1, -22), (215.5, -22), (215.5, u-k)] if k else [(215.5, u), (x1, u), (x1, -22), (215.5, -22)], y0, y1)
    F(0, 410, 437, 7); schuin(g, [(216, 402), (230, 402), (230, 410.4), (222.5, 410.4), (216, 410.4)], (402, -8), (410.4, 0), 22); F(9, 444, 460, 7, 254.5); F(9, 466, 480, 0, 254.5); schuin(g, [(215.5, 459.8), (222.5, 459.8), (222.5, 466.2), (215.5, 466.2)], (459.8, 2), (466.2, 9), 22); g.vlak((222.4, 459.8, 254.5, 466.2), 9, 22)
    wigsteen(g, (222.5, 254.5), (222.5, 254.5), [(0, 436), (9, 443.8), (9, 444.2)], 22); g.vlak((215.5, 436.6, 222.6, 444.4), -4, 22)
    wigsteen(g, (51.5, 69.5), (51.5, 69.5), [(0, 436), (9, 443.8), (9, 444.2)], 22); staand(g, [(51.5, 9), (69.5, 9), (84, -6), (84, -22), (51.5, -22)], 444, 480)
    # de deur
    g.vlak((83, 222, 215.5, 480), U-3, 24, HOUT); planken(g, [(82.6, 113.4), (117.6, 148.2), (151, 180), (184, 216)], 222.6, 451, U); wigsteen(g, (83, 215.5), (83, 215.5), [(U, 450.6), (U+1.6, 455.4), (U+1.6, 480)], 22, HOUT)
    for y, *xs in NAGELS: [spijker(g, x, y, 3.5, U+(1.6 if y > 456 else 0)) for x in xs]
    kruk(g, 92.6, 337.6, 115, 340.4, 6.6, U); sleutelplaat(g, 93, 354, 6.4, U)


# ---- 2: plankendeur met een bovenlicht achter gaas; de plattegrond van de deur eronder ----
def fig_2(g):
    c = 446.6; U = -19; a, e = 361.5, 531.7; n_ = [(0, -23), (.6, -19), (2.6, -16), (5.7, -14.5), (10.4, -14.5), (10.4, -9.7), (20.4, 0)]
    # de waterlijst om het kozijn
    g.lijst([(343, 187), (343, 166), (552.4, 166), (552.4, 187)], [(0, 0), (0, 4), (1, 6), (3, 6), (4, 4.6), (5, 5), (7.4, 7.4), (9.4, 11.4), (11.6, 12), (24.6, 0)], 0)
    for s in (1, -1):
        X = lambda *v: sorted((c+s*v[0], c+s*v[1]))
        for y0, y1, w in ((165.6, 235.6, 114), (236.4, 262, 131), (262.8, 436.6, 114), (437.4, 520, 129)): p, q = X(105.4, w); g.vlak((p, y0, q, y1), 0, 24)
        for y0, y1 in ((236.3, 262.1), (262.7, 436.8), (437.2, 463.4)): x = c+s*85.1; g.lijst([(x, y0), (x, y1)] if s > 0 else [(x, y1), (x, y0)], n_, 0)
        p, q = X(85.1, 106); g.vlak((p, 187, q, 464), -23.4, 25); g.vlak((p, 463, q, 520), 0, 24); schuin(g, [(c+s*105.4, 463.2), (c+s*85.1, 463.2), (c+s*85.1, 437)], (437, -19), (463.2, 0), 24)
    g.lijst([(a, 235.7), (a, 186), (e, 186), (e, 235.7)], n_, 0)
    # gaas voor het bovenlicht
    g.vlak((a, 186, e, 238), -23.6, 25, GLAS); n = 64; [g.zet(STAAL, 0, 20.4, 21.2, [round(a+(e-a)*i/n-.45, 1), round(H_(g, 237), 1), round(a+(e-a)*i/n+.45, 1), round(H_(g, 186), 1)]) for i in range(1, n)]; [g.zet(STAAL, 0, 21.2, 22, [round(a, 1), round(H_(g, y)-.4, 1), round(e, 1), round(H_(g, y)+.4, 1)]) for y in [186+50.4*i/19 for i in range(1, 19)]]
    wigsteen(g, (a, e), (a, e), [(-12, 236.4), (-9.6, 238.4), (-9.6, 249.5), (-11, 250.8), (-17.4, 257), (-17.4, 260.4)], 24, HOUT); [schuin(g, [(x, 236), (x+k*8, 236), (x, 246)], (236, -9), (246, -9), 14, HOUT) for x, k in ((a, 1), (e, -1))]
    # de deur
    g.vlak((a, 259, e, 520), U-1, 25, HOUT); planken(g, [(a, 391.2), (391.2, 418), (418, 478.2), (478.2, 505), (505, e)], 260, 520, U, .6); [rib(g, x, 262, 518, 6.6, U, 3) for x in (391.2, 418, 478.2, 505)]
    m = 448; g.vlak((442.5, 260, 453.6, 520), U+2, 24, HOUT, [box(444.6, 270, 451.6, 288)]); inzet(g, box(444.6, 270, 451.6, 288), U+2, 'h1.4-1.6 r.3', U+.2, HOUT, 22); g.vlak((441.8, 260, 454.4, 265.4), U+3.6, 22, HOUT); rib(g, m, 291.6, 500, 10, U+2, 4, 7); g.vlak((441.8, 501, 454.4, 506.4), U+3.6, 22, HOUT)
    loofblad(g, vloei([(451, 384), (458, 379), (466, 377)], 4), 6, 8, U+2, 0, STAAL, 2); kring(g, 470, 390, 4.6, 'k.8+1 k.8-1', U+.6, STAAL); steel(g, vloei([(449, 380), (460, 380), (470, 385.4)], 4), 1.6, 1.2, U+3, 1, STAAL); sleutelplaat(g, 462.4, 406, 7, U)
    # de plattegrond: twee lagen planken met deklatten
    for p, q in ((358.4, 401.6), (401.6, 444), (444, 488.9)): g.vlak((p+.3, 526, q-.3, 532.4), 0, 30, HOUT)
    g.vlak([(489.2, 526), (529, 526), (531.6, 532.4), (489.2, 532.4)], 0, 30, HOUT)
    for p, q in ((358.4, 416.4), (416.4, 473)): g.vlak((p+.3, 532.9, q-.3, 543.6), 0, 30, HOUT)
    g.vlak([(473.3, 532.9), (532, 532.9), (535, 543.6), (473.3, 543.6)], 0, 30, HOUT); [g.vlak([(x-6, 544), (x-6, 546.4), (x-3, 547.6), (x, 551.6), (x+3, 547.6), (x+6, 546.4), (x+6, 544)], 0, 30, HOUT) for x in (416.8, 473.4)]
    g.vlak([(522, 544), (522, 549.6), (525.4, 551), (528, 555), (532, 558.6), (536, 555), (538.6, 551), (542, 549.6), (542, 544)], 0, 30, HOUT); g.vlak([(532.4, 526), (563, 526), (563, 543.6), (535.4, 543.6), (532.4, 533)], 0, 30, HOUT)


def H_(g, y): return g.H-y


# ---- 3: dubbele deur onder een segmentboog tussen bundels van staande profielen ----
def fig_3(g):
    c = 803; U = -25; a = 95.3; O = poort(c-a, c+a, 517.4, 194.5, 162.5)
    buiten_ = [(a+54, 0), (a+50.3, -2.4), (a+46.4, -9), (a+46.4, -13.3), (a+43.4, -17), (a+37.9, -18.7), (a+33, -17), (a+30.1, -13.3), (a+30.1, -11.5), (a+25.3, -11.5), (a+24.1, -15.7), (a+21.1, -19)]
    onder_ = [(a+15.7, -11.5), (a+8.4, -11.5), (a+2.4, -5.4), (a, -.8)]; boven_ = [(a+19.6, -19), (a+17, -14.4), (a+7, -14.4), (a+3.4, -10), (a, -7)]; ring_ = [(a+22.4, -18), (a+16.6, -8.4), (a+7.4, -8.4), (a+1.6, -3), (a, -1.6)]
    for s in (1, -1):
        S_ = lambda p, y0, y1: staand(g, [(c+s*x, u) for x, u in [*buiten_, *p, (a, -36), (a+54, -36)]], y0, y1); S_(boven_, 116, 303.4); S_(ring_, 304.6, 307.4); S_(onder_, 303.4, 304.6); S_(ring_, 309, 313.4); S_(onder_, 307.4, 309); S_(onder_, 313.4, 406)
        X = lambda p, q: sorted((c+s*p, c+s*q))
        for y0, y1 in ((138, 197.5), (300, 330)): p, q = X(a+54.2, a+65); g.vlak((p, y0, q, y1), 0, 30)
        p, q = X(a+36, a+65); wigsteen(g, (p, q), (p, q), [(0, 396), (4.6, 401.6), (4.6, 405), (1.4, 407), (1.4, 415), (0, 416)], 30); p, q = X(a, a+65); g.vlak((p, 406, q, 429), 0, 36); g.vlak((p, 429.6, q, 492), .8, 36); schuin(g, [(p, 399), (c+s*(a+(46 if s < 0 else 0)), 399) if s < 0 else (c+s*(a+46), 399), (c+s*(a+46), 406.4) if s > 0 else (c+s*a, 406.4), (p, 406.4)], (399, -17), (406.4, 0), 20)
        for p, q in (X(a, a+21.4), X(a+22, a+65)): g.vlak((p, 492.6, q, 517.5), 3, 36)
    # de rechte bovendorpel met zijn profiel en de boog ervoor
    g.vlak((c-a, 137, c+a, 146.4), 0, 24); g.lijst([(c-a, 166), (c+a, 166)], [(0, -16), (0, -11), (3.3, -10.4), (5, -12), (5, -8), (9, -6.6), (10.5, -10), (14, -9), (16, -3), (20, 0)], 0); g.vlak((c-a, 160, c+a, 200), -14.6, 24, N, [O]); R = (a*a+32*32)/64; h = math.degrees(math.asin(a/R)); g.lijst(cirkelboog(c, 162.5+R, R, 90+h, 90-h, stap=4), [(0, -24), (0, -9), (.7, -6.4), (2.8, -5), (4.8, -6), (5.8, -8.6), (8, -9.4), (10.8, -7), (12.6, -2.4), (14, -2), (14, -8)], 0)
    # de deur
    g.vlak(O, U-4.4, 34, HOUT); L = []
    for x0, x1 in ((721.4, 751), (754.8, 784.4)):
        for y0, y1 in ((185, 268.6), (280, 365), (377, 460.7)): q = Polygon([(x0+4.6, y0+4), (x0+7.6, y0), (x1-7.6, y0), (x1-4.6, y0+4), (x1-4.6, y0+7.4), (x1, y0+7.4), (x1, y1-7.8), (x1-4.6, y1-7.8), (x1-4.6, y1), (x0+4.6, y1), (x0+4.6, y1-7.8), (x0, y1-7.8), (x0, y0+7.4), (x0+4.6, y0+7.4)]); L += [q, spieg(q, c)]
    D = g.vorm(O).difference(box(c-6, 0, c+6, 999)); g.samen(lambda: g.vlak(D, U, 30, HOUT, L)); [rand_(g, q, 'k1.6+1.2 r.8 h1.8-3.4 r.3', U, 1, HOUT) for q in L]
    for s in (1, -1):
        [voeglijn(g, (c+s*x, y0), (c+s*x, y1), U, .7) for x in (22.4, 77.6) for y0, y1 in ((269, 280), (365.4, 377), (461, 468))]
    wigsteen(g, (c-a+1, c+a-1), (c-a+1, c+a-1), [(U, 466), (U+7, 475), (U+7, 477.4), (U+1, 478.4)], 30, HOUT); g.vlak((c-a, 478, c+a, 492), U+1, 30, HOUT)
    g.vlak((c-6, 164, c+6, 490), U+2, 30, HOUT, [box(c-3.4, 172.5, c+3.4, 204), box(c-3.4, 430, c+3.4, 474)]); [inzet(g, box(c-3.4, y0, c+3.4, y1), U+2, 'h1.2-1.4 r.3', U+.6, HOUT, 28) for y0, y1 in ((172.5, 204), (430, 474))]; g.vlak((c-7, 206, c+7, 209.6), U+4.4, 28, HOUT); piramide(g, (c-6, 211, c+6, 228), U+2, 5, HOUT); g.vlak((c-7, 230, c+7, 233), U+4, 28, HOUT); rib(g, c, 235, 417, 10, U+2, 4, 6); g.vlak((c-7, 419, c+7, 425), U+4, 28, HOUT); g.vlak((c-7, 475.6, c+7, 479), U+9, 28, HOUT)
    kruk(g, 815.7, 327, 836, 330, 5.4, U); sleutelplaat(g, 816, 340, 5, U)
    wigsteen(g, (c-a, c+a), (c-a, c+a), [(-14, 492), (-12, 496), (-12, 500.4), (-15, 501.4), (-15, 504)], 36); g.vlak((c-a, 503.6, c+a, 517.5), -7, 36)


# ---- 4: gemetselde deur met een rondboog en twee vensters met glas in lood ----
Q_ = [(0, -27.5), (3, -26.6), (5.8, -24.7), (1.6, -23.6), (0, -20), (1.3, -16.9), (3.8, -15.5), (7.2, -15.5), (9.2, -18), (9.7, -21.4), (12.2, -18.6), (12.8, -15.5), (16.2, -15.5), (16.2, -7), (22.8, 0)]


def venster_4(g, c):
    cy = 685.7; ring = Polygon([(c, cy), *cirkelboog(c, cy, 59.8, 135.5, 44.5, stap=4)]); profielboog(g, c, cy, 49.2, [(0, -12), (0, 0), (10.4, 0)], 13, 135.5, 44.5, .8)
    h = math.degrees(math.asin(28.5/41.2)); g.lijst([(c-28.5, 752.4), *cirkelboog(c, cy, 41.2, 90+h, 90-h, stap=6), (c+28.5, 752.4)], [(0, -16), (0, -10), (2.8, -8.6), (2.8, -6.4), (8, 0)], 0, 0, BAK)
    q = Polygon([(c-28.6, 717), *cirkelboog(c, cy, 41.3, 90+h, 90-h, stap=6), (c+28.6, 717)]); r = box(c-22.4, 659.6, c+23.4, 711.4); g.vlak(q, -11.4, 16, HOUT, [r]); rand_(g, r, 'k1.2+1 r.6 h1-1.4 r.3', -11.4, 1, HOUT); wigsteen(g, (c-27, c+27.4), (c-27, c+27.4), [(-11.4, 656), (-9.4, 657), (-9.4, 658.6), (-11, 659.2)], 14, HOUT); g.vlak(r, -15, 17, GLAS)
    # honingraat in lood
    l = []; d = 11.3; x0 = c-5.4
    for i, y in enumerate((654, 669, 684, 699)):
        for k in range(-4, 5): x = x0+k*d+(d/2 if i % 2 else 0); l += [[(x, y+5), (x, y+14.4)], [(x, y+14.4), (x+d/2, y+20)], [(x, y+14.4), (x-d/2, y+20)]]
    staaf(g, l, 1, -14, 1.6, krimp(r, 1.4), LOOD)
    # de schuine rollaag onder het venster
    X = [c-28.4, c-13, c+5.4, c+14, c+29]; u = lambda y: -12+(y-714)*15/52
    for y0, y1, xs in ((714, 747, X), (747, 766.6, [X[0], c-18, c-4, c+9.6, c+20, X[-1]])): [schuin(g, (p+.4, y0+.4, q-.4, y1-.4), (y0, u(y0)), (y1, u(y1)), 14, BAK) for p, q in zip(xs, xs[1:])]
    schuin(g, (X[0]+.2, 714, X[-1]-.2, 766), (714, u(714)-.8), (766, u(766)-.8), 13, MORTEL); g.vlak((X[0], 766.4, X[-1], 771), -1.6, 14, BAK); return unary_union([ring, box(c-36.5, 651, c+36.5, 752.4), box(X[0], 752, X[-1], 771)])


def fig_4(g):
    c = 169.4; Y = 857; r = 59.6; U = -29; L = [*Q_, (31, 0)]; W = [venster_4(g, 123.4), venster_4(g, 213.4)]
    gat = unary_union([*W, Point(c, Y).buffer(r+31.2, quad_segs=24).intersection(box(0, 0, 999, Y)), box(c-r-22.8, Y-1, c+r+22.8, 971.4), box(c-r-16.2, 971, c+r+16.2, 988), box(c-r, 980, c+r, 1048)]); baksteen_(g, (61, 616, 277, 1046), 77.5, 8.27, 30.3, [gat])
    profielboog(g, c, Y, r, L, 29, 180, 0); [profielstijl(g, c+s*r, s, Y, 971.4, 14, Q_) for s in (1, -1)]
    for s in (1, -1): x = c+s*r; p, q = sorted((x, c+s*(r+16.2))); [g.vlak((p, y0+.4, q, y1-.4), -15.5, 28, BAK) for y0, y1 in ((971.4, 979.8), (979.8, 988))]; g.vlak((p, 971.6, q, 988), -16.3, 27, MORTEL); schuin(g, [(p, 980), (q, 980), (q, 996.6), (p, 996.6)], (980, -15.5), (996.6, 0), 28, BAK); g.vlak((p, 996.4, q, 1046), -1, 28, MORTEL); g.vlak((x-(0 if s > 0 else .1), 988, x+(.1 if s > 0 else 0), 1046), 0, 28, BAK)
    O = poort(c-r-.2, c+r+.2, 1046, Y); g.vlak(O, U-1, 34, HOUT); X = [c-r-.2, 138, 169.4, 200.8, c+r+.2]; P = g.vorm(O); [g.vlak(P.intersection(box(p+.5, 0, q-.5, 9e3)), U, 33, HOUT) for p, q in zip(X, X[1:])]
    for x, y0, t in ((138, 805.6, 822), (169.4, 798.4, 811), (200.8, 805.6, 822)): deklat(g, x, y0, 1044, t, 1034, 6.2, U); g.vlak((x-3.6, 1041, x+3.6, 1046), U+2.4, 33, HOUT)
    kruk(g, 117.4, 929, 138.6, 930, 5.6, U); sleutelplaat(g, 117, 943, 6, U)


# ---- 5: dubbele paneeldeur onder een segmentboog van profielsteen ----
R_ = maal([(0, -55.6), (1.5, -50), (5.6, -43.9), (12.2, -39.8), (19.9, -38.3), (19.9, -33.2), (22.5, -31.6), (23.7, -29.1), (22.5, -26.4), (19.9, -25), (19.9, -19.4), (25.5, -19.4), (27, -22.5), (29.3, -23.4), (31.8, -22.5), (33.2, -19.4), (39.3, -19.4)], .92, .62)
R2 = maal([(39.3, -19.4), (39.3, -13.3), (41.6, -12), (43.1, -9.5), (41.6, -7), (39.3, -5.6), (39.3, 0), (45.4, 0), (46.8, -3), (49.2, -3.9), (51.7, -3), (53, 0), (71, 0)], .92, .62)


def fig_5(g):
    c = 510.3; a = 92.2; U = -35; F = -12; r = 181.4; cy = 867.9; h = 35.95; H0, H1 = 616, 957.6
    k = [Polygon([(c, cy), *cirkelboog(c, cy, r+R_[-1][0], 90+h, 90-h, stap=3)]), box(c-a-36.4, 696, c+a+36.4, 999)]; baksteen_(g, (c-a-36.2, H0, c+a+36.2, 720), c, 8.76, 35, k, F)
    hb = math.degrees(math.asin(a/r)); Yb = cy-math.sqrt(r*r-a*a); D_ = hb*2/27; ya = 720.4; profielboog(g, c, cy, r, R_, 25, 90+hb-D_, 90-hb+D_)
    boogstuk(g, c, cy, r, R_, 90+hb, 90+hb-D_, voor=[(c-a, ya-.4)]); boogstuk(g, c, cy, r, R_, 90-hb+D_, 90-hb, na=[(c+a, ya-.4)])
    for s in (1, -1):
        profielstijl(g, c+s*a, s, ya, H1, 27, R_); profielstijl(g, c+s*a, s, H0, H1, 39, R2); X = lambda p, q: sorted((c+s*p, c+s*q))
        # de neuten: natuursteen waarop de profielen doodlopen
        x0, x1, x2, x3 = (c+s*v for v in (a, a+19, a+36.2, a+66)); p, q = X(a, a+36.2); g.vlak([(x1, 958), (x2, 958), (x2, 1004), (x0, 1004), (x0, 981), (x1, 961)], F, 36); schuin(g, [(x1, 958), (x0, 958), (x0, 981), (x1, 961)], (958, -30), (981, F), 36); wigsteen(g, X(a+36.2, a+66), X(a+36.2, a+66), [(0, 958), (3, 971), (3, 1043)], 36); g.vlak((*X(a+29, a+36.2)[:1], 1003, X(a+29, a+36.2)[1], 1043), F, 36)
    # stoep
    for y0, y1, u, w in ((1003.6, 1014.4, -22, a+36), (1014.4, 1033, -8, a+36), (1033, 1043.4, 0, a+36)): g.samen(lambda: (wigsteen(g, (c-w, c+w), (c-w, c+w), [(u-1, y0), (u, y0+.8), (u, y0+3.4), (u-1.2, y0+4.6), (u-2, y0+5), (u-2, y1)], 36)))
    # de deur: bekroning met golven en een rozet, zes vakken met dubbele ruiten
    O = poort(c-a, c+a, 1004, cy-math.sqrt(r*r-a*a), cy-r); g.vlak(O, U-4, 44, HOUT); D = g.vorm(O); B = []
    for x in (439.8, 534): B += [box(x+p, y0, x+q, y1) for y0, y1 in ((729, 796), (817, 884), (905, 971)) for p, q in ((0, 22.2), (22.2, 47))]
    g.vlak(D.intersection(box(0, 0, 999, 710)), U-.6, 40, HOUT); g.samen(lambda: g.vlak(D.intersection(box(0, 710, 999, 1004)), U, 40, HOUT, B)); [rand_(g, q, 'k1.8+2 r1 r.8-1.2 h2-3 r.4', U, 1, HOUT) for q in B]
    for x in (439.8, 534):
        for y0, y1 in ((729, 796), (817, 884), (905, 971)):
            wigsteen(g, (x+3, x+44), (x+3, x+44), [(U, y0-3), (U+2.6, y0-1.6), (U+2.6, y0+2.4), (U+1, y0+3.4)], 36, HOUT); wigsteen(g, (x+3.4, x+43.6), (x+3.4, x+43.6), [(U-3, y1-6), (U+2.4, y1+.6), (U+2.4, y1+2), (U, y1+3)], 36, HOUT); voeglijn(g, (x, y1+7), (x+47, y1+7), U, .8)
            for q in (x-2.4, x+47): g.vlak((q-1, y0+6, q+3, y1-1), U+1.4, 36, HOUT)
        [voeglijn(g, (q, y0), (q, y1), U, .8) for q in (x, x+47) for y0, y1 in ((710.6, 725), (800, 813), (888, 901), (976, 1003))]
    voeglijn(g, (c-a+3.4, 711), (c-a+3.4, 1003), U, .8); voeglijn(g, (c+a-3.4, 711), (c+a-3.4, 1003), U, .8); g.vlak((c-a, 708.6, c+a, 711.4), U+1.6, 38, HOUT)
    for s in (1, -1):
        w = [(c+s*x, y) for x, y in ((2, 704.6), (14, 708), (28, 706.2), (44, 703), (54, 706), (60, 709.4))]; q = Polygon([*vloei(w, 5), (c+s*60, 710.4), (c+s*2, 710.4)]).buffer(0); g.vlak(q, U+1.6, 38, HOUT); steel(g, vloei(w, 5), .9, .7, U+1.6, 1.2, HOUT)
        for x, r_ in ((66, 4.6), (77, 4)): loofblad(g, vloei([(c+s*(x+6), 709.6), (c+s*x, 706), (c+s*(x-5), 704.6)], 4), 5, r_*1.6, U-.4, 0, HOUT, 2.4); bol(g, c+s*(x-3.6), 706, 1.9, 1.9, hoog=2, uit=U+.4, mat=HOUT)
        [loofblad(g, vloei([(c+s*1, 704), (c+s*x, y), (c+s*x1, y1)], 4), 5, 5, U, 0, HOUT, 2.6) for x, y, x1, y1 in ((5.4, 700.6, 9, 693), (3, 697, 5.6, 688.6))]
    bloem(g, c, 693, 7.6, 6, U, HOUT); palmet(g, c, 705, 11, 8, 5, U, HOUT, 0, 0)
    # middenstijl
    m = c; g.vlak((m-6, 710, m+6, 1003), U+2.4, 38, HOUT, [box(m-3.8, 721, m+3.8, 760), box(m-3.8, 936, m+3.8, 967)]); inzet(g, box(m-3.8, 721, m+3.8, 760), U+2.4, 'h1.2-1.4 r.3', U+1, HOUT, 36); inzet(g, box(m-3.8, 936, m+3.8, 967), U+2.4, 'h1.2-1.4 r.3', U+1, HOUT, 36)
    [g.vlak((m-6.8, y0, m+6.8, y1), U+4.6, 38, HOUT) for y0, y1 in ((714, 717.6), (761, 763), (765, 767), (928, 932), (968, 971))]; rib(g, m, 768, 786, 9, U+2.4, 3, 5); acanthus(g, m, 783, 793, 11, U+2.4, 3, HOUT); g.schacht(m, 926, 793, 3.6, 3.6, U+2.4, 0, HOUT) ; g.vlak((m-6.6, 987, m+6.6, 1003), U+4, 38, HOUT)
    kruk(g, 520.6, 846, 533.4, 849.6, 4.8, U); sleutelplaat(g, 519.6, 857.6, 4.8, U)


# ---- 6: deur met een geschubd bovenlicht; de dagkant is uitgekraagd ----
def motief(x, u, k=.42): return [(x+a*k, u+b*k) for a, b in ((0, -18), (4.4, -17.8), (6.8, -15.8), (7.6, -13), (5.6, -11), (2.4, -10), (.3, -7.4), (.3, -4), (2, -1.4), (6, 0), (9.4, -1.4), (11.4, -5), (13, -8), (16.4, -7.8), (19, -4.6), (19.5, 0))]


S1 = [(0, -31), *motief(0, -20.8), (10.7, -20.8), *motief(10.7, -10.3)]


def fig_6(g):
    c = 856.6; a = 57.8; r = 80.5; cy = 797.5; h = 53.1; U = -30; H0, H1 = 656.6, 960; n = 45; l = (H1-H0)/n; Lb = [*S1, (20.4, -10.3), (20.4, 0), (37, 0)]; hb = math.degrees(math.asin(a/r)); A = Polygon([(c, cy), *cirkelboog(c, cy, r+37.1, 90+h, 90-h, stap=3)])
    y = lambda i: H0+i*l; E = [(12, 15, 18.4), (15, 16, 23), (16, 18, 28), (18, 40, None), (40, 42, 28), (42, 43, 23), (43, 45, 18.4)]
    gat = [A, *[box(c-a-(w or 31), y(i), c+a+(w or 31), y(j)) for i, j, w in E]]; baksteen_(g, (747, H0, 967, H1), c, l, 26, gat, 0, .7); profielboog(g, c, cy, r, Lb, 31, 90+h, 90-h, .7)
    for s in (1, -1):
        for i, j, w in E: profielstijl(g, c+s*a, s, y(i), y(j), j-i, [*S1, (22, -10.3), (22, -6), (31, 0)] if w is None else [*S1, (max(w, 18.95), -10.3), (max(w, 18.95)+.1, 0)] if w < 19 else [*S1, (18.95, -10.3), (18.95, -9), (w-.1, -9), (w, 0)], .7)
        x0, x1, x2 = c+s*(a+4), c+s*(a+16), c+s*110.2; p, q = sorted((x0, x2)); g.vlak([(x1, 960), (x2, 960), (x2, 1000), (x0, 1000), (x0, 973), (x1, 961)], 0, 34); schuin(g, [(x1, 960), (c+s*a, 960), (c+s*a, 973), (x0, 973), (x1, 961)], (960, -20), (973, -2), 34); g.vlak((*sorted((c+s*a, x0))[:1], 973, sorted((c+s*a, x0))[1], 1000), -2, 34)
    for i, (y0, y1, u) in enumerate(((1000, 1012, 4), (1012, 1023, 12), (1023, 1034, 20), (1034, 1043.4, 28))): wigsteen(g, (747, 967), (747, 967), [(u-1, y0), (u, y0+.6), (u, y0+2.8), (u-1.4, y0+4), (u-1.4, y1)], 34)
    # bovenlicht: drie lichten met achtkante ruiten in lood
    O = poort(c-a, c+a, 1000, cy-math.sqrt(r*r-a*a), cy-r); P = g.vorm(O); V = [box(800, 749, 831, 795), box(838, 728, 874.4, 795), box(881, 749, 913.4, 795)]; g.samen(lambda: g.vlak(P.intersection(box(0, 0, 999, 800)), U+2, 36, HOUT, V)); g.vlak(P.intersection(box(0, 0, 999, 800)), U-3, 38, GLAS)
    for q in V:
        x0, y0, x1, y1 = q.bounds; rand_(g, q, 'h1-1.6 r.3', U+2, 1, HOUT); nx, ny = 3, round((y1-y0)/14.4); dx, dy = (x1-x0)/nx, (y1-y0)/ny; t = 3.4
        gaten = [Polygon([(p+t, o+.4), (p+dx-t, o+.4), (p+dx-.4, o+t), (p+dx-.4, o+dy-t), (p+dx-t, o+dy-.4), (p+t, o+dy-.4), (p+.4, o+dy-t), (p+.4, o+t)]) for p in (x0+dx*i for i in range(nx)) for o in (y0+dy*j for j in range(ny))]; g.vlak(q, U-1.6, 34, LOOD, gaten, klein=.4)
        [piramide(g, [(p-2, o), (p, o-2), (p+2, o), (p, o+2)], U-1.6, 1, LOOD) for p in (x0+dx*i for i in range(1, nx)) for o in (y0+dy*j for j in range(1, ny))]
    [rib(g, x, 730 if abs(x-c) < 30 else 750, 798, 5, U+2, 2.4, 3) for x in (834.6, 877.7)]
    wigsteen(g, (c-a, c+a), (c-a, c+a), [(U+2, 796.6), (U+6, 798.4), (U+6, 802), (U+4.6, 803), (U+4.6, 804.4), (U+1, 807.4)], 34, HOUT)
    # twee vleugels: briefpaneel, roset en ondervak
    B = [box(x, y0, x+32, y1) for x in (810.6, 870.4) for y0, y1 in ((816, 874), (882, 916), (924.6, 986))]; g.vlak((c-a, 800, c+a, 1000), U-5, 38, HOUT); g.samen(lambda: g.vlak((c-a, 803, c+a, 1000), U, 34, HOUT, B))
    for q in B:
        x0, y0, x1, y1 = q.bounds; rand_(g, q, 'k2+1.6 r1.4 h1.6-2.6 r.8 r1 k1+1.4', U, 1, HOUT); i = krimp(q, 5.4); rand_(g, i, 'r.4 h1.6-1.6 r.3', U-1.6, 1, HOUT); mx, my = (x0+x1)/2, (y0+y1)/2; g.vlak(krimp(q, 5), U-3.4, 34, HOUT)
        if y1-y0 > 55 and y0 < 850:
            for k in range(-2, 3): x = mx+k*2.7; steel(g, [(x, y0+13+(k % 2)*1.6), (x, y1-12-(k % 2)*1.6)], 1.3, 1.3, U-3.4, 1.5, HOUT)
        elif y1-y0 < 40: bloem(g, mx, my, 5.2, 6, U-3.4, HOUT)
    [voeglijn(g, (x, y0), (x, y1), U, .8) for x in (810.6, 842.6, 870.4, 902.4) for y0, y1 in ((808, 816), (874.6, 882), (916.6, 924.6), (986.6, 1000))]
    g.vlak((c-3.6, 806, c+3.6, 1000), U+1.6, 34, HOUT); [g.vlak((c-4.2, y-3, c+4.2, y+3), U+3.6, 34, HOUT) for y in (809, 953)]; [piramide(g, (c-4, y-3, c+4, y+3), U+3.6, 2, HOUT) for y in (809, 953)]; rib(g, c, 813, 949, 6, U+1.6, 2.8, 4); bloem(g, c, 840, 3.8, 5, U+3, HOUT)
    kruk(g, 864, 902, 874, 904.6, 4.6, U); sleutelplaat(g, 864, 911, 4, U)


# ---- 7: deur met smeedwerk in een gemetselde rondboog met natuurstenen blokken ----
T_ = [(0, -20.5), (6.7, -13.5), (13.2, -13.5), (13.2, -7.5), (20.2, 0)]


def smeedwerk_7(g, c, u):
    for s in (1, -1):
        X = lambda *p: [(c+s*x, y) for x, y in p]
        steel(g, vloei(X((-4.6, 1181), (0, 1189.4), (7.6, 1197), (11.4, 1207), (8.6, 1217), (1, 1228), (-5, 1238)), 5), 1, .8, u, 1, STAAL)
        steel(g, vloei(X((1.4, 1190.6), (10, 1199.4), (21, 1206.4), (34.4, 1210.4)), 5), 1, .9, u, 1, STAAL); steel(g, vloei(X((6, 1235), (9, 1225.4), (16, 1215.6), (25, 1211.4), (37, 1211), (47, 1214), (54.4, 1223), (57, 1236)), 5), 1, .9, u, 1, STAAL)
        for x, y, r, k, b, sl, aan in ((21, 1191.6, 9, -s, 0 if s > 0 else 180, 1.7, ((31, 1206.6), (32, 1200))), (33.6, 1200.6, 7.6, s, 180 if s > 0 else 0, 1.5, ((26.4, 1207.6),)), (36, 1227.4, 11, s, 180 if s > 0 else 0, 1.8, ((30, 1212), (26.4, 1220))), (15.6, 1228.4, 8, -s, 0 if s > 0 else 180, 1.7, ((26, 1238), (24.4, 1233))), (51.4, 1234, 4.6, s, 180 if s > 0 else 0, 1.3, ((44.4, 1238),))): krul(g, c+s*x, y, r, k, b, sl, .2 if r > 5 else .3, X(*aan), u, STAAL)
        for x, y in ((36, 1218), (16, 1219)): kring(g, c+s*x, y, 1.4, 'k.6+.8 k.6-.8', u-.6, STAAL)
        klemmen(g, X((34.6, 1210.8), (18, 1237.4), (44, 1237.4)), 3.4, 3.4, u+1.2)
    klemmen(g, [(c, 1189.6)], 3.4, 3.4, u+1.2)


def fig_7(g):
    c = 168.4; Y = 1238; r = 58.4; U = -23; L = [(0, -20.5), (3.7, -13.5), (7.3, -13.5), (7.3, -7.5), (11.1, 0)]; Lb = [*L, (27.2, 0)]; a, e = 131.9, 146.1; H0 = 1137.2; l = 5.32
    K = lambda s: g.vorm([(c+s*96.4, 1238.4), (c+s*60, 1238.4), (c+s*60, 1260.4), (c+s*96.4, 1260.4)]); S_ = []
    # de natuurstenen blokken: sluitsteen, schouders, aanzetstenen
    q = [(c+(r+11.1)*math.cos(math.radians(v)), Y-(r+11.1)*math.sin(math.radians(v))) for v in (a, (a+e)/2, e)]; z = Polygon([*q, (97, 1190), (97, 1174), (111, 1174)])
    for s in (1, -1): d = z if s < 0 else spieg(z, c); S_.append(d); g.vlak(krimp(d, .4), .8, 22); boogstuk(g, c, Y, r, L, e if s < 0 else 180-a, a if s < 0 else 180-e, .8, N)
    boogstuk(g, c, Y, r, [*L, (27.4, 0)], 97, 83, .8, N)
    for n_, p, q in ((9, 180, e), (9, a, 97), (9, 83, 180-a), (9, 180-e, 0)): profielboog(g, c, Y, r, Lb, n_, p, q, .7)
    R1 = Point(c, Y).buffer(r+27.3, quad_segs=24).intersection(box(0, 0, 999, Y+.4)); gat = [R1, *S_, box(c-96.4, 1238, c-r, 1260.4), box(c+r, 1238, c+96.4, 1260.4), box(c-r-1, 1237, c+r+1, 1443), box(c-r-20.2, 1260, c+r+20.2, 1381), box(c-88, 1380, c+88, 1406.6), box(0, 1406, 999, 1443)]; baksteen_(g, (61, H0, 279, H0+l*51), c, l, 20.6, gat, 0, .7)
    for s in (1, -1):
        X = lambda p, q: sorted((c+s*p, c+s*q)); p, q = X(r+11.1, 96.4); g.vlak((p, 1238.4, q, 1260), .8, 22); x = c+s*r; g.lijst([(x, 1260), (x, 1238.4)] if s < 0 else [(x, 1238.4), (x, 1260)], L, 0); p, q = X(r, r+7); g.vlak((p, 1247, q, 1251), -11, 22); schuin(g, [(c+s*(r+6), 1253), (c+s*(r+20.4), 1253), (c+s*(r+13.4), 1261)], (1253, .6), (1261, .6), 22)
        profielstijl(g, x, s, 1260, 1380.4, 23, T_, .7); p, q = X(r+13.2, 88); g.vlak((p, 1380.4, q, 1406), .8, 22); p, q = X(r+6.7, r+13.4); g.vlak((p, 1392, q, 1406), 0, 22); schuin(g, [(p, 1380.4), (q, 1380.4), (q, 1392.2), (p, 1392.2)], (1380.4, -13), (1392.2, 0), 22); p, q = X(r, r+6.9); schuin(g, [(p, 1380.4), (q, 1380.4), (q, 1406), (p, 1406)], (1380.4, -20), (1406, -5), 22); g.vlak((p, 1406, q, 1413), -5, 22)
        g.vlak([(c+s*(r+3), 1412.6), (c+s*110, 1412.6), (c+s*110, 1442), (c+s*r, 1442), (c+s*r, 1433), (c+s*(r+3), 1433)], 3, 22); g.vlak((*X(r+6.4, 110)[:1], 1406.4, X(r+6.4, 110)[1], 1412.2), .4, 22); g.vlak((*X(r, r+4)[:1], 1412, X(r, r+4)[1], 1442), -5, 22)
    # bovenlicht en kalf
    O = poort(c-r-.2, c+r+.2, 1442, Y); g.vlak(g.vorm(O).intersection(box(0, 0, 999, 1247)), U-4, 30, GLAS); g.lijst([(c-r, 1240), *cirkelboog(c, Y, r, 180, 0, stap=5), (c+r, 1240)][::-1], 'r1.4 k1+1 r.4-1 r.4', U-1, 0, HOUT); smeedwerk_7(g, c, U); wigsteen(g, (c-r, c+r), (c-r, c+r), [(U+2, 1238), (U+6, 1239.4), (U+6, 1245), (U+4, 1246), (U+4, 1247), (U, 1250.4)], 26, HOUT)
    # de deur
    B = [box(x, y0, x+32.4, y1) for x in (122.8, 182.8) for y0, y1 in ((1260.4, 1290), (1301.6, 1389.6), (1401, 1431.4))]; g.vlak((c-r, 1248, c+r, 1442), U-4.4, 30, HOUT); g.samen(lambda: g.vlak((c-r, 1249, c+r, 1442), U, 28, HOUT, B)); [rand_(g, q, 'k1.2+1.2 r.6 h1.6-3 r.3', U, 1, HOUT) for q in B]; [voeglijn(g, (x, y0), (x, y1), U, .7) for x in (122.8, 155.2, 182.8, 215.2) for y0, y1 in ((1250.6, 1260.4), (1432, 1442))]; [voeglijn(g, (c+s*56, 1250), (c+s*56, 1442), U, .7) for s in (1, -1)]
    g.vlak((c-3.3, 1250, c+3.3, 1442), U+1.6, 28, HOUT); rib(g, c, 1261.6, 1431.6, 5.8, U+1.6, 3, 4)
    for y in (1296, 1395.6): gehengsel(g, 110.4, 164, y, 8, U, (116, 121.6, 129, 135.4, 141.4, 147.4)); gehengsel(g, 226, 172.6, y, 8, U, (220, 213.6, 207, 200, 192.4, 186))


# ---- 8: poort met een spitsboog en schuin beschot ----
def fig_8(g):
    c = 510; cx = 533.5; Y = 1300; r = 122; W = 98.5; U = -23; L = [(0, -24), (0, -15.5), (5, -15), (8, -8.6), (13, -3.6), (19.6, 0)]; J = [101.2, 110.5, 122.6, 133.4, 145.8, 156.1, 168.5, 180]
    rug = [[(510, 1143), (474, 1143), (474, 1158), (482, 1158)], [(482, 1158), (474, 1158), (450, 1172)], [(450, 1172), (445.5, 1164), (423, 1182), (427.5, 1187.5)], [(427.5, 1187.5), (405, 1215)], [(405, 1215), (398, 1208), (383, 1233.5), (395, 1239)], [(395, 1239), (384.5, 1270)], [(384.5, 1270), (371, 1267), (371, 1299.4), (391.6, 1299.4)]]
    P = lambda s, l_: [(c-s*(c-x), y) if s > 0 else (2*c-x, y) for x, y in l_]; o = r+19.6; top = Y-math.sqrt(o*o-(cx-c)**2)
    for s in (1, -1):
        for a, e, q in zip(J, J[1:], rug):
            b = [(cx+o*math.cos(math.radians(v)), Y-o*math.sin(math.radians(v))) for v in ([e+(a-e)*i/3 for i in range(4)])]; b[-1] = (c, top) if a < 102 else b[-1]; g.vlak(krimp(Polygon(P(s, [*q, *b])).buffer(0), .35), 0, 24)
            w = cirkelboog(cx, Y, r, e-.2, a+.2 if a > 102 else 101.11, stap=4); w = P(s, w); g.lijst(w if s > 0 else w[::-1], L, 0, (7 if s > 0 else 6) if a < 102 else 0)
        Q = lambda p, q: sorted((c-s*p, c-s*q)); x = c-s*W; w = lambda y0, y1: [(x, y1), (x, y0)] if s > 0 else [(x, y0), (x, y1)]
        for y0, y1, t in ((1300, 1322.6, 131), (1323.4, 1342, 121), (1342.8, 1357.8, 136), (1358.6, 1388.6, 121), (1389.4, 1411.6, 131)): p, q = Q(W+(12.8 if y0 < 1389 else 4.6), t); g.vlak((p, y0, q, y1), 0, 24); y0 < 1389 and g.lijst(w(y0, y1), [(0, -24), (0, -13), (12.8, 0)], 0)
        schuin(g, [(c-s*(W+4), 1299.6), (c-s*(W+19.6), 1299.6), (c-s*(W+12.6), 1312)], (1299.6, -4), (1312, .4), 24); p, q = Q(W, W+4.8); g.vlak((p, 1400, q, 1412), -5, 24); schuin(g, [(p, 1389), (q, 1389), (q, 1400.4), (p, 1400.4)], (1389, -13), (1400.4, -5), 24); schuin(g, [(c-s*(W+4.4), 1389), (c-s*(W+13), 1389), (c-s*(W+4.4), 1401)], (1389, -8), (1401, .2), 24); g.vlak(P(s, [(370.6, 1412.4), (412.4, 1412.4), (420.6, 1434), (420.6, 1442), (370.6, 1442)]), 4, 24)
    # de poort
    v = cirkelboog(cx, Y, r+.3, 180, 101.1, stap=4); O = Polygon([(c-W-.3, 1442), *v, *[(2*c-x, y) for x, y in v[::-1]], (c+W+.3, 1442)]).buffer(0); g.vlak(O, U-2, 28, HOUT); V = O.intersection(box(0, 0, 999, 1414)); g.vlak(O.intersection(box(0, 1420, 999, 1443)), U, 27, HOUT); wigsteen(g, (c-W, c+W), (c-W, c+W), [(U-2, 1412.4), (U+1.4, 1414), (U+1.4, 1418), (U-1, 1420.6)], 27, HOUT)
    k = V; g.lijst([(c-W, 1414), *cirkelboog(cx, Y, r, 180, 101.1, stap=4), *[(2*c-x, y) for x, y in cirkelboog(cx, Y, r, 180, 101.1, stap=4)[::-1]], (c+W, 1414)][::-1], 'r2.6 k1.4-1.4', U+1.6, 0, HOUT)
    for s in (1, -1):
        H = k.intersection(box(*((0, 0, c-3.6, 9e3) if s > 0 else (c+3.6, 0, 9e3, 9e3)))).buffer(-.3)
        for i in range(-1, 16):
            y = 1209+23.25*i; m = LineString([(c-s*3, y), (c-s*160, y-157)]); q = m.buffer(1.7, cap_style=2).intersection(H); [g.vlak(d, U+.4, 27, HOUT) for d in delen(q)]; [steel(g, list(d.coords), .9, .9, U+.4, .9, HOUT) for d in [m.intersection(krimp(H, 2.4))] if d.geom_type == 'LineString' and d.length > 4]
            q = Polygon([(c-s*3, y+1.7*1.414+.5), (c-s*160, y-157+2.9), (c-s*160, y-157+20.4), (c-s*3, y+20.4)]).intersection(H); [g.vlak(d, U-.6, 26, HOUT) for d in delen(q)]
    g.vlak((c-3.8, 1179, c+3.8, 1442), U+2.6, 27, HOUT); rib(g, c, 1181, 1438, 6.6, U+2.6, 2.6, 4)


# ---- 9: poortdeur met een traliewerk van latten onder een segmentboog ----
def fig_9(g):
    c = 855; cy = 1334.8; r = 134.8; a = 84; U = -20; t = 11.4; L = [(0, -24), (0, -10.6), (1.2, -6), (4.4, -2.4), (t, 0)]; J = [97, 108.2, 116.8, 125.2]; o = r+t; Y = cy-math.sqrt(r*r-a*a)
    rug = [[(835, 1174), (805, 1181.4)], [(804.4, 1181.4), (801.4, 1172.4), (778, 1182), (782, 1190.4)], [(782, 1191), (762.6, 1205.2)]]; boog_ = lambda p, q: [(c+o*math.cos(math.radians(p+(q-p)*i/3)), cy-o*math.sin(math.radians(p+(q-p)*i/3))) for i in range(4)]
    g.vlak(krimp(Polygon([(834.6, 1166.4), (871.6, 1166.4), (872.2-.4, 1174), *boog_(83, 97)]).buffer(0), .3), 0, 24); boogstuk(g, c, cy, r, L, 97, 83, .8, N); h = math.degrees(math.asin(a/r))
    for s in (1, -1):
        M = lambda p: [(c-s*(c-x), y) for x, y in p]
        for p, q, k in zip(J, J[1:], rug): g.vlak(krimp(Polygon(M([*k, *boog_(q, p)])).buffer(0), .35), 0, 24); boogstuk(g, c, cy, r, L, *((q, p) if s > 0 else (180-p, 180-q)), .8, N)
        b = boog_(90+h, J[-1]); g.vlak(krimp(Polygon(M([(762.6, 1205.4), (742, 1205.4), (742, 1241), (c-a-t, 1241), *b])).buffer(0), .3), 0, 24); boogstuk(g, c, cy, r, L, *((90+h, J[-1]) if s > 0 else (180-J[-1], 90-h)), .8, N, **({'voor': [(c-a, 1240.7)]} if s > 0 else {'na': [(c+a, 1240.7)]})); x = c-s*a; w = lambda y0, y1: [(x, y1), (x, y0)] if s > 0 else [(x, y0), (x, y1)]
        for y0, y1, q in ((1241.6, 1261.6, 754.5), (1262.4, 1281.8, 742), (1282.6, 1321.8, 754.5), (1322.6, 1340.8, 742), (1341.6, 1366.8, 754.5), (1367.6, 1384.6, 742.4), (1385.4, 1403.6, 754.8)):
            g.lijst(w(y0, y1), L, 0)
            p_, q_ = sorted((c-s*(a+t), c-s*(c-q))); g.vlak((p_, y0, q_, y1), 0, 24)
        g.vlak(M([(750, 1404.4), (762, 1404.4), (763.6, 1409), (768, 1412.6), (775, 1418), (778.6, 1424), (779.4, 1430), (779.4, 1442), (750, 1442)]), 2, 24); g.vlak(M([(760, 1404), (771.2, 1404), (771.2, 1420), (764, 1416)]), -8, 24)
    O = poort(c-a-.2, c+a+.2, 1442, Y, cy-r); P = g.vorm(O); g.vlak(P.intersection(box(0, 1262, 999, 1443)), U-1.6, 25, HOUT)
    # latten kruiselings in het bovenlicht
    V = P.intersection(box(0, 0, 999, 1263)); K = lambda k, m: unary_union([LineString([(m+17.4*i, 1264), (m+17.4*i+k*90, 1174)]).buffer(1.9, cap_style=2) for i in range(-7, 14)]).intersection(V)
    [g.zet(HOUT, 0, 21.4, 23, rond(Polygon([(x, g.H-y) for x, y in d.exterior.coords]))) for d in delen(K(-1, 784))]; [g.zet(HOUT, 0, 19.8, 21.4, rond(Polygon([(x, g.H-y) for x, y in d.exterior.coords]))) for d in delen(K(1, 780.4))]; g.lijst([(c-a, 1262), *cirkelboog(c, cy, r, 90+h, 90-h, stap=4), (c+a, 1262)][::-1], 'r1.6 k1.2-1.2', U+2, 0, HOUT)
    wigsteen(g, (c-a, c+a), (c-a, c+a), [(U+1, 1261.6), (U+7, 1263.4), (U+7, 1269), (U+1.4, 1277.6), (U+1.4, 1279)], 25, HOUT)
    X = [c-a, *[790.4+16.34*i for i in range(9)], c+a]; planken(g, list(zip(X, X[1:])), 1279, 1442, U, .5); [deklat(g, x, 1279, 1442, 1291, 1426, 6, U) for x in X[1:-1]]; [g.vlak((x-3.4, 1438, x+3.4, 1442), U+2.6, 25, HOUT) for x in X[1:-1]]
    for y in (1303, 1354, 1406): gehengsel(g, 773, 882, y, 6.6, U+2.6, (780, 798.4, 814.6, 831, 847, 863), 0); gehengsel(g, 937, 896, y, 6.6, U+2.6, (930, 912.6), 0)
    kruk(g, 890, 1363, 901.4, 1362.4, 4, U+2.6); sleutelplaat(g, 892, 1374, 3.6, U+2.6)


# ---- De profielen ----
def profiel(g, voor, achter, mat=N, uit=16, diep=26):
    """Twee doorsneden achter elkaar: het profiel zelf en de voet waarop het doodloopt."""
    if voor: [g.vlak(d, uit, 0, mat) for d in delen(Polygon(voor).buffer(0))]
    if achter: [g.vlak(d, 0, diep, mat) for d in delen(Polygon(achter).buffer(0))]


def details_1(g):
    b = lambda p, n=4: vloei(p, n)
    I = [*b([(112, 553), (108.4, 555.6), (106, 560)]), *b([(106, 560), (110.4, 561.6), (112, 565.4), (110.4, 570), (106, 572.4), (102.6, 570.4)]), (102, 567), *b([(102, 567), (99.6, 565.2), (95.4, 567), (93, 572), (89, 576.5)])]; profiel(g, [(42, 512), (112, 512), *I, (42, 576.5)], [(42, 512), (112.4, 512), (112.4, 571), (94, 590.3), (42, 590.3)])
    profiel(g, [(139.6, 493), (158, 493), (158, 535.5), *b([(158, 533), (156.4, 528), (153.6, 526.6), (151, 527.6)]), *b([(151, 527.6), (149.6, 533), (146, 535.4), (142.4, 534), (140, 529), (139.6, 522)])], [(134.6, 493), (158.2, 493), (158.2, 535.6), (141, 535.6), (141, 590), (123.6, 590), (123.6, 535), (134.6, 522)]); voeglijn(g, (151, 493), (151, 527), 16, .8); voeglijn(g, (124, 535.4), (141, 535.4), 0, .8); g.vlak((111, 589.4, 158, 591), 1, 26)
    l_ = [(177.5, 512), (177.5, 537), *b([(177.5, 537), (181.6, 538), (184, 543), (182, 546.4), (177.5, 547.6)]), *b([(177.5, 552), (180, 555.4), (184, 555), (188, 550.4)]), *b([(189, 549.6), (194, 553), (197.4, 559), (198.4, 564.6)]), *b([(202, 565.7), (205, 563), (209, 562), (213, 563.4), (216, 565.7)])]; profiel(g, [*l_, (239, 565.7), (239, 512)], [(177.2, 512), (177.2, 566), (191, 579.5), (239, 579.5), (239, 512)])
    g.vlak([(255, 522), (267, 508), (282, 515), (268.4, 529.5)], 16, 26); g.vlak([(267, 480.6), (282, 480.6), (282, 514.8), (267.4, 507.6)], 8, 26); g.vlak([(255, 523), (268.4, 530), *b([(268.4, 535), (264.4, 536.8), (262.4, 540.4), (264.4, 543.6), (268, 545)]), *b([(268, 545), (266.6, 551), (262, 555.4), (255, 556.6)])], 10, 26); g.vlak((247, 556, 255.4, 579), 0, 26); g.vlak((247, 578.4, 295, 580), 0, 26)
    profiel(g, [(293, 543), (366, 543), *b([(366, 562), (360, 566), (356.4, 572), (355, 579)]), (346, 579), (346, 589), (326, 608.6), (293, 608.6)], [(293, 543), (366.4, 543), (366.4, 609), (293, 609)])
    # o: het bundelprofiel van fig. 3, boven de lijn het aanzicht met de ring om de schacht
    C = [*b([(726, 649), (734, 643.4), (738, 633), (738, 627)]), *b([(738, 627), (743, 621.4), (752, 618.4), (760.6, 621), (765, 627)]), (765, 630), (773, 630), *b([(773, 630), (775, 623), (780, 617.6)]), (789, 630), (801, 630), (810, 640), (815, 648.6)]; g.vlak([(718, 649), *C, (815, 610), (718, 610)], 0, 26)
    u = lambda y: (y-649)*.9; V = [(x, u(y)) for x, y in C]; w = lambda p: [(692, 0), *V[:p], ]; schacht_ = [(815, -.4), (810.4, -8), (801, -17), (789, -17), (780, -28)]
    i = next(i for i, p in enumerate(C) if abs(p[0]-773) < .1); A = [(692, 0), *V[:i+1]]; staand(g, [*A, (780, -28), (789, -17), (801, -17), (811, -8), (815, -.4), (815, -40), (692, -40)], 571.4, 610); staand(g, [*A, (782, -30), (787, -20), (803, -20), (807, -13), (815, -8), (815, -40), (692, -40)], 527, 571.4)
    [staand(g, [(780.6-d, -30), (788.6-d/2, -15+d), (801.6+d/2, -15+d), (811+d, -6+d), (811+d, -30)], y0, y1) for d, y0, y1 in ((-4, 550.4, 554.4), (-1.6, 554.4, 558), (1, 558, 566.6), (-1.6, 566.6, 569.6), (1, 569.6, 572))]
    # p: diep hol en peerkraal, met de dorpel ernaast
    p_ = [*b([(899, 560), (903, 566.6), (910, 570.6), (918, 572), (927, 575), (932, 582), (933, 588), (930, 594), (925, 598), (918, 599)]), (918, 607), *b([(918, 607), (925, 609.4), (930, 614), (931, 620)]), *b([(931, 620), (926.4, 625), (925, 630), (928, 635), (934, 637), (940, 633)]), *b([(940, 633), (945, 638), (948, 648)])]; o_ = [(1001, 616.4), (990, 616.4), (981, 624), *b([(981, 624), (975, 621.6), (968, 624.4), (965, 630)]), *b([(965, 630), (971, 632), (975, 638.6)]), *b([(975, 638.6), (971, 646), (964, 648), (959, 645), (955, 648)])]
    i = next(i for i, q in enumerate(p_) if abs(q[1]-607) < .1); profiel(g, [(899, 527), *p_, (954, 648), (954, 527)], [(898.6, 527), *p_[:i+1], (922, 608), (927, 613), (918, 622), (918, 634), (899, 648.4), (954, 648.4), (954, 527)]); g.vlak([*o_, (1001, 648)], 8, 26); g.vlak([(954, 527), (1001, 527), (1001, 616), (990, 616), (980.6, 623.6), (975, 621.2), (967.6, 624), (964.6, 630), (970.6, 632.4), (974, 639), (970, 645.6), (964, 647.4), (959, 644.4), (954.8, 647)], 16, 26); [voeglijn(g, (x, y), (1001, y), 8, .8) for x, y in ((981, 624.6), (975, 639))]


def details_2(g):
    b = lambda p, n=4: vloei(p, n); B = lambda p, u, m=BAK: [g.vlak(d, u, 24, m) for d in delen(Polygon(p).buffer(0).buffer(-.35, join_style=2))]
    # q: de vormstenen van fig. 4
    B([(228.5, 1057), (277, 1057), (277, 1089), (254, 1089), *b([(254, 1089), (252, 1082), (248, 1077)]), *b([(248, 1077), (247, 1084), (243, 1088.6), (236, 1089), (230.6, 1086), (228.5, 1080), (231, 1073.6), (236, 1070.6), (240, 1070.5)], 3), *b([(240, 1070.5), (235, 1066.6), (228.5, 1065)])], 8); B([(261, 1089), (277, 1089), (277, 1106), (292, 1106), (292, 1120), (274, 1120), (261, 1106)], 8); B([(245, 1104), (261, 1089), (261, 1120), (245, 1120)], 4); B([(228.5, 1089), (260, 1089), (244.6, 1104), (228.5, 1104)], 0); B([(228.5, 1104), (245, 1104), (245, 1120), (228.5, 1120)], 0); B([(277, 1089), (300, 1089), (300, 1106), (277, 1106)], 4); B([(292, 1106), (311, 1106), (311, 1120), (292, 1120)], 4)
    # r: de stenen van fig. 5
    halve = lambda x, y, r, k: [(x+r*math.sin(math.radians(v))*(1 if k else 0)+(0 if k else r*math.cos(math.radians(v))), y-(r*math.cos(math.radians(v)) if k else r*math.sin(math.radians(v)))) for v in range(0, 181, 20)]
    B([(603, 1047), (661, 1047), (661, 1086), *[(642-39*math.sin(math.radians(v)), 1047+39*math.cos(math.radians(v))) for v in range(0, 91, 10)]], 8); B([(642, 1086), (699, 1086), (699, 1123), *halve(660.5, 1123, 7.5, 0), (642, 1123), *halve(642, 1104, 7.6, 1)[::-1]], 8); B([(680, 1123), (719, 1123), (719, 1161), *halve(699.6, 1161, 7.5, 0), (680, 1161), *halve(680, 1142.6, 7.6, 1)[::-1]], 8); B([(603, 1086), (642, 1086), (603, 1123)], 0); B([(642, 1086), (642, 1123), (603, 1123)], 3); B([(661, 1066), (680, 1066), (680, 1086), (661, 1086)], 4); B([(699, 1104), (719, 1104), (719, 1123), (699, 1123)], 4); g.vlak((719, 1160, 747, 1161.6), 0, 24, MORTEL)
    # s: de stenen van fig. 6
    M_ = lambda x, y: [(x, y-18), *[(x+p, y+q) for p, q in b([(0, -18), (6.4, -17), (8.4, -13), (2.6, -10)], 4)], *[(x+p, y+q) for p, q in b([(2.6, -10), (0, -6), (1.6, -1), (6.4, 0), (10.6, -2)], 3)], *[(x+p, y+q) for p, q in b([(10.6, -2), (13.4, -8), (16.6, -8), (19.4, -4), (19.5, 0)], 3)]]
    B([(917.5, 1063), (956, 1063), (956, 1087), (917.5, 1087)], 6); B([(917.5, 1087), (956, 1087), (956, 1112), *M_(917.5, 1112)[::-1]], 8); B([(943, 1112), (981, 1112), (981, 1137), *M_(943, 1137)[::-1]], 8); B([(917.5, 1112), (943, 1112), (943, 1137), (917.5, 1161.5)], 0); B([(917.5, 1161.5), (943, 1137), (943, 1161.5)], 3); B([(943, 1137), (968.4, 1137), (968.4, 1149), (943, 1149)], 5); B([(943, 1149), (956, 1149), (956, 1161.5), (943, 1161.5)], 5); B([(956, 1149), (968.4, 1149), (968.4, 1161.5), (956, 1161.5)], 5); B([(968.4, 1137), (994, 1137), (994, 1161.5), (980.4, 1161.5), (968.4, 1149)], 8); B([(956, 1100), (968.4, 1100), (968.4, 1112), (956, 1112)], 4); B([(981, 1125), (994, 1125), (994, 1137), (981, 1137)], 4)
    # t: de dagkant van fig. 7 in baksteen op een natuurstenen voet
    for p in ([(298.5, 1329), (324.6, 1329), (324.6, 1343), (298.5, 1343)], [(325.4, 1329), (352, 1329), (354, 1343), (325.4, 1343)], [(298.5, 1343.6), (324.6, 1343.6), (324.6, 1357.6), (298.5, 1357.6)], [(325.4, 1343.6), (354, 1343.6), (355.6, 1357.6), (325.4, 1357.6)], [(298.5, 1358.4), (324.6, 1358.4), (324.6, 1384), (312, 1384), (298.5, 1370)], [(325.4, 1358.4), (338.6, 1358.4), (338.6, 1383.6), (325.4, 1383.6)], [(339.2, 1358.4), (355.6, 1358.4), (360, 1383.6), (339.2, 1383.6)], [(325.4, 1384.4), (351, 1384.4), (351, 1411), (339, 1411), (325.4, 1396.6)], [(351.8, 1384.4), (360.4, 1384.4), (366, 1411), (351.8, 1411)]): B(p, 12)
    g.vlak([(298.5, 1330), (351, 1330), (365, 1410), (340, 1410), (326, 1396), (326, 1384), (312, 1383), (299, 1370)], 11, 0, MORTEL); g.vlak([(298.5, 1370), (366, 1370), (366, 1411), (312, 1411), (298.5, 1398)], 4, 24); g.vlak([(298.5, 1398), (366, 1398), (366, 1424), (306, 1424), (298.5, 1417)], 0, 24); steel(g, [(298.8, 1398), (325, 1384.4)], .5, .5, 4, 1, STAAL); steel(g, [(325, 1384.4), (306, 1423.6)], .8, .8, 4, 1, STAAL)
    # u, v en w: de profielen van fig. 8 en 9
    profiel(g, [(371, 1137), (410.6, 1137), (410.6, 1158), *b([(410.6, 1158), (408, 1166), (401, 1173), (391, 1177)]), (373, 1177)], [(372, 1137), (411.4, 1137), (411.4, 1177), (372, 1177)]); g.vlak((411.8, 1137, 422, 1173), 4, 26); g.vlak((411.8, 1173.6, 422, 1177), 1, 26)
    v_ = [(632.4, 1189), (652, 1191), (676, 1189), (700, 1186), (729.6, 1183), (729.6, 1209), (723, 1212), *b([(723, 1212), (718, 1209.4), (712, 1210), (708, 1214), (708.4, 1219), (710.8, 1224), (710.8, 1227)]), (705, 1230.4), (667, 1230.4), (667, 1216), (632.4, 1211)]; g.vlak(v_, 12, 26); [g.vlak(q, u, 26) for q, u in ((((632.4, 1211), (666.6, 1216.6), (666.6, 1245), (632.4, 1218)), -4), ((667.2, 1230.8, 704.6, 1246), 0), (((705, 1230.8), (710.8, 1227.4), (710.8, 1245), (705, 1248)), 3), ((711.2, 1212.4, 722.8, 1244), -6), (((723.2, 1212.4), (729.6, 1209.4), (729.6, 1245), (723.2, 1244)), 6))]
    g.vlak([(661, 1315), (701, 1315), (706.6, 1349.6), (721.4, 1349.6), (721.4, 1392), *b([(721.4, 1392), (718.4, 1401), (712, 1408), (703, 1411)]), (664, 1411), (676, 1398), (680, 1380), (680, 1352), (677, 1330)], 12, 26)


@blad('053L', 'Deuren en poortdeuren uit de romantische school: negen deuren met bovenlichten, bogen en smeedwerk, en de profielen van hun dagkanten', (16, 6), 1519)
def _(b, H):
    g = Gevel(b, H)
    for f, d in ((fig_1, 1.25), (fig_2, 1.25), (fig_3, 1.25), (fig_4, 1.25), (fig_5, 1.25), (fig_6, 1.25), (fig_7, 1.25), (fig_8, 1.25), (fig_9, 1.25), (details_1, 1), (details_2, 1)): dieper(g, d, lambda: f(g))
