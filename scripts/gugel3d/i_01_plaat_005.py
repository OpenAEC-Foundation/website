"""Gugel, plaat I.3: sokkellijsten, van een enkele sprong tot attische voeten met een afgeschuinde hoek."""
from i_01_beeldhouwwerk import *
from i_01_lijsten import SOKKELS_3

B_05, K_05 = '006L', .6256                                                 # de profielen zijn afgelezen van de tweede afdruk
SCHAAL_5 = 1.032


def plek_5(x, y):
    """Van een plek op de tweede afdruk naar dezelfde plek op deze plaat; die scan is groter en ligt iets scheef."""
    return (37.8+1.02987*x-.027786*y+3.7e-6*x*y+1.403e-5*x*x+3.7e-7*y*y, -5.05+.016886*x+1.033408*y+9.87e-6*x*y+1.18e-6*x*x+5.13e-6*y*y)


def voet_5(g, n, X=None, snede=None):
    """Figuur n: het profiel als hoek van een muur, met een afgeschuinde hoek waar de scan die tekent; `snede` is de doorsnede rechts."""
    r = SOKKELS_3[n-1]; p = volg(B_05, r[0], r[1], K_05); R = r[1]*K_05; cx = (min(x for x, _ in p)+R)/2; cy = (p[0][1]+p[-1][1])/2; ux, uy = plek_5(cx, cy)
    f = lambda x, y: (ux+(x-cx)*SCHAAL_5, uy+(y-cy)*SCHAAL_5)
    p = [f(*q) for q in p]; X = X or f(R, 0)[0]
    if len(r) == 2: hoek(g.b, p, X, g.H)
    else:
        y = f(0, r[2]*K_05)[1]; i = next(i for i, q in enumerate(p) if q[1] >= y-.5); onder, boven = p[i:], p[:i+1]
        hoek(g.b, onder, X, g.H, kant=r[3], as_=max(q[0] for q in onder))
        if i: hoek(g.b, boven, X, g.H, voor=min(x for x, _ in onder)-min(x for x, _ in boven))
    if snede: snijvlak(g, snede, X)


def fig_1(g): voet_5(g, 1)
def fig_2(g): voet_5(g, 2)
def fig_3(g): voet_5(g, 3)
def fig_4(g): voet_5(g, 4)
def fig_5(g): voet_5(g, 5)
def fig_6(g): voet_5(g, 6)
def fig_7(g): voet_5(g, 7)
def fig_8(g): voet_5(g, 8)
def fig_9(g): voet_5(g, 9)
def fig_10(g): voet_5(g, 10)
def fig_11(g): voet_5(g, 11, 270, '259,354 259,405 246,408 ^14:202,474 202,493 187,500 187,553')
def fig_12(g): voet_5(g, 12)
def fig_13(g): voet_5(g, 13)
def fig_14(g): voet_5(g, 14)
def fig_15(g): voet_5(g, 15)
def fig_16(g): voet_5(g, 16)
def fig_17(g): voet_5(g, 17, 268, '254,598 254,675 241,681 236,690 244,693 244,701 B244,714,221,724,220,740 B219,748,222,753,226,756 232,757 232,761 217,767 216,820')
def fig_18(g): voet_5(g, 18)
def fig_19(g): voet_5(g, 19)
def fig_20(g): voet_5(g, 20)
def fig_21(g): voet_5(g, 21)
def fig_22(g): voet_5(g, 22)
def fig_23(g): voet_5(g, 23, 262, '247,864 247,920 243,922 ^2:235,933 234,938 B222,940,220,956,233,960 234,963 B222,975,212,990,203,1010 ^3:190,1026 190,1036 181,1040 180,1095')
def fig_24(g): voet_5(g, 24)
def fig_25(g): voet_5(g, 25)
def fig_26(g): voet_5(g, 26)
def fig_27(g): voet_5(g, 27)
def fig_28(g): voet_5(g, 28)
def fig_29(g): voet_5(g, 29, 258, '254,1142 253,1199 248,1200 ^4:236,1213 236,1219 T11:234,1240 234,1244 B222,1252,222,1300,197,1316 197,1326 T18:194,1366 194,1370 175,1382 174,1431')
def fig_30(g): voet_5(g, 30)
def fig_31(g): voet_5(g, 31)
def fig_32(g): voet_5(g, 32)
def fig_33(g): voet_5(g, 33)
def fig_34(g): voet_5(g, 34)


@blad('005L', 'Sokkellijsten: vlakke, holle en ronde voeten', hoogte=1532)
def _(b, H):
    g = Gevel(b, H, '005L')
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18, fig_19, fig_20, fig_21, fig_22, fig_23, fig_24, fig_25, fig_26, fig_27, fig_28, fig_29, fig_30, fig_31, fig_32, fig_33, fig_34): f(g)
