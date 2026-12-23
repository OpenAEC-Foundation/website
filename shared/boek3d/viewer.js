// Toont een model uit een boek in 3D (vormen: kern.js en het bestand per boek): draaien, zoomen, doorsnijden,
// van onderen bekijken en downloaden als GLB. Eigen kleine WebGL2-viewer, zonder bibliotheek.
(function () {
  'use strict';
  const { sin, cos, PI, min, max, hypot } = Math;
  const VLAK = `#version 300 es
layout(location=0) in vec3 pos; layout(location=1) in vec3 nor; layout(location=2) in vec2 tex; layout(location=3) in float mat;
uniform mat4 kijk; out vec3 n, p; out vec2 t; flat out int m;
void main(){ n=nor; p=pos; t=tex; m=int(mat+.5); gl_Position=kijk*vec4(pos,1.); }`;
  const KLEUR = `#version 300 es
precision highp float; in vec3 n, p; in vec2 t; flat in int m; out vec4 uit;
uniform vec4 snij; uniform vec3 oog; uniform float gravure, fijn;
float lijn(float x, float dik){ float w=fwidth(x), d=abs(fract(x-.5)-.5); return (1.-smoothstep(dik, dik+w*1.2, d))*clamp(1.4-w*2.2,0.,1.); }
float ruis(vec2 v){ return fract(sin(dot(v,vec2(12.9898,78.233)))*43758.5453); }
void main(){
  if(dot(p,snij.xyz)>snij.w) discard;
  vec3 basis; vec2 maat; float dik;
  if(m==0){ basis=vec3(.72,.39,.27); maat=vec2(.22,.065); dik=.07; }
  else if(m==1){ basis=vec3(.86,.79,.66); maat=vec2(.55,.3); dik=.012; }
  else if(m==2){ basis=vec3(.80,.74,.64); maat=vec2(.5,.25); dik=.012; }
  else if(m==3){ basis=vec3(.70,.71,.71); maat=vec2(1.2,.6); dik=.0; }
  else if(m==4){ basis=vec3(.86,.78,.60); maat=vec2(9.,9.); dik=0.; }
  else if(m==5){ basis=vec3(.74,.56,.36); maat=vec2(9.,9.); dik=0.; }
  else if(m==7){ basis=vec3(.74,.41,.28); maat=vec2(9.,9.); dik=0.; }
  else if(m==8){ basis=vec3(.80,.77,.70); maat=vec2(9.,9.); dik=0.; }
  else if(m==9){ basis=vec3(.42,.46,.50); maat=vec2(9.,9.); dik=0.; }
  else if(m==10){ basis=vec3(.62,.66,.69); maat=vec2(9.,9.); dik=0.; }
  else if(m==11){ basis=vec3(.78,.40,.24); maat=vec2(9.,9.); dik=0.; }
  else if(m==12){ basis=vec3(.36,.40,.46); maat=vec2(9.,9.); dik=0.; }
  else if(m==13){ basis=vec3(.62,.53,.40); maat=vec2(9.,9.); dik=0.; }
  else if(m==14){ basis=vec3(.96,.95,.91); maat=vec2(9.,9.); dik=0.; }
  else { basis=vec3(.72,.84,.88); maat=vec2(9.,9.); dik=0.; }
  // De achterkant is alleen te zien waar het lichaam is doorgesneden: teken daar het snijvlak.
  if(!gl_FrontFacing){
    vec3 a=abs(snij.xyz), r=oog+(p-oog)*(snij.w-dot(oog,snij.xyz))/dot(p-oog,snij.xyz); vec2 q=a.x>.5?r.yz:a.y>.5?r.xz:r.xy; float h=lijn((q.x+q.y)*fijn,.06);
    vec3 k=gravure>.5?mix(vec3(.93,.90,.83),vec3(.12,.11,.10),h):mix(vec3(.52,.16,.10),vec3(.95,.80,.66),h*.55);
    if(m==4) k=mix(k,vec3(.88,.83,.70),.75);
    uit=vec4(k,1.); return;
  }
  vec3 N=normalize(n), L=normalize(vec3(-.45,-.6,.85)), V=normalize(oog-p);
  // Omtreklijn waar een rond vlak uit het zicht draait.
  float zij=dot(N,V), om=1.-smoothstep(0.,max(fwidth(zij)*1.5,.02),zij);
  float rij=floor(t.y/maat.y), x=t.x/maat.x+mod(rij,2.)*.5;
  float voeg=dik>0.?max(lijn(t.y/maat.y,dik),m==5?0.:lijn(x,dik*maat.y/maat.x)):0.;
  float licht=.46+.38*max(0.,dot(N,L))+.34*max(0.,dot(N,V))+.06*N.z;
  if(gravure>.5){
    // Arcering van de gravure: hoe donkerder het vlak, hoe zwaarder de lijn.
    float s=clamp(1.02-licht,0.,.6), g=m==0||m==2?lijn(t.y/.065,.05+s*.55):lijn((p.x+p.y*.6+p.z)*fijn*2.,.02+s*.4);
    uit=vec4(mix(vec3(.975,.96,.92),vec3(.13,.12,.11),max(max(g*.9,voeg*.35),om)),1.); return;
  }
  float v=m==7?t.x-.5:ruis(vec2(rij,floor(x)))-.5, ver=m==7?1.2:clamp(1.-fwidth(t.y/maat.y)*1.5,0.,1.);
  vec3 k=basis*(1.+v*(m==0||m==7?.24:.07)*ver); k=mix(k,m==0?vec3(.86,.80,.71):basis*.72,voeg*.85);
  uit=vec4(min(vec3(1.),k*licht)*(1.-.6*om),1.);
}`;
  const LIJN = `#version 300 es
layout(location=0) in vec3 pos; uniform mat4 kijk; out vec3 p; void main(){ p=pos; gl_Position=kijk*vec4(pos,1.); gl_Position.z-=.0006*gl_Position.w; }`;
  const INKT = `#version 300 es
precision highp float; in vec3 p; uniform vec4 snij; uniform float sterk; out vec4 uit; void main(){ if(dot(p,snij.xyz)>snij.w) discard; uit=vec4(vec3(.13,.11,.10)*sterk,sterk); }`;

  function kijker(canvas) {
    const gl = canvas.getContext('webgl2', { antialias: true, alpha: true, preserveDrawingBuffer: true });
    if (!gl) return null;
    const prog = (a, b) => { const p = gl.createProgram(); for (const [s, t] of [[gl.VERTEX_SHADER, a], [gl.FRAGMENT_SHADER, b]]) { const h = gl.createShader(s); gl.shaderSource(h, t); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); } gl.linkProgram(p); const u = {}; for (const n of ['kijk', 'snij', 'oog', 'gravure', 'fijn', 'sterk']) u[n] = gl.getUniformLocation(p, n); return { p, u }; };
    const vlak = prog(VLAK, KLEUR), lijn = prog(LIJN, INKT);
    const st = { az: 0, el: 20, dist: 1, schuif: [0, 0], gravure: false, snede: 1, as: 'x' };
    let model, vaoV, vaoL, bufs = [], wacht = 0;
    const buf = (loc, data, n) => { const b = gl.createBuffer(); bufs.push(b); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, n, gl.FLOAT, false, 0, 0); };
    function laad(m) {
      bufs.forEach(b => gl.deleteBuffer(b)); bufs = []; model = m;
      vaoV = gl.createVertexArray(); gl.bindVertexArray(vaoV); buf(0, m.pos, 3); buf(1, m.nor, 3); buf(2, m.tex, 2); buf(3, m.mat, 1);
      vaoL = gl.createVertexArray(); gl.bindVertexArray(vaoL); buf(0, m.lines, 3);
      const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < m.pos.length; i++) { lo[i % 3] = min(lo[i % 3], m.pos[i]); hi[i % 3] = max(hi[i % 3], m.pos[i]); }
      m.lo = lo; m.hi = hi; m.c = lo.map((v, i) => (v + hi[i]) / 2); m.r = hypot(...hi.map((v, i) => v - lo[i])) / 2; if (hi[2] - lo[2] > 1.7 * m.r) m.r *= 1.12;
      begin();
    }
    function begin() { Object.assign(st, { az: model.zicht[0], el: model.zicht[1], dist: 1, schuif: [0, 0], as: model.snij, snede: 1 - model.diep }); teken(); }
    function matrix(b, h) {
      const a = st.az * PI / 180, e = st.el * PI / 180;
      const voor = [-sin(-a) * cos(e), cos(-a) * cos(e), -sin(e)], rechts = [cos(-a), sin(-a), 0], op = [rechts[1] * voor[2] - rechts[2] * voor[1], rechts[2] * voor[0] - rechts[0] * voor[2], rechts[0] * voor[1] - rechts[1] * voor[0]];
      // Passend maken op de omtrek van het model in dit aanzicht, niet op de omhullende bol.
      const f = 3.6, D = model.r * f * .98 * st.dist * max(1, 1.12 * h / b), oog = model.c.map((v, i) => v - voor[i] * D - rechts[i] * st.schuif[0] * model.r - op[i] * st.schuif[1] * model.r);
      const n = max(.05, D - model.r * 2.5), v = D + model.r * 2.5, sx = f * h / b, dot = q => q[0] * oog[0] + q[1] * oog[1] + q[2] * oog[2], A = (v + n) / (v - n), B = -2 * v * n / (v - n);
      const m = [sx * rechts[0], f * op[0], A * voor[0], voor[0], sx * rechts[1], f * op[1], A * voor[1], voor[1], sx * rechts[2], f * op[2], A * voor[2], voor[2], -sx * dot(rechts), -f * dot(op), -A * dot(voor) + B, -dot(voor)];
      return { m, oog };
    }
    function vlakVan() { const i = 'xyz'.indexOf(st.as), a = model.zicht[0] * PI / 180, naar = [-sin(a), -cos(a), 1], k = naar[i] >= 0 ? 1 : -1, s = [0, 0, 0]; s[i] = k; const lo = min(model.lo[i] * k, model.hi[i] * k), hi = max(model.lo[i] * k, model.hi[i] * k); let w = lo + (hi - lo) * st.snede; if (i === 2 && model.stap) w = model.lo[2] + Math.round((w - model.lo[2]) / model.stap[0]) * model.stap[0] - (model.stap[0] - model.stap[1]); return [...s, st.snede >= .999 ? 1e6 : w + 1e-4]; }
    function nu() {
      wacht = 0; if (!model) return;
      const d = min(2, window.devicePixelRatio || 1), b = max(1, Math.round(canvas.clientWidth * d)), h = max(1, Math.round(canvas.clientHeight * d));
      if (canvas.width !== b || canvas.height !== h) { canvas.width = b; canvas.height = h; }
      gl.viewport(0, 0, b, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      const { m, oog } = matrix(b, h), s = vlakVan();
      gl.useProgram(vlak.p); gl.uniformMatrix4fv(vlak.u.kijk, false, m); gl.uniform4fv(vlak.u.snij, s); gl.uniform3fv(vlak.u.oog, oog); gl.uniform1f(vlak.u.gravure, st.gravure ? 1 : 0); gl.uniform1f(vlak.u.fijn, 28 / model.r); gl.bindVertexArray(vaoV);
      // Waar twee lichamen elkaar raken wint het snijvlak van het lichaam ervoor.
      gl.enable(gl.CULL_FACE); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 4); gl.cullFace(gl.BACK); gl.drawArrays(gl.TRIANGLES, 0, model.pos.length / 3);
      gl.disable(gl.POLYGON_OFFSET_FILL); if (s[3] < 1e5) { gl.cullFace(gl.FRONT); gl.drawArrays(gl.TRIANGLES, 0, model.pos.length / 3); } gl.disable(gl.CULL_FACE);
      gl.useProgram(lijn.p); gl.uniformMatrix4fv(lijn.u.kijk, false, m); gl.uniform4fv(lijn.u.snij, s); gl.uniform1f(lijn.u.sterk, st.gravure ? .95 : .6); gl.bindVertexArray(vaoL); gl.drawArrays(gl.LINES, 0, model.lines.length / 3);
    }
    function teken() { if (!wacht) wacht = requestAnimationFrame(nu); }
    return { st, laad, teken, nu, begin, get model() { return model; } };
  }

  // GLB met een deel per materiaal; y omhoog, in meters.
  function glb(m) {
    const verf = [[.72, .39, .27], [.86, .79, .66], [.80, .74, .64], [.70, .71, .71], [.86, .78, .60], [.70, .52, .33], [.7, .85, .9], [.74, .41, .28], [.80, .77, .70], [.42, .46, .50], [.62, .66, .69], [.78, .40, .24], [.36, .40, .46], [.62, .53, .40], [.96, .95, .91]], namen = ['Metselwerk', 'Natuursteen', 'Muur', 'Beton', 'Vulling', 'Hout', 'Glas', 'Baksteen', 'Mortel', 'Staal', 'Lood of zink', 'Dakpan', 'Lei', 'Grond', 'Porselein'];
    const per = new Map(); for (let i = 0; i < m.mat.length; i++) { const k = Math.round(m.mat[i]); if (!per.has(k)) per.set(k, []); per.get(k).push(i); }
    const stuk = [], views = [], acc = [], prim = [], mats = []; let at = 0;
    for (const [k, ids] of per) {
      const deel = [m.pos, m.nor].map(src => { const a = new Float32Array(ids.length * 3); ids.forEach((i, j) => { a[3 * j] = src[3 * i]; a[3 * j + 1] = src[3 * i + 2]; a[3 * j + 2] = -src[3 * i + 1]; }); return a; });
      const attr = deel.map((a, soort) => { views.push({ buffer: 0, byteOffset: at, byteLength: a.byteLength, target: 34962 }); at += a.byteLength; stuk.push(a); const o = { bufferView: views.length - 1, componentType: 5126, count: ids.length, type: 'VEC3' }; if (!soort) { o.min = [1e9, 1e9, 1e9]; o.max = [-1e9, -1e9, -1e9]; a.forEach((v, i) => { o.min[i % 3] = min(o.min[i % 3], v); o.max[i % 3] = max(o.max[i % 3], v); }); } acc.push(o); return acc.length - 1; });
      prim.push({ attributes: { POSITION: attr[0], NORMAL: attr[1] }, material: mats.length }); mats.push({ name: namen[k], pbrMetallicRoughness: { baseColorFactor: [...verf[k].map(v => v ** 2.2), 1], metallicFactor: 0, roughnessFactor: .9 } });
    }
    const tekst = JSON.stringify({ asset: { version: '2.0', generator: 'OpenAEC Academy' }, scene: 0, scenes: [{ nodes: [0] }], nodes: [{ mesh: 0, name: m.naam }], meshes: [{ name: m.naam, primitives: prim }], materials: mats, accessors: acc, bufferViews: views, buffers: [{ byteLength: at }] });
    let j = new TextEncoder().encode(tekst); const vul = (4 - j.length % 4) % 4; if (vul) { const g = new Uint8Array(j.length + vul).fill(32); g.set(j); j = g; }
    const uit = new Uint8Array(28 + j.length + at), d = new DataView(uit.buffer); [0x46546C67, 2, uit.length, j.length, 0x4E4F534A].forEach((v, i) => d.setUint32(i * 4, v, true)); uit.set(j, 20); d.setUint32(20 + j.length, at, true); d.setUint32(24 + j.length, 0x004E4942, true);
    let p = 28 + j.length; for (const a of stuk) { uit.set(new Uint8Array(a.buffer), p); p += a.byteLength; } return uit;
  }

  // Venster. opties: {boek, file, titel, en, scan: Promise<url>, naam, stap(d), link: [tekst, adres]}
  let doos, kijk;
  function open(o) {
    const id = o.file.replace(/\.\w+$/, ''), t = (nl, en) => o.en ? en : nl;
    if (!doos) {
      doos = document.createElement('dialog'); doos.id = 'g3';
      doos.innerHTML = `<header><button type="button" data-a="terug" aria-label="${t('Vorig model', 'Previous model')}">‹</button><button type="button" data-a="verder" aria-label="${t('Volgend model', 'Next model')}">›</button><h2></h2><a class="g3-link"></a><button type="button" data-a="dicht" aria-label="${t('Sluiten', 'Close')}">×</button></header>
<div class="g3-werk"><figure><img alt=""><figcaption></figcaption></figure><div class="g3-beeld"><canvas tabindex="0"></canvas><p class="g3-uitleg">${t('Slepen draait, scrollen zoomt, rechts slepen verschuift', 'Drag to turn, scroll to zoom, right-drag to move')}</p></div></div>
<div class="g3-balk"><label>${t('Doorsnede', 'Section')} <input type="range" min="0" max="1" step=".005"></label><button type="button" data-a="as">${t('Andere richting', 'Other direction')}</button><button type="button" data-a="onder">${t('Van onderen', 'From below')}</button><button type="button" data-a="gravure" aria-pressed="false">${t('Gravure', 'Engraving')}</button><button type="button" data-a="begin">${t('Beginstand', 'Reset view')}</button><button type="button" data-a="glb">${t('Download 3D (GLB)', 'Download 3D (GLB)')}</button></div>`;
      document.body.append(doos);
      const c = doos.querySelector('canvas'); kijk = kijker(c);
      doos.addEventListener('keydown', e => e.stopPropagation());
      if (kijk) besturing(c);
      doos.querySelector('input').oninput = e => { kijk.st.snede = 1 - e.target.value; kijk.teken(); };
      doos.onclick = e => {
        const a = e.target.closest('[data-a]')?.dataset.a, s = kijk?.st; if (!a) return;
        if (a === 'dicht') return doos.close();
        if (a === 'terug' || a === 'verder') return doos.stap?.(a === 'verder' ? 1 : -1);
        if (!s) return;
        if (a === 'as') { s.as = { x: 'y', y: 'z', z: 'x' }[s.as]; if (s.snede > .999) { s.snede = .5; doos.querySelector('input').value = .5; } }
        if (a === 'onder') s.el = s.el < 0 ? Math.abs(kijk.model.zicht[1]) : -32;
        if (a === 'gravure') { s.gravure = !s.gravure; e.target.setAttribute('aria-pressed', s.gravure); }
        if (a === 'begin') { kijk.begin(); doos.querySelector('input').value = 1 - s.snede; }
        if (a === 'glb') { const l = document.createElement('a'); l.href = URL.createObjectURL(new Blob([glb(kijk.model)], { type: 'model/gltf-binary' })); l.download = doos.dataset.naam + '.glb'; l.click(); setTimeout(() => URL.revokeObjectURL(l.href), 5e3); }
        kijk.teken(); if (a === 'onder') onder();
      };
      new ResizeObserver(() => kijk?.teken()).observe(c);
    }
    const onder = () => { const b = doos.querySelector('[data-a=onder]'); b.textContent = kijk.st.el < 0 ? t('Van boven', 'From above') : t('Van onderen', 'From below'); };
    doos.onpointerup = onder;
    doos.querySelector('h2').textContent = o.titel; const naar = doos.querySelector('.g3-link'); naar.hidden = !o.link; if (o.link) [naar.textContent, naar.href] = o.link; doos.querySelector('figcaption').textContent = t('De tekening in het boek', 'The drawing in the book');
    const img = doos.querySelector('img'); img.removeAttribute('src'); img.alt = o.titel; doos.dataset.file = o.file; o.scan?.then(u => { if (doos.dataset.file === o.file) img.src = u; }).catch(() => {});
    if (!doos.open) doos.showModal();
    if (!kijk) { doos.querySelector('.g3-uitleg').textContent = t('Deze browser kan geen 3D tonen.', 'This browser cannot show 3D.'); return; }
    kijk.laad(boek3d.bouw(o.boek, id)); doos.querySelector('input').value = 1 - kijk.st.snede; onder(); doos.querySelector('canvas').focus();
    doos.dataset.naam = o.naam; doos.stap = o.stap;
  }
  function besturing(c) {
    const s = kijk.st, punten = new Map(); let knijp = 0;
    c.oncontextmenu = e => e.preventDefault();
    const zoom = f => { s.dist = max(.15, min(3, s.dist * f)); kijk.teken(); };
    c.onpointerdown = e => { c.setPointerCapture(e.pointerId); punten.set(e.pointerId, [e.clientX, e.clientY]); };
    c.onpointermove = e => {
      const p = punten.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; punten.set(e.pointerId, [e.clientX, e.clientY]);
      const h = c.clientHeight, sch = 2 * s.dist / h;
      if (punten.size === 2) { const [a, b] = [...punten.values()], d = hypot(a[0] - b[0], a[1] - b[1]); if (knijp) zoom(knijp / d); knijp = d; s.schuif[0] += dx * sch / 2; s.schuif[1] -= dy * sch / 2; }
      else if (e.shiftKey || e.buttons & 6) { s.schuif[0] += dx * sch; s.schuif[1] -= dy * sch; }
      else { s.az += dx * .4; s.el = max(-89, min(89, s.el + dy * .4)); }
      kijk.teken();
    };
    c.onpointerup = c.onpointercancel = e => { punten.delete(e.pointerId); knijp = 0; };
    c.addEventListener('wheel', e => { e.preventDefault(); zoom(Math.exp(max(-60, min(60, e.deltaY)) * .003)); }, { passive: false });
    c.onkeydown = e => { const k = { ArrowLeft: [-6, 0], ArrowRight: [6, 0], ArrowUp: [0, 6], ArrowDown: [0, -6] }[e.key]; if (k) { s.az += k[0]; s.el = max(-89, min(89, s.el + k[1])); } else if (e.key === '+' || e.key === '=') zoom(.88); else if (e.key === '-') zoom(1.14); else return; e.preventDefault(); kijk.teken(); };
  }
  window.boek3dViewer = { open, kijker, glb };
})();
