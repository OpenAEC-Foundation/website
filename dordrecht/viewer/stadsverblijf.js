// Een gebouw buiten het stationsgebied van binnen: klik je het aan, dan gaat de buitenkant weg en zie je de woningen, winkels en kantoren per verdieping.
// De vormen komen uit bouw/stadsverblijf.py, adres en functie uit adres/ (zie register.js), het tekenen uit verblijf.js. De verdeling is een schatting.
import { KLEUR, maakVerblijf, zoekArchief } from './verblijf.js?v=304400';
const { abs, hypot, min, max } = Math;
// gebruik uit register.js (nummer in adres/) naar de namen en kleuren van verblijf.js
export const FUNCTIE = ['overig', 'woning', 'winkel', 'kantoor', 'bedrijf', 'bijeenkomst', 'zorg', 'onderwijs', 'sport', 'logies', 'overig'];
export const functieVan = g => [...new Set(g.map(c => FUNCTIE[c] || 'overig'))].join(' en ');
const m2 = v => v ? v.toLocaleString('nl-NL') + ' m²' : 'oppervlakte onbekend', groot = s => s[0].toUpperCase() + s.slice(1);
export const laagnaam = a => { const n = q => q ? q + 'e verdieping' : 'begane grond'; return !a.length ? '' : a.length === 1 ? n(a[0]) : n(a[0]) + ' t/m ' + n(a[a.length - 1]); };

// bestand van een tegel; geeft een functie die van gebouw i (volgorde van de tegel) de vormen geeft, in dm vanaf de oorsprong
export const leesVormen = ({ kop: k, B }, lees16) => {
  const [gi, gz, gs, gl_, gv, gu] = k.g.map(p => lees16(B, p, k.n)), px = lees16(B, k.p[0], k.np), py = lees16(B, k.p[1], k.np), sv = lees16(B, k.s[1], k.ns), van = new Uint32Array(k.nv + 1), plek = new Map(); let v = 0, u = 0, s = 0;
  for (let i = 0; i < k.nv; i++) van[i + 1] = van[i] + B[k.v + i]; for (let g = 0; g < k.n; g++) { plek.set(gi[g], [g, v, u, s]); v += gv[g]; for (const e = u + gu[g]; u < e; u++) s += B[k.u[0] + u]; }
  return i => { if (!plek.has(i)) return null; let [g, v, u, s] = plek.get(i); const U = [], vorm = q => { const o = []; for (let i = van[q]; i < van[q + 1]; i++) o.push(px[i] + k.x * 10, py[i] + k.y * 10); return o; };
    for (const e = u + gu[g]; u < e; u++) { const w = []; for (let m = B[k.u[0] + u]; m > 0; m--, s++) w.push([B[k.s[0] + s], ...vorm(v + sv[s])]); U.push({ stand: B[k.u[1] + u], vorm: w }); }
    return { z: [gz[g] / 100 - 30, gs[g] / 100, gl_[g]], g: gv[g] ? vorm(v) : [], u: U }; };
};
export const inVlak = (p, x, y) => { let c = false; for (let e = 0, f = p.length - 2; e < p.length; f = e, e += 2) if (p[e + 1] > y !== p[f + 1] > y && x < (p[f] - p[e]) * (y - p[e + 1]) / (p[f + 1] - p[e + 1]) + p[e]) c = !c; return c; };
export const totRand = (p, x, y) => { let b = 1e9; for (let e = 0, f = p.length - 2; e < p.length; f = e, e += 2) { const u = p[e] - p[f], v = p[e + 1] - p[f + 1], t = max(0, min(1, ((x - p[f]) * u + (y - p[f + 1]) * v) / (u * u + v * v || 1))); b = min(b, hypot(p[f] + u * t - x, p[f + 1] + v * t - y)); } return b; };

export const maakLaag = async (G, U) => {
  const { gl } = G, { M, $, mk, uit } = U, S = M.omgeving(), kaart = $('kaart'), inh = $('inhoud'); if (!S) return null;
  const data = { pand: {}, straat: [], functie: [], dossier: [], scan: [] }, PD = { bag: [''], z1: [0] }, T = new Map(); let V = null, P = null, beurt = 0, gezien = 0;
  const tegel = naam => { if (!T.has(naam)) { if (T.size > 12) T.delete(T.keys().next().value); T.set(naam, Promise.all([G.haal(`${G.map}stad/adres/${naam}.bin?v=304400`), G.haal(`${G.map}stad/verblijf/${naam}.bin?v=304400`)]).then(([a, b]) => ({ adres: a.kop, vormen: leesVormen(b, G.lees16) })).catch(e => { T.delete(naam); throw e; })); } return T.get(naam); };

  // ---- de buitenkant verbergen: de driehoeken van dit gebouw leeg in de indexbuffer van de tegel; d.ix houdt de echte ----
  const zetIx = (d, leeg) => { if (!d || d.weg || !d.ib) return; const [, , , s, n] = d.pand[P.i]; gl.bindVertexArray(null); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, d.ib); gl.bufferSubData(gl.ELEMENT_ARRAY_BUFFER, s * 4, leeg ? new Uint32Array(n) : d.ix.subarray(s, s + n)); };
  const verberg = () => { P.d = P.t.d; if (P.d) zetIx(P.d, true); M.opnieuw(); };
  // schoorstenen, dakkapellen en panelen van stadsdak.js: maat op nul zolang het gebouw open is. Die laag geeft zijn buffers niet, dus kijk mee bij het tekenen.
  const DAK = 14; let dak = null; const dakBuffers = new Map();
  const ontdak = () => { const b = gl.getVertexAttrib(2, gl.VERTEX_ATTRIB_ARRAY_BUFFER_BINDING); if (!b || dakBuffers.has(b)) return; const L = []; dakBuffers.set(b, L); gl.bindBuffer(gl.ARRAY_BUFFER, b); const f = new Float32Array(gl.getBufferParameter(gl.ARRAY_BUFFER, gl.BUFFER_SIZE) / 4); gl.getBufferSubData(gl.ARRAY_BUFFER, 0, f);
    for (let i = 0; i + DAK <= f.length; i += DAK) { const x = f[i], y = f[i + 1]; if (x < P.vak[0] || y < P.vak[1] || x > P.vak[2] || y > P.vak[3] || !P.vlak.some(p => inVlak(p, x, y) || totRand(p, x, y) < .4)) continue; L.push([(i + 4) * 4, f.slice(i + 4, i + 7)]); gl.bufferSubData(gl.ARRAY_BUFFER, (i + 4) * 4, new Float32Array(3)); } };
  const metDak = () => { if (dak) return; dak = M.haken().find(l => l.naam === 'stadsdak' && l.vast); if (!dak) return; const eigen = dak.vast; dak.vast = (...a) => { if (!P) return eigen(...a); const doe = gl.drawArraysInstanced; gl.drawArraysInstanced = (...q) => { ontdak(); doe.apply(gl, q); }; try { return eigen(...a); } finally { delete gl.drawArraysInstanced; } }; };
  const herdak = () => { for (const [b, L] of dakBuffers) if (L.length && gl.isBuffer(b)) { gl.bindBuffer(gl.ARRAY_BUFFER, b); for (const [o, v] of L) gl.bufferSubData(gl.ARRAY_BUFFER, o, v); } dakBuffers.clear(); };

  // ---- kaart ----
  const inDordt = () => P.id.startsWith('0505'); // gemeentenummer in het BAG-nummer: het archief heeft hier de vergunningen van Dordrecht
  const archief = (straat, nr) => { const d = mk('div', ''); if (inDordt()) d.append(mk('h3', 'Bouwtekeningen'), mk('p', 'Het archief heeft bouwvergunningen per adres. Tot en met 1960 staan de scans online.', 'dd-noot'), uit(`Zoek ${straat}${nr ? ' ' + nr : ''} in het Regionaal Archief`, zoekArchief(straat, nr), 'dd-archief')); return d; };
  const vlek = u => { const e = mk('i', '', 'dd-vlek'), k = KLEUR[u.functie.split(' en ')[0]] || KLEUR.overig; e.style.background = `rgb(${k.map(v => Math.round(v * 255)).join()})`; return e; };
  const orde = (a, b) => a.straat.localeCompare(b.straat) || a.num - b.num || a.nr.localeCompare(b.nr, 'nl', { numeric: true });
  const lijst = () => { const L = V.lijst(), d = mk('div', ''), ul = mk('ul', '', 'dd-adressen is-binnen'), een = new Set(L.map(u => u.straat)).size === 1; for (const u of [...L].sort(orde)) { const li = mk('li', ''), b = mk('button', ''); li.style.cssText = 'padding:0;border:0'; b.type = 'button'; const s = mk('small', m2(u.m2)), w = mk('span', u.functie); s.style.display = 'inline'; if (!een || L.length === 1) { b.style.gridTemplateColumns = '12px minmax(0, 1fr) auto'; b.style.rowGap = '0'; w.style.cssText = 'grid-area:2/2'; s.style.cssText = 'display:inline;grid-area:2/3'; } /* straat en nummer op een eigen regel */ b.append(vlek(u), mk('b', een && L.length > 1 ? u.nr : u.straat + ' ' + u.nr), w, s); if (w.style.gridArea) b.children[1].style.gridColumn = '2/4'; b.addEventListener('click', () => { const o = een_(u); U.toon(o); kaart.dataset.pand = ''; }); li.append(b); ul.append(li); }
    d.append(mk('h3', L.length === 1 ? 'In dit gebouw' : `In dit gebouw: ${L.length} adressen`), ul, mk('p', 'Klik in de lijst of in het gebouw. De verdeling over de verdiepingen is een schatting.', 'dd-noot')); return d; };
  // eiland.js vult de kaart met adres, gebruik en monument; daarna komt hier de lijst voor zijn lijst in de plaats
  const vul = nood => { if (!P || kaart.dataset.pand !== P.id) return; const h = kaart.querySelector('h2'); if (!P.deel) { if (h.textContent.startsWith('Bouwjaar')) { if (!nood) return; const L = [...V.lijst()].sort(orde); h.textContent = `${L[0].straat} ${L[0].nr}${L.length > 1 ? ' en meer' : ''}`; } const L = V.lijst(), n = new Set(L.map(u => u.num)); P.deel = lijst(); inh.insertBefore(P.deel, inh.lastElementChild); inh.append(archief(L[0].straat, n.size === 1 ? L[0].num : '')); inh.hidden = false; if (P.straal) requestAnimationFrame(direct); }
    if (inh.contains(P.deel)) for (const e of inh.querySelectorAll('.dd-adressen:not(.is-binnen)')) e.remove(); };
  new MutationObserver(() => vul()).observe(kaart, { childList: true, subtree: true });
  // een adres: geeft de kaart, en bewaart die van het gebouw om naar terug te gaan
  const een_ = u => { P.oud ||= { h: kaart.querySelector('h2').textContent, p: kaart.querySelector('p').textContent, d: [...inh.childNodes] }; V.kies(u.vorm.length ? u.k : -1); const n = V.lijst().length, b = mk('button', n > 1 ? `Terug naar het gebouw (${n} adressen)` : 'Terug naar het gebouw', 'dd-terug'); b.type = 'button'; b.dataset.binnen = P.id; b.addEventListener('click', terug);
    return { titel: `${u.straat} ${u.nr}`, tekst: [`${u.postcode.replace(/^(\d{4})/, '$1 ')}${inDordt() ? ' Dordrecht' : ''}`.trim(), `${groot(u.functie)}, ${m2(u.m2)}`, u.lagen.length ? `Waarschijnlijk ${laagnaam(u.lagen)} (schatting)` : '', groot(u.stand || ' ')].filter(s => s.trim()).join('\n'), delen: [b, archief(u.straat, u.num)] }; };
  const terug = () => { if (!P || !P.oud) return; const o = P.oud; P.oud = null; V.kies(-1); kaart.querySelector('h2').textContent = o.h; kaart.querySelector('p').textContent = o.p; kaart.dataset.pand = P.id; inh.replaceChildren(...o.d); inh.hidden = false; kaart.scrollTop = 0; vul(true); };

  // ---- openen en sluiten ----
  let straal = null; // waar je op de gevel klikte: het appartement op die plek staat meteen gekozen
  const direct = () => { const s = P && P.straal; if (!s || !P.deel || P.oud) return; P.straal = null; if (V.lijst().length < 2) return; const k = V.raak(...s); if (!k) return; const u = V.lijst()[k.k]; U.toon(een_(u)); kaart.dataset.pand = ''; };
  const sluit = () => { beurt++; if (!P) return; if (P.icoon) { G.icoonOpen = null; S.herstel(P.icoon.vervangt, false); } if (P.d && P.t.d === P.d) zetIx(P.d, false); herdak(); P = null; V.zet(-1); wisNummers(); M.opnieuw(); };
  const open = async (q, s) => { sluit(); const n = beurt, naam = q.t.naam; let t; try { t = await tegel(naam); } catch (e) { return console.warn('stadsverblijf', naam, e); }
    if (n !== beurt || kaart.hidden || kaart.dataset.pand !== q.id || !q.t.d) return; const A = t.adres.p[q.id], g = A && t.vormen(q.i); if (!g || g.u.length !== A.length) return;
    data.straat = t.adres.s; data.functie = A.map(a => functieVan(a[3])); data.pand = { [q.id]: { z: g.z, g: g.g, u: A.map(([s, nr, pc, , opp], k) => [s, nr, pc, k, opp, g.u[k].stand, g.u[k].vorm]) } }; PD.bag[0] = q.id; PD.z1[0] = q.z;
    V ||= maakVerblijf(gl, data, PD); const vlak = [g.g, ...g.u.flatMap(u => u.vorm.filter(v => v[0] === 0).map(v => v.slice(1)))].map(p => p.map(v => v / 10)), x = vlak.flatMap(p => p.filter((_, i) => i % 2 === 0)), y = vlak.flatMap(p => p.filter((_, i) => i % 2)), uiterst = (f, L) => L.reduce((a, b) => f(a, b));
    P = { id: q.id, i: q.i, t: q.t, d: null, vlak: vlak.length > 40 ? [vlak[0]] : vlak, vak: [uiterst(min, x) - 1, uiterst(min, y) - 1, uiterst(max, x) + 1, uiterst(max, y) + 1], deel: null, oud: null, straal: s }; V.zet(-1); V.zet(0); eigenKies(null); metDak(); if (q.icoon && V.lijst().length > 1) { P.icoon = q.icoon; G.icoonOpen = q.icoon.id; S.herstel(q.icoon.vervangt.filter(v => v !== q.id), true); } /* het nagetekende blok maakt plaats, de buren staan er dan als gewone blokken */ verberg(); vul(); setTimeout(() => { if (P && P.id === q.id) vul(true); }, 1500); requestAnimationFrame(kijk); };
  // de kaart is weg of gaat over iets anders: dan gaat het gebouw weer dicht
  let loopt = false; const kijk = () => { if (!P) { loopt = false; return; } const b = inh.querySelector('.dd-terug'); if (kaart.hidden || !(P.deel ? inh.contains(P.deel) : kaart.dataset.pand === P.id) && !(b && b.dataset.binnen === P.id)) { sluit(); loopt = false; return; } if (performance.now() - gezien > 400) wisNummers(); loopt = true; requestAnimationFrame(kijk); };
  const eigenKies = S.kies, eigenOp = S.op; S.kies = q => { eigenKies(q); if (q && !q.dicht) open(q, straal); straal = null; }; // 'dicht': eerst de kaart, het gebouw gaat pas open met de knop (stadsrecon.js)
  S.op = (...a) => { straal = [[...a[0]], [...a[1]]]; const D = P && P.d && P.d === P.t.d && P.d.doos; if (!D) return eigenOp(...a); const q = D[P.i]; D[P.i] = [9e9, 9e9, 9e9, 9e9, 9e9, 9e9]; try { return eigenOp(...a); } finally { D[P.i] = q; } }; // door de verborgen buitenkant heen klikken
  addEventListener('keydown', e => { if (e.key === 'Escape' && P && !M.inVoet() && !/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) { kaart.hidden = true; sluit(); } });

  // ---- huisnummers op de blokken: alleen wat je van hieruit ziet ----
  const bord = []; let zicht = [], stand = '', laatst = 0; const wisNummers = () => { zicht = []; stand = ''; for (const b of bord) b.hidden = true; };
  const nummers = () => { const c = G.cam, gek = V.keus(), s = [c.x, c.y, c.z, c.az, c.el, c.d].map(v => v.toFixed(2)).join() + (gek ? gek.k : '') + $('beeld').clientWidth, t = performance.now(), bb = $('beeld').clientWidth, hh = $('beeld').clientHeight;
    if (s !== stand && t - laatst > 120) { stand = s; laatst = t; zicht = []; const oog = G.oog(), L = V.lijst(), bezet = []; let proef = 0; const ver = u => { const m = V.midden(u.k); return hypot(m[0] - oog[0], m[1] - oog[1], m[2] - oog[2]); }, R = L.filter(u => u !== gek && u.vorm.length).map(u => [ver(u), u]).sort((a, b) => a[0] - b[0]).map(r => r[1]); /* dichtbij eerst: die zie je */ for (const u of gek ? [gek, ...R] : R) { if (zicht.length > 70 || proef > 120) break; if (!u.vorm.length) continue; const m = V.midden(u.k), q = m && G.scherm(...m); if (!q || q[0] < 0 || q[1] < 0 || q[0] > bb || q[1] > hh || bezet.some(b => abs(b[0] - q[0]) < 36 && abs(b[1] - q[1]) < 22)) continue; if (u !== gek) { proef++; const d = m.map((v, i) => v - oog[i]), l = hypot(...d), r = V.raak(oog, d.map(v => v / l)); if (!r || r.k !== u.k) continue; } bezet.push(q); zicht.push([u, m]); } }
    let n = 0; for (const [u, m] of zicht) { const q = G.scherm(...m); if (!q) continue; let b = bord[n]; if (!b) { b = mk('button', '', 'dd-nr'); b.type = 'button'; b.addEventListener('click', () => { if (!P) return; U.toon(een_(b.u)); kaart.dataset.pand = ''; }); $('namen').append(b); bord.push(b); } if (b.u !== u) { b.u = u; b.textContent = u.nr; b.setAttribute('aria-label', `${u.straat} ${u.nr}, ${u.functie}`); } b.classList.toggle('is-gekozen', u === gek); b.hidden = false; b.style.transform = `translate(${q[0]}px,${q[1]}px) translate(-50%,-50%)`; n++; }
    for (; n < bord.length; n++) bord[n].hidden = true; };

  return {
    levend: PV => { if (!P) return; if (P.t.d !== P.d) verberg(); if (!G.LAAG.gebouwen) return; V.teken(PV); gezien = performance.now(); nummers(); },
    kies: (oog, r, tot) => { if (!P || !G.LAAG.gebouwen) return null; const k = V.raak(oog, r, tot); return k && { t: k.t, bag: [P.id], tegel: P.t.naam, ...een_(V.lijst()[k.k]) }; },
    open, sluit, staat: () => P && { id: P.id, adressen: V.lijst().length, driehoeken: V.maat().PV / 3, weg: [...dakBuffers.values()].reduce((s, L) => s + L.length, 0) }
  };
};
