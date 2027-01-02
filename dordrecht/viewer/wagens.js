// De wagens waar je zelf in kunt rijden, en de hulpdiensten in het gewone verkeer. Modellen: bouw/wagens.py (elektrische auto, politie, brandweer) en bouw/auto.py (de rest).
// Alles is verzonnen verkeer: de politie- en brandweerwagens rijden zomaar rond en staan los van echte meldingen of uitrukken.
import { inEen, tekenFietser } from './fietser.js?v=304600';
const { min, max, abs, cos, sin, round, hypot, PI } = Math, TAU = 2 * PI;
const kl = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
// L, B, H in meters; max en snel in m/s; trek en rem in m/s²; gewicht telt mee bij een botsing; net is de naam van het model; d, el en z: hoe de camera erachter hangt
export const WAGENS = [
  { id: 'ioniq', naam: 'Elektrische auto', net: 'ioniq', k: kl('#e9eaea'), L: 4.64, B: 1.89, H: 1.6, as: 3, max: 14, snel: 33, trek: 6, rem: 11, stuur: .6, gewicht: 2, d: 8.6, el: 13, z: 1.3 },
  { id: 'hatch', naam: 'Kleine gezinsauto', net: 'auto0', k: kl('#a3201c'), L: 4.05, B: 1.76, H: 1.45, as: 2.55, max: 14, snel: 27, trek: 4.3, rem: 10, stuur: .6, gewicht: 1.2, d: 8.6, el: 13, z: 1.25 },
  { id: 'stad', naam: 'Stadsauto', net: 'auto3', k: kl('#3f86a8'), L: 3.6, B: 1.64, H: 1.5, as: 2.4, max: 14, snel: 24, trek: 3.8, rem: 10, stuur: .66, gewicht: 1, d: 8.2, el: 13, z: 1.25 },
  { id: 'suv', naam: 'Hoge gezinsauto', net: 'auto2', k: kl('#4a5157'), L: 4.5, B: 1.86, H: 1.66, as: 2.68, max: 14, snel: 28, trek: 4.2, rem: 10, stuur: .58, gewicht: 1.7, d: 9, el: 13, z: 1.35 },
  { id: 'bestel', naam: 'Bestelauto', net: 'bestel', k: kl('#e4e4e0'), L: 5.4, B: 2, H: 2.4, as: 3.4, max: 13, snel: 25, trek: 3.2, rem: 8.5, stuur: .6, gewicht: 2.4, d: 11, el: 14, z: 1.7 },
  { id: 'politie', naam: 'Politieauto', net: 'politie', k: kl('#ececea'), L: 4.65, B: 1.83, H: 1.58, as: 2.73, max: 14, snel: 34, trek: 5.4, rem: 11, stuur: .6, gewicht: 1.8, d: 9, el: 13, z: 1.35, zwaai: [[-.02, .4, 1.54], [-.02, -.4, 1.54]] },
  { id: 'brandweer', naam: 'Brandweerwagen', net: 'brandweer', k: kl('#b3100d'), L: 8.1, B: 2.5, H: 3.28, as: 4.35, max: 12, snel: 23, trek: 2.4, rem: 7, stuur: .66, gewicht: 14, d: 15.5, el: 14, z: 2.2, zwaai: [[3.27, .72, 2.9], [3.27, -.72, 2.9], [-3.8, 1.02, 3.12], [-3.8, -1.02, 3.12], [4.1, .98, 1.05], [4.1, -.98, 1.05]] },
];
export const wagenVan = id => WAGENS.find(w => w.id === id) || WAGENS[0];
export const volgende = (id, n = 1) => WAGENS[((WAGENS.findIndex(w => w.id === id) + n) % WAGENS.length + WAGENS.length) % WAGENS.length].id;
// ---- voor stadsverkeer.js ----
// lengte, breedte, afstand neus tot vooras, wielbasis, wielstraal: dezelfde volgorde als MAAT in stadsverkeer.js
export const MAAT_HULP = { politie: [4.65, 1.83, .9, 2.73, .325], brandweer: [8.1, 2.5, 1.3, 4.35, .5] };
// kiest soms een hulpdienst voor een nieuwe auto in het verkeer (verzonnen): u = toevalsgetal 0..1, k = wegsoort. Een brandweerwagen niet op een smal woonerf
export const kiesHulp = (u, k) => u < .009 ? 'politie' : u < .013 && k < 7 ? 'brandweer' : null;

// zwaailicht: links en rechts om de beurt, rustig, iets minder dan een keer per seconde; bij 'minder beweging' blijft het uit
export const zwaai = (t, kant, rustig = false) => rustig ? 0 : max(0, sin(t * TAU * .8 + (kant > 0 ? 0 : PI))) ** 2;
// rijdt deze auto met zwaailicht? Een deel van de hulpdiensten in het verkeer doet dat, steeds dezelfde wagen
export const metZwaai = nr => nr % 3 === 0;

// ---- modellen laden: materialen staan in voertuig.bin en worden op naam gezocht ----
const zetNet = (G, naam, pt, ix, los, r = 0) => { const n = { vb: G.buffer(pt), ib: G.buffer(ix, G.gl.ELEMENT_ARRAY_BUFFER), t: ix.length, los }; G.V[naam] = n; if (r) G.V[naam + '_r'] = { ...n, t: r }; };
const punten = ({ B }, g, mat, lees16) => { const x = g.p.map(p => lees16(B, p, g.n)), m = lees16(B, g.m, g.n), d = new DataView(new ArrayBuffer(g.n * 12)); for (let i = 0, o = 0; i < g.n; i++, o += 12) { for (let k = 0; k < 3; k++) { d.setUint16(o + 2 * k, x[k][i], true); d.setUint8(o + 8 + k, B[g.no[k] + i]); } d.setUint16(o + 6, mat(m[i]), true); } return d.buffer; };
// een los wiel uit een as met twee wielen, om zijn eigen midden: voorwielen die meesturen
export const halfWiel = (g, pt, ix) => { const d = new DataView(pt), [x0, y0, z0, s] = g.los, y = i => y0 + d.getUint16(i * 12 + 2, true) * s, uit = []; for (let i = 0; i < ix.length; i += 3) if (y(ix[i]) > 0 && y(ix[i + 1]) > 0 && y(ix[i + 2]) > 0) uit.push(ix[i], ix[i + 1], ix[i + 2]); let lo = 9, hi = -9; for (const i of uit) { const v = y(i); lo = min(lo, v); hi = max(hi, v); } const m = (lo + hi) / 2; return { ix: Uint32Array.from(uit), los: [x0, y0 - m, z0, s], spoor: m }; };
export const AS = {}; // per model [voorwiel x, achterwiel x, straal]
export const SPOOR = {}; // per model de halve afstand tussen de voorwielen
export const laadWagens = (G, M) => G.wagens ||= (async () => {
  const v = '?v=' + (import.meta.url.split('?v=')[1] || '1'), D = await G.haal(G.map + 'stad/verkeer/wagens.bin' + v), nr = D.kop.mat.map(m => { const i = G.MI(m.n); return i < 0 ? G.MI('a_kunststof') : i; }), { voer, MV } = M.bron();
  Object.assign(AS, voer.kop.as, D.kop.as);
  for (const [bron, mat, namen] of [[D, m => nr[m], Object.keys(D.kop.net)], [voer, m => m + MV, Object.keys(voer.kop.as).map(n => n + '_w')]]) for (const n of namen) { const g = bron.kop.net[n], pt = punten(bron, g, mat, G.lees16), ix = G.lees32(bron.B, g.i, g.t), los = [...g.lo, g.s]; if (bron === D) zetNet(G, n, pt, ix, los, g.r); if (n.endsWith('_w')) { const h = halfWiel({ los }, pt, ix), k = n.slice(0, -2); SPOOR[k] = h.spoor; zetNet(G, k + '_v', pt, h.ix, h.los); } }
  return WAGENS; })().catch(e => { console.warn('wagens', e); return null; });

// een wagen tekenen: romp met draaiende wielen, en voorwielen die meesturen als s (stuurhoek in radialen) gegeven is
export const tekenWagen = (net, q, k, zet, { weg = 0, s = null, bestuurder = true, kantel = 0 } = {}) => {
  const as = AS[net], co = cos(q.h), si = sin(q.h), p = q.p || 0, cp = cos(p), sp = sin(p); if (!as) return; zet(net + '_r', q.x, q.y, q.z, q.h, k, inEen(p, kantel) + (bestuurder ? 100 : 0));
  const rol = -(weg / as[2]) % TAU, plek = (u, y) => { const X = u * cp - as[2] * sp; return [q.x + co * X - si * y, q.y + si * X + co * y, q.z + u * sp + as[2] * cp]; };
  if (s === null || SPOOR[net] === undefined) zet(net + '_w', ...plek(as[0], 0), q.h, k, p + rol); else { zet(net + '_v', ...plek(as[0], SPOOR[net]), q.h + s, k, rol); zet(net + '_v', ...plek(as[0], -SPOOR[net]), q.h + s + PI, k, -rol); }
  zet(net + '_w', ...plek(as[1], 0), q.h, k, p + rol); };
// zwaailichten als lampjes: push(x, y, z, kleur, sterkte, maat)
export const zwaailampen = (w, q, t, push, rustig = false, dag = false) => { if (!w.zwaai) return; const c = cos(q.h), s = sin(q.h); for (const [x, y, z] of w.zwaai) { const a = zwaai(t, y, rustig); if (a > .02) push(q.x + c * x - s * y, q.y + s * x + c * y, q.z + z + x * sin(q.p || 0), [.12, .3, 1], a * (dag ? .8 : 1.1), (dag ? .5 : .95) * (.6 + .4 * a)); } };
// een politie- of brandweerwagen in het verkeer; geeft false als c iets anders is. lamp(x, y, z, r, g, b, sterkte, maat)
export const tekenHulp = (c, w, zet, lamp, { t = 0, avond = 0, klein = false, rustig = false } = {}) => {
  const W = MAAT_HULP[c.t] && wagenVan(c.t); if (!W) return false; const q = { x: c.x, y: c.y, z: c.z, h: c.h, p: c.hel };
  if (!AS[W.net]) zet(c.t === 'politie' ? 'auto1_m' : 'bestel_m', c.x, c.y, c.z, c.h, W.k, c.hel + 100); else if (w < (klein ? 25 : 60)) tekenWagen(W.net, q, W.k, zet, { weg: c.weg }); else if (w < (klein ? 160 : 480)) zet(W.net + '_m', c.x, c.y, c.z, c.h, W.k, c.hel + 100); else zet('verauto', c.x, c.y, c.z, c.h, W.k, c.hel);
  if (w < 900 && metZwaai(c.i)) zwaailampen(W, q, t, (x, y, z, k, a, m) => lamp(x, y, z, ...k, a, m), rustig, avond < .05); return true; };

// ---- voor stadsrijden.js: de garage ----
// S = SOORT.auto uit stadsrijden.js: bij een andere wagen komen maten (L, B, H, voor, breed, as), rijgedrag en camera daarin te staan, zodat de rest van de module niets hoeft te weten.
// nu(): de stand { x, y, z, h, v, s, p } als je in een auto zit, anders null. past(S): is er plek voor deze maten? zeg(tekst). terug(): de toetsen weer naar het beeld
export const maakGarage = (G, { M, mk }, { S, nu, past = () => true, zeg = () => {}, terug = () => {} }) => {
  let w = WAGENS[0], weg = 0, vorig = null, licht = true; const geheugen = {}, rustig = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const zet = W => { w = W; const { id, k, zwaai: _, ...o } = W; Object.assign(S, o, { voor: W.L / 2, breed: W.B / 2 }); };
  const balk = mk('div', '', 'dd-garage'), lijst = mk('select', ''), knop = mk('button', 'Andere auto', 'dd-knop'), zw = mk('button', 'Zwaailicht uit', 'dd-knop'); lijst.setAttribute('aria-label', 'Kies een auto'); for (const q of WAGENS) lijst.append(new Option(q.naam, q.id)); knop.type = zw.type = 'button'; knop.title = 'Toets C'; zw.title = 'Toets Z'; balk.append(lijst, knop, zw);
  const bij = () => { lijst.value = w.id; zw.hidden = !w.zwaai || rustig(); zw.textContent = licht ? 'Zwaailicht uit' : 'Zwaailicht aan'; };
  const kies = id => { const oud = w, n = wagenVan(id); if (n === w) return true; zet(n); if (nu() && !past(S)) { zet(oud); bij(); zeg(`Hier past de ${n.naam.toLowerCase()} niet. Rij eerst naar een ruimere plek.`); return false; } bij(); if (nu()) zeg(n.naam + '.'); G.vuil(); return true; };
  // de volgende die hier past
  const verder = () => { let id = w.id; for (let i = 1; i < WAGENS.length; i++) { id = volgende(id); if (kies(id)) return true; } return false; };
  const wissel = () => { licht = !licht; bij(); G.vuil(); };
  lijst.addEventListener('change', () => { kies(lijst.value); terug(); }); knop.addEventListener('click', () => { verder(); terug(); }); zw.addEventListener('click', () => { wissel(); terug(); }); zet(w); bij();
  return { balk, kies, verder, get wagen() { return w; }, laad: () => laadWagens(G, M), toon: aan => { balk.hidden = !aan; weg = 0; vorig = null; bij(); },
    toets: code => code === 'KeyC' ? (verder(), true) : code === 'KeyZ' && w.zwaai ? (wissel(), true) : false,
    // tekent de auto of de fiets waar je zelf in of op zit; geeft { rij, licht } zoals los() in STADSLAGEN.md
    teken: (soort, q, t) => { const rij = {}, L = [], doe = (n, x, y, z, h, k, p = 0) => (rij[n] ||= []).push(x, y, z, h, k[0], k[1], k[2], p); if (vorig) { const d = (q.x - vorig.x) * cos(q.h) + (q.y - vorig.y) * sin(q.h); if (abs(d) < 8) weg += d; } vorig = { x: q.x, y: q.y };
      if (soort === 'fiets') tekenFietser(geheugen, { ...q, hel: q.p, weg, i: 3, k: [.1, .25, .5], stuur: q.s * .8, trapt: q.gas === undefined ? null : q.gas > 0 ? 1 : 0 }, doe, t); // q.gas mag ontbreken
      else if (!AS[w.net]) doe('auto2', q.x, q.y, q.z, q.h, w.k, (q.p || 0) + 100); else tekenWagen(w.net, q, w.k, doe, { weg, s: q.s || 0, kantel: min(.04, max(-.04, q.v * q.v * Math.tan(q.s || 0) / w.as * .007)) });
      if (soort !== 'fiets' && licht) zwaailampen(w, q, t, (x, y, z, k, a, m) => L.push(x, y, z, 0, ...k, a, m, m), rustig(), !(G.licht() && G.licht().lamp > .05)); return { rij, licht: L }; } }; };
