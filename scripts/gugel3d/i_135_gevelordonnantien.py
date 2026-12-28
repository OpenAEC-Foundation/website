"""Gugel, plaat III.39: gevelordonnantiën. Tien huizen met verschillend ingedeelde gevels, van een vlakke villa tot een landhuis met toren.

Elk huis is een heel gebouw: de voorgevel volgt de plaat, de zijgevels en de achtergevel herhalen de indeling, het dak loopt naar achteren door. De diepte
staat niet op de plaat en is gekozen. De hulpfuncties bovenaan zijn voor hele gebouwen: `ring` legt een lijst om een plattegrond, `om` tekent de andere gevels."""
from i_59_verschillende_vloeren import *
from i_12_dakvensters import opvlak
from i_118_musea import ligger, massa
from i_161_tuinhuis import bk, dakschild, houtnet, leidak, dakrib, lig, los_kopie, romp, schaal_, spits_h, straal, stenen_h, trap_h, vakwand, veer_h, venster_h, wandvlak, zadeldak_h
from loof import bol, steel
from shapely.affinity import translate as schuif_

B_135 = '169L'


# ---- Hulpfuncties voor hele gebouwen ----
def doos(x0, x1, D, u=0.):
    """Een rechthoekige plattegrond als punten (x, uit): voor links, voor rechts, achter rechts, achter links."""
    return [(x0, u), (x1, u), (x1, -D), (x0, -D)]


def ring(g, V, onder, leden_, mat=N, w=0., zak=4., dicht=1):
    """Een lijst om de plattegrond V, met verstek op de hoeken, van `onder` omhoog; geeft de bovenkant. Met dicht=0 is V een open lijn van links naar rechts."""
    q = leden(leden_, w) if isinstance(leden_, str) else leden_; d = [(v, g.H-onder+u) for u, v in q]; i = min(v for v, _ in d)-zak; d += [(i, d[-1][1]), (i, d[0][1])]; d = [e for j, e in enumerate(d) if math.dist(e, d[j-1]) > .01]
    g.zet(mat, 5, [round(v, 2) for x, u in V[::-1] for v in (x, -u)], dicht, [round(v, 2) for e in d for v in e]); return onder-q[-1][0]


def om(g, V, doe, welke=(1, 2, 3)):
    """De andere gevels van een plattegrond: doe(h, lengte, nummer), van buiten gezien van links naar rechts; 1 rechts, 2 achter, 3 links."""
    for i in welke: wandvlak(g, V[i], V[(i+1) % len(V)], lambda h, l, i=i: doe(h, l, i))


def rijen(h, a, e, y0, y1, n, u, mat=N, voeg=.7, gaten=(), d=2., verloop=0.):
    """Een muurstuk of pilaster van doorgaande lagen met lintvoegen; `verloop` laat elke laag naar beneden verder uitspringen."""
    s = (y1-y0)/n
    for i in range(n): k = verloop*(i+.5)/n; bk(h, (a-k, y0+i*s+voeg/2, e+k, y0+(i+1)*s-voeg/2), u+k, u-d, mat, gaten)
    bk(h, (a+.4, y0, e-.4, y1), u-voeg*.8, u-d-.3, MORTEL if mat != N else N, gaten)


def blokwerk(h, vak, n, kop, u=0., gaten=(), mat=N, voeg=.8, d=4.):
    """Een muur van blokken in verband met zichtbare voegen; het muurvlak ligt op u en is d dik."""
    x0, y0, x1, y1 = vak; s = (y1-y0)/n; G = unary_union([h.vorm(v) for v in gaten]) if gaten else Polygon()
    for i in range(n):
        k = max(2, round((x1-x0)/kop)); b = (x1-x0)/k; X = [x0, *[x0+b*(j+(.5 if i % 2 else 1)) for j in range(k if i % 2 else k-1)], x1]
        for a, e in zip(X, X[1:]):
            for q in delen(box(a+(voeg/2 if a > x0 else 0), y0+i*s+voeg/2, e-(voeg/2 if e < x1 else 0), y0+(i+1)*s-voeg/2).difference(G)): q.area > .12*b*s and bk(h, q, u, u-d, mat)
    bk(h, box(x0+.2, y0, x1-.2, y1), u-.7, u-d+.2, MORTEL, [G])


def raam_(h, v, u=0., nx=2, ny=3, rand=2., op=.9, mat=N, dorpel=1.4, kozijn=HOUT, zak=1.6, st=1.2, roe=.6, onder=0):
    """Een raam met een vlakke omlijsting en een dorpel; geeft de opening terug."""
    q = h.vorm(v); x0, y0, x1, y1 = q.bounds; venster_h(h, q, nx, ny, u-zak, 2.2, st, roe, kozijn)
    if rand:
        r = q.buffer(rand, join_style=2); r = r if onder else r.intersection(box(x0-99, 0, x1+99, y1)); bk(h, r, u+op, u-1, mat, [q]); bk(h, q.buffer(rand*.45, join_style=2).intersection(box(x0-99, 0, x1+99, y1+(rand*.45 if onder else 0))), u+op+.5, u-1, mat, [q])
    if dorpel: bk(h, (x0-rand-1, y1, x1+rand+1, y1+dorpel), u+op+1, u-1.5, mat)
    return q


def boograam(h, c, r, onder, geb, u=0., nx=2, ny=None, boog='r1.2+.9 r2+.5 r1+.7', mat=N, kozijn=HOUT, imp=0., top=None, zak=1.6, glas=1, st=1.2, voet=None, sluit=0.):
    """Een opening met een halve cirkel, archivolt, zo nodig een impost van hoogte `imp` en een sluitsteen; geeft de opening terug."""
    q = poort(c-r, c+r, onder, geb, top)
    if glas: venster_h(h, q, nx, ny if ny is not None else [geb], u-zak, 2.2, st, .6, kozijn)
    if boog:
        if top is None: h.boog(c, geb, r, boog, u, mat=mat, zak=.8, onder=voet)
        else: h.lijst([p for p in list(q.exterior.coords)[1:-2]][::-1], boog, u, 0, mat, .8)
    if imp: b = leden(boog)[-1][0]+.8 if boog else 3; [bk(h, (min(a, e), geb, max(a, e), geb+imp), u+2.1, u-1, mat) for a, e in ((c-r+.01, c-r-b), (c+r-.01, c+r+b))]
    if sluit: h.vlak([(c-sluit*.62, geb-r-sluit*1.5), (c+sluit*.62, geb-r-sluit*1.5), (c+sluit*.42, geb-r+.3), (c-sluit*.42, geb-r+.3)], u+2.6, 1-u, mat)
    return q


def kapje(h, x0, x1, onder, leden_, u=0., mat=N, diep=3.):
    """Een kroonlijstje boven een venster of deur; geeft de bovenkant."""
    d = diep-min(u, 0); return ring(h, [(x0, -d), (x0, u), (x1, u), (x1, -d)], onder, leden_, mat, 0, min(u+d, (x1-x0)/2)-.3, 0)


def pil(h, x0, x1, onder, top, u, d=2., mat=N, voet=2.4, kap=2.6, groef=0):
    """Een kleine pilaster: plint, schacht, hals en dekplaat, u voor de muur."""
    bk(h, (x0, top+kap-.05, x1, onder-voet+.05), u, u-d, mat); bk(h, (x0-.7, onder-voet, x1+.7, onder), u+.7, u-d, mat); bk(h, (x0-.35, onder-voet*1.45, x1+.35, onder-voet), u+.35, u-d, mat)
    bk(h, (x0-.4, top+kap*.45, x1+.4, top+kap), u+.4, u-d, mat); bk(h, (x0-.9, top, x1+.9, top+kap*.45), u+.9, u-d, mat)
    if groef: [bk(h, (x0+(x1-x0)*(i+.5)/groef-.25, top+kap+1.4, x0+(x1-x0)*(i+.5)/groef+.25, onder-voet*1.45-1), u+.25, u-.2, mat) for i in range(groef)]


def zuiltje(g, x, onder, top, r, u, mat=N, blok=1., voet=1.):
    """Een kleine ronde zuil met plint, voet, schacht en kapiteel."""
    h = onder-top; b = r*1.45*blok; bk(g, (x-b, onder-r*.7, x+b, onder), u+b, u-b, mat); bk(g, (x-b, top, x+b, top+r*.6), u+b, u-b, mat); t, o = g.H-top-r*.6, g.H-onder+r*.7
    p = [(0, o), (r*1.4, o), (r*1.4, o+r*.35), (r*1.12, o+r*.6), (r*1.2, o+r*.9), (r, o+r*1.1), (r, o+h*.35), (r*.84, t-r*1.1), (r*1.05, t-r*.95), (r*.86, t-r*.7), (r*1.3, t), (0, t)]
    g.zet(mat, 6, round(x, 2), round(-u, 2), [round(v, 2) for q in p for v in q])


def balus(h, x0, x1, y0, y1, posten=(), steek=2.7, u=0., d=4., mat=N, dik=0., boven=.2, onder=.18, vak=0):
    """Een balustrade van y0 (boven) tot y1 (onder) met pijlers (xa, xb) en balusters ertussen; met vak=1 dichte vakken met een paneel."""
    H_ = y1-y0; a, b = y0+H_*boven, y1-H_*onder; bk(h, (x0, y0, x1, a), u+.5, u-d-.5, mat); bk(h, (x0, b, x1, y1), u+.3, u-d-.3, mat); P = sorted(posten)
    for p, q in P: bk(h, (p, a-.1, q, b+.1), u+.1, u-d-.1, mat); q-p > 5 and bk(h, box(p, a, q, b).buffer(-1.4, join_style=2), u+.5, u-.2, mat)
    X = [x0, *[v for q in P for v in q], x1]; k = b-a; r = dik or min(1.05, steek*.38)
    for p, q in zip(X[::2], X[1::2]):
        if q-p < steek*.9: continue
        if vak: bk(h, (p, a-.1, q, b+.1), u-.8, u-d+.8, mat); bk(h, box(p, a, q, b).buffer(-1.2, join_style=2), u-.1, u-1.2, mat); continue
        n = max(1, round((q-p)/steek))
        for i in range(n): x = p+(q-p)*(i+.5)/n; z = h.H-b; h.zet(mat, 6, round(x, 2), round(d/2-u, 2), [round(v, 2) for w in ((0, 0), (.8, 0), (.8, .1), (.45, .18), (1, .4), (.42, .74), (.42, .84), (.8, .9), (.8, 1), (0, 1)) for v in (w[0]*r, z+w[1]*k)])


def beeldje(g, x, voet, h, u, kant=1, mat=N, sokkel=0.):
    """Een klein staand beeld: gewaad, romp, hoofd en armen; met `sokkel` op een blokje van die hoogte."""
    if sokkel: bk(g, (x-h*.17, voet-sokkel, x+h*.17, voet), u+h*.17, u-h*.17, mat); voet -= sokkel
    z = g.H-voet; g.zet(mat, 6, round(x, 2), round(-u, 2), [round(v, 2) for r, t in ((0, 0), (.15, 0), (.135, .06), (.115, .3), (.125, .47), (.095, .6), (.13, .74), (.12, .8), (.045, .84), (.04, .87), (0, .87)) for v in (r*h, z+t*h)])
    draaisel(g, x, u, [(h*(.004+.066*math.sin(math.pi*i/8)), voet-h*(.93+.075*math.cos(math.pi*i/8))) for i in range(9)], mat)
    steel(g, [(x-kant*h*.115, voet-h*.77), (x-kant*h*.2, voet-h*.62), (x-kant*h*.1, voet-h*.5)], h*.04, h*.028, u+h*.03, 1.2, mat); steel(g, [(x+kant*h*.115, voet-h*.77), (x+kant*h*.21, voet-h*.66), (x+kant*h*.2, voet-h*.88)], h*.04, h*.026, u+h*.03, 1.2, mat)
    [steel(g, [(x+s*h*.03, voet-h*.52), (x+s*h*.07, voet-h*.05)], h*.022, h*.03, u+h*.1, 1, mat) for s in (-1.4, .1, 1.3)]


def draaisel(g, x, u, P, mat=N, n=None):
    """Draaiwerk uit punten (straal, y) van boven naar beneden; met n een veelhoek."""
    if n: romp(g, x, n, P, mat, 0, u); return
    q = [(0, P[-1][1]), *P[::-1], (0, P[0][1])]; g.zet(mat, 6, round(x, 2), round(-u, 2), [round(v, 2) for r, y in q for v in (r, g.H-y)])


def vaas_(g, x, voet, h, u, mat=N):
    """Een tuinvaas op een voetje."""
    draaisel(g, x, u, [(r*h, voet-t*h) for r, t in ((.0, 1), (.36, 1), (.4, .94), (.33, .88), (.3, .6), (.16, .34), (.1, .24), (.12, .16), (.24, .1), (.24, 0))], mat)


def naaldje(g, x, voet, h, u, b, mat=N):
    """Een vierkante naald op bollen en een blokje."""
    draaisel(g, x, u, [(.05, voet-h), (b*.3, voet-h*.46)], mat, 4); draaisel(g, x, u, [(b*.12, voet-h*.5), (b*.42, voet-h*.41), (b*.15, voet-h*.33), (b*.44, voet-h*.26), (b*.2, voet-h*.18), (b*.2, voet-h*.14)], mat); lig(g, x-b*.5, x+b*.5, u+b*.5, u-b*.5, voet-h*.16, voet, mat)


def spies(g, x, voet, top, u, r=.55, knoppen=(), mat=STAAL):
    """Een ijzeren piron: een spitse staaf met knoppen (y, straal)."""
    draaisel(g, x, u, [(.08, top), (r, voet)], mat); [draaisel(g, x, u, [(.1, y-k), (k*.7, y-k*.7), (k, y), (k*.7, y+k*.7), (.1, y+k)], mat) for y, k in knoppen]


def schilddak(g, voet, y, nok, yn, b=6.5, h=5., mat=LEI, vorm='recht', dik=2., kepers=LOOD, plat_=LOOD, r=1.1, leien_=1):
    """Een schilddak of afgeknotte kap: voet en nok zijn (x0, x1, uit voor, uit achter) op de hoogten y en yn."""
    (x0, x1, v, a), (p, q, m, k) = voet, nok; A = [(x0, v), (x1, v), (x1, a), (x0, a)]; E = [(p, m), (q, m), (q, k), (p, k)]
    for i in range(4):
        j = (i+1) % 4; P = [(*A[i], y), (*A[j], y), (*E[j], yn), (*E[i], yn)]; P = [e for n, e in enumerate(P) if e != P[n-1]]
        if len(P) > 2: dakschild(g, P, b if leien_ else 0, h, mat, vorm, dik)
        if kepers: ligger(g, (A[i][0], -A[i][1], y-.3), (E[i][0], -E[i][1], yn-.3), r, r, kepers)
        if kepers and E[i] != E[j]: ligger(g, (E[i][0], -E[i][1], yn-.3), (E[j][0], -E[j][1], yn-.3), r, r, kepers)
    if q-p > .5 and m-k > .5 and plat_: lig(g, p, q, m, k, yn-.2, yn+1.4, plat_)


def leien_kleur(g, P, b, h, kies, dik=2.):
    """Een dakvlak met leien in kleuren: kies(x, afstand vanaf de voet) geeft het materiaal per lei."""
    def doe(q, f):
        v = Polygon([f(p) for p in P]).buffer(0); q.vlak(v, 0, dik, LEI); a, t, c, e = v.bounds; n = math.ceil((e-t)/h)
        for j in range(n):
            y = e-j*h; x = math.floor(a/b)*b-(b/2 if j % 2 else 0); L = {}
            while x < c:                                                 # leien van een kleur naast elkaar vormen een stuk
                k, x1 = kies(x+b/2, j*h+h/2), x+b
                while x1 < c and kies(x1+b/2, j*h+h/2) == k: x1 += b
                L.setdefault(k, []).append(box(x, y-h+.2, x1, y)); x = x1
            for m, w in L.items():
                for s in w:
                    for d in delen(s.intersection(v)): d.area > .3 and bk(q, d, .5, -.3, m)
    opvlak(g, P, doe)


def vloeren(g, x0, x1, D, ys, u=0., mat=HOUT):
    """Vloeren binnen de muren, zodat de verdiepingen dicht zijn."""
    for y in ys: lig(g, x0+4.4, x1-4.4, u-4.4, -D+4.4, y, y+1.6, mat)


def schoorsteen_(g, x, u, b, d, y0, y1, mat=BAK, kop=None, uit=1.2):
    """Een schoorsteen van y0 (boven) tot y1, met een geprofileerde kop."""
    lig(g, x-b/2, x+b/2, u+d/2, u-d/2, y0+1, y1, mat); V = [(x-b/2, u+d/2), (x+b/2, u+d/2), (x+b/2, u-d/2), (x-b/2, u-d/2)]; ring(g, V, y0+(kop or 5), f'r{(kop or 5)*.3:.2f}+{uit*.4:.2f} o{(kop or 5)*.4:.2f}+{uit*.6:.2f} r{(kop or 5)*.3:.2f}', N, zak=2); lig(g, x-b/2+1, x+b/2-1, u+d/2-1, u-d/2+1, y0-.3, y0+1.4, ZWART)


def fronton_(h, x0, x1, y, top, u, dik=3., mat=N, veld=None, d=3., over=1.2):
    """Een klein driehoekig fronton op een lijst: de schuine lijsten met hun eigen dikte en het timpaan erachter."""
    c = (x0+x1)/2; k = (y-top)/(c-x0); bk(h, [(x0, y), (c, top), (x1, y), (x1-dik/k*1.02, y), (c, top+dik*1.02), (x0+dik/k*1.02, y)], u, u-d, mat); bk(h, [(x0-over, y-.2), (c, top-dik*.35-over*k*.2), (x1+over, y-.2), (x1+over*.2, y+dik*.05), (c, top+dik*.4), (x0-over*.2, y+dik*.05)], u+over, u-d, mat)
    bk(h, [(x0+1, y+.1), (c, top+1), (x1-1, y+.1)], u-1.6 if veld is None else veld, u-d, mat)


def sierwerk(B, naam, vak, dun=.3, klein=.5, wis=(), niveau=.6, tol=.12):
    """De getekende versiering in een vak van de plaat als vlak, om opgelegd uit te snijden."""
    return massa(B, naam, vak, dun, klein, tol, wis, niveau=niveau)


# ---- 1: vlakke villa met sgraffito en blokwerk ----
def fig_1(g):
    x0, x1, c, D = 114., 364., 239., 170.; V = doos(x0, x1, D); P = sierwerk(B_135, 'sgraffito 1', (128, 206, 350, 262), wis=[(150, 216.6, 183, 262), (222.4, 216.6, 255.4, 262), (294, 216.6, 327, 262)]); F = sierwerk(B_135, 'fries 1', (128, 267.4, 350, 278.4), wis=[(224, 262, 254, 279)])

    def gevel(h, a, e, assen, hoofd=0):
        onder = [box(m-11, 300, m+11, 339) for m in assen if not (hoofd and m == c)]; keld = [box(m-9.6, 362, m+9.6, 382) for m in assen if not (hoofd and m == c)]; boven = [box(m-10.5, 225, m+10.5, 263) for m in assen]; deur = [poort(c-13, c+13, 354, 309)] if hoofd else []
        i = 0 if hoofd else .3; blokwerk(h, (a+i, 285, e-i, 354), 11, 14.5, 0, onder+deur); bk(h, (a+i, 200, e-i, 285.2), 0, -4, N, boven)
        for n in range(4): k = 4.4-1.0*n; blokwerk(h, (a-k if hoofd else a, 382-(n+1)*5.2, e+k if hoofd else e, 382-n*5.2), 1, 15+n, k, keld, d=k+4)
        for v in onder: raam_(h, v, 0, 2, 3, 3.6, 1.2, dorpel=0); x, _, z, _ = v.bounds; kapje(h, x-4.4, z+4.4, 296.4, 'r2.6+1.6 o2+1.6 r1.6+1.2 z1.6+.8'); bk(h, (x-4.6, 339, z+4.6, 341.6), 3, -1, N); bk(h, (x-3.6, 341.6, z+3.6, 344.4), 2, -1, N); [bk(h, (p, 344.4, p+4, 353), 1.6, -1, N) for p in (x-3.6, z-.4)]
        for v in boven: raam_(h, v, 0, 2, 3, 4, 1.4, dorpel=0)
        for v in keld: venster_h(h, v, 3, 1, 1, 2, 1, .7, STAAL)
        for p, q in ((a, a+13), (e-13, e)): rijen(h, p, q, 205, 263, 10, 1); rijen(h, p, q, 267, 279, 2, 1)
        return boven

    gevel(g, x0, x1, (167, c, 311), 1); bk(g, P, .4, -.6, LEI, klein=.15); bk(g, F, .4, -.6, LEI, klein=.15); m = P.intersection(box(183.2, 206, 222.2, 262)); f = F.intersection(box(184, 267, 222, 279))

    def zij(h, l, i):
        A = (36, 85, 134) if i != 2 else (53, c-x0, 197); gevel(h, 0, l, A)
        for p, q in zip(A, A[1:]): [bk(h, schuif_(w, (p+q)/2-202.7), .4, -.6, LEI, klein=.15) for w in (m, f)]
    om(g, V, zij)
    ring(g, V, 361.6, 'r2.6+4 r1-.8 o3-1.4 r1.4-1'); ring(g, V, 285, 'r1.4+1 o2+1.4 r1.6+.8 p1.2-1'); ring(g, V, 267.4, 'r1+.8 o1.8+1.2 r1.6+.6'); y = ring(g, V, 204.4, 'r3.6+1.2 o2.6+2 r1.6+.8 r3+3.4 z3+1.6'); lig(g, x0-6, x1+6, 6, -D-6, y+.2, y+3, LOOD); vloeren(g, x0, x1, D, (354, 281))
    # balustrade met beelden op de hoeken
    for h, a, e, p in ((g, x0, x1, [(156, 160), (192, 206), (236.6, 241.4), (272, 286), (318, 322)]),): balus(h, a+13, e-13, 176, y, p, 2.7, 0)
    om(g, V, lambda h, l, i: balus(h, 13, l-13, 176, y, [(l*k-3, l*k+3) for k in ((.28, .5, .72) if i != 2 else (.2, .35, .5, .65, .8))], 2.7, 0))
    for x, s in ((x0+6.5, 1), (x1-6.5, -1)):
        for u in (-6.5, 6.5-D): lig(g, x-6.5, x+6.5, u+6.5, u-6.5, 178, y, N); lig(g, x-7.4, x+7.4, u+7.4, u-7.4, 174.6, 178, N); beeldje(g, x, 174.6, 27.6, u, s)
    # het portaal: pilasters, boogdeur en fronton, met een stoep tussen twee kandelabers
    for s in (-1, 1): m = c+s*19.6; pil(g, m-5, m+5, 353, 292.6, 5.5, 6, voet=4, kap=4, groef=3); bk(g, poort(c-24, c+24, 353, 292.6, 292).intersection(box(c-24, 292, c, 354) if s < 0 else box(c, 292, c+24, 354)).difference(poort(c-13, c+13, 354, 309)), 1.6, -1, N)
    g.boog(c, 309, 13, 'r1.4+1 o1.6+1 r1+.6', 1.6, zak=.6); bk(g, (c-24.6, 286, c+24.6, 292.6), 6.4, -1, N); t = kapje(g, c-24.6, c+24.6, 286, 'o1.6+1.4 r1.6+1.6 z1.4+.8', 6.4); fronton_(g, c-28, c+28, t, 267.6, 8.6, 3, d=9); q = poort(c-13, c+13, 354, 309); venster_h(g, q, 2, [309, 338], -2, 2.4, 1.6, 1.4, HOUT)
    trap_h(g, c-25.6, c+25.6, 0, 354, 382, 10, 3.4, N)
    for s in (-1, 1):
        x = c+s*31.6; lig(g, x-5.6, x+5.6, 28, 0, 358, 377, N); lig(g, x-6.6, x+6.6, 29, 0, 377, 382, N); lig(g, x-6.8, x+6.8, 29.2, 0, 353.6, 358, N); g.paneel((x-3.4, 361, x+3.4, 374), 'o1.2+.8', 28)
        draaisel(g, x, 21, [(.1, 313), (2.2, 315.6), (2.4, 318), (1, 320), (1.4, 322), (.8, 324), (1, 333), (2.6, 338), (2.8, 341), (1.2, 344), (1.6, 346), (3.4, 351), (3.8, 353.8)], BRONS)


def fig_2(g):
    x0, x1, c, D = 391.4, 621.6, 506.5, 124.; V = doos(x0, x1, D); W = doos(x0-1.4, x1+1.4, D+1.4, 1.4); lis = ((459.6, 469.4), (543.6, 553.4))

    def oor(h, v, r, u=0.):
        """Een vlakke omlijsting met oren op de hoeken."""
        a, t, e, b = h.vorm(v).bounds; q = unary_union([box(a-r, t-r, e+r, b+r), *[box(x-1.6, y-1.4, x+1.6, y+1.4) for x in (a-r, e+r) for y in (t-r+.6, b+r-.6)]]); bk(h, q, u+1.6, u-1, N, [v]); bk(h, box(a, t, e, b).buffer(r*.4, join_style=2), u+2.3, u-1, N, [v])

    def gevel(h, a, e, assen, hoofd=0):
        i = 0 if hoofd else .3; groot = [box(m-9, 312, m+9, 344) for m in assen]; klein = [box(m-9, 272.6, m+9, 278) for m in assen]; G = [*groot, *klein]
        if hoofd: G += [box(c-11, 328, c+11, 372), box(c-10, 288, c+10, 297), box(476.6, 326, 481.6, 338), box(2*c-481.6, 326, 2*c-476.6, 338)]
        rijen(h, a+i, e-i, 279, 360.6, 13, 0, N, .7, G, 4); bk(h, (a+i, 250, e-i, 279.2), 0, -4, N, G)
        for v in groot: oor(h, v, 4.2); venster_h(h, v, 2, 3, -1.6, 2.2, 1.2, .6, HOUT)
        for v in klein: oor(h, v, 4.2, 1.2); venster_h(h, v, 3, 1, 2.6, 2.4, 1, .6, HOUT)
        n = round((e-a)/19); w = (e-a)/n                                 # de plint met liggende vakken
        for j in range(n): x = a+j*w; hoofd and abs(x+w/2-c) < 22 or h.paneel((x+2, 364.4, x+w-2, 370), 'o1+.8', 1.4)
        for p, q in ((a, a+11), (e-11, e)): bk(h, (p, 258, q, 360.6), 1.2, -.3, N, G); [bk(h, (p, 279+j*6.277-.25, q, 279+j*6.277+.25), 1.35, .9, MORTEL) for j in range(1, 13)]
    gevel(g, x0, x1, (431.5, 581.5), 1); om(g, V, lambda h, l, i: gevel(h, 0, l, (32, l/2, l-32) if i != 2 else (40, 100, l-100, l-40)))
    for a, e in lis: bk(g, (a, 258, e, 360.6), 1.2, -.3, N); [bk(g, (a, 279+j*6.277-.25, e, 279+j*6.277+.25), 1.35, .9, MORTEL) for j in range(1, 13)]
    ring(g, V, 382.6, 'r9.6+2.4 p1-.8', zak=6); ring(g, V, 372.2, 'r11+1.4', zak=6); ring(g, V, 363.4, 'r1.4+2.2 r1.6-.6', zak=6); ring(g, V, 279, 'r1+1.2 r2.2+.6 p.8-.8'); y = ring(g, V, 258, 'r1.6+1 o2+1.6 r1+.6 r2+2 z1.6+1.2'); vloeren(g, x0, x1, D, (370, 280))
    # middenpartij: deur met een rond fronton, sleufvensters, een liggend venster en drie panelen
    q = box(c-11, 328, c+11, 372); oor(g, q.union(box(c-11, 328, c+11, 368)), 3); venster_h(g, q, 2, [337], -1.8, 2.6, 1.6, 1.2, HOUT); [bk(g, (c+s*5-3, 341, c+s*5+3, 367), -2.2, -3.6, HOUT) for s in (-1, 1)]
    kapje(g, c-14, c+14, 323, 'r2+1.4 o1.6+1.6 r1.4+1.4 z1.2+.8', 1); R_ = (18.6**2+8.6**2)/17.2; seg = lambda k: Point(c, 308.4+R_).buffer(R_+k, 48).intersection(box(c-20, 0, c+20, 317.2)); bk(g, seg(0), 2.4, -2, N); [bk(g, seg(p).difference(seg(q)), u, -2, N) for p, q, u in ((0, -2, 3.4), (1.6, 0, 5), (2.8, 1.6, 6.2))]
    for s in (-1, 1): m = c+s*27.4; v = box(m-2.5, 326, m+2.5, 338); oor(g, v, 2.6); venster_h(g, v, 1, 2, -1.6, 2.2, .8, .5, HOUT); steel(g, [(c+s*20, 354), (c+s*22.6, 356), (c+s*22, 361), (c+s*24, 366)], .9, .6, 3, 1, STAAL)
    v = box(c-10, 288, c+10, 297); oor(g, v, 4.4); venster_h(g, v, 3, 1, -1.6, 2.2, 1, .6, HOUT)
    for m in (486.2, c, 526.8): bk(g, (m-7.6, 259, m+7.6, 275), 1, -.4, N); g.paneel((m-5, 261, m+5, 272.6), 'o1.4+1.2 r1+.4', 1)
    trap_h(g, c-17, c+17, 1.2, 371.6, 382.6, 4, 4, N); [lig(g, a, e, 10, 0, 371, 382.6, N) for a, e in ((c-23, c-17.1), (c+17.1, c+23))]
    # het zadeldak met ruitvormige leien tussen twee kopgevels met naalden
    for A in ([(402, 1, y), (611, 1, y), (611, -D/2, 199), (402, -D/2, 199)], [(402, -D-1, y), (611, -D-1, y), (611, -D/2, 199), (402, -D/2, 199)]): dakschild(g, A, 8.6, 8.6, LEI, 'ruit', 2)
    lig(g, 402, 611, -D/2+1.4, -D/2-1.4, 197.6, 199.6, LOOD)
    def kop(h, l, i):
        m = l/2; top = [(0, y+.1), (0, 238), (4, 236), (8, 238), (12, 232), *[(m-32+12*k/6, 224-6*math.sin(math.pi/2*k/6)) for k in range(7)], (m-14, 212), (m-9, 206), (m-6, 198), (m+6, 198), (m+9, 206), (m+14, 212), *[(m+32-12*k/6, 224-6*math.sin(math.pi/2*k/6)) for k in range(6, -1, -1)], (l-12, 232), (l-8, 238), (l-4, 236), (l, 238), (l, y+.1)]
        q = Polygon(top).buffer(0); bk(h, q, 0, -10.6, N, [poort(m-7, m+7, 246, 228)]); r = q.exterior; bk(h, q.buffer(1.4, join_style=2).difference(q.buffer(-1.6, join_style=2)).intersection(box(-9, 0, l+9, y-.5)), 1.4, -12, N); raam_(h, poort(m-7, m+7, 246, 228), 0, 2, [228], 2, 1)
    om(g, V, kop, (1, 3))
    for x in (396.7, 616.3): naaldje(g, x, 198, 43, -D/2, 8); [naaldje(g, x, 238, 30, u, 7) for u in (-4, 4-D)]
    # dakkapel met krullen, een schelp en een naald
    q = poort(c-7, c+7, 249, 227); bk(g, box(c-13.6, 213, c+13.6, y), .6, -2.6, N, [q]); venster_h(g, q, 2, [227, 238], -1, 1.4, 1, .6, HOUT); g.boog(c, 227, 7, 'r1+.6 r1.4+.6', .6, zak=.6); [pil(g, m-1.8, m+1.8, y, 213.4, 2, 2) for m in (c-11, c+11)]
    lig(g, c-13, c+13, -2.6, -44, 214, y, N); kapje(g, c-14.4, c+14.4, 213.4, 'r1.4+.8 o1.2+1 r1.4+.6', 1.4); W2 = Polygon([(c-13, 209.6), *[(c+13*math.cos(math.radians(a)), 209.6-10.6*math.sin(math.radians(a))) for a in range(180, -1, -9)]]).buffer(0); bk(g, W2, 1, -2, N); [steel(g, [(c, 209), (c+11.4*math.cos(math.radians(a)), 209-9.2*math.sin(math.radians(a)))], .4, 1.1, 1, .8, N) for a in range(18, 180, 24)]
    zadeldak_h(g, c, 200, [(15, 211)], 0, -44, 6, 5, LEI, 'recht', 1.6, vorst=.8); naaldje(g, c, 199.6, 25, -.6, 5.4)
    for s in (-1, 1): [g.krul(c+s*x, yy, r, -1.6, 2.4, s*k, 90 if k > 0 else -90, N, 1.5, .2) for x, yy, r, k in ((22, 234, 5.6, 1), (43, 244.6, 5, 1), (18, 219, 4, -1))]; bk(g, LineString([(c+s*14, 224), (c+s*17, 229), (c+s*16, 239), (c+s*30, 241), (c+s*38, 247), (c+s*46, 249)]).buffer(1.3), .8, -2, N); bk(g, [(c+s*13, 222), (c+s*17, 230), (c+s*17, 240), (c+s*30, 242), (c+s*36, 249.6), (c+s*13, 249.6)], .1, -2, N)
    for x in (465, 548.6): schoorsteen_(g, x, -D/2, 6.4, 6.4, 160, 206, BAK, 9, 1.6); lig(g, x-4, x+4, -D/2+4, -D/2-4, 187, 201, N)


def fig_3(g):
    x0, x1, c, D = 664.4, 976.6, 820.4, 206.; r0, r1 = 745.6, 895.2; P = [(x0, 0), (r0, 0), (r0, 5), (r1, 5), (r1, 0), (x1, 0), (x1, -D), (x0, -D)]; V = doos(x0, x1, D); O = unary_union([LineString([(705.5+s*(2+k*3.6), 279), (705.5+s*(3.4+k*3.6), 284-k), (705.5+s*(5.2+k*3.6), 279.4)]).buffer(.7) for s in (-1, 1) for k in (0, 1, 2)]+[Point(705.5, 281).buffer(2.4)])

    def groep(h, m, u=0.):
        """Twee vensters boven elkaar, door een borstwering en een versierd veld tot een geheel verbonden."""
        a = box(m-9, 236, m+9, 258.6); b = boograam(h, m, 8.6, 336.6, 296, u, 2, [296, 318], 'r1.2+1 r1.6+.5'); raam_(h, a, u, 2, 2, 3, 1.4, dorpel=0); kapje(h, m-14, m+14, 233, 'r2+1 r1.6+.6 o1.6+1.4 r1.4+.8', u); bk(h, box(m-14, 230, m+14, 262).difference(box(m-12, 230, m+12, 262)), u+2, u-1, N)
        balus(h, m-14, m+14, 261, 273.4, [(m-14, m-11.6), (m+11.6, m+14)], 2.6, u+4.4, 3.4); kapje(h, m-14, m+14, 277, 'r1.4+2 r1.4+1.6 z1+.8', u); bk(h, box(m-13.6, 276.8, m+13.6, 297).difference(poort(m-10.4, m+10.4, 299, 296)), u+1.4, u-1, N); bk(h, schuif_(O, m-705.5), u+2.2, u+1.2, N, klein=.15)
        for s in (-1, 1): bk(h, (m+s*11.7-2.4, 296.6, m+s*11.7+2.4, 299.4), u+3, u-1, N); [zuiltje(h, m+s*x, 324.4, 299.4, .9, u+1.6) for x in (10.3, 13)]; bk(h, (m+s*11.7-2.4, 324.4, m+s*11.7+2.4, 336.8), u+2.6, u-1, N)
        return [a, b]

    def kelder(h, a, e, u, gaten=(), y=337): rijen(h, a, e, y, 383, 10 if y == 337 else 5, u, N, .6, gaten, 4)
    for a, e, m in ((x0, r0, 706), (r1, x1, 2*c-706)): G = groep(g, m); bk(g, (a, 221, e, 337), 0, -4, WIT, G); kelder(g, a, e, 0)

    def zij(h, l, i): A = (40, l/2, l-40) if i != 2 else (45, 100, 156, 212, l-45); G = [q for m in A for q in groep(h, m)]; bk(h, (.3, 221, l-.3, 337), 0, -4, WIT, G); kelder(h, .3, l-.3, 0)
    om(g, V, zij)
    # de middenpartij: drie bogen voor een open loggia, daarboven vensters tussen beelden
    A = (779.4, c, 2*c-779.4); B = [boograam(g, m, 13.6, 338, 296, 5, boog='r1.6+1.2 o2+.8 r2+.4 r.9+.8', glas=0) for m in A]; W = [box(m-12.8, 232, m+12.8, 260) for m in A]; bk(g, (r0, 221, r1, 338), 5, 0, WIT, [*B, *W]); [raam_(g, v, 5, 2, 2, 1.6, .8, dorpel=0) for v in W]
    for m in (757.4, 799.9, 2*c-799.9, 2*c-757.4): bk(g, (m-6.6, 232, m+6.6, 260), 6.4, 4, N); beeldje(g, m, 259.4, 26.4, 9.4, 1 if m < c else -1); lig(g, m-3.6, m+3.6, 12, 5, 259.4, 262, N)
    kapje(g, r0-.4, r1+.4, 232, 'r2.4+1 o1.8+1.4 r1.2+.6 z1.4+1', 5); kapje(g, r0-.8, r1+.8, 264, 'r1.4+1.4 z1.4+1.2', 5); kapje(g, r0-.8, r1+.8, 276, 'r1.2+1.2 z1.4+.8', 5); bk(g, (r0, 264, r1, 274), 6, 4, N)
    for a, e in ((750, 754), (761, 777), (781, 795), (804, 818)): [g.paneel((p, 266, q, 272), 'o1+.8', 6) for p, q in ((a, e), (2*c-e, 2*c-a))]
    for m, k in ((762, 1), (799.9, 0), (2*c-799.9, 0), (2*c-762, 1)):
        bk(g, (m-(3.6 if k else 7.2), 296, m+(3.6 if k else 7.2), 299.4), 8, 0, N)
        for x in ((m,) if k else (m-3.4, m+3.4)): zuiltje(g, x, 325, 299.4, 1.7, 5.6); lig(g, x-2.8, x+2.8, 8.4, 0, 325, 337, N); lig(g, x-3.2, x+3.2, 8.8, 0, 323.4, 325, N)
    D2 = [boograam(g, m, 11, 337, 298, -26, 2, [298, 318], 'r1.4+.8 r1.4+.4') for m in A]; bk(g, (r0-4, 262, r1+4, 337), -26, -30, WIT, D2); lig(g, r0, r1, 1, -26, 262, 264, WIT); [lig(g, a, e, 1, -28, 262, 338, WIT) for a, e in ((r0-4, r0), (r1, r1+4))]
    for a, e in ((x0, r0), (r1, x1)): bk(g, (a, 324, e, 328), 1.4, -.5, N, [box(m-14, 320, m+14, 330) for m in (706, 2*c-706)])
    # het terras met de dubbele trap en de fontein
    K = [poort(m-6.4, m+6.4, 366, 357) for m in A]; kelder(g, r0, r1, 36, K); [venster_h(g, v, 2, 1, 34.6, 2, .9, .6, STAAL) for v in K]; [g.boog(m, 357, 6.4, 'r2.4+1.2', 36, zak=.6) for m in A]; lig(g, r0, r1, 34, 0, 339, 383, MORTEL); lig(g, r0-1.6, r1+1.6, 38, 0, 335.6, 339, N)
    for x in (r0+17, 799.9, 2*c-799.9, r1-17): bk(g, (x-3.2, 339, x+3.2, 383), 38, 34, N)
    for s in (-1, 1):
        t = lambda x: c+s*(c-x); k = lambda a, e, *q: lig(g, min(t(a), t(e)), max(t(a), t(e)), *q)
        for i in range(8): k(746-i*5, 741-i*5, 34, 21, 337+(i+1)*2.5, 383, N); k(706+i*4.2, 710.2+i*4.2, 48, 36, 357+(i+1)*2.9, 383, N)
        k(670, 706, 48, 21, 357, 383, N); k(708, 754, 52, 34, 381, 383.4, N)
        bk(g, [(t(746), 334), (t(705), 354.6), (t(705), 360), (t(746), 339.6)], 36.4, 33.6, N); bk(g, [(t(746), 339), (t(705), 359.6), (t(705), 362), (t(746), 342)], 35.8, 34, N); bk(g, [(t(703), 354.6), (t(724), 374), (t(724), 379), (t(703), 359.8)], 50.4, 47.6, N)
        k(668, 704, 50.4, 47.4, 352.6, 355.6, N); k(669, 703, 49.8, 48, 355.6, 383, N); g.paneel((min(t(674), t(698)), 358.4, max(t(674), t(698)), 364), 'o1.2+.9', 49.8); k(667, 670, 50, 20, 353, 383, N); k(700, 706, 51, 47, 351.6, 383, N)
    draaisel(g, c, 26, [(9.4, 326), (9, 328), (3, 331), (1.6, 333), (3.4, 335.6)], N); beeldje(g, c, 326.6, 23, 26)
    ring(g, P, 222, 'r1.4+1.2 r2.2+1.6 r2+3 z1.6+1.4', LOOD); lig(g, x0, x1, 0, -D, 216, 217.4, HOUT)
    for i in range(round((x1-x0)/5.2)): bk(g, (x0+1+i*5.2, 218.4, x0+3.4+i*5.2, 220.4), 4 if not r0-2 < x0+2+i*5.2 < r1+2 else 9, 0, N)
    vloeren(g, x0, x1, D, (337,), -30); vloeren(g, x0, x1, D, (262,), -28)
    schilddak(g, (657.4, 983.6, 12, -D-7), 215.6, (738, 903, -70, -D+72), 174.6, 6.6, 5.4)
    lig(g, 738, 903, -70, -D+72, 171, 175, N); Q = [(740, 901, -72), ]; T = doos(738, 903, D-72, -70)
    def hek(h, l, i=0):
        X = (0, 1/3, 2/3, 1) if l > 100 else (0, 1); p = [(max(0, l*k-3) if k else 0, min(l, l*k+3) if k < 1 else l) for k in X]; balus(h, .2, l-.2, 151.6, 171, p, 5.6, 0, 4, dik=2.2); [draaisel(h, min(max(l*k, 2.6), l-2.6), -2, [(.1, 142), (1.6, 145), (2, 147.4), (1, 149.4), (2.4, 151.6)], N) for k in X]
    [wandvlak(g, T[i], T[(i+1) % 4], hek) for i in range(4)]


def fig_4(g):
    x0, x1, c, D = 107., 488.6, 298., 204.; r0, r1, U = 223.6, 372.4, 5.; P = [(x0, 0), (r0, 0), (r0, U), (r1, U), (r1, 0), (x1, 0), (x1, -D), (x0, -D)]; V = doos(x0, x1, D)

    def beneden(h, a, e, m, u=0., hoek_=(1, 1)):
        """Een muurstuk met boven een gekoppeld venster met rechte balk en onder een tweelicht met bogen, om de as m."""
        B = [box(m-22.6, 550, m-3, 590.4), box(m+3, 550, m+22.6, 590.4)]; L = [boograam(h, m+s*12, 9.2, 671, 636, u, 2, [636, 654], None) for s in (-1, 1)]; K = [box(m+s*12-7, 698, m+s*12+7, 710.6) for s in (-1, 1)]
        blokwerk(h, (a, 618, e, 672), 9, 15.6, u, [box(*unary_union(L).buffer(4, join_style=2).bounds)]); Q = box(*unary_union(L).buffer(4, join_style=2).bounds); bk(h, Q, u, u-4, N, L)
        for s in (-1, 1): h.boogstenen(m+s*12, 636, 9.2, 13.4, 7, u+.8, 180 if s < 0 else 162, 18 if s < 0 else 0, .5, N, 1-u); h.sluitsteen(m+s*12, 619.6, 627.4, 5, 3.4, u+2.6, N, 1-u); bk(h, (min(m+s*21.2, m+s*25.6), 633.6, max(m+s*21.2, m+s*25.6), 636.4), u+1.4, u-1, N)
        zuiltje(h, m, 671, 634, 2.1, u+1, voet=1); bk(h, (m-3.4, 633.4, m+3.4, 636.4), u+3, u-1, N); bk(h, (a, 524, e, 594), u, u-4, WIT, B)
        for v in B: venster_h(h, v, 2, 2, u-1.6, 2.2, 1.2, .6, HOUT)
        for x in (m-25.4, m, m+25.4): pil(h, x-2.6, x+2.6, 592, 549.6, u+2.4, 3, voet=3, kap=3)
        kapje(h, m-30, m+30, 549.8, 'r2.2+.8 r2.4+.5 o2+1.4 r2.6+2 z2.2+1.4', u+1.6)
        blokwerk(h, (a, 690, e, 711), 3, 16, u+1.6, K, d=5.6); bk(h, (a, 710.8, e, 717), u+2.6, u-4, N); [venster_h(h, v, 2, 1, u, 2, 1, .6, STAAL) for v in K]; bk(h, (a, 671.8, e, 690.2), u, u-4, N); bk(h, (a, 593.8, e, 618.2), u, u-4, N)
        for y, z in ((597, 603), (677, 683.4)):
            Z = [(m-20, m-5), (m+5, m+20)]; n = max(1, round((m-28-a-3)/26)); w = (m-28-a-3)/n; Z += [(a+3+i*w+1.6, a+3+(i+1)*w-1.6) for i in range(n)]; n = max(1, round((e-3-m-28)/26)); w = (e-3-m-28)/n; Z += [(m+28+i*w+1.6, m+28+(i+1)*w-1.6) for i in range(n)]; [h.paneel((p, y, q, z), 'o1.2+1', u) for p, q in Z]
            [bk(h, (x-3, y-3, x+3, z+3.4), u+1.4, u-1, N) for x in (m-25.4, m, m+25.4)]
        for s, k in ((-1, hoek_[0]), (1, hoek_[1])):
            if k: q = a+10 if s < 0 else e-10; rijen(h, *sorted((a if s < 0 else e, q)), 525, 592, 11, u+1.2); bk(h, (min(a if s < 0 else e, q), 594, max(a if s < 0 else e, q), 690), u+.8, u-1, N, klein=1)
    beneden(g, x0, r0, 169.6, 0, (1, 0)); beneden(g, r1, x1, 2*c-169.6+1, 0, (0, 1))
    om(g, V, lambda h, l, i: (beneden(h, .3, l/2, 56, 0, (1, 0)), beneden(h, l/2, l-.3, l-56, 0, (0, 1))) if i != 2 else (beneden(h, .3, 127, 62, 0, (1, 0)), beneden(h, 127, l-127, l/2, 0, (0, 0)), beneden(h, l-127, l-.3, l-62, 0, (0, 1))))
    # de middenpartij met drie bogen boven en het portaal beneden
    A = (253.2, c, 2*c-253.2); B = [boograam(g, m, 14.2, 591, 549, U, 2, [549, 570], 'r1.4+1 o1.8+.8 r2+.4 r1+.7', imp=3, sluit=3) for m in A]; bk(g, (r0, 524, r1, 594), U, U-9, WIT, B); L = [boograam(g, m, 9.4, 671, 636, U, 2, [636, 654], None) for m in A[::2]]; q = poort(c-13, c+13, 687, 636); Q = [box(m-14, 621, m+14, 671) for m in A[::2]]
    blokwerk(g, (r0, 618, r1, 672), 9, 14.8, U, [*Q, box(c-26, 600, c+26, 690)], d=9); [bk(g, v, U, U-9, N, [w]) for v, w in zip(Q, L)]; bk(g, (c-26, 618, c+26, 690), U, U-9, N, [q])
    for m in A[::2]: g.boogstenen(m, 636, 9.4, 14, 9, U+.8, 180, 0, .5, N, -4); g.sluitsteen(m, 619, 627.4, 5, 3.4, U+2.6, N, -4); [bk(g, (min(m+s*9.6, m+s*13.4), 636, max(m+s*9.6, m+s*13.4), 671), U+.9, U-1, N) for s in (-1, 1)]
    g.boogstenen(c, 636, 13, 23, 9, U+1, 180, 0, .5, N, -4, buiten=box(c-19, 600, c+19, 640)); g.sluitsteen(c, 612, 624, 7, 4.6, U+4, N, -4); venster_h(g, q, 2, [636, 664], U-3, 3, 1.8, 1.4, HOUT)
    for x in (c-20.6, c+20.6): zuiltje(g, x, 687, 619, 3.7, U+3); [draaisel(g, x, U+3, [(4.6, y), (4.6, y+4.6)], N) for y in (628, 640, 652, 664)]; bk(g, (x-5.6, 607, x+5.6, 619.2), U+8.6, U, N)
    for x in (c-26.8, c-18, c+18, c+26.8): zuiltje(g, x, 592, 548, 2.1, U+1.6)
    for x in (r0+13.4, r1-13.4): zuiltje(g, x, 592, 548, 2.1, U+1.6)
    for x in (c-22.4, c+22.4): pil(g, x-4.2, x+4.2, 592, 526, U+2.6, 3, voet=3, kap=6)
    for p, q_ in ((r0, r0+10), (r1-10, r1)): rijen(g, p, q_, 525, 592, 11, U+1.2, d=6)
    for a, e in ((r0, c-26), (c+26, r1)): blokwerk(g, (a, 690, e, 711), 3, 16, U+1.6, d=9); bk(g, (a, 710.8, e, 717), U+2.6, U-9, N); bk(g, (a, 671.8, e, 690.2), U, U-9, N); [g.paneel((p, 677, q_, 683.4), 'o1.2+1', U) for p, q_ in ((a+4, (a+e)/2-2), ((a+e)/2+2, e-4))]
    bk(g, (r0, 593.8, r1, 618.2), U, U-9, N); [g.paneel((m-15, 597, m+15, 603), 'o1.2+1', U) for m in A[::2]]; lig(g, c-28, c+28, U+9.6, U, 606, 609.6, N); balus(g, c-27.6, c+27.6, 592.6, 606, [(c-27.6, c-15.4), (c+15.4, c+27.6)], 2.6, U+8.8, 4)
    trap_h(g, c-16.6, c+16.6, U, 687, 712.4, 8, 3.8, N); lig(g, c-17, c+17, U, 0, 687, 717, N); lig(g, 256, 340, 46, 2, 714.8, 717.4, N); lig(g, 262, 334, 42, 2, 712.4, 714.8, N); [lig(g, a, e, U+31, U, 690, 715, N) for a, e in ((c-21, c-16.8), (c+16.8, c+21))]
    ring(g, P, 690, 'r1+1.6 o1.6+1.2 r1.2-.8', w=.4); ring(g, P, 674.6, 'r1.2+1 o1.2+1 r1.4+.4'); y = ring(g, P, 618.4, 'r3+1 r3+1.2 r1.4+1.4 z1.8+1.2'); ring(g, P, 609.4, 'r1.6+1.6 r1.2-.6'); ring(g, P, 595.6, 'r1+.8 o1.2+1.2 r1.4+.6'); ring(g, P, 525, 'r2.4+1 r1.8+.6 r1+.8'); y = ring(g, P, 511.4, 'r1.4+1 o1.6+1.4 r1.4+.6 r3.4+4 z3+2.2')
    for a, e, u in ((x0, r0, 0), (r0, r1, U), (r1, x1, 0)): n = round((e-a)/3); [bk(g, (a+(i+.2)*(e-a)/n, 612.6, a+(i+.75)*(e-a)/n, 615), u+3.2, u+1, N) for i in range(n)]
    def fries(h, a, e, u=0.): n = max(1, round((e-a)/28)); w = (e-a)/n; [(h.paneel((a+i*w+6, 513.6, a+(i+1)*w-2.6, 520.6), 'o1.2+1', u), bk(h, (a+i*w+.8, 513.4, a+i*w+4, 520.8), u+1, u-1, N)) for i in range(n)]
    fries(g, x0, r0); fries(g, r1, x1); bk(g, sierwerk(B_135, 'fries 4', (r0+1, 512, r1-1, 520.8), klein=.8), U+1.1, U-1, N, klein=.2); bk(g, (r0, 511, r1, 525), U, U-9, N); bk(g, (x0, 511, r0, 525), 0, -4, N); bk(g, (r1, 511, x1, 525), 0, -4, N); om(g, V, lambda h, l, i: (bk(h, (.3, 511, l-.3, 525), 0, -4, N), fries(h, 0, l)))
    # fronton met rond venster en een bekroning, en het flauwe schilddak
    fronton_(g, r0-7, r1+7, y+.4, 470.6, U+7, 5.6, d=11, over=2); t = Point(c, 491).buffer(8.6, 12); g.knop(c, 491, 11.6, 'r.6+1.6 o1.4+.6 r1-.6 s0+0', U+5.4, N); bk(g, t, U+7.4, U+5, GLAS); zadeldak_h(g, c, 469.4, [(r1+8-c, y-.6)], U+4, -70, 6.6, 5.4, LEI, 'recht', 1.8)
    lig(g, c-7, c+7, U+8, U-4, 462, 471.6, N); lig(g, c-8.4, c+8.4, U+9.4, U-5.4, 459.4, 462, N); draaisel(g, c, U+2, [(.1, 449), (2.4, 451), (2.8, 453.4), (1.2, 455), (4, 457.4), (4.4, 459.6)], N)
    for s in (-1, 1): X = [(c+s*(r1+8-c), y), (c+s*(r1+8-c), y-14), (c+s*(r1+4-c), y-9), (c+s*(r1-3-c), y-6), (c+s*(r1-6-c), y-4)]; bk(g, X, U+7, U+1, N)
    lig(g, x0, x1, 0, -D, y+.4, y+2, LOOD); schilddak(g, (x0-8, x1+8, 8, -D-8), y+.2, (233, 361, -92, -D+92), 450.4, 7, 5.6); vloeren(g, x0, x1, D, (688, 604)); vloeren(g, x0, x1, D, (516,))


def fig_5(g):
    x0, x1, D, U = 645.4, 990.6, 160., 4.; r0, r1 = 709.6, 925.6; P = [(x0, U), (r0, U), (r0, 0), (r1, 0), (r1, U), (x1, U), (x1, -D), (x0, -D)]; V = doos(x0, x1, D); A = (677.2, 730.4, 773.9, 817.4, 860.9, 904.4, 959)

    def deel(h, a, e, assen, u=0., deur=None, d=4.):
        """Een muurdeel met bogen op twee verdiepingen boven een gebande onderbouw."""
        Bo = [boograam(h, m, 13.4, 602.4, 570.6, u, 2, [570.6, 586], 'r1.4+1 o1.8+.8 r2.2+.3 r1+.7', sluit=2.4) for m in assen]; On = [boograam(h, m, 13.4, 679, 647.6, u, 2, [647.6, 663] if m != deur else 1, 'r1.4+1 o1.6+.8 r2.2+.3 r1+.7', sluit=2.4) for m in assen if m != deur]; K = [box(m-10.4, 704, m+10.4, 716.6) for m in assen if m != deur]
        if deur: On.append(boograam(h, deur, 13.4, 707, 647.6, u, 2, [647.6, 650.6], 'r1.4+1 o1.6+.8 r2.2+.3 r1+.7', sluit=2.4))
        bk(h, (a, 541, e, 693), u, u-d, N, Bo+On); rijen(h, a, e, 693, 719, 5, u+2, N, .9, [*K, *(On[-1:] if deur else [])], d+2)
        for v in K: raam_(h, v, u+2, 2, 1, 1.6, .8, dorpel=0, onder=1)
        for m in assen:
            h.paneel((m-12, 607.6, m+12, 612.6), 'o1.2+1', u); m != deur and h.paneel((m-12, 682, m+12, 688), 'o1.2+1', u)
        X = sorted([a, e, *[v for m in assen for v in (m-13.4, m+13.4)]])
        for p, q in zip(X[::2], X[1::2]):                                    # penanten: imposten beneden, zuiltjes en imposten boven
            bk(h, (p, 647.4, q, 653.4), u+1.6, u-1, N); bk(h, (p, 646.2, q, 648.4), u+2.4, u-1, N); bk(h, (p, 603, q, 615), u+1.2, u-1, N); bk(h, (p, 679, q, 690), u+1.2, u-1, N)
            if q-p > 9:
                bk(h, (p, 569.6, q, 573), u+2.6, u-1, N)
                for x in ((p+3.2, (p+q)/2, q-3.2) if q-p > 14 else (p+3.4, q-3.4)): zuiltje(h, x, 602.4, 573, 1.7, u+1)
    deel(g, x0, r0, A[:1], U, d=8); deel(g, r0, r1, A[1:6]); deel(g, r1, x1, A[6:], U, 959, 8); om(g, V, lambda h, l, i: deel(h, .3, l-.3, [l*k for k in (.14, .38, .62, .86)] if i != 2 else [32+(l-64)*k/6 for k in range(7)]))
    for a, e in ((648, 660.4), (694, 706.4), (929.4, 941.8), (975.6, 988)): pil(g, a, e, 602.6, 548, U+1.8, 2.6, voet=3, kap=5, groef=3)
    v = box(944.8, 651, 973.2, 706.8); g.deur(v, 2, ((0, .25), (.3, .56), (.6, 1.)), U-2.4, HOUT, 2.4, 'o1.4+.9', 1.6)
    trap_h(g, 943, 975, U+2, 706.6, 719, 4, 4, N); [lig(g, a, e, U+12, U, 706, 719, N) for a, e in ((938.6, 942.9), (975.1, 979.4))]
    ring(g, P, 693.4, 'r1.2+3 z2+1.4', w=.2); y = ring(g, P, 626, 'r3.4+1 r2.6+1 o1.6+1.4 r1.6+.8 z1.4+.8'); ring(g, P, 605.6, 'r1.2+1.4 z2+1.2'); ring(g, P, 548, 'r3+.8 r2.6+.6 o1.4+1'); ring(g, P, 542, 'r1.2+1.4'); y = ring(g, P, 532.6, 'r1.6+1 o1.8+1.4 r1.6+1 r3.4+3.6 z3+1.8')
    for a, e, u in ((x0, r0, U), (r0, r1, 0), (r1, x1, U)): n = round((e-a)/2.7); [bk(g, (a+(i+.2)*(e-a)/n, 620, a+(i+.75)*(e-a)/n, 622.4), u+3.2, u+1, N) for i in range(n)]; bk(g, (a, 520, e, 542), u, u-8, N)
    F = sierwerk(B_135, 'fries 5', (646, 533, 990, 540.8), klein=.7); [bk(g, F.intersection(box(a, 0, e, 999)), u+.9, u-1, N, klein=.2) for a, e, u in ((x0, r0, U), (r0, r1, 0), (r1, x1, U))]; om(g, V, lambda h, l, i: (bk(h, (.3, 520, l-.3, 542), 0, -4, N), bk(h, schuif_(F.intersection(box(x0+4, 0, x0+min(l, 340), 999)), -x0), .9, -1, N, klein=.2)))
    balus(g, 757, 879, 677.6, 690.6, [(792.8, 798.6), (836.2, 842)], 2.7, 3.4, 3.4)
    for x in (752, 882.6): lig(g, x-4.6, x+4.6, 6, 0, 677.4, 690.6, N); draaisel(g, x, 3, [(3.6, 657), (3.2, 658), (1, 660), (1.4, 662.6), (.8, 666), (1.1, 671), (2.6, 675), (3.2, 677.4)], BRONS)
    # twee frontons boven de zijpartijen, het schilddak en vier ijzeren pironnen
    for m in (677.2, 959.6):
        fronton_(g, m-40.6, m+40.6, y+.4, 508.4, U+6.4, 4.6, d=10, over=2); zadeldak_h(g, m, 507, [(41, y-.4)], U+3, -46, 6.4, 5, LEI, 'recht', 1.8); draaisel(g, m, U, [(.6, 494), (1.4, 496), (2.4, 498), (1.4, 500), (3, 503), (3.4, 508)], N); spies(g, m, 495, 448, U, .8, [(486, 1.6), (454.6, 1.8)])
        for s in (-1, 1): bk(g, [(m+s*41, y), (m+s*41, y-10), (m+s*37, y-7), (m+s*33, y-4)], U+6, U, N)
    lig(g, x0, x1, 0, -D, y+.4, y+2, LOOD); schilddak(g, (x0-7, x1+7, 7, -D-7), y+.2, (755, 883, -D/2, -D/2), 479, 6.6, 5.4)
    for m in (755, 883): draaisel(g, m, -D/2, [(.6, 468), (1.6, 471), (1, 473), (2.2, 476), (2.4, 479.6)], LOOD); spies(g, m, 470, 451, -D/2)
    vloeren(g, x0, x1, D, (690, 608, 530))


def ruitband(h, a, e, y0, y1, n, u=0., mat=N, ruit_=LEI):
    """Een sierband met een net van ruiten, zoals in gekleurde baksteen."""
    bk(h, (a, y0, e, y1), u+.7, u-1, mat); w = (e-a)/n; m = (y0+y1)/2; k = (y1-y0)/2-1
    for i in range(n): c = a+w*(i+.5); q = Polygon([(c-w/2, m), (c, m-k), (c+w/2, m), (c, m+k)]); bk(h, q.difference(q.buffer(-1.1, join_style=2)), u+1.1, u, ruit_, klein=.2); bk(h, q.buffer(-2.2, join_style=2), u+1.1, u, ruit_, klein=.2)
    for y in (y0, y1): bk(h, (a, y-.8, e, y+.8), u+1.4, u-1, mat)


def fig_6(g):
    x0, x1, L0, D, Dv = 146., 260., 80.4, 150., 98.; c = 203.; helt = 100/62; nok, goot = 806., 906.; V = doos(x0, x1, D); zy = goot-94*.80

    def steen(h, v, gaten=(), u=0.): stenen_h(h, h.vorm(v).difference(unary_union([h.vorm(q) for q in gaten])) if gaten else v, 3.3, 9.6, u, 3.4, BAK, voeg=.45, y0=800)

    def venster6(h, m, w, onder, geb, u=0., kruis=1):
        """Een smal venster met een getoogde bovenkant, een lichte boog en twee neuten in de dagkant."""
        q = poort(m-w, m+w, onder, geb, geb-w*.7); venster_h(h, q, 2, [geb+2, (geb+onder)/2+3], u-1.6, 1.8, 1, .5, HOUT, lood=2.4); r = poort(m-w-2.2, m+w+2.2, geb, geb, geb-w*.7-2.6); bk(h, r.difference(poort(m-w, m+w, onder, geb, geb-w*.7)), u+.9, u-1, N); kruis and [bk(h, (min(m+s*w, m+s*(w+5)), y, max(m+s*w, m+s*(w+5)), y+2.6), u+.8, u-1, N) for s in (-1, 1) for y in (geb+1, geb+7)]; bk(h, (m-w-1.6, onder, m+w+1.6, onder+2), u+1.6, u-2, N); return q
    # topgevel
    A = (167, 203, 239); q0 = [venster6(g, m, 6, 988, 961) for m in A]; q1 = [venster6(g, m, 6, 941, 907, kruis=0) for m in (185, 202.6, 220)]; q2 = [venster6(g, m, 4.6, 885, 863, kruis=0) for m in (189.4, 216.6)]; blad3 = unary_union([Point(202+4.6*math.sin(math.radians(a)), 842-4.6*math.cos(math.radians(a))).buffer(4.4, 8) for a in (0, 120, 240)])
    top = Polygon([(x0, 1013), (x0, goot-2), (c, nok+3), (x1, goot-2), (x1, 1013)]).intersection(box(x0, 0, x1, 1003)); steen(g, top, [*q0, *q1, *q2, blad3]); bk(g, blad3.buffer(1.8).difference(blad3), .8, -1, N); bk(g, blad3.buffer(.3), -2, -2.8, GLAS); bk(g, top.buffer(-.4), -3.6, -6, WIT, [*q0, *q1, *q2, blad3])
    ruitband(g, x0+15, x1-15, 890, 901, 10); ruitband(g, x0, x1, 945, 956, 14); bk(g, (x0, 936.6, x1, 941), 1.3, -1, N, q1); bk(g, (185, 850.4, 220, 854.6), 1.2, -1, N)
    for a, e in ((988, 990.6), (997, 999), (1002, 1004.6)): bk(g, (x0-.4, a, x1+.4, e), 1.6, -1, N)
    [zuiltje(g, m, 939, 909, 1.2, .6) for m in (193.8, 211.4)]; bk(g, box(157, 956, 249, 962).difference(unary_union([q.buffer(2) for q in q0])), .9, -1, N)
    # windveren op klossen, met een gebogen schoor ervoor
    for s in (-1, 1):
        balk = LineString([(c, nok-1), (c+s*64, nok-1+64*helt)]).buffer(2.4, cap_style=2); bk(g, balk, 13, 10.6, HOUT); bk(g, LineString([(c, nok+5), (c+s*60, nok+5+60*helt)]).buffer(1.1, cap_style=2), 12.4, 10.8, HOUT)
        bk(g, LineString([(c+s*(3+41*math.sin(t)), 893-41*1.0*math.cos(t)) for t in (math.radians(a) for a in range(15, 86, 7))]).buffer(1.5, cap_style=2), 12, 10, HOUT)
        for x in (43, 53): bk(g, (min(c+s*x, c+s*(x+3)), goot-2, max(c+s*x, c+s*(x+3)), 920), 12, 9, HOUT); bk(g, (min(c+s*x, c+s*(x+3))-.6, 917, max(c+s*x, c+s*(x+3))+.6, 920), 12.6, 0, HOUT)
        lig(g, min(c+s*42, c+s*58), max(c+s*42, c+s*58), 12.6, 0, goot-4, goot-1, HOUT); lig(g, *sorted((c+s*28, c+s*30.6)), 12, 0, 868, 871, HOUT)
    bk(g, (168, 885, 238, 888), 12.2, 10.4, HOUT); bk(g, (201, 808, 205, 828), 12.6, 10.2, HOUT); bk(g, LineString([(c+20*math.sin(math.radians(a)), 848-20*math.cos(math.radians(a))) for a in range(-64, 65, 8)]).buffer(1.2, cap_style=2), 12, 10, HOUT)
    ruit = lambda x, s: LEI if abs((q := abs((x % 26.)-13)/13+abs((s % 38.)-19)/19)-1) < .2 or q < .3 else PAN
    for s in (-1, 1): leien_kleur(g, [(c, 11, nok-1.6), (c+s*63, 11, nok-1.6+63*helt), (c+s*63, -D-8, nok-1.6+63*helt), (c, -D-8, nok-1.6)], 3.25, 2.375, ruit)
    lig(g, c-1.4, c+1.4, 11, -D-8, nok-3.6, nok-.6, LOOD); bk(g, (c-1.2, nok-1, c+1.2, nok+2), 14, 10, HOUT)
    # zijgevels en achtergevel van het hoofddeel
    def zij(h, l, i):
        A_ = (40, 80, 120) if i == 1 else (l-22, l-37) if i == 3 else (32, 57, 82); q = [venster6(h, m, 6, 988, 961) for m in A_] if i != 3 else []; r = [venster6(h, m, 6, 940, 916, kruis=0) for m in A_] if i == 1 else [venster6(h, m, 6, 941, 907, kruis=0) for m in A_] if i == 2 else []
        w = box(.3, goot-2, l-.3, 1003) if i != 2 else Polygon([(.3, 1003), (.3, goot-2), (l/2, nok+3), (l-.3, goot-2), (l-.3, 1003)]); steen(h, w, [*q, *r]); bk(h, w.buffer(-.4), -3.6, -6, WIT, [*q, *r]); ruitband(h, 0, l, 945, 956, round(l/8.1)); bk(h, (0, 936.6, l, 941), 1.3, -1, N, r); [bk(h, (0, a, l, e), 1.6, -1, N, q) for a, e in ((988, 990.6), (997, 999), (1002, 1004.6))]
    om(g, V, zij); ring(g, V, 1013.4, 'r9+2 p1.4-1.2', zak=6); vloeren(g, x0, x1, D, (1001, 942, 903))
    # de zijvleugel met het portiek
    W = doos(L0, x0+2, Dv, -3); boogd = poort(107.4, 142.6, 1004, 979); sl = box(90, 961, 96, 984); ug = -3
    w = box(L0, goot, x0+1, 1003.4); steen(g, w, [boogd, sl], ug); bk(g, w, ug-3.6, ug-6, WIT, [boogd, sl]); venster_h(g, sl, 1, 2, ug-1.6, 1.8, 1, .5, HOUT, lood=2.4); [bk(g, (87.6, y, 98.4, y+2.6), ug+1, ug-1, N, [sl]) for y in (959, 963.6, 983.6)]; g.boog(125, 979, 17.6, 'r2+.6 r2.4+.8', ug, zak=.6)
    ruitband(g, L0, x0, 945, 956, 8, ug); bk(g, (L0, 936.6, x0, 941), ug+1.3, ug-1, N); [bk(g, (L0-.4, a, x0, e), ug+1.6, ug-1, N, [boogd]) for a, e in ((988, 990.6), (997, 999), (1002, 1004.6), (1004.6, 1013.4))]
    for i, l in ((2, x0-L0), (3, Dv-3)):
        def vleugel(h, l_, k, i=i):
            m = l_/2; q = [venster6(h, m, 6, 988, 961)]; v = box(.3, goot, l_-.3, 1003.4) if i == 2 else Polygon([(.3, 1003.4), (.3, goot), (l_/2, 830), (l_-.3, goot), (l_-.3, 1003.4)]); steen(h, v, q); bk(h, v.buffer(-.4), -3.6, -6, WIT, q); ruitband(h, 0, l_, 945, 956, round(l_/8.1)); bk(h, (0, 936.6, l_, 941), 1.3, -1, N); [bk(h, (0, a, l_, e), 1.6, -1, N, q) for a, e in ((988, 990.6), (997, 999), (1002, 1004.6), (1004.6, 1013.4))]
        om(g, W, vleugel, (i,))
    # portiek: vloer, binnenmuur met deur, hek en stoep
    lig(g, L0+4, x0, ug-4, ug-40, 1001.4, 1003.4, N); deur = poort(112, 138, 1001.4, 972); bk(g, (L0+4, 940, x0, 1002), ug-40, ug-43, WIT, [deur]); boograam(g, 125, 13, 974, 972, ug-40, 2, 1, None); g.deur((112, 974, 138, 1001.4), 2, ((0, .4), (.46, 1.)), ug-41, HOUT, 2.4, 'o1.2+.8'); trap_h(g, 104, 146, ug, 1003.4, 1013.4, 3, 4.4, N)
    for i in range(12): x = 109.6+i*2.8; lig(g, x-.4, x+.4, ug-1.6, ug-2.4, 981, 1003, STAAL)
    [lig(g, 107.8, 142.2, ug-1.3, ug-2.7, y, y+1.2, STAAL) for y in (983, 1000)]; draaisel(g, 125, ug-2, [(.1, 974), (1.4, 978), (.5, 983)], STAAL)
    # het dak van de vleugel, de goot, de nokkam en de schoorsteen met zijn nissen
    yn, m = 827.4, ug-Dv/2+1.5; k = Dv/2+4
    for s in (-1, 1): leien_kleur(g, [(69, m+s*k, 906), (x0-4, m+s*k, 906), (c-12, m, yn), (69, m, yn)], 3.25, 2.375, ruit)
    lig(g, 69, c, m+1.2, m-1.2, yn-2, yn+1, LOOD); lig(g, 69, x0-1, m+k+1.6, m+k-3, 903.6, 909.6, LOOD); [bk(g, [(x-1.7, yn-1), (x-.5, yn-3), (x-1.8, yn-5), (x, yn-9), (x+1.8, yn-5), (x+.5, yn-3), (x+1.7, yn-1)], m+.3, m-.3, STAAL) for x in (74+i*5.2 for i in range(23))]
    for s in (-1, 1): vlak = Polygon([(0, yn-1.4), (k+1, 906), (k+1, 910), (0, yn+4)]); straal_plank(g, 68, m, s, vlak)
    spies(g, 70, yn-1, 784, m, .8, [(790, 1.4), (794, 1.1), (816, 1.8)]); [steel(g, [(70, 808), (70+s*3.6, 806), (70+s*4, 803)], .5, .3, m, 1, STAAL) for s in (-1, 1)]
    sch = -26; lig(g, 190.4, 213.6, sch+11, sch-11, 803, 836, BAK); lig(g, 189, 215, sch+12.4, sch-12.4, 801, 804, N); lig(g, 193, 211, sch+8, sch-8, 779, 802, BAK); lig(g, 190.4, 213.6, sch+11, sch-11, 779, 781.6, N)
    for x in (192.6, 202, 211.4):
        for u in (sch+9.4, sch-9.4): zuiltje(g, x, 801, 781.6, 1.3, u)
    [zuiltje(g, x, 801, 781.6, 1.3, sch) for x in (192.6, 211.4)]; lig(g, 189.4, 214.6, sch+12, sch-12, 776.6, 779, N); lig(g, 187.6, 216.4, sch+13.6, sch-13.6, 773.6, 776.6, N); lig(g, 190, 214, sch+11.4, sch-11.4, 771.8, 773.6, N); spies(g, 202, 772, 752, sch, .6, [(760, 1.2), (767, 1.6)])


def straal_plank(g, x, m, s, v, dik=2.4, mat=HOUT):
    """Een windveer in het vlak haaks op de gevel, op x; in v is de eerste maat de afstand tot de nok op uitsprong m."""
    g.zet(mat, 1, round(x-dik/2, 2), round(x+dik/2, 2), [round(w, 2) for a, y in list(v.exterior.coords)[:-1] for w in (-m-s*a, g.H-y)])


def fig_7(g):
    x0, x1, c, D, U = 352.6, 661.6, 507., 150., 6.; a1, b0 = 448.4, 565.6; P = [(x0, U), (a1, U), (a1, 0), (b0, 0), (b0, U), (x1, U), (x1, -D), (x0, -D)]; V = doos(x0, x1, D); L, R = 298.4, 697.6; hoek4 = ((x0, x0+10), (a1-10, a1), (b0, b0+10), (x1-10, x1))

    def ketting(h, a, e, u): rijen(h, a, e, 842.4, 908, 9, u+1.3, N, .8); rijen(h, a, e, 938, 1001, 9, u+1.3, N, .9)

    def zijvak(h, a, e, m, u=0., d=4., onder=None):
        """Een vak van twee verdiepingen: boven een raam met fronton tussen panelen, onder een boogvenster in gelaagd werk."""
        v = box(m-11, 868, m+11, 908); raam_(h, v, u, 2, 3, 2.6, 1.2, dorpel=0); [pil(h, m+s*14.6-1.6, m+s*14.6+1.6, 908, 866, u+1.6, 2.4) for s in (-1, 1)]; t = kapje(h, m-16.6, m+16.6, 866, 'r2.6+.8 o1.4+1.4 r1.4+1.4 z1+.6', u+1.6); fronton_(h, m-20, m+20, t, 849, u+4.6, 2.6, d=5)
        q = boograam(h, m, 10.8, 987, 955, u, 2, [955, 971], 'r1.4+1 o1.4+.7 r1.8+.4', imp=2.6); bk(h, (a, 838, e, 938), u, u-d, WIT, [v]); rijen(h, a, e, 938, 1001, 21, u, N, .5, [q], d); bk(h, box(m-14.8, 958, m+14.8, 1001).difference(q), u+1, u-1, N); bk(h, (m-16.4, 996.6, m+16.4, 1000.6), u+2, u-1, N); h.paneel((m-9.6, 990.4, m+9.6, 995), 'o1+.8', u+1); bk(h, (m-12, 986.4, m+12, 988.4), u+2, u-1, N)
        for p, q_ in ((a, m-21.6), (m+21.6, e)):
            if q_-p > 8: h.paneel((p+2, 870, q_-2, 905.6), 'o1.4+1', u); h.paneel((p+2, 845, q_-2, 861), 'o1.4+1', u); bk(h, (p, 864, q_, 867.4), u+1, u-1, N)
        h.paneel((m-19, 844.6, m+19, 847.4), 'o.8+.8', u)
    zijvak(g, x0+10, a1-10, 400.6, U, 10); zijvak(g, b0+10, x1-10, 2*c-400.6, U, 10); [(ketting(g, a, e, U), bk(g, (a, 838, e, 1001), U, U-10, N)) for a, e in hoek4]
    def zij(h, l, i):
        n = 2 if i != 2 else 4; w = (l-20)/n; [(ketting(h, a, e, 0), bk(h, (max(a, .3), 838, min(e, l-.3), 1001), 0, -4, N)) for a, e in ((0, 10), (l-10, l))]; [zijvak(h, 10+j*w, 10+(j+1)*w, 10+(j+.5)*w) for j in range(n)]
    om(g, V, zij)
    # het midden: twee bogen boven met een borstbeeld ertussen, beneden een open voorhal
    A = (478.2, 2*c-478.2); B = [boograam(g, m, 14, 908, 866, 0, 2, [866, 887], 'r1.6+1 o1.8+.8 r2+.4 r1.4+.8', imp=3, sluit=3) for m in A]; W = [boograam(g, m, 13, 1001, 956, 0, boog='r1.6+1 o1.8+.8 r1.6+.4 r1+.6', glas=0, sluit=3) for m in A]; bk(g, (a1, 838, b0, 1001), 0, -7, WIT, [*B, *W])
    g.knop(c, 855.4, 5.6, 'r.8+1.4 o1.2+.6 r.8-1', 0, N); g.paneel((c-7, 871, c+7, 902), 'o1.4+1.2', 0); lig(g, c-3, c+3, 8, 1, 903, 908, N); draaisel(g, c, 4.6, [(1.6, 893.6), (4.4, 895.4), (4.8, 899), (2, 902), (3, 903.4)], N); draaisel(g, c, 4.6, [(.2, 887.4), (1.8, 888.4), (2.3, 890.6), (1.4, 893), (1.2, 894)], N)
    for m in (a1+5.6, b0-5.6): g.paneel((m-3.4, 870, m+3.4, 904), 'o1.2+1', 0); g.paneel((m-3.4, 846, m+3.4, 861), 'o1.2+1', 0)
    for m in (a1+9.6, c-9, c+9, b0-9.6): zuiltje(g, m, 908, 869, 1.7, 1)
    for a, e in ((a1, 465), (c-15.8, c+15.8), (2*c-465, b0)): bk(g, (a, 955, e, 959), 2.6, -7.6, N); bk(g, (a, 997, e, 1001), 2, -7.6, N)
    for m in (457.4, c-8, c+8, 2*c-457.4): pil(g, m-3, m+3, 998, 959, 2, 2)
    H2 = [poort(m-11, m+11, 1000, 958) for m in A]; bk(g, (a1-4, 930, b0+4, 1001), -44, -47, WIT, H2); [(boograam(g, m, 11, 960, 958, -44, 2, 1, None), g.deur((m-11, 960, m+11, 1000), 2, ((0, .28), (.33, .62), (.66, 1.)), -45, HOUT, 2.4, 'o1.2+.8', 1.6, (1, 2))) for m in A]; [lig(g, a, e, 0, -44, 930, 1001, WIT) for a, e in ((a1-3.6, a1), (b0, b0+3.6))]; lig(g, a1, b0, -2, -44, 999, 1001, N); lig(g, a1, b0, -6, -44, 930, 932, WIT)
    # lage zijvleugels: links een open boog, rechts een kamer
    Dl = 96; bl = poort(330-16.8, 330+16.8, 1001, 955); g.boog(330, 955, 16.8, 'r1.4+1 r1.8+.6 r1.4+.6', 0, zak=.6); bk(g, (L, 932, x0, 1001), 0, -5, WIT, [bl]); rijen(g, L, L+8, 938, 1001, 9, 1.2, N, .9); [bk(g, (min(a, e), 955, max(a, e), 959), 2.2, -5.6, N) for a, e in ((L+8, 313), (347, x0))]; [bk(g, (min(a, e), 996.6, max(a, e), 1001), 1.8, -1, N) for a, e in ((L, 313), (347, x0))]
    wandvlak(g, (L, -Dl), (L, 0), lambda h, l: [bk(h, (.3, 932, l-.3, 1001), 0, -5, WIT, B3 := [boograam(h, l*k, 16.8, 1001, 955, 0, boog='r1.4+1 r1.8+.6 r1.4+.6', glas=0) for k in (.27, .73)]), rijen(h, 0, 7, 938, 1001, 9, 1.2, N, .9), rijen(h, l-7, l, 938, 1001, 9, 1.2, N, .9)] and None)
    wandvlak(g, (x0, -Dl), (L, -Dl), lambda h, l: bk(h, (.3, 932, l-.3, 1001), 0, -5, WIT, [boograam(h, l/2, 16.8, 1001, 955, 0, boog='r1.4+1 r1.8+.6 r1.4+.6', glas=0)])); lig(g, L+4, x0, -4, -Dl+4, 999, 1001, N)
    v = box(673, 961, 687.6, 987); raam_(g, v, 0, 2, 3, 2.4, 1.2); kapje(g, 667, 693.6, 956, 'r1.6+1.4 o1.4+1.4 z1.4+1'); bk(g, sierwerk(B_135, 'kuif 7', (668, 949, 693, 954), klein=.4), 1.4, -.5, N, klein=.2); rijen(g, x1, R-8, 938, 1001, 14, 0, N, .6, [v], 4); rijen(g, R-8, R, 938, 1001, 9, 1.2, N, .9); bk(g, (R-8, 932, R, 1001), 0, -4, N)
    def rechts(h, l, i=0): W_ = [box(l*k-8, 961, l*k+8, 987) for k in (.3, .7)]; [raam_(h, w, 0, 2, 3, 2.4, 1.2) for w in W_]; rijen(h, .3, l-.3, 938, 1001, 14, 0, N, .6, W_, 4)
    wandvlak(g, (R, 0), (R, -Dl), rechts); wandvlak(g, (R, -Dl), (x1, -Dl), lambda h, l: rijen(h, .3, l-.3, 938, 1001, 14, 0, N, .6, (), 4)); lig(g, x1, R-4, -4, -Dl+4, 999, 1001, HOUT)
    # de lijst boven de begane grond loopt om alles heen; daarop de borstwering met rankwerk en vazen
    Q = [(L, 0), (x0, 0), (x0, U), (a1, U), (a1, 0), (b0, 0), (b0, U), (x1, U), (x1, 0), (R, 0), (R, -Dl), (x1, -Dl), (x1, -D), (x0, -D), (x0, -Dl), (L, -Dl)]; y = ring(g, Q, 938.4, 'r3+1 r2.6+.8 o1.6+1.6 r2.4+1 r2+2 z2.4+1.4'); lig(g, L-5, x0+2, 5, -Dl-5, 924, 926.6, LOOD); lig(g, x1-2, R+5, 5, -Dl-5, 924, 926.6, LOOD); lig(g, a1, b0, 5, 0, 924, 926.6, N)
    S_ = sierwerk(B_135, 'rank 7', (311, 912, 349, 919.6), klein=.6); S2 = sierwerk(B_135, 'rank 7b', (462, 912, 550, 919.6), klein=.6)
    for a, e, u, d in ((L, x0, 0, 5), (x0, a1, U, 6), (a1, b0, 0, 5), (b0, x1, U, 6), (x1, R, 0, 5)): bk(g, (a, 908, e, 911.6), u+1, u-d, N); bk(g, (a, 920, e, 924.4), u+.8, u-d, N); bk(g, (a, 911, e, 920.4), u, u-d+.6, N)
    for p in ((x0+13, 385, U), (389, 412, U), (416, a1-13, U), (b0+13, 598, U), (602, 625, U), (629, x1-13, U), (x0+2, x0+9, U), (a1-9, a1-2, U), (b0+2, b0+9, U), (x1-9, x1-2, U), (c-7, c+7, 0)): g.paneel((p[0], 913, p[1], 919), 'o1.2+1', p[2])
    bk(g, S_, 1.2, -.4, N, klein=.15); bk(g, S2.difference(box(c-9, 0, c+9, 999)), 1.2, -.4, N, klein=.15); bk(g, schuif_(S_.intersection(box(0, 0, 331, 999)), 354), 1.2, -.4, N, klein=.15); wandvlak(g, (L, -Dl), (L, 0), lambda h, l: balus(h, 0, l, 908, 924.2, [(0, 7), (l/2-4, l/2+4), (l-7, l)], 20, 0, 5, vak=1)); wandvlak(g, (R, 0), (R, -Dl), lambda h, l: balus(h, 0, l, 908, 924.2, [(0, 7), (l/2-4, l/2+4), (l-7, l)], 20, 0, 5, vak=1)); [wandvlak(g, a, e, lambda h, l: balus(h, 0, l, 908, 924.2, [(0, 7), (l-7, l)], 20, 0, 5, vak=1)) for a, e in (((R, -Dl), (x1, -Dl)), ((x0, -Dl), (L, -Dl)))]
    for x in (L+4, R-4): [vaas_(g, x, 908, 11.6, u) for u in (-3, 3-Dl)]
    om(g, V, lambda h, l, i: (bk(h, (0, 908, l, 911.6), 1, -1, N), bk(h, (0, 920, l, 924.4), .8, -1, N)))
    # plint, stoepen en kelderlichten
    [bk(g, (a, 1001, e, 1019), u+1.6, u-8, N, [box(m-9.4, 1008, m+9.4, 1014) for m in (400.6, 2*c-400.6)]) for a, e, u in ((L-1, x0, 0), (x0-1.6, a1+1.6, U), (a1, b0, 0), (b0-1.6, x1+1.6, U), (x1, R+1, 0))]; [venster_h(g, box(m-9.4, 1008, m+9.4, 1014), 3, 1, U, 2, .8, .6, STAAL) for m in (400.6, 2*c-400.6)]
    ring(g, Q, 1003, 'r1+1.8 z1.6+.8', w=.4); [wandvlak(g, a, e, lambda h, l: bk(h, (0, 1001, l, 1019), 1.6, -4, N)) for a, e in zip(Q[9:], [*Q[10:], Q[0]])]; trap_h(g, a1+3, b0-3, 0, 1001, 1019, 6, 4.4, N); trap_h(g, 313, 347, 1.6, 1001, 1019, 6, 4.4, N)
    vloeren(g, x0, x1, D, (999,), -48); vloeren(g, x0, x1, D, (922, 838))
    # hoofdgestel en de kap: een middendak en twee lagere schilden boven de zijpartijen
    ring(g, P, 842.6, 'r2+.8 r1.4+.8 r1+.6'); [bk(g, (a, 828, e, 840), u, u-10, N) for a, e, u in ((x0, a1, U), (a1, b0, 0), (b0, x1, U))]; om(g, V, lambda h, l, i: (bk(h, (.3, 828, l-.3, 840), 0, -4, N), [h.paneel((l*(j+.1)/6, 832, l*(j+.9)/6, 837.4), 'o1.2+1', 0) for j in range(6)])); y = ring(g, P, 830.4, 'r1+.8 o1.8+1.6 r1.4+.6 r2+3 z2.4+2')
    for a, e, u in ((x0+12, 397, U), (404, a1-12, U), (b0+12, 610, U), (617, x1-12, U), (a1+3, 474, 0), (483, 530, 0), (539, b0-3, 0), *[(p+2, q-2, U) for p, q in hoek4], (398.4, 402.6, U), (611.4, 615.6, U)): g.paneel((a, 832.4, e, 837.4), 'o1+.9', u)
    for a, e, u in ((x0, a1, U), (a1, b0, 0), (b0, x1, U)): n = round((e-a)/2.7); [bk(g, (a+(i+.2)*(e-a)/n, 826.8, a+(i+.75)*(e-a)/n, 828.8), u+3.4, u+1, N) for i in range(n)]
    lig(g, x0, x1, 0, -D, y+.4, y+2, LOOD); schilddak(g, (x0-9, x1+9, 6, -D-9), y+.2, (478, 536, -D/2-1, -D/2-1), 777.4, 6.6, 5.2)
    k = (y-777.4)/(D/2+7); di = (y-803.4)/k
    for m in (400.6, 2*c-400.6):
        v, h0 = U+8, m-57; a, e = m-56.6, m+56.6; diep = 6-di; F = [((a, v, y+.1), (e, v, y+.1), (m, v-40, 803.4)), ((a, v, y+.1), (m, v-40, 803.4), (m, diep, 803.4), (a, 6, y+.1)), ((e, v, y+.1), (m, v-40, 803.4), (m, diep, 803.4), (e, 6, y+.1))]; [dakschild(g, p, 6.6, 5.2, LEI, 'recht', 1.8) for p in F]
        for p in (a, e): ligger(g, (p, -v, y), (m, 40-v, 803), 1.1, 1.1, LOOD)
        ligger(g, (m, 40-v, 803), (m, -diep, 803), 1.1, 1.1, LOOD)


def kruisstrook(h, a, e, y0, y1, n, u, b=2.2, mat=HOUT, vul=WIT):
    """Een smalle hoekstijl van twee posten met kruisen ertussen."""
    vakwand(h, (a+b/2, e-b/2), [y0+b/2, *[y0+(y1-y0)*i/n for i in range(1, n)], y1-b/2], u, 4, b, kruis={(0, j): 'x' for j in range(n)}, vul=vul, zak=1.2, bs=1.3, mat=mat)


def fig_8(g):
    T0, T1, L0, R1, U, tc = 853.4, 921.4, 752., 978., 14., 887.4; Dt, D = 58., 100.; goot = 1002.
    # de toren: hoekstrippen met kruisen en tussen de stijlen twee gekoppelde ramen boven elkaar
    def torenzijde(h, l, licht=1, dicht_=0):
        kruisstrook(h, 0, 13, 884, 1002, 9, 0); kruisstrook(h, l-13, l, 884, 1002, 9, 0); v1, v2 = box(13, 884, l-13, 927), box(13, 949, l-13, 1002); m = l/2; w = (l-26)/2
        if dicht_: bk(h, (13, 884, l-13, 1002), -1.2, -4, WIT); [bk(h, (13, y-1.2, l-13, y+1.2), 0, -4, HOUT) for y in (928, 945, 975)]; return
        for v, geb, ster in ((v1, 908, ((m-w/2, 894, 4.4), (m+w/2, 894, 4.4))), (v2, 972, ((m, 960, 6.4),))):
            _, a, _, e = v.bounds; O = [poort(m+s*w/2-w/2+2.4, m+s*w/2+w/2-2.4, e-7, geb, geb-5) for s in (-1, 1)]; st = [Polygon([(x+r*(1 if i % 2 else .62)*math.cos(math.pi*i/8), y+r*(1 if i % 2 else .62)*math.sin(math.pi*i/8)) for i in range(16)]) for x, y, r in ster]
            bk(h, v, -.4, -3.4, HOUT, [*O, *st]); [bk(h, q.buffer(.3), -2, -2.7, GLAS) for q in (*O, *st)]; [bk(h, unary_union([box(q.bounds[0], y-.35, q.bounds[2], y+.35) for y in (geb+3, geb+11, geb+18)]+[LineString([(q.centroid.x, 0), (q.centroid.x, 2e3)]).buffer(.35, cap_style=2)]).intersection(q), -1, -3, HOUT, klein=.05) for q in O]
            bk(h, (m-1.4, geb-3, m+1.4, e), .8, -1, HOUT); bk(h, (13, e-6.4, l-13, e-1), .4, -1, HOUT); [bk(h, q.buffer(1).difference(q), .1, -1, HOUT) for q in O]
        bk(h, (0, 942, l, 948), 1.4, -4, HOUT); h.paneel((14, 929, l-14, 940), 'o1+.8', 0, HOUT)
        # het balkonnetje met uitgezaagde plankjes
        for i in range(11): x = 14+(l-28)*i/11; bk(h, box(x+.2, 928.4, x+(l-28)/11-.2, 940.6).difference(Point(x+(l-28)/22, 934.4).buffer(.9, 6)), 5.2, 4, HOUT)
        bk(h, (13, 926.6, l-13, 929), 5.8, 3.4, HOUT); bk(h, (13, 940, l-13, 942.2), 5.8, 0, HOUT)
    W = [(T0, U), (T1, U), (T1, U-Dt), (T0, U-Dt)]
    for i, dicht_ in ((0, 0), (1, 0), (2, 1), (3, 1)): wandvlak(g, W[i], W[(i+1) % 4], lambda h, l: torenzijde(h, l, 1, dicht_))
    ring(g, W, 884, 'r1.6+.8 o2+1.8 r2.4+.8 z1.4+.8', HOUT); lig(g, T0+1, T1-1, U-1, U-Dt+1, 858, 880, WIT)
    def fries(h, l): X = [1.4, l*.24, l*.5, l*.76, l-1.4]; [bk(h, (x-1.4, 860, x+1.4, 877), 1, -1, HOUT) for x in X]; [(bk(h, (a+1.8, 864, e-1.8, 874.6), .2, -1.2, HOUT), h.paneel((a+3, 865.4, e-3, 873.4), 'o1+.7', .2, HOUT)) for a, e in zip(X, X[1:])]; bk(h, (0, 860, l, 863), 1.4, -1, HOUT); bk(h, (0, 874.8, l, 877.6), 1.4, -1, HOUT)
    [wandvlak(g, W[i], W[(i+1) % 4], fries) for i in range(4)]
    cu = U-Dt/2; E = [(827.4, U+26), (947.4, U+26), (947.4, U-Dt-26), (827.4, U-Dt-26)]                   # het flauwe tentdak met opgewipte hoeken
    for i in range(4): a, e = E[i], E[(i+1) % 4]; dakschild(g, [(*a, 859), (*e, 859), (tc+(e[0]-tc)*.05, cu+(e[1]-cu)*.05, 849.4), (tc+(a[0]-tc)*.05, cu+(a[1]-cu)*.05, 849.4)], 6, 5, LEI, 'recht', 1.4); ligger(g, (a[0], -a[1], 858.8), (tc, -cu, 849), 1.2, 1.2, LOOD); wandvlak(g, a, e, lambda h, l: (bk(h, (0, 857.6, l, 861.4), 0, -1.6, HOUT), [bk(h, [(x-2, 858), (x, 854.6), (x+2, 858)], .3, -1, HOUT) for x in (l*k for k in (.2, .35, .5, .65, .8))])); steel(g, [(a[0], 861), (a[0]+(3 if a[0] > tc else -3), 858), (a[0]+(3.6 if a[0] > tc else -3.6), 852)], 1.4, .5, a[1], 1, HOUT)
    [ligger(g, (x, -U-24, 860), (x, Dt-U+24, 860), 1.8, 2.6, HOUT) for x in (T0+3, T0+20, tc, T1-20, T1-3)]; [ligger(g, (829, -u, 862.4), (946, -u, 862.4), 1.8, 2, HOUT) for u in (U+16, U-Dt-16)]
    draaisel(g, tc, cu, [(.2, 820), (1.2, 824), (.8, 830), (1.8, 833), (1.2, 836), (2.4, 841), (2, 843), (4.4, 847), (4.8, 850.6)], LOOD); schoorsteen_(g, 855.6, cu-4, 12, 12, 815, 905, BAK, 13, 1.6); lig(g, 849, 862.4, cu+3, cu-11, 827, 829.6, N)
    # de lage vleugel links onder een lessenaarsdak
    Lw = [(L0, 0), (T0, 0), (T0, -D), (L0, -D)]; ram = box(783, 953, 826, 997); X = (754, 779.6, 829, 850.6); dy = lambda x: 921-(x-733.4)*28/126.6
    vakwand(g, X, (944.6, 974, 1002.4), 0, 5, 4, vul=WIT, zak=1.2, gaten=[box(781.6, 946.6, 827, 1000.4)], kruis={(i, j): 'x' for i in (0, 2) for j in (0, 1)}, bs=2.2)
    bk(g, (781.6, 946.6, 827, 1000.4), -1.2, -5, WIT, [ram]); q = [poort(m-9.6, m+9.6, 992, 965, 954.6) for m in (794, 815)]; bk(g, ram, .2, -4, HOUT, q); [venster_h(g, v, 3, [966, 974, 983], -.8, 2, 1, .6, HOUT) for v in q]; [bk(g, (781.6, y-1, 827, y+1), .4, -4, HOUT) for y in (951, 998)]; bk(g, (803.2, 946.6, 805.6, 951), .4, -4, HOUT)
    v = Polygon([(L0, 943), (L0, dy(L0)+4), (T0, dy(T0)+4), (T0, 943)]); bk(g, v, -1.2, -5, WIT); Hs = [box(x-1.4, 0, x+1.4, 943) for x in (753.4, 779, 805, 829)]+[box(780, 924.4, T0, 927)]+[box(x-.8, 0, x+.8, 925) for x in (785, 792, 798, 811, 817, 823)]; houtnet(g, [q_.intersection(v) for q_ in Hs], 0, -5, HOUT, binnen=v)
    dak = lambda a, e, u0, u1, d0, d1, mat, dik: bk(g, [(a, dy(a)+d0), (e, dy(e)+d0), (e, dy(e)+d1), (a, dy(a)+d1)], u0, u1, mat)
    dakschild(g, [(733.4, 16, 920), (733.4, -D-12, 920), (T0+8, -D-12, dy(T0+8)-1), (T0+8, 16, dy(T0+8)-1)], 6, 5, LEI, 'recht', 1.6); dak(733.4, T0, 16.6, 14, -2.2, 3.4, HOUT, 1); [ligger(g, (x, -14, dy(x)+4), (x, D+10, dy(x)+4), 2, 2.8, HOUT) for x in (736, L0+2, 779, 805, 829)]
    def achter(h, l, i):
        XX = [2+(l-4)*k/4 for k in range(5)]; O = [box(XX[1]+2, 952, XX[2]-2, 997)]+([box(XX[2]+2, 952, XX[3]-2, 997)] if l > 80 else []); vakwand(h, XX, (944.6, 974, 1002.4), 0, 5, 4, vul=WIT, zak=1.2, gaten=O, kruis={(j, k): 'x' for j in (0, 3) for k in (0, 1)}, bs=2.2); [venster_h(h, o, 2, 3, -.6, 3, 2, .7, HOUT) for o in O]
        t = (dy(L0)+4, dy(L0)+4) if i == 3 else (dy(T0)+4, dy(L0)+4); w = Polygon([(0, 943), (0, t[0]), (l, t[1]), (l, 943)]); bk(h, w, -1.2, -5, WIT); houtnet(h, [box(x-1.4, 0, x+1.4, 943).intersection(w) for x in XX], 0, -5, HOUT, binnen=w)
    om(g, Lw, achter, (2, 3)); lig(g, T0-4.6, T0, U-Dt, -D, dy(T0)+4, 1002, WIT)
    # de veranda rechts: posten, gezwenkte schoren, een borstwering en vier treden
    V0, V1 = T1+.4, 976.; uv, ua = 12., -46.
    dy2 = lambda x: 915+(x-T1)*11/44
    dakschild(g, [(T1+.4, uv+10, dy2(T1)), (T1+.4, ua-8, dy2(T1)), (985, ua-8, dy2(985)), (985, uv+10, dy2(985))], 6, 5, LEI, 'recht', 1.6); bk(g, [(T1+1, dy2(T1+1)-1.6), (985, dy2(985)-1.6), (985, dy2(985)+3), (T1+1, dy2(T1+1)+3)], uv+10.4, uv+8.4, HOUT); lig(g, T1, V1, uv, uv-3, 942, 947, HOUT); lig(g, T1, V1, ua+3, ua, 942, 947, HOUT); lig(g, V1-3, V1, uv, ua, 942, 947, HOUT)
    for x in (T1+2, 942.4, V1-1.6):
        for u in (uv-1.6, ua+1.6): lig(g, x-1.5, x+1.5, u+1.5, u-1.5, dy2(x)+2, 1002, HOUT) if x != 942.4 or u == uv-1.6 else None
    for a, e in ((T1+3.4, 941), (943.8, V1-3)):
        m, r = (a+e)/2, (e-a)/2; q = box(a, 947, e, 960).difference(unary_union([Point(m+s*r*.5, 958).buffer(r*.46, 12) for s in (-1, 1)])).difference(box(m-r*.9, 957.6, m+r*.9, 961)); bk(g, q, uv-1, uv-2.4, HOUT); draaisel(g, m, uv-1.7, [(1.2, 956), (1.6, 959), (.2, 964)], HOUT)
    balus(g, 946, V1, 992, 1005, [], 2.6, uv, 2.4, HOUT)
    wandvlak(g, (V1, uv), (V1, ua), lambda h, l: balus(h, 0, l, 992, 1005, [(l/2-1.4, l/2+1.4)], 2.6, 0, 2.4, HOUT)); wandvlak(g, (V1, ua), (T1, ua), lambda h, l: balus(h, 0, l, 992, 1005, [], 2.6, 0, 2.4, HOUT)); vaas_(g, 949, 992, 13, uv-1.4)
    lig(g, T1, V1+3, uv+2, ua-2, 1003.6, 1007, N); lig(g, T1+1, V1+1, uv, ua, 1007, 1018, N); trap_h(g, 924, 944, uv+2, 1004.6, 1018, 4, 4.2, N)
    # plint en tuinhek
    lig(g, L0-2, T0, 2.4, -D-2, 1007, 1018, N); lig(g, T0-2.4, T1+2, U+2.4, U-Dt-2, 1007, 1018, N); lig(g, L0-3, T0, 3.4, -D-3, 1003.6, 1007, HOUT); lig(g, T0-3, T1+2, U+3.2, U-Dt-2, 1003.6, 1007, HOUT)
    for i in range(12): x = 711+i*3.5; bk(g, [(x-1.1, 1017), (x-1.1, 993), (x, 990), (x+1.1, 993), (x+1.1, 1017)], -8, -9.2, HOUT)
    [bk(g, (709, y, L0-2, y+2.2), -9.2, -10.6, HOUT) for y in (997, 1010)]


def lucarne(g, m, w, y0, y1, top, u, diep, lood=1):
    """Een stenen dakvenster: raam met schuine ruitjes, pilasters, een schelp tussen twee naaldjes en een kapje naar achteren."""
    b = w*.62; q = box(m-b, y0+1, m+b, y1); bk(g, (m-w, y0-3, m+w, y1), u, u-3, N, [q]); venster_h(g, q, 2, 2, u-1, 1.8, 1, .5, HOUT, lood=2.4 if lood else 0); [pil(g, m+s*w*.84-w*.13, m+s*w*.84+w*.13, y1, y0-3, u+1.6, 2, voet=2, kap=2) for s in (-1, 1)]
    t = kapje(g, m-w-1.4, m+w+1.4, y0-3, 'r1.6+.6 r3.4 o1.4+1.2 r1.4+1.2 z1.2+.8', u+1.2); lig(g, m-w+.4, m+w-.4, u-3, u-diep, y0-3, y1, N); r = w*.66; k = (t-top)*.55
    bk(g, Polygon([(m+r*math.cos(math.radians(a)), t-k*math.sin(math.radians(a))) for a in range(0, 181, 12)]).buffer(0), u+1.4, u-2, N); [steel(g, [(m, t-.4), (m+r*.88*math.cos(math.radians(a)), t-k*.88*math.sin(math.radians(a)))], .3, r*.09, u+1.4, .8, N) for a in range(20, 180, 20)]
    draaisel(g, m, u-.4, [(.1, top), (.8, top+(t-k-top)*.45), (.5, top+(t-k-top)*.6), (w*.2, top+(t-k-top)*.8), (w*.24, t-k+.6)], N); [draaisel(g, m+s*w, u, [(.1, t-k*1.1), (1, t-k*.6), (.6, t-k*.45), (1.4, t-k*.2), (1.6, t)], N) for s in (-1, 1)]
    zadeldak_h(g, m, t-k*.9, [(w+1, t)], u-1.6, u-diep, 5, 4, LEI, 'recht', 1.4, vorst=.7)


def spits_kap(g, V0, y0, V1, y1, b=6, h=5):
    """Een steile afgeknotte kap tussen twee rechthoeken (x0, x1, uit voor, uit achter)."""
    schilddak(g, V0, y0, V1, y1, b, h, LEI, 'recht', 2., LOOD, LOOD, 1.2)


def fig_9(g):
    x0, x1, c, D, U = 122., 473.4, 297.7, 128., 12.; a1, b0 = 208.6, 386.8; P = [(x0, U), (a1, U), (a1, 0), (b0, 0), (b0, U), (x1, U), (x1, -D), (x0, -D)]; V = [(x0, U), (x1, U), (x1, -D), (x0, -D)]; M = (169., 2*c-169.)

    def groot(h, m, u=0.):
        """Het venster van een paviljoen: ruiten met ringen tussen pilasters, met een kroonlijst en een opzetstuk."""
        q = box(m-18, 1361, m+18, 1416); venster_h(h, q, 2, [1379], u-1.8, 2.4, 1.6, 1.4, HOUT)
        for s in (-1, 1):
            for y in (1370, *(1385+j*7.6 for j in range(4))): o = Point(m+s*8.6, y).buffer(3.6, 8); bk(h, o.difference(o.buffer(-.7)), u-2, u-3.4, LOOD, klein=.1); [bk(h, (min(m+s*8.6+k*3.6, m+s*8.6+k*7), y-.3, max(m+s*8.6+k*3.6, m+s*8.6+k*7), y+.3), u-2.2, u-3.4, LOOD, klein=.1) for k in (-1, 1)]
            pil(h, m+s*21.4-2.4, m+s*21.4+2.4, 1417, 1358, u+2.4, 3, voet=3, kap=4, groef=2)
        t = kapje(h, m-24.4, m+24.4, 1358, 'r2.4+.8 r2.6 o1.6+1.6 r1.6+1.6 z1.4+.8', u+2); bk(h, [(m-19, t), (m-12, t-5), (m-5, t-6.6), (m-5, t-1), (m+5, t-1), (m+5, t-6.6), (m+12, t-5), (m+19, t)], u+4, u-1, N); draaisel(h, m, u+3, [(.6, t-10), (2, t-8), (2.6, t-5), (1.4, t-2), (2.6, t)], N); return q

    def muurdeel(h, a, e, A, u=0., d=5., hoeken=(1, 1)):
        q = [groot(h, m, u) for m in A]; blokwerk(h, (a, 1345, e, 1418), 12, 11, u, q, d=d)
        for s, k in ((0, hoeken[0]), (1, hoeken[1])):
            if k: p = a if not s else e-9.4; pil(h, p, p+9.4, 1417, 1346, u+1.8, 2.6, voet=4, kap=5); h.knop(p+4.7, 1384, 2.6, 'r.6+1 o1+.6 r1-.4', u+1.8); h.paneel((p+2.4, 1356, p+7, 1378), 'o.8+.6', u+1.8); h.paneel((p+2.4, 1390, p+7, 1409), 'o.8+.6', u+1.8)
        p = [(a, a+9.4), (e-9.4, e)]+[(m-24, m-19) for m in A]+[(m+19, m+24) for m in A]; bk(h, (a, 1417, e, 1442), u, u-d, N); balus(h, a, e, 1417.6, 1430.6, p, 2.7, u+4.2, 3.4)
    muurdeel(g, x0, a1, (M[0],), U, 8, (1, 0)); muurdeel(g, b0, x1, (M[1],), U, 8, (0, 1)); om(g, V, lambda h, l, i: muurdeel(h, .3, l-.3, (l*.3, l*.7) if i != 2 else [l*k for k in (.1, .3, .5, .7, .9)]))
    # onderbouw in blokken die naar beneden uitlopen
    for n in range(4):
        k = 2.6+1.6*n; y = 1442+n*7.6
        for a, e, u in ((x0-k, a1+1, U+k), (b0-1, x1+k, U+k), (a1, 252, 2+k), (2*c-252, b0, 2+k)): blokwerk(g, (a, y, e, y+7.6), 1, 13+n, u, d=k+4)
        om(g, V, lambda h, l, i: blokwerk(h, (-k, y, l+k, y+7.6), 1, 13+n, k, d=k+4))
    ring(g, P, 1442.6, 'r2.4+3.4 o3-1 r1.6+1.6 r2-1 r3', zak=6); ring(g, V, 1473, 'r1.6+9.6', zak=6)
    # de open voorhal met acht zuilen, de pui erachter
    for x in (213, 226, 247, 279.6): [(zuiltje(g, q, 1412, 1350, 3, -4.4), draaisel(g, q, -4.4, [(3.5, 1390), (3.7, 1391), (3.7, 1394), (3.5, 1395)], N), lig(g, q-4.4, q+4.4, 0, -8.8, 1412, 1431, N), bk(g, [(q, 1417), (q+3, 1423), (q, 1429), (q-3, 1423)], .8, -.4, N)) for q in (x, 2*c-x)]
    lig(g, a1, b0, -1, -46, 1429.4, 1442, N); lig(g, a1, b0, 2, -5, 1440, 1472, MORTEL); lig(g, a1, b0, -9, -46, 1340, 1345, WIT); d0 = box(c-15.4, 1361, c+15.4, 1430); ds = [box(c+s*39.4-8, 1361, c+s*39.4+8, 1430) for s in (-1, 1)]; dw = [box(c+s*70-7, 1366, c+s*70+7, 1412) for s in (-1, 1)]
    bk(g, (a1-3, 1340, b0+3, 1431), -46, -49, WIT, [d0, *ds, *dw]); [lig(g, a, e, U, -46, 1340, 1442, N) for a, e in ((a1-4, a1), (b0, b0+4))]
    for v in (d0, *ds): g.deur(v, 2 if v is d0 else 1, ((0, .16), (.2, .72), (.78, 1.)), -47.4, HOUT, 2, 'o1.1+.8', 1.6, (1, 2)); bk(g, box(v.bounds[0]-2.6, 1358, v.bounds[2]+2.6, 1430).difference(v), -45, -47, N)
    [raam_(g, v, -46, 2, 3, 2, 1) for v in dw]
    for a, e in ((217, 222), (230, 243)): [balus(g, *sorted((p, q)), 1417.6, 1430.6, [], 2.6, -2.6, 3.4) for p, q in ((a, e), (2*c-a, 2*c-e))]
    # de bordestrap waaiert naar beneden uit tussen gebogen wangen
    n = 13; W = lambda t: 47+48*max(0, (t-.28)/.72)**1.35; r0 = 2.
    for i in range(n):
        t = (i+1)/n; y = 1431+t*3.15*n-3.15; w = W(t); u = r0+i*3.4; lig(g, c-w, c+w, u+3.5, r0-8, y+.15, y+3.15, N)
        for s in (-1, 1): p = c+s*W(i/n); q = c+s*(w+4); lig(g, *sorted((p-s*.6, q)), u+3.8, u-.3, y-2.6, 1472, N)
        for s in (-1, 1): w and draaisel(g, c+s*(w+2), u+2, [(1.7, y-4), (2, y-3.4), (2, y-2.4)], N) if i == n-1 else None
    # hoofdgestel, balustrade en de vloeren
    for a, e, u, d in ((x0, a1, U, 12), (a1, b0, 0, 9), (b0, x1, U, 12)): bk(g, (a, 1322, e, 1345), u, u-d, N); n = round((e-a)/9); [(bk(g, (a+(i+.1)*(e-a)/n, 1333, a+(i+.32)*(e-a)/n, 1340.6), u+2.4, u-1, N), g.knop(a+(i+.66)*(e-a)/n, 1337, 1.8, 'r.4+.8 o.8+.6', u, N)) for i in range(n)]
    om(g, V, lambda h, l, i: (bk(h, (.3, 1322, l-.3, 1345), 0, -5, N), [bk(h, (l*(j+.1)/16, 1333, l*(j+.32)/16, 1340.6), 2.4, -1, N) for j in range(16)])); ring(g, P, 1346.6, 'r2.6+1 r1.6+.6 r1.2+.8'); y = ring(g, P, 1333.4, 'r1.6+1.2 o2+1.8 r1.4+.8 r3.4+3 z3+1.8'); lig(g, x0, x1, 0, -D, y+.6, y+2.4, LOOD)
    vloeren(g, x0, x1, D, (1428,), -44)
    B_ = [(x0, a1, U-1, [(x0, x0+8), (156, 160), (178, 182), (a1-7, a1)]), (a1, b0, -1, [(222, 227), (245, 250), (277, 282), (2*c-282, 2*c-277), (2*c-250, 2*c-245), (2*c-227, 2*c-222)]), (b0, x1, U-1, [(b0, b0+7), (2*c-182, 2*c-178), (2*c-160, 2*c-156), (x1-8, x1)])]
    for a, e, u, p in B_: balus(g, a, e, 1308.6, y, p, 2.7, u, 4)
    om(g, V, lambda h, l, i: balus(h, 4, l-4, 1308.6, y, [(4, 11), (l/2-3, l/2+3), (l-11, l-4)], 2.7, -1, 4)); [vaas_(g, q, 1308.6, 11, u) for x, u in ((x0+4, U-3), (158, U-3), (180, U-3), (a1-3.6, U-3), (224.6, -3), (279.6, -3)) for q in (x, 2*c-x)]
    # paviljoendaken met kam en pironnen, dakvensters en schoorstenen
    for m in M:
        w = 38; sm = -1 if m < c else 1; spits_kap(g, (m-w, m+w, U-6, -D+42), 1309, (m-9, m+9, -34, -D+72), 1203, 6, 5.4); L_ = doos(m-9, m+9, D-72, -34); ring(g, L_, 1206, 'r2+1 o2+1 r2+.6 r2-1.4', LOOD, zak=6)
        [wandvlak(g, L_[i], L_[(i+1) % 4], lambda h, l: [bk(h, [(x-1, 1198.4), (x, 1195), (x+1, 1198.4)], 0, -.6, STAAL) for x in (1.4+j*(l-2.8)/max(1, round(l/3)) for j in range(round(l/3)+1))]) for i in range(4)]
        for x in (m-6.6, m+6.6): spies(g, x, 1199, 1165, -44, .8, [(1183, 2), (1190, 1.4)])
        lucarne(g, m, 11.4, 1283, 1309, 1243, U-7, 34)
        draaisel(g, m+sm*38, -56, [(.1, 1243), (2.6, 1260), (1.4, 1262), (3.4, 1266), (2.4, 1270)], N); lig(g, m+sm*38-3.6, m+sm*38+3.6, -52.4, -59.6, 1270, 1320, N); ring(g, [(m+sm*38-3.6, -52.4), (m+sm*38+3.6, -52.4), (m+sm*38+3.6, -59.6), (m+sm*38-3.6, -59.6)], 1274, 'r1.4+1 o1.4+1.2 r1.4+.8', N, zak=2)
        schoorsteen_(g, m-sm*41.6, -86, 9, 9, 1214, 1318, N, 13, 1.8); lig(g, m-sm*41.6-5.2, m-sm*41.6+5.2, -80.8, -91.2, 1273, 1277, N)
    # het midden: een opbouw met ronde vensters, de hoge kap, een groot dakvenster en de lantaarn
    y2 = 1262; q0 = Point(c, 1296).buffer(8.4, 12); qs = [schaal_(Point(c+s*40, 1296).buffer(1, 12), 6.6, 8.6) for s in (-1, 1)]; z0, z1 = 239, 2*c-239; uv = -7.; ua = -D+24; bk(g, (z0, 1268, z1, 1322), uv, uv-4, N, [q0, *qs]); Z = [(z0, uv), (z1, uv), (z1, ua), (z0, ua)]
    om(g, Z, lambda h, l, i: (bk(h, (.3, 1268, l-.3, 1322), 0, -4, N), [h.paneel((l*k+4, 1284, l*k+l/3-4, 1304), 'o1.4+1', 0) for k in (0, 1/3, 2/3)]))
    for q, r in ((q0, 3.6), *((v, 2.6) for v in qs)): o = schaal_(q, 1+r/8.4, 1+r/8.4); bk(g, o.difference(q), uv+1.2, uv-1, N); bk(g, q.buffer(.3), uv-1.6, uv-2.6, GLAS); a = q.bounds; [bk(g, d, uv-1, uv-2.8, HOUT, klein=.1) for d in (box(q.centroid.x-.5, a[1], q.centroid.x+.5, a[3]).intersection(q), box(a[0], 1295.5, a[2], 1296.5).intersection(q))]; [g.knop(q.centroid.x+(a[2]-a[0]+r)/2*math.cos(t), 1296+(a[3]-a[1]+r)/2*math.sin(t), .8, 'k.8+.8', uv+1.2, N) for t in (math.pi*j/8 for j in range(16))]
    for x in (z0+4, 268, 279): [pil(g, p-2.4, p+2.4, 1322, 1283, uv+2, 2.6, voet=3, kap=4) for p in (x, 2*c-x)]
    y3 = ring(g, Z, 1283, 'r2+1 r5-.6 r1.4+1.4 o1.8+1.8 r2.4+2.4 z2.4+1.2'); lig(g, z0+3, z1-3, uv-3, ua+3, 1260, y3+1, N); ring(g, [(z0+3, uv-3), (z1-3, uv-3), (z1-3, ua+3), (z0+3, ua+3)], 1262, 'r1+.8 z1.2+.8', N); [vaas_(g, p, 1260, 10, uv-5) for x in (z0+6, 267, 279.6) for p in (x, 2*c-x)]
    cu = (uv+ua)/2; spits_kap(g, (243.6, 2*c-243.6, uv-5, ua+5), 1259, (c-19.4, c+19.4, cu+19.4, cu-19.4), 1160, 6, 5.4); lucarne(g, c, 13.6, 1229, 1260, 1175, uv-6, 40)
    for s in (-1, 1): schoorsteen_(g, c+s*55.4, cu-8, 8.4, 8.4, 1164, 1268, N, 15, 2); lig(g, c+s*55.4-5, c+s*55.4+5, cu-3, cu-13, 1226, 1229, N)
    draaisel(g, c, cu, [(17, 1140), (18.6, 1141.6), (18.6, 1143), (16.4, 1144.4), (15.6, 1147), (16.4, 1151), (18.4, 1153.6), (18.4, 1156), (20, 1157.4), (20, 1160.4)], LOOD, 4); T = doos(c-19.8, c+19.8, 19.8-cu, cu+19.8)
    for i in range(4): wandvlak(g, T[i], T[(i+1) % 4], lambda h, l: [bk(h, [(l*j/6, 1160), (l*(j+1)/6, 1160), (l*(j+.5)/6, 1166.4)], .9, -.3, LOOD) for j in range(6)]); q = doos(c-16, c+16, 16-cu, cu+16); wandvlak(g, q[i], q[(i+1) % 4], lambda h, l: balus(h, 0, l, 1127, 1140, [(0, 3), (l/2-1.4, l/2+1.4), (l-3, l)], 2.6, 0, 3, LOOD))
    for i in range(8): t = math.radians(22.5+45*i); zuiltje(g, c+11.4*math.sin(t), 1140, 1108, 1.6, cu+11.4*math.cos(t), N)
    draaisel(g, c, cu, [(12, 1099), (14.4, 1100), (13.6, 1102), (12.6, 1104.4), (12.6, 1108)], N, 8); draaisel(g, c, cu, [(12*math.cos(math.radians(a)), 1099-19*math.sin(math.radians(a))) for a in range(86, -1, -10)]+[(12, 1099)], LOOD, 8); [straal(g, c, lambda h: steel(h, [(12.9*math.cos(math.radians(a)), 1099-19*math.sin(math.radians(a))) for a in range(0, 88, 8)], .5, .4, 0, 1, LOOD), [22.5+45*i for i in range(8)], cu)]; spies(g, c, 1081, 1046, cu, .8, [(1075, 1.8), (1068, 1.2), (1062, 1)])


def ruitraam(h, v, u, boog=1, lood=2.6, st=1.2):
    """Een vensterlicht met schuine ruitjes, van boven zo nodig getoogd."""
    a, t, e, b = v; w = (e-a)/2; q = poort(a, e, b, t+w*.7, t) if boog else box(*v); venster_h(h, q, 1, 1, u, 2.4, st, .5, HOUT, lood=lood); return q


def fig_10(g):
    """Vakwerk op een stenen onderbouw, met een hoektoren, een topgevel, een zijvleugel en een lage aanbouw met portiek."""
    D, Uv = 156., 8.; lijn = lambda x0, y0, x1, y1, b: LineString([(x0, y0), (x1, y1)]).buffer(b/2, cap_style=2)

    def hoekstenen(h, x, kant, y0, y1, u=0.):
        n = max(2, round((y1-y0)/9)); s = (y1-y0)/n
        for i in range(n): l = 14 if i % 2 else 8.4; bk(h, (min(x, x+kant*l), y0+i*s+.4, max(x, x+kant*l), y0+(i+1)*s-.4), u+1, u-1, N)

    def natuursteen(h, v, u=0., gaten=(), d=6.):
        """Gebroken steen: een glad muurvlak met hier en daar een laag die iets uitsteekt."""
        q = h.vorm(v); G = unary_union([h.vorm(p) for p in gaten]) if gaten else Polygon(); q = q.difference(G); bk(h, q, u, u-d, WIT); a, t, e, b = q.bounds; j = 0; y = t+4
        while y < b-3:
            x = a+3+(j*37) % 23
            while x < e-10: k = 7+(j*5+int(x)*3) % 9; s = box(x, y, x+k, y+3); q.buffer(-1).contains(s) and not s.intersects(G.buffer(9)) and bk(h, s, u+.5, u-1, N); x += k+13+(j*11+int(x)) % 17; j += 1
            y += 7.4

    def sokkel(h, a, e, u=0., gaten=(), links=1, rechts=1):
        """De voet van zware lagen die naar beneden uitloopt."""
        for i in range(5): k = .8+1.7*i; y = 1439+i*7.4; bk(h, (a-k*links, y+.4, e+k*rechts, y+7.2), u+k, u-6, N, gaten); bk(h, (a-(k-.6)*links, y, e+(k-.6)*rechts, y+7.4), u+k-.6, u-5.8, MORTEL, gaten)

    def kruisraam(h, a, e, u=0.):
        """Een dubbel venster met bovenlichten in schuine ruitjes en een omlijsting van in- en uitspringende blokken."""
        m = (a+e)/2; O = [box(a, 1365, m-2, 1385), box(m+2, 1365, e, 1385), box(a, 1390, m-2, 1416), box(m+2, 1390, e, 1416)]; V_ = box(a-3, 1362, e+3, 1418); bk(h, V_, u-.6, u-5, N, O); [venster_h(h, o, 1, 1, u-2, 2.4, 1.1, .5, HOUT, lood=2.6 if n < 2 else 0) for n, o in enumerate(O)]
        for i in range(8): y = 1362+i*7; k = 6.4 if i % 2 else 3.4; [bk(h, (min(p, p+s*k), y+.3, max(p, p+s*k), y+6.7), u+1, u-1, N) for p, s in ((a-3, -1), (e+3, 1))]
        bk(h, (a-6, 1418, e+6, 1421.4), u+2.4, u-1, N); return V_
    # het stenen onderhuis: hoofdvak, rechtervleugel, aanbouw links
    A = [kruisraam(g, 732, 766), kruisraam(g, 782.6, 817.4)]; K = [poort(m-9, m+9, 1476, 1460, 1455) for m in (747.4, 799.4)]; natuursteen(g, (699, 1357, 850, 1440), 0, A); hoekstenen(g, 699.4, 1, 1370, 1440); hoekstenen(g, 850, -1, 1361, 1440); sokkel(g, 699, 850, 0, K, 0, 1); [venster_h(g, q, 3, 1, 2, 2, 1, .6, STAAL) for q in K]; [g.boogstenen(m, 1462, 9.4, 14, 5, 7, 160, 20, .5, N, 1) for m in (747.4, 799.4)]
    Rv = -7.; B = kruisraam(g, 883, 918, Rv); natuursteen(g, (850, 1360, 957, 1440), Rv, [B]); hoekstenen(g, 957, -1, 1361, 1440, Rv); sokkel(g, 850, 957, Rv, (), 0, 1)
    V = [(699, 0), (957, Rv), (957, -D), (699, -D)]
    def rechts(h, l): q = [kruisraam(h, l*k-17, l*k+17) for k in (.3, .72)]; natuursteen(h, (.3, 1360, l-.3, 1440), 0, q); hoekstenen(h, 0, 1, 1361, 1440); hoekstenen(h, l, -1, 1361, 1440); sokkel(h, 0, l)
    def achter(h, l): q = [kruisraam(h, l*k-17, l*k+17) for k in (.18, .5, .82)]; natuursteen(h, (.3, 1360, l-.3, 1440), 0, q); hoekstenen(h, 0, 1, 1361, 1440); hoekstenen(h, l, -1, 1361, 1440); sokkel(h, 0, l)
    wandvlak(g, (957, Rv), (957, -D), rechts); wandvlak(g, (957, -D), (572, -D), achter); lig(g, 699, 704, -1, -D, 1345, 1440, WIT)
    W0 = -30.; v = poort(652, 668.6, 1418, 1390, 1383); natuursteen(g, (572, 1357, 699, 1440), W0, [v]); hoekstenen(g, 572, 1, 1361, 1440, W0); sokkel(g, 572, 640, W0, (), 1, 0); bk(g, box(645, 1379, 675.6, 1420).difference(v), W0+1, W0-1, N); venster_h(g, v, 1, [1392], W0-1.6, 2.4, 1.6, 1, HOUT, lood=2.6); bk(g, (643, 1418, 677.6, 1421.4), W0+2.4, W0-1, N)
    wandvlak(g, (572, -D), (572, W0), lambda h, l: (natuursteen(h, (.3, 1346, l-.3, 1440), 0, q := [kruisraam(h, l/2-17, l/2+17)]), hoekstenen(h, 0, 1, 1361, 1440), hoekstenen(h, l, -1, 1361, 1440), sokkel(h, 0, l)))
    # portiek: borstwering van steen, post met schoren, leuning
    natuursteen(g, (618, 1421, 699, 1440), 0); sokkel(g, 618, 699, 0, (), 1, 0); hoekstenen(g, 619, 1, 1421, 1440); lig(g, 617, 699, 1.4, -6, 1417, 1421, HOUT); wandvlak(g, (618, W0), (618, 0), lambda h, l: (natuursteen(h, (0, 1421, l-.3, 1440), 0), sokkel(h, 0, l, 0, (), 0, 1))); lig(g, 618, 699, -6, W0, 1436, 1440, N)
    lig(g, 622.6, 630.4, 1, -7, 1364, 1420, HOUT); draaisel(g, 626.5, -3, [(4.4, 1420), (5.6, 1422), (4.8, 1426), (1, 1429.6)], HOUT); draaisel(g, 626.5, -3, [(5.6, 1360), (6.2, 1366), (5, 1370), (6, 1373), (4.4, 1377)], HOUT, 4); [bk(g, LineString([(626.5+s*3, 1378), (626.5+s*6, 1366), (626.5+s*14, 1357)]).buffer(1.8, cap_style=2), -1, -5, HOUT) for s in (-1, 1)]
    lig(g, 612, 676, 1.6, -7.6, 1349, 1357.6, HOUT); lig(g, 622, 631, 1, W0, 1349, 1357, HOUT); lig(g, 566, 626, W0+4, W0-2, 1349, 1357.6, HOUT); [bk(g, LineString([(572, 1380), (568, 1366), (558, 1353)]).buffer(1.8, cap_style=2), u, u-4, HOUT) for u in (W0+2, -D+4)]
    # vakwerk van de topgevel, een weinig uitgekraagd
    m, yn = 774., 1145.; hel = 112/81; top = Polygon([(731, 1347), (731, yn+3+hel*43), (m, yn+3), (856, yn+3+hel*82), (858, 1347)]); posten = [(733, 4), (744, 4), (758, 3.6), (m, 4), (791, 3.6), (806, 4), (821, 4), (838, 4), (856, 4.6)]
    hout = [box(x-b/2, 1262, x+b/2, 1346) for x, b in posten]+[box(700, y-b/2, 860, y+b/2) for y, b in ((1346, 6), (1326, 4), (1295, 4), (1262, 5), (1238, 4), (1205, 3.6), (1190, 4))]+[lijn(p, 1344, q, 1328, 2.4) for a, e in ((744, 758), (758, m), (m, 791), (791, 806)) for p, q in ((a, e), (e, a))]+[lijn(836, 1344, 856, 1300, 3), lijn(840, 1328, 856, 1344, 3)]
    hout += [box(x-1.8, 1190, x+1.8, 1262) for x in (758, 791)]+[box(m-1.6, 1146, m+1.6, 1262), box(742, 1206, 745.4, 1262), box(819.6, 1216, 823, 1262), box(829, 1236, 832, 1262)]+[lijn(736, 1262, 758, 1206, 3), lijn(812, 1262, 791, 1206, 3), lijn(762, 1260, m, 1243, 2.4), lijn(786, 1260, m, 1243, 2.4), lijn(798, 1260, 820, 1222, 3), lijn(800, 1240, 818, 1260, 3)]
    vens = [*[(a, 1271, e, 1292) for a, e in ((761, 771), (777, 788))], *[(a, 1299, e, 1323) for a, e in ((761, 771), (777, 788))], *[(a, 1209, e, 1235) for a, e in ((761, 771), (777, 788))], (735.6, 1299, 741.8, 1323), (808.6, 1299, 818.4, 1323)]; O = [ruitraam(g, v, Uv-.4, v[1] < 1295) for v in vens]; Oo = unary_union([o.buffer(1.4, join_style=2) for o in O])
    [bk(g, o.buffer(1.5, join_style=2).difference(o), Uv+.2, Uv-3.4, HOUT) for o in O]; houtnet(g, [q.difference(Oo) for q in hout], Uv, Uv-6, HOUT, binnen=top); bk(g, top, Uv-1.3, Uv-5.4, WIT, [Oo]); lig(g, 699, 858, Uv, -4, 1343, 1349, HOUT); lig(g, 700, 858, Uv-1, -2, 1349, 1357, N); [lig(g, x-1.6, x+1.6, Uv+1.6, 0, 1345, 1349, HOUT) for x in range(738, 856, 9)]
    # de open versiering in de top: een gebogen balk, twee klaverbladen en windveren met knoppen
    boogb = LineString([(m+62*math.sin(math.radians(a)), 1252-62*math.cos(math.radians(a))) for a in range(-52, 53, 4)]).buffer(2, cap_style=2).intersection(top); bk(g, boogb, Uv+7, Uv+4, HOUT); tr = Polygon([(m, 1152), (m+25, 1188), (m-25, 1188)]); kl = [unary_union([Point(m+s*10+x, y).buffer(3.4, 7) for x, y in ((0, 1173), (-2.8, 1180), (2.8, 1180))]) for s in (-1, 1)]; bk(g, tr, Uv+6.6, Uv+4.4, HOUT, kl); bk(g, (m-2, 1140, m+2, 1192), Uv+8, Uv+4, HOUT); bk(g, (742, 1187, 806, 1191), Uv+7.6, Uv+3.6, HOUT)
    nu_ = (Rv-D)/2
    for s, L_ in ((-1, 57), (1, 84)):
        bk(g, [(m, yn-3), (m+s*L_, yn-3+hel*L_), (m+s*L_, yn+5+hel*L_), (m, yn+5)], Uv+9, Uv+6.4, HOUT); n = round(L_/4.2)
        for i in range(n): x = (i+.5)*L_/n; g.knop(m+s*x, yn+1+hel*x, 1.2, 'k1.2+1', Uv+9, KOPS)
        dakschild(g, [(m, Uv+8, yn-3.2), (m+s*L_, Uv+8, yn-3.2+hel*L_), (m+s*L_, 0 if s > 0 else -12, yn-3.2+hel*L_), (m, nu_, yn-3.2)], 6, 5, PAN, 'recht', 2)
    lig(g, m-1.4, m+1.4, Uv+8, nu_, yn-5.2, yn-2.4, PAN); draaisel(g, m, Uv+4, [(.4, 1124), (3.4, 1146)], LOOD, 4); spies(g, m, 1126, 1100, Uv+4, .7, [(1106, 1.4), (1114, 1.2), (1117, 2), (1122, 1.6)]); bk(g, [(m, 1101), (m+2, 1106), (m, 1110), (m-2, 1106)], Uv+4.6, Uv+3.4, STAAL)
    # de rechtervleugel: vakwerk onder een doorlopend dak met klossen
    def vleugel(h, a, e, X, ramen, u=0., schoor=()):
        Y = (1266, 1295, 1327, 1346); O = [ruitraam(h, v, u-.4, v[1] < 1290) for v in ramen]; o = unary_union([q.buffer(1.4, join_style=2) for q in O]); w = box(a, 1258, e, 1349); H_ = [box(x-2, 1258, x+2, 1349) for x in X]+[box(a, y-2.2, e, y+2.2) for y in Y]+[lijn(*q, 3) for q in schoor]
        [bk(h, q.buffer(1.5, join_style=2).difference(q), u+.2, u-3.4, HOUT) for q in O]; houtnet(h, [q.difference(o) for q in H_], u, u-6, HOUT, binnen=w); bk(h, w, u-1.3, u-5.4, WIT, [o]); bk(h, (a, 1349, e, 1353), u-1, u-6, HOUT); bk(h, (a, 1353, e, 1361), u+.6, u-6, N)
    vleugel(g, 858, 957.6, (861, 883, 901, 918, 938, 955), [(886, 1273, 898.4, 1292), (903.6, 1273, 915.6, 1292), (886, 1299, 898.4, 1323), (903.6, 1299, 915.6, 1323)], Rv+2, ((938, 1344, 954, 1300), (939, 1328, 955, 1344)))
    def zijkant(h, l): X = [2.4+(l-4.8)*k/8 for k in range(9)]; vleugel(h, .3, l-.3, X, [(X[i]+3.4, y0, X[i+1]-3.4, y1) for i in (2, 5) for y0, y1 in ((1273, 1292), (1299, 1323))], 0, ((X[0], 1344, X[1], 1300), (X[8], 1344, X[7], 1300))); w = Polygon([(-1, 1259), (l+1, 1259), (l/2, 1144)]); bk(h, w, -1.3, -5.4, WIT); houtnet(h, [lijn(0, 1260, l/2, 1146, 4), lijn(l, 1260, l/2, 1146, 4), box(l/2-2, 1140, l/2+2, 1262), box(0, 1226, l, 1230), box(0, 1192, l, 1196), box(X[2]-2, 1190, X[2]+2, 1262), box(X[6]-2, 1190, X[6]+2, 1262)], 0, -6, HOUT, binnen=w)
    wandvlak(g, (957.6, Rv+2), (957.6, -D-2), zijkant); wandvlak(g, (957.6, -D-2), (699, -D-2), lambda h, l: vleugel(h, .3, l-.3, [2.4+(l-4.8)*k/12 for k in range(13)], [(2.4+(l-4.8)*k/12+3.4, y0, 2.4+(l-4.8)*(k+1)/12-3.4, y1) for k in (2, 5, 6, 9) for y0, y1 in ((1273, 1292), (1299, 1323))])); lig(g, 699, 705, -30, -D-2, 1258, 1350, WIT)
    nu = (Rv-D)/2; [dakschild(g, [(857 if s else m, p, 1254), (975, p, 1254), (975, nu, 1137), (m, nu, 1137)], 6, 5, PAN, 'recht', 2.2) for p, s in ((Rv+14, 1), (-D-14, 0))]; [straal_plank(g, m+1.4, nu, s, Polygon([(0, 1134), (84, 1251), (84, 1259), (0, 1146)]), 2, WIT) for s in (-1, 1)]; wandvlak(g, (m, -D), (m, 0), lambda h, l: bk(h, [(0, 1262), (l, 1262), (l+nu, 1142)], 0, -4, WIT)); lig(g, m, 975, nu+1.6, nu-1.6, 1135, 1138.6, PAN)
    lig(g, 858, 975, Rv+15.4, Rv+13, 1253, 1260, HOUT); [g.knop(862+i*5.2, 1256, 1, 'k1+.8', Rv+15.4, KOPS) for i in range(22)]; lig(g, 858, 975, Rv+11, Rv+7, 1265, 1270, HOUT); [lig(g, x-2, x+2, Rv+12, Rv, 1260, 1265.4, HOUT) for x in (866, 882, 900, 918, 936, 953, 971)]; straal_plank(g, 974, nu, 1, Polygon([(0, 1134), (Rv+15-nu, 1252), (Rv+15-nu, 1261), (0, 1143)])); straal_plank(g, 974, nu, -1, Polygon([(0, 1134), (Rv+15-nu, 1252), (Rv+15-nu, 1261), (0, 1143)]))
    [bk(g, LineString([(956, 1297), (959, 1283), (973, 1271)]).buffer(2, cap_style=2), u, u-4, HOUT) for u in (Rv+2, nu+2, -D+4)]; [lig(g, 957, 975, u, u-4, 1266, 1270, HOUT) for u in (Rv+2, nu+2, -D+4)]
    # lagere kap achter de toren en de dakkapel, de schoorsteen
    yl = 1184; [dakschild(g, [(690, p, 1254), (749, p, 1254), (749, nu, yl), (690, nu, yl)], 6, 5, PAN, 'recht', 2.2) for p in (-2, -D-14)]; wandvlak(g, (699, -D), (699, 0), lambda h, l: bk(h, [(0, 1260), (l, 1260), (l/2-3, 1190)], 0, -5, WIT)); lig(g, 690, 749, nu+1.4, nu-1.4, 1182, 1185.4, PAN)
    q = poort(894, 906.6, 1235, 1222); f = lambda y: Rv+14-(1254-y)*(Rv+14-nu)/117; uk = f(1237)+1; bk(g, [(890, 1237), (890, 1222), (900, 1210), (910, 1222), (910, 1237)], uk, uk-3, HOUT, [q]); bk(g, q, uk-1.4, uk-2.4, GLAS); lig(g, 890.6, 909.4, uk-3, uk-24, 1222, 1237, HOUT); zadeldak_h(g, 900, 1206, [(13, 1224.4)], uk+3, uk-28, 5, 4, PAN, 'recht', 1.6)
    lig(g, 840, 856.6, nu+20, nu+3, 1138, 1166, BAK); lig(g, 843, 853.6, nu+17, nu+6, 1120, 1140, BAK); draaisel(g, 848.3, nu+11.5, [(8.8, 1113), (8.8, 1118), (6, 1122)], N, 4); draaisel(g, 848.3, nu+11.5, [(.2, 1101), (9, 1113.4)], PAN, 4); ring(g, doos(840, 856.6, -nu-3, nu+20), 1146, 'r1.4+1 r1+.6', N, zak=2)
    # de aanbouw links: zadeldak met een hoekschild boven het portiek
    ul = -92.; dl = [dakschild(g, [(556.6, p, 1339), (e, p, 1339), (e, ul, 1247), (556.6, ul, 1247)], 6, 5, PAN, 'recht', 2.2) for p, e in ((W0+10, 699), (2*ul-W0-10, 699))]; lig(g, 556.6, 699, ul+1.6, ul-1.6, 1245, 1248.6, PAN); [straal_plank(g, 557.4, ul, s, Polygon([(0, 1244), (W0+11-ul, 1337), (W0+11-ul, 1346), (0, 1253)])) for s in (-1, 1)]
    lig(g, 556.6, 622, W0+11.4, W0+9, 1338, 1345, HOUT); [g.knop(560+i*5.4, 1341.4, 1, 'k1+.8', W0+11.4, KOPS) for i in range(11)]; [lig(g, x-2, x+2, W0+9, W0, 1345, 1350, HOUT) for x in (562, 577, 592, 607)]; wandvlak(g, (572, -D), (572, W0), lambda h, l: bk(h, [(0, 1347), (l, 1347), (l+ul-W0, 1254)], 0, -5, WIT)); ut, yt = W0-22, 1294.
    dakschild(g, [(612, 9, 1341), (704, 9, 1341), (704, ut, yt), (688, ut, yt)], 6, 5, PAN, 'recht', 2); dakschild(g, [(612, 9, 1341), (612, W0+8, 1341), (688, ut, yt)], 6, 5, PAN, 'recht', 2); lig(g, 611, 676, 10, 7.6, 1340, 1346.6, HOUT); ligger(g, (612, -9, 1340.6), (688, -ut, yt-.6), 2.4, 2.4, HOUT); lig(g, 610.6, 613, 10, W0+8, 1340, 1346.6, HOUT)
    # de achtkante hoektoren op een kraagstuk
    tc, tu = 701., -2.; z = lambda r: 2*r*math.tan(math.pi/8)
    def rond8(r, doe):
        for i in range(8): t = math.radians(45*i); p, s = math.cos(t), math.sin(t); w = z(r)/2; wandvlak(g, (tc+r*s-w*p, tu+r*p+w*s), (tc+r*s+w*p, tu+r*p-w*s), doe)
    def onderste(h, l): O = [ruitraam(h, v, -.4, b) for v, b in (((l/2-7.4, 1272, l/2-.8, 1292), 1), ((l/2+.8, 1272, l/2+7.4, 1292), 1), ((l/2-7.4, 1299, l/2-.8, 1323), 0), ((l/2+.8, 1299, l/2+7.4, 1323), 0))]; w = box(0, 1263, l, 1346); o = unary_union([q.buffer(.7, join_style=2) for q in O]); houtnet(h, [q.difference(o) for q in (box(0, 1263, 2.4, 1346), box(l-2.4, 1263, l, 1346), box(l/2-9.4, 1266, l/2+9.4, 1326), *[box(0, y-1.8, l, y+1.8) for y in (1265, 1295, 1326, 1344)], lijn(2, 1344, l-2, 1327, 2.2), lijn(2, 1327, l-2, 1344, 2.2))], 0, -4, HOUT, binnen=w); bk(h, w, -1.2, -3.6, WIT, [o])
    def bovenste(h, l): O = [ruitraam(h, v, -.8, 1, 2.4, .8) for v in ((2, 1212, l/2-.8, 1239), (l/2+.8, 1212, l-2, 1239))]; bk(h, box(0, 1207, l, 1243).difference(unary_union(O)), 0, -3, HOUT); bk(h, (0, 1236, l, 1238), .6, -1, HOUT)
    rond8(28, onderste); rond8(26.6, bovenste)
    draaisel(g, tc, tu, [(27, 1241), (28, 1242), (29.4, 1252), (31.6, 1259.6), (31.6, 1262), (28.4, 1264)], LEI, 8); draaisel(g, tc, tu, [(28, 1201.6), (30.6, 1202.6), (30.6, 1206), (28, 1209), (26.8, 1210)], HOUT, 8); draaisel(g, tc, tu, [(27.6, 1343), (30, 1345), (30, 1349), (27, 1352), (20, 1358), (11, 1370), (6.4, 1384), (5.6, 1389)], HOUT, 8); draaisel(g, tc, tu, [(6.4, 1385), (7, 1387), (4, 1391), (.6, 1392.4)], HOUT)
    [straal(g, tc, lambda h: h.vlak(LineString([(5, 1386), (12, 1372), (27, 1351)]).buffer(2.2, cap_style=2), 2, 2, HOUT), [22.5+45*i for i in range(8)], tu)]
    spits_h(g, tc, tu, 8, [(1.4, 1090), (24.6, 1190), (30.8, 1203)], 6, 5); draaisel(g, tc, tu, [(.8, 1076), (2.4, 1093)], LOOD); spies(g, tc, 1080, 1043, tu, .7, [(1077, 2), (1070, 1.6)]); bk(g, box(tc, 1051, tc+9.6, 1056).difference(Point(tc+4, 1053.5).buffer(1.2)), tu+.4, tu-.4, STAAL); steel(g, [(tc, 1052), (tc-3, 1051.4), (tc-4.4, 1049.6)], .6, .5, tu, 1, STAAL)
    vloeren(g, 699, 957, D, (1434, 1350), Rv)


@blad(B_135, 'Gevelordonnantiën', (-28, 14), 1545)
def _(b, H):
    g = Gevel(b, H, B_135)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10): f(g)
