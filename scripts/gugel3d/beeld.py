"""Koppen, maskers, vleugels en vazen van ronde stukken, op maat van de plaat (zie loof.py voor de afspraken)."""
from loof import *


def kop(g, x, y, h, uit=0, haar='krul', mat=N, baard=0, vrouw=1):
    """Een gezicht van voren; (x, y) is het midden en h de hoogte van haargrens tot kin. `haar`: krul, golf, blad of leeg."""
    B = lambda dx, dy, w, op, neer=None, draai=0, hoog=None, u=0, punt=0: bol(g, x+dx*h, y+dy*h, w*h, op*h, None if neer is None else neer*h, draai, (hoog or min(w, op)*.8)*h, uit+u*h, punt, mat)
    def maak():
        if haar != 'leeg': B(0, -.12, .47, .5, .45, 0, .3)
        B(0, .02, .36, .48, .5, 0, .36, .04); B(0, -.26, .29, .2, .2, 0, .2, .2); B(0, .4, .15, .09, .12, 0, .15, .17)
        for s in (-1, 1):
            B(s*.16, .12, .15, .17, .2, 0, .13, .2); B(s*.16, -.13, .14, .035, .05, s*7, .09, .31); B(s*.155, -.055, .075, .035, .04, 0, .07, .31); B(s*.05, .115, .04, .035, .035, 0, .08, .38); B(s*.37, .02, .06, .11, .13, s*-8, .12, .1)
        B(0, .06, .05, .24, .07, 0, .17, .35); B(0, .22, .115, .022, .025, 0, .06, .36); B(0, .265, .085, .02, .035, 0, .07, .35)
        if haar == 'krul':
            for r, n, w in ((.5, 13, .1), (.4, 10, .1)):
                for i in range(n): a = math.radians(-122+244*i/(n-1)); B(r*.94*math.sin(a), -.12-r*math.cos(a), w, w, w, 0, w*.95, .1+(.5-r)*1.6)
        if haar in ('golf', 'blad'):
            for i in range(7):
                for s in (-1, 1): a = s*(8+20*i); bloemblad(g, x+s*h*(.02+.03*i), y-h*(.46-.012*i*i), h*(.34+.03*i), h*.13, a+s*(62-8*i), h*.12, uit+h*.18, .4, mat)
            if haar == 'golf': [bloemblad(g, x+s*h*.42, y-h*.05+h*.16*i, h*.36, h*.16, 180-s*12, h*.14, uit+h*.02, .4, mat) for i in range(3) for s in (-1, 1)]
        if baard:
            for i in range(9): t = i/4-1; bloemblad(g, x+t*h*.26, y+h*(.36-.16*t*t), h*baard*(1-.3*abs(t)), h*.17, 180-t*26, h*.13, uit+h*.18, .5, mat)
            for s in (-1, 1): bloemblad(g, x+s*h*.02, y+h*.19, h*.24, h*.07, s*112, h*.07, uit+h*.4, .5, mat)
    g.samen(maak)


def vleugel(g, x, y, l, b, kant=1, uit=0, draai=0, mat=N, rijen=3):
    """Een gespreide vleugel vanaf de schouder (x, y): `l` lang en `b` hoog, naar links (-1) of rechts (1), `draai` graden omhoog."""
    def maak():
        d = math.radians(draai); P = lambda u, v: (x+kant*(u*math.cos(d)-v*math.sin(d)), y-u*math.sin(d)-v*math.cos(d)); top = lambda t: (l*t, b*.42*math.sin(math.pi*min(1, t*1.05)**.75)-b*.3*t*t)
        for r in range(rijen):
            n = 9-r; L = b*(1.05, .8, .58)[min(r, 2)]
            for i in range(n):
                t = .08+.88*i/(n-1); u, v = top(t); a = 180-kant*(62*t+6)-kant*draai; bloemblad(g, *P(u, v), L*(.72+.3*t), l/n*(1.25-.15*r), a, b*.1, uit+b*(.02+.1*r), .3, mat)
        steel(g, [P(*top(i/12)) for i in range(13)], b*.1, b*.05, uit+b*.16, 1.1, mat)
    g.samen(maak)


def vaas(g, cx, onder, top, r, uit=0, oren=1, vlam=1, mat=N, plat=0):
    """Een vaas op een voet: peervormig of (plat) een lage schaal, met krullende oren en een vlam."""
    h = onder-top; v = h*.2 if vlam else 0; H = h-v
    def maak():
        q = [(0, r*.55), (H*.05, r*.55), (H*.07, r*.38), (H*.16, r*.2), (H*.2, r*.3), (H*.24, r*.24)]
        q += [(H*.3, r*.3), (H*.42, r*.66), (H*.56, r*.95), (H*.66, r), (H*.76, r*.82), (H*.83, r*.5), (H*.9, r*.44), (H*.93, r*.6), (H, r*.6)] if not plat else [(H*.3, r*.35), (H*.4, r*.78), (H*.5, r*.98), (H*.56, r), (H*.6, r*.84), (H*.68, r*.42), (H*.8, r*.42), (H*.86, r*.62), (H, r*.66)]
        q = [(u, w-r*.55) for u, w in q]; g.draai(cx, onder, r*.55, [*q, (H, -r*.55)], uit, mat=mat)
        for s in (-1, 1) if oren else ():
            if plat: krul(g, cx+s*r*1.14, onder-H*.72, r*.2, s, 270, 1.1, .4, None, uit, mat); steel(g, f'{cx+s*r*.5},{onder-H*.3} B{cx+s*r*1.1},{onder-H*.36},{cx+s*r*1.42},{onder-H*.55},{cx+s*r*1.34},{onder-H*.74}', r*.06, r*.05, uit, 1.2, mat)
            else: steel(g, f'{cx+s*r*.62},{onder-H*.42} B{cx+s*r*1.05},{onder-H*.6},{cx+s*r*1.5},{onder-H*.8},{cx+s*r*1.25},{onder-H*.98}', r*.08, r*.07, uit, 1.2, mat); krul(g, cx+s*r*.98, onder-H*.94, r*.3, s, 20 if s > 0 else 160, 1.2, .3, uit=uit, mat=mat)
        if vlam:
            for dx, l, a in ((0, 1, 4), (-.22, .7, -12), (.24, .74, 14)): bloemblad(g, cx+dx*r, onder-H*.98, v*l*1.1, r*.5, a, r*.3, uit, .8, mat)
    g.samen(maak)


def profielkop(g, x, y, h, kant=1, uit=0, baard=.5, mat=N):
    """Een gezicht van opzij; de neus wijst naar rechts (kant 1) of naar links (-1), h is de hoogte van haargrens tot kin."""
    B = lambda dx, dy, w, op, neer=None, draai=0, hoog=.2, u=0: bol(g, x+kant*dx*h, y+dy*h, w*h, op*h, None if neer is None else neer*h, kant*draai, hoog*h, uit+u*h, 0, mat)
    Q = lambda dx, dy, l, b, a, hoog=.1, u=.12: bloemblad(g, x+kant*dx*h, y+dy*h, l*h, b*h, kant*a, hoog*h, uit+u*h, .4, mat)
    def maak():
        B(-.12, -.12, .36, .4, .42, 0, .3); B(.08, .02, .24, .42, .44, 0, .3); B(.2, -.2, .14, .16, .16, 0, .22); B(.33, .08, .055, .17, .07, -14, .16); B(.37, .13, .06, .045, .045, 0, .12, .02); B(.24, -.08, .12, .035, .05, 10, .3); B(.24, 0, .06, .035, .035, 0, .3); B(.16, .14, .1, .1, .12, 0, .32)
        B(.29, .25, .07, .03, .03, 0, .16); B(.27, .31, .06, .03, .03, 0, .16); B(.2, .42, .11, .09, .1, 0, .2); B(-.12, .03, .06, .11, .13, 0, .1, .24)
        for i in range(8): Q(.2-.09*i, -.42+.012*i*i, .3, .13, -100-14*i, .12, .1)
        for i in range(4): Q(-.2-.04*i, -.12+.12*i, .32, .14, -150-8*i, .12, .16)
        for i in range(6) if baard else (): Q(.24-.09*i, .44-.05*i, baard*(1-.05*i), .15, 176-9*i, .13, .1)
        if baard: Q(.3, .2, .24, .07, -128, .07, .14)
    g.samen(maak)


def tors(g, x, y, h, uit=0, vrouw=1, mat=N):
    """Een romp van voren: y is de onderkant van de kin, h de maat tot de heupen."""
    B = lambda dx, dy, w, op, neer=None, draai=0, hoog=.2, u=0: bol(g, x+dx*h, y+dy*h, w*h, op*h, None if neer is None else neer*h, draai, hoog*h, uit+u*h, 0, mat)
    def maak():
        B(0, .04, .085, .12, .14, 0, .14, .04); B(0, .2, .3, .08, .14, 0, .16); B(0, .32, .215, .16, .3, 0, .2); B(0, .64, .15, .24, .2, 0, .17); B(0, .8, .19, .14, .12, 0, .19); B(0, .95, .235, .15, .12, 0, .2)
        for s in (-1, 1): B(s*.27, .23, .08, .08, .13, -s*16, .13, .02); B(s*.1, .35, .09, .08, .09, 0, .1, .13 if vrouw else .08); B(s*.15, 1.02, .11, .12, .3, 0, .16)
    g.samen(maak)
