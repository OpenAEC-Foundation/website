// Twee lagen op het gebouw zelf: rijksmonumenten, en vergunningen voor funderingsherstel uit de bekendmakingen. Gegevens: bouw/stadspanden.py.
// Over de fundering staat er alleen wat er is gepubliceerd. Of het werk is gedaan weten we niet, en over andere panden zegt het niets.
import { datum } from './gemeente.js?v=304800';

export const FUNDERING = { verleend: ['Vergunning voor funderingsherstel gepubliceerd', '#2F9E8F'], aangevraagd: ['Vergunning voor funderingsherstel aangevraagd', '#E0A030'], genoemd: ['Funderingsherstel genoemd in een bekendmaking', '#8A8F98'], geen: ['Vergunning voor funderingsherstel aangevraagd, geen toestemming gepubliceerd', '#8A8F98'] };
export const STAP = { verleend: 'vergunning gepubliceerd', aangevraagd: 'aanvraag of verlenging', genoemd: 'bekendmaking', geen: 'geen toestemming' };
export const LETOP = 'Of het werk is gedaan, is niet bekend. Dit is geen oordeel over dit gebouw of over andere panden. De lijst is niet volledig: hij bevat alleen openbare berichten met de fundering in de titel.';
export const MONUMENT = '#C2255C';

// hoekpunten van alle gekozen gebouwen in meters, en per gebouw zijn deel en zijn doos
export function pakUit({ kop, B }, lees16) {
  const p = kop.p.map(o => lees16(B, o, kop.n)), v = new Float32Array(kop.n * 3), panden = []; let i = 0;
  for (const [cx, cy, z0, z1, n] of kop.pand) { const d = { s: i, n, lo: [1e9, 1e9, z0], hi: [-1e9, -1e9, z1] }; for (const e = i + n; i < e; i++) { const x = cx + (p[0][i] - 32768) / 50, y = cy + (p[1][i] - 32768) / 50; v[i * 3] = x; v[i * 3 + 1] = y; v[i * 3 + 2] = (p[2][i] - 1500) / 50; d.lo[0] = Math.min(d.lo[0], x); d.lo[1] = Math.min(d.lo[1], y); d.hi[0] = Math.max(d.hi[0], x); d.hi[1] = Math.max(d.hi[1], y); } panden.push(d); }
  return { v, panden };
}
// het eerste gekozen gebouw dat de straal raakt: [nummer, afstand]
export function raak({ v, panden }, o, r, tot) {
  let best = null, bt = tot; r = r.map(q => Math.abs(q) < 1e-9 ? 1e-9 : q);
  panden.forEach((d, k) => { let a = 0, b = bt; for (let q = 0; q < 3; q++) { const s = (d.lo[q] - .1 - o[q]) / r[q], t = (d.hi[q] + .1 - o[q]) / r[q]; a = Math.max(a, Math.min(s, t)); b = Math.min(b, Math.max(s, t)); } if (a > b) return;
    for (let i = d.s * 3; i < (d.s + d.n) * 3; i += 9) { const ax = v[i], ay = v[i + 1], az = v[i + 2], e1x = v[i + 3] - ax, e1y = v[i + 4] - ay, e1z = v[i + 5] - az, e2x = v[i + 6] - ax, e2y = v[i + 7] - ay, e2z = v[i + 8] - az, hx = r[1] * e2z - r[2] * e2y, hy = r[2] * e2x - r[0] * e2z, hz = r[0] * e2y - r[1] * e2x, det = e1x * hx + e1y * hy + e1z * hz; if (Math.abs(det) < 1e-9) continue; const wx = o[0] - ax, wy = o[1] - ay, wz = o[2] - az, u = (wx * hx + wy * hy + wz * hz) / det; if (u < 0 || u > 1) continue; const qx = wy * e1z - wz * e1y, qy = wz * e1x - wx * e1z, qz = wx * e1y - wy * e1x, w = (r[0] * qx + r[1] * qy + r[2] * qz) / det; if (w < 0 || u + w > 1) continue; const t = (e2x * qx + e2y * qy + e2z * qz) / det; if (t > 0 && t < bt) { bt = t; best = k; } } });
  return best === null ? null : [best, bt];
}
// bordjes die passen; wat over een ander bordje valt komt er niet bij, het gebouw is toch gekleurd
export function bordjes(L, max) { const uit = []; for (const q of L) { if (uit.length >= max) break; const w = q.naam.length * 7.4 + 38, v = [q.p[0] - w / 2, q.p[1] - 42, q.p[0] + w / 2, q.p[1] - 2]; if (!uit.some(({ v: b }) => b[0] < v[2] && b[2] > v[0] && b[1] < v[3] && b[3] > v[1])) uit.push({ ...q, v }); } return uit; }

const GLOED_V = '#version 300 es\nlayout(location=0) in vec3 a; uniform mat4 PV; out vec3 w; void main(){ w=a; gl_Position=PV*vec4(a,1.); }';
// een gloed: vlakken die je schuin ziet lichten sterker op, zodat de randen van het gebouw opvallen
const GLOED_F = '#version 300 es\nprecision highp float; uniform vec3 kleur, oog; uniform float kracht; in vec3 w; out vec4 uit; void main(){ vec3 n=normalize(cross(dFdx(w),dFdy(w))), k=normalize(oog-w); float s=1.-abs(dot(n,k)), a=clamp((.2+.5*s*s)*kracht,0.,.85); uit=vec4(kleur*a,a); }';
const HEK_V = '#version 300 es\nlayout(location=0) in vec4 a; uniform mat4 PV; uniform float h; out float k; void main(){ k=a.w; gl_Position=PV*vec4(a.xy,a.z+a.w*h,1.); }', HEK_F = '#version 300 es\nprecision highp float; uniform vec3 kleur; in float k; out vec4 uit; void main(){ float a=mix(.8,.05,k); uit=vec4(kleur*a,a); }';

export const maakLaag = async (G, U) => {
  const { gl } = G, { $, mk, uit, M } = U, map = new URL('stad/panden/', import.meta.url).href, V = '?v=304800', rgb = k => [1, 3, 5].map(i => parseInt(k.slice(i, i + 2), 16) / 255), INFO = await fetch(map + 'kaarten.json' + V).then(r => { if (!r.ok) throw new Error('kaarten.json'); return r.json(); });
  const L = { rijksmonumenten: { bestand: 'monument', aan: false, ver: 480 }, fundering: { bestand: 'fundering', aan: false, ver: 5000 } }; let gekozen = null, titelNu = '', laatst = 0, laatsteBeeld = 0, pg = null, ph = null;
  const kleurVan = i => i.soort === 'fundering' ? FUNDERING[i.stand][1] : MONUMENT, plaats = i => i.naam || i.adres || i.wat || `Rijksmonument ${i.nr}`, kort = i => { const s = plaats(i).replace(/ en \d+ andere$/, ''); return s.length > 32 ? s.slice(0, 30).trim() + '…' : s; };

  // ---- gegevens: pas laden als het vakje aan gaat ----
  const laad = async n => { const l = L[n]; if (l.items) return; const d = await G.haal(map + l.bestand + '.bin' + V); l.net = pakUit(d, G.lees16);
    l.items = n === 'fundering' ? d.kop.plek.map(([naam, stand, dag, stappen, x, y, z, panden]) => ({ soort: n, naam, stand, dag, stappen, x, y, z, panden })) : d.kop.monument.map(([nr, naam, wat, tijd, tekst, adres, x, y, z, panden, ring]) => ({ soort: n, nr, naam, wat, tijd, tekst, adres, x, y, z, panden, ring }));
    l.van = l.net.panden.map(() => []); for (const i of l.items) { for (const k of i.panden) l.van[k].push(i); i.top = i.panden.length ? Math.max(...i.panden.map(k => l.net.panden[k].hi[2])) + 1 : i.z + 5; }
    const b = G.buffer(l.net.v); l.vao = gl.createVertexArray(); gl.bindVertexArray(l.vao); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 12, 0); gl.bindVertexArray(null);
    if (n === 'fundering') { l.op = d.kop.op; l.vanaf = d.kop.vanaf; }
    // wat geen gebouw is krijgt een laag hek langs de omtrek, of een ring als er alleen een punt is
    const h = []; for (const i of l.items) if (!i.panden.length) { const R = i.ring && i.ring.length ? i.ring : [Array.from({ length: 24 }, (_, k) => k & 1 ? Math.sin((k >> 1) * Math.PI / 6) * 35 : Math.cos((k >> 1) * Math.PI / 6) * 35)]; for (const r of R) for (let a = 0, c = r.length - 2; a < r.length; c = a, a += 2) { const x0 = i.x + r[c] / 10, y0 = i.y + r[c + 1] / 10, x1 = i.x + r[a] / 10, y1 = i.y + r[a + 1] / 10, z0 = G.hoogte(x0, y0), z1 = G.hoogte(x1, y1); h.push(x0, y0, z0, 0, x1, y1, z1, 0, x1, y1, z1, 1, x0, y0, z0, 0, x1, y1, z1, 1, x0, y0, z0, 1); } }
    if (h.length) { const q = G.buffer(new Float32Array(h)); l.hek = { n: h.length / 4, vao: gl.createVertexArray() }; gl.bindVertexArray(l.hek.vao); gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 16, 0); gl.bindVertexArray(null); } };

  // ---- kaart met uitleg ----
  const open = () => !$('kaart').hidden && $('kaart').querySelector('h2').textContent === titelNu, chip = (t, k) => { const e = mk('span', t, 'dd-chip'); e.style.setProperty('--k', k); return e; };
  function vel(i) { const d = mk('div', '', 'dd-gemitem');
    if (i.soort === 'fundering') { d.append(chip(FUNDERING[i.stand][0], kleurVan(i))); const ul = mk('ul', '', 'dd-stappen'); for (const [id, dag, s] of [...i.stappen].reverse()) { const li = mk('li', ''); li.append(uit(`${datum(dag)}: ${STAP[s]}`, `https://zoek.officielebekendmakingen.nl/${encodeURIComponent(id)}.html`)); ul.append(li); } d.append(ul, mk('p', LETOP)); return d; }
    d.append(chip(`Rijksmonument ${i.nr}`, MONUMENT), mk('b', i.wat)); const feit = [i.naam && i.adres, i.tijd && `Gebouwd: ${i.tijd}`].filter(Boolean).join('. '); if (feit) d.append(mk('p', feit)); if (i.tekst) d.append(mk('p', i.tekst)); d.append(uit('Bekijk in het monumentenregister', `https://monumentenregister.cultureelerfgoed.nl/monumenten/${i.nr}`)); return d; }
  const kaart = I => { gekozen = I; titelNu = plaats(I[0]); return { titel: titelNu, tekst: I.length > 1 ? `${I.length} onderwerpen op dit gebouw` : '', delen: I.slice(0, 12).map(vel) }; };
  const samen = i => { const I = [i]; for (const l of Object.values(L)) if (l.aan && l.items) for (const j of l.items) if (j !== i && i.panden.length && j.soort !== i.soort && Math.hypot(i.x - j.x, i.y - j.y) < 12) I.push(j); return I; };

  // ---- tekenen ----
  const bord = [], weg = n => { for (; n < bord.length; n++) bord[n].hidden = true; };
  const spelden = () => { const nu = performance.now(); if (nu - laatst < 90) return; laatst = nu; if (gekozen && !open()) gekozen = null; const bb = $('beeld').clientWidth, hh = $('beeld').clientHeight, Q = [];
    if (!(M.inVoet && M.inVoet() && !gekozen)) for (const l of Object.values(L)) if (l.aan && l.items) for (const i of l.items) { const kies = gekozen && gekozen.includes(i), p = G.scherm(i.x, i.y, i.top); if (!p || p[2] > (kies ? 1e5 : i.panden.length ? l.ver : 1600) || p[0] < 0 || p[1] < 40 || p[0] > bb || p[1] > hh) continue; Q.push({ i, naam: kort(i), p, rang: kies ? 0 : i.soort === 'fundering' ? 1 : i.naam ? 2 : 3 }); }
    Q.sort((a, b) => a.rang - b.rang || a.p[2] - b.p[2]); const T = bordjes(Q, G.klein ? 14 : 36);
    T.forEach(({ i, naam, p }, n) => { let b = bord[n]; if (!b) { b = document.createElement('button'); b.type = 'button'; b.addEventListener('click', () => { M.kiesPand(-1); U.toon(kaart(samen(b.i))); laatst = 0; }); $('namen').append(b); bord.push(b); } b.i = i; if (b.textContent !== naam) b.textContent = naam; const c = 'dd-naam dd-speld' + (gekozen && gekozen.includes(i) ? ' is-gekozen' : ''); if (b.className !== c) b.className = c; b.style.setProperty('--k', kleurVan(i)); b.hidden = false; b.style.transform = `translate(${p[0].toFixed(1)}px,${p[1].toFixed(1)}px) translate(-50%,calc(-100% - 10px))`; }); weg(T.length); };
  const beeld = (n, PV, S) => { laatsteBeeld = performance.now(); spelden(); const l = L[n]; if (!l.items || G.LAAG.gebouwen === 0) return; pg ||= G.maak(GLOED_V, GLOED_F); gl.useProgram(pg.p); gl.uniformMatrix4fv(pg.u.PV, false, PV); gl.uniform3fv(pg.u.oog, S.oog); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-2, -4); gl.bindVertexArray(l.vao); const cull = gl.isEnabled(gl.CULL_FACE); if (cull) gl.disable(gl.CULL_FACE);
    if (n === 'fundering') l.net.panden.forEach((d, k) => { gl.uniform3fv(pg.u.kleur, rgb(kleurVan(l.van[k][0]))); gl.uniform1f(pg.u.kracht, gekozen && gekozen.includes(l.van[k][0]) ? 1.6 : 1.15); gl.drawArrays(gl.TRIANGLES, d.s, d.n); }); else { gl.uniform3fv(pg.u.kleur, rgb(MONUMENT)); gl.uniform1f(pg.u.kracht, 1); gl.drawArrays(gl.TRIANGLES, 0, l.net.v.length / 3); }
    if (gekozen && n !== 'fundering') { gl.uniform3fv(pg.u.kleur, rgb('#FF6B9A')); for (const i of gekozen) if (i.soort === n) for (const k of i.panden) gl.drawArrays(gl.TRIANGLES, l.net.panden[k].s, l.net.panden[k].n); } gl.disable(gl.POLYGON_OFFSET_FILL);
    if (l.hek) { ph ||= G.maak(HEK_V, HEK_F); gl.useProgram(ph.p); gl.uniformMatrix4fv(ph.u.PV, false, PV); gl.uniform3fv(ph.u.kleur, rgb(MONUMENT)); gl.uniform1f(ph.u.h, Math.max(2.5, Math.min(25, G.cam.d * .015))); gl.bindVertexArray(l.hek.vao); gl.drawArrays(gl.TRIANGLES, 0, l.hek.n); } gl.bindVertexArray(null); if (cull) gl.enable(gl.CULL_FACE); gl.depthMask(true); gl.disable(gl.BLEND); };
  setInterval(() => { if (bord.length && !bord[0].hidden && !document.hidden && performance.now() - laatsteBeeld > 700) weg(0); }, 400);

  // ---- klikken: het gekleurde gebouw gaat voor de gewone kaart van het gebouw ----
  const kies = n => (o, r, tot) => { const l = L[n]; if (!l.items || G.LAAG.gebouwen === 0) return null; const k = raak(l.net, o, r, tot + .8); if (k) { const i = l.van[k[0]][0], I = [...l.van[k[0]], ...samen(i).slice(1)]; return { t: Math.min(k[1], tot - .01), ...kaart(I) }; }
    let b = null, bt = tot + 6; for (const i of l.items) if (!i.panden.length) { const d = [i.x - o[0], i.y - o[1], i.z + 1 - o[2]], t = d[0] * r[0] + d[1] * r[1] + d[2] * r[2]; if (t > 0 && t < bt && Math.hypot(d[0] - r[0] * t, d[1] - r[1] * t, d[2] - r[2] * t) < 4 + t * .006) { b = i; bt = t; } } return b ? { t: Math.min(bt, tot - .01), ...kaart([b]) } : null; };
  const dicht = n => { if (gekozen && gekozen.some(i => i.soort === n)) { if (open()) $('kaartweg').click(); gekozen = null; } laatst = 0; if (!Object.values(L).some(l => l.aan)) weg(0); };
  const schakel = n => async a => { L[n].aan = a; laatst = 0; if (!a) return dicht(n); try { await laad(n); tel(); } catch (e) { console.warn(n, e); noot.textContent = 'De gegevens zijn nu niet te laden. Zet het vakje uit en weer aan.'; } };

  // ---- vakjes en legenda ----
  const LEG = { fundering: { naam: 'Funderingsherstel', kleuren: Object.entries(FUNDERING).filter(([k]) => k === 'verleend' || k === 'aangevraagd').map(([, q]) => q), noot: LETOP, bron: 'officiële bekendmakingen, KOOP (CC0)' }, rijksmonumenten: { naam: 'Rijksmonumenten', kleuren: [['Rijksmonument', MONUMENT]], noot: 'Klik op het gebouw voor de omschrijving.', bron: 'Rijksdienst voor het Cultureel Erfgoed (CC BY 4.0), bewerkt' } };
  const noot = mk('p', ''); noot.style.cssText = 'margin:0 0 8px 28px'; noot.hidden = true; const tel = () => { const l = L.fundering; noot.textContent = l.items ? `${l.items.length} adressen sinds ${datum(l.vanaf)}, bijgewerkt tot ${datum(l.op)}. Oudere vergunningen ontbreken.` : ''; };
  const onder = mk('div', ''), fl = mk('label', ''), fi = document.createElement('input'), sf = schakel('fundering'); fi.type = 'checkbox'; fi.dataset.stadslaag = 'fundering'; fl.append(fi, ' Vergunning voor funderingsherstel'); onder.append(fl, noot);
  fi.addEventListener('change', () => { noot.hidden = !fi.checked; M.zetLaag('fundering', fi.checked); U.eiland.extraLegenda('fundering', fi.checked ? LEG.fundering : null); sf(fi.checked); M.opnieuw(); });
  M.hang({ naam: 'fundering', laag: 'fundering', aan: false, levend: (PV, S) => beeld('fundering', PV, S), kies: kies('fundering') });

  // ---- grondkaart per buurt ----
  const keus = $('grondkaart'), WAARDE = '../panden/voor1970'; { const o = mk('option', 'Panden van voor 1970'); o.value = WAARDE; keus.append(o); } let T = null;
  keus.addEventListener('change', () => { const a = keus.value === WAARDE; U.eiland.extraLegenda('pandenkaart', a ? INFO.voor1970 : null); if (a && !T) G.haal(map + 'voor1970.bin' + V).then(({ kop, B }) => { T = { ...kop, a: G.lees16(B, kop.i, kop.n[0] * kop.n[1]) }; }).catch(e => console.warn('voor1970', e)); });
  M.hang({ naam: 'pandenkaart', kies(o, r, tot) { if (keus.value !== WAARDE || !T || r[2] >= 0) return null; let t = 0, x, y, h; do { x = o[0] + r[0] * t; y = o[1] + r[1] * t; h = o[2] + r[2] * t - G.hoogte(x, y); if (h < .05) break; t += Math.max(.3, h * .6); } while (t < tot && t < 15000); if (t >= tot || h >= .05) return null; const i = Math.floor((x - T.x) / T.cel), j = Math.floor((y - T.y) / T.cel), k = i >= 0 && j >= 0 && i < T.n[0] && j < T.n[1] ? T.a[j * T.n[0] + i] : 0; if (!k) return null; const [naam, deel, n] = T.rij[k - 1]; return { t, titel: naam, tekst: `Ongeveer ${deel}% van de ${n.toLocaleString('nl-NL')} panden in deze buurt is van voor 1970 en staat op weinig draagkrachtige bodem.`, delen: [mk('p', 'Dit is een cijfer voor de hele buurt. Het zegt niets over de fundering van een los gebouw.'), uit('Uitleg van het kenniscentrum KCAF', 'https://www.kcaf.nl/')] }; } });

  // zoeken kan ook als het vakje uit staat; daarvoor worden de monumenten bij de eerste zoekletter geladen
  const zoek = t => { t = t.trim().toLowerCase(); if (t.length < 3) return []; const l = L.rijksmonumenten; if (!l.items) { laad('rijksmonumenten').catch(() => {}); return []; } return l.items.filter(i => i.naam.toLowerCase().includes(t) || String(i.nr) === t).slice(0, 4).map(i => ({ naam: i.naam || `Rijksmonument ${i.nr}`, bij: [i.adres, 'rijksmonument'].filter(Boolean).join(', '), x: i.x, y: i.y, d: 160, soort: 'monument' })); };
  return { laag: 'rijksmonumenten', knop: 'Rijksmonumenten', aan: false, schakel: schakel('rijksmonumenten'), legenda: LEG.rijksmonumenten, paneel: onder, levend: (PV, S) => beeld('rijksmonumenten', PV, S), kies: kies('rijksmonumenten'), zoek, proef: () => ({ L, bord, kaart, get gekozen() { return gekozen; } }) };
};
