"""Gugel, plaat IV.61: zichtbare kappen, vervolg. Kappen met gedraaide trekbalken, een hal met galerij en gewelfde houten zoldering, tongvormige zolderingen
en twee kappen op uitkragende balken, waarvan een met gotisch snijwerk. De scheef getekende figuren 4 en 7 zijn rechtop gebouwd en daarna gekanteld."""
from i_198_zichtbare_kappen import *

B_199 = '233L'


def kantel_199(g, x0, y0, hoek, doe):
    """Teken rechtop om het punt (0, 0) en zet het `hoek` graden tegen de klok in gekanteld neer op (x0, y0)."""
    c, s = math.cos(math.radians(hoek)), math.sin(math.radians(hoek)); draai_78(g, [c, 0, -s, x0+s*g.H, 0, 1, 0, 0, s, 0, c, g.H-y0-c*g.H], doe)


def draaibalk_199(g, x0, x1, y, r, u=0.):
    """Een ronde, gedraaide trekbalk met ringen bij de einden."""
    L = x1-x0; k = min(L*.2, 22); e = [(0, r*1.3), (2, r*1.3), (3, r*.8), (k*.55, r), (k*.72, r), (k*.76, r*1.25), (k*.95, r*1.25), (k, r)]; stang_78(g, (x0, u, y), (x1, u, y), r, HOUT, e+[(L-a, b) for a, b in e[::-1]])


def lijsten_199(g, x0, x1, u, L, dik=3.):
    """Boven elkaar liggende lijsten op het vlak u: L = [(y0, y1, uitsprong, soort), ...]."""
    for a, b, d, m in L: g.vlak((x0, a, x1, b), u+d, dik-u, m)


def paneel_199(g, x0, y0, x1, y1, u, b=2.2, roos=0.):
    """Een paneel met een donkere lijst en een verhoogd veld, met zo nodig een bladroos."""
    v = box(x0, y0, x1, y1); rand_78(g, v, b, u, 1.6, NOTEN); w = v.buffer(-b-1.4, join_style=2); w.is_empty or g.vlak(w, u+.9, 1-u, HOUT, klein=.1); c, e = (x0+x1)/2, (y0+y1)/2; roos and [bloemblad(g, c, e, roos, roos*.7, a, 1.2, u+.9, .7, HOUT, .4) for a in (45, 135, 225, 315)]


def krul_199(g, x, y, r, s, u, b=1.4, mat=HOUT, a0=0.):
    """Een opliggende krul met anderhalve slag; s = 1 draait rechtsom."""
    slak_78(g, [(x+r*(1-t*.8)*math.cos(a0+s*t*9.4), y+r*(1-t*.8)*math.sin(a0+s*t*9.4)) for t in np.linspace(0, 1, 22)], b, u, 1.1, mat)


# ---- figuur 1 en 4: kappen op een gedraaide trekbalk ----
def fig_1(g):
    c, L = 322., 56.; t = -L-6; R = lambda v: Polygon([(2*c-x, y) for x, y in v]).buffer(0).intersection(box(c, 0, 433, 999))

    def spant():
        s, a = [(126, 263), (313, 181.4), (313, 194), (150, 266), (126, 266)], vloei([(236, 265), (240, 240), (250, 220), (270, 206), (313, 188)], 6)+vloei([(246, 265), (249, 246), (258, 229), (272, 215), (291, 202), (313, 195.6)], 6)[::-1]
        g.vlak(s, 5, 5, HOUT); g.vlak(R(s), 4.6, 4.6, HOUT); g.vlak(Polygon(a).buffer(0), 3.6, 3.6, HOUT); g.vlak(R(a), 3.6, 3.6, HOUT); g.vlak((314, 178, 330, 184), 6, 6, HOUT); g.vlak((311.4, 180, 332.6, 196), 7.6, 7.6, HOUT); gedraaid(g, c, 0, [(8, 196), (8, 215), (9.4, 216), (9.4, 222), (8, 223), (8, 226), (9.4, 227), (9.4, 231), (7, 232.4), (4.6, 243), (4.6, 245), (6.2, 246), (6.2, 248.4), (4.6, 249.4), (5.4, 257), (8, 262), (8, 264)], mat=HOUT)
        g.vlak((108, 265, 157, 284), 7, 7, HOUT); g.vlak([(308, 266), (336, 266), (336, 282), (332, 284), (312, 284), (308, 282)], 8.4, 8.4, HOUT); draaibalk_199(g, 157, 308, 274.4, 5.8); draaibalk_199(g, 336, 440, 274.4, 5.8); pennen_79(g, [(124, 273), (253, 214)], 5.6); pennen_79(g, [(322, 188)], 7.8)
        balk_78(g, (208, 226), (219, 211), 6, 3, -3)
    diep_78(g, (0, L), spant); [gording_78(g, x, y, 12, 13, 8, t, a) for x, y, a in ((117.6, 256.6, -22), (227.6, 211.4, -22), (416.4, 211.4, 22))]; g.vlak((316, 163, 328, 178), 8, -t, HOUT)
    for p, q in (((90, 262), (c, 160)), ((c, 160), (426, 205.8))): dek_78(g, p, q, -10, t, 1.6, 8.6); dek_78(g, p, q, -30, t, 1.4, 9, PAN, op=1.7); dek_78(g, p, q, 9, 6, 1.6, 300, op=0)


def fig_4(g):
    def doe():
        L = 50.; t = -L-6

        def spant():
            leden_79(g, 0, [((-150, 141), (0, 20), 11.4, 'w.')], 4.6)

            def helft(P, s):
                boogbalk_79(g, P, [(-67, 82), (-52, 102), (-33, 116), (-9, 125)], [(-56, 74), (-43, 92), (-26, 105), (-6, 114)], 3.4, 3.4, bies=0); g.vlak((min(P(-178, 0)[0], P(-128, 0)[0]), 132, max(P(-178, 0)[0], P(-128, 0)[0]), 146.4), 6, 6, HOUT); draaibalk_199(g, *((-128, -15) if s > 0 else (15, 128)), 139, 5.4)
            beide_79(g, 0, helft); g.vlak((-6, 18, 6, 42), 6, 6, HOUT); gedraaid(g, 0, 0, [(7.4, 41), (7.4, 45), (6.4, 46), (6.4, 48), (7.4, 49), (7.4, 52), (5, 54), (4.8, 90), (5.4, 98), (7, 100), (7, 103), (5.4, 104), (6.6, 112)], mat=HOUT); g.vlak([(-8, 110), (8, 110), (8, 130), (15, 132), (15, 146), (12, 148), (-12, 148), (-15, 146), (-15, 132), (-8, 130)], 7.4, 7.4, HOUT)
        diep_78(g, (0, L), spant); g.vlak((-6, 4, 6, 18), 7, -t, HOUT)

        def rand(P, s):
            [gording_78(g, *P(-x, y), 13, 13, 7, t, -s*39) for x, y in ((68, 65), (138, 122))]; q = sorted((P(-187, 148), P(0, 0))); dek_78(g, *q, -10, t, 1.6, 9); dek_78(g, *q, -28, t, 1.4, 10, LEI, op=1.7); dek_78(g, *q, 8, 5, 1.6, 400)
            g.vlak(box(*sorted((P(-184, 0)[0], P(-150, 0)[0]))[:1], 146.6, max(P(-184, 0)[0], P(-150, 0)[0]), 152), 7, -t, HOUT); a = sorted((P(-184, 0)[0], P(-154, 0)[0])); muur_78(g, (a[0], 152.4, a[1], 178), 6, t, 5, 7.6)
        beide_79(g, 0, rand)
    kantel_199(g, 133, 316, 41.1, doe)


# ---- figuur 2: een hal met galerijen, doorgesneden tot de as ----
KAP_2 = [(312, 613), (322, 566), (342, 519), (373, 481), (418, 453), (470, 435)]; ZOLDER_2 = [(326, 613), (331, 568), (348, 525), (378, 487), (420, 460), (478, 452)]


def kolom_2(g, x, u):
    """Een kolom onder de galerij: postament, taps voetstuk, gedraaide schacht en kapiteel."""
    gedraaid(g, x, u, [(9, 850), (9, 853), (7, 854), (7, 858), (8.4, 859), (8.4, 863), (6.6, 864), (8, 867), (8, 870), (4.6, 872), (5, 882), (8, 896), (8.6, 901), (6.6, 903), (9, 906), (9, 909), (7, 910), (7, 917), (8.6, 918), (8.6, 922)], mat=HOUT)
    vierkant_(g, x, u, [(9, 921.6), (8.6, 926), (4.6, 957), (7, 958), (7, 963), (5.6, 965), (8.6, 970), (11, 976), (12.4, 978), (12.4, 981), (10, 982)], mat=HOUT); [g.vlak((x-5.2+i*.4, 929+i*4.4, x+5.2-i*.4, 931.4+i*4.4), u+8.6-i*.55, 0-u, NOTEN) for i in range(6)]
    g.vlak((x-10, 982, x+10, 1015), u+10, 10-u, HOUT); paneel_199(g, x-7.4, 985, x+7.4, 1012, u+10, 1.6); vierkant_(g, x, u, [(10, 1014.6), (14, 1017), (14, 1027)], mat=NOTEN)


def zuiltje_2(g, x, u): gedraaid(g, x, u, [(6, 680), (6, 683), (4.4, 684), (4.4, 690), (5.6, 691), (5.6, 694), (3.2, 695), (3, 703), (5, 711), (6.2, 718), (4.6, 723), (6.4, 725), (6.4, 730), (4.4, 732), (5.6, 738), (6.2, 742)], mat=HOUT)


def wand_2_199(g, x0, x1, V, u):
    """De achterwand van een van de beide verdiepingen: staande delen, lijsten, panelen en slingers. V kiest de verdieping (0 boven, 1 onder)."""
    y0, y1 = ((620, 783), (806, 1027))[V]; n = round((x1-x0)/8.2); [g.vlak((x0+(x1-x0)*i/n+.15, y0, x0+(x1-x0)*(i+1)/n-.15, y1), u, 5-u, HOUT) for i in range(n)]
    if V: lijsten_199(g, x0, x1, u, ((806, 811, 7, NOTEN), (811, 816, 5, HOUT), (816, 821, 3.4, NOTEN), (841, 845, 3, NOTEN), (845, 850, 4.4, HOUT), (920, 922, 2, NOTEN), (934, 938, 5, NOTEN), (938, 943, 3.4, HOUT), (943, 947.6, 2.4, NOTEN), (1015, 1027, 4, HOUT), (1015, 1018, 5, NOTEN))); [lijsten_199(g, a, b, u, ((997, 999.6, 11, HOUT), (999.6, 1003, 9, NOTEN))) for a, b in ((x0, min(x1, 320)), (454, x1)) if b-a > 9]; g.tanden(x0+1, x1-1, 816.6, 820.4, round((x1-x0)/6), u+3.4, 1.4, .5, HOUT)
    else: lijsten_199(g, x0, x1, u, ((620, 625, 7, NOTEN), (625, 630, 5, HOUT), (630, 635, 3.4, NOTEN), (643, 647, 4, NOTEN), (647, 651, 3, HOUT), (674.6, 678, 2.4, NOTEN), (697, 700, 2, NOTEN), (702, 706, 5, NOTEN), (706, 710, 3.4, HOUT), (714.6, 718, 2.4, NOTEN), (780, 784, 4, NOTEN)))


def slinger_2(g, x0, x1, y, d, u, n=2):
    """Neerhangende slingers tussen twee punten."""
    for k in range(n): f = d*(1+k)/n; slak_78(g, [(x0+(x1-x0)*t, y+4*f*t*(1-t)) for t in np.linspace(0, 1, 11)], 1.2, u, .9, AHORN)
    g.vlak([(x0-1.6, y-1), (x0+1.6, y-1), (x0+2.4, y+d*.9), (x0, y+d), (x0-2.4, y+d*.9)], u+1, .4-u, NOTEN, klein=.1)


def deur_2(g, u):
    """De dubbele deur beneden met haar halfzuilen en de deur naar de galerij erboven."""
    g.vlak((343, 852, 435, 1018), u+4, 4-u, NOTEN)
    for x in (367, 408.6):
        g.vlak((x-18.6, 858, x+18.6, 1015), u+7, 4-u, HOUT); paneel_199(g, x-15.6, 862, x+15.6, 880, u+7, 1.8, 7); g.vlak([(x-18.6, 888.6), *[(x+18.6*math.cos(a), 888.6-9*math.sin(a)) for a in np.linspace(math.pi, 0, 13)]], u+10.6, 4-u, HOUT); g.vlak((x-19.4, 886.6, x+19.4, 890.4), u+12, 4-u, NOTEN); paneel_199(g, x-15, 891.6, x+15, 899, u+7, 1.4); paneel_199(g, x-15.6, 902, x+15.6, 960, u+7, 1.8)
        ring = Point(x, 922).buffer(11, quad_segs=8); v = unary_union([ring, box(x-11, 922, x+11, 954)]); rand_78(g, v, 2.4, u+8, 2, NOTEN); [bloemblad(g, x, 922, 7.4, 4.6, a, 1.6, u+8, 1, HOUT, .4) for a in range(0, 360, 60)]; gedraaid(g, x, u+9, [(1.8, 930), (3, 932), (1.8, 936), (3.4, 946), (2, 951), (3.6, 954)], mat=HOUT); [krul_199(g, x+s*13.4, 909, 2.6, s, u+8, 1) for s in (-1, 1)]
        lijsten_199(g, x-19, x+19, u, ((962, 967.6, 11, HOUT), (967.6, 970, 9, NOTEN), (979, 983, 10, NOTEN)), 4); paneel_199(g, x-15, 971, x+15, 978.4, u+7, 1.4); paneel_199(g, x-12, 986, x+12, 1012, u+7, 2.4)
    for x in (330, 444):
        gedraaid(g, x, u+7, [(6, 854), (6, 858), (4.6, 859), (4.6, 866), (3.6, 868), (3.4, 878), (5.4, 888), (5.4, 892), (4, 894), (4, 914), (5.4, 916), (5.4, 920), (4.6, 922), (3.6, 945), (5.4, 948)], mat=HOUT); g.vlak((x-8, 948, x+8, 1018), u+12, 4-u, HOUT); paneel_199(g, x-5, 951, x+5, 974, u+12, 1.2); paneel_199(g, x-5, 987, x+5, 1010, u+12, 1.4); lijsten_199(g, x-9.4, x+9.4, u, ((976, 984, 14, NOTEN),), 4); g.vlak((x-9, 848, x+9, 855), u+14, 4-u, NOTEN)
    g.vlak((345, 651, 434, 742), u+5, 4-u, NOTEN); lijsten_199(g, 343, 436, u, ((646, 652, 9, HOUT),), 4)
    for x in (370, 408): g.vlak((x-17, 656, x+17, 742), u+7.4, 4-u, HOUT); paneel_199(g, x-13, 659, x+13, 684, u+7.4, 2.4); paneel_199(g, x-13, 690, x+13, 726, u+7.4, 2.4); paneel_199(g, x-13, 730, x+13, 739, u+7.4, 1.4)


def consoles_2(g, x, u, kanten=(-1, 1)):
    """De gesneden sleutelstukken op een kolom: beneden onder de galerij en boven op de zuiltjes."""
    g.vlak((x-7, 811, x+7, 850), u+9, 8-u, HOUT); [bloemblad(g, x, 818+8*i, 7, 5, 180, 1.8, u+9, 1.2, NOTEN, .4) for i in range(4)]
    for s in kanten: X = lambda w: x+s*w; v = Polygon([(X(7), 817), (X(46), 817), *vloei([(X(45), 821), (X(39), 826), (X(31), 822), (X(26), 828), (X(24), 838), (X(17), 841), (X(13), 849)], 5), (X(7), 850)]).buffer(0); g.vlak(v, u+5, 5-u, HOUT); krul_199(g, X(17), 827, 6.4, s, u+5, 1.6, NOTEN); krul_199(g, X(13.4), 842, 3.4, s, u+5, 1.2, NOTEN); krul_199(g, X(37), 821, 3, s, u+5, 1.2, NOTEN)


def fig_2(g):
    U, W = -96., -150.; t = W-6; e = 561.
    def spant():
        balk_78(g, (90, 598), (e, 189.8), 9.4, 5, -5, 'w.'); g.vlak((451, 273, e, 284), 3.4, 3.4, HOUT); balk_78(g, (311, 509), (516, 281), 10, 4, -4, 'll'); g.vlak((467, 262, 480, 435), 4.6, 4.6, HOUT); g.vlak((271, 422.6, 480, 434.6), 3.4, 3.4, HOUT); g.vlak((297, 413, 309, 613), 4.6, 4.6, HOUT); balk_78(g, (239, 465), (304, 548), 12.6, 3.8, -3.8); pennen_79(g, [(514, 279), (380, 428.6), (239, 466), (303, 545), (279, 428.6), (473.5, 428.6)], 5.4, 1.4); g.vlak((301, 425, 309, 467), 5.4, 5.4, NOTEN)
    diep_78(g, (0, -U), spant); p, q = (85, 590), (e, 177.4); sporen_78(g, p, q, 5, [1.6, -24, -48, -72, -120, -144], 6, 'wl'); dek_78(g, p, q, -62, t, 2, 11); dek_78(g, p, q, -100, t, 2, 13, PAN, op=2.1); dek_78(g, p, q, 5.6, 2, 2, 700); [g.vlak(v, 6, -t, HOUT) for v in ((467, 286, 479.6, 296), (301, 414, 309, 424.6), (126, 567, 136.8, 578))]
    # de gewelfde zoldering: langs de zijde, aan het einde van de hal en het vlakke midden
    P = lambda x, y: (x, y)
    for u in (0, U*.5): i = len(g.b.d); boogbalk_79(g, P, KAP_2, ZOLDER_2, 3.6, 3.6); u and [g.b.d.__setitem__(k, {'g': [g.b.d[k]], 'm': [1, 0, 0, 0, 0, 1, 0, -u, 0, 0, 1, 0]}) for k in range(i, len(g.b.d))]; [gording_78(g, x, y, 7, 7, u+4.4, u-4.4, a, NOTEN) for x, y, a in ((322.6, 564, 75), (344.6, 520, 60), (376, 482, 42), (421, 455, 28))]
    S = vloei(ZOLDER_2, 4)
    for (xa, ya), (xb, yb) in zip(S, S[1:]): l = math.hypot(xb-xa, yb-ya); nx, ny = (yb-ya)/l*1.8, -(xb-xa)/l*1.8; g.vlak([(xa, ya), (xb, yb), (xb+nx, yb+ny), (xa+nx, ya+ny)], -4, -U, HOUT, klein=.1)
    F = lambda y: U+.5*float(np.interp(y, [452, 460, 487, 525, 568, 613], [100, 94, 52, 22, 5, 0])); X = lambda y: float(np.interp(y, [452, 460, 487, 525, 568, 613], [478, 420, 378, 348, 331, 326])); Y = [452, 459, 468, 482, 501, 520, 543, 566, 590, 612]
    for a, b in zip(Y, Y[1:]): x0 = X(b)-2; K = [x0, *[x for x in np.arange(343, 555, 17.4) if x > x0+3], e]; [dwars_78(g, x+.12, z-.12, [(a, F(a)), (b, F(b)), (b, F(b)-2), (a, F(a)-2)]) for x, z in zip(K, K[1:])]
    for y in (482, 520, 565): dwars_78(g, X(y), e, [(y-4, F(y-4)-.4), (y-4, F(y-4)+3), (y+4, F(y+4)+3), (y+4, F(y+4)-.4)], NOTEN); dwars_78(g, X(y), e, [(y-1.6, F(y-1.6)+2), (y-1.6, F(y-1.6)+4), (y+1.6, F(y+1.6)+4), (y+1.6, F(y+1.6)+2)], HOUT)
    for x in (468.6, 478.4): dwars_78(g, x-2.4, x+2.4, [(y, F(y)+4) for y in Y]+[(y, F(y)-.4) for y in Y[::-1]], NOTEN)
    g.vlak((478, 446, e, 452), 3, -U-30, HOUT); g.vlak((478, 452, e, 456), 3.6, 0, NOTEN); lijsten_199(g, 480, e, 0, ((421, 425, 4, HOUT), (430, 434, 3, NOTEN), (434, 441, 2, HOUT), (441, 446, 3.4, NOTEN)), 4); g.tanden(481, e-1, 425.4, 429.8, 15, 1, 2, .5, HOUT); schijf(g, 485.6, 439, [(5, 0), (5, 1.4), (3, 2), (2.6, .6), (0, 1)], 3.4, NOTEN); g.vlak((535, 418, 544, 430), 5, -U-20, HOUT)
    # buitenmuur, vloeren en achterwanden
    muur_78(g, (126, 578.4, 136.8, 1027), 4, t, 5, 5.4); [g.vlak((a, y, 137, y+3), 5, -t, N) for a, y in ((122, 981), (124, 832), (124, 652), (118, 789))]; n = 44; [g.vlak((112+449*i/n+.1, 1027.2, 112+449*(i+1)/n-.1, 1031), 6, -t, HOUT) for i in range(n)]
    n = 16; [g.vlak((137+160*i/n+.1, 783.4, 137+160*(i+1)/n-.1, 786.6), 4, -t, HOUT) for i in range(n)]; g.vlak((137, 799, 295, 806), 3, -t, HOUT); [g.vlak((137, 786.8, 297, 798.8), u+4, 4-u, HOUT) for u in (0, -48, -96, -144)]; g.vlak((137, 613, 297, 620), 3.4, -t, HOUT)
    wand_2_199(g, 137, 318, 0, W); wand_2_199(g, 318, e, 0, W); wand_2_199(g, 137, 318, 1, W); wand_2_199(g, 318, e, 1, W); deur_2(g, W)
    [paneel_199(g, a, 723, a+24, 773, W, 3.4) for a in (144.6, 177, 209.6, 242, 272, 513)]; paneel_199(g, 543, 723, e, 773, W, 3.4); [slinger_2(g, a, a+32, 652, 30, W) for a in (140, 172, 204, 236, 268)]; [slinger_2(g, a, b, 652, 30, W) for a, b in ((440, 470), (500, 540))]
    [paneel_199(g, a, 822.6, b, 840.4, W, 1.6, 6.4) for a, b in ((146, 170), (180, 208), (218, 246), (256, 284), (340, 365), (376, 403), (416, 440), (524, 552))]; [slinger_2(g, a, a+42, 852, 46, W) for a in (170, 212, 252)]; [slinger_2(g, a, b, 852, 46, W) for a, b in ((140, 170), (484, 524), (524, 560))]
    # de galerij aan het einde van de hal: vloerlijst, balustrade, zuiltjes en bogen
    lijsten_199(g, 297, e, U, ((784, 787, 7, NOTEN), (787, 791, 5.4, HOUT), (791, 794, 6.4, NOTEN), (794, 803, 2.6, HOUT), (803, 810, 1.4, HOUT), (810, 818, .4, NOTEN)), -W); [g.vlak(Point(x, 794).buffer(4.6, quad_segs=5).intersection(box(0, 794, 999, 820)), U+4.4, -U, HOUT, klein=.1) for x in np.arange(324, 558, 11.8)]; g.tanden(320, e-1, 803.4, 808.4, 34, U+1.4, 2, .5, HOUT); [g.vlak(Point(x, 810).buffer(4.8, quad_segs=5).intersection(box(0, 810, 999, 820)), U+3, -U, HOUT, klein=.1) for x in np.arange(324, 558, 11.8)]
    lijsten_199(g, 297, e, U, ((742, 745, 5, NOTEN), (745, 749, 3.6, HOUT), (749, 751, 4.4, NOTEN), (780, 784, 4, HOUT)), 4); B = [(1.6, 751), (3, 752), (1.6, 754), (1.4, 758), (3.4, 765), (1.6, 768), (3.2, 769), (3.2, 771), (1.4, 773), (2.6, 778), (3.2, 780.6)]; [gedraaid(g, x, U, B, mat=HOUT) for x in np.arange(330, 560, 9.94) if min(abs(x-k) for k in (302, 318, 461, 486)) > 6]
    for x in (302.6, 318, 461, 486): vierkant_(g, x, U, [(5.4, 751), (3.6, 756), (5, 764), (3.4, 770), (5.4, 780.6)], mat=HOUT); zuiltje_2(g, x, U)
    arc = lambda a, b, y0, y1: Polygon([(a, y1), *[((a+b)/2+(b-a)/2*math.cos(w), y1-(y1-y0)*math.sin(w)**.86) for w in np.linspace(math.pi, 0, 25)], (b, y1), (b, 690), (a, 690)]); G = [arc(327, 452, 629, 670), arc(495, 627, 629, 670)]; v = box(297, 628, e, 670).difference(unary_union(G)); [g.vlak(d, U+3, 5-U, HOUT) for d in delen(v)]
    for a in G: w = a.buffer(3, join_style=1).difference(a).intersection(v); [g.vlak(d, U+4.6, -U, NOTEN, klein=.1) for d in delen(w)]
    g.vlak((465, 628, 479, 670), U+6, 5-U, NOTEN); [g.vlak([(472, y-6), (475.6, y), (472, y+6), (468.4, y)], U+7, -U, HOUT, klein=.1) for y in (636, 649, 662)]; [krul_199(g, x, y, r, s, U+3, 1.2, NOTEN) for x, y, r, s in ((459, 636, 4, 1), (459, 648, 4, -1), (459, 660, 4, 1), (486, 636, 4, -1), (486, 648, 4, 1), (486, 660, 4, -1), (444, 636, 4.6, 1), (502, 636, 4.6, -1), (320, 636, 4, 1), (320, 648, 4, -1), (320, 660, 4, 1), (336, 636, 4.6, -1))]
    for a, b in ((445, 501), (297, 338)): g.vlak([(a, 670), (b, 670), (b-3, 674), (b-10, 677), (b-13, 680), (a+13 if a > 300 else a, 680), (a+10 if a > 300 else a, 677), (a+3 if a > 300 else a, 674)], U+6, 6-U, HOUT)
    lijsten_199(g, 297, e, U, ((611, 614, 8, NOTEN), (614, 620, 5.4, HOUT), (620, 624, 7, NOTEN), (624, 628, 5, HOUT)), 6); kolom_2(g, 471, U); consoles_2(g, 471, U); kolom_2(g, 300, U); consoles_2(g, 300, U, (1,))
    # de zijgalerij, die van voren naar achteren loopt
    kolom_2(g, 300, 0); consoles_2(g, 300, 0, (1,)); zuiltje_2(g, 302.6, 0); zuiltje_2(g, 318, 0); g.vlak((294, 786, 318, 811), 3, -U, HOUT); g.vlak((296, 742, 310, 750), 4, -U, HOUT); g.vlak((297, 780, 309, 785.8), 4, -U, NOTEN); [gedraaid(g, 303, u, B, mat=HOUT) for u in np.arange(-10, U+8, -10)]; vierkant_(g, 303, 0, [(5.4, 751), (3.6, 756), (5, 764), (3.4, 770), (5.4, 780.6)], mat=HOUT); vierkant_(g, 318, 0, [(5.4, 742), (5.4, 751), (3.6, 756), (5, 764), (3.4, 770), (5.4, 786)], mat=HOUT)
    g.vlak((297, 628, 311, 670), 5, 5, HOUT); [g.vlak((299.4, y, 308.6, y+3), 6, 0, NOTEN) for y in range(632, 668, 6)]; g.vlak((312, 628, 328, 670), 4, 4, HOUT); [krul_199(g, 320, y, 4, s, 4, 1.2, NOTEN) for y, s in ((636, 1), (648, -1), (660, 1))]; g.vlak((297, 613, 311, 628), 6, -U, HOUT); g.vlak([(311, 614), (346, 614), (338, 620), (340, 626), (311, 628)], 4.4, 4.4, HOUT); g.vlak([(297, 670), (338, 670), (335, 674), (328, 677), (325, 680), (297, 680)], 5, 5, HOUT)


# ---- figuur 3: hoge kap met een gebogen zoldering ----
BUI_3 = [(644, 236), (672, 272), (700, 312), (728, 356), (750, 398), (768, 440), (782, 480), (788, 505)]; BIN_3 = [(640, 250), (662, 277), (688, 314), (715, 360), (738, 404), (755, 445), (767, 480), (773, 505)]


def fig_3(g):
    c, L = 638., 64.; t = -L-6; P = lambda x, y: (x, y); k = 313/174

    def spant():
        balk_78(g, (644, 199), (799, 494), 11, 4.4, -4.4, 'lw'); balk_78(g, (610, 226), (633, 197), 9, 4, -4); boogbalk_79(g, P, BUI_3, BIN_3, 5, 5, bies=1.6); g.vlak((632.6, 200, 643.4, 262), 6, 6, HOUT); [g.vlak((x, 206, x+1.6, 244), 6.8, -5, NOTEN, klein=.1) for x in (635, 639.6)]; g.vlak((630, 243, 646, 247), 7.4, 7.4, NOTEN); g.vlak((627, 262, 650, 269), 8, 8, NOTEN); balk_78(g, (796, 468), (830, 503), 6, 3.6, -3.6, '.w')
        for x, y in ((691, 306), (749, 402)): g.vlak([(x-14, y+4), (x-6, y+2), (x-2, y-4), (x+2, y+6), (x-4, y+8), (x-2, y+13), (x-6, y+14), (x-9, y+8)], 6.6, 6.6, NOTEN)
        for x, y in ((808, 512), (832, 512)): g.vlak((x+3, 503, x+13, 523), 4, 4, HOUT)
    diep_78(g, (0, L), spant); g.vlak((632.6, 190, 643.4, 200), 7, -t, HOUT); [gording_78(g, x, y, 12, 11, 7, t, 61) for x, y in ((699, 303), (757, 400))]
    S = vloei(BUI_3, 3)
    for (xa, ya), (xb, yb) in zip(S, S[1:]): l = math.hypot(xb-xa, yb-ya); nx, ny = (yb-ya)/l*2, -(xb-xa)/l*2; g.vlak([(xa, ya), (xb, yb), (xb+nx, yb+ny), (xa+nx, ya+ny)], -14, -t, HOUT, klein=.1); g.vlak([(xa, ya), (xb, yb), (xb+nx, yb+ny), (xa+nx, ya+ny)], 5.6, -1, NOTEN, klein=.1)
    for p, q in (((c, 177), (814, 493)), ((607, 225), (c, 177))): sporen_78(g, p, q, 6, [3.6, -16, -32, -48], 4, 'l.'); dek_78(g, p, q, -26, t, 1.8, 9); dek_78(g, p, q, -44, t, 1.6, 9, LEI, op=1.9); dek_78(g, p, q, 5.6, 2, 1.8, 700)
    dek_78(g, (814, 493), (832, 501), -26, t, 1.8, 9); g.vlak([(738, 505), (801, 505), (801, 514), (746, 514), (743, 511), (738, 510)], 7, -t, NOTEN); g.vlak((772, 505.2, 800, 508), 8, -t, HOUT); A, B = vloei([(778, 514), (797, 523), (808, 541), (812, 566)], 5), vloei([(770, 514), (789, 525), (802, 543), (805, 566)], 5); g.vlak(Polygon(A+B[::-1]).buffer(0), 5, 5, HOUT); [g.vlak([a, b, (b[0]+2, b[1]-.4), (a[0]+2, a[1]-1.2)], -5.2, -t, HOUT, klein=.1) for a, b in zip(A, A[1:])]
    g.vlak((808.6, 520, 817, 612), 4, -t, HOUT); [g.vlak((807, y, 818, y+3), 5.6, -t, NOTEN) for y in (532, 564, 572)]; g.vlak([(790, 588), (816, 588), (816, 597), (798, 597), (796, 593), (790, 593)], 7, -t, NOTEN); g.vlak((800, 523, 850, 527), 6, -t, HOUT); muur_78(g, (818.4, 527.4, 846, 612), 4, t, 6, 9.4); g.vlak([(829, 499.6), (849, 502), (856, 512), (854, 514), (847, 505), (829, 502.4)], 6, -t, LOOD)


def fig_3a(g):
    """Een travee van binnen gezien: de zoldering buigt naar boven toe naar de kijker."""
    F = lambda y: 4-.6*float(np.interp(y, [y for _, y in BIN_3], [x-638 for x, _ in BIN_3])); U = 4-.6*172; Y = [250, 268, 287, 306, 326, 346, 366, 386, 406, 426, 446, 466, 486, 504]; x0, x1 = 881, 1012; X = [x0, *np.arange(893, 1003, 9.7), x1]
    for a, b in zip(X, X[1:]): dwars_78(g, a+.12, b-.12, [(y, F(y)-8) for y in Y]+[(y, F(y)-10) for y in Y[::-1]]); g.vlak((a+.12, 190, b-.12, 250), F(250)-8, 10-F(250), HOUT)
    [dwars_78(g, x-2.6, x+2.6, [(y, F(y)-4) for y in Y]+[(y, F(y)-8.4) for y in Y[::-1]], HOUT) for x in (916, 936, 955, 974.6)]
    for x in (897.6, 994.6):
        dwars_78(g, x-4.8, x+4.8, [(y, F(y)+3) for y in Y]+[(y, F(y)-9) for y in Y[::-1]]); [dwars_78(g, x+a-.7, x+a+.7, [(y, F(y)+3.6) for y in Y]+[(y, F(y)+2) for y in Y[::-1]], NOTEN) for a in (-2.4, 2.4)]; g.vlak((x-4.8, 188, x+4.8, 250), 8, 8, HOUT); [g.vlak((x+a, y, x+a+2, y+11), 8.8, -6, NOTEN, klein=.1) for y in (192, 229) for a in (-3, 1)]; g.vlak((x-8, 244, x+8, 249), 10, 9, NOTEN)
        for y in (306, 406): dwars_78(g, x-3.6, x+3.6, [(y, F(y)+2), (y, F(y)+9), (y+8, F(y+8)+6), (y+13, F(y+13)+3), (y+13, F(y+13)+1)], NOTEN)
    ring = Point(946, 252).buffer(44, quad_segs=14); v = box(902.6, 189, 989.6, 250).difference(ring); [g.vlak(d, 4, 4, HOUT) for d in delen(v)]; [g.vlak(d, 6, 5, NOTEN, klein=.1) for r in (45, 50) for d in delen(Point(946, 252).buffer(r+2.6, quad_segs=14).difference(Point(946, 252).buffer(r, quad_segs=14)).intersection(box(902.6, 189, 989.6, 250)))]; g.vlak((x0, 186, x1, 189), 9, 9, LEI)
    for y in (300, 399): dwars_78(g, x0, x1, [(y-6, F(y-6)-6), (y-6, F(y-6)+5), (y+6, F(y+6)+6), (y+6, F(y+6)-6)]); [dwars_78(g, x0, x1, [(y+a, F(y+a)+4), (y+a, F(y+a)+7), (y+a+2, F(y+a+2)+7), (y+a+2, F(y+a+2)+4)], NOTEN) for a in (-5, 3)]
    lijsten_199(g, x0, x1, U, ((503, 507, 24, NOTEN), (507, 511, 21, HOUT), (511, 514, 19, NOTEN), (514, 519, 12, HOUT), (519, 523, 10, NOTEN), (523, 527, 8, HOUT), (527, 530, 7, NOTEN), (530, 548, 1, HOUT), (548, 550, 7, NOTEN), (550, 553.6, 5, HOUT)), 5); g.tanden(x0+1, x1-1, 514.4, 518.4, 20, U+12, 2, .5, HOUT)
    for x in (922, 968): [bloemblad(g, x, 539, 7.4, 5, a, 1.6, U+1, 1, HOUT, .4) for a in range(0, 360, 60)]; [krul_199(g, x+s*13, 539, 5, s, U+1, 1.4, HOUT, math.pi if s > 0 else 0) for s in (-1, 1)]
    for x in (897.6, 994.6): g.vlak((x-4.6, 503, x+4.6, 562), U+26 if x < 900 else U+26, -U, HOUT); [g.vlak((x+a, 531, x+a+1.4, 560), U+26.8, -U-20, NOTEN, klein=.1) for a in (-3, 1.6)]
    P = lambda x, y: (x, y); boog = [(0, 554), (9, 556), (22, 566), (29, 580), (32, 588)]
    for x, s, k in ((962, 1, 1), (1027, -1, .55), (930, -1, 1)): Q = [(x+s*a, y) for a, y in boog]; w = Polygon(vloei([(x, 550.6), *Q], 1)+[(x+s*32, 550.6)]).buffer(0).intersection(box(x0, 0, x1, 999)); [g.vlak(d, U+4, -U, HOUT) for d in delen(w)]
    g.vlak((990, 562, 999.4, 584), U+26, -U, HOUT); vierkant_(g, 994.6, U+14, [(6, 584), (7, 586), (4, 589), (5, 592), (3, 595)], mat=NOTEN)


# ---- figuur 5: tongvormige zoldering onder een steile kap ----
def fig_5(g):
    L = 52.; t = -L-6; P = lambda x, y: (x, y)

    def spant():
        balk_78(g, (640, 534), (777, 745), 6.4, 4, -4, 'lw'); balk_78(g, (620, 561), (636, 534), 6.4, 4, -4, 'll'); balk_78(g, (640, 540), (656, 562), 4, 3, -3); balk_78(g, (621, 562), (636, 540), 4, 3, -3); g.vlak((620, 563, 657, 569.6), 4.6, 4.6, HOUT); g.vlak((620, 574, 662, 578), 3, 3, HOUT); balk_78(g, (650, 576), (683, 604), 5, 3.4, -3.4); g.vlak((620, 613, 699, 619.4), 4.6, 4.6, HOUT); g.vlak((655, 632, 708, 637), 3.4, 3.4, HOUT); g.vlak((699.6, 613, 704, 634), 3, 3, HOUT); g.vlak((634, 610, 642, 638), 5.6, 5.6, HOUT); g.vlak((632.6, 621, 643.4, 625), 6.4, 6.4, NOTEN); g.vlak([(690, 637), (700, 637), (697, 642), (693, 642)], 4.4, 4.4, NOTEN)
        boogbalk_79(g, P, [(620, 623), (640, 623), (666, 628), (691, 640), (713, 658), (733, 684), (749, 714), (757, 746)], [(620, 630.4), (640, 630.4), (663, 635), (686, 647), (706, 665), (725, 690), (740, 718), (749, 748)], 4, 4); g.vlak((620, 750.4, 770, 762), 5, 5, HOUT); g.vlak((620, 760, 770, 762.6), 5.8, 5.8, NOTEN); balk_78(g, (752, 728), (768, 748), 4, 3, -3); pennen_79(g, [(652, 576), (696, 616), (702, 634)], 4.8, 1)
    diep_78(g, (0, L), spant); [g.vlak(v, 5.4, -t, HOUT) for v in ((634, 529, 642, 537), (653, 556, 660, 563), (684, 606, 691, 613), (760, 743, 775, 750))]; p, q = (638, 524), (786, 751); sporen_78(g, p, q, 4.6, [3.2, -13, -26, -39], 3.4, 'lw'); dek_78(g, p, q, -20, t, 1.4, 6.4); dek_78(g, p, q, -36, t, 1.2, 7, LEI, op=1.5); dek_78(g, p, q, 5, 2, 1.4, 400); dek_78(g, (619, 552), p, -20, t, 1.4, 6.4); dek_78(g, (619, 552), p, 5, 2, 1.4, 400)
    S = vloei([(620, 621.6), (640, 621.6), (667, 626.8), (692, 638.8), (714, 657), (734, 683), (750, 713), (758.4, 746)], 3)
    for (xa, ya), (xb, yb) in zip(S, S[1:]): l = math.hypot(xb-xa, yb-ya); nx, ny = (yb-ya)/l*1.4, -(xb-xa)/l*1.4; l > .1 and g.vlak([(xa, ya), (xb, yb), (xb+nx, yb+ny), (xa+nx, ya+ny)], -8, -t, HOUT, klein=.1)
    g.vlak([(758, 750.4), (777, 750.4), (777, 757), (766, 757), (764, 754), (758, 753)], 6, -t, N); muur_78(g, (770.4, 757.2, 792, 790), 5, t, 5, 7); g.vlak([(777, 747), (788, 750), (788, 754), (777, 757)], 6, -t, N)


# ---- figuur 6: kap op uitkragende balken, op grote schaal ----
def fig_6(g):
    e, L = 992., 92.; t = -L-8; R = lambda x, o=0.: 1006-.99*(x-602)+o; P = lambda x, y: (x, y)

    def spant():
        balk_78(g, (609.4, 1007), (e, R(e, 8)), 11, 5, -5, 'wl'); balk_78(g, (631.6, 1007), (983.4, R(983.4, 30)), 15, 6.6, -6.6, 'wl'); g.vlak((983, R(983, 26), e, 862), 7.4, 7.4, HOUT); g.vlak((984.4, 664, 985.8, 840), 8, -6, NOTEN, klein=.1); g.vlak((778, 862, e, 877), 8.4, 8.4, HOUT); g.vlak((806, 876, 951, 881), 9, 9, NOTEN); g.vlak([(e, 877), (962, 877), (964, 882), (972, 884), (968, 889), (978, 890), (980, 894), (e, 894)], 10, 10, HOUT); g.vlak((962, 877, e, 879.6), 11, 11, NOTEN)
        g.vlak([(806, 877), (806, 880), (791, 880), (791, 890), (784, 890), (782, 897), (772, 898), (766, 891), (772, 877)], 7.4, 7.4, HOUT); boogbalk_79(g, P, [(752, 882), (726, 906), (705, 938), (694, 972), (688, 1007)], [(777, 893), (749, 912), (726, 938), (710, 968), (703, 1007)], 5.4, 5.4, bies=2); g.vlak([(602, 1008), (717, 1008), (714, 1012), (718, 1017), (714, 1022), (712, 1027.4), (602, 1027.4)], 8.4, 8.4, HOUT); [g.vlak((606, y, 712, y+1.2), 9, -7, NOTEN, klein=.1) for y in (1012, 1023)]
        boogbalk_79(g, P, [(684, 1028), (660, 1040), (636, 1070), (623, 1108), (616, 1148), (614, 1178)], [(702, 1034), (677, 1054), (655, 1084), (639, 1120), (631, 1152), (629, 1178)], 5.4, 5.4, bies=2); g.vlak([(684, 1027.6), (704, 1027.6), (701, 1034), (696, 1037), (698, 1044), (690, 1048), (680, 1044)], 7, 7, HOUT); g.vlak((613, 1045, 628.6, 1178), 4.4, 4.4, HOUT); g.vlak([(612.4, 1178.6), (639, 1178.6), (636, 1186), (638, 1191), (632, 1195), (634, 1203), (626, 1206), (627, 1216), (620, 1222), (621, 1231), (612.4, 1236)], 9, 9, N); pennen_79(g, [(660, 1017), (700, 1017), (800, 869), (756, 875), (690, 940)], 8.6, 1.6)
    diep_78(g, (0, L), spant); p, q = (602, 1006), (e, 620); sporen_78(g, (p[0], p[1]+1), (q[0], q[1]+1), 11, [-24, -46, -68], 7, 'wl'); dek_78(g, p, q, -34, t, 2.4, 14); dek_78(g, p, q, -60, t, 2, 15, PAN, op=2.5); dek_78(g, p, q, 6.6, 2, 2.4, 800)
    n = 16; [g.vlak((770+222*i/n+.12, 842.6, 770+222*(i+1)/n-.12, 846), 6, -t, HOUT) for i in range(n)]; [g.vlak((x-5, 846.2, x+5, 861.8), 7, -t, HOUT) for x in (797, 852.6, 907.6, 962)]
    for a, b in zip((1056, 1097, 1138, 1178, 1205, 1236), (1097, 1138, 1178, 1205, 1236, 1250)):
        g.vlak((566, a+.4, 612, b-.4), 10, 30, N); u = -30.8
        while u > t+2: l = max(t, u-44); g.vlak((566, a+.4, 612, b-.4), u, -l-.8, N); u = l
    g.vlak([(566, 1028), (629, 1028), (629, 1040), (618, 1044), (612, 1055.6), (566, 1055.6), (566, 1052), (560, 1048), (563, 1041), (566, 1040)], 11, -t, N); g.vlak([(565, 1006), (569, 1006), (571, 1024.6), (602, 1024.6), (602, 1027.6), (567, 1027.6)], 11, -t, LOOD)


# ---- figuur 7: schaarspant boven een puntvormig tongewelf ----
def fig_7(g):
    def doe():
        L = 48.; t = -L-6; bu, bi = [(0, 93), (-30, 107), (-63, 137), (-86, 171), (-101, 207)], [(0, 112), (-27, 125), (-54, 149), (-73, 180), (-85, 213)]

        def spant():
            leden_79(g, 0, [((-113, 171), (0, 18.4), 8, 'w.'), ((-19, 53.6), (102, 158), 7.6)], 4)

            def helft(P, s):
                boogbalk_79(g, P, bu, bi, 3.4, 3.4); m = [((a+c)/2, (b+d)/2) for (a, b), (c, d) in zip(bu, bi)]; [g.vlak(d_, 4.2, 1, NOTEN, klein=.1) for d_ in delen(LineString([P(*q) for q in vloei(m, 9)]).buffer(1.1, cap_style=2))]
                a, b = P(-49, 112), P(-60, 100.6); stang_78(g, (a[0], 0, a[1]), (b[0], 0, b[1]), 2.4, HOUT, [(0, 3.4), (3, 3.4), (4, 2), (7, 2.8), (8.6, 3.6), (10, 2.4), (15.8, 3.4)]); aan_79(g, P, [(-6, 80), (-20, 88), (-24, 101), (-8, 92)], 2, 2); aan_79(g, P, [(-98, 158), (-124, 158), (-124, 170), (-92, 170)], 5, 5)
            beide_79(g, 0, helft); v = Polygon([(-25, 53), (0, 20), (25, 53), (0, 74)]); opengewerkt_79(g, v, [Point(0, 48).buffer(15, quad_segs=7)], 2.6, 2.6); g.vlak((-5, 8, 5, 24), 5, 5, HOUT)
        diep_78(g, (0, L), spant); g.vlak((-4, 5, 4, 14), 6, -t, HOUT)

        def rand(P, s):
            [gording_78(g, *P(-x, y), 8, 8, 5.4, t, -s*52.4) for x, y in ((27.7, 44.6), (58.6, 84.8), (88.6, 123.8), (114, 158))]; q = sorted((P(-129, 167.7), P(0, 0))); sporen_78(g, *q, 4, [3.4, -12, -24, -36], 3); dek_78(g, *q, -18, t, 1.4, 7.4); dek_78(g, *q, -34, t, 1.2, 8, LEI, op=1.5); dek_78(g, *q, 5, 2, 1.4, 400)
            S = [P(x, y-.4) for x, y in vloei(bu, 4)]
            for (xa, ya), (xb, yb) in zip(S, S[1:]): l = math.hypot(xb-xa, yb-ya); nx, ny = (yb-ya)/l*s*1.5, -(xb-xa)/l*s*1.5; g.vlak([(xa, ya), (xb, yb), (xb-nx, yb-ny), (xa-nx, ya-ny)], -6, -t, HOUT, klein=.1)
            a = sorted((P(-126, 0)[0], P(-103, 0)[0])); g.vlak((a[0], 170.2, a[1], 176), 5.6, -t, HOUT); muur_78(g, (a[0], 176.2, a[1], 200), 5, t, 5, 7.6)
        beide_79(g, 0, rand)
    kantel_199(g, 83, 1055, 47.7, doe)


# ---- figuur 8: gotische kap op uitkragende balken ----
def fig_8(g):
    c, L = 373., 84.; t = -L-8; k = 1.146; R = lambda x, o=0.: 1070+k*(c-x)+o; bu, bi = [(206, 1375), (208, 1345), (215, 1318), (233, 1298), (263, 1284), (305, 1273), (345, 1267), (c, 1265)], [(216, 1375), (218, 1350), (226, 1326), (243, 1307), (270, 1294), (310, 1283), (345, 1278), (c, 1276)]

    def spant():
        leden_79(g, c, [((127, R(127, 20)), (c, R(c, 20)), 14, 'wl')], 6)
        for x0, x1, L_ in ((306, 440, ((1171, 1175, 7, NOTEN), (1175, 1182, 5.4, HOUT), (1182, 1186.6, 7, NOTEN))), (232, 514, ((1240, 1243, 6, NOTEN), (1243, 1253, 5, HOUT))), (219, 527, ((1253, 1256, 7.4, NOTEN), (1256, 1262, 5.4, HOUT), (1262, 1267, 7, NOTEN)))): [g.vlak((x0, a, x1, b), d, d, m) for a, b, d, m in L_]
        v = Polygon([(c, 1101), (318, 1171), (428, 1171)]); tracering_7(g, v, [(328, 341), (344, 358), (365.6, 380.4), (388, 402), (405, 418)], lambda x: 1130+.9*abs(x-c)*.62, 1168, 3, 3, True, 2.4); v = Polygon([(307, 1186.6), (439, 1186.6), (487, 1240), (259, 1240)]); tracering_7(g, v, [(c-8.8+23.6*i, c+8.8+23.6*i) for i in range(-4, 5)], lambda x: 1198+max(0, abs(x-c)-78)*1.1, 1236, 3, 3, True, 2.4); g.tanden(311, 435, 1187, 1192, 22, 3, 1.6, .5, NOTEN)

        def helft(P, s):
            boogbalk_79(g, P, bu, bi, 5, 5, bies=1.4); m = [((a+c_)/2, (b+d)/2) for (a, b), (c_, d) in zip(bu, bi)]; [g.vlak(d, 6, 0, NOTEN, klein=.1) for d in delen(LineString([P(*q) for q in vloei(m, 9)]).buffer(1, cap_style=2))]
            v = Polygon([P(*q) for q in [(207, 1267), (330, 1267), *vloei(bu, 7)[::-1][16:-8], (207, 1336)]]).buffer(0); v = max(delen(v), key=lambda e: e.area); x, y = P(222, 1284); opengewerkt_79(g, v, [e for e in (pas_79(x, y, 9.4, 3, math.pi/2), Polygon([P(236, 1272), P(284, 1272), P(258, 1280), P(240, 1286)])) if e.within(v)], 2.4, 2.4)
            X = P(202, 0)[0]; aan_79(g, P, [(197, 1281), (207, 1270), (207, 1301), (197, 1301)], 6, 6); gedraaid(g, X, 0, [(5, 1300), (6.4, 1302), (6.4, 1305), (4.4, 1307), (4.6, 1330), (5.4, 1340), (6.8, 1343), (6.8, 1347), (4.6, 1350), (5.4, 1358), (7.6, 1366), (8.4, 1372)], mat=HOUT); boogbalk_79(g, P, [(199, 1318), (181, 1338), (158, 1372)], [(204, 1330), (192, 1346), (173, 1372)], 3.6, 3.6)
            aan_79(g, P, [(100, 1372), (230, 1372), (229, 1379), (223, 1383), (225, 1389), (217, 1394), (213, 1400), (100, 1400)], 6.4, 6.4); [aan_79(g, P, [(104, y), (e, y), (e, y+2), (104, y+2)], 7.4, -5, NOTEN) for y, e in ((1374, 229), (1384, 222), (1392, 216))]; X = P(196.6, 0)[0]; g.vlak((X-5, 1400, X+5, 1438), 5.4, 5.4, HOUT); [g.vlak((X+a, 1402, X+a+1.2, 1436), 6.2, -4, NOTEN, klein=.1) for a in (-3, 1.8)]; gedraaid(g, X, 0, [(9, 1436), (12, 1438), (12, 1441), (9.4, 1443), (11, 1447), (11, 1450), (7.6, 1452), (8, 1456), (5, 1461), (1, 1467)], mat=HOUT)
            boogbalk_79(g, P, [(103, 1446), (106, 1426), (118, 1412), (140, 1404), (192, 1401)], [(116, 1453), (119, 1437), (128, 1425), (147, 1417), (192, 1414)], 5, 5, bies=1.4); aan_79(g, P, [(102.6, 1400), (140, 1400), (118, 1411), (106, 1425), (102.6, 1444)], 2.4, 2.4); aan_79(g, P, [(103, 1442), (117, 1442), (117, 1484), (103, 1484)], 5, 5); X = P(110, 0)[0]; s < 0 and g.vlak([(644, 1484), (618, 1484), (623, 1491), (616, 1498), (620, 1505), (628, 1509), (630, 1520), (644, 1520)], 9, 9, N); s > 0 and gedraaid(g, X, 0, [(8.6, 1483), (8.6, 1486), (7, 1488), (11.6, 1493), (11.6, 1498), (7.6, 1501), (7, 1508), (3.4, 1512), (1, 1517)], mat=HOUT); pennen_79(g, [P(214, 1386), P(134, 1386)], 7, 1.4)
        beide_79(g, c, helft); g.vlak((c-5, 1080, c+5, 1108), 6.6, 6.6, HOUT)
    diep_78(g, (0, L), spant); g.vlak((c-5, 1072, c+5, 1082), 7, -t, HOUT)

    def rand(P, s):
        q = sorted((P(88, R(88)), P(c, R(c)))); sporen_78(g, *q, 6, [4.6, *(-15-13.4*i for i in range(6))], 4, 'wl'); dek_78(g, *q, t*.45, t, 1.6, 8.4); dek_78(g, *q, t*.7, t, 1.4, 10, LEI, op=1.7); dek_78(g, *q, 7, 2, 1.6, 900)
        for x, y in ((290, 1178), (183, 1299), (134, 1346)): g.vlak([P(*w) for w in ((x-7, y+3), (x+3, y-9), (x+7, y-4), (x+4, y+1), (x+8, y+5), (x+2, y+8), (x-2, y+6))], 8, -t, HOUT)
        aan_79(g, P, [(95, 1384), (118, 1371), (118, 1400), (102, 1405), (95, 1402)], 8, -t, HOUT)
    beide_79(g, c, rand)
    # links een gepleisterde muur, rechts de zware muur van bergsteen in doorsnede
    g.vlak((98, 1405.6, 102.4, 1530), -9, -t, WIT); y = 1452.4; i = 0
    while y < 1519:
        b = min(1520, y+17); X = [636, 636+(23 if i % 2 else 46), 705]; [g.vlak((a+.3, y+.3, e-.3, b-.3), 6, -t, N) for a, e in zip(X, X[1:])]; y = b; i += 1
    g.vlak([(636, 1417.4), (681, 1417.4), (690, 1424), (699, 1433), (713, 1439), (707, 1447), (705, 1452), (636, 1452)], 6.6, -t, N); [g.vlak(v, 7, -t, HOUT) for v in ((644, 1396, 661, 1407), (644, 1407.4, 682, 1417))]; g.vlak([(664, 1374), (692, 1380), (690, 1388), (682, 1394), (682, 1417), (661.4, 1407), (661.4, 1394)], 6, -t, N); g.vlak([(665, 1373.6), (665, 1323), (680, 1311), (685, 1319), (681, 1325), (681, 1376)], 5, -t, N)


def fig_8a(g):
    """Een travee van het dakvlak van binnen gezien; het vlak helt naar boven toe naar de kijker en de diepte is ingekort."""
    x0, x1, e = 761., 1011., 886.; M = lambda x: 2*e-x; u0, u1 = 0., -126.; f = lambda y: u0+(y-1066)/309*(u1-u0)

    def vlak():
        n = 25; [g.vlak((x0, 1080+295*i/n+.12, x1, 1080+295*(i+1)/n-.12), -4.4, 6, HOUT) for i in range(n)]; [g.vlak((x-4, 1080, x+4, 1375), 0, 4.8, HOUT) for x in (780+23.66*i for i in range(10))]
        for a, b in ((1172, 1187), (1291, 1306)): g.vlak((x0, a, x1, b), 8, 2, HOUT); [g.vlak((x0, y, x1, y+2), 9, -6, NOTEN, klein=.1) for y in (a+2, b-5)]
        g.vlak((x0, 1347, x1, 1352), 9, 2, NOTEN)
        for L, blad_ in (([(761, 1102), (771, 1118), (789, 1130), (812, 1137), (835, 1138), (862, 1149), (886, 1171)], (811, 1130, 10)), ([(762, 1237), (784, 1231), (799, 1216), (811, 1198), (824, 1186)], (804, 1211, 118)), ([(762, 1239), (786, 1243), (802, 1258), (812, 1276), (824, 1291)], (804, 1248, 62)), ([(774, 1353), (800, 1338), (832, 1331), (862, 1322), (886, 1308)], (812, 1330, 10)), ([(768, 1375), (776, 1362), (790, 1354), (808, 1350)], None)):
            for h in (lambda x: x, M): boog_7(g, [(h(x), y) for x, y in L], 11, 4, 0); blad_ and bloemblad(g, h(blad_[0]), blad_[1]+4, 9, 6, blad_[2] if h(1) == 1 else -blad_[2], 1.8, 3, 1.2, HOUT, .4)
    schuin_78(g, 1066, u0, 1375, u1, vlak); g.vlak((x0-34, 1064, 1026, 1067.6), 5, 8, LEI); [g.vlak((x-4, 1068, x+4, 1079.6), 5, 6, HOUT) for x in (780+23.66*i for i in range(10))]
    for x, a, b in ((747.4, 9, 9), (1018.6, 9, 7.4)):
        # het spant van opzij: makelaar, spantbeen en de liggers die de diepte in lopen
        g.vlak([(x-a-3, 1068), (x+b+(4 if x < 900 else 0), 1068), (x+b, 1082), (x+b, 1100), (x+b-5, 1110), (x-a+5, 1110), (x-a, 1100), (x-a, 1082)], 8, 8, HOUT); g.vlak((x-a+2, 1110, x+b-2, 1266), 5, 5, HOUT); [g.vlak((x+w, 1112, x+w+1.6, 1236), 6, -3, NOTEN, klein=.1) for w in (-4.4, -.8, 2.8)]; dwars_78(g, x-a+1, x+b-1, [(1067, 4), (1067, -12), (1375, f(1375)-8), (1375, f(1375)+12)])
        for p, q, d in ((1172, 1187, 2.4), (1240, 1267, 5)): g.vlak((x-a-(d if x < 900 else 0), p, x+b+(d if x < 900 else 0), q), 7, -f(q), HOUT); g.vlak((x-a-(d if x < 900 else 0)-1, p+4, x+b+(d if x < 900 else 0)+1, p+7), 8, -f(q), NOTEN)
        g.vlak([(x-14, 1254), (x+(14 if x < 900 else b), 1254), (x+b-1, 1272), (x+b-3, 1280), (x-a+3, 1280), (x-a+1, 1272)], 9, -4, HOUT); U = f(1375)+58; g.vlak((x-a+1, 1268, x+b-1, 1375), U+5, 5-U, HOUT); [g.vlak((x+w, 1282, x+w+1.6, 1372), U+6, -U-3, NOTEN, klein=.1) for w in (-4.4, -.8, 2.8)]
        g.vlak((x-a, 1374, x+b, 1402), U+14, -f(1375)+6, HOUT); g.vlak((x-a+2, 1402, x+b-2, 1440), U+5, 5-U, HOUT); gedraaid(g, x, U, [(8, 1438), (11, 1440), (11, 1444), (8, 1446), (8.6, 1454), (6, 1462), (1.4, 1470)], mat=HOUT); w = f(1375)+4; g.vlak((x-a-2, 1402, x+b, 1484), w+5, 5-w, HOUT); [g.vlak((x+z, 1404, x+z+1.6, 1482), w+6, -w, NOTEN, klein=.1) for z in (-8.4, 5.4)]
        if x < 900: gedraaid(g, x, w, [(12, 1483), (15, 1485), (15, 1489), (12, 1491), (17, 1496), (17, 1500), (12, 1504), (8, 1508), (4.4, 1512), (1, 1518)], mat=HOUT)
        else: g.vlak([(1026, 1484), (1003, 1484), (1003, 1489), (1008, 1492), (1002, 1498), (1002, 1503), (1010, 1507), (1018, 1514), (1026, 1520)], w+8, 8-w, HOUT)
    w = f(1375); lijsten_199(g, 716, 1026, w, ((1375, 1379, 8, NOTEN), (1379, 1386, 5, HOUT), (1386, 1390, 6.6, NOTEN), (1390, 1398, 4, HOUT), (1398, 1402, 6, NOTEN)), 8)


@blad(B_199, 'Zichtbare kappen', (-24, 8), 1603)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_3a, fig_4, fig_5, fig_6, fig_7, fig_8, fig_8a): f(g)
