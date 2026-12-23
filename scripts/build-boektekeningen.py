"""Digitaliseer de tekeningen van een nagebouwd boek.

    python scripts/build-boektekeningen.py <deel of boek> [processen=8] [--alles]

Leest data/leesboeken/bladen/<boek>/ en schrijft per tekening een SVG met
herkende lijnen, stippellijnen, bogen en arceringen naar data/leesboeken/figuren/.
Bestaande tekeningen blijven staan, tenzij --alles.
"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(name, '1')
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import boekherken

DATA = Path(__file__).resolve().parent.parent/'data'/'leesboeken'


def page(job):
    source, out, todo = job; d = json.loads(source.read_text(encoding='utf-8')); sheet = Image.new('L', d['s'], 255); done = []
    if source.with_suffix('.webp').exists():
        sheet.paste(Image.open(source.with_suffix('.webp')).convert('L'), tuple(d['b'][:2]))
    for name, *box in d['f']:
        if name not in todo:
            continue
        x, y, w, h = (round(v) for v in box); t = time.time()
        text, stats = boekherken.svg(np.asarray(sheet.crop((x, y, x+w, y+h)))/255., 'Fig. '+name[5:-4])
        (out/name).with_suffix('.tmp').write_text(text, encoding='utf-8', newline='\n'); os.replace((out/name).with_suffix('.tmp'), out/name); done.append((name, round(time.time()-t, 1), len(text), stats))
    return done


def ready(book, out):
    """Zet in de opmaak welke tekeningen klaar zijn; alleen daar biedt de lezer Digitaliseren aan."""
    form = DATA/'opmaak'/f'{book}.json'; data = json.loads(form.read_text(encoding='utf-8'))
    data['vectors'] = sorted({p.name for p in out.iterdir()} & set(data['figures']))
    form.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--alles']; book = f'wattjes-{args[0]}' if args[0].isdigit() else args[0]; out = DATA/'figuren'/book; out.mkdir(parents=True, exist_ok=True)
    pages = sorted((DATA/'bladen'/book).glob('*.json')); names = {p: {f[0] for f in json.loads(p.read_text(encoding='utf-8'))['f'] if f[0].endswith('.svg')} for p in pages}
    every = set().union(*names.values())
    # Figuren die met de hand of met AI zijn nagetekend (build-boekifccad.py) blijven zoals ze zijn.
    drawn = {p.stem for p in (DATA/'tekeningen'/book).glob('*.txt')}
    for old in out.iterdir():
        if old.stem in drawn:
            continue
        if '--alles' in sys.argv or old.name not in every:
            old.unlink()
    there = {p.name for p in out.iterdir()}; jobs = [(p, out, n-there) for p, n in names.items() if n-there]; start = time.time(); total = []
    with ProcessPoolExecutor(int(args[1]) if len(args) > 1 else 8) as pool:
        for job in as_completed([pool.submit(page, j) for j in jobs]):
            for row in job.result():
                total.append(row); print(*row, flush=True)
    ready(book, out)
    size = sum(p.stat().st_size for p in out.iterdir())/1e6
    worst = sorted(total, key=lambda r: -r[3]['rest'])[:5]
    print('KLAAR', book, len(total), 'tekeningen', round(size, 1), 'MB', round(time.time()-start), 's; meeste onherkend', [(r[0], r[3]['rest']) for r in worst])
