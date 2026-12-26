"""Gugel, plaat IV.41: een wachthuisje van de tram onder een kruisdak, en een licht gebouwde loods met zaagwerk.

Het wachthuisje staat een keer in zijn eigen maten: vier gelijke dakarmen waarvan de vlakken in de diagonalen tegen elkaar komen.
Elke zijde wordt getekend in haar eigen vlak en krijgt een grens mee, zodat hetzelfde huis heel, half en doorgesneden kan staan."""
from i_162_klokketorens import *
from i_159_geveltoppen import planken, strook_dak
from i_12_dakvensters import hals, opvlak
from i_161_tuinhuis import dakschild, bk, dwars_h
from i_174_dakvensters import vens
from i_204_torenbekroningen import metsel

B_213 = '213L'
# De open delen van het zaagwerk van figuur 4, overgetrokken van de plaat.
GATEN_4 = (
    '374.6,794.2 375.2,794.4 388.1,781.4 391.3,777.3 396.1,773.2 397.5,770.8 397.1,769.2 391.8,767.6 389.6,765.8 388.2,763.7 387.7,759.8 388.3,757.8 390.1,755.1 389.5,753.9 386.4,754.7 382.9,757.8 380.0,761.9 378.8,765.7 379.6,766.4 383.8,765.8 386.2,766.2 390.1,768.3 390.8,769.5 390.7,770.9 389.8,771.9 384.0,774.4 379.9,778.9 378.6,783.0 376.2,786.5 374.6,790.7 374.3,792.5',
    '379.9,745.5 379.7,745.0 355.4,745.5 363.9,752.4 369.3,757.8 370.3,757.1 373.9,751.6',
    '285.8,858.9 287.6,864.0 288.2,863.3 288.0,861.3 289.5,859.5 292.0,858.9 295.0,859.7 297.3,861.6 299.6,867.3 300.8,867.6 311.6,857.3 312.7,856.7 313.5,856.9 325.5,844.4 320.0,844.4 313.7,847.0 306.9,852.3 304.9,855.1 302.6,860.2 300.7,861.6 298.8,861.0 297.7,859.2 296.8,854.5 297.5,849.0 297.0,848.3 296.0,848.4 292.7,850.4 287.4,855.4',
    '299.8,745.1 299.4,746.3 301.9,751.8 303.5,757.9 307.3,752.8 309.1,749.3 312.8,746.8 313.4,745.8 312.9,745.0',
    '315.5,765.9 316.0,767.1 317.2,767.1 321.0,763.6 323.3,762.8 327.0,763.1 330.2,764.8 332.3,767.3 333.2,770.3 333.4,774.0 332.7,778.3 335.2,778.9 341.9,783.0 344.5,786.3 346.5,790.3 347.1,792.5 347.1,795.5 346.3,797.2 344.2,798.9 344.4,800.8 346.3,801.8 350.0,802.0 354.5,800.4 356.7,798.3 359.1,794.6 361.0,789.8 361.5,787.3 360.6,781.0 358.4,776.2 354.8,772.4 350.5,770.4 345.0,769.8 339.0,771.6 337.9,771.2 337.3,770.0 337.5,767.8 339.6,764.3 342.6,761.8 350.0,758.9 350.1,758.0 349.2,756.9 343.4,753.9 336.3,751.8 334.0,751.7 326.2,753.5 322.6,755.7 318.4,759.1 316.2,763.5',
    '284.9,797.5 283.5,803.2 283.5,808.0 285.4,814.0 288.2,817.7 289.4,817.4 291.0,812.8 293.1,810.0 295.5,808.1 299.8,806.6 301.2,807.2 301.8,808.5 299.9,815.0 300.1,817.5 301.2,820.4 302.4,822.6 305.2,825.6 310.7,829.6 314.5,830.7 322.5,829.9 327.6,827.3 331.6,823.0 333.2,817.2 332.8,815.0 331.6,813.5 329.8,813.5 328.5,816.7 326.0,818.4 323.3,818.8 319.5,818.0 315.7,815.4 311.8,809.7 311.2,806.5 311.6,801.5 307.5,803.2 304.8,803.4 300.8,802.5 297.3,800.0 295.5,797.0 294.8,793.5 295.2,790.0 297.0,786.8 296.8,785.9 294.5,786.0 291.9,788.0 286.4,794.4',
    '323.1,785.1 324.5,787.3 327.2,788.9 329.1,788.8 330.5,787.3 330.3,785.9 328.2,782.9 323.8,784.2',
    '313.8,798.4 314.2,799.1 317.7,799.7 319.5,798.8 319.3,795.7 316.8,792.6 315.9,792.4 315.2,793.0',
    '276.4,769.4 276.1,781.7 277.1,783.1 278.3,782.6 280.4,779.8 285.1,775.7 289.4,772.8 288.7,772.2 282.0,771.7 277.1,768.9',
    '276.2,826.6 276.3,848.2 277.1,849.8 278.1,849.3 283.1,843.3 288.3,840.4 288.8,839.5 288.1,837.9 277.0,825.4',
    '345.4,815.2 351.6,814.4 345.6,821.8',
)
HEEL, OVER = 176., 56.                                                  # halve breedte van het huisje en het overstek van het dak


def punten(t): return [tuple(float(v) for v in p.split(',')) for p in t.split()]
def bak_213(x, y0, y1, b): return box(x-b/2, y0, x+b/2, y1)
def rand_vak(x0, y0, x1, y1, b): return box(x0, y0, x1, y1).difference(box(x0+b, y0+b, x1-b, y1-b))


def spiraal(x, y, r, kant, begin, slag=1.6, dik=2.):
    """Een ingezaagde krul: een lijn die naar binnen draait."""
    return LineString([(x+r*(1-.8*i/40)*math.cos(math.radians(begin)+kant*2*math.pi*slag*i/40), y-r*(1-.8*i/40)*math.sin(math.radians(begin)+kant*2*math.pi*slag*i/40)) for i in range(41)]).buffer(dik/2)


# --- Fig. 1: het wachthuisje -------------------------------------------------------------------------
def beschot_(h, P, buiten, b=12.):
    """Dakdelen onder een dakvlak, liggend, zoals de doorsnede ze laat zien."""
    def doe(q, f):
        v = Polygon([f(p) for p in P]).buffer(0); x0, y0, x1, y1 = v.bounds; n = max(1, round((y1-y0)/b)); s = (y1-y0)/n
        for i in range(n): [q.vlak(d, -2.7, 4.4, HOUT, klein=1) for d in delen(v.intersection(box(x0-1, y0+i*s+.4, x1+1, y0+(i+1)*s-.4)))]
    opvlak(h, P, doe, buiten)


def ruit_(h, v, b):
    """Een kozijn met glas dat van twee kanten te zien is."""
    V = box(*v); B = V.buffer(-b, join_style=2); pl(h, V, -2.6, 5, HOUT, [B]); pl(h, B.buffer(.2, join_style=2), -5, 1, GLAS)


def rondjes(h, v, nx, ny, u):
    """Glas in lood met ronde ruitjes."""
    x0, y0, x1, y1 = v; b, d = (x1-x0)/nx, (y1-y0)/ny; r = min(b, d)/2-.5; L = []
    for i in range(nx):
        for j in range(ny): x, y = x0+b*(i+.5), y0+d*(j+.5); L.append(Point(x, y).buffer(r, 5).difference(Point(x, y).buffer(r-1, 5))); j and L.append(box(x-.4, y-d+r-.4, x+.4, y-r+.4)); i and L.append(box(x-b+r-.4, y-.4, x-r+.4, y+.4))
    [pl(h, d, u, 1, LOOD, klein=.1) for d in delen(unary_union(L))]


def randglas(h, v, u, hart=1):
    """Glas in lood met een rand van kleine ruitjes en een rond middenstuk, of met dwarsroeden."""
    x0, y0, x1, y1 = v; b = 6.; m, k = (x0+x1)/2, (y0+y1)/2; L = [box(x0+b-.4, y0, x0+b+.4, y1), box(x1-b-.4, y0, x1-b+.4, y1), box(x0, y0+b-.4, x1, y0+b+.4), box(x0, y1-b-.4, x1, y1-b+.4)]; n, w = round((y1-y0)/8), round((x1-x0)/8)
    for i in range(1, n): y = y0+(y1-y0)*i/n; L += [box(x0, y-.35, x0+b, y+.35), box(x1-b, y-.35, x1, y+.35)]
    for i in range(1, w): x = x0+(x1-x0)*i/w; L += [box(x-.35, y0, x+.35, y0+b), box(x-.35, y1-b, x+.35, y1)]
    if hart: r = (x1-x0)/2-b-1.6; L += [Point(m, k).buffer(r, 10).difference(Point(m, k).buffer(r-1.2, 10)), Point(m, k).buffer(r*.45, 8).difference(Point(m, k).buffer(r*.45-1, 8)), box(m-.4, y0+b, m+.4, k-r+.4), box(m-.4, k+r-.4, m+.4, y1-b)]
    else: L += [box(x0+b, y0+(y1-y0)*i/7-.4, x1-b, y0+(y1-y0)*i/7+.4) for i in range(1, 7)]
    [pl(h, d, u, 1, LOOD, klein=.1) for d in delen(unary_union(L))]


def zijde_213(h, soort, grens):
    """Een zijde van het wachthuisje met haar dakarm, tussen de grenzen (van, tot) langs de gevel; soort: voor, zij of dicht."""
    a_, e_ = grens; K = box(a_, -9e3, e_, 9e3); heel = a_ < -1 and e_ > 1; W = HEEL
    def p(v, u, d, mat=HOUT, gaten=(), klein=1.):
        for q in delen(h.vorm(v).intersection(K)): pl(h, q, u, d, mat, gaten, klein)
    def pk(v, b, u, d):
        for q in delen(h.vorm(v).intersection(K)): planken(h, q, b, u, d, HOUT, .7)
    def binnen(x): return a_-.1 <= x <= e_+.1
    X = (-171, -98, -45, 45, 98, 171) if soort == 'voor' else (-171, -99, -47, 47, 99, 171)
    # de wand: doorgaande stijlen, regels en vakken
    p((-W-3, 638, W+3, 652), 3, 17, N); p((-W-1, 627, W+1, 638), 1, 12)
    for x in X: p(bak_213(x, 344 if abs(x) > 150 else 330, 627, 9), 0, 10); p(bak_213(x, 626, 639, 13), 2, 6); p(bak_213(x, 352, 361, 12), 1, 6)
    for y0, y1 in ((352, 361), (412, 421), (562, 571)):
        if soort == 'voor' and y0 == 562: [p((min(s*98, s*171), y0, max(s*98, s*171), y1), .4, 9.4) for s in (-1, 1)]
        else: p((-171, y0, 171, y1), .4, 9.4)
    for x in X:
        for y in (416.5, 566.5):
            if (y < 500 or soort != 'voor' or abs(x) > 90) and binnen(x): pl(h, box(x-4, y-4, x+4, y+4), 1.6, 2, KOPS); pl(h, Polygon([(x-3, y), (x, y-3), (x+3, y), (x, y+3)]), 2.4, 2)
    for a, e in zip(X, X[1:]):
        if e <= a_+1 or a >= e_-1: continue
        raam = soort == 'voor' or (soort == 'zij' and abs(a+e)/2 < 90); m = (a+e)/2
        if soort == 'voor' and abs(m) < 1:
            p((a+4.5, 361, e-4.5, 412), -3, 4, HOUT, [box(a+9, 366, e-9, 407)]); p((a+9, 366, e-9, 407), -5, 2, WIT)
            for r, u, mat in ((0, -4, HOUT), (2, -3.4, WIT)): p(Polygon(vl((a+13+r, 403-r), (a+13+r, 376), [(a+13+r, 372+r*.6), (a+20, 370+r), (m, 369.4+r)], [(e-20, 370+r), (e-13-r, 372+r*.6), (e-13-r, 376)], (e-13-r, 403-r))), u, 2, mat)
        elif raam:
            x0, y0, x1, y1 = K.intersection(box(a+4.7, 361.2, e-4.7, 411.8)).bounds; ruit_(h, (x0, y0, x1, y1), 3.4); rondjes(h, (x0+4, y0+4, x1-4, y1-4), max(2, round((x1-x0-8)/12.4)), 4, -4)
        else: pk((a, 361, e, 412), 12.6, -3, 3)
        if soort == 'voor':
            if abs(m) > 100: ruit_(h, (a+4.7, 421.2, e-4.7, 561.8), 4); randglas(h, (a+9.4, 426, e-9.4, 557), -4); pk((a, 571, e, 627), 12.6, -3, 3)
        elif raam:
            x0, _, x1, _ = K.intersection(box(a+4.7, 0, e-4.7, 1)).bounds; ruit_(h, (x0, 421.2, x1, 561.8), 4); randglas(h, (x0+5, 426.6, x1-5, 556.6), -4, 0); pk((a, 571, e, 627), 10.5, -3, 3)
            V = box(a+4.4, 571, e-4.4, 627); [p(lat((a+4, 571 if t > 0 else 627), (e-4, 627 if t > 0 else 571), 7).intersection(V), -.6-(t > 0)*.4, 3) for t in (-1, 1)]
        else: pk((a, 421, e, 562), 12.6, -3, 3); pk((a, 571, e, 627), 12.6, -3, 3)
    if soort == 'voor':
        for i in range(4):
            a = -90+45*i; e = a+45; q = [box(a+6, 433, e-6, 554), box(a+6, 561, e-6, 572).buffer(-2).buffer(2), box(a+6, 580, e-6, 625).buffer(-3).buffer(3)]; p((a+.4, 421, e-.4, 638), -2, 5, HOUT, q); p(q[0].buffer(.3), -5, 1, GLAS); p(q[1].buffer(.3), -4, 2.6); p(q[2].buffer(.3), -4, 2.6); [p(bak_213((a+e)/2+t, 588, 616, 2), -3.2, 2) for t in (-6, 6)]; p(rand_vak(a+5, 432, e-5, 555, 2), -1, 2)
        p((-1.4, 421, 1.4, 638), -.8, 3); p((-41, 420, 41, 424), .8, 4)
    # de topgevel: planken in het muurvlak, met uitgezaagde ondereinden, stijlen en een geknikte trekband
    top = Polygon([(-176, 352), (-176, 342), (-175, 341), (-59, 241.4), (0, 190.6), (59, 241.4), (175, 341), (176, 342), (176, 352)]); pk(top, 12.6, -3, 3); p(golfrand((-166, 344), (166, 344), 4.6, 12.6, 3), -1.6, 2)
    p(Polygon([(-176, 336), (0, 277), (176, 336), (176, 346), (0, 287), (-176, 346)]).intersection(top), -6, 5); p(Polygon([(-59, 240), (59, 240), (68, 249), (-68, 249)]).intersection(top), -6, 5)
    for x in X[1:-1]: p(box(x-4.5, 230, x+4.5, 352).intersection(top.buffer(-2, join_style=2)), -5.8, 4)
    p(box(-4.5, 195, 4.5, 352).intersection(top), -5.6, 4)
    # gordingen en muurplaten die het overstek dragen, met schoren op de hoeken
    for x0, y0, x1, y1, d in ((-68, 249, -58, 259, -112), (58, 249, 68, 259, -112), (-176, 352, -166, 361, -10), (166, 352, 176, 361, -10)):
        q = box(x0, y0, x1, y1).intersection(K)
        if q.area > 1: bk(h, q, 50, d)
    bk(h, box(-5, 192, 5, 203).intersection(K), -.5, -170)
    for x in (-171, 171):
        if binnen(x): dwars_h(h, x, lambda k: (pl(k, lat((-2, 412), (44, 358), 8).intersection(box(0, 350, 49, 414)), 3.6, 7.2), pl(k, lat((-2, 372), (26, 336), 6).intersection(box(0, 330, 40, 352)), 3, 6)))
    # het zichtbare raamwerk vooraan het overstek: windveren, planken met sleuven, de trekband en een hanger
    p(Polygon([(-231, 360), (-175, 338), (-59, 238), (59, 238), (175, 338), (231, 360), (229, 367), (175, 350), (56, 248), (-56, 248), (-175, 350), (-229, 367)]), 56, 6); p(Polygon([(-231, 359.4), (-175, 337.4), (-59, 237.4), (59, 237.4), (175, 337.4), (231, 359.4), (231, 362), (175, 340.4), (58, 240.6), (-58, 240.6), (-175, 340.4), (-231, 362)]), 58, 9)
    p(Polygon([(-172, 339), (0, 277), (172, 339), (172, 348.4), (0, 287), (-172, 348.4)]), 55, 5); veld = Polygon([(-56, 247), (56, 247), (164, 340), (0, 281), (-164, 340)]); pk(veld, 14.6, 52, 2)
    for i in range(-9, 10):
        x = i*14.6; y0, y1 = 252+max(0, abs(x)-56)*.862, 275+abs(x)*.36
        if y1-y0 > 14 and binnen(x) and i: p(bak_213(x, y0+4, y1-4, 2.2), 52.6, 1.2, ZWART, klein=.5)
    p(Polygon([(-6, 240), (6, 240), (6, 246), (4.4, 250), (4.4, 292), (6, 296), (2.4, 300), (4, 304), (0, 311), (-4, 304), (-2.4, 300), (-6, 296), (-4.4, 292), (-4.4, 250), (-6, 246)]), 58, 6)
    if heel: h.knop(0, 247, 4, [(0, 0), (0, 1), (1.6, 1.8), (4, 2.2)], 58, HOUT); [bol(h, 9*math.sin(t), 281-9*math.cos(t), 2.4, 5, draai=math.degrees(t), hoog=2, uit=57, mat=HOUT) for t in (math.pi/2*i+math.pi/4 for i in range(4))]
    # het dak: per arm twee knikkende schilden tot in de kilkepers, en een wolfseind boven de topgevel
    d1, d2 = -HEEL, OVER-.6
    for s in (-1, 1):
        if not (e_ > 1 if s > 0 else a_ < -1): continue
        P = [(0, d1, 187), (0, 3, 187), (s*59, d2, 238), (s*175, d2, 338), (s*175, -1, 338)]; dakschild(h, P, 13, 9, LEI, 'rond', 2.4, buiten=(s, 0)); Q = [(s*175, -1, 338), (s*175, d2, 338), (s*231, d2, 360)]; dakschild(h, Q, 13, 9, LEI, 'recht', 2.4, buiten=(s, 0)); [beschot_(h, v, (s, 0)) for v in (P, Q)]
        stok(h, (0, 3, 187), (s*59, d2, 238), 1.8, mat=LOOD); s > 0 and (stok(h, (0, d1, 187.6), (175, -1, 338), 1.4, mat=LOOD), stok(h, (175, -1, 338), (231, d2, 360), 1.4, mat=LOOD))
    P = [(-59 if a_ < -1 else 0, d2, 238), (59 if e_ > 1 else 0, d2, 238), (0, 3, 187)]; dakschild(h, P, 13, 9, LEI, 'rond', 2.4, buiten=(0, 1)); beschot_(h, P, (0, 1))
    bk(h, box(-3.4, 184.4, 3.4, 189.6).intersection(K), 4, d1, LOOD)
    hals(h, 0, 3, [(17, 204), (11, 196), (7, 184), (4.6, 170), (4.6, 164), (8, 160), (14.6, 156), (14.6, 154), (8, 150), (3.6, 147), (2.2, 130), (4.6, 125), (4.6, 121), (2, 117), (.4, 95)], LOOD, 3)


def huisje(g, c, zijden_, u=-HEEL):
    """Het wachthuisje om de as (c, u): `zijden_` = {hoek: (soort, van, tot)} met 0 voor, 90 rechts, 180 achter en 270 links."""
    for hoek, (soort, a, e) in zijden_.items(): wanden(g, c, HEEL, lambda h: zijde_213(h, soort, (a, e)), (hoek,), u)


def fig_1(g):
    A = (-999, 999); huisje(g, 449, {0: ('voor', *A), 90: ('zij', *A), 180: ('dicht', *A), 270: ('zij', *A)}); vloer_47(g, plan4(168, -HEEL), 638, 642, 449, HOUT)


def fig_1a(g): huisje(g, 1088, {0: ('zij', -999, 0), 180: ('zij', 0, 999), 270: ('voor', -999, 999)}); vloer_47(g, box(-168, 8, 0, 344), 638, 642, 1088, HOUT)


def fig_1b(g):
    huisje(g, 1090, {180: ('zij', -999, 0), 90: ('dicht', 0, 999)}); vloer_47(g, box(0, HEEL, 168, 344), 638, 642, 1090, HOUT); T = -HEEL
    for x in (4, 75, 150): bk(g, (1086+x, 642, 1094+x, 652), T, T-160); pl(g, (1086+x, 642, 1094+x, 652), T+.4, 1, KOPS)
    x = 1090+HEEL; metsel(g, x-6, 4, 11, 652, 668, 5, 12, T-11, BAK); [pl(g, v, T+.5, 1.4, KOPS) for v in ((x-10, 627, x+1, 638), (x-10, 352, x, 361), (x-9.4, 412, x-.4, 421), (x-9.4, 562, x-.4, 571), (1090, 192, 1095, 203), (x-10, 204, x-.4, 214), (x-10, 240, x-.4, 249), (x-10, 277, x-.4, 287))]


# --- Fig. 2: de loods ------------------------------------------------------------------------------
def ster_213(x, y, r):
    """De uitgezaagde figuur van de vullingen: vier lange stralen, vier ruitjes en een rond hart."""
    G = [Point(x, y).buffer(r*.09, 6)]
    for i in range(4):
        for w, V in ((45+90*i, ((.3, 0), (.72, .13), (1.22, 0), (.72, -.13))), (90*i, ((.6, 0), (.76, .09), (.92, 0), (.76, -.09)))): w = math.radians(w); p, s = math.cos(w), math.sin(w); G.append(Polygon([(x+r*(a*p-b*s), y+r*(a*s+b*p)) for a, b in V]))
        G += [Point(x+r*(.44*p-t*.14*s), y+r*(.44*s+t*.14*p)).buffer(r*.075, 5) for t in (-1, 1)]
    return G


def vak_loods(h, a, e, soort):
    """Een vak van de loodswand tussen twee stijlen: borstwering, raam met zaagwerk in de hoeken, en een vulling erboven."""
    m = (a+e)/2; planken(h, box(a, 939, e, 984), 7.4, -2, 3, HOUT, .8, a); vens(h, (a, 849, e, 933), 2.4, -1, (m,), (892,), 1.6, 3.4)
    for x, t in ((a, 1), (e, -1)): pl(h, Polygon(vl((x, 849), (x+t*15, 849), [(x+t*13, 854), (x+t*8, 855), (x+t*7, 860)], [(x+t*5, 866), (x+t*3, 866), (x, 870)])).buffer(0), .4, 2, HOUT, [Point(x+t*5, 854).buffer(2, 5)])
    v = box(a, 806, e, 843); pl(h, v, -5, 1, ZWART); pl(h, v, -1, 3, HOUT, [poort(a+3.6, e-3.6, 843, 822, 809.6)] if soort == 'boog' else ster_213(m, 824.5, 13.6))


def fig_2(g):
    c, D, k = 769.5, 320, 68.4/214.5; u = -D/2; L = [(0, 722.6), (214.5, 791)]; Y = lambda x: 722.6+k*abs(x)
    def kopgevel(h):
        for s in (-1, 1):
            X = [s*v for v in (188, 161.5, 124.5, 89.5, 55.5)]; sb = lambda a, y0, e, y1: box(min(s*a, s*e), y0, max(s*a, s*e), y1)
            for x in X: pl(h, bak_213(x, Y(x)+22, 988, 7.4), 1, 8)
            q = sb(184.3, 700, 165.2, 984); [planken(h, w, 6.4, -2, 3, HOUT, .8) for w in (q.intersection(Polygon([(0, 736), (s*200, 736+200*k), (s*200, 843), (0, 843)])), q.intersection(box(-999, 848, 999, 889)), q.intersection(box(-999, 895, 999, 933)), q.intersection(box(-999, 939, 999, 984)))]
            for y0, y1 in ((842, 848), (889, 895), (933, 939)): pl(h, sb(184.3, y0, 165.2, y1), .4, 6)
            for x0, x1, so in ((124.5, 161.5, 'ster'), (89.5, 124.5, 'boog'), (55.5, 89.5, 'ster')): a, e = sorted((s*x0, s*x1)); vak_loods(h, a+3.7, e-3.7, so)
            for y0, y1 in ((843, 849), (933, 939)): pl(h, sb(55.5, y0, 161.5, y1), .5, 6)
            pl(h, sb(52, 983, 192, 989), .5, 7); pl(h, sb(52, 988, 196, 1006), 3, 12, N); v = sb(19, 806, 51.8, 843); pl(h, v, -1, 3, HOUT, ster_213(s*35.4, 824.5, 13.6)); pl(h, v, -5, 1, ZWART)
            pl(h, lat((s*53, 871), (s*28, 846), 5).intersection(box(-52, 849, 52, 872)), 0, 4); pl(h, Polygon([(s*52, 849), (s*32, 849), (s*52, 869)]), -1.4, 2, HOUT, [Point(s*46, 855).buffer(2.6, 6)])
        pl(h, box(-55.5, 843, 55.5, 849), .5, 6); pl(h, box(-188, 799.4, 188, 806), .5, 7); [pl(h, bak_213(x, 806, 843, 4), .4, 5) for x in (-19, 19)]
        A8 = Polygon([(-15, 814), (-9, 808), (9, 808), (15, 814), (15, 835), (9, 841), (-9, 841), (-15, 835)]); pl(h, box(-17, 806, 17, 843), -1, 3, HOUT, [A8]); pl(h, A8.buffer(.3), -3, 2, WIT); pl(h, A8, .2, 2, HOUT, [A8.buffer(-1.8, join_style=2)]); [pl(h, lat((-6*math.cos(w), 824.5-6*math.sin(w)), (6*math.cos(w), 824.5+6*math.sin(w)), 1.6), -2.2+.3*i, 1.4, STAAL) for i, w in enumerate((0, math.pi/4, math.pi/2, 3*math.pi/4))]
        planken(h, Polygon([(0, 738), (184, 738+184*k), (184, 799.6), (-184, 799.6), (-184, 738+184*k)]), 8.2, -2, 3, HOUT, .8, 0)
    wanden(g, c, D/2, kopgevel, (0, 180), u)
    def langs(h):
        n = 8; b = D/n; X = [-D/2+b*i for i in range(n+1)]; [pl(h, bak_213(x, 790, 988, 7), 1, 8) for x in X[1:-1]]
        for i, (a, e) in enumerate(zip(X, X[1:])): vak_loods(h, a+3.6, e-3.6, 'boog' if i % 2 else 'ster')
        for y0, y1 in ((790, 806), (843, 849), (933, 939), (983, 989)): pl(h, box(-D/2, y0, D/2, y1), .5, 6)
        pl(h, box(-D/2-3, 988, D/2+3, 1006), 3, 12, N)
    wanden(g, c, 192, langs, (90, 270), u)
    # twee spanten met een trekbalk en een hangstijl, en de gordingen
    for d in (-D/3, -2*D/3): [bk(g, v, d+4, d-4) for v in ((c-184, 800, c+184, 807), bak_213(c, 742, 800, 7), *[Polygon([(c, 735), (c+s*184, 735+184*k), (c+s*184, 742+184*k), (c, 742)]) for s in (-1, 1)], *[lat((c+s*4, 798), (c+s*88, 741+88*k), 6) for s in (-1, 1)])]
    for x in (0, 64, 128, 180): [bk(g, box(c+s*x-3.4, Y(x)+6.6, c+s*x+3.4, Y(x)+13), 6, -D-6) for s in ((-1, 1) if x else (1,))]
    # een flauw dak van zink met roeven, een dubbele daklijst met klosjes en een rand van uitgezaagde planken
    V, A = 16, -D-16; schuin = lambda s, a, b: Polygon([(c, 722.6+a), (c+s*215, 791.2+a), (c+s*215, 791.2+b), (c, 722.6+b)])
    for s in (-1, 1):
        bk(g, schuin(s, 0, 5), V-1, A+1); bk(g, schuin(s, -1.8, -.1), V, A, STAAL)
        for i in range(12): d = V-3-(V-A-6)*i/11; bk(g, schuin(s, -4, -1.7), d+1.4, d-1.4, STAAL)
    bk(g, box(c-4, 717, c+4, 722), V+1, A-1, STAAL)
    def rand(h):
        [pl(h, strook_dak(0, L, a, b, 0), t, d) for a, b, t, d in ((1, 3.4, 3, 5), (13, 18, 2, 4), (25, 28, 2.6, 5), (3, 26, -1.4, 2))]
        for s in (-1, 1):
            hk = lambda x0, x1, a, b: Polygon([(s*x0, Y(x0)+a), (s*x1, Y(x1)+a), (s*x1, Y(x1)+b), (s*x0, Y(x0)+b)])
            for i in range(24): x = 4+8.6*i; pl(h, hk(x-1.3, x+1.3, 3.2, 14), .6, 2, klein=.5); pl(h, hk(x+3, x+5.4, 18.4, 27), .4, 2, klein=.5)
            for i in range(24): x, l = 1+8.6*i, 43 if i < 15 else 43-.8*(i-14); y = Y(x+4); pl(h, Polygon([(s*(x+.4), y+25), (s*(x+8.2), y+27.6), (s*(x+8.2), y+l-5), (s*(x+4.3), y+l), (s*(x+.4), y+l-6)]), .4-.3*(i % 2), 2)
            pl(h, Polygon(vl((s*206, 786), [(s*210, 782), (s*213, 776), (s*215, 777)], (s*215, 792), (s*217, 800), (s*214, 809), [(s*216, 818), (s*213, 827), (s*211, 826)], [(s*207, 818), (s*206, 812), (s*206, 806)])).buffer(0), 3.4, 6)
    wanden(g, c, D/2+16, rand, (0, 180), u); wanden(g, c, D/2, lambda h: [pl(h, lat((s*190, 843), (s*211, 815), 6).intersection(box(-213, 812, 213, 845)), 4, 7) for s in (-1, 1)], (0, 180), u)
    for d in (V-4, A+4): hals(g, c, d, [(4, 722), (5, 716), (3, 712), (6, 708), (3, 704), (4.4, 700), (2, 696), (3, 692), (1, 688), (.8, 670), (.4, 640)], STAAL, 3); haak_47(g, c, [(3, 706), (7, 710), (9, 716), (8, 722)], 1.4, .8, VIER, d, STAAL); haak_47(g, c, [(2, 698), (5, 700), (6.4, 705)], 1.1, .7, VIER, d, STAAL)
    vloer_47(g, box(-184, 6, 184, D-6), 1000, 1006, c, N)


# --- Fig. 3 tot 5: zaagwerk op ware grootte ----------------------------------------------------------
def breuk_(x0, x1, y, golf=1.2): return [(x0+(x1-x0)*i/12, y+golf*math.sin(i*2.1)) for i in range(13)]


def losse_planken(g, v, x0, b):
    """De figuur v, gezaagd uit staande planken van b breed."""
    for i in range(int((v.bounds[2]-x0)/b)+1): [pl(g, d, 0, 7, HOUT, klein=.6) for d in delen(v.intersection(box(x0+b*i+.2, 0, x0+b*(i+1)-.2, 9e3)))]


def fig_3(g):
    V, G = box(678, 527, 861, 538), []; tand = [(-26, 530), (-26.4, 572), (-25, 577), (-12, 577), (-16.6, 581), (-17, 585), (-14, 590), (-8, 594), (-3, 595), (0, 599)]
    for c in (708.6, 770, 830.6):
        V = V.union(Polygon([(c+x, y) for x, y in tand]+[(c-x, y) for x, y in tand[::-1]])); G += [unary_union([Point(c, 539).buffer(4, 8), Point(c-4.6, 546).buffer(3.8, 8), Point(c+4.6, 546).buffer(3.8, 8), box(c-2.4, 541, c+2.4, 549)]), unary_union([Point(c, 580).buffer(4, 10), box(c-.8, 552, c+.8, 577)])]
        for s in (-1, 1): G += [LineString(vloei([(c+s*4, 556), (c+s*8, 556), (c+s*11, 561), (c+s*17, 569)], 6)).buffer(.9), LineString(vloei([(c+s*5, 561), (c+s*6, 565), (c+s*4.4, 569)], 5)).buffer(.8)]
    losse_planken(g, V.difference(unary_union(G+[Point(x, 541).buffer(4.2, 10) for x in (739.3, 800.3)])), 678, 9.15); losse_planken(g, Polygon([*breuk_(678, 861, 492), (861, 508), (678, 508)]), 678, 9.15)
    balk(g, 678, 861, [(-7, 506), (6, 506), (6, 509), (8, 510), (8, 513), (12, 516), (12, 524), (9, 527), (-7, 527)], HOUT)


def fig_4(g):
    pl(g, Polygon([*breuk_(221, 274, 690, 2), *breuk_(274, 219, 1034, 1.6)]), 12, 40); pl(g, Polygon([(274, 720), (500, 720), (497, 727), (499, 734), (498, 742), (274, 742)]), 9, 34)
    sch = Polygon([(274, 902), (430, 742), (449, 742), (447, 750), (441, 757), (274, 930)]); pl(g, sch, 6, 28); [pl(g, lat((270, y0), (440, y1), 3).intersection(sch), 7, 2) for y0, y1 in ((911, 737), (927, 752))]
    pl(g, Polygon([(274, 742), (430, 742), (274, 902)]), -4, 8, HOUT, [Polygon(punten(t)) for t in GATEN_4])


def fig_5(g):
    r = Polygon([(1040, 889), (1044, 872), (1052, 846), (1058, 826), (1062, 814), (1070, 808), (1080, 788), (1092, 780), (1104, 768), (1118, 760), (1130, 756), (1140, 746), (1156, 736), (1172, 726), (1185, 719), (1173, 743), (1190, 728), (1207, 712), (1222, 711), (1240, 700), (1262, 692), (1262, 889)]); c, y = 1158, 757
    G = [Point(c, y).buffer(6, 10), box(c-1.3, 766, c+1.3, 834), Polygon([(c, 832), (c+8, 852), (c, 873), (c-8, 852)]), box(1118, y-1.3, 1150, y+1.3), box(1166, y-1.3, 1230, y+1.3), Polygon([(1227, y), (1238, 749.6), (1250, y), (1238, 764.4)]), Polygon([(1176, 779), (1219, 821), (1236, 850), (1249, 874), (1205, 838), (1190, 812)]), Polygon([(1140, 780), (1097, 822), (1082, 848), (1069, 872), (1110, 842), (1126, 814)])]
    for s in (-1, 1): G += [spiraal(1213, y+s*22, 14, s, s*60, 1.5, 2.4), LineString(vloei([(1222, y+s*3), (1229, y+s*9), (1230, y+s*17)], 5)).buffer(1.2), spiraal(c+s*17, 818, 11.6, s, 90+s*150, 1.4, 2.2), LineString(vloei([(c, 838), (c+s*4, 831), (c+s*8, 827)], 4)).buffer(1.1)]
    losse_planken(g, r.difference(unary_union(G)), 1040, 18.5); pl(g, Polygon([(1036, 889), (1262, 889), (1262, 910), (1032, 910), (1036, 902), (1035, 895)]), 9, 34); pl(g, Polygon([*breuk_(1262, 1318, 691, 2), *breuk_(1318, 1262, 1041, 1.6)]), 12, 40)
    K = Polygon(vl((1262, 910), (1166, 910), [(1170, 917), (1176, 922), (1181, 926)], [(1184, 933), (1187, 938), (1196, 938)], [(1203, 936), (1208, 932), (1216, 934)], [(1230, 942), (1240, 958), (1241, 974)], [(1236, 978), (1235, 986), (1239, 992)], [(1246, 991), (1250, 995), (1251, 1002)], [(1255, 1005), (1260, 1010), (1262, 1015)])).buffer(0)
    pl(g, K, 2, 10, HOUT, [Point(1206, 925).buffer(3.4, 8), *[spiraal(x, z, q, s, b, 1.3, 2) for x, z, q, s, b in ((1222, 928, 6.4, 1, 200), (1241, 928, 6.8, -1, -20), (1244, 953, 6, -1, 160), (1248, 971, 4.4, 1, 120))]])


@blad(B_213, 'Wachthuisje en hangar', (-28, 14), 1114)
def _(b, H):
    g = Gevel(b, H, B_213)
    for f in (fig_1, fig_1a, fig_1b, fig_2, fig_3, fig_4, fig_5): f(g)
