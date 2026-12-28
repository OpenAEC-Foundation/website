"""Hulp bij het natekenen van een figuur uit een boek.

    python scripts/boektekening-hulp.py kijk <deel> <figuur> <uit.png> [x0 y0 x1 y1]
    python scripts/boektekening-hulp.py pas <deel> <bron.txt>
    python scripts/boektekening-hulp.py meet <deel> <bron.txt> <uit.png> [x0 y0 x1 y1]

kijk: de scan vergroot, met een maatraster in beeldpunten van de scan.
pas:  schuift rechte lijnen op de inkt (hooguit 1,5 beeldpunt) en houdt hoeken gesloten;
      bijna waterpasse en loodrechte lijnen worden zuiver recht.
meet: legt de natekening over de scan. Grijs is scan, rood is getekend, blauw is inkt die
      nog ontbreekt; drukt af welk deel van de inkt getekend is en welk deel van de lijnen op inkt ligt.
De bron heeft vergroting 1 (`maat <breedte> <hoogte> 1`).
"""
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HIER = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('ifccad', HIER/'build-boekifccad.py'); ifc = importlib.util.module_from_spec(spec); spec.loader.exec_module(ifc)


def scan(deel, figuur):
    blad = ifc.DATA/'bladen'/f'wattjes-{deel}'/f'{figuur[:4]}.json'; d = json.loads(blad.read_text(encoding='utf-8'))
    x, y, w, h = next((round(v) for v in f[1:]) for f in d['f'] if f[0] == figuur+'.svg')
    vel = Image.new('L', d['s'], 255); vel.paste(Image.open(blad.with_suffix('.webp')).convert('L'), tuple(d['b'][:2]))
    return vel.crop((x, y, x+w, y+h))


def raster(im, vak, uit):
    x0, y0, x1, y1 = vak; z = min(8, max(2, int(1500/max(x1-x0, y1-y0)))); im = im.crop(vak).resize(((x1-x0)*z, (y1-y0)*z), Image.LANCZOS).convert('RGB')
    stap = next(s for s in (5, 10, 20, 50, 100) if s*z >= 50); vel = Image.new('RGB', (im.width+40, im.height+18), 'white'); vel.paste(im, (40, 18)); d = ImageDraw.Draw(vel, 'RGBA')
    for x in range(-(-x0//stap)*stap, x1+1, stap):
        d.line([(40+(x-x0)*z, 18), (40+(x-x0)*z, vel.height)], (0, 120, 255, 70)); d.text((30+(x-x0)*z, 3), str(x), (0, 80, 200))
    for y in range(-(-y0//stap)*stap, y1+1, stap):
        d.line([(40, 18+(y-y0)*z), (vel.width, 18+(y-y0)*z)], (0, 120, 255, 70)); d.text((4, 12+(y-y0)*z), str(y), (0, 80, 200))
    vel.save(uit); print(uit, vel.size, 'vergroting', z)


def teken(items, maat, z=2):
    """Lijnen en gevulde of beschreven vlakken als twee maskers, z keer vergroot."""
    lijn, vlak = (Image.new('L', (maat[0]*z, maat[1]*z), 0) for _ in 'ab'); dl, dv = ImageDraw.Draw(lijn), ImageDraw.Draw(vlak); q = lambda p: [(a*z, b*z) for a, b in p]
    for laag, k, p, extra, par, _ in items:
        if k == 't':
            h = par[0]; b = .32*h*len(extra); t = math.radians(par[1] if len(par) > 1 else 0); c, s = math.cos(t), math.sin(t)
            dv.polygon(q([(p[0]+u*c-v*s, p[1]-u*s-v*c) for u, v in ((-b, -.3*h), (b, -.3*h), (b, h), (-b, h))]), 255)
        elif k == 'c':
            v = [(p[0]-p[2])*z, (p[1]-p[2])*z, (p[0]+p[2])*z, (p[1]+p[2])*z]
            dv.ellipse(v, 255) if laag in ('arcering', 'vlak') else dl.ellipse(v, outline=255, width=z)
        elif k == 'p':
            t = math.radians(p[2]); dv.polygon(q([(p[0]+1.5*math.cos(t), p[1]-1.5*math.sin(t))]+[(p[0]-7*math.cos(t)+s*3*math.sin(t), p[1]+7*math.sin(t)+s*3*math.cos(t)) for s in (1, -1)]), 255)
        elif k == 'b':
            (cx, cy), r, s, w = ifc.boog(*p); n = max(6, int(abs(w)*r/2)); dl.line(q([(cx+r*math.cos(s+w*i/n), cy+r*math.sin(s+w*i/n)) for i in range(n+1)]), 255, z)
        elif laag in ('arcering', 'vlak'):
            dv.polygon(q(p), 255)
            for g in extra: dv.polygon(q(g), 0)
        else:
            dl.line(q(p+[p[0]] if k == 'v' else p), 255, z)
    return lijn, vlak


def meet(im, items, vak, uit):
    z = 2; lijn, vlak = teken(items, im.size, z); inkt = np.asarray(im.resize((im.width*z, im.height*z), Image.BICUBIC)) < 150
    licht = np.asarray(im.resize((im.width*z, im.height*z), Image.BICUBIC)) < 205
    ruim = lambda m, n: np.asarray(m.filter(ImageFilter.MaxFilter(n))) > 0
    l = np.asarray(lijn) > 0; mist = inkt & ~ruim(lijn, 9) & ~ruim(vlak, 5); los = l & ~ruim(Image.fromarray((licht*255).astype('uint8')), 9)
    buiten = inkt & ~ruim(vlak, 5)
    print(f'inkt getekend {100-100*mist.sum()/max(1, buiten.sum()):.0f}% (buiten arcering en tekst), lijnen op inkt {100-100*los.sum()/max(1, l.sum()):.0f}%, {len(items)} objecten')
    v = np.stack([np.asarray(im.resize((im.width*z, im.height*z), Image.BICUBIC)).astype(float)*.5+127]*3, -1); v[np.asarray(vlak) > 0] = v[np.asarray(vlak) > 0]*.8+np.array([255, 190, 60])*.2
    v[mist] = (0, 60, 255); v[l] = (230, 0, 0); x0, y0, x1, y1 = vak; f = min(6, max(2, int(1500/max(x1-x0, y1-y0))))
    Image.fromarray(v.astype('uint8')).crop([c*z for c in vak]).resize(((x1-x0)*f, (y1-y0)*f), Image.LANCZOS).save(uit)


def pas(im, bron):
    """Zoek per recht lijnstuk de beste evenwijdige of iets gedraaide ligging op de inkt."""
    donker = 1-np.asarray(im.filter(ImageFilter.GaussianBlur(.6))).astype(float)/255; H, W = donker.shape; schuif = np.arange(-1.5, 1.51, .5)
    def stuk(a, b):
        a, b = np.array(a, float), np.array(b, float); n = np.hypot(*(b-a))
        if n < 6: return None
        dw = np.array([-(b-a)[1], (b-a)[0]])/n; t = np.linspace(.04, .96, max(8, int(n)))[:, None]; best = None
        for i in schuif:
            for j in schuif:
                if abs(i-j) > max(.5, n/15): continue
                p = a+dw*i+t*(b-a+dw*(j-i)); x, y = np.clip(p[:, 0].round().astype(int), 0, W-1), np.clip(p[:, 1].round().astype(int), 0, H-1)
                s = donker[y, x].mean()-.012*(abs(i)+abs(j))
                if best is None or s > best[0]: best = (s, a+dw*i, b+dw*j)
        return best[1:] if best[0] > .3 else None
    def snij(p, q):
        (a, b), (c, d) = p, q; u, v = b-a, d-c; k = u[0]*v[1]-u[1]*v[0]
        return None if abs(k) < .17*np.hypot(*u)*np.hypot(*v) else a+u*((c-a)[0]*v[1]-(c-a)[1]*v[0])/k
    nieuw = {}; regels = bron.read_text(encoding='utf-8').splitlines(); laag = ''; werk = []
    for nr, r in enumerate(regels):
        w = r.split()
        if not w or w[0][0] == '#': continue
        if w[0] in ifc.LAAG: laag = w[0]; continue
        if w[0] not in 'lvr' or laag in ('arcering', 'vlak') or '/' in w: continue
        n = [float(x) for x in w[1:]]
        if w[0] == 'r': a, b, c, d = n; n = [a, b, c, b, c, d, a, d]
        p = [tuple(n[i:i+2]) for i in range(0, len(n), 2)]; dicht = w[0] != 'l'; m = len(p); st = [stuk(p[i], p[(i+1) % m]) for i in range(m if dicht else m-1)]; werk.append((nr, 'v' if dicht else 'l', p))
        for i in range(m):
            v, h = (st[i-1] if i or dicht else None), (st[i] if i < len(st) else None); o = np.array(p[i])
            c = snij(v, h) if v and h else None
            if c is None: c = np.mean([k for k in (v and v[1], h and h[0]) if k is not None], 0) if v or h else None
            if c is not None and np.hypot(*(c-o)) < 5: nieuw.setdefault(p[i], []).append((2 if v and h else 1, c))
    # Punten die in de bron samenvallen, blijven samenvallen; ook in arceringen.
    plek = {k: np.average([c for _, c in v], 0, [g for g, _ in v]) for k, v in nieuw.items()}
    # Bijna waterpasse en bijna loodrechte lijnen worden zuiver recht: hun punten delen een x of y.
    for as_ in (0, 1):
        baas = {}
        def top(q):
            while baas.setdefault(q, q) != q: q = baas[q]
            return q
        for _, k, p in werk:
            for q, r in list(zip(p, p[1:]))+([(p[-1], p[0])] if k == 'v' else []):
                u, v = np.array(plek.get(q, q), float), np.array(plek.get(r, r), float); d = np.abs(v-u)
                if d[1-as_] > 15 and d[as_] < min(1.5, .025*d[1-as_]+.6): baas[top(q)] = top(r)
        groep = {}
        for q in list(baas): groep.setdefault(top(q), []).append(q)
        for punten in groep.values():
            m = np.median([plek.get(q, q)[as_] for q in punten])
            for q in punten:
                n = np.array(plek.get(q, q), float); n[as_] = m; plek[q] = n
    ga = lambda q: '{:g} {:g}'.format(*(round(float(c), 1) for c in plek.get(tuple(q), q)))
    vast = {nr: (k, p) for nr, k, p in werk}
    for nr, r in enumerate(regels):
        w = r.split()
        if nr in vast: regels[nr] = vast[nr][0]+' '+' '.join(ga(q) for q in vast[nr][1])
        elif w and w[0] == 'r': a, b, c, d = map(float, w[1:]); regels[nr] = 'v '+' '.join(ga(q) for q in ((a, b), (c, b), (c, d), (a, d)))
        elif w and w[0] == 'v': regels[nr] = 'v '+' / '.join(' '.join(ga(g[i:i+2]) for i in range(0, len(g), 2)) for g in ([float(x) for x in s.split()] for s in ' '.join(w[1:]).split('/')))
    bron.write_text('\n'.join(regels)+'\n', encoding='utf-8', newline='\n'); print('aangepast:', len(plek), 'punten')


if __name__ == '__main__':
    wat, deel, wie = sys.argv[1:4]; bron = Path(wie); im = scan(deel, bron.stem if wat != 'kijk' else wie)
    vak = [int(v) for v in sys.argv[5:9]] or [0, 0, *im.size]; vak = [max(0, vak[0]), max(0, vak[1]), min(im.width, vak[2]), min(im.height, vak[3])]
    if wat == 'kijk':
        print('maat', *im.size, 1); raster(im, vak, sys.argv[4])
    elif wat == 'pas':
        pas(im, bron)
    else:
        W, H, K, items = ifc.lees(bron); assert K == 1 and (W, H) == im.size, f'eerste regel moet zijn: maat {im.width} {im.height} 1'; meet(im, items, vak, sys.argv[4])
