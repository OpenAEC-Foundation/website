"""Gugel, plaat II.33: betimmerde kamers in de stijl van de Vlaamse Renaissance. De schoorsteenwand van een kamer te Antwerpen met schouw, lambrizeering, deur en gobelins, en uit Zierikzee twee binnendeuren en een wandbetimmering."""
from i_84_lambrizeeringen import *
from i_85_schoorsteenen import blok_hout, gespiegeld as spiegel_85
from i_86_schoorsteenen import golf_, kralen as kralen_86
from i_81_wandverdeelingen import verf_81
from loof import acanthus as blad_op

B_88 = '122L'


# ---- Bouwstenen ----
def rond_88(P):
    """Een profiel van onder naar boven uit punten (hoogte op de plaat, uitsprong[, soort]); de soort geeft de bocht vanaf het vorige punt: k bol, h hol, o en z ojieven, t een rondstaf die op de oude uitsprong eindigt."""
    q = [P[0][:2]]
    for y, u, *s in P[1:]:
        a, v = q[-1]
        if s: q += [(a-l, w) for l, w in leden(f'{s[0]}{a-y:.3f}{u-v:+.3f}', v)[1:]]
        else: q.append((y, u))
    return q


def om_88(g, x0, x1, P, U, mat=HOUT, links=1, rechts=1):
    """Een lijst om een voorwerp voor de wand, met een gemeten profiel: een voorstuk en keerstukken in verstek; zonder keerstuk is het einde recht afgesneden."""
    W = [(round(v, 1), round(g.H-y, 1)) for y, v in rond_88(P)]; W = [w for i, w in enumerate(W) if not i or w != W[i-1]]; r = lambda Q: [round(w, 2) for p in Q for w in p]; z, t = W[0][1], W[-1][1]
    def doe():
        g.zet(mat, 1, round(x0+U*links, 2), round(x1-U*rechts, 2), r([(3-U, z), *[(-U-v, h) for v, h in W], (3-U, t)]), links, -rechts, 0)
        if links: g.zet(mat, 0, round(-x0-U, 2), 2, r([(x0+3, z), *[(x0-v, h) for v, h in W], (x0+3, t)]), 1, 0, 0)
        if rechts: g.zet(mat, 0, round(x1-U, 2), 2, r([(x1-3, z), *[(x1+v, h) for v, h in W], (x1-3, t)]), -1, 0, 0)
    g.samen(doe)


def helling_88(g, v, y0, u0, y1, u1, diep=0., mat=HOUT):
    """Een stuk waarvan de voorkant te lood helt: op hoogte y0 steekt het u0 uit en op y1 u1."""
    k = (u1-u0)/(y0-y1); a = -u0-k*y0
    for d in zonder_gaten(g.vorm(v)): g.zet(mat, 0, round(a+k*g.H, 3), round(diep, 2), rond(Polygon([(x, g.H-y) for x, y in d.exterior.coords])), round(-k, 5), 0, 1)


def gleuf_88(x0, x1, y0, y1): r = (x1-x0)/2; return LineString([(x0+r, y0+r), (x0+r, y1-r)]).buffer(r, quad_segs=5)


def groef_88(g, v, U, gaten, d=1.3, mat=HOUT):
    """Een plat stuk met uitgestoken groeven of vakjes; de bodem ligt d dieper dan het voorvlak U."""
    G = unary_union([g.vorm(p) for p in gaten]); V_80(g, v, U, 0, mat, list(delen(G))); [V_80(g, d_.buffer(.4), U-d, 0, mat) for d_ in delen(G)]


def kussen_88(g, vak, U, h, plat=0., mat=HOUT):
    """Een diamantkop op een rechthoekig veld; met `plat` een afgeknotte, met kanten van die breedte."""
    x0, y0, x1, y1 = vak
    if plat: q = box(*vak).buffer(-plat, join_style=2); V_80(g, q, U+h, 0, mat); return rand_(g, q, f'p{plat}-{h}', U+h, 0, mat)
    a, c, m = min(x1-x0, y1-y0)/2-.15, (x0+x1)/2, (y0+y1)/2
    if x1-x0 <= y1-y0: nokkop(g, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (c, y0+a), (c, y1-a), U, h, mat)
    else: nokkop(g, [(x1, y0), (x1, y1), (x0, y1), (x0, y0)], (x1-a, m), (x0+a, m), U, h, mat)


def lijf_88(g, doe, mat=HOUT):
    """Beeldhouwwerk dat zijn helper in steen zet, omgezet in een ander materiaal."""
    def om(v):
        if isinstance(v, dict): v['g'] = [om(w) for w in v['g']]
        elif v[0] == N: v[0] = mat
        return v
    i = len(g.b.d); doe(); g.b.d[i:] = [om(v) for v in g.b.d[i:]]


def zigzag_88(g, x0, y0, x1, y1, U, n, mat):
    """Een geweven zigzagband tussen twee lijnen."""
    ligt = x1-x0 > y1-y0; a, e, b, d = (x0, x1, y0, y1) if ligt else (y0, y1, x0, x1); p = [(a+(e-a)*i/n, d-1.8 if i % 2 else b+1.8) for i in range(n+1)]; k = [box(a, w-.5, e, w+.5) for w in (b+.7, d-.7)]
    q = [LineString(p).buffer(.7, cap_style=2, join_style=2), *k]; f = (lambda v: v) if ligt else (lambda v: Polygon([(y, x) for x, y in v.exterior.coords]))
    for v in q: V_80(g, f(v), U+.5, 0, mat)


def weef_88(g, naam, vak, U, mat, niveau=.4, binnen=None):
    """Een geweven of geborduurde tekening naar de plaat, als dunne draden op het doek."""
    q = unary_union(lijnwerk(g.k, naam, vak, niveau, .4, 0., .06, .1)).buffer(.08); verf_81(g, (q if binnen is None else q.intersection(binnen)).simplify(.12), U, mat, .5)


def slag_88(p, r0, a0, s0, n0, tussen, q, r1, a1, s1, n1):
    """Een doorlopende S-krul: een voluut om p, de punten ertussen, en een voluut om q. Elke voluut begint buiten bij hoek a en draait n slagen met richting s naar binnen."""
    def rol(c, r, a, s, n): k = int(14*n); return [(c[0]+r*(1-.84*i/k)*math.cos(math.radians(a+s*360*n*i/k)), c[1]+r*(1-.84*i/k)*math.sin(math.radians(a+s*360*n*i/k))) for i in range(k+1)]
    return vloei(rol(p, r0, a0, s0, n0)[::-1]+tussen+rol(q, r1, a1, s1, n1), 2)


def schub_88(g, x0, x1, y0, y1, n, rijen, U, mat=HOUT):
    """Rijen hangende schubben die elkaar verspringend dekken."""
    w, h = (x1-x0)/n, (y1-y0)/rijen
    def maak():
        for j in range(rijen):
            for i in range(n+j % 2):
                c = x0+w*(i+.5-(j % 2)/2); a, e = max(x0, c-w/2), min(x1, c+w/2); r = w/2
                if e-a < w*.3: continue
                q = Polygon([(c-r, y0+h*j), (c+r, y0+h*j), (c+r, y0+h*(j+1)-r*.5), *[(c+r*math.cos(t), y0+h*(j+1)-r*.5+r*.9*math.sin(t)) for t in (math.pi*k/8 for k in range(1, 8))], (c-r, y0+h*(j+1)-r*.5)]).intersection(box(x0, y0, x1, y1+r)); q = q.buffer(-.25, join_style=2)
                helling_88(g, q, y0+h*j, U+.5, y0+h*(j+1)+r*.4, U+1.7, 0, mat)
    g.samen(maak)


# ---- 1: de schoorsteenwand ----
def boezem_88(g, m):
    """Het bovenstuk van de schouw: lijst met triglyphen en leeuwenkoppen, twee hermpilasters en een schilderij in gesneden rolwerk."""
    U = 30; F = [(416.8+60.1*i-17, 133, 416.8+60.1*i+17, 153) for i in range(7)]; V_80(g, (365, 130, 829, 386), U, 0, HOUT, F); [vak_80(g, p, U, 'r.6+.6 k2-1.8 r.5', HOUT, diep=0) for p in F]
    om_88(g, 365, 829, [(130, .6), (129.4, .6), (122, 6.6, 'k'), (122, 19), (114, 19), (114, 20), (110.4, 20), (103.4, 29.6, 'o'), (103.4, 31), (100, 31)], U); om_88(g, 365, 829, [(172, 1), (168, 1), (168, 2), (165, 2), (165, 2.6), (160, 5, 'o'), (160, 6), (157, 6)], U)
    for i in range(6):
        c = 446.8+60.1*i; groef_88(g, [(c-11, 129), (c+11, 129), (c+8, 157), (c-8, 157)], U+6, [gleuf_88(c+s*3.6-1.5, c+s*3.6+1.5, 133, 154) for s in (-1, 1)]); V_80(g, [(c-16, 122.4), (c+16, 122.4), (c+11, 130), (c-11, 130)], U+14, 0, HOUT)
    for c in [386+(i and 60.8+60.1*(i-1)) for i in range(7)]+[808]: V_80(g, (c-9, 160.6, c+9, 165), U+7, 0, HOUT); V_80(g, [(c-9, 165), (c+9, 165), (c+4, 168.6), (c-4, 168.6)], U+6, 0, HOUT); bol(g, c, 170.4, 1.6, 2, hoog=2, uit=U+2, mat=HOUT); g.knop(c, 162.8, 1.3, 'k.5+.7 r.5', U+7, NOTEN)

    def kant():
        c = 386; V_80(g, (c-9.6, 98, c+9.6, 121), U+28, 0, HOUT); leeuw(g, c, 109, 9.4, U+28, HOUT); helling_88(g, [(c-10, 120.6), (c+10, 120.6), (c+8.4, 157), (c-8.4, 157)], 120.6, U+20, 157, U+7)
        [bloemblad(g, c+t*4.4, 123+6*j, 9, 6, 180, 2, U+19.4-2.1*j, .5, HOUT) for j in range(4) for t in ((-1, 1) if j % 2 == 0 else (0,))]; bloem(g, c, 151, 4, 5, U+9.4, HOUT, 1)
        c, V = 387, U+7; ion(g, c, 172, 186.4, 11.4, V, HOUT, 0); V_80(g, (c-11, 186, c+11, 217), V, 0, HOUT); kop(g, c, 196.6, 21, V, 'golf', HOUT); g.vlak(Polygon([(c-16, 217), (c-16, 214), *[(c+16*math.cos(t), 214-4.6*math.sin(t)) for t in (math.pi*(1-i/12) for i in range(13))], (c+16, 217)]), V+2.4, 0, HOUT)
        om_88(g, 371, 403, [(224, 0), (222, 0), (217, 3.6, 'k'), (217, 4.4), (215.6, 4.4)], V); groef_88(g, [(371, 224), (403, 224), (398.6, 359), (376, 359)], V, [Polygon([(384, 286), (384.6, 284), (387, 282.6), (389.4, 284), (390, 286), (388.2, 354), (387, 356.6), (385.8, 354)]), *[Polygon([(c+s*q, y) for q, y in ((5.4, 299), (7.2, 297.6), (9, 299), (8, 351), (6.6, 354), (5.6, 351))]) for s in (-1, 1)]])
        kring(g, c, 231, 4.6, 'r.6+1.2 t1.6+.6 r.4-1.2', V, HOUT); R = lambda *P, r=1.1: steel(g, vloei(list(P), 4), r, r*.7, V, 1.1, HOUT); R((c, 235.4), (c, 240))
        for s in (-1, 1): R((c+s*2, 241), (c+s*6, 247), (c+s*11, 250), (c+s*13.4, 243), (c+s*13, 237)); R((c+s*13, 251), (c+s*9, 256), (c+s*4, 257), (c+s*2, 263)); krul(g, c+s*3.4, 271.6, 2.6, s, 270, 1.1, .4, uit=V, mat=HOUT); bloemblad(g, c+s*4, 252, 7, 3.4, s*118, 1.2, V, .7, HOUT)
        bloemblad(g, c, 262, 9, 4, 180, 1.6, V, .8, HOUT); bol(g, c, 276, 1.8, 2.2, uit=V, mat=HOUT); om_88(g, 375, 399, [(371, 5), (369, 5), (369, 3.4), (366, 3.4, 't'), (363.4, 1.6), (362.6, 1.6), (359, 0, 'h')], V); V_80(g, (370, 370.6, 404, 379.4), V+5, 0, HOUT); V_80(g, (367.6, 379, 406.4, 386.4), V+6, 0, HOUT)
    beide(g, m, kant)
    # gesneden rolwerk om het schilderij
    lijst_ = box(435.5, 200, 758.5, 352); snijwerk_85(g, (409, 173, 785, 378), U, 5, as_=m, kant=-1, grond=0, rond_op=1.8, mat=HOUT, bron=B_88, cel=.6, binnen=box(409, 173, 785, 378).difference(lijst_.buffer(1.4, join_style=2)))
    rand_(g, lijst_, 'r1.2+4 k1.4-.8 r6-.8 r.8+1 k2.6-2.4 r.5', U, 1, HOUT); q = lijst_.buffer(-5.4, join_style=2).exterior; kralen_86(g, list(q.coords), 6.5, 2.7, 2.5, U+2.8, HOUT); prent_81(g, 'land', (448, 212.6, 746, 339), U+1, binnen=(447.4, 212, 746.6, 339.6), grond=AHORN, lijn=NOTEN, niveau=.3)


def mantel_88(g, m):
    """De schoorsteenmantel met geknorde lijst en gecanneleerde fries, op twee gestapelde pilasters."""
    U = 38; om_88(g, 368, 826, [(441, .6), (440, .6), (437.4, 2.4, 'k'), (437.4, 4), (435, 4), (435, 9), (434, 10), (413, 22, 'k'), (413, 22.6), (411, 22.6), (411, 24), (406, 28, 'h'), (399, 28), (399, 28.6), (391, 37, 'o'), (391, 38), (387, 38), (386, 36.6)], U)
    kralen_80(g, 344, 850, 408.7, 2.3, 74, U+23.4, HOUT, 3.4); V = (377, 397); W = lambda x: abs(x-m) < 16 or abs(abs(x-m)-210) < 13
    def knor(x):
        """Een knor: een ei in een kelk, met een lob die naar onder toe opzij zwaait, en een smallere lob ertussen."""
        K = lambda y: 423.5+(y-423.5)/.87; steel(g, vloei([(x, K(420)), (x+.6, K(425)), (x+4, K(430)), (x+10, K(433.6))], 4), 4.4, 1.4, 4.2, 1, HOUT); steel(g, vloei([(x+6.6, K(417)), (x+7.2, K(424)), (x+10.6, K(429.6)), (x+16, K(433.4))], 4), 1.7, 1, 5, 1.6, HOUT); bol(g, x, K(420.4), 2.6, 4.4, uit=6.8, hoog=2.6, mat=HOUT); steel(g, vloei([(x-6, K(415.4)), (x-3.6, K(418)), (x-1.4, K(414.6)), (x+1.4, K(414.6)), (x+3.6, K(418)), (x+6, K(415.4))], 3), .9, .9, 1.6, 1.4, HOUT)
    beide(g, m, lambda: kantel_88(g, 423.5, U+17, 30, lambda: [knor(403+13.7*i) for i in range(13)]))
    blad_op(g, m, 411.6, 434, 27, U+18, 4, HOUT)
    G = [gleuf_88(m+7.2*i-2.25, m+7.2*i+2.25, 442.6, 457.4) for i in range(-27, 28)]; groef_88(g, (368, 440, 826, 482.4), U, G); om_88(g, 368, 826, [(473, .8), (471, .8), (471, 1.8), (464, 1.8), (464, 2.4), (460, 4.4, 'k'), (459.6, 4.4)], U)

    def kant():
        c = 387; helling_88(g, [(V[0], 405.6), (V[1], 405.6), (396, 482), (378, 482)], 405.6, U+25, 482, U+4); kop(g, c, 420.6, 17, U+20.4, 'blad', HOUT); hangblad(g, c, 431, 457, 19, U+11.6, 5, 5, HOUT); [bloemblad(g, c+s*1.4, 461+4*j, 8-j, 5, 180-s*(46-14*j), 2, U+8-j*1.2, .7, HOUT) for j in range(3) for s in (-1, 1)]; bloemblad(g, c, 470, 10, 6, 180, 2.4, U+5, .8, HOUT)
        # van boven naar onder: kapiteel, schacht met groeven, ionisch kapiteel, blok met diamant, tweede schacht en postament
        u = 35; V_80(g, (367.4, 482, 407.4, 804), 24, 0, HOUT); om_88(g, 374, 400, [(490.4, 0), (486, 2.4, 'h'), (486, 3.6), (485, 3.6), (482.4, 5.6, 'k'), (481.8, 5.6)], u); groef_88(g, [(374, 490), (400, 490), (397.5, 549), (377, 549)], u, [*[gleuf_88(c+s*6.6-2.1, c+s*6.6+2.1, 500.6, 544) for s in (-1, 0, 1)], *[Point(c+s*6.8, 496.4).buffer(1.9) for s in (-1, 0, 1)]])
        ion(g, c, 547.4, 558, 12.6, u, HOUT, 0); V_80(g, [(374.6, 557.6), (399.4, 557.6), *vloei([(399.8, 561), (401, 565), (405, 570)], 4), *vloei([(369, 570), (373, 565), (374.2, 561)], 4)], u, 0, HOUT); nokkop(g, [(380, 562.6), (c, 558.6), (394, 562.6), (c, 566.6)], (c-.2, 562.4), (c+.2, 562.8), u, 2, HOUT)
        V_80(g, (369, 569.6, 405, 590.4), u+3, 0, HOUT, [(371.4, 574.6, 402.6, 586.4)]); vak_80(g, (371.4, 574.6, 402.6, 586.4), u+3, 'r.5+.4 k1.2-1.4 r.4', HOUT, diep=0); kussen_88(g, (373.6, 576.8, 400.4, 584.2), u+2, 2.4)
        groef_88(g, [(369.6, 590), (404.4, 590), (397.4, 710.6), (376.6, 710.6)], u, [*[Polygon([(c+s*8.4-2.9, 603), (c+s*8.4, 600.6), (c+s*8.4+2.9, 603), (c+s*6.4+2, 703), (c+s*6.4, 705.4), (c+s*6.4-2, 703)]) for s in (-1, 0, 1)], *[Point(c+s*8.6, 594.8).buffer(2.4) for s in (-1, 0, 1)]])
        om_88(g, 375, 399, [(731, 6), (721, 6), (721, 5), (712, 0, 'h'), (712, .8), (710, .8)], u); V_80(g, (369, 721, 405, 732), u+6, 0, HOUT); om_88(g, 367.6, 406.4, [(745.6, 0), (742, 3.4, 'h'), (742, 5), (740.4, 5), (737, 3, 't'), (732.4, 5, 'k'), (731, 3)], u+6)
        V_80(g, (367.6, 745, 406.4, 780.4), u+6, 0, HOUT, [(373, 750.6, 400.4, 774.4)]); vak_80(g, (373, 750.6, 400.4, 774.4), u+6, 'r.6+.6 k2-2 r.5', HOUT, diep=0); kussen_88(g, (376.8, 754.4, 396.6, 770.6), u+4.6, 3, 4.4); om_88(g, 367.6, 406.4, [(792, 4), (788.6, 4), (786, 2.6, 'k'), (780, 0, 'h')], u+6); V_80(g, (362.6, 791, 411.4, 804), u+11, 0, HOUT)
    beide(g, m, kant)


def vlam_88(g, x, y, h, b, z, u, mat):
    """Een platte vlamtong van `h` hoog en `b` breed: onderaan bol, met een punt die `z` opzij slingert."""
    T = [i/22 for i in range(23)]; hart = lambda t: x+z*t*math.sin(5.2*t); half = lambda t: b/2*math.sin(math.pi*(.1+.9*t)**.6)
    V_80(g, [(hart(t)-half(t), y-h*t) for t in T]+[(hart(t)+half(t), y-h*t) for t in T[-2::-1]], u, 2, mat)


def haard_88(g, m):
    """De nis van zwart marmer met kussens en rozetten van grijs marmer, met een smeedijzeren hek en een houtvuur."""
    U, D, F = 20, 44, 804; V_80(g, (406, 482, 788, F), U, 0, ZWARTMARMER, [(441, 518, 753, F)])
    g.lijst([(441, F), (441, 518), (753, 518), (753, F)], 'r.8+1 k1.4-1', U, 0, ZWARTMARMER, 1)
    for x0, x1 in ((431, 441), (753, 763)): V_80(g, (x0, 508, x1, F), -.4, D, ZWARTMARMER)
    V_80(g, (441, 508, 753, 518), -.4, D, ZWARTMARMER); V_80(g, (441, 482, 753, F), -D, D+12, BAK); V_80(g, (441, 791.6, 753, F), U-.6, D, GRIJSMARMER)
    def roos(x, y, r): g.knop(x, y, r, f'r.8+1 t{r*.16:.2f}+.8 r.6-.4 h{r*.2:.2f}-.7', U, GRIJSMARMER); bloem(g, x, y, r*.7, 8 if r > 10 else 6, U+.8, GRIJSMARMER, 1)
    X = [(427.4, 13), (450, 8.6), (473, 13), (495.6, 8.6), (518.4, 13), (542, 9), (566, 13)]; [roos(x, 502.6, r) for x, r in X+[(2*m-x, r) for x, r in X]]; roos(m, 502.6, 10)
    for i in range(1, 13): [roos(x, 502.6+24.05*i, 11.6 if i % 2 == 0 else 8.4) for x in (425.6, 2*m-425.6)]
    # het hek staat voor de nis
    H, S = 27, STAAL; staf = lambda P, r=1.3, e=None: steel(g, P, r, e or r, H, 1.3, S); rol = lambda x, y, r, k, b, P=None, sl=1.6: krul(g, x, y, r, k, b, sl, .26, None if P is None else vloei(P, 4), H, S); V_80(g, (444, 588.6, 750, 594), H+2, -H+4, S); V_80(g, (446, 772, 748, 779), H+2, -H+4, S)

    def kant():
        V_80(g, (442.4, 573, 448.6, 802), H+4, -H+6, S); V_80(g, (437, 800, 455, 804), H+9, -H+12, S); g.draai(437.6, 573, 12, [(0, 0), (1, 1.4), (3, 1.4), (4, 0), (27, 9), (28, 12), (31, 12.6), (32.6, 11), (32.6, 8)], H, mat=S); [bol(g, 437.6+t, 551, 2, 3, uit=H+17.4-abs(t)*.32, hoog=2, mat=S) for t in (-10, 0, 10)]
        # krullen op de bovenregel
        for K in (((583, 533.5), 9.5, 20, -1, 1.8, [(594.4, 543), (594, 552), (586, 562), (574, 565)], (565.4, 552), 5.6, 150, 1, 1.6), ((582, 577), 10.4, -90, 1, 2, [(570, 567), (558, 580), (548, 587)], (540, 576), 10.4, 80, 1, 2),
                  ((559.5, 568), 5, -60, 1, 1.5, [(552, 561.5), (540, 565), (531, 561.6)], (533.6, 552.4), 5.4, 170, 1, 1.6), ((513, 577.6), 10.2, -70, 1, 2, [(508, 566.4), (498, 571.6), (488, 581), (480, 586)], (473, 576.6), 8.6, 70, 1, 1.8),
                  ((491.6, 567.6), 5.8, -100, -1, 1.5, [(500, 562.6), (512, 565.6), (521, 561.6)], (517.4, 552.4), 5.4, 10, -1, 1.6)): p = slag_88(*K); staf(p, 1.3)
        krul(g, 461, 583, 4, 1, 60, 1.4, .34, [(476, 588), (468, 588)], H, S)
        staf([(526, 589), (526, 536)], 1.8, 1.2); [krul(g, 526+s*5.4, 544, 3.4, s, 90, 1.3, .3, [(526+s*1, 552)], H, S) for s in (-1, 1)]; [bloemblad(g, 526, 537, 11, 4.4, a, 2, H, .9, S) for a in (-38, 0, 38)]; [V_80(g, (x-1.4, 586, x+1.4, 596.6), H+3, -H+3, S) for x in (513, 540, 582)]
        # kniestukken onder de regel en tralies in de onderhoeken
        staf(vloei([(449, 658), (468, 652), (484, 632), (497, 608), (512, 607)], 5), 1.5); krul(g, 512, 603, 4.4, -1, 270, 1.2, .34, None, H, S); staf([(448, 606), (500, 606)], 1.3); rol(462, 616, 5, 1, 90, [(449, 634), (456, 628)]); rol(472, 632, 5.4, -1, 180, [(488, 622), (482, 634)]); rol(480, 614, 4, 1, 90, [(492, 612), (487, 608)]); rol(456, 676, 4, 1, 0, None, 1.2); rol(456, 690, 4, -1, 0, None, 1.2)
        for d in (0, 7.4): staf([(448, 697+d*1.5), (524-d*1.6, 772)], 1.1)
        n = 12; staf([(448+76*i/n, 697+75*i/n) if i % 2 == 0 else (448+76*i/n-3.4, 697+75*i/n+7) for i in range(n+1)], .6); staf([(449+5.6*i, 772 if i % 2 else 765) for i in range(13)], .6); staf([(449, 765), (514, 765)], .8); staf([(455, 712), (455, 765)], .9); staf([(449 if i % 2 else 455, 708+5.6*i) for i in range(11)], .6)
    beide(g, m, kant); V_80(g, (593.6, 487, 600.4, 804), H+4, -H+6, S); [V_80(g, (591, y, 603, y+5), H+5, -H+7, S) for y in (531, 575)]; [bloemblad(g, m, 489, 13, 5, a, 2.4, H+1, .9, S) for a in (-52, -26, 0, 26, 52)]
    # het vuur achter het hek
    for x0, x1, u, y, r in ((520, 690, -14, 780, 11), (506, 668, -30, 779, 12), (540, 704, -25, 760, 9)): blok_hout(g, x0, x1, u, y, r)
    for x, h, b, z, u, k in ((536, 92, 30, 7, -27, RO), (570, 138, 42, -9, -26, RO), (614, 158, 46, 10, -27, RO), (656, 118, 38, -8, -26, RO), (684, 74, 24, 6, -27, RO), (552, 78, 24, -6, -23, BAK), (590, 118, 32, 8, -22, BAK), (632, 104, 30, -7, -23, BAK), (668, 70, 22, 6, -22, BAK), (566, 56, 18, 4, -20, GE), (601, 82, 22, -5, -19, GE), (640, 62, 19, 5, -20, GE)): vlam_88(g, x, 760, h, b, z, u, k)


def lambris_88(g):
    """De lambrizeering naast de schouw, met gesneden fries en een paneel met verhoogde hoeken."""
    a, e, U, V = 182, 367, 5, 9; P, Q, R, C = (225, 540, 324.6, 694), (225, 736, 325, 762), (211, 497, 339, 521), 274.8; S_ = ((188, 208.4), (341.4, 361.4)); V_80(g, (a, 482, e, 804), U, 0, HOUT, [P, Q, R])
    top = [(496, .6), (493, 2.4, 'h'), (493, 3.4), (492, 3.4), (487, 3, 't'), (486, 3.4), (486, 5), (483, 7, 'k'), (483, 8), (481, 8)]; om_88(g, a, e, top, U, links=0, rechts=0); onder = [(727, .8), (722, 2.6, 'h'), (721, 2.6), (709.6, 7.6, 't')]; om_88(g, a, e, onder, U, links=0, rechts=0); om_88(g, a, e, [(527, 0), (526, .8), (522.6, 2.8, 'k'), (522.6, 3.4), (521, 3.4)], U, links=0, rechts=0); V_80(g, (a, 779, e, 804), U+5, 0, HOUT); om_88(g, a, e, [(779.4, 5), (777, 3, 'k')], U, links=0, rechts=0)
    for x0, x1 in S_:
        V_80(g, (x0, 495, x1, 804), V, 0, HOUT, [(x0+1.6, 497.4, x1-1.6, 520.6)]); om_88(g, x0, x1, top, V); om_88(g, x0, x1, [(727, .8), (722, 2.6, 'h'), (721, 2.6), (719.6, 2.6), (710.6, 8.6, 't')], V); V_80(g, (x0-1, 779, x1+1, 804), V+5, 0, HOUT); vak_80(g, (x0+1.6, 497.4, x1-1.6, 520.6), V, 'r.5+.5 k1.2-1.7 r.4', HOUT, diep=0); c = (x0+x1)/2; [bloemblad(g, c, 509, 11.4, 5.4, d, 2, V-1.2, .8, HOUT) for d in (-36, 36, 144, 216)]; bol(g, c, 509, 1.8, 1.8, uit=V-1, mat=HOUT); kussen_88(g, (x0+2.6, 728, x1-2.6, 776), V, 2.6)
    vak_80(g, R, U, 'r.5+.5 k1.4-2 r.4', HOUT, diep=0); golf_(g, [232, 262, 292, 321], 509, 8.4, U-1.5, HOUT, 1, 6); vak_80(g, Q, U, 'r.6+.8 o2.4-2.6 r1', HOUT, op=(.6, 1.2), diep=0)
    vak_80(g, P, U, 'r.8+.8 o3-2.2 r1', HOUT, diep=0); u = U-1.4
    for h in hoek_84(C, 235.6, 550, 613.6, 271.6, 258, 583.6, 0)+hoek_84(C, 235.6, 683.4, 619.8, 271.6, 258, 649.6, 0): h = g.vorm(h); V_80(g, h, u+1.4, 0, HOUT); rand_(g, h, 'r.7+1.2 o2.8-1.7 r.8-.5', u+1.4, 1, HOUT)
    V_80(g, (263.6, 590, 286, 644), u+1.4, 0, HOUT); rand_(g, (263.6, 590, 286, 644), 'r.6+1.2 k1.8-1.2 r.4', u+1.4, 1, HOUT); kussen_88(g, (267, 593.4, 282.6, 640.6), u+1.4, 4)


def gobelin_88(g):
    """De geweven behangsels: een landschap met boomen in een rand van ranken en zigzagbanden."""
    U = 1.2; z = unary_union([box(328, 98, 366, 135), box(328, 384, 366, 415), box(344, 413, 366, 480)]); deur_ = unary_union([box(59, 333, 223, 374), box(59, 333, 184, 482)]); V_80(g, (60, 155, 314, 480), U, 0, WI); V_80(g, [(60, 99), (366, 99), (366, 480), (314, 480), (314, 155), (60, 155)], U+.4, 0, RO)
    weef_88(g, 'boomL', (62, 156.4, 313, 469), U, GR, .3, box(62, 156.4, 313, 469).difference(deur_)); weef_88(g, 'randL', (62, 113, 324, 144), U+.4, GE); weef_88(g, 'staandL', (326, 113, 355.4, 469), U+.4, GE, .4, box(326, 113, 355.4, 469).difference(z))
    zigzag_88(g, 60, 99, 330, 112, U+.4, 62, GE); zigzag_88(g, 60, 145, 314, 155, U+.4, 60, GE); zigzag_88(g, 314, 155, 325, 480, U+.4, 74, GE); zigzag_88(g, 356, 130, 366, 480, U+.4, 80, GE)
    x1 = 1044.6; z = unary_union([box(828, 98, 866, 135), box(828, 384, 866, 415), box(828, 413, 850, 480)]); deur_ = unary_union([box(971, 333, 1046, 374), box(1010, 333, 1046, 482)]); V_80(g, (882, 155, x1, 480), U, 0, WI); V_80(g, [(828, 99), (x1, 99), (x1, 155), (882, 155), (882, 480), (828, 480)], U+.4, 0, RO)
    weef_88(g, 'boomR', (884, 156.4, 1033, 469), U, GR, .3, box(884, 156.4, 1033, 469).difference(deur_)); weef_88(g, 'randR', (872, 113, 1033, 144), U+.4, GE); weef_88(g, 'staandR', (838, 113, 869, 469), U+.4, GE, .4, box(838, 113, 869, 469).difference(z))
    zigzag_88(g, 864, 99, x1, 112, U+.4, 42, GE); zigzag_88(g, 882, 145, x1, 155, U+.4, 38, GE); zigzag_88(g, 871, 155, 882, 480, U+.4, 74, GE); zigzag_88(g, 828, 130, 838, 480, U+.4, 80, GE)
    for a, e in ((182, 366), (828, 1012)): n = 46; [V_80(g, (a+4*i+.2, 469, a+4*i+3.8, 480.6), U+2.2, 0, GE if i % 2 else RO) for i in range(n)]


def deurhoek_88(g, x0):
    """De hoek van de deuromlijsting vanaf x0: kroonlijst, geknorde fries, schubben en een hermpilaster."""
    U, c, e = 14, 165.5, 181; V_80(g, (x0, 335.4, e, 411), U-6, 0, HOUT); om_88(g, x0, e, [(352, 2), (350.6, 2), (347, 7, 'k'), (347, 28), (341.4, 28), (341.4, 30), (337, 37.6, 'o'), (337, 39), (335, 39)], U, links=0); om_88(g, x0, e, [(371, 1), (369, 1), (369, 1.6), (352, 8, 't')], U-6, links=0)
    g.samen(lambda: [bol(g, x, 360.6, 3.6, 7.6, 7.6, 24, 6, U-2.4, 0, HOUT) for x in [e+6-9*i for i in range(16)] if x0+4 < x and not c-12 < x < c+12])
    if x0 < 149: schub_88(g, x0, 149, 372, 396, 10, 3, U-6); om_88(g, x0, 149.5, [(411, 1), (398.6, 1), (398.6, 2), (397, 2)], U-6, links=0, rechts=0)
    V_80(g, (149.5, 351, e, 804), U-1, 0, HOUT); V_80(g, (c-10, 351, c+10, 373), U+4, 0, HOUT); kop(g, c, 361.4, 17, U+4, 'blad', HOUT); bloemblad(g, c, 372, 14, 7, 180, 2.4, U-1, .8, HOUT); [bloemblad(g, c+s*3, 373, 9, 4, 180-s*30, 1.8, U-1, .8, HOUT) for s in (-1, 1)]
    om_88(g, 153, 178, [(399, 3), (386.6, 3), (386.6, 1.6), (384, 0, 'h')], U-1); V_80(g, (153, 386, 178, 399), U+2, 0, HOUT, [(157.6, 391.6, 174, 397)]); V_80(g, (157, 391, 175, 397.4), U+.8, 0, HOUT); V_80(g, (151, 399, 180, 411), U+1, 0, HOUT, [(153, 400.6, 178, 409.4)]); V_80(g, (153, 400.6, 178, 409.4), U-.4, 0, HOUT); [bloemblad(g, c, 405, 11, 4, d, 1.6, U-.4, .8, HOUT) for d in (-68, 68, 112, 248)]; bol(g, c, 405, 1.8, 1.8, uit=U-.2, mat=HOUT)
    om_88(g, 152, 179, [(418, 0), (416, 0), (413, 2.6, 'k'), (413, 3.4), (411, 3.4)], U); ion(g, c, 416.6, 428, 11.6, U+1, HOUT, 0); V_80(g, (c-10, 424, c+10, 484), U-1, 0, HOUT); lijf_88(g, lambda: bustebeeld(g, c, 424.6, 58, U-.4, 1, 1, 1)); om_88(g, 154, 177, [(491, 0), (487, 1.6, 'h'), (487, 2.4), (484, 2.4), (480, 1.2, 't')], U)
    B = [(492, 522), (530, 551), (558, 579), (586, 608), (616, 638), (645, 668), (675, 697)]
    for i, (a, b) in enumerate(B):
        w = 11.6-.4*i; V_80(g, (c-w-1, a-1, c+w+1, b+1), U, 0, HOUT); schub_88(g, c-w, c+w, a, b-1, 3, 4 if i == 0 else 3, U)
        if i < 6: om_88(g, c-w-1, c+w+1, [(B[i+1][0], 0), (B[i+1][0]-1, 1), (b+1.4, 1), (b+1.4, 0)], U+.6)
    om_88(g, 155, 176, [(710, 3.6), (707, 3.6), (703, 1.6, 'k'), (697, 0, 'h')], U); V_80(g, (150, 709.6, e, 722), U+3, 0, HOUT); [g.knop(x, 715, 2, 'k.7+.9 r.4', U+3, NOTEN) for x in (156, 175)]; V_80(g, (151, 722, 180, 778), U+2, 0, HOUT, [(155.4, 725.6, 175.6, 773.4)]); vak_80(g, (155.4, 725.6, 175.6, 773.4), U+2, 'r.6+.6 k2-2 r.5', HOUT, diep=0); kussen_88(g, (158.8, 729, 172.2, 770), U+.6, 3); V_80(g, (150, 777.6, e, 804), U+4, 0, HOUT)


def deur_88(g):
    """De halve deur links, op de as afgesneden."""
    U, kn = 3, box(60, 0, 400, 900); V_80(g, (60, 410, 149.6, 804), U, 0, HOUT, [(74, 601, 133, 760)]); om_88(g, 60, 149.6, [(804, 4), (779, 4), (777.6, 3)], U, links=0, rechts=0); knip_rand(g, (-8.5, 429, 132.5, 580), 'r.6+1 o2.4-.6 r.6-.4', U, kn, HOUT)
    for s in (1, -1):
        Y = lambda y: 505+s*(y-505); q = Polygon([(67, Y(440)), (121.5, Y(440)), (121.5, Y(500.5)), (100, Y(500.5)), (67, Y(466))]); V_80(g, q, U+1.4, 0, HOUT); rand_(g, q, 'r.8+1.2 o3.4-1.8 r1.4 r.8+.6 k2.4-1.6 r.5', U+1.4, 1, HOUT); g.knop(97.6, Y(464), 6.4, 'r.8+1.6 h1.6-1 r.6 k2.4+1.6', U-.4, HOUT); bloem(g, 97.6, Y(464), 4, 5, U+1.6, HOUT, 1); [g.knop(x, Y(y), 3.2, 'r.6+1.2 h1-.6 k1.2+.8', U-.4, HOUT) for x, y in ((88, 457.6), (105.6, 458), (102, 476))]
    q = Polygon([(60, 468), (96.6, 505), (60, 542), (0, 505)]); V_80(g, q.intersection(kn), U+1.6, 0, HOUT); knip_rand(g, Polygon([(62, 470), (96.6, 505), (62, 540), (27.4, 505)]), 'r.8+1.6 k1.6-1 r5.6 r1+.8 k1.6-1.4 r.5', U+1.6, kn, HOUT); g.samen(lambda: [bol(g, 92-6.4*i*.72, 505+s*6.4*i*.72, 1.9, 1.9, uit=U+2.2, mat=HOUT) for i in range(7) for s in (-1, 1)]); [bloemblad(g, 62, 505, 17, 7, a, 2.6, U+1.2, .7, HOUT) for a in (20, 90, 160, 55, 125)]
    vak_80(g, (74, 601, 133, 760), U, 'r.8+1 o3-2.2 r1', HOUT, diep=0); q = box(88.5, 616, 118, 744.5); V_80(g, q, U-.2, 0, HOUT); rand_(g, q, 'r.6+.8 k1.8-1.2 r.4', U-.2, 1, HOUT)


def fig_1(g):
    m = 597; V_80(g, (60, 99, 1044.6, 804), 0, 14, WIT, [(436, 512, 758, 804)]); vloer_80(g, 60, 1044.6, 804, 84, dik=6, diep=0); V_80(g, (431, 804, 763, 810), 0, 60, GRIJSMARMER)
    boezem_88(g, m); mantel_88(g, m); haard_88(g, m); beide(g, m, lambda: lambris_88(g)); gobelin_88(g); deur_88(g); deurhoek_88(g, 60); spiegel_85(g, m, lambda: deurhoek_88(g, 149.5))


# ---- 2: een binnendeur met gebroken fronton ----
def kantel_88(g, y, u, hoek, doe):
    """Teken doe() op een vlak dat voorover helt, draaiend om de lijn op hoogte y die u voor de wand ligt."""
    i = len(g.b.d); doe(); d = g.b.d[i:]; del g.b.d[i:]; c, s, z = math.cos(math.radians(hoek)), math.sin(math.radians(hoek)), g.H-y; g.b.d.append({'g': d, 'm': [1, 0, 0, 0, 0, round(c, 5), round(-s, 5), round(s*z-u, 3), 0, round(s, 5), round(c, 5), round(z-c*z, 3)]})


def spiegels_88(Q, cx, cy):
    """Een hoekvorm met zijn drie spiegelbeelden om de as cx en de hoogte cy."""
    return [Polygon([(cx+s*(x-cx), cy+t*(y-cy)) for x, y in Q]) for s in (1, -1) for t in (1, -1)]


def paneel_88(g, vak, U, L, hoeken, hart, vorm='r.7+.7 o3-2.8 r1'):
    """Een deurpaneel: een lijst, daarbinnen een vlak raster waarin de hoekvormen en het hart verdiept liggen."""
    q = g.vorm(vak); rand_(g, q, L, U, 1, HOUT); w, h = leden(L)[-1]; u = U+h+1.6; q = q.buffer(-w+.2, join_style=2); G = [*hoeken, g.vorm(hart)]; V_80(g, q, u, 0, HOUT, G); [vak_80(g, v, u, vorm, HOUT, diep=0) for v in G]; return u


def fig_2(g):
    c, a, e, U, F = 223.5, 85.6, 361.4, 11, 1470; V_80(g, (a, 892, e, F), 0, 16, WIT); vloer_80(g, 66, 392, F, 46, dik=4, diep=16)
    # kroonlijst, met de bovenste lijst naar het fronton toe omhoog
    V_80(g, (a, 892, e, 971), U, 0, HOUT, [(121.4, 931, 208, 950), (2*c-208, 931, 2*c-121.4, 950)]); [vak_80(g, v, U, 'r.6+.8 o2.6-2.2 r1.2 r.5+.5 k1.2-1.2 r.4', HOUT, diep=0) for v in ((121.4, 931, 208, 950), (2*c-208, 931, 2*c-121.4, 950))]
    om_88(g, a, e, [(927, 1.6), (920, 1.6), (919.4, 2.4), (908, 7, 'k'), (908, 8), (903, 12, 'o'), (903, 13), (901.6, 13), (901.6, 18), (893, 18), (893, 18.6), (892, 18.6)], U); om_88(g, a, e, [(970, .6), (967, 1.6), (958, 1.6), (957, 2.4), (954.6, 5.4, 'k'), (954, 5.4)], U)
    V_80(g, [(150, 892.4), (207, 842), (240, 842), (297, 892.4)], U, 0, HOUT); S_ = [(892.4, 18), (884.6, 27, 'o'), (884.6, 29.6), (883, 29.6)]; ux, uz = .741, .672; r = lambda Q: [round(w, 2) for p in Q for w in p]
    def hoeklijst():
        W = [(v, g.H-y) for y, v in rond_88(S_)]; z = g.H; O = r([(3-U, W[0][1]), *[(-U-v, h) for v, h in W], (3-U, W[-1][1])]); g.zet(HOUT, 1, a+U, round(130+.384*(z-883), 2), O, 0, -.384, 1); g.zet(HOUT, 1, a+U, a+U, O, 1, 0, 0); g.zet(HOUT, 0, round(-a-U, 2), 2, r([(a+3, W[0][1]), *[(a-v, h) for v, h in W], (a+3, W[-1][1])]), 1, 0, 0)

    def helft():
        g.samen(hoeklijst); X = [(v, y-883) for y, v in rond_88(S_)]; Y = rond_88([(22, .6), (20.6, .6), (17.4, 5, 'k'), (17.4, 8), (16, 8), (14, 12, 'o'), (14, 18), (9.4, 18)])
        i = len(g.b.d); g.zet(HOUT, 1, 0, 101.2, r([(3-U, -9.4), *[(-U-v, -d) for v, d in X], (3-U, 0)]), .385, .907, 1); g.zet(HOUT, 1, -13.39, 101.2, r([(3-U, -22), *[(-U-v, -d) for d, v in Y], (3-U, -9.4)]), -1.1027, .907, 1); d = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': d, 'm': [ux, 0, -uz, 130, 0, 1, 0, 0, uz, 0, ux, round(g.H-883, 2)]})
        snij_ = [(209, 846), (205, 848), (206, 853), (199, 855), (195, 860), (199, 866), (198, 871), (193, 870), (190, 866), (185.6, 868), (184.4, 875), (188, 883), (196, 886.6), (204, 884), (207, 879), (203, 877), (204, 872), (208, 870), (205, 864), (208, 858), (211.4, 855), (211.4, 846)]; q = Polygon(vloei(snij_+snij_[:1], 3)).buffer(0).simplify(.3); V_80(g, q, U+3, 0, HOUT); V_80(g, q.difference(q.buffer(-1.5)), U+4, 0, HOUT); [g.knop(207, y, 1.5, 'k.6+.8 r.4', U+3, HOUT) for y in (865, 879)]
        # herm op een postament
        m = 105.5; V_80(g, (a, 970, 126, F), 7, 0, HOUT); V_80(g, (95.6, 954.6, 116.6, 970.4), U+7, 0, HOUT); kussen_88(g, (97.6, 957.6, 114.6, 967.6), U+7, 2.6); V = 13; ion(g, m, 970, 980, 10.4, V, HOUT, 0); V_80(g, (m-9, 978, m+9, 1003), V-2, 0, HOUT); kop(g, m, 987, 13, V-1, 'golf', HOUT); bol(g, m, 1002, 14, 6.4, 1, hoog=5, uit=V-2, mat=HOUT); bol(g, m, 995, 3.4, 4, hoog=5, uit=V-2, mat=HOUT)
        V_80(g, (90.6, 1002, 120.6, 1017.4), V+3, 0, HOUT); kussen_88(g, (93, 1004.4, 118.2, 1015), V+3, 2.8); X = lambda y: 14.8-3.8*(y-1017)/303; Q = [[(m-X(y0)+3.4, y0), (m+X(y0)-3.4, y0), (m+X(y1)-3.4, y1), (m-X(y1)+3.4, y1)] for y0, y1 in ((1022, 1114), (1124, 1214), (1224, 1315))]
        V_80(g, [(m-14.8, 1017), (m+14.8, 1017), (m+11, 1320.4), (m-11, 1320.4)], V, 0, HOUT, Q); [vak_80(g, q, V, 'r.6+.5 k1.8-1.7 r.5', HOUT, diep=0) for q in Q]
        om_88(g, m-12, m+12, [(1353.4, 3), (1352, 5), (1344, 7, 'h'), (1344, 8), (1342, 4.6), (1331, 6, 't'), (1331, 3), (1328, 3), (1328, 1.6), (1320, 0, 'h')], V); V_80(g, (89.4, 1343, 121.6, F), V+3, 0, HOUT, [(93, 1357.6, 118, 1460)]); vak_80(g, (93, 1357.6, 118, 1460), V+3, 'r.7+.6 o2.4-2 r.8', HOUT, diep=0)
        om_88(g, 89.4, 121.6, [(1356, 0), (1353, 2.6, 'k'), (1353, 4.6), (1347, 5.6, 't'), (1344, 3)], V+3)
    beide(g, c, helft)
    # het middenstuk met cartouche, en de drie consoles
    V_80(g, (210.6, 847, 236.4, 892.4), U+8, 0, HOUT, [(214.4, 851.6, 232.6, 888)]); vak_80(g, (214.4, 851.6, 232.6, 888), U+8, 'r.8+.6 o2-2.2 r.8', HOUT, diep=0); om_88(g, 210.6, 236.4, [(849, .6), (847, 1.6, 'h'), (847, 2), (842.6, 5.6, 'o'), (842.6, 6.6), (841, 6.6)], U+8)
    for m in (105.6, c, 2*c-105.6):
        V_80(g, (m-12.4, 896.6, m+12.4, 902), U+19.4, 0, HOUT); helling_88(g, [(m-12, 901.6), (m+12, 901.6), (m+10, 954.6), (m-10, 954.6)], 901.6, U+16, 954.6, U+4); kop(g, m, 910.6, 15, U+13, 'blad', HOUT); [bol(g, m+6.4*t, 923.6, 1.7, 1.7, uit=U+11, mat=HOUT) for t in (-1, 0, 1)]; blad_op(g, m, 927.6, 953.6, 22, U+7, 4, HOUT, omlaag=1)
    for v in ((130.6, 921.6, 149.4, 925), (180, 921.6, 199, 925), (153.6, 961.4, 175, 965.4), (213, 961.4, 234, 965.4)): beide(g, c, lambda: kussen_88(g, v, U+1.6, .9)) if v[0] < 200 else kussen_88(g, v, U+1.6, .9)
    beide(g, c, lambda: [g.knop(x, y, 1.7, 'k.6+.9 r.5', U+u, NOTEN) for x, y, u in ((164.4, 923, 1.6), (164.4, 898, 18), (135, 963.4, 1.6), (194.4, 963.4, 1.6))])
    # de deurvleugel met twee paneelen
    u = 6; A, B = (148, 1006, 299, 1200), (147, 1236.6, 298, 1430.6); R = [(148.4, 976, 298.6, 1001), (148.4, 1206, 298.6, 1230), (147.4, 1437, 297.6, 1462)]; V_80(g, (126, 970, 321, F), u, 0, HOUT, [A, B]); g.lijst([(126, F), (126, 970.4), (321, 970.4), (321, F)], 'r.6+1.4 k2-1.4', u, 0, HOUT)
    for x0, y0, x1, y1 in R: V_80(g, (x0, y0, x1, y1), u+.8, 0, HOUT); om_88(g, x0, x1, [(y0+6, .8), (y0+5, .8), (y0+2, 2.6, 'k'), (y0+2, 3), (y0, 3)], u+.4, links=0, rechts=0); om_88(g, x0, x1, [(y1, .8), (y1-1, .8), (y1-4, 2.6, 'k'), (y1-4, 3), (y1-6, 3)], u+.4, links=0, rechts=0)
    for (x0, y0, x1, y1), dx, dy in ((A, 0, 0), (B, -1, 230.6)):
        H_ = spiegels_88([(165.4, 1023), (220.4, 1023), (220.4, 1068.4), (200.4, 1068.4), (200.4, 1052.6), (184.6, 1052.6), (184.6, 1071.4), (197.4, 1071.4), (197.4, 1100), (165.4, 1100)], c, 1103); paneel_88(g, (x0, y0, x1, y1), u, 'r.8+1 o3-2.6 r4 r.6+.6 k2-1.2 r.6', [translate(h, dx, dy) for h in H_], (204+dx, 1076+dy, 243+dx, 1130+dy))


# ---- 3: een wandbetimmering met een boog ----
def fig_3(g):
    c, a, e, U, F = 508, 369, 647, 4, 1471; V_80(g, (a, 984, e, F), 0, 16, WIT); vloer_80(g, a, e, F, 30, dik=4, diep=16); V_80(g, (a, 984, e, 1107), U, 0, HOUT, [(429, 1049, 587, 1078.6)]); vak_80(g, (429, 1049, 587, 1078.6), U, 'r.5+.4 k1.6-1.6 r.4', HOUT, diep=0)
    om_88(g, a, e, [(1013, .8), (1010.6, .8), (1010.6, 2), (1005.6, 6, 'h'), (1005.6, 14), (1000, 14), (1000, 15), (997, 16.6, 'k'), (988, 23, 'o'), (988, 24), (984, 24)], U, links=0, rechts=0); om_88(g, a, e, [(1041, .5), (1040, .5), (1037, 2.4, 'k'), (1037, 3), (1034, 4, 't'), (1033, 3)], U, links=0, rechts=0); L = [(1106, .6), (1104, 1.6), (1101.6, 2.4), (1101.6, 3), (1092, 3), (1092, 4), (1088, 7, 'h'), (1088, 7.6), (1085.6, 7.6)]; om_88(g, a, e, L, U, links=0, rechts=0)
    snijwerk_85(g, (425, 1012.6, 592, 1033.4), U-.2, 2.8, as_=c, kant=-1, grond=0, rond_op=1.1, cel=.4, mat=HOUT, bron=B_88)

    def kant():
        m = 407.4; knip_rand(g, (340, 1049, 385.6, 1078.6), 'r.5+.8 k1.6-.8', U, box(a, 0, 900, 2000), HOUT); V_80(g, (a, 1106, 386, F), U-1, 0, HOUT)
        for y0, y1 in ((1183, 1193), (1200, 1203), (1295, 1297), (1315, 1317)): om_88(g, a, 385.4, [(y1, .6), (y1-.8, .6), ((y0+y1)/2, 2.4, 'k'), (y0+.8, 2.4), (y0, 1.4)], U-1, links=0, rechts=0)
        # console met leeuwenkop en hangend blad
        u = U+4; V_80(g, (m-14.2, 1005.4, m+14.2, 1014), U+15, 0, HOUT); helling_88(g, [(m-14, 1013.6), (m+14, 1013.6), (m+13, 1086), (m-13, 1086)], 1013.6, U+14, 1086, U+4.6); leeuw(g, m, 1022.6, 11.6, U+12.4, HOUT); blad_op(g, m, 1036, 1084, 25, U+7.4, 5, HOUT, omlaag=1); [bol(g, m+9*t, 1009.6, 3 if t else 6, 2, uit=U+14.6, hoog=1.6, mat=HOUT) for t in (-1, 0, 1)]; om_88(g, 392.4, 422.2, L, U+5); V_80(g, (392.4, 1085.8, 422.2, 1106.2), U+5, 0, HOUT)
        # pilaster met ionisch kapiteel
        V_80(g, (385.4, 1106, 429, F), U+1, 0, HOUT); W = U+7; ion(g, m, 1106.4, 1119, 13.6, W, HOUT, 0); V_80(g, (393.4, 1117, 421.4, 1129), W, 0, HOUT); [krul(g, m+s*4.4, 1121, 3.6, s, 0, 1.2, .3, uit=W, mat=HOUT) for s in (-1, 1)]; om_88(g, 393.4, 421.4, [(1128, .4), (1127, .4), (1124.4, 1.6, 't'), (1124, 0)], W)
        P = [(397.6, 1132, 416.6, 1263), (397.6, 1294, 416.6, 1426)]; V_80(g, (393.4, 1128, 421.4, 1431), W, 0, HOUT, P); [vak_80(g, p, W, 'r.6+.4 r1.4-.5 r.5+.6 o2.6-2.4 r.8', HOUT, diep=0) for p in P]; q = (396.4, 1267.6, 418, 1290); V_80(g, q, W+1.6, 0, HOUT); rand_(g, q, 'r.7+.6 k1-1.4 r.4', W+1.6, 1, HOUT); bloem(g, m, 1278.8, 9.4, 8, W+.8, HOUT, 2); V_80(g, (389.6, 1430.6, 424, F), W+3.4, 0, HOUT)
        # boogstijl met impost
        P = [(433, 1206, 444.4, 1293), (433, 1321, 444.4, 1446)]; w = U+3; V_80(g, (428.6, 1184, 449, F), w, 0, HOUT, P+[(431, 1298.6, 447.6, 1316)]); [vak_80(g, p, w, 'r.6+.4 o2-2 r.6', HOUT, diep=0) for p in P]; q = (429.4, 1297.6, 449, 1316.6); V_80(g, q, w+1.4, 0, HOUT); kussen_88(g, (431.4, 1299.6, 447, 1314.6), w+1.4, 3)
        om_88(g, 428.6, 449, [(1203.4, .6), (1202.6, 1.6), (1200, 1.6), (1199.6, 0), (1192, 0), (1192, 1), (1190.4, 1), (1187, 5, 'k'), (1185.6, 5), (1184, 3.4, 'k')], w)
    beide(g, c, kant)
    # de boog: vier velden, twee kussenstukken en een sluitsteen, met gesneden zwikken
    cy, ri, ro, w = 1185, 59.4, 79.4, U+3; punt = lambda r, t: (c+r*math.sin(math.radians(t)), cy-r*math.cos(math.radians(t))); wig = lambda r0, r1, a0, a1, n=16: Polygon([punt(r1, a0+(a1-a0)*i/n) for i in range(n+1)]+[punt(r0, a1+(a0-a1)*i/n) for i in range(n+1)])
    zwik = box(429, 1106, 587, 1185).difference(wig(0, ro-.3, -90, 90)); V_80(g, zwik, U+1.4, 0, HOUT, [box(434.6, 1111, 581.4, 1185).difference(wig(0, ro+1, -90, 90))]); d_ = box(434.6, 1111, 581.4, 1160).difference(wig(0, ro+1, -90, 90)); V_80(g, zwik.buffer(-.6), U-.6, 0, HOUT); snijwerk_85(g, (434.6, 1111, 581.4, 1160), U-.8, 2.4, as_=c, kant=-1, grond=0, rond_op=1, cel=.4, mat=HOUT, bron=B_88, binnen=d_)
    V_80(g, [punt(ro, -90), *[punt(ro, -90+5*i) for i in range(1, 37)], *[punt(ri, 90-5*i) for i in range(37)]], w, 0, HOUT, [v for s in (-1, 1) for v in (wig(ri+4.4, ro-4.4, s*51, s*82, 7), wig(ri+4.4, ro-4.4, s*10, s*37, 7))]); [vak_80(g, wig(ri+4.4, ro-4.4, *sorted((s*p, s*q)), 7), w, 'r.6+.4 o2-2 r.6', HOUT, diep=0) for s in (-1, 1) for p, q in ((51, 82), (10, 37))]
    for t, b0, b1, r1 in ((0, 5, 7.4, ro+.4), (-44, 6, 7, ro), (44, 6, 7, ro)):
        X = lambda b, r: (c+b*math.cos(math.radians(t))+r*math.sin(math.radians(t)), cy+b*math.sin(math.radians(t))-r*math.cos(math.radians(t))); k = lambda d: [X(-b1+d, r1-d), X(b1-d, r1-d), X(b0-d, ri-1+d), X(-b0+d, ri-1+d)]; V_80(g, k(0), w+3, 0, HOUT); nokkop(g, k(2), X(0, r1-6.6), X(0, ri+5.6), w+3, 2.4, HOUT)
    # het spiegelveld in de boog met een onderregel in verstek, en de doorsnede van de dekselijst
    V_80(g, poort(449, 567, 1450, cy).buffer(-.2), U-2.4, 0, HOUT)
    V_80(g, [(428.6, 1471), (449, 1450), (567, 1450), (587.4, 1471)], w-.4, 0, HOUT)
    g.lijst([(449, 1185), (449, 1450), (567, 1450), (567, 1185)], 'r.8+.6 o4-3.4 r1.2 r.7+.8 k2-1.2 r.6', U-.2, 0, HOUT, 1)
    S_83(g, [(476, 1246), (482, 1250), (486, 1258), (490.6, 1261), (490.6, 1267.6), (498, 1267.6), (501, 1272), (505.6, 1274), (508, 1283), (513, 1290), (520, 1295), (521, 1300), (525, 1304), (526.6, 1320), (525.6, 1348), (534.6, 1348), (535, 1305), (531, 1293), (516, 1282), (512.6, 1268), (505, 1262), (497, 1258), (488, 1248), (478, 1245)], D=-U+1, d0=-U-10)


# ---- 4: een binnendeur met gesneden fries ----
def fig_4(g):
    c, a, e, U, F = 820, 656.6, 983.4, 11, 1476; V_80(g, (a, 836, e, F), 0, 16, WIT); vloer_80(g, 640, 1002, F, 66, dik=4, diep=16); V_80(g, (a, 836, e, 1008), U, 0, HOUT, [(710.6, 926, 929.4, 992)])
    om_88(g, a, e, [(863.4, 19.6), (860.6, 19.6), (854.6, 25, 'o'), (854, 29), (854, 37.6), (846, 37.6), (846, 38.6), (837, 48, 'o'), (837, 50), (834, 50)], U); om_88(g, a, e, [(898.4, 3.6), (890, 9.8), (880, 14.8), (870, 18), (863, 19)], U); L = [(915.4, 0), (913, .8), (905, 3), (905, 3.6), (900, 5.6, 'o'), (898, 5.6)]; om_88(g, a, e, L, U)
    kantel_88(g, 880.4, U+14.2, 23, lambda: snijwerk_85(g, (700, 864, 940, 898.4), 0, 3.2, as_=c, kant=-1, grond=0, rond_op=1.4, cel=.5, mat=HOUT, bron=B_88))

    def kant():
        m = 683.6; helling_88(g, [(667, 854), (700, 854), (697.6, 898.6), (669.6, 898.6)], 854, U+24, 898.6, U+8); kantel_88(g, 880, U+15.6, 14, lambda: kop(g, m, 878, 25, -1, 'krul', HOUT)); kantel_88(g, 880.4, U+14.2, 23, lambda: [bloemblad(g, 659+4*i-j*.6, 897-j*8, 14, 7, -14+4*i, 3, 0, .7, HOUT) for i in range(3) for j in range(3)]); om_88(g, 669, 698.4, L, U+5); V_80(g, (669, 898, 698.4, 915.6), U+5, 0, HOUT)
        V_80(g, (a, 915, 710.6, F), 8, 0, HOUT); W = 14; bladkap(g, 668.6, 698.8, 950, 916, W, HOUT); P = (672, 955.4, 695.6, 999); V_80(g, (668.6, 950, 698.8, 1004), W, 0, HOUT, [P]); vak_80(g, P, W, 'r.7+.5 o2.6-2.4 r.8', HOUT, diep=0)
        # doorlopende lijst, de schacht met rozet, en het postament
        om_88(g, a, 710.6, [(1021, .8), (1016, .8), (1016, 1.6), (1008, 5, 'o'), (1008, 6.4), (1005.6, 9.6, 'k'), (1003.4, 9.6)], 8, rechts=0); om_88(g, 668.6, 698.8, [(1021, .8), (1016, .8), (1016, 1.6), (1008, 5, 'o'), (1008, 6.4), (1005.6, 9.6, 'k'), (1003.4, 9.6)], W)
        P = [(672, 1026.6, 695.4, 1149), (672, 1181.6, 695.4, 1305)]; V_80(g, (668.6, 1003, 698.8, 1310), W, 0, HOUT, P); [vak_80(g, p, W, 'r.7+.5 o2.6-2.4 r.8', HOUT, diep=0) for p in P]; V_80(g, (667.4, 1151, 700, 1181), W+2, 0, HOUT); bloem(g, m, 1166, 14, 8, W+2, HOUT, 2); [bloemblad(g, m, 1166, 19, 7, d, 2.4, W+1.8, .8, HOUT) for d in (45, 135, 225, 315)]
        om_88(g, 668.6, 698.8, [(1331, 7), (1327, 7), (1320, 4, 't'), (1318, 4), (1313.6, 2, 't'), (1309, 0, 'h')], W); om_88(g, 662, 705.4, [(1354, 0), (1346, 3.6, 'h'), (1346, 4.6), (1338.6, 7, 't'), (1332, 7, 'k'), (1330.4, 5)], W+2); P = (667, 1356.6, 699.6, 1454); V_80(g, (662, 1330.6, 705.4, F), W+2, 0, HOUT, [P]); vak_80(g, P, W+2, 'r.8+.6 o3-2.4 r1', HOUT, diep=0)
    beide(g, c, kant)
    # het bovenstuk met verdiepte vakken in een raster
    om_88(g, 710.6, 929.4, [(926.4, .6), (924, .6), (921, 2.4, 'k'), (920, 2.4), (919, 1), (916, 3.6, 'k'), (915, 3.6)], 7, links=0, rechts=0); om_88(g, 710.6, 929.4, [(1021, .8), (1016, .8), (1016, 1.6), (1008, 5, 'o'), (1008, 6.4), (1005.6, 9.6, 'k'), (1003.4, 9.6)], 7, links=0, rechts=0); V_80(g, (710.6, 915, 929.4, 1021), 7, 0, HOUT, H_ := spiegels_88([(717.4, 932), (818, 932), (818, 946), (785, 946), (785, 957.6), (717.4, 957.6)], c, 959.6)+[box(789, 949, 851, 970.4)])
    om_88(g, 710.6, 929.4, [(1003.4, 1), (1001, 1), (998, 2.6, 'k'), (996, 2.6), (993, 1.4, 'k'), (992, .6)], 7, links=0, rechts=0); [vak_80(g, h, 7, 'r.7+.5 k1.4-1.3 r.8 r.5+.5 k1.4-1.7 r.5', HOUT, diep=0) for h in H_[:4]]; vak_80(g, H_[4], 7, 'r.8+.5 k1.6-2.4 r1', HOUT, diep=0); V_80(g, (793, 953.4, 847, 966), 6.2, 0, HOUT); rand_(g, (793, 953.4, 847, 966), 'r.6+.6 k1.2-1.4 r.4', 6.2, 1, HOUT); snij_80(g, 'bovenlicht', (795.6, 954.6, 844.4, 965.6), 5.4, 1.4, 1, HOUT, cel=.3)
    # de deurvleugel
    u = 6; V_80(g, (710.6, 1020.6, 929.4, F), u, 0, HOUT, [(734, 1039, 906, 1238), (734, 1252.4, 906, 1451.4)])
    for dy in (0, 213.4):
        y = 1138+dy; H_ = [translate(h, 0, dy) for h in spiegels_88([(750, 1055), (816.6, 1055), (816.6, 1094.6), (804, 1094.6), (788, 1110), (788, 1134), (750, 1134)], c, 1138)]; acht = lambda b, h, k: Polygon([(c-b+k, y-h), (c+b-k, y-h), (c+b, y-h+k), (c+b, y+h-k), (c+b-k, y+h), (c-b+k, y+h), (c-b, y+h-k), (c-b, y-h+k)])
        w = paneel_88(g, (734, 1039+dy, 906, 1238+dy), u, 'r.8+1 o3.4-2.6 r2.4 r.6+.6 k2.4-1.2 r.8', H_, acht(24.4, 35.6, 13), 'r.7+.5 k1.4-1.3 r.8 r.5+.5 k1.4-1.7 r.5'); V_80(g, acht(18.4, 29.6, 10.4), w-1, 0, HOUT); rand_(g, acht(18.4, 29.6, 10.4), 'r.7+.8 k1.6-1.6 r.4', w-1, 1, HOUT); snijwerk_85(g, (805, 1111+dy, 835, 1165+dy), w-1.6, 2.6, as_=c, kant=-1, grond=0, rond_op=1, cel=.35, mat=HOUT, bron=B_88)


@blad(B_88, 'Betimmerde kamers', (-28, 14), 1543)
def _(b, H):
    g = Gevel(b, H, B_88)
    for f in (fig_1, fig_2, fig_3, fig_4): f(g)
