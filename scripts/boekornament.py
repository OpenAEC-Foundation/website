"""Versiering van lijsten en friezen als vormen: `motief(soort, vak, n)` geeft veelhoeken die `n` keer in het vak passen.

Coordinaten als in de tekening, met y naar beneden. De vormen zijn geconstrueerd, niet overgetrokken.
"""
import math
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union


def lijn(p, d):
    return LineString(p).buffer(d/2, quad_segs=3, cap_style=2, join_style=1)


def spiraal(x, y, r, slag=1.6, begin=0., kant=1, n=26):
    return [(x+r*(1-.86*i/n)*math.cos(begin+kant*2*math.pi*slag*i/n), y+r*(1-.86*i/n)*math.sin(begin+kant*2*math.pi*slag*i/n)) for i in range(n+1)]


def ellips(x, y, a, b, n=20):
    return Polygon([(x+a*math.cos(2*math.pi*i/n), y+b*math.sin(2*math.pi*i/n)) for i in range(n)])


def druppel(x, y, l, d, hoek):
    """Een bloemblad met de punt op (x, y), lengte l en dikte d, in richting `hoek`."""
    q = [(l*t, d/2*math.sin(math.pi*t**.8)*1.0) for t in (i/9 for i in range(10))]; p = Polygon(q+[(u, -v) for u, v in q[-2:0:-1]])
    return affinity.translate(affinity.rotate(p, math.degrees(hoek), origin=(0, 0)), x, y)


# Elk motief staat in een vak van breedte w en hoogte 1 (y van 0 boven tot 1 onder).
def _meander(w):
    u = w/7; h = 1/6; return [lijn([(0, 1-h/2), (u*6, 1-h/2), (u*6, h/2), (u*1.5, h/2), (u*1.5, .62), (u*3.9, .62)], h*.62), lijn([(u*6, 1-h/2), (w, 1-h/2)], h*.62)]


def _vlecht(w):
    r = .36; g = [LineString([(w*i/16, .5+s*r*math.cos(2*math.pi*i/16)) for i in range(17)]).buffer(.075, quad_segs=3, cap_style=2) for s in (1, -1)]
    return [unary_union(g), ellips(w/2, .5, .12, .12), ellips(0, .5, .12, .12).intersection(box(0, 0, w, 1)), ellips(w, .5, .12, .12).intersection(box(0, 0, w, 1))]


def _ranken(w):
    r = min(w*.36, .36); steel = LineString([(0, .86), (w*.12, .84), (w/2-r*.98, .62), (w/2-r, .5)]).buffer(.05, quad_segs=3)
    return [unary_union([steel, lijn(spiraal(w/2, .5, r, 1.7, math.pi, 1), .1), ellips(w/2, .5, .09, .09), LineString([(w*.12, .84), (w*.6, .9), (w, .86)]).buffer(.045, quad_segs=3)]), druppel(w*.8, .82, min(.4, w*.4), .16, -math.pi*.42)]


def _blad(w):
    helft = [(0, 1), (.10, .98), (.30, .93), (.24, .84), (.42, .74), (.33, .65), (.47, .52), (.37, .44), (.44, .30), (.33, .26), (.30, .12), (.14, .10), (0, 0)]
    p = Polygon([(w/2+x*w, y) for x, y in helft]+[(w/2-x*w, y) for x, y in helft[-2:0:-1]]); nerf = [lijn([(w/2, .97), (w/2, .16)], .05)]
    nerf += [lijn([(w/2, y+.12), (w/2+k*w*.3, y-.02)], .035) for y in (.78, .56, .34) for k in (1, -1)]
    return [p.difference(unary_union(nerf))]


def _lelie(w):
    s = min(w, 1); m = w/2; zij = [LineString([(m+k*.05*s, .70), (m+k*.09*s, .46), (m+k*.2*s, .32), (m+k*.33*s, .34), (m+k*.37*s, .46), (m+k*.30*s, .52)]).buffer(.045*s, quad_segs=3) for k in (1, -1)]
    voet = [LineString([(m+k*.05*s, .80), (m+k*.14*s, .92), (m+k*.24*s, .88)]).buffer(.04*s, quad_segs=3) for k in (1, -1)]
    return [unary_union([druppel(m, .72, .68, .2*s, -math.pi/2), *zij]), box(m-.17*s, .705, m+.17*s, .775), unary_union([druppel(m, .8, .2, .11*s, math.pi/2), *voet])]


def _rozet(w):
    r = min(w, 1)/2; k = [druppel(w/2+r*.2*math.cos(a), .5+r*.2*math.sin(a), r*.52, r*.36, a) for a in (2*math.pi*i/8 for i in range(8))]
    return [ellips(w/2, .5, r*.98, r*.98, 32).difference(ellips(w/2, .5, r*.82, r*.82, 32)), ellips(w/2, .5, r*.17, r*.17), *k]


def _eieren(w):
    ei = Polygon([(w/2+w*.25*math.sin(t)*(1-.18*math.cos(t)), .44-.44*math.cos(t)) for t in (2*math.pi*i/22 for i in range(22))]); schil = ei.buffer(w*.17, quad_segs=4).difference(ei.buffer(w*.08, quad_segs=4)).intersection(box(0, 0, w, 1))
    return [ei.intersection(box(0, 0, w, 1)), schil, Polygon([(0, .1), (w*.05, .1), (w*.02, 1), (0, 1)]), Polygon([(w, .1), (w*.95, .1), (w*.98, 1), (w, 1)])]


def _groef(w):
    r = w*.32; g = unary_union([box(w/2-r, r, w/2+r, 1-r), ellips(w/2, r, r, r), ellips(w/2, 1-r, r, r)]); return [box(0, 0, w, 1).difference(g)]


MOTIEF = {'meander': _meander, 'vlecht': _vlecht, 'ranken': _ranken, 'blad': _blad, 'lelie': _lelie, 'rozet': _rozet, 'eieren': _eieren, 'groef': _groef,
          'ring': lambda w: [ellips(w/2, .5, .5, .5, 40).difference(ellips(w/2, .5, .44, .44, 40))],
          'touw': lambda w: [Polygon([(w*.1, 1), (w*.4, 1), (w*.9, 0), (w*.6, 0)])],
          'ruit': lambda w: [Polygon([(w/2, .08), (w*.93, .5), (w/2, .92), (w*.07, .5)]), *[Polygon([(x, y), (x+k*w*.42, y), (x, y+j*.42)]) for x, k in ((0, 1), (w, -1)) for y, j in ((.02, 1), (.98, -1))]],
          'schub': lambda w: [Polygon([(0, .5), (w*.45, .06), (w*.96, .06), (w*.5, .47)]), Polygon([(0, .53), (w*.45, .94), (w*.96, .94), (w*.5, .53)])],
          'hond': lambda w: [unary_union([lijn([(0, .93), (w, .93)], .14), LineString([(0, .9), (w*.22, .82), (w*.34, .55)]).buffer(.07, quad_segs=3), lijn(spiraal(w*.62, .42, min(w*.34, .34), 1.3, math.pi, 1), .13)])],
          'kraal': lambda w: [ellips(w*.36, .5, w*.33, .46), ellips(w*.79, .5, w*.07, .46), ellips(w*.94, .5, w*.06, .46)],
          'punt': lambda w: [Polygon([(w*.05, 0), (w*.95, 0), (w/2, 1)])],
          'schubben': lambda w: [],
          'pijl': lambda w: [Polygon([(w*.05, 0), (w*.4, 0), (w*.95, .5), (w*.4, 1), (w*.05, 1), (w*.6, .5)])],
          'kelk': lambda w: [unary_union([lijn([(w*.10+k*w*.8, .16), (w*.16+k*w*.68, .30), (w*.24+k*w*.52, .62), (w*.36+k*w*.28, .86), (w*.5, .92)], .05) for k in (0, 1)]+[lijn(spiraal(w*(.10+k*.8)+(.12 if not k else -.12), .16, .13, 1.4, math.pi if not k else 0, 1 if not k else -1), .045) for k in (0, 1)]),
                             druppel(w*.5, .8, .62, .22, -math.pi/2), *[druppel(w*.5+k*.05, .8, .5, .17, -math.pi/2+k*.7) for k in (1, -1)]]}


def motief(soort, vak, n=1):
    x0, y0, x1, y1 = vak; h = y1-y0
    if soort == 'lijst':                                               # een smalle rand om het vak
        return [box(x0, y0, x1, y1).difference(box(x0+3.5, y0+3.5, x1-3.5, y1-3.5))]
    w = (x1-x0)/n/h; uit = []
    for i in range(n):
        for q in MOTIEF[soort](w):
            q = affinity.translate(affinity.scale(q, h, h, origin=(0, 0)), x0+i*w*h, y0).intersection(box(x0, y0, x1, y1)).buffer(0)
            uit += [g for g in getattr(q, 'geoms', [q]) if g.geom_type == 'Polygon' and g.area > 1.5]
    return uit


# Wat bol hoort te zijn: per motief de bolle stukken (x, y, halve breedte, halve hoogte op, neer, draaiing, bolling) in een vak van
# breedte w en hoogte 1 (met een achtste getal: spits), en welke vlakken van MOTIEF daarvoor vervallen.
def _bolblad(w):
    r = [(w/2+k*w*.24*(1-.4*t), .86-.62*t, w*.13, w*.2*(1-.35*t), w*.26*(1-.35*t), k*(58-22*t), w*.12, .6) for t in (0, .33, .66, 1) for k in (1, -1)]
    return r+[(w/2, .5, w*.07, .44, .46, 0, w*.17, .5), (w/2, .12, w*.2, .1, .13, 0, w*.2, 0)]


def _bollelie(w):
    s = min(w, 1); m = w/2; return [(m, .4, s*.1, .36, .3, 0, s*.11, 1)]+[(m+k*s*.2, .44, s*.07, .24, .22, k*34, s*.08, .7) for k in (1, -1)]+[(m, .74, s*.2, .05, .05, 0, s*.07, 0), (m, .88, s*.055, .1, .1, 0, s*.07, .8)]+[(m+k*s*.13, .87, s*.05, .09, .09, k*-60, s*.06, .8) for k in (1, -1)]


BOL = {'schubben': (lambda w: [(w*(.5 if r % 2 else 0), .02+.33*r, w*.5, .1, .36, 0, .2-.03*r) for r in (2, 1, 0)], lambda i: True), 'blad': (_bolblad, lambda i: True), 'lelie': (_bollelie, lambda i: True), 'kraal': (lambda w: [(w*.36, .5, w*.33, .46, .46, 0, min(w*.33, .46)), (w*.79, .5, w*.07, .46, .46, 0, .34), (w*.94, .5, w*.06, .46, .46, 0, .34)], lambda i: True),
       'eieren': (lambda w: [(w/2, .5, w*.25, .5, .38, 0, w*.24)], lambda i: i == 0),
       'rozet': (lambda w: [(w/2+min(w, 1)*.23*math.cos(a), .5+min(w, 1)*.23*math.sin(a), min(w, 1)*.085, min(w, 1)*.13, min(w, 1)*.13, 90-math.degrees(a), min(w, 1)*.075) for a in (2*math.pi*i/8 for i in range(8))]+[(w/2, .5, min(w, 1)*.085, min(w, 1)*.085, min(w, 1)*.085, 0, min(w, 1)*.09)], lambda i: i > 0),
       'vlecht': (lambda w: [(w/2, .5, .12, .12, .12, 0, .12), (0, .5, .12, .12, .12, 0, .12)], lambda i: i > 0)}


def bolmotief(soort, vak, n=1):
    """Het motief als (platte vlakken, bolle stukken) in de maten van het vak."""
    if soort not in BOL: return motief(soort, vak, n), []
    x0, y0, x1, y1 = vak; h = y1-y0; w = (x1-x0)/n/h; f, weg = BOL[soort]; plat = []
    for i in range(n):
        for j, q in enumerate(MOTIEF[soort](w)):
            if not weg(j):
                q = affinity.translate(affinity.scale(q, h, h, origin=(0, 0)), x0+i*w*h, y0).intersection(box(x0, y0, x1, y1)).buffer(0); plat += [g for g in getattr(q, 'geoms', [q]) if g.geom_type == 'Polygon' and g.area > 1.5]
    return plat, [(x0+(i*w+x)*h, y0+y*h, a*h, o*h, u*h, -d if len(r) else d, b*h, *r) for i in range(n) for x, y, a, o, u, d, b, *r in f(w)]
