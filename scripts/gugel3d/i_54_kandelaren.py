"""Gugel, plaat V.19: kandelaren. Antieke kandelabers van marmer en metaal, staande lantaarns en armblakers."""
from i_53_cartouches import *
from scipy import ndimage as nd
from shapely.affinity import rotate, translate, scale as schaal

B_54 = '087L'


# ---- Gereedschap: beeldhouwwerk om een staande as ----
ROOSTER = [1., 1.]                                                   # vergroving van snijwerk en van losse plastiek, per figuur gezet: de plaat moet in de browser vlot blijven


def om_54(g, c, u, hoeken, doe):
    """Teken een onderdeel aan de voorkant en zet het onder elke hoek om de as op diepte u (0 is voor, 90 is rechts)."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H))
    for e in w.d:
        for h in hoeken: t = math.radians(h); p, z = math.cos(t), math.sin(t); g.b.d.append({'g': [los_kopie(e)], 'm': [round(v, 5) for v in (p, -z, 0, c-p*c-z*u, z, p, 0, -u-z*c+p*u, 0, 0, 1, 0)]})


def omkleed(g, c, u, P, y0, y1, maak, n=4, cel=.6, R=None, draai=0, kant=0, mat=N, naad=0, glad_=.4, effen=1, hoeken=None, dik=0):
    """Beeldhouwwerk om een gedraaid lichaam met het silhouet P: maak(k) boetseert een van de n vakken op de uitslag (x = c is het midden, op straal R op ware breedte), daarna staat het vak rondom. `naad` 1 laat de vakken aan elkaar sluiten; `kant` 1 of -1 laat alleen de rechter- of linkerhelft staan. Met `dik` is het beeldhouwwerk een vrijstaande schaal van die dikte."""
    cel *= ROOSTER[0]; q = omtreklijn(P); ys, rs = [y+i*1e-4 for i, (_, y) in enumerate(q)], [r for r, _ in q]; R = R or max([r for r, y in q if y0 <= y <= y1], default=float(np.interp((y0+y1)/2, ys, rs))); W = math.pi*R/n
    k = Klei((c-W-3*cel, y0-cel, c+W+3*cel, y1+cel), cel); k.W = W; maak(k)
    if naad: k.h = np.where(k.h > 0, nd.gaussian_filter(k.h, glad_), 0); glad_ = 0
    vol = np.where((np.abs(k.X-c) <= W+(cel*1.6 if naad else 0)) & (k.h > 0), k.h+dik, 0); rs = [v-dik for v in rs]; H_ = hoeken or [360*i/n+draai for i in range(n)]; gelijk = {}
    for t in H_:
        t = (t+180) % 360-180; a, b = -180/n, 180/n
        if kant:
            m = t if kant > 0 else -t; lo, hi = (-m, 180-m) if m > -90 else (-m-360, -m-180); lo, hi = max(a, lo), min(b, hi)
            if hi-lo < .5: continue
            a, b = (lo, hi) if kant > 0 else (-hi, -lo)
        gelijk.setdefault((round(a, 2), round(b, 2)), []).append(t)
    for (a, b), hs in gelijk.items():
        k.h = vol.copy()
        if b-a < 360/n-.1: d = np.degrees((k.X-c)/R); k.h = np.where((d >= a) & (d <= b), k.h, 0)
        w = Bouw(); w.X = 9e3; f = Gevel(w, g.H); k.klaar(f, 0, mat, glad_, [(r, y) for r, y in zip(rs, ys)], effen, 90 if naad else 6, 0 if naad else 4)
        if not w.d: continue
        e = w.d[0]; e[-1] = [round(float(np.interp(g.H-e[3]+j*cel, ys, rs)), 2) for j in range(len(e[-1]))]
        om_54(g, c, u, hs, lambda h: h.b.d.append({'g': [e], 'w': [round(c, 2), round(R, 2), 3, u]}))


def draai_54(g, c, u, P, mat=N, kant=0, groef=(0, 0)): gedraaid(g, c, u, P, (*groef, {0: 1, -1: -1, 1: 2}[kant]) if kant or groef[0] else None, 0, mat)


def u_vorm(x, y0, y1, b):
    """Een tong: recht aan de kant van y0, rond aan de kant van y1."""
    s = 1 if y1 > y0 else -1; m = y1-s*b/2 if abs(y1-y0) > b/2 else y0; e = y1-m; return Polygon([(x-b/2, y0), *[(x-b/2*math.cos(t), m+e*math.sin(t)) for t in (i*math.pi/10 for i in range(11))], (x+b/2, y0)]).buffer(0)


def eikrans(g, c, u, P, y0, y1, n, top=2., kant=0, mat=N, cel=.5, R=None, om=0, draai=0):
    """Een eierlijst om een gedraaid lid: eieren in hun schaal, met de ronde kant onder (of met `om` boven)."""
    def maak(k):
        W, c_ = k.W, c; a, b = (y1, y0) if om else (y0, y1); s = 1 if b > a else -1
        k.vorm(u_vorm(c_, a, b, W*1.9), top*.75, 1., 0, .3); k.h = np.where(k.masker(u_vorm(c_, a, b-s*W*.2, W*1.5)) > 0, .25, k.h); k.vorm(u_vorm(c_, a, b-s*W*.42, W*1.16), top, W*.55, .2, .3)
    omkleed(g, c, u, P, y0, y1, maak, n, cel, R, draai, kant, mat, 0, .25)


def parelkrans(g, c, u, y, r, n, d, mat=N, kant=0, draai=0, lang=1.):
    om_54(g, c, u, [t for t in (360*i/n+draai for i in range(n)) if not kant or 1 < (t*kant) % 360 < 179], lambda h: bol(h, c, y, d/2*lang, d/2, hoog=d/2, uit=u+r-.1, mat=mat))


def touwkrans(g, c, u, y0, y1, r, n, mat=N, kant=0, s=1, cel=.45):
    """Een rondstaf als gedraaid koord."""
    P = [('t', y0, y1, r)]; draai_54(g, c, u, P, mat, kant); m, h = (y0+y1)/2, y1-y0; W = math.pi*r/n; b = 2*W*h/math.hypot(h, 3*W)
    omkleed(g, c, u, P, y0+h*.05, y1-h*.05, lambda k: [k.streng(vloei([(c+2*W*i-s*W*1.7, y1), (c+2*W*i-s*W*.6, y1-h*.34), (c+2*W*i+s*W*.6, y0+h*.34), (c+2*W*i+s*W*1.7, y0)], 4), b, b*.3+.6, .1) for i in (-2, -1, 0, 1, 2)], n, cel, r, 0, kant, mat, 1, .25)


def blaadje(k, weg, b, top, basis=.4, nerf=.8, breedst=.6):
    """Een blaadje met een stompe, ronde punt langs een lijn, met een groef als nerf."""
    D, T = k.langs(weg); u = np.clip(T, 0, 1); f = np.where(u < breedst, .3+.7*np.sin(math.pi/2*np.clip(u/breedst, 0, 1)), np.sqrt(np.clip(1-(np.maximum(u-breedst, 0)/(1-breedst))**2.6, 0, 1)))
    q = 1-(D/np.maximum(b/2*f, .05))**2; h = basis+(top-basis)*(.45+.55*u)*np.clip(q, 0, 1)**.4-nerf*np.clip(1-(D/(b*.13))**2, 0, 1)*np.clip((1-u)*4, 0, 1); return k.op(np.where(q > 0, np.maximum(h, basis), 0))


def veer(k, weg, b, laag, hoog, schacht=.5, op=None):
    """Een veer die over de vorige veren heen ligt: hoogte `laag` bij de wortel en `hoog` aan de ronde punt."""
    D, T = k.langs(weg); u = np.clip(T, 0, 1); f = np.sqrt(np.clip(1-np.clip((u-.72)/.28, 0, 1)**2.4, 0, 1))*(.62+.38*np.clip(u/.4, 0, 1)); q = 1-(D/np.maximum(b/2*f, .05))**2
    h = (laag+(hoog-laag)*u)*(.62+.38*np.clip(q, 0, 1)**.5)-schacht*np.clip(1-(D/(b*.11))**2, 0, 1); k.h = np.where((q > 0) & k.binnen, np.maximum(h, .3), k.h); return k


def plastiek(g, c, u, hoeken, vak, maak, cel=.6, mat=N, glad_=.4, effen=1, rek=1., zijden=(1, -1), rond_=0):
    """Een onderdeel in het staande vlak door de as (x = afstand tot de as): maak(k) boetseert één zijkant, de andere kant is het spiegelbeeld. `rek` vergroot de afstand tot de as en `rond_` rondt de omtrek af, zodat de twee kanten zonder naad in elkaar overgaan."""
    cel *= ROOSTER[1]; w = Bouw(); w.X = 9e3; k = Klei(vak, cel); maak(k)
    if rond_: d = np.clip(nd.distance_transform_edt(k.h > 0)*cel/rond_, 0, 1); k.h = k.h*np.sqrt(d*(2-d))
    k.klaar(Gevel(w, g.H), 0, mat, glad_, None, effen, 6, 4)
    for h in hoeken: t = math.radians(h); p, s = math.cos(t), math.sin(t); [g.b.d.append({'g': [los_kopie(w.d[0])], 'm': [round(q, 5) for q in (s*rek, p*e, 0, c, -p*rek, s*e, 0, -u, 0, 0, 1, 0)]}) for e in zijden]


def vloeiend_54(k, s=3): k.h = np.where(k.h > 0, np.maximum(nd.gaussian_filter(k.h, s), .5), 0)


def klauw(k, x, y, l, h, top):
    """De klauw van een leeuwenpoot van opzij: de hiel bij x, de tenen l verder, h hoog en 2 x top breed; de middelste tenen steken voor de buitenste uit."""
    P = lambda *q: Polygon(vloei([(x+l*a, y-h*b) for a, b in q], 5)).buffer(0)
    k.vorm(P((0, 0), (-.02, .5), (.2, 1), (.55, 1.02), (.8, .84), (.97, .46), (1, 0)), top*.62, h*.45, .5, .5); k.vorm(P((0, 0), (-.02, .5), (.16, .92), (.45, .96), (.66, .8), (.8, .42), (.82, 0)), top, h*.5, .5, .5)
    k.bol(x+l*.62, y-h*.62, l*.17, h*.3, top*1.12, 0, top*.4); k.bol(x+l*.84, y-h*.6, l*.13, h*.28, top*.76, 0, top*.3); k.bol(x+l*.36, y-h*.6, l*.15, h*.34, top*1.16, 0, top*.4)
    k.groef(vloei([(x+l*.5, y-h*.8), (x+l*.52, y-h*.4), (x+l*.49, y)], 4), l*.06, top*.34); [k.bol(x+l*a, y-h*.12, l*.06, h*.13, top*q) for a, q in ((.8, 1.06), (.97, .72), (.5, 1.14))]


def driehoek_54(l, s):
    """Een driehoek met afgesneden hoeken als plattegrond: zijden 2 x l lang met een voor, hoekvlakken s breed. Punten (x, diepte) om de as."""
    d = (2*l+2*s)/math.sqrt(12); p = [(-l, d), (l, d)]; uit = []
    for i in range(3): a = math.radians(120*i); uit += [(x*math.cos(a)+y*math.sin(a), y*math.cos(a)-x*math.sin(a)) for x, y in p]
    return uit


def prisma_54(g, c, u, P, y0, y1, mat=N): g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(v, 2) for x, d in P[::-1] for v in (c+x, -u-d)])


def danseres(k, x, y, h, s, soort=0):
    """Een dansende vrouw in een waaiend gewaad; (x, y) is de standvoet, h de hoogte."""
    a = h/68; p = lambda X, Y: (x+s*X*a, y+Y*a); V = lambda *P: vloei([p(*q) for q in P], 5)
    sl = V((-9, -43), (-15, -52), (-13, -62), (-4, -68), (6, -67)) if not soort else V((-10, -46), (-18, -42), (-19, -30), (-15, -20)); k.streng(sl, 5*a, 2.6*a, .4, 3*a); k.streng(sl, 2*a, 3.8*a, .4, 1*a)
    k.vorm(Polygon(V((-4, -42), (4, -42), (8, -28), (13, -12), (11, -3), (4, -5), (-2, -2), (-9, -7), (-17, -5), (-13, -16), (-7, -28), (-4, -42))).buffer(0), 3.4*a, 5*a, .5, .5)
    for q0, q1, q2 in (((-2, -40), (-7, -22), (-14, -7)), ((0, -40), (-2, -22), (-8, -7)), ((2, -40), (3, -22), (0, -5)), ((3, -40), (7, -22), (9, -5))): k.streng(V(q0, q1, q2), 2.4*a, 5*a, 1, 3.6*a)
    k.streng(V((1, -30), (6, -20), (5, -7)), 6*a, 5.6*a, 1, 4*a); k.streng(V((-2, -4), (1, -1), (5, 0)), 3*a, 3*a, .5, 2*a); k.streng(V((9, -5), (12, -2), (16, -2)), 2.8*a, 2.8*a, .5, 1.6*a)
    k.vorm(Polygon(V((-5, -54), (4, -55), (4.6, -48), (3.4, -40), (-4, -40), (-4.4, -47), (-5, -54))).buffer(0), 5.4*a, 4*a, .6, .6); [k.bol(*p(q, -50), 2.4*a, 2.2*a, 6.4*a) for q in (-2.2, 2.4)]
    k.streng(V((0, -54), (.6, -58)), 3.6*a, 4.4*a, .6); k.bol(*p(1, -61), 3.6*a, 4.4*a, 6*a); k.bol(*p(-1.6, -62.6), 3.4*a, 3*a, 5.4*a); k.streng(V((3.6, -61), (5, -59.6)), 2.4*a, 4*a, .6, 1.4*a)
    k.streng(V((-4, -53), (-8, -49), (-10, -43)) if not soort else V((-4, -53), (-9, -51), (-11, -46)), 3.4*a, 4*a, .5, 2.4*a); k.streng(V((4, -53), (9, -56), (8, -64)) if not soort else V((4, -53), (10, -49), (15, -52)), 3.4*a, 4*a, .5, 2.4*a)


def akant(k, c, y0, y1, b, n=4, top=3.2, tip=1, breed=None, tanden=5, midden=1):
    """Een acanthusblad van voet y0 naar top y1: een middennerf met aan weerszijden lobben, elk een waaier van ronde blaadjes, met oogjes ertussen en een omkrullende top."""
    h = y1-y0; H = abs(h); s_ = 1 if h > 0 else -1; Y = lambda t: y0+h*t; W = breed or (lambda t: b/2*(.72+.28*math.sin(math.pi*min(1, t/.7)))*(1-.6*max(0, (t-.42)/.58)**1.5)); L = H/(n+.6)
    k.vorm(Polygon([(c-W(t)*.62, Y(t)) for t in (i/12 for i in range(12))]+[(c+W(t)*.62, Y(t)) for t in (i/12 for i in range(11, -1, -1))]).buffer(0), top*.6, b*.22, .3, .3)
    for i in range(n, -1, -1):
        t0 = max(0, (i-.75)/(n+.6)); tm = (i+.45)/(n+.6)
        for s in (-1, 1):
            w = W(min(1, tm)); mx, my = c+s*w*.55, Y(tm)-s_*L*.12
            for j in range(tanden):
                a = math.radians(-62+130*j/(tanden-1)); rx, ry = w*.5, L*.66; ex, ey = mx+s*rx*math.cos(a), my+s_*ry*math.sin(a)
                blaadje(k, vloei([(c+s*w*.1, Y(t0*.5)), (c+s*w*.26, Y(t0*.5+(tm-t0*.5)*.6)), (mx+(ex-mx)*.3, my+(ey-my)*.3), (ex, ey)], 4), L*.36+w*.05, top*(.86+.14*math.sin(math.pi*j/(tanden-1))), .4, top*.2)
            if i: k.bult(c+s*W(tm-.45/n)*.66, Y(tm-.55/(n+.6)), L*.13, L*.17, -top*.85)
    for j in (-2, 2, -1, 1, 0): a = math.radians(j*21); d = L*(1.25-.07*abs(j)); blaadje(k, [(c, Y(.99)-s_*L*1.2), (c+d*math.sin(a), Y(.99)-s_*L*1.2+s_*d*math.cos(a))], L*.4+b*.03, top, .4, top*.2)
    if midden: [k.groef(vloei([(c+s*b*.05, Y(.0)), (c+s*b*.085, Y(.3)), (c+s*b*.03, Y(.8))], 4), max(1., b*.03), top*.35, .3) for s in (-1, 1)]; k.streng([(c, Y(0)), (c, Y(.95))], b*.085, top*1.2, .3, b*.035)
    if tip: k.bol(c, Y(.95), b*.17, H*.05, top*1.9)


def ribben(k, c, P, breed, n, top, rand=2., kern=0):
    """Een waaier of schelp met de omtrek P: ribben die met de breedte `breed(y)` meelopen."""
    d = k.masker(P if hasattr(P, 'area') else Polygon(P).buffer(0)); w = np.maximum(np.interp(k.Y, *zip(*sorted(breed))), .4); q = (k.X-c)/w
    h = .4+top*(.42+.58*np.abs(np.cos(math.pi*n*q/2)))*np.clip(d/rand, 0, 1)**.5; k.op(np.where(d > 0, h, 0)); kern and k.streng([(c, y) for y in kern], w.min()*.8+1.4, top*1.25, .5, 1.4)


def schub(k, c, W, y0, y1, rij, top, spits=0, nerf=0):
    """Schubben met de toppen omhoog: elke rij ligt over de voet van de rij erboven, om en om een halve schub versprongen."""
    n = math.ceil((y1-y0)/rij)+1
    for i in range(n):
        y = y0+rij*i; h = rij*2.2
        for m in ((-2, 0, 2) if i % 2 == 0 else (-1, 1)):
            x = c+m*W; b = W*.98; p = [(x-b, y+h), (x-b, y+rij*.95)]+([*vloei([(x-b, y+rij*.95), (x-b*.72, y+rij*.42), (x, y)], 6)[1:], *vloei([(x, y), (x+b*.72, y+rij*.42), (x+b, y+rij*.95)], 6)[1:]] if spits else [(x-b*math.cos(t), y+rij*.95-rij*.95*math.sin(t)) for t in (j*math.pi/14 for j in range(1, 15))])+[(x+b, y+h)]
            d = k.masker(Polygon(p).buffer(0)); q = top*(1-.62*np.clip((k.Y-y)/rij/1.6, 0, 1))*np.clip(d/(W*.28), .25, 1)**.5+.25; k.h = np.where((d > 0) & (k.Y <= y1), q, k.h)
            if nerf: k.h = np.where((np.abs(k.X-x) < nerf/2) & (k.Y > y+rij*.35) & (k.Y < y+rij*1.5) & (d > 0), np.maximum(k.h-top*.5, .25), k.h)


def vogel_54(k, x, y, s, a=1., wijd=0):
    """Een staande vogel, de kop naar rechts (s = 1) of links; (x, y) is de voet, a de schaal. Met `wijd` spreidt hij de vleugel en steekt hij de kop in de veren."""
    p = lambda X, Y: (x+s*X*a, y+Y*a); V = lambda *P: vloei([p(*q) for q in P], 5)
    for d in (0, 8): k.streng(V((-4+d, -20), (-3.6+d, -9), (-4+d, -1.4)), 3*a, 2.6*a, .4); [k.streng([p(-4+d, -1.6), p(-4+d+e, .4+(e == 0)*.6)], 2*a, 2*a, .3, 1*a) for e in (-5, 1, 6)]
    [veer(k, V((-6+i, -26), (-12+i*1.4, -12), (-16+i*2.6, -1-i*2.6)), 5.4*a, 1., 2.2+i*.3) for i in range(4)]
    k.vorm(Polygon(V((-1, -58), (7, -61), (13, -52), (14, -40), (9, -26), (0, -17), (-9, -20), (-13, -32), (-11, -46), (-1, -58))).buffer(0), 5.6*a, 8*a, .4, .4)
    if wijd:
        for j in range(3):
            for i in range(9-j): veer(k, V((9-i*2.2, -56+i*2.4), (22-j*5-i*3.2, -42+i*4+j*2), (40-j*10-i*5.4, -30+i*3.6-j*3)), 5.6*a, 2.6+j*1.1, 4.4+j*1.3)
        k.bol(*p(2, -58), 6*a, 5*a, 7.4*a); k.streng(V((-3, -60), (-8, -55), (-11, -50)), 4.4*a, 5*a, .6, 2*a)
    else:
        for i in range(6): veer(k, V((5-i*2.2, -48+i*2.4), (-3-i*1.6, -34+i*3), (-13-i*.6, -14+i*2.4)), 5.6*a, 3.4, 5.6-i*.25)
        for j in range(3): [veer(k, V((9-i*3.6-j, -53+j*6+i*1.6), (6-i*3.6-j, -44+j*6+i*1.8)), 5*a, 4.6, 6.2-j*.3, .3) for i in range(4)]
        k.streng(V((5, -52), (7, -60), (9, -66)), 10*a, 5.4*a, .8, 7.4*a); k.bol(*p(10.4, -67), 6*a, 5*a, 5.6*a); k.streng(V((15, -66.6), (20, -64.6), (24, -62)), 3.4*a, 3.4*a, .5, 1.2*a); k.bult(*p(12, -68), 1.3*a, 1.2*a, -1.8)


def reiger(k, x, y0, y1, s):
    """Een reiger tussen de bladen: de vleugels hangen aan weerszijden omlaag, de kop buigt voorover naar de bloem eronder."""
    h = y1-y0; p = lambda X, Y: (x+s*X, y0+Y*h); V = lambda *P: vloei([p(*q) for q in P], 5)
    k.streng(V((0, .4), (-1, .52), (1, .62)), 7, 4.6, .5, 4); k.vorm(Polygon(V((-13, .75), (-8, .64), (0, .6), (8, .64), (13, .75), (4, .71), (0, .73), (-5, .71), (-13, .75))).buffer(0), 4.4, 3, .4, .4); [k.groef([p(e*1.2, .62), p(e*7, .72)], 1.3, 1.8) for e in (-1, 0, 1)]
    k.streng(V((0, .7), (-1.4, .84), (-1, 1)), 4.4, 3.4, .4); k.vorm(Polygon(V((-11, .05), (0, .0), (11, .05), (12, .22), (6, .44), (-6, .44), (-12, .22), (-11, .05))).buffer(0), 5, 8, .4, .4)
    for e in (-1, 1):
        for i in range(7): veer(k, V((e*(17-i*1.7), .1+i*.012), (e*(21-i*2.2), .32+i*.02), (e*(17-i*2.5), .5+i*.014)), 6.4, 3.4+i*.2, 5.4+i*.3)
        for j in range(3): [veer(k, V((e*(17-i*3.4-j), .03+j*.055), (e*(19-i*3.5-j), .13+j*.055)), 5.6, 5.6, 7.2-j*.3, .3) for i in range(5)]
        k.streng(V((e*3, .02), (e*11, -.005), (e*18, .04), (e*22, .16)), 4.4, 6.6, 1, 2.4)
    k.bol(*p(0, .06), 5, 6, 8)


# ---- Figuur 9: marmeren kandelaber met danseressen, op drie leeuwenpoten ----
def fig_9(g):
    c, u = 227.6, 0; D = lambda P, **k: draai_54(g, c, u, P, **k); O = lambda P, y0, y1, maak, n, *a, **k: omkleed(g, c, u, P, y0, y1, maak, n, *a, **k); KR = (45, 135, 225, 315)
    D([(64, 881.6), (65, 882.4), (65, 886.4)]); parelkrans(g, c, u, 884.6, 64.8, 60, 2.6); P = [(62, 886.4), [(62, 886.4), (67, 889.4), (69.4, 893), (69, 897.6)]]; D(P); eikrans(g, c, u, P, 886.8, 897.2, 40, 2, cel=.45)
    P = [(54, 897.6), [(54, 899), (54.6, 901), (52, 905), (46, 909), (39, 911.8)]]; D(P); eikrans(g, c, u, P, 899.4, 911.4, 32, 2, cel=.45, R=48)
    P = [(35.4, 911.8), [(35.4, 911.8), (33, 916), (32, 920), (32, 924.6)]]; D(P); O(P, 912, 924.4, lambda k: akant(k, c, 924.2, 913, 13.6, 2, 2, 0, tanden=3), 14, .4, 34); om_54(g, c, u, [360*i/14 for i in range(14)], lambda h: bol(h, c, 915, 4, 2.4, hoog=6, uit=u+34))
    D([(34.4, 924.6), (34.4, 926.8)]); touwkrans(g, c, u, 926.8, 932.4, 36.4, 24)
    P = [(32.8, 932.4), (34, 1000)]; D(P); O(P, 932.4, 1000, lambda k: schub(k, c, k.W, 921.6, 1000, 11.2, 2.4, 1, .9), 16, .45, 33.4, naad=1)
    touwkrans(g, c, u, 1000, 1005, 37, 26); D([(36.6, 1005), (36.6, 1006.6)]); schacht_(g, c, 1078, 1006.6, 36.4, 35.6, u, 20, .1, .24, 1075.6, 1008.4, 0, 0); D([(37, 1077.6), (37, 1079.4), (36, 1079.4), (36, 1083.6), (37.6, 1083.6), (37.6, 1086)]); parelkrans(g, c, u, 1081.4, 36, 40, 3.8)
    P = [(35.6, 1086), (37.4, 1159)]; D(P)
    for i in range(6): O(P, 1086.4, 1158.8, lambda k: danseres(k, c-1 if i % 2 else c+1, 1158, 68, -1 if i in (1, 4) else 1, i % 2), 6, .42, 36.4, hoeken=[60*i-8])
    D([(38.6, 1159), (38.6, 1161), (37.6, 1161), (37.6, 1164.8), (39.6, 1164.8), (39.6, 1166.8)]); parelkrans(g, c, u, 1162.9, 37.6, 42, 3.6)
    P = [(38.4, 1166.8), (40, 1252)]; D(P)
    def net(k):
        W = k.W
        for j in range(-1, 8):
            y = 1177+12.1*j
            for m in ((-2, 0, 2) if j % 2 == 0 else (-1, 1)):
                x = c+m*W; [k.streng(vloei([(x, y-9.4), (x+s*2, y-7), (x+s*4.4, y-7.2), (x+s*6, y-5), (x+s*W*.72, y-1.6), (x+s*W*.92, y+.4), (x+s*W, y+2.7)], 4), 1.7, 1.7, .1) for s in (-1, 1)]; k.streng([(x, y+2.7+12), (x, y+1)], 1.5, 1.6, .1, 1)
                [k.bol(x+a, y+b, 2.5, 2.4, 2.6) for a, b in ((-2.5, .4), (2.5, .4), (0, -2.8))]; k.bol(x, y-.4, 1.3, 1.3, 3.4)
    O(P, 1166.8, 1251, net, 12, .42, 39.4, naad=1)
    # Kelk van acanthus: bladen met omgekrulde lippen op de hoeken en ertussen een blad dat iets lager eindigt.
    P = [(41.6, 1249), [(41.6, 1249), (44, 1262), (47.6, 1285), (51.6, 1310), (52.4, 1332), (49, 1350), (41, 1363), (32, 1371.4)]]; D(P); D([(43, 1249), (43, 1251.6)])
    B = lambda t: 12+22*math.sin(math.pi*min(1, t*1.05))**.8+4*t
    O([(45.4, 1238), (43.6, 1246), *P], 1238, 1371, lambda k: (akant(k, c, 1371, 1239, 70, 5, 4, 0, B), [k.streng(vloei([(c+x*.5, 1370.6), (c+x*1.1, 1320), (c+x, 1244)], 5), 2, 5.6, .8, 1.4) for x in (-9, -5, 5, 9)]), 4, .55, 50, 45, dik=2)
    O(P, 1251.6, 1371.2, lambda k: akant(k, c, 1371, 1252.6, 54, 4, 6, 0, lambda t: 9+17*math.sin(math.pi*min(1, t*1.02+.08))**.8), 4, .5, 50)
    om_54(g, c, u, KR, lambda h: [bol(h, c+x, 1238.6+abs(x)*.14, w, 5.6, hoog=q, uit=u+42-abs(x)*.3) for x, w, q in ((0, 9, 9.6), (-11, 7, 7.6), (11, 7, 7.6), (-19, 5, 5), (19, 5, 5))])
    P = [(33, 1371.4), [(33, 1371.4), (36, 1380), (42, 1389), (50, 1397), (54, 1403), (53, 1409)]]; D(P); O(P, 1371.8, 1408.6, lambda k: akant(k, c, 1372, 1407.6, 38, 3, 3.6, 0, lambda t: 10+8*min(1, t*1.4)), 8, .5, 46); om_54(g, c, u, [22.5+45*i for i in range(8)], lambda h: blad_bol(h, c, u, 1395, 45))
    om_54(g, c, u, [45*i for i in range(8)], lambda h: [bol(h, c+x, 1402.6, w, 5, hoog=q, uit=u+51) for x, w, q in ((0, 6, 7), (-7.6, 4.4, 5), (7.6, 4.4, 5))])
    # Voetstuk: een driezijdig blok met loofwerk tussen drie leeuwenpoten op een driehoekige plint.
    prisma_54(g, c, u, driehoek_54(46, 20), 1409, 1411.6); prisma_54(g, c, u, driehoek_54(45, 19), 1411.6, 1416); prisma_54(g, c, u, driehoek_54(42, 18), 1416, 1419.6); prisma_54(g, c, u, driehoek_54(38, 16), 1419.6, 1439); prisma_54(g, c, u, driehoek_54(40, 17), 1439, 1442); prisma_54(g, c, u, driehoek_54(24, 14), 1442, 1452); prisma_54(g, c, u, driehoek_54(8, 60), 1452, 1462)
    def loof(k):
        for s in (-1, 1):
            k.streng([(c+s*(a-c), b) for a, b in vloei([(c, 1436), (c+9, 1434), (c+16, 1427), (c+12, 1422.6), (c+8, 1426), (c+11, 1429)], 5)], 2, 2, .3, 1.4); k.streng(vloei([(c+s*14, 1432), (c+s*22, 1424), (c+s*30, 1427), (c+s*27, 1433), (c+s*22, 1431)], 5), 2, 2, .3, 1.4)
            for a, b, d, e in ((6, 1434, 5, 1424), (17, 1429, 20, 1421.6), (18, 1432, 24, 1437), (28, 1426, 34, 1421.6), (29, 1430, 36, 1436), (8, 1430, 14, 1436)): blaadje(k, vloei([(c+s*a, b), (c+s*(a+d)/2, (b+e)/2-1), (c+s*d, e)], 4), 5, 2.6, .3, .7)
        bloem_52(k, c, 1429, 4.4, 5, 3.4)
    def haar(k):
        for s in (-1, 1):
            for i in range(6): k.streng(vloei([(c+s*(44-i*1.6), 1439-i*.4), (c+s*(38-i*2.6), 1452-i*1.6), (c+s*(24-i*2.4), 1458-i*2.2), (c+s*(12+i*1.4), 1456-i*2.2)], 5), 3.4, 6-i*.4, .6, 1.4)
    om_54(g, c, u, (0, 120, 240), lambda h: (klei_(h, (c-40, 1419.8, c+40, 1438.8), u+(76+32)/math.sqrt(12)-.1, loof, .45, .35), klei_(h, (c-47, 1438.6, c+47, 1461.6), u+(48+28)/math.sqrt(12)-.1, haar, .5, .35)))
    def been(k):
        k.vorm(Polygon(vloei([(46, 1414), (58, 1412), (70, 1415), (77, 1424), (76, 1434), (72, 1442), (71, 1462)], 5)+vloei([(56, 1462), (56, 1450), (52, 1442), (44, 1438), (34, 1440), (30, 1432), (36, 1420), (46, 1414)], 5)).buffer(0), 14, 13, .5, .5)
        klauw(k, 54, 1462, 40, 20, 14); k.groef(vloei([(58, 1434), (57, 1446), (58, 1460)], 4), 3, 5); k.groef(vloei([(66, 1420), (71, 1430), (69, 1440)], 4), 2.4, 2)
    plastiek(g, c, u, (60, 180, 300), (28, 1411, 96, 1463), been, .55); prisma_54(g, c, u, driehoek_54(76, 20), 1462, 1489)


def blad_bol(h, c, u, y, r): bol(h, c, y, 5, 8, 4, hoog=5, uit=u+r)


# ---- Figuur 11: marmeren kandelaber met vogels en acanthus, op drie bladvoeten ----
SPIEGEL_54 = lambda c, L: Polygon([(c+x, y) for x, y in L]+[(c-x, y) for x, y in L[::-1]]).buffer(0)


def fig_11(g):
    c, u = 550.4, 0; D = lambda P, **k: draai_54(g, c, u, P, **k); O = lambda P, y0, y1, maak, n, *a, **k: omkleed(g, c, u, P, y0, y1, maak, n, *a, **k); KR = (45, 135, 225, 315)
    D([(107, 734), (107.6, 734.6), (107.6, 738)]); parelkrans(g, c, u, 736, 107.4, 72, 3.6); P = [(106, 738), [(106, 738), (113, 741), (119, 746), (120.6, 751), (119, 754.6)]]; D(P); eikrans(g, c, u, P, 738.4, 754.4, 30, 2.4)
    P = [(98, 754.6), (92, 756.4), [(92, 756.4), (80, 759.6), (69, 767), (60, 777.6), (51, 787), (42, 792.6)]]; D(P); O(P, 756, 792, lambda k: akant(k, c, 791.8, 756.6, 58, 3, 3.6, breed=lambda t: 15+13*min(1, t*1.4)), 8, .55, 74)
    om_54(g, c, u, [45*i for i in range(8)], lambda h: (bol(h, c, 758.6, 7.4, 3.4, hoog=5, uit=u+90), bol(h, c-6, 760.6, 3.4, 3, hoog=4, uit=u+89), bol(h, c+6, 760.6, 3.4, 3, hoog=4, uit=u+89)))
    touwkrans(g, c, u, 793, 801.6, 42.6, 18); D([(35.6, 801.6), (35.6, 805), (28.6, 805.4)])
    P = [(28.4, 805), (30, 862), (34, 868), (37, 882), (41, 910), (46, 950), (47.4, 985), (47.4, 1002), (43, 1039)]; D(P); O(P, 805.4, 868, lambda k: schub(k, c, k.W, 799, 868, 11.6, 2.6), 14, .45, 30, naad=1)
    def groot(k):
        L = vloei([(3.4, 999), (6, 978), (11, 952), (17, 930)], 5)+vloei([(17, 930), (24, 918), (29, 905), (27, 896), (20, 897)], 5)[1:]+vloei([(20, 897), (26, 890), (33, 878), (32, 867), (24, 863), (15, 872)], 5)[1:]+vloei([(15, 872), (13, 863), (7, 859), (0, 866)], 5)[1:]
        ribben(k, c, SPIEGEL_54(c, L), [(858, 27), (880, 31), (905, 26), (930, 17), (952, 11), (978, 6), (1000, 3.4)], 9, 4, 1.6); [k.bult(c+s*x, y, 2.2, 5, -3) for s in (-1, 1) for x, y in ((18, 903), (14, 880))]; k.streng([(c, 999), (c, 868)], 3.6, 5.6, .5, 1.6)
        [k.bol(c+s*x, y, 5.6, 2.8, 5.4) for s in (-1, 1) for x, y in ((26, 866), (7, 861.6))]
    O(P, 857, 999, groot, 4, .55, 46); O(P, 857, 912, lambda k: akant(k, c, 911, 860, 34, 3, 3.6, 0), 4, .55, 38, 45); O(P, 898, 999, lambda k: reiger(k, c, 903, 997, 1), 4, .55, 48, 45)
    om_54(g, c, u, KR, lambda h: (bol(h, c, 863, 9, 4.6, hoog=8.6, uit=u+35.6), bol(h, c-7, 866, 4, 4, hoog=6, uit=u+35.6), bol(h, c+7, 866, 4, 4, hoog=6, uit=u+35.6)))
    # Kelk van bladen boven de eierlijst.
    K = [(54, 988), (52.4, 1000), (49, 1018), (43.4, 1039)]
    def tong(k, x, a, b, br, h):
        k.vorm(Polygon(vloei([(x-br*.34, b), (x-br*.5, (a+b*1.4)/2.4), (x-br*.36, a+(b-a)*.16), (x, a), (x+br*.36, a+(b-a)*.16), (x+br*.5, (a+b*1.4)/2.4), (x+br*.34, b)], 5)).buffer(0), h, br*.3, .6, .6)
    O(K, 988, 1038.6, lambda k: (tong(k, c, 988.6, 1038, 38, 3.4), [k.groef(vloei([(c+s*4, 1037), (c+s*8, 1016), (c+s*5, 996)], 4), 1.6, 2) for s in (-1, 1)], k.streng(vloei([(c-13, 998), (c-7, 991.4), (c, 989.6), (c+7, 991.4), (c+13, 998)], 5), 3, 4.4, 1)), 4, .55, 48, 45, dik=6)
    O(K, 998, 1038.6, lambda k: tong(k, c, 999.6, 1038, 42, 5), 4, .55, 48, dik=3); O(K, 1008, 1038.6, lambda k: tong(k, c, 1012.4, 1038.2, 21, 7), 8, .55, 48, 22.5); O(K, 1024, 1038.6, lambda k: tong(k, c, 1029, 1038.2, 10, 8.4), 8, .5, 48, 9)
    D([(46.6, 1038.6), (46.6, 1042.4)]); parelkrans(g, c, u, 1040.5, 46.4, 48, 2.6); P = [('t', 1042.4, 1053.4, 50.6)]; D(P); eikrans(g, c, u, P, 1043, 1053, 24, 1.8, R=50)
    D([(41, 1053.4), [(41, 1053.4), (37, 1058), (37, 1063), (43, 1069.4)]]); P = [(43, 1069.4), [(43, 1069.4), (50, 1073), (52, 1084), (51.4, 1097), (46, 1107), (40, 1113)]]; D(P)
    O(P, 1069.8, 1112.4, lambda k: k.vorm(Polygon([(c-7.9, 1112), (c-8.3, 1100), (c-8.6, 1078), *[(c-8.6*math.cos(t), 1078-8*math.sin(t)) for t in (i*math.pi/10 for i in range(11))], (c+8.3, 1100), (c+7.9, 1112)]).buffer(0), 3, 7, .3, .3), 18, .5, 51); O(P, 1094, 1112.6, lambda k: (tong(k, c, 1095.6, 1112, 12, 4.6), k.bol(c, 1098, 5, 3, 6.4)), 8, .5, 50, 22.5)
    D([(40.4, 1112.6), (40.4, 1116.6)]); parelkrans(g, c, u, 1114.6, 40, 44, 2.4)
    P = [(38, 1116.6), [(38, 1116.6), (36, 1126), (36.4, 1142), (39, 1160), (46, 1179), (58, 1190)]]; D(P); O(P, 1117.4, 1189, lambda k: vogel_54(k, c-4, 1187.6, 1, .98), 2, .5, 40, -42); O(P, 1117.4, 1189, lambda k: vogel_54(k, c+4, 1187.6, -1, .98, 1), 2, .5, 40, 44)
    O(P, 1118, 1150, lambda k: k.streng(vloei([(c-4, 1119), (c, 1125), (c-5, 1131), (c-1, 1137), (c-4, 1143)], 5), 3, 3.4, .5, 1), 2, .5, 38)
    D([(60, 1189.8), (60, 1197.2)]); om_54(g, c, u, [9*i for i in range(40)], lambda h: plaatje(h, (c-3.4, 1191, c+3.4, 1196), 1.6, u+59.8, N))
    # Bol met vier grote acanthusbladen en vier waaiers ertussen.
    P = [(60, 1197.2), [(60, 1197.2), (72, 1203), (82, 1219), (87, 1241), (86, 1258), (80, 1276), (72, 1289), (66, 1296)]]; D(P)
    top_ = [(x, 1199+(x/34)**2*21-1.6*abs(math.sin(math.pi*x/8.6))) for x in (34.4*i/24 for i in range(25))]; O(P, 1197.6, 1293, lambda k: ribben(k, c, SPIEGEL_54(c, [*top_, *vloei([(34.4, 1220), (28, 1238), (17, 1262), (9, 1282), (7, 1292)], 5)[1:]]), [(1198, 34), (1220, 34), (1238, 28), (1262, 17), (1282, 9), (1293, 7)], 8, 4.4, 1.6, (1292, 1201)), 4, .55, 84)
    O(P, 1198, 1295.6, lambda k: (akant(k, c, 1295.4, 1203, 104, 4, 5, 0, lambda t: 25+27*math.sin(math.pi*min(1, t*1.02+.02))**.8, 5), [k.streng(vloei([(c+x*.5, 1295), (c+x*.8, 1250), (c+x, 1212)], 5), 2, 5.8, .8, 1) for x in (-9, -4.4, 4.4, 9)]), 4, .55, 84, 45)
    om_54(g, c, u, KR, lambda h: [bol(h, c+x, 1206+abs(x)*.16, w, 5, hoog=q, uit=u+72-abs(x)*.25) for x, w, q in ((0, 12, 10), (-13, 8, 7), (13, 8, 7), (-22, 6, 5), (22, 6, 5))])
    D([(66.4, 1296), (66.4, 1301.6)]); parelkrans(g, c, u, 1299, 66, 60, 2.6)
    P = [(60, 1301.6), [(60, 1301.6), (52, 1309), (47.6, 1322), (47.6, 1337), (52, 1350), (63, 1359), (80.6, 1365.4)]]; D(P)
    def stam(k):
        k.vorm(Polygon(vloei([(c-5, 1332), (c-6.4, 1344), (c-6, 1354), (c-10, 1361.6), (c-3, 1360), (c, 1356), (c+3, 1360), (c+10, 1361.6), (c+6, 1354), (c+6.4, 1344), (c+5, 1332)], 5)).buffer(0), 4.6, 4, .5, .5); k.groef([(c, 1334), (c, 1357)], 2.4, 3)
        for x in (-10, 0, 10): k.bol(c+x, 1322+abs(x)*.1, 6.6, 8, 6)
        [k.bol(c+x, y, 4.2, 3.8, 6) for x, y in ((-12, 1309), (-5, 1311), (1, 1312), (7, 1310), (12, 1308), (-8, 1304.6), (0, 1306), (8, 1304.4))]; [k.bol(c+s*x, y, w, w, 5) for s in (-1, 1) for x, y, w in ((17.6, 1310, 5), (19, 1318, 4.4))]
    O(P, 1302, 1363, stam, 4, .55, 50); boog_ = lambda k, s: (k.streng(vloei([(c+s*25, 1362), (c+s*20, 1342), (c+s*12, 1326), (c+s*2, 1320)], 6), 7, 5.4, .4, 8), blaadje(k, vloei([(c+s*20, 1361), (c+s*13, 1346), (c+s*4, 1330)], 5), 9, 3.4), k.bol(c+s*13, 1320, 6, 5.4, 5.4))
    O(P, 1312, 1363, lambda k: ([boog_(k, s) for s in (-1, 1)], k.bol(c, 1319, 9, 5.4, 6.4), k.vorm(Polygon(vloei([(c-13, 1361), (c-9, 1340), (c, 1328), (c+9, 1340), (c+13, 1361)], 5)).buffer(0), 3, 5, .4), k.groef([(c, 1332), (c, 1360)], 1.8, 2)), 4, .55, 50, 45)
    D([(81, 1365.4), (81, 1371.6)]); om_54(g, c, u, [7.5*i for i in range(48)], lambda h: plaatje(h, (c-3.6, 1366.6, c+3.6, 1370.6), 1.6, u+80.8, N))
    # Lauwerkrans met linten, en de drie bladvoeten met waaiers ertussen.
    P = [(82, 1371.6), ('t', 1372, 1400, 92)]; D(P)
    def lauwer(k):
        W = k.W
        for y, o in ((1375.4, 0), (1396.8, 0), (1382.4, .5), (1390, .5), (1386, 0)): [blaadje(k, vloei([(c+(x+o)*W-W*.75, y+(1386-y)*.12), (c+(x+o)*W, y), (c+(x+o)*W+W*.72, y+(1386-y)*.1)], 4), 8.6, 5, .5, 1.1) for x in (-2, -1, 0, 1, 2)]
    O(P, 1372.8, 1399.4, lauwer, 14, .5, 92, naad=1); O(P, 1372.6, 1399.6, lambda k: [k.streng(vloei([(c+x-3, 1373), (c+x+2, 1386), (c+x+7, 1399)], 4), 4.4, 6, 1.4) for x in (-7.6, -3.8, 0, 3.8, 7.6)], 6, .5, 92, 30)
    P = [(92, 1399.6), [(92, 1399.6), (108, 1403), (120, 1412), (125, 1424)], (121, 1428)]; D(P)
    # De schelp tussen de voeten, met een blad aan elke kant, en de voeten: een groot acanthusblad dat over de knie naar de grond buigt.
    S_ = [(94, 1400), [(94, 1400), (112, 1404), (128, 1414), (136, 1430), (138, 1452), (134, 1481)]]
    rand = [(x, 1438+40*math.sqrt(max(0, 1-(x/54)**2))+2*abs(math.sin(math.pi*x/11))) for x in (53.6*i/40 for i in range(41))]; O(S_, 1400.6, 1481.6, lambda k: ribben(k, c, SPIEGEL_54(c, [*rand, *vloei([(54, 1436), (43, 1420), (24, 1407), (9, 1401)], 5)[1:]]), [(1400, 5), (1482, 96)], 20, 6, 2, (1402, 1479)), 3, .6, 130, dik=9)
    O([(98, 1400), [(98, 1400), (118, 1404), (130, 1416), (134, 1432), (134, 1450)]], 1400.4, 1448, lambda k: akant(k, c, 1400, 1446, 62, 3, 5, 0, lambda t: 20+10*math.sin(math.pi*t)), 6, .6, 130, 30, dik=7)
    F = [(94, 1399.8), [(94, 1399.8), (118, 1403), (138, 1415), (147, 1436), (146, 1456), (136, 1476), (126, 1489)]]
    def voet(k):
        akant(k, c, 1400, 1488.6, 118, 4, 7, 0, lambda t: 30+30*math.sin(math.pi*min(1, t*1.2))-22*max(0, t-.6), 6, 0); [k.streng(vloei([(c+j*.8, 1401), (c+j*1.1, 1440), (c+j*.8, 1488)], 5), 2.6, 9, 1, 1.8) for j in (-9, -4.6, 4.6, 9)]; k.streng([(c, 1401), (c, 1488.6)], 4, 10, 1, 3)
    O(F, 1400.4, 1489, voet, 3, .6, 130, 60, dik=9, effen=2)


# ---- Figuur 10: bronzen kandelaber, half getekend tot op de as ----
def fig_10(g):
    c, u = 404.4, 0; L = -1; D = lambda P, **k: draai_54(g, c, u, P, BRONS, L, **k); O = lambda P, y0, y1, maak, n, cel=.5, R=None, draai=0, **k: omkleed(g, c, u, P, y0, y1, maak, n, cel, R, draai, L, BRONS, **k); E = lambda P, y0, y1, n, top=2., **k: eikrans(g, c, u, P, y0, y1, n, top, L, BRONS, **k)
    D([(89.6, 939.4), (90.4, 940), (90.4, 942.4)]); parelkrans(g, c, u, 941, 90, 80, 2, BRONS, L); P = [(89, 942.4), [(89, 942.4), (94, 945), (97.6, 949), (97.8, 954.6)]]; D(P); E(P, 942.8, 954.2, 48, 2, cel=.45)
    P = [(67, 954.6), [(67, 954.6), (59, 959), (55.4, 965), (56.6, 971), (60, 975.4)]]; D(P)
    def bloei(k):
        k.streng([(c, 974), (c, 960)], 1.6, 2, .3); [k.blad(vloei([(c, 962+q), (c+s*3, 959+q*.6), (c+s*w, 958+q)], 4), 3.4, 2.4, .4, .5) for s in (-1, 1) for q, w in ((0, 4.6), (4, 5.4))]; k.blad([(c, 963), (c, 956.6)], 4, 2.6, .4, .5)
        for s in (-1, 1): k.streng([(c+s*abs(x-c), y) for x, y in vloei([(c, 973), (c+6, 971), (c+10, 966), (c+9, 962), (c+6.4, 962.6), (c+7, 965.4)], 5)], 1.3, 1.8, .3, .8)
    O(P, 955.4, 975, bloei, 12, .4, 57)
    P = [(63, 975.4), [(63, 975.4), (64, 981), (61.6, 988), (53, 994.6), (41, 998.8), (25, 1000.8)]]; D(P); O(P, 976, 1000.4, lambda k: [k.blad(vloei([(c+x, 1000.4), (c+x*1.04, 988), (c+x, y)], 5), b, h, .4, .9, .5) for x, y, b, h in ((-8, 981, 8, 1.7), (8, 981, 8, 1.7), (0, 976.6, 13, 2.8))], 12, .45, 62)
    P = [('t', 1001, 1007.6, 28)]; D(P); parelkrans(g, c, u, 1004.3, 25.6, 20, 5.8, BRONS, L); D([(29.4, 1008.4), (29.4, 1010.4), (22.4, 1012)]); D([(22.4, 1010.4), [(22.4, 1010.4), (20.8, 1016), (23.6, 1021.6), (32, 1026.4), (49, 1030)], (49.6, 1031.6)])
    P = [(50, 1031.6), [(50, 1031.6), (57, 1034.4), (61, 1038.6), (61, 1043.4)]]; D(P); E(P, 1032, 1043, 26, 2.2, cel=.45); D([(32, 1043.4), [(32, 1043.4), (24, 1048), (19.4, 1055), (22, 1061)], (23.6, 1061.4), (23.6, 1063.4)])
    P = [('t', 1063.4, 1072.4, 27.6)]; D(P); E(P, 1064, 1072, 20, 1.8, cel=.4, R=27); D([(23, 1072.4), (23, 1074), [(23, 1074), (21.4, 1076), (20.8, 1078)]])
    schacht_(g, c, 1111.5, 1077.6, 21.4, 20.8, u, 14, .13, .2, None, 1079.4, L, 0, BRONS); schacht_(g, c, 1165.6, 1119.4, 26.6, 25.4, u, 14, .13, .2, 1163, None, L, 0, BRONS)
    D([(27, 1165.6), (30, 1166), (30, 1170), (27.6, 1170.4), (27.6, 1172.6)]); P = [(25, 1172.6), [(25, 1172.6), (28.6, 1178), (34, 1187), (41, 1193.6), (48, 1196.6)]]; D(P)
    O(P, 1173.4, 1196.4, lambda k: (k.streng(vloei([(c-k.W*.94, 1196), (c-k.W*.8, 1182), (c-k.W*.4, 1175.4), (c, 1174.4), (c+k.W*.4, 1175.4), (c+k.W*.8, 1182), (c+k.W*.94, 1196)], 5), 2, 2, .4), k.streng([(c, 1195.6), (c, 1178)], 1.6, 2.2, .3, .8), [k.blad(vloei([(c, 1195-i*3), (c+s*3.4, 1190-i*3), (c+s*(8-i*1.6), 1187-i*2.8)], 4), 3.6, 2.4, .3, .6) for s in (-1, 1) for i in range(4)]), 8, .45, 34)
    D([(54, 1196.6), (54, 1199), [(54, 1199), (52.6, 1202), (47.6, 1204.4)], (47, 1207)]); P = [(47, 1207), [(47, 1207), (52, 1209), (55.6, 1213), (54.6, 1217), (48, 1218.8)]]; D(P); E(P, 1207.4, 1218.4, 22, 2.2, cel=.45, R=54)
    P = [(48, 1218.8), [(48, 1218.8), (39, 1222), (35.6, 1230), (35, 1240), (38.6, 1251), (49, 1259), (66, 1263.6), (86, 1265.4)], (87.6, 1266)]; D(P)
    def golf(k):
        W = k.W
        for i in (-1, 0, 1, 2): x = c+2*W*i; k.streng(vloei([(x-2*W-3, 1250), (x-2*W+4, 1250.4), (x-W-2, 1249.4), (x-7.4, 1244), (x-7.2, 1241)], 5)+rol_(x, 1241.6, 7.2, 1, 175, 1.35, .22), 2.6, 3, .1, 1.7); k.bol(x, 1241.6, 2, 2, 3.4); k.blad(vloei([(x+W*.7, 1248), (x+W, 1242), (x+W*.92, 1235)], 4), 4, 2.2, .1, .5)
    O(P, 1233.4, 1251.4, golf, 12, .4, 36, naad=1); D([(90, 1266), (91.6, 1267), (91.6, 1272.4), (90, 1273.4)]); parelkrans(g, c, u, 1269.7, 91, 44, 4.4, BRONS, L, lang=1.8)
    P = [(91, 1273.4), [(91, 1273.4), (102, 1277), (110.6, 1282), (115.6, 1288), (115.6, 1292)]]; D(P); E(P, 1273.8, 1291.6, 32, 2.8, cel=.55)
    D([(100, 1292), (100, 1305), (94, 1308.6), (60, 1308.6)])
    # De band tussen de poten: rolwerk met een afhangende lob; dan de leeuwenpoten op hun blokken.
    def krans(k):
        for s in (-1, 1): M_ = lambda q: [(c+s*(x-c), y) for x, y in q]; k.streng(M_(vloei([(c+2, 1311), (c+16, 1310), (c+30, 1306), (c+40, 1300)], 5)+rol_(c+38, 1302, 5.4, -1, 60, 1.1, .26)), 3.6, 4, .5, 2.4); k.streng(M_(vloei([(c+30, 1306), (c+20, 1302), (c+15, 1297)], 5)+rol_(c+12, 1300, 4.6, -1, 60, 1.1, .26)), 3, 3.6, .5, 2)
        k.vorm(Polygon(vloei([(c-24, 1310), (c-14, 1318), (c, 1321), (c+14, 1318), (c+24, 1310), (c+14, 1296), (c-14, 1296)], 5)).buffer(0), 2.4, 4, .6, .6)
    O([(104, 1292), (104, 1322)], 1292.4, 1321.6, krans, 3, .5, 104, 60, dik=5)
    def been(k):
        k.vorm(Polygon(vloei([(62, 1292), (90, 1292), (112, 1292), (111, 1302), (104, 1312), (90, 1317), (85.6, 1323), (88, 1330), (100, 1334), (100, 1347), (84, 1347), (72, 1341), (62, 1327), (57.6, 1314), (60, 1303), (62, 1292)], 5)).buffer(0), 11, 11, .6, .6)
        k.bol(97, 1301, 18, 12, 15); vloeiend_54(k, 5); klauw(k, 82, 1347.6, 35, 21, 16.4); k.groef(vloei([(66, 1316), (76, 1329), (80, 1343)], 4), 3, 4); [k.blad(vloei([(100-i*8, 1292.6), (99-i*8.4, 1301), (92-i*7, 1309+i*.6)], 5), 9, 15.4-i, .8, 1.6) for i in range(5)]
        [k.groef(vloei([(108-i*7, 1303+i*1.4), (103-i*7, 1310+i*1.2)], 4), 1.6, 2.4) for i in range(5)]
    plastiek(g, c, u, (0, 240), (52, 1291.4, 121, 1348), been, .55, BRONS, rek=1.155, rond_=7)
    blok_ = lambda h: (h.b.d.append([BRONS, 2, h.H-1349.6, h.H-1347, [round(v, 2) for x, d in ((-17, 135), (17, 135), (17, 93.6), (-17, 93.6)) for v in (c+x, -u-d)]]), h.b.d.append([BRONS, 2, h.H-1355, h.H-1349.6, [round(v, 2) for x, d in ((-18, 137), (18, 137), (18, 92.4), (-18, 92.4)) for v in (c+x, -u-d)]]), h.b.d.append([BRONS, 2, h.H-1364.8, h.H-1355, [round(v, 2) for x, d in ((-20.4, 137.4), (20.4, 137.4), (20.4, 89.6), (-20.4, 89.6)) for v in (c+x, -u-d)]]))
    om_54(g, c, u, (0, 240), blok_)
    for y0, y1, a, b in ((1347, 1349.6, 93, 110), (1349.6, 1355, 92, 111.6), (1355, 1364.8, 89.6, 114)):
        for v0, v1 in ((180, 232), (248, 352)): W = [math.radians(v0+(v1-v0)*i/20) for i in range(21)]; v = [(c+b*math.sin(q), -u-b*math.cos(q)) for q in W]+[(c+a*math.sin(q), -u-a*math.cos(q)) for q in W[::-1]]; g.zet(BRONS, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(w, 2) for e in v for w in e])


# ---- Figuur 12: bronzen kandelaber op drie leeuwinnen ----
def fig_12(g):
    c, u = 871.6, 0; D = lambda P, **k: draai_54(g, c, u, P, BRONS, **k); O = lambda P, y0, y1, maak, n, cel=.4, R=None, draai=0, **k: omkleed(g, c, u, P, y0, y1, maak, n, cel, R, draai, 0, BRONS, **k); E = lambda P, y0, y1, n, top=1.6, **k: eikrans(g, c, u, P, y0, y1, n, top, 0, BRONS, **k)
    D([(64, 943.4), (65, 944), (65, 946)]); parelkrans(g, c, u, 945, 64.6, 72, 1.8, BRONS); P = [(63.6, 946), [(63.6, 946), (68, 948), (72, 951.4), (73, 956)]]; D(P); E(P, 946.4, 955.6, 46, 1.6, cel=.4)
    P = [(56, 956), [(53, 958), (49, 960), (43, 964), (39, 968)]]; D(P); E(P, 958.4, 967.4, 34, 1.4, cel=.4, R=48, om=1); P = [('t', 968, 975.4, 42)]; D(P); E(P, 968.6, 975, 36, 1.4, cel=.4, R=41)
    D([(36, 975.4), [(36, 975.4), (30.4, 978), (28.4, 983)], (28.4, 984.4), ('t', 984.4, 986.6, 29.8), (28, 987), (28, 991), ('t', 991, 993.2, 29.8), (27.6, 993.4), (27.6, 1000), ('t', 1000, 1002.4, 29.8)]); om_54(g, c, u, [12*i for i in range(30)], lambda h: plaatje(h, (c-1.7, 993.8, c+1.7, 999.8), 1.2, u+28, BRONS))
    P = [(27.6, 1002.4), (27.6, 1024), [(27.6, 1024), (26.6, 1032), (23, 1037), (18, 1039.6)]]; D(P)
    def pluim(k):
        for s in (-1, 1): k.streng(vloei([(c+s*2, 1038), (c+s*8, 1033), (c+s*9.6, 1020), (c+s*8, 1007), (c+s*2, 1003.4)], 5), 1.3, 1.5, .3)
        k.streng([(c, 1037), (c, 1006)], 1.5, 2.2, .3, .8); [k.blad(vloei([(c, 1036-i*7), (c+s*4, 1030.6-i*7), (c+s*7, 1032-i*7)], 4), 3.6, 2.4, .3, .6) for s in (-1, 1) for i in range(4)]; k.blad([(c, 1010), (c, 1004)], 4, 2.4, .3, .5)
    O(P, 1003, 1038.6, pluim, 8, .38, 27.6); D([(19, 1039.4), (19, 1041.2), [(16, 1041.2), (11.6, 1045), (9.6, 1050)], (9.2, 1061.4), ('t', 1061.4, 1064, 10.6), (10, 1064.2), ('t', 1064.4, 1067.4, 10.6)])
    schacht_(g, c, 1164, 1067.4, 10.4, 9.2, u, 14, .1, .24, None, 1068.6, 0, 0, BRONS); schacht_(g, c, 1324, 1181, 12.6, 10.8, u, 14, .1, .24, 1322.4, None, 0, 0, BRONS)
    P = [('t', 1323.4, 1330.4, 24)]; D(P); E(P, 1323.8, 1330.2, 18, 1.4, cel=.4, R=23); D([(18, 1330.4), (18.6, 1331.4), (18.6, 1346), (17, 1347), ('t', 1347, 1351.4, 16), (14.4, 1351.6), ('t', 1351.8, 1356.6, 16.4), (17, 1357.6)]); om_54(g, c, u, [20*i for i in range(18)], lambda h: h.vlak(u_vorm(c, 1344.4, 1333, 4.4), u+19.2, 2, BRONS))
    P = [[(18, 1357.6), (27, 1360), (31, 1364.6), (30.6, 1368.6), (27, 1371.4)]]; D(P); E(P, 1358.4, 1366.4, 24, 1., cel=.4, R=29); D([(21, 1371.4), (21.4, 1376), (24, 1377)])
    P = [(23, 1377), (23.6, 1383), (26, 1402), (30.6, 1420), (22, 1428), (18, 1466)]; D(P)
    O(P, 1378.4, 1416, lambda k: (k.vorm(u_vorm(c, 1415, 1379, 12.4), 2.6, 2.4, .4, .4), k.vorm(u_vorm(c, 1416, 1383, 6.6), -99), [setattr(k, 'h', np.where(k.masker(u_vorm(c, 1415.6, 1382.6, 7)) > 0, .5, k.h))], k.streng([(c, 1414), (c, 1385)], 1.6, 2.4, .5, 1)), 6, .4, 25, hoeken=[a+b for a in (60, 180, 300) for b in (-19, 19)])
    O(P, 1378, 1412, lambda k: (k.blad([(c, 1390), (c, 1379)], 5, 2.6, .4, .6), [k.streng([(c+s*(x-c), y) for x, y in vloei([(c, 1411), (c+3, 1402), (c+6.4, 1394), (c+5, 1389), (c+2.6, 1391)], 5)], 1.5, 2, .3, .9) for s in (-1, 1)], [k.blad(vloei([(c, 1408), (c+s*2.6, 1403), (c+s*6, 1401)], 4), 3, 2, .3, .5) for s in (-1, 1)]), 3, .4, 25)
    # Schild van palmbladen, drie maal tussen de poten.
    def schild(k):
        for i in range(20): a = 2*math.pi*(i+.5*0)/20; R, q = (1, 1.2); X, Y = 27.4*math.sin(a), -33*math.cos(a); blaadje(k, [(c+X*.28, 1436+Y*.28), (c+X, 1436+Y)], 9.4, 4.4, .6, 1.6, .7)
        k.vorm(Point(c, 1437).buffer(9.4), 4, 3, .6, .6); k.vorm(Polygon(vloei([(c-7, 1429), (c, 1424), (c+7, 1429), (c+6, 1441), (c, 1456), (c-6, 1441), (c-7, 1429)], 5)).buffer(0), 6.4, 4, 1, 1); k.bol(c, 1433, 4.4, 6.4, 9); k.bol(c, 1459, 3, 3, 6)
    om_54(g, c, u, (0, 120, 240), lambda h: (h.vlak(schaal(Point(c, 1436).buffer(1, quad_segs=14), 25, 30.6), u+27, 12, BRONS), klei_b(h, (c-30, 1401, c+30, 1471), u+26.9, schild, .45)))
    D([(18.4, 1464), [(18.4, 1464), (19.4, 1470), (18.4, 1476), (15.6, 1479)], ('t', 1479, 1483, 18), [(16.4, 1483), (18, 1487), (24, 1490.6)], (24, 1492)])
    def dier(k):
        lijf = vloei([(24, 1418), (43, 1420), (57, 1418), (67, 1413), (73.6, 1405), (71, 1397), (64, 1393), (66, 1387.4), (73, 1384.6), (82, 1388.4), (89, 1397.4), (99, 1396.4), (109, 1398.4), (118, 1402.6), (125, 1409), (128.4, 1417), (128, 1421), (131.6, 1427), (129.6, 1433), (125, 1438), (118, 1441.6), (111, 1449), (104, 1455), (97, 1449), (92, 1442), (96, 1435), (99, 1429.6), (91, 1430), (80, 1436.4), (70, 1442), (56, 1447.4), (43, 1450), (24, 1449)], 4)
        k.vorm(Polygon(lijf).buffer(0), 9, 10, .8, .8); k.bol(110, 1417, 19, 20, 14.6); k.bol(121, 1427.6, 12, 11, 12.4); k.bol(118, 1436, 8.6, 6.4, 11); vloeiend_54(k, 4); k.bol(125, 1423, 6, 4, 13); k.bol(118, 1411.6, 7, 3, 14.6)
        k.groef(vloei([(131, 1431), (124, 1433.4), (117, 1431.4)], 4), 1.8, 3); k.bult(119.6, 1416.4, 3.4, 2, -2.6); k.bol(119.4, 1416.6, 1.6, 1.4, 14); k.bol(97.6, 1410, 6, 6.6, 16.4); k.bult(98, 1410, 3.4, 3.8, -5); k.bol(98, 1410, 1.4, 1.6, 14); [k.groef([(122+i*2, 1428+i), (126+i*1.6, 1429+i)], .9, .8) for i in range(3)]
        k.streng(vloei([(28, 1442), (45, 1442), (60, 1437), (74, 1428), (85, 1419), (91, 1410)], 5), 9, 11, 1.4, 6); [k.streng(vloei([(30+i*5.4, 1421-max(0, i-4)*2.2), (28+i*6.3, 1429-max(0, i-4)*2.6), (31+i*6.4, 1437-max(0, i-3)*2.4)], 4), 4.6, 11.4, 2, 3) for i in range(8)]
        [k.groef([(74+i*2, 1403-i*3.4), (81+i*2, 1404-i*3.4)], 1.4, 2) for i in range(5)]
        k.vorm(Polygon(vloei([(112, 1444), (113, 1452), (111, 1458), (124, 1462), (124, 1476), (110, 1473), (98, 1465), (91, 1456), (87.6, 1447), (92, 1440), (104, 1438)], 4)).buffer(0), 7.4, 7, .8, .8); klauw(k, 117, 1476.8, 46, 20, 11.6)
        k.vorm(Polygon(vloei([(30, 1449), (56, 1447), (72, 1441), (88, 1451), (92, 1459), (84, 1463), (72, 1461), (62, 1465), (50, 1461), (38, 1462), (28, 1456)], 4)).buffer(0), 3, 3, .6, .6); [veer(k, vloei([(80-i*6, 1445+i*.4), (78-i*7, 1453+i*.4), (74-i*7.4, 1462-i*.3)], 4), 7, 3, 5) for i in range(7)]
    plastiek(g, c, u, (60, 180, 300), (22, 1383, 165, 1478), dier, .5, BRONS, rek=1.155, rond_=6)
    for a in (60, 180, 300): t = math.radians(a); draai_54(g, c+166*math.sin(t), u+166*math.cos(t), [(21, 1476.4), ('t', 1476.4, 1480, 23), (20, 1480.4), ('t', 1480.6, 1484, 23.4), [(22, 1484), (24, 1488), (28, 1491)], (28, 1492)], BRONS)


# ---- Figuur 8: trapkandelaar van gesmeed ijzer met vijf ballons, op een stenen voetstuk ----
def bol_54(r, y, n=26): return [(r*math.sin(math.pi*i/n), y-r*math.cos(math.pi*i/n)) for i in range(n+1)]


def fig_8(g):
    c = 872.6; D = lambda P, q=g, x=c, mat=STAAL: draai_54(q, x, 0, P, mat); KR = (0, 90, 180, 270)
    def lamp(h, x, y): D(bol_54(15.3, y), h, x, GLAS); D([(.4, y-26.4), (3, y-25.4), (8, y-23.4), (8, y-22.8), (3.4, y-22.6), (3.4, y-19.6), (4, y-19.4), (4, y-18.4), (3.4, y-18.2), (3.4, y-14.7)], h, x); D([(6.4, y+13.8), (4, y+16.4), (1.8, y+19), (1.6, y+21), ('t', y+21, y+24.4, 3.4), (1.6, y+24.6), (1.6, y+26)], h, x)
    lamp(g, c, 607.4); D([(1.6, 633), (1.6, 671)]); plaatje(g, (c-6.5, 670.8, c+6.5, 678.6), 13, 0); D([(1.8, 640), (1.8, 641)])
    def arm(h):
        plaatje(h, (c+6.4, 672.2, c+78, 675.4), 3.2, 0); D(bol_54(2.2, 673.8, 12), h, c+79); lamp(h, c+59.6, 645.8); plaatje(h, (c+55.8, 670.6, c+63.4, 676.6), 7.6, 0); D([(3, 676.4), (2.6, 678), (1, 681.6), (.2, 683)], h, c+59.6); plaatje(h, (c+27, 670.8, c+31, 677), 5, 0)
        for P in ([(1.6, 657), (4.3, 661.4), (12.8, 668.4), (22, 671.2), (30, 671.4), (38.6, 667.4), (43.4, 660.6), (41.6, 655), (36.4, 653), (31.4, 656.6), (32, 662), (36.4, 662.6), (37.4, 659)], [(2.2, 697), (3.4, 692), (12.8, 679.6), (22, 676.4), (31, 676.6), (40, 678.8), (44.4, 685), (42, 692), (35.4, 694.2), (29.4, 690.4), (30, 684.6), (35.4, 683.8), (36.6, 687.6)], [(1.6, 662), (2.4, 652), (4.4, 643), (9.4, 640.2), (13.4, 644), (11.6, 649.6), (7, 649.6), (6.6, 645.8), (9, 645.2)], [(1.8, 703), (3, 711), (6.4, 717.4), (12, 718.8), (16.4, 714), (15, 708.4), (10, 707), (7, 710.4), (9.4, 713.4)]):
            strip(h, vloei([(c+x, y) for x, y in P], 5), 2.3, 3.4, 0, eind=.9)
    om_54(g, c, 0, KR, arm)
    D([(3, 678.4), (3.2, 686), (2.6, 693), (4.4, 695), (3, 699), (2.6, 717.2), (6.8, 717.6), (6.8, 721), (2.8, 721.6), (2.8, 723.4), (5, 724.4), [(5, 724.4), (7.4, 725.6), (8, 728.6)], (13.6, 730.2), (13.6, 732.8), (10, 733.6), [(10, 733.6), (7.4, 737), (5.4, 742), (5, 746.6)], ('t', 746.6, 750.6, 7.2), (5.4, 751), (5.4, 752.4)])
    plastiek(g, c, 0, KR, (1, 690, 18, 706), lambda k: (k.blad(vloei([(2.4, 705), (4, 698), (9, 693.8), (14.6, 697.6)], 5), 4, 2.4, .6, .6), k.blad(vloei([(2.6, 701), (4, 695), (6, 691.4)], 4), 3, 1.8, .5, .5)), .3, STAAL); om_54(g, c, 0, (45, 135, 225, 315), lambda h: (bol(h, c, 735.6, 2.8, 2.8, hoog=2.6, uit=8.6, mat=STAAL), [bloemblad(h, c, 746, 11, 5, 0, 1.4, 5, .5, STAAL)]))
    schacht_(g, c, 823.4, 752, 6.3, 5.4, 0, 10, .14, .3, None, 753.6, 0, 0, STAAL); P = [(6.4, 823), (7.4, 829), (9.2, 841), (9.4, 848), (7.4, 854), (6, 856.4)]; D(P); omkleed(g, c, 0, P, 824, 856, lambda k: akant(k, c, 856, 825, 9.6, 3, 1.7, 0, tanden=3), 5, .3, 8.6, 0, 0, STAAL)
    om_54(g, c, 0, [72*i for i in range(5)], lambda h: bol(h, c, 825.4, 3, 1.8, hoog=3.2, uit=7, mat=STAAL)); D([('t', 856.4, 859.6, 7.2), (3.6, 860), (3.4, 862), (6, 864.4), (11.8, 865.4), (11.8, 868), (9, 869.4), (6.4, 872), (4.4, 880), (2, 885), (.4, 886)])
    om_54(g, c, 0, KR, lambda h: (h.vlak(u_vorm(c, 869.4, 885, 10), 6.6, 4, STAAL), bol(h, c, 876.4, 3.6, 5, 6.4, hoog=2.4, uit=6.4, mat=STAAL)))
    def been(k):
        k.vorm(Polygon(vloei([(4, 869), (10, 868.6), (17, 871), (22, 876.4), (25.6, 878.6), (24.4, 882), (20.6, 882.6), (20, 888), (22, 896), (14, 896), (14.6, 889.4), (13, 884), (8.6, 880), (4, 878)], 5)).buffer(0), 4, 3.4, .5, .5); klauw(k, 14.4, 896, 20.4, 8.4, 5); [k.blad(vloei([(7+i*3, 870+i*1.4), (11+i*2.6, 874+i*2), (14+i*2, 880+i*1.6)], 4), 4, 5, .8, 1) for i in range(4)]; k.bol(24.6, 880, 2.6, 2.4, 4.4)
    plastiek(g, c, 0, (45, 135, 225, 315), (3, 867, 36, 896.6), been, .3, STAAL, rek=1.414, rond_=2.6)
    vierkant_(g, c, 0, [(34.6, 896.2), (34.6, 899.4)]); vierkant_(g, c, 0, [(42.6, 899.4), (42.6, 908.8), [(41, 909), (39.4, 913), (35.4, 915)], (35.4, 916.6)]); vierkant_(g, c, 0, [(34.6, 916.6), (34.6, 929), (36, 929.2), (36, 931.2), (34.6, 931.4), (34.6, 937)])


# ---- Lantaarns: veelhoekige kappen met hellende ruiten ----
def zijde_54(g, c, u, hoeken, D, y0, k, doe):
    """Teken een vlak paneel en zet het onder elke hoek om de as: op hoogte y0 op afstand D, en k verder naar buiten per mm omhoog."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); q = k*(g.H-y0)-D
    for e in w.d:
        for h in hoeken: t = math.radians(h); p, s = math.cos(t), math.sin(t); g.b.d.append({'g': [los_kopie(e)], 'm': [round(v, 5) for v in (p, -s, s*k, c-p*c-s*q, s, p, -p*k, p*q-s*c-u, 0, 0, 1, 0)]})


def rib_54(g, c, hoeken, P, r=1.2, mat=STAAL):
    """Een ronde rib in het vlak door de as, P = [(afstand tot de as, y), ...]."""
    om_54(g, c, 0, hoeken, lambda h: staaf_54(h, [(c+x, y) for x, y in P], r, r, mat))


def staaf_54(g, P, r0, r1=None, mat=STAAL, hoog=1.):
    """Een rondom ronde staaf in het gevelvlak."""
    w = Bouw(); w.X = 9e3; steel(Gevel(w, g.H), P, r0, r1, 0, hoog, mat); g.b.d += w.d; g.b.d.append({'g': [los_kopie(e) for e in w.d], 'm': [1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0]})


def dubbel_54(g, vak, maak, cel=.4, mat=STAAL, rond_=1.4): plastiek(g, 0, 0, (90,), vak, maak, cel, mat, rond_=rond_)


def roos_54(g, x, y, r, n=6, d=2.4, hart=.3, ring_=0):
    """Een tweezijdige bloem van n ronde blaadjes, met `ring_` in een kring."""
    def maak(k):
        for i in range(n): a = 2*math.pi*i/n; b = 2*r*math.sin(math.pi/n)*.94; k.bol(x+r*.68*math.sin(a), y-r*.68*math.cos(a), max(b*.5, r*.3), r*.34, d, a); k.groef([(x+r*.3*math.sin(a), y-r*.3*math.cos(a)), (x+r*.8*math.sin(a), y-r*.8*math.cos(a))], r*.1, d*.35)
        k.vorm(Point(x, y).buffer(r*.45), d*.7, 1, .4); k.bol(x, y, r*hart, r*hart, d*1.7); ring_ and k.streng([(x+r*1.12*math.cos(q), y+r*1.12*math.sin(q)) for q in (math.pi*i/18 for i in range(37))], ring_, d, .5)
    R = r*1.12+ring_; dubbel_54(g, (x-R-1, y-R-1, x+R+1, y+R+1), maak, .35 if r < 16 else .45)


# ---- Figuur 6: lantaarn van gesmeed ijzer op een stenen hekpijler ----
def fig_6(g):
    c = 226.6; D = lambda P, mat=STAAL: draai_54(g, c, 0, P, mat); KR = (0, 90, 180, 270); A8 = [22.5+45*i for i in range(8)]; k8 = 1/math.cos(math.pi/8)
    D([(.4, 553), (2, 553.6), (3.4, 555), (2.4, 557.4), (1.8, 559), [(1.8, 559), (3.4, 562), (5.2, 567), (4.4, 570.4), (2, 572)], (1.8, 574), [(3, 576), (4.6, 580), (3, 585)], (1.8, 588), ('t', 588, 593, 5.6), (2, 593.4), [(3, 594), (6, 597), (13.4, 599.4)], (13.6, 600.6), [(14, 602), (22, 606), (31, 613)], (31, 616)])
    om_54(g, c, 0, [60*i for i in range(6)], lambda h: dubbel_54(h, (c+1, 569, c+19, 585), lambda k: (blaadje(k, vloei([(c+2.4, 583), (c+6, 578), (c+11, 575), (c+17, 575.6)], 5), 6.4, 2.6, .5, .6), k.blad(vloei([(c+11, 575), (c+15, 573.4), (c+16.6, 571)], 4), 3, 2, .5, .4)), .32))
    kroon_ = [(41, 602.6), (37.6, 606), (35.4, 611), (34.4, 616)]; omkleed(g, c, 0, kroon_, 603, 615.8, lambda k: [k.blad([(c+x, 615.8), (c+x*1.1, y)], b, 1.4, .5, .5, .6) for x, y, b in ((-2.6, 607, 4), (2.6, 607, 4), (0, 603, 5.4))], 16, .4, 36, 0, 0, STAAL, dik=1.6)
    romp(g, c, 8, [(33.6, 614.6), (35.4, 615.6), (35.4, 618.6), (33.4, 619.4), (32, 621), (31, 622.4)], STAAL); romp(g, c, 8, [(29.4, 622.4), (18.6, 679)], GLAS, hol=.7); rib_54(g, c, A8, [(30*k8, 622), (18.9*k8, 679.4)], 1.3)
    romp(g, c, 8, [(20.6, 678.8), (20.6, 681), (18.6, 682), (16, 683)], STAAL)
    def houder(k):
        k.streng(vloei([(2, 716), (4, 709), (9, 702), (14, 697), (17, 690), (16, 684)], 5), 3.6, 2.6, .6, 3); k.streng(rol_(13, 691.4, 6, 1, 20, 1.4, .2), 2.2, 2.2, .5, 1.6); k.bol(13, 691.4, 1.8, 1.8, 2.6)
        for P, b in (([(16, 700), (20, 694), (26, 689), (31, 687), (35.4, 691)], 6), ([(20, 694), (24, 690), (30, 685.6)], 4.4), ([(8, 706), (14, 701.4), (20, 700.4), (22.6, 703)], 5)): blaadje(k, vloei(P, 5), b, 2.6, .5, .6)
    plastiek(g, c, 0, (45, 135, 225, 315, 0, 90, 180, 270), (1, 682, 37, 718), houder, .4, STAAL, rond_=1.4)
    D([(2.6, 683), (2.6, 700), (3.2, 715), (3.6, 717), (3, 721), (4.4, 724), ('t', 724.6, 729.6, 7), (3.6, 730), (5, 734), (6, 742), (6, 750), (7, 752), (7, 755), (4, 757.4), (2.6, 759), (2.6, 783), [(4, 785), (8, 791), (13, 801)], (13, 803.4)])
    om_54(g, c, 0, KR, lambda h: dubbel_54(h, (c+2, 713, c+19, 722.6), lambda k: blaadje(k, vloei([(c+3, 721), (c+7, 717), (c+12, 716), (c+17, 719)], 5), 4.6, 2.2, .5, .5), .32)); om_54(g, c, 0, [30+60*i for i in range(6)], lambda h: bloemblad(h, c, 803, 20, 7, 0, 2, 6.6, .4, STAAL))
    def trap(k):
        k.streng(vloei([(4, 752), (6, 743), (10, 736), (16, 730), (21, 724)], 5), 3, 2.6, .5, 3); k.streng(vloei([(16, 734.6), (19.4, 740)], 3)+rol_(12.6, 743, 6.8, 1, 20, 1.5, .18), 2.4, 2.4, .5, 1.6); k.bol(12.6, 743, 2, 2, 3); [blaadje(k, vloei(P, 5), b, 2.8, .5, .6) for P, b in (([(10, 737), (17, 731), (22.6, 722.4)], 6), ([(14, 733), (20, 731), (24, 733)], 4.6), ([(6, 742), (10, 736), (14, 732.6)], 5))]
        k.streng(vloei([(4, 800), (12, 802), (22, 801), (31, 795), (33.6, 787), (30, 779.6), (23, 776.4)], 5)+rol_(20, 788, 11.6, -1, 80, 1.7, .16), 3.2, 2.8, .5, 2); k.bol(20, 788, 3, 3, 3.4); k.streng(vloei([(26, 777), (19, 774), (14.6, 769)], 4)+rol_(9, 767, 5.8, -1, -10, 1.2, .2), 2.6, 2.6, .5, 1.6); k.streng(vloei([(2.6, 780), (5, 788), (9, 796), (14, 801.6)], 5), 2.4, 2.4, .5, 2.4)
        for P, b in (([(31, 783), (27, 773), (18, 768), (17, 760), (26, 754.6)], 7), ([(18, 768), (24, 762), (29, 757)], 5.4), ([(33, 793), (35, 785), (33.4, 777)], 5), ([(26, 801), (33, 798), (42, 794.6)], 5.6), ([(33, 798), (38, 797.6), (42.6, 800)], 4.4)): blaadje(k, vloei(P, 5), b, 3, .5, .7)
    plastiek(g, c, 0, KR, (1, 720, 44, 804), trap, .4, STAAL, rond_=1.4)
    vierkant_(g, c, 0, [(36, 803.4), (36, 811.4)]); vierkant_(g, c, 0, [(46.6, 811.4), (46.6, 813.8), (44.6, 814.4), (44.6, 821.6), [(43, 822), (41.4, 826), (38.6, 828.6)], (38.6, 831), (36.2, 831.4), (36.2, 847.6), (38.4, 847.8), (38.4, 855.6), (36.2, 855.8), (36.2, 868)])


# ---- Figuur 1: armblaker met een vierkante lantaarn, met een hoek naar voren ----
def fig_1(g):
    c = 221.7; D = lambda P, x=c, mat=STAAL: draai_54(g, x, 0, P, mat); S_ = lambda P, r0, r1=None: staaf_54(g, vloei(P, 6), r0, r1); KR = (0, 90, 180, 270); q2 = math.sqrt(2)
    # Muurstrip, staander en kruis.
    g.b.d.append([STAAL, 0, -7, 7, [60, g.H-572, 64, g.H-572, 64, g.H-208, 60, g.H-208]]); g.b.d.append([STAAL, 0, -4.4, 4.4, [64, g.H-569, 66, g.H-569, 66, g.H-211, 64, g.H-211]])
    b = 83.4; D([(.3, 214.6), [(.3, 214.6), (1.4, 219), (2, 223)], (1, 225), (2.4, 236), (3.4, 243), (4.6, 250), (4.6, 252), ('t', 252, 256, 6.4), ('t', 256, 270, 11.4), ('t', 270, 273.6, 7), ('t', 273.6, 278, 7.6), (4.2, 278.4), (4.2, 384.6), (7, 385), (7, 393.4), (4.2, 394)], b); om_54(g, b, 0, [60*i for i in range(6)], lambda h: dubbel_54(h, (b+2, 236, b+13, 251), lambda k: blaadje(k, vloei([(b+3, 249.4), (b+6, 244), (b+11, 238.4)], 4), 6, 2, .5, .5), .32))
    for y0, y1, x1 in ((254, 272, 74), (328.4, 335.6, 93), (385.4, 392.6, 79), (516.6, 523, 80)): g.b.d.append([STAAL, 0, -3, 3, [65.6, g.H-y1, x1, g.H-y1, x1, g.H-y0, 65.6, g.H-y0]])
    roos_54(g, 100.6, 331.8, 7.6, 8, 3.4); dubbel_54(g, (84, 311, 121, 353), lambda k: [(blaadje(k, [(100.6+7*math.sin(a+e), 331.8-7*math.cos(a+e)), (100.6+w*math.sin(a+e*1.3), 331.8-w*math.cos(a+e*1.3))], b_, 2.6, .6, .5)) for a in (0, math.pi/2, math.pi) for e, w, b_ in ((-.42, 15, 6), (.42, 15, 6), (0, 20, 7))], .36)
    # De grote boog naar de lantaarn, met een krul om een rozet.
    S_([(88, 392), (92, 408), (102, 429), (120, 450), (150, 461.6), (183, 460), (206.6, 446.6), (221, 424), (225, 401)], 3.7); S_([(89, 397), (98, 399.4), (112, 396), (130, 386.6), (153, 379.6), (176.4, 390), (186.8, 413), (178, 440), (152, 450.6), (127, 445), (111, 433), (101, 418)], 2.4); S_([(92, 394), (97, 397.6), (104, 395), (107, 388), (103.6, 380), (96.4, 380.4), (95, 387), (100, 389)], 1.7)
    roos_54(g, 150.4, 409, 24, 12, 3.4, .27, 2.4); om_z = [2*math.pi*i/12 for i in range(12)]; dubbel_54(g, (121, 380, 180, 439), lambda k: [k.blad([(150.4+23*math.sin(a+math.pi/12), 409-23*math.cos(a+math.pi/12)), (150.4+28.6*math.sin(a+math.pi/12), 409-28.6*math.cos(a+math.pi/12))], 6, 2.2, .5, .5) for a in om_z[::2]]+[k.blad([(150.4+7*math.sin(a+.26), 409-7*math.cos(a+.26)), (150.4+15*math.sin(a+.26), 409-15*math.cos(a+.26))], 5, 5, .5, .8) for a in om_z], .42)
    dubbel_54(g, (79, 379, 131, 449), lambda k: [blaadje(k, vloei(P, 5), w, 3.4, .6, .7) for P, w in (([(128, 387), (118, 392), (110, 384)], 7), ([(88, 398), (82, 414), (88, 430), (81, 447)], 9), ([(90, 400), (92, 418), (88, 434)], 6), ([(90, 402), (98, 414), (114, 421.6)], 7), ([(92, 408), (100, 420), (104, 426)], 6))], .42)
    for x, y, a in ((191.6, 458, 24), (190.4, 458.4, -24)): t = math.radians(a); staaf_54(g, [(x-9*math.sin(t), y-9*math.cos(t)), (x+9*math.sin(t), y+9*math.cos(t))], 2.2, hoog=2.6)
    S_([(196, 457), (204, 455), (213, 451)], 2.2, 1)
    # De onderste arm met een krul, een blad en een bloemetje.
    S_([(192, 459), (170, 467), (142, 476), (116, 485), (94, 497), (81, 512), (79, 526), (85, 540), (100, 551.4), (117, 549), (126.4, 534)], 3, 2.4); D(bol_54(3.4, 533, 14), 127); S_([(126, 534), (120, 525), (110, 523.4), (103, 530), (106, 538.6), (113, 537), (112.6, 531.6)], 2.2, 1.4)
    dubbel_54(g, (74, 495, 129, 551), lambda k: ([blaadje(k, vloei(P, 5), w, 3.2, .6, .7) for P, w in (([(126, 531), (118.6, 518), (122, 496.6)], 8), ([(80, 524), (82, 538), (77, 549)], 8))], [blaadje(k, [(111, 523), (106+9*math.sin(math.radians(a)), 517-9*math.cos(math.radians(a)))], 5, 2.6, .5, .6) for a in (-110, -75, -40, -5, 30)]), .4); draai_54(g, 83, 0, [(5.4, 516), ('t', 516, 524, 6.4)], STAAL)
    # De lantaarn: kroon, kap, fries met klavers, ruiten en onderstuk.
    D([(.3, 88), [(.3, 88), (2, 94), (2.4, 98), (1, 101)], (1.4, 106), (3, 108), (1.6, 111), (4, 112.4), [(14, 116.6), (13, 118.6), (6, 121)], (3.6, 124), (3.4, 129), ('t', 129, 134, 5), (3, 134.4), (3, 142), ('t', 142, 145, 6.4), (3.4, 145.4), (4, 151), [(6, 155), (9, 158)], (9.4, 160), (9, 162), [(9, 162), (14, 164), (18.4, 169), (19, 175)], (19, 176)]); om_54(g, c, 0, (45, 135, 225, 315), lambda h: dubbel_54(h, (c+1, 98, c+9, 111), lambda k: blaadje(k, vloei([(c+1.4, 110), (c+4, 106), (c+7.4, 101)], 4), 4, 1.8, .4, .4), .3))
    def tak_1(k):
        k.streng(vloei([(3, 142), (9, 134.4), (16, 133.6), (23, 137)], 5), 2.8, 2.4, .5, 2); k.streng(vloei([(6, 137), (12, 134.4)], 3)+rol_(16.4, 141.4, 7.4, 1, 110, 1.6, .16), 2.4, 2.4, .5, 1.6); [blaadje(k, vloei(P, 5), w, 2.6, .5, .6) for P, w in (([(14, 133), (26, 133), (34, 130), (39, 124.6)], 6), ([(24, 133), (30, 134), (36, 131)], 4.4), ([(20, 136), (26, 140), (30, 147)], 6), ([(24, 138), (30, 139), (33, 143)], 4.6))]; k.streng(vloei([(2.4, 144), (4.4, 150), (8.6, 154), (11, 151.6)], 4), 2, 2, .5, 1.4)
    plastiek(g, c, 0, KR, (1, 122, 41, 158), tak_1, .4, STAAL, rond_=1.3)
    romp(g, c, 4, [(18.4, 175), (18.4, 176), (48.6, 190.6), (49.6, 192), (48, 192.4)], STAAL, 45); romp(g, c, 4, [(49.4, 205.6), (49.6, 208.4), (48, 209.4)], STAAL, 45, hol=3); romp(g, c, 4, [(48.6, 192), (49.4, 194)], STAAL, 45, hol=2.4); rib_54(g, c, (90, 180, 270, 0), [(69.4, 191.6), (69.4, 209), (39.4, 334.6), (39, 347.6)], 1.9)
    def klaver(h):
        for x in (-36, -12, 12, 36): plaatje(h, unary_union([Point(c+x+5.4*math.cos(a), 199.8+3.4*math.sin(a)).buffer(3.7) for a in (.7, 2.44, -.7, -2.44)]).difference(unary_union([Point(c+x+5.8*math.cos(a), 199.8+3.8*math.sin(a)).buffer(2.3) for a in (.7, 2.44, -.7, -2.44)])), 1.6, 0); plaatje(h, unary_union([Point(c+x+v, 199.8).buffer(1.5) for v in (-11.4, 11.4)]), 1.4, 0)
        [plaatje(h, (c+x-.6, 193.4, c+x+.6, 206), 1.2, 0) for x in (-48, -24, 0, 24, 48)]
    zijde_54(g, c, 0, (45, 135, 225, 315), 48.6, 200, 0, lambda h: glad(h, lambda: klaver(h))); romp(g, c, 4, [(47.4, 209.4), (27, 334.6)], GLAS, 45, hol=.7); K_ = (47.8-27.4)/125.2
    def ruit_(h):
        b_ = lambda y: 48-(y-209.4)*K_
        for s in (-1, 1): strip(h, [(c+s*1, 211), (c+s*(b_(238)-1), 238)], 2.4, 2, .6); glad(h, lambda: ring(h, c+s*36, 217.4, 2.8, 5, 1.8, .6)); h.b.d += [e for e in stuk_54(h.H, lambda q: klei_b(q, (c+s*36-10, 232, c+s*36+10, 247), 1, lambda k: [blaadje(k, [(c+s*(b_(238)-3), 236.6), (c+s*(b_(238)-3)-s*8*math.sin(a), 238+8*math.cos(a))], 4.4, 1.8, .5, .4) for a in (-.3, .5, 1.3)], .36, STAAL))]
        klei_b(h, (c-8, 320, c+8, 334), .4, lambda k: [blaadje(k, [(c, 333.6), (c+9*math.sin(a), 333.6-12*math.cos(a))], 5, 1.8, .5, .4) for a in (-.9, .9, 0)], .36, STAAL)
    zijde_54(g, c, 0, (45, 135, 225, 315), 27.6, 334.6, K_, ruit_)
    romp(g, c, 4, [(28.6, 334.2), (28.8, 337), (27, 337.4)], STAAL, 45, hol=2.6); romp(g, c, 4, [(27, 345), (28.8, 345.4), (28.6, 348)], STAAL, 45); zijde_54(g, c, 0, (45, 135, 225, 315), 26.4, 341, 0, lambda h: [glad(h, lambda: ring(h, c+x, 341.2, 2.2, 4, 1.6, 0)) for x in (-22, -14.6, -7.3, 0, 7.3, 14.6, 22)])
    om_54(g, c, 0, KR, lambda h: dubbel_54(h, (c+58, 168, c+90, 212), lambda k: [blaadje(k, vloei([(c+a, b) for a, b in P], 5), w, 3, .6, .7) for P, w in (([(68.6, 210), (69, 196), (74, 184), (80, 174), (88.4, 170)], 7), ([(70, 192), (66, 184), (67, 175)], 6), ([(72, 188), (79, 184), (82, 179)], 5.4), ([(69.4, 208), (73, 204), (72, 198)], 4.6))], .42)); om_54(g, c, 0, KR, lambda h: dubbel_54(h, (c+52, 231, c+74, 247), lambda k: [blaadje(k, vloei([(c+a, b) for a, b in P], 4), 5, 2.6, .5, .5) for P in ([(62, 244), (67, 240), (72.4, 241)], [(62, 240), (66, 236), (70, 232.6)], [(61, 243), (58, 245), (54, 244)])], .36))
    def poot(k):
        k.streng(vloei([(3, 366), (8, 354), (20, 349.6), (32, 352), (37, 358)], 5), 2.8, 2.6, .5, 2.6); k.streng(vloei([(30, 351), (37, 356)], 3)+rol_(32.6, 364.4, 6.8, 1, 60, 1.4, .18), 2.4, 2.4, .5, 1.6); k.streng(vloei([(36, 357), (43, 357)], 3)+rol_(45.4, 351.4, 6.4, -1, -90, 1.4, .18), 2.4, 2.4, .5, 1.6); [blaadje(k, vloei(P, 4), w, 2.6, .5, .6) for P, w in (([(39, 358), (46, 361), (54, 362)], 5), ([(39, 358), (45, 364), (49, 372)], 6))]
        k.streng(vloei([(3, 361), (4.6, 370), (9, 376), (14, 374)], 4)+rol_(12, 369, 4.6, -1, -50, 1.2, .2), 2.2, 2.2, .5, 1.5)
    plastiek(g, c, 0, KR, (1, 343, 55, 379), poot, .4, STAAL, rond_=1.3)
    D([(3, 347), (3, 361), ('t', 361, 365, 7), (4, 365.4), (5, 374), (7, 377), [(7, 377), (15, 379.6), (17, 382)], (11, 383), (6, 386), (5, 393), ('t', 393, 397, 8), ('t', 397, 402, 9.7), (4, 402.4), (4, 404)]); D([(4, 396), (4, 404)], 225)


def stuk_54(H, doe):
    w = Bouw(); w.X = 9e3; doe(Gevel(w, H)); return w.d


# ---- Figuur 3: lantaarn aan een console van gesmeed ijzer ----
def fig_3(g):
    c = 801.4; D = lambda P, x=c, mat=STAAL: draai_54(g, x, 0, P, mat); S_ = lambda P, r0, r1=None: staaf_54(g, vloei(P, 6), r0, r1); B_ = lambda P, b, d=4: strip(g, vloei(P, 6), b, d, 0); KR = (0, 90, 180, 270); A8 = [22.5+45*i for i in range(8)]; V8 = [45*i for i in range(8)]; k8 = 1/math.cos(math.pi/8)
    L_ = lambda vak, *P: dubbel_54(g, vak, lambda k: [blaadje(k, vloei(q, 5), w, 3, .6, .7) for q, w in P], .42)
    plaatje(g, (1041, 85.6, 1045.6, 511), 14, 0); plaatje(g, (1045.6, 88, 1049.6, 508.6), 20, 0); plaatje(g, (777, 192, 1041, 202.8), 6, 0); plaatje(g, (777, 195, 1041, 199.8), 8, 0); plaatje(g, (1008, 184, 1016, 210), 10, 0)
    # Bovenop: een kruisbloem met twee rozetten en ranken naar weerszijden.
    x = 900; [B_([(x+s*5, 156), (x+s*14, 171), (x+s*32, 183), (x+s*58, 188), (x+s*(92 if s < 0 else 108), 190)], 3.4) for s in (-1, 1)]; D([(2.4, 100), (2.4, 145), ('t', 145, 148, 6), ('t', 148, 152, 8), (3, 152.4), (4, 160), (3, 172), (2, 184), (1, 191)], x); [roos_54(g, x+s*16.6, 131.8, 8.6, 6, 2.6, .3, 2) for s in (-1, 1)]
    L_((x-23, 81, x+23, 124), *[([(x, 112), (x+(X-x)*.5, 112+(Y-112)*.4), (X, Y)], w) for X, Y, w in ((x-20.6, 108, 8), (x+20.6, 108, 8), (x-16, 98.6, 7), (x+16, 98.6, 7), (x-13, 118, 7), (x+13, 118, 7), (x-6, 92, 7), (x+6, 92, 7), (x, 82, 9))]); L_((x-16, 160, x+16, 194), *[([(x+s*2, 161), (x+s*(5+i*2), 172), (x+s*(13-i*3), 184-i*1)], 7) for s in (-1, 1) for i in (0, 1)], ([(x, 164), (x, 190)], 6))
    # Kop van de balk: een bloem met bladkrullen; dan de hangstang.
    roos_54(g, 760.4, 195.8, 14.6, 8, 3, .3); plaatje(g, (770, 194, 780, 200), 4, 0); [S_([(788, 196+s*2), (784, 196+s*14), (790, 196+s*20), (796, 196+s*14), (791, 196+s*11)], 1.6) for s in (-1, 1)]; L_((755, 162, 794, 230), *[([(786, 196+s*3), (778, 196+s*16), (q, 196+s*r_)], w) for s in (-1, 1) for q, r_, w in ((758, 27, 9), (766, 31, 7), (776, 31, 6))])
    plaatje(g, (796, 182, 808, 213), 12, 0); D([(3.6, 182), (6.4, 181.4), (6.4, 183)]); D([(3.6, 213), (3.6, 222), ('t', 222, 226, 7), ('t', 226, 230.6, 10), (3.8, 231), (3.6, 243), ('t', 243, 246.6, 6.2), (3.6, 247), (3.6, 286.6), ('t', 286.6, 290.6, 6.8), (3.6, 291), (4, 299), (8, 300.6), ('t', 300.6, 305, 11.4), (7, 306), (5, 314), ('t', 316, 324, 9), (5, 326), (7, 331), ('t', 331, 336.6, 11.4), (9.6, 337), (9.6, 341)]); om_54(g, c, 0, V8, lambda h: h.b.d.append([STAAL, 0, -1.4, 1.4, [c+6, g.H-323.4, c+13, g.H-323.4, c+25, g.H-320, c+13, g.H-316.6, c+6, g.H-316.6]]))
    # Twee daken op elkaar, achtkantig, met opkrullende hoeken; ertussen een trommel met bloemen.
    romp(g, c, 8, [(9.6, 340), [(9.6, 341), (22, 348), (36, 355), (49, 359.6)], (49, 361.4), (42, 362.4)], STAAL); romp(g, c, 8, [(41, 362), (41, 404)], GLAS, hol=.8); rib_54(g, c, A8, [(41.6*k8, 362), (41.6*k8, 404.6)], 1.5); romp(g, c, 8, [(43, 361.8), (43, 364.4)], STAAL, hol=2.6); romp(g, c, 8, [(43.4, 402.6), (43.4, 405.6)], STAAL, hol=2.6)
    romp(g, c, 8, [(43.4, 405), [(43.4, 406), (52, 411), (62, 417), (71.6, 421.4)], (71.6, 423.4), (69, 424.8)], STAAL, hol=2)
    for r0, y0, r1, y1 in ((10.4, 341.4, 48, 359), (44, 406.2, 70.4, 420.8)): k_ = (r1-r0)/(y1-y0); om_54(g, c, 0, V8, lambda h: [staaf_54(h, [(c+(r0+(r1-r0)*q), y0+(y1-y0)*q-.6-1.6*math.sin(math.pi*q)*-1) for q in (i/8 for i in range(9))], 1.2)]); [om_54(g, c, 0, [a+w for a in V8], lambda h: staaf_54(h, [(c+(r0+(r1-r0)*q)/math.cos(math.radians(abs(w))), y0+(y1-y0)*q-.6+1.6*math.sin(math.pi*q)) for q in (i/8 for i in range(9))], 1)) for w in (-12, 12)]
    om_54(g, c, 0, A8, lambda h: dubbel_54(h, (c+44, 342, c+63, 363), lambda k: (k.streng(vloei([(c+48, 360), (c+55, 361), (c+59.6, 356), (c+56, 350), (c+59, 343.6)], 5), 4.4, 3, .6, 1.4), k.streng(rol_(c+52, 354.4, 4, 1, 0, 1.2, .2), 1.8, 2, .5, 1.2)), .4)); om_54(g, c, 0, A8, lambda h: dubbel_54(h, (c+68, 389, c+94, 426), lambda k: (k.streng(vloei([(c+72, 423), (c+82, 423), (c+90, 416), (c+88, 406), (c+85, 399), (c+91, 391)], 5), 6.4, 3.6, .6, 1.6), k.streng(rol_(c+80, 414, 5.4, 1, 0, 1.2, .2), 2.2, 2.4, .5, 1.4)), .42))
    zijde_54(g, c, 0, V8, 41, 384, 0, lambda h: klei_b(h, (c-15, 364, c+15, 403), 0, lambda k: ([k.bol(c+5*math.cos(a), 374+5*math.sin(a), 3, 3, 2) for a in (2*math.pi*i/6 for i in range(6))], k.bol(c, 374, 2.4, 2.4, 2.6), k.streng([(c, 380), (c, 401)], 1.6, 1.8, .4), [blaadje(k, vloei([(c, 400), (c+s*5, 394), (c+s*9.6, 383)], 5), 6, 2.2, .5, .5) for s in (-1, 1)], [k.streng([(c+s*14, 365), (c+s*14, 402)], 1.4, 1.6, .5) for s in (-1, 1)]), .4, STAAL))
    romp(g, c, 8, [(68.4, 424.6), (42.6, 529)], GLAS, hol=.8); rib_54(g, c, A8, [(69*k8, 424.4), (43*k8, 529.4)], 1.8); romp(g, c, 8, [(70, 424), (70, 427), (68, 427.4)], STAAL, hol=2.4)
    romp(g, c, 8, [(42.6, 528.6), (45.6, 529.6), (45.6, 534), (42, 535.4)], STAAL, hol=3); romp(g, c, 8, [(41, 535), (41, 559)], STAAL, hol=1); romp(g, c, 8, [(42, 558.6), (45.6, 559.6), (45.6, 563), (42, 564.4)], STAAL); rib_54(g, c, A8, [(41.4*k8, 535), (41.4*k8, 559)], 1.5)
    zijde_54(g, c, 0, V8, 41, 547, 0, lambda h: klei_b(h, (c-16, 536, c+16, 558.4), 0, lambda k: ([(k.streng([(c+s*(a-c), b) for a, b in vloei([(c, 556), (c+4, 549), (c+8, 543.6)], 4)+rol_(c+8.6, 548.4, 5, 1, 95, 1.4, .2)], 1.6, 1.8, .4, 1.2)) for s in (-1, 1)], blaadje(k, [(c, 552), (c, 538)], 6, 2, .5, .5), [blaadje(k, [(c, 548), (c+s*4.4, 540)], 4, 1.8, .5, .4) for s in (-1, 1)]), .38, STAAL))
    poot_ = Polygon([(-18.6, 564), (18.6, 564), (18.6, 567), (22, 580), (25, 589.6), (18, 589.6), (16.4, 582), (13, 580), (9, 575), (0, 567.4), (-9, 575), (-13, 580), (-16.4, 582), (-18, 589.6), (-25, 589.6), (-22, 580), (-18.6, 567)]); zijde_54(g, c, 0, V8, 53, 589.6, -(53-42)/25.6*-1*-1, lambda h: plaatje(h, translate(schaal(poot_, .92, 1, origin=(0, 0)), c, 0), 2, 0))
    # De schoor met zijn krullen, rozetten en de grote kring.
    B_([(808, 206), (845, 213), (897, 232.4), (943, 265.6), (985, 313), (1016, 365.6), (1028.6, 411), (1032, 453)], 7.6, 7); X, Y, R = 992, 246.6, 41; staaf_54(g, [(X+R*math.cos(q), Y+R*math.sin(q)) for q in (math.pi*i/36 for i in range(73))], 2.4)
    [roos_54(g, a, b, r_, n, 3, .34, w) for a, b, r_, n, w in ((985, 222, 14, 6, 0), (1014.8, 252, 13.4, 6, 0), (916.8, 217.8, 9.6, 6, 2), (1020, 318.4, 9.8, 6, 2))]; S_([(984, 252), (998, 238), (1019, 215)], 2); L_((957, 232, 1003, 280), *[([(984, 253), ((984+a)/2, (253+b)/2), (a, b)], w) for a, b, w in ((962, 238, 10), (961, 252, 9), (966, 262, 8), (983, 276, 10), (974, 271, 8), (994, 273, 8), (1000, 266, 8), (976, 235, 7))]); L_((1002, 206, 1031, 234), *[([(1016, 220), (a, b)], w) for a, b, w in ((1006, 214, 8), (1010, 209, 6), (1026, 218, 8), (1022, 230, 7), (1012, 231, 6), (1028, 210, 6))])
    S_([(866, 220), (878, 224), (884, 214), (877, 205.6), (869, 209), (870, 216), (876, 215.6)], 2, 1.2); S_([(880, 208), (892, 222), (906, 235), (924, 236), (942, 226), (957, 212)], 2.4); S_([(906, 232), (902, 219), (909, 206.6)], 2); L_((925, 203, 958, 252), ([(930, 212), (940, 211), (948, 207)], 7), ([(931, 208), (938, 206), (942, 204)], 5), ([(937, 250), (940, 240), (949, 230)], 8)); [plaatje(g, rotate(box(a-5, b-6.4, a+5, b+6.4), h_, origin=(a, b)), 9, 0) for a, b, h_ in ((959, 278, -48), (1022, 276, 42), (968, 209, -40))]
    S_([(976, 290), (992, 292), (1008, 283), (1018, 277)], 2); S_([(999, 330), (998, 312), (1006, 296), (1018, 284)], 2.4); S_([(1004, 332), (1018, 335), (1033, 330), (1034, 316)], 2); S_([(1012, 338), (1026, 352), (1033, 366), (1030, 376), (1021, 374), (1019, 365), (1025, 363)], 2, 1.2); L_((985, 284, 1033, 306), ([(990, 304), (996, 298), (1003, 291)], 8), ([(1022, 286), (1025, 294), (1024, 303)], 7), ([(1023, 290), (1029, 295), (1031, 300)], 5))
    D([(6, 449), ('t', 449, 453, 7), ('t', 453, 457, 7.4), ('t', 457, 461, 7)], 1031); S_([(1031, 460), (1029, 474), (1020, 482), (1010, 478), (1008, 468), (1015, 462), (1021, 468), (1016, 473)], 2.8, 1.6); L_((1015, 470, 1041, 502), ([(1030, 472), (1024, 486), (1021, 496)], 8), ([(1030, 474), (1033, 488), (1036, 499)], 9))
    # De krullen boven de balk tegen de muurstrip.
    S_([(1008, 190), (999, 176), (1000, 160), (1012, 150), (1028, 152), (1038, 166), (1034, 182), (1020, 184), (1014, 172), (1022, 163), (1027, 170)], 2.6, 1.6); S_([(1040, 160), (1026, 146), (1014, 130), (1016, 112), (1028, 103), (1036, 108)], 2.6, 2); S_([(1015, 122), (1022, 132), (1032, 131), (1035, 122), (1028, 116), (1024, 122)], 2, 1.2); L_((990, 96, 1042, 154), ([(1012, 146), (1004, 140), (992, 135)], 9), ([(1010, 146), (1006, 134), (1010, 126)], 7), ([(1028, 104), (1035, 106), (1038, 98)], 7), ([(1030, 106), (1037, 112), (1040, 122)], 7))


# ---- Figuur 4: Franse gegoten armblaker met een vrouwenfiguur ----
def fig_4(g):
    om_54(g, 283.8, 0, (90,), lambda h: h.zet(STAAL, 7, 283.8, h.H-507.6, [0, 0, 19, 0, 19, -3, 17, -5.6, 0, -5.6])); draai_54(g, 396.2, 0, [(20, 347.4), (21, 347.8), (21, 349.8), (17, 352.4), (11, 355.8), (6, 357.4), (3, 359)], STAAL)
    def rozetten(k): [([blaadje(k, [(x, y), (x+r*math.sin(a), y-r*math.cos(a))], r*.9, 7, 1, 1.4) for a in (math.radians(60*i+20) for i in range(6))], k.bol(x, y, r*.34, r*.34, 9)) for x, y, r in ((295, 497, 7.6), (305, 501, 7.4), (296, 511, 6.4), (305.4, 512.6, 7.4), (294, 519, 6))]
    dubbel_54(g, (286, 487, 315, 527), rozetten, .42, STAAL, 4)
    def blad_(k):
        k.vorm(Polygon(vloei([(309, 502), (322, 499), (334, 493), (344, 484), (349, 474), (353, 463), (360, 457), (374, 458), (384, 464), (386, 470), (378, 480), (364, 495), (347, 508), (330, 512.6), (314, 512), (309, 509)], 5)).buffer(0), 5.4, 7, .8, .8)
        for P, b in (([(312, 505), (328, 503), (337, 495), (343, 484)], 8), ([(318, 507), (338, 502), (348, 488), (350, 472)], 9), ([(324, 508), (346, 501), (357, 484), (359, 462)], 10), ([(330, 509), (352, 500), (366, 482), (370, 464)], 10), ([(334, 510), (356, 500), (372, 482), (380, 468)], 9)): blaadje(k, vloei(P, 6), b, 10, 1, 2.2, .8)
        k.streng(vloei([(311, 509), (330, 511.4), (350, 505), (368, 489), (383, 473)], 6), 5, 10.6, 1, 5); k.streng(vloei([(378, 474), (383, 466)], 3)+rol_(392.4, 468.6, 9, 1, 150, 1.4, .2), 4.4, 10, 1, 3); k.bol(392.4, 468.6, 8, 8, 9)
    dubbel_54(g, (307, 455, 404, 515), blad_, .5, STAAL, 5)
    def vrouw(k):
        k.vorm(Polygon(vloei([(359, 462), (358, 456), (360, 449), (367.6, 443.6), (371.6, 434), (369.6, 425), (368, 416), (370.4, 407), (375, 400), (380, 394), (388, 396), (389, 405), (390, 412), (394.6, 419), (395.4, 424), (391, 429), (390.6, 436), (391.8, 445), (390, 455), (384, 463), (370, 465)], 5)).buffer(0), 10, 11, .8, .8)
        k.bol(367, 453, 11, 11, 13); k.bol(383, 450, 10, 12, 11.4); vloeiend_54(k, 5); k.bol(389, 421.4, 6.8, 6.4, 13.4); vloeiend_54(k, 3)
        k.bol(384, 385.6, 8, 9, 7.6); k.bol(376.4, 383.6, 5.6, 6, 6); k.bol(395, 383, 4.4, 5, 5.4); [k.streng(vloei(P, 4), 3.4, 6.4, .8, 2) for P in ([(394, 386), (397, 393), (392, 399)], [(392, 392), (395, 398), (391, 403)], [(376, 380), (381, 377), (388, 378)])]
        k.streng(vloei([(379, 405), (384, 394), (387, 380), (389.4, 368), (392, 357.4)], 6), 9, 12.4, 4, 6); k.streng(vloei([(389, 361), (393, 357)], 3), 5.4, 11, 4, 4); k.groef(vloei([(376, 446), (380, 455), (385, 461)], 4), 1.8, 2); k.bult(385.4, 437, 1.2, 1.6, -2); k.groef(vloei([(373, 412), (380, 410), (384, 405)], 4), 1.6, 1.4)
    dubbel_54(g, (356, 356, 401, 467), vrouw, .42, STAAL, 6)


# ---- Figuur 5: Franse gegoten armblaker met een ballon ----
def fig_5(g):
    S_ = lambda P, r0, r1=None: staaf_54(g, vloei(P, 6), r0, r1); x = 622.1; draai_54(g, x, 0, bol_54(17.6, 403, 28), GLAS); draai_54(g, x, 0, [(3.9, 380.6), (3.9, 386.4)], GLAS); draai_54(g, x, 0, [(9.4, 418), (8.6, 420), (5, 421.6), (2, 422.4), (2, 423.4), ('t', 423.4, 427, 2.6), (2, 427.4), (2, 431)], STAAL)
    plaatje(g, (694, 380, 697, 536), 9, 0); plaatje(g, (623, 423.6, 684, 428.8), 5, 0); plaatje(g, (633, 428.6, 695, 434), 8, 0); plaatje(g, (648, 434, 695, 436.8), 5, 0); plaatje(g, (691.6, 436, 695, 482), 6, 0); [plaatje(g, (683, 422.6, 688, 430), 7, 0)]
    K_ = lambda v, *q, r0=1.7, r1=1.1: staaf_54(g, [*vloei(v, 5), *rol_(*q)], r0, r1)
    K_([(686, 429), (693, 427)], 689.4, 420.4, 5.6, -1, -60, 1.35, .24); K_([(693, 416), (691.4, 414)], 694.4, 411.6, 3, 1, 200, .6, .6, r0=1.4)
    boog = LineString(vloei([(632, 438), (652.6, 442.8), (674.6, 459.4), (685.8, 477), (690.4, 499)], 7)); strip(g, list(boog.coords), 5.4, 7, 0); strip(g, vloei([(641, 435.4), (661, 442), (680, 456.6), (690.4, 475), (694.6, 499)], 7), 2, 5, 0)
    K_([(623, 428), (621, 427)], 619, 430, 3.6, -1, 60, 1.1, .3, r0=1.4); K_([(626.4, 429), (627.6, 438), (625, 448)], 632.6, 449.6, 7.2, -1, 170, 1.5, .2); K_([(631, 447), (633.6, 441)], 637.6, 443.4, 4.4, 1, 150, 1.2, .22, r0=1.4); K_([(640, 456.4), (644.6, 451)], 650.4, 447.6, 4.4, 1, 190, 1.3, .22, r0=1.5)
    dubbel_54(g, (622, 426, 646, 459), lambda k: [blaadje(k, vloei(P, 4), w, 2.4, .5, .5) for P, w in (([(627, 440), (632, 435), (631.6, 429)], 5), ([(627, 443), (633, 440), (636, 436)], 4), ([(636, 452), (640, 455), (643, 457)], 4.4), ([(638, 452), (642, 451), (645, 453)], 3.6))], .34)
    plaatje(g, (686.4, 499, 697, 504.4), 9, 0); K_([(695, 505), (694, 511), (691, 515)], 687.6, 510, 5.4, 1, -50, 1.45, .2); K_([(693, 512), (695, 518)], 690.4, 522.6, 5, 1, 30, 1.4, .2, r0=1.6); dubbel_54(g, (682, 512, 697, 524), lambda k: [blaadje(k, vloei(P, 4), 4, 2.2, .5, .5) for P in ([(694, 513), (690, 516), (684, 519)], [(694, 515), (690, 519), (686, 522)])], .34)
    [S_([(697, 429+s*1.6), (700, 429+s*2.4), (702.2, 429+s*4.6), (702, 429+s*7.4), (700, 429+s*8.6)], 1.6, 1) for s in (-1, 1)]; plaatje(g, (696, 427, 700.4, 431), 5, 0)


# ---- Figuur 7: lantaarn op een zuil van gegoten ijzer, deel van een fontein ----
def scheef_54(g, y0, u0, k, doe):
    """Teken in een vlak dat naar beneden toe k per mm naar voren loopt en op hoogte y0 op diepte u0 staat."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); g.b.d.append({'g': w.d, 'm': [1, 0, 0, 0, 0, 1, k, round(-u0-k*(g.H-y0), 3), 0, 0, 1, 0]})


def zwaan(g, c):
    """Een staande zwaan die naar voren kijkt: de vleugels gespreid, de hals omhoog en de kop gebogen."""
    draai_54(g, c, 40, [(.6, 861.4), [(.6, 861.4), (7, 864), (12.4, 870), (15.4, 879), (15.4, 888), (12, 897.6), (6, 903.6), (.6, 905.4)]], STAAL)
    for s in (-1, 1):
        def vlerk(k):
            q = lambda x, y: (c+s*x, y); V = lambda *P: vloei([q(*p) for p in P], 5)
            for i, (a, b, e, f) in enumerate(((40, 857, 47, 867), (37, 855, 44.6, 875), (33, 855.6, 40, 882.6), (28, 857, 34, 889), (23, 860, 27, 894.4), (17, 863, 20, 897.6), (11, 866, 13, 898))): veer(k, V((a, b), ((a+e)/2+1.4, (b+f)/2-1), (e, f)), 8.4, 3., 3.6+i*.36, .5)
            for i, (a, b, e, f) in enumerate(((39, 856, 43, 864), (34, 855, 38.4, 867), (28.6, 856.6, 32.6, 873), (22.6, 859.6, 26, 878), (16.6, 863, 19, 881), (10.6, 866, 12, 882))): veer(k, V((a, b), (e, f)), 7.4, 4.4, 5.4+i*.3, .4)
            k.streng(V((6, 868), (15, 864), (24, 859), (32, 854.6), (39, 853.4), (44, 856), (44, 861), (40, 861.4)), 4.4, 6.4, 1, 2.4)
        om_54(g, c, 44, (s*14,), lambda h: h.b.d.extend(stuk_54(h.H, lambda f: klei_b(f, (c-50, 850, c+50, 902), 42, vlerk, .4, STAAL))))
    scheef_54(g, 853.8, 62, -.72, lambda h: staaf_54(h, vloei([(c+2, 882), (c+7.4, 874), (c+10.6, 866), (c+9.6, 858), (c+4, 853.8)], 6), 6.8, 3.7, STAAL))
    def kop_(h):
        staaf_54(h, vloei([(c+4, 853.8), (c-2.6, 855), (c-7, 860), (c-8.4, 864)], 6), 3.7, 3.4, STAAL); staaf_54(h, [(c-9, 866), (c-11, 870.4), (c-13.4, 876.6)], 3.2, 1.2, STAAL)
        for e in (1, -1): h.b.d.append({'g': stuk_54(h.H, lambda f: bol(f, c-8.8, 864.6, 3.9, 4.8, draai=20, hoog=4, uit=-.05, mat=STAAL)), 'm': [1, 0, 0, 0, 0, e, 0, 0, 0, 0, 1, 0]})
    scheef_54(g, 853.8, 62, .74, kop_)
    for s in (-1, 1): draai_54(g, c+s*5.6, 36, [(3, 901), (1.7, 906), (1.5, 916), (1.8, 918)], STAAL); [om_54(g, c+s*5.6, 36, (a+s*12,), lambda h: h.zet(STAAL, 1, c+s*5.6-1.1, c+s*5.6+1.1, [round(v, 2) for y, z in ((-35, h.H-914.6), (-43.6, h.H-917.6), (-43.6, h.H-918.6), (-35, h.H-918.6)) for v in (y, z)])) for a in (-24, 0, 24)]


def fig_7(g):
    c = 697.6; L = lambda P: draai_54(g, c, 0, P, STAAL, 1); O = lambda P, y0, y1, maak, n, cel=.45, R=None, draai=0, **q: omkleed(g, c, 0, P, y0, y1, maak, n, cel, R, draai, 1, STAAL, **q); BO, ON = lambda d: 42.3+(d-63.2)*.414, lambda d: 32+(d-53.6)*.414
    A = lambda P, mat=STAAL, vl=0: hoekom(g, c, 0, 0, lambda: achtkant(g, 0, 0, P, mat, -1, vl), 1); M = lambda f, *P: A([(y, d, f(d)) for d, y in P]); SCHUIN = (45, 135)
    vlak = lambda D, y0, k, doe: [zijde_54(g, c, 0, (h,), D, y0, k, lambda q: [doe(q, s) for s in ss]) for h, ss in ((0, (1,)), (90, (1, -1)), (180, (-1,)))]
    # De spits met zijn bladen en de twee daken.
    L([(.3, 526), [(.3, 526), (1.4, 545), (2.4, 570), (3.6, 594), (4, 599)], (4, 600), (5, 600.6), (5, 604.4), (3, 605.4), (2.4, 608), (2.8, 611), (7, 611.6), (7, 613.4), (3.4, 614)]); om_54(g, c, 0, (-60, 0, 60), lambda h: dubbel_54(h, (c+1, 583, c+15, 604), lambda k: blaadje(k, vloei([(c+3.4, 602), (c+4.4, 596), (c+7, 589.6), (c+13, 585.6)], 5), 5, 2.4, .5, .5), .32))
    A([(612.4, 3.6, 1.8), (625, 28, 13.2), (627.2, 28.4, 13.4), (627.8, 26, 12.4)]); A([(627.6, 21.6, 13.6), (641.4, 21.6, 13.6)]); A([(640.6, 23, 14.4), (643.6, 23, 14.4), (644, 24, 15), (668, 58, 37), (671.8, 64, 42)])
    x_ = lambda x0, x1, y0, y1, b: box(x0-b, y0-b, x1+b, y1+b).difference(box(x0+b/2, y0+b/2, x1-b/2, y1-b/2)).union(unary_union([LineString([(x0, y0), (x1, y1)]), LineString([(x0, y1), (x1, y0)])]).buffer(b*.55, cap_style=2).intersection(box(x0, y0, x1, y1)))
    keer = lambda v, s: schaal(translate(v, c, 0), s, 1, origin=(c, 0)); PL = lambda q, v, d: glad(q, lambda: plaatje(q, v, d, 0)); vlak(22, 634, 0, lambda q, s: PL(q, keer(x_(1, 13, 628.6, 640, 1), s), 1.4)); zijde_54(g, c, 0, SCHUIN, 25, 634, 0, lambda q: PL(q, translate(x_(-4.8, 4.8, 628.6, 640, 1), c, 0), 1.4))
    # De opengewerkte kam met palmetten, de gedraaide hoorns op de hoeken en de kroonlijst met een fries van kringen.
    def kam(q, X, s=1, half=0):
        def maak(k):
            m = lambda P: [(c+s*x, y) for x, y in P]
            for x in X: [blaadje(k, m([(x, 664.4), (x+(8.6-abs(a)*2)*math.sin(a), 664.4-12*math.cos(a*.8))]), 4.6, 2.6, .6, .6) for a in (-1.25, 1.25, -.62, .62, 0)]; k.bol(c+s*x, 664.6, 2.2, 2.2, 3)
            for a, b in zip(X, X[1:]): k.streng(m(vloei([(a+3.4, 662.4), (a+3, 666), (a+7, 669.4), ((a+b)/2, 670), (b-7, 669.4), (b-3, 666), (b-3.4, 662.4)], 5)), 2.4, 2.6, .6)
        klei_b(q, (c-48, 650, c+48, 672.6), 0, maak, .42, STAAL)
    vlak(69, 660, 0, lambda q, s: kam(q, (5.4, 24.4, 43.4), s)); zijde_54(g, c, 0, SCHUIN, 81, 660, 0, lambda q: kam(q, (-15.6, 0, 15.6)))
    def hoorn(k):
        W = vloei([(80, 672), (81.4, 656), (84.4, 643), (90, 631), (99, 620), (112, 610.8)], 7); k.streng(W, 6, 3, .5, 1.4); l = LineString(W)
        for i in range(17): t_ = .1+i*.052; a, b = (l.interpolate(t_+e, normalized=True) for e in (-.018, .018)); d = (b.x-a.x, b.y-a.y); n_ = math.hypot(*d); w = 3.4*(1-t_*.6); k.groef([(a.x-d[1]/n_*w, a.y+d[0]/n_*w), (b.x+d[1]/n_*w, b.y-d[0]/n_*w)], 1.1, 1.1)
    plastiek(g, c, 0, (32.6, 57.4, 122.6, 147.4), (76, 608, 114, 673), hoorn, .36, STAAL, rond_=1.6)
    M(BO, (68, 671.4), (72.7, 672.4), (72.7, 675.6), (70.6, 676.6), (69.6, 680), (66, 680.8), (65.2, 692.8), (67, 693.4), (67, 695.2), (65.4, 696), (65.4, 698))
    vlak(65.8, 687, 0, lambda q, s: [PL(q, Point(c+s*x, 686.9).buffer(3.7).difference(Point(c+s*x, 686.9).buffer(2.3)), 2) for x in (6.4, 14, 21.6, 29.2, 36.8)]+[PL(q, keer(box(1.4, 681.6, 41.6, 692).difference(box(2.6, 682.8, 40.4, 690.8)), s), 1.6)]); zijde_54(g, c, 0, SCHUIN, 77, 687, 0, lambda q: [PL(q, Point(c+x, 686.9).buffer(3.7).difference(Point(c+x, 686.9).buffer(2.3)), 2) for x in (-8.4, 0, 8.4)])
    # De ruiten: twee boogvensters in elk breed vlak, een in elke afgesneden hoek, met kruispanelen eronder.
    A([(697.6, 62, 41.4), (808, 53.4, 32.4)], GLAS); A([(808, 53.4, 32.4), (823.4, 52.4, 31.2)]); K, Kd = 9.6/125, .1128
    def ruiten(b, x0, rand, n):
        """Een ijzeren vak met de rechter rand b(y): boogopeningen vanaf x0 en kruispanelen onderin."""
        e = lambda y: b(y)-rand; m, w = (x0+e(716))/2, (e(716)-x0)/2; boog = Polygon([(x0, 806), (e(806), 806), (e(716), 716), *[(m+w*math.cos(a), 716-15.4*math.sin(a)) for a in (math.pi*i/20 for i in range(1, 20))], (x0, 716)]); blad = Polygon([(-x0 if n < 0 else 0, 698), (b(698), 698), (b(823), 823), (-x0 if n < 0 else 0, 823)])
        zw = [v.buffer(-.7) for v in delen(box(x0, 700.6, e(702), 716).difference(boog.buffer(1.6))) if v.area > 2]; r_ = (e(815)-x0)/abs(n); vak = [box(x0+i*r_, 809.6, x0+(i+1)*r_-(1.6 if i < abs(n)-1 else 0), 821.6) for i in range(abs(n))]; kr = [v.difference(unary_union([LineString([v.exterior.coords[i], v.exterior.coords[i+2]]) for i in (0, 1)]).buffer(.7)) for v in vak]
        return blad.difference(unary_union([boog, *zw, *kr])), boog
    P_, boog = ruiten(lambda y: 42.4-(y-698)*.0824, 3, 4.4, 2); vlak(62.8, 698, K, lambda q, s: (PL(q, keer(P_, s), 2.4), PL(q, keer(boog.buffer(1.5).difference(boog.buffer(.2)), s), 4)))
    P2, boog2 = ruiten(lambda y: 14.8, -10.4, 4.4, 1); P2 = P2.union(schaal(P2, -1, 1, origin=(0, 0))).difference(boog2); zijde_54(g, c, 0, SCHUIN, 74.2, 698, Kd, lambda q: (PL(q, translate(P2, c, 0), 2.4), PL(q, translate(boog2.buffer(1.5).difference(boog2.buffer(.2)), c, 0), 4)))
    M(ON, (54, 822.8), (55.8, 823.6), (55.8, 827), (53, 828), (47, 829), (47, 842)); om_54(g, c, 0, (32.6, 57.4, 122.6, 147.4), lambda h: klei_b(h, (c-9, 825, c+9, 844), 70, lambda k: ([blaadje(k, [(c, 841), (c+(9-abs(a)*1.6)*math.sin(a), 841-13*math.cos(a*.85))], 5, 3.4, .8, .8) for a in (-1.3, 1.3, -.66, .66, 0)], k.bol(c, 841, 3, 2.4, 4)), .4, STAAL))
    # De touwrand, de holle onderkant en de vier zwanen.
    L([(60, 841.4), (71, 841.8), (71, 844)]); touwkrans(g, c, 0, 844, 852.6, 73, 40, STAAL, 1); L([(66, 852.4), [(66, 852.6), (54, 857), (40, 866), (30, 880), (26, 896), (27, 910)], (28, 917), (33.4, 918.6)])
    om_54(g, c, 0, (0, 90, 180), lambda h: zwaan(h, c))
    L([(34.2, 918.6), (34.2, 921), (32.4, 922), [(32.4, 922), (30.6, 925), (27, 927.6)], (26.6, 929.4), (28, 929.8), (28, 931), (26.4, 931.4), (26.4, 936.4), (28, 936.8), ('t', 937.2, 944.6, 28.8), (25, 945), (24, 946.6)]); parelkrans(g, c, 0, 933.9, 26.2, 26, 4, STAAL, 1)
    A([(946, 23.6, 9.8), (954.6, 23.6, 9.8)]); A([(957.8, 33.7, 14), (1016, 34.2, 14.2)])
    # De kelk van acanthusbladen met rozetten, dan de ringen.
    P = [(37.2, 992), [(37.2, 992), (37.6, 1008), (38.6, 1026), (39.6, 1040), (37, 1052), (30, 1061), (27, 1066)]]; L([(34, 1000), (37, 1004), *P[1:]]); O(P, 1002, 1064, lambda k: akant(k, c, 1062, 1003, 34, 3, 4, tanden=4), 4, .5, 38, 0, naad=0); O(P, 993, 1064.6, lambda k: akant(k, c, 1064, 994, 52, 4, 5, tanden=5), 4, .5, 38, 45); [zijde_54(g, c, 0, H_, 41, y, .24, lambda q: klei_b(q, (c-15, y-h-3, c+15, y+2), -.6, lambda k: akant(k, c, y, y-h, b_, 2, 4, tanden=4), .5, STAAL)) for H_, y, h, b_ in ((SCHUIN, 1012, 34, 23), ((22.5, 67.5, 112.5, 157.5), 1012, 22, 15))]
    O(P, 1031, 1061, lambda k: ([k.blad([(c+3*math.sin(a), 1046-3*math.cos(a)), (c+13.6*math.sin(a), 1046-13.6*math.cos(a))], 8, 8, 1, 1.2) for a in (2*math.pi*i/10 for i in range(10))], k.bol(c, 1046, 4.4, 4.4, 10.4)), 4, .45, 39)
    L([(27, 1065.6), (31.6, 1066.4), (32.8, 1067), (32.8, 1069), (31, 1069.8), (32.8, 1070.6), (32.8, 1073.4), (28, 1074.4), (27, 1077), (32, 1078), (32, 1080.6)]); touwkrans(g, c, 0, 1080.6, 1092, 38.8, 20, STAAL, 1); L([(31, 1091.6), (31, 1093), [(31, 1093), (30, 1096), (27.6, 1099)], (27.6, 1101), (34.6, 1101.6), (34.6, 1104.4)])
    # Het voetstuk: een bol dekstuk, leeuwenkoppen op de hoeken, lijsten en een vak met een omlijsting.
    A([(1104, 35, 22), (1107, 39.4, 23.6), (1112, 42.6, 25.6), (1120, 44.4, 29), (1127, 45.4, 33.6), (1133.4, 46.4, 38)], STAAL, 1); H9 = lambda d: d-9.2
    vlak(40.6, 1108, -.235, lambda q, s: klei_b(q, (c-34, 1104, c+34, 1134), -1, lambda k: ([blaadje(k, vloei([(c+s*x*.3, 1133), (c+s*x*.8, 1133-h*.5), (c+s*x, 1133-h)], 5), b_, 3.4, .6, .8) for x, h, b_ in ((27, 9, 8), (22, 16, 8), (14, 22, 9), (5, 26, 9))], setattr(k, 'h', np.where((k.X-c)*s >= 0, k.h, 0))), .45, STAAL))
    M(H9, (47.6, 1133), (48.6, 1133.6), (48.6, 1137), (46.4, 1137.8), (44.6, 1141), (44.6, 1147), (47.4, 1151), (49, 1151.6), (49, 1154), (50, 1155), (50, 1158), (52, 1159), (52, 1162), (54, 1164), (55.8, 1165), (55.8, 1168.4), (54.4, 1169.4), (54.4, 1171)); rij = lambda q, X, s: klei_b(q, (c-42, 1137.6, c+42, 1152), 0, lambda k: [(blaadje(k, [(c+s*x, 1150.4), (c+s*x, 1140)], 4.4, 2.6, .5, .6), [blaadje(k, [(c+s*x, 1150.4), (c+s*x+e*3.2, 1143.4)], 3, 2.2, .5, .4) for e in (-1, 1)]) for x in X], .4, STAAL)
    vlak(44.6, 1144, 0, lambda q, s: rij(q, (3.6, 11, 18.4, 25.8), s))
    def leeuw(h):
        i = len(h.b.d); h.zet(STAAL, 7, c, h.H-1146, [0, -52, 12.6, -52, 12.6, -73, 0, -73]); leeuw_52(h, c, 1144, 15.4, 72); [e.__setitem__(0, STAAL) for e in h.b.d[i:] if isinstance(e, list)]
    om_54(g, c, 0, SCHUIN, leeuw)
    A([(1171, 54.4, 45.4), (1281.4, 60.6, 50)]); k7 = -6.2/110.4
    lijst = lambda q, s: [PL(q, keer(Polygon([(0, y0-e), (x0+e, y0-e), (x1+e, y1+e), (0, y1+e)]).difference(Polygon([(-1, y0-e+w), (x0+e-w, y0-e+w), (x1+e-w, y1+e-w), (-1, y1+e-w)])), s), d) for x0, y0, x1, y1 in ((34.6, 1180, 37.6, 1263),) for e, w, d in ((8.6, 1.6, 2.4), (5, 3.2, 4.4), (1.2, 1.4, 2.4))]
    vlak(54.4, 1171, k7, lijst); zijde_54(g, c, 0, SCHUIN, (54.4+45.4)/math.sqrt(2), 1171, -(60.6+50-54.4-45.4)/math.sqrt(2)/110.4, lambda q: [bol(q, c, 1177+i*9.8, 2.1, 4.5, hoog=2.2, uit=-.2, mat=STAAL) for i in range(11)]+[plaatje(q, (c+s*4.6-.6, 1172, c+s*4.6+.6, 1280.6), 2, 0) for s in (-1, 1)])
    M(H9, (60.6, 1280.8), (62.4, 1281.6), (62.4, 1284), (58, 1285), (52, 1286), (52, 1345.4))
    # De voet: op elke hoek een leeuwenpoot, daartussen een liggende voluut; dan de voetplaat.
    def poot_7(k):
        k.vorm(Polygon(vloei([(64, 1284), (78, 1281), (94, 1281), (105, 1285), (108.6, 1294), (104, 1307), (99.6, 1319), (102, 1328), (113, 1331.6), (118, 1340), (108, 1345), (96, 1344), (84, 1335), (74, 1318), (66, 1300), (64, 1284)], 5)).buffer(0), 9.6, 10, .6, .6); k.bol(96, 1294, 12, 13, 12.4); vloeiend_54(k, 4); klauw(k, 100, 1345.4, 29, 16, 11.6)
        [k.blad(vloei([(100-i*6.4, 1283+i*.5), (99-i*6.2, 1293), (90-i*5, 1302+i*2)], 5), 7.6, 13.6-i*.7, .8, 1.5) for i in range(5)]; k.groef(vloei([(82, 1310), (91, 1326), (100, 1336)], 4), 2, 2.4)
    plastiek(g, c, 0, SCHUIN, (60, 1279, 131, 1346), poot_7, .5, STAAL, rond_=5)
    def voluut_7(q, s):
        def maak(k):
            m = lambda P: [(c+s*x, y) for x, y in P]; R_ = rol_(17, 1312, 15.6, -1, 70, 1.9, .16)
            weg = vloei([(82, 1344), (66, 1340.6), (52, 1329), (42, 1313), (33, 1300.6), (23.6, 1296.6)], 7); k.streng(m(weg), 9, 8, 1.4, 8); k.streng(m(weg[-3:]+R_), 7.4, 8, 1.4, 4); k.bol(c+s*17, 1312, 4, 4, 9.4); [k.groef(m([(x+e*nx, y+e*ny) for (x, y), (nx, ny) in zip(weg, [(.6, .8)]*len(weg))]), 1.1, 2.2) for e in (-1.5, 1.5)]
            k.streng(m(vloei([(3, 1316), (8, 1325), (15, 1332)], 4)+rol_(8.4, 1337, 7, 1, 50, 1.4, .2)), 3.6, 6, 1, 2.4); [blaadje(k, m(vloei(P, 5)), w, 7, 1, 1.4) for P, w in (([(36, 1318), (40, 1326), (48, 1327.6)], 5), ([(3, 1296), (6, 1287), (4, 1280)], 6), ([(1, 1296), (1, 1277)], 6), ([(5, 1297), (11, 1291), (13, 1284)], 5))]
            for i in range(5): blaadje(k, m(vloei([(60, 1292+i*5), (50-i*.6, 1287+i*6.4), (41+i*1.6, 1290+i*7)], 5)), 7, 9, 1, 1.6)
            k.h = np.where((k.X-c)*s >= 0, k.h, 0)
        klei_b(q, (c-88, 1275, c+88, 1346), 0, maak, .5, STAAL)
    vlak(62, 1310, 0, voluut_7); M(lambda d: d-11, (97.4, 1345.2), (97.4, 1367))


# ---- Figuur 2: bronzen kandelaar met drie ballons, op twee griffioenen ----
def plan_54(g, v, y0, y1, mat): [g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), rond(e)) for e in delen(v)]


def fig_2(g):
    c = 547.6; D = lambda P, q=g, x=c, mat=BRONS: draai_54(q, x, 0, P, mat); O = lambda P, y0, y1, maak, n, cel=.35, R=None, draai=0, **k: omkleed(g, c, 0, P, y0, y1, maak, n, cel, R, draai, 0, BRONS, **k); E = lambda P, y0, y1, n, top=1.4, **k: eikrans(g, c, 0, P, y0, y1, n, top, 0, BRONS, **k)
    def lamp(h, x, y):
        D(bol_54(24.3, y, 34), h, x, GLAS); D([(6, y-33.4), (6, y-23.5)], h, x, GLAS); D([(9, y+23.6), (10, y+25), [(10, y+25), (7.4, y+27.6), (5.6, y+31), (4, y+36)], (2.6, y+37.4), ('t', y+38.4, y+43, 3.7), (1.9, y+43.4), (2, y+46)], h, x); om_h(h, x, y+24.6)
    def om_h(h, x, y): [h.b.d.append(e) for e in stand_54(h.H, x, [60*i for i in range(6)], lambda q: (bol(q, x, y+.6, 3.4, 1.7, hoog=3, uit=8.6, mat=BRONS), bloemblad(q, x, y+11, 11, 5.4, 0, 1.4, 4.6, .4, BRONS)))]
    lamp(g, c, 173.5); D([(3, 219), (6.5, 220), (6.5, 226), (3, 227), [(3, 227), (4.6, 234), (5.5, 241), (5, 245.6), (3.6, 249)], (3.6, 253.6), ('t', 253.8, 256.2, 6), ('t', 256.2, 258.8, 6), (3, 259), (3, 263.4), ('t', 263.6, 267.6, 13), (3, 268), (3, 271.6), ('t', 271.6, 279.4, 5.7), (3, 279.6), (3, 281.6), ('t', 281.6, 286.2, 6.5), (3.4, 286.4), (3.4, 290), ('t', 290, 295.8, 6.8), (4.2, 296), (4.6, 300), (7.4, 316), (7.4, 321)])
    om_54(g, c, 0, [22.5*i for i in range(16)], lambda h: bol(h, c, 265.6, 2, 1.7, hoog=1.6, uit=11.8, mat=BRONS)); om_54(g, c, 0, [60*i for i in range(6)], lambda h: bloemblad(h, c, 320, 20, 6, 0, 1.2, 5.8, .5, BRONS))
    P = [(8, 321), (13, 321.6), [(13, 321.6), (15, 324), (14.6, 328), (12, 329.8)]]; D(P); E(P, 322, 329.6, 14); P = [('t', 329.8, 335.6, 16)]; D(P); touwkrans(g, c, 0, 330, 335.4, 15.8, 18, BRONS, cel=.35); P = [(13, 335.6), [(13, 335.6), (18, 337), (18, 339.6), (13, 342.4), (7.4, 343.4)]]; D(P); E(P, 336.2, 342.6, 14, R=16)
    D([(7.4, 343.4), (7.4, 345), [(9, 345.4), (13, 347.6), (14.8, 353.6)]]); vierkant_(g, c, 0, [(23, 353.6), (26, 354.4), (26, 356.8)], 0, BRONS); P = [(18, 356.8), [(18, 356.8), (14.6, 361), (12, 367), (11, 372), (11, 384)]]; D(P)
    O(P, 358, 372, lambda k: akant(k, c, 372, 359, 8, 2, 1.7, 0, tanden=3), 8, .3, 13); om_54(g, c, 0, (45, 135, 225, 315), lambda h: (bol(h, c, 361.4, 3.4, 4.2, hoog=5, uit=18.6, mat=BRONS), bol(h, c, 361.4, 2, 2.4, hoog=2, uit=23, mat=BRONS))); om_54(g, c, 0, (0, 90, 180, 270), lambda h: (bol(h, c, 360, 3, 3, hoog=3, uit=16, mat=BRONS), [bol(h, c+s*8, 362, 3, 3, hoog=3, uit=14, mat=BRONS) for s in (-1, 1)]))
    O(P, 372.4, 383.8, lambda k: akant(k, c, 383.6, 373, 8, 2, 1.4, 0, tanden=3), 8, .3, 11); D([('t', 384, 388.4, 12.4), (10.8, 388.6), (10.8, 398.8), ('t', 398.8, 403, 12.6)]); om_54(g, c, 0, [36*i for i in range(10)], lambda h: h.vlak(u_vorm(c, 398, 389.4, 4.4), 11.2, 1.6, BRONS))
    schacht_(g, c, 419.6, 403, 10.5, 10.3, 0, 12, .13, .24, None, 405, 0, 0, BRONS); schacht_(g, c, 466, 426, 11.8, 11.2, 0, 12, .13, .24, 464.6, None, 0, 0, BRONS)
    D([('t', 466, 468.8, 15)]); P = [(12.6, 468.8), (13, 480), (13.8, 497.6)]; D(P); O(P, 469, 497.4, lambda k: akant(k, c, 497.2, 470, 13, 3, 1.8, 0, tanden=4), 6, .35, 13.2); D([('t', 497.6, 500.8, 15.6)])
    P = [(14.4, 500.8), [(14.4, 500.8), (15, 508), (16.8, 521), (16.4, 528), (13, 533)]]; D(P); O(P, 501, 532.8, lambda k: akant(k, c, 532.6, 502, 17, 3, 2, 0, tanden=4), 6, .35, 16); D([(9.4, 533), (9, 535), (10.8, 537), (10.8, 539.4), (16, 541)])
    P = [(16, 541), [(16, 541), (19.6, 546), (20, 551), (18.6, 556), (15, 560.4)]]; D(P)
    O(P, 541.4, 560, lambda k: (bloem_52(k, c, 550.6, 5, 8, 2.6), k.streng([(c+7.4*math.cos(t), 550.6+7.4*math.sin(t)) for t in (math.pi*i/12 for i in range(25))], 1.3, 1.6, .3), [k.bol(c+k.W, y, 1.8, 2.4, 1.8) for y in (546, 551, 556)], [k.bol(c-k.W, y, 1.8, 2.4, 1.8) for y in (546, 551, 556)]), 6, .33, 19.8)
    D([(15, 560.4), (12, 561.4), [(12, 561.4), (9.6, 564.6), (9.8, 568), (14, 571)]]); P = [('t', 571, 584.4, 21)]; D(P); E(P, 571.8, 583.6, 16, 2, R=20.6)
    D([(20, 584.4), (26, 584.6), (26, 586.4), (24.8, 586.8), (24.8, 588.4), (26.8, 589), (26.8, 591.4), (24, 592), (23.4, 594), [(23.4, 594), (19, 596), (16.6, 599.6)], (14.6, 602), (14.6, 649.4)]); om_54(g, c, 0, (0, 180), lambda h: klei_b(h, (c-14, 594, c+14, 620), 11, lambda k: [k.blad([(c+1.6*q, 618), (c+q*3.4, 614-22*math.cos(q*.42)+6), ], 4.4, 5, .8, .9, .7) for q in (-3, 3, -2, 2, -1, 1, 0)], .35))
    # De twee armen met hun krullen en bladen.
    def arm(k):
        k.streng(vloei([(74.6, 296), (72.4, 306), (66.4, 317), (56, 325.6), (41, 331), (28, 333), (13, 332)], 6), 13, 5.4, .8, 8.4); k.streng(rol_(24, 300.8, 17, -1, 62, 2.1, .16), 3.4, 3, .6, 2.2); k.bol(24, 301, 3, 3, 3.4); k.streng(vloei([(41, 284), (31.8, 279), (20, 275.4), (13.8, 267), (13, 261)], 5)+rol_(23, 260.4, 10, 1, 178, 1.5, .18), 3, 2.8, .6, 2); k.bol(23, 260.4, 2.4, 2.4, 3)
        for P, b, h in (([(30, 331), (40, 321), (47.6, 303), (43, 280)], 10, 4.6), ([(38, 330), (47, 320), (52, 307)], 8, 4), ([(50, 327), (57, 314), (59.6, 297)], 8, 4), ([(58, 324), (68, 325), (74, 319)], 8, 5.6), ([(24, 333), (33, 325), (38, 316)], 7, 4), ([(33, 279), (35, 266), (30.4, 252.6)], 6, 2.6), ([(20, 333), (14, 325), (17, 318)], 6, 4), ([(20, 333), (13, 338), (18, 342)], 6, 4)): blaadje(k, vloei(P, 5), b, h, .8, h*.24)
        [blaadje(k, vloei([(64-i*8, 321+i*2.4), (60-i*8, 327+i*1.6), (52-i*8, 329+i*1.4)], 4), 7, 6.4, .8, 1.2) for i in range(5)]; k.streng([(24, 283), (24, 277)], 3, 3.4, .6)
    plastiek(g, c, 0, (90, 270), (9, 247, 81, 345), arm, .4, BRONS, rond_=2)
    for s in (-1, 1): X = c+s*74.6; lamp(g, X, 240.9); D([(2, 286), (3, 291), (11, 292.4), (11, 294.4), [(11, 294.4), (8, 296), (6, 300)]], g, X); [draai_54(g, X+q*5.4, 0, bol_54(2.2, 283, 10), BRONS) for q in (-1, 1)]; plaatje(g, (X-5, 282.2, X+5, 283.8), 1.6, 0, BRONS)
    # De griffioenen: lijf en kop van opzij, de vleugels gekruist voor en achter langs de stam.
    def dier(k):
        k.vorm(Polygon(vloei([(42, 569.6), (47, 571), (56, 571.4), (63, 575), (68, 580.6), (70, 586), (71.6, 589), (69.6, 592.4), (66, 593), (63, 595), (64, 600), (59.6, 605.4), (53, 604.6), (49.4, 603), (55, 612), (63, 623), (66, 634), (66, 642), (76, 643), (82, 648), (88, 658), (84, 664), (76, 657), (68, 650), (52, 649.4), (30, 649.4), (24, 634), (28, 612), (28, 594), (34, 582), (42, 575)], 5)).buffer(0), 8, 9, .7, .7)
        k.bol(54, 637, 17, 14, 12.6); k.bol(60, 622, 11, 13, 10.4); vloeiend_54(k, 4); k.bol(57, 584, 13, 12.6, 9.4); vloeiend_54(k, 2); k.bol(66, 588, 6, 4.6, 8); k.bol(61, 577.4, 5, 2.4, 11); k.bult(60.4, 581, 2.4, 1.6, -2.4); k.bol(60.4, 581, 1.1, 1, 10); k.groef(vloei([(71, 591), (64, 592.6), (58, 590)], 4), 2, 4); k.streng(vloei([(54, 577), (48, 573), (42, 570)], 4), 5, 9, 1, 2); [k.groef(vloei([(50-i*4, 577+i*2), (47-i*4, 586+i*3), (48-i*3, 596+i*3)], 4), 1.6, 2.4) for i in range(4)]
        k.streng(vloei([(58, 640), (68, 645), (77, 650), (84, 659)], 5), 10, 8, 1, 7); klauw(k, 76, 667.4, 14.6, 8.6, 6); [veer(k, vloei([(52-i*4, 604+i*4), (50-i*4.4, 615+i*4), (44-i*4, 627+i*3)], 4), 6, 8, 10.4-i*.3) for i in range(5)]
    plastiek(g, c, 0, (90, 270), (22, 567, 93, 668), dier, .45, BRONS, rond_=6)
    def vleugels(k):
        T = vloei([(-46, 590), (-36, 588.4), (-26, 591.4), (-10, 604), (3, 617.7), (15, 629), (29, 639)], 6); B_ = vloei([(-44, 607), (-34, 622), (-20, 635), (-8, 643), (2, 646.6), (14, 648), (26, 647)], 6); n = min(len(T), len(B_))-1
        M_ = lambda s, w, t0, t1: [(c+s*(T[int(i)][0]*(1-w)+B_[int(i)][0]*w), T[int(i)][1]*(1-w)+B_[int(i)][1]*w) for i in np.linspace(t0*n, t1*n, 9)]
        for s, z in ((-1, 1.4), (1, 5.4)):
            [veer(k, M_(s, (i+.5)/6, .2, 1-.05*i), 6.4, z, z+2, .5) for i in range(5, -1, -1)]; [veer(k, M_(s, (i+.5)/6, .1+.13*j, .34+.13*j), 6.4, z+1, z+2.8, .4) for j in (3, 2, 1, 0) for i in range(6)]; k.h = np.where(k.masker(LineString(M_(s, .02, 0, .8)).buffer(2.2)) > 0, z+3.6, k.h)
    om_54(g, c, 0, (0, 180), lambda h: klei_b(h, (c-49, 585, c+49, 650), 14.4, vleugels, .45))
    P_ = lambda a, b, d, e: box(-a, -d, a, d).union(box(-b, -e, b, e)).buffer(-3).buffer(3).buffer(3).buffer(-3); S_ = lambda q: translate(q, c, 0)
    plan_54(g, S_(P_(68.8, 37, 22, 31)), 649.4, 657, BRONS); plan_54(g, S_(P_(70.4, 38.4, 23.4, 32.4)), 657, 658.6, BRONS); plan_54(g, S_(P_(73, 44, 26, 36)), 658.6, 666.6, BRONS); plan_54(g, S_(P_(84.5, 51, 32, 42)), 666.6, 677.6, N)
    om_54(g, c, 0, (0, 180), lambda h: klei_b(h, (c-11, 647, c+11, 668.4), 35.9, lambda k: ([blaadje(k, [(c+1.4*math.sin(a), 653+math.cos(a)), (c+9.4*math.sin(a), 654+13*math.cos(a))], 5.6, 3.6, .5, 1) for a in (math.radians(22*i) for i in (-4, 4, -3, 3, -2, 2, -1, 1, 0))], k.bol(c, 653, 3, 3, 4.6)), .35))


def stand_54(H, c, hoeken, doe):
    w = Bouw(); w.X = 9e3; om_54(Gevel(w, H), c, 0, hoeken, doe); return w.d


def klei_b(g, vak, u, maak, cel=.45, mat=BRONS, effen=1):
    k = Klei(vak, cel*ROOSTER[0]); maak(k); k.klaar(g, u, mat, .4, None, effen, 6, 1)


@blad(B_54, 'Kandelaren', (18, 8), 1562)
def _(b, H):
    g = Gevel(b, H)
    for f, grof in ((fig_1, (1.3, 1.8)), (fig_2, (1.2, 1.7)), (fig_3, (1.3, 1.7)), (fig_4, (1.5, 1.5)), (fig_5, (1.2, 1.2)), (fig_6, (1.4, 1.8)), (fig_7, (1.4, 1.7)), (fig_8, (1.4, 1.9)), (fig_9, (1.9, 2.3)), (fig_10, (1.1, 1.9)), (fig_11, (2.3, 2.4)), (fig_12, (1.4, 2.))): ROOSTER[:] = grof; f(g)
