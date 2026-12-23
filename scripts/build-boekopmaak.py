"""Bouw een deel van Wattjes na, blad voor blad zoals het boek: echte tekst op de
oorspronkelijke plaats, de scan voor al het andere, en elke tekening ook als vector.

    python scripts/build-boekopmaak.py 4 <werkmap>

De werkmap bevat per deel `w<n>/p/<blad>.png` (losse bladen), `w<n>/o/<blad>.json`
(regels met plaats) en `svg<n>/<scan>.svg` (vectoren uit de openbare release).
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
ID = f'wattjes-{VOL}'
BLADEN = DATA/'bladen'/ID
BOOK = json.loads((DATA/f'{ID}.json').read_text(encoding='utf-8'))
FIX = json.loads((ROOT/'scripts/boekopmaak-correcties.json').read_text(encoding='utf-8')).get(ID, {})
HEADS = {re.sub(r'[^A-Z]', '', re.sub(r'^§\s*\d+\*?\s*', '', t[1]).upper()) for t in BOOK['toc']}
HEADS = {h for h in HEADS if len(h) > 4}
TITLES = {}
for at, title, level in BOOK['toc']:
    TITLES.setdefault(BOOK['pages'][at]['id'], []).append((title, level))
VOCAB = None


def start(vocab):
    global VOCAB
    VOCAB = vocab


def lines_of(page, size):
    return bf.classify(bf.ocr_lines(WORK/f"w{VOL}/o/{page['id']}.json", size), page, HEADS, size[1])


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
    if np.median(np.asarray(im.convert('L'))) > 110:
        return None
    w, h = im.size
    im = im.crop((round(.038*w), round(.007*h), round(.995*w), round(.905*h)))
    im.save(BLADEN/f"{page['id']}.webp", quality=72, method=6)
    data = {'s': list(im.size), 't': [], 'f': [], 'b': [0, 0, *im.size]}
    (BLADEN/f"{page['id']}.json").write_text(json.dumps(data, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    return im.size


def scan(job):
    number, pages, area, mirror, sizes = job
    full, shapes = bf.read_svg(WORK/f'svg{VOL}/{number}.svg')
    result = []
    for p in pages:
        fix = FIX.get(p['id'], {})
        band = binding(p)
        if band:
            result.append((p['id'], [], {}, band)); continue
        size, own = bf.to_page(shapes, {'size': full, **p})
        own = bf.straighten(own, size, bf.tilt(WORK/f"w{VOL}/o/{p['id']}.json"))
        lines = lines_of(p, size)
        heads = bf.titles(lines, TITLES.get(p['id'], ()))
        a = area.get(p['id'][-1]) or [0, 0, *size]
        turned = p.get('turn') in (90, 270)
        band = None if turned else (a[1]-80, a[1]-22)
        a = [size[0]-a[3]-70, a[0]-55, size[0]-a[1]+12, a[2]+55] if turned else [a[0]-55, a[1]-75, a[2]+55, a[3]+75]
        figs = [] if fix.get('geen') else bf.find_figures(p, lines, size, own, a, band)
        im = straight(p); gray = np.asarray(im)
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
            key = f"{p['id']}-{f['nums'][0]}" if f['nums'] else p['id']
            while key in used:
                key += '_'
            used.add(key)
            pic = is_photo(gray, f['box']) if 'foto' not in fix else fix['foto']
            if pic:
                f['file'] = key+'.webp'; f['size'] = [round(f['box'][2]-f['box'][0]), round(f['box'][3]-f['box'][1])]
            else:
                f['file'] = key+'.svg'
                f['size'] = [round(f['box'][2]-f['box'][0]+8), round(f['box'][3]-f['box'][1]+8)]
        pic, data = bb.blad(p, im, lines, figs, mirror.get(p['id'][-1]), VOCAB, [t for t, _ in TITLES.get(p['id'], ())], sizes)
        if data:
            if pic:
                pic.save(BLADEN/f"{p['id']}.webp", quality=72, method=6)
            (BLADEN/f"{p['id']}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
        blocks = bt.build(p, lines, figs, VOCAB, heads)
        result.append((p['id'], blocks, {f['file']: {'nums': f['nums'], 'size': f['size'], 'box': [round(v) for v in f['box']]} for f in figs}, data and data['s']))
    return result


def main():
    t0 = time.time()
    for folder in (BLADEN,):        # alleen eigen uitvoer van dit script
        if folder.exists():
            shutil.rmtree(folder)
        folder.mkdir(parents=True)
    (DATA/'opmaak').mkdir(exist_ok=True)
    vocab = bt.vocabulary(p['text'] for f in sorted(DATA.glob('wattjes-*.json')) for p in json.loads(f.read_text(encoding='utf-8'))['pages'])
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
    first = [int(re.match(r'\d+', i['nums'][0])[0]) if i['nums'] else None for _, _, i in seq]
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
    have = {int(re.match(r'\d+', n)[0]) for _, _, i in seq for n in i['nums']}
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
    (DATA/f'opmaak/{ID}.json').write_text(json.dumps({'id': ID, 'cover': FIX.get('voorblad', BOOK['pages'][0]['id']), 'sizes': {pid: size for pid, _, _, size in done if size}, 'pages': pages, 'figures': files}, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    top = max(have) if have else 0
    print(ID, len(files), 'figuren,', sum(f.endswith('.webp') for f in files), 'foto\'s, zonder nummer', [f for f, i in files.items() if not i[1]])
    print('hoogste', top, 'ontbreekt', [n for n in range(1, top+1) if n not in have])
    print('MB', round(sum(f.stat().st_size for f in BLADEN.iterdir())/1e6, 1), 'tijd', round(time.time()-t0, 1))
    (WORK/f'figs{VOL}.json').write_text(json.dumps([{'id': pid, 'nums': i['nums'], 'num': ','.join(i['nums']), 'box': i['box'], 'cap': None, 'file': f} for pid, _, fs, _ in done for f, i in fs.items()]), encoding='utf-8')


if __name__ == '__main__':
    main()
