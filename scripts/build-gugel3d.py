"""Bouw de tekeningen van Gugels platen op als 3D-modellen: elke figuur van een blad op zijn plaats in de tekening.

    python scripts/build-gugel3d.py [blad ...]

Schrijft per plaat data/leesboeken/3d/gugel-platen/<blad>.json. De platen staan per deel in scripts/gugel3d/, de
bouwstenen in scripts/gugel3d/basis.py, gevel.py en scan.py; inpak.py slaat herhaling één keer op. Met GUGEL_KIJK=<map> komt per blad een beeld van de
plaat met de gebruikte lijnen in rood.
"""
import importlib, json, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER/'gugel3d'), str(HIER)]
from figuren import verdeel
from inpak import inpakken, naadloos, uitpakken
DOEL = HIER.parent/'data/leesboeken/3d/gugel-platen'
DUBBEL = {'006L'}                                                       # plaat I.3 is twee keer gefotografeerd


def platen(s=None):
    """Laad de modules met de platen; met een blad alleen de modules waarin dat blad voorkomt."""
    import basis
    for f in sorted((HIER/'gugel3d').glob('*_*.py')):
        if not s or f"'{s}'" in f.read_text(encoding='utf-8'): importlib.import_module(f.stem)
    return basis


def bouw(s):
    """Een plaat met in `d` alle onderdelen, in `f` per figuur [nummer, van, tot] in die lijst, en in `k` per figuur de stukken van muren die over meer figuren doorlopen."""
    basis = platen(s); naam, zicht, H, f = basis.BLAD[s]; pak = lambda d: inpakken(naadloos(d))
    if s in DUBBEL:
        b = basis.Bouw(); f(b, H); d = b.uitvoer(); basis.hart(d); d = pak(d); extra = {}
    else:
        lijst, heel, _ = verdeel(basis, s); m = basis.hart([u for _, l, _ in lijst for u in l]+heel); d, wie, los = [], [], {}
        for nr, l, stukken in lijst:
            basis.hart(stukken, m); van = len(d); d += pak(l); wie.append([nr, van, len(d)])
            if stukken: los[nr] = pak(stukken)
        d += pak(heel); extra = {'f': wie, **({'k': los} if los else {})}
    t = json.dumps({'n': naam, 's': 'opbouw', 'z': zicht, **({'l': basis.LIGT[s]} if basis.LIGT[s] else {}), **extra, 'd': d}, ensure_ascii=False, separators=(',', ':'))+'\n'
    (DOEL/f'{s}.json').write_text(t, encoding='utf-8', newline='\n'); basis.toon(s); return s, uitpakken(d), len(t)


if __name__ == '__main__':
    DOEL.mkdir(exist_ok=True); kies = sys.argv[1:] or sorted(platen().BLAD)
    if len(kies) < 3:
        uit = [bouw(s) for s in kies]
    else:
        with ProcessPoolExecutor(min(10, os.cpu_count() or 1, len(kies))) as p:
            uit = list(p.map(bouw, kies))
    print('  '.join(f'{s} {n} ({t//1000} kB)' for s, n, t in uit)); print(len(uit), 'bladen')
