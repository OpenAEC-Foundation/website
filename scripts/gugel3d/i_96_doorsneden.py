"""Gugel, plaat III.4: onderdeelen. Zeven doorsneden van gebouwen over hun hoogte: het koninklijk paleis en een adellijk paleis te München, de Glyptotheek, een collegezaal te Delft,
een spoorweghalte en een winkelhuis te Parijs. Elk gebouw is opengesneden: vooraan ligt het snijvlak, daarachter loopt de ruimte door tot een achterwand.
De diepte van de ruimten staat niet op de plaat; ze is genomen naar de hartmaat van de vensters. Gesneden metselwerk is baksteenrood, gesneden hout is kops."""
from i_59_verschillende_vloeren import *
from scan import LETTERS, beeldwerk

B_96 = '130L'


# ---- Opengesneden gebouwen ----
def plak(g, v, d0, d1, mat=WIT, gaten=(), klein=.3):
    """Een vol stuk van diepte d0 tot d1 achter het snijvlak."""
    g.vlak(v, -d0, d1, mat, gaten, klein)


def snij(g, v, diep, mat=WIT, kop=BAK, d0=0, huid=(), kopdik=.8):
    """Een gesneden stuk dat naar achteren doorloopt: het snijvlak in `kop`, de rest in `mat`; `huid` = [(vak, materiaal)] geeft een ander materiaal aan een buitenkant."""
    q = g.vorm(v); plak(g, q, d0, d0+kopdik, kop)
    for h, m in huid: plak(g, q.intersection(g.vorm(h)), d0+kopdik, diep, m); q = q.difference(g.vorm(h))
    plak(g, q, d0+kopdik, diep, mat)


def langs(g, q, x0, x1, mat=WIT, klein=.2):
    """Een vlak in de richting van de diepte, (diepte, y), dat van x0 tot x1 doorloopt."""
    q = g.vorm(q)
    for d in zonder_gaten(q):
        if d.area > klein: g.zet(mat, 1, round(x0, 2), round(x1, 2), [round(w, 2) for a, y in list(d.simplify(.04).exterior.coords)[:-1] for w in (a, g.H-y)])


def plat(g, q, y0, y1, mat=WIT, klein=.2):
    """Een liggend vlak (x, diepte) van hoogte y0 tot y1."""
    q = g.vorm(q)
    for d in zonder_gaten(q):
        if d.area > klein: g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(w, 2) for c in list(d.simplify(.04).exterior.coords)[:-1] for w in c])


def zijmuur(g, x0, x1, y0, y1, diep, open_=(), mat=WIT, kop=BAK, d0=0, huid=()):
    """Een gesneden muur die naar achteren loopt, met openingen (d0, d1, y0, y1) of (diepte, y)-vlakken erin; `huid` = [(xa, xb, materiaal)]."""
    q = box(d0, y0, diep, y1)
    for o in open_: q = q.difference(g.vorm((o[0], o[2], o[1], o[3])) if isinstance(o, tuple) and len(o) == 4 else o)
    langs(g, q.intersection(box(d0, y0, d0+.8, y1)), x0, x1, kop); q = q.intersection(box(d0+.8, y0, diep, y1)); X = x0
    for a, e, m in sorted([*huid, (x1, x1, mat)]):
        if a > X: langs(g, q, X, a, mat)
        if e > a: langs(g, q, a, e, m)
        X = e


def zijraam(g, x, d0, d1, y0, y1, nd_=2, ny=3, s=2.2, roede=1.1, mat=HOUT, dik=1.6, glas=GLAS):
    """Een raam in een muur die naar achteren loopt, op x; begint het op diepte 0, dan is het daar doorgesneden."""
    v = box(d0, y0, d1, y1); K = [box(d0, y0, d1, y0+s), box(d0, y1-s, d1, y1), box(d1-s, y0, d1, y1), box(d0, y0, d0+(s if d0 > .5 else s*.6), y1)]
    K += [box(d0+(d1-d0)*i/nd_-roede/2, y0, d0+(d1-d0)*i/nd_+roede/2, y1) for i in range(1, nd_)]+[box(d0, y0+(y1-y0)*i/ny-roede/2, d1, y0+(y1-y0)*i/ny+roede/2) for i in range(1, ny)]
    langs(g, unary_union(K).intersection(v), x-dik, x+dik, mat); langs(g, box(d0+.2, y0+.5, d1-.5, y1-.5), x-.3, x+.3, glas)


def deur_96(g, vak, d, rand=6, panelen=((.0, .3), (.34, 1.)), vleugels=1, mat=HOUT, lijst_=WIT, uit=2.2, stijl=3.4, kap=None):
    """Een deur in de achterwand op diepte d met zijn omlijsting: `vak` is de opening. Geeft het gat voor de wand."""
    x0, y0, x1, y1 = vak
    if rand: g.lijst([(x0, y1), (x0, y0), (x1, y0), (x1, y1)], f'r{rand*.3}+{uit*.55} r{rand*.12}-{uit*.2} r{rand*.33}+{uit*.35} r{rand*.25}+{uit*.3}', -d, 0, lijst_, 1)
    g.deur((x0, y0, x1, y1), vleugels, panelen, -d-1.2, mat, stijl, 'o1.4+.8')
    if kap: g.kroon(x0-rand, x1+rand, y0-rand, kap, -d, None, d+1, lijst_)
    return box(x0, y0, x1, y1+.2)


def wandlijst(g, x0, x1, y0, y1, d, leden_, mat=WIT):
    """Een lijst langs de achterwand op diepte d, tussen y0 (boven) en y1."""
    g.kroon(x0, x1, y1, leden_, -d, y0, d+1, mat, links=0, rechts=0)


def balkvloer(g, x0, x1, y0, y1, diep, dek=2.2, zolder=0., steek=17., dik=6., eerste=5., over=2., plank=7., mat=HOUT):
    """Een vloer met balken evenwijdig aan het snijvlak: losse planken bovenop, eronder de balken en zo nodig een plafond."""
    n = max(1, round(diep/plank)); w = diep/n
    for i in range(n): plak(g, (x0, y0, x1, y0+dek), i*w+(.15 if i else 0), (i+1)*w-.15, mat)
    d = eerste
    while d+dik < diep: plak(g, (x0-over, y0+dek, x1+over, y1-zolder-(.1 if zolder else 0)), d, d+dik, mat); d += steek
    if zolder: snij(g, (x0, y1-zolder, x1, y1), diep, WIT, MORTEL)


def kopbalken(g, xs, y0, y1, b, diep, mat=HOUT, d0=0):
    """Balken die naar achteren lopen, met de kopse kant in het snijvlak."""
    for x in xs: snij(g, (x-b/2, y0, x+b/2, y1), diep, mat, KOPS, d0)


def planken(g, x0, x1, y0, y1, diep, breed=6., mat=HOUT, d0=0):
    """Vloerdelen dwars op balken die naar achteren lopen: de delen liggen evenwijdig aan het snijvlak."""
    n = max(1, round((diep-d0)/breed)); w = (diep-d0)/n
    for i in range(n): plak(g, (x0, y0, x1, y1), d0+i*w+(.12 if i else 0), d0+(i+1)*w-.12, mat)


def balk_(g, p, q, dik, d0, d1, mat=HOUT):
    """Een schuine of rechte balk tussen twee punten in het vlak, van diepte d0 tot d1."""
    v = LineString([p, q]).buffer(dik/2, cap_style=2)
    for d in zonder_gaten(v): g.zet(mat, 0, round(d0, 2), round(d1, 2), [round(w, 2) for x, y in list(d.exterior.coords)[:-1] for w in (x, g.H-y)])


def booglijn(cx, cy, r, a0=180., a1=0., ry=None, stap=6): return cirkelboog(cx, cy, r, a0, a1, ry, stap)


def boogopening(x0, x1, onder, geb, top=None): return poort(x0, x1, onder, geb, top)


# ---- 1: het koninklijk paleis te Muenchen ----
def fig_1(g):
    T = 104
    # gevelmuur links: de penanten met hun lijsten, en de vensters ertussen
    N1 = [((100, 100, 163.5, 700), N)]; V = [(0, 21), (62, T+9)]
    snij(g, '146.8,158 150,157.6 157.5,157.6 157.5,153 163,151.5 171,151.5 172.5,157.6 176,159 176,171 182,174 182,169 204,169 204,181.5 199,185.6 189,185.6 187,188.6 187,212.6 190,214 190,222 187.4,225 187.4,228.5 190,230.6 190,239.1 157,239.1 157,170 150.5,166', T, huid=N1)
    snij(g, '153,340 158,339.2 168.4,339.2 170.4,341 170.4,357 188.4,357 188.4,389.6 205,389.6 213,384.6 224,379.6 240,374 256,370 270,367.6 296,366.4 322,367.6 336,370 352,374 368,379.6 380,385 389,389.6 406,389.6 406,403 398,401 390,396 374,388.4 352,380.6 334,376 316,372.8 296,371.8 276,372.8 258,376 240,380.6 218,388.4 204,396 196,401 188.4,403 188.4,415.4 189.8,427.8 195,428 195,436 189.4,436.6 189.4,441 191.6,442 191.6,453.1 157,453.1 157,378 153,376 153,374 146.4,374 145,372 145,365.2 157,364.6 157,346.6 153.4,345.4', T, huid=N1)
    snij(g, '154,548.8 169.6,548.8 169.6,563 171.8,564 171.8,574 194,574 194,582.8 226,582.8 238,584.2 247,588 254,592.8 323.6,592.8 323.6,604.6 368,604.6 375,602.4 380.4,601.6 386,602.4 393,604.6 437.2,604.6 514,604.6 521,597 530,589.6 542,584 552,582.8 588,582.8 588,592.4 589,589.2 552,588.6 540,590 531,594 523,600.6 517,610 392,610 386,607.8 380.4,607.2 375,607.8 369,610 318,610 318,598.4 251,598.4 244,593 237,589.8 226,588.4 194,588.4 193.6,608.6 173.6,601.4 165.6,601.4 150.4,594.6 146.6,601 144.6,593.6 143,590 152.4,590 154.4,582.6 151,578 151,561 154.2,556', T, huid=N1)
    snij(g, '124,611.6 128,611.6 128,602.2 150,602.2 153,606 161.6,612 161.6,617.6 193.6,642 193.6,664.4 204,664.4 204,677.6 139.8,677 139.8,648 133,638 133,629 124,629', T, N)
    for y0, y1, w in ((239.1, 339.2, 1), (453.1, 548.8, 0)):
        zijmuur(g, 157, 188.4, y0, y1, T, [(*v, y0, y1) for v in V], huid=[(157, 163.5, N)])
        for a, e in V:                                                  # de omlijsting van bossen aan de buitenkant, het raam en de borstwering van binnen
            n = round((y1-y0)/14.6); h = (y1-y0)/n
            for i in range(n):
                for s in (a-6, e): a_, e_ = max(0, s), min(T, s+6); e_-a_ > 1 and a+e < 180 and langs(g, box(a_, y0+i*h+.5, e_, y0+(i+1)*h-.5).buffer(-1.4, join_style=2).buffer(1.4, join_style=1), 152.6 if w == 0 else 154, 157.2, N)
            e_ = min(e, T); zijraam(g, 165.4, a, e_, y0, y1, 2 if a else 1, 4, 2.4)
            langs(g, box(a, y1-4, e_, y1), 170, 188.4, HOUT); langs(g, unary_union([box(a, y0, a+2, y1), box(max(a, e_-2), y0, e_, y1)]), 183, 190.6, HOUT)
    # middenmuur en achtergevel
    snij(g, '404.4,170 411.6,170 411.6,175 426.6,175 426.6,170 436,170 436,176 431,181 431,258.8 432.6,259 432.6,277 433.4,279 433.4,286.2 403.6,286.2 403.6,278.6 406,277 406,228 403.6,225 403.6,214 406,212.6 406,190 404,187.4 400,185.6 397,181.5 404.4,181', T)
    snij(g, '406,366 431.6,366 431.6,497.4 434.2,498.4 434.2,505 403.6,505 403.6,498 406,497 406,441.6 404.6,436 404.6,428 406,414', T); snij(g, (401.4, 580.6, 437.2, 604.6), T, N)
    for y0, y1 in ((286.2, 359.5), (505, 574)): zijmuur(g, 406, 431.6, y0, y1, T, [(0, 17, y0, y1), (70, T+9, y0, y1)]); [langs(g, box(a, y0-6, e, y1).difference(box(b, y0, c, y1)), x, x+2.4, WIT) for a, e, b, c in ((0, 21, -1, 17), (66, T, 70, T+1)) for x in (403.6, 431.6)]
    K = [((613.5, 100, 660, 700), N)]
    snij(g, '586,170 596,170 598,162 605,162 605,171 611,171 611,166 608,163 608,152.6 619.4,152.6 620.8,158.6 634.6,158.6 638,158.4 634,167.2 627,167.2 622.6,172 622.6,200 624.2,201 624.2,206.8 596.4,206.8 596.4,179.6 586,176', T, huid=K)
    snij(g, '610,235.2 616,233.6 624.2,233.6 624.2,240.6 622.4,242 622.4,267 624.2,268.6 624.2,274.8 596.2,274.8 596.2,270 608.6,270 608.6,252', T, huid=K)
    snij(g, '609.4,339.2 616,336.4 626.6,336.2 630,337 625.6,344 621.6,348 621.6,381.4 595.6,381.4 595.6,366 608.8,366', T, huid=K)
    snij(g, '607,441.6 614,439.6 621,439.6 621,482 595.4,482 595.4,467 607,467', T, huid=K)
    snij(g, '607.2,550.4 614,548.8 626,550 623.6,558 621.4,561 623.6,563 623.6,575 616.4,578.8 595.6,592.4 588.4,592.4 588.4,580 603.8,580 603.8,574 607.2,574', T, huid=K)
    snij(g, '589,640 602,640 602,681 610,673.6 610,633.6 600,630 600,622 617.6,590.4 626,590.4 626,603 631,603 631,691.4 583.4,691.4 583.4,684 589,684', T, N)
    langs(g, box(0, 592.4, T, 640).difference(unary_union([box(0, 600, 14, 640), box(66, 600, T+1, 640)])), 589.4, 595, WIT); langs(g, box(0, 579, T, 590.4), 617.6, 619, GLAS); langs(g, unary_union([box(k*17.2, 578.6, k*17.2+1.4, 590.4) for k in range(7)]), 616.8, 619.8, STAAL)
    for y0, y1, a, e in ((206.8, 233.6, 0, 11), (274.8, 336.4, 0, 14), (381.4, 439.6, 0, 14), (482, 548.8, 0, 14)):
        O = [(k*47+c-e, k*47+c+e) for k in range(3) for c in (0,)]; O = [(max(0, p), min(T, q)) for p, q in O]
        zijmuur(g, 596.4, 621.4, y0, y1, T, [(p, q, y0, y1) for p, q in O], huid=[(613.5, 621.4, N)])
        for p, q in O: zijraam(g, 616, p, q, y0, y1, 1 if p < 1 or q > T-1 else 2, 2 if y1-y0 < 40 else 4, 1.8); langs(g, box(max(0, p-4), y0-4, min(T, q+4), y1).difference(box(p-.1, y0, q+.1, y1)), 621.2, 623.6, N); langs(g, box(p, y1-3, q, y1), 598, 614, HOUT)
    # vloeren: planken, balken en plafond
    balkvloer(g, 171, 606, 359.6, 366, T, 2.6, 0, over=0); snij(g, (433, 366, 595.6, 373.6), T, WIT, MORTEL); balkvloer(g, 171.8, 604, 574, 581.4, T, 2.8, over=0)
    balkvloer(g, 432.4, 608.6, 256.4, 262, T, 2.4, 0, over=0); snij(g, (432.4, 262, 596.2, 266), T, WIT, MORTEL); balkvloer(g, 431.6, 607, 459.8, 467, T, 2.6, 0, over=0); snij(g, (431.6, 467, 595.4, 471), T, WIT, MORTEL)
    # het cassettenplafond van de bovenzaal: langsribben gesneden, dwarsribben ertussen
    C = [(211, 236+8), (257, 290), (303.6, 337), (350.6, 382)]; q = box(204, 169.6, 398, 181.4)
    for a, e in C: q = q.difference(Polygon([(a, 182), (a, 179), (a+3, 179), (a+3, 176.4), (a+6, 176.4), (a+6, 173.8), (e-6, 173.8), (e-6, 176.4), (e-3, 176.4), (e-3, 179), (e, 179), (e, 182)]))
    snij(g, q, T, WIT, KOPS); [plak(g, (a-.5, 174, e+.5, 181), d, d+9, WIT) for a, e in C for d in (T*.31, T*.69)]
    # achterwand met deuren, lijsten en nissen
    D1 = [(209.6, 286, 242, 359.6), (211.4, 506, 243.4, 574)]; D2 = [(552.8, y0, 574.6, y1) for y0, y1 in ((210.4, 256.4), (313.6, 359.6), (415.4, 459.8), (529.2, 574))]; W = [deur_96(g, v, T, 8.4, vleugels=2, mat=NOTEN) for v in D1]+[deur_96(g, v, T, 5.6, mat=NOTEN) for v in D2]
    A = [boogopening(357.8, 402.6, 664.8, 624), boogopening(534, 569, 664.8, 625.6)]; plak(g, (163, 169.6, 616, 667), T, T+7, WIT, [*W, *A, *[boogopening(x-22, x+22, 427.8, 424.6) for x in (226, 297, 368)]])
    for v in A: plak(g, v.buffer(.2), T+22, T+26, WIT); q = v.buffer(3, join_style=2).intersection(box(0, 0, 900, 664.8)).difference(v); plak(g, q, T, T+24, WIT)
    for x in (226, 297, 368): plak(g, poort(x-22.2, x+22.2, 428, 424.6), T+5, T+9, WIT); g.boog(x, 424.6, 22, 'r1+1 r1.6+.6 r1.4-.5', -T, mat=WIT, onder=427.8)
    q = Polygon(booglijn(228.4, 623.4, 35, 180, 0)+[(263.4, 664.8), (193.4, 664.8)]); q2 = Polygon(booglijn(551.6, 625, 38, 180, 0)+[(589.6, 664.8), (513.6, 664.8)])
    for v in (q, q2): plak(g, v.buffer(1.6, join_style=2).intersection(box(0, 0, 900, 664.8)).difference(v), T-3, T+1, WIT)
    lijst_ = 'r2+2 o3+2.6 r1+1 o2.4+2 r1.6+1.4'
    for a, e, y0, y1, l in ((190, 404, 181.4, 188.4, lijst_), (190, 403.6, 213, 227.4, 'r2+1.4 o4+2.6 r1.2+.6 r3-1 o3+2.4 r2+1'), (432, 596, 171, 179.6, lijst_), (432, 596, 264.6, 270.4, lijst_), (432, 596, 373.6, 380.4, lijst_), (432, 596, 470.6, 479.6, lijst_), (190, 404.6, 428, 436.4, 'o2.4+2 r1+.6 r1.6-.4 o2.2+1.6 r1.6+1'), (190, 406, 441.4, 444.6, 't3+1.4'),
            (210, 385, 386, 390, 'o3+2 r1+1'), (204, 392, 391.4, 395.8, 'o3+2 r1+1')): wandlijst(g, a, e, y0, y1, T, l)
    for y0, y1, X in ((341, 359.6, ((190, 201), (250.4, 404))), (549.6, 574, ((190, 202.6), (251.8, 404)))):       # lambriseering met plint
        for a, e in X:
            wandlijst(g, a, e, y0, y0+4.4, T, 'o2+1.4 r1.4+1.2 r1-1'); ym = y1-(5.6 if y0 < 400 else 9.4); wandlijst(g, a, e, ym-(0 if y0 < 400 else 0), ym+3.6, T, 'r1+1 t1.6+1 r1-.6'); plak(g, (a, y0+4, e, y1), T-.9, T+.5, WIT); plak(g, (a, y1-3, e, y1), T-2, T, WIT)
            n = max(1, round((e-a)/38)); w = (e-a)/n
            if e-a > 30: [g.paneel((a+i*w+4, y0+6.4, a+(i+1)*w-4, ym-1.6), 'o1.2+.8', -T+.9, WIT) for i in range(n)]
    for y in (251.6, 355, 456.4, 570.6): [wandlijst(g, a, e, y, y+4.9, T, 'r3.6+1.6 o1.4-1') for a, e in ((432.4, 547), (580.4, 596))]
    # kap: zinken dak op gordingen en spanten
    K1 = [(171, 157.6), (176, 157.6), (184, 151.2), (418.4, 138.4), (598, 151.6), (604, 157)]; plak(g, LineString(K1).buffer(1, cap_style=2, join_style=2), 0, T, LOOD)
    for d in (2, T/2-2, T-6):
        for c, p, q in ((1, (188, 156.8), (412, 144.6)), (1, (424, 144.6), (596, 157.4))): balk_(g, p, q, 3, d, d+4)
        for x0, x1, xs in ((180, 405.4, (250.6, 301.4, 351.8)), (433.4, 600, (471.4, 507, 542.4))):
            plak(g, (x0, 163.6, x1, 166.4), d, d+4, HOUT); m = (x0+x1)/2; plak(g, LineString([(x0+(x1-x0)*i/12, 160.4-5*(1-((x0+(x1-x0)*i/12-m)/(x1-x0)*2)**2)) for i in range(13)]).buffer(1.1, cap_style=2), d, d+4, HOUT)
            for x in xs: plak(g, (x-1.5, 153.6, x+1.5, 169), d-1, d+5, HOUT); plak(g, (x-2.7, 160, x+2.7, 165.4), d-1.6, d+5.6, HOUT)
    for x, y in ((262, 153.2), (336, 149.6), (485.6, 151.2), (537, 155)): snij(g, (x-3, y-3.2, x+3, y+2.6), T, HOUT, KOPS)
    for x in (406.6, 431.4): snij(g, (x-2, 144, x+2, 170), T, HOUT, KOPS)
    plak(g, (405, 168, 434, 170.4), 0, T, HOUT); [balk_(g, p, q, 1.6, d, d+3) for d in (3, T-6) for p, q in (((408.6, 147), (418.6, 158)), ((429.4, 147), (418.6, 158)), ((408.6, 167), (418.6, 152)), ((429.4, 167), (418.6, 152)))]
    for d in (18, 74): g.b.d.append({'g': [[LOOD, 2, g.H-138.6, g.H-124.6, [414, d, 423.6, d, 423.6, d+9.6, 414, d+9.6]], [LOOD, 2, g.H-124.6, g.H-120, [413, d-1, 424.6, d-1, 424.6, d+10.6, 413, d+10.6]]]})
    # borstwering op de goot
    for x0, x1, a in ((154.4, 170, 162.6), (609.4, 625.6, 617.4)):
        snij(g, (a-5.4, 140.8, a+5.4, 151.8), T, N, BAK); snij(g, f'{x0},133 {x0+2},131.4 {x1-2},131.4 {x1},133 {x1-3},138.6 {a+6.6},141 {a-6.6},141 {x0+3},138.6', T, N)
    # keldervloer en straat
    snij(g, (193.6, 664.6, 589, 667.2), T, N, MORTEL); plak(g, (96, 604, 124, 614), 0, T, GROND); plak(g, (631, 603, 653, 613), 0, T, GROND)


# ---- 2: overwelfde doorrit van een adellijk paleis te Muenchen ----
def zuil_96(g, x, d, onder, top, r, voet=8., kap=9., mat=N, orde='toscaans', plint=0.):
    """Een vrijstaande zuil op diepte d; met `plint` staat hij op een vierkant blok."""
    if plint: plak(g, (x-r*1.75, onder-plint, x+r*1.75, onder), d-r*1.75, d+r*1.75, mat)
    g.zuil(x, onder-plint, top, r, orde, -d, 0, kap, voet, r*.86, mat)


def fig_2(g):
    T = 118
    snij(g, '712.2,183 742,183 742,167 752,167 752,183 940.4,183 940.4,166.4 951,166.4 951,183 980.4,182.4 980.4,191.8 951,192.8 940.4,193.4 752,193.4 742,193.4 712.2,193.4', T)
    boog = booglijn(845.2, 264, 66, 137, 43); q = Polygon([(757, 193.4), (935, 193.4), (935, 216), (903.4, 216), (903.4, 218.4), (890.2, 218.4), *[(x, y) for x, y in reversed(boog)], (800, 218.4), (787, 218.4), (787, 216), (757, 216)]).buffer(0)
    vul = [box(757, 194, 786.8, 208.4), box(905.8, 194, 935, 207.6), Polygon([(802, 194.4), (826, 194.4), (814, 199.6), (802, 207.4)]), Polygon([(888.4, 194.4), (864.6, 194.4), (876.6, 199.6), (888.4, 207.2)])]
    snij(g, q.difference(unary_union(vul)), T); [snij(g, v, T, GROND, MORTEL) for v in vul]
    for s, w in ((1, 741.8), (-1, 940.2)):                              # zijmuren met deuren, en de aansluitende vloeren
        x0, x1 = w, w+10.6; snij(g, (x0, 193.4, x1, 317.6), T); zijmuur(g, x0, x1, 317.6, 381.6, T, [(0, 16, 317.6, 381.6), (74, 106, 317.6, 381.6)])
        for a, e in ((0, 16), (74, 106)): v = box(a-4, 313.6, e+4, 381.6).difference(box(a, 317.6, e, 381.6)).intersection(box(0, 0, T, 400)); langs(g, v, x0-1.6, x0, WIT); langs(g, v, x1, x1+1.6, WIT); langs(g, box(a, 317.8, e, 381.4), x0+4, x0+6.4, NOTEN) if a else None
        [snij(g, (a, 270.6, e, 280.8), T, WIT, MORTEL) for a, e in (((712.6, 741.8),) if s > 0 else ((950.8, 979.6),))]
    snij(g, '712.4,381.4 783.6,381.4 783.6,385.6 793.4,385.6 794,390.2 805.6,390.2 805.6,394.2 882.2,394.2 882.2,389.8 894,389.8 895.4,385.4 905.4,385.4 905.4,380.8 978,380.8 978,403 712.4,403', T, N)
    D = (12, 60, 108)
    for x in (794.4, 896.2):
        s = 1 if x < 845 else -1
        for d in D:
            zuil_96(g, x, d, 390.4 if s > 0 else 389.8, 270.4, 5.9, 17, 11, plint=6)
            plak(g, (x-5.6, 220.4, x+6.4, 262.6), d-6, d+6, WIT); plak(g, (x-7.6, 218.2, x+7.6, 221.6), d-7.6, d+7.6, WIT)         # penant boven de zuil
        q = Polygon([(x-8.4, 262.4), (x+8.4, 262.4), (x+8.4, 264.6), (x+7, 265.4), (x+7, 268), (x+6, 268.6), (x+6, 270.5), (x-6, 270.5), (x-6, 268.6), (x-7, 268), (x-7, 265.4), (x-8.4, 264.6)]); snij(g, q, T, N, N)
        w = (752.4, x-6) if s > 0 else (x+6, 940.2)                         # de architraaf van zuil naar muur, met een halfpijler tegen de muur
        for d in D:
            plak(g, (w[0], 262.6, w[1], 270.4), d-5, d+5, N); plak(g, (w[0], 262.4, w[1], 264.8), d-6.4, d+6.4, N); m = w[0] if s > 0 else w[1]
            a, e = (m, m+4) if s > 0 else (m-4, m); plak(g, (a, 270.4, e, 381.4), d-5, d+5, N); plak(g, (a-(1.6 if s < 0 else 0), 271, e+(1.6 if s > 0 else 0), 277), d-6.4, d+6.4, N); plak(g, (a-(1 if s < 0 else 0), 373, e+(1 if s > 0 else 0), 381.4), d-6, d+6, N); plak(g, (a, 216, e, 262.4), d-5, d+5, WIT)
    A = boogopening(799.6, 890.8, 262.4, 259.6)
    for d in (D[1], D[2]): plak(g, Polygon([(799.8, 262.4), (799.8, 218), *[(x, y-.4) for x, y in boog], (890.6, 218), (890.6, 262.4)]).buffer(0).difference(A), d-4.6, d+4.6, WIT); [g.boog(845.2, 259.6, 45.6, 'r1+1.2 r1.8+.4', -d+4.6, mat=N, onder=262.4)]


# ---- 3: een zaal van twee verdiepingen hoog ----
def fig_3(g):
    T = 60; X = 915.4
    snij(g, '771.4,512 916,512 916,523.6 828,523.6 826,528.4 822,531 818,536 814.6,540.6 811.6,540.6 811.6,700.6 800.2,700.6 800.2,532.6 796,528.4 790,524.4 771.4,524.4', T)
    for i in range(13): snij(g, (771.4+i*11.1, 502.6, 771.4+i*11.1+5.4, 512), T, HOUT, KOPS)
    planken(g, 771.4, 916, 499.4, 502.6, T, 7)
    zijmuur(g, 800.2, 811.6, 700.6, 796, T, [(0, 13, 700.6, 796)]); snij(g, '770,650.2 800.2,650.2 800.2,668 797,664.6 793,661 770,661', T); snij(g, (770, 796, 916, 809), T, N)
    langs(g, box(0, 696.6, 17, 796).difference(box(0, 700.6, 13, 796)), 798.2, 813.6, N)
    # links de kamers van twee verdiepingen
    plak(g, (770, 524, 800.4, 796), T, T+6, WIT); wandlijst(g, 770, 800, 524.4, 534, T, 'r2+2 o3+2.4 r1+1 o3+2'); wandlijst(g, 770, 800, 661, 669, T, 'r2+2 o3+2.4 r1+1 o2+2')
    for y0, y1 in ((536.4, 620.6), (672.8, 764)): g.lijst([(769, y1), (795.4, y1), (795.4, y0), (769, y0)][::-1], 'r.6+1 o1.6-.6', -T, 0, WIT, .5)
    for y in (624.6, 768.4): wandlijst(g, 770, 800, y, y+5, T, 'r1.4+1.2 r1.6+1 o1.6-1')
    for y, h in ((645, 5.2), (789, 7)): wandlijst(g, 770, 800, y, y+h, T, f'r{h-1.6}+1.6 o1.6-1')
    # rechts de zaal: boven panelen tussen pilasters, onder een boogstelling
    B = [poort(827.4, 871.8, 790, 698.6, 676.4), poort(892.6, 937, 790, 698.6, 676.4)]; q = box(811.6, 523.6, X, 796); plak(g, q, T, T+12, WIT, B); plak(g, q.intersection(box(0, 640, 999, 796)), T+16, T+20, WIT)
    lijst_ = 'r2+1.4 o3+2 r1+1 o3+2.4 r1.4+1 o2+1.6'; wandlijst(g, 811.6, X, 524, 541, T, 'r3+2.6 r2.6+1 o1.6+1.4 r3-1.6 o3+3 r1.4+1.4 o2.4+2'); wandlijst(g, 811.6, X, 650, 661.6, T, lijst_)
    wandlijst(g, 811.6, X, 665.6, 669, T, 't2+1.4 r1+.6'); wandlijst(g, 811.6, X, 699, 710, T, 'r3+1.6 r2-.8 o2+1.6 r3+1.4'); wandlijst(g, 811.6, X, 624.6, 630.4, T, 'r2+1.4 o2+1.6 r1.4+1'); wandlijst(g, 811.6, X, 645, 650, T, 'r3.4+2 o1.6-1'); wandlijst(g, 811.6, X, 767, 773.4, T, 'r2+1.2 r2.6+1 o1.6-1.2'); wandlijst(g, 811.6, X, 790, 796, T, 'r4.4+2.4 o1.6-1.2')
    for x0, x1 in ((813.4, 822.6), (878, 887.4)):
        g.pilaster(x0, x1, 624.8, 541, -T+4.6, 'r2+1.6 t1.6+.8 r1-.6 o1.4-1.8', 't1.2+.8 r2-.8 o5+3.4 r1.4+.8 r1.6+.6', 0, T, N); g.pilaster(x0, x1, 645.2, 630.4, -T+4.6, '', '', 0, T, WIT)
        g.pilaster(x0+.4, x1-.4, 790, 669, -T+3, '', '', 0, T, WIT); g.pilaster(x0, x1, 796, 773.6, -T+4.4, '', '', 0, T, WIT)
    for a, e in ((827.4, 873), (892.4, 917)): v = [(a, 620.4), (a, 546.6), (e, 546.6), (e, 620.4)]; g.lijst([*v, v[0]] if e < 900 else [(X, 546.6), (a, 546.6), (a, 620.4), (X, 620.4)][::-1], 'r1+1.4 o2-.8', -T, 1 if e < 900 else 0, WIT, .5)
    for c in (849.6, 914.8):
        p = [(x, y) for x, y in cirkelboog(c, 698.6, 23.4, 180, 0, 22.8) if x < X]; g.lijst(p, 'r1+1 r1.4+.8 r1.4-.5 r1+1', -T, 0, N, 1)
    for x in (822.8, 827, 872, 877.4, 887.6, 892): plak(g, (x-.7, 710, x+.7, 790), T-1.4, T, WIT)


# ---- 4: beeldenzalen van de Glyptotheek ----
def beeld_96(g, blad_, naam, vak, d, hoog=7., cel=.6, top=2.6, dik=4., mat=MARMER, sluit=1.4):
    """Een marmeren beeld of een rij bustes, met de omtrek en de plooien van de plaat, voor een vlak op diepte d; de rug is dun en rond afgewerkt."""
    D = [Polygon(q.exterior) for q in lijnwerk(blad_, naam, vak, klein=2., dik=.15, steun=.1, sluit=sluit)]; v = unary_union([q for q in D if q.area > 8]).buffer(0)
    beeldwerk(g.b, g.H, blad_, vak, -d, hoog, cel, 110, top, mat, v); g.b.d[-1][4] += [1, 2]
    for i, k in enumerate((0, .7, 1.8)): plak(g, v.buffer(-k), d-.6+i*dik/3, d-.6+(i+1)*dik/3, mat)


def buste_96(g, x, onder, h, d, mat=MARMER):
    g.draai(x, onder, h*.2, [(0, 0), (h*.06, 0), (h*.1, -h*.1), (h*.22, -h*.06), (h*.3, h*.1), (h*.42, h*.12), (h*.52, h*.02), (h*.55, -h*.1), (h*.62, -h*.1), (h*.68, -h*.01), (h*.8, h*.02), (h*.92, -h*.04), (h, -h*.19)], -d, mat=mat)


def op_vlak(g, D, diepte, dik=1.2, mat=N, cel=14., knip=None):
    """Ornament op een gebogen vlak: elk stuk ligt in het raakvlak ter plaatse."""
    for d in D:
        d = d if knip is None else d.intersection(knip)
        if d.is_empty: continue
        x0, y0, x1, y1 = d.bounds; n, m = max(1, round((x1-x0)/cel)), max(1, round((y1-y0)/cel)); w, h = (x1-x0)/n, (y1-y0)/m
        for q in (q for i in range(n) for j in range(m) for q in delen(d.intersection(box(x0+i*w, y0+j*h, x0+(i+1)*w, y0+(j+1)*h)))):
            P = [(x, y, diepte(x, y)) for x, y in list(q.exterior.coords)[:-1]]; P = [v for v in P if v[2] is not None]
            if q.area < .4 or len(P) < 4: continue
            (a, b, c), *_ = np.linalg.lstsq(np.array([(x, g.H-y, 1) for x, y, _ in P]), np.array([v[2] for v in P]), rcond=None); a, b = (max(-2.5, min(2.5, float(v))) for v in (a, b)); c = float(np.mean([t-a*x-b*(g.H-y) for x, y, t in P])); k = Bouw(); k.X = 9e3; plak(Gevel(k, g.H), q, -dik, 1.5, mat)
            k.d and g.b.d.append({'g': k.d, 'm': [1, 0, 0, 0, round(a, 4), 1, round(b, 4), round(c, 2), 0, 0, 1, 0]})


def ring_96(g, c, r0, v, mat=N, n=24):
    """De achterste helft van een omwentelingslichaam; v is de doorsnede rechts van de as c in het snijvlak."""
    w = [(c-r0, 0), (c-r0, .6), *[(c-r0*math.cos(math.pi*i/n), r0*math.sin(math.pi*i/n)) for i in range(1, n)], (c+r0, .6), (c+r0, 0)]; d = Polygon(v); p = list(d.exterior.coords)[:-1]; p = p if d.exterior.is_ccw else p[::-1]
    g.zet(mat, 5, [round(e, 2) for q in w for e in q], 0, [round(e, 2) for x, y in p for e in (x-c-r0, g.H-y)])


def fig_4(g):
    T = 75; Y0 = 842.; cy = lambda d: Y0-math.sqrt(max(0, T*T-d*d)); boog = lambda R, a, e, n=20: [(R*math.cos(math.radians(a+(e-a)*i/n)), Y0-R*math.sin(math.radians(a+(e-a)*i/n))) for i in range(n+1)]
    K = [(x, 760.6-(1-((x-293)/73)**2)*0-22*(math.sqrt(max(0, 1-((x-293)/73)**2*.96))-math.sqrt(.04))/(1-math.sqrt(.04))) for x in [220+146*i/28 for i in range(29)]]
    kap_ = Polygon([(172, 759.6), (219, 759.6), *K, (367, 759.6), (393, 759.6), (393, 767), (367, 767), *[(293+(x-293)*.985, y+5) for x, y in reversed(K)], (219, 767), (172, 767)]).buffer(0)
    snij(g, '82,759.4 150.4,759.4 150.4,727 172,727 172,817.6 163,817.6 150.4,818 150.4,767 82,767', T, d0=-.4); snij(g, kap_, 3, d0=-.4); snij(g, box(172, 759.6, 219.6, 767), T, d0=-.4); snij(g, box(366.6, 759.6, 393, 767), T, d0=-.4)
    snij(g, (82, 727, 150.4, 759.4), T, WIT, MORTEL); snij(g, box(172, 727, 393, 760).difference(Polygon([*K, (367, 790), (219, 790)])), 3, WIT, MORTEL); plak(g, box(172, 727, 393, 733), 3, T, WIT); plak(g, box(172, 733, 219, 760), 3, T, WIT); plak(g, box(367, 733, 393, 760), 3, T, WIT); plak(g, box(219, 733, 367, 842), T, T+9, WIT)
    zijmuur(g, 150.4, 172, 818, 917, T, [(0, 25, 818, 917)])
    # het koepelgewelf boven het midden: de platte kap en de pendentieven op een bol door de hoeken
    v = [((x), y) for x, y in K if x >= 293]; ring_96(g, 293, 60, Polygon([*v, (367, 767), *[(293+(x-293)*.985, y+5) for x, y in reversed(v)]]).buffer(0), WIT); ring_96(g, 293, 60, box(364, 760.6, 368.6, 767), N); R = 74*math.sqrt(2)

    cel, nx, ny = 1.48, 101, 52; h = [0 if (x-293)**2+(Y0-y)**2 < 73.4**2 else max(1, round(63*(1-math.sqrt(max(0, R*R-(x-293)**2-(Y0-y)**2))/T))) for y in (767+cel*j for j in range(ny)) for x in (219+cel*i for i in range(nx))]
    g.zet(WIT, 10, 219, round(g.H-767, 1), [cel, nx, T, T, 3], ''.join(LETTERS[min(63, k)] for k in h))
    # de tongewelven opzij met hun cassetten
    for x0, x1, V, th in ((82, 140, [(82, 90.6), (109.4, 117), (133.4, 140)], [0, 29.6, 43.6, 47.6, 60.8, 63.6, 86]), (172, 219, [(172, 174.6), (190.4, 199.6), (214.6, 219)], [0, 3, 14.6, 17.4, 28.8, 31.6, 43, 45.8, 57.2, 60, 72, 75, 88]), (367, 393, [(367, 371.4), (386.6, 393)], [0, 3, 14.6, 17.4, 28.8, 31.6, 43, 45.8, 57.2, 60, 72, 75, 88])):
        M = [(x0, x1)] if x0 > 99 else [(82, 91.4), (133.4, 140)]; langs(g, Polygon([*boog(T+4, 0 if x0 > 99 else 16.6, 90), *boog(T+2.6, 90, 0 if x0 > 99 else 16.6)]), x0, x1, WIT)
        for a, e in V: langs(g, Polygon([*boog(T+3, 0, 90), *boog(T, 90, 0)]), a, e, WIT)
        for a, e in ((th[0], th[1]) if x0 > 99 else (17, 25.4), *zip(th[2 if x0 > 99 else 1::2], th[3 if x0 > 99 else 2::2]), (th[-1], 90)): langs(g, Polygon([*boog(T+3, a, e, 3), *boog(T, e, a, 3)]), x0, x1, WIT)
        for (p, q), (s, t) in zip(V, V[1:]):
            m = (q+s)/2; w = s-q
            for a, e in zip(th[1::2], th[2::2]):
                h, r = (a+e)/2, (e-a)*math.pi/180*T
                if x0 < 99: langs(g, Polygon([*boog(T+3, h-3.6, h+3.6, 3), *boog(T+1.4, h+3.6, h-3.6, 3)]), m-5, m+5, WIT)
                t_ = math.radians(h); w_ = Bouw(); w_.X = 9e3; G = Gevel(w_, 0)
                if x0 > 99: G.vlak(Polygon([(x, y) for x, y in cirkelboog(0, 0, 8.2, 22.5, 382.5, 8.2, 45)][:-1]).buffer(0).difference(Point(0, 0).buffer(5.4)), 2.2, 0, WIT)
                G.knop(0, 0, 3 if x0 > 99 else 2.4, 'r.6+1.4 k1+.6 r.6-.6 k.8+1', 0, WIT); c, z = math.cos(t_), math.sin(t_)
                g.b.d.append({'g': w_.d, 'm': [round(k, 5) for k in (1, 0, 0, m, 0, c, -z, (T+2.6)*c, 0, z, c, g.H-Y0+(T+2.6)*z)]})
    for a, e in ((192.4, 197.6),): langs(g, Polygon([*boog(T+1, 0, 90), *boog(T-1.6, 90, 0)]), a, e, WIT)
    plak(g, (82, 759.4, 140, 817), T+3, T+7, WIT); plak(g, box(140, 767, 150.4, 917), T-6, T+7, WIT); langs(g, Polygon([*boog(T+3, 0, 90), *boog(T-4, 90, 0)]), 140, 145.6, WIT)
    # achterwand: lunetten, hoofdgestel, nis, reliefs en plint
    A = Polygon([*booglijn(293, Y0, 51), (242, Y0)]); plak(g, box(218.6, 766, 367.4, 842).intersection(Point(293, Y0).buffer(75.6, quad_segs=16)), T-1, T+6, WIT, [A]); plak(g, A.buffer(.4), T+5, T+8, GLAS); [plak(g, (x-1, 780, x+1, 842), T+3, T+5, HOUT, [box(0, 0, 999, 842).difference(A)]) for x in (276, 293, 310)]
    g.boog(293, Y0, 51, 'r1+1.4 r1.4-.4 o2.4+2 r1+.6 r1+.6', -T+1, mat=N); g.boog(293, Y0, 71.4, 'r1.4+1.6 r1.6-.6 r1+.8', -T+1, mat=N); n1 = Polygon([(91.4, 897), (91.4, 842), *booglijn(112.4, 842, 21), (133.4, 842), (133.4, 897)])
    plak(g, box(82, 816, 140, 842), T-3, T+7, WIT, [n1]); plak(g, box(82, 842, 140.4, 917), T, T+12, WIT, [n1]); plak(g, n1.buffer(.4), T+16, T+19, WIT); plak(g, n1.buffer(4, join_style=2).difference(n1).intersection(box(0, 0, 999, 897)), T+7, T+17, WIT); g.boog(112.4, 842, 21, 'r1+1 r1-.4', -T+3, mat=WIT)
    plak(g, (172, 842, 218.4, 933), T, T+7, WIT); plak(g, (218.4, 842, 368, 933), T+5, T+12, WIT); plak(g, (368, 842, 393, 933), T, T+7, WIT); hg = 'r1.6+1 r2+.6 t1+1 o2+1.4 r2+2 r1.4+.4 o2.4+2 r1+.4'
    for a, e, d, y0, y1, l in ((82, 150.4, T, 842, 848, 'o1.6+1.4 r1.6+1 o1.6+1.4 r1+.4'), (172, 218.4, T, 842, 856, hg), (218.4, 368, T+5, 842, 856, hg), (368, 393, T, 842, 856, hg)): wandlijst(g, a, e, y0, y1, d, l, N); y1 > 850 and [plak(g, (a+.8+i*3.1, 848.4, a+2.6+i*3.1, 850.8), d-5.4, d-2, N) for i in range(int((e-a)/3.1))]
    for a, e, d in ((172, 218.4, T), (218.4, 368, T+5), (368, 393, T)): wandlijst(g, a, e, 916.6, 919, d, 'o1.4+1 r1+.4', N); plak(g, (a, 918.6, e, 933), d-1, d, N)
    for y0, y1, l in ((896.6, 899, 'o1.4+1.4 r1+.6'), (908.6, 911.6, 'r1.6+1 o1.4-.6'), (912, 917, 'r5+1.6')): wandlijst(g, 82, 150.4, y0, y1, T-(1 if y0 > 900 else 2), l, N)
    # de vloer met de trappen naar de lagere zaal
    snij(g, '82,917 172,917 172,919.6 178,919.6 178,923 184,923 184,926.4 190,926.4 190,929.8 196,929.8 196,933 393,933 393,941 200,941 190,936 180,930.6 166,925 82,925', T+10, N)
    # ornament uit de plaat: in de zwikken, op de kap, in de boog en de twee reliefs
    B = lambda naam, *v: lijnwerk(B_96, naam, v, klein=1.2, dik=.1, steun=.12); buiten = Point(293, Y0).buffer(75.4).union(box(0, 767, 219.6, 999)).union(box(366.4, 0, 999, 999)); zw = lambda x, y: math.sqrt(max(1, R*R-(x-293)**2-(Y0-y)**2)); Rk = (73**2+20**2)/40; kp = lambda x, y: (lambda q: math.sqrt(q) if q > 4 else None)(Rk*Rk-(x-293)**2-(766+Rk-20-y)**2)
    op_vlak(g, B('zwikken', 219, 767, 367, 820), zw, 1.2, MARMER, 14, box(219, 767.4, 366.6, 818).difference(buiten)); op_vlak(g, B('kap', 224, 740, 362, 761.4), kp, 1.2, MARMER, 14, Polygon([(x, y+6.4) for x, y in K]+[(367, 760.4), (219, 760.4)]).buffer(0))
    [plak(g, q, T-2.4, T, MARMER) for d in B('band', 256, 769, 330, 788) for q in delen(d.intersection(Point(293, Y0).buffer(70.8)).difference(Point(293, Y0).buffer(58.6))) if q.area > .5]
    for naam, v, d in (('relief1', (270.4, 859.6, 315.4, 873.4), T+5), ('relief2', (275, 918.6, 311.4, 932), T+4)): plak(g, box(*v), d-1, d+1, MARMER); [plak(g, q, d-2.4, d, MARMER) for q in B(naam, *v)]
    # beelden, hermen en de plank met bustes
    F = lambda naam, v, d, **k: beeld_96(g, B_96, naam, v, d, **k)
    F('beeld1', (103.4, 851.6, 126.6, 894), T+9); plak(g, (105, 893.4, 121, 897), T-2, T+16, N); plak(g, (218.6, 900.4, 367.4, 904), T-6, T+5, MARMER)
    for x in (222.6, 246, 269.4, 293, 316.6, 340, 363.4): [plak(g, (x-2.4+1.9*i, 904, x-1.2+1.9*i, 914), T-3-(.6 if i == 1 else 0), T+5, N) for i in range(3)]; plak(g, (x-2.8, 904, x+2.8, 906), T-4.6, T+5, N)
    F('bustes', (218.8, 884.4, 367.4, 900.4), T-1, hoog=4., cel=.55, top=1.8, dik=3., sluit=.8)
    F('beeld2', (186, 874.4, 202.4, 912.4), T-20); plak(g, (187.6, 913, 200.4, 933), T-27, T-13, N); plak(g, (186.6, 912, 201.4, 915), T-28, T-12, N)
    F('beeld3', (163.6, 856.6, 173.2, 893), 14); plak(g, (163.6, 893.4, 172.6, 917.4), 7, 21, N)
    F('beeld4', (381.6, 871, 392.4, 911), T-14); plak(g, (381, 912, 393, 933), T-21, T-7, N); plak(g, (380.4, 911, 393, 914), T-22, T-6, N)
    for naam, x, y0, y1, d in (('herm1', 178.4, 873, 917.6, T-6), ('herm2', 212, 869.4, 933, T-8), ('herm3', 375.4, 872, 933, T-8)): y = y0+(18.6 if x < 200 else 21.6 if x < 300 else 11); F(naam, (x-5.4, y0, x+5.4, y), d, hoog=4., top=1.8, dik=3.); plak(g, (x-2.8, y, x+2.8, y1), d-2.8, d+2.8, MARMER); plak(g, (x-3.4, y-.8, x+3.4, y+1), d-3.4, d+3.4, MARMER)
    for x in (142, 83.6): plak(g, (x-1.9, 893, x+1.9, 917), T-9, T-5.4, MARMER); buste_96(g, x, 893.4, 8, T-7.2)


# ---- 5: collegezaal van de Physica te Delft, half ----
def fig_5(g):
    T = 100; oh = [((626.4, 0, 700, 1440), GEEL)]; Z = 78
    snij(g, '617.4,1069.6 621.4,1069.6 621.4,1064.6 630.6,1067.4 631.6,1069 643,1069 641.4,1076 640.4,1079.8 634,1080 630.6,1086 630.6,1145.4 618,1145.4', T, huid=oh); snij(g, '618,1239 630.6,1239 630.6,1245.4 637.4,1247.4 636,1254 632,1254.6 630.6,1258 630.6,1297 618,1297', T, huid=oh); snij(g, '618,1385.4 630.6,1385.4 630.6,1401 634,1403 632,1407 630.6,1408.6 630.6,1425 632,1426 632,1437 634,1439 634,1467 640,1477 640,1481.6 608.6,1481.6 608.6,1477 615.6,1467 615.6,1433.4 618,1433.4', T, huid=oh)
    for y0, y1 in ((1145.4, 1239), (1297, 1385.4)):
        V = [(0, 16), (58, 92)]; zijmuur(g, 618, 630.6, y0, y1, T, [(a, e, y0, y1) for a, e in V], huid=[(626.4, 630.6, GEEL)])
        for a, e in V: zijraam(g, 624.6, a, e, y0, y1, 2 if a else 1, 4, 2.4); langs(g, box(a, y1-1.4, e, y1), 616, 623, HOUT); langs(g, box(a-3, y1, e+3, y1+2.6).intersection(box(0, 0, T, 9999)), 629, 633.4, N)
    # gangmuren
    snij(g, '359.4,1133 366.6,1133 366.6,1467 374.6,1477 374.6,1482 349.8,1482 349.8,1477 357.4,1467 357.4,1433.4 359.4,1433.4', T); snij(g, (409.6, 1133, 414.6, 1190.4), T); snij(g, (409.6, 1253, 414.6, 1348), T); snij(g, '405,1423 415.6,1423 415.6,1466.6 423,1477 423,1482 397.4,1482 397.4,1477 405,1466.6', T)
    for y0, y1, D in ((1190.4, 1253, 24), (1348, 1423, 24)): zijmuur(g, 409.6, 414.6, y0, y1, T, [(0, D, y0, y1)]); [langs(g, box(0, y0-4, D+4, y1).difference(box(-1, y0, D, y1)), x, x+1.6, HOUT) for x in (408, 414.6)]
    # vloeren met hun balken in doorsnede
    for a, e, xs, y, dek, h, pl in ((302, 632-13, (323, 348.4, 372.8, 398, 422.6, 448, 473.4, 502, 530.2, 559, 587, 614.6), 1123.4, 3.4, 5.8, (302, 618)), (414.6, 618, (417, 441.8, 466.8, 491, 517, 540.6, 567.2, 592.2, 615.6), 1253.2, 3.2, 6, (414.6, 618)), (367, 618, (369.6, 407.6, 418, 447, 474, 502.2, 529, 557.6, 585.8, 613.6), 1422.6, 3.6, 7.2, None), (189, 359.4, (191, 208.6, 228, 249, 270, 289.6, 312.8, 334.6, 353.4), 1422.6, 3.6, 7.2, None)):
        planken(g, a, e, y, y+dek, T, 7); kopbalken(g, xs, y+dek, y+dek+h, 5.8, T); pl and snij(g, (pl[0], y+dek+h, pl[1], y+dek+h+(4.4 if y < 1200 else 3.4)), T, WIT, MORTEL)
    for y0, y1 in ((1253.2, 1266), (1324.6, 1338)): balkvloer(g, 366.6, 409.6, y0, y1-4, T, 3.2, 0, over=0, dik=5, eerste=3); snij(g, (366.6, y1-4, 409.6, y1), T, WIT, MORTEL)
    # achterwand van de kamers en de gang
    plak(g, (366.6, 1137, 618, 1423), T, T+6, WIT); sch = 'r1.4+1 o3+2.4 r1+1 o2.4+2 r1+.6'
    for a, e, y0, y1, l in ((414.6, 618, 1137, 1142.6, sch), (414.6, 618, 1266, 1276, sch), (414.6, 618, 1282.6, 1293.4, 't2+1.4 r3+.6 o3+2 r1.4+1 r1+.6'), (414.6, 618, 1246.4, 1253, 'r5+2 o1.4-1.2'), (414.6, 618, 1417.6, 1422.6, 'r3.8+2 o1.4-1.2'), (366.6, 409.6, 1266, 1270, 'o2+1.4 r1+.6')): wandlijst(g, a, e, y0, y1, T, l)
    for x0, y0, x1, y1 in ((417.4, 1145, 489.6, 1244.8), (541, 1145, 575.8, 1244.8), (578.4, 1145, 616, 1180.8), (417, 1296, 489.6, 1311), (540.4, 1296, 616, 1311), (417, 1313.6, 489.6, 1415.6), (540.4, 1313.6, 571.6, 1415.6), (370, 1139, 406.4, 1175)): g.paneel((x0+2.4, y0+2.4, x1-2.4, y1-2.4), 'r.8+1.2 o1.6-.4', -T, WIT)
    W = [box(499.4, 1231, 532, 1253), box(499, 1400, 532, 1423)]; plak(g, box(493.6, 1137, 537.6, 1253).union(box(493.6, 1266, 537.6, 1423)), T-6, T-.2, WIT, [Polygon([(q.bounds[0], q.bounds[3]), (q.bounds[0], q.bounds[1]+6), (q.bounds[0]+5, q.bounds[1]), (q.bounds[2]-5, q.bounds[1]), (q.bounds[2], q.bounds[1]+6), (q.bounds[2], q.bounds[3])]) for q in W])
    for q in W: plak(g, q, T-.6, T-.1, ZWART); y = q.bounds[1]; g.kroon(491.4, 540, y-3, 'r1.4+2 o3+3 r1.6+1', -T+6, y-9, T, ZWARTMARMER); g.lijst([(499, q.bounds[3]), (499, y+6), (504, y), (527, y), (532, y+6), (532, q.bounds[3])], 'r1.6+1.6 o1.8-.6', -T+6, 0, ZWARTMARMER)
    for v in ((497.4, 1145, 533.4, 1219.4), (497, 1296, 533.4, 1311), (497, 1313.6, 533.4, 1390.6)): g.paneel((v[0]+2, v[1]+2, v[2]-2, v[3]-2), 'r.8+1.2 o1.6-.4', -T+6, WIT)
    for x0, y0, x1, y1, P in ((585.6, 1190.6, 611.6, 1253, ((0, .2), (.24, .8), (.84, 1.))), (580.4, 1357, 609.6, 1422.6, ((0, .16), (.2, .78), (.82, 1.)))): g.deur((x0, y0, x1, y1), 2, P, -T+3, HOUT, 2.6, 'o1.2+.7'); g.lijst([(x0, y1), (x0, y0), (x1, y0), (x1, y1)], 'r2+2 r1-.4 o2.4+1.4 r1.4+.6', -T, 0, WIT, 1)
    plak(g, box(366.6, 1175, 409.6, 1253).difference(Polygon([(368, 1253), (368, 1189), (371, 1183), (377, 1180), (400, 1180), (406, 1183), (408.4, 1189), (408.4, 1253)])), T-5, T, WIT); plak(g, (366.6, 1175, 409.6, 1177.4), T-6.4, T, WIT); g.lijst([(371.4, 1419), (371.4, 1349), (404, 1349), (404, 1419)], 'r1.6+1.6 o2.4+1.4 r1+.4', -T, 0, HOUT, 1); g.deur((371.4, 1349, 404, 1422.6), 2, ((0, .3), (.34, 1.)), -T+2, HOUT, 3, glas=(1,)); wandlijst(g, 367.4, 408, 1338.4, 1343, T, 'r1+1 o2+2 r1.4+.6', HOUT)
    # de collegezaal: gemetselde achterwand, twee galerijen op ijzeren kolommen en de oplopende banken
    plak(g, (189, 1190, 359.4, 1330), T, T+6, WIT); g.blokken((189, 1330, 359.4, 1423), [1330, 1341, 1351.4, 1364.4, 1377, 1389.6, 1402, 1423], 27, (), -T, 1.2, N, T+6)
    for x0, y0, x1, y1, P in ((189, 1201, 210, 1252, ((0, .3), (.34, 1.))), (189, 1344, 213.4, 1398, ((0, .3), (.4, 1.)))): plak(g, (189, y0-4.4, x1+4.4, y1), T-1.6, T+1, HOUT, [box(180, y0, x1, y1)]); g.deur((x0, y0, x1, y1), 2 if y0 < 1300 else 2, P, -T+3, HOUT, 2.4, 'o1.2+.7')
    for i in range(5): a = 217+i*28.6; g.paneel((a+3, 1200, min(a+25, 358), 1210.6), 'r.8+1.4 o1.4-.4', -T, HOUT); plak(g, (a-1.4, 1196, a+1.4, 1212.4), T-2.6, T, HOUT)
    wandlijst(g, 189, 359.4, 1190.4, 1197, T, 'r1.4+1 o2.4+2.4 r1.4+1.4 r1.4+.6', HOUT); wandlijst(g, 212, 359.4, 1212.4, 1218.6, T, 'r1.4+1 r3+1 r1.4+1', HOUT)
    for y0, y1, h0, h1 in ((1251.4, 1262, 1228.6, 1251.4), (1325, 1331, 1305.4, 1325)):
        plak(g, (189, y0, 359.4, y0+3), Z-2, T, HOUT); [plak(g, (x-1.6, y0+3, x+1.6, y1-1), Z+1, T, HOUT) for x in (191, 213, 257, 281, 305, 353)]; plak(g, (189, y0+2.4, 359.4, y1), Z-1, Z+3, STAAL); wandlijst(g, 189, 359.4, y1, y1+(6 if y0 < 1300 else 9), Z+4, 'o2+1.4 r1.4+1 r2+.8', HOUT); plak(g, (189, y1, 359.4, y1+(6 if y0 < 1300 else 9)), Z+3, Z+6, HOUT)
    for x in (233.8, 328.6):
        for y0, y1 in ((1262, 1325), (1340, 1410)): g.draai(x, y1, 1.9, [(0, 1.4), (2, 1.4), (3, .4), (4.4, .6), (5, 0), (y1-y0-14, -.3), (y1-y0-13, .7), (y1-y0-11.6, .7), (y1-y0-11, -.2), (y1-y0-6, 1.6), (y1-y0-3, 3.2), (y1-y0, 3.6)], -Z, mat=STAAL)
    for i in range(29): x = 192.4+i*5.8; g.draai(x, 1249.6, .75, [(0, .3), (1.6, .3), (2.4, 0), (8, .5), (9, -.1), (15, -.1), (16, .4), (17, -.1), (18, 0)], -Z, mat=STAAL)
    plak(g, (189, 1230.4, 359.4, 1232.6), Z-1.6, Z+1.6, HOUT); plak(g, (189, 1248, 359.4, 1249.8), Z-.8, Z+.8, STAAL); [(plak(g, (x-1.4, 1231, x+1.4, 1251.6), Z-1.6, Z+1.6, STAAL), plak(g, (x-2.6, 1227.6, x+2.6, 1230.6), Z-2.6, Z+2.6, STAAL)) for x in (213, 234.4, 258.6, 281.4, 305, 328.8, 353.4)]
    plak(g, (189, 1305.4, 359.4, 1309.4), Z-2.4, Z+2.4, HOUT); plak(g, (189, 1320.4, 359.4, 1325), Z-2, Z+2, HOUT); [plak(g, (189+8.52*i+1.8, 1309.4, 189+8.52*(i+1)-1.8, 1320.4), Z-1, Z+1, HOUT) for i in range(20)]
    for i in range(8): y = 1398.6+i*3; plak(g, (189, y, 359.4, min(1422.6, y+3.2)), Z+2-(i+1)*8.4, Z+2-i*8.4+(0 if i else 20), HOUT); i and plak(g, (221, y-7, 352, y-5.8), Z+2-i*8.4-5.6, Z+2-i*8.4-1.8, HOUT); i and [plak(g, (x, y-6, x+1.4, y), Z+2-i*8.4-5, Z+2-i*8.4-2.4, HOUT) for x in (222, 264, 306, 350)]
    # plafond van de zaal met het glazen middenvak en de lichtschacht op de zolder
    snij(g, '302.4,1179.6 359.4,1179.6 359.4,1199 355,1193.4 350.6,1190 302.4,1190', T, WIT, MORTEL); snij(g, (295, 1184, 302.4, 1190), T, HOUT, KOPS); snij(g, (302.4, 1174, 306.6, 1180), T, HOUT, KOPS); plak(g, (189, 1179.6, 302.4, 1190), T-14, T, WIT)
    plak(g, (189, 1185, 295, 1185.8), 1, T-14, GLAS); [plak(g, (x-1, 1184, x+1, 1187), 0, T-14, HOUT) for x in (189.9+17.5*i for i in range(7))]; [plak(g, (189, 1183.8, 295, 1187.2), d, d+2, HOUT) for d in (0, 21, 42, 63, 84)]
    snij(g, '214.4,1170.4 219.4,1170.4 219.4,1180.6 214.4,1180.6', T-14, HOUT, KOPS); snij(g, (272, 1170.4, 306.6, 1174), T-14, HOUT, KOPS);
    for c, w in ((189, 25.4), (248.6, 34)):                              # kleine glazen kapjes boven het middenvak
        for s in ((1,) if c < 200 else (-1, 1)): balk_(g, (c, 1166.6), (c+s*w, 1171), .8, 0, T-14, GLAS); [balk_(g, (c, 1166.2), (c+s*w, 1170.6), 1.4, d, d+1.6, STAAL) for d in (0, 20, 41, 62, 84)]
        snij(g, (max(189, c-1.2), 1165, c+1.2, 1168), T-14, STAAL, STAAL)
    balk_(g, (250, 1151.6), (357, 1174.4), 1.2, 20, 60, LOOD); balk_(g, (250, 1157.6), (318, 1172.2), 1.2, 20, 60, LOOD); balk_(g, (330, 1168), (326.6, 1180), 1.4, 20, 60, LOOD)
    n = 13
    for d in (T-16,):                                                   # de latten rond de schacht en de balustrade op de zoldervloer
        for i in range(n): x = 192.6+i*8.62; plak(g, (x-1.6, 1125.6, x+1.6, 1170.4), d, d+1.6, HOUT); w = [(0, 1.5), (2.6, 1.5), (3, .5), (6, 1.9), (9, .6), (10.4, 1.3), (12, .5), (16, 1.9), (18, .6), (19.4, 1.5), (21.6, 1.5)]; plaatje(g, [(x-r, 1123.4-h) for h, r in w]+[(x+r, 1123.4-h) for h, r in reversed(w)], 1.6, -d-1, HOUT)
        for y in (1132, 1142, 1156): plak(g, (189, y, 302, y+2), d+1.4, d+3.4, HOUT)
        plak(g, (189, 1097.6, 306, 1101.8), d-1.4, d+3.4, HOUT); plak(g, (189, 1123, 306, 1126), d-1, d+3, HOUT)
    for i in range(10): d = 4+i*8.6; langs(g, box(d-1.6, 1137.6, d+1.6, 1174), 303, 304.6, HOUT); langs(g, [(d-1.5, 1123.4), (d-.5, 1120), (d-1.9, 1117), (d-.6, 1113), (d-1.3, 1111.6), (d-.5, 1110), (d-1.9, 1106), (d-1.5, 1101.8), (d+1.5, 1101.8), (d+1.9, 1106), (d+.5, 1110), (d+1.3, 1111.6), (d+.6, 1113), (d+1.9, 1117), (d+.5, 1120), (d+1.5, 1123.4)], 303, 304.6, HOUT)
    snij(g, (301.6, 1097.6, 306, 1101.8), T-12, HOUT, KOPS); snij(g, (301.6, 1137.6, 306, 1174), 2.6, HOUT, KOPS); plak(g, (301.4, 1101, 305.4, 1123.4), 0, 3, HOUT)
    # zolder: stijlen, regels, spanten, gordingen en het dak
    spant = (6, 86)
    for d in spant:
        for x in (249, 323.6, 398, 473.2):
            plak(g, (x-2.6, 991, x+2.6, 1123.4), d, d+5.2, HOUT); [plak(g, (x-5, y, x+5, y+5), d-1.6, d+6.8, HOUT) for y in (1043.6, 1069.2)]; plak(g, (x-3.4, 990.6, x+3.4, 997), d-1, d+6.2, HOUT)
        plak(g, (189, 986.4, 484, 991.4), d, d+5.2, HOUT); plak(g, (189, 1064.6, 551, 1069.4), d+.8, d+4.4, HOUT); plak(g, (474, 1044, 572, 1049), d+.8, d+4.4, HOUT); plak(g, (560.4, 1069.4, 620, 1074.8), d-.6, d+5.8, HOUT)
        balk_(g, (478, 989.6), (616, 1068), 6, d, d+5.2); balk_(g, (541.6, 1032), (614, 1123.4), 6.4, d+.4, d+4.8); balk_(g, (518, 1050.4), (562, 1069.4), 5, d+.9, d+4.3)
    for y0, y1 in ((1012, 1019), (1037.6, 1044)): plak(g, (252, y0, 512 if y0 < 1020 else 548, y1), T-8, T-4, HOUT)
    plak(g, [(189, 980), (441, 980), (486, 988), (618, 1064), (618, 1123.4), (189, 1123.4)], T, T+6, WIT, [box(180, 992, 243, 1064.6)]); g.raam((189, 992, 243, 1064.6), [207, 224.6], [1009.4, 1028, 1048], 2.4, -T+1, HOUT, 2.6)
    kopbalken(g, (210.4, 247.4, 286.4, 323.6, 361.8, 398, 437), 981.4, 986.4, 6, T); [snij(g, LineString([(x-4.4, y-2.5), (x+4.4, y+2.5)]).buffer(2.6, cap_style=2), T, HOUT, KOPS) for x, y in ((484, 988.6), (532, 1015.4), (576, 1040.8), (612, 1061.4))]
    dak = [(189, 979.4), (441, 979.4), (486, 986), (621.4, 1063.4)]; snij(g, LineString(dak).buffer(1, cap_style=2, join_style=2), T+6, HOUT, KOPS); plak(g, LineString([(189, 977.6), (441.4, 977.6), (486.6, 984.2)]).buffer(.7, cap_style=2, join_style=2), 0, T+6, LOOD)
    for i in range(24): a, e = i/24, min(1, (i+1.14)/24); p = lambda t, o: (486.4+135.6*t+o*.5, 984+77.4*t-o*.87); plak(g, [p(a, .2), p(e, 1.2), p(e, .2), p(a, -.6)], 0, T+6, LEI)
    # grond en de poer onder de zaal
    for a, e, y in ((189, 357.4, 1441), (367, 405, 1432), (415.6, 615.6, 1451), (634, 668, 1451)): snij(g, (a, y, e, y+13), T, GROND, GROND)
    snij(g, '244,1433.4 253,1433.4 253,1452 258.4,1461.6 238.4,1461.6 244,1452', T, N, BAK)


# ---- 6: spoorweghalte, links over de wachtkamer en rechts over de woning ----
def fig_6(g):
    T = 96; L = lambda x: 716.6+(547-x)*(796.6-716.6)/(547-395); R = lambda x: 716.6+(x-547)*(800-716.6)/(705-547)
    # muren en grondslag
    snij(g, '429.2,783 437.8,783 437.8,907 441.6,907 441.6,934.8 424.2,934.8 424.2,922.8 427,922.8 427,907 429.2,907', T, huid=[((0, 0, 431, 910), GEEL), ((0, 900, 999, 999), N)])
    snij(g, '664.8,784.6 672.2,784.6 672.2,828 660.8,828 660.8,824 664.8,824', T, huid=[((670, 0, 999, 999), GEEL)]); snij(g, '661,877.4 669.4,877.4 669.4,905.6 671.4,905.6 671.4,935 650.6,935 650.6,916 654.6,916 654.6,909 661,909', T, huid=[((667, 0, 999, 906), GEEL), ((0, 906, 999, 999), N)])
    V = [(0, 15), (52, 82)]; zijmuur(g, 660.8, 669.6, 828, 877.4, T, [(*v, 828, 877.4) for v in V], huid=[(667, 669.6, GEEL)])
    for a, e in V: zijraam(g, 666.4, a, e, 828, 877.4, 2 if a else 1, 3, 2); langs(g, box(a, 876, e, 877.8), 658.6, 666, HOUT)
    snij(g, (546.2, 824.6, 550, 905.6), T, WIT, BAK)
    # grond onder en naast het gebouw
    snij(g, (441.6, 908, 650.6, 922), T, GROND, GROND); snij(g, (409.6, 918, 424.2, 930), T, GROND, GROND); snij(g, (671.4, 918, 693.6, 930), T, GROND, GROND)
    snij(g, (437.8, 905.4, 546.2, 908.2), T, HOUT, KOPS); snij(g, (550, 905.4, 661, 908.6), T, HOUT, KOPS)
    # wachtkamer: balkenplafond op een onderslag, wand met lambriseering
    planken(g, 429.4, 547, 782.8, 786.4, T); kopbalken(g, [440.2, 461.8, 483.8, 504.8, 525, 544.6], 786.4, 791, 7, T)
    for d in (34, 76): plak(g, (437.8, 791, 547, 795.4), d, d+7, HOUT); plak(g, (437.8, 795.4, 452, 803), d+1, d+6, HOUT, [Polygon([(441, 803.4), (452.4, 795.4), (452.4, 803.4)])])
    plak(g, (437.8, 786.4, 546.4, 906), T, T+6, WIT); wandlijst(g, 437.8, 546.2, 791, 795.4, T, 'o3+2.4 r1.4+1'); wandlijst(g, 437.8, 546.2, 798.4, 801, T, 't1.6+1 r1+.4')
    for a, e in ((440.4, 482.4), (485.8, 545.4)): g.paneel((a, 804, e, 873.6), 'r1+1.2 o1.6-.6', -T, WIT)
    wandlijst(g, 437.8, 522.4, 876.4, 882.6, T, 'r1+1 o2+1.6 r1.2+1 r1-.6'); plak(g, (437.8, 882.6, 522.4, 886.6), T-1.6, T, HOUT); wandlijst(g, 437.8, 522.4, 902.4, 905.4, T, 'r2.4+2.4 o.8-1', HOUT)
    n = 25; [plak(g, (437.8+(522.4-437.8)*i/n+.35, 886.4, 437.8+(522.4-437.8)*(i+1)/n-.35, 902.6), T-1.2, T, HOUT) for i in range(n)]; plak(g, (437.8, 886.4, 522.4, 902.6), T-.5, T, HOUT)
    # het houten tochtportaal, doorgesneden
    snij(g, '518.4,818 548,818 548,826.6 530,826.6 530,842.6 526,842.6 526,838 521.8,838 521.8,826 520.4,823', 58, HOUT, KOPS); snij(g, (525.6, 842.6, 530, 905.4), 58, HOUT, KOPS); plak(g, (521.8, 838, 525.6, 905.4), 3, 7, HOUT); plak(g, (521.8, 838, 525.6, 905.4), 51, 55, HOUT)
    plak(g, (530, 837.8, 546.2, 842.6), 54, 58, HOUT); plak(g, (530, 826.6, 546.2, 838), 56, 57, GLAS); g.deur((530, 842.6, 546.2, 905.4), 1, ((0, .3), (.34, 1.)), -53, HOUT, 2.4, 'o1+.6', glas=(1,)); [langs(g, box(d, 846, d+16, y1), 525.2, 526, HOUT) for d, y1 in ((10, 872), (31, 872))]
    # woning: zoldervloer, plafond, deur
    balkvloer(g, 547, 664.8, 817, 825, T, 3.4, 0, 16, 5.4, 4, over=0); snij(g, (550, 825, 661, 827.2), T, WIT, MORTEL); wandlijst(g, 550, 660.8, 827.2, 830.4, T, 'o2+1.6 r1+.8'); D = deur_96(g, (593.4, 846, 616.4, 905.4), T, 4.6, ((.0, .24), (.3, .74), (.8, 1.)), mat=HOUT)
    plak(g, (547, 827, 664, 906), T, T+6, WIT, [D]); wandlijst(g, 550, 588.6, 901.6, 905.4, T, 'r2.8+1.6 o1-.8'); wandlijst(g, 621.4, 660.8, 901.6, 905.4, T, 'r2.8+1.6 o1-.8')
    v = Polygon([(429.4, 786), (429.4, L(429.4)+6), (547, 724), (672, R(672)+6), (672, 817), (547, 817), (547, 786)]); plak(g, v, T, T+6, GEEL)
    # dak: gordingen, sporen, dakbeschot en pannen
    for f, p, q in ((L, 547, 396), (R, 547, 699)):
        s = 1 if q > p else -1; strook = lambda a, e, dx=0, dy=0: Polygon([(p, f(p)+a+dy), (q, f(q)+a+dy), (q, f(q)+e+dy), (p, f(p)+e+dy)])
        snij(g, strook(3.2, 5.0), T+6, HOUT, KOPS); m = (f(q)-f(p))/(q-p); lang = math.hypot(q-p, f(q)-f(p)); k = 26
        for i in range(k):                                              # rijen pannen, elke rij iets over de volgende
            a, e = p+(q-p)*i/k, p+(q-p)*min(k, i+1.12)/k; plak(g, [(a, f(a)+1.2), (e, f(e)-.2), (e, f(e)+2.2), (a, f(a)+3.1)], 0, T+6, PAN)
        for d in (1.5, 25, 48.5, 72, 92): plak(g, strook(5.0, 10.4), d, d+4.4, HOUT)
    plak(g, Point(547, 717).buffer(2.6, quad_segs=4), 0, T+6, PAN)
    for x, y, w, h in ((547, 726.6, 5.6, 9), (607.2, 756, 6.4, 7.4), (490, 755, 6.4, 7.4)): snij(g, (x-w/2, y-h/2, x+w/2, y+h/2), T, HOUT, KOPS)
    for d in (30, 78): balk_(g, (442, 780.6), (546, 728), 5, d, d+5); balk_(g, (652, 780.6), (548, 728), 5, d, d+5); plak(g, (508, 738.4, 586, 743.4), d-1, d+6, HOUT); plak(g, (544, 728, 550, 783), d, d+5, HOUT); balk_(g, (462, 783), (533, 744.6), 4, d+.6, d+4.4); plak(g, (547, 811.6, 664, 817), d, d+5, HOUT)
    snij(g, Polygon([(395, 787), (401.6, 787), (403.6, 791.4), (403.6, 793.6), (405, 798.4), (400, 795), (396, 791)]), T+6, LOOD, LOOD); [plak(g, (404.6, 794, 406.4, 806), d, d+1.4, STAAL) for d in (4, 50, 96)]; plak(g, LineString([(694, 797.6), (697, 800.6), (701.6, 800.6), (703.4, 797.2)]).buffer(1.1), 0, T+6, LOOD)


# ---- 7: winkelhuis te Parijs, opstand en doorsnede ----
P7 = [('905.4,971.6 914.6,971.6 914.6,977.2 931,977.2 931,987.6 919.6,987.6 919.6,992 908.4,992 908.4,986.4 905,984 903.6,980', 0), ('892,1041 895,1040 931,1040 931,1048 919.4,1048 919.4,1067.6 905.6,1067.6 905.6,1057.8 902.4,1056 901.8,1052.6 895,1051.8 894.6,1046 892,1044', 0),
      ('905.4,1114 905.4,1126 905,1132 901.4,1132 901.4,1135 904.8,1139 905.4,1147.4 919.4,1147.4 919.4,1136 931,1136 931,1125 919.4,1125 919.4,1118 912,1118 912,1114', 0), ('903,1199 912,1199 912,1205 919,1205 919,1209 931,1209 931,1220 919,1220 919,1240 905.4,1240 902.4,1236 901,1231 899.6,1227 899.6,1223 905.2,1223 905.2,1217 902.8,1212', 0),
      ('888.6,1306.4 892,1304.2 905.4,1304.2 912.4,1304.2 912.4,1306 932.4,1306 932.4,1319 919,1319 919,1330 905.4,1330 905.4,1326.6 896,1326.6 896,1323 899,1321.6 898.6,1318 892.4,1316 891,1311 888.6,1309', 0), ('909,1359 919,1359 919,1376 932.6,1376 932.6,1385.6 905.4,1385.6 905.4,1375 898.8,1374.6 896,1370.6 896,1367 905.4,1367 909,1367', 0)]


def fig_7(g):
    T = 46; W = 8                                                          # links de opstand, W is de dikte van het voorvlak
    X0, X1 = 754.6, 859.6; oms = lambda x0, x1, y0, y1, b: g.lijst([(x0, y1), (x0, y0), (x1, y0), (x1, y1)], f'r{b*.2}+1 o{b*.3}+1.6 r{b*.3}+.4 r{b*.2}+.8', 0, 0, N)
    O = [(807.6, 1069.6, 835.6, 1117.4), (740, 1069.6, 768, 1117.4), (807, 1148.4, 836.6, 1204.4), (740, 1148.4, 769.6, 1204.4), (808, 1242, 838, 1304), (740, 1242, 770, 1304)]; P = boogopening(796.4, 850.8, 1467, 1366.6); K = (740, 1384, 768.4, 1447); I = (740, 1331, 768.6, 1360)
    muur = box(X0, 1057, X1, 1326); gat = [box(*o) for o in O]; M = muur.difference(unary_union(gat)); plak(g, M, 0, 12, N); plak(g, box(X0, 1326, 865, 1467).difference(P).difference(box(*K)).difference(box(*I)), -1.2, 12, N)
    plak(g, [(X1-6, 1057), (X1, 1057), (X1, 1304), (X1-6, 1304)], 12, T, N); plak(g, P.buffer(.1), T-4, T, WIT); plak(g, box(796.4, 1464, 850.8, 1467), 0, T, N); langs(g, box(12, 1330, T, 1467), 791, 796.4, N); langs(g, box(12, 1330, T, 1467), 850.8, 856, N); plak(g, Polygon([*booglijn(823.6, 1366.6, 32.6), *booglijn(823.6, 1366.6, 27.2, 0, 180)]), 12, T-4, WIT)
    for o in O: x0, y0, x1, y1 = o; x0 = max(x0, X0); g.raam((x0, y0, x1, y1), 2 if x0 > X0 else 1, 4, 2.2, -6, HOUT, 1.2)
    # borstwering, kroonlijsten en waterlijsten
    for y0, y1, l, x in ((1204, 1215, 'o3+1.6 r2+.6 r1.6+1 r1.6+1 o2.4+1.4', X1), (1117.4, 1127, 'o2.4+1.6 r2+.6 r1.6+1 r2+1.2', X1), (1040, 1057, 'r3+1 r1.4+1 r4+1 r1.2+3 o2+2 r1.6+.6 z3+3 r1+.4', X1), (1304, 1320, 'r3+1 o2+1.4 r5+1 r1.4+3 r1.6+1 o3+3 r1.4+.4', 866), (1326.4, 1329.8, 't2.2+1.6 r1+.6', 865), (980, 991.6, 'r3+1 o2+1.4 r2+1 r1+1.6 o2.4+2 r1+.4', X1)): g.kroon(X0, x, y1, l, 0 if y0 != 980 else -4, y0, 12, links=0)
    for x0, x1, y0, y1, n, u in ((X0, X1, 1048, 1050.8, 24, 2.6), (X0, 866, 1311.4, 1314.4, 10, 3)): g.tanden(x0, x1, y0, y1, n, u, 3)
    for i, (x0, y0, x1, y1) in enumerate(O):                             # omlijstingen, met een kroonlijst op de eerste en tweede verdieping
        b = (6, 5.4, 9)[i//2]; q = x0 < X0
        if not q: oms(x0, x1, y0, y1, b)
        else: g.lijst([(X0, y0), (x1, y0), (x1, y1)], f'r{b*.2}+1 o{b*.3}+1.6 r{b*.3}+.4 r{b*.2}+.8', 0, 0, N)
        if i > 1:
            a, e, t = x0-b, x1+b, (0, 1138.4, 1231.6)[i//2]; plak(g, (max(a, X0), t, e, y0-b), -3.2, 1, N); g.kroon(max(a, X0), e, t, 'r1.4+1.4 o2.4+2 r1.4+1.4 o1.6+1', 3.2, t-7.4, 2, links=0 if q else 1)
    # balkons: balusters tussen gemetselde penanten
    def balkon(x0, x1, y0, y1, u, pen, n):
        q = [(x0, x1)]
        plak(g, (x0, y0, x1, y0+3), -u-5, -u+2, N); plak(g, (x0, y1-3, x1, y1+.4), -u-4.4, -u+1.4, N); X = sorted([x0, *[v for p in pen for v in p], x1]); [plak(g, (a, y0+3, e, y1-3), -u-4.2, -u+1.2, N) for a, e in pen]
        for a, e in zip(X[::2], X[1::2]):
            k = max(1, round((e-a)/n)); g.balusters(a, e, k, y1-3, y0+3, 1.05, uit=u+1.4)
    balkon(X0, X1, 1024, 1040.4, 3, [(854.6, X1)], 6.4); balkon(X0, 866, 1277.4, 1304.4, 5, [(784.6, 798), (850.4, 866)], 3.8); plak(g, (863, 1277.4, 866, 1304.4), -4, 8, N); plak(g, (X1-3, 1024, X1, 1040.4), -2, 8, N)
    # zolderverdieping met stijlen, twee kleine frontons en het leien dak
    plak(g, (X0, 991, X1, 1040), 8, 14, N, [(774, 992, 803, 1040), (810, 992, 834.6, 1040), (841, 992, 853.6, 1040)]); [g.raam((a, 992, e, 1040), 2, 4, 1.8, -10, HOUT, 1) for a, e in ((774, 803), (810, 834.6), (841, 853.6))]
    for a, e in ((768.2, 773.6), (803.4, 809.8), (834.8, 840.8)): plak(g, (a, 991, e, 1040), 5, 9, N)
    for c in (755.6, 822): v = Polygon([(c-23, 981), (c, 971.2), (c+23, 981)]).intersection(box(X0, 0, X1, 999)); plak(g, v, 4, 16, N); p = [(max(c-24, X0), 981 if c > 800 else 971.4), *([(c, 971)] if c > 800 else []), (c+24, 981)]; g.lijst(p, 'r1+1.4 o1.6+1.4 r1+.6', -4, 0, N, 3)
    langs(g, Polygon([(9, 981), (24, 919), (T+30, 898), (T+30, 901), (26, 921.6), (12, 981)]), X0, X1, LOOD); langs(g, Polygon([(12, 981), (26, 921.6), (T+30, 901), (T+30, 981)]), X1-6, X1-1, N)
    for i in range(12): a, e = 981-5.2*i, 981-5.2*(i+1.12); k = lambda y: 9+(981-y)*15/62; langs(g, [(k(a)-1.4, a), (k(e)-.4, e), (k(e)+.3, e), (k(a)+.3, a)], X0, X1, LEI)
    # beganegrond: poort met geblokte omlijsting en de winkelpui
    g.boog(823.6, 1366.6, 27.4, 'r1.6+1.4 r2.4+.8 r1.4-.4 r2.2+1.4', 1.2, mat=N); g.sluitsteen(823.6, 1330.6, 1340.4, 9.6, 7.4, 6)
    for a, e in ((782, 796.4), (850.8, 865)): plak(g, (a, 1382, e, 1447.4), -3, 1, N); plak(g, (a-.8, 1447.4, e+.8, 1466.6), -4.4, 1, N); g.kroon(a, e, 1374.6, 'r1.4+1 o2.6+2 r1.6+1 r1.6+.6', 1.2, 1366.8, 4); g.kroon(a, e, 1382.4, 't1.6+1 r2+.6', 3, 1378.4, 4)
    for i in range(5): plak(g, (772.4 if i % 2 else 775, 1331+i*7, 781.6, 1336.6+i*7), -3, 1, N)
    g.kroon(X0, 782, 1374.6, 'r1.4+1 o2.6+2 r1.6+1 r1.6+.6', 1.2, 1366.8, 4, links=0, rechts=0); plak(g, (X0, 1361, 775, 1364), -3, 1, N); g.raam((X0, 1331, 768.6, 1360), 1, 1, 2, -4, HOUT, 1); g.raam((X0, 1384, 768.4, 1447), 1, 1, 2, -4, HOUT, 1); plak(g, (768.4, 1382, 772.4, 1467), -2.6, 1, N); plak(g, (X0, 1381.4, 775, 1384.4), -2.6, 1, N)
    plak(g, (X0, 1447, 768.4, 1467), 1, 6, HOUT); g.paneel((X0+2, 1449.6, 767, 1464.6), 'r1+1.2', -1, HOUT); [balk_(g, p, q, 1, -1.6, 1.4, STAAL) for p, q in (((757, 1450), (766, 1464)), ((766, 1450), (757, 1464)), ((761.5, 1450), (761.5, 1464)), ((757, 1457), (766, 1457)))]; plak(g, (X0, 1466.4, 868, 1469), -14, T, N)
    # rechts de doorsnede over de voorgevel
    T = 58; oh = [((0, 0, 906.4, 2000), N)]
    for v, _ in P7: snij(g, v, T, huid=oh)
    snij(g, '885,1466 934,1466 934,1476 920,1476 919.4,1485.6 880.2,1485.6 880.2,1466', T, N); snij(g, (889.8, 1277.8, 906, 1304.4), 9, N); [langs(g, box(d, 1277.8, d+7, 1304.4), 889.8, 896, N) for d in (36,)]
    langs(g, box(9, 1277.8, T, 1281), 889.4, 896.4, N); langs(g, box(9, 1301, T, 1304.4), 889.8, 896, N); [g.draai(893, 1301, 1.05, 'r1+.4 t1.4+.6 r1-.6 z6+.8 k3-.4 o6-.7 t1.4+.4 r1.4+.4', -d, 1281, mat=N) for d in (12, 16, 20, 24, 28, 32, 46, 50, 54)]
    snij(g, (894.2, 1024, 909, 1026.4), 1.6, N); langs(g, box(0, 1024, T, 1027), 893.8, 898.4, N); langs(g, box(0, 1037.6, T, 1040.4), 894, 898, N); [g.draai(896, 1037.6, 1., 'r1+.4 t1+.4 z4+.6 k2-.4 o3-.5 r1.4+.4', -d, 1027, mat=N) for d in range(4, 58, 6)]
    for y0, y1, x0, x1, xr in ((992, 1040, 908.6, 919, 913), (1067.6, 1114, 905.4, 919.2, 911.6), (1147.4, 1199, 905.4, 919, 911.6), (1240, 1304.2, 905.4, 919, 912.4), (1330, 1359, 905.4, 919, 910.6)):
        V = [(0, 13), (34, T+5)]; zijmuur(g, x0, x1, y0, y1, T, [(a, e, y0, y1) for a, e in V], huid=[(x0, x0+2, N)])
        for a, e in V:
            e = min(e, T); zijraam(g, xr, a, e, y0, y1, 1, 4 if y1-y0 > 35 else 2, 1.8, dik=1.2); v = box(a-5, y0-5, e+5, y1).difference(box(a, y0, e, y1)).intersection(box(0, 0, T, 9999)); langs(g, v, 902.6 if y0 > 1050 else 907, x0, N) if y0 < 1330 else None
    snij(g, '899,1326.6 901,1331 901,1340 899,1340', T, N, N); P_ = [(0, 20), (44, T+5)]; zijmuur(g, 898.8, 919, 1385.6, 1466, T, [(a, e, 1385.6, 1466) for a, e in P_], N); [langs(g, box(a, 1447.6, e, 1466), 897.6, 920, N) for a, e in ((20, 44),)]
    for y0, y1 in ((1053, 1060), (1138, 1142.6), (1232, 1237)): snij(g, (919.4, y0, 930.6, y1), T, WIT, MORTEL)
    balk_(g, (917, 978), (930.6, 959.6), 1.6, 0, T, LEI); [balk_(g, (921, 978), (931, 964.4), 2.6, d, d+3) for d in (1, 28, T-4)]


@blad(B_96, 'Onderdeelen: doorsneden', (-26, 12), 1579)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7): f(g)
