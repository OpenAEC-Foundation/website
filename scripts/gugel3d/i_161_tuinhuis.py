"""Gugel, plaat IV.23: tuinhuis. Een vakwerkhuisje met een balkon in de topgevel: de voorgevel, de zijgevel en een doorsnede over het balkon.

De hulpfuncties bovenaan (vakwerkwand, raam, dakschild, windveer, spits, trap) zijn voor hele houten huizen: een huis staat
een keer in zijn eigen maten, met het voorvlak op diepte 0, en wordt met `keer_h` ook van opzij op de plaat gezet."""
from i_59_verschillende_vloeren import *
from i_12_dakvensters import opvlak, leien, hals, bal, waaierblad
from i_45_erkers import op_vlak as wandvlak
from i_47_torendaken import leidak, dakrib, straal, stok, wanden, romp, los_kopie
from smeed import lijnwerk
from shapely.affinity import rotate as wentel_, translate as schuif_, scale as schaal_

B_161 = '195L'


# ---- Hulpfuncties voor hele huizen ----
def bk(g, v, u0, u1, mat=HOUT, gaten=(), klein=.3):
    """Een stuk met de voorkant op uitsprong u0 en de achterkant op u1 (u1 kleiner dan u0, beide voor de muur gemeten)."""
    q = g.vorm(v)
    for w in gaten: q = q.difference(g.vorm(w))
    for d in zonder_gaten(q):
        d = d.simplify(.04)
        if d.area > klein: x0, y0, x1, y1 = d.bounds; g.zet(mat, 0, round(-u0, 2), round(-u1, 2), [round(w, 2) for w in (x0, g.H-y1, x1, g.H-y0)] if abs(d.area-(x1-x0)*(y1-y0)) < .03 else [round(w, 2) for x, y in list(d.exterior.coords)[:-1] for w in (x, g.H-y)])


def lig(g, x0, x1, d0, d1, y0, y1, mat=HOUT):
    """Een liggend blok: x van x0 tot x1, uitsprong van d1 (achter) tot d0 (voor), tussen de hoogten y0 en y1."""
    bk(g, (x0, y0, x1, y1), max(d0, d1), min(d0, d1), mat)


def dwars_h(g, x, doe):
    """Teken `doe(h)` in het staande vlak haaks op de gevel door x: in h is x de uitsprong, en `uit` wijst naar links."""
    straal(g, x, doe, (0,))


def keer_h(g, graden, om, naar, doe):
    """Zet een heel bouwwerk om de staande as `om` = (x, uit) gedraaid neer, met die as op `naar` = (x, uit); 90 laat de linkerkant zien, -90 de rechter."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); t = math.radians(graden); p, s = math.cos(t), math.sin(t); (a, b), (c, d) = om, naar; b, d = -b, -d
    m = [round(v, 5) for v in (p, -s, 0, c-p*a+s*b, s, p, 0, d-s*a-p*b, 0, 0, 1, 0)]
    for e in w.d: g.b.d.append({'g': [e], 'm': list(m)})


def paal(g, a, b, br, u0, u1, f=0., mat=HOUT):
    """Een houten stijl, regel of schoor van a naar b, br breed, met de voorkant op u0 en de rug op u1; f is de afgeschuinde kant."""
    w = br/2; d = [(-w, -u0+f), (-w+f, -u0), (w-f, -u0), (w, -u0+f), (w, -u1), (-w, -u1)] if f else [(-w, -u0), (w, -u0), (w, -u1), (-w, -u1)]
    g.zet(mat, 4, [round(v, 2) for x, y in (a, b) for v in (x, g.H-y)], 0, [round(v, 2) for e in d for v in e])


def band_h(p, br): return LineString(p).buffer(br/2, cap_style=2, join_style=2)


def houtnet(g, V, u0, u1, mat=HOUT, naad=.12, binnen=None):
    """Houten delen in een vlak: elk deel wijkt voor de delen die eerder in de lijst staan (doorgaande stijlen eerst, schoren het laatst)."""
    vol = Polygon()
    for v in V:
        q = g.vorm(v); q = q if binnen is None else q.intersection(binnen); r = q.difference(vol.buffer(naad, join_style=2)) if not vol.is_empty else q; vol = vol.union(q)
        for d in delen(r): d.area > .8 and bk(g, d, u0, u1, mat)
    return vol


def stenen_h(g, O, laag, strek, uit, dik=2., mat=BAK, voeg=.5, y0=None, wissel=None):
    """Metselwerk in halfsteensverband achter de openingen O (vlakken): alleen de stenen die te zien zijn, met de specie erachter."""
    O = O if isinstance(O, (list, tuple)) else [O]
    for v in O:
        q = g.vorm(v)
        if q.is_empty: continue
        a, b, c, e = q.bounds; y0_ = y0 if y0 is not None else b; i0 = math.floor((b-y0_)/laag)
        for i in range(i0, math.ceil((e-y0_)/laag)+1):
            t = y0_+i*laag; x = math.floor(a/strek)*strek-(strek/2 if i % 2 else 0)
            while x < c:
                for d in delen(q.intersection(box(x+voeg/2, t+voeg/2, x+strek-voeg/2, t+laag-voeg/2))): d.area > .06*laag*strek and bk(g, d, uit, uit-dik, wissel(i, x) if wissel else mat, klein=.1)
                x += strek
        bk(g, q, uit-.35, uit-dik-.6, MORTEL)


def vakwand(h, X, Y, uit=0., dik=6., b=6., br=None, vul=WIT, zak=1.4, kruis=None, gaten=(), wand=None, laag=2.6, strek=8., bs=None, achter=None, los=(), mat=HOUT):
    """Een vakwerkwand: stijlen op de harten X, regels op de hoogten Y (van boven naar beneden), b en br breed. `kruis` = {(kolom, rij): soort} met x (kruis),
    / en \\ (schoor), v en ^ (twee schoren) en k (kruis met ronde uitsparingen); `gaten` zijn ramen en deuren, `wand` de omtrek als die niet recht is, `los` zijn extra houten."""
    br = br or b; bs = bs or b*.8; ruim = wand or box(X[0]-b/2, Y[0]-br/2, X[-1]+b/2, Y[-1]+br/2); O = unary_union([h.vorm(g) for g in gaten]) if gaten else Polygon(); ruim = ruim.difference(O)
    V = [box(X[0]-b/2, y-br/2, X[-1]+b/2, y+br/2) for y in (Y[0], Y[-1])]+[box(x-b/2, Y[0], x+b/2, Y[-1]) for x in X]+[box(X[0], y-br/2, X[-1], y+br/2) for y in Y[1:-1]]+[h.vorm(v) for v in los]; R = []
    for (i, j), s in (kruis or {}).items():
        x0, x1, y0, y1 = X[i], X[i+1], Y[j], Y[j+1]; vak = box(x0, y0, x1, y1)
        for t in s:
            P = {'/': [[(x0, y1), (x1, y0)]], '\\': [[(x0, y0), (x1, y1)]], 'x': [[(x0, y1), (x1, y0)], [(x0, y0), (x1, y1)]], 'v': [[(x0, y0), ((x0+x1)/2, y1)], [(x1, y0), ((x0+x1)/2, y1)]], '^': [[(x0, y1), ((x0+x1)/2, y0)], [(x1, y1), ((x0+x1)/2, y0)]],
                '|': [[((x0+x1)/2, y0), ((x0+x1)/2, y1)]], '-': [[(x0, (y0+y1)/2), (x1, (y0+y1)/2)]]}.get(t, [])
            R += [LineString([(a[0]-(c[0]-a[0])*.1, a[1]-(c[1]-a[1])*.1), (c[0]+(c[0]-a[0])*.1, c[1]+(c[1]-a[1])*.1)]).buffer(bs/2, cap_style=2).intersection(vak) for a, c in P]
    vol = houtnet(h, V+R, uit, uit-dik, mat, binnen=ruim); open_ = ruim.difference(vol.buffer(-.4, join_style=2)); achter = uit-dik if achter is None else achter
    if vul in (BAK, GEEL): stenen_h(h, [d for d in delen(open_) if d.area > 2], laag, strek, uit-zak, max(.8, uit-zak-achter-.6), vul, voeg=min(.5, laag*.18))
    elif vul is not None: bk(h, ruim.buffer(-.3, join_style=2), uit-zak, achter+.2, vul)
    return vol


def venster_h(h, v, nx=1, ny=1, uit=0., diep=5., st=2., roe=.9, mat=HOUT, dorpel=0., luik=0., glas=None, lood=0.):
    """Een raam in een opening: kozijn, roeden (nx bij ny ruiten, of de hoogten van de regels), glas, zo nodig een dorpel en een luik van deze breedte aan beide kanten.
    `lood` geeft in plaats van roeden een net van loodstrippen met schuine ruiten van die breedte."""
    q = h.vorm(v); x0, y0, x1, y1 = q.bounds; bin_ = q.buffer(-st, join_style=2); bk(h, q, uit, uit-diep, mat, [bin_])
    L = [box(x0+st+(x1-x0-2*st)*i/nx-roe/2, y0, x0+st+(x1-x0-2*st)*i/nx+roe/2, y1) for i in range(1, nx)] if isinstance(nx, int) else [box(x-roe/2, y0, x+roe/2, y1) for x in nx]
    L += [box(x0, y0+st+(y1-y0-2*st)*i/ny-roe/2, x1, y0+st+(y1-y0-2*st)*i/ny+roe/2) for i in range(1, ny)] if isinstance(ny, int) else [box(x0, y-roe/2, x1, y+roe/2) for y in ny]
    if L: bk(h, unary_union(L).intersection(bin_.buffer(.1)), uit-.6, uit-diep+.6, mat, klein=.05)
    if lood:
        n = int((x1-x0+y1-y0)/lood)+2; N = [LineString([(x0+i*lood-s*(y1-y0)*.62, y0), (x0+i*lood+s*(y1-y0)*.62, y1)]).buffer(.14, cap_style=2) for i in range(-n, 2*n) for s in (1, -1)]
        for d in N:
            for e in delen(d.intersection(bin_)): bk(h, e, uit-diep*.45, uit-diep*.6, LOOD, klein=.05)
    bk(h, bin_.buffer(.15), uit-diep*.55, uit-diep*.8, glas or GLAS)
    if dorpel: bk(h, (x0-dorpel, y1-.2, x1+dorpel, y1+dorpel*1.1), uit+dorpel, uit-diep, mat)
    if luik:
        for a, e in ((x0-luik-.5, x0-.5), (x1+.5, x1+luik+.5)):
            bk(h, (a, y0, e, y1), uit+1., uit+.1, mat); bk(h, box(a, y0, e, y1).difference(unary_union([box(a+luik*.18, y0+(y1-y0)*p, e-luik*.18, y0+(y1-y0)*r) for p, r in ((.06, .46), (.54, .94))])), uit+1.6, uit+.9, mat)


def dakschild(g, P, b, h, mat=LEI, vorm='recht', dik=2.4, gaten=(), buiten=None, beschot=None):
    """Een dakvlak door de punten P = (x, uit, y) met losse leien of pannen van b bij h erop; `gaten` zijn openingen in dezelfde punten."""
    def doe(q, f):
        v = Polygon([f(p) for p in P]).buffer(0)
        for w in gaten: v = v.difference(Polygon([f(p) for p in w]).buffer(0))
        q.vlak(v, 0, dik, beschot or mat); b and leien(q, v, b, h, vorm, mat)
    opvlak(g, P, doe, buiten)


def zadeldak_h(g, c, nok, voet, voor, achter, b, h, mat=LEI, vorm='recht', dik=2.4, links=None, rechts=None, vorst=1.6, gaten=((), ())):
    """Een zadeldak met de nok haaks op de gevel: nok = y van de nok, voet = [(halve breedte, y), ...] van boven naar de goot, van uitsprong `voor` tot `achter`."""
    for s, l, w in ((-1, links, gaten[0]), (1, rechts, gaten[1])):
        L = [(0, nok), *(l or voet)]
        for i, ((a, y), (d, z)) in enumerate(zip(L, L[1:])): dakschild(g, [(c+s*a, voor, y), (c+s*d, voor, z), (c+s*d, achter, z), (c+s*a, achter, y)], b, h, mat, vorm, dik, w if not i else ())
    if vorst: k = (L[1][1]-nok)/L[1][0]; bk(g, [(c-vorst*2, nok+k*vorst*2-vorst*1.2), (c-vorst*.5, nok-vorst*1.7), (c+vorst*.5, nok-vorst*1.7), (c+vorst*2, nok+k*vorst*2-vorst*1.2), (c+vorst*2, nok+k*vorst*2), (c, nok), (c-vorst*2, nok+k*vorst*2)], voor+.3, achter-.3, LOOD if mat == LEI else mat)


def veer_h(g, P, br, u0, u1, mat=HOUT, zak=0., rand=None):
    """Windveren langs een gevellijn P = [(x, y), ...] van links over de top naar rechts: elk stuk br breed onder de lijn, met een verstek in de top."""
    n = max(range(len(P)), key=lambda i: -P[i][1]); vol = Polygon(P+[(P[-1][0], P[-1][1]+900), (P[0][0], P[0][1]+900)]); w = LineString(P).buffer(br+zak, single_sided=False, join_style=2, cap_style=2).difference(LineString(P).buffer(zak, join_style=2, cap_style=2) if zak else Polygon()).intersection(vol)
    w = w if rand is None else w.union(rand); x = P[n][0]
    for d in (box(-9e3, -9e3, x-.06, 9e3), box(x+.06, -9e3, 9e3, 9e3)): bk(g, w.intersection(d), u0, u1, mat)


def spits_h(g, c, u, n, P, b, h, mat=LEI, vorm='recht', rib=.7, draai=0.):
    """Een spits met n zijden op een regelmatige plattegrond: P = [(afstand van de zijde tot de as, y), ...] van boven naar beneden, met leien en loden hoekkepers."""
    k = math.tan(math.pi/n); H_ = [draai+360*i/n for i in range(n)]; leidak(g, c, [(r, max(r*k, .05), y) for r, y in P], b, h, vorm, mat, H_, u)
    rib and dakrib(g, c, [(r, r*k, y) for r, y in P], rib, LOOD, [a+180/n for a in H_], u)


def trap_h(g, x0, x1, u0, y0, y1, n, op, mat=N, wang=0.):
    """Een rechte stoep naar voren: n treden van hoogte y1 (grond) naar y0 (vloer), van x0 tot x1, tegen het vlak u0; `op` is de aantrede."""
    t = (y1-y0)/n
    for i in range(n): bk(g, (x0, y0+i*t+.15, x1, y0+(i+1)*t), u0+(i+1)*op, u0, mat)
    if wang:
        for a, e in ((x0-wang, x0-.1), (x1+.1, x1+wang)): bk(g, (a, y0+t*.6, e, y1), u0+op*(n-.4), u0, mat)


def kruisblad(g, c, u, D, dik=1.2, mat=STAAL, smal=.55):
    """Een ijzeren bekroning uit losse vlakken D (in plaatmaten, om de as x = c): plat in het gevelvlak en nog eens een kwartslag gedraaid."""
    for d in D: bk(g, d, u+dik/2, u-dik/2, mat, klein=.2)
    H = [schuif_(d, -c, 0) for d in D]; w = max(abs(v) for d in H for v in (d.bounds[0], d.bounds[2])); z = min(max(-min(d.bounds[0] for d in H), .1), max(d.bounds[2] for d in H))
    def doe(h):
        for d in H:
            for e in delen(d.intersection(box(-z-.2, -9e3, -dik/2, 9e3)).union(d.intersection(box(dik/2, -9e3, z+.2, 9e3)))): bk(h, e, dik/2, -dik/2, mat, klein=.2)
    straal(g, c, doe, (0,), u)


# ---- Plaat IV.23 ----
C, L, R, D = 469., 239., 699., 267.                                     # hart, linker- en rechterwand, diepte van het huisje
KH = 1.12                                                               # helling van het dak
NOK = 301.
dak = lambda x, p=0.: NOK+abs(x-C)*KH+p*math.hypot(1, KH)               # hoogte van de daklijn op x, p er loodrecht onder


def kruisvak(h, v, soort, u=0., laag=5.3):
    """Een vak met kruisschoren: 'x' vlak met schuine kanten, 'k' met ronde uitsparingen en een knoop in het midden."""
    x0, y0, x1, y1 = v; cx, cy = (x0+x1)/2, (y0+y1)/2; vak = box(*v); A, E = [LineString([(x0-9*(x1-x0)/(y1-y0), y1+9), (x1+9*(x1-x0)/(y1-y0), y0-9)]), LineString([(x0-9*(x1-x0)/(y1-y0), y0-9), (x1+9*(x1-x0)/(y1-y0), y1+9)])]
    if soort == 'x': T = unary_union([A.buffer(4.2), E.buffer(4.2)]).intersection(vak)
    else:
        r = min(x1-x0, y1-y0)/2-1.5; ster = unary_union([A.buffer(4.4), E.buffer(4.4), Point(cx, cy).buffer(8.5), *[Point(cx+s*r*.62*a, cy+s*r*.62*b).buffer(5.6) for s in (1, -1) for a, b in ((.72, .72), (.72, -.72))]]); T = vak.difference(Point(cx, cy).buffer(r).difference(ster)); T = T.buffer(-.4).buffer(.4)
    a = T.intersection(A.buffer(6 if soort == 'x' else 9)); bk(h, a, u-.4, u-6, HOUT)
    for d in delen(T.difference(a.buffer(.12))): bk(h, d, u-.4, u-6, HOUT)
    stenen_h(h, [d for d in delen(vak.difference(T.buffer(-.5))) if d.area > 2], laag, 12., u-3.6, 2.4, voeg=.6, y0=y0)
    if soort == 'k': h.knop(cx, cy, 5, 'o1.4+1.6 r1.2 k1.2-1.4 r1.2', u-.4, HOUT)


def ringstijl(h, x, y0, y1, b, u=0., blok=(), ring=()):
    """Een stijl met schuine kanten tussen vierkante blokken: `blok` = [(y0, y1), ...], `ring` = hoogten met een knop."""
    paal(h, (x, y0), (x, y1), b, u, u-14, min(1.6, b*.2))
    for a, e in blok: bk(h, (x-b/2-1, a, x+b/2+1, e), u+1, u-8)
    for y in ring: h.knop(x, y, b*.46, 'o1.2+1.4 r.8 k1-1 r.8', u+(1 if any(a < y < e for a, e in blok) else 0), HOUT)


def rozet(h, x, y, r=16.):
    """Het ronde siervlak van de borstwering: stenen in een mat om een ruit, in een houten plaat met vier noppen."""
    q = Point(x, y).buffer(r, quad_segs=8); a = r/3.2
    for k in range(4):                                                  # vier driehoeken met schuine lagen, evenwijdig aan de ruit
        for i in range(1, 5):
            d = wentel_(box(x-i*a, y-i*a-a, x+i*a+a, y-i*a), 45+90*k, origin=(x, y)).buffer(-.35, join_style=2).intersection(q)
            for e in delen(d): bk(h, e, -1.6, -4, BAK, klein=.5)
    bk(h, wentel_(box(x-a, y-a, x+a, y+a), 45, origin=(x, y)).buffer(-.4), -.6, -4, GEEL); bk(h, q, -2.6, -5, MORTEL)


def borstwering(h, x0, x1, xs):
    """De sokkelbalk, de panelen met rozetten en de waterlijst onder de ramen."""
    P = box(x0, 850, x1, 883); bk(h, P, -.6, -8, HOUT, [Point(x, 862).buffer(16, quad_segs=8) for x in xs])
    for x in xs:
        rozet(h, x, 862)
        for s in (-1, 1): h.knop(x+s*20.5, 877, 3.2, 'o1.2+1.6 k1.6+.4', -.6, HOUT)
    for a in [x0, *[(p+q)/2 for p, q in zip(xs, xs[1:])], x1]:
        for s in ((-1, 1) if x0 < a < x1 else (1,) if a == x0 else (-1,)): bk(h, (a+s*5.6-1.6, 850, a+s*5.6+1.6, 883), 1.4, -.8)
    bk(h, (x0, 882.8, x1, 899), 2.4, -14)


def ommuring(g, V, P, mat):
    """Een lijst of band om het hele huisje: V is de omtrek (x, uit) met de klok mee van boven, P = [(uitsprong, y), ...] van boven naar beneden."""
    q = [(v, g.H-y) for v, y in P[::-1]]; i = min(v for v, _ in q)-6; g.zet(mat, 5, [round(w, 1) for x, u in V for w in (x, -u)], 1, [round(w, 2) for e in q+[(i, q[-1][1]), (i, q[0][1])] for w in e])


OM = [(R, -D), (R, 0), (L, 0), (L, -D)]


def voet_(g):
    for h_, A, B, n in (('voor', (L, 0), (R, 0), 0), ('links', (L, -D), (L, 0), 1), ('rechts', (R, 0), (R, -D), 0), ('achter', (R, -D), (L, -D), 0)):
        def kant(h, l):
            bk(h, (-7, 945, l+7, 962), 11, -8, N); weg = box(12, 880, 126, 980) if n else Polygon()
            m = int((l+12)/4.4); s = (l+12)/m
            for i in range(m): bk(h, box(-6+i*s+.35, 902.3, -6+(i+1)*s-.35, 914.6).difference(weg), 6, -2, BAK)
            stenen_h(h, box(-6, 915, l+6, 945).difference(weg), 5., 13., 6, 4, voeg=.6); bk(h, box(-5, 898.5, l+5, 915).difference(weg), 5, -4, MORTEL)
        wandvlak(g, A, B, kant)
    bk(g, (L+2, 884, R-2, 890), -3, -D+3)                                 # de vloer


def waaier(h, x, y, r, n, u):
    """Een halve rozet van uitgestoken bladen in een ronde lijst."""
    q = poort(x-r, x+r, y, y); bk(h, q, u, u-3, NOTEN); h.lijst([(x-r, y), *cirkelboog(x, y, r), (x+r, y)], 'o2+1.6 r.8', u, 0, HOUT, 1); waaierblad(h, x, y, r-1, n, u, hart=r*.2, mat=HOUT)


def voorgevel(h):
    ramen_ = [309, 371.5, 435.5, 502.5, 566.5, 629]
    for x, b in ((245, 12), (693, 12)): paal(h, (x, 612), (x, 834), b, 0, -14, 1.4)
    for x in (309, 629): ringstijl(h, x, 612, 834, 13, 0, [(823, 834), (763, 778), (704, 712)], [770])
    for x in ramen_[1:-1]: ringstijl(h, x, 612, 834, 8.4, 1.6, [(822, 834), (764, 777), (704, 723), (612, 626)], [770, 828.5])
    for x in ramen_[1:-1]:                                              # het sterretje op de kruising met het kalf
        bk(h, [(x, 703), (x+2.4, 711.6), (x+9, 714), (x+2.4, 716.4), (x, 725), (x-2.4, 716.4), (x-9, 714), (x-2.4, 711.6)], 4., 2)
    for x0, x1 in ((251, 302.5), (635.5, 687)):
        kruisvak(h, (x0, 619, x1, 678), 'k'); kruisvak(h, (x0, 688, x1, 770), 'x'); kruisvak(h, (x0, 779, x1, 832), 'k')
        for y0, y1 in ((610, 619), (678, 688), (770, 779)): bk(h, (x0, y0, x1, y1), 0, -10)
    for i, (a, e) in enumerate(zip(ramen_, ramen_[1:])):
        x0, x1 = a+(6.5 if i == 0 else 4.2), e-(6.5 if i == 4 else 4.2); cx = (x0+x1)/2; w = (x1-x0)/2
        top = poort(x0, x1, 712, 676, 664); bk(h, box(x0, 655, x1, 712), 0, -10, HOUT, [top])
        venster_h(h, top, 1, 1, -3, 7, 4.5); bk(h, (x0, 710.5, x1, 718.5), .8, -10); venster_h(h, (x0, 718.5, x1, 832), 1, [731, 774.5], -3, 7, 5)
        v = (x0, 613, x1, 655); K = unary_union([LineString([(x0-3, 610), (cx-6, 655)]).buffer(3.6), LineString([(x1+3, 610), (cx+6, 655)]).buffer(3.6), Point(cx, 653).buffer(16)]).intersection(box(*v)); bk(h, K, -.4, -6)
        waaier(h, cx, 652, 13, 7, .4); stenen_h(h, [d for d in delen(box(*v).difference(K.buffer(-.5))) if d.area > 3], 5.3, 12., -3.6, 2.4, voeg=.6); bk(h, (x0, 606, x1, 613), 0, -10)
    borstwering(h, 239, 699, [277.5+i*63.9 for i in range(7)])
    bk(h, (L, 598, R, 611), 0, -14)                                       # de bovenregel
    # de bovenste topgevel achter het balkon: drie ramen in metselwerk
    top = Polygon([(L+8, dak(L+8, 5)), (C, NOK+8), (R-8, dak(R-8, 5)), (R-8, 598), (L+8, 598)]); W = [box(383, 467, 432, 552), box(440, 436, 498, 552), box(506, 467, 555, 552)]
    H_ = [box(432, 430, 440, 598), box(498, 430, 506, 598), box(374.5, 440, 383, 598), box(555, 440, 563.5, 598), box(374.5, 459, 432, 467), box(506, 459, 563.5, 467), box(440, 427, 498, 436), box(374.5, 552, 563.5, 559), *[LineString([(C, NOK+8), (x, dak(x, 5))]).buffer(9).intersection(top) for x in (L+8, R-8)], box(300, 398, 640, 407)]
    vol = houtnet(h, H_, 0, -9, binnen=top.difference(unary_union(W)))
    for i, w in enumerate(W): venster_h(h, w, 1, 1 if i != 1 else [462], -2, 6, 4.5)
    stenen_h(h, [d for d in delen(top.difference(unary_union([vol, *W]).buffer(-.5))) if d.area > 4], 5.3, 12., -2, 5, voeg=.6)
    for x in (436, 502): h.kroon(x-4, x+4, 470, 'k2+2 r2 k3+1.5 r1.5', 0, diep=2, mat=HOUT); bk(h, (x-5.5, 541, x+5.5, 552), 1.6, -1)


def waterlijst(g):
    """De lijst onder de ramen rondom, onderbroken door de deur links."""
    P = [(1, 832.5), (13, 837.5), (13.5, 840.5), (10, 842.5), (8, 845), (5, 846.5), (2.4, 850.5)]; q = [(v, g.H-y) for v, y in P[::-1]]+[(-9, g.H-832.5), (-9, g.H-850.5)]
    g.zet(HOUT, 5, [round(w, 1) for x, u in ((L, -141), (L, 0), (R, 0), (R, -D), (L, -D), (L, -253))[::-1] for w in (x, -u)], 0, [round(w, 2) for e in q for w in e])


def deurwand(h, l):
    """De linkerwand met de deur; x loopt van de achterkant (0) naar de voorgevel (267)."""
    paal(h, (260.5, 612), (260.5, 834), 13, 0, -14, 1.4); paal(h, (194.5, 612), (194.5, 834), 9, 0, -14, 1.2); paal(h, (130, 612), (130, 884), 8, 0, -14, 1); paal(h, (12, 612), (12, 884), 8, 0, -14, 1); bk(h, (0, 612, 7.5, 884), -1, -14)
    for x0, x1 in ((134, 190), (199, 254)):
        kruisvak(h, (x0, 619, x1, 678), 'k'); kruisvak(h, (x0, 688, x1, 769), 'x'); kruisvak(h, (x0, 779, x1, 832), 'k')
        for y0, y1 in ((610, 619), (678, 688), (769, 779)): bk(h, (x0, y0, x1, y1), 0, -10)
    for x0, x1 in ((16.2, 68), (74, 125.8)): kruisvak(h, (x0, 619, x1, 678), 'k')
    bk(h, (7.5, 687, 134, 883), -9.5, -13); bk(h, (68, 619, 74, 678), 0, -10); bk(h, (16.2, 610, 125.8, 619), 0, -10); bk(h, (16.2, 678, 125.8, 687.5), .6, -10)
    for x in (24, 118): ringstijl(h, x, 688, 884, 7.4, 1, [(828, 843), (768, 781), (692, 704)], [774.5, 835.5, 698])
    q = poort(31, 111, 884, 702, 690); bk(h, box(28, 687.5, 114, 884), 0, -10, HOUT, [q]); K = poort(31, 111, 884, 702, 690)
    for a, e in ((31, 70.6), (71.4, 111)):
        b = K.intersection(box(a, 0, e, 884)); r = K.buffer(-5, join_style=2).intersection(box(a+4.5, 0, e-4.5, 828)); p = box(a+4.5, 843, e-4.5, 872); bk(h, b, -2.5, -8, HOUT, [r, p]); bk(h, r.buffer(.2), -5, -6, GLAS); bk(h, p.buffer(.2), -5, -7, HOUT)
        h.omlijst((a+4.5, 843, e-4.5, 872), leden_neg('o2+1.4'), -3, 1, HOUT, 1); m = (a+e)/2; h.knop(m, 857.5, 11, 'o1.6+1.4 r.8 h1.6-1.4 r7', -4.8, HOUT)
        for i in range(8): bloemblad(h, m, 857.5, 8, 3.2, 45*i, 1.6, -4.6, .15, HOUT, .7)
    bk(h, (68.8, 690, 73.2, 884), -.8, -4); bk(h, (31, 832, 111, 838), -1, -4); h.knop(77, 800, 2.2, 'o1.4+2 r.8', -2.5, STAAL)
    borstwering(h, 134, 267, [163.5, 226.5]); bk(h, (0, 882.8, 134, 899), 2.4, -14); bk(h, (0, 598, 267, 611), 0, -14)


def zijwand(h, l):
    """De rechterwand, zonder deur: vier gelijke vakken."""
    X = [6.5, 70, 133.5, 197, 260.5]
    for x, b in zip(X, (13, 9, 9, 9, 13)): paal(h, (x, 612), (x, 834), b, 0, -14, 1.2)
    for a, e, i in zip(X, X[1:], range(4)):
        x0, x1 = a+(6.5 if i == 0 else 4.5), e-(6.5 if i == 3 else 4.5); kruisvak(h, (x0, 619, x1, 678), 'k'); kruisvak(h, (x0, 688, x1, 770), 'x'); kruisvak(h, (x0, 779, x1, 832), 'k')
        for y0, y1 in ((610, 619), (678, 688), (770, 779)): bk(h, (x0, y0, x1, y1), 0, -10)
    borstwering(h, 0, l, [38+i*63.6 for i in range(4)]); bk(h, (0, 598, l, 611), 0, -14)


def achterwand(h, l):
    X = [6.5, 71, 135, 230, 325, 389, l-6.5]; top = Polygon([(8, dak(L+8, 5)), (l/2, NOK+8), (l-8, dak(L+8, 5)), (l-8, 604), (8, 604)])
    vakwand(h, X, [606, 683, 774, 838, 890], 0, 12, 11, 9, BAK, 3.6, {(0, 0): 'x', (0, 1): 'x', (0, 2): 'x', (1, 1): 'x', (4, 1): 'x', (5, 0): 'x', (5, 1): 'x', (5, 2): 'x', (2, 1): '\\', (3, 1): '/', (2, 0): '^', (3, 0): '^'}, laag=5.3, strek=12., bs=8.)
    vol = houtnet(h, [box(l/2-5, NOK, l/2+5, 604), *[LineString([(l/2, NOK+8), (x, dak(L+8, 5))]).buffer(9) for x in (8, l-8)], box(0, 480, l, 490), box(0, 398, l, 407), *[LineString([(l/2, 398), (x, 604)]).buffer(4.5, cap_style=2) for x in (l/2-120, l/2+120)]], 0, -9, binnen=top)
    stenen_h(h, [d for d in delen(top.difference(vol.buffer(-.5))) if d.area > 4], 5.3, 12., -3.6, 4, voeg=.6)


def spant(g):
    """Het vrijstaande spant voor het balkon: kepers, een grote boog, korte trekbalken en de zonnebloem in de top."""
    U0, U1 = 93, 82; Y0 = 557.; boog = LineString([(C-132, 606), *cirkelboog(C, Y0, 132), (C+132, 606)]).buffer(6.5, cap_style=2)
    dakv = Polygon([(C-262, dak(C-262, 9)), (C, NOK+9*math.hypot(1, KH)), (C+262, dak(C+262, 9)), (C+262, 640), (C-262, 640)])
    kep = [LineString([(C, NOK+18*math.hypot(1, KH)), (x, dak(x, 18))]).buffer(8, cap_style=2).intersection(dakv) for x in (C-262, C+262)]
    trek = [box(C-239, 588, C-126, 610), box(C+126, 588, C+239, 610)]; bal_ = box(C-92, 407, C+92, 417)
    st = [box(C+s*160-4.5, 480, C+s*160+4.5, 590) for s in (-1, 1)]; kl = [LineString([(C+s*a, 588), (C+s*b, 546), (C+s*c, 588)]).buffer(3, join_style=2) for s in (-1, 1) for a, b, c in ((213, 187, 161),)]
    vol = houtnet(g, [boog, *trek, *kep, bal_, *st, *kl], U0, U1, binnen=dakv); tussen = dakv.difference(unary_union([vol.buffer(-.4), Point(C, Y0).buffer(134), box(C-136, Y0, C+136, 700), box(0, 600, 999, 700)]))
    for d in delen(tussen):
        if d.area > 12: bk(g, d, U0-6, U0-8.5, NOTEN); n = d.buffer(-3.2, join_style=2); [bk(g, e, U0-4.6, U0-6.2, HOUT, [e.buffer(-1.4, join_style=2)]) for e in delen(n) if e.area > 20]
    g.lijst([(C-126, 604), *cirkelboog(C, Y0, 126), (C+126, 604)], [(0, 0), (0, 1.8), (2, 1.8), (3, .4), (4, .4)], U0, 0, HOUT, -88)
    # de zonnebloem in de top
    waaier(g, C, 397, 36, 19, U0-2.5); g.knop(C, 397, 15, 'o2+2 r1.6 h2-1 r2 k4+2 r2', U0, HOUT); bk(g, (C-46, 397, C+46, 408), U0-1, U1)
    kop(g, C, 397, 9, U0+2, mat=HOUT)
    for s in (-1, 1):
        waaier(g, C+s*187, 588, 22, 11, U0-1.5)
        g.knop(C+s*116, 463, 9, 'o1.6+2 r1.4 k1.6-1.6 r2 o1+1 k1.8+.6', U0, HOUT)
        for x in (160, 224): g.knop(C+s*x, 599, 6.4, 'o1.4+1.8 r1.2 k1.4-1.4 r2', U0, HOUT)
        g.krul(C+s*131, 604, 8, U0-3, 5, -s, 90, HOUT); bk(g, (C+s*131-8, 588, C+s*131+8, 598), U0+.6, U0-4)
        bk(g, box(C+s*224-6, 578, C+s*224+6, 589), U0+1, U1)
    g.knop(C, 429, 8, 'o2+2 k3+1', U0-1, HOUT)
    for s in (-1, 1): g.krul(C+s*11, 429, 7, U0-2, 5, s, 90, HOUT)
    # de windveren met een holle lijst eronder
    P = [(C-281, dak(C-281, 1)), (C, NOK+math.hypot(1, KH)), (C+281, dak(C+281, 1))]; veer_h(g, P, 8.4, 101, 96); veer_h(g, P, 2.6, 103, 100.5, zak=.4)
    veer_h(g, [(C-262, dak(C-262, 9.6)), (C, NOK+9.6*math.hypot(1, KH)), (C+262, dak(C+262, 9.6))], 3.4, 97, 92)
    for s in (-1, 1): g.knop(C+s*274, 636, 8, 'o2+3 r1.6 k2-2 r2 k2.4+1', 97, HOUT)


def balkon(g):
    lig(g, C-118, C+118, 73, -2, 590, 597); bk(g, (C-120, 597, C+120, 601), 75, 0)
    for i in range(6): lig(g, C-110+i*44-3.5, C-110+i*44+3.5, 72, 0, 601, 611.8)
    def hek(h, x0, x1, n):
        s = (x1-x0)/n; v = box(x0, 555, x1, 590); G = [schaal_(Point(x0+(i+.5)*s, 573).buffer(1, quad_segs=8), s*.36, 11.5) for i in range(n)]
        G += [Polygon([(x0+i*s-5.5, y), (x0+i*s+5.5, y), (x0+i*s+2, y+t), (x0+i*s-2, y+t)]).intersection(v.buffer(-1)) for i in range(n+1) for y, t in ((559, 7.5), (587, -7.5))]
        bk(h, v, 2, -2, HOUT, G); bk(h, (x0-1, 551, x1+1, 556), 3.6, -3.6); bk(h, (x0, 586.6, x1, 590.6), 3, -3)
        for i in range(1, n): h.knop(x0+i*s, 573, 2.6, 'o.8+1 k1.6+.5', 2, HOUT)
    g_ = 68; i = len(g.b.d); hek(g, C-104, C+104, 7); g.b.d[i:] = [{'g': g.b.d[i:], 'm': [1, 0, 0, 0, 0, 1, 0, -g_, 0, 0, 1, 0]}]
    for s in (-1, 1):
        g.draai(C+s*108, 598, 4.6, 'r40 r0-1 r6 r0+1.6 r2 r0-2 r2 o3+1.6 k4-4.4', g_, mat=HOUT)
        def zij(h): hek(h, 3, 64, 2)
        dwars_h(g, C+s*108, zij)
    bk(g, (C-83, 403, C+83, 407.6), 81, 0)   # de zoldering boven het balkon


def console_h(h):
    """De draagbalk en de gezwenkte schoor onder het overstek, van opzij: x is de uitsprong."""
    bk(h, pad('0,612 104,612 R112,618 S105,625 98,622.5 0,625'), 4, -4)
    bk(h, pad('52,625 B30,648,14,664,0,690 0,672 B8,652,22,640,36,625'), 3, -3); h.knop(23, 647, 5.4, 'o1.4+1.6 r1 k1.6-1 r1.4', 3, HOUT)
    bk(h, (0, 625, 6, 700), 4.4, -4.4)


def goot(g, s):
    """Bakgoot langs de voet van het dak, met klossen en vooraan de bekroonde kop."""
    X = lambda v: C+s*v; v0, v1 = 262, 282
    P = [(X(v0), 604), (X(v0), 630), (X(v0+6), 632), (X(v0+13), 628), (X(v1-3), 616), (X(v1), 606), (X(v1), 602), (X(v1-2), 602), (X(v1-3), 607), (X(v0+4), 616), (X(v0+3), 604)]; bk(g, P, 98, -D, LOOD)
    bk(g, [(X(228), 611), (X(v0), 611), (X(v0), 618), (X(228), 618)], 92, -D)
    for u in (6, -46, -98, -154, -206, -254):
        lig(g, X(230), X(276), u+4, u-4, 618, 625); dwars_h(g, X(276), lambda h: h.knop(u, 626, 6.2, 'o1.4+1.6 r1.2 k1.6-1 r1.6', 2 if s < 0 else -4, HOUT)) if s < 0 else None
    gootkop(g, s)


def gootkop(g, s):
    """De bekroonde kop vooraan aan de goot."""
    c = C+s*281; romp(g, c, 4, [(9, 603), (9, 612), (6.4, 616), (6.4, 624), (3, 628), (.5, 634)], LOOD, 0, 106); romp(g, c, 4, [(17, 597.5), (17, 600), (12, 603.4)], LOOD, 0, 106)
    hals(g, c, 106, [(10, 597.6), (7, 594), (4.6, 588), (2.8, 584), (4.4, 581.5), (2.4, 579), (1, 574), (.3, 570)], LOOD)
    for a in (0, 90, 180, 270): straal(g, c, lambda h: (steel(h, [(9, 604), (12, 612), (13.4, 620), *voluut(9, 622.5, 5, 1, 10, .9, 14)], 1.1, .8, 0, 1, STAAL), steel(h, [(16, 598), (18, 593), *voluut(16.4, 591, 2.6, -1, 20, .8, 9)], .9, .6, 0, 1, STAAL)), (a,), 106)


def dak_(g):
    P = lambda s, a, b, u0, u1: [(C+s*a, u0, NOK+a*KH), (C+s*b, u0, NOK+b*KH), (C+s*b, u1, NOK+b*KH), (C+s*a, u1, NOK+a*KH)]
    for s in (-1, 1): dakschild(g, P(s, 0, 279, 101, -D-4), 13, 8.2, LEI, dik=4)
    bk(g, [(C-7, NOK+4), (C-2, NOK-4), (C+2, NOK-4), (C+7, NOK+4), (C, NOK-1)], 80, -D-4.3, LOOD)
    # het kapje met schubleien boven de top
    T = [(306, 104.6, 12, 17), (318, 106.6, 13.6, 21), (331, 111, 16.5, 29), (346, 121, 20, 42)]
    for (y, u, a, b), (y1, u1, a1, b1) in zip(T, T[1:]):
        dakschild(g, [(C-a, u, y), (C+a, u, y), (C+a1, u1, y1), (C-a1, u1, y1)], 6.4, 5.4, LEI, 'rond', 1.2, buiten=(0, 1))
        for s in (-1, 1): dakschild(g, [(C+s*a, u, y), (C+s*b, 92, y), (C+s*b1, 92, y1), (C+s*a1, u1, y1)], 6.4, 5.4, LEI, 'rond', 1.2, buiten=(s, .5))
    g.zet(HOUT, 2, round(g.H-358, 1), round(g.H-346.5, 1), [round(v, 1) for x, u in ((C-40, 92), (C-19, 118), (C+19, 118), (C+40, 92)) for v in (x, -u)])
    romp(g, C, 4, [(15.5, 300), (17.5, 302), (17.5, 306), (12, 308)], LOOD, 0, 88); romp(g, C, 4, [(9.4, 283), [(10, 288), (11, 293), (13.4, 298.6), (15.4, 300.4)]], LOOD, 0, 88); romp(g, C, 4, [(6.4, 276), (8.4, 278), (8.4, 280.4), (6.6, 283.4)], LOOD, 0, 88); hals(g, C, 88, [(5.8, 277), (3.4, 272), (2, 266), (1.4, 250), (1.1, 205), (.8, 170), (.25, 134)], STAAL)
    D_ = [schuif_(d, C-471, 0) for d in lijnwerk(B_161, 'piron', (452, 132, 504, 262), dik=.1)]; kruisblad(g, C, 88, D_, 1.3)


def dakkapel(g):
    """De dakkapel boven de deur: x van achter (0) naar voren (267) in het vlak van de linkerwand."""
    c = 70.
    def front(h, l):
        q = poort(c-26, c+26, 552, 470, 444); wand = Polygon([(c-42, 556), (c-42, 474), (c-26, 456), (c, 430), (c+26, 456), (c+42, 474), (c+42, 556)]); bk(h, wand, 0, -8, HOUT, [q]); venster_h(h, q, 1, [474], -1.5, 6, 4.6)
        for s in (-1, 1): ringstijl(h, c+s*38, 474, 556, 7.6, 1.6, [(548, 556), (474, 482)], []); ringstijl(h, c+s*30, 474, 556, 4.6, 1, [], [])
        bk(h, [(c-48, 563), (c-43, 556), (c+43, 556), (c+48, 563), (c+48, 567), (c-48, 567)], 7, -8)
        # het spant van het overstek
        k = 1.19; f = lambda x, p=0.: 398+abs(x-c)*k+p*math.hypot(1, k); V = Polygon([(c-69, f(c-69, 5)), (c, f(c, 5)), (c+69, f(c+69, 5)), (c+69, 560), (c-69, 560)]); bo = LineString(cirkelboog(c, 476, 33, 184, -4)).buffer(3.4)
        vol = houtnet(h, [*[LineString([(c, f(c, 10)), (x, f(x, 10))]).buffer(4.4, cap_style=2) for x in (c-66, c+66)], bo, box(c-34, 442, c+34, 449), Point(c, 429).buffer(12.5).difference(Point(c, 429).buffer(8.4))], 22, 14, binnen=V); bk(h, Point(c, 429).buffer(8.8), 18, 16, NOTEN); h.knop(c, 429, 4, 'o1.4+1.6 k2.6+1', 18, HOUT)
        for i in range(6): bloemblad(h, c, 429, 7.6, 3.4, 60*i, 1.6, 18, .15, HOUT, .7)
        veer_h(h, [(c-71, f(c-71, 1)), (c, f(c, 1)), (c+71, f(c+71, 1))], 6, 26, 22)
        for s in (-1, 1): h.knop(c+s*66, 487, 5, 'o1.4+2 r1 k1.4-1.2 r2.6', 22, HOUT)
        for s, a, e in ((-1, 0, 70), (1, 0, 70)): dakschild(h, [(c, 25, 398), (c+s*70, 25, f(c+s*70)), (c+s*70, -(f(c+s*70)-dak(L))/-KH-0, f(c+s*70)), (c, (398-dak(L))/KH, 398)], 11, 7.4, LEI, dik=2.4)
        bk(h, [(c-4, 402), (c-1.4, 395), (c+1.4, 395), (c+4, 402), (c, 397.4)], 25, (396-dak(L))/KH, LOOD)
        hals(h, c, 18, [(4.4, 398), (3, 392), (4.4, 389), (2, 385), (1.2, 378), (1, 362), (.3, 328)], STAAL); K = [schuif_(d, c-223.3, 0) for d in lijnwerk(B_161, 'piron2', (212, 326, 236, 392), dik=.1)]; kruisblad(h, c, 18, K, 1.1)
        for s in (-1, 1):                                               # de wangen
            x = c+s*42; dwars_h(h, x-s*2, lambda w: (stenen_h(w, [Polygon([(-8, 480), (0, 480), (0, 556), (-8, 547)])], 5.3, 12., 0, 1), bk(w, [(0, 478), (-(dak(L)-478)/KH, 478), (0, dak(L))], 2 if s < 0 else 3, 0 if s < 0 else 1, HOUT)))
        for s in (-1, 1): bk(h, [(c+s*36, 476), (c+s*62, 480), (c+s*62, 484), (c+s*36, 484)], 12, 6)
    wandvlak(g, (L, -D), (L, 0), front)


def stoep(g):
    """De bordestrap voor de zijdeur met zijn houten leuningen; de deur ligt op diepte 148 tot 248."""
    for i in range(6): bk(g, (L-29-i*20, 890+i*10, L-9-i*20 if i else L+1, 962 if i == 5 else 952+9), -141, -254, N)
    for u in (-145, -250):
        def leuning(h):
            for x, y0, y1 in ((224, 890, 805), (117, 936, 857)):
                paal(h, (x, y0), (x, y1+21), 7.4, 3.7, -3.7, 1); bk(h, (x-5.6, y1+17, x+5.6, y1+21), 5.6, -5.6); hals(h, x, 0, [(4.4, y1+17), (3, y1+14), (4.6, y1+11), (2.4, y1+8), (3.8, y1+5), (3, y1+2), (.6, y1)], HOUT)
            k = (883-836)/107; f = lambda x: 836+(224-x)*k; paal(h, (222, f(222)), (119, f(119)), 5, 3.4, -3.4); paal(h, (222, f(222)+45), (119, f(119)+45), 4.4, 2.6, -2.6)
            X = [121+i*20.2 for i in range(6)]
            for a, e in zip(X, X[1:]):
                paal(h, (a, f(a)+2), (a, f(a)+45), 2.6, 1.5, -1.5)
                for p, q in ((3, 22), (22, 3), (22, 41), (41, 22)): paal(h, (a, f(a)+p), (e, f(e)+q), 2.2, 1.1 if p < q else .9, -.9 if p < q else -1.1)
                paal(h, (a, f(a)+22), (e, f(e)+22), 2.2, 1.2, -1.2)
        i = len(g.b.d); leuning(g); g.b.d[i:] = [{'g': g.b.d[i:], 'm': [1, 0, 0, 0, 0, 1, 0, -u, 0, 0, 1, 0]}]


def huisje(g):
    voet_(g); voorgevel(g); waterlijst(g); wandvlak(g, (L, -D), (L, 0), deurwand); wandvlak(g, (R, 0), (R, -D), zijwand); wandvlak(g, (R, -D), (L, -D), achterwand)
    for x in (245, 309, 371.5, 435.5, 502.5, 566.5, 629, 693): dwars_h(g, x, console_h)
    spant(g); balkon(g); dak_(g); goot(g, -1); goot(g, 1); dakkapel(g); stoep(g)


def fig_1(g): huisje(g)


def fig_2(g): keer_h(g, 90, (L, 0), (1274, 0), huisje)


def snijmuur(g, v, strek):
    """Een doorgesneden stuk muur van 70 diep; de specie ligt rondom iets terug, zodat ook de zijkant steen laat zien."""
    stenen_h(g, v, 5.2, strek, 0, 70, voeg=.6); g.b.d.pop(); a, b, c, e = v.bounds; bk(g, (a+.4, b, c-.4, e), -.35, -69.6, MORTEL)


def fig_3(g):
    """De doorsnede over het balkon: het voorvlak van de gevel ligt hier op x = 932, het overstek links daarvan."""
    X = lambda u: 932-u; V = lambda u0, y0, u1, y1: box(min(X(u0), X(u1)), y0, max(X(u0), X(u1)), y1); d0, d1 = 0, -70
    bk(g, V(11, 945, -22, 985), d0, d1, N); snijmuur(g, V(6, 898, -19, 945), 12.68)
    for y0, y1, u in ((882, 898, 2.4), (832, 850, 0), (711, 720, 0), (650, 662, 0), (598, 625, 0)): bk(g, V(u, y0, -15, y1), d0+.2, d1, KOPS)
    bk(g, [(X(0), 832), (X(13), 838), (X(13), 841), (X(8), 844), (X(5), 847), (X(2), 851), (X(0), 851)], d0+.3, d1, KOPS)
    snijmuur(g, V(-7, 850, -15, 882), 9); snijmuur(g, V(-4, 625, -15, 650), 9)
    bk(g, V(0, 850, -6.4, 882), d0-4, d1)
    for y0, y1 in ((720, 832), (662, 711)):
        bk(g, V(-3, y0, -10, y0+5), d0, d1, KOPS); bk(g, V(-3, y1-5, -10, y1), d0, d1, KOPS); bk(g, V(-5.6, y0+5, -7, y1-5), d0, d1, GLAS); bk(g, V(1, y0, -14, y1), d1+10, d1)
    bk(g, V(-15, 892, -52, 897), d0, d1, KOPS)
    bk(g, V(-1, 597, -52, 590), d0, d1, KOPS); bk(g, V(-15, 611, -52, 608), d0, d1, KOPS)
    # de topgevel
    snijmuur(g, V(8, 310, -2, 403), 9); bk(g, V(8, 403, -2, 430), d0+.2, d1, KOPS); bk(g, V(4, 430, -1, 436), d0, d1, KOPS); bk(g, V(2.6, 436, 1.2, 552), d0, d1, GLAS); bk(g, V(8, 552, -2, 590), d0, d1, KOPS); bk(g, V(7, 436, -1, 552), d1+10, d1)
    # het vrijstaande spant met het kapje
    bk(g, V(93, 320, 82, 402), d0-4, d1); bk(g, V(93, 402, 82, 430), d0+.2, d1, KOPS); bk(g, V(93, 430, 82, 590), d0-30, d1); bk(g, V(95, 437, 77, 440.5), d0, d1, KOPS); bk(g, V(98, 446, 74, 449.5), d0, d1, KOPS); bk(g, V(101, 356, 96, 612), d0-10, d1)
    bk(g, V(93, 578, 82, 610), d0-5, d1); bk(g, V(92.6, 609, 82.4, 642), d0-30.4, d0-42); bk(g, V(82, 403, 8, 407.6), d0, d1, KOPS); bk(g, V(93, 310, 82, 320), d0+.2, d1, KOPS); bk(g, V(50, 310, 41, 320), d0+.2, d1, KOPS); bk(g, V(50, 320, 41, 403), d0-8, d1)
    bk(g, V(-52, 303, 101, 309), d0, d1, LEI); bk(g, V(-52, 299.6, 80, 302.8), d0-.4, d1, LOOD)
    K = [(X(100), 306), (X(103), 318), (X(109), 331), (X(121), 346)]; bk(g, K+[(X(121), 348.6), (X(107), 333), (X(101), 319), (X(98), 306)], d0, d1, LEI); bk(g, V(118, 347, 92, 358), d0+.2, d1, KOPS); bk(g, V(110, 350, 97, 355), d0+.4, d0, HOUT)
    # balkon
    bk(g, V(73, 590, 8, 597), d0, d1, KOPS); bk(g, V(75, 597, 8, 601), d0-2, d1); bk(g, V(73, 551, 66, 590), d0-1, d1)
    s = 26.; v = V(64, 555, 9, 590); G = [schaal_(Point(X(50-i*s), 573).buffer(1, quad_segs=8), 9.4, 11.5) for i in range(2)]+[Polygon([(x-5, y), (x+5, y), (x+2, y+t), (x-2, y+t)]).intersection(v.buffer(-1)) for x in (X(63), X(37), X(11)) for y, t in ((559, 7.5), (587, -7.5))]
    bk(g, v, d0-22, d0-26, HOUT, G); bk(g, V(64, 551, 8, 556), d0-20, d0-28); bk(g, V(64, 586.6, 8, 590), d0-21, d0-27); g.draai(X(69), 592, 4.6, 'r34 r0-1 r6 r0+1.6 r2 r0-2 r2 o3+1.6 k4-4.4', d0-24, mat=HOUT)
    # draagbalk en schoor
    i = len(g.b.d); w = Bouw(); w.X = 9e3; console_h(Gevel(w, g.H)); g.b.d.append({'g': w.d, 'm': [-1, 0, 0, 932, 0, 1, 0, 26, 0, 0, 1, 0]})
    # de kop van de goot en de piron
    w = Bouw(); w.X = 9e3; h = Gevel(w, g.H); gootkop(h, -1); g.b.d.append({'g': w.d, 'm': [0, 1, 0, 932, -1, 0, 0, C-281+34, 0, 0, 1, 0]})
    c = X(88); romp(g, c, 4, [(15.5, 300), (17.5, 302), (17.5, 306), (12, 308)], LOOD, 0, -18); romp(g, c, 4, [(9.4, 283), [(10, 288), (11, 293), (13.4, 298.6), (15.4, 300.4)]], LOOD, 0, -18); romp(g, c, 4, [(6.4, 276), (8.4, 278), (8.4, 280.4), (6.6, 283.4)], LOOD, 0, -18); hals(g, c, -18, [(5.8, 277), (3.4, 272), (2, 266), (1.4, 250), (1.1, 205), (.8, 170), (.25, 134)], STAAL)
    kruisblad(g, c, -18, [schuif_(d, c-471, 0) for d in lijnwerk(B_161, 'piron', (452, 132, 504, 262), dik=.1)], 1.3)


@blad(B_161, 'Tuinhuis', (-28, 14), 1097)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3): f(g)
