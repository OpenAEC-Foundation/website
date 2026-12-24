"""Bouw een boek na, blad voor blad zoals het gedrukt is: echte tekst op de
oorspronkelijke plaats, de scan voor al het andere, en elke tekening ook als vector.

    python scripts/build-boekopmaak.py 4 <werkmap>          (Wattjes deel 4)
    python scripts/build-boekopmaak.py zwiers <werkmap>     (een ander boek)

De werkmap bevat per deel `w<n>/p/<blad>.png` (losse bladen), `w<n>/o/<blad>.json`
(regels met plaats) en `svg<n>/<scan>.svg` (vectoren uit de openbare release).
Zonder die vectoren zoekt het script de tekeningen in de scan zelf.
Uitvoer in data/leesboeken: opmaak/wattjes-<n>.json (inhoud per blad), bladen/wattjes-<n>/
(ondergrond en woorden met plaats). Draai daarna build-boektekeningen.py voor de vectoren.
Handmatige aanvullingen staan in scripts/boekopmaak-correcties.json.
"""
import json, re, shutil, sys, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).parent))
import boekfiguren as bf
import boekblad as bb
import boektekst as bt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data/leesboeken'
VOL, WORK = sys.argv[1], Path(sys.argv[2])
ID = f'wattjes-{VOL}' if VOL.isdigit() else VOL
BLADEN = DATA/'bladen'/ID
BOOK = json.loads((DATA/f'{ID}.json').read_text(encoding='utf-8'))
FIX = json.loads((ROOT/'scripts/boekopmaak-correcties.json').read_text(encoding='utf-8')).get(ID, {})
HEADS = {re.sub(r'[^A-Z]', '', re.sub(r'^§\s*\d+\*?\s*', '', t[1]).upper()) for t in BOOK['toc']}
HEADS = {h for h in HEADS if len(h) > 4}
TITLES = {}
for at, title, level in BOOK['toc']:
    TITLES.setdefault(BOOK['pages'][at]['id'], []).append((title, level))
# Hoe het boek zijn figuren nummert: doorlopend (standaard), 'punt' (13.03.07),
# 'letter' (A-12) of 'los' (elke paragraaf begint opnieuw).
NUMMERS = FIX.get('nummers')
bb.INKT, bb.RUIM = FIX.get('inkt', bb.INKT), bool(FIX.get('ruim'))
bf.FORMULES = bb.FORMULES = bool(FIX.get('formules')); bb.STREEP = FIX.get('streep', bb.STREEP)
bb.MARGE = tuple(FIX.get('marge', bb.MARGE))
bb.UITLOOP, bb.UITLOPERS = bool(FIX.get('uitloop')), {k for k, v in FIX.items() if isinstance(v, dict) and v.get('uitloop')}
PATROON = {'punt': re.compile(r'\b\d{1,2}\.\d\d\.\d\d\b'), 'letter': re.compile(r'\b[A-H]-\d{1,3}[a-z]?\b')}
VOCAB = None
VECTOR = (WORK/f'svg{VOL}').is_dir()


def start(vocab):
    global VOCAB
    VOCAB = vocab


def lines_of(page, size):
    ls = bf.ocr_lines(WORK/f"w{VOL}/o/{page['id']}.json", size)
    if bb.RUIM:
        bb.kapitaal(ls, straight(page))
        for l in ls:
            for oud, nieuw in FIX.get('woorden', {}).items():
                for w in l['words']:
                    if str(w[0]).strip('„“.,;:()') == oud:
                        w[0] = str(w[0]).replace(oud, nieuw); l['text'] = re.sub(rf'\b{oud}\b', nieuw, l['text'])
    return bf.classify(ls, page, HEADS, size[1])


def straight(page):
    im = Image.open(WORK/f"w{VOL}/p/{page['id']}.png").convert('L')
    angle = bf.tilt(WORK/f"w{VOL}/o/{page['id']}.json")
    return im.rotate(angle, resample=Image.BICUBIC, fillcolor=255) if angle else im


def is_photo(gray, box):
    g = gray[int(box[1]):int(box[3])+1, int(box[0]):int(box[2])+1].astype(float)
    if g.size < 900:
        return False
    n = g/np.percentile(g, 92)
    tone = (ndimage.maximum_filter(n, 7) < .86) & (ndimage.minimum_filter(n, 7) > .12)
    return tone.mean() > .16


def binding(page):
    """De linnen band van het boek: in kleur, zonder de donkere rand van de scanner."""
    im = Image.open(WORK/f"w{VOL}/p/{page['id']}.png").convert('RGB')
    w, h = im.size
    if page['id'] == FIX.get('omslag'):     # papieren omslag: het hele blad
        im = im.crop((round(.02*w), round(.005*h), round(.98*w), round(.97*h)))
    elif np.median(np.asarray(im.convert('L'))) > 110:
        return None
    else:
        im = im.crop((round(.038*w), round(.007*h), round(.995*w), round(.905*h)))
    im.save(BLADEN/f"{page['id']}.webp", quality=72, method=6)
    data = {'s': list(im.size), 't': [], 'f': [], 'b': [0, 0, *im.size]}
    (BLADEN/f"{page['id']}.json").write_text(json.dumps(data, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    return im.size


def vlekken(im, ocr):
    """Losse vormen op het blad zelf, voor boeken zonder vectorscan."""
    a = bb.ground(im); H, W = a.shape
    regels = [[l] if l and not isinstance(l[0], list) else l for l in json.loads(ocr.read_text(encoding='utf-8'))['lines']]
    breed = [(l[0][1], l[-1][1]+l[-1][3]) for l in regels if l and l[-1][1]+l[-1][3]-l[0][1] > .4*W]
    links, rechts = (np.percentile([b[0] for b in breed], 10)-.05*W, np.percentile([b[1] for b in breed], 90)+.05*W) if len(breed) > 9 else (-1, W+1)
    marks, n = ndimage.label(a < .6, structure=np.ones((3, 3))); size = np.bincount(marks.ravel(), minlength=n+1); out = []
    for i, s in enumerate(ndimage.find_objects(marks), 1):
        y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
        edge = (x0 < 3 or y0 < 3 or x1 > W-3 or y1 > H-3)
        if size[i] < 4 or x1 < links or x0 > rechts or edge and min((x1-x0)/W, (y1-y0)/H) < .035 and (size[i] > 400 or max((x1-x0)/W, (y1-y0)/H) > .2):      # rand van de scanner
            continue
        out.append(((x0, y0, x1, y1), (), None))
    return out


def papiervlak(g, grens=.62, rand=3):
    """Alleen het papier zelf: buiten het blad en langs de rug is de scan donker."""
    H, W = g.shape
    licht = ndimage.maximum_filter(g, 21)[::10, ::10]; licht = ndimage.gaussian_filter(licht, 2)
    marks, n = ndimage.label(licht > grens*np.median(licht)); groot = np.argmax(np.bincount(marks.ravel())[1:])+1
    blad = ndimage.binary_erosion(np.pad(ndimage.binary_fill_holes(marks == groot), 1), iterations=rand)[1:-1, 1:-1]
    return blad[np.minimum(np.arange(H)//10, blad.shape[0]-1)][:, np.minimum(np.arange(W)//10, blad.shape[1]-1)]


def zonder_rand(im):
    """Reken de schaduw langs de rug weg en maak alles buiten het papier leeg, zonder letters te raken."""
    g = np.asarray(im).astype(np.float32); blad = papiervlak(g, .5, 1)
    if blad.mean() < .5:
        return im
    wit = float(np.median(g)); klein = np.where(blad, g, 0)[::3, ::3]
    # Sluiten met een venster groter dan een letter laat alleen het papier over; dikke tekening blijft donker.
    papier = ndimage.gaussian_filter(ndimage.grey_closing(klein, 15), 3)
    papier = np.repeat(np.repeat(papier, 3, 0), 3, 1)[:g.shape[0], :g.shape[1]]
    rand = np.ones_like(g); b = g.shape[1]//6; rand[:, b:-b] = 0; rand = ndimage.uniform_filter1d(rand, 41, axis=1)
    vlak = g*wit/np.clip(papier, .42*wit, wit)
    # In de buitenste strook is wat na het sluiten nog donker is de tafel of de rug.
    strook = np.ones(g.shape, bool); k, m = g.shape[0]//16, g.shape[1]//22; strook[k:-k, m:-m] = False
    blad = blad & ~(strook & (ndimage.minimum_filter(papier, 9) < .55*wit))
    uit = np.where(blad, np.minimum(255, g*(1-rand)+vlak*rand), wit)
    # Restjes tafel of rug: lange donkere vormen die aan de rand of aan het weggehaalde deel vastzitten.
    buiten = ~blad; buiten[:4] = buiten[-4:] = True; buiten[:, :4] = buiten[:, -4:] = True
    # Een wortelteken of streep vlak bij de rand blijft staan: korte vormen gaan alleen weg als ze er echt aan vastzitten.
    vast = ndimage.binary_dilation(buiten, iterations=2); buiten = ndimage.binary_dilation(buiten, iterations=6); ruim = np.ones(g.shape, bool); ruim[2*k:-2*k, 2*m:-2*m] = False
    marks, n = ndimage.label(uit < .8*wit, np.ones((3, 3)))
    if n:
        raakt, echt = np.unique(marks[buiten & (marks > 0)]), set(np.unique(marks[vast]).tolist()); vakken = ndimage.find_objects(marks); weg = np.zeros(n+1, bool)
        for q in raakt:
            y, x = vakken[q-1]; deel = marks[y, x] == q
            weg[q] = max(y.stop-y.start, x.stop-x.start) > (45 if q in echt else 110) and (deel & ruim[y, x]).sum() > .8*deel.sum()
        uit[ndimage.binary_dilation(weg[marks], iterations=4)] = wit
    return Image.fromarray(uit.astype('uint8'))


def plaat(p, im):
    """Een prentenboek: het hele blad is een tekening. Tekstbladen blijven scan, lege bladen leeg."""
    g = np.asarray(im).astype(np.float32); H, W = g.shape
    blad = papiervlak(g)
    yy, xx = np.minimum(np.arange(H)//10, -(-H//10)-1), np.minimum(np.arange(W)//10, -(-W//10)-1)
    papier = ndimage.gaussian_filter(np.where(blad, ndimage.percentile_filter(g[::10, ::10], 80, 9)[yy][:, xx], np.median(g)), 9)
    a = np.where(blad, g/papier, 1)
    kern = a[H//10:-H//10, W//10:-W//10]; kern = kern[kern < .86]; donker = min(.72, np.percentile(kern, 12)) if kern.size > 400 else .4
    a = np.clip((a-donker)/(.9-donker), 0, 1)
    marks, n = ndimage.label(a < .72, structure=np.ones((3, 3))); size = np.bincount(marks.ravel(), minlength=n+1); weg = np.zeros(n+1, bool); big = []
    rand = ndimage.binary_dilation(~blad, iterations=4); rand[:4] = rand[-4:] = True; rand[:, :4] = rand[:, -4:] = True
    raakt = np.bincount(marks[rand], minlength=n+1) > 0
    for i, s in enumerate(ndimage.find_objects(marks), 1):
        y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
        smal = min((x1-x0)/W, (y1-y0)/H) < .05; buiten = x1 < .05*W or x0 > .95*W or y1 < .035*H or y0 > .965*H
        vol = size[i]/((x1-x0)*(y1-y0)) > .3 and min((x1-x0)/W, (y1-y0)/H) < .14
        weg[i] = size[i] < 5 or raakt[i] and (smal or vol) or buiten and (smal or raakt[i])
        if not weg[i] and max(x1-x0, y1-y0) > 14:
            big.append((x0, y0, x1, y1))
    houd = ndimage.binary_dilation((marks > 0) & ~weg[marks], iterations=2)
    a = np.where(houd, a, 1)
    if p['id'] in FIX.get('leeg', ()) or len(big) < 9 and sum((b[2]-b[0])*(b[3]-b[1]) for b in big) < .02*W*H:
        data = {'s': [W, H], 't': [], 'f': []}
        (BLADEN/f"{p['id']}.json").write_text(json.dumps(data, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
        return p['id'], [], {}, data['s']
    # Een losse vlek ver van de tekening telt niet mee voor het kader.
    vlak = np.zeros((H//10+1, W//10+1), np.float32)
    for b in big:
        vlak[b[1]//10:b[3]//10+1, b[0]//10:b[2]//10+1] = 1
    groep, k = ndimage.label(ndimage.binary_dilation(vlak, iterations=4)); telt = np.bincount(groep[vlak > 0], minlength=k+1)
    big = [b for b in big if telt[groep[b[1]//10, b[0]//10]] > .02*telt.sum()]
    x0, y0, x1, y1 = [f(b[i] for b in big) for i, f in enumerate((min, min, max, max))]
    box = [max(0, x0-4), max(0, y0-4), min(W, x1+4), min(H, y1+4)]
    m = 48; w, h = box[2]-box[0], box[3]-box[1]; size = [w+2*m, h+2*m]
    Image.fromarray((a[box[1]:box[3], box[0]:box[2]]*255).astype('uint8')).save(BLADEN/f"{p['id']}.webp", quality=50, method=6)
    tekst = p['id'] in FIX.get('tekst', ()); name = p['id']+'.svg'
    data = {'s': size, 't': [], 'b': [m, m, w, h], 'f': [] if tekst else [[name, m, m, w, h]]}
    (BLADEN/f"{p['id']}.json").write_text(json.dumps(data, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    if tekst:
        return p['id'], bt.build(p, [], [], VOCAB, []), {}, size
    kop = FIX.get('namen', {}).get(p['id']) or (p['text'] if ID != 'bosboom' and len(p['text']) < 140 else '')
    fig = {'file': name, 'nums': [], 'caption': kop, 'rows': [], 'box': box, 'size': [w, h], 'cap': None}
    return p['id'], bt.build(p, [], [fig], VOCAB, []), {name: {'nums': [], 'size': [w, h], 'box': box}}, size


def scan(job):
    number, pages, area, mirror, sizes = job
    if VECTOR:
        full, shapes = bf.read_svg(WORK/f'svg{VOL}/{number}.svg')
    result = []
    for p in pages:
        fix = FIX.get(p['id'], {})
        band = None if FIX.get('geen_band') else binding(p)
        if band:
            result.append((p['id'], [], {}, band)); continue
        im = straight(p)
        for w in fix.get('wit', ()):          # een schaduw of vouw die over het papier valt
            im.paste('white', tuple(w))
        if FIX.get('platen'):
            result.append(plaat(p, im)); continue
        if VECTOR:
            size, own = bf.to_page(shapes, {'size': full, **p})
            own = bf.straighten(own, size, bf.tilt(WORK/f"w{VOL}/o/{p['id']}.json"))
        else:
            im = im if FIX.get('strak') else zonder_rand(im)          # strak: de scan is al binnen het papier gesneden
            size, own = im.size, vlekken(im, WORK/f"w{VOL}/o/{p['id']}.json")
        lines = lines_of(p, size)
        heads = bf.titles(lines, TITLES.get(p['id'], ()))
        a = area.get(p['id'][-1]) or [0, 0, *size]
        turned = p.get('turn') in (90, 270)
        band = None if turned else (a[1]-80, a[1]-22)
        a = [size[0]-a[3]-70, a[0]-55, size[0]-a[1]+12, a[2]+55] if turned else [a[0]-55, a[1]-75, a[2]+55, a[3]+75]
        figs = [] if fix.get('geen') else bf.find_figures(p, lines, size, own, a, band)
        # Een regel tekst die de herkenning oversloeg is geen tekening.
        figs = [f for f in figs if f['box'][3]-f['box'][1] >= FIX.get('min_hoog', 0)]
        for f in figs:
            if not VECTOR and not f['caption'] and 0 < len(p['text']) < 140:
                f['caption'] = p['text']
        # extra: tekeningen die niet vanzelf gevonden worden, [nummer of '', [x0, y0, x1, y1]] op de scan.
        for n, box in fix.get('extra', ()):
            figs.append({'nums': [n] if n else [], 'caption': 'Fig. '+n if n else '', 'rows': [], 'groups': [], 'cap': None, 'box': box, 'shapes': [], 'vast': 1})
        gray = np.asarray(im)
        used = set()
        for f in figs:
            f['nums'] += [n for o in f.get('also', []) for n in o['nums'] if n not in f['nums']]
            for old, right in fix.get('nums', {}).items():
                if (f['nums'] or [''])[0] == old:
                    f['nums'] = right; f['vast'] = 1
                    if old and right and f['caption'].startswith('Fig. '+old):
                        f['caption'] = 'Fig. '+right[0]+f['caption'][5+len(old):]
                    if 'caption' in fix:
                        f['caption'] = fix['caption']; f['rows'] = []
            if NUMMERS in PATROON:
                f['nums'] = list(dict.fromkeys(PATROON[NUMMERS].findall(' '.join([f['caption'], *(o['caption'] for o in f.get('also', []))]))))
            key = f"{p['id']}-{f['nums'][0]}" if f['nums'] else p['id']
            while key in used:
                key += '_'
            used.add(key)
            f['weg'] = key in fix.get('zonder', ())          # een tabel of los stuk dat geen tekening is
            pic = is_photo(gray, f['box']) if 'foto' not in fix else fix['foto']
            if pic:
                f['file'] = key+'.webp'; f['size'] = [round(f['box'][2]-f['box'][0]), round(f['box'][3]-f['box'][1])]
            else:
                f['file'] = key+'.svg'
                f['size'] = [round(f['box'][2]-f['box'][0]+8), round(f['box'][3]-f['box'][1]+8)]
        figs = [f for f in figs if not f.pop('weg')]
        pic, data = bb.blad(p, im, lines, figs, mirror.get(p['id'][-1]), VOCAB, [t for t, _ in TITLES.get(p['id'], ())], sizes)
        if data and FIX.get('heel'):        # digitaal gemaakt boek: het blad blijft zoals het is, met de tekst er vindbaar overheen
            x, y = data.pop('o'); pic = Image.open(DATA/f"{ID}/{p['id'][:3]}.webp").convert('RGB')
            data.update(s=list(pic.size), b=[0, 0, *pic.size], f=[[f, round(a+x, 1), round(b+y, 1), w, h] for f, a, b, w, h in data['f']],
                        t=[[round(r[0]+y, 1), r[1], r[2], [[w[0]+x, w[1], w[2], w[3] | 4] for w in r[3]]] for r in data['t']])
        if data:
            data.pop('o', 0)
            if pic:
                pic.save(BLADEN/f"{p['id']}.webp", quality=72, method=6)
            (BLADEN/f"{p['id']}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
        blocks = bt.build(p, lines, figs, VOCAB, heads)
        result.append((p['id'], blocks, {f['file']: {'nums': f['nums'], 'size': f['size'], 'box': [round(v) for v in f['box']]} for f in figs}, data and data['s']))
    return result


def folios():
    """Bladzijnummers voor een boek dat ze nog niet heeft: het getal bovenaan het blad, mits de reeks klopt."""
    if any(p.get('folio') for p in BOOK['pages']):
        return
    seen = []
    for k, p in enumerate(BOOK['pages']):
        d = json.loads((WORK/f"w{VOL}/o/{p['id']}.json").read_text(encoding='utf-8')); top = []
        for ws in d['lines']:
            ws = [ws] if ws and not isinstance(ws[0], list) else ws
            t = ''.join(str(w[0]) for w in ws).strip(' .-—')
            if re.fullmatch(r'\d{1,3}', t) and ws[0][2] < 260:
                top.append((ws[0][2], int(t)))
        seen.append(min(top)[1] if top else None)
    off = [n-k if n is not None else None for k, n in enumerate(seen)]
    for k, p in enumerate(BOOK['pages']):
        near = Counter(o for o in off[max(0, k-9):k+10] if o is not None).most_common(1)
        if near and near[0][1] >= 5 and k+near[0][0] > 0:
            p['folio'] = k+near[0][0]


def main():
    t0 = time.time(); folios()
    for folder in (BLADEN,):        # alleen eigen uitvoer van dit script
        if folder.exists():
            shutil.rmtree(folder)
        folder.mkdir(parents=True)
    (DATA/'opmaak').mkdir(exist_ok=True)
    vocab = bt.vocabulary(p['text'] for f in sorted([*DATA.glob('wattjes-*.json'), *([] if VOL.isdigit() else [DATA/f'{ID}.json'])]) for p in json.loads(f.read_text(encoding='utf-8'))['pages'])
    found, turned = {}, {}
    for p in BOOK['pages']:
        with Image.open(WORK/f"w{VOL}/p/{p['id']}.png") as im:
            found[p['id']] = lines_of(p, im.size)
        turned[p['id']] = (0, 0, p.get('turn'))
    area = bf.text_areas(found, turned)
    mirror, sizes = bb.spiegel(area, found), bb.sizes_of(found.values())
    jobs = {}
    for p in BOOK['pages']:
        jobs.setdefault(p['id'][:3], []).append(p)
    with ProcessPoolExecutor(int(sys.argv[3]) if len(sys.argv) > 3 else 12, initializer=start, initargs=(vocab,)) as ex:
        done = [r for rs in ex.map(scan, [(k, v, area, mirror, sizes) for k, v in sorted(jobs.items())]) for r in rs]
    # Een nummer dat ver buiten de volgorde valt is een leesfout.
    seq = [(pid, file, info) for pid, _, figs, _ in done for file, info in figs.items()]
    first = [int(re.match(r'\d+', i['nums'][0])[0]) if i['nums'] and not NUMMERS else None for _, _, i in seq]
    for k, (pid, file, info) in enumerate(seq):
        near = sorted(n for n in first[max(0, k-7):k+8] if n is not None)
        if first[k] is not None and near and abs(first[k]-near[len(near)//2]) > 75:
            info['kwijt'] = info['nums'][0]; info['nums'] = []
    # Een nummer dat zijn laatste cijfer mist: het ontbrekende nummer met dat begin.
    known = {n for n in first if n is not None}
    for k, (pid, file, info) in enumerate(seq):
        if 'kwijt' in info:
            near = sorted(n for n in first[max(0, k-7):k+8] if n is not None); mid = near[len(near)//2]
            fit = [n for n in range(mid-9, mid+10) if n not in known and str(n).startswith(info['kwijt'])]
            info['nums'] = [str(fit[0])] if len(fit) == 1 else []
            print('nummer buiten de volgorde', pid, info['kwijt'], '->', info['nums'])
    # Eén ongenummerde tekening in een gat van hoogstens drie nummers: vul aan.
    have = set() if NUMMERS else {int(re.match(r'\d+', n)[0]) for _, _, i in seq for n in i['nums']}
    for k, (pid, file, info) in enumerate(seq):
        if info['nums'] or not have:
            continue
        before = [int(re.match(r'\d+', n)[0]) for _, _, i in seq[max(0, k-3):k] for n in i['nums']]
        after = [int(re.match(r'\d+', n)[0]) for _, _, i in seq[k+1:k+4] for n in i['nums']]
        if before and after:
            gap = [n for n in range(max(before)+1, min(after)) if n not in have]
            if 0 < len(gap) <= 3:
                info['nums'] = [str(n) for n in gap]; info['afgeleid'] = 1; have.update(gap)
    pages, files = {}, {}
    for pid, blocks, figs, _ in done:
        pages[pid] = blocks
        for file, info in figs.items():
            files[file] = [info['size'], info['nums']]
    (DATA/f'opmaak/{ID}.json').write_text(json.dumps({'id': ID, **{k: FIX[k] for k in ('nummers', 'letter') if FIX.get(k)}, 'cover': FIX.get('voorblad', BOOK['pages'][0]['id']), **({} if VOL.isdigit() else {'folio': {p['id']: p['folio'] for p in BOOK['pages'] if p.get('folio')}}), 'sizes': {pid: size for pid, _, _, size in done if size}, 'pages': pages, 'figures': files}, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    top = max(have) if have else 0
    print(ID, len(files), 'figuren,', sum(f.endswith('.webp') for f in files), 'foto\'s, zonder nummer', [f for f, i in files.items() if not i[1]])
    print('hoogste', top, 'ontbreekt', [n for n in range(1, top+1) if n not in have])
    print('MB', round(sum(f.stat().st_size for f in BLADEN.iterdir())/1e6, 1), 'tijd', round(time.time()-t0, 1))
    (WORK/f'figs{VOL}.json').write_text(json.dumps([{'id': pid, 'nums': i['nums'], 'num': ','.join(i['nums']), 'box': i['box'], 'cap': None, 'file': f} for pid, _, fs, _ in done for f, i in fs.items()]), encoding='utf-8')


if __name__ == '__main__':
    main()
