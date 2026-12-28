"""Gugel, plaat I.20: versierde hoofdlijsten, antiek en modern, met leeuwenkoppen, guirlandes, palmetten en frontons."""
from gevel import *
from lijstwerk import *
from loof import krul
from scan import beeldwerk
from i_26_zuilenorden import leeuwenkop
from i_06_bekleedingen import vloei

B_ = '023L'


def bloem_(g, x, y, r, uit, n=8):
    """Een losse rozet met twee kransen bladen."""
    k = Klei((x-r-1, y-r-1, x+r+1, y+r+1), max(.5, r/28)); roos(k, x, y, r, n, r*.32, .2)
    if r > 10: roos(k, x, y, r*.62, n-2, r*.5, .34)
    k.klaar(g, uit)


def palmtop(g, x, voet, b, h, uit, krul=1):
    """Een antefix: zeven omkrullende bladen boven twee krullen, met een klein blad aan de voet."""
    top = voet-h; k = Klei((x-b/2-3, top-2, x+b/2+3, voet+1), .7); y = voet-h*(.42 if krul else .16)
    for i in (0, 6, 1, 5, 2, 4, 3):
        t = i/3-1; a = math.radians(t*(108 if krul else 96)); l = h*(.58 if krul else .84)*(1-.3*abs(t)**1.4); e = (x+l*.92*math.sin(a), y-l*math.cos(a)+(h*.06 if abs(t) > .9 else 0)); k.blad([(x+t*2, y), (x+l*.6*math.sin(a*.8), y-l*.62*math.cos(a*.8)), e], b*.2, 7, 0, 2, .7).bol(*e, b*.075, b*.075, 7.6)
    if krul:
        for s in (-1, 1):
            k.streng([(x+s*b*.05, voet-h*.46), (x+s*b*.36, voet-h*.4)]+[(x+s*(b*.25+b*.22*(1-.75*i/24)*math.cos(math.pi*.35-i/24*2.6*math.pi)), voet-h*.22-b*.22*(1-.75*i/24)*math.sin(math.pi*.35-i/24*2.6*math.pi)) for i in range(25)], b*.085, 6.4).bol(x+s*b*.25, voet-h*.22, 2, 2, 8)
            k.blad([(x+s*b*.3, voet), (x+s*b*.46, voet-h*.04), (x+s*b*.52, voet-h*.16)], b*.12, 5, 0, 1, .5)
        k.blad([(x, voet), (x, voet-h*.22)], b*.16, 6, 0, 1, .5)
    else: k.bol(x, voet-h*.1, b*.14, h*.1, 7)
    k.klaar(g, uit)


def festoen(g, u):
    """De fries van fig. 2: leeuwenkop, vruchtenslinger, een hangende tros en gevlochten linten."""
    leeuwenkop(g, 666, 310, .76, u); k = Klei((615, 283, 812, 379), .8)
    for w in ('672,326 B692,324,692,341,706,341 B722,334,696,310,703,298 B716,286,740,292,730,312 B720,326,708,336,730,352', '740,352 B764,336,752,326,744,310 B732,290,764,288,771,302 B772,316,756,330,768,341 B782,338,778,324,798,324'): p = pad(w); k.streng(p, 6, 4.6, 1); k.groef(p[1:-1], 1.8, 1.8)
    boog = lambda t: (672+t*128, 332+(1-(2*t-1)**2)*36); trossen = [([boog(i/40) for i in range(41)], lambda t: 7+9*math.sin(math.pi*t)), ([(616+42*t, 352-28*math.sin(t*math.pi/2)) for t in (i/12 for i in range(13))], lambda t: 7+3*t), ([(666, 340+36*t) for t in (i/12 for i in range(13))], lambda t: 7+13*math.sin(math.pi*min(1, t*.62+.14)))]
    for weg, br in trossen:
        L = LineString(weg); n = max(6, int(L.length/6.2))
        for i in range(n):                                       # om en om bladeren opzij en vruchten in het midden
            t = (i+.5)/n; q, e = L.interpolate(t, True), L.interpolate(min(1, t+.02), True); f = L.interpolate(max(0, t-.02), True); dx, dy = e.x-f.x, e.y-f.y; l = math.hypot(dx, dy); dx, dy = dx/l, dy/l; b = br(t)
            for s in (-1, 1): k.blad([(q.x, q.y), (q.x+dx*b*.35-s*dy*b*.42, q.y+dy*b*.35+s*dx*b*.42), (q.x+dx*b*.5-s*dy*b*.72, q.y+dy*b*.5+s*dx*b*.72)], b*.42, 7, 1, 1.6, .5)
        for i in range(n):
            t = (i+.5)/n; q = L.interpolate(t, True); b = br(t); r = b*(.27, .33, .22)[i % 3]; k.bol(q.x, q.y+(-.18, .16, .02)[i % 3]*b, r, r, 12+b*.18)
    k.bol(801, 331, 7, 7, 8); k.klaar(g, u)


def schildwerk(g, u):
    """Een rozet en een blad op het schild."""
    k = Klei((842, 306, 924, 357), .8); roos(k, 866, 331, 16, 8, 6, .2); roos(k, 866, 331, 9, 6, 9, .34)
    k.streng(pad('886,350 B890,332,896,320,908,313 923,316'), 3, 4).streng(pad('888,312 B896,330,904,346,923,350'), 3, 4)
    for *p, b in (((892, 334), (898, 322), (892, 311), 11), ((896, 326), (908, 326), (918, 320), 11), ((898, 336), (912, 334), (922, 330), 11), ((900, 340), (908, 346), (904, 354), 10)): k.blad(p, b, 6, 0, 1.6, .5)
    k.klaar(g, u)


def rankvak(g, x0, x1, y0, y1, u, s):
    """Een vak met twee tegengestelde acanthuskrullen uit één kelk; s = -1 keert het om."""
    m, h, w = (x0+x1)/2, y1-y0, x1-x0; k = Klei((x0, y0, x1, y1), .7); X = lambda q: m+s*(q-.5)*w; Y = lambda v: y0+v*h; r = h*.36
    for cx, cy, o in ((.27, .46, 1), (.74, .54, -1)):
        c = [(X(cx)+s*o*r*(1-.8*i/30)*math.cos(math.pi*1.1-i/30*2.5*math.pi), Y(cy)+o*r*(1-.8*i/30)*math.sin(math.pi*1.1-i/30*2.5*math.pi)) for i in range(31)]
        k.streng(c, 5.4, 6, 1, 3); roos(k, X(cx), Y(cy), r*.42, 6, 6.4)
        for i, l in ((3, .5), (7, .56), (11, .5), (15, .44)):
            q, e = c[i], c[i+1]; dx, dy = e[0]-q[0], e[1]-q[1]; d = math.hypot(dx, dy); a, b = q[0]-X(cx), q[1]-Y(cy); n = math.hypot(a, b); k.blad([q, (q[0]+a/n*r*l*.6+dx/d*4, q[1]+b/n*r*l*.6+dy/d*4), (q[0]+a/n*r*l+dx/d*10, q[1]+b/n*r*l+dy/d*10)], r*.42, 5.4, 0, 1.6, .5)
    k.streng(vloei([(X(.02), Y(.94)), (X(.3), Y(.9)), (X(.5), Y(.5)), (X(.7), Y(.1)), (X(.98), Y(.06))], 6), 5, 6.4, 1.4)
    for p in (((.5, .5), (.44, .24), (.5, .04)), ((.5, .5), (.56, .76), (.5, .96)), ((.03, .5), (.05, .2), (.02, .04)), ((.97, .5), (.95, .8), (.98, .96))): k.blad(vloei([(X(a), Y(b)) for a, b in p], 4), 8, 5.6, 0, 1.6, .5)
    k.klaar(g, u)


def lauwerkrans(g, x, y, r, u):
    """Een lauwerkrans van drie rijen overlappende bladen met een lint onder."""
    k = Klei((x-r-9, y-r-9, x+r+9, y+r+9), .6); k.streng([(x+r*math.cos(a), y+r*math.sin(a)) for a in (i*math.pi/20 for i in range(41))], 9, 6, 2)
    for i in range(22):
        for s, d in ((-1, 5.6), (1, 5.6), (0, 0)):
            a = -math.pi/2+(1 if i % 2 else -1)*(i//2*2+1.2)*math.pi/22.5; w = 1 if i % 2 else -1; f = lambda t, e: (x+(r+e)*math.cos(a-w*t), y+(r+e)*math.sin(a-w*t)); k.blad([f(-.1, 0), f(.06, s*d*.8), f(.2, s*d)], 5, 8.6 if s else 10, 2, 1.4, .5)
    [k.streng([(x+s*r*.12, y+r-5), (x+s*r*.17, y+r+6)], 2.4, 11, 4) for s in (-1, 1)]; k.klaar(g, u)


def palmfries(k, kant):
    """Palmetten op krullen, om en om met een kelk van lange bladen."""
    for c in range(105, 440, 122):
        for i in (0, 8, 1, 7, 2, 6, 3, 5, 4): t = i/4-1; a = math.radians(t*104); l = 30*(1-.36*abs(t)**1.6); k.blad([(c+t*2, 618), (c+l*.55*math.sin(a*.8), 618-l*.6*math.cos(a*.8)), (c+l*math.sin(a), 618-l*math.cos(a))], 7, 6, 0, 1.4, .6)
        for s in (-1, 1): k.streng([(c+s*44, 586), (c+s*33, 594), (c+s*28, 610), (c+s*24, 624)]+[(c+s*(14+9*(1-.75*i/18)*math.cos(i/18*2.4*math.pi)), 625+8*(1-.75*i/18)*math.sin(i/18*2.4*math.pi)) for i in range(19)], 4, 6, 1); k.blad([(c+s*2, 634), (c+s*5, 626), (c+s*3, 618)], 5, 5, 0, 1, .5)
        k.bol(c, 620, 4.4, 3.6, 7); d = c+61
        for q, h in ((0, 48), (-9, 44), (9, 44), (-18, 38), (18, 38)): k.blad([(d+q*.35, 634), (d+q*.7, 612), (d+q*1.15, 634-h)], 8, 6 if q else 7, 0, 1.6, .6)
        for s in (-1, 1): k.streng([(d+s*4, 634), (d+s*15, 624), (d+s*21, 604), (d+s*27, 588)], 3, 5)


def fig_1(b, H):
    # Dorische lijst met rozetten en antefixen.
    g = Gevel(b, H)
    l = Kroon(b, H, B_, 63, 391, 328); l.leg('63,118 63,120 S80,137 80,139 H85,148 85,174 92,174 94,168 124,163 125,168 H132,181 150,181 150,200 152,203 R162,218 163,219', (), [([(v, 184, v+10, 200) for v in [149.5+14.35*i for i in range(17)] if v < 382], 14)])
    l.muur(219, 291, 171).leg('163,291 154,291 154,296 V163,306 163,392')
    def een(w):
        for a, e, c in ((163, 253, 207), (277, 366, 322)):
            v = (a+5, 221, e-5, 285); w.vlak((a, 219, e, 291), -100, 109, N, [v]); w.omlijst(v, 'r3-3 r3-3', -100, 1); w.vlak(v, -106, 108); w.knop(c, 252, 31, 't4+2 r4 t4+2 r1-5 r1', -103); w.knop(c, 252, 21, 'r1', -104.5); bloem_(w, c, 252, 20, -103.6)
        w.omlijst((258, 222, 271, 285), 'r2+2 r1-1', -108, 1); w.omlijst((372, 222, 387, 285), 'r2+2 r1-1', -108, 1)
        w.vlak((163, 326, 391, 368), -98, 101); [w.vlak((x+(y % 3), y, x+7, y+4), -96.8, 98) for y in range(328, 365, 7) for x in range(166+(y % 5), 384, 11)]
    l.los_(een).af()
    def ante(w):
        for x in (207, 322): w.vlak((x-27, 108, x+27, 119), -20, 60); w.vlak(Polygon([(x-22, 109), (x-17, 84), (x-24, 66), (x-14, 50), (x, 43), (x+14, 50), (x+24, 66), (x+17, 84), (x+22, 109)]), -30, 40); palmtop(w, x, 109, 44, 46, -29.6)
    i = len(b.d); ante(g); omhoek(b, i, 63, 330)
    # De terugliggende borstwering boven de lijst, met een eigen kleine kroon.
    v = Bouw(); hoek(v, profiel(B_, '141,4 141,8 ~146,13 147,31 ~152,33 ~160,40 163,46 163,117.5', 290), 290, H, 150); b.d.append({'g': v.d, 'm': [1, 0, 0, 0, 0, 1, 0, 78, 0, 0, 1, 0]})


def fig_2(b, H):
    # Consoles met bladwerk en een fries met koppen, slingers en een schild.
    g = Gevel(b, H)
    l = Kroon(b, H, B_, 459, 923, 420); l.leg('459,119 459,121 S481,143 484,146 H492,156 492,169 578,169').muur(169, 235, 578); P = [(579, 614), (718, 754), (858, 894)]
    l.klos('578,169 517,169 H523,175 578,175', [(a-6, e+6) for a, e in P]).klos('578,175 540,175 B520,175,518,197,540,204 B556,208,572,212,575,222 578,235', P, ribben=3, krul=[(541, 188, 13, 1), (567, 227, 8, -1)], sier=('blad', 177, 205, 522))
    l.leg('578,235 566,235 566,240 569,241 H576,256 589,256 589,262 R605,276 607,277 H614,290 614,375 600,375 600,384 606,388 H614,400 614,430')
    l.los_(lambda w: [w.omlijst(v, 'r3+3 r3-2 r2-2', -119, 1) for v in ((625, 185, 709, 224), (764, 185, 848, 224), (904, 185, 940, 224))]).af(); u = -155; festoen(g, u)
    def schild(w):
        w.vlak(Polygon([(806, 302), (822, 312), (838, 300), (838, 366), (822, 348), (806, 360)]), u+3, 160); w.omlijst((825, 299, 960, 366), 'r3+3 r2-2', u, 1); w.knop(801, 331, 10, 't6+3 r3-2 k3+2', u)
        for y, k in ((302, 1), (360, -1)): krul(w, 831, y, 8, k, 0, 1.3, .3, uit=u+3)
        w.lijst([(923, 356), *cirkelboog(866, 331, 25, 270, 90), (923, 306)], 'r3+3 r2-2', u); schildwerk(w, u)
    w = Bouw(); w.X = 923; schild(Gevel(w, H)); b.d += w.d


def fig_3(b, H):
    # Liggende consoles met cassetten, tanden en een ornamentfries met krans.
    l = Kroon(b, H, B_, 1016, 1382, 366); l.leg('1016,118 1016,121 S1034,143 1037,146 H1043,156 1043,168 1104,168').muur(168, 200, 1104); P = [(1104, 1125), (1179, 1202), (1257, 1278), (1334, 1356)]
    l.klos('1104,168 1057,168 1058,171 H1065,176 1104,176', [(a-6, e+7) for a, e in P]).klos('1104,176 1060,176 1057,182 B1070,181,1076,198,1090,198 1104,197', P, ribben=3, krul=[(1090, 186, 9, -1)]).los_(lambda w: [w.omlijst(v, 'r3+3 r2-2', -89, 1) for v in ((1132, 178, 1172, 198), (1209, 178, 1250, 198), (1286, 178, 1326, 198), (1363, 178, 1395, 198))])
    l.leg('1104,200 1112,205 1122,205 1122,219 V1129,232 1129,304 1113,304 1113,308 H1122,317 1122,322 1124,322 1124,334 1126,334 1126,347 1129,350 1129,396', (), [([(1122+13.05*i, 207, 1130+13.05*i, 219) for i in range(20)], 9)])
    l.los_(lambda w: [w.vlak((1129, 232, 1382, 304), -109, 112, N, [(1141, 245, 1226, 289), (1306, 245, 1390, 289)]), w.omlijst((1139, 242, 1229, 292), 'r3+2', -109, 1), w.omlijst((1303, 242, 1390, 292), 'r3+2', -109, 1), w.knop(1266, 268, 40, 'r4+3 r4-2 r6', -110), rankvak(w, 1142, 1225, 246, 288, -109, 1), rankvak(w, 1307, 1389, 246, 288, -109, -1), lauwerkrans(w, 1266, 268, 21.5, -107)]).af()


def fig_4(b, H):
    # Leeuwenkoppen, dubbele klossen, tanden en een palmettenfries.
    l = Kroon(b, H, B_, 36, 390, 354); l.leg('36,428 36,440 47,440 47,457 38,457 38,461 B45,476,52,478,54,484 H60,492 60,508 118,508').muur(508, 537, 118); P = [(156, 180), (238, 262), (320, 344)]
    l.klos('118,508 68,508 68,511 H76,519 118,519', [(a-8, e+8) for a, e in P]).klos('118,519 76,519 76,529 118,529', P).klos('118,529 79,529 79,537 118,537', [(a+2.5, e-2.5) for a, e in P])
    l.leg('118,537 122,537 122,541 V134,552 134,554 146,554 146,568 149,568 R157,581 B158,600,152,622,154,635 146,635 146,638 H157,647 159,650 159,678', (), [([(146+16.8*i, 555, 156+16.8*i, 567) for i in range(15)], 11)])
    l.werk(583, 635, palmfries, cel=.8)
    l.los_(lambda w: [w.boog(208, 460, 24, 'r3+4 r3-2 r3+4', -8, 175, 5), w.knop(208, 460, 24, 'r2', -12), leeuwenkop(w, 208, 463, .78, -6)]).af()
    i = len(b.d); leeuwenkop(Gevel(b, H), 150, 463, .78, -6); omhoek(b, i, 36); del b.d[i]


def fig_5(b, H):
    # Consoles met gleuven onder een sterk uitkragende lijst.
    l = Kroon(b, H, B_, 501, 918, 417); l.leg('501,455 501,464 506,465 506,471 502,472 502,476 S512,497 512,505 H519,516 521,518 521,540 596,540').muur(540, 638, 596); P = [(612, 648), (688, 724), (764, 800), (840, 876), (916, 918)]
    l.klos('596,540 545,540 545,545 H549,550 549,553 551,555 596,555', [(a-7, min(918, e+7)) for a, e in P]).klos('596,555 551,555 551,577 559,577 559,583 596,583', P).klos('596,583 559,583 H596,613 596,638 604,638 604,583', P, ribben=3, inzet=4).leg('596,638 588,638 588,643 V593,656 593,664 601,664 H608,675 611,677 611,703').af()


def fig_6(b, H):
    # Houten kroonlijst, van onderen langs de gootrand gezien zoals op de plaat: gesneden sparrenkoppen met een krul en een hangende knop.
    L = 470

    def maak(v):
        plak = lambda mat, t, x0=0, x1=L: v.d.append([mat, 1, x0, x1, rond(Polygon([(d, -h) for d, h in pad(t)]).buffer(0))])
        plak(HOUT, '0,0 0,7 S15,26 15,30 21,30 21,46 34,46 34,8 165,-30 165,-36'); plak(HOUT, '34.6,40 34.6,46 126,46 126,40'); plak(N, '126.6,20 126.6,150 165,150 165,-28'); plak(N, '104,82.6 104,88 S120,104 122,106 122,112 126,112 126,82.6')
        c, s = math.cos(.283), math.sin(.283); v.d.append({'g': [[PAN, 0, -5, 168, [x-7, 0, x-6, 6, x, 9, x+6, 6, x+7, 0]] for x in range(9, L, 21)], 'm': [1, 0, 0, 0, 0, c, -s, 0, 0, s, c, 2]})
        for x in range(26, L, 112):
            plak(HOUT, '34,46.5 34,50 B22,52,22,74,38,75 B48,76,54,68,62,70 B74,73,78,82,92,82 104,82 126,82 126,46.5', x, x+34)
            for e in (x-1.6, x+34): v.d.append([HOUT, 1, e, e+1.6, rond(Point(38, -62).buffer(10, quad_segs=5))]); v.d.append([HOUT, 1, e-.8, e+2.4, rond(Point(38, -62).buffer(4, quad_segs=4))])
            for d, h, k in ((44, 75, 1.), (108, 82, .9)): v.d.append([HOUT, 6, x+17, d, [round(q*k-(h if i % 2 else 0), 1) if i % 2 else round(q*k, 1) for i, q in enumerate((0, -26, 4, -24, 6, -19, 3, -15, 9, -10, 9, -6, 5, -3, 8, 0, 0, 0))]])
            for d0, d1 in ((38, 44), (74, 80), (110, 116)): v.d.append([HOUT, 0, d0, d1, [x+34, -58, min(x+112, L), -58, min(x+112, L), -46.4, x+34, -46.4]])
            for d in (59, 95):
                if x+73 < L: v.d.append([HOUT, 6, x+73, d, [0, -58, 3, -57, 4, -53, 10, -54, 13, -50, 14, -46.4, 0, -46.4]])
        op_lijst(Gevel(v, 0), pad('104,82.6 104,88 S120,104 122,106 122,112'), L, 88, 105, lambda k, x: eier(k, range(8, L+20, 18), 88, 105, 18, 4), van=0, x0=0)
    stand(b, H, maak, 56, 30, 988, 698, 240)


def fig_7(b, H):
    # Hoek van een tempelfronton; de plaat toont de rechterhoek, dus gespiegeld opgebouwd.
    g = Gevel(b, H)
    i = len(b.d); M = 600; l = Kroon(b, H, B_, 116, 513, 397); l.leg('140,814 T4:141,822 141,845 206,845', [('kraal', 18, 140, 814, 345, 822)]).muur(845, 880, 204); P = [(x, x+21) for x in (204, 257, 309, 361, 414, 467)]
    l.klos('204,845 175,845 H181,853 204,853', [(a-4, e+4) for a, e in P]).klos('204,853 181,853 181,864 184,866 184,876 204,876', P).leg('204,876 T3:205,880 206,880 206,953 198,953 198,958 207,973 209,975 209,1003 213,1010 213,1035', [('kraal', 24, 206, 874, 513, 880), ('kraal', 24, 206, 965, 513, 974), ('kraal', 40, 209, 1003, 513, 1009)]).af()
    v = lambda x, d: (x, 822-(x-140)*.362-d); schuin = lambda a, e, d0, d1, u, diep=80, mat=N: [g.vlak(d, u, diep, mat) for d in delen(Polygon([v(a, d0), v(a, d1), v(e, d1), v(e, d0)]).intersection(box(0, 0, 2e3, 814)))]
    g.lijst([v(112, 4), v(392, 4)], [(0, -26), (4, -22), (12, -16), (22, -5), (30, -1), (34, 0)], 0, 2, N, 60); schuin(140, 392, -32, 5, -25); schuin(170, 392, -64, -31, -88, 60); schuin(150, 392, -40, -31, -58, 20)
    for x in (257, 309, 361): schuin(x, x+21, -62, -36, -65, 2)
    g.vlak([v(262, -64), v(392, -64), (392, 814), (262, 814)], -92, 60); [g.knop(*v(x, .5), 3.4, 'k3.4+3', -23) for x in range(148, 326, 9)]; [g.knop(*v(x, -35), 3.4, 'k3.4+3', -56) for x in range(236, 336, 8)]
    g.kroon(168, 260, 765, 'r17 h8+6 r7+2', -70, diep=130); spiegel(b, i, M); OVER[B_][-7:] = [[(M-x, y) for x, y in p] for p in OVER[B_][-7:]]
    beeldwerk(b, H, B_, (208, 882, 394, 957), -90, 12, buiten=Polygon([(224, 884), (394, 884), (394, 956), (208, 956)]))
    [palmtop(g, x, 746+(x-280)*.362, 32, 38, -4, 0) for x in (280, 319, 358, 397, 436, 472)]


def fig_8(b, H):
    # Lijst met leeuwenkoppen, eierlijst en vlechtband, met een opstand met golfband erop.
    l = Kroon(b, H, B_, 500, 918, 418); l.leg('538,717 538,725 H545,732 546,734 546,757 540,766 537,773 537,790').werk(735, 752, lambda k, x: loop_(k, [562+25.4*i for i in range(16)], 735, 752, 25.4, 4)).leg('500,790 500,796 B508,815,514,821,522,822 H529,829 529,847 583,847').muur(847, 876, 583); c = [586+62.3*i for i in range(6)]
    l.klos('583,847 536,847 H542,858 583,858', [(x-19, x+19) for x in c]).klos('583,858 542,858 546,868 583,868', [(x-12, x+12) for x in c]).klos('583,868 546,868 546,876 583,876', [(x-9, x+9) for x in c])
    l.leg('583,876 575,876 V584,887 586,888 586,896 594,896 S603,910 608,914 609,920 609,934 602,942 602,946 H608,955 610,965 610,1030').werk(876, 886, lambda k, x: eier(k, [586+13*i for i in range(27)], 876, 886, 13, 3.4)).werk(914, 942, lambda k, x: vlecht(k, [602+17*i for i in range(20)], 928, 12, 4))
    l.los_(lambda w: leeuwenkop(w, 771, 814, .62, -8)).af()
    i = len(b.d); leeuwenkop(Gevel(b, H), 640, 814, .62, -8); omhoek(b, i, 500); del b.d[i]


def fig_9(b, H):
    # Hoek van een fronton met consoles tussen vakken en een eierlijst.
    g = Gevel(b, H)
    l = Kroon(b, H, B_, 1069, 1379, 310); l.leg('1069,804 1069,809 S1083,821 1084,827 1090,832 1141,832').muur(832, 853, 1141); P = [(1125, 1141), (1174, 1192), (1225, 1243), (1277, 1295), (1328, 1346)]
    l.klos('1141,832 1092,832 1092,846 ^-3:1101,843 B1112,850,1126,850,1141,853', P, ribben=2, krul=[(1100, 838, 5, 1), (1130, 842, 7, -1)]).leg('1141,853 1127,853 V1141,868 1141,882 1151,882 H1160,894 1160,950 H1158,958 1144,961 1144,965 H1154,978 1154,999 1157,1002 1157,1020 1161,1023 1161,1040').werk(854, 868, lambda k, x: eier(k, [1137+13.6*i for i in range(20)], 854, 868, 13.6, 3.8)).af()
    v = lambda x, d: (x, 804-(x-1069)*.368+d); schuin = lambda a, e, d0, d1, u, diep=80: [g.vlak(d, u, diep) for d in delen(Polygon([v(a, d0), v(a, d1), v(e, d1), v(e, d0)]).intersection(box(0, 0, 2e3, 806)))]
    g.lijst([v(1069, 13), v(1379, 13)], [(0, -15), (3, -11), (8, -7), (12, -1), (13, 0)], 0, 2, N, 60); schuin(1090, 1379, 12, 25, -16); schuin(1115, 1379, 25, 46, -72, 40); schuin(1172, 1379, 46, 63, -62, 40); schuin(1200, 1379, 63, 77, -72, 40); schuin(1225, 1379, 77, 89, -82, 40); g.vlak([v(1240, 88), v(1379, 88), (1379, 806), (1240, 806)], -91, 120)
    for a, e in P[1:]: schuin(a, e, 25, 45, -24, 74)
    for x in range(1190, 1372, 17): bloem_(g, *v(x, 55), 6.4, -61.6, 6)


@blad(B_, 'Hoofdlijsten: antieke en Renaissance-gevellijsten, met schuine frontonlijsten', (18, -10), 1089)
def _(b, H):
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9): f(b, H)
