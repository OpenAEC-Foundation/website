"""Gugel, plaat II.29: wandbekleedingen en lambrizeeringen. Twee betimmerde wanden in de stijl van de Renaissance en tien lambrizeeringen en details in middeleeuwse trant.

Bij het middeleeuwse regelwerk zijn de lijsten langs stijlen en regels uit het volle hout gestoken: ze houden voor de hoeken op, recht afgesneden of doodlopend tegen een hellend vlak."""
from i_83_plinten_en_lambrizeeringen import *
from i_81_wandverdeelingen import prent_81
from i_80_wandverdeelingen import snij_80, kralen_80
from i_85_schoorsteenen import snijwerk as snijwerk_85

B_84 = '118L'


# ---- Regelwerk met gestoken lijsten ----
def staaf_84(g, as_, s0, s1, v, U, k0=0., k1=0., mat=HOUT):
    """Een staaf langs x (`as_` = 'h') of te lood ('v') van s0 tot s1 met de doorsnede v = (dwarsmaat, diepte onder het voorvlak U); k0 en k1 zijn de hellingen van de einden met de diepte."""
    for d in zonder_gaten(v):
        if d.area < .05: continue
        c = list(d.simplify(.02).exterior.coords); p = [(u[0]+(w[0]-u[0])*i/n, u[1]+(w[1]-u[1])*i/n) for u, w in zip(c, c[1:]) for n in (max(1, math.ceil(math.dist(u, w)/(s1-s0)/.8)),) for i in range(n)]
        if as_ == 'v': g.zet(mat, 2, round(g.H-s1+k1*U, 2), round(g.H-s0-k0*U, 2), [round(w, 2) for b, t in p for w in (b, t-U)], round(k1, 3), round(-k0, 3))
        else: g.zet(mat, 1, round(s0+k0*U, 2), round(s1-k1*U, 2), [round(w, 2) for b, t in p for w in (t-U, g.H-b)], round(k0, 3), round(-k1, 3), 0)


def regel_84(g, as_, s0, s1, b0, b1, U, D=0., steek=(), mat=HOUT, los=0):
    """Een stijl ('v') of regel ('h') met gestoken lijsten. Elk van `steek` is (vorm, begin, eind, helling): het weggestoken deel in (dwarsmaat, diepte onder het voorvlak). Buiten begin en eind blijft het hout vol; daar loopt de lijst dood tegen een vlak met die helling, bij helling 0 is hij recht afgesneden."""
    staand = as_ == 'v'; R = [round(v, 2) for v in (b0, b1)]
    def stuk(P, d0, ks=0., kb=0.):
        """Een veld in (langs, dwars); de voorkant ligt d0 onder het voorvlak en helt met ks langs en kb dwars."""
        P = [(x, y) for x, y in ((b, s) if staand else (s, b) for s, b in P)]; kx, ky = (kb, ks) if staand else (ks, kb); k = 0 if abs(kx) > 1e-9 else 1; h = kx if k == 0 else -ky; n = max(1, math.ceil((R[1]-R[0])/(s1-s0)/.7)) if los else 1; P = [(u[0]+(w[0]-u[0])*i/n, u[1]+(w[1]-u[1])*i/n) for u, w in zip(P, P[1:]+P[:1]) for i in range(n)]
        g.zet(mat, 0, round(-U+d0+(0 if k == 0 else ky*g.H), 3), round(D, 2), [round(w, 2) for x, y in P for w in (x, g.H-y)], round(h, 5), 0, k)
    def doe():
        voet = []
        for v, a, e, k in steek:
            v = (v if hasattr(v, 'geom_type') else Polygon(pad(v))).buffer(0); d = lambda b: (lambda q: 0. if q.is_empty else max(0., q.bounds[3]))(v.intersection(LineString([(b, -.01), (b, 99)]))); B_ = sorted({round(min(max(x, R[0]), R[1]), 2) for q in delen(v) for x, _ in q.exterior.coords}); B_ = [x for i, x in enumerate(B_[:-1]) if not i or x-B_[i-1] > .3 and B_[-1]-x > .3]+B_[-1:]; F_ = [(p, d(p+.004), q, d(q-.004)) for p, q in zip(B_, B_[1:]) if q-p > .12]; F_ = [f for f in F_ if max(f[1], f[3]) > .03]
            begin, eind = a > s0+.2, e < s1-.2; a, e = max(a, s0), min(e, s1); voet.append(box(a, F_[0][0], e, F_[-1][2])); A = lambda t: a+k*t*begin; E = lambda t: e-k*t*eind
            for p, dp, q, dq in F_:
                stuk([(A(dp), p), (E(dp), p), (E(dq), q), (A(dq), q)], dp-(dq-dp)/(q-p)*p, 0, (dq-dp)/(q-p))
                if k > .05 and begin: stuk([w for i, w in enumerate(((a, p), (A(dp), p), (A(dq), q), (a, q))) if i not in ((1,) if dp < .03 else (2,) if dq < .03 else ())], -a/k+.02, 1/k)
                if k > .05 and eind: stuk([w for i, w in enumerate(((E(dp), p), (e, p), (e, q), (E(dq), q))) if i not in ((0,) if dp < .03 else (3,) if dq < .03 else ())], e/k+.02, -1/k)
        for q in zonder_gaten(box(s0, R[0], s1, R[1]).difference(unary_union(voet)) if voet else box(s0, R[0], s1, R[1])):
            if q.area > .05: stuk(list(q.exterior.coords)[:-1], 0.)
    (g.samen if los else lambda f: glad(g, f))(doe)


def plank_84(g, vak, U, diep=0., mat=HOUT):
    """Een staande plank: de nerf loopt te lood, ook als het stuk breeder is dan hoog."""
    x0, y0, x1, y1 = vak; n = max(1, math.ceil((x1-x0)/(y1-y0)/.8)); X = [round(x0+(x1-x0)*i/n, 2) for i in range(n+1)]; g.zet(mat, 0, round(-U, 2), round(diep, 2), [round(w, 2) for x, y in [(x, y1) for x in X]+[(x, y0) for x in X[::-1]] for w in (x, g.H-y)])


def rond_84(b, r): return Point(b, 0).buffer(r, quad_segs=3)


def hol_84(e, r): return Point(e, 0).buffer(r, quad_segs=4)


def schuin_84(e, w, t): return Polygon([(e, 0), (e+w, 0), (e, t)]).union(box(min(e, e-w*.02), 0, max(e, e-w*.02), t))


def om_84(g, x0, x1, y0, y1, L, U, mat=HOUT):
    """Een lijst om een voorwerp voor de wand: een voorstuk en twee keerstukken, in verstek."""
    q = leden(L, 0, y1-y0); z = g.H-y1; W = [(v, z+u) for u, v in q]; r = lambda P: [round(w, 2) for p in P for w in p]
    def doe():
        g.zet(mat, 1, round(x0+U, 2), round(x1-U, 2), r([(3-U, z), *[(-U-v, h) for v, h in W], (3-U, W[-1][1])]), 1, -1, 0)
        g.zet(mat, 0, round(-x0-U, 2), 2, r([(x0+3, z), *[(x0-v, h) for v, h in W], (x0+3, W[-1][1])]), 1, 0, 0); g.zet(mat, 0, round(x1-U, 2), 2, r([(x1-3, z), *[(x1+v, h) for v, h in W], (x1-3, W[-1][1])]), -1, 0, 0)
    g.samen(doe)


def pen_84(g, U, *P, r=2.2): [g.knop(x, y, r, f'k{r*.4:.2f}+.7 r{r*.4:.2f}', U, NOTEN) for x, y in P]


ROL_84 = [(0, .1), (.03, .75), (.1, 1), (.2, .93), (.32, .7), (.5, .58), (.68, .7), (.8, .93), (.9, 1), (.97, .75), (1, .1)]


def brief_84(g, x0, x1, y0, y1, U, h, slagen, eind=1.2, onder=1, laag=None):
    """Een briefpaneel: gerolde slagen naast elkaar, elk met een eigen einde. `slagen` = [(begin, eind, hoogte, inkorting)] in delen van de breedte; `laag` is het blad daaronder, dat iets verder doorloopt."""
    w = x1-x0
    def doe():
        if laag: g.vlak((x0+.2, y0-laag, x1-.2, y1+laag*onder), U+h*.3, 0, HOUT)
        for a, e, k, kort in slagen: staaf_84(g, 'v', y0+kort, y1-kort*onder, Polygon([(x0+w*(a+(e-a)*t), h*(1-k*z)) for t, z in ROL_84]+[(x0+w*e, h+.2), (x0+w*a, h+.2)]), U+h, eind, eind*onder)
    glad(g, doe)


VIJF_84 = [(0, .19, 1, 1.4), (.215, .36, .72, 0), (.385, .615, 1, 2.4), (.64, .785, .72, 0), (.81, 1, 1, 1.4)]


# ---- 1: een wand met een dubbele deur ----
def deurveld_84(g, vak, U, hoeken, hart=None):
    """Een deurpaneel met een lijst, verhoogde hoekstukken en een omlijst hart."""
    q = g.vorm(vak); L = 'r.6+.9 o2.6-1.7 r1.4-.4 k2.4-1.4 r.8'; vak_80(g, q, U, L, HOUT, diep=3); u = U+leden(L)[-1][1]
    for h in hoeken: h = g.vorm(h); V_80(g, h, u+1.5, 0, HOUT); rand_(g, h, 'r.5+.7 k1.3-.7', u+1.5, 1, HOUT)
    if hart: h = g.vorm(hart); V_80(g, h, u+1.4, 0, HOUT); rand_(g, h, 'r.7+1.4 o2.6-1.6 r.8-.6', u+1.4, 1, HOUT); V_80(g, h.buffer(-6, join_style=2), u+2, 0, HOUT)


def hoek_84(m, a, y0, y1, b, d, e, f):
    """Een hoekstuk en zijn spiegelbeeld om m: van a tot b breed en van y0 tot y1 hoog, met een uitsnede tot (d, e)."""
    s = 1 if y1 > y0 else -1; p = [(a, y0), (b, y0), (b, e), (d, e), (d, y1), (a, y1)]; return [p, [(2*m-x, y) for x, y in p]]


def fig_1(g):
    m, x0, x1, D = 264, 44.4, 483, 66; Lp = 'r.5+.5 k2-1.2 r.8-.4'
    # zoldering met vakken en hangende knoppen, van voren doorgesneden
    vloer_80(g, x0, x1, 739, D, dik=20, diep=12); S_83(g, (x0, 139.4, x1, 161), D=12, d0=-D); rib = lambda c: [(c-8, 161), (c+8, 161), (c+6.4, 166), (c+4.4, 169), (c+4, 176.6), (c-4, 176.6), (c-4.4, 169), (c-6.4, 166)]
    for c in (53.4, 129, 169, 243.4, 284.6, 357.4, 398.6, 474.4): S_83(g, rib(c), D=0, d0=-D)
    for d in (-6, -56): langs(g, [(x+d, y) for x, y in rib(0)], x0, x1, HOUT)
    for c in (148.6, 264, 379.4): V_80(g, (c-14, 161, c+14, 167), D-7, -8, HOUT); g.draai(c, 195, .6, [(0, 0), (1.6, 1.6), (4, 2.6), (7, 2), (7.6, 4), (10, 5), (13, 3.6), (14, 6), (17, 6.4), (19, 5), (23, 3.4), (29, 6)], D/2-1, mat=HOUT)
    V_80(g, (x0, 161, x1, 184), 0, 12, HOUT); V_80(g, (x0, 184, x1, 456), 0, 12, WIT); lijst_80(g, x0, x1, 184, 209, 'r2+1.2 o3+1.6 r1.6+.4 r3.4+.01 r1.4+1 h3+2.6 r2+.6 o3.4+2.4 r1.6+.8 r1.6-1.4', 3, HOUT, 0, 2)
    P = [(c-16, 213.6, c+16, 231) for c in (62.6, 121, 178.4, 235.4, 292.6, 349.6, 407, 465.4)]; werk_80(g, (x0, 209, x1, 237), P, 3, 'r.5+.5 r1.6-.1 k1.6-1.4 r.6', HOUT, op=(1.4, 1.1), diep=3)
    for c in (92, 149.6, 206.6, 264, 321.4, 378.4, 436): V_80(g, (c-8, 209, c+8, 237), 6.4, -2, HOUT, [poort(c+d-1.7, c+d+1.7, 236, 219-(3 if not d else 0)) for d in (-5, 0, 5)]); V_80(g, (c-7.6, 211, c+7.6, 236.6), 4.6, -2, HOUT); [bol(g, c+d, 216-(3 if not d else 0), 1.4, 1.4, uit=6.2, mat=HOUT) for d in (-5, 0, 5)]; [g.knop(c+d, 243, 2.1, 'k1+1.4 r.8', 3, HOUT) for d in (-5, 0, 5)]
    lijst_80(g, x0, x1, 236.4, 241.6, 'r1+.8 k2+4 r1.4+.8 r.8-.6', 3, HOUT, 0, 2); V_80(g, (x0, 241.6, x1, 247.6), 3, 2, HOUT); lijst_80(g, x0, x1, 247.6, 253.4, 'r1.4+.6 r4.4', 1.4, HOUT, 0, 2)
    # hoofdgestel boven de deur
    om_84(g, 122, 406, 259.4, 291.4, 'r1.6+2 k3+1.6 r4+.01 r1.4+3 t3.4+1.6 r2.4+1 r1.6+4 r3+.6 o4.4+6 r1.4+1.4 k4+4 r1.8+1', 20); V_80(g, (125, 291.4, 403, 319), 19, 2, HOUT, [(165.6, 296, 362.4, 316)]); vak_80(g, (165.6, 296, 362.4, 316), 19, 'r.6+.6 o2-2.4 r.6', HOUT, diep=2)
    om_84(g, 125, 403, 319, 335, 'r5+.01 r1+.8 r3.4 r1+1 k2.6+1.4 r1+.4 r1.6-1', 17); V_80(g, (128, 291, 400, 341), 12, 2, HOUT); u = 16.6
    for c in (174.6, 186.6, 198.6, 210.6, 222.6): beide(g, m, lambda c=c: [V_80(g, box(c-5.4, 299.6, c+5.4, 313), u+1.2, 0, HOUT, [Point(c, 306.3).buffer(4.8)]), g.knop(c, 306.3, 4.2, 'k1.2+1.6 r.8 k1.4+1.4 r.6', u, HOUT)])
    beide(g, m, lambda: [V_80(g, (230.4, 299.6, 239.6, 313), u+1.4, 0, HOUT), bol(g, 235, 303, 2.4, 2.4, uit=u+1.2, mat=HOUT), bol(g, 235, 309.6, 2.4, 2.4, uit=u+1.2, mat=HOUT)]); V_80(g, [(242, 303), (246, 300), (282, 300), (286, 303), (289, 306.3), (286, 309.6), (282, 312.6), (246, 312.6), (242, 309.6), (239, 306.3)], u+1.8, 0, HOUT); V_80(g, (248, 302.6, 280, 310), u+2.6, 0, HOUT)
    beide(g, m, lambda: pijler_84(g, 144.8, m)); beide(g, m, lambda: vleugel_84(g)); beide(g, m, lambda: lambris_84(g, x0)); V_80(g, (261.4, 341, 266.6, 739), 6.4, 0, HOUT); lijstje_84(g, 264, 346, 730, 3, 6.4)


def lijstje_84(g, c, y0, y1, r, U):
    """Een ronde staaf te lood."""
    staaf_84(g, 'v', y0, y1, Polygon([(c+r*math.cos(t*math.pi/8), r*.9-r*.9*math.sin(t*math.pi/8)) for t in range(9)]+[(c-r, r), (c+r, r)]), U+r*.9)


def pijler_84(g, c, m):
    """De pilaster naast de deur: postament, geringde schacht met groeven en een tros, kapiteel en de console met leeuwenkop."""
    U = 14; a, e = c-16.2, c+16.2; V_80(g, (a, 341, e, 598), U-1.8, 2, HOUT)
    V_80(g, (a, 341, e, 389), U, 0, HOUT); snij_80(g, 'kap1', (a+.8, 352, e-.8, 386), U, 3, 0, HOUT, spiegel=c-.2); [V_80(g, (x, 389, x1, 456), U, 0, HOUT) for x, x1 in ((a, a+1.2), (e-1.2, e))]; staaf = lambda y0, y1: lijstje_84(g, c, y0, y1, 3.6, U-1.2)
    for y0, y1 in ((389, 419.6), (424.4, 451)): g.pijpen((a+1.2, y0, c-4.6, y1), 2, U, 1.2, .16, 0, HOUT); g.pijpen((c+4.6, y0, e-1.2, y1), 2, U, 1.2, .16, 0, HOUT); staaf(y0, y1)
    for y in (419.4, 451): om_84(g, a, e, y, y+5, 'r.8+1 o1.4+.9 r.8 o1.2-.9 r.6-.8', U); g.knop(c, y+2.6, 5, 'k1.6+2 r1 k1.4+1.4 r.6', U, HOUT)
    g.pijpen((a+.6, 456, e-.6, 592), 8, U, 1.3, .16, 0, HOUT); bloemblad(g, c, 487, 26, 9, 0, 2.6, U, .8, HOUT); [bloemblad(g, c, 474, 11, 5, s, 2, U+.6, .8, HOUT) for s in (-48, 48)]; bol(g, c, 470, 3.4, 3.4, uit=U+1, mat=HOUT)
    om_84(g, a, e, 592, 626, 'r2.4+7 t3+1.4 r1.4 h2-3.4 r1.6+.8 r3-3 h2.6-1 t6+.8 r1-1 h3.4-1.6 r1.6+1 r1-1', U); V_80(g, (a, 626, e, 740), U+.4, 2, HOUT, [(c-13.6, 639, c+13.6, 689)]); vak_80(g, (c-13.6, 639, c+13.6, 689), U+.4, 'r.6+.8 o2.6-2 r1 r1-.4 r2.6', HOUT, op=(.6, 1.2), diep=2); om_84(g, a, e, 633.6, 637.4, 'r.8+.6 t2+1 r.8-.8', U+.4)
    om_84(g, a, e, 693, 701, 'r1+.4 h2+1.2 t3+1.6 r1-1', U+.4); om_84(g, a, e, 712, 724.4, 'r1.6+5 h3-1.6 t3.4+.6 r1-1.4 h2.6-1.6', U+.4); V_80(g, (a-5.4, 724.4, e+5.4, 739), U+5.8, 0, HOUT)
    om_84(g, a, e, 335, 351, 'r2.4+1.6 h2+.8 r3+.6 k3.4+1 r1.4+1.4 r1.6+.6', U); [bol(g, a+2.4+i*3.9, 342.6, 1.3, 2, uit=U+3.4, mat=HOUT) for i in range(8)]
    V_80(g, (c-11, 313, c+11, 335), U+7, 0, HOUT, [(c-8, 319, c+8, 331)]); vak_80(g, (c-8, 319, c+8, 331), U+7, 'r.5+.6 k1.6-1.4 r.4', HOUT, op=(1, 1.2), diep=0); [krul(g, c+s*8.6, 316.4, 3, -s, 90, 1.3, .3, uit=U+7, mat=HOUT) for s in (-1, 1)]
    g.pijpen((c-5.8, 297, c+5.8, 313), 3, U+9, 1.4, .18, 0, HOUT); V_80(g, (c-5.8, 294, c+5.8, 313), U+7.8, 0, HOUT); V_80(g, (c-6.6, 276, c+6.6, 297), U+8.6, 0, HOUT); leeuw(g, c, 286, 8.6, U+9, HOUT)
    i = len(g.b.d); leeuw(g, 0, 286, 8, 0, HOUT); d = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': d, 'm': [0, 1, 0, 122, -1, 0, 0, -9, 0, 0, 1, 0]})


def vleugel_84(g):
    """De linkervleugel van de deur, met het kozijn."""
    U, c = 4, 215.6; V_80(g, (161, 335, 169.6, 739), 8, 2, HOUT); V_80(g, (169.6, 335, 264, 341), 8, 2, HOUT); P = [(177, 348, 254, 424), (177, 431, 254, 570), (177, 577, 254, 609), (177, 616.6, 254, 721)]; V_80(g, (169.6, 341, 261.4, 739), U, 3, HOUT, P); H_ = lambda y0, y1, b, d, e: hoek_84(c, 188, y0, y1, b, d, e, 0)
    deurveld_84(g, P[0], U, [*H_(359, 383, 210, 198.6, 370), *H_(413, 391, 210, 201, 403)], (203, 373, 228.4, 401)); deurveld_84(g, P[1], U, [*H_(443, 466, 210, 198.6, 453), *H_(559, 535, 210, 198.6, 548), (188, 476, 198.6, 525.6), (232.6, 476, 243.2, 525.6)], (203, 459.6, 228.4, 542.4))
    deurveld_84(g, P[2], U, [(187.6, 587.6, 243.6, 600.4)]); deurveld_84(g, P[3], U, [*H_(628, 663.4, 211, 198.6, 638), *H_(709.6, 673, 211, 199.6, 699)], (203, 643, 228.4, 695))


def lambris_84(g, x0):
    """De lambrizeering naast de deur, met een smalle pilaster en een hooge fries."""
    x1, U, c = 128.8, 4, 85.4; kn = box(x0, 0, x1, 900); L = 'r.5+.6 o2.6-1.6 r1 k1.8-1.2 r.5'; op = (1.2, 1.2); V = [(97.6, 517, 116.4, 594), (97.6, 620, 116.4, 690), (0, 517, 71, 593.4), (0, 621, 71, 689.4)]; Q = [(92.6, 471, 121, 497), (0, 475, 76.4, 493)]
    V_80(g, (x0, 456, x1, 739), U, 3, HOUT, V+Q); [vak_80(g, v, U, L, HOUT, op=op, diep=2, knip=kn) for v in V]; vak_80(g, V[2], U, L, HOUT, diep=2, knip=kn); [V_80(g, (x0, a, 58.6, e), U-1, 0, HOUT) for a, e in ((531, 580), (634.6, 676))]
    vak_80(g, Q[0], U, 'r.6+.6 k2-1.8 r.4', HOUT, diep=2); q = box(96, 474, 118, 494); V_80(g, q, U, 0, HOUT); rand_(g, q, 'r.8+.8 k3-1.8 r1', U, 1, HOUT); V_80(g, (102.4, 479.6, 111.6, 488.6), U+1.6, 0, HOUT); [bol(g, x, y, 2, 2, uit=U, mat=HOUT) for x, y in ((107, 474), (107, 494), (96, 484), (118, 484))]
    vak_80(g, Q[1], U, 'r.5+.5 k1.4-1.4', HOUT, diep=2, knip=kn); V_80(g, (x0, 477.6, 58.6, 490.4), U+.4, 2, HOUT); snij_80(g, 'cart1', (59, 475.6, 75.6, 492.6), U-1, 2.6, 0, HOUT)
    lijst_80(g, x0, x1, 453.6, 470, 'r5.4+1.4 r1.4+.8 o3+2 r2.4+1 r2+.6 r1.4-.8', U, HOUT, 0, 2); lijst_80(g, x0, x1, 498, 511.4, 'r2+1 h2.4+.8 r3.4 t3+1.4 r1-.8 r1.4-1', U, HOUT, 0, 2)
    V_80(g, (c-7, 456, c+7, 600), U+3, -2, HOUT, [(c-6, 571, c+6, 597)]); V_80(g, (c-7, 615, c+7, 700), U+3, -2, HOUT, [(c-6, 620, c+6, 691)]); g.pijpen((c-6, 571, c+6, 597), 3, U+3, 1.4, .16, 0, HOUT); g.pijpen((c-6, 620, c+6, 691), 3, U+3, 1.4, .16, 0, HOUT); V_80(g, (c-6, 571, c+6, 597), U+1.6, 0, HOUT); V_80(g, (c-6, 620, c+6, 691), U+1.6, 0, HOUT)
    snij_80(g, 'pil1a', (c-5.6, 463, c+5.6, 498), U+3, 2.6, 0, HOUT); snij_80(g, 'pil1b', (c-6.6, 511.6, c+6.6, 571), U+3, 2.6, 0, HOUT); om_84(g, c-7, c+7, 453.6, 463, 'r1.6+1 o3+1.6 r1.6+.6 r1.4-.6', U+3)
    for a, e in ((0, 74.6), (95, 119)): q = unary_union([box(a+5, 602, e-5, 612.4), Point(a+5.2, 607.2).buffer(5.2), Point(e-5.2, 607.2).buffer(5.2)]); knip_rand(g, q, 'r.7+.8 r.5-.6', U, kn, HOUT); [bloemblad(g, x, 607.2, 7.4, 6.4, -90 if x < 80 else 90 if x > 107 else -90, 1.4, U, .8, HOUT) for x in (range(52, 75, 6) if a < 80 else (106, 112, 113.6, 119))]
    V_80(g, (c-7, 600, c+7, 615), U+3.6, -2, HOUT); V_80(g, (c-5.2, 602, c+5.2, 612.4), U+4.4, -4, HOUT); bloem(g, c, 607.2, 4.4, 4, U+4.4, HOUT, 1); [lijst_80(g, x0, x1, y, y+2, 'r1.2+.6 r.8-.6', U, HOUT, 0, 2) for y in (599, 613.4)]
    lijst_80(g, x0, x1, 692.6, 704, 'r2+.8 h1.6+.8 t5+1.6 r1-1 r1.4-1', U, HOUT, 0, 2); lijst_80(g, x0, x1, 713, 725, 'r1.6+4.4 h3-1.6 t4+.6 h2.4-2', U, HOUT, 0, 2); V_80(g, (x0, 725, x1, 739), U+5, 2, HOUT)
    om_84(g, c-7, c+7, 692.6, 704, 'r2+.8 h1.6+.8 t5+1.6 r1-1 r1.4-1', U+3); om_84(g, c-7, c+7, 713, 725, 'r1.6+4.4 h3-1.6 t4+.6 h2.4-2', U+3); V_80(g, (c-12.4, 725, c+12.4, 739), U+8, -2, HOUT); V_80(g, (c-7, 704, c+7, 713), U+3, -2, HOUT)


# ---- 2: kamerbetimmering met een dressoir ----
def veld_84(g, p, U, kn, binnen=0, hoog=1.2):
    """Een zeer vlak paneel: een lijst, een vlakke band, een tweede lijst en zo nodig een verhoogd middenveld."""
    L = 'r.6+.8 o2.6-1.4 r.9-.3 r5.6 r.5+.4 o3.4-1.6 r1-.4'; vak_80(g, p, U, L, HOUT, diep=4, knip=kn); q = g.vorm(p); u = U+leden(L)[-1][1]
    if binnen: q = q.buffer(-binnen, join_style=2); V_80(g, q.intersection(kn), u+hoog, 2, HOUT); knip_rand(g, q, f'r.6+.6 k1.8-1 r.4', u+hoog, kn, HOUT)
    return u


def fig_2(g):
    x0, x1, D, F, U = 528.6, 984, 58, 700, 3; kn = box(x0, 0, x1, 900); kamer_83(g, D, (504, 138, 518, F), (518.2, 138, x1, 150), (504, 700.2, x1, 706.6), (518, 150, x1, F), x1, -5)
    # zoldering met lijstwerk en ribben
    S_83(g, *[[(c-9, 150.2), (c+9, 150.2), (c+4, 157), (c+2.4, 161), (c-2.4, 161), (c-4, 157)] for c in (760, 929)], D=0, d0=-D); [S_83(g, (a, 150.2, e, 153.4), D=0, d0=-D) for a, e in ((572, 596), (616, 690), (706, 748), (776, 800), (820, 866), (886, 914), (946, 970))]
    zolder_80(g, x0, x1, '.6,186.6 .6,184.6 2,183.6 2,176 3.4,175 5.4,172.6 5.4,170 9,167.6 11.4,163.6 13,162.6 13,158 16,155 16,151', D, (), 1, 0, HOUT, 1.6); V_80(g, (x0, 152, x1, 200), U-1, 5, HOUT)
    B = [(546, 202.4, 667, 369.4), (683.6, 202, 767, 369), (781, 200, 910, 367), (924.6, 199, 1050, 366.4)]; M = [(544.6, 414.6, 667, 554.6), (684, 414, 765, 553.6), (781.4, 413.4, 909, 553), (921.6, 412.6, 1050, 552.4)]; O = [(544.6, 570, 666.6, 672), (683, 569.6, 764, 671), (781, 569, 906, 670), (921, 568, 1050, 670)]
    V_80(g, (x0, 200, x1, F), U, 4, HOUT, [p for p in B+M+O]); V_80(g, (x0, 186, x1, 200), U, 4, HOUT); u = [veld_84(g, p, U, kn, b) for p, b in [(B[0], 0), (B[1], 24), (B[2], 0), (B[3], 24)]+[(p, 23.4) for p in M+O]][0]
    prent_81(g, 'stil2', (560.6, 219.6, 652, 356), u+.4, binnen=(560.6, 219.6, 652, 356), grond=AHORN, lijn=NOTEN, niveau=.3); snijwerk_85(g, (577, 446, 634, 528), u+1.2, 2.8, as_=605, kant=-1, grond=0, rond_op=1.6, mat=HOUT, bron=B_84, cel=.45); bol(g, 604.6, 487, 11, 17, uit=u+1.4, hoog=3.6, mat=HOUT); rand_(g, box(578, 447, 633.6, 521.4), 'r.6+.5 r.6-.5', u+1.2, 1, HOUT)
    # gesneden strapwerk op de stijlen: links nagetrokken, op de tweede stijl herhaald
    for naam, vak in (('lint2a', (530.4, 188, 543, 233)), ('lint2b', (530.4, 243, 543, 329)), ('lint2c', (530.4, 432, 543, 517)), ('lint2d', (530.4, 522, 543, 630))): snij_80(g, naam, vak, U, 3, 0, HOUT, dik=.2); snij_80(g, naam, vak, U, 3, 0, HOUT, naar=(139.4, 0), dik=.2)
    snij_80(g, 'lint2e', (546, 188.6, 574, 201), U, 3, 0, HOUT, dik=.2); snij_80(g, 'lint2f', (640, 187, 668, 201), U, 3, 0, HOUT, dik=.2); snij_80(g, 'lint2g', (685, 186, 713, 200), U, 3, 0, HOUT, dik=.2); snij_80(g, 'lint2h', (590, 186.8, 616, 202), U, 3, 0, HOUT, dik=.2)
    for a, e, n in ((546.4, 577, 4), (634.6, 665, 4), (686, 716.6, 4)): vlechtband(g, (a+4, 562), (e-4, 562), n-1, 4, U, HOUT)
    snij_80(g, 'lint2k', (590, 555, 621, 569.6), U, 2, 0, HOUT, dik=.3)
    # middenlijst met consolen, en de fries met gevlochten banden
    lijst_80(g, x0, x1, 384.6, 397, 'r2.6+1.4 o2.6+2.6 r1.4+.6 h2+3.4 r2+.8 r1.4-1', U, HOUT, 0, 4)
    for a, e, vl in ((560, 652, 11), (700, 748.6, 6), (796, 890, 0), (939, 1040, 0)): v = box(a, 399.4, e, 411.4); knip_rand(g, v, 'r.6+.6 k1-.6', U, kn, HOUT); vl and vlechtband(g, (a+5.4, 405.4), (e-5.4, 405.4), vl-1, 4.6, U, HOUT)
    for c in (537, 676.4, 774, 916): V_80(g, [(c-7, 397), (c+7, 397), (c+5, 401), (c+4.4, 430), (c-4.4, 430), (c-5, 401)], U+4, -2, HOUT); [lijstje_84(g, c+d, 401.6, 425, 1.2, U+3.8) for d in (-3, 0, 3)]; V_80(g, (c-4.8, 425.4, c+4.8, 430), U+5, -2, HOUT)
    lijst_80(g, x0, x1, 684.6, F, 'r13+1.6 o2.4-1.6', U, HOUT, 0, 4); plank = (x0, 384.4, x1, 386.6); V_80(g, plank, U+15, -2, HOUT)
    # wat op de lijst staat: een liggend boek met een vaas, een rij boeken met een pronkkruik, en een kist
    V_80(g, (529, 373.8, 567, 382.8), 15, -4, WIT); [V_80(g, (529, a, 566, e), 16, -4, NOTEN) for a, e in ((372, 373.8), (382.8, 384.4))]; V_80(g, pad('565,372 B573.4,372,573.6,380,566,384.4 563,384.4 B569,381,570,377,567,373.8 565,373.8'), 16, -4, NOTEN); g.draai(543, 372, 6, [(0, 0), (1.6, 0), (3, -2.6), (6, -3.4), (9, -1), (18, 4.4), (28, 6), (38, 5), (46, 1), (50, -1.6), (53, 0)], 10, mat=KOPER)
    for i in range(12): V_80(g, (677.6+8*i, 370+(i % 3)*.8, 685+8*i, 384.4), 15-(i % 2), -4, (NOTEN, BRONS, NOTEN, KOPER, NOTEN)[i % 5])
    g.draai(725, 370, 10, [(0, 0), (2, 0), (3, -3), (6, -6.6), (9, -7)], 10, mat=KOPER); g.knop(725, 337, 22.6, 'k1.6+1.6 r2 r1-.6 r9-.6 r1+.6 k5+2 r1', 9, KOPER, 4); [g.knop(725+16.6*math.cos(i*math.pi/7), 337+16.6*math.sin(i*math.pi/7), 2.6, 'k1+1 r1', 10.4, KOPER) for i in range(14)]; [bloemblad(g, 725, 337, 10, 4.4, i*30, 1.2, 12, .8, KOPER) for i in range(12)]; g.draai(725, 316, 3.4, [(0, 0), (6, 0), (7, 3.4), (10, 3.4)], 9, mat=KOPER); [krul(g, 725+s_*17, 319, 5, s_, 180 if s_ < 0 else 0, 1.1, .36, uit=9, mat=KOPER) for s_ in (-1, 1)]; V_80(g, (916, 367.6, x1, 384.4), 14, -4, NOTEN)
    zijwand_83(g, D, (525.6, 200, 528.4, 414), (525.6, 414.2, 528.4, 700), '528.6,384.4 545,384.4 545,388 541,392 537,397 531.6,397 531.6,412 528.6,412', '528.6,186 531,186 531.6,200 531,220 528.6,220'); dressoir_84(g)


def dressoir_84(g):
    """Het dressoir voor de wand: onder twee vaasvormige stijlen, daarop een kastje met drie pilasters en drinkgerei."""
    F, m = 700, 842.4; om_84(g, 771, 914, 689.4, F, 'r3+4.6 h5-3.4 r1.4-.6', 40); V_80(g, (771, 672, 914, 690), 40, -4, HOUT); om_84(g, 771, 914, 664.6, 673, 'r1+.8 t4+2 r1-1 h2-1.2', 40); V_80(g, (771.6, 664.6, 913.4, 667), 39, -4, HOUT)
    V_80(g, (777, 576, 908, 665), 20, -4, HOUT, P := [(790.6, 588.6, 836, 659), (848, 588.6, 893, 659)]); [vak_80(g, p, 20, 'r.8+1 k3-2.4 r3.4 r.8+.6 k1.6-1', HOUT, op=(1, .8), diep=-10) for p in P]
    for x in (780.4, 903): g.draai(x, 664.6, 6, [(0, 0), (1.6, 0), (3, -3), (5.4, -3.4), (8, 0), (11, 1.4), (14.6, -.6), (16, -3), (17.4, -3), (17.6, -2), (41, 2.4), (41.2, 3.6), (46, 3.8), (46.2, 3), (55, 4.6), (55.4, 5.6), (57.6, 5.4), (66, 5.2), (70, 2), (73, -3), (76, -3.4), (79, .6), (81, 2.4), (83, 2.4)], 30, mat=HOUT); V_80(g, (x-9, 576.4, x+9, 582.4), 39, -20, HOUT)
    om_84(g, 774, 911, 549.4, 577, 'r1.4+1.6 k3.6+3 r1.4+.6 h2.4-2.6 r3+.01 r1.4+4 r3+.6 h2+1 t5+1.4 r1-1.4 h2.6-4 r1-2', 38); V_80(g, (775, 560, 910, 577), 38, -4, HOUT); V_80(g, (767, 553, 918, 556), 44, -4, HOUT)
    V_80(g, (777, 499, 908, 552), 28, -4, HOUT, Q := [(795, 508, 829, 549), (857, 508, 891, 549)])
    for p in Q: vak_80(g, p, 28, 'r.6+.8 k3-2 r1 r.5+.6 k2.6-1.6 r1', HOUT, diep=-20); (a, y0, e, y1) = p; q = box(a+9, y0+8, e-9, y1-8); V_80(g, q, 28.6, -20, HOUT); rand_(g, q, 'r.6+.8 k2.4-2.2 r.6', 28.6, 1, HOUT)
    for x in (781.4, 843.4, 904): V_80(g, (x-7, 512, x+7, 546), 31, -20, HOUT); [lijstje_84(g, x+d, 513, 545, 1.3, 30.8) for d in (-4.5, -1.5, 1.5, 4.5)]; om_84(g, x-7, x+7, 504, 512.4, 'r1.4+.8 h3+1 r1.4+.6 r1.6-.6', 31); om_84(g, x-7, x+7, 545.6, 552, 'r2.4+1.6 h2-1 t1.6+.2 r1-.8', 31)
    om_84(g, 775, 910, 486, 504.4, 'r1.4+.8 r1.6-.4 r8+.01 r1.2+.8 h2.4+1.8 r1.4+.6 t1.4+.4 r1-.6', 33); V_80(g, (776, 487, 909, 503), 33, -4, HOUT)
    kegel = lambda x, h, mat: g.draai(x, 486, 8, [(0, 0), (2, -2), (4, -4), (6, -4.6), (8, -4), (10, -4.6), (12, -3.4), (13, -4.6), (h, 0), (h, -1.4), (14, -6)], 20, mat=mat)
    kegel(781.4, 49, KOPER); kegel(904, 46, GLAS); schaal_ = lambda x, r, h, v: g.draai(x, 486, v, [(0, 0), (2, -v*.3), (h*.3, -v*.7), (h*.42, -v*.62), (h*.5, -v*.78), (h*.58, -v*.6), (h*.62, -v*.5), (h*.78, r*.72-v), (h-1, r-v), (h, r-v), (h, r-v-1.4), (h*.84, r*.6-v)], 20, mat=KOPER)
    schaal_(843, 31, 41, 24); schaal_(808, 13, 26, 8); schaal_(874.6, 13, 26, 8)


# ---- 3 en 4: lambrizeeringen met staafwerk ----
def zijde_84(g, X, K, x0, stukken, D, F):
    """Een lambrizeering die rechts de hoek om naar voren komt: `stukken` zijn de doorsneden, van achter begrensd door X."""
    V_80(g, (x0, F[0], X, F[1]), 0, 6, WIT); S_83(g, ((X+.2, F[0], X+4, F[1]), WIT), D=6, d0=-D); vloer_80(g, x0-4, X+4, F[1], D, dik=2.8, diep=6); zijwand_83(g, D-.2, *stukken)


def staafje_84(k=1.):
    """De doorsnede van het staafwerk tussen de paneelen, naar figuur x: een voet met twee hollen en een ronde staaf."""
    p = [(-9.4, 0), (-9.4, 2.6), (-8.6, 4.4), (-7, 5.8), (-6, 4.2), (-4.4, 3.8), (-3, 4.6), (-2.6, 5.6), (-3.8, 7.4), (-4, 9), (-3, 11), (-1.4, 12), (0, 12.2)]; return [(x*k, t*k) for x, t in p]+[(-x*k, t*k) for x, t in p[-2::-1]]


def staven_84(g, C, y0, y1, U, k, helling):
    for c in C: h = 12.2*k; staaf_84(g, 'v', y0, y1, Polygon([(c+x, h-t) for x, t in staafje_84(k)]), U+h, 0, -helling)


def fig_3(g):
    X, x0, D, F = 266, 43.4, 46, 1461.4; K = pad('266,1143 259.4,1143 B259,1147,256,1150,252,1151 252,1154.4 255,1156 B258.4,1158,258.4,1162,255,1164 B253,1165,251,1164.6,250.4,1163.4 248,1166 248,1184 251,1186 251,1191.6 248.4,1194 249.4,1197 249.4,1199.4'); N_ = pad('246.4,1415 246.4,1427 242.6,1432.6 B246.6,1433,247,1438,243.6,1439.6 239.6,1440.6 239.6,1461.4')
    zijde_84(g, X, K, x0, [K+[(254.6, 1204.6), (259.4, 1205.4), (266, 1205.4)], [(259.4, 1205.7), (266, 1205.7), (266, 1404), (259.4, 1404)], [(266, 1404.3), (259.4, 1404.3), *N_, (266, 1461.4)]], D, (1143, F))
    lig = lambda P: [(x-X, y) for x, y in P]; r = [p for p in K if p[1] < 1183]
    C = (79.6, 146.6, 213.4); langs(g, lig([*r, (248, 1184.2), (266, 1184.2)]), x0, X, HOUT); langs(g, lig([(248, 1194), (249.4, 1197), (249.4, 1199.4), (266, 1199.4), (266, 1194)]), x0, X, HOUT); randen = [x0, *[v for c in C for v in (c-2.8, c+2.8)], X]
    for a, e in zip(randen[::2], randen[1::2]): langs(g, lig([(248, 1184.4), (251, 1186), (251, 1191.6), (248, 1193.8), (266, 1193.8), (266, 1184.4)]), a, e, HOUT)
    [V_80(g, (c-2.8, 1184.4, c+2.8, 1193.8), 18, 0, HOUT) for c in C]
    vakken = [x0, *[v for c in C for v in (c-9.4, c+9.4)], X]
    for a, e in zip(vakken[::2], vakken[1::2]): langs(g, lig([(249.4, 1199.6), (254.6, 1204.6), (259.4, 1205.4), (266, 1205.4), (266, 1199.6)]), a, e, HOUT)
    n = [x0, *C, X]; hout_83(g, X-259.4, 0, *[(a, 1205.4, e, 1408) for a, e in zip(n, n[1:])]); [V_80(g, (c-9.4, 1199.6, c+9.4, 1205.4), X-259.4, 0, HOUT) for c in C]; staven_84(g, C, 1199.6, 1404, X-259.4, 1, .85); langs(g, lig([(266, 1404), (259.4, 1404), *N_, (266, 1461.4)]), x0, X, HOUT)


def fig_4(g):
    X, x0, D, F = 587, 361.4, 46, 1462; dal = pad('571.6,1161.6 560.6,1173 563.4,1176.6 563.4,1189.4 565,1190 B572,1189,576,1193,574.6,1196 B573,1198,571,1198,571,1199.6 574.4,1204 574.4,1212.6'); berg = [(571.6, 1147), (560.6, 1157.6), (563.4, 1161), (563.4, 1161.4)]; N_ = pad('574.6,1388 574.6,1402 570.4,1407.6 B575,1410,575,1415,569.4,1418 569,1420 564,1424.4 563.6,1426 563.6,1462'); lig = lambda P: [(x-X, y) for x, y in P]
    zijde_84(g, X, 0, x0, [[(587, 1145.6), (571.6, 1145.6), *dal, (577, 1214), (581, 1221), (587, 1221)], (581.4, 1221.3, 587, 1374.6), [(587, 1375), (581.4, 1375), *N_, (587, 1462)]], D, (1145.6, F))
    langs(g, lig([(587, 1145.6), (571.6, 1145.6), *dal, (587, 1212.6)]), x0, X, HOUT); [langs(g, lig([*berg, (563.4, 1172.6), (561, 1173), (572, 1161.4)]), a, e, HOUT) for a, e in ((x0, 374), (387, 407.6), (420, 440), (453, 473), (486, 506), (519, 538.6), (551, 563.6))]
    C = (380, 460.4, 541.6); U = 5.6; n = [x0, *C, X]; hout_83(g, U, 0, *[(a, 1220.8, e, 1382) for a, e in zip(n, n[1:])]); k = .72; vakken = [x0, *[v for c in C for v in (c-6.8, c+6.8)], X]
    for a, e in zip(vakken[::2], vakken[1::2]): langs(g, lig([(574.4, 1212.8), (577, 1214), (581, 1221), (587, 1221), (587, 1212.8)]), a, e, HOUT)
    [V_80(g, (c-6.8, 1212.8, c+6.8, 1221), U, 0, HOUT) for c in C]; staven_84(g, C, 1212.8, 1375, U, k, 1.4); langs(g, lig([(587, 1375), (581.4, 1375), *N_, (587, 1462)]), x0, X, HOUT)
    for a, e in ((395, 447.6), (475, 529)): brief_84(g, a, e, 1229, 1371, U, 5, VIJF_84, laag=2.6)
    brief_84(g, x0+.1, 367, 1229, 1371, U, 5, [(0, 1, 1, 1.4)], laag=2.6); brief_84(g, 556, 575.6, 1229, 1371, U, 5, [(0, .5, 1, 1.4), (.57, 1, .72, 0)], laag=2.6); S_83(g, *[(574.8, 1221.4, 581, 1386)], D=-14, d0=-22)


# ---- 5 tot 10: regelwerk ----
def fig_5(g):
    x0, x1, U = 610, 775.4, 12; O = [(623, 656.4), (676.6, 710.6), (730, 765)]; V_80(g, (x0, 1110, x1, 1439.6), 0, 3, HOUT); lijst_80(g, x0, x1, 1088, 1109.4, 'r1.4+1 k4+3.4 r1.4+.8 r3.4 r1.4+1 h4+3.4 r2.4+.8 r1.6-1.4', U, HOUT, 0, 3); w = 5.6
    R = [(1109.4, 1136.4, 1, 1), (1171.4, 1200, 0, 1), (1331, 1359.6, 1, 0), (1395.6, 1439.6, 0, 0)]
    for n, (a, e, _, _) in enumerate(R):
        st = []
        for p, q in O:
            if n < 3: r = (p+4, q-4, 1.) if n == 0 else (p-3, q+1.4, .03); st.append((schuin_84(e-.1, -w, 6), *r))
            if n: r = (p+4, q-4, 1.) if n == 1 else (p-3, q+1.4, .03); st.append((schuin_84(a+.1, w*.8, 5), *r))
        regel_84(g, 'h', x0, x1, a, e, U, 0, st)
    X_ = [x0, *[v for p in O for v in p], x1]
    for (a, e) in zip(X_[::2], X_[1::2]):
        for n, (y0, y1) in enumerate(((1136.4, 1171.4), (1200, 1331), (1359.6, 1395.6))):
            r = (y0+5.4, y1-5.4, .9); st = ([(schuin_84(a+.1, 5.4, 6), *r)] if a > x0 else [])+([(schuin_84(e-.1, -5.4, 6), *r)] if e < x1 else []); regel_84(g, 'v', y0+.1, y1-.1, a, e, U, 0, st)
    for (p, q) in O:
        for y0, y1 in ((1140.6, 1167.6), (1204.4, 1327), (1364, 1391.4)): v = box(p+3.8, y0, q-3.6, y1); plank_84(g, v.bounds, 4.4); rand_(g, v.buffer(1.8, join_style=2), 'p1.8+2.4', 2, 1, HOUT)


def fig_6(g):
    U, D, x0, x1 = 14, 0, 271, 475.6; kern = [box(x0, 852, x1, 989.6), box(x0, 1000, x1, 1046)]; [plank_84(g, (a, y0, e, y1), 6) for _, y0, _, y1 in (k.bounds for k in kern) for a, e in ((x0, 293), (293, 377.4), (377.4, x1))]
    y, K = 829.8, [(x, z) for x, z in pad('502,829.8 497,825.6 498,823 494.6,823.4 494.6,822 B497.6,819,499,815,495,811 B493,811,493,814.6,490,814 B485,813,485.6,808,490,804.6 505,802 517.6,802')]; langs(g, [(q-516, z) for q, z in K]+[(0, 829.8)], x0, x1, HOUT); regel_84(g, 'h', x0, x1, 830, 842.6, U)
    S1 = [(x0-20, 280.6), (306.4, 364), (390.6, 448.4)]
    for a, e in S1:
        a = max(a, x0); regel_84(g, 'h', a, e, 842.6, 852, U, 0, [(rond_84(844.8, 1.9), a, e, 0), (hol_84(852, 5.6), a, e, 0)]); regel_84(g, 'h', a, e, 935.2, 960.8, U, 0, [(hol_84(935.2, 4.8), a, e, 0), (hol_84(960.8, 4.8), a, e, 0), (rond_84(942.4, 1.7), a, e, 0), (rond_84(953.6, 1.7), a, e, 0)]); regel_84(g, 'h', a, e, 1034.6, 1045.6, U, 0, [(hol_84(1034.6, 5.4), a, e, 0), (rond_84(1042.6, 1.7), a, e, 0)])
    for a, e in ((280.6, 306.4), (364, 390.6), (448.4, x1)):
        kant = lambda y0, y1: [(hol_84(a, 5.4), y0, y1, .7)]+([(hol_84(e, 5.4), y0, y1, .7)] if e < x1 else []); groef = lambda y0, y1: [(rond_84(c, 2), y0, y1, .5) for c in ((a+8.6, e-8.6) if e < x1 else (a+8.6,))]
        # de groeven lopen langs de tussenregel door, de lijst langs de kant houdt daar op
        regel_84(g, 'v', 842.7 if e < x1 else 830.1, 989.6, a, e, U, 0, kant(855, 924)+kant(970, 990)+groef(860, 990)); regel_84(g, 'v', 1000, 1045.6 if e < x1 else 1064, a, e, U, 0, kant(999, 1023)+groef(999, 1021.6))
    regel_84(g, 'h', x0, 448.4, 1045.8, 1064, U); langs(g, [(q-516, z) for q, z in pad('502,1064.2 B498,1064.4,498,1066,497,1070 494.6,1071.6 B493,1072,493.6,1074,496,1076 495,1077 B494.6,1081,493.6,1086,490,1089 490,1104')]+[(0, 1104), (0, 1064.2)], x0, x1, HOUT); pen_84(g, U, (293.4, 836.2), (377.4, 836.2), (454.4, 836.2), *[(x, 953.4) for x in (284.4, 302.4, 368, 386.4, 452.4)], (293, 1052.4), (377.4, 1052.4), (454, 1052.4))
    S_83(g, '517.6,802 505,802 490,804.6 B485.6,808,485,813,490,814 B493,814.6,493,811,495,811 B499,815,497.6,819,494.6,822 494.6,823.4 498,823 497,825.6 501.8,829.6 501.8,823.7 517.6,823.7', '502,824 516,824 516,847 510,847 510,852 506.6,851.6 B506,848,504,846.6,502.2,847 502.2,845.6 B504.8,845,504.8,842,502,841.6', (510.2, 847.2, 516, 939.8), '502,940.2 B505,940,506,937,506.6,935.2 509.9,935.2 509.9,940.1 517.6,940.1 517.2,956 509.9,956 509.9,960.8 507,960.2 B506,957,504,956,502,956 502,954.8 B504.6,955,504.6,951.8,502,951.6 502,944 B504.8,943.8,504.8,941,502,941', (510.2, 956.3, 516, 989.6), (510.2, 1000, 516, 1039.7),
         '502.2,1040.4 B505,1040,507,1037,507.6,1035.4 509.9,1035.4 509.9,1040 516,1040 516,1063.9 511,1063.9 511,1069.6 502.2,1069.6 502.2,1045 B505,1044.6,505,1041.6,502.2,1041.4', '516,1064.2 516,1104 490,1104 490,1089 B493.6,1086,494.6,1081,495,1077 496,1076 B493.6,1074,493,1072,494.6,1071.6 497,1070 B498,1066,500,1064.4,501.9,1064.2 501.9,1069.9 511.3,1069.9 511.3,1064.2', D=40)
    S_83(g, *[(502.4, a, 509.8, e) for a, e in ((853, 934), (962, 989.6), (1000, 1034))], D=40, d0=18)


def rank_84(g, x0, x1, y, U, a=6.4):
    """Een gesneden rank in een fries: een golvende steel met krullen, bladeren en bessen."""
    n = 4; d = (x1-x0)/n; f = lambda x: y+a*math.cos((x-x0)/d*math.pi)
    def maak():
        steel(g, [(x0+(x1-x0)*i/40, f(x0+(x1-x0)*i/40)) for i in range(41)], 1.1, 1.1, U, 1.2, HOUT)
        for i in range(n):
            x, s = x0+d*(i+.5), 1 if i % 2 else -1; krul(g, x-d*.05, y-s*a*.35, 6.6, s, 90 if s > 0 else 270, 1.3, .3, uit=U, mat=HOUT); bol(g, x-d*.05, y-s*a*.35, 2.2, 2.2, hoog=2.2, uit=U, mat=HOUT)
            for w, h, l in ((s*60, .34, 9), (s*130, -.3, 8), (s*20, .02, 7)): bloemblad(g, x+d*h, f(x+d*h), l, 5, w, 2.2, U, .8, HOUT)
    g.samen(maak)


def fig_7(g):
    x0, x1, U = 797.4, 970, 10; V_80(g, (x0, 1059, x1, 1441), 0, 3, HOUT); lijst_80(g, x0, x1, 1041, 1059, 'r2+1.4 k3+2 r1.4+.4 k2.6+2 r1.2+.4 o3+2.6 r1.6+.6 r2-1', U, HOUT, 0, 3); hout_83(g, U, 0, (946.4, 1059, x1, 1441))
    regel_84(g, 'h', x0, 946.4, 1086.4, 1103, U); regel_84(g, 'v', 1059, 1086.4, 806.6, 830, U, 0, [(hol_84(806.6, 5), 1059, 1086.4, 0), (hol_84(830, 5), 1059, 1086.4, 0), (rond_84(818, 1.6), 1059, 1086.4, 0)]); V_80(g, (830, 1059, 946.4, 1086.4), 4, 0, HOUT); rand_(g, box(833, 1060, 943.4, 1085.6), 'r.6+.6 r.8-.6', 4, 1, HOUT); rank_84(g, 835, 942, 1073, 4)
    kn = box(x0, 1100, 946.4, 1300); W = []
    for a, e in ((757, 814), (821, 884), (891, 953.6)): W.append(unary_union([box(a, 1113, e, 1296.6), box(a+10, 1103, e-10, 1114), Point(a+10, 1113).buffer(10, quad_segs=6), Point(e-10, 1113).buffer(10, quad_segs=6)]).buffer(.01))
    V_80(g, box(x0, 1103, 954, 1297).difference(unary_union(W)), U, 0, HOUT); hout_83(g, U, 0, (x0, 1297, 946.4, 1319.4), (x0, 1415, 946.4, 1441), (806.6, 1319.4, 827, 1415), (877.6, 1319.4, 897, 1415)); kn = box(x0, 0, 953.9, 2e3)
    for q in W: knip_rand(g, q, 'r.5+.6 k2-1.6 r.8+.01 r.6+.8 k3-3 r1-.6', U, kn, HOUT)
    for a, e in ((830.4, 875), (901, 945)): brief_84(g, a, e, 1115, 1290, 1, 5.4, VIJF_84, laag=2.4); brief_84(g, a+.4, e-1.4, 1325, 1408.6, 1, 5.4, VIJF_84, laag=2.2)
    for a, e in ((827, 877.6), (897, 946.4)): V_80(g, box(a, 1319.4, e, 1415).difference(box(a+3, 1322, e-3, 1412)), 5, 0, HOUT)


def fig_8(g):
    U = 23.6; regel_84(g, 'h', 100.2, 242, 802, 832, U); regel_84(g, 'v', 802, 919, 78, 100, U, 0, [(hol_84(100, 6.6), 851, 919, .5)]); regel_84(g, 'v', 832.2, 919, 218, 242, U, 0, [(hol_84(218, 6.6), 851, 919, .5)])
    staaf_84(g, 'h', 100.2, 217.8, Polygon(pad('832.2,0 832.6,.1 B831.6,3,833,5,836.4,4.8 B839.6,4.6,840.4,2.6,840.6,1.4 842,0 844.4,0 845.6,1.6 844,5 B845,9,848,10.6,849.4,12 849.4,23.6 832.2,23.6')), U); pen_84(g, U, (93.4, 818.4), (231.6, 823.6), r=2.6)
    plank_84(g, (100, 849.4, 218, 869.4), 7.6); golf = [(100, 12.1), (100, 3.4), (109, 3), (110.6, 0), *[(x, 2.2*math.sin(math.pi*(x-110.6)/49.4)**.8) for x in (118, 126, 135, 144, 152)], (160, 0)]; heel = golf+[(320-x if x > 110.6 else 318-x, t) for x, t in golf[-2::-1]]; staaf_84(g, 'v', 868.6, 919, Polygon([(x, t) for x, t in heel]).buffer(0), 12.1, -1.4, 0)
    S_83(g, '46,936.5 100.3,936.5 100.3,938.3 93.8,938.8 93.8,943.8 100.3,945.2 100.3,953 B96,953.6,94,957,93.6,960 46,960', '94.2,939.2 101,938.2 106,938 107,936.5 211,936.5 212,938 218,938.4 224.2,940.2 224.2,943.4 217,945 211.6,945.4 210,948.6 B195,945,175,945.6,160,948.6 B145,945.6,125,945,110,948.6 108.6,945.4 101,944.8 94.2,943.4', '218.3,936.5 242,936.5 242,960 225,960 B224.6,957,222.6,953.6,218.3,952.6 218.3,945.4 224.6,943.8 224.6,939.8 218.3,938', D=40)
    S_83(g, '46,802 69.8,802 69.8,832.2 B65,833,65,839.6,69.8,840.4 69.8,843.6 B66,846,63,842,60.6,844 B60,848,57,849.4,54.4,849.4 54,844 51,841 49.6,849.4 46,849.4', '46.4,849.8 B47,854,49.8,853,50,849.8 51.2,841.8 53.6,844.4 54.6,860 56,872 B57.4,880,57.6,890,57.6,919 46.4,919', D=40); S_83(g, '63.4,851 69.8,851 69.8,919 63.4,919', D=40, d0=16)


def fig_9(g):
    # drie hoeken van een raam, steeds met de doorsnede van het raam links en die van de stijl midden
    for x, X, xr, xs, rail, stijl, voet, y2 in ((67.4, (43.6, 45.8, 53, 64), 93, 81, (hol_84(990, 6.4), 67.4, 74.6, .5), [('81,0 84.8,0 B82.6,2,83.4,6,81,9.6', 990, 1077, 0), (rond_84(88.2, 2.7), 987, 1080, .8)], (schuin_84(1077, 5.2, 6), 67.4, 79.8, .5), 1077), (127, (102, 104.2, 112, 123), 166, 147.4, (schuin_84(990, -8.4, 8), 127, 134, 1.), [('147.4,0 149.6,0 B148,.6,147.6,2,147.4,4', 990, 1077, 0), ('152,0 B155,3.4,160,5,163,0', 999.6, 1067, .6)], (schuin_84(1077, 6.4, 6), 127, 142, .5), 1077), (202, (177, 180, 187.4, 198), 242, 225.6, (hol_84(990, 7.6), 202, 207.4, .4), [(hol_84(225.6, 5.6), 995, 1066, 1.2), ('233,0 235,3.4 236.4,0', 1000, 1066, 1.)], (schuin_84(1077, 6.4, 6), 202, 225, .3), 1085)):
        U = X[3]-X[0]; p1, p2 = X[1]-X[0], X[2]-X[0]; kap = lambda v, *r: (v if hasattr(v, 'geom_type') else Polygon(pad(v)), *r); regel_84(g, 'h', x, xr, 973, 990, U, 0, [rail]+([(rond_84(987.4, 2.4), 208.6, 219.6, .8)] if x == 202 else [])); regel_84(g, 'h', x, xs if y2 > 1077 else xr, 1077, 1104, U, 0, [voet]); st = [kap(v, max(a, 990), e, k) for v, a, e, k in stijl]
        if y2 > 1077: regel_84(g, 'h', xs, xr, y2, 1104, U)
        regel_84(g, 'v', 990.1, 1021, xs, xr, U, 0, [(v, a, 1021, k) for v, a, e, k in st]); regel_84(g, 'v', 1052, y2-.1, xs, xr, U, 0, [(v, 1052, min(e, y2-.1), k) for v, a, e, k in st]); hout_83(g, p2, -p1, (x, 990, xs+4, 1021), (x, 1052, xs+4, 1077.2))
        # doorsnede van stijl en paneel op de halve hoogte
        weg = unary_union([v for v, *_ in st]); q = Polygon([(xs, 1026), (xr, 1026), (xr, 1046.6), (xs, 1046.6)]); sp = lambda v: Polygon([(a, 1046.6-t) for a, t in v.exterior.coords]) if v.geom_type == 'Polygon' else v; tong = Polygon([(xs-9, 1028), (xs+.4, 1030), (xs+7.6, 1031.4), (xs+7.6, 1035), (xs-9, 1036)] if x > 100 else [(xs-9, 1028), (xs, 1028), (xs, 1031.8), (xs+7, 1031.8), (xs+7, 1035.7), (xs-9, 1035.7)]); S_83(g, q.difference(unary_union([sp(d) for d in delen(weg)])).difference(tong.buffer(.25)), tong, D=24)
        # doorsnede van het raam: bovenregel, paneel en onderregel
        a, b, c, d = X; T_, Tv = [Polygon(pad(v)) for v in ('45.8,1032 45.8,990.2 49.4,990.2 49.4,982.4 53,982.4 53,1032', '45.8,1039 53,1039 53,1083.4 49.4,1083.4 49.4,1077 45.8,1077')] if x < 100 else ( Polygon([(b, 1032), (b, 992), (b+2.6, 982), (c-2.4, 982), (c, 990.2), (c, 1032)]), Polygon([(b, 1039), (c, 1039), (c, 1077), (c-2, 1083), (b+2.6, 1083), (b, 1075)])); v, *_ = rail; w, *_ = voet; draai_ = lambda v: Polygon([(d-t, y) for y, t in v.exterior.coords]); S_83(g, box(a, 973, d, 990).difference(draai_(v)).difference(T_.buffer(.25)), T_, Tv, box(a, 1077, d, 1104).difference(draai_(w)).difference(Tv.buffer(.25)), D=24); S_83(g, (c+3, 990.2, d, 1032), (c+3, 1039, d, 1076.8), D=24, d0=10)


def ezelsrug_84(g, x0, x1, y0, y1, U, h, k0=1, k1=1):
    """Een kussen met een ezelsrug: twee holle vlakken die in een scherpe nok samenkomen, met schuin oplopende einden."""
    m, w = (x0+x1)/2, (x1-x0)/2; f = lambda t: h*(.16+.84*t**2.2); T_ = [0, .25, .45, .6, .75, .88, 1]; q = [(m-w*(1-t), h-f(t)) for t in T_]+[(m+w*(1-t), h-f(t)) for t in T_[-2::-1]]; staaf_84(g, 'v', y0, y1, Polygon([(x0, h+.2), *q, (x1, h+.2)]), U+h, -1.6*k0, -1.6*k1)


def fig_10(g):
    U = 9; O = [(565, 588.6), (600, 623), (635, 658.8)]; K = lambda a, e, y0, y1: [(hol_84(a, 3), y0, y1, 0), (hol_84(e, 3), y0, y1, 0)]; R = 827
    for a, e, s in ((552.4, 565, [(hol_84(565, 3), 732.4, 814, .6)]), (588.6, 600, 0), (623, 635, 0), (658.8, 671.4, [(hol_84(658.8, 3), 732.4, 814, .6)])):
        if s: regel_84(g, 'v', 732.4, R, a, e, U, -3, s)
        else: regel_84(g, 'v', 732.4, 757.4, a, e, U, -3, K(a, e, 732.4, 757.4)); regel_84(g, 'v', 767.2, 814, a, e, U, -3, K(a, e, 767.2, 814))
    regel_84(g, 'h', 565, 658.8, 757.5, 767.1, U, -3, [(schuin_84(757.5, 2.6, 3), 565, 658.8, 0), (hol_84(767.1, 2.4), 565, 658.8, 0)]); regel_84(g, 'h', 565, 658.8, 814.1, R, U, -3, [(schuin_84(814.1, 3, 3), 565, 658.8, 0)])
    for a, e in O: V_80(g, (a-.6, 732.4, e+.6, 757.5), 5.4, -3.6, HOUT); V_80(g, (a-.6, 767, e+.6, 814.2), 5.4, -3.6, HOUT); ezelsrug_84(g, a+2.6, e-2.6, 732.4, 748.4, 5.4, 2.8, 0, 2); ezelsrug_84(g, a+2.6, e-2.6, 776, 804, 5.4, 2.8, 2, 2)
    # detail op groote schaal, met doorsneden
    U = 14; regel_84(g, 'h', 576, 680, 868.6, 901, U, 0, []); regel_84(g, 'h', 576, 680, 863.8, 868.5, U-3, 0); st = lambda a, e, y0, y1, s: regel_84(g, 'v', y0, y1, a, e, U, 16-U, s, los=1)
    for y0, y1 in ((837.4, 863.7), (901.2, 910)): st(576, 590, y0, y1, [(hol_84(590, 5.4), y0, y1, 0)]); st(634.8, 673.8, y0, y1, [(hol_84(634.8, 5.4), y0, y1, 0), (hol_84(673.8, 5.4), y0, y1, 0)]); plank_84(g, (590, y0, 634.8, y1), 8.4); plank_84(g, (673.8, y0, 680, y1), 8.4)
    ezelsrug_84(g, 590.4, 634.4, 837.4, 843, 8.4, 5, 0, 2.9)
    S_83(g, '557.8,863.6 556,863.6 553,870 553,901 B553,904,552.6,906,555,906.6 B557.6,907,556.6,903,557.8,901.2 557.8,868.8 561.9,868.8 561.9,901.2 B563,903,562.6,907,565,906.6 B567.6,906,567,904,567,901 567,870 564,863.6 561.9,863.6 561.9,868.6 557.8,868.6', '555,838 555,843 B557.6,846,557.8,850,558.2,868.4 561.6,868.4 B562,850,562,846,565.4,843 565.4,838', '558.2,901.6 561.6,901.6 561.6,918 B562.6,924,565,926,565.4,930 554.6,930 B555,926,557.4,924,558.2,918', D=30)
    S_83(g, '576,914 584,914 B586,917.4,590,915.6,589.6,918.8 583.6,918.9 583.6,922.4 589.6,922.6 B590,925.4,586,924.6,584,928 576,928', '584,919.2 590,919.2 B600,919.4,606,918.2,612.4,916 B619,918.2,625,919.4,634.6,919.4 641,919.4 641,922 634.6,922 B625,922.4,619,924,612.4,926.4 B606,924,600,922.4,590,922.1 584,922.1', '640.4,914 667.6,914 B669,917.4,673.4,915.6,673.4,918.8 668,919 668,922.4 673.4,922.6 B673,925.4,669,924.6,667.6,928 640.4,928 B639,924.6,635,925.4,634.8,922.4 641.4,922.4 641.4,919 634.8,919 B635,915.6,639,917.4,640.4,914', '668.4,919.4 680,917.6 680,924 668.4,922', D=30)


# ---- 11 en 12, x en y ----
def fig_11(g):
    # de slagen lopen aan de zijkanten, waar het blad naar achteren omkrult, hooger op dan in het midden
    for x0, x1, k, P in ((550, 636.8, 1.05, [('551.4,1051.4 552,1054.6 B555,1057.4,560,1055.4,569,1054 B577,1053.8,583,1056.6,586.6,1055 587.8,1051.4', 979), ('590,1051.4 595,1054 598.6,1055.4 600.8,1054 601.4,1051.4', 972), ('607,1051.4 608,1055 611,1056.4 615,1054.8 619,1053.8 623,1054.6 626,1055.4 628.4,1053.8 628.8,1051.4', 973)]),
                         (648.6, 724.4, .6, [('650.4,1051.4 652,1055 655,1056 659,1055 663.4,1055.8 666.4,1054.4 667.2,1051.4', 971), ('669.8,1051.4 671,1055 674,1056.4 678.6,1056 682,1054.4 682.8,1051.4', 971), ('687,1051.4 689,1054.8 693,1054.2 697,1054.4 701,1055.6 704.4,1054 705.6,1051.4', 975.6), ('709.6,1051.4 710,1056 712,1058 716,1056.4 718,1051.4', 969)])):
        U = 7.6; V_80(g, (x0, 956, x1, 1037.6), U, 0, HOUT); Q = [(Polygon(pad(p)), y) for p, y in P]
        for q, y in Q: staaf_84(g, 'v', y, 1037.6, Polygon([(x, (1058.4-t)*1.5) for x, t in q.exterior.coords]), U+10.2, -k, 0)
        S_83(g, unary_union([box(x0, 1043.4, x1, 1051.5), *[q.buffer(.02) for q, _ in Q]]), D=30)


def fig_12(g):
    x0, x1, y0, y1, U = 733.4, 970, 750.4, 986, 12; kn = box(x0, y0, x1, y1); C = [(x, y) for x in (734.6, 820, 905.4) for y in (813.6, 899, 984.6)]
    vol = [(x0, y0, x1, 792.4), (x0, 836, 927, 878), (x0, 921, 927, 963), *[(a, p, e, q) for a, e in ((755.6, 798.8), (841, 884)) for p, q in ((792.4, 836), (878, 921), (963, y1))], (927, 792.4, x1, y1)]; schijf = lambda r: unary_union([Point(*c).buffer(r, quad_segs=14) for c in C]); vier = unary_union([Point(x+a*11.6, y+b*11.6).buffer(17, quad_segs=8) for x, y in C for a in (-1, 1) for b in (-1, 1)])
    for v in vol:
        v = box(*v).buffer(-.1, join_style=2); glad(g, lambda: [V_80(g, d, u, 0, HOUT) for q, u in ((v.difference(schijf(40)), U), (v.intersection(schijf(40)).difference(schijf(35.8)), U-5), (v.intersection(schijf(35.8)).difference(vier), U-5), (v.intersection(vier), U-9)) for d in delen(q) if d.area > .5])
    for x, y in C:
        a0, a1 = (-90 if x < 740 else -180 if y > 980 else -270), (0 if y > 980 else 90); p = [(x+40*math.cos(math.radians(a0+(a1-a0)*i/44)), y+40*math.sin(math.radians(a0+(a1-a0)*i/44))) for i in range(45)]
        if x > 740 and y < 980: rand_(g, Point(x, y).buffer(40, quad_segs=14), 'r.4-.6 k3.4-3.8 r.4-.6', U, 1, HOUT)
        else: p = ([(x0, y-40)] if x < 740 else [(x-40, y1)] if y > 980 else [])+p+([(x+40, y1)] if y > 980 else [(x0, y+40)] if x < 740 else []); g.lijst(p[::-1], 'r.4-.6 k3.4-3.8 r.4-.6', U, 0, HOUT)
    b = [x0, 746, 763, 789, 811, 833, 850, 876, 897, 918, 936, x1]; hout_83(g, 0, 6, *[(a, y0, e, y1) for a, e in zip(b, b[1:])]); pen_84(g, U, (776, 782), (862, 781), (948, 772), (776, 855.6), (862, 855.8), (940, 856.4), (776, 941.6), (862, 942), (939.6, 942), r=2.6)
    boven = lambda a, e: f'{a},1003.8 {a},1000.4 {a+3},998.4 B{a+8},995.4,{a+14},997,{(a+e)/2},994.4 B{e-14},997,{e-8},995.4,{e-3},998.4 {e},1000.4 {e},1003.8'; S_83(g, boven(755, 798), boven(841, 884), '927,1003.8 927,1000.4 930,998.4 B935,995.4,941,997,948,994.4 970,994.4 970,1003.8', *[(a, 1004.1, e, 1010.4) for a, e in zip([x0, 758, 793, 845, 878, 931], [758, 793, 845, 878, 931, x1])], D=36); [S_83(g, (a, 994.6, e, 1003.8), D=36, d0=16) for a, e in ((x0, 754.8), (798.2, 840.8), (884.2, 926.8))]


def fig_x(g): S_83(g, (276.6, 1144, 313.8, 1155), (314.8, 1144, 343, 1155), '297,1155.3 332.6,1155.3 332.6,1160 B331,1163.6,329,1166,327.6,1166.6 B324,1161.6,319,1163,319.6,1166 B323.6,1172,320,1178,314.6,1178 B308,1178,305,1172,309,1165.6 B309,1163,305,1161.4,301.6,1166 B299,1164.6,297,1162,297,1160')


def fig_y(g):
    S_83(g, '326.4,1221 319.6,1221 B318.6,1232,313,1235,309.6,1237 309,1241 B304,1238,298.6,1241,299,1246 B299.4,1250,302,1251,304.4,1250 B303,1254,306,1257,308,1258 B312,1264,310,1272,303,1273.6 B298,1274,296,1273,293.6,1271 B291.6,1274,290.6,1278,290.6,1282 290.6,1321 B295,1320,297,1324,295.4,1327 B293.6,1330,291,1330.6,290.6,1333 290.6,1343.8 316.4,1343.8 316.4,1338.6 326.4,1338.6',
         '295.4,1344.1 B293,1347,292.6,1352,294,1355.6 304,1356.6 B309,1358,309,1363,304,1367 B306,1369.6,312,1370.6,316.4,1370 316.4,1344.1', (316.7, 1338.9, 326.4, 1461), ((322.6, 1189, 326.4, 1220.7), WIT), ((326.7, 1189, 330, 1461), WIT)); S_83(g, '304,1370.4 316.4,1370.4 316.4,1461 304,1461', '293,1356.6 303.7,1357 303.7,1461 293,1461', d0=30)


@blad(B_84, 'Wandbekleedingen en lambrizeeringen', (-28, 14), 1559)
def _(b, H):
    g = Gevel(b, H, B_84)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_x, fig_y): f(g)
