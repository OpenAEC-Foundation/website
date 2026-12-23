"""Exporteer Open Books voor de statische lezer. Draai na build-boeken.js --offline.
Vereist Python 3.10+, Pillow en de digitale uitgave naast de website-checkout.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import shutil
import re
from urllib.parse import unquote
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/leesboeken'
BOOKS = json.loads((ROOT / 'data/boeken.json').read_text())
NAMES = {'potma':'staal', 'gbv-1950':'gbv', 'vb-1974':'vb',
         'entstehung':'statik', 'gugel-tekst':'gugel'}


def load(file):
    return json.loads(file.read_text().partition('=')[2].strip().rstrip(';'))


# Aflezing van de eerste koppen uit de oorspronkelijke scans.
CORRECTIONS = {
    ('potma','006R'): [('Hoofdstuk r','Hoofdstuk 1'), ('STAALCONSTRUGCTIES','STAALCONSTRUCTIES'), ('ror Inleiding.','1.01 Inleiding.')],
    ('wattjes-3','009R'): [('$-1.', '§ 1.')],
    ('wattjes-4','141R'): [('$ 36%. Glasbouwsteenen.', '§ 36*. Glasbouwsteenen.'), ('Fig. <18.', 'Fig. 418.')],
    ('wattjes-9','010R'): [('DE HOOFDVORMEN VAN KAPPEN,','DE HOOFDVORMEN VAN KAPPEN.')],
}


def chapter_photos(source, edition, illustrations):
    # De uitsneden van hoofdstuk I zijn gemeten op een verkleining van 415 px breed.
    layout = (source / 'wattjes/deel-01/zetwerk.js').read_text()
    spec = layout.split('const photos = ',1)[1].split(';',1)[0]
    crops = json.loads(re.sub(r'(\d+):',r'"\1":',spec))
    for page in edition['pages']:
        rects = crops.get(str(page['page']))
        if not rects:
            continue
        captions = re.findall(r'^Fig\. (\d+)',page['text'],re.M)
        assert len(captions)==len(rects), (page['page'], captions)
        with Image.open(source / unquote(page['scan']).removeprefix('../../')) as img:
            for number,(x,y,w,h,*turn) in zip(captions,rects):
                region = tuple(round(v*img.width/415) for v in [x,y,x+w,y+h])
                photo = img.crop(region)
                if turn:
                    photo = photo.rotate(-turn[0],expand=True)
                name = f'{number}.webp'
                photo.save(OUT / 'figuren' / name, quality=91)
                illustrations[page['page']].append(name)


def export(source):
    series = source / 'wattjes/reeks'
    other = source / 'collectie'
    edition = load(source / 'wattjes/deel-01/boek.js')
    corrected = {p['page']:p['text'] for p in edition['pages']}
    illustrations = defaultdict(list)
    for name in ['figuren', 'vignet', 'nazari']:
        (OUT / name).mkdir(parents=True, exist_ok=True)
    for n in range(1,17):
        im = Image.open(other / f'bron/{n:03}.png').convert('RGB')
        im.save(OUT / f'nazari/{n:03}.webp', quality=91)
        if n == 5:
            ImageOps.fit(im,(310,438)).save(ROOT / 'academy/bibliotheek/omslag/nazari.jpg',quality=90)
    chapter_photos(source, edition, illustrations)
    for key,fig in edition['drawings'].items():
        svg = source / f'wattjes/deel-01/svg/{key}.svg'
        if svg.exists():
            shutil.copyfile(svg, OUT / 'figuren' / svg.name)
            illustrations[fig['page']].append(svg.name)
        else:
            # Foto's tussen de lijntekeningen.
            page = next(p for p in edition['pages'] if p['page']==fig['page'])
            with Image.open(source / unquote(page['scan']).removeprefix('../../')) as img:
                for i,area in enumerate(fig['images']):
                    x,y,w,h = area['rect']
                    detail = img.crop((x,y,x+w,y+h)).rotate(-area.get('rotate',0),expand=True)
                    name = f'{key}-{i}.webp'
                    detail.save(OUT / 'figuren' / name,quality=92)
                    illustrations[fig['page']].append(name)
    for svg in (series / 'platen').glob('*.svg'):
        shutil.copyfile(svg, OUT / 'figuren' / svg.name)
    catalogue = load(series / 'catalogus.js')
    extras = load(other / 'catalogus.js')
    total = 0
    for book in BOOKS['books']:
        key = book['id']
        wattjes = key.startswith('wattjes-')
        if wattjes:
            part = int(key.split('-')[1])
            slug = f'{part:02}'
            folder, info = series, catalogue[part-1]
        else:
            slug = NAMES.get(key,key)
            folder, info = other, next(b for b in extras if b['slug']==slug)
        shutil.copyfile(folder / f'vignet/{slug}.png', OUT / f'vignet/{key}.png')
        raw = load(folder / f'data/{slug}.js')['pages']
        pages = []
        scans = {}
        for page in raw:
            rel = unquote(page.get('original',page['src'])).removeprefix('../../')
            f = source / rel
            if not f.is_file() or source.resolve() not in f.resolve().parents:
                raise ValueError(f)
            if rel not in scans:
                scans[rel] = len(scans)+1
            index = scans[rel]
            name = book['files'][index-1]
            expected = book.get('sources',{}).get(name,book['folder']+'/'+name)
            if key=='nazari':
                expected = 'collectie/bron/'+name.replace('.webp','.png')
            assert rel==expected, (key,index,rel,expected)
            text = corrected[page['edition']] if page.get('edition') else page['text']
            for wrong, right in CORRECTIONS.get((key,page['id']), []):
                text = text.replace(wrong,right,1)
            entry = dict(id=page['id'],scan=index,text=text.strip())
            if wattjes and page.get('n'):entry['folio']=page['n']
            if page.get('edition') or page.get('checked') or page.get('edited'):entry['reviewed']=True
            if page.get('plate'):entry['plate']=page['plate']
            if page.get('duplicate'):entry['duplicate']=True
            if page.get('turn'):entry['turn']=page['turn']
            if key=='gbv-1950' and page['src']!=page['original']:
                entry['rotate']=180 if index==16 else 90
            if page['box']!=[0,0,*page['size']]:
                entry['box']=page['box']
                entry['size']=page['size']
            if key=='wattjes-1' and page.get('n') in illustrations:
                entry['figures']=illustrations[page['n']]
                if page['n']==35:
                    entry['turn']=edition['drawings']['53a']['images'][0]['rotate']
            pages.append(entry)
        assert len(scans)==len(book['files'])==info['scans'],key
        assert len({p['id'] for p in pages})==len(pages)
        def resolve(ref):
            for i,p in enumerate(pages):
                if (p['id'] if isinstance(ref,str) else p.get('folio') if wattjes else p['scan'])==ref:
                    return i
            raise ValueError((key,ref))
        toc = []
        for n,title,items in info['toc']:
            toc.append([resolve(n),title,0])
            for sec,number,caption in items:
                # Volg de gedrukte koppen, ook waar het register anders telt.
                if key=='wattjes-1' and number in (34,39):
                    sec = {34:1,39:2}[number]
                if key=='wattjes-4' and caption=='Glasbouwsteenen':
                    sec = '36*'
                toc.append([resolve(number),(f'§ {sec}  ' if sec else '')+caption,1])
        if key=='gugel-platen':
            toc.extend([i,p['text'],1] for i,p in enumerate(pages) if p['text'].startswith('Plaat '))
            toc.sort(key=lambda t:t[0])
        start = resolve(info.get('start',1))
        if key.startswith('vandepitte-'):
            start = resolve('002L')
        toc = [row for i,row in enumerate(toc) if not (i and row[2] and
               row[0]==toc[i-1][0] and re.sub(r'^§ [0-9]+ +','',row[1])==toc[i-1][1])]
        cad = f'wattjes-{slug}' if wattjes else slug
        if (source / 'ifc-cad').is_dir():
            for page in pages:
                file = source / 'ifc-cad' / cad / (page['id'][:-1]+'.ifccad')
                if not file.is_file():
                    raise ValueError(file)
        doc = dict(id=key, cad=cad, volume=part if wattjes else info['id'], start=start, toc=toc, pages=pages,
                   signature=hashlib.sha256(json.dumps(book['files'],ensure_ascii=False,separators=(',',':')).encode()).hexdigest())
        (OUT / f'{key}.json').write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n')
        print(key,len(scans),len(pages),len(toc),pages[start]['id'])
        total+=len(pages)
    print(total,'leesbladen')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bron',nargs='?',type=Path,default=ROOT.parent/'open-books')
    export(parser.parse_args().bron)
