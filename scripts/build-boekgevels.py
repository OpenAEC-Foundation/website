"""Bouw de gevels, bogen, strekken en muurafdekkingen van Wattjes I op, met de maten van de tekening.

    python scripts/build-boekgevels.py [figuur ...]

Draai dit na build-boekstenen.py: het zet deze modellen erbij in data/leesboeken/3d/wattjes-1-stenen.json.
Bouwstenen staan in scripts/boekgevels.py. Een kop is 110 mm, een strek 220 mm en een laag 65 mm, met voeg.
"""
import json, math, sys
from pathlib import Path
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).parent))
from boekgevels import *

ROOT = Path(__file__).resolve().parents[1]; DOEL = ROOT/'data/leesboeken/3d/wattjes-1-stenen.json'
FIG = {}
U = unary_union
STEENS, ANDERHALF = [[210], [100, 100]], [[210, 100], [100, 210]]


def fig(sleutel, naam, zicht=None):
    def zet(f):
        FIG[sleutel] = (naam, zicht, f); return f
    return zet


# ---- Muren met openingen ----
@fig('031R-75', 'Kruisverband')
def _(b):
    b.muur(U([R(0, 0, 21*K, 8*L), R(0, 8*L, 9*K, 16*L), R(15*K, 8*L, 21*K, 16*L)]))


@fig('031R-76', 'Staand verband')
def _(b):
    b.muur(U([R(0, 0, 18*K, 4*L), R(0, 0, 7*K, 8*L), R(0, 0, 6*K, 16*L), R(12*K, 0, 18*K, 11*L), R(11*K, 11*L, 18*K, 16*L)]), 'staand', anker=0)


@fig('032L-77', 'Staand verband')
def _(b):
    b.muur(U([R(0, 0, 40*K, 4*L), R(0, 0, 7*K, 10*L), R(15*K, 0, 24*K, 10*L), R(32*K, 0, 40*K, 10*L)]), 'staand', anker=0)


def tand(b, verband, eind, begin):
    b.muur(U([R(begin(r), r*L, e, (r+1)*L) for r, e in enumerate(eind)]), verband, r0=1, anker=0, snij=True)


@fig('039L-124', 'Staande en vallende tand bij kruisverband')
def _(b):
    # Laag 0 en 4 beginnen op de strek, laag 2 en 6 een kop verder.
    for r in range(8):
        e = 1100-55*r; reg = R(0 if r in (0, 4) else 55, r*L, e, (r+1)*L)
        b.muur(reg, 'half' if r % 2 == 0 else 'staand', anker=0 if r % 4 == 0 else 110 if r % 2 == 0 else 55, r0=-r if r % 2 == 0 else -r, snij=True, specie=False)
    b.specie(U([R(5, r*L, 1100-55*r, (r+1)*L) for r in range(8)]), 0, 210)


@fig('039L-125', 'Staande en vallende tand bij staand verband')
def _(b):
    e = [1320, 1155, 1100, 935, 880, 715, 660, 605]
    for r in range(8):
        b.muur(R(0 if r % 2 == 0 else 55, r*L, e[r], (r+1)*L), 'half' if r % 2 == 0 else 'staand', anker=0 if r % 2 == 0 else 55, r0=-r, snij=True, specie=False)
    b.specie(U([R(5, r*L, e[r], (r+1)*L) for r in range(8)]), 0, 210)


@fig('039R-126', 'Vlaamsch verband')
def _(b):
    h = K/2
    b.muur(U([R(-h, 0, 22.5*K, 4*L), R(-h, 0, 7.5*K, 8*L), R(14.5*K, 0, 22.5*K, 8*L), R(0, 8*L, 7*K, 12*L), R(15*K, 8*L, 22*K, 12*L), R(0, 12*L, 7.5*K, 16*L), R(15*K, 12*L, 22.5*K, 16*L)]), 'vlaams', anker=-h)


@fig('042R-143', 'Frans verband')
def _(b):
    b.muur(R(0, 0, 13*K, 6*L), 'frans', 320, anker=-55, snij=True)


@fig('042R-144', 'Engelsch verband')
def _(b):
    b.muur(R(0, 0, 13.6*K, 6*L), 'engels', anker=0, klez=1)


@fig('042R-146', 'Engelsch kruisverband')
def _(b):
    b.muur(R(0, 0, 9*K, 7*L), 'engelskruis', anker=0, klez=1)


@fig('043L-147', 'Engels verband')
def _(b):
    b.muur(R(0, 0, 22*K, 8*L), 'vlaams', anker=0, klez=1)


@fig('045L-167', 'Gevel met hoekpijler en borstwering')
def _(b):
    W = 7*K
    def laag(z, om, uit=0):
        """Pijler van drieënhalve steen in het vierkant; om en om een kwartslag gedraaid."""
        def st(x0, y0, x1, y1):
            q = R(x0, y0, x1, y1)
            q = affinity.translate(Polygon([(y, x) for x, y in q.exterior.coords]) if om else q, 0, 0)
            f = (W+2*uit)/W; q = affinity.scale(q, f, f, origin=(W/2, W/2))
            b.vorm(BAK, 2, z+5, z+L-5, q, 5)
        for y in (0, 6*K):
            for x0, x1 in ((0, 165), (165, 385), (385, 605), (605, 770)):
                st(x0, y, x1, y+K)
        for i in range(5):
            st(0, K*(1+i), S, K*(2+i)); st(5*K, K*(1+i), W, K*(2+i))
        for x in (S, 3*K, 4*K):
            for y0, y1 in ((K, 3*K), (3*K, 5*K), (5*K, 6*K)):
                st(x, y0, x+K, y1)
    for r in range(36):
        laag(r*L, r % 2, 35 if r >= 31 else 0)
    H = 36*L
    for i in range(12):                                               # rollaag als afdekking
        w = (W+70)/12
        for y0, y1 in ((0, 210), (210, 420), (420, 630), (630, 840)):
            b.vorm(BAK, 2, H+5, H+105, R(-35+i*w, y0-35, -35+(i+1)*w, y1-35), 5)
    for x, y, h in ((0, 0, H),):
        b.d.append([MORTEL, 2, 0, h, [8, 8, W-8, W-8]]); b.d.append([MORTEL, 2, 31*L, H+98, [-25, -25, W+25, W+25]])
    y = (W-100)/2
    for x0, x1 in ((W+200, W+200+15*K), (W+400+15*K, W+400+19*K)):
        b.muur(R(x0, 0, x1, 14*L), 'kruis', 100, y=y)
        b.quads(*[[(x0+(x1-x0)*i/round((x1-x0)/L), z) for i in range(round((x1-x0)/L)+1)] for z in (14*L, 14*L+110)], [[100]], dik=100, y=y)
    for x0 in (W+100, W+300+15*K):                                    # smeedijzeren slinger tussen de dagkanten
        p = [(x0+88*math.sin(z/110*math.pi)*(1 if 1 else 0), z) for z in range(55, 14*L-20, 6)]
        b.vorm(STAAL, 0, y+30, y+70, LineString(p).buffer(7, quad_segs=2))
        for z in (60, 14*L-70):
            b.vorm(STAAL, 0, y+40, y+60, R(x0-200, z-5, x0+200, z+5))


# ---- Sierverbanden ----
@fig('046L-170', 'Blokverband')
def _(b):
    for i in range(3):
        for j in range(3):
            for h in (0, K):
                x, z = i*S, j*S; b.vorm(BAK, 0, 0, 55, R(x+h, z, x+h+K, z+S) if (i+j) % 2 == 0 else R(x, z+h, x+S, z+h+K), 5)
    b.specie(R(0, 0, 3*S, 3*S), 0, 55)


@fig('046L-171', 'Slangenverband')
def _(b):
    A = R(0, 0, 6.7*K, 6.6*K)
    for x in range(-2, 8):
        for y in range(-2, 9):
            t = (x+y) % 4; q = R(x*K, (6-y)*K-K, (x+1)*K, (7-y)*K-K) if t == 0 else R(x*K, (6-y)*K, (x+2)*K, (7-y)*K) if t == 2 else None
            if t == 0:
                q = R(x*K, (5-y)*K, (x+1)*K, (7-y)*K)
            if q is not None:
                b.vorm(BAK, 0, 0, 55, q.intersection(A), 5)
    b.specie(A, 0, 55)


def vlechtblok(b, A, a, c, n, dx, dz, dik):
    """Liggende en staande blokken van a x c om en om; in de hoeken blijft een klein vierkant over."""
    p = (a+c)/2
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = dx+i*p, dz+j*p; lig = (i+j) % 2 == 0
            for k in range(n):
                q = R(x-a/2, z-c/2+k*c/n, x+a/2, z-c/2+(k+1)*c/n) if lig else R(x-c/2+k*c/n, z-a/2, x-c/2+(k+1)*c/n, z+a/2)
                b.vorm(BAK, 0, 0, dik, q.intersection(A), 5)
            h, w = (a-c)/4, p/2; s = 1
            b.vorm(BAK, 0, 0, dik, R(x+w-h, z+w-h, x+w+h, z+w+h).intersection(A), 5)
    b.specie(A, 0, dik)


@fig('046L-173', 'Sierverband')
def _(b):
    vlechtblok(b, R(0, 0, 903, 737), 220, 110, 1, 385, 541, 55)


@fig('046L-174', 'Sierverband')
def _(b):
    vlechtblok(b, R(0, 0, 786, 786), 220, 130, 2, 111, 636, 100)


@fig('046L-176', 'Uitgemetselde sierlaag')
def _(b):
    B = 12*K
    b.muur(R(0, 0, B, 4*L), 'kruis', anker=0)
    for i in range(8):                                                # om en om een kop naar voren
        b.vorm(BAK, 0, -55, -5, R(27+i*165, 3*L, 137+i*165, 4*L), 5)
    b.muur(R(0, 4*L, B, 7*L), 'kruis', 320, y=-55, anker=0, vlak='boven')


@fig('046L-177', 'Overhoeksche muizentand')
def _(b):
    B = 12*K; b.muur(R(0, 0, B, 4*L), 'kruis', anker=0); s = 110*math.sqrt(2)
    for i in range(int(B/s)+1):                                       # stenen onder 45 graden, de punten steken uit
        q = affinity.rotate(R(-55, -55, 55, 165), -45, origin=(0, 0)); q = affinity.translate(q, s*(i+.5)-30, 78)
        b.vorm(BAK, 2, 4*L+5, 5*L-5, q.intersection(R(0, -80, B, 210)), 5)
    b.specie(R(0, 4*L, B, 5*L), 40, 210)
    b.muur(R(0, 5*L, B, 8*L), 'kruis', 320, y=-80, anker=0, vlak='boven')


@fig('046R-181', 'Reliëfmetselwerk')
def _(b):
    B, H = 23*K, 7*L; b.muur(R(0, 0, B, H), 'staand', anker=0)
    n = 23; w = (B-9*K)/n                                             # muizentand-rollaag: om en om een halve steen naar voren
    for i in range(n):
        x = 9*K+i*w; v = i % 2
        for z0, z1 in ((H, H+220), (H+220, H+330)):
            q = R(x, z0, x+w, z1); b.vorm(BAK, 0, -45 if v else 0, 210 if z1-z0 < 200 else 55 if v else 100, q, 5)
            if z1-z0 > 200:
                b.vorm(BAK, 0, 65 if v else 110, 210, q, 5)
    b.specie(R(9*K, H, B, H+330), 0, 210)
    m = 14; w = 9*K/m; T = H+760                                      # verhoogd deel met punten
    top = lambda x: T-100+60*(1-abs((x/(9*K)*3) % 1*2-1))
    for i in range(m):
        z = H-(110 if i % 2 else 0); q = Polygon([(i*w, H), ((i+1)*w, H), ((i+1)*w, top((i+1)*w)), (i*w, top(i*w))])
        while z < T:
            c = q.intersection(R(i*w, z, (i+1)*w, z+220)); z += 220
            if c.area > 900:
                b.vorm(BAK, 0, 0, 100, c, 5)
    b.specie(Polygon([(0, H)]+[(9*K, H)]+[(9*K*i/30, top(9*K*i/30)) for i in range(30, -1, -1)]), 0, 100)
    b.muur(R(0, H, 9*K, T), 'half', 100, y=110, z0=H, vlak='achter')


# ---- Natuursteen ----
def stenen_px(b, maat, ox, oz, lijst, diep=250, naar=None):
    for v in lijst:
        q = px(maat, ox, oz, *([(v[0], v[1]), (v[2], v[1]), (v[2], v[3]), (v[0], v[3])] if len(v) == 4 and not isinstance(v[0], tuple) else v))
        b.steen(q, 0, diep, voeg=5)
        b.specie(q, 0, diep)


@fig('056L-213', 'Onregelmatig natuursteen')
def _(b):
    stenen_px(b, 3, 677, 402, [(677, 25, 795, 60), (795, 25, 953, 60), (953, 25, 1010, 60), (1010, 25, 1127, 80), (1127, 25, 1210, 66), (1210, 25, 1281, 66),
        (677, 60, 749, 164), (749, 60, 841, 110), (841, 60, 921, 110), (921, 60, 1010, 110), (1010, 80, 1127, 110), (1127, 66, 1175, 110), (1175, 66, 1281, 148),
        (749, 110, 891, 164), (891, 110, 991, 144), (891, 144, 945, 226), (945, 144, 991, 191), (991, 110, 1073, 191), (1073, 110, 1175, 148), (1073, 148, 1197, 191), (1197, 148, 1281, 226),
        (677, 164, 764, 226), (764, 164, 817, 226), (817, 164, 891, 226), (945, 191, 1104, 226), (1104, 191, 1197, 226),
        (677, 226, 735, 295), (735, 226, 864, 295), (864, 226, 925, 295), (925, 226, 1066, 261), (925, 261, 1011, 321), (1011, 261, 1066, 321), (1066, 226, 1133, 321), (1133, 226, 1227, 266), (1227, 226, 1281, 288),
        (1133, 266, 1171, 321), (1171, 266, 1227, 288), (1171, 288, 1281, 321), (677, 295, 764, 320), (677, 320, 764, 367), (677, 367, 764, 402), (764, 295, 820, 402), (820, 295, 925, 321),
        (820, 321, 894, 353), (894, 321, 1031, 353), (820, 353, 867, 402), (867, 353, 943, 402), (943, 353, 1031, 402), (1031, 321, 1096, 402), (1096, 321, 1212, 372), (1212, 321, 1281, 372), (1096, 372, 1173, 402), (1173, 372, 1281, 402)])


@fig('056L-211', 'Cyclopen-verband')
def _(b):
    """Blokken langs de rand en doorgaande lagen, daartussen veelhoekige stenen."""
    f, H = 4.2, 404; hoek = [(166, 11, 240, 41), (166, 41, 218, 71), (166, 71, 240, 101), (166, 101, 218, 134), (166, 134, 240, 159), (166, 159, 218, 191), (166, 191, 278, 222), (166, 222, 218, 251), (166, 251, 240, 281), (166, 281, 218, 312), (166, 312, 240, 342),
        (166, 342, 218, 373), (166, 373, 250, 404), (218, 41, 296, 71), (296, 41, 356, 71), (356, 41, 438, 71), (438, 41, 486, 71), (278, 191, 335, 222), (335, 191, 415, 222), (415, 191, 486, 222), (218, 342, 284, 373), (284, 342, 360, 373), (360, 342, 393, 373), (393, 342, 448, 373), (448, 342, 486, 373)]
    stenen_px(b, f, 166, H, hoek)
    from shapely.geometry import MultiPoint
    from shapely.ops import voronoi_diagram
    for vak, n, zaad in (((218, 71, 486, 191), 30, 5), ((218, 222, 486, 342), 28, 9), ((240, 11, 486, 41), 8, 3), ((250, 373, 486, 404), 8, 4)):
        veld = b.vrij(px(f, 166, H, (vak[0], vak[1]), (vak[2], vak[1]), (vak[2], vak[3]), (vak[0], vak[3]))); x0, z0, x1, z1 = veld.bounds; p = []; s = zaad
        while len(p) < n:                                             # punten met een vaste reeks, niet te dicht bij elkaar
            s = (s*1103515245+12345) % 2**31; x = x0+(x1-x0)*s/2**31; s = (s*1103515245+12345) % 2**31; z = z0+(z1-z0)*s/2**31
            if all(math.dist((x, z), q) > .72*math.sqrt((x1-x0)*(z1-z0)/n) for q in p):
                p.append((x, z))
        for q in voronoi_diagram(MultiPoint(p), envelope=veld).geoms:
            for d in delen(q.intersection(veld)):
                if d.area > 1500:
                    b.steen(d, 0, 250, voeg=6); b.specie(d, 0, 250)


@fig('056R-215', 'Staand verband')
def _(b):
    f = 4.5
    stenen_px(b, f, 1317, 301, [(1317, 235, 1418, 301), (1418, 235, 1566, 301), (1566, 235, 1714, 301), (1714, 235, 1824, 301), (1317, 129, 1418, 196), (1418, 129, 1566, 196), (1566, 129, 1714, 196), (1714, 129, 1824, 196)], 100)
    stenen_px(b, f, 1317, 301, [(1317, 196, 1379, 235), (1379, 196, 1454, 235), (1454, 196, 1529, 235), (1529, 196, 1603, 235), (1603, 196, 1677, 235), (1677, 196, 1751, 235), (1751, 196, 1824, 235)], 190)
    B = 507*f; z1, z2, z3 = 66*f, 105*f, 172*f                          # achter de blokken gewoon metselwerk
    for a, c, y in ((0, z1, 110), (z1, z2, 200), (z2, z3, 110)):
        n = round((c-a)/60); b.muur(R(0, a, B, c), 'half', 100, z0=a, laag=(c-a)/n, y=y, vlak='a')
        if y == 110:
            b.muur(R(0, a, B, c), 'half', 100, z0=a, laag=(c-a)/n, y=220, r0=1, vlak='c')


@fig('057L-217', 'Vlaamsch verband')
def _(b):
    B, h = 1840, 162                                                  # strek 400, kop 200, laag 162
    for r in range(5):
        x = -330 if r % 2 else -400; i = 0
        while x < B:
            kop = i % 2 == 1; w = 200 if kop else 400; q = R(max(0, x), r*h, min(B, x+w), (r+1)*h)
            if x+w > 30 and q.area > 5000 and x < B-30:
                b.steen(q, 0, 290 if kop else 190, voeg=4, vlak=None); b.specie(q, 0, 180)
                b.y = 0
                for k in range(3):
                    c = affinity.translate(R(q.bounds[0], r*h+k*h/3, q.bounds[2], r*h+(k+1)*h/3), 0, 0)
                    for y0, y1 in ([(300, 400), (410, 510)] if kop else [(200, 300), (310, 410), (420, 510)]):
                        n = max(1, round((c.bounds[2]-c.bounds[0])/210)); w2 = (c.bounds[2]-c.bounds[0])/n
                        for m in range(n):
                            b.vorm(BAK, 0, y0, y1, R(c.bounds[0]+m*w2, c.bounds[1], c.bounds[0]+(m+1)*w2, c.bounds[3]), 5)
            x += w; i += 1
    b.specie(R(0, 0, B, 5*h), 295, 510)


@fig('088L-350', 'Natuurstenen strek met haken')
def _(b):
    lijst = [(12, 886, 87, 953), (87, 886, 180, 953), (473, 886, 565, 953), (565, 886, 640, 953), (12, 953, 116, 1018), (536, 953, 640, 1018), (12, 1018, 57, 1091), (597, 1018, 640, 1091),
        [(57, 1018), (137, 1018), (155, 1077), (155, 1091), (57, 1091)], [(597, 1018), (514, 1018), (495, 1077), (495, 1091), (597, 1091)],
        [(116, 953), (199, 953), (228, 1091), (155, 1091), (155, 1077), (137, 1018), (116, 1018)], [(536, 953), (452, 953), (425, 1091), (495, 1091), (495, 1077), (514, 1018), (536, 1018)],
        [(180, 886), (278, 886), (293, 1091), (228, 1091), (199, 953), (180, 953)], [(473, 886), (373, 886), (358, 1091), (425, 1091), (452, 953), (473, 953)], [(278, 886), (373, 886), (358, 1091), (293, 1091)]]
    for i, (z0, z1) in enumerate(((1091, 1148), (1148, 1204), (1204, 1258))):
        l, r = (57, 597) if i % 2 else (87, 565); lijst += [(12, z0, l, z1), (l, z0, 155, z1), (495, z0, r, z1), (r, z0, 640, z1)]
    stenen_px(b, 5, 12, 1258, lijst, 300)


# ---- Rollagen en muurafdekkingen ----
def rollaag(b, x0, x1, z0, stukken, **kw):
    n = round((x1-x0)/L); return b.quads([(x0+(x1-x0)*i/n, z0) for i in range(n+1)], [(x0+(x1-x0)*i/n, z0+sum(stukken[0])+10*len(stukken[0])) for i in range(n+1)], stukken, **kw)


@fig('061R-237', 'Halfsteens rollaag op steensmuur')
def _(b):
    b.steen(R(0, 4*L, S, 4*L+K)); rollaag(b, S, 8*K, 4*L, [[100]]); b.muur(R(0, 0, 8*K, 4*L), r0=1, anker=0)


@fig('061R-238a', 'Steens rollaag op steensmuur')
def _(b):
    b.steen(R(0, 6*L, S, 6*L+S)); rollaag(b, S, 7.4*K, 6*L, STEENS); b.muur(R(0, 0, 7.4*K, 6*L), r0=1, anker=0)


@fig('063L-243', 'Gevelafdekking met rollaag')
def _(b):
    B, H = 10*K, 11*L; b.muur(R(0, 0, B, H), 'kruis', 320, anker=0, snij=True)
    for i in range(3):
        rollaag(b, 0, B, H+i*S, [[210]], dik=100)
    b.muur(R(0, H, B, H+3*S), 'kruis', 210, z0=H, laag=66, y=110, vlak='achter', anker=0, snij=True)
    b.vorm(LOOD, 1, -10, B+10, Polygon([(-25, H+3*S-40), (-19, H+3*S-40), (-19, H+3*S+4), (340, H+3*S+24), (340, H+3*S+30), (-25, H+3*S+10)]))


DRIE = [(2, 3, 0, 1.5), (2, 3, 1.5, 3), (1, 2, 0, 1.5), (1, 2, 1.5, 3), (0, 1, 0, 1.5), (0, 1, 1.5, 3)]


def rug(n, vak, zb, half, y, zc=None):
    q, zc = ruitverband(n, vak, zb, half, y, zc); om = [affinity.scale(p, -1, 1, origin=(y, 0)) for p in q]
    return (lambda i: om if i % 2 else q), zc


@fig('063R', 'Ezelsrug van diagonaal gelegde stenen', [35, 14])
def _(b):
    B, H = 6*K, 3*L; b.muur(R(0, 0, B, H), 'kruis', 320, anker=0, snij=True); c, zc = rug(3, DRIE, H, 165, 160); b.kap(c, zc, 0, B)


@fig('063R-245b', 'Ezelsrug op overhoekse rollaag')
def _(b):
    B, H = 11*K, 4*L+K; b.muur(R(0, 0, B, 4*L), 'kruis', 320, anker=0)
    for i in range(round(B/L)):
        x, w = i*B/round(B/L), B/round(B/L); b.d += [[BAK, 0, y0, y1, [round(x+5), 4*L+5, round(x+w-5), H-5]] for y0, y1 in (((0, 210), (220, 320)) if i % 2 else ((0, 100), (110, 320)))]
    b.specie(R(0, 4*L, B, H), 0, 320); c, zc = rug(3, DRIE, H, 165, 160); b.kap(c, zc, -68, B+68, (True, True))


VIER = [(3, 4, 0, 1.5), (2, 3, 0, 1.5), (1, 2, 0, 1.5), (0, 1, 0, 1), (2, 4, 1.5, 2.5), (3, 4, 2.5, 4)]


@fig('063R-246', 'Ezelsrug met druipkant', [35, 14])
def _(b):
    B, H = 6*K, 4*L; b.muur(R(0, 0, B, 3*L), 'kruis', 320, anker=0, snij=True); b.muur(R(0, 3*L, B, H), 'staand', 320, y=0, anker=0, r0=1, snij=True)
    for y0, y1 in ((-25, -5), (325, 345)):
        for i in range(3):
            b.vorm(BAK, 0, y0, y1, R(i*S, 3*L, (i+1)*S, H), 5)
    c, zc = rug(4, VIER, H, 185, 160, H+20); b.kap(c, zc, 0, B)


@fig('064L-247', 'Ezelsrug met druipkant op uitmetselingen')
def _(b):
    B, z = 15*K, 9*L; b.muur(R(0, 0, B, z+2*L), 'kruis', 320, anker=0)
    for i in range(10):                                               # klossen onder de eerste uitkraging
        for r in (0, 1):
            for y0, y1 in ((-55, -5), (325, 375)):
                b.vorm(BAK, 0, y0, y1, R(i*165, z+r*L, i*165+K, z+(r+1)*L), 5)
    for i in range(2):
        for r in (0, 1):
            b.vorm(BAK, 1, -50, -5, R(i*200+5, z+r*L, i*200+115, z+(r+1)*L), 5)
    z += 2*L
    b.muur(R(-55, z, B, z+3*L), 'kruis', 430, y=-55, vlak='a', anker=-55); z += 3*L
    b.muur(R(-110, z, B, z+4*L), 'kruis', 210, y=-110, vlak='b', anker=-110); b.muur(R(-110, z, B, z+4*L), 'kruis', 320, y=110, vlak='c', anker=-110); z += 4*L
    c, zc = rug(5, [(4, 5, 0, 1.5), (4, 5, 1.5, 3.5), (4, 5, 3.5, 5), (3, 4, 0, 1.5), (3, 4, 1.5, 3), (3, 4, 3, 5), (2, 3, 0, 1.5), (2, 3, 1.5, 3.5), (2, 3, 3.5, 5), (1, 2, 0, 2), (1, 2, 2, 4), (0, 1, 0, 2)], z, 270, 160)
    b.kap(c, zc, -110-119, B, (True, False))


def platen(b, helling, yt, ya, zt, r0, r1, wolf, dik=50, rijen=((210, 400), (100, 210, 400)), sg=1, as_=1, links=True, rechts=False, zonder=(), ys=None):
    """Platte laag op een schuin vlak: van de druiprand (yt, zt) omhoog tot het hart ya, om en om verspringend."""
    h = math.radians(helling); c, s = math.cos(h), math.sin(h); lang = abs(ya-yt)/c+dik*s/c
    n = max(1, round((r1-r0)/K)); w = (r1-r0)/n
    for i in range(n):
        if any(a <= r0+(i+.5)*w <= e for a, e in zonder):
            continue
        t = 0; v = rijen[i % 2]
        for l in v:
            e = min(t+l+10, lang); q = Polygon([(yt+sg*(t*c), zt+t*s), (yt+sg*(e*c), zt+e*s), (yt+sg*(e*c-dik*s), zt+e*s+dik*c), (yt+sg*(t*c-dik*s), zt+t*s+dik*c)]).intersection(R(min(ya, yt-sg*9e3), -9e3, max(ya, yt-sg*9e3), 9e3)); t = e
            if q.area > 700:
                strook(b, as_, q, r0+i*w, r0+(i+1)*w, r0, r1, yt, sg, wolf and links, wolf and rechts)
            if t >= lang:
                break


def strook(b, as_, q, a, e, r0, r1, p0, sg, links, rechts):
    """Eén steen van een dakvlak, bij een hoekkeper in verstek afgeschuind."""
    q = q.buffer(-4, join_style=2); a += 4; e -= 4
    snede = sorted({-9e3, 9e3, *([a-r0, e-r0] if links else []), *([r1-e, r1-a] if rechts else [])})
    def doe():
        for t0, t1 in zip(snede, snede[1:]):
            m = (t0+t1)/2; d = q.intersection(R(min(p0+sg*t0, p0+sg*t1), -9e4, max(p0+sg*t0, p0+sg*t1), 9e4)) if len(snede) > 2 else q
            la, lb = links and r0+m > a, rechts and r1-m < e
            if d.area < 60 or (r0+m if la else a) >= (r1-m if lb else e):
                continue
            for v in b.vorm(BAK, as_, r0-sg*p0 if la else a, r1+sg*p0 if lb else e, d, 0, sg if la else 0, -sg if lb else 0, 60):
                if len(v) > 5:
                    v.append(0)
    b.samen(doe)


def onder(b, driehoek, x0, x1, z0, laag=L):
    """Metselwerk onder een schuin dakvlak: doorsnede in (y, z), in stukken van een strek."""
    a, c, d, e = driehoek.bounds; r = 0
    while z0+r*laag < e:
        q = driehoek.intersection(R(a-1, z0+r*laag, d+1, z0+(r+1)*laag)); x = x0-(K if r % 2 else 0); r += 1
        while x < x1:
            for p in delen(q):
                if p.area > 1500:
                    b.vorm(BAK, 1, max(x, x0)+5, min(x+S, x1)-5, p, 5)
            x += S


@fig('064L-249', 'Ezelsrug gemetseld over een beertje met platte laag')
def _(b):
    B, H, u = 13*K, 11*L, 109; b.muur(R(0, 0, B, H), 'kruis', 320, anker=0); be = (7*K, 9*K)
    yt, zt, ya = -u, H-u, 160
    platen(b, 45, yt, ya, zt, -u, B, True, zonder=[be]); platen(b, 45, 320+u, ya, zt, -u, B, True, sg=-1)
    platen(b, 45, yt-K, ya, zt-K, be[0], be[1], False, rijen=((210, 210, 400), (100, 210, 210, 400)))
    platen(b, 45, -u, 160-u-0+u-0, zt, yt, 320+u, True, as_=0, rechts=True)
    onder(b, Polygon([(0, H), (160, H+160), (320, H)]), 165, B, H)
    b.muur(R(be[0], 0, be[1], 9*L), 'kruis', 100, y=-110, vlak='beer'); onder(b, Polygon([(-110, 9*L), (-110, H-110), (0, H), (0, 9*L)]), be[0], be[1], 9*L)


@fig('064R-250', 'Ezelsrug gemetseld over een beertje met platte laag')
def _(b):
    B, H, h = 15*K, 16*L, 56; t = math.tan(math.radians(h)); b.muur(R(0, 0, B, H), 'kruis', 320, anker=0)
    yt, zt = -36, H-36*t; r = ((210, 400), (100, 210, 400))
    platen(b, h, yt, 160, zt, -36, B, True, rijen=r); platen(b, h, 356, 160, zt, -36, B, True, sg=-1, rijen=r)
    platen(b, h, -36, 160, zt, yt, 356, True, as_=0, rechts=True, rijen=r)
    onder(b, Polygon([(0, H), (160, H+160*t), (320, H)]), 110, B, H)
    top = H+160*t+50/math.cos(math.radians(h))-30
    for i in range(7):                                                # nokregel van strekken
        x = 165+i*S
        if x < B-60:
            b.vorm(BAK, 1, x+5, min(x+S, B)-5, Polygon([(110, top-30), (210, top-30), (210, top+32), (110, top+32)]))
    be = (8*K, 11*K); z1 = 12.5*L; z0 = z1-S*t
    b.muur(R(be[0], 0, be[1], 7*L), 'kruis', 210, y=-220, vlak='beer'); onder(b, Polygon([(-220, 7*L), (-220, z0), (0, z1), (0, 7*L)]), be[0], be[1], 7*L)
    platen(b, h, -220-25, -4, z0-25*t, be[0], be[1], False, rijen=((210, 400), (100, 210, 400)))


@fig('064R-251', 'Ezelsruggen van profielsteen', [35, 12])
def _(b):
    def reeks(ox, dy, lijst, x0, x1, stap):
        for n, p in enumerate(lijst):
            q = affinity.translate(px(1.72, ox, 0, *p), dy, 0); i = 0; x = x0-(stap/2 if n % 2 else 0)
            while x < x1:
                if min(x+stap, x1)-max(x, x0) > 40:
                    b.vorm(BAK, 1, max(x, x0)+4, min(x+stap, x1)-4, q, 4)
                x += stap
    breed = [[(1018, 652), (1018, 640), (1003, 640), (1014, 613), (1092, 616), (1092, 652)], [(1092, 616), (1200, 616), (1200, 652), (1092, 652)], [(1274, 652), (1274, 640), (1291, 640), (1278, 613), (1200, 616), (1200, 652)],
        [(1022, 615), (1014, 604), (1083, 538), (1117, 538), (1117, 615)], [(1117, 538), (1176, 538), (1176, 577), (1117, 577)], [(1117, 577), (1176, 577), (1176, 615), (1117, 615)], [(1270, 615), (1278, 604), (1210, 538), (1176, 538), (1176, 615)],
        [(1083, 538), (1074, 530), (1133, 471), (1164, 471), (1220, 530), (1212, 538)]]
    for r in range(4):
        z = 652+36*r; breed += [[(a, z), (c, z), (c, z+36), (a, z+36)] for a, c in ([(1018, 1146), (1146, 1274)] if r % 2 == 0 else [(1018, 1082), (1082, 1210), (1210, 1274)])]
    smal = [[(708, 639), (703, 634), (759, 577), *[(775+23*math.cos(t/10*math.pi), 557-23*math.sin(t/10*math.pi)) for t in range(13, -4, -1)], (791, 577), (846, 634), (840, 639)],
        [(708, 639), (775, 639), (775, 714), (694, 714), (692, 690), (674, 690), (667, 682)], [(840, 639), (775, 639), (775, 714), (852, 714), (856, 690), (874, 690), (880, 682)]]
    for r in range(3):
        z = 714+36*r; smal += [[(a, z), (c, z), (c, z+36), (a, z+36)] for a, c in ([(708, 838)] if r % 2 == 0 else [(708, 773), (773, 838)])]
    dz = 822*1.72
    n = len(b.d); reeks(1146, 0, [[(x, y-796) for x, y in p] for p in breed], 0, 660, S)
    reeks(773, 0, [[(x, y-822) for x, y in p] for p in smal], 1000, 1660, S)


@fig('064R-254', 'Ezelsrug op muur met verzwaringen en doorschietende rollaag', [35, 12])
def _(b):
    f = .806; kap_ = [[(80, 578), (215, 452), (295, 532), (165, 655)], [(215, 452), (306, 358), (512, 560), (322, 560)], [(306, 358), (437, 220), (517, 305), (390, 440)], [(390, 440), (517, 305), (603, 395), (478, 525)], [(478, 525), (603, 395), (712, 498), (612, 595), (585, 562), (512, 560)]]
    p = lambda q: px(f, 388, 1196, *q)
    for i in range(10):
        for q in kap_:
            b.vorm(BAK, 1, i*66+4, (i+1)*66-4, p(q), 4)
    b.muur(R(0, 0, 660, 8*64), 'kruis', 320, laag=64, y=-160, anker=0, snij=True)


@fig('064R-256', 'Muurafdekking met dakpannen')
def _(b):
    B, H = 9*K, 18*L; b.muur(R(0, 0, B, H), 'kruis', anker=0, snij=True); be = (3*K, 6*K)
    b.muur(R(be[0], 0, be[1], H-2*L), 'kruis', 100, y=-110, vlak='beer'); onder(b, Polygon([(-110, H-2*L), (-110, H-110), (0, H), (0, H-2*L)]), be[0], be[1], H-2*L)
    onder(b, Polygon([(0, H), (105, H+105), (210, H)]), 0, B, H)
    c = math.sqrt(.5)
    def pan(x, yt, zt, lang, sg):
        def p(t, d): return (yt+sg*(t-d)*c, zt+(t+d)*c)
        def doe():
            b.vorm(PAN, 1, x+2, x+140, Polygon([p(0, 6), p(lang, 6), p(lang, 24), p(0, 24)])); b.vorm(PAN, 1, x+140, x+163, Polygon([p(0, 6), p(lang, 6), p(lang, 48), p(0, 48)]))
        b.samen(doe)
    for i in range(6):
        x = i*165; beer = be[0] <= x < be[1]
        pan(x, -60, H-60, 215, 1); pan(x, 270, H-60, 215, -1)
        if beer:
            pan(x, -170, H-170, 190, 1)
    z = H+118
    for i in range(4):                                                # vorsten
        r = [(105+75*math.cos(t*math.pi/10), z+75*math.sin(t*math.pi/10)) for t in range(11)]+[(105+55*math.cos(t*math.pi/10), z+55*math.sin(t*math.pi/10)) for t in range(10, -1, -1)]
        b.vorm(PAN, 1, i*B/4+2, (i+1)*B/4-2, Polygon(r))


# ---- Topgevels ----
def vlechting(b, xs, zs, hoek, h, n, midden=None, **kw):
    """Tanden van stenen haaks op de helling, die in de liggende lagen grijpen. `midden` spiegelt ze naar rechts."""
    t = math.radians(hoek)
    for i in range(n):
        x, z = xs+i*h/math.tan(t), zs+i*h; Q = (x+h/math.tan(t), z+h); p = Polygon([(x, z), (Q[0]+h*math.tan(t), z), Q])
        zq = draai(Point(Q), 90-hoek).y
        if midden is None:
            b.muur(p, hoek=hoek-90, z0=zq, **kw)
        else:
            b.muur(p.intersection(R(-9e4, -9e4, midden, 9e4)), hoek=hoek-90, z0=zq, **kw); q = spiegel(p, midden).intersection(R(midden, -9e4, 9e4, 9e4)); b.muur(q, hoek=90-hoek, z0=draai(Point(2*midden-Q[0], Q[1]), hoek-90).y, anker='r', **kw)


@fig('066R-258', 'Topgevel met vlechtingen')
def _(b):
    M, z = 11.5*K, 5*L; vlechting(b, 0, z, 45, 4*L, 4, M)
    T = z+16*L; x = 16*L; top = Polygon([(x, T), (2*M-x, T), (M, z+M)])   # in de top liggen alle stenen haaks op de helling
    b.muur(top.intersection(R(0, 0, M, 9e3)), hoek=-45, z0=0); b.muur(top, hoek=45, z0=0, anker='r')
    b.muur(Polygon([(0, 0), (2*M, 0), (2*M, z), (M, z+M), (0, z)]), anker=0)


@fig('066R-259', 'Topgevel met vlechtingen en rollaag van profielsteen')
def _(b):
    M, z = 16*K, 11*L; h = 61; t = math.tan(math.radians(h)); sch = 235+100; zk = 38*L; xk = sch+(zk-z)/t     # schouder en kop
    b.kozijn(M-3*K, 11*L-130, M+3*K, 23*L-S+0, 110, 210, st=60, raam=45, onder=True)
    rollaag(b, M-3*K, M+3*K, 23*L-S, STEENS); rollaag(b, M-3*K, M+3*K, 11*L-130-S+0, STEENS)
    n = lambda d: d/math.sin(math.radians(h))
    # Rollaag langs de helling, met een profielsteen aan de binnenkant die iets uitsteekt.
    lijn = [(sch, z), (xk, zk)]; l = math.dist(*lijn); m = round(l/L); c, s = math.cos(math.radians(h)), math.sin(math.radians(h))
    for sg in (1, -1):
        P = lambda k, d: (M+sg*(sch+k*l/m*c+d*s-M), z+k*l/m*s-d*c)
        b.quads([P(k, 0) for k in range(m+1)], [P(k, 110) for k in range(m+1)], [[100]], dik=210)
        for k in range(0, m, 3):
            q = Polygon([P(k, 110), P(min(k+3, m), 110), P(min(k+3, m), 175), P(k, 175)]); b.vorm(BAK, 0, -45, 100, q, 5); b.vorm(BAK, 0, 110, 210, q, 5); b.neem(q); b.specie(q, 0, 210)
        x0, x1 = (0, sch+20) if sg > 0 else (2*M-sch-20, 2*M)
        rollaag(b, x0, x1, z, [[100]]); q = R(x0, z-L, x1, z)
        for i in range(2):
            w = (x1-x0)/2; p = R(x0+i*w, z-L, x0+(i+1)*w, z); b.vorm(BAK, 0, -45, 100, p, 5); b.vorm(BAK, 0, 110, 210, p, 5); b.specie(p, 0, 210); b.neem(p)
    kop = R(xk, zk, 2*M-xk, zk+7*L)                                    # de vierkante kop met een rollaag eromheen
    rollaag(b, xk, 2*M-xk, zk+7*L-110, [[100]])
    for x0, x1 in ((xk, xk+110), (2*M-xk-110, 2*M-xk)):
        k = round((7*L-110)/L); v = [zk+(7*L-110)*i/k for i in range(k+1)]; b.quads([(x0, q) for q in v], [(x1, q) for q in v], [[100]])
    xi = sch+175/s
    vlechting(b, xi+0/t, z, h, 5*L, 5, M)
    b.muur(U([R(0, 0, 2*M, z), Polygon([(sch, z), (2*M-sch, z), (2*M-xk, zk), (xk, zk)]), kop]), anker=0)


def binnen(p, bovenkant):
    return p.intersection(bovenkant)


@fig('067R-263', 'Ondereind van topgevel met vlechtingen')
def _(b):
    f = 6.9; P = lambda x, y: ((x-134)*f, (418-y)*f); h = 57; t = math.radians(h); ra = 738; c = (P(160, 198)[0], P(160, 198)[1]+ra)
    boog_ = [(c[0]+ra*math.sin(a*t/12), c[1]-ra*math.cos(a*t/12)) for a in range(13)]; e = boog_[-1]; zt = P(0, 40)[1]; xt = e[0]+(zt-e[1])/math.tan(t); xr = P(470, 0)[0]
    om = Polygon([P(166, 418), P(143, 258), P(134, 258), P(134, 198), P(160, 198), *boog_, (xt, zt), (xr, zt), (P(405, 0)[0], 0)]).buffer(0)
    z1 = P(0, 258)[1]; ond = R(-99, z1, xr, zt)
    q = R(P(134, 0)[0], z1, c[0], P(0, 198)[1]); k = 6; b.quads([(q.bounds[2], q.bounds[1]+(q.bounds[3]-q.bounds[1])*i/k) for i in range(k+1)], [(q.bounds[0], q.bounds[1]+(q.bounds[3]-q.bounds[1])*i/k) for i in range(k+1)], [[170]], dik=210)
    n = 11; hk = [a*t/n for a in range(n+1)]                           # waaier: van staand naar haaks op de helling
    wig = Polygon([(c[0], z1), *[(c[0]+3e3*math.sin(a), c[1]-3e3*math.cos(a)) for a in (0, t)], c]).intersection(om).intersection(ond)
    b.quads([(c[0]+ra*math.sin(a), c[1]-ra*math.cos(a)) for a in hk], [(c[0]+(ra+960)*math.sin(a), c[1]-(ra+960)*math.cos(a)) for a in hk], [[210, 100, 210, 100, 210, 100], [100, 210, 100, 210, 100, 210]], clip=wig)
    z0 = e[1]-0; hh = (zt-z0)/1.35; bov = om
    for i in range(2):
        x, z = e[0]+i*hh/math.tan(t), z0+i*hh; Q = (x+hh/math.tan(t), z+hh); p = Polygon([(x, z), (Q[0]+hh*math.tan(t), z), Q]).intersection(om)
        b.muur(p, hoek=h-90, z0=draai(Point(Q), 90-h).y)
    b.muur(om, anker=P(172, 0)[0])


@fig('067R-264', 'Ondereind van topgevel met vlechtingen')
def _(b):
    f = 6.9; P = lambda x, y: ((x-800)*f, (416-y)*f); h = 57.8; t = math.radians(h); c = P(878, 293); r = 78*f; e = (c[0]-r*math.sin(t), c[1]+r*math.cos(t)); zt = P(0, 40)[1]; xt = e[0]+(zt-e[1])/math.tan(t); xr = P(1120, 0)[0]
    b.steen(Point(c).buffer(65, quad_segs=8), 0, 210); b.boog(c, 65, 5*L-60, 0, 360, n=16, stukken=[[210], [100, 100]]); b.boog(c, 330, r-330, 0, 360, n=36)   # de krul
    om = Polygon([(P(875, 0)[0], 0), (P(875, 0)[0], c[1]), c, e, (xt, zt), (xr, zt), (P(1100, 0)[0], 0)]).buffer(0)
    z0 = P(0, 184)[1]; x0 = e[0]+(z0-e[1])/math.tan(t); hh = (zt-z0)/1.75
    zone = Polygon([e, (x0, z0), (x0+3e3*math.sin(t), z0-3e3*math.cos(t)), (e[0]+3e3*math.sin(t), e[1]-3e3*math.cos(t))]).intersection(om).intersection(R(0, c[1], P(960, 0)[0], z0))
    b.muur(zone, hoek=h-90, z0=draai(Point(x0, z0), 90-h).y)
    for i in range(2):
        x, z = x0+i*hh/math.tan(t), z0+i*hh; Q = (x+hh/math.tan(t), z+hh); b.muur(Polygon([(x, z), (Q[0]+hh*math.tan(t), z), Q]).intersection(om), hoek=h-90, z0=draai(Point(Q), 90-h).y)
    b.muur(om, anker=P(875, 0)[0])


def dekband(b, p, q, voegen, body=130, y0=-55, y1=265, lijst=(28, 34), kant=1):
    """Natuurstenen dekband langs een helling van p naar q: per steen een lijf met boven en onder een lijst."""
    l = math.dist(p, q); u = ((q[0]-p[0])/l, (q[1]-p[1])/l); nn = (-u[1]*kant, u[0]*kant)
    P = lambda s, d: (p[0]+u[0]*s*l+nn[0]*d, p[1]+u[1]*s*l+nn[1]*d); T = body+sum(lijst)
    for s0, s1 in zip(voegen, voegen[1:]):
        def doe():
            for d0, d1, a, c in ((0, lijst[1], y0+22, y1-22), (lijst[1], lijst[1]+body, y0+12, y1-12), (lijst[1]+body, T, y0, y1)):
                v = 3/l; b.vorm(NATUUR, 0, a, c, Polygon([P(s0+v, d0), P(s1-v, d0), P(s1-v, d1), P(s0+v, d1)]))
        b.samen(doe)
    b.neem(Polygon([P(voegen[0], 0), P(voegen[-1], 0), P(voegen[-1], T), P(voegen[0], T)]))


@fig('067R-265', 'Topgevel met natuurstenen dekbanden')
def _(b):
    f = 1.45; P = lambda x, y: ((x-1431)*f, (412-y)*f); p, q = P(1450, 412), P(1777, 60); dekband(b, p, q, (0, .5, 1), body=75, lijst=(22, 20))
    b.vorm(STAAL, 0, 98, 106, Polygon([P(1550, 290), P(1572, 268), P(1835, 268), P(1835, 276), P(1580, 276), P(1558, 298)])); b.vorm(STAAL, 0, 60, 145, R(*P(1826, 292), *P(1836, 254)))   # anker dat de dekband vasthoudt
    b.muur(Polygon([p, q, P(1905, 60), P(1905, 412)]), anker=P(1905, 0)[0], snij=True)


@fig('068L-267', 'Ondereind van topgevel, afgedekt met dekplaten')
def _(b):
    f = 2.7; P = lambda x, y: ((x-172)*f, (840-y)*f); q = lambda *v: Polygon([P(*c) for c in v]).buffer(0)
    b.steen(q((145, 620), (252, 620), (300, 632), (240, 711), (145, 711)), -20, 230)   # aanzetsteen met kraal
    b.samen(lambda: [b.steen(q((123, 599), (252, 599), (262, 620), (145, 620), (145, 667), (123, 667)), -55, 265, voeg=2), b.steen(Polygon([P(145, 667), P(123, 667)]+[(P(134, 681)[0]+30*math.cos(a/8*math.pi), P(134, 681)[1]+34*math.sin(a/8*math.pi)) for a in range(8, 17)]).buffer(0), -45, 255, voeg=0)])
    b.steen(q((300, 632), (307, 640), (307, 722), (232, 722)), 0, 210)
    dekband(b, P(307, 640), P(440, 466), (0, .52, 1), body=95, lijst=(30, 38))
    b.steen(q((172, 712), (307, 722), (307, 733), (172, 733)), 0, 210); b.muur(R(P(307, 0)[0], P(0, 733)[1], P(500, 0)[0], P(0, 722)[1]), 'liggend', laag=30, z0=P(0, 733)[1])
    b.muur(U([R(0, 0, P(500, 0)[0], P(0, 733)[1]), q((307, 722), (307, 640), (425, 486), (500, 486), (500, 722))]), anker=0, snij=True)


@fig('068L-271', 'Topgevel met dekbanden, ovaal raam en lofwerk')
def _(b):
    f = 8.2; P = lambda x, y: ((x-820)*f, (848-y)*f); q = lambda *v: Polygon([P(*c) for c in v]).buffer(0); M = P(1082, 0)[0]; xr = P(1198, 0)[0]
    top, helling = P(1082, 433+24), 375/270; H = top[1]; voet = lambda x: H-abs(x-M)*helling
    # Dekbanden langs beide hellingen; in de top sluiten ze in verstek tegen elkaar.
    T = 192; d = T*math.hypot(1, helling)
    for sg, xe, vg in ((1, 0-0, (0, .1, .24, .8, 1)), (-1, xr, (0, .6, 1))):
        p, l = (xe, voet(xe)), math.dist((xe, voet(xe)), top); u = ((top[0]-p[0])/l, (top[1]-p[1])/l); n = (-u[1]*sg, u[0]*sg); helft = R(-9e3, -9e3, M, 9e3) if sg > 0 else R(M, -9e3, xr, 9e3)
        C = lambda s, e: (p[0]+u[0]*s+n[0]*e, p[1]+u[1]*s+n[1]*e); grens = [v*l for v in vg[:-1]]+[l+900]; grens[0] = -900 if sg < 0 else 0
        for s0, s1 in zip(grens, grens[1:]):
            def doe():
                for e0, e1, y0, y1 in ((0, 20, -20, 230), (20, 42, -32, 242), (42, 162, -45, 255), (162, T, -62, 272)):
                    b.vorm(NATUUR, 0, y0, y1, Polygon([C(s0+3, e0), C(s1-3, e0), C(s1-3, e1), C(s0+3, e1)]).intersection(helft).buffer(-1.5, join_style=2))
            b.samen(doe)
    # Blok dat de band in de gevel vasthoudt.
    kb = q((866, 768), (903, 768), (903, 660), (866, 660)).intersection(Polygon([(0, voet(0)), top, (M, -900), (0, -900)])); b.steen(kb, 0, 210)
    # Topstuk: gladde steen met een boogvormige onderkant en lofwerk in reliëf.
    zv = 13*L*0+P(0, 543)[1]; zv = round(zv/L)*L; hv = (H-zv)/helling
    veld = Polygon([(M-hv, zv), (M+hv, zv), top]); b.steen(veld, 0, 210)
    hart, r = zv+(H-zv)*.44, (H-zv)
    for sg in (1, -1):
        def doe():
            s = lambda g: g if sg > 0 else spiegel(g, M)
            boogje = LineString([(M+hv*.9-hv*.9*(1-math.cos(a/12*math.pi/2))**.8*.86, zv+22+r*.2*math.sin(a/12*math.pi/2)) for a in range(13)]).buffer(11, quad_segs=2)
            v = [boogje, krul(M+58, zv+r*.17, 62, 1.5, math.pi*.6, 17, -1), krul(M+40, zv+r*.72, 46, 1.3, -math.pi*.5, 14, 1), krul(M+118, zv+r*.3, 44, 1.2, math.pi, 13, 1),
                 LineString([(M+4, zv+r*.05), (M+34, zv+r*.2), (M+62, hart-40), (M+44, hart+50), (M+16, zv+r*.64), (M+30, zv+r*.7)]).buffer(9, quad_segs=2)]
            for g in delen(U([s(w) for w in v]).intersection(veld.buffer(-14, join_style=2))):
                b.vorm(NATUUR, 0, -34, 0, g)
        b.samen(doe)
    b.vorm(NATUUR, 0, -44, 0, Polygon([(M-22, hart), (M, hart-70), (M+22, hart), (M, hart+70)]))
    # Ovaal raam: rollaag, natuurstenen sluitstenen, kozijn, roeden en glas.
    ox, oz = P(1090, 748); A, B = 385, 550
    b.steen(Polygon([(ox-62, oz+B-125), (ox+62, oz+B-125), (ox+84, oz+B+70), (ox+40, oz+B+100), (ox-40, oz+B+100), (ox-84, oz+B+70)]), -45, 210)
    b.samen(lambda: [b.vorm(NATUUR, 0, -70, -45, krul(ox+sg*46, oz+B+66, 34, 1.3, math.pi/2, 13, sg)) for sg in (1, -1)])
    b.steen(Polygon([(ox-58, oz-B+120), (ox+58, oz-B+120), (ox+76, oz-B-40), (ox+44, oz-B-62), (ox+44, oz-B-100), (ox-44, oz-B-100), (ox-44, oz-B-62), (ox-76, oz-B-40)]), -45, 210)
    n = 42; hk = [0]                                                  # even brede stenen langs het ovaal
    pt = lambda a, w=0: (ox+(A-w)*math.cos(a), oz+(B-w)*math.sin(a)); fijn = [i/2000*2*math.pi for i in range(2001)]; s = [0]
    for i in range(2000):
        s.append(s[-1]+math.dist(pt(fijn[i]), pt(fijn[i+1])))
    hk = [fijn[min(range(2001), key=lambda i: abs(s[i]-s[-1]*k/n))] for k in range(n+1)]
    b.quads([pt(a, 110) for a in hk], [pt(a) for a in hk], [[100]]); gat = ovaal(ox, oz, A-110, B-110)
    b.neem(gat)
    for g in ring(ovaal(ox, oz, A-113, B-113), 62, 4, ox, oz):
        b.vorm(HOUT, 0, 70, 160, g)
    ruit = ovaal(ox, oz, A-175, B-175); hout = ovaal(ox, oz, A-173, B-173)
    for g in (R(ox-14, oz-B, ox+14, oz+B), R(ox-A, oz-14, ox-14, oz+14), R(ox+14, oz-14, ox+A, oz+14)):
        b.vorm(HOUT, 0, 95, 135, g.intersection(hout))
    b.vorm(GLAS, 0, 112, 118, ruit)
    b.muur(Polygon([(0, 0), (0, voet(0)), top, (xr, voet(xr)), (xr, 0)]), anker=xr, snij=True)


# ---- Rollagen en strekken boven een kozijn ----
@fig('071R-286', 'Halfsteens rollaag boven zwaar kozijn')
def _(b):
    B, a, c, z = 15*K, 3.5*K, 11.5*K, 14*L-K
    b.kozijn(a, 0, c, z, 110, 310, st=112, raam=65); rollaag(b, a, c, z, [[100]], dik=320); b.muur(R(0, 0, B, 18*L), 'kruis', 320, anker=a)


@fig('072L-287', 'Halfsteens rollaag met profielsteen-platte laag boven zwaar kozijn')
def _(b):
    B, a, c, z = 15*K, 3.5*K, 11.5*K, 15*L-K-L
    b.kozijn(a, 0, c, z, 110, 310, st=112, raam=60)
    for i in range(4):                                                # profielsteen met hol, steekt voor de gevel uit
        b.vorm(BAK, 1, a+i*S+5, a+(i+1)*S-5, Polygon([(-60, z+22), (-60, z+55), (100, z+55), (100, z+5), (-18, z+5)]+[(-18-42*math.sin(t/6*math.pi/2), z+5+17*(1-math.cos(t/6*math.pi/2))) for t in range(1, 6)]))
        b.vorm(BAK, 0, 110, 320, R(a+i*S, z, a+(i+1)*S, z+L), 5)
    b.neem(R(a, z, c, z+L)); b.specie(R(a, z, c, z+L), 0, 320); rollaag(b, a, c, z+L, [[100]], dik=320); b.muur(R(0, 0, B, 17*L), 'kruis', 320, anker=a)


@fig('072L-288', 'Hooge rollaag zonder dragend kozijn')
def _(b):
    B, a, c, z = 17*K, 4*K, 12*K, 16*L-440
    b.kozijn(a, 0, c, z, 110, 210, st=62, raam=45, kol=4, ruit=170); rollaag(b, a, c, z, [[210, 210], [100, 210, 100]], dik=210); b.muur(R(0, 0, B, 21*L), 'kruis', 210, anker=a)


def half(b, a, B, z, h, uit, n, stukken, rijen, dik, dag, st=60, verband='kruis'):
    """Halve strek boven een kozijn: rechts door het hart afgesneden, zoals in het boek."""
    b.kozijn(a, 0, B, z, dag, dik-10, st=st, raam=50, kol=1, rij=1, rechts=False)
    b.strek(a, 2*B-a, z, h, uit, n, stukken, dik=dik, clip=R(-9e3, -9e3, B, 9e3)); b.muur(R(0, 0, B, rijen*L), verband, dik, anker=a)


@fig('072R-289', 'Steensstrek met een dikte van een halfsteen')
def _(b):
    half(b, 4*K, 9*K, 12*L-210, 210, 60, 17, [[210]], 18, 320, 110)


@fig('073L-291', 'Steens-strek, met een dikte van een steen')
def _(b):
    half(b, 4*K, 10*K, 12*L-210, 210, 66, 21, STEENS, 18, 320, 210)


@fig('073R-292', 'Anderhalfsteens-strek')
def _(b):
    half(b, 4.5*K, 11*K, 13*L-320, 320, 107, 21, ANDERHALF, 17, 320, 110)


@fig('073R-294', 'Strek van anderhalve steen hoogte')
def _(b):
    half(b, 4*K, 9.5*K, 13*L-320, 320, 107, 17, ANDERHALF, 17, 320, 210)


@fig('073R-293', 'Hooge strek')
def _(b):
    B, a, c, h = 24*K, 3.5*K, 20.5*K, 540
    b.strek(a, c, 14*L-h, h, 170, 33, [[210, 210, 100], [100, 210, 210]], dik=210); b.muur(U([R(0, 0, B, 19*L)]).difference(R(a, -9, c, 14*L-h)), 'staand', anker=a)


@fig('073R-295', 'Strek met aanzetsteen')
def _(b):
    a, c = 4.5*K, 13.5*K; B, z, h = a+c, 10*L-210, 210
    for sg in (1, -1):
        q = Polygon([(a-230, z-L+15), (a-230, z+h), (a-66, z+h), (a, z), (a, z-L+15)]); b.steen(q if sg > 0 else spiegel(q, B/2))
    b.strek(a, c, z, h, 66, 17, STEENS); b.muur(R(0, 0, B, 14*L).difference(R(a, -9, c, z)), 'staand', anker=a)


@fig('075L-299', 'Strek met toenemende hoogte in het midden')
def _(b):
    a, c, z = 5*K, 15*K, 9*L-210; n = 19; hs = [210]*3+[275]*3+[340]*2+[405]*3+[340]*2+[275]*3+[210]*3; uit = 66
    o = [(a+(c-a)*i/n, z) for i in range(n+1)]; richt = [(-uit+2*uit*i/n)/210 for i in range(n+1)]
    st = {210: STEENS, 275: [[210, 55], [100, 165]], 340: ANDERHALF, 405: [[210, 190], [100, 210, 90]]}
    for i, h in enumerate(hs):
        b.quads([o[i], o[i+1]], [(o[i][0]+richt[i]*h, z+h), (o[i+1][0]+richt[i+1]*h, z+h)], [st[h][i % 2]], dik=210)
    b.muur(R(0, 0, 20*K, 16*L).difference(R(a, -9, c, z)), 'staand', anker=a)


# ---- Bogen ----
def segment(half_, pijl):
    r = (half_**2+pijl**2)/(2*pijl); return r, math.degrees(math.asin(half_/r))


def pijler(B, a, c, zs, H, boven=None, extra=None):
    """Muurvlak met een opening van a tot c; de boog erboven hoort bij de opening."""
    return R(0, 0, B, H)


def kapvorm(m, zs, w, pijl, r):
    """De opening onder een segmentboog."""
    a = math.asin(min(1, w/r)); cz = zs+pijl-r
    return Polygon([(m-w, -9), (m+w, -9)]+[(m+r*math.sin(a*(1-i/16)), cz+r*math.cos(a*(1-i/16))) for i in range(33)]).buffer(0)


@fig('076R-300', 'Segmentboog boven kozijn')
def _(b):
    B, a, c, zk = 15.5*K, 3.25*K, 12.25*K, 8*L; m, w = (a+c)/2, (c-a)/2; pijl, zs = 160, zk+85; r, h = segment(w, pijl)
    b.kozijn(a, 0, c, zk, 110, 200, st=55, raam=50, kol=1, rij=1); b.boog((m, zs+pijl-r), r, 110, 90+h, 90-h)
    for i in range(9):                                                # vulling onder de boog: staande en liggende koppen om en om
        for j in range(3):
            for k in (0, 1):
                x, z = a+i*K, zk+j*K; q = (R(x+k*55, z, x+k*55+55, z+K) if (i+j) % 2 else R(x, z+k*55, x+K, z+k*55+55)).intersection(kapvorm(m, zs, w, pijl, r))
                if q.area > 1300:
                    b.vorm(BAK, 0, 0, 100, q, 4); b.vorm(BAK, 0, 110, 210, q, 4); b.specie(q, 0, 210)
    b.neem(kapvorm(m, zs, w, pijl, r)); b.muur(R(0, 0, B, 20*L), 'kruis', anker=a)


@fig('077L-301', 'Anderhalfsteens segmentboog')
def _(b):
    B, a, c = 28*K, 4*K, 24*K; m, w, zs, pijl = 14*K, 10*K, 7*L, 470; r, h = segment(w, pijl); C = (m, zs+pijl-r)
    b.boog(C, r, 320, 90+h, 90-h, ANDERHALF, dik=320); b.neem(kapvorm(m, zs, w, pijl, r)); b.muur(R(0, 0, B, 21*L), 'kruis', 320, anker=a)
    n = 34; hk = [math.radians(90+h-1-(2*h-2)*i/n) for i in range(n+1)]; pt = lambda q, t: (C[0]+q*math.cos(t), C[1]+q*math.sin(t))
    for i in range(n):                                                # houten formeel: schaaldelen op twee spanten
        b.vorm(HOUT, 0, 5, 315, Polygon([pt(r-27, hk[i]), pt(r-2, hk[i]), pt(r-2, hk[i+1]), pt(r-27, hk[i+1])]), 1)
    zt = zs-150
    for y in (50, 220):
        for i in range(5):
            v = [math.radians(90+h-2-(2*h-4)*(i+j/6)/5) for j in range(7)]; b.vorm(HOUT, 0, y, y+50, Polygon([pt(r-29, t) for t in v]+[pt(r-165, t) for t in reversed(v)]).intersection(R(0, zt+100, B, 9e3)), 2)
        b.vorm(HOUT, 0, y, y+50, R(a+10, zt, c-10, zt+100)); b.vorm(HOUT, 0, y, y+50, R(m-50, zt+102, m+50, zs+pijl-167))
        for sg in (1, -1):
            s = LineString([(m+sg*60, zs+pijl-215), (m+sg*(w-230), zt+140)]).buffer(40, cap_style=2).intersection(R(0, zt+102, B, 9e3)).intersection(kapvorm(m, zs, w, pijl, r).buffer(-170)).difference(R(m-52, 0, m+52, 9e3)); b.vorm(HOUT, 0, y, y+50, s)
            b.vorm(HOUT, 0, y, y+50, R(m+sg*(w-55)-45, 0, m+sg*(w-55)+45, zt-2))


@fig('077L-304', 'Twee bogen op een smalle penant (minder juiste constructie)')
def _(b):
    f = 2.4; P = lambda x, y: ((x-1384)*f, (1270-y)*f); W = P(1884, 0)[0]; r = 319*f; C = P(1340, 1337); D = (W-C[0], C[1]); z = 6*L
    s = math.degrees(math.atan2(P(0, 1105)[1]-C[1], P(1559, 0)[0]-C[0])); veld = R(0, 0, W, 14*L)
    b.boog(C, r, 210, s, 100, STEENS, clip=veld.intersection(R(-9e3, 0, W/2, 9e3))); b.boog(D, r, 210, 180-s, 80, STEENS, clip=veld.intersection(R(W/2, 0, 9e3, 9e3)))
    zb = P(0, 1105)[1]; onderkant = U([U([Point(C).buffer(r, quad_segs=40), Point(D).buffer(r, quad_segs=40)]).intersection(R(-9e3, zb, 9e3, 9e3)), R(-9e3, -9, P(1559, 0)[0], P(0, 1105)[1]), R(P(1698, 0)[0], -9, 9e3, P(0, 1105)[1])])
    b.muur(veld.difference(onderkant), 'half', anker=P(1559, 0)[0])


@fig('077R-306', 'Bogen op overkragend metselwerk boven smalle tusschenpenanten')
def _(b):
    r, th, zs = 933, 210, 15*L; x1, x2 = 9*K, 9*K+1360; m1, m2 = x1+680, x2+S+680; w = 560; cz = zs-math.sqrt(r*r-w*w); h = math.degrees(math.asin(w/r)); B = m2; veld = R(0, 0, B, 30*L)
    b.boog((m1, cz), r, th, 90+h, 90-h, STEENS); b.boog((m2, cz), r, th, 90+h, 90-h, STEENS, clip=veld)
    gat = lambda m: U([Point(m, cz).buffer(r, quad_segs=48).intersection(R(m-w, zs-1, m+w, 9e3)), R(m-680, -9, m+680, 11*L)]+[R(m-680+30*(i+1), (11+i)*L-1, m+680-30*(i+1), (12+i)*L) for i in range(4)])
    b.muur(veld.difference(gat(m1)).difference(gat(m2)), 'staand', anker=x1)


@fig('079L-311', 'Rondboog van drie halfsteens rollen met natuurstenen blokken')
def _(b):
    B, a, r = 26*K, 6*K, 770; m, zs = 13*K, 8*L; C = (m, zs); H = 28*L; f = 770/153; P = lambda x, y: (m+(x-984)*f, zs+(280-y)*f)
    ringen = Point(C).buffer(r+345, quad_segs=48).difference(Point(C).buffer(r, quad_segs=48))
    for sg in (1, -1):
        s = lambda g: g if sg > 0 else spiegel(g, m); D = Point(C).buffer(r, quad_segs=48)
        b.steen(s(Polygon([P(764, 241), P(836, 253), P(832, 280), P(764, 280)]).difference(D)), -15, 215); b.steen(s(Polygon([P(888, 160), P(868, 180), P(816, 140), P(816, 107), P(845, 107)]).difference(D)), -15, 215)
    b.steen(Polygon([P(960, 48), P(1008, 48), P(1000, 130), P(968, 130)]).difference(Point(C).buffer(r, quad_segs=48)), -30, 215)
    for i in range(3):
        b.boog(C, r+i*115, 115, 180, 0, [[105]], n=round(math.pi*(r+i*115)/64))
    b.muur(R(0, 0, B, H).difference(U([Point(C).buffer(r, quad_segs=48), R(a, -9, B-a, zs)])), 'kruis', anker=a)


@fig('079L-312', 'Rondboog van drie halfsteens rollen met ongelijk hoge aanzet')
def _(b):
    r, C = 600, (1000, 4*L)
    for i, h in enumerate((5.6, 31, 41)):
        q = r+i*115; b.boog(C, q, 115, 180-h, 90, [[105]], n=round(math.radians(90-h)*q/64))
    b.muur(R(0, 0, 1000, 21*L).difference(U([Point(C).buffer(r, quad_segs=48), R(400, -9, 1100, 4*L)])), 'liggend', anker=0)


def spits(r, e, th, n0, helft=1, eind=None, stukken=ANDERHALF):
    pass


@fig('083R-335', 'Top van een spitsboog met sluitvoeg')
def _(b):
    r = 1700; e = r*math.cos(math.radians(62)); d = 200
    b.boog((e, d-r*math.sin(math.radians(62))), r, 320, 134, 100, ANDERHALF, clip=R(-9e3, -9e3, 0, 9e3)); b.boog((-e, d-r*math.sin(math.radians(62))), r, 320, 46, 80, ANDERHALF, clip=R(0, -9e3, 9e3, 9e3))


@fig('083R-336', 'Top van een spitsboog')
def _(b):
    r = 1700; e = r*math.cos(math.radians(62)); cz = -r*math.sin(math.radians(62)); rand = Point(-e, cz).buffer(r+320, quad_segs=90); hart = Point(-e, cz).buffer(r, quad_segs=90)
    # De linkerboog loopt door tot tegen de buitenkant; de rechter sluit er koud tegenaan.
    b.boog((e, cz), r, 320, 134, 112, ANDERHALF, clip=rand.difference(R(0, -9e3, 9e3, 0)).difference(hart.intersection(R(0, -9e3, 9e3, 9e3))))
    b.boog((-e, cz), r, 320, 46, 80, ANDERHALF, clip=Point(e, cz).buffer(r+320, quad_segs=90).intersection(R(-40, -9e3, 9e3, 9e3)))


@fig('083R-337', 'Spitsboog met verdreven voegen bij den top')
def _(b):
    r, th = 1536, 320; w = 33; h = r*math.sin(math.radians(60)); n = 26
    # Links en rechts; naar de top toe draaien de voegen geleidelijk naar de loodlijn.
    ap_in = math.degrees(math.acos((r/2-w)/r)); ap_uit = math.degrees(math.acos((r/2-w)/(r+th)))
    for sg in (1, -1):
        bi, bu = [], []
        for i in range(n+1):
            t = i/n; k = max(0, (t-.5)/.5)**1.5; a1 = ap_in*t; a2 = a1+(ap_uit-ap_in)*k
            for lijst, q, a in ((bi, r, a1), (bu, r+th, a2)):
                lijst.append((sg*(-r/2+q*math.cos(math.radians(a))), q*math.sin(math.radians(a))))
        b.quads(bi, bu, [[210, 100], [100, 210]], dik=210)
    z0, z1 = bi[-1][1], bu[-1][1]; b.quads([(-w, z0), (w, z0)], [(-w, z1), (w, z1)], [[(z1-z0)/3]*3], dik=210)


@fig('083R-339', 'Constructie voor Tudorboog')
def _(b):
    f = 3.7; m, M, r1, r2 = 87*f, (43*f, -171*f), 86*f, 301*f; h = math.degrees(math.atan2(171, -130)); top = math.degrees(math.acos(-43/301))
    for sg in (1, -1):
        p = []; n1, n2 = 9, 13
        for i in range(n1+1):
            a = math.radians(180-(180-h)*i/n1); p.append((-m, 0, r1, a))
        for i in range(1, n2+1):
            a = math.radians(h-(h-top)*i/n2); p.append((M[0], M[1], r2, a))
        P = lambda d: [(sg*(x+(q+d)*math.cos(a)), z+(q+d)*math.sin(a)) for x, z, q, a in p]
        b.quads(P(0), P(210), STEENS, clip=R(-9e3, 0, 0, 9e3) if sg > 0 else R(0, 0, 9e3, 9e3))
    for sg in (1, -1):                                                # het laatste taps stuk in de top
        q = Polygon([(0, 127.3*f), (sg*-44*f*0, 127.3*f), (0, 127.3*f+215), (sg*-32, 127.3*f+205)]).buffer(0)


# ---- Aansluitingen met sponningen ----
def sponning(b, B, a, zs, h, H, stukken, achterstuk, dik=320, pijl=0, uit=0, n=None, spon=55):
    """Opening met een sponning van 110 diep: het voorste halfsteens blad springt voor het achterste uit,
    in de dagkant `spon` en onder de strek of boog een halve steen."""
    m, w = B/2, B/2-a; ga = w+spon; voor, achter = [100, 210], None
    if pijl:
        r, hk = segment(w, pijl); C = (m, zs+pijl-r); r2 = r+110; open1 = kapvorm(m, zs, w, pijl, r); h2 = math.degrees(math.asin(min(1, ga/r2)))
        cirkel = Point(C).buffer(r2, quad_segs=60); open2 = U([R(m-ga, -9, m+ga, C[1]+r2*math.cos(math.radians(h2))), cirkel.intersection(R(m-ga, C[1], m+ga, 9e3))])
        wig = Polygon([C, (C[0]-5e3*math.sin(math.radians(hk)), C[1]+5e3*math.cos(math.radians(hk))), (C[0]+5e3*math.sin(math.radians(hk)), C[1]+5e3*math.cos(math.radians(hk)))])
        n = n or round(math.radians(2*hk)*r/60); b.boog(C, r, h, 90+hk, 90-hk, stukken, n=n, dik=100, vlak='v')
        b.boog(C, r2, h-110, 90+hk, 90-hk, achterstuk, n=n, dik=dik-110, y=110, vlak='a')
    else:
        open1 = R(m-w, -9, m+w, zs); open2 = R(m-ga, -9, m+ga, zs+110); b.strek(m-w, m+w, zs, h, uit, n, stukken, dik=100, vlak='v')
        k = uit/h; b.strek(m-w-110*k, m+w+110*k, zs+110, h-110, uit-110*k, n, achterstuk, dik=dik-110, y=110, vlak='a')
    veld = R(0, 0, B, H); b.neem(open1)
    voorvlak = b.vrij(veld); achtervlak = veld.difference(open2).difference(b.vol['a'])
    b.muur(voorvlak, 'kruis', dik, anker=a, achter=achtervlak)


@fig('084L-341', 'Strek met sponningen')
def _(b):
    sponning(b, 19*K, 4.5*K, 14*L-320, 320, 20*L, ANDERHALF, STEENS, uit=110, n=19)


@fig('084R-342', 'Hoge strek met sponningen')
def _(b):
    sponning(b, 17*K, 4*K, 17*L-430, 430, 25*L, [[210, 210], [100, 210, 100]], [[100, 210], [210, 100]], uit=130, n=17)


@fig('085L-343', 'Aansluiting van strek en rechtstand met sponningen')
def _(b):
    # Schuine neggen: achter de sponning loopt de dag naar achteren wijder uit.
    B, a, zs, h, H = 32*K, 8*K, 24*L-430, 430, 34*L; m, w = B/2, B/2-a
    b.strek(a, B-a, zs, h, 130, 29, [[210, 210], [100, 210, 100]], dik=210)
    b.strek(a-60, B-a+60, zs+110, h-110, 95, 31, ANDERHALF, dik=210, y=220, vlak='a')
    b.muur(R(0, 0, B, H).difference(R(a, -9, B-a, zs)), 'kruis', 210, anker=a)
    vlak = b.vol['a']; b.muur(R(0, zs+110, B, H), 'kruis', 210, anker=a, y=220, vlak='a')
    nz = math.floor((zs+110)/L)
    for r in range(nz+1):
        z0, z1 = r*L, min((r+1)*L, zs+110)
        if z1-z0 < 15:
            continue
        for sg in (1, -1):
            plan = Polygon([(0, 220), (a-60, 220), (a-175, 430), (0, 430)])
            for j in range(2):
                y0, y1 = 220+105*j, 325+105*j; x = -110*((r+j) % 2)
                if r % 2 and j:
                    continue
                if r % 2:
                    y0, y1 = 220, 430; stap = K; x = 0
                else:
                    stap = S
                rnd = [x+stap*i for i in range(20)]; rnd = [v for v in rnd if v < a-175-60]+[a]; rnd[0] = max(0, rnd[0])
                for u0, u1 in zip(rnd, rnd[1:]):
                    q = plan.intersection(R(u0, y0, u1, y1)); b.vorm(BAK, 2, z0+5, z1-5, q if sg > 0 else spiegel(q, m), 5)
    for sg in (1, -1):
        q = Polygon([(12, 226), (a-74, 226), (a-187, 420), (12, 420)]); q = q if sg > 0 else spiegel(q, m); b.d.append([MORTEL, 2, 0, round(zs+100), [int(v) for c in list(q.exterior.coords)[:-1] for v in c]])


@fig('085L-344', 'Aansluiting van boog en rechtstand, met sponningen')
def _(b):
    sponning(b, 21*K, 5*K, 10*L, 320, 24*L, ANDERHALF, STEENS, pijl=171)


@fig('085R-345', 'Aansluiting van boog en rechtstand, met sponningen')
def _(b):
    sponning(b, 21*K, 5*K, 10*L, 320, 25*L, ANDERHALF, STEENS, pijl=265)


@fig('085R-346', 'Aansluiting van boog en rechtstand, met sponningen')
def _(b):
    sponning(b, 22*K, 4.5*K, 10*L, 320, 24*L, ANDERHALF, STEENS, pijl=195)


@fig('086L-347', 'Aansluiting van boog en rechtstand, met sponningen')
def _(b):
    sponning(b, 20*K, 5*K, 11*L, 320, 23*L, [[100, 210]], [[210]], pijl=150, spon=110)


@fig('086L-349', 'Natuurstenen strek in metselwerk')
def _(b):
    f = 4.13; H = 26*L; z1 = 18*L; m = 1649; P = lambda x, y: (11.5*K+(x-m)*f, z1-(y-572)*f); q = lambda *v: Polygon([P(*c) for c in v]).buffer(0)
    boven = [1492, 1554, 1616, 1680, 1742, 1806]; ond = [1514, 1568, 1622, 1675, 1729, 1784]
    for i in range(5):
        b.steen(q((boven[i], 572), (boven[i+1], 572), (ond[i+1], 649), (ond[i+1], 663), (ond[i], 663), (ond[i], 649)), 0, 210)
    rond = [(1514-22*math.sin(t/8*math.pi/2), 671+20*(1-math.cos(t/8*math.pi/2))) for t in range(9)]
    for sg in (1, -1):
        s = lambda g: g if sg > 0 else spiegel(g, P(m, 0)[0])
        b.steen(s(q((1449, 572), (1492, 572), (1514, 649), (1514, 671), *rond, (1449, 692))), 0, 210); b.steen(s(q((1435, 692), (1492, 692), (1492, 739), (1435, 739))), 0, 210)
    a = P(1492, 0)[0]; b.neem(U([R(a, -9, 23*K-a, P(0, 692)[1]), q((1492, 692), (1514, 663), (1784, 663), (1806, 692))])); b.muur(R(0, 0, 23*K, H), 'kruis', anker=0)


# ---- Overige ----
@fig('100L-375', 'Stroomlaag')
def _(b):
    B, z = 14*K, 3*L; h = 190; lean = 72; b.muur(R(0, 0, B, z), 'half', 100, anker=0, r0=1); m = B*.545; veld = R(0, z, B, z+h)
    for i in range(-2, 16):                                           # schuin gestelde stenen, links en rechts tegen elkaar in
        for sg in (1, -1):
            x = m-70-i*80 if sg > 0 else m+70+i*80; q = Polygon([(x-lean*sg, z+h), (x-80*sg-lean*sg, z+h), (x-80*sg, z), (x, z)]).buffer(0).intersection(veld)
            if i >= 0 and q.area > 1500:
                b.vorm(BAK, 0, 0, 100, q, 5); b.neem(q); b.specie(q, 0, 100)
    wig = Polygon([(m-70-lean, z+h), (m+70+lean, z+h), (m+70, z), (m-70, z)]); b.muur(wig, 'liggend', 100, z0=z, laag=h/3)
    b.vorm(HOUT, 1, 0, B, R(12, z+h, 88, z+h+170)); b.vorm(HOUT, 1, 0, B, R(-120, z+h+171, 220, z+h+193))


@fig('110L-410', 'Drijfsteen buitenmuren met beklamping van gebakken steen')
def _(b):
    B, h, n = 1692, 110, 8                                            # klampstenen op hun kant, om de strek een binder
    for r in range(n):
        x = -141 if r % 2 else 0; i = 0
        while x < B:
            bind = i % 2 == 1; w = 62 if bind else 220; q = R(max(0, x), r*h, min(B, x+w), (r+1)*h)
            if min(B, x+w)-max(0, x) > 25:
                b.vorm(BAK, 0, 0, 162 if bind else 52, q, 5)
            x += w; i += 1
    b.specie(R(0, 0, B, n*h), 0, 58)
    for r in range(n):                                                # drijfsteen erachter, uitgespaard voor de binders
        x = -141 if r % 2 else 0; g = []
        while x < B:
            g.append((x+220, x+282)); x += 282
        a = 0
        for l, e in g+[(B, B)]:
            l2, e2 = min(l, B), min(e, B)
            if l2-a > 25:
                b.vorm(BETON, 0, 62, 180, R(a, r*h, l2, (r+1)*h), 5)
            if e2-l2 > 25 and l2 < B:
                b.vorm(BETON, 0, 172, 180, R(l2, r*h, e2, (r+1)*h), 5)
            a = max(0, e2)


if __name__ == '__main__':
    uit = json.loads(DOEL.read_text(encoding='utf-8')); kies = sys.argv[1:] or list(FIG); totaal = 0; fout = []
    for s in kies:
        naam, zicht, f = FIG[s]; b = Bouw()
        try:
            f(b); d = b.uitvoer()
        except Exception as e:
            import traceback; print('\nFOUT', s, repr(e)[:160], [t.lineno for t in traceback.extract_tb(e.__traceback__) if 'boekgevels' in t.filename]); fout.append(s); continue
        hart(d)
        uit[s] = {'n': naam, 's': 'opbouw', **({'z': zicht} if zicht else {}), 'd': d}; totaal += len(d)
        print(s, len(d), end='  ', flush=True)
    DOEL.write_text(json.dumps(dict(sorted(uit.items())), ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    print('\n', len(kies), 'modellen,', totaal, 'onderdelen,', round(DOEL.stat().st_size/1e6, 2), 'MB')
    sys.exit(1 if fout else 0)
