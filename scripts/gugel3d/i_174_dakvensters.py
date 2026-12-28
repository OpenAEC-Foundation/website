"""Gugel, plaat IV.36: dakvensters. Achttien dakkapellen en dakvenstertjes van hout, elk op een stuk hellend dak, met bij vijf ervan
het zijaanzicht of de doorsnede.

De hulpfuncties bovenaan zetten een kapel op een dak: `achter` geeft de diepte van het grote dak op een hoogte, `dakstuk` legt het dak
erachter, `kap` het eigen zadeldak tot tegen dat dak, `wangen` de zijwanden en `wolf` een afgeschuinde kop."""
from i_162_klokketorens import *
from i_12_dakvensters import opvlak, leien, hals, bal, kruisbloem, ruitjes as ruitlood
from i_78_zichtbare_kappen import balk_78
from i_161_tuinhuis import dakschild, spits_h, dwars_h, bk

B_208, GROEN_ = '208L', 39


# --- Bouwdoos voor een kapel op een dak -------------------------------------------------------
def achter(yv, k, uv=0.):
    """De uitsprong van een dakvlak op hoogte y: uv bij de voet yv, en k terug voor elke eenheid omhoog."""
    return lambda y: uv-k*(yv-y)


def dakstuk(g, V, A, b, h, vorm='recht', mat=LEI, dik=2.):
    """Een stuk van het grote dak: V is de omtrek zoals die van voren te zien is, A(y) de uitsprong op hoogte y."""
    x0, y0, x1, y1 = V.bounds
    def doe(q, f):
        for d in delen(V): v = Polygon([f((x, A(y), y)) for x, y in d.exterior.coords]).buffer(0); q.vlak(v, 0, dik, mat); leien(q, v, b, h, vorm, mat)
    opvlak(g, [(x0, A(y0), y0), (x1, A(y0), y0), (x1, A(y1), y1), (x0, A(y1), y1)], doe)


def kap(g, c, L, U, A, b, h, mat=LEI, vorm='recht', dik=2., nok=1.6):
    """Een zadeldak dwars op het grote dak: L = [(halve breedte, y), ...] van de nok naar de voet, van uitsprong U tot tegen het dak A."""
    for s in (-1, 1):
        for (a, y), (d, z) in zip(L, L[1:]): dakschild(g, [(c+s*a, U, y), (c+s*d, U, z), (c+s*d, A(z), z), (c+s*a, A(y), y)], b, h, mat, vorm, dik)
    if nok and not L[0][0]: (_, y), (d, z) = L[:2]; t = (z-y)/d; bk(g, [(c-nok*2, y+t*nok*2-nok*1.2), (c-nok*.5, y-nok*1.7), (c+nok*.5, y-nok*1.7), (c+nok*2, y+t*nok*2-nok*1.2), (c+nok*2, y+t*nok*2), (c, y), (c-nok*2, y+t*nok*2)], U-.3, A(y), LOOD)


def wangen(g, c, w, y0, y1, A, b, h, u=0., mat=LEI, vorm='recht', dik=3., kanten=(-1, 1)):
    """De driehoekige zijwanden van een kapel met halve breedte w, tussen de goot y0 en de voet y1, van uitsprong u tot het dak A."""
    for s in kanten: dakschild(g, [(c+s*w, u, y0), (c+s*w, u, y1), (c+s*w, min(u-.5, A(y1)), y1), (c+s*w, A(y0), y0)], b, h, mat, vorm, dik, buiten=(s, 0))


def wolf(g, c, a, y0, y1, U, t, A, b, h, mat=LEI, vorm='recht'):
    """De afgeschuinde kop van een zadeldak: de nok op y0 begint t achter de voorrand U, de kop is 2a breed op hoogte y1; met de twee bovenste dakvlakken en loden kepers."""
    dakschild(g, [(c-a, U, y1), (c+a, U, y1), (c, U-t, y0)], b, h, mat, vorm)
    for s in (-1, 1): dakschild(g, [(c, U-t, y0), (c+s*a, U, y1), (c+s*a, A(y1), y1), (c, A(y0), y0)], b, h, mat, vorm); stok(g, (c, U-t, y0), (c+s*a, U, y1), 1., mat=LOOD)
    stok(g, (c, U-t, y0), (c, A(y0), y0), 1.2, mat=LOOD)


def spits_dak(g, c, u, P, A, b, h, mat=LEI, vorm='recht', dik=2.):
    """Een vierkante spits die van achteren in het dak A verdwijnt: P = [(halve breedte, y), ...] van boven naar beneden, de as op uitsprong u."""
    for (r0, y0), (r1, y1) in zip(P, P[1:]):
        r = lambda y: r0+(r1-r0)*(y-y0)/(y1-y0); dakschild(g, [(c-r0, u+r0, y0), (c-r1, u+r1, y1), (c+r1, u+r1, y1), (c+r0, u+r0, y0)], b, h, mat, vorm, dik)
        vrij = Polygon([(9e2, y0-9), (A(y0-9), y0-9), (A(y1+9), y1+9), (9e2, y1+9)]); zij = Polygon([(u+r0, y0), (u+r1, y1), (u-r1, y1), (u-r0, y0)]).intersection(vrij)
        for s in (-1, 1):
            for d in delen(zij): d.area > 2 and dakschild(g, [(c+s*r(y), v, y) for v, y in list(d.exterior.coords)[:-1]], b, h, mat, vorm, dik, buiten=(s, 0))
        t = next((y0+(y1-y0)*i/20 for i in range(21) if u-r(y0+(y1-y0)*i/20) < A(y0+(y1-y0)*i/20)), y1); t > y0+.5 and dakschild(g, [(c-r0, u-r0, y0), (c-r(t), u-r(t), t), (c+r(t), u-r(t), t), (c+r0, u-r0, y0)], b, h, mat, vorm, dik, buiten=(0, -1))
        [stok(g, (c+s*r0, u+r0, y0), (c+s*r1, u+r1, y1), .7, mat=LOOD) for s in (-1, 1)]


def lijst3(g, c, r, P, u, a, mat=HOUT, dik=4.):
    """Een lijst om de voorkant en de zijkanten van een kapel, van het voorvlak u+r tot uitsprong a."""
    ringlijst(g, box(-r, -u-r, r, -a), P, mat, dik, c)


def leiwand(g, x0, x1, y0, y1, u, b, h, vorm='rond', mat=LEI):
    """Leien op een staande wand."""
    opvlak(g, [(x0, u, y0), (x1, u, y0), (x1, u, y1), (x0, u, y1)], lambda q, f: leien(q, Polygon([f(p) for p in ((x0, u, y0), (x1, u, y0), (x1, u, y1), (x0, u, y1))]), b, h, vorm, mat), (0, 1))


def vens(g, vak, b=3., u=0., X=(), Y=(), r=1.4, d=4., glas=1):
    """Een raam met een kozijn van b breed, roeden op X en Y, en glas achterin."""
    V = box(*vak); B = V.buffer(-b, join_style=2); x0, y0, x1, y1 = B.bounds; pl(g, V, u, d, HOUT, [B])
    if glas: pl(g, B.buffer(.2, join_style=2), u-d+1.2, 1, GLAS); pl(g, V, u-d-.4, 1.4, ZWART)
    for x in X: pl(g, box(x-r/2, y0, x+r/2, y1), u-.6, d-1.4)
    for y in Y: pl(g, box(x0, y-r/2, x1, y+r/2), u-1, d-2)


def latten(g, V, stap, u, d=3., scheef=2., mat=HOUT):
    """Schuin geplaatste galmlatten in de opening V, met het donker erachter."""
    x0, y0, x1, y1 = V.bounds; n = max(1, round((y1-y0)/stap)); s = (y1-y0)/n
    for i in range(n):
        for q in delen(V.intersection(box(x0-1, y0+i*s, x1+1, y0+(i+1)*s))):
            a, _, e, _ = q.bounds; balk(g, a, e, [(u-d, y0+i*s+.3), (u-d+1.2, y0+i*s+.3), (u, y0+i*s+s*.86), (u-1.2, y0+i*s+s*.86)], mat)
    pl(g, V, u-d-.4, 1, ZWART)


def drieblad(x, y, r, a=0.): return unary_union([Point(x+r*.56*math.sin(w), y-r*.56*math.cos(w)).buffer(r*.46, 8) for w in (math.radians(a+120*i) for i in range(3))]+[Point(x, y).buffer(r*.4, 6)])


def spiegel_208(c, P): return Polygon([(2*c-x, y) for x, y in (P.exterior.coords if hasattr(P, 'exterior') else P)]).buffer(0)


def piron(g, x, u, P, mat=STAAL): hals(g, x, u, P, mat, 2)


def van_opzij(g, X, x0, doe):
    """Zet een kapel een kwartslag gedraaid neer, met de voorkant naar links: het voorvlak komt op x = X en de plaats x0 van de kapel in het vlak van de plaat."""
    zet_om(g, (0, 1, 0, X, -1, 0, 0, x0, 0, 0, 1, 0), doe)


def dwarsdelen(g, x, v, d):
    """Een plaat haaks op de tekening op plaats x, d dik naar rechts; in v is x de afstand achter het vlak van de tekening."""
    q = v if hasattr(v, 'bounds') else Polygon(v); dwars_h(g, x+d, lambda h: pl(h, Polygon([(-a, y) for a, y in q.exterior.coords], [[(-a, y) for a, y in r.coords] for r in q.interiors]).buffer(0), d, d))


# --- Fig. 1, 3, 9 en 11: kapelletjes met een spits ---------------------------------------------
def fig_1(g):
    c, r, u = 131, 19, -18; A = achter(373, .6); dakstuk(g, box(c-38, 296, c+38, 384), A, 9, 7)
    P = [(2, 274), (11, 300), (18, 319), (25.4, 328)]; spits_dak(g, c, u, P, A, 6, 4.6); lijst3(g, c, r, [(6.4, 328), (6.4, 330), (4, 331), (2, 333), (1, 334)], u, A(330)+7); kap(g, c, [(0, 300), (25, 328)], u, A, 6, 5, nok=1)
    wangen(g, c, r, 334, 373, A, 6, 5); pl(g, box(112, 334, 150, 367), -2.4, 4, HOUT, [box(120.4, 335, 141.6, 366)]); vens(g, (120, 334, 142, 366.6), 3, -2, (131,), (350,))
    for x in (116, 146): hals(g, x, -3.8, [(4, 367), (4, 362), (2.4, 360), (3.7, 355), (3.6, 350), (2, 347), (3.4, 342), (4, 338), (4, 334)], HOUT)
    pl(g, box(109, 366.6, 153, 371), 4, 9); pl(g, box(111, 371, 151, 373), 2, 7); piron(g, c, u, [(2.4, 276), (2, 268), (1.4, 262), (3.6, 256), (1.4, 251), (1.4, 246), (1, 240), (.4, 227)]); kruisbloem(g, c, u, 250, 234, 17, STAAL)


def kapel_3(g, kort=0):
    """De kapel met een klokvormig zinken dak; `kort` laat het onderste stuk weg, zoals op het zijaanzicht."""
    c, r, u = 365.5, 18.5, -8; A = achter(361, .6)
    romp(g, c, 4, [(1.5, 262), (2.5, 270), (5, 276), (12, 282), (17, 290), (19.4, 298)], LOOD, u=u); om4(g, c, 19, [(5.4, 298), (5.4, 301), (3.4, 302), (2, 304), (0, 305)], u); y1 = 345 if kort else 356
    kort or kap(g, c, [(0, 280), (20, 298)], u, A, 0, 0, LOOD, nok=0); b = poort(352, 379, y1, 321, 307.6); pl(g, box(347, 305, 384, y1), 0, 6, HOUT, [b]); a = poort(350.4, 380.6, y1, 321, 306); pl(g, a.intersection(box(340, 300, 390, 321)), 1.6, 3, HOUT, [b])
    for x in (349.6, 381.4): pl(g, box(x-3.6, 320, x+3.6, 324.6), 2.6, 5); pl(g, box(x-2.6, 324.6, x+2.6, y1), 1.2, 3)
    pl(g, b, -4.4, 1, GLAS); pl(g, box(365, 307.6, 366, y1), -3, 2); pl(g, box(350, 306, 381, y1), -6, 2, ZWART); wangen(g, c, r, 305, y1, A, 6, 5)
    piron(g, c, u, [(1.8, 270), (1.6, 262), (6, 258.6), (6, 256), (1.8, 253), (2.4, 250), (1.2, 247), (1, 239), (2.8, 235), (1, 231), (.4, 208)])
    if not kort: pl(g, box(343, 355.6, 388, 358.6), 5, 12); pl(g, box(345, 358.6, 386, 361), 3, 10); dakstuk(g, box(337, 312, 394, 372), A, 8, 7)


def kapel_9(g):
    c, r, u = 217, 21, -22; A = achter(687, .63); dakstuk(g, box(184, 606, 250, 693), A, 9, 7); P = [(2, 583), (8.5, 600), (18, 618), (23, 627), (29.6, 635)]; spits_dak(g, c, u, P, A, 6, 4.4, vorm='ruit')
    lijst3(g, c, r, [(8.4, 635), (8.6, 636), (8, 638), (5, 639), (3, 642), (1, 643), (0, 645)], u, A(640)+9); kap(g, c, [(0, 608), (29, 635)], u, A, 6, 5, vorm='ruit', nok=1.2); wangen(g, c, r, 645, 687, A, 6, 5, vorm='ruit')
    for x in (200.5, 233.5): pl(g, box(x-4.5, 645, x+4.5, 680), 0, 9); pl(g, box(x-5, 646, x+5, 649), .8, 3); pl(g, box(x-2.4, 652, x+2.4, 677), .5, 1)
    vens(g, (205, 643, 229, 680), 2.6, -2, (217,), (655.5, 667)); pl(g, box(195, 680, 239, 685), 3, 9); pl(g, box(196, 685, 238, 687), 1, 6); pl(g, box(196.4, 645, 237.6, 680), -5.4, 2, ZWART); piron(g, c, u, [(2.6, 586), (2, 576), (1.4, 566), (7, 563), (7, 561.4), (1.4, 559), (1, 550), (.4, 534)])


def fig_9b(g):
    """De doorsnede: de achterste helft van de kapel, met het spitsje, de nok en de spanten van het grote dak."""
    x_ = lambda y: 487-(y-577)*.692; W = 29.6
    for P in ([(437.5, 0, 583), (408.5, 0, 635), (408.5, -W, 635)], [(437.5, 0, 583), (467, 0, 635), (467, -W, 635)], [(437.5, 0, 583), (408.5, -W, 635), (467, -W, 635)]): dakschild(g, P, 6, 4.6, LEI, 'ruit', 1.6)
    dakschild(g, [(446, 0, 608), (x_(608), 0, 608), (x_(635), -W, 635), (440, -W, 635)], 6, 5, LEI, 'ruit', 1.6); sn(g, (446, 605.6, x_(608)+2, 609.4), 4)
    sn(g, [(406, 635.4), (410, 631), (422, 631), (422, 640), (412, 640)], 24); pl(g, box(422, 631, 462, 636), -8, 4); sn(g, (434.6, 588, 440, 631), 5)
    for a, e in (((436, 592), (413, 632)), ((439, 592), (460, 632))): pl(g, lat(a, e, 3.4), -1, 4)
    pl(g, box(413, 640, 421, 688), -12, 9); pl(g, box(414.6, 640, 416, 688), -2, 9, GLAS); pl(g, box(413, 662, 418, 664), -1, 11); sn(g, (411, 688, 428, 695.6), 21); sn(g, (411, 696, 457, 703), 30)
    d = [(x_(577), 577), (x_(577)+6, 581), (x_(721)+11, 727), (x_(721), 721)]; sn(g, d, 5); pl(g, Polygon(d), -24, 5)
    for y0, y1 in ((577, 606), (694, 721)): dakschild(g, [(x_(y0), 0, y0), (x_(y0), -30, y0), (x_(y1), -30, y1), (x_(y1), 0, y1)], 9, 7)
    halfrond_voor(g, 437.5, 0, [(2.6, 586), (2, 576), (1.4, 566), (7, 563), (7, 561.4), (1.4, 559), (1, 550), (.4, 534)], STAAL)


def halfrond_voor(g, c, u, P, mat=LOOD):
    """De achterste helft van een gedraaid stuk; het zaagvlak ligt in het vlak van de tekening."""
    q = vloei([(y, r) for r, y in P], 3); rondom_as(g, c, u, 90, lambda: gedraaid(g, c, u, [(max(.05, r), y) for y, r in q], (0, 0, 2), 0, mat))


def kapel_11(g):
    c, r, u = 891.5, 13.5, -1; A = achter(672, .553, -11); dakstuk(g, box(870, 588, 913, 672), A, 8, 7); dakstuk(g, box(870, 672, 913, 688), achter(672, 1.56, -11), 8, 7)
    spits_dak(g, c, u, [(1.4, 578), (4.5, 600), (8, 614), (12.5, 624), (20.6, 636)], A, 5, 4); romp(g, c, 4, [(20.6, 636), (20.6, 637), (18, 638.4), (14, 639)], HOUT, u=u); kap(g, c, [(0, 617), (20.6, 636)], u, A, 5, 4, nok=1); wangen(g, c, r, 639, 672, A, 5, 4.6, -2, vorm='ruit')
    for x in (880.4, 902.6): pl(g, box(x-2.6, 639, x+2.6, 672), 0, 5)
    pl(g, box(883, 639, 900, 642.4), 0, 5); [pl(g, Polygon([(891.5+s*8.6, 642), (891.5+s*3, 642), (891.5+s*8.6, 650)]), -.6, 3) for s in (-1, 1)]; pl(g, box(883, 642, 900, 671), -3, 1, GLAS); pl(g, box(879, 639, 904, 674), -4.4, 2, ZWART)
    for y, b, e in ((671, 14.6, 2), (675, 15.6, 3)): pl(g, box(c-b, y, c+b, y+2.6), e, 8)
    pl(g, box(879, 673, 904, 680), 0, 6); piron(g, c, u, [(1.8, 582), (4, 578), (4, 576), (1.4, 573), (1.2, 569), (6.6, 566), (6.6, 564), (1.2, 562), (3.6, 555), (1, 551), (1, 541), (3.8, 537), (.9, 533), (.4, 526)])


def fig_3(g): kapel_3(g)
def fig_3a(g): van_opzij(g, 302, 365.5, lambda h: kapel_3(h, 1))
def fig_9(g): kapel_9(g)
def fig_9a(g): van_opzij(g, 320, 217, kapel_9)
def fig_11(g): kapel_11(g)
def fig_11a(g): van_opzij(g, 957, 891.5, kapel_11)


# --- Fig. 2 ------------------------------------------------------------------------------------
def fig_2(g):
    c = 283; A = achter(521, .6); L = [(0, 321), (65, 403)]; U = 13
    dakstuk(g, Polygon([(190, 298), (288, 298), (346, 404), (346, 528), (190, 528)]), A, 14, 12.4, mat=PAN); pl(g, box(189, 296, 288, 299.6), A(298)+1, 5, LOOD); kam = unary_union([box(190, 294.6, 288, 296.6)]+[w for i in range(6) for x in [198+16*i] for w in (*[Point(x+t*4.4, 290.4).buffer(3.8, 8).difference(Point(x+t*4.4, 290.4).buffer(2.4, 8)) for t in (-1, 1)], Polygon(vl((x-1.6, 288), [(x-3.4, 284), (x-1.6, 280.6), (x, 279)], [(x+1.6, 280.6), (x+3.4, 284)], (x+1.6, 288))), box(x-.7, 287, x+.7, 295), Polygon([(x+7.2, 295), (x+6.6, 287), (x+8, 284), (x+9.4, 287), (x+8.8, 295)]))]).intersection(box(190, 270, 288, 297)); [plaatje(g, q, 1.4, A(298)-1.4, STAAL) for q in delen(kam)]
    kap(g, c, L, U, A, 9, 8); pl(g, strook_dak(c, L, .4, 4.4), U+2, 5); pl(g, strook_dak(c, L, 4.4, 11), U, 4)
    D = [(272, 341), (294, 341), (261, 352), (272, 352), (294, 352), (305, 352), (261, 363), (272, 363), (294, 363), (305, 363)]; V = onder_dak(c, L, 10).intersection(box(200, 0, 360, 371)).difference(unary_union([Point(p).buffer(2.4, 8) for p in D])); planken(g, V, 11, 2, 3, x=c+5.5); pl(g, onder_dak(c, L, 12).intersection(box(200, 0, 360, 371)), -1.4, 2, ZWART)
    pl(g, box(280.4, 334, 285.6, 371), 4, 4); pl(g, Point(283, 363).buffer(2.4, 8), 4.6, 2, ZWART)
    for v, u, d in (((240, 370.6, 326, 374), 8, 14), ((250, 374, 316, 381), 3, 8), ((250, 381, 316, 384), 5, 9)): pl(g, box(*v), u, d)
    for i in range(8): [pl(g, lat((251+8.1*i+a, 380.6), (251+8.1*i+8.1-a, 374.4), 1.2), 3.8, 1) for a in (0, 8.1)]
    pl(g, golfrand((250, 384), (316, 384), 3.6, 7.4, 1.8), 2, 3)
    for s in (-1, 1): x = c-1+s*36.4; pl(g, box(x-4.4, 374, x+4.4, 520), 0, 9); pl(g, box(x-5.4, 376, x+5.4, 380), 1.6, 5); pl(g, box(x-1.4, 384, x+1.4, 516), .7, 1); pl(g, box(x-5.4, 399, x+5.4, 402), 1.4, 5)
    vens(g, (250, 388, 315, 516), 4, -2, d=5, glas=0); pl(g, box(254, 440, 311, 455), -2.6, 4); [pl(g, box(254, y, 311, y+1.6), -1.4, 2) for y in (441, 446.6, 452.6)]; pl(g, box(254, 500, 311, 512), -2.6, 4); [pl(g, box(257+13.6*i, 502.4, 267+13.6*i, 509.6), -1.8, 1.6) for i in range(4)]; pl(g, box(250, 388, 315, 516), -7, 1.4, ZWART)
    for y0, y1 in ((392, 440), (455, 500)): pl(g, box(254, y0, 311, y1), -5, 1, GLAS); ruitlood(g, (254, y0, 311, y1), 9.5, 9.5, -4.6, 1)
    pl(g, box(236, 516, 329, 521), 5, 12); wangen(g, c, 40, 384, 521, A, 9, 8)
    hals(g, c, U+1, [(3, 336), (3, 322), (2.6, 316), (2.6, 280), (5.4, 277), (5.4, 274.6), (2.6, 272), (2.2, 252), (6, 249.6), (13, 246.6), (13, 244.6), (3, 243), (2.2, 236), (2.2, 232), (6.4, 229.6), (6.4, 226), (2.2, 224), (2, 217), (3.8, 213.6), (2, 210), (.6, 207)], HOUT)


# --- Fig. 4: een kapel boven een galerij -------------------------------------------------------
def fig_4(g):
    c, L, Z = 566, [(0, 181), (107, 372)], 30; A = achter(372, .6, 36)
    V = Polygon([(397, 372), (395, 330), (403, 290), (410, 255), (425, 225), (440, 200), (470, 182), (500, 168), (545, 154), (590, 154), (660, 172), (700, 195), (722, 235), (735, 285), (741, 340), (741, 372)]).difference(Polygon([(c, 184), (c+105, 373), (c-105, 373)]))
    dakstuk(g, V, A, 26, 15, 'ruit'); kap(g, c, L, 40, A, 8, 7.4, nok=1.8)
    # windveren met een kantwerk van gaten en bolletjes
    pl(g, strook_dak(c, L, .4, 4), 42, 5); pl(g, strook_dak(c, L, 4, 9), 40, 4); l = math.hypot(*[a-b for a, b in zip(L[1], L[0])]); n = ((L[1][0])/l, (L[1][1]-L[0][1])/l); f = lambda t, d, s: (c+s*(n[0]*t-n[1]*d), L[0][1]+n[1]*t+n[0]*d); G, H_ = [], []
    for s in (-1, 1):
        for i in range(14): t = 44+12.6*i; H_ += [Point(f(t, 15, s)).buffer(3.6, 8), Point(f(t+6.3, 21.4, s)).buffer(2, 6)]; G += [Point(f(t, 22, s)).buffer(4.6, 8), Point(f(t+6.3, 28, s)).buffer(3, 8)]
    B = onder_dak(c, L, 8.6).intersection(box(400, 0, 730, 246)); kant = strook_dak(c, L, 8.6, 22).union(unary_union(G)).union(B).union(Polygon([(c, 240), (c+36, 276), (c+30, 284), (c, 254), (c-30, 284), (c-36, 276)])).buffer(0).intersection(onder_dak(c, L, 8.6)).difference(unary_union(H_+[Point(c, 226).buffer(9, 16)])); pl(g, kant, 38, 3)
    kring(g, c, 226, 12, 8.6, 38, 2.4); [pl(g, drieblad(c+s*17, 238, 4.6), 38.6, 1, ZWART) for s in (-1, 1)]; pl(g, drieblad(c, 253, 5.6, 180), 38.6, 1, ZWART)
    # de gevel onder de kap: stijlen, schoren en een deur met ronde ruitjes
    kruis_ = box(563.4, 272, 568.8, 300).union(box(556, 282.6, 577, 288.6)); M = box(398, 380, 741, 474).union(onder_dak(c, L, 6).intersection(box(400, 196, 730, 382))); deur_ = box(535, 330, 597, 474); pl(g, M, -1.4, 6, WIT, [deur_, kruis_]); pl(g, kruis_.buffer(2), -4, 3, ZWART); [pl(g, box(x-4.6, 268, x+4.6, 474), 0, 8) for x in (530.4, 601.6)]
    pl(g, box(526, 323.6, 606, 331), .4, 8)
    for s in (-1, 1): X = c+s*35.4; pl(g, lat((c+s*28, 280), (c+s*6, 326), 7.4).intersection(box(400, 268, 720, 323.6)), -.4, 6); pl(g, lat((X+s*4, 384), (X+s*50, 299), 7).intersection(onder_dak(c, L, 6)).intersection(box(*sorted((X+s*4.6, X+s*90))[:1], 300, sorted((X+s*4.6, X+s*90))[1], 379)), -.4, 6); pl(g, box(min(X+s*4.6, X+s*70), 377, max(X+s*4.6, X+s*70), 386), 0, 7)
    pl(g, deur_, -10, 2, ZWART); pl(g, box(535, 330, 597, 342), -3, 5); pl(g, box(562, 342, 570, 474), -3, 5)
    for a in (535, 570):
        vens(g, (a, 342, a+27, 440), 3, -4, d=4.4, glas=0); pl(g, box(a+3, 345, a+24, 437), -7.4, 1, GLAS); pl(g, box(a, 440, a+27, 474), -5, 4)
        pl(g, unary_union([kringlijn_(a+8.2+10.6*i, 350.4+10.3*j, 4.6, 1) for i in range(2) for j in range(9)]+[box(a+3, 345+10.3*j, a+24, 345.8+10.3*j) for j in range(1, 9)]+[box(a+13.1, 345, a+13.9, 437)]), -6.6, 1, LOOD)
    # de gootrand met uitgezaagde schorten, de galerij met kruisen en bloembakken
    for a, e in ((396, 464), (668, 743)):
        balk(g, a, e, [(35, 370), (41, 370), (42, 374), (40, 377), (35, 377)], LOOD); m = round((e-a)/12); s = (e-a)/m; q = golfrand((a, 377), (e, 377), s*.46, s, 14).difference(unary_union([Polygon([(a+s*(i+.5), 378.6), (a+s*(i+.86), 384), (a+s*(i+.5), 389.4), (a+s*(i+.14), 384)]) for i in range(m)])); pl(g, q, 38, 3)
    for x in (434.8, 482.4, 645.4, 692.6): pl(g, box(x-4.8, 377, x+4.8, 474), Z+4, 10); balk(g, x-3, x+3, [(0, 378), (34, 378), (34, 386), (0, 386)], HOUT)
    X = [396, 434.8, 482.4, 563.9, 645.4, 692.6, 741]
    pl(g, box(396, 426, 741, 434), Z+3, 8); pl(g, box(396, 466, 741, 473), Z+3, 8); pl(g, box(560, 434, 568, 466), Z+2, 6)
    for i, (a, e) in enumerate(zip(X, X[1:])):
        R = [(a, e)] if e-a < 60 else [(a, (a+e)/2), ((a+e)/2, e)]
        for p, q in R: k = box(p, 434, q, 466); pl(g, lat((p, 432), (q, 468), 6).intersection(k), Z+1.6, 5); pl(g, lat((p, 468), (q, 432), 6).intersection(k), Z+1.2, 5)
    pl(g, box(392, 473, 743, 481), Z+8, 44); pl(g, box(396, 481, 736, 500), 0, 6)
    for i in range(9): x = 424+35.2*i; balk(g, x-5, x+5, [(0, 481), (Z+5, 481), (Z+5, 487), (Z+1, 492), (Z-8, 494), (0, 498)], HOUT)
    pl(g, box(392, 500, 738, 503), 3, 9); planken(g, box(392, 503, 738, 522), 4.75, 0, 5, liggend=1); rng = random.Random(4); pl(g, box(508, 446, 638, 462), Z+15, 11)
    for i in range(150):
        x = 506+134*rng.random(); y = 446-(14+22*abs(math.sin((x-506)/134*math.pi*2)))*rng.random(); bol(g, x, y, 2.6+1.6*rng.random(), 3.4+2*rng.random(), draai=rng.randrange(180), hoog=3, uit=Z+4+10*rng.random(), punt=1, mat=GROEN_); i % 5 or bol(g, x, y-3, 2.6, 2.6, hoog=2.4, uit=Z+14, mat=PAN)


def kringlijn_(x, y, r, b): return Point(x, y).buffer(r+b/2, 6).difference(Point(x, y).buffer(r-b/2, 6))


# --- Fig. 5, 6 en 7 ----------------------------------------------------------------------------
def fig_5(g):
    c, U = 850, 7; A = achter(275, .9); L = [(0, 239), (28.4, 275)]; dakstuk(g, box(808, 236, 893, 281), A, 9, 6); kap(g, c, L, U, A, 0, 0, LOOD, nok=1); pl(g, strook_dak(c, L, .2, 5), U+1, 4); b = poort(838.6, 861.4, 268, 263, 253); pl(g, onder_dak(c, L, 4.6).intersection(box(800, 0, 900, 272)), 1, 5, HOUT, [b]); pl(g, b, -2, 1, GLAS); pl(g, b.buffer(1), -4, 1.4, ZWART); pl(g, b.buffer(1.6, join_style=2).intersection(box(800, 0, 900, 268)), 2, 2, HOUT, [b])
    pl(g, box(849.4, 253, 850.6, 268), -1, 2); pl(g, box(834, 268, 866, 271), 5, 7); piron(g, c, 3, [(1.8, 243), (1.8, 239), (4.6, 236.6), (4.6, 235), (1.8, 233), (1.4, 230), (5, 227.6), (5, 225.4), (1.4, 223), (1.2, 216), (2.8, 212), (1, 208), (.4, 192)])


def fig_6(g):
    c, U = 154, 7; A = achter(505, .8); L = [(0, 432), (24, 496), (33.4, 503)]; dakstuk(g, box(116, 428, 188, 512), A, 9, 7); kap(g, c, L, U, A, 7, 6, nok=1.2); T = [(0, 432), (24, 496)]; pl(g, strook_dak(c, L, .2, 3), U+2, 4); pl(g, strook_dak(c, T, 3, 8), U, 4)
    r = Point(c, 484).buffer(9, 16); k = Polygon([(c, 449), (c+4.4, 463), (c-4.4, 463)]); pl(g, onder_dak(c, T, 6).intersection(box(100, 0, 200, 503)), 1, 5, HOUT, [r, k]); kring(g, c, 484, 11.6, 8.8, 1, 2); pl(g, r, -2, 1, GLAS); pl(g, r.union(k).buffer(1.4), -4, 1.4, ZWART); pl(g, box(c-1, 475, c+1, 493), -1, 2)
    for y in (464, 468): pl(g, onder_dak(c, T, 6).intersection(box(100, y-.8, 200, y+.8)), 2.2, 2)
    pl(g, onder_dak(c, T, 6).intersection(box(100, 495.4, 200, 498)), 2.4, 3); pl(g, box(120, 502.4, 188, 505.6), 10, 13)
    piron(g, c, 3, [(1.8, 436), (1.8, 426), (5, 423), (5, 421), (1.8, 419), (1.4, 414), (3.4, 411), (1.4, 408), (1.4, 404), (6.4, 402), (6.4, 400), (1.2, 398), (1, 390), (.4, 377)])


def fig_7(g):
    c, U = 849, 16; A = achter(522, .6); L = [(0, 308), (62, 379)]; dakstuk(g, box(789, 330, 909, 528), A, 12, 10); kap(g, c, L, U, A, 9, 8)
    for a, b, u, d in ((.3, 4, 2, 5), (4, 9.4, 0, 5), (9.4, 13, -3, 4), (13, 18, -5, 4)): pl(g, strook_dak(c, L, a, b), U+u, d)
    for s in (-1, 1): pl(g, Polygon([(c+s*x, y) for x, y in vl((62, 380), (55, 372), [(56, 366), (58, 359), (62.4, 353)], (62.4, 359), (60.6, 363), (62.8, 366))]).buffer(0), U+3, 7)
    pl(g, onder_dak(c, L, 17).intersection(box(780, 0, 920, 378)), 1, 5); pl(g, box(843.4, 330, 854.6, 377).intersection(onder_dak(c, L, 17)), 5, 5); pl(g, box(846, 338, 852, 374), 6, 2)
    for s in (-1, 1): X = c+s*19; g.krul(X, 361, 7, 1, 3, s, 90, HOUT); [bol(g, X+s*a, y, 2, 5, draai=s*w, hoog=1.8, uit=1, punt=1, mat=HOUT) for a, y, w in ((-7, 348, 40), (9, 370, 80), (-10, 367, 10))]
    K = Polygon(vl((c-3, 312), (c-3.4, 306), [(c-9.6, 304), (c-9.4, 299), (c-5, 299.6)], [(c-3.4, 297), (c-6, 293), (c-4, 289.6), (c-1.4, 288.6)], (c, 285), [(c+1.4, 288.6), (c+4, 289.6), (c+6, 293), (c+3.4, 297)], [(c+5, 299.6), (c+9.4, 299), (c+9.6, 304)], (c+3.4, 306), (c+3, 312))).buffer(0); pl(g, K, U+2, 5); bol(g, c, 295, 1.8, 5, hoog=1.6, uit=U+2, punt=1, mat=HOUT); [bol(g, c+s*5, 302, 2.6, 1.6, hoog=1.4, uit=U+2, mat=HOUT) for s in (-1, 1)]
    for v, u, d in (((801, 377, 897, 380.4), 9, 16), ((812, 380.4, 886, 386), 3, 9)): pl(g, box(*v), u, d)
    for x in (809.4, 888.6):
        for v, u in (((x-8, 380.4, x+8, 384), 7), ((x-6.6, 384, x+6.6, 388), 5), ((x-5.4, 388, x+5.4, 498), 2)): pl(g, box(*v), u, u+8)
        [pl(g, box(x-e-.8, 394, x-e+.8, 492), 2.6, 1) for e in (-3, 0, 3)]
    vens(g, (815, 386, 883, 498), 5, -1, d=5, glas=0); pl(g, box(843, 391, 855, 493), -1.4, 5); pl(g, box(846.4, 393, 851.6, 491), 0, 2); pl(g, box(815, 386, 883, 498), -8, 1.4, ZWART)
    for a in (820, 855): pl(g, box(a, 391, a+23, 493), -5, 1, GLAS); ruitlood(g, (a, 391, a+23, 493), 11.5, 17, -4.4, 1); [pl(g, box(a, 391+17*i-.5, a+23, 391+17*i+.5), -4.8, 1, LOOD) for i in range(1, 6)]
    for v, u in (((794, 498, 904, 503), 9), ((798, 503, 900, 507), 7), ((801, 507, 897, 510), 5), ((818, 510, 880, 521), 1), ((802, 510, 818, 523), 4), ((880, 510, 896, 523), 4)): pl(g, box(*v), u, u+9)
    wangen(g, c, 45, 386, 522, A, 9, 8)


# --- Fig. 8: een kapel over hoek ----------------------------------------------------------------
def fig_8(g):
    c, u, a = 975, -6, 18.4; A = achter(524, .6); dakstuk(g, Polygon([(925, 398), (1035, 398), (1037, 440), (1049, 465), (1048, 500), (1030, 527), (905, 527), (905, 470), (915, 425)]), A, 10, 6.4)
    q = 2**.5; spits_h(g, c, u, 4, [(1.4/q, 366), (11/q, 400), (16/q, 420), (25/q, 438), (35/q, 446.4)], 6, 5, draai=45); romp(g, c, 4, [(35/q, 446.4), (35/q, 448), (31/q, 449), (28/q, 451)], HOUT, 45, u); romp(g, c, 4, [(a-3, 448), (a-3, 507)], HOUT, 45, u)
    def zijde(h):
        vens(h, (-a+.1, 450, a-.1, 498), 4, 0, (), (473,), 2, 3, 0); pl(h, box(-a+4, 454, a-4, 494), -2.2, .8, GLAS); pl(h, box(-.7, 454, .7, 494), -.6, 1.6)
    wanden(g, c, a, zijde, (45, 135, 225, 315), u); romp(g, c, 4, [(a+1, 498), (a+2.6, 499), (a+2.6, 502), (a+1, 504), (a, 507)], HOUT, 45, u); romp(g, c, 4, [(a, 507), (a*.5, 516), (.4, 524)], LEI, 45, u)
    piron(g, c, u, [(2, 372), (3.6, 367), (1.8, 363), (1.6, 361), (4, 358), (1.6, 355), (1.6, 352), (7, 350.6), (7, 349), (1.6, 347), (3, 342), (1.4, 339), (3.4, 334.6), (1.2, 331), (1.2, 326), (3.6, 322), (1, 318), (1, 292), (2.6, 286), (.4, 279)])


# --- Fig. 10 -------------------------------------------------------------------------------------
def fig_10(g):
    c, U = 715.5, 14; A = achter(705, .6); L = [(0, 584), (45, 621)]
    dakstuk(g, Polygon([(690, 532), (745, 532), (770, 545), (785, 560), (791, 600), (792, 660), (786, 700), (765, 726), (675, 726), (645, 712), (634, 680), (632, 600), (640, 560), (660, 540)]), A, 7, 9.4, 'rond', PAN); kap(g, c, L, U, A, 7, 7, PAN, 'rond', nok=1.2)
    for s in (-1, 1): pl(g, LineString([(c-s*25, 556), (c-s*17, 566), (c, 582.6), (c+s*46, 621)]).buffer(3.2, cap_style=2, join_style=1), U+(6.6 if s > 0 else 3.2), 3.2); pl(g, Polygon([(c-s*21, 563), (c-s*30, 562), (c-s*25, 552), (c-s*17, 556), (c-s*14, 552), (c-s*15, 562)]), U+(6.6 if s > 0 else 3.2), 3.2)
    g.knop(c, 583, 2.4, [(0, 0), (0, 1), (1.4, 1.8), (2.4, 2)], U+6.6, STAAL); pl(g, onder_dak(c, L, 5).intersection(box(660, 0, 770, 617)), 1, 5); pl(g, kringlijn_(c, 597, 5, 2), 2.4, 2); bol(g, c, 597, 2.4, 2.4, hoog=2, uit=1, mat=HOUT)
    for s in (-1, 1): g.krul(c+s*9, 609, 5, 1, 2.4, s, 90, HOUT); bol(g, c+s*20, 612, 2, 6, draai=s*70, hoog=1.8, uit=1, punt=1, mat=HOUT)
    for v, u in (((682, 616, 749, 620), 10), ((685, 620, 746, 623), 7), ((692, 623, 739, 629), 1)): pl(g, box(*v), u, u+8)
    for x in (687.4, 743.6): pl(g, box(x-4.6, 623, x+4.6, 664), 4, 11); pl(g, box(x-1.4, 630, x+1.4, 660), 4.8, 1.4); pl(g, box(x-5.4, 624, x+5.4, 628), 5.6, 3)
    r = Point(714.6, 647).buffer(13.4, 20); pl(g, box(692, 629, 739, 664), 0, 6, HOUT, [r]); kring(g, 714.6, 647, 15.6, 13.2, 0, 2.2); latten(g, r, 4.4, -1.4); rand_78(g, box(694, 630.4, 735.4, 663), 2, 0, 1.4); [g.knop(714.6+sx*17, 647+sy*13.6, 2, [(0, 0), (0, .8), (2, 1.2)], 0, HOUT) for sx in (-1, 1) for sy in (-1, 1)]
    pl(g, box(681, 664, 750, 672), 10, 17); pl(g, box(684, 672, 747, 676), 7, 14); pl(g, box(682, 676, 749, 680), 9, 16)
    pl(g, Polygon(vl((686, 680), [(686, 692), (690, 699), (697, 700), (702, 695)], [(706, 700), (711, 702), (715.5, 706), (720, 702), (725, 700)], [(729, 695), (734, 700), (741, 699), (745, 692)], (745, 680))).buffer(0), 3, 8); [(g.krul(c+s*13, 690, 5, 3, 2.6, s, 90, HOUT), g.krul(c+s*23.6, 688, 4, 3, 2.4, -s, 90, HOUT)) for s in (-1, 1)]; bol(g, c, 692, 2.6, 6, hoog=2, uit=3, punt=1, mat=HOUT)
    wangen(g, c, 32.6, 623, 700, A, 7, 7, mat=PAN)


# --- Fig. 12: een kapel met een ver overstekende kap --------------------------------------------
def fig_12(g):
    c, U = 279.4, 62; A = achter(1077, .45); L = [(0, 661), (115.6, 881)]; onder = lambda a: onder_dak(c, L, a)
    dakstuk(g, box(172, 760, 388, 1084), A, 16, 14); kap(g, c, L, U, A, 13, 11, nok=2.2); pl(g, strook_dak(c, L, .4, 6), U+2, 4); pl(g, strook_dak(c, L, 6, 15), U, 5)
    rond_ = Point(c, 754).buffer(15, 20); b = Polygon([(c+45*math.cos(w), 852-47*math.sin(w)) for w in (math.pi*i/36 for i in range(37))]+[(c-45, 862), (c+45, 862)]); gord = [box(209, 814, 223, 830), box(335.8, 814, 349.8, 830)]
    V = onder(15).intersection(box(200, 716, 359, 873)).difference(unary_union([rond_, b, box(196, 811, 229, 835), box(330, 811, 364, 835)])); planken(g, V, 20.5, 48, 5, x=c+10); kring(g, c, 754, 17.4, 14.8, 48, 1.6)
    drie = unary_union([drieblad(x, y, 7.4) for x, y in ((263, 812), (296, 812), (255, 833), (c, 833), (304, 833), (243, 851), (265, 851), (294, 851), (316, 851))]); pl(g, b, 44, 3, HOUT, [drie]); pl(g, b.union(rond_), 40, 1.4, ZWART); pl(g, onder(15).intersection(box(216, 700, 343, 716)), 40, 1.4, ZWART)
    for v in (*gord, box(273, 695, 286, 709)): a, y0, e, y1 = v.bounds; bk(g, v, U-6, A(y0)+2, HOUT); bk(g, box(a+.4, y0+.4, e-.4, y1-.4), U-5.4, U-6.4, KOPS)
    balk(g, 206, 353, [(0, 866), (52, 866), (56, 872), (56, 878), (50, 886), (0, 886)], HOUT); pl(g, box(224, 864, 335, 872), 51, 6); hals(g, c, U-6, [(4.6, 664), (4.6, 645), (4, 641), (.6, 637.6)], HOUT)
    for x in (215, 336.6):
        pl(g, box(x-9, 886, x+9, 1064), 0, 14); balk(g, x-7, x+7, [(0, 886), (46, 886), (46, 892), (38, 900), (22, 910), (12, 926), (9, 938), (0, 940)], HOUT); [pl(g, box(x-5, 942, x+5, y), .8, 1.4) for y in (1046,)]
    S = unary_union([v for x in (258.6, 292.4) for v in (box(x-2, 896, x+2, 976), drieblad(x, 895, 8), Point(x, 937).buffer(4.4, 8), drieblad(x, 978, 8, 180))]); planken(g, box(224, 886, 328, 1056).difference(S), 17.3, -9, 4, x=c); pl(g, box(224, 886, 328, 1056), -15, 1.4, ZWART); pl(g, box(224, 1055, 328, 1064), -4, 8); pl(g, box(224, 886, 328, 891), -6, 4)
    pl(g, box(205, 1064, 346, 1077), 5, 19); wangen(g, c-3.6, 70, 886, 1077, A, 13, 12)


def fig_12a(g):
    """De doorsnede over het midden: rechts steekt de kap over de deur heen, links is de tekening afgesneden."""
    x0 = 72; W = 115.6; P = [(x0, 0, 661), (157, 0, 661), (157, -W, 881), (x0, -W, 881)]
    def huid(q, f):
        v = Polygon([f(p) for p in P]); a, b, c, d = v.bounds; n = 14; q.vlak(v, 1.4, .2, LEI); [q.vlak((a, b+(d-b)*i/n+.3, c, b+(d-b)*(i+1)/n-.3), -.2, 3, HOUT) for i in range(n)]
    opvlak(g, P, huid, (0, -1)); sn(g, (x0, 661, 157, 668), 4); pl(g, box(x0, 696, 152, 706), 0, 7); sn(g, (x0, 668, 140, 684), 3)
    dwarsdelen(g, 152, [(0, 668), (0, 684), (106, 881), (W-1, 881), (4, 668)], 5); dwarsdelen(g, 136, Polygon([(0, 716), (22, 716), (78, 822), (78, 873), (0, 873)]).difference(Polygon([(-1, 805), *[(45*math.sin(w), 852-47*math.cos(w)) for w in (math.pi/2*i/12 for i in range(13))], (45, 862), (-1, 862)])).difference(Point(0, 754).buffer(15, 16)), 5)
    for x, d in ((80, 8), (100, 6), (120, 6)): pl(g, box(x, 700, x+d, 862).intersection(box(0, 725 if x == 80 else 684, 200, 900)), -40 if x > 80 else -30, 6)
    sn(g, (78, 860, 91, 873), 60); sn(g, [(91, 862), (154, 862), (154, 874), (147, 888), (91, 888)], 74); pl(g, Polygon([(91, 918), (131, 888), (141, 888), (133, 896), (112, 916), (102, 926), (91, 938)]), -56, 14)
    pl(g, box(74, 873, 90, 1064), -54, 18); sn(g, (79, 888, 84, 1056), 50); sn(g, (76, 1055, 86, 1063), 50); sn(g, [(75, 1063), (91, 1063), (97, 1077), (75, 1077)], 70); halfrond_voor(g, 149, 0, [(4.6, 664), (4.6, 645), (4, 641), (.6, 637.6)], HOUT); pl(g, box(66.4, 661, 71.6, 1077), 0, 74, WIT)


# --- Fig. 13: een kapel met snijwerk -------------------------------------------------------------
def fig_13(g):
    c, U = 563.5, 20; A = achter(1078, .5); L = [(0, 646), (131, 790)]; S = lambda P: Polygon(P).buffer(0); T = lambda P, s: P if s < 0 else spiegel_208(c, P)
    dakstuk(g, box(428, 790, 699, 1086), A, 16, 14); kap(g, c, L, U, A, 13, 11, nok=2)
    for a, b, u, d in ((.3, 4, 3, 6), (4, 10, 0, 5), (10, 14, -5, 5), (14, 21, -2, 6)): pl(g, strook_dak(c, L, a, b), U+u, d)
    waai = Polygon([(c-2+60*math.cos(w), 779-62*math.sin(w)) for w in (math.pi*i/40 for i in range(41))]); B = onder_dak(c, L, 19, 0).intersection(box(440, 0, 690, 792)).union(S([(476, 788), (651, 788), (651, 809), (476, 809)])); B = B.intersection(S(vl((476, 812), (476, 800), [(474, 792), (468, 788), (458, 787)], (440, 787), (440, 600), (687, 600), (687, 787), [(669, 787), (659, 788), (653, 792)], (651, 800), (651, 812)))); pl(g, B, 2, 8, HOUT, [waai, box(502, 786, 623, 812)])
    pl(g, waai.buffer(3).intersection(box(400, 0, 700, 779)), 3.6, 3, HOUT, [waai]); pl(g, waai, -5, 2, HOUT); pl(g, Point(c-2, 772).buffer(1), -4, 1)
    for i in range(13): w = math.pi*(i+.5)/13; steel(g, [(c-2+r*math.cos(w), 777-r*math.sin(w)) for r in (13, 25, 38, 52)], 1.4, 3.4, -4.4, 1.2, HOUT)
    g.knop(c-2, 772, 11, [(0, 0), (0, 3), (2, 4), (5, 2.4), (7, 5), (11, 6)], -4.4, HOUT); kring(g, c, 694, 10, 7, 2, 2.6); [bol(g, c+4*math.sin(w), 694-4*math.cos(w), 1.4, 3, draai=math.degrees(w), hoog=1.8, uit=2, mat=HOUT) for w in (math.pi/3*i for i in range(6))]; [bol(g, c+s*a, y, 1.8, r, draai=s*w, hoog=2, uit=2, punt=1, mat=HOUT) for s in (-1, 1) for a, y, r, w in ((12, 704, 7, 70), (7, 683, 4, 40))]
    for v, u in (((500, 779, 625, 787), 5), ((502, 787, 623, 803), 0), ((501, 803, 624, 809), 3)): pl(g, box(*v), u, u+8)
    for i in range(8): x = 510.6+15*i; [bol(g, x+3*math.sin(w), 795-3*math.cos(w), 1.4, 2.6, draai=math.degrees(w), hoog=1.6, uit=0, mat=HOUT) for w in (math.pi/2*j for j in range(4))]; pl(g, box(x+6.8, 788, x+8.2, 802), .6, 1)
    # stijlen met een gesneden kapiteel en een voluut aan de voet
    for s in (-1, 1):
        x = c+s*73.5
        for v, u in (((-12, 808, 12, 845), 3), ((-13, 807, 13, 811), 6), ((-18, 845, 18, 849), 10), ((-15, 849, 15, 866), 5), ((-14, 866, 14, 871), 8), ((-10.4, 871, 10.4, 1009), 3), ((-12.4, 1008, 12.4, 1030), 5)): pl(g, box(x+v[0], v[1], x+v[2], v[3]), u, u+10)
        for y in (816, 826, 836): [bol(g, x+a, y, 2.4, 4, draai=a*4, hoog=2.4, uit=3, mat=HOUT) for a in (-7, 0, 7)]
        [bol(g, x+a, 857.6, 2.6, 5.6, hoog=2.6, uit=5, mat=HOUT) for a in (-10, -3.4, 3.4, 10)]; [pl(g, box(x+a-.9, 878, x+a+.9, 1002), 3.7, 1) for a in (-5, 5)]
        sil = T(S(vl((478, 920), [(476, 928), (469, 934.6), (462, 937), (459, 943), (462, 949), (468, 950.6), (473, 948)], (474, 955), [(467, 957), (461, 960), (462, 965), (468, 967), (474, 966)], [(473, 975), (466, 984), (457, 991)], [(456, 986), (451, 984), (448, 987), (450, 992)], [(441, 1002), (434, 1014), (436, 1024), (444, 1030)], (478, 1030))), s); pl(g, sil, 2, 9)
        m = lambda x: x if s < 0 else 2*c-x; g.krul(m(457), 1011, 15.4, 2, 5, s, 90, HOUT); g.krul(m(467), 943, 7, 2, 4, s, 90, HOUT); [bol(g, m(a), y, 1.8, r, draai=(w if s < 0 else -w), hoog=2.4, uit=2, punt=1, mat=HOUT) for a, y, r, w in ((470, 996, 8, 60), (467, 989, 8, 40), (464, 982, 7, 25), (443, 1006, 8, 25), (469, 961, 4, 80))]
        # draken op de voet van de windveren
        kop = T(S(vl((466, 770), [(462, 758), (454, 752), (446, 746), (440, 745)], (441.6, 734), (434.6, 742), (431.6, 732), (429, 744), [(423, 751), (420, 758), (421, 762)], [(424, 764), (426, 768.4), (430, 767)], [(430, 763), (437, 762), (440.6, 768), (439, 775)], [(432, 779), (423, 777.6), (421, 780), (430, 783), (438, 782)], (447, 790))), s); pl(g, kop, U+3.4, 8)
        for P, r0, r1 in ((((452, 757), (462, 752), (470, 744), (473, 736), (470, 730.6), (465.6, 732), (466.6, 735.6)), 2.4, 1.2), (((446, 777), (438, 786), (431, 792), (422, 793.6), (415, 790), (415, 785.4), (419, 785)), 2.4, 1), (((447, 750), (440, 756), (443, 764), (447, 771)), 1.6, 1.2)): steel(g, vloei([(m(a), y) for a, y in P], 4), r0, r1, U+1.6, 1.2, HOUT)
        bol(g, m(430), 754, 1.6, 1.2, hoog=2.4, uit=U+3.4, mat=HOUT); [bol(g, m(a), y, 1.4, 4, draai=(w if s < 0 else -w), hoog=2, uit=U+3.4, punt=1, mat=HOUT) for a, y, w in ((445, 752, -60), (452, 758, -55), (446, 762, -30), (424, 758, 30))]
        # het krulwerk naast de topvaas
        zij = T(S(vl((562, 640), (562, 616), (554, 617), [(546, 618), (538, 622), (535.6, 630), (538, 640), (537, 652), (538, 660)], [(536, 664), (530, 663), (530, 668), (536, 670)], [(545, 662), (553, 652)], (562, 650))), s); pl(g, zij, U+1, 7); g.krul(m(546), 628, 8, U+1, 4, s, 90, HOUT); bol(g, m(543), 643, 2, 6, hoog=2.4, uit=U+1, punt=1, mat=HOUT)
    pl(g, box(c-3.4, 612, c+3.4, 649), U+.6, 6); hals(g, c, U-2, [(9, 622), (12, 616), (12, 613), (9, 611), (16, 607), (15, 603), (8, 601), (4, 598), (4, 590), (9, 586), (10, 578), (10, 570), (7, 562), (3, 558), (.4, 556)], HOUT)
    for j in range(5): [rondom_as(g, c, U-2, 60*i+30*(j % 2), lambda j=j: bol(g, c, 583-5*j, 3, 3.4, hoog=1.8, uit=U-2+(9.4, 9.6, 9.4, 8.2, 5.6)[j], mat=HOUT)) for i in range(6)]
    for a in range(4): rondom_as(g, c, U-2, 90*a, lambda: (steel(g, vloei([(c+3, 604), (c+5, 595), (c+11, 591), (c+13, 593.6)], 3), 2.4, 1.2, U-2, 1, HOUT), steel(g, vloei([(c+9, 614), (c+15, 611), (c+17.4, 606), (c+14, 603)], 3), 2.2, 1.2, U-2, 1, HOUT)))
    vens(g, (502, 809, 625, 1030), 4, -4, (c,), (875,), 2.4, 5); wangen(g, c, 84, 809, 1056, A, 13, 12)
    pl(g, box(431, 1030, 696, 1040), 24, 34); pl(g, box(435, 1040, 692, 1043), 15, 25); pl(g, box(433, 1043, 694, 1054), 19, 29); pl(g, box(441, 1054, 686, 1059), 10, 20); pl(g, box(441, 1059, 686, 1078), 3, 8); X = [441, *[e for i in range(10) for e in (455.6+22.6*i, 464.6+22.6*i)], 686]; [pl(g, box(a, 1059, e, 1078), 10, 9) for a, e in zip(X[::2], X[1::2])]; [pl(g, box(a, 1059.4, e, 1077), 3.8, 1, ZWART) for a, e in zip(X[1::2], X[2::2])]


# --- Fig. 14: een kapel met een wolfseind ---------------------------------------------------------
L_14 = [(0, 680), (124, 850)]


def fig_14(g):
    c, U = 846, 38; A = achter(1080, .5); on = lambda a: onder_dak(c, L_14, a)
    dakstuk(g, box(738, 850, 955, 1088), A, 16, 14); wolf(g, c, 27, 673, 717, U, 48, A, 9, 6.6); kap(g, c, [(27, 717), (124, 850)], U, A, 13, 11); laag_ = lambda a, b: strook_dak(c, L_14, a, b).intersection(box(700, 716, 999, 900))
    pl(g, laag_(.4, 5), U+2, 5); pl(g, laag_(5, 13), U, 4); pl(g, on(12).intersection(box(820, 717, 872, 735)), 26, 6); pl(g, box(821, 716, 871, 719.6), U+3, 6)
    G = [drieblad(c+1, 755, 7), drieblad(c-26, 782, 7), drieblad(c+27, 782, 7), Point(c+1, 782).buffer(10.6, 16), *[Point(x, 810).buffer(6.4, 12) for x in (806, 834, 860, 887)]]; haak = [LineString(vloei([(797, 810), (791, 814), (789, 821), (794, 824), (798, 821)], 3)).buffer(1.6), LineString(vloei([(896, 810), (902, 814), (904, 821), (899, 824), (895, 821)], 3)).buffer(1.6)]
    G = unary_union(G+haak); V = on(12).intersection(box(730, 735, 970, 833.6)); planken(g, V.difference(G), 15.4, 20, 4, x=c+1+7.7); pl(g, V.buffer(-3), 14, 1.6, ZWART); kring(g, c+1, 782, 12.4, 10.4, 20, 1.6); pl(g, on(8).intersection(box(745, 833.6, 947, 846)), 25, 12)
    hals(g, c, U-48, [(12, 690), (10, 683), (7, 668), (4.4, 650), (3.4, 630)], LOOD); bal(g, c+.5, U-48, 620, 13, LOOD, 2); hals(g, c, U-48, [(3.6, 611), (3.2, 594), (1, 588.6)], LOOD)
    for x in (773, 918):
        pl(g, box(x-8.6, 846, x+8.6, 1064), 0, 14); balk(g, x-7, x+7, [(0, 846), (33, 846), (33, 850), (29, 861), (20, 867), (14, 878), (4, 890), (0, 890)], HOUT); pl(g, box(x-8, 862, x+8, 865), 22, 6); pl(g, box(x-4.6, 900, x+4.6, 1054), .8, 1.4)
    pl(g, box(781, 846, 910, 878), -3, 6); [pl(g, box(781, y, 910, y+h_), u, 5) for y, h_, u in ((850, 3, -1), (858, 3, -1), (877, 4, 2), (883, 4, 0))]
    vens(g, (781, 887, 910, 1040), 5, -5, d=5); pl(g, box(841, 892, 852, 1035), -4.4, 4); pl(g, box(844.6, 892, 848.4, 1035), -3.6, 3); [vens(g, (a, 891, e, 1034), 5, -6, (), (936,), 2.4, 4, 0) for a, e in ((786, 841.4), (851.6, 905))]
    for v, u, d in (((779, 1040, 911, 1046), 3, 9), ((781, 1046, 910, 1056), 0, 6), ((781, 1056, 910, 1063), 3, 9), ((764, 1063, 927, 1080), 4, 16)): pl(g, box(*v), u, d)
    wangen(g, c-.4, 81.6, 846, 1080, A, 13, 12)


def fig_14a(g):
    """De doorsnede over het midden, met de voorkant links; achter het zaagvlak staat de halve kapel."""
    E = 1055; T = 124
    dakschild(g, [(975, 0, 717), (1023, 0, 673), (975, -27, 717)], 9, 6.6, buiten=(-1, 1)); dakschild(g, [(1023, 0, 673), (E, 0, 673), (E, -27, 717), (975, -27, 717)], 9, 6.6, buiten=(0, -1)); dakschild(g, [(975, -27, 717), (E, -27, 717), (E, -T, 850), (975, -T, 850)], 13, 11, buiten=(0, -1))
    sn(g, [(975, 716), (1022, 673), (1026, 678), (982, 719)], 3, LOOD); sn(g, (1022, 671, E, 679.6), 4); sn(g, [(983, 718), (1020, 685), (1023, 689), (988, 721)], 5)
    dwarsdelen(g, 975, [(27, 717), (T, 850), (T-15, 850), (16, 717)], 5); sn(g, (987, 712, 997, 729), 27); sn(g, (990, 729, 995.6, 833), 28); sn(g, (987, 833, 997.4, 847), 88); sn(g, (997.4, 835, 1017, 839), 88); sn(g, (1016, 832, 1028, 846), 84); sn(g, (1013, 862, 1030, 881), 72); sn(g, (1028, 832, E, 836), 84); sn(g, (1028, 852, E, 856), 84)
    pl(g, box(1018, 690, 1028, 832), -30, 8); sn(g, [(1017.6, 706), (1017.6, 660), (1019, 631), (1027, 631), (1028, 660), (1028, 706)], 9); halfrond_voor(g, 1023.6, 0, [(3.4, 634), (9, 631), (12.4, 625), (13, 620), (12.4, 615), (9, 609), (3.6, 606), (3.2, 594), (1, 588.6)], LOOD); sn(g, Point(1023.6, 620).buffer(12.4, 20), .8, HOUT)
    pl(g, Polygon([(980, 846), (980, 850), (984, 861), (993, 867), (999, 878), (1009, 890), (1013, 890), (1013, 846)]), -65, 14); pl(g, box(1013, 881, 1029, 1062), -64, 17); pl(g, box(1022, 881, 1031, 1034), -56, 5); sn(g, (1022, 881, 1031, 890), 56); pl(g, box(1025, 890, 1026.4, 1030), -2, 54, GLAS); pl(g, box(1022, 934, 1030, 938), -2, 54)
    sn(g, [(1017, 1034), (1031, 1030), (1031, 1042), (1017, 1042)], 60); sn(g, (1015, 1042, 1028, 1062), 62); sn(g, (1013, 1062, 1029, 1080), 80); sn(g, (1029, 1050, E, 1059), 80); sn(g, [(985, 1096), (1011, 1079.6), (1013, 1082), (987, 1099)], 82)
    dakschild(g, [(985, 0, 1095.6), (1011.6, 0, 1079), (1011.6, -82, 1079), (985, -82, 1095.6)], 14, 11, buiten=(-1, 1))


# --- Fig. 15 ---------------------------------------------------------------------------------------
def fig_15(g):
    c, U = 273.5, 18; A = achter(1463, .55); L = [(0, 1178), (80, 1294)]; on = lambda a: onder_dak(c, L, a)
    dakstuk(g, Polygon(vl([(150, 1462), (143, 1400), (138, 1340), (136, 1295), (144, 1250), (162, 1212), (192, 1184), (228, 1171)], [(340, 1171), (368, 1186), (398, 1218), (418, 1258), (425, 1300), (418, 1345), (405, 1400), (394, 1462)])).buffer(0), A, 11, 6.4); kap(g, c, L, U, A, 7, 6.4, nok=1.8)
    pl(g, strook_dak(c, L, .4, 5), U+2, 5); pl(g, strook_dak(c, L, 5, 13), U, 4); boog = lambda a, b: Polygon([(c+a*math.cos(w), 1277-b*math.sin(w)) for w in (math.pi*i/30 for i in range(31))]); pl(g, boog(49, 56).intersection(on(10)), 8, 6, HOUT, [boog(42, 49)])
    latten(g, boog(42.4, 49.4).intersection(box(200, 1228, 350, 1276)), 5.6, 1); V = on(10).intersection(box(200, 0, 350, 1276)).difference(boog(48, 55)); pl(g, V, 1, 3, ZWART); pl(g, box(268.6, 1192, 278.4, 1288).intersection(on(10)), 12, 8); pl(g, box(271, 1200, 276, 1280), 13, 2)
    for x in (253, 294): pl(g, box(x-4, 1240, x+4, 1270), 7, 6); bol(g, x, 1273, 4, 4, hoog=5, uit=5, mat=HOUT)
    pl(g, box(225, 1275, 322, 1284), 10, 13); pl(g, box(225, 1284, 322, 1290), 4, 9)
    for y0, y1 in ((1290, 1325), (1383, 1462)):
        for x, b in ((223.4, 4.4), (272.6, 5.6), (321.6, 4.4)): pl(g, box(x-b, y0, x+b, y1), 2, 9); pl(g, box(x-b+1.6, y0+3, x+b-1.6, min(y1-4, y0+36)), 5, 4); bol(g, x, min(y1-4, y0+36), b-1.4, 4, hoog=3, uit=3, mat=HOUT)
        for a, e in ((228, 267), (278.2, 317.2)): vens(g, (a, y0, e, y1), 3, -3, (), (1425,) if y1 > 1400 else (), 4)
    pl(g, box(213, 1328, 330, 1374), 7, 20); leiwand(g, 213, 330, 1328, 1374, 8.6, 9.75, 7.6); [wangen(g, 271.5, 58.5, 1328, 1374, achter(1463, .55), 8, 7, 7)]; pl(g, box(210, 1324, 333, 1328), 12, 24); pl(g, box(207, 1374, 336, 1381), 13, 25); pl(g, box(212, 1381, 331, 1384), 8, 18)
    wangen(g, 272.4, 53.4, 1284, 1326, A, 8, 7); wangen(g, 272.4, 53.4, 1383, 1463, A, 8, 7)
    # het balkonhekje met een schort van kruislatten
    pl(g, box(150, 1460, 392, 1464), 26, 34); pl(g, box(157, 1464, 379, 1474), 24, 6)
    for a, e in ((150, 228), (317, 392)): pl(g, box(a, 1435, e, 1441), 26, 6); n = round((e-a)/12.4); [pl(g, box(a+(e-a)*(i+.5)/n-3.6, 1441, a+(e-a)*(i+.5)/n+3.6, 1460), 24, 3) for i in range(n)]
    for x0, x1 in ((172, 262), (284, 377)): k = box(x0, 1474, x1, 1503); [pl(g, unary_union([LineString([(x0-40+11*i, 1474), (x0-40+11*i+s*29, 1503)]).buffer(1.8, cap_style=2) for i in range(16)]).intersection(k), 22-(1.4 if s > 0 else 0), 1.6) for s in (-1, 1)]; pl(g, k, 6, 2, WIT)
    pl(g, box(262, 1464, 284, 1503), 23, 16); [pl(g, box(265+7*i, 1476, 268+7*i, 1500), 24, 2) for i in range(3)]; hals(g, 273, 22, [(4, 1486), (8, 1480), (9, 1472), (6, 1464), (5, 1458), (8, 1452), (7, 1446), (4, 1440)], HOUT); [bol(g, 273+a, y, 2, 5.6, draai=w, hoog=2.4, uit=22+e, punt=1, mat=HOUT) for a, y, w, e in ((0, 1474, 0, 8), (-5, 1473, -24, 6.4), (5, 1473, 24, 6.4), (0, 1451, 0, 6.6), (-4, 1450, -20, 5.4), (4, 1450, 20, 5.4))]
    hals(g, c, U-3, [(4, 1190), (3.4, 1176), (3, 1171), (8, 1166), (10.4, 1160), (10.4, 1157), (5, 1156), (3.6, 1151), (7.6, 1147), (7.6, 1142), (3.4, 1139), (3, 1127), (5.4, 1124), (5.4, 1121), (3, 1119), (3, 1113), (5.4, 1110), (3, 1107), (4, 1101), (3, 1097), (.6, 1094)], HOUT)


# --- Fig. 16 ----------------------------------------------------------------------------------------
def fig_16(g):
    c, U = 558.5, 24; A = achter(1447, .55); L = [(0, 1164), (121, 1297)]; on = lambda a: onder_dak(c, L, a); X = lambda s, a, e: box(min(c+s*a, c+s*e), 0, max(c+s*a, c+s*e), 9e3); rij = lambda s, a, y0, e, y1: X(s, a, e).intersection(box(0, y0, 9e3, y1))
    dakstuk(g, box(431, 1330, 690, 1446), A, 14, 12); wolf(g, c, 31, 1168, 1198, U, 30, A, 8, 6); kap(g, c, [(31, 1198), (121, 1297)], U, A, 9, 8); la = lambda a, b: strook_dak(c, L, a, b).intersection(box(400, 1199, 700, 1400)); pl(g, la(.4, 4.6), U+2, 5); pl(g, la(4.6, 12), U, 4); pl(g, box(c-34, 1197, c+34, 1201), U+4, 8); pl(g, box(c-29, 1201, c+29, 1205), U, 8)
    # de topgevel: galmlatten in het midden, planken met gaatjes ernaast
    mid = Polygon([(c-23, 1256), (c-23, 1214), *[(c-23+46*i/12, 1214-9*math.sin(math.pi*i/12)) for i in range(1, 12)], (c+23, 1214), (c+23, 1256)]); latten(g, mid, 5.6, 1); pl(g, on(11).intersection(box(c-31, 1200, c+31, 1257)), 3, 5, HOUT, [mid])
    for s in (-1, 1):
        G = unary_union([Point(c+s*41, y).buffer(r, 8) for y, r in ((1234, 2.4), (1242.4, 3), (1252, 2.2))]); planken(g, on(11).intersection(rij(s, 31.4, 1200, 64, 1257)).difference(G), 9, 2, 3, x=c+s*31.4); pl(g, on(11).intersection(rij(s, 33, 1200, 64, 1257)).buffer(-2), -1.6, 1.4, ZWART)
        H_ = unary_union([drieblad(c+s*78, 1280, 4.6), Point(c+s*57, 1272).buffer(2.6, 8)]); q = Polygon([(c+s*a, y) for a, y in [(34, 1291), (34, 1269), *[(36+21*math.sin(w), 1291-22*math.cos(w)) for w in (math.pi/2*i/8 for i in range(1, 9))]]]).buffer(0); planken(g, on(11).intersection(rij(s, 27, 1265, 110, 1289)).difference(q).difference(H_), 10, 2, 3, x=c+s*64); pl(g, on(11).intersection(rij(s, 27, 1265, 100, 1289)).buffer(-2), -1.6, 1.4, ZWART)
        for a, e, y0, y1, u in ((23.6, 31.4, 1206, 1290, 6), (62, 67, 1230, 1290, 4), (23.6, 31.4, 1290, 1326, 3), (62, 69, 1290, 1412, 1), (85, 91, 1298, 1412, 2)): pl(g, on(9).intersection(rij(s, a, y0, e, y1)) if y1 < 1295 else rij(s, a, y0, e, y1), u, u+6)
        for i in range(13): x0, _, x1, _ = rij(s, 69, 1300, 85, 1400).bounds; y = 1324+7*i; balk(g, x0, x1, [(-3+2.6*math.cos(w), y+2.6*math.sin(w)) for w in (math.pi/4*j for j in range(8))], HOUT)
        pl(g, rij(s, 69, 1298, 85, 1412), -7, 2, ZWART); hals(g, c+s*27.5, 0, [(4, 1410), (4, 1404), *[(r, 1402-3.2*i+d) for i in range(23) for r, d in ((3.6, 0), (2.4, -1.6))], (4, 1328), (4, 1322)], HOUT)
        vens(g, rij(s, 31.4, 1326, 62, 1411).bounds, 3, -4, (), (1351,), 3); pl(g, rij(s, 31.4, 1298, 62, 1326), -8, 2, ZWART); pl(g, rij(s, 31.4, 1322, 62, 1327), 0, 5); pl(g, rij(s, 87, 1298, 95, 1412), -2, 3)
    pl(g, box(c-64, 1257, c+64, 1266), 7, 12); pl(g, box(c-24, 1266, c+24, 1290), -3, 2, ZWART); pl(g, on(10).intersection(box(c-103, 1288, c+103, 1294)), 11, 16); pl(g, box(c-92, 1294, c+92, 1299), 7, 12)
    latten(g, box(c-23.6, 1299, c+23.6, 1322), 5.6, 0); pl(g, box(c-23.6, 1321, c+23.6, 1327), 0, 5); vens(g, (c-23.6, 1326, c+23.6, 1411), 3, -4, (), (1351,), 3); pl(g, box(c-2.4, 1329, c+2.4, 1408), -3.4, 3)
    # de drempel, het hekje en de voet op de goot
    for v, u in (((464, 1410, 653, 1413.6), 10), ((467, 1413.6, 650, 1419), 6), ((464, 1419, 653, 1422), 9), ((470, 1422, 647, 1446), 1)): pl(g, box(*v), u, u+9)
    for i in range(17): g.knop(476+10.3*i, 1416.4, 1.8, [(0, 0), (0, .8), (1.8, 1.4)], 6, HOUT)
    for x in (474, 494, 526, 589, 623, 643): pl(g, box(x-3, 1422, x+3, 1446), 5, 6); [bol(g, x, y, 2.6, 3, hoog=2.4, uit=5, mat=HOUT) for y in (1428, 1435, 1442)]
    pl(g, box(432, 1446, 688, 1453), 22, 32); pl(g, box(434, 1453, 686, 1472), 6, 12, HOUT); [pl(g, box(a, 1457, e, 1471), 6.8, 1, ZWART) for a, e in ((440, 464), (478, 487), (497, 523), (535, 582), (594, 620), (630, 638), (653, 680))]; [balk(g, x-3.6, x+3.6, [(5, 1453), (20, 1453), (20, 1459), (14, 1467), (5, 1470)], HOUT) for x in (471, 492, 528.6, 588, 625, 645.6)]
    wangen(g, c, 91, 1299, 1446, A, 10, 9); hals(g, c, U-30, [(12, 1177), (7, 1168), (4, 1158), (2.6, 1149), (6.4, 1146), (6.4, 1142.6), (2.6, 1140), (8.4, 1136), (8.4, 1133), (2.6, 1130), (2.2, 1124)], LOOD); bal(g, c, U-30, 1116, 8, LOOD, 1.6); hals(g, c, U-30, [(2.6, 1109), (3, 1106), (2, 1103), (.4, 1101)], LOOD)


# --- Fig. 17 en 18 -----------------------------------------------------------------------------------
def fig_17(g):
    c, U = 729.5, 29; A = achter(1258, .59); L = [(0, 1154), (52, 1240)]; on = lambda a: onder_dak(c, L, a)
    dakstuk(g, Polygon([(676, 1166), (782, 1166), (786, 1190), (800, 1204), (806, 1240), (807, 1272), (660, 1272), (656, 1240), (667, 1200)]), A, 12, 8); wolf(g, c, 17, 1158, 1183, U, 28, A, 7, 5); kap(g, c, [(17, 1183), (52, 1240)], U, A, 9, 8); la = lambda a, b: strook_dak(c, L, a, b).intersection(box(600, 1184, 800, 1300)); pl(g, la(.4, 3.4), U+2, 4); pl(g, la(3.4, 8), U, 4); pl(g, box(c-19, 1182, c+19, 1185.6), U+3, 6)
    k = Polygon([(714, 1191), (745, 1191), (755.6, 1228), (703.4, 1228)]); pl(g, on(7).intersection(box(650, 1185, 800, 1232)), 1, 6, HOUT, [k]); latten(g, k, 5.2, -1); rand_78(g, k.buffer(3.4, join_style=2), 3.4, 1, 1.4)
    pl(g, box(692, 1231, 767, 1240), 7, 14); pl(g, box(694, 1240, 765, 1257), -1, 6); pl(g, box(708, 1240, 751, 1244.6), 3, 5); [pl(g, box(c+s*31-4.4, 1240, c+s*31+4.4, 1258), 4, 11) for s in (-1, 1)]; pl(g, box(704, 1246, 755, 1255), -.4, 1, ZWART); wangen(g, c, 35.4, 1232, 1258, A, 9, 7, 1)
    hals(g, c, U-28, [(9, 1172), (5, 1162), (2.8, 1152), (2, 1139)], LOOD); bal(g, c, U-28, 1136, 5.6)


def fig_17a(g):
    """De doorsnede: links het overstek, daarachter de wand met het luik, rechts het grote dak."""
    W = 52; x_ = lambda y: 1048-(y-1130)*.59
    dakschild(g, [(943, 0, 1186), (971, 0, 1158), (943, -17, 1186)], 7, 5, buiten=(-1, 1)); dakschild(g, [(971, 0, 1158), (x_(1158), 0, 1158), (x_(1183), -17, 1183), (943, -17, 1183)], 7, 5, buiten=(0, -1)); dakschild(g, [(943, -17, 1183), (x_(1183), -17, 1183), (x_(1240), -W, 1240), (943, -W, 1240)], 9, 8, buiten=(0, -1))
    sn(g, [(943, 1187), (970, 1158), (973, 1162), (949, 1188)], 3, LOOD); sn(g, (971, 1157, x_(1158)+1, 1163), 4); dwarsdelen(g, 943, [(17, 1184), (W, 1241), (W-9, 1241), (8, 1184)], 7); sn(g, (950, 1183, 1048, 1190), 16); sn(g, (951, 1190, 956.4, 1194), 16); pl(g, box(951, 1190, 956.4, 1233), -16, 5)
    pl(g, box(968, 1190, 976, 1262), -24, 9); sn(g, (968, 1190, 976, 1196), 24); [balk_78(g, (969, 1200+6*i), (975, 1197+6*i), 1.4, -.4, -24) for i in range(6)]; sn(g, (951, 1233, 976, 1238.6), 36); sn(g, (968, 1239, 992, 1243), 36); sn(g, (968, 1262, 982, 1276), 36); pl(g, box(968, 1243, 982, 1262), -26, 9); sn(g, (969, 1243, 973, 1262), 26)
    sn(g, (1011, 1164, 1019, 1183), 6); sn(g, (1032, 1174, 1042, 1183), 30); halfrond_voor(g, 971, 0, [(8, 1166), (5, 1160), (2.8, 1152), (2, 1143)], LOOD); halfrond_voor(g, 971, 0, [(1.6, 1142.6), (4.6, 1141), (5.8, 1137.6), (4.6, 1134), (.6, 1132)], LOOD)
    for a, e, t in ((1130, 1158, 6), (1262, 1302, 6)):
        P = [(x_(a), a), (x_(a)+t, a+t*.6), (x_(e)+t, e+t*.6), (x_(e), e)]; sn(g, P, 4); pl(g, Polygon(P), -40, 5); dakschild(g, [(x_(a), 0, a), (x_(a), -46, a), (x_(e), -46, e), (x_(e), 0, e)], 12, 8, buiten=(-1, 1))
    q = [(1048, 1150), (1052, 1153), (954, 1327), (950, 1325)]; sn(g, q, 5); pl(g, Polygon(q), -40, 5)


def fig_18(g):
    c, U = 844, 26; A = achter(1430, .55); L = [(24, 1275), (62, 1345), (75, 1357)]; D = [(0, 1231), (62, 1345)]; on = lambda a: onder_dak(c, D, a, 0)
    dakstuk(g, box(766, 1360, 922, 1437), A, 13, 11); spits_h(g, c, U-24, 4, [(2.6, 1207), (12.6, 1240), (24, 1275)], 9, 7.6); kap(g, c, L, U, A, 9, 7.6); boog = lambda a, b, y: Polygon([(c+a*math.cos(w), y-b*math.sin(w)) for w in (math.pi*i/30 for i in range(31))])
    Q = Polygon([(c+s*a, y) for s, l in ((-1, L[::-1]), (1, L)) for a, y in l]); pl(g, Q.difference(Q.buffer(0).intersection(on(8)).intersection(box(700, 1279, 990, 1352))), U+1.6, 5); pl(g, box(c-26, 1273, c+26, 1277), U+4, 7, LOOD)
    B = boog(47, 58, 1356); pl(g, on(7).intersection(box(700, 1278, 990, 1356)), U-1, 5, HOUT, [B]); pl(g, B.buffer(2.4).intersection(box(700, 0, 990, 1355)), U+.6, 3, HOUT, [B])
    planken(g, B.intersection(box(700, 0, 990, 1327).union(unary_union([Point(c+s*(4+8.6*i), 1327).buffer(4.3, 8) for s in (-1, 1) for i in range(6)]))), 8.6, U-8, 3, x=c+8.6)
    nis = unary_union([poort(x-7.6, x+7.6, 1356, 1344, 1336.6) for x in (808.6, c, 880.4)]); planken(g, B.intersection(box(700, 1322, 990, 1356)).difference(nis), 8.6, U-13, 3, x=c+8.6); pl(g, B, U-19, 1.4, ZWART)
    for x in (808.6, c, 880.4): hals(g, x, U-12, [(6.4, 1356), (6, 1352), (2.4, 1350), (2, 1348), (3.8, 1344.6), (3.6, 1341), (1, 1338)], HOUT)
    pl(g, box(774, 1355, 914, 1359), U+3, U+10); pl(g, box(777, 1359, 911, 1364), U-3, U+6); pl(g, box(781, 1364, 907, 1368.4), 3, 9)
    for x, b in ((788.6, 4.6), (826, 3.6), (864, 3.6), (899.4, 4.6)): hals(g, x, 2, [(b, 1420), (b, 1414), (b*.6, 1411), (b*.9, 1396), (b*.7, 1378), (b, 1375), (b, 1371), (b*.8, 1369), (b, 1366)], HOUT)
    for a, e in ((793, 822), (830, 860), (868, 895)): vens(g, (a, 1368, e, 1421), 2.6, -4)
    pl(g, box(784, 1364, 904, 1421), -10, 2); pl(g, box(782, 1420, 906, 1424), 7, 14); pl(g, box(784, 1424, 904, 1431), 3, 10); wangen(g, c, 60, 1364, 1430, A, 9, 8)
    hals(g, c, U-24, [(3.4, 1212), (3, 1205), (2.6, 1190), (2.2, 1172), (3, 1168), (2, 1160)], LOOD); bal(g, c, U-24, 1158, 4.6)


@blad(B_208, 'Dakvensters', (-28, 12), 1577)
def _(b, H):
    g = Gevel(b, H, B_208)
    for f in (fig_1, fig_2, fig_3a, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_9a, fig_9b, fig_10, fig_11, fig_11a, fig_12, fig_12a, fig_13, fig_14, fig_14a, fig_15, fig_16, fig_17, fig_17a, fig_18): f(g)
