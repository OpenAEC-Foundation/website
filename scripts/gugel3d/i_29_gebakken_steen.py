"""Deel I, plaat 58: werk in gebakken steen. Negentien muurvlakken met banden en figuren in baksteen van twee en drie kleuren, steen voor steen in het verband van de plaat."""
import re

from i_28_muurwerk import *

# Per figuur: het raster (x0, y0, x1, y1), de breedte in kwart stenen, de zichtbare randen en de lagen van boven naar beneden.
# Een laag is een rij stenen: lengte in kwart stenen met de kleur geel, rood of zwart (4 = strek, 2 = kop, 3 = drieklezoor, 1 = klezoor).
VERBAND = {
    '1a': ((29.5, 89.8, 194.0, 181.7), 20, (27.6, 190.4), '''
2g2g2g2g2g2g2g2g2g2g 3g4g4g4g4g1g 2z2z2z2z2z2z2z2z2z2z 1g4g4g4g4g3g 2g2g2g2g2g2g2g2g2g2g 3g4g4g4g4g1g 2g2g2g2g2g2g2g2g2g2g 1g4g4g4g4g3g 2z2z2z2z2z2z2z2z2z2z 3g4g4g4g4g1g 2g2g2g2g2g2g2g2g2g2g'''),
    '1b': ((29.6, 197.9, 193.1, 280.1), 20, (28.4, 191.6), '''
3r4r4r4r4r1r 2z2z2z2z2z2z2z2z2z2z 1g4g4g4g4g3g 2r2r2r2r2r2r2r2r2r2r 3r4r4r4r4r1r 2r2r2r2r2r2r2r2r2r2r 1r4r4r4r4r3r 2z2z2z2z2z2z2z2z2z2z 3g4g4g4g4g1g 2z2z2z2z2z2z2z2z2z2z'''),
    '2': ((229.6, 90.1, 391.8, 280.5), 20, (228, 391.8), '''
2g2g2g2g2g2g2g2g2g2g 3g4g4g4g4g1g 2z2z2z2z2z2z2z2z2z2z 1r4r4r4r4r3r 2z2z2z2z2z2z2z2z2z2z 3g4g4g4g4g1g 2g2g2g2g2g2g2g2g2g2g 1g4g4g4g4g3g 2g2g2g2g2g2g2g2g2g2g 3g4g4g4g4g1g 2z2z2z2z2z2z2z2z2z2z
1r4r4r4r4r3r 2z2z2z2z2z2z2z2z2z2z 3g4g4g4g4g1g 2g2g2g2g2g2g2g2g2g2g 1g4g4g4g4g3g 2g2g2g2g2g2g2g2g2g2g 3g4g4g4g4g1g 2z2z2z2z2z2z2z2z2z2z 1r4r4r4r4r3r 2z2z2z2z2z2z2z2z2z2z 3g4g4g4g4g1g
2g2g2g2g2g2g2g2g2g2g'''),
    '3': ((427.7, 89.8, 598.9, 280.3), 21, (427, 599), '''
1g4g4g4g4g4g 2g2g2g2g2g2g2g2g2g2g1g 1z4z4z4z4z4z 2g2g2g2g2g2g2g2g2g2g1g 1g4g4g4g4g4g 2z2z2z2z2z2z2z2z2z2z1z 2g5g7g5g2g 4g1r4g3r4g1r4g 3g3r4g1r4g3r3g 2g2r1g2r2g3g2g2r1g2r2g 1g2r3g2r5g2r3g2r1g
2r2g1r2g2r3g2r2g1r2g2r 1g2r3g2r5g2r3g2r1g 2g2r1g2r2g3g2g2r1g2r2g 3g3r4g1r4g3r3g 4g1r4g3r4g1r4g 2g5g7g5g2g 2z2z2z2z2z2z2z2z2z2z1z 1g4g4g4g4g4g 2g2g2g2g2g2g2g2g2g2g1g 1z4z4z4z4z4z
2g2g2g2g2g2g2g2g2g2g1g 1g4g4g4g4g4g'''),
    '4': ((634.4, 88.0, 797.7, 278.6), 20, (633.6, 798.4), '''
3g4g4g4g4g1g 2g2g2g2g2g2g2g2g2g2g 1r4r4r4r4r3r 2z2z2z2z2z2z2z2z2z2z 3r4r4r4r4r1r 1g4g4g4g4g3g 2r2g2r2r2g2r2g2r2r2g 1r2r2g2r2g2r2r2g2r2g1r 2g2r2g2g2r2g2r2g2g2r 1g2g2r2g2r2g2g2r2g2r1g
2r2g2r2r2g2r2g2r2r2g 1r2r2g2r2g2r2r2g2r2g1g 2r2g2r2r2g2r2g2r2r2g 1g2g2r2g2r2g2g2r2g2r1g 2g2r2g2g2r2g2r2g2g2r 1r2r2g2r2g2r2r2g2r2g1r 2r2g2r2r2g2r2g2r2r2g 1g4g4g4g4g3g 3r4r4r4r4r1r
2z2z2z2z2z2z2z2z2z2z 1r4r4r4r4r3r 2g2g2g2g2g2g2g2g2g2g 3g4g4g4g4g1g'''),
    '5': ((835.6, 85.1, 992.0, 277.0), 19, (835.4, 992.6), '''
1g2g2g2g2g2g2g2g2g2g 4g4g4g4g3g 1g2g2g2g2g2g2g2g2g2g 2g4g4g4g4g1g .5z1r1z1r1z1r1z1r1z1r1z1r1z1r1z1r1z1r1z.5r 1g2g2g2g2g2g2g2g2g2g 4z4z4z4z3z 1g2g2g2g2g2g2g2g2g2g 4r4r4r4r3r
2.5g1r1g1r3g1r1g1r3g1r1g1r1.5g .5g1r2g1r2g1r2g1r2g1r2g1r2g.5r 2.5r3g3r3g3r3g1.5r .5g1r2g1r2g1r2g1r2g1r2g1r2g.5r 2.5g1r1g1r3g1r1g1r3g1r1g1r1.5g 4r4r4r4r3r 1g2g2g2g2g2g2g2g2g2g 4z4z4z4z3z
1g2g2g2g2g2g2g2g2g2g .5z1r1z1r1z1r1z1r1z1r1z1r1z1r1z1r1z1r1z.5r 2g4g4g4g4g1g 1g2g2g2g2g2g2g2g2g2g 4g4g4g4g3g 1g2g2g2g2g2g2g2g2g2g'''),
    '6': ((30.1, 412.1, 304.8, 599.1), 34, (29, 304.6), '''
2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r 3r4g4r4g4r4g4r4g3r 2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g 3r4g4r4g4r4g4r4g3r 2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r 3g4g4g4g4g4g4g4g3g
2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g 3g4r4g4r4g4r4g4r3g 2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g 3g4r4g4r4g4r4g4r3g 2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g 3g4g4g4g4g4g4g4g3g
2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r 3r4g4r4g4r4g4r4g3r 2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g 3r4g4r4g4r4g4r4g3r 2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r 3g4g4g4g4g4g4g4g3g
2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g 3g4r4g4r4g4r4g4r3g 2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g 3g4r4g4r4g4r4g4r3g 2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g'''),
    '7': ((371.1, 379.4, 645.0, 631.9), 34, (371.2, 645), '''
1g4g4g4g4g4g4g4g4g1g 2g2g2r2g2g2g2g2g2r2g2g2g2g2g2r2g2g 3g4r4g4g4r4g4g4r3g 2g2r2g2r2g2g2g2r2g2r2g2g2g2r2g2r2g 3g4r4g4g4r4g4g4r3g 2g2g2r2g2g2g2g2g2r2g2g2g2g2g2r2g2g 1g1g1g4g4g4g4r4g4g4g3g
2g2g2g2g2g2g2g2r2g2r2g2g2g2g2g2g2g 2g3g4g4g2r4g2r4g4g3g2g 2g2g2g2g2g2g2r2g2g2g2r2g2g2g2g2g2g 2g1g4g4g2r4g4g2r4g4g1g2g 2g2g2g2g2g2r2g2g2g2g2g2r2g2g2g2g2g 1g4g4g2r4g4g4g2r4g4g1g
2g2g2r2g2r2g2g2g2r2g2g2g2r2g2r2g2g 1g2g4r2r2g4g4r4g2g2r4r3g 2g2r2g2r2g2g2g2r2g2r2g2g2g2r2g2r2g 3g4r2r2g4g4r4g2g2r4r3g 2g2g2r2g2r2g2g2g2r2g2g2g2r2g2r2g2g 1g4g4g2r4g4g4g2r4g4g1g
2g2g2g2g2g2r2g2g2g2g2g2r2g2g2g2g2g 2g1g4g4g2r4g4g2r4g4g1g2g 2g2g2g2g2g2g2r2g2g2g2r2g2g2g2g2g2g 2g3g4g4g2r4g2r4g4g3g2g 2g2g2g2g2g2g2g2r2g2r2g2g2g2g2g2g2g 2g1g4g4g4g4r4g4g4g1g2g
2g2g2r2g2g2g2g2r2g2r2g2g2g2g2r2g2g 3g4r4g4g4r4g4g4r3g 2g2r2g2r2g2g2g2g2r2g2g2g2g2r2g2r2g 3g4r4g4g4g4g4g4r3g 2g2g2r2g2g2g2g2g2g2g2g2g2g2g2r2g2g 3g4g4g4g4g4g4g4g3g'''),
    '8': ((711.8, 402.3, 988.5, 606.9), 34, (711.6, 988.8), '''
2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r 3r4g4r4g4r4g4r4g3r 2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g 3g4r4g4r4g4r4g4r3g 2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g 3g4r4g4r4g4r4g4r3g
2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g 3g4r4g4r4g4r4g4r3g 2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g 3g4r4g4r4g4r4g4r3g 2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g 3r4g4r4g4r4g4r4g3r
2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r 3r4g4r4g4r4g4r4g3r 2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g 3g4r4g4r4g4r4g4r3g 2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g 3g4r4g4r4g4r4g4r3g
2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g 3g4r4g4r4g4r4g4r3g 4g2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g 3g4r4g4r4g4r4g4r3g 2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g2r2g 3r4g4r4g4r4g4r4g3r
2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r'''),
    '9': ((26.9, 699.8, 301.8, 951.6), 34, (26.4, 302.4), '''
2g2g2g2g2r2g2r2g2g2g2r2g2r2g2g2g2g 1g4g4g4r4g4g4r4g4g1g 2g2g2r2g2g2r2g2g2r2g2g2r2g2g2r2g2g 3g4r4g4g4r4g4g4r3g 2g2r2g2r2g2g2g2r2g2r2g2g2g2r2g2r2g 1g2r4g2r4g2r4g2r4g2r4g2r1g
2r2g2g2g2r2g2r2g2g2g2r2g2r2g2g2g2r 1r4g4g4r4g4g4r4g4g1r 2g2g2r2g2g2r2g2g2r2g2g2r2g2g2r2g2g 3g4r4g4g4r4g4g4r3g 2g2r2g2r2g2g2g2r2g2r2g2g2g2r2g2r2g 3g4r4g4g4r4g4g4r3g
2g2g2r2g2g2r2g2g2r2g2g2r2g2g2r2g2g 1r4g4g4r4g4g4r4g4g1r 2r2g2g2g2r2g2r2g2g2g2r2g2r2g2g2g2r 1g2r4g2r4g2r4g2r4g2r4g2r1g 2g2r2g2r2g2g2g2r2g2r2g2g2g2r2g2r2g 3g4r4g4g4r4g4g4r3g
2g2g2r2g2g2r2g2g2r2g2g2r2g2g2r2g2g 1g4g4g4r4g4g4r4g4g1g 2g2g4g2r2g2r2g2g2g2r2g2r2g2g2g2g 1g4g4g4r4g4g4r4g4g1g 2g2g2r2g2g2r2g2g2r2g2g2r2g2g2r2g2g 3g4r4g4g4r4g4g4r3g
2g2r2g2r2g2g2g2r2g2r2g2g2g2r2g2r2g 1g2r4g2r4g2r4g2r4g2r4g2r1g 2r2g4g2r2g2r2g2g2g2r2g2r2g2g2g2r 1r4g4g4r4g4g4r4g4g1r 2g2g2r2g2g2r2g2g2r2g2g2r2g2g2r2g2g 3g4r4g4g4r4g4g4r3g
2g2r2g2r2g2g2g2r2g2r2g2g2g2r2g2r2g'''),
    '10': ((352.9, 684.0, 659.5, 968.6), 38, (352.6, 659.4), '''
2g2r2g2g2g2g2g2g2g2r2g2g2g2g2g2g2g2r2g 1g4r4g4g4g4r4g4g4g4r1g 2r2g2r2g2g2g2g2g2r2g2r2g2g2g2g2g2r2g2r 1g4r4g4g4g4r4g4g4g4r1g 2g2r2g2g2g2g2g2g2g2r2g2g2g2g2g2g2g2r2g 1g4r4g4g4g4r4g4g4g4r1g
2r2g2r2g2g2g2g2g2r2g2r2g2g2g2g2g2r2g2r 1r4g2r4g4g2r4g2r4g4g2r4g1r 2g2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g2g 3g4g2r4g2r2g4g2g2r4g2r4g3g 2g2g2g2g2r2g2r2g2g2g2g2g2r2g2r2g2g2g2g
3g4g2g4r2g4g4g2g4r2g4g3g 2g2g2g2g2g2r2g2g2g2g2g2g2g2r2g2g2g2g2g 1g4g4g4r4g4g4g4r4g4g1g 2g2g2g2g2r2g2r2g2g2g2g2g2r2g2r2g2g2g2g 1g4g4g4r4g4g4g4r4g4g1g 2g2g2g2g2g2r2g2g2g2g2g2g2g2r2g2g2g2g2g
1g4g4g4g4g4g4g4g4g4g1g 2g2r2g2g2g2g2g2g2g2r2g2g2g2g2g2g2g2r2g 1g4r4g4g4g4r4g4g4g4r1g 2r2g2r2g2g2g2g2g2r2g2r2g2g2g2g2g2r2g2r 1g4r4g4g4g4r4g4g4g4r1g 2g2r2g2g2g2g2g2g2g2r2g2g2g2g2g2g2g2r2g
1g4r4g4g4g4r4g4g4g4r1g 2r2g2r2g2g2g2g2g2r2g2r2g2g2g2g2g2r2g2r 1r4g2r4g4g2r4g2r2g4g2g2r4g1r 2g2g2g2r2g2g2g2r2g2g2g2r2g2g2g2r2g2g2g 3g4g2r4g2r4g4g2r4g2r4g3g
2g2g2g2g2r2g2r2g2g2g2g2g2r2g2r2g2g2g2g 1g4g4g4r4g4g4g4r4g4g1g 2g2g2g2g2g2r2g2g2g2g2g2g2g2r2g2g2g2g2g 1g4g4g4r4g4g4g4r4g4g1g 2g2g2g2g2r2g2r2g2g2g2g2g2r2g2r2g2g2g2g 1g4g4g4r4g4g4g4r4g4g1g
2g2g2g2g2g2r2g2g2g2g2g2g2g2r2g2g2g2g2g'''),
    '11': ((725.7, 700.2, 986.4, 953.7), 32, (725.8, 987), '''
2r4g4r4g4r4g4r4g2r 1g2r2g2g2r2g2g2r2g2r2g2g2r2g2g2r1g 2g2r4g4g2r4g2r4g4g2r2g 1g2g2r2g2g2g2r2g2g2g2r2g2g2g2r2g1g 4g2r4g2r4g4g2r4g2r4g 1r2g2g2r2g2r2g2g2r2g2g2r2g2r2g2g1r 2r4g4r4g4r4g4r4g2r
1g2r2g2g2r2g2g2r2g2r2g2g2r2g2g2r1g 2g2r4g4g2r4g2r4g4g2r2g 1g2g2r2g2g2g2r2g2g2g2r2g2g2g2r2g1g 4g2r4g2r4g4g2r4g2r4g 1r2g2g2r2g2r2g2g2r2g2g2r2g2r2g2g1r 2r4g4r4g4r4g4r4g2r
1g2r2g2g2r2g2g2r2g2r2g2g2r2g2g2r1g 2g2r4g4g2r4g2r4g4g2r2g 1g2g2r2g2g2g2r4g2g2r2g2g2g2r2g1g 4g2r4g2r4g4g2r4g2r4g 1r2g2g2r2g2r2g2g2r2g2g2r2g2r2g2g1r 2r4g4r4g4r4g4r4g2r
1g2r2g2g2r2g2g2r2g2r2g2g2r2g2g2r1g 2g2r4g4g2r4g2r4g4g2r2g 1g2g2r2g2g2g2r2g2g2g2r2g2g2g2r2g1g 4g2r4g2r4g4g2r4g2r4g 1r2g2g2r2g2r2g2g2r2g2g2r2g2r2g2g1r 2r4g4r4g4r4g4r4g2r
1g2r2g2g2r2g2g2r2g2r2g2g2r2g2g2r1g 2g2r4g4g2r4g2r4g4g2r2g 1g2g2r2g2g2g2r2g2g2g2r2g2g2g2r2g1g 4g2r4g2r4g4g2r4g2r4g 1r2g2g2r2g2r2g2g2r2g2g2r2g2r2g2g1r 2r4g4r4g4r4g4r4g2r'''),
    '12': ((18.9, 1049.4, 212.9, 1236.5), 24, (24.4, 210), '''
1r2g2g2g2r2g2g2g2r2g2g2g1r 4g4g4g4g4g4g 1g2g2r2g2g2g2r2g2g2g2r2g1g 2g4r4g4r4g4r2g 1g2g2r2g2g2g2r2g2g2g2r2g1g 4g4g4g4g4g4g 1r2g2g2g2r2g2g2g2r2g2g2g1r 2r4g4r4g4r4g2r 1r2g2g2g2r2g2g2g2r2g2g2g1r
4g4g4g4g4g4g 1g2g2r2g2g2g2r2g2g2g2r2g1g 2g4r4g4r4g4r2g 1g2g2r2g2g2g2r2g2g2g2r2g1g 4g4g4g4g4g4g 1r2g2g2g2r2g2g2g2r2g2g2g1r 2r4g4r4g4r4g2r 1r2g2g2g2r2g2g2g2r2g2g2g1r 4g4g4g4g4g4g
1g2g2r2g2g2g2r2g2g2g2r2g1g 2g4r4g4r4g4r2g 1g2g2r2g2g2g2r2g2g2g2r2g1g 4g4g4g4g4g4g 1r2g2g2g2r2g2g2g2r2g2g2g1r'''),
    '13': ((275.2, 1050.2, 469.1, 1236.7), 24, (281, 466.5), '''
1r2g2r2g2g2r2g2r2g2g2r2g1r 2r2r2g2r2g2r2r2g2r2g2r2r 1g2r2g2r2r2g2r2g2r2r2g2r1g 2r2r2g2r2g2r2r2g2r2g2r2r 1r2g2r2g2g2r2g2r2g2g2r2g1r 2g2g2r2g2r2g2g2r2g2r2g2g 1r2g2r2g2g2r2g2r2g2g2r2g1r
2r2r2g2r2g2r2r2g2r2g2r2r 1g2r2g2r2r2g2r2g2r2r2g2r1g 2r2r2g2r2g2r2r2g2r2g2r2r 1r2g2r2g2g2r2g2r2g2g2r2g1r 2g2g2r2g2r2g2g2r2g2r2g2g 1r2g2r2g2g2r2g2r2g2g2r2g1r 2r2r2g2r2g2r2r2g2r2g2r2r
1g2r2g2r2r2g2r2g2r2r2g2r1g 2r2r2g2r2g2r2r2g2r2g2r2r 1r2g2r2g2g2r2g2r2g2g2r2g1r 2g2g2r2g2r2g2g2r2g2r2g2g 1r2g2r2g2g2r2g2r2g2g2r2g1r 2r2r2g2r2g2r2r2g2r2g2r2r 1g2r2g2r2r2g2r2g2r2r2g2r1g
2r2r2g2r2g2r2r2g2r2g2r2r 1r2g2r2g2g2r2g2r2g2g2r2g1r'''),
    '14': ((536.6, 1051.1, 729.0, 1238.5), 24, (540.6, 726.5), '''
1g2g2z2g2g2r2g2r2g2g2z2g1g 2g2z2g2g2r2g2g2r2g2g2z2g 1g2g2z2g2g2r2g2r2g2g2z2g1g 2g2g2z2g2g2r2r2g2g2z2g2g 1r2g2g2z2g2g2r2g2g2z2g2g1r 2r2g2g2z2g2g2g2g2z2g2g2r 1g2r2g2g2z2g2g2g2z2g2g2r1g
2r2g2g2z2g2g2g2g2z2g2g2r 1r2g2g2z2g2g2r2g2g2z2g2g1r 2g2g2z2g2g2r2r2g2g2z2g2g 1g2g2z2g2g2r2g2r2g2g2z2g1g 2g2z2g2g2r2g2g2r2g2g2z2g 1g2g2z2g2g2r2g2r2g2g2z2g1g 2g2g2z2g2g2r2r2g2g2z2g2g
1r2g2g2z2g2g2r2g2g2z2g2g1r 2r2g2g2z2g2g2g2g2z2g2g2r 1g2r2g2g2z2g2g2g2z2g2g2r1g 2r2g2g2z2g2g2g2g2z2g2g2r 1r2g2g2z2g2g2r2g2g2z2g2g1r 2g2g2z2g2g2r2r2g2g2z2g2g 1g2g2z2g2g2r2g2r2g2g2z2g1g
2g2z2g2g2r2g2g2r2g2g2z2g 1g2g2z2g2g2r2g2r2g2g2z2g1g'''),
    '15': ((791.9, 1052.9, 988.5, 1241.2), 24, (798.2, 985.4), '''
2z2g2g2z2r2r2r2z2g2g2z2g 1z2z2g2g2z2r2r2z2g2g2z2z1g 2z2g2g2z2r2r2r2z2g2g2z2g 1g2g2g2z2r2r2r2r2z2g2g2g1g 2g2g2z2r2r2z2r2r2z2g2g2g 1g2g2z2r2r2z2z2r2r2z2g2g1z 2g2z2r2r2z2g2z2r2r2z2g2z
1z2z2r2r2z2g2g2z2r2r2z2z1g 2z2r2r2z2g2g2g2z2r2r2z2g 1r2r2r2z2g2g2g2g2z2r2r2r1r 2r2r2z2g2g2z2g2g2z2r2r2r 1r2r2z2g2g2z2z2g2g2z2r2r1r 2r2r2z2g2g2z2g2g2z2r2r2r 1r2r2r2z2g2g2g2g2z2r2r2r1r
2z2r2r2z2g2g2g2z2r2r2z2g 1z2z2r2r2z2g2g2z2r2r2z2z1g 2g2z2r2r2z2g2z2r2r2z2g2z 1g2g2z2r2r2z2z2r2r2z2g2g1z 2g2g2z2r2r2z2r2r2z2g2g2g 1g2g2g2z2r2r2r2r2z2g2g2g1g 2z2g2g2z2r2r2r2z2g2g2z2g
1z2z2g2g2z2r2r2z2g2g2z2z1g 2z2g2g2z2r2r2r2z2g2g2z2g'''),
    '16': ((14.2, 1323.1, 209.8, 1511.2), 24, (20.5, 206), '''
1r2r2r4g2r2g2r4g2r2r1g 2r2g2r4g2r2r4g2r2g2r 1g4g2r4g2r4g2r4g1r 2r2g2r4g2r2r4g2r2g2r 1r2r2r4g2r2g2r4g2r2r1g 2g2r4g2r4g2r4g2r2g 3g4g2r4g2g2r4g3g 4g2g2r4g4g2r2g4g 1g4g2r4g2r4g2r4g1r
2r2g2r4g2r2r4g2r2g2r 1r2r2r4g2r2g2r4g2r2r1g 2g2r4g2r4g2r4g2r2g 1r2r2r4g2r2g2r4g2r2r1g 2r2g2r4g2r2r4g2r2g2r 1g4g2r4g2r4g2r4g1r 4g2g2r4g4g2r2g4g 3g4g2r4g2g2r4g3g 2g2r4g2r4g2r4g2r2g
1r2r2r4g2r2g2r4g2r2r1g 2r2g2r4g2r2r4g2r2g2r 1g4g2r4g2r4g2r4g1r 2r2g2r4g2r2r4g2r2g2r 1r2r2r4g2r2g2r4g2r2r1g'''),
    '17': ((271.6, 1323.6, 466.5, 1511.7), 24, (277.4, 464), '''
4g4g4r4r4g4g 1g2g2z2g2g2r2r2r2g2g2z2g1g 2g4z4g4r4g4z2g 1g2g2z2g2g2r2r2r2g2g2z2g1g 4g4g4r4r4g4g 1g2g2g2g2r2r2g2r2r2g2g2g1g 2r4g4r4g4r4g2r 1r2r2g2r2r2g2g2g2r2r2g2r1r 4r4r4g4g4r4r
1g2r2r2r2g2g2z2g2g2r2r2r1g 2g4r4g4z4g4r2g 1g2r2r2r2g2g2z2g2g2r2r2r1g 4r4r4g4g4r4r 1r2r2g2r2r2g2g2g2r2r2g2r1r 2r4g4r4g4r4g2r 1g2g2g2g2r2r2g2r2r2g2g2g1g 4g4g4r4r4g4g 1g2g2z2g2g2r2r2r2g2g2z2g1g
2g4z4g4r4g4z2g 1g2g2z2g2g2r2r2r2g2g2z2g1g 4g4g4r4r4g4g 1g2g2g2g2r2r2g2r2r2g2g2g1g 2r4g4r4g4r4g2r'''),
    '18': ((533.1, 1325.9, 729.6, 1514.4), 24, (540, 726), '''
1r2r2r2g2g2g2r2g2g2g2r2r1r 4r4g4g4g4g4r 1r2r2g2g2r2g2g2g2r2g2g2r1r 2r4g4r4g4r4g2r 1r2g2g2r2r2r2g2r2r2r2g2g1r 4g4r4r4r4r4g 1g2g2r2r2g2r2r2r2g2r2r2g1g 2g4r4g4r4g4r2g 1g2g2r2r2g2r2r2r2g2r2r2g1g
4g4r4r4r4r4g 1r2g2g2r2r2r2g2r2r2r2g2g1r 2r4g4r4g4r4g2r 1r2g2g2r2r2r2g2r2r2r2g2g1r 4g4r4r4r4r4g 1g2g2r2r2g2r2r2r2g2r2r2g1g 2g4r4g4r4g4r2g 1g2g2r2r2g2r2r2r2g2r2r2g1g 4g4r4r4r4r4g
1r2g2g2r2r2r2g2r2r2r2g2g1r 2r4g4r4g4r4g2r 1r2r2g2g2r2g2g2g2r2g2g2r1r 4r4g4g4g4g4r 1r2r2r2g2g2g2r2g2g2g2r2r1r'''),
    '19': ((790.0, 1328.9, 988.1, 1519.1), 24, (796.4, 985), '''
2r2g2g2r2g2g2r2g2g2r2g2g 1r2g2g2r2g2g2r2g2g2r2g2g1r 2g2g2r2g2g2r2g2g2r2g2g2r 1g2g2r2g2g2r2g2g2r2g2g2r1g 2g2r2g2g2r2g2g2r2g2g2r2g 1g2r2g2g2r2g2g2r2g2g2r2g1g 2r2g2g2r2g2g2r2g2g2r2g2g
1r2g2g2r2g2g2r2g2g2r2g2g1r 2g2g2r2g2g2r2g2g2r2g2g2r 1g2g2r2g2g2r2g2g2r2g2g2r1g 2g2r2g2g2r2g2g2r2g2g2r2g 1g2r2g2g2r2g2g2r2g2g2r2g1g 2r2g2g2r2g2g2r2g2g2r2g2g 1r2g2g2r2g2g2r2g2g2r2g2g1r
2g2g2r2g2g2r2g2g2r2g2g2r 1g2g2r2g2g2r2g2g2r2g2g2r1g 2g2r2g2g2r2g2g2r2g2g2r2g 1g2r2g2g2r2g2g2r2g2g2r2g1g 2r2g2g2r2g2g2r2g2g2r2g2g 1r2g2g2r2g2g2r2g2g2r2g2g1r 2g2g2r2g2g2r2g2g2r2g2g2r
1g2g2r2g2g2r2g2g2r2g2g2r1g 2g2r2g2g2r2g2g2r2g2g2r2g'''),
}


def verband(g, naam, voeg=.9, rand=None):
    """Baksteen in het verband van de figuur: koppen lopen door de muur, achter een strek ligt een tweede strek. `rand(i)` geeft per laag andere zijkanten."""
    (x0, y0, x1, y1), m, (a, b), lagen_ = VERBAND[naam]; lagen_ = lagen_.split(); u, h, v = (x1-x0)/m, (y1-y0)/len(lagen_), voeg/2; T = 4*u-voeg; n = len(lagen_); kleur = {'g': GEEL, 'r': BAK, 'z': ZWART}
    for i, laag in enumerate(lagen_):
        p, e = rand(i) if rand else (a, b); q, w = 0, sum(float(l) for l, _ in re.findall(r'([\d.]+)([grz])', laag)); yb, yo = y0+i*h+(v if i else 0), y0+(i+1)*h-(v if i < n-1 else 0)
        for l, c in re.findall(r'([\d.]+)([grz])', laag):
            s, t = x0+q*u, x0+(q+float(l))*u; q += float(l); s, t = p if s <= p+2.2 or q == float(l) else s+v, e if t >= e-2.2 or q == w else t-v
            if t-s < 1.6: continue
            g.vlak((s, yb, t, yo), 0, T if float(l) <= 2 else T/2-v, kleur[c], klein=1)
            if float(l) > 2: g.vlak((s, yb, t, yo), -T/2-v, T, GEEL, klein=1)
        g.vlak((p+.7, yb-(v if i else -.7)-.02, e-.7, yo+(v if i < n-1 else -.7)), -1, T-1, MORTEL)


def hoekblokken(g, x0, x1, kant, vakken):
    """Blokken bergsteen aan de zijkant van het baksteenwerk: een vlakke rand met een verhoogd vlak dat aan de buitenkant doorloopt."""
    for x, y0, y1 in vakken:
        a, b = (x0, x) if kant < 0 else (x, x1); g.vlak((a, y0+.4, b, y1-.4), 1.2, 32); w = 60
        g.samen(lambda: blok(g, (a-w, y0+2.6, b-2.8, y1-2.6) if kant < 0 else (a+2.8, y0+2.6, b+w, y1-2.6), 'p1.6+2', 1.2, (a, y0, b, y1)))


def fig_7(g):
    y = (378.6, 427.4, 476, 533, 582.4, 631.2); breed = lambda i: (380+8.13*(i+.5) > y[1] and 380+8.13*(i+.5) < y[2]) or (y[3] < 380+8.13*(i+.5) < y[4]); verband(g, '7', rand=lambda i: (388.8, 628.4) if breed(i) else (371.8, 644.6)); g.vlak((371, 378.4, 645.4, 631.4), -2, 31, MORTEL)
    for a, b in ((361.4, 378.6), (631.2, 647)):
        for p, q in ((354.4, 467.6), (467.6, 548.4), (548.4, 660.6)): g.vlak((p+(.4 if p > 355 else 0), a+(.4 if a > 400 else 0), q-(.4 if q < 660 else 0), b-(.4 if a < 400 else 0)), 1.2, 32)
    hoekblokken(g, 354.4, 0, -1, [(x, a, b) for x, a, b in zip((371.4, 388.4)*3, y, y[1:])]); hoekblokken(g, 0, 660.6, 1, [(x, a, b) for x, a, b in zip((645, 628.8)*3, y, y[1:])])


@blad('061L', 'Werk in gebakken steen: banden en figuren in gekleurde baksteen', (18, 5), 1553)
def _(b, H):
    g = Gevel(b, H)
    for naam in VERBAND: fig_7(g) if naam == '7' else verband(g, naam)
