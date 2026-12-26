"""Boetseren: een hoogteveld dat uit bollen, vlakken, strengen en groeven is opgebouwd (gezichten, dieren, bladeren)."""
import math

import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw

from basis import delen
from gevel import N
from scan import LETTERS


class Klei:
    """Een vak van de plaat in vakjes van `cel` mm; wat erop komt telt het hoogst, groeven gaan er weer uit."""
    def __init__(s, vak, cel=1.2):
        s.x0, s.y0, x1, y1 = vak; s.cel = cel; s.nx, s.ny = int((x1-s.x0)/cel)+2, int((y1-s.y0)/cel)+2; s.h = np.zeros((s.ny, s.nx))
        s.X, s.Y = np.meshgrid(s.x0+np.arange(s.nx)*cel, s.y0+np.arange(s.ny)*cel); s.binnen = np.ones_like(s.h, bool)

    def op(s, h): s.h = np.maximum(s.h, np.where(s.binnen, h, 0)); return s

    def masker(s, p):
        """Welke vakjes binnen een veelhoek liggen, en hoe ver van de rand."""
        k = 4; im = Image.new('1', (s.nx*k, s.ny*k)); d = ImageDraw.Draw(im)
        for v in delen(p):
            d.polygon([((x-s.x0)/s.cel*k+k/2, (y-s.y0)/s.cel*k+k/2) for x, y in v.exterior.coords], fill=1)
            for r in v.interiors: d.polygon([((x-s.x0)/s.cel*k+k/2, (y-s.y0)/s.cel*k+k/2) for x, y in r.coords], fill=0)
        a = np.asarray(im); f = nd.distance_transform_edt(np.pad(a, 1))[1:-1, 1:-1]*s.cel/k; return f[k//2::k, k//2::k]

    def beperk(s, p): s.binnen = s.masker(p) > 0; s.h = np.where(s.binnen, s.h, 0); return s

    def vorm(s, p, top, rand=6, basis=0, vloer=.6):
        """Een veelhoek die vanaf de rand over `rand` mm bol oploopt tot `top`."""
        d = s.masker(p); t = np.clip(d/rand, 0, 1); return s.op(np.where(d > 0, np.maximum(basis+(top-basis)*np.sqrt(1-(1-t)**2), vloer), 0))

    def bol(s, x, y, rx, ry, top, draai=0, basis=0, macht=.5):
        a = math.radians(draai); u = (s.X-x)*math.cos(a)+(s.Y-y)*math.sin(a); v = -(s.X-x)*math.sin(a)+(s.Y-y)*math.cos(a); q = 1-(u/rx)**2-(v/ry)**2
        return s.op(np.where(q > 0, basis+(top-basis)*np.clip(q, 0, 1)**macht, 0))

    def langs(s, weg):
        """Afstand tot een lijn en de plaats erop (0 aan het begin, 1 aan het eind)."""
        w = [tuple(p) for p in weg]; L = [0]
        for p, q in zip(w, w[1:]): L.append(L[-1]+math.dist(p, q))
        D = np.full_like(s.h, 1e9); T = np.zeros_like(s.h)
        for (ax, ay), (bx, by), l0, l1 in zip(w, w[1:], L, L[1:]):
            m = (l1-l0)**2 or 1e-9; t = np.clip(((s.X-ax)*(bx-ax)+(s.Y-ay)*(by-ay))/m, 0, 1); d = np.hypot(s.X-ax-t*(bx-ax), s.Y-ay-t*(by-ay)); k = d < D; D = np.where(k, d, D); T = np.where(k, (l0+t*(l1-l0))/(L[-1] or 1), T)
        return D, T

    def streng(s, weg, b, top, basis=0, eind=None, macht=.5):
        """Een ronde streng langs een lijn, `b` breed en aan het eind `eind` breed."""
        D, T = s.langs(weg); r = np.maximum((b+((b if eind is None else eind)-b)*T)/2, .1); q = 1-(D/r)**2; k = r*2/max(b, .1)
        return s.op(np.where(q > 0, basis+(top-basis)*np.clip(k, .25, 1.6)*np.clip(q, 0, 1)**macht, 0))

    def groef(s, weg, b, diep, vloer=.6, spits=1):
        D, T = s.langs(weg); r = b/2*(np.clip(np.minimum(T, 1-T)*6, .35, 1) if spits else 1); h = s.h-diep*np.clip(1-(D/r)**2, 0, 1); s.h = np.where(s.h > 0, np.maximum(h, np.minimum(vloer, s.h)), 0); return s

    def bult(s, x, y, rx, ry, d, draai=0):
        """Een zachte verhoging (of met een negatieve `d` een deuk) op wat er al staat."""
        a = math.radians(draai); u = ((s.X-x)*math.cos(a)+(s.Y-y)*math.sin(a))/rx; v = (-(s.X-x)*math.sin(a)+(s.Y-y)*math.cos(a))/ry
        s.h = np.where(s.h > 0, np.maximum(s.h+d*np.clip(1-u*u-v*v, 0, 1)**1.5, .6), 0); return s

    def rug(s, weg, b, d, eind=None):
        """Een zachte rug langs een lijn op wat er al staat, `b` breed en aan het eind `eind`."""
        D, T = s.langs(weg); r = (b+((b if eind is None else eind)-b)*T)/2; s.h = np.where(s.h > 0, np.maximum(s.h+d*np.clip(1-(D/r)**2, 0, 1)**1.5, .6), 0); return s

    def gezicht(s, cx, y0, y1, w, kijk=0, oog=.37, neus=.68, mond=.8):
        """De trekken van een gezicht op een al gevormde kop: haargrens y0, kin y1, halve breedte w; `kijk` schuift het midden (fractie van w)."""
        h = y1-y0; P = lambda x, y: (cx+(x+kijk*(1-x*x*.4))*w, y0+y*h)
        for e in (-1, 1):
            s.bult(*P(e*.42, oog), .34*w, .1*h, -.2*w).bult(*P(e*.42, oog+.005), .22*w, .055*h, .2*w).bult(*P(e*.52, .62), .4*w, .18*h, .08*w)
            s.rug([P(e*.16, oog-.05), P(e*.4, oog-.1), P(e*.74, oog-.045)], .16*w, .08*w).groef([P(e*.2, oog+.008), P(e*.32, oog-.03), P(e*.5, oog-.032), P(e*.66, oog)], .07*w, .07*w).groef([P(e*.24, oog+.02), P(e*.42, oog+.042), P(e*.62, oog+.015)], .05*w, .04*w)
        s.rug([P(0, oog-.12), P(0, oog), P(0, neus-.06)], .3*w, .3*w, .42*w).bult(*P(0, neus-.035), .19*w, .06*h, .16*w); [s.bult(*P(e*.17, neus-.015), .12*w, .035*h, .13*w) for e in (-1, 1)]; s.groef([P(-.26, neus+.02), P(0, neus+.028), P(.26, neus+.02)], .13*w, .08*w)
        s.bult(*P(0, mond-.02), .36*w, .035*h, .1*w).bult(*P(0, mond+.03), .3*w, .035*h, .1*w).groef([P(-.36, mond+.006), P(-.12, mond), P(0, mond+.006), P(.12, mond), P(.36, mond+.006)], .09*w, .09*w).groef([P(-.2, mond+.07), P(0, mond+.075), P(.2, mond+.07)], .16*w, .05*w); return s.bult(*P(0, .93), .3*w, .08*h, .12*w)

    def blad(s, weg, b, top, basis=0, nerf=1.2, breedst=.4, tand=0, n=5):
        """Een blad langs een lijn: spits aan beide einden, met een nerf en zo nodig ingesneden randen."""
        D, T = s.langs(weg); u = np.clip(T, 0, 1); f = np.where(u < breedst, np.sin(math.pi/2*np.clip(u/breedst, 0, 1))**.7, np.cos(math.pi/2*np.clip((u-breedst)/(1-breedst), 0, 1))**.8)
        r = np.maximum(b/2*f*(1-tand*(.5+.5*np.cos(2*math.pi*n*u))), .05); q = 1-(D/r)**2; h = basis+(top-basis)*(.35+.65*f)*np.clip(q, 0, 1)**.5-nerf*np.clip(1-(D/(b*.09))**2, 0, 1)
        return s.op(np.where(q > 0, np.maximum(h, basis), 0))

    def klaar(s, g, uit=0, mat=N, glad=.6, drager=None, effen=1, steil=4, vloeiend=0):
        """Zet het veld op het vlak `uit` voor de muur, of op een gebogen voorkant: `drager` = [(uit, y), ...] van boven naar beneden. De rand loopt altijd schuin af, `steil` keer zo hoog als breed; `effen` haalt de trapjes eruit, `vloeiend` maakt de omtrek rond."""
        a = s.h > 0; s.h = np.minimum(s.h, 1+steil*(nd.distance_transform_edt(np.pad(a, 1))[1:-1, 1:-1]-.5)*s.cel); h = np.where(a, np.maximum(nd.gaussian_filter(s.h, glad), .35), 0) if glad else s.h; top = float(h.max())
        if top <= 0: return
        rij, kol = np.any(a, 1).nonzero()[0], np.any(a, 0).nonzero()[0]; y0, y1, x0, x1 = max(rij[0]-1, 0), min(rij[-1]+2, s.ny), max(kol[0]-1, 0), min(kol[-1]+2, s.nx); h = h[y0:y1, x0:x1]
        t = ''.join(LETTERS[int(v)] for v in np.where(h > 0, np.clip(np.round(h/top*63), 1, 63), 0).ravel())
        g.b.d.append([mat, 10, round(float(s.x0+x0*s.cel), 2), round(float(g.H-s.y0-y0*s.cel), 2), [s.cel, int(h.shape[1]), round(-uit, 2), round(top, 2), effen, *([vloeiend] if vloeiend else [])], t, *([] if drager is None else [[round(float(v), 1) for v in np.interp(s.y0+(y0+np.arange(h.shape[0]))*s.cel, [y for _, y in drager], [u for u, _ in drager])]])])
