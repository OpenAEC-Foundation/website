"""Gevelonderdelen voor de platen van Gugel: omlijstingen, kroonlijsten, frontons, zuilen, consoles, boogstenen en ramen.

Een lijst is een rij leden, van de binnenkant naar buiten (of van onder naar boven): `r8+3` springt 3 naar voren en loopt
dan 8 recht door, `p` is schuin, `k` een kwartrond, `h` een hollijst, `o` een ojief (hol onder, bol boven), `z` een sima
(bol onder, hol boven), `t` een rondstaf en `s` een keel; het eerste getal is de lengte, het tweede de uitsprong.
Alle maten zijn beeldpunten van de plaat; `uit` is de afstand voor het muurvlak.
"""
import math, re
from basis import *

N = NATUUR
PAN, LEI, GROND, WIT = 11, 12, 13, 14


def leden(tekst, w=0., tot=None):
    """[(lengte langs de lijst, uitsprong)]; met `tot` worden de lengten opgerekt tot de hele lijst zo lang is."""
    p = [(0., w)]; u = 0.
    for soort, l, d in re.findall(r'([a-z])([\d.]+)([+-][\d.]+)?', tekst):
        l, d = float(l), float(d or 0); q = [i/5*math.pi/2 for i in range(1, 6)]; s, c = math.sin, math.cos
        bol = lambda l, d: [(l*(1-c(a)), d*s(a)) if d >= 0 else (l*s(a), d*(1-c(a))) for a in q]
        hol = lambda l, d: [(l*s(a), d*(1-c(a))) if d >= 0 else (l*(1-c(a)), d*s(a)) for a in q]
        if soort == 'r':
            if d: p.append((u, w+d))
            v = [(l, d)]
        elif soort == 'p': v = [(l, d)]
        elif soort == 'k': v = bol(l, d)
        elif soort == 'h': v = hol(l, d)
        elif soort in 'oz':
            a, e = (hol, bol) if (soort == 'o') == (d >= 0) else (bol, hol); v = a(l/2, d/2); v += [(l/2+x, d/2+y) for x, y in e(l/2, d/2)]
        else:
            v = [(l*(1-c(math.pi*i/10))/2, (d if soort == 't' else -d)*s(math.pi*i/10)) for i in range(1, 11)]
        p += [(u+x, w+y) for x, y in v]; u += l
        if soort not in 'ts': w += d
    if tot:
        p = [(x*tot/u, y) for x, y in p]
    return p


def poort(x0, x1, onder, geb, top=None):
    """Opening met een boog: rechte dagkanten tot de geboorte `geb`, daarboven een halve cirkel of een segment tot `top`."""
    r = (x1-x0)/2; cx = (x0+x1)/2; p = r if top is None else geb-top
    if abs(p-r) < .5 or p > r:
        b = [(cx+r*math.cos(a), geb-p*math.sin(a)) for a in (math.pi*i/36 for i in range(37))]
    else:
        R = (r*r+p*p)/(2*p); h = math.asin(r/R); b = [(cx+R*math.sin(a), geb-p+R-R*math.cos(a)) for a in (h-2*h*i/24 for i in range(25))]
    return Polygon([(x0, onder), (x1, onder), *b])


def cirkelboog(cx, cy, r, a0=180., a1=0., ry=None, stap=5):
    """Punten van een boog in graden (0 = rechts, 90 = boven), zoals op het papier."""
    n = max(2, math.ceil(abs(a1-a0)/stap)); return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy-(ry or r)*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


class Gevel:
    def __init__(s, b, H, blad=None):
        s.b, s.H, s.k = b, H, blad

    def vorm(s, v):
        if isinstance(v, str): return Polygon(pad(v)).buffer(0)
        if hasattr(v, 'geom_type'): return v
        return box(min(v[0], v[2]), min(v[1], v[3]), max(v[0], v[2]), max(v[1], v[3])) if len(v) == 4 and not hasattr(v[0], '__len__') else Polygon(v).buffer(0)

    def weg(s, p):
        return pad(p) if isinstance(p, str) else [tuple(q) for q in p]

    def zet(s, *v): s.b.d.append(list(v))

    def samen(s, doe): s.b.samen(doe)

    # ---- Vlakken ----
    def vlak(s, v, uit=0, diep=30, mat=N, gaten=(), klein=3):
        """Een plat stuk: de voorkant staat `uit` voor de muur, de achterkant ligt `diep` achter het muurvlak."""
        q = s.vorm(v); diep = max(diep, 4-uit) if uit < 0 and diep <= -uit else diep                                        # verdiept werk loopt altijd naar achteren door
        for g in gaten: q = q.difference(s.vorm(g))
        for d in zonder_gaten(q):
            d = d.simplify(.05)
            if d.area > klein:
                x0, y0, x1, y1 = d.bounds; r = [round(w, 1) for w in (x0, s.H-y1, x1, s.H-y0)] if abs(d.area-(x1-x0)*(y1-y0)) < .05 else rond(Polygon([(x, s.H-y) for x, y in d.exterior.coords]))
                s.zet(mat, 0, round(-uit, 1), round(diep, 1), r)

    def lijst(s, weg, leden_, uit=0, dicht=0, mat=N, zak=2, w=0):
        """Een lijst langs een pad; de leden gaan links van het pad naar buiten."""
        p = [q for i, q in enumerate(s.weg(weg)) if not i or math.dist(q, s.weg(weg)[i-1]) > .05]; q = leden(leden_, w) if isinstance(leden_, str) else leden_
        if dicht == 1 and math.dist(p[0], p[-1]) < .1: p.pop()
        d = [(u, -uit-v) for u, v in q]; rug = zak-uit if zak-uit >= max(v for u, v in d) else max(v for u, v in d)+1; d += [(q[-1][0], rug), (q[0][0], rug)]; d = [e for i, e in enumerate(d) if e != d[i-1]]
        s.zet(mat, 4, [round(v, 1) for x, y in p for v in (x, s.H-y)], dicht, [round(v, 1) for e in d for v in e])

    def omlijst(s, vak, leden_, uit=0, dicht=0, mat=N, zak=2):
        x0, y0, x1, y1 = vak; X = getattr(s.b, 'X', 9e3)
        if dicht and x1 > X: s.lijst([(X, y1), (x0, y1), (x0, y0), (X, y0)], leden_, uit, 0, mat, zak)      # het vak loopt door voorbij de rand van de figuur
        else: s.lijst([(x0, y1), (x0, y0), (x1, y0), (x1, y1)], leden_, uit, dicht, mat, zak)

    def boog(s, cx, cy, r, leden_, uit=0, a0=180., a1=0., ry=None, mat=N, onder=None, zak=2):
        """Archivolt; met `onder` lopen de leden vanaf de geboorte recht door naar beneden."""
        p = cirkelboog(cx, cy, r, a0, a1, ry)
        if onder: p = [(cx-r, onder), *p, (cx+r, onder)]
        s.lijst(p, leden_, uit, 0, mat, zak)

    def paneel(s, vak, leden_='o6+3', uit=0, mat=N, ornament=None):
        """Een opgelegde of verdiepte rand om een vak (de binnenkant)."""
        s.omlijst(vak, leden_, uit, 1, mat)
        if ornament: s.sier(ornament[0], ornament[1], [vak[0]+3, vak[1]+3, vak[2]-3, vak[3]-3], uit)

    def kroon(s, x0, x1, onder, leden_, uit=0, top=None, diep=30, mat=N, w=0, links=1, rechts=1):
        """Een lijst van onder naar boven die aan de uiteinden omkeert naar de muur. Geeft de bovenkant terug."""
        q = leden(leden_, w, onder-top if top is not None else None) if isinstance(leden_, str) else leden_; l = max(0, uit); diep = max(diep, 4-uit) if uit < 0 and diep <= -uit else diep
        a, e = x0-(l if links == 1 else 0), x1+(l if rechts == 1 else 0); p = [*([(e, diep)] if rechts else []), (e, -uit), (a, -uit), *([(a, diep)] if links else [])]
        d = [(v, s.H-onder+u) for u, v in q]; bin_ = -min(diep-2+uit if diep+uit > 4 else 2, max(14, -d[-1][0]), (e-a)/2-1)
        if d[-1][0] < bin_ < d[-2][0]: (u, v), (u1, v1) = d[-2:]; d[-1] = (bin_, v+(v1-v)*(u-bin_)/(u-u1))      # het laatste lid loopt niet verder dan de achterkant
        d += [(bin_, d[-1][1]), (bin_, d[0][1])]; d = [e_ for i, e_ in enumerate(d) if e_ != d[i-1]]
        s.zet(mat, 5, [round(v, 1) for c in p for v in c], 0, [round(v, 1) for c in d for v in c])
        if -bin_ < diep+uit: s.zet(mat, 0, round(-uit-bin_-.5, 1), diep, [round(v, 1) for v in (a-bin_-.5 if links else a, d[-1][1], e+bin_+.5 if rechts else e, d[-2][1])])
        return onder-q[-1][0]

    def fronton(s, x0, x1, y, top, leden_, uit=0, diep=30, mat=N, veld=0, rond_=False, zak=None):
        """Hellende of ronde lijst van (x0, y) over `top` naar (x1, y), maten van de onderkant; `veld` vult het timpaan."""
        cx = (x0+x1)/2; zak = diep if zak is None else zak
        if rond_:
            h, f = (x1-x0)/2, y-top; R = (h*h+f*f)/(2*f); a = math.asin(min(1, h/R)); a = math.pi-a if f > h else a; p = [(cx+R*math.sin(t), top+R-R*math.cos(t)) for t in (-a+2*a*i/24 for i in range(25))]
        else:
            p = [(x0, y), (cx, top), (x1, y)]
        s.lijst(p, leden_, uit, 2, mat, zak+uit if zak else 2)
        if veld is not None: s.vlak(Polygon([*p, (x1, y+.5), (x0, y+.5)]).buffer(.4), veld, diep, mat)

    def geveltop(s, x0, x1, y, top, binnen, sima, uit, veld=0, rond_=False, gat=None, mat=N, diep=1):
        """Fronton op een kroonlijst: de binnenste leden lopen dood op het vlak y, de bovenste lijst (`sima`) steekt over het einde uit.
        x0, x1 en `top` zijn de punten van de lijn onder de sima; `veld` is het timpaan en `gat` = (van, tot) een open midden."""
        cx, h, f = (x0+x1)/2, (x1-x0)/2, y-top; q = leden(binnen); L, W = q[-1]; q = [(u-L, w) for u, w in q]
        if rond_: R = (h*h+f*f)/(2*f); k = lambda x: top+R-math.sqrt(R*R-(x-cx)**2); lijn = lambda a, e: [(x, k(x)) for x in (cx+R*math.sin(math.asin((a-cx)/R)+(math.asin((e-cx)/R)-math.asin((a-cx)/R))*i/20) for i in range(21))]
        else: k = lambda x: top+f*abs(x-cx)/h; lijn = lambda a, e: [(a, k(a)), *([(cx, top)] if a < cx < e else []), (e, k(e))]
        for p, d in ([(lijn(x0, x1), 3)] if not gat else [(lijn(x0, gat[0]), 4), (lijn(gat[1], x1), 5)]): s.lijst(p, q, uit, d, mat, uit+diep); s.lijst(p, leden(sima, W), uit, 0, mat, uit+diep)
        if veld is not None: s.vlak(Polygon([*lijn(x0, x1), (x1, y+99), (x0, y+99)]).buffer(1-L, join_style=2).intersection(box(x0, 0, x1, y+.3)), veld, diep, mat)

    # ---- Draaiwerk en zuilen ----
    def draai(s, cx, onder, r, leden_, uit=0, tot=None, groef=None, mat=N):
        """Draaiwerk om een staande as die `uit` voor de muur staat; `r` is de straal onderaan, `tot` de bovenkant. Geeft de bovenkant."""
        q = leden(leden_, 0, onder-tot if tot is not None else None) if isinstance(leden_, str) else leden_; d = [(0, s.H-onder), *[(max(0, r+v), s.H-onder+u) for u, v in q], (0, s.H-onder+q[-1][0])]
        d = [e for i, e in enumerate(d) if not i or e != d[i-1]]; s.zet(mat, 6, round(cx, 1), round(-uit, 1), [round(v, 1) for e in d for v in e], *(groef or ())); return onder-q[-1][0]

    def knop(s, cx, cy, r, leden_, uit=0, mat=N, zak=2):
        """Draaiwerk om een as naar de kijker: rozetten, knoppen, medaillons. De leden gaan van de rand naar het midden."""
        q = leden(leden_, 0) if isinstance(leden_, str) else leden_; rug = max(zak-uit, 1-uit-min(v for u, v in q)); d = [(r, rug), *[(max(0, r-u), -uit-v) for u, v in q], (0, -uit-q[-1][1]), (0, rug)]
        d = [e for i, e in enumerate(d) if not i or e != d[i-1]]; s.zet(mat, 7, round(cx, 1), round(s.H-cy, 1), [round(v, 1) for e in d for v in e])

    def schacht(s, cx, onder, top, r, rt, uit=0, groef=0, mat=N, diep=.09):
        """Zuilschacht met zwelling: onder een derde recht, dan naar de bovenstraal `rt`."""
        h = onder-top; q = [(h*t, (rt-r)*max(0, (t-1/3)*1.5)**1.6) for t in (i/9 for i in range(10))]; q = [(0, r*.1), (h*.012, r*.1), (h*.025, 0), *[(max(u, h*.03), v) for u, v in q[1:-1]], (h*.965, rt-r), (h*.975, rt*1.1-r), (h, rt*1.1-r)] if h > 8*r else q
        return s.draai(cx, onder, r, q, uit, None, (groef, diep) if groef else None, mat)

    def kapiteel(s, soort, cx, onder, top, r, uit=0, mat=N, plat=1.):
        """Kapiteel uit shared/boek3d/klassiek.js: toscaans, dorisch, ionisch, romeins of korinthisch; `r` is de straal bij de hals."""
        s.zet(mat, 8, round(cx, 1), round(-uit, 1), [round(s.H-onder, 1), round(r, 2), round(onder-top, 1), round(r*plat, 2)], 'kapiteel:'+soort)

    def zuil(s, cx, onder, top, r, orde='toscaans', uit=0, groef=0, kap=None, voet=None, rt=None, mat=N, blok=None):
        """Hele zuil: plint, voet, schacht en kapiteel. `kap` en `voet` zijn hoogten."""
        rt = rt or r*.85; voet = r*1.05 if voet is None else voet; kap = kap or r*(1 if orde in ('toscaans', 'dorisch') else 1.1 if orde == 'ionisch' else 2.3); pl = voet*.36; b = blok or r*1.36
        if voet: s.zet(mat, 0, round(-uit-b, 1), round(b-uit, 1), [round(cx-b, 1), round(s.H-onder, 1), round(cx+b, 1), round(s.H-onder+pl, 1)])
        v = voet-pl
        if voet: s.draai(cx, onder-pl, r*1.16, f't{v*.4}+{r*.17} r{v*.07}-{r*.03} s{v*.22}+{r*.07} r{v*.06}-{r*.03} t{v*.25}+{r*.09}' if orde != 'toscaans' else f't{v*.7}+{r*.17} r{v*.3}-{r*.03}', uit, mat=mat)
        s.schacht(cx, onder-voet, top+kap, r, rt, uit, groef, mat); s.kapiteel(orde, cx, top+kap, top, rt, uit, mat)

    def pilaster(s, x0, x1, onder, top, uit=6, voet='', kap='', groef=0, diep=30, mat=N, orde=None):
        """Pilaster met voet en kapiteel als lijst (`voet` van onder af, `kap` van de schacht omhoog)."""
        a = leden(voet)[-1][0] if voet else 0; e = leden(kap)[-1][0] if kap else 0
        if voet:
            v = leden(voet); k = v[-1][1]; s.kroon(x0, x1, onder, [(u, w-k) for u, w in v], uit, diep=diep, mat=mat)
        if groef:
            w, n = x1-x0, groef; g = w/(n+.5+.5/3); r = g*.36; p = [(x0, diep), (x0, -uit)]
            for i in range(n):
                c = x0+w/n*(i+.5); p += [(c+r*math.cos(t), -uit+r*.8*math.sin(t)) for t in (math.pi*(1-j/6) for j in range(7))]
            s.zet(mat, 2, round(s.H-onder+a, 1), round(s.H-top-e, 1), rond(Polygon([*p, (x1, -uit), (x1, diep)]).buffer(0)))
        else:
            s.vlak((x0, top+e, x1, onder-a), uit, diep, mat)
        if kap: s.kroon(x0, x1, top+e, kap, uit, diep=diep, mat=mat)

    def balusters(s, x0, x1, n, onder, top, r, leden_=None, uit=0, mat=N):
        """n balusters tussen x0 en x1; zonder eigen leden de dubbele peer op een blokje."""
        h = onder-top; l = leden_ or f'r{h*.09} r{h*.04}-{r*.25} t{h*.05}+{r*.2} r{h*.03}-{r*.25} z{h*.2}+{r*.45} k{h*.12}-{r*.18} o{h*.2}-{r*.42} t{h*.05}+{r*.2} r{h*.04}+{r*.1} k{h*.06}+{r*.35} r{h*.12}'
        for i in range(n): s.draai(x0+(x1-x0)*(i+.5)/n, onder, r, l, uit, top, mat=mat)

    # ---- Versiering ----
    def sier(s, soort, n, vak, uit=0, hoog=2.6, mat=N, zak=1.2):
        """Een vast motief uit boekornament.py, plat op het vlak dat `uit` voor de muur ligt."""
        plat, bol = bolmotief(soort, vak, n)
        for x, y, w, op, neer, draai, bolling, *punt in bol: s.zet(mat, 9, round(x, 1), round(s.H-y, 1), [round(v, 2) for v in (w, op, neer, -uit, bolling)]+([round(draai, 1), *punt] if draai or punt else []))
        for q in plat:
            for d in zonder_gaten(q): s.zet(mat, 0, round(-uit-hoog, 1), round(-uit+zak, 1), rond(Polygon([(x, s.H-y) for x, y in d.exterior.coords])))

    def tanden(s, x0, x1, y0, y1, n, uit, d=4, vul=.6, mat=N):
        w = (x1-x0)/(n-1+vul)
        for i in range(n): s.zet(mat, 0, round(-uit-d, 1), round(-uit+1, 1), [round(v, 1) for v in (x0+i*w, s.H-y1, x0+i*w+w*vul, s.H-y0)])

    def pijpen(s, vak, n, uit=0, diep=3, rand=.12, voet=0, mat=N):
        """Een band met n staande groeven met ronde koppen; met `voet` staat er onder in elke groef een half rondje."""
        x0, y0, x1, y1 = vak; w = (x1-x0)/n
        for i in range(n):
            a, e = x0+w*(i+rand), x0+w*(i+1-rand); r = (e-a)/2; s.vlak((x0+w*i, y0, x0+w*(i+1), y1), uit, 1-uit+diep, mat, [poort(a, e, y1-(0 if voet else r*.4), y0+r*1.3)], .2)
            if voet: s.vlak(Polygon([(a+r+r*math.cos(t), y1-r*.8*math.sin(t)) for t in (math.pi*k/10 for k in range(11))]), uit-.6, 1-uit+diep, mat, klein=.2)

    def consool(s, x0, x1, y0, y1, boven, onder=None, uit=0, mat=N, krul=1, liggend=0):
        """Een console tussen y0 (boven) en y1: S-vormig, met een grote krul boven en een kleine onder; `boven` en `onder` zijn de uitsprongen."""
        h, B, O = y1-y0, boven, onder if onder is not None else boven*.45; R, r = min(B*.5, h*.3), min(O*.55, h*.16); z = s.H
        p = [(0, y0), (-B+R*.2, y0)]; p += [(-B+R+R*math.cos(math.radians(a)), y0+R+R*math.sin(math.radians(a))) for a in range(250, 119, -13)]
        p += [((1-t)**2*p[-1][0]+2*t*(1-t)*(-O*.35)+t*t*(-O+r*.3), (1-t)**2*(y0+R*1.87)+2*t*(1-t)*(y0+h*.62)+t*t*(y1-2*r)) for t in (i/8 for i in range(1, 9))]
        p += [(-O+r+r*math.cos(math.radians(a)), y1-r+r*math.sin(math.radians(a))) for a in range(235, 89, -14)]+[(0, y1)]
        q = Polygon([(x-uit, z-y) for x, y in p]).buffer(0); q = max(delen(q), key=lambda d: d.area)

        def maak():
            s.zet(mat, 1, round(x0, 1), round(x1, 1), rond(q))
            if krul:
                for cx, cy, w, kant in ((-B+R-uit, y0+R, R, 1), (-O+r-uit, y1-r, r, -1)):
                    g = LineString(spiraal_(cx, z-cy, w*.92, kant)).buffer(w*.09, quad_segs=2).union(Point(cx, z-cy).buffer(w*.2, quad_segs=4)); g = g if g.geom_type == 'Polygon' else max(g.geoms, key=lambda d: d.area)
                    for d in zonder_gaten(g):
                        for a, e in ((x0-1.6, x0+.5), (x1-.5, x1+1.6)): s.zet(mat, 1, round(a, 1), round(e, 1), rond(d))
        s.samen(maak)

    def krul(s, cx, cy, r, uit=0, hoog=4, kant=1, begin=90, mat=N, slag=1.6, dik=.16):
        """Een plat liggende krul (voluut) in het gevelvlak."""
        p = [(cx+r*(1-.88*i/40)*math.cos(math.radians(begin)+kant*2*math.pi*slag*i/40), cy-r*(1-.88*i/40)*math.sin(math.radians(begin)+kant*2*math.pi*slag*i/40)) for i in range(41)]
        g = LineString(p).buffer(r*dik/2, quad_segs=2).union(Point(cx, cy).buffer(r*.18, quad_segs=4)); s.vlak(g, uit+hoog, 1-uit, mat, klein=.5)

    def lint(s, weg, dik, uit=0, hoog=3, mat=N, zak=1):
        """Een band of rank langs een lijn."""
        s.vlak(LineString(s.weg(weg)).buffer(dik/2, quad_segs=4, cap_style=2), uit+hoog, zak-uit, mat, klein=.5)

    # ---- Muurwerk ----
    def sluitsteen(s, cx, y0, y1, boven, onder, uit=6, mat=N, zak=20):
        s.vlak([(cx-boven/2, y0), (cx+boven/2, y0), (cx+onder/2, y1), (cx-onder/2, y1)], uit, zak, mat)

    def boogstenen(s, cx, cy, r0, r1, n, uit=0, a0=180., a1=0., voeg=1.6, mat=N, diep=30, wissel=None, ry=1., buiten=None):
        """n wigvormige stenen in een boog; `wissel` = (extra straal, extra uitsprong) voor elke tweede steen, `buiten` begrenst de rug."""
        for i in range(n):
            a, e = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n; R, u = (r1+wissel[0], uit+wissel[1]) if wissel and i % 2 == 0 else (r1, uit)
            q = Polygon([*cirkelboog(cx, cy, r0, a, e, r0*ry, 4), *cirkelboog(cx, cy, R, e, a, R*ry, 4)]).buffer(-voeg/2, join_style=2)
            s.vlak(q.intersection(s.vorm(buiten)) if buiten is not None else q, u, diep, mat)

    def strek(s, x0, x1, y0, y1, n, hel=.35, uit=0, voeg=1.4, mat=N, diep=30, sluit=0, pijl=0):
        """Rechte strek (hanenkam): n stenen die naar een punt onder de opening wijzen."""
        cx = (x0+x1)/2; k = lambda x, y: x+(x-cx)*hel*(y1-y)/max(y1-y0, 1)
        for i in range(n):
            a, e = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n; extra = sluit if sluit and i == n//2 and n % 2 else 0; o = lambda x: pijl*(1-((x-cx)/((x1-x0)/2))**2)
            s.vlak(Polygon([(k(a, y0-extra), y0-extra), (k(e, y0-extra), y0-extra), (e, y1-o(e)), (a, y1-o(a))]).buffer(-voeg/2, join_style=2), uit+(3 if extra else 0), diep, mat)

    def blokken(s, vak, lagen_, kop, gaten=(), uit=0, voeg=2., mat=N, diep=30, verspring=.5, rand=0, buiten=None):
        """Muur van natuursteenblokken: `lagen_` is een aantal of een rij hoogten (y), `kop` de lengte van een blok."""
        x0, y0, x1, y1 = vak; y = [y0+(y1-y0)*i/lagen_ for i in range(lagen_+1)] if isinstance(lagen_, int) else lagen_; weg = unary_union([s.vorm(g) for g in gaten]) if gaten else Polygon(); vol = s.vorm(buiten) if buiten is not None else s.vorm(vak)
        for i, (a, e) in enumerate(zip(y, y[1:])):
            x = x0-(kop*verspring if i % 2 else 0)
            while x < x1-.5:
                q = box(x+voeg/2 if x > x0 else x0, a+voeg/2, min(x+kop-voeg/2, x1) if x+kop < x1-.2*kop else x1, e-voeg/2).intersection(vol).difference(weg)
                for d in delen(q):
                    if d.area > .06*kop*(e-a): s.vlak(d, uit, diep, mat)
                x = x+kop if x+kop < x1-.2*kop else x1
        s.vlak(vol.buffer(-.8, join_style=2), uit-1.5, diep-1, MORTEL, [weg.buffer(.8, join_style=2)] if gaten else ())

    def baksteen(s, vak, lagen_, strek, gaten=(), uit=0, voeg=1.2, mat=BAK, diep=30, buiten=None, banden=None, rest=.08):
        """Muur in halfsteensverband met losse stenen; `banden` geeft per laag (vanaf boven) een ander materiaal, kleinere stukken dan `rest` steen vervallen."""
        x0, y0, x1, y1 = vak; h = (y1-y0)/lagen_; weg = unary_union([s.vorm(g) for g in gaten]) if gaten else Polygon(); vol = s.vorm(buiten) if buiten is not None else s.vorm(vak)
        for i in range(lagen_):
            x = x0-(strek/2 if i % 2 else 0); m = (banden or {}).get(i, mat)
            while x < x1-.3:
                e = x1 if x+strek > x1-.3*strek else x+strek
                for d in delen(box(x+voeg/2 if x > x0 else x0, y0+i*h+voeg/2, e-(voeg/2 if e < x1 else 0), y0+(i+1)*h-voeg/2).intersection(vol).difference(weg)):
                    if d.area > rest*strek*h: s.vlak(d, uit, diep, m, klein=min(3, rest*strek*h))
                x = e
        s.vlak(vol.buffer(-.6, join_style=2), uit-1, diep-1, MORTEL, [weg.buffer(.6, join_style=2)] if gaten else ())

    # ---- Ramen en deuren ----
    def raam(s, v, nx=2, ny=2, stijl=5, uit=-14, mat=HOUT, roede=2.4, glas=GLAS, kruis=None, dikte=8):
        """Houten raam in een opening: kozijn, roeden (nx bij ny ruiten, of de hoogten van de regels) en glas."""
        q = s.vorm(v); x0, y0, x1, y1 = q.bounds; bin_ = q.buffer(-stijl, join_style=2); s.vlak(q, uit, dikte-uit, mat, [bin_])
        ys = [y0+stijl+(y1-y0-2*stijl)*i/ny for i in range(1, ny)] if isinstance(ny, int) else ny; xs = [x0+stijl+(x1-x0-2*stijl)*i/nx for i in range(1, nx)] if isinstance(nx, int) else nx
        for x in xs: s.vlak(box(x-roede/2, y0, x+roede/2, y1).intersection(bin_), uit-1.5, dikte-uit-2, mat, klein=.5)
        for y in ys: s.vlak(box(x0, y-roede/2, x1, y+roede/2).intersection(bin_), uit-1.5, dikte-uit-2, mat, klein=.5)
        if glas is not None: s.vlak(bin_.buffer(.5), uit-3.5, 4.5-uit, glas)

    def deur(s, v, vleugels=2, panelen=((.0, .3), (.34, 1.)), uit=-14, mat=HOUT, stijl=6, rand='o3+1.6', kozijn=0, glas=()):
        """Paneeldeur: per vleugel panelen als (onder, boven) in delen van de hoogte; `glas` zijn de nummers van beglaasde panelen."""
        q = s.vorm(v)
        if kozijn:
            bin_ = q.buffer(-kozijn, join_style=2).union(box(q.bounds[0]+kozijn, q.bounds[3]-kozijn-1, q.bounds[2]-kozijn, q.bounds[3])); s.vlak(q, uit+3, 12-uit, mat, [bin_]); q = bin_
        x0, y0, x1, y1 = q.bounds; w = (x1-x0)/vleugels; h = y1-y0
        for i in range(vleugels):
            vl = q.intersection(box(x0+i*w+(.4 if i else 0), y0, x0+(i+1)*w-.4, y1)); vak = [box(x0+i*w+stijl, y1-stijl-(h-2*stijl)*e+(0 if e == 1 else stijl*.35), x0+(i+1)*w-stijl, y1-stijl-(h-2*stijl)*a).intersection(q.buffer(-stijl, join_style=2)) for a, e in panelen]
            s.vlak(vl, uit, 8-uit, mat, vak)
            for j, p in enumerate(vak):
                if p.is_empty or p.geom_type != 'Polygon': continue
                s.vlak(p.buffer(.3), uit-3, 6-uit, GLAS if j in glas else mat); c = [tuple(c) for c in p.exterior.coords]; c = c if p.exterior.is_ccw else c[::-1]                # op papier met de klok mee
                s.lijst(c[::1], leden_neg(rand), uit-.4, 1, mat, 1.5)


def leden_neg(t):
    """Een rand die naar binnen valt: dezelfde leden, aan de andere kant van het pad."""
    q = leden(t); return [(-u, w) for u, w in q]


def spiraal_(x, y, r, kant=1, slag=1.7, begin=math.pi/2, n=36):
    return [(x+r*(1-.86*i/n)*math.cos(begin+kant*2*math.pi*slag*i/n), y+r*(1-.86*i/n)*math.sin(begin+kant*2*math.pi*slag*i/n)) for i in range(n+1)]


def xen(u, f=lambda p: p[0]):
    """Alle x-maten van een onderdeel, ook als het verplaatst of gedraaid is."""
    if not isinstance(u, dict): return [f(p) for p in plaats(u)]
    k = u.get('m'); g = f if not k else lambda p: f([k[i]*p[0]+k[i+1]*p[1]+k[i+2]*p[2]+k[i+3] for i in (0, 4, 8)]); return [x for c in u['g'] for x in xen(c, g)]


def omhoek(b, van, x0, tot=None):
    """Zet wat vanaf onderdeel `van` op de voorkant ligt ook op de zijkant van een hoek die op x0 begint."""
    for u in json.loads(json.dumps(b.d[van:])):
        if not tot or max(xen(u))-x0 <= tot: b.d.append({'g': u['g'] if isinstance(u, dict) and 'm' not in u else [u], 'm': [0, 1, 0, round(x0, 1), 1, 0, 0, round(-x0, 1), 0, 0, 1, 0]})


def spiegel(b, van, M):
    """Spiegel alles vanaf onderdeel `van`: x wordt M - x."""
    b.d[van:] = [{'g': b.d[van:], 'm': [-1, 0, 0, M, 0, 1, 0, 0, 0, 0, 1, 0]}]


def beide(g, cx, doe):
    """Teken iets en zet het ook gespiegeld om de as x = cx."""
    i = len(g.b.d); doe()
    for u in json.loads(json.dumps(g.b.d[i:])): g.b.d.append({'g': u['g'] if isinstance(u, dict) and 'm' not in u else [u], 'm': [-1, 0, 0, round(2*cx, 1), 0, 1, 0, 0, 0, 0, 1, 0]})


def welf(b, i, z0, R):
    """Buig alles vanaf onderdeel `i` om een bolle lijst: z0 is de hoogte van het verste punt, R de straal."""
    b.d[i:] = [{'g': b.d[i:], 'w': [round(z0, 1), round(R, 1)]}]


def hel(b, i, z0, k):
    """Laat alles vanaf onderdeel `i` meelopen met een schuin vlak: per beeldpunt omhoog k naar achteren, vanaf hoogte z0."""
    b.d[i:] = [{'g': b.d[i:], 'm': [1, 0, 0, 0, 0, 1, k, round(-k*z0, 1), 0, 0, 1, 0]}]


def leeuw(g, cx, cy, r, uit=0, mat=N):
    """Leeuwenkop: manen, kop, snuit en ogen."""
    def bol(x, y, w, op, neer, draai, hoog, u, punt=0): g.zet(mat, 9, round(x, 1), round(g.H-y, 1), [round(v, 2) for v in (w, op, neer, -uit-u, hoog)]+([round(-draai, 1), punt] if draai or punt else []))

    def maak():
        for n, R, l, u in ((14, .62, .42, 0), (11, .46, .36, r*.18)):               # twee kransen manen
            for i in range(n):
                a = 360*(i+.5*(n == 11))/n; t = math.radians(a); bol(cx+r*R*math.sin(t), cy-r*R*math.cos(t), r*2.3/n, r*l*.86, r*l*.7, a, r*.26, u, -.5)
        bol(cx, cy-r*.02, r*.5, r*.52, r*.56, 0, r*.56, r*.12); bol(cx, cy+r*.27, r*.27, r*.24, r*.2, 0, r*.34, r*.5); bol(cx, cy+r*.14, r*.12, r*.34, r*.12, 0, r*.2, r*.62, -.4)
        for s in (-1, 1): bol(cx+s*r*.2, cy-r*.12, r*.08, r*.055, r*.055, 0, r*.1, r*.58); bol(cx+s*r*.22, cy-r*.22, r*.15, r*.06, r*.06, s*14, r*.13, r*.52); bol(cx+s*r*.5, cy-r*.46, r*.14, r*.17, r*.14, s*38, r*.2, r*.3); bol(cx+s*r*.12, cy+r*.34, r*.14, r*.1, r*.12, 0, r*.14, r*.72)
    g.samen(maak)


def snede(b, H, blad_, links, rechts=(), mat=N, diep=90, voor=0, volgen=True, schaal=1):
    """Een doorsnede die naar achteren doorloopt: `links` is de profiellijn van boven naar beneden, `rechts` de rand terug naar boven."""
    p = (volg(blad_, links, 9999, schaal) if volgen else pad(links))+(pad(rechts) if rechts else []); q = Polygon([(x, H-y) for x, y in p]).buffer(0)
    for d in zonder_gaten(q): b.d.append([mat, 0, round(voor, 1), round(voor+diep, 1), rond(d)])
    return p


def opzij(b, H, soort, n, x, y0, z0, y1, z1, hoog=2.6, mat=N):
    """Een motief op de linkerkant (het vlak x) van een doorsnede: van diepte y0 tot y1, tussen de hoogten z0 en z1 op de plaat."""
    plat, bol = bolmotief(soort, [y0, z0, y1, z1], n)
    for u, v, w, op, neer, draai, bolling, *punt in bol: b.d.append({'g': [[mat, 9, round(u, 1), round(H-v, 1), [round(e, 2) for e in (w, op, neer, 0, bolling)]+([round(draai, 1), *punt] if draai or punt else [])]], 'm': [0, 1, 0, round(x, 1), 1, 0, 0, 0, 0, 0, 1, 0]})
    for q in plat:
        for d in zonder_gaten(q): b.d.append([mat, 1, round(x-hoog, 1), round(x+1.2, 1), rond(Polygon([(u, H-v) for u, v in d.exterior.coords]))])


def figuren(b, H, blad_, regels, om=False):
    """Hoeklijsten met beeldhouwwerk en tanden: (profiel, rechterkant, versieringen, [(vakken van blokjes, uitsprong)], om de hoek)."""
    for r in regels:
        t, X, orn, tand, om_ = [*r, *[(), (), om][len(r)-2:]] if len(r) < 5 else r
        try:
            p = volg(blad_, t, X, 1); hoek(b, p, X, H); i = len(b.d); versier(b, H, p, orn)
            for v, u in tand: blokjes(b, p, H, v, u)
            if om_: omhoek(b, i, min(x for x, _ in p), min(X-min(x for x, _ in p), max(200, max(x for x, _ in p)-min(x for x, _ in p)+12)))
        except Exception as e:
            raise SystemExit(f'{blad_}: {t[:40]}: {e!r}')


class Lijst:
    """Een hoofdlijst op de hoek van een gebouw: kroonlijst, fries met consoles en architraaf in hun ware onderlinge stand.
    Horizontaal in de doorsnede is ook diepte: wat op de plaat x - x0 naar rechts ligt, ligt aan de voorkant evenveel terug."""
    def __init__(s, b, H, blad_, x0, X, diep=200, mat=N):
        s.b, s.H, s.k, s.x0, s.X, s.D, s.mat, s.i = b, H, blad_, x0, X, min(X-x0, diep), mat, len(b.d); s.los = []

    def leg(s, tekst, orn=(), tand=()):
        """Een doorgaande lijst om de hoek, met beeldhouwwerk en tanden."""
        p = volg(s.k, tekst, s.X, 1); d = min(x for x, _ in p)-s.x0; hoek(s.b, p, s.X, s.H, s.D-d if s.D-d > 9 else 12, s.mat, voor=-d); w = Bouw(); w.X = s.X; versier(w, s.H, p, orn)
        for v, u in tand: blokjes(w, p, s.H, v, u)
        schuif3(w, 0, d); s.los += w.d; return s

    def muur(s, y0, y1, wand, gaten=(), mat=None):
        g = Gevel(s.b, s.H); g.vlak((wand, y0, s.X, y1), -(wand-s.x0), s.D, mat or s.mat, gaten); return s

    def klos(s, tekst, plaatsen, ribben=0, krul=(), inzet=2.5, wang=0, mat=None, sier=None):
        """Consoles met zijaanzicht `tekst`, op elke plaats (xa, xb); `ribben` staande ribben over de voorkant met kanalen ertussen,
        `krul` = [(x, y, straal, draairichting)] op de wangen, `sier` = (motief, y0, y1, voorkant) op de voorkant."""
        p = pad(tekst); OVER.setdefault(s.k, []).append(p); q = Polygon([(x-s.x0, s.H-y) for x, y in p]).buffer(0); q = max(delen(q), key=lambda d: d.area); mat = mat or s.mat; wand = max(x for x, _ in p)-s.x0
        kern = q if not ribben else max(delen(q.buffer(-inzet, join_style=2).union(q.intersection(box(wand-2*inzet-1, -9e3, 9e3, 9e3)))), key=lambda d: d.area)
        for a, e in plaatsen:
            d = []; d.append([mat, 1, round(a, 1), round(e, 1), rond(kern)])
            if ribben:
                w = (e-a)/(ribben*1.6-.6)
                for i in range(ribben): d.append([mat, 1, round(a+i*w*1.6, 1), round(a+i*w*1.6+w, 1), rond(q)])
            for cx, cy, r, kant in krul:
                g = LineString(spiraal_(cx-s.x0, s.H-cy, r*.9, kant)).buffer(r*.08, quad_segs=2).union(Point(cx-s.x0, s.H-cy).buffer(r*.17, quad_segs=4)); g = g if g.geom_type == 'Polygon' else max(g.geoms, key=lambda u: u.area)
                for u in zonder_gaten(g.intersection(q)):
                    if u.area > 1: d += [[mat, 1, round(a-1.8, 1), round(a+.5, 1), rond(u)], [mat, 1, round(e-.5, 1), round(e+1.8, 1), rond(u)]]
            s.los.append({'g': d} if len(d) > 1 else d[0])
            if sier:
                w = Bouw(); g = Gevel(w, s.H); g.sier(sier[0], sier[4] if len(sier) > 4 else 1, [a+1, sier[1], e-1, sier[2]], -(sier[3]-s.x0)); s.los += w.d
        return s

    def los_(s, doe):
        """Vrij werk op de voorkant (`doe` krijgt een Gevel; diepten vanaf x0) dat ook de hoek om gaat."""
        w = Bouw(); w.X = s.X; doe(Gevel(w, s.H, s.k)); s.los += w.d; return s

    def af(s, om=True):
        """Zet de consoles en het beeldhouwwerk ook op de zijkant."""
        i = len(s.b.d); s.b.d += s.los
        if om: omhoek(s.b, i, s.x0, s.D-2)


def loop(b, H, blad_, tekst, x0, x1, wand, diep=26, mat=N, orn=(), tand=(), rug=None):
    """Een lijst die recht doorloopt van x0 tot x1, met de doorsnede zichtbaar aan de einden; `wand` is het muurvlak in de doorsnede,
    `rug` de achterkant van onder naar boven als die niet recht is."""
    p = volg(blad_, tekst, 9999, 1); q = Polygon([*[(x-wand, H-y) for x, y in p], *([(x-wand, H-y) for x, y in pad(rug)] if rug else [(diep, H-p[-1][1]), (diep, H-p[0][1])])]).buffer(0)
    for d in zonder_gaten(q): b.d.append([mat, 1, round(x0, 1), round(x1, 1), rond(d)])
    w = Bouw(); w.X = x1; versier(w, H, p, orn); m = min(x for x, _ in p)
    for v, u in tand: blokjes(w, p, H, v, u)
    schuif3(w, 0, m-wand); b.d += w.d; return p


def wand_(b, H, vak, gaten=(), diep=26, mat=N, uit=0):
    Gevel(b, H).vlak(vak, uit, diep, mat, gaten)
