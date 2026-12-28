"""Gugel, plaat IV.66: torenbekroningen. Twaalf torens en torentjes met spitsen, koepels, galerijen en dakkapelletjes, en een rijk
gesneden erker van voren en van opzij.

Elke toren staat om een staande as: `wanden` tekent een zijde en zet hem rondom, `daken` legt leien op alle zijden van een spits, en
`torenkapel` zet dakkapelletjes op de vlakken."""
from i_162_klokketorens import *
from i_12_dakvensters import hals, bal, ruitjes as ruitlood
from i_161_tuinhuis import dakschild
from i_174_dakvensters import achter, dakstuk, vens, latten, drieblad, van_opzij

B_204, N8, KOPER = '238L', math.tan(math.pi/8), 23


# --- Bouwdoos voor torens ---------------------------------------------------------------------
def hoek_n(n, draai=0.): return tuple(draai+360*i/n for i in range(n))


def half_n(n, r): return r*math.tan(math.pi/n)


def lijst_n(g, c, n, r, P, u, mat=HOUT, draai=0.):
    """Een lijst rondom een toren met n zijden op afstand r van de as: P = [(uitsprong, y), ...] van boven naar beneden."""
    romp(g, c, n, [(r+a, y) for a, y in P], mat, draai, u)


def daken(g, c, n, P, b, h, u, vorm='recht', rib=1.2, draai=0., tint=None, mat=LEI):
    """Een spits, helm of koepel met n zijden: P = [(afstand van de zijde tot de as, y), ...] van boven naar beneden, met loden hoekkepers."""
    k = math.tan(math.pi/n); H_ = hoek_n(n, draai); leidak(g, c, [(r, max(r*k, .05), y) for r, y in P], b, h, vorm, mat, H_, u, tint=tint); rib and dakrib(g, c, [(r, r*k, y) for r, y in P], rib, LOOD, [a+180/n for a in H_], u, rib)


def banden(*Y, licht=LEI, donker=ZWART):
    """Donkere banden in een leien dak, tussen de hoogten Y = (van, tot)."""
    return lambda x, y: donker if any(a < y < e for a, e in Y) else licht


def metsel(g, c, n, r, y0, y1, laag, strek, u, mat=BAK, draai=0., gaten=(), hoek=0, dik=0.):
    """Een gemetselde schacht met n zijden; met `hoek` staan er natuurstenen blokken op de hoeken, met `dik` is de schacht hol."""
    k = half_n(n, r); m = max(1, round((y1-y0)/laag)); s = (y1-y0)/m
    if not dik: romp(g, c, n, [(r-1.4, y0), (r-1.4, y1)], MORTEL, draai, u)
    def zijde(h):
        H_ = [box(min(t*k, t*e), y0+s*i, max(t*k, t*e), min(y1, y0+s*(i+2))) for i in range(0, m, 2) for e in (k-hoek*(1 if (i//2) % 2 else .62),) for t in (-1, 1)] if hoek else []
        h.baksteen((-k, y0, k, y1), m, strek, [*gaten, *H_], 0, s*.16, mat, dik or 2); [pl(h, q.buffer(-.25, join_style=2), .3, 2, N) for q in H_]
    wanden(g, c, r, zijde, hoek_n(n, draai), u)


def spil(g, c, u, P, mat=STAAL): hals(g, c, u, P, mat, 2)


def pijl_(g, c, u, y, a, b, h=3.):
    """Een windvaan op hoogte y: een pijlpunt links, een vlag met een zwaluwstaart rechts."""
    plaatje(g, Polygon([(c-a, y), (c-a*.62, y-h), (c-a*.62, y-h*.35), (c+b*.3, y-h*.35), (c+b*.3, y-h), (c+b, y-h*1.4), (c+b*.8, y), (c+b, y+h*1.2), (c+b*.3, y+h), (c+b*.3, y+h*.35), (c-a*.62, y+h*.35), (c-a*.62, y+h)]), 1.2, u, STAAL)


def bloem_(g, c, u, y, r, d=.8, hoeken=VIER, mat=STAAL):
    """Een krans van gesmede krullen om een spil."""
    haak_47(g, c, [(.6, y+r*.7), (r*.35, y+r*.1), (r*.75, y-r*.25), (r, y+r*.1), (r*.85, y+r*.35)], d, d*.6, hoeken, u, mat)


def torenkapel(g, c, u, R, hoeken, w, hw, yn, yg, yv, diep, opening=None, dak=LEI, as_=0., spits=(), mat=HOUT, dicht=1):
    """Dakkapelletjes op een spits: een kastje van 2w breed met het voorvlak op afstand R van de as, een tentdakje van nok yn tot goot yg dat 2hw breed is en naar achteren doorloopt, en een spil."""
    def doe(h):
        gat = [h.vorm(opening)] if opening is not None else []; pl(h, box(-w, yg, w, yv), 0, diep, mat, gat)
        if gat and dicht: pl(h, gat[0].buffer(.3), -3, 1, ZWART)
        romp(h, 0, 4, [(.7, yn), (hw*.36, yn+(yg-yn)*.5), (hw, yg), (hw, yg+1.4), (w, yg+2.4)], dak, u=as_); pl(h, [(-hw, yg+.4), (0, yn+.6), (hw, yg+.4)], as_, diep, dak); spits and hals(h, 0, as_, spits, STAAL, 2)
    wanden(g, c, R, doe, hoeken, u)


def lantaarn(g, c, n, r, y0, y1, u, w, yb, yt, drempel, mat=HOUT, d=3., draai=0., ring=1.):
    """Een open lantaarn: in elke zijde een boogopening van 2w breed, met de geboorte op yb en de top op yt."""
    k = half_n(n, r); gat = poort(-w, w, drempel, yb, yt)
    def zijde(h):
        pl(h, box(-k, y0, k, y1), 0, d, mat, [gat]); ring and pl(h, gat.buffer(ring).intersection(box(-k, y0, k, drempel)), .8, 1.4, mat, [gat])
    wanden(g, c, r, zijde, hoek_n(n, draai), u)


def console_n(g, c, u, hoeken, P, b=3., mat=HOUT):
    """Uitkragende klossen in de staande vlakken door de as: P = [(afstand, y), ...]."""
    straal(g, c, lambda h: pl(h, Polygon(P).buffer(0), b/2, b, mat), hoeken, u)


def bak_(x, y0, y1, b): return box(x-b/2, y0, x+b/2, y1)


# --- Fig. 1 --------------------------------------------------------------------------------------
def fig_1(g):
    c, u, d = 190, -76, -7.5; H8 = hoek_n(8, d); K8 = [a+22.5 for a in H8]
    daken(g, c, 8, [(2.4, 98), (5.8, 158)], 3.4, 5, u, 'schub', .6, d); lijst_n(g, c, 8, 0, [(6, 157), (9, 158.6), (9, 160), (7, 161.6)], u, LOOD, d); daken(g, c, 8, [(7.4, 161), (9.6, 200), (12.4, 240), (15.4, 262), (23, 272), (38.4, 281)], 4.6, 5, u, 'schub', .8, d); spil(g, c, u, [(2.4, 99), (1.6, 94), (.4, 86)])
    lijst_n(g, c, 8, 0, [(38.4, 281), (38.4, 283), (34, 285), (31, 288)], u, HOUT, d); lantaarn(g, c, 8, 29, 287, 314, u, 8.4, 298, 290, 313, d=4, draai=d); wanden(g, c, 29, lambda h: [hals(h, x, .6, [(2.6, 313), (2.6, 310), (1.4, 308), (2.4, 303), (1.4, 298), (2.6, 295), (2.6, 288)], HOUT) for x in (-11.4, 11.4)], H8, u); lijst_n(g, c, 8, 0, [(29, 313), (33.4, 314), (33.4, 317), (31, 318), (34, 320), (31, 322)], u, HOUT, d)
    daken(g, c, 8, [(29, 321), (35, 345), (48, 370), (69, 395), (98, 414)], 7, 6.6, u, 'recht', 1.7, d, banden((349, 356), (366, 371), (399, 407)))
    lijst_n(g, c, 8, 0, [(99, 414), (99, 417), (95, 419), (95, 424), (88, 426), (80, 428)], u, HOUT, d); W, k = 74, 74*N8
    def zijde(h):
        pl(h, box(-k, 426, k, 510), -6, 3); pl(h, box(-k, 426, k, 438), 0, 7)
        for x in (-k+2.6, 0, k-2.6): pl(h, bak_(x, 426, 510, 5.2), 1.6, 8); pl(h, bak_(x, 455, 478, 2.4), 2.6, 1.6)
        for x in (-k/2, k/2):
            vens(h, (x-12, 438, x+12, 482), 2, -.6, d=4); ruitlood(h, (x-10, 440, x+10, 462), 5, 6, -3.4, .7); pl(h, box(x-10, 462, x+10, 464), -.8, 3); pl(h, box(x-10.6, 439, x+10.6, 455).difference(Polygon(vl((x-10, 456), [(x-10, 450), (x-9, 446), (x-5, 442.6), (x, 439.6)], [(x+5, 442.6), (x+9, 446), (x+10, 450)], (x+10, 456)))), .2, 3); pl(h, box(x-12.6, 482, x+12.6, 487), .8, 6); V = box(x-12.6, 487, x+12.6, 507); pl(h, V, -2, 3)
            for s in (-1, 1): pl(h, lat((x+s*12, 487), (x+s*2, 507), 2.6).intersection(V), 0, 3); [pl(h, lat((x+s*12.6, 507), (x+s*(12.6-9*math.cos(w)), 507-9*math.sin(w)), 1.2).intersection(V), -.6, 2) for w in (.25, .7, 1.15, 1.5)]
        pl(h, box(-k, 507, k, 511), 2.4, 9)
    wanden(g, c, W, zijde, H8, u); lijst_n(g, c, 8, W, [(3, 510), (5, 511), (5, 514), (3, 515), (3, 519), (6, 520), (6, 524), (1, 526)], u, HOUT, d); wanden(g, c, W, lambda h: h.tanden(-k-1, k+1, 515, 519.6, 6, 2, 3, .5, HOUT), H8, u)
    console_n(g, c, u, [*H8, *K8], [(56, 526), (78, 526), (78, 529), (72, 531), (66, 540), (56, 543)], 5); metsel(g, c, 8, 62, 524, 584, 8.6, 17, u, N, d)
    for a in (15, 60, 105, 150, -30): haak_47(g, c, [(98, 424), (112, 421), (126, 426), (140, 429)], 3.4, 1.6, (a,), u, HOUT); straal(g, c, lambda h: (bol(h, 141, 428.6, 3, 4.6, draai=95, hoog=3, uit=0, mat=HOUT), bol(h, 109, 415, 2.4, 5, draai=20, hoog=2.4, uit=0, punt=1, mat=HOUT)), (a,), u)
    # het huis ernaast: het grote dak met zijn hoekkeper, en een galerij onder de goot
    A = achter(420, .5, 6); dakstuk(g, Polygon([(100, 188), (107, 188), (164, 308), (150, 420), (60, 420), (70, 320), (86, 230)]), A, 14, 8.6); stok(g, (107, A(188), 188), (164, A(308), 308), 2, mat=LOOD)
    pl(g, box(58, 419, 142, 425), 12, 60); pl(g, box(62, 425, 140, 540), -22, 30); pl(g, box(60, 468, 141, 474), 4, 7); pl(g, box(60, 507, 141, 512), 6, 30); pl(g, box(60, 512, 141, 520), 3, 26); pl(g, box(64, 528, 140, 572), -12, 26, WIT); [balk(g, x-3, x+3, [(-14, 520), (6, 520), (6, 524), (-2, 531), (-14, 534)], HOUT) for x in (66, 84, 102, 120, 136)]
    for x in (64, 101, 137): pl(g, bak_(x, 425, 507, 6), 3, 6); [pl(g, lat((x+s*2, 440), (x+s*13, 426), 3).intersection(box(60, 425, 140, 442)), 2, 4) for s in (-1, 1)]
    for a, e in ((67, 98), (104, 134)): vens(g, (a, 440, e, 468), 2.6, -20, ((a+e)/2,), d=4); vens(g, (a, 476, e, 505), 2.6, -20, ((a+e)/2,), d=4); n = 5; [hals(g, a+(e-a)*(i+.5)/n, 1, [(1.4, 506), (2.2, 498), (1.2, 492), (2, 486), (1.4, 475)], HOUT) for i in range(n)]


# --- Fig. 2 --------------------------------------------------------------------------------------
def fig_2(g):
    c, u = 384, -56; daken(g, c, 8, [(20, 310), (28, 318), (39, 334), (45, 352), (46.4, 370), (48, 385), (54, 397), (65, 408)], 8, 6.6, u, 'ruit', 1.7)
    hals(g, c, u, [(23, 314), (15, 308), (9, 298), (6, 290), (9, 288), (9, 285), (6, 283), (6.6, 276), (5, 270), (8, 267), (9, 262), (7, 257), (3, 253), (2.4, 236), (1.4, 222), (3.6, 218), (1.2, 214), (1, 190), (.4, 146)], LOOD); pijl_(g, c, u, 201, 20, 20, 3.4); bloem_(g, c, u, 189, 6)
    torenkapel(g, c, u, 50, VIER, 8.4, 13.4, 334, 352, 388, 16, poort(-5, 5, 384, 366, 361), LOOD, 1, [(1.8, 336), (1.6, 331), (3.4, 328), (1.4, 325), (1.4, 322), (3.6, 319), (1, 316), (.4, 309)])
    lijst_n(g, c, 8, 0, [(65, 408), (71, 409), (71, 411), (66, 413), (63, 416), (57, 418)], u); W, k = 56, 56*N8
    def rand(h, gaten=()):
        pl(h, box(-k, 418, k, 497), -2, 4, HOUT, gaten); [pl(h, bak_(s*(k-2.4), 418, 497, 4.8), 1.4, 6) for s in (-1, 1)]; pl(h, box(-k, 429, k, 433), .8, 5); pl(h, box(-k, 475, k, 479), .8, 5); pl(h, box(-k, 493, k, 497), .8, 5)
    def raam_(h):
        rand(h, [box(-17, 434.4, 17, 473.6)]); vens(h, (-18.4, 433, 18.4, 475), 2.4, 0, (0,), r=3, d=3.4)
        for x in (-12, 0, 12): pl(h, lat((x-6, 486), (x, 479.6), 1.6).union(lat((x, 479.6), (x+6, 486), 1.6)).union(lat((x+6, 486), (x, 492.6), 1.6)).union(lat((x, 492.6), (x-6, 486), 1.6)).intersection(box(-18.4, 479, 18.4, 493)), -.6, 1.6)
    def schoor(h):
        rand(h); B = box(-18.4, 433, 18.4, 475); [pl(h, box(-18.4, 419+3.6*i, 18.4, 421.6+3.6*i), -1.2, 1) for i in range(3)]; [pl(h, box(-18.4, 434+4.2*i, 18.4, 437+4.2*i), -1.2, 1) for i in range(10)]
        for s in (-1, 1): pl(h, LineString(vloei([(s*17, 433), (s*13, 444), (0, 454), (-s*13, 464), (-s*17, 475)], 5)).buffer(1.7).intersection(B), .6-(s > 0)*.3, 2.6); pl(h, lat((-s*18, 479), (s*18, 493), 1.8).union(lat((-s*18, 489), (s*8, 479), 1.4)).intersection(box(-18.4, 479, 18.4, 493)), -.4-(s > 0)*.2, 1.6)
    wanden(g, c, W, raam_, VIER, u); wanden(g, c, W, schoor, DWARS, u); lijst_n(g, c, 8, W, [(1, 497), (5, 498), (5, 501), (3, 502), (3, 505), (-1, 507)], u); console_n(g, c, u, [a+b for a in hoek_n(8) for b in (-9, 9)], [(46, 506), (60, 506), (60, 509), (55, 512), (51, 518), (46, 519)], 4); lijst_n(g, c, 8, 50, [(-2, 506), (-2, 517), (2, 518), (2, 521), (0, 522)], u, N)
    metsel(g, c, 8, 49, 521, 588, 5, 12, u, BAK, 0., (), 9)


# --- Fig. 3 --------------------------------------------------------------------------------------
def fig_3(g):
    c, u = 556, -50; daken(g, c, 4, [(1.4, 188), (3, 197), (7, 225), (11.4, 257), (16, 264)], 4.6, 4, u, 'ruit', .8); spil(g, c, u, [(2, 196), (1.8, 188), (3.6, 183), (1.8, 180), (3.4, 176), (1.6, 172), (1.4, 165), (6, 161), (5.6, 158), (1.4, 156), (1, 146), (1, 138), (2.8, 134), (.8, 131), (.4, 120)]); pijl_(g, c, u, 144, 16, 24, 3); bloem_(g, c, u, 170, 12, 1.4)
    lijst_n(g, c, 4, 0, [(16.4, 264), (16.4, 266), (13, 268), (11, 271), (13.4, 272), (13.4, 275), (11, 276)], u); lantaarn(g, c, 4, 10.6, 275, 303, u, 5.4, 284, 279, 301, d=2.4); hals(g, c, u, [(2, 303), (1.4, 299), (3.4, 294), (1.4, 290), (1.2, 282)], HOUT); lijst_n(g, c, 4, 0, [(11, 301), (14, 303), (14, 306), (12, 307)], u)
    P = [(11.6, 306), (11.6, 358), (20, 400), (28.5, 440), (36, 475), (40, 489), (47, 500), (58, 507), (66, 510)]; daken(g, c, 4, P, 8, 6.4, u, 'ruit', 1.7); wanden(g, c, 12, lambda h: (pl(h, Polygon([(0, 319), (7, 356), (-7, 356)]), 1.4, 6, HOUT, [Polygon([(0, 330), (4, 352), (-4, 352)])]), pl(h, Polygon([(0, 328), (4.4, 353), (-4.4, 353)]), .6, 2, ZWART), pl(h, box(-8, 356, 8, 358), 3, 8)), u=u)
    torenkapel(g, c, u, 43, VIER, 9, 13.4, 435, 452, 484, 18, poort(-7, 7, 477, 465, 457), LEI, 0, [(2, 438), (1.6, 433), (3, 430), (5.8, 425), (5.8, 422), (1.6, 420), (3.2, 416), (1, 413), (.4, 399)]); wanden(g, c, 43, lambda h: pl(h, box(-11, 477, 11, 480), 2, 8), u=u)
    lijst_n(g, c, 4, 0, [(66, 510), (67, 511), (66, 513), (60, 515), (58, 518), (51, 521)], u); W = 50
    def zijde(h):
        pl(h, box(-W, 520, W, 598), -2.4, 4, WIT)
        for x in (-W+2.6, W-2.6): pl(h, bak_(x, 520, 598, 5.2), 1, 6)
        for x in (-25.4, 25.4): pl(h, bak_(x, 520, 588, 5), .8, 5)
        for x in (-8.4, 8.4): pl(h, bak_(x, 520, 588, 4), .4, 5); hals(h, x, .6, [(2.2, 588), (2.2, 572), (1.6, 566), (2.2, 560)], HOUT)
        for y0, y1, e in ((520, 523, 1.4), (531, 535, 1.2), (568, 572, 1.2), (587, 590, 1.6), (596, 599, 2)): pl(h, box(-W, y0, W, y1), e, 6)
        for x in (-16.9, 0, 16.9): vens(h, (x-6.4, 535, x+6.4, 568), 1.4, 0, d=2.6); pl(h, box(x-6, 591, x+6, 595.6), -1, 2, ZWART)
        for s in (-1, 1): pl(h, LineString(vloei([(s*46, 536), (s*44, 547), (s*34, 556), (s*29, 568)], 5)).buffer(2, cap_style=2).intersection(box(-W, 535, W, 568)), 0, 4)
        for x in (-38, 38): pl(h, box(x-9, 591, x+9, 595.6), -1, 2, ZWART)
    wanden(g, c, W, zijde, u=u); console_n(g, c, u, [a+b for a in VIER for b in (-41, -27, 27, 41)], [(62, 519), (75, 519), (75, 522), (69, 527), (65, 536), (62, 540)], 3.4); lijst_n(g, c, 4, 50, [(-7, 598), (-7, 600), (-4, 601), (-4, 603), (-6, 604)], u, N); metsel(g, c, 4, 43.6, 603, 632, 5, 13, u, BAK, 0., (), 14)


# --- Fig. 4 --------------------------------------------------------------------------------------
def fig_4(g):
    c, u = 708, -50; daken(g, c, 4, [(1.4, 254), (4, 280), (12, 345), (24, 356)], 4.6, 4.6, u, 'recht', .8); spil(g, c, u, [(2.4, 258), (2.4, 254), (4, 250), (2, 247), (5, 243), (4.6, 240), (1.6, 238), (1.2, 232), (1, 218), (1, 196), (3.4, 191), (3.4, 188), (1, 186), (.9, 170), (2.4, 166), (.9, 163), (.4, 139)]); lijst_n(g, c, 4, 0, [(5.6, 282), (6, 284), (5, 286)], u, LOOD)
    plaatje(g, Polygon(vl((692, 204), (698, 205), (700, 203), (724, 204), [(728, 204), (731, 202), (730, 198), (733, 199), (734, 203)], [(731, 208), (724, 209)], (722, 215), (718, 212), (699, 212), (697, 208), (692, 208))).buffer(0), 1.4, u, STAAL); bloem_(g, c, u, 238, 13, 1.2)
    lijst_n(g, c, 4, 0, [(24, 356), (24, 358), (18, 361), (15, 364)], u); lantaarn(g, c, 4, 14, 362, 392, u, 7.4, 372, 365, 387, d=3); wanden(g, c, 14, lambda h: [pl(h, bak_(s*11.4, 370, 374, 5), 1.6, 3) for s in (-1, 1)], u=u); lijst_n(g, c, 4, 0, [(15, 389), (19, 391), (19, 395), (15, 397)], u)
    daken(g, c, 4, [(14, 396), (15.4, 408), (22, 419), (36, 433), (49, 446), (54, 457), (53, 470), (48, 483), (43, 494), (50, 501), (62, 508)], 8.4, 6.4, u, 'ruit', 1.5)
    torenkapel(g, c, u, 53, VIER, 7, 11, 436, 456, 478, 14, box(-3.4, 460, 3.4, 471), LEI, 2, [(2.6, 440), (2, 430), (1.4, 420), (3, 416), (1, 413), (.4, 405)])
    lijst_n(g, c, 4, 0, [(62, 508), (62, 511), (58, 513), (56, 517), (53, 519), (50, 522)], u); boog = poort(-19, 19, 588, 562, 543); W = 50
    wanden(g, c, W, lambda h: (h.baksteen((-W, 521, W, 588), 15, 9.4, [poort(-28, 28, 588, 562, 534)], 0, .7, BAK, 9), h.boogstenen(0, 562, 19, 28, 13, .8, 180, 0, .8, N, 10), [h.blokken((min(s*19, s*28), 562, max(s*19, s*28), 588), 4, 20, (), .8, .8, N, 10) for s in (-1, 1)]), u=u); kern4(g, c, 41, 521, 524, u, MORTEL)


# --- Fig. 5: een torenvormige erker voor een muur ------------------------------------------------
def toren_5(g, muur=0):
    c, a = 860.5, 4; F = [(2.6, 16, 170), (10, 24, 215), (20, 32.5, 280), (27, 38, 310), (33, 43, 335), (41, 51, 345), (51, 65.4, 351)]; Z = [(h_, d, y) for d, h_, y in F]
    for P, H_ in ((F, (0, 180)), (Z, (90, 270))): leidak(g, c, P, 11, 9, 'ruit', LEI, H_, a)
    for s in (-1, 1):
        for t in (-1, 1): [stok(g, (c+s*w0, a+t*d0, y0), (c+s*w1, a+t*d1, y1), 1.6, mat=LOOD) for (d0, w0, y0), (d1, w1, y1) in zip(F, F[1:])]
        spil(g, c+s*14.7, a, [(4, 174), (2.6, 160), (2, 152), (3.6, 149), (2, 146), (3.6, 142), (3, 139), (1.4, 137), (3.8, 134), (1.2, 130), (2.8, 126), (.9, 123), (.4, 100)])
    pl(g, Polygon(vl((c-16.4, 184), [(c-15, 160), (c-13, 163), (c-8, 164.4)], [(c+8, 164.4), (c+13, 163), (c+15, 160)], (c+16.4, 184), [(c+15, 179), (c+8, 176), (c, 175)], [(c-8, 176), (c-15, 179)])).buffer(0), a+3.4, 6.8, LOOD)
    # kapelletjes: een driehoekige voor, twee kastjes opzij
    k = lambda h, hw, y0, y1: (pl(h, Polygon([(0, y0), (hw, y1), (-hw, y1)]), 2, 14, HOUT, [Polygon([(0, y0+9), (hw-5, y1-2), (-hw+5, y1-2)])]), pl(h, Polygon([(0, y0+7), (hw-4, y1-1), (-hw+4, y1-1)]), -3, 1, ZWART), pl(h, box(-hw+1.4, y1+1, hw-1.4, y1+10), 1, 12), [pl(h, box(-hw+3, y1+2.4+2.6*i, hw-3, y1+4+2.6*i), 1.8, 1) for i in range(3)], pl(h, box(-hw, y1-.6, hw, y1+1.4), 3, 13), spil(h, 0, 0, [(1.4, y0+4), (1.2, y0-8), (3, y0-14), (1, y0-20), (.4, y0-36)]))
    wanden(g, c, 26, lambda h: k(h, 15.4, 281, 308), (0,), a); wanden(g, c, 42, lambda h: k(h, 12, 278, 308), (90, 270), a)
    v = box(-47, -36, 47, 0); L = lambda P, w=v, m=HOUT: ringlijst(g, w, P, m, 6, c); L([(18, 351), (19, 352), (18, 355), (9, 357), (6, 360)]); vloer_47(g, box(-60, -50, 60, 0), 352, 355, c, HOUT); L([(1, 359), (1, 363), (0, 363.4), (0, 372), (2, 373), (3, 376), (3, 380), (0, 381)])
    pl(g, golfrand((c-56, 356), (c+56, 356), 2.4, 5.4, 2), 47, 2); pl(g, box(c-35, 364.4, c+35, 371), 36.6, 1, WIT); pl(g, golfrand((c-37, 380), (c+37, 380), 2.4, 5.2, 2.6), 33, 2)
    for s in (-1, 1):
        x = c+s*42.6; balk(g, x-3, x+3, [(36, 356), (50, 356), (50, 359), (44, 363), (39, 374), (36, 378)], HOUT); hals(g, x, 31, [(4.4, 467), (4.4, 463), (2.4, 460), (3.6, 456), (2.8, 440), (3.8, 432), (5, 428), (5, 424), (3, 421), (4.6, 413), (5, 407), (3, 404), (4.4, 396), (4.4, 381)], HOUT)
        pl(g, box(x-5, 381, x+5, 467), 6, 6); balk(g, x-4, x+4, [(6, 380), (12, 380), (12, 384), (6, 392)], HOUT); bol(g, x-s*8, 389, 3, 3, hoog=2, uit=6, mat=HOUT)
    # borstwering en vloer, breder dan de erker
    r = box(-82, -36, 82, 0); L([(1, 467), (4, 468), (4, 471), (0, 473)], r); vloer_47(g, box(-80, -34, 80, -28), 499, 502, c, HOUT)
    for x in (-79, -56.6, -43, 43, 56.6, 79): pl(g, bak_(c+x, 471, 502, 7), 36, 7)
    for a0, e, n in ((-39.4, 39.4, 6), (-53, -46.6, 1), (46.6, 53, 1), (-75.4, -60.2, 2), (60.2, 75.4, 2)): [hals(g, c+a0+(e-a0)*(i+.5)/n, 32, [(4, 500), (4, 497), (2, 494), (4.4, 487), (2.4, 481), (4, 477), (4, 472)], HOUT) for i in range(n)]
    for s in (-1, 1): zet_om(g, (0, -s, 0, c+s*82, s, 0, 0, 0, 0, 0, 1, 0), lambda h: (pl(h, box(-36 if s > 0 else 29, 471, -29 if s > 0 else 36, 502), 0, 7), [hals(h, -s*x, -4, [(4, 500), (4, 497), (2, 494), (4.4, 487), (2.4, 481), (4, 477), (4, 472)], HOUT) for x in (10, 21)]))
    L([(1, 500), (1, 508), (3, 509), (5, 511), (5, 514), (3, 516), (1, 520)], r); vloer_47(g, r, 501, 519, c, HOUT); w = box(-47, -26, 47, 0); vloer_47(g, w, 519, 544, c, HOUT); L([(1, 537), (4, 539), (4, 541), (1, 544)], w); pl(g, box(c-36, 523, c+36, 535.4), 26.6, 1, WIT); [balk(g, c+x-5, c+x+5, [(0, 519), (35, 519), (35, 524), (30, 528), (26, 540), (0, 546)], HOUT) for x in (-70, -42, 42, 70)]
    deur_ = box(c-37, 385, c+37, 502); g.baksteen((c-82, 383, c+82, 592), 40, 13, [deur_, *[box(c+s*82-(17 if (i//2) % 2 else 10)*(s > 0), 383+5.225*i, c+s*82+(17 if (i//2) % 2 else 10)*(s < 0), 383+5.225*(i+2)) for s in (-1, 1) for i in range(0, 40, 2)]], 0, .8, BAK, 18)
    for s in (-1, 1): [pl(g, box(c+s*82-(17 if (i//2) % 2 else 10)*(s > 0), 383+5.225*i, c+s*82+(17 if (i//2) % 2 else 10)*(s < 0), 383+5.225*(i+2)).buffer(-.3, join_style=2), .4, 18, N) for i in range(0, 40, 2)]
    vens(g, deur_.bounds, 4, -10, (c,), (412,), 3, 5)
    if muur:
        A = achter(383, .82, -4); dakstuk(g, box(c-82, 280, c+82, 345), A, 13, 9); vloer_47(g, box(-82, 0, 82, 16), 341, 384, c, WIT); vloer_47(g, box(-78, 18, 78, 46), 508, 520, c, HOUT)


def fig_5a(g): toren_5(g)
def fig_5b(g): van_opzij(g, 1000, 860.5, lambda h: toren_5(h, 1))


# --- Fig. 6 --------------------------------------------------------------------------------------
def fig_6(g):
    c, u = 194, -64; spil(g, c, u, [(4.6, 682), (2.4, 636), (1.6, 630), (3.4, 627), (3.4, 623), (1.4, 620), (1.2, 600), (1, 586), (2, 582), (.8, 579), (.4, 562)], LOOD); bloem_(g, c, u, 625, 7, 1.2); bloem_(g, c, u, 612, 7, .8); bloem_(g, c, u, 603, 6.4, .8)
    daken(g, c, 4, [(4.4, 680), (24, 798), (41, 812)], 5.6, 4.8, u, 'ruit', 1.8); torenkapel(g, c, u, 21, VIER, 5, 8.4, 766, 777, 790, 8, box(-2.6, 780, 2.6, 787), LOOD, 3, [(1.4, 768), (1.2, 765), (3.6, 762), (1, 759), (.4, 751)])
    lijst_n(g, c, 4, 0, [(41, 812), (42, 813), (40, 816), (37, 818), (34, 821)], u); W = 33
    wanden(g, c, W, lambda h: (pl(h, box(-W, 820, W, 860), 0, 5, HOUT, [Polygon(vl((-23, 858), (-23, 842), [(-23, 842), (-20, 834), (-14, 830), (-10, 824)], [(10, 824), (14, 830), (20, 834), (23, 842)], (23, 858)))]), [pl(h, bak_(s*28, 823, 858, 3), .8, 1.4) for s in (-1, 1)]), u=u); kern4(g, c, 32, 858, 862, u)
    hals(g, c, u, [(1.6, 850), (1.8, 847), (11.4, 845), (11.4, 843.4), (8.6, 840), (6.4, 833), (5, 828), (2, 826), (2, 820)], KOPER); [stok(g, (c-31, u, 822), (c+31, u, 822), 1.6, mat=HOUT)]
    lijst_n(g, c, 4, 0, [(33, 859), (36.6, 861), (36.6, 864), (34, 866), (34, 868), (31, 870)], u); daken(g, c, 4, [(31, 869), (62, 945), (79, 957), (86, 963)], 9.4, 7.4, u, 'ruit', 2)
    lijst_n(g, c, 4, 0, [(86, 963), (88, 964), (88, 967), (82, 969), (66, 971)], u)
    for a in DWARS: haak_47(g, c, [(118, 964), (128, 962), (136, 966), (143, 964)], 3.4, 1.8, (a,), u, HOUT); straal(g, c, lambda h: [bol(h, x, y, 2, 4.4, draai=w, hoog=2.4, uit=0, punt=1, mat=HOUT) for x, y, w in ((144, 961, 40), (145, 967, 110), (133, 958, -20))], (a,), u)
    W = 64
    def zijde(h):
        pl(h, box(-W, 969, W, 1057), -2, 5, HOUT); [pl(h, box(-W, 971+4.6*i, W, 974+4.6*i), -1.4, 1) for i in range(18)]
        for s in (-1, 1):
            pl(h, bak_(s*(W-4), 969, 1057, 8), 1, 7); pl(h, bak_(s*(W-13), 969, 1057, 3), .4, 5); pl(h, lat((s*56, 984), (s*27, 1056), 6).intersection(box(-W, 971, W, 1056)), .6, 5); pl(h, LineString(vloei([(s*24, 976), (s*31, 988), (s*41, 994), (s*47, 1006)], 5)).buffer(2.4).intersection(box(-W, 971, W, 1056)), .2, 4); pl(h, LineString(vloei([(s*46, 1036), (s*48, 1046), (s*56, 1054)], 5)).buffer(2).intersection(box(-W, 971, W, 1056)), .2, 4)
            pl(h, bak_(s*22, 971, 1056, 5), 7, 10); balk(h, s*(W-4)-3, s*(W-4)+3, [(0, 970), (20, 970), (20, 973), (13, 977), (6, 990), (0, 1000)], HOUT); balk(h, s*22-2.6, s*22+2.6, [(6, 970), (18, 970), (18, 973), (10, 980), (6, 990)], HOUT)
        pl(h, box(-W, 969, W, 973), 1.4, 7); pl(h, box(-W, 1031, W, 1036), .9, 5); pl(h, box(-19.6, 973, 19.6, 1056), 4, 8); pl(h, box(-24.6, 1031, 24.6, 1036), 8, 11); pl(h, box(-24.6, 969, 24.6, 975), 8, 11)
        for x in (-9.8, 9.8): vens(h, (x-9.4, 975, x+9.4, 1031), 2, 6.4, d=3); ruitlood(h, (x-7.4, 977, x+7.4, 1029), 7.4, 10, 4.4, .8); pl(h, box(x-7.4, 996, x+7.4, 998.4), 5.6, 2); pl(h, LineString([(x-9, 1036), (x, 1046), (x+9, 1036)]).buffer(1.4).union(LineString([(x-9, 1056), (x, 1046), (x+9, 1056)]).buffer(1.4)).intersection(box(x-9.4, 1036, x+9.4, 1056)), 5, 2)
    wanden(g, c, W, zijde, u=u); lijst_n(g, c, 4, W, [(0, 1056), (6, 1057), (6, 1062), (4, 1063), (4, 1068), (6, 1069), (2, 1071)], u); wanden(g, c, W, lambda h: h.tanden(-68, 68, 1063.4, 1068, 24, 3, 2.4, .5, HOUT), u=u)
    kern4(g, c, 57, 1070, 1081, u); wanden(g, c, 57, lambda h: [balk(h, x-3, x+3, [(0, 1070), (11, 1070), (11, 1074), (6, 1077), (0, 1080)], HOUT) for x in (-52, -22, 22, 52)], u=u); lijst_n(g, c, 4, 56, [(1, 1080), (3, 1081), (3, 1084), (0, 1085)], u, N); metsel(g, c, 4, 55.4, 1084, 1118, 4.6, 12, u)


# --- Fig. 7: een gesneden erker, van voren en van opzij ---------------------------------------------
def honing(g, V, b, h, u):
    """Glas in lood met langwerpige zeskanten."""
    x0, y0, x1, y1 = V; n = max(1, round((x1-x0)/b)); m = max(1, round((y1-y0)/h)); b, h = (x1-x0)/n, (y1-y0)/m; Q = [Polygon([(x+b*.5, y-h*.24), (x+b*.5, y+h*.24), (x+b*.16, y+h*.5), (x-b*.16, y+h*.5), (x-b*.5, y+h*.24), (x-b*.5, y-h*.24), (x-b*.16, y-h*.5), (x+b*.16, y-h*.5)]) for i in range(n) for j in range(m) for x, y in [(x0+b*(i+.5), y0+h*(j+.5))]]
    for q in Q:
        for d in delen(q.intersection(box(*V)).buffer(-.05).difference(q.buffer(-.7))): g.vlak(d, u, 1-u, LOOD, klein=.05)


def reliek(g, naam, veld, dx, u, vak=None, d=1.8, spiegel=0, dy=0.):
    """Snijwerk van de plaat: de lichte vormen tussen de getekende lijnen, als reliëf op u; `dx` schuift het stuk op zijn plaats en `spiegel` keert het om."""
    q = (vak or box(*veld)).difference(unary_union(lijnwerk(B_204, naam, veld, klein=.9, steun=.12))).buffer(-.12); f = (lambda x: dx-x) if spiegel else (lambda x: x+dx)
    for v in delen(q):
        if v.area > 1.6: v = v.simplify(.15); pl(g, Polygon([(f(x), y+dy) for x, y in v.exterior.coords], [[(f(x), y+dy) for x, y in r.coords] for r in v.interiors]).buffer(0), u, d, klein=.8)


def schild_(h, x, y, r):
    """Een gesneden wapenschild met een dwarsbalk in een ronde lijst."""
    s = r*.64; pl(h, Point(x, y).buffer(r, 20), -1.4, 2, NOTEN); pl(h, Polygon(vl((x-s, y-s), [(x-s*.5, y-s*1.12), (x, y-s*.9)], [(x+s*.5, y-s*1.12), (x+s, y-s)], [(x+s*1.02, y+s*.3), (x+s*.6, y+s*.95), (x, y+s*1.25)], [(x-s*.6, y+s*.95), (x-s*1.02, y+s*.3)])).buffer(0), .2, 2, KOPS); pl(h, box(x-s*.86, y-s*.1, x+s*.86, y+s*.14), .8, 1.2, NOTEN)


def stijl_7(h, x, b, u, naam):
    """Een gesneden stijl: een kop met lofwerk, een hermbeeld als voluut, een kapiteel, een taps toelopende schacht met groeven en een voet."""
    for y0, y1, e, w in ((810, 820, 2, 1), (820, 846, 0, 0), (846, 850, 3, 2), (850, 878, 0, -1), (878, 881, 3, 2), (881, 889, 1.4, 1), (889, 892, 3, 2), (968, 972, 2, .6), (972, 978, 3.4, 1.6)): pl(h, bak_(x, y0, y1, b+2*w), u+e, 6+e)
    pl(h, Polygon([(x-b*.46, 892), (x+b*.46, 892), (x+b*.34, 968), (x-b*.34, 968)]), u, 6); n = 4 if b > 19 else 3; [pl(h, Polygon([(x+b*.8*t-.9, 899), (x+b*.8*t+.9, 899), (x+b*.6*t+.7, 965), (x+b*.6*t-.7, 965)]), u+.8, 1) for t in ((i+.5)/n-.5 for i in range(n))]
    [bol(h, x+a*b*.12, 835, 2.2, 6, draai=a*28, hoog=2.6, uit=u, punt=1, mat=HOUT) for a in (-2, -1, 0, 1, 2)]; bol(h, x, 826, b*.2, 2.6, hoog=2.4, uit=u, mat=HOUT); bol(h, x, 856, 3.4, 4, hoog=4, uit=u, mat=HOUT); [bol(h, x+a*3, 868, 2.4, 8, draai=a*14, hoog=3, uit=u, punt=1, mat=HOUT) for a in (-1.4, 0, 1.4)]; [pl(h, bak_(x+b*(i+.5)/6-b/2, 882, 888.4, b*.09), u+2, 1.2) for i in range(6)]
    pl(h, bak_(x, 988, 1030, b), u, 6); reliek(h, naam, (x+671-9 if naam == 'stijl_m' else 557, 989, x+671+9 if naam == 'stijl_m' else 577, 1029), -671 if naam == 'stijl_m' else x-567, u+1.4, d=1.6); pl(h, bak_(x, 1038, 1050, b), u+1, 6); [pl(h, bak_(x+b*(i+.5)/5-b/2, 1040, 1048.6, b*.1), u+1.8, 1) for i in range(5)]


def ramen_7(h, X, u, d=5.):
    """Een rij ramen tussen de stijlen: boven- en onderlichten met een kalf ertussen."""
    for a, e in X:
        for y0, y1 in ((820, 860), (870, 976)): vens(h, (a, y0, e, y1), 2.6, u, d=d-1); honing(h, (a+2.6, y0+2.6, e-2.6, y1-2.6), 9, 10.4, u-1.6)


def erker_7(g):
    c, R = 671, 115; F = [(.4, 54.6, 667), (10, 54.6, 680), (25, 55, 697), (40, 60, 706), (62, 68, 712), (80, 84, 721), (92, 93, 735), (103, 101, 754), (115, 113, 766), (130, 130, 777), (138, 139, 781)]
    for (d0, w0, y0), (d1, w1, y1) in zip(F, F[1:]):
        dakschild(g, [(c-w0, d0, y0), (c+w0, d0, y0), (c+w1, d1, y1), (c-w1, d1, y1)], 9.4, 8.4, LEI, 'rond', 2, buiten=(0, 1))
        for s in (-1, 1): dakschild(g, [(c+s*w0, 0, y0), (c+s*w0, d0, y0), (c+s*w1, d1, y1), (c+s*w1, 0, y1)], 9.4, 8.4, LEI, 'rond', 2, buiten=(s, 0)); stok(g, (c+s*w0, d0, y0), (c+s*w1, d1, y1), 1.2, mat=LOOD)
    pl(g, Polygon([(c-w, y) for d, w, y in F]+[(c+w, y) for d, w, y in F[::-1]]), 1.6, 1.4)
    v = box(-R, -R, R, 0); L = lambda P: ringlijst(g, v, P, HOUT, 8, c)
    for y0, y1, w in ((781, 811, R-2), (1031, 1061, R-1)): vloer_47(g, box(-w, -w, w, 0), y0, y1, c, HOUT)
    L([(24, 780), (24, 783), (22, 784), (20, 787), (16, 789), (14, 791), (4, 792), (2, 794)]); L([(2, 807), (4, 808), (4, 811), (1, 812), (1, 816), (3, 817), (3, 820), (-1, 821)]); L([(1, 974), (10, 976), (10, 979), (6, 980), (6, 984), (2, 986), (1, 989)]); L([(1, 1029), (7, 1031), (7, 1034), (4, 1035), (4, 1038), (0, 1039)]); L([(0, 1050), (4, 1051), (4, 1054), (2, 1055), (5, 1057), (5, 1060), (0, 1061)])
    # voorkant: drie gesneden stijlen, twee kralenstijlen en vier ramen; daaronder panelen met een schild
    def voor(h):
        for x in (-104, 1, 104): stijl_7(h, x, 21 if x != 1 else 17, 0, 'stijl_m' if x == 1 else 'stijl_h'); balk(h, x-9, x+9, [(0, 791), (15, 791), (15, 795), (8, 799), (3, 807), (0, 808)], HOUT); bol(h, x, 799, 3.4, 5, hoog=3, uit=8, mat=HOUT)
        for x in (-51, 51):
            pl(h, bak_(x, 820, 976, 11), -1, 6); [bol(h, x, 826+9.2*i, 2.8, 3.4, hoog=2.6, uit=-1, mat=HOUT) for i in range(17)]; balk(h, x-5, x+5, [(0, 791), (13, 791), (13, 795), (6, 799), (3, 807), (0, 808)], HOUT)
        ramen_7(h, ((-93, -57), (-45, -8), (10, 45), (57, 93)), -2); [pl(h, box(a, 860, e, 870), -.4, 6) for a, e in ((-93, -8), (10, 93))]
        for a, naam in ((-51, 'veld_l'), (51, 'veld_r')):
            V = (581, 989, 661, 1029) if a < 0 else (682, 989, 762, 1029); pl(h, box(V[0]-671, 988, V[2]-671, 1030), -2, 4); m = 620 if a < 0 else 722; reliek(h, naam, V, -671, -.2, box(*V).difference(Point(m, 1005).buffer(16)), 1.8); kring(h, m-671, 1005, 16, 11.6, -2, 3.4); schild_(h, m-671, 1005, 11.8)
        [bol(h, x, 800, 2, 5.4, draai=70*s, hoog=2, uit=-2, punt=1, mat=HOUT) for x in (-80, -68, -34, -22, 22, 34, 68, 80) for s in (-1, 1)]
    wanden(g, c, R, voor, (0,)); pl(g, box(c-R+1, 780, c+R-1, 1060), 2, 2)
    # opzij: de helft tussen de muur en de hoek
    def opzij(h, s):
        x_ = lambda t: s*t
        for t, b in ((9.4, 17), (104, 21)): stijl_7(h, x_(t), b, 0, 'stijl_h'); balk(h, x_(t)-8, x_(t)+8, [(0, 791), (15, 791), (15, 795), (8, 799), (3, 807), (0, 808)], HOUT)
        ramen_7(h, [tuple(sorted((x_(a), x_(e)))) for a, e in ((19, 53), (59, 92))], -2); pl(h, bak_(x_(56), 820, 976, 6.6), -1, 6); pl(h, box(*sorted((x_(18), x_(93)))[:1], 860, sorted((x_(18), x_(93)))[1], 870), -.4, 6)
        V = (347, 989, 413, 1029); pl(h, box(min(x_(19), x_(92)), 988, max(x_(19), x_(92)), 1030), -2, 4); reliek(h, 'veld_z', V, 325 if s < 0 else -325, -.2, box(*V).difference(Point(380, 1006).buffer(17)), 1.8, s < 0); kring(h, x_(55), 1006, 17, 12.4, -2, 3.4); schild_(h, x_(55), 1006, 12.6)
    wanden(g, c, R, lambda h: opzij(h, -1), (90,)); wanden(g, c, R, lambda h: opzij(h, 1), (270,))
    # de kraagstukken onder de hoeken, tegen de muur uitlopend, en een hanger in het midden
    K = Polygon(vl((325, 1061), (440, 1061), [(440, 1066), (436, 1074), (430, 1080), (424, 1085), (416, 1082)], [(408, 1088), (398, 1089), (388, 1085), (378, 1082), (370, 1082)], [(375, 1090), (374, 1100), (369, 1110), (362, 1113), (354, 1114)], [(352, 1124), (346, 1134), (340, 1144)], [(341, 1156), (336, 1170), (333, 1182), (326, 1191)], (325, 1191))).buffer(0)
    for s in (-1, 1):
        x = c+s*102
        for t in (-1, 1): zet_om(g, (0, -t, 0, x+t*9, t, 0, 0, 0, 0, 0, 1, 0), lambda h: (pl(h, Polygon([(-t*(a-325), y) for a, y in K.exterior.coords]).buffer(0), -1.4, 7.4), reliek(h, 'kraag', (326, 1062, 441, 1190), 325 if t > 0 else -325, 0, K.buffer(-.4), 1.8, t > 0)))
        for y, w, t in ((1068, 7, 111), (1092, 6, 46), (1118, 6, 24), (1140, 5, 14), (1162, 5, 11), (1180, 4, 6)): bol(g, x, y, w, w*1.6, hoog=5, uit=t, punt=-1, mat=HOUT); [bol(g, x+a*5.4, y+3, 2.4, 7, draai=a*20, hoog=4, uit=t-1, punt=1, mat=HOUT) for a in (-1, 1)]
    pl(g, bak_(c+1, 1060, 1078, 16), R-2, 14); hals(g, c+1, R-9, [(3, 1101), (7, 1098), (8, 1094), (8, 1090), (5, 1087), (7, 1080), (7, 1077)], HOUT); [bol(g, c+1+a*4, 1069, 2.2, 6, draai=a*24, hoog=2.6, uit=R-2, punt=1, mat=HOUT) for a in (-1, 0, 1)]; pl(g, box(c-92, 1060, c+92, 1068), R-8, 10); pl(g, box(c-92, 1068, c+92, 1075), R-14, 10)


def fig_7a(g): erker_7(g)
def fig_7b(g): zet_om(g, (0, -1, 0, 325, 1, 0, 0, -671, 0, 0, 1, 0), erker_7)


# --- Fig. 8 --------------------------------------------------------------------------------------
def fig_8(g):
    c, u = 920.5, -62; spil(g, c, u, [(4, 742), (6.4, 738), (5.4, 735), (2.4, 732), (4.4, 727), (2, 723), (3, 719), (1.4, 716), (5, 712), (7, 708), (5, 704), (1.4, 701), (1, 690), (1, 674), (2.4, 670), (1, 667), (.4, 640)]); pijl_(g, c, u, 681, 12, 25, 4); bloem_(g, c, u, 663, 9, 1.2)
    daken(g, c, 8, [(3, 738), (11, 747), (17, 759), (20, 772), (21.4, 779), (27, 784), (38, 787)], 5, 5, u, 'schub', 1); lijst_n(g, c, 8, 0, [(38, 787), (38, 790), (32, 791), (28, 792), (20, 797)], u); lantaarn(g, c, 4, 18.6, 792, 846, u, 11, 810, 798.6, 838, d=4)
    wanden(g, c, 18.6, lambda h: [(pl(h, bak_(s*15.4, 797, 842, 3), .8, 1.4), balk(h, s*15.4-1.6, s*15.4+1.6, [(0, 792), (14, 792), (14, 794), (6, 798), (0, 806)], HOUT)) for s in (-1, 1)], u=u); kern4(g, c, 18, 838, 846, u); lijst_n(g, c, 4, 0, [(18.6, 845), (31, 848), (31, 850), (26, 853), (22, 857), (22, 861)], u)
    daken(g, c, 4, [(23, 861), (53, 985)], 9, 8, u, 'ruit', 1.6)
    # vier dakarmen met een klok in elke topgevel
    R = 62; L = [(0, 942), (41, 985)]
    def arm(h):
        for s in (-1, 1): dakschild(h, [(0, 21, 942), (s*41, 21, 985), (s*41, -10, 985), (0, -40, 942)], 8, 7); pl(h, lat((0, 942.4), (s*41, 985.4), 1.8), 21.4, 2, LOOD)
        spil(h, 0, 18, [(2.4, 944), (3, 934), (2, 926), (3, 916), (2, 911), (.6, 908)], HOUT); pl(h, strook_dak(0, L, 2.4, 8), 20, 4); [balk(h, s*30-2, s*30+2, [(0, 976), (19, 976), (19, 980), (0, 992)], HOUT) for s in (-1, 1)]
        V = onder_dak(0, L, 7).intersection(box(-46, 0, 46, 1032)).union(box(-46, 988, 46, 1032)).buffer(0); W_ = V.difference(Point(0, 994).buffer(17.6)); pl(h, V, -2.6, 8, MORTEL, [Point(0, 994).buffer(14)]); h.baksteen((-46, 946, 46, 1032), 19, 10, (), -1.6, .7, BAK, 3, W_.buffer(-.2)); h.boogstenen(0, 994, 11.4, 17.4, 22, 0, 180, -180, .7, N, 6); pl(h, Point(0, 994).buffer(12, 20), -3, 2, WIT); wijzer(h, 0, 994, 0, 9, .8, -2.4); wijzer(h, 0, 994, 240, 6.4, .8, -1.6)
        hout_ = [bak_(s*43.6, 985, 1032, 5) for s in (-1, 1)]+[bak_(s*21.4, 966, 1032, 4.4) for s in (-1, 1)]+[box(-46, 1009, 46, 1014), box(-22, 968, 22, 972)]+[lat((s*22, 1010), (s*46, 984), 3.6) for s in (-1, 1)]+[lat((s*24, 984), (s*44, 1010), 3.6) for s in (-1, 1)]+[box(-1.8, 948, 1.8, 968)]; vol = Polygon()
        for q in hout_: q = q.intersection(V); [pl(h, d, 0, 4) for d in delen(q.difference(vol))]; vol = vol.union(q)
        for x in (-12, -4, 4, 12): pl(h, bak_(x, 1014, 1030, 2.4), 0, 4)
        for x in (-8, 0, 8): pl(h, poort(x-2.6, x+2.6, 1030, 1019), -1.2, 2, ZWART)
        pl(h, box(-48, 1030, 48, 1037), 3, 14)
    wanden(g, c, R, arm, u=u); kern4(g, c, 53, 985, 1044, u, WIT); hoeken4(g, c, 54, 6, 985, 1040, u); lijst_n(g, c, 4, 53, [(1, 1036), (3, 1037), (3, 1041), (0, 1043)], u); console_n(g, c, u, [a+b for a in VIER for b in (-22, 22)], [(50, 1036), (66, 1036), (66, 1040), (60, 1043), (57, 1052), (50, 1054)], 6)
    lijst_n(g, c, 4, 52.6, [(0, 1043), (0, 1052), (3, 1053), (3, 1057), (0, 1059)], u, N); gat = poort(-8.4, 8.4, 1108, 1084, 1078); metsel(g, c, 4, 52.4, 1058, 1112, 5, 13, u, BAK, 0., [gat.buffer(6).intersection(box(-20, 1060, 20, 1090)).union(gat)]); wanden(g, c, 52.4, lambda h: (h.boogstenen(0, 1088, 9, 18, 9, 1, 160, 20, .8, N, 3), pl(h, gat, -.6, 1, ZWART), pl(h, box(-8.4, 1080, -6, 1108), 0, 2), pl(h, box(6, 1080, 8.4, 1108), 0, 2), pl(h, box(-.8, 1078, .8, 1108), 0, 1)), u=u)


# --- Fig. 9 --------------------------------------------------------------------------------------
def acht_(r, w, u=0.):
    """De plattegrond van een vierkant met afgeschuinde hoeken: zijden van 2w breed op afstand r van de as."""
    return Polygon([(x, y-u) for x, y in ((w, -r), (r, -w), (r, w), (w, r), (-w, r), (-r, w), (-r, -w), (-w, -r))])


def schuin_(P, w): return [((r+w)/2**.5, max((r-w)/2**.5, .05), y) for r, y in P]


def fig_9(g):
    c, u, w = 193, -66, 36; spil(g, c, u, [(6, 1163), (4, 1150), (2.4, 1124), (4, 1120), (2, 1118), (2, 1113), (5, 1110), (2, 1107), (.6, 1104)], LOOD); bloem_(g, c, u, 1112, 9, 1.4); lijst_n(g, c, 4, 0, [(4.4, 1158), (7, 1160), (7, 1162), (4.4, 1164)], u, LOOD)
    daken(g, c, 4, [(4.6, 1163), (15, 1240), (23, 1303)], 6, 4.8, u, 'recht', 1.5); torenkapel(g, c, u, 23, VIER, 6.4, 11.6, 1237, 1247, 1266, 12, box(-3.4, 1252, 3.4, 1261), LEI, 0, [(3.4, 1242), (1.8, 1234), (2.6, 1230), (1.2, 1226), (2, 1219), (.8, 1216), (.4, 1205)]); wanden(g, c, 23, lambda h: pl(h, box(-9, 1262, 9, 1265), 2, 6), u=u)
    # de open gang met kruisen, dan het onderste dak met afgeschuinde hoeken
    lijst_n(g, c, 4, 0, [(23, 1302), (26, 1303), (26, 1307), (24, 1308)], u); kern4(g, c, 21, 1306, 1350, u, ZWART); W = 28
    def gang(h):
        r = lambda y: 24+(y-1308)*.12; pl(h, box(-r(1310), 1307, r(1310), 1311), -3, 4); pl(h, box(-r(1346), 1343, r(1346), 1349), 0, 5)
        for a, e in ((-26, -9), (-9, 9), (9, 26)): V = box(a, 1311, e, 1343); pl(h, lat((a, 1311), (e, 1343), 3), -2.6, 2.4); pl(h, lat((e, 1311), (a, 1343), 3), -2.9, 2.4)
        pl(h, box(-26, 1325.6, 26, 1328.4), -3.4, 2); [pl(h, bak_(x, 1308, 1346, 3), -1.6, 4) for x in (-25.4, 25.4)]
    wanden(g, c, W, gang, u=u); lijst_n(g, c, 4, 0, [(41, 1348), (42, 1349), (42, 1352), (39, 1353), (39, 1356), (41, 1357)], u); wanden(g, c, 41, lambda h: h.tanden(-40, 40, 1353, 1356, 17, -1.4, 2, .5, HOUT), u=u)
    P = [(41, 1357), (47, 1385), (54, 1415), (60, 1435), (68, 1446), (80, 1452)]; leidak(g, c, [(r, w, y) for r, y in P], 9, 5.4, 'recht', LEI, VIER, u); leidak(g, c, schuin_(P, w), 9, 5.4, 'recht', LEI, DWARS, u)
    for a in VIER: [rondom_as(g, c, u, a, lambda s=s: [stok(g, (c+s*w, u+r0, y0), (c+s*w, u+r1, y1), 1.2, mat=LOOD) for (r0, y0), (r1, y1) in zip(P, P[1:])]) for s in (-1, 1)]
    for a in VIER: rondom_as(g, c, u, a, lambda: [stok(g, (c+s*x0, u+r0+.4, y0), (c+s*x1, u+r1+.4, y1), 1, mat=LOOD) for s in (-1, 1) for (x0, r0, y0), (x1, r1, y1) in (((35, 41, 1357), (28, 47, 1385)), ((28, 47, 1385), (20, 54, 1415)), ((20, 54, 1415), (15, 58, 1429)))])
    for sx in (-1, 1):
        for sy in (-1, 1): x, v = c+sx*36, u+sy*36; romp(g, x, 4, [(1, 1319), (2.6, 1334), (5.4, 1349)], LOOD, u=v); spil(g, x, v, [(1.4, 1322), (1.4, 1318), (3, 1315), (1.2, 1312), (3, 1308), (1.2, 1304), (1, 1294), (.4, 1284)]); bloem_(g, x, v, 1306, 7, .9); bloem_(g, x, v, 1321, 6, .8)
    om_ = lambda r, P, mat=HOUT: ringlijst(g, acht_(r, w, u), P, mat, 6, c); om_(66, [(14, 1452), (15, 1453), (15, 1456), (8, 1458), (4, 1460), (0, 1462)]); vloer_47(g, acht_(78, w, u), 1452, 1455, c, HOUT)
    for a in [x+s*28.6 for x in VIER for s in (-1, 1)]: haak_47(g, c, [(82, 1456), (92, 1455), (102, 1457)], 2.4, 1.2, (a,), u, HOUT)
    def vak(h, X, b, k):
        pl(h, box(-k, 1460, k, 1521), -3, 3, HOUT, [q for x in X for q in (poort(x-b, x+b, 1477, 1475, 1469), box(x-b, 1482, x+b, 1502))]); [pl(h, box(-k, y0, k, y1), e, 4) for y0, y1, e in ((1460, 1464, 0), (1477.4, 1481.6, 0), (1502.4, 1507, .4), (1517.6, 1521, .4))]
        for x in [X[0]-b-3.4, *[(p+q)/2 for p, q in zip(X, X[1:])], X[-1]+b+3.4]: pl(h, bak_(x, 1462, 1520, 5), .8, 6)
        for x in X: V = box(x-b, 1507, x+b, 1517.6); pl(h, lat((x-b, 1507), (x+b, 1517.6), 1.8).union(lat((x+b, 1507), (x-b, 1517.6), 1.8)).intersection(V), -1.4, 1.6)
        for x in X: pl(h, box(x-b, 1466, x+b, 1502), -7, 1, GLAS)
    wanden(g, c, 66, lambda h: vak(h, (-21.6, 0, 21.6), 6.6, 36), VIER, u); wanden(g, c, 102/2**.5, lambda h: vak(h, (0,), 8, 21.2), DWARS, u); om_(66, [(2, 1520), (6, 1521), (6, 1524), (3, 1526), (3, 1528), (-2, 1530)])
    wanden(g, c, 66, lambda h: [balk(h, x-2, x+2, [(-18, 1528), (1, 1528), (1, 1531), (-6, 1535), (-13, 1544), (-18, 1545)], HOUT) for x in (-34, -21.6, -7.2, 7.2, 21.6, 34)], VIER, u); wanden(g, c, 102/2**.5, lambda h: [balk(h, x-2, x+2, [(-22, 1528), (1, 1528), (1, 1531), (-6, 1535), (-16, 1546), (-22, 1548)], HOUT) for x in (-14, 0, 14)], DWARS, u)
    lijst_n(g, c, 4, 0, [(47, 1529), (47, 1540), (52, 1542), (52, 1545), (49, 1548), (49, 1551), (47.4, 1552)], u, N); wanden(g, c, 47, lambda h: (h.blokken((-47, 1551, 47, 1572), 4, 17, [bak_(x, 1555, 1569, 6) for x in (-20, 0, 20)], 0, .8, N, 2), [pl(h, bak_(x, 1555, 1569, 6), -1, 1, ZWART) for x in (-20, 0, 20)]), u=u); kern4(g, c, 45.6, 1551, 1588, u, MORTEL); lijst_n(g, c, 4, 0, [(47, 1571), (51, 1573), (51, 1577), (49, 1580), (47.4, 1581)], u, N); wanden(g, c, 47, lambda h: h.blokken((-47, 1580, 47, 1588), 1, 17, (), 0, .8, N, 2), u=u)


# --- Fig. 10 -------------------------------------------------------------------------------------
def fig_10(g):
    c, u = 421.5, -76; spil(g, c, u, [(3.4, 1246), (3, 1242), (3, 1232), (2, 1228), (7, 1225), (7, 1222.6), (2, 1220), (2, 1206), (3.6, 1202), (1.4, 1199), (1.2, 1185), (4, 1181), (1.2, 1177), (1, 1140), (.4, 1100)]); bloem_(g, c, u, 1214, 11, 1.4, ACHT_8); bloem_(g, c, u, 1239, 9, 1.2, ACHT_8)
    daken(g, c, 8, [(3, 1243), (32, 1379)], 5.6, 5, u, 'recht', .9, 0., banden((1272, 1278), (1289, 1293), (1337, 1342), (1357, 1361))); H8 = hoek_n(8)
    for a in VIER: rondom_as(g, c, u, a, lambda: (daken(g, c, 4, [(1, 1348), (5, 1360), (9.4, 1370), (17, 1379)], 4.4, 4, u+42, 'ruit', .7), romp(g, c, 4, [(17, 1379), (17, 1380.6), (13, 1382)], HOUT, u=u+42), spil(g, c, u+42, [(1.4, 1352), (1.4, 1346), (2.6, 1342), (1.2, 1339), (1.2, 1334), (4, 1331), (4, 1329.6), (1, 1328), (1, 1320), (2, 1316), (1, 1312), (1, 1304), (.4, 1294)]), bloem_(g, c, u+42, 1331, 7, .8), bloem_(g, c, u+42, 1305, 6, .8)))
    lijst_n(g, c, 8, 0, [(38, 1379), (40, 1380), (40, 1382), (37, 1384)], u); lantaarn(g, c, 8, 36, 1382, 1408, u, 9, 1396, 1387, 1404, d=3); lijst_n(g, c, 8, 0, [(36.4, 1405), (39, 1407), (39, 1410), (37, 1411)], u); wanden(g, c, 36, lambda h: balk(h, -10, 10, [(0, 1401), (10, 1401), (10, 1404), (0, 1406)], HOUT), VIER, u)
    daken(g, c, 8, [(38, 1410), (87, 1437)], 6.4, 5, u, 'ruit', 1.2); lijst_n(g, c, 8, 0, [(87, 1437), (87, 1439), (80, 1440), (72, 1442)], u); W, k = 73, 73*N8
    # de galerij: gedraaide stijlen op de hoeken, korfbogen en een balustrade
    def zijde(h):
        gat = Polygon(vl((-k+3, 1484), (-k+3, 1452), [(-k+3, 1452), (-k+7, 1447), (-k+15, 1444), (0, 1442.6)], [(k-15, 1444), (k-7, 1447), (k-3, 1452)], (k-3, 1484))); pl(h, box(-k, 1440, k, 1484), 0, 3, HOUT, [gat]); [pl(h, box(-k, y0, k, y1), e, 6) for y0, y1, e in ((1482, 1486, 2), (1499, 1503, 2))]; n = 10
        for i in range(n): hals(h, -k+4+(2*k-8)*(i+.5)/n, 0, [(1.4, 1500), (2.2, 1495), (1, 1491), (2, 1488), (1.4, 1485)], HOUT)
    wanden(g, c, W, zijde, H8, u); straal(g, c, lambda h: hals(h, W/math.cos(math.pi/8)-2, 0, [(4.4, 1500), (4.4, 1484), (3, 1481), (5, 1476), (5, 1472), (2.6, 1469), (4.6, 1463), (5, 1458), (2.8, 1455), (4.4, 1451), (4, 1444), (4.4, 1440)], HOUT), [a+22.5 for a in H8], u)
    K = 34; romp(g, c, 8, [(K-1, 1441), (K-1, 1503)], WIT, u=u); kk = K*N8
    def kern_(h): [pl(h, bak_(s*(kk-1.6), 1441, 1503, 3.2), .6, 3) for s in (-1, 1)]; pl(h, box(-kk, 1441, kk, 1445), .8, 3); pl(h, box(-kk, 1466, -11, 1469.6), .4, 3); pl(h, box(11, 1466, kk, 1469.6), .4, 3); vens(h, (-11, 1445, 11, 1502), 2.6, 1.4, (0,), (1470,), d=3)
    wanden(g, c, K, kern_, H8, u); lijst_n(g, c, 8, W, [(1, 1502), (5, 1504), (5, 1509), (2, 1510), (2, 1513), (4, 1514), (1, 1517)], u); kap_ = [(58, 1514), (80, 1514), (80, 1518), (72, 1522), (67, 1534), (65, 1552), (66, 1560), (63, 1568), (58, 1572)]; console_n(g, c, u, [a+22.5 for a in H8], kap_, 6)
    # de schacht: baksteen met een net van lichte ruiten en een venstertje
    R, q = 58, 58*N8; gat = box(-6.4, 1527, 6.4, 1554); metsel(g, c, 8, R, 1515, 1590, 4, 9, u, BAK, 0., [gat])
    def net(h):
        V = box(-q, 1516, q, 1590).difference(box(-9, 1524, 9, 1558)); L = unary_union([LineString([(x-60, 1520-60+dy), (x+60, 1520+60+dy)] if s > 0 else [(x+60, 1520-60+dy), (x-60, 1520+60+dy)]).buffer(.7, cap_style=2) for x in (0,) for dy in range(-80, 160, 24) for s in (-1, 1)]).intersection(V); [pl(h, d, .5, 1.6, GEEL, klein=.4) for d in delen(L)]; pl(h, gat, -.6, 1, GLAS); pl(h, box(-9, 1524, 9, 1557), 1, 2.6, N, [gat]); pl(h, box(-10.4, 1522, 10.4, 1524.6), 2, 4, N)
    wanden(g, c, R, net, H8, u)


# --- Fig. 11 -------------------------------------------------------------------------------------
def waaier_11(h, x, y, r, u):
    """Een halfronde waaier in de borstwering."""
    pl(h, Polygon([(x+r*math.cos(w), y-r*math.sin(w)) for w in (math.pi*i/20 for i in range(21))]).difference(Point(x, y).buffer(r-2.4, 16)), u+1.4, 2.4); pl(h, Polygon([(x+(r-6)*math.cos(w), y-(r-6)*math.sin(w)) for w in (math.pi*i/20 for i in range(21))]).difference(Point(x, y).buffer(r-7.6, 16)), u+.8, 2)
    for i in range(9): w = math.pi*(i+.5)/9; bol(h, x+(r-10.4)*math.cos(w), y-(r-10.4)*math.sin(w), 1.6, 3.4, draai=90-math.degrees(w), hoog=1.8, uit=u, mat=HOUT)
    pl(h, Point(x, y).buffer(4.6, 12).intersection(box(x-9, y-9, x+9, y)), u+2, 2)


def fig_11(g):
    c, u = 671, -131; P = [(24, 1122), (66, 1262), (76, 1280), (90, 1297)]; daken(g, c, 4, P, 15, 11, u, 'recht', 2); kern4(g, c, 23.4, 1121.4, 1124, u, HOUT)
    for x, y in [(a, b) for a in (-97, 0, 97) for b in (-97, 0, 97) if a or b]:
        daken(g, c+x, 4, [(1.4, 1222), (10, 1280), (22, 1297)], 6, 5.4, u+y, 'recht', 1); spil(g, c+x, u+y, [(2, 1226), (2, 1222), (5, 1218), (2, 1215), (3.4, 1211), (1.4, 1209), (1.4, 1205), (1.2, 1190), (1, 1180), (.4, 1165)]); bloem_(g, c+x, u+y, 1209, 9, 1.2); bloem_(g, c+x, u+y, 1190, 6.4, .9)
    lijst_n(g, c, 4, 0, [(119, 1296), (121, 1297), (121, 1299), (112, 1302), (104, 1306)], u); kern4(g, c, 98, 1300, 1330, u)
    def trommel(h):
        for i in range(4):
            for s in (-1, 1): x = s*(26+19.4*i); V = box(x-8, 1305, x+8, 1321); pl(h, box(x-9.7, 1303, x+9.7, 1323), 1.4, 2, HOUT, [V]); [bol(h, x+4.4*math.sin(w), 1313-4.4*math.cos(w), 1.7, 3, draai=math.degrees(w), hoog=1.8, uit=-.6, mat=HOUT) for w in (math.pi/3*j for j in range(6))]; bol(h, x, 1313, 1.6, 1.6, hoog=2, uit=-.6, mat=HOUT)
        pl(h, box(-9, 1303, 9, 1326), 2.4, 5); [balk(h, s*93-3, s*93+3, [(0, 1302), (12, 1302), (12, 1305), (5, 1311), (3, 1318), (0, 1320)], HOUT) for s in (-1, 1)]
    wanden(g, c, 100, trommel, u=u); lijst_n(g, c, 4, 0, [(100, 1322), (106, 1324), (106, 1327), (102, 1329), (100, 1331)], u)
    daken(g, c, 4, [(100, 1330), (149, 1372)], 14, 10, u, 'ruit', 2)
    lijst_n(g, c, 4, 0, [(149, 1372), (149, 1376), (145, 1378), (143, 1381), (138, 1383), (134, 1386), (134, 1389)], u); W = 131; X = [-92, -30, 30, 92]
    vloer_47(g, plan4(144, u), 1373, 1377, c, HOUT)
    def zijde(h):
        gaten = [Polygon(vl((a+5, 1484), (a+5, 1412), [(a+5, 1412), (a+9, 1402), (a+17, 1395), ((a+e)/2, 1393)], [(e-17, 1395), (e-9, 1402), (e-5, 1412)], (e-5, 1484))) for a, e in zip(X, X[1:])]; pl(h, box(-92, 1388, 92, 1430), -1, 5, HOUT, gaten); pl(h, box(-W, 1386, W, 1390), 1, 8)
        for a, e in zip(X, X[1:]):
            m = (a+e)/2; bol(h, m, 1397, 3, 6, hoog=3, uit=-1, punt=-1, mat=HOUT); [bol(h, m+s*4, 1395, 2, 5, draai=s*50, hoog=2.4, uit=-1, punt=1, mat=HOUT) for s in (-1, 1)]; [bol(h, m+s*16.5, 1400, 3.4, 3.4, hoog=3, uit=-1, mat=HOUT) for s in (-1, 1)]
        for x in X: pl(h, bak_(x, 1388, 1428, 8), 1.4, 8); hals(h, x, -3, [(5, 1481), (5, 1476), (3, 1474), (5.4, 1467), (5.4, 1463), (3.4, 1460), (4.4, 1454), (3, 1440), (4.4, 1434), (5.6, 1430), (5.6, 1427)], HOUT)
        for s in (-1, 1):
            a, e = sorted((s*96, s*W)); m = (a+e)/2; pl(h, box(a, 1390, e, 1420), -.4, 7); rand_78(h, box(a+4, 1393, e-4, 1417), 2, 0, 1.4); [bol(h, m+6*math.sin(w), 1405-6*math.cos(w), 2, 4.6, draai=math.degrees(w), hoog=2.2, uit=-.4, punt=1, mat=HOUT) for w in (math.pi/3*j for j in range(6))]; bol(h, m, 1405, 2, 2, hoog=2.4, uit=-.4, mat=HOUT)
            for y0, y1, q in ((1418, 1421, 2), (1421, 1425, 0), (1425, 1429, 3)): pl(h, box(min(s*88, s*(W+1)), y0, max(s*88, s*(W+1)), y1), q, 8)
            pl(h, bak_(s*(W-6), 1429, 1481, 12), 0, 12); pl(h, bak_(s*(W-6), 1434, 1476, 6), .8, 1.4)
            kring(h, m, 1500, 11, 8, 0, 2); [bol(h, m+4*math.sin(w), 1500-4*math.cos(w), 1.8, 3.4, draai=math.degrees(w), hoog=1.8, uit=0, mat=HOUT) for w in (math.pi/3*j for j in range(6))]
        pl(h, box(-W, 1480, W, 1520), 0, 5); pl(h, box(-W-1, 1480, W+1, 1486), 3, 9); [h.tanden(-W, W, 1483, 1485.6, 60, 2.4, 1.2, .5, HOUT)]
        for a, e in zip(X, X[1:]): waaier_11(h, (a+e)/2, 1512, 24, 0)
        for x in X: pl(h, bak_(x, 1486, 1512, 9), 2, 6); bol(h, x, 1514, 4, 5, hoog=3.4, uit=1, punt=-1, mat=HOUT)
        pl(h, box(-W, 1512, W, 1521), 1.4, 6)
    wanden(g, c, W, zijde, u=u); lijst_n(g, c, 4, W, [(1, 1519), (3, 1520), (3, 1525), (0, 1528)], u); vloer_47(g, plan4(W-1, u), 1518, 1528, c, HOUT)
    # de kern onder de galerij en het vakwerk achter de bogen
    kern4(g, c, 57, 1378, 1520, u, WIT)
    def kern_(h):
        for x in (-54, -18, 18, 54): pl(h, bak_(x, 1378, 1519, 6), 1, 4)
        for y in (1420, 1443): pl(h, box(-57, y, 57, y+7 if y == 1420 else y+4), .7, 4)
        [pl(h, lat((s*51, 1428), (s*22, 1480), 6).intersection(box(-51, 1427, 51, 1480)).difference(box(-15, 1400, 15, 1500)), .4, 3) for s in (-1, 1)]
    wanden(g, c, 57, kern_, u=u); R = 95; kern4(g, c, R-2, 1526, 1566, u, WIT)
    def onder(h):
        for x in (-91, -30, 30, 91): pl(h, bak_(x, 1526, 1566, 8), 2, 5); [pl(h, bak_(x, y, y+3, 10), 3.4, 6) for y in (1530, 1540, 1550)]
        for y0, y1 in ((1526, 1531), (1553, 1558), (1562, 1566)): pl(h, box(-R, y0, R, y1), 1, 4)
        for x in (-91, -30, 30, 91): balk(h, x-3.4, x+3.4, [(0, 1527), (33, 1527), (33, 1532), (24, 1536), (16, 1546), (6, 1553), (3, 1562), (0, 1564)], HOUT)
    wanden(g, c, R, onder, u=u); metsel(g, c, 4, 92, 1566, 1592, 4.4, 14, u, BAK, 0., (), 26)


# --- Fig. 12 -------------------------------------------------------------------------------------
def fig_12(g):
    c, u = 920.5, -62; spil(g, c, u, [(2.6, 1232), (2.4, 1217), (3.6, 1214), (2, 1211), (2, 1207), (3.6, 1204), (2, 1201), (3.8, 1197), (1.8, 1193), (1.8, 1182), (6, 1180), (6, 1178), (1.6, 1176), (1.4, 1170), (3, 1166), (1.4, 1162), (1.4, 1154), (3.6, 1150), (3, 1146), (1.2, 1143), (1, 1126), (.4, 1106)]); pijl_(g, c, u, 1120, 15, 24, 3); bloem_(g, c, u, 1144, 14, 1.4)
    def tint(x, y): return ZWART if 1267 < y < 1275 or 1349 < y < 1361 or 1412 < y < 1425 or (abs(x)/13+abs(y-1318)/24 < 1 and not abs(x)/6+abs(y-1318)/11 < 1) else LEI
    daken(g, c, 4, [(2, 1228), (17, 1290), (32, 1355), (45, 1408), (51, 1423), (64, 1435), (88, 1451)], 6.6, 5.6, u, 'recht', 2.4, 0., tint)
    # dakkapelletjes met een rechte nok
    def kapel(h):
        L = [(0, 1366), (13.4, 1391)]
        for s in (-1, 1): dakschild(h, [(0, 3, 1366), (s*13.4, 3, 1391), (s*13.4, -20, 1391), (0, -28, 1366)], 5.6, 5); balk(h, s*7-1.4, s*7+1.4, [(-12, 1402), (0, 1402), (0, 1404), (-4, 1407), (-7, 1414), (-12, 1416)], HOUT)
        pl(h, strook_dak(0, L, 1, 4), 3, 3); pl(h, onder_dak(0, L, 3).intersection(box(-20, 0, 20, 1391)).union(box(-9, 1390, 9, 1404)), 0, 14, HOUT, [Polygon([(0, 1375), (6, 1387), (-6, 1387)]), poort(-5, 5, 1402, 1397, 1393)]); pl(h, box(-7, 1376, 7, 1402), -2.4, 1, ZWART); pl(h, box(-11, 1388, 11, 1391), 2.4, 6); spil(h, 0, 1, [(1.6, 1370), (1.4, 1364), (2.8, 1361), (1, 1358), (.4, 1351)])
    wanden(g, c, 57, kapel, u=u); lijst_n(g, c, 4, 0, [(88, 1451), (90, 1452), (90, 1455), (82, 1457), (76, 1459), (62, 1461)], u); vloer_47(g, plan4(74, u), 1455, 1460, c, HOUT)
    for a in DWARS: haak_47(g, c, [(124, 1455), (130, 1451), (128, 1446)], 2, 1.2, (a,), u, LOOD)
    W, X = 63, (-20.6, 20.6)
    def zijde(h):
        S = [-W+3, *X, W-3]
        for a, e in zip(S, S[1:]): m, r = (a+e)/2, (e-a)/2-3; pl(h, box(a, 1459, e, 1486).difference(poort(m-r, m+r, 1487, 1481, 1463)), 0, 4); [pl(h, lat((m+s*(r+1), 1474), (m+s*(r-9), 1461), 2).intersection(box(a, 1460, e, 1478)), .8, 2) for s in (-1, 1)]
        for x in X: hals(h, x, -3, [(4.4, 1513), (4.4, 1505), (2.6, 1502), (4, 1497), (3, 1492), (4.4, 1487), (4.4, 1483), (3, 1480), (3.6, 1470), (3.6, 1460)], HOUT); balk(h, x-2, x+2, [(0, 1460), (20, 1460), (20, 1462), (8, 1467), (0, 1480)], HOUT)
        pl(h, box(-W-1, 1512, W+1, 1517), 2, 8); pl(h, box(-W, 1530, W, 1534), 1, 7)
        for a, e in zip(S, S[1:]): [hals(h, a+4+(e-a-8)*(i+.5)/6, -2, [(2, 1531), (2.8, 1526), (1.4, 1522), (2.6, 1519), (2, 1516)], HOUT) for i in range(6)]
        for x in X: pl(h, bak_(x, 1512, 1536, 6), 1.4, 7)
    wanden(g, c, W, zijde, u=u); wanden(g, c, W, lambda h: [balk(h, s*(W-3)-2, s*(W-3)+2, [(0, 1460), (22, 1460), (22, 1462), (8, 1467), (0, 1480)], HOUT) for s in (-1, 1)], u=u)
    for sx in (-1, 1):
        for sy in (-1, 1): hals(g, c+sx*(W-3), u+sy*(W-3), [(5, 1534), (5, 1505), (3, 1502), (4.6, 1497), (3.4, 1492), (5, 1487), (5, 1483), (3.4, 1480), (4, 1470), (4, 1458)], HOUT)
    lijst_n(g, c, 4, W, [(1, 1533), (5, 1536), (5, 1541), (3, 1543), (0, 1545)], u); vloer_47(g, plan4(W, u), 1534, 1542, c, HOUT); wanden(g, c, W, lambda h: h.tanden(-W, W, 1541, 1547, 7, 0, 4, .6, HOUT), u=u)
    [metsel(g, c, 4, 62-1.7*i, 1545+8.4*i, 1553.4+8.4*i, 4.2, 12, u) for i in range(3)]; schuin_v = [[(x, 1557), (x+7, 1562), (x, 1567), (x-7, 1562)] for x in (-32, 0, 32)]; wanden(g, c, 62, lambda h: [pl(h, Polygon(q), .4, 6, ZWART) for q in schuin_v], u=u); lijst_n(g, c, 4, 57, [(0, 1570), (2, 1571), (2, 1574), (0, 1576)], u, N); metsel(g, c, 4, 57, 1575, 1592, 4.4, 12, u)


@blad(B_204, 'Torenbekroningen', (-28, 14), 1651)
def _(b, H):
    g = Gevel(b, H, B_204)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5a, fig_5b, fig_6, fig_7a, fig_7b, fig_8, fig_9, fig_10, fig_11, fig_12): f(g)
