"""Deel I, plaat 31 en 32: consoles en vensterbekroningen."""
from basis import *
from gevel import *
from loof import *
from snede import *
from beeld import *
from i_04_vensters import Kader, Wand, archivolt, glas_, scheef


def streng(weg, dik): return LineString(pad(weg) if isinstance(weg, str) else weg).buffer(dik/2, quad_segs=6, cap_style=2)


def schijf(x, y, r): return Point(x, y).buffer(r, quad_segs=9)


class Console:
    """Een console die een keer van opzij is getekend en ook in het aanzicht staat, met dezelfde versiering op de wangen.
    `wand` is het muurvlak in het zijaanzicht (kant 1: de console steekt naar rechts uit), `band` het volle deel, `veld` het deel dat aan
    beide wangen `wi` terug ligt en `sier` tekent het werk op de wang."""
    def __init__(s, g, wand, kant, band, veld=None, sier=None, wi=3):
        s.g, s.w, s.k, s.wi, s.sier = g, wand, kant, wi, sier; f = lambda v: unary_union([g.vorm(q).buffer(0) for q in (v if isinstance(v, list) else [v])])
        s.band = f(band).intersection(box(wand, -9e3, 9e3, 9e3) if kant > 0 else box(-9e3, -9e3, wand, 9e3)); s.veld = f(veld).difference(s.band.buffer(-.6)) if veld else None; s.vol = s.band if not veld else unary_union([s.band, f(veld)]).buffer(.05)

    def opzij(s, D):
        def maak():
            for d in delen(s.band): s.g.vlak(d, 0, D)
            for d in delen(s.veld) if s.veld is not None else (): s.g.vlak(d, -s.wi, D-s.wi)
            if s.sier: s.sier()
        s.g.samen(maak)

    def front(s, y):
        d = s.vol.intersection(box(-9e3, y-.05, 9e3, y+.05)); return 0 if d.is_empty else (d.bounds[2]-s.w if s.k > 0 else s.w-d.bounds[0])

    def voor(s, xa, xb, ribben=(), in_=3, vol=(), taps=None):
        """Het aanzicht tussen xa en xb; `ribben` zijn de volle stroken (de eerste en de laatste zijn de randen), daartussen ligt het werk `in_` terug.
        `taps` = (y0, y1, xa2, xb2) maakt de console naar onderen smaller, `vol` zijn hoogten zonder groeven."""
        g = s.g; y0, y1, a2, b2 = taps or (0, 1, xa, xb); z1 = g.H-y1; f = lambda x: x if not taps else a2+(x-xa)*(b2-a2)/(xb-xa); k = lambda x: (x-f(x))/(y1-y0)

        def stuk(q, a, e):
            for d in delen(q):
                for h in zonder_gaten(d.simplify(.05)):
                    if h.area > 1: g.zet(N, 1, round(f(a)-k(a)*z1, 2), round(f(e)-k(e)*z1, 2), rond(Polygon([(-s.k*(x-s.w), g.H-y) for x, y in h.exterior.coords])), *((round(k(a), 5), round(k(e), 5), 1) if taps else ()))

        def maak():
            if ribben:
                (a, r0), *m, (r1, e) = ribben; muur = box(s.w-in_-4, -9e3, s.w+in_+4, 9e3); K = unary_union([s.vol.buffer(-in_, join_style=2), s.vol.intersection(muur), *[s.vol.intersection(box(-9e3, p, 9e3, q)) for p, q in vol]])
                stuk(K, r0-.3, r1+.3); stuk(s.band, a, r0); stuk(s.band, r1, e); [stuk(s.vol, p, q) for p, q in m]
                if s.veld is not None: stuk(s.veld, a+s.wi, r0); stuk(s.veld, r1, e-s.wi)
            else:
                stuk(s.band, xa, xb)
                if s.veld is not None: stuk(s.veld, xa+s.wi, xb-s.wi)
            if s.sier:
                i = len(g.b.d); s.sier(); w = json.dumps(g.b.d[i:]); del g.b.d[i:]
                for x, r in ((xa, 1), (xb, -1)): g.b.d.append({'g': json.loads(w), 'm': [0, r, round(k(x), 5), round(f(x)-k(x)*z1, 2), -s.k, 0, 0, s.k*s.w, 0, 0, 1, 0]})
        g.samen(maak)

    def leg(s, y0, y1, doe):
        """Versiering op de voorkant, in een vlak dat de console tussen de hoogten y0 en y1 raakt."""
        i = len(s.g.b.d); doe(); scheef(s.g, i, y0, s.front(y0), y1, s.front(y1))


    def blad(s, x, y0, y1, b, n=5, hoog=6, voet=.55, rib=3.2):
        """Een hangend acanthusblad dat de welving van de voorkant volgt: n paar lobben, een nerf en een omgekrulde top."""
        def maak():
            d = (y1-y0)/n; g = s.g
            for i in range(n):
                y = y0+d*i; w = b*(1-(1-voet)*max(0, i-n*.4)/(n*.6)); e = min(y+d*1.5, y1)
                s.leg(y, e, lambda: [bloemblad(g, x+k*b*.03, y+d*.05, l*w/2, d*q, k*a, hoog*h, 0, .7, breedst=.58) for k in (1, -1) for l, q, a, h in ((1.02, .92, 122, 1), (.8, .7, 146, 1.3))])
            q = s.vol.buffer(rib*.8, join_style=1).intersection(box(-9e3, y0, 9e3, y1-d*.2)); q = q.difference(s.vol.buffer(-3)) if not q.is_empty else q
            for v in delen(q): v.area > 5 and g.zet(N, 1, x-rib/2, x+rib/2, rond(Polygon([(-s.k*(u-s.w), g.H-y) for u, y in v.simplify(.1).exterior.coords])))
            s.leg(y1-d*.8, y1, lambda: hangblad(g, x, y1-d*.9, y1+d*.12, b*voet*.8, 0, 5, hoog*1.3))
        s.g.samen(maak)


def hangblad(g, x, y0, y1, b, uit=0, n=7, hoog=10, mat=N):
    """Een hangend acanthusblad onder een console: een waaier van lobben om een bolle kern, met een nerf."""
    def maak():
        h = y1-y0; bol(g, x, y0+h*.36, b*.4, h*.34, h*.52, 0, hoog*.75, uit, 0, mat)
        for r, m, k in ((1, n, 0), (.62, n-2, 1)):
            for i in range(m): t = 2*i/(m-1)-1; bloemblad(g, x+t*b*.16, y0+h*.03, min(h*r*(1-.36*abs(t)**1.5), b*.5/max(.2, abs(math.sin(math.radians(t*72))))), b*1.55/m*(1-.2*k), 180-t*72, hoog*(.72+.25*k), uit+hoog*.2*(1+k), .7, mat, .6)
    g.samen(maak)


def opschuiven(b, i, dx, dy=0):
    """Verschuif alles vanaf onderdeel `i` op het blad."""
    b.d[i:] = [{'g': b.d[i:], 'm': [1, 0, 0, dx, 0, 1, 0, 0, 0, 0, 1, -dy]}]


def eierlijst(g, n, x0, x1, onder, top, uit0, uit1, hoog=4):
    """Een eierlijst op een bolle lijst: het vlak helt van uit0 onder naar uit1 boven."""
    i = len(g.b.d); g.sier('eieren', n, (x0, top, x1, onder), 0, hoog); scheef(g, i, onder, uit0, top, uit1)


def koord(g, x0, y0, x1, y1, n, r, uit):
    """Een snoer van n langwerpige kralen met schijfjes ertussen."""
    def maak():
        L = math.hypot(x1-x0, y1-y0)/n; a = richting((x0, y0), (x1, y1))
        for i in range(n): X = lambda t: (x0+(x1-x0)*(i+t)/n, y0+(y1-y0)*(i+t)/n); bol(g, *X(.36), r, L*.3, L*.3, a, r, uit); bol(g, *X(.76), r*.95, L*.07, L*.07, a, r*.9, uit); bol(g, *X(.92), r*.95, L*.07, L*.07, a, r*.9, uit)
    g.samen(maak)


@blad('033L', 'Consolen: dertien consoles van kroonlijsten, vensters en balkons, van voren en van opzij', (22, -7), 1516)
def _(b, H):
    g = Gevel(b, H); b.X = 9e3; muur = lambda x0, y0, x1, y1, D, uit=0: g.vlak((x0, y0, x1, y1), uit, D)
    # 1. Voluutconsole van een Griekse deur, met palmetten op de lijst en een geprofileerde omlijsting.
    T = leden('r4 r1+1 r11+4 r1+2 r19+2 r1-2 k15+9 r37 h30+10 r16+13', -9); W = leden('k32+19 r16 k14+12')
    def fries(q):
        def maak():
            for x in q['palm']: palmet(g, x, 190, 34, 34, 7, krullen=0)
            for x in q['groot']: palmet(g, x, 190, 78, 56, 9, krullen=0)
            for x in q['blad']: acanthus(g, x, 135, 196, 44, 0, 4)
            for x, s in q['bloem']: bloem(g, x, 143, 9, 6); steel(g, f'{x},{150} B{x-s*14},{160},{x+s*16},{176},{x-s*6},{186}', 1.5, 1.1)
        g.samen(maak)
    def lijst1(x0, x1, uit, diep, q, ei=(), li=0, re=2):
        g.kroon(x0, x1, 251, T, uit, links=li, rechts=re, diep=diep); g.samen(lambda: [krul(g, x, 197+(4 if s < 0 else 0), 12, s, 90, 1.5, .28, uit=uit+6) for x, s in q['krul']]); i = len(b.d); fries(q); scheef(g, i, 214, uit+6, 134, uit+12.5); koord(g, x0+1, 240.5, x1-4, 240.5, max(3, round((x1-x0)/18.5)), 5, uit-5)
    def wang1():
        for w, r in (('88,253 88,440 B88,500,110,514,140,514 B172,514,190,495,190,474', 1.1), ('150,262 B174,266,185,288,185,312 B185,350,150,385,135,415 B117,447,120,470,132,488', 1.1)): steel(g, w, r)
        krul(g, 132, 306, 40, 1, 60, 3.2, .07); krul(g, 158, 476, 29, -1, 90, 2.6, .08); krul(g, 110, 354, 19, 1, 90, 1.9, .16, uit=-3); krul(g, 122, 397, 14, -1, 100, 1.8, .18, '102,378 B108,372,118,376,122,383', uit=-3)
        for x, y, l, w, a in ((150, 344, 30, 11, 240), (155, 350, 32, 11, 222), (152, 362, 24, 9, 200), (131, 440, 40, 12, 28), (134, 440, 36, 12, 48), (138, 444, 30, 10, 66), (126, 436, 32, 10, 10)): bloemblad(g, x, y, l, w, a, 5, -3)
        takje(g, '104,496 B98,470,100,440,98,392', 5, 15, 7, 1.3, -3); wijnblad(g, 116, 472, 22, 170, 3, 40, -3)
    c = Console(g, 84, 1, ['84,251 92,251 92,440 B92,496,112,510,140,510 B170,510,186,494,186,474 194,474 B194,500,172,518,140,518 B108,518,84,500,84,440', schijf(132, 306, 47), schijf(158, 476, 31), streng('134,263 B165,262,185,285,185,312 B185,350,150,385,135,415 B117,447,120,470,132,488 B140,500,155,507,170,503', 9)], '88,251 160,251 160,262 185,300 180,350 135,415 122,450 150,512 120,514 88,480', wang1, 4)
    i = len(b.d); muur(62, 100, 84, 604, 118); lijst1(84, 178, 6, 112, {'krul': ((107, 1), (139, -1), (167, 1)), 'palm': (155,), 'groot': (100,), 'blad': (), 'bloem': ((133, 1),)}); g.kroon(84, 138, 313, W, -101, links=0, rechts=2, diep=118); c.opzij(100); g.vlak('84,505 113,510 H106,532 V84,541', -12, 88); opschuiven(b, i, -62)
    lijst1(155, 471, 94, 1, {'krul': ((166, 1), (194, -1), (218, 1), (249, -1), (278, -1), (291, 1), (320, -1), (350, 1), (378, -1), (406, 1), (437, -1), (462, 1)), 'palm': (273, 333, 455), 'groot': (213, 393), 'blad': (303,), 'bloem': ((177, 1), (249, -1), (357, 1), (430, -1))})
    g.kroon(155, 371, 313, W, 54, links=0, rechts=0); eierlijst(g, 5, 165, 371, 312, 282, 63, 72.5); koord(g, 155, 317.5, 364, 317.5, 8, 4.5, 54); koord(g, 364.5, 322, 368, 600, 9, 4.5, 54); koord(g, 155, 398, 288, 398, 5, 4.5, 54); koord(g, 288.5, 402, 288.5, 548, 5, 4.5, 54)
    g.vlak([(155, 313), (371, 313), (371, 602), (279.5, 602), (279.5, 405.5), (155, 405.5)], 54, 1); g.lijst([(155, 517.5), (168, 517.5), (168, 602)], leden('r18 r5+4 o9+12 r19+3 r6+6 o13+11 r19+2 r7+4 o15+13 r1+3', -58), 54)
    g.knop(324, 357, 34, 'r2+3 r5-1 r1-1.5 r12', 54); [bloemblad(g, 324+12*math.sin(t), 357-12*math.cos(t), 21, 13, math.degrees(t), 5, 54, .3) for t in (2*math.pi*k/10 for k in range(10))]; bloem(g, 324, 357, 15, 10, 56, lagen_=1); g.knop(324, 357, 8, 'k3+3 r1 k4+2', 56)
    g.vlak((371, 251, 472, 602), 0, 26); g.vlak((280, 313, 371, 602), 0, 26); c.voor(372, 472, [(372, 376), (378, 382), (384, 388), (456, 460), (462, 466), (468, 472)], 3.5, [(500, 519)])
    c.leg(275, 345, lambda: g.samen(lambda: [krul(g, 420+s*22, 279, 18, -s, 90, 1.6, .24) for s in (1, -1)])); c.leg(300, 345, lambda: hangblad(g, 420, 296, 343, 52, 0, 9, 7))
    for x in (411, 431): g.zet(N, 1, x-3, x+3, rond(Polygon([(84-u, H-y) for u, y in max(delen(c.vol.buffer(-1).intersection(box(0, 330, 300, 503))), key=lambda d: d.area).exterior.coords])))
    bol(g, 421, 520, 42, 10, 22, 0, 26, 0)
    # 2. Hoge S-vormige console naast een omlijsting met oren.
    T = 'r15 k12+12 r1+3 r.1+2 h12+11 r8+4'; band = [streng('985,206 B985,180,966,170,943,170 B912,170,897,192,897,222 B897,300,973,370,973,456 B973,510,950,540,918,540 B900,540,906,515,906,505', 25), schijf(943, 206, 47), schijf(921, 520, 29)]
    def wang2():
        for w in ('983,206 B983,180,966,159,943,159 B905,159,886,190,886,222 B886,305,961,370,961,456 B961,505,945,531,918,531', '908,214 B912,300,984,370,984,456 B984,515,955,549,921,549 B905,549,893,534,893,518 B893,506,905,497,919,497'): steel(g, w, 1.6)
        krul(g, 943, 206, 33, -1, 180, 2.1, .1); krul(g, 921, 520, 20, 1, 60, 1.7, .13)
        for l, w, a in ((40, 11, 110), (46, 11, 128), (54, 12, 146), (62, 13, 160), (44, 11, 178), (34, 10, 200), (28, 9, 222)): bloemblad(g, 950, 262, l, w, a, 5, -6)
        vrucht(g, 933, 251, 8, -6); bloemblad(g, 950, 262, 24, 14, 20, 6, -6); g.vlak((944, 262, 957, 275), -2, 7)
    c = Console(g, 985, -1, band, '985,206 985,470 970,440 900,240 943,206', wang2, 6); i = len(b.d); muur(985, 100, 1006, 625, 62); g.kroon(925, 985, 157, T, 7, links=2, rechts=0, diep=55); g.sier('eieren', 4, (913, 127, 985, 141), 13, 4); c.opzij(46)
    g.vlak('985,520 960,530 B938,545,932,560,940,570 B955,585,970,590,972,610 985,625', -14, 32); takje(g, '935,556 B940,580,970,585,976,618', 6, 20, 9, 1.4, -10); takje(g, '975,522 B950,540,945,556,956,572', 4, 13, 6, 1.2, -10)
    g.kroon(589, 830, 161, T, 60, links=2, rechts=0, diep=1); g.sier('eieren', 11, (577, 131, 830, 145), 66, 4); g.kroon(707, 830, 207, 'r4+2 r4+1 r20+1 r4+1 r9 r5+3', 12, links=0, rechts=0); g.pijpen((710, 179, 830, 200), 13, 16.5, 2.5, voet=1); koord(g, 709, 171, 830, 171, 11, 4.5, 16)
    g.vlak((640, 158, 709, 625), 0, 26); g.vlak([(706, 200), (830, 200), (830, 379), (765, 379), (765, 497), (815, 497), (815, 625), (706, 625)], 0, 26); g.lijst([(815, 625), (815, 496), (765, 496), (765, 379), (830, 379)], 'r3+4 r28+2 t4+2 r6+1 r6+3 r9+3', 0)
    c.voor(661, 707, [(661, 666), (679, 683.5), (686, 690), (702, 707)], 4, [(497, 549)]); [bol(g, x, y, 3, 9, hoog=10, uit=c.front(y)-37) for x in (660, 708) for y in (213, 521)]; hangblad(g, 684, 540, 626, 40, 10, 9, 22)
    # 3. Kleine console met een rozet in de voluut en rankwerk.
    def wang3():
        krul(g, 574, 381, 29, 1, 60, 1.35, .14, oog=0); g.knop(574, 381, 15, 'r2+3 r1-2 r12', 0); bloem(g, 574, 381, 13, 8, .5, lagen_=1); krul(g, 567, 494, 14, -1, 90, 1.3, .16, oog=0); bloem(g, 567, 494, 6, 6, 0, lagen_=1); [steel(g, w, 1.1) for w in ('590,356 B607,364,608,392,600,408 B590,434,561,456,555,486', '596,412 B580,436,552,462,549,492 B549,504,556,510,567,510')]
        takje(g, '552,470 B546,440,560,430,552,405', 5, 15, 8, 1.2, -3); wijnblad(g, 566, 420, 18, 120, 5, 50, -3); wijnblad(g, 575, 428, 15, 30, 3, 40, -3); krul(g, 558, 441, 8, 1, 90, 1.2, .24, uit=-3); [bloemblad(g, 552, y, 14, 7, a, 4, -3) for y, a in ((356, 60), (396, 100), (362, 110))]
    c = Console(g, 535, 1, [schijf(574, 381, 35), schijf(567, 494, 17), streng('590,356 B609,366,608,392,598,412 B584,438,554,462,552,492', 13), box(535, 351, 547, 512)], '545,351 600,351 605,372 596,408 565,455 552,490 545,512', wang3, 4)
    muur(515, 306, 535, 552, 58); g.kroon(535, 605, 351, 'o8+5 r1+2 k11+4 r5+3', 5, links=0, rechts=2, diep=48); g.sier('eieren', 7, (536, 332, 612, 343), 13, 3); c.opzij(42)
    # 4. Voluutconsole onder een kroonlijst: doorsnede en aanzicht, met een hangend blad.
    T, V = 'r29 r1-1 r5+3 o20+16 r6+3', 'o13+15 r15+12 r2+4 o13+14 r7+3'; L4 = leden('r23 o9+6 r1+2 r30+2 r5+1 o15+14 r8+1', -7); w = 97; f = lambda y0, t, u=0, w0=0: [(w+u+v, y0-l) for l, v in leden(t, w0)]
    i = len(b.d); g.vlak(Polygon([(72, 620), (86, 620), (86, 645), *reversed(f(706, T, 85)), (w+45, 706), *reversed(f(756, V)), (w, 851), *[(w+v, 942-l) for l, v in reversed(L4)], (72, 942)]).buffer(0), 0, 90)
    def wang4():
        krul(g, 137, 752, 40, 1, 90, 2.6, .08); krul(g, 138, 911, 22, -1, 90, 2.4, .1); steel(g, '137,706 B168,706,185,725,185,752 B185,790,148,830,126,866 B118,880,115,888,120,893', 1.2); steel(g, '137,720 B158,720,171,734,171,752 B171,785,138,820,114,850', 1.2)
        [bloemblad(g, 148, 788+k*4, l, 14, a, 6, -4) for k, (l, a) in enumerate(((44, 268), (42, 250), (52, 236), (56, 222)))]
    c = Console(g, w, 1, [schijf(137, 752, 48), schijf(138, 911, 25), '137,704 B168,704,187,725,187,752 B187,790,150,830,128,866 B118,882,114,892,120,898 110,905 97,905 97,860 113,850 B138,820,171,785,171,752'], '97,706 137,706 171,752 113,852 97,852', wang4, 5)
    e = len(b.d); c.opzij(73); g.vlak((w, 850, 116, 1048), -8, 81); g.vlak('116,936 B136,950,142,965,141,980 B140,1000,125,1015,112,1020 100,1020 100,936', -12, 61); takje(g, '120,944 B140,962,142,992,110,1016', 7, 14, 7, 1.4, -12); b.d[e:] = [{'g': b.d[e:], 'm': [1, 0, 0, 0, 0, 1, 0, 90, 0, 0, 1, 0]}]
    g.kroon(222, 449, 706, T, 85, links=0, rechts=2, diep=1); g.kroon(222, 347, 756, V, 0, links=0, rechts=2, diep=1); g.vlak([(222, 706), (449, 706), (449, 1048), (347, 1048), (347, 850), (222, 850)], 0, 26); g.lijst([(222, 942), (257, 942), (257, 1003)], L4, 0); g.vlak((359, 706, 433, 1048), 19, 1)
    c.voor(357, 431, [(357, 366), (422, 431)], 3.5, (), (703, 940, 364, 427)); hangblad(g, 396, 940, 1022, 60, 19, 11, 22); [bloemblad(g, 396+s*9, 938, 34, 20, 180, 8, 38) for s in (-1, 1)]
    # 5. Schuine schoor met druiventros onder een kroonlijst.
    T = 'r38 r1-3 h10+8 r3+1 r1+1 r16 k4+6 r5 t4+1.5'; V = 't5+2 r2 h16+12 r5+2'
    def wang5(): bloem(g, 960, 912, 10, 7, 1, lagen_=1); g.knop(960, 912, 15, 'r2+3 r1-1.5 r12', 0); krul(g, 909, 768, 7.5, -1, 0, 1.3, .22); krul(g, 948, 772, 6.5, 1, 90, 1.3, .22)
    c = Console(g, 984, -1, ['877,750 890,750 B893,765,900,778,905,790 955,882 B966,884,971,894,972,902 956,900 B954,892,950,890,946,888 877,762', schijf(960, 912, 15), streng('892,751 B892,772,905,757,918,758 B932,762,928,786,948,787 B964,787,962,770,976,767', 7), schijf(909, 768, 9), schijf(948, 772, 8), '922,758 934,753 932,766', '938,768 936,753 950,765'], None, wang5)
    i = len(b.d); muur(984, 636, 1004, 1028, 70); muur(970, 895, 985, 1028, 42); g.kroon(846, 984, 728, T, 8, links=2, rechts=0, diep=62); g.vlak('828,650 984,641 984,655 836,655', 14, 60); g.kroon(879, 984, 750, V, 0, links=2, rechts=0, diep=56); c.opzij(40); tros(g, 966, 924, 974, 16, 0)
    g.kroon(611, 822, 728, T, 138, links=2, rechts=0, diep=1); g.vlak([(595, 650), (680, 642), (822, 642), (822, 655), (600, 655)], 150, 1); g.kroon(637, 681, 750, V, 107, links=2, rechts=2, diep=1); g.kroon(681, 822, 750, V, 5, links=0, rechts=0)
    g.vlak((612, 728, 822, 852), 0, 26); g.vlak((640, 852, 688, 1032), 0, 26); g.lijst([(758, 1032), (758, 929), (820, 929)], 'r29+4 r29+3 o12+7 r8+2', 0); g.lijst(cirkelboog(730, 801, 26, 90, 450, stap=9), 'k3+3', 0, 1); g.lijst([(822, 772), (770, 772), *cirkelboog(722, 801, 57, 30, -30, stap=6), (770, 830), (822, 830)][::-1], 'k3+3', 0)
    c.voor(639, 680, [(639, 643), (654, 659), (661, 666), (676, 680)], 3, [(750, 753), (888, 900)]); c.leg(760, 880, lambda: g.samen(lambda: [krul(g, 660+s*9, 762, 8, -s, 90, 1.4, .26) for s in (1, -1)]+[wijnblad(g, 660, 764, 28, 180, 5, 34, 0)])); g.vlak((640, 928, 680, 1032), 14, 1, N, [(646, 975, 675, 1033)]); g.vlak((645, 974, 676, 1032), 11, 1)
    g.samen(lambda: [bol(g, 660+(i_-(3-r)/2)*8.5, 932+r*8, 5, 5, hoog=8, uit=32-r*3) for r in range(4) for i_ in range(4-r)]+[wijnblad(g, 660+s*8, 944, 24, 180-s*62, 4, 34, 16) for s in (1, -1)]+[wijnblad(g, 660, 948, 26, 180, 5, 32, 16)])
    # 6. Console met palmet op de wang.
    def wang6(): palmet(g, 556, 852, 24, 36, 7, -3, krullen=1); palmet(g, 551, 884, 14, 24, 5, -3, krullen=0); krul(g, 561, 917, 13, -1, 90, 1.5, .2); [bloemblad(g, 556, 908, 18, 8, a, 4, -1) for a in (12, 36, 62)]; steel(g, '573,812 573,860 B570,874,556,892,549,910', 1.1)
    c = Console(g, 537, 1, [box(537, 808, 543, 930), box(537, 808, 576, 814), '570,808 576,808 576,860 B574,880,560,892,556,908 545,916 543,900 B552,885,570,866,570,850', schijf(561, 919, 17)], '540,810 574,810 574,860 552,900 548,926 540,926', wang6, 3)
    muur(518, 712, 537, 1000, 56); g.kroon(537, 581, 808, 'r18 r2+1 r5+3 h20+15 r3+2 r8+3', 4, links=0, rechts=2, diep=46); c.opzij(42); hangblad(g, 546, 930, 962, 20, -12, 5, 7)
    # 7. Balkonplaat op een vierkante console met een reliëf in een parelrand; daarboven de voet van een zuil.
    T = 'r24 o12+7 r1+2 r5'; U = 'r5+0 k18+13'; g.kroon(92, 403, 1129, T, 104, links=0, rechts=2); g.vlak([(92, 1087), (92, 1084), (350, 1084), (413, 1087)], 104, 1)
    g.vlak((92, 1128, 402, 1250), 0, 26); g.kroon(92, 224, 1153, U, 0, links=0, rechts=0); eierlijst(g, 6, 100, 215, 1147, 1131, 6, 12.5); g.kroon(224, 350, 1153, U, 70, links=2, rechts=2, diep=1); eierlijst(g, 6, 227, 350, 1147, 1131, 76, 82.5); g.vlak((224.5, 1152, 349.5, 1249), 66, 1)
    [wijnblad(g, x, 1147, 17, 0, 5, 34, 74, breed=.36) for x in (221, 353)]; g.lijst([(243, 1229), (243, 1173), (331, 1173), (331, 1229)], 'r4+2.5', 66, 1); [koord(g, *v, n, 2.2, 67.6) for *v, n in ((240, 1171, 334, 1171, 9), (240, 1231, 334, 1231, 9), (241, 1174, 241, 1229, 5), (333, 1174, 333, 1229, 5))]
    palmet(g, 287, 1203, 34, 30, 7, 66, krullen=0); palmet(g, 287, 1230, 24, 22, 5, 66, krullen=0)
    g.samen(lambda: [krul(g, 287+s*25, 1204, 12, s, 90, 1.6, .22, f'{287+s*4},1226 B{287+s*4},{1200},{287+s*14},{1190},{287+s*25},{1192}', 66) for s in (1, -1)]+[krul(g, 287+s*x, y, r, -s*k, 90, 1.3, .26, uit=66) for s in (1, -1) for x, y, r, k in ((33, 1180, 7, 1), (17, 1180, 6, -1), (36, 1222, 6, 1), (15, 1221, 6, -1))]+[bloemblad(g, 287+s*x, y, 12, 6, s*a, 3, 66) for s in (1, -1) for x, y, a in ((38, 1196, 40), (38, 1206, 130), (26, 1190, 20), (24, 1218, 160))])
    g.vlak((224, 1071, 347, 1085), 66, 57); g.draai(285.5, 1071, 53, 't12+8 r2-3 s8+3 r2-1 t10+5 r3-4 r11-3', 4)
    # 8. Kleine balkonconsole, doorsnede en aanzicht.
    c = Console(g, 460, 1, ['460,1134 485,1134 B493,1140,498,1148,496,1156 B493,1168,480,1172,479,1183 474,1186 460,1186', schijf(479, 1190, 8)], None, lambda: krul(g, 479, 1190, 6.5, -1, 90, 1.6, .2))
    T, U = 'r30 r1+2 k7+6 r3+2', 'h7+7 r3+2'; i = len(b.d); g.vlak(Polygon([(440, 988), (457, 988), (457, 1009), (468, 1009), (468, 1072), (457, 1072), (457, 1084), *[(490+v, 1125-l) for l, v in reversed(leden(T))], (490, 1125), *[(460+v, 1135-l) for l, v in reversed(leden(U))], (460, 1146), (470, 1147), (470, 1197), (460, 1198), (460, 1208), (471, 1208), (471, 1232), (440, 1232)]).buffer(0), 0, 60); g.kroon(460, 486, 1135, U, -8, links=0, rechts=2, diep=50); c2 = len(b.d); c.opzij(43); b.d[c2:] = [{'g': b.d[c2:], 'm': [1, 0, 0, 0, 0, 1, 0, 60, 0, 0, 1, 0]}]; opschuiven(b, i, -8)
    g.vlak((577, 988, 650, 1083), 0, 26, N, [Polygon(stadion(586, 960, 690, 1008, 4)), Polygon(stadion(586, 1019, 690, 1071, 4))]); g.vlak((584, 988, 650, 1072), -5, 26)
    g.kroon(530, 616, 1125, T, 32, links=0, rechts=2); g.kroon(530, 576, 1135, U, 0, links=0, rechts=0); g.kroon(576, 618, 1135, U, 26, links=2, rechts=2, diep=1); g.kroon(618, 650, 1135, U, 0, links=0, rechts=0); g.vlak((530, 1083, 650, 1232), -5, 26); g.vlak((530, 1147, 650, 1197), 4, 26); g.vlak((530, 1208, 650, 1232), 5, 26); c.voor(577, 618, [(577, 581), (596, 600), (602, 606), (614, 618)], 2.5, [(1181, 1200)])
    # 9. Dubbele voluutconsole onder een plaat met een lopende hond.
    T = 'h12+12 r3+2'; S9 = 'r4 o7-10 r2-3'; w = 976
    c = Console(g, w, -1, ['976,1128 942,1128 B930,1130,923,1140,923,1151 B923,1168,938,1177,952,1179 952,1186 B965,1188,973,1204,973,1218 974,1232 976,1232', schijf(945, 1151, 22), schijf(960, 1224, 13)], None, lambda: (krul(g, 945, 1151, 15, -1, 180, 1.4, .13), krul(g, 960, 1224, 11, -1, 90, 1.4, .16)))
    i = len(b.d); g.vlak(Polygon([(1000, 1040), (984, 1040), (984, 1079), (908, 1079), (908, 1114), (957, 1114), *pad('957,1118 B962,1126,970,1122,971,1130'), (975, 1130), (975, 1150), *pad('978,1150 B982,1152,985,1155,986,1160'), (990, 1160), (990, 1206), *pad('986,1208 B982,1214,976,1212,976,1218'), (975, 1236), *pad('982,1238 982,1243 986,1244'), (986, 1284), (1000, 1284)]).buffer(0), 0, 70)
    e = len(b.d); g.kroon(929, 976, 1128, T, -2, links=2, rechts=0, diep=54); c.opzij(56); g.vlak((974, 1234, 988, 1268), -5, 51); b.d[e:] = [{'g': b.d[e:], 'm': [1, 0, 0, 0, 0, 1, 0, 70, 0, 0, 1, 0]}]; g.vlak((976, 1114, 988, 1284), -70, 127); g.kroon(935, 985, 1079, S9, 12, links=2, rechts=0, diep=70); g.vlak((935, 1040, 985, 1066), 0, 70)
    g.vlak((662, 1079, 886, 1114), 68, 1, N, [(668, 1085, 887, 1108.5)]); g.vlak((667, 1084, 886, 1109), 65, 1); g.samen(lambda: [krul(g, 682+28.2*k, 1096, 8.5, -1, 0, 1.2, .24, None, 65) for k in range(7)]+[steel(g, f'{675+28.2*k},1101 B{684+28.2*k},{1110},{690+28.2*k},{1090},{708+28.2*k},{1087.5}', 1.5, 1.5, 65) for k in range(7)]+[g.vlak([(x+a, y), (x+a+5, y), (x+a+2.5, y+d)], 67, -60, N, klein=.3) for k in range(7) for x in (675+28.2*k,) for a, y, d in ((8, 1088, 4), (14, 1106, -4))])
    g.kroon(689, 886, 1079, 'r4+17 o7-11 r2-3', 24, links=2, rechts=0); g.vlak((689, 1042, 886, 1067), 24, 1); g.kroon(743, 886, 1128, T, 0, links=0, rechts=0); g.kroon(686, 744, 1128, T, 48, links=2, rechts=2, diep=1); g.vlak((690, 1113, 886, 1290), -4, 26); g.vlak((743, 1238, 886, 1245), 3, 1)
    g.vlak((744, 1129, 886, 1238), 6.2, 1, N, [(761, 1147, 887, 1220)]); g.lijst([(775, 1206), (775, 1161), (886, 1161)], 'p14+10', -4); g.lijst([(886, 1206), (775, 1206)], 'p14+10', -4); c.voor(687, 743, [(687, 697), (733, 743)], 3); g.vlak(Polygon([(691, 1236), *cirkelboog(716, 1243, 25.5, 180, 360, stap=8), (741.5, 1236)]), 8, 1)
    # 10. Balkonconsole met een groot acanthusblad.
    T = 'r1+2 r11-1 r1+2 r3+1 h7+6 r2+1'
    def wang10():
        krul(g, 191, 1333, 13, -1, 90, 1.7, .2); krul(g, 114, 1427, 12, 1, 180, 1.5, .2); steel(g, '180,1333 B180,1322,190,1320,200,1321 B214,1324,218,1336,217,1346 B213,1376,165,1388,140,1402 B124,1412,126,1424,120,1436', 1.2); steel(g, '206,1340 B202,1362,170,1370,135,1382 B105,1394,96,1410,97,1424', 1.2)
        takje(g, '124,1412 B140,1388,205,1385,214,1340', 9, 15, 7, 1.2); [bloemblad(g, 126, 1432, 16, 6, a, 4, 0) for a in (100, 125, 75)]
    c = Console(g, 93, 1, [schijf(193, 1333, 15), schijf(114, 1424, 16), '193,1318 200,1318 B214,1320,221,1332,220,1346 B216,1378,170,1392,142,1404 B128,1412,130,1424,124,1434 98,1430 93,1430 93,1418 B96,1400,115,1386,135,1379 B170,1366,204,1360,207,1338'], '93,1318 200,1318 207,1340 135,1382 100,1405 93,1420', wang10, 9)
    muur(74, 1262, 93, 1450, 136); g.kroon(93, 229, 1318, T, 11, links=0, rechts=2, diep=126); bloem(g, 133, 1306, 13, 4, 16, lagen_=1); g.sier('eieren', 6, (95, 1321, 180, 1334), -8, 4); g.vlak((93, 1334, 181, 1338), -5, 20); c.opzij(126)
    g.vlak((263, 1318, 440, 1450), 0, 26); g.kroon(273, 429, 1318, T, 136, links=2, rechts=2, diep=1); bloem(g, 350, 1306, 13, 4, 142, lagen_=1); c.voor(287, 413, [(287, 296), (404, 413)], 5); c.blad(351, 1322, 1432, 86, 6, 7)
    # 11. Console met een glad blad, onder een omlopende lijst.
    T = 'r4 r1+4 k10+8 r1+2 r4+2'; w = 0
    c = Console(g, 0, 1, '0,1311 60,1311 B66,1330,62,1350,48,1366 B34,1384,24,1396,24,1410 B24,1424,30,1430,30,1438 0,1438'); g.vlak((460, 1262, 618, 1450), 0, 26); g.kroon(460, 618, 1312, T, 5, links=0, rechts=0); g.kroon(490, 590, 1312, T, 62, links=2, rechts=2, diep=1); g.kroon(460, 618, 1270, 'r5+3', 0, links=0, rechts=0); g.vlak((491, 1311, 590, 1441), 4, 1); g.kroon(460, 618, 1445, 'r5+3', 0, links=0, rechts=0)
    c.voor(490, 590, [(490, 494), (532, 536), (544, 548), (586, 590)], 4, (), (1311, 1440, 502, 579)); [bol(g, 540, y, 3.4, 3.4, hoog=4, uit=c.front(y)-5) for y in range(1388, 1439, 7)]
    def glad():
        for s in (1, -1):
            for x, y, l, w, a, h in ((8, 1312, 50, 34, 128, 7), (4, 1318, 56, 34, 146, 9), (3, 1326, 56, 28, 166, 11)): bloemblad(g, 540+s*x, y, l, w, s*a, h, 0, 0, breedst=.62)
        bloemblad(g, 540, 1312, 76, 34, 180, 13, 0, 0, breedst=.66); steel(g, '540,1312 540,1370', 2.6, 1.4, 10)
    c.leg(1316, 1390, glad); g.lijst([(460, 1330), (470, 1330), (470, 1404), (460, 1404)][::-1], 'r2+3 r3-1 r3+2', 0)
    # 12. Dubbele voluutconsole met twee bladeren onder een bladlijst.
    T = 'r4+2 r1-2 z14+9 r1+1 r6'; w = 987
    def wang12(): krul(g, 875, 1367, 23, -1, 80, 3, .09); [steel(g, v, 1) for v in ('878,1341 B905,1341,912,1376,935,1398 B950,1412,965,1414,982,1414', '876,1346 B900,1350,905,1380,928,1402 B945,1419,962,1420,985,1420')]; [bloemblad(g, 895, 1371, 17, 7, a, 4, -4) for a in (200, 180, 160, 140)]; g.lijst([(972, 1404), (972, 1356), (912, 1356)], 'r3+1 r4+1.5 r5+1', -5)
    c = Console(g, w, -1, [schijf(874, 1367, 26), '874,1341 B910,1341,918,1376,940,1398 B955,1412,970,1408,987,1408 987,1423 B960,1424,945,1424,925,1404 B905,1384,898,1362,874,1362'], '874,1341 987,1341 987,1420 940,1404', wang12, 5)
    muur(987, 1300, 1006, 1440, 140); g.kroon(859, 987, 1339, T, 3, links=2, rechts=0, diep=130); g.sier('lelie', 8, (850, 1321, 986, 1335), 9, 3); c.opzij(127)
    g.vlak((632, 1339, 804, 1440), 0, 26); g.kroon(653, 782, 1339, T, 128, links=2, rechts=2, diep=1); g.sier('lelie', 8, (647, 1321, 788, 1335), 134, 3); c.voor(654, 781, [(654, 662), (668, 671), (707, 712), (715, 720), (724, 728), (764, 767), (773, 781)], 5)
    c.leg(1345, 1380, lambda: [hangblad(g, x, 1340, 1371, 36, 0, 7, 9) for x in (689, 746)])
    # 13. Vensterdorpel op een kleine console: doorsnede (b) en aanzicht (a).
    g.vlak('493,205 588,201 588,237 520,237 520,240 T3:523,245 526,246 526,275 529,275 529,304 560,304 560,275 537,275 537,237 508,237 507,229 500,231 500,216 H493,210', 0, 60); g.vlak('526,246 516,246 B510,256,518,262,522,270 526,275', -6, 40); g.vlak((526, 165, 565, 203), -8, 40)
    g.kroon(503, 590, 654, 'r16 h4+3 r1+2 r8', 22, links=2, rechts=0); g.kroon(518, 552, 667, 'h7+5 r6+1', 12, links=2, rechts=2, diep=1); g.vlak((500, 652, 590, 700), -4, 26); g.vlak((552, 654, 590, 667), 3, 1); g.kroon(518, 552, 697, 'r2+1 r1-1 r27', 9, links=2, rechts=2, diep=1); g.vlak((519, 668, 551, 694), 12, 1, N, [poort(x-6, x+6, 691, 675) for x in (527, 543)]); g.vlak((518, 696, 590, 699), 2, 1); g.lijst([(590, 688), (560, 688), (560, 674), (590, 674)], 'r2+2', -4)
    [g.vlak((x0, 588, x1, 628), u, 10) for x0, x1, u in ((514, 519, 4), (518, 552, 8), (526, 544, 11), (551, 556, 4), (556, 590, -2))]; g.vlak((556, 624, 590, 628), 4, 10)


def voegen(g, onder, tekst, uit, lijnen, dik=1.):
    """Schuine stootvoegen over een lijst die op `onder` begint; elke lijn is (x onder, x boven)."""
    q = leden(tekst); top = q[-1][0]; v = rond(Polygon([(3, g.H-onder), *[(-uit-w-.4, g.H-onder+u) for u, w in ([(0, 0)]+q)], (3, g.H-onder+top)]))
    for x0, x1 in lijnen: k = (x1-x0)/top; a = x0-k*(g.H-onder); g.zet(LOOD, 1, round(a-dik/2, 2), round(a+dik/2, 2), v, round(k, 5), round(k, 5), 1)


def voluutboog(g, cx, weg, binnen, sima, uit, oog, r, slag=2.2, dik=.13):
    """Een halve ronde fronton die in een voluut eindigt, met zijn spiegelbeeld; `weg` is de lijn onder de sima, van het dek naar de voluut."""
    def maak():
        q = leden(binnen); L, W = q[-1]; p = leden(sima, W); g.lijst(weg, [(u-L, w) for u, w in q], uit, 4, N, uit+1); g.lijst(weg, p, uit, 0, N, uit+1); u = uit+max(w for _, w in p)
        g.vlak(Point(*oog).buffer(r, quad_segs=14), u, 1); krul(g, *oog, r*.93, 1, 90, slag, dik, uit=u-1); bol(g, *oog, r*.2, r*.2, hoog=r*.2, uit=u)
    beide(g, cx, maak)


@blad('034L', 'Vensterbekroningen: zeven kronen met frontons, krullen, vazen en beeldhouwwerk', (18, -7), 1525)
def _(b, H):
    g = Gevel(b, H); b.X = 9e3; m = Wand(g)
    # 1. Kroonlijst met een halfronde top en omgekrulde hoeken; omlijsting met oren.
    cx = 307.5; k = Kader(g, cx, 6); op, d, c, e, a = [[(135, 392), (135, 322)], [(142, 392), (142, 328), (151, 328), (151, 316)], [(150, 392), (150, 335), (159, 335), (159, 309)], [(161.5, 392), (161.5, 348), (171, 348), (171, 296.5)], [(167, 392), (167, 353), (176.5, 353), (176.5, 291)]]
    k.band(op, d, 0); k.rand(d, 'o6+4 r2+1', 0); k.band(c, e, 5); k.rand(e, 'r5.5+3', 5); k.kroon(176.5, 291, 'r4+3 h9+8 r11+16 h7+6 r3', 14)
    p = pad('93,226 B108,226,118,235,121,246 283.5,222.5 283.5,211'); q = cirkelboog(cx, 211, 24, 180, 0); half = [*p, *q[1:-1]]; w = [*half, *[(2*cx-x, y) for x, y in reversed(p)]]; u = 14+33
    g.vlak(Polygon([(98, 258), (97, 240), (93, 226), *w, (2*cx-97, 240), (2*cx-98, 258)]).buffer(.05), u-4, 1); g.lijst(w, 'r1+2 r4 r3+3', u-4, 0); glas_(g, m, (172.5, 322, 442.5, 392), 'blr'); m.muur((104, 180, 511, 392))
    # 2. Rond fronton met een vrouwenkop in een schelp boven een schildje.
    cx = 787; g.kroon(615, 959, 382, 'r4+1 p2+2 r5+5 p4-5 r4-1 h10+6 r3+4 h5+2 r10+17 r4+4', 4, links=2, rechts=2, diep=1); g.vlak((615, 381, 959, 406), 4, 1); g.geveltop(580, 994, 331, 241, 'o8+8 r1+2 k8+4 r12+17 r3+4', 'o18+10 r4+2', 4, 4, True, (722, 852))
    boog = lambda r: Polygon([(cx-r, 226), (cx-r, 200), *pad(f'{cx-r},200 B{cx-r},{143+(54-r)+27},{cx-r*.45},{143+(54-r)+8},{cx},{143+(54-r)}'), *reversed([(2*cx-x, y) for x, y in pad(f'{cx-r},200 B{cx-r},{143+(54-r)+27},{cx-r*.45},{143+(54-r)+8},{cx},{143+(54-r)}')]), (cx+r, 226)]).buffer(0)
    g.vlak(unary_union([boog(54), g.vorm([(738, 225), (836, 225), (856, 250), (858, 300), (716, 300), (718, 250)])]), 36, 1); g.vlak(boog(54).difference(boog(48.5)), 42, 1); [bloemblad(g, cx+22*math.sin(math.radians(a_)), 196-18*math.cos(math.radians(a_)), 25, 8.5, a_, 4, 36, 0) for a_ in range(-96, 97, 16)]
    kop(g, cx, 221, 50, 38, 'golf'); beide(g, cx, lambda: [krul(g, 746, 207, 10, 1, 180, 1.5, .26, uit=42), krul(g, 737, 232, 6.5, -1, 90, 1.2, .3, uit=40), krul(g, 736, 260, 14, -1, 0, 1.4, .22, '748,205 B752,225,752,240,750,260', 40), krul(g, 700, 286, 9, 1, 90, 1.2, .26, uit=30), steel(g, '708,280 B712,300,704,314,690,314 B680,312,678,302,686,296', 3, 2, 30), bloemblad(g, 716, 268, 30, 14, 214, 7, 30), bloemblad(g, 787, 266, 30, 12, -68, 6, 40), bloemblad(g, 787, 266, 24, 11, -100, 6, 40)])
    g.vlak('738,278 B765,283,809,283,836,278 B846,290,846,306,832,320 B809,311,765,311,742,320 B728,306,728,290,738,278', 42, 1); g.vlak('750,284 B770,288,804,288,824,284 B827,295,827,302,824,310 B804,305,770,305,750,310 B747,302,747,295,750,284', 45, 1); beide(g, cx, lambda: [g.knop(740, 298, 3.5, 'k2+2', 42), krul(g, 781, 321, 5, -1, 90, 1.2, .3, uit=36)]); m.muur((600, 141, 974, 406))
    # 3. Kroonlijst op zuiltjes en een herm, met een fries van ranken en daarboven een sirene.
    cx = 314.5; T = 'r1+1 r4+1 k9+9 r4+2 r11+11 r3+2 o18+17 r5+1.5'; k = Kader(g, cx, 20); k.kroon(165.5, 592, T, 20); k.vlak(165.5, 591, 642, 20); k.kroon(172, 682, 'r8 r4+1.5 r9+3 r4+2 h6+5 r5+4', 20); g.vlak('149,643 142,646 487,646 480,643', 26, 1); g.lijst([(154, 638), (154, 597), (475, 597), (475, 638)], 'r3+2.5', 20, 1)
    def tak(x, s): krul(g, x+s*12, 606, 8, -s, 90, 1.4, .26, f'{x+s*16},{636} B{x+s*2},{628},{x+s*3},{606},{x+s*10},{599}', 20); [bloemblad(g, x+s*(6+i), 612+7*i, 17, 7, s*(74+14*i), 4, 20) for i in range(4)]
    for x in (207, cx, 422): g.samen(lambda: [tak(x, s) for s in (1, -1)]+[bloemblad(g, x, 634, 28, 9, 0, 5, 21)])
    for x in (261, 368): g.samen(lambda: [krul(g, x+s*14, 628, 9, s, 90, 1.4, .24, f'{x+s*24},{600} B{x+s*20},{612},{x+s*24},{620},{x+s*14},{619}', 20) for s in (1, -1)]+[krul(g, x+s*15, 603, 6, -s, 90, 1.3, .26, uit=20) for s in (1, -1)]+[bloemblad(g, x, 634, 34, 10, a_, 5, 21) for a_ in (0, 26, -26)])
    beide(g, cx, lambda: g.samen(lambda: [krul(g, 164, 604, 8, 1, 90, 1.4, .26, uit=20), krul(g, 165, 628, 9, -1, 90, 1.4, .26, uit=20), steel(g, '176,602 B186,618,182,634,166,637', 1.8, 1.2, 20)]))
    for x in (170, 459): g.zuil(x, 792, 682, 14.5, 'korinthisch', 8, 12, 44, 0, 13); g.draai(x, 733, 14, 'r2+1 t4+4 r1.5+1', 8)
    beide(g, cx, lambda: g.vlak((195, 681, 201, 792), 8, 1)); g.vlak((289, 681, 340, 792), 8, 1); g.vlak((294, 681, 335, 792), 12, 1); g.kapiteel('ionisch', cx, 716, 690, 9.5, 14); g.draai(cx, 723, 11, 't6+3', 14); kop(g, cx, 738, 27, 13, 'golf'); g.vlak('297,752 332,752 326,792 303,792', 17, 1); beide(g, cx, lambda: [krul(g, 299, 757, 6.5, -1, 90, 1.3, .3, uit=17), krul(g, 308, 772, 6, 1, 90, 1.2, .3, uit=17)])
    g.vlak((166, 681, 463, 689), 6, 1)
    for v in ((201, 688, 289, 792), (340, 688, 428, 792)): glas_(g, m, v, 'blr')
    kop(g, cx, 434, 28, 14, 'krul'); tors(g, cx, 446, 66, 6); vleugel(g, 300, 452, 64, 34, -1, 5, 6); vleugel(g, 329, 452, 64, 34, 1, 5, 6)
    def staart():
        krul(g, 281, 488, 15, -1, 0, 1.8, .24, '304,522 B300,506,300,498,296,488', 5); steel(g, '300,526 B272,520,262,500,250,484 B232,466,196,474,194,506 B194,522,208,530,222,522', 5.5, 5, 3, 1.2); krul(g, 216, 508, 14, -1, 210, 1.3, .3, uit=4); takje(g, '296,520 B268,512,256,492,240,482 B222,476,206,486,204,504', 9, 17, 9, 1.6, 7); takje(g, '196,524 B184,532,170,526,158,514', 4, 14, 8, 1.6, 3); [bloemblad(g, 166, 524, 22, 11, a_, 6, 4) for a_ in (-52, -22, 6, 34)]; [bloemblad(g, 304-i*11, 529, 27-i, 13, -62+i*5, 7, 5) for i in range(8)]; [bloemblad(g, 312-i*6, 512, 20, 9, 200+i*16, 6, 12) for i in range(3)]
    beide(g, cx, lambda: g.samen(staart)); k.vlak(166, 526, 537, 14); m.muur((149, 412, 480, 792))
    # 4. Rond venster met banden tussen twee voluten, boven een omlijsting met een bladerkop.
    cx = 787; T = 'r4+1 o6+4 r1+3 r8+11 r3+3 o8+5 r4+1'; g.omlijst((678, 688, 896, 782), 'r9 r14+2 r3+1.5 o6+4 r8+1 r4+2', 4); g.lijst(cirkelboog(cx, 580, 58, 450, 90, stap=6), 'r3+4 r2+1 k7+6 r8 r3+2', 10, 1)
    def links():
        g.kroon(650, 683, 587, T, 12, links=2, rechts=2, diep=1); g.kroon(683, 716, 587, 'r4+1 o6+4', 12, links=0, rechts=0); g.vlak(box(650, 586, cx, 645).difference(Point(cx, 580).buffer(70)), 8, 1); g.vlak(Polygon([(640, 556), (680, 520), (741, 497), (cx, 510), (cx, 588), (650, 588)]).difference(Point(cx, 580).buffer(70)), 6, 1); g.vlak((650, 586, 678, 645), 12, 1); g.lijst([(716, 637), (684, 637), (684, 593), (716, 593)][::-1], 'r3+3 r1-1', 8); g.lijst([(716, 604), (697, 604), (697, 626), (716, 626)], 'r4+3 r3-1', 8)
        krul(g, 656, 593, 8, -1, 90, 1.4, .24, uit=12); [bloemblad(g, x, y, l, 9, a_, 5, 12) for x, y, l, a_ in ((676, 592, 18, 250), (676, 602, 22, 262), (677, 612, 26, 254), (677, 622, 28, 240), (677, 632, 26, 262), (670, 596, 14, 300))]; profielkop(g, 662, 613, 25, -1, 12, .55); krul(g, 638, 639, 6, 1, 180, 1.2, .3, '672,642 B660,634,650,646,638,645', 12)
        takje(g, '766,672 B745,674,730,662,722,664', 5, 17, 8, 1.4, 14); bloem(g, 734, 654, 9, 6, 14)
    beide(g, cx, links); voluutboog(g, cx, '625,553 B655,522,695,497,741,491', 'o6+6 r2+2 k9+6 r8+12 r2+2', 'o13+8 r4+2', 12, (741, 505), 28, 2)
    for y0, y1, h0, h1 in ((627, 684, 14, 17), (510, 532, 14, 16)): g.samen(lambda: [g.vlak(Polygon([(cx+s*h0-3.6*1, y0), (cx+s*h0+3.6, y0), (cx+s*h1+3.6, y1), (cx+s*h1-3.6, y1)]), 27, 1) for s in (-1.15, 0, 1.15)]+[g.vlak(Polygon([(cx-h0-3, y0+3), (cx+h0+3, y0+3), (cx+h1+3, y1-3), (cx-h1-3, y1-3)]), 24.5, 1)])
    kop(g, cx, 484, 40, 22, 'blad'); [bloemblad(g, cx+13*math.sin(math.radians(a_)), 462-6*math.cos(math.radians(a_)), 38-abs(a_)*.08, 9, a_, 5, 26) for a_ in range(-66, 67, 12)]; g.vlak(pad('762,460 B775,450,799,450,812,460 812,466 B799,456,775,456,762,466'), 45, -20); beide(g, cx, lambda: [krul(g, 747, 462, 8, -1, 0, 1.3, .3, uit=16), krul(g, 735, 471, 5, 1, 0, 1.2, .3, uit=16), bloemblad(g, 758, 456, 28, 14, -34, 6, 16)])
    k = Kader(g, cx, 20); m.gat.append(Point(cx, 580).buffer(58, quad_segs=16)); g.raam(Point(cx, 580).buffer(59, quad_segs=16), 2, 2, 4, -12); glas_(g, m, (678, 688, 896, 782), 'blr'); m.muur(Polygon([(640, 782), (640, 520), (700, 480), (760, 440), (cx, 425), (814, 440), (874, 480), (934, 520), (934, 782)]))
    # 5. Fronton met voluten en een pluim boven een schelp in de omlijsting; de voegen lopen schuin door.
    cx = 318.5; T = 'r1 t25+5 r1 r2+1 o9+7 r7+12 p5+3 r2+1 o6+5 r2+1'; k = Kader(g, cx, 8); kr = lambda h, u: k.kroon(h, 1002, T, u); kr(162.5, 8); k.kroon(148.5, 1002, 'r1 t25+5 r1 r2+1 o9+7 r7+12 p5+3 r2+1', 26)
    P = lambda x0, y0, r, x1=None: [(x0, 1100), (x0, y0), *cirkelboog(cx+1, 1013, r, 180+math.degrees(math.asin((y0-1013)/r)) if y0 > 1013 else 180-math.degrees(math.asin((1013-y0)/r)), math.degrees(math.asin((1013-y0)/r)), stap=8), (2*cx-x0, y0), (2*cx-x0, 1100)]
    o_, i_ = P(181, 1015, 33), P(192, 1024, 24); g.lijst(o_, 'r2+1 o6+4 r1+1 r4+2', 24); g.vlak(Polygon([*o_, *reversed(i_)]).buffer(0), 24, 1); g.vlak(Polygon([*i_, (cx+109.5, 1100), (cx+109.5, 1038), (209, 1038), (209, 1100)]).buffer(0).union(Point(cx+1, 1013).buffer(24)), 21, 1)
    g.vlak(Point(cx+1, 1013).buffer(25).intersection(box(0, 0, 999, 1029)), 33, 1); g.lijst(cirkelboog(cx+1, 1013, 24, 176, 4, stap=8), 'r9+2 o7+4 r2+1', 33); g.lijst(cirkelboog(cx, 1013, 20, 200, -20, stap=8), 'r3+4', 33); [bloemblad(g, cx+5*math.sin(math.radians(a_)), 1023-5*math.cos(math.radians(a_)), 24, 8, a_, 5, 33, 0) for a_ in range(-75, 76, 25)]; bol(g, cx, 1022, 7, 6, hoog=7, uit=34)
    beide(g, cx, lambda: [g.vlak((151, 1002, 170, 1100), 8, 1), g.kroon(151, 172, 1016, 'r2+1 o7+4 r5+1', 8, links=2, rechts=0, diep=1), g.kroon(151, 172, 1030, 't4+2', 8, links=2, rechts=0, diep=1)])
    s_ = lambda *v: [(x, y) if s > 0 else (2*cx-x, 2*cx-y) for x, y in v for s in (1, -1)]
    voegen(g, 1038, 'r14 r9+3', 21, s_((209.5, 201), (253.5, 246), (299, 292))); voegen(g, 1002, 'r1 t25+5 r1', 26, s_((195.5, 185.5), (242, 232.5)))
    voluutboog(g, cx, '150,950 B185,915,235,884,283,880', 'o7+6 r2+2 k9+6 r9+14 r2+2', 'o8+8 r3+2', 26, (283, 896), 27, 2.6)
    beide(g, cx, lambda: g.samen(lambda: [krul(g, 241, 935, 11, 1, 180, 1.5, .24, '262,948 B250,952,232,950,230,935', 26), krul(g, 214, 937, 8, -1, 0, 1.4, .26, uit=26), bloemblad(g, 204, 946, 14, 7, -76, 4, 26), *[bloemblad(g, x, y, 20, 9, a_, 5, 26) for x, y, a_ in ((248, 922, 60), (262, 930, 96), (254, 946, 74), (226, 926, -30), (270, 944, 60))], lint(g, '262,946 B280,926,290,940,308,924', 5, 30)]))
    g.vlak('287,870 B289,842,302,828,318.5,823 B335,828,348,842,350,870 334,905 303,905', 34, 1); g.lijst(pad('290,872 B292,846,304,832,318.5,827')[:-1]+pad('318.5,827 B333,832,345,846,347,872'), 'r3+3', 34); palmet(g, cx, 868, 46, 38, 9, 34, krullen=0); bol(g, cx, 866, 6, 8, hoog=8, uit=37); g.vlak((308, 884, 329, 905), 40, 1); g.vlak((309, 888, 328, 899), 42, 1); hangblad(g, cx, 903, 948, 38, 26, 7, 10); k.vlak(146, 947, 951, 22)
    glas_(g, m, (209, 1038, 428, 1100), 'blr'); m.gat += [box(60, y-.7, 577, y+.7) for y in (862, 942)]+[box(x-.7, y0, x+.7, y1) for x, y0, y1 in ((163, 862, 942), (474, 862, 942), (287, 824, 862), (350, 824, 862))]; m.muur((100, 824, 537, 1100), N); g.vlak((102, 826, 535, 1036), -1.5, 20, MORTEL)
    # 6. Bekroning met vazen en krullen op smalle consoles; links het zijaanzicht.
    cx = 788; T = 'r2+2 o5+4 r7+9 o3+2 r3+3'; k = Kader(g, cx, 4); op, a, b_, c = [(79, 1127), (79, 1053)], [(91, 1127), (91, 1042)], [(102, 1127), (102, 1075), (112, 1075), (112, 1031)], [(111, 1127), (111, 1084), (120, 1084), (120, 1023)]
    k.band(op, a, 0); k.band(a, b_, 2); k.rand(b_, 'o7+5 r2+1', 2); k.kroon(123, 990, 'r2+2 o5+4', 16); k.kroon(156, 983, 'r7+3 o3+2 r3+3', 42); k.kroon(147, 970, 'h9-16', 32, w=16); k.vlak(123, 989, 1021, 3)
    c6 = Console(g, 555, 1, [schijf(571, 1006, 16), '571,990 B583,990,592,1000,592,1014 B590,1040,576,1054,566,1072 B562,1080,562,1086,566,1090 556,1090 B556,1060,582,1030,584,1006', schijf(570, 1085, 8)], '556,990 571,990 584,1006 566,1064 558,1085 556,1085', lambda: (krul(g, 571, 1007, 13, -1, 0, 1.8, .16), krul(g, 570, 1085, 6.5, -1, 90, 1.3, .2), [bloemblad(g, 578, 1022+3*i, 18, 7, a_, 3, -2) for i, a_ in enumerate((262, 238, 214))]), 2)
    beide(g, cx, lambda: [g.kroon(645, 667, 990, 'r2+2 o5+4', 34, links=2, rechts=2, diep=1), c6.voor(645, 667, [(645, 649), (663, 667)], 2, (), (990, 1090, 648, 664)), hangblad(g, 656, 1090, 1114, 15, 4, 5, 6), g.vlak((642, 953, 667, 963), 34, 1), g.vlak((645, 942, 664, 954), 31, 1), g.kroon(645, 664, 942, 'r1+2 r3+3 h3-3 r3-1', 31, links=2, rechts=2, diep=1), g.vlak(Polygon([(647, 933), (650, 920), (659, 920), (662, 933)]), 28, -14), vaas(g, 654.5, 921, 874, 12, 21)]+[steel(g, v, 1.6, 1, 18) for v in ('647,907 640,911 B628,906,622,914,630,920 B638,928,634,930,626,926 B616,922,614,928,618,931', '662,907 669,911 B682,904,686,914,678,920 B672,930,680,932,688,926')])
    def krul6(): steel(g, '664,939 B700,942,712,924,728,908 B744,894,772,892,780,914', 2.6, 2.6, 20, 1.6); krul(g, 760, 922, 19, 1, 60, 1.6, .22, uit=18); bloem(g, 760, 922, 7, 5, 20); [bloemblad(g, 732, 916, l, 12, a_, 6, 18) for l, a_ in ((34, 234), (38, 208), (34, 180))]; bloem(g, 768, 954, 8, 5, 18); g.vlak('664,937 B700,940,712,924,728,908 B744,894,772,892,780,914 780,962 664,962', 14, 1)
    beide(g, cx, lambda: g.samen(krul6)); g.vlak((776, 892, 800, 962), 26, 1); g.kroon(776, 800, 892, 'r3+3 r2-1 h4-1 r3-2', 26, links=2, rechts=2, diep=1); vaas(g, cx, 881, 831, 22, 16, plat=1); kop(g, cx, 932, 34, 26, 'golf', baard=.3)
    glas_(g, m, (709, 1053, 867, 1127), 'blr'); m.muur((650, 860, 926, 1127)); i = len(b.d)
    g.vlak((536, 860, 555, 1127), 0, 24, WIT); g.kroon(555, 584, 990, 'r2+2 o5+4 r7+10 o3+2 r3+2', 2, links=0, rechts=2, diep=22); g.vlak('555,962 569,962 B574,968,586,970,600,970 555,970', 2, 22); g.vlak((555, 953, 569, 963), 2, 22); g.vlak((555, 942, 566, 954), 0, 20); g.vlak((555, 932, 571, 943), 1, 20); c6.opzij(20); g.vlak('555,1090 568,1092 B570,1104,562,1112,560,1114 555,1114', -2, 16); g.vlak('555,874 559,884 557,892 B568,896,570,904,562,916 558,920 565,932 555,932', -2, 18)
    # 7. Drievoudig venster met zwanenhalzen en een verhoogd midden met een slinger.
    cx = 560; k = Kader(g, cx, 8); L7 = [(265, 1432), (265, 1309), (83, 1309), (83, 1296)]; k.rand(L7, 'r1+1 r2+1.5 r17-1 r1+1 k8+6 r4+1.5'); w = [*k.lijn(*L7), (cx+251, 1432), (cx+251, 1324), (309, 1324), (309, 1432)]; g.vlak(Polygon(w).buffer(0), 8, 1, N, [(492, 1311, 628, 1326)]); g.vlak((491, 1310, 629, 1326), 4, 1)
    for x0, y0, x1, y1, n in ((277, 1283, 448, 1291, 12), (460, 1268, 660, 1276, 14), (672, 1283, 843, 1291, 12)): eierlijst(g, n, x0, x1, y1, y0, 12, 17, 3)
    for s in (0, 1):
        for i in range(10): bol(g, 270.5 if not s else 2*cx-270.5, 1300+14*i, 3.4, 5.4, hoog=5, uit=14)
    k.kroon(112, 1264, 'r42+0', 16); k.kroon(112, 1222, 'r1+2 r9 r1+1 h3+4 r9+16 r2+2 o8+11 r5+4', 16); g.tanden(446, 674, 1212.5, 1222, 20, 18, 6, .72)
    def hals():
        p = pad('268,1280 B300,1280,318,1268,335,1254 B350,1240,362,1234,374,1234'); g.lijst(p, 'r1+8 r6 r1+2 o9+9 r3+3', 14, 0, N, 15); g.vlak([*p, *pad('370,1234 368,1242 B375,1250,380,1258,374,1266 B372,1276,392,1278,400,1260 B408,1243,428,1242,436,1251 448,1251'), (448, 1280)], 12, 1); krul(g, 367, 1259, 7, -1, 0, 1.3, .24, '370,1240 B380,1250,378,1262,374,1259', 11); krul(g, 422, 1261, 10, 1, 0, 1.4, .22, '376,1270 B386,1276,398,1268,404,1254 B414,1242,434,1244,432,1261', 11)
    beide(g, cx, hals); slinger(g, 460, 1230, 660, 1230, 22, 11, 16); vrucht(g, cx, 1251, 11, 20); beide(g, cx, lambda: [strik(g, 459, 1231, 16, 12, 3, 16)]+[lint(g, v, 4, 16) for v in ('460,1232 B455,1244,462,1250,457,1258', '461,1232 B470,1246,480,1244,488,1256 B496,1262,502,1252,512,1258')])
    beide(g, cx, lambda: [g.vlak((450, 1324, 492, 1432), 6, 1), g.omlijst((454, 1340, 488, 1432), 'r3+2', 6), g.vlak(Polygon([(454, 1326), *cirkelboog(471, 1326, 17, 180, 360), (488, 1326)]), 8, 1), *[bloemblad(g, 471, 1328, 14, 5, a_, 3, 8, 0) for a_ in range(100, 261, 26)], strik(g, 471, 1347, 26, 10, 3, 6), steel(g, '471,1347 471,1428', 1.2, 1.2, 6), bloem(g, 471, 1373, 12, 6, 7), bloem(g, 471, 1412, 12, 6, 7), *[bloemblad(g, 471+s*3, y, 13, 6, 180-s*50, 3, 6) for s in (1, -1) for y in (1376, 1392, 1416)]])
    for v in ((309, 1324, 450, 1432), (492, 1324, 628, 1432), (670, 1324, 811, 1432)): glas_(g, m, v, 'blr')
    m.muur(Polygon([(262, 1432), (262, 1280), (300, 1262), (374, 1216), (440, 1216), (440, 1190), (680, 1190), (680, 1216), (746, 1216), (820, 1262), (858, 1280), (858, 1432)]))
