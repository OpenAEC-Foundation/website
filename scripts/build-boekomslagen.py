#!/usr/bin/env python3
"""Haalt voor de boeken buiten de reeks van Wattjes een tekening uit het boek zelf en maakt er een goudmasker van.

    python scripts/build-boekomslagen.py <map> && node scripts/build-boekomslagen.cjs <map>

K geeft per boek het blad, de uitsnede in delen van het blad en vlakken die leeg moeten (ook in delen).
Voor de Dordtse gevel is de bron een vooraanzicht van het 3D-model: <map>/gevel.png.
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

S = Path(sys.argv[1]); ALLEEN = sys.argv[2:]


def blad(boek, b):
    p = Path(f'data/leesboeken/bladen/{boek}/{b}.json'); j = json.loads(p.read_text(encoding='utf-8'))
    im = Image.new('L', j['s'], 255); im.paste(Image.open(p.with_suffix('.webp')).convert('L'), tuple(j['b'][:2])); return im


K = json.loads(Path(__file__).with_name('boekomslagen.json').read_text(encoding='utf-8'))
for boek, o in K.items():
    if ALLEEN and boek not in ALLEEN:
        continue
    if boek == 'nazari':
        im = np.asarray(Image.open(S/'gevel.png').convert('RGB')).astype(np.float32)
        h, w = im.shape[:2]; im = im[int(.09*h):int(.925*h), int(.37*w):int(.63*w)]
        rand = np.zeros(im.shape[:2])
        for k in range(3):
            g = ndimage.gaussian_filter(im[..., k], 1.1); rand = np.maximum(rand, np.hypot(ndimage.sobel(g, 0), ndimage.sobel(g, 1)))
        rood = np.clip((im[..., 0]-1.9*im[..., 1])/50, 0, 1)
        lijn = np.clip((rand-60)/190, 0, 1)
        a = np.maximum(lijn, .55*rood)
        im = Image.fromarray((255*(1-a)).astype('uint8')); wit, donker = 250, 40
    elif 'teken' in o:      # een schets uit het boek, te klein om uit te snijden: overgetrokken
        P = [q for l in o['teken'] for q in l]; x0, y0 = min(q[0] for q in P)-8, min(q[1] for q in P)-8
        im = Image.new('L', (2*(max(q[0] for q in P)-x0+8), 2*(max(q[1] for q in P)-y0+8)), 255)
        for l in o['teken']:
            ImageDraw.Draw(im).line([(2*(x-x0), 2*(y-y0)) for x, y in l], fill=0, width=7, joint='curve')
        wit, donker = 250, 40
    else:
        im = blad(boek, o['blad']); w, h = im.size
        for x0, y0, x1, y1 in o.get('leeg', []):
            ImageDraw.Draw(im).rectangle((x0*w, y0*h, x1*w, y1*h), fill=255)
        x0, y0, x1, y1 = o['uit']; im = im.crop([round(v) for v in (x0*w, y0*h, x1*w, y1*h)])
        if o.get('draai'):
            im = im.rotate(o['draai'], resample=Image.BICUBIC, fillcolor=255, expand=o['draai'] % 90 == 0)
        # Losse korrels weg, daarna strak om de tekening snijden.
        a = np.asarray(im).copy(); marks, n = ndimage.label(a < 190, np.ones((3, 3))); size = np.bincount(marks.ravel(), minlength=n+1)
        klein = (size < o.get('korrel', 5)); klein[0] = False; a[klein[marks]] = 255
        ys, xs = np.where(a < 170); im = Image.fromarray(a).crop((max(0, xs.min()-3), max(0, ys.min()-3), min(a.shape[1], xs.max()+4), min(a.shape[0], ys.max()+4)))
        z = max(1, round(1800/max(im.size))); im = im.resize((im.width*z, im.height*z), Image.LANCZOS).filter(ImageFilter.GaussianBlur(z*.35))
        v = np.asarray(im); wit, donker = o.get('wit', 228), np.percentile(v[v < 215], 20)
    v = np.asarray(im).astype(float); a = np.clip((wit-v)/(wit-donker)*o.get('sterk', 1.25), 0, 1)
    uit = np.zeros((*a.shape, 4), 'uint8'); uit[..., 3] = (a*255).astype('uint8'); Image.fromarray(uit).save(S/f'g-{boek}.png'); print(boek, im.size, round(float(donker)))
