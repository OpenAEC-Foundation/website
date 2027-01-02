// Het werk aan de Papendrechtse Brug (N3), 17 juli 2026 tot en met 21 april 2027. Gemaakt door bouw/brugwerk.py; de brug zelf staat in stadsbrug.js.
// Wat er staat hangt af van de datum in de viewer: elke groep vormen heeft een tijdvak. Zolang de klep eruit is geeft deze laag in G.brugGat door welk stuk
// van de brug stadsbrug.js moet weglaten. Andere lagen kunnen fase(), wegDicht() en pontons() gebruiken; die werken zonder de viewer.
const { min, max, abs, hypot, floor } = Math;
export const PAGINA = 'https://www.rijkswaterstaat.nl/wegen/projectenoverzicht/n3-renovatie-beweegbare-deel-papendrechtsebrug';
const dag = (...a) => Date.UTC(a[0], a[1] - 1, ...a.slice(2)); // plaatselijke tijd alsof het UTC is, net als lok in de viewer
export const DICHT = { van: dag(2026, 7, 17, 23), tot: dag(2027, 4, 22) }, KLEP = { weg: dag(2026, 8, 4), terug: dag(2027, 2, 3, 2) };

// ---- voor andere lagen; kop = de kop van stad/brugwerk/brugwerk.bin (G.haal(...)).kop ----
const inT = (o, lok) => lok >= o.van && lok < o.tot;
export const fase = lok => !inT(DICHT, lok) ? null : lok < KLEP.weg ? 'oude klep' : lok < KLEP.terug ? 'geen klep' : 'nieuwe klep';
// is het ponton uit de opening gevaren?
export const opzij = (kop, lok) => kop.opzij.some(([a, b]) => lok >= a && lok < b);
// ligt punt x, y van weg 'naam' op het afgesloten stuk N3? Zonder naam telt alleen de plek (let op: er lopen straten onder de N3 door)
export const wegDicht = (kop, lok, x, y, naam) => { const d = kop.dicht; if (!inT(d, lok) || naam !== undefined && !d.namen.includes(naam)) return false; const L = d.lijn; for (let i = 1; i < L.length; i++) { const [a, b] = L[i - 1], ex = L[i][0] - a, ey = L[i][1] - b, f = ((x - a) * ex + (y - b) * ey) / (ex * ex + ey * ey); if (f >= 0 && f <= 1 && hypot(x - a - f * ex, y - b - f * ey) < d.breed / 2 + 6) return true; } return false; };
// vlakken op het water waar geen schip kan varen: [{ naam, vlak: [[x, y] x 4] }]
export const pontons = (kop, lok) => !inT(kop.dicht, lok) ? [] : kop.pontons.map(p => p.opzij && opzij(kop, lok) ? { naam: p.naam, vlak: p.vlak.map(([x, y]) => [x + kop.schuif[0], y + kop.schuif[1]]) } : { naam: p.naam, vlak: p.vlak });
// hangsteiger waar schepen onderdoor moeten: { onder: 10.4, vlak } of null
export const hangsteiger = (kop, lok) => kop.steiger.find(s => inT(s, lok)) || null;
// staat groep g er op dit moment?
export const werktijd = lok => { const d = new Date(lok), u = d.getUTCHours() + d.getUTCMinutes() / 60, vrij = d.getUTCMonth() === 11 && d.getUTCDate() > 24 && d.getUTCDate() < 27 || d.getUTCMonth() === 0 && d.getUTCDate() === 1; return d.getUTCDay() % 6 > 0 && u >= 7 && u < 16.5 && !vrij; };
export const staatEr = (g, lok) => inT(g, lok) && (g.los !== 'werktijd' || werktijd(lok));
// wat stadsbrug.js moet weglaten: [klep, dek boven de brugkelder] als 16 getallen, of null
export const gat = (kop, lok) => { const f = fase(lok); if (!f || f === 'nieuwe klep') return null; return new Float32Array([...(f === 'geen klep' ? kop.gat[0] : Array(8).fill(0)), ...kop.gat[1]]); };

export const ontleed = ({ kop, B }, lees16, lees32) => {
  const X = kop.x.map(p => lees16(B, p, kop.n)), T = kop.uv.map(p => lees16(B, p, kop.n)), I = lees32(B, kop.i, kop.t), Q = kop.q.map(p => lees16(B, p, kop.b)), u8 = (p, n) => B.subarray(p, p + n), K = kop.k.map(p => u8(p, kop.n)), M = kop.m.map(p => u8(p, kop.b)), C = kop.c.map(p => u8(p, kop.b)), H = u8(kop.g, kop.b);
  let a = 0, t = 0, b = 0;
  return kop.groep.map(g => { const m = g.b[0] + g.b[1], s = (v, o, n) => v.map(q => q.subarray(o, o + n)), v = { ...g, bal: g.b, X: s(X, a, g.n), T: s(T, a, g.n), K: s(K, a, g.n), I: I.subarray(t, t + g.d * 3), Q: s(Q, b, m), M: s(M, b, m), C: s(C, b, m), H: H.subarray(b, b + m) }; a += g.n; t += g.d * 3; b += m; return v; });
};
// straal tegen het net van een groep
export const raak = (v, o, r, tot, dx = 0, dy = 0) => {
  const p = [(o[0] - v.lo[0] - dx) * 100, (o[1] - v.lo[1] - dy) * 100, (o[2] - v.lo[2]) * 100]; let bt = tot * 100, raak_ = false;
  for (let i = 0; i < v.I.length; i += 3) {
    const [a, b, c] = [v.I[i], v.I[i + 1], v.I[i + 2]], P = v.X, e1 = P.map(q => q[b] - q[a]), e2 = P.map(q => q[c] - q[a]), h = [r[1] * e2[2] - r[2] * e2[1], r[2] * e2[0] - r[0] * e2[2], r[0] * e2[1] - r[1] * e2[0]], det = e1[0] * h[0] + e1[1] * h[1] + e1[2] * h[2]; if (abs(det) < 1e-9) continue;
    const w = P.map((q, k) => p[k] - q[a]), u = (w[0] * h[0] + w[1] * h[1] + w[2] * h[2]) / det; if (u < 0 || u > 1) continue; const q = [w[1] * e1[2] - w[2] * e1[1], w[2] * e1[0] - w[0] * e1[2], w[0] * e1[1] - w[1] * e1[0]], s = (r[0] * q[0] + r[1] * q[1] + r[2] * q[2]) / det; if (s < 0 || u + s > 1) continue;
    const t = (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]) / det; if (t > 0 && t < bt) { bt = t; raak_ = true; } }
  return raak_ ? bt / 100 : null;
};

// straal tegen het dek van de brug zelf (kop.dek: [x, y, z] op de as, van zuid naar noord); het open stuk telt niet mee
export const raakDek = (kop, lok, o, r, tot) => { const L = kop.dek, open = fase(lok) === 'geen klep'; for (let i = 1; i < L.length; i++) { const a = L[i - 1], b = L[i], z = (a[2] + b[2]) / 2; if (open && a[3] >= 0 && b[3] <= 60 || abs(r[2]) < 1e-6) continue; const t = (z - o[2]) / r[2]; if (t <= 0 || t > tot) continue; const x = o[0] + r[0] * t - a[0], y = o[1] + r[1] * t - a[1], ex = b[0] - a[0], ey = b[1] - a[1], l = hypot(ex, ey), s = (x * ex + y * ey) / l, d = (y * ex - x * ey) / l; if (s >= 0 && s <= l && abs(d) < 10.8) return t; } return null; };

const STAND = { 'oude klep': 'De brug is dicht. De oude klep ligt er nog in; de voorbereidingen om hem eruit te halen zijn bezig.', 'geen klep': 'De brug is dicht en de klep is eruit: tussen de boog en de brugkelder zit een open gat. De nieuwe klep van ongeveer 1450 ton komt van 1 tot 4 februari 2027 over het water.', 'nieuwe klep': 'De brug is nog dicht. De nieuwe klep zit erin en wordt afgesteld en getest.' };
const UITLEG = {
  'Papendrechtse Brug': 'De brug in de N3 krijgt een nieuw beweegbaar deel, een nieuw bewegingswerk en nieuwe bediening. Tegelijk wordt de vaste boogbrug opgeknapt.',
  Brugkelder: 'De kelder van 25 bij 25 meter krijgt sterkere muren en een nieuw bewegingswerk. Hier draait straks het zware eind van de klep in weg.',
  'Nieuw bruggebouw': 'Staat sinds 3 november 2026 op vier betonnen consoles tegen de brugkelder. Het weegt ongeveer 400 ton en heeft twee verdiepingen vol techniek voor de bediening.',
  'Consoles voor het bruggebouw': 'Op deze vier betonnen consoles komt het nieuwe bruggebouw te staan.',
  'Drijvend werkterrein': 'Pontons rond de brugkelder zijn de bouwplaats. Vrachtwagens rijden erop vanaf een tijdelijke kade aan de Visschersbuurt. Ongeveer een keer per maand gaat het ponton uit de opening opzij, zodat hoge schepen erdoor kunnen.',
  Hangsteiger: 'Onder de helft van de boog hangt een steiger van 100 meter, met de onderkant op 10,4 m NAP. Tot 18 januari 2027 aan de Dordtse kant, daarna aan de Papendrechtse kant.',
  'Onderhoud aan de boog': 'Boutverbindingen in de stalen boog worden hersteld, in ingepakte steigers.',
  'Steiger om de oplegpijler': 'De pijler waar het eind van de klep op rust wordt versterkt.',
  'Afzetting N3, Dordtse kant': 'De N3 is in beide richtingen dicht vanaf de Merwedestraat. De omleiding loopt over de A15 en de A16.',
  'Afzetting N3, Papendrechtse kant': 'De N3 is dicht vanaf de Burgemeester Keijzerweg. Die ligt net buiten dit model, daarom staan de hekken hier op de brug.'
};
const GESCHAT = { 'Drijvend werkterrein': 'Plek en vorm van de pontons zijn op het oog overgenomen van foto\'s van november 2026; de maten zijn geschat. Alleen bij de bekende dagen ligt het ponton hier opzij.', 'Nieuw bruggebouw': 'Rijkswaterstaat noemt verschillende maten; hier is het 20 bij 4,5 meter en 9 meter hoog. De hoogte boven het water is geschat.', Brugkelder: 'De indeling binnen en de wanden zijn geschat naar foto\'s.', Hangsteiger: 'Lengte, plek en hoogte komen van Rijkswaterstaat; zeilen en ophanging zijn geschat.' };

export const maakLaag = async (G, U) => {
  const { gl, KOP, UIT_V, DIEP_F, klein } = G, M = U.M, D = await G.haal(G.map + 'stad/brugwerk/brugwerk.bin?v=1'), { kop } = D, V = ontleed(D, G.lees16, G.lees32), LAAG = 'brugwerk', EENHEID = 24; let aan = true, nu = NaN, zicht = [], sleutel = '';
  const LF = G.LF.replace(/else if\(soort==15\)\{ c=pow\(vT,vec3\(2\.2\)\);[^{}]*\}/, 'else if(soort==15){ c=pow(vT,vec3(2.2)); if(vL.x>0.) c=pow(textureGrad(werkT,vL.xy,bx,by).rgb,vec3(2.2)); }').replace('void main(){', 'void main(){ vec2 bx=dFdx(vL.xy), by=dFdy(vL.xy);').replace('in vec3 vP, vN, vL;', 'in vec3 vP, vN, vL; uniform sampler2D werkT;');
  if (!LF.includes('werkT,vL')) console.warn('brugwerk: de borden werken niet meer, stad.js is veranderd');
  const NET_V = KOP + `layout(location=0) in vec3 q; layout(location=1) in vec3 n; layout(location=2) in vec3 k; layout(location=3) in vec2 f; uniform mat4 PV; uniform vec3 lo; uniform int mat_; ${UIT_V}
void main(){ vP=q*.01+lo; vN=normalize(n); vM=mat_; vT=k; vL=vec3(f,0.); vD=vec4(0); gl_Position=PV*vec4(vP,1.); }`;
  const BALK_V = KOP + `layout(location=0) in vec3 q; layout(location=1) in vec3 n; layout(location=3) in vec3 a; layout(location=4) in vec3 b; layout(location=5) in vec4 k; layout(location=6) in vec2 m; uniform mat4 PV; uniform vec3 lo; uniform int mat_; ${UIT_V}
void main(){ vec3 A=a*.01+lo, B=b*.01+lo, d=normalize(B-A); float g=k.w*3.14159265; vec3 r=vec3(-sin(g),cos(g),0.), s=abs(d.z)>.96?normalize(r-d*dot(r,d)):normalize(cross(vec3(0,0,1),d)), u=cross(d,s); vec2 w=m*m*4.;
  vP=mix(A,B,q.x)+s*q.y*w.x+u*q.z*w.y; vN=n.x*d+n.y*s+n.z*u; vM=mat_; vT=k.rgb; vL=vec3(0); vD=vec4(0); gl_Position=PV*vec4(vP,1.); }`;
  const net = G.maak(NET_V, LF), balk = G.maak(BALK_V, LF), netd = G.maak(NET_V, DIEP_F), balkd = G.maak(BALK_V, DIEP_F); await G.gereed(net, balk, netd, balkd);
  // licht en texturen overnemen van de stammen, zoals stadsbrug.js
  const erf = p => { const a = G.P.stam.p; gl.useProgram(p.p); for (let i = 0; i < gl.getProgramParameter(p.p, gl.ACTIVE_UNIFORMS); i++) { const { name, size, type } = gl.getActiveUniform(p.p, i); for (let k = 0; k < size; k++) { const n = size > 1 ? name.replace('[0]', `[${k}]`) : name, l = gl.getUniformLocation(a, n), m = gl.getUniformLocation(p.p, n); if (!l || !m) continue; const v = gl.getUniform(a, l); if (type === gl.FLOAT) gl.uniform1f(m, v); else if (type === gl.FLOAT_VEC2) gl.uniform2fv(m, v); else if (type === gl.FLOAT_VEC3) gl.uniform3fv(m, v); else if (type === gl.FLOAT_VEC4) gl.uniform4fv(m, v); else if (type === gl.FLOAT_MAT4) gl.uniformMatrix4fv(m, false, v); else if (typeof v === 'number') gl.uniform1i(m, v); } } };
  G.P.werknet = net; G.P.werkbalk = balk; for (const p of [net, balk]) { erf(p); G.zetLicht(p); }
  for (const p of [net, balk, netd, balkd]) { gl.useProgram(p.p); gl.uniform3f(p.u.sLo, -1e5, -1e5, -1e3); gl.uniform3f(p.u.sHi, 1e5, 1e5, 1e3); if (p.u.werkT) gl.uniform1i(p.u.werkT, EENHEID); }
  const verf = G.MI('stof'), tex = gl.createTexture(), bind = () => { gl.activeTexture(gl.TEXTURE0 + EENHEID); gl.bindTexture(gl.TEXTURE_2D, tex); gl.activeTexture(gl.TEXTURE4); };
  gl.activeTexture(gl.TEXTURE0 + EENHEID); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array([230, 190, 60])); gl.activeTexture(gl.TEXTURE4);
  fetch(G.map + 'stad/brugwerk/borden.webp?v=1').then(a => { if (!a.ok) throw new Error('borden.webp'); return a.blob(); }).then(b => createImageBitmap(b)).then(b => { gl.activeTexture(gl.TEXTURE0 + EENHEID); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, b); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.activeTexture(gl.TEXTURE4); b.close(); G.vuil(); }).catch(e => console.warn('brugwerk', e));
  const doosP = [], doosI = []; for (let k = 0; k < 3; k++) for (const s of [-1, 1]) { const o = doosP.length / 6, n = [0, 0, 0]; n[k] = s; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const q = [0, 0, 0]; q[k] = s; q[(k + 1) % 3] = a; q[(k + 2) % 3] = b; doosP.push((q[0] + 1) / 2, q[1], q[2], ...n); } doosI.push(...(s > 0 ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2]).map(i => o + i)); }
  const doosB = G.buffer(new Float32Array(doosP)), doosE = G.buffer(new Uint16Array(doosI), gl.ELEMENT_ARRAY_BUFFER), attr = (l, n, soort, norm, stap, o, per = 0) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, soort, norm, stap, o); if (per) gl.vertexAttribDivisor(l, 1); };
  const maak = v => { // elk vlak heeft eigen hoekpunten, dus de normaal volgt uit de driehoek
    const N = new Float32Array(v.n * 3); for (let i = 0; i < v.I.length; i += 3) { const [a, b, c] = [v.I[i], v.I[i + 1], v.I[i + 2]], e = v.X.map(q => q[b] - q[a]), f = v.X.map(q => q[c] - q[a]), n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]; for (const k of [a, b, c]) for (let j = 0; j < 3; j++) N[k * 3 + j] += n[j]; }
    const d = new DataView(new ArrayBuffer(v.n * 20)); for (let i = 0, o = 0; i < v.n; i++, o += 20) { const l = hypot(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]) || 1; for (let k = 0; k < 3; k++) { d.setUint16(o + k * 2, v.X[k][i], true); d.setInt8(o + 8 + k, N[i * 3 + k] / l * 127); d.setUint8(o + 12 + k, v.K[k][i]); } d.setUint16(o + 16, v.T[0][i], true); d.setUint16(o + 18, v.T[1][i], true); }
    const m = v.H.length, e = new DataView(new ArrayBuffer(max(1, m) * 20)); for (let i = 0, o = 0; i < m; i++, o += 20) { for (let k = 0; k < 6; k++) e.setUint16(o + k * 2, v.Q[k][i], true); for (let k = 0; k < 3; k++) e.setUint8(o + 12 + k, v.C[k][i]); e.setUint8(o + 15, v.H[i]); e.setUint8(o + 16, v.M[0][i]); e.setUint8(o + 17, v.M[1][i]); }
    const vb = G.buffer(d.buffer), ib = G.buffer(new Uint16Array(v.I), gl.ELEMENT_ARRAY_BUFFER), bb = G.buffer(e.buffer);
    v.vao = gl.createVertexArray(); gl.bindVertexArray(v.vao); gl.bindBuffer(gl.ARRAY_BUFFER, vb); attr(0, 3, gl.UNSIGNED_SHORT, false, 20, 0); attr(1, 3, gl.BYTE, true, 20, 8); attr(2, 3, gl.UNSIGNED_BYTE, true, 20, 12); attr(3, 2, gl.UNSIGNED_SHORT, true, 20, 16); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib);
    v.bao = gl.createVertexArray(); gl.bindVertexArray(v.bao); gl.bindBuffer(gl.ARRAY_BUFFER, doosB); attr(0, 3, gl.FLOAT, false, 24, 0); attr(1, 3, gl.FLOAT, false, 24, 12); gl.bindBuffer(gl.ARRAY_BUFFER, bb); attr(3, 3, gl.UNSIGNED_SHORT, false, 20, 0, 1); attr(4, 3, gl.UNSIGNED_SHORT, false, 20, 6, 1); attr(5, 4, gl.UNSIGNED_BYTE, true, 20, 12, 1); attr(6, 2, gl.UNSIGNED_BYTE, true, 20, 16, 1); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, doosE); gl.bindVertexArray(null); };
  // wat staat er nu: bij een andere fase opnieuw tekenen en het gat in de brug bijwerken
  const kijk = lok => { nu = lok; const f = aan ? fase(lok) : null, weg = opzij(kop, lok); const s = [f, weg, ...V.map(g => aan && staatEr(g, lok) ? 1 : 0)].join(); if (s === sleutel) return; sleutel = s; zicht = V.filter(g => aan && staatEr(g, lok)); for (const g of V) g.schuif = g.los === 'opzij' && weg ? kop.schuif : [0, 0]; G.brugGat = aan ? gat(kop, lok) : null; G.vuil(); };
  let zaad = 0; const teken = (PV, oog) => { // zonder oog: alleen de diepte, voor de schaduw
    kijk(G.nu()); let n = 0; const Z = zicht.filter(g => { const x = g.mid[0] + g.schuif[0], y = g.mid[1] + g.schuif[1]; g.v = oog ? hypot(max(abs(oog[0] - x) - g.half[0], 0), max(abs(oog[1] - y) - g.half[1], 0), oog[2] - g.mid[2]) : 0; return g.v < (klein ? 2500 : 6000) && (!oog || G.inbeeld({ x, y, h: g.mid[2] + g.half[2] }, PV, hypot(g.half[0], g.half[1]) + 5)); }); if (!Z.length) return 0;
    for (const g of Z) if (!g.vao) maak(g); if (oog) bind(); const L = G.licht(), c = G.cam.d, voet = c < .5; zaad = (zaad + 1) % 4;
    const zet = p => { gl.useProgram(p.p); gl.uniformMatrix4fv(p.u.PV, false, PV); if (!oog) return p; gl.uniform1i(p.u.mat_, verf); gl.uniform3fv(p.u.oog, oog); gl.uniform1f(p.u.zaad, zaad); gl.uniform1f(p.u.beeldpunt, 2 / (hypot(PV[1], PV[5], PV[9]) * gl.drawingBufferHeight)); if (L) gl.uniform4f(p.u.weer, L.nat, L.dek, L.mist / (voet ? 1 : max(1, c / 160)), max(voet ? 2 : c * .85, min(400, .024 / L.mist * 3))); return p; }, lo = (p, g) => gl.uniform3f(p.u.lo, g.lo[0] + g.schuif[0], g.lo[1] + g.schuif[1], g.lo[2]);
    let p = zet(oog ? net : netd); for (const g of Z) if (g.d) { lo(p, g); gl.bindVertexArray(g.vao); gl.drawElements(gl.TRIANGLES, g.d * 3, gl.UNSIGNED_SHORT, 0); n += g.d; }
    p = zet(oog ? balk : balkd); for (const g of Z) { const m = g.v > (klein ? 1200 : 2500) ? 0 : g.bal[0] + (oog && g.v < (klein ? 220 : 600) ? g.bal[1] : 0); if (!m) continue; lo(p, g); gl.bindVertexArray(g.bao); gl.drawElementsInstanced(gl.TRIANGLES, 36, gl.UNSIGNED_SHORT, 0, m); n += m * 12; }
    gl.bindVertexArray(null); return n; };
  if (M && M.stadKlaar) M.stadKlaar.then(S => { if (!S) return; const oud = S.teken; S.teken = (PV, oog, ...r) => { const n = oud(PV, oog, ...r); if (!oog && G.LAAG[LAAG]) teken(PV, null); return n; }; G.vuil(); });
  // bouwlampen op de pontons, in het donker
  const [px, py] = kop.pontons[1].vlak[0], [qx, qy] = kop.pontons[1].vlak[1], ux = (qx - px) / hypot(qx - px, qy - py), uy = (qy - py) / hypot(qx - px, qy - py), op = (s, t) => [px + (s - 35) * ux - (t + 29) * uy, py + (s - 35) * uy + (t + 29) * ux], LAMP = [[36, -15, 6.6], [62, -28, 6.6], [80, -43.6, 6.6], [100, -30, 6.6], [118, -34, 7.4], [60, 9, 16], [36, -5.6, 13.6]].map(([s, t, z]) => [...op(s, t), z]);
  const uit = (tekst, url) => { const a = U.mk ? U.mk('a', tekst) : document.createElement('a'); a.textContent = tekst; a.href = url; a.target = '_blank'; a.rel = 'noopener'; return a; }, alinea = (t, klas) => { const p = document.createElement('p'); p.textContent = t; if (klas) p.className = klas; return p; };
  const kaart = titel => { const u = [], w = UITLEG[titel]; if (w) u.push(alinea(w)); u.push(alinea('Dicht voor al het verkeer van 17 juli 2026 tot en met 21 april 2027. Schepen hoger dan 12,9 m NAP kunnen tot en met 31 augustus 2027 alleen op afgesproken dagen langs.'), alinea(GESCHAT[titel] || 'De losse spullen en hun plek zijn geschat naar foto\'s van Rijkswaterstaat.', 'dd-noot'), uit('Lees meer bij Rijkswaterstaat', PAGINA)); return u; };
  const MIDDEN = [2716, 1812];
  return {
    laag: LAAG, knop: 'Werk aan de Papendrechtse Brug', aan: true,
    schakel: a => { aan = a; kijk(G.nu()); },
    vast: (PV, oog) => teken(PV, oog),
    los: (t, lok, dt, oog) => { kijk(lok); const L = G.licht(); if (!fase(lok) || !L || !(L.lamp > .05) || hypot(oog[0] - MIDDEN[0], oog[1] - MIDDEN[1]) > 5000) return {}; const licht = []; for (const [x, y, z] of LAMP) licht.push(x, y, z, 0, 1, .93, .78, .8, .9, .9); return { licht }; },
    kies: (oog, r, tot) => { kijk(G.nu()); let b = null; for (const g of zicht) { if (!g.titel) continue; const R = hypot(...g.half) + 1, w = [0, 1, 2].map(k => g.mid[k] + (g.schuif[k] || 0) - oog[k]), l = w[0] * r[0] + w[1] * r[1] + w[2] * r[2]; if (w[0] ** 2 + w[1] ** 2 + w[2] ** 2 - l * l > R * R) continue; const t = raak(g, oog, r, b ? b.t : tot, ...g.schuif); if (t !== null) b = { t, g }; }
      if (fase(nu) && aan) { const t = raakDek(kop, nu, oog, r, b ? b.t : tot); if (t !== null) b = { t: t - .7, g: { titel: 'Papendrechtse Brug' } }; }
      if (!b) return null; const titel = b.g.titel; return { t: b.t - .3, titel, tekst: STAND[fase(nu)], delen: kaart(titel) }; },
    namen: [{ naam: 'Papendrechtse Brug', x: MIDDEN[0], y: 1709, z: 48, soort: 'brug', zicht: 4000 }],
    zoek: tekst => { const q = tekst.toLowerCase().trim(); return q.length > 2 && ['papendrechtse brug', 'papendrechtsebrug', 'merwedebrug papendrecht', 'werk aan de papendrechtse brug', 'brug papendrecht'].some(n => n.includes(q)) ? [{ naam: 'Papendrechtse Brug', bij: fase(G.nu()) ? 'dicht t/m 21 april 2027' : 'brug in de N3', x: MIDDEN[0], y: MIDDEN[1], d: 190, soort: 'brug' }] : []; },
    staat: () => ({ fase: fase(nu), groepen: zicht.map(g => g.naam), opzij: opzij(kop, nu), gat: !!G.brugGat }), kop
  };
};
