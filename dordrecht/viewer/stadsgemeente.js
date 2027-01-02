// Gemeentelagen voor heel Dordrecht: bekendmakingen en projecten als spelden, en grondkaarten met bestemming, archeologie, stadsgezicht en parkeren.
// Gegevens: bouw/stadsgemeente.py. Het indelen van een bericht (soort, stand, lopend) gaat met dezelfde functies als bij het station.
import { bezwaarBlok } from './diensten.js?v=304500';
import { zaken, lees, erin, LAGEN, STAND, datum } from './gemeente.js?v=304500';

export const SOORT = ['lopend', 'besluit', 'werk', 'verkeer', 'evenement', 'oud'];
export const NAAM = { ...Object.fromEntries(Object.entries(LAGEN).map(([k, l]) => [k, l.naam])), oud: 'Eerder' }, KLEUR = { ...Object.fromEntries(Object.entries(LAGEN).map(([k, l]) => [k, l.kleur])), oud: '#8A8F98' };
const PRIVE = /gehandicapt|invalide|rolstoel|mantelzorg|medische|adresonderzoek|uitschrijving|bestuursdwang|dwangsom/i; // zegt iets over een bewoner; dezelfde lijst als in het bouwscript
const STIP = [-30, -12, -12, -30, 12, -30, 30, -12, 30, 12, 12, 30, -12, 30, -30, 12], JAAR = 365;

// berichten [id, titel, type, dag, x, y, ringen] worden zaken met een plek; zonder x en y geldt een bericht voor een groot gebied
export function indelen(berichten, nu = Date.now()) {
  const L = [], groot = [];
  for (const [id, titel, type, dag, x, y, r] of berichten) { if (PRIVE.test(titel)) continue;
    if (x === undefined) { const l = lees(titel, type), oud = (nu - Date.parse(dag)) / 864e5; if (oud < JAAR) groot.push({ k: id, wat: l.wat, waar: l.waar, soort: l.soort, stand: l.stand, dag, laag: 'groot', stappen: [{ id, stand: l.stand, dag, titel }] }); continue; }
    const vorm = r.length ? r : [STIP.slice()]; vorm.c = [x, y]; vorm.stip = !r.length; L.push([id, titel.replace(/\b9003(?=Z-\d)/, ''), type, dag, vorm]); } // hetzelfde zaaknummer komt met en zonder 9003 ervoor voor
  const Z = zaken(L, nu); for (const z of Z) { z.c = z.vorm.c; z.plek = [z.plek[0] + z.c[0], z.plek[1] + z.c[1]]; z.laag ||= 'oud'; }
  return { Z, groot: groot.sort((a, b) => a.dag < b.dag ? 1 : -1) };
}

// een kwartboom over de zaken: van ver weg telt een vak als een bolletje, dichterbij valt het uiteen
export const MAAT = 32768, KLEINST = 8;
export function boom(items, x0 = -MAAT / 2, y0 = -MAAT / 2, s = MAAT) {
  const n = { x0, y0, s, items, x: 0, y: 0, vakken: null }; for (const i of items) { n.x += i.plek[0]; n.y += i.plek[1]; } n.x /= items.length || 1; n.y /= items.length || 1; return n;
}
export function vakken(n) {
  if (n.vakken || n.items.length < 2 || n.s <= KLEINST) return n.vakken; const h = n.s / 2, d = [[], [], [], []]; for (const i of n.items) d[(i.plek[0] >= n.x0 + h ? 1 : 0) + (i.plek[1] >= n.y0 + h ? 2 : 0)].push(i);
  return n.vakken = d.map((l, k) => l.length ? boom(l, n.x0 + (k & 1) * h, n.y0 + (k >> 1) * h, h) : null).filter(Boolean);
}
// welke groepen er te zien zijn; elke zaak in beeld zit in precies een groep
export function groepen(wortel, scherm, hoogte, pix, bb, hh, grens = 130) {
  const uit = [], langs = n => { if (!n.items.length) return; const p = scherm(n.x, n.y, hoogte(n)), v = n.s > KLEINST && n.items.length > 1; if (!p) { if (v) for (const q of vakken(n)) langs(q); return; }
    const m = n.s * pix / p[2]; if (p[0] < -m || p[1] < -m || p[0] > bb + m || p[1] > hh + m) return; if (v && m > grens) { for (const q of vakken(n)) langs(q); return; } if (p[0] > 0 && p[1] > 30 && p[0] < bb && p[1] < hh) uit.push({ n, p }); };
  langs(wortel); return uit;
}
// spelden neerzetten zonder overlap: past de naam niet, dan een stip; past die ook niet, dan telt hij mee bij de buur
export function schik(G, max = 80) {
  const uit = [], raakt = v => uit.find(q => q.v[0] < v[2] && q.v[2] > v[0] && q.v[1] < v[3] && q.v[3] > v[1]);
  for (const g of G) { const [x, y] = g.p, een = g.items.length === 1; let v = null, vorm = 'bol';
    if (een) { const w = g.naam.length * 7.4 + 38; v = [x - w / 2, y - 42, x + w / 2, y - 2]; vorm = 'naam'; if (raakt(v)) { v = [x - 9, y - 9, x + 9, y + 9]; vorm = 'stip'; } } else { const r = straal(g.items.length); v = [x - r - 2, y - r - 2, x + r + 2, y + r + 2]; }
    const b = raakt(v); if (b) { b.items = b.items.concat(g.items); if (b.vorm !== 'bol') { b.vorm = 'bol'; } continue; } if (uit.length < max) uit.push({ ...g, v, vorm }); }
  return uit;
}
export const straal = n => Math.round(14 + 5 * Math.log10(n));

// tarieven: op een datum geldt de regel die dan al begonnen is
export const tariefOp = (T, dag) => (T || []).filter(t => t[0] <= dag).at(-1)?.[1] || [];

const HEK_V = '#version 300 es\nlayout(location=0) in vec4 a; uniform mat4 PV; uniform float h; out float k; void main(){ k=a.w; gl_Position=PV*vec4(a.xy,a.z+a.w*h,1.); }';
const HEK_F = '#version 300 es\nprecision highp float; uniform vec3 kleur; in float k; out vec4 uit; void main(){ float a=mix(.75,.08,k)+smoothstep(.06,.0,k)*.25; uit=vec4(kleur*a,a); }';
const KAARTEN = 'gemeentekaart';

export const maakLaag = async (G, U) => {
  const { gl } = G, { $, mk, uit, M } = U, map = new URL('stad/gemeente/', import.meta.url).href, V = '?v=304500', rgb = k => [1, 3, 5].map(i => parseInt(k.slice(i, i + 2), 16) / 255);
  const json = u => fetch(map + u + V).then(r => { if (!r.ok) throw new Error(u); return r.json(); }), INFO = await json('kaarten.json');
  const aanB = { zaak: false, project: false }, soort = new Set(['lopend', 'besluit', 'werk', 'verkeer', 'evenement']); let ruw = null, Z = [], groot = [], wortel = null, sleutel = '', live = '', stuk = false, gekozen = null, titelNu = '', hek = null, laatst = 0, laatsteBeeld = 0;
  const kleurVan = z => z.stand === 'geweigerd' || z.stand === 'gestopt' ? '#D33A3A' : z.laag === 'project' ? z.stand === 'klaar' ? '#6B8F8D' : KLEUR.project : KLEUR[z.laag] || KLEUR[z.soort] || KLEUR.oud;
  const P = INFO.project.map(([naam, stand, tekst, url, x, y]) => ({ laag: 'project', naam, stand, tekst, url, plek: [x, y] })), inKern = z => Math.abs(z.plek[0]) < G.KERN[0] && Math.abs(z.plek[1]) < G.KERN[1];
  const plaats = z => z.naam || z.waar || (z.soort === 'verkeer' ? 'Verkeersbesluit' : z.soort === 'evenement' ? 'Evenement' : z.wat || 'Bekendmaking'), kort = z => { const s = plaats(z).split(/,| en omgeving| t\/m | kadastraal/)[0].trim(); return s.length > 32 ? s.slice(0, 30).trim() + '…' : s; };
  // het tabblad Gemeente toont het stationsgebied zelf al; staat daar iets aan, dan hier niet nog eens
  const dubbel = () => { const g = M.gemeente && M.gemeente(); return !!(g && g.aan.size); };
  const plant = () => { const d = dubbel(), s = [aanB.zaak, d, ...soort].join(); if (s === sleutel && wortel) return; sleutel = s; wortel = boom(aanB.zaak ? Z.filter(z => soort.has(z.laag) && !(d && inKern(z))) : []); };

  // ---- kaart met uitleg ----
  const open = () => !$('kaart').hidden && $('kaart').querySelector('h2').textContent === titelNu, toon = (titel, tekst, delen) => { titelNu = titel; U.toon({ titel, tekst, delen }); };
  const chip = (t, k) => { const e = mk('span', t, 'dd-chip'); e.style.setProperty('--k', k); return e; }, knop = (t, f) => { const b = mk('button', t, 'dd-terug'); b.type = 'button'; b.addEventListener('click', f); return b; };
  const bericht = id => `https://zoek.officielebekendmakingen.nl/${encodeURIComponent(id)}.html`;
  function vel(z) { const d = mk('div', '', 'dd-gemitem'); d.append(chip(z.laag === 'project' ? z.stand === 'klaar' ? 'Project, klaar' : 'Project' : STAND[z.stand] + (z.oud > JAAR && /aangevraagd|verlengd/.test(z.stand) ? ', geen besluit gevonden' : ''), kleurVan(z)));
    if (z.laag === 'project') { d.append(mk('p', z.tekst), uit('Lees meer bij de gemeente', z.url)); return d; }
    d.append(mk('b', z.wat)); const ul = mk('ul', '', 'dd-stappen'); for (const s of [...z.stappen].reverse()) { const li = mk('li', ''); li.append(uit(`${datum(s.dag)}: ${STAND[s.stand].toLowerCase()}`, bericht(s.id))); ul.append(li); } d.append(ul); const bz = bezwaarBlok(mk, z, bericht(z.stappen.at(-1).id)); if (bz) d.append(bz); return d; }
  function kies(z, heen, terug) { gekozen = z; bouwHek(z); laatst = 0; const D = [vel(z)]; if (terug) D.unshift(knop('Terug naar de lijst', () => { gekozen = null; bouwHek(null); terug(); })); toon(plaats(z), z.laag === 'project' || z.laag === 'groot' ? '' : NAAM[z.laag] + (z.laag === 'oud' ? ', langer dan een jaar geleden' : ''), D);
    if (heen && z.plek) U.vlieg({ x: z.plek[0], y: z.plek[1], z: G.hoogte(...z.plek), el: 40, d: Math.max(130, Math.min(700, Math.sqrt(z.m2 || 2500) * 2.6)) }); }
  function lijst(titel, tekst, L, heen = true) { gekozen = null; bouwHek(null); const ul = mk('ul', '', 'dd-gemlijst'), terug = () => lijst(titel, tekst, L, heen); for (const z of L.slice(0, 100)) { const li = mk('li', ''), b = mk('button', ''), s = mk('i', '', 'dd-vlek'); b.type = 'button'; s.style.background = kleurVan(z); b.append(s, mk('b', plaats(z)), mk('span', z.laag === 'project' ? z.tekst : z.wat), mk('small', z.dag ? `${STAND[z.stand]}, ${datum(z.dag)}` : z.stand === 'klaar' ? 'Klaar' : 'Loopt')); b.addEventListener('click', () => kies(z, heen, terug)); li.append(b); ul.append(li); }
    toon(titel, tekst, L.length > 100 ? [ul, mk('p', `Je ziet de nieuwste 100 van ${L.length}.`, 'dd-noot')] : [ul]); }
  const nieuwst = L => [...L].sort((a, b) => (a.dag || '') < (b.dag || '') ? 1 : -1), tel = (n, e, m) => `${n.toLocaleString('nl-NL')} ${n === 1 ? e : m}`;
  function klik(g) { if (g.items.length === 1) return kies(g.items[0], false); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const { plek: [x, y] } of g.items) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } const m = Math.hypot(x1 - x0, y1 - y0), x = (x0 + x1) / 2, y = (y0 + y1) / 2;
    if (m > 25) { const d = Math.min(G.cam.d * .55, Math.max(140, m * 1.5)); U.vlieg({ x, y, z: G.hoogte(x, y), d, el: Math.max(38, Math.min(60, G.cam.el)) }); } if (m <= 25 || g.items.length <= 40) lijst(m <= 25 ? 'Op deze plek' : 'In dit gebied', tel(g.items.length, 'onderwerp', 'onderwerpen') + ', nieuwste eerst', nieuwst(g.items), false); }

  // ---- spelden ----
  const bord = [], weg = n => { for (; n < bord.length; n++) if (!bord[n].hidden) bord[n].hidden = true; }, max = G.klein ? 32 : 80;
  const dak = z => { if (z.dak !== undefined && (z.dak !== null || z.kans > 3)) return z.dak || 0; z.kans = (z.kans || 0) + 1; const h = G.hoogte(...z.plek), o = M.omgeving(), q = o && o.op([z.plek[0], z.plek[1], h + 180], [0, 0, -1], 180); z.dak = q ? Math.max(0, 180 - (q.t_ ?? q.t ?? 180)) : null; return z.dak || 0; };
  const top = n => { const z = n.items[0]; return n.items.length === 1 ? z.hoog ??= G.hoogte(...z.plek) + 6 : n.hoog ??= G.hoogte(n.x, n.y) + 8; };
  const smul = (g) => { const t = {}; for (const z of g.items) { const k = kleurVan(z); t[k] = (t[k] || 0) + 1; } let a = 0; return 'conic-gradient(' + Object.entries(t).sort((p, q) => q[1] - p[1]).map(([k, n]) => `${k} ${a}turn ${a += n / g.items.length}turn`).join() + ')'; };
  function zet(b, g) { const een = g.vorm !== 'bol', z = g.items[0], s = b.style; b.g = g; const naam = g.vorm === 'naam' ? g.naam : g.vorm === 'bol' ? String(g.items.length) : '', sl = g.vorm + naam + (een ? kleurVan(z) + (z === gekozen) : g.items.map(z => z.laag[0]).join('')); b.hidden = false; if (b.sl !== sl) { b.sl = sl; b.setAttribute('aria-label', een ? `${plaats(z)}: ${z.wat || z.tekst}` : tel(g.items.length, 'onderwerp', 'onderwerpen') + ' bij elkaar'); b.title = een && g.vorm === 'stip' ? kort(z) : '';
      b.className = een && g.vorm === 'naam' ? 'dd-naam dd-speld' + (z === gekozen ? ' is-gekozen' : '') : 'dd-bol'; s.cssText = ''; if (g.vorm === 'naam') { b.replaceChildren(naam); s.setProperty('--k', kleurVan(z)); } else { const r = een ? 8 : straal(g.items.length); s.cssText = `position:absolute;left:0;top:0;padding:0;border:0;border-radius:50%;cursor:pointer;pointer-events:auto;display:grid;place-items:center;width:${2 * r}px;height:${2 * r}px;background:${een ? kleurVan(z) : smul(g)};box-shadow:0 0 0 ${een ? 2 : 1}px #fff,0 2px 8px rgb(10 16 34 / .45)`; const e = mk('span', naam); if (!een) e.style.cssText = `display:grid;place-items:center;width:${2 * r - 9}px;height:${2 * r - 9}px;border-radius:50%;background:#fff;color:#1c1e28;font:600 ${g.items.length > 999 ? 11 : 12.5}px var(--font-body)`; b.replaceChildren(e); } }
    if (g.vorm !== 'naam') s.display = 'grid'; s.transform = `translate(${g.p[0].toFixed(1)}px,${g.p[1].toFixed(1)}px) translate(-50%,${g.vorm === 'naam' ? 'calc(-100% - 10px)' : '-50%'})`; }
  function spelden(S) { const nu = performance.now(); if (nu - laatst < 90) return; laatst = nu; if (M.inVoet && M.inVoet() && !gekozen) return weg(0); const bb = $('beeld').clientWidth, hh = $('beeld').clientHeight, pix = S.f * hh / 2; if (gekozen && !open()) { gekozen = null; bouwHek(null); } plant(); const L = [];
    const los = z => { const n = { x: z.plek[0], y: z.plek[1], items: [z] }, p = G.scherm(z.plek[0], z.plek[1], top(n) + (z.dak || 0)); if (p && p[0] > 0 && p[1] > 30 && p[0] < bb && p[1] < hh) L.push({ items: [z], naam: kort(z), p }); };
    if (gekozen && gekozen.plek) los(gekozen); if (aanB.project) { const d = dubbel() && M.gemeente().aan.has('project'); for (const z of P) if (z !== gekozen && !(d && inKern(z))) los(z); }
    if (aanB.zaak) { const D = groepen(wortel, G.scherm, n => top(n) + (n.items.length === 1 ? n.items[0].dak || 0 : 0), pix, bb, hh, G.klein ? 110 : 130).map(({ n, p }) => ({ items: n.items, naam: n.items.length === 1 ? kort(n.items[0]) : '', p })).filter(g => g.items[0] !== gekozen || g.items.length > 1); for (const g of D) if (g.items.length === 1 && g.p[2] < 700) dak(g.items[0]); D.sort((a, b) => b.items.length - a.items.length || a.p[2] - b.p[2]); L.push(...D); }
    const T = schik(L, max); T.forEach((g, i) => { let b = bord[i]; if (!b) { b = document.createElement('button'); b.type = 'button'; b.addEventListener('click', () => klik(b.g)); $('namen').append(b); bord.push(b); } zet(b, g); }); weg(T.length); for (const b of bord) if (b.hidden) b.style.display = 'none'; else if (b.style.display === 'none') b.style.display = ''; }

  // ---- omtrek van het gekozen bericht als doorschijnend hek ----
  let ph = null, hb = null, hv = null; function bouwHek(z) { hek = null; if (!z || !z.vorm || !z.c) return; const v = []; for (const r of z.vorm) for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) { const ax = z.c[0] + r[j] / 10, ay = z.c[1] + r[j + 1] / 10, bx = z.c[0] + r[i] / 10, by = z.c[1] + r[i + 1] / 10, n = Math.min(80, Math.ceil(Math.hypot(bx - ax, by - ay) / 5)) || 1; let vx = ax, vy = ay, vz = G.hoogte(ax, ay); for (let k = 1; k <= n; k++) { const x = ax + (bx - ax) * k / n, y = ay + (by - ay) * k / n, h = G.hoogte(x, y); v.push(vx, vy, vz, 0, x, y, h, 0, x, y, h, 1, vx, vy, vz, 0, x, y, h, 1, vx, vy, vz, 1); vx = x; vy = y; vz = h; } }
    if (!hb) { hb = gl.createBuffer(); hv = gl.createVertexArray(); gl.bindVertexArray(hv); gl.bindBuffer(gl.ARRAY_BUFFER, hb); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 16, 0); gl.bindVertexArray(null); } gl.bindBuffer(gl.ARRAY_BUFFER, hb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.DYNAMIC_DRAW); hek = { n: v.length / 4, kleur: rgb(kleurVan(z)), z }; }
  function tekenHek(PV) { ph ||= G.maak(HEK_V, HEK_F); gl.useProgram(ph.p); gl.uniformMatrix4fv(ph.u.PV, false, PV); gl.uniform3fv(ph.u.kleur, hek.kleur); gl.uniform1f(ph.u.h, Math.max(3, Math.min(20, G.cam.d * .02))); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); const c = gl.isEnabled(gl.CULL_FACE); if (c) gl.disable(gl.CULL_FACE); gl.bindVertexArray(hv); gl.drawArrays(gl.TRIANGLES, 0, hek.n); gl.bindVertexArray(null); if (c) gl.enable(gl.CULL_FACE); gl.depthMask(true); gl.disable(gl.BLEND); }
  const beeld = (PV, S) => { const nu = performance.now(); if (nu === laatsteBeeld) return; laatsteBeeld = nu; spelden(S); if (hek) tekenHek(PV); };
  // bij een oude kaart of het losse stationsmodel worden stadslagen niet getekend: dan ook geen spelden
  setInterval(() => { if (bord.length && !bord[0].hidden && !document.hidden && performance.now() - laatsteBeeld > 700) { weg(0); for (const b of bord) b.style.display = 'none'; } }, 400);

  // ---- gegevens ----
  const verdeel = () => { const r = indelen([...ruw.values()]); Z = r.Z; groot = r.groot; wortel = null; telOp(); }, haal = async () => { if (ruw) return; const { kop } = await G.haal(map + 'berichten.bin' + V); ruw = new Map(kop.berichten.map(b => [b[0], b])); ruw.stand = kop.stand; verdeel(); };
  // nieuwe berichten sinds het bestand, rechtstreeks bij de landelijke bekendmakingen; er gaat niets over de bezoeker mee
  const ververs = async () => { const q = `c.product-area=="officielepublicaties" AND w.ligtInGemeente=="Dordrecht" AND dt.modified>="${ruw.stand}"`; let n = 1; for (let s = 1; s <= n && s < 3000; s += 100) { const r = await fetch('https://repository.overheid.nl/sru?operation=searchRetrieve&version=2.0&maximumRecords=100&startRecord=' + s + '&query=' + encodeURIComponent(q), { credentials: 'omit', referrerPolicy: 'no-referrer' }); if (!r.ok) throw Error(r.status); const x = new DOMParser().parseFromString(await r.text(), 'application/xml'), alle = (e, t) => [...e.getElementsByTagNameNS('*', t)], t = (e, k) => alle(e, k)[0]?.textContent.trim() || ''; n = +t(x, 'numberOfRecords') || 0;
      for (const e of alle(x, 'record')) { const id = t(e, 'identifier'), p = plekVan(alle(e, 'geometrie').map(g => g.textContent)); if (id && p) ruw.set(id, [id, t(e, 'title').replace(/\s+/g, ' '), t(e, 'type'), t(e, 'available'), ...p]); } } live = new Date().toLocaleDateString('sv'); verdeel(); };

  // ---- paneel ----
  const paneel = mk('div', ''); paneel.hidden = true; paneel.style.cssText = 'padding:0 0 8px 28px'; const vinkjes = {}, noot = mk('p', '');
  for (const s of SOORT) { const e = mk('label', ''), i = document.createElement('input'), v = mk('i', '', 'dd-vlek'), n = mk('small', ''); i.type = 'checkbox'; i.checked = soort.has(s); v.style.cssText = `flex:none;background:${KLEUR[s]};border-radius:3px`; n.style.cssText = 'margin-left:auto;color:#6A6058;font-variant-numeric:tabular-nums'; e.style.minHeight = '30px'; e.append(i, v, s === 'oud' ? 'Ouder, sinds juli 2024' : NAAM[s], n); i.addEventListener('change', () => { i.checked ? soort.add(s) : soort.delete(s); laatst = 0; }); vinkjes[s] = n; paneel.append(e); }
  const grootKnop = mk('button', '', 'dd-knop'), projKnop = mk('button', 'Lijst met projecten', 'dd-knop'); for (const b of [grootKnop, projKnop]) { b.type = 'button'; b.style.cssText = 'min-height:44px'; } projKnop.hidden = true; paneel.append(grootKnop, noot);
  const projecten = () => lijst('Projecten van de gemeente', tel(P.length, 'project', 'projecten') + ', kort in eigen woorden', [...P].sort((a, b) => (a.stand === 'klaar') - (b.stand === 'klaar') || a.naam.localeCompare(b.naam)));
  grootKnop.addEventListener('click', () => lijst('Voor een groter gebied', 'Besluiten die gelden voor een wijk of de hele stad, laatste jaar, nieuwste eerst', groot, false)); projKnop.addEventListener('click', projecten);
  const telOp = () => { const t = {}; for (const z of Z) t[z.laag] = (t[z.laag] || 0) + 1; for (const s of SOORT) vinkjes[s].textContent = (t[s] || 0).toLocaleString('nl-NL'); grootKnop.textContent = `Voor een groter gebied (${groot.length})`; noot.textContent = live ? 'Bekendmakingen bijgewerkt tot vandaag.' : stuk ? `Bekendmakingen tot en met ${datum(ruw.stand)}. Nieuwere zijn nu niet te laden.` : `Bekendmakingen tot en met ${datum(ruw.stand)}.`; };
  const dicht = () => { if (gekozen) { gekozen = null; bouwHek(null); } if (titelNu && open()) $('kaartweg').click(); };
  const schakel = async a => { aanB.zaak = a; laatst = 0; paneel.hidden = !a; if (!a) { if (!gekozen || gekozen.laag !== 'project') dicht(); if (!aanB.project) weg(0); for (const b of bord) if (b.hidden) b.style.display = 'none'; return; } if (!ruw) noot.textContent = 'Bekendmakingen laden…'; try { await haal(); } catch (e) { console.warn('bekendmakingen', e); noot.textContent = 'De bekendmakingen zijn nu niet te laden. Zet het vakje uit en weer aan.'; return; } if (!live && !stuk) ververs().catch(() => { stuk = true; telOp(); }); };

  // projecten hebben een eigen vakje, onder dat van de vergunningen
  M.hang({ naam: 'stadsprojecten', laag: 'stadsprojecten', aan: false, levend: beeld });
  const pl = mk('label', ''), pi = document.createElement('input'); pi.type = 'checkbox'; pi.dataset.stadslaag = 'stadsprojecten'; pl.append(pi, ' Projecten van de gemeente'); pi.addEventListener('change', () => { aanB.project = pi.checked; laatst = 0; projKnop.hidden = !pi.checked; M.zetLaag('stadsprojecten', pi.checked); if (pi.checked) projecten(); else { if (gekozen && gekozen.laag === 'project' || titelNu === 'Projecten van de gemeente') dicht(); if (!aanB.zaak) { weg(0); for (const b of bord) b.style.display = 'none'; } } M.opnieuw(); });
  const onder = mk('div', ''); onder.append(paneel, pl, projKnop);

  // ---- grondkaarten in de keuzelijst Grond ----
  const keus = $('grondkaart'), PAD = '../gemeente/'; for (const [n, k] of Object.entries(INFO.kaart)) if (![...keus.options].some(o => o.value === PAD + n)) { const o = mk('option', k.naam); o.value = PAD + n; keus.append(o); }
  const welke = () => keus.value.startsWith(PAD) ? keus.value.slice(PAD.length) : ''; keus.addEventListener('change', () => { const k = INFO.kaart[welke()]; U.eiland.extraLegenda(KAARTEN, k || null); if (k) tabel(welke()).catch(e => console.warn('kaart', e)); });
  const TB = {}, tabel = n => TB[n] ||= G.haal(map + n + '.bin' + V).then(({ kop, B }) => TB[n] = { ...kop, a: G.lees16(B, kop.i, kop.n[0] * kop.n[1]) }).catch(e => { delete TB[n]; throw e; }); // na het laden staat de tabel zelf in TB
  const grond = (o, r, tot) => { if (r[2] >= 0) return null; for (let t = 0, v = 0; t < tot && t < 15000;) { const x = o[0] + r[0] * t, y = o[1] + r[1] * t, h = o[2] + r[2] * t - G.hoogte(x, y); if (h <= .05) return [x, y, t]; v = t; t += Math.max(.3, h * .6); if (t === v) break; } return null; };
  M.hang({ naam: KAARTEN, kies(o, r, tot) { const n = welke(), T = TB[n]; if (!n || !T || !T.a) return null; const p = grond(o, r, tot); if (!p) return null; const i = Math.floor((p[0] - T.x) / T.cel), j = Math.floor((p[1] - T.y) / T.cel), k = i >= 0 && j >= 0 && i < T.n[0] && j < T.n[1] ? T.a[j * T.n[0] + i] : 0; if (!k) return null; return { t: p[2], ...uitleg(n, T.rij[k - 1], INFO.kaart[n]) }; } });
  function uitleg(n, r, K) {
    if (n === 'parkeren') { const dag = new Date(M.naarUtc ? M.naarUtc(M.echt()) : Date.now()).toISOString().slice(0, 10).replace(/-/g, ''), D = []; for (const [naam, soort, T] of r) { const L = tariefOp(T, dag), d = mk('div', '', 'dd-gemitem'); d.append(mk('b', naam)); for (const s of L) d.append(mk('p', s)); if (soort) d.append(mk('p', soort)); D.push(d); } D.push(uit('Parkeren bij de gemeente', 'https://cms.dordrecht.nl/Inwoners/Overzicht_Inwoners/Parkeren_verkeer_en_vervoer')); return { titel: 'Parkeren', tekst: '', delen: D }; }
    if (n === 'stadsgezicht') return { titel: r[0], tekst: `Beschermd stadsgezicht, aangewezen in ${r[1]}`, delen: [uit('Bekijk bij de Rijksdienst', r[2])] };
    const [groep, naam, plan, jaar, url] = r; return { titel: naam, tekst: `${n === 'archeologie' ? 'Archeologie in het bestemmingsplan' : 'Bestemmingsplan'} ${plan} (${jaar}), nu onderdeel van het omgevingsplan`, delen: /^https:\/\//.test(url) ? [uit('Regels bekijken', url)] : [] }; }

  const zoek = t => { t = t.trim().toLowerCase(); return t.length < 3 ? [] : P.filter(p => p.naam.toLowerCase().includes(t)).slice(0, 4).map(p => ({ naam: p.naam, bij: 'project van de gemeente', x: p.plek[0], y: p.plek[1], d: 420, soort: 'project' })); };
  return { laag: 'stadsgemeente', knop: 'Vergunningen en besluiten in heel Dordrecht', aan: false, schakel, paneel: onder, levend: beeld, zoek, berichten: async zet => { await haal(); zet(ruw.values()); if (!live) await ververs().then(() => zet(ruw.values())).catch(() => {}); } /* voor evenementen.js */, proef: () => ({ Z, groot, P, bord, kies, get gekozen() { return gekozen; } }) };
};

// WKT van een bericht naar [x, y, ringen], of [] voor een groot gebied, of null zonder plek
export function plekVan(wkt) {
  const R = [], S = []; for (const w of wkt) { for (const d of w.match(/\([^()]+\)/g) || []) { const p = d.slice(1, -1).split(',').map(q => q.trim().split(/\s+/).map(Number)).filter(q => Number.isFinite(q[0]) && Number.isFinite(q[1])).map(([x, y]) => [x - 105300, y - 424575]); if (!p.length) continue; if (/POLYGON/i.test(w) && p.length > 3) R.push(p); else S.push(...p); } }
  const A = R.length ? R.flat() : S; if (!A.length) return null; let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [x, y] of A) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } if (x1 < -3300 || x0 > 15200 || y1 < -10575 || y0 > 1925) return null;
  let m2 = 0; for (const r of R) for (let i = 0, j = r.length - 1; i < r.length; j = i++) m2 += (r[j][0] * r[i][1] - r[i][0] * r[j][1]) / 2; if (Math.abs(m2) >= 4e5) return []; const c = R.length ? [Math.round((x0 + x1) / 2), Math.round((y0 + y1) / 2)] : S[S.length >> 1].map(Math.round);
  return [c[0], c[1], R.map(r => { const q = r.map(([x, y]) => [Math.round((x - c[0]) * 10), Math.round((y - c[1]) * 10)]); if (q[0][0] === q.at(-1)[0] && q[0][1] === q.at(-1)[1]) q.pop(); return q.flat(); }).filter(r => r.length > 5)];
}
export { erin };
