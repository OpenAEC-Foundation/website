"""Gugel, plaat II.25: wandverdeelingen. Zeventien binnenwanden met plint, lambrisering, wandvakken, deuren, nissen, schouwen en zoldering, op kleine schaal."""
from i_59_verschillende_vloeren import *
import loof
from i_27_topgevels import gewaadbeeld
from scan import beeldwerk

B_80 = '114L'
DOEK, BEHANG = RO, GR                                                   # gordijnen en wandpatronen


# ---- Bouwdelen voor binnenwanden; een beeldpunt is een millimeter, het muurvlak ligt op 0 ----
def V_80(g, v, uit=0, diep=12, mat=WIT, gaten=()):
    """Een vlak, ook als het heel klein is."""
    g.vlak(v, uit, diep, mat, gaten, .3)


def rijen_80(X, Y):
    """Alle vakken van de kolommen X en de rijen Y."""
    return [(a, c, b, d) for c, d in Y for a, b in X]


def lp_80(w=2.2, h=.7, d=1.2):
    """Een paneelprofiel: w breed, eerst h omhoog en dan d onder het vlak."""
    return f'r{w*.3:.2f}+{h} o{w*.7:.2f}-{h+d:.2f}'


def vak_80(g, p, U=0, L=None, mat=HOUT, veld=None, op=None, diep=10, knip=None):
    """Een verdiept vak: het profiel L langs de rand en de vloer op de laatste hoogte; `op` = (afstand, hoogte) is een verhoogde spiegel met schuine kanten, `knip` de rand van de figuur."""
    p = g.vorm(p); L = L or lp_80(); w, u = leden(L)[-1]; heel = knip is None or knip.contains(p); rand_(g, p, L, U, 1, mat) if heel else knip_rand(g, p, L, U, knip, mat); q = p.buffer(-min(.3, w/2), join_style=2); V_80(g, q if heel else q.intersection(knip), U+u, diep, mat if veld is None else veld)
    if op and heel:
        q = p.buffer(-w-op[0], join_style=2)
        if q.area > 2: V_80(g, q, U+u+op[1], 2, mat if veld is None else veld); rand_(g, q, f'p{op[1]:.2f}-{op[1]:.2f}', U+u+op[1], 0, mat if veld is None else veld)


def werk_80(g, vak, panelen=(), U=0, L=None, mat=HOUT, gaten=(), veld=None, op=None, diep=12):
    """Raamwerk of muurvlak met verdiepte vakken en open gaten; vakken die over de rand steken worden daar afgesneden."""
    V_80(g, vak, U, diep, mat, [*panelen, *gaten]); [vak_80(g, p, U, L, mat, veld, op, diep-2, g.vorm(vak)) for p in panelen]


def lijst_80(g, x0, x1, y0, y1, L, U=0, mat=WIT, om=0, diep=3):
    """Een liggende lijst van y1 (onder) tot y0 (boven); met `om` keert hij aan de einden om naar de muur."""
    g.kroon(x0, x1, y1, L, U, y0, diep, mat, 0, 2 if om else 0, 2 if om else 0)


def schil_80(g, weg, P, dik=1.3, mat=WIT, schaal_=None):
    """Een dunne lijst of koof langs de plattegrond `weg` = [(x, uit), ...] van rechts naar links; P is de zichtkant van onder naar boven, als [(uit, y), ...] of tekst."""
    p = pad(P) if isinstance(P, str) else P; q = LineString([(u, g.H-y) for u, y in p]).buffer(dik, single_sided=True, join_style=2, mitre_limit=2.5); q = max(delen(q), key=lambda d: d.area)
    e = [mat, 5, [round(v, 2) for x, u in weg for v in (x, -u)], 0, [round(v, 2) for c in list(Polygon(q.exterior).simplify(.03).exterior.coords)[:-1] for v in c]]
    g.b.d.append(e if schaal_ is None else {'g': [e], 'm': [1, 0, 0, 0, 0, schaal_[0], 0, round(-schaal_[1]*(1-schaal_[0]), 2), 0, 0, 1, 0]})


def plaat_80(g, plan, y, dik=1.3, mat=WIT):
    """Een liggende plaat met de onderkant op y; `plan` is de plattegrond in (x, uit)."""
    for d in zonder_gaten(plan):
        if d.area > .5: g.zet(mat, 2, round(g.H-y, 2), round(g.H-y+dik, 2), rond(Polygon([(x, -u) for x, u in d.exterior.coords])))


def zolder_80(g, x0, x1, P, D=22, velden=(), links=1, rechts=1, mat=WIT, dik=1.3, k=1.):
    """De kroonlijst met een stuk zoldering: P is de lijn van de muur tot aan het vlak van de zoldering. Links en rechts loopt de lijst langs de zijmuren door tot D voor de wand.
    `velden` zijn verdiepte perken (van, tot, lijn omhoog, afstand tot de wand); met k is alles naar voren toe ondieper dan opzij."""
    if k != 1:
        i = len(g.b.d); zolder_80(g, x0, x1, P, D/k, [(a, b, T, *[d/k for d in d0]) for a, b, T, *d0 in velden], links, rechts, mat, dik); g.b.d[i:] = [{'g': [e], 'm': [1, 0, 0, 0, 0, k, 0, 0, 0, 0, 1, 0]} for e in g.b.d[i:]]; return
    p = pad(P) if isinstance(P, str) else P; u, y = p[-1]; schil_80(g, [*([(x1, D)] if rechts else []), (x1, 0), (x0, 0), *([(x0, D)] if links else [])], p, dik, mat)
    plan = box(x0+(u-.6 if links else 0), u-.6, x1-(u-.6 if rechts else 0), D)
    for a, b, T, *d0 in velden:
        t = pad(T) if isinstance(T, str) else T; d = d0[0] if d0 else max(u, a-x0); v, z = t[-1]; schil_80(g, [(b, D), (b, d), (a, d), (a, D)], t, dik, mat); plaat_80(g, box(a+v-.6, d+v-.6, b-v+.6, D), z, dik, mat); plan = plan.difference(box(a, d, b, D+9))
    plaat_80(g, plan, y, dik, mat)


def vloer_80(g, x0, x1, y, D=22, mat=HOUT, dik=2.4, diep=12):
    """Een strook vloer voor de wand: van hout in delen evenwijdig aan de wand, anders een plaat."""
    n = round((D+diep)/7) if mat in (HOUT, NOTEN, AHORN) else 1; w = (D+diep)/n
    for i in range(n): g.zet(mat, 0, round(-D+i*w, 1), round(-D+(i+1)*w-(.3 if i < n-1 else 0), 1), [round(v, 1) for v in (x0, g.H-y-dik, x1, g.H-y)])


def plint_80(g, stukken, y0, y1, uit=1.6, mat=WIT, kop=1.4, U=0):
    """Een plint met een kopprofiel, in stukken tussen de deuren."""
    for a, b in stukken: lijst_80(g, a, b, y0, y1, f'r{y1-y0-kop}+{uit} o{kop}-{uit*.8:.2f}', U, mat)


def lambris_80(g, x0, x1, y, panelen=(), U=2, mat=HOUT, L=None, uit=2.6, plint=1.4, op=None, om=0, kap='r1+.5 o2.2+1.6 r1.4+.5', veld=None):
    """Een betimmerde borstwering: y = (bovenkant, onderkant van de deklijst, bovenkant van de plint, vloer)."""
    a, b, c, d = y; werk_80(g, (x0, b-1, x1, d), panelen, U, L, mat, op=op, veld=veld, diep=1.5); lijst_80(g, x0, x1, a, b, kap, U, mat, om); lijst_80(g, x0, x1, c, d, f'r{(d-c)*.75:.2f}+{plint} o{(d-c)*.25:.2f}-{plint*.8:.2f}', U, mat, om)


def deur_80(g, vak, panelen, U=-5, L=None, mat=HOUT, lijst=None, LU=0, op=None, vleugels=1, naad=1.2, glas=(), vorm_=None, dik=3):
    """Een deur in een opening door de muur: `panelen` zijn vakken op de plaat (`glas` zijn de nummers met een ruit), `lijst` de omlijsting van de opening naar buiten."""
    x0, y0, x1, y1 = vak; q = g.vorm(vorm_) if vorm_ is not None else box(*vak); P = [g.vorm(p) for p in panelen]; m = [x0+(x1-x0)*i/vleugels for i in range(vleugels+1)]
    for a, b in zip(m, m[1:]): V_80(g, q.buffer(-.15, join_style=2).intersection(box(a+(.2 if a > x0 else 0), y0-99, b-(.2 if b < x1 else 0), y1)), U, dik-U, mat, P)
    for i, p in enumerate(P):
        if i in glas: rand_(g, p, 'r.5+.5 p.7-1.2', U, 1, mat); V_80(g, p.buffer(-.2, join_style=2), U-1.2, 1.8-U, GLAS)
        else: vak_80(g, p, U, L, mat, op=op, diep=dik-1-U)
    if vleugels == 2: V_80(g, (m[1]-naad, y0+.3, m[1]+naad, y1), U+.9, -U, mat)
    if lijst: g.omlijst(vak, lijst, LU, 0, mat)


def boogweg_80(c, r, geb, onder, n=6):
    """De omtrek van een opening met een halve boog."""
    return poort(c-r, c+r, onder, geb)


def nis_80(g, c, r, onder, geb, k=.75, mat=WIT, dik=1.4):
    """Een halfronde nis achter het muurvlak met een kwartbol als kap, uit een stuk; k maakt hem ondieper dan een halve cirkel."""
    n = 18; weg = [(c+r*math.cos(math.pi*i/n), -r*math.sin(math.pi*i/n)) for i in range(n+1)]; kap = [(r*(1-math.cos(t)), geb-r*math.sin(t)) for t in (math.pi/2*i/12 for i in range(13))]
    schil_80(g, weg, [(0, onder), *kap[:-1], (r-.05, geb-r)], dik, mat, (k, 0)); plaat_80(g, Polygon([(x, k*u) for x, u in [*weg, weg[0]]]).buffer(.4), onder+1.3, 1.3, mat)


def koepel_80(g, c, r, T, D, k=.5, dik=1.3, mat=WIT):
    """Een ronde kap in de zoldering, aan de voorkant doorgesneden: T is de lijn van de rand (0) naar het midden (r)."""
    n = 18; weg = [(c+r*math.cos(math.pi*i/n), D-r*math.sin(math.pi*i/n)) for i in range(n+1)]; schil_80(g, weg, T, dik, mat, (k, D))


def prisma_80(g, c, uit, b, hoek_, P, mat=WIT):
    """Een zuil op een achtkante plattegrond (halve breedte b, afgeknot over `hoek_`), met de zichtkant P = [(uitsprong, y), ...] van onder naar boven."""
    q = [(c+b, uit-b+hoek_), (c+b, uit+b-hoek_), (c+b-hoek_, uit+b), (c-b+hoek_, uit+b), (c-b, uit+b-hoek_), (c-b, uit-b+hoek_), (c-b+hoek_, uit-b), (c+b-hoek_, uit-b)]; p = pad(P) if isinstance(P, str) else P; z = -b+.6
    g.zet(mat, 5, [round(v, 2) for x, u in q for v in (x, -u)], 1, [round(v, 2) for u, y in [*p, (z, p[-1][1]), (z, p[0][1])] for v in (u, g.H-y)]); V_80(g, (c-1, p[-1][1], c+1, p[0][1]), uit+1, 1-uit, mat)


def pilaster_80(g, x0, x1, y0, y1, U=2, kap=0, voet=0, vak=None, groef=0, mat=WIT, L=None, soort='blad', diep=1, veld=None):
    """Een pilaster met kapiteel (hoogte `kap`), voet en een schacht met een verdiept vak of met groeven."""
    a, b = y0+kap, y1-voet
    if kap: bladkap(g, x0, x1, a, y0, U, mat) if soort == 'blad' else lijst_80(g, x0, x1, y0, a, f'r{kap*.12:.2f}+.4 r{kap*.38:.2f}-.4 o{kap*.25:.2f}+.9 r{kap*.25:.2f}+.4', U, mat, 1)
    if groef: g.pilaster(x0, x1, b, a, U, groef=groef, diep=diep, mat=mat)
    else: werk_80(g, (x0, a, x1, b), [vak] if vak else (), U, L or lp_80(1.2, .4, .8), mat, diep=diep+1, veld=veld)
    if voet: lijst_80(g, x0, x1, b, y1, f'r{voet*.4:.2f}+1.1 t{voet*.3:.2f}+.5 h{voet*.3:.2f}-1.1', U, mat, 1)


def beeld_80(g, vak, U=0, hoog=3, cel=.7, mat=WIT, buiten=None, donker=115, top=3, grond=0):
    """Beeldhouwwerk, schilderwerk of doek naar de plaat zelf: wat tussen de donkere lijnen ligt welft naar voren."""
    beeldwerk(g.b, g.H, g.k, vak, U, hoog, cel, donker, top, mat, None if buiten is None else g.vorm(buiten), grond)


def snij_80(g, naam, vak, U=0, top=1.6, wit=0, mat=WIT, binnen=None, spiegel=None, naar=(0, 0), om=None, cel=.36, niveau=None, dik=None, rand=1.):
    """Snijwerk naar de plaat zelf: de donkere of (met `wit`) de lichte vormen bol op het vlak U."""
    q = unary_union(lijnwerk(g.k, naam, vak, niveau or (.74 if wit else .5), .4, 0., .06, .1)); q = box(*vak).buffer(-.05).difference(q) if wit else q; q = q.buffer(dik if dik is not None else .3 if wit else .05)
    if binnen is not None: q = q.intersection(g.vorm(binnen))
    if spiegel is not None: q = q.intersection(box(0, 0, spiegel, 9e3)); q = unary_union([q, schaal(q, -1, 1, origin=(spiegel, 0))]).buffer(.03)
    if om is not None: q = schaal(q, -1, 1, origin=(om, 0))
    q = translate(q, *naar); w = q.bounds; K = Klei((w[0]-cel, w[1]-cel, w[2]+cel, w[3]+cel), cel); K.vorm(q, top, rand, 0, .3); K.klaar(g, U, mat, .3, None, 1, 9)


def schaduw_80(g, naam, vak, sluit=1.6, groter=.2):
    """De omtrek van een beeld op de plaat: alle lijnen samen, dichtgevuld."""
    q = unary_union(lijnwerk(g.k, naam, vak, .45, 1., .1, .1, sluit)); return unary_union([Polygon(d.exterior) for d in delen(q)]).buffer(groter)


def rand_80(g, v, w=.7, U=0, hoog=.6, mat=HOUT):
    """Een smalle opliggende rand langs de binnenkant van een grillig vak, zoals een boogzwik."""
    v = g.vorm(v); q = v.difference(v.buffer(-w, join_style=2)); glad(g, lambda: [plaatje(g, d, hoog+.4, U+hoog/2-.2, mat) for d in delen(q)])


def beeldje_80(g, x, top, voet, U=0, mat=MARMER, arm=0):
    """Een staand gewaadbeeld in het gegeven materiaal; `arm` is een hand met een voorwerp opzij."""
    i = len(g.b.d); gewaadbeeld(g, x, top, voet, U); g.b.d[i:] = [[mat, *e[1:]] for e in g.b.d[i:]]; h = voet-top
    if arm: steel(g, [(x+arm*h*.1, top+h*.3), (x+arm*h*.2, top+h*.42), (x+arm*h*.3, top+h*.44)], h*.05, h*.035, U+1, 1, mat); bol(g, x+arm*h*.32, top+h*.42, h*.055, h*.07, hoog=h*.06, uit=U+1, mat=mat)


def kruik_80(g, x, voet, h, r, U=0, mat=WIT):
    """Een siervaas met neerhangend loof en een vruchtentop, als bekroning van een kroonlijst."""
    vaas(g, x, voet, voet-h, r, U, 1, 1, mat)
    for s in (-1, 1): loofblad(g, vloei([(x+s*r*.7, voet-h*.5), (x+s*r*1.4, voet-h*.42), (x+s*r*2, voet-h*.16), (x+s*r*2.6, voet-h*.06)], 4), 4, r*.9, U, 0, mat, 1.6); krul(g, x+s*r*2.5, voet-h*.2, r*.42, s, 90, 1.2, .3, uit=U, mat=mat)


def kralen_80(g, x0, x1, y, r, n, U=0, mat=WIT, hoog=None):
    """Een rij kralen."""
    g.samen(lambda: [bol(g, x0+(x1-x0)*(i+.5)/n, y, r, r, hoog=hoog or r, uit=U-.1, mat=mat) for i in range(n)])


def fig_1(g):
    A, B, F, P = 78, 325.5, 315, '0,188.6 1.6,187.6 1.6,186.4 S4.4,184 4.4,182 0,181.6 0,180.4 A7,180.4,7,174,+ 10,175 13,178 15,178 15,176.4 17,175 17,173.4 18,173.4'; d1, d2 = (115, 227.5, 158, F), (247.5, 227.8, 290.2, F); K = 'r2.2+1.1 r1+.5 o2.3+1 r1'
    V_80(g, (A, 186, B, F), 0, 12, WIT, [d1, d2]); zolder_80(g, A, B, P); vloer_80(g, 70, 334, F)
    deur_80(g, d1, rijen_80([(118.6, 133.6), (138, 153.2)], [(231.6, 247.8), (251.8, 290.4), (294.8, 310.6)]), lijst=K); deur_80(g, d2, rijen_80([(251, 266.5), (271, 286)], [(231.4, 248.6), (251.6, 292), (296.5, 311.6)]), lijst=K)
    plint_80(g, [(A, 108.6), (164.4, 241), (296.6, B)], 307.6, F, 1.7)
    zoom = box(82.4, 191.4, 320.6, 304).difference(unary_union([box(103, 215.4, 168.6, 305), box(234.6, 215.4, 301.4, 305)])); ruit = unary_union([*[box(x-1.2, 190, x+1.2, 305) for x in [84+9.78*i for i in range(12)]], *[box(80, y-1.1, 194, y+1.1) for y in [193+10*i for i in range(12)]]])
    for d in delen(zoom.intersection(box(80, 190, 192.6, 305)).intersection(ruit)): V_80(g, d, .45, 1, BEHANG)
    for d in delen(zoom.difference(zoom.buffer(-.8, join_style=2)).intersection(box(192.6, 190, 330, 305))): V_80(g, d, .45, 1, BEHANG)


def fig_2(g):
    A, B, F, c = 403.5, 697, 315.5, 550.3; W = 'h.9+.9 r.7 o1.5-1.8'; R = 218.8; boog = [(c+32.2*math.cos(t), R-32.2*math.sin(t)) for t in (math.radians(98.6+81.4*i/12) for i in range(13))]
    vakken = [(409, 159.5, 426.4, 272.6), (431.5, 159.5, 482, 210), [(487.6, 159.5), (545.5, 159.5), *boog, (518.1, 272.6), (487.6, 272.6)]]; spiegel_ = lambda p: affinity.scale(g.vorm(p), -1, 1, origin=(c, 0)); deur = (437.4, 230, 477, F); nis = boogweg_80(c, 20, R, 309)
    werk_80(g, (A, 152, B, F), [*vakken, *map(spiegel_, vakken)], 0, W, WIT, [deur, spiegel_(deur), nis], GE); nis_80(g, c, 20, 309, R, .8); vloer_80(g, 396, 703, F)
    T = '0,152.6 0,146.6 S3,144.6 5.6,143 5.6,138 S8.4,134.6 9,134.6'; zolder_80(g, A, B, '0,156 1.3,155 1.3,152.6', velden=[(405, 546.8, T, 2), (553.8, 695.5, T, 2)]); g.boog(c, R, 20, 'r1.4+.8 o2.6+1.2 r1+.4 h1.4-1.2', 0, onder=309)

    def half():
        deur_80(g, deur, rijen_80([(441, 455.4), (458.4, 473)], [(233.4, 263.4), (265.6, 276.4), (278, 310)]), lijst='r1.2+.8 r2.6+.4 r1.2+.6', op=(1.4, .8), L=lp_80(2, .5, 1.1))
        lijst_80(g, 432.4, 482, 221.4, 225.4, 'r4+1.2', 0, HOUT, 1); lijst_80(g, 432.4, 482, 216, 221.4, 'o2.4+2.2 r1+.8 h2+1.4', 1.2, HOUT, 1)
        for a, b, p in ((A, 432.4, (406.4, 288, 429.6, 306.6)), (482, 524.2, (483.8, 288, 522, 306.6))): lambris_80(g, a, b, (278.6, 286, 308.6, F), [p], 1.4, op=(1.2, .7), L=lp_80(2.6))
    beide(g, c, half); V_80(g, (c-27, 309, c+27, F), 3, 3)
    prisma_80(g, c, -6, 9.8, 4.4, '4.4,309 4.4,306 S3,299.6 3.8,299 3.8,297.4 1.6,296.6 1.6,287 3.4,286 3.4,282.4 S0,280 0,263 .7,262.6 .7,260.6 0,260 0,244.4 .7,244 .7,241.6 0,241.2 0,225 1.2,224.6 1.2,223.4 S4,220.4 4,218.8'); V_80(g, (c-9, 218.8, c+9, 224), -3, 9)
    g.draai(c, 218.8, 5.4, [(0, 0), (.8, 0), (1.6, -2), (3, -3), (3.8, -3), (4.6, -1.6), (6, 1.4), (7.4, 2.2), (7.8, 2.2)], -6)


def fig_3(g):
    A, B, F, c, Y = 719.4, 867.4, 313.6, 794.4, 226.6; opening = boogweg_80(c, 26, Y, F)
    werk_80(g, (A, 170, B, F), [box(736.6, 189.6, 852.8, 270.4).difference(opening.buffer(3))], 0, 'p.7-.8', WIT, [opening, (A-1, 189.6, 731.4, 270.4), (858, 189.6, B+1, 270.4)], BL); [V_80(g, v, -.8, 9, BL) for v in ((A, 189.6, 731.4, 270.4), (858, 189.6, B, 270.4))]
    zolder_80(g, A, B, '0,179.4 1,178.6 1,177.6 S3.8,175.4 3.8,173 1.4,172.4 V10,163.4 12,163.4'); lijst_80(g, A, B, 184.4, 186, 'r.8+.8 r.8', 0); vloer_80(g, 716, 870, F)
    g.boog(c, Y, 26, 'r1.6+1 r1+.5 o2.4+1 r1.2', 0, onder=F, mat=HOUT)
    for a, b, n in ((A, 762.4, 8), (826.6, B, 8)):
        for i in range(n): w = (b-a)/n; V_80(g, (a+w*i+(.25 if i else 0), 277, a+w*(i+1)-.25, 308), 1.6, 0, HOUT)
        V_80(g, (a, 277, b, 308), .6, 1, HOUT); lijst_80(g, a, b, 272.6, 279, 'r1+1 o2+1.6 r1 p1+.6 r1.4', 1.4, HOUT); lijst_80(g, a, b, 306.8, F, 'r5+1.4 o1.4-1.2', 1.6, HOUT)
    # de glasdeur met een halfrond bovenlicht
    u = -5; ring = lambda r0, r1: Polygon([*cirkelboog(c, Y+.6, r1), *cirkelboog(c, Y+.6, r0)[::-1]]); V_80(g, ring(21.6, 25.8), u, 9, HOUT); V_80(g, ring(9.6, 11.8), u, 9, HOUT)
    for a in (45, 90, 135): t = math.radians(a); V_80(g, LineString([(c+11*math.cos(t), Y-11*math.sin(t)), (c+22*math.cos(t), Y-22*math.sin(t))]).buffer(.6, cap_style=2), u-.4, 8, HOUT)
    V_80(g, Polygon(cirkelboog(c, Y+.6, 22.4)), u-1.6, 7, GLAS); lijst_80(g, c-25.8, c+25.8, 226.8, 231.6, 'r1.4+.6 o1.6+1 r1+.4 r.8-1', u+.6, HOUT)
    deur_80(g, (c-25.8, 231, c+25.8, 303), [(771.4, 233.4, 791.6, 279), (797.2, 233.4, 817.4, 279), (771, 289.6, 792.4, 295.6), (796.6, 289.6, 818.4, 295.6)], u, lp_80(1.4), vleugels=2, naad=1.6, glas=(0, 1))
    lijst_80(g, c-25.8, c+25.8, 281, 288.6, 'o2+1 r1.4+.4 h2-.8 r2.2', u, HOUT); lijst_80(g, c-25.8, c+25.8, 296.6, 303, 'r2+1 o2+.8 r2.4', u, HOUT); V_80(g, (c-25.8, 302, c+25.8, 310), u+.6, 8, HOUT); V_80(g, (c-26, 309.6, c+26, F), -1, 12, N)


def fig_4(g):
    A, B, F = 884.6, 1025.4, 312.4; O = (928, 196.6, 981, F); W = 'r1+1 o1.6-.6 r.8 o1-1.4'
    werk_80(g, (A, 176, B, F), (), 0, W, WIT, [O, (A-1, 189.4, 916.2, 270.4), (992, 189.4, B+1, 270.4)]); knip = box(A, 100, B, 400)
    for v in ((A-20, 189.4, 916.2, 270.4), (992, 189.4, B+20, 270.4)): knip_rand(g, box(*v), W, 0, knip, WIT); V_80(g, box(*v).buffer(-3).intersection(knip), -1, 9, GR)
    zolder_80(g, A, B, '0,180 1,179.4 1,178 S4,174.6 4,171.6 S6.4,169.4 9,169.4'); lijst_80(g, A, B, 183, 186, 'r1+.7 r1+.4 r1-.6', 0); vloer_80(g, 880, 1030, F)
    for a, b in ((A, 920.4), (988.4, B)): lambris_80(g, a, b, (273.4, 280, 305.6, F), (), 1.4); lijst_80(g, a, b, 283, 284.6, 'r1.6+.6', 1.4, HOUT)
    # het raamwerk met bovenlichten en twee glasdeuren
    g.omlijst(O, 'r2+.8 r1+.5 r1.6 o2+1 r1', 0, 0, HOUT); u = -4; P = [(930.6, 199.2, 948.6, 213), (958.6, 199.2, 976.8, 213)]; X = [(930.6, 948.6), (958.6, 976.8)]
    deur_80(g, (928, 196.6, 981, 219), P, u, vleugels=2, naad=1.8, glas=(0, 1)); lijst_80(g, 928, 981, 214.8, 220.2, 'r1.2+.6 o2+1.2 r1+.4 r1.2-.8', u+.4, HOUT)
    deur_80(g, (928, 220, 981, F), [*rijen_80(X, [(222.8, 245.6), (246.8, 269.4)]), *rijen_80(X, [(272, 281), (284.4, 307.4)])], u-.6, lp_80(1.8), vleugels=2, naad=1.8, glas=(0, 1, 2, 3), op=(.8, .6))
    [V_80(g, (x-.3, 287, x+.3, 305), u-.4, 2, HOUT) for a, b in X for x in (a+(b-a)/3, b-(b-a)/3)]


def fig_5(g):
    A, B, F = 78.6, 216, 578.6; C = [95.6, 120.2, 144.2, 168.2, 191.8]; V_80(g, (A, 384, B, F)); vloer_80(g, 71, 216, F)
    # de kroonlijst: architraaf, fries met schijven, klossen en een zware dekplaat
    lijst_80(g, A, B, 386.6, 399.4, 'r1+.6 r1.2+.5 r5-.6 r1+.6 k1.6+1 r1.2+.4'); [g.knop(x, 393.8, 2.3, 'r.6+.9 r.7-.6 k1+.7', .4, WIT) for x in [84+6.1*i for i in range(22)]]
    V_80(g, (A, 380, B, 387), 2, 4); lijst_80(g, A, B, 371.4, 380.6, 'r.8+5.4 r1.4+.6 r1.6+1 o3.4+2 r2+.6', 2); kralen_80(g, A, B, 375.4, 1.5, 21, 9.6)
    for x in [84.2+12.12*i for i in range(11)]: g.consool(x-2.1, x+2.1, 380.6, 386.6, 5.2, 2, 2, WIT, 0)
    # het behang met ruiten en stippen
    veld = box(A, 399.4, B, 513); ruit = unary_union([LineString([(A-60, (n+f-(A-60)*s/9.36)*15.5*t), (B+60, (n+f-(B+60)*s/9.36)*15.5*t)]) for f, s, t in ((.2417, 1, 1), (-.1152, 1, -1)) for n in range(-60, 60)]).buffer(.42, cap_style=2)
    M = [(9.36*((m+.2417+n-.1152)/2+.5), 15.5*(m+.2417-n+.1152)/2) for m in range(0, 80) for n in range(-60, 40)]; [V_80(g, Point(x, y).buffer(1.15, quad_segs=3), .8, -.1, BEHANG) for x, y in M if A+1.4 < x < 117 and 401 < y < 511.6]
    for d in delen(ruit.intersection(veld)): glad(g, lambda: [plaatje(g, e, .8, .1, BEHANG) for e in stukken_(d, 60)])
    # de betimmering: pilasters met groeven, consoles en smalle panelen
    P = [(a, 529.6, a+15.6, 569.4) for a in (74.8, 100.4, 124.4, 148.4, 172.4, 196.4)]; werk_80(g, (A, 520, B, F), P, 2, 'r1+.7 o1.8-1.6 r.5+.4 p.7-.6', HOUT, diep=1.5)
    lijst_80(g, A, B, 512.8, 522.4, 'o2.2+3 r1.2+.6 k1.6+1 r1.2+.4 r1.6-1 r1.8-1', 2, HOUT); lijst_80(g, A, B, 570.6, F, 'r6.2+1.4 o1.8-1.2', 2, HOUT)
    for a, b in [*((c-3.6, c+3.6) for c in C), (212.8, 216)]: g.consool(a+.4, b-.4, 522, 530, 4, 1.4, 2.4, HOUT); lijst_80(g, a, b, 530, 534.2, 'r1+.4 r1.6-.4 r1.6+.7', 3, HOUT); g.pilaster(a, b, 570.6, 534.2, 3, groef=4 if b-a > 5 else 2, diep=1, mat=HOUT); V_80(g, (a-.3, 572.2, b+.3 if b < B else b, F), 4.4, 1, HOUT)
    for c in (83.6, *(c+12.2 for c in C)): V_80(g, (c-1.4, 523, c+1.4, 527.4), 3.4, 1, HOUT)


def fig_6(g):
    A, B, F = 216.6, 346, 579; V_80(g, (A, 384, B, F)); V_80(g, (A, 398, B, 526), .3, 1, BL); vloer_80(g, 216.6, 353, F)
    lijst_80(g, A, B, 385.2, 399.2, 'r1+.7 r1.2+.5 r6.4-.7 r1.2+.8 k1.4+.8 r1.6+.4'); V_80(g, (A, 381, B, 386), 2, 4); g.tanden(A+.6, B-.6, 381, 385.2, 34, 2, 1.8, .58, WIT)
    lijst_80(g, A, B, 371.4, 381, 'r.8+3 r1.6+2.6 r1.4+.4 o3.2+2 r2+.6', 2); kralen_80(g, A, B, 375.4, 1.6, 18, 9.4)
    P = [(a, 538, a+21.4, 568.6) for a in (218.4, 244.4, 270.4, 296.4, 322.2)]; werk_80(g, (A, 530, B, F), P, 2, 'r1.4+.7 o1.8-1.7 r.8+.5', HOUT, op=(.6, .5), diep=1.5)
    V_80(g, (A, 527, B, 534), 2, 1.5, HOUT); lijst_80(g, A, B, 522.8, 528.4, 'r1+3.4 k1.4+.8 r1.6+.4 r1.2-.8', 2, HOUT); lijst_80(g, A, B, 533, 536, 'r.8+.6 r1+.6 r.9', 2, HOUT); lijst_80(g, A, B, 570.8, F, 'r6.4+1.4 o1.6-1.2', 2, HOUT)
    for c in (218.2, 242.6, 268.6, 294.2, 319.6, 344.6): [g.consool(c+d-1, c+d+1, 528.4, 533.2, 3, 1.2, 2, HOUT, 0) for d in (-1.6, 1.6)]


def gordijn_80(g, vak, omtrek, U=0, hoog=4, mat=DOEK, cel=.6, donker=120, top=3.4):
    """Een gordijn naar de plaat: de plooien tussen de donkere lijnen komen naar voren."""
    beeld_80(g, vak, U, hoog, cel, mat, omtrek, donker, top)


def fig_7(g):
    A, B, F, c = 393, 706, 579.8, 549.6; O = (513.6, 451.6, 585.8, F); W = 'r1+1 o1.8-1.6 r.6'
    buiten_, binnen_ = [(400, 408.4, 498.6, 530), (601.4, 408.4, 699.4, 530)], [(407.4, 415.8, 491, 523.4), (609, 415.8, 691.6, 523.4)]
    werk_80(g, (A, 398, B, F), buiten_, 0, W, WIT, [O], diep=12)
    for v in binnen_: rand_(g, box(*v), 'r.8+1 o1.6-.9 r.6', -.6, 1, WIT); V_80(g, box(*v).buffer(-2.9, join_style=2), -.3, 1, GE)
    P = '0,404 1,403.4 1,401 S3.4,398 3.4,395.6 .3,393.4 .3,380'; T = '0,380 0,378.4 S3,375 5,375 5,372.6 S9,369 10,369'; M = '0,380 0,378 S3,375.6 7,375.4 7,369.4 13,369.2 13,366.6 S19,362 20,362'; zolder_80(g, A, B, P, 24, [(402, 473, T, 3), (480, 620, M, 3), (626, 697.6, T, 3)])
    [V_80(g, (x-2, 369.8, x+2, 375.2), 9.6, -5) for x in (495.4, 517.2, 539, 560.8, 582.6, 604.4)]; vloer_80(g, 384, 714, F)
    # het behang van in elkaar grijpende cirkels
    knip = box(408.6, 417, 489.8, 522.2); R = []
    for i in range(-1, 12):
        for j in range(18):
            x, y = 409+7.2*i, 424.6+7.2*j
            if (i+j) % 2 or x > 462-max(0, y-453)*.45 or y > 492-max(0, x-409)*.2: continue
            R.append(Point(x, y).buffer(7.5, quad_segs=9).difference(Point(x, y).buffer(6.8, quad_segs=9)))
    for d in delen(unary_union(R).intersection(knip)): glad(g, lambda: [plaatje(g, e, .7, -.6, BEHANG) for e in stukken_(d, 60)])
    # de betimmering
    K = [(399, 425.6), (431.4, 466.2), (472, 498.4)]
    for a, b, v in ((A, 503.8, K), (595.4, B, [(2*c-q, 2*c-p) for p, q in K])): lambris_80(g, a, b, (536, 543.4, 569, F), rijen_80(v, [(547.6, 565.4)]), 2, L='r.8+.6 o1.4-1.4 r.6', op=(.5, .4))
    # de deur met zijn omlijsting, fries en kroonlijst
    werk_80(g, (503.4, 423, 596, 446), [(507.6, 427.4, 592, 441.4)], 3, 'r1+.6 r1.2-.8 o1.2-1 r.4', HOUT, diep=1); lijst_80(g, 503.4, 596, 415.6, 423.6, 'o2.6+2 r1.6+1.4 r1 o2+1.4 r.8', 3, HOUT, 1); lijst_80(g, 503.4, 596, 440.8, 446.4, 'r1.2+.6 o2.4+1.2 r1.2+.4 r.8-1.4', 3, HOUT, 1)
    werk_80(g, (503.4, 407.8, 596, 416), [(507.4, 411.6, 592, 420)], 1, 'r.8+.5 r.8-.9', HOUT, diep=1); g.omlijst(O, 'r4+1.4 r.8+.7 r3+.5 r2.4+1', 0, 0, HOUT)
    deur_80(g, (O[0], 474, O[2], F), [(518, 480, 543.8, 546), (518, 551.8, 543.8, 569.6), (556.4, 480, 581, 546), (556.4, 551.8, 581, 569.6)], -7, 'r1+.6 o1.6-1.6 r.4', vleugels=2, naad=1.4); V_80(g, (O[0], O[1], O[2], 476), -7, 12, HOUT)
    g.zet(STAAL, 1, round(O[0], 1), round(O[2], 1), rond(Point(1.5, g.H-454).buffer(1.1, quad_segs=3)))
    kap = Polygon([(514, 452), (585.6, 452), (585.6, 473.6), (514, 473.6)]); gordijn_80(g, (513, 451, 587, 475), kap, -4, 4.6)
    L_ = [(514.4, 473), (532.4, 473), (531.6, 486), (529.4, 503), (526, 522), (522.6, 533), (521.6, 538), (524, 551), (529, 568), (530, 578), (522, 578.6), (519.4, 572), (514.6, 566), (518, 553), (518.4, 542), (515.8, 531), (514.4, 520)]
    gordijn_80(g, (513, 472, 533, 580), L_, -6, 4.4); gordijn_80(g, (565, 472, 587, 580), [(2*549.9-x, y) for x, y in L_], -6, 4.4)


def loof8_80(g, c, U=-2):
    """De vulling van een halfrond veld: een rozet tussen bladeren boven vier voluten."""
    g.knop(c, 407, 3.2, 'r.6+1.6 r.6-.6 k2+1', U, HOUT)
    for s in (-1, 1):
        bloemblad(g, c+s*1.2, 412, 11, 3.4, s*28, 1.6, U, 1, HOUT); steel(g, vloei([(c+s*.8, 418.6), (c+s*2, 412.6), (c+s*5, 410.4), (c+s*8, 412.6)], 4), .7, .5, U, 1.4, HOUT); krul(g, c+s*5, 414.6, 3.3, s, 90, 1.4, .34, uit=U, mat=HOUT); krul(g, c+s*14.4, 414.8, 3.1, -s, 90, 1.4, .34, uit=U, mat=HOUT); krul(g, c+s*10.4, 406.8, 2.9, s, 90, 1.4, .34, uit=U, mat=HOUT)
        steel(g, vloei([(c+s*8, 418.4), (c+s*10.4, 412), (c+s*13.4, 408.6), (c+s*15.6, 409.4)], 4), .7, .4, U, 1.4, HOUT); bloemblad(g, c+s*9, 418.6, 6, 2.6, s*8, 1.4, U, 1, HOUT); bloemblad(g, c+s*17.4, 418.8, 5, 2, s*-10, 1.2, U, 1, HOUT)


def fig_8(g):
    A, B, F = 795.8, 971.6, 578.6; C = (825.8, 884, 942.4); w = 58.4; V_80(g, (A, 380, B, F), -3, 12); V_80(g, (A+1, 432, B-1, 560), -2.7, 1, BL); vloer_80(g, 786, 979, F)
    # het raamwerk met behangen vakken en versierde hoeken
    X = [(798.6, 850.4), (857, 909), (915.8, 968.8)]; vakken = [(a, 435.2, b, 557.4) for a, b in X]; V_80(g, (A, 431, B, 561), 0, 2.6, HOUT, vakken)
    for a, y0, b, y1 in vakken:
        rand_(g, box(a, y0, b, y1), 'r1.2+.8 o1.4-2 r.6-.6', 0, 1, HOUT)
        for x, s in ((a, 1), (b, -1)):
            for y, t in ((y0, 1), (y1, -1)): V_80(g, [(x, y), (x+s*8, y), (x+s*7, y+t*3), (x+s*5.6, y+t*3), (x+s*5.6, y+t*5.6), (x+s*3, y+t*5.6), (x+s*3, y+t*7), (x, y+t*8)], -.2, 2.8, HOUT); piramide(g, [(x+s*2.4+d*1.5, y+t*2.4+e*1.5) for d, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))], -.3, 1.6, HOUT)
    for x in (A+1.3, 853.7, 912.3, B-1.3): V_80(g, (x-.7, 434, x+.7, 558), .8, 0, HOUT)
    lijst_80(g, A, B, 559.6, 564.6, 'r1.6+3 o2+1.2 r1.4-1.6', 0, HOUT, 1); lijst_80(g, A, B, 569.6, F, 'r7+3.6 o2-2', 0, HOUT, 1); V_80(g, (A, 564, B, 570), 1.4, 2, HOUT)
    # de lijst met tandjes, de bogen met waaiers en de overhangende kroonlijst
    lijst_80(g, A, B, 420, 432.4, 'r1.4+1 r1+.8 r4.2 k1.6+1.6 r1.8+.8 r2.4-1', 0, HOUT, 1); g.tanden(A, B, 427.2, 430, 46, 1.8, 1.4, .55, HOUT); G = [Polygon(cirkelboog(c, 420, 21.4)) for c in C]
    V_80(g, (A, 391, B, 420.6), 1, 4, HOUT, G); zw = [box(c-27, 393.6, c+27, 420).difference(Point(c, 420).buffer(28.4, quad_segs=20)) for c in C]
    for i, c in enumerate(C):
        g.boog(c, 420, 21.4, 'r1.2-1 r1.2+1.4 r2.4+.6 r1.2-1.2', 1, mat=HOUT); V_80(g, G[i], -2, 5, HOUT); loof8_80(g, c)
        for d in delen(zw[i]):
            if d.area > 2: rand_80(g, d, 1, 1, .8)
    for x in (A+2, 854.9, 913.2, B-2): V_80(g, (x-2, 392, x+2, 420), 2.2, 0, HOUT); V_80(g, (x-.6, 395, x+.6, 419), 3, 0, HOUT)
    lijst_80(g, A, B, 383, 392.4, 'r1.6+2 k2+1.6 r3.4+.6 r2.4+.8', 1, HOUT, 1); lijst_80(g, A, B, 370.4, 383.2, 'r1+1 r1-.6 h7.6+7 r1.6+.8 r1.6+.4', 5, HOUT, 1)
    for x in [801+9.55*i for i in range(18)]: g.consool(x-2.4, x+2.4, 373.6, 381.8, 7.6, 1.6, 5, HOUT, 0)


def ring_80(g, c, y, r, L, U=0, mat=HOUT, vloer=None):
    """Een ronde lijst met een vlak veld erin; L van buiten naar binnen."""
    q = leden(L); g.knop(c, y, r, [*q, (r-.05, q[-1][1])], U, mat) if vloer is None else (g.knop(c, y, r, [*q, (q[-1][0], vloer), (r-.05, vloer)], U, mat))


def fig_9(g):
    A, B, F = 96.6, 331.6, 870; C = (107.8, 179.4, 250.9, 322.6); M = [(a+b)/2 for a, b in zip(C, C[1:])]; W = 'r.8+.9 o1.6-1.6 r.6'
    hoog, laag = [(a+7.4, 660, b-7, 690.4) for a, b in zip(C, C[1:])], [(m-23.2, 710, m+23, 820) for m in M]
    V_80(g, (A, 648, B, 700), 0, 12, WIT, [box(*v).buffer(-.6, join_style=2) for v in hoog]); [vak_80(g, v, 1, 'r1+.7 o1.8-2 r.4', WIT, GEELMARMER) for v in hoog]; V_80(g, (A, 656, B, 692), 1, 1, WIT, hoog); werk_80(g, (A, 700, B, F), laag, 0, W, WIT, veld=ROODMARMER); vloer_80(g, 92, 336, F)
    # de bovenste orde met klossen en kroonlijst
    V_80(g, (A, 641, B, 652), 2, 1); lijst_80(g, A, B, 633.8, 642.4, 'r1+4.6 r1.6+.6 k1.6+1 o3+1.8 r1.4+.5', 2); kralen_80(g, A, B, 637, 1.2, 32, 9); lijst_80(g, A, B, 647.6, 651.4, 'r1+.6 o1.8+1.2 r1', 1); [V_80(g, (x-2.7, 642.4, x+2.7, 647), 6, 1) for x in [98.6+10.56*i for i in range(23)] if x < B-2.4]
    vlak_ = lambda y0, y1, U: ([vak_80(g, (a+5.6, y0+.5, b-5.6, y1-.5), U, 'r.5+.3 r.5-.8', WIT, diep=1) for a, b in zip(C, C[1:])], V_80(g, (A, y0, B, y1), U, 1, WIT, [(a+5.6, y0+.5, b-5.6, y1-.5) for a, b in zip(C, C[1:])]), [vak_80(g, (c-2.7, y0+.5, c+2.7, y1-.5), U+1.2, 'r.5+.3 r.5-.8', WIT, diep=1) or V_80(g, (c-4.2, y0, c+4.2, y1), U+1.2, 1, WIT, [(c-2.7, y0+.5, c+2.7, y1-.5)]) for c in C])
    vlak_(650.8, 656.6, 1.2); vlak_(698, 704.6, 1.2)
    for c in C: pilaster_80(g, c-5.6, c+5.6, 656.4, 692, 2.4, 4.6, 0, (c-3.4, 662, c+3.4, 688.8), soort='lijst', veld=GROENMARMER); lijst_80(g, c-5.6, c+5.6, 689.6, 692.6, 'r2+.9 o1-.7', 2.4, WIT, 1)
    lijst_80(g, A, B, 691.6, 698.4, 'r1+1 o2+1.4 r1.4+.8 k1.2+.8 r1.4+.4', 1.2); lijst_80(g, A, B, 704, 708, 'r1.2+.6 r1.4+.6 o1.4+.8', 1)
    for c in C:
        a, b = max(A, c-10), min(B, c+10); V_80(g, (a, 707, b, 826), 1.2, 1); pilaster_80(g, c-6, c+6, 707.4, 826, 3.2, 11, 6, (c-4.4, 720, c+4.4, 818.6), veld=GROENMARMER)
    # de borstwering met ronde en rechte vakken
    lijst_80(g, A, B, 824.6, 834.8, 'r1.4+.6 r1+.4 k1.2+.8 r3.2 r1+.6 o1.6+1 r1', 1); knip = box(A, 800, B, F); rond_ = [Point(m, 847.6).buffer(11.4, quad_segs=16) for m in M]; Q = [d for m in (M[0]-71.6, *M, M[2]+71.6) for d in delen(box(m-34, 836.4, m+34, 859).difference(Point(m, 847.6).buffer(14.8, quad_segs=16)).difference(box(m-12.6, 800, m+12.6, F)))]; Q = [d for d in Q if d.intersects(knip)]
    werk_80(g, (A, 834, B, 862), Q, 2.4, 'r.8+.7 o1.2-1.8 r.4', WIT, rond_, GEELMARMER, diep=1); [ring_80(g, m, 847.6, 11.4, 'r1+.7 r1.4+.6 o1.8-2.6 r.6', 2.4, WIT) or V_80(g, Point(m, 847.6).buffer(6.8, quad_segs=16), 1.4, 0, ROODMARMER) for m in M]
    lijst_80(g, A, B, 860.8, F, 'r5.8+4.4 k1.2-1 r1-.6 o1-1', 1)


def fig_10(g):
    A, B, F = 388.4, 709.4, 870.4; C, Y = (434, 549, 663.6), 773; P = [(A, 396.4), (472, 488), (495, 511), (586, 602), (609.8, 625.8), (700.4, B)]; Q = [(A, 392.6), (474.6, 485), (498, 508.4), (589.4, 599.6), (612.4, 622.6), (703.4, B)]
    O = [boogweg_80(c, 25.2, Y, F) for c in C]; V_80(g, (A, 716, B, F), 0, 14, WIT, O); vloer_80(g, 384, 714, F)
    # de attiek met marmeren vakken tussen pilasters
    vakken = [(c-38, 652.6, c+38, 687.6) for c in C]; V_80(g, (A, 697, B, 717), -.6, 11); werk_80(g, (A, 638, B, 698), vakken, 0, 'r1.4+.8 r1.2-.6 o1.6-1.2 r1+.8 r.6-.6', WIT, diep=14)
    for c in C:
        z = box(c-34, 657.4, c+34, 682.6); r_ = Polygon([(c-10.6, 670), (c, 659), (c+10.6, 670), (c, 681)]); kr = unary_union([box(c-40, 669.7, c+40, 670.3), box(c-.3, 650, c+.3, 690)])
        for d in delen(z.difference(r_).difference(kr)): V_80(g, d, -.2, 4, GROENMARMER)
        rand_(g, r_, 'r1+1.2 r1.6+.5 o1.6-1.8 r.6', -.4, 1, WIT); V_80(g, r_.buffer(-3, join_style=2), -.9, 4, ROODMARMER); g.knop(c, 670, 3, 'r.6+.6 k2+1.2', 0, GEELMARMER)
    lijst_80(g, A, B, 633.8, 644.2, 'r1+1.4 r1.2+.8 k1.4+.8 r2+3 r1+.6 o2.4+1.6 r1.4+.4'); kralen_80(g, A, B, 636.8, 1, 60, 7.2); lijst_80(g, A, B, 650, 653, 'r1+.6 r1+.6 r1', 0); lijst_80(g, A, B, 687.2, 690, 'r1+.6 r1+.6 r1', 0)
    for a, b in Q: V_80(g, (a, 650, b, 689), 1.8, 1); bladkap(g, a, b, 651, 643.8, 1.8, WIT) if b-a > 8 else lijst_80(g, a, b, 643.8, 651, 'r1+.4 r3-.4 o2+1.4 r1.2', 1.8); V_80(g, (a-1 if a > A else a, 688.4, b+1 if b < B else b, 697), 2.6, 1)
    # het hoofdgestel
    lijst_80(g, A, B, 696, 716.6, 'r5.8+1 r1+.8 k1.4+.8 r3.4+.4 r1+.4 r1.2+2.6 r2.2+.4 o2.6+1.4 r1.4+.4', 1.4); g.tanden(A+.4, B-.4, 703.8, 707.4, 64, 4.4, 1.6, .55, WIT); kralen_80(g, A, B, 700.4, 1.1, 60, 7.8); lijst_80(g, A, B, 715.8, 727.4, 'r3+1.8 r.8+.5 r2.8 r.8+.5 r2 o1.4+.9 r.8', 1); lijst_80(g, A, B, 735.8, 740, 'r1.2+.6 o1.6+.8 r1.2', 0)
    for a, b in P:
        kort = b-a < 12; bladkap(g, a, b, 738.4, 727.2, 2.8, WIT) if not kort else lijst_80(g, a, b, 727.2, 738.4, 'r1.4+.5 r4-.5 o3.4+2 r2+.4', 2.8)
        m = (a+b)/2; s = box(a+2.6 if a > A else a-9, 741, b-2.6 if b < B else b+9, 834.6); y = 787; m = A-.2 if kort and a == A else B+.2 if kort else m; s = s if kort else s.difference(Point(m, y).buffer(7.4, quad_segs=10)).difference(box(m-9, y-6.6, m+9, y+6.6)); werk_80(g, (a, 738, b, 840), [d for d in delen(s)], 2.8, 'r.5+.4 r.6-1', WIT, [] if kort else [Point(m, y).buffer(5.6, quad_segs=10)], GEELMARMER, diep=1)
        kort or ring_80(g, m, y, 5.6, 'r.8+.5 o1.2-1.2 r.4', 2.8, WIT) or V_80(g, Point(m, y).buffer(3.4, quad_segs=10), 2.6, 0, ROODMARMER); lijst_80(g, a, b, 834.8, 841.6, 'r2.4+1.4 t1.8+.5 h1.6-1.4 r1', 2.8, WIT, 0 if kort else 1)
    # de bogen; opzij een venster boven een borstwering, in het midden een glasdeur
    for c in C: g.boog(c, Y, 25.2, 'r1.4+.9 r2+.5 o2+.9 r1.6 r.8-1', 0, onder=842, mat=HOUT); [lijst_80(g, *sorted((c+s*33.2, c+s*36.6)), 773.6, 777.4, 'r1+.4 r1.4+.4 r1', 0) for s in (1, -1)]
    X = [A, 408.8, 459.2, 523.8, 574.2, 638.4, 688.8, B]
    for a, b in zip(X[::2], X[1::2]): lijst_80(g, a, b, 842, 849.2, 'r1+.8 o2.4+1.6 r1+.6 k1.4+.8 r1.4', 1); lijst_80(g, a, b, 862, F, 'r6.6+2.4 o1.6-1.2', 1)
    for a, b in ((470, 511.6), (584.6, 627)): V_80(g, (a, 849, b, F), 3.4, 1); lijst_80(g, a, b, 862, F, 'r6.6+1.4 o1.6-1', 3.4, WIT, 1)
    for c in (C[0], C[2]):
        o = boogweg_80(c, 25.2, Y, 843); V_80(g, o, -8, 12, HOUT, [box(a, 744, b, 840).intersection(o.buffer(-3)) for a, b in ((c-23, c-2), (c+2, c+23))]); V_80(g, o.buffer(-2.6), -9.6, 11.6, GLAS); V_80(g, (c-25.2, 842.6, c+25.2, F), -5, 12); lijst_80(g, c-25.2, c+25.2, 842, 849, 'o2.6+1.8 r1.4+.6 r1.4', -5); lijst_80(g, c-25.2, c+25.2, 862, F, 'r6.6+1.4 o1.6-1', -5)
    c = C[1]; V_80(g, boogweg_80(c, 25.2, Y, 782), -8, 12, HOUT, [box(c-23, 744, c+23, 774).intersection(boogweg_80(c, 22.6, Y, 774))]); V_80(g, boogweg_80(c, 23, Y, 775), -9.6, 11.6, GLAS); lijst_80(g, c-25.2, c+25.2, 774, 780, 'r1.4+.6 o2+1.2 r1.4', -8, HOUT)
    deur_80(g, (c-25.2, 780, c+25.2, F), [(526, 783, 545, 841.6), (553, 783, 572, 841.6), (525.8, 848.4, 543.8, 860.4), (552.6, 848.4, 571, 860.4)], -8, 'r.8+.6 o1.6-1.6 r.4', vleugels=2, naad=1.6, glas=(0, 1), op=(.8, .7))
    for c, naam in ((C[0], 0), (C[2], 1)):
        d = c-434; q = Polygon([(x+d, y) for x, y in [(410.4, 770), (416, 757), (426, 750), (434, 748.6), (442, 750), (452, 757), (457.8, 770), (458.6, 800), (459, 830), (458, 850), (459, 869), (449, 869.4), (446.6, 866), (452, 852), (456.4, 840), (447, 842), (440, 826), (436, 800), (433.6, 784), (432, 800), (428, 824), (420, 842), (412.6, 838), (411, 844), (415, 856), (421, 869), (411, 869.4), (409.6, 850), (409, 820), (409.6, 800)]]); gordijn_80(g, (408+d, 747, 460+d, 870), q, -4.4, 5.4)
    gordijn_80(g, (523, 747, 575, 812), [(525, 770), (531, 757), (541, 750), (549, 748.6), (557, 750), (567, 757), (573, 770), (574, 790), (573.4, 812), (571, 806), (569, 800), (572, 781), (568, 779.6), (557.4, 781), (555, 771), (549, 772.4), (543, 771), (540.6, 781), (528, 781.6), (526.4, 790), (527.6, 803), (525, 812), (523.8, 806)], -6.4, 5)


def fig_11(g):
    A, B, F = 792.2, 968.6, 871.4; C = (801, 841, 920.4, 961); V_80(g, (A, 668, B, F)); vloer_80(g, 784, 972, F, 26)
    P = '0,671.6 3.6,670 3.6,668.4 5,667.6 5,664.4 S6.6,662.4 6.6,662 3.8,661.6 3.8,650 S6.2,647 8.4,646.6 8.4,645 10.6,644.6 10.6,642'; k = lambda r, h, y: [(u, y-h*math.sin(math.acos(1-u/r)))for u in [r*i/9 for i in range(10)]]
    zolder_80(g, A, B, P, 26); D = 26
    for c, r, z, T in ((822, 16.4, 642, [(0, 642), (0, 640.4), (.8, 640)]), (881.4, 34, 642, [(0, 642), (0, 638.6), (2, 638), (2, 635.4), (6, 635), (6, 631), (6.4, 630.6)]), (942, 16.4, 642, [(0, 642), (0, 640.4), (.8, 640)])):
        u, y = T[-1]; koepel_80(g, c, r, [*T, *[(u+a, b) for a, b in k(r-u-.1, 6 if r < 20 else 10, y)[1:]]], D, .32 if r > 20 else .62)
    # bovenwand: architraaf, pilasters op consoles en drie vakken
    G = [(807, 834.6), (848, 914), (926.6, 955)]; werk_80(g, (A, 670, B, 682), [(a, 672.4, b, 680) for a, b in G], 1.4, 'r.5+.4 r.6-1', WIT, diep=1)
    for i, (a, b) in enumerate(G): snij_80(g, f'fries11{i}', (a+1.2, 672.8, b-1.2, 679.8), .8, 1.1, 1, WIT)
    lijst_80(g, A, B, 680, 683, 'r1+.6 r1+.6 r1', 0); werk_80(g, (A, 682, B, 770), [(810.4, 684, 832.4, 765.4), (849.4, 684, 912.4, 765.4), (929.4, 684, 953, 765.4)], .4, 'r1+1 o1.6-1.8 r.6', WIT, diep=1); [V_80(g, q, .2, 0, GR) for q in ((813, 686.6, 829.8, 762.8), (852, 686.6, 909.8, 762.8), (932, 686.6, 950.4, 762.8))]
    for c in C: V_80(g, (c-4.8, 670, c+4.8, 770), 2.6, 1); vak_80(g, (c-4, 674, c+4, 679.6), 2.7, 'r.4+.3 r.4-.3', WIT, diep=0); lijst_80(g, c-4.8, c+4.8, 768.6, 778, 'r1+2 r2-.4 o3+1.4 r3+.4', .6, WIT, 1); g.consool(c-4.6, c+4.6, 777.6, 785, 3.6, 1.4, 1, WIT); [V_80(g, (c+d-.6, 779, c+d+.6, 784.4), 4.6, 0) for d in (-3, 0, 3)]
    lijst_80(g, A, B, 769, 779.6, 'r1+.8 k1.4+.8 r2+.4 r1.4+.8 o2.4+1.2 r1.6+.4 r1.2', 0); lijst_80(g, A, B, 784, 791.6, 'r1.2+1 r1.4+.6 r2 o2+1.4 r1.2+.4', 0, HOUT)
    # de betimmering achter de bank
    werk_80(g, (A, 790, B, 808), [(807, 792, 834.4, 804), (847.6, 792, 914, 804), (926.6, 792, 954.6, 804)], 1, 'r.7+.5 r.7-1', HOUT, diep=1); lijst_80(g, A, B, 805.6, 813, 'r1+1.4 r1.4+.8 r2.4 o1.6+.8 r1', 1, HOUT)
    for c in C: g.consool(c-3.6, c+3.6, 791.6, 806, 5, 1.8, 1, HOUT); loof.acanthus(g, c, 794, 804.4, 5.6, 4.2, 3, HOUT)
    V_80(g, (A, 812, B, 845), 1, 1, HOUT); V_80(g, (A+1, 813, B-1, 843), 1.8, 0, DOEK); snij_80(g, 'bank11', (A+1.6, 813.6, B-1.6, 842.6), 1.7, .9, 0, AHORN, niveau=.55, binnen=box(A, 812, B, 843).difference(unary_union([Point(x, 827.6).buffer(8.6) for x in (819.6, 859.6, 900, 939.8)])))
    for x in (819.6, 859.6, 900, 939.8): g.knop(x, 827.6, 9, 'r.6+1.2 k1.4+.6 r1 r1.2-1.4 r.5', 1, HOUT)
    bank_80(g, A, B, 843, 852, F, 16, (799, 839.6, 919, 959.4), 5, HOUT); g.samen(lambda: [bol(g, x, 848, 1.1, 1.1, hoog=.9, uit=16.6, mat=KOPER) for x in [800+10.1*i for i in range(17)]])


def bank_80(g, x0, x1, y0, y1, F, D, poten, r=4, mat=HOUT, leden_=None):
    """Een vaste rustbank voor de wand: een zitting D diep op gedraaide poten."""
    h = y1-y0; lijst_80(g, x0, x1, y0, y1, f'r{h*.12:.2f}+.6 r{h*.12:.2f}-.6 r{h*.5:.2f}+.6 k{h*.14:.2f}+.8 r{h*.12:.2f}', D-1, mat, 1, 1); H_ = F-y1
    for x in poten:
        for u in (D-r, 3): g.draai(x, F, r*.5, leden_ or [(0, -.6), (H_*.08, .1), (H_*.2, .3), (H_*.26, -.8), (H_*.34, -.6), (H_*.5, .9), (H_*.58, 1.6), (H_*.66, .8), (H_*.8, -1), (H_*.88, -.6), (H_*.92, .8), (H_, 1.2)], u, mat=mat)


def fig_12(g):
    A, B, F, c = 74.4, 353.4, 1136.4, 213.8; O = (183.4, 1048, 243.2, F); zolder_80(g, A, B, '0,972.4 1.4,971 1.4,969.8 S5,966 7.4,965.8 7.4,963.6 8.8,963.2 8.8,960.8 3,960.4 A6.4,955.4,11,952.6,+ 12,954 14,954 15.6,952 15.6,949.4 18,949.4', 24)
    werk_80(g, (A, 970, B, F), [(79.4, 976.4, 172.4, 1033), (254.6, 976, 349, 1032)], 0, 'r1+1.2 o2-1 r.8', WIT, [O], GE); [rand_(g, box(*v), 'r.7+1 o1.6-.9 r.6', .2, 1, WIT) for v in ((84.2, 980.4, 167.6, 1028.6), (259.4, 979.8, 345, 1027.4))]; vloer_80(g, 72, 356, F, 26)
    g.tanden(A+8, B-8, 966, 968.6, 40, 5, 1.4, .72, WIT)
    # de betimmering met pilasters, consolelijst en vaste banken
    for a, b, P, bank in ((A, 175.4, [82.8, 99.2, 116, 133.6, 151, 168.6], (107.4, 142.4)), (252, B, [259.2, 276, 293.2, 310.4, 327.4, 344.4], (283.6, 317.6))):
        m = [(p+q)/2 for p, q in zip(P, P[1:])]; panelen = [(p-5.2, 1053.6, p+5.2, 1092.4) for p in P]; werk_80(g, (a, 1048, b, F), panelen, 1.4, 'r.6+.5 o1.2-1.6 r.3', HOUT, diep=1)
        for x in m: pilaster_80(g, x-1.9, x+1.9, 1049.6, 1093, 2.6, 4, 3, None, 2, HOUT, soort='lijst')
        lijst_80(g, a, b, 1046.6, 1050.4, 'r1+.8 r1+.5 r1.6+.6', 1.4, HOUT); V_80(g, (a, 1040, b, 1047), 2, 1, HOUT); lijst_80(g, a, b, 1036.8, 1041.4, 'r.8+4 k1.4+1 r1.4+.6 r1', 2, HOUT); [g.consool(x-2.2, x+2.2, 1041.2, 1046.8, 4, 1.6, 2, HOUT, 0) for x in m]; [vak_80(g, (p-5.4, 1042, p+5.4, 1046), 2.1, 'r.6+.5 r.5-.4', HOUT, diep=0) for p in P]
        lijst_80(g, a, b, 1091.6, 1100, 'r1.4+2.6 o2+1 r1.6+.6 r1.2-1 r1.6-.6', 1.4, HOUT); r_ = [a, *bank, b]
        for x0, x1 in zip(r_, r_[1:]): vak_80(g, (x0+1.6, 1101, x1-1.6, 1117), 1.5, 'r.8+1.8 r.8-1', HOUT, diep=1); x0 > 200 or V_80(g, (x0+3, 1102.6, x1-3, 1115.6), 3, 0, DOEK)
        bank_80(g, a, b, 1117, 1129, F, 15, bank, 3.6); V_80(g, (a, 1129, b, F), 1.6, 1, HOUT)
        if a == A:
            for i, p in enumerate(P): snij_80(g, f'paneel12{i}', (p-4.6, 1055, p+4.6, 1091.4), .2, 1.3, 1, HOUT, box(p-4.6, 1055, p+4.6, 1091.4).difference(Point(p, 1074).buffer(3))); g.knop(p, 1074, 3, 'r.6+.6 k2.2+1', 1.4, HOUT)
            for x0, x1 in zip(r_, r_[1:]):
                n = round((x1-x0-6)/4.4); w = (x1-x0-6)/n; g.samen(lambda: [bol(g, x0+3+w*(i+.5), 1104.4+4.3*j, w*.44, 2, hoog=1.3, uit=2.9, mat=DOEK) for i in range(n) for j in range(3)])
    # de deur met gebeeldhouwde pilasters, boogveld en bekroning
    for s in (1, -1):
        a, b = sorted((c+s*30.6, c+s*38.6)); V_80(g, (a, 1047, b, F), 4, 1, HOUT); g.draai(c+s*34.6, 1131, 2.4, [(0, .8), (2, .8), (3, 0), (12, .4), (14, 1.4), (16, .2), (22, 0), (27, 1.2), (31, 1.4), (34, .2), (38, 0), (52, -.5), (66, -.4), (72, -.7), (74, .2), (75, .6), (78, .2), (80, 1), (81.4, 1)], 6, mat=HOUT); lijst_80(g, a, b, 1130.6, F, 'r4+1 o1.4-.6', 4.4, HOUT, 1)
    P = [(187, 1052, 209, 1097), (187, 1099, 209, 1107.4), (187, 1109.4, 209, 1130.4)]; P += [(2*c-x1, y0, 2*c-x0, y1) for x0, y0, x1, y1 in P]; deur_80(g, O, P, -4, 'r1.2+.8 o2-1.8 r.6', vleugels=2, naad=2.2, op=(1.4, 1))
    for x, s in ((198, 1), (229.6, 0)): g.knop(x, 1074, 3.6, 'r.6+.8 r1-.5 k1.8+.6', -3.4, HOUT); g.knop(x, 1119.6, 3.2, 'r.6+.8 r1-.5 k1.4+.6', -3.4, HOUT); s and snij_80(g, 'deur12', (x-6, 1057, x+6, 1091), -3.7, 1.2, 1, HOUT, box(x-6, 1057, x+6, 1091).difference(Point(x, 1074).buffer(3.8)))
    werk_80(g, (175.2, 1037, 252.4, 1050), [(184.4, 1041.4, 243.2, 1046.6)], 5, 'r.6+.5 r.8-1', HOUT, diep=3); lijst_80(g, 175.2, 252.4, 1035.6, 1041.2, 'o2+1.4 r1.4+.6 r1.2+.4 r1', 5, HOUT, 1)
    veld = Polygon(cirkelboog(c, 1036.4, 26.4)); V_80(g, (176, 999, 251.6, 1036.4), 3, 3, HOUT, [veld]); g.boog(c, 1036.4, 26.4, 'r1.2+1.6 r1.4+.8 r4 r1+.6 k1.4+.8 r1.2', 2.4, mat=HOUT); g.samen(lambda: [bol(g, c+30.8*math.cos(t), 1036.4-30.8*math.sin(t), 1.1, 1.1, hoog=1, uit=4.6, mat=HOUT) for t in (math.pi*(i+.5)/19 for i in range(19))])
    V_80(g, veld, .8, 5, HOUT); snij_80(g, 'boog12', (c-26, 1010, c+26, 1036.4), .8, 1.8, 1, HOUT, veld.buffer(-.6).difference(Point(214, 1024).buffer(9.4)), niveau=.6); beeld_80(g, (205.6, 1015.6, 222.4, 1032.4), .8, 2.4, .4, HOUT, Point(214, 1024).buffer(8.2)); rand_80(g, Point(214, 1024).buffer(9.8), 1.6, .8, 2)
    for a, b in ((177.4, 191), (237.6, 250.6)): z = box(a, 1000.4, b, 1018).difference(Point(c, 1036.4).buffer(37.6, quad_segs=24)); [rand_80(g, d, .9, 3, .8) for d in delen(z) if d.area > 9]
    lijst_80(g, 176, 251.6, 989.8, 1000, 'r1+.8 k1.4+.8 r2+.4 r1+.8 r1.4+1.2 o2.2+1.4 r1.2+.4', 3, HOUT, 1); g.tanden(178, 249.6, 995.6, 997.6, 26, 5, 1, .55, HOUT)
    ring_80(g, 214, 980.4, 8.4, 'r1+3 r1.4+.6 o1.8-1.8 r.6-.6', 0, HOUT); beeld_80(g, (209.6, 976, 218.4, 984.8), .8, 2.4, .4, HOUT, Point(214, 980.4).buffer(4)); bloemblad(g, 214, 973.4, 5, 5, 0, 2, 2.4, 1, HOUT)
    for q in (-1, 1):
        for p, n, w in (([(8, 984), (16, 978), (24, 980), (29, 975)], 5, 8), ([(8, 987.4), (20, 987), (30, 985), (37, 988)], 6, 6), ([(6, 976), (11, 972), (17, 973)], 3, 5)): loofblad(g, vloei([(214+q*x, y) for x, y in p], 4), n, w, 1.4, 0, HOUT, 2)
        krul(g, 214+q*31, 977, 3, -q, 90, 1.3, .32, uit=1.4, mat=HOUT); krul(g, 214+q*35, 985.4, 2.6, q, 90, 1.3, .32, uit=1.4, mat=HOUT)


def vaas_80(g, x, voet, h, r, U=0, mat=KOPER, vorm_=0):
    """Vaatwerk en kleine bekroningen: 0 een vaas, 1 een beker, 2 een bol op een voet."""
    P = [[(0, .5), (.06, .5), (.12, .2), (.22, .16), (.3, .5), (.44, .95), (.6, 1), (.72, .7), (.8, .36), (.9, .4), (.95, .7), (1, .62)], [(0, .62), (.08, .6), (.16, .2), (.36, .2), (.44, .6), (.62, .9), (.96, 1), (1, .9)], [(0, .6), (.1, .55), (.2, .25), (.3, .4), (.42, .85), (.6, 1), (.78, .8), (.88, .3), (1, .12)]][vorm_]
    g.draai(x, voet, r, [(a*h, b*r-r) for a, b in P], U, mat=mat)


def fig_13(g):
    A, B, F, c = 432.8, 663.6, 1136.6, 548.4; T = '0,918.4 0,917.2 1.6,915.2 2.4,915.2'; vloer_80(g, 428, 668, F, 30)
    zolder_80(g, A, B, '0,947 1.4,946 1.4,943 2.4,940 2.4,937.4 .4,937 .4,927 5.4,926.6 5.4,924.4 7.4,923.6 7.4,921 9.4,920.4 9.4,918.4', 24, [(a, b, T, 10.4) for a, b in ((443, 450.6), (454, 500), (503.4, 546.6), (550.6, 595.6), (600.4, 643.6), (647.6, 654))])
    V_80(g, (A, 936, B, F), 0); V_80(g, (A, 969.6, B, F), .3, 0, RO); [vak_80(g, (a, 926.8, b, 935.6), .5, 'r.5+.5 r.7-.3', WIT, diep=0) for a, b in ((458.6, 492.6), (508.4, 542), (556, 590.4), (604.6, 639.4))]
    for x in (450, 457, 495, 504.6, 545.6, 552.4, 594, 601.4, 643.4, 650.6): g.consool(x-1.8, x+1.8, 926.6, 936.6, 5, 1.6, .3, WIT)
    g.tanden(442, 654, 924.2, 926.6, 60, 5, 1, .55); lijst_80(g, A, B, 963.6, 970, 'r1+.8 o1.8+1.2 r1.4+.5 r1 r1-1', 0); fries = box(A, 946.6, B, 963.4); V_80(g, fries, .5, 0)
    snij_80(g, 'fries13', (A+.6, 947, 540, 963.6), .5, 1.6, 1, WIT, niveau=.62); W = 'r.7+1 o1.6-.8 r.7-1'; rand_(g, box(437.4, 973.6, 658.4, 1036), W, 0, 1, WIT)
    for x in (456, 640.2): g.knop(x, 1001, 15, 'r.8+2 r1.2-.4 k2+.4 r1-.6 h3-.8 r1.2+.7 r1.6-.5 k3+.5', .2, KOPER); g.samen(lambda: [bol(g, x+9.4*math.cos(t), 1001+9.4*math.sin(t), .7, .7, hoog=.8, uit=1, mat=KOPER) for t in (math.pi*i/14 for i in range(28))])
    # de lambrisering met een plank voor het vaatwerk
    X = [(A, 490), (604, B)]; V_80(g, (A, 1041, B, F), 1.6, 1, HOUT)
    for a, b in X:
        lijst_80(g, a, b, 1037.6, 1042.4, 'r1+3 o2+2 r1.4+.6', 1.6, HOUT); lijst_80(g, a, b, 1046.8, 1051.2, 'r1+.8 o2+1 r1.4-.4', 1.6, HOUT); lijst_80(g, a, b, 1131.6, F, 'r3.6+1.4 o1.4-1', 1.6, HOUT)
    for m in (440, 473.4, 598+8, 622, 654.8): g.consool(m-1.8, m+1.8, 1042.4, 1047, 3.6, 1.6, 1.6, HOUT, 0)
    for s in (0, 1):
        k = (lambda x: x) if not s else (lambda x: 1096.4-x); Z = lambda a, y0, b, y1: (min(k(a), k(b)), y0, max(k(a), k(b)), y1)
        rand_(g, box(*Z(434.4, 1051.6, 479, 1131.4)), 'r1+1.4 r1.4+.6 o2.6-1 r1.4-.6', 1.5, 1, HOUT); vak_80(g, Z(441, 1058.6, 471.6, 1099), 1.7, 'r1.2+1.6 o2.4-1.4 r1.4+.8 r.8-.8', HOUT, diep=0); lijst_80(g, *Z(439.6, 0, 473.4, 0)[::2], 1100.8, 1107.8, 'r1.4+1.4 r4-.6 r1.6+.8', 1.6, HOUT)
        [vak_80(g, Z(a, 1110.6, b, 1128.8), 1.7, 'r1+1.2 o1.6-1.2 r.8-.4', HOUT, diep=0, op=(.6, .6)) for a, b in ((441, 454), (457.4, 470.6))]; vak_80(g, Z(481.8, 1052, 489.4, 1089.4), 1.7, 'r.8+1.2 o1.4-1.2 r.4', HOUT, diep=0)
    snij_80(g, 'paneel13', (447.4, 1063.6, 466.6, 1093.6), 1.8, 1.6, 1, HOUT, niveau=.6)
    for x, h, r_, v in ((456.2, 14, 4, 0), (466.8, 7, 3, 1), (476, 11, 3.6, 2), (485.4, 9, 3, 1)): vaas_80(g, x, 1037.6, h, r_, 4.4, KOPER, v)
    g.draai(446.6, 1037.6, 2, [(0, 0), (.6, 0), (1, -1), *[(4.6-4*math.cos(t), 4*math.sin(t)-2) for t in (math.pi*i/12 for i in range(2, 13))]], 4.6, mat=KOPER)
    # de kast: onderkast, middenkast met kolommen en een opzet met schelp
    U0, U1, U2 = 15, 11, 8; o0, o1 = 481.6, 615; lijst_80(g, o0, o1, 1124.4, F, 'r4.4+1.6 o2+.6 r1.6-1.4 k2-.6 r1.4', U0, HOUT, 1); P = [(496.8, 1111.6, 518.8, 1123.4), (533.8, 1111.6, 561.6, 1123.4), (577.4, 1111.6, 598.8, 1123.4)]
    werk_80(g, (o0+1.6, 1108, o1-1.6, 1125), P, U0-1.6, 'r.9+.8 o1.8-1.6 r.6', HOUT, op=(.8, .7), diep=0); [g.draai(x, 1124.4, 1.6, [(0, .4), (1.4, .4), (2, -.5), (4.6, 0), (7, .2), (10, -.4), (12, -.6), (13, .3), (14.6, .5)], U0-1, mat=HOUT) for x in (486, 492.6, 523, 530, 565, 572, 603, 610)]
    lijst_80(g, o0, o1, 1099.6, 1110, 'r1+.4 o1.6+1 r1+.5 r2.8-.8 r1.2+.8 k1.6+.7 r1', U0-1.4, HOUT, 1); kralen_80(g, o0+2, o1-2, 1105.4, .9, 44, U0-.4, HOUT); D = [(497, 1094.2, 519, 1098.4), (533.4, 1094.2, 562, 1098.4), (576.6, 1094.2, 597.6, 1098.4)]
    werk_80(g, (o0+2, 1092.6, o1-2, 1100), D, U0-2, 'r.5+.5 r.5-.9', HOUT, diep=0); lijst_80(g, o0, o1, 1089.6, 1093.6, 'r1+.6 o1.8+1.2 r1', U0-2.6, HOUT, 1); [bol(g, x, 1096.3, 1.9, 1.9, hoog=1.4, uit=U0-2, mat=HOUT) for x in (493.6, 522.6, 573.4, 602.4)]
    V = [(498.8, 1051.4, 519, 1089), (531.4, 1051.4, 546.8, 1089), (550.2, 1051.4, 565.6, 1089), (577.4, 1051.4, 598, 1089)]; werk_80(g, (490.6, 1049, 606, 1090), V, U2, 'r.8+.7 o1.6-1.5 r.6', HOUT, diep=0)
    for i, (a, y0, b, y1) in enumerate((V[0], V[3])):
        q = box(a+3.4, y0+8, b-3.4, y1-8).union(Point((a+b)/2, y0+9.6).buffer(6.2)).union(Point((a+b)/2, y1-9.6).buffer(6.2)); rand_80(g, q, .9, U2-.9, 1.2); i or snij_80(g, 'kast13', (a+2.6, y0+2, b-2.6, y1-2), U2-1, 1.6, 1, HOUT, q.buffer(-1), niveau=.6)
    snij_80(g, 'deur13', (534.6, 1054, 543.6, 1086.6), U2-1, 1.4, 1, HOUT, niveau=.6)
    for x in (494, 523.6, 528.6, 567.8, 573, 602.2): g.draai(x, 1089.8, 2, [(0, .7), (1.6, .7), (2.2, 0), (5, .3), (7, .9), (9, .4), (10, -.2), (21, -.4), (22, .4), (23, -.5), (28, .6), (31, .2), (33, -.6), (34, .3), (35, -.5), (36.6, .6), (38.4, .9), (39.6, .9)], U2+2.4, mat=HOUT)
    lijst_80(g, 490, 606.4, 1046.6, 1050.6, 'r1.2+.8 r1+.4 o1.8+.8', U1, HOUT, 1); V_80(g, (491, 1041.6, 605.4, 1047), U1, 0, HOUT); lijst_80(g, 490, 606.4, 1037.4, 1042, 'r1+1 o2+1.6 r1.6+.6', U1, HOUT, 1)
    for i, (a, b) in enumerate(((498, 520), (531.6, 547.6), (549.6, 565.6), (577, 598.6))): vak_80(g, (a, 1042.2, b, 1046.4), U1+.1, 'r.5+.5 r.5-.3', HOUT, diep=0)
    # de opzet
    O = Polygon(cirkelboog(c, 1037.6, 16.6)); R = [(498, 1016, 519.4, 1037.4), (577, 1016, 598.6, 1037.4)]; werk_80(g, (491.4, 1012, 605.6, 1038), R, U2, 'r1.4+.8 o2-1.8 r.6', HOUT, [O], diep=0); g.boog(c, 1037.6, 16.6, 'r.9+.8 r1+.6 r1.4 k1.2+.6', U2, mat=HOUT); V_80(g, O, 2, 0, HOUT)
    g.samen(lambda: [bloemblad(g, c+4*math.sin(t), 1037-4*math.cos(t), 11.6, 3, math.degrees(t), 1.8, 2, -.4, HOUT) for t in (math.pi*(i-6)/13 for i in range(13))]); bol(g, c, 1034.6, 4.4, 4.4, 2.8, hoog=3.4, uit=2, mat=HOUT)
    for a, y0, b, y1 in R: x = (a+b)/2; y = (y0+y1)/2; g.samen(lambda: [bloemblad(g, x, y, 5.4, 2.8, 45*i, 1, U2-1, .6, HOUT) for i in range(8)]); g.knop(x, y, 2.2, 'r.5+1.2 k1.6+1', U2-1, HOUT); [rand_80(g, box(x-8.6, y-8.6, x+8.6, y+8.6), .7, U2-1, .7)]
    for x in (494, 522.8, 573.8, 602.8): V_80(g, (x-2.4, 1013, x+2.4, 1038), U2+1.6, 0, HOUT); [bol(g, x, y, 1.2, 1.4, hoog=.9, uit=U2+1.6, mat=HOUT) for y in (1018, 1022.6, 1027.2, 1031.8)]
    zw = box(527, 1015.6, 569.8, 1037).difference(Point(c, 1037.6).buffer(21.8, quad_segs=20)); [rand_80(g, d, .7, U2, .6) for d in delen(zw) if d.area > 3]
    lijst_80(g, 490, 607, 1010.6, 1014, 'r1+.6 r1+.5 r1.4+.6', U2, HOUT, 1); werk_80(g, (491.4, 1006.6, 605.6, 1011.6), [(497, 1008.4, 520, 1011), (525.6, 1008.4, 545.6, 1011), (551.2, 1008.4, 571, 1011), (576.6, 1008.4, 599.4, 1011)], U2+1, 'r.4+.4 r.4-.8', HOUT, diep=0); lijst_80(g, 490, 607, 1000.6, 1007.4, 'r1+1 h1.6+1.6 r1+2.4 o2+2 r1.2+.6', U2+1, HOUT, 1)
    koep = [(527.6, 1000.6), (529.6, 995), (534, 990), (540, 987), (544, 986.4), (552.8, 986.4), (556.8, 987), (562.8, 990), (567.2, 995), (569.2, 1000.6)]; K = Klei((526, 985, 571, 1001.4), .5); K.vorm(Polygon(vloei(koep[:5], 4)+vloei(koep[5:], 4)), 7, 13, 0, 3); K.klaar(g, 2, HOUT, .5, None, 1, 9); rand_80(g, Polygon(vloei(koep[:5], 4)+vloei(koep[5:], 4)), 1.4, 5, 2)
    lijst_80(g, 541.6, 555.2, 983, 987, 'r1+1 o2+.8 r1+.5', 5, HOUT, 1); V_80(g, (543.4, 970, 553.4, 983.4), 6, 0, HOUT); g.knop(c, 977, 3, 'r.6+.8 k1.6+1', 6, KOPER); lijst_80(g, 542.4, 554.4, 966.4, 970.4, 'r1+.6 o2+1.6 r1+.4', 5.4, HOUT, 1); vaas_80(g, c, 966.8, 7.4, 3.4, 4, HOUT, 2)
    for x in (493.8, 523.4, 573, 602.8): vaas_80(g, x, 1000.8, 7, 3.4, U2, HOUT, 0)
    for x, k in ((508, 1), (587.4, -1)): V_80(g, (x-3.6, 1000, x+3.6, 1001.4), U2, -2, BRONS); beeldje_80(g, x, 980, 1000.4, U2-2.6, BRONS, k)


def fig_14(g):
    A, B, F, c = 739.6, 1018.4, 1138.8, 878.8; a0, b0 = 728.8, 1030; Y = 949.4; C = (772.8, 825.8, 878.8, 931.8, 984.8); vloer_80(g, 736, 1022, F, 26, N); U = 7
    # de gaanderij: nissen tussen pilasters onder een gewelf met steekkappen
    N0 = [boogweg_80(x, 15.2, Y, 999.6) for x in C if x != c]; mid = boogweg_80(c, 15.2, Y, 995.8); V_80(g, (a0, 916.4, b0, 1003), 0, 12, WIT, [*N0, mid]); rand_(g, mid, 'r.6+.4 r.6-1', 0, 1, WIT); V_80(g, mid.buffer(-.4), -.7, 10, BL)
    for x in C:
        g.boog(x, Y, 21.6, 'r1.4+1.6 r1.6+.8 r1.2-.8 r2.6+.8 r1+.8 r1-1.4', 0, mat=WIT); g.knop(x, 923.2, 3, 'r.6+1.4 k1.6+.8', 1.4, WIT)
        if x == c: continue
        nis_80(g, x, 15.2, 999.6, Y, .7, BL)
        if x < c: schelp(g, x, Y, 15, 11, 1.8, -2.4, WIT)
    q = box(a0, 916.4, b0, Y).difference(unary_union([Point(x, Y).buffer(30.6, quad_segs=24) for x in C])); T_ = [(799.3, 925), (852.3, 925)]
    for i, (x, y) in enumerate(T_): snij_80(g, f'zwik14{i}', (x-9, 919, x+9, 936), 0, 1.4, 1, WIT, box(x-9, 919, x+9, 936).difference(unary_union([Point(z, Y).buffer(30.8) for z in C])), niveau=.6)
    zolder_80(g, a0, b0, '0,951 0,948.4 A13,948.4,12.4,935.4,+ 12.4,926.4 B24,921.6,34,919.6,46,918.4', 22, [(a, b, '0,918.4 0,917 2.6,914 3.6,914', 15) for a, b in ((776.6, 824.4), (829.6, 929.2), (934, 981.4))], k=.32)
    for x in (745.6, 799.3, 852.3, 905.3, 958.3, 1011.4):
        for s in (-1, 1):
            if A < x+s*7.4 < B and abs(x+s*7.4-c) > 20: V_80(g, (x+s*7.4-2.6, 956.6, x+s*7.4+2.6, 1000), 1, 1); vak_80(g, (x+s*7.4-2, 958.6, x+s*7.4+2, 998.6), 1.1, 'r.4+.4 r.5-1', WIT, diep=0)
        pilaster_80(g, x-4.6, x+4.6, 956.6, 1000, 2.6, 0, 3.4, (x-3.2, 959, x+3.2, 995.4), veld=ROODMARMER); bladkap(g, x-4.6, x+4.6, 957, 950.4, 2.6, WIT); lijst_80(g, x-6.4, x+6.4, 948, 951, 'r1+.8 o1.4+.8 r.8+.4', 2.6, WIT, 1)
    for a, b in ((a0, 757.4), (788.2, 810.6), (841.2, 863.4), (894.2, 916.4), (947.2, 969.4), (1000.2, b0)): lijst_80(g, a, b, 948, 951.4, 'r1+.6 o1.6+.8 r1', 0); lijst_80(g, a, b, 955, 958, 'r1+.6 o1.2+.6 r1', 0)
    lijst_80(g, a0, b0, 999.6, 1004.6, 'r1+.8 o2.4+1.4 r1.4+.5', 3); V_80(g, (a0, 1004, b0, 1016), 2.6, 12); lijst_80(g, a0, b0, 1014, 1018.4, 'r2.4+1.2 o1.4-.6', 2.6); V_80(g, (738, 1017.6, 1021, 1022), 5, 12)
    for x in (745.6, 799.3, 852.3, 905.3, 958.3, 1011.4):
        V_80(g, (x-5.6, 1004, x+5.6, 1015), 4, 1); vak_80(g, (x-3.6, 1006, x+3.6, 1012.6), 4.1, 'r.5+.5 r.7-1', WIT, diep=0); [vak_80(g, (x+s*8.4-1.8, 1006, x+s*8.4+1.8, 1012.6), 2.7, 'r.4+.4 r.4-.6', WIT, diep=0) for s in (-1, 1)]; [V_80(g, (x+s*5.6-3, 1017.4, x+s*5.6+3, 1021.4), 7, 1) for s in (-1, 1)]
    for x in (772.4, 825.4): V_80(g, (x-6.4, 1013, x+6.4, 1015), 9.6, 0)
    beeldje_80(g, 772.4, 947.4, 1013.4, 0, MARMER); beeldje_80(g, 825.4, 946.6, 1013.4, .4, MARMER)
    # de benedenwand: pilasters met een hoofdgestel, marmeren vakken en borstwering
    O = boogweg_80(877.4, 16.2, 1060, F); V_80(g, (A, 1028, B, F), U, 12, WIT, [O]); lijst_80(g, A, B, 1021, 1031, 'r1.2+1 r1.4+.6 k1.4+1.4 r1+2.6 r2+.6 o2+1.4 r1+.4', U, WIT, 1); g.tanden(A, B, 1026.6, 1029, 70, U+2.4, 1.2, .6); lijst_80(g, A, B, 1036, 1041.4, 'r1.4+.8 r1.2+.5 o1.6+.8 r1', U, WIT, 1)
    V_80(g, (848, 1029.6, 908.6, 1042), U+3, 0); lijst_80(g, 848, 908.6, 1036, 1041.6, 'r1.4+.8 r1.2+.5 o1.6+.8 r1', U+3, WIT, 1); lijst_80(g, 846.6, 910, 1021, 1030.8, 'r1.2+1 r1.4+.6 k1.4+1.4 r1+2.6 r2+.6', U+3, WIT, 1); g.geveltop(843.4, 914.2, 1021.6, 1004, 'r1.6+1.6 r1.4+.6', 'o1.4+1 r.8+.4', U+4, U+2.4, mat=WIT)
    K = [(757.8, 787.4), (811, 840.4), (916.4, 944.6), (969.4, 997.8)]
    for a, b in K:
        m = (a+b)/2; v = box(a, 1050, b, 1098); kr = unary_union([box(m-.3, 1040, m+.3, 1110), box(a-1, 1073.8, b+1, 1074.4)]); [V_80(g, d, U+.7, -U+.4, GROENMARMER) for d in delen(v.difference(kr))]; rand_80(g, v.buffer(1), 1, U, 1.4, WIT)
        for y0, y1 in ((1042.2, 1049), (1099.6, 1105.8)): vak_80(g, (a+.6, y0, b-.6, y1), U+.1, 'r.6+.6 r.7-.4', WIT, diep=0)
        for p, q in ((a-6.2, a-1.6), (b+1.6, b+6.2)): vak_80(g, (p, 1050, q, 1097.6), U+.1, 'r.5+.5 r.6-.3', WIT, diep=0); vak_80(g, (p, 1099.6, q, 1105.8), U+.1, 'r.5+.5 r.6-.3', WIT, diep=0); vak_80(g, (p, 1042.2, q, 1049), U+.1, 'r.5+.5 r.6-.3', WIT, diep=0)
    P = [(741, 750), (795, 804), (848.6, 856.2), (900, 908.4), (952.4, 961.4), (1008, 1017.4)]
    for a, b in P: pilaster_80(g, a, b, 1041, 1107, U+2.4, 8.4, 3.4, (a+2.2, 1052, b-2.2, 1102.4), veld=ROODMARMER); V_80(g, (a-1.4, 1114, b+1.4, F), U+3.6, 0); vak_80(g, (a+1, 1116.8, b-1, 1128), U+3.7, 'r.6+.6 r.8-1', WIT, diep=0); lijst_80(g, a-1.4, b+1.4, 1106.6, 1114.6, 'r1.2+.8 r3-.4 o2.2+1.6 r1.4+.4', U+3.6, WIT, 1); lijst_80(g, a-1.4, b+1.4, 1131, F, 'r5.6+1.2 o1.4-.8', U+3.6, WIT, 1)
    for a, b in ((A, 860.6), (894.4, B)): lijst_80(g, a, b, 1106.6, 1114.6, 'r1.2+.8 r3-.4 o2.2+1.6 r1.4+.4', U+1); V_80(g, (a, 1113, b, F), U+1.4, -U); lijst_80(g, a, b, 1131, F, 'r5.6+1.4 o1.4-1', U+1.4)
    [vak_80(g, (a, 1116.6, b, 1128.4), U+1.5, 'r.9+.8 o1.6-1.4 r.5', WIT, diep=0) or V_80(g, (a+2.6, 1119.2, b-2.6, 1125.8), U+1.7, 0, GEELMARMER) for a, b in ((754, 790.6), (806.6, 843.6), (912.4, 949.4), (965, 1002))]
    g.boog(877.4, 1060, 16.2, 'r1.4+1 r1+.6 r2 k1.2+.8 r1', U, onder=1107, mat=WIT)
    doek = [(862.6, 1060), (864, 1053), (868, 1047), (874, 1045), (882, 1047), (889, 1054), (892.4, 1064), (893, 1072), (890.6, 1086), (885, 1098), (877, 1106), (871.6, 1109), (871, 1113), (870, 1118), (874, 1124), (878, 1130), (878.4, 1134), (882, 1138), (873, 1138), (862, 1138), (862.4, 1114), (861.6, 1108), (862, 1090)]; gordijn_80(g, (861, 1043.6, 894, 1138.8), doek, 0, 6)


def fig_15(g):
    A, B, F, c = 75, 348.6, 1499, 211.8; d1, d2 = (97.4, 1375.4, 137.4, F), (285.2, 1373.6, 324.6, F); OV = (99, 133)
    T = lambda y0, y1, w: f'0,{y0} 0,{y0-1.4} S{w*.45:.1f},{y0-3.4} {w*.7:.1f},{y0-3.8} {w*.7:.1f},{y1+1} {w},{y1}'
    zolder_80(g, A, B, '0,1258.4 1.4,1257.4 1.4,1255 S5,1250 5,1248.6 1,1247.4 1,1231 S4,1227 6.4,1226 6.4,1222 17,1221.6 17,1219.4 21,1216 21,1213.6 16.4,1212.6 16.4,1210 A34,1210,34,1198.4,+', 22, [(112, 166, T(1198.4, 1193, 9), 15.6), (172, 262, T(1198.4, 1190, 13), 15.6), (268, 322, T(1198.4, 1193, 9), 15.6)], k=.42)
    V_80(g, (A, 1247, B, F), 0, 12, WIT, [d1, d2, (194, 1467, 229, F)]); vloer_80(g, 70, 352, F, 24)
    # het fries en de koof met lofwerk
    for a, b in ((83, 152.6), (162, 264.4), (271, 342)): vak_80(g, (a, 1231, b, 1245.6), .5, 'r1+.7 o1.4-.8 r.6', WIT, diep=0)
    V_80(g, (A, 1229, B, 1248), .3, 1); snij_80(g, 'fries15a', (87, 1234.4, 149.6, 1242.6), .4, 1, 1, WIT, niveau=.6); snij_80(g, 'fries15b', (163, 1232.6, 228, 1244.6), .4, 1.4, 1, WIT, niveau=.6)
    snij_80(g, 'koof15', (92, 1200, 238, 1211.4), 6.6, 1.6, 1, WIT, niveau=.6)
    # de wandlijsten met parels en blad
    L = 'r.8+.9 k2.2+.8 r1-.6 o2-1'
    for i, v in enumerate(((82.6, 1264.4, 153.4, 1434.6), (160.4, 1264.4, 264.4, 1434.6), (271.4, 1264, 341.8, 1433.8))):
        x0, y0, x1, y1 = v; V_80(g, (x0+5.6, y0+5.6, x1-5.6, y1-5.6 if i == 1 else y1), .3, 0, BL); rand_(g, box(*v), L, 0, 1, WIT) if i == 1 else g.lijst([(x1, y1), (x1, y0), (x0, y0), (x0, y1)], L, 0, 0, WIT); g.samen(lambda: [bol(g, x, y0+4.6*(j+.5), .8, 1, hoog=.8, uit=1.4, mat=WIT) for x in (x0+2.4, x1-2.4) for j in range(int((y1-y0)/4.6))])
        s = (x0+x1)/2; i != 1 and [bloemblad(g, s, 1267, 9-abs(a)/20, 3.4, a, 1.8, .8, .6, WIT) for a in (-100, -74, -44, 0, 44, 74, 100)]
    # de lambrisering
    for a, b, V in ((A, 89.6, [(78, 85)]), (146, 171, [(149.8, 155.4), (158.6, 172.6)]), (252, 276.6, [(251.4, 262.6), (266, 272.6)]), (333, B, [(336.6, 344)])):
        lijst_80(g, a, b, 1441.4, 1449.4, 'r1+.8 h1.6+1 r1.4+1 o2.4+1.4 r1.4+.4', 1.6, HOUT); werk_80(g, (a, 1448, b, 1493), [(p, 1460, q, 1487) for p, q in V], 1.6, 'r.7+.5 o1.2-1.2 r.4', HOUT, diep=1); lijst_80(g, a, b, 1456, 1459, 'r1+.7 r1+.5 r1-.6', 1.6, HOUT); lijst_80(g, a, b, 1491, F, 'r6+1.4 o1.6-1', 1.6, HOUT)
        kralen_80(g, a+1, b-1, 1452.8, 1.4, max(2, round((b-a)/4.4)), 1.6, HOUT, 1)
    # de deuren met ingesprongen fries en een kuif
    for i, (d, s) in enumerate(((d1, 0), (d2, 188))):
        m = 116.6+s; x0, y0, x1, y1 = d; y = 1380+(y0-1375.4); P = [(99.4+s-.6*bool(s), y, 133.4+s-.6*bool(s), 1438.4), (99.4+s-.6*bool(s), 1441.6, 133.4+s-.6*bool(s), 1457), (99.4+s-.6*bool(s), 1460, 133.4+s-.6*bool(s), 1492)]
        deur_80(g, d, P, -4, 'r1.2+.8 o2-1.8 r.6', WIT, 'r1.6+1 r1.4+.7 o2.4+1 r1.6+.5 r1')
        for a, p0, b, p1 in (P[0], P[2]): [V_80(g, (x+q*2.6-2, y+w*2.6-2, x+q*2.6+2, y+w*2.6+2), -3.8, 0) for x, q in ((a+2, 1), (b-2, -1)) for y, w in ((p0+2, 1), (p1-2, -1))]
        a, y, b, y_ = P[1]; snij_80(g, f'deur15{i}', (a+3, y+3, b-3, y_-3), -5, 1.2, 1, WIT, niveau=.6); V_80(g, (m-28, 1362, m+27.6, 1372 if s else 1374), 1.6, 1); [g.consool(m+q*24-2.6, m+q*24+2.6, 1360, 1388, 4.4, 1.6, 1, WIT) for q in (1, -1)]
        lijst_80(g, m-26, m+26, 1364.4, 1369, 'r1+.8 o2.2+1.2 r1.4', 1.6, WIT, 1); V_80(g, (m-19.6, 1357, m+19.6, 1365), 2.4, 1); snij_80(g, f'fries15c{i}', (m-19, 1358, m+19, 1365), 2.4, 1, 1, WIT, niveau=.55) if not s else vak_80(g, (m-18, 1359, m+18, 1364), 2.5, 'r.6+.5 r.6-.4', WIT, diep=0)
        lijst_80(g, m-22, m+22, 1351, 1358, 'r1+1 h1.6+1.6 r1.4+2 o2+1.4 r1+.4', 2.4, WIT, 1); kruik_80(g, m, 1351, 28, 6.4, 4)
    # de spiegel boven de schoorsteen
    r = 25; S0 = poort(181.6, 241.6, 1440, 1319, 1293.6); sp = box(181.6, 1319, 241.6, 1440).union(Polygon(cirkelboog(211.6, 1319, 25))); buiten_ = box(174.4, 1312, 249, 1440).union(Polygon(cirkelboog(211.7, 1313, 34, 180, 0, 31))); V_80(g, buiten_, 2, 0, WIT, [sp]); V_80(g, sp, .8, 0, GLAS)
    L = 'r1+1.6 r1.2+.8 r1.4-.6 k1.6+1 r1.4-.6'; g.lijst([(181.6, 1440), (181.6, 1319)], L, 1.4, 0, WIT); g.lijst([(241.6, 1319), (241.6, 1440)], L, 1.4, 0, WIT); g.boog(211.6, 1319, 25, L, 1.8, mat=WIT)
    for x in (176.4, 247): g.draai(x, 1438, 2.4, [(0, 1.6), (4, 1.4), (6, .4), (9, 0), (60, -.2), (62, .8), (64, 0), (70, -.4), (112, -.8), (116, .6), (120, 1), (124, 1.4), (125, 2), (128, .8), (132, 0), (136, -1.6)], 3, mat=WIT); [bloemblad(g, x, y, 9, 4.6, q, 2, 4, .6, WIT) for y, q in ((1360, 0), (1352, 14), (1345, -14), (1420, 0), (1428, 180))]
    palmet(g, c, 1283, 30, 27, 7, 4, WIT); ov = affinity.scale(Point(c, 1291).buffer(1), 6.4, 7.4); V_80(g, ov, 5, 0); rand_80(g, ov, 1.4, 5, 1.2, WIT); bol(g, c, 1291, 3.4, 4.2, hoog=2, uit=5, mat=WIT)
    for s in (-1, 1):
        for p, n, w in (([(5, 1284), (14, 1277), (22, 1279), (27, 1286)], 5, 7), ([(12, 1288), (22, 1286), (30, 1292), (33, 1301)], 5, 6), ([(8, 1278), (15, 1270), (21, 1268)], 4, 6)): loofblad(g, vloei([(c+s*x, y) for x, y in p], 4), n, w, 3.4, 0, WIT, 2)
        krul(g, c+s*32, 1299, 3, -s, 90, 1.3, .3, uit=3, mat=WIT); steel(g, vloei([(c, 1301), (c+s*4, 1304), (c+s*9, 1303), (c+s*11, 1309)], 4), 1, .5, 2, 1.2, WIT); steel(g, vloei([(c, 1303), (c+s*5, 1309), (c+s*2, 1313), (c, 1305)], 4), 1, .8, 2, 1.2, WIT)
        slinger(g, c+s*3, 1311, c+s*29, 1321, 5, 5, 1.8, WIT, 0); slinger(g, c+s*29, 1321, c+s*27, 1339, 0, 4, 1.8, WIT, 0)
    slinger(g, c, 1313, c, 1339, 0, 6, 2, WIT, 0); bol(g, c, 1304, 2, 2, hoog=1.8, uit=3, mat=WIT)
    for x, s in ((176, -1), (247, 1)):
        for y, w in ((1373, 8), (1382, 9)):
            for q in (-1, 1): steel(g, vloei([(x, y+16-w), (x+q*w*.5, y+12), (x+q*w, y+6), (x+q*w, y+1)], 5), .9, .7, 5, 1.2, KOPER); g.draai(x+q*w, y+1.4, 1, [(0, 0), (.6, .8), (1.4, .8), (1.6, -.2), (6, -.4), (6.4, -.8)], 5.2, mat=KOPER)
    klok = (196, 1394.6, 225, 1440); V_80(g, (199, 1431, 223.6, 1440), 9, -1, BRONS); g.knop(211, 1412, 5.8, 'r1+1.6 r.8-.6 k.6+.3', 8, BRONS); g.knop(211, 1412, 4, 'r.3+.5 k.6+.3', 8.6, WIT); K = Klei(klok, .4); K.vorm(Polygon([(203, 1431), (205, 1420), (207, 1414), (215, 1414), (217, 1420), (219.6, 1431)]), 5, 3); K.streng(vloei([(207, 1402), (203, 1409), (203.6, 1417), (208, 1421)], 4), 5.4, 7, 0, 4).streng(vloei([(207, 1421), (203, 1424), (202.4, 1431)], 4), 4, 7, 0, 3).streng(vloei([(205, 1403), (201, 1406), (199.6, 1409)], 4), 2.6, 7, 0, 2).bol(209.4, 1398.4, 2.6, 3, 8).streng(vloei([(216, 1405), (219, 1411), (218, 1419)], 4), 4.6, 7, 0, 4).streng(vloei([(218, 1419), (221, 1424), (219, 1431)], 4), 3.6, 7, 0, 2.6).bol(217.4, 1402, 2.4, 2.6, 8).groef([(209, 1431), (210, 1420)], 1.4, 2).groef([(214, 1431), (213, 1420)], 1.4, 2); K.klaar(g, 3, BRONS, .5)
    # de marmeren schoorsteenmantel
    lijst_80(g, 164, 259, 1439.6, 1448, 'r1.4+2 h2+2.4 r2.4+1.4 k1.6+.8 r1', 9, MARMER, 1); q = Polygon([(182, 1447), (241, 1447), (241, F), (229.4, F), (229.4, 1474), (225, 1472), (224, 1467.6), (199.6, 1467.6), (198.6, 1472), (194.2, 1474), (194.2, F), (182, F)]); V_80(g, q, 7, 0, MARMER); V_80(g, (194, 1466, 229.6, F), -10, 12, LEI)
    V_80(g, (182, 1448, 241, 1457.4), 8, 0, MARMER); [vak_80(g, (a, 1449.4, b, 1456.6), 8.1, 'r.6+.6 r.8-.8', MARMER, diep=0) for a, b in ((183, 200.6), (202.4, 220), (222, 240))]; snij_80(g, 'mantel15', (195, 1457.6, 230, 1467.6), 7, 1.6, 1, MARMER, niveau=.6)
    for s in (-1, 1): x = c+s*36; g.consool(x-5, x+5, 1448, 1494, 7, 3, 7, MARMER); acanthus_80(g, x, 1464, 1490, 8, 9.6, MARMER); V_80(g, (x-6, 1492, x+6, F), 12, 0, MARMER); vak_80(g, (c+s*24.6-3.6, 1462, c+s*24.6+3.6, 1488), 7.1, 'r.6+.6 r1-1', MARMER, diep=0)
    V_80(g, (182, 1491, 194.2, F), 8.4, 0, MARMER); V_80(g, (229.4, 1491, 241, F), 8.4, 0, MARMER)


def acanthus_80(g, x, y0, y1, b, U, mat=WIT, lobben=4): loof.acanthus(g, x, y0, y1, b, U, lobben, mat)


def segment_80(g, x0, x1, y, top, gat, U, mat=WIT):
    """Een gebogen fronton met een open midden."""
    h, f, m = (x1-x0)/2, y-top, (x0+x1)/2; R = (h*h+f*f)/(2*f); k = lambda x: (x, top+R-math.sqrt(R*R-(x-m)**2)); L = 'r1.6+1.4 r1.4+.8 r2+1.2 o2.2+1.6 r1.2+.5'
    for a, b in ((x0, gat[0]), (gat[1], x1)): p = [k(a+(b-a)*i/18) for i in range(19)]; V_80(g, [*p, (b, y), (a, y)], U-1.4, 1, mat); g.lijst([(x, v+5) for x, v in p], L, U-1, 0, mat)
    V_80(g, (gat[0], top+12, gat[1], y), U-1.4, 1, mat)


def fig_16(g):
    A, B, F, c = 356.4, 737.6, 1498, 546.8; d1, d2 = (372, 1349.4, 442, F), (651.6, 1351, 721.6, F); T = '0,1179 0,1177.4 S3.6,1174.6 4.6,1174.4 4.6,1172.8 6.6,1171.4 7.4,1171.4'
    zolder_80(g, A, B, '0,1230.6 2,1229.4 2,1227 S4,1222 4,1217 3.4,1213 1,1211.4 1,1195 S5,1191 8,1189.6 12,1186 24,1185.6 24,1182 27,1181 27,1179', 26, [(a, b, T, 17) for a, b in ((390.6, 430), (434.6, 476), (480.6, 521.4), (526, 567), (572.8, 612.6), (618, 658.6), (664, 704.4))], k=.6)
    open_ = box(526.4, 1441, 567.6, F); V_80(g, (A, 1228, B, F), 0, 12, WIT, [d1, d2, open_]); vloer_80(g, 353, 742, F, 26); snij_80(g, 'fries16', (A+1, 1196, 548, 1210.4), 1.4, 1.6, 1, WIT, niveau=.62); V_80(g, (A, 1196, B, 1210.6), 1, 1)
    # de geschilderde of geweven rand om het wandvlak
    z = Polygon([(361, 1231.6), (733, 1231.6), (733, 1312), (361, 1312)]); b_ = Polygon([(371, 1240.4), (724.4, 1240.4), (724.4, 1312.4), (371, 1312.4)]); g.lijst([(724.4, 1310), (724.4, 1240.4), (371, 1240.4), (371, 1309)], 'r1+1 o2-.6 r1.6-.4', 0, 0, WIT); [V_80(g, q, .3, 0, GR) for q in delen(box(375.4, 1244.8, 720, 1421).difference(unary_union([box(359, 1312, 455, 1500), box(638.6, 1312, 735, 1500), box(500, 1424, 594, 1500)])))]
    snij_80(g, 'rand16a', (361, 1231.4, 548, 1239.4), 0, 1, 1, BEHANG, niveau=.62); snij_80(g, 'rand16b', (360.6, 1240, 367.6, 1307), 0, 1, 1, BEHANG, niveau=.62)
    # de dubbele deuren met fries, voluten en een kroonlijst
    for i, (d, s) in enumerate(((d1, 0), (d2, 279.8))):
        m = (d[0]+d[2])/2; Y = 1.4*bool(s); X = [(377, 401.6), (412.6, 438)]; P = [(a+s, y0+Y, b+s, y1+Y) for y0, y1 in ((1354.4, 1369), (1372.6, 1429), (1432, 1448), (1450.4, 1493)) for a, b in X]; deur_80(g, d, P, -5, 'r1.4+.9 o2.4-2 r.8', HOUT, 'r3+1 r1.4+.6 o3.4+1.4 r1.6+.6 r2.2', vleugels=2, naad=2, op=(1.6, 1))
        V_80(g, (m-37, 1318, m+37, 1339+Y), 2, 1, HOUT, [(m-30, 1323, m+30, 1336)]); [vak_80(g, v, 2, 'r1+.7 o1.8-1.8 r.6', HOUT, diep=0) for v in ((m-31, 1322+Y, m-10, 1335+Y), (m+10, 1322+Y, m+31, 1335+Y))]; V_80(g, (m-31, 1321, m+31, 1337), .4, 1, HOUT); g.knop(m, 1328.6+Y, 9, 'r1+3 r1.4+.6 o2-1.6 r1 k2+1.2', .4, HOUT)
        for q in (-1, 1): V_80(g, [(m+q*37, 1319), (m+q*39, 1319), (m+q*39.4, 1326), (m+q*41.6, 1331), (m+q*46, 1333), (m+q*46.4, 1338.6), (m+q*37, 1338.6)], 1.6, 1, HOUT); g.krul(m+q*42.4, 1334, 3.8, 1.6, 1.6, q, 90, HOUT)
        lijst_80(g, m-48, m+48, 1336.6+Y, 1343+Y, 'r1.6+1 o2.6+1.4 r2+.5', 1.4, HOUT, 1); lijst_80(g, m-38, m+38, 1307.6+Y, 1320+Y, 'r1.4+1 r1.6+.8 h2.6+2.6 r2+2 o3+2.6 r1.6+.5', 2, HOUT, 1)
        for q in (-1, 1): x = m+q*41; lijst_80(g, *sorted((m+q*35.2, m+q*46.4)), 1488, F, 'r8+1.4 o1.6-.8', 2, HOUT, 1)
    # de lambrisering naast de schouw
    for k in (lambda x: x, lambda x: 2*c-x):
        Z = lambda a, y0, b, y1: (min(k(a), k(b)), y0, max(k(a), k(b)), y1); a, _, b, _ = Z(454.6, 0, 503, 0); lijst_80(g, a, b, 1399.6, 1405, 'r1.2+1.2 o2.4+1.6 r1.4+.4', 1.4, HOUT); V_80(g, (a, 1404, b, 1412), 1.4, 1, HOUT); lijst_80(g, a, b, 1410.6, 1421, 'r1.4+.8 r2+.6 o2+1 r2 k1.4+.8 r1.4', 1.4, HOUT)
        werk_80(g, (a, 1420, b, F), [Z(p, 1423, q, 1430.6) for p, q in ((457, 468), (470.4, 481), (483.4, 494))]+[Z(p, 1438, q, 1485) for p, q in ((456.6, 468), (470.4, 481), (483.4, 494))], 1.4, 'r.7+.5 o1.2-1.4 r.5', HOUT, diep=1); lijst_80(g, a, b, 1432, 1437, 'r1+.8 o1.8+.8 r1.4', 1.4, HOUT); lijst_80(g, a, b, 1486, F, 'r8+1.6 o1.6-1 r1.2', 1.4, HOUT)
    snij_80(g, 'lambris16', (456, 1405.4, 503, 1411), 1.4, .9, 1, HOUT, niveau=.55)
    # de schouw: mantel met tegels, boezem met ovale spiegel en een gebogen fronton
    u = 12; ring = box(507, 1437, 586, 1488).difference(box(524, 1452, 570, 1488)); V_80(g, (495.4, 1424, 598.4, 1489), u, 0, WIT, [(512, 1437.4, 581.6, 1489)]); g.omlijst((512, 1437.4, 581.6, 1489), 'r1.4+.6 r2+.8 o2.4+.8 r1.4+.4', u-.4, 0, WIT)
    boog_ = boogweg_80(c, 14.4, 1474.6, F); V_80(g, (512, 1437.4, 581.6, F), u-6, 0, GRIJSMARMER, [(524, 1452, 570, F)]); V_80(g, (524, 1452, 570, F), u-8, 0, STAAL, [boog_]); g.omlijst((524, 1452, 570, 1489), 'r1+1 o1.6-.4', u-6, 0, KOPER); g.boog(c, 1474.6, 14.4, 'r.8+.8 r1.2+.4 r1', u-8, mat=KOPER, onder=1489)
    snij_80(g, 'tegels16', (512.6, 1441, 581, 1488), u-6, .8, 1, WIT, box(512.6, 1441, 581, 1488).difference(box(521.6, 1449.6, 572.4, 1490)), niveau=.55); V_80(g, (518, 1434, 575, F), -12.4, 13.8, LEI)
    g.balusters(c-13, c+13, 9, 1490, 1482.6, 1.3, [(0, 0), (1, 0), (2, -.4), (5, -.4), (7, .1)], u-5, STAAL); lijst_80(g, c-16, c+16, 1489, F, 'r2+.6 h2-1.4 r2 h2+1.8 r1', u-4, STAAL, 1)
    for a, b in ((494, 514), (579.6, 600)): V_80(g, (a, 1488, b, F), u+2, 0)
    V_80(g, (514, 1489, c-17, F), u-2, 0); V_80(g, (c+17, 1489, 579.6, F), u-2, 0); lijst_80(g, 492, 602, 1408, 1428.4, 'r2+1 r2+.8 h3+2.4 r3+1.4 r2.6+1 o4+2 r1.6+.6 k2.4-1', u, WIT, 1)
    p = [(507.4, 1400), (505.6, 1405), (500.4, 1411), (594, 1411), (588.6, 1405), (586.6, 1400)]; V_80(g, p, u-2, 0); g.knop(c, 1406.4, 5, 'r1+1.4 r1-.4 k1.6+.8', u-2); lijst_80(g, 509, 585, 1389.6, 1400.6, 'r2.4+3 t3+1 r1.4-.6 h2.6-1.8 r1.6-.6', u-6, WIT, 1)
    oval = affinity.scale(Point(c, 1344.6).buffer(1, quad_segs=24), 17, 24.6); W_ = u-5; V_80(g, (509.4, 1297, 584.6, 1390), W_, 0, WIT, [oval]); V_80(g, oval, W_-2, 0, GLAS); g.lijst([(x, y) for x, y in list(oval.exterior.coords)[:-1]], 'r1+1.4 k1.6+.8 r1.4-.4 r1-.8', W_-.2, 1, WIT) if oval.exterior.is_ccw else g.lijst(list(oval.exterior.coords)[:-1], 'r1+1.4 k1.6+.8 r1.4-.4 r1-.8', W_-.2, 1, WIT)
    raam_ = [(513, 1300), (524, 1300), (524, 1303), (570, 1303), (570, 1300), (581, 1300), (581, 1311), (578, 1311), (578, 1377), (581, 1377), (581, 1388), (570, 1388), (570, 1385), (524, 1385), (524, 1388), (513, 1388), (513, 1377), (516, 1377), (516, 1311), (513, 1311)]; rand_(g, raam_, 'r.6+1 r.6+.6 o1.2-1', W_, 1, WIT); rand_(g, box(519.4, 1306.4, 574.6, 1381.6), 'r.7+.8 o1.4-.7', W_, 1, WIT)
    snij_80(g, 'spiegel16', (522.4, 1310.6, 571.6, 1377), W_, 1.4, 1, WIT, box(522.4, 1310.6, 571.6, 1377).difference(affinity.scale(Point(c, 1344.6).buffer(1, quad_segs=24), 21.4, 29)), niveau=.6); g.sluitsteen(c, 1307, 1321, 6, 4, W_+4.4, WIT, 0)
    lijst_80(g, 507.4, 586.6, 1289, 1299.6, 'r1.6+1 r1.4+.6 h2+1.6 r1.6+2 r1 o2+1.4 r1+.4', W_, WIT, 1); g.tanden(513, 581, 1294.4, 1296.8, 26, W_+2.4, 1.2, .55); segment_80(g, 499, 594.6, 1289.4, 1261, (532, 561.6), W_+2.6)
    kr = (510, 1248, 584, 1290); V_80(g, affinity.scale(Point(c, 1273).buffer(1, quad_segs=16), 10.6, 14.6), W_+4, 0); snij_80(g, 'fronton16', (519, 1267, 575, 1288.6), W_+1.4, 1.8, 1, WIT, box(519, 1267, 575, 1288.6).difference(affinity.scale(Point(c, 1273).buffer(1), 11, 15)).intersection(Polygon([(519, 1288.6), (522, 1282), (536, 1272), (558, 1272), (572, 1282), (575, 1288.6)])), niveau=.6)
    ov = affinity.scale(Point(c, 1273).buffer(1, quad_segs=16), 9, 12.6); rand_80(g, ov, 1.6, W_+4, 1.6, WIT); beeld_80(g, (c-7.4, 1262, c+7.4, 1284), W_+4, 2.4, .4, WIT, ov.buffer(-1.8)); [g.krul(c+q*9, 1261, 4, W_+2, 2.6, q, 90, WIT) for q in (-1, 1)]; vaas_80(g, c, 1259, 10, 4, W_+4, WIT, 2)


def fig_17(g):
    A, B, F, c = 750.6, 1019, 1500, 878.4; vloer_80(g, 748, 1020, F, 28); T = '0,1236.6 0,1229.6 1.4,1229 S2.6,1226 2.6,1225 A6,1223,8,1220.6,+ 10,1223 11.4,1222 11.4,1218.4 14,1218.4'
    knip = box(A, 1100, B, 1600); O = box(816.6, 1253, 939.6, 1490)
    plaat_80(g, unary_union([box(807, 0, 816.6, 22), box(941.4, 0, 951.4, 22)]), 1236.6)
    for a, b, l, r_ in ((A, 807, 0, 1), (816.6, 941.4, 1, 1), (951.4, B, 1, 0)):
        p = pad(T); u, y = p[-1]; d = 1.4; schil_80(g, [*([(b, 22), (b, d)] if r_ else [(b, d)]), *([(a, d), (a, 22)] if l else [(a, d)])], p); plaat_80(g, box(a+(u-.6 if l else 0), d+u-.6, b-(u-.6 if r_ else 0), 22), y)
    vakken = [(700, 1245, 799, 1390.6), (959, 1246, 1070, 1393)]; werk_80(g, (A, 1235, B, F), vakken, 0, 'r1.4+1 r1 o1.8-1.8 r.8', WIT, [O], GE)
    [vak_80(g, (a+.5, 1238.4, b-.5, 1243.4), .1, 'r.3+.4 r.4-.3', WIT, diep=0) for a, b in zip([817+6.5*i for i in range(19)], [817+6.5*i for i in range(1, 20)])]; [g.knop((817+6.5*(i+.5)), 1240.9, 1.7, 'r.4+.5 r.4-.3 k.6+.4', 0, WIT) for i in range(19)]
    g.omlijst((O.bounds[0], O.bounds[1], O.bounds[2], 1490), 'r1.6+1 r1+.6 r1.6-.4 o2.6+1.4 r1.4', 0, 0, HOUT); V_80(g, O, -4, 10, WIT)
    # tegels achter de kachel: om en om een bloem en een schijf
    s = 6.62
    for i in range(18):
        for j in range(35):
            x, y = 818.4+s*i, 1256.6+s*j
            if box(x, y, x+s, y+s).within(box(842, 1330, 913, 1480)) or x+s > 938.8: continue
            V_80(g, (x+.2, y+.2, x+s-.2, y+s-.2), -3.2, 5, WI)
    for i in range(18):
        for j in range(35):
            x, y = 818.4+s*(i+.5), 1256.6+s*(j+.5)
            if i+j > 8-j*.4 or x > 936: continue
            V_80(g, unary_union([LineString([(x-1.7, y-1.7*q), (x+1.7, y+1.7*q)]).buffer(.4, cap_style=2) for q in (-1, 1)]) if (i+j) % 2 else Point(x, y).buffer(2, quad_segs=5).difference(Point(x, y).buffer(.9, quad_segs=5)), -2.8, 4, BL)
    # de betimmering met vooruitstekende panelen
    for a, b, P, K, N_ in ((A, 809.4, [(766.4, 1428.6, 803, 1483), (718, 1428.6, 754.6, 1483)], [(768.4, 1411, 800, 1418)], (756, 764.4, 804)), (947, B, [(952.6, 1431, 989, 1486.4), (1000, 1431, 1036.6, 1486.4)], [(955.6, 1412.6, 986, 1420.4), (1004.4, 1412.6, 1036, 1420.4)], (950.4, 990.6, 999.6))):
        V_80(g, (a, 1400, b, F), 1.6, 1, HOUT); lijst_80(g, a, b, 1399.6, 1409.4, 'r1.2+.8 r1.4+.6 o2.4+1.4 r1.4+.6 k1.4+.6 r1.2', 1.6, HOUT); lijst_80(g, a, b, 1420.6, 1425, 'r1+.8 o2+1.2 r1.4', 1.6, HOUT); lijst_80(g, a, b, 1488.6, F, 'r9+1.4 o1.6-1', 1.6, HOUT)
        for v in K: q = box(*v).intersection(knip); vak_80(g, v, 1.7, 'r.8+.8 o1.4-1 r.4', HOUT, diep=0, knip=box(a, 1400, b, F))
        for x in N_: piramide(g, [(x-1.3, 1413.4), (x+1.3, 1413.4), (x+1.3, 1416), (x-1.3, 1416)], 1.6, 1.2, HOUT)
        for p0, y0, p1, y1 in P:
            v = box(p0+3, y0+3, p1-3, y1-3); k_ = box(a, 1400, b, F); (V_80(g, v.intersection(k_), 4, 1, HOUT) if p0 < a-20 else vak_80(g, v, 1.7, 'r1.4+2.6 r1.6-.6 o2.8-1.4 r1.4+.6 r1.2-.6 p1.4+.8', HOUT, diep=0, knip=k_)); w_ = unary_union([v, *[box(x-2.6, y-2.6, x+2.6, y+2.6) for x in (p0+2.6, p1-2.6) for y in (y0+2.6, y1-2.6)], *[Point(x, y0+(y1-y0)*t).buffer(3.2, quad_segs=6) for x in (p0+3.4, p1-3.4) for t in (.24, .41, .59, .76)], Point((p0+p1)/2, y0+3).buffer(3), Point((p0+p1)/2, y1-3).buffer(3)]).difference(v.buffer(-.4)).intersection(k_)
            for d_ in delen(w_): V_80(g, d_, 2.6, 0, HOUT)
            q = box((p0+p1)/2-3.4, y0+10, (p0+p1)/2+3.4, y1-10); vak_80(g, q, 3, 'r.8+.6 r.8-.6', HOUT, diep=0, knip=k_) if q.intersects(k_) and p0 > a-20 else None
    # de kachel van gebakken aarde op bronzen klauwen
    u = 13; g.draai(839.8, F+.6, 6, [(0, -1.4), (1.6, -1.6), (3.4, -3), (5.6, -1), (7.4, 0), (8.6, 1), (10.4, 1.2)], u-4, mat=BRONS); g.draai(913.6, F+.6, 6, [(0, -1.4), (1.6, -1.6), (3.4, -3), (5.6, -1), (7.4, 0), (8.6, 1), (10.4, 1.2)], u-4, mat=BRONS); V_80(g, (832, 1489.6, 921.6, 1492), u, 3, BRONS)
    TK, R = GR, [833, 848.6, 867.6, 886.4, 904.2, 921.2]
    for a, b in zip(R, R[1:]): [V_80(g, (a+.2, y0+.2, b-.2, y1-.2), u, 3, TK) for y0, y1 in ((1467, 1472), (1472, 1485), (1485, 1490)) if not (866 < a < 868 and y0 > 1470)]
    V_80(g, (R[0], 1467, R[-1], 1490), u-.8, 3, MORTEL, [(868.4, 1475, 886, 1489)]); V_80(g, (868.4, 1475, 886, 1489.4), u-2, 0, STAAL); rand_(g, box(868.4, 1475, 886, 1489.4), 'r1+1 o1.4-1 r.6', u, 1, STAAL); g.knop(877.2, 1484, 1.8, 'r.4+1 k1+.8', u-2, KOPER)
    lijst_80(g, 837, 917.6, 1456.6, 1467.4, 'r1.6+4 r1.2-1 o3-1.6 r1.4-.6 h2-.6', u-3, TK, 1); lijst_80(g, 838.6, 916, 1434, 1441.6, 'r1.4+.6 o2+1.2 r1.6+.6 k1.4-.8', u-3, TK, 1); lijst_80(g, 838.6, 916, 1370, 1377, 'r1.4+.6 o2+1.2 r1.6+.6 k1.4-.8', u-3, TK, 1)
    for y0, y1, W in ((1440.6, 1457, [(839.6, 847.4), (850.2, 865.8), (868, 886.4), (888.4, 904.6), (907, 915)]), (1354, 1371, [(839.6, 847.4), (850, 866), (869.4, 885.6), (889, 904.6), (907.6, 915)])): werk_80(g, (838.6, y0, 916, y1), [(a, y0+1.6, b, y1-1.6) for a, b in W], u-3, 'r.8+.8 r1-1 r1+.8 r.8-.8', TK, diep=3, op=(.8, .8))
    V_80(g, (838.6, 1376, 916, 1435), u-7, 3, TK); beeld_80(g, (838.4, 1377, 916.4, 1434.6), u-7.4, 6, .6, WI, box(838.4, 1377, 916.4, 1434.6), 105, 3.4); [V_80(g, (x-.8, 1376, x+.8, 1435), u-3, 0, TK) for x in (848.4, 867.2, 887.6, 906.6)]
    V_80(g, (838.6, 1341, 916, 1355), u-4, 3, TK); snij_80(g, 'kachel17', (839, 1342, 915.6, 1353.6), u-4, 2, 1, GE, niveau=.6); lijst_80(g, 838.6, 916, 1330.6, 1342, 'r1.4+1 h2+1.4 r1.4+2.4 r2 o3+2.4 r1.6+.6', u-4, TK, 1)
    V_80(g, [(853, 1322), (901, 1322), (907, 1330.8), (847, 1330.8)], u-5, 3, TK); lijst_80(g, 854, 900, 1319.6, 1323, 'r1+1 o1.4-.4 r1-.4', u-7, TK, 1); werk_80(g, (854.6, 1298, 899.6, 1320), [(860, 1300.4, 894.6, 1318)], u-7, 'r.8+.8 r1-1.6', TK, diep=3); snij_80(g, 'kachel17b', (861.6, 1301.6, 893, 1317), u-7.8, 1.6, 1, GE, niveau=.6)
    V_80(g, (852.6, 1290, 901, 1299), u-6, 3, TK); snij_80(g, 'kachel17c', (853.4, 1290.4, 900, 1298.4), u-6, 1.4, 1, GE, niveau=.55); lijst_80(g, 853, 900.6, 1283.4, 1290.6, 'r1.2+1 r1.4+1 o2.4+1.8 r1.4+.5', u-6, TK, 1); V_80(g, [(867, 1278), (889, 1278), (894.6, 1284), (860.6, 1284)], u-8, 3, TK); lijst_80(g, 867, 889, 1275.8, 1278.6, 'r1+.8 r1+.6', u-8, TK, 1)
    for x in (842.4, 912): vaas_80(g, x, 1330.8, 24, 4.6, u-5, TK, 2)
    [vaas_80(g, x, 1283.6, 6, 2.4, u-6, TK, 0) for x in (856.6, 898)]


@blad(B_80, 'Wandverdeelingen', (-26, 8), 1574)
def _(b, H):
    g = Gevel(b, H, B_80)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17): f(g)
