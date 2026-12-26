"""Deel I, plaat 57: muurwerk in bergsteen. Twintig wijzen om de blokken te verbinden en af te werken: vlak werk in twee kleuren,
schijnvoegen, lijsten, diamantkoppen, ruw behakte en gesponnen blokken, met de doorsneden a tot en met g en de hoeken h, i en k."""
from i_27_topgevels import *
import numpy as np
from scipy import ndimage as nd

DIK = 30                                                                                             # de dikte van de muur
ROOD = BAK                                                                                           # de gearceerde blokken: steen van een andere kleur


# ---- Hulpen ----
def zijde(g, X, T, doe):
    """De linker zijkant van een blok als eigen tekenvlak op x = X: plaatselijk x van 0 (achter) tot T (voor), `uit` steekt naar links uit."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); g.b.d.append({'g': [e for u in w.d for e in (u['g'] if isinstance(u, dict) and 'g' in u and 'm' not in u else [u])], 'm': [0, 1, 0, X, -1, 0, 0, T, 0, 0, 1, 0]})


def muur(g, x0, x1, lagen_, kleur=(), voeg=1., diep=DIK, terug=1, kant=0):
    """Vlakke blokken: `lagen_` = [(y0, y1, [stootvoegen]), ...]; `kleur` = vakken waarin het blok gekleurd is; de voeg ligt `terug` achter het vlak, `kant` = een smalle velling om elk blok."""
    K = unary_union([box(*k) for k in kleur]) if kleur else Polygon(); v = voeg/2; ya, yb = lagen_[0][0], lagen_[-1][1]
    for y0, y1, xs in lagen_:
        X = [x0, *xs, x1]
        for a, b in zip(X, X[1:]):
            q = (a+(v if a > x0 else 0), y0+(v if y0 > ya else 0), b-(v if b < x1 else 0), y1-(v if y1 < yb else 0)); m = ROOD if K.contains(Point((q[0]+q[2])/2, (q[1]+q[3])/2)) else N; g.vlak(q, -kant, diep, m); kant and g.lijst([(q[2], q[3]), (q[2], q[1]), (q[0], q[1]), (q[0], q[3])], f'p{kant}+{kant}', -kant, 1, m); kant and g.vlak((q[0]+kant, q[1]+kant, q[2]-kant, q[3]-kant), 0, 1, m)
    g.vlak((x0+.8, ya+.8, x1-.8, yb-.8), -terug, diep-1, MORTEL)


def _vlakwerk(g, x0, x1, lagen_, kleur=()):
    """Vlak werk met duidelijke, terugliggende voegen."""
    muur(g, x0, x1, lagen_, kleur, 2.6, DIK, 4.4, .8)


def kopvlakken(g, v, p, q, uit, hoog, knip=None, mat=N):
    """Een diamantkop op rechthoek v met de nok p-q, afgesneden op `knip`."""
    x0, y0, x1, y1 = v; k = box(*knip) if knip else box(-9e3, -9e3, 9e3, 9e3); lig = abs(p[0]-q[0]) >= abs(p[1]-q[1]); p, q = sorted((p, q)) if lig else sorted((p, q), key=lambda c: c[1]); vl = []
    LB, RB, RO, LO = (x0, y0), (x1, y0), (x1, y1), (x0, y1)
    for a, b, top in ((LO, RO, [q, p] if lig else [q]), (RO, RB, [q] if lig else [p, q]), (RB, LB, [p, q] if lig else [p]), (LB, LO, [p] if lig else [q, p])):
        l = math.dist(a, b); ux, uz = (b[0]-a[0])/l, (a[1]-b[1])/l; f = lambda x, y: ((x-a[0])*ux+(a[1]-y)*uz, -(x-a[0])*uz+(a[1]-y)*ux); h = max(f(*c)[1] for c in top)
        if h < .05: continue
        for d in delen(Polygon([a, b, *dict.fromkeys(top)]).buffer(0).intersection(k)):
            if d.area > .5: r = [f(*c) for c in d.exterior.coords[:-1]]; r = r if Polygon(r).exterior.is_ccw else r[::-1]; vl.append({'g': [[mat, 0, round(-uit, 2), round(1-uit, 2), [round(w, 2) for c in r for w in c], round(-hoog/h, 4), 0, 1]], 'm': [round(ux, 5), 0, round(-uz, 5), round(a[0], 2), 0, 1, 0, 0, round(uz, 5), 0, round(ux, 5), round(g.H-a[1], 2)]})
    g.b.d.append({'g': vl})


def blok(g, v, leden_, uit=0, knip=None, kop=0, staand_=0, plint=0, mat=N):
    """Een blok met een lijst om zijn voorkant, op een muurvlak op `uit`; buiten `knip` is het afgebroken. `kop` = hoogte van de diamantkop, `plint` = de rand eromheen."""
    x0, y0, x1, y1 = v; a, c, b, d = (max(x0, knip[0]), max(y0, knip[1]), min(x1, knip[2]), min(y1, knip[3])) if knip else v; q = leden(leden_); w, u = q[-1]
    er = [x1 <= b+.01, y0 >= c-.01, x0 >= a-.01, y1 <= d+.01]; P = [(b, d), (b, c), (a, c), (a, d)]                      # rechts, boven, links, onder; hoeken RO, RB, LB, LO
    if smal := (b-a < w and er[0] != er[2]):                                                          # afgebroken binnen de lijst: alleen de eerste leden
        t = b-a-.02; i = next(i for i, e in enumerate(q) if e[0] > t); (l0, h0), (l1, h1) = q[i-1], q[i]; leden_ = [*q[:i], (t, h0+(h1-h0)*(t-l0)/(l1-l0))]
    if all(er): g.lijst(P, leden_, uit, 1, mat, .5)
    else:
        for i in range(4):
            if er[i] and not er[i-1]:
                n = 1
                while er[(i+n) % 4] and n < 4: n += 1
                g.lijst([P[(i+j) % 4] for j in range(n+1)], leden_, uit, 0, mat, .5)
    if smal: return
    A, C, B, D = a+w*er[2], c+w*er[1], b-w*er[0], d-w*er[3]; g.vlak((A-.3*er[2], C-.3*er[1], B+.3*er[0], D+.3*er[3]), uit+u, .5-uit, mat)
    if kop:
        f = (x0+w+plint, y0+w+plint, x1-w-plint, y1-w-plint); h = min(f[2]-f[0], f[3]-f[1])/2; mx, my = (f[0]+f[2])/2, (f[1]+f[3])/2; p, r = ((mx, f[1]+(staand_ or h)), (mx, f[3]-(staand_ or h))) if f[3]-f[1] > f[2]-f[0]+1 else ((f[0]+h, my), (f[2]-h, my))
        kopvlakken(g, f, p, r, uit+u, kop, (a, c, b, d), mat)


def hoekblok(g, x0, x1, y0, y1, af, u, uit, rechts=1, boven=1, onder=1, diep=DIK, mat=N):
    """Een blok met een afgeschuinde voor- en linkerkant; de zijkant keert om de hoek van de muur om. x0 en `uit` + u zijn de buitenvlakken."""
    e = x1-(af+.5 if rechts else 0); t = (f'p{af}+{u} ' if onder else f'r.01+{u} ')+f'r{y1-y0-af*(boven+onder):.2f} '+(f'p{af}-{u}' if boven else ''); kap_(g, x0+u, e, y1, t, uit, diep, mat, 2, 0)
    if rechts:
        def maak(): blok(g, (e-9, y0-(0 if boven else 9), x1, y1+(0 if onder else 9)), f'p{af}+{u}', uit, (e, y0, x1, y1), mat=mat); g.vlak((e, y0, x1, y1), uit+.01, diep, mat)
        maak()


def ruw(g, v, hoog=9., zaad=0, uit=0, cel=1.7, scherf=13, mat=N):
    """Een ruw behakte kop: scherven met elk hun eigen helling, steil langs de rand."""
    x0, y0, x1, y1 = v; r = np.random.default_rng(zaad); k = Klei(v, cel); n = max(5, int((x1-x0)*(y1-y0)/scherf**2)); px, py = r.uniform(x0, x1, n), r.uniform(y0, y1, n); a, b = r.uniform(-.34, .34, n), r.uniform(-.34, .34, n); c = r.uniform(.62, .95, n)*hoog
    d = np.stack([np.hypot(k.X-p, (k.Y-q)*1.2) for p, q in zip(px, py)]); i = d.argmin(0); vlak_ = c[i]+(k.X-px[i])*a[i]+(k.Y-py[i])*b[i]; golf = nd.gaussian_filter(r.normal(size=k.h.shape), 1.1)*2.6
    f = k.masker(box(*v)); golft = nd.gaussian_filter1d(r.normal(size=k.h.shape[1]), 2.)[None, :]*1.4; rand = np.clip((f+golft)/3.6, 0, 1); k.h = np.where(f > 0, np.clip(vlak_+golf, hoog*.35, hoog*1.12)*np.sqrt(1-(1-rand)**2), 0); k.klaar(g, uit, mat, .5)


def frijnen(g, v, n, uit=0, liggend=0, mat=N):
    """Gefrijnde slag: smalle evenwijdige beitelslagen op een vlakke rand."""
    x0, y0, x1, y1 = v; p = ((y1-y0) if liggend else (x1-x0))/n; q = [e for i in range(n) for e in ((i*p, .05), (i*p+p*.5, .75))]+[(n*p, .05)]
    if liggend: g.vlak(v, uit-.4, 4-uit, mat); g.zet(mat, 1, round(x0, 2), round(x1, 2), [round(w, 2) for a, b in [*q, (n*p, -.6), (0, -.6)] for w in (-uit-b+.4, g.H-y1+a)])
    else: g.vlak(v, uit-.4, 4-uit, mat); g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(w, 2) for a, b in [*q, (n*p, -.6), (0, -.6)][::-1] for w in (x0+a, -uit-b+.4)])


# ---- Vlak werk ----
def om_en_om(ys, a, b, eerst=0): return [(y0, y1, (a, b)[(i+eerst) % 2]) for i, (y0, y1) in enumerate(zip(ys, ys[1:]))]


def fig_1(g): _vlakwerk(g, 84.5, 290, om_en_om([145, 162, 195, 229, 262, 296, 329.6, 347], [127, 216], [171.5, 260.5], 1))
def fig_2(g): _vlakwerk(g, 320.5, 528, om_en_om([145, 162.6, 195.6, 229, 262.6, 296, 330, 347], [365, 452.6, 485.6], [391.6, 425, 512.6], 1))
def fig_3(g): _vlakwerk(g, 558, 764, om_en_om([145, 153.6, 187, 203.6, 237.6, 253, 286, 302.6, 336, 345], [623.6, 689.6, 756], [590.6, 656.6, 722.6], 1))


def fig_4(g):
    y = [141, 151.6, 184.4, 201, 235, 250.6, 283.6, 300.6, 333.6, 344]; _vlakwerk(g, 794.6, 1002, om_en_om(y, [829, 861.6, 930, 963], [896, 997]), [(794, a, 1003, b) for a, b in zip(y[::2], y[1::2])])


def fig_5(g):
    y = [378.6, 415, 433, 469, 487, 523, 541, 577]; _vlakwerk(g, 87, 293, om_en_om(y, [160.6, 248], [146, 176, 233, 262]), [(a, c, b, d) for a, b in ((146, 176), (233, 262)) for c, d in zip(y[1::2], y[2::2])])


def fig_6(g):
    y = [378, 387.6, 420.6, 436.6, 470, 486, 518, 535, 567.6, 576]; _vlakwerk(g, 323, 528, om_en_om(y, [388.6, 454, 503], [357, 421, 486, 519]), [(388.6, c, 454, d) for c, d in zip(y[::2], y[1::2])]+[(a, c, b, d) for a, b in ((323, 357), (486, 519)) for c, d in zip(y[1::2], y[2::2])])


def fig_7(g):
    y = [377, 387, 407, 427, 446.8, 467, 487, 507, 527, 547, 566.8, 576]; _vlakwerk(g, 559, 764, om_en_om(y, [610.6, 661.6, 688, 739.6], [598.6, 624, 675, 727, 753]), [(661.6, c, 688, d) for c, d in zip(y[::2], y[1::2])]+[(a, c, b, d) for a, b in ((598.6, 624), (727, 753)) for c, d in zip(y[1::2], y[2::2])])


def fig_8(g):
    y = [376, 385, 405, 425, 444.6, 465, 485, 505, 525, 545, 564.8, 574]; _vlakwerk(g, 795, 1002, om_en_om(y, [846, 896.6, 947.6, 998], [833, 859, 884, 910, 935, 961, 985]), [(a, c, b, d) for a, b in ((833, 859), (884, 910), (935, 961), (985, 1002)) for c, d in zip(y[1::2], y[2::2])])


# ---- Schijnvoegen ----
def spitse_voeg(g, x0, x1, A, B):
    y = [609, 625, 658, 691, 724.6, 757, 790, 805]; g.vlak((x0+4.6, y[0]+.5, x1-.5, y[-1]-.5), -6.4, DIK-1, MORTEL)
    for i, (a, b) in enumerate(zip(y, y[1:])):
        X = [x0, *(A if i % 2 else B), x1]; bo, on = int(i > 0), int(i < len(y)-2); c, d = a+.2*bo, b-.2*on
        for j, (p, q) in enumerate(zip(X, X[1:])):
            r = int(q < x1)
            if not j: hoekblok(g, p, q-.2*r, c, d, 4, 4, -4, r, bo, on)
            else: e = (p+.2, c, q-.2*r, d); g.samen(lambda: (blok(g, (e[0], c-(0 if bo else 9), e[2]+(0 if r else 9), d+(0 if on else 9)), 'p4+4', -4, e), g.vlak(e, -3.9, DIK)))


def fig_9(g): spitse_voeg(g, 90, 294, [140, 228], [184.6, 271])
def fig_10(g): spitse_voeg(g, 325, 528, [390.6, 478, 510], [418, 450.6])


# ---- Lijsten en diamantkoppen ----
def lijstwerk(g, x, lagen_, leden_, rechts, T=DIK, kop=0):
    """Blokken met een lijst op een glad muurvlak, met dezelfde blokken op de zijkant; `lagen_` = [(y0, y1, [(x0, x1), ...]), ...]."""
    ya, yb = lagen_[0][0], lagen_[-1][1]; g.vlak((x, ya, rechts, yb), 0, T)
    ver = lambda i, y0, y1: (y0-(12 if not i else 0), y1+(12 if i == len(lagen_)-1 else 0))
    for i, (y0, y1, X) in enumerate(lagen_):
        a, b = ver(i, y0, y1)
        for p, q in X: g.samen(lambda: blok(g, (p, a, q, b), leden_, 0, (x, ya, rechts, yb), kop))

    def zijkant(h):
        for i, (y0, y1, X) in enumerate(lagen_): a, b = ver(i, y0, y1); blok(h, (-26-14*(i % 2), a, T-1.5, b), leden_, 0, (0, ya, T, yb), kop)
    zijde(g, x, T, zijkant)


def fig_11(g):
    A = [(571, 635), (639, 715.4), (719, 795)]; B = [(571, 676), (680.4, 756), (759, 835)]
    lijstwerk(g, 569, [(605, 638.4, A), (640.6, 681, B), (684.4, 725, A), (728, 769.6, B), (772, 803, A)], 'r2+3 k7+6.2 r1.8+.6 r0+1.6', 764)


def fig_12(g):
    A = [(805.8, 891.4), (894.6, 977.4), (981, 1064)]; B = [(805.8, 848.8), (852, 935), (938.6, 1022)]
    lijstwerk(g, 802.6, [(603, 636.4, A), (639, 680, B), (683, 724.4, A), (727, 768.6, B), (771, 802, A)], 'r2.8+2 o5.6+3.8 r2.8+1.4', 1001, kop=3.8)


def fig_13(g):
    y = [(838, 840), (842, 883), (886, 912), (914.6, 955.6), (958, 983.6), (986, 1026.6), (1029, 1031)]; hoog = [(91, 158.8), (161.4, 242.8), (245.4, 330)]; laag = [(91, 145), (147.4, 173.6), (176, 227.6), (230, 256.4), (259, 340)]
    g.vlak((95.6, 836, 296.4, 1033), -4.8, DIK-1)
    for i, (a, b) in enumerate(y):
        bo, on = int(i > 0), int(i < 6)
        for j, (p, q) in enumerate(laag if i % 2 == 0 else hoog):
            r = int(q < 297); q = min(q, 297)
            if not bo or not on: a, b = (836, 840) if not bo else (1029, 1033)
            if not j: hoekblok(g, p, q, a, b, 2.4, 2.4, -2.4, r, bo, on)
            else:
                e = (p, a, q, b); kop = 6 if i % 2 == 0 and j in (1, 3) else 0
                g.samen(lambda: (blok(g, (p, a-(0 if bo else 22), q+(0 if r else 9), b+(0 if on else 22)), 'p2.4+2.4', -2.4, e, kop), g.vlak(e, -2.3, DIK)))


# ---- Ruw en gesponnen werk ----
def fig_14(g):
    y = [834, 868, 912, 955.6, 999.4, 1033]; A, B = [407, 511.6], [452]; g.vlak((336, 834.5, 531.5, 1032.5), -3.4, DIK-1)
    for i, (a, b) in enumerate(zip(y, y[1:])):
        X = [334, *(B if i % 2 else A), 532]; c, d = a+(1.8 if i else 0), b-(1.8 if i < 4 else 0)
        for j, (p, q) in enumerate(zip(X, X[1:])):
            e, f = p+(1.8 if j else 0), q-(1.8 if q < 532 else 0); g.vlak((e, c, f, d), 0, DIK); ruw(g, (e+(2.6 if j else 1.5), c+(2.6 if i else 0), f-(2.6 if q < 532 else 0), d-(2.6 if i < 4 else 0)), 8.5, i*7+j+3)
        zijde(g, 334, DIK, lambda h: ruw(h, (1, c+(2.6 if i else 0), DIK-1.5, d-(2.6 if i < 4 else 0)), 7.5, i+60))


def gesponnen(g, x, lagen_, rechts):
    ya, yb = lagen_[0][0], lagen_[-1][1]; g.vlak((x, ya, rechts, yb), 0, DIK)
    for i, (y0, y1, X) in enumerate(lagen_):
        for p, q in X: e = min(q, rechts); g.vlak((p, y0, e, y1), 4.4, 0); g.samen(lambda: blok(g, (p, y0, q, y1), 'p1.2+1.2', 4.4, (x, ya, rechts, yb)))
        zijde(g, x, DIK, lambda h: h.vlak((0 if i % 2 else 1.5, y0, DIK-2, y1), 5.4, 0))


def fig_15(g):
    A = [(573, 623), (626, 676), (679, 729), (732, 790)]; B = [(573, 649.4), (652.6, 755), (758, 840)]
    gesponnen(g, 570, [(837.6, 860.4, A), (863.6, 915.6, B), (918.8, 942.6, A), (945.8, 999, B), (1002, 1026, A)], 764)


def fig_16(g):
    A = [(804, 862.4), (865.6, 919.6), (922.8, 978), (981, 1040)]; B = [(804, 831.6), (834.6, 891), (894, 950), (953, 1030)]
    gesponnen(g, 801.6, [(835, 849, A), (852, 885, B), (888, 921.4, A), (924.4, 938.4, B), (941.4, 973.6, A), (976.6, 1009.4, B), (1012.4, 1027, A)], 1001)


# ---- Losse rijen ----
def fig_17(g):
    K = (90, 1099, 297, 1179.6); g.vlak((90, 1099, 92, 1179.6), 0, DIK)
    for p, q in ((91.6, 173.4), (174, 254.8), (255.4, 337)): e = min(q, 297); g.vlak((p, 1099, e, 1179.6), 0, DIK); g.samen(lambda: blok(g, (p, 1099, q, 1179.6), 'r3+.4 r0+1.6 r1.2+0 p4.2+3.6', 0, K))


def fig_18(g):
    K = (328, 1096.4, 532, 1177.6)
    for p, q in ((328, 408.4), (409, 489), (489.6, 570)): e = min(q, 532); g.vlak((p, 1096.4, e, 1177.6), 0, DIK); g.samen(lambda: blok(g, (p, 1096.4, q, 1177.6), 'r3.4+.4 r0+2 r4.6+0 r0+1.6', 0, K, 15))


def fig_19(g):
    K = (567, 1095, 767, 1175.6); L = 'r.2+.2 p7+6 r1.6+0 r0-1.6 p3-2'
    for p, q in ((567, 647.4), (647.8, 728), (728.4, 809)):
        e = min(q, 767); g.vlak((p, 1095, e, 1175.6), 0, DIK); g.samen(lambda: blok(g, (p, 1095, q, 1175.6), L, 0, K)); m = (p+q)/2
        g.samen(lambda: (g.vlak((m-21.6, 1113.4, min(m+21.6, 767), 1157), 3.8, -2), kopvlakken(g, (m-21.6, 1113.4, m+21.6, 1157), (m, 1135.2), (m, 1135.2), 3.8, 11, K)))


def fig_20(g):
    K = (798, 1057, 1002, 1175.6); L = 'r3.4+.4 r0+1.6 p7.4+5'; y = (1057, 1175.6)
    for p, q, s_ in ((798, 879.6, 31), (880.2, 961.4, 48.6), (962, 1043.4, 0)): e = min(q, 1002); g.vlak((p, y[0], e, y[1]), 0, DIK); g.samen(lambda: blok(g, (p, y[0], q, y[1]), L, 0, K, 11*(s_ > 0), s_))


# ---- Doorsneden a tot en met g ----
def details(g):
    """Doorsneden over de voeg: de linkerkant is het voorvlak, van de voeg naar het vlak van het blok gemeten."""
    rond_uit = lambda cx, cy, r, n=7: [(cx-r*math.sin(i/n*math.pi/2), cy-r*math.cos(i/n*math.pi/2)) for i in range(n+1)]
    P = [(93, 131, 1467, (1278.8, 1413), [(97.4, 0), (97.4, 7.2), (93, 7.2)]),
         (166.6, 209, 1438, (1278, 1412), [(181, 0), (166.6, 15.2)]),
         (240, 285, 1438, (1276.6, 1410.6), [(257.6, 0), (257.6, 6.6), (250, 6.6), (240, 16.2)]),
         (313, 354, 1438, (1274.8, 1409.4), [(331.6, 0), (331.6, 4.5), *rond_uit(319, 10.6, 6)]),
         (386.6, 432, 1440, (1274.8, 1409), [(406, 0), (406, 4.6), (400.4, 4.6), (400, 6.4), *vloei([(399.4, 8), (397.6, 10), (394, 12), (390.4, 14), (388.2, 16.8), (388.2, 19.2), (390.4, 20.8)], 4), (390.4, 23.2), (386.6, 23.2)]),
         (459, 505, 1440, (1274.4, 1408.6), [(480.6, 0), (480.6, 4.6), (475.2, 4.6), *rond_uit(475.2, 21.6, 13, 10), (459, 21.6)])]
    for x, x1, eind, (v, w), rand in P:
        for y0, y1, bo, on in ((1246, v, 0, 1), (v, 1340, 1, 0), (1346, w, 0, 1), (w, eind, 1, 0)):
            g.vlak(Polygon([*([(a, y0+.15+h) for a, h in rand] if bo else [(x, y0)]), *([(a, y1-.15-h) for a, h in rand[::-1]] if on else [(x, y1)]), (x1, y1-.15*on), (x1, y0+.15*bo)]).buffer(0), 0, 64)
    # g: het zijaanzicht van een muur met diamantkoppen
    X = 543; T = 70; g.vlak((551.6, 1237, 560, 1446), 0, T)
    for y0, y1 in ((1144.6, 1269), (1278.6, 1402.8), (1412.4, 1536.6)):
        a, b = max(y0, 1237), min(y1, 1446); g.vlak((X, a, 551.8, b), 0, T); zijde(g, X, T, lambda h: blok(h, (-46, y0, T, y1), 'r2.8+.1 o8.6+12 r2.8+.3 r0+3.6', 0, (0, a, T, b), 18.6))


def hoek_(g, x, x1, ys, voegen, T, boss, L):
    """Een hoek van twee blokken met gefrijnde randen en een kop met de rand `L`; x = de hoek, `ys` = de grenzen, `voegen` = (strook, voeg) tussen de blokken."""
    y0, a, b, y1 = ys; bo, on = voegen
    for c, d, boven in ((y0, a, 1), (b, y1, 0)):
        g.vlak((x, c, x1, d), 0, T); s = boss; q = (x+s, c-60, x1+60, d-s) if boven else (x+s, c+s, x1+60, d+60); K = (x, c, x1, d)
        g.samen(lambda: blok(g, q, L, 0, K)); r = (x, c, x+s-1.2, d); frijnen(g, r, round((d-c)/2.6), .4, 1); frijnen(g, (x+s-1.2, d-s+1.2, x1, d) if boven else (x+s-1.2, c, x1, c+s-1.2), round((x1-x-s)/2.6), .4)
        zijde(g, x, T, lambda h: blok(h, (-60, q[1], T-s, q[3]), L, 0, (0, c, T, d)))


def hoeken(g):
    # h: gebouchardeerde kop met een steile rand, voeg met een smalle velling
    hoek_(g, 580, 686, (1240, 1329.4, 1351.4, 1437), (0, 0), 46, 13.6, 'p5.4+12 r1.4+1')
    g.vlak((597, 1334.6, 686, 1346), -12, 46)
    kap_(g, 585.4, 686, 1334.8, 'p5.4+5.4', -5.4, 46, N, 2, 0); kap_(g, 580, 686, 1351.6, 'p5.4-5.4', 0, 46, N, 2, 0)
    # i: kop met een holle rand, spitse voeg
    hoek_(g, 725, 832, (1240, 1331, 1352.4, 1437), (0, 0), 46, 11, 'h9.6+8 r1+5.6')
    kap_(g, 735.6, 832, 1341.7, 'p10.7+10.6', -10.6, 46, N, 2, 0); kap_(g, 725, 832, 1352.4, 'p10.7-10.6', 0, 46, N, 2, 0)
    # k: ruw behakte kop met gefrijnde randen en een diepe rechte voeg
    x, x1, T = 888, 1008, 60; g.vlak((903, 1332, x1, 1350.6), -15, T)
    for c, d, boven in ((1242, 1333, 1), (1349.4, 1434, 0)):
        g.vlak((x, c, x1, d), 0, T); frijnen(g, (x, c, x+18, d), round((d-c)/3), .4, 1); frijnen(g, (x+18, 1317, x1, d) if boven else (x+18, c, x1, 1368), round((x1-x-18)/3.4), .4)
        v = (x+18, c, x1, 1318) if boven else (x+18, 1366, x1, d); ruw(g, v, 26, 11 if boven else 12, 0, 2., 24)
        zijde(g, x, T, lambda h: ruw(h, (2, v[1], T-3, v[3]), 27, 21 if boven else 23, 0, 2., 24))


@blad('060L', 'Muurwerk in bergsteen: verbanden, schijnvoegen, lijsten en diamantkoppen', (18, 5), 1543)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18, fig_19, fig_20, details, hoeken): f(g)
