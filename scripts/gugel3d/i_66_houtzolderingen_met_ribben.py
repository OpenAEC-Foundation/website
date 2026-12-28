"""Gugel, plaat II.11: houtzolderingen met ribben. Twee zalen met een arcadengang ertussen, twee vakzolderingen met sterren van ribben en een met friezen, met de doorsneden van moerbinten, ribben en kroonlijst.

Een ribbenveld bestaat uit de ribben zelf (elk een eigen stuk hout) en per vak een lijst langs de rand met het beschot erachter. De hoogten volgen uit de doorsneden 1a, 1c, 1d, 1g en 2a tot en met 2c.
"""
from i_65_balkenzolderingen_grieks import *

B_66 = '100L'


# ---- Hulpen ----
def lat_66(p, q, w):
    """Een recht stuk rib van p naar q, w breed."""
    return LineString([p, q]).buffer(w/2, cap_style=2)


def kader_66(P, w):
    """Een gesloten kader van ribben om de lijn P, met verstek in de hoeken: per zijde een stuk."""
    n = len(P); R = [((q[0]-p[0])/math.dist(p, q), (q[1]-p[1])/math.dist(p, q)) for p, q in zip(P, P[1:]+P[:1])]; H_ = []
    for i in range(n):
        a, b = R[i-1], R[i]; m = (-(a[1]+b[1]), a[0]+b[0]); k = w/2/(m[0]*-b[1]+m[1]*b[0]); H_.append((m[0]*k, m[1]*k))
    return [Polygon([(P[i][0]+s*H_[i][0], P[i][1]+s*H_[i][1]) if t else (P[(i+1) % n][0]+s*H_[(i+1) % n][0], P[(i+1) % n][1]+s*H_[(i+1) % n][1]) for s, t in ((1, 1), (1, 0), (-1, 0), (-1, 1))]).buffer(0) for i in range(n)]


def net_66(g, stukken, vak, uit, diep=0., mat=HOUT):
    """Leg de ribben neer; een later stuk stuit tegen de eerdere. Geeft het hele net."""
    vol = Polygon()
    for s in stukken:
        for d in delen(s.intersection(vak).difference(vol.buffer(.001))):
            if d.area > .2: g.vlak(d, uit, diep if len(d.exterior.coords) < 9 else 2.6-uit, mat, klein=.2)                # een gebogen rib is dun, zodat de nerf met de bocht mee loopt
        vol = vol.union(s.intersection(vak))
    return vol.buffer(.01, join_style=2).buffer(-.01, join_style=2)


def past_66(v, w):
    """Welke zijde klapt om als langs de binnenkant van dit vak een lijst van w breed met verstek loopt? None als hij past, anders de korte zijde en zijn twee punten."""
    P = list(v.exterior.coords)[:-1]; P = P if v.exterior.is_ccw else P[::-1]; n = len(P); R = [((q[0]-p[0])/max(1e-9, math.dist(p, q)), (q[1]-p[1])/max(1e-9, math.dist(p, q))) for p, q in zip(P, P[1:]+P[:1])]; T = []
    for i in range(n): a, b = R[i-1], R[i]; m = (-(a[1]+b[1]), a[0]+b[0]); k = max(.02, m[0]*-b[1]+m[1]*b[0]); T.append((P[i][0]+m[0]*w/k, P[i][1]+m[1]*w/k))
    fout = [i for i in range(n) if (T[(i+1) % n][0]-T[i][0])*R[i][0]+(T[(i+1) % n][1]-T[i][1])*R[i][1] < .05]
    if not fout: return None
    i = min(fout, key=lambda i: math.dist(P[i], P[(i+1) % n])); bocht = lambda k: R[k-1][0]*R[k % n][0]+R[k-1][1]*R[k % n][1]; return P, i if bocht(i) > bocht((i+1) % n) else (i+1) % n


def verstek_66(v, w):
    """Het vak zonder de korte zijden die een lijst van w breed met verstek in de weg zitten; None als het niet lukt."""
    o = v
    for _ in range(40):
        f = past_66(o, w)
        if f is None: return o
        P, i = f; P = P[:i]+P[i+1:]
        if len(P) < 3: return None
        o = Polygon(P)
        if not o.is_valid or o.symmetric_difference(v).area > .02*v.area+1: return None
    return None


def rand_66(g, v, L, mat=HOUT, zak=1.):
    """De lijst langs de binnenkant van een vak; L = [(afstand uit de rand, uit), ...]. Past hij niet met verstek, dan loopt hij in treden."""
    v = Polygon([(round(x, 1), round(y, 1)) for x, y in v.simplify(.05).exterior.coords]).buffer(0)
    for d in delen(v):
        if d.area < 4: continue
        d = orient_66(d); o = verstek_66(d, L[-1][0])
        if o: rand_(g, o, L, 0, 1, mat, zak); continue
        for (a, u), (b, w) in zip(L, L[1:]):
            if b-a > .15: r = d.buffer(-a, join_style=2).difference(d.buffer(-b, join_style=2)); [g.vlak(e, max(.2, (u+w)/2), zak, mat, klein=.3) for e in delen(r)]


def orient_66(d):
    """Hetzelfde vak zonder punten die op een rechte zijde liggen, ook niet als begin van de omtrek."""
    P = list(d.exterior.coords)[:-1]; K = [q for p, q, r in zip(P[-1:]+P[:-1], P, P[1:]+P[:1]) if abs((r[0]-p[0])*(q[1]-p[1])-(r[1]-p[1])*(q[0]-p[0])) > .08*max(1e-6, math.dist(p, r))]
    return Polygon(K) if len(K) > 2 else d


def beschot_66(g, v, hoek_, w, uit=0., voeg=.3, diep=6., mat=HOUT, begin=None):
    """Planken onder een hoek (graden, 0 is liggend), afgesneden op het vak."""
    if v.area < 1: return
    c = v.centroid; q = rotate(v, hoek_, origin=c); x0, y0, x1, y1 = q.bounds; y0 = y0 if begin is None else begin; n = math.ceil((y1-y0)/w-.02)
    for i in range(n):
        for d in delen(rotate(q.intersection(box(x0-1, y0+i*w+voeg/2, x1+1, y0+(i+1)*w-voeg/2)), -hoek_, origin=c)):
            if d.area > 1.: g.vlak(d, uit, diep, mat, klein=.5)


def hoeken_66(v):
    """De hoekpunten van een vak, linksom vanaf de hoek het verst naar links boven."""
    P = list(orient_66(v).exterior.coords)[:-1]; m = v.centroid; return sorted(P, key=lambda p: math.atan2(p[1]-m.y, p[0]-m.x))


def ster_66(cx, cy, r): return [(cx-r, cy), (cx, cy-r), (cx+r, cy), (cx, cy+r)]


# ---- 1: twee zalen met een arcadengang ----
KROON_1 = [(0, 13.6), (.8, 13), (.9, 5), (2, 4.6), (2.4, 3), (4.2, 2.4), (5.6, 1.6), (5.7, 0)]
RAND_1_ = [(0, 3.6), (.5, 3.4), (.7, 2.8), (1.3, 1.9), (1.5, 1), (2.4, .5), (2.5, 0)]
OPEN_1 = ((99.4, 540), (652, 983))


def moerbint_66(g, x0, x1, y0, y1, U, eind, tanden=0):
    """De onderkant van een moerbint tussen twee traveeen, met op beide einden een korte onderbalk op klosjes."""
    g.vlak((x0, y0, x1, y1), U, 0, HOUT)
    a, b = (y0+3.8, y1-3.8) if y1-y0 > 12 else (y0, y1-4) if y0 < 200 else (y0+4, y1)
    for s, x in ((1, x0), (-1, x1)):
        p, q = sorted((x, x+s*(eind-8))); g.vlak((p, a, q, b), U+6, -U+.2, HOUT); p, q = sorted((x+s*(eind-7.8), x+s*eind)); g.vlak((p, a+.6 if y0 > 111 else a, q, b-.6 if y1 < 459 else b), U+3.6, -U+.2, HOUT)
        for k in range(5 if tanden else 0): t = x+s*(6.2+7.3*k); [g.vlak((t-1.9, c-1.4, t+1.9, c+1.4), U+3, -U+.2, HOUT, klein=.5) for c in (a-1.6, b+1.6) if y0 < c < y1]


def zaal_1(g):
    X0, X1 = OPEN_1[0]; [g.vlak((X0, 110+117*k, X1, 227+117*k), -2, 8, HOUT) for k in range(3)]
    boven = [lat_66((132.6, 120), (132.6, 279), 2.6), lat_66((508, 120), (508, 279), 2.6)]; onder = [lat_66((132.6, 297), (132.6, 453), 2.6), lat_66((508, 297), (508, 453), 2.6)]
    for a, b in ((99, 132), (508.6, 541)): boven += [lat_66((a, y), (b, y), 2.6) for y in (156.8, 241.2)]; onder.append(lat_66((a, 374.6), (b, 374.6), 2.6))
    O = [320-115.6, 320.6, 320.6+115.4]
    for c in O:
        boven += kader_66([(c-16.4, 157.6), (c+16.4, 157.6), (c+40.8, 182), (c+40.8, 217.2), (c+16.4, 241.4), (c-16.4, 241.4), (c-40.8, 217.2), (c-40.8, 182)], 2.6)+[lat_66((c+s*16.4, a), (c+s*16.4, b), 2.6) for s in (-1, 1) for a, b in ((120, 156.8), (242.2, 279))]
    for a, b in ((133.8, O[0]-40), (O[0]+40, O[1]-40), (O[1]+40, O[2]-40), (O[2]+40, 507)): boven += [lat_66((a, y), (b, y), 2.6) for y in (182, 217.2)]
    for c in (207.4, 321, 436):
        onder += kader_66([(c-29.2, 345.4), (c+29.2, 345.4), (c+29.2, 404.2), (c-29.2, 404.2)], 2.6)+[lat_66((c, a), (c, b), 2.6) for a, b in ((297, 344.4), (405.2, 453))]
    for a, b in ((133.8, 178.6), (236.2, 292.2), (349.8, 407.2), (464.8, 507)): onder.append(lat_66((a, 374.6), (b, 374.6), 2.6))
    for y0, y1, R in ((120.4, 278.4, boven), (296.6, 452.6, onder)):
        vak = box(X0, y0, X1, y1); binnen = box(X0+5.6, y0+5.6, X1-5.6, y1-5.6); rand_66(g, vak, KROON_1); N_ = net_66(g, R, binnen, 4.6, 1.8)
        for v in delen(binnen.difference(N_)):
            if v.area < 20: continue
            rand_66(g, v, RAND_1_, zak=1.8); q = v.buffer(-2.4, join_style=2); c = v.centroid
            if 134 < c.x < 507: beschot_66(g, q, 0, 6.6, 0, .9, 1.8, begin=y0+5.6+6.6*math.floor((q.bounds[1]-y0-5.6)/6.6))
            else: g.vlak(q, 0, 1.8, HOUT); p = q.buffer(-3, join_style=2); rand_66(g, p, [(0, 1.4), (1, 1.4), (2, .6), (2.1, .3)], zak=-.1); g.vlak(p.buffer(-2, join_style=2), .9, -.2, HOUT)
    for a, b in ((110, 120.4), (278.4, 296.6), (452.6, 461)): moerbint_66(g, X0, X1, a, b, 13.6, 46.6, 1)


def gang_1(g):
    X0, X1 = 552, 638; g.vlak((X0, 110, X1, 461), -1.2, 8, HOUT)
    for a, b in ((540.6, 551.4), (638.6, 651.4)): g.vlak((a, 110, b, 461), 20, 8, WIT)               # de arcademuren
    for y0, y1, c in ((122, 279, 200.6), (297.6, 453.4, 375)):
        vak = box(X0, y0, X1, y1); m = 593.4; ruit = Polygon(ster_66(m, c, 17.6)); V = [box(a, p, b, q).difference(ruit.buffer(3.6, join_style=2)) for a, b in ((555.8, 589.4), (597.4, 631.2)) for p, q in ((y0+6.6, c-3), (c+3, y1-6.6))]
        fries = vak.difference(unary_union([*V, ruit])); S_ = [box(X0, y0, X1, y0+6.6), box(X0, y1-6.6, X1, y1), box(X0, y0, 555.8, y1), box(631.2, y0, X1, y1), box(589.4, y0, 597.4, y1), box(X0, c-3, X1, c+3), fries]; net_66(g, [s.intersection(fries) for s in S_], vak, 1.8, .9)
        for v in V: k = v.centroid; rand_66(g, v, [(0, 1.7), (.8, 1.2), (1.4, .3), (1.5, .1)], zak=.9); beschot_66(g, v.buffer(-1.4, join_style=2), 45 if (k.x < m) == (k.y < c) else -45, 5.4, 0, .9, 1.1)
        rand_66(g, ruit, [(0, 3), (1.4, 3.4), (2.4, 3.2), (4, 1.6), (5, 1.2), (5.1, .4)], zak=.9); g.vlak(ruit.buffer(-4.9, join_style=2), .4, .9, HOUT); g.vlak(ruit.buffer(-6.6, join_style=2), 1.4, -.3, HOUT)
    for a, b in ((110, 122), (279, 297.6), (453.4, 461)):
        g.vlak((X0, a, X1, b), 9, 0, HOUT); p, q = (a+3.4 if a > 111 else a), (b-3.4 if b < 460 else b); g.vlak((X0, p, X1, q), 13, -8.8, HOUT)


def zaaltje_1(g):
    X0, X1 = OPEN_1[1]; M = 816.6; [g.vlak((X0, 110+117*k, X1, 227+117*k), -1, 8, HOUT) for k in range(3)]
    for y0, y1, c, acht in ((119.6, 277.6, 199, 0), (297, 451.4, 374.6, 1)):
        vak = box(X0, y0, X1, y1); binnen = box(X0+5, y0+5.6, X1-5, y1-5.6); rand_66(g, vak, [(d*.88 if i else 0, u) for i, (d, u) in enumerate(KROON_1)]); r = 33.6
        P = [(M-r, c-r), (M+r, c-r), (M+r, c+r), (M-r, c+r)] if not acht else [(M-14, c-r), (M+14, c-r), (M+r, c-14), (M+r, c+14), (M+14, c+r), (M-14, c+r), (M-r, c+14), (M-r, c-14)]
        ring = ring_65(M, c, 8, 12.4); R = [ring, *kader_66(P, 3), lat_66((M, y0), (M, c-10), 3), lat_66((M, c+10), (M, y1), 3), lat_66((X0, c), (M-10, c), 3), lat_66((M+10, c), (X1, c), 3)]; N_ = net_66(g, R, binnen, 4.6, .8)
        g.vlak(ring_65(M, c, 9.2, 11.2), 5.6, -4.4, HOUT); g.knop(M, c, 8, 'k1.4+1.6 r1 h2-1 k3+1.6', .4, HOUT)
        for v in delen(binnen.difference(N_).difference(Point(M, c).buffer(9))):
            if v.area < 20: continue
            rand_66(g, v, RAND_1_, zak=.8); k = v.centroid; q = v.buffer(-2.4, join_style=2)
            if abs(k.x-M) < 30 and abs(k.y-c) < 30: g.vlak(q, .6, .8, HOUT); g.vlak(q.buffer(-1.8, join_style=2), 1.5, -.4, HOUT); continue
            s = -1 if k.x < M else 1; vlak_ = v.buffer(-6.4, join_style=2); rand_66(g, q, [(0, 1.2), (4, 1.2)], zak=.8); g.vlak(vlak_, 0, .8, HOUT)
            ya, yb = vlak_.bounds[1], vlak_.bounds[3]; n = round((yb-ya+5.2)/10.6)                      # de voorste planken, met een schuine kant die telkens even ophoudt
            for i in range(n):
                y = ya+2.6+i*(yb-ya-5.2)/(n-1); rij = delen(vlak_.intersection(box(X0, y-2.5, X1, y+2.5)))
                if not rij: continue
                a, _, b, _ = max(rij, key=lambda e: e.area).envelope.bounds; b = min(b, *(vlak_.intersection(box(X0, w, X1, w+.1)).bounds[2] for w in (y-2.5, y+2.4))) if s < 0 else b; a = max(a, *(vlak_.intersection(box(X0, w, X1, w+.1)).bounds[0] for w in (y-2.5, y+2.4))) if s > 0 else a
                p, e = ((a, y), (b, y)) if s < 0 else ((b, y), (a, y)); L = b-a; Z = [(0, 7, 1), (7, 31, 0), (31, 41, 1), (41, 100, 0), (100, 111, 1), (111, 137, 0), (137, 200, 1)]; Z = [(f, min(h, L), w) for f, h, w in Z if f < L-.5]; Z[-1] = (*Z[-1][:2], 1); zones_64(g, p, e, [(-2.5, .2), (-1.4, 1.1), (1.4, 1.1), (2.5, .2)], 1.1, Z, .1)
    for a, b in ((110, 119.6), (277.6, 297), (451.4, 461)): moerbint_66(g, X0, X1, a, b, 13.6, 38)


@terug_65(20)
def fig_1(g): zaal_1(g); gang_1(g); zaaltje_1(g)


# ---- 1a tot en met 1g: moerbinten en ribben in doorsnede ----
KLOS_1 = [(523.4, 609.2), (523.4, 616), (528.4, 616), (529.4, 618), (528, 620), (525.4, 620.6), (525, 623), (527, 626), (532, 628), (537, 630.6), (538.4, 634), (536.4, 637), (535.6, 638.6), (537, 640), (544.4, 640), (544.4, 609.2)]


def moer_66(g, c, top, d, D, lijst_, plaat, planken_):
    """Een moerbint in doorsnede: twee trekbinten met de schoor van het sprengwerk ertussen, klossen, bouten, zijplanken en onderplaten. Maten links van de as `c`, vanaf de bovenkant `top`."""
    s2 = lambda v: (v, om_64(c, v)); b_ = lambda x0, y0, x1, y1: [(c-x0, top+y0), (c-x1, top+y0), (c-x1, top+y1), (c-x0, top+y1)]
    g.vlak((c-22.4, top, c+22.4, top+plaat[0]), -.4, D-8, HOUT)                                       # de schoor, met de nerf overlangs
    for v in (b_(57.6, 0, 22.6, 108), b_(66.4, 41.6, 57.8, 53.4), b_(66.4, 87, 57.8, 108)):
        for w in s2(v): kops_63(g, w, D)
    for w in s2([(c-72, top+d), (c-66.6, top+d), (c-66.6, top+98), (c-68, top+97.6), (c-68.6, top+95.4), (c-72, top+94)]): g.vlak(w, 0, 60, HOUT)
    for w in s2([(c-65.6, top+108.4), (c-22.6, top+108.4), (c-22.6, top+114.6), (c-65.6, top+114.6), (c-66.6, top+113.4), (c-66.4, top+111.6), (c-65, top+110.8), (c-66.4, top+110)]): g.vlak(w, .4, 40, HOUT)
    for w in s2(lijst_): kops_63(g, w, D)
    for y in (26, 73):                                                                               # bouten door beide trekbinten
        for w in s2(b_(64.4, y, 57.8, y+13.6)): g.vlak(w, -14, 30, STAAL)
        g.vlak((c-68, top+y+4, c+68, top+y+10), -20, 26, STAAL)
    for w in s2(b_(28, 114.8, 22.6, plaat[0])): kops_63(g, w, D)
    g.vlak([(c-27, top+plaat[0]+.2), (c+27, top+plaat[0]+.2), (c+28, top+plaat[0]+2), (c+28, top+plaat[0]+4.4), (c+26.6, top+plaat[0]+6), (c-26.6, top+plaat[0]+6), (c-28, top+plaat[0]+4.4), (c-28, top+plaat[0]+2)], .4, 40, HOUT)
    for v in planken_:
        for w in s2(v): kops_63(g, w, 40)


def fig_1a(g):
    moer_66(g, 572.4, 494, 30.6, 122, [(476.5, 500.2), (500, 500.2), (500, 536.8), (496.6, 536.8), (496.4, 533.6), (495, 531), (494.6, 528), (491, 527), (490.4, 524.6), (491, 522.4), (493.4, 520.6), (494, 517), (490, 513.6), (485.8, 513.4), (485.6, 509.4), (484, 508.8), (482.6, 504.4), (477, 503.8)], (153.2,), [[(472, 494), (484, 494), (484, 500), (472, 500)]])
    for v in (KLOS_1, om_64(572.4, KLOS_1)): g.vlak(v, -50, 74, HOUT)


def fig_1d(g):
    moer_66(g, 926.6, 751, 31.6, 122, [(829.8, 763.6), (854.4, 763.6), (854.4, 793), (849.6, 793), (847.8, 790.4), (849, 787.8), (847.4, 786), (846, 782), (842, 777.4), (838.6, 775.8), (838.2, 772.2), (833.8, 771.2), (830.6, 767.4)], (152,), [[(826.4, 751), (838.4, 751), (838.4, 757), (826.4, 757)], [(817.6, 757.3), (838.4, 757.3), (838.4, 763.2), (820, 763.2), (817.6, 761)]])
    v = [(879, 865.8), (898.4, 865.8), (898.4, 884), (893.8, 884), (893.6, 880.6), (888.6, 879.6), (884.6, 875.6), (883, 870), (879, 869.6)]; [kops_63(g, w, 60) for w in (v, om_64(926.6, v))]


def krul_66(g, x, y, r, s, u, a=90): steel(g, rol_(x, y, r, s, a, 1.6, .2), 1.6, .9, u, 1.2, HOUT); g.knop(x, y, r*.22, 'k1+1 r.6', u, HOUT)


def fig_1b(g):
    X1 = 469; metsel_64(g, (68, 485, 125, 662), 8.05, 28, 0, 130); U = -26
    kops_63(g, [(125.2, 500.2), (148, 500.2), (148, 503.6), (144, 504), (142, 508.6), (140.8, 509.4), (140.6, 513.4), (138, 514), (134, 518), (132.8, 522), (135, 524.4), (135, 527), (131.6, 529), (131, 531), (129.4, 533.6), (129, 536.8), (125.2, 536.8)], 50); g.vlak((140, 494, X1, 500), 0, 60, HOUT); kops_63(g, (125.2, 494, 139.8, 500), 40, -.4)
    P = [(500.2, 24), (503.6, 23.6), (504, 17.4), (508.6, 15.6), (509.2, 14), (513.6, 14), (514, 10), (518, 7), (520.6, 6.6), (522.4, 9), (524.8, 9.6), (527, 9), (528, 5.6), (531, 5), (533.6, 3.6), (536.8, 3.4), (536.9, 0), (587.6, 0), (589.6, -3.4), (591.6, -4), (592, -5.4), (602.4, -5.4)]
    balk_63(g, (125.2, 0), (X1, 0), [(y, u+U) for y, u in P], zak=126)
    balk_63(g, (125.2, 0), (X1, 0), [(y, u+U) for y, u in ((602.6, -9), (604, -6.6), (606, -5.8), (608, -6.6), (609, -8.6))], [(602.6, 21), (605, 17), (609, 14.6)], None, -5.8+U, 120)
    V = U-44.6; g.vlak([(125.2, 609.2), (436, 609.2), (436, 621), (429, 626), (425, 624.8), (420, 626), (414, 632), (408.6, 638.6), (403, 641), (397, 640.8), (393, 642.4), (389.6, 643), (387.4, 645.6), (386.8, 647.4), (125.2, 647.4)], V, 100, HOUT)
    balk_63(g, (125.2, 0), (384.4, 0), [(y, u+V) for y, u in ((647.6, -2.4), (649, -.4), (651, 0), (653, -1.6))], [(647.6, 18), (650, 14), (653, 12.6)], None, V, 100)
    krul_66(g, 401.4, 632.4, 7.4, 1, V)
    for x in (162.2, 214.7, 267.2, 319.4, 372): balk_63(g, (x-12.2, 0), (x+12.2, 0), [(y, 544.6-x_+V) for y, x_ in ((609.2, 523.4), (616, 523.4), (616.1, 528.4), (618, 529.4), (620.4, 525.4), (623, 525), (626, 527), (628, 532), (630.6, 537), (634, 538.4), (637, 536.4), (638.6, 535.6), (640, 537))], zak=-V-.2)


def fig_1f(g):
    X0 = 678; metsel_64(g, (966, 484, 1025, 662), 8.1, 28, 0, 130); U = -26
    kops_63(g, [(965.8, 504.8), (941, 504.8), (942, 508.4), (945, 512), (949.6, 513.6), (951.4, 514), (951.4, 518), (953.4, 518.4), (957, 522), (959, 526), (960, 528.2), (960, 536), (965.8, 536)], 50); g.vlak((X0, 493, 951, 499.4), 0, 60, HOUT); g.vlak((900, 499.6, 951, 505), .4, 30, HOUT); kops_63(g, (951.2, 493, 965.8, 504.6), 40, -.4)
    balk_63(g, (X0, 502.4), (899.8, 502.4), [(-2.8, -4), (0, -4), (2.8, -6.6)], None, [(-2.8, 52), (0, 52), (2.8, 49)], -4, 50)
    P = [(505, 24), (508.6, 23.4), (512, 20.4), (514, 16), (518, 15.4), (520, 11), (524, 7.6), (527.6, 6), (529, 4.6), (530, 6.4), (532.6, 6.8), (535.6, 5), (535.8, 0), (587, 0), (589.4, -3.6), (591, -4), (591.4, -5.6), (602.4, -5.6)]
    balk_63(g, (X0, 0), (965.8, 0), [(y, u+U) for y, u in P], zak=126)
    balk_63(g, (X0, 0), (965.8, 0), [(y, u+U) for y, u in ((602.6, -9), (604, -6.6), (606, -5.8), (608, -6.6), (609, -8.6))], None, [(602.6, 23), (605, 19), (609, 17.6)], -5.8+U, 120)
    V = U-44.4
    P = [(0, 609.2), (19, 609.2), (19, 613), (15, 613.2), (14.6, 616), (12.8, 619), (9.8, 621.6), (6.8, 623.4), (4.8, 624.4), (4.8, 628), (0, 628)]    # de kwartronde lijst onder langs, met verstek om de kop
    g.zet(HOUT, 5, [965.8, -V, 731, -V, 731, 100], 0, [round(w, 1) for u, y in P for w in (u, g.H-y)])
    g.vlak([(731, 609.2), (965.8, 609.2), (965.8, 646), (812.4, 646), (809.8, 645), (806, 649), (800, 650.8), (790, 649.6), (760, 641.6), (752, 640), (748, 640.6), (746, 643), (737, 643), (734, 638.4), (731, 637)], V, 100, HOUT)
    balk_63(g, (812.6, 0), (965.8, 0), [(y, u+V) for y, u in ((646.2, -2.4), (648, -.4), (650, 0), (652, -1.6))], [(646.2, 30), (649, 27), (652, 25.4)], [(646.2, 23), (649, 19), (652, 17.6)], V, 100)
    krul_66(g, 803, 641.6, 7, -1, V); g.vlak([(819, 652), *[(824+5*math.cos(math.radians(a)), 652-5*math.sin(math.radians(a))) for a in range(170, 5, -20)], (829, 652)], V+1.2, -V, HOUT)


def fig_1c(g):
    c, D = 217, 54; Y = (108, 152, 200.8, None, 232.6, 281, 322, 365, 408, 450, 461)
    for a, b in zip(Y, Y[1:]):
        if a and b: kops_63(g, (51.6, a+.2, 58, b-.2), D)
    m = lambda v: ([(x, c+d) for x, d in v], [(x, c-d) for x, d in v])
    kops_63(g, [(58.2, c-25), (61, c-25), (62, c-22), (64.4, c-19.4), (66.6, c-18.6), (66.6, c+18.6), (64.4, c+19.4), (62, c+22), (61, c+25), (58.2, c+25)], D); kops_63(g, (66.8, c-3.9, 93.4, c+3.9), D)
    for v in m([(66.8, 4.1), (84.8, 4.1), (84.8, 7.6), (82.4, 10.4), (79, 8.8), (75, 9.4), (72.6, 12.6), (71.6, 17), (66.8, 17)]): kops_63(g, v, D)
    balk_63(g, (0, 108), (0, 461), [(x, u-D) for x, u in ((58.2, 25), (61.4, 25), (62.4, 22), (66.6, 18.6), (66.7, 17), (71.8, 17), (73, 12.6), (75.4, 9.4), (79.4, 8.8), (82.8, 10.4), (85.2, 7.6), (85.3, 3.9), (93.6, 3.9))], zak=D+20); g.vlak((43.4, 108, 51.4, 461), -6, D+12, HOUT)


def fig_1g(g):
    c, D = 196, 56
    for a, b in ((129, 178), (214, 263), (292, 335), (364, 407), (436, 461)): kops_63(g, [(1026, b-3), (1027.6, b), (1032.3, b), (1032.3, a), (1027.6, a), (1026, a+3)], D)
    for a, b in ((108, 136), (256, 299), (328, 371), (400, 443)): kops_63(g, (1032.6, a, 1038.8, b), D)
    m = [(1025.8, 24), (1022, 23), (1019.4, 20), (1018, 16), (1017.8, 15.2), (1012.4, 15.2), (1011.4, 10.4), (1008, 7.4), (1003.6, 6), (1002.4, 4.4), (998, 4.2), (995.4, 2.8), (994, 0)]
    kops_63(g, [(x, c+d) for x, d in m[:4]]+[(x, c-d) for x, d in m[:4][::-1]], D); kops_63(g, [(x, c+d) for x, d in m[4:]]+[(x, c-d) for x, d in m[4:-1][::-1]], D)
    balk_63(g, (0, 108), (0, 461), [(x, u-D) for x, u in m[::-1]], zak=D+20); g.vlak((1039, 108, 1049.4, 461), -6, D+12, HOUT); [g.vlak((a, 108, b, 461), -D-u, 20, HOUT) for a, b, u in ((1025.8, 1032.4, 0), (1032.5, 1038.9, 3))]


# ---- 2: eikenhouten zoldering met een achthoek ----
KROON_2_ = [(0, 27.4), (1.2, 27.4), (1.4, 26), (2.8, 25), (3, 22.8), (5.2, 21.8), (5.3, 20.7), (11.8, 20.7), (12, 21.8), (13, 22.7), (13.9, 22.7), (14, 15), (14.8, 12.8), (16.6, 10.4), (19.4, 8.2), (23.2, 6.7), (23.3, 6), (24.8, 6), (24.9, 3.6), (25.6, 3.4), (26, 2.2), (27.6, 1.6), (27.7, 0)]
RAND_2_ = [(0, 3.6), (.8, 3.5), (1, 2.7), (1.6, 2), (2.8, 1.6), (2.9, .7), (3, .1)]


@terug_65(27.4)
def fig_2(g):
    cx, cy = 248, 854.8; vak = box(68.6, 677, 427.4, 1032.6); rand_66(g, vak, KROON_2_, zak=4); binnen = vak.buffer(-24.8, join_style=2); w = 1.9
    acht = [(204.6, 785.6), (291.4, 785.6), (318, 811.6), (318, 898), (291.4, 924), (204.6, 924), (178, 898), (178, 811.6)]; R = kader_66(acht, 4.8); S = lambda x, y: [(cx+s*(x-cx), cy+t*(y-cy)) for s, t in ((1, 1), (-1, 1), (1, -1), (-1, -1))]
    for a, b in (((204.6, 745.6), (291.4, 745.6)), ((204.6, 964), (291.4, 964)), ((139.4, 811), (139.4, 898.6)), ((356.6, 811), (356.6, 898.6))): R.append(LineString([a, b]).buffer(w/2, cap_style=3))
    for p, q in (((204.6, 745.6), (204.6, 787)), ((139.4, 811), (180, 811)), ((86, 700), (204.6, 745.6)), ((90, 692), (139.4, 811))): R += [lat_66(a, b, w) for a, b in zip(S(*p), S(*q))]
    R += [lat_66((cx, 700), (cx, 745.6), w), lat_66((cx, 964), (cx, 1010), w), lat_66((92, cy), (139.4, cy), w), lat_66((356.6, cy), (404, cy), w)]
    N_ = net_66(g, R, binnen, 6, 1); [g.vlak(k, 8.6, -5.8, HOUT) for k in kader_66(acht, 2)]
    for v in delen(binnen.difference(N_)):
        if v.area < 20: continue
        c = v.centroid; dx, dy = c.x-cx, c.y-cy; rand_66(g, v, RAND_2_, zak=1); q = v.buffer(-2.8, join_style=2)
        if abs(dx) < 4 and abs(dy) < 4:                                                              # het middenvak: een paneellijst met doek erin
            r = Polygon([(212, 804), (284, 804), (298.8, 819), (298.8, 890.6), (284, 905.6), (212, 905.6), (197.2, 890.6), (197.2, 819)]); A, B = hoeken_66(q), hoeken_66(r.buffer(-3, join_style=2)); net_66(g, [Polygon([A[k], A[(k+1) % 8], B[(k+1) % 8], B[k]]) for k in range(8)], q, 0, 1); rand_66(g, r, [(0, 2.4), (1.6, 2.4), (1.8, 2), (3.6, 1), (5.4, .7), (5.6, .2)], zak=0); g.vlak(r.buffer(-3.2, join_style=2), .3, .8, WIT)
        elif abs(dx) < 4 or abs(dy) < 4: g.vlak(q, .3, 1, WIT)                                        # de rechthoekige panelen, ook met doek
        elif abs(abs(dx)-abs(dy)) < 12: beschot_66(g, q, 45 if dx*dy > 0 else -45, 12, 0, .2, 1)     # de vezels langs de diagonaal
        else: beschot_66(g, q, 0 if abs(dy) > abs(dx) else 90, 12, 0, .2, 1)                          # de vezels langs de muur


def rib_2(g, c, y, D, los=1):
    """De kleine rib in doorsnede: een tong met een rondstaf en aan weerszijden een geprofileerde lat; y is de onderkant van het beschot."""
    kraal = [(6, y+40.6), (7.4, y+44), (7, y+49), (4, y+52.6), (-4, y+52.6), (-7, y+49), (-7.4, y+44), (-6, y+40.6)]
    if los: kops_63(g, (c-5.8, y+.2, c+5.8, y+14.8), D)
    kops_63(g, [(c-6, y+(17.4 if los else .2)), (c+6, y+(17.4 if los else .2)), *[(c+a, b) for a, b in kraal]], D)
    v = [(c+6.2, y+.2), (c+17, y+.2), (c+20, y+3), (c+26.4, y+6), (c+32.4, y+6.4), (c+32.4, y+14.2), (c+25.4, y+15), (c+19.4, y+19.4), (c+15.6, y+25), (c+13.8, y+31), (c+6.2, y+31)]; return [v, om_64(c, v)]


def rib_loop_2(g, x0, x1, y, U, groot=0):
    """De rib die achter de doorsnede langs loopt."""
    P = [(y+.2, 24), (y+3, 26), (y+6, 32.4), (y+14.2, 32.4), (y+15, 25.4), (y+19.4, 19.4), (y+25, 15.6), (y+31, 13.8), (y+31.1, 6), (y+41, 6), (y+44, 7.4), (y+49, 7), (y+52.6, 4)]; P = P if not groot else [(a, b+(12 if b > 7.5 or a < y+31 else 12.4)) for a, b in P]+[(y+52.7, 6), (y+60, 7), (y+64, 13), (y+68, 13), (y+71, 7.4), (y+74, 6.4)]
    for Q in ([p for p in P if p[0] <= y+31], [p for p in P if p[0] > y+31]): balk_63(g, (x0, 0), (x1, 0), [(a, b+U) for a, b in Q], zak=-U+2)


def fig_2a(g):
    D = 70; g.vlak((440, 677.2, 699, 694), -8, D, HOUT); g.vlak([(458.2, 694.2), (650.6, 694.2), (650.6, 732.8), (625, 732.8), (567.8, 789.8), (549.4, 789.8), (549.4, 861.8), (458.2, 861.8)], 0, 60, HOUT); g.vlak((458.4, 739, 522, 752), .6, -.2, HOUT)
    g.vlak((447.4, 694.2, 458, 883.8), 0, 64, HOUT); g.vlak((447.4, 884, 458, 1013), .4, 64, HOUT); g.vlak((458.2, 862, 549.4, 874), .4, 60, HOUT)
    g.vlak([(549.6, 790), (567.6, 790), (567.6, 891), (560.4, 891), (559.6, 886), (556, 882.6), (549.6, 881.6)], .4, 64, HOUT)
    kops_63(g, [(567.8, 790), (625, 733), (650.6, 733), (650.6, 752), (640, 752.8), (630, 754.8), (620, 758.4), (611, 763.4), (603, 770), (595.6, 778.4), (589.4, 788), (584, 799), (580, 811), (578, 822), (577.8, 826.6), (567.8, 826.6)], 90)
    v = rib_2(g, 657, 694, 64, 0); kops_63(g, v[0], 64); rib_loop_2(g, 664, 699, 694, -62)
    kops_63(g, [(458.2, 874.2), (493, 874.2), (493, 880), (487.4, 881.4), (485, 885), (484, 891), (475.6, 892), (477, 894), (481, 895.6), (483, 900.4), (481.6, 907), (477, 913.4), (470, 918), (462, 920), (458.2, 920.4)], 60); kops_63(g, [(458.2, 920.6), *[(464+5.8*math.cos(math.radians(a)), 925.4-5.6*math.sin(math.radians(a))) for a in range(50, -140, -20)], (458.2, 929.6)], 60)
    kops_63(g, [(447.4, 1013.2), (467.6, 1013.2), (467.6, 1019), (463, 1019.6), (462.4, 1021.4), (465.8, 1022), (467, 1025), (465, 1029), (459, 1031), (456.4, 1033.6), (455, 1037), (447.4, 1037)], 60)


def fig_2b(g):
    g.vlak((712, 677.2, 805, 694), -8, 70, HOUT); [kops_63(g, v, 64) for v in rib_2(g, 762.6, 694, 64)]; rib_loop_2(g, 712, 805, 694, -62)


def fig_2c(g):
    c, y, D = 669, 849, 64; g.vlak((598, 832.4, 728, y), -8, 70, HOUT); g.vlak((735.4, 832.4, 807, y), -8, 70, HOUT)
    g.vlak((c-18.2, y+.2, c+18.2, y+18.6), .4, 30, HOUT); v = [(c+18.6, y+.2), (c+30, y+.2), (c+36, y+4), (c+44.2, y+6.8), (c+44.2, y+13.4), (c+35.4, y+15), (c+29.6, y+21), (c+26, y+31), (c+18.6, y+31)]; z = [(c+6.6, y+18.8), (c+18.4, y+18.8), (c+18.4, y+41), (c+19.4, y+45), (c+17.6, y+50.6), (c+14, y+52.6), (c+10, y+52.6), (c+6.6, y+49)]
    for w in (v, om_64(c, v), z, om_64(c, z)): kops_63(g, w, D)
    kops_63(g, [(c-6.4, y+31), (c+6.4, y+31), (c+6.4, y+57), (c+8, y+62), (c+13, y+65), (c+13, y+68), (c+8, y+71), (c+6.6, y+74), (c-6.6, y+74), (c-8, y+71), (c-13, y+68), (c-13, y+65), (c-8, y+62), (c-6.4, y+57)], D)
    rib_loop_2(g, 598, 728, y, -78, 1); rib_loop_2(g, 735.4, 807, y, -98, 1); kops_63(g, [(762, y+.4), (794.6, y+.4), (794.6, y+3.6), (789, y+6), (783, y+12), (777, y+17.6), (770, y+19), (770, y+22.6), (753.6, y+22.6), (753.6, y+6), (762, y+6)], 46)
    balk_63(g, (770, 0), (807, 0), [(a, b-46) for a, b in ((y+.4, 20), (y+3.6, 20), (y+6, 14.6), (y+12, 8.4), (y+17.6, 2.4), (y+19, -4.6), (y+22.6, -4.6))], zak=60)


# ---- 3: ribben met gedraaide druipers ----
@terug_65(34)
def fig_3(g):
    cx, cy = 289, 1276.6; vak = box(68.6, 1056.2, 509.4, 1497); KROON_3 = [(0, 34), (5.8, 34), (6, 31), (7, 28), (10, 24.6), (13.6, 23), (13.8, 21.6), (16, 21.6), (16.2, 19), (19, 17), (22, 16.4), (22.2, 15), (24.2, 15), (24.4, 12), (26.4, 9), (30.6, 7.4), (30.8, 9), (33.4, 9), (33.6, 7), (35.2, 6), (35.4, 5.4)]
    rand_66(g, vak, KROON_3, zak=2); binnen = vak.buffer(-35.2, join_style=2); w = 3.4; r = 183; k = 100.4; h = 41.8
    R = kader_66([(cx-r, cy-r), (cx+r, cy-r), (cx+r, cy+r), (cx-r, cy+r)], w)+[lat_66((cx+s*k, cy-r), (cx+s*k, cy+r), w) for s in (-1, 1)]+[lat_66((cx-r, cy+s*k), (cx+r, cy+s*k), w) for s in (-1, 1)]
    q = r+h; R += [lat_66((cx+s*q*0+s*-r, cy+t*h), (cx+s*h, cy-t*r), w) for s in (1, -1) for t in (1, -1)]
    N_ = net_66(g, R, binnen, 10.6, 1); L = [(0, 7), (1.4, 6.8), (1.7, 5.4), (2.6, 4), (4, 3.4), (4.2, 1.8), (5.4, 1.2), (5.5, .1)]
    for v in delen(binnen.difference(N_)):
        if v.area < 40: continue
        rand_66(g, v, L, zak=1); c = v.centroid; i = v.buffer(-5.3, join_style=2)
        if abs(c.x-cx) < 4 and abs(c.y-cy) < 4:                                                      # de achthoek met de rozet
            b = v.buffer(-3.8, join_style=2); rand_66(g, b, [(0, 4), (1.6, 4.6), (2.4, 3.8), (4, 3.2), (5, 2), (7, 1.6), (8.6, 1), (8.7, .1)], zak=.6); o = (289, 1276); beschot_66(g, i.difference(Point(o).buffer(47, quad_segs=16)), 90, 17, 0, .3, 1)
            g.knop(*o, 48.4, 'k2+2 r1.4 h1.6-1 r15-.2 k1.4+1.6 r1.6 h2-1.4 r2 k1.4+1 h3-1.4', 0, HOUT); g.knop(*o, 8.4, 'k2+2 r1.4 h2-1.6 k2+1.4', .4, HOUT)
            for a in range(0, 360, 45): e = math.radians(a); g.vlak(lat_66((o[0]+8*math.cos(e), o[1]+8*math.sin(e)), (o[0]+18.4*math.cos(e), o[1]+18.4*math.sin(e)), 1.6), 3.2, -.2, HOUT, klein=.3)
        elif min(abs(c.x-cx), abs(c.y-cy)) > 120:                                                    # de vier hoekvakken met een verheven paneel
            rand_66(g, i.buffer(1.2, join_style=2), [(0, 3), (1.4, 3.4), (2, 2.6), (4, 2), (5, 1), (6.6, .8), (6.7, .1)], zak=.6); g.vlak(i, 0, 1, HOUT); p = i.buffer(-9, join_style=2); g.vlak(p, 1.2, -.2, HOUT); g.vlak(p.buffer(-1.8, join_style=2), 2, -1, HOUT)
        else: beschot_66(g, i, 0 if i.bounds[2]-i.bounds[0] > i.bounds[3]-i.bounds[1] else 90, 14, 0, .3, 1)
    for x, y in [(cx+s*k, cy+t*k) for s in (1, -1) for t in (1, -1)]+[(cx, cy-r+h), (cx, cy+r-h), (cx-r+h, cy), (cx+r-h, cy)]: g.knop(x, y, 10, 'r1.4+3 h1.4-1 k2.4+3.4 r.8 h1.6-1.4 k2.4+6 r.1', 8, HOUT, -4)


# ---- 4: ribben met smalle friezen erlangs ----
@terug_65(30)
def fig_4(g):
    cx, cy = 777, 1251.8; vak = box(531.6, 1007.2, 1022.6, 1496.6); KROON_4 = [(0, 30), (4.2, 30), (4.4, 28), (6.4, 27.4), (6.6, 25), (8.4, 21), (12, 18.6), (13.4, 18.4), (13.6, 17), (16, 17), (16.2, 15.6), (18, 15), (18.2, 14), (23, 13), (27, 10), (30.8, 8.6), (31, 10), (33.4, 10), (33.6, 8)]
    rand_66(g, vak, KROON_4, zak=2); binnen = vak.buffer(-33.4, join_style=2); w = 4; r, i_, k = 209, 179.6, 125; q = 26.6; d = 24.6; o = 62
    R = kader_66([(cx+s*r, cy+t*r) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], w)+kader_66([(cx+s*i_, cy+t*i_) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], w)+[lat_66((cx+s*r, cy+t*r), (cx+s*i_, cy+t*i_), w) for s in (1, -1) for t in (1, -1)]
    cirkel = [ring_65(cx, cy, o-w/2, o+w/2).intersection(Polygon([(cx, cy), *[(cx+99*math.cos(math.radians(a+t)), cy+99*math.sin(math.radians(a+t))) for t in (0, 22.5, 45)]])) for a in range(0, 360, 45)]
    for s in (1, -1):
        for t in (1, -1): x, y = cx+s*k, cy+t*k; R += kader_66([(x-q, y-q), (x+q, y-q), (x+q, y+q), (x-q, y+q)], w)
    for x, y in ((cx+k, cy), (cx-k, cy), (cx, cy+k), (cx, cy-k)): R += kader_66(ster_66(x, y, d), w)
    R += cirkel; stuk = [(k+q, i_), (d, k-q)]
    for s in (1, -1):
        for t in (1, -1):
            for a, b in stuk: R += [lat_66((cx+s*a, cy+t*k), (cx+s*b, cy+t*k), w), lat_66((cx+t*k, cy+s*a), (cx+t*k, cy+s*b), w)]
        for a, b in ((k+d, i_), (o, k-d)): R += [lat_66((cx+s*a, cy), (cx+s*b, cy), w), lat_66((cx, cy+s*a), (cx, cy+s*b), w)]
    N_ = net_66(g, R, binnen, 9, 1); L = [(0, 6.4), (1.2, 6.2), (1.4, 5), (2.4, 3.6), (3.6, 3), (3.8, 1.6), (3.9, 1.5)]
    for v in delen(binnen.difference(N_)):
        if v.area < 40: continue
        c = v.centroid; rand_66(g, v, L, zak=1); midden = math.dist((c.x, c.y), (cx, cy)) < 5; i = v.buffer(-3.7, join_style=2); p = v.buffer(-7.4, join_style=2) if not midden else Point(cx, cy).buffer(50, quad_segs=16)
        p = p.buffer(-.8, join_style=2).buffer(.8, join_style=2)
        if not midden: rand_66(g, i, [(0, 1.6), (3.7, 1.6)], zak=1) if not p.is_empty else net_66(g, [i], i, 1.6, 1); beschot_66(g, p, 0 if p.is_empty or p.bounds[2]-p.bounds[0] >= p.bounds[3]-p.bounds[1] else 90, 26, 0, .3, 1); continue
        glad(g, lambda: g.vlak(i.difference(p), 1.6, 1, HOUT)); g.vlak(p, 0, 1, HOUT)                                # de bloem: acht grote bladen, kleine ervoor en een hart met acht spaken
        for a in range(0, 360, 45):
            draai = lambda P, a=a: rotate(Polygon([(cx+x, cy+y) for x, y in P]), a, origin=(cx, cy))
            vorm = rotate(unary_union([Point(cx+36.2, cy).buffer(13.2, quad_segs=10), box(cx+15, cy-5, cx+16, cy+5)]).convex_hull.intersection(Polygon([(cx, cy), (cx+60, cy-24.4), (cx+60, cy+24.4)])), a, origin=(cx, cy))
            for r0, r1, u in ((.2, 3, 2.6), (3, 4.4, 4.2)): glad(g, lambda: g.vlak(vorm.buffer(-r0).difference(vorm.buffer(-r1)), u, -.2, HOUT, klein=.3))
            glad(g, lambda: g.vlak(vorm.buffer(-4.4), 2, -.2, HOUT)); e = math.radians(a); g.knop(cx+21.6*math.cos(e), cy+21.6*math.sin(e), 5, 'k1.6+4.8 r1 h1.4-.6 r.6', 0, HOUT); glad(g, lambda: g.vlak(draai([(8.6, -1.5), (11.6, -1.4), (14.4, -4), (15.6, -3.4), (15, 0), (15.6, 3.4), (14.4, 4), (11.6, 1.4), (8.6, 1.5)]), 5, -4.6, HOUT, klein=.3))
        g.knop(cx, cy, 20.8, 'k1.6+6.6 r1.4 h1.6-2 r8-.2 k1.4+1.8 r1.4 h1.6-1 k2.8+1.6', 0, HOUT)


@blad(B_66, 'Houtzolderingen met ribben', (-22, 20), 1573, -1)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_1a, fig_1b, fig_1c, fig_1d, fig_1f, fig_1g, fig_2, fig_2a, fig_2b, fig_2c, fig_3, fig_4): f(g)
