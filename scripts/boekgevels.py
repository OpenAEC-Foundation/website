"""Bouwstenen voor gevels, bogen, strekken en muurafdekkingen: metselwerk in verband in plaats van overgetrokken lijnen.

Alles in mm. Het vooraanzicht ligt in het vlak x-z, y loopt van de voorkant (0) naar achteren.
Een cel is een steen met een halve voeg eromheen; bij het wegschrijven gaat die halve voeg eraf.
Een vorm is [materiaal, as, van, tot, omtrek] en eventueel de scheefte van begin- en eindvlak:
  as 0  omtrek in (x, z), dik in y;  as 1  omtrek in (y, z), lang in x;  as 2  omtrek in (x, y), hoog in z.
"""
import math
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

NATUUR, BETON, HOUT, GLAS, BAK, MORTEL, STAAL, LOOD, PAN, GEEL, ZWART = 16, 3, 5, 6, 7, 8, 9, 10, 11, 17, 18
K, S, L = 110, 220, 65                                                # kop, strek en laag, met voeg
R = box

# Per verband de lagen die elkaar afwisselen: (lengte van de herhaling, [(begin van de steen, soort)]).
KOP = (110, [(0, 'k')])
VERBAND = {
    'kruis': [KOP, (220, [(165, 's')]), KOP, (220, [(55, 's')])],
    'staand': [KOP, (220, [(165, 's')])],
    'half': [(220, [(0, 's')]), (220, [(110, 's')])],
    'vlaams': [(330, [(0, 's'), (220, 'k')]), (330, [(55, 'k'), (165, 's')])],
    'frans': [(440, [(0, 's'), (220, 'k'), (330, 'k')]), (440, [(0, 'k'), (110, 'k'), (220, 's')])],
    'engels': [(220, [(0, 's')]), (110, [(55, 'k')])],
    'engelskruis': [(220, [(0, 's')]), (110, [(55, 'k')]), (220, [(110, 's')]), (110, [(55, 'k')])],
    'liggend': [(1e6, [(0, 's')])],
}


def delen(p):
    """De losse vlakken van een doorsnede, zonder lijnen en punten."""
    return [p] if p.geom_type == 'Polygon' and not p.is_empty else [q for g in getattr(p, 'geoms', []) for q in delen(g)]


def zonder_gaten(p):
    uit = []
    for q in delen(p):
        if not q.interiors:
            uit.append(q); continue
        x = Polygon(q.interiors[0]).centroid.x; a, b, c, d = q.bounds
        uit += zonder_gaten(q.intersection(box(a-1, b-1, x, d+1)))+zonder_gaten(q.intersection(box(x, b-1, c+1, d+1)))
    return uit


def px(maat, ox, oz, *punten):
    """Punten van de tekening (z naar beneden) naar mm, met (ox, oz) als oorsprong."""
    return Polygon([((x-ox)*maat, (oz-y)*maat) for x, y in punten]).buffer(0)


def spiegel(p, x=0):
    return affinity.scale(p, -1, 1, origin=(x, 0))


def draai(p, hoek, om=(0, 0)):
    return affinity.rotate(p, hoek, origin=om)


class Bouw:
    def __init__(self):
        self.d, self.vol, self.mort = [], {}, {}

    # ---- Losse vormen ----
    def vorm(self, mat, as_, a, b, p, krimp=0, ka=0, kb=0, klein=250):
        """Voeg een lichaam toe; `krimp` haalt de halve voeg van de omtrek."""
        uit = []
        for q in zonder_gaten(p.buffer(-krimp, join_style=2) if krimp else p):
            q = q.simplify(.35)
            if q.geom_type != 'Polygon' or q.area < klein:
                continue
            c = [int(round(v)) for xy in list(q.exterior.coords)[:-1] for v in xy]
            if abs(Polygon(list(zip(c[::2], c[1::2]))).area) < 60:
                continue
            x0, z0, x1, z1 = [int(round(v)) for v in q.bounds]
            if len(c) == 8 and abs(q.area-(x1-x0)*(z1-z0)) < 2:
                c = [x0, z0, x1, z1]
            uit.append([mat, as_, int(round(a)), int(round(b)), c]+([round(ka, 3), round(kb, 3)] if ka or kb else []))
        self.d += uit
        return uit

    def glad(self, mat, as_, a, b, p, fijn=1):
        """Als `vorm`, maar met de omtrek op 0,1 mm: voor profielen met ronde leden, die rond moeten blijven."""
        for q in zonder_gaten(p):
            q = q.simplify(.04); c = [round(v, fijn) for xy in list(q.exterior.coords)[:-1] for v in xy]
            self.d.append([mat, as_, a, b, [int(v) if v == int(v) else v for v in c]])

    def samen(self, doe):
        """Alles wat `doe` toevoegt is één onderdeel."""
        n = len(self.d); doe(); g = [v for u in self.d[n:] for v in (u['g'] if isinstance(u, dict) and set(u) == {'g'} else [u])]; del self.d[n:]
        if g:
            self.d.append({'g': g} if len(g) > 1 else g[0])

    def neem(self, p, vlak='v'):
        self.vol[vlak] = self.vol.get(vlak, Polygon()).union(p.buffer(.01))

    def vrij(self, p, vlak='v'):
        return p.difference(self.vol[vlak]) if vlak in self.vol else p

    def specie(self, p, y0, y1):
        self.mort.setdefault((y0, y1), []).append(p)

    def steen(self, p, y0=0, y1=210, mat=NATUUR, voeg=3, vlak='v'):
        """Natuursteen of ander blok dat ruimte in het metselwerk inneemt."""
        self.vorm(mat, 0, y0, y1, p, voeg)
        if vlak:
            self.neem(p, vlak)

    # ---- Metselwerk ----
    def leg(self, cel, soort, dik, achter=None):
        """Een cel in het vooraanzicht wordt een of meer stenen achter elkaar."""
        if dik <= 110:
            lagen = [(0, dik if dik < 100 else 100)]
        elif dik <= 210:
            lagen = [(0, 210)] if soort == 'k' else [(0, 100), (110, 210)]
        else:
            lagen = [(0, 210)] if soort == 'k' else [(0, 100)]
        for a, b in lagen:
            self.stuk(cel, a, b, achter)

    def stuk(self, cel, a, b, achter, y=None):
        y = self.y if y is None else y
        if achter is None or b <= 105:
            self.vorm(BAK, 0, y+a, y+b, cel, 5); return
        binnen = cel.intersection(achter)
        if a < 105 and binnen.area < .97*cel.area:                    # de kop wordt bij de sponning afgehakt
            self.vorm(BAK, 0, y+a, y+100, cel, 5); a = 110
        self.vorm(BAK, 0, y+a, y+b, binnen, 5)

    def rij(self, P, verband, r, anker, z, laag, klez, snij, klaar):
        n, stenen = VERBAND[verband][r % len(VERBAND[verband])]
        a, _, b, _ = P.bounds; g = []
        for i in range(math.floor((a-anker)/n)-1, math.ceil((b-anker)/n)+1):
            g += [(anker+i*n+x, s) for x, s in stenen]
        voor = [s for x, s in g if x <= a+1]; rand = [(a, voor[-1] if voor else 's')]+[(x, s) for x, s in g if a+1 < x < b-1]+[(b, '')]
        if klez and len(rand) > 3 and rand[0][1] != 's':              # klezoor na de eerste kop
            if 40 < rand[1][0]-a < 70:
                rand[1] = (a+110, rand[1][1])
            if len(rand) > 5 and 40 < b-rand[-2][0] < 70 and klez == 2:
                rand[-2] = (b-110, rand[-2][1])
        if klez and len(rand) > 4 and rand[0][1] == 's' and 100 < rand[1][0]-a < 120:
            rand[1] = (a+220, 'k')
        def st(i):
            return P.intersection(box(rand[i][0], z-1, rand[i+1][0], z+laag+1))
        klein = (700 if snij else 3300)*laag/65; i = 0
        while i < len(rand)-1 and len(rand) > 2:
            if st(i).area >= klein or (klez and 50 < rand[i+1][0]-rand[i][0] < 60):
                i += 1; continue
            links = i > 0 and (i == len(rand)-2 or rand[i][0]-rand[i-1][0] < rand[i+2][0]-rand[i+1][0])
            j = i-1 if links else i; rand.pop(j+1); w = rand[j+1][0]-rand[j][0]
            if w > 236:
                rand.insert(j+1, (rand[j+1][0]-110, 'k') if not links else (rand[j][0]+110, 's'))
                i = j+2
            else:
                i = j
        for i in range(len(rand)-1):
            for q in delen(st(i)):
                klaar(q, rand[i][1])

    def muur(self, reg, verband='kruis', dik=210, z0=0, anker=None, hoek=0, r0=0, klez=0, snij=False, achter=None, laag=L, y=0, vlak='v', specie=True):
        """Metselwerk op een vlak, met wat er al staat uitgespaard. `hoek` draait de lagen (vlechting)."""
        self.y = y; reg = unary_union([d.buffer(-.5, join_style=2).buffer(.5, join_style=2) for d in delen(self.vrij(reg, vlak))])
        self.neem(reg, vlak); q = draai(reg, -hoek) if hoek else reg
        for deel in delen(q):
            a, b, c, d = deel.bounds; an = a if anker is None else c if anker == 'r' else anker
            for r in range(math.floor((b-z0)/laag+.02), math.ceil((d-z0)/laag-.02)):
                z = z0+r*laag; band = deel.intersection(box(a-1, z, c+1, z+laag))
                terug = (lambda p: draai(p, hoek)) if hoek else (lambda p: p)
                for P in delen(band):
                    if P.area < 400:
                        continue
                    self.rij(P, verband, r+r0, an, z, laag, klez, snij, lambda p, s: self.leg(terug(p), s, dik, achter))
                    if dik > 230:                                     # de achterste stenen liggen in het verband van de volgende laag
                        def ach(p, s):
                            if dik > 400:
                                [self.stuk(terug(p), *t, achter) for t in ([(110, 320)] if s == 'k' else [(220, 320), (330, 430)])]
                            else:
                                self.stuk(terug(p), 220 if s == 's' else 110, 320, achter)
                        self.rij(P, verband, r+r0+1, an, z, laag, klez, snij, ach)
        if specie:
            if achter is not None:
                self.specie(reg, y, y+100); self.specie(reg.intersection(achter), y+100, y+dik)
            else:
                self.specie(reg, y, y+dik)

    def quads(self, bin_, uit, stukken, dik=210, y=0, vlak='v', clip=None, mat=BAK, achter=None, specie=True):
        """Een rij stenen tussen twee lijnen: `stukken` zijn de lengten van binnen naar buiten, om en om."""
        alles = []; self.y = y
        for i in range(len(bin_)-1):
            v = stukken[i % len(stukken)]; som = sum(v); t = 0
            for l in v:
                f, g = t/som, (t+l)/som; t += l
                m = lambda p, q, w: (p[0]+(q[0]-p[0])*w, p[1]+(q[1]-p[1])*w)
                c = Polygon([m(bin_[i], uit[i], f), m(bin_[i+1], uit[i+1], f), m(bin_[i+1], uit[i+1], g), m(bin_[i], uit[i], g)]).buffer(0)
                if clip is not None:
                    c = c.intersection(clip)
                c = self.vrij(c, vlak) if vlak else c
                if c.is_empty or c.area < 900:
                    continue
                alles.append(c)
                for a, b in ([(0, min(dik, 100))] if dik <= 110 else [(0, 210)]+([(220, 320)] if dik > 230 else []) if l < 170 else [(j, j+100) for j in range(0, dik-90, 110)]):
                    self.vorm(mat, 0, y+a, y+b, c if achter is None or b <= 100 else c.intersection(achter), 5)
        u = unary_union(alles)
        if vlak:
            self.neem(u, vlak)
        if specie:
            self.specie(u, y, y+dik)
        return u

    def boog(self, c, r, h, a0, a1, stukken=None, n=None, **kw):
        """Boog om c van hoek a0 tot a1 (graden), binnenstraal r, dikte h."""
        n = n or max(3, round(abs(math.radians(a1-a0))*r/60)); hk = [math.radians(a0+(a1-a0)*i/n) for i in range(n+1)]
        p = lambda q: [(c[0]+q*math.cos(t), c[1]+q*math.sin(t)) for t in hk]
        return self.quads(p(r), p(r+h), stukken or [[h]], **kw)

    def strek(self, xl, xr, z0, h, uit, n, stukken, **kw):
        """Strek: van onder xl..xr, boven aan weerszijden `uit` breder."""
        o = [(xl+(xr-xl)*i/n, z0) for i in range(n+1)]; b = [(xl-uit+(xr-xl+2*uit)*i/n, z0+h) for i in range(n+1)]
        return self.quads(o, b, stukken, **kw)

    # ---- Hout en glas ----
    def kozijn(self, x0, z0, x1, z1, y0=110, y1=210, st=110, raam=60, kol=3, rij=3, onder=False, links=True, rechts=True, vlak='v', ruit=None):
        """Kozijn met raam: stijlen, dorpels, roeden en glas. Zonder onderdorpel is het onder afgesneden."""
        self.neem(R(x0, z0, x1, z1), vlak)
        def raamwerk(a, b, c, d, w, ya, yb, dorpel):
            if links:
                self.vorm(HOUT, 0, ya, yb, R(a, b, a+w, d))
            if rechts:
                self.vorm(HOUT, 0, ya, yb, R(c-w, b, c, d))
            a2, c2 = a+(w if links else 0), c-(w if rechts else 0)
            self.vorm(HOUT, 0, ya, yb, R(a2, d-w, c2, d))
            if dorpel:
                self.vorm(HOUT, 0, ya, yb, R(a2, b, c2, b+w))
            return a2, b+(w if dorpel else 0), c2, d-w
        a, b, c, d = raamwerk(x0, z0, x1, z1, st, y0, y1, onder)
        m = y0+(y1-y0)*.35; a, b, c, d = raamwerk(a, b, c, d, raam, m, m+50, onder)
        bw, bh = (c-a)/kol, ruit or (d-b)/rij; ms = [d-bh*i for i in range(1, 40) if d-bh*i > b+40]
        for z in ms:
            self.vorm(HOUT, 0, m+8, m+42, R(a, z-12, c, z+12))
        zs = [d]+[v for z in ms for v in (z+12, z-12)]+[b]
        for i in range(1, kol):
            for t, v in zip(zs[::2], zs[1::2]):
                self.vorm(HOUT, 0, m+8, m+42, R(a+bw*i-12, v, a+bw*i+12, t))
        self.vorm(GLAS, 0, m+22, m+28, R(a, b, c, d))

    def schuin(self, mat, as_, cel, r0, r1, p0, sg=1, links=False, rechts=False, stap=K, krimp=4):
        """Een strook dakpannen of platte stenen, `cel` in doorsnede (p, z), in stukken van `stap` lang. Aan een
        schuin einde (hoekkeper) begint het stuk verder naar binnen naarmate p verder van p0 ligt."""
        cel = cel.buffer(-krimp, join_style=2); n = max(1, round((r1-r0)/stap)); s = (r1-r0)/n
        for i in range(n):
            a, b = r0+i*s+krimp, r0+(i+1)*s-krimp; snede = sorted({0, *([a-r0, b-r0] if links else []), *([r1-b, r1-a] if rechts else []), 9e3} | ({-9e3}))
            def doe():
                for t0, t1 in zip(snede, snede[1:]):
                    q = cel.intersection(box(min(p0+sg*t0, p0+sg*t1), -9e4, max(p0+sg*t0, p0+sg*t1), 9e4)); m = (t0+t1)/2
                    if q.area < 60:
                        continue
                    la, lb = links and r0+m > a, rechts and r1-m < b
                    if (r0+m if la else a) >= (r1-m if lb else b):
                        continue
                    self.vorm(mat, as_, r0-sg*p0 if la else a, r1+sg*p0 if lb else b, q, 0, sg if la else 0, -sg if lb else 0, 60)
                    if la or lb:
                        for v in self.d[-1:]:
                            v[7:] = [0]
            self.samen(doe)

    # ---- Afdekkingen (doorsnede in y-z, lang in x) ----
    def kap(self, cellen, zc, x0, x1, wolf=(None, None), stap=L, krimp=5, mat=BAK, onder=None):
        """Schijven van een ezelsrug om en om gespiegeld. `wolf` geeft de schuine einden: het schuine
        vlak gaat 45 graden vanaf de breedste hoogte zc, daaronder wijkt het weer terug.
        cellen: functie van het nummer van de schijf naar de omtrekken in (y, z)."""
        zmax = max(q.bounds[3] for q in cellen(0)); w = zmax-zc
        a = x0+w if wolf[0] else x0; b = x1-w if wolf[1] else x1; n = max(1, round((b-a)/stap))
        for i in range(n):
            for q in cellen(i):
                self.vorm(mat, 1, a+(b-a)*i/n+krimp, a+(b-a)*(i+1)/n-krimp, q, krimp)
        for kant, doe in enumerate(wolf):
            if not doe:
                continue
            for q in cellen(kant):
                for deel, k in ((q.intersection(box(-9e3, zc, 9e3, 9e3)), 1), (q.intersection(box(-9e3, -9e3, 9e3, zc)), -1)):
                    if kant == 0:
                        self.vorm(mat, 1, x0-k*zc, a-krimp, deel, krimp, ka=k)
                    else:
                        self.vorm(mat, 1, b+krimp, x1+k*zc, deel, krimp, kb=-k)

    def uitvoer(self):
        m = []
        for (a, b), ps in self.mort.items():
            u = unary_union([p.buffer(1.5, join_style=2) for p in ps]).buffer(-12, join_style=2)
            for q in zonder_gaten(u):
                if q.area > 900:
                    q = q.simplify(1.2); c = [int(round(v)) for xy in list(q.exterior.coords)[:-1] for v in xy]
                    if Polygon(list(zip(c[::2], c[1::2]))).is_valid:
                        m.append([MORTEL, 0, a+7, b-7, c])
        return self.d+m


def ruitverband(n, vakken, zb, half, y=0, zc=None):
    """Ezelsrug van diagonaal gelegde stenen: een vierkant van n koppen op zijn punt. `vakken` zijn stenen
    (u0, u1, v0, v1) in koppen: u loopt langs de linkerhelling omhoog, v langs de rechterhelling omlaag.
    Onder zb staat de muur, die aan weerszijden van y `half` breed is."""
    c = math.sqrt(.5); w = n*K*c; zc = zb+w-half if zc is None else zc
    muur = box(y-half, zb-900, y+half, zb); uit = []
    for u0, u1, v0, v1 in vakken:
        uit += delen(Polygon([(y-w+(u+v)*c*K, zc+(u-v)*c*K) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]).difference(muur))
    return [d for d in uit if d.area > 1500], zc


def ring(p, breed, n, x, z):
    """Verdeel de rand van een gesloten vorm in n stukken, gezien vanuit (x, z)."""
    r = p.difference(p.buffer(-breed)); uit = []
    for i in range(n):
        a, b = (2*math.pi*(i+j)/n+math.pi/n for j in (0, 1)); f = 1e4
        uit += delen(r.intersection(Polygon([(x, z), (x+f*math.cos(a), z+f*math.sin(a)), (x+f*math.cos((a+b)/2), z+f*math.sin((a+b)/2)), (x+f*math.cos(b), z+f*math.sin(b))])))
    return uit


def ovaal(x, z, a, b, n=48):
    return Polygon([(x+a*math.cos(2*math.pi*i/n), z+b*math.sin(2*math.pi*i/n)) for i in range(n)])


def krul(x, z, r, slagen=1.4, begin=0, dik=16, richting=1, kern=.18):
    """Een spiraal met dikte, voor lofwerk."""
    n = 40; p = []
    for i in range(n+1):
        t = i/n; h = begin+richting*2*math.pi*slagen*t; q = r*(1-(1-kern)*t); p.append((x+q*math.cos(h), z+q*math.sin(h)))
    return LineString(p).buffer(dik/2, quad_segs=2).union(Point(p[-1]).buffer(dik*.75, quad_segs=3))


def plaats(c):
    """Punten (x, y, z) die de vorm omsluiten."""
    a = c[1]
    if a in (4, 5, 11):
        return [(c[2][i], 0, c[2][i+1]) if a != 5 else (c[2][i], c[2][i+1], 0) for i in range(0, len(c[2]), 2)]
    if a == 10:
        return [(c[2], 0, c[3]), (c[2]+c[4][0]*(c[4][1]-1), 0, c[3]-c[4][0]*(len(c[5])//c[4][1]-1))]
    if a in (6, 7, 8, 9, 12):
        return [(c[2], c[3], 0) if a not in (7, 9) else (c[2], 0, c[3])]
    if a == 3:
        return [(c[2][0], c[2][1], 0), (c[3][0], c[3][1], 0)]
    q = c[4]; q = [(q[0], q[1]), (q[2], q[3])] if len(q) == 4 else list(zip(q[::2], q[1::2])); u = c[2:4] if len(c) == 5 or a != 1 else [None]
    return [(x, y, z) for v, w in q for t in u for x, y, z in [(v, t, w) if a == 0 else (t, v, w) if a == 1 else (v, w, t)] if x is not None]


def hart(d, m=None):
    """Zet het hart van het model op x = 0 en geef de verschuiving."""
    if m is None:
        def xs(v, f=lambda p: p[0]):
            if isinstance(v, dict):
                k = v.get('m'); g = f if not k else lambda p: f([k[i]*p[0]+k[i+1]*p[1]+k[i+2]*p[2]+k[i+3] for i in (0, 4, 8)])
                return [x for u in v['g'] for x in xs(u, g)]
            return [f(p) for p in plaats(v)]
        a = [x for v in d for x in xs(v)]; m = round((min(a)+max(a))/2)
    for v in d:
        if isinstance(v, dict):
            hart(v['g'], m)
            if len(v.get('w', ())) == 3 and v['w'][2] == 1: v['w'][0] = round(v['w'][0]-m, 2)
            if 'm' in v:
                k = v['m']; k[3] = round(k[3]+k[0]*m-m, 2); k[7] = round(k[7]+k[4]*m, 2); k[11] = round(k[11]+k[8]*m, 2)
            continue
        c = v
        if c[1] in (4, 5, 11):
            c[2] = [round(v-m, 1) if i % 2 == 0 else v for i, v in enumerate(c[2])]
        elif c[1] in (6, 7, 8, 9, 10, 12):
            c[2] = round(c[2]-m, 1)
        elif c[1] == 3:
            c[2][0] = round(c[2][0]-m, 1); c[3][0] = round(c[3][0]-m, 1)
        elif c[1] == 1:
            c[2] -= m; c[3] -= m
        else:
            if len(c) == 8 and c[1] == 0 and c[7] == 0:                             # scheef vlak dat met x meeloopt
                c[2] += round(c[5]*m); c[3] += round(c[6]*m)
            c[4] = [round(v-m, 1) if i % 2 == 0 else v for i, v in enumerate(c[4])]
    return m
