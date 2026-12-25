"""Beeldhouwwerk van echte ronde stukken: bladeren, palmetten, ranken, slingers, kransen en koppen, op maat van de plaat.

Elke functie krijgt een Gevel `g`; x en y zijn beeldpunten van de plaat, `uit` is hoe ver het vlak voor de muur ligt.
"""
from gevel import *


def bol(g, x, y, w, op, neer=None, draai=0, hoog=None, uit=0, punt=0, mat=N):
    """Een bol stuk; `draai` in graden, met de klok mee vanaf rechtop. `punt` 1 is aan twee kanten spits, -1 alleen boven."""
    neer = op if neer is None else neer; g.zet(mat, 9, round(x, 1), round(g.H-y, 1), [round(v, 2) for v in (w, op, neer, -uit, hoog or min(w, op)*.8)]+([round(-draai, 1), punt] if punt else [round(-draai, 1)] if draai else []))


def bloemblad(g, x, y, l, w, draai=0, hoog=None, uit=0, punt=1, mat=N, breedst=.55):
    """Een blad met de voet op (x, y), lengte l en breedte w, wijzend naar `draai` graden (0 is omhoog, 90 naar rechts)."""
    a = math.radians(draai); bol(g, x+l*breedst*math.sin(a), y-l*breedst*math.cos(a), w/2, l*(1-breedst), l*breedst, draai, hoog or w*.38, uit, punt, mat)


def steel(g, weg, r0, r1=None, uit=0, hoog=1., mat=N):
    """Een ronde rank langs een pad (tekst zoals `pad`, of punten), van dikte r0 naar r1."""
    p = g.weg(weg); q = list(LineString(p).simplify(.06).coords); g.zet(mat, 11, [round(v, 1) for x, y in q for v in (x, g.H-y)], round(-uit, 1), [round(r0, 2), round(r0 if r1 is None else r1, 2)]+([hoog] if hoog != 1 else []))


def voluut(x, y, r, kant=1, begin=90, slag=1.5, n=None, kern=.16):
    """Punten van een krul naar binnen; `begin` is de hoek van het beginpunt (0 rechts, 90 boven), kant 1 draait met de klok mee."""
    n = n or max(30, round(22*slag))
    return [(x+r*(1-(1-kern)*(i/n)**.8)*math.cos(math.radians(begin)-kant*2*math.pi*slag*i/n), y-r*(1-(1-kern)*(i/n)**.8)*math.sin(math.radians(begin)-kant*2*math.pi*slag*i/n)) for i in range(n+1)]


def krul(g, x, y, r, kant=1, begin=90, slag=1.5, dik=.2, aan=None, uit=0, mat=N, oog=1):
    """Een voluut met een bol oog; `aan` is een pad dat naar het begin van de krul toe loopt."""
    p = ([*g.weg(aan)] if aan else [])+voluut(x, y, r, kant, begin, slag); steel(g, p, r*dik/2 if not aan else r*dik*.55, r*dik*.35, uit, 1.3, mat)
    if oog: bol(g, x, y, r*.2, r*.2, hoog=r*.24, uit=uit, mat=mat)


def palmet(g, x, onder, b, h, n=7, uit=0, mat=N, krullen=1, kelk=1, voet=0):
    """Palmet: een waaier van n bladen boven twee krullen, breedte b en hoogte h."""
    def maak():
        k = h*(.3 if krullen else .06); y = onder-k-h*.03
        for i in range(n):
            t = 2*i/(n-1)-1; a = t*(104 if krullen else 78); l = (h-k)*(1-.34*abs(t)**1.6); l = min(l, (b/2)/max(.2, abs(math.sin(math.radians(a))))); bloemblad(g, x+t*b*.05, y+h*.02, l, min(b, h)*2.25/n/1.25, a, None, uit, -.5, mat, .66)
        if krullen:
            for s in (-1, 1): krul(g, x+s*b*.25, onder-k*.52, k*.5, s, 90 if s > 0 else 90, 1.35, .3, uit=uit, mat=mat)
            bloemblad(g, x, onder-k*.1, k*.9, b*.13, 0, None, uit+1, 1, mat)
        elif kelk: bol(g, x, y+h*.02, b*.09, h*.07, hoog=h*.07, uit=uit+1, mat=mat)
        if voet: g.vlak((x-b*.52, onder-voet, x+b*.52, onder), uit+3, 2-uit, mat)
    g.samen(maak)


def acanthus(g, x, y0, y1, b, uit=0, lobben=4, mat=N, om=1, omlaag=0):
    """Acanthusblad van voet y1 tot top y0: een nerf met bolle lobben aan weerszijden, de top krult naar voren."""
    def maak():
        h = y1-y0; Y = (lambda t: y1-t*h) if not omlaag else (lambda t: y0+t*h); s_ = -1 if omlaag else 1
        for i in range(lobben):
            t = .04+.66*i/max(1, lobben-1); w = b/2*(1-.45*max(0, t-.35)/.65); l = w*1.12
            for s in (-1, 1):
                a = s*(62-16*t); a = a if s_ > 0 else 180-a; bloemblad(g, x+s*b*.03, Y(t), l, h/lobben*1.02, a, h/lobben*.3, uit, .6, mat, .6)
        steel(g, [(x, Y(0)), (x, Y(.45)), (x, Y(.86))], b*.075, b*.04, uit+h/lobben*.12, 1.3, mat)
        if om: bol(g, x, Y(.86), b*.15, h*.14, hoog=b*.2, uit=uit, punt=.4, mat=mat)
    g.samen(maak)


def slinger(g, x0, y0, x1, y1, zak, dik, uit=0, mat=N, linten=1):
    """Een guirlande van overlappend loof en vruchten tussen twee punten; `zak` is de doorhang, `dik` de dikte in het midden."""
    def maak():
        L = math.hypot(x1-x0, y1-y0)+zak*zak*2.4/max(1, math.hypot(x1-x0, y1-y0)); n = max(7, int(L/(dik*.42))); P = lambda t: (x0+(x1-x0)*t, y0+(y1-y0)*t+zak*4*t*(1-t))
        for i in range(n+1):
            t = i/n; x, y = P(t); u, v = P(min(1, t+.01)); q, w = P(max(0, t-.01)); a = math.degrees(math.atan2(u-q, w-v)); d = dik*(.42+.58*math.sin(math.pi*t)**.7); k = 1 if t < .5 else -1
            for s in (-1, 0, 1):
                e = math.radians(a+90); bloemblad(g, x+s*d*.27*math.sin(e), y-s*d*.27*math.cos(e), d*.62, d*.36, a+(0 if k > 0 else 180)+s*k*26, d*(.34 if s else .46), uit, .7, mat)
            if i % 3 == 1: bol(g, x, y, d*.17, d*.17, hoog=d*.56, uit=uit, mat=mat)
    g.samen(maak)


def tros(g, x, y0, y1, b, uit=0, mat=N):
    """Een hangende tros van blad en vruchten."""
    def maak():
        n = max(3, int((y1-y0)/(b*.34)))
        for i in range(n):
            t = i/(n-1); y = y0+(y1-y0)*(.06+.8*t); w = b*(.55+.45*math.sin(math.pi*min(1, t*1.15+.12)))
            for s in (-1, 0, 1): bloemblad(g, x+s*w*.16, y, b*.44, b*.26, 180-s*38, b*(.2 if s else .3), uit, .7, mat)
    g.samen(maak)


def krans(g, x, y, r, dik, n=22, uit=0, mat=N):
    """Een ronde krans van overlappende bladeren, met een lint om de kwart."""
    def maak():
        for i in range(n):
            a = 360*i/n; t = math.radians(a)
            for s in (-1, 1): bloemblad(g, x+(r+s*dik*.2)*math.sin(t), y-(r+s*dik*.2)*math.cos(t), 2*math.pi*r/n*1.7, dik*.5, a+90-s*-14, dik*.36, uit, .7, mat)
        for i in range(4):
            t = math.pi/2*i+math.pi/4; bol(g, x+r*math.sin(t), y-r*math.cos(t), dik*.16, dik*.56, draai=math.degrees(t), hoog=dik*.5, uit=uit, mat=mat)
    g.samen(maak)


def bloem(g, x, y, r, n=6, uit=0, mat=N, lagen_=2):
    """Een rozet van ronde bloembladen in een of twee lagen, met een bol hart."""
    def maak():
        for k in range(lagen_):
            R = r*(1-.42*k)
            for i in range(n): bloemblad(g, x, y, R, R*2.5/n if n > 5 else R*.85, 360*(i+.5*k)/n, R*.22, uit+k*r*.12, 0, mat, .62)
        bol(g, x, y, r*.2, r*.2, hoog=r*.34, uit=uit, mat=mat)
    g.samen(maak)


def rankwerk(g, x0, x1, y0, y1, n, uit=0, mat=N, begin=1, bloemen=5):
    """Een fries van n krullende ranken: een golvende steel, per golf een voluut met een bloem, en bladeren bij de splitsing."""
    def maak():
        w = (x1-x0)/n; m = (y0+y1)/2; h = (y1-y0)/2; r = min(w*.44, h*.86); d = max(1.1, r*.09); s0 = 1 if begin > 0 else -1
        steel(g, [(x0+w*n*i/(n*14), m+s0*h*.8*math.cos(math.pi*i/14)) for i in range(n*14+1)], d, d, uit, 1.2, mat)
        for i in range(n):
            s = s0*(1 if i % 2 == 0 else -1); cx = x0+w*(i+.5)
            steel(g, voluut(cx, m, r, s, 180 if s > 0 else 180, 1.25, 26, .34), d*.95, d*.6, uit, 1.2, mat); bloem(g, cx, m, r*.4, bloemen, uit, mat, 1)
            for a, l in ((35, .62), (80, .5), (-10, .5)): bloemblad(g, cx+w*.5-w*.06, m-s*h*.05, r*l, r*.26, a if s > 0 else 180-a, None, uit, .8, mat)
            for a in (150, 205): t = math.radians(a); bloemblad(g, cx+r*math.cos(t)*.98, m-s*r*math.sin(t)*.98, r*.4, r*.2, -40*1 if s > 0 else 220, None, uit, .8, mat)
    g.samen(maak)


def anthemion(g, x0, x1, y0, y1, n, uit=0, mat=N, half=1):
    """Een doorlopend fries van n palmetten tussen grote S-krullen, met een acanthusblad ertussen; `half` ook aan de randen."""
    w = (x1-x0)/n; h = y1-y0
    for i in range(n):
        cx = x0+w*(i+.5); palmet(g, cx, y1-h*.03, w*.44, h*.8, 9, uit, mat, voet=0)

        def krullen(cx=cx):
            for s in (-1, 1):
                if cx+s*w*.47 > getattr(g.b, 'X', 9e3): continue
                r = h*.13; steel(g, [(cx+s*w*.47, y0+h*.02), (cx+s*w*.42, y0+h*.05), (cx+s*w*.36, y0+h*.2), (cx+s*w*.32, y0+h*.45), (cx+s*w*.285, y0+h*.7), *voluut(cx+s*w*.2, y1-h*.17, r, s, 0 if s > 0 else 180, 1.2, 22, .2)], h*.045, h*.022, uit, 1.3, mat); bol(g, cx+s*w*.2, y1-h*.17, r*.24, r*.24, hoog=r*.3, uit=uit, mat=mat)
        g.samen(krullen)
    for i in range(0 if half else 1, n+(1 if half else 0)):
        cx = x0+w*i; X = getattr(g.b, 'X', 9e3)
        if cx < X-w*.06: acanthus(g, cx, y0+h*.03, y1-h*.02, min(w*.44, h*.8, (X-cx)*2.1), uit, 5, mat)


def lint(g, weg, b, uit=0, hoog=1.4, mat=N):
    """Een plat, licht bol lint langs een pad."""
    steel(g, weg, b/2, b*.36, uit, hoog*2/b, mat)


def richting(p, q):
    """De hoek van p naar q in graden, 0 is omhoog en 90 naar rechts."""
    return math.degrees(math.atan2(q[0]-p[0], p[1]-q[1]))


def takje(g, weg, n, l, b, dik=1.1, uit=0, mat=N, hoek=42, eind=1, om=0):
    """Een takje met n paar bladeren (of om en om) langs een pad, naar het eind toe kleiner."""
    def maak():
        p = LineString(g.weg(weg)); steel(g, list(p.coords), dik, dik*.6, uit, 1.2, mat)
        for i in range(n):
            t = (i+.7)/(n+.35); a, e = (p.interpolate(max(0, min(1, t+d)), normalized=True).coords[0] for d in (-.02, .02)); k = richting(a, e)
            for s in ((-1, 1) if not om else ((-1, 1)[i % 2],)): bloemblad(g, (a[0]+e[0])/2, (a[1]+e[1])/2, l*(1-.35*t), b*(1-.25*t), k+s*hoek, None, uit, .9, mat)
        if eind: q = list(p.coords); a = p.interpolate(.95, normalized=True).coords[0]; bloemblad(g, *a, l*.7, b*.75, richting(a, q[-1]), None, uit, .9, mat)
    g.samen(maak)


def vrucht(g, x, y, r, uit=0, mat=N, n=7):
    """Een tuiltje vruchten en bloemen."""
    def maak():
        for i in range(n): a = 2*math.pi*i/n+x; bol(g, x+r*.62*math.cos(a), y-r*.62*math.sin(a), r*.4, r*.4, hoog=r*.5, uit=uit, mat=mat)
        bol(g, x, y, r*.46, r*.46, hoog=r*.85, uit=uit, mat=mat)
    g.samen(maak)


def wijnblad(g, x, y, r, draai=0, n=5, spreid=62, uit=0, mat=N, breed=.62, punt=.6):
    """Een gelobd blad (wijnrank, klimop, Gothisch loof): n lobben vanuit de voet (x, y)."""
    def maak():
        for i in range(n): k = i-(n-1)/2; bloemblad(g, x, y, r*(1-.13*abs(k)), r*breed, draai+k*spreid, None, uit, punt, mat, .58)
    g.samen(maak)


def strik(g, x, y, b, h, dik=3, uit=0, mat=N, knoop=1):
    """Een strik met twee lussen, met een bol knoopje."""
    def maak():
        for s in (-1, 1): lint(g, f'{x},{y} B{x+s*b*.18},{y-h*.9},{x+s*b*.52},{y-h*.75},{x+s*b*.48},{y-h*.1} B{x+s*b*.44},{y+h*.35},{x+s*b*.2},{y+h*.2},{x},{y}', dik, uit, mat=mat)
        if knoop: bol(g, x, y, dik*1.1, dik*1.1, hoog=dik*1.3, uit=uit, mat=mat)
    g.samen(maak)


def stadion(x0, y0, x1, y1, r=None):
    """Een vak met ronde einden als gesloten pad (met de klok mee, voor `Gevel.lijst` met dicht=1)."""
    r = r or (y1-y0)/2; return [*cirkelboog(x0+r, y1-r, r, 270, 180), *cirkelboog(x0+r, y0+r, r, 180, 90), *cirkelboog(x1-r, y0+r, r, 90, 0), *cirkelboog(x1-r, y1-r, r, 0, -90)]
