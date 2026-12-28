"""Gugel, plaat II.34: de eikenhouten betimmering van een wand in de stijl van de Nederlandse Renaissance (17e eeuw): de hele wand met bedstede, schouw en deurportaal, de plattegrond en vier details op grotere schaal."""
from i_88_betimmerde_kamers import *
from i_27_topgevels import plooien
from i_48_trapleuningen import beeld_48
from klei import Klei
from smeed import lijnwerk
from shapely.affinity import affine_transform

B_89, H_89 = '123L', 1537


# ---- Bouwstenen ----
def hv(x0, h0, x1, h1):
    """Een vak van de liggende hoofdfiguur: h is de hoogte, naar boven toe groter."""
    return (x0, H_89-h1, x1, H_89-h0)


def om_89(g, x0, x1, P, U, links=1, rechts=1): om_88(g, x0, x1, [(H_89-h, *r) for h, *r in P], U, links=links, rechts=rechts)


def liggend_89(g, doe):
    """Teken doe() rechtop en leg het een kwartslag om, zoals het op de plaat staat."""
    i = len(g.b.d); doe(); d = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': d, 'm': [0, 0, 1, 0, 0, 1, 0, 0, -1, 0, 0, g.H]})


def zij_89(g, X, u, doe):
    """Teken doe() op een zijvlak bij x = X dat naar rechts kijkt; x = 0 ligt daar u voor de muur en loopt naar achteren."""
    i = len(g.b.d); doe(); d = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': d, 'm': [0, -1, 0, X, 1, 0, 0, -u, 0, 0, 1, 0]})


def plat_89(g, U, k, doe):
    """Teken doe() en druk het in de diepte samen tot het deel k, gemeten vanaf het vlak U."""
    i = len(g.b.d); doe(); d = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': d, 'm': [1, 0, 0, 0, 0, k, 0, round(-U*(1-k), 3), 0, 0, 1, 0]})


def hart_89(g, vak, U):
    """Het gesneden vulstuk in het hart van een paneel: een bloem met vier ranken en blaadjes."""
    x0, y0, x1, y1 = vak; c, m, w, h = (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0; bloem(g, c, m, min(w, h)*.24, 6, U, HOUT, 1)
    for s in (-1, 1):
        for t in (-1, 1): krul(g, c+s*w*.24, m+t*h*.3, min(w, h)*.15, s*t, 90, 1.1, .4, [(c+s*w*.05, m+t*h*.2)], U, HOUT); bloemblad(g, c, m+t*h*.2, h*.24, w*.2, 0 if t < 0 else 180, 1.4, U, .6, HOUT)


def veld_89(g, bord, U, velden, D=0, L='r.5+.9 k1.5-2 r.4'):
    """Een bord met panelen in lijstwerk: elk paneel is (vak, hart, nx, ny), met vier winkelhaken om een hart; nx en ny zijn de happen die voor het hart uit de hoeken gaan."""
    G, harten = [], []
    for (x0, y0, x1, y1), hart, nx, ny in velden:
        c, m = (hart[0]+hart[2])/2, (hart[1]+hart[3])/2; harten.append(hart); G += [Polygon([(a, b), (c+s*2.2, b), (c+s*2.2, m+t*ny), (c+s*nx, m+t*ny), (c+s*nx, m+t*2.2), (a, m+t*2.2)]) for s, a in ((-1, x0), (1, x1)) for t, b in ((-1, y0), (1, y1))]
    V_80(g, bord, U, D, HOUT, G+[box(*h) for h in harten]); [vak_80(g, q, U, L, HOUT, diep=D) for q in G]
    for h in harten: vak_80(g, h, U, 'r.6+1.2 k1.6-2 r.5', HOUT, diep=D); hart_89(g, (h[0]+2.6, h[1]+2.6, h[2]-2.6, h[3]-2.6), U-.8)


def groeven_89(c, b, n, h0, h1): p = 2*b/n; return [gleuf_88(c-b+p*i+p*.17, c-b+p*(i+1)-p*.17, H_89-h1, H_89-h0) for i in range(n)]


def voet_89(g, c, b, U, n=2, D=0):
    """Het voetstuk van een pilaster: plint, voetlijst, stijl met diamantkussens, een blok met schijven en de deklijst."""
    w = b+2.6; V_80(g, hv(c-w, 113, c+w, 212.6), U, D, HOUT); om_89(g, c-w, c+w, [(120.6, 5), (127, 5), (128.4, 3.6, 'k'), (131, 3.6), (136, .6, 'h'), (137.4, .6)], U); V_80(g, hv(c-w-1, 113, c+w+1, 121), U+3.6, D, HOUT); V_80(g, hv(c-b-5, 162.4, c+b+5, 176.6), U+3.4, D, HOUT)
    p = 2*b/n
    for i in range(n):
        x = c-b+p*(i+.5); g.knop(x, H_89-169.6, min(2.6, p*.32), 'r.6+.9 h.8-.5 k.6+.3', U+3.4, HOUT); [kussen_88(g, hv(x-p*.4, a, x+p*.4, e), U+.4, 1.8) for a, e in ((140, 158.6), (180, 199.6))]
    om_89(g, c-w, c+w, [(203, 0), (204.6, 1, 'k'), (205.4, 1), (209, 4.4, 'o'), (210, 5.2), (212.6, 5.2)], U)


def pijler_89(g, c, b, U, n=4, k=2, onder=1, haar=('blad', 'krul')):
    """Een pilaster van de wand: voetstuk, schacht met groeven, twee blokken met maskers, rolwerk met een hangende baluster en een ionisch kapiteel."""
    if onder: voet_89(g, c, b, U, k)
    om_89(g, c-b, c+b, [(212, 3.4), (215.6, 2.4, 't'), (216.6, 1.2), (218, 1.2), (220.6, .8, 't'), (222.6, 0, 'h')], U)
    groef_88(g, hv(c-b, 212, c+b, 447), U, [q for a, e in ((227, 276), (300, 352), (374, 397)) for q in groeven_89(c, b-.6, n, a, e)], .9)
    for (h0, h1), haar_ in zip(((279, 297.4), (354.6, 371)), haar): V_80(g, hv(c-b-1.8, h0, c+b+1.8, h1), U+2.2, 0, HOUT); kop(g, c, H_89-(h0+h1)/2-.6, min(14, b*2), U+1.8, haar_, HOUT)
    V_80(g, hv(c-b, 398, c+b, 401.6), U+1, 0, HOUT); bloemblad(g, c, H_89-397, 21, 3.4, 180, 1.8, U, .8, HOUT); bol(g, c, H_89-407.6, 2, 3.2, uit=U, hoog=2.2, mat=HOUT); steel(g, [(c, H_89-404), (c, H_89-420)], .8, .8, U, 1.2, HOUT)
    for s in (-1, 1): krul(g, c+s*b*.55, H_89-427, b*.36, s, 270, 1.5, .34, [(c, H_89-417), (c+s*b*.3, H_89-419)], U, HOUT); krul(g, c+s*b*.42, H_89-419, b*.22, s, 90, 1.2, .4, None, U, HOUT)
    om_89(g, c-b, c+b, [(433, 0), (434, 1, 't'), (436, 0, 'h')], U); ion(g, c, H_89-447, H_89-437.6, b*1.04, U, HOUT, 0)


def lijstwerk_89(g, x0, x1, U, velden=(), koppen=(), blokken=(), D=0, links=0, rechts=0):
    """Het hoofdgestel: architraaf, fries met panelen tussen kopstukken, en de kroonlijst. Velden zijn (x0, x1, halve breedte van het gesneden hart)."""
    F_ = [hv(a, 458.4, e, 473) for a, e, _ in velden]; V_80(g, hv(x0, 445.6, x1, 480), U, D, HOUT, F_)
    om_89(g, x0, x1, [(446, 1.2), (448, 2.4, 'k'), (448.4, 1.2), (452, 1.2), (453.4, 3, 'k'), (454.6, 3)], U, links, rechts); om_89(g, x0, x1, [(476.6, .4), (479.6, 3, 'k'), (479.6, 6), (485, 6.6), (485.6, 9), (489.6, 13, 'z'), (491.6, 13)], U, links, rechts)
    for (a, e, w), v in zip(velden, F_):
        c, m = (a+e)/2, H_89-465; vak_80(g, v, U, 'r.5+.6 k1-1.6 r.4', HOUT, diep=D); V_80(g, (a+1.6, m-.5, e-1.6, m+.5), U-.5, D, HOUT); V_80(g, (c-.5, v[1]+1.6, c+.5, v[3]-1.6), U-.6, D, HOUT); V_80(g, (c-w, m-3.4, c+w, m+3.4), U, D, HOUT); rand_(g, (c-w, m-3.4, c+w, m+3.4), 'r.4+.6 k.6-.6', U, 1, HOUT)
        for i in range(-2, 3): krul(g, c+w*.38*i, m, 1.7, 1 if i % 2 else -1, 90*i, 1.2, .4, None, U, HOUT)
        g.knop(c, H_89-450.2, 1.4, 'k.6+.8 r.4', U+1, HOUT)
    for c, w in koppen:
        V_80(g, hv(c-w-.6, 474.6, c+w+.6, 479.8), U+8.6, D, HOUT); helling_88(g, hv(c-w, 449, c+w, 475), H_89-475, U+7, H_89-449, U+3); leeuw(g, c, H_89-467.4, w*.92, U+5.6, HOUT) if round(c) % 2 else kop(g, c, H_89-466.6, 12, U+5.4, 'krul', HOUT); [bloemblad(g, c+s*w*.24, H_89-459.6, 7.4, w*.6, 180-s*18, 1.4, U+3.8, .7, HOUT) for s in (-1, 1)]; om_89(g, c-w, c+w, [(446, 1), (448.4, 2, 'k'), (451, 1.2)], U+3)
    for c, w in blokken: v = hv(c-w+1.6, 458.4, c+w-1.6, 473.6); V_80(g, hv(c-w, 449, c+w, 480), U+3, D, HOUT, [v]); vak_80(g, v, U+3, 'r.4+.4 k1-1.6 r.3', HOUT, diep=D); g.knop(c, H_89-451.4, 1.4, 'k.6+.8 r.4', U+3, HOUT)


# ---- 1a: de hele wand ----
def band_89(g, x0, x1, U, H_, om=1):
    """Een regel tussen twee rijen panelen, met een lijstje langs de onder- en bovenkant."""
    a, b = H_; om_89(g, x0, x1, [(a, .6), (a+1, 1.4), (a+3.6, 3, 'k'), (a+4, 3), (a+5, 1, 'h')], U, 0, 0); om_89(g, x0, x1, [(b-5, 1), (b-4, 3, 'h'), (b-3.6, 3), (b-1, 1.4, 'k'), (b, .6)], U, 0, 0)


def smal_89(g, x0, x1, vx, c, nx, U=4):
    """Een wandveld met drie panelen boven elkaar."""
    P = [((vx[0], a, vx[1], e), (c-p, h0, c+p, h1), nx, ny) for a, e, h0, h1, ny, p in ((145, 225.4, 173.4, 194, 17, 8), (254, 333, 281.6, 302, 16, 7.6), (360.6, 441.6, 388, 411.4, 17.4, 8))]; veld_89(g, hv(x0, 113, x1, 447), U, [(hv(*v), hv(*h), n, m) for v, h, n, m in P])
    band_89(g, x0, x1, U, (231.6, 248)); band_89(g, x0, x1, U, (340, 356)); sokkel_89(g, x0, x1, U)


def sokkel_89(g, x0, x1, U): V_80(g, hv(x0, 113, x1, 121), U+3.4, 0, HOUT); om_89(g, x0, x1, [(120.6, 5), (127, 5), (128.4, 3.6, 'k'), (131, 3.6), (136, .6, 'h'), (137.4, .6)], U, 0, 0)


def breed_89(g, x0, x1, v0, v1, U=4):
    """Een wandveld met twee panelen in een omlijsting, gescheiden door een zware regel."""
    c = (v0+v1)/2; A = [hv(v0, 145, v1, 268), hv(v0, 305, v1, 426)]; V_80(g, hv(x0, 113, x1, 447), U, 0, HOUT, A)
    for v, (h0, h1), (m0, m1), ny in ((A[0], (155.6, 257.6), (191, 222), 20.4), (A[1], (316, 415.6), (350.4, 381), 21)):
        lage_89(g, v, U, hv(c-28, h0, c+28.4, h1), hv(c-10.6, m0, c+10.6, m1), 16.6, ny)
    # de dunne randen van het raam eromheen, de regel in het midden en het plaatje bovenaan
    for h0, h1 in ((137.4, 278.4), (297, 434.6)): rand_(g, hv(v0-8.4, h0, v1+9.6, h1), 'r.5+.7 k.8-.7', U, 1, HOUT)
    V_80(g, hv(x0, 278, x1, 297.4), U+2, 0, HOUT); band_89(g, x0, x1, U+2, (278.4, 297)); V_80(g, hv(c-6, 438, c+6.4, 443), U+1.4, 0, HOUT); sokkel_89(g, x0, x1, U)


def lage_89(g, v, U, vak, hart, nx, ny, D=0):
    """Een paneel in een eigen lijst, met daarbinnen op een lager bord vier winkelhaken om een hart."""
    L = 'r.7+1.2 o2.8-2.4 r.6'; rand_(g, v, L, U, 1, HOUT); w, h = leden(L)[-1]; veld_89(g, box(*v).buffer(-w+.2, join_style=2), U+h+1, [(vak, hart, nx, ny)], D)


def borst_89(g, x0, x1, U, velden, D):
    """De borstwering van de bedstede: lijstwerkpanelen, daarboven panelen met een hart, en een boogstelling op pilaartjes."""
    P = [hv(a, 138, e, 201.4) for a, e in velden]; Q = [hv(a-2, 214, e+2, 259) for a, e in velden]; T = hv(x0+13, 262.6, x1-4, 270); V_80(g, hv(x0, 113, x1, 272), U, D, HOUT, P+Q+[T]); vak_80(g, T, U, 'r.5+.7 k1.2-1.8 r.4', HOUT, diep=D)
    for (a, e), p, q in zip(velden, P, Q):
        c = (a+e)/2; lage_89(g, p, U, hv(a+7, 141.6, e-7, 194.6), hv(c-7.6, 161.6, c+7.6, 176), 15, 13, D); vak_80(g, q, U, 'r.6+.8 k1.8-1.8 r1', HOUT, diep=D)
        v = hv(c-28, 221, c+27, 252); V_80(g, v, U, D, HOUT, [hv(c-20, 227, c+19, 246)]); rand_(g, v, 'r.6+1 k1.6-1 r.5', U, 1, HOUT); vak_80(g, hv(c-20, 227, c+19, 246), U, 'r.5+.8 k1.4-1.8 r.4', HOUT, diep=D); m = hv(c-12.6, 231, c+12.6, 242.4); V_80(g, m, U, D, HOUT); rand_(g, m, 'r.5+.8 k1-.8', U, 1, HOUT); hart_89(g, m, U)
        [V_80(g, w, U-.4, D, HOUT) for w in (hv(c-18, 236, c-12, 237.4), hv(c+12, 236, c+17, 237.4), hv(c-.8, 242, c+.8, 245), hv(c-.8, 228, c+.8, 231.6))]
    om_89(g, x0, x1, [(201.6, .6), (203.6, 3, 'k'), (204, 2), (209.6, 2), (210, 3.6), (212, 3.6), (213.4, .8, 'h')], U, 0, 0); sokkel_89(g, x0, x1, U)


def bogen_89(g, x0, n, p, U, dik=9):
    """Een rij boogjes op vierkante pilaartjes met voet en kapiteel; de hoeken tussen de bogen zijn driehoekig uitgestoken."""
    x1 = x0+n*p; G = [Point(x0+p*(i+.5), H_89-294).buffer(p*.42) for i in range(n)]+[hv(x0+p*(i+.5)-p*.42, 280, x0+p*(i+.5)+p*.42, 294) for i in range(n)]; V_80(g, hv(x0, 292.6, x1, 309), U-1, -(U-dik), HOUT, G)
    for i in range(n+1):
        x = x0+p*i
        for w, h0, h1, u in ((3.2, 271, 293, 0), (5.4, 271, 272.6, 1), (4.4, 272.6, 274.6, .6), (4.4, 290, 291.4, .6), (5.6, 291.4, 293.4, 1.2)): V_80(g, box(*hv(max(x-w, x0), h0, min(x+w, x1), h1)), U+u, -(U-dik)-u*.2, HOUT)
        if i < n: V_80(g, Polygon([(x0+p*(i+.5)+p*.45*math.cos(t), H_89-294-p*.45*math.sin(t)) for t in (math.pi*j/16 for j in range(17))]+[(x0+p*(i+.5)+p*.37*math.cos(t), H_89-294-p*.37*math.sin(t)) for t in (math.pi*(16-j)/16 for j in range(17))]), U, -(U-dik), HOUT)
        if 0 < i < n: nokkop(g, [(x-5, H_89-306.6), (x+5, H_89-306.6), (x+.6, H_89-300), (x-.6, H_89-300)], (x-.5, H_89-304.6), (x+.5, H_89-304.6), U-1, 1.6, HOUT)


def bed_89(g):
    """De bedstede in de hoek: een open alkoof, 280 mm voor de wand, met daarachter de doorlopende betimmering."""
    F, U, X = 282, 4, 351; P = [((168, 361.6, 230.4, 440.8), (186.6, 387.6, 212.6, 411.6), 16.6, 18), ((264, 361.6, 325.4, 440.8), (282, 387.6, 308, 411.6), 16.6, 18), ((168, 254, 230.4, 332), (188, 281.6, 211, 302), 16.6, 16), ((264, 254, 325.4, 332), (283.4, 281.6, 306.4, 302), 16.6, 16)]
    veld_89(g, hv(152, 113, 356, 447), U, [(hv(*v), hv(*h), n, m) for v, h, n, m in P]); band_89(g, 152, 356, U, (339, 356)); pijler_89(g, 248.4, 8.4, U+6, 5, onder=0); lijstwerk_89(g, 152, 357, U, [(167, 243, 20), (262, 334, 18)])
    # de voorkant met hoekstijl en zuilen, en de zijkant, die laag is om erin te stappen
    borst_89(g, 152, 334, F, [(166.4, 236), (257.4, 328.4)], -(F-12)); bogen_89(g, 163, 7, 23.9, F-1); V_80(g, hv(152, 271, 163, 309), F-1, -(F-10), HOUT); c = 343.6
    V_80(g, hv(333, 113, 354, 310), F+3, -(F-20), HOUT, [hv(336.6, 229, 351, 257), hv(336.6, 276, 351, 306)]); [(vak_80(g, v, F+3, 'r.6+.6 k1.2-1.6 r.4', HOUT, diep=-(F-20)), hart_89(g, (v[0]+2, v[1]+3, v[2]-2, v[3]-3), F+1.8)) for v in (hv(336.6, 229, 351, 257), hv(336.6, 276, 351, 306))]
    om_89(g, 333, 354, [(120.6, 5), (127, 5), (128.4, 3.6, 'k'), (131, 3.6), (136, .6, 'h'), (137.4, .6)], F+3); V_80(g, hv(332, 113, 355, 121), F+6.6, -(F-20), HOUT); om_89(g, 333, 354, [(203, 0), (204.6, 1, 'k'), (205.4, 1), (209, 4.4, 'o'), (210, 5.2), (212.6, 5.2), (222, 1, 'h')], F+3)
    for a, e in ((162.4, 176.6), (261, 271.6)): V_80(g, hv(331, a, 356.6, e), F+5, -(F-20), HOUT); [g.knop(x, H_89-(a+e)/2+.4, 2.6, 'r.6+.9 h.8-.5 k.6+.3', F+5, HOUT) for x in (338, 349.4)]
    [kussen_88(g, hv(x-4.6, a, x+4.6, e), F+3.4, 1.8) for x in (337.4, 350) for a, e in ((140, 158.6), (180, 199.6))]
    om_89(g, 152, X, [(308, .6), (310, 1.4), (313.6, 3, 'k'), (314, 4.4), (318.6, 7, 'o'), (319, 8), (322, 8)], F, 0, 1); V_80(g, hv(152, 309, X, 321.6), F-1, -(F-16), HOUT)
    for x in (344.6, 158): V_80(g, hv(max(152, x-7.6), 322, x+7.6, 326), F-1, -(F-16), HOUT); g.draai(x, H_89-326, 6.4, [(0, .6), (1.6, 1.2), (3.4, .6), (5, -.4), (29, -.8), (30, 1.4), (32.6, 1.6), (33.6, .4), (36, -.2), (100, -1.4), (102, 0), (104, 0), (105, -1.2), (112, -.6)], F-8.6, mat=HOUT); ion(g, x, H_89-447, H_89-437, 6, F-3, HOUT, -(F-14))
    lijstwerk_89(g, 152, X, F-2, [(167, 243, 20), (262, 334, 18)], [(157.6, 5.6), (250, 6.4), (343, 6.4)], D=-(F-16), rechts=1)
    zij_89(g, X, F-3, lambda: (V_80(g, hv(0, 445.6, F-8, 480), -1, 13, HOUT), veld_89(g, hv(14, 113, F-6, 203), -1, [(hv(a, 141, a+72, 195), hv(a+27, 160.6, a+45, 175.6), 16, 13) for a in (22, 102, 182)], 10), om_89(g, 14, F-6, [(200, .6), (203, 2.4, 'k'), (207, 2.4)], -1, 0, 0)))
    V_80(g, hv(152, 476, X, 480), F-3, 0, HOUT); vloer_80(g, 152, 372, H_89-113, F+22, dik=4, diep=-110.4)


def schouw_89(g):
    """De schoorsteen: een nis met tegels en een haardplaat, twee vrijstaande zuilen, en daarop de boezem met nissen en ruitvelden."""
    G, m = 72, 683.6; V_80(g, hv(520, 113, 848, 375), 3, 0, WIT); X = [533, 549, 565, 581.4, 598.4, 615, 632, 649.6, 666, 684, 701, 718, 736, 753.4, 771.6, 788.4, 804, 820, 836]; Y = [113.6, 131, 149.6, 168, 186, 202, 221, 238, 256, 273, 290.6, 308, 326, 342, 360, 375]
    [V_80(g, hv(a+.4, c+.4, b-.4, d-.4), 4.6, 0, WI) for a, b in zip(X, X[1:]) for c, d in zip(Y, Y[1:]) if not (632 < (a+b)/2 < 736 and d < 240 or 650 < (a+b)/2 < 718 and d < 275)]
    haardplaat_89(g, m); V_80(g, hv(534, 113, 834, 116), 52, 0, GRIJSMARMER)
    for c in (549.4, 817.6):
        for w, h0, h1, u in ((18.6, 113, 130.6, GEELMARMER), (16, 130.6, 156, GEELMARMER), (18.6, 156, 166, GEELMARMER), (15.6, 166, 175.4, GEELMARMER)): V_80(g, hv(c-w, h0, c+w, h1), 52+w, -(52-w), u)
        g.draai(c, H_89-175.4, 14, 't4.4+0 r.8-1 s1.6-1', 52, mat=GEELMARMER); g.draai(c, H_89-181, 13, [(0, .4), (2, -.4), (60, -.6), (126, -2)], 52, mat=GRIJSMARMER); g.draai(c, H_89-307, 11, 't2.4+3 r.6-3 r9 r.8+1.4 k7+4 r3 r.4-4 r5.6', 52, mat=GEELMARMER); V_80(g, hv(c-16.6, 336.6, c+16.6, 340.6), 68.6, -35.4, GEELMARMER); V_80(g, hv(c-13.4, 340, c+13.4, 367), 65.4, -38.6, GEELMARMER); V_80(g, hv(c-16, 366.6, c+16, 372), 68, -36, GEELMARMER)
    # de boezem
    P = [525.4, 572, 661, 707, 794, 841.4]; N_ = (549.6, 683.6, 817.4); nis = lambda c, r=11.4: Polygon([(c-r, H_89-394.8), *[(c-r*math.cos(t), H_89-429-r*1.06*math.sin(t)) for t in (math.pi*i/14 for i in range(15))], (c+r, H_89-394.8)]); R_ = [(580.6, 650.4), (717, 785)]
    V_80(g, hv(521, 372.6, 846, 479), G-15, 0, HOUT); V_80(g, hv(519.6, 372.4, 848, 447), G, -(G-15), HOUT, [nis(c) for c in N_]+[hv(a, 397, e, 444) for a, e in R_]); om_89(g, 519.6, 848, [(372.4, 1), (374, 2.6, 'k'), (376, 2.6), (377.4, .6, 'h')], G); om_89(g, 519.6, 848, [(387.6, .6), (389.4, 3, 'k'), (389.6, 4), (393, 8, 'o'), (393.4, 9), (395, 9)], G)
    for c in P:
        V_80(g, hv(c-6, 377, c+6, 388.4), G+2.4, 0 if c in (P[0], P[-1]) else -(G-10), HOUT); kop(g, c, H_89-382.6, 9.6, G+2.2, 'blad', HOUT); V_80(g, hv(c-4.6, 394.6, c+4.6, 441), G+3, -(G-5), HOUT, [hv(c-2.8, 401, c+2.8, 437)]); V_80(g, hv(c-3, 400.8, c+3, 437.2), G+2, -(G-5), HOUT); om_89(g, c-4.6, c+4.6, [(394.6, 3), (397, 3), (398.6, 1.4, 't'), (400.4, 0, 'h')], G+3); ion(g, c, H_89-447, H_89-440, 4.6, G+3, HOUT, -(G-5))
    for a, e in ((580.6, 609), (622, 650.6), (716.4, 744), (758, 785.6)): v = hv(a, 379.4, e, 384.6); V_80(g, v, G+.8, -(G-5), HOUT); rand_(g, v, 'r.5+.7 k.8-.7', G+.8, 1, HOUT)
    for c in (616, 751): V_80(g, hv(c-6, 377.4, c+6, 388), G+1.6, -(G-5), HOUT); [V_80(g, hv(c+t*3.4-.9, 378.6, c+t*3.4+.9, 387), G+2.8, -(G-5), HOUT) for t in (-1, 0, 1)]
    for a, e in R_:
        c, h = (a+e)/2+.6, H_89-420; v = hv(a, 397, e, 444); vak_80(g, v, G, 'r.6+.8 k1.6-2.4 r.6', HOUT, diep=-(G-15)); u = G-1.6
        for s in (-1, 1):
            for t in (-1, 1): q = Polygon([(c+s*31, h+t*4), (c+s*15, h+t*4), (c+s*4.4, h+t*9.4), (c+s*4.4, h+t*19.4), (c+s*31, h+t*19.4)]); V_80(g, q, u+1, -(G-15), HOUT); rand_(g, q, 'r.6+.8 k1.4-1.6 r.4', u+1, 1, HOUT); w = Polygon([(c+s*25.6, h+t*8.4), (c+s*15.4, h+t*8.4), (c+s*9.4, h+t*11.4), (c+s*9.4, h+t*14.6), (c+s*25.6, h+t*14.6)]); V_80(g, w, u+2.2, -(G-15), HOUT)
        q = Polygon([(c-17, h), (c, h-9.4), (c+17, h), (c, h+9.4)]); V_80(g, q, u+1.6, -(G-15), HOUT); rand_(g, q, 'r.6+1 k1.2-1.6 r.4', u+1.6, 1, HOUT); g.samen(lambda: [bol(g, c+17*math.cos(p)*abs(math.cos(p))*1.07, h+9.4*math.sin(p)*abs(math.sin(p))*1.07, .9, .9, uit=u+1.4, mat=HOUT) for p in (math.pi*i/14 for i in range(28))])
    for c in N_:
        y = H_89-429; V_80(g, Polygon([(c-16*math.cos(t), y-16*math.sin(t)) for t in (math.pi*i/14 for i in range(15))]+[(c+11.6*math.cos(t), y-12.2*math.sin(t)) for t in (math.pi*i/14 for i in range(15))]), G+1.6, -(G-5), HOUT); g.samen(lambda: [bol(g, c-11.8*math.cos(t), y-12.4*math.sin(t), 1, 1, uit=G+1.4, mat=HOUT) for t in (math.pi*(i+.5)/16 for i in range(16))]); V_80(g, hv(c-1.6, 441, c+1.6, 446), G+3, -(G-5), HOUT)
        for s in (-1, 1): [V_80(g, hv(*sorted((c+s*11.8, c+s*w))[:1], a, sorted((c+s*11.8, c+s*w))[1], e), G+k, -(G-5), HOUT) for w, a, e, k in ((15.4, 394.8, 426, 1), (16.4, 425.6, 429, 2), (16.4, 409, 413, 2), (16.4, 394.8, 398, 2))]
        lijf_88(g, lambda: gewaadbeeld(g, c, H_89-431, H_89-394.8, G-14.6))
    lijstwerk_89(g, 519.6, 848, G, [(578, 654, 14), (714, 788, 15)], blokken=[(c, 5.4) for c in P], D=-(G-15), links=1, rechts=1)
    for c, jaar in zip(N_, (0, 1, 0)):
        y = H_89-465; V_80(g, (c-10, y-4, c+10, y+4), G+1, -(G-5), HOUT); rand_(g, (c-10, y-4, c+10, y+4), 'r.6+1 k1.2-1.2', G+1, 1, HOUT); [krul(g, c+s*11.4, y+t*3.4, 2, s*t, 90, 1.1, .4, None, G, HOUT) for s in (-1, 1) for t in (-1, 1)]; [krul(g, c+s*4.4, y+t*6, 1.7, -s*t, 180, 1.1, .4, None, G, HOUT) for s in (-1, 1) for t in (-1, 1)]
        if jaar: [steel(g, [(c-7+4*i+x*2.4, y+(1-2*z)*2.4) for x, z in p], .5, .5, G+1, 1.2, HOUT) for i, p in enumerate(([(.5, 0), (.5, 1)], [(.9, 1), (0, .3), (.2, 0), (.9, 0), (.9, .5), (.1, .4)], [(0, .8), (.5, 1), (1, .7), (0, 0), (1, 0)], [(.9, 1), (0, .3), (.2, 0), (.9, 0), (.9, .5), (.1, .4)]))]


def haardplaat_89(g, m):
    """De gegoten haardplaat met het wapen: een dubbele rand met ranken en in het veld het beeldwerk zoals het getekend is."""
    vorm = lambda d: Polygon([(632+d, H_89-117.4-d), (632+d, H_89-243+d), (650+d, H_89-243+d), *[(m-(33.6-d)*math.cos(t), H_89-250-(33.6-d)*math.sin(t)) for t in (math.pi*i/20 for i in range(21))], (717.4-d, H_89-243+d), (735.6-d, H_89-243+d), (735.6-d, H_89-117.4-d)]); U = 9
    V_80(g, vorm(0), U, -4, STAAL); rand_(g, vorm(0), 'r.8+1 k1.8-1 r.6', U, 1, STAAL); rand_(g, vorm(10.4), 'r1+1.2 k1.2-1.2', U, 0, STAAL); K = Klei((630, H_89-286, 738, H_89-115), .6)
    q = affine_transform(unary_union(lijnwerk(g.k, 'haard', (117, 631, 285, 737), .5, .4, 0., .06, .2)), [0, 1, -1, 0, 0, H_89]).buffer(.05); K.vorm(q.intersection(vorm(2.6).difference(vorm(9.6)).union(vorm(12.6))), 1.9, 1.2, 0, .3); K.klaar(g, U, STAAL, .3, None, 1, 9)


def portaal_89(g):
    """De deur in een portaal dat voor de wand uitspringt, met zuilen op voetstukken en een bovenpaneel."""
    P = 86; zuilen = (1245, 1390); V_80(g, hv(1233, 113, 1262, 480), P, 0, HOUT); V_80(g, hv(1370, 113, 1398, 480), P, 0, HOUT); V_80(g, hv(1262, 391, 1370, 446), P, -(P-14), HOUT, [hv(1265.6, 412.6, 1367, 437.6)])
    A = [hv(1277, 128, 1357, 246), hv(1277, 260, 1357, 376)]; V_80(g, hv(1262, 116, 1370, 391.4), P-5, -(P-14), HOUT, A); V_80(g, hv(1262, 113, 1370, 116.4), P+2, -(P-14), HOUT); g.lijst([(1262, H_89-116), (1262, H_89-391), (1370, H_89-391), (1370, H_89-116)], 'r.6+1.4 k1.6-1.4', P-5, 0, HOUT)
    for v, (h0, h1), (m0, m1) in ((A[0], (138.4, 236), (171.4, 203)), (A[1], (270, 366.4), (303.4, 333))): lage_89(g, v, P-5, hv(1287.4, h0, 1347.6, h1), hv(1306.4, m0, 1328, m1), 17, 20, -(P-14))
    # de band boven de deur met opgelegd snijwerk, en het bovenpaneel met rolwerk
    for h in (393, 405): om_89(g, 1258, 1376, [(h, .6), (h+1.4, 2.4, 'k'), (h+2, 2.4), (h+3.4, .6, 'h')], P, 0, 0)
    for x in (1263, 1370): bloem(g, x, H_89-400.6, 4, 6, P, HOUT, 1); [bloemblad(g, x, H_89-400.6, 7, 3.4, d, 1.6, P, .7, HOUT) for d in (60, 120, 240, 300)]
    for t in (-1, 1): g.knop(1318+t*32, H_89-400.6, 1.8, 'k.7+1 r.5', P, HOUT); krul(g, 1318+t*11, H_89-400.6, 2.6, t, 90, 1.2, .4, [(1318, H_89-399)], P, HOUT); bloemblad(g, 1318+t*13, H_89-400.6, 7, 3, t*90, 1.6, P, .8, HOUT)
    bol(g, 1318, H_89-400.6, 5, 2.4, uit=P, mat=HOUT); vak_80(g, hv(1265.6, 412.6, 1367, 437.6), P, 'r.6+.8 k2-2.2 r.5', HOUT, diep=-(P-14)); u, c, y = P-1.4, 1317, H_89-425; V_80(g, (c-22, y-3.6, c+22, y+3.6), u+1.4, -(P-14), HOUT); rand_(g, (c-22, y-3.6, c+22, y+3.6), 'r.6+.8 k1-.8', u+1.4, 1, HOUT)
    for s in (-1, 1):
        for t in (-1, 1): krul(g, c+s*29.4, y+t*5, 4, s*t, 90, 1.5, .32, [(c+s*22, y+t*2), (c+s*27, y+t*1)], u, HOUT); krul(g, c+s*8, y+t*6.6, 2.4, s*t, 180, 1.3, .36, [(c+s*18, y+t*5), (c+s*12, y+t*4.4)], u, HOUT); bloemblad(g, c+s*34, y+t*1.6, 9, 3.6, s*(90-t*22), 1.5, u, .7, HOUT)
        bol(g, c+s*42, y, 2, 3.4, uit=u, mat=HOUT)
    for c in zuilen:
        voet_89(g, c, 8, P+1, 2, -(P-8)); om_89(g, c-8, c+8, [(212, 3.4), (215.6, 2.4, 't'), (216.6, 1.2), (218, 1.2), (220.6, .8, 't'), (222.6, 0, 'h')], P+1); groef_88(g, hv(c-8, 212, c+8, 279), P+1, groeven_89(c, 7.4, 4, 227, 276), .9)
        V_80(g, hv(c-10.6, 280.6, c+10.6, 291), P+4, -(P-8), HOUT); [g.knop(c+s*4.6, H_89-286, 2.3, 'r.6+.9 h.7-.5 k.6+.3', P+4, HOUT) for s in (-1, 1)]; g.draai(c, H_89-291, 8, [(0, 1.6), (2, 1.8), (4, .6), (5.4, 0), (50, -.4), (138, -1.8), (139, .2), (141, .2), (142, -1.4), (147, -.6)], P-1, mat=HOUT); ion(g, c, H_89-447, H_89-437.6, 7.6, P+3, HOUT, -(P-8))
    lijstwerk_89(g, 1233, 1398, P, [(1257, 1310.6, 15), (1330, 1381, 15)], [(1320, 6.6)], [(1245, 6.6), (1389, 6.6)], D=-(P-14), links=1); V_80(g, hv(1234, 476, 1398, 480), P-1, 0, HOUT)


def fig_1a(g):
    def wand():
        V_80(g, hv(152, 113, 1398, 491.6), 0, 14, WIT); vloer_80(g, 152, 1398, H_89-113, 110, dik=4, diep=14); bed_89(g); schouw_89(g); portaal_89(g); U = 4
        smal_89(g, 357, 446, (376, 426.4), 401.4, 14.4); smal_89(g, 446, 520, (455, 502.6), 478.8, 14); smal_89(g, 848, 954, (874, 930.6), 902, 15.4); breed_89(g, 954, 1092, 989.6, 1066); breed_89(g, 1092, 1234, 1119.6, 1196)
        for c, b, n, k in ((363, 7.4, 4, 2), (440, 8, 4, 2), (513.6, 5.6, 3, 2), (856, 7, 4, 2), (945.6, 7, 4, 2), (961.4, 7, 4, 2), (1092, 8.2, 4, 2), (1222.4, 8, 4, 2)): pijler_89(g, c, b, U+6, n, k)
        for c, s in ((526, -1), (841.6, 1)): voet_89(g, c, 4.8, U+8, 1); groef_88(g, hv(c-5.4, 212, c+5.4, 373), U+8, groeven_89(c, 4.8, 3, 227, 276)+groeven_89(c, 4.8, 3, 300, 352), .9); [(V_80(g, hv(c-6.6, a, c+6.6, e), U+10, 0, HOUT), kop(g, c, H_89-(a+e)/2, 11, U+9.6, 'blad', HOUT)) for a, e in ((279, 297.4), (354.6, 371))]
        lijstwerk_89(g, 351, 519.6, U, [(374.6, 430.4, 17), (449, 505.6, 17)], [(363, 6.6), (438.4, 6.6)], [(513.4, 5)]); lijstwerk_89(g, 848, 1234, U, [(866, 937, 19), (968.6, 1017.6, 15), (1036, 1084.6, 15), (1102, 1151, 15), (1170, 1216, 15)], [(946, 6.6), (961, 6.6), (1026, 6.4), (1093, 6.4), (1160, 6.4), (1225, 6.6)], [(856, 5)])
    liggend_89(g, wand)


# ---- beeldhouwwerk van de grote figuren: ronde massa's, met de getekende lijnen als groeven erin ----
def schuif_89(g, dx, doe):
    """Teken doe() en zet het dx naar rechts."""
    i = len(g.b.d); doe(); d = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': d, 'm': [1, 0, 0, dx, 0, 1, 0, 0, 0, 0, 1, 0]})


def sater_89(k):
    """Een grijnzend masker met krullend haar en een snor van twee paar bladeren."""
    c = 877.4; k.vorm(box(840, 670, 914.6, 745.4), 3, 2); k.bol(c, 704, 33, 38, 13).bol(c, 686, 28, 14, 15).bol(c, 742, 24, 5, 10).bol(c, 736, 12, 8, 16).streng([(c, 690), (c, 711)], 8, 21, 0, 12).bol(c, 712, 8, 4.6, 22)
    k.streng([(842, 681), (858, 675), (c, 673), (898, 675), (912, 681)], 11, 12)
    for s in (-1, 1): k.streng([(c+s*3, 693), (c+s*15, 692), (c+s*28, 696)], 6, 18).bol(c+s*21, 705.4, 13, 9, 17).bol(c+s*12.6, 698.4, 5, 3.6, 15).bol(c+s*25, 725, 14.6, 6, 16, s*20).bol(c+s*24, 734, 17, 6, 15.4, s*32).streng([(c+s*4, 716), (c+s*15, 721)], 7, 17).streng([(c+s*34, 684), (c+s*34, 714)], 8, 10)


def rolwerk_89(k):
    """Het rolwerk boven aan een pilaster: een plaat met krullen, opengewerkt naast de middenstijl."""
    c = 879.4; om = lambda W: Polygon(W+[(2*c-x, y) for x, y in W[::-1]]).buffer(0)
    q = om([(847, 369), (849, 373), (855, 376), (856, 379.6), (850, 381), (846, 387), (842.8, 396), (843.4, 404), (847, 412), (853, 418), (859, 421.4), (862, 419), (866, 419), (866.6, 424), (862.6, 426), (864.6, 431), (863.6, 435), (861.4, 437), (864, 439), (868, 436), (868.4, 428.6), (877, 428.6), (877, 439), (873, 439), (871, 442), (872.6, 445.6), (876, 444), (877, 448), (879, 452.4)])
    for W in ([(863, 374), (870, 376), (877, 385.6), (877, 389), (872, 389.6), (868.6, 392.6), (863.4, 383)], [(869.6, 397.6), (874, 400.6), (877, 407), (877, 411.6), (872, 413), (872.6, 417.4), (877.6, 418.6), (877.6, 425), (868.4, 425), (867.6, 417.6), (866, 414.6), (869.4, 410), (868.4, 403)]): d = Polygon(W); q = q.difference(d).difference(scale(d, -1, 1, origin=(c, 0)))
    k.vorm(q.difference(scale(Point(c, 395).buffer(1), 3.6, 2.4)), 4.4, 1.8)


def hals_89(k):
    """Het halsblad van een kapiteel: een palmet met aan weerszijden een omkrullend blad."""
    c = 879; k.bol(c, 345, 3.6, 10, 7).bol(c, 356, 4, 3, 5)
    for s in (-1, 1):
        r = lambda W, b, h, e: k.streng(vloei([(c+s*x, y) for x, y in W], 4), b, h, 0, e)
        r([(3, 340), (10, 338), (18, 341), (26, 347), (34, 343)], 6, 5.6, 4); r([(20, 344), (25, 352), (30, 357), (34, 354), (31, 351)], 5, 5, 3.4); r([(3, 345), (7, 350), (3.6, 355)], 5, 5, 3); r([(11, 340), (14, 346), (13, 353)], 6, 4.6, 4); r([(17, 344), (18, 350), (23, 353)], 5, 4.4, 3)


def leeuw_89(cx, cy, a, b):
    """Een leeuwenkop van voren, a en b keer zo breed en hoog als die op de console."""
    def zet(k):
        X, Y = lambda x: cx+a*x, lambda y: cy+b*(y-202); bol_ = lambda x, y, rx, ry, h: k.bol(X(x), Y(y), rx*a, ry*b, h*a); str_ = lambda w, br, h, e=None: k.streng([(X(x), Y(y)) for x, y in w], br*a, h*a, 0, e and e*a)
        k.vorm(box(k.x0+.6, k.y0+.6, k.x0+(k.nx-2)*k.cel, k.y0+(k.ny-2)*k.cel), 3*a, 2); bol_(0, 196, 25, 30, 16); bol_(0, 238, 12, 9, 17); bol_(0, 248, 14, 11, 15); str_([(0, 186), (0, 212)], 11, 22, 14); bol_(0, 213, 8, 5, 25); str_([(-23, 173), (0, 169), (23, 173)], 10, 12)
        for s in (-1, 1): bol_(s*14.6, 187, 13, 13, 20); bol_(s*14.6, 208, 9, 9, 16); bol_(s*12.6, 202, 5, 4, 17); bol_(s*7.8, 221, 8.4, 8, 24); str_([(s*24, 172), (s*26, 200), (s*24, 228), (s*21, 252)], 12, 12)
    return zet


def loof_89(k):
    """Het fries van het bovenpaneel: links en rechts een rank die om een bloem krult."""
    for s in (-1, 1):
        X = lambda W: [(747.6+s*(747.6-x), y) for x, y in W]; r = lambda W, b, h=3.2, e=None: k.streng(vloei(X(W), 4), b, h, 0, e); o = lambda x, y, rx, ry, d=0, h=3: k.bol(*X([(x, y)])[0], rx, ry, h, s*-d)
        r([(743, 221), (741, 211), (738, 204), (731, 200.8), (724, 204), (720, 211), (715, 218), (708, 220), (703, 215), (702.4, 208), (706, 203.6), (711, 205)], 5); r([(724, 204), (722.6, 209), (727, 211)], 3.6); r([(720.6, 226), (722, 219), (727, 216.6)], 4.4, 3.2, 2.6); r([(735, 216.6), (741, 218), (743, 224)], 4.4, 3.2, 2.6); r([(709, 222), (703, 226.6)], 5, 3.2, 2)
        for x, y in ((730, 212.6), (725.6, 217.6), (735, 217.6), (730, 221.6)): o(x, y, 2.8, 3)
        for x, y, a, b, d in ((739, 226, 5.4, 2.4, 24), (744.6, 206, 2.6, 5.6, 0), (699.4, 210, 3, 2.4, 0), (710, 212, 3, 3.6, 30), (713.6, 203, 3, 3.4, 0), (717, 203, 2.4, 3, 0), (707, 225, 4.6, 2.4, 10)): o(x, y, a, b, d)


def wapen_89(k):
    """De console van opzij: een voluut die in een band naar beneden loopt, met de leeuw er in profiel voor."""
    k.vorm(Polygon(vloei([(616, 165), (624, 170), (630, 165.6), (639, 167), (641.6, 176), (641.6, 236), (641, 257), (622, 259.6), (588.6, 259.6), (588.6, 247), (600, 238), (610, 222), (617, 205), (620, 188), (616, 165)], 3)).buffer(0), 9, 5); k.vorm(Point(604, 178).buffer(14), 9, 2.4); k.streng(vloei([(612.6, 186), (607, 204), (597, 222), (589.6, 244)], 4), 9, 10)
    for x, y, a, b, h, d in ((602, 191, 8, 3.6, 8, 0), (602, 198, 7.4, 3.4, 7, 0), (623, 194, 9, 15, 15, 12), (617, 230, 8, 9, 15, 0), (636, 181, 5.6, 10, 13, 0), (634, 206, 7, 12, 12, 0), (634, 238, 8, 17, 13, 0), (600, 249, 11, 8, 13, 0), (624, 252, 14, 6.6, 12, 0), (612, 243, 5, 12, 14, 30)): k.bol(x, y, a, b, h, d)


def vrouw_89(k):
    """De vrouw in de nis, met de kap over het hoofd, een hand op de borst en de andere langs het lijf."""
    k.vorm(Polygon(vloei([(832, 1214), (840, 1211.6), (847, 1213), (850.6, 1222), (852, 1233), (860, 1240), (865, 1255), (868, 1272), (867, 1290), (865.6, 1302), (853, 1307), (850, 1318), (849, 1340), (849.6, 1366), (836, 1366), (829, 1370), (816, 1365), (815.6, 1358), (819, 1350), (818, 1335), (816.6, 1315), (817.4, 1300), (821, 1283), (825, 1272), (819, 1267), (818, 1257), (821, 1245), (826, 1238), (830, 1224), (832, 1214)], 3)).buffer(0), 18, 9)
    k.bol(840.6, 1224, 10, 14, 23).bol(840.6, 1226, 6.4, 8.6, 27).bol(842, 1250, 13, 16, 22).bol(828, 1296, 10, 28, 22).bol(822, 1361, 7, 5, 20)
    k.streng([(825, 1244), (822.6, 1258), (826, 1267)], 10, 24).streng([(825, 1267), (836, 1261), (841, 1253)], 8, 28).bol(841, 1252, 3.4, 4, 30).streng([(858, 1243), (862.4, 1262), (862, 1284)], 10, 24).bol(860, 1289, 4.4, 5, 24).streng([(849, 1270), (853, 1300)], 9, 21).streng([(841, 1270), (839, 1330), (840, 1360)], 13, 21)


def rots_89(k):
    """De rotswand achter de vrouw en het losse blok naast haar."""
    n = poort(788.4, 896.8, 1369, 1242); k.vorm(n.intersection(Polygon([(780, 1243), (793, 1236), (812, 1226), (826, 1214), (846, 1211), (871, 1201), (900, 1196), (900, 1380), (780, 1380)])), 4, 3); k.vorm(n.intersection(Polygon([(780, 1262), (793, 1271), (804, 1277), (807, 1290), (808, 1307), (817, 1317), (818, 1380), (780, 1380)])), 8, 4); k.vorm(n.intersection(Polygon([(870, 1241), (878, 1246), (884, 1264), (887, 1290), (900, 1284), (900, 1380), (852, 1380), (852, 1310), (869, 1299)])), 8, 4)
    k.vorm(box(852, 1314, 877.6, 1365).buffer(3), 17, 5, 8)


# ---- 1b: het bovenstuk met de doorsnede van de kroonlijst ----
def schijf_89(g, x, y, r, U): g.knop(x, y, r, f'r{r*.2:.2f}+{r*.22:.2f} r{r*.24:.2f} h{r*.16:.2f}-{r*.12:.2f} r{r*.1:.2f} k{r*.3:.2f}+{r*.14:.2f}', U, HOUT)


def pilaster_89(g, c, U):
    """Een pilaster op grote schaal: ionisch kapiteel, halsblad, rolwerk, groeven met een hangende baluster ervoor, en een maskerblok."""
    b = 37; F_ = [gleuf_88(c+x-4, c+x+4, y, 496) for x, y in ((-29, 428), (-18, 449), (18, 449), (29, 428))]+[gleuf_88(c+x-4, c+x+4, 531, 661) for x in (-29, -18, 18, 29)]+[gleuf_88(c+x-4, c+x+4, 643, 661) for x in (-6, 6)]+[gleuf_88(c-28+11.2*i-4, c-28+11.2*i+4, 754.6, 830).intersection(box(0, 0, 2000, 795)) for i in range(6)]
    groef_88(g, (c-b, 372, c+b, 795), U, F_, 2.6); V_80(g, (c-b+2.6, 334, c+b-2.6, 373), U, .4, HOUT); V_80(g, (c-b-2, 303, c+b+2, 795), 11, 1, HOUT); ion(g, c, 305.6, 341, 28.4, U, HOUT, 0); om_88(g, c-b, c+b, [(371.4, 2), (367, 2), (366.6, 1), (360, 4, 't'), (359.4, 1)], U)
    schuif_89(g, c-878.6, lambda: beeld_48(g, (843.4, 334.6, 914.6, 358.8), hals_89, .6, U-.4, 2.4, HOUT, 2, .3, 1, 0, None, B_89))
    # het rolwerk
    schuif_89(g, c-879.4, lambda: beeld_48(g, (841.8, 368, 917, 453), rolwerk_89, .5, U-.4, 4, HOUT, 2, .3, 1, 0, None, B_89))
    # de band en de baluster
    V_80(g, (c-b+3, 502, c+b-3, 522.6), U+2, 0, HOUT); [g.knop(c+s*23, 513, 4.6, 'k1+1.6 r1 h1.2-.8 r.6', U+2, HOUT) for s in (-1, 1)]
    P = [(635, 0), (632, 2.4), (627, 5.4), (622, 4.8), (620, 2.6), (529, 7.4), (528.8, 9.2), (524, 9.2), (523, 8.4), (502, 10.4), (500, 11.4), (496, 11.4), (495, 10), (484, 9.2), (474, 5), (467.4, 5), (466, 8.6), (462.6, 9.6), (460, 8.4), (458, 3), (452, .2)]; plat_89(g, U, .62, lambda: g.draai(c, 635, 0, [(635-y, r) for y, r in P], U, mat=HOUT))
    # het blok met het grijnzende masker
    W = U+6; V_80(g, (c-b, 668, c+b, 748), W, 0, HOUT)
    schuif_89(g, c-877.6, lambda: beeld_48(g, (839.8, 669.4, 915, 746), sater_89, .7, W-1, 4, HOUT, 2, .35, 1, 0, None, B_89))


def fig_1b(g):
    U, A = 12, 28; E_ = 973; snijd = 795; kn = box(0, 0, 2000, snijd)
    # het hoofdgestel; boven de pilasters springt het nog iets verder uit
    C = [(160, 0), (155, 5, 'h'), (152, 6), (145, 6), (145, 14), (138, 14), (137.5, 16), (135, 16), (131, 21, 'k'), (126, 22), (126, 42), (113, 42), (109, 47, 'h'), (106, 48), (105, 53), (102, 57, 'k'), (92, 65, 'z'), (89, 68), (87, 68)]; om_88(g, 604, E_, C, A, links=0); T = [(303, 5), (299, 5), (298, 0), (292, 0), (292, 6), (270, 6), (267, 8, 'k'), (266, 11), (260, 11)]; om_88(g, 571, E_, T, A, links=0)
    for x0, x1 in ((586, 656), (846, 925)): om_88(g, x0, x1, [(160, 0), (155, 5, 'h'), (152, 6), (145, 6), (145, 14), (138, 14), (137.5, 16), (135, 16), (131, 21, 'k'), (126, 22)], A+7); V_80(g, (x0, 126, x1, 163), A+7, 0, HOUT); [V_80(g, (x-5, 145.2, x+5, 155), A+21, 0, HOUT) for x in range(int(x0)+4, int(x1)+4, 18)]
    [V_80(g, (x-5, 145.2, x+5, 155), A+14, 0, HOUT) for x in (664, 683, 702, 721, 740, 759, 779, 800, 819, 835, 943, 963)]
    P, Q = (655, 173, 840, 253), (930, 171, 961, 249); V_80(g, (571, 91, E_, 303), A, 0, HOUT, [P, Q]); L = 'r.8+1.4 k2.6-1 r1.4 o1.6-2 r1'; vak_80(g, P, A, L, HOUT, diep=0); vak_80(g, Q, A, L, HOUT, diep=0); u = A-1.4; q = (690, 195, 804.6, 234); V_80(g, q, u+2, 0, HOUT); rand_(g, q, 'r.8+1.4 k2-2 r1.4', u+2, 1, HOUT); beeld_48(g, (696, 199.4, 799.2, 229), loof_89, .5, u+1.8, 1.2, HOUT, 2, .35, 1, 0, None, B_89)
    for v in ((745, 178, 751, 195.4), (745, 233.6, 751, 248)): V_80(g, v, u+1.6, 0, HOUT); rand_(g, v, 'p1.4+1', u+1.6, 1, HOUT)
    for v in ((661, 212, 690.4, 217.6), (804.2, 212, 835, 217.6)): V_80(g, v, u+1.6, 0, HOUT); rand_(g, v, 'p1.4+1', u+1.6, 1, HOUT)
    # de console van opzij, die van voren met de leeuwenkop, en het beslag op de architraaf
    V_80(g, (584.6, 162.4, 645, 262.6), A+14, 0, HOUT); beeld_48(g, (587, 163.6, 643.4, 261), wapen_89, .7, A+13.6, 3.6, HOUT, 2, .35, 1, 0, None, B_89)
    c = 881; V_80(g, (c-31, 162, c+31, 170), A+30, 0, HOUT); helling_88(g, (c-29, 169, c+29, 262), 169, A+26, 262, A+10); kantel_88(g, 200, A+20, 9.8, lambda: beeld_48(g, (851.4, 165.6, 911.4, 260), leeuw_89(881.4, 202, 1, 1), .7, -1, 4.4, HOUT, 2, .35, 1, 0, None, B_89))
    h = [(27, 273.4), (29, 276), (28.4, 280), (26, 283), (23.4, 284.4), (22, 283.4), (23.4, 281.6), (22, 280), (19, 280), (15, 284), (11, 289), (8, 291), (5, 291), (4, 294.6), (1, 296)]
    for x, w in ((620, 1), (881, 1), (951.4, .9)): V_80(g, Polygon([(x+a*w, y) for a, y in h]+[(x-a*w, y) for a, y in h[::-1]]).intersection(box(572, 0, E_+8, 999)), A+8, 0, HOUT); g.knop(x, 281, 4.2, 'k1+1.6 r1 h1.2-.8 r.6', A+8, HOUT)
    schijf_89(g, 748.6, 283, 6.4, A+6)
    # de pilasters met de zuil om de hoek
    V_80(g, (571, 303, 583, snijd), U, 0, HOUT); pilaster_89(g, 620, A-2); pilaster_89(g, 878.6, A-2); W = A-54
    i = len(g.b.d); V_80(g, Polygon([(920+r*math.sin(a), H_89+r*math.cos(a)) for j in range(30) for r, q in ((50, 0), (50, .2), (47.4, .36), (46.6, .6), (47.4, .84)) for a in [math.tau*(j+q)/30]]), snijd-384, 0, HOUT); d = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': d, 'm': [1, 0, 0, 0, 0, 0, 1, -W, 0, -1, 0, H_89-snijd]}); g.draai(920, 385, 50, 'r3 r.4+3 r4 r.4-2 t8+2 r.6-3 r18.6 r6+2 r9+4 r3', W, mat=HOUT); [bloemblad(g, 928+11*i, 359, 19, 11-2*i, 0, 2.4, W+math.sqrt(max(0, 2401-(8+11*i)**2)), .6, HOUT) for i in range(4)]
    P_ = [(0, 0), (0, 14), (3, 14.6), (5, 13), (9, 13), (12, 10), (19, 8.4), (23, 9.6), (26, 12.6), (29, 9.6), (33, 8.4), (40, 10), (43, 13), (47, 13), (49, 14.6), (52, 14)]; i = len(g.b.d); g.draai(0, H_89, 0, P_, 0, mat=HOUT); d = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': d, 'm': [0, 0, 1, 931, 0, 1, 0, 4, -1, 0, 0, H_89-322]}); V_80(g, (916, 302.4, 985, 311), 16, 12, HOUT); g.draai(920, 346, 41, [(0, 0), (43, 0)], W, mat=HOUT); V_80(g, (916, 260, E_, 306), 8, 40, HOUT)
    # het bovenpaneel, de regel met het masker en de bovenkant van het onderpaneel
    V_80(g, (656, 303, 842, snijd), U, 0, HOUT, [(661, 303.6, 832, 659), (660, 753, 833, 900)]); vak_80(g, (661, 303.6, 832, 659), U, 'r1+1.6 k4-2 r1', HOUT, diep=0); q = (689, 328, 808, 636); V_80(g, q, U+3, 0, HOUT, [(695.6, 334.6, 801.4, 629.4)]); rand_(g, q, 'r.8+1.8 o5-1.8 r.8', U+3, 1, HOUT); vak_80(g, (695.6, 334.6, 801.4, 629.4), U+3, 'r1+.8 k4.6-3 r4.6 r.6+1.2 k4-2.4 r1', HOUT, diep=0); w = U-.4; v = (718, 355.6, 780, 608.6); V_80(g, v, w+1.4, 0, HOUT); rand_(g, v, 'r.8+1.2 k1.8-1.2 r.6', w+1.4, 1, HOUT)
    for t in ((747.6, 359, 751.4, 417), (747.6, 547, 751.4, 605), (721, 480, 730, 484.4), (767.6, 480, 777, 484.4)): V_80(g, t, w+2.6, 0, HOUT)
    q = (729.6, 416.6, 768, 548); V_80(g, q, w+2.8, 0, HOUT); rand_(g, q, 'r.8+1.6 k1.8-2.2 r.6', w+2.8, 1, HOUT); snijwerk_85(g, (733, 420.4, 764.6, 544), w+2.2, 3.4, as_=748.8, kant=-1, grond=0, rond_op=1.4, cel=.45, mat=HOUT, bron=B_89)
    om_88(g, 656, 842, [(687.6, .6), (684.6, 2, 'k'), (684, 2), (677.4, 3), (677, 4.4), (672, 5.6, 'o'), (668, 5.6), (662, 2, 'h')], U, HOUT, 0, 0); om_88(g, 656, 842, [(752, 2), (748, 5.6, 'h'), (742, 5.6), (739, 4), (733, 2.6, 'h'), (731, 2.6), (728, .6, 'k')], U, HOUT, 0, 0)
    V_80(g, (661, 754, 832, snijd), U-3, 0, HOUT); knip_rand(g, (660, 753, 833, 1000), 'r1+1.6 k3.6-3 r1', U, kn, HOUT); v = box(687, 780, 806, 1000); V_80(g, v.intersection(kn), U+1, 0, HOUT); knip_rand(g, v, 'r1+1.6 o5-2.6 r3.6 r.6+1.4 k2-2 r.8', U+1, kn, HOUT)
    # de doorsnede: het houtwerk staat haaks op de wand en is vooraan doorgezaagd
    v = -(A+74); S_83(g, [(551, 110), (644, 110), (644, 128), (551, 128)], [(644, 110), (661, 91), (676, 90.6), (675, 94), (669, 97), (662, 108), (660, 110), (656, 113), (650, 119), (650, 130), (645, 130)], [(551, 129), (561, 129), (561, 164), (551, 164)], [(571, 129), (583, 129), (583, 164), (571, 164)], [(583.4, 129), (602, 129), (599, 140), (595, 143), (594, 154), (590, 156), (585, 163), (583.4, 163)], [(561.2, 129), (570.8, 129), (570.8, 302), (561.2, 302)], [(551, 264), (561, 264), (561, 302), (551, 302)], [(571, 264), (583, 264), (583, 302), (571, 302)], [(583.2, 264), (596, 264), (596, 269), (590, 273), (590, 295), (586, 301), (583.2, 301)], [(551, 302.3), (571, 302.3), (571, 343), (568, 343.4), (568, 404), (564, 412), (560, 404), (555, 420), (551, 410)], D=-A+4, d0=v); V_80(g, (551, 164, 561, 264), -v-8, -A+4, HOUT); V_80(g, (571, 164, 578, 264), -v-8, -A+4, HOUT); V_80(g, (578, 155, 583, 271), -v-9, -A+4, HOUT); V_80(g, (553, 404, 566, snijd), -v-10, -A+4, HOUT)


# ---- 1c en 1d: de voetstukken ----
def stuk_89(g, x0, x1, vak, U, hart=0):
    """Een zijde van een voetstuk: een verdiept paneel met twee lange diamantkussens, elk in een eigen lijstje."""
    vak_80(g, vak, U, 'r1+1.4 k2.4-3 r1', HOUT, diep=0); a, y0, e, y1 = vak; c = (a+e)/2
    for s in (-1, 1): v = tuple(sorted((c+s*3.6, c+s*36.2))); q = (v[0], y0+6.6, v[1], y1-6.6); V_80(g, q, U-1, 0, HOUT); rand_(g, q, 'r.8+1.4 k2.6-1.4 r.6', U-1, 1, HOUT); kussen_88(g, (q[0]+4, q[1]+4, q[2]-4, q[3]-4), U-1, 6)


def fig_1c(g):
    c, U = 604.4, 30; b = (568, 641); e = (549.2, 659.6); F_ = [gleuf_88(c-28.9+11.56*i-4, c-28.9+11.56*i+4, 800, 835).intersection(box(0, 820, 2000, 900)) for i in range(6)]
    groef_88(g, (b[0], 820, b[1], 850), U, F_, 2.6); om_88(g, *b, [(873, 14), (862, 14, 't'), (860, 14), (852, 6, 'h'), (850, 6), (843, 8, 't'), (843, 4), (839, 0, 'h')], U); V_80(g, (b[0], 849, b[1], 894), U, 0, HOUT); V_80(g, (c-55.6, 873, c+55.6, 893.4), U+19, 0, HOUT)
    om_88(g, *e, [(944, 1.4), (939, 1.4), (939, 6.4), (931, 6.4), (930, 7.4), (912, 16, 'k'), (912, 20.4), (909, 20.4), (909, 27.4), (900, 20.4, 'k'), (898, 19.4), (893, 13)], U); P, Q = (560.6, 957, 647, 1060), (559.6, 1149, 646.4, 1252); V_80(g, (e[0], 893, e[1], 1301), U, 0, HOUT, [P, Q]); stuk_89(g, *e, P, U); stuk_89(g, *e, Q, U)
    V_80(g, (546, 1071, 662, 1138), U+4, 0, HOUT); [schijf_89(g, x, 1104, 14, U+4) for x in (584, 623.6)]; om_88(g, *e, [(1316, 32.4), (1300, 32.4), (1300, 28), (1290, 25.4, 't'), (1288, 25.4), (1281, 16.4, 'o'), (1280, 11.4), (1278, 11.4), (1278, 8.4), (1271, 8.4), (1265, 2.4, 'h'), (1263, 0)], U)


def fig_1d(g):
    U, W, b = 30, 12, (782.4, 904); links = 731; V_80(g, (links, 830, b[0]+1, 1102), W, 0, HOUT, [(690, 1084, 774.6, 1200)]); kn = box(links, 0, 2000, 1102); V_80(g, box(links, 1086, 773, 1102), W-3, 0, HOUT); knip_rand(g, (690, 1084, 774.6, 1200), 'r1+1.4 k3-3 r1', W, kn, HOUT)
    P = (789.6, 908, 897, 1070.6); V_80(g, (b[0], 830, b[1], 1102), U, 0, HOUT, [P]); V_80(g, (783, 820, 904.6, 835), U+1, 0, HOUT)
    K = [(860, 2.6), (858, 2.6), (858, 5), (854, 5), (848.6, 11, 'k'), (848.6, 14), (846, 14), (846, 15), (843, 15), (839, 10, 'k'), (837, 6), (834, 3)]; M_ = [(900, 2), (896, 2), (896, 3.4), (890, 3.4), (887, 4.6, 'h'), (885, 8), (882, 8)]; om_88(g, *b, K, U); om_88(g, *b, M_, U); om_88(g, links, b[0], K, W, HOUT, 0, 0); om_88(g, links, b[0], M_, W, HOUT, 0, 0)
    vak_80(g, P, U, 'r1+1.6 k2.4-3 r.6 r.6+.6 k1.6-1.2 r.6', HOUT, diep=0); boven = box(780, 900, 910, 997).union(box(818, 990, 869, 1001)); [snijwerk_85(g, (799, 917, 887, 1064), U-2, 6, as_=843.4, kant=s, grond=0, sluit=v, rond_op=2, cel=.6, mat=HOUT, bron=B_89, binnen=b) for s, v, b in ((-1, 1.2, boven), (1, 1.8, box(780, 900, 910, 1090).difference(boven.buffer(-2.6))))]; schijf_89(g, 843.6, 991, 7, U+1.6)
    V_80(g, (780.6, 1078, 906, 1102), U+4, 0, HOUT); [plat_89(g, U+4, 1, lambda: [V_80(g, Point(x, 1102).buffer(r).intersection(kn), U+4+h, 0, HOUT) for r, h in ((7.6, 1.4), (4.6, 2.4))]) for x in (820.6, 868)]; V_80(g, (links, 1077, b[0], 1079), W+1.6, 0, HOUT)


# ---- 1e: een nis met beeld uit de boezem ----
def fig_1e(g):
    c, U, W = 842.6, 12, 24; x0, x1 = 684, 966; cy, ri, ro = 1242, 55, 69.6; nis = poort(c-ri, c+ri, 1369, cy); Z = [(745, 1), (939, 1)]
    V_80(g, (x0, 1126, x1, 1457), U-8, 0, HOUT, [nis]); V_80(g, (722, 1170, 962, 1384), U, 0, HOUT, [nis]); V_80(g, nis.buffer(1), U-40, 44-U, HOUT); V_80(g, nis.buffer(4, join_style=2).difference(nis), U-3, 40-U, HOUT)
    # architraaf, met de stompjes van de fries erboven
    A = [(1173, 0), (1170, 2, 'k'), (1166, 2), (1166, 0), (1154, 0), (1152, 1.6, 'k'), (1151.6, 3), (1147, 5, 'k'), (1146, 5)]; V_80(g, (x0, 1125, x1, 1173), U+3, 0, HOUT); om_88(g, x0, x1, A, U+3, HOUT, 0, 0)
    for x, _ in Z: V_80(g, (x-19, 1146, x+19, 1172.4), U+17, 0, HOUT); om_88(g, x-19, x+19, A, U+17); V_80(g, (x-14, 1125, x+14, 1146), U+14, 0, HOUT, [(x-10, 1110, x+10, 1140)]); V_80(g, (x-10, 1125, x+10, 1140), U+12, 0, HOUT); schijf_89(g, x, 1160.6, 3.8, U+17)
    schijf_89(g, c, 1160.6, 3.8, U+3); V_80(g, (763, 1125, 922, 1141), U+5, 0, HOUT); om_88(g, 763, 922, [(1142.6, 0), (1141, 1.6, 'k'), (1139.6, 1.6)], U+5)
    # de zuilen op hun voetstuk, met de pijler erachter
    for x, _ in Z:
        a = x-c; V_80(g, (x-27, 1172, x+27, 1384), U+3, 0, HOUT, [(x-21.4, 1188, x-15, 1257), (x-22, 1295, x-17, 1354), (x+15, 1188, x+21.4, 1257), (x+17, 1295, x+22, 1354)]); V_80(g, (x-23, 1187, x+23, 1355), U+1, 0, HOUT); [V_80(g, (x+s*22-7, 1263, x+s*22+7, 1290), U+5, 0, HOUT) for s in (-1, 1)]; [schijf_89(g, x+s*23, 1276.6, 3.4, U+5) for s in (-1, 1)]
        V = U+14; g.draai(x, 1370, 17.2, 'r5+7.4 t4.6+1 r.8-4 s2.4-1 r.6 t2.4-1 r1-2', V, mat=HOUT); g.draai(x, 1354.6, 17.2, [(0, 0), (52, -.2), (105, -1.8), (157, -3.6)], V, mat=HOUT); g.draai(x, 1198, 13.6, 'r.4+1 t3.4+0 r.6-1 r14', V, mat=HOUT); [bloemblad(g, x+t*8.4, 1193, 9, 6, 0, 2, V+math.sqrt(185-(t*8.4)**2), .6, HOUT) for t in (-1, 0, 1)]; ion(g, x, 1171.4, 1185.6, 14, V+13.6, HOUT, -V+6); V_80(g, (x-27, 1369, x+27, 1384), U+32, 0, HOUT)
    # de boog: getande rand, sluitsteen, blokken met schijven en paneeltjes
    P_ = lambda r, t: (c+r*math.sin(math.radians(t)), cy-r*math.cos(math.radians(t))); wig = lambda r0, r1, a, b, n=9: Polygon([P_(r1, a+(b-a)*i/n) for i in range(n+1)]+[P_(r0, b+(a-b)*i/n) for i in range(n+1)]); w = U+5; V_80(g, wig(ri, ro, -90, 90, 36), w, 0, HOUT); V_80(g, wig(ro-1.6, ro+.8, -90, 90, 36), w+1.4, 0, HOUT); V_80(g, wig(ri-.4, ri+1.6, -90, 90, 36), w+1, 0, HOUT)
    g.samen(lambda: [bol(g, *P_(ri-1.6, -87+5.8*i), 2.4, 2.4, uit=w-3, hoog=3.4, mat=HOUT) for i in range(31)])
    for a, b in ((-81, -53), (-37, -10), (10, 37), (53, 81)): V_80(g, wig(ri+4, ro-3.4, a, b), w+1, 0, HOUT); rand_(g, wig(ri+4, ro-3.4, a, b, 5), 'r.6+1 k1.2-1', w+1, 1, HOUT)
    for t in (-90, -45, 45, 90): x, y = P_((ri+ro)/2, t); X = lambda p, q: (x+p*math.cos(math.radians(t))+q*math.sin(math.radians(t)), y+p*math.sin(math.radians(t))-q*math.cos(math.radians(t))); V_80(g, [X(-6.4, -8), X(6.4, -8), X(6.4, 8.4), X(-6.4, 8.4)], w+2.6, 0, HOUT); schijf_89(g, x, y, 4, w+2.6)
    V_80(g, [(834, 1172), (851.4, 1172), (849, 1188.6), (836.4, 1188.6)], w+6, 0, HOUT); schijf_89(g, c, 1179.4, 3.6, w+6)
    for s in (-1, 1):
        q = Polygon([(c+s*66, 1177), (c+s*41, 1177), (c+s*66, 1202)]); V_80(g, q, U+1, 0, HOUT); rand_(g, q, 'r.6+1.4 k2-1 p4.4+3.4', U+1, 1, HOUT)
        # impost en boogstijl
        a, b = sorted((c+s*ri, c+s*72)); Q = [(min(c+s*62, c+s*67.6), y0, max(c+s*62, c+s*67.6), y1) for y0, y1 in ((1266, 1299), (1319, 1350))]; V_80(g, (a, 1242, b, 1384), w, 0, HOUT, Q); [vak_80(g, q, w, 'r.4+.4 k.8-1.2 r.3', HOUT, diep=0) for q in Q]; om_88(g, a, b, [(1261, 0), (1259.6, 1, 't'), (1257, 1), (1256, 0), (1250, 1), (1247, 4, 'o'), (1243, 5)], w); V_80(g, (a-.6, 1303, b+.6, 1314), w+2, 0, HOUT); schijf_89(g, (a+b)/2, 1308.6, 3.6, w+2); om_88(g, a, b, [(1384, 5), (1369, 5), (1364, 5, 't'), (1360, 2, 'h'), (1356, 2.6, 't'), (1354, 0)], w)
    # het beeld van een vrouw in een kapmantel, voor een rotswand
    beeld_48(g, (786.6, 1196, 898.4, 1369), rots_89, .9, U-40, 1.4, HOUT, 2, .4, 1, 0, None, B_89); beeld_48(g, (813, 1209.6, 870, 1371), vrouw_89, .6, U-32, 3.4, HOUT, 2, .35, 1, 0, None, B_89)
    V_80(g, nis.intersection(box(0, 1370, 2000, 1400)).buffer(.5), U-1, 40-U, HOUT); V_80(g, (c-ri, 1368.6, c+ri, 1384), U-2, 30, HOUT)
    # het veld ernaast, de sokkel met leeuwenkoppen en het frieslijstje eronder
    kn = box(x0, 0, x1, 9e3); V_80(g, (x0, 1172, 713, 1382), U-7, 0, HOUT); knip_rand(g, (600, 1177, 713, 1378), 'r1+2.4 k3-1.6 r1.6 r.6+1 k1.6-1.6 r.6', U-7, kn, HOUT)
    B = [(1405, .6), (1402, 1.6), (1400, 1.6), (1391, 6, 'o'), (1391, 7), (1385, 8.6, 't'), (1384.6, 6), (1382, 6)]; V_80(g, (x0, 1382, x1, 1457), U, 0, HOUT, [(640, 1407, 712, 1437), (775, 1407, 908, 1437)]); om_88(g, x0, x1, B, U, HOUT, 0, 0); om_88(g, x0, x1, [(1457, 5), (1452, 5), (1449, 2.4, 'h'), (1446, 2.4), (1441, .6, 'k')], U, HOUT, 0, 0); vak_80(g, (775, 1407, 908, 1437), U, 'r.8+1.2 k2-2.2 r.8', HOUT, diep=0); V_80(g, (x0, 1408, 711, 1436), U-1, 0, HOUT); knip_rand(g, (640, 1407, 712, 1437), 'r.8+1.2 k2-2.2 r.8', U, kn, HOUT)
    for x, _ in Z: V_80(g, (x-27, 1382, x+27, 1405), U+28, 0, HOUT); om_88(g, x-27, x+27, B, U+28); V_80(g, (x-25, 1404, x+25, 1457), U+22, 0, HOUT); schuif_89(g, x-745, lambda: beeld_48(g, (718, 1405.4, 770.4, 1440.6), leeuw_89(743.6, 1416, .87, .6), .6, U+21, 3.4, HOUT, 2, .35, 1, 0, None, B_89)); om_88(g, x-25, x+25, [(1457, 5), (1452, 5), (1449, 2.4, 'h'), (1446, 2.4), (1441, .6, 'k')], U+22)


# ---- 1f: de plattegrond ----
def fig_1f(g):
    h, V = 44, 2.4; vloer = [box(103.4, 1416+8*i, 610, 1416+8*(i+1)-.4).difference(box(90, 1425, 164, 1470)) for i in range(6)]+[box(500, 1325+8*i, 610, min(1416, 1325+8*(i+1))-.4) for i in range(12)]; [V_80(g, q.intersection(box(0, 0, 610, 1457)), V, 0, AHORN) for q in vloer]
    def wand(top, mat, kop_, vakken): [(V_80(g, q, top, 0, mat), V_80(g, g.vorm(q).buffer(-.06, join_style=2), top+.6, -top+.3, kop_)) for q in vakken]
    # alles wat op de plaat zwart is, is doorgesneden
    wand(h, HOUT, NOTEN, [box(103.4, 1420.6, 114.4, 1425.4).union(box(103.4, 1418.6, 111.6, 1427.4)), unary_union([box(157, 1421, 171.6, 1425.6), box(160, 1419.4, 171.6, 1427.6), box(164, 1427, 170.6, 1457.6), box(164, 1454.4, 180, 1457.6), box(170, 1446, 172, 1455)]), box(221, 1454.8, 232.6, 1457.6), unary_union([box(273, 1455, 292, 1457.6), box(281, 1452.4, 291.4, 1456.4)]), box(487, 1453.6, 499, 1457.6), unary_union([box(520.6, 1454.4, 538, 1457.6), box(526, 1451.4, 535, 1456)]), box(563, 1454, 574, 1458.6), unary_union([box(598, 1454.6, 610, 1457.6), box(606.6, 1447, 610, 1457)]), box(607, 1413, 610, 1422), box(607, 1378.4, 610, 1388), unary_union([box(527, 1341, 538.4, 1353.4), box(538, 1343.4, 608, 1350.6), box(606.8, 1341, 610, 1353.4)])])
    wand(h, WIT, BAK, [unary_union([box(330, 1450.6, 460, 1456.4), box(324, 1453, 331, 1457.2), box(459, 1454, 465, 1457)])]); wand(h-4, HOUT, NOTEN, [box(a, 1456, e, 1457.6) for a, e in ((180.2, 220.8), (232.8, 272.8), (292.2, 323.8), (465.2, 486.8), (499.2, 520.4), (538.2, 562.8), (574.2, 597.8))]); wand(h-4, HOUT, NOTEN, [box(608.6, a, 610, e) for a, e in ((1325, 1340.8), (1353.6, 1378.2), (1388.2, 1412.8), (1422.2, 1446.8))]+[box(103.4, 1396, 104.8, 1418.4)])
    V_80(g, (114.4, 1421.8, 157, 1424.2), h-3, 0, HOUT); V_80(g, (529.4, 1353.4, 534.8, 1451.4), 17, 0, HOUT); V_80(g, (530.6, 1353.4, 533.6, 1451.4), 18, -16.6, NOTEN)
    for v, c, y in (((331.6, 1426.6, 346.6, 1450.6), 339, 1434), ((441.4, 1427.6, 457, 1450.6), 449.2, 1435)): V_80(g, v, 12, 0, GEELMARMER); V_80(g, Point(c, y).buffer(6.4), 14, 0, GEELMARMER); V_80(g, Point(c, y).buffer(5, quad_segs=10), h, 0, GRIJSMARMER); V_80(g, Point(c, y).buffer(4.94, quad_segs=10), h+.6, -h+.3, LOOD)
    V_80(g, (347, 1430, 441, 1450.6), V+1.4, 0, GRIJSMARMER)


@blad(B_89, 'Wandbetimmering', (-26, 14), H_89)
def _(b, H):
    g = Gevel(b, H, B_89)
    for f in (fig_1a, fig_1b, fig_1c, fig_1d, fig_1e, fig_1f): f(g)
