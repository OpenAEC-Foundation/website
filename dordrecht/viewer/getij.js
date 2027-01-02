// Het water gaat op en neer met het getij, en alles wat drijft gaat mee: schepen, boten, woonarken, boeien en drijvende steigers. De kaart is getekend met het water op PEIL;
// G.tij zegt hoeveel meter het nu hoger of lager staat. Shaders krijgen dat als uniform 'tij' en verschuiven alleen punten die op PEIL liggen: water in de polder staat op een eigen peil en blijft staan.
// De waterstand komt uit een half jaar metingen in de Oude Maas bij Dordrecht (reeks() in stadswater.js), zonder wind en hoge rivierafvoer.
export const PEIL = .93, STAP = .02; // m NAP; het stilstaande beeld wordt pas opnieuw getekend als het water 2 cm anders staat
export const verschil = nap => Math.max(-1.2, Math.min(1.2, Math.round((nap - PEIL) / STAP) * STAP));
// drijft iets op het water dat meegaat? z = hoogte van de waterlijn in het model
export const mee = z => Math.abs(z - PEIL) < .03;
// GLSL: verschuif een hoogte als die op PEIL ligt
export const TIJ = 'uniform float tij; float metTij(float z){ return abs(z-.93)<.03?z+tij:z; }';
// programma's met een uniform 'tij' melden zich hier; zet() geeft ze allemaal de nieuwe stand
export const meld = (G, ...P) => { G.tijP ||= []; for (const p of P) { G.tijP.push(p); stuur(G, p); } };
const stuur = (G, p) => { const l = p.u.tij; if (!l) return; G.gl.useProgram(p.p); G.gl.uniform1f(l, G.tij || 0); };
// de klep van een loopbrug: een eind vast op de kade, het andere eind gaat mee met het water. Geeft de draaihoek als hij L meter lang is en in het model dh lager begint dan de kade
export const helling = (tij, L) => Math.asin(Math.max(-.9, Math.min(.9, tij / L)));
let laatst = -1e9; export const zet = (G, M, nap, nu = performance.now()) => { const v = verschil(nap), d = Math.abs(v - (G.tij || 0)); if (d < STAP * .6 || d < .15 && nu - laatst < 400) return false; laatst = nu; G.tij = v; for (const p of G.tijP || []) stuur(G, p); if (M) M.opnieuw(); return true; };
// ---- de werkelijke stand: { m: [[s, cm]..] gemeten, v: [[s, cm]..] verwacht } uit bouw/waterstand.py; eerst van de eigen server, anders het bestand dat GitHub elk half uur ververst ----
export const PLEKKEN = ['../waterstand.json', 'https://openaec-foundation.github.io/Dordrecht-Twin/waterstand.json'];
const tussen = (L, s) => { if (!L || !L.length || s < L[0][0] || s > L[L.length - 1][0]) return null; let a = 0, b = L.length - 1; while (b - a > 1) { const m = a + b >> 1; L[m][0] <= s ? a = m : b = m; } const [p, q] = [L[a], L[b]]; return q[0] - p[0] > 7200 ? null : p[1] + (q[1] - p[1]) * (q[0] === p[0] ? 0 : (s - p[0]) / (q[0] - p[0])); };
// m NAP op tijd utc (ms). getij = de berekende stand zonder wind. Buiten de meting en de verwachting loopt het verschil in zes uur terug naar nul, zodat het water niet verspringt
export const waterstand = (D, utc, getij) => { const s = utc / 1000, g = getij(utc); if (!D || !(D.m || []).length) return { nap: g, soort: 'berekend' }; const m = tussen(D.m, s); if (m !== null) return { nap: m / 100, soort: 'gemeten' }; const v = tussen(D.v, s); if (v !== null && s > D.m[0][0]) return { nap: v / 100, soort: 'verwacht' };
  const L = [...D.m, ...(D.v || []).filter(q => q[0] > D.m[D.m.length - 1][0])], r = s < L[0][0] ? L[0] : L[L.length - 1], ver = Math.abs(s - r[0]), k = Math.max(0, 1 - ver / 21600); return { nap: g + (r[1] / 100 - getij(r[0] * 1000)) * k, soort: 'berekend' }; };
export const haal = async (plekken = PLEKKEN) => { for (const p of plekken) try { const r = await fetch(new URL(p, import.meta.url), { cache: 'no-store' }); if (!r.ok) continue; const D = await r.json(); if (Array.isArray(D.m) && D.m.length > 5) return D; } catch { /* volgende */ } return null; };
// een loopbrug in het model: draait om een liggende as op de kade (punt P, richting r naar het water toe, lengte L), zodat het andere eind tij meter zakt of stijgt. Geeft een 4x4-matrix
export const kantel = ([x, y, z], [rx, ry], L, tij) => { const h = helling(tij, L), c = Math.cos(h), n = Math.sin(h), k = 1 - c, a = ry, b = -rx, R = [c + a * a * k, a * b * k, -b * n, a * b * k, c + b * b * k, a * n, b * n, -a * n, c]; return [R[0], R[1], R[2], 0, R[3], R[4], R[5], 0, R[6], R[7], R[8], 0, x - R[0] * x - R[3] * y - R[6] * z, y - R[1] * x - R[4] * y - R[7] * z, z - R[2] * x - R[5] * y - R[8] * z, 1]; };
// een heel model op het water: b = { tij: 1 } drijft, { tij: 2, P, r, L } is een loopbrug
export const drijf = (b, tij) => b.tij === 2 ? kantel(b.P, b.r, b.L, tij) : [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, tij, 1];
