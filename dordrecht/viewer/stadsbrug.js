// Bruggen en viaducten van heel Dordrecht, gemaakt door bouw/stadsbrug.py uit de AHN-puntenwolk: het dek op de gemeten hoogte met de luchtfoto erop,
// vakwerk en bogen als balken, pijlers, landhoofden en leuningen. Per vak van 500 m een net en een lijst balken.
const { min, max, hypot, abs } = Math;

// hoekpunten van een vak: plek in meters, normaal per hoekpunt (vlakken delen alleen hoekpunten op het dek zelf) en de plek in de luchtfoto
export const ontleed = ({ kop, B }, lees16, lees32) => {
  const [X, Y, Z] = kop.p.map(p => lees16(B, p, kop.n)), K = lees16(B, kop.k, kop.n), F = lees16(B, kop.f, kop.n), I = lees32(B, kop.i, kop.t), Q = kop.q.map(p => lees16(B, p, kop.b)), u8 = p => B.subarray(p, p + kop.b), M = kop.m.map(u8), C = kop.c.map(u8), G = u8(kop.g);
  let a = 0, t = 0, b = 0;
  return kop.vak.map(([x, y, n, d, soort, hoog, wie]) => {
    const m = soort[0] + soort[1] + soort[2], v = { x: x + 250, y: y + 250, h: hoog + 2, n, d, soort, wie, lo: [x - 100, y - 100, -12], X: X.subarray(a, a + n), Y: Y.subarray(a, a + n), Z: Z.subarray(a, a + n), I: I.subarray(t, t + d * 3), Q: Q.map(q => q.subarray(b, b + m)), M: M.map(q => q.subarray(b, b + m)), C: C.map(q => q.subarray(b, b + m)), G: G.subarray(b, b + m), K: K.subarray(a, a + n), F: F.subarray(a, a + n) };
    a += n; t += d * 3; b += m; return v;
  });
};
export const normaal = v => {
  const N = new Float32Array(v.n * 3); for (let i = 0; i < v.I.length; i += 3) { const [a, b, c] = [v.I[i], v.I[i + 1], v.I[i + 2]], ux = v.X[b] - v.X[a], uy = v.Y[b] - v.Y[a], uz = v.Z[b] - v.Z[a], wx = v.X[c] - v.X[a], wy = v.Y[c] - v.Y[a], wz = v.Z[c] - v.Z[a], p = uy * wz - uz * wy, q = uz * wx - ux * wz, r = ux * wy - uy * wx; for (const k of [a, b, c]) { N[k * 3] += p; N[k * 3 + 1] += q; N[k * 3 + 2] += r; } }
  for (let i = 0; i < N.length; i += 3) { const l = hypot(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; } return N;
};
// straal tegen de driehoeken van een vak; geeft de afstand en het nummer van de brug
export const raak = (v, o, r, tot) => {
  const p = [0, 1, 2].map(k => (o[k] - v.lo[k]) * 100), P = [v.X, v.Y, v.Z]; let best = null, bt = tot * 100, i = 0;
  for (const [brug, n] of v.wie) for (const e = i + n * 3; i < e; i += 3) {
    const [a, b, c] = [v.I[i], v.I[i + 1], v.I[i + 2]], e1 = P.map(q => q[b] - q[a]), e2 = P.map(q => q[c] - q[a]), h = [r[1] * e2[2] - r[2] * e2[1], r[2] * e2[0] - r[0] * e2[2], r[0] * e2[1] - r[1] * e2[0]], det = e1[0] * h[0] + e1[1] * h[1] + e1[2] * h[2]; if (abs(det) < 1e-9) continue;
    const w = P.map((q, k) => p[k] - q[a]), u = (w[0] * h[0] + w[1] * h[1] + w[2] * h[2]) / det; if (u < 0 || u > 1) continue; const q = [w[1] * e1[2] - w[2] * e1[1], w[2] * e1[0] - w[0] * e1[2], w[0] * e1[1] - w[1] * e1[0]], s = (r[0] * q[0] + r[1] * q[1] + r[2] * q[2]) / det; if (s < 0 || u + s > 1) continue;
    const t = (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]) / det; if (t > 0 && t < bt) { bt = t; best = { t: t / 100, brug }; } }
  return best;
};

export const maakLaag = async (G, U) => {
  const { gl, KOP, UIT_V, klein } = G, metGat = f => f.replace('void main(){', 'uniform mat4 gat; void main(){ for(int i=0;i<4;i+=2){ vec2 g=vP.xy-gat[i].xy, r=gat[i].zw; if(gat[i+1].w>0.&&abs(dot(g,r))<gat[i+1].x&&abs(dot(g,vec2(-r.y,r.x)))<gat[i+1].y&&vP.z>gat[i+1].z) discard; }'), DIEP_F = metGat(G.DIEP_F), GEEN = new Float32Array(16), D = await G.haal(G.map + 'stad/brug/brug.bin?v=304500'), { kop } = D, V = ontleed(D, G.lees16, G.lees32), test = new URLSearchParams(location.search).get('laag') ? .05 : 0; // zolang het oude dek er nog ligt: 5 cm hoger
  // zelfde licht als de rest; het dek krijgt zijn kleur uit de luchtfoto in brugT
  const LF = G.LF.replace(/else if\(soort==15\)\{ c=pow\(vT,vec3\(2\.2\)\);[^{}]*\}/, 'else if(soort==15){ c=pow(vT,vec3(2.2)); if(vL.x>0.) c=pow(textureGrad(brugT,vL.xy,bx,by).rgb,vec3(2.2))*vec3(1.42,1.3,1.12)*.8; }').replace('void main(){', 'void main(){ vec2 bx=dFdx(vL.xy), by=dFdy(vL.xy);').replace('in vec3 vP, vN, vL;', 'in vec3 vP, vN, vL; uniform sampler2D brugT;');
  if (!LF.includes('brugT,vL')) console.warn('stadsbrug: de luchtfoto op het dek werkt niet meer, stad.js is veranderd');
  const NET_V = KOP + `layout(location=0) in vec3 q; layout(location=1) in vec3 n; layout(location=2) in vec3 k; layout(location=3) in vec2 f; uniform mat4 PV; uniform vec3 lo; uniform int mat_; uniform float op; ${UIT_V}
void main(){ vP=q*.01+lo; vP.z+=op; vN=normalize(n); vM=mat_; vT=k; vL=vec3(f,0.); vD=vec4(0); gl_Position=PV*vec4(vP,1.); }`;
  // een balk van a naar b, met breedte en hoogte; rechtop staand geeft 'gier' de richting
  const BALK_V = KOP + `layout(location=0) in vec3 q; layout(location=1) in vec3 n; layout(location=3) in vec3 a; layout(location=4) in vec3 b; layout(location=5) in vec4 k; layout(location=6) in vec2 m; uniform mat4 PV; uniform vec3 lo; uniform int mat_; uniform float op; ${UIT_V}
void main(){ vec3 A=a*.01+lo, B=b*.01+lo, d=normalize(B-A); float g=k.w*3.14159265; vec3 s=abs(d.z)>.96?normalize(vec3(-sin(g),cos(g),0.)-d*dot(vec3(-sin(g),cos(g),0.),d)):normalize(cross(vec3(0,0,1),d)), u=cross(d,s); vec2 w=m*m*4.;
  vP=mix(A,B,q.x)+d*(q.x-.5)*min(w.y,.4)+s*q.y*w.x+u*q.z*w.y; vP.z+=op; vN=n.x*d+n.y*s+n.z*u; vM=mat_; vT=k.rgb; vL=vec3(0); vD=vec4(0); gl_Position=PV*vec4(vP,1.); }`;
  const net = G.maak(NET_V, metGat(LF)), balk = G.maak(BALK_V, metGat(LF)), netd = G.maak(NET_V, DIEP_F), balkd = G.maak(BALK_V, DIEP_F); await G.gereed(net, balk, netd, balkd); // texturen, schaduwbeelden en licht staan bij het begin een keer ingesteld: overnemen van de stammen, en daarna meedoen met wat stad.js elk beeld bijwerkt
  const erf = p => { const a = G.P.stam.p; gl.useProgram(p.p); for (let i = 0; i < gl.getProgramParameter(p.p, gl.ACTIVE_UNIFORMS); i++) { const { name, size, type } = gl.getActiveUniform(p.p, i); for (let k = 0; k < size; k++) { const n = size > 1 ? name.replace('[0]', `[${k}]`) : name, l = gl.getUniformLocation(a, n), m = gl.getUniformLocation(p.p, n); if (!l || !m) continue; const v = gl.getUniform(a, l); if (type === gl.FLOAT) gl.uniform1f(m, v); else if (type === gl.FLOAT_VEC2) gl.uniform2fv(m, v); else if (type === gl.FLOAT_VEC3) gl.uniform3fv(m, v); else if (type === gl.FLOAT_VEC4) gl.uniform4fv(m, v); else if (type === gl.FLOAT_MAT4) gl.uniformMatrix4fv(m, false, v); else if (typeof v === 'number') gl.uniform1i(m, v); } } };
  G.P.brugnet = net; G.P.brugbalk = balk; for (const p of [net, balk]) { erf(p); G.zetLicht(p); gl.useProgram(p.p); gl.uniform3f(p.u.sLo, -1e5, -1e5, -1e3); gl.uniform3f(p.u.sHi, 1e5, 1e5, 1e3); if (p.u.brugT) gl.uniform1i(p.u.brugT, 21); }
  for (const p of [netd, balkd]) { gl.useProgram(p.p); gl.uniform3f(p.u.sLo, -1e5, -1e5, -1e3); gl.uniform3f(p.u.sHi, 1e5, 1e5, 1e3); }
  const verf = G.MI('stof'), staal = G.MI('fietslak'), ANI = gl.getExtension('EXT_texture_filter_anisotropic');
  const tex = gl.createTexture(); gl.activeTexture(gl.TEXTURE21); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array([128, 126, 120])); gl.activeTexture(gl.TEXTURE4);
  fetch(G.map + 'stad/brug/dek.webp?v=304500').then(a => { if (!a.ok) throw new Error('dek.webp'); return a.blob(); }).then(b => createImageBitmap(b, klein ? { resizeWidth: kop.beeld[0] / 2, resizeHeight: kop.beeld[1] / 2 } : {})).then(b => {
    gl.activeTexture(gl.TEXTURE21); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, b); gl.generateMipmap(gl.TEXTURE_2D); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); if (ANI) gl.texParameterf(gl.TEXTURE_2D, ANI.TEXTURE_MAX_ANISOTROPY_EXT, 8); gl.activeTexture(gl.TEXTURE4); b.close(); G.vuil(); }).catch(e => console.warn('stadsbrug', e));
  // de balk: x van 0 tot 1, y en z van -1 tot 1 (halve maat)
  const doosP = [], doosI = []; for (let k = 0; k < 3; k++) for (const s of [-1, 1]) { const o = doosP.length / 6, n = [0, 0, 0]; n[k] = s; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const q = [0, 0, 0]; q[k] = s; q[(k + 1) % 3] = a; q[(k + 2) % 3] = b; doosP.push((q[0] + 1) / 2, q[1], q[2], ...n); } doosI.push(...(s > 0 ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2]).map(i => o + i)); }
  const doosB = G.buffer(new Float32Array(doosP)), doosE = G.buffer(new Uint16Array(doosI), gl.ELEMENT_ARRAY_BUFFER);
  const attr = (l, n, soort, norm, stap, o, per = 0) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, soort, norm, stap, o); if (per) gl.vertexAttribDivisor(l, 1); };
  const maak = v => {
    const N = normaal(v), d = new DataView(new ArrayBuffer(v.n * 20)); for (let i = 0, o = 0; i < v.n; i++, o += 20) { d.setUint16(o, v.X[i], true); d.setUint16(o + 2, v.Y[i], true); d.setUint16(o + 4, v.Z[i], true); for (let k = 0; k < 3; k++) d.setInt8(o + 8 + k, N[i * 3 + k] * 127); const c = v.K[i]; d.setUint8(o + 12, (c >> 11) * 255 / 31); d.setUint8(o + 13, (c >> 5 & 63) * 255 / 63); d.setUint8(o + 14, (c & 31) * 255 / 31); const f = kop.foto[v.F[i]]; if (v.F[i]) { const x = v.X[i] / 100 + v.lo[0], y = v.Y[i] / 100 + v.lo[1]; d.setUint16(o + 16, max(1, min(65535, (f[0] * x + f[1] * y + f[2]) * 65535)), true); d.setUint16(o + 18, max(0, min(65535, (f[3] * x + f[4] * y + f[5]) * 65535)), true); } }
    const vb = G.buffer(d.buffer), ib = G.buffer(v.n < 65536 ? new Uint16Array(v.I) : v.I, gl.ELEMENT_ARRAY_BUFFER), m = v.M[0].length, e = new DataView(new ArrayBuffer(max(1, m) * 20)); for (let i = 0, o = 0; i < m; i++, o += 20) { for (let k = 0; k < 6; k++) e.setUint16(o + k * 2, v.Q[k][i], true); for (let k = 0; k < 3; k++) e.setUint8(o + 12 + k, v.C[k][i]); e.setUint8(o + 15, v.G[i]); e.setUint8(o + 16, v.M[0][i]); e.setUint8(o + 17, v.M[1][i]); }
    const bb = G.buffer(e.buffer); v.it = v.n < 65536 ? gl.UNSIGNED_SHORT : gl.UNSIGNED_INT; v.vao = gl.createVertexArray(); gl.bindVertexArray(v.vao); gl.bindBuffer(gl.ARRAY_BUFFER, vb); attr(0, 3, gl.UNSIGNED_SHORT, false, 20, 0); attr(1, 3, gl.BYTE, true, 20, 8); attr(2, 3, gl.UNSIGNED_BYTE, true, 20, 12); attr(3, 2, gl.UNSIGNED_SHORT, true, 20, 16); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib);
    v.bao = gl.createVertexArray(); gl.bindVertexArray(v.bao); gl.bindBuffer(gl.ARRAY_BUFFER, doosB); attr(0, 3, gl.FLOAT, false, 24, 0); attr(1, 3, gl.FLOAT, false, 24, 12); gl.bindBuffer(gl.ARRAY_BUFFER, bb); attr(3, 3, gl.UNSIGNED_SHORT, false, 20, 0, 1); attr(4, 3, gl.UNSIGNED_SHORT, false, 20, 6, 1); attr(5, 4, gl.UNSIGNED_BYTE, true, 20, 12, 1); attr(6, 2, gl.UNSIGNED_BYTE, true, 20, 16, 1); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, doosE); gl.bindVertexArray(null); };
  let zaad = 0; const teken = (PV, oog, ver = klein ? 3500 : 9000) => { // zonder oog: alleen de diepte, voor de schaduw
    let n = 0; const Z = V.filter(v => { v.v = oog ? hypot(max(abs(oog[0] - v.x) - 250, 0), max(abs(oog[1] - v.y) - 250, 0), oog[2]) : 0; return v.v < ver && G.inbeeld(v, PV, 400); }).sort((a, b) => a.v - b.v); for (const v of Z) if (!v.vao) maak(v);
    const L = G.licht(), c = G.cam.d, voet = c < .5; zaad = (zaad + 1) % 4;
    const zet = (p, m) => { gl.useProgram(p.p); gl.uniformMatrix4fv(p.u.PV, false, PV); gl.uniform1f(p.u.op, test); gl.activeTexture(gl.TEXTURE21); gl.bindTexture(gl.TEXTURE_2D, tex); gl.activeTexture(gl.TEXTURE4); /* meer lagen gebruiken 21 */ gl.uniformMatrix4fv(p.u.gat, false, G.brugGat || GEEN); if (!oog) return p; gl.uniform1i(p.u.mat_, m); gl.uniform3fv(p.u.oog, oog); gl.uniform1f(p.u.zaad, zaad); gl.uniform1f(p.u.beeldpunt, 2 / (hypot(PV[1], PV[5], PV[9]) * gl.drawingBufferHeight)); // oog, korrel en mist zoals zetLicht in stad.js
      if (L) gl.uniform4f(p.u.weer, L.nat, L.dek, L.mist / (voet ? 1 : max(1, c / 160)), max(voet ? 2 : c * .85, min(400, .024 / L.mist * 3))); return p; };
    let p = zet(oog ? net : netd, verf); for (const v of Z) if (v.d) { gl.uniform3fv(p.u.lo, v.lo); gl.bindVertexArray(v.vao); gl.drawElements(gl.TRIANGLES, v.d * 3, v.it, 0); n += v.d; }
    p = zet(oog ? balk : balkd, staal); for (const v of Z) { const [a, b, c] = v.soort, m = !oog || v.v > (klein ? 350 : 800) ? a : v.v > (klein ? 120 : 260) ? a + b : a + b + c; if (!m) continue; gl.uniform3fv(p.u.lo, v.lo); gl.bindVertexArray(v.bao); gl.drawElementsInstanced(gl.TRIANGLES, 36, gl.UNSIGNED_SHORT, 0, m); n += m * 12; }
    gl.bindVertexArray(null); return n; };
  // schaduw: stad.js vraagt lagen daar nog niet om, daarom gaat deze laag mee met het schaduwbeeld van de omgeving
  if (U.M && U.M.stadKlaar) U.M.stadKlaar.then(S => { if (!S) return; const oud = S.teken; S.teken = (PV, oog, ...r) => { const n = oud(PV, oog, ...r); if (!oog && G.LAAG.gebouwen !== 0) teken(PV, null); return n; }; G.vuil(); });
  const groot = new Map(); for (const [i, b] of kop.brug.entries()) if (!/^Brug( |$)/.test(b[0])) { const o = groot.get(b[0]); if (!o || o[4] * o[5] < b[4] * b[5]) groot.set(b[0], b); }
  const bron = ['hoogte gemeten in AHN3 (2016)', 'hoogte uit het nieuwere AHN', 'hoogte geschat uit de oevers'];
  return {
    laag: 'gebouwen', vast: (PV, oog) => teken(PV, oog),
    kies: (oog, r, tot) => { const Q = G.brugGat, inGat = t => { if (!Q) return false; const p = [0, 1, 2].map(i => oog[i] + r[i] * t); for (const i of [0, 8]) { const x = p[0] - Q[i], y = p[1] - Q[i + 1]; if (Q[i + 7] > 0 && abs(x * Q[i + 2] + y * Q[i + 3]) < Q[i + 4] && abs(y * Q[i + 2] - x * Q[i + 3]) < Q[i + 5] && p[2] > Q[i + 6]) return true; } return false; }; let b = null; for (const v of V) { const m = 400; let t0 = 0, t1 = b ? b.t : tot; for (const [k, a, e] of [[0, v.x - m, v.x + m], [1, v.y - m, v.y + m], [2, -12, v.h]]) { const d = abs(r[k]) < 1e-9 ? 1e-9 : r[k], p = (a - oog[k]) / d, q = (e - oog[k]) / d; t0 = max(t0, min(p, q)); t1 = min(t1, max(p, q)); } if (t0 > t1) continue; const k = raak(v, oog, r, b ? b.t : tot); if (k && !inGat(k.t)) b = k; }
      if (!b) return null; const [naam, , , z, L, B, hoe] = kop.brug[b.brug], g = v => v.toFixed(1).replace('.', ','); return { t: b.t, titel: naam, tekst: `Dek op ${g(z)} m NAP, dit deel is ${g(L)} m lang en ${g(B)} m breed; ${bron[hoe]}.` }; },
    namen: ['Moerdijkbrug (A16)', 'HSL-brug Hollands Diep', 'Moerdijkspoorbrug', 'Zwijndrechtse Brug', 'Spoorbrug over de Oude Maas', 'Prins Clausbrug', 'Spoorbrug over het Wantij', 'Wantijbrug (N3)'].filter(n => groot.has(n)).map(n => { const b = groot.get(n); return { naam: n, x: b[1], y: b[2], z: b[3] + 6, soort: 'brug', zicht: 4000 }; }),
    zoek: tekst => { const q = tekst.toLowerCase().trim(); return q.length < 3 ? [] : [...groot.values()].filter(b => b[0].toLowerCase().includes(q)).map(b => ({ naam: b[0], bij: 'brug', x: b[1], y: b[2], d: max(80, b[4] * 1.3), soort: 'brug' })); },
    staat: () => ({ bruggen: kop.brug.length, vakken: V.length, geladen: V.filter(v => v.vao).length })
  };
};
