"""Deel I, plaat 39: keldervensters met tralies en doorsneden."""
from i_09_renaissance import *
from loof import *
from i_04_vensters import klos, scheef, afdak
from i_05_consolen import opschuiven, eierlijst


# ---- Muren van glad blokwerk ----
def rijen_van(vak, *rijen_):
    """Voeglijnen voor lagen steen: (y0, y1, stootvoegen...); de lintvoeg komt aan de bovenkant van elke laag."""
    x0, _, x1, _ = vak; return [l for y0, y1, *xs in rijen_ for l in ([(x0, y0, x1, y0)] if y0 > vak[1]+1 else [])+[(x, y0, x, y1) for x in xs]]


def natuur(g, vak, lijnen=(), gat=None, uit=0, voeg=1.1, diep=16, mat=N):
    """Vlakke blokken met dunne voegen."""
    m = box(*vak) if not hasattr(vak[0], '__len__') else Polygon(vak); m = m.difference(gat) if gat is not None else m
    for q in stenen_uit(vak, lijnen, gat): [g.vlak(d, uit, diep, mat) for d in delen(q.buffer(-voeg/2, join_style=2))]
    [g.vlak(d, uit-1.4, max(diep-1, 3-uit), MORTEL) for d in delen(m.buffer(-.4, join_style=2))]


def blokmuur(g, vak, lijnen=(), gat=None, uit=0, voeg=2.4, diep=16, mat=N):
    """Blokken met een gebroken rand en een diepe voeg, gesneden door de voeglijnen."""
    diepe_blokken(g, stenen_uit(vak, lijnen, gat), uit, max(2.2, voeg), .8, mat, diep, 3)


def helling_(g, v, a, b, uit, k, mat=N, diep=1):
    """Een schuin vlak: op de lijn a-b ligt het `uit` voor de muur en het stijgt k per punt daar vandaan."""
    p = [(x, g.H-y) for x, y in g.vorm(v).exterior.coords[:-1]]; (ax, az), (bx, bz) = [(x, g.H-y) for x, y in (a, b)]; l = math.hypot(bx-ax, bz-az); ux, uz = (bx-ax)/l, (bz-az)/l; q = [((x-ax)*ux+(z-az)*uz, -(x-ax)*uz+(z-az)*ux) for x, z in p]
    if sum(h for _, h in q) < 0: return helling_(g, v, b, a, uit, k, mat, diep)
    q = q if Polygon(q).exterior.is_ccw else q[::-1]; g.b.d.append({'g': [[mat, 0, round(-uit, 2), round(diep-uit, 2), [round(e, 2) for w in q for e in w], round(-k, 4), 0, 1]], 'm': [round(ux, 5), 0, round(-uz, 5), round(ax, 2), 0, 1, 0, 0, round(uz, 5), 0, round(ux, 5), round(az, 2)]})


def dag(g, v, breed, diep, uit=0, onder=None, mat=N):
    """De schuin afgesneden kanten van een opening: `v` is de binnenkant (x0, y0, x1, y1) of een pad van linksonder naar rechtsonder."""
    p = [(v[0], v[3]), (v[0], v[1]), (v[2], v[1]), (v[2], v[3])] if not hasattr(v[0], '__len__') else v; g.lijst(p, f'p{breed}+{diep}', uit-diep, 0, mat, 14)


def dorpel(g, x0, x1, onder, voor, achter, uit, terug_, mat=N, diep=30, wijk=(0, 1, 0)):
    """Een afwaterende onderdorpel tussen de dagkanten: vooraan op `voor`, achteraan op `achter`.
    `wijk` = (breedte, diepte, uitsprong) van een schuine dagkant: de dorpel wordt naar achteren even veel smaller."""
    b, d, u = wijk; z = lambda y: round(g.H-(voor+(achter-voor)*min(1, (y+uit)/(uit+terug_))), 2); k = b/d; m = sorted({-uit, terug_, diep, *([-u, d-u] if b else [])}); m = [y for y in m if -uit <= y <= diep]; o = round(g.H-onder, 1); v = []
    for a, e in zip(m, m[1:]):
        h = k if b and a >= -u and e <= d-u else 0; w = b if b and a >= d-u else k*u if h else 0; v.append([mat, 1, round(x0+w, 2), round(x1-w, 2), [a, o, a, z(a), e, z(e), e, o], *([round(h, 4), round(-h, 4), 0] if h else [])])
    g.b.d.append({'g': v, 'n': 1})


def snit(g, links, rechts='', mat=N, voor=0, diep=34): snede(g.b, g.H, '', links, rechts, mat, diep, voor, False)


# ---- Smeedwerk ----
def ijzer(g, weg, r=1.1, uit=-6, r1=None): steel(g, weg, r, r1 if r1 is not None else r, uit, 1.3, STAAL)


def staaf(g, lijnen, b, uit=-6, dik=2., rond_=None, mat=STAAL):
    """Platte staven die in een vlak liggen."""
    v = unary_union([LineString(pad_(l) if not isinstance(l, str) else pad(l)).buffer(b/2, cap_style=2, join_style=2) for l in lijnen]); v = v.intersection(rond_) if rond_ is not None else v; g.vlak(v, uit+dik/2, dik/2-uit, mat, klein=.5) if not v.is_empty else None


def staven(g, v, uit, dik=2., mat=STAAL): g.b.d += [[mat, 0, round(-uit-dik/2, 1), round(-uit+dik/2, 1), rond(Polygon([(x, g.H-y) for x, y in d.exterior.coords]))] for d in zonder_gaten(v)]


def hart(g, x, y0, y1, b, uit=-6, r=1., helften=(-1, 1), slag=1.1):
    """Een hart van twee krullen: de punt op y1, de krullen boven tegen y0; b is de halve breedte."""
    for s in helften:
        w = b*.5; p = [(x, y1), *pad(f'{x},{y1} B{x+s*b*.5},{y1-(y1-y0)*.2},{x+s*b},{y0+w*1.9},{x+s*b*.99},{y0+w}')[1:], *voluut(x+s*w, y0+w, w*.98, -s, 0 if s > 0 else 180, slag, 22, .22)]; ijzer(g, p, r, uit, r*.6); bol(g, x+s*w, y0+w+.4, r*.9, r*.9, hoog=r*1.4, uit=uit, mat=STAAL)


def tralie(g, vak, uit=-6, b=1.8, regels=(), stijlen=()):
    """Het raamwerk om smeedwerk."""
    x0, y0, x1, y1 = vak; v = box(*vak).difference(box(x0+b, y0+b, x1-b, y1-b)); v = unary_union([v, *[box(x0, y-b/2, x1, y+b/2) for y in regels], *[box(x-b/2, y0, x+b/2, y1) for x in stijlen]]); staven(g, v, uit)


@blad('042L', 'Keldervensters: zestien voorbeelden met tralies, waterlijsten en doorsneden', (16, -6), 1470)
def _(b, H):
    g = Gevel(b, H); seg = lambda x0, x1, y, top, n=4: (lambda q: cirkelboog(q[0], q[1], q[2], 90+q[3], 90-q[3], stap=n))(Muur.segment(None, x0, x1, y, top)); boven = lambda p, y: Polygon([*p, (p[-1][0], y), (p[0][0], y)]).buffer(0)

    # 1: rechthoekig venster onder een waterlijst, met doorsnede.
    g.vlak((78, 104, 298, 137), -5, 24); g.kroon(78, 298, 158, 'r2.6+1.6 r1 t8+3 r1.4 p7-14.6 r2', 5, links=0, rechts=0, diep=24); blokmuur(g, (78, 158, 298, 180), rijen_van((78, 158, 298, 180), (158, 180, 99, 278)), box(131, 173, 248, 181), 5, diep=24)
    blokmuur(g, (78, 180, 298, 248), rijen_van((78, 180, 298, 248), (180, 248, 113, 265)), box(131, 173, 248, 260), 0, diep=24); dag(g, (138, 180, 241, 260), 7, 8); g.vlak((131, 173, 248, 174), 5, 20)
    for x0, x1, v in ((78, 131, 108), (248, 298, 273)): g.kroon(x0, x1, 275, 'r20 p7-13', 13, links=0, rechts=0, diep=24); voeglijn(g, (v, 255), (v, 275), 13)
    dorpel(g, 131, 248, 275, 266, 247, 13, 17, wijk=(7, 8, 0)); venster_(g, None, (131, 173, 248, 254), [(143, 185, 236, 243)], -21)
    snit(g, '345,104 345,138 B343,143,333,143,332,150 336,155 336,178 346,181 360,182 361,174 428,172', '428,104'); snit(g, '327,266 358,248 361,250 361,280 B364,288,370,291,376,294', '360,298 344,299 328,299'); snit(g, '362,184 371,184 371,250 361,250 352,246 B356,241,359,240,362,238', '', HOUT, 2, 30); snit(g, '365.5,192 367.5,192 367.5,236 365.5,236', '', GLAS, 3, 28); snit(g, '340,180 428,180 428,300 374,300 358,248 326,266 326,255 340,247', '', N, 34, 14); snit(g, '346,104 428,104 428,180 346,180', '', N, 34, 14)

    # 2: venster met een omgezette waterlijst; daarboven begint de volgende opening.
    c = 579; g.vlak((450, 97, 708, 122), 0, 24, N, [box(484, 90, 674, 114)]); g.vlak((484, 97, 674, 114), -9, 24); [g.vlak([(x, 97), (x+s*6, 97), (x+s*6, 108), (x, 114)], -4, 20) for x, s in ((484, 1), (674, -1))]
    blokmuur(g, (450, 120, 708, 274), [(450, 206, 517, 206), (641, 204, 708, 204), (645, 204, 645, 274), (513, 206, 513, 274)], box(506, 158, 652, 280), 0, diep=24)
    w = [(450, 186), (487, 186), (487, 137.5), (671, 137.5), (671, 186), (708, 186)]; g.lijst(w, 'r1.6+3 k4+4 r2.4-1 h5+4 r3+2', 0, 0, N, 14); dag(g, (517, 167, 641, 274), 9, 11)
    m = Polygon([(520, 200), *cirkelboog(543, 200, 22, 180, 90, stap=12), *cirkelboog(615, 200, 22, 90, 0, stap=12), (638, 200)]); g.vlak((512, 163, 646, 201), -12, 24, N, [m]); g.vlak(m, -17, 26); g.lijst([(520, 200), *cirkelboog(543, 200, 20, 180, 90, stap=12), *cirkelboog(615, 200, 20, 90, 0, stap=12), (638, 200)], 'p3+3', -16); venster_(g, None, (512, 201, 646, 274), [(524, 209, 634, 274)], -15)

    # 3: venster met een geronde holle dagkant, met doorsnede.
    c = 811.5; rnd = lambda x0, x1, y, r, onder: [(x0, onder), *cirkelboog(x0+r, y+r, r, 180, 90, stap=11.25), *cirkelboog(x1-r, y+r, r, 90, 0, stap=11.25), (x1, onder)]; gat = Polygon(rnd(763, 860, 122, 15, 300)); blokmuur(g, (735, 98, 893, 205), [(735, 136, 764, 136), (859, 135, 893, 135), (750, 98, 750, 136), (874, 98, 874, 135)], gat, 0, diep=24)
    g.lijst(rnd(775, 848, 134, 4, 242), 'r1.4+1 h5+4 r1+1 k3.6+2 r1', -8, 0, N, 14)
    for x0, x1 in ((735, 763), (860, 893)): g.kroon(x0, x1, 223, 'r3+2 k4+3 r2+1 h7-4 r2-1 r2-13', 12, links=0, rechts=0, diep=24)
    blokmuur(g, (735, 222, 893, 272), [(735, 242, 893, 242), (752, 242, 752, 272), (866, 242, 866, 272)], box(763, 200, 860, 260), 12, diep=24); [g.vlak((x-3.5, 200, x+3.5, 256), 6, 18) for x in (766.5, 856.5)]; dorpel(g, 763, 860, 264, 260, 241, 12, 12); venster_(g, None, (768, 130, 855, 246), [(780, 140, 843, 240)], -14)
    snit(g, '938,98 938,122 952,123 B953,132,960,134,965,136 970,142 973,125 998,125', '998,98'); snit(g, '925,254 966,240 973,240 973,276', '925,276'); snit(g, '963,142 970,142 970,240 963,240', '', HOUT, 2, 30); snit(g, '938,122 938,205 933,206 931,210 B931,216,926,214,925,219 929,222 925,224 925,276 998,276 998,122', '', N, 34, 14)

    # 4: dubbel venster met gesmede hekken onder een kroonlijst, met doorsnede.
    c = 229.5; vak = (80, 362, 377, 520); a_, e_ = (143, 197, 263, 316), (118, 229.5, 343); blokmuur(g, vak, rijen_van(vak, (362, 388, *a_), (388, 415, *e_), (415, 441, *a_), (441, 467, *e_), (467, 493, *a_), (493, 520, *e_)), box(140, 404, 318, 515), 0, diep=24)
    g.kroon(80, 377, 362.5, 'r1.4+1.6 r3.6 r1+1 h6+7 r2+2 r1+8 r7.6 k4+3 r1+1 r4 r1', 0, links=0, rechts=0, diep=24); g.vlak((80, 318, 377, 331), 0, 24); g.lijst([(153, 504), (153, 415), (306, 415), (306, 504)], 'r2 r1+3 k3+2 r5 r1.6-1', 0, 1, N, 14)
    g.vlak((152, 414, 307, 505), -5, 20, N, [box(155, 418, 222, 502), box(238, 418, 305, 502)]); g.vlak((222, 415, 238, 424), 3, 20); g.vlak((223.5, 424, 236.5, 429.5), 1.4, 20); g.vlak((225.5, 429, 234.5, 498), 0, 20); g.vlak((222, 498, 238, 504), 3, 20)
    for x0 in (155, 238):
        vk = box(x0, 418, x0+67, 502); tralie(g, (x0, 418, x0+67, 502), -9, 2); q = x0+20
        for i in range(-2, 4):
            for j in range(-1, 5):
                x, y = q+15*i, 419.6+20.2*j
                if (i+j) % 2: continue
                for s in (-1, 1):
                    p = LineString(pad(f'{x},{y} S{x+s*15},{y+20.2}')).intersection(vk.buffer(-1.4)); [ijzer(g, list(d.coords), .95, -9) for d in getattr(p, 'geoms', [p]) if d.geom_type == 'LineString' and d.length > 3]
                    for t in (-1, 1):
                        k = voluut(x+s*3.6, y+20.2+t*5, 3.2, s*t, 90*t, .9, 16, .3)
                        if x0+3 < x+s*7 < x0+64 and 421 < y+20.2+t*8 < 499: ijzer(g, k, .8, -9, .5)
        g.vlak((x0, 418, x0+67, 502), -18, 24, GLAS)
    snit(g, '418,318 418,330 389,331 389,347 398,345 B402,350,409,350,411,361 411,412 415,415 436,415 438,408 440,400 458,395', '458,318'); snit(g, '413,504 440,504 441,514 B446,524,454,524,460,530 459,539', '440,541 420,546 406,540 403,520 413,519'); snit(g, '438,415 444,415 444,498 438,500', '', HOUT, 2, 30); snit(g, '413,420 425,420 425,424 422,428 422,496 425,500 425,504 413,504 413,500 415,496 415,428 413,424', '', N, 14, 8); snit(g, '412,400 458,400 458,530 403,530 412,516', '', N, 34, 14)

    # 5: venster met een strek in blokwerk, onder een ronde waterlijst.
    c = 589.5; vak = (492, 377, 690, 495); gat = box(561, 405, 618, 500); muurwerk(g, vak, [(492, 405, 561, 405), (618, 405, 690, 405), (492, 435, 561, 435), (618, 435, 690, 435), (492, 463, 561, 463), (618, 463, 690, 463), (502, 377, 502, 405), (549, 377, 561, 405), (577, 377, 579, 405), (602, 377, 600, 405), (630, 377, 618, 405), (675, 377, 675, 405), (530, 405, 530, 435), (647, 405, 647, 435), (502, 435, 502, 463), (675, 435, 675, 463), (530, 463, 530, 495), (647, 463, 647, 495)], gat, 4, 3.4, 1.2, diep=24)
    g.vlak((503, 333, 690, 352), -7, 24); g.kroon(492, 690, 377.5, 'r2.6+2 r1.6 r1+2 k7+5 r3-1 h9-14 r2-3 r2', 4, links=2, rechts=0, diep=24); blokmuur(g, (488, 495, 692, 519), [(545, 495, 545, 519), (633, 495, 633, 519)], None, 9, diep=24); dorpel(g, 561, 618, 497, 494, 487, 4, 12); venster_(g, None, (561, 405, 618, 489), [(568, 412, 611, 487)], -12)

    # 6: gebogen venster met een sluitsteen onder een fries met panelen.
    c = 857.5; blokmuur(g, (733, 478, 1000, 519), [(797, 478, 797, 519), (917, 478, 917, 519)], None, -8, diep=24); binnen = seg(809, 906, 445, 427); opening = boven(binnen, 478)
    for x0, x1, l in ((733, 809, 2), (906, 1000, 0)): g.kroon(x0, x1, 478, 'r4.6+2 k5+4 r1.4+2 r3 r9.6 r1+1 r4.4 r1+1.4 r5 k4+3 r2-2', -8, links=l, rechts=0, diep=24)
    nis = Polygon([(801, 396), (809.5, 426.5), (799.5, 430.5), (798.5, 446), (916.5, 446), (915.5, 430.5), (905.5, 426.5), (914, 396)]); blokmuur(g, (725, 399, 1000, 438), [], unary_union([opening, nis]), 0, diep=24)
    g.vlak(nis.difference(opening), -4, 24); g.lijst(binnen, 'k2+1.4 r1', -4, 0, N, 14); g.vlak([(819, 398), (895, 398), (887, 421), *seg(826.5, 887, 421, 416.6)[::-1]], 4, 12)
    for x0, x1, u, l, r in ((725, 1000, 0, 2, 0), (819, 895, 5, 2, 2)): g.kroon(x0, x1, 399.4, 'r4+1.4 r1.6 r4.4+1.2 r1.6 k3+2 r2.4', u, links=l, rechts=r, diep=24)
    vakken = [(733, 360, 776, 380), (789, 360, 925, 379.4), (939, 360, 981, 379), (992, 360, 1010, 379)]; g.vlak((725, 354, 1000, 384), 0, 24, N, [box(*q) for q in vakken])
    for q in vakken: x1 = min(q[2], 1000); g.vlak((q[0], q[1], x1, q[3]), -5, 24); p = [(q[0], q[1]), (q[0], q[3]), (x1, q[3])]; g.lijst(p+([(x1, q[1])] if x1 < 1000 else []), 'r1.4+1.6 p2-3', -4, 1 if x1 < 1000 else 0); x1 == 1000 and g.lijst([(x1, q[1]), (q[0], q[1])], 'r1.4+1.6 p2-3', -4)
    g.kroon(725, 1000, 355.4, 'r1.6+2 k4+3 r1+1 r5.4 r1+1 k3+1.6 r1+1 h5+3 r1.6', 0, links=2, rechts=0, diep=24); dorpel(g, 809, 906, 479, 477.4, 473, -4, 12); g.vlak(opening.intersection(box(0, 0, 2000, 474)), -20, 26, GLAS); ty = opening.intersection(box(0, 0, 2000, 474)); staven(g, unary_union([ty.difference(ty.buffer(-2.2, join_style=2)), box(856.4, 427, 858.6, 474), box(809, 451, 906, 453)]), -8)
    for s in (-1, 1):
        ijzer(g, [(c, 432), *pad(f'{c},{432} B{c+s*8},{438},{c+s*17},{438},{c+s*17},{444}')[1:], *voluut(c+s*11.6, 444, 5.6, -s, 0 if s > 0 else 180, 1.1, 24, .22)][1:], .9, -8, .6); ijzer(g, [*pad(f'{c+s*46},{447} B{c+s*36},{440},{c+s*26},{442},{c+s*24.4},{448}'), *voluut(c+s*30, 446.6, 5, -s, 180 if s > 0 else 0, .9, 20, .25)], .9, -8, .6)
        for x, k in ((13, 1), (31, -1)): ijzer(g, [*pad(f'{c+s*(x-k*11)},{472} B{c+s*(x-k*11)},{462},{c+s*(x-k*7)},{456},{c+s*x},{455.4}'), *voluut(c+s*x, 461.4, 6, s*k, 90, 1.1, 24, .22)], .9, -8, .6); bol(g, c+s*x, 461.6, 1.4, 1.4, hoog=1.4, uit=-8, mat=STAAL)

    # 7: venster in blokwerk met een hek van harten.
    c = 204.5; vak = (85, 602, 323, 723); gat = box(163, 632, 246, 730); muurwerk(g, vak, [(85, 630, 323, 630), (85, 662, 163, 662), (246, 662, 323, 662), (85, 692, 163, 692), (246, 692, 323, 692), (146, 602, 146, 630), (263, 602, 263, 630), (103, 630, 103, 662), (305, 630, 305, 662), (103, 692, 103, 723), (305, 692, 305, 723)], gat, 5, 4.6, 1.4, diep=24)
    g.kroon(85, 323, 602.4, 'r2+1 r2.4 r1+1 k6+6 r2 p11-10 r2', 5, links=0, rechts=0, diep=24); blokmuur(g, (85, 726, 323, 762), [(135, 726, 135, 762), (273, 726, 273, 762)], None, 9, diep=24); g.kroon(85, 323, 726.4, 'p3.4-8', 9, links=0, rechts=0, diep=24); dag(g, (168.5, 637.5, 240.5, 725), 5.5, 12, 5); g.vlak((163, 720.5, 246, 727), 2, 22)
    tralie(g, (168.5, 637.5, 240.5, 721), -9, 2, (715,)); g.vlak((168, 637, 241, 721), -20, 26, GLAS)
    for x in (189.5, 220.5): hart(g, x, 638.6, 659, 15.2, -9); hart(g, x, 681, 702, 15.2, -9)
    for x, h_ in ((174, (1,)), (205, (-1, 1)), (236, (-1,))): hart(g, x, 659.6, 681, 15.2, -9, 1, h_); [ijzer(g, [*pad(f'{x+s*3},{715} B{x+s*10},{714},{x+s*15.2},{712},{x+s*15},{709}'), *voluut(x+s*7.6, 709, 7.2, -s, 0 if s > 0 else 180, .95, 20, .3)], 1, -9, .6) for s in h_]

    # 8: tweelingvenster met segmentbogen; links twee doorsneden, een door het venster en een door de muur.
    c = 590; ms = (541.5, 638.5); gaten = unary_union([boven(seg(x-38.5, x+38.5, 688, 672), 745) for x in ms]); blokmuur(g, (478, 644, 700, 718), [(478, 690, 505, 690), (675, 690, 700, 690), (590, 644, 590, 690)], gaten, 0, diep=24); g.vlak((478, 602, 700, 623), -3, 24)
    g.kroon(478, 700, 645.4, 'r1.6+2 r1.4 r1+1 k4.6+4 r2+1 p12-11 r2', 0, links=0, rechts=0, diep=24); [dag(g, [(x-30.5, 742), *seg(x-30.5, x+30.5, 690, 680), (x+30.5, 742)], 8, 9) for x in ms]
    for x0, x1 in ((478, 503), (580, 600), (677, 700)): g.kroon(x0, x1, 740, 'r13.6 p10-6 r1', 6, links=0, rechts=0, diep=24)
    blokmuur(g, (478, 746, 700, 762), [(x, 746, x, 762) for x in (495, 545, 590, 635, 685)], None, 10, diep=24); g.kroon(478, 700, 746.4, 'r4.4-1 p2-3', 10, links=0, rechts=0, diep=24)
    for x in ms: dorpel(g, x-38.5, x+38.5, 746, 743, 738, 5, 14, wijk=(8, 9, 0)); venster_(g, None, (x-34, 670, x+34, 740), [(x-25, 690, x+25, 736)], -15)
    snit(g, '351,592 372,589 408,589 409,622 B412,628,421,631,421,636 411,639 416,642 413,646 413,668 401,679 384,679 383,672 351,673'); snit(g, '385,738 435,745 435,762 385,762'); snit(g, '365,775 385,762.4 485,762.4 482,769 432,772', '', GROND); snit(g, '384,679 391,679 391,738 384,738', '', HOUT, 2, 30); snit(g, '351,672 412,672 412,716 B418,717,422,722,422,729 422,744 385,738 351,738', '', N, 34, 14)
    snit(g, '430,598 453,594 454,622 B458,628,468,632,468,638 457,641 463,642 459,646 459,716 B465,718,468,723,468,730 468,741 484,744 484,762 443,762 440,746 431,716')

    # 9: gekoppeld venster met schuine dorpels, met doorsnede.
    c = 858; ms = (823, 893); gaten = unary_union([box(x-33, 636, x+33, 756) for x in ms]); blokmuur(g, (755, 620, 993, 739), [(755, 643.5, 790, 643.5), (926, 643.5, 993, 643.5), (773, 620, 773, 643.5), (858, 620, 858, 640), (942, 620, 942, 643.5)], gaten, 0, diep=24); g.vlak((755, 579, 993, 603), 0, 24); g.kroon(755, 993, 620.6, 'r1.6+2 r3 r1+1 k5+5 r1.4 p6-6 r1.4', 0, links=0, rechts=0, diep=24)
    blokmuur(g, (755, 738, 993, 763), [(773, 738, 773, 763), (858, 738, 858, 763), (942, 738, 942, 763)], gaten, 7, diep=24); [(dag(g, (x-24, 645, x+24, 752), 9, 10), dorpel(g, x-33, x+33, 763, 755, 737, 7, 14, wijk=(9, 10, 0)), venster_(g, None, (x-30, 640, x+30, 741), [(x-19, 653, x+19, 735)], -16)) for x in ms]
    snit(g, '707,581 732,581 732,602 B734,606,741,606,741,611 734,616 737,617 731,621 731,641 720,643 707,643'); snit(g, '707,738 712,738 732,753 732,762 707,762'); snit(g, '716,643 722,643 722,738 716,738', '', HOUT, 2, 30); snit(g, '707,640 731,640 731,718 B733,720,735,723,735,728 735,756 707,740', '', N, 34, 14)

    # 10: venster in blokwerk onder een triglyfenfries met een console als sluitsteen.
    c = 207; vak = (86, 916, 325, 990); gat = box(138, 915, 276, 995); muurwerk(g, vak, [(86, 942, 138, 942), (276, 942, 325, 942), (86, 965, 138, 965), (276, 965, 325, 965), (102, 916, 102, 942), (308, 916, 308, 942), (102, 965, 102, 990), (308, 965, 308, 990)], gat, 5, 3.6, 1.2, diep=24)
    L = [((129, 897), (138, 917)), ((150, 897), (157, 917)), ((172, 884), (177, 917)), ((195, 868), (197.5, 917))]; R = [((2*c-p[0], p[1]), (2*c-q[0], q[1])) for p, q in L]; blk = lambda a, e, top: Polygon([(a[0][0]+(a[0][0]-a[1][0])*(a[0][1]-top)/20, top), (e[0][0]+(e[0][0]-e[1][0])*(e[0][1]-top)/20, top), e[1], a[1]])
    st = [Polygon([(86, 897), L[0][0], L[0][1], (86, 917)]), blk(L[0], L[1], 897), blk(L[1], ((168, 897), L[2][1]), 897), Polygon([(174, 884), (195, 884), L[3][1], L[2][1]])]; st += [Polygon([(2*c-x, y) for x, y in q.exterior.coords]).intersection(box(86, 0, 325, 2000)) for q in st]; kussens(g, st, 5, 2, 1, diep=24); g.vlak((86, 884, 325, 917), 0, 24)
    for x0, x1 in ((86, 173), (241, 325)): g.kroon(x0, x1, 897, 'r1.4+1 r4 r1+1 k4+3 r2.6', 3, links=0, rechts=0, diep=20)
    g.vlak((86, 868, 325, 885), 2, 24); g.kroon(86, 325, 868.6, 'r1.6+1.4 r3 r1+1 k4+4 r1+3 r5 r1+1 k6+4 r2', 2, links=0, rechts=0, diep=24)
    for x in (107, 139, 171, 243, 275, 307): g.pijpen((x-6, 868.4, x+6, 882), 3, 4, 2.4, .14); g.vlak((x-7, 881.6, x+7, 884), 5, 4)
    for x in (91, 123, 155, 184, 230, 259, 291, 321): g.knop(x, 875.6, 6 if x not in (91, 321) else 4, 'r1.2+1.4 r1.4-1 k3+2.4 r.4', 2)
    g.vlak([(195, 868), (219, 868), (216.5, 920), (197.5, 920)], 7, 20); g.consool(199, 215, 869, 920, 11, 6, 7); g.b.X = 9e3; dag(g, (150, 930, 264, 992), 12, 13, 4); g.vlak((138, 917, 276, 919), 4, 20)
    blokmuur(g, (86, 992, 325, 1035), [(160, 992, 160, 1035), (252, 992, 252, 1035)], None, 10, diep=24); g.kroon(86, 325, 992.4, 'p3-5', 10, links=0, rechts=0, diep=24); g.vlak((138, 985.6, 276, 993), 1, 24); tralie(g, (150, 930, 264, 986), -10, 1.8, (979.6,)); g.vlak((150, 930, 264, 986), -20, 26, GLAS)
    for i in range(5): x = 163+22*i; hart(g, x, 931.6, 946, 10.8, -10, .85); [ijzer(g, [*pad(f'{x+s*11},{967} B{x+s*11},{974},{x+s*9},{979},{x+s*4},{979}'), *voluut(x+s*4.4, 973, 5.8, -s, 270, 1., 22, .25)], .85, -10, .6) for s in (-1, 1)]
    for i in range(6): x = 152+22*i; hart(g, x, 946, 967, 10.8, -10, .85, tuple(s for s in (-1, 1) if 150 < x+s*8 < 264))

    # 11: twee rondboogvensters in blokwerk onder een lijst met lopende hond.
    c = 460; ms = (422.5, 498); gat = unary_union([boven(cirkelboog(x, 927.5, 29.5, 180, 0, stap=6), 1000) for x in ms]); vak = (355, 883, 567, 998); muurwerk(g, vak, [(355, 986, 393, 986), (451, 986, 470, 986), (527, 986, 567, 986), (355, 907, 386, 907, 397, 915), (567, 907, 534, 907, 523, 915), (451, 916, 460.2, 907, 469.5, 916), (355, 933, 393, 933), (451, 933, 470, 933), (527, 933, 567, 933), (355, 959, 393, 959), (451, 959, 470, 959), (527, 959, 567, 959), (385.5, 883, 385.5, 907), (534.5, 883, 534.5, 907), (460.2, 883, 460.2, 907), *[(x+s*17, 883, x+s*9, 905) for x in ms for s in (-1, 1)], (367, 907, 367, 933), (554, 907, 554, 933), (367, 959, 367, 986), (554, 959, 554, 986)], gat, 5, 3, 1.1, diep=24)
    for x in ms: g.boog(x, 927.5, 18.5, 'r2+1.4 r1 h4.6+5 r1.4+1 k2+1.6', -5, onder=996, zak=16); g.vlak((x-18.5, 986, x+18.5, 989), -2, 20); dorpel(g, x-18.5, x+18.5, 998, 996, 989, 3, 5); venster_(g, None, (x-22, 902, x+22, 988), [(x-14.6, 916, x+14.6, 986)], -12, lijst='')
    g.kroon(355, 567, 1016.4, 'r6 r1-1.4 h2.4-2 r7.6-1 p1.6-3', 12, links=0, rechts=0, diep=24); blokmuur(g, (355, 1016, 567, 1035), [(423, 1016, 423, 1035), (498, 1016, 498, 1035)], None, 13, diep=24); [voeglijn(g, (x, 998.6), (x, 1006.6), 8) for x in (385.5, 460.2, 534.5)]
    g.vlak((355, 824, 567, 843), 0, 24); g.kroon(355, 567, 883.4, 'r1.4+1 r4 r1.4+1 r11.6 r1+1.4 k4+4 r1+3 r6.4 r1+1 k4+2 h5-8 r1.4', 2, links=0, rechts=0, diep=24); g.sier('hond', 20, (356, 865.4, 566, 876), 4, 2)

    # 12: drielicht tussen vooruitstekende steunberen met een uitgebogen voet.
    c = 822; rij_ = lambda xs, ys: [(x, a, x, e) for x in xs for a, e in ys]; hoog_ = (862, 892, 924, 953, 983, 1014); om3 = ((862, 892), (924, 953), (983, 1014)); raam3 = Polygon([(729, 860), (915, 860), (915, 889), (907, 889), (915, 1014), (729, 1014), (737, 889), (729, 889)])
    blokmuur(g, (680, 862, 960, 1014), [*[(680, y, 960, y) for y in hoog_[1:-1]], *rij_((706, 937), om3)], raam3, 0, diep=24); blokmuur(g, (598, 862, 611, 1014), [(598, y, 611, y) for y in hoog_[1:-1]], None, 0, diep=24)
    led = 'r1.6+2 k3+3 r1.4+1 r1 r12 r1+1.6 k5+3.4 r1.4 r3.4+1 r1.6'; g.kroon(598, 993, 862.4, led, 0, links=0, rechts=0, diep=24)
    for x0, x1, v in ((610, 680, 645), (960, 993, 965)):
        r = 2 if x1 < 900 else 0; g.kroon(x0, x1, 862.4, led, 9, links=2, rechts=r, diep=9); blokmuur(g, (x0, 862, x1, 956), [(x0, 892, x1, 892), (x0, 924, x1, 924), *(rij_((v,), om3[:2]) if v < 900 else [])], None, 9, diep=10); g.kroon(x0-8, x1+(8 if r else 0), 1014, 'r30 h11-6 r6-1 r1.4+2 t5+2 r1.4 r3-4', 17, links=2, rechts=r, diep=10); [voeglijn(g, (x0-8, 984), (x1+(8 if r else 0), 984), 16.9), v < 900 and voeglijn(g, (v, 984), (v, 1014), 17)]
    blokmuur(g, (598, 1017, 993, 1036), [(x, 1017, x, 1036) for x in (613, 677, 768, 875, 965)], None, 20, diep=24); g.kroon(598, 993, 1017.4, 'p3.4-3', 20, links=0, rechts=0, diep=24); lichten = [box(746, 876, 789, 968), box(800.5, 876, 843.5, 968), box(855, 876, 898, 968)]
    g.vlak(raam3.intersection(box(0, 860, 2000, 986)), 5, 24, N, lichten); g.kroon(730, 914, 867.4, 'r1.4+1 k3+2 r1', 5, links=2, rechts=2, diep=6); [(g.kroon(x-4.4, x+4.4, 889, 'r2.4 r1+.8 r2.4 r1+.8 r2', 5, links=2, rechts=2, diep=6)) for x in (733.6, 910.4)]
    for q in lichten: x0, y0, x1, y1 = q.bounds; dag(g, (x0+4, y0+4, x1-4, 966), 4, 5, 5); dorpel(g, x0, x1, 969, 967, 958, 6, 8, wijk=(4, 5, 5)); venster_(g, None, (x0+1, y0, x1-1, 964), [(x0+8, y0+9, x1-8, 917), (x0+8, 922, x1-8, 957)], -8)
    g.kroon(730, 914, 986.4, 'r2+2 r1.4 r1.4-1 k3+2 r1.4-3', 7, links=2, rechts=2, diep=20); g.kroon(720, 924, 1014, 'r12.6 r1.4-1 r2.4 h10-7 r1.6', 15, links=2, rechts=2, diep=20)

    # 13: sokkel met twee vensters, spiegelende panelen en roosters in de plint, met een grote doorsnede.
    x0, x1 = 57, 355; ms = (145, 263.5); rst = [(107, 1384, 183, 1426), (225.5, 1384, 301.5, 1426)]; blokmuur(g, (x0, 1380, x1, 1434), [], unary_union([box(*q) for q in rst]), 15, diep=24); g.kroon(x0, x1, 1380.4, 'r1.6 t28+10 r1-3 r18 r1-2 r1-1 z12-9 r17.4', 15, links=0, rechts=0, diep=24)
    for q in rst:
        g.vlak(q, -8, 26, LOOD); fr = box(*q); v = [fr.difference(fr.buffer(-3, join_style=2))]; ym = 1404
        for k in (0, 1): mx = q[0]+20+36*k; v += [LineString([(mx-dx*30, ym-dy*30), (mx+dx*30, ym+dy*30)]).buffer(1.7, cap_style=2).intersection(box(mx-18, q[1], mx+18, q[3]-2)) for dx, dy in ((1, 0), (0, 1), (.707, .707), (.707, -.707))]+[Point(mx, ym).buffer(4.4)]
        staven(g, unary_union([*v, box(q[0]+37, q[1], q[0]+39, q[3])]).intersection(fr), 9, 3); [g.knop(q[0]+20+36*k, ym, 3.4, 'r1+1 k2.2+1.6 r.2', 10, STAAL) for k in (0, 1)]
    vens = [box(x-44.5, 1185, x+44.5, 1299) for x in ms]; g.vlak((x0, 1167, x1, 1299.6), 0, 24, N, vens)
    for x in ms:
        g.lijst([(x-28, 1282), (x-28, 1200), (x+28, 1200), (x+28, 1282)], 'r1.6+1 r2+1 k3+2.4 r2 r1+1 h4+3 r3', -8, 0, N, 14); [g.vlak((x+s*36.5-8, 1281, x+s*36.5+8, 1299), 0, 20) for s in (-1, 1)]; g.kroon(x-36, x+36, 1299, 'r4.6 r1+1 r5 r1-1 p8-13', -1, links=0, rechts=0, diep=24)
        v = box(x-28, 1200, x+28, 1282); g.vlak(v, -18, 24, GLAS); r4 = [(x-20, 1240), (x, 1220), (x+20, 1240), (x, 1259)]; staven(g, unary_union([v.difference(v.buffer(-3, join_style=2)), box(x-1, 1200, x+1, 1221), box(x-1, 1258, x+1, 1282), box(x-28, 1239, x-19, 1241), box(x+19, 1239, x+28, 1241), Polygon(r4).buffer(1).difference(Polygon(r4).buffer(-1))]), -13, 5, HOUT)
    for xb, s, kant in ((86, -1, x0), (325, 1, x1)):
        q = lambda x: xb+s*x; p = [(kant, 1284), (q(0), 1284), (q(0), 1185), (kant, 1185)]; p = p if s < 0 else p[::-1]; vk = Polygon(p); g.vlak(vk, 1, 4); bin_ = [(kant, 1270), (q(13), 1270), (q(13), 1200), (kant, 1200)]; g.lijst(bin_ if s < 0 else bin_[::-1], 'r2 r1-1 k4-4 r1-1 r5-2', 9, 0, N, 8); h_ = abs(kant-q(13)); k = .42
        helling_(g, [(q(13), 1200), (q(13), 1270), (kant, 1270-h_), (kant, 1200+h_)], (q(13), 1200), (q(13), 1270), 7, k); helling_(g, [(q(13), 1200), (kant, 1200), (kant, 1200+h_)], (q(13), 1200), (kant, 1200), 7, k); helling_(g, [(q(13), 1270), (kant, 1270), (kant, 1270-h_)], (q(13), 1270), (kant, 1270), 7, k); g.vlak(Polygon(bin_), 7, 4)
    g.kroon(x0, x1, 1168.4, 'r3+1.4 r8+1 r1+1 k4.4+4 r1+3 r13.6 k4+2 r1.6 p4-14', 0, links=0, rechts=0, diep=30); g.vlak((x0, 1087, x1, 1129), -13, 30)
    for a, e in ((x0, 102), (309, x1)):
        l, r = (0, 2) if a == x0 else (2, 0); g.vlak((a, 1088, e, 1130), 0, 20); w = (a, e+9) if a == x0 else (a-9, e); g.vlak((*w[:1], 1088, w[1], 1130), -6, 20); g.kroon(a, e, 1089, 'r1.6+1 k2.4+2 r1.6 h2-3', 0, links=l, rechts=r, diep=16); g.kroon(*w, 1089, 'r1.6+1 k2.4+2 r1.6 h2-3', -6, links=l, rechts=r, diep=16); g.vlak((a, 1066, e-6, 1082) if a == x0 else (a+6, 1066, e, 1082), 0, 20)
    g.kroon(111, 300, 1089, 'r1.6+1 k2.4+2 r1.6', -13, links=0, rechts=0, diep=20)
    snit(g, '487,1067 487,1082 481,1085 481,1125 450,1129 441,1131 B433,1134,432,1147,441,1152 B446,1153,449,1158,451,1165 452,1182 456,1190 486,1190 488,1184 566,1183', '566,1165 534,1163 534,1069', N, 0, 40)
    snit(g, '450,1298 450,1315 B449,1322,441,1323,440,1330 440,1349 B428,1350,421,1358,421,1367 B421,1375,427,1380,434,1382 497,1382 497,1455', '520,1458 562,1459 565,1410 517,1410 517,1298.6 492,1298.6 486,1295', N, 0, 40); snit(g, '492,1293 526,1293 B527,1296,524,1298,519,1298.2 492,1298.2', '', HOUT, 0, 40)
    snit(g, '534.4,1131 594,1131 594,1163 534.4,1163', '', HOUT, 4, 30); snit(g, '534.4,1126.5 594,1126.5 594,1130.6 534.4,1130.6', '', HOUT, 0, 40); snit(g, '541,1107 570,1107 570,1126 541,1126', '', HOUT, 34, 6); snit(g, '517.4,1403 571,1403 B575,1404,575,1408,571,1409 517.4,1409', '', WIT, 0, 40); snit(g, '517.4,1391 B524,1392,523,1398,522,1402.6 517.4,1402.6', '', WIT, 0, 40)
    snit(g, '432,1423 463,1423 463,1456 432,1454', '', N, 0, 40); snit(g, '380,1432 431.6,1432 431.6,1438 380,1438', '', GROND, 0, 54); snit(g, '487,1192 498,1190 498,1292 488,1292 480,1286 B484,1281,486,1279,487,1277', '', HOUT, 2, 38); snit(g, '491.5,1200 493.5,1200 493.5,1276 491.5,1276', '', GLAS, 1.4, 38)
    snit(g, '450,1180 487,1180 487,1300 450,1300', '', N, 24, 16); snit(g, '450.4,1183 437,1198 437,1271 450.4,1284', '', N, 28, 12)
    snit(g, '421,1067 421,1081 B420,1085,416,1084,414,1088 414,1127 410,1129 B397,1132,395,1147,403,1152 B407,1153,409,1158,410,1164 414,1167 414,1297 B413,1300,411,1298,410,1300 410,1315 B409,1322,402,1323,401,1331 402,1349 B390,1350,384,1358,384,1366 B384,1374,390,1379,396,1381 396,1432 497,1432 497,1067', '', N, 40, 14); snit(g, '414.4,1183 400,1198 400,1271 414.4,1284', '', N, 44, 10); snit(g, '497,1067 565,1067 565,1432 497,1432', '', WIT, 40, 14)

    # 14: tralievenster met krullen onder een zware ronde band.
    c = 821.5; boog_ = seg(761, 882, 1169, 1161.4); op = boven(boog_, 1206); vak = (645, 1145, 993, 1207); blokmuur(g, vak, [(645, 1176, 761, 1176), (882, 1176, 993, 1176), (717, 1145, 717, 1176), (927, 1145, 927, 1176), (681, 1176, 681, 1207), (974, 1176, 974, 1207), (758, 1145, 762, 1170), (784, 1145, 785.6, 1167), (809, 1145, 809.6, 1163), (834, 1145, 833.4, 1163), (859, 1145, 857.4, 1167), (885, 1145, 881, 1170)], op, 0, diep=24)
    g.kroon(645, 993, 1145.4, 'r3+2 r1 r1+1 k3+3 r1+1 t17+8 r1-1 p9-3 r1 p13-6 r1', 0, links=2, rechts=0, diep=24); blokmuur(g, (638, 1210, 993, 1250), [(x, 1210, x, 1250) for x in (717, 787, 857, 927)], None, 8, diep=24); g.kroon(638, 993, 1210.4, 'p4-7', 8, links=2, rechts=0, diep=24)
    g.vlak(op, -20, 26, GLAS); staven(g, unary_union([op.difference(op.buffer(-3.4, join_style=2)), box(761, 1199, 882, 1201)]), -5, 2.4)
    for s in (-1, 1):
        X = lambda x: c+s*(c-x); z = lambda k: -s*k; B = lambda *v: f'{X(v[0])},{v[1]} B'+','.join(f'{X(a)},{e}' for a, e in zip(v[2::2], v[3::2]))
        ijzer(g, [*voluut(X(812), 1190, 8.6, z(-1), 270, 1.2, 26, .2)[::-1], *pad(B(812, 1198.6, 800, 1200, 787, 1186, 786.6, 1177))[1:], *voluut(X(795), 1177, 8.4, z(1), 0 if s > 0 else 180, 1.15, 26, .2)], 1.3, -5, 1.3)
        ijzer(g, [*voluut(X(775), 1194, 6, z(1), 270, 1.1, 22, .2)[::-1], *pad(B(775, 1199.6, 784, 1200, 791, 1194, 789.6, 1188))[1:], *voluut(X(783.6), 1188, 6, z(-1), 180 if s > 0 else 0, 1.1, 22, .2)], 1.1, -5, 1.1); ijzer(g, [*pad(B(766, 1190, 764, 1184, 768, 1181, 771, 1181.4)), *voluut(X(771), 1184.6, 3.2, z(1), 90, .8, 12, .3)], .9, -5, .6)
        ijzer(g, [*pad(B(821.5, 1184, 814, 1183, 808, 1180, 808.4, 1175)), *voluut(X(814), 1175.4, 5.6, z(1), 0 if s > 0 else 180, 1.1, 22, .2)], 1, -5, .7); ijzer(g, [*pad(B(800, 1170, 806, 1168, 809, 1171, 808, 1173)), *voluut(X(805.6), 1173, 2.6, z(1), 180 if s > 0 else 0, .8, 12, .3)], .8, -5, .5)
    [bloem(g, c, y, 5, 6, -3, STAAL) for y in (1166, 1203)]

    # 15 en 16: sokkel met een strek boven een rijk hek, en een ingang van bogen in de plint.
    c = 734.5; vak = (633, 1271, 822, 1407); gat = box(671, 1315, 798, 1410); sp = lambda *v: [v, tuple(2*c-w if i % 2 == 0 else w for i, w in enumerate(v))]
    blokmuur(g, vak, [*sp(633, 1296, 694, 1296), *sp(716, 1271, 724.6, 1315), *sp(694, 1296, 703, 1315), *sp(665, 1296, 672, 1315), *sp(656, 1271, 656, 1296), *sp(653, 1296, 653, 1407), *sp(633, 1315, 671, 1315), *sp(633, 1338, 671, 1338), *sp(633, 1361, 671, 1361), *sp(633, 1385, 671, 1385)], gat, 0, 1.4, diep=24); [g.vlak((x0_, a+1.6, x1_, e-1.6), 2.4, 2) for x0_, x1_ in ((634, 652), (817, 822)) for a, e in ((1296, 1315), (1315, 1338), (1338, 1361), (1361, 1385), (1385, 1407))]
    blokmuur(g, (633, 1409, 822, 1433), [(655, 1409, 655, 1433), (814, 1409, 814, 1433)], None, 5, diep=24); g.kroon(633, 822, 1409.4, 'p2.6-4', 5, links=0, rechts=0, diep=24); g.vlak(gat.intersection(box(0, 0, 2000, 1407)), -18, 24, GLAS); tralie(g, (671.5, 1315.4, 797.5, 1406.6), -5, 2, (1403,))
    stap = 14.9
    for i in range(8):
        x = 682.4+stap*i; s = 1 if i % 2 == 0 else -1
        for y, k in ((1323.6, 1), (1335, -1), (1385.6, 1), (1397, -1)): ijzer(g, voluut(x, y, 6.2, s*k, 90*k, 1.35, 30, .2), 1, -5, .7); bol(g, x, y+.4, 1.2, 1.2, hoog=1.4, uit=-5, mat=STAAL)
    for i in range(9):
        x = 675+stap*i; x = min(795, max(674, x))
        if i % 2: ijzer(g, [(x, 1317), (x, 1345)], .9, -5); bol(g, x, 1348, 2.6, 4.4, hoog=2, uit=-5, mat=STAAL); [ijzer(g, f'{x},{1391} B{x},{1378},{x+s*5},{1372},{x+s*4.6},{1360}', 1, -5, .5) for s in (-1, 1)]; ijzer(g, [(x, 1404), (x, 1376)], .9, -5)
        else:
            ijzer(g, [(x, 1317), (x, 1404)], 1.1, -5)
            for s in (-1, 1):
                if 672 < x+s*8 < 797: bloemblad(g, x+s*1.2, 1364, 11, 4.4, s*38, 2, -5, .8, STAAL); ijzer(g, [*pad(f'{x},{1376} B{x+s*2},{1366},{x+s*10},{1368},{x+s*9.6},{1360}'), *voluut(x+s*5.4, 1360, 4.4, -s, 0 if s > 0 else 180, .8, 14, .3)], .9, -5, .5)
    c = 907; rb = seg(860, 957, 1393, 1385); op = boven(rb, 1420); X1 = 988; g.vlak((822, 1265, X1, 1297), 0, 24); kr = 'r1.4+1 r7 r1-1 t17+11 r1.4-1 r5.4 r1.4-5 h3-3 r1.4+3 k4+2 r1.6 r1.4-6 h2.4-4 r1.4'; g.kroon(822, X1, 1346.6, kr, 12, links=0, rechts=2, diep=24)
    top = [(822, 1381), (836, 1381), *seg(842, 974, 1377, 1366.4, 6), (980, 1383), (1008, 1383)]; onder = Polygon([*top, (1008, 1436), (822, 1436)]).difference(op); g.vlak((822, 1346, 1000, 1384), 12, 24); g.vlak(onder, 19, 24); g.lijst([q for q in top], 'p5.6-7', 19, 0, N, 14)
    g.vlak(op, 0, 26, LOOD); [g.vlak(box(x-2.6, 1380, x+2.6, 1420).intersection(op), 14, 6) for x in (875, 891, 907, 923, 939)]
