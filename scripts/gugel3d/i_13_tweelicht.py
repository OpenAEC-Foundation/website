"""Deel I, plaat 42: tweelichtvensters."""
from i_12_dakvensters import *


# ---- Hulpen ----
def ringen(cs, y, r0, r1, onder):
    """Een vlakke ring van r0 tot r1 om bogen naast elkaar, recht door tot `onder`; tussen twee bogen snijden ze elkaar op het midden."""
    d = []
    for i, c in enumerate(cs):
        q = poort(c-r1, c+r1, onder, y).difference(poort(c-r0, c+r0, onder+1, y)) if r0 else poort(c-r1, c+r1, onder, y)
        d.append(q.intersection(box((cs[i-1]+c)/2 if i else c-r1-1, 0, (cs[i+1]+c)/2 if i+1 < len(cs) else c+r1+1, 9e3)))
    return unary_union(d)


def bogenrij(g, cs, y, r, leden_, uit, a=180, e=0, mat=N):
    """De buitenste leden van bogen die elkaar op het midden raken."""
    for i, c in enumerate(cs):
        a0 = a if not i else 180-math.degrees(math.acos((c-cs[i-1])/2/r)); a1 = e if i+1 == len(cs) else math.degrees(math.acos((cs[i+1]-c)/2/r)); g.lijst(cirkelboog(c, y, r, a0, a1, stap=4), leden_, uit, (2 if i+1 < len(cs) else 6) if i else (7 if i+1 < len(cs) else 0), mat)


def kap_(g, x0, x1, onder, tekst, uit=0, diep=14, mat=N, links=2, rechts=2): return g.kroon(x0, x1, onder, tekst, uit, links=links, rechts=rechts, diep=diep, mat=mat)


def verdiept(g, v, uit, d=1.4, rand='', mat=N, diep=2):
    """Een verdiept veld in een vlak dat al een gat heeft op die plaats."""
    g.vlak(v, uit-d, diep, mat); rand and rand_(g, v, rand, uit-d, 1, mat)


def strookstijl(g, x0, x1, y0, y1, p, uit, d=1.4, diep=14, mat=N):
    """Een stijl met een verdiept veld; `p` = (x0, y0, x1, y1) van het veld."""
    g.vlak((x0, y0, x1, y1), uit, diep, mat, [box(*p)]); verdiept(g, box(*p), uit, d, mat=mat, diep=diep)


def velling(g, x, y0, y1, b, d, kant, uit=0, diep=10, mat=N):
    """Een schuine kant langs een dagkant: x is de dagkant, `kant` 1 als de opening rechts ligt; b breed en d diep."""
    p = [(x-kant*b, -uit), (x, d-uit), (x, diep), (x-kant*b, diep)]; g.zet(mat, 2, round(g.H-y1, 1), round(g.H-y0, 1), rond(Polygon(p)))


def lichten(g, vak, O, y0, y1, b=2., d=2.4, uit=0, diep=10, mat=N, glas=-6, gaten=()):
    """Een natuurstenen vlak met lichten; tussen y0 en y1 zijn de dagkanten schuin afgesneden."""
    schuin = [box(q.bounds[0]-b, y0, q.bounds[2]+b, y1) for q in O]; g.vlak(vak, uit, diep, mat, [*O, *schuin, *gaten])
    for q in O:
        x0, _, x1, _ = q.bounds; velling(g, x0, y0, y1, b, d, 1, uit, diep, mat); velling(g, x1, y0, y1, b, d, -1, uit, diep, mat); glas is not None and ruit(g, q, glas, 1.4)


def glad(g, doe):
    """Een lichaam uit meer stukken, zonder naden."""
    i = len(g.b.d); doe(); d = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': d, 'n': 1})


def afgeschuind(g, x0, x1, punten, b, diep=24, links=1, rechts=1, mat=N):
    """Een stijl met schuine kanten die vloeiend uitlopen: `punten` = [(y, breedte van de schuine kant), ...] van boven naar beneden, b is de grootste breedte."""
    def maak():
        a, e = x0+(b if links else 0), x1-(b if rechts else 0); y0, y1 = punten[0][0], punten[-1][0]; g.vlak((a, y0, e, y1), 0, b+1, mat); g.vlak((x0, y0, x1, y1), -b, diep, mat)
        for x, k in ([(x0, -1)] if links else [])+([(x1, 1)] if rechts else []):
            i = x-k*b
            for (ya, ta), (yb, tb) in zip(punten, punten[1:]):
                za, zb = g.H-ya, g.H-yb; s = (ta-tb)/(za-zb); Q = lambda *v: rond(Polygon([(u, g.H-y) for u, y in v]).buffer(0)); p, q = i+k*(b-ta), i+k*(b-tb)
                if ta+tb < 2*b-.02: g.zet(mat, 0, 0, round(b+1, 2), Q((i, ya), (p, ya), (q, yb), (i, yb)))
                if ta+tb > .02: g.b.d.append({'g': [[mat, 0, round(ta-s*za, 3), round(2*b+1, 2), Q((p, ya), (x, ya), (x, yb), (q, yb)), round(s, 5), 0, 1]], 'm': [1, 0, 0, 0, k, 1, 0, round(-k*i-b, 3), 0, 0, 1, 0]})
    glad(g, maak)


def lagen_naast(g, x0, x1, ys, uit=0, diep=14, stoot=None, voeg=.8):
    """Muurwerk naast een venster: lagen tussen de lintvoegen `ys`, met in de lagen uit `stoot` een stootvoeg op die x."""
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        k = [x0, *([stoot[i]] if stoot and i in stoot else []), x1]
        for u, w in zip(k, k[1:]): g.vlak((u+(voeg/2 if u > x0 else 0), a+voeg/2, w-(voeg/2 if w < x1 else 0), b-voeg/2), uit, diep)
    g.vlak((x0+.3, ys[0]+.5, x1-.3, ys[-1]-.5), uit-.8, diep-1, MORTEL)


def bladkap(g, x0, x1, onder, top, uit, mat=N):
    """Kapiteel van een pilaster: dekplaat, twee krullen en drie acanthusbladen."""
    c, w, h = (x0+x1)/2, x1-x0, onder-top; a = h*.17; g.vlak((x0+w*.05, top+a*.6, x1-w*.05, onder-h*.06), uit, 1, mat); g.vlak((x0-w*.1, top, x1+w*.1, top+a), uit+w*.14, 1, mat); kap_(g, x0, x1, onder, f't{h*.12}+{h*.07}', uit, 1, mat)
    acanthus(g, c, top+h*.34, onder-h*.1, w*.52, uit, 4, mat)
    for s in (1, -1): acanthus(g, c+s*w*.35, top+h*.5, onder-h*.1, w*.36, uit, 3, mat); krul(g, c+s*w*.4, top+h*.33, h*.17, s, 90, 1.4, .34, None, uit+.8, mat)
    bloem(g, c, top+a*.7, h*.13, 6, uit+w*.14, mat, 1)


def kandelaber(g, x, y0, y1, w, uit, mat=N):
    """Een staande ornamentband: een steel met vaasjes, bladen, krullen en knoppen, van onder (y1) naar boven (y0)."""
    def maak():
        n = max(1, round((y1-y0)/w/1.9)); d = (y1-y0)/n; b = w/2; steel(g, [(x, y1), (x, y0)], w*.07, w*.06, uit, 1.2, mat)
        for i in range(n):
            y = y1-d*i
            if i % 2 == 0:
                bol(g, x, y-d*.08, b*.62, d*.05, hoog=b*.4, uit=uit, mat=mat); bol(g, x, y-d*.27, b*.52, d*.15, hoog=b*.55, uit=uit, mat=mat); bol(g, x, y-d*.45, b*.42, d*.035, hoog=b*.4, uit=uit, mat=mat)
                for s in (1, -1): bloemblad(g, x, y-d*.46, d*.36, b*.5, s*40, None, uit, .8, mat); krul(g, x+s*b*.55, y-d*.62, b*.3, s, 180 if s > 0 else 0, 1.2, .36, None, uit, mat)
                bloemblad(g, x, y-d*.5, d*.42, b*.55, 0, None, uit, .8, mat)
            else:
                for s in (1, -1):
                    bloemblad(g, x, y-d*.02, d*.4, b*.52, s*46, None, uit, .8, mat); bloemblad(g, x, y-d*.34, d*.36, b*.46, s*58, None, uit, .8, mat); krul(g, x+s*b*.52, y-d*.78, b*.32, -s, 270, 1.2, .36, None, uit, mat)
                bloem(g, x, y-d*.44, b*.34, 6, uit+.4, mat, 1); bloemblad(g, x, y-d*.6, d*.34, b*.5, 0, None, uit, .8, mat)
    g.samen(maak)


def klokjes(g, x, y0, y1, w0, w1, n, uit, u1=None, mat=N):
    """Een hangend snoer van klokbloemen, naar onderen smaller."""
    def maak():
        d = (y1-y0)/n
        for i in range(n):
            t = i/max(1, n-1); w = w0+(w1-w0)*t; y = y0+d*i; u = uit+((uit if u1 is None else u1)-uit)*t
            for s in (1, -1): bloemblad(g, x+s*w*.1, y, d*1.05, w*.62, 180-s*30, None, u, .7, mat)
            bloemblad(g, x, y+d*.1, d*1.1, w*.3, 180, w*.24, u+.3, .8, mat)
    g.samen(maak)


def treden_(g, p, stappen, mat=N, onder=None):
    """Een rand in platte lagen langs een veld met scherpe punten: stappen = [(breedte vanaf de rand, voorvlak), ...]; de lagen volgen de rand tot in de punt."""
    d = 0
    for e, u in stappen:
        r = p.buffer(-d, join_style=2, mitre_limit=8).difference(p.buffer(-e, join_style=2, mitre_limit=8)); d = e
        for q in delen(r): q.area > .5 and g.vlak(q.simplify(.03), u, 1 if onder is None else u-onder, mat)


def fig_1_3(g):
    # 1: twee vensters naast elkaar in een doorlopende omlijsting.
    O = [box(112, 138.5, 217, 374), box(251, 138.5, 357.6, 374)]; g.vlak((93, 118, 376, 374), 0, 16, N, O)
    for q in O: x0, y0, x1, y1 = q.bounds; g.omlijst((x0, y0, x1, 373.8), 'r10+1 k3+2.6 r2+.8 r1.8+1', 0)
    [g.vlak((q.bounds[0]-1, 369.4, q.bounds[2]+1, 375), -3, 14) for q in O]; kap_(g, 93, 376, 120.6, 'r2+1 r3.4-.4 h2.6+3 r1.6+1 o6.4+4.6 r2+1.4', 5, 16)
    g.vlak((82, 373.8, 388, 385), 3, 18); g.kroon(82, 388, 394.6, 'r2+1 r2.4+1 r1.4-1 k3+2 r1+.6', 1, links=0, rechts=0, diep=18)
    # 2: drielicht met kruisdorpel onder een segmentboog, alles in natuursteen.
    c = 303.8; hoofd = lambda a, b: Polygon([(a, 317.6), (a, 239), (a+.8, 236), (a+2.2, 234.6), (a+2.6, 233), (a+4.6, 232.2), (a+5, 230.6), (a+5, 227.4), (b-5, 227.4), (b-5, 230.6), (b-4.6, 232.2), (b-2.6, 233), (b-2.2, 234.6), (b-.8, 236), (b, 239), (b, 317.6)])
    O = [hoofd(a, b) for a, b in ((268.6, 288.4), (294.8, 313.6), (320, 339.4))]; T = box(258.4, 261.4, 349.2, 267.8); lichten(g, unary_union([box(263, 221.6, 344.6, 312), box(258.4, 230.6, 349.2, 239), T, box(259.2, 311.6, 349.2, 320)]), O, 241.6, 309)
    g.vlak(box(266, 261.4, 342, 267.8), -1, 8); m, R, h = 297.8, 85.8, 27.2
    for a0, a1, k in ((90+h, 90+h-5.2, 1), (90+h-5.2, 93, 0), (93, 87, 1), (87, 90-h+5.2, 0), (90-h+5.2, 90-h, 1)):
        if k: g.vlak(Polygon([*cirkelboog(c, m, R, a0, a1, stap=2), *cirkelboog(c, m, R+10.4, a1, a0, stap=2)]).buffer(-.3, join_style=2), 1.6, 12); q = [(c+(R+5.2)*math.cos(math.radians((a0+a1)/2+x)), m-(R+5.2)*math.sin(math.radians((a0+a1)/2+x))) for x in (-1.6, 0, 1.6)]; [bol(g, x, y+dy, 1.1, 1.3, hoog=1, uit=1.6) for x, y in q for dy in (-2.8, .2, 3)]
        else: g.boogstenen(c, m, R, R+10.4, 11, 0, a0, a1, .8, BAK, 12); g.vlak(Polygon([*cirkelboog(c, m, R+.4, a0, a1, stap=2), *cirkelboog(c, m, R+10, a1, a0, stap=2)]), -.8, 11, MORTEL)
    g.vlak(Polygon([*cirkelboog(c, m, R, 90+h, 90-h, stap=3), (c+39, 222), (c-39, 222)]), -1.4, 11, BAK)
    # 3: de middenstijl van dat venster in het groot en de doorsnede over de dorpels.
    H_ = Polygon(pad('118.6,177 118.6,193 B125,193.4,131.4,196,131,202.6 129,204 129,207 150,207 150,204 148.6,202.6 B148,196,154,193.4,160.6,193 160.6,177 163.6,180 160.6,183 160.6,177 118.6,177 118.6,183 115.6,180')).buffer(0); g.vlak(H_, 0, 26); g.vlak((114, 170, 165, 177), 0, 26)
    g.vlak((132, 220, 148, 231), 0, 26); g.vlak((133, 207, 147, 220), .1, 26); g.vlak((132, 207, 148, 220), -1.4, 26); afgeschuind(g, 132, 148, [(231, 0), (250, 6), (317.6, 6), *[(317.6+13.8*i/8, 6*(1-(i/8)**1.7)) for i in range(1, 9)]], 6, 26)
    g.vlak((132, 331.4, 150, 336), 0, 26); g.vlak((114, 335.6, 168, 341), 0, 26); [bloemblad(g, x, 219.6, 8, 4, 0, 1.6, -.4, .4) for x in (135.4, 144.6)]
    k = 20; snit(g, '174.6,156 206.6,156 206.6,174 B202,175,199,178,198.6,183 191.6,183 191.6,180.6 178.6,180.6 174.6,177', '', N, k, k); snit(g, '175.4,238 178.4,234 179,232.4 191.6,232.4 191.6,231 195,231 198,236 206.6,245 206.6,250 191.6,250 191.6,248 179,248 178,246.4 175.4,243.6', '', N, k, k)
    snit(g, '180.6,321 180.6,318.6 B183,316,185,317.4,186.6,320 187.6,315 191,314.6 192,317.6 198,317.6 208.4,334 208.4,340.6 180.6,340.6', '', N, k, k); snit(g, '163.6,321 180.6,321 180.6,325.4 171.4,325.4 171.4,339 168,339 168,325 166,324.6', '', HOUT, k, k)
    g.vlak((178.6, 180, 191.6, 233), 8, 0); g.vlak((178.6, 247, 191.6, 318), 8, 0); g.vlak((191.6, 249, 198.6, 318), 6, 0); snit(g, '186.6,250 190.6,251 190.6,256 187.6,258 187.6,304 192.6,308 194,311 189.6,310 187,313', '', HOUT, k, k); g.vlak((188.4, 256, 189.6, 306), k-.4, -.6, GLAS)


def fig_4_9(g):
    # 4 en 5: twee halve vensters tegen elkaar: links met een omlijsting in blokken, rechts met pilasters.
    X = 525.4; O = box(445, 141, 513, 293.4); ys = [125, 150, 175, 199.6, 223.6, 248, 271.6, 296]
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        for u, w in (((405, 424), (424, 442.4)) if i % 2 else ((405, 442.4),)): g.vlak((u+(.4 if u > 405 else 0), a+.4, w-(.4 if w < 440 else 0), b-.4), 0, 18)
    g.vlak((405, 101, 424, 125.4), -.8, 17); g.vlak((405, 125, 442, 296), -.8, 17, MORTEL); g.vlak((424, 119, X, 137.4), 4, 18); g.vlak((442.4, 137.4, X, 142), 0, 18); g.vlak((442.4, 141, 445, 296), -3, 18); g.vlak((513, 141, 516.4, 294), -3, 18); ruit(g, O, -10, 3)
    kap_(g, 424, 442.4, 150.4, 'r2+1 r3-1 h2.4+2 r1.4+.6 k2.4+2 r1.6+.8', 2, 18); g.vlak((516.2, 141, X, 294), 2, 18); g.kroon(516.2, X, 150.4, 'r2+1 r3-1 h2.4+2 r1.4+.6 k2.4+2 r1.6+.8', 2, links=2, rechts=0, diep=18); g.kroon(516.2, X, 296, 'r4+3 r1.6-1 h2.6-1.6', 2, links=2, rechts=0, diep=18)
    g.kroon(424, X, 121, 'r2+1 r1.6-.4 h2.6+2 r1.4+4 r4+.8 r1.4+1 o4+3.4 r1.6+1', 4, links=2, rechts=0, diep=18); g.kroon(405, X, 312.6, 'r3+1 r2.4+1 h2+2 r4+1 r2+1 r2.4-1 r2-1', 2, links=0, rechts=0, diep=18)
    P = box(535, 149, 609.6, 304); g.vlak((X, 113, 628, 149), 4, 18); g.vlak((X, 148, 628, 308), 0, 18, N, [P]); ruit(g, P, -10, 3); g.kroon(X, 628, 149, 'r14 r1.4+1 k2.6+2 r1.6+.8', 4, links=0, rechts=2, diep=18); g.kroon(X, 628, 116, 'r1.4+1 h3+3 r1+3 r4.6+.8 r1+1 o4+3 r1.4+1', 4, links=0, rechts=2, diep=18)
    for a, b, li in ((X, 535, 0), (609.6, 628, 2)): g.vlak((a, 162, b, 300), 4, 1); g.kroon(a, b, 163, 't2.4+1 r5-.0 k4+4.6 r1+.8 r2.6+.8', 4, links=li, rechts=2, diep=1); g.kroon(a, b, 307.4, 't4+3 r1+.6 h2-2 r1.4-.8', 4, links=li, rechts=2, diep=1)
    g.kroon(X, 630, 320, 'r2.4+1 h3+3 r5+1.4 r1+1 k2+1.4 r1.4-1', 2, links=0, rechts=2, diep=18); g.vlak((X, 303, 628, 309), 0, 18)
    # 6: twee bogen op een middenpijler en twee aanzetten.
    C = (749.4, 882.6); y = 180; g.vlak(ringen(C, y, 53, 73, 180.6), 0, 16); bogenrij(g, C, y, 73, 'r1.4+1.4 r2.6+.6 k3+1.6 r1.4+1', 0); [g.vlak(q, 0, 16) for q in ((668, 197, 696.6, 371), (935.4, 194, 963, 371))]; g.vlak((802.4, 197, 829.6, 356), 0, 16)
    for a, b in ((668, 696.6), (802.4, 829.6), (935.4, 963)): kap_(g, a, b, 197.4, 't3+1.4 r5 h2.4+2.4 r3.6+1.6 r1+.8 r3+1.2', 0, 16)
    kap_(g, 802.4, 829.6, 371, 'r7+4 h3.6-2.6 r1+.6 r3-1.4', 0, 16); [g.vlak(q, -3, 15) for q in ((696, 366, 803, 372), (829, 366, 936, 372))]; g.vlak((653, 370.6, 978, 384), 2, 18); g.kroon(653, 978, 390, 'r2+1 h3+1.6 r1.4+.6', 0, links=0, rechts=0, diep=18)
    # 7: doorsnede over de onderdorpel met het raam en de vensterbank.
    k = 18; snit(g, '954,98 967.6,98 968,95 975,95 975,98 981,98 1006.6,129 1006.6,143 954,143', '', N, k, k); snit(g, '930,102.6 954,102.6 954,111.4 942,111.4 942,108.6 939,108.6 939,111.4 934,111.4 930,107', '', HOUT, k, k); snit(g, '965,66 972,66 972,75 979,81 979,82.4 972,83.6 981,90 986.4,95 984,98 977,98 976,94.4 968,94 968,88 965,86', '', HOUT, k, k); snit(g, '973.6,66 975,66 975,76 973.6,75', '', GLAS, k, k); g.vlak(Polygon(pad('988,70 1006.6,70 1006.6,121.4 B997,117,991,109,991.4,98 988,98')), 8, 0)
    # 8: drielicht onder een strekse boog van negen stenen.
    O = [box(a, 235.6, b, 312) for a, b in ((713.4, 733.6), (740, 760), (767, 787))]; lichten(g, unary_union([box(706, 230, 794.4, 316.4), box(700.6, 238.4, 799.4, 250.4), box(700.6, 291.4, 799.4, 303.6)]), O, 247, 306, 2.4, 2.6); c, m, R, h = 750.2, 314.4, 95, 27.3
    g.boogstenen(c, m, R, R+10.6, 9, 1, 90+h, 90-h, .8, N, 12); g.vlak(Polygon([*cirkelboog(c, m, R+.3, 90+h-.2, 90-h+.2, stap=2), *cirkelboog(c, m, R+10.2, 90-h+.2, 90+h-.2, stap=2)]), 0, 11, MORTEL); g.vlak(Polygon([*cirkelboog(c, m, R, 90+h, 90-h, stap=3), (c+43.4, 230.4), (c-43.4, 230.4)]), -1, 11)
    # 9: de afgeschuinde stijlen in het groot, van voren en in doorsnede.
    boven = lambda b: [(200, 0), (220, 0), *[(220+28*i/10, b*math.sin(math.pi*.62*i/10)/math.sin(math.pi*.62)*(1 if i else 0)) for i in range(1, 11)]]; onder = lambda ya, yb, b: [(ya+(yb-ya)*i/8, b*(1-(i/8)**2)) for i in range(1, 9)]
    afgeschuind(g, 833.6, 846.6, [*[(y, min(t, 6)) for y, t in boven(5.4)], (278, 5.4), *onder(278, 288, 5.4), (315, 0)], 6, 24, 0, 1); afgeschuind(g, 874, 890.8, [*[(y, min(t, 6)) for y, t in boven(5.4)], (287, 5.4), *onder(287, 315, 5.4)], 6, 24)
    g.vlak((833.6, 193, 890.8, 200.4), 0, 24); g.vlak((846.4, 200, 874.2, 208.6), -8, 24); g.vlak((833.6, 314.6, 890.8, 322), 0, 24); g.vlak((846.4, 288, 874.2, 315), -14, 24)
    snit(g, '898.6,193 920,193 920,208 906.4,208 898.6,200.6', '', N, k, k); snit(g, '898.6,315 916,290.6 926,290.6 926,287.4 934,287.4 934,322 898.6,322', '', N, k, k); g.vlak(Polygon(pad('898.8,200 906.4,208 920,208 920,290.6 916,290.6 899,314 904.6,286 904.6,248 902,247 B903,238,908,234,898.8,220')).buffer(0), 8, 0)


def fig_10_13(g):
    # 10: venster met een middenzuil, een omlijsting die naast de borstwering doorloopt en verdiepte velden.
    c = 525.6; O = box(446.6, 379, 604.6, 534); g.vlak((420, 354, 631.4, 593), 0, 18, N, [O, box(422, 358.6, 629.4, 590).difference(box(428.6, 364, 622.8, 600))]); g.vlak(box(421, 357.6, 630.4, 591).difference(box(429.6, 365, 621.8, 601)), -2, 16)
    g.omlijst((446.6, 379, 604.6, 537), 'r7+.8 r1+1 k1.8+1.4 r2.4+.6 h1.6+1 r1+.6', 0); ruit(g, O, -10, 3); g.vlak((516.4, 396, 534.8, 524), 3, 14); kap_(g, 516.4, 534.8, 397.6, 't1.8+.8 r7.6 r1+.8 k3+3 r3.6+1', 3); kap_(g, 516.4, 534.8, 537.4, 'r6+3.4 r1-1 t2.4+1 h2-1.6 r1-.6 t1.6+.6', 3); g.vlak((446, 532.8, 605, 538), -3, 16)
    kap_(g, 419, 632.6, 356, 't3+1.4 r2 h2.4+3 r1+3.4 r4+.8 r.8+.8 k2.6+2 r1.2+.6', 2, 20); g.vlak((431.6, 537, 620, 550), 0, 18); kap_(g, 436, 616, 549.6, 'r1.6+1 h2.4+1.6 r1+1 r3+.8 r1+.6 r2+.8 r1-1', 0, 1)
    for s in (1, -1):
        p = [(c-s*(c-x), y) for x, y in ((439.4, 557.4), (511, 557.4), *[(c-18.6*math.cos(math.radians(a)), 567.6-18.6*math.sin(math.radians(a))) for a in range(30, -31, -10)], (511, 577.8), (439.4, 577.8))]; q = Polygon(p).buffer(0).simplify(.1); rand_(g, q, 'r1.4+1.4 r1-.8 h1.6-.4', 0, 1)
    g.knop(c, 567.4, 11, 'r2+1.6 r1-.6 h2.4-.8 k3+.8 r1', 0); g.kroon(431.6, 620, 593, 'r3.4+1.6 k2.4-.8 r2+.4', 0, links=0, rechts=0, diep=1); g.vlak((417.6, 592.6, 635, 603.4), 3, 20)
    # 11: groot dubbel venster met een hoofdgestel, een doorlopende architraaf en een borstwering met zes velden.
    O = [box(116.6, 504.4, 221.6, 737), box(253.6, 504.4, 359, 737)]; g.vlak((82.6, 450, 391, 738), 0, 18, N, O)
    for q in O: x0, y0, x1, y1 = q.bounds; g.omlijst((x0, y0, x1, 737), 'r1.4+1 h2.4+1 r1.4+.6 r2+.6 r1+.8 r2.6+.6', 0)
    g.lijst([(95, 738), (95, 483), (378.6, 483), (378.6, 738)], 'r2+1.4 r2.6+.8 k2.4+1.6 r1+.8 r3.8+.6', 0); [g.vlak((q.bounds[0]-1, 733.4, q.bounds[2]+1, 739), -3, 16) for q in O]
    kap_(g, 82.6, 391, 451.4, 'r2+1 h4.4+6 r1+3.4 r7+.8 r1.4+1 o5+3.6 r1.6+1', 1, 26); g.vlak((81.6, 752, 395.8, 818), 2, 20); kap_(g, 81.6, 395.8, 755, 'r2+1 h3.4+3.6 r1+2.4 r5+.8 r1+.8 k2.6+2.4 r1.6+.6', 2, 24)
    for a, b in ((92.6, 131), (143, 182.4), (193.4, 233), (244.4, 283.8), (293.4, 334), (345, 384.6)):
        rand_(g, (a, 766.6, b, 805.6), 'r1.4+1.2 r1-.6', 2)
        for x, y in ((a+4, 770.6), (b-4, 770.6), (a+4, 801.6), (b-4, 801.6)): g.knop(x, y, 1, 'k.6+.8', 2)
    kap_(g, 81.6, 395.8, 823, 'h3-3 t2.6+1.2', 5.4, 20); g.vlak((75, 822, 401.6, 838.4), 7, 22)
    # 12: tweelicht met een versierde middenstijl en een fries met koppen en slingers.
    c = 169.4; O = box(139, 613, 200, 696); g.vlak((130, 588, 209, 696), 0, 14, N, [O]); ruit(g, O, -8, 2); g.omlijst((139, 613, 200, 695.6), 'r2+1 r1.4-.4 r1.4+1', 0); g.vlak((165, 612, 173.8, 696), 1, 12); [bloemblad(g, c, 624+10*i, 11, 6.4, 0, 1.8, 1, .7) for i in range(8)]
    for s in (1, -1): x = c+s*36.6; g.vlak((x-2.4, 609, x+2.4, 695.6), 1.6, 1); [bloemblad(g, x, 618+9.4*i, 9, 4.2, 0, 1.6, 1.6, .6) for i in range(9)]
    kap_(g, 130, 209, 609, 'r1.4+1 r2.4+.6 r1+.6', 1.6); [masker_(g, x, 594.4, 7.6, 1, .7, vrouw=1) for x in (138, c, 201)]; [slinger(g, a, 592, b, 592, 5, 3.6, .6, linten=0) for a, b in ((143, 164), (175, 196))]; kap_(g, 130, 209, 589.6, 'r1.4+1 h3+3 r1+1 r2.4+1 o3+4 r1.4+1', 1, 18)
    g.kroon(119, 220, 705.6, 'r1.4+1 t2.6+1 r1.6+1 r2.6+.6 r1.6+1', 0, links=0, rechts=0, diep=16)
    # 13: tweelicht met een open fronton en een lelie.
    c = 306.6; O = [box(274, 604.4, 302, 693), box(311.2, 604.4, 340.4, 693)]; g.vlak((263.6, 583, 350.6, 703.6), 0, 14, N, O); [ruit(g, q, -8, 1.8) for q in O]; rand_(g, (274, 604.4, 340.4, 693), 'r2.4+.6 r1+.8 r3+.6 r1+.8 r2+.6', 0, 0); [rand_(g, q, 'r1+.8', -.8, 1) for q in O]
    kap_(g, 263.6, 350.6, 594.4, 'r1.4+1', 2); [g.knop(x, 588.8, 4.4, 'r1+1.4 r1-1 k2+1.4', 1) for x in (271.4, c, 342)]; [g.vlak((c+s*x-.7, 584.6, c+s*x+.7, 593), 1.6, 1) for s in (1, -1) for x in (8.4, 11, 13.6, 23, 25.6, 28.2)]; [diamant(g, c+s*18-2.4, c+s*18+2.4, 586, 591.6, 0, 2) for s in (1, -1)]
    kap_(g, 263.6, 350.6, 584, 'r1.2+1 h1.8+3 r1.4+1', 1, 18); g.geveltop(261, 352, 580.4, 562, 'r1+.6 r3+1 r1+1', 'r1+.6 k1.6+1.4 r1+.6', 1, 0, gat=(292, 321.2), diep=14)
    g.vlak([(c-14, 581), (c-12, 577), (c-4, 574), (c+4, 574), (c+12, 577), (c+14, 581)], 1, 6)
    for s in (1, -1): krul(g, c-s*6.8, 572.6, 4.4, s, 0 if s > 0 else 180, 1.5, .3, aan=[(c-s*1.6, 580), (c-s*1.4, 576)], uit=1); krul(g, c-s*17.4, 577, 3, -s, 90, 1.3, .34, uit=1)
    bloemblad(g, c, 566, 9.4, 5, 0, 2.4, 1, .8); [bloemblad(g, c+s*1, 567, 7, 3.4, s*52, 2, 1, .8) for s in (1, -1)]; bol(g, c, 568, 2, 1.6, hoog=2.6, uit=1); steel(g, [(c, 582), (c, 566)], 1.4, 1.2, 1)


def fig_14_17(g):
    # 14: twee bogen op smalle pijlers met verdiepte velden, onder een hoofdgestel.
    C = (481.2, 571.4); y = 697.4; O = ringen(C, y, 0, 37.4, 838); g.vlak((428, 630, 624.4, 839), 0, 16, N, [O, *[box(a+3.4, 717, b-3.4, 827.4) for a, b in ((428.6, 445), (518, 535), (608.4, 625))], *[Point(x, 645.4).buffer(3.8) for x in (442.8, 526.2, 610)]]); ruit(g, O.intersection(box(0, 0, 526.2, 9e3)), -9, 2.4); ruit(g, O.intersection(box(526.4, 0, 9e3, 9e3)), -9, 2.4)
    for a, b in ((428.6, 445), (518, 535), (608.4, 625)): verdiept(g, box(a+3.4, 717, b-3.4, 827.4), 0, 1.6); kap_(g, a, b, 714.4, 'r1.4+.8 r3-.4 t2+1.4 h2+1.4 r1+.8 r2+1', 0, 16); kap_(g, a, b, 839, 'r2.6+3 k3-1.6 r1.6-.6', 0, 16)
    for c in C: g.boog(c, y, 37.4, 'r1+.6 r1.6+.6', 0, 180, 0, onder=702.6)
    bogenrij(g, C, y, 49, 'r1+1.2 r1.8+.6 k1.2+.8', 0); [verdiept(g, Point(x, 645.4).buffer(3.8), 0, 5, diep=10) for x in (442.8, 526.2, 610)]; g.vlak(box(428, 631, 624.4, 703).difference(box(431.6, 634.8, 620.4, 703)), 1.4, 1)
    kap_(g, 428, 624.4, 633.6, 'r2+1 r1.4+.6 h3+3.4 r1+3 r3.6+.8 r1+.8 k3+2.6 r1.4+.8', 1.4, 24); g.vlak((445, 835.6, 519, 840), -3, 15); g.vlak((535, 835.6, 609, 840), -3, 15); kap_(g, 428, 626, 856.6, 'r3+.6 r4+1 k2.6+2 r5.4+2.6 r1+.8 k2+1.6 r1.4+.6', 0, 24)
    # 15: twee bogen op pijlers met velden, een spiegel met ronde gaten en een borstwering.
    C = (747.6, 881.4); y = 557.6; O = ringen(C, y, 0, 54.4, 768); P = ((667.6, 693), (802.4, 827), (935.8, 961.6)); g.vlak((659.8, 451, 971.4, 768), 0, 18, N, [O, *[box(a+4.4, 581, b-4.4, 751) for a, b in P]])
    for a, b in P: verdiept(g, box(a+4.4, 581, b-4.4, 751), 0, 1.8); g.vlak((a, 562, b, 581), 1, 1); kap_(g, a, b, 578.4, 't2.6+1 r4.4 k2.4+2 r1.4+.8 h2.4+1.4 r3.4+1', 1, 18); kap_(g, a, b, 768, 'r6+4 k2.4-1.6 r1-.6 t2.4+.4 r1-1', 1, 18)
    g.vlak(ringen(C, y, 54.4, 61, 562), .6, 1); g.vlak(ringen(C, y, 61, 68, 562), 1.6, 1); g.vlak(ringen(C, y, 68, 75.6, 562), 2.6, 1); bogenrij(g, C, y, 75.6, 'r1.2+1.4 k2.6+1.4 r1.2+.6', 2.6)
    boven = box(665.6, 475.4, 964.8, 562).difference(ringen(C, y, 0, 80, 563)).difference(unary_union([Point(x, 493).buffer(4) for x in (682.4, 814.6, 946.8)]))
    for d in delen(boven): x0, y0, x1, y1 = d.bounds; d.area > 60 and g.vlak(d.intersection(box(671.6, 482, 958.8, 562)), .1, 1)
    g.lijst([(958.8, 545), (958.8, 482), (671.6, 482), (671.6, 545)][::-1], 'r1.6+1 h2+1.2 r2+.8', 0); [(kring(g, x, 493, 4, 'r1+.4 k1.6+1.4', 0), g.knop(x, 493, 4.2, 'k2+.4 r1-1.4', 0)) for x in (682.4, 814.6, 946.8)]
    kap_(g, 659.8, 971.4, 469.4, 'r2+1 k2.4+1.8 r1.8+1', 0, 20); kap_(g, 659.8, 971.4, 451.6, 'r1.4+1 h3+2.4 r1+6 r5.4+.8 r1+1 o4.6+3.4 r1.8+1', 0, 28); [g.vlak(q, -3, 16) for q in ((693, 763.4, 803, 769), (827, 763.4, 936, 769))]
    g.vlak((660.4, 778, 970.8, 836), 2, 20); kap_(g, 660.4, 970.8, 780.6, 'r1.4+1 h2.4+2.4 r1+2 r4+.8 r1+.8 k2.4+2 r1.4+.6', 2, 26); [rand_(g, q, 'r2+1.4 r1.4-1.8 r1-.6', 2) for q in ((668.6, 786.4, 693.4, 827.4), (701.6, 786, 928, 827), (936, 785.6, 961.6, 826.6))]; g.vlak((655.6, 843, 977, 856), 7, 24); kap_(g, 660.4, 970.8, 844, 'h4.4-3 r1.4-.6 k2.6-1', 6.6, 22)
    # 16: drielicht in baksteen, met drie boogjes en blokken langs de dagkant.
    m = Muur(g, (694.6, 588, 800.8, 724), 40, 10.6, BAK); R = [box(705.4, 611.6, 730.8, 709), box(735.2, 611.6, 760.6, 709), box(765.2, 611.6, 790.8, 709)]; m.gat += [box(703, 608, 793, 715.4), box(699, 709, 797, 715.4)]
    for i in range(14):
        a, b = 611.6+7.1*i, 611.6+7.1*(i+1)-.6; w = 7 if i % 2 else 3.6
        for x0, x1 in ((703-w, 703), (793, 793+w)): q = box(x0, a, x1, min(b, 708.6)); m.gat.append(box(x0, a-.3, x1, min(b+.3, 709))); g.vlak(q, .8, 13)
    for cx in (718.6, 748, 777.4):
        rr = 24.6; h = math.degrees(math.asin(13.4/rr)); yy = 604.6+rr; W = Polygon([*cirkelboog(cx, yy, rr+4.6, 90+h, 90-h, stap=4), *cirkelboog(cx, yy, rr, 90-h, 90+h, stap=4)]); m.gat.append(Polygon([*cirkelboog(cx, yy, rr+4.6, 90+h, 90-h, stap=4), (cx+13, 608.2), (cx-13, 608.2)])); g.boogstenen(cx, yy, rr, rr+4.6, 11, .8, 90+h, 90-h, .7, GEEL, 12); g.vlak(W.buffer(-.3), -.4, 11, MORTEL); g.vlak(Polygon([*cirkelboog(cx, yy, rr, 90+h, 90-h, stap=4), (cx+12.6, 608.4), (cx-12.6, 608.4)]), -1, 11, BAK)
    m.klaar(14); g.vlak((703, 608, 793, 709.4), -1, 12, HOUT, R); [g.vlak((q.bounds[0]-1, 641.6, q.bounds[2]+1, 648.4), 0, 11, HOUT) for q in R]; g.kroon(696, 799.6, 648.4, 'r2+.8 r2.4+.8 r2-.8', 0, links=0, rechts=0, diep=1, mat=HOUT); [ruit(g, q, -6, 1.4) for q in R]; g.kroon(703, 793, 612, 'r1.4+.8 r2.6+.8', 0, links=0, rechts=0, diep=1, mat=HOUT); [g.vlak((x-.8, 612, x+.8, 709), .4, 1, HOUT) for x in (733, 763)]; g.kroon(699, 797, 715, 'r4.4+2 p1.4-1.6', .6, links=2, rechts=2, diep=13)
    # 17: drielicht met colonnetten, een lijst als kruisdorpel en een boog van tien stenen.
    m = Muur(g, (829.4, 560, 934.8, 724), 48, 10.6, BAK); c = 882.2; L = [(844, 866.6), (871, 893.2), (897.8, 919.8)]; O = [box(a, 596.6, b, 701.4).union(box(a+4, 593.8, b-4, 598)).union(box(a, 700, b, 705)) for a, b in L]
    V = unary_union([box(829.4, 588, 934.8, 596.8), box(839, 596, 925, 706), box(829.4, 700.6, 934.8, 709.4), box(833, 630.6, 931.4, 640.4), *[box(833, a, 931.4, b) for a, b in ((596, 605), (623, 632), (640, 649), (667, 675.4), (693, 701))]]); m.gat.append(V); rr, hh = 77, 32.6; yy = 577+rr
    ab = Polygon([*cirkelboog(c, yy, rr+10, 90+hh, 90-hh, stap=3), *cirkelboog(c, yy, rr, 90-hh, 90+hh, stap=3)]); m.gat.append(ab); g.boogstenen(c, yy, rr, rr+10, 10, 1, 90+hh, 90-hh, .8, N, 13); g.vlak(ab.buffer(-.3), 0, 12, MORTEL); m.klaar(14); g.vlak(V, .6, 13, N, [box(839.6, 598, 924.4, 700.8), *O])
    M = (841.8, 868.8, 895.5, 922.2); g.vlak(box(839.6, 598, 924.4, 700.8), -4, 12, N, O); [ruit(g, q, -8, 1.4) for q in O]
    for x in M:
        for a, b in ((599, 630.6), (640.4, 700.6)): g.draai(x, b, 2.4, f'r1.4 t1.4+.5 h1.4-.6 r{b-a-10.8} t1+.6 k2.6+1 r1.6+.6 r1.4-.4', -1.4)
    g.kroon(835, 930.4, 640.4, 'r1.6+1 h2+1.4 r2+1 r1+.6 k1.6+1 r1.4-1.4', .6, links=2, rechts=2, diep=5); g.vlak((844, 632, 920, 640), 0, 10); g.kroon(829.4, 934.8, 714.6, 'r1.6+1 r2+1 r1.6-.6', .6, links=0, rechts=0, diep=13)


def gevleugeld(g, x, y0, y1, uit, kant=1):
    """Een gevleugeld dier dat rechtop zit: kop, borst, poten en twee opgeslagen vleugels."""
    h = y1-y0; Y = lambda t: y0+h*t
    def maak():
        bol(g, x, Y(.55), h*.17, h*.2, h*.24, 0, h*.17, uit); bol(g, x-kant*h*.14, Y(.8), h*.22, h*.15, h*.17, 0, h*.15, uit); bol(g, x+kant*h*.03, Y(.3), h*.08, h*.12, h*.14, 0, h*.1, uit)
        bol(g, x+kant*h*.06, Y(.13), h*.1, h*.1, h*.1, 0, h*.11, uit+.4); bloemblad(g, x+kant*h*.12, Y(.14), h*.12, h*.07, kant*100, None, uit+.4, .8); [bloemblad(g, x+kant*h*.06-i*h*.05, Y(.08), h*.12, h*.06, -kant*(20+30*i), None, uit+.3, .6) for i in range(3)]
        for u, a in ((.1, 0), (-.06, .4)): steel(g, [(x+kant*h*(u+.04), Y(.68)), (x+kant*h*(u+.1), Y(.84)), (x+kant*h*(u+.06), Y(.98))], h*.05, h*.04, uit+a, 1.2); bol(g, x+kant*h*(u+.1), Y(.98), h*.07, h*.03, hoog=h*.05, uit=uit+a)
        krul(g, x-kant*h*.42, Y(.74), h*.12, -kant, 270, 1.3, .3, aan=[(x-kant*h*.24, Y(.94))], uit=uit)
    g.samen(maak); vleugel(g, x-kant*h*.1, Y(.46), h*.62, h*.5, -kant, uit, 34, rijen=2); vleugel(g, x+kant*h*.12, Y(.44), h*.42, h*.42, kant, uit, 52, rijen=2)


def fig_18_19(g):
    # 18: kruisvenster met pilasters vol ornament, in een muur van bergsteen.
    c = 164.4; O = box(113, 940, 216, 1100); W = [(869, 889, 89), (889, 940, 82.4), (940, 957, 80.4), (957, 1008, 84.4), (1008, 1039, 80), (1039, 1076, 82), (1076, 1099, 80), (1099, 1115, 84.4)]
    for a, b, h in W: g.vlak(box(c-h, a+.3, c+h, b-.3), 0, 16, N, [O])
    g.vlak(box(c-79, 870, c+79, 1114), -.8, 15, MORTEL, [O]); g.omlijst((113, 940, 216, 1099.6), 'r1.4+1 h1.4+1 r1.2+.6 k1.6+1.4 r1+.6 r2.2-1 r1+.8', 0)
    # stijl en dorpel, met een rug in het midden
    for q in (box(160, 938, 169.2, 1100), box(112, 996, 217, 1005.4)): g.vlak(q, -2, 14)
    for q, d in ((box(161.8, 940, 167.4, 1097), 0), (box(113, 998, 216, 1003.4), -.4)): g.vlak(q, d, 3)
    g.vlak((163.6, 940, 165.6, 1097), 1.2, 1); g.vlak((113, 1000, 216, 1001.6), .8, 1); g.vlak((159.6, 1094.6, 169.6, 1100), .6, 14)
    for x0, x1 in ((113, 160), (169.2, 216)):
        for y0, y1 in ((940, 996), (1005.4, 1100)): ruit(g, (x0, y0, x1, y1), -7, 1.6)
    for s in (1, -1):
        a, b = sorted((c+s*61.6, c+s*73.6)); m = (a+b)/2; strookstijl(g, a, b, 957, 1082, (a+1.8, 959, b-1.8, 1079.6), 3, 1.2, 1); rand_(g, (a+1.8, 959, b-1.8, 1079.6), 'r.7+.7', 1.8, 1); kandelaber(g, m, 962, 1078, 7.4, 1.9)
        bladkap(g, a, b, 957, 940, 3); kap_(g, a, b, 940.4, 'r1.6+1 h2-1.6 r1 h1.8+1.6 r1.4+.6', 3, 1); kap_(g, a, b, 1099.6, 'r4+3 h1.6-1.4 t2.4+1 h2-1 r1+.4 t2+.4 r1.4-.6', 3, 1)
        strookstijl(g, a, b, 889, 918.6, (a+1.6, 890.6, b-1.6, 917), 3, 1.2, 1); kandelaber(g, m, 892, 916.4, 8, 1.9)
        q = sorted((c+s*51, c+s*61.8)); g.vlak((q[0], 1086, q[1], 1099.8), 5.4, 1); g.vlak((q[0], 1083, q[1], 1086.2), 4, 1)
    kap_(g, 90.8, 238, 933.4, 'r1+.6 r2+1.4 r1-1.2 r3 r1+.6 r3.2 r.8+.6 k1.6+1.4 r1.4+.8', 3, 1); g.vlak((102.8, 889, 226, 919), 2, 1)
    beide(g, c, lambda: rankwerk(g, c+6, 225, 891, 917, 3, 2)); palmet(g, c, 916, 13, 23, 7, 2); kap_(g, 90.8, 238, 889, 'r1.4+1 r1.4+.6 k2.4+2 r1.4+1.4 o3.4+3 r3+1.4 r1+.8 o4.2+3.2 r1.8+1', 3, 14); beide(g, c, lambda: [bol(g, c+1.8+3.6*i, 877.4, 1.1, 1.1, hoog=1.2, uit=11.4) for i in range(23)])
    g.kroon(82, 247, 1115, 'r3.6+1.2 r.8-1 r5.4 r.8+.8 h2+1.8 r1.6+1 r1.4-1', 2, links=0, rechts=0, diep=16)
    for i in range(18):
        x = c-76.5+9*i; abs(x-c) > 7 and rand_(g, (x-3.2, 1105.6, x+3.2, 1110.8), 'r.7+.8', 2.2, 1)
    g.knop(c, 1108, 5.4, 'k1.4+1.6 r.8-.6', 2.2); bloem(g, c, 1108, 3.8, 8, 3.2)
    # 19: tweelicht met kandelaberzuilen; links met alle versiering, rechts alleen de lijnen.
    c = 348.4; A = (332.2, 364.6); r = 14; y = 991; O = unary_union([poort(a-r, a+r, 1107.4, y) for a in A]); g.vlak((292.4, 934, 404.2, 1107.4), 0, 14, N, [O]); [ruit(g, poort(a-r, a+r, 1107.4, y), -8, 1.4) for a in A]
    g.lijst([(306, 1107.4), (306, 963.6), (390.8, 963.6), (390.8, 1107.4)], 'r1.6+1.6 k1.4+1.2 r1-.8 r8.4 r1+1 r1.6+.8', 0); g.lijst([(310, 1107.4), (310, 967.6), (386.8, 967.6), (386.8, 1107.4)], 'r1+.8 r1.6+.6 r1.4+.6', 0)
    for a in A: g.boog(a, y, r, 'r1.2+.8 r1.6+.5 k1.2+.8', 0); wigsteen(g, (a-2.6, a+2.6), (a-1.8, a+1.8), [(3.4, 970), (3, 977.2)], 1)
    for x in (314.8, 348.4, 382):
        g.vlak((x-4.6, 989, x+4.6, 991.6), 5.4, 1); q = [(0, 1107.4), (9, 1107.4), (9, 1105.6), (6.6, 1103), (5.4, 1099), (5.6, 1096), (7.6, 1095), (7.6, 1093.4), (4.6, 1092), (4.4, 1086), (5.4, 1079.6), (6, 1078), (6, 1077), (4.4, 1075.6), (5, 1070), (6.6, 1068), (6.8, 1064), (6, 1061.6), (4.4, 1060.6), (5, 1052), (5.8, 1050), (5.8, 1049), (4.2, 1047.6), (3.4, 1040), (3.6, 1033), (4.8, 1031.6), (4.8, 1030), (3.4, 1028.6), (3.1, 1016), (3, 1006), (3.9, 1005), (3.9, 1004), (3, 1003), (2.9, 997), (4, 995.6), (4.8, 992.4), (4.8, 991.4), (0, 991.4)]
        g.zet(N, 6, round(x, 1), -1.6, [round(v, 1) for a, z in q for v in (a, g.H-z)])
        if x < 350: [bloemblad(g, x+d, yy, l, 2.4, k, 1.4, u, .7) for yy, l, u in ((1090.6, 9, 6), (1060, 8, 6), (1047, 9, 5.4)) for d, k in ((-2.6, -8), (0, 0), (2.6, 8))]
    kandelaber(g, 299.4, 968, 1104, 6.6, .4); kandelaber(g, 311.6, 972, 988, 3, .4)
    rankwerk(g, 307, 341, 953.4, 962.4, 4, .4); [kring(g, x, 957.8, 2.2, 'k1.2+1.4', 0) for x in (324, 349)]; kap_(g, 294, 402.4, 951, 'r1+.8 r1.4+.6', 2, 1)
    rankwerk(g, 296, 343, 937, 949.4, 4, .2); g.knop(c+.6, 942.6, 7, 'r1+1.4 k1.6+1 r1-1.4 k3+1.4', 0); kap_(g, 294.4, 402, 935.4, 'r1.4+1 r1.4+1 k2.6+2.4 r1+1 r2+.6 r1+.6 o4+3 r2+1', 0, 16)
    [bol(g, 294+3*i, 930.4, 1, 1.2, hoog=1.2, uit=5) for i in range(18)]; [bloemblad(g, 293+4*i, 919.8+3.6, 3.4, 3, 180, 1.2, 8.4, .4) for i in range(14)]; g.kroon(284, 412, 1114.4, 'r1.8 r1-1 r2 r.8+2 r1.4+.6', 1, links=0, rechts=0, diep=16); g.vlak((268.6, 1107.4, 423.6, 1110), 2.6, 16)
    # de kroon: een plint, een vlakke boog met palmet, vazen op de hoeken en dieren.
    g.vlak((286, 914.6, 412, 920.2), 3, 14); R = 45.6; m = 891+R; b = [(x, yy) for x, yy in cirkelboog(c, m, R, 142, 38, stap=4)]; g.vlak(Polygon([*b, (c+40, 915), (c-40, 915)]), 0, 8); g.lijst(b, 'r1+.8 r2+.8 r1+.6', 1, 0, N, 3)
    [steel(g, [(x, 914), *cirkelboog(x+2, 907, 2, 180, 0, stap=30), (x+4, 914)], .7, .7, .2) for x in (322, 330.4, 354, 362, 370)]; palmet(g, c, 894, 17, 15, 7, 2.4); anth = lambda: loofblad(g, [(c+27, 906), (c+36, 912), (c+44, 910), (c+50, 903)], 6, 5, 2, 0); beide(g, c, anth)
    for x in (290.6, 405.4): g.draai(x, 914.8, 5, 'r1.4 h2-1.6 r6+.2 h2.4+1.8 r1.4+.6', 0); [bloemblad(g, x+d, 912.8, 6.4, 2.6, d*3, 1.4, 4, .7) for d in (-2.6, 0, 2.6)]
    gevleugeld(g, 297, 879.6, 903, 2, 1); gevleugeld(g, 327.6, 873, 895.6, 2.6, 1)


def fig_20(g):
    # 20: tweelicht met drie hermen onder een fronton, op consoles.
    c = 526.8; P = (458.8, 526.8, 594.8); O = [box(a+10, 931, b-10, 1047) for a, b in zip(P, P[1:])]; g.vlak((448.8, 920, 604.8, 1057.6), 0, 14, N, O); [ruit(g, q, -8, 1.8) for q in O]
    kap_(g, 448.8, 604.8, 932.4, 'r3+.8 r1+.6 r3+.6 r1+.8 k2.4+1.8 r1.6+.8', 1, 14); g.vlak((448.8, 908, 604.8, 921.4), 1, 14); [diamant(g, x-3, x+3, 911, 919, 1, 2.6) for x in P]
    beide(g, c, lambda: rankwerk(g, c+5, P[2]-5, 910.6, 919.6, 5, 1)); kap_(g, 448.8, 604.8, 909.4, 'r1+.8 k1.6+2 r1+3 r3+.8 r1+.6 o3+3.4 r1+1.2', 1, 18)
    g.geveltop(440, 613.6, 901, 873.6, 'r1.4+.8 h2.4+1.6 r1+2 r3.4+.8 r1+.6', 'k2+1.6 r1.6+.8', 3, 1, diep=10); masker_(g, c, 886, 15, 4, .3, vrouw=1); bol(g, c, 899, 6.4, 4, 3, 0, 4, 4)
    for s in (1, -1): krul(g, c+s*14, 893.6, 4, -s, 180 if s > 0 else 0, 1.5, .28, aan=[(c+s*6, 898.6)], uit=2); loofblad(g, [(c+s*15, 897.2), (c+s*24, 896.6)], 3, 2.6, 2)
    for x in P:
        # het kapiteel, de hals, het blok, de taps toelopende schacht en de voet
        g.vlak((x-10, 931.6, x+10, 1046.4), 0, 1); kap_(g, x-5, x+5, 949.4, 't2+1 r4 h4+1 r1+1 k3+2 r1+.6 r2+.8', 3, 1); [bloemblad(g, x+d, 946.6, 6, 3, d*4, 1.6, 3, .6) for d in (-3, 0, 3)]; [krul(g, x+s*6, 938.4, 2.2, s, 90, 1.3, .36, uit=5) for s in (1, -1)]
        g.kroon(x-4, x+4, 957.8, [(0, 5), (1, 4), (2.4, 2.4), (4.6, .8), (8.6, 0)], 2, links=2, rechts=2, diep=1); g.vlak((x-8.6, 957.6, x+8.6, 974.6), 6, 1); rand_(g, (x-6.8, 959.4, x+6.8, 972.8), 'r1.2+1 r1-.6 r1+.4', 6, 1); bol(g, x, 971.4, 3.6, 3.4, 1, 0, 2, 6)
        wigsteen(g, (x-6.6, x+6.6), (x-4.4, x+4.4), [(4.6, 974), (3.4, 1036.8)], 1); g.vlak(Polygon([(x-7.6, 974.4), (x+7.6, 974.4), (x+7, 978), (x+4.6, 980), (x+2.2, 982.6), (x-2.2, 982.6), (x-4.6, 980), (x-7, 978)]), 5.8, 1); [g.knop(x+s*3.4, 977, 1.1, 'k.8+1', 5.8) for s in (1, -1)]; bloem(g, x, 980, 1.8, 6, 5.8)
        klokjes(g, x, 984, 1034, 8, 4, 10, 4.4, 3.4); kap_(g, x-4.4, x+4.4, 1041.4, 't1.6+1.6 r1+.4 t1.6+1.4', 3.4, 1); kap_(g, x-4.4, x+4.4, 1046.4, 'r1.6+4 k3-3.4', 3, 1)
    kap_(g, 448.8, 604.8, 1058, 'r1.4+.6 r1.4+.6 k4.4+3 r1+1.4 t2.6+1 r1+.4', 1, 16)
    n = 34; g.samen(lambda: [bloemblad(g, 450.4+(603.2-450.4)*(i+.5)/n, 1050.6, 4.6, 3, 180, 1.4, 4, .4) for i in range(n)])
    for x in P:
        kap_(g, x-7.6, x+7.6, 1066.6, 'r1.6+.8 r1+.6 r1.6+.8 k2.4+2.4 r1.6+.8', 6, 14); V = Polygon([(x-7.6, 1066), (x+7.6, 1066), (x+6.8, 1080), (x+5, 1087), (x+2, 1091), (x-2, 1091), (x-5, 1087), (x-6.8, 1080)]); g.vlak(V, 0, 14)
        wigsteen(g, (x-7.4, x+7.4), (x-6, x+6), [(8, 1065.6), (7.6, 1070), (5.4, 1076), (3.4, 1082), (3.6, 1086), (2, 1088.4)], 1); acanthus(g, x, 1068, 1088, 13, 6, 5, omlaag=1)
        for s in (1, -1): loofblad(g, [(x+s*6, 1073.6), (x+s*9, 1068.4), (x+s*13.4, 1069.6)], 4, 4.4, 2); loofblad(g, [(x+s*5, 1086), (x+s*8, 1082.6), (x+s*12.4, 1084)], 4, 4, 1.4)
        bol(g, x, 1088.6, 3, 3, hoog=2.6, uit=2)


def fig_21_22(g):
    # 21: dubbel raam met een gebroken hoofdgestel, een gebeeldhouwd veld en een rond fronton.
    c = 708; O = box(659, 963, 757, 1100); ys = [941, 952, 975, 997.4, 1019.6, 1041.4, 1062, 1086, 1100.4]; [lagen_naast(g, a, b, ys) for a, b in ((614, 641), (775, 797))]; g.vlak((640.6, 940, 775.4, 1100.4), 0, 14, N, [O]); g.vlak((643, 921, 773, 941), 0, 14); g.omlijst((659, 963, 757, 1100), 'r1.6+1 r3.6+.6 k2+1.4 r1.4-1', 0)
    g.vlak((656.6, 963, 759.4, 1100), -4, 13, HOUT, [box(661, 967, 700.4, 1092.4), box(715.6, 967, 755, 1092.4)]); g.vlak((702.4, 963, 713.4, 1100), -2, 1, HOUT); g.kroon(702.4, 713.4, 967, 'r1+1 r2', -2, links=0, rechts=0, diep=8, mat=HOUT)
    for a, b in ((661, 700.4), (715.6, 755)): ruit(g, (a, 967, b, 1092.4), -7); rand_(g, (a, 967, b, 1092.4), 'k1.4+1.2', -5.2, 0, HOUT); g.vlak((a, 1005.6, b, 1007.4), -5.6, 9, HOUT)
    for s in (1, -1):
        a, b = sorted((c+s*51.6, c+s*65)); g.vlak((a, 951, b, 1100.4), 2, 1); m = c+s*61; g.vlak((m-2.8, 953, m+2.8, 1100), 3, 1); g.samen(lambda: [(bloemblad(g, m-1.2, y0+1, 7, 2.4, -20, 1.2, 3, .6), bloemblad(g, m+1.2, y0+1, 7, 2.4, 20, 1.2, 3, .6)) for y0 in range(964, 1100, 6)]); g.vlak(box(min(c+s*65, c+s*67.6), 951.6, max(c+s*65, c+s*67.6), 1100.4), 1, 1)
        x = c+s*67; stut(g, *sorted((x-1.6, x+1.6)), [(4, 940), (4, 951.4), (3, 953), (4, 955.6), (2, 957.6), (1, 958)]); bol(g, x, 956.6, 1.8, 2, hoog=3, uit=2)
        # de stukken van het hoofdgestel
        q = sorted((c+s*33.6, c+s*69)); g.vlak((q[0], 939.6, q[1], 951.6), 4, 1); q = sorted((c+s*31, c+s*63)); rand_(g, (*[sorted((c+s*36, c+s*62))[0], 941.6], sorted((c+s*36, c+s*62))[1], 950.4), 'r.8+.8', 4, 1); bloem(g, c+s*49, 946, 4.4, 8, 4); [krul(g, c+s*49+d*8, 946, 3, d, 180 if d > 0 else 0, 1.3, .3, uit=4) for d in (1, -1)]
        e = sorted((c+s*27.6, c+s*69)); kap_(g, *e, 940.4, 'r1.4+1 r3.4+.6 r1+2 r1+1.6 r5+.8 r1+.6 k2.4+1.8 r1.6+.8', 4, 14, links=2, rechts=2); w = sorted((c+s*28, c+s*70)); g.tanden(w[0]-.4, w[1]+.4, 935, 938.6, 14, 5, 2)
    kap_(g, 656, 760, 957.8, 'r1.4+1.4 k3.4+1.4 r1.4+.8', 1.4, 1); parels(g, [(657, 954.6), (759, 954.6)], 4.6, 1.2, 3)
    # de ronde kap
    m, R = 974.8, 86.6; h = lambda r, yy: math.degrees(math.asin((m-yy)/r)); boogje = lambda r, yy=923.4: cirkelboog(c, m, r, 180-h(r, yy), h(r, yy), stap=3); g.vlak(Polygon(boogje(R+3)), 1, 14); g.lijst(boogje(R), 'r1+1 r1.6+.6 o2.4+2 r1.2+.8', 8, 3, N, 9); g.vlak(Polygon([*boogje(R+.4), *boogje(79.6)[::-1]]), 8, 1); g.vlak(Polygon([*boogje(79.8), *boogje(76.4)[::-1]]), 5, 1)
    k = [Polygon([*cirkelboog(c, m, 86.8, 118, 62, stap=3), *cirkelboog(c, m, 74.6, 62, 118, stap=3)])]; g.vlak(k[0], 10, 1); n = 22; g.samen(lambda: [g.vlak(wig(c, m, 75.2, 78.6, -27+54*(i+.5)/n, .9, 1), 12, -8) for i in range(n)])
    g.vlak((672, 903, 744, 950.6), 5, 13); rand_(g, (677, 902.4, 739, 949.4), 'r1.4+1.2 r1-.6', 5, 0); masker_(g, c, 919, 17, 5.4, .8); [slinger(g, c+s*8, 910, c+s*28, 908, 9, 5, 5.6, linten=0) for s in (1, -1)]
    def loof():
        krul(g, c+13, 936, 7, 1, 90, 1.5, .26, aan=[(c+2, 944), (c+5, 933)], uit=5.4); krul(g, c+25, 928, 4.6, -1, 270, 1.3, .3, aan=[(c+14, 943)], uit=5.4); krul(g, c+24, 943, 4, 1, 90, 1.2, .3, uit=5.4); loofblad(g, [(c+3, 947), (c+12, 946), (c+19, 941)], 5, 5, 5.4); loofblad(g, [(c+18, 929), (c+22, 921), (c+28, 918)], 4, 5, 5.4); bloem(g, c+13, 936, 3, 6, 6)
    beide(g, c, loof); [bloemblad(g, c+3.6*i, 904, 8-abs(i), 4, 9*i, 2.4, 6, .7) for i in range(-4, 5)]; g.kroon(614, 797, 1109, 'r2.4+1 r2+.8 r1-1 r1.4 r1.8+1.4', 1, links=0, rechts=0, diep=16)
    # 22: kruisvenster met oren aan de omlijsting en een pijler vol lofwerk.
    c = 890.8; buiten = unary_union([box(814.2, 903.6, 967.4, 924.6), box(818.4, 903, 963.2, 1087), box(814.2, 1065, 967.4, 1087)]); OO = [box(831.6, 917, 950, 978.6), box(831.6, 989, 950, 1086.6)]; g.vlak(buiten, 1.6, 14, N, OO)
    for s in (1, -1):
        X = lambda x: c+s*(x-c); [lagen_naast(g, *sorted((X(963), X(975.6))), z, 0, 14, None) for z in ([890, 918, 960],)]; g.vlak(box(min(X(970.6), X(975.6)), 960.4, max(X(970.6), X(975.6)), 1002.6), 0, 14); g.vlak(box(min(X(963), X(969.8)), 960.4, max(X(963), X(969.8)), 1002.6), 0, 14); g.vlak(box(min(X(963), X(975.6)), 1003.4, max(X(963), X(975.6)), 1044), 0, 14); g.vlak(box(min(X(963), X(969.8)), 1044.8, max(X(963), X(969.8)), 1086.6), 0, 14); g.vlak(box(min(X(970.6), X(975.6)), 1044.8, max(X(970.6), X(975.6)), 1086.6), 0, 14)
        g.vlak(box(min(X(963), X(975)), 919, max(X(963), X(975)), 1086), -.8, 13, MORTEL)
    p = [(967.4, 1081.6), (967.4, 1065), (963.2, 1065), (963.2, 924.6), (967.4, 924.6), (967.4, 903.6), (814.2, 903.6), (814.2, 924.6), (818.4, 924.6), (818.4, 1065), (814.2, 1065), (814.2, 1081.6)]; g.lijst([(950.4, 1081.6), *p, (831.2, 1081.6)], 'r1.4+1.6 r1-.5 h1.6-.6', 1.6, 0, N, 3)
    [rand_(g, q, 'r1.6+1', 1.6, 0) for q in OO[:1]]; g.lijst([(831.6, 1069), (831.6, 989), (950, 989), (950, 1069)], 'r1.6+1', 1.6); P = box(883.4, 916, 898.2, 1087); g.vlak(P, -.4, 14); [g.vlak((a, 978, b, 990), 1.6, 1) for a, b in ((883, 898.6),)]
    for a, b in ((831.6, 883.4), (898.2, 950)): ruit(g, (a, 917, b, 978.6), -8, 2); ruit(g, (a, 989, b, 1086.6), -8, 2)
    kap_(g, 885.4, 896.2, 927, 'r3 r1+.8 k2+1.4 r1.6+.6', 1, 1); wigsteen(g, (c-3.8, c+3.8), (c-5.4, c+5.4), [(1.6, 927), (2.4, 977)], 1); g.vlak(Polygon([(c-2.4, 929), (c+2.4, 929), (c+3.4, 950), (c-3.4, 950)]), 2.8, 1); acanthus(g, c, 952, 971, 10, 2.4, 4); [bol(g, c+d*2.7, 973.6, 1.3, 1.6, hoog=1.6, uit=2.4) for d in (-1.4, 0, 1.4)]
    kap_(g, 885.6, 896, 1001, 't1.4+.8 h3+1 r1+.6 k2.4+1 r1.6+.6', 1, 1); wigsteen(g, (c-5.6, c+5.6), (c-3.8, c+3.8), [(3, 1000.6), (2, 1076)], 1); acanthus(g, c, 1003, 1034, 12.6, 3, 6, omlaag=1); g.vlak(Polygon([(c-3.2, 1037), (c+3.2, 1037), (c+2.4, 1073.6), (c-2.4, 1073.6)]), 3.2, 1); kap_(g, c-4.2, c+4.2, 1086.6, 'r4+2 r1.4-.8 r2+.4 r1.4-.8 r1.4+.4', 1.6, 1)
    g.vlak((818.4, 889, 963.2, 905), 1, 14); kap_(g, 818.4, 963.2, 891, 'r1.4+1 h2.4+3 r1+4 r4.4+.8 r1+.8 k2.4+2.4 r1.4+.8', 1, 18); kap_(g, 818.4, 963.2, 1112.6, 'r1.4+6 h2.4-2 r1-.6 r1.6-.8 r8 r1+.8 k3+3 r3+1.4 r1-.6', 1.6, 18, links=2, rechts=2)


def halve_kap(g, c, p, q, buitenste, r, s_, binnenste, uit, uit1):
    """Een helft van een gebroken fronton en zijn spiegelbeeld: p-q is de onderkant van de buitenste lijst, r-s die van de binnenste."""
    for v, l, u in ((r, s_, 0), (p, q, 1)):
        m, w = (buitenste, uit) if u else (binnenste, uit1); g.lijst([v, l], m, w, 2, N, 8); g.lijst([(2*c-l[0], l[1]), (2*c-v[0], v[1])], m, w, 2, N, 8)


def fig_23(g):
    # 23: tweelicht met een taps toelopende stijl, oren aan de architraaf, een holle fries en een borstbeeld in het open fronton.
    c = 188.8; m = Muur(g, (77, 1136, 301.6, 1415), 50, 20, BAK); O = box(109, 1257, 268.6, 1415); S_ = lambda p: [(2*c-x, y) for x, y in p[::-1]]
    rug = Polygon([(83, 1209), (166, 1173.6), (177.6, 1173.6), (200, 1173.6), (211.6, 1173.6), (294.6, 1209)]); tong = Polygon([(162, 1150), (159.6, 1183), (152, 1194), *cirkelboog(158.6, 1196.6, 7.6, 170, 330, stap=16), (170.6, 1192), (174.6, 1182), (177, 1172), (177, 1150)]); veld = rug.difference(tong).difference(Polygon(S_(list(tong.exterior.coords)[:-1])))
    dorp = [(92, 1397), (92, 1270), (87.4, 1270), (87.4, 1236), (123, 1236), (123, 1241.4)]; pad_o = [*dorp, *S_(dorp)]; K = Polygon([*pad_o, (2*c-92, 1415), (92, 1415)]); m.gat += [K, veld, box(94, 1208, 283.6, 1242)]; m.klaar(14)
    g.vlak(K, 1.4, 13, N, [O]); g.lijst(pad_o[::-1], 'r2.2+2.8 r.8-.6 h2.4-1.2 r2.2-.4 r1.6+.8 r1-.6', 1.4, 0, N, 3); [g.vlak(q, 5, 13) for q in ((91.6, 1396.6, 109.4, 1415), (268.2, 1396.6, 286, 1415))]
    g.vlak((94, 1208, 283.6, 1242), 1, 13); g.kroon(96.6, 281, 1236.4, [(0, 9), (1.4, 9), *[(1.4+a, 9+b) for a, b in leden('h13-9')[1:]]], 1, links=2, rechts=2, diep=13); kap_(g, 96.6, 281, 1222.6, 'r1.4+1 h2+1.6 r1+1 k2+1.4 r1+6 r5.4+.8 r1.6+1', 1, 16)
    g.vlak(veld, 3, 13); halve_kap(g, c, (81, 1207.4), (166, 1170.8), 'r1.4+.8 o7.4+4 r1+.8 r1.6+.8', (108, 1207), (157, 1185.6), 'r1.4+.6 r1+.6 r3.6+1 r1+.8 r1.8+.8 r1+.4', 7, 3)
    # het borstbeeld op een voet
    g.vlak((177.8, 1171.6, 200, 1208.4), 4.6, 13); kop(g, c, 1156, 21, 6, 'golf'); bol(g, c, 1171, 4, 6, 5, 0, 5, 5); [bol(g, c+s*5.4, 1175.6, 6.6, 3.6, 4.4, s*12, 4.6, 4.6) for s in (1, -1)]; bol(g, c, 1178, 6, 5, 6, 0, 5, 4.8); touw(g, [(c-5, 1171), (c-2.6, 1175.6), (c, 1177), (c+2.6, 1175.6), (c+5, 1171)], .8, 1.8, 9.4)
    for s in (1, -1): krul(g, c+s*5.4, 1189, 3.6, -s, 270, 1.4, .3, aan=[(c+s*9.4, 1176), (c+s*10, 1182), (c+s*8.4, 1187)], uit=4.8); krul(g, c+s*3.4, 1183, 2.4, s, 90, 1.2, .3, uit=4.8)
    g.vlak((c-9, 1193.6, c+9, 1203.6), 7, 1); rand_(g, (c-6.6, 1195.4, c+6.6, 1201.8), 'r1+.8', 7, 1); kap_(g, c-9, c+9, 1194, 'r1.4+1', 7, 1)
    # het blokje in de fries, de lijst om de stijl en de herm zelf
    kap_(g, c-10.4, c+10.4, 1222.4, 'r2+.6 h2.4+1.6 r1.6+.6', 8, 1); g.vlak((c-8.6, 1222, c+8.6, 1241.4), 13, 1); rand_(g, (c-7, 1223.6, c+7, 1240), 'r1+.8', 13, 1); acanthus(g, c, 1225, 1239, 10, 13, 3); [krul(g, c+s*4.2, 1229, 2, s, 90, 1.2, .36, uit=13) for s in (1, -1)]
    g.vlak((177.8, 1246, 200, 1415), 1, 13); kap_(g, c-10.6, c+10.6, 1257, 'r9+.8 k3+1.6 r3+1', 4, 1)
    kap_(g, c-5, c+5, 1275.4, 'r1+.4 t2.4+1 r4.6-.2 k3+3 r1+.8 r2+1.4 r1.4+1 r1.4+.6', 3, 1); kap_(g, c-8.6, c+8.6, 1284, 'r1+.6 k3+2 r2+.6 r1.6-1 h1.6-1', 4, 1); g.vlak((c-8.6, 1283, c+8.6, 1304), 4, 1); rand_(g, (c-7.4, 1284.6, c+7.4, 1302.6), 'r1.2+1 r1.4-.6 r1-.4', 4, 1); diamant(g, c-4.4, c+4.4, 1287.6, 1299.6, 4, 3.2)
    kap_(g, c-8.6, c+8.6, 1306, 'r2-.0', 4.6, 1); wigsteen(g, (c-7.4, c+7.4), (c-4.4, c+4.4), [(4.6, 1305.6), (3.4, 1388)], 1); rand_(g, Polygon([(c-5.8, 1310), (c+5.8, 1310), (c+3, 1385), (c-3, 1385)]), 'r1.2+1.2 r1-.6', 4, 1); kap_(g, c-4.4, c+4.4, 1395, 'r2.4+5 r1-1 h3.4-3', 2.4, 1); g.vlak((c-11.2, 1394.6, c+11.2, 1415), 4.6, 13)
    for a, b in ((109, 177.8), (200, 268.6)): ruit(g, (a, 1257, b, 1415), -8, 1.8)
    g.vlak((76.4, 1414.8, 301.6, 1420), 6, 16); g.kroon(76.4, 301.6, 1432, 'r1.6+1 r1.4+.6 r1-1 r5.6+1 r2.6+2', 2, links=0, rechts=0, diep=16)


def roeden(g, xs, ys, vorm_, uit=-6, dik=3.2, mat=HOUT):
    """Glas met staande en liggende roeden in een opening."""
    q = g.vorm(vorm_); g.vlak(q, uit-3, 13, GLAS); g.vlak(unary_union([*[box(a, 0, b, 9e3) for a, b in xs], *[box(0, a, 9e3, b) for a, b in ys]]).intersection(q), uit, 12, mat); [g.vlak(box((a+b)/2-.5, 0, (a+b)/2+.5, 9e3).intersection(q), uit+1, 1-uit, mat, klein=.3) for a, b in xs]


def fig_24_25(g):
    # 24: rondboogvenster met een profiel om een ring van stenen.
    c, y = 360, 1187; m = Muur(g, (305, 1134.6, 414, 1273), 17, 29, BAK); O = poort(c-32, c+32, 1270.4, y); m.gat.append(poort(c-42, c+42, 1273.4, y).union(poort(c-51.4, c+51.4, y+.2, y)).buffer(0)); m.klaar(14); g.boogstenen(c, y, 42, 51.4, 11, .8, 180, 0, .8, N, 13); g.vlak(poort(c-51, c+51, y+.1, y).difference(poort(c-42, c+42, 1273, y)), -.2, 12, MORTEL)
    g.boogstenen(c, y, 32, 40.4, 9, -2, 180, 0, .7, N, 13); g.vlak(poort(c-40.2, c+40.2, y+.1, y).difference(poort(c-32.2, c+32.2, 1273, y)), -2.8, 12, MORTEL)
    for s in (1, -1): a, b = sorted((c+s*32, c+s*40.4)); [g.vlak((a, y+15.4*i+.4, b, min(y+15.4*(i+1), 1273)), -2, 13) for i in range(6) if y+15.4*i < 1270]; stut(g, *sorted((c+s*36.6, c+s*42)), [(1.6, 1259), (1.6, 1262), (-2.4, 1266)], 10)
    g.boog(c, y, 40, 'r.8+.8 k2+1.8 r1+.6', -1, onder=1262); g.boog(c, y, 32, 'r1.6+.8', -2.4, onder=1270); roeden(g, [(344, 347.4), (372.6, 376)], [(1186, 1190), (1214, 1218)], O); hoepel(g, c, 1203, 6.6, 8.2, -5, 2, HOUT); [g.vlak(q, -5.4, 8, HOUT, klein=.3) for q in ((c-.6, 1190, c+.6, 1195.4), (c-.6, 1210.6, c+.6, 1214), (347, 1202.4, 352.4, 1203.6), (367.6, 1202.4, 373, 1203.6))]
    [g.vlak((x-.5, a, x+1, b), -5, 1, HOUT, klein=.3) for x in (342.8, 375.6) for a, b in ((1181, 1184), (1221, 1224), (1259, 1264))]; g.vlak((c-34, 1270, c+34, 1274.6), 1, 14); g.kroon(305, 414, 1281.6, 'r1.6+.8 r2+.8 r1-.6 r2.6+1', 0, links=0, rechts=0, diep=16)
    # 25: venster onder een strek van zeven stenen, de onderkant iets gebogen.
    c = 359.4; m = Muur(g, (306, 1300, 412.6, 1452), 16, 30, BAK); W = Polygon([(318.6, 1300), (400.4, 1300), (393.4, 1325.4), *[(c+34*(1-i/6), 1325.4-4.6*(1-(1-i/6)**2)) for i in range(1, 12)], (325.4, 1325.4)]); O = Polygon([(328, 1412), (328, 1325.4), *[(c+31.4*(i/6-1), 1325-4*(1-(i/6-1)**2)) for i in range(13)], (391, 1325.4), (391, 1412)]).buffer(0); m.gat += [W, box(325.4, 1320, 393.4, 1446)]; m.klaar(14)
    g.strek(325.4, 393.4, 1300, 1325.4, 7, .2, 1, .8, N, 13, pijl=4.6); g.vlak(W.buffer(-.3), .2, 12, MORTEL); g.vlak(Polygon([(353.4, 1300.4), (366, 1300.4), (365, 1320), (354.4, 1320)]), 2.4, 1); rand_(g, Polygon([(355, 1302.6), (364.4, 1302.6), (363.6, 1318), (355.8, 1318)]), 'r1+.8', 2.4, 1)
    g.vlak(Polygon([(325.4, 1415), (325.4, 1325.6), *[(c+34*(i/6-1), 1325.4-4.6*(1-(i/6-1)**2)) for i in range(13)], (393.4, 1325.6), (393.4, 1415)]).buffer(0), -1, 13, N, [O]); roeden(g, [(343.6, 347), (372, 375.4)], [(1356.6, 1361.4)], O); [g.vlak((x-.5, a, x+1, b), -5, 1, HOUT, klein=.3) for x in (342.4, 375.2) for a, b in ((1350, 1354), (1364, 1368), (1402, 1408))]
    g.vlak((325.4, 1424, 393.4, 1446), .4, 13); g.kroon(325.4, 393.4, 1424, 'r2+1 h2.4+2 r1.6+1 r3.4+1', .6, links=2, rechts=2, diep=13)


def fig_26(g):
    # 26: tweelicht met een herm als middenstijl, een borstwering met consoles en hangende sierstukken onder de kroonlijst.
    c = 528.2; O = [box(442, 1164.4, 518.6, 1351), box(537.8, 1164.4, 614.6, 1351)]; g.vlak((427.8, 1130, 628.6, 1412), 0, 16, N, O); g.lijst([(431.4, 1351), (431.4, 1154), (625, 1154), (625, 1351)], 'r1+1 r2.6+.4', 0); [ruit(g, q, -8, 2) for q in O]
    for q in O: g.lijst([(q.bounds[0], 1338.6), (q.bounds[0], 1164.4), (q.bounds[2], 1164.4), (q.bounds[2], 1338.6)], 'r1.4+1.4 r1.2-.6 k1.8+1.4 r.8+.6', 0)
    kap_(g, 427.8, 628.6, 1151.6, 'r1+1 r1.6+.8', 0, 1)
    for a, b in ((431.6, 515), (521.6, 534.8), (541.4, 625)): rand_(g, (a, 1132.4, b, 1147), 'r1.6+1.4 r.8-.6', 0, 1)
    kap_(g, 427.8, 628.6, 1131, 'r1.6+1 h3+4 r1.4+6.6 r5+.8 r1.4+1 k3+2.4 r1.6+1', 0, 20)
    for s in (1, -1):
        x = c+s*105.2; g.vlak((x-4.4, 1131, x+4.4, 1160), 3, 14); kap_(g, x-4.4, x+4.4, 1134.4, 'r2.4+1 r1+.6', 3, 1); [g.vlak((x+d-1, 1136, x+d+1, 1157), 4, 1) for d in (-2.6, 2.6)]; acanthus(g, x, 1156, 1174, 10, 1.6, 4, omlaag=1); g.vlak(Polygon([(x-4.4, 1159), (x+4.4, 1159), (x+4.6, 1168), (x+2, 1174), (x-2, 1174), (x-4.6, 1168)]), 1.6, 13)
        x = c+s*93.4; g.vlak((x-7, 1345.4, x+7, 1351.4), 1.6, 1)
    # de herm
    g.vlak((518.8, 1168, 537.6, 1351), .6, 1); kap_(g, c-6.6, c+6.6, 1187, 'r3 r1+.6 k4+2 r2+.6 r1+.6 r4+.6', 2, 1); [bloemblad(g, c+d, 1186, 7, 4, d*3, 2, 3.4, .5) for d in (-4, 0, 4)]; kop(g, c, 1194.4, 12.6, 4, 'golf'); bol(g, c, 1202, 2.4, 4, 3, 0, 3.4, 3); [bol(g, c+s*3.6, 1206, 4.6, 3, 4.6, s*14, 3.6, 2.6) for s in (1, -1)]; [bol(g, c+s*2.6, 1208.6, 2.2, 2.2, hoog=3, uit=4) for s in (1, -1)]
    g.vlak((c-8.6, 1211.6, c+8.6, 1221.4), 4, 1); kap_(g, c-8.6, c+8.6, 1213.4, 'r1.8+1', 4, 1); g.vlak(Polygon([(c-2.6, 1213.6), (c+2.6, 1213.6), (c+2.4, 1217.6), (c, 1221), (c-2.4, 1217.6)]), 6, 1); wigsteen(g, (c-7, c+7), (c-3.8, c+3.8), [(4.6, 1221), (3, 1315.4)], 1)
    rand_(g, Polygon([(c-5.4, 1223.6), (c+5.4, 1223.6), (c+2.8, 1313), (c-2.8, 1313)]), 'r1+1 r.8-.6', 4, 1); wigsteen(g, (c-.9, c+.9), (c-.7, c+.7), [(5.8, 1226.6), (4.4, 1306)], 1); kap_(g, c-6.4, c+6.4, 1329.6, 'r2.4+2.6 r1.4-1 t3+1 h3-1 r2+.4 r2+.6', 1.6, 1)
    g.vlak((c-9, 1329, c+9, 1345.4), 3.6, 1); rand_(g, (c-7.4, 1330.6, c+7.4, 1344), 'r1+.8', 3.6, 1); diamant(g, c-6.4, c+6.4, 1331.6, 1343, 3.6, 3); g.vlak((c-9.4, 1345, c+9.4, 1351.4), 4.6, 1)
    # dorpel en borstwering
    g.vlak((427.8, 1350.6, 628.6, 1366.6), 2, 18); kap_(g, 427.8, 628.6, 1366.6, 'r1.4+.6 k3+1.8 r1.4-1 r2.6-1 r1+1.4 k2.4+3 r1.6+1 r2.4-1.4', 2, 18)
    for x in (434.8, c, 621.8):
        wigsteen(g, (x-7.4, x+7.4), (x-6, x+6), [(6, 1366.4), (3.6, 1409)], 1); rand_(g, Polygon([(x-5.4, 1369.6), (x+5.4, 1369.6), (x+4.4, 1395.4), (x-4.4, 1395.4)]), 'r1+.8', 5, 1); g.vlak((x-1, 1371, x+1, 1394), 5.8, 1); kap_(g, x-7.4, x+7.4, 1412.6, 'r2+1.4 k2.4-.8', 4, 1); g.vlak((x-9, 1412, x+9, 1426), 6.6, 16)
    for a, b in ((444.8, 518.4), (539.2, 612.6)):
        o = [(a, 1370), (a+14.4, 1370), (a+14.4, 1374), (b-14.4, 1374), (b-14.4, 1370), (b, 1370)]; rand_(g, Polygon([*o, *[(x, 2774.6-y) for x, y in o[::-1]]]), 'r1.4+1.6 r1-.6 h1.4-.6', 0, 1)
    g.vlak((427.8, 1409, 628.6, 1426), 1.4, 16); g.kroon(410, 646, 1438.6, 'r1.8+1 r3.4+.6 r3+.8 r1.4+1 r2.6+.8', 3, links=0, rechts=0, diep=18)


def fig_27_29(g):
    # 27: twee boogjes op een zuiltje met een rond licht in de kop.
    c, y = 678, 1177; A = (664.6, 691.4); r = 12.4; O = unary_union([poort(a-r, a+r, 1277, 1194.6) for a in A]); rond_l = Point(c, 1165).buffer(11.4, quad_segs=10); kant = Polygon([*cirkelboog(c, y, 26, 180, 122, stap=5), *cirkelboog(c, 1165, 17, 155, 222, stap=10), (669, 1177)]).buffer(-.6, join_style=1).buffer(0); kant2 = Polygon([(2*c-x, yy) for x, yy in kant.exterior.coords])
    g.vlak(poort(c-39, c+39, 1277.6, y).union(box(634, 1177, 722, 1283)), 0, 14, N, [poort(c-28.6, c+28.6, 1277, y)]); g.vlak(poort(c-28.8, c+28.8, 1277.4, y), -3, 12, N, [O, rond_l, kant, kant2]); [g.vlak(q, -8, 11, GLAS) for q in (*delen(O), rond_l, kant, kant2)]
    g.boog(c, y, 28.6, 'r1.4+.8 h1.6+1 r2.4+.6 k1.6+1 r3-1 r1+1 k2.6+1.6 r1.4+.6', 0); [g.lijst([(c+s*28.6, 1277)[0:2], (c+s*28.6, y)][::(1 if s < 0 else -1)], 'r1.4+.8 r1.4+.6', 0) for s in (1, -1)]; kring(g, c, 1165, 11.4, 'r1+1 k1.8+1', -3, zak=4); [g.boog(a, 1194.6, r, 'r1+.8 r1.2-.4', -3) for a in A]
    wigsteen(g, (c-5.4, c+5.4), (c-3.4, c+3.4), [(6.4, 1134.6), (5.6, 1147.6)], 10); g.draai(c, 1277, 4.4, 'r2.4 k2.4-1.4 r1.4 t1.4+.6 r12.4-.6 t1.6+1 r1.6 t1.6+1 r2 t2+1.2 r10.4 t1.6+1 r2-.4 t1.6+1 r26.4-.4 t1.4+.8 r1.4 k3+2 r1.4+.6', -3)
    for a, b in ((633, 648.6), (707.4, 723)): g.kroon(a, b, 1191, 'r1.6+1 r3-1 r1.6+1.6 r2.4 h2+1 r1.6+.8 r1.8-1 r1+1', .4, links=0, rechts=0, diep=1)
    g.kroon(633, 722.6, 1283, 'r1.6+1 r2-.4 r2.6+1.6', 0, links=0, rechts=0, diep=15)
    # 28: venster onder een strek met een waterlijst.
    c = 678.4; m = Muur(g, (630, 1300.6, 727, 1428), 16, 29, BAK); O = box(649, 1323, 708, 1411); W = Polygon([(630.4, 1301), (726.4, 1301), (711, 1321.6), (645.8, 1321.6)]); m.gat += [W, box(645.8, 1320, 711, 1414)]; m.klaar(14); g.strek(645.8, 711, 1301, 1321.6, 7, .47, .8, .8, N, 13); g.vlak(W.buffer(-.3), 0, 12, MORTEL); g.vlak((645.8, 1321, 711, 1412), -1.4, 13, N, [O])
    g.lijst([(640, 1400), (640, 1317.6), (716.6, 1317.6), (716.6, 1400)], 'r1+2 k1.6+1.4 r1.6+.6', .6, 0, N, 4); roeden(g, [(662, 665.4), (691.4, 694.8)], [(1346, 1351)], O); [g.vlak((x-.5, a, x+1, b), -5, 1, HOUT, klein=.3) for x in (660.8, 694.6) for a, b in ((1340, 1344), (1354, 1358), (1396, 1401))]
    [stut(g, *sorted((c+s*32.6, c+s*38)), [(1, 1394), (1, 1396), (4, 1398.6), (4, 1400.6)], 1) for s in (1, -1)]; g.vlak((645, 1410.8, 712, 1414.6), 1.4, 14); g.kroon(646, 727, 1428.6, 'r1.4+.8 r1.6+.4 r1-.6', 0, links=0, rechts=0, diep=14)
    # 29: tweelicht met gegroefde zuilen, een herm en een open fronton met een pinakel.
    c = 853; Z = (754.6, 951.4); O = [box(765, 1255, 840, 1424), box(867, 1255, 941, 1424)]; ys = [1156, 1196, 1216, 1256, 1275.4, 1317, 1338, 1379, 1400, 1424.4, 1441, 1463]; X = lambda x: 2*c-x
    for s in (1, -1): a, b = sorted((c+s*107, c+s*126)); lagen_naast(g, a, b, ys)
    g.vlak((727, 1156.4, 979, 1195.6), 0, 14); g.vlak((745.6, 1195, 960.4, 1256), 0, 14); g.vlak((745.6, 1255, 960.4, 1463), 0, 14, N, O); [ruit(g, q, -8, 2) for q in O]
    kap_(g, 747, 959, 1255.6, 'r3.6+1 r1+.6 r1.4+.6 r6+.8 r1+.6 k2.4+1.8 r1.6+.8', 8, 14); g.vlak((747, 1222, 959, 1240), 8, 14); kap_(g, 747, 959, 1223.6, 'r1.6+1 h3.6+4 r1.4+4 r3.6+.8 r1.4+1.2 r1.4+.6 r1.6+1', 8, 20)
    veld = Polygon([(738, 1209.6), (812, 1181), *pad('806,1195 B806.4,1199,807,1203,810,1203 B814,1202.6,814,1198.6,820,1198.4 B828,1199,836,1198,842,1189.6'), (842, 1209.6)]).buffer(0); v2 = Polygon([(X(x), yy) for x, yy in veld.exterior.coords]); [g.vlak(q, 8, 6) for q in (veld, v2)]
    halve_kap(g, c, (733, 1208.4), (815.4, 1177.6), 'r1.4+1 o6.6+4 r1+.8 r1.8+.8', (764, 1208.2), (806.4, 1192.4), 'r1.4+.6 r1+.6 r3+1 r1+.6 k3+2 r1+.6', 14, 9)
    g.vlak((c-10.6, 1189, c+10.6, 1209), 12, 1); rand_(g, (c-6.6, 1191, c+6.6, 1207.6), 'r1.2+1 r.8-.6', 12, 1); [g.vlak((c-6, yy, c+6, yy+1.2), 12.8, 1) for yy in (1197, 1201.6)]; kap_(g, c-10.6, c+10.6, 1190, 'r1.4+1 r2.4+2 r1.4+.6', 12, 1)
    piron(g, c, 8, [(12, 1185.4), (10.6, 1184), (8, 1183), (5.6, 1180), (4.2, 1177), (4.4, 1174), (7, 1171.4), (7.4, 1170.4), (10.6, 1169.4), (10.8, 1167), (9.2, 1165.6), (8.4, 1163.6), (4.4, 1155), (2.4, 1146), (1.2, 1137), (.4, 1133)])
    for x in Z:
        u = 9; g.vlak((x-14.6, 1415.6, x+14.6, 1424.4), 16, 1); g.draai(x, 1416, 13, 't3.4+1 h2.4-2 r1.4-.6', u, 1409); g.draai(x, 1409.4, 10, 'r1.4+.4 r36-.4 r1.4+.4', u); g.draai(x, 1370.6, 10.4, 'r1.4+.6 h2.4+2.6 r2+.4 k2.4-2.4 r1.2-1', u, 1361); g.schacht(x, 1361.4, 1280, 10, 8.6, u, 16, N)
        g.vlak((x-5.4, 1374, x+5.4, 1405), u+9.4, -u); rand_(g, (x-5.4, 1374, x+5.4, 1405), 'r1+.8', u+9.4, 1); [g.knop(x, yy, 3.4, 'r.8+1 r.8-.6 k1.4+1', u+9.4) for yy in (1383, 1396)]; diamant(g, x-2.4, x+2.4, 1387, 1392, u+9.4, 1.6); [g.vlak((x-2.6, a, x+2.6, a+2.4), u+10, -u) for a in (1376.4, 1400.4)]
        g.draai(x, 1281, 8.8, 't2+1.4 r1', u); g.draai(x, 1278, 8.8, [(0, 0), (12, .6), (17, 2), (18, 2.4)], u); g.vlak((x-11.6, 1255.4, x+11.6, 1259.4), u+11.4, 1); masker_(g, x, 1267.4, 11, u+7.4, .4); [krul(g, x+s*9.4, 1262.4, 3.4, s, 90, 1.4, .3, uit=u+7.6) for s in (1, -1)]; [bloemblad(g, x+d, 1277, 8, 3.6, d*3, 2, u+7, .6) for d in (-5.6, 5.6)]
        kap_(g, x-9.4, x+9.4, 1444.6, 'r2+.6 h3+2.4 r1.6+1', 4, 14); wigsteen(g, (x-9.6, x+9.6), (x-7.4, x+7.4), [(10, 1444), (9, 1450), (5, 1457), (4.4, 1463)], 1); acanthus(g, x, 1445, 1461, 15, 7.6, 4, omlaag=1); [krul(g, x+s*8.6, 1446.4, 2.6, s, 90, 1.3, .34, uit=9) for s in (1, -1)]
    # de herm
    g.vlak((839.8, 1255, 867.4, 1424), 2, 1); g.vlak((c-12, 1255.4, c+12, 1258.4), 9, 1); [krul(g, c+s*8.6, 1261.4, 3.6, s, 90, 1.4, .3, aan=[(c+s*2, 1258.4)], uit=6) for s in (1, -1)]; kop(g, c, 1270.4, 15.6, 5, 'golf'); [bloemblad(g, c+s*7.6, 1266, 9, 4, 180-s*16, 2, 4.4, .6) for s in (1, -1)]; bol(g, c, 1280.4, 3, 5, 4, 0, 4, 4)
    bol(g, c, 1289, 11, 6.4, 7.4, 0, 5, 2.4); [bol(g, c+s*4.8, 1290.4, 3.8, 3.6, hoog=4, uit=5) for s in (1, -1)]; [bol(g, c+s*8.4, 1286.4, 4, 4.4, 5, s*10, 4.4, 2.4) for s in (1, -1)]; kap_(g, c-10.6, c+10.6, 1303.4, 'r1.4-.0 h2+1.6 r1.4+.8 r1.2+.6', 5, 1); g.vlak((c-9.4, 1302.6, c+9.4, 1313), 5, 1); rand_(g, (c-6.6, 1304.8, c+6.6, 1311.4), 'r1.2+1', 5, 1)
    kap_(g, c-10, c+10, 1318, 'r1.4 h2+1 r1.6+.8', 5, 1); n = 5
    def taps():
        wigsteen(g, (c-10, c+10), (c-6.6, c+6.6), [(4, 1317.6), (3, 1409)], 1)
        for i in range(n+1): k = 2*i/n-1; wigsteen(g, (c+k*9.4-.9, c+k*9.4+.9), (c+k*7.6-.7, c+k*7.6+.7), [(5.6, 1318), (4.8, 1362)], 1)
    taps(); acanthus(g, c, 1361, 1408, 13, 3.8, 6); kap_(g, c-6.6, c+6.6, 1414.6, 't2.4+1.6 h2-1 r1.4+.4', 3.4, 1); kap_(g, c-9, c+9, 1424.4, 'r6+3 h2.4-2 r1-.4', 4, 1)
    kap_(g, 747, 959, 1441, 'r2+1 h3+2 r1.4+.8 r4.6+3.4 r1+1.4 k3.4+3 r1.6+1', 8, 16)


@blad('045L', 'Tweelichtvensters: negenentwintig vensters met middenstijlen, zuilen en hermen, met doorsneden', (14, 7), 1475)
def _(b, H): g = Gevel(b, H); fig_1_3(g); fig_4_9(g); fig_10_13(g); fig_14_17(g); fig_18_19(g); fig_20(g); fig_21_22(g); fig_23(g); fig_24_25(g); fig_26(g); fig_27_29(g)
