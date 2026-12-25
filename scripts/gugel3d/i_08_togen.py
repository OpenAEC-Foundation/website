"""Deel I, plaat 38 en 39: venstertogen in natuursteen en baksteen."""
import numpy as np
from scipy import ndimage as nd
from shapely.ops import polygonize
from i_07_baksteen import *
from scan import LETTERS, masker


# ---- Natuursteenwerk uit voeglijnen ----
def stenen_uit(vak, lijnen, gat=None):
    """De stenen van een muurvak: alles wat de voeglijnen (punten op de plaat) omsluiten, zonder de opening."""
    m = box(*vak) if len(vak) == 4 and not hasattr(vak[0], '__len__') else Polygon(vak); m = m.difference(gat) if gat is not None else m
    randen = [m.boundary, *[LineString(langer(pad_(l))) for l in lijnen]]; return [q for q in polygonize(unary_union(randen)) if q.area > 6 and m.buffer(.1).contains(q.representative_point())]


def langer(p, d=3.):
    """Een voeglijn aan beide kanten iets doortrekken, zodat hij zeker aansluit op de voeg waar hij op uitkomt."""
    def door(a, b): l = math.hypot(a[0]-b[0], a[1]-b[1]) or 1; return (a[0]+(a[0]-b[0])*d/l, a[1]+(a[1]-b[1])*d/l)
    return [door(p[0], p[1]), *p, door(p[-1], p[-2])]


def kussens(g, stenen, uit=5, voeg=4.6, rand=1.4, mat=N, diep=14):
    """Blokken met een schuin afgeronde rand: twee lagen, de voorste iets kleiner."""
    for q in stenen:
        a, b = q.buffer(-voeg/2, join_style=2), q.buffer(-voeg/2-rand, join_style=2)
        for d in delen(a): g.vlak(d, uit-1.6, diep, mat)
        for d in delen(b): g.vlak(d, uit, 2-uit if uit < 2 else -uit+3, mat)


def muurwerk(g, vak, lijnen, gat=None, uit=5, voeg=4.6, rand=1.4, spiegel=None, diep=16):
    """Muur van natuursteen met diepe voegen; `lijnen` zijn (x0, y0, x1, y1, …) en met `spiegel` ook gespiegeld om die as."""
    l = [pad_(v) for v in lijnen]; l += [[(2*spiegel-x, y) for x, y in v] for v in l] if spiegel else []; s = stenen_uit(vak, l, gat); kussens(g, s, uit, voeg, rand, diep=diep)
    m = box(*vak) if not hasattr(vak[0], '__len__') else Polygon(vak); [g.vlak(d, 0, diep) for d in delen(m.difference(gat) if gat is not None else m)]


def pad_(v): return list(zip(v[::2], v[1::2])) if not hasattr(v[0], '__len__') else list(v)


def bossage(g, stenen, vak, uit=0, hoog=9, cel=2.4, voeg=5, zaad=3, mat=N):
    """Ruw behakte blokken: een hoogteveld met een brokkelig oppervlak binnen elke steen; de voegen blijven vlak."""
    x0, y0, x1, y1 = vak; n, m = int((x1-x0)/cel)+1, int((y1-y0)/cel)+1; k = 4; r = np.random.default_rng(zaad); h = np.zeros((m, n))
    ruis = lambda s: (lambda a: (a-a.min())/(a.max()-a.min()))(nd.gaussian_filter(r.random((m+12, n+12)), s)[6:-6, 6:-6]); knik = lambda s: 1-np.abs(2*ruis(s)-1); f = .5*knik(2.2)+.3*ruis(1.1)+.2*ruis(3.5); f = (f-f.min())/(f.max()-f.min())
    for q in stenen:
        s = masker(affinity.scale(affinity.translate(q.buffer(-voeg/2, join_style=2), -x0, -y0), k/cel, k/cel, origin=(0, 0)), (m*k, n*k), 0, 0); d = nd.distance_transform_edt(s)[::k, ::k][:m, :n]/k*cel; h = np.maximum(h, (d > 0)*(np.clip(d/3.2, 0, 1)**.6*.42+np.clip(d/7, 0, 1)*.5*f+.06*f))
    t = ''.join(LETTERS[int(round(min(1, max(0, w))*63))] for w in h.ravel()); g.zet(mat, 10, round(x0, 1), round(g.H-y0, 1), [cel, n, round(-uit, 1), hoog], t)


# ---- Halve bogen in baksteen ----
class Halfboog:
    """De linker- (kant=-1) of rechterhelft (kant=1) van een rondboog, afgesneden op x = snij, met rechte benen tot y1."""
    def __init__(s, g, m, cx, cy, y1, snij, kant): s.g, s.m, s.cx, s.cy, s.y1, s.k = g, m, cx, cy, y1, kant; s.snij = snij

    def a(s, r): return math.degrees(math.acos((s.snij-s.cx)/r))                       # hoek van de snede op straal r

    def hoeken(s, r): return (180, s.a(r)) if s.k < 0 else (s.a(r), 0)

    def vlak(s, r0, r1, uit, mat, diep=14, been=True):
        a0, a1 = s.hoeken(r1); b0, b1 = s.hoeken(r0); w = [*cirkelboog(s.cx, s.cy, r1, a0, a1, stap=2.5), *([(s.cx+r1, s.y1), (s.cx+r0, s.y1)] if s.k > 0 and been else []), *cirkelboog(s.cx, s.cy, r0, b1, b0, stap=2.5), *([(s.cx-r0, s.y1), (s.cx-r1, s.y1)] if s.k < 0 and been else [])]
        s.g.vlak(Polygon(w).buffer(0), uit, diep, mat); return Polygon(w).buffer(0)

    def stenen(s, r0, r1, n, uit, mats, been=0, voeg=1., diep=14):
        """n stenen langs de kwartboog; `been` = aantal lagen in het rechte deel."""
        a0, a1 = s.hoeken((r0+r1)/2); mats = mats if hasattr(mats, '__len__') else (mats,); h = s.snij; s.snij += s.k*1.4; s.vlak(r0, r1, uit-1.2, MORTEL, diep-1, been=bool(been)); s.snij = h
        for i in range(n): s.g.boogstenen(s.cx, s.cy, r0, r1, 1, uit, a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n, voeg, mats[i % len(mats)], diep)
        x0, x1 = sorted((s.cx+s.k*r0, s.cx+s.k*r1)); h = (s.y1-s.cy)/been if been else 0
        for i in range(been): s.g.vlak((x0, s.cy+i*h+voeg/2, x1, s.cy+(i+1)*h-voeg/2), uit, diep, mats[i % len(mats)])

    def lijst(s, r, leden_, uit, mat, been=True):
        a0, a1 = s.hoeken(r); w = cirkelboog(s.cx, s.cy, r, a0, a1, stap=2.5); w = ([(s.cx-r, s.y1)] if s.k < 0 and been else [])+w+([(s.cx+r, s.y1)] if s.k > 0 and been else []); s.g.lijst(w, leden_, uit, 0, mat, 1)

    def tanden(s, r0, r1, n, uit, hoog, mat, been=0, soort='ruit'):
        """Hondstanden of zaagtanden langs de boog: spitse blokjes op een verdiepte band."""
        r = (r0+r1)/2; a0, a1 = s.hoeken(r); l = (s.y1-s.cy)/been if been else 0; w = (r1-r0)/2
        for i in range(n+been):
            if i < n: t = math.radians(a0+(a1-a0)*(i+.5)/n); x, y, ux, uy, b = s.cx+r*math.cos(t), s.cy-r*math.sin(t), math.cos(t), -math.sin(t), r*math.radians(abs(a1-a0))/n/2
            else: x, y, ux, uy, b = s.cx+s.k*r, s.cy+(i-n+.5)*l, s.k, 0, l/2
            p = lambda e, f: (x+ux*e*w*.96-uy*f*b*.94, y+uy*e*w*.96+ux*f*b*.94)
            if soort == 'ruit': piramide(s.g, [p(-1, -1), p(1, -1), p(1, 1), p(-1, 1)], uit, hoog, mat)
            elif soort == 'zaag': s.g.vlak([p(-1, -1), p(1, 0), p(-1, 1)], uit+hoog, hoog+1-uit if uit > 0 else hoog+1, mat)


def wigwerk(g, cx, cy, a0, a1, n, wig, voeg=1., diep=14):
    """Segmentboog van n wiggen van hoek a0 naar a1; `wig(i)` geeft de stukken [(r0, r1, materiaal, uitsprong), …]."""
    for i in range(n):
        for r0, r1, mat, uit in wig(i): g.boogstenen(cx, cy, r0, r1, 1, uit, a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n, voeg, mat, diep)


@blad('040L', 'Venstertogen: vijfentwintig bogen en strekken in natuursteen en baksteen', (16, -6), 1506)
def _(b, H):
    g = Gevel(b, H)
    def rij(ys, x0, x1): return [(x0, y, x1, y) for y in ys]
    def staan(y0, y1, *xs): return [(x, y0, x, y1) for x in xs]
    def raamlijst(v, leden_='r5+3 h3+2 r3', uit=0): g.omlijst(v, leden_, uit)

    # 1 tot 4: latei en strekken boven een venster met een vlakke omlijsting.
    v = (90, 150, 280, 270); gat = box(131, 205, 239, 270); muurwerk(g, v, [*rij((178,), 90, 280), *rij((205, 231, 258), 90, 131), *rij((205, 231, 258), 239, 280), (131, 205, 239, 205), *staan(150, 178, 101, 155, 209, 265), *staan(178, 205, 128.5, 241), *staan(205, 231, 103.5, 266.5), *staan(258, 270, 103.5, 266.5)], gat)
    g.lijst([(142.5, 270), (142.5, 217), (227.5, 217), (227.5, 270)], 'r5+2 k3+2 r3.4', 0, 0); g.vlak((140, 215, 230, 270), -8, 4, GLAS)
    c = 421.5; v = (302, 148, 536, 268); gat = box(367.5, 217, 475.5, 268); muurwerk(g, v, [*rij((174,), 302, 536), *rij((201,), 302, 363.5), *rij((228, 255), 302, 367.5), *staan(148, 174, 340, 393.5), *staan(174, 201, 312.5), *staan(201, 228, 341), *staan(228, 255, 312.5), *staan(255, 268, 341), (351.5, 174, 368, 217), (379, 174, 390, 217), (406, 174, 411, 217)], gat, spiegel=c)
    g.lijst([(377, 268), (377, 226), (466, 226), (466, 268)], 'r5+2 k2+2 r2.4', 0, 0); g.vlak((375, 224, 468, 268), -8, 4, GLAS)
    c = 655; v = (563, 144, 747, 263); gat = box(599, 224, 711, 263); muurwerk(g, v, [*rij((170,), 563, 747), (563, 197, 590, 197, 599.5, 224), (563, 224, 599, 224), (563, 250.5, 599, 250.5), *staan(144, 170, 591), (655, 144, 655, 170), *staan(170, 197, 572), *staan(224, 250.5, 572), (612, 170, 622, 224), (640, 170, 644, 224)], gat, spiegel=c)
    g.lijst([(608, 263), (608, 232), (702, 232), (702, 263)], 'r5+2 k2+2 r2', 0, 0); g.vlak((606, 230, 704, 263), -8, 4, GLAS)
    c = 878; v = (770, 138, 986, 260); k = lambda x0, x1, y, top: (lambda q: (q[0], q[1], q[2], q[3]))(Metsel.segment(None, x0, x1, y, top)); cx, cy, r, a = k(822, 934, 209, 197); gat = Polygon([(934, 260), (822, 260), *cirkelboog(cx, cy, r, 90+a, 90-a, stap=2)])
    muurwerk(g, v, [*rij((164,), 770, 986), (770, 190.5, 814.5, 190.5), (814.5, 164, 814.5, 190.5, 823, 209), (770, 217, 822, 217), (770, 244.5, 822, 244.5), *staan(138, 164, 795, 850.5), *staan(190.5, 217, 795), *staan(244.5, 260, 795), (837, 164, 843.5, 202), (864.5, 164, 867, 199)], gat, spiegel=c)
    q = k(832.5, 923.5, 215, 208); g.lijst([(832.5, 260), (832.5, 215), *cirkelboog(*q[:3], 90+q[3], 90-q[3], stap=2)[1:-1], (923.5, 215), (923.5, 260)], 'r4+2 k2+2 r3', 0, 0); g.vlak((831, 206, 925, 260), -8, 4, GLAS)

    # 5 tot 8: bogen met een sluitsteen; de voegen van de wiggen lopen door in de lagen.
    def sleutel(x0, x1, y0, xa, xb, y1, kap, uit=9):
        c = (x0+x1)/2; g.vlak([(x0, y0), (x1, y0), (xb, y1), (xa, y1)], uit, 10); g.kroon(x0-1, x1+1, y0+2, 'r2+2 k3+3 r3+1', uit, links=2, rechts=2, diep=uit+2); [g.vlak([(c+s*(x1-c)*.86, y0+2), (c+s*(x1-c)*.72, y0+2), (c+s*(xb-c)*.62, y1-9), (c+s*(xb-c)*.78, y1-9)], uit+1.6, 2) for s in (-1, 1)]
        for i in range(7): t = math.radians(-150+20*i); bloemblad(g, c+1.5*math.cos(t), y0+4-1.5*math.sin(t), 14 if 1 < i < 5 else 12, 5, 90+20*(i-3)+90, hoog=3, uit=uit, punt=0)
        g.vlak([(c-1.6, y0+18), (c+1.6, y0+18), (c+1.2, y1-9), (c-1.2, y1-9)], uit+1.8, 2); g.kroon(c-(xb-c)*.94, c+(xb-c)*.94, y1-6, 'r2+1.6 r1.4+1', uit, links=2, rechts=2, diep=2)
    c = 188; v = (93, 322, 283, 462); cx, cy, r, a = k(135, 241, 390, 380); gat = Polygon([(241, 462), (135, 462), *cirkelboog(cx, cy, r, 90+a, 90-a, stap=2)]); muurwerk(g, v, [(93, 347, 146, 347, 154.5, 387), (93, 374, 128, 374, 135.5, 390), *rij((401, 428, 455), 93, 135), *staan(322, 347, 130.5), *staan(347, 374, 106), *staan(401, 428, 107), *staan(455, 462, 107), (170, 322, 176, 384)], gat, spiegel=c); sleutel(170, 206, 322, 176, 200, 380.5, 1); g.vlak(gat.buffer(1), -10, 13, GLAS)
    c = 423.5; v = (305, 318, 539, 462); boog = lambda c, cy, r, y1: Polygon([(c+r, y1), (c-r, y1), *cirkelboog(c, cy, r, stap=4)]); gat = boog(c, 420, 53.5, 462); ring_ = boog(c, 420, 82, 420); muurwerk(g, v, [*[(305, y, c-math.sqrt(max(0, 82.**2-(420-y)**2)), y) for y in (343, 372, 399)], (305, 425.5, 370, 425.5), (305, 452, 370, 452), *staan(318, 343, 368.5), (c, 318, c, 338), *staan(343, 372, 342), *staan(452, 462, 341)], unary_union([gat, ring_]), spiegel=c)
    kussens(g, [Polygon([*cirkelboog(c, 420, 82, 180-20*i, 160-20*i, stap=4), *cirkelboog(c, 420, 53.5, 160-20*i, 180-20*i, stap=4)]) for i in range(9)], 7); g.vlak(ring_.difference(gat), 0, 16); g.vlak(gat.buffer(1), -10, 13, GLAS)
    c = 655; v = (565, 316, 745, 459); gat = boog(c, 415, 56, 459); muurwerk(g, v, [(565, 339.5, 611, 339.5, 627, 366), (565, 367, 592, 367, 611, 383), (565, 395.5, 583, 395.5, 603, 403), (565, 420, 599, 420), (565, 447, 599, 447), *staan(316, 339.5, 593), *staan(339.5, 367, 572.5), *staan(395.5, 420, 573), *staan(447, 459, 573), (636, 316, 647, 360)], gat, spiegel=c); g.boog(c, 415, 47.5, 'r4+2 k2+2 r2', 0, onder=459); g.vlak(gat.buffer(-3), -10, 13, GLAS)
    c = 877.5; v = (770, 312, 988, 455); gat = boog(c, 412, 53, 455); muurwerk(g, v, [(770, 337, 829.5, 337, 847.5, 366), (770, 364, 813.5, 364, 835, 382), (770, 391, 803, 391, 826, 399), (770, 417.5, 824.5, 417.5), (770, 444, 824.5, 444), *staan(312, 337, 829.5), *staan(337, 364, 813.5), *staan(364, 391, 803), *staan(391, 417.5, 792.5), *staan(444, 455, 792.5), (857.5, 312, 867.5, 360)], gat, spiegel=c); g.boog(c, 412, 47.5, 'r4+2 r1.4', 0, onder=455); sleutel(857.5, 897.5, 312, 867.5, 887.5, 359, 1); g.vlak(gat.buffer(-3), -10, 13, GLAS)

    # 9 en 10: strekken binnen de muur, met een ontlastend segment.
    c = 312; v = (222, 667, 402, 752); gat = box(257.5, 718, 366.5, 752); muurwerk(g, v, [*rij((693,), 222, 298.5), *rij((718, 745), 222, 257.5), *staan(667, 693, 232), *staan(718, 745, 232), (297, 667, 302, 718), (247, 693, 257.5, 718), (273.5, 693, 280, 718)], gat, spiegel=c); g.lijst([(264, 752), (264, 723.5), (360, 723.5), (360, 752)], 'r3+2 r3.4', 0, 0); g.vlak((262, 722, 362, 752), -8, 4, GLAS)
    c = 770.5; v = (680, 662, 861, 747); q = k(705.5, 835.5, 687, 676); gat = box(716.5, 713, 826, 747); muurwerk(g, v, [(680, 687, 705.5, 687), cirkelboog(*q[:3], 90+q[3], 90-q[3], stap=2), (680, 711.5, 716, 711.5), (716, 711.5, 826, 711.5), (680, 737.5, 716.5, 737.5), *staan(662, 687, 690), (c, 662, c, 676), *staan(711.5, 737.5, 690), (705.5, 687, 716.5, 712), (731.5, 681, 737, 712), (757.5, 677, 759, 712)], gat, spiegel=c); g.vlak((715, 711, 828, 747), -8, 4, GLAS)

    # 11 tot 14: halve bogen met een rijk geprofileerde rand in baksteen.
    m = Muur(g, (95, 513, 302, 752), 22, 43); q = Halfboog(g, m, 305, 706, 752, 302, -1); m.gat.append(q.vlak(111, 196, -12, MORTEL, 14).union(box(194, 600, 303, 753)).union(Polygon([*cirkelboog(305, 706, 140, 180, 90), (305, 706)])))
    q.stenen(111, 148, 21, -6, GEEL, 4); q.lijst(148, 'r3-4 r3+5 k3+2 r2-4', -4, BAK); q.stenen(170, 182, 17, 0, GEEL, 3); q.vlak(157, 171, -3, ZWART); q.tanden(158, 170, 24, -3, 5, GEEL, 4); q.vlak(181, 191, -1, ZWART); q.tanden(182, 190, 44, -1, 4, BAK, 6); q.lijst(190, 'r2+3 k3+3 r2', 2, BAK); m.klaar()
    m = Muur(g, (319.5, 512, 526, 750), 23, 43); q = Halfboog(g, m, 318, 710, 750, 319.5, 1); m.gat.append(q.vlak(112, 187, -12, MORTEL, 14).union(Polygon([(317, 750), (430, 750), (430, 710), *cirkelboog(318, 710, 113, 0, 90)])))
    q.stenen(112, 149, 21, -6, GEEL, 4); q.vlak(149, 169, -5, BAK, 9); q.tanden(149, 160, 26, -5, 5, GEEL, 4, 'zaag'); q.stenen(160, 169, 14, -1, BAK, 3, diep=6); q.stenen(170.5, 178, 14, 1.4, GEEL, 3); q.stenen(178, 186, 14, 2.6, GEEL, 3); q.lijst(168.6, 'r1.4+2 r1', -1, ZWART); q.lijst(186, 'r1.6+4 r1.4+1', 1, BAK); m.klaar()
    m = Muur(g, (552, 508, 757, 748), 23, 43); q = Halfboog(g, m, 758, 692, 692, 757, -1); m.gat.append(q.vlak(108, 186, -12, MORTEL, 14, been=False).union(box(650, 600, 760, 749)).union(Polygon([*cirkelboog(758, 692, 140, 180, 90), (758, 692)])))
    q.stenen(108, 146, 21, -7, GEEL); q.stenen(146, 163, 21, -7, GEEL); q.stenen(163.4, 173.6, 21, -1.4, GEEL); q.lijst(173.6, 'r3+4 k5+3 r4+1', 0, BAK, been=False); q.lijst(161.6, 't2+2', -3, ZWART, been=False); m.klaar()
    m = Muur(g, (785, 505, 989, 743), 23, 43); q = Halfboog(g, m, 784, 690, 690, 785, 1); m.gat.append(q.vlak(107, 173, -12, MORTEL, 14, been=False).union(Polygon([(780, 743), (891, 743), (891, 690), *cirkelboog(784, 690, 108, 0, 90), (780, 582)])))
    q.stenen(107, 116, 18, -7, GEEL); q.stenen(116.6, 129, 18, -5, GEEL); q.lijst(129, 't2+2.4 t2+2.4', -5, BAK, been=False); q.stenen(133.4, 142, 18, -2, GEEL); q.lijst(142, 't2.4+2.6 t2.4+2.4', -2, BAK, been=False); q.stenen(147, 162, 18, 1, GEEL); q.vlak(162, 173, 1.4, ZWART, been=False); q.tanden(162, 173, 26, 1.4, 5, BAK, 0); q.lijst(172, 'r2+4 r1', 1, GEEL, been=False)
    m.gat.append(box(882, 687, 966, 721)); g.vlak((891, 687, 963, 721), 1, 14); g.kroon(884, 963, 698, 'r3+3 k4+3 r4+1', 1, links=2, rechts=2, diep=14); g.vlak((883, 698, 965, 709), 2.4, 14, ZWART); [diamant(g, 884+i*8.1, 884+(i+1)*8.1-.6, 699, 708, 2.4, 4) for i in range(10)]; g.kroon(891, 963, 721, 'r2+1 h5+5 r3+1', 1, links=2, rechts=2, diep=14); m.klaar()

    # 15: halve natuursteenboog; de wiggen haken in de lagen van de muur.
    c, cy, r = 320, 983, 104; gat = Polygon([(420, 984), *cirkelboog(c, cy, r, 180, 60, stap=3), (420, 880)]); muurwerk(g, [(100, 801), (339, 801), (331, 880), (331, 983), (100, 983)], [(250, 801, 282, 888), (295, 801, 307, 882), (100, 837.5, 219.5, 837.5, 262, 898), (100, 874, 198, 874, 243, 913), (100, 910.5, 178.5, 910.5, 227, 935), (100, 947, 162.5, 947, 218, 959), *staan(801, 837.5, 144, 219.5), *staan(837.5, 874, 124, 162, 198), *staan(874, 910.5, 178.5), *staan(910.5, 947, 124, 162.5), *staan(947, 983, 145)], gat, uit=4, voeg=2.6, rand=1.8, diep=30)

    # 16: boog van gefacetteerde wiggen met een sluitsteen.
    c, cy = 388, 952; A = (0, 17, 34.5, 52, 69.5, 84)
    def facet(p, uit=8):
        q = Polygon(p); g.vlak(q.buffer(-1, join_style=2), uit, 24); w = q.buffer(-4.4, join_style=2).simplify(.8); g.lijst([(x, y) for x, y in w.exterior.coords[:-1]] if not w.exterior.is_ccw else [(x, y) for x, y in w.exterior.coords[:-1]][::-1], 'r1.4+1.6 r1.4', uit, 1); piramide(g, w, uit-.4, 7)
    for a0, a1 in zip(A, A[1:]): facet([*cirkelboog(c, cy, 152, a1, a0, stap=6), *cirkelboog(c, cy, 102, a0, a1, stap=6)])
    facet([(490, 953), (540, 953), (540, 981), (490, 981)]); facet([(368, 803), (406, 803), (399.5, 854), (375.5, 854)], 12); g.kroon(368, 406, 803.5, 'r2+2 k3+3 r2+1', 12, links=2, rechts=2, diep=24)
    g.vlak(Polygon([*cirkelboog(c, cy, 151, 84, 0), *cirkelboog(c, cy, 103, 0, 84)]), 5, 23); g.vlak((491, 950, 539, 981), 5, 23)

    # 17: ruw behakte blokken om een geprofileerde boog.
    c, cy = 773, 980; ell = Polygon([*cirkelboog(c, cy, 163, ry=189, stap=4), (c+163, 999), (c-163, 999)]); vak = (560, 766, 985, 981); ri = 117; lijnen = [*[(560, y, 985, y) for y in (806, 850, 893.5, 936.5)], *staan(766, 806, 600, 712, 831, 944), *staan(806, 850, 655, 886), *staan(850, 893.5, 600, 942)]
    buiten = [q for d in delen(box(*vak).difference(ell)) for q in stenen_uit(list(d.exterior.coords), [l for l in lijnen])]; wiggen = []
    for i in range(15):
        t = [180-12*i-12*j/3 for j in range(4)]; wiggen.append(Polygon([*[(c+163*math.cos(math.radians(u)), cy-189*math.sin(math.radians(u))) for u in t], *cirkelboog(c, cy, ri, t[-1], t[0], stap=4)]).buffer(0))
    muur = box(*vak).difference(Polygon([*cirkelboog(c, cy, 114, stap=4), (c+114, 999), (c-114, 999)])); g.vlak(muur, 0, 34); bossage(g, buiten, vak, 0, 11, 2.2, 4.4, 5); bossage(g, wiggen, (606, 788, 940, 981), .4, 17, 2.2, 4.4, 11); g.boog(c, cy, 96.5, 'r3+2 k5+4 r3+2 o5+3 r2+2 r2', 0, onder=986)

    # 18 en 19: strekken in baksteen onder een waterlijst die langs de dag naar beneden komt.
    def onder_(d, x0, x1, y, stap, mat=BAK, uit=2, h=3.4): [g.vlak(poort(x-stap*.32, x+stap*.32, y-.5, y+.4, y+h), uit, uit+1, mat) for x in (x0+(i+.5)*stap for i in range(int((x1-x0)/stap)))]
    m = Muur(g, (102, 1029, 299, 1202), 16, 43); op = Polygon([(187, 1203), (187, 1113), (300, 1113), (300, 1203)]); m.gat.append(op); st = Polygon([(160, 1067), (300, 1067), (300, 1113), (176, 1113)]); m.gat.append(st); g.vlak(st, -1, 13, MORTEL); n = 12; T = lambda i: 160+i*139/n; O = lambda i: 176+i*123/n
    for i in range(n):
        f = lambda t, y: T(t)+(O(t)-T(t))*(y-1067)/46; naden = [1067, *([1082, 1098] if i % 2 else [1075, 1090]), 1113]
        for y0, y1 in zip(naden, naden[1:]): g.vlak(Polygon([(f(i, y0), y0), (f(i+1, y0), y0), (f(i+1, y1), y1), (f(i, y1), y1)]).buffer(-.5, join_style=2), .6, 14, BAK if i % 2 else GEEL)
    g.lijst([(111, 1124), (142, 1124), (142, 1060), (299, 1060)], 'r3+5 k4+4 r3.6', 0, 0, BAK, 1); g.vlak(Polygon([(142, 1060), (299, 1060), (299, 1067), (150, 1067), (150, 1130), (111, 1130), (111, 1124), (142, 1124)]), .8, 1, ZWART); [g.vlak((158+i*21.4, 1060, 158+i*21.4+9, 1068), 3, 4, BAK) for i in range(7)]
    [piramide(g, [(x-3.4, 1049.6), (x, 1045.4), (x+3.4, 1049.6)], 4, 3, BAK) for x in (130, 160, 182, 204, 225, 248)]; g.boog(275, 1050, 7.5, 'r2+4 k3+2 r1.4', 2, mat=BAK); g.vlak(Polygon(cirkelboog(275, 1050, 8)), 1, 2, ZWART); piramide(g, [(271, 1038), (275, 1034), (279, 1038)], 3, 3, BAK); m.klaar()
    m = Muur(g, (331, 1028, 528, 1199), 16, 43); m.gat += [box(330, 1112, 442, 1200)]; st = Polygon([(331, 1075), (455, 1075), (442, 1112), (331, 1112)]); m.gat.append(st); g.vlak(st.intersection(box(332, 0, 999, 9999)), -1, 13, MORTEL); n = 11; T = lambda i: 331+i*124/n; O = lambda i: 331+i*111/n
    for i in range(n):
        f = lambda t, y: T(t)+(O(t)-T(t))*(y-1075)/37; naden = [1075, 1091, 1112] if i % 2 == 0 else [1075, 1112]
        for y0, y1 in zip(naden, naden[1:]): g.vlak(Polygon([(f(i, y0), y0), (f(i+1, y0), y0), (f(i+1, y1), y1), (f(i, y1), y1)]).buffer(-.5, join_style=2), .6, 14, GEEL if i % 2 == 0 else BAK)
    g.lijst([(331, 1069), (487, 1069), (487, 1143)], 'r5+6 k3+3 r3', 0, 0, BAK, 1); g.vlak(Polygon([(331, 1069), (487, 1069), (487, 1147), (481, 1147), (481, 1075), (331, 1075)]), .8, 1, ZWART); [g.vlak((336+i*21.4, 1068, 336+i*21.4+13, 1075.4), 3, 4, BAK) for i in range(7)]; [g.vlak(v, 5, 6, BAK) for v in ((474, 1132.6, 498, 1143.4), (451, 1121.6, 474, 1132), (442.4, 1132.6, 455, 1143.4))]; m.klaar()

    # 20 en 21: segmentbogen waarvan de stenen om en om verder naar voren komen.
    cx, cy, R = 752, 1488, 384; m = Muur(g, (562, 1024, 757, 1199), 16, 43); al = 16.3; sn = lambda x, r: math.degrees(math.acos((x-cx)/r)); vorm = lambda r0, r1, a0, a1: Polygon([*cirkelboog(cx, cy, r1, a0, a1, stap=2), *cirkelboog(cx, cy, r0, a1, a0, stap=2)])
    m.gat += [vorm(R, R+71, 90+al, 89.2), Polygon([(648, 1200), *cirkelboog(cx, cy, R+4, 90+al-.3, 89, stap=2), (758, 1200)])]; g.vlak(vorm(R, R+69, 90+al, 89.5), -1.2, 13, MORTEL); wigwerk(g, cx, cy, 90+al, 89.3, 13, lambda i: [(R, R+18, GEEL, 0), (R+18.6, R+(36 if i % 2 else 26), GEEL, 0), (R+(36.6 if i % 2 else 26.6), R+57, BAK if i % 2 == 0 else GEEL, 5 if i % 2 == 0 else 0)])
    g.lijst(cirkelboog(cx, cy, R+57, 90+al, 89.3, stap=1.6), 'r8+5 r1+3 k3+2 r1.4', 0, 0, BAK, 1); m.klaar()
    cx = 802; m = Muur(g, (792, 1022, 989, 1197), 16, 43); m.gat += [vorm(R, R+71, 91.4, 90-al), Polygon([(791, 1198), *cirkelboog(cx, cy, R+4, 91.6, 90-al+.3, stap=2), (906, 1198)])]; g.vlak(vorm(R, R+69, 91.2, 90-al), -1.2, 13, MORTEL)
    wigwerk(g, cx, cy, 91.4, 90-al, 13, lambda i: [(R, R+20, GEEL, 0), (R+20.6, R+(28 if i % 2 else 40), GEEL, 0), (R+(28.6 if i % 2 else 40.6), R+57, BAK if i % 2 else GEEL, 5)]); wigwerk(g, cx, cy, 91.4, 90-al, 19, lambda i: [(R+57.6, R+68, ZWART if i % 2 == 0 else GEEL, 7)]); g.lijst(cirkelboog(cx, cy, R+67.6, 91.4, 90-al, stap=1.6), 'r1+9 k2+1.6 r1', 0, 0, BAK, 1)
    [piramide(g, [(x-3, y), (x, y-4), (x+3, y)], 8, 2.6, BAK) for x, y in ((cx+(R+70)*math.sin(math.radians(t)), cy-(R+70)*math.cos(math.radians(t))) for t in (1.6, 4.4, 7.2, 10, 13, 15.8))]; m.klaar()

    # 22 en 23: bogen met ruiten en een dambord van donkere koppen.
    cx, cy, R = 318, 1642, 304; al = 25.5; m = Muur(g, (102, 1249, 299, 1423), 16, 43); e0 = 93.4; m.gat += [vorm(R, R+72, 90+al, e0-.4), Polygon([(187, 1424), *cirkelboog(cx, cy, R+4, 90+al-.3, e0-.6, stap=2), (301, 1424)])]; g.vlak(vorm(R, R+71, 90+al, e0+.25), -1.2, 13, MORTEL)
    wigwerk(g, cx, cy, 90+al, e0, 13, lambda i: [(R, R+33, BAK, 0)] if i % 2 == 0 else [(R, R+16.6, GEEL, 0), (R+17.2, R+33, GEEL, 0)]); g.lijst(cirkelboog(cx, cy, R+34, 90+al, e0, stap=1.6), 'r2+4 k3+2 r3 h3-2', -1, 0, BAK, 1); g.vlak(vorm(R+45, R+62, 90+al, e0), -.6, 12, ZWART); n = 13
    for i in range(n):
        t = 90+al-1.4-(90+al-1.4-e0)*(i+.5)/n; p = lambda dt, r: cirkelboog(cx, cy, r, t+dt, t+dt, stap=1)[0]; piramide(g, [p(.86, R+53.5), p(0, R+61.4), p(-.86, R+53.5), p(0, R+45.6)], -.6, 5, GEEL)
    wigwerk(g, cx, cy, 90+al, e0, 8, lambda i: [(R+62.6, R+72, BAK, 5)]); g.lijst(cirkelboog(cx, cy, R+62, 90+al, e0, stap=1.6), 'r1.4+7 r1', 0, 0, BAK, 1); m.klaar()
    cx, cy, R = 314, 1658, 320; al = 24; e0 = 87.6; m = Muur(g, (328, 1247, 529, 1421), 16, 43); m.gat += [vorm(R, R+81, e0+.4, 90-al), Polygon([(327, 1422), *cirkelboog(cx, cy, R+4, e0+.6, 90-al+.3, stap=2), (444, 1422)])]; g.vlak(vorm(R, R+80, e0-.25, 90-al), -1.2, 13, MORTEL)
    def dam(i):
        j = i % 4; b1, b2, b3, b4 = R+22, R+31, R+40, R+49
        if j == 0: return [(R, R+34, BAK, .6), (R+34.6, R+70, BAK, .6)]
        if j == 2: return [(R, b1, GEEL, 0), (b1+.5, b2, ZWART, .6), (b2+.5, b3, GEEL, 0), (b3+.5, b4, ZWART, .6), (b4+.5, R+70, GEEL, 0)]
        return [(R, b2, GEEL, 0), (b2+.5, b3, ZWART, .6), (b3+.5, R+70, GEEL, 0)]
    wigwerk(g, cx, cy, e0, 90-al, 13, dam); wigwerk(g, cx, cy, e0, 90-al, 7, lambda i: [(R+71, R+79, BAK, 5)]); g.lijst(cirkelboog(cx, cy, R+78.6, e0, 90-al, stap=1.6), 'r1.4+8 k1.6+1 r1', 0, 0, GEEL, 1); m.zone((478, 1290, 529, 1300.6), (444, 1365, 529, 1376), uit=4); m.klaar()

    # 24 en 25: bogen met donkere koppen boven en onder en een band die in de muur doorloopt.
    cx, cy, R = 748, 1642, 304; al = 19.2; e0 = 87.7; m = Muur(g, (562, 1245, 761, 1419), 16, 43); m.gat += [vorm(R, R+71, 90+al, e0-.4), Polygon([(648.5, 1420), *cirkelboog(cx, cy, R+4, 90+al-.3, e0-.6, stap=2), (762, 1420)])]; g.vlak(vorm(R, R+70, 90+al, e0+.25), -1.2, 13, MORTEL)
    wigwerk(g, cx, cy, 90+al, e0, 11, lambda i: [(R, R+30, GEEL, 0), (R+30.6, R+59, GEEL, 0)] if i % 2 == 0 else [(R, R+20, BAK, .6), (R+20.6, R+39, GEEL, 0), (R+39.6, R+59, BAK, .6)])
    band = [(562, 1364), (616, 1364), (616, 1298.5), *cirkelboog(cx, cy, R+59.4, 90+al+1.4, e0, stap=1.6)]; buiten = [*cirkelboog(cx, cy, R+70, e0, 113.2, stap=1.6), (604.5, 1294), (604.5, 1353.6), (562, 1353.6)]; m.gat.append(Polygon(band+buiten).buffer(0)); g.vlak(Polygon(band+buiten).buffer(0), 3, 16, MORTEL)
    [g.vlak((562+i*21.6+.3, 1354, min(562+(i+1)*21.6, 616)-.6, 1363.6), 4, 16, BAK) for i in range(3)]; [(g.vlak([(605, 1294.8), (616, 1290.4), (616, 1298), (605, 1298.2)], 4, 16, BAK) if not i else None, g.vlak((604.9, 1299+i*11, 615.6, 1299+(i+1)*11-.9), 4, 16, BAK)) for i in range(5)]; wigwerk(g, cx, cy, 111.4, e0, 8, lambda i: [(R+60, R+69.6, BAK, 4)]); m.klaar()
    cx = 809; al = 19; e0 = 93.2; m = Muur(g, (792, 1244, 990, 1419), 16, 43); m.gat += [vorm(R, R+71, e0+.4, 90-al), Polygon([(791, 1420), *cirkelboog(cx, cy, R+4, e0+.6, 90-al+.3, stap=2), (908, 1420)])]; g.vlak(vorm(R, R+70, e0-.25, 90-al), -1.2, 13, MORTEL)
    wigwerk(g, cx, cy, e0, 90-al, 11, lambda i: [(R, R+31, BAK, .6), (R+31.6, R+41, GEEL, 0), (R+41.6, R+59, BAK, .6)] if i % 2 == 0 else [(R, R+20, GEEL, 0), (R+20.6, R+41, GEEL, 0), (R+41.6, R+59, BAK, .6)]); wigwerk(g, cx, cy, e0, 90-al, 7, lambda i: [(R+60, R+70, BAK, 4)]); m.zone((925, 1287, 990, 1298), (908, 1353, 990, 1364), uit=4); m.klaar()
