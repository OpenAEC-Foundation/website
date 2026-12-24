// Tekeningen als IFCCAD (vorm 0.15, met lagen, blokken, arceringen en tekst). Twee bronnen gebruiken dit bestand:
// de overgetrokken tekeningen uit een boek (boekIfccad) en de aanzichten van een 3D-model (boek3d/aanzicht.js).
(function (g) {
  'use strict';
  const A = 'ifccad::', { PI, hypot, atan2, abs, min, max, round, floor, sqrt } = Math, r3 = v => round(v * 1000) / 1000 || 0;
  const HANDEL = { origin: [0, 0, 0], xAxis: [1, 0, 0], yAxis: [0, 1, 0] };

  // ---- Schrijver ----
  class Tekening {
    constructor(id, naam, maat = 'unitless') { this.id = id; this.naam = naam; this.maat = maat; this.ent = []; this.lagen = []; this.pat = [['Continuous', []]]; this.blokken = []; this.namen = new Set(); this.in = []; this.model = this.in; this.laag('0', .18); }
    // Een laag: naam, lijndikte in mm, streeppatroon (streep, gat, streep, gat) en kleur [r, g, b].
    laag(naam, dik = .25, streep = [], kleur = null) {
      let i = this.lagen.findIndex(l => l.naam === naam); if (i >= 0) return i;
      let p = 0; if (streep.length) { p = this.pat.length; this.pat.push([naam, streep.map((v, k) => r3(k % 2 ? -v : v))]); }
      this.lagen.push({ naam, dik, p, kleur }); return this.lagen.length - 1;
    }
    zet(laag, o) { const pad = `/cad/d1/e${this.ent.length + 1}`; this.ent.push({ path: pad, attributes: { [A + 'entity']: { layer: `/cad/d1/layer/${laag}` }, ...o } }); this.in.push(pad); }
    lijn(laag, p, dicht = false) {
      p = p.map(q => [r3(q[0]), r3(q[1])]);
      if (p.length === 2) this.zet(laag, { [A + 'geom::lineSegment']: { start: [...p[0], 0], end: [...p[1], 0] } });
      else this.zet(laag, { [A + 'geom::placement']: HANDEL, [A + 'geom::planarPolyline']: { closed: dicht, vertices: p } });
    }
    op(c, hoek = 0) { const a = +Math.cos(hoek * PI / 180).toFixed(6), b = +Math.sin(hoek * PI / 180).toFixed(6); return { origin: [r3(c[0]), r3(c[1]), 0], xAxis: [a, b, 0], yAxis: [-b || 0, a, 0] }; }
    cirkel(laag, c, r) { this.zet(laag, { [A + 'geom::placement']: this.op(c), [A + 'geom::circle']: { radius: r3(r) } }); }
    boog(laag, c, r, van, draai) { this.zet(laag, { [A + 'geom::placement']: this.op(c), [A + 'geom::arc']: { radius: r3(r), startParameter: +van.toFixed(6), sweepParameter: +draai.toFixed(6) } }); }
    // Vulling: hoek null is een dicht vlak, anders een arcering met die hoek (graden) en afstand.
    vlak(laag, randen, hoek = null, stap = 1) {
      const fill = hoek === null ? { kind: 'solid' } : { kind: 'linePattern', name: 'Arcering', description: 'Arcering', families: [].concat(hoek).map(h => ({ angle: +(h * PI / 180).toFixed(6), basePoint: [0, 0], dashes: [], offset: [0, r3(stap)] })) };
      const loops = randen.filter(p => p.length > 2).map(p => ({ boundary: { kind: 'polyline', bulges: p.map(() => 0), vertices: p.map(q => [r3(q[0]), r3(q[1])]) } }));
      if (loops.length) this.zet(laag, { [A + 'geom::placement']: HANDEL, [A + 'hatch']: { areaRule: 'normal', fill, joinTolerance: 1e-9, loops } });
    }
    tekst(laag, p, hoogte, tekst, midden = false, breed = 1, hoek = 0) { this.zet(laag, { [A + 'geom::placement']: this.op(p, hoek), [A + 'text']: { content: [{ overline: false, strikeThrough: false, text: tekst, underline: false }], layout: { height: r3(hoogte), horizontal: midden ? 'center' : 'left', kind: 'anchored', vertical: 'baseline', widthFactor: r3(breed) }, style: '/cad/d1/textStyle/0' } }); }
    // Alles wat binnen `bouw` getekend wordt, komt in een blok met die naam; het blok staat op zijn eigen plaats.
    blok(naam, bouw, laag = 0) {
      let n = naam, k = 1; while (this.namen.has(n)) n = `${naam} (${++k})`; this.namen.add(n);
      const buiten = this.in, b = { naam: n, kids: [] }; this.in = b.kids; bouw(); this.in = buiten; if (!b.kids.length) return;
      this.blokken.push(b); this.zet(laag, { [A + 'blockInstance']: { definition: `/cad/d1/block/${this.blokken.length}`, transform: { placement: HANDEL } } }); this.ent[this.ent.length - 1].children = {};
    }
    json(kader) {
      const D = '/cad/d1', rij = k => Object.fromEntries(k.map((p, i) => [i, p])), kids = { model: D + '/layout/1', modelWindow1: D + '/modelWindow/1', textStyle0: D + '/textStyle/0' };
      this.lagen.forEach((_, i) => { kids['layer' + i] = `${D}/layer/${i}`; }); this.pat.forEach((_, i) => { kids['linePattern' + i] = `${D}/linePattern/${i}`; }); this.blokken.forEach((_, i) => { kids['block' + (i + 1)] = `${D}/block/${i + 1}`; });
      const [x0, y0, x1, y1] = kader, raster = { adaptive: false, beyondLimits: false, enabled: false, followsWorkplane: false, majorLineFrequency: 5, spacing: [10, 10], style: 'Lines', subdivision: false };
      const data = [
        { path: D, children: kids, attributes: { [A + 'drawing']: { attributeVisibility: 'Normal', lengthUnit: this.maat, modelWindows: [D + '/modelWindow/1'], nextAnnotationScaleId: 1, nextBlockId: this.blokken.length + 1, nextDimensionStyleId: 1, nextEntityId: this.ent.length + 1, nextExternalSourceId: 1, nextIfcViewId: 1, nextIfcXrefDefinitionId: 1, nextLayerId: this.lagen.length, nextLayoutId: 2, nextLinePatternId: this.pat.length, nextModelWindowId: 2, nextMultiLeaderStyleId: 1, nextTextStyleId: 1, nextUcsId: 1, profileVersion: '0.15.0' }, [A + 'drawingWorkspace']: { activeLayout: D + '/layout/1', currentLayer: D + '/layer/0' }, [A + 'modelViewState']: { activeModelWindow: D + '/modelWindow/1' } } },
        { path: D + '/textStyle/0', attributes: { [A + 'textStyle']: { font: { cadFontName: 'Arial' }, name: 'Tekst' } } },
        { path: D + '/modelWindow/1', attributes: { [A + 'modelWindow']: { aspectRatio: 1.5, grid: raster, rectangle: [0, 0, 1, 1], renderMode: 'TwoDimensional', snap: { angle: 0, base: [0, 0], enabled: false, isometricPlane: 'Top', spacing: [10, 10], style: 'Rectangular' }, storedUcs: { kind: 'World' }, useStoredUcs: false, view: { backClip: { mode: 'Disabled' }, center: [r3((x0 + x1) / 2), r3((y0 + y1) / 2)], direction: [0, 0, 1], frontClip: { mode: 'Disabled' }, height: r3(max(y1 - y0, (x1 - x0) / 1.5) * 1.1), projection: 'Orthographic', target: [0, 0, 0], twist: 0 } } } },
        { path: D + '/layout/1', children: rij(this.model), attributes: { [A + 'layout']: { kind: 'Model', tabIndex: 0 } } },
        ...this.pat.map(([name, pattern], i) => ({ path: `${D}/linePattern/${i}`, attributes: { [A + 'linePattern']: { name, pattern } } })),
        ...this.lagen.map((l, i) => ({ path: `${D}/layer/${i}`, attributes: { [A + 'layer']: { appearance: { color: l.kleur ? { rgb: l.kleur } : { kind: 'Foreground' }, linePattern: `${D}/linePattern/${l.p}`, lineWeight: l.dik }, name: l.naam } } })),
        ...this.blokken.map((b, i) => ({ path: `${D}/block/${i + 1}`, children: rij(b.kids), attributes: { [A + 'blockDefinition']: { basePoint: [0, 0, 0], insertionUnit: this.maat, name: b.naam } } })),
        ...this.ent];
      return JSON.stringify({ header: { id: this.id, ifcxVersion: 'ifcx_alpha', dataVersion: '0.1.0', author: 'OpenAEC Foundation', timestamp: '2026-12-24T00:00:00Z' }, imports: [{ uri: 'urn:example:ifccad:0.15.0' }], schemas: {}, data });
    }
  }

  // ---- SVG lezen ----
  const attrs = s => Object.fromEntries([...s.matchAll(/([\w:-]+)="([^"]*)"/g)].map(m => [m[1], m[2]]));
  // Deelpaden: { p: punten, dicht, bogen: [[van, naar, straal, groot, draai]] }
  function paden(d) {
    const t = d.match(/[a-zA-Z]|-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?/g) || [], uit = []; let i = 0, c = '', x = 0, y = 0, n = null;
    const num = () => +t[i++];
    while (i < t.length) {
      if (/[a-zA-Z]/.test(t[i])) c = t[i++];
      const rel = c === c.toLowerCase(), X = v => (rel ? x : 0) + v, Y = v => (rel ? y : 0) + v;
      switch (c.toUpperCase()) {
        case 'M': { const a = X(num()), b = Y(num()); x = a; y = b; n = { p: [[x, y]], dicht: false, bogen: [] }; uit.push(n); c = rel ? 'l' : 'L'; break; }
        case 'L': { const a = X(num()), b = Y(num()); x = a; y = b; n.p.push([x, y]); break; }
        case 'H': x = X(num()); n.p.push([x, y]); break;
        case 'V': y = Y(num()); n.p.push([x, y]); break;
        case 'A': { const s = num(); num(); num(); const groot = num(), draai = num(), van = [x, y], a = X(num()), b = Y(num()); x = a; y = b; n.bogen.push([van, [x, y], s, groot, draai]); n.p.push([x, y]); break; }
        case 'Z': n.dicht = true; [x, y] = n.p[0]; if (i < t.length && !/[a-zA-Z]/.test(t[i])) i = t.length; break;
        default: throw Error('Onbekend padteken ' + c);
      }
    }
    return uit;
  }
  // Middelpunt, straal, beginhoek en draaiing van een boog tussen twee punten.
  function boog([[x0, y0], [x1, y1], s, groot, draai]) {
    const dx = (x1 - x0) / 2, dy = (y1 - y0) / 2, h = hypot(dx, dy); if (!h) return null; const r = max(s, h), k = sqrt(max(0, r * r - h * h)) / h * (groot === draai ? -1 : 1);
    const cx = (x0 + x1) / 2 - dy * k, cy = (y0 + y1) / 2 + dx * k, a = atan2(y0 - cy, x0 - cx), T = 2 * PI; let w = atan2(y1 - cy, x1 - cx) - a;
    w = draai ? (w % T + T) % T : -((-w % T + T) % T);
    return { c: [cx, cy], r, a, w };
  }
  // Opeenvolgende stukken van dezelfde boog worden er een.
  function samen(l) {
    const uit = []; for (const b of l.map(boog)) { if (!b) continue; const v = uit[uit.length - 1]; if (v && abs(v.r - b.r) < .5 && hypot(v.c[0] - b.c[0], v.c[1] - b.c[1]) < 1.5 && v.w * b.w > 0 && abs(v.w + b.w) < 6.2) v.w += b.w; else uit.push(b); } return uit;
  }

  // ---- Lijnen netjes maken: bijna rechte lijnen recht, hoeken precies op elkaar, en wat aansluit wordt een vorm ----
  function netjes(L) {
    for (const s of L) { const dx = s[1][0] - s[0][0], dy = s[1][1] - s[0][1]; s.h = abs(dy) < .012 * abs(dx); s.v = abs(dx) < .012 * abs(dy); if (s.h) s[0][1] = s[1][1] = (s[0][1] + s[1][1]) / 2; if (s.v) s[0][0] = s[1][0] = (s[0][0] + s[1][0]) / 2; }
    const M = 2.2, vak = new Map(), knopen = [];
    const vind = p => { const X = floor(p[0] / M), Y = floor(p[1] / M); let best = null, d = M; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const k of vak.get((X + i) + ',' + (Y + j)) || []) { const e = hypot(k.p[0] - p[0], k.p[1] - p[1]); if (e < d) { d = e; best = k; } } return best; };
    for (const s of L) s.k = [0, 1].map(e => { let k = vind(s[e]); if (!k) { k = { p: [...s[e]], x: [], y: [], s: [] }; const n = floor(s[e][0] / M) + ',' + floor(s[e][1] / M); vak.has(n) ? vak.get(n).push(k) : vak.set(n, [k]); knopen.push(k); } if (s.v) k.x.push(s[e][0]); if (s.h) k.y.push(s[e][1]); k.s.push(s); return k; });
    const gem = l => l.reduce((a, b) => a + b, 0) / l.length;
    // Een lijn die recht is, blijft recht: verschuif in een hoek alleen naar de lijnen die de maat bepalen.
    for (const k of knopen) { if (k.x.length) k.p[0] = gem(k.x); if (k.y.length) k.p[1] = gem(k.y); }
    for (const s of L) { if (s.h) { const y = (s.k[0].p[1] + s.k[1].p[1]) / 2; s.k[0].p[1] = s.k[1].p[1] = y; } if (s.v) { const x = (s.k[0].p[0] + s.k[1].p[0]) / 2; s.k[0].p[0] = s.k[1].p[0] = x; } }
    const uit = [], klaar = new Set(), graad = k => k.s.length, loop = (s, k) => { const p = []; while (true) { const n = graad(k) === 2 && k.s.find(q => q !== s && !klaar.has(q)); if (!n) return p; klaar.add(n); k = n.k[0] === k ? n.k[1] : n.k[0]; s = n; p.push(k); } };
    for (const s of L) {
      if (klaar.has(s)) continue; klaar.add(s); if (s.k[0] === s.k[1]) continue;
      const voor = loop(s, s.k[1]); let k = [s.k[0], s.k[1], ...voor]; const dicht = k.length > 3 && k[k.length - 1] === k[0]; if (dicht) k.pop(); else k = [...loop(s, s.k[0]).reverse(), ...k];
      uit.push([k.map(q => q.p), dicht]);
    }
    return uit;
  }

  // ---- Aanzichten: stukken tekening met wit ertussen ----
  const SOORT = [[/bovenaanz|plattegr|platte\s*grond/i, 'Bovenaanzicht'], [/zijaanz/i, 'Zijaanzicht'], [/vooraanz|voorgevel/i, 'Vooraanzicht'], [/aanzicht|gevel/i, 'Aanzicht'], [/langsdoorsn/i, 'Langsdoorsnede'], [/dwarsdoorsn/i, 'Dwarsdoorsnede'], [/doorsn/i, 'Doorsnede'], [/detail/i, 'Detail']];
  function groepen(items, W, H) {
    const c = min(9, max(4, hypot(W, H) * .011)), nx = Math.ceil(W / c) + 3, ny = Math.ceil(H / c) + 3, vak = new Int32Array(nx * ny).fill(-1), ouder = items.map((_, i) => i), top = i => { while (ouder[i] !== i) i = ouder[i] = ouder[ouder[i]]; return i; };
    const raak = (i, x, y) => { const X = min(nx - 2, max(1, floor(x / c) + 1)), Y = min(ny - 2, max(1, floor(y / c) + 1)); if (vak[Y * nx + X] < 0) vak[Y * nx + X] = i; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const q = vak[(Y + b) * nx + X + a]; if (q >= 0) ouder[top(i)] = top(q); } };
    // Letters en vlekjes verbinden geen aanzichten: die worden er later bij gezocht.
    items.forEach((it, i) => { if (it.lengte) for (const p of it.spoor) for (let k = 0; k + 1 < p.length || k === 0 && p.length === 1; k++) { const a = p[k], b = p[k + 1] || a, n = Math.ceil(hypot(b[0] - a[0], b[1] - a[1]) / c * 1.5) || 1; for (let j = 0; j <= n; j++) raak(i, a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n); } });
    const per = new Map(); items.forEach((it, i) => { const t = top(i); if (!per.has(t)) per.set(t, { items: [], b: [1e9, 1e9, -1e9, -1e9], lengte: 0 }); const v = per.get(t); v.items.push(it); for (const p of it.spoor) for (const [x, y] of p) { v.b[0] = min(v.b[0], x); v.b[1] = min(v.b[1], y); v.b[2] = max(v.b[2], x); v.b[3] = max(v.b[3], y); } v.lengte += it.lengte || 0; });
    const alle = [...per.values()], groot = alle.filter(v => v.lengte > .35 * hypot(W, H) && min(v.b[2] - v.b[0], v.b[3] - v.b[1]) > .05 * min(W, H)); if (!groot.length) return [{ items, b: [0, 0, W, H], los: true }];
    // Kleine stukken (letters, losse streepjes) horen bij het aanzicht ernaast.
    const ver = (v, b) => hypot(max(0, b[0] - v.b[2], v.b[0] - b[2]), max(0, b[1] - v.b[3], v.b[1] - b[3]));
    for (const v of alle) if (!groot.includes(v)) groot.reduce((a, q) => ver(q, v.b) < ver(a, v.b) ? q : a).items.push(...v.items);
    return groot.sort((a, b) => abs(a.b[1] - b.b[1]) > .15 * H ? a.b[1] - b.b[1] : a.b[0] - b.b[0]);
  }
  function soort(v, woorden) {
    const bij = woorden.filter(w => w[1] > v.b[0] - 12 && w[1] < v.b[2] + 12 && w[2] > v.b[1] - 30 && w[2] < v.b[3] + 45).map(w => w[0]).join(' '); for (const [re, n] of SOORT) if (re.test(bij)) return n;
    let schuin = [0, 0], recht = 0; for (const it of v.items) if (it.lijn) { const [a, b] = it.lijn, l = hypot(b[0] - a[0], b[1] - a[1]), h = atan2(b[1] - a[1], b[0] - a[0]) * 180 / PI, q = (h + 180) % 180; if (q > 14 && q < 42) schuin[0] += l; else if (q > 138 && q < 166) schuin[1] += l; else if (q < 2 || q > 178) recht += l; }
    if (min(...schuin) > .5 * recht && min(...schuin) > 0) return 'Isometrie';
    return v.items.some(i => i.arcering) ? 'Doorsnede' : 'Aanzicht';
  }

  // Tekent alles, met een blok per aanzicht.
  function samenstel(T, items, W, H, woorden) {
    const V = groepen(items, W, H), teller = {}, namen = V.map(v => soort(v, woorden)), aantal = n => namen.filter(q => q === n).length;
    // Een volle plaat heeft duizenden letters en vlekjes: die gaan dan per handvol in een arcering, anders wordt het bestand traag.
    const pak = items.filter(q => q.inkt).length > 1200 ? 60 : 1;
    const teken = l => { let hoop = []; const leeg = () => { if (hoop.length) T.vlak(T.laag('Schrift en detail', .13), hoop.flat()); hoop = []; }; for (const q of l) if (pak > 1 && q.inkt) { hoop.push(q.inkt); if (hoop.length === pak) leeg(); } else q.zet(); leeg(); };
    V.forEach((v, i) => { const n = namen[i], naam = aantal(n) > 1 ? `${n} ${teller[n] = (teller[n] || 0) + 1}` : n; if (V.length > 1) T.blok(naam, () => teken(v.items)); else teken(v.items); });
  }

  // Een overgetrokken tekening omzetten. woorden: [[woord, x, y, breedte, hoogte], ...], herkende tekst in de tekening.
  g.boekIfccad = function (svg, boek, naam, woorden = []) {
    const [, , W, H] = (svg.match(/viewBox="([^"]*)"/) || [])[1].split(/\s+/).map(Number), Y = p => [p[0], H - p[1]], titel = (svg.match(/<title>([^<]*)/) || [])[1] || naam, T = new Tekening(`urn:openaec:boeken:${boek}:${naam}`, titel);
    // Een herkend woord telt alleen als de inkt er ook staat; die letters worden dan echte tekst.
    woorden = woorden.map(w => Object.assign([...w], { inkt: [] }));
    const hatch = {}, items = [], los = new Map();
    for (const m of svg.matchAll(/<pattern ([^>]*)>/g)) { const a = attrs(m[1]); hatch[a.id] = { hoek: -((a.patternTransform || '').match(/-?[\d.]+/) || [0])[0], stap: +a.height }; }
    const doel = svg.replace(/<defs>[\s\S]*?<\/defs>/g, ''); let groep = ''; const stapel = [], lang = p => p.reduce((s, q, i) => i ? s + hypot(q[0] - p[i - 1][0], q[1] - p[i - 1][1]) : 0, 0);
    const lijnlaag = a => { const d = +(a['stroke-width'] || 1), s = (a['stroke-dasharray'] || '').split(/[\s,]+/).filter(Boolean).map(Number); return s.length > 2 ? ['Hartlijn', .18, s] : s.length ? ['Verborgen lijn', .18, s] : d > 2 ? ['Contour zwaar', .5, []] : d > 1.3 ? ['Contour', .35, []] : ['Lijn', .25, []]; };
    for (const m of doel.matchAll(/<(\/?)(g|path|circle)\b([^>]*?)(\/?)>/g)) {
      if (m[2] === 'g') { if (m[1]) groep = stapel.pop() || ''; else { stapel.push(groep); groep = attrs(m[3]).id || groep; } continue; }
      const a = attrs(m[3]), wat = a.id || groep, L = lijnlaag(a);
      if (m[2] === 'circle') { const c = [+a.cx, +a.cy], r = +a.r; items.push({ lengte: 6 * r, spoor: [Array.from({ length: 13 }, (_, i) => [c[0] + r * Math.cos(i * PI / 6), c[1] + r * Math.sin(i * PI / 6)])], zet: () => T.cirkel(T.laag(...L), Y(c), r) }); continue; }
      if (!a.d) continue; const ps = paden(a.d), pat = (a.fill || '').match(/^url\(#([^)]+)\)/);
      if (pat) { const h = hatch[pat[1]] || { hoek: 45, stap: 8 }; for (const p of nest(ps.map(q => q.p))) items.push({ arcering: true, lengte: lang(p[0]) / 3, spoor: p.map(q => [...q, q[0]]), zet: () => T.vlak(T.laag('Arcering', .13), p.map(q => q.map(Y)), h.hoek, h.stap) }); }
      else if (wat === 'inkt' || wat === 'vlak' && a.fill !== 'none' || wat === 'arcering') {
        for (const p of nest(ps.map(q => q.p))) {
          const x = p[0].map(q => q[0]), y = p[0].map(q => q[1]), b = [min(...x), min(...y), max(...x), max(...y)], w = woorden.find(w => !w[5] && (b[0] + b[2]) / 2 > w[1] - 1 && (b[0] + b[2]) / 2 < w[1] + w[3] + 1 && (b[1] + b[3]) / 2 > w[2] - 2 && (b[1] + b[3]) / 2 < w[2] + w[4] + 2 && b[3] - b[1] < w[4] * 1.4);
          const it = { lengte: 0, spoor: p.map(q => [...q, q[0]]), inkt: wat !== 'vlak' && p.map(q => q.map(Y)), zet: () => T.vlak(T.laag(wat === 'vlak' ? 'Gevuld vlak' : 'Schrift en detail', .13), p.map(q => q.map(Y))) }; w ? w.inkt.push([it, b]) : items.push(it);
        }
      }
      if (wat === 'inkt' || pat && !a.stroke || wat === 'arcering' || wat === 'vlak') continue;
      for (const p of ps) {
        for (const b of samen(p.bogen)) items.push({ lengte: b.r * abs(b.w), spoor: [Array.from({ length: 9 }, (_, i) => [b.c[0] + b.r * Math.cos(b.a + b.w * i / 8), b.c[1] + b.r * Math.sin(b.a + b.w * i / 8)])], zet: () => T.boog(T.laag(...L), Y(b.c), b.r, -b.a, -b.w) });
        if (p.bogen.length || p.p.length < 2) continue;
        if (p.p.length === 2) { const k = L.join('|'); if (!los.has(k)) los.set(k, { L, s: [] }); los.get(k).s.push([[...p.p[0]], [...p.p[1]]]); }
        else items.push({ lengte: lang(p.p), spoor: [p.p], zet: () => T.lijn(T.laag(...L), p.p.map(Y), p.dicht) });
      }
    }
    woorden = woorden.filter(w => { if (w[5] || w.inkt.length >= .4 * w[0].length && w.inkt.reduce((n, [, b]) => n + b[2] - b[0], 0) > .5 * w[3]) return true; items.push(...w.inkt.map(q => q[0])); return false; });
    for (const { L, s } of los.values()) for (const [p, dicht] of L[2].length ? s.map(q => [q, false]) : netjes(s)) items.push({ lijn: p.length === 2 && p, lengte: lang(p), spoor: [dicht ? [...p, p[0]] : p], zet: () => T.lijn(T.laag(...L), p.map(Y), dicht) });
    for (const w of woorden) {
      // Uit de hoogte van het woord volgt de hoogte van een hoofdletter; staarten hangen onder de regel.
      const [t, x, y, b, h, los] = w, staart = !los && /[gjpqyQ]/.test(t), hoog = /[A-Zbdfhklt\u00c0-\u00dd]/.test(t), kap = h / ((los || hoog ? 1 : .74) + (staart ? .28 : 0)), breed = [...t].reduce((n, c) => n + (/[iljtfrI]/.test(c) ? .42 : /[mwMW]/.test(c) ? 1.16 : /[A-Z]/.test(c) ? .95 : .76), 0) * kap;
      items.push({ lengte: 0, spoor: [[[x, y], [x + b, y + h]]], zet: () => T.tekst(T.laag('Tekst', .13), Y([x, y + h - (staart ? .28 * kap : 0)]), kap, t, false, min(1.6, max(.5, b / breed))) });
    }
    samenstel(T, items, W, H, woorden);
    return T.json([0, 0, W, H]);
  };
  // Losse vlakken uit een pad halen, ieder met zijn eigen gaten.
  function nest(ps) {
    ps = ps.filter(p => p.length > 2); const kader = ps.map(p => { const x = p.map(q => q[0]), y = p.map(q => q[1]); return [min(...x), min(...y), max(...x), max(...y)]; }), binnen = (q, p) => { let u = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if (p[i][1] > q[1] !== p[j][1] > q[1] && q[0] < (p[j][0] - p[i][0]) * (q[1] - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) u = !u; return u; };
    // Alleen vormen waarvan het kader om dit kader heen ligt hoeven getest te worden.
    const op = kader.map((_, i) => i).sort((a, b) => kader[a][0] - kader[b][0]), om = ps.map(() => []), uit = new Map();
    op.forEach((i, n) => { const [a, b, c, d] = kader[i]; for (let q = 0; q < op.length; q++) { const j = op[q], k = kader[j]; if (k[0] > a) break; if (q !== n && k[2] >= c && k[1] <= b && k[3] >= d && binnen(ps[i][0], ps[j])) om[i].push(j); } });
    ps.forEach((p, i) => { if (om[i].length % 2 === 0) uit.set(i, [p]); });
    ps.forEach((p, i) => { if (om[i].length % 2) { const o = om[i].filter(j => uit.has(j)).sort((a, b) => om[b].length - om[a].length)[0]; (uit.get(o) || uit.set(i, []).get(i)).push(p); } });
    return [...uit.values()].filter(l => l.length);
  }
  Object.assign(g.boekIfccad, { Tekening, samenstel });
  // Herkende woorden in de tekeningen van een boek, per tekening.
  const taal = new Map(), woorden = (root, boek, stempel) => { if (!taal.has(boek)) taal.set(boek, fetch(root + 'woorden/' + boek + '.json' + stempel).then(r => r.ok ? r.json() : {}).catch(() => ({}))); return taal.get(boek); };
  const opslaan = (blob, naam) => { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = naam; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); };
  // Een tekening ophalen, omzetten en als bestand aanbieden.
  g.boekIfccad.bewaar = async (root, boek, file, stempel = '', map = boek + '/') => {
    const w = await woorden(root, boek, stempel);
    const naam = file.replace(/\.svg$/, ''), r = await fetch(root + 'figuren/' + map + encodeURIComponent(file) + stempel); if (!r.ok) throw Error(r.status);
    opslaan(new Blob([g.boekIfccad(await r.text(), boek, naam, w[naam])], { type: 'application/json' }), boek + '-' + naam + '.ifccad');
  };
  // Alle tekeningen van een boek in een ZIP: van iedere tekening de SVG en het IFCCAD-bestand.
  // Een tekening die met de hand is nagetekend heeft een eigen IFCCAD-bestand; dat gaat voor.
  const TABEL = Uint32Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  const crc = b => { let c = 0xFFFFFFFF; for (let i = 0; i < b.length; i++) c = TABEL[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
  const pers = async b => new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer());
  g.boekIfccad.zip = async (root, boek, files, eigen = [], stempel = '', stap = () => {}) => {
    const w = await woorden(root, boek, stempel), enc = new TextEncoder(), delen = [], mid = []; let at = 0, maat = 0, klaar = 0, i = 0;
    const zet = async (naam, tekst) => {
      const b = enc.encode(tekst), sum = crc(b), z = await pers(b), n = enc.encode(naam), kop = new DataView(new ArrayBuffer(30)), c = new DataView(new ArrayBuffer(46));
      for (const [v, o] of [[kop, 4], [c, 6]]) { v.setUint16(o, 20, true); v.setUint16(o + 2, 0x0800, true); v.setUint16(o + 4, 8, true); v.setUint16(o + 8, 0x21, true); v.setUint32(o + 10, sum, true); v.setUint32(o + 14, z.length, true); v.setUint32(o + 18, b.length, true); v.setUint16(o + 22, n.length, true); }
      kop.setUint32(0, 0x04034b50, true); c.setUint32(0, 0x02014b50, true); c.setUint16(4, 20, true); c.setUint32(42, at, true);
      delen.push(kop.buffer, n, z); mid.push(c.buffer, n); at += 30 + n.length + z.length; maat += 46 + n.length;
    };
    const haal = async pad => { const r = await fetch(root + 'figuren/' + boek + '/' + encodeURIComponent(pad) + stempel); if (!r.ok) throw Error(pad + ' ' + r.status); return r.text(); };
    const werk = async () => { while (i < files.length) { const f = files[i++], naam = f.replace(/\.svg$/, ''), svg = await haal(f), cad = eigen.includes(f) ? await haal(naam + '.ifccad') : g.boekIfccad(svg, boek, naam, w[naam]); await zet('svg/' + f, svg); await zet('ifccad/' + naam + '.ifccad', cad); stap(++klaar, files.length); } };
    await Promise.all(Array.from({ length: 6 }, werk));
    const eind = new DataView(new ArrayBuffer(22)); eind.setUint32(0, 0x06054b50, true); eind.setUint16(8, files.length * 2, true); eind.setUint16(10, files.length * 2, true); eind.setUint32(12, maat, true); eind.setUint32(16, at, true);
    return new Blob([...delen, ...mid, eind.buffer], { type: 'application/zip' });
  };
  g.boekIfccad.opslaan = opslaan;
  if (typeof module !== 'undefined') module.exports = g.boekIfccad;
})(typeof window !== 'undefined' ? window : globalThis);
