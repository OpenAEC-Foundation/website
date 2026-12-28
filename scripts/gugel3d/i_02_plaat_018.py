"""Gugel, plaat I.15: het Jonische hoofdgestel van Priene en een Corinthisch hoofdgestel, schuin van onderen gezien zoals op de plaat."""
from gevel import *
from lijstwerk import *
from i_26_zuilenorden import leeuwenkop
from i_06_bekleedingen import vloei

B_ = '018L'


def fig_1(b, H):
    L = 660

    def maak(v):
        g = Gevel(v, 0); plak = lambda t: v.d.append([N, 1, 0, L, rond(Polygon([(d, -h) for d, h in pad(t)]).buffer(0))])
        sima = '0,0 0,8 S36,62 38,62 38,68 41,68 41,72'; ei_1 = '116,112 V136,136 140,136 140,143'; ei_2 = '244,197 V268,224 272,224 272,231 276,231'; ei_3 = '248,372 250,372 S264,388 266,388 V286,408 290,408'
        plak(f'{sima} 370,72 370,-60 110,20 B70,34,44,26,30,4 24,0')                                        # de gootlijst, van boven uitgehold tot goot
        plak('41,72.6 41,112 50,112 50,107 112,107 112,112 116,112 V136,136 140,136 140,143 370,143 370,72.6')            # de kransplaat met eronder een eierlijst
        plak('140,143.6 140,150 240,150 240,197 370,197 370,143.6'); plak('244,197.6 V268,224 272,224 272,231 276,231 276,362 370,362 370,197.6'); plak('244,362.6 244,372 250,372 S264,388 266,388 V286,408 290,408 290,414 276,414 276,454 370,454 370,362.6')
        for x in range(4, L-10, 50): v.d.append([N, 0, 140, 241, [x, -197, min(x+31, L), -150]])
        p = pad(sima); leeuwen = (165, 500)
        def ranken(k, x):
            for i in range(-1, 15):
                c = 25+i*47.8
                if min(abs(c-l) for l in leeuwen) < 36: continue
                (waaier if i % 2 else lotus)(k, c, 60, 11, 44)
                k.streng([(c, 60), (c+12, 63), (c+24, 58), (c+36, 63), (c+48, 60)], 3, 3.4)
        op_lijst(g, p, L, 9, 63, ranken, van=0, x0=0, cel=.8)
        for x in leeuwen: leeuwenkop(g, x, 34, 1.05, -8)
        op_lijst(g, pad(ei_1), L, 113, 136, lambda k, x: eier(k, range(16, L+30, 29), 113, 136, 29, 5), van=0, x0=0); op_lijst(g, pad(ei_2), L, 199, 224, lambda k, x: eier(k, range(10, L+30, 27), 199, 224, 27, 5), van=0, x0=0)
        op_lijst(g, pad(ei_3), L, 389, 408, lambda k, x: eier(k, range(20, L+30, 27), 389, 408, 27, 4.4), van=0, x0=0)
    stand(b, H, maak, 50, 21, 40, 306)


def putti(k, ax, s, y0):
    """De helft van een vak van de fries: een putto die in een rank overgaat, met een grote en een kleine krul en een halve palmet."""
    V = lambda u, v: (ax+s*u, y0+v); w = lambda *p: vloei([V(*q) for q in p], 5); rol = lambda u, v, r, a0, sl, n=40: [V(u+r*(1-.82*i/n)*math.cos(math.radians(a0+sl*360*i/n)), v+r*(1-.82*i/n)*math.sin(math.radians(a0+sl*360*i/n))) for i in range(n+1)]
    # De rank: van de heup langs de onderkant omhoog in de grote krul, en een zijtak naar de kleine.
    k.streng([*w((58, 70), (72, 98), (96, 116))[:-1], *rol(119, 71, 43, 95, -2.1)], 11, 8, 2, 5); k.streng([*w((146, 108), (172, 96), (196, 77))[:-1], *rol(216, 95, 23, -100, 1.8)], 7.5, 7, 1.5, 4)
    roos(k, *V(119, 71), 13, 6, 9); roos(k, *V(216, 95), 7, 5, 7)
    for *p, b in (((150, 40), (162, 22), (150, 5), 15), ((158, 58), (178, 44), (182, 20), 14), ((130, 114), (156, 124), (184, 122), 13), ((96, 30), (100, 14), (116, 6), 12), ((190, 80), (188, 60), (200, 40), 12), ((224, 118), (232, 126), (242, 127), 9)): k.blad(w(*p), b, 6.6, 0, 1.6, .5)
    for p in (((243, 92), (240, 60), (232, 20)), ((243, 92), (228, 66), (212, 36)), ((243, 92), (245, 50), (245, 8))): k.blad(w(*p), 13, 7.4, 0, 1.8, .6)
    # De putto: hoofd, romp, de armen en een been dat in blad uitloopt.
    k.streng(w((50, 64), (36, 82), (44, 104), (36, 124)), 13, 8, 1, 6).streng(w((66, 24), (68, 44), (57, 68)), 24, 11, 2, 19).streng(w((60, 28), (44, 30), (30, 14)), 9, 9, 2, 6.5).streng(w((74, 30), (88, 40), (84, 56)), 9, 9, 2, 6)
    k.bol(*V(64, 12), 10, 11, 12).bol(*V(57, 14), 4, 5, 13).bult(*V(66, 40), 9, 8, 2).bult(*V(58, 60), 9, 8, 2); [k.bol(*V(64+9*math.cos(a), 10+10*math.sin(a)), 4, 4, 11) for a in (-.6, -1.3, -2., -2.7, 0.2)]
    k.groef(w((66, 30), (63, 48), (58, 58)), 3, 1.6); [k.blad(w((44, 72), (40+e*7, 88), (38+e*17, 104)), 9, 7, 0, 1.6, .5) for e in (-1, 1)]


def vaas(k, ax, y0):
    k.vorm(Polygon([(ax-28, y0+38), (ax+28, y0+38), (ax+19, y0+54), (ax+7, y0+60), (ax+5, y0+70), (ax+14, y0+76), (ax-14, y0+76), (ax-5, y0+70), (ax-7, y0+60), (ax-19, y0+54)]), 8, 7); [k.blad([(ax, y0+40), (ax+e*7, y0+26), (ax+e*13, y0+12)], 9, 7, 0, 1.4, .5) for e in (-2, -1, 0, 1, 2)]
    lofblad(k, ax, y0+78, y0+126, 40, 7)


def fig_2(b, H):
    X, Y = 850, 640

    def maak(v):
        l = Kroon(v, 0, B_, 0, X, Y); l.leg('0,0 0,10 ^6:20,32 ^-6:36,52 36,58 40,58 ^3:40,67 44,67 44,72 46,72 46,108 54,108 54,103 128,103').werk(59, 67, lambda k, x: kralen(k, 44, X, 63, 3.4, 13))
        for c in (270, 640):
            i = len(v.d); leeuwenkop(Gevel(v, 0), c, 33, 1.05, -14)
            if c < Y-60: omhoek(v, i, 0)
        # De kransplaat rust op breede draagsteenen: krullen met een acanthusblad ertegen.
        l.muur(103, 140, 128); plek = range(150, X, 97)
        l.klos('128,103 56,103 S62,108 128,108', [(x-4, min(x+42, X)) for x in plek]).klos('128,108 62,108 B52,110,52,130,66,131 B78,131,80,120,92,122 B108,125,112,140,128,140', [(x, min(x+38, X)) for x in plek], ribben=3, krul=[(65, 120, 9, 1), (116, 130, 9, -1)])
        def loof(g):
            for x in plek:
                if x+38 < X: k = Klei((x, 112, x+38, 142), .8); lofblad(k, x+19, 138, 116, 34, 8); k.klaar(g, -70)
        l.los_(loof)
        for c in (87, *[x+67.5 for x in plek if x+80 < X]): v.d += [[N, 6, *q, [0, -114, 5, -113, 8, -110, 13, -111, 22, -107, 26, -102, 0, -102]] for q in ([(c, 92)] if c == 87 else [(c, 92), (92, c)] if c < Y-20 else [(c, 92)])]
        l.leg('128,140 ^5:142,162 144,162 144,168').werk(141, 162, lambda k, x: eier(k, [130+22.3*i for i in range(34)], 141, 162, 22.3, 5))
        l.leg('148,168 148,204 152,204 ^5:164,224 166,224 166,230 170,230 170,372 168,372', (), [([(v_, 170, v_+13, 202) for v_ in range(138, X-12, 21)], 12)])
        l.werk(205, 224, lambda k, x: [(waterblad(k, 162+18*i, 224, 204, 18, 4)) for i in range(-1, 40)], cel=.8)
        def fries(k, x):
            for ax in (302, 792):
                vaas(k, ax, 236); [putti(k, ax, s, 236) for s in (-1, 1)]
        l.werk(232, 370, fries, cel=1.)
        l.leg('134,372 134,382 ^5:146,400 150,400 ^4:158,416 ^2:158,423 162,423 162,470 ^2:162,479 166,479 166,526').werk(401, 415, lambda k, x: [waterblad(k, 156+15*i, 415, 401, 15, 3.4) for i in range(-1, 48)], cel=.8).werk(416, 423, lambda k, x: kralen(k, 156, X, 419.5, 3, 12)).werk(471, 479, lambda k, x: kralen(k, 160, X, 475, 3.2, 12)).af()
    stand(b, H, maak, -36.7, 15, 350, 806)


@blad(B_, 'Hoofdgestellen op de hoek: Ionische en Corinthische orde', (-16, -4), 1430)
def _(b, H):
    for f in (fig_1, fig_2): f(b, H)
