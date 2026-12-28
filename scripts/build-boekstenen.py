"""Bouw 3D-modellen uit tekeningen van metselwerk: elke steen krijgt de omtrek uit het boek.

    python scripts/build-boekstenen.py wattjes-1 [werkmap]

Welke tekening hoe wordt gebruikt staat in scripts/boekstenen-recepten.json:
  lagen   plattegronden van de lagen; ze worden om en om gestapeld ("0 1" = groep 0, dan groep 1;
          "0+2" voegt groepen samen)
  gevel   een aanzicht; elke steen krijgt diepte
Achter een | staan opties: maat=<mm van de korte steenzijde>, diep=<mm>, venster=x0,y0,x1,y1 (0-1),
hals= en drempel= (vaste instelling voor de herkenning), club= (hoeveel snippers samen een steen mogen zijn), kanaal=1 (grote vakken zijn rookkanalen), vrij=1 (stenen niet op maat zetten), mat=1 (natuursteen), naam=<tekst>.
Onder "met de hand" staan tekeningen die niet te lezen zijn (arcering, streeplijnen), per laag de omtrek van elke steen.
Baksteen komt daarna op maat met overal 10 mm voeg (scripts/boekvoegen.py).
Uitvoer: data/leesboeken/3d/<boek>-stenen.json, maten in mm. In de werkmap blijft de herkenning bewaard.
"""
import json, math, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).parent))
import boekstenen as bs
import boekvoegen as bv

ROOT = Path(__file__).resolve().parents[1]; DATA = ROOT/'data/leesboeken'
PART = re.compile(r'^\s*(?:Fig\.\s*)?\d+\s*[a-z]?\s*(?:[,—–-]\s*\d*\s*[a-z]?\s*|en\s+\d*\s*[a-z]?\s*)*\.?\s*')


def bijschriften(boek):
    out = {}
    for blokken in json.loads((DATA/f'opmaak/{boek}.json').read_text(encoding='utf-8'))['pages'].values():
        for b in blokken:
            if b[0] == 'f':
                t = PART.sub('', b[2] if len(b) > 2 and isinstance(b[2], str) else '')
                t = re.split(r'\s*(?:Schaal|Sch\.)\s*1?|\.\s', t)[0].strip(' .,:;')
                out[re.sub(r'\.\w+$', '', b[1])] = t[:90]
    return out


def zijden(q):
    r = list(q.minimum_rotated_rectangle.exterior.coords); a, b = math.dist(r[0], r[1]), math.dist(r[1], r[2])
    return min(a, b), max(a, b)


def zonder_gaten(p):
    """Knip een vlak met gaten in stukken zonder gaten."""
    if p.geom_type != 'Polygon':
        return [s for q in getattr(p, 'geoms', []) for s in zonder_gaten(q)]
    if not p.interiors:
        return [p] if p.area > 1 else []
    x = Polygon(p.interiors[0]).centroid.x; a, b, c, d = p.bounds
    return zonder_gaten(p.intersection(box(a-1, b-1, x, d+1)))+zonder_gaten(p.intersection(box(x, b-1, c+1, d+1)))


def plat(p):
    p = p.simplify(.4); c = list(p.exterior.coords)[:-1]
    return [int(round(v)) for q in c for v in q]


def kader(v):
    return unary_union([q.buffer(1.2) for q in v]).bounds


def naast(vast, los):
    """Schuif de tweede laag op de eerste: de stand waarin de omtrekken het beste samenvallen."""
    A = unary_union([q.buffer(1.5) for q in vast]); B = unary_union([q.buffer(1.5) for q in los]); a, b = A.bounds, B.bounds; top = (0, 0, 0)
    for dx in (a[0]-b[0], a[2]-b[2], (a[0]+a[2]-b[0]-b[2])/2):
        for dy in (a[1]-b[1], a[3]-b[3], (a[1]+a[3]-b[1]-b[3])/2):
            C = affinity.translate(B, dx, dy); s = A.intersection(C).area/A.union(C).area
            if s > top[0]:
                top = (s, dx, dy)
    return top


def metsel(net, voeg):
    """De stenen van een laag met de mortel ertussen, een halve voeg terugliggend."""
    m = unary_union([q.buffer(voeg, join_style=2) for q in net]).buffer(-voeg-5, join_style=2)
    return {'b': [plat(q) for q in net], 'm': [plat(s) for s in zonder_gaten(m) if s.area > 300]}


def opties(recept):
    return dict([v.strip() for v in x.split('=', 1)] for x in recept.partition('|')[2].split(';') if x.strip())


def instelling(recept):
    """Waar de herkenning van afhangt; verandert dit, dan wordt de tekening opnieuw gelezen."""
    return ';'.join(f'{k}={v}' for k, v in sorted(opties(recept).items()) if k in ('hals', 'drempel', 'venster', 'club'))


def lees(job):
    boek, naam, soort, recept = job; opt = opties(recept); kw = {k: float(opt[k]) for k in ('hals', 'drempel', 'club') if k in opt}
    if 'venster' in opt:
        kw['venster'] = [float(v) for v in opt['venster'].split(',')]
    g = bs.stenen(boek, naam, **kw) if 'hals' in kw and 'drempel' in kw else bs.beste(boek, naam, **kw)
    return bs.nabewerking(boek, naam, g) if soort == 'lagen' and 'mat' not in opt else g


def maak(job):
    boek, naam, soort, recept, titel, klaar = job
    deel = recept.partition('|')[0]; opt = opties(recept)
    groepen = [[Polygon([(x, -y) for x, y in q]) for q in g] for g in klaar]
    lagen = [[q for k in l.split('+') for q in groepen[int(k)]] for l in deel.split()] if deel.strip() else [max(groepen, key=len)]
    if 'kanaal' in opt:                                              # rookkanalen: vakken die in beide richtingen te groot zijn
        k = float(np.median([zijden(q)[0] for q in lagen[0]])); lagen = [[q for q in l if zijden(q)[0] < 1.45*k] for l in lagen]
    if soort == 'gevel' and 'mat' not in opt:                       # openingen en ruiten zijn geen stenen
        grens = 14*float(np.median([q.area for q in lagen[0]])); lagen = [[q for q in l if q.area < grens] for l in lagen]
    kort = float(np.median([zijden(q)[0] for l in lagen for q in l if len(q.exterior.coords) < 7] or [zijden(q)[0] for l in lagen for q in l]))
    maat = float(opt.get('maat', 105 if soort == 'lagen' else 57)); f = maat/(kort+.4)
    past = 1
    for i in range(1, len(lagen)):
        past, dx, dy = naast(lagen[0], lagen[i]); lagen[i] = [affinity.translate(q, dx, dy) for q in lagen[i]]
    x0, y0, x1, y1 = kader([q for l in lagen for q in l]); uit, netten, kozijnen, raster = [], [], [], 0
    for l in lagen:
        l = [affinity.scale(affinity.translate(q, -(x0+x1)/2, -(y0 if soort == 'gevel' else (y0+y1)/2)), f, f, origin=(0, 0)).buffer(0) for q in l]
        l = [q for q in l if q.geom_type == 'Polygon' and q.area > 60]
        kozijn = []
        if soort == 'gevel' and 'mat' not in opt:
            for q in l:
                a, b, c, d = q.bounds
                if d-b > 420 and c-a < .5*(d-b) and q.area/max((c-a)*(d-b), 1) > .85:
                    kozijn.append(q)
            l = [q for q in l if q not in kozijn]
        # Kleine overlap na het samenvoegen van delen weg, zodat stenen niet door elkaar steken.
        net = []
        for q in sorted(l, key=lambda q: -q.area):
            for p in net:
                if p.intersects(q) and p.intersection(q).area > 30:
                    q = q.difference(p.buffer(2))
            for s in (q.geoms if hasattr(q, 'geoms') else [q]):
                if s.geom_type == 'Polygon' and s.area > 200:
                    net.append(Polygon(s.exterior))
        netten.append(net); kozijnen.append(kozijn)
    if 'mat' not in opt and 'vrij' not in opt:                       # baksteen: op maat, met overal dezelfde voeg
        netten, raster = bv.gelijk(netten, soort)
    for net, kozijn in zip(netten, kozijnen):
        net = [q for q in net if q.geom_type == 'Polygon' and q.area > 200]; uit.append(metsel(net, max(8, .8*2.2*f)))
        if kozijn:
            uit[-1]['h'] = [plat(q) for q in kozijn]
    r = {'n': opt.get('naam') or titel, 's': soort, 'l': uit}
    if 'diep' in opt or 'mat' in opt:
        r['o'] = {**({'diep': float(opt['diep'])/1000} if 'diep' in opt else {}), **({'mat': int(opt['mat'])} if 'mat' in opt else {})}
    if 'zicht' in opt:
        r['z'] = [float(v) for v in opt['zicht'].split(',')]
    return naam, r, [len(l['b']) for l in uit], round(past, 2)


if __name__ == '__main__':
    boek = sys.argv[1]; recept = json.loads((ROOT/'scripts/boekstenen-recepten.json').read_text(encoding='utf-8')); hand = recept['met de hand']; recept = recept[boek]
    bewaard = Path(sys.argv[2])/f'{boek}.json' if len(sys.argv) > 2 else None
    klaar = json.loads(bewaard.read_text()) if bewaard and bewaard.exists() else {}
    titels = bijschriften(boek)
    recepten = [(soort, n, r) for soort, lijst in recept.items() for n, r in lijst.items()]
    with ProcessPoolExecutor(7) as ex:
        # De herkenning is het trage deel en wordt per tekening bewaard; het bouwen erna duurt een halve minuut.
        # Een gearceerde doorsnede of streeplijnen van de andere laag zijn niet te lezen: zo'n tekening staat met de hand overgenomen in de recepten.
        klaar.update({n: [instelling(r), [[list(zip(p[::2], p[1::2])) for p in laag] for laag in hand[n]]] for _, n, r in recepten if n in hand})
        nodig = [(boek, n, soort, r) for soort, n, r in recepten if klaar.get(n, [None])[0] != instelling(r)]
        for (_, n, _, r), g in zip(nodig, ex.map(lees, nodig)):
            klaar[n] = [instelling(r), g]
            if bewaard:
                bewaard.write_text(json.dumps(klaar), encoding='utf-8')
        fout = [n for _, n, r in recepten if max([int(k) for k in re.findall(r'\d+', r.partition('|')[0])] or [0]) >= len(klaar[n][1])]
        if fout:
            sys.exit('recept wijst naar een groep die er niet is: '+' '.join(fout))
        res = list(ex.map(maak, [(boek, n, soort, r, titels.get(n, ''), klaar[n][1]) for soort, n, r in recepten]))
    for n, r, k, past in res:
        if past < .8 or not r['n']:
            print('let op', n, k, 'past', past, r['n'])
    (DATA/'3d').mkdir(exist_ok=True)
    (DATA/f'3d/{boek}-stenen.json').write_text(json.dumps({n: r for n, r, *_ in sorted(res)}, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    print(boek, len(res), 'modellen,', sum(sum(k) for _, _, k, *_ in res), 'stenen')
