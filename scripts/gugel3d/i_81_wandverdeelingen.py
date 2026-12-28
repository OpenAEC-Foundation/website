"""Gugel, plaat II.26: wandverdeelingen. Elf binnenwanden, meest in een nieuwe middeleeuwse trant, en vijftien geschilderde patronen voor blokwerk, kantelen, friezen en randen."""
from i_80_wandverdeelingen import *

B_81 = '115L'
VERF, GOUD = RO, GE                                                     # muurschilderingen op pleister


# ---- Vormen die op deze plaat telkens terugkomen ----
def punt_81(c, r, y, top, onder=None, n=9):
    """De omtrek van een spitsboog: halve breedte r, geboorte y en de punt op `top`, eventueel met rechte stijlen tot `onder`."""
    h = y-top; R = (r*r+h*h)/(2*r); a = math.asin(min(1, h/R)) if R >= r else math.pi/2; links = [(c-r+R-R*math.cos(a*i/n), y-R*math.sin(a*i/n)) for i in range(n+1)]
    p = links+[(2*c-x, v) for x, v in links[::-1][1:]]; return [(c-r, onder), *p, (c+r, onder)] if onder else p


def segment_81(c, r, y, top, n=20):
    """Een segmentboog als lijn van links naar rechts."""
    h = y-top; R = (r*r+h*h)/(2*h); a = math.asin(r/R); return [(c+R*math.sin(-a+2*a*i/n), top+R-R*math.cos(-a+2*a*i/n)) for i in range(n+1)]


def vorm_81(c, w, y0, y1, k='recht', kop=None):
    """Een vakje op hart c, breed w: recht, spits, rond, klaver of met afgesnoten hoeken."""
    r = w/2
    if k == 'recht': return Polygon([(c-r, y0), (c+r, y0), (c+r, y1), (c-r, y1)])
    if k == 'rond': return Point(c, (y0+y1)/2).buffer(r, quad_segs=6)
    if k == 'spits': return Polygon(punt_81(c, r, y0+(kop or w*.8), y0, y1, 5))
    if k == 'schuin': s = kop or w*.3; return Polygon([(c-r+s, y0), (c+r-s, y0), (c+r, y0+s), (c+r, y1-s), (c+r-s, y1), (c-r+s, y1), (c-r, y1-s), (c-r, y0+s)])
    s = kop or w*.55; q = [(c-r, y0+s+r*.5), *cirkelboog(c-r*.45, y0+s+r*.42, r*.55, 180, 80, None, 4), *cirkelboog(c, y0+r*.5, r*.5, 180, 0, None, 6), *cirkelboog(c+r*.45, y0+s+r*.42, r*.55, 100, 0, None, 4)]; return Polygon([(c-r, y1), *q, (c+r, y1)]).buffer(0)


def rij_81(C, w, y0, y1, k='recht', kop=None): return [vorm_81(c, w, y0, y1, k, kop) for c in C]


def ruit_81(g, veld, p, q, ox, oy, b=.5, U=0, mat=BEHANG, hoog=.7):
    """Een ruitpatroon met halve maten p en q; op (ox, oy) kruisen twee lijnen."""
    veld = g.vorm(veld); x0, y0, x1, y1 = veld.bounds; n = int((x1-x0)/p+(y1-y0)/q)+4; net = unary_union([LineString([(x0-5, oy+k*2*q+s*(x0-5-ox)*q/p), (x1+5, oy+k*2*q+s*(x1+5-ox)*q/p)]) for s in (-1, 1) for k in range(-n, n)]).buffer(b, cap_style=2)
    for d in delen(net.intersection(veld)): glad(g, lambda: [plaatje(g, e, hoog+.2, U+hoog/2-.1, mat) for e in stukken_(d, 60)])


def verf_81(g, v, U=0, mat=VERF, hoog=.6):
    """Een geschilderd vlak of een geschilderde lijn op pleister, als een dunne laag."""
    for d in delen(g.vorm(v) if not hasattr(v, 'geom_type') else v):
        if d.area > .3: glad(g, lambda: [plaatje(g, e, hoog+.2, U+hoog/2-.1, mat) for e in stukken_(d, 60)])


def prent_81(g, naam, vak, U=0, binnen=None, grond=AHORN, lijn=BR, niveau=.5):
    """Een schildering: de lijnen van de plaat als dunne verf op een effen veld."""
    v = g.vorm(vak) if binnen is None else g.vorm(binnen); V_80(g, v, U, 2-min(0, U), grond); snij_80(g, naam, vak, U, .6, 0, lijn, v.buffer(-.5), niveau=niveau, dik=.02, rand=.5)


def tand_81(g, x, y0, y1, w, kant=1, U=0, s=2.6, pas=9.2, mat=BAK):
    """Een hoek van baksteen in staande tand: om en om een lange en een korte laag, vanaf x naar `kant`."""
    n = max(1, round((y1-y0)/pas)); h = (y1-y0)/n
    for i in range(n):
        for j, b in ((0, w), (1, w-s)): a = y0+h*(i+j/2); V_80(g, (min(x, x+kant*b), a+.15, max(x, x+kant*b), a+h/2-.15), U, .6-U, mat)


def balken_81(g, C, w, y0, y1, D=22, mat=HOUT):
    """Moer- of kinderbinten die van de wand af naar voren lopen."""
    for c in C: V_80(g, (c-w/2, y0, c+w/2, y1), D, 0, mat)


def blokken_81(g, x0, x1, Y, voegen, b, U=0, mat=VERF):
    """Geschilderd blokwerk: liggende banden Y en per laag de staande voegen."""
    q = [box(x0, y-b/2 if x0 < y else y, x1, y+b/2) for y in Y]
    for (a, e), V in zip(zip(Y, Y[1:]), voegen): q += [box(v-b/2, a, v+b/2, e) for v in V]
    verf_81(g, unary_union(q).intersection(box(x0, Y[0], x1, Y[-1])), U, mat)


# ---- De wanden ----
def fig_1(g):
    A, B, F = 65, 290, 458; P = [(73.6, 118.6), (238, 282.4)]; W = [(140.6, 0), (176.6, 1), (213.2, 2)]; rm = [vorm_81(c, 20, 180, 195.4, 'spits', 14) for c, _ in W]; rt = [(c-9.4, 202, c+9.4, 232.6) for c, _ in W]
    V_80(g, (A, 112, B, F), 0, 14, WIT, [*rm, *rt]); vloer_80(g, 58, 297, F)
    # de zoldering: balken, stijlen van het spant en een lijst met boogjes
    balken_81(g, [77.4+12.17*i for i in range(18) if i not in (1, 2, 14, 15)], 3, 100, 112); [balken_81(g, (c-4.4, c+4.4), 3, 100, 112) for c in (94, 258)]; lijst_80(g, A, B, 111.4, 121, 'r1.6+3 r1.2+.6 o3+2 r3.6+.6', 0, HOUT)
    b_ = [77, *[109.4+18.75*i for i in range(8)], 274.4]; band = box(A, 122.4, B, 131.4).difference(unary_union([Polygon(boogweg_80(c, 5.8, 129.4, 140)) for c in b_])); V_80(g, band, 3, 0, HOUT); lijst_80(g, A, B, 134.6, 139, 'r1.2+.6 r1.6+.6 r1.4', 0, BAK)
    V_80(g, (A, 131, B, 135), 1, 0, HOUT)
    for a, b in zip(b_, b_[1:]):
        for m in ([(a+b)/2] if b-a < 20 else [a+9.2, b-9.2]): V_80(g, (m-3, 131, m+3, 135), 4.4, 0, HOUT)
    for c in (94, 258.6):
        V_80(g, (c-4.2, 112, c+4.2, 198), 6, -.4, HOUT); vak_80(g, [(c-3, 142), (c+3, 142), (c+1.4, 156), (c+3, 166), (c-3, 166), (c-1.4, 156)], 6, 'r.6+.6 r.8-1.4', HOUT, diep=0); vak_80(g, (c-2.8, 170, c+2.8, 189), 6, 'r.6+.6 r.8-1.4', HOUT, diep=0); lijst_80(g, c-4.6, c+4.6, 134, 139.4, 'r1.4+1 r2.4-.4 r1.6+.8', 6, HOUT, 1); lijst_80(g, c-4.6, c+4.6, 189.6, 198, 'r2+1.4 r1.4-.4 r2.4-.6 r2.2+.8', 6, HOUT, 1); g.consool(c-3.4, c+3.4, 112, 124, 14, 5, 6, HOUT, 0)
    # baksteen in staande tand langs de velden boven de lijst
    for x0, x1, b, k in ((A, 73, 0, 1), (117.4, 237, 0, 0), (281.6, B, 0, -1)): n = round((x1-x0)/5.98); [V_80(g, (x0+(x1-x0)*i/n+.2, 147.4+3.5*j, x0+(x1-x0)*(i+1)/n-.2, 150.7+3.5*j), 1.6 if (i+j) % 2 else 1, 0, BAK) for i in range(n) for j in range(2)]
    for x, k in ((73, 1), (117.4, -1), (237, 1), (281.6, -1)): V_80(g, sorted_81(x, x+k*5.4, 147.4, 197.4), 1, 0, BAK); tand_81(g, x+k*5.4, 158, 194, 6.4, k, .8)
    # drie spitsbogen met maaswerk op dubbele zuiltjes
    for c, i in W:
        for r, h, L in ((14.6, 25.6, 'r1.6+2.4 r1.4+.6 r1.4-1.2'), (10.6, 20.4, 'r1.2+1.6 r1+.5 r1.4-1.4')): g.lijst(punt_81(c, r, 197, 197-h), L, 0, 0, BAK)
        m = rm[i]; V_80(g, m, -3, 13, N, [vorm_81(c, 7, 185, 193.6, 'klaver')]); rand_80(g, m, 1.4, -3, 1.2, N); [V_80(g, Point(c+s*6, 191).buffer(1.6), -2.6, 4, N) for s in (-1, 1)]; V_80(g, m, -8, 13, GLAS)
        v = box(*rt[i]); V_80(g, v, -6, 12, HOUT, [v.buffer(-1.6, join_style=2)]); ruit_81(g, v.buffer(-1.4, join_style=2), 3.4, 3.5, c, 217, .5, -6.6, LOOD, .9); V_80(g, v.buffer(-1, join_style=2), -7.4, 11, GLAS)
        lijst_80(g, c-10.6, c+10.6, 233.4, 239, 'r1.6+1 o1.8+1.4 r1.6+.4', 0, N)
    lijst_80(g, 118.6, 238, 196.6, 199.8, 'r1.4+1.6 r1.4+.6', 0, N)
    for c in (124.4, 158.6, 194.8, 231.4):
        [g.draai(c+s*2.8, 238.4, 1.5, [(0, 1.2), (1.4, 1.2), (2, .4), (3, .8), (3.8, 0), (28, 0), (28.6, .5), (29.4, .1), (33, 1), (35, 1.4), (38, 1.6)], 4, mat=N) for s in ((-1, 1) if 120 < c < 230 else (1,) if c < 130 else (-1,))]; V_80(g, (max(118.6, c-5.6), 238, min(238, c+5.6), 252), 5.6, 0, N); V_80(g, (max(118.6, c-6.4), 199.4, min(238, c+6.4), 202), 6, 0, N)
    # het onderste veld: tandlijst, bladfries en een opgehangen doek
    n = 20; [V_80(g, (118.8+119.2*(i+.1)/n, 254.6, 118.8+119.2*(i+.62)/n, 258), 1.8, 0, BAK) for i in range(n)]; lijst_80(g, 118.6, 238, 258.4, 262, 'r1.4+1 o2.2+1', 0, N); V_80(g, (118.6, 262, 238, 269.4), .8, 0, N); snij_80(g, 'fries1', (121, 262.6, 236, 268.8), .8, 1.2, 1, N, niveau=.6)
    O_ = (125, 160, 196, 232); V_80(g, (119, 270, 238, 274), 1.4, 0, HOUT); [g.consool(c-3, c+3, 266.6, 278, 5, 2, 0, HOUT) for c in O_]
    K = Klei((118.6, 273, 238, 330), .6); K.vorm(box(119.4, 274, 237.4, 329), 3, 1.6, 1.2); [K.rug([(c+d*.12, 275), (c+d, 328)], 2.4, 2.2, 5) for c in O_ for d in (-13, -5, 5, 13, 22)]; [K.rug([(a, 276), ((a+b)/2, 291), (b, 276)], 2.4, 1.6) for a, b in zip(O_, O_[1:])]; [K.rug([(a+4, 276), ((a+b)/2, 283), (b-4, 276)], 2, 1.4) for a, b in zip(O_, O_[1:])]; K.klaar(g, .2, DOEK, .8)
    V_80(g, (119, 328.6, 238, 331), 3.4, 0, GOUD); [V_80(g, [(x-2, 331), (x+2, 331), (x, 334)], 2.8, 0, GOUD) for x in [122+4.25*i for i in range(28)]]
    for c in (127, 161, 197, 232): V_80(g, [(c-6.4, 337.4), (c, 330.4), (min(238, c+6.4), 337.4), (c, 344.4)], 3.6, 0, DOEK); piramide(g, [(c-3.4, 337.4), (c, 341), (c+3.4, 337.4), (c, 333.8)], 3.6, 1.4, GOUD)
    lijst_80(g, 118.6, 238, 346, 351.4, 'r1.2+.6 r1.6+.6 r1.4+.4', 0, N)
    # de wandpijlers met baksteen en een geschilderd paneel, op een brede voet
    for i, (a, b) in enumerate(P):
        m = (a+b)/2; V_80(g, (a, 208, b, 362), 5, 1, WIT); tand_81(g, a, 210, 347, 8.6, 1, 6); tand_81(g, b, 210, 347, 8.6, -1, 6); v = (m-9.4, 211, m+9.4, 345); rand_(g, box(*v), 'r.6+.5 r.6-.3', 5, 1, N); [snij_80(g, f'blad1{i}', (v[0]+1, 212, v[2]-1, 344), 5, .8, 0, BEHANG, niveau=.55)]
        lijst_80(g, a-1, b+1, 197, 210, 'r1.6+1 o6+3 r1.6+.6 r1.4+.6 r1.4-.6', 5, N, 1); kralen_80(g, a, b, 204.4, 1.8, 11, 8, N, 1.4); lijst_80(g, a, b, 346.6, 362.6, 'r3.4+5 h3.6-1.6 r1.4-.6 r1.4+.4 h3.4-1.8 r1.4', 5, N, 1)
    # de betimmering
    E = [88, 106.4, *[132.4+19 * i for i in range(6)], 252, 270.6]; lijst_80(g, 67, 289, 361.6, 367.4, 'r1.6+1 o2.4+2 r1.8+.6', 7, HOUT, 1); V_80(g, (72, 367, 284.6, F), 6, 0, HOUT, [vorm_81(c, 15, 368.6, 376, 'klaver', 2.4) for c in E]); V_80(g, (72.6, 367.4, 284, 377), 4.6, 0, HOUT); lijst_80(g, 70, 286, 375.4, 378.6, 'r1.4+.8 r1.6+.6', 6, HOUT, 1)
    [V_80(g, (x-1.6, 366.6, x+1.6, 377), 8, 0, HOUT) for x in [78.6, 97.2, 115.8, *[123+19*i for i in range(7)], 242.6, 261.4, 280]]
    for c in E: ring_80(g, c, 389.8, 9.2, 'r1.2+1.4 r1.4+.4 o1.4-1.4 r.6', 6, HOUT); rand_(g, box(c-4.6, 385.2, c+4.6, 394.4), 'r.9+.9 r1-.9', 6.4, 1, HOUT); q = vorm_81(c, 14.4, 400.6, 445, 'schuin', 3); rand_(g, q, 'r1+1.2 r1-.4 o1.6-1.6 r.4', 5.9, 1, HOUT); [V_80(g, (c+d-1.4, 406, c+d+1.4, 440), 6.7, 0, HOUT) for d in (-2.2, 2.2)]
    for x in (76, 119.6, 238.4, 282.4): g.draai(x, 447, 2.2, [(0, .8), (4, .8), (5, 0), (54, 0), (55, .8), (57, .2), (58, 1), (60, 1)], 8, mat=HOUT)
    lijst_80(g, 71, 287, 446.4, F, 'r7.4+1.4 r1.4+.4 o2.2-1.4', 6, HOUT, 1); [V_80(g, v, 8.6, 0, HOUT) for v in ((72.6, 450.4, 125, F), (235, 450.4, 287, F))]


def sorted_81(a, b, y0, y1): return (min(a, b), y0, max(a, b), y1)


def voluut_81(g, x0, y0, x1, y1, s, U, mat=HOUT):
    """Een half gebogen fronton dat in een krul eindigt; s = 1 klimt naar rechts."""
    c = (x0+x1)/2; n = 12; p = [(x0+(x1-x0)*t, y0+(y1-y0)*(1-(1-t)**1.7)) for t in (i/n for i in range(n+1))]; veld = [*p, (x1, y1+8), (x1-(x1-x0)*.2, y0-7), (x1-(x1-x0)*.45, y0)]
    V_80(g, Polygon(veld).buffer(0), U, 1, mat); g.lijst(p[::s], 'r1.6+3 r1.4-.8 r1.6+.4 r1.4-.8 r1.6+.6', U, 0, mat); g.knop(x1, y1+5.4, 5.4, 'r1.2+3.4 r1-1 k3+1.4', U, mat)


def fig_2(g):
    A, B, F = 303, 797, 457.6; deuropen, vuur, doek, nis, stuk = (369, 299, 445.6, F), (665, 380.6, 719, F), (366, 230, 451, 265), boogweg_80(550, 27, 257.6, 327), (658, 230.6, 727.6, 324.4); V_80(g, (A, 100, B, F), 0, 12, WIT, [deuropen, vuur, doek, nis, stuk]); vloer_80(g, 300, 800, F, 26)
    # kroonlijst van de zaal met koppen en een geschilderde golfrand
    lijst_80(g, A, B, 101, 121, 'r1.6+4 r2+1 k3+2 r3+.8 r2+.6 o4+3 r2.4+.8 r2', 0, HOUT); V_80(g, (A, 120, B, 134), 2, 1, HOUT); lijst_80(g, A, B, 132.6, 142.4, 'r1.4+.6 r2+.8 r2+.8 o2.6+1.4 r1.8+.4', 0, HOUT)
    for c in (336.6, 407.8, 479.2, 550.4, 621.2, 692.4, 763.6): g.consool(c-5, c+5, 120.4, 140, 7, 3, 2, HOUT); bol(g, c, 127.4, 3.4, 4, hoog=3, uit=8, mat=HOUT); [bol(g, c+s*1.3, 126.4, .6, .5, hoog=.6, uit=10.4, mat=HOUT) for s in (-1, 1)]; bol(g, c, 129.6, 1, .8, hoog=.8, uit=10, mat=HOUT)
    lijst_80(g, A, B, 152, 154, 'r1+.6 r1+.3', 0, HOUT)
    for i in range(20): x = 551+12.62*i; steel(g, vloei([(x-6, 151), (x-1.6, 148), (x, 144), (x+4, 142.8), (x+6.4, 146)], 4), .9, .5, 0, .8, VERF); krul(g, x+3.4, 146.8, 3.2, 1, 40, 1.1, .3, uit=0, mat=VERF)
    # het raamwerk met vier kolommen vakken in de zijvelden
    R = [(228.4, 250.6), (253.4, 302), (305.4, 329.6)]; L = 'r1.4+.9 o2.2-1.8 r1.2+.5 r.6-.4'; lim = box(A, 200, B, F)
    X = [(294, 311.6), (317.6, 340), (477.4, 506.4), (593.6, 626.6), (757.4, 782.4), (787.6, 810)]; V = rijen_80(X, R)+[(a, 361, b, 381) for a, b in ((294, 317), (320.6, 340), (478, 499.4), (502.4, 524), (527, 549), (551.4, 573.6), (576, 598.6), (601, 622.6), (760, 782.6), (787, 810))]
    V += [(a, 395.4, b, 439.4) for a, b in ((294, 317.4), (320.4, 340.4), (478, 499.4), (502.4, 524), (527, 549), (551.4, 573.6), (576, 598.6), (601, 622.6), (760.4, 782.6), (786.6, 810))]
    V_80(g, (A, 199, B, F), 1.4, 1, HOUT, [*[box(*v).intersection(lim) for v in V], deuropen, vuur, doek, (521, 228, 579, 327), (655, 228, 731, 327)]); [vak_80(g, v, 1.4, L, HOUT, diep=1, op=(.8, .7) if v[0] > A and v[2] < B else None, knip=lim) for v in V]
    [vak_80(g, (a, 345.4, b, 353.6), 1.5, 'r1+.7 o1.4-1.2 r.4', HOUT, diep=0, knip=lim) for a, b in ((294, 313.4), (316, 340.6), (478, 506.4), (521, 549), (551.6, 579.4), (594.6, 624), (760, 782), (786, 810))]
    lijst_80(g, A, 343, 330.4, 342, 'r1.6+1 r1.2+.5 o3+2 r1.4+.6 r2-1 r2.4+.6', 1.4, HOUT); lijst_80(g, 475, 627, 330.4, 344, 'r1.6+1 r1.2+.5 o3+2 r1.4+.6 r2-1 r2.4+.6 r2-.6', 1.4, HOUT); lijst_80(g, 758, B, 330.4, 342, 'r1.6+1 r1.2+.5 o3+2 r1.4+.6 r2-1 r2.4+.6', 1.4, HOUT)
    for a, b in ((A, 343), (475, 627), (758, B)): lijst_80(g, a, b, 354.6, 358.6, 'r1.4+.8 o1.6+1 r1', 1.4, HOUT); lijst_80(g, a, b, 383.6, 392.4, 'r1.4+1 r1.6-.4 o2.6+2 r1.6+.4 r1.4-1.4', 1.4, HOUT); lijst_80(g, a, b, 441.6, F, 'r12+2 r1.4+.4 o2-1.6', 1.4, HOUT)
    # het hoofdgestel boven de betimmering
    lijst_80(g, A, B, 197.6, 209, 'r1.6+.8 o3+2.4 r2+2 k2.4+1.4 r2', 2, HOUT); V_80(g, (A, 208, B, 218), 2, 1, HOUT); lijst_80(g, A, B, 216, 225, 'r2+.6 r1.4+.6 o2.4+1.6 r2.2+.4', 1.4, HOUT)
    # links: de deur met zuilen, een schildering en een gebroken fronton met een masker
    c = 408
    for m in (353, 465):
        g.draai(m, 387.4, 7, [(0, 1.4), (2, 1.4), (3.6, 0), (6, .8), (8, .2), (14, -.4), (16, .4), (30, .8), (44, 1), (55, .4), (57, 1), (59, 1), (60, -1), (139, -1.4), (140.4, 0), (142, -1), (146, 0), (156, 1), (160, 1.8), (162, 1.8)], 8, mat=HOUT, groef=None); [acanthus_80(g, m+d, 340, 372, 6, 14.6, HOUT) for d in (-3.4, 3.4)]; [bloemblad(g, m+d, 246, 13, 5, a, 1.4, 14, 1, HOUT) for d, a in ((-4, -10), (0, 0), (4, 10))]
        V_80(g, (m-8.6, 398, m+8.6, 444), 12, 0, HOUT); lijst_80(g, m-8.6, m+8.6, 386.6, 399, 'r1.4+1 r7.6-.4 o2.4+1.6 r1', 12, HOUT, 1); vak_80(g, (m-6.4, 402, m+6.4, 441), 12, 'r.8+.6 r1-1.4', HOUT, diep=0); snij_80(g, f'voet2{m:.0f}', (m-5, 404, m+5, 439), 11.4, 1, 1, HOUT, niveau=.6); lijst_80(g, m-9.4, m+9.4, 441.6, F, 'r12+1.4 o2.4-1', 12, HOUT, 1); V_80(g, (m-9, 205, m+9, 225), 14, 0, HOUT); vak_80(g, (m-8, 208.4, m+8, 216), 14, 'r.8+.6 r1-1.2', HOUT, diep=0); lijst_80(g, m-9, m+9, 198, 207, 'r1.6+1 o3+2 r2+1 r2', 14, HOUT, 1)
    prent_81(g, 'deur2', (369, 233.4, 448.6, 261.4), -1, (366, 230, 451, 265)); rand_(g, box(361.6, 227.6, 455, 267.4), 'r1.6+1 r1+.6 r1-.6 o3-1.6 r1', 2, 1, HOUT); lijst_80(g, 361.6, 455, 267.4, 274, 'r1.4+.6 o3+2.4 r2+.4', 2, HOUT); V_80(g, (361.6, 273, 455, 286), 2, 1, HOUT); V_80(g, (400, 274.6, 419.6, 285.4), 4, 0, HOUT); vak_80(g, (402, 276, 417.6, 284), 4, 'r.7+.5 r1-1', HOUT, diep=0)
    for s in (-1, 1): steel(g, vloei([(c+s*11.6, 283), (c+s*16, 276.6), (c+s*26, 277), (c+s*38, 280)], 4), 1, .6, 2, 1.4, HOUT); krul(g, c+s*18, 280.4, 3.6, s, 90, 1.4, .34, uit=2, mat=HOUT); krul(g, c+s*42, 279.6, 3.2, -s, 90, 1.4, .34, uit=2, mat=HOUT)
    lijst_80(g, 361.6, 455, 284.8, 296, 'r2+.6 r1.4+.6 o3.6+2.6 r2+.6 r2-1', 2, HOUT); g.omlijst(deuropen, 'r1.6+1 r1.4+.6 o2+.8 r1.4', 2, 0, HOUT)
    P = [(374, 303, 402.4, 333), (416.4, 303, 445, 333), (374, 410.6, 402.4, 440), (416.4, 410.6, 445, 440)]; Q = []
    for a, b in ((374, 402.4), (416.4, 445)): m = (a+b)/2; Q.append(box(a, 337, b, 406.6).difference(Point(m, 372).buffer(13.6)).difference(box(m-11.6, 340, m+11.6, 404).difference(box(a, 361, b, 383)).buffer(-99)))
    H_ = [Point((a+b)/2, 372).buffer(9.6, quad_segs=12) for a, b in ((374, 402.4), (416.4, 445))]; Z = [d for q in Q for d in delen(q.difference(box(0, 361.4, 900, 382.6)))]; deur_80(g, deuropen, [*P, *Z], -3, 'r1.2+.9 o1.6-1.9 r.4+.4', HOUT, op=(1, .8)); [ring_80(g, h.centroid.x, 372, 12.4, 'r1.2+1.2 r1+.4 o1.6-1.4 r.6', -3, HOUT) for h in H_]
    g.draai(409.4, 444, 3.6, [(0, .4), (2, .4), (3, 0), (42, 0), (43.4, 1.2), (45.4, 1), (47, -.2), (49, .6), (52, .6), (53, 0), (134, -.4), (135.4, .6), (137, .2), (140, 1.4), (144, 1.8)], -1, mat=HOUT); V_80(g, (403, 444, 415.8, F), 2, 4, HOUT); lijst_80(g, 369, 445.6, 443, F, 'r11+1.4 o2.4-1.2', -3, HOUT)
    for cx, naam in ((408.2, 'a'), (692.4, 'b')):
        for s in (-1, 1): voluut_81(g, cx+s*78, 198.4, cx+s*28.4, 167, 1 if s < 0 else -1, 4); vaas_80(g, cx+s*31, 198.4, 14, 5, 5, HOUT, 2); steel(g, vloei([(cx+s*7, 192), (cx+s*14, 196.6), (cx+s*21, 193), (cx+s*23, 187)], 4), 1.6, 1, 5, 1.2, HOUT); krul(g, cx+s*24.4, 187, 3, s, 90, 1.2, .34, uit=5, mat=HOUT); steel(g, vloei([(cx+s*37, 194), (cx+s*44, 196), (cx+s*47, 190)], 4), 1.4, .8, 5, 1.2, HOUT)
        o = affinity.scale(Point(cx, 177).buffer(1, quad_segs=12), 11.4, 19); V_80(g, o, 6, 1, HOUT); [bloemblad(g, cx+x, y, 9, 6, a, 2, 6.6, 1, HOUT) for x, y, a in ((0, 162, 0), (-5, 163, -34), (5, 163, 34), (-9, 170, -70), (9, 170, 70), (0, 190, 180), (-5, 188, 206), (5, 188, 154))]; borstbeeld_81(g, cx, 175, 7.4, 10, 6.4)
    # het midden: een geschilderde nis onder een opzet, met een bank ervoor
    c = 550
    for m in (514, 586.4):
        g.draai(m, 311, 4.4, [(0, 1.4), (2, 1.2), (4, 0), (6, .8), (8, .4), (16, 1.6), (28, .8), (34, .4), (35.4, 1.2), (37, -.4), (70, -.8), (71.4, .2), (73, -.4), (80, .6), (84, 1.4), (86, 1.4)], 5, mat=HOUT); V_80(g, (m-5.6, 311, m+5.6, 331), 8, 0, HOUT); vak_80(g, (m-3.6, 314, m+3.6, 329), 8, 'r.7+.5 r.8-1.2', HOUT, diep=0); lijst_80(g, m-5.6, m+5.6, 309, 313, 'r1+.4 o2+1 r1', 8, HOUT, 1); V_80(g, (m-5.4, 206, m+5.4, 225), 11, 0, HOUT); vak_80(g, (m-4, 208.6, m+4, 216), 11, 'r.6+.5 r.8-1', HOUT, diep=0); lijst_80(g, m-5.6, m+5.6, 198, 207, 'r1.6+.8 o3+1.8 r2+1 r2', 11, HOUT, 1); g.consool(m-4, m+4, 343.6, 362, 6, 2.6, 1.4, HOUT)
        vaas_80(g, m, 197, 11, 5.4, 6, HOUT, 1); bol(g, m, 181, 6, 5.6, hoog=5, uit=6, mat=HOUT); lijst_80(g, m-5.8, m+5.8, 180.6, 182.8, 'r1+.6 r1', 9, HOUT, 1)
    prent_81(g, 'man2', (524.6, 231, 575.4, 325.4), -2, boogweg_80(c, 27, 257.6, 326.6)); g.boog(c, 257.6, 25.4, 'r1+1 r1+.6 r1.8-.4', 0, onder=326.6, mat=HOUT); V_80(g, (521, 228, 579, 327), .4, 1, HOUT, [boogweg_80(c, 27, 257.6, 327)]); [bol(g, c+s*24.6, 234.6, 2.6, 2.6, hoog=1.4, uit=.4, mat=HOUT) for s in (-1, 1)]
    lijst_80(g, 493, 607, 194.6, 199.4, 'r1.4+1 o2+1.6 r1.4', 6, HOUT, 1); V_80(g, (532, 178, 568.4, 195), 6, 0, HOUT); vak_80(g, (540, 181, 560.6, 189.6), 6, 'r.8+.6 r1-1.4', HOUT, diep=0); [g.consool(x-3, x+3, 176.6, 195, 4, 2, 6, HOUT) for x in (535.6, 564.8)]; lijst_80(g, 530, 570.4, 168.8, 179, 'r1.4+1 h4+4 r2+1.4 r1.6-.4 r1.6', 6, HOUT, 1)
    for s in (-1, 1): steel(g, vloei([(c+s*20, 194), (c+s*27, 193), (c+s*31, 188), (c+s*30.4, 182.6)], 4), 1.8, 1.2, 6, 1.2, HOUT)
    sofa_81(g, 492.4, 607.4, 401.6, F, (530, 569))
    # rechts: de schouw met dubbele zuilen en een schildering
    c = 692.4
    for m in (640.4, 744.6):
        for d in (-6, 6):
            g.draai(m+d, 312, 4, [(0, 1.4), (2, 1.2), (4, 0), (10, .6), (12, 1.4), (24, 1.4), (30, .4), (33, 1), (35, -.2), (72, -.6), (73.4, .4), (75, -.2), (82, .8), (87, 1.4)], 8, mat=HOUT); g.draai(m+d, 444, 4.4, [(0, .8), (3, .6), (6, -.4), (12, 1.4), (20, 2), (28, .4), (30, 1), (32, -.4), (62, -.8), (63.4, .4), (66, 0), (72, 1.2), (75, 1.4)], 13, mat=HOUT)
        V_80(g, (m-11.4, 312, m+11.4, 331), 13, 0, HOUT); vak_80(g, (m-7, 315.6, m+7, 328), 13, 'r1+.8 r1-1.6', HOUT, diep=0); lijst_80(g, m-11.4, m+11.4, 309, 313.6, 'r1.2+.6 o2.4+1.2 r1', 13, HOUT, 1); V_80(g, (m-11.4, 205, m+11.4, 225), 13, 0, HOUT); vak_80(g, (m-10, 208.4, m+10, 216), 13, 'r.8+.6 r1-1.2', HOUT, diep=0); lijst_80(g, m-11.4, m+11.4, 198, 207, 'r1.6+1 o3+2 r2+1 r2', 13, HOUT, 1)
        V_80(g, (m-13, 344, m+13, 370), 18, 0, HOUT); vak_80(g, (m-11, 346, m+11, 357), 18, 'r.8+.6 r1-1.2', HOUT, diep=0); snij_80(g, f'blok2{m:.0f}', (m-9.6, 347.6, m+9.6, 355.6), 17.6, 1, 1, HOUT, niveau=.55); V_80(g, (m-15.6, 444, m+15.6, F), 21, 0, HOUT); lijst_80(g, m-15.6, m+15.6, 441.6, 446, 'r1.4+.8 o2-1', 21, HOUT, 1)
    prent_81(g, 'beer2', (662.6, 240, 721.4, 317.6), -1, (660.4, 234.6, 724.4, 320.6)); rand_(g, box(655, 227.6, 730.6, 327.4), 'r1.4+1.4 r1.2+.6 r1-.6 o1.8-1.6 r1', 2, 1, HOUT)
    V_80(g, (655, 343, 731, 359), 14, 0, HOUT); vak_80(g, (656.6, 346, 728.6, 357.4), 14, 'r.8+.6 r1-1.2', HOUT, diep=0); snij_80(g, 'fries2', (658, 347.4, 727, 356), 13.6, 1.2, 1, HOUT, niveau=.55); lijst_80(g, 627, 758, 329.8, 345, 'r2+1 r1.4+.6 o4+3 r2.4+1.4 r1.6+.6 k3.6-1.6', 18, HOUT, 1); lijst_80(g, 627, 758, 358.6, 370, 'r2.4+.6 r1.6+.6 o3.6+2 r2+.4 r1.4', 14.6, HOUT, 1)
    V_80(g, (655, 369, 730, F), 3, 0, GRIJSMARMER, [vuur]); g.omlijst(vuur, 'r1+.8 r1.2-.8', 3, 0, GRIJSMARMER); V_80(g, (663, 378, 721, F), -14, 15, LEI); [V_80(g, (x-1, 378, x+1, F), -.4, 15, LEI) for x in (664, 720)]; V_80(g, (663, 378, 721, 380.4), -.4, 15, LEI)


def borstbeeld_81(g, x, y, w, h, U, mat=HOUT):
    """Een kleine gebeeldhouwde kop met baard, als midden van een cartouche."""
    K = Klei((x-w, y-h, x+w, y+h+4), .4); K.bol(x, y-h*.2, w*.72, h*.72, 5).bol(x, y+h*.5, w*.6, h*.7, 4); K.gezicht(x, y-h*.7, y+h*.5, w*.66); [K.groef([(x+d*w*.2, y+h*.6), (x+d*w*.3, y+h*1.1)], 1, 1) for d in (-2, -1, 0, 1, 2)]; K.klaar(g, U, mat, .3)


def sofa_81(g, x0, x1, y0, F, naden=(), U=2, mat=DOEK, d=15):
    """Een rustbank met een beklede leuning, rolkussens als armen en gedraaide poten."""
    K = Klei((x0-1, y0-3, x1+1, F-26), .7); X = [x0+1, *naden, x1-1]
    for a, b in zip(X, X[1:]): K.vorm(Polygon(vloei([(a+.6, F-27), (a+.4, y0+4), (a+3, y0+.4), ((a+b)/2, y0-1), (b-3, y0+.4), (b-.4, y0+4), (b-.6, F-27)], 4)).buffer(0), 6, 5, 1)
    K.klaar(g, U, mat, .8); V_80(g, (x0+3, F-28, x1-3, F-17), U+d, -U, mat); lijst_80(g, x0-2, x1+2, F-18, F-11, 'r1.4+.6 r3.6 r1+.6 r1', U+d, HOUT, 1, 1)
    for x in (x0, x1): g.knop(x, F-31.6, 6.6, 'r1.2+1 r1.4-.6 k2.6+1', U+d, HOUT); V_80(g, Point(x, F-31.6).buffer(6.2, quad_segs=8), U+d, -U, mat); V_80(g, (x-3.4, F-26, x+3.4, F-12), U+d, -U, HOUT); [g.draai(x, F, 2, [(0, -.6), (1, 0), (3, .6), (6, 1.4), (8, .2), (9, .8), (11, .8)], u, mat=HOUT) for u in (U+d-3, 4)]


def fig_3(g):
    A, B, F, c = 809.4, 1036.4, 455, 925; X = (849, 885.4, 923.4, 960.6, 997.4); half = [(849, 885.4), (960.6, 997.4)]; vol = [(885.4, 923.4), (923.4, 960.6)]
    gewelf = punt_81(c, 108, 330, 158, F, 16); wand = Polygon(gewelf).intersection(box(A, 100, B, F)); O = [Polygon([*vorm_81((a+b)/2, 26, 209, 290, 'klaver', 7).exterior.coords]) for a, b in half]+[Polygon([*vorm_81((a+b)/2, 27, 169.6, 290, 'klaver', 7).exterior.coords]) for a, b in vol]
    deur = (889, 329, 958, F); V_80(g, wand, 0, 12, WIT, [*O, deur]); vloer_80(g, 804, 1042, F, 26)
    # het houten tongewelf met zijn ribbe, de gordingen en de kap erboven
    schil = Polygon(punt_81(c, 111.4, 330, 154.6, 331, 16)).difference(Polygon(punt_81(c, 109.4, 330, 157, 332, 16))).intersection(box(A, 0, B, 302)); V_80(g, schil, 24, 0, HOUT)
    rib = Polygon(punt_81(c, 121, 330, 143, 331, 16)).difference(Polygon(punt_81(c, 112, 330, 154, 332, 16))).intersection(box(A, 0, B, 302)); V_80(g, rib, 5, -.5, HOUT)
    for x, y, t in ((c, 148, 0), (884.4, 164.6, 32), (965.6, 164.6, -32), (847.6, 193, 40), (1002.4, 193, -40), (820.6, 231, 58), (1029.4, 231, -58)): q = box(x-5.4, y-5, x+5.4, y+5); V_80(g, affinity.rotate(q, -t if t else 0), 24, 0, HOUT)
    sp = Polygon([(925.4, 73.6), (A, 229.6), (A, 243.6), (925.4, 88.4), (B, 242), (B, 228.6)]); V_80(g, sp, 5, -.4, HOUT); [V_80(g, (x-4.4, 142, x+4.4, 151), 24, 0, HOUT) for x in (887, 961.4)]; V_80(g, (A-.6, 143, A+2, 302), 5, 6, WIT); V_80(g, (B-2, 143, B+.6, 302), 5, 6, WIT)
    # de vensterarcade met zuilen, klaverbogen en een teruggelegen borstwering
    for o, (a, b) in zip(O, [*half, *vol]):
        m = (a+b)/2; hoog = o.bounds[1] < 200; rand_80(g, o.buffer(3, join_style=2), 2.6, 0, 1.6, N); w = box(m-14, 0, m+14, 275).intersection(o); V_80(g, o, -8, 12, HOUT, [d.intersection(o.buffer(-1.6)) for y0, y1 in (((169, 186), (187.6, 224), (225.6, 263.6)) if hoog else ((205, 223), (225, 263.6))) for d in [box(m-12.6, y0, m+12.6, y1)] if not d.intersection(o.buffer(-1.6)).is_empty]); V_80(g, o.buffer(-.4), -9.4, 11, GLAS)
        lijst_80(g, m-13.6, m+13.6, 263, 271, 'r1.4+1 r1.6+.4 r2 o1.8+1', -8, HOUT); V_80(g, (m-13.6, 270, m+13.6, 291), -5, 12, HOUT); [V_80(g, unary_union([affinity.rotate(box(m+d-3.2, 280.6, m+d+3.2, 282), t, origin=(m+d, 281.3)) for t in (0, 45, 90, 135)]), -4.2, 5, GOUD) for d in (-8.4, 0, 8.4)]; V_80(g, (m-13.4, 289.4, m+13.4, 297.6), 4, 0, HOUT)
    for x in X:
        for d in (-2.6, 2.6): g.draai(x+d, 294, 2.3, [(0, 1), (2.4, 1), (3.2, .2), (4.6, .5), (5.4, 0), (52, 0), (53, .7), (54, .1), (60, 1.2), (64, 2)], 5, mat=HOUT)
        lijst_80(g, x-7.4, x+7.4, 223.6, 230.6, 'r1.4+.6 o3+2 r1.4+.6 r1.2+.4', 5, HOUT, 1); V_80(g, (x-7.4, 290, x+7.4, 302), 8, 0, HOUT)
    for s_ in (-1, 1): steel(g, vloei([(923+s_*x, y) for x, y in ((84, 300), (89, 287), (86, 272), (88, 258), (83.6, 244), (84, 230))], 5), 1.3, .7, 0, 1.6, HOUT); [krul(g, 923+s_*x, y, q, s_*k, 90, 1.5, .34, uit=0, mat=HOUT) for x, y, q, k in ((95.6, 291, 5, 1), (81, 279, 4.4, -1), (92.4, 268, 4, 1), (80.6, 252, 3, -1), (88, 243, 2.6, 1))]; [bloemblad(g, 923+s_*x, y, 6, 3.4, s_*t, 1.4, 0, 1, HOUT) for x, y, t in ((92, 281, 60), (83, 266, -60), (90, 252, 50), (84, 232, -10), (81, 294, -50))]
    snij_80(g, 'top3', (911, 162, 936, 181), 0, 2, 0, HOUT, Polygon(punt_81(c, 104, 330, 162, 330, 16)), niveau=.55)
    lijst_80(g, A, B, 301, 309, 'r1.4+1.4 o3+2.4 r2+.6 r1.6+.4', 0, HOUT); V_80(g, (A, 308, B, 320), 1, 1, HOUT); snij_80(g, 'fries3', (A+.6, 309.4, 1030, 318), 1, 1.2, 1, HOUT, niveau=.55); lijst_80(g, A, B, 318, 321, 'r1.4+.8 r1.4+.4', 1, HOUT)
    # het geschilderde ruitveld, de lambrisering en de deur
    for v in ((A, 321, 880, 380), (968, 321, 1024, 380)): ruit_81(g, v, 5.76, 5.86, 816.6 if v[0] < 900 else 973.4, 326.6 if v[0] < 900 else 326, .5)
    for a, b, C in ((A, 880.4, [820, 833.2, 846.4, 859.8, 873]), (968, B, [972, 985.4, 998.6, 1012])):
        V_80(g, (a, 380, b, F), 2, 0, HOUT, rij_81(C[:-1] if a > 900 else C, 8.4, 395.6, 442, 'recht')); lijst_80(g, a, b, 379.6, 392, 'r1.6+.8 k2.4+1.8 r2.6+1 r1.4-1 o2.4+1.4 r1.8+.6', 2, HOUT); lijst_80(g, a, b, 444.6, F, 'r5+2.4 r1.4-.6 r1.6+.4 o2.2-1.6', 2, HOUT)
        for x in (C[:-1] if a > 900 else C): vak_80(g, (x-4.2, 395.6, x+4.2, 442), 2, 'r1+.7 o1.4-1.8 r.4', HOUT, diep=0, op=(.6, .6)); [V_80(g, (x+q*5.4-.7, 402, x+q*5.4+.7, 436), 3.2, 0, HOUT) for q in (-1, 1)]
    g.omlijst(deur, 'r2+1.6 r1.4+.6 o3+1.2 r1.6+.6', 0, 0, HOUT); lijst_80(g, 879.6, 968.4, 319.6, 326.4, 'r1.6+1 r1.4-.4 o2.4+1.8 r1.4+.4', 2, HOUT, 1)
    P = [vorm_81(x, 9.6, 340, 417.6, 'recht') for x in (898.4, 911.6, 933, 946.2)]+[vorm_81(x, 9.6, 421.6, 446.6, 'recht') for x in (898.4, 911.6, 933, 946.2)]; deur_80(g, deur, P, -4, 'r1.2+.8 o1.8-2 r.6', vleugels=2, naad=1.6, op=(.6, .6))
    for i, x in enumerate((898.4, 911.6, 933, 946.2)): V_80(g, box(x-4.2, 340.6, x+4.2, 354).difference(vorm_81(x, 5.6, 347, 360, 'spits', 5)), -3.8, 5, HOUT); g.knop(x, 344.6, 1.8, 'r.5+.6 k1+.6', -3.8, HOUT)
    for s_, x in ((1, 880), (-1, 968)): g.consool(x-2, x+2, 326, 374, 4, 2, 0, HOUT)
    # rechts staat de schouw, van opzij gezien, tegen de zijmuur
    V_80(g, [(1036, 309), (1030.6, 309), (1012, 349.6), (1036, 349.6)], 22, 0, N); lijst_80(g, 1004.6, 1036, 349, 359, 'r1.6+1 r4-.6 o2.6+1.6 r1.6+.4', 20, N, 1); V_80(g, (1010, 358, 1036, 392), 20, 0, N); lijst_80(g, 1002, 1036, 390.8, 403, 'r2+.6 r1.6+.6 r2+.6 r1.6-.4 r2.4+.8 r2.4+.6', 19, N, 1)
    [V_80(g, (1025, 402, 1036, F), 20, 0, N), V_80(g, (1009.6, 436.6, 1036, F), 20, 0, N)]; g.draai(1016.4, 437, 3.6, [(0, 1.4), (2, 1.4), (3.6, 0), (24, 0), (25, .8), (26, .2), (31, 1.8), (34.6, 3)], 14, mat=N)


def fig_4(g):
    A, B, F, Y, R = 282.4, 819.4, 853, 598, 90; lim = box(A, 480, B, F); U = 5; Cb, Cp = (461.6, 821.2), (282.4, 641.4); boogv = [unary_union([g.vorm(boogweg_80(c, R, Y, 676, 6)), box(c-56, 650, c+56, F), box(c-108, 694, c+108, F)]).intersection(lim) for c in Cb]
    nissen = [g.vorm(boogweg_80(c, 26, 686, 806)).intersection(lim) for c in Cp]; V_80(g, (A, 490, B, F), U, 12, WIT, boogv+nissen); V_80(g, (A, 505, B, F), -6, 14, WIT, [box(426.4, 703, 498.8, F), box(785, 703, B, F), *nissen]); vloer_80(g, 276, 824, F, 30, N)
    for c in Cb:
        p = [(c-56, 676), (c-R, 676), (c-R, Y), *cirkelboog(c, Y, R, 180, 0 if c < 700 else 91), *([(c+R, 676), (c+56, 676)] if c < 700 else [])]; g.lijst(p, 'r2+1.4 r4+1 r1.4-.6 r4+1.2 r1.4+.6 r5 r1.6-1', U, 0, WIT)
    # de penanten: bovenin een cartouche tussen kleine hermen, onderaan zuilen met een nis en een beeldengroep
    for c in Cp:
        zij = (1,) if c < 300 else (-1, 1); M = lambda v: g.vorm(v).intersection(lim); X = lambda a, b: (max(A, c+a), min(B, c+b))
        for y0, y1, L, w in ((516, 531, 'r1.6+1 r1.4+.6 o2.4+1.6 r2+.6 r1.6+.6 r1.4+.4 r2+.8', 62), (603.6, 616, 'r1.4+.6 r1.6+1 o2.6+2 r2.4+2 r1.6-.4 r1.6+.6 r1.2', 72), (639.6, 646, 'r1.4+.6 r1.4+.4 o2+1 r1.4+.4', 72)): a, b = X(-w, w); lijst_80(g, a, b, y0, y1, L, U+4, WIT, 1)
        a, b = X(-72, 72); V_80(g, (a, 615, b, 646), U+4, 0); g.tanden(a, b, 615.4, 619.6, round((b-a)/4), U+6, 2, .55, WIT); lijst_80(g, a, b, 619.8, 630, 'r1.4+.6 r1.6+.6 o3+1.2 r1.6-1.6 r2.4', U+4, WIT, 1)
        for x in [c+8.8*i for i in range(-6, 7)]+[c-61, c+61]:
            if x > A+3: g.knop(x, 634, 3, 'r.7+.9 r.6-.5 k1.7+1', U+4, GEELMARMER)
        for s in zij:
            m = c+s*47.6; pilaster_80(g, m-4.4, m+4.4, 530.4, 596, U+3, 7, 4, (m-3, 541, m+3, 590), veld=ROODMARMER); m = c+s*47.8; u = U+6
            V_80(g, (m-10, 645, m+10, 662), u, 0); bladkap(g, m-9, m+9, 661.4, 645.6, u, WIT); g.pilaster(m-8.6, m+8.6, 768, 661, u, groef=5, diep=1.2, mat=ROODMARMER); lijst_80(g, m-9.4, m+9.4, 767.4, 774.4, 'r1.6+.8 r3 o1.6+.8 r.8', u, WIT, 1); V_80(g, (m-9.4, 774, m+9.4, 816), u, 0); snij_80(g, f'trommel4{m:.0f}', (m-8.6, 775, m+8.6, 814.6), u, 1.4, 1, WIT, niveau=.6)
            V_80(g, sorted_81(c+s*61, c+s*70, 646, 816), U+2, 0, GEELMARMER)
            for a, b, d in ((m-13.4, m+13.4, 4), (m-16.4, m+16.4, 6)): lijst_80(g, a, b, *((820, 833) if d == 4 else (832, F)), 'r9+1.4 r1.4+.4 o2.6-1' if d == 4 else 'r7+1 r10-.6 r2.4+.6 r1.6-.8', U+d, WIT, 1)
            for q in (-1, 1): krul(g, c+s*13, 595-q*7, 4.6, s*q, 90, 1.4, .34, uit=U+2, mat=WIT)
            steel(g, vloei([(c+s*8, 596), (c+s*22, 601), (c+s*36, 599), (c+s*46, 590)], 4), 2.2, 1.4, U+2, 1.2, WIT); beeld_80(g, (min(c+s*40, c+s*52), 578, max(c+s*40, c+s*52), 602), U+4, 5, .5, WIT, Point(c+s*46, 591).buffer(6.4))
        o = affinity.scale(Point(c, 562).buffer(1, quad_segs=20), 27, 24); q = M(o); V_80(g, q, U+2, 0, GROENMARMER); [bol(g, c+d*9 if c > 300 else c+14, 562, 7 if c > 300 else 8, 15, hoog=2.4, uit=U+2, mat=WIT) for d in ((-1, 1) if c > 300 else (0,))]; [krul(g, c+q*30, 562+t*14, 4.6, q*t, 90, 1.4, .34, uit=U+1, mat=WIT) for q in zij for t in (-1, 1)]; r_ = M(o.buffer(1)).difference(o.buffer(-2.6)); [glad(g, lambda: [plaatje(g, e, 5, U+4, WIT) for e in stukken_(d, 60)]) for d in delen(r_)]
        seg = [(x, y) for x, y in segment_81(c, 38, 548.6, 534.4) if x >= A]; g.lijst(seg, 'r1.6+3 r1.4-.6 r2+.8 r1.4+.8', U+4, 0, WIT); [g.knop(c+s*36.6, 552.6, 5.4, 'r1.2+2 r1-.6 k3+1.4', U+4, WIT) for s in zij]
        if c > 300: V_80(g, affinity.scale(Point(c, 530.6).buffer(1), 6.4, 9.4), U+11, -U); rand_80(g, affinity.scale(Point(c, 530.6).buffer(1), 6.4, 9.4), 1.6, U+11, 1.6, WIT); [bloemblad(g, c+x, y, 7, 4, t, 1.8, U+10, 1, WIT) for x, y, t in ((0, 523, 0), (-4, 524, -36), (4, 524, 36), (-7, 530, -70), (7, 530, 70))]
        # de grote nis
        r = 26; nis = M(boogweg_80(c, r, 686, 806)); V_80(g, nis.buffer(1, join_style=2).intersection(lim), -12.4, 20); g.boog(c, 686, r, 'r1.4+1.2 r2+.8 r1.4-.6 r2+.8 r1.2-1', U, 180 if c > 300 else 89.9, mat=WIT)
        [lijst_80(g, *sorted((c+s*27, c+s*39)), y0, y1, L, U, WIT) for s in zij for y0, y1, L in ((692, 703, 'r1.6+.6 r3-.2 r1.4+.6 o2.4+1.2 r2+.4'), (711.6, 717, 'r1.6+.6 o2+.8 r1.4'))]; a, b = X(-27, 27); lijst_80(g, a, b, 766.6, 776, 'r1.6+.6 r1.4+.4 o2.6+1.8 r1.6+.4 r1.6', -2, WIT); V_80(g, (a, 775, b, 807), -2, 13)
        [vak_80(g, (min(c+s*15, c+s*25), 778, max(c+s*15, c+s*25), 794.6), -1.9, 'r1+.6 r1-1.4', WIT, diep=4) for s in zij]; lijst_80(g, a, b, 796, 807, 'r3+1.4 r1.4+.6 o3-1.6 r2-.2', -2, WIT)
        a, b = X(-13, 13); V_80(g, (a, 762, b, 816), 2, 0); lijst_80(g, a, b, 761, 768, 'r2+.4 r1.4+.6 o2+1 r1.2', 2, WIT, 1); lijst_80(g, a, b, 795.6, 816, 'r14+1.6 r2+.6 o3-1.6', 2, WIT, 1)
        if c > 300: vak_80(g, (c-10.4, 776, c+10.4, 795), 2.1, 'r.8+.6 r1-1.4', WIT, GROENMARMER, diep=0); g.knop(c, 785.6, 7.4, 'r1+2 r1-.8 k3+1.4', .8, GRIJSMARMER)
        [beeldje_80(g, c+d, t, 762, -1, MARMER, m) for d, t, m in (((-7.4, 690, 0), (7.6, 687.6, 1)) if c > 300 else ((9, 690, 0),))]; V_80(g, (max(A, c-16), 759.6, c+17, 762.6), 3.6, 8, MARMER)
        for s in zij: x = c+s*77; beeldje_80(g, x, 513, 577, U+1, WIT, s); [bloemblad(g, x+q*4, 531, 24, 8, q*t, 1.6, U, 1, WIT) for q, t in ((-1, 34), (1, 34), (-1, 56), (1, 56))]; V_80(g, [(x-8, 575.6), (x+8, 575.6), (x+5, 582), (x-5, 582)], U+6, 0)
        # de doorgaande plint en de sluitsteen met een slinger boven de nis
        a, b = X(-70, 70); lijst_80(g, a, b, 815, 822.6, 'r2+.6 r1.4+.6 o2.6+1.4 r1.6', U, WIT); lijst_80(g, a, b, 829, 837.6, 'r1.6+.8 r5-.4 r1.6+.6', U, WIT); lijst_80(g, a, b, 846, F, 'r5.6+1 r1.4-.8', U+1, WIT); a, b = X(-28, 28); n = round((b-a)/13.4); [vak_80(g, (a+(b-a)*i/n+1.4, 838.8, a+(b-a)*(i+1)/n-1.4, 845), U+.1, 'r.7+.5 r.7-1', WIT, ROODMARMER, diep=0) for i in range(n)]
        if c > 300: g.consool(c-4.4, c+4.4, 645.6, 663, 6, 3, U, WIT); [slinger(g, c+q*5, 650, c+q*36, 650, 6, 2.4, U, WIT, 0) for q in (-1, 1)]
        for s in zij: p = [(c+s*a, y) for a, y in ((0, 511), (54, 511), (54, 504.4), (70, 504.4), (70, 497.6), (86, 497.6), (86, 492.4))]; g.lijst(p[::-1] if s > 0 else p, 'r1.2+1.4 r1.2-.4 r1.6+1 r1', U, 0, WIT) if s < 0 else g.lijst(p[::-1], [(a, b) for a, b in leden('r1.2+1.4 r1.2-.4 r1.6+1 r1')], U, 0, WIT)
    # onder de bogen: een schildering, een deur met gebroken fronton en vakken met schilderwerk
    for k, c in enumerate(Cb):
        D = lambda a, y0, b, y1: g.vorm((c+a, y0, c+b, y1)).intersection(lim); zij = (-1, 1) if k == 0 else (-1,); e = 85 if k == 0 else 0
        veld = g.vorm(boogweg_80(c, 84, Y, 670)).difference(box(c-70, 655, c+70, 672)).difference(Polygon([(c-60, 672), (c-58, 654), *segment_81(c, 58, 654, 630), (c+58, 654), (c+60, 672)])).intersection(lim); prent_81(g, f'doek4{k}', (c-84, 514, min(B, c+84), 670), -5, veld); rand_80(g, g.vorm(boogweg_80(c, 88, Y, 690)).intersection(lim), 4, -6, 1.6, WIT)
        for s in zij:
            a, b = sorted((c+s*55.6, c+s*107.8)); lijst_80(g, a, b, 691.4, 704, 'r1.4+.6 r3-.2 r1.6+.8 o2.6+1.6 r2+.6', -6, WIT); lijst_80(g, a, b, 711, 718, 'r1.6+.8 r1.4+.4 o2+.8 r1.4', -6, WIT); v = (a+2, 719.4, b-2, 812); V_80(g, box(*v).buffer(-3.4, join_style=2), -5.7, 1, GROENMARMER); rand_(g, box(*v), 'r1.2+1 r1.4+.6 r1.4-1.2', -6, 1, WIT)
            m = (a+b)/2; q = Polygon([(m-13, 727), (m+13, 727), (m+13, 732), (m+17, 732), (m+17, 799), (m+13, 799), (m+13, 804.4), (m-13, 804.4), (m-13, 799), (m-17, 799), (m-17, 732), (m-13, 732)]).buffer(-.6, join_style=2); V_80(g, q, -5.35, 1, GEELMARMER); rand_80(g, q, .9, -5.3, 1, WIT); prent_81(g, f'figuur4{k}{s+1}', (m-16, 728, m+16, 803.4), -5, q.buffer(-1, join_style=2))
            for y0, y1, L, d in ((815, 822.6, 'r2+.6 r1.4+.6 o2.6+1.4 r1.6', 1), (822, 837.6, 'r6+.8 r1.4+.6 r5-.4 r1.6+.6', 1), (846, F, 'r5.6+1 r1.4-.8', 3)): lijst_80(g, a, b, y0, y1, L, -6+d, WIT)
            V_80(g, (a, 837, b, 847), -3.6, 8); [vak_80(g, (a+2.4+12.6*i, 838.6, a+12+12.6*i, 845.4), -3.5, 'r.7+.5 r.7-1', WIT, ROODMARMER, diep=5) for i in range(int((b-a-2)/12.6)+(1 if (b-a-2) % 12.6 > 11 else 0))]
            m = c+s*46; V_80(g, (m-4.8, 672, m+4.8, 841), -1, 7, HOUT); [vak_80(g, v, -.9, 'r.7+.6 r.7-1', HOUT, diep=5) for v in ((m-3.6, 674, m+3.6, 691),)]; [bol(g, m, y, 2.3, 2.3, hoog=1.8, uit=-1, mat=GOUD) for y in [721.6+6.36*i for i in range(19)]]; lijst_80(g, m-5, m+5, 690.6, 701, 'r1.4+.6 o3+2 r2+1 r2+.4', -1, HOUT, 1); g.knop(m, 706, 4, 'r1+1.4 k2.4+1.6', -1, HOUT); lijst_80(g, m-5, m+5, 711, 717.4, 'r1.4+.6 o2+1 r1.6+.4', -1, HOUT, 1); lijst_80(g, m-6.4, m+6.4, 840, F, 'r6.6+1.4 r3+1 o2.6-1.6', 0, HOUT, 1)
            pr = [(x, y) for x, y in segment_81(c, 57.6, 655, 629)]; pr = [p for p in pr if (p[0] < c-11 if s < 0 else p[0] > c+11)]; g.lijst(pr, 'r1.6+3 r1.6-.8 r2+.6 r1.6-.6 r2+1 r1.6+.4', -4, 0, HOUT); g.knop(c+s*13, 638, 4.6, 'r1+3 r1-.8 k2.4+1.4', -4, HOUT)
        a, b = c-66, min(B, c+66); T = Polygon([(c-56, 656), *segment_81(c, 57.6, 655, 632), (c+56, 656)]).intersection(lim); V_80(g, T, -4, 8, HOUT); snij_80(g, f'fronton4{k}', (c-34, 641, min(B, c+34), 654.6), -4, 1.6, 1, HOUT, T.buffer(-1), niveau=.6); lijst_80(g, a, b, 654.6, 669.6, 'r1.6+1 r1.4+.6 h3+2.4 r2.4+2 r1.4-.4 o3+2 r1.6+.4', -4, HOUT, 1)
        V_80(g, D(-41, 669, 41, 703), -2, 8, HOUT); lijst_80(g, c-41, min(B, c+41), 689.6, 699, 'r1.4+.6 r2+.4 o3+1.6 r1.4+.4', -2, HOUT); [snij_80(g, f'fries4{k}{i}', (c+p, 674.6, c+q, 688), -2, 1, 1, HOUT, niveau=.6) for i, (p, q) in enumerate(((-35.6, -12), (12, 35.6))) if c+q < B]
        if k == 0: ring_80(g, c, 681, 9, 'r1.2+2.4 r1-.8 o1.4-1.4 r.6', -2, HOUT); beeld_80(g, (c-6, 675, c+6, 687), -2, 1.6, .4, HOUT, Point(c, 681).buffer(5)); vaas_80(g, c, 655, 34, 6.6, -2, HOUT, 0)
        d0 = D(-35.4, 703, 37.4, F); x0, _, x1, _ = d0.bounds; g.omlijst((x0, 703, x1 if k == 0 else B+20, F), 'r1.4+1 r1.4+.4 o2+.8 r1', -5, 0, HOUT) if k == 0 else g.lijst([(x0, F), (x0, 703), (B, 703)], 'r1.4+1 r1.4+.4 o2+.8 r1', -5, 0, HOUT); V_80(g, d0, -9, 13, HOUT)
        for s in zij:
            m = c+s*17.4+1; q = Polygon([(m-13, 710), (m+13, 710), (m+13, 733), (m+9.6, 737), (m+9.6, 803), (m-9.6, 803), (m-9.6, 737), (m-13, 733)]); vak_80(g, q, -8.9, 'r1.2+1 r1.4-.6 o1.8-1.2 r.6', HOUT, diep=10); q = Polygon([(m-8, 740), (m-4, 734.4), (m+4, 734.4), (m+8, 740), (m+8, 798), (m+4, 803), (m-4, 803), (m-8, 798)]).buffer(-1.4, join_style=2); rand_80(g, q, 1.2, -9.8, 1, HOUT); ring_80(g, m, 719.6, 6.6, 'r1.2+1.4 r1.2-.6 k2.6+1', -9.4, HOUT); g.knop(m, 804.6, 2.6, 'r.6+.8 k1.6+1', -9, HOUT)
            vak_80(g, (m-13, 815.6, m+13, 844), -8.9, 'r1.2+1 r1.4-.6 o1.8-1.2 r.6', HOUT, diep=10, op=(1.6, .9)); lijst_80(g, m-15, m+15, 808.6, 815, 'r1.4+.6 o2+1.2 r1.6+.4 r1.4', -9, HOUT)
        k == 0 and V_80(g, (c-.4, 704, c+2.4, 846), -7.6, 9, HOUT); lijst_80(g, x0, x1, 846, F, 'r5+1.2 o1.6-1', -9, HOUT)


def zuilgroep_81(g, c, w, y0, y1, U, mat=N, d=4):
    """Een arcadepijler met twee zuiltjes: kapiteel, schacht en voet."""
    [g.draai(c+s*(w/2-3.4), y1, 2.2, [(0, 1.2), (2.4, 1.2), (3.2, .4), (5.4, .8), (6.4, 0), (y1-y0-12, 0), (y1-y0-11, .6), (y1-y0-10, 0), (y1-y0-4, 1.2), (y1-y0-2, 1.6), (y1-y0, 1.6)], U-1, mat=mat) for s in (-1, 1)]; lijst_80(g, c-w/2-1, c+w/2+1, y1-4, y1+3, 'r3+.6 r2-.4 r2', U-1, mat, 1)


def fig_5(g):
    A, B, F, c = 315.6, 788.6, 1240.4, 552; G = (374.4, 464.4, 639.6, 729.6); O = [Polygon(punt_81(x, 36.4, 962, 912, 1012)) for x in G]; D = [(375, 0), (729, 1)]; Od = [Polygon([(x-34.4, F), (x-34.4, 1101), *segment_81(x, 34.4, 1101, 1079), (x+34.4, 1101), (x+34.4, F)]) for x, _ in D]; vuur = Polygon([(515.4, F), *segment_81(c, 36.6, 1188, 1170), (588.6, F)])
    V_80(g, (A, 886.6, B, F), 0, 12, WIT, [*O, *Od, vuur]); vloer_80(g, 310, 794, F, 30); lijst_80(g, A, B, 885.6, 899, 'r1.6+1 r7 o3+2 r1.6+.4', 0, HOUT)
    # de galerij: spitsbogen op zuiltjes met een achterwand, waterlijsten en een borstwering met boogjes
    for x in G: V_80(g, (x-40, 906, x+40, 1012), -26, 27, WIT); V_80(g, Polygon(punt_81(x, 38, 962, 909, 1012)).difference(Polygon(punt_81(x, 36.4, 962, 912, 1013))), -2, 26, WIT)
    ringen = unary_union([Polygon(punt_81(x, 49.6, 962, 898.6)) for x in G])
    for x, z in ((374.4, 1), (464.4, -1), (639.6, 1), (729.6, -1)):
        kn = box(x-60, 880, x+45, 963) if z > 0 else box(x-45, 880, x+60, 963)
        for r, top, L in ((36.4, 912, 'r1.4+1 r1.6+.8 r1.4-.4'), (40.8, 907.6, 'r1.6+1.6 r2.4-.6 r1.6+.6'), (46.2, 902.4, 'r1.2+2 r1.4+.6 r.8-1')):
            p = LineString(punt_81(x, r, 962, top)).intersection(kn); p = linemerge(p) if p.geom_type != 'LineString' else p; q = list(p.coords); q = q if q[0][0] < q[-1][0] else q[::-1]; g.lijst(q, L, 0, 0, N)
        for i in range(26):
            q = Polygon(punt_81(x, 43.6, 962, 905, None, 14)); e = LineString(punt_81(x, 42.9, 962, 905.6, None, 14)); t = e.interpolate((i+.5)/26, normalized=True); kn.contains(t) and bol(g, t.x, t.y, 1, 1, hoog=.9, uit=1.4, mat=BAK)
    for a, b in ((A, 515), (589, B)): lijst_80(g, a, b, 960.8, 968.6, 'r1.4+.6 r1.6+.6 o2.6+1.6 r2+.6', 0, N)
    for v in ((A, 325.4), (513.6, 524), (580, 590.4), (778.6, B)): lijst_80(g, *v, 975, 979.4, 'r1.4+.8 o1.8+1 r1', 0, N)
    for x, w in ((332, 12), (419.4, 16), (508, 12), (596, 12), (684.6, 16), (772, 12)): zuilgroep_81(g, x, w, 968, 1007, 3)
    for a, b in ((A, 521), (583, B)):
        lijst_80(g, a, b, 1009, 1016, 'r3+1 r1.6+1 r1.6+.6', 0, N); V_80(g, (a, 1015, b, 1042), 1.4, 0, N); lijst_80(g, a, b, 1040, 1052, 'r1.4+.6 r2.6 r1.6+.8 o3+2 r2+.6 r1.4', 0, N)
    for x in G:
        v = box(x-35, 1015.4, x+35, 1040); q = [vorm_81(x+d, 11, 1019.4, 1038.4, 'spits', 7) for d in (-24.6, -8.2, 8.2, 24.6)]; V_80(g, v, 2.6, 0, N, q); [rand_80(g, e, .8, 1.4, 1, N) for e in q]; [V_80(g, (x+s*37.6-1.6, 1017, x+s*37.6+1.6, 1036), 3, 0, N) for s in (-1, 1)]; [V_80(g, (x+d-2, 1026, x+d+2, 1028.6), 3.4, 0, N) for d in (-32.8, -16.4, 0, 16.4, 32.8)]
    # voegen van de grote blokken
    vo = [box(a, y-.25, b, y+.25) for a, b, y in ((428, 466, 1099), (464, 494, 1078.6), (432, 470, 1114), (610, 640, 1081), (634, 670, 1097.6), (622, 668, 1115), (428, 440, 1095), (636, 656, 1095))]+[box(x-.25, a, x+.25, b) for x, a, b in ((458.8, 1064, 1078), (460, 1099, 1113), (645.4, 1051, 1061), (645.4, 1086, 1099), (645.4, 1115, 1126))]; [V_80(g, v, .5, 0, MORTEL) for v in vo]
    # de deuren onder een segmentboog van baksteen
    for x, i in D:
        for r, y, top, L in ((34.4, 1101, 1079, 'r1.4+1 o2.4+1.2 r1.6+.4'), (39.8, 1099.6, 1073.6, 'r1.6+2.4 r1.4-.6 r1.6+.6')): g.lijst([(x-r, 1134), *segment_81(x, r, y, top), (x+r, 1134)], L, 0, 0, N)
        buit, binn = segment_81(x, 51.6, 1097, 1066), segment_81(x, 44.6, 1098, 1072.6); n = 20
        for j in range(n): V_80(g, Polygon([binn[j], buit[j], buit[j+1], binn[j+1]]).buffer(-.15, join_style=2), 1.6 if j % 2 else 1.1, 0, BAK)
        for s in (-1, 1): tand_81(g, x+s*44.6, 1098, 1133.6, 10, s, 1.4, 3, 9)
        for s in (-1, 1): V_80(g, sorted_81(x+s*34.4, x+s*37.4, 1133, F), 2, 0, N)
        V_80(g, Polygon([(x-34.4, 1101.4), *segment_81(x, 34.4, 1101, 1079), (x+34.4, 1101.4)]), -5, 11, HOUT); rand_80(g, Polygon([(x-31, 1100), *segment_81(x, 31, 1099, 1082), (x+31, 1100)]), 1.2, -5, 1.4, HOUT); snij_80(g, f'boog5{i}', (x-28, 1084, x+28, 1098.6), -5, 1.4, 0, HOUT, Polygon([(x-29, 1099), *segment_81(x, 29, 1098.4, 1083.4), (x+29, 1099)]), niveau=.55); lijst_80(g, x-34.4, x+34.4, 1099, 1105, 'r1.6+.8 o2.4+1.2 r2+.4', -5, HOUT)
        X = [x+d for d in (-25.4, -11, 11, 25.4)]; P = rij_81(X, 12, 1109.4, 1150.6, 'schuin', 3.4)+rij_81(X, 12, 1165.6, 1195, 'schuin', 2.6); deur_80(g, (x-34.4, 1101, x+34.4, F), P, -6, 'r1.4+1 o1.8-2 r.6', vleugels=2, naad=2.4, op=(.8, .8))
        for e in X: ring_80(g, e, 1158, 5.8, 'r1.2+1.2 r.8-.6 o1.2-1.4 r.4', -6, HOUT); [(ring_80(g, e, y, 5.8, 'r1.2+1.2 r.8-.6 r.6', -6, HOUT), rand_(g, box(e-2.6, y-2.6, e+2.6, y+2.6), 'r.6+.5 r.6-.4', -5.4, 1, HOUT)) for y in (1204.8, 1218)]
        [g.knop(x+s*17.6, 1107.6, 1.8, 'r.5+.7 k1+.5', -6, KOPER) for s in (-1, 1)]; [g.knop(x, y, 1.8, 'r.5+.6 k1+.4', -5, HOUT) for y in (1114, 1158, 1204, 1218)]; lijst_80(g, x-34.4, x+34.4, 1226.6, F, 'r9+1.2 o1.6+.6 r1.4-1.4', -6, HOUT)
    # de lambrisering
    for a, b, C, E in ((A, 337.6, [324], [324]), (412.4, 484, [426, 437.6, 449.4, 461.2, 473], [425.6, 438.2, 450.8, 463.4, 476]), (620, 691.6, [631, 642.8, 654.6, 666.4, 678], [628, 640.6, 653.2, 665.8, 678.4]), (766.4, B, [780.4], [780.4])):
        V_80(g, (a, 1133, b, F), 2, 0, HOUT, rij_81(C, 9, 1166, 1190, 'schuin', 2.2)); lijst_80(g, a, b, 1131.6, 1137, 'r1.4+.8 o2.4+1.6 r1.6+.4', 2, HOUT); lijst_80(g, a, b, 1142, 1149, 'r1.6+.6 r1.6+.8 o2.4+1.4 r1.4+.4', 2, HOUT)
        z = box(a+.4, 1136, b-.4, 1143).difference(unary_union([Polygon(boogweg_80(e, 3.8, 1141, 1144)) for e in E])); V_80(g, z, 3.4, 0, HOUT)
        for e in C: ring_80(g, e, 1158, 5.6, 'r1.2+1.4 r.8-.6 o1.2-1.4 r.4', 2, HOUT); vak_80(g, vorm_81(e, 9, 1166, 1190, 'schuin', 2.2), 2, 'r1+.8 o1.4-1.6 r.4', HOUT, diep=0)
        lijst_80(g, a, b, 1191, 1198.6, 'r1.4+.6 r1.6+.6 o2.6+1.6 r2+.4', 2, HOUT); n = max(2, round((b-a)/4.7)); [V_80(g, (a+(b-a)*i/n+.2, 1198, a+(b-a)*(i+1)/n-.2, 1221), 2.9, 0, HOUT) for i in range(n)]; lijst_80(g, a, b, 1220, F, 'r11+4 r1.6+.4 o2.6-1.2 r2-1 r1.6-.8', 2, HOUT)
    # de schouw met een hoge gemetselde trechter
    h = [(531.6, 978), (572.6, 978), (604, 1087), (500, 1087)]; H_ = Polygon(h); V_80(g, H_.buffer(-1, join_style=2), 14, 0, MORTEL); y = 978.4; n = 21
    for j in range(n): q = H_.intersection(box(400, 978+109*j/n+.18, 700, 978+109*(j+1)/n-.18)); med = Point(c, 1045).buffer(20); [V_80(g, d, 14.8, 0, BAK) for d in delen(q.difference(med)) if d.area > .4]
    for s in (-1, 1): p = LineString([(c+s*20.5, 978), (c+s*52, 1087)]); [bol(g, *p.interpolate((i+.5)/24, normalized=True).coords[0], 1.2, 1.4, hoog=1, uit=15, mat=N) for i in range(24)]; V_80(g, p.buffer(1.7, cap_style=2), 15.2, 0, N)
    vier = unary_union([Point(c+x*10.6, 1045+y*10.6).buffer(13.4, quad_segs=10) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))]+[box(c-14, 1031, c+14, 1059)]); V_80(g, vier, 16, 0, N); rand_80(g, vier, 2, 16, 1.8, N); rand_80(g, vier.buffer(-3.4), 1.2, 16, 1, N); K = [(c-8.6, 1036), (c+8.6, 1036), (c+9.4, 1047), (c+6, 1054), (c, 1058.6), (c-6, 1054), (c-9.4, 1047)]; V_80(g, K, 18, 0, N); rand_80(g, K, 1, 18, .8, N); [krul(g, c+s*14.4, 1045, 3, s, 90, 1.4, .34, uit=16, mat=N) for s in (-1, 1)]; [bloemblad(g, c+x, 1034.6, 8, 3.4, t, 1.6, 16, 1, N) for x, t in ((0, 0), (-3, -34), (3, 34), (-5, -64), (5, 64))]; [bloemblad(g, c+x, 1060, 5, 3, 180-t, 1.4, 16, 1, N) for x, t in ((0, 0), (-3, -40), (3, 40))]
    V_80(g, (531, 898, 573.4, 960), 12, 0, N); lijst_80(g, 531, 573.4, 899.4, 914, 'r1.8+.6 r2.4-.4 r1.8+1 r2.4-.6 r1.8+1 r2.4-.6 r1.8+.8', 12, N, 1); lijst_80(g, 531, 573.4, 911.4, 915.4, 'r1+.8 o2+1.2 r1', 12.6, N, 1); [V_80(g, (x-1.4, 915, x+1.4, 921.4), 14, 0, N) for x in (533.6, 536.8, 548.6, 552.2, 555.8, 567.6, 570.8)]; lijst_80(g, 531, 573.4, 920.6, 930, 'r1.6+.6 r2-.4 r1.4+.6 o2.6+1.2 r1.8+.2', 12, N, 1)
    ring_80(g, c, 942, 13, 'r1.6+2 r1.6+.6 r1.4-1 o2-1.4 r1', 12, N); [vak_80(g, (min(c+s*15.6, c+s*19.4), 931, max(c+s*15.6, c+s*19.4), 954), 12.1, 'r.7+.6 r.7-1', N, diep=0) for s in (-1, 1)]
    lijst_80(g, 531, 573.4, 954, 968, 'r1.6+1 r2+.6 r1.6+.6 o5+3 r2-.6 r1.8+.4', 13, N, 1); V_80(g, (533, 967, 571.4, 978), 13.6, 0, N); [g.consool(x-1.8, x+1.8, 967, 976, 4, 1.4, 13.6, N, 0) for x in (535.6, 540, 550, 554, 564, 568.4)]; lijst_80(g, 531, 573.4, 974.6, 979.4, 'r1.4+.8 o2+1 r1.4', 14, N, 1)
    lijst_80(g, 499, 605, 1086, 1097.6, 'r7.6+1.4 r1.4+.4 o2.6-1.4', 14, N, 1); lijst_80(g, 484, 620, 1095, 1114, 'r1.6+1 r1.6+.6 r1.4+.6 r5+.4 r1.4+1.6 o3.4+2.4 r2+1 r1.6+.6', 14, N, 1); [V_80(g, (x-3, 1101, x+3, 1105.6), 19, -13, N) for x in [489+15.75*i for i in range(9)]]
    C = [c+14.86*(i-2.5) for i in range(6)]; vk = rij_81(C, 10.4, 1116, 1139.6, 'spits', 7); V_80(g, (484, 1113, 620, 1142), 14, 0, N, vk); V_80(g, (485, 1114, 619, 1141), 12.4, 0, N); [rand_80(g, q, .9, 12.6, 2.2, N) for q in vk]; [V_80(g, (x-2.6, 1118.6, x+2.6, 1138), 15.4, 0, N) for x in (487.6, 499.6, 604.4, 616.4)]; [V_80(g, (x-2.2, 1127, x+2.2, 1129.6), 15.2, 0, N) for x in [c+14.86*(i-3) for i in range(7)]]
    lijst_80(g, 484, 620, 1139.6, 1149.4, 'r1.6+.6 r1.6+.6 o3+2 r2+.8 r1.6+.4', 14, N, 1); kap = Polygon([(484, 1148), (620, 1148), (634, 1194), (470, 1194)]); mond = Polygon([(515.4, 1195), (515.4, 1188), *segment_81(c, 36.6, 1188, 1170)[1:-1], (588.6, 1188), (588.6, 1195)]); V_80(g, kap.difference(box(503, 1148, 601, 1195)).buffer(-.6, join_style=2), 12.6, 0, MORTEL)
    for j in range(10): q = kap.intersection(box(400, 1149.4+4.46*j+.18, 700, 1149.4+4.46*(j+1)-.18)); [V_80(g, d, 13.4, 0, BAK) for d in delen(q.difference(box(502.6, 1148, 601.4, 1195)))]
    V_80(g, (503, 1148, 601, 1194), 13, 0, N, [mond]); [g.consool(x-2.4, x+2.4, 1148.6, 1155.4, 4, 1.6, 13, N, 0) for x in [508+14.7*i for i in range(7)]]
    for r, y, top, L in ((36.6, 1188, 1170, 'r1.6+1 r1.6+.6 r1.4-.6'), (43, 1184.6, 1163, 'r1.4+2 r1.4+.4 r1.4-1.6')): g.lijst([*([(c-r, 1194)] if r < 40 else []), *segment_81(c, r, y, top), *([(c+r, 1194)] if r < 40 else [])], L, 13, 0, N)
    e = LineString(segment_81(c, 41.4, 1184.6, 1165)); [bol(g, *e.interpolate((i+.5)/13, normalized=True).coords[0], 1.7, 1.7, hoog=1.4, uit=13, mat=N) for i in range(13)]
    for s in (-1, 1):
        V_80(g, sorted_81(c+s*37, c+s*78, 1194, F), 10, 0, N); lijst_80(g, *sorted((c+s*36.6, c+s*80)), 1192, 1199, 'r1.6+1 o3+2 r2.4+.6', 11, N, 1)
        for d in (43, 56.4, 69.6):
            x = c+s*d; g.draai(x, 1236, 4.6, [(0, 1.4), (4, 1.4), (5.4, .4), (8, .8), (9.4, 0), (26, 0), (27, .8), (28.4, 0), (34, 1.6), (37.6, 2.2)], 12, mat=N); [g.draai(x, 1227-4.4*j, 4.8, [(0, .1), (.2, .3), (3.6, .3), (3.8, .1)], 12, mat=BAK) for j in range(4)]
        lijst_80(g, *sorted((c+s*36.6, c+s*81)), 1228, F, 'r4+1.4 r1.4-.6 r3.6 o2-1.6', 16, N, 1)
    V_80(g, (470, 1235.6, 634, F), 22, -8, N)
    V_80(g, (514, 1166, 590, F), -16, 17, LEI); [V_80(g, sorted_81(c+s*36.6, c+s*38.6, 1186, F), -.4, 17, LEI) for s in (-1, 1)]; [g.lijst([(c-r, F), *segment_81(c, r, y, top), (c+r, F)], 'r1.4+1.4 r1.2-.6', -15.4, 0, STAAL) for r, y, top in ((16, 1196, 1190.6), (22, 1191, 1184), (28, 1186, 1177.4))]
    for s in (-1, 1): g.draai(c+s*26, 1227, 1.5, [(0, 0), (26, 0), (27, 1.2), (29, 1.6), (31, .4), (32, .9), (35, -.6)], 4, mat=STAAL); g.lijst(cirkelboog(c+s*26, 1235.4, 7), 'r2.2+1.6', 4, 0, STAAL); [V_80(g, (c+s*26+q*8-1.4, 1234.6, c+s*26+q*8+1.4, F), 5.6, 0, STAAL) for q in (-1, 1)]
    V_80(g, (520, 1214.6, 584, 1218), 2, 6, STAAL); [g.zet(HOUT, 1, round(a, 1), round(b, 1), rond(Point(u, g.H-1212).buffer(2.4, quad_segs=3))) for a, b, u in ((532, 574, 4), (536, 570, 0), (530, 566, -4))]


def fig_6(g):
    A, B, F, c = 70.4, 199, 1242, 134.6; deur = (107, 1133.6, 162.4, F); R = [(70.4-20, 1124, 92.6, 1166), (176.6, 1124, 219, 1166)]; lim = box(A, 1060, B, F); V_80(g, (A, 1079, B, F), 0, 12, WIT, [deur]); vloer_80(g, 66, 204, F)
    [knip_rand(g, box(*v), 'r1.2+1 o1.6-.6 r1.2-1', 0, lim, HOUT) for v in R]
    balken_81(g, (100.2, c, 168), 7, 1068.6, 1079); V_80(g, (A, 1066, B, 1068.8), 22, 0, HOUT); lijst_80(g, A, B, 1070, 1081, 'r1.4+.6 r1.6+1 o3+2 r1.6+.6 h3.4+2', 0, HOUT); lijst_80(g, A, B, 1083.4, 1089.4, 'r1.4+.6 r1.6+.6 o2.4+1.4 r1', 0, HOUT)
    V_80(g, (A, 1088, B, 1113), 1, 0, HOUT); H_ = {(108, 1091.6, 159.6, 1109.4): (116.4, 128.4, 140, 151.6), (62, 1091.6, 98.4, 1109.4): (77.4, 89.2), (171, 1091.6, 207, 1109.4): (180, 191.8)}
    for v, C in H_.items(): vak_80(g, v, 1, 'r1.2+.9 o1.6-1.6 r.6', HOUT, diep=0, knip=lim); [(V_80(g, vorm_81(e, 11, 1095, 1106, 'schuin', 3.2).difference(box(e-2.8, 1097.7, e+2.8, 1103.3)), 2.4, 0, HOUT)) for e in C]
    for x in (103.4, 165.6): V_80(g, (x-3, 1086, x+3, 1113), 4, 0, HOUT); vak_80(g, (x-2, 1091, x+2, 1107), 4, 'r.5+.5 r.6-1', HOUT, diep=0); lijst_80(g, x-3, x+3, 1086, 1090, 'r1.2+.6 r1.4+.6 r1', 4, HOUT, 1)
    lijst_80(g, A, B, 1110.6, 1119, 'r1.6+.6 r1.6+.6 o3+2 r1.6+.6 r1.4', 1, HOUT); V_80(g, (100, 1118, 169.6, 1134), 3, 0, HOUT); vak_80(g, (103, 1120, 167, 1126), 3, 'r.8+.6 r1-1.2', HOUT, diep=0); lijst_80(g, 100, 169.6, 1126, 1134.6, 'r1.6+.8 r1.4-.4 o3+1.6 r1.4+.4', 3, HOUT, 1)
    for x in (103.4, 166): V_80(g, (x-3.6, 1133, x+3.6, F), 3, 0, HOUT); g.pilaster(x-2.6, x+2.6, 1230, 1137, 4, groef=2, diep=.8, mat=HOUT); lijst_80(g, x-3.4, x+3.4, 1229, F, 'r7+1.4 r1.4+.4 o2-1', 4, HOUT, 1)
    P = [vorm_81(e+d, 9.6, 1159.6, 1208.6, 'schuin', 2.2) for e in (119.6, 149.6) for d in (-5.6, 5.6)]; deur_80(g, deur, P, -5, 'r1.2+.9 o1.8-1.9 r.4', vleugels=2, naad=1.8, op=(.6, .7))
    for e in (119.6, 149.6):
        for y in (1146.6, 1222): q = vorm_81(e, 20.4, y-10.2, y+10.2, 'schuin', 4.6); rand_80(g, q, 1.8, -5, 1.8, HOUT); vak_80(g, (e-6.4, y-6.4, e+6.4, y+6.4), -4.9, 'r1.2+1.2 r1-1 o1.4-1.2 r.4', HOUT, diep=6, op=(.6, .6))
    lijst_80(g, 107, 162.4, 1235, F, 'r4.4+1 o1.8-.8', -5, HOUT)
    for a, b, C in ((A, 99.6, (78, 90.2)), (170, B, (179.4, 191.6))):
        q = rij_81(C, 9.4, 1200, 1230.6, 'schuin', 2); V_80(g, (a, 1171, b, F), 1.6, 0, HOUT, q); [vak_80(g, e, 1.6, 'r1.2+.8 o1.6-1.8 r.4', HOUT, diep=0, op=(.6, .6)) for e in q]; lijst_80(g, a, b, 1170, 1174.4, 'r1.4+.8 o2+1.2 r1', 1.6, HOUT); lijst_80(g, a, b, 1181.4, 1185, 'r1.2+.8 o1.6+.8 r.8', 1.6, HOUT); [vak_80(g, (e-4.4, 1174.6, e+4.4, 1181), 1.7, 'r.7+.5 r.8-1', HOUT, diep=0) for e in C]; [ring_80(g, e, 1192.2, 5.6, 'r1.4+1.4 r1-.6 o1.2-1.4 r.4', 1.6, HOUT) for e in C]; lijst_80(g, a, b, 1230.8, F, 'r5.6+1.6 r1.4+.6 o2.4-1.4', 1.6, HOUT)


def fig_7(g):
    A, B, F = 209.6, 297.6, 1241.6; V_80(g, (A, 1079, B, F), 0, 12); vloer_80(g, 205, 302, F); balken_81(g, (226.6, 260.8, 294.2), 6.8, 1068.6, 1079); V_80(g, (A, 1066, B, 1068.8), 22, 0, HOUT); lijst_80(g, A, B, 1070, 1080, 'r1.6+.6 r1.6+1 o3+2 r1.4+.6 h2.4+2', 0, HOUT)
    lijst_80(g, A, B, 1086, 1092.6, 'r1.4+.6 r1.6+.6 o2.4+1.4 r1.2', 0, HOUT); V_80(g, (A, 1092, B, 1101), .8, 0, HOUT); snij_80(g, 'fries7', (A+.4, 1092.2, B-.4, 1099.8), .8, 1.2, 1, HOUT, niveau=.6); lijst_80(g, A, B, 1100, 1104.6, 'r1.4+.6 o2+1 r1.2+.4', .6, HOUT)
    veld = box(A, 1108, 291.4, 1183); V_80(g, box(A, 1105, 294.4, 1186).difference(veld), 1, 0, HOUT)
    h = 4.14; net = unary_union([LineString([(217.9+2*h*i, 1100), (217.9+2*h*i, 1190)]) for i in range(-1, 10)]+[LineString([(200, 1116.4+2*h*i), (300, 1116.4+2*h*i)]) for i in range(-1, 9)]+[LineString([(217.9+2*h*i-s*200, 1116.4-200), (217.9+2*h*i+s*200, 1116.4+200)]) for i in range(-20, 24) for s in (-1, 1)]).buffer(.42, cap_style=2)
    for d in delen(net.intersection(veld)): glad(g, lambda: [plaatje(g, e, .9, .25, BEHANG) for e in stukken_(d, 40)])
    V_80(g, (A, 1186, B, F), 1.6, 0, HOUT); lijst_80(g, A, B, 1185.6, 1192, 'r1.4+.6 r1.4+.4 o2.4+1.6 r1.2+.4', 1.6, HOUT); lijst_80(g, A, B, 1200, 1206, 'r1.4+.6 r1.4+.4 o2+1.2 r1.2', 1.6, HOUT); V_80(g, (A, 1191, B, 1201), 2.4, 0, HOUT, [vorm_81(e, 9.4, 1192, 1200, 'schuin', 1.2).intersection(box(A, 0, B, 9e3)) for e in [208.6+13.6*i for i in range(7)] if e < 296])
    n = 13; w = (B-A)/n; [V_80(g, (A+w*i+.9, 1205, A+w*(i+1)-.9, 1232.6), 3, 0, HOUT) for i in range(n)]; lijst_80(g, A, B, 1230.6, F, 'r5.4+2.6 r1.4+.4 o2.4-1.4', 1.6, HOUT)


def fig_8(g):
    A, B, F, c = 846, 994.4, 1242.4, 920.2; V_80(g, (A, 1073, B, F), 0, 12); vloer_80(g, 841, 1000, F, 22, N); balken_81(g, (844, 881.8, 919.4, 957, 995), 7.4, 1062.4, 1073.6); V_80(g, (840.6, 1060.4, 999.4, 1062.6), 22, 0, HOUT); lijst_80(g, A, B, 1064, 1074.4, 'r1.6+.8 r1.4+.6 o3+2 r1.6+.6 h2.6+2', 0, HOUT)
    # de gemetselde boog op twee penanten
    b0, b1 = segment_81(c, 65.4, 1118, 1088, 42), segment_81(c, 74.2, 1118, 1077.6, 42)
    for i in range(42): V_80(g, Polygon([b0[i], b1[i], b1[i+1], b0[i+1]]).buffer(-.18, join_style=2), 5, 0, BAK if i % 2 else N)
    V_80(g, Polygon([*b0, *b1[::-1]]).buffer(-.3), 4.4, 0, MORTEL); g.lijst(segment_81(c, 60, 1118.4, 1093, 30), 'r1.4+2 r1.4+.6 r2.2+1.6 r1-.6', 0, 0, BAK)
    for s in (-1, 1):
        for j in range(27): y = 1118.4+4.36*j; V_80(g, sorted_81(c+s*65.4, c+s*74.2, y+.18, y+4.18), 5 if j % 2 else 4.8, 0, BAK if j % 2 else N)
        V_80(g, sorted_81(c+s*65.8, c+s*73.8, 1118, 1236), 4.4, 0, MORTEL); V_80(g, sorted_81(c+s*62.4, c+s*65.4, 1118, 1236), 3, 0, BAK); z = Polygon([(c+s*70, 1079.6), (c+s*70, 1108), *[(x, y) for x, y in segment_81(c, 72, 1112, 1076)[::s] if (x-c)*s > 27 and y > 1080.6][::1 if s > 0 else 1][::-1]]).buffer(0); [rand_80(g, d, 1.2, 0, 1, HOUT) for d in delen(z) if d.area > 20]
    lijst_80(g, A, B, 1235.6, F, 'r5+6 o1.8-1', 0, N)
    # het boogveld met planten, het tafereel in zijn rand en de geschilderde blokken
    luik = Polygon([(862, 1119), *segment_81(c, 56, 1118.4, 1091, 24), (978.4, 1119)]); V_80(g, luik, .5, 1, WIT); rand_80(g, luik, 1, .4, .8, BAK); snij_80(g, 'planten8', (864, 1091, 977, 1118.4), .5, .7, 0, BEHANG, luik.buffer(-1.6), niveau=.55)
    lijst_80(g, 857.6, 982.8, 1119.6, 1123.4, 'r1.2+1 r1.2+.6 r1', 0, N); rand_(g, box(857.6, 1123.4, 982.8, 1209), 'r1.2+1 r.8-.4', 0, 1, N); V_80(g, (859.4, 1125.2, 981, 1207.2), .4, 1, WIT, [(864.4, 1130.6, 976, 1200)]); zz = []
    for k in range(20): x = 864+5.9*k; zz += [Polygon([(x, y+3.6*q), (x+2.95, y), (x+5.9, y+3.6*q)]).difference(Polygon([(x+1.6, y+3.8*q), (x+2.95, y+1.6*q), (x+4.3, y+3.8*q)])) for y, q in ((1126.4, 1), (1205.6, -1)) if x+5.9 < 978]
    for k in range(12): y = 1131+5.8*k; zz += [Polygon([(x+3.4*q, y), (x, y+2.9), (x+3.4*q, y+5.8)]).difference(Polygon([(x+3.6*q, y+1.6), (x+1.6*q, y+2.9), (x+3.6*q, y+4.2)])) for x, q in ((860.4, 1), (980, -1))]
    [verf_81(g, d, .4, VERF) for d in zz]; rand_(g, box(864.4, 1130.6, 976, 1200), 'r1+.8 r.8-.4', .4, 1, N); prent_81(g, 'tafereel8', (866.6, 1132.6, 974, 1198), .4, (866, 1132.2, 974.4, 1198.4))
    V_80(g, (857.6, 1209, 982.8, 1236), .4, 0, ZWARTMARMER)
    for y, X in ((1213.6, [862+18.4*i for i in range(8)]), (1222.6, [871+18.4*i for i in range(7)]), (1231.4, [862+18.4*i for i in range(8)])):
        for x in X: v = box(max(858.6, x-7.6), y-3, min(982, x+7.6), y+3); V_80(g, v, 1, 0, WIT); piramide(g, [(x-1.1, y-1.1), (x+1.1, y-1.1), (x+1.1, y+1.1), (x-1.1, y+1.1)], 1, .8, ZWARTMARMER) if v.bounds[0]+1.4 < x < v.bounds[2]-1.4 else None


def fig_9(g):
    A, B, F, c = 87, 279.6, 1498, 184; kruin = [(A, 1303), *[(A+(93*i/10), 1303-8*math.sin(math.pi*i/10)-.2*i) for i in range(1, 10)], (180.4, 1301), (182, 1309.4), (187, 1309.4), (189, 1300), *[(190+(B-190)*i/10, 1300-6*math.sin(math.pi*i/10)) for i in range(1, 10)], (B, 1302)]
    vuur = (163.4, 1455, 206.4, F); V_80(g, [(A, F), *kruin, (B, F)], 0, 12, WIT, [vuur]); vloer_80(g, 82, 284, F, 26)
    for q in (kruin[:12], kruin[14:]): V_80(g, Polygon([*q, *[(x, y-1.6) for x, y in q[::-1]]]).buffer(0), 24, 0, WIT)
    V_80(g, [(178, 1300), (191, 1299), (187.4, 1309.4), (181.6, 1309.4)], 24, 0, N); g.boog(c, 1400, 84, 'r1.6+1.4 r1.4+.8 o2.6+1.6 r1.6+.4 r1.4-1 r1.6+.6', 0, ry=90, mat=N)
    veld = lambda s: Polygon([(c+s*x, y) for x, y in ((20, 1313), (20, 1358), (34, 1358), (34, 1393), (82, 1393))]).union(Polygon(cirkelboog(c, 1400, 82, 180, 0, 88))).intersection(box(*sorted_81(c+s*20, c+s*90, 1300, 1358)).union(box(*sorted_81(c+s*34, c+s*90, 1300, 1393))))
    # de geschilderde getrapte rand, de ranken langs de boog en het bloemwerk op de linkerhelft
    for s in (-1, 1):
        t = [(c+s*x, y) for x, y in ((18, 1357.6), (34, 1357.6), (34, 1393.4), (86, 1393.4))]; verf_81(g, LineString(t).buffer(3.4, cap_style=2, join_style=2).intersection(Polygon(cirkelboog(c, 1400, 84, 180, 0, 90)).union(box(100, 1390, 270, 1400))), 0, VERF); verf_81(g, LineString(t).buffer(1, cap_style=2, join_style=2).intersection(Polygon(cirkelboog(c, 1400, 83, 180, 0, 89)).union(box(100, 1390, 268, 1400))), .5, GOUD)
        z = [(c+s*98, 1303), (c+s*98, 1404)]
    ker = Polygon(cirkelboog(c, 1400, 82, 180, 0, 88)).intersection(box(98, 1310, 163, 1389)); snij_80(g, 'rank9', (98, 1308, 163, 1388), 0, .8, 0, BEHANG, ker.difference(box(146, 1352, 170, 1400)), niveau=.55); zw = box(A, 1305, 180, 1400).difference(Polygon(cirkelboog(c, 1400, 98, 180, 0, 104)).union(box(100, 1390, 300, 1500))); snij_80(g, 'zwik9', (A, 1305, 180, 1398), 0, .8, 0, BEHANG, zw.buffer(-.6), niveau=.55)
    snij_80(g, 'bloem9', (A+1, 1398, 158, 1433.4), 0, .8, 0, BEHANG, box(A+1, 1398.6, 158, 1433.4).difference(Polygon([(152, 1434), (168, 1365), (170, 1434)])).difference(box(100, 1422, 130, 1440)), niveau=.55)
    # de lambrisering met kanteeltjes en het deurtje
    for a, b, C in ((A, 101.4, [94]), (129, 160, [140.6]), (208, B, [226.6, 240.6, 254.6, 268.6])):
        q = [(e-(1.8 if a < 90 else 6 if a > 200 else 6.8), y0, e+(1.8 if a < 90 else 6 if a > 200 else 6.8), y1) for e in C for y0, y1 in ((1443.4, 1451), (1454, 1489.6))]; V_80(g, (a, 1439, b, F), 2, 0, HOUT, q); [vak_80(g, v, 2, 'r1+.7 o1.4-1.6 r.4' if a > 90 else 'r.6+.6 r.5-1', HOUT, diep=0) for v in q]; [V_80(g, (e-1.6, 1459, e+1.6, 1485), 1.9, 0, HOUT) for e in (C if a > 100 else [])]
        lijst_80(g, a, b, 1437, 1442, 'r1.4+.8 o2.2+1.2 r1.4', 2, HOUT); n = max(2, round((b-a)/5)); [V_80(g, (a+(b-a)*(i+.1)/n, 1432.8, a+(b-a)*(i+.68)/n, 1437.6), 4, 0, HOUT) for i in range(n)]; lijst_80(g, a, b, 1489.4, F, 'r5.4+1.6 o3-1.4', 2, HOUT)
    d = (102.6, 1425, 128, F); V_80(g, d, 3, 0, HOUT, [(a, y0, b, y1) for a, b in ((104, 113.6), (116.6, 127)) for y0, y1 in ((1428.4, 1454), (1460.6, 1492))]); [vak_80(g, (a, y0, b, y1), 3, 'r1+.7 o1.6-1.8 r.4', HOUT, diep=0, op=(.6, .6)) for a, b in ((104, 113.6), (116.6, 127)) for y0, y1 in ((1428.4, 1454), (1460.6, 1492))]; lijst_80(g, 101, 129.6, 1422.6, 1427, 'r1.4+.6 o2+1.2 r1', 3, HOUT, 1); [V_80(g, (103, y, 113, y+1.4), 4, 0, STAAL) for y in (1456.6, 1476)]; g.knop(125.4, 1458, 1.4, 'r.4+.8 k1+.8', 3, KOPER)
    # de schouw: een trechter met tegelpatroon, een schijf en een beschilderde schacht
    V_80(g, (168, 1311, 201.6, 1356), 8, 0, N); rand_(g, box(168, 1311, 184.6, 1355), 'r1.4+1 r1-.8', 8, 1, N); rand_(g, box(184.6, 1311, 201.6, 1355), 'r1.4+1 r1-.8', 8, 1, N); snij_80(g, 'schacht9', (170.6, 1314, 181.6, 1353), 8, .9, 1, VERF, niveau=.6); lijst_80(g, 166, 203.6, 1353, 1366, 'r2+.6 r2+.6 r3.6 r2+1 o2+1.4 r1.4+.4', 9, N, 1); lijst_80(g, 167, 202.6, 1308.6, 1314, 'r1.4+.6 o2.4+1.4 r1.6', 8, N, 1)
    H_ = Polygon([(168.6, 1365), (201, 1365), (214, 1433), (153.6, 1433)]); V_80(g, H_, 10, 0, VERF); sch = Point(c, 1436.6)
    for j in range(13):
        for i in range(-6, 7): x, y = c+4.9*i+(2.45 if j % 2 else 0), 1367.4+4.95*j; q = box(x-1.8, y-1.6, x+1.8, y+1.6); H_.buffer(-1.6).contains(q) and q.distance(sch) > 15 and V_80(g, q, 10.8, 0, WIT)
    for s in (-1, 1): V_80(g, LineString([(c+s*16.6, 1365), (c+s*30, 1433)]).buffer(1.2, cap_style=2), 11.4, 0, N)
    V_80(g, [(153, 1432), (214.6, 1432), (214.6, 1440), (206.4, 1456), (163.4, 1456), (153, 1440)], 11, 0, N); ring_80(g, c, 1436.4, 14, 'r1.6+2 r1.4-.8 r1.4+.6 o1.6-2 r.6', 11, N); lijst_80(g, 160, 209.6, 1450.6, 1457, 'r1.6+.8 o3+2 r1.8+.4', 11, N, 1)
    for s in (-1, 1): V_80(g, sorted_81(c+s*22.4, c+s*31, 1440, F), 9, 0, N); g.draai(c+s*26.4, 1491, 2.6, [(0, 1), (2, 1), (3, 0), (30, 0), (31, .8), (33, .2), (38, 1.6), (41, 2)], 10, mat=N); lijst_80(g, *sorted((c+s*21.6, c+s*32)), 1489.6, F, 'r6+1.6 o2.4-1.2', 9, N, 1)
    V_80(g, (161.4, 1453, 208.4, F), -12.4, 14, LEI); [V_80(g, sorted_81(c+s*21.4, c+s*22.6, 1454, F), -.4, 14, LEI) for s in (-1, 1)]


def fig_10(g):
    A, B, F, c = 316, 788.6, 1496, 552.6; D = [((408.4, 1356.6, 490.6, F), 450), ((614, 1356.6, 697, F), 656)]; vuur = Polygon([(540, F), (540, 1487), *[(c+x, y) for x, y in ((-13.6, 1482), (-19, 1474), (-21, 1465), (-18, 1455), (-11, 1447.6), (0, 1444.6), (11, 1447.6), (18, 1455), (21, 1465), (19, 1474), (13.6, 1482))], (565.2, 1487), (565.2, F)]).buffer(0)
    V_80(g, (A, 1318, B, F), 0, 12, WIT, [d for d, _ in D]+[vuur]); vloer_80(g, 310, 794, F, 26)
    # de zoldering in vakken met dubbele balken
    H_ = (368.4, 398, 706.4, 736); lijst_80(g, A, B, 1280, 1285, 'r1.4+1 o2.4+1.4 r1.2', 1, HOUT); balken_81(g, H_, 5.6, 1275, 1318, 22); X = [A, 320.8, 342.4, *[423.6+21.4*i for i in range(13)], 761, 782.6, B]; r_ = [321, 342.4, 365.2, 371.6, 394.8, 401.4, *[424+21.4*i for i in range(13)], 703.2, 709.6, 732.8, 739.2, 761, 782.4]; V_80(g, (A, 1284, B, 1319), 0, 12, HOUT)
    g_ = [A-20, 321, 342.4, 365.2]; vk = [(a, b) for a, b in zip([A-18.4, 321, 342.4], [321, 342.4, 365.2])]+[(371.6, 394.8)]+[(401.4+21.55*i, 401.4+21.55*(i+1)) for i in range(14)]+[(709.6, 732.8), (739.2, 761), (761, 782.6), (782.6, 804)]; [vak_80(g, (a+.6, 1289, b-.6, 1313), .1, 'r1.4+1.2 o2-1.8 r.8', HOUT, diep=9, knip=box(A, 1200, B, F)) for a, b in vk]; lijst_80(g, A, B, 1313.6, 1323, 'r1.6+.8 r1.6+.6 o3.4+2 r2.4+.6', 1, HOUT)
    # het raamwerk van stijlen, met een gesneden fries, rozetten en planken
    S_ = [330, 353.8, 377.4, 401, 425, 449.4, 474, 498.6, 606.8, 631.4, 656, 680, 704.6, 729, 752.6, 776.4]; V_80(g, (A, 1322, B, 1419), 1, 0, HOUT, [d for d, _ in D]); lang = (330, 353.8, 377.4, 401, 498.6, 606.8, 704.6, 729, 752.6, 776.4)
    for a, b in zip([A-1.6, *S_[:8]], [*S_[:8], 531]): i = (a+3, 1323.6, b-3, 1331); snij_80(g, f'fries10{a:.0f}', i, 1, 1, 1, HOUT, niveau=.55)
    for a, b in zip([574, *S_[8:]], [*S_[8:], B+2]): i = (a+3, 1323.6, b-3, 1331); snij_80(g, f'fries10{a:.0f}', i, 1, 1, 1, HOUT, niveau=.55)
    lijst_80(g, A, 500, 1331, 1335, 'r1.4+.8 o1.8+1 r.8', 1, HOUT); lijst_80(g, 605, B, 1331, 1335, 'r1.4+.8 o1.8+1 r.8', 1, HOUT)
    for x in S_:
        w = 2.4; on = 1418 if x in lang else 1351; V_80(g, (x-w, 1322.4, x+w, on), 4, 0, HOUT); g.knop(x, 1333, 1.8, 'r.5+.6 k1+.6', 4, HOUT); on > 1400 and (V_80(g, (x-1.4, 1356, x+1.4, 1404), 5, 0, HOUT), V_80(g, [(x-2.6, 1406), (x, 1403), (x+2.6, 1406), (x+2.6, 1418), (x-2.6, 1418)], 5.6, 0, HOUT))
    for x in (342, 365.6, 389.2, 717, 740.6, 764.4): ring_80(g, x, 1343.6, 7.6, 'r1.6+1.6 r1.2-.6 o1.8-1.6 r.8', 1, HOUT)
    V_80(g, Point(A+3, 1343.6).buffer(7.6).intersection(box(A, 0, B, 9e3)), 1.8, 0, HOUT); V_80(g, Point(B-1, 1343.6).buffer(7.6).intersection(box(A, 0, B, 9e3)), 1.8, 0, HOUT)
    [vak_80(g, v, 1.1, 'r1+.7 o1.4-1.2 r.6', HOUT, diep=0) for v in [(a+3.4, 1336, b-3.4, 1349.6) for a, b in ((401, 425), (425, 449.4), (449.4, 474), (474, 498.6), (501, 531), (575, 605), (606.8, 631.4), (631.4, 656), (656, 680), (680, 704.6))]]
    for a, b in ((A, 404), (702, B)):
        lijst_80(g, a, b, 1354, 1358, 'r1.2+.6 o1.8+1 r1', 1, HOUT); W = [x for x in S_ if a < x < b]; V_80(g, (a, 1411, b, F), 0, 1, WIT)
        for p, q in zip([a-8 if a < 400 else a, *W], [*W, b+8]): m = (p+q)/2; q-p > 18 and [V_80(g, v.intersection(box(a, 0, b, 9e3)), 2, 0, HOUT) for v in (box(p+3.2, 1358, m-.5, 1411), box(m+.5, 1358, q-3.2, 1411)) if v.intersects(box(a, 0, b, 9e3))]
        lijst_80(g, a, b, 1409.6, 1420.6, 'r1.4+.6 r1.6+.8 r1.4-.4 r2.4+1 o2.8+1.6 r1.4', 0, HOUT); ruit_81(g, (a, 1420.6, b, 1469.8), 5.82, 5.85, 327 if a < 400 else 735, 1435.9, .42); lijst_80(g, a, b, 1469.6, 1472, 'r1+.6 r1+.4', 0, WIT); lijst_80(g, a, b, 1479, F, 'r5+2.4 r1.6-.4 r5-.4 r1.4+.8 o2.4-1.4', 0, HOUT); m = 354 if a < 400 else 753; V_80(g, (m-2.6, 1483, m+2.6, F), 3.6, 0, HOUT)
    # de dubbele deuren
    for d, m in D:
        lijst_80(g, d[0]-6, d[2]+6, 1349, 1355, 'r1.4+.8 o2.6+1.6 r1.6+.6', 1.6, HOUT, 1); g.omlijst(d, 'r1.6+1 r1.4+.6 o1.8+.8', 0, 0, HOUT); X = [m+e for e in (-30.4, -12.6, 12.6, 30.4)]; P = [vorm_81(x, 15.8, y0, y1, 'schuin', 3.2) for y0, y1 in ((1360, 1412.4), (1434, 1488)) for x in X]; deur_80(g, d, P, -5, 'r1.6+1.1 r1-.6 o2-2 r.6', vleugels=2, naad=1.6, op=(1, .9))
        for x in X: ring_80(g, x, 1423.2, 8.8, 'r1.6+1.6 r1.2-.6 o1.2-1 r.6', -5, HOUT); g.samen(lambda: [bloemblad(g, x, 1423.2, 5.4, 2.6, 45*i, 1, -4.8, .6, HOUT) for i in range(8)]); g.knop(x, 1423.2, 1.6, 'r.4+.8 k1+.6', -4.4, HOUT)
        lijst_80(g, d[0], d[2], 1489, F, 'r5+1 r1.2-.6', -5, HOUT)
    for x in (401, 498.6, 606.8, 704.6): g.draai(x, F, 2.8, [(0, 1.2), (12, 1.2), (13.4, 0), (16, .6), (18, .2), (32, -.4), (36, 1), (41, 1.4), (43, .2), (46, 1), (52, .4), (76, -.4), (90, .4)], 4, mat=HOUT); V_80(g, (x-2.6, 1405, x+2.6, F), 1, 0, HOUT)
    # de schouw met een schubbenlijst en een trechter van tegels
    V_80(g, (502, 1352, 604, F), 3, 0, BAK, [vuur, box(525, 1441, 580.6, F)]); V_80(g, (511, 1352, 594.4, 1444), 3.8, 0, N); ro = [506.4+9.6*i for i in range(3)]+[579.8+9.6*i for i in range(3)]; [g.knop(x, 1358.4, 4, 'r.3+.4 k3.4+1.6', 3.8, N) for x in ro if 512 < x < 594]; [g.knop(x, 1358.4+9.63*j, 4, 'r.3+.4 k3.4+1.6', 3, N) for x in (506.4, 599) for j in range(14)]; [V_80(g, v, 4.2, 0, BAK) for v in [(511, y-.3, 594.4, y+.3) for y in (1363.4, 1373, 1382.6, 1392.2, 1401.8)]+[(x-.3, 1363.7, x+.3, 1411) for x in (520.4, 530, 575.4, 585)]]
    V_80(g, (501, 1488, 604.4, F), 8, 0, N, [vuur]); H_ = Polygon([(535, 1361), (570, 1361), (588.4, 1411), (516.8, 1411)]); V_80(g, H_, 11, 0, BL)
    for j in range(5):
        for i in range(-4, 5):
            x, y = c+9.4*i, 1368+9.5*j; q = box(x-3.3, y-3.3, x+3.3, y+3.3).intersection(H_.buffer(-1.6, join_style=2)); q.area > 7 and V_80(g, q, 11.7, 0, WI); q.area > 40 and V_80(g, Point(x, y).buffer(1.8, quad_segs=6).difference(Point(x, y).buffer(1, quad_segs=5)), 12.2, 0, BL)
    for s in (-1, 1): V_80(g, LineString([(c+s*17.6, 1361), (c+s*35.4, 1411)]).buffer(1.4, cap_style=2), 12.6, 0, N); g.draai(c+s*16, 1362, 2.4, [(0, 1.2), (2.4, 1.2), (4, 0), (8, .4), (20, 0), (22, 1), (24, .2), (28, 1.8), (32, 2.2)], 9, mat=N)
    V_80(g, (534, 1322, 571.6, 1362), 8, 0, N); vak_80(g, (541, 1333.6, 564.4, 1355), 8.1, 'r1.2+1 r1-1.6', N, diep=0); [rand_80(g, unary_union([Point(x+a, 1344.4+b).buffer(3.4) for a, b in ((0, -5), (0, 5), (-1.6, 0), (1.6, 0))]), .8, 7.4, 1.2, N) for x in (547, 558.6)]; lijst_80(g, 529, 576, 1318.4, 1331, 'r1.6+.8 r2.4-.2 r1.6+.8 o3+2 r2+.6 r1.6+.4', 8.6, N, 1); lijst_80(g, 533, 572, 1356, 1362.4, 'r1.4+.8 o2.4+1.4 r1.6+.4', 9, N, 1)
    lijst_80(g, 513, 592, 1409.6, 1416.6, 'r1.4+1 o3+1.8 r1.6+.6', 11, N, 1); V_80(g, (513, 1416, 592, 1430), 11, 0, VERF); [g.knop(518.2+8.6*i, 1422, 3.8, 'r.3+.4 k3.2+1.6', 11, N) for i in range(9)]; lijst_80(g, 513, 592, 1427.6, 1444, 'r2+.6 r2.6-.4 r1.4+.8 o3+2 r2+.6 r3-.4 r1.6+.8', 9.4, N, 1); [bol(g, 533+4.6*i, 1438.6, 1, 1, hoog=.8, uit=12, mat=N) for i in range(9)]
    V_80(g, (512, 1443, 593, 1489), 5, 0, N, [vuur]); [rand_80(g, Polygon([(c+s*x, y) for x, y in ((21, 1446), (9, 1446), (18, 1450), (21, 1454))]), .8, 5, .8, N) for s in (-1, 1)]; rr = [(x, y) for x, y in list(vuur.exterior.coords)[:-1] if y < 1480]; rr = sorted(rr, key=lambda e: math.atan2(e[1]-1470, e[0]-c)); g.lijst(rr, 'r1.4+1.4 r1.4+.4 r1-1', 5, 0, N)
    for s in (-1, 1): x = c+s*29.6; V_80(g, (x-6, 1475, x+6, 1489), 8, 0, N); g.draai(x, 1482, 4, [(0, 1.8), (2.4, 1.8), (4, .6), (7, 1.2), (8.6, 0), (20, 0), (21.4, 1), (23, .2), (32, 2), (38.6, 2.8)], 8, mat=N); lijst_80(g, x-7, x+7, 1480, 1489.6, 'r5+1.2 r1.4+.4 o2-1', 9, N, 1)
    V_80(g, (524, 1440, 582, F), -12.4, 14, LEI); V_80(g, Polygon([(526, 1441), (579.4, 1441), (579.4, F), (526, F)]).difference(vuur), -.4, 14, LEI)


def fig_11(g):
    A, B, F, c = 796, 1046.6, 1499, 901.6; nis = Polygon([(828.4, F), (828.4, 1357), *segment_81(c, 73.2, 1357, 1337)[1:-1], (974.8, 1357), (974.8, F)]); V_80(g, (A, 1266, B, F), 0, 14, WIT, [nis]); vloer_80(g, 790, 1052, F, 26); V_80(g, (826, 1330, 978, F), -20, 21, HOUT); [V_80(g, sorted_81(x, x+k*1.6, 1355, F), -.4, 21, HOUT) for x, k in ((828.4, -1), (974.8, 1))]
    # de zoldering: twee moerbinten op karbelen, kinderbinten en lijstwerk
    lijst_80(g, A, B, 1265, 1280, 'r1.6+2 r1.6+1 o3+3 r2+1 r2+1 r2+1 r1.6+.6', 0, HOUT); V_80(g, (A, 1279, B, 1292), 1, 0, HOUT); [V_80(g, (x-3.4, 1280.6, x+3.4, 1290), 15, 0, HOUT) for x in [821.4+10.4*i for i in range(16)]+[1007.4+10.4*i for i in range(4)]]; lijst_80(g, A, B, 1289.6, 1294, 'r1.4+.8 o2+1 r1', 1, HOUT)
    for x in (808.6, 993.4): V_80(g, (x-7.6, 1274.6, x+7.6, 1292), 24, 0, HOUT); V_80(g, (x-9.6, 1265, x+9.6, 1275), 24, 0, HOUT); g.consool(x-5.6, x+5.6, 1291.6, 1334, 17, 5, 0, HOUT); V_80(g, (x-6.4, 1291, x+6.4, 1336), 2.6, 0, HOUT); [V_80(g, (x+d-.8, 1296, x+d+.8, 1330), 3.6, 0, HOUT) for d in (-4.4, 4.4)]; lijst_80(g, x-8.6, x+8.6, 1332.6, 1350, 'r1.6+.6 r2.4-.2 r1.6+.8 r4 r1.6+.6 o4+2.4 r2+.4', 1, N, 1)
    for a, b in ((820, 892), (908.6, 981), (1005, 1040)): q = [(a, 1304.6), (a+1, 1299), (a+5, 1294.4), (b-5, 1294.4), (b-1, 1299), (b, 1304.6)]; V_80(g, q, 3, 0, HOUT); a > 900 and rand_80(g, q, 1.4, 3, 1, HOUT)
    snij_80(g, 'lijst11', (823, 1295, 890, 1303.6), 3, 1.2, 1, HOUT, Polygon([(822, 1304), (825, 1295), (887, 1295), (890, 1304)]), niveau=.6); lijst_80(g, 818, 984, 1303.6, 1308.6, 'r1.4+.6 o2+1.2 r1.4', 0, HOUT); g.consool(893.6, 906.6, 1293, 1312, 9, 4, 0, N)
    # de rijke boog van vormsteen
    rg = (('r1.6+3 r1.4-.6 o2+1 r1.4+.4', 74.6, 1356, 1336, HOUT), ('r1.6+4.6 r5-.6 r1.6+.8', 80.4, 1354, 1330, BAK), ('r1.6+6 r6-.8 r1.6+.8', 82.4, 1346, 1320, N), ('r1.6+7.6 r1.2+.6 r1-.6', 82.4, 1336, 1311, BAK))
    ban = lambda a, b: Polygon([*segment_81(c, *a), *segment_81(c, *b)[::-1]]); V_80(g, ban((74, 1356.6, 1336.6), (82.6, 1341, 1311)).buffer(0), 2.6, 0, BAK)
    for L, r, y, t, m in rg: g.lijst(segment_81(c, r, y, t), L, 0, 0, m)
    for r, y, t, n, w, U_, m in ((75.6, 1354, 1333.6, 44, 2.4, 5, N), (81.4, 1341.4, 1317.4, 11, 7, 10.4, WI)):
        e = LineString(segment_81(c, r, y, t, 40))
        for i in range(n): p, q = e.interpolate((i+.2)/n, normalized=True), e.interpolate((i+.8)/n, normalized=True) if n > 20 else e.interpolate((i+.55)/n, normalized=True); V_80(g, LineString([p, q]).buffer(w/3.2, cap_style=2), U_, 0, m)
    # de pijlers in staande tand
    for s, x0, x1 in ((1, 803, 828.4), (-1, 974.8, 1000)):
        V_80(g, (x0, 1358, x1, 1428), 2, 0, BAK); w = (x1-x0)/6
        for j in range(11): [V_80(g, (x0+w*i+.4, 1361+6*j+.4, x0+w*(i+1)-.4, 1361+6*j+3.6), 3, 0, WI if (i+j) % 2 else BAK) for i in range(6)]
        lijst_80(g, x0-1, x1+1, 1348, 1360, 'r1.6+.8 r2-.2 r1.6+.8 o3.4+2 r2+.6 r1.4', 2, N, 1)
    # in de nis: vaatwerk op een plank, boogtracering, panelen en een rustbank
    u = -20; lijst_80(g, 828.6, 974.6, 1360, 1364, 'r1.4+4 o1.6+1.4 r1', u, HOUT)
    for x, h, r, v in ((847, 11, 3.4, 1), (858.4, 9, 4, 0), (872.8, 17, 5, 0), (884.6, 15.6, 3.2, 0), (899, 18, 5.4, 0), (919, 12.6, 5.6, 1), (937.4, 11, 5.6, 1), (950, 9, 3.4, 0)): vaas_80(g, x, 1360.4, h, r, u+4, [KOPER, BL, WI, BRONS][round(x) % 4], v)
    K_ = [849.4, 882.6, 916.6, 950.4]; vk = [828.6, *K_, 974.6]; z = box(828.8, 1363.6, 974.4, 1372.4).difference(unary_union([Polygon([(a+3, 1371), *segment_81((a+b)/2, (b-a)/2-3, 1371, 1364.8, 8), (b-3, 1371)]) for a, b in zip(vk, vk[1:])])); V_80(g, z, u+3, -u, HOUT); lijst_80(g, 828.6, 974.6, 1370.6, 1375.4, 'r1.4+.8 o2.4+1.6 r1', u+1, HOUT)
    X = [839, 860, 873.4, 893, 906.4, 927, 940.4, 961.6]
    for x in X: q = vorm_81(x, 11.6, 1376.6, 1426, 'spits', 5); rand_80(g, q, 1.6, u, 2.4, HOUT); vak_80(g, (x-3, 1384, x+3, 1422), u+.1, 'r.8+.8 r.8-1', HOUT, diep=-u)
    for x in K_: g.draai(x, 1427, 1.8, [(0, .8), (2, .8), (3, 0), (46, 0), (47, .7), (48, .1), (52, 1.2), (54, 1.4)], u+3, mat=HOUT)
    lijst_80(g, 828.6, 974.6, 1425, 1437, 'r1.6+1 r2+.6 r1.6-.4 r2.4+1 o3+2 r1.6+.4', u, HOUT); kus = box(840, 1437, 963, 1466); K = Klei((839, 1436, 964, 1467), .6); K.vorm(kus, 4, 3, 1); [K.groef([(a, 1437+(0 if s > 0 else 29)), (a+32, 1437+(29 if s > 0 else 0))], 1.4, 1.6, spits=0) for a in range(800, 970, 16) for s in (1, -1)]; K.klaar(g, u, DOEK, .5); [bol(g, 848+16*i, 1451.4, 1, 1, hoog=1, uit=u+3, mat=GOUD) for i in range(8)]
    V_80(g, (838, 1466, 965, 1474), u+17, -u, DOEK); lijst_80(g, 834, 968.6, 1473, 1481, 'r1.6+1 r3.4 o2+1.2 r1.6+.4', u+17, HOUT, 1, 1); [(g.knop(x, 1466, 8.6, 'r1.6+1.2 r1.4-.8 k4+1.4', u+17, HOUT), V_80(g, Point(x, 1466).buffer(8, quad_segs=20), u+17, -u, DOEK)) for x in (846, 957)]
    V_80(g, (834, 1480, 968.6, 1489), u+12, -u, HOUT, [Polygon([(x-7.6, 1487.6), *segment_81(x, 7.6, 1486, 1481.8, 8), (x+7.6, 1487.6)]) for x in (866, 883.6, 901.4, 919, 936.6)]); V_80(g, (835, 1480, 968, 1489), u+8, -u, HOUT); V_80(g, (828.6, 1488.4, 974.6, F), u+20, -u, N); lijst_80(g, 828.6, 974.6, 1487, 1491, 'r1.4+.8 o1.6+1 r1', u+19, N)
    # de lambrisering links en rechts en het geschilderde wandvak
    for a, b, C in ((A, 829.4, [806, 821.4]), (973.8, B, [980.6, 996.2, 1011.8, 1027.4, 1041.6])):
        q = [vorm_81(e, 11, 1452, 1487, 'schuin', 2.4).intersection(box(a, 0, b, 9e3)) for e in C]; V_80(g, (a, 1428, b, F), 2, 0, HOUT, q); [vak_80(g, e, 2, 'r1.2+.9 o1.8-1.8 r.4', HOUT, diep=0, op=(.7, .7)) for e in q if e.bounds[2]-e.bounds[0] > 10.9]; [V_80(g, e, .8, 0, HOUT) for e in q if e.bounds[2]-e.bounds[0] <= 10.9]; [ring_80(g, e, 1444.6, 6.8, 'r1.6+1.6 r1.2-.6 o1.6-1.6 r.6', 2, HOUT) for e in C if e+6.8 < b]; lijst_80(g, a, b, 1424.6, 1437.4, 'r1.6+.8 r2+.6 r1.6-.4 r2.6+1 o3+2 r1.6+.4', 2, HOUT); lijst_80(g, a, b, 1487.6, F, 'r7+2 r1.6+.4 o2.4-1.4', 2, HOUT)
    V_80(g, Point(1041.6, 1444.6).buffer(6.8).intersection(box(0, 0, B, 9e3)), 3, 0, HOUT); rand_(g, box(1003.6, 1307, 1041, 1332.6), 'r1.4+1 o2-.4 r1-.6', 0, 1, WIT); lijst_80(g, 1001, B, 1334.6, 1349.4, 'r1.6+.6 r2-.2 r1.6+.8 r4 o3+2 r2+.6 r1', 0, N); V_80(g, (1001, 1349, B, 1360.6), .6, 0, VERF); snij_80(g, 'fries11', (1002, 1350, B-.6, 1360), .6, .8, 1, GOUD, niveau=.55); lijst_80(g, 1001, B, 1360, 1364, 'r1.4+.8 o1.8+.8 r.8', 0, N); knip_rand(g, box(1002, 1366, 1090, 1427), 'r1.4+1 o2-.4 r1-.6', 0, box(0, 0, B, 9e3), WIT)


# ---- De geschilderde patronen: blokwerk, kantelen, friezen en randen ----
def paneel_81(g, v, mat=WIT):
    """Een los stuk bepleisterde muur waarop het patroon is geschilderd."""
    V_80(g, v, 0, 8, mat); return g.vorm(v)


def banden_81(*Y, x0, x1): return unary_union([box(x0, a, x1, b) for a, b in Y])


def waaier_81(x, y, r, s=1, half=0):
    """Een schulpje in de hoek van een blok: banen om het punt (x, y)."""
    d = Point(x, y); q = unary_union([d.buffer(r, quad_segs=8).difference(d.buffer(r*.88, quad_segs=8)), d.buffer(r*.64, quad_segs=8).difference(d.buffer(r*.42, quad_segs=8)), *[Point(x+s*r*.8*math.cos(t), y-r*.8*math.sin(t)).buffer(r*.13) for t in (math.pi/2*(i+.5)/4*(2 if half else 1) for i in range(8 if half else 4))]]); return q.intersection(box(x-r-1 if half or s < 0 else x, y-r-1, x+r+1 if half or s > 0 else x, y))


def bloem_81(x, y, r, n=5):
    d = Point(x, y); return unary_union([d.buffer(r).difference(d.buffer(r*.86)), d.buffer(r*.42).difference(d.buffer(r*.22)), *[Point(x+r*.62*math.sin(t), y-r*.62*math.cos(t)).buffer(r*.24).difference(Point(x+r*.62*math.sin(t), y-r*.62*math.cos(t)).buffer(r*.1)) for t in (2*math.pi*i/n for i in range(n))]])


def kleur_81(g, *lagen, U=0): [verf_81(g, q, U, m) for m, q in lagen]


def fig_a(g):
    v = paneel_81(g, (61, 510, 159, 655)); K_ = [(64, 101), (119, 156)]; kleur_81(g, (VERF, unary_union([box(a, y0, b, y1) for a, b in K_ for y0, y1 in ((510.4, 515.6), (518, 527.6), (531.4, 533))]+[box(61.4, 510.4, 64, 583), box(156, 510.4, 158.6, 583), box(100, 510.4, 101.4, 583), box(118.8, 510.4, 120.2, 583), box(101.4, 559, 118.8, 565), box(101.4, 581.4, 118.8, 583)])), (GRIJSMARMER, box(102, 566, 118.2, 576.4)))
    for x in (82.6, 138.4): kleur_81(g, (BL, unary_union([box(x-7.6, 544.6, x-4.6, 583), box(x-7.6, 544.6, x+7.6, 546.6)]+[box(x-3.4+2.4*i, 547, x-2+2.4*i, 582.6) for i in range(5)])))
    kleur_81(g, (VERF, banden_81((595.4, 598.2), (605, 606.2), (607.6, 612.6), (649.6, 654.6), x0=61.4, x1=158.6)), (VERF, box(61.4, 615, 158.6, 630).difference(unary_union([Polygon(boogweg_80(70.6+16.36*i, 4.6, 621.4, 640)) for i in range(6)]))), (BL, unary_union([box(74.8+16.36*i, 631, 83+16.36*i, 647.4).difference(box(75.8+16.36*i, 632, 82+16.36*i, 646.4)) for i in range(-1, 6)]).intersection(v)))


def blok_81(g, v, Y, V, b, bv=None, mat=VERF, rand=1.2):
    """Een veld blokwerk met een smalle rand; Y zijn de liggende voegen, V de staande per laag."""
    x0, y0, x1, y1 = v; q = [box(x0, y-b/2, x1, y+b/2) for y in Y]; H_ = [y0, *Y, y1] if Y[0] > y0+6 else [*Y, y1] if Y[-1] < y1-6 else Y; w = bv or b
    for (a, e), X in zip(zip(H_, H_[1:]), V): q += [box(x-w/2, a, x+w/2, e) for x in X]
    q.append(box(*v).difference(box(*v).buffer(-rand, join_style=2))); return unary_union(q).intersection(box(*v))


def fig_b(g):
    v = (169.6, 510, 259.6, 605.4); paneel_81(g, v); q = blok_81(g, v, (542, 573), ((184.6, 244.6), (215,), (185, 245)), 2, 5); s = unary_union([box(x-.8, a, x+.8, b) for x, a, b in ((184.6, 512, 541), (244.6, 512, 541), (215, 543, 572), (185, 574, 604), (245, 574, 604))]); kleur_81(g, (VERF, q.difference(s.buffer(.5, join_style=2))), (GOUD, s))


def fig_c(g):
    v = (171, 635, 260, 730); paneel_81(g, v); kleur_81(g, (VERF, blok_81(g, v, (637.4, 667.4, 697.4, 727.6), ((182.6, 247.6), (215.6,), (183, 248)), 4.8)), (BL, unary_union([waaier_81(x, y, 9.6) for x, y in ((185.2, 664.8), (250.2, 664.8), (218.2, 694.8), (185.6, 725), (250.6, 725))]).intersection(box(*v).buffer(-1.4))))


def fig_d(g):
    v = (63.4, 704, 160, 853); paneel_81(g, v); y_ = banden_81((704.4, 706.4), (708, 709.6), (724, 726), (728, 730), x0=63.6, x1=159.8); R = [box(a, b, c, d).difference(box(a+1.6, b+1.6, c-1.6, d-1.6)) for a, b, c, d in ((55, 732, 109.4, 769), (115.4, 732, 170, 769), (67, 771.4, 156.6, 809), (55, 811.6, 109.4, 849), (115.4, 811.6, 170, 849), (110.8, 732, 113.6, 769), (110.8, 811.6, 113.6, 849), (62, 771, 64.6, 809), (158.8, 771, 162, 809))]
    kleur_81(g, (VERF, unary_union([y_, *R, box(63.6, 851, 159.8, 852.8), box(*v).difference(box(*v).buffer(-1, join_style=2))]).intersection(box(*v)))); snij_80(g, 'sterren', (65, 710.4, 159, 723.4), 0, .7, 0, BL, niveau=.5, dik=.05)
    for i, w in enumerate(((65, 734.4, 91, 767), (133, 734.4, 159, 767), (70, 774, 154, 807), (65, 814, 95, 847), (133, 814, 159, 847))): snij_80(g, f'takken{i}', w, 0, .7, 0, BEHANG, niveau=.5, dik=.05)


def fig_e(g):
    v = (171, 758.6, 260.4, 853); paneel_81(g, v); kleur_81(g, (VERF, blok_81(g, v, (761, 791.6, 821.4, 850.6), ((183, 248), (215.8,), (183, 248)), 4.8)), (BL, unary_union([bloem_81(x, y, 8.4) for x, y in ((215.8, 776.4), (183.4, 806.6), (248, 806.6), (215.8, 836))])))


def fig_f(g):
    v = (844.4, 507.6, 934, 593.4); paneel_81(g, v); kleur_81(g, (VERF, blok_81(g, v, (536, 564.4), ((866.6, 915.2), (891,), (866.4, 915.2)), 2.2, rand=.8)), (BL, unary_union([waaier_81(x-1.1, y, 13.4, -1) for x, y in ((866.6, 534.8), (915.2, 534.8), (891, 563.2), (866.4, 592.6), (915.2, 592.6))])))


def fig_g(g):
    v = (945, 507, 1042.4, 656.6); paneel_81(g, v); kleur_81(g, (VERF, unary_union([banden_81((528, 529.4), (531, 533.4), (566.6, 569), (571.4, 573.8), (607.8, 610), (613, 615.4), (649, 651.4), (653.6, 656.4), x0=945.2, x1=1042.2), *[box(x, a, x+1, b) for x, a, b in ((954.6, 533, 567), (1032, 533, 567), (988.4, 573, 608), (998.6, 573, 608), (954.4, 615, 650), (1031.4, 615, 650), (945.2, 507, 656), (1041.2, 507, 656))]])))
    snij_80(g, 'kop', (946.4, 508, 1041, 527.6), 0, .7, 0, BL, niveau=.5, dik=.05)
    for i, w in enumerate(((946.6, 534, 954, 566), (1033.4, 534, 1040.6, 566), (989.6, 574.4, 998.2, 607.4), (946.6, 616, 954, 648.6), (1032.8, 616, 1040.6, 648.6))): snij_80(g, f'band{i}', w, 0, .7, 0, BL, niveau=.5, dik=.05)
    for i, w in enumerate(((957, 535, 1030, 566), (946.6, 575, 987, 607), (1000, 575, 1040.8, 607), (957, 617, 1030, 648.6))): snij_80(g, f'bloem{i}', w, 0, .7, 0, BEHANG, niveau=.5, dik=.05)


def fig_h(g):
    v = (843.6, 638, 933, 725); paneel_81(g, v); kleur_81(g, (VERF, blok_81(g, v, (666, 695.2), ((890,), (864.8, 914.6), (889.6,)), 2.2, rand=.8).difference(unary_union([Point(*p).buffer(7) for p in ((890, 666), (864.8, 695.2), (914, 695.2))]+[Point(889.6, 725).buffer(7.4)]))), (BL, unary_union([bloem_81(x, y, 7.2, 8) for x, y in ((890, 666), (864.8, 695.2), (914, 695.2))]+[waaier_81(889.6, 724.4, 7.6, 1, 1)])))


def fig_i(g):
    v = paneel_81(g, (943.4, 708, 1042.4, 854)); K_ = [(946, 982), (1002, 1040)]; q = [box(943.6, 708.2, 946, 788), box(1040, 708.2, 1042.2, 788), box(981, 708.2, 983.6, 787), box(1000.6, 708.2, 1003, 787), box(983.6, 747.4, 1000.6, 748.6), box(983.6, 784.6, 1000.6, 787)]
    for a, b in K_: q += [box(a, 708.2, b, 714.4), box(a, 727, b, 733), box(a, 737, b, 738), box(a, 740.6, b, 747)]; q += [Polygon([(x, 732.8), (x+4.4, 732.8), (x+2.2, 737.2)]) for x in [a+(b-a)*i/8 for i in range(8)]]
    q += [box(983.6, 756, 1000.6, 773), *[Polygon([(983.8+4.2*i, 772.8), (988+4.2*i, 772.8), (985.9+4.2*i, 777)]) for i in range(4)], banden_81((793, 794.6), (796, 804), x0=943.6, x1=1042.2)]; kleur_81(g, (VERF, unary_union(q).intersection(v)), (GRIJSMARMER, unary_union([box(a, 717, b, 726.4) for a, b in K_]+[box(983.8, 750.6, 1000.4, 754.4), box(943.6, 807, 1042.2, 811.6)])))
    kruis = lambda x: unary_union([box(x-1.6, 754, x+1.6, 782.4), box(x-10, 762.4, x+10, 765.6), *[Point(a, b).buffer(3.4) for a, b in ((x, 754.4), (x, 782.4), (x-10, 764), (x+10, 764))]]); koord = unary_union([Polygon([(x, 813.4), (x+7.6, 813.4), (x+14.6, 822.4), (x+7, 822.4)]) for x in [930+12.8*i for i in range(9)]]).intersection(v)
    tin = unary_union([box(943.6, 832.6, 1042.2, 834), *[box(x-7.4, 837, x+7.4, 843) for x in (947.8, 977, 1006.6, 1036.4)], *[box(x-7.4, 844.4, x+7.4, 853.8).difference(box(x-6.2, 845.6, x+6.2, 854)) for x in (947.8, 977, 1006.6, 1036.4)]]).intersection(v); kleur_81(g, (BL, unary_union([kruis(963), kruis(1020.6), tin])), (VERF, koord))


def fig_k(g):
    v = (843, 768, 933, 853.6); paneel_81(g, v); snij_80(g, 'lelies', (843.4, 768.4, 932.6, 853.2), 0, .7, 0, VERF, niveau=.5, dik=.05)


def fig_l(g):
    v = (96, 886.6, 271, 952.6); paneel_81(g, v); m = unary_union([box(96.4, 891.4, 270.6, 892.8)]+[LineString([(x, 892), (x, 896.6), (x+3.6, 896.6), (x+3.6, 892)]).buffer(.6, cap_style=2, join_style=2) for x in [102+9.12*i for i in range(19)]]); kleur_81(g, (VERF, unary_union([banden_81((886.8, 888.2), (889.2, 890.2), (899, 900.4), (901.4, 904), (940, 942.4), (943.6, 945), (948, 952.4), x0=96.2, x1=270.8), m])))
    A_ = box(*v)
    for i in range(-1, 4):
        x = 96+54.6*i
        for a, b, kl in ((((x+0, 909), (x+13.4, 909), (x+40.6, 936), (x+27, 936)), 0, BL), (((x+27.6+10.4, 927.4), (x+54.6+2.4, 909), (x+54.6+13.4+0, 909), (x+40.6, 936)), 1, GOUD)):
            q = Polygon(a).buffer(0).intersection(A_)
            if q.is_empty: continue
            kleur_81(g, (kl, q)); [verf_81(g, d, .5, VERF) for d in [q.difference(q.buffer(-.8, join_style=2))]]


def fig_m(g):
    v = (96, 976.6, 271, 1042.4); paneel_81(g, v); kleur_81(g, (VERF, banden_81((976.8, 978), (980.2, 982), (984, 986), (1021.6, 1023), (1024.6, 1025.8), (1027.2, 1028.4), (1036.4, 1037.6), (1039, 1042.2), x0=96.2, x1=270.8))); A_ = box(96, 980, 271, 1040); d = (5.6, -6.6)
    kleur_81(g, (VERF, unary_union([LineString(cirkelboog(103+10.45*i, 1030, 5.2, 180, 360, None, 6)).buffer(.6) for i in range(-1, 18)]).intersection(A_)))
    for i in range(-1, 4):
        x = 101+50.6*i; band = [(x, 1018.6), (x, 994.6), (x+40, 994.6), (x+40, 1006.6), (x+14, 1006.6), (x+14, 1018.6), (x+50.6, 1018.6)]
        L = LineString(band); voor = L.buffer(1.4, cap_style=2, join_style=2); zij = unary_union([Polygon([p, q, (q[0]+d[0], q[1]+d[1]), (p[0]+d[0], p[1]+d[1])]).buffer(0) for p, q in zip(band, band[1:])]); kleur_81(g, (BL, zij.difference(voor).intersection(A_))); [verf_81(g, e, .5, GOUD) for e in [voor.intersection(A_)]]


def fries_81(g, naam, v, grond):
    """Een geschilderd fries: lichte ranken op een donkere grond."""
    paneel_81(g, v, grond); snij_80(g, naam, (v[0]+.6, v[1]+.6, v[2]-.6, v[3]-.6), 0, .9, 1, WIT, niveau=.55, dik=.1)


def fig_n(g): fries_81(g, 'n', (854.4, 887.4, 985.4, 929.4), VERF)
def fig_o(g): fries_81(g, 'o', (854.4, 943.4, 985.4, 986.4), BL)
def fig_p(g): fries_81(g, 'p', (854.4, 1000, 985.4, 1043.4), BEHANG)


@blad(B_81, 'Wandverdeelingen', (-26, 8), 1582)
def _(b, H):
    g = Gevel(b, H, B_81)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_a, fig_b, fig_c, fig_d, fig_e, fig_f, fig_g, fig_h, fig_i, fig_k, fig_l, fig_m, fig_n, fig_o, fig_p): f(g)
