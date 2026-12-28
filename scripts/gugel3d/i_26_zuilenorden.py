"""Deel I, plaat 55: de zuilenorden. Vijf tempelfronten (Dorisch, twee Ionische en twee Korinthische) met erbij de lijsten,
kapitelen en voeten op grote schaal, en de Toscaanse en Romeins-Dorische orde. Elke tweede zuil is op de as doorgesneden."""
import numpy as np

from i_25_sluitstenen import *
from klei import Klei


# ---- Hulpen ----
def lijn_(g, x0, x1, punten, U=0, diep=40, links=2, mat=N):
    """Een lijst met een opgemeten doorsnede: punten (x, y) van onder naar boven. Links loopt hij de hoek om, rechts is hij recht afgesneden."""
    y = punten[0][1]; return g.kroon(x0, x1, y, [(round(y-b, 2), round(x0-a, 2)) for a, b in punten], U, None, diep, mat, 0, links, 0)


def rond_(g, c, punten, u=0, half=0, mat=N):
    """Draaiwerk om de as c met een opgemeten doorsnede: (straal, y) van onder naar boven; half = -1 laat alleen de linkerhelft staan."""
    y = punten[0][1]; return g.draai(c, y, 0, [(round(y-b, 2), r) for r, b in punten], u, None, (0, 0, half) if half else None, mat)


def stapel(c, punten): return [(c-x, y) for x, y in punten]


def schacht_(g, c, onder, top, r, rt, u=0, n=20, diep=.05, steeg=0., van=None, tot=None, half=0, bol_=1, mat=N):
    """Een gecanneleerde schacht; tussen `van` (onder) en `tot` (boven) liggen de groeven, met ronde uiteinden als ze niet doorlopen."""
    h = onder-top; q = [(r+(rt-r)*(max(0, (t-1/3)*1.5)**1.6 if bol_ else t), g.H-onder+h*t) for t in ((i/9 for i in range(10)) if bol_ else (0, 1))]
    g.zet(mat, 12, round(c, 1), round(-u, 1), [round(v, 1) for p in q for v in p], [n, diep, steeg, None if van is None else round(g.H-van, 1), None if tot is None else round(g.H-tot, 1), half])


def zijtanden(g, x0, x1, y0, y1, begin, steek, b, n):
    """Tanden om de hoek, langs de linkerkant: de eerste begint `begin` achter de voorkant."""
    for i in range(n): a = begin+steek*i; g.vlak((x0, y0, x1, y1), -a, a+b)


def trigliefplan(g, p0, p1, y0, y1, basis, dik, om=0):
    """Een triglief met twee hele en twee halve groeven; met om=1 langs de linkerkant (p is dan de afstand voor de muur, basis een x)."""
    b = (p1-p0)/6; q = [(0, -.4), (0, .3*dik), (.5, dik), (1.5, dik), (2, .15*dik), (2.5, dik), (3.5, dik), (4, .15*dik), (4.5, dik), (5.5, dik), (6, .3*dik), (6, -.4)]
    staand(g, [(basis-w, p0+b*t) if om else (p0+b*t, basis+w) for t, w in q], y0, y1)


def rakend(g, x1, y1, s, banden, sx, sima, onder, U, veld, zak):
    """De linkerhelft van een fronton. De lijn onder de sima gaat door (x1, y1) met helling s; `banden` lopen onderaan dood op de hoogte `onder`, de sima begint haaks op sx."""
    k = lambda x: y1+s*(x1-x); b = leden(banden); L, w = b[-1]; xa = x1-(onder-y1)/s; e = math.cos(math.atan(s))
    g.lijst([(xa, onder), (x1, y1)], [(u-L, v) for u, v in b], U, 4, N, zak); g.lijst([(sx, k(sx)), (x1, y1)], leden(sima, w), U, 7, N, zak)
    g.vlak([(xa+L/e/s-1, onder), (x1, onder), (x1, y1+L/e-1)], U+veld, zak)


def spiraal(x, y, r, kant=1, begin=90, slag=3.1, n=None):
    """Een Ionische voluut: elke winding ligt dichter bij de vorige."""
    f = [1, .885, .785, .7, .635, .52, .435, .385, .35, .27, .215, .185, .165, .15]; n = n or round(26*slag); uit = []
    for i in range(n+1): t = 4*slag*i/n; k = min(int(t), 12); q = r*(f[k]+(f[k+1]-f[k])*(t-k)); a = math.radians(begin-kant*90*t); uit.append((x+q*math.cos(a), y-q*math.sin(a)))
    return uit


def ionisch_(g, c, u, top, dv, yv, r, zak, F, rt, onder, half=0, dik=None, eieren=7):
    """Ionisch kapiteel: twee voluten (middens dv uit de as, op hoogte yv, straal r) aan een doorhangend kanaal, erachter het kussen en daaronder een eierlijst.
    `F` is de afstand van de voorkant tot de as, `zak` de onderkant van het kanaal in het midden, rt de straal van de schacht en `onder` de onderkant van de eierlijst."""
    d = dik or r*.13; U = u+F; P = lambda x: min(x, c) if half else x; ch = [(c-dv, top), (P(c+dv), top)]; t = r*.62
    laag_ = vloei([(c-dv, yv-r*.635), (c-dv*.55, yv-r*.6+(zak-yv+r*.6)*.45), (c, zak)], 6); vorm = [Point(c-dv, yv).buffer(r*.97, quad_segs=14), Polygon([*ch, *([] if half else [(2*c-x, y) for x, y in laag_][:-1]), *laag_[::-1]]).buffer(0)]
    if not half: vorm.append(Point(c+dv, yv).buffer(r*.97, quad_segs=14))
    v = unary_union(vorm).buffer(0); v = v.intersection(box(0, 0, c, 9e3)) if half else v
    g.vlak(v, U-d*.7, -(U-d*.7-t)); g.vlak(v, u-F+d*.7+t, F-u-d*.7)
    for s in (-1, 1)[:1 if half else 2]:
        x = c+s*dv; g.zet(N, 7, round(x, 1), round(g.H-yv, 1), [round(w, 1) for q in [(0, -U+t), (r*.9, -U+t), (r*.86, -U+t*1.3), (r*.7, -u-F*.12), (r*.76, -u-F*.1), (r*.76, -u+F*.1), (r*.7, -u+F*.12), (r*.86, -u+F-t*1.3), (r*.9, -u+F-t), (0, -u+F-t)] for w in q])
        eind = c if s < 0 else c+.01
        steel(g, [(eind, top+d*.5), *spiraal(x, yv, r-d*.5, s, 90)], d*.5, d*.36, U-d*.7, 1.6); steel(g, [(eind, zak-d*.3), *[(c+(q-c)*-s, y-d*.3) for q, y in laag_[::-1][1:]]], d*.42, d*.42, U-d*.7, 1.6); g.knop(x, yv, r*.15, f'k{r*.13:.2f}+{r*.12:.2f} r.1', U-d*.7)
    h = onder-zak; R = rt*1.24; rond_(g, c, [(rt, onder), (rt*1.03, onder), *[(rt*1.03+(R-rt*1.03)*math.sin(math.pi*i/12), onder-h*.86*(1-math.cos(math.pi*i/12))) for i in range(1, 7)], (R, zak), (R*.7, zak-r*.2)], u, half)
    for i in range(eieren):
        a = (i-(eieren-1)/2)*17; q = math.radians(a)
        if half and a > -1: continue
        bol(g, c+R*.97*math.sin(q), onder-h*.42, rt*.125*max(.5, math.cos(q)), h*.4, h*.42, hoog=rt*.15, uit=u+R*.93*math.cos(q))


def groefplan(c, u, R, n, diep, steeg, s=1.):
    """De plattegrond van een gecanneleerde schacht; `s` maakt de groeven smaller en ondieper, voor de ronde uiteinden."""
    W = math.pi/n*(1-steeg); q = []
    for k in range(n):
        for m in range(9): a = -math.pi/2-2*math.pi*k/n+math.cos(math.pi*m/8)*W*s; r = R*(1-diep*math.sin(math.pi*m/8)*s); q.append((c+r*math.cos(a), -u+r*math.sin(a)))
    return Polygon(q).buffer(0)


def hoekom(g, c, u, h, doe, spiegel=0):
    """Teken met de as op x = 0 (uit = 0) en draai het h graden om de staande as c; met spiegel=1 eerst links en rechts verwisseld."""
    i = len(g.b.d); g.samen(doe); s = g.b.d[i:]; del g.b.d[i:]; m = om_as(c, u, h)
    if spiegel: m = [-v if j % 4 == 0 else v for j, v in enumerate(m)]
    g.b.d.append({'g': json.loads(json.dumps(s)), 'm': m})


def acanthusveld(b, h, cel, half=0, lobben=5):
    """Een acanthusblad als boetseerwerk: voet op (0, 0), top op (0, -h)."""
    k = Klei((-b/2-2, -h-2, (cel*.5 if half else b/2+2), 1), cel); half and k.beperk(box(-b, -h-3, cel*.4, 3))
    for i in range(lobben):
        t = i/(lobben-1); y = -h*(.02+.8*t); l = b*(.47-.06*t-.12*t*t); a = math.radians(64-38*t)
        for s in (-1, 1):
            for w, f, z in ((0, 1, 1), (-22, .8, .84), (22, .76, .88)): e = a+math.radians(w); k.blad([(s*b*.03, y), (s*(b*.03+l*f*.55*math.sin(e)), y-l*f*.62*math.cos(e)), (s*(b*.03+l*f*math.sin(e)), max(y-l*f*1.05*math.cos(e), -h))], b*.17*z, b*.13*z, .5, b*.03, .6)
    k.streng([(0, 0), (0, -h*.94)], b*.17, b*.15, 0, b*.1); [k.groef([(s*b*.055, 0), (s*b*.04, -h*.85)], b*.05, b*.05, .6, 0) for s in (-1, 1)]; return k


def bladtop(f, b, h, r, tip, cel, half=0):
    """De omgekrulde top van een acanthusblad: een waaier van ribben die naar voren en omlaag buigt."""
    k = Klei((-b*.42, -h*1.03, .4 if half else b*.42, -h*.83), cel*.75); half and k.beperk(box(-b, -h*1.1, .2, 0))
    for i in range(-3, 4): k.streng(vloei([(i*b*.04, -h*1.015), (i*b*.085, -h*.955), (i*b*.108, -h*(.862+abs(i)*.017))], 4), b*.115, tip*.42, tip*.12, b*.05)
    k.klaar(f, 0, N, .4, [(r-tip*.1, -h*1.03), (r+tip*.45, -h*.995), (r+tip*.8, -h*.95), (r+tip*.86, -h*.9), (r+tip*.62, -h*.83)])


def korinth(g, c, u, onder, kx, kz, half=0, cel=1.2, boven=1257, laag=1303):
    """Korinthisch kapiteel in de maten van fig. 5b (as op 1040, onderkant op 1350), daarna geschaald: twee rijen acanthusbladen, stengels met hoekvoluten en binnenvoluten, en een ingezwenkte dekplaat."""
    w = Bouw(); w.X = 9e3; q = Gevel(w, 1350)
    rond_(q, 0, [(64, 1350), (66, 1320), (70, 1280), (77, 1235), (84, 1212), (90, 1203), (90, 1197)], 0, -1 if half else 0)
    def rij(hoogte, breed, hoeken, dr, tip):
        for h_ in hoeken:
            snee = half and h_ in (0, 180); b2 = Bouw(); b2.X = 9e3; f = Gevel(b2, 0); acanthusveld(breed, hoogte, cel, snee).klaar(f, 0, N, .5, dr)
            bladtop(f, breed, hoogte, dr[0][0], tip, cel, snee); w.d.append({'g': b2.d, 'm': [1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0] if snee and h_ == 180 else om_as(0, 0, h_)})
    H1, H2 = 1350-boven, 1350-laag; alle = lambda l: [h for h in l if not half or -180 <= h <= 0 or h == 180]
    rij(H1, 58, alle([0, -45, -90, -135, 180, 45, 90, 135]), [(101, -H1), (95, -H1*.94), (86, -H1*.84), (78, -H1*.68), (73, -H1*.45), (69, 0)], 16)
    rij(H2, 50, alle([-22.5, -67.5, -112.5, -157.5, 22.5, 67.5, 112.5, 157.5]), [(90, -H2), (85, -H2*.92), (79, -H2*.76), (75, -H2*.5), (72, 0)], 14)
    # Stengels en voluten per zijde: de buitenste draaien naar de hoek van de dekplaat.
    for F in ((0, -90, 180) if half else (0, -90, 90, 180)):
        for s in (-1, 1):
            if half and (F == 0 and s > 0 or F == 180 and s < 0): continue
            a0 = min(boven+16, 1290)
            def buiten(s=s): krul(q, s*52, 1219, 17, s, 90, 1.9, .42, vloei([(s*4, a0), (s*3, 1248), (s*9, 1222), (s*24, 1207), (s*38, 1202.6)], 4), 0, N); q.knop(s*52, 1219, 14, 'k2+2 r9', -6)
            def binnen(s=s): steel(q, [(s*33, 1296), (s*33, 1282), (s*32.4, 1262)], 5, 8, 74, 1.1); bol(q, s*32.4, 1258, 12.6, 4, 5, hoog=11, uit=75); bloemblad(q, s*30, 1262, 44, 17, s*38, 8, 82, .3); bloemblad(q, s*36, 1262, 32, 14, -s*34, 7, 82, .3); krul(q, s*14, 1219, 12, -s, 90, 1.7, .42, vloei([(s*32, a0), (s*31, 1244), (s*27, 1222), (s*21, 1211)], 4), 84, N); bloemblad(q, s*36, 1254, 30, 15, -s*8, 7, 80, .4); bloemblad(q, s*28, 1254, 26, 11, s*22, 6, 81, .4)
            i = len(w.d); q.samen(buiten); d = w.d[i:]; del w.d[i:]
            r = math.radians(F); px, pu = s*35, 80; X, U_ = px*math.cos(r)+pu*math.sin(r), pu*math.cos(r)-px*math.sin(r); w.d.append({'g': d, 'm': om_as(X, U_, F+s*21)})
            hoekom(q, 0, 0, F, binnen)
    if cel < 1.5:
        for F in ((0, -90) if half else (0, -90, 90, 180)): hoekom(q, 0, 0, F, lambda F=F: [bol(q, x, 1178, 3.6, 4.6, 5, hoog=4.4, uit=90+29*(x/98)**2+8.4) for x in reeks(-104, 11.4, 9 if half and not F else 19)]+[bloemblad(q, x, 1196, 11.4, 8.6, 0, 3.4, 88+29*(x/98)**2, .8, N, .45) for x in reeks(-91, 13, 7 if half and not F else 15)])
    # Dekplaat met holle zijden, een eierlijst en in het midden een bloem.
    A, ch, mid = 119, 21, 90; kwart = [(-(A-ch)*(1-i/8), A-(A-mid)*(1-(1-i/8)**2)) for i in range(9)]; links = [(x, y) for x, y in kwart[::-1]]+[(-A, A-ch)]+[(-y, -x) for x, y in kwart[1:]]
    links += [(x, -y) for x, y in links[::-1][1:]]; vol = Polygon([(x, -y) for x, y in links]+[(-x, -y) for x, y in links[::-1][1:-1]]).buffer(0); vol = vol.intersection(box(-999, -999, 0, 999)) if half else vol
    prof = [(0, 0), (12, 0), (12, 1.6), (14, 1.6), *[(14+11*(1-math.cos(t)), 1.6+11*math.sin(t)) for t in (math.pi*i/10 for i in range(1, 6))]]; weg = [(x, -y) for x, y in links]+([] if half else [(-x, -y) for x, y in links[::-1][1:-1]])
    w.d.append([N, 5, [round(v, 1) for p in weg for v in p], 0 if half else 1, [round(v, 1) for p in [*[(o, 1350-1197+z) for z, o in prof], (-6, 1350-1172), (-6, 1350-1197)] for v in p]]); [w.d.append([N, 2, 1350-1197, 1350-1172, rond(p)]) for p in delen(vol.buffer(-3))]
    for F in ((0, -90) if half else (0, -90, 90, 180)):
        if half and F == 0: hoekom(q, 0, 0, 0, lambda: [bol(q, -5, 1185, 5, 9, 9, hoog=9, uit=mid+1), bol(q, -3, 1185, 3, 4, 4, hoog=12, uit=mid+3)])
        else: hoekom(q, 0, 0, F, lambda: bloem(q, 0, 1185, 12, 6, mid+2, N, 2))
    g.b.d.append({'g': w.d, 'm': [round(kx, 4), 0, 0, round(c, 1), 0, round(kx, 4), 0, round(-u, 1), 0, 0, round(kz, 4), round(g.H-onder, 1)]})


def leeuwenkop(g, cx, cy, k, uit=0, open_=0, cel=.8, drager=None):
    """Een leeuwenkop van voren, 66k breed en 52k hoog, met lokken eromheen; (cx, cy) is de neusbrug."""
    z = Klei((cx-35*k, cy-28*k, cx+35*k, cy+28*k), cel); P = lambda x, y: (cx+x*k, cy+y*k); B = lambda x, y, a, b, *r: z.bult(*P(x, y), a*k, b*k, *[v*k if i == 0 else v for i, v in enumerate(r)])
    z.bol(*P(0, 0), 31*k, 25*k, 8*k, 0, 3*k, .4)
    for ring, n, r0, r1, top in ((0, 24, .66, 1.05, 11), (1, 19, .5, .84, 14)):
        for i in range(n):
            a = 2*math.pi*(i+.5*ring)/n; b = lambda t, d: P(33*t*math.sin(a+d), -26*t*math.cos(a+d)); s = 1 if math.sin(a) > 0 else -1; z.streng(vloei([b(r0, 0), b((r0+r1)/2, s*.09), b(r1-.05, s*.02), b(r1-.02, -s*.09)], 4), 6.4*k, top*k, (top-6)*k, 2.6*k)
    z.vorm(Polygon(vloei([P(*p) for p in ((0, -19), (11, -17), (18, -9), (19, 1), (15, 11), (12, 18), (6, 23), (0, 24), (-6, 23), (-12, 18), (-15, 11), (-19, 1), (-18, -9), (-11, -17), (0, -19))], 4)).buffer(0), 20*k, 12*k, 11*k)
    for s in (-1, 1):
        B(s*9, -6, 8.4, 5.6, -5); B(s*9, -5.4, 4.2, 3, 4); z.rug([P(s*3.6, -9), P(s*9, -13), P(s*17, -11)], 6*k, 4*k); z.groef([P(s*4.4, -4.6), P(s*8.6, -8.2), P(s*14, -5.6)], 1.9*k, 2.4*k).groef([P(s*4.8, -4.2), P(s*9, -2.4), P(s*14, -5)], 1.6*k, 1.8*k)
        B(s*7, 12, 9.5, 7, 6); z.groef([P(s*4, 2), P(s*9, 5), P(s*15, 14)], 2.2*k, 2*k)
    z.rug([P(0, -14), P(0, -4), P(0, 5)], 9*k, 5*k, 12*k); B(0, 6.5, 7, 4.4, 4.4); z.groef([P(-5, 9.6), P(0, 11), P(5, 9.6)], 2.2*k, 3*k).groef([P(0, 10), P(0, 17)], 1.8*k, 3*k)
    if open_: z.h = np.where(z.masker(Polygon([P(*p) for p in ((-13, 16), (-6, 18.4), (0, 17), (6, 18.4), (13, 16), (9, 24), (4, 26.4), (-4, 26.4), (-9, 24))])) > 0, np.minimum(z.h, 7*k), z.h); z.bol(*P(0, 22), 5*k, 4.4*k, 12*k)
    else: z.groef([P(-13, 15.6), P(-7, 18.6), P(0, 17.4), P(7, 18.6), P(13, 15.6)], 3*k, 5*k, .6, 0)
    z.klaar(g, uit, N, .5, drager)


def bladlijst(g, x0, x1, y0, y1, midden, steek, lid, uit, cel=.7):
    """Een bladlijst op een ojief: hartvormige bladen met een pijl ertussen."""
    k = Klei((x0, y0-1, x1, y1+1), cel).beperk(box(x0, y0, x1, y1)); h = y1-y0; s = steek
    for x in midden:
        k.streng(vloei([(x-.43*s, y1+1), (x-.33*s, y0+.62*h), (x-.24*s, y0+.24*h), (x, y0+.07*h), (x+.24*s, y0+.24*h), (x+.33*s, y0+.62*h), (x+.43*s, y1+1)], 4), max(1.8, .13*s), .17*s).blad([(x, y0+.22*h), (x, y1+1)], .3*s, .19*s, 0, .05*s, .6)
        k.blad([(x+.5*s, y0-1), (x+.5*s, y1+1)], .26*s, .16*s, 0, .04*s, .4)
    k.klaar(g, 0, N, .4, [(u, y1-l) for l, u in reversed(leden(lid, uit))])


def reeks(a, d, n): return [a+d*i for i in range(n)]


# ---- Tempelfronten ----
def fig_1a(g):
    # 1a: Dorisch; gegroefde zuilen zonder voet, een fries met trigliefen en een fronton.
    c, c2, X = 118.5, 237.5, 237.5; u = -25.5
    grond(g, 86, X, 745, 12, 64)
    for a, h in ((c, 0), (c2, -1)):
        schacht_(g, a, 745, 485, 25.5, 20.7, u, half=h); rond_(g, a, [(20, 485), (20, 484)], u, h); schacht_(g, a, 484, 479, 20.7, 20.6, u, half=h, bol_=0); rond_(g, a, [(20.6, 479), (21.6, 479), (21.6, 478), (20.8, 478), (22, 477.6), (22, 476.8), (21.2, 476.8), (22.6, 476.4), (24.6, 474.6), (26.6, 472), (27.6, 470)], u, h)
        g.vlak((a-28, 460, a if h else a+28, 470), u+28, 28-u)
    lijn_(g, 93, X, [(93, 460), (93, 427), (90, 427), (90, 424), (94, 424), (94, 391), (91, 391), (91, 388), (92, 388), (92, 380.6), (74.4, 380.6), (74.4, 371), (73.4, 371), (73.4, 368)], 0, 51)
    for x0, x1 in ((91, 117), (152, 177.5), (212, 237.5)):
        trigliefplan(g, x0, x1, 391, 424, -1, 3.4); g.vlak((x0, 427, x1, 429), 2.6, 0); druppels(g, x0, x1, 429, 431, 6, 1.6, 1.4)
    trigliefplan(g, 2, -24, 391, 424, 94, 3.4, 1)
    for x0 in (91, 121.6, 152, 182, 212): g.vlak((x0, 383.6, x0+25.5, 388), 17.4, 0); druppels(g, x0, x0+25.5, 388, 389.4, 6, 15.6, 1.5)
    for d in (2, 32): g.vlak((75.6, 383.6, 93, 388), -d+3, d+22)
    rakend(g, X, 331.4, .2255, 'r8.8+17 r3.9+2', 75.4, 'k6.6+4.6 r2.9+1', 368, 0, -1, 51)
    g.vlak((71, 353.6, 95, 361), 18, 51); g.samen(lambda: [bol(g, 66, 366, 4.4, 4.4, hoog=5, uit=20), bol(g, 63.6, 367.6, 2.6, 2.2, hoog=8, uit=20)])


def fig_2a(g):
    # 2a: Ionisch met een Attische voet; het fronton breekt rechts af.
    c, c2 = 289.5, 453; u = -27; X = c2
    grond(g, 247, X, 743.6, 14, 68)
    for a, h in ((c, 0), (c2, -1)):
        rond_(g, a, [(34, 743.6), (36.6, 743), (38, 740.3), (36.6, 737.4), (32, 737), (32, 735.6), (30.4, 733), (30.4, 730.6), (32, 728), (33, 728), (33, 726.4), (34.2, 725.6), (33.4, 724), (34.2, 722.6), (33.2, 721), (33.8, 719.8), (32.6, 718.4), (33, 717.4), (32, 716), (30, 716), (30, 715), (27.4, 712.4), (26.6, 708)], u, h)
        schacht_(g, a, 708, 351, 26.5, 23.4, u, 24, .1, .24, 707, 353, h); ionisch_(g, a, u, 325.4, 24.3, 343, 15.6, 334, 27, 23.4, 351, h); g.kroon(a-26, a if h else a+26, 325.4, 'r.6 k2.8+2.4', u+26, None, 26-u, N, 0, 2, 0 if h else 2)
    lijn_(g, 262.5, X, [(262.5, 322), (262.5, 282), (261.6, 282), (260.4, 280), (258, 278.6), (257.6, 277.5), (257, 277.5), (257, 273), (261, 273), (261, 231), (243, 230.6), (240, 232.6), (236.5, 232.6), (236.5, 222), (236, 222), (236, 218)], 0, 54)
    rakend(g, 388, 173.5, .276, 'r9.5+23 r3.5+1.4 r2.6+1.2', 234, 'k10.5+7 r2+1', 218, 0, .6, 54)


def fig_3a(g):
    # 3a: Ionisch met tanden en een versierde sima.
    c, c2 = 495.6, 648; u = -25.6; X = c2
    grond(g, 458, X, 741, 14, 68)
    for a, h in ((c, 0), (c2, -1)):
        g.vlak((a-31, 728, a if h else a+31, 741), u+31, 31-u); rond_(g, a, [(29, 728), (31, 727.6), (31, 725.4), (28.4, 724.8), (27.6, 723), (28.6, 721.2), (30.4, 720.8), (29.6, 719.8), (30.4, 718.8), (28.6, 718), (27.8, 716.4), (28.8, 714.8), (30.4, 714.4), (30.4, 712.4), (31.8, 711.6), (32.6, 709), (31.6, 706.4), (29.4, 706), (29.4, 705), (28, 703), (27.4, 700)], u, h)
        schacht_(g, a, 700, 292, 27.4, 22.4, u, 24, .1, .24, 699, 294, h); ionisch_(g, a, u, 275.4, 23.6, 287.5, 11.6, 281, 25, 22.4, 292, h); g.kroon(a-24, a if h else a+24, 275.4, 'r1 k3.6+2.4 r.6', u+24, None, 24-u, N, 0, 2, 0 if h else 2)
    lijn_(g, 473, X, [(473, 270), (473, 260), (471.5, 260), (471.5, 249.5), (470, 249.5), (470, 238), (469, 237.5), (468, 235), (464.4, 232.6), (464, 231), (463, 231), (463, 227), (470, 227), (470, 197), (469, 197), (468, 194), (464.4, 191), (463, 189), (457, 189), (457, 180), (451, 180), (449.4, 177), (449, 173), (441, 173), (440, 174.5), (436.5, 174.5), (436.5, 167), (435, 167), (435, 164.6), (433.6, 164.6), (433.4, 162), (432, 158), (428.6, 153), (426.4, 149.5), (426, 149.5), (426, 147)], -3, 50)
    g.vlak((452, 180, 465, 189), 18, -10); g.tanden(471, 647.6, 180, 189, 17, 13, 5, .52); zijtanden(g, 452, 457, 180, 189, -18, 13, 13, 1); zijtanden(g, 452, 457, 180, 189, 1, 10.55, 5.5, 4)
    eierveld(g, 466, 494, 189.4, 196.6, reeks(471, 7.4, 4), reeks(474.7, 7.4, 3), 'k7.2+6', 1, .5); eierveld(g, 466, 494, 231.4, 237.4, reeks(471, 6, 5), reeks(474, 6, 4), 'k6+5.4', 1, .5); i = len(g.b.d); anthemion(g, 437, 494, 150.4, 161.6, 4, 0); scheef(g, i, 162, 36, 149.5, 43)


def fig_4(g):
    # 4: Korinthisch, naar een Grieks rondgebouw: een rij palmetten als kroon, kleine tanden en een hoog kapiteel met een gegroefde hals.
    c, c2 = 692.6, 853.6; u = -25; X = c2
    grond(g, 650, X, 739, 14, 68)
    for a, h in ((c, 0), (c2, -1)):
        rond_(g, a, [(34, 739), (37, 738.4), (38.4, 735.6), (37, 732.6), (33, 732), (33, 731), (31, 729.6), (31.4, 727.6), (33, 727), (33.4, 724.6), (32, 722.4), (29, 722), (29, 720.6), (27, 718.6), (26, 714)], u, h)
        schacht_(g, a, 714, 304, 25.8, 21.6, u, 24, .1, .24, 713, 306, h); rond_(g, a, [(21.6, 304), (23.4, 304), (24, 302), (23.4, 300), (21.6, 300)], u, h); schacht_(g, a, 300, 290, 21.8, 22, u, 24, .1, .24, None, 291, h, 0); rond_(g, a, [(22, 290), (24.6, 290), (24.6, 288), (22, 288)], u, h)
        korinth(g, a, u, 288, .305, .343, h, 2.6, 1286, 1322)
    lijn_(g, 669, X, [(669, 227), (669, 216.5), (668.5, 216.5), (668.5, 204.5), (668, 204.5), (668, 191.5), (667.4, 191.5), (666.6, 189), (664, 187.4), (663, 185.6), (663, 183), (666.5, 183), (666.5, 150)], -2.5, 50)
    lijn_(g, 666.5, 838, [(666.5, 150), (666, 149.5), (665, 146.6), (662, 143.5), (661, 143.5)], 0, 50); lijn_(g, 666.5, 833, [(661, 143.6), (661, 131)], 0, 50); lijn_(g, 666.5, 829, [(656, 131), (655.4, 128), (651, 126), (650, 123.5), (650, 121)], 0, 50)
    lijn_(g, 666.5, 815, [(650, 121.2), (634, 123), (633, 125), (630, 125), (630, 114)], 0, 50); lijn_(g, 666.5, 808, [(628.6, 114), (628.6, 111), (627.4, 111), (627.4, 107)], 0, 50)
    g.tanden(657, 831, 131, 143, 13, 5.5, 4, .5); zijtanden(g, 657, 661, 131, 143, 4, 13.4, 6.7, 3)
    A = [645.2, 663.4, 681.8, 700, 718.4, 736.8, 755, 773.4, 791.8]; v = Polygon([(628, 107.4), (803, 107.4), (803, 103)]+[p for x in A[::-1] for p in ((x+3.4, 98), (x-3.4, 98), (x-9.2, 105.6))]+[(633, 98), (628, 98)]).buffer(-.6).buffer(.6).union(unary_union([Polygon([(x+5.6*math.sin(i*math.pi/12), 95-7.4*math.cos(i*math.pi/12)) for i in range(24)]) for x in A])); g.vlak(v, 39, -34.6)
    for x in A: palmet(g, x, 103.6, 12, 16, 7, 39)
    hoekom(g, 630, 37, 45, lambda: palmet(g, 0, 103.6, 12, 16, 7, 0))


MOD = [(908, 839.4), (884, 839.4), (860, 840), (846, 840.6), (836, 839.6), (829, 842.6), (825.6, 849.6), (828, 856), (834.6, 859), (840, 857.6), (841.4, 864.6), (846.6, 865.4), (848.4, 860), (856, 857.4), (872, 862), (884, 865.6), (897, 866), (905, 861.4), (908, 856)]


def modillon(g, x0, x1, e0, y0, k, vol=1):
    """Een modillon van voren: het silhouet van fig. 5b (afstand voor de band en hoogte), geschaald met k en over de breedte doorgetrokken."""
    g.zet(N, 1, round(x0, 1), round(x1, 1), [round(v, 1) for x, y in vloei([*MOD, MOD[0]], 2)[:-1] for v in (-e0-(908-x)*k, g.H-y0-(y-839.4)*k)])


def fig_5a(g):
    # 5a: Korinthisch met modillons, tanden en een versierde band; het ornament is alleen links uitgewerkt.
    c, c2 = 899.5, 1036; u = -24.5; X = c2
    grond(g, 855, X, 738, 14, 68)
    for a, h in ((c, 0), (c2, -1)):
        g.vlak((a-36, 729, a if h else a+36, 738), u+36, 36-u); rond_(g, a, [(34, 729), (36, 728.4), (36.8, 725.6), (35.4, 723), (32, 722.6), (32, 721.6), (30.6, 720), (31.6, 718.6), (31.6, 717.6), (30.4, 717), (31.6, 716.4), (31, 714.6), (32, 713.8), (32.4, 712.4), (31.6, 711), (29, 710.6), (29, 709.6), (28, 708), (27.6, 704)], u, h)
        schacht_(g, a, 704, 279, 27.6, 23.6, u, 24, .1, .24, 703, 281, h); rond_(g, a, [(23.6, 279), (25, 279), (26.6, 277.4), (26, 275), (23, 275)], u, h); korinth(g, a, u, 275, .294, .331, h, 2.6)
    lijn_(g, 876, X, [(876, 215.6), (876, 211), (875, 211), (875, 209.4), (874.4, 209.4), (874.4, 207), (875, 207), (875, 199.6), (874.4, 199.6), (873.6, 198), (873.4, 196.4), (873.5, 196), (873.5, 186), (873, 186), (872.4, 184), (869.8, 182.6), (869, 180.6), (869, 179.4), (875, 179.4), (875, 142)], -1, 50)
    lijn_(g, 875, X, [(875, 142), (874.4, 141), (873, 138.6), (871, 137), (868, 137), (868, 125), (863, 125), (862, 122), (859, 120), (858, 117.4), (858, 106.8), (833, 106.8), (832, 106), (830, 106), (830, 99), (829, 99), (829, 96), (828.6, 96), (826, 93.6), (825, 91.4), (823, 89.6), (819.4, 86.4), (817.6, 84), (817, 84), (817, 81)], 0, 50)
    n = 17; g.tanden(864, 864+10.1*(n-1)+6.8, 125, 137, n, 7, 4, .67); zijtanden(g, 864, 868, 125, 137, -4, 10.1, 6.8, 4)
    for x0, x1 in ((859, 872), (892, 906.4), (925.4, 940.4), (960, 975), (994, 1008.6), (1028, X)): modillon(g, x0, x1, 17, 107, .31)
    for d in (2, 36): g.vlak([(858-(908-x)*.31, 107+(y-839.4)*.31) for x, y in MOD], -d, d+14)
    g.pijpen((834, 99.4, 900, 106), 16, 45, 1, .24); eierveld(g, 872, 899, 137.2, 141.8, reeks(876, 4.8, 5), reeks(878.4, 4.8, 5), 'k4.6+3.4', .8, .5); eierveld(g, 870, 899, 180.8, 185.8, reeks(874, 5, 5), reeks(876.5, 5, 5), 'k5+3.8', 1.8, .5); g.samen(lambda: rankwerk(g, 876, 899, 200, 206.6, 3, .4)); eierveld(g, 862, 899, 118, 124.6, reeks(867, 6.6, 5), reeks(870.3, 6.6, 5), 'k6.6+5', 12, .5); g.samen(lambda: leeuw(g, 898, 87, 4.6, 50))



# ---- Details op grote schaal ----
def antefix(g, x, uit, half=0):
    """Een staande palmet van elf bladen boven twee voluten, met de voet waar hij op staat."""
    k = Klei((x-26, 777, x+(.4 if half else 26), 843), .8); half and k.beperk(box(x-30, 770, x+.2, 850)); v = [(-18, 832), (-20, 811), (-18, 800), (-13, 788), (-5, 780.4), (0, 779.4), (5, 780.4), (13, 788), (18, 800), (20, 811), (18, 832)]
    g.vlak(Polygon([(x+(min(a, 0) if half else a), y) for a, y in [(-24, 842), (-22.6, 834), *v, (22.6, 834), (24.4, 842)]]).buffer(0), uit, 6-uit)
    for a, l in ((0, 28), (18, 27), (35, 26), (54, 23), (74, 20.6), (95, 18.4)):
        for s in ((-1, 1) if a else (1,)): q = math.radians(a*s); P = lambda t: (x+t*math.sin(q), 807-t*math.cos(q)); k.blad([P(3), P(l)], 6.6, 5, 0, 1.2, .72)
    for s in (-1, 1): k.streng([(x+s*20, 833), (x+s*13, 831.4), (x+s*7, 828.6), *voluut(x+s*11.7, 819.5, 8.4, -s, 0 if s < 0 else 180, 1.7)], 3.6, 4.6, 1, 2.2).bol(x+s*11.7, 819.5, 2.2, 2.2, 5)
    k.vorm(Polygon([(x-22, 834), (x-14, 831.6), (x-4, 826), (x, 821), (x+4, 826), (x+14, 831.6), (x+22, 834)]), 1.6, 2).klaar(g, uit, N, .4)


def dakvlak_(g, x, y0, u0, graden, doe):
    """Teken een hellend dakvlak plat: x langs de goot, y negatief langs de helling omhoog; (y0, u0) is de goot."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, 0)); a = math.radians(graden); c, s = round(math.cos(a), 5), round(math.sin(a), 5); g.b.d.append({'g': w.d, 'm': [1, 0, 0, x, 0, s, c, -u0, 0, -c, s, round(g.H-y0, 1)]})


def fig_1b(g):
    # 1b, boven: de hoek van het Dorische hoofdgestel met dakpannen, een leeuwenkop en palmetten op de goot.
    X = 360; D = 46
    lijn_(g, 175, X, [(174, 929.5), (174, 915.5), (102, 915.5), (102, 908), (98, 908), (98, 863), (96.6, 860.4), (93, 858.6), (91, 857), (82, 857), (82, 843)], 0, D)
    parels(g, [(99, 861.6), (X, 861.6)], 11.7, 1.3, 77.4, .36); parels(g, [(93, 858.6), (X, 858.6)], 11.7, 1.3, 82.4, .36)
    g.vlak([(102, 915), (160, 915), (103, 926)], -6, D-4)
    for x, y in ((103.4, 926), (131, 920.6), (159, 915.4)): g.vlak([(x, y), (x+8.6, y-1.7), (x+9, y+1.7), (x+.4, y+3.4)], -8, D-6)
    for x in reeks(179.2, 18.9, 10): bloemblad(g, x, 915.8, 8.6, 5, 180, 2.2, 1, .5); bloemblad(g, x, 924.6, 8, 2.6, 0, 1.4, 1, .6)
    for x in reeks(188.6, 18.9, 9): bloemblad(g, x, 924.6, 8.6, 5.4, 0, 2.2, 1, .4); bloemblad(g, x, 916, 5, 2.2, 180, 1.2, 1, .4)
    g.vlak((281, 915.6, 307, 925), 4.2, 0); staven(g, unary_union([LineString(v).buffer(.6, cap_style=3) for v in ([(282, 923.6), (282, 917), (299, 917), (299, 923.6), (306, 923.6), (306, 917), (302.4, 917), (302.4, 920.4)], [(285, 923.6), (295.6, 923.6), (295.6, 920), (285.4, 920)], [(288, 918.6), (293, 918.6)])]), 4.2, 1.1, N)
    parels(g, [(175, 926.6), (X, 926.6)], 18.6, 1.4, 1, .4); parels(g, [(174, 929), (X, 929)], 3.2, .9, 1, .3)
    # Dakvlak: vlakke pannen met een opstaande dekpan op de naad.
    def dak(w):
        k = 1/math.sin(math.radians(30)); L = 83*k; w.vlak((82, -L, X, 0), 0, 6); j = [(843-y)*k for y in (820, 798.6, 776.6)]
        for a, e, u in ((0, j[0], 2.4), (j[0]-3, j[1], 4.2), (j[1]-3, j[2], 6), (j[2]-3, L, 7.8)):
            w.vlak((257, -e, X, -a), u, 0)
            for q in ([(298.6, 0), (298.6, u+2.4), (314.6, u+12), (314.6, 0)], [(330.6, 0), (330.6, u+2.4), (314.6, u+12), (314.6, 0)]): staand(w, q, -e if e < L else -L, -a-(30 if not a else 0))
    dakvlak_(g, 0, 843, 78, 30, dak)
    g.vlak((82, 780, 257, 843), 70, -40); antefix(g, 232.5, 88); antefix(g, 359.6, 88, 1)
    # De goot op de hoek: de opgaande sima van het fronton, een palmet en de leeuwenkop als spuwer.
    g.vlak((70.4, 760, 82, 813.4), 84, -60); [g.vlak((69.6, y, 76.4, y+1.4), 84.8, -60) or g.vlak((76, y+1, 82, y+2.4), 84.8, -60) for y in (773.4, 795)]; g.vlak((70.4, 805, 118, 808), 88, -50); g.vlak((70.4, 808, 118, 813.4), 90, -50)
    W = [(83, 843), (80.6, 839), (77, 833), (74, 827), (72, 821), (71, 813.4)]; g.kroon(83, 112, 843, [(843-y, 83-x) for x, y in W], 92, None, -50, N, 0, 2, 0)
    k = Klei((71, 812, 112, 844), .7); dr = [(104, 813), (103, 821), (101, 827), (98, 833), (94.4, 839), (92, 844)]
    for x, y, b in ((74.4, 815.4, 4.4), (79, 815.6, 4.6), (84, 817.4, 4.4), (89, 820.6, 4), (92.6, 825.4, 3.8), (94.6, 831, 3.4)): k.blad([(85.6+(x-85.6)*.16, 837+(y-837)*.16), (x, y)], b, 4, 0, 1, .76)
    k.streng([(95, 843), (91.6, 841.8), *voluut(87, 837.6, 4.4, -1, 300, 1.4)], 2.2, 3.4, 1, 1.4).blad(vloei([(101, 843.4), (99, 833), (94, 822), (86, 814.6)], 5), 6, 4.4, 0, 1.2, .5).streng(vloei([(106, 843.4), (104, 830), (99, 820), (92, 814)], 5), 2.4, 3.6).klaar(g, 0, N, .4, dr)
    g.knop(125, 823, 17, 'r20', 76, N, 8); leeuwenkop(g, 125, 822, .7, 96, 1, .7)
    # Het fries: de triglief met zijn deklijst, een meanderband, een regula met druppels en de architraaf.
    g.vlak((281, 929.5, X, 946), -4, D); g.vlak((281, 930, X, 944.5), -1.6, 0); lijn_(g, 174.5, 281, [(174.5, 949), (174.5, 930)], 1.6, D); g.vlak((178, 949, 281, 1093), -5, D)
    b = 17.6; G = [(200.5, 221), (236.5, 256.5)]; V = [poort(a, e, 1094, 957, 950.4) for a, e in (*G, (164, 185.6), (271, 292))]
    trigliefplan(g, 174.5, 281.6, 957, 1093, -4.6, 5); trigliefplan(g, 4, -40, 957, 1093, 179, 4.6, 1)
    for v in [Polygon([(174.5, 949), (281.6, 949), (281.6, 957.4), (174.5, 957.4)]).difference(unary_union(V))]: g.vlak(v, .4, 5, klein=.4)
    g.vlak((174.5, 949, 281.6, 958), -4.4, D)
    lijn_(g, 175, 290.5, [(175, 1260), (175, 1118)], 0, D); lijn_(g, 175, 281, [(167, 1118), (167, 1107)], 0, D); lijn_(g, 175, 300, [(165.5, 1107), (165.5, 1093)], 0, D)
    M = 18.4; y0, y1 = 1095.2, 1104.8; H_ = y1-y0; T = (y1-y0)/6
    staven(g, unary_union([LineString([(167+M*i, y0+.6)]+[(167+M*i+a*M, y0+.6+e*(H_-1.2)) for a, e in ((0, 0), (0, 1), (.62, 1), (.62, .36), (.34, .36), (.34, .68), (.44, .68))]).buffer(.75, cap_style=3) for i in range(7)]+[LineString([(167+M*i+.62*M*0, y0+.6), (167+M*i+M*.86, y0+.6), (167+M*i+M*.86, y1-.6), (167+M*(i+1), y1-.6)]).buffer(.75, cap_style=3) for i in range(7)]), 9.5, 1.4, N)
    for x in reeks(173, 11.9, 10): bloemblad(g, x, 1107.6, 9.4, 5, 180, 2.4, 8, .5)
    for x in reeks(179, 11.9, 9): bloemblad(g, x, 1117.4, 9.4, 5.2, 0, 2.2, 8, .4)
    for x in (171, 180.5, 200, 219.5, 239, 258, 277): g.draai(x, 1123, 4.4, 'p5-1.2', 2)
    for d in (16, 36): g.draai(171, 1123, 4.4, 'p5-1.2', -d)
    # Kapiteel, schacht en stylobaat van de zuil, op de as doorgesneden.
    c, u = 291, -116; g.vlak((160.5, 1260, c, 1305), u+130.5, 130.5-u)
    rond_(g, c, [(94.5, 1366), (94.5, 1356), (96, 1350), (97.4, 1350), (97.4, 1347.6), (96.2, 1347.6), (98.8, 1346), (98.8, 1343.8), (97.6, 1343.8), (101, 1342), (101, 1340), (104, 1339.6), (114, 1328), (122, 1319), (126.4, 1313.6), (128, 1309), (127.4, 1305)], u, -1)
    schacht_(g, c, 1394, 1368.4, 96, 95, u, 20, .055, half=-1, bol_=0); rond_(g, c, [(92.6, 1368.6), (92.6, 1366)], u, -1); schacht_(g, c, 1367, 1352, 95, 94.4, u, 20, .055, half=-1, bol_=0)
    schacht_(g, c, 1449, 1408, 119, 117.6, u, 20, .055, half=-1, bol_=0); g.vlak((161, 1449, c, 1487), u+130, 130-u)


def fig_2b(g):
    # 2b: doorsnede van de kroonlijst en van de lijst onder het fries.
    lijn_(g, 175, 212, [(175, 212), (175, 181), (170, 179), (170, 174), (171, 172), (171, 169), (168, 166), (162, 164), (160, 160), (150, 160), *cirkelboog(150, 199, 39, 95, 152, stap=8), (111, 181), (104, 181), (103, 146), (101, 146), (98, 144), (94.5, 140), (93.5, 136.5), (92, 136.5), (92, 130), (90, 130), (85, 128), (81, 125), (77, 120), (74, 113), (70, 106), (66, 101), (62, 98), (58.5, 98), (58.5, 92)], 0, 44)
    lijn_(g, 180, 214, [(180, 318), (180, 297), (177, 297), (177, 293.5), (171, 291), (166, 286), (165.5, 282), (164, 281), (164, 271), (175.5, 271), (175.5, 232)], 0, 48)


def rank_(k, voluten, stelen, bladen, b=3.4, top=5.4):
    """Rankwerk in een hoogteveld: voluten (x, y, r, kant, begin, slagen, de steel ernaartoe), losse stelen en bladen (voet, top, breedte)."""
    for x, y, r, kant, begin, slag, *aan in voluten: q = voluut(x, y, r-b/2, kant, begin, slag); k.streng([*(vloei([*aan[0], q[0]], 5)[:-1] if aan else ()), *q], b, top, 1.4, b*.62).bol(x, y, b*.75, b*.75, top+.6)
    for w in stelen: k.streng(vloei(w, 5), b*1.1, top, 1.4, b*.8)
    for x0, y0, x1, y1, w in bladen: k.blad([(x0, y0), (x1, y1)], w, top*.92, 0, 1.1, .62)


def fig_3b(g):
    # 3b: het Ionische hoofdgestel met eierlijsten, tanden, een sima met ranken en een leeuwenkop, en het kapiteel.
    X = 651.5; D = 40; f = 540.5
    lijn_(g, f, X, [(f, 1092), (f, 966), (538.6, 966), (538.6, 958), (536, 957), (529, 950), (524, 941), (522, 933), (486, 933), (486, 894), (464, 894), (464, 887), (460.5, 887), (460.5, 883), (462, 883), (462, 876), (459.4, 876), (454, 868), (452, 858.4), (422, 858.4), (414, 861.6), (408.6, 870), (400, 870), (400, 836.5), (397, 836), (394, 831.6), (393, 827), (391, 826), (391, 819.5), (387, 816), (382, 810), (379, 802), (376, 794), (374, 787), (371, 778), (367, 772), (362, 768.5), (357.5, 768), (357.5, 760)], 0, D)
    g.vlak((466, 894, 528.5, 933), 74.5, -40); [g.vlak((a, 894, min(e, X), 933), 74.5, -40) for a, e in ((553, 572), (597, 616), (642, 666))]; g.vlak((528.5, 894, X, 897), 72, -50); zijtanden(g, 466, 490, 894, 933, 6, 44, 22, 1)
    B = f-460; eierveld(g, 462, X, 859, 875.4, reeks(473.5, 27.3, 7), reeks(487, 27.3, 7), 'k17+8', B, .8); parels(g, [(460, 879.6), (X, 879.6)], 13.6, 3.3, f-463, .27); parels(g, [(539, 962), (X, 962)], 15, 3.5, 0, .26)
    eierveld(g, 548, X, 933, 957.4, (562, 591.5, 621.5, 651), (548, 577, 607, 636.5), 'k24.4+15', 3, .8)
    k = Klei((521, 932, 549, 958), .7); [k.streng(vloei([(545, 955), (545-a, 948-h*.4), (541-a*1.1, 940-h*.6), (533-a, 938-h*.4+(a*.4))], 5), 2.6, 4) for a, h in ((0, 0), (3, 4), (6, 8), (9, 10))]; k.blad([(546, 957), (528, 938)], 9, 3.4, 0, 1).klaar(g, 0, N, .4, [(18.5, 933), (16.5, 941), (11.5, 950), (4.5, 957)])
    # Ranken op de sima; het veld volgt het ojief.
    dr = [(f-x, y) for x, y in ((362, 768.5), (367, 772), (371, 778), (374, 787), (376, 794), (379, 802), (382, 810), (387, 816), (391, 820))]; k = Klei((364, 767, X, 821), .85); k.beperk(Polygon([(363, 768.4), (X, 768.4), (X, 819.6), (391, 819.6), (383, 812), (377, 797), (373, 785), (368, 774)]))
    rank_(k, [(390, 803, 10, 1, 0, 1.9, [(400, 818.6), (400.4, 810)]), (438.5, 778, 9.8, -1, 310, 1.9, [(425, 815), (437, 817), (447, 810), (450, 797), (448, 788)]), (434, 801.5, 8.4, 1, 270, 1.8, [(447, 805), (441, 810.6)]), (460, 778, 9.8, 1, 230, 1.9, [(482, 800), (476, 812), (466, 817), (455, 812), (450.6, 800), (452, 788)]), (467.5, 801.5, 8.4, -1, 270, 1.8, [(454, 805), (460, 810.6)]),
              (503, 776, 9.4, 1, 200, 1.8, [(520, 803), (508, 798), (498, 790), (494.6, 783)]), (494, 811.5, 6.6, 1, 180, 1.5, [(489, 796), (486, 803)]), (598, 775, 9.4, -1, 340, 1.8, [(582, 803), (593, 798), (602, 790), (606.4, 782)]), (606.6, 811, 6.6, -1, 0, 1.5, [(611, 797), (614, 804)]), (640, 777, 10, -1, 310, 1.9, [(588, 815), (594, 802), (603, 794), (612, 797), (618, 807), (626, 816), (638, 817), (648, 809), (650.4, 796), (648.4, 787)]), (633, 801, 8.4, 1, 270, 1.8, [(647, 805), (640, 810.6)])],
          [[(400, 818.6), (402, 806), (408, 797.6), (414, 797), (420.6, 804), (423, 818.6)], [(482, 800), (489, 794), (498, 797), (506, 805), (512, 815)]],
          [(381, 794, 370, 771, 7), (382, 793, 379, 770, 7), (383, 793, 389, 771, 7), (385, 793, 398, 778, 7), (386, 794, 401, 789, 6), (430, 795, 417, 774, 8), (430, 795, 424, 773, 6), (430, 797, 416, 784, 6), (430, 798, 419, 792, 5), (446, 796, 448, 786, 6), (470, 794, 483, 774, 8), (470, 794, 476, 773, 6), (471, 796, 484, 784, 6), (471, 797, 481, 792, 5), (455, 796, 452, 786, 6), (496, 789, 484, 773, 7), (500, 793, 508, 786, 6), (515, 806, 502, 812, 6), (514, 808, 504, 818, 6), (604, 788, 612, 772, 7), (600, 793, 590, 784, 6), (584, 806, 597, 812, 6), (585, 808, 596, 818, 6), (628, 795, 617, 776, 8), (628, 796, 624, 773, 6), (629, 798, 616, 787, 6), (408, 797, 409, 787, 6), (413, 797, 420, 791, 5), (645, 796, 649, 786, 5)], 4.6, 8)
    k.klaar(g, 0, N, .45, dr); leeuwenkop(g, 551, 793.4, .97, 2, 0, .8, [(f-370, 765), (f-376, 794), (f-388, 821)])
    # Architraaf in drie banen, met palmetten, eieren en parels eronder.
    lijn_(g, 556, 654, [(556, 1270), (556, 1231.5), (551, 1231.5), (551, 1187.5), (544, 1187.5), (544, 1137.4), (541.6, 1137.4), (541.6, 1131), (539.6, 1131), (534, 1123), (531, 1113), (527, 1113), (527, 1105), (525, 1101), (521, 1099), (519, 1099), (519, 1092)], -15.5, D)
    eierveld(g, 541, 653, 1113, 1130.6, reeks(557, 27.4, 4), reeks(543.4, 27.4, 5), 'k17.6+8.6', 1, .8); parels(g, [(541, 1134.2), (653, 1134.2)], 14.5, 2.8, -1.6, .34); k = Klei((540, 1098, 653, 1114), .75); k.beperk(box(541, 1099, 652.6, 1113))
    for x in reeks(543.6, 27.1, 5):
        for a, l in ((0, 13), (30, 12.6), (58, 11.4), (86, 10)):
            for s in (-1, 1): q = math.radians(a*s); k.blad([(x+2*math.sin(q), 1111.6-2*math.cos(q)), (x+l*.62*math.sin(q), 1111.6-l*.6*math.cos(q)), (x+l*math.sin(q*1.1), 1111.6-l*.98*math.cos(q))], 4.2, 3.2, 0, .8, .7)
    k.klaar(g, 0, N, .4, [(20, 1099), (15, 1103), (13.5, 1113)])
    # Kapiteel.
    c = 654; u = -113.5; F = 100; d = 5
    lijn_(g, 552, c, [(552, 1290), (549, 1284), (546, 1277), (545, 1273), (545, 1270)], u+102, 100); bladlijst(g, 556, c, 1270.6, 1289.6, reeks(566, 20, 5), 20, 'o19+7', u+102)
    yv, x = 1346, 556; r = 56; laag_ = vloei([(x, 1310.6), (580, 1313), (610, 1318), (c, 1323)], 6); v = unary_union([Point(x, yv).buffer(47, quad_segs=24), Polygon(spiraal(x, yv, r-1, -1, 90, 1)[:27]+[(x, yv)]).buffer(0), Polygon([(x, 1290), (c, 1290), *laag_[::-1]]).buffer(0)]).buffer(.3).buffer(-.3)
    U = u+F; g.vlak(v, U-4, -(U-22)); g.vlak(v, u-F+22, F-u-4); g.zet(N, 7, x, round(g.H-yv, 1), [round(w, 1) for q in [(0, -U+21), (43, -U+21), (40, -U+30), (31, -u-14), (34, -u-11), (34, -u+11), (31, -u+14), (40, -u+F-30), (43, -u+F-21), (0, -u+F-21)] for w in q])
    steel(g, [(c, 1293), *spiraal(x, yv, r-3, -1, 90, 3.1, 90)], 2.9, 2, U-4, 1.6); steel(g, laag_[::-1], 2.4, 2.4, U-4, 1.6); g.knop(x, yv, 7, 'k6+5 r1', U-4)
    rond_(g, c, [(88, 1364), (92, 1363), (93, 1359), (92, 1355), (90, 1354), (90, 1352), (94, 1352), (100, 1346), (105, 1336), (107, 1324), (107, 1316), (80, 1312)], u, -1)
    def ei(half=0):
        k = Klei((-14.4, 1316, .3 if half else 14.4, 1353), .8); k.beperk(box(-13.9, 1317, .1 if half else 13.9, 1352)).streng(vloei([(-12, 1314), (-11.6, 1333), (-7.6, 1346), (0, 1350.6), (7.6, 1346), (11.6, 1333), (12, 1314)], 5), 2.8, 4).bol(0, 1330, 8.6, 17, 9.4)
        [k.blad([(x, 1312), (x, 1353)], 6.4, 3.8, 0, 1, .7) for x in (-13.9, 13.9)]; k.klaar(g, 0, N, .4, [(107, 1316), (107, 1324), (105, 1336), (100, 1346), (94, 1352)])
    for h in (-15, -30, -45, -60, -75): hoekom(g, c, u, h, ei)
    hoekom(g, c, u, 0, lambda: ei(1))
    for h in reeks(-4, -8.6, 8): hoekom(g, c, u, h, lambda: bol(g, 0, 1358.8, 4.6, 3.6, hoog=4, uit=91))
    k = Klei((590, 1312, 622, 1352), .75); [k.blad(vloei([(596, 1318), (x1*.5+298, y1-9), (x1, y1)], 5), 6.4, 5, 0, 1.2, .6) for x1, y1 in ((619, 1328), (613, 1336), (606, 1343), (599, 1347))]; k.klaar(g, U-9, N, .4)
    schacht_(g, c, 1402, 1364, 89, 88, u, 24, .1, .24, None, 1366, -1, 0)
    # De voet van de schacht.
    schacht_(g, 656, 1444, 1418, 108, 107, u, 24, .1, .24, 1442.4, None, -1, 0); rond_(g, 656, [(131, 1466), (131, 1460), (125, 1457), (121, 1455), (120, 1455), (121.4, 1451), (120, 1447.5), (115, 1447.5), (115, 1443.5), (107, 1443.5)], u, -1)


def boogom(g, c, R, u, x1, punten):
    """Een stuk van een ronde voet tot x1: de doorsnede (x, y) van onder naar boven loopt om de as c heen en is op x1 te lood afgesneden."""
    a = math.degrees(math.acos((c-x1)/R)); n = 18; weg = [(c-R*math.cos(math.radians(t)), -u-R*math.sin(math.radians(t))) for t in (a-2*a*i/n for i in range(n+1))]; y = punten[0][1]; q = [((c-x)-R, g.H-b) for x, b in punten]
    g.zet(N, 5, [round(v, 1) for p in weg for v in p], 2, [round(v, 1) for p in [*q, (-3, q[-1][1]), (-3, q[0][1])] for v in p]); g.zet(N, 2, round(g.H-y, 1), round(g.H-punten[-1][1], 1), rond(Point(c, -u).buffer(R-2.4, quad_segs=24).intersection(box(0, -999, x1, 999))))


def fig_3c(g):
    # 3c: de voet van de Ionische zuil: een geribde rondstaf, twee scoties en een plint.
    c, R, u, x1 = 214, 111, -118, 147
    schacht_(g, c, 1336, 1290, R, R, u, 24, .1, .24, 1330.6, None, c-x1, 0)
    boogom(g, c, 108, u, x1, [(80, 1440), (83, 1440), (83, 1436), (84, 1435.4), (84, 1430), (97, 1429), (100, 1426.6), (101, 1423.6), (99, 1419), (94, 1418), (92.6, 1415.6), (94, 1413), (92.6, 1410.6), (94, 1408), (100, 1407), (102.6, 1403.6), (102, 1399), (99, 1397.4), (92, 1397), (90, 1394.4), (91.6, 1391.6), (90.2, 1389.6), (93, 1388), (92, 1385.6), (84, 1384.6), (84, 1381), (80, 1380), (80, 1376), (75.6, 1376), (75.6, 1373.6), (77, 1373), (77, 1368.6), (74.6, 1368), (74.6, 1364.6), (77.4, 1359.4), (84, 1353), (90, 1350.6), (96, 1350), (93.6, 1348), (93, 1346.4), (94, 1343.6), (96, 1343), (96, 1339.6), (100, 1336), (103, 1331)])
    g.vlak((79, 1440, x1, 1488), u+135, 135-u)


def fig_5b(g):
    # 5b: het Korinthische hoofdgestel met modillons, het kapiteel en de voet.
    X = 1036; D = 40; f = 964
    lijn_(g, f, X, [(f, 1055), (f, 939), (959.6, 939), (959.6, 933.5), (958, 933), (953, 929.6), (950, 925.6), (949, 922), (941, 922), (941, 889.6), (925, 889.6), (925, 886), (922, 886), (922, 882), (921, 882), (919, 878.6), (915.6, 875.6), (914, 872), (914, 869), (911, 869), (911, 865), (908, 865), (908, 840), (831, 840), (829.6, 837.6), (826.6, 836), (826, 834), (822.4, 834), (822.4, 831), (825.6, 831), (825.6, 807), (819, 807), (819, 801.5), (816, 800), (812.6, 796), (811, 791), (809, 791), (809, 786.5), (805, 785), (800, 781), (795, 773), (790, 766), (784, 762), (781, 762), (781, 756)], 0, D)
    g.vlak((823, 807, 826, 831), 138.4, D)
    n = 20; w = 10.35; g.pijpen((829.3, 807, 829.3+n*w, 831), n, 141, 2.6, .27); g.vlak((823, 807, 829.4, 831), 141, -138)
    eierveld(g, 813, X, 791.2, 801.2, reeks(828, 20.7, 10), reeks(838.3, 20.7, 10), 'k10+8', f-819, .7); bladlijst(g, 827, X, 834.2, 840, reeks(833, 10.35, 20), 10.35, 'o5.8+5', f-831, .6)
    eierveld(g, 950, X, 922.4, 932.6, (971, 987.5, 1004, 1020, 1035), (962.6, 979.2, 995.6, 1012, 1027.6), 'k10+9', 6, .7); bladlijst(g, 916, X, 869.2, 881.8, reeks(929, 16, 7), 16, 'o12.6+7', f-921, .7)
    parels(g, [(922, 884), (X, 884)], 8.2, 1.9, f-923, .28); parels(g, [(960, 936.2), (X, 936.2)], 11, 2.4, 3, .28)
    for a, e in ((927.5, 950), (961, 982), (993, 1015), (1025.5, X)): g.vlak((a, 889.6, e, 922), 36.5, -20)
    g.vlak((927.5, 889.6, X, 893), 35, -20); zijtanden(g, 927.5, 943, 889.6, 922, 4, 32, 21, 1)
    # Modillons: aan de voorkant met schubbladen, aan de zijkant in hun volle S-vorm.
    M = Polygon(vloei([*MOD, MOD[0]], 3)).buffer(0); eb = 56
    for d in (-44, 12): g.vlak(M, -d, d+42)
    for d in (-44,):
        steel(g, [*voluut(836, 849.4, 8.6, -1, 60, 1.6)[::-1], *vloei([(846, 843.4), (860, 847.4), (878, 856.4), (890, 861)], 5), *voluut(896, 850.4, 11, -1, 260, 1.7)], 1.7, 1.7, -d, 1.4); [bol(g, x, y, 3.4, 3.4, hoog=3, uit=-d) for x, y in ((836, 849.4), (896, 850.4))]
        k = Klei((840, 838, 906, 868), .7); k.blad(vloei([(904, 862), (884, 863.4), (864, 857.6), (850, 856), (844, 863)], 5), 6.4, 4, 0, 1, .4); [k.blad([(890-7*i, 853-2.4*i), (884-7*i, 842+.3*i)], 5, 3.4, 0, .8, .6) for i in range(5)]; k.klaar(g, -d, N, .4)
    for x0, x1 in ((908, 951), (1015, X)):
        modillon(g, x0, x1, eb, 839.4, 1); k = Klei((x0, 841, x1, 866), .7).beperk(box(x0+1.2, 841, x1-.4, 865.4)); m = x0+22
        for s in (-1, 1):
            for r_ in range(5): [k.bol(m+s*(4.6+a*4.6+(r_ % 2)*2.2), 845+r_*4.6, 3, 3.4, 3.4, 0, .6) for a in range(4) if 2 < abs(4.6+a*4.6+(r_ % 2)*2.2) < 19]
            k.streng([(m+s*20.4, 841), (m+s*20.4, 866)], 1.8, 3)
        k.streng([(m, 841), (m, 860)], 4, 4.4).klaar(g, 0, N, .4, [(138, 841), (138.4, 849), (136, 857), (130, 862), (120, 866)])

    halve_leeuw(g, 1036, 774, .5, 161)
    # Architraaf met een rankenband.
    lijn_(g, 970.5, 1039, [(970.5, 1172), (970.5, 1150), (969, 1150), (969, 1146.4), (968, 1146), (968, 1119), (967, 1119), (967, 1116), (966, 1114), (962.6, 1111.6), (961, 1108), (961, 1075), (958, 1075), (958, 1071), (956, 1071), (954.6, 1067), (950.6, 1063), (949, 1059), (947, 1059), (947, 1055)], -6.5, D)
    bladlijst(g, 952, 1038.6, 1059.2, 1070.8, reeks(961, 14.6, 6), 14.6, 'o11.6+7', 8, .7); parels(g, [(958, 1073), (1038, 1073)], 10.4, 1.9, 4, .36); bladlijst(g, 963, 1038.6, 1108.2, 1116, reeks(970, 9.8, 7), 9.8, 'o7.8+5', -2, .6); parels(g, [(969, 1148.2), (1038, 1148.2)], 10.4, 1.7, -5, .36)
    k = Klei((968, 1119, 1039, 1144), .7).beperk(box(968.6, 1119.6, 1038.6, 1143)); rank_(k, [(980, 1129, 7.4, -1, 270, 1.7), (1003, 1134, 7.4, 1, 90, 1.7), (1026, 1129, 7.4, -1, 270, 1.7)], [[(969, 1141), (980, 1140), (990, 1131), (1003, 1123), (1014, 1129), (1024, 1140), (1036, 1138)]], [(990, 1131, 988, 1121, 5), (991, 1130, 996, 1121, 5), (1013, 1128, 1016, 1121, 5), (1014, 1130, 1010, 1141, 5), (991, 1134, 990, 1142, 5), (1035, 1138, 1037, 1127, 5), (972, 1138, 970, 1126, 5), (980, 1129, 984, 1126, 4)], 2.6, 4); k.klaar(g, -4, N, .4)
    # Kapiteel, hals en voet.
    c, u = 1040, -76.5; korinth(g, c, u, 1350, 1, 1, 1, 1)
    rond_(g, c, [(70, 1364), (72, 1361.4), (72, 1357), (74, 1357), (77, 1354.4), (77, 1352.4), (74, 1350), (62, 1350)], u, -1); schacht_(g, c, 1371, 1361, 72, 70.6, u, 24, .1, .24, None, 1363, -1, 0)
    schacht_(g, 1041, 1389.4, 1378, 80, 79, u, 24, .1, .24, 1387.6, None, -1, 0)
    rond_(g, 1041, [(108, 1454), (110, 1453), (111, 1446), (109, 1440), (104, 1438), (99, 1438), (99, 1435), (91, 1434), (90, 1431.6), (92, 1429.4), (94.4, 1428), (94.4, 1426), (93, 1424.6), (94.4, 1423), (94.4, 1421.4), (92, 1420), (88, 1418.4), (89, 1415.6), (92, 1415), (92, 1411.4), (96, 1411), (98, 1408), (98, 1403), (95, 1399.4), (90, 1399), (90, 1395), (87, 1395), (87, 1391), (84, 1391), (81, 1389), (79, 1386)], u, -1)
    g.vlak((931, 1454, 1042, 1482), u+110, 110-u)


def halve_leeuw(g, cx, cy, k, uit):
    """De linkerhelft van een leeuwenkop, op de as doorgesneden."""
    z = Klei((cx-34*k, cy-28*k, cx+.3, cy+28*k), .6); P = lambda x, y: (cx+x*k, cy+y*k); z.beperk(box(cx-99, cy-99, cx, cy+99)).bol(*P(0, 0), 31*k, 25*k, 8*k, 0, 3*k, .4)
    for i in range(12):
        a = -math.pi*(i+.5)/12; z.streng([P(33*t*math.sin(a+d), -26*t*math.cos(a+d)) for t, d in ((.6, 0), (.84, -.1), (1, 0))], 7*k, 12*k, 5*k, 3*k)
    z.bol(*P(0, 1), 18*k, 23*k, 20*k, 0, 10*k).bult(*P(-8, -5), 7*k, 5*k, -5*k).bult(*P(-8, -4.6), 3.6*k, 2.6*k, 4*k).rug([P(-3, -10), P(-16, -11)], 6*k, 4*k).rug([P(0, -12), P(0, 6)], 9*k, 5*k, 12*k).bult(*P(-7, 13), 9*k, 7*k, 5*k).groef([P(-13, 16), P(-6, 19), P(0, 18)], 3*k, 5*k).klaar(g, uit, N, .5)


def fig_6(g):
    # 6: Toscaanse orde: kroonlijst, architraaf, kapiteel en voet, op de as doorgesneden.
    c, u = 477, -64
    lijn_(g, 413, 476, [(413, 1229.5), (413, 1175), (411, 1170), (408, 1166.4), (402, 1163.4), (399, 1162.5), (399, 1149.5), (411.5, 1149.5), (411.5, 1057), (408, 1057), (406.6, 1053), (404, 1048.6), (400, 1045), (394, 1043), (389, 1039.6), (386, 1035.6), (384.4, 1031.5), (344, 1031.5), (344, 1028.5), (341, 1028.5), (341, 1020), (336, 1021.4), (332, 1024.4), (331, 1028.5), (325, 1028.5), (325, 999), (324, 994), (321.4, 990.4), (317.6, 989), (317.6, 986), (315.4, 985), (314, 981.8), (315.4, 978.6), (317.6, 977.6), (308, 976), (299, 968), (293.6, 960), (291.4, 951)], 0, 52)
    lijn_(g, 385, c, [(385, 1256.4), (385, 1243), (384, 1239.4), (381.6, 1237), (378.6, 1237), (378.6, 1229.5)], u+92, 92-u)
    rond_(g, c, [(63, 1345), (63, 1325), (65, 1321.6), (70, 1319), (70, 1316.5), (73, 1315.6), (74.6, 1312.4), (73, 1309), (63, 1308), (63, 1290), (65, 1285.6), (67, 1283), (71, 1283), (71, 1276.5), (76, 1275.4), (81, 1272), (86, 1265.6), (89.4, 1257), (89.4, 1256)], u, -1)
    rond_(g, 479, [(106, 1402), (109, 1400.4), (112, 1394), (112, 1378), (109, 1371), (105, 1369), (92, 1369), (92, 1362.4), (91, 1362), (85.6, 1359.4), (82.6, 1355), (82, 1350), (82, 1330)], u, -1); g.vlak((367, 1402, 479, 1443), u+112, 112-u); g.vlak((345, 1443, 479, 1447), 62, 190)


def fig_7(g):
    # 7: Romeins-Dorische orde: kroonlijst met een aflopende dekplaat, triglief met druppels, kapiteel en voet.
    c, u, X = 821.5, -66, 895
    lijn_(g, 756, X, [(756, 1236), (756, 1173), (744, 1173), (744, 1164), (756, 1164), (756, 1063), (740, 1063), (740, 1055.6), (742, 1055.6), (742, 1053), (738, 1052), (733, 1046), (728, 1036), (721, 1029), (718, 1028.5), (718, 1025), (716, 1025), (716, 1019.6), (704, 1019.6), (697, 1021.6), (693, 1025), (688, 1025), (688, 995), (682, 994.6), (680.4, 991), (682, 987.6), (679.4, 987), (678, 982), (673, 973), (665, 968), (659, 967.6), (659, 964), (655, 964), (655, 959), (752, 948)], 0, 52)
    lijn_(g, 756, 751.5+4.6, [(746, 1078), (746, 1063)], 9, 52); g.vlak((779, 1063, 853.5, 1078), 14, 0); trigliefplan(g, 782, 852, 1078, 1164, 4, 5.4); trigliefplan(g, 8, -62, 1078, 1164, 752, 5.4, 1); g.vlak((751, 1063, 758, 1078), 13, 20)
    v = Polygon([(782, 1078), (852, 1078), (852, 1086), (782, 1086)]).difference(unary_union([Polygon([(a, 1087), (a+.6, 1083), (e-.6, 1083), (e, 1087)]) for a, e in ((800.5, 812.5), (822.5, 834.5), (770, 788), (846, 860))])); g.vlak(v, 9.2, 0)
    g.vlak((783.5, 1173, 853.5, 1179.5), 10, 0); [g.draai(x, 1186, 4.4, 'p6.5-1.8', 5) for x in (789, 800.6, 812.3, 824, 835.7, 847.4)]
    lijn_(g, 756, 757, [(746.5, 1179.5), (746.5, 1173)], 0, 60); [g.draai(751.6, 1186, 4.4, 'p6.5-1.8', -d) for d in (3.4, 15, 26.7, 38.4)]
    for t, y0, y1 in ((88, 1236, 1240), (82.4, 1246, 1260)): g.vlak((c-t, y0, c+t, y1), u+t, t-u)
    q = [(82.4, 1246), (83, 1243), (85, 1240.8), (88, 1240)]; omheen(g, [(c+82.4, -u+82.4), (c+82.4, -u-82.4), (c-82.4, -u-82.4), (c-82.4, -u+82.4)], 1246, 'h6+5.4')
    rond_(g, c, [(63.6, 1346), (63.6, 1328), (65, 1325), (68.6, 1323), (68.6, 1320.5), (71.4, 1320), (73, 1316.6), (71.4, 1313.2), (64, 1312.4), (64, 1292), (65.4, 1287), (67.6, 1285), (67.6, 1283), (70, 1282.4), (71.4, 1279.6), (70, 1276.8), (69, 1276), (72, 1275), (77, 1270.6), (81, 1264), (81.6, 1260)], u)
    rond_(g, c, [(91, 1407), (94, 1405.4), (95.6, 1399), (95.6, 1390), (93.6, 1384), (91, 1382), (82, 1382), (83, 1378.6), (82, 1375.4), (77, 1375), (77, 1371), (75.6, 1370.4), (73.6, 1366), (73, 1360), (72.6, 1350)], u); g.vlak((c-95.5, 1407, c+96.5, 1441), u+96, 96-u); g.vlak((710, 1441, 928, 1445), 44, 180)


@blad('058L', 'Zuilenorden: tempelfronten met hun lijsten, kapitelen en voeten, van voren en in doorsnede op de as', (18, 5), 1531)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_2a, fig_3a, fig_4, fig_5a, fig_1b, fig_2b, fig_3b, fig_3c, fig_5b, fig_6, fig_7): f(g)
