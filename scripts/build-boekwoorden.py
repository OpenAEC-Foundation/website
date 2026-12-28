"""Woorden in de tekeningen van een boek, voor de tekstlaag van het IFCCAD-bestand (shared/boek-ifccad.js).

  python scripts/build-boekwoorden.py <boek> <werkmap>

<werkmap>/o/<blad>.json bevat de herkende woorden per blad ([woord, x, y, breedte, hoogte]). Alleen woorden die ook in
de lopende tekst van het boek voorkomen tellen mee: verkeerd gelezen handschrift en getallen blijven getekende inkt.
Uitvoer: data/leesboeken/woorden/<boek>.json, per tekening [[woord, x, y, breedte, hoogte], ...] in de maat van de tekening;
een 1 erachter: het woord staat niet als inkt in de tekening en de hoogte is die van een hoofdletter.
"""
import collections, glob, json, os, re, statistics, sys

boek, werk = sys.argv[1:3]
bron, lees = 'data/leesboeken', lambda p: json.load(open(p, encoding='utf8'))
kaal = lambda s: re.sub(r'^\W+|\W+$', '', s)
echt = re.compile(r"^[^\W\d_]+(?:-[^\W\d_]+)*$")
telling, bladen = collections.Counter(), {}
for p in sorted(glob.glob(f'{bron}/bladen/{boek}/*.json')):
    d = bladen[os.path.basename(p)[:-5]] = lees(p)
    for r in d.get('t', []):
        for x in r[3]:
            telling.update(kaal(w).lower() for w in x[2].split())
uit = {}
for blad, d in bladen.items():
    if not d.get('f') or not os.path.exists(f'{werk}/o/{blad}.json'): continue
    W = [w for l in lees(f'{werk}/o/{blad}.json')['lines'] for w in (l if isinstance(l[0], list) else [l])]
    # De bladen zijn bijgesneden: de verschuiving volgt uit woorden die op beide plaatsen precies een keer staan.
    plek = collections.defaultdict(list); dx, dy = [], []
    for w in W: plek[w[0]].append(w)
    for r in d['t']:
        for x in r[3]:
            if len(x[2]) > 4 and len(plek.get(x[2], [])) == 1:
                q = plek[x[2]][0]; dx.append(x[0] - q[1]); dy.append(r[0] - q[2] - q[4])
    ox, oy = (statistics.median(dx), statistics.median(dy)) if dx else (0, 0)
    # Lopende tekst en bijschriften naast een tekening horen niet in de tekening.
    los = [(wx + ox, wy + oy, wb, wh, w) for w, wx, wy, wb, wh in W]
    def tekst(wx, wy, wb, wh): return any(abs(r[0] - wy - wh) < 9 and x[0] - 4 < wx + wb / 2 < x[0] + x[1] + 4 for r in d['t'] for x in r[3])
    los = [w for w in los if not tekst(*w[:4])]
    # De tekstregels in stukken: waar een gat valt begint een nieuw stuk. Meer dan drie woorden achter elkaar is lopende tekst.
    rijen = []
    for r in d.get('t', []):
        stuk = []
        for q in sorted((q for q in r[3] if isinstance(q[2], str)), key=lambda q: q[0]):
            if stuk and q[0] - stuk[-1][0] - stuk[-1][1] > 1.1 * r[1]: rijen.append((r[0], r[1], stuk)); stuk = []
            stuk.append(q)
        if stuk: rijen.append((r[0], r[1], stuk))
    for f, x, y, b, h, *_ in d['f']:
        if not f.endswith('.svg'): continue
        l = []
        for wx, wy, wb, wh, w in los:
            t = kaal(w); wx -= x; wy -= y
            if len(t) > 2 and echt.match(t) and telling[t.lower()] > 1 and wx > -2 and wy > -2 and wx + wb < b + 2 and wy + wh < h + 2: l.append([t, *(round(v) for v in (wx, wy, wb, wh))])
        # Korte teksten die de lezer als tekst over de tekening zet (woorden in een tabel): die staan niet als inkt in de SVG.
        for y0, maat, stuk in rijen:
            if len(stuk) > 3 or re.match(r'(?i)fig|afb|abb', stuk[0][2]) or any(abs(stuk[0][0] - q[0]) < 8 and abs(y0 - v) < 1.7 * maat for v, _, l2 in rijen if len(l2) > 3 for q in l2[:1]): continue
            for q in stuk:
                if x + 3 < q[0] and q[0] + q[1] < x + b - 3 and y + 8 < y0 < y + h - 3 and re.search(r'\w', q[2]):
                    m = .62 * maat; l.append([q[2].strip(), *(round(v) for v in (q[0] - x, y0 - y - m, q[1], m)), 1])
        if l: uit[f[:-4]] = l
os.makedirs(f'{bron}/woorden', exist_ok=True)
doel = f'{bron}/woorden/{boek}.json'
if uit: json.dump(uit, open(doel, 'w', encoding='utf8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
print(boek, len(uit), 'tekeningen,', sum(map(len, uit.values())), 'woorden')
