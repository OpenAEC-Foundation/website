"""Bouw de tekeningen van Gugels platen op als 3D-modellen: elke figuur van een blad op zijn plaats in de tekening.

    python scripts/build-gugel3d.py [blad ...]

Schrijft data/leesboeken/3d/gugel-platen-stenen.json. Maten zijn beeldpunten van de plaat (data/leesboeken/bladen),
met y naar beneden; in het model is een beeldpunt een millimeter. Bouwstenen staan in scripts/boekgevels.py.
"""
import json, math, re, sys
from pathlib import Path
from shapely.geometry import Polygon

sys.path.insert(0, str(Path(__file__).parent))
from boekgevels import *

ROOT = Path(__file__).resolve().parents[1]; DOEL = ROOT/'data/leesboeken/3d/gugel-platen-stenen.json'
BLAD = {}


def blad(sleutel, naam, zicht=(30, 12), hoogte=1500):
    def zet(f):
        BLAD[sleutel] = (naam, list(zicht), hoogte, f); return f
    return zet


def pad(tekst):
    """Een profiel als tekst: `x,y` is een rechte lijn, `Acx,cy,x,y,+` een cirkelboog om (cx, cy) met de klok mee
    (- is ertegenin) en `Bx1,y1,x2,y2,x,y` een vloeiende kromme."""
    p = []
    for w in tekst.split():
        if w[0] == 'A':
            *g, r = w[1:].split(','); cx, cy, x, y = map(float, g); x0, y0 = p[-1]
            a0, a1 = math.atan2(y0-cy, x0-cx), math.atan2(y-cy, x-cx); r0, r1 = math.hypot(x0-cx, y0-cy), math.hypot(x-cx, y-cy)
            d = (a1-a0) % (2*math.pi) if r == '+' else -((a0-a1) % (2*math.pi)); n = max(3, math.ceil(abs(d)/math.radians(4)))
            p += [(cx+(r0+(r1-r0)*i/n)*math.cos(a0+d*i/n), cy+(r0+(r1-r0)*i/n)*math.sin(a0+d*i/n)) for i in range(1, n)]+[(x, y)]
        elif w[0] == 'B':
            x1, y1, x2, y2, x, y = map(float, w[1:].split(',')); x0, y0 = p[-1]; n = 18
            p += [((1-t)**3*x0+3*(1-t)**2*t*x1+3*(1-t)*t*t*x2+t**3*x, (1-t)**3*y0+3*(1-t)**2*t*y1+3*(1-t)*t*t*y2+t**3*y) for t in (i/n for i in range(1, n+1))]
        else:
            p.append(tuple(map(float, w.split(','))))
    return p


def lid(b, tekst, rechts, H, diep=130, mat=NATUUR):
    """Een lijst in doorsnede: het profiel links, de steen loopt door tot `rechts`."""
    p = pad(tekst); q = Polygon([(x, H-y) for x, y in [*p, (rechts, p[-1][1]), (rechts, p[0][1])]])
    assert q.is_valid, tekst
    b.glad(mat, 0, 0, diep, q)


@blad('003L', 'Bouwkunstige leden: rondstaven, kwartronden en hollijsten')
def _(b, H):
    for t, r in (
        ('225,170 225,198 A218,322,225,445,- 225,476', 300),
        ('454,170 454,198 A454,322,386,425,- 326,425 326,476', 494),
        ('671,170 671,198 A692,327,562,327,- A655,327,638,418,- 560,418 560,476', 715),
        ('877,165 877,195 A877,297,779,297,- A936,297,859,434,- 777,434 777,476', 915),
        ('93,544 93,571 104,571 A290,571,290,757,- 290,790', 315),
        ('350,544 350,570 361,571 A550,580,479,754,- 479,790', 522),
        ('568,544 568,571 586,571 586,577 A590,599,568,600,- B568,645,630,712,695,754 689,757 689,790', 728),
        ('871,541 871,571 B800,600,763,665,761,715 B761,735,768,747,782,751 760,760 760,790', 909),
        ('90,853 90,881 A90,1065,274,1065,+ 287,1066 287,1101', 308),
        ('361,853 361,881 A361,972,429,911,+ A312,1017,463,1062,+ 492,1062 492,1101', 520),
        ('549,855 549,883 A549,1019,679,1064,+ 711,1064 711,1101', 744),
        ('771,855 771,881 A777,978,770,1076,+ 770,1101', 907),
        ('175,1167 175,1191 A175,1286,114,1359,+ 90,1359 90,1407', 299),
        ('427,1169 427,1195 A427,1242,474,1242,+ A325,1240,349,1386,+ 349,1411', 492),
        ('522,1170 522,1216 547,1216 A606,1291,606,1386,+ 606,1413', 727),
        ('753,1171 753,1198 B815,1215,864,1275,865,1330 B865,1355,852,1377,834,1378 834,1418', 905)):
        lid(b, t, r, H)


@blad('004L', 'Bouwkunstige leden: ojieven en samengestelde leden')
def _(b, H):
    for t, r in (
        ('132,180 132,235 A132,312,210,312,+ A289,312,289,389,- 289,422', 335),
        ('422,180 422,233 A394,338,499,309,+ A606,281,578,386,- 578,422', 640),
        ('703,177 703,230 A703,349.4,813,303,+ A925,264.6,925,383,- 925,419', 994),
        ('396,497 396,541 A396,664,289,603,- A135,514.3,135,692,+ 135,758', 441),
        ('493,497 493,561 547,561 A624,561,624,638,- A624,714,702,714,+ 741,714 741,758', 785),
        ('838,495 838,526 880,533 A880,575,880,616,- A880,658,893,697,+ 925,727 925,758', 994),
        ('390,825 390,897 362,897 A269,897,269,990,+ A269,1081,176,1081,- 135,1081 135,1143', 421),
        ('609,825 609,885 597,897 A563,929,592,967,+ 543,1001 A566,1043,543,1081,- 471,1081 471,1143', 681),
        ('736,825 736,877 791,877 A802,927,771,968,- A940,714,826,998,- B845,1006,866,1013,881,1024 A849,1066,891,1095,+ 925,1095 925,1147', 994),
        ('135,1208 135,1233 147,1233 A323,1233,232,1381,- A276,1399,323,1399,+ 323,1437', 369),
        ('411,1209 411,1233 440,1233 B433,1242,431,1250,432,1262 B433,1300,475,1338,517,1352 522,1347 B521,1328,537,1314,558,1314 B590,1316,610,1338,612,1360 617,1404 625,1412 617,1417 617,1440', 662),
        ('711,1211 A737,1236,703,1245,- A836,1211,791,1332,- A825,1339,856,1326,+ 867,1365 A925,1341,925,1402,- 925,1446', 994)):
        lid(b, t, r, H)


if __name__ == '__main__':
    kies = sys.argv[1:] or list(BLAD); uit = json.loads(DOEL.read_text(encoding='utf-8')) if DOEL.exists() and sys.argv[1:] else {}
    for s in kies:
        naam, zicht, H, f = BLAD[s]; b = Bouw(); f(b, H); d = b.uitvoer(); hart(d); uit[s] = {'n': naam, 's': 'opbouw', 'z': zicht, 'd': d}; print(s, len(d), end='  ', flush=True)
    DOEL.write_text(json.dumps(dict(sorted(uit.items())), ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    print('\n', len(uit), 'bladen,', round(DOEL.stat().st_size/1e6, 2), 'MB')
