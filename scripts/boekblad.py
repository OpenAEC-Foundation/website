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


# Vanaf welke grijswaarde iets inkt is (hoger bij een letter met dunne ophalen), en of een blad met zijn eigen regels meegroeit.
# MARGE: strook naast de zetspiegel met artikelnummers en dergelijke (links, boven, rechts, onder).
KORT = set('''de en in is te of op om er ze we zo na al nu ja af je me ga ca nr mm cm km dm kg
 het een van dat die aan bij als met men den der des tot uit per dan dit hun kan mag zal was nog wel zie fig dus zij hij wij ten ter toe ook art blz enz oud ons wat wie hoe
 niet min max hem had bv drs prof ing lid los nut as net ver elk elke wijl mits pas dag jaar week zes een twee nen din nbn gbv blad deel zijn waar gem
 und ist das dem ein bei mit von zur zum auf aus für die wie nur man vom ich ihr war hat bis so da es er zu an im am ob um wo tab'''.split())
# STREEP: hoe veel lichter dan het papier een min- of breukstreep nog mag zijn; laag voor een bleke druk.
# UITLOOP: de zetspiegel groeit mee met tabellen en kopregels die eruit steken; UITLOPERS: alleen op deze bladen.
INKT, RUIM, MARGE, FORMULES, STREEP = .72, False, (0, 0, 0, 0), False, .05
UITLOOP, UITLOPERS = False, ()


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
    if RUIM:
        text = re.sub(r'(\w)\s?(?:[.·…]\s?){3,}', r'\1 ', text)
    return re.sub(r'\$\s?(?=\d)', '§ ', text).split()


def words_of(lines, page, vocab, titles=()):
    """Alle woorden op hun plaats, verbeterd met de bestaande uitgave.

    Geeft per woord [regel, tekst, x, y, w, h, zeker]."""
    out = []
    for n, l in enumerate(lines):
        for w in l['words']:
            t, x, wide = str(w[0]), w[1], w[3]; punt = re.fullmatch(r'(.*[^\W\d_].*?)(\s?[.·…]){3,}', t)
            if punt and RUIM:       # de puntjes in een inhoudsopgave blijven beeld
                maat = [q[3]/len(str(q[0])) for q in l['words'] if len(str(q[0])) > 3 and '..' not in str(q[0])]
                t = punt[1].rstrip(' .'); wide = min(wide, len(t)*(statistics.median(maat) if maat else .5*w[4]))
            out.append([n, t, x, w[2], wide, w[4], False])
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
    # Rekenboek: getallen, symbolen, eenheden met een macht en losse letters blijven het beeld van het blad.
    if FORMULES:
        maat = {}
        for w in out:
            if len(w[1]) > 3:
                maat.setdefault(w[0], []).append(w[4]/len(w[1]))
        for w in out:
            kort = norm(w[1]); breed = maat.get(w[0])
            if len(kort) < 4 and kort.isalpha() and kort not in KORT:           # een letter met index leest als een kort woord
                w[6] = False
            if breed and w[4] > 1.5*statistics.median(breed)*len(w[1])+10:      # er staat meer in het vak dan de tekst zegt
                w[6] = False
            if len(kort) < 2 or re.search(r'\d|[=+<>√Σ∫/*]|%.', w[1]):
                w[6] = False
    for w in out:
        t = w[1]
        if len(t) > 3 and sum(c.isupper() for c in t) >= .6*sum(c.isalpha() for c in t) > 2:
            w[1] = t.upper()
    return out


def kapitaal(lines, im, log=None):
    """Letters met dezelfde vorm (s/S, o/O, v/V) leest de herkenning vaak als hoofdletter: de hoogte op de scan beslist."""
    a = np.asarray(im.convert('L')); a = a < .72*np.percentile(a, 80); n = 0; einde = True
    links = statistics.median([l['x0'] for l in lines]) if lines else 0
    for l in lines:
        ws = [[0, str(w[0]), *w[1:5]] for w in l['words']]
        base, size = baseline(ws) if len(ws) > 2 else (0, 0)
        for i, (w, o) in enumerate(zip(ws, l['words'])):
            t = w[1]; begin = einde or not i and size and l['x0'] > links+.6*size
            einde = bool(re.search(r'[.:?!]\W*$', t)) or len(ws) < 3
            if not size or begin or len(t) < 2 or t[0] not in 'SOVWZCU' or not re.match(r'[a-zà-ÿ]', t[1]):
                continue        # na een punt of aan het begin van een alinea hoort een hoofdletter
            x, y = int(w[2]), int(w[3]); c = a[max(0, y-2):int(base)+1, max(0, x-2):x+int(w[4])]
            marks, k = ndimage.label(c, np.ones((3, 3)))
            vak = [s for s in ndimage.find_objects(marks) if s[0].stop-s[0].start > .12*size]
            groot = [s for s in vak if s[0].stop-s[0].start > .25*size]
            if not groot:
                continue
            s = min(groot, key=lambda s: s[1].start)
            # Bij een lichte druk valt de letter in stukken uiteen: neem alles wat erboven en eronder staat mee.
            deel = [q for q in vak if min(q[1].stop, s[1].stop)-max(q[1].start, s[1].start) > .5*min(q[1].stop-q[1].start, s[1].stop-s[1].start)]
            h = (max(q[0].stop for q in deel)-min(q[0].start for q in deel))/size
            if log is not None:
                log.append((round(h, 2), t, i))
            if s[1].stop-s[1].start < 1.05*size and h < (.545 if i else .52):
                nieuw = t[0].lower()+t[1:]; l['text'] = l['text'].replace(t, nieuw, 1); o[0] = nieuw; n += 1
    return n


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
        if RUIM and len(full) < 40:      # de scans liggen telkens anders: neem de gewone regelbreedte
            alle = [l for pid, ls in pages.items() if pid[-1] == side for l in ls if l['kind'] == 'body' and len(l['words']) > 3]
            vol = statistics.quantiles([l['x1']-l['x0'] for l in alle], n=10)[7] if len(alle) > 40 else 0
            full = [l for l in alle if vol*.9 < l['x1']-l['x0'] < vol*1.1] if vol > .6*(a[2]-a[0]) else full
        if len(full) < 40:      # twee kolommen: geen regel over de volle breedte
            out[side] = list(a); continue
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


def strepen(q, n, kort=8):
    """Dunne liggende strepen (min, is, breukstreep, tabellijn), ook als de druk er bijna weg is.

    q is de scan gedeeld door het papier. Een streep is over zijn hele lengte iets donkerder dan het
    papier erboven en eronder. Geeft de kracht (0 tot 1) van de lange strepen die in n te licht zijn, en de
    plaats en diepte van de korte (een teken: min, plus, is)."""
    q = np.minimum(q, 1.02); lang = ndimage.uniform_filter1d(q, 7, axis=1); smal = ndimage.uniform_filter1d(q, 3, axis=1)
    b = ndimage.uniform_filter1d(lang, 3, axis=0); om = np.minimum(np.roll(b, 5, axis=0), np.roll(b, -5, axis=0))
    d = om-lang; k, m = ndimage.label((d > STREEP) & (om-smal > STREEP), np.ones((3, 3)))
    donker = ndimage.maximum_filter1d(n < .5, 7, axis=0)       # inkt vlak boven of onder: dan hoort de streep bij een letter
    licht, tekens = np.zeros_like(q), []
    for i, s in enumerate(ndimage.find_objects(k), 1):
        h, w = s[0].stop-s[0].start, s[1].stop-s[1].start
        if w < kort or h > 5+w*.03 or w < 2*h:
            continue
        in_ = k[s] == i
        if w < 30 and donker[s][:, in_.any(axis=0)].any(axis=0).mean() > .25:
            continue
        # Alleen wat na het schonen te licht blijft: letters en stevige lijnen zijn al goed.
        if np.median(np.where(in_, n[s], 1).min(axis=0)) > INKT-.27:
            top = np.where(in_, d[s], 0)
            if w < 30:
                tekens.append((s[1].start, s[0].start, s[1].stop, s[0].stop, float(np.median(top.max(axis=0))))); continue
            licht[s] = np.maximum(licht[s], np.clip(top/np.maximum(top.max(axis=0), 1e-3), 0, 1)**1.5)
    return licht, tekens


def ophalen(q, n, tekens):
    """Een te licht teken donkerder maken zonder de vorm te kiezen: het hele vakje eromheen krijgt dezelfde versterking.

    Alleen de liggende streep versterken maakt van een plus een min en van een is-teken een min."""
    zacht = ndimage.gaussian_filter(np.minimum(q, 1.02), .6); uit = n.copy()
    inkt, k = ndimage.label(n < .66, np.ones((3, 3))); vak = ndimage.find_objects(inkt)
    for x0, y0, x1, y1, diep in tekens:
        if x0 > .955*q.shape[1]:      # daar staat bij sommige scans een stempel over het blad
            continue
        m = (x1-x0)//2+2; cy = (y0+y1)//2; s = np.s_[max(0, cy-m):cy+m+1, max(0, x0-1):x1+1]
        # Letters en cijfers ernaast blijven zoals ze zijn; inkt van het teken zelf doet mee.
        eigen = [i for i in np.unique(inkt[max(0, y0-2):y1+2, x0:x1]) if i and vak[i-1][1].stop-vak[i-1][1].start <= x1-x0+3 and vak[i-1][1].start >= x0-2 and vak[i-1][1].stop <= x1+2 and vak[i-1][0].stop-vak[i-1][0].start <= x1-x0+3]
        letter = ndimage.binary_dilation((inkt[s] > 0) & ~np.isin(inkt[s], eigen), iterations=2)
        v = zacht[s]; papier = np.percentile(v, 75); ruis = max(.012, .22*diep)
        uit[s] = np.where(letter, uit[s], np.minimum(uit[s], 1-np.clip((papier-v-ruis)/max(.6*diep, .02), 0, 1)*.66))
    return uit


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
    if FORMULES:
        ground.bleek = n
        q = a/np.maximum(g, 60); v, tekens = strepen(q, n); t, _ = strepen(q.T, n.T, 30)
        n = np.minimum(ophalen(q, n, tekens), 1-.64*np.maximum(v, t.T))
    return n


def uitloop(a, x0, x1, y0, y1):
    """Hoever letters buiten de zetspiegel doorlopen: brede tabellen, kopregels en bijschriften langs de kant.

    Een letter telt mee als hij op dezelfde hoogte dicht naast een letter ligt die al meetelt, of als er een hele
    kolom letters staat. Stippen en schaduwresten langs de rug hebben niet de maat of de zwarting van een letter."""
    H, W = a.shape; k = H/1684; marks, n = ndimage.label(a < INKT, structure=np.ones((3, 3)))
    if not n:
        return x0, x1, np.zeros((0, 4))
    mee = []; size = np.bincount(marks.ravel(), minlength=n+1); zwart = ndimage.minimum(a, marks, np.arange(1, n+1)); b = []
    for i, s in enumerate(ndimage.find_objects(marks), 1):
        t, u, l, r = s[0].start, s[0].stop, s[1].start, s[1].stop
        if 7*k <= u-t <= 45*k and 3*k <= r-l <= 60*k and size[i] > 14*k*k and zwart[i-1] < .5 and y0-90*k < t and u < y1+80*k and l > 7*k and r < W-7*k:
            b.append((l, t, r, u))
    b = np.array(b, float).reshape(-1, 4)
    for kant in (0, 1):
        q = b if kant else np.stack([-b[:, 2], b[:, 1], -b[:, 0], b[:, 3]], 1); rand = x1 if kant else -x0
        binnen = q[:, 2] <= rand+3; grens = rand
        while True:
            nieuw = np.zeros(len(q), bool); met = q[binnen]
            for i in np.flatnonzero(~binnen):
                gat = q[i, 0]-met[:, 2]; hoog = np.minimum(q[i, 3], met[:, 3])-np.maximum(q[i, 1], met[:, 1])
                nieuw[i] = ((gat < 75*k) & (hoog > .4*min(18*k, q[i, 3]-q[i, 1]))).any()
            if not nieuw.any():
                break
            binnen |= nieuw
        buiten = q[~binnen]
        for i in range(len(buiten)):        # een kolom letters boven elkaar, zoals een bijschrift dat op zijn kant staat
            rij = np.abs(buiten[:, 0]-buiten[i, 0]) < 12*k
            if rij.sum() >= 12:
                grens = max(grens, buiten[rij, 2].max()); mee.append(b[~binnen][rij])
        if binnen.any():
            grens = max(grens, q[binnen, 2].max()); mee.append(b[binnen & (q[:, 2] > rand+3)])
        x0, x1 = (x0, grens) if kant else (-grens, x1)
    return x0, x1, np.concatenate(mee) if mee else np.zeros((0, 4))


def blad(page, im, lines, figs, area, vocab, titles=(), sizes=(None, None)):
    """Geef (afbeelding of None, gegevens) voor een blad."""
    turned = page.get('turn') in (90, 270)
    boxes = [f['box'] for f in figs]; spiegel = None
    a = ground(im, [f['box'] for f in figs if f['file'].endswith('.webp')]); H, W = a.shape
    text = [l for l in lines if l['kind']]
    if area and not turned:
        # Een blad met een eigen indeling (reclame, plaat) past niet in de gewone zetspiegel.
        off = sum(l['x0'] < area[0]-80 or l['x1'] > area[2]+80 for l in text)
        if page['id'] not in UITLOPERS and (off >= 3 or off and off > .2*len(text)):
            area = None
    if turned or not area:
        b = boxes+[[l['x0'], l['y0'], l['x1'], l['y1']] for l in text]
        if not b:
            return None, None
        keep = [min(x[0] for x in b)-6, min(x[1] for x in b)-6, max(x[2] for x in b)+6, max(x[3] for x in b)+6]
        if not turned and (UITLOOP or page['id'] in UITLOPERS):
            spiegel = (keep[0]-16, keep[2]+16); x0, x1, mee = uitloop(a, keep[0]+6, keep[2]-6, keep[1]+6, keep[3]-6); keep[0], keep[2] = min(keep[0], x0-6), max(keep[2], x1+6)
        frame = [keep[0]-60, keep[1]-60, keep[2]+60, keep[3]+60]
    else:
        wide = [l for l in text if l['kind'] == 'body' and l['x1']-l['x0'] > .8*(area[2]-area[0])]
        dx = statistics.median(l['x0'] for l in wide)-area[0] if len(wide) >= 3 else 0
        dx = max(-60, min(60, dx))
        area = [area[0]-MARGE[0], area[1]-MARGE[1], area[2]+MARGE[2], area[3]+MARGE[3]]
        if UITLOOP or page['id'] in UITLOPERS:
            rechts = area[2]-MARGE[2]+dx; spiegel = (area[0]+dx-22, rechts+22); x0, x1, mee = uitloop(a, area[0]+dx, rechts, area[1], area[3]); area = [x0-dx, area[1], max(x1-dx, area[2]), area[3]]
        keep = [area[0]+dx-34, area[1]-72, area[2]+dx+34, area[3]+58]
        # Niet elk blad ligt even hoog op de scan; ook het bladzijnummer hoort erbij.
        zelf = [l for l in text if len(l['words']) > 2]+[l for l in lines if re.fullmatch(r'[\d.\s—–-]{1,14}', l['text'].strip()) and not H*.1 < l['y0'] < H*.9 and area[0]+dx-20 < (l['x0']+l['x1'])/2 < area[2]+dx+20 and 6 < l['y0'] and l['y1'] < H-6]
        if RUIM and not zelf:
            # Een verder leeg blad houdt zijn kopregel.
            zelf = [l for l in lines if len(l['words']) > 4 and l['y1'] < H*.2]
            if zelf:
                keep[2] = max(keep[2], *(l['x1']+8 for l in lines if l['y1'] < H*.2 and l['x0'] > area[0] and l['x1'] < W-6), keep[2])
                spiegel = spiegel and (spiegel[0], max(spiegel[1], keep[2]+40))
        if RUIM and zelf:
            # Kopregels en tabellen die buiten de gewone spiegel steken horen er ook bij; regels van de bladzijde ernaast niet.
            zelf += [l for l in lines if sum(len(norm(str(w[0]))) > 1 for w in l['words']) > 1 and area[0]+dx-40 < (l['x0']+l['x1'])/2 < area[2]+dx+40 and 6 < l['y0'] and l['y1'] < H-6]
            # Een streep van de rug leest soms als teken voor de regel: de regel begint bij het eerste echte woord.
            ruw = []
            for l in zelf:
                echt = [w for w in l['words'] if norm(str(w[0]))]
                if len(l['words']) > 2 and l['x0'] > 6 and l['x1'] < W-6 and echt:
                    ruw.append({'x0': min(w[1] for w in echt), 'x1': max(w[1]+w[3] for w in echt)})
            keep = [min(keep[0], *(l['x0']-8 for l in ruw), keep[0]), min(keep[1], *(l['y0']-10 for l in zelf)), max(keep[2], *(l['x1']+8 for l in ruw), keep[2]), max(keep[3], *(l['y1']+10 for l in zelf))]
        for b in boxes:
            keep = [min(keep[0], b[0]-3), min(keep[1], b[1]-3), max(keep[2], b[2]+3), max(keep[3], b[3]+3)]
        frame = [area[0]+dx-105, area[1]-150, area[2]+dx+105, area[3]+130]
        frame = [min(frame[0], keep[0]-20), min(frame[1], keep[1]-20), max(frame[2], keep[2]+20), max(frame[3], keep[3]+20)]
    words = words_of(text, page, vocab, titles)
    # Vlekken en scanranden buiten het zetsel weg.
    k = [int(max(0, keep[0])), int(max(0, keep[1])), int(min(W, keep[2])), int(min(H, keep[3]))]
    clean = np.ones_like(a); clean[k[1]:k[3], k[0]:k[2]] = a[k[1]:k[3], k[0]:k[2]]
    ink = clean < INKT
    marks, count = ndimage.label(ink, structure=np.ones((3, 3)))
    slices = ndimage.find_objects(marks)
    rects = [(w[2]-3, w[3]-3, w[2]+w[4]+3, w[3]+w[5]+3) for w in words if w[6]]
    grid = {}
    for i, r in enumerate(rects):
        for gx in range(int(r[0]//40), int(r[2]//40)+1):
            for gy in range(int(r[1]//40), int(r[3]//40)+1):
                grid.setdefault((gx, gy), []).append(i)
    gone = np.zeros(count+1, bool)
    # Een letter van een woord dat scan blijft hoort niet bij de gezette regel erboven of eronder.
    scan = [(w[2], w[3], w[2]+w[4], w[3]+w[5]) for w in words if not w[6]] if RUIM else []
    regels = [(l['x0']-6, l['y0']-6, l['x1']+6, l['y1']+6) for l in lines if len(l['words']) > 1 or re.search('[A-Za-z]{5}', l['text'])] if RUIM else []
    binnen = lambda x, y, q: any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for b in q)
    # In een formule steekt een wortel of breukstreep ver buiten het woord eronder: die blijft staan.
    deel = None
    if RUIM:
        gezet = np.zeros_like(ink)
        for r in rects:
            gezet[max(0, int(r[1])):int(r[3])+1, max(0, int(r[0])):int(r[2])+1] = True
        deel = np.bincount(marks.ravel(), gezet.ravel(), count+1)/np.maximum(1, np.bincount(marks.ravel(), minlength=count+1))
    for n, s in enumerate(slices, 1):
        y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
        if y1-y0 > 40 or x1-x0 > 200 or deel is not None and deel[n] < .6:
            continue
        mx, my = (x0+x1)/2, (y0+y1)/2
        if scan and binnen(mx, my, scan):
            continue
        for i in grid.get((int(mx//40), int(my//40)), ()):
            r = rects[i]
            if r[0] <= mx <= r[2] and r[1] <= my <= r[3]:
                gone[n] = True; break
    # Losse stippen in het zetsel (papierkorrel) horen ook niet bij het boek.
    size = np.bincount(marks.ravel(), minlength=count+1)
    licht = np.concatenate([[1.], ndimage.minimum(ground.bleek, marks, np.arange(1, count+1))]) if FORMULES and count else None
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
        elif spiegel and s[0].stop-s[0].start > H/8 and (s[1].start > W-H/45 or s[1].stop < H/45):      # de rug zelf
            gone[n] = True
        elif spiegel and not spiegel[0] <= x <= spiegel[1]-(14 if s[0].stop-s[0].start > H/180 else 0) and max(s[0].stop-s[0].start, s[1].stop-s[1].start) < H/18 and not ((np.abs(mee[:, 0]+mee[:, 2]-2*x) < H/10) & (mee[:, 1]-H/60 < y) & (y < mee[:, 3]+H/60)).any():      # bindgaren en vlekjes naast het zetsel
            gone[n] = True
        elif not turned and area and not keep[0]+20 <= x <= keep[2]-20 and boxes == [] and not binnen(x, y, regels) or not turned and area and not min(area[0]+dx-22, keep[0] if RUIM else W) <= x <= max(area[2]+dx+22, keep[2] if RUIM else 0):
            gone[n] = True
        elif FORMULES and not turned and area and x > area[2]+dx-14 and licht[n] > .45 and not binnen(x, y, scan) and not (s[1].stop-s[1].start > 8 and s[0].stop-s[0].start < 5 and x < area[2]+dx-4 and binnen(x, y, regels)):      # lichte stempel langs de rand
            gone[n] = True
        elif regels and not turned and area and not area[0]+dx-22 <= x <= area[2]+dx+22 and not binnen(x, y, regels):      # schaduw van de rug naast het zetsel
            gone[n] = True
    gone[0] = False
    wipe = ndimage.binary_dilation(gone[marks], iterations=2)
    keepers = ndimage.binary_dilation((marks > 0) & ~gone[marks], iterations=1)
    if FORMULES and not turned and area:
        # Een stempel dwars door het laatste woord van de regel: dat woord is gezet, dus daar hoeft geen inkt te blijven.
        for w in words:
            if w[6] and w[2]+w[4] > area[2]+dx-16:
                v = np.s_[max(0, int(w[3])-1):int(w[3]+w[5])+2, max(0, int(w[2])-1):int(max(w[2]+w[4]+3, keep[2]))]
                wipe[v] = True; keepers[v] = False
    clean[wipe & ~keepers] = 1
    zone = np.zeros_like(ink)
    for b in boxes:
        zone[max(0, int(b[1])-4):int(b[3])+5, max(0, int(b[0])-4):int(b[2])+5] = True
    clean[~zone & ~keepers & (clean > INKT-.17)] = 1
    # Regels opbouwen: grondlijn, korps en letterstijl.
    rows = {}
    for w in words:
        rows.setdefault(w[0], []).append(w)
    info = {n: baseline(ws) for n, ws in rows.items()}
    def usual(kinds):
        v = [info[n][1] for n in rows if text[n]['kind'] in kinds and info[n][1] and len(rows[n]) > 3]
        return statistics.median(v) if v else None
    main, small = sizes[0] or usual(('body',)), sizes[1] or usual(('caption', 'more'))
    # Een blad in een kleiner korps (inhoud, tabel) krijgt zijn eigen maat.
    eigen = [info[n][1] for n in rows if text[n]['kind'] == 'body' and info[n][1] and len(rows[n]) > 2] if RUIM else []
    if main and len(eigen) > 5 and .7*main < statistics.median(eigen) < .93*main:
        main = statistics.median(eigen)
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
    clean = np.where(zone, clean, np.clip((clean-.32)/(INKT-.2), 0, 1))
    x0, y0, x1, y1 = [int(round(v)) for v in frame]
    canvas = np.ones((y1-y0, x1-x0), np.float32)
    sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    canvas[sy0-y0:sy1-y0, sx0-x0:sx1-x0] = clean[sy0:sy1, sx0:sx1]
    dark = canvas < .9
    data = {'s': [x1-x0, y1-y0], 'o': [x0, y0], 't': out}
    pic = None
    if dark.sum() > 12:
        ys, xs = np.where(dark)
        c = [max(0, int(xs.min())-3), max(0, int(ys.min())-3), min(canvas.shape[1], int(xs.max())+4), min(canvas.shape[0], int(ys.max())+4)]
        pic = Image.fromarray((canvas[c[1]:c[3], c[0]:c[2]]*255).astype('uint8')); data['b'] = [c[0], c[1], c[2]-c[0], c[3]-c[1]]
    data['f'] = [[f['file'], round(f['box'][0]-x0-4, 1), round(f['box'][1]-y0-4, 1), round(f['box'][2]-f['box'][0]+8, 1), round(f['box'][3]-f['box'][1]+8, 1)] for f in figs]
    return pic, data
