"""Snijdt de foto's op de wiki-startpagina en de Academy-voorpagina: shared/assets/wiki/tegels/<naam>.webp.

De bron staat in shared/assets/wiki-fotos/ (maker en licentie in data/wiki-fotos.json) of is een eigen
beeld van de Academy. `midden` is het punt dat in beeld moet blijven, als deel van breedte en hoogte.
Draai opnieuw na een andere keuze:  python scripts/build-wiki-tegels.py
"""
import os
from PIL import Image, ImageOps

HIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FOTO, EIGEN = 'shared/assets/wiki-fotos/', 'shared/assets/academy/'
TEGELS = {  # naam: (bron, midden, breedte, hoogte)
    'ontwerp': (FOTO + 'stalen-balken-kolom.jpg', (0.5, 0.5), 1000, 520),
    'uitgangspunten': (FOTO + 'nieuwbouwwijk-nijmegen.jpg', (0.5, 0.35), 720, 520),
    'belastingen': (FOTO + 'lichtkoepels-plat-dak.jpg', (0.5, 0.6), 720, 520),
    'geotechniek': (FOTO + 'wapening-in-het-werk.jpg', (0.5, 0.6), 720, 520),
    'tekenen': (EIGEN + 'voorbeeldtekeningen/constructie/cp-fundering-details.png', (0.2, 0.55), 720, 520),
    'bouwkunde': (FOTO + 'spouwmuur-isolatie.jpg', (0.5, 0.55), 1000, 520),
    'regels': (FOTO + 'vluchttrap-rotterdam.jpg', (0.5, 0.45), 1000, 520),
    'vergunningen': (FOTO + 'rijwoningen-renovatie-paddepoel.jpg', (0.5, 0.5), 720, 520),
    'bouwstijlen': (FOTO + 'het-schip-amsterdam.jpg', (0.5, 0.5), 1000, 520),
    'architectuurtheorie': (FOTO + 'de-architectura.jpg', (0.55, 0.5), 720, 520),
    'bim': (EIGEN + 'gebouwen/rijwoningen.webp', (0.5, 0.5), 720, 520),
}

for naam, (bron, midden, b, h) in TEGELS.items():
    im = ImageOps.exif_transpose(Image.open(os.path.join(HIER, bron))).convert('RGB')
    im = ImageOps.fit(im, (b, h), Image.LANCZOS, centering=midden)
    im.save(os.path.join(HIER, 'shared/assets/wiki/tegels', naam + '.webp'), quality=80, method=6)


def uit(im, naam):
    im.save(os.path.join(HIER, 'shared/assets/wiki/tegels', naam + '.webp'), quality=82, method=6)


# Bibliotheek: vier omslagen op een plank
im = Image.new('RGB', (720, 520), '#F6DDB0')
for i, deel in enumerate((1, 4, 7, 10)):
    boek = Image.open(os.path.join(HIER, f'academy/bibliotheek/omslag/wattjes-{deel}.jpg')).convert('RGB').resize((186, 260), Image.LANCZOS)
    im.paste(boek, (-18 + i * 194, 218))
im.paste('#8A5A2B', (0, 478, 720, 520))
uit(im, 'bibliotheek')

# Alle sectoren naast elkaar: vier gebouwen in een vak
im = Image.new('RGB', (1200, 800), 'white')
for i, naam in enumerate(('appartementen', 'gemaal', 'stal', 'brug')):
    g = Image.open(os.path.join(HIER, EIGEN, f'gebouwen/{naam}.webp')).convert('RGB').resize((580, 387), Image.LANCZOS)
    im.paste(g, (10 + i % 2 * 600, 8 + i // 2 * 395))
im.save(os.path.join(HIER, EIGEN, 'gebouwen/alle.webp'), quality=84, method=6)
print(f'{len(TEGELS) + 2} tegels geschreven')
