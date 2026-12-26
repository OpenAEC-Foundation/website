"""Gugel, plaat IV.12: wandbekleedingen, dichtgewerkt. Beschotten van losse planken met deklatten, schuine kanten en uitgezaagde zoomen, met de doorsneden a tot en met i."""
from i_59_verschillende_vloeren import *
from shapely import STRtree

B_150 = '184L'


# ---- Timmerwerk: planken, latten met schuine kanten en zaagwerk ----
def fijn_150(q): return [round(v, 2) for c in list(q.exterior.coords)[:-1] for v in c]


def plak_150(g, d, achter, voor, mat=HOUT, i=0):
    """Het i-de stuk van een plank. Elk stuk ligt een onmeetbaar klein beetje anders, zodat ze bij het inpakken samen in een groep blijven en een nerf krijgen."""
    if d.area < .03 or d.buffer(-.04).is_empty: return
    q = d.exterior; g.zet(mat, 0, round(-voor+i%240*2e-5, 5), round(-achter, 2), [round(v, 2) for x, y in list(q.coords)[:-1] for v in (x, g.H-y)])


def deel_150(p):
    """Een omtrek in stukken zonder gaten; is de langste zijde niet de richting van het hout, dan in twee stukken, zodat de nerf naar het geheel wordt gericht."""
    if p.interiors or len(p.exterior.coords) > 60: return stukken_(p)
    c = list(p.exterior.coords); a, b = max(zip(c, c[1:]), key=lambda e: math.dist(*e)); x0, y0, x1, y1 = p.bounds; staat = y1-y0 > x1-x0; L = math.dist(a, b) or 1
    if len(c) < 6 or abs((b[1]-a[1] if staat else b[0]-a[0])/L) > .97: return [p]
    m = round((y0+y1)/2+.37, 2) if staat else round((x0+x1)/2+.37, 2); D = [d for k in ((box(x0-1, y0-1, x1+1, m), box(x0-1, m, x1+1, y1+1)) if staat else (box(x0-1, y0-1, m, y1+1), box(m, y0-1, x1+1, y1+1))) for d in delen(p.intersection(k)) if d.area > .01]; return D


def sluit_150(D):
    """De stukken van een plank met elkaars hoekpunten op de zijden, zodat hun naden precies samenvallen en verdwijnen."""
    R = [[(round(x, 2), round(y, 2)) for x, y in list(d.exterior.coords)[:-1]] for d in D]; punt = sorted({p for r in R for p in r}); boom = STRtree([Point(p) for p in punt]); een = {}; uit = []
    for i, p in enumerate(punt): een.setdefault(p, p); [een.setdefault(punt[j], een[p]) for j in boom.query(Point(p).buffer(.035)) if j > i]
    R = [[een[p] for p in r] for r in R]; punt = sorted({p for r in R for p in r}); boom = STRtree([Point(p) for p in punt])
    for d, r in zip(D, R):
        q = []
        for a, b in zip(r, r[1:]+r[:1]):
            L = math.dist(a, b); q.append(a)
            if L < .02: q.pop(); continue
            q += [p for s, p in sorted((((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/L, p) for p in (punt[i] for i in boom.query(LineString([a, b]).buffer(.03))) if p not in (a, b) and abs((p[0]-a[0])*(b[1]-a[1])-(p[1]-a[1])*(b[0]-a[0])) < .012*L) if .01 < s < L-.01]
        uit.append(Polygon(q) if len(q) > 2 else d)
    return uit


def hout_150(g, v, achter, voor, mat=HOUT, knip=None, klein=.4, heel=0):
    """Een plank of zaagstuk met de omtrek `v` (gaten mogen), van diepte `achter` tot `voor`: een stuk hout met een nerf. Met heel=1 volgt de nerf de langste zijde, voor schuine planken."""
    v = g.vorm(v); v = v if knip is None else v.intersection(g.vorm(knip))
    for p in delen(v):
        if p.area < klein: continue
        D = [p] if heel else sluit_150(deel_150(p)); doe = lambda: [plak_150(g, d, achter, voor, mat, i) for i, d in enumerate(D)]
        glad(g, doe) if len(D) > 1 else doe()


def fase_150(g, v, b, h, achter, voor, mat=HOUT, knip=None):
    """Een zaagstuk met rondom een schuine kant, `b` breed en `h` diep."""
    for p in delen(g.vorm(v)):
        knip_rand(g, p, [(0, -h), (b, 0)], voor, None if knip is None else g.vorm(knip), mat, -achter-.02); hout_150(g, p.buffer(-b+.03, join_style=2), achter, voor, mat, knip)


def lat_150(g, a0, a1, l0, l1, achter, voor, b=0., los=None, h=None, kanten='lr', lig=0, mat=HOUT):
    """Een recht stuk hout, `a` dwars en `l` in de lengte (staand, of met lig=1 liggend). De schuine kanten, `b` breed en `h` diep, lopen over de stukken `los` en lopen aan de einden daarvan schuin uit."""
    if not b: return hout_150(g, box(a0, l0, a1, l1) if not lig else box(l0, a0, l1, a1), achter, voor, mat)
    h = h or b; los = [(l0-99, l1+99)] if los is None else los; H = g.H; P = lambda a, l: (l, a) if lig else (a, l); L, R = 'l' in kanten, 'r' in kanten; i0, i1 = a0+b*L, a1-b*R; ls = sorted({l0, l1, *(min(max(v+e, l0), l1) for p, q in los for d in (min(b, (min(q, l1)-max(p, l0))/2),) for v, e in ((p, 0), (p, d), (q, 0), (q, -d)))})
    k = lambda pts, *s: g.zet(mat, 0, *s[:2], [round(v, 2) for x, y in (pts if Polygon([(x, -y) for x, y in pts]).exterior.is_ccw else pts[::-1]) for v in (x, H-y)], *s[2:])

    def helling(p0, as_, r, b=b):
        """De voorkant zakt vanaf de lijn `as_` = p0 naar de kant r."""
        x = as_ == (1 if lig else 0); s = r*h/b if x else -r*h/b; return s, 0, 0 if x else 1, (p0 if x else H-p0)

    def schuin(pts, dwars, p0, r, b=b):
        s, _, w, c = helling(p0, 0 if dwars else 1, r, b); k(pts, round(-voor-s*c, 3), round(-achter, 2), round(s, 4), 0, w)

    def doe():
        k([P(i0, l) for l in ls]+[P(i1, l) for l in ls[::-1]], round(-voor, 2), round(-achter, 2))
        for aan, buiten, binnen, r in ((L, a0, i0, -1), (R, a1, i1, 1)):
            if not aan: continue
            vol = l0; e = -.02*r
            for p, q in sorted(los):
                if p > vol+.05: k([P(buiten, vol), P(binnen, vol), P(binnen, p), P(buiten, p)], round(-voor, 2), round(-achter, 2))
                m0, m1 = max(p, l0), min(q, l1); u = min(b, (m1-m0)/2); t0, t1 = (u if p >= l0 else 0), (u if q <= l1 else 0); bi = binnen-e*-1
                schuin([P(buiten, m0+t0), P(bi, m0), P(bi, m1), P(buiten, m1-t1)], 1, binnen, r)
                if t0: schuin([P(buiten, m0), P(bi, m0), P(buiten, m0+t0)], 0, m0, 1, t0)
                if t1: schuin([P(buiten, m1-t1), P(bi, m1), P(buiten, m1)], 0, m1, -1, t1)
                vol = q
            if vol < l1-.05: k([P(buiten, vol), P(binnen, vol), P(binnen, l1), P(buiten, l1)], round(-voor, 2), round(-achter, 2))
    glad(g, doe)


def schuin_150(g, p, q, b, achter, voor, afs=0., los=None, h=None, uit=0., knip=None):
    """Een lat van p naar q, `b` breed en aan beide einden `uit` langer; met `knip` afgezaagd op de rand van een vak."""
    L = math.dist(p, q); u = ((q[0]-p[0])/L, (q[1]-p[1])/L); a, e = (p[0]-u[0]*uit, p[1]-u[1]*uit), (q[0]+u[0]*uit, q[1]+u[1]*uit)
    if not afs: return hout_150(g, LineString([a, e]).buffer(b/2, cap_style=2), achter, voor, knip=knip, heel=1)
    cx, cy = (a[0]+e[0])/2, (a[1]+e[1])/2; w = L/2+uit; rondom(g, cx, cy, 90+math.degrees(math.atan2(u[1], u[0])), lambda: lat_150(g, cx-b/2, cx+b/2, cy-w, cy+w, achter, voor, afs, None if los is None else [(cy-w+s, cy-w+t) for s, t in los], h))


def staand_150(g, P, y0, y1, mat=HOUT):
    """Een staand stuk met de doorsnede P = [(x, uit), ...] of dezelfde omtrek als tekst."""
    for d in delen(Polygon([(x, -u) for x, u in (pad(P) if isinstance(P, str) else P)]).buffer(0)): g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), fijn_150(d))


def liggend_150(g, P, x0, x1, mat=HOUT):
    """Een liggend stuk met de doorsnede P = [(uit, y), ...] of dezelfde omtrek als tekst."""
    for d in delen(Polygon([(-u, g.H-y) for u, y in (pad(P) if isinstance(P, str) else P)]).buffer(0)): g.zet(mat, 1, round(x0, 2), round(x1, 2), fijn_150(d))


def half_150(c, tekst, sluit=1):
    """Een vorm die spiegelt om x = c: de rechterhelft als tekst, met x gemeten vanaf het midden."""
    p = pad(tekst); return Polygon([(c+x, y) for x, y in p]+[(c-x, y) for x, y in p[::-1]]).buffer(0)


def gat_150(x, y, r): return Point(x, y).buffer(r, 6 if r < 3 else 9)


def lijn_150(p, b=1.1): return LineString(pad(p) if isinstance(p, str) else p).buffer(b/2, quad_segs=3)


def nagel_150(g, x, y, r, u): g.knop(x, y, r, f'k{r*.6}+{r*.35} r{r*.4}', u, STAAL, 1)


def dek_150(g, x, y0, y1, b, u, h, afs=0., punt=(0, 0)):
    """Een deklat over de naad: `b` breed en `h` hoog op het vlak u, met schuine kanten en zo nodig puntige einden (boven, onder)."""
    if not any(punt):
        if afs: return staand_150(g, [(x-b/2, u-.2), (x-b/2, u+h-afs), (x-b/2+afs, u+h), (x+b/2-afs, u+h), (x+b/2, u+h-afs), (x+b/2, u-.2)], y0, y1)
        return staand_150(g, [(x-b/2, u-.2), (x-b/2, u+h), (x+b/2, u+h), (x+b/2, u-.2)], y0, y1)
    p, q = punt; fase_150(g, [(x-b/2, y0+p), *([(x, y0)] if p else []), (x+b/2, y0+p), (x+b/2, y1-q), *([(x, y1)] if q else []), (x-b/2, y1-q)], afs, afs, u-.2, u+h)


def planken_150(g, X, y0, y1, achter, voor, afs=0., van=None, tot=None, h=None, naad=.3):
    """Staande planken tussen de naden X; de schuine kanten langs de naden lopen van `van` tot `tot`."""
    for i, (a, e) in enumerate(zip(X, X[1:])): lat_150(g, a+naad/2, e-naad/2, y0, y1, achter, voor, afs, None if van is None and tot is None else [(y0-99 if van is None else van, y1+99 if tot is None else tot)], h, ('l' if i else '')+('r' if i < len(X)-2 else ''))


def lijst_150(g, x0, x1, P, achter=0.): liggend_150(g, [(achter, P[0][1]), *P, (achter, P[-1][1])], x0, x1)


def groefplank_150(g, v, lijnen, achter, voor, d=1.6, knip=None):
    """Een plank met ingesneden lijnen: de lijnen liggen `d` diep in de voorkant."""
    v = g.vorm(v); v = v if knip is None else v.intersection(g.vorm(knip)); lijn_ = unary_union(lijnen).intersection(v)
    D = [(d, a, e) for w, a, e in ((v, achter, voor-d), (v.difference(lijn_), voor-d, voor)) for d in sluit_150([d for p in delen(w) if p.area > .4 for d in stukken_(p)])]; glad(g, lambda: [plak_150(g, w, a, e, HOUT, i) for i, (w, a, e) in enumerate(D)])


# ---- De bovenste rij: beschotten in twee delen, banden en deklatten ----
def fig_1(g):
    X = [118.6+42.6*i for i in range(6)]; planken_150(g, X, 224, 362, -7, 0, 2.7, 256)
    for i in range(5):
        c = X[i]+21.3; hout_150(g, half_150(c, '21.15,163 21.15,230.4 15.6,236 15.6,250.4 8.4,250.4 0,259.2').difference(gat_150(c, 236, 2.7)), 0, 6)


def fig_2(g):
    X = [368.6, *(390.5+42.4*i for i in range(4)), 539.6]; planken_150(g, X, 165.4, 362, -7, 0)
    for c in X[1:-1]: [dek_150(g, c, a, e, 7, 0, 3.4, 1.2) for a, e in ((165.4, 240), (268, 362))]
    v = box(X[0], 230, X[-1], 262); boog = [half_150(c, '0,223.4 A0,238.4,14.6,235,+ 14.6,240') for c in (X[1]+42.4*i for i in range(4))]; tand = [Polygon([(c-6.4, 239), (c, 231.6), (c+6.4, 239), (c+6.4, 243), (c-6.4, 243)]) for c in (X[1]+42.4*(i+.5) for i in range(-1, 4))]
    hout_150(g, unary_union([box(X[0], 238.6, X[-1], 256), *boog, *tand]), 3.6, 6, knip=box(X[0], 200, X[-1], 300)); golf = [half_150(X[1]+42.4*(i+.5), '0,270 0,276.4 2.6,279 B5,276.6,7,276.4,8.6,276.4 B12,276.4,13,279.6,15.4,279.6 B17.4,279.6,18,277,18.6,275.4 21.3,275.4 21.3,270') for i in range(-1, 4)]
    hout_150(g, unary_union([box(X[0], 258, X[-1], 271), *golf]), 3.6, 6, knip=box(X[0], 200, X[-1], 300)); liggend_150(g, '3.4,247 8,247 8,248.6 V10.5,251.5 10.5,262 3.4,262', X[0], X[-1])
    for c in X[1:-1]: nagel_150(g, c, 238.4, 2.2, 6)


def fig_3(g):
    planken_150(g, [609.6, 613, 655.2, 697.4, 703], 165.6, 362, -7, 0); [dek_150(g, c, 165.6, 362, 7, 0, 3.2, .9) for c in (613, 655.2, 697.6)]
    lat_150(g, 234.4, 241, 609.6, 703, 3.2, 6.2, .9, lig=1); [lat_150(g, 276.4, 282.6, a, b, 0, 3, .9, lig=1) for a, b in ((616.5, 651.7), (658.7, 694.1))]


def fig_4(g):
    planken_150(g, [737, 741, 783, 825.4, 830], 165.6, 362, -7, 0); [dek_150(g, c, 165.6, 362, 6.4, 0, 3.6, 1.1) for c in (741, 783, 825.4)]
    for a, b in ((744.2, 779.8), (786.2, 822.2)):
        v = box(a, 200, b, 320); c, m = (a+b)/2, 258.6; k = 1.07; s = (b-a)/2+6; schuin_150(g, (c-s, m-k*s), (c+s, m+k*s), 5.6, 0, 3, knip=v)
        for e in (-1, 1): schuin_150(g, (c+e*3.05, m-e*k*2.4), (c+e*s, m-e*k*s), 5.6, 0, 3, knip=v)


def fig_5(g):
    v = box(854, 100, 1037, 400); X = [828, 880, 932, 984, 1036, 1088]
    for c in (854, 906, 958, 1010): hout_150(g, (c+.15, 248, min(c+51.85, 1037), 361), -7, 0)
    [dek_150(g, c, 294.4, 361, 8.6, 0, 3, 1.8, (3.4, 0)) for c in (906, 958, 1010)]
    for a in X[:-1]:
        c = a+26; hout_150(g, half_150(c, '25.8,163.8 25.8,257 19.8,267.6 25.8,278 25.8,278.6 13,278.6 0,292').difference(gat_150(c, 267.4, 4.8)), 0, 6, knip=v)
    [dek_150(g, c, 163.8, 238, 8.6, 6, 3, 1.8, (0, 3.8)) for c in X[1:4]]; knip = (1036-4.3, 163.8, 1037, 238); fase_150(g, [(1031.7, 163.8), (1037, 163.8), (1037, 238), (1036, 238), (1031.7, 234.2)], 1.6, 1.6, 5.8, 9)


def fig_6(g):
    v = box(120, 400, 280.6, 700); X = [121.4, 173.4, 225.8, 278.2]; L = [95, 147.4, 199.6, 252, 304]
    for a, b in zip(L, L[1:]):
        c = (a+b)/2; kruis = [*(gat_150(c+x, 512.6+y, 2.6) for x, y in ((-10.8, 0), (10.8, 0), (0, -11.4), (0, 10.4))), lijn_150([(c-10, 512.6), (c+10, 512.6)], 1.4), lijn_150([(c, 502), (c, 522)], 1.4)]; groefplank_150(g, box(a+.15, 446, b-.15, 621.6), kruis, -7, 0, 2.4, v)
    [dek_150(g, c, 512.5, 621.6, 8.4, 0, 3, 1.4) for c in L[1:-1]]
    for i, c in enumerate(L[1:-1]):
        a, b = X[i], X[i+1]; w = (b-a)/2-.15; tak = [half_150(c, '0,456 1,465 6,473 1.6,474.6 0,474.6'), box(c-.8, 473, c+.8, 486), half_150(c, '0,487.4 8,488.2 9,489.6 6,491.4 3,497 0,500')]
        for s in (-1, 1): tak += [gat_150(c+s*10.6, 477.6, 2.3), lijn_150([(c+s*x, y) for x, y in vloei([(10.6, 477.6), (7, 479), (3.6, 483), (2.6, 486)], 4)], 1.3)]
        hout_150(g, half_150(c, f'{w},436 {w},489.4 B{w-10},489.4,{w-22},497,{w-22.4},512.4 0,512.4').difference(unary_union(tak)), 0, 5, knip=v)
    hout_150(g, (120, 436, 121.25, 489.4), 0, 5); hout_150(g, (278.35, 436, 280.6, 489.4), 0, 5)
    [dek_150(g, c, 436, 485.6, 9.4, 5, 3, 1.4) for c in X[1:3]]; staand_150(g, [(120, 5), (120, 8), (124.6, 8), (126, 6.6), (126, 5)], 436, 485.6); staand_150(g, [(273.6, 5), (273.6, 6.6), (275, 8), (280.6, 8), (280.6, 5)], 436, 485.6)


ZOOM_7 = '17.05,436 17.05,564.6 A17.25,568.6,13.2,568.6,- A17.25,568.6,17.05,572.6,- 17.05,574 12.6,580.4 9.6,580.8 10.6,584.6 5.8,589.4 5,591.8 7.2,594.2 3.4,602.6 0,602.6'


def fig_7(g):
    v = box(299.6, 400, 471, 700); X = [301.6+34.4*i for i in range(6)]
    for i in range(6): c = 284.4+34.4*i; hout_150(g, (c+.15, 562, c+34.25, 621.6), -7, 0, knip=v)
    [dek_150(g, 318.8+34.4*i, 602.8, 621.6, 8, 0, 3, 1.2) for i in range(5)]
    for i in range(5):
        c = 318.8+34.4*i; hout_150(g, half_150(c, ZOOM_7).difference(gat_150(c, 571.6, 2.9).union(Polygon([(c-4.6, 571.4), (c, 567.8), (c+4.6, 571.4), (c, 575.6)]))), 0, 5, knip=v)
    hout_150(g, (299.6, 436, 301.4, 564), 0, 5); [dek_150(g, c, 436, 556.6, 8, 5, 3, 1.4, (0, 4)) for c in X[1:-1]]; fase_150(g, [(299.6, 436), (305.6, 436), (305.6, 552), (301.6, 556.6), (299.6, 556.6)], 1.2, 1.2, 4.8, 8)


def fig_8(g):
    x0, x1 = 471.2, 571.4; v = box(x0, 400, x1, 700); X = [471.2, 504.5, 537.8, 571.1]
    for i in range(4): c = 454.6+33.3*i; hout_150(g, (c+.15, 552, c+33.15, 621.6), -7, 0, knip=v)
    for i in range(3):
        c = 487.9+33.3*i; gaten = [gat_150(c, 555, 2.6), half_150(c, '0,562 3,561.4 6.6,561 B4.4,566,3.4,571,2.4,576 0,576.8')]
        hout_150(g, half_150(c, '16.45,436 16.45,551 A16.65,555,12.5,555,- A16.65,555,16.45,559.4,- 16.45,560 B13,563.6,11.4,570,10,574 7,577 9.4,579.6 11,586 13.4,592 5.4,592 0,600.8').difference(unary_union(gaten)), 0, 5, knip=v)
    [dek_150(g, c, 436, 499, 6, 5, 3, 1.1) for c in X[1:-1]]; staand_150(g, [(x0, 5), (x0, 8), (473.4, 8), (474.4, 7), (474.4, 5)], 436, 499); staand_150(g, [(568, 5), (568, 7), (569, 8), (x1, 8), (x1, 5)], 436, 499)
    liggend_150(g, '4.8,496.8 7.4,496.8 S11.4,500.4 11.4,507.6 V9,510 4.8,510', x0, x1); neus = [Polygon([(c-3, 521), (c+3, 521), (c, 525.4)]) for c in (479.5+16.65*i for i in range(6))]; r = [gat_150(479.5+8.325*i, 516.6, 2 if i % 2 else 1.5) for i in range(11)]
    hout_150(g, unary_union([box(x0, 508, x1, 522.4), *neus]).difference(unary_union(r)), 5, 8.6, knip=v)


def fig_9(g):
    x0, x1 = 581.4, 780.4; v = box(x0, 400, x1, 700); X = [580, *(613.4+33.45*i for i in range(6))]
    for a in X: hout_150(g, (a+.15, 500, a+33.3, 621.6), -16, -9, knip=v)
    [dek_150(g, c, 510, 621.6, 6.4, -9, 3, 1.1) for c in X[1:-1]]
    for a in X: c = a+16.7; hout_150(g, (a+.15, 436, a+33.3, 519), 0, 5, knip=v); fase_150(g, half_150(c, '15.9,515 15.9,541.6 8.2,549.8 15.9,557 15.9,571 8.2,579 15.4,586 0,601.8'), 1.7, 1.5, 0, 5, knip=box(x0, 519, x1, 700))
    [dek_150(g, c, 436, 499, 6.4, 5, 3, 1.1) for c in X[1:-1]]
    liggend_150(g, '4.8,496 7,496 8.6,497.6 8.6,499.4 11.6,500.4 11.6,505.4 H9,510.4 4.8,510.4', x0, x1); n = 18; s = 11.16; p = [(x0, 509)]+[(619.2+s*i+d, y) for i in range(-4, 15) for d, y in ((0, 519.4), (s/2, 525.4))]+[(x1, 509)]
    hout_150(g, Polygon([(x0-9, 509), *p[1:-1], (x1+9, 509)]).buffer(0), 5, 7.6, knip=v)


def fig_10(g):
    x0, x1 = 846, 1050; v = box(x0, 400, x1, 700); X = [846.4+33.6*i for i in range(7)]
    for i in range(7): c = 829.6+33.6*i; hout_150(g, (c+.15, 520, c+33.45, 621.6), -7, 0, knip=v)
    [dek_150(g, 863.2+33.6*i, 597, 621.6, 8, 0, 3, 1.4) for i in range(6)]
    for i in range(6):
        c = 863.2+33.6*i; sier = [gat_150(c, 564.8, 1.5), lijn_150([(c, 565), (c, 576.6)], 1), gat_150(c, 592.4, 1.8)]
        for s in (-1, 1):
            F = lambda *p: lijn_150(vloei([(c+s*x, y) for x, y in p], 4), 1); rol = [(c+s*(5+r*math.cos(t)), 581.2+r*math.sin(t)) for k in range(25) for t, r in [(math.radians(200-k*22), 3.9-2.9*k/24)]]
            sier += [gat_150(c+s*4.8, 569.6, 1.4), F((4.8, 569.6), (2.6, 571.4), (1.4, 576)), gat_150(c+s*5.4, 575, 1.3), F((5.4, 575), (3, 576), (1.2, 577.4)), LineString(rol).buffer(.45, quad_segs=2)]
        hout_150(g, half_150(c, '16.65,436 16.65,526 A16.8,528.2,14.7,528.2,- A16.8,528.2,16.65,530.4,- 16.65,536 B12,535.6,10.4,538.4,11.4,541.6 B12.4,545,15.6,549,16.2,553.4 A16.8,561,9.9,561,- A16.8,561,16,567.8,- B14,570,12.6,577,11.6,582.6 B11,586,9,587.4,4.2,586.8 B3.4,588.6,5.2,589.4,5,592 0,600.6').difference(unary_union(sier)), 0, 5, knip=v)
    [dek_150(g, c, 436, 476, 6.4, 5, 3, 1.1) for c in X[1:-1]]
    liggend_150(g, '4.8,472 7.4,472 7.4,473.4 V12,476.6 12,479 H8.6,484 4.8,484', x0, x1); s = 13.36; bogen = [half_150(861+s*(i+.5), '0,486 B2.8,486,4.4,489,4.6,494 4.6,499 0,499') for i in range(-2, 15)]
    hout_150(g, box(x0, 482, x1, 493.2).difference(unary_union(bogen)), 5, 7.8, knip=v)


# ---- Rabatdelen, vakken met planken en jaloezieen ----
def fig_11(g):
    Y = [709, 738.6, 771.6, 805, 841]; O = [(0, 677), (14, 678.6), (23, 682), (26, 685.6), (24, 689.6), (18, 690.4), [(17.4, 691), (15, 693.4), (14.4, 697), (15.4, 700)], (18, 701.6), (18.6, 703.6), (17.4, 706), (14.2, 707.6), (13.4, 709)]
    d = 58; S_ = lambda v, a=0, diep=d, mat=HOUT: g.vlak(v, -a, diep, mat)
    # de doorsnede: links binnen, rechts buiten
    S_([(117, 671.6), (136, 662.4), (159, 667.2), (160, 677), (117, 677)]); S_((117.3, 677.3, 149.7, 714)); S_((117.3, 800, 149.7, 841.4)); S_(Polygon([(150, 709), (150, 677.2), *[(150+u, y) for u, y in omtreklijn(O)]]).buffer(0))
    for i, (a, b) in enumerate(zip(Y, Y[1:])): u = lambda t: 160-t; S_([(150, a+3.4), (154.6, a+3.4), (154.6, a), *([(u(2.8), a), (u(0), a+2.4)] if i else [(u(0), a)]), (u(0), b-2.4), (u(2.8), b), (155, b), (155, b+3), (150, b+3)] if i < 3 else [(150, a+3.4), (154.6, a+3.4), (154.6, a), (u(2.8), a), (u(0), a+2.4), (u(0), b-2.4), (u(2.8), b), (150, b)])
    for i in range(3): hout_150(g, (110.6, 671, 116.8, 808), -19.4*(i+1)+.3, -19.4*i)
    hout_150(g, [(102.6, 804.4), (104, 803), (107, 801), (110.2, 800.4), (110.2, 843.6), (102.6, 843.6)], -d, 0); S_((110.6, 835.4, 116.8, 843.6)); hout_150(g, (72, 844, 116.6, 851.4), -28.8, 0); hout_150(g, (72, 844, 116.6, 851.4), -d, -29.2); hout_150(g, (72, 851.8, 115.6, 871.6), -30, -8)
    lat_150(g, 125, 160, 640, 668, -44, -10); g.vlak([(115.6, 842), (160.6, 842), (166, 845.4), (166, 892), (115.6, 892)], 0, d, N); g.vlak((110.6, 892.4, 170, 924), 0, d, N)
    # het aanzicht: de hoek van de wand
    x0, x1 = 203, 335; W = [(x0, -46), (x0, 0), (x1, 0)]; g.vlak((x0+10, 700, x1, 841), -10.2, 44, HOUT); h = Gevel(Bouw(), g.H); h.b.X = 9e3
    lijst_51(h, W, [(0, 676.8), *O[1:]], 10, vol=0)
    for i, (a, b) in enumerate(zip(Y, Y[1:])): lijst_51(h, W, [*([(-2.8, a), (0, a+2.4)] if i else [(0, a)]), (0, b-2.4), (-2.8, b-.1)], 10, vol=0)
    verf(h.b.d, HOUT); g.b.d += h.b.d; hout_150(g, (x0-.4, 676.8, x1, 690), -30, -9.8); lat_150(g, x0, 237.4, 646, 676.8, -44, -2, 3, [(600, 664)])
    lijst_51(g, [(197.4, -46), (197.4, 5.6), (x1, 5.6)], [(-5.6, 841), (0, 844.6), (0, 881)], 10, vol=0); g.vlak((x0, 842, x1, 881), -3, 46, N); g.vlak((184, 881.2, 341, 884), 8, 50, N)


def raam_150(g, L): [lat_150(g, *v) for v in L]


def fig_12(g):
    planken_150(g, [385.6, 405, 431, 456.4, 482, 510], 704, 862, -13, -8, 2.5)
    lat_150(g, 509.4, 537, 677, 882, -16, 0, 4.4, [(714, 862)], kanten='l'); lat_150(g, 677, 707, 385.6, 509, -16, 0, 5.4, [(300, 500)], kanten='r', lig=1); lat_150(g, 859, 882, 385.6, 509, -16, 0, 5.4, [(300, 500)], kanten='l', lig=1)


def fig_13(g):
    v = box(640, 702, 780, 865); s = 17.35; k = math.sqrt(.5)
    for i in range(-5, 5):
        c = (713+s*2*i, 784) ; w = 12.25; p = (c[0]-130, c[1]-130); q = (c[0]+130, c[1]+130); strook = LineString([p, q]).buffer(w-.15, cap_style=2).intersection(v)
        if strook.is_empty or strook.area < 9: continue
        n = LineString([p, q]).buffer(w-2.6, cap_style=2).intersection(v)
        hout_150(g, n, -14, -8, heel=1)
        for e in (-1, 1):
            r = [(x+e*(w-.15)*k, y-e*(w-.15)*k) for x, y in (p, q)]; r2 = [(x+e*(w-2.62)*k, y-e*(w-2.62)*k) for x, y in (p, q)]; schuinkant_150(g, Polygon([*r, *r2[::-1]]).buffer(0).intersection(v), r2[0], (e*k, -e*k), -14, -8)
    lat_150(g, 613, 640, 677, 882, -16, 0, 5.6, [(700, 866)], kanten='r'); lat_150(g, 677, 709, 640.3, 780, -16, 0, 6, [(647, 990)], kanten='r', lig=1); lat_150(g, 858, 882, 640.3, 780, -16, 0, 5.4, [(647, 990)], kanten='l', lig=1)


def schuinkant_150(g, v, p, n, achter, voor, k=1., mat=HOUT):
    """Een schuine kant in willekeurige richting: de voorkant zakt vanaf punt p in de richting n, k per mm. Alleen voor vormen zonder gaten."""
    a = math.atan2(n[1], n[0]); c, s = math.cos(a), math.sin(a); z = g.H-p[1]
    for d in delen(v):
        if d.area < .2: continue
        q = [((x-p[0])*c+(y-p[1])*s, -(-(x-p[0])*s+(y-p[1])*c)) for x, y in list(d.exterior.coords)[:-1]]; q = q if Polygon(q).exterior.is_ccw else q[::-1]
        g.b.d.append({'g': [[mat, 0, round(-voor, 2), round(-achter, 2), [round(w, 2) for t in q for w in t], round(k, 4), 0, 0]], 'm': [round(w, 5) for w in (c, 0, s, p[0], 0, 1, 0, 0, -s, 0, c, z)]})


def fig_14(g):
    Y = [702+17.75*i for i in range(11)]; lat = lambda i: [(-29, Y[i]-.6), (-22, Y[i]-.6), (-14, Y[i]+19.6), (-21, Y[i]+19.6)]
    for i in range(10): p = [(u, min(y, 882)) for u, y in lat(i)]; liggend_150(g, p, 853, 966); g.vlak([(1050+u, y) for u, y in p], 0, 90, HOUT)
    lat_150(g, 829, 857, 702.4, 882, -38, 0, 4.8, [(704, 864)], kanten='r'); lat_150(g, 961.6, 989, 702.4, 882, -38, 0, 4.4, [(720, 868)], kanten='r'); lat_150(g, 677, 702.2, 829, 989, -38, 0, 3.4, [(870, 948)], kanten='r', lig=1)
    g.vlak((1012, 677, 1048, 702.8), 0, 60, HOUT); hout_150(g, (1012, 703, 1052, 882), -84, -60)


# ---- Beschotten onder een hellende lijst, en vakken met opengewerkte naden ----
def fig_15(g):
    k = -.333; J = [114.4+43.95*i for i in range(5)]; dak = lambda x: 1033.4+k*(x-110)
    for i, a in enumerate([70.45, *J]):
        c = a+22; dy = k*(c-137); top = dak(c)-14; v = box(105.6 if not i else 0, 900, 298 if i == 5 else 999, 1200); zie = v.intersection(Polygon([(0, dak(0)-14), (400, dak(400)-14), (400, 1200), (0, 1200)]))
        rand = f'21.8,{top-30:.1f} 21.8,1118 14.6,1124 21.4,1136.8 10.4,1136.8 0,1147.6'; plank = half_150(c, rand)
        van = {-1: 1058+dy, 1: 1043.5+dy}
        for s in (-1, 1): plank = plank.difference(Polygon([(c+s*18.4, van[s]+3.4), (c+s*22, van[s]-.2), (c+s*22, 1110.6), (c+s*18.4, 1107)]))
        P = lambda x, y: (c+x-137, y+dy); punt = [Polygon([(c+x*math.cos(math.radians(t))-y*math.sin(math.radians(t)), 1122+x*math.sin(math.radians(t))+y*math.cos(math.radians(t))) for x, y in ((-4.6, -7.6), (-2, -9.6), (-.8, -13), (0, -18), (.8, -13), (2, -9.6), (4.6, -7.6), (2.4, -8.5), (0, -8.8), (-2.4, -8.5))]).buffer(0) for t in range(0, 360, 60)]
        L = [Point(c, 1122).buffer(3.9, 8).difference(Point(c, 1122).buffer(1.6, 6)), Point(*P(137.2, 1035.8)).buffer(4.4, 8).difference(Point(*P(137.2, 1035.8)).buffer(2.6, 8)), Polygon([P(*q) for q in ((137, 1045.2), (138.6, 1047.4), (140.8, 1048.2), (138.4, 1052), (137.9, 1070), (136.3, 1070), (135.8, 1052), (133.4, 1048.6), (135.6, 1047.4))])]
        lijn_ = lambda *q: L.append(LineString(vloei([P(*e) for e in q], 5)).buffer(.75, quad_segs=2)); recht_ = lambda *q: L.append(LineString([P(*e) for e in q]).buffer(.7, quad_segs=2))
        lijn_((118.6, 1035.6), (125, 1033.8), (130, 1035.6), (131.4, 1039.6), (129.6, 1043.6), (127.6, 1046.6), (128, 1049.6), (130.4, 1050.6), (132, 1048.8), (131, 1046.9)); lijn_((130.6, 1037), (126, 1035.6), (122.8, 1038.4), (123.4, 1042), (127, 1042.8), (128.4, 1040), (126, 1038.6))
        lijn_((154.6, 1024.6), (148, 1026.4), (144, 1030), (143.4, 1034), (145.8, 1038.6), (146.8, 1042), (145.6, 1045.4), (143, 1045.6), (141.6, 1043), (143.4, 1041.6)); lijn_((144, 1033), (146.4, 1031.2), (150, 1032), (151, 1035.4), (148.6, 1037.8), (146, 1036.6), (147.2, 1034.2))
        L.append(LineString([P(118.6, 1035.6), P(118.6, 1053), P(121.4, 1058), (c-15.2, 1106.4), (c-9, 1106.2)]).buffer(.7, quad_segs=2)); L.append(LineString([P(154.6, 1024.6), P(154.6, 1040), P(152.2, 1045), (c+15.2, 1106.4), (c+9, 1106.2)]).buffer(.7, quad_segs=2)); L += [gat_150(c-9, 1106, 1.2), gat_150(c+9, 1106, 1.2)]
        groefplank_150(g, plank, [*L, *punt], 0, 6, 1.8, zie)
        for s in (-1, 1): schuinkant_150(g, Polygon([(c+s*18.42, van[s]+3.4), (c+s*21.8, van[s]), (c+s*21.8, 1110.4), (c+s*18.42, 1107)]).intersection(zie), (c+s*18.42, 1100), (s, 0), 0, 6, .9)
    gerend(g, 110, -k, lambda: liggend_150(g, '-3,994 15,994 15,997 S11.4,1002.4 10.6,1009.6 9.6,1010 9.6,1018 8.6,1018.6 8.6,1021 6.4,1021.4 6.4,1034 0,1034 0,1019 -3,1019', 105.6, 298.2))


PATROON_16 = ('0,1013 1.6,1020 3.4,1021.6 5.8,1024 3.4,1027 1.8,1029 2,1036 3.6,1049 3.6,1054 1.4,1060 0,1061', '0,1070.6 1.6,1072.4 4.4,1074.6 2.6,1077.6 0,1079.6', '0,1092 3.8,1094 4.2,1098 2.2,1106 1.8,1116 0,1118', '0,1115.6 2,1120 5.4,1124 2.8,1127.4 0,1133.4')


def fig_16(g):
    X = [365.6, 407.4, 449]; x0, x1 = 343, 474
    for a, b in ((352, X[0]), (X[0], X[1]), (X[1], X[2]), (X[2], 468)):
        v = box(a+.15, 944, b-.15, 1160); c = (a+b)/2; mid = a in X and b in X
        gat = [half_150(c, t) for t in PATROON_16]+[lijn_150([(c-8, 969.8), (c+8, 983)], 1.5), lijn_150([(c+8, 969.8), (c-8, 983)], 1.5), *(gat_150(c+s*8, 976.4+t*6.6, 2.8) for s in (-1, 1) for t in (-1, 1))] if mid else []; hout_150(g, v.difference(unary_union(gat)) if gat else v, -8, 0)
    los = [(900, 951), (962, 988.4), (996, 1006), (1013, 1067.4), (1082, 1136.6), (1143.4, 1152)]
    for c in X: lat_150(g, c-4.6, c+4.6, 944, 1157, 0, 5, 2.6, los); [piramide(g, [(c, y-3.6), (c+3.6, y), (c, y+3.6), (c-3.6, y)], 5, 1.4, HOUT) for y in (1009.6, 1071, 1079, 1140)]
    V = [(x0, X[0]-4.6), *((a+4.6, b-4.6) for a, b in zip(X, X[1:])), (X[2]+4.6, x1)]
    for a, b in V:
        for y in (953, 987.6): lat_150(g, y, y+7, a, b, 0, 4.6, 2, [(a-99 if a == x0 else a+1.6, b+99 if b == x1 else b-1.6)], lig=1)
        lat_150(g, 1151.6, 1157, a, b, 0, 4.6, 2, [(a-99 if a == x0 else a+1.6, b+99 if b == x1 else b-1.6)], lig=1, kanten='l')
    liggend_150(g, '-8,1157.2 7,1157.2 7,1163 -8,1163', x0, x1)


def fig_17(g):
    x0, x1 = 509, 642; N_ = [520.6+36.2*i for i in range(4)]; X = [x0, *(538.7+36.2*i for i in range(3)), x1]
    for a, b in zip(X, X[1:]):
        w = box(a, 978, b, 1133)
        for c in X[1:-1]: w = w.difference(unary_union([gat_150(c, 992, 2.7), gat_150(c, 1050.6, 2.7), gat_150(c, 1108.4, 2.7), box(c-.7, 1000, c+.7, 1041), box(c-.7, 1059, c+.7, 1098)]))
        hout_150(g, w.intersection(box(a+.1, 0, b-.1, 2000)), -7, 0)
    [lat_150(g, c-3.6, c+3.6, 982, 1130, 0, 4, 1.4, [(995, 1118)]) for c in N_]
    top = unary_union([box(x0, 968, x1, 981.6), *(Polygon([(c-12, 981), (c+12, 981), (c+5, 992), (c+5, 994), (c-5, 994), (c-5, 992)]) for c in N_)]); hout_150(g, top, .2, 6.4, knip=box(x0, 900, x1, 1200))
    onder = box(x0, 1119, x1, 1141).difference(unary_union([half_150(c, '0,1110 12.4,1110 12.4,1119 B12.4,1126,7,1131,0,1131') for c in X[1:-1]])); hout_150(g, onder, .2, 6.4)
    liggend_150(g, '-7,957 11,957 11,960 S8.6,964.6 8.6,972 H6.6,976.4 -7,976.4', x0, x1); liggend_150(g, '-7,1136 6.6,1136 9,1138.6 9,1153.4 -7,1153.4', x0, x1)


NAAD_18 = ('0,983 1.6,987 5.8,990.4 1.6,994 .7,998 .7,1012 3.6,1014 5.4,1018 4.6,1026 2.4,1042 1,1054 .7,1056 .7,1097 1.4,1099 5.4,1102 1.4,1105.4 .7,1107 .7,1116 1.4,1117.4 5.4,1120.4 1.4,1123.6 0,1127')


def fig_18(g):
    N_ = [695.6+27.9*i for i in range(4)]; x0, x1 = 682, 791; X = [x0, *N_, x1]; gat = unary_union([half_150(c, NAAD_18) for c in N_])
    for a, b in zip(X, X[1:]): hout_150(g, box(a+(.15 if a > x0 else 0), 966, b-(.15 if b < x1 else 0), 1142).difference(gat), -6, 0)
    liggend_150(g, '-10,956 6,956 6,957.6 7.4,958.6 7.4,968 4.6,972.4 -10,972.4', x0, x1); liggend_150(g, '-10,1135 4,1135 7.4,1138.4 7.4,1153 -10,1153', x0, x1); lat_150(g, x0, x1, 956, 1153, -16, -10.2)


def fig_19(g):
    k = .362; J = [837.4+40.7*i for i in range(6)]; dak = lambda x: 951+k*(x-870); x0, x1 = 832, 1041.4; zie = Polygon([(x0, 951), (864, 951), (864, 946), (x1, dak(x1)-6), (x1, 1200), (x0, 1200)])
    for i, a in enumerate([796.7, *J]):
        c = a+20.35; y0 = 967+14.35*(i-1); plank = half_150(c, '20.2,900 20.2,1106 14.2,1112 20.2,1118.4 14.4,1124.6 14.4,1138.6 15.4,1142 7.6,1140 B9.4,1146,3,1150,0,1154.6')
        van = {-1: 966+14.2*(i-1), 1: 966+14.2*i}
        for s in (-1, 1): plank = plank.difference(Polygon([(c+s*17.4, van[s]+3), (c+s*21, van[s]), (c+s*21, 1098), (c+s*17.4, 1094)]))
        L = [Point(c, 1111.4).buffer(3.4, 8).difference(Point(c, 1111.4).buffer(1.8, 6)), half_150(c, '0,1086 1.4,1094 4.6,1105 1.6,1103.4 0,1103').difference(half_150(c, '0,1097 1.2,1102 0,1102.2')), half_150(c, '0,1120 2.4,1120 6.4,1117.6 5,1120.6 1.6,1127 0,1137').difference(half_150(c, '0,1121.4 2.2,1121.6 0,1126.6')), gat_150(c, 1077, 2.2)]
        if y0+37 < 1077 and i: L += [Point(c+.4, y0).buffer(3.6, 8).difference(Point(c+.4, y0).buffer(1.7, 6)), Polygon([(c-4.8, y0+5.4), (c, y0+7.4), (c+6.4, y0+8.8), (c+2, y0+13), (c+.4, y0+26), (c-.8, y0+26), (c-2, y0+14)]).difference(Polygon([(c-1, y0+9.6), (c+3, y0+10.6), (c+.4, y0+14)])), gat_150(c+.2, y0+37, 2.3)]
        groefplank_150(g, plank, L, 0, 6, 1.8, zie)
        for s in (-1, 1): schuinkant_150(g, Polygon([(c+s*17.42, van[s]+3), (c+s*20.2, van[s]+.7), (c+s*20.2, 1097.1), (c+s*17.42, 1094)]).intersection(zie), (c+s*17.42, 1100), (s, 0), 0, 6, 1.1)
    gerend(g, 870, -k, lambda: liggend_150(g, '-3,920 18,920 18,922.6 S14.4,929 14.4,933 12.4,933.4 12.4,940 H9.4,944.6 9.4,950 7,951.4 0,951.4 0,936 -3,936', 864, 1046))


def fig_20(g):
    x0, x1 = 110, 287.4; v = box(x0, 1200, x1, 1400)
    for i in range(4):
        c = 132.2+44.35*i; hout_150(g, half_150(c, '22.05,1226 22.05,1282.6 B20.6,1283.4,19.4,1286,18.6,1288.6 B21.6,1291,21.4,1295,18,1297.6 B14,1300.6,8.6,1301.6,7.6,1306 B12,1304.4,15.6,1308,15.4,1312 B15.2,1315.6,12.6,1317.6,10.4,1317.2 9.6,1320.4 B5.6,1320.4,4.4,1324,1.8,1327.6 0,1327.8').difference(half_150(c, '0,1292 B3,1292,3.8,1295,2.6,1298 0,1308.6').union(gat_150(c, 1316.6, 2))), 0, 6, knip=v); nagel_150(g, c, 1267.6, 2.2, 11)
    liggend_150(g, '5.8,1258.6 8,1258.6 11,1262.4 11,1271.6 H8.4,1274.6 5.8,1274.6', x0, x1); [lat_150(g, a, b, 1226, 1290, -6, -.2) for a, b in ((x0, 198.7), (198.9, x1))]


def fig_21(g):
    v = box(352, 1200, 545, 1400)
    for i in range(4):
        c = 382.3+44.5*i; kruis = [gat_150(c, 1293, 2.4), gat_150(c-9.4, 1301.4, 2.6), gat_150(c+9.4, 1301.4, 2.6), lijn_150([(c-9, 1301.4), (c+9, 1301.4)], 1.4), lijn_150([(c, 1293), (c, 1309)], 1.4), half_150(c, '0,1307.6 1.6,1309.6 3.6,1311 1.6,1312.6 0,1315.4'), gat_150(c, 1323.8, 2.4)]
        P = half_150(c, '22.1,1226 21.4,1230 18,1247.4 21.8,1252.2 A22.25,1257,17.7,1257,- A22.25,1257,21.8,1261.8,- 22.1,1262 22.1,1270.6 A22.25,1276,16.8,1276,- A22.25,1276,22.1,1281.6,- 22.1,1283.6 B18.4,1283.8,17.4,1288.4,12.6,1287.8 B19,1291,21.6,1298,20.4,1304 B19.6,1309,17,1313,14.6,1316.8 19,1322.4 0,1341.8'); bies = P.buffer(-1.5).difference(P.buffer(-2.8)).intersection(box(0, 1268, 2000, 1400))
        groefplank_150(g, P.difference(unary_union(kruis)), [bies], 0, 6, 1.6)


def fig_22(g):
    N_ = [611.9+37.3*i for i in range(5)]
    for i in range(-1, 5):
        c = 630.5+37.3*i; v = box(595, 1200, 779, 1400); P = half_150(c, '18.5,1226 18.5,1298.2 A18.65,1303.8,13.1,1303.8,- A18.65,1303.8,18.5,1309.4,- 18.5,1315.4 B15,1315.4,12,1314.6,9.6,1313.4 B9.8,1320,13,1327,18.5,1331.2 18.5,1334.2 B14,1335.6,11.6,1333,9,1334.4 0,1343.6')
        bies = P.buffer(-1.2).difference(P.buffer(-2.3)).intersection(box(0, 1295, 2000, 1400)); L = [bies, gat_150(c, 1322.6, 2.6), lijn_150([(c-5.6, 1301), (c+5.6, 1301)], 1.3), lijn_150([(c, 1298.6), (c, 1303.6)], 1.3)]
        for s in (-1, 1): w = Polygon([(c+s*16.4, 1226), (c+s*19, 1226), (c+s*19, 1297), (c+s*14.8, 1297)]); P = P.difference(w)
        groefplank_150(g, P, L, 0, 6, 1.6, v)
        for s in (-1, 1): hout_150(g, Polygon([(c+s*16.3, 1226), (c+s*18.5, 1226), (c+s*18.5, 1297.4), (c+s*14.7, 1297.4)]), 0, 3, knip=v)


def fig_23(g):
    x0, x1 = 828.4, 1050; v = box(x0, 1200, x1, 1400); X = [828.5+55.3*i for i in range(5)]
    for a, b in zip([800.9, *(856.2+55.3*i for i in range(4))], (856.2+55.3*i for i in range(5))): hout_150(g, (a+.15, 1285, b-.15, 1345), -7, 0, knip=v)
    [dek_150(g, 856.2+55.3*i, 1326, 1345, 8, 0, 3, 1.4) for i in range(4)]
    for i in range(4):
        c = 856.2+55.3*i; L = [Point(c+x, y).buffer(3, 8).difference(Point(c+x, y).buffer(1.7, 6)) for x, y in ((0, 1293.4), (-10.6, 1299), (10.6, 1299))]+[lijn_150([(c-7.6, 1298.6), (c-3, 1295.8)], 1.2), lijn_150([(c+7.6, 1298.6), (c+3, 1295.8)], 1.2), lijn_150([(c-16, 1301.6), (c-8, 1301.6)], 1.2), lijn_150([(c+16, 1301.6), (c+8, 1301.6)], 1.2), half_150(c, '0,1304.6 2.6,1304.6 3.6,1307 0,1313.6').difference(half_150(c, '0,1306.4 1.8,1307.4 0,1310.4'))]
        groefplank_150(g, half_150(c, '27.5,1226 27.5,1293.4 A27.65,1298,23,1298,- A27.65,1298,27.5,1302.6,- B26.4,1307,23.6,1310.4,20,1310.6 B17.4,1310.6,16,1309.4,14.6,1308 B18,1311.6,17.4,1315,14.6,1317 0,1326'), L, 0, 5, 1.6, v)
    [dek_150(g, c, 1226, 1262, 7, 5, 3, 1.1) for c in X[1:-1]]; [staand_150(g, [(a, 5), (a, 8), (b, 8), (b, 5)], 1226, 1262) for a, b in ((x0, x0+3), (x1-3.4, x1))]
    liggend_150(g, '4.8,1257 7.4,1257 7.4,1259.4 11,1262.6 11,1267 H8,1271 4.8,1271', x0, x1); s = 18.43; bol_ = [half_150(837.8+s*i, '9.2,1268 9.2,1275.6 8.2,1277.8 B5,1279.6,2.4,1279.6,0,1281.6') for i in range(-1, 13)]; hout_150(g, unary_union(bol_), 5, 7.8, knip=v); [nagel_150(g, 837.8+s*i, 1274, 1.5, 7.8) for i in range(12)]


# ---- De doorsneden ----
def fig_a(g):
    d = 90; g.vlak((129.3, 1373, 182.6, 1425.6), 0, d, HOUT); [g.vlak(v, 0, d, HOUT) for v in ((117, 1360, 129, 1425.8), (117, 1426.1, 194.8, 1438.4), (195.2, 1426.1, 274.4, 1438.4), (274.8, 1426.1, 353.4, 1438.4), (353.8, 1426.1, 380, 1438.4), (108, 1426.1, 116.7, 1445), (116.9, 1438.7, 129, 1445), (186, 1438.7, 205.6, 1445), (264.6, 1438.7, 284.4, 1445), (343.4, 1438.7, 362.8, 1445))]
    # het aanzicht eronder: de planken met deklatten op de plint
    for a, b in ((108, 195.4), (195.7, 274.8), (275, 352.8), (353.2, 394)): glad(g, lambda: [plak_150(g, box(a, 1464, b, 1511), -12, 0), plak_150(g, box(a+30, 1511, a+31, 1557), -8, -7)])   # de pen in de plint houdt de nerf staand
    [lat_150(g, a, b, 1464, 1514, 0, 6.4, 3.6, None, 3) for a, b in ((108, 127), (186, 205), (264.8, 284), (343.4, 362.6))]
    liggend_150(g, '-12,1511 0.4,1511 5,1516 8,1516 8,1529.4 -12,1529.4', 108, 394); g.vlak((108, 1529.6, 394, 1531), 9, 12, N); liggend_150(g, '-12,1531 10,1531 14,1534 14,1558 -12,1558', 98, 397, N)


def plank_150(g, L, X, diep=100):
    """Planken op hun kop gezien: X zijn de uitersten, L de naden (van boven naar beneden, elk een rij punten) met zo nodig de losse veer."""
    y0, y1 = X[1], X[3]; vak = box(*X); rest = vak
    for n in L:
        links = Polygon([(X[0]-9, y0-9), (n[0][0], y0-9), *n, (n[-1][0], y1+9), (X[0]-9, y1+9)]).buffer(0); deel = rest.intersection(links.buffer(-.15, join_style=2)); [g.vlak(d, 0, diep, HOUT) for d in delen(deel) if d.area > 5]; rest = rest.difference(links.buffer(.15, join_style=2))
    [g.vlak(d, 0, diep, HOUT) for d in delen(rest) if d.area > 5]


def kerf_150(g, X, naden, kerf, diep=100, veer=()):
    """Als plank_150, maar met een schuine kant, een holte of een profiel in de voorkant langs elke naad en eventueel losse veren."""
    vak = box(*X).difference(unary_union([Polygon(k) for k in kerf]+[box(*v) for v in veer]) if kerf or veer else Polygon()); y1 = X[3]; rest = vak
    for n in naden:
        links = Polygon([(X[0]-9, X[1]-9), (n[0][0], X[1]-9), *n, (n[-1][0], y1+9), (X[0]-9, y1+9)]).buffer(0); [g.vlak(d, 0, diep, HOUT) for d in delen(rest.intersection(links.buffer(-.15, join_style=2))) if d.area > 5]; rest = rest.difference(links.buffer(.15, join_style=2))
    [g.vlak(d, 0, diep, HOUT) for d in delen(rest) if d.area > 5]; [g.vlak(box(*v).buffer(-.2, join_style=2), 0, diep-2, HOUT) for v in veer]


def fig_b(g): kerf_150(g, (396.4, 1426, 514.6, 1439.6), [[(x, 1420), (x, 1432), (x-8, 1432), (x-8, 1445)] for x in (426, 504)], [pad(f'{x-15.4},1440 {x-8},1431.6 {x},1440') for x in (426, 504)])


def fig_c(g): kerf_150(g, (519, 1425.6, 627.6, 1439.2), [[(x, 1420), (x, 1445)] for x in (540.8, 610)], [pad(f'{x-4.6},1440 {x},1434.4 {x+4.6},1440') for x in (540.8, 610)], 100, [(x-6.6, 1429.6, x+7, 1433.4) for x in (540.8, 610)])


def fig_d(g): kerf_150(g, (395.8, 1481, 519, 1495.4), [[(x, 1475), (x, 1486.8), (x-7.6, 1486.8), (x-7.6, 1500)] for x in (425, 503.6)], [pad(f'{x-13.6},1496 {x-13},1495 B{x-12},1488.6,{x-3.4},1488.6,{x-2.4},1495 {x-2},1496') for x in (425, 503.6)])


MES_150 = lambda x, y, s=1: [(x, y-9), (x, y+4), (x-s*7.6, y+4), (x-s*7.6, y+9), (x, y+9), (x, y+30)]


def fig_e(g): kerf_150(g, (524, 1480.6, 624.6, 1495), [MES_150(x, 1481) for x in (541, 609.4)], [pad(f'{x-9.6},1496 {x-9},1494.4 {x-8},1492.4 {x-5.6},1492.6 {x-3},1494 {x-.2},1493.6 {x-.2},1496') for x in (541, 609.4)])


def fig_f(g): kerf_150(g, (394.4, 1536.4, 508, 1552), [MES_150(x, 1536.6) for x in (417.6, 477.6)], [q for x in (417.6, 477.6) for q in (pad(f'{x-5},1553 {x-4.4},1552 V{x},1546.4 H{x+4.6},1552 {x+5},1553'), pad(f'{x-15.4},1553 {x-14.4},1550 {x-12.6},1550 {x-11.6},1553'), pad(f'{x+13},1553 {x+14},1550 {x+15.8},1550 {x+16.8},1553'))])


def fig_g(g): kerf_150(g, (514.6, 1536, 631, 1551.8), [MES_150(x, 1536.4) for x in (541, 610)], [q for x in (541, 610) for q in (pad(f'{x-5.4},1553 {x-4.6},1551 {x-.2},1546 {x+4},1549.6 {x+8},1553'), pad(f'{x-11.6},1553 {x-10.4},1549.6 {x-8.8},1549.6 {x-7.6},1553'), pad(f'{x+9.4},1553 {x+10},1549.6 {x+11},1549.6 {x+11.6},1553'))])


def fig_h(g): kerf_150(g, (640.6, 1481, 755, 1495.6), [[(x, 1470), (x, 1485.4), (x+7.4, 1485.4), (x+7.4, 1490.4), (x+4, 1490.4), (x+4, 1500)] for x in (648.4, 708.6)], [[(x, 1497), (x, 1491), (x+11.6, 1491), (x+11.6, 1497)] for x in (648.4, 708.6)])


def fig_i(g):
    Y = [1326, 1389, 1451.6, 1514, 1577]; v = box(780, 1360, 830, 1550)
    for a, b in zip(Y, Y[1:]): [g.vlak(d, 0, 90, HOUT) for d in delen(Polygon([(800.4, a+5.4), *([(800.4, b+5)]), (809, b+5), *pad(f'809,{b+.4} 810.4,{b+.4} 810.4,{b+4.6} ^1.6:814.6,{b+3.4} 811.4,{a+5.6} 811,{a+.6} 801,{a+.6}')]).buffer(0).difference(Polygon([(700, b+.2), (809.2, b+.2), (809.2, b+9), (700, b+9)])).intersection(v))]
    hout_150(g, (789, 1360, 800, 1550), -90, -4)


def fig_24(g):
    m = (939, 1459); s = 17.1; w = s*math.sqrt(.5); k = math.sqrt(.5); vak = box(884, 1382.6, 997, 1536)
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        kw = vak.intersection(box(min(m[0]+a*.2, m[0]+a*99), min(m[1]+b*.2, m[1]+b*99), max(m[0]+a*.2, m[0]+a*99), max(m[1]+b*.2, m[1]+b*99))); n = (a*k, b*k); t = (-n[1], n[0])
        for i in range(10):
            band = lambda p, q: Polygon([(m[0]+n[0]*r+t[0]*e, m[1]+n[1]*r+t[1]*e) for r, e in ((p, -160), (p, 160), (q, 160), (q, -160))]).intersection(kw); lo, hi = i*w, (i+1)*w
            if band(lo, hi).area < 2: continue
            hout_150(g, band(lo+(1.4 if i else 0), hi-1.4), -12, -5, heel=1)
            for p, q, r in ((hi-1.42, hi-.12, 1), *([(lo+.12, lo+1.42, -1)] if i else [])): z = p if r > 0 else q; schuinkant_150(g, band(p, q), (m[0]+n[0]*z, m[1]+n[1]*z), (n[0]*r, n[1]*r), -12, -5, 1.2)
    lat_150(g, 860, 884, 1382.6, 1536, -16, 0, 4.6, None, kanten='r'); lat_150(g, 996.6, 1018, 1382.6, 1536, -16, 0, 2.6, None, kanten='l')


@blad(B_150, 'Wandbekleedingen, dichtgewerkt', (-26, 12), 1631)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18, fig_19, fig_20, fig_21, fig_22, fig_23, fig_a, fig_b, fig_c, fig_d, fig_e, fig_f, fig_g, fig_h, fig_i, fig_24): f(g)
