"""Een plaat klein opslaan: wat zich herhaalt staat er één keer in, met de plaatsen erbij.

{l: [...], h: [dx, dz, ...]} zijn losse onderdelen op elke verplaatsing (dx, dz), het begin is 0, 0;
{l: [...], e: [12 getallen, ...]} zijn losse onderdelen die ook nog eens met elk van die matrices geplaatst worden (de hoek om);
met z: 1 staan ze er alleen met die matrices, zoals de gelijke zijden van een toren.
"""
import json

SPEL = .16                                                              # zoveel mogen twee gelijke stukken door afronding verschillen


def stand(c):
    """Een vorm als (vaste sleutel, getallen, richtingen): bij elk getal of het met x (1), met z (2) of niet (0) meeschuift."""
    a = c[1]; g, r = [], []
    zet = lambda v, k: (g.append(v), r.append(k))
    paar = lambda q, k, l: [zet(v, l if i % 2 else k) for i, v in enumerate(q)]
    if a in (0, 1, 2, 3):
        scheef = [v for v in c[5:]]; vast = 0
        if a == 3: [zet(v, 1 if i == 0 else 0) for e in (c[2], c[3]) for i, v in enumerate(e)]; paar(c[4], 0, 2)
        else:
            zet(c[2], (0, 1, 2)[a]); zet(c[3], (0, 1, 2)[a]); paar(c[4], *((1, 2), (0, 2), (1, 0))[a])
            if len(c) > 5 and (c[5] or c[6]): vast = 1+(c[7] if len(c) > 7 else 1)       # een scheef stuk mag alleen dwars op zijn helling schuiven
        return (c[0], a, len(c[4]), vast, *scheef), g, r
    if a == 4: paar(c[2], 1, 2); return (c[0], a, len(c[2]), c[3], *c[4]), g, r
    if a == 5: paar(c[2], 1, 0); paar(c[4], 0, 2); return (c[0], a, len(c[2]), c[3], len(c[4])), g, r
    if a in (6, 7):
        zet(c[2], 1); zet(c[3], 0 if a == 6 else 2); paar(c[4], 0, 2 if a == 6 else 0); return (c[0], a, len(c[4]), *c[5:]), g, r
    if a == 9: zet(c[2], 1); zet(c[3], 2); [zet(v, 0) for v in c[4]]; return (c[0], a, len(c[4]), *c[5:]), g, r
    if a == 10: return (c[0], a, *c[4], c[5], *map(str, c[6:])), [c[2], c[3]], [1, 2]
    if a == 11: paar(c[2], 1, 2); return (c[0], a, len(c[2]), c[3], *c[4], *(c[5] if len(c) > 5 else ())), g, r
    return (json.dumps(c),), [], []


def naadloos(d):
    """Zet de helften van een vlak dat om een gat heen is gedeeld als één onderdeel bij elkaar: {g: [...], n: 1}.

    Zulke helften raken elkaar op één lijn boven én onder het gat; stenen die naast elkaar liggen maar één keer.
    """
    d = [{**u, 'g': naadloos(u['g'])} if isinstance(u, dict) and 'g' in u else u for u in d]; rand, hoort = {}, list(range(len(d)))
    def baas(i):
        while hoort[i] != i: i = hoort[i]
        return i
    for i, u in enumerate(d):
        if isinstance(u, dict) or u[1] > 2 or u[0] in (7, 8) or len(u[4]) < 8: continue
        q = u[4]; p = [(q[k], q[k+1]) for k in range(0, len(q), 2)]; k = json.dumps([u[:4], u[5:]])
        for a, b in zip(p, p[1:]+p[:1]):
            if a[0] == b[0] and a != b: rand.setdefault((k, a[0], *sorted((a[1], b[1]))), set()).add(i)
    paren = {}
    for (k, x, *_), s in rand.items():
        if len(s) == 2: paren.setdefault((k, x, *sorted(s)), []).append(1)
    for (k, x, i, j), n in paren.items():
        if len(n) > 1: hoort[max(baas(i), baas(j))] = min(baas(i), baas(j))
    bij = {}
    for i, u in enumerate(d): bij.setdefault(baas(i), []).append(u)
    return [v[0] if len(v) == 1 else {'g': v, 'n': 1} for v in bij.values()]


def geheel(u):
    if not isinstance(u, dict): return stand(u)
    if 'm' in u or 'l' in u or 'w' in u: return (json.dumps(u),), [], []
    s, g, r = [], [], []
    for c in u['g']:
        k, a, b = geheel(c); s += k[1:] if k[0] == 'g' else [k]; g += a; r += b
    return ('g', *s, *([('n',)] if u.get('n') else [])), g, r


def gelijk(u, v):
    """De verplaatsing van u naar v als ze verder gelijk zijn, anders None."""
    (s, a, r), (_, b, _) = u, v; d = [0, 0, 0]
    for k in (1, 2):
        w = [y-x for x, y, z in zip(a, b, r) if z == k]
        if w: d[k] = (max(w)+min(w))/2
    if any(abs(y-x-(d[z] if z else 0)) > SPEL for x, y, z in zip(a, b, r)): return None
    for k in ([s] if s[0] != 'g' else s[1:]):
        w = k[3] if len(k) > 3 and k[1] in (0, 1, 2) and isinstance(k[3], int) else 0
        if w:                                                          # helling langs p[0] of p[1]
            as_ = ((1, 2), (0, 2), (1, 0))[k[1]][w-1]
            if as_ and abs(d[as_]) > .05: return None
    return round(d[1], 1), round(d[2], 1)


def pak(l):
    uit, vak = [], {}
    for u in l:
        e = geheel(u)
        if not e[1]: uit.append([u, None]); continue
        for w in vak.setdefault(e[0], []):
            d = gelijk(w[1], e)
            if d is not None: w[0][1] += d; break
        else:
            r = [u, [0, 0]]; uit.append(r); vak[e[0]].append((r, e))
    # Stukken met dezelfde plaatsen staan samen in één herhaling.
    klaar, rij = [], {}
    for u, h in uit:
        if not h or len(h) < 4: klaar.append(u); continue
        k = next((k for k in rij if len(k) == len(h) and all(abs(a-b) < .11 for a, b in zip(k, h))), None)
        if k: rij[k]['l'].append(u)
        else: rij[tuple(h)] = r = {'l': [u], 'h': h}; klaar.append(r)
    return klaar


def kaal(u):
    """Een onderdeel met een matrix als (zelfde onderdeel zonder die matrix, matrix)."""
    g = u['g']; return (g[0] if len(g) == 1 else {k: v for k, v in u.items() if k != 'm'}), tuple(u['m'])


def inpakken(d):
    """Eerst wat ook de hoek om staat, dan wat vaker op een eigen vlak staat, dan wat zich herhaalt."""
    tekst = lambda u: json.dumps(u['g'] if isinstance(u, dict) else [u], separators=(',', ':'))
    los, matrix, bekend, eigen = [], {}, {}, {}
    for u in d:
        if isinstance(u, dict) and 'm' in u and 'w' not in u:
            t = tekst(u); i = bekend.get(t)
            if i: i.append(i.pop(0)); matrix.setdefault(i[-1], []).append(tuple(u['m']))   # om de beurt bij een van de gelijke stukken
            else: w, m = kaal(u); eigen.setdefault((t, u.get('n')), [w, []])[1].append(m)
            continue
        bekend.setdefault(tekst(u), []).append(len(los)); los.append(u)
    om, vlak = {}, {}
    for i, m in matrix.items(): om.setdefault(tuple(m), []).append(los[i])
    for w, m in eigen.values(): vlak.setdefault(tuple(m), []).append(w)
    plat = lambda m: [v for r in m for v in r]; klaar = [{'l': pak(l), 'e': plat(m)} for m, l in om.items()]
    for m, l in vlak.items(): klaar += [{'g': [l[0]], 'm': list(m[0])}] if len(m) == len(l) == 1 else [{'l': pak(l), 'e': plat(m), 'z': 1}]
    return pak([u for i, u in enumerate(los) if i not in matrix])+klaar


def uitpakken(d):
    """Alle onderdelen los, voor het tellen en nakijken."""
    n = 0
    for u in d:
        n += uitpakken(u['l'])*((0 if u.get('z') else len(u.get('h', (0, 0)))//2)+len(u.get('e', ()))//12) if isinstance(u, dict) and 'l' in u else 1
    return n
