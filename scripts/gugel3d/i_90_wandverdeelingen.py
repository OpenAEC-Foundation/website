"""Gugel, plaat II.35: wandverdeelingen. Tien binnenordonnanties van feestzalen, voorzalen en vestibulen, met bogen tussen zuilen, gaanderijen en steekkappen."""
import numpy as np
from i_82_wandverdeelingen import *

B_90 = '124L'


# ---- Delen die op deze plaat telkens terugkomen ----
def ringen_90(g, c, y, R, mat=WIT, lim=None, tot=None, U=0):
    """Een archivolt in stappen: R = [(buitenstraal, binnenstraal, uitsprong[, materiaal]), ...]; hij loopt recht door tot `tot` en wordt op `lim` afgesneden."""
    vlak = lambda k: Polygon([(c-k, tot or y), (c-k, y), *cirkelboog(c, y, k, 180, 0, None, 20)[1:-1], (c+k, y), (c+k, tot or y)])
    for r, s, h, *m in R:
        d = vlak(r).difference(vlak(s))
        for e in delen(d if lim is None else d.intersection(lim)): e.area > .3 and V_80(g, e, U+h, .3-U, m[0] if m else mat)


def gewelf_90(g, q, y0, y1, D, mat=WIT, naam=None, vak=None, cel=.7, van=.8, hoog=.9):
    """Een stuk gewelf tussen de steekkappen: het rijst recht op bij y1 en buigt tot y0 over een kwart ovaal naar voren. Met `naam` liggen de lijnen van de plaat erop als stucwerk."""
    for i, p in enumerate(delen(q)):
        x0, a, x1, b = p.bounds; K = Klei((x0-cel, a-cel, x1+cel, b+cel), cel); t = np.clip((y1-K.Y)/(y1-y0), 0, 1); h = van+D*(1-np.sqrt(1-t*t))
        if naam: v = (max(x0, vak[0]), max(a, vak[1]), min(x1, vak[2]), min(b, vak[3])); m = K.masker(unary_union(lijnwerk(g.k, f'{naam}{i}', v, .5, .5, 0., .06, .1)).intersection(p.buffer(-2))); h = h+hoog*np.clip(m/.6, 0, 1)
        K.op(np.where(K.masker(p) > 0, h, 0)); K.klaar(g, 0, mat, .3)


def cassette_90(g, c, b, t, y0, y1, D, mat=WIT, gat=2, kleur=None, U0=4):
    """Een diep vak in de zoldering, van voren op de doorsnede: getrapte kanten en in het midden een hanger."""
    h = y1-y0; V_80(g, [(c-b, y1+1), (c-b, y1-h*.12), (c-b*.8, y1-h*.34), (c-t-(b-t)*.3, y1-h*.5), (c-t, y0), (c-gat, y0), (c-gat, y0+h*.5), (c+gat, y0+h*.5), (c+gat, y0), (c+t, y0), (c+t+(b-t)*.3, y1-h*.5), (c+b*.8, y1-h*.34), (c+b, y1-h*.12), (c+b, y1+1)], D, -U0, mat)
    if kleur is not None: V_80(g, (c-b*.72, y1-h*.32, c+b*.72, y1-h*.06), D+.7, 0, kleur); n = max(5, round(b/2)); g.samen(lambda: [bol(g, c+b*.7*(2*(i+.5)/n-1), y1-h*.19, h*.07, h*.07, hoog=.8, uit=D+.6, mat=GL) for i in range(n)]); [V_80(g, sorted_81(c+s*(gat+.6), c+s*(t-.4), y0+h*.12, y0+h*.44), D+.6, 0, kleur) for s in (-1, 1)]


def noppen_90(g, x0, x1, y0, y1, n, U=0, grond=RD, mat=GL, hoog=.8):
    """Een band met een rij noppen."""
    V_80(g, (x0, y0, x1, y1), U, .3-U if U > 0 else 1, grond); p = (x1-x0)/n; r = min(p*.36, (y1-y0)*.34); g.samen(lambda: [bol(g, x0+p*(i+.5), (y0+y1)/2, r, r, hoog=hoog, uit=U-.1, mat=mat) for i in range(n)])


def doorzicht_90(g, v, D=30, mat=GL, dik=10, wang=WIT):
    """De ruimte achter een opening: wangen, een zoldering en een vlakke achterwand."""
    x0, y0, x1, y1 = v; V_80(g, (x0-2, y0-2, x1+2, y1), -D, D+2, mat); [V_80(g, w, 1-dik, D, wang) for w in ((x0-2, y0-2, x0, y1), (x1, y0-2, x1+2, y1), (x0, y0-2, x1, y0))]


def blokband_90(g, X, y0, y1, U, L, mat=WIT, blokken=(), V=4, Lm=None):
    """Een lijst die om de blokken boven de zuilen verkropt."""
    lijst_80(g, X[0], X[1], y0, y1, L, U, mat, 0); [lijst_80(g, a, b, y0, y1, L, U+V, Lm or mat, 1) for a, b in blokken]


def lijn_90(h, uit=2):
    """Een gewone profilering over de hoogte h."""
    return f'r{h*.16:.2f}+{uit*.25:.2f} r{h*.18:.2f}-{uit*.05:.2f} o{h*.36:.2f}+{uit*.5:.2f} r{h*.2:.2f}+{uit*.25:.2f} r{h*.1:.2f}-{uit*.1:.2f}'


def veld_90(g, v, U=0, mat=WIT, veld=GN, L='r.8+.9 r.8-.5'): vak_80(g, v, U, L, mat, veld=veld, diep=.3-U if U > .3 else 1)


def rank_90(g, naam, vak, U, grond=None, mat=GL, wit=1, binnen=None, om=None, top=1.2, cel=.45, niveau=None):
    """Ornament naar de plaat op een gekleurd veld."""
    v = g.vorm(vak if binnen is None else binnen)
    if grond is not None: w = v if om is None else affinity.scale(v, -1, 1, origin=(om, 0)); [V_80(g, d, U, .3-U if U > .3 else 1, grond) for d in delen(w)]
    snij_80(g, naam, vak, U-.05, top, wit, mat, v.buffer(-.3), om=om, cel=cel, niveau=niveau)


def figuur_90(g, x, top, voet, U, armen=0):
    """Een staand beeld; met `armen` draagt het de lijst boven zich."""
    beeldje_80(g, x, top, voet, U, MARMER); h = voet-top
    if armen: g.samen(lambda: [steel(g, vloei([(x+s*h*.075, top+h*.19), (x+s*h*.17, top+h*.12), (x+s*h*.13, top+h*.02), (x+s*h*.05, top-h*.05)], 5), h*.034, h*.026, U+2, 1.2, MARMER) for s in (-1, 1)])


def doek_90(g, naam, c, delen_, vak, lim, U=-7, mat=DOEK, hoog=4):
    """Gordijnen in een boog: elk deel is een omtrek ten opzichte van de hartlijn, de plooien komen van de plaat."""
    for i, d in enumerate(delen_):
        q = Polygon([(c+x, y) for x, y in d]).buffer(0).intersection(lim)
        for j, p in enumerate(delen(q)): p.area > 4 and gordijn_80(g, tuple(round(v, 1) for v in p.buffer(.8).bounds), p, U, hoog, mat)


def spiegelbeeld_90(P): return [(-x, y) for x, y in P][::-1]


# ---- De figuren ----
def fig_1(g):
    A, B, F = 55.6, 235.6, 516; C = (45.2, 145.4, 245.6); Z = (95.2, 195.6); lim = box(A, 0, B, 900); deuren = ((A, 416, 67, F), (122, 416, 167.6, F), (222, 416, B, F)); wand_82(g, (A, 224, B, F), WIT, deuren); vloer_80(g, 50, 241, F, 28, GR_, diep=34); [doorzicht_90(g, v, 32) for v in deuren]
    [cassette_90(g, c, 21, 9, 198.6, 208.6, 20, WIT, 1.8, RD) for c in (94, 145, 196)]; V_80(g, (62, 208, 228, 212.6), 21, 0, WIT); lijst_80(g, A, B, 212, 227, 'r2+13 r1.4+.6 o3+2 r2+1 r5+1 r1.4+.6', 0, GL); g.tanden(A, B, 218, 221.4, 28, 19.4, 2, .55, WIT)
    # de gewelfvlakken tussen de steekkappen, met de schilderingen als stucwerk
    kap = unary_union([Point(c, 281).buffer(48, quad_segs=24) for c in C]); gewelf_90(g, box(A, 226.6, B, 281).difference(kap), 226, 282, 13, GL, 'zwik1', (A, 228, B, 272))
    for i, c in enumerate(C):
        ringen_90(g, c, 281, [(48, 44.6, 2.6), (44.6, 41, 1.6, GL), (41, 37.6, 2.4), (37.6, 36, 1.2, GL)], WIT, lim, 301); q = Polygon([(c-36, 300.6), (c-36, 281), *cirkelboog(c, 281, 36, 180, 0, None, 20), (c+36, 300.6)]).intersection(lim); v = q.bounds; prent_81(g, f'lunet1{i}', (v[0]+.4, v[1]+.4, v[2]-.4, 300), .4, q)
    for x in Z: V_80(g, (x-6.6, 286, x+6.6, 301), 5, 0, RD); lijst_80(g, x-7.6, x+7.6, 281, 286.6, lijn_90(5.6, 2.4), 4, WIT, 1); V_80(g, (x-3.6, 291, x+3.6, 298), 6, 0, GL); V_80(g, (x-2.6, 272.6, x+2.6, 281.4), 4, 0, WIT)
    K = [(x-7, x+7) for x in Z]; blokband_90(g, (A, B), 300.6, 306.6, 0, lijn_90(6, 2.4), WIT, K); V_80(g, (A, 306, B, 312), .6, 0, WIT); [V_80(g, (x-7, 306, x+7, 312), 4.6, 0, WIT) for x in Z]; blokband_90(g, (A, B), 311.4, 320.6, 0, 'r1.6+.6 r1.4-.2 r1.4+.8 o3+2 r1.8+.8', WIT, K)
    rank_90(g, 'blad1', (A, 320.6, B, 330.4), .8, BL, GL, 0, niveau=.64); [(V_80(g, (x-7, 320, x+7, 331), 5, 0, WIT), veld_90(g, (x-5, 322, x+5, 329), 5, WIT, RD)) for x in Z]; blokband_90(g, (A, B), 330, 341, 0, 'r3+.6 r1+.5 r3+.1 r2+.6 r2+.6', WIT, K)
    for x in Z:
        g.zuil(x, 477.4, 341, 6.8, 'korinthisch', 8, 0, kap=17, voet=12, rt=6, mat=RD); g.draai(x, 438, 6.6, 't1.6+.8 r.8-.4', 8, mat=GL); g.draai(x, 469, 6.8, 't1.4+.7', 8, mat=GL); g.samen(lambda: [bloemblad(g, x+d, y, 10, 4, d*4, 1.2, 14-abs(d)*.6, 1, GL) for y in (451, 464) for d in (-4, 0, 4)])
        lijst_80(g, x-13, x+13, 477, 486, lijn_90(9, 2.6), 14, WIT, 1); V_80(g, (x-13, 485.6, x+13, 510), 14, 0, WIT); veld_90(g, (x-5.4, 489, x+5.4, 503), 14, WIT, GL); V_80(g, (x-14.6, 508.6, x+14.6, F), 16, 0, GR_); [V_80(g, sorted_81(x+s*13, x+s*17, 484, F), 4, 0, WIT) for s in (-1, 1)]
        for s in (-1, 1): g.knop(x+s*16, 347.6, 6.6, 'r1.2+1.6 k2+.8 r.8-1 k1.8+1', 0, GL); V_80(g, sorted_81(x+s*7.6, x+s*13, 408, 480), 1.8, 0, WIT); V_80(g, sorted_81(x+s*13.6, x+s*17, 412, 480), 1, 0, GN); g.samen(lambda: [bloemblad(g, x+s*15.3, 418+7*i, 7, 3, s*20*(-1)**i, .8, 1, 1, GL) for i in range(9)])
    for i, c in enumerate(C):
        ringen_90(g, c, 386, [(44, 41, 2.6), (41, 38, 1.6, GL), (38, 35.4, 2.2)], WIT, lim); q = Polygon([(c-35.4, 386), *cirkelboog(c, 386, 35.4, 180, 0, None, 20), (c+35.4, 386)]).buffer(0).intersection(lim); v = q.bounds; V_80(g, q, .4, 0, RD); relief_82(g, f'boog1{i}', (v[0]+.6, v[1]+.6, v[2]-.6, v[3]-.6), .4, 3, MARMER, .4, q.buffer(-.8)); A < c < B and g.consool(c-3.8, c+3.8, 340.6, 352, 5, 2.6, 0, GL)
        a, b = max(A, c-41.6), min(B, c+41.6); lijst_80(g, a, b, 385.6, 392, lijn_90(6.4, 2), 0, WIT); V_80(g, (a, 391.6, b, 396.4), .6, 0, WIT); lijst_80(g, a, b, 396, 402, lijn_90(6, 1.6), 0, GL); V_80(g, (a, 402, b, 410), .5, 0, GN); snij_80(g, f'loof1{i}', (a+.4, 402, b-.4, 409.4), .4, 1, 0, GL, cel=.4); lijst_80(g, a, b, 409.6, 416, 'r1.6+1 r1.4-.4 o2+1.4 r1.4+.4', 0, WIT)
        for s in (-1, 1): x0, x1 = sorted((c+s*22.6, c+s*31)); x0 >= A-1 and x1 <= B+1 and [V_80(g, sorted_81(c+s*p, c+s*r, 414, F), h, 0, m) for p, r, h, m in ((22.4, 25, 2, WIT), (25, 28.4, 1.2, GL), (28.4, 31.4, 2.4, WIT))]


def fig_2(g):
    A, B, F, c = 248.6, 852, 516, 550; C = (358, 550, 742); poort_ = boogweg_80(c, 25, 425, 510); X = [(293, 324.4), (328, 388.4), (392.6, 421.6)]; R = [*X, *[(2*c-b, 2*c-a) for a, b in X]]; P = [(278.6, 9.6), (435.6, 9.6), (471, 9.2), (629, 9.2), (664.4, 9.6), (821.4, 9.6)]; lim = box(A, 0, B, 900)
    wand_82(g, (A, 186, B, F), MARMER, [g.vorm(poort_), *[(a, 326.6, b, 446) for a, b in R]]); vloer_80(g, 240, 860, F, 34, GR_)
    # de zoldering: een holle kooflijst en diepe vakken met een hanger
    zolder_80(g, A, B, [(0, 193), (1.4, 192), (1.8, 188), (4, 183.6), (8, 180.6), (8, 178.4), (10, 177.4), (10, 168.6), (12, 167)], 34, (), 0, 0, WIT); noppen_90(g, A, B, 169.4, 176.6, 76, 10.6, BL)
    for m in C: V_80(g, (m-71, 164, m+71, 168), 33, -8, WIT); noppen_90(g, m-70, m+70, 157, 164.4, 18, 34, RD); V_80(g, (m-70, 156, m+70, 165), 33.4, -8, WIT); [cassette_90(g, m+s*31, 27, 14, 142.6, 157, 33, WIT, 3.4, BL, 8) for s in (-1, 1)]
    for a, b in ((A, 271), (443, 467.6), (632.4, 657), (829, B)): V_80(g, (a, 157, b, 168), 33, -8, WIT); veld_90(g, (a+3, 159, b-3, 166), 33, WIT, RD)
    lijst_80(g, A, B, 192, 203, 'r1.6+.8 r2-.2 r1.4+.6 o3+2 r1.6+.4', 0, WIT)
    # de bogen; het bladwerk staat op de plaat alleen links en is naar rechts gespiegeld
    bogen = unary_union([Point(m, 289).buffer(88.6, quad_segs=30) for m in C]); zw = box(A, 202.6, B, 290).difference(bogen)
    for i, d in enumerate(sorted([d for d in delen(zw) if d.area > 60 and d.centroid.x < c], key=lambda d: d.bounds[0])):
        v = tuple(round(t, 1) for t in d.bounds); [rank_90(g, f'zwik2{i}', v, .5, GN, GL, 1, d, om, 1.8, .55) for om in (None, c)]
    for m in C: ringen_90(g, m, 289, [(88, 83.6, 4), (83.6, 80, 2.4), (80, 76, 3.4), (76, 72.6, 2), (72.6, 68.6, 3), (68.6, 63.4, 1.4)], MARMER, lim, 297); lijst_80(g, m-63.4, m+63.4, 289, 296.6, lijn_90(7, 1.6), 0, MARMER)
    hol_ = lambda m: Polygon([(m-63, 289.4), *cirkelboog(m, 289, 62.8, 180, 0, None, 24)[1:-1], (m+63, 289.4)])
    [rank_90(g, 'veld2a', (296, 226.6, 420.6, 289), .5, RD, GL, 1, hol_(358), om, 2.4, .6) for om in (None, c)]; V_80(g, hol_(c), .5, 0, RD); relief_82(g, 'veld2b', (488, 227, 612.4, 289), .5, 4, MARMER, .5, hol_(c).buffer(-1))
    for m in C: V_80(g, (m-19, 192.6, m+19, 200), 4.6, 0, MARMER); V_80(g, (m-7, 192, m+7, 206), 6, 0, MARMER); g.consool(m-6, m+6, 199, 222, 8, 3.6, 0, MARMER); borstbeeld_81(g, m, 206, 4.6, 6, 7.4, GL); [krul(g, m+s*14, 197, 4, s, 90, 1.5, .34, uit=4.6, mat=GL) for s in (-1, 1)]
    K = [(269, 289), (426, 480.4), (619.6, 674), (811, 831)]; blokband_90(g, (A, B), 296.6, 309.6, 0, 'r2+.8 r3-.2 r1.4+.6 o4+2.4 r2.4+.6', GR_, K, 5, GR_); V_80(g, (A, 309, B, 320), .8, 0, MARMER); [V_80(g, (a, 309, b, 320), 5.8, 0, MARMER) for a, b in K]; blokband_90(g, (A, B), 319, 325, 0, lijn_90(6, 1.4), MARMER, K, 5)
    for x, w in P: pil_82(g, x-w, x+w, 325, 450, 5, 25, 3, 5, MARMER); V_80(g, (x-w, 457.6, x+w, 504), 6, 0, MARMER); veld_90(g, (x-w+3, 461, x+w-3, 498.6), 6, MARMER, RD); lijst_80(g, x-w-.4, x+w+.4, 502.6, 510, 'r4+2.6 r1.4-.6 o2-1.4', 6, GR_, 1)
    for a, b in ((A, 496.4), (603.6, B)): blokband_90(g, (a, b), 449, 458.6, 0, 'r1.6+.8 r2.4-.2 r1.4+.8 o2.6+1.4 r1.6+.6', GR_, [k for k in K if a < k[0] < b], 6)
    for a, b in ((445.6, 461.4), (480.8, 496), (604, 619.2), (638.6, 654.4)): lijst_80(g, a, b, 346, 350, lijn_90(4, 1.2), 0, GR_); V_80(g, (a+1, 353, b-1, 446), .8, 0, GL)
    [spiegel_82(g, (a, 326.6, b, 446), 0, MARMER, GN if b-a < 40 else RD, 'r1.6+1.2 r1.4-.4 o2+.6 r1.2-1.4 r.8-.6') for a, b in R]
    for a, b, V in [(*X[0], (308.6,)), (*X[1], (343, 358.2, 373.4)), (*X[2], (407,)), *[(2*c-b, 2*c-a, tuple(2*c-v for v in w[::-1])) for (a, b), w in zip(X, ((308.6,), (343, 358.2, 373.4), (407,)))]]: steen_82(g, a, b, (459.4, 482, 505), (V,), 0, ZW_, .9)
    for a, b in ((A, 264.4), (835.6, B)): V_80(g, (a, 354, b, 446), .8, 0, GL); rank_90(g, 'rand2', (250.4, 359, 260, 441), 1.4, RD, GL, 1, None, None if a < 300 else c, 1, .4); steen_82(g, a, b, (459.4, 482, 505), ((),), 0, GL, .9)
    for a, b in ((A, 497), (603, B)): V_80(g, (a, 504.6, b, 510.4), 1.4, 0, GR_)
    V_80(g, (A, 510, 522, F), 9, 0, GR_); V_80(g, (578, 510, B, F), 9, 0, GR_); V_80(g, (521.8, 510, 578.2, F), 3, 12, GR_)
    # de deur met een gebroken fronton
    [V_80(g, [(c+s*57, 351), (c+s*57, 347.6), (c+s*7, 327.4), (c+s*7, 333), (c+s*46, 349), (c+s*46, 351)], 9.4-.4*(s > 0), 0, MARMER) for s in (-1, 1)]; [V_80(g, [(c+s*53, 351), (c+s*7, 332.4), (c+s*7, 336.4), (c+s*41, 351)], 6, 0, GL) for s in (-1, 1)]; V_80(g, [(c-40, 351), (c-7, 336.4), (c+7, 336.4), (c+40, 351)], 3, 0, RD); schelp_90(g, c, 350, 9, 3); borstbeeld_81(g, c, 336, 6, 7.4, 4, MARMER)
    lijst_80(g, c-53, c+53, 350.6, 361, 'r1.6+.6 r2.4+.4 o3+2 r2+1 r1.4+.4', 5, GR_, 1); rank_90(g, 'fries2', (501, 361, 599, 376), 5, GN, GL, 1); lijst_80(g, c-49, c+49, 375.6, 382.4, lijn_90(6.8, 1.8), 4, MARMER, 1)
    for s in (-1, 1): a, b = sorted((c+s*34.6, c+s*48.4)); V_80(g, (a, 381.6, b, 510), 2.6, 0, MARMER); bladkap(g, a+.6, b-.6, 400, 382, 4.4, MARMER); V_80(g, (a+1, 399.6, b-1, 495.4), 4.4, 0, GL); V_80(g, (a, 494.6, b, 501), 5.4, 0, GR_); V_80(g, (a, 500.6, b, 510.4), 6, 0, MARMER); a, b = sorted((c+s*49, c+s*53.4)); V_80(g, (a, 382, b, 510.4), 1, 0, MARMER); lijst_80(g, a, b, 425, 437, lijn_90(12, 1.6), 1, GR_)
    ringen_90(g, c, 425, [(34.4, 31, 3.6), (31, 28, 2.4, GL), (28, 25, 1.6)], MARMER, None, 510); lijst_80(g, c-34.6, c-25, 424, 431, lijn_90(7, 1.4), 2.6, GR_); lijst_80(g, c+25, c+34.6, 424, 431, lijn_90(7, 1.4), 2.6, GR_); waaier_82(g, c, 425, 25, -6, HOUT, 2, 0, ((), ())); V_80(g, (c-25, 424, c+25, 435), -5, 7, HOUT); lijst_80(g, c-25, c+25, 425, 431, lijn_90(6, 1.6), -5, HOUT)
    D = [(c+s*12.6-9.6, a, c+s*12.6+9.6, a+21.6) for a in (437, 461.6, 486.2) for s in (-1, 1)]; deur_80(g, (c-25, 434.6, c+25, 510), D, -6, 'r1.4+1 r1.2-.4 o2-1.4 r1+.4 r.6-.4', HOUT, vleugels=2, naad=1); [g.knop((d[0]+d[2])/2, (d[1]+d[3])/2, 3.6, 'r.8+1 k2.4+1.4', -6.8, GL) for d in D]


def schelp_90(g, c, y, r, U, mat=GL):
    """Een schelp als vulling van een klein fronton."""
    g.samen(lambda: [bloemblad(g, c, y, r*1.5-abs(k)*.8, r*.42, k*22, 1.4, U, 1, mat) for k in (-3, -2, -1, 0, 1, 2, 3)])


def fig_3(g):
    A, B, F = 861.6, 1041.6, 516; C = (863, 951.4, 1039.8); Z = (907.2, 995.6); lim = box(A, 0, B, 900); ell = lambda c: Polygon([(c-38, 296), *[(c-38*math.cos(t), 288-83*math.sin(t)) for t in (math.pi*i/28 for i in range(29))], (c+38, 296)]); boog_ = lambda c: Polygon([(c-35, 298), (c-35, 269), *cirkelboog(c, 269, 35, 180, 0, None, 20)[1:-1], (c+35, 269), (c+35, 298)])
    raam = [box(c-17, 251.6, c+17, 274.6).intersection(lim).bounds for c in C]; deuren = [(934, 443.6, 968.8, F)]; wand_82(g, (A, 206, B, F), WIT, [*raam, *deuren]); vloer_80(g, 856, 1047, F, 28, GR_, diep=34); [doorzicht_90(g, v, 32) for v in deuren]
    V_80(g, (A, 189.6, B, 195.6), 22, 0, WIT); noppen_90(g, A, B, 190.4, 195, 36, 22.6, BL); V_80(g, (A, 195, B, 206), 20, 0, WIT); rank_90(g, 'loof3', (A+.4, 197, B-.4, 204.4), 20.6, RD, GL, 0); lijst_80(g, A, B, 203.6, 209, lijn_90(5.4, 2.4), 18, GL)
    q = box(A, 208, B, 292).difference(unary_union([ell(c) for c in C])); gewelf_90(g, q, 206, 292, 17, GL, 'zwik3', (A, 213, B, 270))
    for i, c in enumerate(C):
        gewelf_90(g, ell(c).difference(boog_(c)).intersection(lim).intersection(box(A, 209, B, 262)), 204, 262, 11, WIT, f'kap3{i}', (A, 214, B, 233)); ringen_90(g, c, 269, [(37, 33, 2.4, GL)], GL, lim, 297.6); v = raam[i]; V_80(g, v, -6, 7, GLAS); h = box(c-21, 247.6, c+21, 279).difference(box(c-17, 251.6, c+17, 274.6)).intersection(lim); [V_80(g, d, 2, 0, WIT) for d in delen(h)]
        a, b = max(A, c-23), min(B, c+23); lijst_80(g, a, b, 243.6, 248.4, lijn_90(4.8, 2.4), 1.6, GL); lijst_80(g, a, b, 276, 281.6, lijn_90(5.6, 2), 1.4, GL); m = box(c-.7, 251.6, c+.7, 274.6).intersection(lim); V_80(g, m, -5, 6.4, WIT)
        if A < c < B: g.samen(lambda: [bloemblad(g, c, 243.6, 9-abs(k)*1.4, 3.4, 30*k, 1.2, 1.4, 1, GL) for k in (-2, -1, 0, 1, 2)])
        for s in (-1, 1): A < c+s*24 < B and (krul(g, c+s*24.4, 256, 3, -s, 90, 1.5, .36, uit=0, mat=GL), krul(g, c+s*25, 273, 3.6, s, -90, 1.5, .36, uit=0, mat=GL), steel(g, vloei([(c+s*26, 258), (c+s*23.6, 264), (c+s*27.4, 270)], 4), 1.4, 1.2, 0, 1.4, GL))
    for x in Z: V_80(g, (x-7, 292, x+7, 298.4), 3, 0, WIT); V_80(g, (x-4.4, 275.6, x+4.4, 288), 3, 0, WIT)
    K = [(x-8.6, x+8.6) for x in Z]; blokband_90(g, (A, B), 297.6, 304.6, 1.6, lijn_90(7, 2.4), WIT, K); V_80(g, (A, 304, B, 310), 1.6, 0, GL); g.tanden(A, B, 304.6, 309.4, 16, 3.6, 1, .6, WIT); [(V_80(g, (a, 304, b, 310), 5.6, 0, GL), g.tanden(a, b, 304.6, 309.4, 2, 7.6, 5, .6, WIT)) for a, b in K]; blokband_90(g, (A, B), 309.4, 314.4, 0, lijn_90(5, 1.6), WIT, K); V_80(g, (A, 314, B, 326.6), .6, 0, RD); [V_80(g, (a, 314, b, 326.6), 4.6, 0, WIT) for a, b in K]; blokband_90(g, (A, B), 326, 338.4, 0, 'r3.4+.6 r1+.5 r3.4+.1 r1+.5 r1.8+.8', WIT, K)
    for x in Z: g.zuil(x, 508, 338, 8.2, 'korinthisch', 9, 0, kap=22, voet=12, rt=7.4, mat=RD); V_80(g, (x-11, 507.6, x+11, F), 20, 0, GR_); [V_80(g, sorted_81(x+s*8.6, x+s*11, 378, F), 1.6, 0, WIT) for s in (-1, 1)]
    for i, c in enumerate(C):
        v = box(c-30.6, 342.6, c+30.6, 374).intersection(lim); V_80(g, v, 1, 0, WIT); [V_80(g, d, h, 0, m) for h, m, d in ((2, GL, v.difference(box(c-27.4, 345.8, c+27.4, 370.8))), (1.4, BL, box(c-27.4, 345.8, c+27.4, 370.8).intersection(lim)))]; w = box(c-25.6, 348, c+25.6, 368.6).intersection(lim).bounds; snij_80(g, f'blad3{i}', w, 1.3, 1.4, 0, GL, niveau=.64, cel=.45)
        a, b = max(A, c-35.4), min(B, c+35.4); lijst_80(g, a, b, 377.6, 390.6, 'r1.6+.6 r2.4+.4 r1.4-.2 r1.6+.8 r2+.2 o2.4+1.4 r1.6+.4', 0, WIT); d = box(a, 390, b, 428).difference(Point(c, 428).buffer(38, quad_segs=24)); [e.area > 20 and rank_90(g, f'zwik3{i}{j}', tuple(round(t, 1) for t in e.bounds), .4, BL, GL, 0, e, None, 1, .4) for j, e in enumerate(sorted(delen(d), key=lambda e: e.bounds[0]))]
        ringen_90(g, c, 428, [(38, 35.4, 2.6), (35.4, 32.6, 1.6, GL)], WIT, lim); V_80(g, Polygon([(c-32.6, 428), *cirkelboog(c, 428, 32.6, 180, 0, None, 20)[1:-1], (c+32.6, 428)]).intersection(lim), .5, 0, GN); lijst_80(g, a, b, 427.4, 433, lijn_90(5.6, 2), 0, WIT); V_80(g, (a, 432.6, b, 436.6), .8, 0, WIT)
        for y0, y1, h in ((498.6, 507.6, 1.4), (507, F, 2.4)): [V_80(g, d, h, 0, GR_) for d in delen(box(a, y0, b, y1).difference(box(926, 0, 976.6, 900)))]
    V_80(g, Polygon([(926.6, 437), (976, 437), (976, 446), (973, 446), (973, F), (968.8, F), (968.8, 443.6), (934, 443.6), (934, F), (929.8, F), (929.8, 446), (926.6, 446)]), 2, 0, WIT); g.omlijst(deuren[0], 'r1+.7 r1-.3', 2, 0, GL); lijst_80(g, 926.6, 976, 435.6, 441, lijn_90(5.4, 2.4), 2, WIT, 1)


def fig_4(g):
    A, B, F = 73, 343, 1123; C = (73.4, 208.2, 343); Z = (141, 275.4); lim = box(A, 0, B, 2000); gat = [g.vorm(boogweg_80(c, 48, 975, F)).intersection(lim) for c in C]; wand_82(g, (A, 660, B, F), WIT, gat); vloer_80(g, 66, 350, F, 32, GR_, diep=46)
    V_80(g, (A, 900, B, F), -42, 44, BL); lijst_80(g, A, B, 1096, F, 'r16+3 r2-.6 o4-1.8', -42, GR_); [V_80(g, q, -9, 42, WIT) for x in Z for q in ((x-22, 960, x-19.4, F), (x+19.4, 960, x+22, F))]
    # kroonlijst, een fries met koppen en het fronton boven de middentravee
    lijst_80(g, A, B, 624.6, 637, 'r1.6+.6 r2.4+.4 o3+2.4 r2+1.2 r1.6+.8 r1.4+.4', 6, WIT); V_80(g, (A, 636.4, B, 657), 3, 0, BL); rank_90(g, 'fries4', (A+.4, 637, B-.4, 656), 3, None, GL, 1, None, None, 2.2, .5); lijst_80(g, A, B, 656.4, 666, 'r1.4+.6 r2-.2 r1.4+.6 o3+1.8 r1.6+.4', 0, WIT); lijst_80(g, A, B, 669, 673.6, lijn_90(4.6, 1.4), 0, WIT)
    top_, voet_ = 673, 706; schuin = lambda d, u, m, w: [V_80(g, Polygon([(208.6+s*(88-d*2.6), voet_), (208.6+s*(88-d*2.6), voet_-3), (208.6, top_+d-1), (208.6, top_+d+w), (208.6+s*(88-d*2.6-w*2.7), voet_)]).buffer(0), u-.3*(s > 0), 0, m) for s in (-1, 1)]; schuin(0, 9, WIT, 3); schuin(3, 7, RD, 5); schuin(8, 5, WIT, 2.4); schuin(10.4, 3.6, GL, 3); V_80(g, [(208.6-45, 706), (208.6, 689), (208.6+45, 706)], 1, 0, GN); g.samen(lambda: [bol(g, 208.6+s*(8+9.4*i), 681+3.12*i, 1.4, 1.4, hoog=.9, uit=6.6, mat=GL) for i in range(7) for s in (-1, 1)])
    lijst_80(g, A, B, 705.6, 713, lijn_90(7.4, 3), 1, WIT); noppen_90(g, A, B, 712.6, 720, 45, 1.4, RD); lijst_80(g, A, B, 719.6, 726, lijn_90(6.4, 1.6), 0, WIT)
    for i, (a, b) in enumerate(((20, 127.4), (155, 262), (290.6, 398))):
        v = box(a, 733, b, 809).intersection(lim); V_80(g, v, .6, 0, ZW_); [V_80(g, box(a+w, 733+w, b-w, 809-w).intersection(lim), h, 0, m) for w, h, m in ((4.6, 1.8, GL), (7, 1, WIT), (9.4, 1.8, GL))]; q = box(a+10.6, 743, b-10.6, 798.4).intersection(lim); prent_81(g, f'doek4{i}', tuple(round(t, 1) for t in q.buffer(-.5).bounds), 2.4, q)
        for d in delen(v.difference(box(a+4, 737, b-4, 805))): x0, y0, x1, y1 = d.bounds; g.samen(lambda: [bol(g, x, y, .8, .8, hoog=.7, uit=.5, mat=GL) for y in (735.2, 806.8) for x in np.arange(x0+3, x1-1, 3.4)]+[bol(g, x, y, .8, .8, hoog=.7, uit=.5, mat=GL) for x in (a+2.2, b-2.2) if A < x < B for y in np.arange(739, 804, 3.4)])
    for x in Z:
        figuur_90(g, x, 727, 808, 7, 1); V_80(g, (x-8, 719.6, x+8, 724), 12, 0, WIT); lijst_80(g, x-9.6, x+9.6, 807.6, 827, 'r2+.6 o4+3 r2.4+.8 r2-.6 h4-2 r2+.4 r2-1', 9, WIT, 1); V_80(g, (x-9.6, 826, x+9.6, 853), 9.6, 0, WIT); veld_90(g, (x-6, 830, x+6, 850), 9.6, WIT, RD)
    K = [(x-10, x+10) for x in Z]; lijst_80(g, A, B, 817, 827, 'r1.4+.6 r5-.2 r1.4+.6 r1.6+.6', 0, WIT); [veld_90(g, (max(a, A), 831, min(b, B), 847), 0, WIT, BL, 'r1+.9 r1-.4 r.6+.6 r.6-.5') for a, b in ((40, 82), (86.6, 128), (180.6, 237), (289.6, 331), (334.6, 380))]; [snij_80(g, f'tekst4{i}', v, .5, .9, 0, GL, cel=.35) for i, v in enumerate(((92, 835, 122, 843), (187, 835, 230, 843), (295, 835, 325, 843)))]; [rank_90(g, f'schild4{i}', v, .6, None, GL, 0, None, None, 2, .4) for i, v in enumerate(((152, 827.6, 180.4, 851), (237, 827.6, 265, 851)))]
    blokband_90(g, (A, B), 851.6, 856, 0, lijn_90(4.4, 1.8), WIT, K); [V_80(g, (a, 855.6, b, 864), 4, 0, WIT) for a, b in K]; blokband_90(g, (A, B), 863.6, 873.4, 0, 'r1.6+.6 r1.4+.4 r1.4+.6 o3+2 r2.4+1', WIT, K); noppen_90(g, A, B, 874, 882, 60, 1.2, RD); [(V_80(g, (a, 873, b, 900), 4, 0, WIT), noppen_90(g, a, b, 874, 882, 5, 5.2, RD)) for a, b in K]
    for s, c in ((1, C[0]), (-1, C[1]), (1, C[1]), (-1, C[2])): a, b = sorted((c+s*9, c+s*56)); q = box(a, 884.6, b, 897.4).difference(Point(c, 891).buffer(10)); vak_80(g, q, .2, 'r.8+.9 r.8-.5', WIT, veld=GN, diep=1)
    for c in C: d = Point(c, 891).buffer(6.4, quad_segs=12).intersection(lim); V_80(g, d, 1, 0, RD); rand_80(g, d, 1.2, 1, .8, GL)
    for x in Z: veld_90(g, (x-6, 885, x+6, 897), 4, WIT, BL); rand_80(g, Point(x, 891).buffer(4.4, quad_segs=10), 1, 4.4, 1, GL)
    noppen_90(g, A, B, 899.6, 907, 60, 1.2, RD); [(V_80(g, (a, 899.6, b, 914), 4, 0, WIT), noppen_90(g, a, b, 899.6, 907, 5, 5.2, RD)) for a, b in K]; blokband_90(g, (A, B), 906.6, 914, 0, 'r2.4+.6 r1+.5 r2+.2 r1.6+.8', WIT, K)
    # de bogen tussen Ionische pilasters, met gordijnen
    for i, (c, q) in enumerate(zip(C, gat)): ringen_90(g, c, 975, [(57, 54, 3), (54, 51, 1.8, GL), (51, 48, 2.4)], WIT, lim); c in C[1:2] and g.consool(c-4.6, c+4.6, 913, 928, 6, 3, 0, WIT); [V_80(g, d, 5, 0, WIT) for d in delen(box(c-4.6, 913, c+4.6, 928).intersection(lim)) if c not in C[1:2]]
    for x in Z:
        for s in (-1, 1): a, b = sorted((x+s*10.4, x+s*19.6)); lijst_80(g, a, b, 975, 984, lijn_90(9, 2.4), 0, WIT); V_80(g, (a, 983.6, b, 990), 1, 0, GL); V_80(g, sorted_81(x+s*11, x+s*18.6, 990, 1092), .8, 0, RD); g.knop(x+s*22.4, 924, 6.8, 'r1.2+1.6 k1.6+.6 r.8-1.4 r1.2-.4 k1.6+1.2', 0, GL)
        pil_82(g, x-10, x+10, 913.6, 1038, 6, 13, 3, 5, WIT, 0, 1); V_80(g, (x-10, 1037.6, x+10, 1074), 6, 0, WIT); lijst_80(g, x-10, x+10, 1042.6, 1046.4, lijn_90(3.8, 1), 6, GL, 1); veld_90(g, (x-7.4, 1050, x+7.4, 1070), 6, WIT, GN); lijst_80(g, x-10, x+10, 1072.6, 1080, 'r2+1.6 t2.6+.4 r.8-.4 h2-1', 6, WIT, 1)
        lijst_80(g, x-19, x+19, 1079.6, 1093, 'r1.6+.6 r2+.4 o4+2 r2.6+1 r1.4-.6 r1.4-.6', 7, GR_, 1); V_80(g, (x-19, 1092, x+19, 1114), 8, 0, WIT); veld_90(g, (x-9.4, 1096, x+9.4, 1110), 8, WIT, RD); V_80(g, (x-20.4, 1113, x+20.4, F), 10, 0, GR_)
    rok = [(-47, 975), (-46.4, 962), (-43, 952), (-36, 942), (-26, 934), (-14, 929), (0, 927.6), (14, 929), (26, 934), (36, 942), (43, 952), (46.4, 962), (47, 975), (41, 967), (33, 959), (25, 972), (13, 957.6), (0, 972), (-11, 958), (-24, 974), (-35, 960), (-41, 968)]
    links = [(-48, 972), (-40, 966), (-34, 962), (-24, 972), (-12, 962), (-9.4, 972), (-10, 1000), (-15, 1030), (-26, 1054), (-39, 1072), (-39, 1080), (-35, 1098), (-28, 1120), (-46, 1121), (-51, 1104), (-47, 1080), (-48, 1072)]
    for i, c in enumerate(C): doek_90(g, 'doek', c, [links, spiegelbeeld_90(links)], None, lim, -9, DOEK, 4); doek_90(g, 'rok', c, [rok], None, lim, -5, GL, 3.4); [A < c+s*42 < B and lijst_80(g, *sorted((c+s*39, c+s*48)), 1073, 1079, 'r1.4+.6 r1.6-.2 r1.4', -3, GL) for s in (-1, 1)]


def fig_5(g):
    A, B, F, c = 404, 689, 845, 546.8; L, R = 425, 669; deur = (519, 703.4, 574.6, 838); wand_82(g, (L, 600, R, F), WIT, [deur]); vloer_80(g, 398, 695, F, 30, GR_); wand_82(g, (A, 604, L+.2, F), MARMER); wand_82(g, (R-.2, 604, B, F), MARMER)
    zolder_80(g, L, R, [(0, 609), (1, 608), (1, 604.6), (3, 603), (3, 597), (5, 595.4), (5, 591), (8, 588), (8, 585), (11, 582), (11, 579)], 26, (), 1, 1, WIT); g.samen(lambda: [bloemblad(g, 438+5.9*(i+.5), 589, 9, 4.6, 0, 1.6, 8.6, 1, GL) for i in range(37)]); [cassette_90(g, 452+31.6*i, 13, 9.4, 568.6, 579.6, 25, WIT, 1.6, RD) for i in range(7)]
    V_80(g, (L, 608.6, R, 646), .4, 1, BL); relief_82(g, 'fries5', (L+.6, 609, R-.6, 645.4), .4, 4, MARMER, .3); lijst_80(g, L, R, 645, 655.4, 'r1.6+.6 r2-.2 r1.4+.6 o3+2 r2+.6', 0, WIT)
    # de vakken naast het fronton
    for a, b in ((L, 491), (602.6, R)): V_80(g, (a+.6, 655.8, b-.6, 667.4), .6, 0, MARMER); lijst_80(g, a, b, 667, 673, lijn_90(6, 1.8), 0, GR_); lijst_80(g, a, b, 676.4, 682, lijn_90(5.6, 2), 0, WIT)
    [V_80(g, Polygon([(c+s*57, 676), (c+s*57, 672.4), (c, 650.4), (c, 650.4+w1), (c+s*(57-w1*2.4), 676)]), u-.3*(s > 0), 0, m) for w1, u, m in ((11, 3, GL), (7.4, 6, WIT), (3.4, 9, GR_)) for s in (-1, 1)]; V_80(g, [(c-31, 676), (c, 663), (c+31, 676)], 1.6, 0, GN); lijst_80(g, c-55, c+55, 675.4, 683.4, 'r1.6+.6 r1.4+.4 o3+2 r2+.6', 4, WIT, 1); acanthus_80(g, c, 638, 652, 15, 6, GL); [krul(g, c+s*7, 649, 3, s, 90, 1.4, .34, uit=6, mat=GL) for s in (-1, 1)]
    [V_80(g, sorted_81(c+s*52, c+s*56, 655, 672), 5, 0, GR_) for s in (-1, 1)]
    V_80(g, (c-46, 683, c+46, 691.4), 3, 0, WIT); [rank_90(g, f'latei5{i}', v, 3.4, RD, GL, 1, None, None, .9, .4) for i, v in enumerate(((501.6, 684, 519.6, 690.6), (571.6, 684, 591.4, 690.6)))]; noppen_90(g, c-45.4, c+45.4, 691.4, 697.6, 26, 3.6, BL)
    for s in (-1, 1): a, b = sorted((c+s*46.4, c+s*52)); g.consool(a, b, 683, 712, 7, 2.4, 0, GL); a, b = sorted((c+s*38, c+s*45.6)); V_80(g, (a, 697, b, 838), 2.4, 0, BL); g.samen(lambda: [bol(g, (a+b)/2+d, y, 1.4, 1.4, hoog=.9, uit=2.3, mat=GL) for d in (-1.8, 1.8) for y in np.arange(700, 836, 4.4)])
    q = Polygon([(c-38, 838), (c-38, 697.4), (c+38, 697.4), (c+38, 838), (574.6, 838), (574.6, 703.4), (519, 703.4), (519, 838)]); V_80(g, q, 1.6, 0, WIT); g.omlijst(deur, 'r1.4+.8 r1.4-.4 r1.4+.6 r1-.6', 1.6, 0, WIT); V_80(g, (c-42, 697, c+42, 702), 3, 0, WIT)
    rond_ = [Point(c+s*16.4, 770).buffer(9.4, quad_segs=14) for s in (-1, 1)]; P = [box(c+s*16.4-9.6, a, c+s*16.4+9.6, b).difference(Point(c+s*16.4, 770).buffer(11.4)) for a, b in ((707, 729.4), (735, 761), (778, 803.4), (809, 831.4)) for s in (-1, 1)]
    P = [box(*(round(t, 2) for t in p.bounds)) if p.geom_type != 'Polygon' or len(p.exterior.coords) < 6 else p for p in P]; deur_80(g, deur, [*P[:2], *P[6:], *rond_], -5, 'r1.2+.9 o1.8-1.6 r.8', HOUT, vleugels=2, naad=2.6); [(rand_80(g, p, 1.4, -5, 1.2, HOUT), rand_80(g, p.buffer(-3, join_style=2), .8, -5, .8, HOUT)) for p in P[2:6]]; [g.knop(c+s*16.4, 770, 3, 'r.8+.8 k2+1', -5.6, GL) for s in (-1, 1)]; lijst_80(g, c-3.6, c+3.6, 803, 808.6, lijn_90(5, 1.4), -4, GL, 1)
    for m in (460.6, 2*c-460.6):
        V_80(g, [(m-27, 684), (m+27, 684), (m+25, 688), (m+21, 693), (m-21, 693), (m-25, 688)], 3.4, 0, GR_); lijst_80(g, m-27, m+27, 681.6, 685, lijn_90(3.4, 1.4), 3, GR_, 1); V_80(g, Polygon([(m-22, 692), (m+22, 692), (m+22, 696), (m+20, 698), (m+20, 707), (m+23.6, 711), (m+23.6, 715.6), (m-23.6, 715.6), (m-23.6, 711), (m-20, 707), (m-20, 698), (m-22, 696)]), 2, 0, GL); vak_80(g, (m-17, 693.4, m+17, 711.6), 2, 'r1+.8 r1-.4', GR_, veld=BL, diep=0); snij_80(g, f'kist5{int(m)}', (round(m-14.4, 1), 695.4, round(m+14.4, 1), 709), 2.3, 1.4, 0, GL, cel=.35)
        a, b = (L, 501) if m < c else (592.6, R); V_80(g, (a, 719, b, 729), 1, 0, ZW_); n = 5; w = (b-a)/n; [V_80(g, (a+w*(i+.24), 721.6, a+w*(i+.76), 725.6), 1.6, 0, GL) for i in range(n)]; V_80(g, (a, 729, b, 801), .6, 0, GN); figuur_90(g, m+1.4 if m < c else m-3, 736, 800.6, 3); lijst_80(g, a, b, 800.6, 811, 'r1.6+.6 r2.4+.4 r1.4-.2 o3+2 r1.6+.4', 0, GR_)
        V_80(g, (a, 811, b, 829), .4, 0, WIT); X = (428, 456, 469) if m < c else (622, 635, 662); [(V_80(g, (p+.3, 813.4, q-.3, 828.6), 1, 0, GL)) for p, q in zip((a, *X), (*X, b))]; x = (X[1]+X[2])/2 if m < c else (X[0]+X[1])/2; V_80(g, [(x-5, 820.6), (x, 815.4), (x+5, 820.6), (x, 826)], 1.8, 0, RD); lijst_80(g, a, b, 828.6, 838.6, 'r3+2 r1.4-.4 o3-.6 r1.6-.6 r1', 0, GR_); V_80(g, (a, 838, b, F), 3, 0, GR_)
    # de aansluitende zijwanden, met een blok onder de zoldering
    for a, b in ((A, 427), (666.6, 678.4)): V_80(g, (a, 601, b, 630), 5, 0, RD); lijst_80(g, a, b, 601, 606, lijn_90(5, 1.6), 5, GR_, 0); noppen_90(g, a, b, 607, 615, 4 if b < 500 else 2, 5.4, BL); noppen_90(g, a, b, 616.6, 624.6, 4 if b < 500 else 2, 5.4, BL); lijst_80(g, a, b, 625, 630.6, lijn_90(5, 1.4), 4.6, GR_, 0)
    V_80(g, (A, 630, 424.4, 788), .6, 0, RD); V_80(g, (669.4, 630, 677.6, 790), 2, 0, RD); V_80(g, (678, 619, B, 690), 1, 0, GL); rank_90(g, 'zij5', (679.4, 621, 687.6, 673), 1.4, BL, GL, 1, None, None, 1, .4); lijst_80(g, 677.6, B, 673, 682, lijn_90(9, 2), 1, GR_); lijst_80(g, 677.6, B, 687, 692, lijn_90(5, 1.2), 1, GR_); V_80(g, (678, 691.6, B, 790), .6, 0, RD)
    [(lijst_80(g, a, b, 787.6, 801, 'r3+1.6 r1.4-.4 t3+.6 r1.4-.6 h2.4-.8', 1, GR_), lijst_80(g, a, b, 800.6, 811, 'r1.6+.6 r2.4+.4 r1.4-.2 o3+2 r1.6+.4', .6, GR_), V_80(g, (a, 811, b, 829), 1.6, 0, GL), lijst_80(g, a, b, 828.6, 838.6, 'r3+2 r1.4-.4 o3-.6 r1.6-.6 r1', .6, GR_), V_80(g, (a, 838, b, F), 3.4, 0, GR_)) for a, b in ((A, L), (R, B))]
    V_80(g, (501, 838, 592.6, F), 6, 0, GR_)


def fig_6(g):
    A, B, F, c = 740, 1015.6, 737, 878; L, R = 749.4, 1006.6; D = (811.4, 944.6); V = [(752, 588, 773.6, 623.6), (848, 588, 908, 623.6), (982.4, 588, 1004, 623.6), (752, 652, 773.6, 699.6), (848, 652, 908, 699.6), (982.4, 652, 1004, 699.6)]; deuren = [(d-23.6, 650, d+23.6, F) for d in D]
    wand_82(g, (L, 580, R, F), HOUT, [*V, *deuren]); vloer_80(g, 734, 1022, F, 26, NOTEN); [(V_80(g, (a, 593, b, F), -3, 12, HOUT), [V_80(g, (x, 596, x+1.4, 730), -2, 4, HOUT) for x in np.arange(a+2, b-1, 3.4)], lijst_80(g, a, b, 628, 634, lijn_90(6, 1.6), -3, HOUT), lijst_80(g, a, b, 702, 708, lijn_90(6, 1.4), -3, HOUT)) for a, b in ((A, L+.2), (R-.2, B))]
    V_80(g, box(L+4, 554.4, R-4, 556.4).buffer(4, quad_segs=6), 24, 8, WIT); zolder_80(g, L, R, [(0, 586), (1.4, 585), (1.4, 582), (3, 580.6), (3, 577.4), (4, 576.6), (4, 571.4), (6.4, 570), (6.4, 566), (8.4, 564.4), (8.4, 562), (10, 560)], 24, (), 1, 1, WIT); g.samen(lambda: [g.knop(757+6.93*i, 574, 2.4, 'r.5+.6 r.4-.3 k1.2+.8', 4, GL) for i in range(36)])
    [spiegel_82(g, v, 0, HOUT, RD, 'r1.2+1 r1-.4 o1.6-1.4 r.8-.4') for v in V]
    for i, d in enumerate(D):
        for s in (-1, 1):
            for y0, y1 in ((588, 606), (610, 625.4)): q = box(*sorted_81(d+s*4, d+s*25.4, y0, y1)).difference(Point(d, 608).buffer(14)); rand_80(g, q, 1.8, 0, 1.2, HOUT); V_80(g, q.buffer(-1.6), .5, 0, RD)
        g.knop(d, 608, 12.6, 'r1.2+1.6 r1.4-.6 r1.2+.6 k3+1 r1-1.4', 0, GL); borstbeeld_81(g, d, 606.6, 4, 5.6, 1.4, MARMER); snij_80(g, f'kroon6{i}', (round(d-17, 1), 614, round(d+17, 1), 627.6), 1, 2, 0, GL, cel=.4)
        for s in (-1, 1): x = d+s*30.8; V_80(g, (x-2.4, 586, x+2.4, 618), 1.8, 0, GL); V_80(g, (x-1, 588, x+1, 616), 2.3, 0, RD); vaas_80(g, x, 628, 9, 3, 3, GL, 0)
        for s in (-1, 1): x = d+s*28; V_80(g, (x-3.8, 650, x+3.8, 731), 3, 0, NOTEN); V_80(g, (x-4.4, 634, x+4.4, 650), 4.4, 0, NOTEN); acanthus_80(g, x, 637, 649, 7, 4.4, GL); g.samen(lambda: [bloemblad(g, x, 724-6.4*j, 8, 3.6, 28*(-1)**j, 1.2, 3, 1, GL) for j in range(11)]); V_80(g, (x-4.4, 728, x+4.4, F), 5, 0, NOTEN)
        P = [(d+s*12-7.4, a, d+s*12+7.4, b) for a, b in ((654, 700), (711.4, 728)) for s in (-1, 1)]; [rand_80(g, (d+s*12-7.4, 703.4, d+s*12+7.4, 708.6), 1.2, -5, 1.2, NOTEN) for s in (-1, 1)]; deur_80(g, (d-23.6, 650, d+23.6, F), P, -5, 'r1.2+.9 o1.6-1.4 r.6', NOTEN, vleugels=2, naad=1.6, glas=(0, 1)); [V_80(g, (p[0], y-.6, p[2], y+.6), -5.4, 7, NOTEN) for p in P[:2] for y in (669.4, 684.4)]
    K = [(d-34, d+34) for d in D]; blokband_90(g, (L, R), 627, 634.6, 0, lijn_90(7.4, 2.4), HOUT, K, 3.4); rank_90(g, 'fries6', (L+.6, 634.8, R-.6, 645), .6, GN, GL, 1, None, None, 1.2, .4); [rank_90(g, f'boven6{i}', (round(d-23, 1), 634.8, round(d+23, 1), 645), 3.6, RD, GL, 1, None, None, 1.6, .4) for i, d in enumerate(D)]; blokband_90(g, (L, R), 644.6, 650.6, 0, lijn_90(6, 1.8), HOUT, K, 3.4)
    for a, b, n in ((L, 779, 2), (843.6, 912.6, 4), (977, R, 2)): lijst_80(g, a, b, 701, 708, lijn_90(7, 2), 0, HOUT); p = (b-a)/n; [vak_80(g, (a+p*(i+.5)-5, 710.6, a+p*(i+.5)+5, 727), 0, 'r1.2+1 r1-.5 r.6-.3', HOUT, veld=NOTEN, diep=1) for i in range(n)]; lijst_80(g, a, b, 729, 734, lijn_90(5, 1.6), 0, HOUT); V_80(g, (a, 733.6, b, F), 1.4, 0, HOUT)


def fig_7(g):
    A, B, F, c = 370.6, 718.6, 1123, 544.6; D = (c-102, c+102); L, R = 376.6, 712.6; lim = box(L, 0, R, 2000); poort_ = boogweg_80(c, 33.4, 1003, F); deuren = [(d-20.6, 1025.4, d+20.6, 1117) for d in D]; wand_82(g, (L, 940, R, F), WIT, [g.vorm(poort_), *deuren], 9); vloer_80(g, 364, 725, F, 30, GR_, diep=12)
    [(V_80(g, (a, 974, b, F), -3, 10, WIT), lijst_80(g, a, b, 1010.6, 1018.6, lijn_90(8, 1.8), -3, GR_)) for a, b in ((A, L+.2), (R-.2, B))]
    # zoldering met een groot middenvak, consoles en een koof
    V_80(g, (A, 898.4, B, 900.8), 26, 12, WIT); V_80(g, (446, 900.4, 2*c-446, 912), 24, 4, WIT); rank_90(g, 'cassette7', (450, 902.6, 639, 910), 24.4, BL, GL, 1, None, None, 1, .45)
    for s in (-1, 1):
        m = c+s*128; V_80(g, [(m-24, 911.6), (m-24, 909), (m-16, 904.4), (m+16, 904.4), (m+24, 909), (m+24, 911.6)], 23, 4, WIT); V_80(g, [(m-20, 910), (m-14, 906), (m+14, 906), (m+20, 910)], 23.6, 0, RD); V_80(g, [(c+s*162, 911.6), (c+s*162, 923.4), (c+s*154, 923.4), (c+s*142, 919), (c+s*132, 920.6), (c+s*127, 918), (c+s*128, 911.6)], 20, 4, GL); krul(g, c+s*157, 917.4, 4.4, s, 90, 1.8, .34, uit=20, mat=GL); krul(g, c+s*133, 916.6, 3, -s, 90, 1.5, .34, uit=20, mat=GL); x = c+s*50.4; g.consool(x-7, x+7, 911.4, 923.4, 18, 9, 0, GL)
    V_80(g, (383, 911.4, 2*c-383, 923.4), 3, 4, BL); lijst_80(g, 384, 2*c-384, 922.6, 933, 'r1.6+.6 r2.4+.4 o3.4+2 r2+.8 r1+.4', 5, WIT, 1); V_80(g, (383, 932.6, 2*c-383, 943), 3, 0, WIT); V_80(g, (386, 934.6, 2*c-386, 941.4), 3.5, 0, RD)
    Z = [(383.6, 400), (487, 501.6), (2*c-501.6, 2*c-487), (2*c-400, 2*c-383.6)]; blokband_90(g, (L, R), 942.4, 953, 0, 'r2.4+.6 r1+.5 r2.4+.1 o2.4+1.6 r2+.6', WIT, Z, 4)
    for i, (a, b) in enumerate(Z):
        pil_82(g, a, b, 953, 1042.4, 4, 15, .8, 0, RD); bladkap(g, a, b, 967.6, 952.6, 4, GL); rank_90(g, f'schacht7{i}', (round(a+.4, 1), 1043, round(b-.4, 1), 1076.6), 4.4, BL, GL, 1, None, None, 1.4, .45); lijst_80(g, a, b, 1041, 1044.4, 'r1.4+.6 r1.2-.4', 4.4, GL, 1); lijst_80(g, a, b, 1075.6, 1083, 'r2.6+2 t2.4+.4 h2-1.4', 4, WIT, 1); lijst_80(g, a-3, b+3, 1081, 1089.6, 'r1.4+.6 o3.4+2 r2.4+.8 r1.2-.4', 6, GR_, 1); V_80(g, (a-3, 1089, b+3, 1113), 7, 0, WIT); veld_90(g, (a+1, 1091.4, b-1, 1109.6), 7, WIT, GN, 'r1.2+1 r1-.5'); lijst_80(g, a-3, b+3, 1111.6, F, 'r7.4+2 r1.4-.6 o2-.8', 7, GR_, 1)
    for a, b in ((L, 384), (2*c-384, R)): V_80(g, (a, 953, b, 1076), 2, 0, RD); lijst_80(g, a, b, 953, 967, lijn_90(14, 2), 2, GL); V_80(g, (a, 1076, b, F), 4, 0, GR_)
    for i, d in enumerate(D):
        tri = Polygon([(d-47, 1012), (d, 990), (d+47, 1012)]); q = box(d-40, 955, d+40, 1007.6).difference(unary_union([Point(d, 970).buffer(24.6, quad_segs=20), tri])); [(rand_80(g, e, 1.6, 0, 1.1, WIT), V_80(g, e.buffer(-1.4), .5, 0, GN)) for e in delen(q) if e.area > 60]
        g.knop(d, 970, 19, 'r1.4+1.8 r2-.6 r1.4+.6 k2+.6 r1.4-1.4 r1-.6', 0, GL); V_80(g, Point(d, 970).buffer(12, quad_segs=16), .9, 0, BL); K = Klei((d-12, 956, d+12, 984), .5); K.bol(d, 966, 4, 5.6, 5).bol(d, 980, 9, 6.6, 4).bol(d, 973, 2.8, 5, 4); K.gezicht(d, 962.4, 970.6, 3.6); K.beperk(Point(d, 970).buffer(11.8)); K.klaar(g, .8, MARMER, .3); acanthus_80(g, d, 984, 996, 15, 3, GL); [krul(g, d+s*8, 990, 3, s, 90, 1.5, .34, uit=1, mat=GL) for s in (-1, 1)]
        [V_80(g, Polygon([(d+s*43, 1011), (d+s*43, 1008.6), (d, 993.6), (d, 993.6+w1), (d+s*(43-w1*2.2), 1011)]), u-.3*(s > 0), 0, m) for w1, u, m in ((8.6, 3.4, WIT), (5.6, 5.4, GL), (2.6, 8, WIT)) for s in (-1, 1)]; V_80(g, [(d-22, 1011), (d, 1002.6), (d+22, 1011)], 1.4, 0, RD); lijst_80(g, d-38, d+38, 1010.4, 1019, 'r1.6+.6 r2+.4 o2.6+2 r2.4+1.2', 3, WIT, 1)
        [V_80(g, box(d-w, 1018, d+w, F).difference(box(d-v, 1018+h, d+v, F)), u, 0, m) for w, v, h, u, m in ((34, 31, 0, 1.6, WIT), (31, 28.4, 0, 3, GL), (28.4, 25, 2, 1.8, WIT), (25, 20.6, 7.4, 2.6, WIT))]; [V_80(g, sorted_81(d+s*28, d+s*34, 1031, 1037), 4, 0, GL) for s in (-1, 1)]; deur_80(g, (d-20.6, 1025.4, d+20.6, 1117), [(d-17.4, 1029, d+17.4, 1112.6)], -5, 'r2+1.4 o2.6-2 r1.4+.4 r1-.4', NOTEN, op=(2, .8)); V_80(g, (d-25, 1116.6, d+25, F), 6, 9, GR_)
    # de boog met de trap erachter; de treden lopen naar achteren omhoog
    ringen_90(g, c, 1003, [(43, 39.6, 3), (39.6, 36.6, 1.8, GL), (36.6, 33.4, 2.4)], WIT, None); g.consool(c-5, c+5, 952.6, 974, 7, 3.4, 0, GL); q = box(501.8, 953.4, 2*c-501.8, 1002).difference(Point(c, 1003).buffer(43.4, quad_segs=24)); [e.area > 20 and rank_90(g, f'zwik7{i}', tuple(round(t, 1) for t in e.bounds), .5, BL, GL, 1, e, None, 1.4, .45) for i, e in enumerate(sorted(delen(q), key=lambda e: e.bounds[0]))]
    for s in (-1, 1): a, b = sorted((c+s*33.4, c+s*43)); lijst_80(g, a, b, 1010, 1018.6, lijn_90(8.4, 2.2), 0, GR_); V_80(g, (a, 1018, b, F), .8, 0, WIT); V_80(g, sorted_81(c+s*36, c+s*40.6, 1024, 1110), 1.4, 0, RD)
    n = 14; [V_80(g, (c-33.4, F-7.5*(i+1), c+33.4, F if i == 0 else F-7.5*i+.2), -6-5.6*i, 13+5.6*i if i < n-1 else 110, MARMER) for i in range(n)]; [V_80(g, sorted_81(c+s*33.4, c+s*35.4, 966, F), -8.6, 110, WIT) for s in (-1, 1)]; V_80(g, (c-35.4, 964, c+35.4, 967), -8.6, 110, WIT); V_80(g, (c-35.4, 966, c+35.4, 1030), -106, 110, GL); [V_80(g, (c-33.4, F-7.5*(i+1), c+33.4, F-7.5*(i+1)+1.4), -5-5.6*i, 9+5.6*i, GR_) for i in range(n)]
    sw = [(-2, 974), (-14, 976), (-24, 984), (-27, 992), (-22, 1000), (-12, 1004), (-8, 998), (-3, 984)]; val = [(-25, 990), (-12, 1003), (-11, 1020), (-12, 1042), (-17, 1064), (-26, 1079), (-31, 1078), (-33.2, 1060), (-33.2, 1000), (-30, 992)]; st = [(-31, 1080), (-25, 1084), (-20, 1102), (-24, 1108), (-22, 1118), (-33.2, 1121), (-33.2, 1090)]; vol = g.vorm(poort_); doek_90(g, 'doek', c, [val, spiegelbeeld_90(val), st, spiegelbeeld_90(st)], None, vol, -4, DOEK, 4); doek_90(g, 'strik', c, [sw, spiegelbeeld_90(sw)], None, vol, -1, DOEK, 4)


def fig_8(g):
    A, B, F, c = 742.6, 1006.6, 1124, 874.6; lim = box(A, 0, B, 2000); W = (793.6, 2*c-793.6); ramen = [(w-16.4, 871, w+16.4, 932.6) for w in W]; boog_ = g.vorm(boogweg_80(c, 23.6, 889, 943)); deur = (850.6, 1036.4, 2*c-850.6, F-1); wand_82(g, (762, 792, 2*c-762, 838), WIT); wand_82(g, (746.6, 837, 2*c-746.6, 976), WIT, [*ramen, boog_]); wand_82(g, (743, 975, 2*c-743, F), WIT, [deur]); vloer_80(g, 736, 1013, F, 34, GR_)
    # het spiegelgewelf met drie steekkappen onder de zoldering
    lijst_80(g, 801, 2*c-801, 769.6, 793, 'r3.6+7 r1.4-.6 r6+.2 r1.4-.8 r5.4-.4 r1.4-.6 r2.6-.8', 12, WIT, 1); noppen_90(g, 799, 2*c-799, 776.6, 780.6, 34, 18, BL); g.samen(lambda: [bloemblad(g, 800+5.04*(i+.5), 788, 6, 3.4, 20, 1.4, 18.6, 1, GL) for i in range(30)])
    for s in (-1, 1):
        o = c+s*92; q = Polygon([(o, 828), *[(o+s*37.4*math.cos(t), 828-40*math.sin(t)) for t in (math.pi/2*i/14 for i in range(15))]]).buffer(0).difference(Point(c+s*83, 828).buffer(31.2, quad_segs=24)); V_80(g, q, .8, 10, GN); r = q.difference(Polygon([(o, 828), *[(o+s*32*math.cos(t), 828-34.8*math.sin(t)) for t in (math.pi/2*i/14 for i in range(15))]]).buffer(0)); [V_80(g, d, 4, 0, GL) for d in delen(r.buffer(-.05)) if d.area > 2]; V_80(g, sorted_81(c+s*124.6, c+s*131.6, 797.6, 829), 3, 10, WIT)
    C = (c-83, c, c+83); q = box(762, 793, 2*c-762, 828).difference(unary_union([Point(m, 828).buffer(31, quad_segs=24) for m in C])); [e.area > 40 and rank_90(g, f'zwik8{i}', tuple(round(t, 1) for t in e.bounds), .5, BL, GL, 1, e, None, 1.2, .4) for i, e in enumerate(sorted(delen(q), key=lambda e: e.bounds[0]))]
    for i, m in enumerate(C): ringen_90(g, m, 828, [(31, 28.4, 3), (28.4, 25.4, 1.8, GL)], WIT, None); q = Polygon([(m-25, 828), *cirkelboog(m, 828, 25, 180, 0, None, 20)[1:-1], (m+25, 828)]); rank_90(g, f'boog8{i}', tuple(round(t, 1) for t in q.buffer(-1).bounds), .5, RD, GL, 1, q, None, 1.6, .45)
    [g.knop(x, 802.6, 4.4, 'r1+1.4 r.8-.4 k2+.8', .8, GL) for x in (c-41.6, c+41.6)]
    lijst_80(g, A, B, 827.6, 838.4, 'r2.4+.6 r1.2-.2 r4+.4 r1.4+.8 r1.8+.6', 2, WIT, 1); noppen_90(g, 748, 2*c-748, 838, 846.4, 40, 1.6, BL); V_80(g, (748, 846, 2*c-748, 852.6), .8, 0, WIT); [g.consool(x-3.4, x+3.4, 846, 853, 4, 2, 0, GL) for x in (760.6, 824.6, 840, 2*c-840, 2*c-824.6, 2*c-760.6)]; lijst_80(g, 747, 2*c-747, 852, 862, 'r2.4+.6 r1+.5 r2.4+.1 r1.6+.8 r2+.6', 0, WIT)
    # de gaanderij: donkere pilasters, twee ramen en een boog met gordijnen
    for a, b in ((747, 751), (755, 768.4), (820.4, 830.6), (836, 842.8)):
        for s in (-1, 1): p, r = sorted((c+s*(c-a), c+s*(c-b))); V_80(g, (p, 868, r, 942), 2.4, 0, RD); lijst_80(g, p, r, 859.6, 869, lijn_90(9, 1.8), 2.4, GL, 1); lijst_80(g, p, r, 939, 944, 'r2+1.2 t1.6+.3 h1.4-.8', 2.4, GL, 1)
    for w, v in zip(W, ramen):
        V_80(g, v, -5, 6.4, GLAS); g.omlijst(v, 'r1.4+1 r1.4-.4 r1.6+.6', 0, 0, WIT); V_80(g, (w-21, 862, w+21, 869), 2, 0, WIT); V_80(g, (w-15, 864, w+15, 867.4), 2.6, 0, GL); lijst_80(g, w-21, w+21, 931.6, 938, lijn_90(6.4, 1.8), 1, GR_, 1); V_80(g, (w-15, 938.6, w+15, 942), 1, 0, GL)
        V_80(g, (w-2, 871, w+2, 932.6), -3.4, 5, HOUT); V_80(g, (w-16.4, 891.4, w+16.4, 895), -3.6, 5, HOUT); g.knop(w, 893.2, 7.8, 'r1.2+1.4 r1-.6 k2.4+1 r1-.6', -3.4, GL)
    ringen_90(g, c, 889, [(27.4, 25.4, 2.4), (25.4, 23.6, 1.4, GL)], WIT, None, 942); V_80(g, (c-3, 860, c+3, 868), 4, 0, GL); V_80(g, (c-27, 860, c+27, 945), -34, 36, BL); [V_80(g, sorted_81(c+s*23.6, c+s*26, 862, 943), -11.6, 36, WIT) for s in (-1, 1)]; V_80(g, (c-2.6, 866, c+2.6, 943), -8, 12, HOUT); V_80(g, (c-26, 941, c+26, 944), -8, 36, GR_)
    sw = [(-2.8, 866.6), (-10, 867.4), (-18, 874), (-23, 884), (-22, 893), (-13, 896), (-5, 893), (-3, 880)]; been = [(-22, 893), (-8, 896), (-9, 912), (-14, 930), (-19, 942), (-23.4, 942), (-23.4, 900)]; doek_90(g, 'doek', c, [been, spiegelbeeld_90(been)], None, boog_, -5, DOEK, 3.4); doek_90(g, 'strik', c, [sw, spiegelbeeld_90(sw)], None, boog_, -3, DOEK, 3.4)
    # de borstwering van de gaanderij steekt vooruit op consoles
    G = 20; X = (745, 2*c-745); V_80(g, (X[0], 965, X[1], 975), G, 0, WIT); lijst_80(g, *X, 942.6, 950.6, lijn_90(8, 2.4), G-4, WIT, 1, 16-G); V_80(g, (*(X[0], 950), X[1], 966), G-3, 6-G, GL)
    for s in (-1, 1): [veld_90(g, sorted_81(c+s*a, c+s*b, 952.4, 963.4), G-3, WIT, RD) for a, b in ((124, 114), (108, 90), (76, 72.4))]; g.knop(c+s*82.6, 958, 5.6, 'r1.2+1.4 r1-.6 k2+.8', G-3, GL)
    V_80(g, (c-70, 951, c+70, 965), G-2.6, 0, BL); g.samen(lambda: [g.draai(c-66.5+7*i, 965, 1.4, [(0, .8), (1.4, .8), (2, 0), (4, 1), (6, 1.2), (9, -.4), (11, -.6), (11.8, .4), (13.6, .6)], G-1, mat=WIT) for i in range(20)]); lijst_80(g, *X, 964.6, 970, lijn_90(5.4, 1.6), G-1, WIT, 1); g.samen(lambda: [g.knop(c-68+8*i, 971.6, 2.6, 'r.6+.6 k1.6+.8', G, GL) for i in range(18)])
    lijst_80(g, 796, 2*c-796, 974.6, 985, 'r1.6+.6 r2+.4 r4+.6 r1.4+.6', G-10, WIT, 1); g.tanden(797, 2*c-797, 977, 981, 40, G-7, 4, .55, WIT)
    for s in (-1, 1): x = c+s*82; g.consool(x-6, x+6, 984, 1008, 17, 4, 0, GL); q = Polygon([(c+s*90, 982.6), *[(c+s*(92+37.6*math.sin(t)), 996-13.4*math.cos(t)) for t in (math.pi*i/20 for i in range(20))], (c+s*90, 1009.4)]).buffer(0); V_80(g, q, .8, 0, GN); rand_80(g, q, 2, .8, 1.6, WIT); veld_90(g, sorted_81(c+s*94, c+s*110, 984, 1003), 1, WIT, RD)
    veld_90(g, (803, 987, 2*c-803, 1003), 0, WIT, GN, 'r1.2+1 r1.2-.4 r.8+.4 r.6-.5'); [V_80(g, Polygon([(c+s*47, 1009), (c+s*47, 1006.4), (c, 994), (c, 998), (c+s*33, 1009)]), 4-.4*(s > 0), 0, WIT) for s in (-1, 1)]; V_80(g, [(c-33, 1009), (c, 998), (c+33, 1009)], 2, 0, RD)
    lijst_80(g, 755, 2*c-755, 1008, 1014.6, lijn_90(6.6, 2.6), 0, WIT); rank_90(g, 'fries8', (757, 1014.4, 2*c-757, 1025), .8, BL, GL, 1, None, None, 1.2, .4); lijst_80(g, 755, 2*c-755, 1024.6, 1031.4, lijn_90(6.6, 1.8), 0, WIT)
    # beneden: de deur tussen twee grote vakken
    for s in (-1, 1):
        for a, b in ((26.4, 39.4), (117, 130.6)): p, r = sorted((c+s*a, c+s*b)); V_80(g, (p, 1030.6, r, 1043.4), 4, 0, RD); acanthus_80(g, (p+r)/2, 1032, 1042.6, 11, 4, GL); V_80(g, (p+2, 1043, r-2, 1119), 2.6, 0, WIT); V_80(g, (p+4.6, 1047, r-4.6, 1115), 3.1, 0, GN); V_80(g, (p, 1118, r, F), 4, 0, GR_)
        v = tuple(sorted_81(c+s*46, c+s*117, 1032.4, 1077.6)); vak_80(g, v, 0, 'r1.6+1.6 r1.6-.4 o2+.6 r1.2-1.2', WIT, veld=GL, diep=0); a, b = v[0]-4, v[2]+4; lijst_80(g, a, b, 1079, 1087.6, 'r1.6+.6 r2-.2 r3+1.2 r1.6+.4', 0, HOUT); V_80(g, (a, 1087, b, 1110), .6, 0, NOTEN); n = 6; w = (b-a)/n; [V_80(g, (a+w*(i+.5)-2.8, 1088.6, a+w*(i+.5)+2.8, 1108), 1.6, 0, HOUT) for i in range(n)]; lijst_80(g, a, b, 1107.6, 1115, lijn_90(7.4, 1.6), 0, HOUT); noppen_90(g, a, b, 1114.6, 1119.6, 12, 1.6, NOTEN); V_80(g, (a, 1119, b, F), 2.6, 0, NOTEN)
    P = [(c+s*12-8, a, c+s*12+8, b) for a, b in ((1040, 1054), (1058, 1098.6), (1103, 1117.6)) for s in (-1, 1)]; deur_80(g, deur, P, -5, 'r1.2+.9 o1.8-1.6 r.8', HOUT, vleugels=2, naad=1.6, op=(.6, .5)); g.omlijst(deur, 'r1.2+.8 r1.2-.4 r1.4+.6 r1-.6', 0, 0, WIT); [g.knop((p[0]+p[2])/2, (p[1]+p[3])/2, 3.4, 'r.6+.8 k2.4+1.2', -5.4, GL) for p in (*P[:2], *P[4:])]; V_80(g, (c-27, F-1, c+27, F), 3, 10, GR_)


def fig_9(g):
    A, B, F, c = 101, 613.4, 1471, 357.2; C = (c-107, c, c+107); gat = [g.vorm(boogweg_80(m, 45, 1303, F)) for m in C]; lim = box(A, 0, B, 2000); wand_82(g, (A, 1206, B, F), AHORN, gat); vloer_80(g, 94, 620, F, 32, NOTEN, diep=50); V_80(g, (A+4, 1240, B-4, F), -46, 48, GN); lijst_80(g, A+4, B-4, 1440, F, 'r18+3 r2-.6 o4-1.8', -46, HOUT)
    # zoldering met brede, lage vakken
    V_80(g, (A, 1197, B, 1202.6), 24, 10, WIT); T = [(82, 150, 140), (157, 170, 166), (191, 206, 201), (212, 2*c-212, 2*c-221)]; T += [(2*c-b, 2*c-a, None) for a, b, _ in T[:3]]
    for a, b, _ in T: r = min(9, (b-a)*.3); q = Polygon([(a, 1197.6), (a, 1194), (a+r*.4, 1190), (a+r, 1189.6 if b-a > 20 else 1190.6), *([(a+r, 1185.6), (b-r, 1185.6)] if b-a > 20 else []), (b-r, 1189.6 if b-a > 20 else 1190.6), (b-r*.4, 1190), (b, 1194), (b, 1197.6)]).intersection(lim); V_80(g, q, 22, 4, WIT); p, _, s, _ = q.bounds; noppen_90(g, p+1.4, s-1.4, 1191.6, 1196.6, max(2, round((s-p)/5)), 22.6, RD)
    lijst_80(g, A, B, 1200.6, 1207.6, lijn_90(7, 2.4), 3, WIT); V_80(g, (A, 1207, B, 1213.4), 1, 0, WIT); lijst_80(g, A, B, 1212.4, 1218, lijn_90(5.4, 1.6), 0, HOUT)
    # behang met ruiten en stippen boven de lambrisering en de bogen
    velden = [box(A, 1218, 166.6, 1312), box(2*c-166.6, 1218, B, 1312), box(193.4, 1218, 2*c-193.4, 1312).difference(unary_union([boog_.buffer(9) for boog_ in gat]))]; ox, oy, p_, q_ = 106, 1223.4, 7.33, 7.4
    for v in velden: [V_80(g, d, .5, 0, GN) for d in delen(v)]; ruit_81(g, v, p_, q_, ox+2*p_*round((v.centroid.x-ox)/2/p_), oy+q_*7, .5, .5, GL, .6); g.samen(lambda: [bol(g, x, y, 1.2, 1.2, hoog=.8, uit=.5, mat=RD) for j in range(14) for i in range(-2, 73) for x, y in [(ox+p_*(2*i+j % 2), oy+q_*j)] if v.buffer(-1.6).contains(Point(x, y))])
    for m in C: ringen_90(g, m, 1303, [(54, 50.6, 3), (50.6, 47.8, 1.8, GL), (47.8, 45, 2.4)], HOUT, None)
    for s in (-1, 1):
        x = c+s*177; V_80(g, (x-13.4, 1217, x+13.4, 1312), .8, 0, WIT); [V_80(g, (x+d-1.2, 1217, x+d+1.2, 1312), 2, 0, HOUT) for d in (-12.4, 12.4)]
        g.draai(x, 1312, 6.4, [(0, .6), (2, .6), (3, -.4), (8, -1.6), (12, -3.4), (14, -2), (15.4, -3.4), (18, -1), (24, .2), (29, -1), (31, -2.6), (33, -1.8), (35, -2.4), (58, -1.4), (60, -.4), (62, .8), (64, -.4), (66, -2), (86, -3), (88, -1.4), (90, 0), (92, 1), (95, 1.4)], 7, mat=NOTEN); lijst_80(g, x-8.6, x+8.6, 1213, 1219, lijn_90(6, 1.6), 12, HOUT, 1)
        a, b = sorted((c+s*152.4, c+s*256.2)); V_80(g, (a, 1312, b, F), .6, 0, HOUT); lijst_80(g, a-(1.4 if s > 0 else 0), b+(1.4 if s < 0 else 0), 1311.6, 1321, 'r1.6+.6 r2-.2 r1.4+.6 o3+3 r1.6+.6', 1, HOUT); lijst_80(g, a, b, 1330.6, 1339.6, 'r1.4+.6 r1.6-.2 r2+.8 r1.4+.4 r2.4+.6', 0, HOUT); lijst_80(g, a, b, 1434.4, 1441.6, lijn_90(7, 2), 0, HOUT); lijst_80(g, a, b, 1463, F, 'r5+2 r1.4-.6 o2-.6', .4, HOUT)
        [V_80(g, sorted_81(c+s*(p-.8), c+s*(p+.8), 1339, 1464), 1.6, 0, HOUT) for p in (164.6, 191.4, 154)]
        p, q = sorted((c+s*196, c+s*229.4)); [vak_80(g, v, .6, L, HOUT, veld=NOTEN, diep=0) for v, L in (((p, 1343.6, q, 1430.6), 'r2+1.4 r2-.4 r1.4-.6'), ((p, 1445, q, 1460.4), 'r1.6+1.2 r1.4-.4 r1-.5'))]; rand_80(g, (p+7, 1351, q-7, 1423.6), 1.4, .6, 1.2, HOUT); [V_80(g, (u, w, u+4.4, w+4.4), 2.6, 0, HOUT) for u in (p-1, q-3.4) for w in (1342.6, 1427.2)]; rand_80(g, (p+5, 1450.6, q-5, 1454.8), 1, .6, 1, HOUT)
        p, q = sorted((c+s*239.4, c+s*256.2)); [(rand_80(g, d, 2, .6, 1.2, HOUT), V_80(g, d.buffer(-1.8), .9, 0, NOTEN)) for d in (box(p, 1343.6, q, 1430.6), box(p, 1445, q, 1460.4))]
        vak_80(g, (x-10, 1342, x+10, 1431), .6, 'r1.6+1.2 r2-.4 r1.2-.5', HOUT, veld=NOTEN, diep=0); V_80(g, (x-4.4, 1347.6, x+4.4, 1426), 1.4, 0, AHORN); [g.knop(x, y, 4, 'r.8+.8 r.6-.4 k2+1', 1.4, HOUT) for y in (1351, 1368.6, 1387, 1406, 1423)]; vak_80(g, (x-9.6, 1445, x+9.6, 1460.6), .6, 'r1.6+1.2 r1.4-.4 r1-.5', HOUT, veld=NOTEN, diep=0)
        for d, h, r in ((208, 14, 5), (228, 22, 6.4), (249, 15, 5)): y = c+s*d; vaas_80(g, y, 1312, h, r, 7, BL if d != 228 else KOPER, 0); g.samen(lambda: [bloemblad(g, y, 1312-h, 14-abs(k)*1.6, 4.4, 24*k, 1.4, 7, 1, GN) for k in (-2, -1, 0, 1, 2)])
        for q0, q1 in ((152.4, 161.6),): a, b = sorted((c+s*q0, c+s*q1)); V_80(g, (a, 1339, b, 1464), 1, 0, HOUT)
    # de middenpijlers als hermen met een medaillon
    for i, x in enumerate((c-53.5, c+53.5)):
        g.knop(x, 1250, 19, 'r1.6+2 r1.6-.6 r1.4+.8 k3+1.4 r1.4-1.8 r1.2-.4', 1, GL); V_80(g, Point(x, 1250).buffer(11, quad_segs=14), 2.4, 0, BL); borstbeeld_81(g, x, 1248, 6, 8.4, 2, MARMER); [krul(g, x+s*8, 1271, 4, s, 90, 1.7, .34, uit=2, mat=GL) for s in (-1, 1)]; acanthus_80(g, x, 1270, 1288, 14, 2, GL)
        V_80(g, (x-8.4, 1290, x+8.4, 1318), 3, 0, HOUT); g.samen(lambda: [bloemblad(g, x, y, 9, 5, d, 1.4, 3, 1, GL) for y in (1300, 1308) for d in (-26, 0, 26)]); lijst_80(g, x-8.4, x+8.4, 1310, 1320, lijn_90(10, 3), 3, HOUT, 1)
        V_80(g, [(x-9, 1366), (x+9, 1366), (x+5, 1426), (x-5, 1426)], 11, 0, HOUT); K = Klei((x-14, 1318, x+14, 1374), .55); K.bol(x, 1330, 6.4, 8.4, 9).bol(x, 1324, 7, 5.4, 9).bol(x, 1342, 4, 6, 7).bol(x, 1353, 11.6, 10, 8).bol(x-5, 1358, 5, 7, 9.4).bol(x+5, 1358, 5, 7, 9.4).bol(x, 1366, 8.4, 8, 8); K.gezicht(x, 1325, 1338, 5.4); K.klaar(g, 7, HOUT, .3); V_80(g, (x-6, 1326, x+6, 1366), 8, 0, HOUT)
        [steel(g, vloei([(x+s*9, 1352), (x+s*13, 1362), (x+s*10, 1376), (x+s*12, 1390), (x+s*8, 1400)], 5), 2.4, 1.4, 6, 1.6, HOUT) for s in (-1, 1)]; g.samen(lambda: [g.knop(x, y, 2.4, 'r.6+.6 k1.6+1', 11, GL) for y in (1378, 1388, 1398, 1408, 1418)]); lijst_80(g, x-9, x+9, 1424.6, 1441, 'r3+1 r1.4-.4 o4+2.4 r2-.6 t3+.4 h2.6-2', 8, HOUT, 1); V_80(g, (x-10, 1440, x+10, 1465), 11, 0, HOUT); veld_90(g, (x-5.6, 1443.6, x+5.6, 1461.6), 11, HOUT, NOTEN, 'r1.2+1 r1-.5'); V_80(g, (x-11.6, 1464, x+11.6, F), 13, 0, HOUT)
    sw = [(0, 1259), (-16, 1262), (-32, 1273), (-42, 1289), (-45, 1303), (-44, 1313), (-30, 1317), (-14, 1312), (-9, 1300), (-3, 1274)]; been = [(-44, 1312), (0, 1307), (-3, 1330), (-10, 1360), (-19, 1390), (-29, 1412), (-41, 1427), (-45, 1427), (-45, 1360)]; st = [(-45, 1428), (-40, 1429), (-36, 1452), (-33, 1469), (-45, 1469)]
    for m, o in zip(C, gat): doek_90(g, 'been9', m, [been, spiegelbeeld_90(been), st, spiegelbeeld_90(st)], None, o, -10, DOEK, 4.4); doek_90(g, 'strik9', m, [sw, spiegelbeeld_90(sw)], None, o, -6, DOEK, 4.4); K = Klei((m-16, 1257, m+16, 1311), .6); K.op(np.where(K.masker(Polygon([(m-1, 1257.6), (m+1, 1257.6), (m+4, 1274), (m+14, 1306), (m, 1310), (m-14, 1306), (m-4, 1274)])) > 0, 2.4+.7*np.sin((K.Y+.05*(K.X-m)**2)/1.5), 0)); K.klaar(g, -8, DOEK, .3)


def fig_10(g):
    A, B, F, c = 671, 985, 1472, 828; C = (c-100.4, c, c+100.4); Z = (c-150.4, c-50.2, c+50.2, c+150.4); lim = box(A, 0, B, 2000); loges = [(m-43.6, 1195, m+43.6, 1262) for m in C]; deuren = [(m-26.6, 1370, m+26.6, F) for m in (C[0], C[2])]; mond = g.vorm(boogweg_80(c, 14.4, 1460, F)); wand_82(g, (A, 1183, B, F), WIT, [*loges, *deuren, mond]); vloer_80(g, 664, 992, F, 32, NOTEN, diep=42)
    for m in C:
        V_80(g, (m-46, 1169.6, m+46, 1178), 22, 10, WIT); g.tanden(m-45, m+45, 1171, 1175.6, 9, 23, 1, .5, RD); V_80(g, [(m-45, 1170), (m-41, 1166.6), (m+41, 1166.6), (m+45, 1170)], 22, 6, WIT); [V_80(g, [(m+a, 1167), (m+a, 1164), (m+a+2, 1162), (m+b-2, 1162), (m+b, 1164), (m+b, 1167)], 21, 4, WIT) for a, b in ((-37, -23), (-19, 19), (23, 37))]
    lijst_80(g, 682, 2*c-682, 1177, 1186, 'r1.4+.6 r2-.2 r1.4+.6 o3+2.4 r1.4+.6', 6, WIT, 1); V_80(g, (A, 1184.6, B, 1195), 4, 0, BL); rank_90(g, 'band10', (A+.6, 1185.6, B-.6, 1194), 4.4, None, GL, 1, None, None, 1, .45)
    # de loges van de insteekverdieping
    for i, m in enumerate(C):
        v = loges[i]; doorzicht_90(g, (v[0], v[1], v[2], v[3]), 36, RD, 11, GL); V_80(g, (v[0], 1257, v[2], 1262.4), -3, 38, NOTEN); V_80(g, (m-9, 1226, m+9, 1257), -34.6, 36, GL); V_80(g, (m-7.4, 1227.6, m+7.4, 1255.4), -34, 36, GN); ruit_81(g, box(m-7.4, 1227.6, m+7.4, 1255.4), 2.4, 2.4, m, 1241.6, .4, -34, GL, .6); g.samen(lambda: [bol(g, m+s*(13+4.4*k), 1224+3.6*j, 1, 1.1, hoog=.8, uit=-36, mat=GL) for s in (-1, 1) for k in range(6) for j in range(10)])
        V_80(g, (m-43.6, 1194.6, m+43.6, 1201), 1.6, 3, DOEK); g.samen(lambda: [(V_80(g, [(m-43.6+7.9*k+.6, 1200.6), (m-43.6+7.9*(k+1)-.6, 1200.6), (m-43.6+7.9*(k+1)-1.2, 1204.4), (m-43.6+7.9*(k+.5), 1206.6), (m-43.6+7.9*k+1.2, 1204.4)], 1.4, 1, DOEK), bol(g, m-43.6+7.9*(k+.5), 1206.6, 1.2, 1.4, hoog=1.2, uit=.8, mat=GL)) for k in range(11)]); V_80(g, (m-43.6, 1194.8, m+43.6, 1196.8), 2.4, 0, GL)
        s1 = [(-43.6, 1202), (-25, 1202), (-26, 1222), (-31, 1240), (-38, 1256), (-43.6, 1261)]; sw = [(-25, 1203), (25, 1203), (21, 1214), (11, 1221), (0, 1224), (-11, 1221), (-21, 1214)]; doek_90(g, 'loge10', m, [s1, spiegelbeeld_90(s1)], None, box(*v), -6, DOEK, 4); doek_90(g, 'val10', m, [sw], None, box(*v), -10, DOEK, 3.6)
    for x in Z: a, b = max(A, x-6), min(B, x+6); V_80(g, (a, 1195, b, 1262), 2, 0, GR_); g.pilaster(a, b, 1259, 1202, 3, groef=3, diep=.8, mat=GN); lijst_80(g, a, b, 1194, 1202.6, lijn_90(8.4, 2.4), 3, GL, 1); lijst_80(g, a, b, 1258.6, 1263, 'r1.6+1.2 t1.6+.3 h1.2-.8', 3, GL, 1)
    lijst_80(g, A, B, 1261.6, 1271.6, 'r1.6+.6 r3.6-.2 r1.4+.6 o2+1.2 r1.4+.4', 4, WIT, 1); rank_90(g, 'band11', (690, 1271, 2*c-690, 1278.6), 2, RD, GL, 1, None, None, 1, .45); lijst_80(g, 687, 2*c-687, 1278, 1284, lijn_90(6, 1.8), 1, WIT, 1)
    V_80(g, (684, 1283.6, 2*c-684, 1299), 1, 0, BL); snij_80(g, 'fries10', (685, 1284.6, 2*c-685, 1297.6), 1, 1.4, 1, GL, cel=.45); [(V_80(g, (m-16, 1284.6, m+16, 1298), 2.6, 0, WIT), veld_90(g, (m-13, 1287, m+13, 1295.6), 2.6, WIT, RD)) for m in C]; blokband_90(g, (A, B), 1298, 1310, 0, 'r2.6+.6 r1+.5 r2.6+.1 r1.4+.6 o2.4+1.4 r1.4+.4', WIT, [(max(A, x-7), min(B, x+7)) for x in Z], 3)
    # beneden: drie bogen, met deuren aan weerszijden van de schouw
    for i, m in enumerate(C):
        ringen_90(g, m, 1354, [(43.6, 40, 3), (40, 36.6, 1.6), (36.6, 32.4, 2.4, GL), (32.4, 28.4, 1.4)], WIT, None); q = Polygon([(m-28, 1354), *cirkelboog(m, 1354, 28, 180, 0, None, 20)[1:-1], (m+28, 1354)]); V_80(g, q, .5, 0, GN)
        if m == c: relief_82(g, 'boog10m', (m-27, 1328, m+27, 1353), .5, 3.6, MARMER, .4, q.buffer(-1))
        else: ring = Point(m, 1342).buffer(10, quad_segs=14); rank_90(g, f'boog10{i}', (round(m-27, 1), 1326.6, round(m+27, 1), 1353.4), .5, None, GL, 1, q.difference(ring), None, 2, .45); g.knop(m, 1342, 10, 'r1.4+1.8 r1-.4 r1.2-.6 r1-.4', .5, WIT); V_80(g, Point(m, 1342).buffer(6, quad_segs=12), 1.2, 0, GLAS)
        lijst_80(g, m-43.6, m+43.6, 1353.6, 1361, 'r1.6+.6 r1.4-.2 r2+1 r1.8+.6', 0, GR_); lijst_80(g, m-43.6, m+43.6, 1361.6, 1368, lijn_90(6, 1.8), 0, GR_)
        q = box(m-46, 1310, m+46, 1354).difference(Point(m, 1354).buffer(44, quad_segs=24)).intersection(box(A, 0, B, 1353)); [e.area > 12 and V_80(g, e, .5, 0, RD) for e in delen(q)]
    for x in Z:
        a, b = max(A, x-6), min(B, x+6); V_80(g, (a, 1326.6, b, 1433), 4, 0, WIT); V_80(g, (a, 1310, b, 1327.6), 4.4, 0, BL); lijst_80(g, a, b, 1324.6, 1328.6, lijn_90(4, 1.2), 4, GL, 1); g.samen(lambda: [bloemblad(g, (a+b)/2+d, 1324, 11-abs(d)*.6, 4, d*5, 1.4, 4.4, 1, GL) for d in (-3, 0, 3)]); V_80(g, (a+2.4, 1333, b-2.4, 1428), 4.6, 0, RD)
        [V_80(g, sorted_81(x+s*7, x+s*10.4, 1369, 1433), 1.4, 0, WIT) for s in (-1, 1) if A < x+s*7 < B]; p, q = max(A, x-18), min(B, x+18)
        lijst_80(g, p, q, 1432.6, 1442.6, 'r1.6+.6 r2+.4 o3+2 r2+.6 r1.4-.4', 5, GR_, 1); lijst_80(g, p, q, 1442, 1448, lijn_90(6, 1), 4.4, GR_, 1); V_80(g, (p, 1447.6, q, 1463.4), 5, 0, WIT); veld_90(g, (max(p, x-8), 1449.6, min(q, x+8), 1461.4), 5, WIT, GN); lijst_80(g, p, q, 1462.6, F, 'r6+2 r1.4-.6 o2-1', 5, GR_, 1)
    for i, v in enumerate(deuren):
        m = (v[0]+v[2])/2; doorzicht_90(g, v, 40, GL, 11); lijst_80(g, v[0], v[2], 1440, 1452, lijn_90(12, 2), -40, HOUT); V_80(g, (v[0], 1451, v[2], F), -39, 42, HOUT); g.omlijst(v, 'r1.4+1 r1-.4 r1.4+.6 r1-.6', 0, 0, HOUT)
        st = [(-26.6, 1371), (26.6, 1371), (26.6, 1382), (21, 1387), (15, 1379), (8, 1387), (1, 1391), (-6, 1387), (-13, 1379), (-20, 1387), (-26.6, 1382)]; bn = [(-26.6, 1380), (-3, 1388), (-6, 1404), (-12, 1424), (-19, 1442), (-25, 1447), (-26.6, 1440)]; ss = [(-26.6, 1444), (-21, 1449), (-18, 1470), (-26.6, 1471)]; doek_90(g, 'been10', m, [bn, spiegelbeeld_90(bn), ss, spiegelbeeld_90(ss)], None, box(*v), -8, DOEK, 4); doek_90(g, 'val11', m, [st], None, box(*v), -5, GL, 3.4)
    # de schouw met een spiegel in een donkere omlijsting
    V_80(g, (c-28, 1366, c+28, 1434), 4, 0, NOTEN); lijst_80(g, c-29, c+29, 1357, 1368, 'r2+.6 r3+.4 o3+2.4 r2+.8 r1.4+.4', 4, NOTEN, 1); [V_80(g, Polygon([(c+s*28, 1357.6), (c+s*28, 1355.4), (c, 1348.6), (c, 1351.6), (c+s*17, 1357.6)]), 8-.4*(s > 0), 0, NOTEN) for s in (-1, 1)]; q = Polygon([(c-14, 1434), (c-14, 1390), *cirkelboog(c, 1390, 14, 180, 0, None, 16)[1:-1], (c+14, 1390), (c+14, 1434)]); V_80(g, q, 4.6, 0, GLAS); rand_80(g, q.buffer(1.6), 2, 4, 1.8, GL)
    [(V_80(g, sorted_81(c+s*18, c+s*26, 1371, 1431), 5, 0, NOTEN), g.samen(lambda: [bloemblad(g, c+s*22, 1386+9*j, 11, 5, 24*(-1)**j, 1.4, 5, 1, GL) for j in range(5)]), g.knop(c+s*22, 1374.6, 3, 'r.8+.8 k2+1', 5, GL)) for s in (-1, 1)]
    lijst_80(g, c-28.6, c+28.6, 1433, 1442.6, 'r2+.6 o3+3 r3+1.6 r1.6-.4', 7, MARMER, 1); vaas_80(g, c, 1433, 19, 5.4, 8, KOPER, 0); [vaas_80(g, c+s*10, 1433, 9, 2.6, 8, KOPER, 1) for s in (-1, 1)]
    V_80(g, box(c-28, 1442, c+28, F).difference(mond.buffer(.01)).difference(box(c-14.4, 1458, c+14.4, F)), 7, 0, MARMER); g.boog(c, 1460, 14.4, 'r1.4+1.2 o2.4-.8 r1+.4', 7, onder=F, mat=GL); V_80(g, (c-17, 1442, c+17, F), -22, 24, ZW_); [V_80(g, sorted_81(c+s*14.4, c+s*17, 1444, F), -11.6, 24, ZW_) for s in (-1, 1)]; [V_80(g, sorted_81(c+s*21, c+s*26, 1447, 1466), 7.6, 0, GN) for s in (-1, 1)]; [g.draai(c-9+6*k, 1471, 1.6, [(0, 0), (6, .2), (12, -.4)], -6+2*(k % 2), mat=NOTEN) for k in range(4)]


@blad(B_90, 'Wandverdeelingen', (-26, 8), 1559)
def _(b, H):
    g = Gevel(b, H, B_90)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10): f(g)
