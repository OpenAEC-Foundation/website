"""Deel I, plaat 32 tot 35: vensterbekleedingen en vensters zonder omlijsting."""
import inspect
from basis import *
from gevel import *
from snede import *
from beeld import *
from klei import Klei
from i_04_vensters import Doorsnee, Kader, Wand, archivolt, glas_, ring, scheef
from i_05_consolen import Console, eierlijst, hangblad, schijf


def omloop(g, weg, onder, tekst, w=0, mat=N):
    """Een lijst om een lijn in de plattegrond (x, y) heen, van rechts achter naar links voor; de kern moet apart gevuld worden."""
    q = leden(tekst, w); m = min(v for _, v in q)-2; d = [(v, g.H-onder+u) for u, v in q]+[(m, g.H-onder+q[-1][0]), (m, g.H-onder)]; d = [e for i, e in enumerate(d) if e != d[i-1]]
    g.zet(mat, 5, [round(v, 1) for c in weg for v in c], 0, [round(v, 1) for e in d for v in e])


def plan(g, v, onder, top, mat=N): g.zet(mat, 2, round(g.H-onder, 1), round(g.H-top, 1), rond(Polygon(v).buffer(0)))


def eirij(g, v, r=3.2, uit=0, hoog=4):
    """Een rij eieren met pijltjes ertussen langs een rechte: `v` = (x0, y0, x1, y1, aantal)."""
    x0, y0, x1, y1, n = v; plat = abs(x1-x0) > abs(y1-y0)
    for i in range(n):
        t = i/(n-1); x, y = x0+(x1-x0)*t, y0+(y1-y0)*t; bol(g, x, y, r, r*1.25, hoog=hoog, uit=uit)
        if i: dx, dy = (x1-x0)/(n-1)/2, (y1-y0)/(n-1)/2; bol(g, x-dx, y-dy, .8 if plat else r*1.1, r*1.1 if plat else .8, hoog=hoog*.6, uit=uit)


def ruw(g, x0, y0, x1, y1, uit, n, zaad=1, mat=N):
    """Ruw gelaten steen: een vlak met onregelmatige bulten."""
    g.vlak((x0, y0, x1, y1), uit, 1, mat); v = zaad*7919
    def bulten():
        nonlocal v
        for i in range(n):
            v = (v*1103515245+12345) % 2**31; a, e, c = v % 997/997, v//997 % 991/991, v//9973 % 97/97; w = 2.5+2.5*c; h = (y1-y0); rij = i % 3
            bol(g, x0+w+(x1-x0-2*w)*(i+.8*a)/n, y0+h*(.2+.3*rij+.1*(e-.5)), w, w*.55, hoog=1.8, uit=uit, draai=70+40*e, mat=mat)
    g.samen(bulten)


def helling(D, prof, y, k, a, e, mat=N):
    """Een schuine frontonlijst van opzij achter de snede: `prof` = [(maat onder y, uitsprong), ...] van boven af, dalend met k per punt diepte."""
    q = rond(Polygon([(D.w-D.k*u, D.g.H-y+v) for v, u in prof]).buffer(0)); D.g.b.d.append({'g': [[mat, 0, a, e, q]], 'm': [1, 0, 0, 0, 0, 1, 0, 0, 0, -k, 1, round(k*a, 2)]})


def profiel(binnen, sima, uit, c):
    """Het profiel van een schuine frontonlijst voor de doorsnede: (hoogte, uitsprong) van onderen af; `c` is de cosinus van de helling."""
    v = [(0, 0), *leden(binnen)]; e = v[-1]; v = [*v, *[(e[0]+u, w) for u, w in leden(sima, e[1])]]; return [(0, -2), *[(round(u/c, 2), uit+w) for u, w in v], (round(v[-1][0]/c, 2), -2)]


def vloei(p, n=6):
    """Een vloeiende lijn door de gegeven punten."""
    q = [p[0], *p, p[-1]]; uit = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n): t = i/n; uit.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)))
    return [*uit, p[-1]]


def golven(g, p, q, n, r, h, uit=0, dik=.9, slag=1.15):
    """Een lopende hond: n golven van p naar q (ook langs een schuine lijn), elk met een krul van straal r; h is de hoogte van de band."""
    L = math.hypot(q[0]-p[0], q[1]-p[1]); c, s_ = (q[0]-p[0])/L, (q[1]-p[1])/L; w = L/n; f = lambda x, y: (p[0]+x*c-y*s_, p[1]+x*s_+y*c); kant = 1 if c > 0 else -1
    def een(i):
        k = voluut(0, 0, r, 1, 90, slag); m = (i+1)*w-r*1.15; x0, y0, x1, y1 = (i-.02)*w, 0, m, -h; a = [(x0+(x1-x0)*(t*t*(3-2*t)*.35+t*.65), y0+(y1-y0)*t*t*(3-2*t)) for t in (j/9 for j in range(9))]
        steel(g, [f(x, y*kant) for x, y in a+[(m+x, y-h+r) for x, y in k]], dik, dik*.7, uit)
    g.samen(lambda: [een(i) for i in range(n)])


def vast(g, vak, x1=None, uit=0, r=4, voeg=1.2, kant=1, mat=N, diep=30):
    """Een blok bergsteen met een rond uiteinde aan de kant van het venster (kant 1 rechts, -1 links, 0 geen)."""
    a, y0, e, y1 = vak; q = box(a, y0+voeg/2, e, y1-voeg/2); ronde = q.buffer(-r).buffer(r, 4); q = ronde if kant is None else q if not kant else unary_union([ronde, box(a, y0+voeg/2, e-r, y1-voeg/2) if kant > 0 else box(a+r, y0+voeg/2, e, y1-voeg/2)]); g.vlak(q, uit, diep, mat)


def rijk(g, u, doe, k=1.7):
    """Alles wat `doe` tekent krijgt een dieper reliëf: het staat k keer zo ver voor zijn ondergrond op `u`."""
    i = len(g.b.d); doe(); d = g.b.d[i:]; del g.b.d[i:]; d and g.b.d.append({'g': d, 'm': [1, 0, 0, 0, 0, k, 0, round(u*(k-1), 2), 0, 0, 1, 0]})


def rijker(f, k=1.7):
    """Dezelfde versiering met een dieper reliëf; de ondergrond is de waarde van `uit` waarmee `f` wordt aangeroepen."""
    p = inspect.signature(f).parameters; n = list(p).index('uit')-1; vast_ = p['uit'].default
    def w(g, *a, **o): rijk(g, o['uit'] if 'uit' in o else a[n] if len(a) > n else vast_, lambda: f(g, *a, **o), k)
    return w


def diepe_blokken(g, stenen_, uit=0, voeg=2.6, rand=.9, mat=N, diep=20, grond=3.4):
    """Blokken met een gebroken rand en een diepe voeg, op een lichaam van dezelfde steen."""
    for q in stenen_:
        for d in delen(q.buffer(-voeg/2, join_style=2)): g.vlak(d, uit-rand, diep, mat, klein=1)
        for d in delen(q.buffer(-voeg/2-rand, join_style=2)): g.vlak(d, uit, rand-uit+.6, mat, klein=1)
    for d in delen(unary_union([q.buffer(.05) for q in stenen_]).buffer(-.7, join_style=2)): g.vlak(d, uit-grond, diep-1, mat, klein=1)


def rondtop(g, x0, x1, y, top, binnen, sima, uit, veld, diep=1, eind=.16):
    """Rond fronton als `geveltop`, met een langer eerste en laatste stuk (`eind` van de boog), zodat de brede lijst daar schoon op het vlak y doodloopt."""
    cx, h, f = (x0+x1)/2, (x1-x0)/2, y-top; R = (h*h+f*f)/(2*f); a = math.asin(h/R); lijn = [(cx+R*math.sin(a*v), top+R-R*math.cos(a*v)) for v in (-1, *[(1-eind)*(i/8-1) for i in range(17)], 1)]; q = leden(binnen); L, W = q[-1]
    g.lijst(lijn, [(u-L, w) for u, w in q], uit, 3, N, uit+diep); g.lijst(lijn, leden(sima, W), uit, 0, N, uit+diep); g.vlak(Polygon([*lijn, (x1, y+99), (x0, y+99)]).buffer(1-L, join_style=2).intersection(box(x0, 0, x1, y+.3)), veld, diep)


def blokrijen(g, vak, ys, gaten=(), uit=0, voeg=2.6, **k):
    """Doorgaande lagen bergsteen tussen de lintvoegen `ys`, met de openingen eruit."""
    weg = unary_union([g.vorm(v) for v in gaten]) if gaten else Polygon(); diepe_blokken(g, [d for a, e in zip(ys, ys[1:]) for d in delen(box(vak[0], a, vak[2], e).difference(weg)) if d.area > 4], uit, voeg, **k)


def rotsveld(g, vak, uit=0, hoog=4, zaad=1, cel=1.3):
    """Een ruw behakt veld als hoogteveld, op een effen ondergrond."""
    from i_08_togen import bossage
    g.vlak(vak, uit, 1); bossage(g, [box(*vak)], vak, uit-.3, hoog, cel, .6, zaad)


def krulfries(g, x0, x1, y0, y1, n, uit=0, hoog=4.4, begin=1, cel=.55, mat=N):
    """Een rankenfries als hoogteveld: een golvende steel, per golf een volle krul met een roos, en drielobbig blad in de open hoeken."""
    k = Klei((x0, y0, x1, y1), cel); h, m, w = y1-y0, (y0+y1)/2, (x1-x0)/n; b = h*.14; r = min(w*.42, h*.42); Y = lambda i, s=1: m+begin*s*(1 if i % 2 == 0 else -1)*h*.38
    for i in range(n+1):
        x, y, o = x0+w*i, Y(i), Y(i, -1)
        for dx, dy, l in ((0, 0, 1), (-w*.24, h*.1, .8), (w*.24, h*.1, .8)):
            e = (min(x1-.5, max(x0+.5, x+dx)), o+(dy if o < m else -dy)); k.blad([(x, y+(o-y)*.12), ((x+e[0])/2, y+(e[1]-y)*.55), e], h*.2*l, hoog*.8, 0, .6)
    k.streng([(x0+(x1-x0)*i/(n*12), m+begin*h*.38*math.cos(math.pi*i/12)) for i in range(n*12+1)], b, hoog*.75, .4)
    for i in range(n):
        s = begin*(1 if i % 2 == 0 else -1); cx = x0+w*(i+.5); k.streng(voluut(cx, m, r, s, 180, 1.2, 24, .36), b, hoog*.85, .4, b*.6); k.bol(cx, m, b*1.25, b*1.25, hoog)
        for a in (20, 75, -30, 130): t = math.radians(a); q = (cx+r*.8*math.cos(t), m-s*r*.8*math.sin(t)); k.blad([q, (cx+r*1.25*math.cos(t+.25), m-s*r*1.25*math.sin(t+.25))], r*.42, hoog*.8, 0, .5)
    k.klaar(g, uit, mat, .5)


krul_g, bloemblad_g, bloem_g, krans_g = map(rijker, (krul, bloemblad, bloem, krans))


@blad('035L', 'Vensterbekleedingen in moderne renaissance: een gevelvak met balkon en zuilen, een venster met fronton en een boogvenster', (20, -5), 1528)
def _(b, H):
    from i_26_zuilenorden import leeuwenkop
    g = Gevel(b, H); b.X = 9e3; m = Wand(g)
    # 1. Venster met rond fronton boven een balkon, een Dorisch hoofdgestel en een venster tussen zuilen.
    cx = 306.5; k = Kader(g, cx, 10); beiden = lambda doe: beide(g, cx, doe)
    def reuzenzuil():
        R, c = 34, (84, 12); P = lambda r, a: (c[0]+r*math.cos(math.radians(a)), c[1]-r*math.sin(math.radians(a))); boog = lambda r, d: [P(r-(d*math.sqrt(max(0, 1-((a-85) % 10-5)**2/16)) if d else 0), a) for a in range(20, 87)]
        for y0, y1, d in ((309, 215, 2.6), (529, 308, .9)): plan(g, [(116, 14), *boog(R, d), (86, 14)], y0, y1)
        w = boog(R, 0)[::6]; omloop(g, w, 554, 'r.1+6 t8+4 r1-4 s5+1.5 r1 t11+4 r1-2'); plan(g, [(116, 14), *boog(R+5, 0), (86, 14)], 554, 527.5)
        q = lambda *a, u=32, **k_: g.kroon(86, 127, *a, u, links=0, rechts=2, diep=1, **k_); q(598, 'r4+3 o10+4 r9+6 r7+3 h15-16'); g.vlak((86, 597, 127, 726), 32, 1); q(618, 't8+4'); q(745, 'r5+9 o13-6 r3-2'); g.vlak((86, 744, 137, 779), 42, 1)
    beiden(reuzenzuil)
    op = [(70.5, 653), (70.5, 393)]; ei0, ei1 = [(75.5, 653), (75.5, 388)], [(86, 653), (86, 379)]; bu = [(94.5, 661), (94.5, 400), (99.5, 400), (99.5, 369)]
    k.band(op, ei0, 0); k.band(ei0, ei1, -2); k.band(ei1, bu, 1); k.rand([(86, 653), (86, 379)], 'r1.5+2', 1); beiden(lambda: (g.vlak((212, 652, 236, 661), 12, 1), g.vlak((207, 660, 236, 667), 13, 1))); eirij(g, (cx-72, 383.5, cx+72, 383.5, 17), 3.4, 8); beiden(lambda: eirij(g, (225.5, 392, 225.5, 648, 29), 3.4, 8)); m.raam((cx-70.5, 393, cx+70.5, 672), 2, 4)
    T = 'r2+2 o11+10 r10+8 r4+1'; k.kroon(105, 331, T, 14); k.vlak(104, 331, 358, 14); k.kroon(104, 369, 'r4+1 o5+3 r2+1', 14)
    vak = unary_union([box(204, 336, 409, 355), Point(cx, 345.5).buffer(14)]); g.vlak(vak.difference(vak.buffer(-2)), 16, 1); g.knop(cx, 345.5, 10, 'k2+3 r1-1', 14); bloem_g(g, cx, 345.5, 7, 5, 15)
    def stijl():
        g.kroon(183, 201, 331, T, 26, links=2, rechts=2, diep=1); g.vlak((183, 330, 201, 358), 26, 1); leeuwenkop(g, 192, 343, .4, 26, 0, .5); g.kroon(183, 201, 364, 't7+3', 24, links=2, rechts=2, diep=1); g.pijpen((183, 364, 201, 419), 4, 24, 2.4)
        g.kroon(183, 201, 427, 't6+3 r3', 24, links=2, rechts=2, diep=1); g.vlak((183, 426, 201, 435), 22, 1); eirij(g, (186, 430.5, 198, 430.5, 4), 1.9, 22, 2.4); g.vlak((183, 434, 201, 660), 21, 1); g.omlijst((185.5, 437, 198.5, 656), 'r1.6+1.5', 21, 1); g.kroon(183, 201, 666, [(0, 6), (3, 5), (8, 0)], 21, links=2, rechts=2, diep=1); g.vlak((175, 665, 236, 673), 28, 1)
    beiden(stijl); rondtop(g, 157, 456, 303, 229, 'o4+3 r5+2 r9+9 r5+2', 'o7+6 r2+2', 24, 16)
    def tak():
        [takje(g, v, n, 15, 8, 1.4, 16) for v, n in (('296,296 B270,296,240,300,206,300', 5), ('284,288 B270,276,250,270,234,276', 4))]; [vrucht(g, x, y, r, 16) for x, y, r in ((272, 280, 7), (252, 288, 6), (286, 300, 5))]
    beiden(tak); vaas(g, cx, 301, 268, 24, 14, plat=1, vlam=0, oren=0); vrucht(g, cx, 266, 11, 20); beiden(lambda: vrucht(g, 291, 270, 7, 18))
    blokrijen(g, (116, 215, 497, 780), [215, 232, 269, 308, 343, 380, 417, 453, 490, 528, 564, 600, 635, 672, 780], m.gat); m.gat = []
    # Het balkon: een balustrade tussen postamenten, op de kroonlijst van de verdieping eronder.
    T = 'r2+2 o4+3 r4+2 r3+1 o6+4 r4-2'; k.kroon(178.5, 695, T, 40); g.vlak(box(217, 754, 396, 779).difference(unary_union([Polygon([(238, 780), (238, 776), (245, 768), (280, 768), (286, 776), (286, 780)]), Polygon([(375, 780), (375, 776), (368, 768), (333, 768), (327, 776), (327, 780)])])), 42, -8)
    g.balusters(cx-4*26.85, cx+4*26.85, 8, 755, 694, 10.5, [(0, 0), (6.5, 0), (6.5, -3), (8.5, -3), (11, -5), (13.5, -6), (17, -3), (21, .6), (24, 1), (28, -1), (34, -5), (41, -7.5), (43, -7.5), (43, -5), (46, -5), (46, -7.5), (51, -7), (54, -4.5), (56, -1.5), (56, 0), (61, 0)], 28)
    def postament():
        g.vlak((127, 694, 172, 756), 40, 1); g.kroon(127, 172, 707, 't6+2.5', 40, links=0, rechts=0, diep=1); g.vlak((137, 754, 172, 779), 42, 1); g.kroon(172, 210, 695, T, 46, links=2, rechts=2, diep=1); g.vlak((172, 694, 210, 756), 46, 1); g.kroon(172, 210, 707, 't6+2.5', 46, links=2, rechts=2, diep=1); g.kroon(172, 210, 754, 'r1+6 h8-5', 46, links=2, rechts=2, diep=1); g.vlak((165, 754, 217, 779), 52, 1)
    beiden(postament)
    # Het Dorische hoofdgestel springt boven de zuilen naar voren.
    T = 'r2+1 o6+5 r9 r1+14 r8+1 r2+2 o4+4 r2+2 o9+9 r3+3'; k.kroon(132.5, 826, T, 30); g.tanden(169, 444, 809, 817.5, 28, 36, 6, .62)
    zij = lambda: (g.kroon(86, 174, 826, T, 8, links=0, rechts=0, diep=1), g.tanden(87, 168, 809, 817.5, 8, 14, 6, .62), g.vlak((86, 825, 175, 867), 8, 1), g.kroon(86, 174, 872, 'r5+3 r1-1', 5, links=0, rechts=0, diep=1), g.vlak((86, 871, 175, 886), 5, 1))
    beiden(zij); k.vlak(132.5, 825, 867, 30); k.kroon(132.5, 872, 'r5+3 r1-1', 27); k.vlak(132.5, 871, 886, 27)
    def triglief(x, u): g.vlak((x, 827, x+32, 867), u+1.5, 1); [g.vlak((x+a, 828, x+a+6, 867), u+5, 1) for a in (2, 13, 24)]; g.vlak((x, 826, x+32, 830), u+5.4, 1); g.vlak((x, 871, x+32, 873), u+1, 1); g.tanden(x, x+32, 872.5, 876.5, 6, u-3, 3, .75)
    def schotel(x, u, vol=1): g.samen(lambda: [g.knop(x, 846, 17, 'k2+4 r1-3 r6 r1+2.5 k2+1 r1-1', u)]+[bol(g, x+11.4*math.cos(math.pi*i/4), 846-11.4*math.sin(math.pi*i/4), 3, 3, hoog=3, uit=u+1) for i in range(8)])
    beiden(lambda: (triglief(106, 8), triglief(175, 30), triglief(253, 30), schotel(156, 8), schotel(230, 30))); schotel(cx, 30)
    beiden(lambda: g.vlak(Polygon(cirkelboog(86, 845, 16, 90, -90)).difference(Point(86, 845).buffer(13.5)), 12, 1)); beiden(lambda: (g.vlak(Polygon(cirkelboog(86, 845, 7, 90, -90)), 11, 1), [bol(g, 86+11*math.cos(a), 845-11*math.sin(a), 2.8, 2.8, hoog=3, uit=8) for a in (1.1, .4, -.4, -1.1)]))
    # Het benedenvenster.
    op = [(77.5, 1173), (77.5, 908)]; ei0, ei1 = [(80.5, 1173), (80.5, 902)], [(89, 1173), (89, 894)]; bu = [(93.5, 1184), (93.5, 886)]; k.band(op, ei0, 4); k.band(ei0, ei1, 2); k.band(ei1, bu, 6); k.rand(ei1, 'r1.4+2', 6); eirij(g, (cx-76, 898, cx+76, 898, 18), 3.2, 12); beiden(lambda: eirij(g, (222, 906, 222, 1168, 30), 3.2, 12)); beiden(lambda: g.vlak((213, 1172, 229, 1210), 14, 1)); m.raam((229, 908, 384, 1210), 2, 4)
    def zuil():
        g.draai(190, 1203, 21, 't8+6 r1-3 s5+1.5 r1 t7+2.5 r1-6', 10); g.vlak((160, 1202, 219, 1210), 38, 1); g.schacht(190, 1181, 911, 20.5, 17, 10); g.draai(190, 912, 17, 't4+3 r1-2 r7 r1+1 o10+6', 10); g.vlak((163, 885, 217, 890), 37, 1); g.kroon(163, 217, 891, 'k2+1.5 r3', 35.5, links=2, rechts=2, diep=1)
        for a in range(-70, 71, 20): draai_om(b, H, 190, -10, a, lambda q: bol(q, 0, 894.5, 2.6, 3.6, hoog=3, uit=19.5))
        T = 'r2+2 o5+3 r4+2 o4+3 r3+1'; g.kroon(165, 212, 1227, T, 34, links=2, rechts=2, diep=1); z = lambda y: H-y; g.zet(N, 1, 165, 212, rond(Polygon([(1, z(1226)), (-34, z(1226)), (-34, z(1240)), (-27, z(1286)), (-30, z(1291)), (-30, z(1297)), (-26, z(1303)), (1, z(1303))])))
        i = len(b.d); g.lijst([(175, 1250), (180, 1243), (199, 1243), (204, 1250), (203, 1262), (198, 1270), (195, 1284), (184, 1284), (181, 1270), (176, 1262)][::-1], 'r2.6+2.2', 0, 1, N, 1); scheef(g, i, 1286, 27, 1240, 34); [bloemblad_g(g, x, 1287, 16, w, 180, 5, 27, .3) for x, w in ((174, 15), (203, 15), (188.5, 13))]
        for y in (885, 967, 1049, 1131, 1213): g.vlak((86, y+1.2, 206, y+40.8), 3, 1); q = [(96, y+9), (206, y+9), (206, y+33), (96, y+33)]; rotsveld(g, (97.4, y+10.4, 206, y+31.6), 5.4, 5, y); g.lijst([(206, y+33), (96, y+33), (96, y+9), (206, y+9)], [(0, 10.6), (1.5, 10.6), (8.5, 3.4)], 0, 0, N, 1)
        for y0, y1 in ((927, 967), (1009, 1049), (1091, 1131), (1173, 1213)): g.vlak((86, y0+6, 206, y1-7), 3, 1)
    beiden(zuil); k.kroon(94.5, 1227, 'r2+2 o5+3 r4+2 o4+3 r3+1', 20); k.vlak(94.5, 1226, 1236, 20); k.kroon(94.5, 1238, 'r3+1.5', 20); k.vlak(94.5, 1236, 1264, 14); k.kroon(94.5, 1262, 'r4+3', 14)
    beiden(lambda: g.samen(lambda: [krul_g(g, 219, 1248, 5.5, -1, 0, 1.3, .3, uit=14), steel(g, '214,1247 B222,1238,240,1240,252,1250 B264,1261,284,1264,294,1253 B297,1248,296,1244,294,1242', 2, 1.6, 14), krul_g(g, 288, 1243, 6, -1, 0, 1.3, .28, uit=14)]+[bloemblad_g(g, x, y, l, 7, a, 4, 14) for x, y, l, a in ((282, 1259, 16, -42), (270, 1258, 15, -50), (258, 1253, 14, -56), (246, 1246, 12, -70))])); bloemblad_g(g, cx, 1254, 17, 6, 0, 4, 15); [bloemblad_g(g, cx, 1254, 10, 5, a, 3, 15) for a in (150, 180, 210)]; g.vlak((cx-8, 1247, cx+8, 1250), 17, 1)
    m.muur((86, 780, 527, 1300), N); beiden(lambda: g.vlak((86, 1262, 166, 1286), 3, 1)); k.vlak(95, 1262, 1286, 3); g.kroon(86, 527, 1297, 'r3+4 o6+4 r3+2', 0+3, links=0, rechts=0, diep=1); g.vlak((86, 1296, 527, 1306), 14, 26)
    # 2. Venster met een open kroonlijst onder het fronton, consoles en een versierde dorpel; rechts de doorsnede.
    i0 = len(b.d); cx = 742.5; k = Kader(g, cx, 8); s2 = 'o11+9 r2+1.5'; b2 = 'r2+2 o6+4 r3+2 r9+9 r4+3 o5+3'; g.geveltop(588, 897, 223, 157, b2, s2, 14, 6); g.vlak((632, 222, 853, 271), 6, 1)
    bu = [(121.5, 597), (121.5, 556), (110, 556), (110, 281)]; g.vlak(k.dag(bu).difference(box(cx-81, 310, cx+81, 600)), 8, 1); k.rand([(81, 587), (113, 587), (113, 571), (99, 571), (99, 291)][1:], 'r3+2', 0); beide(g, cx, lambda: g.vlak((cx-113, 584, cx-81, 587), 10, 1)); k.band([(81, 571), (81, 310)], [(88, 571), (88, 303)], 2); m.raam((cx-81, 310, cx+81, 597), 2, 4); k.kroon(110, 282, 'r3+1 o5+4 r4+4', 10)
    c2 = Console(g, 967, -1, '967,280 957,280 B946,282,943,289,945,297 B948,308,962,318,966,334 967,334', None, lambda: krul_g(g, 958, 290, 7, -1, 180, 1.4, .22), 2)
    def zijkant():
        g.kroon(610, 633, 249, 'r2+2 o6+5 r1+2 r10+6 r7+1', 28, links=2, rechts=2, diep=1); g.vlak((610, 248, 633, 268), 28, 1); g.omlijst((616, 253, 628, 264), 'r2+1.5', 28, 1); g.vlak((608, 266, 635, 271), 30, 1); g.kroon(611, 633, 282, 'r3+1 o5+5 r4+4', 24, links=2, rechts=2, diep=1)
        c2.voor(611, 633, [(611+5.7*i, 611+5.7*i+3.6) for i in range(4)], 2, (), None); g.vlak(box(611, 310, 633, 349).difference(unary_union([box(615.5, 316, 620, 344), box(624, 316, 628.5, 344)])), 12, 1); g.vlak((612, 312, 632, 348), 9.5, 1); g.kroon(611, 633, 356, 'r2+1 o3+2 r3+1', 10, links=2, rechts=2, diep=1); g.vlak((612, 355, 632, 361), 9, 1); g.tanden(613, 631, 355.5, 360.5, 4, 9, 2.5, .6); g.vlak([(616, 360), (628, 360), (625, 365), (619, 365)], 9, 1)
    beide(g, cx, zijkant)
    ell = [(741+23.5*math.sin(t), 236-26.5*math.cos(t)) for t in (-math.pi*i/24 for i in range(48))]; g.vlak(Polygon(ell), 9, 1); g.lijst(ell[::-1], 'r2+3 r3+1 r1-1', 8, 1)
    [g.vlak(v, 14, 1) for v in ((735, 207, 747, 215), (735, 256, 747, 265))]; [bloemblad_g(g, 741, 209, l, 7, a, 4, 7) for l, a in ((19, 0), (17, -42), (17, 42), (18, -80), (18, 80))]
    beide(g, 741, lambda: [takje(g, v, n, 15, 8.5, 1.4, 6) for v, n in (('722,258 B706,246,690,240,664,238', 4), ('708,247 B702,232,700,222,702,212', 3), ('722,264 B700,262,680,262,656,264', 4), ('695,240 B690,232,688,228,688,224', 1))]+[vrucht(g, 681, 247, 4, 7), vrucht(g, 703, 260, 5, 7)])
    T = 'r3+1 k4+4 r1+1 r9+6 r1+1 o4+3 r3+1'; g.kroon(578, 907, 622, T, 8, links=0, rechts=0, diep=1); k.kroon(121, 622, T, 18); g.vlak((578, 621, 907, 636), 3, 1); g.kroon(578, 907, 637, 'r3+1.5', 3, links=0, rechts=0, diep=1)
    def klosje(): g.vlak((625, 621, 660, 660), 16, 1); g.omlijst((629, 625, 656, 655), 'r3.4+2', 16, 1); [bloemblad_g(g, 642.5, 627, l, 7.5, a, 4, 16) for l, a in ((19, 180), (18, 152), (18, 208), (14, 122), (14, 238))]; bol(g, 642.5, 627, 3.4, 3.4, hoog=4, uit=17)
    beide(g, cx, klosje); half = pad('665,640 665,648 671,651 B684,646,696,660,725,667 728,672 742.5,676'); g.vlak([*half, *[(2*cx-x, y) for x, y in reversed(half)]], 6, 1)
    beide(g, cx, lambda: g.samen(lambda: [steel(g, '668,646 B684,640,700,658,722,662 B734,662,732,648,724,650', 2, 1.8, 6), krul_g(g, 724, 656, 6, 1, 90, 1.2, .3, uit=6)]+[bloemblad_g(g, x, y, l, 6, a, 3, 6) for x, y, l, a in ((716, 658, 14, -40), (706, 654, 12, -44), (696, 649, 10, -50))])); [bloemblad_g(g, cx, 655, l, 7, a, 5, 7) for l, a in ((23, 180), (21, 157), (21, 203), (17, 132), (17, 228))]
    m.muur((578, 128, 907, 690)); D = Doorsnee(g, 975, 994)
    v2 = [(u/.92, w) for u, w in leden(b2)]; vs = [(v2[-1][0]+u/.92, w) for u, w in leden(s2, v2[-1][1])]; prof = [(0, -2), *[(u, 14+w) for u, w in [(0, 0), *v2, *vs]], (vs[-1][0], -2)]
    D.massa(122, 310, [(188.5, 'r1', 6), (270, 'r82', 6), (282, 'r3+1 o5+4 r4+4', 10), (291, 'r9', 8), (310, 'r7+2 r12-1', 8)], bij=[Polygon([(975-u, 188.5-v) for v, u in prof])], D=14); D.massa(597, 690, [(622, T, 18), (637, 'r3+1.5 r12-1.5', 3), (676, 'r36', 6)], D=14); helling(D, prof, 188.5, 1.65, 14, 54)
    D.los(lambda: (zijkant(), klosje(), g.vlak((621, 556, 661, 598), 8, 1), g.vlak((632, 282, 661, 557), 8, 1), g.kroon(620, 662, 622, T, 18, links=2, rechts=0, diep=1), g.vlak((612, 621, 662, 636), 3, 1)), 608, 14); D.wand(122, 690, 54, 40)
    # 3. Boogvenster tussen zuilen op versierde trommels, in een muur van baksteen.
    cx = 767.5; k = Kader(g, cx, 40); g.geveltop(598, 937, 813, 737, 'r5+2 o5+3 r3+1 r11+9 o6+4 r5+2', 'o7+6 r2+2', 40, 34); k.kroon(137.5, 841, 'r2+2 o5+4 r8+2 k3+6 r8+8 r3+4', 40); k.vlak(136.5, 840, 863, 40); k.kroon(136, 891, 'r8 r1+2 r9 o7+6 r3+2', 40); krulfries(g, 633, 902, 842, 862.4, 11, 39.6, 5)
    g.kroon(569, 966, 723, 'r3+2 r3+1 o6+5 r2+1 r7+4 o4+3 r1+1', 0, links=0, rechts=0, diep=26)
    def zuil():
        c = 650; g.vlak((615, 1246, 683, 1271), 55, 1); g.draai(c, 1247, 27, 't9+6 r1 r55 r2+2 t8+5 r1-5 s5+2 r1+1 t7+3 r1-6', 22); g.schacht(c, 1158, 1016, 21, 20, 22, 24); g.draai(c, 1017, 20, 'r2+1.5 r1-1 r20 r1+1 r2', 22); g.schacht(c, 992, 933, 19.2, 17.5, 22, 24); g.draai(c, 934, 17.5, 'r1+1 t5+2 r1-1', 22); g.kapiteel('korinthisch', c, 928, 891, 17, 22); w = lambda a, doe: draai_om(b, H, c, -22, a, doe)
        for a in (-75, -45, -15, 15, 45, 75): w(a, lambda q: acanthus(q, 0, 996, 1015, 9.5, 20.4))
        for a in (-60, 0, 60): w(a, lambda q: kop(q, 0, 1194, 15, 27, 'golf')); w(a, lambda q: [bloemblad(q, 0, 1232, 24, 9, d, 4, 27) for d in (0, -32, 32)])
        for a in (-30, 30): w(a, lambda q: slinger(q, -10, 1192, 10, 1192, 13, 5, 25)); w(a, lambda q: bloem(q, 0, 1220, 6, 5, 26))
        for a in range(-80, 81, 16): w(a, lambda q: bol(q, 0, 1175, 3, 4.4, hoog=3, uit=31, draai=24))
        g.kroon(669, 693, 1003, 'r3+1 o6+4 r3+2', 8, links=0, rechts=2, diep=20); g.vlak((672, 1249, 694, 1271), 10, 20); drie = Polygon([(680, 900), (735, 900), *cirkelboog(cx, 993, 98, 109, 153)]).buffer(0); g.vlak(drie.difference(drie.buffer(-2)), 7, 1); g.knop(692, 911, 9, 'k2+2.5 r1-1', 4); bloem_g(g, 692, 911, 7, 5, 5)
    beide(g, cx, zuil); gat = poort(693, 842, 1250, 993, 919); m.raam(gat, 2, 4); g.vlak((668, 890, 867, 1256), 4, 26, N, m.gat); m.gat = []; archivolt(g, cx, 993, 74.5, 'r8+1 r1+2 r7 o4+4 r2+1', 5); g.sluitsteen(cx, 893, 921, 11, 8.5, 18, zak=1); g.vlak((cx-12, 890, cx+12, 897), 21, 1); g.vlak((694, 1249, 841, 1271), 14, 20); g.vlak((692, 1249, 843, 1255), 17, 20)
    g.baksteen((569, 723, 966, 1248), 42, 26.4, [box(668, 890, 867, 1249), Polygon([(650, 830), (cx, 770), (885, 830), (885, 891), (650, 891)])], 0, 1.1); beide(g, cx, lambda: g.vlak((569, 1247, 650, 1271), 2, 26)); g.kroon(569, 966, 1293, 'r4+2 o8+5 r3+1 r8+3', 45, links=0, rechts=0, diep=26); g.vlak((569, 1292, 966, 1306), 45, 26)


@blad('036L', 'Vensterbekleedingen: twee moderne en twee Florentijnse vensters met zuilen, pilasters en een fronton', (20, -5), 1556)
def _(b, H):
    from i_26_zuilenorden import leeuwenkop
    g = Gevel(b, H); b.X = 9e3; m = Wand(g); z = lambda y: H-y
    # 1. Venster tussen zuilen met een versierde trommel, op een borstwering met consoles.
    cx = 236.5; k = Kader(g, cx, 18); beiden = lambda doe: beide(g, cx, doe); c1 = .898; b1, s1 = 'r3+2 r10+3 r2+6 r8.5 r2+1.5', 'o13+9 r2+1'
    g.geveltop(102, 371, 212, 146, b1, s1, 44, 24); hoek = math.degrees(math.atan2(66, 134.5))
    def tand(i, kant):
        t = 14.5+i*9.3; x, y = cx-kant*(t+3), 163+(t+3)*.4907+3.2; g.vlak(affinity.rotate(box(x-2.7, y-4.6, x+2.7, y+4.6), -kant*hoek, origin=(x, y)), 50.5, 1)
    g.samen(lambda: [tand(i, s_) for i in range(9) for s_ in (1, -1)]); g.vlak([(cx-7, 166), (cx, 162.5), (cx+7, 166), (cx+5, 175), (cx, 172.5), (cx-5, 175)], 50.5, 4)
    beiden(lambda: g.kroon(87, 104, 212.5, s1, 44, links=2, rechts=0, diep=1)); beiden(lambda: g.vlak((178, 205, 179, 212), 25.4, 1)); [g.vlak((x, 184, x+1, 206), 25.2, 1) for x in (221, 251)]
    k.kroon(134.5, 225, 'r10+13', 44); g.tanden(cx-131, cx+131, 225, 232, 30, 20, 4, .62); k.kroon(126.5, 239, 'o7+6 r7+1', 18); k.vlak(126.5, 238, 260, 18); k.kroon(126.5, 279.5, 'r6 r6+1 k4+3 r4.5+2', 18); k.kroon(126.5, 293.5, 'r7+2 r5+3 r2.5+1', 18)
    def zuil1():
        x = (123.5, 148.5); q = lambda on, T, u: g.kroon(*x, on, T, u, links=2, rechts=2, diep=1); q(239, 'o7+5 r7+1', 41); g.tanden(114, 158, 225, 232, 6, 47, 4, .62); g.vlak((x[0], 238, x[1], 260), 41, 1); q(279.5, 'r6 r6+1.5 k4+3 r4.5+2', 41); g.kroon(116, 155.5, 286, 'r5 r2+1', 47.5, links=2, rechts=2, diep=1)
        c = 135.8; g.draai(c, 305, 12.5, 't4+1.4 r8-1.4 r2+1.5 k5+5.5', 28); g.schacht(c, 442, 304, 14.8, 12.5, 28); g.draai(c, 451.5, 15, 't9.5+4.4', 28); g.draai(c, 525, 15.2, 'r74', 28); g.draai(c, 538, 17, 't8+4.4 r6-4', 28); g.vlak((114, 537, 157.5, 550), 50, 1); w = lambda a, doe: draai_om(b, H, c, -28, a, doe)
        for a in (-84, 0, 84): w(a, lambda q: (bol(q, 0, 488, 5.4, 8.4, hoog=3.2, uit=15), q.lijst([(8.5*math.sin(t), 488-11.5*math.cos(t)) for t in (-math.pi*i/12 for i in range(24))][::-1], 'r1.4+1.2', 15, 1), bol(q, 0, 455, 2, 2, hoog=2, uit=15), palmet(q, 0, 474, 11, 13, 5, 15), palmet(q, 0, 521, 13, 17, 5, 15)))
        for a in (-42, 42): w(a, lambda q: (steel(q, '-1.5,454 B4,466,5,474,0,484 B-5,494,-4,504,2,518', 1.2, 1, 15), steel(q, '1.5,454 B-4,466,-5,474,0,484 B5,494,4,504,-2,518', 1.2, 1, 15), bloem(q, 0, 484, 3.4, 5, 15.5), bloemblad(q, 0, 516, 11, 6, 0, 2.4, 15), bloemblad(q, 0, 455, 11, 6, 180, 2.4, 15)))
        g.vlak((110, 292, 159, 525), 18, 1); g.vlak((108.5, 524, 159, 538), 19.5, 1); g.vlak((105.5, 537, 159, 550), 22, 1)
    beiden(zuil1); k.vlak(77.5, 293, 297, 18); k.rand([(71.5, 545.5), (71.5, 301)], 'p4+4 r2+2', 6); m.raam((165, 301, 308, 545.5), 2, 3); g.vlak((160, 545, 313, 550), 12, 1)
    T1 = 'o7.5+5 r6+2 h4+3 r3+1'; k.kroon(130.5, 570, T1, 22); k.vlak(130.5, 569, 619, 22); k.kroon(130.5, 647, 'r21+6 o8-6', 22); g.omlijst((163, 575.5, 310, 611), 'r2.5+3 r1-1 r3.5-1.5', 22, 1)
    def voet1():
        q = lambda on, T, u: g.kroon(114.5, 157, on, T, u, links=2, rechts=2, diep=1); q(570, T1, 54); q(648.5, 'r22.5+6 o8-6', 54); ruit = Polygon([(135.7, 573), (153, 594), (135.7, 615), (118.5, 594)]); vak = box(119, 575, 152, 613); g.vlak(box(114.5, 569, 157, 619).difference(vak.difference(ruit)), 54, 1); g.vlak(vak, 52, 30)
        for sx in (0, 1):
            for sy in (0, 1): [bol(g, (121.5+dx) if not sx else (149.5-dx), (577.5+dy) if not sy else (610.5-dy), 1, 1, hoog=1, uit=52) for dx, dy in ((0, 0), (3.4, .6), (.6, 4), (6.4, .8), (.4, 8), (3.4, 3.6))]
        g.kroon(114.5, 157, 687.5, 'o7.5+6', 52, links=2, rechts=2, diep=1); boog = lambda d: rond(Polygon([(1, z(687)), *[(-(14-d*.4+(38-d)*math.cos(t)), z(687+(38-d*.6)*math.sin(t))) for t in (math.pi*i/28 for i in range(15))], (1, z(725-d*.6))])); fl = [(121, 126.3), (133, 138.6), (145, 150.6)]; x = 114.5
        for a, e in [*fl, (157, 157)]: g.zet(N, 1, x, a, boog(0)); x = e
        for a, e in fl: g.zet(N, 1, a-.1, e+.1, boog(3)); g.zet(N, 1, a-.1, e+.1, rond(Polygon([(1, z(687)), (-52, z(687)), (-51.6, z(693)), (1, z(693))]))); g.zet(N, 1, a-.1, e+.1, rond(Polygon([(1, z(725)), (-14, z(725)), (-24, z(721)), (1, z(721))])))
    beiden(voet1); T2 = 'r11.5 r3+2 o12+10 r3.5+4'; k.kroon(139.5, 680, T2, 56); g.kroon(68, 405, 680, T2, 6, links=0, rechts=0, diep=20); g.kroon(68, 405, 687.5, 'o7.5+5', 0, links=0, rechts=0, diep=20); g.kroon(68, 405, 570, 'o7.5+3 r6+1 h4+2 r3+1', 0, links=0, rechts=0, diep=20)
    blokrijen(g, (68, 128, 405, 550), [128, 173, 215, 258, 300, 341, 383, 424, 466, 507, 550], [*m.gat, box(125.8, 128, 128.4, 173), box(346, 128, 348.6, 173)]); g.vlak((68, 569, 405, 726), 0, 24); m.gat = []; g.vlak((120, 129, 354, 172), -3.4, 18)
    D = Doorsnee(g, 500, 566); pr = profiel(b1, s1, 44, c1); D.massa(130, 301, [(225, 'r19', 24), (225, 'r12+13', 44), (232, 'r7', 24), (239, 'o7+6 r7+1', 18), (260, 'r22', 18), (279.5, 'r6 r6+1 k4+3 r4.5+2', 18), (293.5, 'r7+2 r5+3 r2.5+1', 18), (301, 'r8', 18)], bij=[Polygon([(500-u, 176-v) for v, u in pr])], weg=[(536, 280, 580, 302), (524, 288, 580, 302)], D=14)
    helling(D, pr, 176, .489, 14, 50); D.massa(545, 726, [(570, T1, 22), (619, 'r50', 22), (647, 'r21+6 o8-6', 22), (680, T2, 56), (687.5, 'o7.5+5', 6), (726, 'r39', 14)], weg=[(539, 550, 580, 648), (533, 540, 580, 553)], D=14); D.los(lambda: (zuil1(), voet1(), g.vlak((87, 214.5, 160, 225.5), 57, 1)), 92, 1); D.wand(128, 726, 60, 50)
    # 2. Venster met Ionische zuilen, een meanderband en kransen op de postamenten.
    cx = 816.5; k = Kader(g, cx, 14); beiden = lambda doe: beide(g, cx, doe); m.raam((742, 330, 891, 627), 2, 3); k.rand([(74.5, 627), (74.5, 330)], 'r2+3 r3+1', 0); g.geveltop(681, 952, 257, 189, 'r3+2 k5+3 r5+1 r2+1', 'o8+6 r2+1', 40, 30); k.kroon(127, 268.5, 'r6 r5.5+2 r2.5+2', 40); k.vlak(115, 268, 296, 28); k.kroon(112, 321.5, 'r4 r7+1.5 r6.5+1.5 h4+3 r5.5+1.5', 26); [g.kroon(648, 985, 268.5, 'r6+3 r5.5+1 r2.5+1', 0, links=0, rechts=0, diep=20)]
    g.kroon(648, 985, 303.5, 'h4+3 r4+1', 0, links=0, rechts=0, diep=20)
    def zuil2():
        c = 717.5; g.vlak((700, 320, 737, 324), 31, 1); g.kapiteel('ionisch', c, 336, 323, 13.3, 14); g.schacht(c, 572, 335, 15.6, 13.3, 14, 20); g.draai(c, 590.5, 15.6, 'r4+6 h6-5 r1-1 t6+3.4 r2-2', 14); g.vlak((693.5, 590, 736.5, 628), 35, 1)
        g.kroon(693.5, 736.5, 613.5, 'r4+1.5', 35, links=2, rechts=2, diep=1); g.sier('meander', 4, (694, 614, 736, 626), 35, 2.8); g.kroon(693.5, 736.5, 639, 'p3+2 r5+3.5 r4+1', 35, links=2, rechts=2, diep=1); g.vlak((693.5, 638, 736.5, 683), 34, 1); krans_g(g, 715.5, 657, 14.6, 10, 18, 34); g.samen(lambda: [steel(g, v, 1.3, .9, 34) for v in ('715,673 B708,668,702,676,697,680', '716,673 B723,668,729,676,734,680')]); g.kroon(693.5, 736.5, 702, 'r12+6 h8-6', 34, links=2, rechts=2, diep=1)
        g.kroon(648, 738, 613.5, 'r4+1.5', 3, links=0, rechts=0, diep=20); g.vlak((648, 613, 738, 627), 3, 20); g.sier('meander', 4, (648, 614, 693, 626), 3, 2.8); vak = (640, 344, 681, 587.5); g.vlak((648, 268, 738, 610), 0, 24, N, [box(*vak)]); g.vlak((648, 340, 684, 590), -6, 18); g.lijst([(648, 587.5), (681, 587.5), (681, 344), (648, 344)][::-1], leden('r1.5+1 r1.5+1', 0), 0, 0, N, 1)
    beiden(zuil2); blokrijen(g, (648, 128, 985, 258), [128, 139, 177, 217, 258], (), 0, 3); g.vlak((737, 257, 896, 331), 0, 24); g.kroon(648, 985, 639, 'p3+1 r5+2 r4+1', 3, links=0, rechts=0, diep=20); g.vlak((648, 638, 985, 684), 0, 24); g.kroon(648, 985, 702, 'r12+4 h8-3', 0, links=0, rechts=0, diep=20); g.kroon(648, 985, 727, 'r4 r9+2 r3+1.5 o4+5 r5+6', 30, links=0, rechts=0, diep=24)
    def paneel3(x, y):
        """Wapentuig rond een ovaal schild: twee grote krullen met adelaarskoppen, een helmkam, hoorns, een fakkel, een beker en een pijl."""
        k = Klei((x-83.5, y-45.6, x+83.5, y+45.2), .7); ov = lambda a, e, dy=0, n=40: [(x+a*math.sin(t), y+dy-e*math.cos(t)) for t in (math.pi*2*i/n for i in range(n+1))]
        k.vorm(Polygon(ov(50, 30, 2)), 3, 7)
        for s_ in (1, -1):
            f = lambda *w: [(x+s_*a, y+e) for a, e in w]
            k.streng(vloei(f((30, 38), (44, 40), (56, 35), (60, 24), (54, 14))), 6, 5.4, 0, 3); [k.bol(x+s_*a, y+e, 1.2, 1.2, 6.4) for a, e in ((36, 40), (44, 40), (52, 37), (58, 30))]
            k.streng(vloei(f((3, 30), (18, 31), (34, 26), (47, 15), (53, 0), (50, -14), (42, -26), (30, -33), (16, -34))), 8, 8, 0, 5); k.groef(vloei(f((8, 31), (32, 27), (46, 15), (52, 0), (49, -14), (40, -26), (28, -33))), 1.6, 2.4)
            k.streng(voluut(x+s_*40, y+7, 8, s_, 180, 1.4, 24, .24), 3.2, 6.6, 0, 2); k.bol(x+s_*40, y+7, 2, 2, 7.4)
            for i in range(6): k.blad(f((34+i*2.4, -20+i*2.6), (39+i*2.2, -12+i*3.2), (47+i*.6, -5+i*3.4)), 6, 8.6-i*.5, 0, .8)
            k.bol(x+s_*33, y-19, 8, 8.4, 10, s_*-24).streng(f((28, -21), (22, -20), (18.6, -16.6)), 6.4, 9, 0, 1.4); k.groef(f((29, -15.6), (23, -16.4), (18.6, -15.6)), 1.4, 3).bult(x+s_*30.6, y-21, 2.4, 2, -3).bol(x+s_*30.6, y-21, 1.1, 1.1, 8.6)
        k.streng(ov(27, 18.4, 8), 3.6, 7.4).vorm(Polygon(ov(24, 15.6, 8)), 6, 9); [k.groef([(x+4*math.cos(t), y+8+3*math.sin(t)), (x+21*math.cos(t+.1), y+8+13*math.sin(t+.1))], 1.6, 2) for t in (math.pi*i/8 for i in range(16))]; [k.bol(x+6*math.cos(t), y+8+6*math.sin(t), 3, 3, 7.4) for t in (math.pi*i/3 for i in range(6))]; k.bol(x, y+8, 2.8, 2.8, 8.6)
        for i in range(-4, 5): t = math.radians(i*21); k.blad([(x, y-12), (x+13*math.sin(t), y-12-14*math.cos(t)), (x+20*math.sin(t), y-12-21*math.cos(t))], 7.4, 8.6-abs(i)*.4, 0, 1)
        k.streng([(x-15, y-11), (x, y-14), (x+15, y-11)], 5, 8.6)
        # links: een vogelkop met een kuif en daaronder een fakkel; rechts: een helmkam, een beker en een pijl
        k.bol(x-66, y-24, 8.4, 8.6, 7).streng(vloei([(x-64, y-18), (x-62, y-8), (x-68, y+4), (x-77, y+10)]), 8, 6.4, 0, 3).blad([(x-71, y-25), (x-80, y-19)], 5, 7); [k.blad([(x-62, y-28), (x-58+i*3, y-36+i*3), (x-54+i*2, y-40+i*7)], 5, 6.4, 0, .7) for i in range(3)]
        k.streng([(x-79, y+39), (x-60, y+20)], 9, 7, 0, 6.4); [k.groef([(x-79+a*18, y+39-a*18-4), (x-74+a*18, y+39-a*18+3)], 1.5, 3) for a in (.25, .55, .85)]; [k.blad([(x-60, y+20), (x-60+16*math.sin(math.radians(a)), y+20-15*math.cos(math.radians(a)))], 5.4, 7, 0, .7) for a in (-20, 12, 44, 76)]
        k.streng(vloei([(x+61, y-10), (x+58, y-24), (x+64, y-37), (x+74, y-36), (x+76, y-26), (x+70, y-22)]), 7, 7.4, 0, 3.4); [k.blad([(x+62+i*3, y-16+i), (x+68+i*3, y-10-i*2), (x+77, y-4-i*5)], 5.4, 6.6, 0, .8) for i in range(4)]
        k.bol(x+66, y+6, 14, 6, 6.6, -14).bult(x+66, y+5, 9, 3, -3, -14).streng([(x+58, y+9), (x+60, y+20)], 5, 6, 0, 3); k.streng([(x+48, y+16), (x+78, y+37)], 3.4, 5.6); [k.blad([(x+72+i*3, y+33+i*2), (x+78+i*1.5, y+28+i*6)], 4.4, 6, 0, .5) for i in (0, 1)]; k.blad([(x+58, y+40), (x+66, y+30), (x+77, y+22)], 7, 5.6)
        k.klaar(g, 5, N, .5)
    # 3. Florentijns venster: gecanneleerde pilasters met leeuwenkoppen, een meanderdorpel op leeuwenpoten en een gebeeldhouwd paneel.
    def kop3(x):                                                                      # de leeuwenkop in het fronton op zijn hals, smaller en hoger dan de gewone kop
        i = len(g.b.d); g.vlak(affinity.scale(Point(x, 861).buffer(1, 12), 27, 21), 45.4, -33); leeuwenkop(g, x, 861, .96, 43.6, 1, .8); g.b.d[i:] = [{'g': g.b.d[i:], 'm': [.87, 0, 0, round(.13*x, 2), 0, 1, 0, 0, 0, 0, 1.24, round(-.24*z(860), 2)]}]
    cx = 235.3; k = Kader(g, cx, 14); beiden = lambda doe: beide(g, cx, doe); c3 = .9076; b3, s3 = 'r5+3 r3.5+2 r15+1 o6.5+5 r3.6+2', 'o11.5+10 r2+1'; g.geveltop(68, 402.6, 895, 817, b3, s3, 44, 34); kop3(235.8)
    ry = lambda x, d: 817+(cx-x)*.4663+d; g.samen(lambda: golven(g, (104, ry(104, 22.5)), (211, ry(211, 22.5)), 9, 3.6, 8.5, 50)); g.samen(lambda: golven(g, (2*cx-104, ry(104, 22.5)), (2*cx-211, ry(211, 22.5)), 9, 3.6, 8.5, 50)); g.vlak((cx-165, 893, cx+165, 897), 44, 1)
    k.kroon(161, 917, 'p12-3 h7+3 r2.5+1.5', 53); golven(g, (76, 914.5), (226, 914.5), 9, 3.5, 8, 53); golven(g, (2*cx-76, 914.5), (2*cx-226, 914.5), 9, 3.5, 8, 53); [bloemblad_g(g, cx, 914.5, 9, 4.4, a, 2, 52) for a in (0, -38, 38)]
    k.kroon(138.5, 924.5, 'r2 r1.5+1 o4.5+4', 20); k.vlak(105, 924, 949, 14); g.omlijst((131.5, 926, 2*cx-131.5, 945), 'r1.5+1.5', 14, 1); k.kroon(138.5, 956.5, 'o6.5+4 r2+1', 14)
    def pil3():
        g.vlak((97, 924, 128.5, 949), 19, 1); g.pijpen((98, 924.5, 127.5, 949), 3, 22, 3, .14, 1); q = lambda on, T, u: g.kroon(97, 128.5, on, T, u, links=2, rechts=2, diep=1); q(956.5, 'o6.5+4 r2+1.5', 22); g.vlak((97, 956, 128.5, 973), 18, 1); g.omlijst((98.5, 957.5, 127, 971.5), 'r1.2+1.6', 18, 1)
        g.samen(lambda: [steel(g, [(x, 971), (x+13, 958)] if s_ > 0 else [(x+13, 971), (x, 958)], .8, .8, 18.4) for x in (98.8, 106.4, 113.6) for s_ in (1, -1)]); g.vlak((97, 972, 128.5, 1016), 12, 1); leeuwenkop(g, 112.8, 995, .5, 12, 1, .5); g.kroon(97, 128.5, 1018.5, 'p2+4 r1.5', 13, links=2, rechts=2, diep=1); g.vlak((97, 1018, 128.5, 1024.5), 14, 1); [g.vlak([(98+x*6, 1019), (104+x*6, 1019), (101+x*6, 1023.6)], 15.4, 2) for x in range(5)]
        schacht = Polygon([(97, 1024), (128.5, 1024), (123, 1196), (100.5, 1196)]); fl = [Polygon([(a, 1040), (e, 1040), (e2, 1184), (a2, 1184)]) for a, e, a2, e2 in ((101, 105.6, 102.8, 105.4), (107.2, 111.2, 107.6, 110.2), (112.8, 117, 112.2, 114.8), (119.4, 123.8, 117, 119.8))]; g.vlak(schacht.difference(unary_union(fl)), 13, 1, klein=.2); g.vlak(schacht, 10.6, 10)
        for q_ in fl: d = q_.intersection(box(0, 1138, 9e3, 1183)); g.vlak(d.buffer(-.5), 12, 1, klein=.2); x = q_.bounds; bol(g, (x[0]+x[2])/2, 1035, 1.5, 1.5, hoog=1.5, uit=13); bol(g, (d.bounds[0]+d.bounds[2])/2, 1188.3, 1.2, 1.2, hoog=1.2, uit=13)
        g.vlak((96, 1016, 128.5, 1206), 5, 1); g.kroon(100.5, 123.5, 1205.5, 'r1.5+2.5 r3-2 r1.5+1.5 t3+.8 r1-1.6', 13, links=2, rechts=2, diep=1); g.kroon(96, 126.5, 1211.5, 'r1+5 k5-4.6', 15, links=2, rechts=2, diep=1); g.vlak((89, 1211, 133.5, 1219), 22, 1); g.vlak((86, 1218, 135, 1230.5), 25, 1); bol(g, 137.5, 1227.5, 5.6, 2.4, hoog=5, uit=10); g.vlak((84, 1228.5, 138, 1230.5), 27, 1)
    beiden(pil3); k.rand([(86, 1230), (86, 974)], 'r11+4 r2.5+3 r4.5+1 r2+1', 0); m.raam((149.3, 974, 321.3, 1224.5), 2, 3); g.vlak((138, 1224, 2*cx-138, 1231), 8, 1)
    g.vlak((75, 1230, 2*cx-75, 1259.5), 45, 1); g.omlijst((77.5, 1232.5, 2*cx-77.5, 1257), 'r1.2-1.4', 45, 1); g.sier('meander', 10, (83, 1236, 2*cx-83, 1253), 45, 3)
    k.kroon(149, 1264.5, 'o3+3 r2+1', 10); k.vlak(105, 1263, 1289, 10); golven(g, (139, 1286), (228, 1286), 3, 8.4, 20.5, 10, 1.7, 1.6); golven(g, (2*cx-139, 1286), (2*cx-228, 1286), 3, 8.4, 20.5, 10, 1.7, 1.6); [bloemblad_g(g, cx, 1286, 11, 5, a, 2.4, 10) for a in (0, -36, 36)]; k.kroon(105, 1291.5, 't3+2', 8)
    def wang3():                                                                      # de zijkant van de console: drie ribben langs de bocht, een krul met een blad en twee knopjes
        krul_g(g, 495, 1318, 8, -1, 100, 1.7, .22); steel(g, '501.4,1295 B494,1301,487.6,1308,487.2,1317', 1.2, 1.5, 0, 1.6); [bol(g, x, 1297.6, 1.8, 1.8, hoog=1.6, uit=0) for x in (476.4, 483)]; [bloemblad_g(g, 498, 1329, l, 5, a, 2, 0) for a, l in ((180, 15), (150, 10), (210, 11))]
        for p in ('473.6,1302 B470,1308,469,1314,469.6,1321 B471.6,1335,484.6,1348,490.8,1363.6', '478.6,1302 B475,1308,474,1313,474.6,1320 B477,1333,488.4,1346,494,1362.6', '483.4,1303 B480,1309,479,1313,479.6,1319 B482,1331,492,1344,497.2,1361'): steel(g, p, 1.5, 1, 0, 1.8)
    C = Console(g, 503, -1, '503,1291 470,1291 B466,1300,463,1310,464,1322 B466,1338,480,1350,488,1366 503,1366', None, wang3, 2); B = Console(g, 503, -1, '503,1371 487,1371 B486,1380,485,1386,481,1391 S474,1396 B466,1400,465,1408,468,1412 503,1412', None, None)
    def poot():
        g.kroon(90, 131, 1264.5, 'o3+2.5 r2+1', 36, links=2, rechts=2, diep=1); g.vlak((90, 1264, 131, 1279), 32, 1); g.vlak((88, 1264, 133, 1268.5), 36, 1); [krul_g(g, x, 1273, 8.6, s_, 90, 1.6, .24, uit=35) for x, s_ in ((91, 1), (130, -1))]; [g.zet(N, 7, x, z(1273), [-36, 0, -36, 8, 0, 8]) for x in ()]
        g.samen(lambda: [bol(g, x, 1274, 2.6, 3.6, hoog=3, uit=32) for x in (103, 110.5, 118)]); [g.vlak(Point(x, 1273).buffer(8.4, 8), 35, 1) for x in (91, 130)]; g.vlak((91, 1278, 130.5, 1289), 34, 1); [g.knop(x, 1283.3, 2.8, 'k1.4+1.4 r.4-1', 34) for x in (98, 110.3, 123.5)]; g.kroon(91, 130.5, 1292, 't3.4+2', 34, links=2, rechts=2, diep=1)
        for x in (91, 111.3):
            C.voor(x, x+18, [(x, x+2.4), (x+5, x+7.2), (x+10.8, x+13), (x+15.6, x+18)], 2, (), None); g.kroon(x, x+18, 1372.5, 't5+2', 16, links=2, rechts=2, diep=1); B.voor(x+1.5, x+16.5, [(x+1.5, x+3), (x+6, x+7.5), (x+10.5, x+12), (x+15, x+16.5)], 1.6, (), None)
            for i in range(4): bol(g, x+1.6+i*4.9, 1395, 2.9, 7.5, hoog=8, uit=22); bol(g, x+1.4+i*5, 1405, 2.9, 7, hoog=9, uit=26); bloemblad_g(g, x+1.4+i*5, 1405, 7.5, 3, 180, 3, 33)
        T = 'r35+2.6 r1-1'; g.vlak((86, 1411, 134, 1420), 36, 1); g.vlak((86, 1438, 133, 1475), 34, 1); g.kroon(86, 133, 1439.5, 'o3.5+3 r2.5+.5 r14.5+1', 34, links=2, rechts=2, diep=1); g.vlak((83, 1474, 135.5, 1488), 37, 1)
    beiden(poot); g.kroon(50, 420, 1439.5, 'o3.5+3 r2.5+.5 r14.5+1', 0, links=0, rechts=0, diep=24); g.vlak((50, 1438, 420, 1475), 0, 24); g.vlak((50, 1474, 420, 1488), 3, 24)
    vak = (cx-86.5, 1306.5, cx+86.5, 1403); g.omlijst(vak, 'r3+3 r5-1.5 r2-3', 6, 1); paneel3(cx, 1355); g.vlak(box(105, 1291, 2*cx-105, 1420), 5, 24); m.muur((50, 796, 420, 1440)); m.gat = []
    D = Doorsnee(g, 503, 533); pr = profiel(b3, s3, 44, c3); D.massa(802, 974, [(897, 'r25', 34), (917, 'p12-3 h7+3 r2.5+1.5', 53), (924.5, 'r2 r1.5+1 o4.5+4', 20), (949, 'r25', 14), (956.5, 'o6.5+4 r2+1', 14), (974, 'r18', 12)], bij=[Polygon([(503-u, 872-v) for v, u in pr])], D=10); helling(D, pr, 872, .466, 10, 40); D.massa(1224, 1488, [(1231, 'r6', 8), (1259.5, 'r29', 45), (1264.5, 'o3+3 r2+1', 10), (1289, 'r26', 10), (1291.5, 't3+2', 8), (1420, 'r130', 5), (1439.5, 'o3.5+3 r2.5+.5 r14.5+1', 0), (1488, 'r14', 3)], D=10); D.los(lambda: (pil3(), poot()), 80, 1); D.wand(797, 1488, 50, 40)
    D.los(lambda: (g.vlak(box(150, 1006, 200, 1008), 1, 1), kop3(95.8)), 80, 1); u = 474.5; g.zet(STAAL, 2, z(1219), z(912), [u-1.5, -3, u+1.5, 0])
    for y in (943, 968, 996, 1025, 1053, 1082, 1108, 1136, 1163, 1192): bol(g, u, y, 4.4, 4.4, hoog=4.4, uit=1.5, mat=STAAL); g.zet(STAAL, 0, -3, 0, [u, z(y+1.4), 504, z(y-1.4)])
    # 4. Florentijns venster tussen penanten van bergsteen, met kleine consoles onder de kroonlijst.
    cx = 807.8; k = Kader(g, cx, 14); beiden = lambda doe: beide(g, cx, doe); rijen_ = [849, 882, 915, 947, 980, 1014.5, 1046, 1075.5, 1106, 1136, 1167, 1197.5, 1228, 1258, 1287, 1318, 1348, 1378.5, 1409.5, 1440.5]
    g.geveltop(668, 947.6, 947, 887, 'r4+2 r11+10 o5+3 r4+2', 'o13+9 r3+1', 14, 6); k.kroon(133.3, 964.5, 'r11 o5+4 r3.5+1', 26); k.kroon(110, 968.5, 'o4+3', 12); k.vlak(105.3, 968, 996, 6)
    con = Console(g, 0, -1, '0,966 -15,966 B-20,968,-20,978,-14,982 S-4,994 0,994', None, lambda: krul_g(g, -13, 973, 5.2, -1, 180, 1.4, .24), .8); con2 = lambda x, w: con.voor(x, x+w, (), 2, (), None)
    beiden(lambda: (con2(702.5, 11.5), con2(719, 12), con2(761, 11.5))); con2(cx-5.7, 11.4); [g.omlijst((x, 971.5, x+20, 991.5), 'r1.6+1.4', 6, 1) for x in (736, 776.6, 2*cx-796.6, 2*cx-756)]
    beiden(lambda: g.samen(lambda: [krul_g(g, 693.5, 972.5, 6.4, -1, 180, 1.4, .24, '703,994 B700,984,688,984,687.1,972.5', uit=3)])); k.kroon(104, 1015, 'r5 r5.5+1 r2+1 h4+4 r3+1', 14)
    def pil4():
        q = lambda on, T, u=18: g.kroon(703.5, 732, on, T, u, links=2, rechts=2, diep=1); q(1015, 'r5 r5.5+1 r2+1 h4+4 r3+1', 18); q(1039.5, 't4+1.6 r7-1.6 r2+1 k4+2.6 r2+.6 r6 r1.5+2'); vlak_ = box(703.5, 1039, 732, 1247); v1, v2 = box(706.5, 1041.5, 729.5, 1244.5), box(712, 1047, 723.6, 1239); g.vlak(vlak_.difference(v1), 18, 1); g.vlak(v1.difference(v2), 15, 1); g.omlijst(v1.bounds, 'r1.4-1.4', 18, 1); g.vlak(v2, 17, 17); g.omlijst(v2.bounds, 'r1.4+1.2', 15, 1)
        q(1251.5, 'r2+2.4 h3-2.2'); g.vlak((698.5, 1251, 735.5, 1259), 23, 1); q(1281.5, 'o6.5+5'); g.vlak((702.5, 1281, 733.5, 1426), 18, 1, N, [box(a, 1332.5, e, 1420) for a, e in ((706, 711.3), (714.5, 720), (723.6, 729))]); g.vlak((704, 1331, 732, 1422), 15.4, 1); [bol(g, x, 1392, 1.9, 27, hoog=2.4, uit=15) for x in (708.6, 717.2, 726.3)]; g.kroon(702.5, 733.5, 1440.5, 'r11+4 o5-4', 18, links=2, rechts=2, diep=1)
        for a, e in zip(rijen_, rijen_[1:]): vast(g, (612, a, 655.5, e), uit=23, r=5.5, voeg=3.4, diep=1)
        g.vlak((612, 849, 652, 1441), 18.6, 24)
    beiden(pil4); vensterwand = box(650, 849, 2*cx-650, 1441); m.raam((744, 1027, 2*cx-744, 1258.5), 2, 3); g.vlak((733, 1014, 2*cx-733, 1259), 10, 10, N, m.gat); k.kroon(121.5, 1274.5, 'r7.5 o5+2 r4+5', 25); k.kroon(106, 1281.5, 'o6.5+4', 9); k.vlak(105, 1281, 1294, 10); g.vlak((733, 1292, 2*cx-733, 1426), 8, 1); g.omlijst((745, 1305, 2*cx-745, 1408), 'r1.4+1.4', 8, 1); k.kroon(70, 1440.5, 'r11+3 o5-3', 9)
    blokrijen(g, vensterwand.bounds, rijen_, m.gat); m.gat = []; g.kroon(612, 2*cx-612, 1459.5, 'r6 t13+6', 34, links=0, rechts=0, diep=22); [g.vlak((a+.5, 1459, e-.5, 1489), 36, 24) for a, e in ((612, 746), (746, 2*cx-746), (2*cx-746, 2*cx-612))]


def stenen(g, rijen_, gaten=(), uit=0, voeg=1.2, diep=24, mat=N, diepe=0):
    """Blokwerk met eigen stootvoegen: `rijen_` = [(y0, y1, [x, ...])] met de grenzen van de blokken per laag; `diepe` geeft gebroken randen en een diepe voeg."""
    if diepe: weg = unary_union([g.vorm(o) for o in gaten]); return diepe_blokken(g, [d for y0, y1, xs in rijen_ for a, e in zip(xs, xs[1:]) for d in delen(box(a, y0, e, y1).difference(weg)) if d.area > 4], uit, voeg, mat=mat, diep=diep)
    for y0, y1, xs in rijen_:
        for a, e in zip(xs, xs[1:]):
            q = box(a+voeg/2, y0+voeg/2, e-voeg/2, y1-voeg/2)
            for o in gaten: q = q.difference(o)
            for d in delen(q):
                if d.area > 2: g.vlak(d, uit, diep, mat)
    v = box(min(r[2][0] for r in rijen_)+1, rijen_[0][0]+1, max(r[2][-1] for r in rijen_)-1, rijen_[-1][1]-1)
    for o in gaten: v = v.difference(o)
    for d in delen(v): g.vlak(d, uit-1.6, diep-1, MORTEL)


def voeglijn(g, p, q, uit, dik=.8):
    """Een stootvoeg als donkere lijn op een vlak."""
    d = LineString([p, q]).buffer(dik/2, cap_style=2); g.vlak(d, uit+.25, 1, LOOD, klein=.1)


def kozijn(g, m, vak, ruiten, uit=-9, diep=14, glas=5):
    """Een houten kozijn in een opening: `ruiten` zijn de glasvakken; het raamhout staat om elke ruit iets naar voren."""
    m.gat.append(box(*vak)); r = [box(*v) for v in ruiten]; g.vlak(vak, uit, diep, HOUT, r); [g.vlak(d.buffer(.6), uit-glas, diep-glas, GLAS) for d in r]


# ---- Wapentuig en linten voor smalle panelen ----
def trommel(g, x, y0, y1, b, uit=0, n=5):
    for y in (y0, y1): g.vlak((x-b/2-.8, y-1, x+b/2+.8, y+1), uit+4, 1)
    g.samen(lambda: [bol(g, x-b/2+b*(i+.5)/n, (y0+y1)/2, b/n*.46, (y1-y0)/2, hoog=3.2, uit=uit) for i in range(n)])


def harnas(g, x, y0, y1, b, uit=0, mouw=1):
    h = y1-y0; bol(g, x, y0+h*.56, b*.3, h*.3, hoog=4.6, uit=uit); [bol(g, x+s_*b*.17, y0+h*.3, b*.21, h*.24, hoog=5, uit=uit) for s_ in (1, -1)]; g.lijst([(x-b*.16, y0+h*.04), (x, y0+h*.1), (x+b*.16, y0+h*.04)][::-1], 'r1.2+4.4', uit, 0)
    if mouw: [(bol(g, x+s_*b*.42, y0+h*.24, b*.15, h*.22, hoog=4, uit=uit), g.vlak((x+s_*b*.42-b*.13, y0+h*.44, x+s_*b*.42+b*.13, y0+h*.53), uit+3, 1)) for s_ in (1, -1)]
    [bloemblad_g(g, x+i*b*.12, y0+h*.8, h*.22, b*.14, 180-i*7, 3, uit) for i in (-2, -1, 0, 1, 2)]


def lint_(g, x, y, b, h, uit=0):
    """Twee fladderende linten aan weerszijden van een steel."""
    for s_ in (1, -1): steel(g, vloei([(x, y), (x+s_*b*.45, y-h*.05), (x+s_*b*.45, y+h*.4), (x+s_*b*.2, y+h*.55), (x+s_*b*.3, y+h*.8), (x+s_*b*.5, y+h)], 4), 1.1, .6, uit)


def helm(g, x, y, r, kant=1, uit=0):
    bol(g, x, y, r, r*.95, hoog=r*.8, uit=uit); [bloemblad_g(g, x-kant*r*(.2+.22*i), y-r*.7+i*r*.3, r*1.1, r*.5, -kant*(8+i*30), 2.6, uit) for i in range(4)]; g.lijst([(x-r*.9, y+r*.55), (x+r*1.05, y+r*.35)][::-1], 'r1.4+3', uit, 0); bloemblad_g(g, x+kant*r*.7, y+r*.2, r*.7, r*.5, kant*100, 2, uit+1)


def kruis(g, x, y0, y1, b, uit=0, punt=1):
    """Twee gekruiste fakkels of pijlen met een strik op het kruispunt."""
    for s_ in (1, -1): steel(g, [(x-s_*b/2, y1), (x+s_*b/2, y0)], 1.1, 1.1, uit+(.6 if s_ > 0 else 0)); punt and [bloemblad_g(g, x+s_*b/2, y0+2, 6, 3.6, s_*30+d, 2, uit) for d in (-26, 0, 26)]
    bol(g, x, (y0+y1)/2, 2, 2, hoog=3, uit=uit)


def schild(g, x, y, a, h, draai=0, uit=0): bol(g, x, y, a, h, hoog=2.4, uit=uit, draai=draai); bol(g, x, y, a*.72, h*.78, hoog=3.6, uit=uit, draai=draai); bol(g, x, y, a*.25, h*.2, hoog=5, uit=uit, draai=draai)


@blad('037L', 'Vensterbekleedingen: twee Venetiaanse boogvensters en vier moderne vensters', (18, -6), 1516)
def _(b, H):
    g = Gevel(b, H); b.X = 9e3; m = Wand(g); z = lambda y: H-y
    # 1. Venetiaans venster: zuilen op versierde trommels, medaillons aan linten en consoles onder de dorpel.
    cx = 316; k = Kader(g, cx, 10); beiden = lambda doe: beide(g, cx, doe); g.geveltop(163, 469, 250, 175.5, 'r2+1.5 o6.5+4 r4+2 r7+1 o4.5+4 r2.5+1', 'o9+6 r2+1', 24, 12); g.knop(cx, 229, 16, 'k1.6+2 r1-.8', 12)
    k.kroon(130, 275.5, 'h4+4 r4.5+1 o5+6 r1.5+1 r5+5 o3.5+4 r2+1', 20); k.vlak(130, 275, 308, 20); g.vlak([(cx, 282), (cx+10.5, 292.5), (cx, 303), (cx-10.5, 292.5)], 22, 1); beiden(lambda: g.knop(202, 291.5, 10.8, 'k1.5+2 r1-.8', 20)); k.kroon(130, 337.5, 'r4+1 r1.5+1 r8+1 r1.5+1.5 r8+.5 p3+3 r4+1', 20)
    def zuil1():
        c = 199.5; g.kapiteel('korinthisch', c, 374, 337, 13.4, 14); g.draai(c, 379.5, 13.6, 'r1.5+1.4 t4.5+2.2 r.5-2', 14); g.schacht(c, 652.5, 379, 19.5, 13.6, 14); g.draai(c, 674.5, 22, 'h5+4 t5.5+3 r.6-8 s4-1 r1+.6 t4.5+2.6 r1-1.4', 14); g.draai(c, 730, 22, 'r56', 14); g.draai(c, 744, 27, 't4.5+3 r2-3 s5-3 r3+2', 14); g.vlak((168, 743, 230.5, 751), 45, 1); w = lambda a, doe: draai_om(b, H, c, -14, a, doe)
        for a in (-88, 0, 88):
            w(a, lambda q: (q.knop(0, 688, 7, 'k1.6+2 r1.4 r.1-1.5', 22), bol(q, 0, 688, 2.6, 2.6, hoog=2.4, uit=22), strik(q, 0, 677.5, 14, 6, 1.6, 22), q.draai(0, 729.5, 5, 'r1.4 r.1-3 r3 k3.6+4.6 r1.6+.6 r.1-1.4 k3-4', 22, 712)))
        for s_ in (1, -1):
            for j in range(12): t = j/11; w(s_*(5+t*78), lambda q: bol(q, 0, 697+(1-(2*t-1)**2)*17+t*2, 2+.9*math.sin(math.pi*t), 2.3, hoog=3, uit=22))
            for a, y in ((22, 684), (27, 682), (31, 687), (28, 694), (33, 699), (30, 705), (67, 684), (62, 682), (58, 687), (61, 694), (56, 699), (59, 705)): w(s_*a, lambda q: bol(q, 0, y, 1.2, 3.6, hoog=1.6, uit=22, draai=s_*14))
    beiden(zuil1); gat = poort(240.5, 2*cx-240.5, 751, 435, 359.5); m.raam(gat, 2, 4); archivolt(g, cx, 435, 75.5, 'r13 r5.5+2 r2.5+1.5', 6)
    def pier1():
        g.vlak((227.5, 443, 240.5, 751), 6, 1); g.vlak((219.5, 434, 227.6, 751), 9, 1); g.kroon(228, 240.5, 444.5, 'p5+5.5 r2.6 p2.4-4', 6, links=2, rechts=2, diep=1); drie = Polygon([(220.5, 345), (268, 345), *cirkelboog(cx, 435, 101, 118, 160)]).buffer(0); g.vlak(drie.difference(drie.buffer(-4.2)), 8, 1); g.vlak(drie.buffer(-7), 5.5, 1)
    beiden(pier1); g.vlak(box(186, 337, 2*cx-186, 751).difference(unary_union(m.gat)), 5, 1)
    def medaillon():
        x, y = 117.5, 402; g.vlak(Point(x, y).buffer(52, 32), 4, 1); g.lijst(cirkelboog(x, y, 42, 450, 90, stap=6), 'r3+4 r5.4-2.4 r2.4+3', 4, 1); s = pad('117.5,444 B104,432,88,420,88,402 B88,392,90,380,99,379.5 B104,380,100,386,104,387.5 B112,388,117,380,117.5,372'); s = [*s, *[(2*x-a, e) for a, e in s[::-1]]]; q = Polygon(s).buffer(0); g.vlak(q, 7.4, 1); g.vlak(q.difference(q.buffer(-4)), 10, 1); rijk(g, 7.4, lambda: [bloem(g, x, e, 5.8, 7, 7.4, lagen_=1) for e in (395, 420)]); g.vlak(LineString(pad('93,411 B104,411,108,407,117.5,407 B127,407,131,411,142,412.5')).buffer(.8), 9, 1)
        g.draai(x, 373, 6.5, 'k4-1 r1-1.5 r6-1 r2+1', 4); g.draai(x, 350, 3, 'r3+1.6 k5-2 r3+1.5 r1+9 k3.6+2 r1.4-1.6 h14-12 k7+1 t6-.6', 5)
        for s_ in (1, -1): steel(g, vloei([(x+s_*7, 349), (x+s_*11, 339), (x+s_*19, 332.5), (x+s_*28, 332)]), 2, 4.6, 5); steel(g, vloei([(x+s_*3, 454), (x+s_*4, 465), (x+s_*12, 471), (x+s_*21, 473), (x+s_*24, 482), (x+s_*20, 494), (x+s_*22, 506)]), 2.8, 4.4, 2); steel(g, vloei([(x+s_*1.4, 454), (x+s_*3, 470), (x+s_*12, 476), (x+s_*18, 482), (x+s_*13, 495), (x+s_*11, 506)]), 1.6, 3.2, 1)
    beiden(medaillon)
    def console1():
        T = 'r6 o5+5 r1+4 p6+6 r5+7 o4+5 r1.5+1'; g.kroon(167, 229, 780.5, T, 38, links=2, rechts=2, diep=1); g.vlak((167, 780, 229, 815), 38, 1); g.kroon(167, 229, 821.5, 'r2+1 t4.6+3', 37, links=2, rechts=2, diep=1); [(g.vlak(Point(198+s_*31, 792).buffer(11.4, 16), 38, 1), krul(g, 198+s_*31, 792, 11.5, -s_, 90, 1.5, .24, f'{198+s_*20},780.6 {198+s_*31},780.5', 38)) for s_ in (1, -1)]; g.vlak((176, 780, 220, 782), 41, 1); [(bol(g, 178+i*6.7, 786, 2.4, 3.6, hoog=3.4, uit=38), i and bol(g, 174.7+i*6.7, 786.4, .7, 3, hoog=2.4, uit=38)) for i in range(7)]; g.vlak((172, 789, 224, 790.4), 39.4, 1)
        g.kroon(193, 203, 842.5, 'h21+24', 12, links=2, rechts=2, diep=1)
        bol(g, 198, 847.5, 6, 6, hoog=6, uit=6); bol(g, 198, 853, 2.6, 2.6, hoog=3, uit=6); [bloemblad(g, 198+a*.1, 843, 9, 5, 180+a, 3, 9) for a in (-34, 0, 34)]
    beiden(console1); T = 'r6 r6+1 r3+1 o7+11 r5.5+10 o5+5 r2+1'; g.kroon(65, 567, 786.5, T, 0, links=0, rechts=0, diep=24); vak = box(255, 800, 2*cx-255, 870); zij = lambda: g.vlak((155, 786, 240, 862), 4, 1)
    g.vlak(box(124, 786, 567, 862).difference(unary_union([vak, box(40, 798, 141, 870), box(2*cx-141, 798, 592, 870)])), 0, 24); g.vlak((124, 798, 567, 862), -5, 19); beiden(zij); g.lijst([(255, 862), (255, 800), (2*cx-255, 800), (2*cx-255, 862)][::-1], leden('r3.6-1.5 r1.6-1.5', 0), 0, 0, N, 1); [g.lijst(q, leden('r3.6-1.5 r1.6-1.5', 0), 0, 0, N, 1) for q in ([(141, 862), (141, 798), (124, 798)], [(567, 798), (2*cx-141, 798), (2*cx-141, 862)])]
    # Links de console van opzij, met de doorgesneden muur waar hij uit steekt.
    g.vlak((60, 786, 70, 862), 31, 24); q = Polygon(pad('69,781 109,781 110,794 110,821 B94,823,84,830,82,843 69,843')); g.vlak(q, 31, 24); g.vlak((69, 814.6, 112, 821), 34, 24); g.vlak((69, 780, 112, 782.4), 33, 24); g.vlak(Point(108, 793).buffer(11, 16), 33, 24); krul(g, 108, 793, 11, -1, 90, 1.5, .24, '96,782 108,782', 33)
    [(bol(g, 74+i*6.7, 787, 2.4, 3.6, hoog=3.4, uit=31), i and bol(g, 70.7+i*6.7, 787.4, .7, 3, hoog=2.4, uit=31)) for i in range(4)]; bol(g, 76, 848, 6, 6, hoog=6, uit=28); bol(g, 76, 854, 2.6, 2.6, hoog=3, uit=28); [bloemblad(g, 76+a*.1, 844, 9, 5, 180+a, 3, 30) for a in (-34, 0, 34)]; g.vlak((70, 842, 82, 856), 28, 24)
    sp = lambda *v: [*v, *[2*cx-x for x in v[::-1]]]; stenen(g, [(160, 206, sp(65, 127, 211)), (206, 274.5, sp(65, 127)), (274.5, 364.5, sp(65, 70, 155)), (364.5, 455.5, sp(65)), (455.5, 537.5, sp(65, 86, 150)), (537.5, 619, sp(65, 117)), (619, 679, sp(65, 89, 144)), (679, 751, sp(65, 127))], m.gat, voeg=2.6, diepe=1); m.gat = []
    # 2. Venetiaans boogvenster met gebeeldhouwde pilasters, een fries van palmetten en een eierlijst onder de dorpel.
    cx = 808; k = Kader(g, cx, 10); beiden = lambda doe: beide(g, cx, doe); g.geveltop(664, 952, 217, 166.5, 'r3.5+4', 'o8.5+6 r4+1', 20, 14, True); L, R = 588, 1028
    T = 'r4+2 o8+7 r5+1'; g.kroon(L, R, 234.5, T, 4, links=0, rechts=0, diep=24); k.kroon(147, 234.5, T, 18); g.vlak((L, 234, R, 260), 4, 24); k.vlak(147, 234, 260, 18); g.kroon(L, R, 268.5, 'r3.5+2 t6+3 r.5-3', 0, links=0, rechts=0, diep=24)
    def fries(x0, x1, u, c):
        def een(i):
            x = c+i*24.3
            if not x0+5 < x < x1-5: return
            if i % 2: [bloemblad(g, x, 257, l, w_, a, 3, u) for l, w_, a in ((22, 5.4, 0), (20, 5, 26), (20, 5, -26), (14, 4.4, 52), (14, 4.4, -52))]
            else: bloem(g, x, 249.5, 4.6, 5, u); [bloemblad(g, x, 248.5, l, 4.2, a, 2.4, u) for l, a in ((9.5, 180), (11, 128), (11, 232), (8.5, 90), (8.5, 270))]
        g.samen(lambda: [een(i) for i in range(-9, 10)]); n = max(8, int((x1-x0)/3)); f = lambda x: 247-9.5*math.cos(math.pi*(x-c)/24.3); steel(g, [(x0+(x1-x0)*i/n, f(x0+(x1-x0)*i/n)) for i in range(n+1)], 1.6, 1.6, u)
    [rijk(g, q[2], lambda: fries(*q), 2) for q in ((661.5, 2*cx-661.5, 18, 811), (L, 660, 4, 811-24.3), (2*cx-660, R, 4, 811+24.3))]
    def kandelaber(x):
        u = 9; [bloemblad(g, x, 285, l, 4, a, 2, u) for l, a in ((10, 0), (10, 44), (10, -44), (8, 82), (8, -82))]; steel(g, [(x, 285), (x, 314)], 1.2, 2, u); [bloemblad(g, x, y, 13, 4.4, s_*a, 2.6, u) for y, a in ((300, 24), (311, 30)) for s_ in (1, -1)]; [bloemblad(g, x+s_*4, 299, 9, 3.4, s_*160, 2, u) for s_ in (1, -1)]; g.vlak((x-9, 314.5, x+9, 318), u+4, 1); bol(g, x, 323, 6.4, 6, hoog=5, uit=u); [bol(g, x+s_*8.6, 326+4*i, 1.4, 1.7, hoog=1.8, uit=u) for s_ in (1, -1) for i in range(7)]; [bloemblad(g, x, 341, 12, 4.4, a, 3, u) for a in (0, 28, -28)]; g.draai(x, 362, 7, 'r1.6 h3-5 k3 r1-.6 k10+4 r2+1 r.1-3', u, 340)
    def blok2():
        g.kroon(662, 697.5, 268.5, 'r3.5+2 t6+3', 14, links=2, rechts=2, diep=1); q = lambda y0, y1, v: (g.vlak(box(v[0], y0, v[1], y1).difference(box(*v[2])), 14, 1), g.vlak(v[2], 9, 1), g.omlijst(v[2], 'r2-1.4 r1-1.6', 14, 1)); q(268, 370, (662, 697.5, (668.5, 272.5, 692, 363.5))); rijk(g, 9, lambda: kandelaber(680.3), 1.6); q(417, 729, (659.5, 695, (665.5, 422.5, 689, 723))); q(417, 733, (695, 719.5, (700, 422.5, 714, 723)))
        T = 'o7+7 r1.6+1 r2.4+2'; g.kroon(657, 720.5, 380, T, 20, links=2, rechts=2, diep=1); g.kroon(L, 660, 380, T, 0, links=0, rechts=0, diep=20)
        g.vlak([(659.5, 411), (657, 380), (697.5, 380), (695, 411)], 14, 1); g.vlak([(695, 411), (697.5, 380), (723, 380), (719.5, 411)], 13, 1); [krul(g, x, 387, 6.2, s_, 90, 1.5, .24, uit=16) for x, s_ in ((657, 1), (698, -1), (724, -1))]; [acanthus(g, x, 389, 411, 13, 14) for x in (667, 677.5, 688, 702, 713)]; g.samen(lambda: [bloemblad(g, x, 396, 14, 5, a, 2.6, 15) for x, a in ((670, -40), (685, 40), (703, -34), (714, 34))]); bloem(g, 677.5, 384, 5, 6, 17)
        g.kroon(659.5, 719.5, 418, 'r2.4+1.6 t5+2', 14, links=2, rechts=2, diep=1); g.kroon(L, 660, 415, 't5+2.4', 0, links=0, rechts=0, diep=20)
        g.vlak((656, 728, 695, 734), 16, 1); g.kroon(657, 720, 750, 'p5-4 r2.5-.6 s5-2.6 t4.6+3.6', 20, links=2, rechts=2, diep=1); g.vlak((649, 749.5, 724, 761), 24, 1); g.kroon(L, 650, 760, 'r5+3', 0, links=0, rechts=0, diep=20)
        drie = Polygon([(702.5, 270), (765, 270), *cirkelboog(cx, 377, 113, 116, 156)]).buffer(0); g.vlak(drie.difference(drie.buffer(-2.6)), 9, 1)
        for v, tr in (((L-20, 275, 655.5, 358), ((5.6, 6.5, -2), (9.4, 9.5, -4), (16.5, 17, -5.5), (21.5, 22, -7))), ((L-20, 424.5, 653, 733), ((10.5, 10.5, -2), (23, 24, -4), (25, 26, -5), (30, 29, -6.5)))):
            d = 0
            for a, e, u in tr: q0 = box(L, v[1]+(0 if not d else p[1]), v[2]-(0 if not d else p[0]), v[3]-(0 if not d else p[1]*.92)); q1 = box(L-9, v[1]+e, v[2]-a, v[3]-e*.92); g.vlak(q0.difference(q1), d and p[2], 20); d, p = 1, (a, e, u)
            g.vlak(q1.intersection(box(L, 0, 9e3, 9e3)), u, 20)
        g.vlak(box(L, 268, 662, 370).difference(box(L-9, 275, 655.5, 358)), 0, 20); g.vlak(box(L, 380, 660, 756).difference(box(L-9, 424.5, 653, 733)), 0, 20)
    beiden(blok2); u = 9
    def wapens(x):
        kop(g, x+1, 432, 13, u, 'krul'); steel(g, [(x+1, 440), (x+1, 446)], 1, 1, u); harnas(g, x-2, 446, 470, 17, u, 0); schild(g, x+6, 451, 5.5, 6.5, 10, u); lint_(g, x, 469, 17, 15, u); helm(g, x-3, 490, 6, 1, u); harnas(g, x+2, 494, 516, 18, u, 0); trommel(g, x-1, 516, 522.5, 15, u); steel(g, [(x+.5, 524), (x+.5, 553)], .8, .8, u); kruis(g, x, 528, 548, 15, u); harnas(g, x-1, 553, 584, 19, u); trommel(g, x-1.4, 583, 590, 16, u); steel(g, [(x-1, 592), (x-1, 598)], .8, .8, u); g.vlak((x-10, 608, x, 619), u+2.4, 1); schild(g, x, 608, 5, 12, -26, u); steel(g, [(x-1, 620), (x-1, 628)], .8, .8, u); helm(g, x, 639, 8.5, -1, u); steel(g, [(x-2, 650), (x-2, 659)], .8, .8, u); harnas(g, x-2, 658, 690, 19, u); trommel(g, x-2, 687, 699.5, 16, u); lint_(g, x-2, 701, 15, 18, u); bol(g, x-1, 708, 2.4, 6, hoog=3, uit=u)
    def wapens2(x):
        [steel(g, vloei([(x, 447), (x+s_*2, 440), (x+s_*7, 438), (x+s_*7, 430), (x+s_*3, 429)]), 1.8, 1.1, u) for s_ in (1, -1)]; steel(g, [(x, 438), (x, 462)], 1.1, 1.1, u); lint_(g, x, 447, 15, 14, u); schild(g, x+2, 467, 7.5, 6.6, 0, u); g.vlak([(x-9, 475), (x+9, 476), (x-3, 483)], u+2, 1); steel(g, [(x-6, 483), (x, 517)], 1.6, 1, u); [bloemblad(g, x+1+2*(i % 2), 492+i*5, 8, 4.4, 40-80*(i % 2), 2.4, u) for i in range(5)]; strik(g, x, 520, 17, 8, 2, u); kruis(g, x, 524, 541, 13, u, 0); [bol(g, x+s_*5, 541, 4, 5, hoog=4, uit=u, draai=s_*24) for s_ in (1, -1)]; bol(g, x, 551, 6, 6.6, hoog=5, uit=u); kruis(g, x, 556, 568, 14, u, 0); steel(g, [(x, 562), (x, 620)], 1, 1, u)
        for s_ in (1, -1): steel(g, vloei([(x, 595), (x+s_*4, 587), (x+s_*6, 572)]), 1.2, 2.6, u); g.vlak((x+s_*6-3, 570, x+s_*6+3, 573), u+4, 1); steel(g, vloei([(x, 597), (x+s_*5, 603), (x+s_*8, 611), (x+s_*5, 616)]), 1.8, 1, u)
        bol(g, x, 596, 2.6, 2.6, hoog=3.4, uit=u); lint_(g, x, 619, 17, 18, u); trommel(g, x, 643, 655, 14, u, 4); lint_(g, x, 659, 16, 20, u); strik(g, x, 688, 15, 9, 2, u); kruis(g, x, 696, 721, 13, u, 0)
    rijk(g, 9, lambda: wapens(677.3), 1.6); rijk(g, 9, lambda: wapens2(2*cx-677.3), 1.6); gat = poort(720.5, 2*cx-720.5, 756, 377, 289.5); m.raam(gat, 2, 4); archivolt(g, cx, 377, 87.5, 'r9 r1.6+2 r5.4+1 k3+2 r3+1', 8); g.vlak(box(697, 260, 2*cx-697, 757).difference(unary_union(m.gat)), 6, 20); m.gat = []
    T = 'r5 r3+1 r6+1 r11.5+1 r5+1.5 k13+7 r3+1 t6+2.5 r1-1 r4+2 r14+9 o6+4 r5+1'; g.kroon(L-6, R, 839, T, 8, links=0, rechts=0, diep=30); eierlijst(g, 14, L+2, R-16, 808, 795, 12.5, 19.5); g.samen(lambda: [(bol(g, 594+i*17.3, 789.5, 5.2, 2.8, hoog=2.6, uit=22.4), [bol(g, 602.6+i*17.3+j*2.2, 789.5, .9, 3, hoog=2.8, uit=22.4) for j in (-1, 0, 1)]) for i in range(25)])
    # 3. Modern boogvenster met een fronton in blokwerk met diepe voegen.
    cx = 311.5; k = Kader(g, cx, 10); beiden = lambda doe: beide(g, cx, doe); g.geveltop(172, 451, 978.5, 923, 'r3+1.5 r2.5+1 r7.5+8 o3.8+3 r1.6+1', 'o10+7 r2+1', 14, 6); voeglijn(g, (274, 957), (349, 957), 6); beiden(lambda: voeglijn(g, (274, 957), (274, 979), 6))
    k.kroon(124, 992.5, 'r7+11 o4+4 r3+1', 14); k.kroon(114.5, 1009.5, 'o6+5 r6+4 o4+4 r2.5+2', 6); beiden(lambda: (g.kroon(197, 217.5, 1009.5, 'o6+5 r6+4 o4+4 r2.5+2', 11, links=2, rechts=2, diep=1), g.vlak((197, 1009, 217.5, 1049), 11, 1))); g.vlak((217, 1009, 2*cx-217, 1056), 5, 1); g.omlijst((219.5, 1011, 2*cx-219.5, 1046), 'r1.2+1.6 r2.6-3', 5, 1)
    def herm():
        g.kroon(196.5, 216.5, 1055.5, 'o4.6+4.6 r2.4+1.4', 11, links=2, rechts=2, diep=1); fl = [Polygon([(a, 1055), (e, 1055), (e2, 1132), (a2, 1132)]) for a, e, a2, e2 in ((198.2, 205.2, 198.8, 204.6), (208, 214.8, 207.8, 213))]; v = box(196.5, 1055, 216.5, 1167); g.vlak(v.difference(unary_union(fl)), 11, 1); g.vlak(v, 8, 1); acanthus(g, 206, 1141, 1167, 17, 11, 5, omlaag=1)
        g.knop(234, 1072.5, 12, 'k1.6+2 r1.6-1', 5); [bloemblad(g, 234, 1072.5, 9.6, 4.4, a*45, 2, 5.6) for a in range(8)]; bol(g, 234, 1072.5, 2.8, 2.8, hoog=3.4, uit=5.6); voeglijn(g, (243.5, 1055), (258, 1079), 5); voeglijn(g, (217, 1088), (224, 1088), 5); voeglijn(g, (224, 1088), (241, 1102), 5); voeglijn(g, (264, 1089), (270, 1098), 5); voeglijn(g, (246, 1106), (253, 1112), 5); voeglijn(g, (243.5, 1048), (243.5, 1055), 5)
        T = 'r1.5+.6 o4+3 r1+.6 r5+1.4'; g.kroon(194.5, 216, 1177.5, T, 9, links=2, rechts=2, diep=1); g.kroon(216, 233.5, 1177.5, T, 5, links=2, rechts=2, diep=1); y = [1177, 1186, 1206, 1245.5, 1285.5, 1325.5, 1365, 1387]
        for a, e in zip(y, y[1:]): g.vlak((194.5, a+.4, 215.5, e-.4), 9, 1); g.vlak((215.5, a+.4, 233, e-.4), 5, 1)
        g.vlak((195, 1177, 232.6, 1387), 4, 1); g.knop(205.5, 1186, 5, 'k1.4+1.6 r.6-.6', 9); g.vlak((191.5, 1386, 217, 1394), 11, 1); g.vlak((217, 1386, 233.8, 1394), 7, 1); g.vlak((188, 1393, 218, 1406), 14, 1); g.vlak((218, 1393, 235.5, 1406), 9, 1)
    beiden(herm); gat = poort(233, 2*cx-233, 1406, 1167, 1088.5); m.raam(gat, 2, 4); archivolt(g, cx, 1167, 78.5, 'r10.5 k2+2 r3+1', 5); g.vlak(box(196, 1049, 2*cx-196, 1167).difference(unary_union(m.gat)), 5, 1)
    g.vlak([(298, 1055), (2*cx-298, 1055), (2*cx-303, 1090), (303, 1090)], 12, 1); g.kroon(296, 2*cx-296, 1055.5, 'o4.6+3 r2.4+1.4', 13, links=2, rechts=2, diep=1); acanthus(g, cx, 1056, 1080, 19, 12, 5, omlaag=1)
    y = [897, 928.5, 967.5, 1007.5, 1047.5, 1087, 1127, 1165.5, 1206, 1245.5, 1285.5, 1325.5, 1365, 1406]; blokrijen(g, (136, 897, 487, 1406), y, [*m.gat, box(261.4, 890, 265, 928), box(2*cx-265, 890, 2*cx-261.4, 928)], 0, 4); g.vlak((255, 898, 2*cx-255, 927), -3.4, 18); m.gat = []; g.kroon(130, 490, 1433, 'r16 r3-2 r4+3 r4+2', 18, links=0, rechts=0, diep=30)
    # 4. Eenvoudig modern venster met een kopje als sluitsteen.
    cx = 798; k = Kader(g, cx, 8); beiden = lambda doe: beide(g, cx, doe); g.geveltop(652.5, 943.5, 1011, 962, 'r2.5+1.5 r2.5+1 r9+9 r2.5+1 o2.5+3', 'o8.4+6 r2+1', 18, 8); k.kroon(117.5, 1034.5, 'r5+2.5 r1.5+1 o5+5 r1+1 r7+13 o4+4 r2+1', 8); k.vlak(117.5, 1034, 1061, 8)
    g.kroon(785, 2*cx-785, 1030, 'o5+5 r2.4+2', 20, links=2, rechts=2, diep=1); g.vlak((786.5, 1029, 2*cx-786.5, 1071), 14, 1); kop(g, cx-.5, 1044, 27, 14, 'krul')
    op = [(103, 1300), (103, 1080)]; k.rand(op, 'r11 r2+3 r3.4+1 r2.6+1.6', 8); m.gat.append(box(695, 1080, 901, 1411))
    def voet4():
        g.vlak((675, 1299, 696, 1396), 10, 1); v = (677, 1310, 693.5, 1393.5); g.omlijst(v, 'r2+1.6 r1-3', 10, 1); q = box(680, 1312.5, 690.5, 1391); y0, y1, x0, x1 = 1312.5, 1391, 680, 690.5; c = (x0+x1)/2; g.lijst([(x1, y1), (x0, y1), (x0, y0), (x1, y0)], [(0, 1), (5.2, 6)], 9, 1, N, 1); g.vlak((671.5, 1395, 697, 1411), 14, 1)
    beiden(voet4); m.muur((663, 1005, 933, 1396)); g.vlak(box(605, 1395, 991, 1412).difference(unary_union(m.gat)), 0, 30); g.kroon(605, 991, 1439, 'r6 r2+2 r5-1 r2+2 r3-1 r3+3 r3+1 r3.6+2', 16, links=0, rechts=0, diep=30); m.gat = []
    # 5. Venster in baksteen met hoekblokken, een cartouche in het fries en een opengewerkte borstwering.
    cx = 578.3; k = Kader(g, cx, 6); beiden = lambda doe: beide(g, cx, doe); rondtop(g, 516, 2*cx-516, 1084, 1056, 'r3+1.5 r1.6-1 r5+4 r1.6+1.5', 'o7+5 r2.6+1', 10, 5, eind=.3); k.kroon(53.5, 1097.5, 'h4+3 r.8+1 r4+3.5 o2+1.6 r3+1.4', 8); g.vlak((539, 1097, 2*cx-539, 1138), 4, 1)
    def blok5():
        g.pijpen((525, 1100, 539.5, 1133), 4, 8, 1.2, .3); g.vlak((525, 1097, 539.5, 1134), 6.4, 1); g.vlak((525, 1097, 539.5, 1101), 8, 1); g.samen(lambda: [(bol(g, 527+i*3.5, 1099, 1, 1, hoog=1, uit=8), bol(g, 527+i*3.5, 1135, 1.5, 2, hoog=3, uit=5)) for i in range(4)])
        for i in range(6): y = 1133+24*i; g.vlak((518, y, 540.5, y+9), 5, 1); y1 = min(y+24, 1278); g.vlak((525, y+9, 540.5, y1), 3, 1)
        g.vlak((524, 1290, 538, 1320.5), 5, 1)
        u = 4; steel(g, vloei([(cx-11, 1100), (cx-16, 1104), (cx-13, 1110), (cx-17, 1118), (cx-13, 1126), (cx-9, 1130)]), 1.8, 1.4, u); steel(g, vloei([(cx-14, 1110), (cx-22, 1111), (cx-28, 1115), (cx-25, 1120), (cx-20, 1117)]), 1.9, 1, u); krul(g, cx-26, 1103.5, 3.6, 1, 180, 1.2, .3, uit=u); steel(g, vloei([(cx-26, 1107), (cx-34, 1104), (cx-36, 1101)]), 1.3, 1, u); steel(g, vloei([(cx-34, 1103), (cx-33, 1116), (cx-29, 1127), (cx-22, 1127), (cx-18, 1116)]), 1.4, 2.4, u); [bloemblad(g, cx-35, 1104+i*7, 9, 4, 180-10*(i % 2), 2, u) for i in range(3)]; tros(g, cx-35.4, 1120, 1132, 6, u)
    beiden(blok5); g.lijst([(cx+6.5*math.sin(t), 1115.5-9*math.cos(t)) for t in (math.pi*i/12 for i in range(24))][::-1], 'r1.6+2', 4, 1); bol(g, cx, 1115.5, 6, 8.4, hoog=2.6, uit=4); [krul(g, cx+s_*4.5, 1103, 3, s_, 90, 1.2, .3, uit=5) for s_ in (1, -1)]; g.vlak((cx-10, 1097, cx+10, 1100), 7, 1); g.lijst([(cx-8, 1129), (cx+8, 1129)][::-1], 'r1.6+2', 4, 0)
    kozijn(g, m, (540.5, 1137.5, 616, 1278), [(543.5, 1140.5, 613, 1174), (543, 1183, 573, 1273), (582.5, 1183, 613, 1273)], -5, 12, 4); g.vlak((540, 1176, 616.5, 1181), -3, 8, HOUT); g.vlak((576.5, 1181, 579.5, 1276), -3.4, 8, HOUT)
    k.kroon(56.3, 1290, 'p2+1 r1.4+2 r6+1', 6); k.vlak(54, 1277.5, 1281.5, 7); w = []
    for c in (558.3, 594.5):
        p = lambda *v: Polygon([(c+x, 1304.3+y) for x, y in v]); w += [p((sx*3.4, 1.6), (sx*3.4, 5.5), (sx*8, 9.5), (sx*8.2, 12.4), (sx*17.6, 12.4), (sx*17.6, 9), (sx*12, 4), (sx*9, 4), (sx*9, 1.6)) if sy > 0 else p((sx*3.4, -1.6), (sx*3.4, -5.5), (sx*8, -9.5), (sx*8.2, -12.4), (sx*17.6, -12.4), (sx*17.6, -9), (sx*12, -4), (sx*9, -4), (sx*9, -1.6)) for sx in (1, -1) for sy in (1, -1)]+[box(c+sx*3.6-2.2, 1304.3+sy*11-1.4, c+sx*3.6+2.2, 1304.3+sy*11+1.4) for sx in (1, -1) for sy in (1, -1)]+[box(c-1.5, 1302.8, c+1.5, 1305.8)]
    g.vlak(box(538, 1290, 2*cx-538, 1320.5).difference(unary_union(w)), 3, 1); g.vlak((538, 1290, 2*cx-538, 1320.5), -6, 24, GROND); [(g.knop(x, 1304.3, 5, 'k1.2+1.4 r.6-.6', 3), bloem(g, x, 1304.3, 3.8, 6, 3.4, lagen_=1)) for x in (cx-1.6,)]
    g.baksteen((502, 1036, 655, 1320.5), 92, 13, [*m.gat, box(540, 1100, 616.5, 1279), box(524.5, 1289, 632, 1330), Polygon([(530, 1100), (530, 1078), (cx, 1062), (626, 1078), (626, 1100)])], 0, .5, diep=18); m.gat = []; g.kroon(502, 655, 1369, 'r3 r4.6+2 r3-1 r4.6+3 r3-1 r3+3 r3+1 r19 r4.6+3', 4, links=0, rechts=0, diep=24)
    # 6. Klein venster met ronde schijven in het fries en geblokte pilasters.
    cx = 795; k = Kader(g, cx, 6); beiden = lambda doe: beide(g, cx, doe); g.geveltop(741, 2*cx-741, 1166, 1146, 'r2.2+1 r2+1 r4.8+4 r1+1', 'o4.6+4.4 r2+1', 10, 5); k.kroon(47.8, 1172.5, 'r1.6+2 r3+3 o2+1.6', 6); k.vlak(47.8, 1172, 1184.5, 3); k.kroon(47.8, 1193.5, 'r3.6+.8 r3.4+.8 o2.4+2', 6); [g.vlak((a, 1172, e, 1184.5), 6, 1) for a, e in ((747.2, 759), (770, 779.5), (790.5, 799.5), (810.5, 820), (831, 842.8))]; [g.knop(x, 1178.3, 5.6, 'k1.8+2.4 r.8-1.2', 3) for x in (764.5, 785, 805, 825.5)]
    def pil6():
        g.vlak(box(747.5, 1193, 759, 1343).difference(box(750, 1212, 756.5, 1340)), 6, 1); g.vlak((749, 1211, 757.5, 1341), 4.4, 1); g.kroon(747.5, 759, 1204, 'r3+.8 r2.4+.8', 6, links=2, rechts=2, diep=1); g.vlak((747.5, 1208.6, 759, 1210), 6.6, 1); [g.vlak((744.5, a, 759.5, e), 9, 1) for a, e in ((1298.5, 1307.5), (1320.5, 1330))]; g.kroon(746, 759, 1345.5, 'h3-2', 9, links=2, rechts=2, diep=1); g.vlak((742.5, 1345, 760, 1357), 10, 1)
    beiden(pil6); k.rand([(34, 1357), (34, 1195.5)], 'r2+2', 0); kozijn(g, m, (761, 1195.5, 829, 1357), [(763.5, 1198.5, 793, 1242), (797.5, 1198.5, 826.5, 1242), (763.5, 1248.5, 792.5, 1351), (797.5, 1248.5, 826.5, 1351)], -5, 12, 4); g.vlak((760.5, 1243, 829.5, 1246), -3, 8, HOUT)
    m.muur((721, 1134, 869, 1299)); blokrijen(g, (721, 1298, 869, 1357), [1298, 1307.5, 1320.5, 1330, 1345, 1357], m.gat, 0, 2, rand=.6, grond=2.6); g.kroon(721, 869, 1384, 'r2 r9+1 r6+1 r2+2 r8+2', 9, links=0, rechts=0, diep=26)


class Metsel:
    """Een stuk baksteenmuur waarin stenen, bogen en openingen eerst worden uitgespaard; `klaar` metselt de rest."""
    def __init__(s, g, vak, lagen_, strek): s.g, s.vak, s.n, s.m, s.gat = g, vak, lagen_, strek, []

    def steen(s, v, uit=1.4, mat=N, diep=20): s.gat.append(s.g.vorm(v).buffer(.4, join_style=2)); s.g.vlak(v, uit, diep, mat)

    def segment(s, x0, x1, y, top): a, h = (x1-x0)/2, y-top; r = (a*a+h*h)/2/h; return (x0+x1)/2, top+r, r, math.degrees(math.asin(min(1, a/r)))

    def boog(s, x0, x1, y, top, dik, n, uit=1.2, mat=BAK, ringen=1, veld=1, wissel=0):
        """Een ontlastingsboog: x0-x1 op hoogte y en `top` geven de binnenlijn; `veld` laat het boogveld gewoon doormetselen."""
        cx, cy, r, a = s.segment(x0, x1, y, top); vorm = Polygon([*cirkelboog(cx, cy, r+dik, 90+a, 90-a, stap=3), *cirkelboog(cx, cy, r, 90-a, 90+a, stap=3)]).buffer(0); s.gat.append(vorm.buffer(.3)); d = dik/ringen
        for i in range(ringen): s.g.boogstenen(cx, cy, r+i*d+(.4 if i else 0), r+(i+1)*d, n+2*i, uit, 90+a, 90-a, 1, mat, 14, wissel)
        s.g.vlak(vorm, uit-1.4, 13, MORTEL); return cx, cy, r, a

    def onderboog(s, x0, x1, y, top): cx, cy, r, a = s.segment(x0, x1, y, top); return Polygon(cirkelboog(cx, cy, r, 90+a, 90-a, stap=3))

    def klaar(s): s.g.baksteen(s.vak, s.n, (s.vak[2]-s.vak[0])/s.m, s.gat, 0, .9, diep=18, rest=.012)


def helt(g, v, ya, ua, yb, ub, mat=N, diep=1):
    """Een vlak dat van `ua` op hoogte ya (onder) naar `ub` op yb (boven) helt: afschuining, waterslag."""
    i = len(g.b.d); g.vlak(v, 0, diep, mat); scheef(g, i, ya, ua, yb, ub)


def rollaag(g, x0, x1, ya, ua, yb, ub, n):
    """Een rollaag van n stenen op hun kant, eventueel schuin aflopend."""
    d = (x1-x0)/n; [helt(g, (x0+i*d+.4, yb, x0+(i+1)*d-.4, ya), ya, ua, yb, ub, BAK, 5) for i in range(n)]; helt(g, (x0+.3, yb+.3, x1-.3, ya-.3), ya, ua-1.2, yb, ub-1.2, MORTEL, 4)


def schuin(g, v, steek, hel, uit, mat=BAK, voeg=.9):
    """Schuin gemetselde stenen binnen een vlak: `hel` is de verschuiving in x per mm omhoog."""
    v = g.vorm(v); x0, y0, x1, y1 = v.bounds; h = y1-y0; n = int((x1-x0+abs(hel)*h)/steek)+2; x = x0-max(0, hel)*h
    for i in range(n):
        a = x+i*steek+voeg/2; q = Polygon([(a, y1), (a+steek-voeg, y1), (a+steek-voeg+hel*h, y0), (a+hel*h, y0)]).intersection(v)
        for d in delen(q):
            if d.area > 3: g.vlak(d, uit, 4, mat)
    g.vlak(v, uit-1.2, 4, MORTEL)


def ruitjes(g, vak, uit, steek=7, vorm=None):
    """Glas in lood met schuine ruitjes."""
    v = box(*vak) if vorm is None else vorm; x0, y0, x1, y1 = vak; g.vlak(v, uit-1, 3, GLAS); h = y1-y0
    for s_ in (1, -1):
        for i in range(int((x1-x0+h)/steek)+1):
            a = x0+i*steek; q = LineString([(a, y0), (a-h, y1)] if s_ > 0 else [(x0+x1-a, y0), (x0+x1-a+h, y1)]).buffer(.45, cap_style=2).intersection(v)
            for d in delen(q): d.area > .4 and g.vlak(d, uit, 1, LOOD, klein=.2)


def muurtje(g, vak, lagen_, n, gaten=(), uit=0, voeg=.9, **k):
    """Baksteen met n stenen per laag."""
    g.baksteen(vak, lagen_, (vak[2]-vak[0])/n, gaten, uit, voeg, **k)


@blad('038L', 'Vensters zonder omlijsting: zeventien vensters in baksteen met ontlastingsbogen', (18, -6), 1484)
def _(b, H):
    g = Gevel(b, H); b.X = 9e3; om = lambda c, *v: [(2*c-x, y) for x, y in v]; gl = lambda vak, r, uit=-9, m=None: kozijn(g, m, vak, r, uit)
    def twee(m, c, v, **k): m.steen(v, **k); m.steen([(2*c-x, y) for x, y in g.vorm(v).exterior.coords], **k)
    # 1. Getoogd venster met aanzetstenen, neuten en een veld in visgraatverband onder de dorpel.
    m = Metsel(g, (95, 134, 292, 458), 70, 9.5); c = 195; m.boog(143, 2*c-143, 189, 172, 23, 25); q = unary_union([box(148, 186, 2*c-148, 389), m.onderboog(148, 2*c-148, 189, 177)]); m.gat.append(q.buffer(.2)); cx, cy, r, a = m.segment(143, 2*c-143, 189, 172); g.boogstenen(cx, cy, r-5, r, 25, -4, 90+a, 90-a, .8, BAK, 14, 0)
    g.raam(q.buffer(-1), 2, 3, 5, -10, roede=2); twee(m, c, [(119, 167), (132.5, 167), (143.5, 189), (147.5, 189), (147.5, 198), (119, 198)]); twee(m, c, (122, 364, 147.5, 389)); m.steen([(139, 397), (147, 389), (2*c-147, 389), (2*c-139, 397), (2*c-139, 400), (139, 400)], uit=5); m.gat.append(box(149, 408, 2*c-149, 440)); g.vlak(box(149, 408, 2*c-149, 440).difference(box(152, 412, 2*c-152, 436)), -2, 18, BAK); schuin(g, (152, 412, 2*c-152, 424), 9, .9, -4); schuin(g, (152, 424.4, 2*c-152, 436), 9, -.9, -4)
    m.klaar()
    # 2. Venster onder een boog met geprofileerde ringen, met een schuine rollaag als dorpel en de doorsnede ernaast.
    m = Metsel(g, (327, 133, 492, 458), 50, 8); c = 411; m.boog(354, 2*c-354, 197, 167, 16, 22); cx, cy, r, a = m.segment(354, 2*c-354, 197, 167); m.gat.append(unary_union([box(354, 196, 2*c-354, 390.8), m.onderboog(354, 2*c-354, 197, 167)]).buffer(.2)); g.boogstenen(cx, cy, r-5, r, 22, -4, 90+a, 90-a, .8, BAK, 14, 0); g.boogstenen(cx, cy, r-10, r-5.4, 22, -7, 90+a, 90-a, .8, BAK, 14, 0)
    veld = m.onderboog(363, 2*c-363, 200, 177); muurtje(g, (360, 176, 2*c-360, 201), 4, 5, (), -10, .9, diep=18, buiten=veld); g.vlak((354, 201, 2*c-354, 206), -6, 18); g.vlak((354, 206, 2*c-354, 214), -9, 18); q = (363, 214, 2*c-363, 358); g.raam(q, 2, 3, 5, -14, roede=2)
    for x0, x1 in ((354, 362.6), (2*c-362.6, 2*c-354)): muurtje(g, (x0, 197, x1, 372), 27, 1, (), -5, .9, diep=18)
    g.vlak((360, 357, 2*c-360, 371), -4, 18, HOUT); rollaag(g, 352, 2*c-352, 392, 4, 371, -5, 12)
    muurtje(g, (503, 133, 530, 200), 10, 1.5, (), 0, .9, diep=30); g.vlak((514, 200, 533, 213), 0, 30); muurtje(g, (503, 200, 513.6, 213), 2, .6, (), 0, .9, diep=30); muurtje(g, (504, 213, 518, 366), 24, .8, (), -8, .9, diep=22); g.vlak((526, 213, 530, 356), -8, 22, HOUT); g.vlak([(531, 353), (531, 366), (505, 392), (500, 387)], 0, 30, BAK); muurtje(g, (507, 366, 534, 456), 14, 1.5, [Polygon([(500, 360), (531, 360), (531, 366.6), (505, 393), (500, 393)])], 0, .9, diep=30); m.klaar()
    # 3. Venster met een stenen latei onder een getoogde ontlastingsboog.
    m = Metsel(g, (565, 125, 767, 455), 72, 10); c = 666.5; m.boog(610, 2*c-610, 177, 162.5, 18, 33); m.steen(box(594, 178, 2*c-594, 197).difference(box(611, 191.5, 2*c-611, 198))); m.gat.append(box(611, 191, 2*c-611, 198)); helt(g, (611, 191.5, 2*c-611, 197), 197, -5, 191.5, 1.4, diep=8); q = (615, 197, 2*c-615, 390); m.gat.append(box(*q)); g.raam(q, 2, 4, 5, -10, roede=2); m.gat.append(box(596, 389, 2*c-596, 404)); g.vlak((596, 393.5, 2*c-596, 404), 4, 20); helt(g, (615, 388.6, 2*c-615, 393.6), 393.6, 4, 388.6, -8); [g.vlak((a_, 389, a_+19, 394), 4, 20) for a_ in (596, 2*c-615)]; m.klaar()
    # 4. Kruisvenster met hardstenen latei, hoekblokken en dorpel.
    m = Metsel(g, (802, 122, 1002, 450), 71, 10); c = 902; m.boog(829, 2*c-829, 166, 151, 18, 36); m.steen(box(828, 167, 2*c-828, 190).difference(box(844, 184.5, 2*c-844, 191))); m.gat.append(box(844, 184, 2*c-844, 190)); helt(g, (844, 184.5, 2*c-844, 189), 189, -4, 184.5, 1.4, diep=8)
    for ya, ye, x in ((190, 213, 815), (213, 276, 828), (276, 300, 815), (300, 364, 829), (364, 387, 815), (387, 407, 829)): twee(m, c, (x, ya+.4, 846, ye-.4))
    gl((846, 188, 2*c-846, 388), [(851, 193, 898, 236), (907, 193, 953, 236), (851, 248, 898, 383), (907, 248, 953, 383)], m=m); g.vlak((844, 239.5, 2*c-844, 244.5), -6, 12, HOUT); g.vlak((901, 189, 904, 387), -7, 12, HOUT); m.gat.append(box(846, 387, 2*c-846, 407)); helt(g, (846, 387, 2*c-846, 404), 404, 4, 387, -7, diep=8); g.vlak((846, 404, 2*c-846, 407), 1.4, 20); m.klaar()
    # 5. Tweelicht met een zuiltje, een gelijste latei en bladwerk in de bovenhoeken; links de doorsnede.
    m = Metsel(g, (152, 494, 358, 775), 54, 10); c = 253.5; m.boog(171, 2*c-171, 552, 529.5, 24, 30, ringen=2); m.steen((170, 553, 2*c-170, 580)); g.kroon(170, 2*c-170, 564, 'h4+4 r3+1 p3-5', 1.4, links=2, rechts=2, diep=1); twee(m, c, (182, 580, 193.5, 729)); m.steen((247, 580, 260, 641)); m.gat.append(box(193, 580, 314, 742)); beiden = lambda doe: beide(g, c, doe); koppen = lambda x: Polygon([(x, 580), (x, 575), (x+4, 571), (x+49, 571), (x+53, 575), (x+53, 580)])
    for x in (193.7, 260.3): sier = koppen(x); g.vlak(sier, 2.2, 1); g.samen(lambda: [(krul(g, x+s_*0+(12 if s_ < 0 else 41), 575.6, 3.3, s_, 90, 1.3, .24, uit=2.2), bloemblad(g, x+26.5, 576, 11, 4.4, s_*72, 2, 2.2), bloemblad(g, x+(20 if s_ < 0 else 33), 579.4, 9, 4, s_*36, 2, 2.2)) for s_ in (-1, 1)])
    g.vlak((193, 617, 314, 631), -1, 14); g.kroon(193, 314, 630, 'p3+3 r3 p2-3', -1, links=0, rechts=0, diep=1); [g.vlak((a_, 618, e_, 621), .4, 1) for a_, e_ in ((193, 247), (260, 314))]
    g.draai(c, 651, 4.6, 'k3-1 r1.4+.8 s3+.4 r2+1.4', -3); g.schacht(c, 700, 650, 4.6, 4.2, -3); g.draai(c, 710, 6.2, 'r2 t3+.4 r1.2-1 t2.6-.6', -3); g.vlak((247, 710, 260, 729), 1.4, 14); g.vlak((248, 630, 259, 641), 1.4, 14)
    for x0, x1 in ((193.5, 247), (260, 313.5)): [g.raam((x0, ya, x1, ye), 1, ny, 3, -9, roede=1.6) for ya, ye, ny in ((580, 618, 1), (631, 730, 2))]
    g.vlak((246, 631, 261, 730), -12, 20, HOUT); twee(m, c, (174, 729, 193.4, 740)); g.vlak((193, 733, 314, 740), 2, 16); helt(g, (193, 728.6, 314, 733), 733, 2, 728.6, -8); m.gat.append(box(182, 744, 2*c-182, 757)); g.kroon(182, 2*c-182, 757, 'p5+5 r3 p4-5', 0, links=2, rechts=2, diep=18)
    muurtje(g, (107, 498, 135, 556), 11, 1.4, (), 0, .9, diep=30); g.vlak([(107, 556), (135, 556), (143, 561), (135, 565), (135, 580), (124, 580), (124, 566), (107, 566)], 0, 30); g.vlak((107, 566, 123.6, 574), 0, 30, HOUT); g.vlak((123, 580, 127, 621), -6, 24, HOUT); g.vlak((130, 580, 137, 621), -4, 26); g.vlak([(107, 621), (129, 621), (136, 625), (130, 631), (107, 631)], 0, 30); g.vlak((110, 638, 113, 735), -6, 24, HOUT); g.vlak((122, 638, 126, 735), -6, 24, HOUT); g.schacht(134, 700, 650, 3.4, 3.2, -4); [g.vlak((130, ya, 138, ye), -4, 20) for ya, ye in ((631, 650), (700, 735))]; g.vlak([(112, 735), (128, 735), (139, 741), (112, 741)], 0, 30); muurtje(g, (118, 741, 140, 775), 6, 1.1, (), 0, .9, diep=30); g.vlak([(134, 748), (140, 748), (147, 753), (140, 758), (134, 758)], .4, 30); m.klaar()
    # 6. Tweelicht met een stenen middenstijl en een gemetselde waterlijst.
    m = Metsel(g, (373, 490, 588, 772), 52, 10.5); c = 480.5; m.boog(402, 2*c-402, 544, 527, 22, 30); m.steen(box(386, 545, 2*c-386, 560).difference(unary_union([box(405, 556, 474.5, 561), box(486.5, 556, 556, 561)]))); m.gat.append(box(405, 556, 556, 716))
    for x0, x1 in ((405, 474.5), (486.5, 556)): g.raam((x0, 556, x1, 700), 1, 3, 5, -10, roede=2.4); helt(g, (x0, 699, x1, 714), 714, 1, 699, -9, diep=8); g.vlak((x0, 714, x1, 723), 1.4, 20)
    g.vlak((474.5, 559, 486.5, 723), 1.4, 20); twee(m, c, (393, 703, 405.4, 723)); m.gat.append(box(392, 703, 569, 723)); m.gat += [box(373, 727, 588, 735), box(373, 750, 588, 755), box(422, 735, 2*c-422, 750)]; [muurtje(g, (373, ya, 588, ye), 1, 10.5, (), 3, .9, diep=20) for ya, ye in ((727, 735), (750, 755))]; muurtje(g, (422, 735.4, 2*c-422, 749.6), 3, 6, (), -3, .9, diep=16); m.klaar()
    # 7. Twee gekoppelde vensters met een doorgaande latei en dorpel.
    m = Metsel(g, (605, 486, 842, 768), 52, 11.5); c = 723.5; r2 = ((633, 708), (739, 814)); m.boog(635, 707, 540, 533.5, 21, 15); m.boog(740, 812, 540, 533.5, 21, 15); m.steen(box(615, 541, 2*c-615, 557).difference(unary_union([box(a_, 551.5, e_, 558) for a_, e_ in r2])))
    for a_, e_ in r2: helt(g, (a_, 551.5, e_, 557), 557, -5, 551.5, 1.4, diep=8); m.gat.append(box(a_, 551, e_, 717.4)); g.raam((a_, 557, e_, 711), 1, 3, 6, -10, roede=2.6); helt(g, (a_, 710, e_, 717), 717, 1.4, 710, -8, diep=8)
    m.steen(box(615, 711.5, 2*c-615, 727).difference(unary_union([box(a_, 700, e_, 717) for a_, e_ in r2]))); m.gat += [box(605, 728, 842, 732), box(605, 748, 842, 752), box(655, 732, 2*c-655, 748)]; [muurtje(g, (605, ya, 842, ye), 1, 11.5, (), 3, .9, diep=20) for ya, ye in ((728, 732), (748, 752))]; muurtje(g, (655, 732.4, 2*c-655, 747.6), 3, 6.5, (), -3, .9, diep=16); m.klaar()
    # 8. Venster met een spitse, recht gemetselde top op aanzetstenen.
    m = Metsel(g, (862, 484, 1002, 766), 53, 7); c = 931; buiten, binnen = Polygon([(880, 541), (c, 491), (2*c-880, 541), (2*c-891, 558), (891, 558)]), Polygon([(891, 558.5), (c, 520), (2*c-891, 558.5)]); band = buiten.difference(binnen).buffer(0); m.gat.append(buiten.buffer(.3)); k_ = 50/51
    for s_ in (1, -1):
        half = band.intersection(box(c, 480, 999, 560) if s_ > 0 else box(860, 480, c, 560))
        for i in range(9): t = i*8.1-4; u0 = Polygon([(c+s_*(t+dx+dt), 491+k_*(t+dt)+dy) for dx, dy, dt in ((0, -6, .4), (0, -6, 7.7), (-30, 24, 7.7), (-30, 24, .4))]).buffer(0).intersection(half); [d.area > 3 and g.vlak(d, 1.2, 14, BAK) for d in delen(u0)]
    g.vlak(band.buffer(-.4), -.2, 13, MORTEL); twee(m, c, [(870, 541.4), (879.6, 541.4), (890.6, 558.4), (870, 558.4)]); q = unary_union([box(891, 558, 2*c-891, 707), binnen]); m.gat.append(q); v = [box(898, 563, 929.5, 607), box(934.5, 563, 964, 607), box(898, 612, 929.5, 702), box(934.5, 612, 964, 702), Polygon([(904, 553.5), (929.5, 528.5), (929.5, 553.5)]), Polygon([(958, 553.5), (934.5, 530.5), (934.5, 553.5)])]; g.vlak(q.difference(unary_union(v)), -9, 14, HOUT); [g.vlak(d.buffer(.5), -14, 18, GLAS) for d in v]; m.steen((884, 707, 2*c-884, 717), uit=4); m.klaar()
    # 9. Kruisvenster in natuursteen met klaverbladkoppen in de latei.
    m = Metsel(g, (113, 811, 274, 1113), 66, 8); c = 193; m.boog(144, 2*c-144, 859, 849.5, 17, 29); kop_ = lambda x: Polygon(pad(f'{x-18.5},882 V{x-9},872 V{x},863.5 H{x+9},872 H{x+18.5},882')); m.steen(box(128, 860, 2*c-128, 881).difference(unary_union([kop_(169), kop_(217)]))); [(m.gat.append(kop_(x).buffer(.6)), g.vlak(kop_(x).buffer(.4), -3, 17)) for x in (169, 217)]
    twee(m, c, (140, 881, 150.5, 967)); twee(m, c, (140, 980.4, 151, 1065)); m.steen((187.5, 881, 198.5, 967)); m.steen((187.5, 980, 198.5, 1065)); m.steen((129, 967.4, 2*c-129, 980)); m.gat.append(box(150, 880, 2*c-150, 1066))
    for x0, x1 in ((150.5, 187.5), (198.5, 235.5)): [(g.vlak(box(x0, ya, x1, ye).difference(box(x0+3.4, ya+2, x1-3.4, ye-2)), -4, 14), g.vlak(box(x0+3.4, ya+2, x1-3.4, ye-2).difference(box(x0+5.6, ya+4.2, x1-5.6, ye-4.2)), -7, 14, HOUT), ruitjes(g, (x0+5.6, ya+4.2, x1-5.6, ye-4.2), -10, 8.4)) for ya, ye in ((881, 967), (980, 1065))]
    m.steen((130, 1065.4, 2*c-130, 1084), uit=2); helt(g, (150, 1064, 2*c-150, 1068), 1068, 2, 1064, -5); m.gat.append(box(122, 1084, 2*c-122, 1097)); g.kroon(124, 2*c-124, 1097, 'p5+4 r3 p4.6-3', 0, links=2, rechts=2, diep=18); m.klaar()
    # 10. Zesruits venster met doorlopende banden en twee kleine bogen onder een grote.
    m = Metsel(g, (292, 810, 445, 1113), 84, 11); c = 369; el = lambda rx, ry, x=c, y=867: Polygon([(x+rx*math.cos(t), y-ry*math.sin(t)) for t in (math.pi*i/48 for i in range(49))])
    def ring_(rx, ry, dik, n, x=c, uit=1.2):
        v = el(rx+dik, ry+dik, x).difference(el(rx, ry, x)); m.gat.append(v.buffer(.2)); g.vlak(v, uit-1.2, 13, MORTEL)
        for i in range(n): t, u = math.pi*(i+.06)/n, math.pi*(i+.94)/n; g.vlak([(x+rx*math.cos(t), 867-ry*math.sin(t)), (x+(rx+dik)*math.cos(t), 867-(ry+dik)*math.sin(t)), (x+(rx+dik)*math.cos(u), 867-(ry+dik)*math.sin(u)), (x+rx*math.cos(u), 867-ry*math.sin(u))], uit, 14, BAK)
    ring_(46.5, 29.5, 10, 40); [ring_(15.4, 18, 6, 16, x, .6) for x in (c-22.2, c+22.2)]; [m.steen((292, ya, 445, ye), uit=u) for ya, ye, u in ((867.4, 879.6, 1.4), (931, 941, 1.4), (1001.5, 1011, 1.4), (1078.4, 1086, 4))]
    for ya, ye, x in ((880, 895, 319), (895, 917, 309), (917, 931, 319), (941, 961, 319), (961, 982, 309), (982, 1001.5, 319), (1011, 1032, 319), (1032, 1053, 309), (1053, 1078, 319)): twee(m, c, (x, ya+.4, 331.5, ye-.4))
    for ya, ye in ((880, 931), (941, 1001.5), (1011, 1078)): m.gat.append(box(331, ya, 2*c-331, ye)); g.vlak((366, ya, 372, ye), 1, 18); [g.raam((x0, ya, x1, ye), 1, 1, 3.4, -8, roede=2) for x0, x1 in ((331.5, 366), (372, 406.5))]
    m.gat.append(box(292, 1086, 445, 1092)); g.kroon(292, 445, 1092, 'k6+4', 0, links=0, rechts=0, diep=18); m.klaar()
    # 11. Breed venster met zes lichten in een stenen raamwerk; het boogveld is schuin gemetseld.
    m = Metsel(g, (463, 805, 746, 1106), 58, 14); c = 604; m.boog(501, 2*c-501, 876, 851, 16, 42); veld = m.onderboog(502, 2*c-502, 876, 851.4); m.gat.append(veld.buffer(.3)); schuin(g, veld.intersection(box(400, 800, c-.4, 900)), 6.4, -1.05, -1); schuin(g, veld.intersection(box(c+.4, 800, 900, 900)), 6.4, 1.05, -1)
    lichten = [box(x, ya, x+50.5, ye) for x in (518, 578.7, 639.5) for ya, ye in ((900.5, 950), (961, 1050))]; kader = box(490, 877, 2*c-490, 1052); hol = box(505, 888, 2*c-505, 1052); m.gat.append(kader); g.vlak(box(490, 877, 2*c-490, 902).difference(hol), 1.4, 20); g.vlak(hol.difference(unary_union(lichten)), -4, 16)
    for ya, ye, x in ((902, 925, 483), (925, 948, 493), (948, 961, 482), (961, 984, 494), (984, 1007, 485), (1007, 1028, 494), (1028, 1052, 486)): twee(m, c, (x, ya+.4, 505, ye-.4))
    for d in lichten: x0, ya, x1, ye = d.bounds; g.vlak(d.difference(box(x0+3, ya+3, x1-3, ye-2)), -7, 13); g.raam((x0+3, ya+3, x1-3, ye-2), 1, 1, 2.4, -11, roede=2)
    m.gat.append(box(500, 1052, 2*c-500, 1065)); g.kroon(503, 2*c-503, 1065, 'p5+4 r4 p4-4', 0, links=2, rechts=2, diep=18); m.klaar()
    # 12. Boogvenster met drie lichten, geprofileerde boog, rozetten en een rollaag als dorpel.
    m = Metsel(g, (763, 800, 1006, 1106), 57, 12); c, cy = 886.5, 942.5; hoek = lambda r: math.degrees(math.acos(42/r)); boogveld = lambda r: Polygon(cirkelboog(c, cy, r, 90+hoek(r), 90-hoek(r), stap=3)); hol = unary_union([boogveld(100), box(c-90.7, 900, c+90.7, 1070)]); m.gat += [boogveld(121).buffer(.3), hol.buffer(.2)]
    for r0, r1, n, u in ((110.7, 121, 58, 1.4), (100, 110.3, 54, .6)): g.boogstenen(c, cy, r0, r1, n, u, 90+hoek(r1), 90-hoek(r1), .9, BAK, 14, 0)
    g.vlak(boogveld(120.6).difference(boogveld(100)), -.6, 13, MORTEL); p = cirkelboog(c, cy, 88, 90+hoek(88), 90-hoek(88), stap=3); weg = [(p[0][0], 1048), *p, (p[-1][0], 1048)]; g.lijst(weg, leden('r1+1 t4+2 r2-1.5 t4+2 r1.6+1', 0), -9, 0, N, 1); binnen = unary_union([boogveld(88), box(p[0][0], 900, p[-1][0], 1048)]); licht = [box(861.5, 864, 908.5, 908), *[box(a_, 920, e_, 1037) for a_, e_ in ((811, 853), (864, 908), (919, 962))]]; vl = [Polygon(boogveld(86).intersection(box(*v)).exterior) for v in ((800, 862, 856, 908), (914, 862, 975, 908))]
    g.vlak(binnen.difference(unary_union([*licht, *vl])), -10, 12); [muurtje(g, (800, 850, 975, 909), 11, 9, (), -13, .9, diep=20, buiten=d) for d in vl]; [bloem(g, x, 886, 7.5, 7, -13) for x in (831, 942)]; [g.raam(d.bounds, 1, 1, 2.6, -15, roede=2) for d in licht]
    g.kroon(p[0][0], p[-1][0], 920, 'p4+2.6 r4 p3-2.6', -10, links=0, rechts=0, diep=1); g.kroon(859, 911, 864, 'h3+2.6 r2', -10, links=2, rechts=2, diep=1)
    for x in (857.5, 913): g.draai(x, 908, 3.4, 't2.4+.8 r30-.8 t2+.8 h3+1.6 r1.6', -8); g.draai(x, 1041, 4.4, 'r8 p3 t3-.4 r1-.6 r84 t2+.6 h4+1.6 r2', -8)
    g.vlak((p[0][0], 1037, p[-1][0], 1048), -8, 10); helt(g, (802, 1044, 2*c-802, 1052), 1052, 3, 1044, -6, diep=12); rollaag(g, 796, 2*c-796, 1068, 3, 1052.6, 1, 17); m.gat.append(box(796, 1044, 2*c-796, 1066.8)); m.klaar()
    # 13. Venster met een natuurstenen strek, een driedelige sluitsteen en geblokte dagkanten.
    m = Metsel(g, (118, 1158, 352, 1430), 68, 11.5); c = 235.5; m.gat.append(box(110, 1140, 360, 1158)); g.kroon(118, 352, 1158, 'r4 p3+4 r4', 1, links=0, rechts=0, diep=20); cx, cy, r, a = m.segment(178, 2*c-178, 1212, 1188.5); buiten = Polygon([(131, 1170), (2*c-131, 1170), (2*c-164, 1214), (164, 1214)]); rond_ = unary_union([m.onderboog(178, 2*c-178, 1212, 1188.5), box(181, 1211, 2*c-181, 1430)]); m.gat += [buiten.buffer(.3), rond_]
    bo = [131, 163, 198, 212]; on = [164, 184, 204, 215]
    for i in range(3): twee(m, c, buiten.difference(rond_).intersection(Polygon([(bo[i]+.3, 1170), (bo[i+1]-.3, 1170), (bo[i+1]-.3+(on[i+1]-bo[i+1])*1.6, 1240), (bo[i]+.3+(on[i]-bo[i])*1.6 if i else 150, 1240)]).buffer(0)))
    m.gat.append(Polygon([(210, 1160), (2*c-210, 1160), (2*c-216, 1190), (216, 1190)])); beide(g, c, lambda: g.vlak([(210, 1160), (227, 1160), (227, 1188), (216, 1190)], 4, 20)); g.vlak([(226.4, 1158), (2*c-226.4, 1158), (2*c-228, 1190), (228, 1190)], 7, 20); y = 1214
    for i in range(14): x = 164 if i % 2 == 0 else 158; twee(m, c, (x, y+.35, 181, y+15.05)); y += 15.43
    veld = m.onderboog(176, 2*c-176, 1213, 1185).union(box(181, 1212, 2*c-181, 1218)); muurtje(g, (176, 1184, 2*c-176, 1218), 7, 5, (), -6, .9, diep=16, buiten=veld); gl((181, 1218, 2*c-181, 1430), [(188, 1223, 232, 1266), (239, 1223, 283, 1266), (188, 1274, 232, 1417), (239, 1274, 283, 1417)], m=m); g.vlak((183, 1268, 2*c-183, 1272), -6, 12, HOUT); helt(g, (181, 1421, 2*c-181, 1430), 1430, 3, 1421, -8, diep=8); g.vlak((118, 1430, 352, 1443), 3, 20); g.kroon(118, 352, 1451, 'k4+3 r4-3', 3, links=0, rechts=0, diep=20); m.klaar()
    # 14. Twee vensters met licht getoogde koppen in een gedeelde latei.
    m = Metsel(g, (390, 1143, 601, 1448), 59, 10); c = 496.5; m.boog(434, 2*c-434, 1220, 1198.5, 21, 27); m.steen((486, 1199, 2*c-486, 1220.4)); r2 = ((436.5, 486), (507, 556.5)); kop2 = [m.onderboog(a_-.5, e_+.5, 1236, 1229) for a_, e_ in r2]; m.steen(box(420, 1221, 2*c-420, 1236).difference(unary_union(kop2)))
    for (a_, e_), d in zip(r2, kop2): q = unary_union([box(a_, 1235.5, e_, 1405), d]); m.gat.append(q); g.raam(q.buffer(-.5), 1, 3, 5, -9, roede=2); x = (a_+e_)/2; g.vlak([(x-3, 1226), (x+3, 1226), (x+2, 1236), (x-2, 1236)], 2.4, 16); bol(g, x, 1236.5, 2.4, 2.4, hoog=3, uit=1)
    m.gat.append(box(420, 1404, 2*c-420, 1415)); g.kroon(424, 2*c-424, 1410, 'k4+5 r2.6', 2, links=2, rechts=2, diep=20); muurtje(g, (421, 1410, 2*c-421, 1415), 1, 7, (), 2, .9, diep=20); m.klaar()
    # 15. Kruisvenster met doorlopende banden; het boogveld is in keperverband gemetseld.
    m = Metsel(g, (637, 1140, 861, 1445), 60, 11); c = 749; m.boog(682, 2*c-682, 1181, 1169.5, 20.5, 34); veld = unary_union([m.onderboog(683, 2*c-683, 1181, 1170), box(683, 1180.6, 2*c-683, 1202)]); m.gat.append(veld.buffer(.2)); vorige = 0
    for i in range(6): x0 = 683+i*22; d = veld.intersection(box(x0+.3, 1160, x0+21.7, 1203)); [schuin(g, w, 6.6, .95 if i % 2 else -.95, -1.5) for w in delen(d)]
    m.steen((637, 1202.4, 861, 1211)); m.steen((637, 1277, 684, 1285)); m.steen((2*c-684, 1277, 861, 1285)); gl((684, 1211, 2*c-684, 1423), [(690, 1218, 744, 1275), (755, 1218, 808, 1275), (690, 1288, 744, 1416), (755, 1288, 808, 1416)], m=m); g.vlak((684, 1277, 2*c-684, 1285), -5, 14); g.vlak((746.5, 1211, 751.5, 1420), -7, 12, HOUT); m.steen((676, 1423, 2*c-676, 1432), uit=5); m.klaar()
    # 16. Klein venster met glas in lood tussen natuurstenen blokken.
    m = Metsel(g, (898, 1138, 1012, 1282), 31, 5.6); c = 954; m.steen(box(912, 1148, 2*c-912, 1161).difference(box(929, 1157.5, 2*c-929, 1162))); helt(g, (929, 1157.5, 2*c-929, 1161), 1161, -5, 1157.5, 1.4, diep=8); twee(m, c, (921.5, 1161.4, 930, 1247)); twee(m, c, (912, 1247.4, 932, 1260)); m.steen(box(924, 1260.4, 2*c-924, 1277)); m.gat.append(box(929, 1158, 2*c-929, 1262)); g.vlak(box(929, 1160, 2*c-929, 1257).difference(box(933, 1163, 2*c-933, 1255)), -7, 14, HOUT); ruitjes(g, (933, 1163, 2*c-933, 1255), -10, 8); helt(g, (932, 1255, 2*c-932, 1261), 1261, 1.4, 1255, -9, diep=8); g.vlak((935, 1262, 2*c-935, 1274), 2.4, 1); m.klaar()
    # 17. Smal venster met een klaverbladkop in een stenen kopstuk.
    m = Metsel(g, (900, 1310, 1015, 1443), 30, 5.6); c = 957.5; kop3 = Polygon(pad(f'{c-12},1340 V{c-6},1332.5 V{c},1326 H{c+6},1332.5 H{c+12},1340')).union(box(c-10.5, 1339, c+10.5, 1416)); m.steen(Polygon([(934.5, 1338), (934.5, 1329), (943, 1320), (2*c-943, 1320), (2*c-934.5, 1329), (2*c-934.5, 1338)]).difference(kop3)); m.steen(box(921, 1338.4, 2*c-921, 1350.6).difference(kop3)); twee(m, c, (936, 1351, 947, 1403)); twee(m, c, (922, 1403.4, 947, 1415)); m.steen((936, 1415.4, 2*c-936, 1433)); m.gat.append(kop3); ruitjes(g, (c-12, 1326, c+12, 1416), -10, 7, kop3); helt(g, (c-10.5, 1409, c+10.5, 1415.4), 1415.4, 1.4, 1409, -9, diep=8); g.vlak((c-9.5, 1418, c+9.5, 1430), 2.4, 1); m.klaar()
