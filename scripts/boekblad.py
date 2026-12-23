"""Bouw een bladzijde na zoals ze in het boek staat.

Uitkomst per blad: echte tekst, woord voor woord op de oorspronkelijke plaats, en
een ondergrond uit de scan met alles wat geen zekere tekst is (tekeningen, foto's,
formules, twijfelgevallen). Zo gaat er niets van het blad verloren.
"""
import re, statistics
from difflib import SequenceMatcher

import numpy as np
from PIL import Image
from scipy import ndimage

from boektekst import WORD, known

norm = lambda t: re.sub(r'[^\wà-ÿ]', '', t.lower().replace('ĳ', 'ij'))
DOWN = re.compile(r'[gjpqyQ,;()ç§/]')
TALL = re.compile(r'[A-ZÀ-Þbdfhklt0-9ij]')


LITTLE = set("de het een van in en is dat te of met op niet zijn aan bij door voor den der om ook wordt worden als tot kan men uit dan die naar over".split())
PARTS = {}


def halves(vocab):
    """Begin- en eindstukken van bekende woorden, voor afbrekingen aan het eind van een regel."""
    if not PARTS:
        words = [w for w, n in vocab.items() if n >= 4 and len(w) > 4]
        PARTS['voor'] = {w[:k] for w in words for k in range(2, len(w)-1)}
        PARTS['na'] = {w[k:] for w in words for k in range(2, len(w)-1)}
    return PARTS['voor'], PARTS['na']


def loosen(t, vocab):
    """Zet de spatie terug in aaneengeplakte woorden met een lidwoord of voorzetsel erin."""
    m = re.fullmatch(r"([(„\"]*)([a-zà-ÿ]{4,})([^\wÀ-ÿ]*)", t, re.I)
    if not m or vocab[m[2].lower()] >= 2:
        return None
    w = m[2]; low = w.lower(); best = {0: (0, [])}
    for end in range(1, len(w)+1):
        for a in range(max(0, end-16), end-1):
            if a in best and (vocab[low[a:end]] >= 8 and end-a > 2 or low[a:end] in LITTLE):
                c = best[a][0]+1
                if c <= 4 and (end not in best or c < best[end][0]):
                    best[end] = (c, best[a][1]+[w[a:end]])
    c, parts = best.get(len(w), (0, []))
    return m[1]+' '.join(parts)+m[3] if c > 1 and any(p.lower() in LITTLE for p in parts) else None


def old_words(text):
    """Woorden van de bestaande uitgave; een afgebroken woord ook in twee helften."""
    return re.sub(r'\$\s?(?=\d)', '§ ', text).split()


def words_of(lines, page, vocab, titles=()):
    """Alle woorden op hun plaats, verbeterd met de bestaande uitgave.

    Geeft per woord [regel, tekst, x, y, w, h, zeker]."""
    out = []
    for n, l in enumerate(lines):
        for w in l['words']:
            out.append([n, str(w[0]), w[1], w[2], w[3], w[4], False])
    # Voeg afgebroken woorden samen, zodat ze met de bestaande tekst te vergelijken zijn.
    order = sorted(range(len(lines)), key=lambda n: (lines[n]['y0']))
    toks = []; at = {}
    by = {}
    for i, w in enumerate(out):
        by.setdefault(w[0], []).append(i)
    follow = {}
    for a in order:
        for b in order:
            if 12 < lines[b]['y0']-lines[a]['y0'] < 40 and min(lines[a]['x1'], lines[b]['x1'])-max(lines[a]['x0'], lines[b]['x0']) > 20:
                follow.setdefault(a, b)
    skip = set()
    for n in order:
        for i in by.get(n, []):
            if i in skip:
                continue
            t = out[i][1]; parts = [i]
            if i == by[n][-1] and re.search(r'[a-zà-ÿ][-—]$', t) and n in follow and by.get(follow[n]):
                j = by[follow[n]][0]
                if re.match(r'[a-zà-ÿ]', out[j][1]):
                    parts.append(j); skip.add(j); t = t[:-1]+out[j][1]
            toks.append((t, parts))
    old = old_words(page['text'])
    sm = SequenceMatcher(None, [norm(t) for t in old], [norm(t) for t, _ in toks], autojunk=False)
    reviewed = page.get('reviewed')
    seen = {norm(t) for t in old} | {norm(x) for t in titles for x in t.split()}
    MARKS = re.compile(r'''^[„"'‘(\[]*[\wÀ-ÿ'’./:—–-]+[.,;:!?)\]"'”’%°-]*$''')
    def same(x, y):
        """Zelfde letters, andere leestekens: houd de volledigste nette vorm."""
        good = [t for t in (y, x) if MARKS.match(t)]
        best = max(good, key=len) if good else y
        return y if best[-1:] in ';:' and y[-1:] not in ';:' else best
    # Aaneengeschreven woorden ('datde'): dezelfde letters als twee of meer woorden na elkaar.
    glued = {}
    for i in range(len(old)):
        for k in (2, 3, 4, 5):
            t = old[i:i+k]
            if len(t) == k:
                glued.setdefault(norm(''.join(t)), ' '.join(t))
    def put(parts, text, sure):
        if not sure and len(parts) == 1 and len(norm(text)) > 4 and norm(text) in glued:
            text, sure = glued[norm(text)], True
        if len(parts) == 1:
            out[parts[0]][1] = text; out[parts[0]][6] = sure
        else:
            a, b = parts; k = len(out[a][1])-1
            if len(norm(text)) == len(norm(out[a][1]+out[b][1])) and k < len(text):
                out[a][1], out[b][1] = text[:k]+'-', text[k:]
            out[a][6] = out[b][6] = sure
    for tag, a, b, c, d in sm.get_opcodes():
        o, n = old[a:b], toks[c:d]
        if tag == 'equal':
            for x, (y, parts) in zip(o, n):
                best = x if reviewed or norm(x) and known([x], vocab) > known([y], vocab) else same(x, y)
                put(parts, best, bool(norm(y)) or y == x)
        elif tag == 'replace' and len(o) == len(n):
            for x, (y, parts) in zip(o, n):
                close = SequenceMatcher(None, norm(x), norm(y)).ratio()
                kx, ky = known([x], vocab), known([y], vocab)
                if reviewed and close > .4 or kx > ky and kx >= .5 and close > .5:
                    put(parts, x, True)
                else:
                    put(parts, y, ky >= .9 and len(norm(y)) > 2 or len(norm(y)) > 1 and norm(y) in seen)
        else:
            for y, parts in n:
                put(parts, y, known([y], vocab) >= .9 and len(norm(y)) > 2 or len(norm(y)) > 1 and norm(y) in seen)
    before, after = halves(vocab); ends = {ix[-1] for ix in by.values()}; starts = {ix[0] for ix in by.values()}
    for i, w in enumerate(out):
        if w[6]:
            continue
        t = w[1]; core = norm(t)
        split = loosen(t, vocab)
        if split:
            w[1], w[6] = split, True
        elif len(core) > 2 and re.fullmatch(r"[(„]?[a-zà-ÿ]+-", t, re.I) and i in ends and core in before:
            w[6] = True
        elif len(core) > 2 and re.fullmatch(r"[a-zà-ÿ]+[.,;:)]*", t) and i in starts and core in after:
            w[6] = True
        elif len(core) > 6 and '-' in t[1:-1] and all(len(x) < 2 or vocab[norm(x)] >= 4 or i in ends and norm(x) in before for x in t.split('-')) and re.fullmatch(r"[(„]?[a-zà-ÿ-]+[.,;:)]*", t, re.I):
            w[6] = True
    for w in out:
        t = w[1]
        if len(t) > 3 and sum(c.isupper() for c in t) >= .6*sum(c.isalpha() for c in t) > 2:
            w[1] = t.upper()
    return out


def sizes_of(pages):
    """Korps van tekst en bijschrift voor het hele boek."""
    out = []
    for kinds in (('body',), ('caption', 'more')):
        v = [s for lines in pages for l in lines if l['kind'] in kinds and len(l['words']) > 5
             for s in [baseline([[0, str(w[0]), *w[1:]] for w in l['words']])[1]] if s]
        out.append(round(statistics.median(v), 1) if v else None)
    return out


def spiegel(area, pages):
    """Zetspiegel met de breedte van een gewone volle regel; de plaats verschilt per scan."""
    out = {}
    for side, a in area.items():
        full = [l for pid, ls in pages.items() if pid[-1] == side for l in ls if l['kind'] == 'body' and l['x1']-l['x0'] > .8*(a[2]-a[0])]
        x0 = statistics.median(l['x0'] for l in full); wide = statistics.median(l['x1']-l['x0'] for l in full)
        out[side] = [x0, a[1], x0+wide, a[3]]
    return out


def baseline(ws):
    """Grondlijn en korpsgrootte van een regel uit de rechthoeken van de woorden."""
    base = [w[3]+w[5] for w in ws if not DOWN.search(w[1])]
    if not base:
        base = [w[3]+w[5]*.77 for w in ws]
    base = statistics.median(base)
    tall = [base-w[3] for w in ws if TALL.search(w[1])]
    return base, (statistics.median(tall)/.70 if tall else None)


def lean(ink):
    """Helling van een woord: vergelijk staande met schuine kolommen."""
    h, w = ink.shape
    if h < 8 or w < 14:
        return 0
    def score(s):
        acc = np.zeros(w+h)
        for y in range(h):
            k = int(round(s*(h-1-y))); acc[h//2-k+h//4:][:w] += ink[y][:max(0, len(acc)-(h//2-k+h//4))]
        return float((np.diff(acc)**2).sum())
    return score(.22)/max(score(0), 1e-6)


def ground(im, photos=()):
    """Papier wit, inkt zoals op de scan: deel door de plaatselijke papierkleur."""
    a = np.asarray(im).astype(np.float32)
    def paper(t, reach, blur):
        h, w = a.shape; H, W = -(-h//t), -(-w//t)
        pad = np.pad(a, ((0, H*t-h), (0, W*t-w)), mode='edge').reshape(H, t, W, t)
        g = np.percentile(pad, 85, axis=(1, 3))
        g = ndimage.gaussian_filter(ndimage.maximum_filter(g, reach), blur)
        g = ndimage.zoom(g, (h/H, w/W), order=1)[:h, :w]
        return np.pad(g, ((0, h-g.shape[0]), (0, w-g.shape[1])), mode='edge')
    g = paper(20, 3, .8)
    if photos:
        # Een foto is zelf grijs: daar telt het papier uit de wijde omgeving.
        far = paper(48, 9, 2)
        for b in photos:
            s = np.s_[max(0, int(b[1])-3):int(b[3])+4, max(0, int(b[0])-3):int(b[2])+4]; g[s] = far[s]
    n = np.clip((a/np.maximum(g, 60)-.06)/.87, 0, 1)
    return n


def blad(page, im, lines, figs, area, vocab, titles=(), sizes=(None, None)):
    """Geef (afbeelding of None, gegevens) voor een blad."""
    turned = page.get('turn') in (90, 270)
    boxes = [f['box'] for f in figs]
    a = ground(im, [f['box'] for f in figs if f['file'].endswith('.webp')]); H, W = a.shape
    text = [l for l in lines if l['kind']]
    if area and not turned:
        # Een blad met een eigen indeling (reclame, plaat) past niet in de gewone zetspiegel.
        off = sum(l['x0'] < area[0]-80 or l['x1'] > area[2]+80 for l in text)
        if off >= 3 or off and off > .2*len(text):
            area = None
    if turned or not area:
        b = boxes+[[l['x0'], l['y0'], l['x1'], l['y1']] for l in text]
        if not b:
            return None, None
        keep = [min(x[0] for x in b)-6, min(x[1] for x in b)-6, max(x[2] for x in b)+6, max(x[3] for x in b)+6]
        frame = [keep[0]-60, keep[1]-60, keep[2]+60, keep[3]+60]
    else:
        wide = [l for l in text if l['kind'] == 'body' and l['x1']-l['x0'] > .8*(area[2]-area[0])]
        dx = statistics.median(l['x0'] for l in wide)-area[0] if len(wide) >= 3 else 0
        dx = max(-60, min(60, dx))
        keep = [area[0]+dx-34, area[1]-72, area[2]+dx+34, area[3]+58]
        for b in boxes:
            keep = [min(keep[0], b[0]-3), min(keep[1], b[1]-3), max(keep[2], b[2]+3), max(keep[3], b[3]+3)]
        frame = [area[0]+dx-105, area[1]-150, area[2]+dx+105, area[3]+130]
        frame = [min(frame[0], keep[0]-20), min(frame[1], keep[1]-20), max(frame[2], keep[2]+20), max(frame[3], keep[3]+20)]
    words = words_of(text, page, vocab, titles)
    # Vlekken en scanranden buiten het zetsel weg.
    k = [int(max(0, keep[0])), int(max(0, keep[1])), int(min(W, keep[2])), int(min(H, keep[3]))]
    clean = np.ones_like(a); clean[k[1]:k[3], k[0]:k[2]] = a[k[1]:k[3], k[0]:k[2]]
    ink = clean < .72
    marks, count = ndimage.label(ink, structure=np.ones((3, 3)))
    slices = ndimage.find_objects(marks)
    rects = [(w[2]-3, w[3]-3, w[2]+w[4]+3, w[3]+w[5]+3) for w in words if w[6]]
    grid = {}
    for i, r in enumerate(rects):
        for gx in range(int(r[0]//40), int(r[2]//40)+1):
            for gy in range(int(r[1]//40), int(r[3]//40)+1):
                grid.setdefault((gx, gy), []).append(i)
    gone = np.zeros(count+1, bool)
    for n, s in enumerate(slices, 1):
        y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
        if y1-y0 > 40 or x1-x0 > 200:
            continue
        mx, my = (x0+x1)/2, (y0+y1)/2
        for i in grid.get((int(mx//40), int(my//40)), ()):
            r = rects[i]
            if r[0] <= mx <= r[2] and r[1] <= my <= r[3]:
                gone[n] = True; break
    # Losse stippen in het zetsel (papierkorrel) horen ook niet bij het boek.
    size = np.bincount(marks.ravel(), minlength=count+1)
    inside = np.zeros(count+1, bool)
    for n, s in enumerate(slices, 1):
        x, y = (s[1].start+s[1].stop)/2, (s[0].start+s[0].stop)/2
        inside[n] = any(b[0]-4 <= x <= b[2]+4 and b[1]-4 <= y <= b[3]+4 for b in boxes)
    lone = ndimage.distance_transform_edt(~((size >= 9)[marks] & (marks > 0)))
    for n, s in enumerate(slices, 1):
        x, y = (s[1].start+s[1].stop)//2, (s[0].start+s[0].stop)//2
        if inside[n]:
            continue
        if size[n] < 9 and (size[n] < 3 or lone[y, x] > 14):
            gone[n] = True
        elif not turned and area and not keep[0]+20 <= x <= keep[2]-20 and boxes == [] or not turned and area and not area[0]+dx-22 <= x <= area[2]+dx+22:
            gone[n] = True
    gone[0] = False
    wipe = ndimage.binary_dilation(gone[marks], iterations=2)
    keepers = ndimage.binary_dilation((marks > 0) & ~gone[marks], iterations=1)
    clean[wipe & ~keepers] = 1
    zone = np.zeros_like(ink)
    for b in boxes:
        zone[max(0, int(b[1])-4):int(b[3])+5, max(0, int(b[0])-4):int(b[2])+5] = True
    clean[~zone & ~keepers & (clean > .55)] = 1
    # Regels opbouwen: grondlijn, korps en letterstijl.
    rows = {}
    for w in words:
        rows.setdefault(w[0], []).append(w)
    info = {n: baseline(ws) for n, ws in rows.items()}
    def usual(kinds):
        v = [info[n][1] for n in rows if text[n]['kind'] in kinds and info[n][1] and len(rows[n]) > 3]
        return statistics.median(v) if v else None
    main, small = sizes[0] or usual(('body',)), sizes[1] or usual(('caption', 'more'))
    dense = []
    for w in words:
        c = a[max(0, int(w[3])):int(w[3]+w[5])+1, max(0, int(w[2])):int(w[2]+w[4])+1]
        w.append(c)
        if w[6] and len(norm(w[1])) > 3 and text[w[0]]['kind'] == 'body':
            dense.append(float((1-c).mean()))
    dense = statistics.median(dense) if dense else None
    out = []
    for n, ws in rows.items():
        base, size = info[n]; l = text[n]
        ref = main if l['kind'] == 'body' else small if l['kind'] in ('caption', 'more') else None
        if size is None or ref and abs(size-ref) < .3*ref:
            size = ref or size or 20
        style = []
        for w in ws:
            c = w[7]; long = len(norm(w[1])) > 3
            style.append('' if not long else 'i' if lean(1-c) > 1.25 else 'b' if dense and float((1-c).mean()) > (1.1 if l.get('title') else 1.33)*dense and l['kind'] in ('body', 'head') else 'r')
        # Korte woorden nemen de stijl van hun buren over; vet geldt voor de hele regel.
        if [s for s in style if s] and sum(s == 'b' for s in style) >= .6*len([s for s in style if s]):
            style = ['b']*len(style)
        else:
            style = ['r' if s == 'b' else s for s in style]
            for i, s in enumerate(style):
                if not s:
                    near = {x for x in (style[i-1] if i else None, style[i+1] if i+1 < len(style) else None) if x}
                    style[i] = 'i' if near == {'i'} else 'r'
        row = []
        for w, s in zip(ws, style):
            row.append([round(w[2]-frame[0]), round(w[4]), w[1], 'rib'.index(s)+(0 if w[6] else 4)])
        kind = {'body': 0, 'head': 1, 'foot': 1, 'caption': 2, 'more': 2}.get(l['kind'], 0)
        out.append([round(base-frame[1], 1), round(size, 1), kind, row])
    out.sort(key=lambda r: r[0])
    # Woorden die scan blijven even zwart als de gezette tekst.
    clean = np.where(zone, clean, np.clip((clean-.32)/.52, 0, 1))
    x0, y0, x1, y1 = [int(round(v)) for v in frame]
    canvas = np.ones((y1-y0, x1-x0), np.float32)
    sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    canvas[sy0-y0:sy1-y0, sx0-x0:sx1-x0] = clean[sy0:sy1, sx0:sx1]
    dark = canvas < .9
    data = {'s': [x1-x0, y1-y0], 't': out}
    pic = None
    if dark.sum() > 12:
        ys, xs = np.where(dark)
        c = [max(0, int(xs.min())-3), max(0, int(ys.min())-3), min(canvas.shape[1], int(xs.max())+4), min(canvas.shape[0], int(ys.max())+4)]
        pic = Image.fromarray((canvas[c[1]:c[3], c[0]:c[2]]*255).astype('uint8')); data['b'] = [c[0], c[1], c[2]-c[0], c[3]-c[1]]
    data['f'] = [[f['file'], round(f['box'][0]-x0-4, 1), round(f['box'][1]-y0-4, 1), round(f['box'][2]-f['box'][0]+8, 1), round(f['box'][3]-f['box'][1]+8, 1)] for f in figs]
    return pic, data
