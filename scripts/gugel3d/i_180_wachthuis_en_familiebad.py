"""Gugel, plaat IV.42: het wachthuis van de tram te Arnhem en een familiebad op palen in het water, met de plattegrond en twee details.

Het wachthuis staat een keer in de maten van fig. 1, het voorvlak op diepte 0 en t als afstand daarachter; fig. 1a is de voorste helft over de lengte
doorgezaagd en fig. 1b de achterste helft, beide een kwartslag gedraaid. Het badpaviljoen en het beschot zijn op de maat van de details 2b en 2c
getekend en staan verkleind in fig. 2."""
from i_161_tuinhuis import *
from i_158_woon_en_tuinhuis import delen_h
from i_169_kegelbaan import knip_x, leg_x, eigen, los_kopie
from shapely.affinity import scale as rek_

B_180, WATER, KOPER_ = '214L', 6, 23
C1, HB, DP, NK, W2_ = 450.5, 202.5, 445., 236., 2**-.5                  # fig. 1: hart, halve breedte, diepte, de lijn waar de dakvlakken elkaar snijden


# ---- Hulpfuncties ----
def stel(g, M, D, a=-9e3, e=9e3):
    """Zet losse stukken, getekend op een eigen blad, met de matrix M neer; wat voorbij x = a of x = e ligt wordt afgezaagd."""
    for w in (knip_x(D, a, e) if a > -9e3 or e < 9e3 else D): g.b.d.append({'g': [los_kopie(w)], 'm': [round(float(v), 5) for v in M]})


def wand_m(c, u, hoek, ver):
    """De matrix van een staand vlak rond de as (c, u): de voorkant wijst naar `hoek` (0 voor, 90 rechts) en ligt `ver` van de as; x = 0 ligt op het hart."""
    t = math.radians(hoek); p, s = math.cos(t), math.sin(t); return [p, -s, 0, c+ver*s, s, p, 0, -u-ver*p, 0, 0, 1, 0]


def langs(h, x0, x1, P, mat=HOUT, k0=0., k1=0.):
    """Een lijst P = [(y, uit), ...] van x0 tot x1; k0 en k1 zijn het verstek van de einden (x per maat naar achteren)."""
    h.zet(mat, 1, round(x0, 2), round(x1, 2), [round(v, 2) for y, u in P for v in (-u, h.H-y)], *((round(k0, 4), round(k1, 4), 0) if k0 or k1 else ()))


def ringvlak(x, y, r, d, n=10): return Point(x, y).buffer(r, quad_segs=n).difference(Point(x, y).buffer(r-d, quad_segs=n))


def delen_naad(h, v, b, uit, dik=3., mat=HOUT, naad=1.2, rug=1.4):
    """Staande delen met een open naad en een dunne plank erachter."""
    delen_h(h, v, b, uit, dik, mat, naad); bk(h, h.vorm(v).buffer(-.2, join_style=2), uit-dik-.05, uit-dik-rug, mat)


# ---- Fig. 1: het wachthuis ----
VOOR_, ACHTER_ = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0], [-1, 0, 0, 2*C1, 0, -1, 0, DP, 0, 0, 1, 0]


def lang_m(s, r): return [0, -s, 0, C1+s*r, 1, 0, 0, 0, 0, 0, 1, 0]      # het staande vlak langs het huis op afstand r van het hart; x is t
def dak_m(g, s): return [0, -s*W2_, -s*W2_, C1+s*W2_*g.H, 1, 0, 0, 0, 0, -W2_, W2_, g.H-NK-W2_*g.H]  # het dakvlak: x is t, y de afstand onder de nok
def dakpunt(x, p=0.): return NK+abs(x-C1)+p*2**.5                       # hoogte van een lijn p onder het dakvlak


def lood_180(h, v, u):
    """Glas in lood: zeshoekige ruiten in verspringende rijen, met smalle ruitjes ertussen en een dubbele rand."""
    q = h.vorm(v); x0, y0, x1, y1 = q.bounds; L, R = [], []
    for d in (3.4, 6.8): a, b, c, e = q.buffer(-d, join_style=2).bounds; L += [[(a, b), (c, b)], [(a, e), (c, e)], [(a, b), (a, e)], [(c, b), (c, e)]]
    bin_ = q.buffer(-6.8, join_style=2); a, b, c, e = bin_.bounds; n = max(1, round((c-a)/16)); sx = (c-a)/n; m = max(1, round((e-b)/12)); sy = (e-b)/m; w, k = sx*.235, sy*.5
    for j in range(m):
        for i in range(-1, n+1):
            x, y = a+(i+.5+(j % 2)/2)*sx, b+(j+.5)*sy; Z = [(x, y-k), (x+w, y-k*.5), (x+w, y+k*.5), (x, y+k), (x-w, y+k*.5), (x-w, y-k*.5)]
            R += [[p, r] for p, r in zip(Z, Z[1:]+Z[:1])]+[[(x+w, y+t*sy*.14), (x+sx-w, y+t*sy*.14)] for t in (-1, 1)]+[[(x+sx/2, y+t*sy*.14), (x+sx/2, y+t*sy*.5)] for t in (-1, 1)]
    for i in range(1, 6): y = y0+(y1-y0)*i/6; L += [[(x0, y), (x0+3.4, y)], [(x1-3.4, y), (x1, y)]]
    for S, vak in ((L, q), (R, bin_)):
        for p in S:
            for d in delen(LineString(p).buffer(.42, cap_style=2).intersection(vak)): bk(h, d, u, u-.8, LOOD, klein=.2)


def stijl_1(h, x, y0, y1, b=9., u=0., d=12.):
    """Een stijl met afgeschuinde kanten tussen de volle stukken waar regels aankomen."""
    y = y0
    for a, e in ((456, 512), (614, 633), (668, 689.5)):
        if e <= y0 or a >= y1: continue
        a, e = max(a, y0), min(e, y1); a > y+1 and paal(h, (x, y), (x, a), b-.8, u-.3, u-d, 1.8); bk(h, (x-b/2, a, x+b/2, e), u, u-d); y = e
    y1 > y+1 and paal(h, (x, y), (x, y1), b-.8, u-.3, u-d, 1.8)


def onder_1(h, x0, x1):
    """De borstwering: waterlijst, delen met een ronde kop, regel en een geschulpte strook boven de dorpel; binnen een vlak beschot."""
    langs(h, x0, x1, [(614.5, -1), (616, 2.4), (619, 2.4), (620.4, 1), (624, 1), (625.4, 3), (628.4, 3), (630, .4), (633, -.6), (633, -9), (614.5, -9)]); n = max(1, round((x1-x0)/10.4)); s = (x1-x0)/n
    for i in range(n): a = x0+i*s; bk(h, poort(a+.4, a+s-.4, 671.5, 637, 634.2), -2.6, -5.4)
    bk(h, (x0, 633.2, x1, 670.9), -5.6, -7); langs(h, x0, x1, [(671, -1.4), (672.4, 0), (677.6, 0), (679, -1.4), (679, -9), (671, -9)])
    m = max(1, round((x1-x0)/11.4)); s = (x1-x0)/m; S = unary_union([box(x0, 679.2, x1, 682)]+[Polygon([(x0+i*s+.3, 681.6), (x0+i*s+.3, 684), (x0+(i+.24)*s, 687.6), (x0+(i+.76)*s, 687.6), (x0+(i+1)*s-.3, 684), (x0+(i+1)*s-.3, 681.6)]) for i in range(m)]); bk(h, S, -1.4, -3.4); bk(h, (x0, 679.2, x1, 689.4), -4, -9)
    delen_h(h, (x0, 634, x1, 670.8), 11.4, -9.4, 2.2)


def schoor_1(h, x0, x1):
    """De uitgezwenkte hoekblokjes onder de bovenregel."""
    for s, x in ((1, x0), (-1, x1)): bk(h, [(x+s*p, y) for p, y in ((0, 461), (8, 461), (8, 468), (6.4, 471), (7.6, 474), (8.6, 479), (6.8, 484), (4.4, 487), (3.4, 493), (2.4, 499), (0, 501))], .5, -1.9)


def schouder(a, y0, e, y1, r=9.):
    """Een ruit met ronde bovenhoeken."""
    return unary_union([box(a, y0+r, e, y1), box(a+r, y0, e-r, y0+r+2), Point(a+r, y0+r).buffer(r, quad_segs=6), Point(e-r, y0+r).buffer(r, quad_segs=6)])


def raam_1(h, x0, x1):
    """Een raam met een kapje, ronde schouders en glas in lood."""
    gl = schouder(x0+6.5, 480, x1-6.5, 609); bk(h, (x0, 461, x1, 614.4), -2, -9, HOUT, [gl]); bk(h, gl.buffer(2).difference(gl), -.8, -1.9); bk(h, gl.buffer(.2), -6.6, -7.2, GLAS); lood_180(h, gl, -5.8)
    langs(h, x0+9, x1-9, [(461.4, -1.9), (461.4, 5), (463.4, 6), (465, 6), (466.6, 3.6), (470, 3), (473, 1), (475, .6), (475, -1.9)]); schoor_1(h, x0, x1)


def kruisvak_1(h, x0, x1):
    """Een dicht vak: staande delen met een kruis van schoren erop en een ruit op de kruising."""
    delen_naad(h, (x0, 461, x1, 614.4), 9.4, -4.4, 2.4, naad=.9); m, y = (x0+x1)/2, 538.; vak = box(x0, 461, x1, 614.4)
    houtnet(h, [wentel_(box(m-8, y-8, m+8, y+8), 45), *[LineString([(m-s*(x1-x0)*.54, y-83), (m+s*(x1-x0)*.54, y+83)]).buffer(4.2, cap_style=2) for s in (1, -1)]], -.4, -4.2, binnen=vak); delen_h(h, vak, 11.4, -9.4, 2.2)


def deur_1(h, x0, x1):
    """De dubbele deur met spiegelruiten: per vleugel een ruit met ronde schouders en twee paneelen."""
    m = (x0+x1)/2; bk(h, (x0, 461, x1, 478), -2, -10); langs(h, x0+18, x1-18, [(460.6, -1.9), (460.6, 6), (463, 7.4), (465.4, 7.4), (467, 4.6), (472, 3.6), (475, 1.4), (478, 1), (478, -1.9)]); schoor_1(h, x0, x1)
    for a, e in ((x0, x0+7), (x1-7, x1)): bk(h, (a, 478, e, 689.4), -2, -10)
    for a, e in ((x0+7.3, m-.4), (m+.4, x1-7.3)):
        gl = schouder(a+7, 481, e-7, 609); c = (a+e)/2; P = [box(a+5, 628, c-2.6, 670), box(c+2.6, 628, e-5, 670)]
        bk(h, (a, 478.2, e, 689), -3.4, -8.6, HOUT, [gl, *P]); bk(h, gl.buffer(1.8).difference(gl), -2, -3.3); bk(h, gl.buffer(.2), -5.8, -6.4, GLAS); langs(h, a+3, e-3, [(612.6, -3.3), (614, -1.8), (616, -1.8), (618, -3.3)])
        for p in P: bk(h, p.buffer(.2, join_style=2), -6, -8); h.omlijst(p.bounds, leden_neg('o2.4+1.6'), -5, 1, HOUT, 1); bk(h, p.buffer(-5, join_style=2), -4.6, -5.9); bk(h, p.buffer(-8, join_style=2), -3.8, -4.5)
    paal(h, (m, 479), (m, 689), 7, -1, -3.3, 1.2); h.knop(m+9, 600, 2., 'o1.2+2.4 r.7', -3.2, KOPER_)


def top_1(h, klok):
    """De topgevel: delen achter een raamwerk met een halfronde boog; aan de voorkant het opengewerkte veld met de klok."""
    V = Polygon([(C1-201, 451), (C1-201, dakpunt(C1+201, 2.8)), (C1, NK+4), (C1+201, dakpunt(C1+201, 2.8)), (C1+201, 451)]); boven = box(0, 300, 999, 450.8); schijf_ = lambda r: Point(C1, 451).buffer(r, quad_segs=20).intersection(boven); vak = box(C1-93, 363, C1+93, 450.8)
    delen_naad(h, V.difference(schijf_(76)), 8.7, -5, 2.4, naad=.8); dicht = [box(C1+s*97.5-4.6, 330, C1+s*97.5+4.6, 452) for s in (-1, 1)]
    spaak = [LineString([(C1+math.cos(t)*77, 451-math.sin(t)*77), (C1+math.cos(t)*112, 451-math.sin(t)*112)]).buffer(3.4, cap_style=2).intersection(vak) for t in (math.radians(a) for a in (28, 57, 123, 152))]
    B = [box(C1-4.5, NK+4, C1+4.5, 354.5), box(C1-93, 354.5, C1+93, 363), schijf_(79).difference(schijf_(72)), *[LineString([(C1+s*a, b), (C1+s*c, d)]).buffer(3.5, cap_style=2) for s in (-1, 1) for a, b, c, d in ((4, 315, 93, 393), (102, 405, 166, 460))]]
    vol = houtnet(h, B+spaak, 0, -4.8, binnen=V.difference(unary_union(dicht)))
    for r0, r1, u in ((79, 76, 1), (74, 71.9, .8)): bk(h, schijf_(r0).difference(schijf_(r1)), u, -.2)
    for d in delen(vak.difference(unary_union([schijf_(79.2), vol.buffer(.2), *dicht]))):                 # het zaagwerk in de zwikken
        if d.area < 30: continue
        k = d.buffer(-2.8, join_style=2); bk(h, d, -1.4, -3.4, HOUT, [k])
        for e in delen(k):
            if e.area < 20: continue
            p = e.representative_point(); r = min(7., math.sqrt(e.area/math.pi)*.62); s = 1 if p.x > C1 else -1; q = e.exterior.interpolate(e.exterior.project(Point(p.x-s*99, p.y+60))); h.krul(p.x, p.y, r, -3, 2, s, 90, HOUT, 1.3); steel(h, [(p.x-s*r*.9, p.y+r*.2), (q.x, q.y)], 1.2, .8, -2.6, 1, HOUT)
    if not klok: delen_naad(h, schijf_(75.8), 8.7, -5, 2.4, naad=.8); return
    veld = schijf_(71.8).difference(Point(C1, 410).buffer(19.4, quad_segs=10)); sx, sy = 7.5, 6.6
    for i in range(12):                                                 # de opengewerkte plaat, in stroken van gat tot gat
        a, b = 450.8-(i+1)*sy, 450.8-i*sy; G = [Polygon([(x-2.5, y), (x, y-2.5), (x+2.5, y), (x, y+2.5)]) for j, y in ((i, b), (i+1, a)) for x in (C1+(k+(j % 2)/2)*sx for k in range(-10, 11))]
        for d in delen(veld.intersection(box(0, a, 999, b)).difference(unary_union(G))): bk(h, d, -3.4, -4.6)
    bk(h, ringvlak(C1, 410, 20.5, 3), 1.6, -5); bk(h, ringvlak(C1, 410, 19.4, 1.2), 2.4, 1.6); bk(h, Point(C1, 410).buffer(17.7, quad_segs=10), -1.2, -5, WIT)
    for i in range(12): b = .8 if i % 3 else 1.3; bk(h, wentel_(box(C1-b, 393.8, C1+b, 398.8), 30*i, origin=(C1, 410)), -.7, -1.15, ZWART)
    for a, l, b, u in ((62, 13.4, .7, -.1), (-38, 9.4, 1.1, -.5)): bk(h, wentel_(Polygon([(C1-b, 412.4), (C1-b*.6, 410-l), (C1+b*.6, 410-l), (C1+b, 412.4)]), a, origin=(C1, 410)), u, u-.4, ZWART)
    h.knop(C1, 410, 1.6, [(0, 0), (.4, .8), (1.6, 1)], -.2, STAAL); bk(h, (C1-19, 393, C1+19, 431), -8.6, -19)                     # de kast van het uurwerk


def gevel_1(h, voor):
    """De voor- of achterwand met de topgevel; de hoekstijlen horen bij deze wand."""
    for s in (-1, 1): stijl_1(h, C1+s*197.5, 456.2, 689.5, 10); stijl_1(h, C1+s*97.5, 358, 689.5, 9)
    X = [(C1-192.5, C1-102), (C1-93, C1+93), (C1+102, C1+192.5)]
    for a, e in X: bk(h, (a, 451, e, 460.9), -.2, -11); langs(h, a, e, [(451.6, -.1), (451.6, 2), (454, 2.4), (455.4, 1), (458.6, .8), (459.6, -.1)])
    for a, e in (X[0], X[2]): raam_1(h, a, e); onder_1(h, a, e)
    if voor: deur_1(h, *X[1])
    else:
        stijl_1(h, C1, 461, 689.5, 9)
        for a, e in ((C1-93, C1-4.5), (C1+4.5, C1+93)): kruisvak_1(h, a, e); onder_1(h, a, e)
    top_1(h, voor)


def zijwand_1(h):
    """Een zijwand met vier vakken: een kruis, twee ramen en weer een kruis."""
    for t in (113.5, 222.5, 331.5): stijl_1(h, t, 456.2, 689.5, 10)
    for i, (a, e) in enumerate(((12, 108.5), (118.5, 217.5), (227.5, 326.5), (336.5, DP-12))): bk(h, (a, 456.2, e, 460.9), -.4, -10); (raam_1 if i in (1, 2) else kruisvak_1)(h, a, e); onder_1(h, a, e)


def dakvlak_1(h):
    """Een dakschild met leien, beschot, sporen, windveren en de zinken nok met een golvende rand."""
    V = Polygon([(-64, 355), (-64, 96), (4, 0), (DP-4, 0), (DP+64, 96), (DP+64, 355)]); leien(h, V, 22, 8, 'recht', LEI)
    for i in range(31): d = V.intersection(box(-99, i*11.7+.3, 999, min(355, (i+1)*11.7-.3))); d.area > 1 and bk(h, d, -.2, -2.6)
    for t in (-52, 5, 113.5, 222.5, 331.5, DP-5, DP+52): bk(h, V.intersection(box(t-3.6, 6, t+3.6, 351)), -2.8, -10.6)
    for a, e in ((-64.6, -61), (DP+61, DP+64.6)): bk(h, [(a, 94), (e, 91), (e, 357), (a, 357)] if a < 0 else [(a, 91), (e, 94), (e, 357), (a, 357)], .2, -12)
    bk(h, (-60.6, 351.4, DP+60.6, 355), -2.8, -8)
    G = Polygon([(8, 1), *[(8+i*(DP-16)/88, 17.4+2.2*math.cos(2*math.pi*i/8)) for i in range(89)], (DP-8, 1)]); bk(h, G, 2.4, 1.6, LOOD); [bk(h, (x-.55, 1, x+.55, 16), 3.3, 2.4, LOOD) for x in (11+i*(DP-22)/62 for i in range(63))]


def kap_1(h, half):
    """Het wolfseind boven het overstek met de regel eronder."""
    r = 0 if half else 68; dakschild(h, [(C1-68, 64, 304), (C1+r, 64, 304), (C1, -4, NK)], 22, 8, LEI, 'recht', 2.4, buiten=(0, 1), beschot=HOUT); bk(h, (C1-66, 303.6, C1+(0 if half else 66), 310.6), 62.8, 57)


def gording_1(h, y0, y1, b):
    """Een gording met uitgezaagde koppen en de schoren die het overstek en het midden dragen; x is t."""
    kop_ = [(3, 0), (0, 2.6), (1.8, 5), (.4, 7.6), (3, 10)]; bk(h, [(-60+p, y0+(y1-y0)*q/10) for p, q in kop_]+[(DP+60-p, y0+(y1-y0)*q/10) for p, q in kop_[::-1]], b/2, -b/2)
    for s, o in ((1, 0), (-1, DP)):
        f = lambda t: o+s*t; schoor = lambda t0, z0, t1, z1, a, e: bk(h, LineString([(f(t0), z0), (f(t1), z1)]).buffer(4, cap_style=2).intersection(box(min(f(a), f(e)), y1, max(f(a), f(e)), 700)), 3.7, -3.7)
        schoor(-49, y1-3, 3, y1+52, -70, -.3); schoor(9, y1+47, 58, y1-3, 12.3, 80); [bal(h, f(-44.6+i*5.4), 0, y1+8.6+i*5.7, 1.5, HOUT) for i in range(8)]


def spits_1(g, u, vaan):
    """De loden nokspits: een zwenkende voet, een lantaarntje en de ijzeren stang met een windvaan (vaan = hoek) of drie sprieten."""
    romp(g, C1, 4, [(4.6, 216), (4.8, 228), (6.6, 238), (11, 245.4), (18.6, 252.6)], LOOD, 0, u); romp(g, C1, 4, [(6.4, 205.6), (8.8, 208.6), (9.8, 211.4), (7.4, 214.4), (4.7, 216.6)], LOOD, 0, u)
    for a in (45, 135, 225, 315): t = math.radians(a); x, w = C1+6*math.sin(t), u+6*math.cos(t); lig(g, x-1, x+1, w+1, w-1, 189, 206, LOOD)
    romp(g, C1, 4, [(1, 179.6), (3.6, 181.6), (5.2, 185), (5.6, 190)], LOOD, 0, u); hals(g, C1, u, [(1.6, 206), (1.6, 190)], LOOD, 1); hals(g, C1, u, [(6, 180.8), (6, 179.4), (1.1, 178.4), (1, 150), (.7, 122), (.1, 119)], STAAL, 1)
    if vaan is not None:
        V = [box(-24, 152.2, 17, 153.8), Polygon([(-7, 141.8), (27, 141.8), (17, 152.1), (15.4, 152.1), (15.4, 149), (21, 143.4), (-7, 143.4)]), *[Polygon([(x, 149.4), (x+1.6, 149.4), (x+5, 152.1), (x+5, 153.9), (x+1.6, 156.6), (x, 156.6), (x+3, 153)]) for x in (-28,)]]
        straal(g, C1, lambda h: [bk(h, d, .7, -.7, STAAL, klein=.2) for d in V], (vaan,), u); hals(g, C1, u, [(1.8, 157), (1.8, 139)], STAAL, 1)
    else:
        def spriet(h): steel(h, [(0, 176), (1.6, 164), (5, 152), (9.6, 144), (15, 138)], .9, .6, 0, 1, STAAL); bal(h, 15.4, 0, 137.6, 1.8, STAAL)
        straal(g, C1, spriet, (0, 90, 180, 270), u); bal(g, C1, u, 138, 1.7, STAAL)


def nok_1(h):
    """De nokgording met zijn schoren en de zinken kam op de nok."""
    bk(h, (10, 252, DP-10, 264), 4.6, -4.6); langs(h, 13, DP-13, [(243.6, -7.4), (237, -2.6), (225.4, -1.8), (224, -2.6), (222.8, 0), (224, 2.6), (225.4, 1.8), (237, 2.6), (243.6, 7.4)], LOOD)
    for s, o in ((1, 0), (-1, DP)): bk(h, LineString([(o+s*10, 308), (o+s*56, 262)]).buffer(4, cap_style=2).intersection(box(12.3, 264, DP-12.3, 400)), 3.7, -3.7)


def huis_1(g, deel='heel'):
    """Het wachthuis: heel, de voorste helft doorgezaagd over de lengte (1a) of de achterste helft (1b)."""
    m = DP/2; a, e = {'heel': (-99, DP+99), '1a': (-99, m), '1b': (m, DP+99)}[deel]; half = deel == '1a'
    if deel != '1b': stel(g, VOOR_, eigen(g, lambda h: gevel_1(h, 1)), -9e3, C1 if half else 9e3); kap_1(g, half); spits_1(g, -6, 180 if half else 90)
    if not half: stel(g, ACHTER_, eigen(g, lambda h: (gevel_1(h, 0), kap_1(h, 0)))); spits_1(g, 6-DP, None)
    for s in ((-1,) if half else (-1, 1)):
        stel(g, lang_m(s, HB), eigen(g, zijwand_1), a, e); stel(g, dak_m(g, s), eigen(g, dakvlak_1), a, e)
        for r, y0, y1 in ((97.5, 348, 358), (198, 446, 456)): stel(g, lang_m(s, r), eigen(g, lambda h: gording_1(h, y0, y1, 9)), a, e)
    stel(g, lang_m(1, 0), eigen(g, nok_1), a, e)
    if not half:                                                        # de vloer en de fundering
        lig(g, C1-HB-3.5, C1+HB+3.5, 4 if deel == 'heel' else -m, -DP-4, 689.6, 700, N); lig(g, C1-HB, C1+HB, 0 if deel == 'heel' else -m, -DP, 700.1, 703, N); return
    P = Polygon([(-4, 689.6), (m, 689.6), (m, 708), (17, 708), (17, 700), (-4, 700)]); voet = [17+(m-17)*i/3 for i in range(4)]
    for p, q in zip(voet, voet[1:]): P = P.difference(poort(p+3, q-3, 712, 708, 700.4))
    def grond(h):
        bk(h, P, 0, -HB-3.5, BETON); stenen_h(h, [box(-1, 700.3, 16, 736)], 5.1, 11.4, 0, 9, BAK, .6, 700.3); bk(h, (-.6, 700.3, 15.6, 736), -9.8, -HB+.4, MORTEL)
        for t in voet[1:]: x = min(t, m-3.4); [bk(h, v, -.2, -HB, STAAL) for v in ((x-3.4, 717, x+3.4, 718.6), (x-.8, 709.5, x+.8, 716.9), (x-3.4, 708.2, x+3.4, 709.4))]
    stel(g, lang_m(1, 0), eigen(g, grond)); stenen_h(g, [box(C1-HB, 700.3, C1-9.6, 736)], 5.1, 11.4, 1.6, .3, BAK, .6, 700.3)


def fig_1(g): huis_1(g)


def fig_1a(g): leg_x(g, eigen(g, lambda h: huis_1(h, '1a')), -90, (C1+HB, 0), (839, 0))


def fig_1b(g): leg_x(g, eigen(g, lambda h: huis_1(h, '1b')), -90, (C1+HB, 0), (839, 0))


# ---- Fig. 2b: het achthoekige paviljoen, op de maat van het detail ----
AP, T8 = 443., math.tan(math.pi/8)                                      # afstand van de as tot het vlak van de stijlen
WH = AP*T8                                                              # halve breedte van een zijde
ZUIL = [(12, 352), (14, 350), (16, 346), (15, 341), (12, 339), (9, 338), (8, 334), (8.5, 332), (11, 329.6), (8.5, 327), (14, 318), (13.4, 315), (15.5, 313), (17.6, 305), (18, 298), (17.4, 290), (16, 282), (14, 279.6), (14.4, 278), (9, 266), (11.6, 263), (11.4, 260.4), (7.6, 258), (8, 251), (12, 248), (11.6, 245.6), (10, 243.6), (11, 237)]


def dak_2b(h, a, e, k0, k1):
    """Een dakschild van overlappende planken met de lijsten van de dakvoet, in verstek aan beide einden."""
    n = 20; du, dy = (AP+76)/n, 168/n; top = 1-(e-a)/(k0-k1)               # tot waar de beide verstekken elkaar raken
    for i in range(n):
        u, y = 76-i*du, 150-i*dy; f = min(1., (u-top)/du)
        if f > .05: langs(h, a, e, [(y, u), (y-3.4, u), (y-dy*f-.6, u-du*f), (y-dy*f+1.6, u-du*f)], HOUT, k0, k1)
    langs(h, a, e, [(151, 73.6), (157.6, 73.6), (159, 71), (159, 30), (140, 30)], HOUT, k0, k1); langs(h, a, e, [(159.2, 65), (165, 65), (168, 62.4), (168, 20), (159.2, 20)], HOUT, k0, k1)


ARM = pad('-6,187 57.4,187 57.4,213 50,213 48,209 42,209 B36,202,28,203,20,208 13,209.4 10,206.6 7,205 3,209 -6,210')


def zuil_2b(h):
    """Een zuiltje met zijn vierkante dekplaat en voetblok, om de as x = 0."""
    lig(h, -18, 18, 18, -18, 230.2, 237); hals(h, 0, 0, ZUIL, HOUT, 1); lig(h, -19, 19, 19, -19, 352, 367.4)


def zijde_2b(h, soort='dicht', a=-WH, e=WH, k0=T8, k1=-T8, yb=975.):
    """Een zijde van het paviljoen tussen a en e: dakvoet, armen, zuiltjes, kroonlijst en het beschot tot yb; open zijden hebben een doorgang."""
    vol = lambda x: a-1 <= x <= e+1; dak_2b(h, a, e, k0, k1); L, R = a-62*k0, e-62*k1                    # het hangende boord ligt 62 voor de stijlen
    b = [box(L, 168.2, R, 181)]; x = -WH-20
    while x < WH+20: b += [Point(x, 181).buffer(4.6, quad_segs=4), Polygon([(x+5, 180), (x+11, 180), (x+8, 186.4)])]; x += 13.2
    b += [Polygon([(x-s*15, 168.2), (x, 168.2), (x, 232), (x-s*3.4, 231), (x-s*6, 226), (x-s*5, 223), (x-s*10, 219), (x-s*8, 215), (x-s*15, 212)]) for s, x in ((-1, -WH-62*T8), (1, WH+62*T8)) if L-1 <= x <= R+1]; bk(h, unary_union(b).intersection(box(L, 160, R, 240)), 62, 57.6)
    langs(h, L, R, [(168.4, 64.4), (172, 64.4), (174, 62.1), (168.4, 62.1)]); vol(0) and dwars_h(h, 0, lambda q: bk(q, ARM, 4.4, -4.4))
    langs(h, a, e, [(183, 57.2), (186.8, 57.2), (186.8, -36), (183, -36)], HOUT, k0, k1); langs(h, a, e, [(182.8, -10), (182.8, -16), (125, -16), (126.5, -10)], HOUT, k0, k1)       # het plafond op de balk en het opgaande schot tot het dak
    langs(h, a, e, [(187, 0), (198, 0), (199.4, 2.4), (207, 2.4), (209, 0), (210, 0), (210, -36), (187, -36)], HOUT, k0, k1)
    for x0, x1 in ((-WH+8.3, 0), (0, WH-8.3)):                          # het uitgezaagde boord tussen de zuiltjes
        P = [(0, 210), (0, 230), (27, 230), (33, 226), (40, 229.4), (47, 221), (58, 221)]; q = Polygon([(x0+p, y) for p, y in P]+[(x1-p, y) for p, y in P[::-1]]).intersection(box(a, 0, e, 999)); q.area > 1 and bk(h, q, -16, -24)
    for x, hoek in ((0, 0), (WH-20*T8, 22.5)):                          # elke zijde heeft haar midden- en rechterzuil; de arm op de hoek volgt de deellijn
        if not vol(x) or (x and k1 != -T8): continue
        t = math.radians(hoek); c, s = math.cos(t), math.sin(t); stel(h, [c, -s, 0, x, s, c, 0, 20, 0, 0, 1, 0], eigen(h, zuil_2b))
        if x: r = 1/c; stel(h, [s*r, c, 0, WH, -c*r, s, 0, 0, 0, 0, 1, 0], eigen(h, lambda q: bk(q, ARM, 4.4, -4.4)))
    if a > -WH and vol(-WH+20*T8): stel(h, [1, 0, 0, -WH+20*T8, 0, 1, 0, 20, 0, 0, 1, 0], eigen(h, zuil_2b))
    langs(h, a, e, [(367.4, -39), (367.4, 3), (371, 6), (376, 8.6), (380, 8), (384, 3), (388, 1.6), (389, 0), (389, -39)], HOUT, k0, k1)
    for s in (-1, 1):                                                   # de hoekstijlen: elke zijde een halve, in verstek
        for y0, y1, i in ((389, 408, 0), (408, 420, 3), (420, 504, 1.4), (504, 518, 0), (518, 730, 1.4), (730, 765, 0), (765, 950, 1.4), (950, 975, 0), (389, 975, 3.6)):
            y1 = min(y1, yb+12)
            t = 20 if y1-y0 > 40 else 8                                     # korte blokken zijn klampen op een doorgaande kern
            if y1 > y0 and vol(s*WH): h.zet(HOUT, 2, round(h.H-y1, 2), round(h.H-y0, 2), [round(v, 2) for p, d in ((WH-20+i, i), (WH-i*T8, i), (WH-t*T8, t), (WH-20+i, t)) for v in (s*p, d)])
    x0, x1 = max(a, -WH+20), min(e, WH-20)
    if x1-x0 < 4: return
    def ruit(v, u0, u1): q = v.intersection(box(x0, 380, x1, yb)); q.area > 1 and bk(h, q, u0, u1)
    ruit(box(-WH, 389.2, WH, 400), -3, -18); langs(h, x0, x1, [(400, -3), (402, -1), (406, -1), (409, -4), (413, -6), (413, -18), (400, -18)]); w = WH-38; M = [(1, w), (-1, w)]
    S = unary_union([box(-w+34, 421, w-34, 465), *[Point(s*(v-24), 443).buffer(22, quad_segs=12) for s, v in M], *[Polygon([(s*(v-60), 421), (s*(v-52), 430), (s*(v-47), 424), (s*(v-42), 430), (s*(v-30), 425), (s*(v-30), 461), (s*(v-42), 456), (s*(v-47), 462), (s*(v-52), 456), (s*(v-60), 465)]) for s, v in M]])
    ruit(box(-WH, 413, WH, 472), -9, -14); ruit(S, -6, -8.9); ruit(S.buffer(-4, join_style=2), -4.6, -5.9); langs(h, x0, x1, [(472, -6), (475, -4), (478, -4), (480, -1), (485, -1), (486, -3), (503, -3), (504, -5), (510, -5), (512, -8), (512, -18), (472, -18)])
    if soort == 'open': return
    n = 9; s = 2*(WH-20)/n
    for y0, y1 in ((512, 735), (761, 966)):
        ruit(box(-WH, y0, WH, y1), -13.1, -16); [ruit(box(-WH+20+i*s+2.6, y0, -WH+20+(i+1)*s-2.6, y1), -8.6, -13) for i in range(n)]; [ruit(box(-WH+20+i*s-.9, y0, -WH+20+i*s+.9, y1), -10.6, -13) for i in range(1, n)]
    if yb > 760: langs(h, x0, x1, [(735, -8), (738, -3), (758, -3), (761, -8), (761, -18), (735, -18)]); ruit(box(-WH, 966, WH, 975), -3, -18)


def paviljoen(g):
    """Het hele achthoekige paviljoen om de as (0, 0); de zijden 0, 2, 4 en 6 zijn open naar de aanbouwen."""
    for i in range(8): stel(g, wand_m(0, 0, 45*i, AP), eigen(g, lambda h: zijde_2b(h, 'dicht' if i % 2 else 'open')))


def fig_2b(g):
    def stuk(h):
        x = 265/W2_-AP; stel(h, wand_m(0, 0, 45, AP), eigen(h, lambda q: zijde_2b(q, 'dicht', x, WH, 1., -T8, 604))); stel(h, wand_m(0, 0, 90, AP), eigen(h, lambda q: zijde_2b(q, 'dicht', -WH, -WH+21, T8, 0, 604)))
    leg_x(g, eigen(g, stuk), 0, (0, 0), (-203, 96-WH))


# ---- Fig. 2c: het beschot van het bassin, op de maat van het detail ----
VK, HP = 640.8, 15.5                                                    # afstand van de stijlen en hun halve dikte


def paal_2c(h, yb=980.):
    """Een stijl van het beschot met zijn gedraaide bekroning; de as staat op x = 0."""
    hals(h, 0, 0, [(17, 492), (16.4, 487), (13, 482), (15.6, 477), (16, 471), (14.4, 465), (14, 463), (8.6, 458), (8, 452), (11.4, 450), (11, 447.6), (8, 446), (8, 402)], HOUT, 1)
    hals(h, 0, 0, [(17, 338), (12, 332), (10, 326), (10, 320), (14.4, 318), (14, 315.6), (10.6, 314), (13.6, 311), (14.4, 306), (13, 301.6), (11, 300.6), (13.4, 298.6), (11, 296.6), (8, 288), (4.4, 268), (3.6, 264), (6, 261), (6.8, 256), (5, 250), (2.4, 244), (1.6, 238), (.1, 233.6)], HOUT, 1)
    romp(h, 0, 4, [(17, 336.4), (31, 337.4), (33, 339.6), (32, 342.4), (28, 344.4), (28, 346.4)], HOUT); romp(h, 0, 4, [(20, 491), (25, 492.4), (27.4, 495), (25.6, 498.6), (21, 500), (21, 502)], HOUT); lig(h, -8, 8, 8, -8, 346, 403)
    for y0, y1, r in ((353, 357, 13), (361, 365, 14.4), (374, 377.6, 11), (386, 389, 11.6), (398.6, 403, 12.4)): lig(h, -r, r, r, -r, y0, y1)
    V = unary_union([Point(25, 358).buffer(13.6, quad_segs=9), box(8, 346.6, 28, 352), Polygon([(8, 366), (16, 366), (24, 371), (16, 376.6), (15.4, 381), (13, 384), (13.6, 396), (12, 399), (8, 399)])]).difference(Point(24, 359).buffer(6.4, quad_segs=7).difference(Point(26.4, 360).buffer(4, quad_segs=6)))
    straal(h, 0, lambda q: ([bk(q, d, 4, -4) for d in delen(V)], [bk(q, ringvlak(25, 358, 13.6, 2).intersection(box(14.6, 340, 60, 380)), *u) for u in ((5, 4.1), (-4.1, -5))]), (0, 90, 180, 270)); y = 502.2
    for s in (-1, 1): bk(h, (min(s*HP, s*22), 500.6, max(s*HP, s*22), 576.4), 7, -7); bk(h, (min(s*17.4, s*20), 506, max(s*17.4, s*20), 576), 8, -8)
    for a, e in ((502.2, 519), (569, 616), (676, 716), (872, 906), (964, 980)):
        a, e = min(a, yb), min(e, yb)
        if a > y+1: lig(h, -HP+3.6, HP-3.6, HP, -HP, y, a); lig(h, -HP, HP, HP-3.6, -HP+3.6, y, a)
        e > a and lig(h, -HP, HP, HP, -HP, a, e); y = max(y, e)


def kam_2c(h):
    """De doorbroken kam boven de regel over een vak: spitse bladen met bogen ertussen en bij elke stijl een roos."""
    X = [137.6+73.12*i for i in range(6)]; B = [103.4, *[x+36.56 for x in X[:-1]], VK-103.4]; R = (50.5, VK-50.5); blad_ = [(0, 495), (6.6, 513), (3, 516.4), (4, 519.4), (8, 522), (8, 525.6), (12, 528), (14.6, 532), (14.4, 535.4), (18, 536), (18, 560)]
    vol = [box(22, 562, VK-22, 576.4), box(80, 536, VK-80, 566), box(20, 540, 80, 566), box(VK-80, 540, VK-20, 566)]+[Polygon([(x-p, y) for p, y in blad_[:0:-1]]+[(x+p, y) for p, y in blad_]) for x in X]+[Point(x, 547).buffer(29.4, quad_segs=12) for x in R]+[Polygon([(a, 562), (a, 512), (a+s*3, 516), (a+s*8, 519.6), (a+s*16, 519), (a+s*20, 524), (a+s*30, 562)]) for a, s in ((20, 1), (VK-20, -1))]
    traan = lambda x, y, a: wentel_(Polygon([(x, y-8), (x+3.4, y-1), (x+3.8, y+3), (x+2, y+6), (x-2, y+6), (x-3.8, y+3), (x-3.4, y-1)]), a, origin=(x, y))
    gat = [Point(x, 535).buffer(18.4, quad_segs=9) for x in B]+[box(x-15, 520, x+15, 536) for x in B[1:-1]]+[traan(x+s*6, 547, s*14) for x in X for s in (-1, 1)]+[wentel_(traan(c, 547-11.6, 180), 90*k, origin=(c, 547)) for c in R for k in range(4)]+[Polygon([(x+p, y), (x+p+3, y+6), (x+p-3, y+6)]) for x in (81, VK-81) for p, y in ((0, 544), (-4, 552), (4, 552))]; q = unary_union(vol).difference(unary_union(gat)); n = 14
    for i in range(n): [bk(h, d, 2.6, -2.6) for d in delen(q.intersection(box(VK*i/n, 480, VK*(i+1)/n, 579)))]
    for u in ((3.8, 2.7), (-2.7, -3.8)): [bk(h, ringvlak(x, 535, 22, 2.4, 9).intersection(box(0, 537, VK, 570)), *u) for x in B]; [bk(h, ringvlak(x, 547, 21.4, 2.6), *u) for x in R]


def beide_kanten(h, a, e, P): langs(h, a, e, P+[(y, -u) for y, u in P[::-1]])


def hoek_2c(h):
    """Het driehoekje in de hoek van een vak met een uitgezaagde vulling, en de schoor eronder met zijn geschulpte lat (linksboven)."""
    T_ = Polygon([(HP, 611.6), (86, 611.6), (HP, 682)]); klein = lambda q, d: q.buffer(-d, join_style=2, mitre_limit=9); r = klein(T_, 7); bk(h, T_.difference(r), 9, -9); c = Point(36.6, 632.6).buffer(10.6, quad_segs=8)
    bk(h, r, 4, -4, HOUT, [c, klein(r, 5).difference(c.buffer(3.2))]); [bk(h, klein(T_, 2.4).difference(klein(T_, 4.6)), *u) for u in ((10, 9.1), (-9.1, -10))]
    vak = box(HP, 611.6, 200, 800); s = LineString([(116, 607.4), (HP-4, 712)]).buffer(5, cap_style=2).intersection(vak); bk(h, s, 9, -9); A, E = (109, 611), (HP, 704); L = math.dist(A, E); ux, uy = (E[0]-A[0])/L, (E[1]-A[1])/L; G = []
    for t, l, d in ((22, 12, 5), (44, 30, 8), (72, 12, 4), (92, 26, 8), (116, 10, 4)): x, y = A[0]+ux*t, A[1]+uy*t; G.append(wentel_(rek_(Point(x, y).buffer(1, quad_segs=7), l/2, d), math.degrees(math.atan2(uy, ux)), origin=(x, y)))
    bk(h, unary_union(G).intersection(vak).difference(s.buffer(.1)).difference(T_.buffer(.5)), 5, -5)


def vak_2c(h, yb=980., hoeken=(1, 1, 1, 1), a=HP, e=VK-HP):
    """Een vak van het beschot: staande delen met biezen op de naden, regels en vier hoekstukken; van a tot e."""
    n = round((e-a)/38.1); s = (e-a)/n; y = min(966.8, yb)
    for i in range(n): bk(h, (a+i*s+2.4, 611.6, a+(i+1)*s-2.4, y), 3, -3)
    for i in range(1, n): bk(h, (a+i*s-2.3, 611.6, a+i*s+2.3, y), .8, -.8)
    beide_kanten(h, a, e, [(597.2, 9), (605, 9), (607.4, 6.6), (611.4, 6.6)]); yb > 970 and beide_kanten(h, a, e, [(967, 6.6), (971, 6.6), (973, 9), (980, 9)]); D = eigen(h, hoek_2c); m = h.H-789.2
    for k, (sx, sz) in zip(hoeken, ((1, 1), (-1, 1), (1, -1), (-1, -1))): k and stel(h, [sx, 0, 0, 0 if sx > 0 else VK, 0, 1, 0, 0, 0, 0, sz, 0 if sz > 0 else 2*m], D)


def boven_2c(h): kam_2c(h); beide_kanten(h, 0, VK, [(576.6, 6), (580, 6), (581.6, 17), (584, 19), (589, 21), (591, 18), (595, 18), (597, 16.4)])


def fig_2c(g):
    vak = eigen(g, lambda h: (boven_2c(h), vak_2c(h, 700, (1, 0, 0, 0))))
    for s, e in ((1, 44.5), (-1, 147.5)): stel(g, [s, 0, 0, 1437.5, 0, 1, 0, 0, 0, 0, 1, 0], vak, 0, e)
    stel(g, [1, 0, 0, 1437.5, 0, 1, 0, 0, 0, 0, 1, 0], eigen(g, lambda h: paal_2c(h, 726)))


# ---- Fig. 2: het hele bad ----
PX, PU, ZD, BX, VLOER = 303., -216., 103., 679., 1001.                  # as van het paviljoen, afstand tot zijn wanden, het hart van het bassin en de vloer


def kruis_2(h, x0, y0, x1, y1, r=5.6):
    """Een paneel met een kruis: liggende planken boven en onder, staande opzij, en een gedraaide knop op de kruising."""
    m, n = (x0+x1)/2, (y0+y1)/2; vak = box(x0, y0, x1, y1); houtnet(h, [LineString(p).buffer(2.6, cap_style=3).intersection(vak) for p in ([(x0, y0), (x1, y1)], [(x0, y1), (x1, y0)])], 0, -3.4)
    for P, plat in (([(x0, y0), (x1, y0)], 1), ([(x0, y1), (x1, y1)], 1), ([(x0, y0), (x0, y1)], 0), ([(x1, y0), (x1, y1)], 0)):
        q = Polygon([*P, (m, n)]); a, b, c, e = q.bounds; k = max(2, round((e-b if plat else c-a)/8.2))
        for i in range(k): d = q.intersection(box(a, b+(e-b)*i/k+.35, c, b+(e-b)*(i+1)/k-.35) if plat else box(a+(c-a)*i/k+.35, b, a+(c-a)*(i+1)/k-.35, e)); d.area > 1 and bk(h, d, -1.6, -3.4)
    bk(h, vak.buffer(-.1), -3.5, -4.4); h.knop(m, n, r, 'o1+1.6 r1 k1.2-.8 r.6 o2+1.6', -.2, HOUT)


def zijwand_2(h, x0, x1):
    """De zijkant van een aanbouw tussen twee stijlen: twee kruisen met een cartouche ertussen."""
    for y0, y1 in ((892, 897.6), (943, 945.9), (954.7, 957.6), (999, VLOER)): bk(h, (x0, y0, x1, y1), .2, -5)
    kruis_2(h, x0, 897.8, x1, 942.8); kruis_2(h, x0, 957.8, x1, 998.8); bk(h, (x0, 946, x1, 954.6), -2, -4.4); bk(h, unary_union([box(x0+4.6, 949, x1-4.6, 951.6), Point(x0+5.6, 950.3).buffer(2.7), Point(x1-5.6, 950.3).buffer(2.7)]), -.6, -1.9)


def stijl_2(h, x, u, y0=890., b=8.):
    """Een vrije stijl met afgeschuinde kanten, om de as (x, u)."""
    r = b/2; lig(h, x-r, x+r, u+r, u-r, y0, y0+8); lig(h, x-r, x+r, u+r, u-r, 978, VLOER)
    for p, q in ((r-1.2, r), (r, r-1.2)): lig(h, x-p, x+p, u+q, u-q, y0+8, 978)


def topveld_2(h):
    """De gevel van een aanbouw boven de regel: het veld met rozetten en een kruisgat, onder schuine windveren."""
    V = Polygon([(-44, 888), (0, 866), (44, 888), (44, 891), (-44, 891)]); K = unary_union([Point(p, q).buffer(2.4, quad_segs=5) for p, q in ((-2.6, 878), (2.6, 878), (0, 875.4), (0, 880.6))])
    bk(h, V, -1.6, -4, HOUT, [K]); bk(h, (-44, 886, 44, 892), .6, -1.5); langs(h, -41, 41, [(885, .7), (885, 2.6), (887.4, 2.6), (888.6, .7)])
    for s in (-1, 1):
        bk(h, Polygon([(0, 863.6), (s*51, 889.1), (s*51, 893), (s*46, 893), (s*37, 886), (s*20, 878), (s*9, 871.4), (s*6, 873), (0, 869)]), 7.6, 4.4); bk(h, [(s*16, 884), (s*34, 884.6), (s*20, 878.6)], 0, -1.5); h.knop(s*13.4, 878, 5.2, 'o1+1.4 r1 k1-.8 r.6', -1.6, HOUT); [bloemblad(h, s*13.4, 878, 3.2, 1.8, 90*i+45, .9, -1, .1, HOUT, .7) for i in range(4)]
    bk(h, [(-2.2, 860.4), (2.2, 860.4), (2.2, 872), (0, 875), (-2.2, 872)], 9, 3.6)


def dak_2(h, x0, x1):
    """Een helft van het zadeldak van een aanbouw, gezien in het vlak van de zijwand: planken langs de nok, met een gootlijst."""
    n = 4; du, dy = 50/n, 25/n
    for i in range(n): u, y = 6-i*du, 889-i*dy; langs(h, x0, x1, [(y+.6, u), (y-1.6, u), (y-dy-.5, u-du), (y-dy+1.4, u-du)])
    langs(h, x0+3, x1, [(889.8, 7.2), (889.8, 3), (893, 3), (893, 5.4)]); langs(h, x0, x1, [(864.6, -42), (862, -42.6), (861.6, -44), (864.6, -44)], LOOD)


KOLOM = [(4.4, 993), (3, 990.6), (3.4, 988), (2.4, 985), (2.4, 966), (3.6, 964), (4.6, 959), (3, 957), (5, 954.6), (5.6, 951), (5, 948), (3, 946), (4.4, 943), (4, 938), (2.6, 935), (2.4, 910), (4, 907), (3, 903), (4.4, 899)]


def deur_2(h):
    """De gesloten voorgevel van een aanbouw: een bovenlicht met latwerk en een groot kruispaneel, met schoorklossen opzij."""
    bk(h, (-36, 893, 36, 901), 0, -6); bk(h, (-36, 901.2, 36, 906.6), -2, -6); bk(h, (-36, 906.8, 36, 921), -2.8, -5); q = box(-30, 908.4, 30, 919.4); r = q.buffer(-1.4, join_style=2); bk(h, q.difference(r), -1, -2.7); a, b, c, e = r.bounds; w = (c-a)/5
    for i in range(5): [paal(h, (a+(i+(0 if s else 1))*w, b), (a+(i+(1 if s else 0))*w, e), 1.2, -1.2-.4*s, -2.7) for s in (0, 1)]
    bk(h, (-36, 921.2, 36, 929.6), 0, -6); kruis_2(h, -35.6, 930, 35.6, 998.8, 6.4); bk(h, (-36, 999, 36, VLOER), .2, -5)
    for s in (-1, 1): bk(h, [(s*p, y) for p, y in ((44.2, 978), (46, 978), (47, 984), (49, 990), (54, 995), (55, 1000.8), (44.2, 1000.8))], -2, -6)


def aanbouw_2(g, hoek, ver, soort):
    """Een aanbouw aan de zijde `hoek` van het paviljoen, met de voorgevel op `ver` van de as; soort: dicht, open (het portaal) of gang."""
    F = 160.6 if soort == 'open' else ver
    for f, b in ((-1, 90), (1, -90)):                                   # op de zijwand loopt x van het paviljoen af naar links of naar rechts
        def zij(h):
            zijwand_2(h, *sorted((f*(F-8), f*(ZD+.6)))); stijl_2(h, f*(F-4), -4); D = eigen(h, lambda q: dak_2(q, 0, ver+11-ZD)); stel(h, [-f, 0, 0, f*(ver+8), 0, 1, 0, 0, 0, 0, 1, 0], D)
            if soort == 'open': x = f*(ver-10); bk(h, (min(f*F, f*(ver+2)), 887.6, max(f*F, f*(ver+2)), 892), 0, -8); [lig(h, x-4, x+4, 0, -8, *y) for y in ((892.1, 899), (993, VLOER))]; hals(h, x, -4, KOLOM, HOUT, 1)
        stel(g, wand_m(PX, PU, hoek+b, 44), eigen(g, zij))
    soort != 'gang' and stel(g, wand_m(PX, PU, hoek, ver), eigen(g, topveld_2)); soort == 'dicht' and stel(g, wand_m(PX, PU, hoek, ver), eigen(g, deur_2))


def paalvoet(g, x, u):
    """Een paal onder de vloer, tot onder water, waar hij is afgebroken."""
    bk(g, Polygon([(x-3.6, 1009), (x+3.6, 1009), (x+3.6, 1036), (x+1.6, 1040), (x-.4, 1035.4), (x-2, 1038.6), (x-3.6, 1036)]), u+3.6, u-3.6)


def vlak_g(g, q, y0, y1, mat=HOUT):
    """Een waterpas vlak met de plattegrond q in (x, uitsprong)."""
    for d in zonder_gaten(q): g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(v, 2) for x, u in list(d.exterior.coords)[:-1] for v in (x, -u)])


def bassin_2(g):
    """Het beschot om het bassin: drie vakken aan elke kant, met op de hoeken schoorklossen op de doorstekende vloerbalken."""
    vak = eigen(g, lambda h: (boven_2c(h), vak_2c(h))); half = eigen(g, lambda h: (boven_2c(h), vak_2c(h, 980, (1, 0, 1, 0), HP, 126), vak_2c(h, 980, (0, 1, 0, 1), VK-126, VK-HP))); k = 144/VK; dy = 911-580*k; stijl = eigen(g, paal_2c)
    for hoek in (0, 90, 180, 270):
        d = 4.6 if hoek % 180 else 5
        def wand(h):
            for i in range(3): leg_x(h, half if hoek == 270 and i == 1 else vak, 0, (0, 0), (-216+144*i, 0), dy, k); leg_x(h, stijl, 0, (0, 0), (-216+144*i, 0), dy, k)
            P = [(9, VLOER-.6), (15.6, VLOER+.4), (14.4, VLOER+4), (11, VLOER+4), (9, VLOER+8)]; bk(h, [(-216-p, y) for p, y in P[::-1]]+[(216+p, y) for p, y in P], d, -d)
            for s in (-1, 1): bk(h, [(s*(216+p), y) for p, y in ((3.6, 974), (6, 974), (6.6, 979), (4.8, 983), (8, 988), (13, 991), (13, 996), (15.4, 1000.2), (3.6, 1000.2))], 2.2, -2.2); h.knop(s*225, 994.6, 2.6, 'o1+1.2 r.6', 2, HOUT)
        stel(g, wand_m(BX, PU, hoek, 216), eigen(g, wand))


def fig_2(g):
    leg_x(g, eigen(g, paviljoen), 0, (0, 0), (PX, PU), 774.1, 1/4.3); hals(g, PX, PU, [(5.4, 774), (5, 771.6), (3.4, 770), (4.6, 768), (3, 766), (4.4, 762), (4.2, 759), (2.6, 756.6), (4.4, 754.6), (2.6, 752.6), (4.4, 748), (3, 746), (2.6, 743), (5.6, 739.4), (5, 737), (3.4, 734), (1.4, 730), (2.6, 727), (1.4, 724), (.7, 720), (.1, 714)], HOUT, 1)
    for hoek, ver, soort in ((0, 216, 'dicht'), (-90, 186, 'open'), (180, 216, 'dicht'), (90, 157, 'gang')): aanbouw_2(g, hoek, ver, soort)
    bassin_2(g); r = (ZD+7)/math.cos(math.pi/8)                         # daarna de vloeren, de steiger, de treden, de palen en het water
    rand = [Polygon([(PX+r*math.sin(math.radians(22.5+45*i)), PU+r*math.cos(math.radians(22.5+45*i))) for i in range(8)]), box(PX-48, PU-220, PX+48, PU+220), box(PX-192, PU-48, PX, PU+48)]
    vlak_g(g, unary_union(rand), VLOER+.1, VLOER+3.4); vlak_g(g, unary_union([v.buffer(-3, join_style=2) for v in rand]), VLOER+3.5, VLOER+8.4)
    for i in range(24): vlak_g(g, box(414+i*7.8+.4, PU-9, 421.8+i*7.8-.4, PU+9), VLOER, VLOER+2.4)
    for t in (-6, 6): lig(g, 414, 600, PU+t+2, PU+t-2, VLOER+2.6, VLOER+7)
    for s in (-1, 1): [lig(g, 414+i*9, 422+i*9, PU+s*9.6, PU+s*38, VLOER+1+i*2.8, VLOER+3.2+i*2.8) for i in range(5)]
    vlak_g(g, box(599, PU-209, 602, PU+209), 1012, 1016.4)
    for x, u in [(PX+s*40, PU+t*z) for s in (-1, 1) for t in (-1, 1) for z in (212, 150)]+[(x, PU+t*40) for x in (117, 165, 414) for t in (-1, 1)]+[(PX+s*78, PU+t*78) for s in (-1, 1) for t in (-1, 1)]+[(PX, PU), (599, PU), (520, PU)]+[(BX+s*216, PU-216+144*i) for s in (-1, 1) for i in range(4)]+[(BX+s*72, PU+t*216) for s in (-1, 1) for t in (-1, 1)]: paalvoet(g, x, u)
    lig(g, 72, 932, 30, -462, 1016.6, 1018.4, WATER)
    hals(g, PX, PU, [(24, VLOER), (24, 985), (28, 984), (28, 981.4), (11, 981), (10, 968), (3, 962), (3, 930), (5, 928), (.2, 924)], HOUT, 1)              # de ronde zitbank


# ---- Fig. 2a: de plattegrond ----
def fig_2a(g):
    """De plattegrond op 0,68 van de maat van fig. 2: de wanden laag afgezaagd op hun dorpels, de vloeren van planken en het water in de bassins."""
    dor, wnd, sty = [], [], []; O = [(1006, 815), (1059, 815), (1098, 853), (1098, 906), (1059, 947), (1006, 947), (967, 906), (967, 853)]
    def wand(A, E, stijlen=(), gat=(), uit=(0, 0)):
        L = math.dist(A, E); ux, uy = (E[0]-A[0])/L, (E[1]-A[1])/L; strook = lambda a, e, b: LineString([(A[0]+ux*a, A[1]+uy*a), (A[0]+ux*e, A[1]+uy*e)]).buffer(b/2, cap_style=2); s = [0, *[v for w in gat for v in w], L]
        dor.append(strook(-uit[0], L+uit[1], 6.2)); wnd.extend(strook(a, e, 3.2) for a, e in zip(s[::2], s[1::2]) if e-a > .5); sty.extend(strook(t-3.4, t+3.4, 6.8) for t in stijlen)
    for i, gat in enumerate(([(12, 41)], [], [(6, 47)], [], [(12, 41)], [], [(8, 45)], [])): wand(O[i], O[(i+1) % 8], [0]+([7, 46] if gat and i != 2 else []), gat)
    for x in (1007.5, 1058): wand((x, 740), (x, 815), [0, 36], uit=(11, 0)); wand((x, 947), (x, 1024), [39, 77], uit=(0, 12))
    for y in (740, 1024): wand((1007.5, y), (1058, y), uit=(12, 12)); wand((1145, y), (1436, y), [0, 95, 192, 291], uit=(12, 12))
    for y in (854.5, 907): wand((922, y), (964, y), [3, 28]); wand((1101, y), (1145, y), [21])
    wand((1145, 740), (1145, 1024), [94, 190], [(115, 167)], (11, 12)); wand((1436, 740), (1436, 1024), [94, 190], uit=(11, 12)); pos = unary_union(sty); bk(g, unary_union(dor), 3, 0)
    for d in delen(unary_union(wnd).difference(pos.buffer(.1))): bk(g, d, 13, 3.1); bk(g, d.buffer(-.1), 13.4, 12.9, KOPS)
    for d in delen(pos): bk(g, d, 15, 3.1); bk(g, d.buffer(-.1), 15.4, 14.9, KOPS)
    vloer = unary_union([Polygon(O), box(1007.5, 740, 1058, 815), box(1007.5, 947, 1058, 986), box(904, 852, 967, 910)]).difference(unary_union(dor).buffer(.1)); bk(g, vloer.buffer(-.3), 1.2, -.4, NOTEN); bk(g, (931, 857.8, 933.4, 903.8), 2.8, 2.05)
    for i in range(30): [bk(g, d, 2 if i % 2 else 1.8, 1.25, NOTEN) for d in delen(vloer.intersection(box(900+i*7+.3, 700, 907+i*7-.3, 1060))) if d.area > 1]
    for y0, y1 in ((857.8, 875.6), (888.4, 903.8)): [bk(g, (1101.4+i*8.1, y0, 1109.2+i*8.1, y1), 2-i*.36, -.4) for i in range(5)]          # de treden naar de bassins
    for i in range(19): bk(g, (1101.4+i*7.2+.2, 876, 1101.4+(i+1)*7.2-.2, 888), 3.6, 0)                                            # de steiger
    bk(g, box(1148.2, 743.2, 1432.8, 1020.8).difference(box(1140, 876, 1238.4, 888)), .4, -.4, WATER); bk(g, (1238.6, 743.2, 1240.4, 1020.8), 2.4, .45); [bk(g, (1238, 750+i*22, 1241, 753+i*22), 4, .45) for i in range(13)]
    for x, s in ((1148.2, 1), (1432.8, -1)):
        for y, t in ((743.2, 1), (1020.8, -1)): bk(g, LineString([(x+s*1, y+t*21), (x+s*21, y+t*1)]).buffer(.9, cap_style=2).intersection(box(1148.3, 743.3, 1432.7, 1020.7)), 3, .45)
    for i in range(8): bk(g, (1010.8, 987+i*3.6+.15, 1054.8, 987+(i+1)*3.6-.05), 1.6-i*.28, -.8)
    bk(g, (1010.8, 1016, 1054.8, 1020.8), -.2, -.8, WATER); bk(g, (1020, 975.6, 1045, 986.6), 4.4, 2.05); bk(g, (1020, 981, 1045, 986.6), 6.4, 4.5); m = Point(1032.5, 880)
    bk(g, m.buffer(19, quad_segs=12).difference(m.buffer(11, quad_segs=12)), 6, 2.05); bk(g, m.buffer(7, quad_segs=9), 9, 2.05); g.knop(1032.5, 880, 2.6, 'o1+2 k1.6+1.4', 9, HOUT)


@blad(B_180, 'Wachthuis en familiebad', (-14, 14), 1098)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_1a, fig_1b, fig_2, fig_2a, fig_2b, fig_2c): f(g)
