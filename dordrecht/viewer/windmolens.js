// Windmolens met draaiende wieken: de vier langs de Dordtse Kil en alle andere die je vanuit Dordrecht aan de horizon kunt zien.
// Plek, ashoogte, middellijn van de wieken en vermogen: RIVM (stad/windmolens.json, gemaakt door bouw/windmolens.py). De stand komt uit de windrichting en het
// toerental uit de windsnelheid van dat moment. Geschat: de vorm van toren, gondel en wiek, de kleuren, het verband tussen wind en toerental en de rode lichten.
import { maakEenvoud, inpakken, bindEenvoud } from './eenvoud.js?v=304800';
const { sin, cos, PI, hypot, min, max, abs, sqrt, atan2, round } = Math, klem = (v, a, b) => max(a, min(b, v));

// ---- gedrag ----
// wind op ashoogte uit de wind op 10 m (machtsregel voor open land)
export const opHoogte = (wind, as) => wind * (max(as, 10) / 10) ** .16;
// hoeksnelheid in rad/s: onder 2,5 m/s staat hij bijna stil, daarna 7 keer de windsnelheid aan de punt, tot 78 m/s; bij storm (25 m/s) gaat hij uit de wind
export const toeren = (wind, as, diam) => { const v = opHoogte(wind, as), R = diam / 2; return v < 2.5 ? .02 * v : v > 25 ? .06 : min(7 * v, 78) / R; };
// hoek van de as in het platte vlak: de wieken kijken de wind in; r = waar de wind heen waait
export const naarWind = r => atan2(-r[1], -r[0]);
// waar een straal de molen raakt: de toren als een dunne paal, de wieken als een schijf; afstand of null
export const raakt = (m, o, r, tot) => { const x = m.x - o[0], y = m.y - o[1], L = hypot(r[0], r[1]); let t = null;
  if (L > 1e-6) { const s = (x * r[0] + y * r[1]) / (L * L), z = o[2] + r[2] * s, d = abs(x * r[1] - y * r[0]) / L; if (s > 0 && z > m.z && z < m.z + m.as + 4 && d < max(m.as * .03, s * .004)) t = s; }
  const n = [cos(m.r), sin(m.r), 0], q = r[0] * n[0] + r[1] * n[1]; if (abs(q) > 1e-4) { const s = (x * n[0] + y * n[1]) / q, p = [o[0] + r[0] * s - m.x, o[1] + r[1] * s - m.y, o[2] + r[2] * s - m.z - m.as]; if (s > 0 && hypot(...p) < m.diam / 2 && (t === null || s < t)) t = s; }
  return t !== null && t < tot ? t : null; };

// ---- vormen ----
const WIT = [226, 228, 227], GRIJS = [206, 210, 210], DONKER = [92, 98, 102], GROEN = [[52, 108, 70], [92, 140, 104], [132, 168, 140], [170, 194, 174], [202, 215, 202]];
// hoekpunten uit ringen van evenveel punten; elk punt { p, k, deel }, normalen gemiddeld over de vlakken eromheen
export function vormen({ as, diam, soort }) {
  const P = [], K = [], D = [], I = [], bij = (ringen, kleur, deel) => { const n = ringen[0].length, o = P.length; ringen.forEach((r, i) => r.forEach(p => { P.push(p); K.push(kleur(i)); D.push(deel); })); for (let i = 0; i + 1 < ringen.length; i++) for (let j = 0; j < n; j++) { const a = o + i * n + j, b = o + i * n + (j + 1) % n, c = a + n, d = b + n; I.push(a, b, d, a, d, c); } };
  const ring = (n, f) => Array.from({ length: n }, (_, j) => f(j / n * 2 * PI)), klein = diam < 30, R = diam / 2, enercon = soort === 'enercon', rt = klein ? .35 : as * .024, rb = klein ? .5 : enercon ? as * .044 : as * .026, gz = klein ? 1 : R * .055;
  // toren: Enercon loopt naar beneden wijd uit, met groene banden onderaan; elke band heeft zijn eigen ringen, zodat de kleur scherp verspringt
  const breed = h => rt + (rb - rt) * (enercon ? (1 - h) ** 2.2 : 1 - h), toren = (a, b, n, k) => bij(Array.from({ length: n + 1 }, (_, i) => { const h = a + (b - a) * i / n; return ring(16, w => [cos(w) * breed(h), sin(w) * breed(h), h * (as - gz * .5)]); }), () => k, 0);
  if (enercon) { GROEN.forEach((k, i) => toren(i * .034, (i + 1) * .034, 1, k)); toren(.17, 1, 7, GRIJS); } else toren(0, 1, 6, klein ? GRIJS : WIT);
  // gondel: bij Enercon een ei, anders een lange afgeronde kast; de as wijst naar +x
  const kop = enercon ? [[-1.9, .02], [-1.75, .5], [-1.3, .86], [-.6, 1.05], [.2, 1.04], [.85, .9], [1.15, .8]] : [[-3.3, .02], [-3.25, .62], [-2.6, .74], [-1, .8], [.5, .8], [1.05, .62], [1.15, .55]];
  const vier = w => enercon ? 1 : 1 / max(abs(cos(w)), abs(sin(w))) * .5 + .5; bij(kop.map(([x, r]) => ring(14, w => [x * gz * 1.5, cos(w) * r * gz * vier(w), sin(w) * r * gz * vier(w) + as])), i => WIT, 0);
  // naaf met drie wieken: draait mee (deel 1), z telt vanaf de as
  const xr = gz * 1.5 * 1.45; bij([[1.15, .8], [1.45, .78], [1.8, .6], [2.1, .32], [2.22, .02]].map(([x, r]) => ring(14, w => [x * gz * 1.5, cos(w) * r * gz * (enercon ? 1 : .8), sin(w) * r * gz * (enercon ? 1 : .8)])), () => WIT, 1);
  // wiek: rond bij de naaf, breedst op een vijfde, dan slank en gedraaid; doorsnede van 8 punten
  const SN = [[.02, .044, 1, 0], [.07, .045, .95, 10], [.13, enercon ? .092 : .066, .5, 14], [.2, enercon ? .094 : .082, .3, 11], [.32, .07, .24, 7], [.5, .05, .2, 3.5], [.7, .036, .18, 1.2], [.88, .025, .16, 0], [.97, .015, .15, -1], [1, .003, .15, -1]];
  for (let b = 0; b < 3; b++) { const h = b * 2 * PI / 3, ch = cos(h), sh = sin(h); bij(SN.map(([s, c, d, g]) => { const t = (g + 3) * PI / 180, ct = cos(t), st = sin(t), kh = c * R; return ring(8, w => { const u = (cos(w) * .5 + .18) * kh, v = sin(w) * .5 * d * kh, y = u * ct - v * st, x = u * st + v * ct + xr - s * s * R * .01, z = s * R; return [x, y * ch - z * sh, y * sh + z * ch]; }); }), i => i > 8 && !enercon ? GRIJS : WIT, 1); }
  // deur en trapje
  { const y = breed(.01) + .02, b = klein ? .3 : .55, n = P.length; for (const [u, z] of [[-b, .4], [b, .4], [b, 2.6], [-b, 2.6]]) { P.push([y, u, z]); K.push(DONKER); D.push(0); } I.push(n, n + 1, n + 2, n, n + 2, n + 3); }
  return { P, K, D, I };
}

const VS = `layout(location=0) in vec3 q; layout(location=1) in vec4 n; layout(location=2) in vec4 k; uniform mat4 PV; uniform vec4 plek; uniform vec4 draai; out vec3 vP, vN; flat out vec3 vT;
void main(){ vec3 a=q, m=n.xyz; if(n.w>.5){ mat2 W=mat2(draai.z,draai.w,-draai.w,draai.z); a.yz=W*a.yz; m.yz=W*m.yz; a.z+=plek.w; } mat2 R=mat2(draai.x,draai.y,-draai.y,draai.x); vP=vec3(R*a.xy,a.z)+plek.xyz; vN=vec3(R*m.xy,m.z); vT=k.rgb; gl_Position=PV*vec4(vP,1.); }`;
export const maakLaag = async (G, U) => {
  const { gl, klein } = G, K = await fetch(`${G.map}stad/windmolens.json?v=304800`).then(r => { if (!r.ok) throw new Error('windmolens.json'); return r.json(); });
  const E = await maakEenvoud(G, VS), P = E.P;
  const NET = new Map(), net = m => { const s = [m.as, m.diam, m.soort].join(); if (!NET.has(s)) { const v = vormen(m), q = inpakken(v.P, v.K, v.D, v.I), b = G.buffer(q.d), ib = G.buffer(q.i, gl.ELEMENT_ARRAY_BUFFER), a = gl.createVertexArray(); gl.bindVertexArray(a); bindEenvoud(gl, b, ib); gl.bindVertexArray(null); NET.set(s, { a, n: q.i.length }); } return NET.get(s); };
  const M = K.molens.map((q, i) => { const m = Object.fromEntries(K.velden.map((k, j) => [k, q[j]])); return { ...m, i, z: m.dordt ? G.hoogte(m.x, m.y) - .3 : m.z, r: 0, hoek: i * 1.7 % 2.1, top: m.as + m.diam / 2 }; }); let draait = null, drie = 0, ms = 0;
  // de wind draait langzaam mee; elke molen een klein beetje anders
  const stand = (LS, dt) => { const w = LS.wind ?? 4, r = naarWind(LS.windR || [1, .6]); if (draait === null) draait = r; const v = ((r - draait + 3 * PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI; draait += dt ? klem(v, -.02 * dt, .02 * dt) : v; if (!dt || abs(v) > .6) draait = r; for (const m of M) { m.r = draait + sin(m.i * 7.3) * .06; m.w = toeren(w * (1 + .08 * sin(m.i * 3.1)), m.as, m.diam); m.hoek = (m.hoek + m.w * dt) % (2 * PI); } };
  // zolang de wieken groter zijn dan ongeveer 4 beeldpunten
  const zicht = (m, oog, pix) => { const d = hypot(m.x - oog[0], m.y - oog[1], m.z + m.as - oog[2]); return m.diam / d > pix * (klein ? 8 : 4) ? d : 0; };
  const levend = (PV, S, t, dt) => { const t0 = performance.now(), u = P.u; stand(G.licht(), G.beweegt() ? min(dt || 0, .1) : 0); const pix = E.begin(PV, S); drie = 0;
    for (const m of M) { if (!zicht(m, S.oog, pix) || !G.inbeeld({ x: m.x, y: m.y, h: (m.z + m.as) * 2 + 4 }, PV, m.top)) continue; const n = net(m); gl.uniform4f(u.plek, m.x, m.y, m.z, m.as); gl.uniform4f(u.draai, cos(m.r), sin(m.r), cos(m.hoek), sin(m.hoek)); gl.bindVertexArray(n.a); gl.drawElements(gl.TRIANGLES, n.n, gl.UNSIGNED_SHORT, 0); drie += n.n / 3; }
    gl.bindVertexArray(null); ms = ms * .95 + (performance.now() - t0) * .05; };
  // rode lichten in het donker op molens met een tip boven 150 m: op de gondel en halverwege de toren
  const los = (t, lok, dt, oog) => { const LS = G.licht(); if (!LS || LS.lamp < .05 || !oog) return {}; const L = []; for (const m of M) { if (m.top <= 150) continue; const d = hypot(m.x - oog[0], m.y - oog[1]), b = max(4, d * .0042); if (d < 16000) L.push(m.x, m.y, m.z + m.as + m.diam * .035, 0, 1, .07, .03, 1.2, b, 0, m.x, m.y, m.z + m.as * .5, 0, 1, .07, .03, .5, b * .7, 0); } return { licht: L }; }; // van ver blijft een lichtje een paar beeldpunten groot
  const nl = v => v.toLocaleString('nl-NL'), kaart = m => { const v = opHoogte(G.licht()?.wind ?? 0, m.as), rpm = m.w * 30 / PI; return { titel: 'Windmolen', tekst: `De as zit op ${nl(m.as)} m, de wieken zijn samen ${nl(m.diam)} m breed en de punt komt tot ${nl(round(m.top))} m hoog. Vermogen: ${nl(m.kw)} kW.${m.type ? ` Type: ${m.type}.` : ''} Gemeente ${m.gemeente}.\nNu ongeveer ${nl(round(v * 10) / 10)} m/s wind op die hoogte en ${nl(round(rpm))} rondes per minuut (berekend).\nBron: RIVM, 2026. De vorm is nagetekend.` }; };
  const kies = (oog, r, tot) => { let b = null, bt = tot; const pix = 2 / 900; for (const m of M) { if (!zicht(m, oog, pix)) continue; const t = raakt(m, oog, r, bt); if (t !== null) { bt = t; b = m; } } return b && { t: bt, ...kaart(b), delen: [], volg: () => [b.x, b.y, b.z + b.as] }; };
  const zoek = tekst => /^wind(m|t|$)/.test(tekst) ? M.filter(m => m.dordt).map((m, i) => ({ naam: `Windmolen ${i + 1} langs de Dordtse Kil`, bij: `${nl(m.as)} m hoog`, x: m.x, y: m.y, d: 260, soort: 'plek' })) : [];
  return { laag: 'windmolens', knop: 'Windmolens', los, levend, kies, zoek, staat: () => ({ molens: M.length, driehoeken: drie, ms, draait }) };
};
