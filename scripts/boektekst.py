"""Bouw per blad de leestekst op uit tekstregels met hun plaats.

Twee herkenningen controleren elkaar: de bestaande uitgave (met handmatige
correcties) en de regels met plaats. Bij verschil wint het woord dat in de reeks
vaker voorkomt; op nagekeken bladen wint de bestaande uitgave.
"""
import re, statistics
from collections import Counter
from difflib import SequenceMatcher

from boekfiguren import CAPTION

WORD = re.compile(r"[A-Za-zÀ-ÿ]+(?:['’][a-z]+)?")


def vocabulary(texts):
    count = Counter()
    for t in texts:
        count.update({w.lower() for w in WORD.findall(t)})
    return count


def known(tokens, vocab):
    """Aandeel tekens in woorden die op meer bladen van de reeks voorkomen."""
    good = total = 0
    for t in tokens:
        ws = WORD.findall(t); n = len(t)
        total += n
        junk = len(re.findall(r'[^\wÀ-ÿ.,;:()\-—–\'’"„”%§/±°²³¹*=+]', t))
        if ws and not junk:
            good += n*min(1, min(vocab[w.lower()] for w in ws)/4)
        elif re.fullmatch(r'[(„"]?[\d.,:/×x—–-]+[).,;:]*', t):
            good += n*.8
    return good/total if total else 0


def paragraphs(lines):
    """Regels naar alinea's. Een korte slotregel of een kop sluit de alinea af."""
    body = [l for l in lines if l['kind'] == 'body']
    body.sort(key=lambda l: l['y0'])
    rows = []
    for l in body:
        if rows and abs(l['y0']-rows[-1][0]['y0']) < 11 and all(l['x0'] > m['x1']-6 or l['x1'] < m['x0']+6 for m in rows[-1]):
            rows[-1].append(l)
        else:
            rows.append([l])
    flat = []
    for r in rows:
        r.sort(key=lambda l: l['x0'])
        flat.append({'text': ' '.join(l['text'] for l in r), 'x0': r[0]['x0'], 'x1': r[-1]['x1'], 'y0': r[0]['y0'], 'y1': r[0]['y1'],
                     'h': statistics.median(w[4] for l in r for w in l['words'])})
    out = []; cur = []
    def close():
        if cur:
            out.append({'rows': cur[:], 'y0': cur[0]['y0'], 'y1': cur[-1]['y1']}); cur.clear()
    for i, l in enumerate(flat):
        head = re.match(r'^[§$S]\s?\d+\*?[.,]?\s', l['text']) and l['x1']-l['x0'] < 700
        if cur:
            prev = cur[-1]
            same = [m['x1'] for m in flat[max(0, i-4):i+3] if m is not prev and abs(m['y0']-prev['y0']) < 80]
            right = min([statistics.median(same)] + [l['x1']+60]) if same else prev['x1']
            short = prev['x1'] < right-28 and re.search(r'[.:;!?)"”\d]\W?$', prev['text'])
            if short or head or cur[0].get('head') or l['y0']-prev['y0'] > 120 or re.match(r'^[1-9l][\')]\s?\)?\s*[A-ZF]', l['text']):
                close()
        l = {**l, 'head': bool(head)}
        cur.append(l)
    close()
    return out


def join(rows, vocab):
    """Regels aaneen, met afbreekstreepjes opgelost."""
    toks = []
    for r in rows:
        ws = r['text'].split()
        if toks and ws and re.search(r'[a-zà-ÿ][-—]$', toks[-1]) and re.match(r'[a-zà-ÿ]', ws[0]):
            stem = toks[-1][:-1]
            if re.fullmatch(r'(en|of|tot|als)[,.]?', ws[0]):
                toks[-1] = stem+'-'
            else:
                whole = (WORD.findall(stem) or [''])[-1].lower()+(WORD.findall(ws[0]) or [''])[0].lower()
                parts = [(WORD.findall(stem) or [''])[-1].lower(), (WORD.findall(ws[0]) or [''])[0].lower()]
                hyphen = vocab[whole] == 0 and all(vocab[x] > 12 for x in parts) and len(stem.split('-')) > 1
                toks[-1] = stem+('-' if hyphen else '')+ws[0]
                ws = ws[1:]
        toks += ws
    return toks


def tidy(text):
    text = re.sub(r'\s+([,.;:)])', r'\1', text)
    text = re.sub(r'\(\s+', '(', text)
    text = re.sub(r'(?<=[a-z])\((?=fig|zie|bl)', ' (', text)
    text = re.sub(r'([Ff]ig)[.,:]\s*(?=\d)', r'\1. ', text)
    text = re.sub(r'(?<=\d)\s*—\s*(?=\d)', '—', text)
    text = re.sub(r'\bVVattjes\b', 'Wattjes', text)
    text = re.sub(r'\bSch[.,]\s*[Il1]\s*:\s*([\dIO]+)', lambda m: 'Sch. 1 : '+m.group(1).replace('I', '1').replace('O', '0'), text)
    text = re.sub(r'\bII?JZ', 'IJZ', text)
    return re.sub(r'\s{2,}', ' ', text).strip()


def reconcile(blocks, page, vocab):
    """Vergelijk alle woorden van het blad met de bestaande uitgave."""
    rows = [t for t in re.split(r'\n+', page['text']) if not (CAPTION.match(t.strip()) and len(t) < 160) and not re.match(r'\W*Wa?t?t?jes.{0,3}Constr', t)]
    old = re.sub(r'W\S{4,6}, Constr\. Geb\S*( [IVXl]+\.?)?', '', re.sub(r'\$\s?(?=\d)', '§ ', '\n'.join(rows))).split()
    new = [(t, k) for k, b in enumerate(blocks) if not b.get('fixed') for t in b['toks']]
    if not old:
        return
    norm = lambda t: re.sub(r'[^\wà-ÿ]', '', t.lower().replace('ĳ', 'ij'))
    sm = SequenceMatcher(None, [norm(t) for t in old], [norm(t) for t, _ in new], autojunk=False)
    out = [[] for _ in blocks]
    trust = .35 if page.get('reviewed') else .12 if page.get('revised') else -.04
    for tag, a, b, c, d in sm.get_opcodes():
        o, n = old[a:b], new[c:d]
        if tag == 'equal':
            for x, (y, k) in zip(o, n):
                # Zelfde letters: neem de leestekens van het nette woord.
                out[k].append(x if page.get('reviewed') or (known([x], vocab) > known([y], vocab)) else y)
        elif tag == 'insert':
            for y, k in n:
                if page.get('reviewed') and known([y], vocab) < .5:
                    continue
                out[k].append(y)
        elif tag == 'delete':
            # Woorden die de tweede herkenning oversloeg, maar geen beeldresten.
            if new and len(o) >= 2 and known(o, vocab) > .85 and not re.search(r'[A-Z]{4}|[=_|]', ' '.join(o)):
                k = new[min(c, len(new)-1)][1]
                if blocks[k]['type'] == 'p' and c and c < len(new) and new[c-1][1] == k and not re.search(r'\bFig[.:]', ' '.join(o)):
                    out[k] += o
        else:
            ks = {k for _, k in n}
            if len(ks) == 1 and len(o) <= 2.2*len(n)+1 and known(o, vocab)+trust > known([y for y, _ in n], vocab):
                out[ks.pop()] += o
            else:
                for y, k in n:
                    out[k].append(y)
    for b, t in zip(blocks, out):
        if t:
            b['toks'] = t


def build(page, lines, figures, vocab, heads=()):
    """Blokken in leesvolgorde: koppen, alinea's, noten en figuren met bijschrift."""
    paras = paragraphs(lines)
    blocks = []
    for p in paras:
        text = ' '.join(r['text'] for r in p['rows'])
        kind = 'h' if p['rows'][0]['head'] else 'n' if re.match(r'^[1-9l*]{1,2}[\')]\s?\)?\s*\S', text) and p['rows'][0]['h'] < 15.5 else 'p'
        blocks.append({'type': kind, 'toks': join(p['rows'], vocab), 'y0': p['y0'], 'y1': p['y1']})
    for f in figures:
        caps = [f]+f.get('also', [])
        toks = []
        for c in caps:
            toks += join([{'text': r} for r in c.get('rows') or ([c['caption']] if c['caption'] else [])], vocab)
        blocks.append({'type': 'f', 'toks': toks, 'fig': f, 'y0': f['box'][1], 'y1': f['box'][3]})
    for y, kind, text in heads:
        blocks.append({'type': 'h' if kind == 'h' else 'p', 'toks': text.split(), 'y0': y, 'y1': y+16, 'fixed': 1})
    order = sorted([b for b in blocks if b['type'] != 'f'], key=lambda b: b['y0'])
    figs = sorted([b for b in blocks if b['type'] == 'f'], key=lambda b: (b['y0'], b['fig']['box'][0]))
    for f in figs:
        # Zet de tekening op de alineagrens die het dichtst bij haar plaats ligt.
        text = [b for b in order if b['type'] != 'f']
        spots = [(abs(b['y0']-f['y0']), k) for k, b in enumerate(order) if b['type'] != 'f']
        if text:
            spots.append((abs(text[-1]['y1']-f['y0']), len(order)))
        at = min(spots)[1] if spots else len(order)
        # Een zin die van het vorige blad doorloopt gaat voor een tekening in de kolom.
        if at == 0 and text and f['fig']['box'][2]-f['fig']['box'][0] < 470 and f['y0'] > order[0]['y0']+20 \
                and re.match(r'[a-zà-ÿ]', ' '.join(order[0].get('toks') or ['A'])):
            at = 1
        while at < len(order) and order[at]['type'] == 'f':
            at += 1
        if at < len(order) and at and order[at-1]['type'] == 'h':
            at -= 1
        order.insert(at, f)
    reconcile(order, page, vocab)
    out = []
    for b in order:
        text = tidy(' '.join(b['toks']))
        if b['type'] == 'h':
            text = re.sub(r'^[$S]\s?(?=\d)', '§ ', text)
        if b['type'] == 'f':
            out.append(['f', b['fig']['file'], text])
        elif text:
            out.append([b['type'], text])
    return out
