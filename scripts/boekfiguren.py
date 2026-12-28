"""Zoek de figuren op de bladen van een gevectoriseerd boek en knip ze als SVG uit.

Invoer per boek: de tekstuitgave (data/leesboeken/<id>.json), de tekstregels met
hun plaats (OCR op de losse bladen) en per scan een SVG waarin elke lijn en
letter een eigen vorm is. De vormen worden niet opnieuw overgetrokken: het
script kiest welke vormen bij een figuur horen en schrijft ze compacter weg.
"""
import difflib, functools, json, math, re, statistics
from pathlib import Path

NUM = re.compile(r'-?\d+(?:\.\d+)?')
TOKEN = re.compile(r'([MmLlCcZz])([^MmLlCcZz]*)')
CAPTION = re.compile(r'^[FP][il1][gq](?:uur)?s?[.,:i;]*\s*(?:[A-H]-)?(\d{1,3})\s*([a-zA-Z]?)(?![a-zA-Z])')
SPAN = re.compile(r'\s*(—|–|-|en|,|\.(?=\s?\d{3})|t/m|tot)\s*(?:(\d{1,3})\s*([a-z]?)|([a-z]))(?![a-zA-Z\d])')


def plain(text):
    """Herstel leesfouten in het nummer van een bijschrift: 'Fig. 41 lb' is 411b."""
    text = re.sub(r'(?<=, )b ?en ?c\b', 'b en c', text)
    m = FORMULES and re.fullmatch(r'\s*F[il1][gq][.,v:]?\s*([\dSBOlIrti][\dSBOlIrti. ]{0,9}?)[.,]?\s*', text)
    if m:       # alleen 'Fig.' met een nummer: 'Fig. S' is 8 en 'r 1.12.10' is 11.12.10
        return 'Fig. '+m[1].translate(str.maketrans('SBOlIrti', '88011111')).replace(' ', '')
    m = re.match(r'^\s*Figuur\s+([A-Ha-h])\s?[-–—]\s?([\dIlO]{1,3})([a-z]?)(?![a-zA-Z])', text)
    if m:       # 'Figuur A-lO' is A-10
        return f"Figuur {m[1].upper()}-{m[2].translate(str.maketrans('IlO', '110'))}{m[3]}"+text[m.end():]
    m = re.match(r'^\s*[FP][il1][gq]s?[.,:i;]*\s*([\dIlO][\dIlO ]{0,5}?)\s?([a-z%]?)(?=[.,:;\s(—–-]|$)', text)
    if not m or re.fullmatch(r'\d+', m.group(1)) and m.group(2) != '%':
        return text
    num = m.group(1).replace(' ', '').translate(str.maketrans('IlO', '110'))
    letter = m.group(2)
    if letter == '%':
        num, letter = num+'4', 'a'
    return f'Fig. {num}{letter}'+text[m.end():] if len(num) <= 3 else text


def numbers(caption):
    """Alle figuurnummers uit een bijschrift: 'Fig. 71—74', '143 en 144', '175a, b en c'."""
    caption = plain(caption)
    m = CAPTION.match(caption.strip())
    if not m:
        return []
    n, letter = int(m.group(1)), m.group(2).lower()
    out = [f'{n}{letter}']; rest = caption.strip()[m.end():]
    while (k := SPAN.match(rest)):
        sep, num, let, only = k.groups()
        if num:
            new = int(num)
            if not n <= new <= n+45:
                break
            if sep in '—–-' and sep != 'en' and new > n+1:
                out += [str(i) for i in range(n+1, new)]
            n, letter = new, let
            out.append(f'{n}{letter}')
        else:
            if sep in '—–-' and letter:
                out += [f'{n}{chr(c)}' for c in range(ord(letter)+1, ord(only))]
            letter = only; out.append(f'{n}{letter}')
        rest = rest[k.end():]
    return list(dict.fromkeys(out))


def is_caption(text):
    """'Fig. 12. Deur' is een bijschrift, 'Fig. 12 geeft de deur' lopende tekst."""
    text = plain(text.strip())
    m = CAPTION.match(text)
    if not m:
        return False
    rest = re.sub(r'^(\.\d\d){1,2}(?!\d)', '', text[m.end():])
    while (k := SPAN.match(rest)):
        rest = rest[k.end():]
    return not re.match(r'\s*(?:\([^)]{1,16}\)?\s*)?,?\s*[a-zà-ÿ]{2,}', rest)


def read_svg(path):
    """Alle vormen van een scan, in beeldpunten: [(bbox, [subpad, ...]), ...]."""
    text = Path(path).read_text(encoding='utf-8', errors='replace')
    size = [int(v) for v in re.search(r'viewBox="0 0 (\d+) (\d+)"', text).groups()]
    outer = float(re.search(r'<g transform="scale\(([\d.]+)\)">', text).group(1))
    tx, ty, sx, sy = map(float, re.search(r'translate\(([-\d.]+),([-\d.]+)\) scale\(([-\d.]+),([-\d.]+)\)', text).groups())
    ax, bx, ay, by = outer*sx, outer*tx, outer*sy, outer*ty
    shapes = []
    for d in re.findall(r'<path d="([^"]+)"', text):
        x = y = 0; start = (0, 0); subs = []; cur = None
        for cmd, args in TOKEN.findall(d):
            v = [float(n) for n in NUM.findall(args)]
            rel = cmd.islower(); c = cmd.lower()
            if c == 'z':
                x, y = start; continue
            step = 6 if c == 'c' else 2
            for i in range(0, len(v)-step+1, step):
                p = v[i:i+step]
                if rel:
                    p = [n+(x if k % 2 == 0 else y) for k, n in enumerate(p)]
                x, y = p[-2], p[-1]
                q = [n*ax+bx if k % 2 == 0 else n*ay+by for k, n in enumerate(p)]
                if c == 'm' and i == 0:
                    start = (x, y); cur = [q]; subs.append(cur)
                else:
                    cur.append(q)
        xs = [n for s in subs for q in s for n in q[0::2]]
        ys = [n for s in subs for q in s for n in q[1::2]]
        if xs:
            shapes.append(((min(xs), min(ys), max(xs), max(ys)), subs))
    return size, shapes


def to_page(shapes, page):
    """Zet vormen om naar het losse blad: uitsnede en eventueel een kwartslag."""
    box = page.get('box') or [0, 0, *page.get('size', [10**6, 10**6])]
    x0, y0, x1, y1 = [max(0, int(v)) for v in box]
    turn = page.get('turn') or page.get('rotate') or 0
    h, w = y1-y0, x1-x0
    def point(x, y):
        x -= x0; y -= y0
        return (h-y, x) if turn == 90 else (w-x, h-y) if turn == 180 else (y, w-x) if turn == 270 else (x, y)
    out = []
    for (a, b, c, d), subs in shapes:
        if (a+c)/2 < x0 or (a+c)/2 > x1:
            continue
        p, q = point(a, b), point(c, d)
        bb = (min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1]))
        out.append((bb, subs, point))
    return ((h, w) if turn in (90, 270) else (w, h)), out


def tilt(path):
    """Scheefstand waarmee de tekstherkenning het blad heeft rechtgezet (graden).

    De regels staan dan in het rechtgezette beeld (Image.rotate(hoek)). Een grote
    hoek komt van schuine belettering op een tekening en telt niet."""
    d = json.loads(Path(path).read_text(encoding='utf-8')); a = d.get('angle') or 0
    return (a if .2 < abs(a) <= 8 else 0)+slope(d['lines'])


def slope(lines):
    """Wat er na het rechtzetten nog aan scheefstand over is, uit lange tekstregels."""
    found = []
    for ws in lines:
        if len(ws) < 6 or not isinstance(ws[0], list) or ws[-1][1]-ws[0][1] < 380:
            continue
        pts = [(w[1]+w[3]/2, w[2]+w[4]) for w in ws if not re.search(r'[gjpqyQ,;()ç§/]', str(w[0])) and w[4] > 8]
        if len(pts) < 4:
            continue
        mx = sum(p[0] for p in pts)/len(pts); my = sum(p[1] for p in pts)/len(pts)
        v = sum((p[0]-mx)**2 for p in pts)
        found.append(math.degrees(math.atan(sum((p[0]-mx)*(p[1]-my) for p in pts)/v)))
    a = statistics.median(found) if len(found) >= 4 else 0
    return a if .06 < abs(a) < 2.5 else 0


def straighten(shapes, size, angle):
    """Draai de vormen mee, zodat tekst en tekening in hetzelfde rechte blad staan."""
    if not angle:
        return shapes
    cx, cy = size[0]/2, size[1]/2; c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    out = []
    for bb, subs, point in shapes:
        def turned(x, y, point=point):
            x, y = point(x, y); x -= cx; y -= cy
            return cx+c*x+s*y, cy-s*x+c*y
        ps = [turned(q[k], q[k+1]) for sub in subs for q in sub for k in range(0, len(q), 2)]
        xs, ys = [p[0] for p in ps], [p[1] for p in ps]
        out.append(((min(xs), min(ys), max(xs), max(ys)), subs, turned))
    return out


def ocr_lines(path, size=None):
    """Tekstregels; een bijschrift dat aan een zinsregel vastzit wordt losgemaakt."""
    lines = []
    raw = json.loads(Path(path).read_text(encoding='utf-8'))['lines']
    raw = [[ws] if ws and not isinstance(ws[0], list) else ws for ws in raw]
    turn = math.radians(slope(raw)) if size else 0
    c, s = math.cos(turn), math.sin(turn)
    for words in raw:
        if turn:
            moved = []
            for w in words:
                x, y = w[1]+w[3]/2-size[0]/2, w[2]+w[4]/2-size[1]/2
                moved.append([w[0], size[0]/2+c*x+s*y-w[3]/2, size[1]/2-s*x+c*y-w[4]/2, w[3], w[4]])
            words = moved
        part = []
        for w in words:
            if part:
                gap = w[1]-(part[-1][1]+part[-1][3])
                if (gap > 34 and w[4] < 40) or (re.match(r'Fig[.:]?\d*[a-z]?\.?$', w[0]) and (gap > 13 or part[-1][0].endswith('.') or (gap > 6 and is_caption(' '.join(p[0] for p in part))))) \
                        or (gap > 17 and is_caption(' '.join(p[0] for p in part))):
                    lines.append(part); part = []
            part.append(w)
        if part:
            lines.append(part)
    # Een bijschrift naast een tekstkolom: knip op de linkerkant van die kolom.
    edges = [(ws[0][1], ws[0][2]) for ws in lines if len(ws) >= 3]
    cut = []
    for ws in lines:
        if is_caption(' '.join(w[0] for w in ws)) or (len(ws) > 4 and statistics.median(w[4] for w in ws[:2]) <= 14):
            for k in range(1, len(ws)):
                gap = ws[k][1]-ws[k-1][1]-ws[k-1][3]
                near = sum(1 for x, y in edges if abs(x-ws[k][1]) < 5 and 0 < abs(y-ws[k][2]) < 110)
                if gap > 6 and near >= 2:
                    cut += [ws[:k], ws[k:]]; break
            else:
                cut.append(ws)
        else:
            cut.append(ws)
    lines = cut
    out = []
    for ws in lines:
        x0 = min(w[1] for w in ws); x1 = max(w[1]+w[3] for w in ws)
        y0 = min(w[2] for w in ws); y1 = max(w[2]+w[4] for w in ws)
        out.append({'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 'words': ws, 'text': ' '.join(w[0] for w in ws), 'kind': ''})
    out.sort(key=lambda l: (l['y0'], l['x0']))
    return out


def wordlike(line):
    ws = [w[0] for w in line['words']]
    good = [w for w in ws if re.fullmatch(r"[('„\"]?[A-Za-zÀ-ÿ'’]?[a-zà-ÿ'’-]+[.,;:)\"”'’]*", w)]
    return len(ws), len(good)/len(ws)


@functools.lru_cache(maxsize=None)
def is_head(letters, heads):
    m = difflib.SequenceMatcher(None, '', letters)
    for hd in heads:
        m.set_seq1(hd)
        if m.real_quick_ratio() > .72 and m.quick_ratio() > .72 and m.ratio() > .72:
            return True
    return False


def classify(lines, page, heads, h):
    """Kopregel, bijschrift, lopende tekst of (de rest) belettering in een tekening."""
    folio = str(page.get('folio') or '')
    for l in lines:
        t = l['text'].strip()
        if l['y0'] < h*.135:
            letters = re.sub(r'[^A-Z]', '', t.upper())
            if folio and re.sub(r'\D', '', t) == folio and len(t) <= len(folio)+2:
                l['kind'] = 'head'
            elif len(letters) > 5 and is_head(letters, frozenset(heads)):
                l['kind'] = 'head'
        if not l['kind'] and re.match(r'(Wa[it]t?[ijl]?[ijt]?es|VVattjes|Watties).{0,3}Constr', t):
            l['kind'] = 'foot'
        if not l['kind'] and l['y0'] > h*.84 and re.fullmatch(r'\d{1,2}\*?', t) and page.get('folio', 0) > 20:
            l['kind'] = 'foot'
        if not l['kind'] and is_caption(t):
            l['kind'] = 'caption'
    for l in lines:
        if not l['kind']:
            n, good = wordlike(l)
            if n >= 4 and good >= .6 and l['x1']-l['x0'] > 150:
                l['kind'] = 'seed'
    # Vervolgregels van een bijschrift: klein, eronder, gecentreerd of links gelijk.
    for c in [l for l in lines if l['kind'] == 'caption']:
        last = c; c['more'] = []
        for l in sorted(lines, key=lambda l: l['y0']):
            if l is c or l['kind'] not in ('', 'seed'):
                continue
            dy = l['y0']-last['y0']
            hs = statistics.median(w[4] for w in l['words'])
            centre = abs((l['x0']+l['x1'])/2-(c['x0']+c['x1'])/2)
            near = centre < 40 or abs(l['x0']-c['x0']) < 12
            loose = not l['kind'] and centre < 16 and l['x1']-l['x0'] < 420
            if 10 < dy < 27 and ((near and hs <= 14.5) or loose):
                l['kind'] = 'more'; c['more'].append(l); last = l
    body = [l for l in lines if l['kind'] == 'seed']
    changed = True
    while changed:
        changed = False
        for l in lines:
            if l['kind']:
                continue
            for b in body:
                if 8 < abs(l['y0']-b['y0']) < 36 and (abs(l['x0']-b['x0']) < 9 or abs(l['x1']-b['x1']) < 9) and wordlike(l)[1] >= .5 \
                        and 11 <= statistics.median(w[4] for w in l['words']) <= 24:
                    l['kind'] = 'seed'; body.append(l); changed = True
                    break
    # Korte regels los van de rest ('Sommigen', 'beenen worden op'): boektekst als
    # ze op de kantlijn van de kolom beginnen of eindigen en gewoon zetsel zijn.
    left = [b['x0'] for b in body]; right = [b['x1'] for b in body]
    for l in lines:
        if l['kind'] or l.get('angle'):
            continue
        t = l['text']; size = statistics.median(x[4] for x in l['words'])
        small = re.findall(r'[a-zà-ÿ]{2,}', t)
        share = sum(map(len, small))/max(1, len(re.sub(r'\W', '', t)))
        if not (11 <= size <= 24 and small and (share >= .7 and wordlike(l)[1] >= .6 or share >= .6 and len(l['words']) >= 5 and len(small) >= 3)):
            continue
        if not re.search('[aeiouy]', t):
            continue
        if len(l['words']) == 1 and not any(o is not l and o['kind'] in ('', 'seed') and 8 < abs(o['y0']-l['y0']) < 30 and wordlike(o)[1] >= .6
                                            and (abs(o['x0']-l['x0']) < 9 or abs(o['x1']-l['x1']) < 9) for o in lines):
            continue
        tail = len(small) >= 2 and re.match(r'[a-zà-ÿ]', t) and t.endswith('.')      # slot van een alinea
        if tail or sum(abs(x-l['x0']) < 7 for x in left) >= 3 or sum(abs(x-l['x1']) < 7 for x in right) >= 3:
            l['kind'] = 'seed'; l['short'] = 1
    for l in lines:
        if l['kind'] == 'seed':
            l['kind'] = 'body'
    return lines


def titles(lines, wanted):
    """Zoek de koppen uit de inhoudsopgave terug in de regels en haal ze uit de tekst.

    Geeft [(hoogte, soort, tekst)]; soort 'k' is de regel 'TWEEDE HOOFDSTUK'."""
    clean = lambda t: re.sub(r'[^a-zà-ÿ]', '', t.lower())
    found = []
    for l in lines:
        if re.fullmatch(r'\W*[A-Z]{3,}[A-Z -]*HOOFDSTUK\W*', l['text'].strip()):
            l['kind'] = 'head'; l['title'] = 1; found.append((l['y0'], 'k', l['text'].strip()))
    free = [l for l in lines if l['kind'] in ('', 'body')]
    for title, level in wanted:
        goal = clean(title); best = (0, None)
        for i in range(len(free)):
            run = []
            for l in free[i:i+4]:
                if run and l['y0']-run[-1]['y0'] > 48:
                    break
                run.append(l)
                r = difflib.SequenceMatcher(None, goal, clean(' '.join(x['text'] for x in run)), autojunk=False).ratio()
                if r > best[0]:
                    best = (r, run[:])
        if best[0] > .78:
            for l in best[1]:
                l['kind'] = 'head'; l['title'] = 1
            y = best[1][0]['y0']
        else:
            y = found[-1][0]+1 if found else -100
        found.append((y, 'h', ' '.join(title.split())))
        free = [l for l in free if l['kind'] != 'head']
    return found


def overlap(a0, a1, b0, b1):
    return min(a1, b1)-max(a0, b0)


def clusters(boxes, gap):
    """Voeg rechthoeken samen die op minder dan `gap` van elkaar liggen."""
    cell = 24; grid = {}
    pad = gap/2
    parent = list(range(len(boxes)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for i, (a, b, c, d) in enumerate(boxes):
        # Lange lijnen alleen langs hun rand in het raster, dat houdt het snel.
        for gx in range(int((a-pad)//cell), int((c+pad)//cell)+1):
            for gy in range(int((b-pad)//cell), int((d+pad)//cell)+1):
                grid.setdefault((gx, gy), []).append(i)
    for items in grid.values():
        for k, i in enumerate(items):
            for j in items[k+1:]:
                ri, rj = find(i), find(j)
                if ri != rj:
                    p, q = boxes[i], boxes[j]
                    if overlap(p[0], p[2], q[0], q[2]) > -gap and overlap(p[1], p[3], q[1], q[3]) > -gap:
                        parent[ri] = rj
    groups = {}
    for i in range(len(boxes)):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())


# Een rekenboek staat vol formules en tabellen; daar telt alleen een groep vormen met echt lijnwerk als tekening.
FORMULES = False


def lijnwerk(bs):
    """Staat er in deze groep vormen een tekening, of zijn het tekens en breukstrepen?"""
    size = [(b[2]-b[0], b[3]-b[1]) for b in bs]
    if any(w > 34 and h > 34 for w, h in size):
        return True
    return sum(h > 44 and w < 12 for w, h in size) >= 2 and sum(w > 60 and h < 12 for w, h in size) >= 2


def find_figures(page, lines, size, shapes, area, band=None):
    """Geef per blad de figuren: nummer, bijschrift, rechthoek en vormen."""
    w, h = size
    ax0, ay0, ax1, ay1 = area
    text = [l for l in lines if l['kind'] in ('body', 'head', 'foot', 'caption', 'more')]
    column = sorted((l for l in lines if l['kind'] == 'body'), key=lambda l: l['y0'])
    gaps = []
    for i, l in enumerate(column):
        for m in column[i+1:]:
            dy = m['y0']-l['y0']
            if dy > 135:
                break
            if dy > 34 and (abs(l['x0']-m['x0']) < 14 or abs(l['x1']-m['x1']) < 14):
                gaps.append((max(l['x0'], m['x0'])-9, l['y0'], min(l['x1'], m['x1'])+12, m['y1']))
        # Letters links of rechts van een regel die korter is dan zijn buren.
        for m in column:
            if m is not l and 15 < abs(m['y0']-l['y0']) < 34 and (abs(l['x0']-m['x0']) < 14 or abs(l['x1']-m['x1']) < 14):
                gaps.append((min(l['x0'], m['x0'])-9, l['y0']-7, max(l['x1'], m['x1'])+12, l['y1']+7))
    # Een bijschrift of tekening binnen zo'n vlak houdt zijn eigen vormen.
    solid = [k[0] for k in shapes if k[0][2]-k[0][0] > 60 or k[0][3]-k[0][1] > 40]
    gaps = [g for g in gaps if not any(overlap(g[0]+16, g[2]-16, b[0], b[2]) > 0 and overlap(g[1]+8, g[3]-8, b[1], b[3]) > 0 for b in solid)]
    keep = []
    for bb, subs, point in shapes:
        a, b, c, d = bb
        if a < ax0 or c > ax1 or b < ay0 or d > ay1:
            continue
        if c-a < 1.6 and d-b < 1.6:
            continue
        mx, my = (a+c)/2, (b+d)/2
        if d-b < 34 and c-a < 60 and any(l['x0']-7 <= mx <= l['x1']+9 and l['y0']-6 <= my <= l['y1']+6 for l in text):
            continue
        if d-b < 30 and c-a < 44 and any(g[0] <= mx <= g[2] and g[1] <= my <= g[3] for g in gaps):
            continue
        keep.append((bb, subs, point))
    if band:
        # Letters van de kopregel die de OCR miste: klein, in de kopstrook en
        # boven alles wat bij de tekening hoort.
        rest = [k[0][1] for k in keep if k[0][3]-k[0][1] > 30 or k[0][2]-k[0][0] > 70]
        if rest:
            top = min(rest)
            keep = [k for k in keep if not (k[0][3]-k[0][1] <= 30 and band[0] < (k[0][1]+k[0][3])/2 < band[1] and (k[0][1]+k[0][3])/2 < top+6)]
    groups = []
    for ids in clusters([k[0] for k in keep], 13):
        bs = [keep[i][0] for i in ids]
        g = [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)]
        groups.append({'box': g, 'ids': ids})
    captions = [l for l in lines if l['kind'] == 'caption']
    if FORMULES:
        for g in groups:
            g['lijn'] = lijnwerk([keep[i][0] for i in g['ids']])
    big = [g for g in groups if g['lijn']] if FORMULES else [g for g in groups if (g['box'][2]-g['box'][0]) > 22 and (g['box'][3]-g['box'][1]) > 14 or len(g['ids']) > 14]
    figs = []
    for c in captions:
        rows = [c]+c.get('more', [])
        figs.append({'nums': numbers(' '.join(r['text'] for r in rows)), 'caption': plain(' '.join(r['text'] for r in rows)), 'rows': [plain(r['text']) for r in rows], 'groups': [],
                     'cap': [min(r['x0'] for r in rows), c['y0'], max(r['x1'] for r in rows), max(r['y1'] for r in rows)]})
    have = {n for f in figs for n in f['nums']}
    missed = [t.strip() for t in page['text'].split('\n') if is_caption(t) and not set(numbers(t)) & have]
    loose = []
    bodies = [l for l in lines if l['kind'] == 'body']
    for g in big:
        a, b, c, d = g['box']; best = None
        for f in figs:
            x0, y0, x1, y1 = f['cap']
            ov = overlap(a, c, x0, x1)
            under = y0-d                      # bijschrift onder de tekening
            if under > -16:
                between = sum(1 for l in bodies if l['y0'] > d-4 and l['y1'] < y0+4 and overlap(l['x0'], l['x1'], max(a, x0), min(c, x1)) > 25)
                other = sum(1 for o in figs if o is not f and o['cap'][1] > d-4 and o['cap'][3] < y0 and overlap(*(o['cap'][0], o['cap'][2]), a, c) > 0)
                cost = max(under, 0)+(0 if ov > 0 else 2.2*-ov+20)+between*60+other*400
            else:                             # bijschrift naast of boven de tekening
                cost = 260+max(b-y1, 0)*3+max(-ov, 0)
            if best is None or cost < best[0]:
                best = (cost, f)
        if best and (best[0] < 330 if FORMULES else best[0] < 900 or len(figs) == 1):
            best[1]['groups'].append(g)
        else:
            loose.append(g)
    if FORMULES:
        # Losse tekeningen elk apart; een tabel zonder bijschrift blijft gewoon deel van het blad.
        for ids in clusters([g['box'] for g in loose], 45):
            gs = [loose[i] for i in ids]; own = [keep[i][0] for g in gs for i in g['ids']]
            q = [min(b[0] for b in own), min(b[1] for b in own), max(b[2] for b in own), max(b[3] for b in own)]
            if sum(q[0] < x[1] < q[2] and q[1] < x[2] < q[3] for l in lines for x in l['words']) <= 30 and q[2]-q[0] > 110 and q[3]-q[1] > 80:
                figs.append({'nums': [], 'caption': '', 'groups': gs, 'cap': None})
    elif loose:
        text = missed[0] if len(missed) == 1 and len(missed[0]) < 220 else ''
        figs.append({'nums': numbers(text), 'caption': text, 'groups': loose, 'cap': None})
    out = []
    for f in figs:
        if not f['groups']:
            out.append({**f, 'box': None, 'shapes': []}); continue
        bx = [g['box'] for g in f['groups']]
        box = [min(b[0] for b in bx), min(b[1] for b in bx), max(b[2] for b in bx), max(b[3] for b in bx)]
        # Een hoofdstuktitel of losse vlek is geen tekening.
        title = [l for l in lines if l['y0'] < box[3] and l['y1'] > box[1] and overlap(l['x0'], l['x1'], box[0], box[2]) > .55*(box[2]-box[0])]
        if not f['nums'] and box[3]-box[1] < 90 and title:
            continue
        glyphs = sum(1 for g in f['groups'] for i in g['ids'] if keep[i][0][2]-keep[i][0][0] < 44 and keep[i][0][3]-keep[i][0][1] < 32)
        if not f['nums'] and glyphs == sum(len(g['ids']) for g in f['groups']):
            continue
        if not f['nums'] and glyphs > .96*sum(len(g['ids']) for g in f['groups']) and len(page['text']) > 260:
            continue
        if not f['nums'] and (box[2]-box[0] < 60 or box[3]-box[1] < 40 or sum(len(g['ids']) for g in f['groups']) < 8):
            continue
        ids = {i for g in f['groups'] for i in g['ids']}
        # Kleine losse letters en maatcijfers binnen de rechthoek horen erbij.
        mine = {id(g) for g in f['groups']}
        others = [g for g in big if id(g) not in mine]
        for g in groups:
            if g in big:
                continue
            a, b, c, d = g['box']; mx, my = (a+c)/2, (b+d)/2
            r = 30 if FORMULES else 14
            if box[0]-r <= mx <= box[2]+r and box[1]-r <= my <= box[3]+r and \
               not any(o['box'][0] <= mx <= o['box'][2] and o['box'][1] <= my <= o['box'][3] for o in others):
                ids.update(g['ids'])
        sh = [keep[i] for i in sorted(ids)]
        box = [min(s[0][0] for s in sh), min(s[0][1] for s in sh), max(s[0][2] for s in sh), max(s[0][3] for s in sh)]
        out.append({**f, 'box': box, 'shapes': sh})
    # Bijschriften die alleen in de bestaande tekst staan: bij het buurnummer.
    drawn = [f for f in out if f['box'] and f['nums']]
    seen = {n for f in out for n in f['nums']}
    for t in missed:
        ns = [n for n in numbers(t) if n not in seen]
        t = t if len(t) < 130 else re.match(r'.{0,110}\S*', t)[0].split('. ')[0]+'.'
        if ns and drawn:
            lead = lambda n: int(re.match(r'\d+', n)[0])
            host = min(drawn, key=lambda f: min(abs(lead(a)-lead(ns[0])) for a in f['nums']))
            if min(abs(lead(a)-lead(ns[0])) for a in host['nums']) <= 6:
                host.setdefault('also', []).append({'nums': ns, 'caption': t, 'box': None}); seen.update(ns)
    # Volledige reeks uit de bestaande tekst als de regel met plaats korter is.
    for t in page['text'].split('\n'):
        if is_caption(t):
            ns = numbers(t)
            for f in out:
                if f['nums'] and f['nums'][0] == ns[0] and len(ns) > len(f['nums']):
                    f['nums'] = ns
    # Twee bijschriften bij een samenhangende tekening: verwijs naar dezelfde.
    drawn = [f for f in out if f['box']]
    for f in out:
        if not f['box'] and drawn:
            x, y = (f['cap'][0]+f['cap'][2])/2, (f['cap'][1]+f['cap'][3])/2
            host = min(drawn, key=lambda o: max(o['box'][0]-x, 0, x-o['box'][2])+max(o['box'][1]-y, 0, y-o['box'][3]))
            host.setdefault('also', []).append(f)
    return [f for f in out if f['box']]


def text_areas(pages_lines, sizes):
    """Zetspiegel per kant, uit alle regels lopende tekst van het boek."""
    area = {}
    for side in 'LR':
        eigen = [l for pid, lines in pages_lines.items() if pid[-1] == side and not sizes[pid][2] for l in lines if l['kind'] == 'body' and len(l['words']) > 3]
        ls = [l for l in eigen if l['x1']-l['x0'] > 700]
        if len(ls) < .15*len(eigen):        # twee kolommen of een smalle bladzijde
            vol = statistics.quantiles([l['x1']-l['x0'] for l in eigen], n=10)[7]; ls = [l for l in eigen if .85*vol < l['x1']-l['x0'] < 1.1*vol]
        if not ls:
            continue
        xs = sorted(l['x0'] for l in ls); xe = sorted(l['x1'] for l in ls)
        ys = sorted(l['y0'] for l in ls); ye = sorted(l['y1'] for l in ls)
        k = len(ls)//40
        area[side] = [xs[k], ys[k], xe[-1-k], ye[-1-k]]
    return area
