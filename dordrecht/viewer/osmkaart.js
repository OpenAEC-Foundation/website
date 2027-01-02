// OpenStreetMap door de tijd: wegen, water, groen en gebouwen met een begin- en eindjaar (bouw/osmtijd/), voor elk jaar door de viewer zelf getekend.
// De kaart komt als twee beelden over het terrein: een grof beeld van de hele gemeente en een fijn beeld rond de plek waar je kijkt.
const { min, max, abs, round } = Math;
export const EERSTE = 1815, LAATSTE = 2026;
export const zichtbaar = (van, tot, jaar) => van <= jaar && jaar < tot;
// alle jaren als lagen voor de tijdbalk
export const osmLagen = () => [...Array(LAATSTE - EERSTE + 1)].map((_, i) => ({ id: 'osm_' + (EERSTE + i), groep: 'osm', osm: 1, jaar: EERSTE + i, naam: `OpenStreetMap, terug naar ${EERSTE + i}`, vak: [-3300, -10575, 15000, 12800], bron: '© OpenStreetMap-bijdragers (ODbL), BAG, en Kadaster, Topotijdreis, via Esri Nederland' }));
// het fijne beeld: hoe breed, en of het opnieuw moet
export const breedte = d => max(420, min(16000, 2 ** (round(Math.log2(max(d, 1) * 2.6) * 2) / 2)));
export const ontleed = ({ kop, B }, lees16) => {
  const s = kop.vlak, [x, y, ix, nv, nt] = [s.n, s.n, s.t, s.o, s.o].map((n, i) => lees16(B, s.p[i], n)), kl = B.subarray(s.p[5], s.p[5] + s.o), va = lees16(B, s.p[6], s.o), to = lees16(B, s.p[7], s.o), d = new Uint16Array(s.n * 5), id = new Uint32Array(s.t); let v = 0, t = 0, grond = 0;
  for (let k = 0; k < s.o; k++) { const v0 = v; for (const e = v + nv[k]; v < e; v++) d.set([x[v], y[v], va[k], to[k], kl[k]], v * 5); for (const e = t + nt[k] * 3; t < e; t++) id[t] = ix[t] + v0; if (k + 1 === s.grond) grond = t; }
  const l = kop.lijn, X = lees16(B, l.p[0], l.n), Y = lees16(B, l.p[1], l.n), N = lees16(B, l.p[2], l.o), K = B.subarray(l.p[3], l.p[3] + l.o), A = lees16(B, l.p[4], l.o), E = lees16(B, l.p[5], l.o), W = B.subarray(l.p[6], l.p[6] + l.o), r = new Uint16Array((l.n - l.o) * 8), vak = kop.weg.map(() => [0, 0]); let p = 0, q = 0;
  for (let k = 0; k < l.o; k++) { if (!vak[K[k]][1]) vak[K[k]][0] = q; for (let i = 0; i < N[k] - 1; i++, q++) r.set([X[p + i], Y[p + i], X[p + i + 1], Y[p + i + 1], A[k], E[k], W[k], K[k]], q * 8); vak[K[k]][1] = q - vak[K[k]][0]; p += N[k]; }
  return { d, id, grond, r, vak };
};
const VLAK = [[.78, .84, .65], [.88, .86, .70], [.55, .70, .47], [.68, .77, .58], [.69, .84, .60], [.88, .84, .78], [.94, .89, .74], [.52, .71, .85], [.62, .31, .27]], LIJN = [[.24, .24, .26], [.87, .42, .30], [.95, .72, .36], [1, 1, .98], [.72, .52, .36]];
const kleuren = (n, L) => `const vec3 ${n}[${L.length}]=vec3[](${L.map(k => `vec3(${k.map(v => v.toFixed(3))})`)});`;
const F = `#version 300 es
precision highp float; flat in vec3 k; in vec2 q; flat in vec2 maat; out vec4 uit;
void main(){ if(maat.x>0.){ float u=max(max(-q.x,q.x-maat.x),0.); if(length(vec2(u,q.y))>maat.y) discard; } uit=vec4(k,1.); }`;
const VLAK_V = `#version 300 es
layout(location=0) in uvec4 a; layout(location=1) in uint kl; uniform vec4 vak; uniform vec3 los; uniform float jaar; flat out vec3 k; out vec2 q; flat out vec2 maat; ${kleuren('K', VLAK)}
void main(){ vec2 w=(vec2(a.xy)*los.z+los.xy-vak.xy)/vak.zw*2.-1.; k=K[kl]; q=vec2(0.); maat=vec2(0.); gl_Position=float(a.z)<=jaar&&jaar<float(a.w)?vec4(w.x,-w.y,0.,1.):vec4(2.,2.,2.,1.); }`;
// een stuk weg als rechthoek met ronde uiteinden; nooit smaller dan een beeldpunt
const LIJN_V = `#version 300 es
layout(location=0) in uvec4 a; layout(location=1) in uvec4 b; uniform vec4 vak; uniform vec3 los; uniform float jaar, px, rand; flat out vec3 k; out vec2 q; flat out vec2 maat; ${kleuren('K', LIJN)}
void main(){ vec2 A=vec2(a.xy)*los.z+los.xy, B=vec2(a.zw)*los.z+los.xy, d=B-A; float l=length(d), h=max(float(b.z)*.05,px*(b.w==4u?.45:.7))+rand; d=l>0.?d/l:vec2(1.,0.); vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1); q=vec2(mix(-h,l+h,c.x),mix(-h,h,c.y)); maat=vec2(max(l,.001),h);
 vec2 w=(A+d*q.x+vec2(-d.y,d.x)*q.y-vak.xy)/vak.zw*2.-1.; k=rand>0.?K[b.w]*.62:K[b.w]; gl_Position=float(b.x)<=jaar&&jaar<float(b.y)?vec4(w.x,-w.y,0.,1.):vec4(2.,2.,2.,1.); }`;

export const maakOsm = async ({ gl, haal, map, lees16, maak, klein }) => {
  const bron = await haal(map + 'stad/osm/osm.bin?v=304300'), D = ontleed(bron, lees16), { x: X, y: Y, s: S } = bron.kop, pv = maak(VLAK_V, F), pl = maak(LIJN_V, F), N = min(klein ? 1024 : 2048, gl.getParameter(gl.MAX_TEXTURE_SIZE)), ani = gl.getExtension('EXT_texture_filter_anisotropic');
  const buf = (d, w = gl.ARRAY_BUFFER) => { gl.bindVertexArray(null); const b = gl.createBuffer(); gl.bindBuffer(w, b); gl.bufferData(w, d, gl.STATIC_DRAW); return b; };
  const vb = buf(D.d), ib = buf(D.id, gl.ELEMENT_ARRAY_BUFFER), rb = buf(D.r), vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.enableVertexAttribArray(0); gl.vertexAttribIPointer(0, 4, gl.UNSIGNED_SHORT, 10, 0); gl.enableVertexAttribArray(1); gl.vertexAttribIPointer(1, 1, gl.UNSIGNED_SHORT, 10, 8);
  const lijn = D.vak.map(([a, n]) => { const v = gl.createVertexArray(); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER, rb); for (const i of [0, 1]) { gl.enableVertexAttribArray(i); gl.vertexAttribIPointer(i, 4, gl.UNSIGNED_SHORT, 16, a * 16 + i * 8); gl.vertexAttribDivisor(i, 1); } return { v, n }; }); gl.bindVertexArray(null);
  // een gedeeld scherp doek; daarvandaan gaat het beeld naar de twee texturen
  const ms = gl.createRenderbuffer(), fm = gl.createFramebuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, ms); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, min(4, gl.getParameter(gl.MAX_SAMPLES)), gl.RGBA8, N, N); const was = gl.getParameter(gl.FRAMEBUFFER_BINDING); gl.bindFramebuffer(gl.FRAMEBUFFER, fm); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, ms);
  const doek = () => { const t = gl.createTexture(), f = gl.createFramebuffer(); gl.activeTexture(gl.TEXTURE10); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, Math.floor(Math.log2(N)) + 1, gl.RGBA8, N, N); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); if (ani) gl.texParameterf(gl.TEXTURE_2D, ani.TEXTURE_MAX_ANISOTROPY_EXT, 8); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.activeTexture(gl.TEXTURE4); return { t, f, v: [0, 0, 1, 1], jaar: 0 }; };
  const grof = doek(), fijn = doek(); gl.bindFramebuffer(gl.FRAMEBUFFER, was); grof.v = [-3400, -10700, 15300, 12900]; let jaar = EERSTE;
  const teken = o => { const oud = gl.getParameter(gl.FRAMEBUFFER_BINDING), kijk = gl.getParameter(gl.VIEWPORT), aan = [gl.DEPTH_TEST, gl.CULL_FACE, gl.BLEND, gl.SCISSOR_TEST].filter(k => gl.isEnabled(k)); aan.forEach(k => gl.disable(k)); const px = max(o.v[2], o.v[3]) / N;
    gl.bindFramebuffer(gl.FRAMEBUFFER, fm); gl.viewport(0, 0, N, N); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); for (const p of [pv, pl]) { gl.useProgram(p.p); gl.uniform4fv(p.u.vak, o.v); gl.uniform3f(p.u.los, X, Y, S); gl.uniform1f(p.u.jaar, jaar); }
    gl.useProgram(pv.p); gl.bindVertexArray(vao); gl.drawElements(gl.TRIANGLES, D.grond, gl.UNSIGNED_INT, 0);
    gl.useProgram(pl.p); gl.uniform1f(pl.u.px, px); for (const rand of px < 2.5 ? [max(.5, px * .8), 0] : [0]) { gl.uniform1f(pl.u.rand, rand); for (const i of [4, 3, 2, 1, 0]) if (!(rand && (i === 4 || i === 0))) { gl.bindVertexArray(lijn[i].v); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, lijn[i].n); } }
    gl.useProgram(pv.p); gl.bindVertexArray(vao); gl.drawElements(gl.TRIANGLES, D.id.length - D.grond, gl.UNSIGNED_INT, D.grond * 4); gl.bindVertexArray(null);
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, fm); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, o.f); gl.blitFramebuffer(0, 0, N, N, 0, 0, N, N, gl.COLOR_BUFFER_BIT, gl.NEAREST); gl.activeTexture(gl.TEXTURE10); gl.bindTexture(gl.TEXTURE_2D, o.t); gl.generateMipmap(gl.TEXTURE_2D); gl.activeTexture(gl.TEXTURE4);
    gl.bindFramebuffer(gl.FRAMEBUFFER, oud); gl.viewport(...kijk); aan.forEach(k => gl.enable(k)); o.jaar = jaar; };
  // geeft true als er iets nieuw is getekend
  // vlug: alleen het fijne beeld, voor tijdens het schuiven; klaar() zegt of de videokaart het vorige beeld af heeft
  let hek = null; const klaar = () => { if (!hek) return true; const s = gl.clientWaitSync(hek, 0, 0); if (s === gl.TIMEOUT_EXPIRED) return false; gl.deleteSync(hek); hek = null; return true; };
  const werkBij = (cam, vlug) => { const b = breedte(cam.d), v = fijn.v, x = v[0] + v[2] / 2, y = v[1] + v[3] / 2, over = v[2] !== b || max(abs(cam.x - x), abs(cam.y - y)) > b * .12; let n = false; if (over) fijn.v = [cam.x - b / 2, cam.y - b / 2, b, b]; if (over || fijn.jaar !== jaar) { teken(fijn); n = true; } if (!vlug && grof.jaar !== jaar) { teken(grof); n = true; } if (n) { if (hek) gl.deleteSync(hek); hek = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); } return n; };
  return { grof, fijn, werkBij, klaar, zet: (j, cam, vlug) => { jaar = j; return werkBij(cam, vlug); }, aantal: bron.kop.aantal };
};
