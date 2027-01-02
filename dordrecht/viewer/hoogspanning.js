// Hoogspanningsmasten met hun draden, in de gemeente en in de verte eromheen. Gegevens: bouw/hoogspanning.py.
// In de gemeente zijn de hoogte van elke mast en de plek van de armen en draden gemeten in AHN5; daarbuiten volgen ze de lijn. Het vakwerk zelf is schematisch.
import { bouw } from './speeltuin.js?v=304400';
import { langsPaal } from './stadsbgt.js?v=304400';
const { min, max, hypot, abs, cos, sin, round, PI } = Math;

// Per soort de maten bij een hoogte: van elke arm hoe ver hij uitsteekt en hoe ver de draad onder de top hangt. [hoogte, boven opzij, boven onder de top, midden opzij, midden, onder binnen, onder buiten, onder]
const MAAT = { 0: [[51, 18.2, 2.7, 13, 10.9, 9.4, 16.3, 22.4], [106, 21, 5, 14.5, 14.5, 10.3, 18.5, 29.4], [143, 30, 6, 18.3, 18.5, 11.5, 25, 45.5]], 1: [[25, 0, 0, 3.5, 6.8, 2.4, 5.2, 9]], 2: [[82, 0, 0, 7.2, 10.5, 4.7, 11.3, 15.5]] };
export const maten = (s, h) => { const L = MAAT[s]; if (h <= L[0][0] || L.length === 1) return s === 0 ? L[0].slice(1) : L[0].slice(1).map(v => v * h / L[0][0]); for (let i = 1; i < L.length; i++) if (h <= L[i][0]) { const t = (h - L[i - 1][0]) / (L[i][0] - L[i - 1][0]); return L[i].slice(1).map((v, k) => L[i - 1][k + 1] * (1 - t) + v * t); } return L[L.length - 1].slice(1); };
// waar de acht draden aan een mast hangen: [opzij, hoogte boven de grond, geleider]; eerst links dan rechts, zodat ze van mast tot mast bij elkaar horen
export const draden = (s, h) => { const [a, da, b, db, c, d, dc] = maten(s, h); return [[a, h - da, 0], [b, h - db, 1], [c, h - dc, 1], [d, h - dc, 1]].flatMap(([y, z, g]) => [[-y, z, g], [y, z, g]]); };

// het vakwerk; x is langs de lijn, y dwars erop. grof = voor in de verte
export const vakwerk = (s, h, M, grof = false) => {
  const { PA, IS } = M, [a, da, b, db, c, d, dc] = maten(s, h), k = (h / 51) ** .6, iso = s === 0 ? 4.2 * (h > 90 ? 1.3 : 1) : 1.6 * h / 25, zb = h - db + iso, zo = h - dc + iso, voet = s === 2 ? 3.6 : h * .078, hals = (s === 0 ? 1.05 : .55) * k, L = [], f = grof ? 1.35 : 1, st = (p, q, r) => L.push(['b', p, q, r * k * f, PA, grof ? 3 : 4]);
  const w = z => z < zo ? voet + (hals - voet) * (z / zo) ** .85 : hals + (hals * .55 - hals) * (z - zo) / (h - zo), hoek = (i, z) => { const v = w(z); return [[-v, -v, z], [v, -v, z], [v, v, z], [-v, v, z]][i & 3]; };
  const Z = [0]; while (Z[Z.length - 1] < h - 1) { const z = Z[Z.length - 1], stap = max(w(z) * (grof ? 5 : 2.1), (grof ? 7 : 2.4) * k); Z.push(z + stap > h - stap * .6 ? h : z + stap); }
  for (let i = 0; i + 1 < Z.length; i++) for (let j = 0; j < 4; j++) { st(hoek(j, Z[i]), hoek(j, Z[i + 1]), .13); st(hoek(j, Z[i]), hoek(j + 1, Z[i + 1]), .05); if (!grof || i % 2) st(hoek(j + 1, Z[i]), hoek(j, Z[i + 1]), .05); if (!grof && i) st(hoek(j, Z[i]), hoek(j + 1, Z[i]), .045); }
  // een arm: twee onder- en twee bovenranden die in een punt samenkomen, met schoren ertussen
  const arm = (y, z, dik) => { if (y < .5) return; const v = w(z), t = w(z + dik), n = grof ? 2 : max(3, round((y - v) / (1.9 * k))); for (const kant of [-1, 1]) { const op = (e, o, x) => { const g = e / n; return [x * (o ? t : v) * (1 - g) + x * .12 * g, kant * ((o ? t : v) * (1 - g) + y * g), z + (o ? dik * (1 - g) + .35 * g : 0)]; };
      for (const x of [-1, 1]) { st(op(0, 0, x), op(n, 0, x), .085); st(op(0, 1, x), op(n, 1, x), .075); for (let e = 0; e < n; e++) { st(op(e, e & 1, x), op(e + 1, e + 1 & 1, x), .045); } } if (!grof) for (let e = 0; e < n; e++) st(op(e, 0, e & 1 ? 1 : -1), op(e + 1, 0, e & 1 ? -1 : 1), .04); } };
  if (a > .5) arm(a + .3, h - da, da * .92); arm(b + .5, zb, 2 * k); arm(d + .5, zo, 2.3 * k);
  for (const [y, z, g] of draden(s, h)) if (g) L.push(['b', [0, y, z + iso], [0, y, z], .11 * k * f, IS, grof ? 3 : 6]);
  return L; };

// een overspanning in stukjes: [x, y, z, halve dikte, x, y, z, halve dikte] per stukje draad
export const hang = (A, B, C, stuk = 14) => { const uit = [], n = hypot(B[0] - A[0], B[1] - A[1]), zak = n * n / 8 / C, ra = A[5] * PI / 180, rb = B[5] * PI / 180, om = cos(ra - rb) < 0 ? -1 : 1, P = draden(A[4], A[3]), Q = draden(B[4], B[3]);
  P.forEach(([y, z, g], i) => { const [v, u] = Q[om > 0 ? i : i ^ 1], p = [A[0] - sin(ra) * y, A[1] + cos(ra) * y, A[2] + z], q = [B[0] - sin(rb) * v, B[1] + cos(rb) * v, B[2] + u], dik = g ? .055 : .025; let o = null; for (let e = 0; e <= stuk; e++) { const t = e / stuk, r = [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t - 4 * zak * (g ? 1 : .8) * t * (1 - t), dik]; if (o) uit.push(...o, ...r); o = r; } }); return uit; };

const DRAAD_V = `#version 300 es
precision highp float; layout(location=0) in vec4 a; layout(location=1) in vec4 b; uniform mat4 PV; uniform vec2 maat; uniform float punt, mist, helder; out float vA, vR; flat out float vH;
void main(){ vec4 A=PV*vec4(a.xyz,1.), B=PV*vec4(b.xyz,1.); const float n=.4; gl_Position=vec4(0,0,2,1); vA=0.; vR=0.; vH=1.; if(A.w<n&&B.w<n) return; if(A.w<n) A=mix(A,B,(n-A.w)/(B.w-A.w)); if(B.w<n) B=mix(B,A,(n-B.w)/(A.w-B.w));
  vec2 p=A.xy/A.w*maat, q=B.xy/B.w*maat, d=(q-p)/max(length(q-p),1e-4); vec4 P=gl_VertexID>1?B:A; float k=float(gl_VertexID&1)*2.-1., dun=a.w/(punt*P.w), h=max(dun,.55); // dunner dan een beeldpunt: even breed, maar doorzichtiger
  vH=h; vR=k*(h+.6); vA=min(dun/h,1.)*exp(-max(P.w-helder,0.)*mist)*(1.-smoothstep(3200.,4600.,P.w)); P.xy+=vec2(-d.y,d.x)*vR/maat*P.w; gl_Position=P; }`, DRAAD_F = `#version 300 es
precision highp float; in float vA, vR; flat in float vH; uniform vec3 kleur; out vec4 uit; void main(){ float a=vA*clamp(vH+.5-abs(vR),0.,1.); if(a<.004) discard; uit=vec4(kleur*a,a); }`;

export const maakLaag = async (G, U) => {
  const { gl, klein } = G, D = await fetch(G.map + 'stad/hoogspanning.json?v=304400').then(r => { if (!r.ok) throw new Error('hoogspanning.json'); return r.json(); }), P = G.maak(DRAAD_V, DRAAD_F); await G.gereed(P);
  const MI = (...n) => { for (const k of n) { const i = G.MI(k); if (i >= 0) return i; } return G.LAKM; }, stof = { PA: MI('mast'), IS: MI('isolator', 'mast_zwart') };
  const zetNet = (naam, { pt, id }) => { let s = .1; for (const [q] of pt) for (const e of q) s = max(s, abs(e)); s *= 1.001; const f = 65535 / (2 * s), d = new DataView(new ArrayBuffer(pt.length * 12)); pt.forEach(([q, n, m], i) => { for (let k = 0; k < 3; k++) { d.setUint16(i * 12 + k * 2, round((q[k] + s) * f), true); d.setInt8(i * 12 + 8 + k, n[k] * 127); } d.setUint16(i * 12 + 6, m, true); }); return G.V[naam] = { vb: G.buffer(d.buffer), ib: G.buffer(new Uint32Array(id), gl.ELEMENT_ARRAY_BUFFER), t: id.length, los: [-s, -s, -s, 1 / f] }; };
  // masten van dezelfde soort en hoogte delen een vorm; elke mast een eigen rij, want er staan er maar een paar in beeld
  const L = D.mast.map(([x, y, z, h, s, r, m]) => ({ x, y, z, h: h + 6, H: h, s, r, m, vorm: `hs${s}_${round(h)}` })), rij = (q, grof) => { const n = q.vorm + (grof ? 'g' : ''); if (!G.V[n]) zetNet(n, bouw(vakwerk(q.s, round(q.H), stof, grof))); return G.maakRij(n, new Float32Array([q.x, q.y, q.z, q.r * PI / 180, .6, .6, .6, 0])); };
  const S = D.span.map(([i, j, c]) => { const A = D.mast[i], B = D.mast[j]; return { x: (A[0] + B[0]) / 2, y: (A[1] + B[1]) / 2, h: max(A[2] + A[3], B[2] + B[3]), r: hypot(A[0] - B[0], A[1] - B[1]) / 2 + 20, i, j, c, b: null }; }), VER = klein ? 1600 : 3800, DICHT = klein ? 260 : 620, tot = klein ? 4000 : 9000;
  const zetDraad = q => { const f = new Float32Array(hang(D.mast[q.i], D.mast[q.j], q.c)); q.n = f.length / 8; q.b = G.buffer(f); q.vao = gl.createVertexArray(); gl.bindVertexArray(q.vao); gl.bindBuffer(gl.ARRAY_BUFFER, q.b); for (const l of [0, 1]) { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 4, gl.FLOAT, false, 32, l * 16); gl.vertexAttribDivisor(l, 1); } gl.bindVertexArray(null); };
  const vast = (PV, oog) => { if (!oog) return 0; const p = G.P.voer, LS = G.licht(); let n = 0, klaar = false; for (const q of L) { const a = hypot(q.x - oog[0], q.y - oog[1], max(0, oog[2] - q.H)); if (a > tot || !G.inbeeld(q, PV, 34)) continue; if (!klaar) { klaar = true; gl.useProgram(p.p); gl.uniformMatrix4fv(p.u.PV, false, PV); gl.uniform3f(p.u.sLo, -1e5, -1e5, -1e3); gl.uniform3f(p.u.sHi, 1e5, 1e5, 1e3); }
      const r = a < DICHT * max(1, q.H / 60) ? q.r0 ||= rij(q, false) : q.r1 ||= rij(q, true); gl.uniform4fv(p.u.los, r.g.los); gl.bindVertexArray(r.vao); gl.drawElementsInstanced(gl.TRIANGLES, r.g.t, gl.UNSIGNED_INT, 0, 1); n += r.g.t / 3; }
    const Z = S.filter(q => hypot(q.x - oog[0], q.y - oog[1]) - q.r < VER && G.inbeeld(q, PV, q.r)); if (Z.length && LS) { const u = P.u, d = LS.dag ?? 1; gl.useProgram(P.p); gl.uniformMatrix4fv(u.PV, false, PV); gl.uniform2f(u.maat, gl.drawingBufferWidth / 2, gl.drawingBufferHeight / 2); gl.uniform1f(u.punt, 2 / (hypot(PV[1], PV[5], PV[9]) * gl.drawingBufferHeight)); gl.uniform1f(u.mist, LS.mist || 0); gl.uniform1f(u.helder, 200); gl.uniform3f(u.kleur, .02 + .2 * d, .022 + .22 * d, .03 + .24 * d);
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); for (const q of Z) { if (!q.b) zetDraad(q); gl.bindVertexArray(q.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, q.n); n += q.n * 2; } gl.depthMask(true); gl.disable(gl.BLEND); }
    gl.bindVertexArray(null); return n; };
  const kies = (oog, r, t) => { let b = null; for (const q of L) { const v = hypot(q.x - oog[0], q.y - oog[1]); if (v > 3000) continue; const R = max(q.H * .05, 2.2), [l, d] = langsPaal(oog, r, q.x, q.y, q.z, q.H); if (l > .5 && l < t + R * 2 && d < R + l * .003 && (!b || l < b.l)) b = { l, q }; } if (!b) return null; const { q } = b;
    return { t: min(b.l, t) - 1, titel: 'Hoogspanningsmast', tekst: `Ongeveer ${round(q.H)} m hoog.`, delen: [U.mk('p', q.m ? 'De hoogte en de plek van de armen en draden zijn gemeten met een laser vanuit een vliegtuig (AHN5). Het vakwerk is schematisch.' : 'Buiten de gemeente: de hoogte is geschat naar andere masten in deze lijn.', 'dd-noot')] }; };
  return { laag: 'gebouwen', vast, kies, staat: () => ({ masten: L.length, overspanningen: S.length }) };
};
