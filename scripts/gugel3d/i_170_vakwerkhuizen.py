"""Gugel, plaat IV.32: vakwerkhuizen. Een buitenhuis en twee tuinhuizen met torentjes, balkons en open topspanten, met twee platte gronden.

De hulpfuncties bovenaan (muur, deur, dwarskap, dakkapel, schoorsteen, topspant, balustrade) bouwen op die van het tuinhuis voort."""
from i_161_tuinhuis import *
from i_158_woon_en_tuinhuis import delen_h
from plan import plan, recht, wentel

B_170 = '204L'


# ---- Hulpfuncties ----
def deur_h(h, v, nb=2, uit=0., diep=6., st=3., licht=.55, mat=HOUT):
    """Een deur met kozijn: nb vleugels, van boven glas met roeden (deel `licht` van de hoogte) en van onderen een paneel."""
    x0, y0, x1, y1 = v; bk(h, v, uit, uit-diep, mat, [box(x0+st, y0+st, x1-st, y1+1)]); w = (x1-x0-2*st)/nb
    for i in range(nb):
        a = x0+st+i*w+.15; e = a+w-.3; k = min(3., w*.18); m = y0+st+(y1-y0-st)*licht; r = box(a+k, y0+st+k, e-k, m); p = box(a+k, m+k, e-k, y1-k*1.2)
        bk(h, (a, y0+st+.1, e, y1), uit-1.2, uit-diep+.5, mat, [r, p]); bk(h, r.buffer(.1), uit-3, uit-3.8, GLAS); bk(h, p.buffer(.1), uit-2.6, uit-4, mat); bk(h, p.buffer(-k*.7, join_style=2), uit-1.6, uit-3, mat)
        n = max(1, round((m-y0-st-k)/(w*.8)))
        for j in range(1, n): y = y0+st+k+(m-y0-st-k)*j/n; bk(h, (a+k-.1, y-.45, e-k+.1, y+.45), uit-1.8, uit-3.4, mat)
    if nb > 1: bk(h, (x0+st+w-1, y0+st+.1, x0+st+w+1, y1), uit-.5, uit-1.6, mat)
    h.knop(x0+st+w-2.4 if nb == 1 else x0+st+w+2.6, (y0+y1)/2+(y1-y0)*.12, 1.1, 'o.7+1 r.4', uit-.9, STAAL)


def muur(g, A, B, Y, code, uit=0., b=6., X=None, r=None, nx=2, ny=3, dik=6., over=.4, los=None, luik=0., **k):
    """Een vakwerkmuur tussen twee punten (x, uit), van buiten gezien van links naar rechts. Y zijn de regels van boven naar beneden, `code` heeft een teken per vak:
    r raam in rij r met een kruis eronder, w raam zonder kruis, d deur tot de voet, D dubbele deur, o open tot de voet, en verder de schoren van `vakwand` (/ \\ x v ^ | -) in rij r; een punt is een leeg vak."""
    def doe(h, l):
        n = len(code); XX = X or [over+b/2+(l-b-2*over)*i/n for i in range(n+1)]; m = len(Y)-2; q = r if r is not None else max(0, m-1); G = []; O = []; K = {}
        for i, c in enumerate(code):
            v = (XX[i]+b/2, Y[q]+b/2, XX[i+1]-b/2, Y[q+1]-b/2); w = (v[0], v[1], v[2], Y[-1]+b/2)
            if c in 'rw': G.append((venster_h, v)); (c == 'r' and m > q) and K.update({(i, m): 'x'})
            elif c in 'dD': G.append((deur_h, w))
            elif c == 'o': O.append(box(*w))
            elif c != '.': K[(i, q)] = c
        vakwand(h, XX, Y, uit, dik, b, kruis=K, gaten=[v for _, v in G]+O, los=los(XX) if los else (), **k)
        for (f, v), c in zip(G, [c for c in code if c in 'rwdD']): f(h, v, nx, ny, uit-.8, dik-1, 2., .9, luik=luik) if f is venster_h else f(h, v, 2 if c == 'D' else 1, uit-.6, dik-1)
    wandvlak(g, A, B, doe)


def voet_h(g, P, y0, y1, uit=2., laag=13., strek=34., mat=N, dik=16.):
    """Een gemetselde voet langs de punten P = (x, uit), van buiten gezien van links naar rechts om het huis."""
    for a, e in zip(P, P[1:]): wandvlak(g, a, e, lambda h, l: (stenen_h(h, box(-uit, y0, l+uit, y1), laag, strek, uit, 2, mat, voeg=1.1, y0=y0), bk(h, (-uit+.5, y0, l+uit-.5, y1), uit-2.7, uit-dik, MORTEL)))


def zijkap(g, c, s, nok, k, b, voor, hoofd, bl, bh, mat=LEI, vorm='recht', dik=2.4, onder=None):
    """Een helft (s = -1 of 1) van een dwarskap die op een hoofddak loopt: `hoofd(y)` is de uitsprong van dat dak op hoogte y, k de helling en b de halve breedte."""
    y = nok+k*b; dakschild(g, [(c, voor, nok), (c+s*b, voor, y), (c+s*b, hoofd(y), y), (c, hoofd(nok), nok)], bl, bh, mat, vorm, dik, buiten=(s*.7, .05))


def dwarskap(g, c, nok, k, b, voor, hoofd, bl, bh, mat=LEI, vorm='recht', dik=2.4, vorst=1.6):
    for s in (-1, 1): zijkap(g, c, s, nok, k, b, voor, hoofd, bl, bh, mat, vorm, dik)
    bk(g, [(c-vorst*2, nok+k*vorst*2), (c-vorst*.5, nok-vorst*1.7), (c+vorst*.5, nok-vorst*1.7), (c+vorst*2, nok+k*vorst*2), (c, nok+.4)], voor+.3, hoofd(nok)-1, LOOD if mat == LEI else mat)


def dakkapel(g, c, u, br, y0, y1, nok, hoofd, bl=7., bh=5., mat=LEI, vorm='recht', over=3., raam=1, driehoek=0):
    """Een dakkapel met een puntdakje: voorvlak op uitsprong u, br breed, van de dorpel y0 tot de goot y1; met `driehoek` alleen een driehoekig luikgat."""
    w = br/2; k = (y1-nok)/(w+over); top = [(c-w, y0), (c-w, y1+.2-k*over), (c, nok+.4), (c+w, y1+.2-k*over), (c+w, y0)] if not driehoek else [(c-w, y0), (c, nok+.4), (c+w, y0)]
    r = Polygon([(c-w*.55, y0-2), (c, nok+k*w*.42+1), (c+w*.55, y0-2)]) if driehoek else box(c-w+2, y1+1, c+w-2, y0-2)
    bk(g, top, u, u-3, HOUT, [r] if raam else []); raam and not driehoek and venster_h(g, r, 2 if br > 14 else 1, 2, u-.6, 2.4, 1, .6); driehoek and bk(g, r.buffer(.1), u-1.6, u-2.6, GROND)
    if not driehoek:
        for s in (-1, 1): dwars_h(g, c+s*(w-.7), lambda h: bk(h, [(u-2.8, y0), (u-2.8, y1), (hoofd(y1), y1), (hoofd(y0), y0)], .7, -.7, HOUT)); 
        bk(g, (c-w-1, y0-1.6, c+w+1, y0+.6), u+1.4, u-2)
    dwarskap(g, c, nok, k if not driehoek else (y0-nok)/(w+over), w+over, u+3, hoofd, bl, bh, mat, vorm, 1.6, 1.)


def schoorsteen(g, c, u, b, d, y0, y1, laag=5., mat=BAK, kap=0., rand=3.):
    """Een gemetselde schoorsteen van y0 (in het dak) tot y1, met een uitgekraagde kop en zo nodig een schuin kapje van hoogte kap."""
    P = [(c-b/2, u+d/2), (c+b/2, u+d/2), (c+b/2, u-d/2), (c-b/2, u-d/2)]; h_ = 23.
    for a, e in zip(P, P[1:]+P[:1]): wandvlak(g, a, e, lambda h, l: stenen_h(h, box(0, y1+h_, l, y0), laag, 12, 0, 1.6, mat, voeg=.6, y0=y1+h_, wissel=None))
    lig(g, c-b/2+1.8, c+b/2-1.8, u+d/2-1.8, u-d/2+1.8, y1+h_-2, y0, MORTEL)
    for a, y, z in ((rand*.7, h_-2, h_), (-.6, 9, h_-2), (rand*.6, 6.5, 9), (rand, 3, 6.5)): lig(g, c-b/2-a, c+b/2+a, u+d/2+a, u-d/2-a, y1+y, y1+z, N if a > 0 else mat)
    n = 4
    for a, e in zip(P, P[1:]+P[:1]):
        def rand_(h, l):
            for i in range(n+1): x = -rand+(l+2*rand)*i/n; bk(h, (max(x-2, -rand), y1, min(x+2, l+rand), y1+3.2), rand, rand-3, N)
            for i in range(4): bk(h, (l*(i+.5)/4-1.1, y1+9.2, l*(i+.5)/4+1.1, y1+h_-2.2), .8, -.8, N)
        wandvlak(g, a, e, rand_)
    if kap: romp(g, c, 4, [(b*.27, y1-kap), (b*.3, y1-kap+.6), (b/2+rand*.3, y1+3)], N, 0, u)


def pionnen(g, blad_, naam, vak, c0, plekken, dik=1.1, ver=2., stang=.5):
    """Een getekende ijzeren bekroning, om de as x = c0, op elke plek (x, uit, dy); wat verder dan `ver` van de as begint, hoort er niet bij."""
    as_ = LineString([(c0, vak[1]), (c0, vak[3])]); D = [d for d in lijnwerk(blad_, naam, vak, dik=.12) if d.distance(as_) < ver and d.area > 1.5]; y0 = min(d.bounds[1] for d in D)
    for x, u, dy in plekken: kruisblad(g, x, u, [schuif_(d, x-c0, dy) for d in D], dik); hals(g, x, u, [(stang, vak[3]+dy+1), (stang, y0+dy+2), (.1, y0+dy)], STAAL)


def balustrade(h, x0, x1, y0, y1, uit=0., n=8, dik=2.4, vorm='punt', mat=HOUT):
    """Een borstwering van planken met openingen: 'punt' (spitse gaten), 'rond' (ronde einden) of 'spijl'."""
    r = (y1-y0)*.13; w = (x1-x0)/n; bk(h, (x0, y0, x1, y0+r), uit+1.2, uit-dik-1, mat); bk(h, (x0, y1-r, x1, y1), uit+.8, uit-dik-.6, mat)
    O = [Polygon([(x0+(i+.24)*w, y1-r-2), (x0+(i+.24)*w, y0+r+3+w*.3), (x0+(i+.5)*w, y0+r+2), (x0+(i+.76)*w, y0+r+3+w*.3), (x0+(i+.76)*w, y1-r-2)]) if vorm == 'punt' else LineString([(x0+(i+.5)*w, y0+r+2+w*.26), (x0+(i+.5)*w, y1-r-2-w*.26)]).buffer(w*.26, quad_segs=4) if vorm == 'rond' else box(x0+(i+.18)*w, y0+r-.1, x0+(i+.82)*w, y1-r+.1) for i in range(n)]
    bk(h, (x0, y0+r-.1, x1, y1-r+.1), uit, uit-dik, mat, O)


def staaf_h(g, x, u, y0, y1, r, mat=HOUT, kop_=5.):
    """Een ronde of achtkante stijl met voet, ring en kapiteel."""
    d = y1-y0; bk(g, (x-r*1.5, y0, x+r*1.5, y0+kop_), u+r*1.5, u-r*1.5, mat); bk(g, (x-r*1.5, y1-kop_*1.6, x+r*1.5, y1), u+r*1.5, u-r*1.5, mat)
    romp(g, x, 8, [(r*1.35, y0+kop_), (r*1.35, y0+kop_*1.3), (r, y0+kop_*1.9), (r, y0+d*.27), (r*1.4, y0+d*.28), (r*1.4, y0+d*.3), (r, y0+d*.31), (r*1.02, y1-kop_*2.8), (r*1.4, y1-kop_*2.2), (r*1.4, y1-kop_*1.6)], mat, 22.5, u)


def boog_h(x0, y0, x1, y1, top, br, n=16):
    """Een gezwenkte schoor of een boog als band: van (x0, y0) over de hoogte `top` naar (x1, y1)."""
    m = (x0+x1)/2; P = [((1-t)**2*x0+2*t*(1-t)*m+t*t*x1, (1-t)**2*y0+2*t*(1-t)*(2*top-(y0+y1)/2)+t*t*y1) for t in (i/n for i in range(n+1))]; return band_h(P, br)


# ---- Fig. 1: het buitenhuis ----
C1, K1, N1 = 491., 1.7, 290.
f1 = lambda x, p=0.: N1+abs(x-C1)*K1+p*math.hypot(1, K1)


def balkonspant(h, u):
    """Het open spant van de topgevel met twee balkons boven elkaar; rechts staat de toren ervoor."""
    vlak = Polygon([(352, 560), (352, f1(352, 9)), (C1, f1(C1, 9)), (513, f1(513, 9)), (513, 560)])
    houtnet(h, [box(484, 300, 497, 530), box(340, 524, 513, 533), box(340, 431, 513, 438), box(440, 345, 513, 355), box(378, 440, 388, 526), boog_h(388, 524, 484, 500, 437, 8), boog_h(497, 500, 560, 470, 440, 7), boog_h(440, 404, 484, 361, 366, 6), band_h([(498, 361), (530, 392)], 6), boog_h(470, 346, 484, 316, 322, 4)], u, u-7, binnen=vlak)
    for y0, y1 in ((361, 345), (443, 430), (538, 522)): bk(h, (482.6, y1, 498.4, y0), u+1.4, u-8)
    h.draai(490.5, 545, 1.2, 'o5+3 k4-2 r2 k3+2', u-3, mat=HOUT)
    veer_h(h, [(349, f1(349, 1)), (C1, f1(C1, 1)), (513, f1(513, 1))], 6, u+7, u+3); veer_h(h, [(349, f1(349, 1)), (C1, f1(C1, 1)), (513, f1(513, 1))], 2, u+8.4, u+6.8, zak=.2)


def ruit_gevel(h, l, Y, wand, ramen, uit=0., b=6., n=None, kruis=None):
    """Een geheel vakwerkvlak onder een kap: stijlen op gelijke afstand over de hele hoogte, regels op Y, ramen als (kolom, rij)."""
    n = n or round(l/42); X = [b/2+.4+(l-b-.8)*i/n for i in range(n+1)]; G = [(X[i]+b/2, Y[j]+b/2, X[i+1]-b/2, Y[j+1]-b/2) for i, j in ramen]
    vakwand(h, X, Y, uit, 6, b, gaten=G, wand=wand, kruis=kruis or {}); [venster_h(h, v, 2, 3, uit-.8, 5, 2) for v in G]


def huis_1(g):
    W1, W2, WR, WM = 383., 597., 683., 305.; V, A1, A2 = 0., -346., -509.
    # ---- begane grond: de open hal met de gevel erachter ----
    muur(g, (400, -91), (597, -91), [650, 678, 742, 772], 'rxDxr', r=1, X=[3.4, 45, 68, 122, 150, 193.6], ny=3); muur(g, (400, A1), (400, -91), [650, 678, 742, 772], '/rr\\', r=1)
    bk(g, (383, 636, 600, 650), 3, -9); bk(g, (383, 632.6, 600, 636), 5, -9); bk(g, (386, 632.6, 594, 638), -9.2, -91)
    staaf_h(g, 400, -5, 655, 772, 5); paal(g, (400, 650), (400, 660), 14, 3, -12); [bk(g, boog_h(404+s*0, 686, 432, 650, 655, 6), -2, -8) for s in (0,)]
    for x0, x1 in ((406, 457), (512, 548)): balustrade(g, x0, x1, 742, 766, -3, 4 if x1 < 500 else 3, vorm='rond')
    paal(g, (459, 740), (459, 772), 5, -1, -8, .8); paal(g, (510, 740), (510, 772), 5, -1, -8, .8)
    # ---- verdieping en de gevel achter de balkons ----
    X = [.4+3.5, 28, 87, 104.5, 131, 210]
    muur(g, (W1, V), (W2, V), [533, 560, 609, 636], '/r\\/.', X=X, b=7, r=1, nx=4, ny=2)
    wandvlak(g, (W1, -40), (W2, -40), lambda h, l: ruit_gevel(h, l, [330, 365, 432, 462, 492, 530], Polygon([(0, 530), (0, f1(W1, 6)), (C1-W1, f1(C1, 6)), (l, f1(W2, 6)), (l, 530)]), [(1, 3), (2, 1), (3, 1), (2, 3), (3, 3)], n=6))
    lig(g, 352, 512, 22, -40, 526, 531); lig(g, 432, 512, 22, -40, 433, 437)
    balkonspant(g, 22); balustrade(g, 388.4, 483.6, 492, 524, 19, 9); balustrade(g, 497.4, 513, 492, 524, 19, 2); balustrade(g, 440, 484, 402, 431, 19, 5); balustrade(g, 497.4, 513, 402, 431, 19, 2)
    for x in (385, 425, 465): dwars_h(g, x, lambda h: bk(h, [(0, 533), (24, 533), (24, 538), (4, 556), (0, 556)], 3, -3))
    # ---- zijgevels en achtergevel ----
    muur(g, (W1, A1), (W1, V), [525, 560, 609, 636], '/rxrxrxr\\', r=1); muur(g, (WM, A1), (W1+17, A1), [622, 658, 742, 772], '/r.', r=1, X=[3.4, 26, 58, 91]); wandvlak(g, (WM, A1), (W1, A1), lambda h, l: vakwand(h, [3.4, 40, l-3.4], [525, 575, 622], wand=Polygon([(0, 622), (0, f1(WM, 5)), (l, f1(W1, 5)), (l, 622)])))
    muur(g, (WM, A2), (WM, A1), [622, 658, 742, 772], '/rrr\\', r=1); muur(g, (WR, -132), (WR, A2), [622, 650, 735, 772], '/rxrxrxr\\', r=1, X=None); muur(g, (W2, -132), (WR, -132), [525, 560, 609, 650, 740, 772], '/r', r=1)
    wandvlak(g, (WR, A2), (WM, A2), lambda h, l: ruit_gevel(h, l, [330, 385, 440, 500, 560, 625, 660, 740, 772], Polygon([(0, 775), (0, f1(WR, 6)), (l/2+3, f1(C1, 6)), (l, f1(WM, 6)), (l, 775)]), [(1, 6), (3, 6), (4, 6), (7, 6), (2, 4), (3, 4), (5, 4), (6, 4), (4, 1)], n=9, kruis={(0, 6): '\\', (8, 6): '/', (1, 4): '\\', (7, 4): '/', (4, 7): 'x', (3, 7): 'x', (1, 7): 'x', (7, 7): 'x', (2, 6): 'x', (6, 6): 'x'}))
    # ---- het hoofddak ----
    U0, U1 = 28, A2-16; hf = lambda u: lambda y: u
    dakschild(g, [(C1, U0, N1), (C1, U1, N1), (C1-195, U1, f1(C1+195)), (C1-195, A1+14, f1(C1+195)), (C1-138, A1+14, f1(C1+138)), (C1-138, U0, f1(C1+138))], 14, 8.4)
    dakschild(g, [(C1, U0, N1), (C1, U1, N1), (C1+195, U1, f1(C1+195)), (C1+195, -118, f1(C1+195)), (598, -118, f1(598)), (598, -36, f1(598)), (514, -36, f1(514)), (514, U0, f1(514))], 14, 8.4)
    bk(g, [(C1-4, N1+4), (C1-1, N1-3), (C1+1, N1-3), (C1+4, N1+4), (C1, N1-.6)], U0+.4, U1-.4, LOOD); keer_h(g, 180, (C1, 0), (C1, A2), lambda h: veer_h(h, [(C1-194, f1(C1-194, 1)), (C1, f1(C1, 1)), (C1+194, f1(C1-194, 1))], 7, 15, 11))
    for x, u0, u1 in ((C1-138, U0, A1+14), (C1-195, A1+14, U1), (C1+195, -118, U1)): lig(g, x-3, x+3, u0-1, u1+1, f1(x)+1, f1(x)+6)
    # dakkapellen op de linker en rechter schuinte
    for a, e, w in (((C1-113, A1), (C1-113, U0), (110., 230.)), ((C1+113, U0), (C1+113, A1), (190., 290.))):
        wandvlak(g, a, e, lambda h, l: [dakkapel(h, c, 0, 34, 480, 440, 405, lambda y: -(f1(C1+113)-y)/K1, 9, 6) for c in w])
    schoorsteen(g, 491, -330, 35, 44, 330, 209, 6, kap=15); schoorsteen(g, 608, -215, 19, 40, 520, 209, 6)
    # ---- rechter vleugel ----
    XR = [3.6, 34, 128, 160]
    def vleugel_(h, l):
        v = (31, 660, 131, 737); vakwand(h, [3.5, 27, 135, l-3.5], [648, 675, 743, 768], 0, 6, 7, gaten=[(27, 645, 135, 740)], los=[band_h([(6, 672), (30, 768)], 6), band_h([(l-6, 672), (l-30, 768)], 6), *[band_h([(a, 743), (e, 768)], 5) for a, e in ((48, 74), (74, 48), (88, 114), (114, 88))], box(78, 743, 84, 768)])
        bk(h, (24, 655, 138, 741), 0, -6, HOUT, [box(31+i*25.4, y0, 31+i*25.4+22.6, y1) for i in range(4) for y0, y1 in ((661, 687), (695, 736))]); bk(h, (28, 658, 134, 739), -3.4, -4.4, GLAS)
        for i in range(1, 4): h.knop(31+i*25.4-1.4, 691, 3, 'o1+1 r.8 k1-.6', 0, HOUT); bk(h, (31+i*25.4-2.4, 655, 31+i*25.4-.4, 741), 1.2, -.1)
        bk(h, (22, 741, 140, 746), 3, -3); bk(h, (0, 768, l, 773), 2, -8)
        for x in (3.5, 27, 81, 135, l-3.5): bk(h, (x-4, 632, x+4, 650), 5, -4); bk(h, (x-3, 650, x+3, 654), 3, -1)
        bk(h, (-4, 636, l+2, 644), 3, -6)
    wandvlak(g, (597, 0), (757, 0), vleugel_)
    f2 = lambda t, p=0.: 482+abs(t+66)*1.92+p*2.165
    wandvlak(g, (757, 0), (757, -132), lambda h, l: ruit_gevel(h, l, [530, 580, 632, 675, 743, 768], Polygon([(0, 772), (0, f2(0, 6)), (66, f2(-66, 6)), (l, f2(0, 6)), (l, 772)]), [(1, 3), (1, 1)], n=3, kruis={(0, 3): '/', (2, 3): '\\', (1, 4): 'x'})); muur(g, (757, -132), (683, -132), [632, 675, 743, 772], '/\\')
    for a, e, bu in ((12, 0, 1), (-144, 0, -1)): dakschild(g, [(600, -66, 482), (784, -66, 482), (784, a, 632), (600, a, 632)], 14, 8.4, buiten=(0, bu)); lig(g, 600, 784, a+1, a-5 if a < 0 else a-5, 633, 638)
    dwars_h(g, 784, lambda h: bk(h, [(-70, 488), (-67, 479), (-65, 479), (-62, 488), (-66, 481)], 184, -.3, LOOD)); wandvlak(g, (784, 12), (784, -144), lambda h, l: (veer_h(h, [(0, 632), (78, 482.6), (156, 632)], 7, 1.5, -2), bk(h, (75, 470, 81, 530), 2.4, -5), houtnet(h, [band_h([(40, 572), (116, 572)], 6)], -2, -7)))
    dakkapel(g, 677.5, .4, 19, 608, 580, 552, lambda y: -66+(y-482)/1.92, 6, 4)
    # ---- de toren op een stijl ----
    T = [(518, -1), (556, 41), (594, -1)]
    for a, e in zip(T, T[1:]): muur(g, a, e, [541, 560, 609, 636], '.r.', r=1, b=5, X=[2.8, 15, 41, 54])
    bk(g, (514, 636, 598, 641), 1, -20)
    M = [(514, 43), (598, 43), (598, -41), (514, -41)]
    for i, (a, e) in enumerate(zip(M, M[1:]+M[:1])):
        def dek(h, l):
            G = [Polygon([(x-5.4, 492), (x-5.4, 452), (x-3, 447.6), (x, 445.6), (x+3, 447.6), (x+5.4, 452), (x+5.4, 492)]) for x in (l*.25, l/2, l*.75)]; n = 12; s = l/n
            for j in range(n): d = Polygon([(j*s+.25, 440), ((j+1)*s-.25, 440), ((j+1)*s-.25, 531), ((j+.5)*s, 540), (j*s+.25, 531)]); bk(h, d, 0, -2.4, HOUT, G)
            bk(h, (0, 440, l, 531), -2.6, -5, HOUT, G); bk(h, (0, 436, l, 441), 2.4, -5); bk(h, (0, 494, l, 497), 1.2, -.1)
            for q in G: venster_h(h, q, 1, [472], -1, 3, 1, 1)
            for x in (1.6, l-1.6): bk(h, (x-1.6, 440, x+1.6, 531), 1.2, -.1)
        wandvlak(g, a, e, dek)
    lig(g, 516, 596, 41, -39, 533, 537); lig(g, 504, 608, 53, -51, 432.4, 437)
    P = [(1.2, 166), (11, 232), (24.5, 300), (51.5, 432)]; hoek = lambda y: next(a+(e-a)*(y-p)/(q-p) for (a, p), (e, q) in zip(P, P[1:]) if y <= q)
    spits_h(g, 556, 1, 4, P, 9.5, 7, rib=1.1)
    for hk in range(4): straal(g, 556, lambda h: dakkapel(h, 0, 27, 20, 301, 292, 279, lambda y: hoek(y), 5, 4, over=1.4, driehoek=1), (hk*90,), 1)
    pionnen(g, B_170, 'windvaan', (538, 101, 576, 166), 556.5, [(556, 1, 1)], 1.2); pionnen(g, B_170, 'top', (480, 241, 502, 292), 491, [(C1, 24, 0), (C1, U1+3, 0)]); pionnen(g, B_170, 'speer', (773, 431, 790, 484), 781, [(781, -66, 0)]); pionnen(g, B_170, 'speer2', (673, 533, 682, 551), 677.5, [(677.5, 2, 0)])
    staaf_h(g, 556, 36, 648, 766, 4.4); bk(g, (549, 766, 563, 773), 43, 29); bk(g, (549, 640, 563, 652), 43, 29)
    for s in (-1, 1): bk(g, boog_h(556+s*4, 684, 556+s*34, 641, 648, 5.4), 38, 32)
    dwars_h(g, 556, lambda h: bk(h, boog_h(32, 684, 0, 641, 648, 5.4), 3, -3)); lig(g, 551, 561, 42, -9, 636, 646)
    wandvlak(g, (W2, -30), (W2, -134), lambda h, l: vakwand(h, [3.4, 36, 68, l-3.4], [474, 530, 586, 640], kruis={(0, 1): '/', (2, 1): '\\'}, wand=box(0, 470, l, 642)))
    # ---- voet, vloer en stoep ----
    voet_h(g, [(WM, A2), (WM, A1), (400, A1), (400, 0), (459, 0)], 773, 800); voet_h(g, [(512, 0), (597, 0), (757, 0), (757, -132), (WR, -132), (WR, A2), (WM, A2)], 773, 800)
    lig(g, 402, 596, 1.4, -100, 769, 774, HOUT); lig(g, 540, 572, 52, 2.4, 773, 800, N)
    for i in range(3): lig(g, 453.5, 517.5, 2+(i+1)*12, 0, 773+i*9.2, 773+(i+1)*9-.1+(.2 if i == 2 else 0), N)




# ---- Fig. 2: tuinhuis met een torentje ----
def spitsraam(h, v, uit=0., nx=1, st=1.6, roe=.7, ny=3):
    """Een raam met een getoogde bovenkant in elk van de nx vakken."""
    x0, y0, x1, y1 = v; w = (x1-x0)/nx; G = [Polygon([(a+st, y1-st), (a+st, y0+st+w*.3), (a+w*.3, y0+st+w*.08), (a+w/2, y0+st), (a+w*.7, y0+st+w*.08), (a+w-st, y0+st+w*.3), (a+w-st, y1-st)]) for a in (x0+i*w for i in range(nx))]
    bk(h, v, uit, uit-4.6, HOUT, G); bk(h, (x0+.2, y0+.2, x1-.2, y1-.2), uit-3, uit-4, GLAS)
    for q in G:
        a, b, c, e = q.bounds
        for j in range(1, ny): bk(h, box(a-.1, b+(e-b)*j/ny-roe/2, c+.1, b+(e-b)*j/ny+roe/2).intersection(q.buffer(.1)), uit-1.6, uit-3.6)
        bk(h, box((a+c)/2-roe/2, b, (a+c)/2+roe/2, e).intersection(q.buffer(.1)), uit-1.7, uit-3.6)


def topspant(h, c, nok, k, b, u, y_balk, br=6., tand=None, open_=1):
    """Een topgevel met windveren, een boog en een makelaar: `y_balk` is de trekbalk, `open_` laat de ruimte onder de boog open."""
    f = lambda x, p=0.: nok+abs(x-c)*k+p*math.hypot(1, k); vlak = Polygon([(c-b, f(c-b, 3)), (c, f(c, 3)), (c+b, f(c+b, 3)), (c+b, y_balk+br), (c-b, y_balk+br)]) if f(c+b, 3) < y_balk+br else Polygon([(c-b, f(c-b, 3)), (c, f(c, 3)), (c+b, f(c+b, 3))]); w = b*.74; t = nok+k*b*.24
    boog = Polygon([(c+x, y) for x, y in [(w*math.cos(math.radians(a)), y_balk-(y_balk-t)*math.sin(math.radians(a))**.8) for a in range(0, 181, 9)]])
    V = [boog.difference(boog.buffer(-br*.8)), box(c-br*.5, nok, c+br*.5, t+br*.6)]; houtnet(h, V, u, u-6, binnen=vlak)
    if not open_: bk(h, vlak.buffer(-.4), u-3, u-5.4, WIT)
    veer_h(h, [(c-b, f(c-b, .6)), (c, f(c, .6)), (c+b, f(c+b, .6))], br*.8, u+4, u+.3); veer_h(h, [(c-b, f(c-b, .6)), (c, f(c, .6)), (c+b, f(c+b, .6))], br*.28, u+5.2, u+3.8, zak=.2)


def huis_2(g):
    L2, R2, M1, M2 = 271., 490., -47., -328.; T1, T0, V1 = 1155., 1252., 1375.
    # ---- begane grond ----
    def voor(h, l):
        X = [3.4, 65, 150, 184, l-3.4]; Y = [1259, 1297, 1353, 1372]; G = [(70, 1264, 146, 1350)]
        vakwand(h, X, Y, 0, 6, 6.6, gaten=[(68.4, 1262.4, 146.6, 1351)], kruis={(0, 1): 'x', (0, 0): '^', (3, 1): '/', (3, 2): '/', (2, 0): '.', (3, 0): '.'}, los=[band_h([(a, 1353), (e, 1374)], 4.6) for a, e in ((74, 104), (104, 74), (112, 142), (142, 112))]+[box(105.6, 1353, 110.4, 1372)])
        [spitsraam(h, (69+i*19.4, y0, 69+i*19.4+18.8, y1), -.6, 1, ny=n) for i in range(4) for y0, y1, n in ((1262.8, 1299, 2), (1300, 1350.6, 3))]; bk(h, (66, 1350.4, 149, 1354.4), 2.6, -4)
    wandvlak(g, (L2, 0), (R2, 0), voor); muur(g, (R2, 0), (R2, M1), [1259, 1297, 1353, 1372], '/', r=1); muur(g, (R2, -143), (R2, M2), [1259, 1297, 1353, 1372], '/rrr\\', r=1); muur(g, (R2, M2), (205, M2), [1259, 1297, 1353, 1372], '/rrxDxrr\\', r=1)
    muur(g, (205, M2), (205, -180), [1259, 1297, 1353, 1372], '/rr\\', r=1); muur(g, (205, -180), (L2, -180), [1259, 1297, 1353, 1372], '/.', r=1); muur(g, (L2, -180), (L2, 0), [1259, 1290, 1353, 1372], '/xDr\\', r=1)
    # ---- verdieping: de toren links, de topgevel rechts en het hoofdblok ----
    def raamrij(h, l, X, nx, uit=0.):
        Y = [1158, 1224, 1249]; a, e = X[1]-3, X[-2]+3; vakwand(h, X, Y, uit, 6, 6, gaten=[(X[i]+3, 1161, X[i+1]-3, 1221) for i in range(len(X)-1) if nx[i]], kruis={(i, 1): 'x' for i in range(len(X)-1) if nx[i]})
        for i, n in enumerate(nx):
            if n: spitsraam(h, (X[i]+3, 1161, X[i+1]-3, 1221), uit-.6, n, ny=4)
        bk(h, (0, 1221.4, l, 1225.4), uit+2.4, uit-.1)
    wandvlak(g, (L2, 10), (336, 10), lambda h, l: raamrij(h, l, [3.4, l/2, l-3.4], [1, 1])); wandvlak(g, (L2, -50), (L2, 10), lambda h, l: raamrij(h, l, [3.4, l/2, l-3.4], [1, 1])); wandvlak(g, (336, 10), (336, 0), lambda h, l: vakwand(h, [3, l-3], [1158, 1224, 1249]))
    wandvlak(g, (336, 0), (425, 0), lambda h, l: raamrij(h, l, [2.6, 44, l-3.4], [2, 2])); wandvlak(g, (425, 0), (425, M1), lambda h, l: raamrij(h, l, [3.4, l-3.4], [2])); muur(g, (425, M1), (R2, M1), [1158, 1200, 1249], '/\\', r=0)
    muur(g, (R2, -143), (R2, M2), [1158, 1168, 1224, 1249], '/rxr\\', r=1); muur(g, (R2, M2), (205, M2), [1158, 1168, 1224, 1249], '/rxrxr\\', r=1); muur(g, (205, M2), (205, -180), [1158, 1168, 1224, 1249], '/rr\\', r=1); muur(g, (205, -180), (L2, -180), [1158, 1168, 1224, 1249], 'xx', r=1); muur(g, (L2, -180), (L2, -50), [1158, 1168, 1224, 1249], '/dr', r=1)
    P = [(R2, M1), (531, -75), (531, -115), (R2, -143)]
    for i, (a, e) in enumerate(zip(P, P[1:])):
        def erker_(h, l):
            Y = [1158, 1170, 1221, 1249, 1262, 1284, 1346, 1372]; X = [2.8, l-2.8]; G = [(6.5, 1173.5, l-6.5, 1217.5), (6.5, 1287.5, l-6.5, 1342.5)]; vakwand(h, X, Y, 0, 6, 6, gaten=G, kruis={(0, 2): 'x', (0, 6): 'x'}); [spitsraam(h, v, -.6, 2 if i != 1 else 1, ny=4) for v in G]; [bk(h, (-1, y-2, l+1, y+2), 2, -.1) for y in (1222, 1254, 1347)]
        wandvlak(g, a, e, erker_)
    bk(g, (L2-3, 1249, 502, 1256), 6, -4); bk(g, (L2-2, 1246, 336, 1250), 14, -.2); lig(g, 336, 425, 4, -.2, 1246, 1250)
    for x in (L2+4, 304, 332): dwars_h(g, x, lambda h: bk(h, pad('0,1256 12,1256 B10,1262,4,1264,3,1272 0,1272'), 3, -3))
    # ---- hoofddak met schilden ----
    MR, UR, UE = (264, 493), -188, -39; m_ = lambda y: UR+(y-1026)/.846; dk = dict(b=9.6, h=7.6, mat=PAN, vorm='rond')
    for s, u in ((1, UE), (-1, 2*UR-UE)): dakschild(g, [(MR[0], UR, 1026), (MR[1], UR, 1026), (550, u, 1152), (196, u, 1152)], buiten=(0, s), **dk); lig(g, 198, 548, u-1 if s > 0 else u+5, u-5 if s > 0 else u+1, 1153, 1157)
    for x, e, s in ((MR[0], 196, -1), (MR[1], 550, 1)): dakschild(g, [(x, UR, 1026), (e, UE, 1152), (e, 2*UR-UE, 1152)], buiten=(s, 0), **dk); lig(g, min(e-s, e-s*5), max(e-s, e-s*5), UE-5, 2*UR-UE+5, 1153, 1157)
    dwars_h(g, MR[1], lambda h: bk(h, [(UR-5, 1029.6), (UR-1.4, 1022.6), (UR+1.4, 1022.6), (UR+5, 1029.6), (UR, 1025)], MR[1]-MR[0], 0, PAN))
    # ---- kap van het voorblok, met de topgevel rechts ----
    k3 = 1.396; dakschild(g, [(346, -50, 1028), (381, -26, 1077), (381, 14, 1077), (437, 14, 1155), (437, UE, 1155), (346, UR, 1028)], buiten=(1, .1), **dk); dakschild(g, [(346, -50, 1028), (262, 8, 1152), (262, UE, 1152), (346, UR, 1028)], buiten=(-1, .1), **dk); dakschild(g, [(346, -50, 1028), (381, -26, 1077), (327, 8, 1152), (262, 8, 1152)], buiten=(0, 1), **dk)
    zijkap(g, 381, -1, 1077, k3, 45, 14, lambda y: -50+(y-1028)*58/124, 9.6, 7.6, PAN, 'rond'); bk(g, [(376, 1084), (380, 1074), (382, 1074), (386, 1084), (381, 1077.4)], 14.4, -24, PAN); bk(g, [(341, 1033), (345, 1024.6), (347, 1024.6), (351, 1033), (346, 1027.4)], -50, UR, PAN)
    topspant(g, 381, 1077, k3, 55, 8, 1151); wandvlak(g, (336, 0), (425, 0), lambda h, l: vakwand(h, [3, 30, 58, l-3], [1100, 1130, 1158], wand=Polygon([(3, 1158), (3, 1137), (45, 1084), (l-1, 1144), (l-1, 1158)]), kruis={(1, 1): 'x', (2, 1): '\\', (0, 1): '/'}))
    # ---- het torentje ----
    spits_h(g, 304, -20, 4, [(12, 1098), (21, 1118), (42, 1152)], 9.6, 7.6, PAN, 'rond'); spits_h(g, 304, -20, 8, [(1, 970), (8.6, 1030), (15, 1084), (19, 1126)], 9, 7.6, LEI, 'recht', .8, 22.5); lig(g, 264, 344, 20, -60, 1152.4, 1156)
    # ---- het lage dak op de hoek ----
    dakschild(g, [(427, -45, 1160), (502, 9, 1250), (427, 9, 1250)], buiten=(0, 1), **dk); dakschild(g, [(427, -45, 1160), (502, 9, 1250), (502, -47, 1250)], buiten=(1, 0), **dk)
    # ---- veranda ----
    f = lambda u: 1133+abs(u+60)*1.7; hv = lambda y: -60+(y-1133)/1.7
    dakschild(g, [(132, -60, 1133), (L2, -60, 1133), (L2, 10, 1252), (132, 10, 1252)], buiten=(0, 1), gaten=[[(219, hv(1162), 1162), (169, hv(1244), 1244), (269, hv(1244), 1244)]], **dk); dakschild(g, [(132, -60, 1133), (L2, -60, 1133), (L2, -130, 1252), (132, -130, 1252)], buiten=(0, -1), **dk)
    dwars_h(g, L2, lambda h: bk(h, [(-65, 1138), (-61, 1129.6), (-59, 1129.6), (-55, 1138), (-60, 1132.4)], L2-132, 0, PAN)); wandvlak(g, (132, -130), (132, 10), lambda h, l: (veer_h(h, [(0, 1253), (70, 1134), (l, 1253)], 6, 1.4, -2), houtnet(h, [box(0, 1210, l, 1216), box(67, 1140, 73, 1252)], -2, -7, binnen=Polygon([(0, 1253), (70, 1134), (l, 1253)]))))
    dakschild(g, [(205, -130, 1180), (205, -337, 1180), (138, -337, 1252), (138, -130, 1252)], buiten=(-1, 0), **dk)
    dwarskap(g, 219, 1160, 1.64, 56, 16, hv, 9.6, 7.6, PAN, 'rond'); topspant(g, 219, 1160, 1.64, 54, 11, 1246, 5.6); houtnet(g, [box(170, 1186, 268, 1192), box(216, 1165, 222, 1187), band_h([(196, 1226), (219, 1192)], 5), band_h([(242, 1226), (219, 1192)], 5)], 5, 0, binnen=Polygon([(166, 1250), (219, 1166), (272, 1250)]))
    wandvlak(g, (166, -26), (272, -26), lambda h, l: vakwand(h, [3, 28, 53, 78, l-3], [1190, 1216, 1250], wand=Polygon([(3, 1252), (3, 1246), (53, 1166), (l-3, 1246), (l-3, 1252)]), kruis={(1, 1): '/', (2, 1): '\\'}))
    lig(g, 134, L2-.2, 6, -4, 1252, 1259); lig(g, 157, 167, -4.2, -330, 1252, 1259)
    for u in (0, -95, -190, -322): staaf_h(g, 162, u, 1259, 1376, 5); lig(g, 153, 171, u+9, u-9, 1376, 1405, N)
    for x, e, a in ((157, 137, 0), (167, 190, 0)): bk(g, boog_h(x, 1296, e, 1258, 1262, 4.6), 2.4, -2.4)
    for u in (-95, -190): dwars_h(g, 162, lambda h: [bk(h, boog_h(u+s*5, 1296, u+s*28, 1258, 1262, 4.6), 2.4, -2.4) for s in (-1, 1)])
    # ---- de wenteltrap in zijn achtkante huisje ----
    cx, cu, r = 238, -146, 31; n = 24
    for i in range(8): a = math.radians(22.5+45*i); paal(g, (cx+r*math.cos(a), 1156), (cx+r*math.cos(a), 1376), 6, cu+r*math.sin(a)+3, cu+r*math.sin(a)-3, 1)
    for i in range(8):
        a, e = [(cx+(r-1)*math.cos(math.radians(22.5+45*(i+j))), cu+(r-1)*math.sin(math.radians(22.5+45*(i+j)))) for j in (1, 0)]
        wandvlak(g, a, e, lambda h, l: [bk(h, (2, y, l-2, y+4), 1, -2) for y in (1160, 1252, 1262, 1366)]+[bk(h, (l*(j+.5)/3-2, 1266, l*(j+.5)/3+2, 1366), .4, -1.4) for j in range(3) if i not in (2, 1)])
    for i in range(n): straal(g, cx, lambda h: bk(h, (2, 1376-(i+1)*5.1, r-3, 1376-i*5.1-2), 4.6, -4.6), (i*360/n*1.5+100,), cu)
    hals(g, cx, cu, [(3, 1376), (3, 1160)], HOUT)
    # ---- voet, stoep, schoorsteen en bekroningen ----
    voet_h(g, [(205, M2), (205, -180), (L2, -180), (L2, 0), (R2, 0), (R2, M1), (531, -75), (531, -115), (R2, -143), (R2, M2), (205, M2)], 1376, 1405)
    for x0, x1 in ((315, 341), (416, 442)): bk(g, (x0, 1391, x1, 1405), 3, 1.6, N, [(x0+2.4, 1393.4, x1-2.4, 1406)]); bk(g, (x0+2.4, 1393.4, x1-2.4, 1405), 2.6, 2.2, GROND)
    lig(g, 154, 269, 9, -330, 1376, 1382, N); lig(g, 157, 268.8, 4, -330, 1382.2, 1405, MORTEL); lig(g, 262, 277, 34, 3, 1378, 1405, N); lig(g, 153, 170, 34, 9.2, 1378, 1405, N)
    for i in range(3): lig(g, 170.2, 261.8, 9+(i+1)*8, 3, 1382.4+i*7.6, 1390+i*7.6, N)
    schoorsteen(g, 349.5, -230, 25, 32, 1070, 968, 5)
    pionnen(g, B_170, 'p1', (253, 962, 276, 1024), 264.5, [(264.5, UR, 0)]); pionnen(g, B_170, 'p2', (482, 958, 505, 1022), 492.8, [(493, UR, 0)]); pionnen(g, B_170, 'p3', (296, 931, 314, 972), 305, [(304, -20, 0)]); pionnen(g, B_170, 'p4', (128, 1062, 150, 1130), 138, [(138, -60, 0)]); pionnen(g, B_170, 'p5', (339, 984, 354, 1022), 346.4, [(346, -52, 4)])


# ---- Fig. 3: tuinhuis op een gewelfden onderbouw ----
def huis_3(g):
    L3, R3, D3, C3 = 652., 950., -210., 821.; Y = [1187, 1258, 1303]
    # ---- wanden ----
    def voor(h, l):
        X = [3.4, 50, 113, 225, l-3.4]; G = [(18, 1198, 40, 1254.6), (56, 1191, 109.6, 1254.6), (229, 1191, l-7, 1254.6)]
        vakwand(h, X, Y, 0, 6, 7, gaten=[*G, (117, 1191, 221, 1307)], kruis={(0, 1): '\\', (1, 1): 'x', (3, 1): 'x'}); spitsraam(h, G[0], -.6, 1, ny=4); spitsraam(h, G[1], -.6, 2, ny=4); spitsraam(h, G[2], -.6, 2, ny=4)
        for x0, x1, _, _ in ((52, 113, 0, 0), (225, l-3, 0, 0)): bk(h, (x0, 1255, x1, 1261), 2.6, -.1); staaf = (x0+x1)/2; h.knop(staaf, 1245, 2.4, 'o1+1 r.8', -.6, HOUT)
        deur_h(h, (137, 1193, 201, 1307), 2, -2, 5, 3, .7); [bk(h, (a, 1191, e, 1307), -1, -6, HOUT, [(a+3, 1196, e-3, 1300)]) for a, e in ((117, 137), (201, 221))]; [bk(h, (a+3, 1196, e-3, 1300), -4, -5, GLAS) for a, e in ((117, 137), (201, 221))]
        bk(h, (-1, 1303, l+1, 1311), 3, -8); bk(h, (0, 1178, l, 1185), 3, -7)
    wandvlak(g, (L3, 0), (R3, 0), voor)
    for a, e, c in (((R3, 0), (R3, D3), '/rxr\\'), ((R3, D3), (L3, D3), '/rxrxr\\'), ((L3, D3), (L3, 0), '/rxr\\')): muur(g, a, e, [1187, 1190.6+3, 1258, 1303], c, r=1, b=7); wandvlak(g, a, e, lambda h, l: (bk(h, (-1, 1303, l+1, 1311), 3, -8), bk(h, (0, 1178, l, 1185), 3, -7)))
    # ---- dak: een nok langs de gevel, die naar voren omslaat ----
    k = .96; f = lambda x, p=0.: 1042+abs(x-C3)*k+p*math.hypot(1, k); dk = dict(b=11, h=8.6, mat=PAN, vorm='rond'); V = 54; UR = -105
    dakschild(g, [(621, UR, 1042), (C3, UR, 1042), (C3-135, 30, 1171.6), (621, 30, 1171.6)], buiten=(0, 1), **dk); dakschild(g, [(621, UR, 1042), (C3, UR, 1042), (C3+135, UR-135, 1171.6), (621, UR-135, 1171.6)], buiten=(0, -1), **dk)
    dakschild(g, [(C3, V, 1042), (C3, UR, 1042), (C3-135, 30, 1171.6), (C3-148, 30, f(C3-148)), (C3-148, V, f(C3-148))], buiten=(-1, 0), **dk); dakschild(g, [(C3, V, 1042), (C3, UR, 1042), (C3+135, UR-135, 1171.6), (C3+156, UR-135, f(C3+156)), (C3+156, V, f(C3+156))], buiten=(1, 0), **dk)
    bk(g, [(C3-5, 1045), (C3-1.2, 1038.4), (C3+1.2, 1038.4), (C3+5, 1045), (C3, 1041)], V+.4, UR, PAN); dwars_h(g, C3, lambda h: bk(h, [(UR-5, 1045), (UR-1.2, 1038.4), (UR+1.2, 1038.4), (UR+5, 1045), (UR, 1041)], 200, 0, PAN))
    lig(g, 622, 686, 29, 24, 1173, 1178); lig(g, 622, 955, UR-129, UR-134, 1173, 1178)
    wandvlak(g, (621, UR-135), (621, 30), lambda h, l: (veer_h(h, [(0, 1172.6), (135, 1043), (270, 1172.6)], 7, 1.4, -2), houtnet(h, [box(131, 1040, 139, 1178), box(20, 1118, 250, 1125), boog_h(30, 1176, 131, 1100, 1118, 6), boog_h(240, 1176, 139, 1100, 1118, 6)], -2, -8, binnen=Polygon([(3, 1177), (3, 1175), (135, 1048), (267, 1175), (267, 1177)]))))
    wandvlak(g, (L3, D3), (L3, 0), lambda h, l: vakwand(h, [3.4, 52, 105, 158, l-3.4], [1064, 1100, 1140, 1181], wand=Polygon([(0, 1181), (0, 1152), (105, 1050), (l, 1152), (l, 1181)]), kruis={(1, 1): '/', (2, 1): '\\', (0, 2): '/', (3, 2): '\\'}))
    for u in (-6, D3+6): bk(g, [(L3, 1179), (622, 1179), (626, 1187), (640, 1198), (648, 1212), (L3, 1228)], u+4, u-4)
    # ---- de topgevel op twee vrije stijlen ----
    u = 42.
    vlak = Polygon([(700, 1182), (700, f(700, 4)), (C3, f(C3, 4)), (942, f(942, 4)), (942, 1182)])
    houtnet(g, [box(816.6, 1040, 825.6, 1131), *[q for s in (-1, 1) for q in (Polygon([(C3+s*x, y) for x, y in pad('3,1058 8,1058 B20,1090,34,1128,58,1176 50,1176 B28,1130,14,1094,3,1072')]), Polygon([(C3+s*x, y) for x, y in pad('3,1118 B20,1128,40,1140,78,1177 58,1177 B38,1150,20,1138,3,1131')]), Polygon([(C3+s*x, y) for x, y in pad('3,1096 B10,1104,18,1104,27,1098 31,1106 B20,1114,10,1112,3,1108')]))]], u, u-8, binnen=vlak)
    bk(g, vlak.difference(Polygon([(C3+s*x, y) for s, P_ in ((1, [(0, 1058), (8, 1066), (22, 1095), (37, 1132), (54, 1178), (54, 1190)]), (-1, [(54, 1190), (54, 1178), (37, 1132), (22, 1095), (8, 1066)])) for x, y in P_])), u-3, u-5, HOUT)
    delen_h(g, Polygon([(C3-126, 1179), (C3-126, f(C3-126, 7)), (C3, f(C3, 7)), (948, f(948, 7)), (948, 1179)]), 9, 0, 3)
    for y0, y1 in ((1066, 1050), (1131, 1114)): bk(g, (815.6, y1, 826.6, y0), u+1.6, u-9)
    P = [(C3-150, f(C3-150, .6)), (C3, f(C3, .6)), (C3+156, f(C3+156, .6))]; veer_h(g, P, 8, u+10.5, u+6); veer_h(g, P, 2.6, u+12, u+10.3, zak=.2); bk(g, (702, 1176, 940, 1183), u+1, u-9, HOUT)
    for x in (765, 877): staaf_h(g, x, u-4, 1183, 1310, 5, kop_=9); lig(g, x-4, x+4, u-9.4, -.2, 1176, 1183)
    for x, s in ((702, -1), (942, 1)): dwars_h(g, x, lambda h: bk(h, pad('0,1176 42,1176 42,1184 B24,1190,8,1206,5,1236 0,1236'), 4, -4)); bk(g, (x-4.6, 1187, x+4.6, 1303), 3, .1)
    balustrade(g, 771, 871, 1265, 1301, u-2, 8, 3, 'rond'); bk(g, (770, 1301, 872, 1310), u+1, u-8)
    # ---- de onderbouw met het gewelf ----
    boog = Point(775, 1425.6).buffer(83.6, quad_segs=24); ring = Point(775, 1425.6).buffer(110, quad_segs=24).difference(boog); wand = box(648, 1311, 882, 1405); wand = wand.difference(boog)
    vol = wand.difference(Polygon([(640, 1300), (750, 1300), (750, 1311)]+[p for i in range(10) for p in ((750-i*12.4, 1311+i*9.4), (750-(i+1)*12.4, 1311+i*9.4))][1:]+[(600, 1405), (600, 1300)]).buffer(0))
    stenen_h(g, vol.difference(ring.buffer(.4)), 13.4, 36, 50, 2.4, N, voeg=1.1, y0=1311)
    for i in range(15):
        a, e = [math.radians(180+i_*12) for i_ in (i, i+1)]; w = Polygon([(775, 1425.6), (775+300*math.cos(a), 1425.6+300*math.sin(a)), (775+300*math.cos(e), 1425.6+300*math.sin(e))]).buffer(-.55, join_style=2).intersection(ring).intersection(vol); [bk(g, d, 51, 40, N) for d in delen(w) if d.area > 6]
    bk(g, vol.buffer(-.5), 47.3, 4.2, MORTEL); lig(g, 745, 884, 52, 3.4, 1308.4, 1313, N)
    for i in range(10): lig(g, 750-(i+1)*12.4-1, 750-i*12.4, 51.4, 4.2, 1311+i*9.4-.2, 1311+i*9.4+2.4, N)
    lig(g, 604, 626, 53, 3, 1356, 1405, N); lig(g, 602, 628, 55, 1, 1352, 1356.2, N)
    bk(g, (894, 1318, 950, 1405), 3.6, 2.6, N, [(899, 1324, 945, 1406)]); deur_h(g, (899, 1324, 945, 1405), 2, 1.4, 2.6, 2, .1)
    voet_h(g, [(L3, D3), (L3, 0), (893, 0)], 1311, 1405, 3); voet_h(g, [(R3-.1, 0), (R3, 0), (R3, D3), (L3, D3)], 1311, 1405, 3, dik=7); stenen_h(g, box(893, 1311, R3, 1318), 13, 36, 3, 2, N, voeg=1.1, y0=1311)
    # ---- de ijzeren leuning ----
    bk(g, band_h([(620, 1352), (759, 1270)], 5), 50, 45); lijn = lambda x: 1352-(x-620)*82/139
    for x in (634, 672, 712, 751): bk(g, (x-1.3, lijn(x)-6, x+1.3, lijn(x)+min(44, 1405-lijn(x))), 48.6, 46.4, STAAL); g.knop(x, lijn(x)+20, 2, 'o.8+1 r.5', 48.6, STAAL)
    for a, e in ((634, 672), (672, 712), (712, 751)):
        m = (a+e)/2; y = lijn(m)+22; g.krul(m-6, y-5, 9, 47.4, 2.2, 1, 30, STAAL); g.krul(m+6, y+6, 9, 47.4, 2.2, 1, 210, STAAL); bk(g, band_h([(a, lijn(a)+40), (e, lijn(e)+40)], 2), 48.4, 46.6, STAAL)
    pionnen(g, B_170, 'q1', (617, 986, 635, 1038), 626, [(625, UR, 1)]); pionnen(g, B_170, 'q2', (808, 963, 836, 1040), 821.5, [(C3, V-4, 0)])


def fig_1(g): huis_1(g)


def fig_2(g): huis_2(g)


def fig_3(g): huis_3(g)


def fig_1a(g): plan(g, '1a', (155, 176, 322, 367), dun=2.9, wis=[(190, 332.6, 258.6, 385)], huis=[(166, 186, 291, 241), (197, 241, 291, 330), (261, 316, 315, 362)], trap=[recht(262.5, 256, 275, 314, 19, 'v')])


def fig_2a(g): plan(g, '2a', (752, 178, 948, 368), dun=2.9, wis=[(761, 170, 779, 342)], huis=[(784, 185, 920, 254), (815, 254, 920, 341), (920, 276, 940, 318)], trap=[wentel(800, 268, 2, 15, 0, 330, 14)], stoep=[recht(768, 343, 810, 360, 4, '^')], extra=[(v, 0, 16, HOUT) for v in ((757, 183, 763, 189), (757, 252, 763, 258), (757, 295, 763, 301), (757, 340, 763, 346))]+[((759, 344, 767, 364), 0, 9, N), ((810, 344, 818, 364), 0, 9, N)])


@blad(B_170, 'Vakwerkhuizen', (-26, 14), 1575)
def _(b, H):
    g = Gevel(b, H, B_170)
    for f in (fig_1, fig_2, fig_3, fig_1a, fig_2a): f(g)
