"""Vormen die rechtstreeks uit de plaat komen: beeldhouwwerk, smeedwerk, zaagwerk, vloeren en plattegronden."""
import functools
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import find_contours
from gevel import *


LIGT = {'023L', '195L', '207L', '209L', '213L', '214L', '217L', '218L', '241L', '242L'}                                                         # platen die op hun kant gescand zijn; de maten zijn van de rechtopstaande plaat


@functools.lru_cache(4)
def plaat(blad_):
    a = np.asarray(Image.open(ROOT/f'data/leesboeken/bladen/gugel-platen/{blad_}.webp').convert('L')).astype(np.float32); return np.rot90(a, -1).copy() if blad_ in LIGT else a


def uitsnede(blad_, vak):
    x0, y0, x1, y1 = (int(round(v)) for v in vak); return plaat(blad_)[max(0, y0):y1, max(0, x0):x1], max(0, x0), max(0, y0)


def rondje(r):
    k = int(math.ceil(r)); y, x = np.ogrid[-k:k+1, -k:k+1]; return x*x+y*y <= r*r+.3


def vlakken(m, ox=0, oy=0, glad=.7, klein=6, precies=.35):
    """De omtrekken van een masker als vlakken met gaten, in beeldpunten van de plaat."""
    f = nd.gaussian_filter(np.pad(m.astype(np.float32), 3), glad) if glad else np.pad(m.astype(np.float32), 3); r = []
    for c in find_contours(f, .5):
        if len(c) > 3:
            p = Polygon([(x-3+ox+.5, y-3+oy+.5) for y, x in c]).buffer(0)
            if p.area >= klein: r.append(p)
    r.sort(key=lambda p: -p.area); uit = []
    for p in r:                                                        # even diep genest is vol, oneven is een gat
        t = p.representative_point(); i = [n for n, (q, d) in enumerate(uit) if Polygon(q.exterior).contains(t)]
        d = max((uit[n][1] for n in i), default=-1)+1
        if d % 2:
            n = max(i, key=lambda n: uit[n][1]); uit[n] = (uit[n][0].difference(p), uit[n][1]); uit.append((Polygon(), d)) if False else uit.append((p, d))
        else: uit.append((p, d))
    return [v for q, d in uit if d % 2 == 0 for v in delen(q.simplify(precies)) if v.area >= klein]


def zet(b, H, vlak, voor, achter, mat=N, klein=1.5):
    """Een vlak met gaten als een plaat tussen de diepten `voor` en `achter`."""
    for q in ([vlak] if hasattr(vlak, 'geom_type') else vlak):
        for d in zonder_gaten(q):
            if d.area > klein: b.d.append([mat, 0, round(voor, 1), round(achter, 1), rond(Polygon([(x, H-y) for x, y in d.exterior.coords]))])


def relief(b, H, blad_, vak, uit=0, hoog=5, sluit=4, drempel=140, mat=N, klein=40, zak=1.5, buiten=None):
    """Beeldhouwwerk zoals het getekend is: het silhouet als plaat, met wat tussen de donkere lijnen ligt als hogere delen erop."""
    a, ox, oy = uitsnede(blad_, vak); ink = a < drempel; k = int(sluit)+2
    s = nd.binary_fill_holes(nd.binary_closing(np.pad(ink, k), rondje(sluit)))[k:-k, k:-k]; s = nd.binary_opening(s, rondje(1.5))
    if buiten is not None: s &= masker(buiten, a.shape, ox, oy)
    grond = vlakken(s, ox, oy, .9, klein, .5)
    if not grond: return
    zet(b, H, grond, -uit-hoog*.45, zak-uit, mat); top = nd.binary_erosion(s, rondje(1)) & ~nd.binary_dilation(nd.gaussian_filter(a, .6) < drempel-25, rondje(.5)); zet(b, H, vlakken(top, ox, oy, .6, 5, .4), -uit-hoog, -uit-hoog*.4, mat)


def masker(q, vorm, ox, oy):
    from PIL import ImageDraw
    im = Image.new('1', (vorm[1], vorm[0])); d = ImageDraw.Draw(im)
    for v in delen(q): d.polygon([(x-ox, y-oy) for x, y in v.exterior.coords], fill=1)
    return np.asarray(im)


# ---- Gebeeldhouwde voorstellingen als hoogteveld ----
LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
VELD = Path(__file__).with_name('reliefs')                              # de hoogtevelden uit de foto's, vastgelegd zodat de bouw zonder foto's kan


def beeldwerk(b, H, blad_, vak, uit=0, hoog=9, cel=1.5, donker=105, top=5, mat=N, buiten=None, grond=0):
    """Een voorstelling (figuren, trofeeen) bol uit het vlak: wat tussen de donkere lijnen ligt welft naar voren.
    Met `grond` is de achtergrond donker: donkere vlekken die dikker zijn dan dat blijven vlak."""
    f = VELD/f'{blad_}.json'; k = ','.join(f'{v:g}' for v in (*vak, cel, donker, top, *([grond] if grond else []))); alle = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}; foto = Path(os.environ.get('GUGEL_KIJK', '-'))/f'foto/{blad_}.webp'
    if k not in alle:
        if not foto.exists(): raise SystemExit(f'{blad_}: hoogteveld {k} staat niet in {f.name}; bouw met GUGEL_KIJK en de foto van de plaat')
        x0, y0, x1, y1 = (int(v*2) for v in vak); a = np.asarray(Image.open(foto).convert('L')).astype(np.float32)[y0:y1, x0:x1]; g = nd.gaussian_filter(a, 1.); s = np.ones(a.shape, bool)
        if buiten is not None: s = masker(affinity.scale(buiten, 2, 2, origin=(0, 0)), a.shape, x0, y0).copy()
        if grond: k_ = nd.distance_transform_edt(np.pad(g < donker, 1, constant_values=True))[1:-1, 1:-1]/2 > grond; s &= nd.distance_transform_edt(~k_)/2 > grond+.6
        d = np.clip(nd.distance_transform_edt(np.pad(s & (g > donker), 1))[1:-1, 1:-1]/2/top, 0, 1); r = np.clip(nd.distance_transform_edt(np.pad(s, 1))[1:-1, 1:-1]/4, 0, 1)
        h = nd.gaussian_filter((.3*np.sqrt(r)+.55*np.sqrt(d*(2-d))+.15*np.clip(g/255, 0, 1))*s*np.sqrt(r), 1.2); n = max(2, int((x1-x0)/2/cel)+1); m = max(2, int((y1-y0)/2/cel)+1)
        v = nd.map_coordinates(h, np.mgrid[0:m, 0:n]*cel*2, order=1, mode='nearest'); alle[k] = [n, ''.join(LETTERS[int(round(min(1, max(0, w))*63))] for w in v.ravel())]
        VELD.mkdir(exist_ok=True); f.write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    n, t = alle[k]; b.d.append([mat, 10, round(vak[0], 1), round(H-vak[1], 1), [cel, n, round(-uit, 1), hoog], t])
