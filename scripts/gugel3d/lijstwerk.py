"""Versierde lijsten: eieren, bladeren, golfranken, vlechtwerk en friezen met echt relief op een gebogen lijst, zo nodig ook om de hoek."""
from gevel import *
from klei import Klei
from loof import bol, bloemblad, steel, voluut
from scan import LETTERS, VELD


def profiel(blad_, tekst, X):
    """Een profiel uit de plaat: punten en ~ zoals bij `volg` (zoeken de getekende lijn op), en ook de zuivere leden van `pad` (H V S R T A B)."""
    uit = []; q = ''
    for w in tekst.split():
        if w[0] in 'HVSRTAB': r = pad(f'{q} {w}')[1:]; uit += [f'!{x:.2f},{y:.2f}' for x, y in r]; q = f'{r[-1][0]},{r[-1][1]}'
        else: uit.append(w); q = w.split(':')[-1].lstrip('~!')
    return volg(blad_, ' '.join(uit), X, 1)


def op_lijst(g, p, X, y0, y1, maak, om=0, cel=.7, uit=0, mat=N, glad=.5, vloeiend=0, marge=.5, x0=None, van=None):
    """Beeldhouwwerk op de lijst met profiel `p` (zoals bij `hoek`), van de hoek links tot X en tussen y0 en y1.
    maak(k, x) boetseert in het veld k; x(y) is de linkerkant van de lijst op hoogte y. Met `om` staat hetzelfde werk
    ook op de zijkant, tot die afstand van de voorkant. Hoort de lijst bij een groter geheel, dan is `x0` de voorkant daarvan.
    Met `van` loopt de lijst recht door vanaf die x, zonder hoek; `p` is dan (afstand achter x0, y)."""
    m = min(x for x, _ in p); x0 = m if x0 is None else x0; ys = [y0+(y1-y0)*i/40 for i in range(41)]; kant = lambda y: m+terug(p, y); t = {y: kant(y)-x0 for y in ys}; drager = [(uit-t[y], y) for y in ys]; i = len(g.b.d); kant = kant if van is None else lambda y: van
    def veld(rechts):
        k = Klei((min(kant(y) for y in ys)-1, y0-1, rechts, y1+1), cel).beperk(Polygon([*[(kant(y)+marge, y) for y in ys], (rechts-marge, y1), (rechts-marge, y0)]).buffer(0)); maak(k, kant); k.klaar(g, 0, mat, glad, drager, vloeiend=vloeiend)
    veld(X)
    if om:
        if x0+om < X-2: j = len(g.b.d); veld(x0+om); omhoek(g.b, j, x0); del g.b.d[j:j+1]
        else: omhoek(g.b, i, x0)


def hoeklijst(b, H, blad_, t, X, tand=(), werk=()):
    """Een kroonlijst om de hoek met tanden (vakken, uitsprong) en geboetseerd werk (y0, y1, maak)."""
    p = volg(blad_, t, X, 1); x0 = min(x for x, _ in p); D = min(X-x0, max(200, max(x for x, _ in p)-x0+12)); hoek(b, p, X, H); i = len(b.d)
    for v, u in tand: blokjes(b, p, H, v, u)
    if tand: omhoek(b, i, x0, D)
    for y0, y1, maak in werk: op_lijst(Gevel(b, H), p, X, y0, y1, maak, om=D-1)
    return p


def binnenhoek(b, H, p, links, D, dik=14, mat=N):
    """De lijst loopt in een binnenhoek door op de muur achter de doorsnede `p`: naar links tot x = `links`, met dat muurvlak op diepte D.
    Geeft de diepte van de voorkant op een hoogte."""
    wand = max(x for x, _ in p); b.d.append([mat, 1, links, wand, rond(Polygon([*[(D-wand+x, H-y) for x, y in p], (D+dik, H-p[-1][1]), (D+dik, H-p[0][1])]).buffer(0))])
    return lambda y: D-wand+min(x for x, _ in p)+terug(p, y)


class Kroon(Lijst):
    """Een hoofdlijst zoals `Lijst`, met geboetseerd werk: `werk` hoort bij de lijst die het laatst is gelegd."""
    def leg(s, tekst, orn=(), tand=()): s.p = volg(s.k, tekst, s.X, 1); return super().leg(tekst, orn, tand)

    def werk(s, y0, y1, maak, **k): op_lijst(Gevel(s.b, s.H), s.p, s.X, y0, y1, maak, om=s.D-2, x0=s.x0, **k); return s


# ---- Motieven in een hoogteveld ----
def eier(k, xs, y0, y1, s, top=4.5, pijl=1):
    """Eieren in een schaal met een pijl ertussen; `s` is de steek."""
    h = y1-y0
    for x in xs:
        k.streng([(x+.41*s*math.cos(a), y0+.1*h+.84*h*math.sin(a)) for a in (math.pi*i/14 for i in range(15))], s*.11+.6, top*.62).bol(x, y0+.36*h, .28*s, .5*h, top*1.25)
        if pijl: k.blad([(x+s/2, y0-.1*h), (x+s/2, y1)], .2*s+.8, top*.75, 0, .8, .7)


def lofblad(k, x, voet, top, w, hoog=4, basis=0):
    """Een acanthusblad van voet naar top: een middennerf met drie paar lobben die naar buiten buigen."""
    L = top-voet
    for t, b, l in ((.02, .8, .42), (.24, 1., .42), (.48, .8, .4)):
        for s in (1, -1): k.blad([(x, voet+L*t*.8), (x+s*w*.24*b, voet+L*(t+l*.45)), (x+s*w*.47*b, voet+L*(t+l))], w*.27, hoog*.8, basis, hoog*.2, .5)
    k.blad([(x, voet), (x, top)], w*.36, hoog, basis, hoog*.3, .6)


def waterblad(k, x, voet, top, w, hoog=3.4):
    """Een gaaf hartvormig blad met een nerf, zoals op een lesbisch kyma."""
    L = top-voet; k.blad([(x, voet-L*.1), (x, top)], w*.92, hoog, .4, hoog*.4, .32)
    k.streng([(x-w*.46, voet), (x-w*.43, voet+L*.4), (x-w*.2, voet+L*.74), (x, voet+L*.98)], w*.1+.4, hoog*.75).streng([(x+w*.46, voet), (x+w*.43, voet+L*.4), (x+w*.2, voet+L*.74), (x, voet+L*.98)], w*.1+.4, hoog*.75)


def loop_(k, xs, y0, y1, s, top=3.4, om=1):
    """Loopende hond: golven die in een krul eindigen; `s` is de steek, `om` = -1 keert de golf om."""
    h = y1-y0; r = h*.4; m = y0+h*.46
    for x in xs:
        c = [(x+om*r*(1-.8*i/26)*math.cos(math.pi-i/26*2.7*math.pi), m-r*(1-.8*i/26)*math.sin(math.pi-i/26*2.7*math.pi)) for i in range(27)]
        k.streng([(x-om*s*.98, y1-h*.1), (x-om*s*.72, y1-h*.14), (x-om*(r+s*.12), m+h*.3), *c], h*.2, top, .8, h*.13).bol(*c[-1], h*.12, h*.12, top*1.15)


def kralen(k, x0, X, y, r, s, n=2):
    """Een parelsnoer: een lange olijf en `n` schijfjes per steek s."""
    x = x0
    while x < X+s:
        k.bol(x, y, s*.3, r, r*1.15)
        for i in range(n): k.bol(x+s*(.42+.16*i/max(1, n-1)) if n > 1 else x+s/2, y, s*.055+.3, r*.95, r)
        x += s


def tongen(k, xs, y0, y1, w, top=3, rond_=1):
    """Pijpen: rechtopstaande staafjes met een ronde kop onder (1) of boven (-1)."""
    for x in xs: k.vorm(LineString([(x, y0+(w/2 if rond_ < 0 else 0)), (x, y1-(w/2 if rond_ > 0 else 0))]).buffer(w/2, cap_style=1), top, w*.45)


def roos(k, x, y, r, n=6, top=3.6, hart=.3):
    """Een open rozet van n bladen."""
    for i in range(n):
        a = 2*math.pi*i/n+math.pi/2; k.bol(x+r*.58*math.cos(a), y-r*.58*math.sin(a), r*.44, r*math.sin(math.pi/n)*.72, top*.8, -math.degrees(a)); k.groef([(x+r*.3*math.cos(a), y-r*.3*math.sin(a)), (x+r*.9*math.cos(a), y-r*.9*math.sin(a))], r*.16, top*.25)
    k.bol(x, y, r*hart, r*hart, top)


def vlecht(k, xs, y, r, top=3.2):
    """Vlechtband van twee strengen om ogen op `xs`, met evenwijdige ribben."""
    s = xs[1]-xs[0]; b = r*.2
    for x in xs:
        for i, q in enumerate((.92, .66, .4)): k.streng([(x+r*q*math.cos(a), y+r*q*math.sin(a)) for a in (i*math.pi/16 for i in range(33))], b, top*(.8+.1*i))
        k.bol(x, y, r*.2, r*.2, top*1.3)
    for x in xs[:-1]:
        for q in (-.5, 0, .5):
            m = [(x+s*t, y+r*(.92+q*.0)*math.cos(math.pi*t)*(1-.28*abs(q))) for t in (i/16 for i in range(17))]; k.streng([(u+q*b*2.2, v) for u, v in m[3:14]], b, top*1.12)


def waaier(k, x, voet, top, b, n=7, hoog=6):
    """Een palmet: bladen in een waaier boven twee krullen."""
    h = voet-top; y = voet-h*.26
    for i in range(n):
        t = 2*i/(n-1)-1; a = math.radians(t*98); l = min(h*.74*(1-.3*abs(t)**1.7), b/2/max(.2, abs(math.sin(a)))); e = (x+l*math.sin(a), y-l*math.cos(a)); k.blad([(x+t*2, y), (x+l*.6*math.sin(a*.86), y-l*.62*math.cos(a*.86)), e], b*.2, hoog, 0, 1, .7)
    for s in (-1, 1): k.streng([(x+s*b*.02, voet-h*.24)]+[(x+s*(b*.24+b*.17*(1-.7*i/16)*math.cos(math.pi-i/16*2.4*math.pi)), voet-h*.13-b*.13*(1-.7*i/16)*math.sin(math.pi-i/16*2.4*math.pi)) for i in range(17)], b*.075, hoog*.8)
    k.bol(x, y, b*.08, b*.08, hoog*1.1)


def lotus(k, x, voet, top, b, hoog=6):
    """Een lotusbloem: een kelk van spitse bladen op een steel."""
    h = voet-top
    for a, l, w in ((0, 1, .2), (-22, .92, .16), (22, .92, .16), (-48, .8, .2), (48, .8, .2)):
        r = math.radians(a); k.blad([(x, voet-h*.1), (x+h*l*.45*math.sin(r*.7), voet-h*.1-h*l*.45*math.cos(r*.7)), (x+h*l*.86*math.sin(r), voet-h*.1-h*l*.86*math.cos(r))], b*w, hoog, 0, 1, .55)
    k.bol(x, voet-h*.1, b*.1, h*.1, hoog)


def schubben(k, x0, X, y0, y1, rijen_, s, top=2.6):
    """Overlappende schubben in verspringende rijen."""
    h = (y1-y0)/rijen_
    for j in range(rijen_)[::-1]:
        x = x0+(s/2 if j % 2 else 0)
        while x < X+s: k.bol(x, y0+j*h-h*.1, s*.47, h*1.12, top*.75, 0, .5).streng([(x+s*.46*math.cos(a), y0+j*h+h*1.*math.sin(a)) for a in (math.pi*i/12 for i in range(13))], 1.3, top); x += s


def uit_plaat(k, blad_, vak, top=4., hoog=5., licht=1, drempel=128, glad=.8, kern_=0.):
    """Beeldhouwwerk dat wit op een zwarte grond is getekend: wat wit is welft naar voren, dunne donkere lijnen worden groeven.
    Met licht=0 is de tekening zwart op wit. Het veld ligt vast in reliefs/, zodat de bouw zonder foto kan."""
    f = VELD/f'{blad_}.json'; s = 'lijst:'+','.join(f'{v:g}' for v in (*vak, top, licht, drempel, glad, kern_, k.cel)); alle = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    x0, y0, x1, y1 = vak; n, m = int((x1-x0)/k.cel)+1, int((y1-y0)/k.cel)+1
    if s not in alle:
        from PIL import Image
        from scipy import ndimage as nd
        foto = Path(os.environ.get('GUGEL_KIJK') or os.environ.get('S') or '-')/f'foto/{blad_}.webp'
        if not foto.exists(): raise SystemExit(f'{blad_}: hoogteveld {s} staat niet in {f.name}; bouw met GUGEL_KIJK en de foto van de plaat')
        a = np.asarray(Image.open(foto).convert('L')).astype(np.float32)[int(y0*2)-4:int(y1*2)+4, int(x0*2)-4:int(x1*2)+4]; a = nd.gaussian_filter(nd.zoom(a, 2, order=1), glad*2); w = a > drempel if licht else a < drempel
        d = nd.distance_transform_edt(np.pad(w, 1))[1:-1, 1:-1]/4; u = np.clip(d/top, 0, 1); h = np.where(d > .15, .25+.75*np.sqrt(u*(2-u)), 0)*(kern_ or 1)+(kern_ and (1-kern_)*np.clip(a/255, 0, 1)*(d > .15)); h = nd.gaussian_filter(h, 1.)
        v = nd.map_coordinates(h, np.mgrid[0:m, 0:n]*k.cel*4+8, order=1, mode='constant'); alle[s] = [n, ''.join(LETTERS[int(round(min(1, max(0, q))*63))] for q in v.ravel())]
        VELD.mkdir(exist_ok=True); f.write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    n, t = alle[s]; v = np.array([LETTERS.index(c) for c in t], float).reshape(-1, n)/63*hoog; v[v < hoog*.12] = 0
    from scipy import ndimage as nd
    return k.op(nd.map_coordinates(v, [(k.Y-y0)/k.cel, (k.X-x0)/k.cel], order=1, mode='constant'))


# ---- Boogstukken en doorsneden ----
def boogstuk(g, cx, cy, r, prof, a0, a1, diep, uit=0, mat=N, dicht=0):
    """Een stuk archivolt om (cx, cy) van a0 naar a1 graden (0 is rechts, 90 boven): `prof` = [(afstand vanaf de binnenkant r, uitsprong), ...], `diep` achter het vlak `uit`."""
    g.lijst([(cx+r*math.cos(math.radians(a)), cy-r*math.sin(math.radians(a))) for a in (a1+(a0-a1)*i/12 for i in range(13))], prof, uit, dicht, mat, diep+uit)


def stomp(b, H, y0, y1, voor, diep, mat=N):
    """Het begin van een boog op een impostlijst, recht omhoog, met bovenop de doorsnede: `voor` = [(x, diepte), ...] van links naar rechts."""
    b.d.append([mat, 2, round(H-y1, 1), round(H-y0, 1), rond(Polygon([*voor, (voor[-1][0], diep), (voor[0][0], diep)]).buffer(0))])


def stand(b, H, maak, draai, kantel, x, y, diep=0):
    """Zet een hoofdgestel schuin: maak(v) bouwt het met de hoek op (0, 0) en y = 0 aan de bovenkant. `draai` graden om de staande as
    (positief: het rechtereinde komt naar voren), daarna `kantel` graden achterover, met de hoek op (x, y) van de plaat, `diep` achter het vlak."""
    v = Bouw(); maak(v); a, k = math.radians(draai), math.radians(kantel); ca, sa, c, s = math.cos(a), math.sin(a), math.cos(k), math.sin(k)
    m = [ca, sa, 0, x, -sa*c, ca*c, s, diep, sa*s, -ca*s, c, H-y]; b.d.append({'g': v.d, 'm': [round(w, 5) for w in m]})
