"""Gugel, plaat II.19: versierde tongewelven. Zes gewelfvlakken van onderen gezien, echt gebogen met hun vakken, ribben en schilderwerk; 4 is een doorsnede waarin het gewelf naar achteren wegdraait, 5 en 6 lopen als een trechter wijder uit.
Kleuren volgens Gugel: hout bij 1 en 2, goud en donkerblauw bij 5 en 6. De kleuren van 3 en 4 en die van het beschilderde vak in 1 zijn een eigen keuze."""
from i_73_plafondverdeelingen import *
from i_75_kruisgewelven import Ton, Schol
from i_76_koepelgewelven import Lijnen
from i_75_kruisgewelven import lijnen
from i_71_vakzolderingen_renaissance import orient
import shapely
from shapely import transform
from shapely.affinity import scale, translate

B_74 = '108L'
BLAUW, GOUD, BRUIN, ROOD, GROEN = 21, 23, 27, 19, 20
STROOK = 8.                                                            # breedte van de stroken waarin een gebogen vlak wordt verdeeld


# ---- Bouwstenen voor gebogen vakken ----
def soepel(D, t=STROOK):
    """Verdeel platte stukken en lijsten in stroken van t hoog, zodat ze met een gewelf kunnen meebuigen."""
    uit = []
    for e in D:
        if isinstance(e, dict):
            q = soepel(e['g'], t)
            if e.get('n'): q = [s for p in q for s in (p['g'] if isinstance(p, dict) and p.get('n') and 'm' not in p else [p])]
            uit.append({**e, 'g': q})
        elif e[1] == 0 and len(e) == 5:
            c = e[4]; P = box(*c) if len(c) == 4 else Polygon(list(zip(c[::2], c[1::2]))); a, b = P.bounds[1], P.bounds[3]; i, j = math.floor(a/t+.02), math.ceil(b/t-.02)
            if P.area < .03: continue
            if j-i < 2: uit.append(e); continue
            S = [q for k in range(i, j) for q in delen(P.buffer(0).intersection(box(-9e3, k*t if k > i else -9e3, 9e3, (k+1)*t if k < j-1 else 9e3))) if q.area > .05]
            uit.append({'g': [[*e[:4], [round(float(v), 2) for p in orient(q).exterior.coords[:-1] for v in p]] for q in S], 'n': 1})
        elif e[1] == 4:
            P = list(zip(e[2][::2], e[2][1::2])); Q = []; w = max(map(abs, e[4][::2]))+1        # vlak bij een hoek geen extra punt: daar ligt het verstek
            for p, q in zip(P, P[1:]+P[:1]):
                Q.append(p)
                if q is P[0] and e[3] != 1 or abs(q[1]-p[1]) < t: continue
                l, h = sorted((p[1], q[1])); r = max(t*.25, w*(h-l)/math.dist(p, q)); z = [k*t for k in range(math.ceil((l+r)/t), math.floor((h-r)/t)+1)]; Q += [(round(p[0]+(q[0]-p[0])*(v-p[1])/(q[1]-p[1]), 2), round(v, 2)) for v in (z if q[1] > p[1] else z[::-1])]
            uit.append([e[0], 4, [v for p in Q for v in p], *e[3:]])
        else: uit.append(e)
    return uit


def welf_(g, S, teken):
    """Teken vlak op de plaats in de plaat en buig alles mee met het welfvlak S."""
    w = Bouw(); w.X = 9e3; teken(Gevel(w, g.H, B_74)); S.zet(soepel(w.d), 0)


def ton_(t, teken):
    """Teken in de uitslag van het tongewelf t, met x langs de beschrijvende en -y de booglengte vanaf de geboorte."""
    w = Bouw(); w.X = 9e3; teken(Gevel(w, 0, B_74)); t.doe(lambda h: h.b.d.append({'g': soepel(w.d), 'm': [0, 0, 1, 0, 0, 1, 0, 0, -1, 0, 0, 0]}))


def koepel_y(g, y, half, pijl, x=0., helling=0.):
    """Een welfvlak dat op y het diepst is en op `half` daarvandaan `pijl` lager hangt; met `helling` loopt het in de richting van x op."""
    return Schol(g, x, y, (pijl, helling, 0, 0, -pijl/half**2))


def laag(g, q, u, mat, dik=.6):
    """Een dunne verflaag met zijn bovenkant op u."""
    for p in delen(q): g.vlak(p, u, dik-u, mat) if p.area > .3 else None


def tafel(g, D, Z, u, grond=GOUD, lijf=WI, lijn=BRUIN, sluit=.9, klein=40):
    """Een geschilderde voorstelling in het vak Z: de getekende lijnen donker, wat ze omsluiten licht en daarachter een effen grond."""
    d = D.intersection(Z.buffer(-1.3)); laag(g, Z.buffer(-.05), u+.5, grond); d = d if d.is_empty else unary_union([p for p in delen(d) if p.area > .4])
    if not d.is_empty: laag(g, unary_union([Polygon(p.exterior) for p in delen(d.buffer(sluit)) if p.area > klein]).buffer(-sluit).simplify(.1), u+.9, lijf, .5); laag(g, d, u+1.3, lijn, .5)


class Licht(Lijnen):
    """De donkere vormen van een figuur, krap overgetrokken zodat het lichte werk ertussen vol blijft; `wit` geeft dat lichte werk binnen een vlak."""
    def __init__(s, naam, vak, niveau=.7): s.p = np.array(delen(lijnen(B_74, naam, vak, None, niveau, .4))); s.b = shapely.STRtree(s.p)

    def wit(s, q, aan=0.):
        r = q.difference(s.intersection(q)); return unary_union([p for p in delen(r.buffer(aan).intersection(q) if aan else r) if p.area > .8])


def acanthus(r, a, n, r0, R, h, draai=0.):
    """n gelobde bladeren rondom, met een nerf; r en a zijn de poolcoordinaten."""
    t = np.clip((r-r0)/(R-r0), 0, 1); s = 2*math.pi/n; d = np.abs((a+draai+s/2) % s-s/2)*r; w = s*(r0+(R-r0)*.62)*.56*np.sin(math.pi*(.2+.69*t))**.7*(.8+.2*np.abs(np.cos(3.6*math.pi*t))); q = np.clip(d/np.maximum(w, .1), 0, 1.2)
    return np.where((q < 1) & (r > r0) & (r < R), h*np.sqrt(np.maximum(1-q**2, 0))*(.8+.2*np.cos(5*math.pi*q))*(1-.55*np.exp(-(d/.7)**2))*(.7+.3*np.sin(math.pi*t)), 0)


def roset(g, x, y, R, f, U, cel, mat, K=None):
    """Een los rozet als hoogteveld, op de rand van het vak K afgesneden; tussen de bladen blijft de grond zichtbaar."""
    q = schijf(x, y, R); q = q if K is None else q.intersection(K)
    if q.area < 4: return
    k = Klei((x-R-cel, y-R-cel, x+R+cel, y+R+cel), cel); r, a = np.hypot(k.X-x, k.Y-y), np.arctan2(k.X-x, y-k.Y); k.h = np.where(r < R, f(r, a), 0.); k.h[k.h < .25] = 0
    if q.area < 3*R*R: k.beperk(q)
    k.klaar(g, U, mat, .3, None, 1, 6)


def geschilderd(g, naam, vak, U, binnen, mat=GOUD, wit=1, niveau=.5, klein=.8, aan=0.): schilder(g, naam, vak, U, binnen, mat, B_74, .4, niveau, klein, wit, aan)


# ---- 1 en 2: het houten gewelf met ribben ----
def tegel(X, Y, s=1.):
    """Een tegel van het ribbenpatroon om (X, Y): het grote vak, de vier haakvakken, de schakels naar rechts en onder en de ster rechtsonder."""
    P = [(5.2, -84.8), (43.4, -84.8), *[(43.4+58.4*math.sin(a), -43.4-58.4*math.cos(a)) for a in np.linspace(0, math.pi/2, 13)], (84.8, -43.4), (84.8, -5.2), (65, -5.2), (65, -65), (5.2, -65)]
    boog = [(math.sin(a), math.cos(a)) for a in np.linspace(math.acos(62/68)+.004, math.pi/2-math.acos(62/68)-.004, 8)]; D = [(62-68*u, 62-68*v) for u, v in boog]; ster_ = [q for k in range(4) for q in [[(x, y), (y, -x), (-x, -y), (-y, x)][k] for x, y in D][::-1][:-1]]
    zet_ = lambda L, x=0, y=0: Polygon([(X+s*(u+x), Y+s*(v+y)) for u, v in L]).buffer(0)
    return zet_([(-55.4, -55.4), (55.4, -55.4), (55.4, 55.4), (-55.4, 55.4)]), [zet_([(i*u, j*v) for u, v in P]) for i in (1, -1) for j in (1, -1)], [zet_([(-32.4, -11.4), (32.4, -11.4), (32.4, 11.4), (-32.4, 11.4)], 0, 105.2), zet_([(-11.4, -32.4), (11.4, -32.4), (11.4, 32.4), (-11.4, 32.4)], 104.4, 0)], zet_(ster_, 104.4, 105.2)


BAK_1 = 'r.4+1.6 r2 k1.5-1.7 r1.1-1.1 r.6 h2.6-3 r.9-1 p10-11.2 r.5+1 k1.7-1.6 r1.4-.8 k1.4-1 r.8'      # de lijst en de schuine wand van een groot vak
HAAK_1 = 'r.5-1.4 k1.7-1.6 r1.2-.8 k1.5-1.3'


def fig_1(g):
    K = box(72.6, 163.4, 492.6, 585); S = koepel_y(g, 374, 211, 52); U = 5.; T = [[tegel(178.5+208.4*i, 268.8+210.6*j) for i in (-1, 0, 1, 2)] for j in (-1, 0, 1, 2)]; mooi = box(72.6, 163.4, 297, 389)
    groot, haak, los = [t[0] for r in T for t in r], [q for r in T for t in r for q in t[1]], [q for r in T for t in r for q in (*t[2], t[3])]; C = [q for q in (*groot, *haak, *los) if q.intersection(K).area > 6]
    def teken(h):
        B = vakken(h, K.buffer(40, join_style=2), C, U, HAAK_1, K, HOUT, AHORN, lambda q: BAK_1 if q in groot else None, 4); kleur = []
        for q, u, c in B:                                              # het ene vak dat Gugel uitwerkt: blauwe gronden met verguld werk
            m = q.intersection(K)
            if m.area > 8 and mooi.contains(m.centroid) and (c.area > 9000 or m.centroid.y < 340 or c.area < 5000 and c not in haak): laag(h, m.buffer(-.05), u+.5, BLAUW); kleur.append((m, u, c))
        c = T[1][1][0]; x, y = c.centroid.x, c.centroid.y
        W = Licht('1 loof', (72, 163, 306, 412), .76)
        for m, u, e in kleur:
            if e in groot: geschilderd(h, '1 heilige', (140, 232, 216, 306), u+.5, m.buffer(-.4), WI, niveau=.56)
            else: laag(h, W.wit(m.buffer(-.9), .22), u+1.1, GOUD, .5)
        geschilderd(h, '1 ribben', (72, 163, 284, 374), U, box(72.6, 163.4, 284, 374).difference(unary_union([q.buffer(1.2) for q in C])), BRUIN, 0)
        for i in range(8):                                             # een rij blaadjes op de schuine wand
            for a, b, r in ((-35+10*i, -41.4, 0), (-35+10*i, 41.4, 180), (-41.4, -35+10*i, 270), (41.4, -35+10*i, 90)): h.b.d.append([GOUD, 9, round(x+a, 2), round(h.H-y-b, 2), [2.6, 3.4, 3.4, round(-(U-12), 2), 2.4, -r]])
    welf_(g, S, teken)
    # de doorsnede in de lengte: het hout gesneden, daarachter de wand van het vak
    b = [(72, 102), (72, 131)]; achter = []
    for x in (176.4, 383.4): b += [(x-46.4, 131), (x-36, 119.4), (x-36, 118), (x+36, 118), (x+36, 119.4), (x+46.4, 131)]; achter += [(x-40, 117, x+40, 123, 6), (x-43, 123, x+43, 125, 5), (x-47, 125, x+47, 133, 7), (x-52, 133, x+52, 139.6, 4)]
    g.vlak(Polygon([*b, (492, 131), (492, 102)]), 0, 10, KOPS); g.vlak((72, 131, 492, 137.4), -2, 10, HOUT)
    for x0, y0, x1, y1, d in achter: g.vlak((x0, y0, x1, y1), -d if d != 4 else -1, 10, HOUT)
    for x in (176.4, 383.4):
        for i in range(8): g.b.d.append([AHORN, 9, round(x-38.5+11*i, 1), round(g.H-129, 1), [3.4, 2.8, 2.8, 7, 2.4]])


def fig_2(g):
    K = box(510, 103, 1035, 628.4); S = koepel_y(g, 365.7, 262.7, 80); U = 3.; T = [tegel(562.4+104.9*i, 156.4+105.2*j, .5) for i in range(-1, 6) for j in range(-1, 6)]
    groot, haak, los = [t[0] for t in T], [q for t in T for q in t[1]], [q for t in T for q in t[2]]; ster_ = [t[3] for t in T]; C = [q for q in (*groot, *haak, *los, *ster_) if q.intersection(K).area > 3]
    def teken(h):
        B = vakken(h, K.buffer(40, join_style=2), C, U, 'r.4-1 k1-1 r.8-.6', K, HOUT, AHORN, lambda q: 'r.4+1 r.9 k1.2-1.6 h1.6-1.8 r.6-.6 p4.6-5 r.4+.6 k1-1 r.9' if q in groot else None, 3)
        for q, u, c in B:
            x, y = c.centroid.x, c.centroid.y
            if c in ster_: ring(h, x, y, 4.6, u, 1.4, 1.2, 2.2, HOUT) if K.contains(Point(x, y).buffer(5)) else roset(h, x, y, 4.6, lambda r, a: kom(r, [(0, 2.4), (1.4, 2), (2.2, .4), (3, .4), (3.4, 1.4), (4.2, 1.4), (4.6, .3)]), u, .4, HOUT, K)
    welf_(g, S, teken)



# ---- 3: ribben om kruisen, achthoeken en cirkels ----
def fig_3(g):
    X, Y, U = 285.2, 843.7, 5.; K = box(75, 610.6, 494, 1076.8); S = koepel_y(g, Y, 233, 66); R = []; acht = lambda x, y: veelhoek(x, y, 30).exterior
    for x in (X-210, X, X+210):
        R += [Point(x, Y).buffer(48, 14).exterior, acht(x, Y-112), acht(x, Y+112), acht(x+105.4, Y), LineString([(x-57.4, Y), (x-48, Y)]), LineString([(x+48, Y), (x+75.4, Y)]), LineString([(x-75.4, Y), (x-48, Y)])]
        for k in (-1, 1):
            c, y = x+105.4, Y+k*112; b = Y+k*192.2; R += [Polygon([(c+i, y+j) for i, j in ((-31, -46), (31, -46), (31, -31), (46, -31), (46, 31), (31, 31), (31, 46), (-31, 46), (-31, 31), (-46, 31), (-46, -31), (-31, -31))]).exterior, Point(c, b).buffer(16.8, 8).exterior]
            R += [LineString(q) for q in ([(x+30, y), (c-46, y)], [(c+46, y), (x+180, y)], [(c, y+k*46), (c, b-k*16.8)], [(c, b+k*16.8), (c, Y+k*226.6)], [(c, y-k*46), (c, Y+k*30)], [(x, Y+k*48), (x, y-k*30)], [(x, y+k*30), (x, b-k*15.6)])]
            if x == X: R += [box(x-51, b-15.6, x+51, b+15.6).exterior, *[box(x+i*165.6-15.6, b-15.6, x+i*165.6+15.6, b+15.6).exterior for i in (-1, 1)], *[LineString([(x+i*51, b), (x+i*88.6, b)]) for i in (-1, 1)], *[LineString([(x+i*122.2, b), (x+i*150, b)]) for i in (-1, 1)], *[LineString([(x+i*181.2, b), (x+i*240, b)]) for i in (-1, 1)], LineString([(20, Y+k*226.6), (560, Y+k*226.6)])]
    D = Lijnen('3', (72, 607, 348, 906), B_74)
    def teken(h):
        B = zolder(h, box(40, 612, 530, 1075.4), [w for w in R], 6.2, U, 'r.5-1.4 k1.7-1.6 r1.2-.8 k1.5-1.3', K, 0, 0, WIT, WIT, lambda q: 'r.5-1.2 k1.2-1.4 r.8-.6 k1.1-1' if q.area < 700 else None, 20, 4)
        for q, u, c in B:
            m = q.buffer(.2).intersection(K); breed = m.bounds[2]-m.bounds[0] > 160 if m.area > 8 else 0; m = m.intersection(box(0, 0, X-4, 2e3)) if breed else m      # het bovenste veld loopt boven het lange paneel door
            if m.area < 8: continue
            x, y = m.centroid.x, m.centroid.y
            if x < 292 and y < Y+3: tafel(h, D, m, u, WI if abs(y-651.5) < 1 and abs(x-180.6) > 3 and c.area < 5000 and abs(x-X)+abs(x-119.6) < 170 else GOUD, sluit=1.7 if 4000 < c.area < 7000 else .9)
        for w in R:                                                    # een kralenrij op de ribben van het uitgewerkte deel
            for i in range(int(w.length//4.4)+1):
                q = w.interpolate((i+.5)*w.length/(int(w.length//4.4)+1)); r = 1.7 if i % 4 == 0 else 1.05
                if 76 < q.x < 342 and 613 < q.y < 899: h.b.d.append([BLAUW, 9, round(q.x, 1), round(h.H-q.y, 1), [r, r, r, round(-U, 2), r*.7]])
        for k in (-1, 1): y = Y+k*233.1; h.vlak(box(75, min(y, y-k*3), 494, max(y, y-k*3)), U+1.6, 4, WIT)
    welf_(g, S, teken)


# ---- 4: een doorsnede over het gewelf met zijn gordelboog ----
def fig_4(g):
    Y = 1077.; T, T1, T2 = [Ton(g, Y, r, 'y', 0., 1., 1., -1) for r in (403., 346., 384.)]; K = box(722, -630, 1029, 0); xs = [737+97.3*i for i in range(4)]; us = [18.5+100.9*k for k in range(-1, 7)]; U = 2.
    schijven = [(x, -u) for x in xs for u in us]; kr = lambda r: unary_union([schijf(x, y, r) for x, y in schijven])
    ligt = [box(x+5, -u-15.5, x+92.3, -u+15.5).difference(kr(21)) for x in xs for u in us]; staat = [box(x-13, -u-96, x+13, -u-5).difference(kr(20.6)) for x in xs for u in us]; bak_ = [box(x+18.6, -u-81.6, x+78.7, -u-19.4) for x in xs for u in us]
    rond = [schijf(x, y, 12.6) for x, y in schijven]; C = [q for q in (*ligt, *staat, *bak_, *rond) if q.intersection(K).area > 6 and q.intersects(K.buffer(-1))]
    o1 = Lijnen('4 liggend', (755, 1043, 816, 1076), B_74).intersection(box(764.6, 1050, 808.4, 1069.8)); o2 = Lijnen('4 staand', (918, 978, 946, 1042), B_74).intersection(box(923.4, 985.4, 941.6, 1032))
    def teken(h):
        B = vakken(h, box(700, -660, 1050, 30).intersection(K.buffer(.01)), C, U, 'r.3-.6 k.9-.7 r.6-.3', K, WIT, WIT, lambda q: 'r.4-1 k1.6-1.5 r1-.4 h2.2-2 r1-.8' if q in bak_ else 'r.3+.8 r.8 k1-1.2 r.3-.6' if q in rond else None, 6)
        for q, u, c in B:
            x, y = c.centroid.x, c.centroid.y; m = q.intersection(K); m.area > 2 and laag(h, m.buffer(-.05), u+.4, BLAUW if c in bak_ else ROOD if c in rond else GE)
            if c in bak_ and K.contains(c): roset(h, x, y, 19.4, lambda r, a: np.maximum(kom(r, [(0, 4.6), (3, 4.4), (5.6, 3), (6.4, 0), (19.4, 0)]), bladen(r, a, 12, 6, 19.4, 3., .92, 0, .8)), u+.3, .7, GOUD)
            elif c in rond: roset(h, x, y, 10.4, lambda r, a: np.maximum(kom(r, [(0, 2.6), (2, 2.4), (2.8, 0), (10.4, 0)]), bladen(r, a, 8, 2.4, 10.4, 1.8, .8, 0, .7)), u+.3, .6, WI, K)
            elif c in ligt or c in staat:
                o = translate(o1, x-785.6, y-1059.6) if c in ligt else translate(o2, x-931.6, y-1008.4); laag(h, o.intersection(m), u+.9, BRUIN, .5)
        for x, y in schijven:
            if schijf(x, y, 17).intersection(K).area > 60: knip_rand(h, schijf(x, y, 17), 'k.8+1.1 r.8-1.1', U, K, WIT)
    ton_(T, teken)
    # de gordelboog, met een rond vak onder in het midden en verder afwisselend een langwerpig en een rond vak
    K1 = box(523, -543, 680.6, 0); u_ = lambda y: -346*math.asin((Y-y)/346); boogvak = lambda a, b, p, q: Polygon([(602.2+x, u_(a)+(u_(b)-u_(a))*(1-(x/52)**2)) for x in np.linspace(-52, 52, 15)]+[(602.2+x, u_(p)+(u_(q)-u_(p))*(1-(x/52)**2)) for x in np.linspace(52, -52, 15)])
    lang = [boogvak(1023, 996, 865.6, 880.6), boogvak(801, 782, 734.4, 750)]; R = [schijf(602.2, 0, 52), schijf(602.2, u_(835), 51.6)]; o = Lijnen('4 paneel', (556, 884, 650, 1002), B_74).intersection(box(564, 889, 641.4, 994))
    def boog(h):
        B = vakken(h, K1, [*lang, *R], U, 'r.4-1 k2.4-2 r1.2-.5 k2.6-2 r1.2-.8', K1, WIT, WIT, lambda q: 'r.4-1 k2-1.6 r1.4-.6 k4-3 r2-1' if q in R else None, 38)
        for q, u, c in B:
            m = q.intersection(K1); y = c.centroid.y; laag(h, m.buffer(-.05), u+.4, BLAUW if c in R else GE)
            if c in R: roset(h, 602.2, 0 if c is R[0] else u_(835), 39, lambda r, a: np.maximum(acanthus(r, a, 8, 9, 39, 6), kom(r, [(0, 5.4), (4, 5), (5, 3), (9, 3.6), (11, 3), (12, 0), (39, 0)])), u+.3, .7, GOUD, K1)
            else:
                a, b, e, f = m.bounds; v = transform(o, lambda P: np.stack([P[:, 0], -346*np.arcsin((Y-P[:, 1])/346)], 1)); y0, y1 = v.bounds[1], v.bounds[3]; k = min(1, (f-b-14)/(y1-y0)); laag(h, translate(scale(v, 1, k, origin=(602.2, (y0+y1)/2)), 0, (b+f)/2-(y0+y1)/2).intersection(m), u+.9, BRUIN, .5)
        for x in (531.6, 673): h.vlak(box(x-.5, -543, x+.5, 0), U+.9, 0, WIT)
        for x in (523, 679): h.vlak(box(x, -543, x+1.6, 0), U+1.4, 0, WIT)
    ton_(T1, boog)
    K2 = box(686, -603, 718, 0); hs = [-384*a for a in (0, .3164, .5854, .8526, 1.14, 1.42)]; vak_ = [box(689.4, b, 709.6, a).difference(unary_union([schijf(699.5, a, 14), schijf(699.5, b, 14)])) for a, b in zip(hs, hs[1:])]
    def strook(h):
        ro = [schijf(699.5, a, 10.8) for a in hs]
        for q, u, c in vakken(h, K2, [*vak_, *ro], U, 'r.3-.7 k1-.8 r.4-.2', K2, WIT, WIT, None, 18): laag(h, q.intersection(K2).buffer(-.05), u+.4, BLAUW if c in ro else GE)
    ton_(T2, strook)
    g.vlak(Polygon([(523, 657), (690, 657), (690, 655), (1030, 655), (1030, 674.6), (718, 674.6), (718, 692), (681, 692), (681, 730.4), (523, 730.4), (523, 678), (530, 678), (530, 669), (523, 669)]), 3, 12, BAK)


# ---- 5 en 6: gewelven die als een trechter wijder uitlopen ----
def straal_(q, x0, k): return transform(q, lambda P: np.stack([P[:, 0], 1480-P[:, 1]*(1+k*(P[:, 0]-x0))], 1))


def tand(r, a):
    """Het bloemrozet van een rond schild, met een getande krans."""
    return np.maximum.reduce([bladen(r, a, 24, 10.6, 17.6, 2.6, .8, 0, .5), kom(r, [(0, 3), (2.2, 2.8), (2.8, 0), (9.2, 0), (9.6, 1.6), (11, 1.6), (11.4, 0), (17.6, 0)]), bladen(r, a, 6, 2.6, 9, 2.6, .8, .3, .7)])


def rond_5(h, x, y, U, K):
    """Een rond schild: een zware ring om een getand bloemrozet."""
    if K.contains(schijf(x, y, 20)):
        h.knop(x, y, 31, 'r.4+2.4 k1.8+1.6 r1.4 k1.6-1.6 r.5-1', U, WIT); laag(h, schijf(x, y, 25.6), U+1.9, BLAUW); roset(h, x, y, 17.6, tand, U+1.8, .5, GOUD)


def fig_5(g):
    P = lambda q: straal_(q, 308, .0006); S = Schol(g, 308, 1125, (90, .09, 0, 0, -90/355**2)); K = P(box(95, 0, 446.4, 331)); wit = Licht('5 licht', (94, 1126, 448, 1478)).wit
    ramen = [(308.2, 167.7), (35, 167.7)]; r_ = lambda c, a: P(box(c[0]-a, c[1]-a, c[0]+a, c[1]+a)); boven_ = [P(box(x-116, 320.6, x+116, 420)) for x in (308.2, 35)]
    def teken(h):
        h.vlak(K, 0, 5, BLAUW); los = K.difference(unary_union([r_(c, 116.4) for c in ramen]+boven_)); ronden = [(171.5, 1328), (307.4, 1178.6), (307.4, 1451.6)]; krans = unary_union([schijf(x, y, 36) for x, y in ronden]+[schijf(446.4, 1303.6, 37)]); laag(h, wit(los.difference(krans)).buffer(-.05), .6, GOUD)
        for x, y in ronden: rond_5(h, x, y, 0, K.buffer(20))
        h.b.d.append({'g': halve_schijf(446.2, h.H-1303.6)}); half = schijf(446.2, 1303.6, 25.4).intersection(box(400, 1200, 446.2, 1400)); laag(h, half, 1.9, BLAUW); roset(h, 446.2, 1303.6, 17.6, tand, 1.8, .5, GOUD, half)
        for c in ramen:
            a, b, d, e = [r_(c, v).intersection(K) for v in (107.4, 81.4, 76, 58)]
            knip_rand(h, r_(c, 116), 'r.4+3 k2.8+2.6 r4 k1.2-1', 0, K, WIT); h.vlak(a, 4.2, 1, BLAUW); knip_rand(h, r_(c, 107.2), 'r.4+1 r.9 r.4-1', 4.2, K, GOUD)
            laag(h, wit(a.buffer(-1.8).difference(b.buffer(.4))), 4.8, GOUD); knip_rand(h, r_(c, 81.4), 'r.4+1.6 k1.6+.8 r2 r.4-1.6', 4.2, K, WIT); laag(h, d, 5., BLAUW, .8); laag(h, wit(d.difference(e)).buffer(-.1), 5.6, GOUD); laag(h, e, 5.3, BLAUW, .2)
            for i in (-1, 1):
                for j in (-1, 1):
                    x, y = P(Point(c[0]+i*94.4, c[1]+j*94.4)).coords[0]
                    if x > 100: h.knop(x, y, 12.4, [(0, .4), (0, 1.6), (.8, 2.2), (1.8, 1.8), (2.6, 2.6), (4.4, 4.8), (7, 6.6), (9.6, 7.6), (12.4, 8)], 4.2, GOUD)
        for q in boven_: knip_rand(h, q, 'r.4+2 k1.6+1.4 r.8 k1.6+1.4 r.8+.6 k1.8+1.4 r4', 0, K, WIT)
        h.vlak(P(box(95, 0, 446.4, 6.4)), 3, 0, WIT)
        x, y = P(Point(308.2, 167.7)).coords[0]; bl = lambda r, a: np.maximum.reduce([kom(r, [(0, 9), (4, 8.6), (6, 5), (7, 0), (42, 0)]), bladen(r, a, 8, 6, 24, 7.4, .74, 0, .6), acanthus(r, a, 8, 15, 41.5, 6.4, math.pi/8)])
        roset(h, x, y, 41.6, bl, 5.2, .7, GOUD)
    welf_(g, S, teken)
    # de vlakke boog ernaast, met panelen tussen banden van bladkelken
    K2 = box(446.4, 1130, 536, 1479); S2 = Schol(g, 490, 1125, (102.4, 0, 0, 0, -90/355**2)); licht = Licht('5 boog licht', (446, 1126, 537, 1480)).wit; C = [box(466.4, 1090, 522.4, 1261), box(466.4, 1275, 522.4, 1330.4), box(466.4, 1344.4, 522.4, 1462.6)]
    def boog(h):
        for q, u, c in vakken(h, K2, C, 7, 'r.4-1 k1.6-1.4 r1-.6 k1-.7', K2, WIT, WIT, None, 5):
            m = q.intersection(K2); laag(h, m.buffer(-.05), u+.5, BLAUW)
            if c is C[1]: x, y = 494.3, 1302.6; roset(h, x, y, 16.6, lambda r, a: np.maximum.reduce([kom(r, [(0, 3), (2.4, 2.8), (3, 0), (16.6, 0)]), bladen(r, a, 12, 4, 16.6, 2.6, .86, 0, .6), bladen(r, a, 6, 2.6, 9, 3, .8, .3, .7)]), u+.4, .5, GOUD)
            else: laag(h, licht(m.buffer(-.9)).buffer(-.05), u+1.1, GOUD, .5)
        for q in (box(453.4, 1130, 465.6, 1479), box(523.2, 1130, 533.4, 1479), *[box(465.6, y-5.2, 523.2, y+5.2) for y in (1267.6, 1337.4, 1470)]): laag(h, q, 7.5, BLAUW); laag(h, licht(q.buffer(-.3)), 8.1, GOUD, .5)
        for x in (446.4, 449.6): h.vlak(box(x, 1130, x+1.8, 1479), 8.6 if x < 447 else 8, 5, WIT)
    welf_(g, S2, boog)
    onder = '95,1149 103,1150.5 114,1150 116,1145.5 137,1144 138,1148 146,1148 149,1142 152,1138 156,1135.5 162,1138.5 172,1141 180,1138 186,1134 191,1136 196,1141.5 202,1142 207,1138 215,1136.5 228,1135 229.5,1139.5 236,1138.5 240,1136.5 250,1134.5 268,1132.5 270,1137 269,1144 275,1140 283,1134 288,1138 290,1142.5 294,1136 303,1134.5 306,1139 309,1138 312,1134 320,1133 323,1136 328,1140 326,1132.6 338,1131 342,1133 346,1135 345,1129 341,1127 365,1126 367,1124.4 384,1125 387,1121.5 408,1119.5 410,1122.5 419,1121 423,1116 428,1112.5 433,1112 438,1115.5 444,1117 448,1119.5 452,1117 466,1115.5 468,1119.5 476,1117 478,1120 498,1122 508,1119 518,1120 524,1116.5 535.5,1117'
    doorsnee(g, '536,1104 470,1101.5 440,1100.5 422,1103 410,1108 390,1110 345,1115 300,1117 262,1121 225,1126 205,1128 196,1125 180,1124.5 150,1131 95,1135', onder)


def halve_schijf(x, z):
    """De linkerhelft van een rond schild tegen de boog ernaast."""
    p = [(31, 0), (31, -2.4), (29.8, -3.6), (28, -4), (26.6, -4), (25.6, -3), (25, -1.4), (0, -1.4), (0, 0)]; return [[WIT, 7, round(x, 1), round(z, 1), [v for q in p for v in q], 0, 0, -1]]


def doorsnee(g, boven, onder):
    """Een gesneden gewelfstrook."""
    rij = lambda t: [tuple(float(v) for v in p.split(',')) for p in t.split()]; g.vlak(Polygon(rij(boven)+rij(onder)).buffer(0), 0, 12, BAK)


def fig_6(g):
    P = lambda q: straal_(q, 840, -.00055); S = Schol(g, 840, 1125, (90, -.046, 0, 0, -90/355**2)); K = P(box(660.6, 0, 1018, 311)); wit = Licht('6 licht', (660, 1136, 1020, 1484)).wit; xs, hs = [750+152*i for i in range(-1, 3)], [86+146*j for j in (-1, 0, 1, 2)]
    acht = [P(veelhoek(x, h, 66.6)) for i, x in enumerate(xs) for j, h in enumerate(hs) if (i+j) % 2 == 0]; kruis = [P(unary_union([box(x-66.6, h-24.6, x+66.6, h+24.6), box(x-24.6, h-66.6, x+24.6, h+66.6)])) for i, x in enumerate(xs) for j, h in enumerate(hs) if (i+j) % 2]
    ruit_ = [P(box(x+44, h+43, x+108, h+103).intersection(Polygon([(x+76+u, h+73+v) for u, v in ([(-60, 60-22), (-60, 60+22), (-60+22, 60), (60, -60+22), (60, -60-22), (60-22, -60)] if (i+j) % 2 == 0 else [(-60, -60-22), (-60, -60+22), (60, 60+22), (60, 60-22)])]).convex_hull)) for i, x in enumerate(xs) for j, h in enumerate(hs)]
    C = [m for q in (*acht, *kruis, *ruit_) for m in delen(q.intersection(P(box(684, 18.4, 1060, 309)))) if m.intersection(K).area > 150]; soort = lambda q: 'a' if any(q.within(p.buffer(1)) for p in acht) else 'k' if any(q.within(p.buffer(1)) for p in kruis) else 'r'
    def teken(h):
        B = vakken(h, K, C, 0, 'r.4+1 r2 k1.2-1.4 r1-.6 k1.2-1.2 r.6-.4', K, GOUD, BLAUW, lambda q: 'r.4+1 r2.2 k1.4-1.4 r1.2-.8 k2.6-2.2 r3-1 k2-1.4 r1.6-.8' if soort(q) == 'a' and q.area > 4000 else None, 5)
        rand = K.difference(unary_union(C).buffer(1.6, join_style=2)); laag(h, rand, .6, BLAUW); laag(h, wit(rand.buffer(-.4)), 1.2, GOUD, .5)
        for q, u, c in B:
            s = soort(c); m = q.intersection(K); x, y = c.centroid.x, c.centroid.y
            if s == 'k' and m.area > 60: laag(h, wit(m.buffer(-2.4)), u+.7, WI)
            elif s == 'a' and c.area > 12000: roset(h, x, y, 27.6, lambda r, a: np.maximum.reduce([kom(r, [(0, 7), (2.6, 6.4), (4, 3), (5, 0), (27.6, 0)]), bladen(r, a, 10, 5, 16, 5, .8, .3, .6), acanthus(r, a, 10, 10, 27.6, 4)]), u+.2, .6, GOUD)
    welf_(g, S, teken)
    K2 = box(572, 1138, 660.2, 1480.4); S2 = Schol(g, 616, 1125, (98.3, 0, 0, 0, -90/355**2)); C2 = [box(576.4, 1100, 655.4, 1391), box(576.4, 1396, 655.4, 1476.4)]
    lijn = [(590, 1336), (592.6, 1336), (595.4, 1340), (598, 1336), (601, 1330), (604, 1320), (606.4, 1334), (609, 1340), (611.6, 1345), (614.6, 1338), (618, 1328), (620.6, 1315), (623.2, 1336), (626, 1344), (629, 1322), (632, 1311), (635, 1318), (638, 1343), (640.6, 1300)]
    def boog(h):
        for q, u, c in vakken(h, K2, C2, 3, 'r.4-.8 k1.6-1.4 r3.6-.6 k1.4-1.2 r3.6-.4 k1-.8', K2, WIT, WIT, None, 5):
            laag(h, q.intersection(K2).buffer(-.05), u+.5, BLAUW)
            if c is C2[0]: [laag(h, box(x-.55, 1138, x+.55, y), u+1.1, GOUD, .5) for x, y in lijn]
            else: roset(h, 615.6, 1436, 21.6, lambda r, a: np.maximum(kom(r, [(0, 6), (3, 5.8), (6, 4.6), (8, 2.4), (8.8, 0), (21.6, 0)]), bladen(r, a, 10, 8, 21.6, 3.4, .84, 0, .7)), u+.4, .55, GOUD)
        for x in (572, 658.6): h.vlak(box(x, 1138, x+1.6, 1480.4), 4.2, 4, WIT)
    welf_(g, S2, boog)
    doorsnee(g, '1010,1121 900,1114 840,1110 760,1107 660,1105 572,1105', '572,1122 578,1122 582,1118.5 647,1118.5 651,1121 655,1123 660,1122.5 660,1119 728,1121.5 726,1124 723.5,1130 730,1126.5 738,1126 737.5,1134 741,1133.5 743,1128 747,1129 746,1134 751,1145.5 756,1134 755,1129 759,1128 761,1134 763,1135 763,1127 770,1126 777,1133 778,1129 773,1122.5 840,1126 1010,1135.5')


@blad(B_74, 'Versierde Tongewelven', (12, -58), 1566, ligt=-1)
def _(b, H):
    g = Gevel(b, H, B_74)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6): f(g)
