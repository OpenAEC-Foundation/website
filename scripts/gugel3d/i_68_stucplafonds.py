"""Gugel, plaat II.13: twee stuczolderingen met ribben, van onderen gezien, met de details van lijsten en rozetten op grotere schaal.
De hoogten in de plafonds zijn die van de doorsneden ab tot en met ik, teruggebracht tot de schaal van het plafond. Van de kroonlijst tekent Gugel alleen de sprong; de holle lijst daar is een eigen keuze."""
from i_67_stuczolderingen import *

B_68 = '102L'
SCH = 2.47                                                             # zoveel keer groter zijn de details getekend dan de plafonds
U_1, VERH_1 = 8.9, 1.8                                                 # bovenkant van de ribben en van de verhoogde vlakken in plafond 1
RIB_1V = 'r.3-1.3 k4.2-3.6 r.2-2.2 t1.9+1.6'                           # naar een verhoogd vlak
RIB_1 = RIB_1V+' r.3-1.8'                                              # naar de zoldering zelf
RIB_1P = 'r.3-1.3 r.2-1.4 p3.9-1.6 r.2-2.2 t1.9+1.6 r.3-2.4'                     # de lijst met parels
RAAM_1 = 'r.2+4.2 k1.6+1.8 r1 r.2-1.4 p5.8-2.6 r.2-.6 t2.4+1 r.3-1.4'              # het achthoekige raam om het middelrozet
LIJST_1 = 'r.2+3.2 k.9+.8 r2.8 k1.7-2.2 r.2-.8 t1.9+1.2 r.3-1'         # het vierkant om de hoekrozetten
VERH_2 = 1.6
PANEEL_2 = 'r.3+1 h2.4+2.6 r.2+.6 r4.4 k4.2-3.6 r.2-1.2 r1.6 r.3-1'    # de lijst om de panelen van plafond 2, van het verhoogde vlak naar het paneel
PANEEL_2P = 'r.3+1 h2.4+2.6 r.2+.6 r4.4 r.2-1.6 p4-2 r.2-1.2 r1.6 r.3-1'
KRUIS_2 = 'r.3+2.2 k2.2+.8 r.3+.6 h2.4+2 r.3+.6 k3.7+1.6 k3.7-1.6 r.3-.6 h2.4-2 r.3-.6 k2.2-.8 r.3-2.2'
PERK_2 = 'r.3+1.7 h4.6+2.6 k.9+.6 r.4-1 o3.4-4 r.4-1.5'


# ---- Rozetten, als hoogte op afstand r en hoek a van het hart ----
P_1B = [(0, 11.9), (3, 10.9), (3.4, 8.8), (5.2, 8.4), (6.4, 6.9), (8.5, 6.2), (10.5, 4.8), (13.7, 3.2), (15.3, 4), (16.4, 2.8), (23.8, 2.6), (24.4, 1.2), (28.6, 1.2), (33.6, 3), (35, 4.8), (36, 6), (38.7, 5.4), (39, 4.4), (40.8, 4.2), (41, 2.4), (42.6, 2.2)]
P_1C = [(0, 8.9), (2.6, 8.2), (3, 6.2), (5.2, 5.8), (6.8, 4), (8.9, 4.4), (11.7, 3.4), (14, 2), (16.6, 2), (16.9, 4.4), (18.4, 4.6), (19.6, 2.8), (21.8, 2.6), (22, 1.6), (23.6, 1.6)]
P_2B = [(0, 11), (2.4, 10.4), (2.8, 9), (4.5, 7.7), (6.5, 5.3), (8.5, 4.9), (10.6, 3.4), (12.6, 3.6), (13.6, 1.8), (16.7, 1.5), (22.8, 2.3), (26.8, 4.4), (28.8, 5.8), (29.4, 6.6), (32, 6.8), (32.4, 7.7), (35, 7.3), (38.2, 4.6), (39.4, 3.2), (41.9, 3)]


def grond(P, r0, r1, h0, h1):
    """Hetzelfde draaiwerk zonder de bladen die de doorsnede raakt: tussen r0 en r1 loopt de grond van h0 naar h1."""
    return [q for q in P if q[0] <= r0]+[(r0+.2, h0), (r1-.2, h1)]+[q for q in P if q[0] >= r1]


def rozet(g, x, y, P, sier, R, U=0, k=1, cel=.42, half=0):
    """Een gedraaid lichaam met de punten P = [(straal, hoogte), …] vanuit het hart en daarop het snijwerk `sier`(r, a), dat tot de straal R loopt; half -1 is de linkerhelft, 2 de rechterhelft."""
    S = P[-1][0]; d = [(S*k, 2), *[(r*k, -U-h*k) for r, h in P[::-1]], (0, 2)]; g.zet(WIT, 7, round(x, 1), round(g.H-y, 1), [round(v, 1) for e in d for v in e], 0, 0, half)
    f = lambda r, a: (lambda s: k*np.where(s > .12, kom(r/k, P)+s, np.maximum(kom(r/k, P)-1.4, .2)))(sier(r/k, a)); straalveld(g, x, y, R*k, f, U, cel, steil=9, knip={0: None, 2: box(x, y-S*k-9, x+S*k+9, y+S*k+9), -1: box(x-S*k-9, y-S*k-9, x, y+S*k+9)}[half])


def spaken(r, a, n, r0, r1, h, b=.74):
    """Staande ribjes tussen n holle groeven die buiten rond eindigen."""
    return np.where((r > r0) & (r < r1), np.where(bladen(r, a, n, r0, r1, 1, b, math.pi/n, .1) > 0, 0, h), 0)


def tot(*h): return np.maximum.reduce(h)


def sier_1b(r, a): return tot(spaken(r, a, 20, 16, 36, 1.7)*np.clip((37-r)/4, 0, 1), 1.5*bladen(r, a, 20, 15, 24.4, 1, .62, math.pi/20, .3)*(r > 15.5), bladen(r, a, 12, 5.4, 15.4, 3.2, .8, 0, .5)-1.2*(bladen(r, a, 12, 7, 14, 1, .2, 0, .4) > 0), bladen(r, a, 12, 6, 14.6, 1.8, .36, math.pi/12, .5), bladen(r, a, 8, 2.8, 7.4, 1.9, .85, 0, .6))


def sier_1c(r, a):
    b = bladen(r, a, 8, 5.4, 16.8, 3.4, .86, 0, .7); s = np.abs(((a/(math.pi/4)+.5) % 1)-.5)*math.pi/4*r; return tot(b-2*np.clip(1-(s/1.2)**2, 0, 1)*((r > 9.5) & (r < 15)), bladen(r, a, 8, 10, 16.8, 1.7, .34, math.pi/8, .8), bladen(r, a, 8, 2.4, 7.6, 2, .85, math.pi/8, .5))


def sier_2b(r, a): return tot(spaken(r, a, 20, 13, 28, 1.7)*np.clip((29-r)/4, 0, 1), bladen(r, a, 40, 32.6, 38.6, 1.6, .7, 0, .35), bladen(r, a, 40, 36.4, 38.9, 1.2, .5, math.pi/40, .5), bladen(r, a, 8, 4.8, 14, 3.2, .84, math.pi/8, .5)-1.2*(bladen(r, a, 8, 6.6, 12.4, 1, .16, math.pi/8, .4) > 0), bladen(r, a, 8, 7, 13.2, 1.8, .36, 0, .6), bladen(r, a, 8, 2, 6.6, 1.8, .85, 0, .6))


P_2A = [(0, 5.6), (2, 5.2), (3, 3), (5, 2), (17, 1.2), (17.4, 3.4), (19.4, 3.6), (20.4, 5), (23, 5), (23.6, 1.6), (27.4, 1.4), (27.8, 2.8), (29.6, 2.8)]
P_HOEK = [(0, 5), (1.8, 4.6), (2.4, 2), (16.2, .6)]
P_KLEIN = [(0, 4), (1.4, 3.6), (2, 1.6), (11.6, .8), (12, 2.4), (14.2, 2.4)]


def sier_2a(r, a): return tot(bladen(r, a, 8, 3.4, 16.8, 2.8, .82, 0, .5), bladen(r, a, 8, 7, 15.8, 1.6, .5, math.pi/8, .7))


def sier_hoek(r, a): return tot(bladen(r, a, 4, 3.6, 15.4, 2.8, .52, 0, .7), bladen(r, a, 4, 4, 15.8, 2.2, .46, math.pi/4, .5), bladen(r, a, 8, 1.8, 5.6, 1.8, .9, math.pi/8, .5))


def sier_klein(r, a): return tot(bladen(r, a, 4, 2.4, 11.4, 2.6, .62, 0, .6), bladen(r, a, 4, 3, 11, 1.8, .42, math.pi/4, .7))


def ring_los(g, x, y, R, b, U):
    """Een ring met afgeronde kanten, b breed."""
    g.knop(x, y, R, [(0, 1.8), (.6, 2.6), (b-.6, 2.6), (b, 1.8), (b+.1, .3)], U, WIT, 2)


def ringen(g, x, y, R, b, r, U):
    """Een rozet die Gugel alleen met cirkels aangeeft: een ring met een knopje in het hart."""
    ring_los(g, x, y, R, b, U); g.knop(x, y, r, 'r.3+.8 r1.2 r.3+.6 k1.6+1', U+.2, WIT, 2)


def driehoekblad(g, x, y, sx, sy, k, U, cel):
    """Een waaier van bladeren in een rechthoekige driehoek met de rechte hoek op (x, y); sx en sy wijzen langs de benen, k is de schaal."""
    s = 39.5*k; K_ = Klei((min(x, x+sx*s)-cel, min(y, y+sy*s)-cel, max(x, x+sx*s)+cel, max(y, y+sy*s)+cel), cel); u, v = (K_.X-x)*sx/k-12, (K_.Y-y)*sy/k-12; p, f = np.hypot(u, v), np.arctan2(v, u); c, d = np.cos(f), np.sin(f)
    R = np.minimum(np.where(c < -.01, 10.6/np.maximum(-c, .01), 99), np.where(d < -.01, 10.6/np.maximum(-d, .01), 99)); R = np.minimum(R, np.where(c+d > .01, 13.4/np.maximum(c+d, .01), 99)); R = np.minimum(R, 25)
    n = 26; w = np.abs((f*n/(2*math.pi)) % 1-.5)*2; m = np.abs((f*n/(6*math.pi)+.17) % 1-.5)*2; R = R*(1-.1*w**2-.12*m**3); t = np.clip(p/R, 0, 1)
    h = np.where(p < R, .5+(1.2+1.4*np.sin(math.pi*np.clip(t*1.1, 0, 1)))*np.sqrt(np.clip(1-(w*.93)**2, 0, 1)), 0); hart = np.where(p < 2.5, 1.6+2*np.sqrt(np.clip(1-(p/2.5)**2, 0, 1)), 0); K_.h = k*np.maximum(h, hart); K_.klaar(g, U, WIT, .3, None, 1, 6)


def parelsnoer(g, p, diep, steek, r, uit, waar=lambda q: True, plat=.9):
    """Parels in de lijst langs de binnenkant van een vak, op `diep` van de rand; elke zijde krijgt een heel aantal."""
    P = [tuple(q) for q in krimp(p, diep).exterior.coords]
    for a, b in zip(P, P[1:]):
        n = max(1, round(math.dist(a, b)/steek))
        for i in range(n):
            q = Point(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n)
            if waar(q): bol(g, q.x, q.y, r, r, hoog=r*plat, uit=uit, mat=WIT)


def kwart(p, cx, cy): return [scale(p, i, j, origin=(cx, cy)) for i in (1, -1) for j in (1, -1)]


# ---- 1a: het plafond met ruggelings geplaatste driehoeken en een achthoekig middenvak ----
C_1 = (549, 472.7)


def fig_1a(g):
    cx, cy = C_1; U = U_1; d = lambda *P: Polygon([(cx+x, cy+y) for x, y in P]); vk = lambda w, h: box(cx-w, cy-h, cx+w, cy+h); m = lambda P: [(y, x) for x, y in P]
    hoek = kwart(box(202.8, 222.3, 292.4, 312.3), cx, cy); zij = [box(202.8, 319.9, 292.4, 2*cy-319.9)]; zij.append(scale(zij[0], -1, 1, origin=(cx, cy))); R, r = 45.2, 39.2; bx, by = (0, -169.6), (-169.6, 0)
    boven = d((-243.4, -250.7), (-3.8, -250.7), *[(bx[0]+x, bx[1]+y) for x, y in ronding(0, 0, R, 360-4.8, 180+4.8, 40)], (-3.8, -89), (-37.4, -89), (-61, -65), (-146.6, -150.6), (-82.6, -214.8), (-208.6, -214.8))
    links = d((-249.8, -245.6), (-215.4, -211), (-215.4, -81.6), (-151, -145), (-66.4, -59.8), (-89.8, -36.4), (-89.8, -3.8), *[(by[0]+x, by[1]+y) for x, y in ronding(0, 0, R, 90-4.8, -90+4.8, 40)], (-249.8, -3.8)); drie = d((-208, -207.4), (-100, -207.4), (-208, -99.6)); acht = d(*[(83/math.cos(math.pi/8)*math.cos(math.pi/8+i*math.pi/4), 83/math.cos(math.pi/8)*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)])
    rond = [schijf(cx+x, cy+y, r) for x, y in (bx, by, (0, -bx[1]), (-by[0], 0))]; veld = vk(353.4, 258); laag = [*kwart(boven, cx, cy), *kwart(links, cx, cy), *kwart(drie, cx, cy), *rond, acht]; hoog = [*hoek, *zij]
    v = g.vorm(veld); glad(g, lambda: g.vlak(v.difference(unary_union([*laag, *hoog])), U, 9, WIT)); F = [zoom(g, p, RIB_1P if i in (8, 9) else RIB_1, U) for i, p in enumerate(laag[:-1])]+[acht_1(g, acht, cx)]; H = [zoom(g, p, RIB_1V, U) for p in hoog]
    for p, u in F[:12]: glad(g, lambda: vloer(g, p, u))
    # de driehoeken met parels en een waaier van bladeren, links uitgewerkt en rechts alleen de omtrek
    for i in (0, 1): sy = 1-2*i; parelsnoer(g, kwart(drie, cx, cy)[i], 2.7, 10.4, 1.9, U-3.6, plat=1.2); driehoekblad(g, cx-188, cy-187.4*sy, 1, sy, 1, 0, .42)
    for j in (1, -1): q = d((188, -187.4*j), (148.5, -187.4*j), (188, -147.6*j)); rand_(g, q, 'r.2+.9 r.9 r.2-.5', 0, 1, WIT); g.vlak(krimp(q, 1.2), .4, 0, WIT)
    # de vier ronde vakken
    for i, (x, y) in enumerate((bx, by, (0, -bx[1]), (-by[0], 0))): p, u = F[12+i]; vloer(g, p, u); rozet(g, cx+x, cy+y, grond(P_1C, 5.2, 16.6, 2.6, 1.4), sier_1c, 18.4) if i in (1, 2) else ringen(g, cx+x, cy+y, 24, 4.4, 5.2, 0)
    # de achthoek met het grote rozet
    p, u = F[16]; vloer(g, p, u); q = scale(acht, 58.6/83, 58.6/83, origin=(cx, cy)); rand_(g, q, RAAM_1, 0, 1, WIT); links_ = lambda q: q.x < cx-1; parelsnoer(g, acht, 2.7, 8.6, 1.9, U-3.6, links_, 1.2); parelsnoer(g, q, 5.9, 7.6, 2.1, 3, links_, 1.1); rozet(g, cx, cy, grond(P_1B, 5.2, 15.4, 4, 1.6), sier_1b, 37)
    # de hoekvakken met een vierkante lijst en een rozet; de zijvakken met een verdiept paneel
    for i, (p, u) in enumerate(H[:4]):
        x, y = p.centroid.x, p.centroid.y; q = box(x-25.4, y-25.4, x+25.4, y+25.4); glad(g, lambda: vloer(g, p, u)); rand_(g, q, LIJST_1, u, 1, WIT); rozet(g, x, y, P_HOEK, sier_hoek, 16, u) if i < 2 else g.knop(x, y, 5.4, 'r.3+.8 r1.2 r.3+.6 k1.6+1', u+.2, WIT, 2)
    for p, u in H[4:]: x = p.centroid.x; q = box(x-18.6, 346, x+18.6, 2*cy-346); vloer(g, p, u, [q]); g.vlak(q, 0, 9, WIT)
    rand_om(g, veld, RIB_1, U, 9, vk(390, 293.7), 'r.5+2 h55+34 r1.4+1.6'); snede_ab(g); snede_cd(g)


def acht_1(g, p, cx):
    """De lijst van de achthoek: links met parels uitgewerkt, rechts glad."""
    for L, K in ((RIB_1P, box(0, 0, cx, 2e3)), (RIB_1, box(cx, 0, 2e3, 2e3))): r = zoom(g, p, L, U_1, K)
    return r


def rand_om(g, veld, L, U, af, A, kroon):
    """De perklijst om het plafond, het vlakke stuk zoldering erbuiten en de kroonlijst langs de muren."""
    rand_(g, veld, L, U, 0, WIT, 2); w = leden(L)[-1][0]; g.vlak(A.buffer(1, join_style=2).difference(veld.buffer(w-.4, join_style=2)), 0, af, WIT); rand_(g, A, kroon, 0, 0, WIT, 9)


# ---- Doorsneden: de lijsten van de plafonds op de schaal van de details ----
def langs(L, x, y, kant=1, k=SCH, om=0):
    """De punten van een lijst in doorsnede: vanaf (x, y) naar rechts of links, met de hoogte omhoog; `om` geeft ze in omgekeerde volgorde."""
    P = [(x+kant*u*k, y-v*k) for u, v in leden(L)]; return P[::-1] if om else P


def lig(g, P, uit=20, diep=30): return snijvlak(g, Polygon(P).buffer(0).simplify(.05), uit, diep)


def snede_ab(g):
    y0, y1 = 853, 853-VERH_1*SCH; t = 853-U_1*SCH
    lig(g, [(180, 860), (180, y0), *langs(RIB_1, 213, t, -1, om=1), *langs(RIB_1V, 229, t), (294, y1), (294, y0), (385, y0), (385, y1), *langs(RIB_1V, 450.6, t, -1, om=1), *langs(RIB_1, 466.6, t), (500, y0), (500, 860)])


def snede_cd(g):
    y0, y1 = 853, 853-VERH_1*SCH; t = 853-U_1*SCH
    lig(g, [(598, 860), (598, y0), *langs(RIB_1, 630.6, t, -1, om=1), *langs(RIB_1V, 646.6, t), *langs(LIJST_1, 694.6, y1), *langs(LIJST_1, 819.6, y1, -1, om=1), *langs(RIB_1V, 869.4, t, -1, om=1), *langs(RIB_1, 885.4, t), (918, y0), (918, 860)])


def snede_gh(g): lig(g, [(929.6, 1431), (929.6, 1424), *langs(KRUIS_2, 966-9.2*SCH, 1424), (1004.6, 1424), (1004.6, 1431)])


def snede_ik(g): y = 1472; t = y-VERH_2*SCH; w = leden(PANEEL_2)[-1][0]*SCH; lig(g, [(900, 1478), (900, y), *langs(PANEEL_2, 912.6+w, t, -1, om=1), *langs(PANEEL_2, 1020.6-w, t), (1035, y), (1035, 1478)])


def snede_ef(g):
    """Van paneel (onder) tot kroonlijst (boven): links de lijsten van onderen gezien, rechts de doorsnede."""
    k = SCH; v = VERH_2*k; w = leden(PANEEL_2)[-1][0]*k; q = leden(PERK_2)[-1][0]*k; K = box(902, 1152, 990, 1388); lijst_ = lambda y, L, u: knip_rand(g, box(500, y, 1500, 9e3), [(a*k, b*k) for a, b in leden(L)], u, K, WIT, 2)
    b = lambda y0, y1, u: g.vlak(box(902, y0, 990, y1), u, 9, WIT)
    b(1152, 1168.4, 0); b(1168.4, 1197.6, v); b(1197.6, 1200, 0); om = [(leden(PERK_2)[-1][0]-a, c) for a, c in leden(PERK_2)[::-1]]; knip_rand(g, box(500, 1199.6, 1500, 9e3), [(a*k, c*k) for a, c in om], v, K, WIT, 9); b(1199.6+q-.4, 1246, v); b(1246, 1317, 0); b(1317, 1339.6, v); lijst_(1339.4, PANEEL_2P, v); b(1339.4+w-.4, 1388, 0)
    for i in range(5): bol(g, 912.2+18.2*i, 1361.6, 5.2, 5.2, hoog=6.4, uit=6.6, mat=WIT)
    x = 1011; op = lambda P: [(x-h, y) for y, h in P]; P = op([(1152, 0), (1168.4, 0), (1168.4, v), (1197.6, v), (1197.6, 0)])+op([(1199.6+a*k, v+c*k) for a, c in om])+op([(1246, v), (1246, 0), (1317, 0), (1317, v)])+op([(1339.4+a*k, v+c*k) for a, c in leden(PANEEL_2P)])+[(x, 1388), (1023.4, 1388), (1023.4, 1152)]; lig(g, P, 20, 9)


def terzijde(g, cx, X, u, doe, kant=1):
    """Teken een stuk zoldering van onderen en zet het op zijn kant: het vlak van de zoldering komt op X en kijkt naar rechts (of met kant -1 naar links); wat achter de snede door cx ligt loopt naar achteren."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); g.b.d.append({'g': w.d, 'm': [0, -kant, 0, X, kant, 0, 0, round(-kant*cx-u, 2), 0, 0, 1, 0]})


def omtrek(P, X, Y, k=SCH, kant=1): return [(X+kant*h*k, Y-r*k) for r, h in P[::-1]]+[(X+kant*h*k, Y+r*k) for r, h in P[1:]]


# ---- 1b, 1c, 1d: de rozetten en het blad van plafond 1 ----
def helft_1b(g, cel, w=105.2, dik=4.4):
    """De rechterhelft van het rozet met het stuk van het achthoekige raam erboven en eronder."""
    x, y, k = 96.8, 1016.4, SCH; K = box(x, 862, x+w, 1171); g.vlak(K, 0, dik, WIT); a = 58.4*k; c = a/math.cos(math.pi/8); q = Polygon([(x+c*math.cos(math.pi/8+i*math.pi/4), y+c*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)]); knip_rand(g, q, [(u*k, v*k) for u, v in leden(RAAM_1)], 0, K, WIT, 2)
    rozet(g, x, y, grond(P_1B, 5.2, 15.4, 4, 1.6), sier_1b, 37, 0, k, cel, 2); P = [tuple(p) for p in krimp(q, 14.6).exterior.coords]; Q = [tuple(p) for p in krimp(q, 26).exterior.coords]
    for A, B in zip(P, P[1:]):                                         # eieren met bladeren ertussen, een blad op elke hoek
        L = math.dist(A, B); e = ((B[0]-A[0])/L, (B[1]-A[1])/L); draai = math.degrees(math.atan2(e[1], e[0]))
        for s, soort in ((-48, 1), (-36, 0), (-24, 1), (-12, 0), (0, 1), (12, 0), (24, 1), (36, 0), (48, 1), (L/2, 0)):
            t = L/2+s; p = (A[0]+e[0]*t, A[1]+e[1]*t)
            if x+4 < p[0] < x+w-6 and t > 6: bol(g, *p, 5 if soort else 2, 6.2, hoog=5.6 if soort else 4, uit=6.8, mat=WIT, draai=draai)
    for A, B in zip(Q, Q[1:]):
        L = math.dist(A, B); n = round(L/7.6)
        for i in range(n): p = (A[0]+(B[0]-A[0])*(i+.5)/n, A[1]+(B[1]-A[1])*(i+.5)/n); x+3 < p[0] < x+w-3 and bol(g, *p, 2.2, 2.2, hoog=1.8, uit=3.4, mat=WIT)


def fig_1b(g):
    helft_1b(g, .95); L = [(58.4-u, v) for u, v in leden(RAAM_1)][::-1]; X, Y = 65.4, 1016.4; P = [*P_1B, (42.7, 0), *L, (62.4, 0)]
    g.vlak(Polygon(omtrek(P, X, Y)+[(60.6, Y+62.4*SCH), (60.6, Y-62.4*SCH)]).buffer(0).simplify(.08), 12, -9.6, BETON); terzijde(g, 96.8, X, 9.5, lambda q: helft_1b(q, 1.5, 52))


def helft_1c(g, cel): x, y, k = 95.6, 1257.6, SCH; g.vlak(schijf(x, y, 25*k).intersection(box(x, 1180, 160, 1330)), 0, 4.4, WIT); rozet(g, x, y, grond(P_1C, 5.2, 16.6, 2.6, 1.4), sier_1c, 18.4, 0, k, cel, 2)


def fig_1c(g):
    helft_1c(g, .7); X, Y = 65.4, 1257.6
    g.vlak(Polygon(omtrek([*P_1C, (23.7, 0), (27, 0)], X, Y)+[(60.6, Y+27*SCH), (60.6, Y-27*SCH)]).buffer(0).simplify(.08), 12, -9.6, BETON); terzijde(g, 95.6, X, 9.5, lambda q: helft_1c(q, 1.1))


def fig_1d(g): P = Polygon([(175.6, 1460.8), (77.8, 1460.8), (175.6, 1361.4)]); g.vlak(P, 0, 9, WIT); rand_(g, P, 'r.3+1.6 r1.2 r.4-1', 0, 1, WIT); g.vlak(krimp(P, 1.8), .6, 0, WIT); driehoekblad(g, 175.6, 1460.8, -1, -1, 2.47, .6, .62)


# ---- 2a, 2b: het plafond met een vierpas in het midden ----
C_2 = (548.5, 1173.2)


def fig_2a(g):
    cx, cy = C_2; d = lambda *P: Polygon([(cx+x, cy+y) for x, y in P]); vk = lambda w, h: box(cx-w, cy-h, cx+w, cy+h); V = VERH_2; veld = vk(252.6, 214.4)
    hoek = kwart(d((-206.4, -206.4), (-7.4, -206.4), (-7.4, -137.4), (-59.4, -137.4), (-137.2, -59.6), (-137.2, -7.8), (-206.4, -7.8)), cx, cy); a, b = 122.8, 50.9; acht = d((-b, -a), (b, -a), (a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b)); rx, ry = -229.4, -106.6
    strook = box(cx-244, cy-206, cx-214.8, cy-7.8); gat = schijf(cx+rx, cy+ry, 21.6); stuk = [w for q in delen(strook.difference(gat)) for w in kwart(q, cx, cy)]; rondje = [schijf(cx+i*rx, cy+j*ry, 14.6) for i in (1, -1) for j in (1, -1)]
    g.vlak(veld.difference(unary_union([*hoek, acht, *stuk, *rondje])), V, 9, WIT); [g.vlak(q, 0, 9, WIT) for q in [*stuk, *rondje]]; F = [zoom(g, p, PANEEL_2P if i < 2 else PANEEL_2, V) for i, p in enumerate(hoek)]
    for L, K in ((PANEEL_2P, box(0, 0, cx, 2e3)), (PANEEL_2, box(cx, 0, 2e3, 2e3))): r = zoom(g, acht, L, V, K)
    F.append(r)
    for p, u in F: glad(g, lambda: vloer(g, p, u))
    links = lambda q: q.x < cx-1
    for p in [*hoek[:2], acht]: parelsnoer(g, p, 9.5, 7.35, 2, 2.9, links, 1.2)
    # de hoekpanelen: een rozet en twee dunne velden eromheen
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        x, y = cx-142*sx, cy-142*sy; rozet(g, x, y, P_2A, sier_2a, 17) if i < 2 else [ringen(g, x, y, 29.6, 2.4, 5.2, 0), ring_los(g, x, y, 23.8, 3.6, 0)]
        for q in (Polygon([(0, -29), (72, -29), (0, 43)]), Polygon([(-29, 0), (-29, 72), (43, 0)])): q = q.difference(schijf(0, 0, 38.6)); q = max(delen(q), key=lambda e: e.area); q = Polygon([(x+sx*a, y+sy*b) for a, b in q.exterior.coords]); g.vlak(q, .9, 0, WIT)
        x, y = cx+rx*sx, cy+ry*sy; rozet(g, x, y, P_KLEIN, sier_klein, 12) if i < 2 else ring_los(g, x, y, 14.3, 2, 0)
    # de vierpas om het middelrozet
    T = lambda s, r: unary_union([vk(s, s), *[schijf(cx+56.4*i, cy+56.4*j, r) for i, j in ((0, 1), (1, 0), (0, -1), (-1, 0))]]); rand_(g, T(71.2, 43.6), KRUIS_2, 0, 1, WIT); g.vlak(vk(42.2, 42.2), .9, 0, WIT); rozet(g, cx, cy, grond(P_2B, 4.5, 13.4, 3.6, 1.4), sier_2b, 39, .4); parelkrans(g, cx, cy, 30.7, 46, 1, 6.8)
    A = vk(274.2, 236); g.vlak(A.difference(vk(263.4, 225.2)), V, 9, WIT); rand_(g, veld, PERK_2, V, 0, WIT, 9); g.vlak(vk(304, 265.6).difference(krimp(A, .4)), 0, 9, WIT); g.vlak(vk(264, 225.8).difference(vk(262, 223.8)), 0, 9, WIT); rand_(g, vk(303.2, 264.8), 'r.5+2 h35+24 r1.2+1.4', 0, 0, WIT, 9); snede_ef(g); snede_gh(g); snede_ik(g)


def parelkrans(g, x, y, R, n, r, uit, half=0):
    for i in range(n):
        a = 2*math.pi*(i+.5)/n
        if not half or math.sin(a)*half > .04: bol(g, x+R*math.sin(a), y-R*math.cos(a), r, r, hoog=r*.9, uit=uit, mat=WIT)


def helft_2b(g, cel, w=104): x, y, k = 1000, 1016.4, SCH; g.vlak(box(x-w, 913, x, 1120), 0, 4.4, WIT); rozet(g, x, y, grond(P_2B, 4.5, 13.4, 3.6, 1.4), sier_2b, 39, 0, k, cel, -1); parelkrans(g, x, y, 30.7*k, 46, 2.4, 6.6*k, -1)


def fig_2b(g):
    helft_2b(g, .85); X, Y = 1032.4, 1016.4
    g.vlak(Polygon(omtrek([*P_2B, (42, 0), (46.6, 0)], X, Y, SCH, -1)+[(1039, Y+46.6*SCH), (1039, Y-46.6*SCH)]).buffer(0).simplify(.08), 12, -9.6, BETON); terzijde(g, 1000, X, 9.5, lambda q: helft_2b(q, 1.4, 52), -1)


@blad(B_68, 'Stuczolderingen met ribben', (12, -58), 1570, ligt=-1)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1b, fig_1c, fig_1d, fig_2a, fig_2b): f(g)
