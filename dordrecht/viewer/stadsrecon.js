// Gebouwen naar bouwtekeningen uit het Regionaal Archief Dordrecht, op hun echte plek (bouw/stadsrecon.py). Staat het gebouw er nog en past het model
// op het pand, dan vervangt het van dichtbij het gewone blok. Wat verdwenen, verbouwd of nooit gebouwd is, staat alleen onder Vroeger, in de jaren dat het er was;
// zolang het er staat gaan de panden van nu die er onder liggen (dekt) uit de stad. Een ontwerp dat zo nooit gebouwd is, is blauw.
// Per tegel van 500 m een bestand; de vormen staan daarin in de assen van het gebouw en worden bij het laden op hun plek gedraaid.
import { doosAfstand, raakt, totPand } from './stadsiconen.js?v=304240';
const { min, max, hypot, round, cos, sin, abs } = Math;
export const STATUS = { bestaat: 'staat er nog', verbouwd: 'staat er nog, maar verbouwd', verdwenen: 'verdwenen', 'nooit gebouwd': 'nooit zo gebouwd', onzeker: 'niet bekend of het er nog staat' };
// tot welke trede van klein naar groot getekend wordt, op afstand in meters
export const trede = v => v < 70 ? 4 : v < 170 ? 3 : v < 380 ? 2 : v < 900 ? 1 : 0;
// staat het gebouw er in dit jaar? null is nu; 'deel' past niet op het hele pand en staat er daarom alleen bij Vroeger, 'stil' (een typetekening) zie je alleen als je het uit de lijst kiest
export const eind = g => g.tot || (g.status === 'nooit gebouwd' ? g.van + 5 : 0);
export const staatEr = (g, jaar) => g.stil ? false : jaar === null ? g.status === 'bestaat' && !g.deel : jaar >= g.van && !(eind(g) && jaar >= eind(g));

// een gebouw uit een tegel: hoekpunten van 12 bytes (plek 3 x 16 bits, stof, normaal 0 = vlak), gedraaid naar zijn plek
// Vlakken met een patroon (baksteen, glas, pannen) krijgen hun richting mee: zonder schat de viewer die per beeldpunt, en zo ver van de oorsprong geeft dat spikkels.
// Bijna gelijke richtingen worden een, grote vlakken eerst, zodat het patroon over een gevel doorloopt.
const PATROON = new Set(['steen', 'glas', 'pan']);
export const richt = (P, m, ix, mats, N) => { // N: richtingen die er al zijn; die blijven
  const n = ix.length / 3, nr = new Int32Array(n).fill(-1), R = [], V = [];
  for (let i = 0; i < n; i++) { const [a, b, c] = [0, 1, 2].map(k => ix[i * 3 + k] * 3); if (!PATROON.has(mats[m[a / 3]].s)) continue; if (N && (N[a] || N[a + 1] || N[a + 2])) continue; const u = [0, 1, 2].map(k => P[b + k] - P[a + k]), v = [0, 1, 2].map(k => P[c + k] - P[a + k]), w = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = hypot(...w); if (l > 1e-9) V.push([l, i, w[0] / l, w[1] / l, w[2] / l]); }
  V.sort((a, b) => b[0] - a[0]); for (const [, i, x, y, z] of V) { let k = R.findIndex(r => r[0] * x + r[1] * y + r[2] * z > .9994); if (k < 0) k = R.push([x, y, z]) - 1; nr[i] = k; }
  const van = [...m.keys()], no = new Array(m.length).fill(-1), al = new Map(), uit = new Uint32Array(ix); // van = oud hoekpunt, no = richting
  for (let i = 0; i < n; i++) if (nr[i] >= 0) for (let k = 0; k < 3; k++) { const o = ix[i * 3 + k], s = o * 4096 + nr[i]; let j = al.get(s); if (j === undefined) { j = van.push(o) - 1; no.push(nr[i]); al.set(s, j); } uit[i * 3 + k] = j; }
  return { van, no, R, ix: uit };
};
export const leesGebouw = (g, B, lees16, lees32, mats) => {
  const q = g.p.map(p => lees16(B, p, g.n)), m = lees16(B, g.m, g.n), [px, py, pz, h] = g.pos, c = cos(h), s = sin(h), P = new Float32Array(g.n * 3), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (let i = 0; i < g.n; i++) { const a = q[0][i] * g.s + g.lo[0], b = q[1][i] * g.s + g.lo[1], w = [px + a * c - b * s, py + a * s + b * c, pz + q[2][i] * g.s + g.lo[2]]; for (let k = 0; k < 3; k++) { P[i * 3 + k] = w[k]; if (w[k] < lo[k]) lo[k] = w[k]; if (w[k] > hi[k]) hi[k] = w[k]; } }
  const ix = lees32(B, g.i, g.t), { van, no, R, ix: w } = mats ? richt(P, m, ix, mats) : { van: [...m.keys()], no: [], R: [], ix }, n = van.length;
  const st = max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], .001) / 65535, d = new DataView(new ArrayBuffer(n * 12)), x = [0, 1, 2].map(() => new Uint16Array(n));
  for (let i = 0; i < n; i++) { const o = van[i], r = no[i] >= 0 && R[no[i]]; for (let k = 0; k < 3; k++) { const v = min(65535, max(0, round((P[o * 3 + k] - lo[k]) / st))); x[k][i] = v; d.setUint16(i * 12 + k * 2, v, true); if (r) d.setInt8(i * 12 + 8 + k, round(r[k] * 127)); } d.setUint16(i * 12 + 6, m[o], true); }
  return { d: d.buffer, ix: w, los: [...lo, st], x, trap: g.trap };
};
// Zoeken: wat verdwenen, verbouwd of nooit gebouwd is op naam en omschrijving. Wat er nog staat vind je al op adres, dus dat alleen op een eigen naam, zoals Noorderkwartier
const plat = s => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9 ]/g, '');
export const zoekGebouw = (L, vraag, n = 4) => {
  const w = plat(vraag).trim(); if (w.length < 3) return []; const eigen = g => { const t = plat(g.naam), i = t.indexOf(w); return w.length > 4 && !/\d|(straat|weg|laan|singel|plein|haven|kade|dijk|markt|oost|west|zuid|noord)$/.test(w) && i >= 0 && !/^ \d/.test(t.slice(i + w.length)); };
  return L.filter(g => g.status !== 'bestaat' ? plat(`${g.naam} ${g.tekst}`).includes(w) : eigen(g)).slice(0, n);
};
// tekst op de kaart
export const jaren = g => g.status === 'nooit gebouwd' ? `Ontwerp uit ${g.jaar}, zo nooit gebouwd` : g.status === 'verdwenen' ? `Gebouwd rond ${g.van}, ${g.tot ? `verdwenen rond ${g.tot}` : 'nu verdwenen'}` : g.status === 'verbouwd' ? `Gebouwd rond ${g.van}, ${g.tot ? `verbouwd rond ${g.tot}` : 'later verbouwd'}` : `Tekening uit ${g.jaar}`;
export const zekerheid = g => g.plek ? `Plek: ${g.plek}${g.af ? `, op ongeveer ${String(g.af).replace('.', ',')} m` : ''}${g.zeker === 'zeker' ? '' : ` (${g.zeker})`}.` : '';

export const maakLaag = async (G, U) => {
  const { gl, P } = G, { M, mk, uit, $ } = U, map = `${G.map}stad/recon/`, S = M.omgeving(); if (!S) return null;
  const L = (await fetch(map + 'recon.json?v=304240').then(r => { if (!r.ok) throw new Error('recon.json'); return r.json(); })).gebouwen; if (!L.length) return null; // het websitepakket heeft deze gebouwen niet (bouw/website.py)
  const OP = new Map(L.map(g => [g.id, g])), SOORT = { steen: 1, korrel: 2, glas: 8, pan: 9 };
  for (const g of L) { const v = g.vak; g.c = { x: g.x, y: g.y, h: v[5] + 4 }; g.r = hypot(v[3] - v[0], v[4] - v[1]) / 2 + 2; } // 'kern': in het stationsgebied staat al een eigen model
  const T = new Map(); for (const g of L) { if (!T.has(g.tegel)) T.set(g.tegel, { naam: g.tegel, L: [], mis: 0 }); T.get(g.tegel).L.push(g); }

  // ---- laden en loslaten ----
  const VER = G.klein ? 380 : 750, VEROUD = G.klein ? 900 : 2200, GR = 1e5, LO = [-GR, -GR, -1e3], HI = [GR, GR, 1e3], ver = v => doosAfstand(v, G.oog() || [0, 0, 0]);
  const verfT = mats => { const n = mats.length, d = new Float32Array(n * 12); mats.forEach((m, i) => d.set([...m.k.map(k => k * .95), m.r, SOORT[m.s] || 0, m.h, m.m, m.a, m.l, 0, 0, 0], i * 12)); const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE19); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, 3, n, 0, gl.RGBA, gl.FLOAT, d); for (const f of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, f, gl.NEAREST); gl.activeTexture(gl.TEXTURE4); return t; };
  // leeg plaatje op 20, zodat de gemeentelagen (die alleen het stationsgebied kennen) hier niets projecteren
  const leeg = gl.createTexture(); gl.activeTexture(gl.TEXTURE20); gl.bindTexture(gl.TEXTURE_2D, leeg); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.activeTexture(gl.TEXTURE4);
  let bezig = 0; const laad = async t => { t.laadt = true; bezig++; try { const { kop, B } = await G.haal(`${map}${t.naam}.bin?v=304240`); t.mat = verfT(kop.mat); for (const q of kop.geb) { const g = OP.get(q.id); if (!g) continue; const n = leesGebouw(q, B, G.lees16, G.lees32, kop.mat), a = { vb: G.buffer(n.d), ib: G.buffer(n.ix, gl.ELEMENT_ARRAY_BUFFER), los: n.los, trap: n.trap, net: n }; n.d = null; a.vao = gl.createVertexArray(); gl.bindVertexArray(a.vao); G.bindNet(a); gl.bindVertexArray(null); g.a = a; } t.klaar = true; G.vuil(); } catch (e) { t.mis++; console.warn('reconstructies', t.naam, e); } t.laadt = false; bezig--; };
  const los = t => { for (const g of t.L) if (g.a) { gl.deleteBuffer(g.a.vb); gl.deleteBuffer(g.a.ib); gl.deleteVertexArray(g.a.vao); g.a = null; } gl.deleteTexture(t.mat); t.klaar = false; };

  // ---- welke gebouwen er staan ----
  const aan = () => M.LAAG.recon !== 0 && M.LAAG.gebouwen; let uitgelicht = null; // het gebouw dat je uit de lijst koos: dat blijft staan, welk oud jaar je ook bekijkt
  const er = (g, jaar) => jaar === null ? staatEr(g, null) && !g.kern : g === uitgelicht || staatEr(g, jaar) && !(uitgelicht && g.bots && g.bots.includes(uitgelicht.id)), mag = (g, jaar) => er(g, jaar) && G.icoonOpen !== g.id;
  let weg = new Set(), wegOud = ''; // de BAG-panden die nu uit de tegels zijn, en die bij een oud jaar
  const stel = () => { const jaar = S.jaar(), R = jaar === null ? VER : VEROUD, open = aan() && !(jaar === null && (S.heeftThema() || M.toenJaar() !== null)); /* oude kaart zonder gebouwen: ook deze niet */ let v; for (const t of T.values()) { v = 1e9; for (const g of t.L) { g.v = ver(g.vak); if (open && er(g, jaar)) v = min(v, g.v); } t.v = v; if (t.klaar && v > R * 1.6 + 200) los(t); }
    for (const t of [...T.values()].sort((a, b) => a.v - b.v)) { if (bezig > 1 || t.v > R) break; if (!t.klaar && !t.laadt && t.mis < 3) laad(t); }
    for (const g of L) g.zien = !!(open && g.a && mag(g, jaar) && g.v < R * (g.zien ? 1.12 : 1));
    if (jaar === null) { const wil = new Set(); for (const g of L) if (g.zien || G.icoonOpen === g.id && weg.has(g.vervangt[0])) for (const id of g.vervangt) wil.add(id); const bij = [...wil].filter(id => !weg.has(id)), af = [...weg].filter(id => !wil.has(id)); if (bij.length) S.vervang(bij, true); if (af.length) S.vervang(af, false); weg = wil; }
    else { const w = L.filter(g => g.zien).flatMap(g => g.dekt || g.vervangt), k = w.join(); if (k !== wegOud) { wegOud = k; S.vervangOud(w, 'recon'); } } };
  const terug = () => { if (weg.size) S.vervang([...weg], false); weg = new Set(); if (wegOud) { wegOud = ''; S.vervangOud([], 'recon'); } for (const g of L) g.zien = false; };

  // ---- tekenen, met het programma van de gebouwen bij het station ----
  const teken = (PV, oog) => { const Z = L.filter(g => g.zien && g.a && G.inbeeld(g.c, PV, g.r)); if (!Z.length) return 0; const p = P.net, u = p.u; let n = 0, mat = null; gl.useProgram(p.p); gl.uniformMatrix4fv(u.PV, false, PV); gl.uniform3fv(u.sLo, LO); gl.uniform3fv(u.sHi, HI); gl.uniform1i(u.mat, 19); if (u.gemT) gl.uniform1i(u.gemT, 20); gl.activeTexture(gl.TEXTURE19);
    Z.sort((a, b) => a.tegel < b.tegel ? -1 : a.tegel > b.tegel ? 1 : a.v - b.v); for (const g of Z) { const t = T.get(g.tegel).mat; if (t !== mat) { mat = t; gl.bindTexture(gl.TEXTURE_2D, t); } const m = g.a.trap[trede(g.v * (G.klein ? 1.8 : 1))]; gl.uniform4fv(u.los, g.a.los); gl.bindVertexArray(g.a.vao); gl.drawElements(gl.TRIANGLES, m, gl.UNSIGNED_INT, 0); n += m / 3; }
    gl.uniform1i(u.mat, 0); if (u.gemT) gl.uniform1i(u.gemT, 10); gl.activeTexture(gl.TEXTURE4); gl.bindVertexArray(null); return n; };
  // schaduw: iets van de zon af geschoven, anders krijgen vlakken strepen van hun eigen schaduw (zie stadsiconen.js)
  const schaduw = PV => { const Z = L.filter(g => g.zien && g.a && G.inbeeld(g.c, PV, g.r)); if (!Z.length) return 0; const p = P.netd, u = p.u, K = new Float32Array(PV), lz = hypot(PV[2], PV[6], PV[10]), stap = 2 / hypot(PV[0], PV[4], PV[8]) / 4096, t = stap < .08 ? 3 : stap < .2 ? 2 : 1; let n = 0; K[14] += (.05 + stap * 1.1) * lz; gl.useProgram(p.p); gl.uniformMatrix4fv(u.PV, false, K); gl.uniform3fv(u.sLo, LO); gl.uniform3fv(u.sHi, HI); for (const g of Z) { gl.uniform4fv(u.los, g.a.los); gl.bindVertexArray(g.a.vao); gl.drawElements(gl.TRIANGLES, g.a.trap[t], gl.UNSIGNED_INT, 0); n += g.a.trap[t] / 3; } gl.bindVertexArray(null); return n; };
  { const eigen = S.teken; S.teken = (PV, oog, deel, lagen, ...r) => eigen(PV, oog, deel, lagen, ...r) + (!oog && lagen.gebouwen && S.jaar() === null ? schaduw(PV) : 0); }
  { const eigen = S.tekenPuur; S.tekenPuur = (PV, oog, ...r) => eigen(PV, oog, ...r) + (oog || !aan() ? 0 : schaduw(PV)); }
  const vast = (PV, oog) => { stel(); return teken(PV, oog); };

  // ---- aanklikken ----
  const inDoos = (v, o, r, tot) => { let a = 0, b = tot; for (let k = 0; k < 3; k++) { const d = abs(r[k]) < 1e-9 ? 1e-9 : r[k], p = (v[k] - o[k]) / d, q = (v[k + 3] - o[k]) / d; a = max(a, min(p, q)); b = min(b, max(p, q)); } return a <= b; };
  const zin = t => { t = t.trim(); return t && t + (/[.!?]$/.test(t) ? '' : '.'); };
  const bron = g => { const d = mk('div', '', 'dd-recon'); d.append(mk('h3', g.status === 'bestaat' ? 'Naar de bouwtekening' : 'Naar de tekening')); if (g.status === 'bestaat') d.append(mk('p', `Nagebouwd naar de tekening uit ${g.jaar}. Latere verbouwingen zie je dus niet.${g.aanbouw ? ' De aanbouw van later is als eenvoudig blok toegevoegd.' : ''}`)); if (g.status === 'nooit gebouwd') d.append(mk('p', 'Het model is blauw, omdat dit ontwerp zo nooit gebouwd is.')); d.append(mk('p', zin(g.tekst))); for (const a of g.aanname || []) d.append(mk('p', zin(a)));
    const b = mk('p', ''); b.append(uit(`Blad ${g.blad} in het archief`, g.link)); d.append(b, mk('p', `${zekerheid(g)} Kleuren zijn gekozen, de tekening geeft ze niet. Uit de Collectie van het Regionaal Archief Dordrecht.`.trim(), 'dd-noot')); return d; };
  const kaartVan = g => ({ titel: g.naam, tekst: [jaren(g), g.adres && g.status === 'bestaat' ? `Nu: ${g.adres}` : ''].filter(Boolean).join('\n'), delen: [bron(g)] });
  const pandBij = (g, x, y) => { let b = null, w = 4; for (const id of g.vervangt) { const q = S.pand(id); if (!q) continue; const d = q.t.d, [, , , s, n] = d.pand[q.i], X = d.ixh || d.ix, l = d.los; let v = 1e9; for (let e = s; e < s + n && v > .3; e += 3) { const p = []; for (let k = 0; k < 3; k++) p.push(d.x[X[e + k]] * l[3] + l[0], d.y[X[e + k]] * l[3] + l[1]); v = min(v, totPand(p, x, y)); } if (v < w) { w = v; b = q; } } return b; };
  let klik = null; // het pand onder de laatste klik, om het daarna open te maken
  const kies = (oog, r, tot) => { let b = null; const jaar = S.jaar(); for (const g of L) { if (!g.zien || !g.a || !inDoos(g.vak, oog, r, tot)) continue; const t = raakt(g.a.net, oog, r, b ? b.t : tot + 1.5); if (t !== null && t < (b ? b.t : tot + 1.5)) b = { t: min(t, tot - .001), g }; } if (!b) return null;
    if (jaar === null && b.g.vervangt.length) { const q = pandBij(b.g, oog[0] + r[0] * (b.t + .4), oog[1] + r[1] * (b.t + .4)); if (q) { klik = [{ ...q, icoon: b.g }, [[...oog], [...r]]]; return { t: b.t, stadspand: { ...q, icoon: b.g, dicht: true } }; } } // de gewone kaart van het pand, met zijn adressen; 'vul' zet de tekening erbij
    return { t: b.t, bag: b.g.bag, plek: [b.g.x, b.g.y], ...kaartVan(b.g) }; };
  // op de kaart van een pand dat hier nagebouwd is: waar het model op berust
  const PANDEN = new Map(), OUDE = new Map(); for (const g of L) { for (const id of g.vervangt) PANDEN.set(id, g); if (!staatEr(g, null)) for (const id of g.dekt || []) OUDE.set(id, g); } const kaart = $('kaart'), inh = $('inhoud');
  const vul = () => { if (kaart.hidden || !aan() || inh.querySelector('.dd-recon')) return; const t = inh.querySelector('.dd-terug'), id = kaart.dataset.pand || t && t.dataset.binnen, g = PANDEN.get(id); if (S.jaar() === null && !g && OUDE.has(id)) { const o = OUDE.get(id), d = mk('div', '', 'dd-recon'), b = mk('button', 'Bekijk het bij Vroeger', 'dd-knop'); b.type = 'button'; b.addEventListener('click', () => heen(o)); d.append(mk('h3', 'Hier vroeger'), mk('p', `${o.naam}. ${jaren(o)}.`), b); inh.append(d); inh.hidden = false; return; } if (!g || g.kern) return; const d = bron(g), V = M.haken().find(l => l.naam === 'stadsverblijf'); if (!t && klik && klik[0].id === id && V && V.open && !inh.querySelector('.is-binnen')) { const k = klik, b = mk('button', 'Bekijk de woningen', 'dd-knop'); b.type = 'button'; b.addEventListener('click', () => { d.remove(); V.open(...k); }); d.append(b); } inh.insertBefore(d, t ? inh.querySelector('.dd-bag') : inh.firstChild); inh.hidden = false; };
  new MutationObserver(vul).observe(kaart, { childList: true, subtree: true, attributes: true, attributeFilter: ['hidden', 'data-pand'] });

  // ---- lijst en zoeken ----
  const heen = g => { const v = { x: g.x, y: g.y, z: M.grondH(g.x, g.y) + min(6, (g.vak[5] - g.vak[2]) * .4), el: 30, az: (540 - g.hoek) % 360, d: max(44, g.r * 2.7) }; if (S.jaar() !== null) uitgelicht = g; if (staatEr(g, null) && !g.kern || S.jaar() !== null && staatEr(g, S.jaar())) return U.vlieg(v); uitgelicht = g; $('main').dispatchEvent(new CustomEvent('jaar', { detail: [g.van, eind(g)] })); setTimeout(() => U.vlieg(v), 400); }; // recht voor de voorgevel; wat er niet meer staat bij een oud jaar
  const telt = s => L.filter(g => g.status === s).length, paneel = mk('div', '', 'dd-reconkeus'), keus = document.createElement('select'); paneel.style.cssText = 'margin:0 0 8px 28px'; keus.style.width = '100%'; keus.setAttribute('aria-label', 'Ga naar een gebouw uit het archief'); keus.append(new Option('Ga naar een gebouw', ''));
  for (const [s, naam] of [['bestaat', 'Staat er nog'], ['verbouwd', 'Verbouwd, bij Vroeger'], ['verdwenen', 'Verdwenen, bij Vroeger'], ['nooit gebouwd', 'Nooit zo gebouwd, bij Vroeger'], ['onzeker', 'Niet zeker, bij Vroeger']]) { const Q = L.filter(g => g.status === s); if (!Q.length) continue; const o = document.createElement('optgroup'); o.label = `${naam} (${Q.length})`; for (const g of Q.sort((a, b) => a.naam.localeCompare(b.naam, 'nl', { numeric: true }))) o.append(new Option(`${g.naam} (${g.jaar})`, g.id)); keus.append(o); }
  keus.addEventListener('change', () => { const g = OP.get(keus.value); keus.value = ''; if (g) heen(g); }); paneel.append(keus, mk('p', `${telt('bestaat')} gebouwen die er nog staan en ${L.length - telt('bestaat')} die verdwenen, verbouwd of nooit gebouwd zijn, nagebouwd naar bouwtekeningen van 1900 tot 1939. Van dichtbij te zien.`));
  const zoek = v => zoekGebouw(L, v).map(g => ({ naam: g.naam, bij: g.status === 'bestaat' ? `naar de tekening uit ${g.jaar}` : `${STATUS[g.status]}, ${g.jaar}`, x: g.x, y: g.y, d: 120, soort: 'gebouw', na: () => heen(g) }));
  M.hang({ naam: 'reconzoek', zoek });
  return { laag: 'recon', knop: 'Gebouwen naar archieftekening', aan: true, paneel, vast, kies, toen: true, jaar: j => { if (j === null) uitgelicht = null; }, schakel: v => { if (!v) terug(); const d = M.haken().find(l => l.naam === 'stadsdak'); if (d && d.herlaad) d.herlaad(); G.vuil(); }, lijst: L, heen, telt: jaar => L.filter(g => /^ver/.test(g.status) && staatEr(g, jaar)).length, bron: 'Regionaal Archief Dordrecht', staat: () => ({ tegels: [...T.values()].filter(t => t.klaar).length, zien: L.filter(g => g.zien).map(g => g.id), weg: weg.size }) };
};
