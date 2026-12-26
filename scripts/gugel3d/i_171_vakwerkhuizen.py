"""Gugel, plaat IV.33: vakwerkhuizen. Een tuinhuis met een open hal en een overdekte buitentrap, en een groot buitenhuis met een torenspits; elk van twee kanten, met de platte gronden van begane grond en verdieping."""
from copy import deepcopy
from i_161_tuinhuis import *
from i_158_woon_en_tuinhuis import delen_h, kilgoten
from i_170_vakwerkhuizen import muur, deur_h, voet_h, dwarskap, zijkap, dakkapel, schoorsteen, pionnen, balustrade, staaf_h, boog_h, spitsraam
from plan import plan, recht

B_171 = '205L'


# ---- Hulpfuncties ----
def steenvak(h, v, soort='h', uit=0., laag=3.4, strek=10., mat=BAK, tweede=GEEL):
    """Metselwerk als patroon in een vak: h liggende lagen, s schuine lagen, r een ruit van schuine lagen, k mandwerk. De tweede kleur wisselt de lagen af."""
    q = h.vorm(v); x0, y0, x1, y1 = q.bounds; cx, cy = (x0+x1)/2, (y0+y1)/2; S_ = []
    if soort == 'h': return stenen_h(h, q, laag, strek, uit, 2, mat, voeg=.5, y0=y0)
    if soort == 'k':
        m = laag*3
        for i in range(int((x1-x0)/m)+2):
            for j in range(int((y1-y0)/m)+2): S_ += [(box(x0+i*m, y0+j*m+a*laag, x0+(i+1)*m, y0+j*m+(a+1)*laag) if (i+j) % 2 else box(x0+i*m+a*laag, y0+j*m, x0+i*m+(a+1)*laag, y0+(j+1)*m), mat) for a in range(3)]
    else:
        n = int(math.hypot(x1-x0, y1-y0)/laag/2)+2
        for k in range(4 if soort == 'r' else 1):
            deel = Polygon([(cx, cy), (cx+900*math.cos(math.radians(90*k)), cy+900*math.sin(math.radians(90*k))), (cx+900*math.cos(math.radians(90*k+90)), cy+900*math.sin(math.radians(90*k+90)))]) if soort == 'r' else None
            for i in range(0 if soort == 'r' else -n, n):
                d = wentel_(box(cx+i*laag, cy-900, cx+(i+1)*laag, cy+900), 45+90*k, origin=(cx, cy)); S_.append((d if deel is None else d.intersection(deel), tweede if i % 3 == 1 else mat))
    for d, m in S_:
        for e in delen(d.buffer(-.28, join_style=2).intersection(q)): e.area > 1 and bk(h, e, uit, uit-2, m)
    bk(h, q, uit-.5, uit-2.6, MORTEL)


def steenwand(h, X, Y, hout=None, steen=None, ramen=None, uit=0., b=5., gewoon='h', dicht=(), **k):
    """Een vakwerkwand met metselwerk in patronen: `hout`, `steen` en `ramen` geven per vak (kolom, rij) de schoren, het patroon en de ruiten (nx, ny); `dicht` zijn vakken zonder vulling."""
    ramen = ramen or {}; vak = lambda i, j: (X[i]+b/2, Y[j]+b/2, X[i+1]-b/2, Y[j+1]-b/2); vakwand(h, X, Y, uit, 6, b, vul=None, kruis=hout or {}, gaten=[vak(*q) for q in ramen], **k)
    for i in range(len(X)-1):
        for j in range(len(Y)-1):
            if (i, j) in ramen: n = ramen[(i, j)]; spitsraam(h, vak(i, j), uit-.6, n[0], ny=n[1])
            elif (i, j) not in dicht: steenvak(h, box(*vak(i, j)).buffer(.4, join_style=2), (steen or {}).get((i, j), gewoon), uit-1.4)


def schoorboog(x0, y0, x1, y1, br, n=10):
    """Een gebogen schoor: staand vanaf (x0, y0) en liggend aankomend op (x1, y1)."""
    return band_h([((1-t)**2*x0+2*t*(1-t)*x0+t*t*x1, (1-t)**2*y0+2*t*(1-t)*y1+t*t*y1) for t in (i/n for i in range(n+1))], br)


def veelhoek(cx, cu, a, n, draai=0.):
    """De zijden van een regelmatige toren met apothema a: paren van punten (x, uit), van buiten gezien van links naar rechts; de eerste zijde ligt voor."""
    r = a/math.cos(math.pi/n); P = [(cx+r*math.cos(t), cu+r*math.sin(t)) for t in (math.radians(90+180/n+draai-360*i/n) for i in range(n+1))]; return list(zip(P, P[1:]))


def krulhek(h, x0, x1, y0, y1, uit=0., n=3, punt=0.):
    """Een ijzeren hek met krullen tussen twee staven."""
    w = (x1-x0)/n; m = (y0+y1)/2; r = min(w*.27, (y1-y0)*.26); [bk(h, (x0, y, x1, y+1.6), uit, uit-1.8, STAAL) for y in (y0, y1-3)]
    for i in range(n+1): bk(h, (x0+i*w-.8, y0-punt, x0+i*w+.8, y1), uit+.3, uit-2, STAAL); punt and h.knop(x0+i*w, y0-punt, 1.6, 'o1+1.2 r.6', uit-.8, STAAL)
    for i in range(n): x = x0+(i+.5)*w; h.krul(x-w*.2, m-r*.25, r, uit-1.8, 1.6, 1, 60, STAAL); h.krul(x+w*.2, m+r*.25, r, uit-1.8, 1.6, 1, 240, STAAL)


def balkkoppen(h, X, y, uit, b=5., mat=HOUT):
    for x in X: bk(h, (x-b/2, y, x+b/2, y+b), uit, uit-6, mat)


# ---- Fig. 1 en 2: het tuinhuis ----
CA, XL, XR, DA = 833., 722., 942., 431.                                 # as van de voorgevel, zijwanden en diepte
LEI_A = dict(b=11., h=7.4)


def toren_a(g):
    """De achtkante toren op de voorste kap, met een krans van topgeveltjes halverwege de spits."""
    for a, e in veelhoek(CA, -40, 46, 8):
        def zijde(h, l):
            m = l/2; G = Polygon([(m-12, 472), (m-12, 430), (m-8, 421), (m, 416), (m+8, 421), (m+12, 430), (m+12, 472)]); planken = [box(0, 474+i*6.4, l, 480+i*6.4-.3) for i in range(6)]
            bk(h, (0, 408, l, 474), -1, -5, HOUT, [G]); venster_h(h, G, 2, [444], -1.4, 3.4, 1.4, 1); [bk(h, d, -.6, -4) for d in planken]; bk(h, (0, 472, l, 475.4), 1.4, -3); bk(h, (-1, 404, l+1, 411), 2.4, -5)
            for x in (0, l): paal(h, (x, 411), (x, 512), 6, 1.6, -5, 1)
        wandvlak(g, a, e, zijde)
    P = [(2.6, 205), (8, 236), (15, 285), (23.6, 320), (31, 367), (55, 405)]; spits_h(g, CA, -40, 8, P, 8.4, 7.2, rib=1); romp(g, CA, 8, [(54, 404.6), (54, 408), (50, 408)], HOUT, 22.5, -40)
    for y, r in ((236, 8.6), (266, 12.8)): romp(g, CA, 8, [(r, y-1), (r+1.6, y-1), (r+1.6, y+1), (r+.4, y+1)], LOOD, 22.5, -40)
    romp(g, CA, 8, [(20, 316), (26, 316), (27, 318), (27, 321), (23.6, 322)], LOOD, 22.5, -40)
    for i in range(8):
        straal(g, CA, lambda h: dakkapel(h, 0, 25.6, 13, 317, 301, 288, lambda y: 15+(y-285)*.246, 5, 4, over=1.2, raam=0), (i*45,), -40)
        straal(g, CA, lambda h: hals(h, 0, 24.4, [(1.8, 320), (1.8, 300), (2.4, 299), (1.2, 296), (.8, 286), (2, 284.6), (.9, 283), (.1, 277)], LOOD), (i*45+22.5,), -40)


def linkerkant_a(h, l):
    """De lange gevel met de buitentrap, in de maten van fig. 2: x loopt van achter naar voren, uit wijst naar links."""
    hoofd = lambda y: 11-(508-y)/1.369
    # verdieping
    X = [231, 299, 328, 357.5, 387, 416, 445.5, 475, 504, 533, 570]; steenwand(h, X, [513, 546, 566, 640], hout={(9, 0): '/', (0, 0): '-'}, steen={**{(i, 0): 'r' for i in range(1, 9)}, **{(i, 1): 'k' for i in range(1, 10)}, (9, 0): 'k'}, dicht=[(0, 0), (0, 1), (0, 2)])
    steenwand(h, [145, 170, 192, 213, 227], [513, 543, 584, 622, 640], ramen={(1, 1): (1, 3), (3, 1): (1, 3)}, steen={(0, 0): 's', (1, 0): 'r', (2, 0): 's', (3, 0): 'r', (2, 1): 'k', (1, 2): 's', (2, 2): 'r', (0, 2): 'k'}, hout={(0, 1): '\\', (3, 2): '/'})
    bk(h, (142, 509, 573, 514), 3, -6); balkkoppen(h, [150+i*29 for i in range(15)], 509, 8); bk(h, (302, 564, 573, 568), 1.6, -1)
    bk(h, (233.5, 513, 296.5, 634), -4, -6, WIT); deur_h(h, (244, 546, 286, 632), 2, 1.4, 5, 3, .6); [bk(h, (a, 516, e, 630), 0, -5) for a, e in ((236, 241), (289, 294))]; bk(h, (241, 536, 289, 541), .4, -5)
    # de overbouwde overloop met zijn topgevel
    dwarskap(h, 264, 425, 1.63, 47, 74, hoofd, 11, 7.4); kilgoten(h, 264, 425, 1.63, 46.6, hoofd, breed=3); f = lambda x, p=0.: 425+abs(x-264)*1.63+p*1.912; V = Polygon([(222, 503), (222, f(222, 2)), (264, f(264, 2)), (306, f(306, 2)), (306, 503)])
    veer_h(h, [(218, f(218, .6)), (264, f(264, .6)), (310, f(310, .6))], 6, 72, 68); binnen = V.buffer(-6, join_style=2); bk(h, V, 63, 60)
    for i in range(9):                                                  # schuine delen in de top: een ruit tussen twee driehoeken
        for s in (-1, 1): q = band_h([(264+s*60, 470+i*7-60), (264, 470+i*7)], 6.2).intersection(box(264 if s > 0 else 200, 0, 330 if s > 0 else 264, 999)).intersection(binnen); [bk(h, d, 64.4, 63) for d in delen(q)]
    bk(h, (222, 500, 306, 509), 66, 56); lig(h, 222, 228, 62, 0, 503, 509); lig(h, 300, 306, 62, 0, 503, 509)
    for x in (229, 300): staaf_h(h, x, 58, 509, 632, 4.6, kop_=6)
    for x, m in ((233, 262), (296, 267)): bk(h, schoorboog(x, 546, m, 512, 4.6), 60, 55)
    krulhek(h, 233, 296, 598, 629, 60, 3); lig(h, 224, 305, 64, 0, 629, 635, N)
    dwars_h(h, 228, lambda w: (stenen_h(w, box(1, 512, 54, 630), 6.6, 9, 3, 1.4, LEI, voeg=.4, y0=512), bk(w, (1, 512, 54, 630), 1.4, -2.6)))
    # het schuine dak van de trap en het lessenaarsdak ernaast
    y_ = lambda x: 502+(x-300)*127/175
    dakschild(h, [(298, 0, y_(298)), (479, 0, y_(479)), (479, 62, y_(479)), (298, 62, y_(298))], 11, 7.4, dik=3, buiten=(.1, 0)); bk(h, band_h([(297, y_(297)+4), (480, y_(480)+4)], 9), 66, 56); bk(h, band_h([(297, y_(297)-1.6), (480, y_(480)-1.6)], 2.6), 68, 55)
    dakschild(h, [(385, 0, 566), (577, 0, 566), (577, 78, 633), (479, 78, 633)], 11, 7.4, dik=3, buiten=(0, 1)); lig(h, 478, 576, 76, 71, 634, 639)
    # zuilen en bogen op de trap
    tr = lambda x: 632+(x-300)*133/170; K = [301, 343, 386, 430, 474]
    for x, y1 in zip(K[1:], (650, 692, 730, 766)): staaf_h(h, x, 57, y_(x)+8, y1, 3.8, kop_=6)
    for a, e in zip(K, K[1:]):
        m = a+(e-a)*.5; bk(h, unary_union([schoorboog(a+3, y_(a)+58, m, y_(m)+9, 4), schoorboog(e-3, y_(e)+36, m, y_(m)+9, 4)]).intersection(Polygon([(a, y_(a)+4), (e, y_(e)+4), (e, 900), (a, 900)])), 59, 55)
    # trap, wang en gemetselde onderbouw met de poort
    n = 17
    for i in range(n): lig(h, 300+i*10, 310+i*10, 57, .2, 632+i*7.84, 632+(i+1)*7.84, N)
    wand = Polygon([(236, 632), (300, 632), (472, tr(472)), (472, 797), (236, 797)]); poort = Polygon([(338, 798), (338, 775), *[(382.5+44.5*math.cos(math.radians(t)), 775-44*math.sin(math.radians(t))) for t in range(180, -1, -10)], (427, 798)]); raam = box(289, 718, 305, 745)
    stenen_h(h, wand.difference(poort.buffer(9)).difference(box(283, 714, 311, 749)), 5.4, 15, 60, 2, BAK, voeg=.7, y0=632); bk(h, wand.difference(poort).difference(raam).buffer(-.3), 58.2, 50, MORTEL)
    for i in range(37):
        t = [math.radians(180-(i+j)*180/37) for j in (0, 1)]; d = Polygon([(382.5+r*math.cos(a), 775-r*math.sin(a)) for r, a in ((45, t[0]), (53, t[0]), (53, t[1]), (45, t[1]))]).buffer(-.35, join_style=2); bk(h, d, 60.8, 52, BAK if i % 2 else GEEL)
    bk(h, box(283, 714, 311, 749).difference(raam), 61.6, 52, N); venster_h(h, raam, 1, 2, 57, 4, 1.4, 1); lig(h, 336, 430, 8, 6, 728, 797, MORTEL); bk(h, box(329, 775, 338, 797).union(box(427, 775, 436, 797)), 60.6, 52, N)
    bk(h, band_h([(303, tr(303)-1), (466, tr(466)-1)], 8), 63, 56, N)
    for x in (300, 343, 386, 430): bk(h, (x-9, tr(x)-9 if x > 300 else 612, x+9, tr(x)+13 if x > 300 else 636), 65, 55, N)
    for a, e in ((309, 334), (352, 377), (395, 421), (439, 464)):       # de borstwering met ronde gaten
        L_ = band_h([(a, tr(a)-15), (e, tr(e)-15)], 15).intersection(box(a, 0, e, 999)); bk(h, L_, 60, 57, HOUT, [Point(a+(e-a)*(i+.5)/3, tr(a+(e-a)*(i+.5)/3)-15).buffer(3) for i in range(3)])
    bk(h, (226, 641, 262, 664), 64, 52, N); [bk(h, (238, 664+i*13.4, 238+(20 if i % 2 else 12), 664+(i+1)*13.4-.8), 61.4, 52, N) for i in range(8)]
    # het lage aanbouwtje met de zijdeur
    dakschild(h, [(136, 0, 640), (241, 0, 640), (241, 72, 670), (136, 72, 670)], 11, 7.4, dik=3, buiten=(0, 1)); lig(h, 138, 240, 70, 65, 671, 676)
    steenwand(h, [145, 168, 193], [678, 714, 757], ramen={(1, 0): (1, 3)}, hout={(0, 1): '\\', (0, 0): '|'}, steen={(0, 1): 'k', (1, 1): 'k'}, uit=60)
    deur_h(h, (198, 684, 236, 765), 2, 58, 5, 3, .35); bk(h, (195.6, 676, 238, 684), 60, 53); bk(h, (142, 757, 197, 766), 62, 52); [bk(h, schoorboog(a, 706, 217, 679, 3.6), 61.6, 58.4) for a in (199, 235)]
    for i in range(4): lig(h, 192-(i+1)*9, 242+(i+1)*7, 60+(i+1)*10, 0, 766+i*7.8, 766+(i+1)*7.8-.2, N)
    # dakkapellen
    dakkapel(h, 442, hoofd(470)+1, 28, 470, 435, 407, hoofd, 7, 5); dakkapel(h, 364, hoofd(391)+.6, 27, 391, 380, 374, hoofd, 7, 5, driehoek=1); stenen_h(h, box(239, 641, 477, 797), 5.4, 15, 0, 2, BAK, voeg=.7, y0=641); bk(h, (239, 641, 477, 797), -1.7, -8, MORTEL)
    hals(h, 264, 72, [(5, 432), (2.4, 424), (1, 404), (.1, 380)], LOOD); hals(h, 442, hoofd(470)+3, [(3, 410), (1, 400), (.1, 378)], LOOD); hals(h, 364, hoofd(391)+3, [(2, 376), (1, 370), (.1, 358)], LOOD)


def huis_a(g):
    wandvlak(g, (XL, -573), (XL, 0), linkerkant_a); toren_a(g)
    # ---- voorgevel van de verdieping ----
    X = [724.6, 765, 792, 819, 846, 873, 900, 939.4]
    steenwand(g, X, [517, 556, 601, 630], uit=0, hout={**{(i, 2): 'x' if i in (0, 2, 4, 6) else 'v' for i in range(7)}}, steen={(0, 0): 'k', (6, 0): 'k', (0, 1): 'k', (6, 1): 'k', **{(i, 2): 'r' for i in range(7)}}, ramen={(i, j): (1, n) for i in range(1, 6) for j, n in ((0, 2), (1, 3))})
    for s, a, e in ((1, 727, 768), (-1, 937, 896)): bk(g, band_h([(a, 563), (e, 628)], 5), 1.6, -.1)
    bk(g, (763, 598.6, 902, 603), 3, -.1); bk(g, (XL-1, 509, XR+1, 515), 3, -6); balkkoppen(g, [738+i*31.6 for i in range(7)], 509, 8); bk(g, (XL-54, 632, XR+3, 641), 1, -9); bk(g, (XL-54, 641, XR+3, 647), -1, -8)
    for i in range(24): bk(g, (677+i*11, 634.6, 682+i*11, 638.6), 2, .9)
    bk(g, [(648, 631), (XL+2, 631), (XL+2, 566)], -2, -5); [bk(g, d, -.8, -2.2) for i in range(10) for s in (0, 1) for d in delen(band_h([(686, 640-i*8), (686+(70 if s else -70), 710-i*8)], 7.3).intersection(Polygon([(657, 629), (XL-1, 629), (XL-1, 574)])))]; bk(g, band_h([(644, 633.6), (XL+3, 565.4)], 6), 1.6, -5)
    # ---- de open hal ----
    K = [676, 734, 793, 874, 932]
    for x in K: staaf_h(g, x, -8, 646, 768, 5, kop_=9); bk(g, (x-6, 628, x+6, 646), 2.4, -14)
    for a, e in zip(K, K[1:]): m = (a+e)/2; [bk(g, schoorboog(x, 678, m, 648, 5), -5, -11) for x in (a+4, e-4)]; a > 700 and krulhek(g, a+7, e-7, 740, 766, -6, 2 if e-a < 70 else 3)
    for x in (676, 938): dwars_h(g, x, lambda h: (bk(h, (-96, 632, 0, 646), 4, -4), [bk(h, schoorboog(a, 690, -52, 648, 5), 3, -3) for a in (-94, -11)]))
    dwars_h(g, 938, lambda h: krulhek(h, -94, -12, 740, 766, 1, 3)); dwars_h(g, 670, lambda h: krulhek(h, -94, -12, 740, 768, 1, 3, 6)); staaf_h(g, 676, -98, 646, 768, 4.4, kop_=8)
    lig(g, 672, XR-1, -9, -100, 630, 633); wandvlak(g, (XL, -96), (XR, -96), lambda h, l: (steenwand(h, [2.6, 12, 66, 82, 138, 154, 208, l-2.6], [648, 672, 726, 766], ramen={(1, 1): (2, 3), (5, 1): (2, 3), (1, 0): (2, 1), (5, 0): (2, 1), (3, 0): (2, 1)}, dicht=[(3, 1), (3, 2)]), deur_h(h, (84.5, 674.5, 135.5, 768), 2, .4, 5, 3, .6)))
    wandvlak(g, (946, 0), (946, -97), lambda h, l: (stenen_h(h, box(0, 771, l, 797), 5.2, 15, 0, 2, BAK, voeg=.7, y0=771), bk(h, (0, 771, l, 797), -1.7, -10, MORTEL))); lig(g, 668, 946, 0, -96, 764, 771, N); wandvlak(g, (740, 0), (946, 0), lambda h, l: (stenen_h(h, box(0, 771, l, 797), 5.2, 15, 0, 2, BAK, voeg=.7, y0=771), bk(h, (l-20, 771, l+1, 797), 2, -3, N), bk(h, (.4, 771, l, 797), -1.7, -10, MORTEL)))
    for i in range(4): lig(g, 668-(i+1)*9, 746+(i+1)*9, (i+1)*9, -96-(i+1)*3, 771+i*6.5, 771+(i+1)*6.5-.2, N)
    # ---- rechtergevel met de erker ----
    def rechts(h, l):
        steenwand(h, [2.6, 40, 80, 120, 160, 202, 276, 312, 352, 392, l-2.6], [513, 546, 590, 636], ramen={(1, 1): (2, 3), (3, 1): (2, 3), (7, 1): (2, 3), (8, 1): (2, 3)}, hout={(0, 1): '/', (9, 1): '\\', (0, 2): '/', (9, 2): '\\', **{(i, 2): 'x' for i in (1, 3, 7, 8)}}, steen={(i, 0): 'r' for i in range(10) if i != 5}); bk(h, (0, 509, l, 514), 3, -6); balkkoppen(h, [15+i*31 for i in range(14)], 509, 8); bk(h, (96, 633, l, 641), 3, -7)
        steenwand(h, [98.6, 140, 190, 240, 290, 340, 385, l-2.6], [644, 672, 726, 766], ramen={(1, 1): (2, 3), (3, 1): (2, 3), (5, 1): (2, 3)}, hout={(0, 1): '/', (6, 1): '\\', **{(i, 2): 'x' for i in (1, 3, 5)}})
    wandvlak(g, (XR, 0), (XR, -DA), rechts)
    for a, e, r in (((XR, -205), (982, -205), 1), ((982, -205), (982, -273), 2), ((982, -273), (XR, -273), 1)): wandvlak(g, a, e, lambda h, l: (steenwand(h, [2.6, l-2.6] if r == 1 else [2.6, l/2, l-2.6], [517, 552, 599, 634], ramen={(i, j): (1, n) for i in range(r) for j, n in ((0, 2), (1, 3))}, hout={(i, 2): 'x' for i in range(r)}), bk(h, (-1, 634, l+1, 642), 2, -6), bk(h, (-1, 510, l+1, 516), 2, -6)))
    kr = pad('942,641 981,641 980,646 B960,652,962,668,950,676 B944,682,943,688,942,692'); bk(g, kr, -206, -272); [bk(g, Polygon(kr).buffer(.8).intersection(box(XR+.2, 641, 999, 999)), u, u-7) for u in (-205.6, -235, -265.6)]
    # ---- achtergevel ----
    wandvlak(g, (XR, -DA), (XL, -DA), lambda h, l: (steenwand(h, [2.6, 44, 88, 132, 176, l-2.6], [513, 546, 590, 636], ramen={(1, 1): (2, 3), (3, 1): (2, 3)}, hout={(0, 1): '/', (4, 1): '\\', (1, 2): 'x', (3, 2): 'x', (0, 2): '/', (4, 2): '\\'}, steen={(i, 0): 'r' for i in range(5)}), bk(h, (0, 509, l, 514), 3, -6), bk(h, (0, 633, l, 641), 3, -7), steenwand(h, [2.6, 44, 88, 132, 176, l-2.6], [644, 672, 726, 766], ramen={(0, 1): (2, 3), (2, 1): (2, 3), (4, 1): (2, 3)}, hout={(1, 1): '\\', (3, 1): '/', **{(i, 2): 'x' for i in (0, 2, 4)}})))
    wandvlak(g, (XL, -DA), (662, -DA), lambda h, l: steenwand(h, [2.6, 30, l-2.6], [660, 678, 714, 766], hout={(0, 2): '/', (1, 2): '\\'})); wandvlak(g, (662, -333), (XL, -333), lambda h, l: bk(h, (0, 645, l, 797), 0, -5, MORTEL))
    # ---- voet ----
    voet_h(g, [(XR, -96), (XR, -DA), (662, -DA), (662, -331)], 766, 797, 2, 10.4, 30)
    # ---- hoofddak met schilden, erkerdak en schoorsteen ----
    A0, A1, E0, E1, xl, xr = -98., -337., 7., -442., 711., 955.
    for P, bu in (([(CA, A0, 341), (CA, A1, 341), (xl, E1, 508), (xl, E0, 508)], (-1, 0)), ([(CA, A0, 341), (CA, A1, 341), (xr, E1, 508), (xr, E0, 508)], (1, 0)), ([(CA, A0, 341), (xl, E0, 508), (xr, E0, 508)], (0, 1)), ([(CA, A1, 341), (xl, E1, 508), (xr, E1, 508)], (0, -1))): dakschild(g, P, buiten=bu, dik=3, **LEI_A)
    for a, e in (((CA, A0, 341), (xl, E0, 508)), ((CA, A0, 341), (xr, E0, 508)), ((CA, A1, 341), (xl, E1, 508)), ((CA, A1, 341), (xr, E1, 508)), ((CA, A0, 341), (CA, A1, 341))): stok(g, a, e, 1.9)
    R_ = [(925, -239, 435), (960, -239, 435)]; dakschild(g, [*R_, (993, -196, 508), (940, -196, 508)], buiten=(0, 1), dik=3, **LEI_A); dakschild(g, [*R_, (993, -282, 508), (940, -282, 508)], buiten=(0, -1), dik=3, **LEI_A); dakschild(g, [R_[1], (993, -196, 508), (993, -282, 508)], buiten=(1, 0), dik=3, **LEI_A); hals(g, 960, -239, [(4, 440), (2, 430), (1, 412), (3, 409), (.1, 405)], LOOD); stok(g, *R_, 1.8)
    schoorsteen(g, 933, -162, 15, 34, 520, 360, 5); lig(g, 929.6, 936.4, -156, -168, 352, 361, N)
    rechterkant = lambda h, l: dakkapel(h, 132, 11-(508-470)/1.369+1, 28, 470, 435, 407, lambda y: 13-(508-y)/1.369, 7, 5)
    wandvlak(g, (XR, 0), (XR, -DA), rechterkant)
    pionnen(g, B_171, 'vaan', (512, 141, 553, 204), 533, [(CA, -40, 0)], 1.4); pionnen(g, B_171, 'speer', (467, 300, 483, 340), 475, [(CA, A0, 0), (CA, A1, 0)])


def vloer_h(g, P, y0, y1, mat=N):
    """Een vlakke plaat met de omtrek P = (x, uit), tussen de hoogten y0 (boven) en y1."""
    g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), rond(Polygon([(x, -u) for x, u in P]).buffer(0)))


def spitskapel(g, c, br, y0, y1, top, hoofd, over=3., bl=5.4, bh=5., mat=LEI):
    """Een dakkapel met een hoge vierkante spits: br breed, van de dorpel y0 tot de goot y1, op een dak met `hoofd(y)` als uitsprong."""
    u = hoofd(y0)+.6; w = br/2; r = Polygon([(c-w*.5, y0-3), (c-w*.5, y1+8), (c-w*.3, y1+5), (c, y1+3.6), (c+w*.3, y1+5), (c+w*.5, y1+8), (c+w*.5, y0-3)]); bk(g, (c-w, y1, c+w, y0), u, u-3, HOUT, [r]); venster_h(g, r, 2, 3, u-.7, 2.4, .8, .6)
    for s in (-1, 1): dwars_h(g, c+s*(w-.7), lambda h: bk(h, [(u-2.8, y0), (u-2.8, y1), (hoofd(y1)-1, y1), (hoofd(y0)-1, y0)], .7, -.7, HOUT)); paal(g, (c+s*(w-1), y1), (c+s*(w-1), y0), 2.6, u+1, u-.2, .5)
    lig(g, c-w-over*.7, c+w+over*.7, u+over*.7, u-br-over*.7, y1-1.4, y1+1); bk(g, (c-w-1, y0-1, c+w+1, y0+1), u+1.4, u-2); m = y1-(y1-top)*.16
    spits_h(g, c, u-w, 4, [(.4, top), (w*.8, m), (w+over, y1-1.2)], bl, bh, mat, rib=.6); hals(g, c, u-w, [(.7, top+2), (.7, top-3), (1.9, top-5), (.7, top-7), (.1, top-16)], LOOD)


# ---- Fig. 3 en 4: het grote buitenhuis ----
CB, KB, UB = 339., 1.537, -137.                                         # as van de voorgevel, helling en plaats van de nok
hb = lambda y: UB+(y-1092)/KB                                           # uitsprong van het voorste dakschild op hoogte y
PB = dict(b=9.4, h=7.6, mat=PAN, vorm='rond')


def buitenlinks(h, l):
    """De zijgevel in de maten van fig. 4: x loopt van achter naar voren, uit wijst naar links."""
    ramen = lambda x0, x1, nx, uit: [spitsraam(h, (x0, y0, x1, y1), uit-.6, nx, ny=n) for y0, y1, n in ((1336, 1357, 1), (1357.4, 1400, 3))]
    X = [628.5, 655, 669, 743, 756, 782, 808, 830, 892, 914, 935]; vakwand(h, X, [1329, 1355, 1402, 1421], 0, 6, 5, gaten=[(671.4, 1335, 740.6, 1400), (832.4, 1335, 889.6, 1400)], kruis={**{(i, 1): c for i, c in ((0, '\\'), (3, '|'), (4, '/'), (5, '\\'), (6, '|'), (8, '|'), (9, '/'))}, **{(i, 2): 'x' for i in (0, 3, 4, 5, 6, 8, 9)}, **{(i, 0): '|' for i in (4, 5)}}, los=[band_h([(a, 1402), (e, 1421)], 4) for x in (681, 706, 731, 846, 876) for a, e in ((x-9, x+9), (x+9, x-9))])
    ramen(671.4, 740.6, 3, 0); ramen(832.4, 889.6, 3, 0); [bk(h, (x, 1399.6, e, 1404), 2.4, -.1) for x, e in ((668, 744), (829, 893))]
    bk(h, (610, 1313, 940, 1321), 13, -8); [bk(h, (616+i*19, 1321, 622+i*19, 1327.4), 11, -6) for i in range(17)]; bk(h, (624, 1322, 940, 1329), 2, -8)
    # verdieping achteraan, de open galerij vooraan
    X = [614.5, 643, 683, 700, 727, 767, 803]; muurdeel = dict(kruis={(0, 0): '\\', (2, 0): '|', (3, 0): '|', (5, 0): '|', **{(i, 1): 'x' for i in range(6)}}); vakwand(h, X, [1247, 1291, 1314], 11, 6, 5, gaten=[(645.5, 1249.5, 680.5, 1288.5), (729.5, 1249.5, 764.5, 1288.5)], **muurdeel)
    for a in (645.5, 729.5): spitsraam(h, (a, 1249.5, a+35, 1288.5), 10.4, 2, ny=3); bk(h, (a-3, 1288, a+38, 1292), 13, 10.9)
    bk(h, (610, 1238, 895, 1245), 13, -4); balkkoppen(h, [624+i*22 for i in range(12)], 1239, 15)
    for x in (805.5, 858, 910): paal(h, (x, 1245 if x < 900 else 1262), (x, 1313), 5.6, 11, 5.4, 1); 
    for a, e in ((808, 855.5), (860.5, 907.5)): [bk(h, d, 10, 6.4) for d in delen(unary_union([schoorboog(x, 1277, (a+e)/2, 1247, 4) for x in (a+1, e-1)]).intersection(box(700, 1246, 893, 1400)))]; balustrade(h, a, e, 1292, 1313, 10, 9, 2, 'spijl')
    bk(h, [(808, 1244), (896, 1244), (944, 1318), (808, 1318)], -20, -24, WIT); [bk(h, (x-2.5, 1246, x+2.5, 1313), -19, -20.1) for x in (822, 846, 876, 900)]; bk(h, (848.6, 1262, 873.4, 1313), -19, -20.1, HOUT, [(853, 1268, 869, 1292)]); bk(h, (853, 1268, 869, 1292), -19.6, -19.9, GLAS); lig(h, 805, 938, 10.6, -20, 1312, 1316)
    # het erkertje in de top, met zijn eigen zadeldak
    X = [778.6, 789, 818.4, 829.4]; vakwand(h, X, [1152, 1163, 1216, 1237], 14, 6, 5, gaten=[(791.5, 1165.5, 816, 1213.5)], kruis={(0, 1): '-', (2, 1): '-'}); spitsraam(h, (791.5, 1165.5, 816, 1213.5), 13.4, 1, ny=5)
    for x, s in ((778.6, 1), (829.4, 1)): dwars_h(h, x, lambda w: bk(w, [(8, 1149), (8, 1238), (-12, 1238), (-40, 1149)], 2.4, -2.4, WIT)); dwars_h(h, x, lambda w: [bk(w, d, 3.2, -3.2) for d in delen(unary_union([box(4, 1149, 8, 1238), box(-12, 1149, -8, 1238), box(-26, 1149, -22, 1196), box(-40, 1163, 8, 1167), box(-40, 1184, 8, 1188), band_h([(-10, 1188), (6, 1238)], 4)]).intersection(Polygon([(8, 1149), (8, 1238), (-12, 1238), (-40, 1149)])))])
    dwarskap(h, 804, 1092, 2., 30, 28, lambda y: -74+(y-1092)/1.64, 9.4, 7.6, PAN, 'rond'); f = lambda x, p=0.: 1092+abs(x-804)*2+p*2.236
    V = Polygon([(778, 1152), (778, f(778, 2)), (804, f(804, 2)), (830, f(830, 2)), (830, 1152)]); houtnet(h, [box(778, 1140, 830, 1146), boog_h(784, 1152, 824, 1152, 1112, 5), band_h([(792, 1141), (816, 1118)], 4), band_h([(816, 1141), (792, 1118)], 4), box(778, 1112, 830, 1116)], 23, 17, binnen=V); veer_h(h, [(774.6, f(774.6, .6)), (804, f(804, .6)), (833.4, f(833.4, .6))], 5, 27, 23)
    for x in (780, 828): dwars_h(h, x, lambda w: bk(w, pad('14,1152 26,1152 26,1157 B20,1160,16,1166,14,1178'), 2.4, -2.4))
    # dakhuisjes en schoorsteen op de achtervleugel
    for c in (662, 742): dakkapel(h, c, 16-(1240-1215)/1.32+.6, 26, 1215, 1204, 1190, lambda y: 16-(1240-y)/1.32, 6, 5, PAN, 'rond', driehoek=1)
    bk(h, [(626-3, 1425), (941, 1425), (941, 1458), (623, 1458)], -3, -12, MORTEL)


def buitenhuis(g):
    wandvlak(g, (108, -940), (108, 0), buitenlinks)
    # ---- begane grond, voorgevel ----
    Y = [1329, 1355, 1402, 1421]
    for s in (1, -1):
        def vleugel(h, l):
            X = [2.6, 27, 55, 79.4]; X = X if s > 0 else [l-x for x in X[::-1]]; vakwand(h, X, Y, 0, 6, 5, gaten=[(X[1]+2.5, 1357.5, X[2]-2.5, 1399.5)], kruis={**{(i, 0): '|' for i in range(3)}, (0, 1): '\\' if s > 0 else '|', (2, 1): '|' if s > 0 else '/', **{(i, 2): 'x' for i in range(3)}}); spitsraam(h, (X[1]+2.5, 1357.5, X[2]-2.5, 1399.5), -.6, 1, ny=3)
        wandvlak(g, (108, 0) if s > 0 else (488, 0), (190, 0) if s > 0 else (570, 0), vleugel)
    wandvlak(g, (258, 0), (420, 0), lambda h, l: (vakwand(h, [2.6, 38, 124, l-2.6], Y, 0, 6, 5, gaten=[(5.1, 1331.5, 35.5, 1399.5), (126.5, 1331.5, 156.9, 1399.5), (40.5, 1331.5, 121.5, 1424)], kruis={(i, 2): 'x' for i in (0, 2)}), [spitsraam(h, (a, 1331.5, e, 1399.5), -.6, 2, ny=5) for a, e in ((5.1, 35.5), (126.5, 156.9))], deur_h(h, (40.5, 1331.5, 121.5, 1423.5), 2, -.4, 5, 4, .6)))
    for a, e in (((189, 0), (221.5, 34)), ((221.5, 34), (258, 0)), ((420, 0), (456.5, 34)), ((456.5, 34), (489, 0))): wandvlak(g, a, e, lambda h, l: (vakwand(h, [2.4, 8, l-8, l-2.4], [1329, 1402, 1421], 0, 6, 5, gaten=[(10.5, 1331.5, l-10.5, 1399.5)], kruis={(i, 1): c for i, c in ((0, '|'), (1, 'x'), (2, '|'))}), spitsraam(h, (10.5, 1331.5, l-10.5, 1399.5), -.6, 2, ny=5)))
    bk(g, (96, 1318, 256, 1326), 9, -6); bk(g, (424, 1318, 582, 1326), 9, -6); balkkoppen(g, [104+i*18 for i in range(9)]+[432+i*18 for i in range(9)], 1319, 11)
    for x, s in ((108, -1), (570, 1)): bk(g, schoorboog(x+s*2, 1352, x+s*13, 1326, 4), 2, -4)
    # ---- het portaal met zijn schuine trappen ----
    vloer_h(g, [(190, -2), (221.5, 36), (258, 74), (420, 74), (456.5, 36), (488, -2)], 1420.6, 1427); vloer_h(g, [(192, -2), (221.5, 34), (258, 71), (420, 71), (456.5, 34), (486, -2)], 1313, 1325, HOUT)
    boog = Polygon([(297, 1459), (297, 1451), *[(339+42*math.cos(math.radians(a)), 1451-19*math.sin(math.radians(a))) for a in range(180, -1, -12)], (381, 1459)])
    wandvlak(g, (258, 71), (420, 71), lambda h, l: (stenen_h(h, box(0, 1427, l, 1458).difference(schuif_(boog, -258, 0)), 7.8, 24, 0, 2, N, voeg=.9, y0=1427), bk(h, box(.4, 1427, l-.4, 1458).difference(schuif_(boog, -258, 0)), -1.7, -10, MORTEL), krulhek(h, 40, l-40, 1436, 1457.4, -6, 4)))
    bk(g, (262, 1427, 416, 1458), 54, 50, GROND)
    for a, e in (((190, 0), (221.5, 34)), ((456.5, 34), (488, 0))): wandvlak(g, a, e, lambda h, l: (stenen_h(h, box(0, 1427, l, 1458), 7.8, 24, 0, 2, N, voeg=.9, y0=1427), bk(h, (.4, 1427, l-.4, 1458), -1.7, -8, MORTEL)))
    for a, e in (((221.5, 36), (258, 74)), ((420, 74), (456.5, 36))):
        def trap(h, l):
            for i in range(6): lig(h, 0, l, (i+1)*8, 0, 1427.2+i*5.15, 1427.2+(i+1)*5.15-.2, N)
            for x in (2, l-2): dwars_h(h, x, lambda w: (bk(w, band_h([(1, 1398), (52, 1430)], 4), 1.8, -1.8), bk(w, band_h([(1, 1410), (52, 1442)], 2.6), 1, -1), [bk(w, (q-1.6, 1394+q*.627, q+1.6, 1427+(q//8)*5.1), 1.6, -1.6) for q in (3, 27, 50)]))
        wandvlak(g, a, e, trap)
    for a, s in ((221.5, 1), (456.5, -1)): wandvlak(g, *(((a, 36), (a+36.5, 74)) if s > 0 else ((a-36.5, 74), (a, 36))), lambda h, l: bk(h, boog_h(2 if s > 0 else l-2, 1366, 28 if s > 0 else l-28, 1326, 1334, 4.6), -4, -9))
    for x in (292, 387): staaf_h(g, x, 66, 1326, 1421, 5, kop_=8); [bk(g, boog_h(x+s*4, 1368, x+s*30, 1327, 1332, 4.6), 69, 63) for s in (-1, 1)]; dwars_h(g, x, lambda h: bk(h, boog_h(62, 1368, 34, 1327, 1332, 4.6), 2.4, -2.4))
    for x in (260, 418): staaf_h(g, x, 69, 1326, 1421, 4, kop_=7)
    for a, e in ((264, 286), (298, 381), (393, 414)): balustrade(g, a, e, 1398, 1421, 68, max(2, round((e-a)/11)), 3, 'rond'); [hals(g, x, 66.6, [(3.4, 1398), (2, 1396), (4.4, 1392), (4.8, 1388), (3, 1386), (3.8, 1384.6), (3, 1384.6)], N) for x in ((a+e)/2,)]
    # ---- het voorblok ----
    def voorblok(h, l):
        X = [2.6, 18, 53, 113, 148, l-2.6]
        vakwand(h, X, [1232, 1291, 1314], 0, 6, 5, gaten=[(20.5, 1234.5, 50.5, 1288.5), (115.5, 1234.5, 145.5, 1288.5), (56, 1200, 110, 1330)], kruis={(0, 0): '\\', (4, 0): '/', **{(i, 1): 'x' for i in (0, 1, 3, 4)}}); [spitsraam(h, (a, 1234.5, a+30, 1288.5), -.6, 2, ny=4) for a in (20.5, 115.5)]; bk(h, (16, 1288, 54, 1292), 2.4, -.1); bk(h, (112, 1288, 150, 1292), 2.4, -.1)
        f = lambda x, p=0.: 1092+abs(x-l/2)*1.6+p*1.887; V = Polygon([(-1, 1230), (l/2, f(l/2, 3)), (l+1, 1230)]).difference(box(54, 1100, 112, 1240)); R = [box(-4, 1206, l+4, 1211), box(-4, 1180, l+4, 1184)]+[band_h([(a, 1230), (a+s*52, 1154)], 4) for a in (8, 34, 60, 106, 132, 158) for s in (-1, 1)]
        houtnet(h, R, 0, -6, binnen=V); bk(h, V.buffer(-.4), -1.4, -5, WIT)
    wandvlak(g, (257, 70), (422, 70), voorblok)
    bk(g, (253, 1224, 312, 1231), 81, 66); bk(g, (366, 1224, 426, 1231), 81, 66); bk(g, (254, 1312, 426, 1319), 73, 60); balkkoppen(g, [262+i*19.4 for i in range(9)], 1319, 74)
    for a, e in (((257, 0), (257, 70)), ((422, 70), (422, 0))): wandvlak(g, a, e, lambda h, l: (vakwand(h, [2.6, 18, 52, l-2.6], [1232, 1291, 1314], 0, 6, 5, gaten=[(20.5, 1234.5, 49.5, 1288.5)], kruis={(i, 1): 'x' for i in range(3)}), spitsraam(h, (20.5, 1234.5, 49.5, 1288.5), -.6, 2, ny=4), bk(h, (0, 1312, l, 1319), 2, -5)))
    dwarskap(g, CB, 1092, 1.6, 87, 83, hb, 9.4, 7.6, PAN, 'rond'); f = lambda x, p=0.: 1092+abs(x-CB)*1.6+p*1.887
    for s in (-1, 1): P = [(CB+s*86, f(CB+86, .6)), (CB+s*30, f(CB+30, .6))]; q = LineString(P).buffer(6.4, cap_style=2).intersection(Polygon([*P, (P[1][0], 1400), (P[0][0], 1400)])); bk(g, q, 82, 78)
    # ---- de spitse erker met de toren erboven ----
    for a, e in (((311, 66), (340, 95)), ((340, 95), (368, 66))): wandvlak(g, a, e, lambda h, l: (vakwand(h, [2.4, 8, l-6, l-1.6], [1163, 1203, 1226, 1232, 1291, 1314], 0, 6, 5, gaten=[(10.5, 1165.5, l-8.5, 1200.5), (10.5, 1234.5, l-8.5, 1288.5)], kruis={(1, 4): 'x'}), spitsraam(h, (10.5, 1165.5, l-8.5, 1200.5), -.6, 1, ny=3), spitsraam(h, (10.5, 1234.5, l-8.5, 1288.5), -.6, 1, ny=4), leien(h, box(0, 1204, l, 1226), 7, 5.6, 'rond', PAN), bk(h, (0, 1311, l, 1320), 2, -6), bk(h, (0, 1288.6, l, 1292), 2, -.1)))
    vloer_h(g, [(311, 64), (340, 94), (368, 64)], 1312, 1318, HOUT); bk(g, schoorboog(340, 1352, 340.1, 1320, 5), 92, 86)
    M = [(310.5, 95), (367.5, 95), (367.5, 38), (310.5, 38)]
    for a, e in zip(M, M[1:]+M[:1]):
        def torenwand(h, l):
            vakwand(h, [2.2, 9, 28.5, 48, l-2.2], [1084, 1131, 1158], 0, 5, 4.4, gaten=[(11.2, 1086.2, 26.3, 1128.8), (30.7, 1086.2, 45.8, 1128.8)], kruis={(1, 1): '\\', (2, 1): '/', (0, 1): '|'}, vul=WIT)
            for x in (11.2, 30.7): luik = Polygon([(x, 1128.8), (x, 1093), (x+3, 1088.4), (x+7.55, 1086.2), (x+12.1, 1088.4), (x+15.1, 1093), (x+15.1, 1128.8)]); bk(h, box(x, 1086.2, x+15.1, 1128.8).difference(luik), -.4, -4); delen_h(h, luik, 3.8, -1, 2); [(bk(h, (x+1, y, x+13, y+1.4), -.2, -1.1, STAAL), h.krul(x+11, y+.7, 2.4, -1, .8, 1, 0, STAAL)) for y in (1096, 1120)]
            bk(h, (-1, 1078, l+1, 1084), 2, -4); bk(h, (-1, 1156, l+1, 1162), 2, -5)
        wandvlak(g, a, e, torenwand)
    lig(g, 311, 367, 94, 39, 1157, 1161); spits_h(g, CB, 66.5, 4, [(.8, 916), (24, 1058), (35, 1078)], 8.4, 7, LEI, rib=1); lig(g, CB-34, CB+34, 100.5, 32.5, 1077.6, 1080)
    pionnen(g, B_171, 'windvaan', (326, 861, 352, 917), 339.4, [(CB, 66.5, 0)], 1.3)
    # ---- de schuine dakjes boven de trappen ----
    for s in (-1, 1): dakschild(g, [(CB+s*83, 3, 1234), (CB+s*151, 8, 1318), (CB+s*83, 78, 1318)], buiten=(s*.7, .7), **PB)
    # ---- hoofddak en achtervleugels ----
    dakschild(g, [(182, UB, 1092), (589, UB, 1092), (589, 10, 1318), (92, 10, 1318), (92, -41, 1240)], buiten=(0, 1), **PB); dakschild(g, [(182, UB, 1092), (92, -41, 1240), (92, -233, 1240)], buiten=(-1, 0), **PB); dakschild(g, [(182, UB, 1092), (589, UB, 1092), (589, -233, 1240), (92, -233, 1240)], buiten=(0, -1), **PB)
    for P, r, w, nok, ue in (((160, -340), -174, 68, 1150, -231), ((495, -394), -158, 86, 1126, -231)):
        for s in (-1, 1): dakschild(g, [(P[0], P[1], nok), (P[0], r, nok), (P[0]+s*w, ue, 1240), (P[0]+s*w, P[1], 1240)], buiten=(s, 0), **PB)
        stok(g, (P[0], P[1], nok), (P[0], r, nok), 2, mat=PAN)
        wandvlak(g, (P[0]+w-1, P[1]), (P[0]-w+1, P[1]), lambda h, l: (veer_h(h, [(0, 1241), (l/2, nok+.6), (l, 1241)], 6, 1, -3), houtnet(h, [box(0, 1204, l, 1210), box(l/2-3, nok, l/2+3, 1240), boog_h(14, 1240, l/2, nok+34, 1196, 5), boog_h(l-14, 1240, l/2, nok+34, 1196, 5)], -3, -8, binnen=Polygon([(2, 1241), (l/2, nok+3), (l-2, 1241)]))))
    stok(g, (182, UB, 1091.6), (589, UB, 1091.6), 2.2, mat=PAN); stok(g, (182, UB, 1092), (92, -41, 1240), 1.8, mat=PAN); stok(g, (182, UB, 1092), (92, -233, 1240), 1.8, mat=PAN)
    # ---- achter- en rechtergevels ----
    def kop(h, l, nok):
        m = l/2; V = Polygon([(0, 1320), (0, 1243), (m, nok+4), (l, 1243), (l, 1320)]); X = [2.6, l*.22, l*.4, l*.6, l*.78, l-2.6]; vakwand(h, X, [nok+20, 1200, 1245, 1291, 1315], 0, 6, 5, wand=V, gaten=[(X[1]+2.5, 1247.5, X[2]-2.5, 1288.5), (X[3]+2.5, 1247.5, X[4]-2.5, 1288.5), (X[2]+2.5, 1202.5, X[3]-2.5, 1240)], kruis={(0, 2): '\\', (4, 2): '/', (2, 2): 'x', **{(i, 3): 'x' for i in range(5)}, (1, 1): '/', (3, 1): '\\'})
        bk(h, (-1, 1313, l+1, 1328.6), 2, -8)
        [spitsraam(h, (X[i]+2.5, y0, X[i+1]-2.5, y1), -.6, n, ny=3) for i, y0, y1, n in ((1, 1247.5, 1288.5, 2), (3, 1247.5, 1288.5, 2), (2, 1202.5, 1240, 1))]
    wandvlak(g, (222, -328), (97, -328), lambda h, l: kop(h, l, 1150)); wandvlak(g, (571, -381), (419, -381), lambda h, l: kop(h, l, 1126))
    for a, e, c in (((222, -314), (108, -314), 'rr'), ((419, -225), (222, -225), '/rDr\\'), ((571, -381), (419, -381), '/rr\\'), ((222, -225), (222, -314), 'r/'), ((419, -381), (419, -225), '/rr\\')): muur(g, a, e, [1329, 1355, 1402, 1421], c, r=1, b=5)
    for a, e, c in (((419, -225), (222, -225), '/rxr\\'), ((222, -225), (222, -328), '/r\\'), ((419, -381), (419, -225), '/rr\\')): muur(g, a, e, [1246, 1250.6, 1291, 1315], c, r=1, b=5); wandvlak(g, a, e, lambda h, l: bk(h, (0, 1313, l, 1328), 2, -6))
    def rechts(h, l):
        X = [2.6, 40, 78, 116, 158, 200, 240, 285, 330, l-2.6]; V = Polygon([(0, 1330), (0, 1306), (137, 1096), (229, 1238), (l, 1238), (l, 1330)]); G = [(X[i]+2.5, 1248.5, X[i+1]-2.5, 1288.5) for i in (3, 5, 7)]+[(X[i]+2.5, 1357.5, X[i+1]-2.5, 1399.5) for i in (1, 3, 5, 7)]+[(X[3]+2.5, 1172.5, X[4]-2.5, 1202)]
        vakwand(h, X, [1125, 1170, 1204, 1246, 1291, 1317, 1329, 1355, 1402, 1421], 0, 6, 5, wand=V.union(box(0, 1300, l, 1424)), gaten=G, kruis={**{(i, 8): 'x' for i in range(9)}, **{(i, 4): 'x' for i in range(1, 9)}, (0, 7): '\\', (8, 7): '/', (2, 3): '/', (4, 3): '\\', (6, 3): '/', (8, 3): '/', (2, 7): '\\', (4, 7): '/', (6, 7): '\\', (2, 2): '/', (4, 2): '\\', (3, 2): 'x'}); [spitsraam(h, v, -.6, 2, ny=3) for v in G]; bk(h, (0, 1316, l, 1328), 2, -.1)
        veer_h(h, [(-9, 1317), (137, 1092.8), (229, 1241)], 7, 18, 14); [lig(h, x-3, x+3, 14, 0, y, y+6) for x, y in ((137, 1099), (70, 1202), (20, 1279), (200, 1200))]
    wandvlak(g, (571, 0), (571, -381), rechts)
    # ---- voet ----
    voet_h(g, [(222, -225), (222, -314), (108, -314), (108, 0), (190, 0)], 1425, 1458, 3, 10.6, 30); voet_h(g, [(488, 0), (571, 0), (571, -381), (419, -381), (419, -225), (222, -225)], 1425, 1458, 3, 10.6, 30)
    wandvlak(g, (108, -940), (108, 0), lambda h, l: [(bk(h, (a, 1437, e, 1458), 4, 2.4, N, [(a+2.4, 1439.4, e-2.4, 1460)]), bk(h, (a+2.4, 1439.4, e-2.4, 1458), 3.6, 3.1, GROND), [bk(h, (x-.6, 1439.4, x+.6, 1458), 4.4, 3.4, STAAL) for x in (a+(e-a)*q/5 for q in range(1, 5))]) for a, e in ((685, 723), (815, 841), (880, 906))])
    for a in (137, 517): bk(g, (a, 1437, a+25, 1458), 4, 2.4, N, [(a+2.4, 1439.4, a+22.6, 1460)]); bk(g, (a+2.4, 1439.4, a+22.6, 1458), 3.6, 3.1, GROND)
    # ---- dakkapellen, schoorstenen en bekroningen ----
    for c in (175, 505): spitskapel(g, c, 23, 1290, 1256, 1196, hb)
    for c in (218, 459): dakkapel(g, c, hb(1205)+.6, 32, 1205, 1194, 1181, hb, 6, 5, PAN, 'rond', driehoek=1); hals(g, c, hb(1205)+3, [(1.6, 1182), (1, 1176), (1.8, 1174), (.6, 1172), (.1, 1156)], LOOD)
    for c in (250, 428): schoorsteen(g, c, -172, 18, 18, 1160, 1062, 5, kap=8, rand=2.4)
    schoorsteen(g, 160, -272, 16, 14, 1170, 1121, 5, kap=7, rand=2.2)
    pionnen(g, B_171, 'p3', (77, 1059, 98, 1090), 87, [(85, UB+1, 1)]); pionnen(g, B_171, 'p4', (572, 1037, 588, 1090), 580.4, [(586, UB, 1), (495, -391, 35)]); pionnen(g, B_171, 'p5', (594, 1118, 612, 1150), 602, [(160, -337, 0)])


GEBOUWD = {}


def eens(g, doe):
    """Een heel huis maar een keer bouwen: geeft de delen van `doe` terug, elke keer als nieuwe kopie."""
    if doe.__name__ not in GEBOUWD: w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); GEBOUWD[doe.__name__] = w.d
    return deepcopy(GEBOUWD[doe.__name__])


def fig_1(g): g.b.d.extend(eens(g, huis_a))


def fig_2(g): keer_h(g, 90, (XL, 0), (573, 0), lambda h: h.b.d.extend(eens(h, huis_a)))


def fig_3(g): g.b.d.extend(eens(g, buitenhuis))


def fig_4(g): keer_h(g, 90, (97, 0), (940, -80), lambda h: h.b.d.extend(eens(h, buitenhuis)))


# ---- Plattegronden ----
def wandnet(g, naam, vak, muren, ramen=(), deuren=(), bij=(), **k):
    """Een plattegrond uit aslijnen, voor een plaat waarop de muren als dubbele dunne lijnen getekend zijn.
    muren: (dikte, x0, y0, x1, y1, ...); ramen en deuren: (x0, y0, x1, y1) langs de as van een muur, met een marge dwars erop."""
    vorm = lambda l: LineString(list(zip(l[1::2], l[2::2]))).buffer(l[0]/2, cap_style=3, join_style=2); gat = lambda l: LineString([l[:2], l[2:4]]).buffer(3.4 if len(l) < 5 else l[4], cap_style=2)
    M = unary_union([vorm(l) for l in muren]+[v if isinstance(v, Polygon) else box(*v) for v in bij]).difference(unary_union([gat(l) for l in [*ramen, *deuren]]))
    plan(g, naam, vak, dun=2.4, h=16, vloer=2, lijn=0, wis=[box(*vak).buffer(9)], bij=delen(M), ramen=[gat(l) for l in ramen], deuren=[gat(l) for l in deuren], **k)


def fig_1a(g):
    hoek = lambda i: Polygon([(167+4.6*i, 246), (190, 246), (190, 296), (222-4.2*i, 296), (222-4.2*i, 311-4.8*i), (167+4.6*i, 311-4.8*i)])
    wandnet(g, '1a', (166, 142, 281, 312), [(6.4, 187.4, 151, 273.6, 151, 273.6, 263.4, 205, 263.4, 205, 151), (6, 187.5, 151, 187.5, 213), (5.4, 205, 186.6, 273, 186.6), (4, 188, 168.4, 205, 168.4), (6, 187.5, 248, 187.5, 262)],
            ramen=[(232, 151, 247, 151), (273.6, 161, 273.6, 177), (273.6, 234, 273.6, 249), (187.4, 155.5, 187.4, 164), (218, 263.4, 229, 263.4), (254, 263.4, 265, 263.4), (187.5, 192, 187.5, 206)], deuren=[(187.5, 173, 187.5, 182), (205, 172.5, 205, 181), (193, 168.4, 200, 168.4), (212, 186.6, 222, 186.6), (235, 263.4, 248, 263.4)], bij=[(243, 179.5, 257, 185)],
            huis=[(187.5, 151, 273.6, 214), (205, 151, 273.6, 263.4)], trap=[recht(191, 186, 202, 215, 10, '^')], stoep=[recht(172, 161, 184, 194, 3, '>')], extra=[((190, 266, 277, 296), 0, 2, N), *[(hoek(i), 0, .55*(i+1), N) for i in range(4)], *[((x, 289, x+6, 295), 2, 16, HOUT) for x in (186, 205, 226, 251, 270)]])


def fig_1b(g):
    wandnet(g, '1b', (344, 146, 453, 298), [(5.8, 366.8, 152.4, 435, 152.4, 435, 292, 366.8, 292, 366.8, 152.4), (4.8, 382, 152, 382, 234), (5.4, 382, 186.6, 435, 186.6), (5, 366.8, 234.4, 435, 234.4), (4, 367, 168.4, 382, 168.4), (4.6, 435, 202, 446.8, 202, 446.8, 222.6, 435, 222.6), (5, 350.5, 262.5, 350.5, 176, 366, 176)],
            ramen=[(398, 152.4, 414, 152.4), (435, 161, 435, 177), (435, 256, 435, 271), (381, 292, 397, 292), (405, 292, 421, 292), (366.8, 157, 366.8, 165), (446.8, 206, 446.8, 219), *[(350.5, a, 350.5, e) for a, e in ((181, 200), (207.5, 217.5), (222.5, 231), (236.5, 245.5), (250.5, 259))]], deuren=[(366.8, 184, 366.8, 197.6), (382, 193, 382, 201.6), (386, 186.6, 396, 186.6), (371, 234.4, 379, 234.4), (386, 234.4, 396, 234.4), (371.5, 168.4, 378, 168.4), (435, 205.6, 435, 219)],
            bij=[(405, 180.6, 422, 184.6), Polygon([(424, 236), (433, 236), (433, 243), (429, 242.4)])], huis=[(366.8, 152.4, 435, 292), (350.5, 176, 366.8, 262), (435, 202, 446.8, 222.6)], trap=[recht(354, 206, 363, 262, 17, '^')])


def fig_3a(g):
    trede = lambda a, s, i: Polygon([(a-s*2.4*i, 1003+2.4*i), (a+s*11.5-s*2.4*i, 1014.5+2.4*i), (a+s*11.5-s*9.6, 1024.1), (a-s*9.6, 1012.6)])
    wandnet(g, '3a', (471, 860, 630, 1030), [(4.6, 475.6, 889.3, 475.6, 990, 502, 990, 512.6, 1001, 523.4, 990, 577.4, 990, 588.2, 1001, 599, 990, 625, 990, 625, 866, 558.8, 866, 558.8, 901.4, 510, 901.4, 510, 889.3, 475.6, 889.3), (4.4, 510, 901.4, 510, 941), (4.6, 577.2, 866, 577.2, 990), (4.6, 523.4, 901.4, 523.4, 990), (4.2, 476, 941, 523.4, 941), (4.2, 577, 941.4, 625, 941.4), (4, 590.8, 901.8, 590.8, 941.4), (3.8, 577, 901.8, 625, 901.8), (4, 511, 926.6, 577, 926.6), (3, 560, 882.6, 577, 882.6), (3, 560, 912.6, 577, 912.6), (2.6, 511, 913.6, 523, 913.6), (2.4, 560.4, 901.4, 560.4, 926.6)],
            ramen=[(484, 889.3, 501, 889.3), (585, 866, 604, 866), (475.6, 904, 475.6, 921), (475.6, 955, 475.6, 976), (625, 878, 625, 892), (625, 918, 625, 936), (625, 956, 625, 976), (485, 990, 498, 990), (603, 990, 616, 990), (529, 990, 541, 990), (560, 990, 572, 990), (504.4, 992.6, 510, 998.3), (515.2, 998.3, 520.8, 992.6), (580, 992.6, 585.6, 998.3), (590.8, 998.3, 596.4, 992.6), (541, 901.4, 553, 901.4), (558.8, 871, 558.8, 878)], deuren=[(544.5, 990, 556.5, 990), (526, 901.4, 536, 901.4), (510, 930, 510, 938), (489, 941, 498, 941), (523.4, 957.6, 523.4, 967), (523.4, 915, 523.4, 924), (577.2, 957.6, 577.2, 967), (577.2, 930, 577.2, 938), (577.2, 887, 577.2, 897), (603, 941.4, 612, 941.4), (590.8, 916, 590.8, 924), (528, 926.6, 537, 926.6), (565, 926.6, 573, 926.6), (566, 912.6, 573, 912.6), (582, 901.8, 588.4, 901.8)],
            bij=[(505, 900.6, 518, 908), (513, 940, 523, 947.4), (593, 901, 612.4, 907.4), (597, 898.6, 606, 902)], trap=[[recht(538, 903.6, 559, 912.6, 9, '>'), recht(538, 914.6, 559, 924.4, 9, '<')]], stoep=[recht(524, 889, 537, 899, 3, 'v')],
            extra=[(Polygon([(512.6, 1003.4), (524, 1015), (577, 1015), (588.2, 1003.4), (577.6, 992.4), (523, 992.4)]), 0, 2, N), *[((x, 1010, x+5, 1015), 2, 16, HOUT) for x in (522.6, 533, 562.6, 573)], *[((a, 1012, e, 1013.6), 2, 7, HOUT) for a, e in ((527.6, 533), (538, 562.6), (567.6, 573))], *[(trede(a, s, i), 0, 1.6-i*.5, N) for a, s in ((512.6, 1), (588.2, -1)) for i in range(3)]])


def fig_3b(g):
    dak = lambda *P: [(Polygon(P), 0, 3, PAN), (Polygon(P).buffer(-2.6, join_style=2), 3, 6, PAN), (Polygon(P).buffer(-5, join_style=2), 6, 9, PAN)]
    wandnet(g, '3b', (724, 856, 894, 1030), [(4.4, 727.6, 885.6, 768.6, 885.6, 768.6, 943), (4.4, 727.6, 885.6, 727.6, 943), (4, 727, 941, 782, 941), (4, 741, 941, 741, 982), (3.6, 726, 981.6, 781.4, 981.6), (4.4, 781.4, 907.6, 781.4, 1013.6, 798, 1013.6, 809, 1025, 820.6, 1013.6, 836, 1013.6, 836, 901), (3.4, 770, 907.6, 821.6, 907.6), (3, 769, 925, 781, 925), (3.4, 781, 924.6, 836, 924.6), (4, 781.4, 955.6, 836, 955.6), (4, 836, 981.6, 889.6, 981.6, 889.6, 908.6, 880, 908.6, 880, 860, 821.6, 860, 821.6, 907.6), (4, 836, 940, 889.6, 940), (4, 847.4, 901, 847.4, 940), (4, 821.6, 901, 880, 901)],
            ramen=[(839, 860, 861, 860), (727.6, 896, 727.6, 911), (727.6, 920, 727.6, 934), (889.6, 913, 889.6, 927), (889.6, 956, 889.6, 974), (784.6, 1013.6, 796, 1013.6), (822.6, 1013.6, 833.4, 1013.6), (801.4, 1017.2, 806.6, 1022.6), (811.6, 1022.4, 817, 1017.2), (781.4, 990, 781.4, 1007), (836, 990, 836, 1007), (752, 981.6, 768, 981.6), (858, 981.6, 874, 981.6)], deuren=[(768.6, 929, 768.6, 937), (746, 941, 755, 941), (741, 960, 741, 969), (781.4, 966, 781.4, 975), (781.4, 930, 781.4, 938), (836, 966, 836, 975), (836, 929, 836, 937), (803, 955.6, 813, 955.6), (799, 924.6, 814, 924.6), (847.4, 919, 847.4, 928), (864, 940, 874, 940), (838, 901, 845, 901)],
            bij=[(763, 898, 769, 906), (769, 940, 782, 947), (836, 940, 847, 947), (849, 897.6, 858, 906), (725.8, 960, 730, 966)], huis=[(727.6, 885.6, 768.6, 941), (727, 941, 781.4, 981.6), (781.4, 907.6, 836, 1013.6), Polygon([(796, 1012), (809, 1025), (822, 1012)]), (836, 908.6, 889.6, 981.6), (821.6, 860, 880, 909), (768.6, 907.6, 781.4, 941)], trap=[recht(793, 910, 818, 922.6, 10, '>')],
            extra=[((725.6, 943, 727.2, 980), 0, 7, HOUT), *dak((726, 984), (770, 984), (762, 993), (726, 993)), *dak((848, 984), (891, 984), (891, 993), (857, 993)), *dak((770, 984), (779, 984), (779, 1012), (762, 993)), *dak((848, 984), (838.4, 984), (838.4, 1012), (857, 993)), *dak((772, 899), (814, 899), (820, 905.6), (772, 905.6)), *dak((813, 858), (819.4, 858), (819.4, 905.6), (813, 899)), *dak((882.4, 858), (891, 858), (891, 906), (882.4, 906))])


@blad(B_171, 'Vakwerkhuizen', (-26, 14), 1590)
def _(b, H):
    g = Gevel(b, H, B_171)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_1a, fig_1b, fig_3a, fig_3b): f(g)
