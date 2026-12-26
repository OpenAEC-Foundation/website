// 3D-viewer van de Dordtse gevel. Elke steen en elk houtdeel is een eigen onderdeel: aanklikken, laag voor laag
// opbouwen en uit elkaar trekken. Eigen kleine WebGL2-viewer, zonder bibliotheek.
// Het model (gevel.bin) is gzip: lengte, JSON, plaatsen (x, y, z, draaiing), punten in 0,1 mm, driehoeken.
// x langs de gevel, y de diepte in (straat is negatief), z omhoog; alles in mm.
(() => {
  'use strict';
  const app = document.getElementById('gevel'); if (!app) return;
  const en = app.dataset.lang === 'en', t = (a, b) => en ? b : a, $ = s => app.querySelector(s);
  const canvas = $('canvas'), info = $('.gv-info'), meld = $('.gv-meld');
  const { sin, cos, tan, PI, min, max, hypot, abs } = Math, klem = (v, a, b) => max(a, min(b, v));
  const rustig = matchMedia('(prefers-reduced-motion: reduce)');
  const getal = n => n.toLocaleString(en ? 'en-GB' : 'nl-NL');
  const MATNAAM = en
    ? ['Yellow Dordrecht brick', 'Red brick', 'Natural stone', 'Painted wood', 'Red painted wood', 'Glass', 'Wrought iron', 'Putty', 'Lime mortar', 'Dark brick, purple-brown', 'Galvanised steel']
    : ['Gele Dordtse baksteen', 'Rode baksteen', 'Natuursteen', 'Geschilderd hout', 'Rood geschilderd hout', 'Glas', 'Smeedijzer', 'Stopverf', 'Kalkmortel', 'Donkere baksteen, paarsbruin', 'Verzinkt staal'];
  const VOEG = 8, DONKER = 9, FOV = 30 * PI / 180, BREED = 512;

  const PLAATS = `#version 300 es
precision highp float; precision highp sampler2D;
layout(location=0) in vec3 pos; layout(location=1) in vec3 nor; layout(location=2) in uint id;
uniform sampler2D stuk; uniform float uit, los, bouw;
vec4 haal(int k){ int i=int(id); return texelFetch(stuk, ivec2((i%${BREED})*4+k, i/${BREED}), 0); }
bool plaats(out vec3 p, out vec3 n, out vec4 b, out vec4 d){
  vec4 a=haal(0); b=haal(1); d=haal(2);
  float c=cos(a.w), s=sin(a.w); vec3 q=pos*.1;
  p=vec3(c*q.x-s*q.z, q.y, s*q.x+c*q.z)+a.xyz+b.xyz*uit+haal(3).xyz*los; n=vec3(c*nor.x-s*nor.z, nor.y, s*nor.x+c*nor.z);
  if(d.x==${VOEG}.) return uit<.002&&los<.002;
  // Een steen die net geplaatst wordt, zakt op zijn plek.
  float nieuw=clamp((bouw-d.z)/260.,0.,1.); p.z+=(1.-nieuw)*(1.-nieuw)*420.; p.y-=(1.-nieuw)*(1.-nieuw)*200.;
  return bouw>d.z;
}`;
  const VLAK_V = PLAATS + `
uniform mat4 kijk, zon; out vec3 vP, vN, vZ, vL; flat out vec4 vB, vD; flat out float vI;
void main(){ vec3 p, n; bool ja=plaats(p, n, vB, vD); vP=p; vN=n; vL=pos*.1; vI=float(id); vec4 z=zon*vec4(p+n*6.,1.); vZ=z.xyz*.5+.5; gl_Position=ja?kijk*vec4(p,1.):vec4(2.,2.,2.,1.); }`;
  const LICHT = `
uniform highp sampler2DShadow schaduw;
float zonlicht(vec3 z){ if(any(lessThan(z,vec3(0.)))||any(greaterThan(z,vec3(1.)))) return 1.; float s=0., e=1./float(textureSize(schaduw,0).x);
  for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++) s+=texture(schaduw, vec3(z.xy+vec2(i,j)*e*1.1, z.z-.0006)); return s/9.; }`;
  const VLAK_F = `#version 300 es
precision highp float;
in vec3 vP, vN, vZ, vL; flat in vec4 vB, vD; flat in float vI; out vec4 kleur;
uniform vec3 oog, zonDir; uniform float bouw, gekozen, soort; uniform bool prik;` + LICHT + `
float h3(vec3 p){ p=fract(p*.3183+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float ruis(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
  return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
vec3 lin(vec3 c){ return pow(c,vec3(2.2)); }
void main(){
  int m=int(vD.x+.5); if(m==${VOEG} && vP.z>bouw) discard;
  if(prik){ int i=int(vI)+1; kleur=vec4(float(i&255),float((i>>8)&255),float((i>>16)&255),255.)/255.; return; }
  vec3 N=normalize(vN), V=normalize(oog-vP); if(dot(N,V)<0.&&!gl_FrontFacing) N=-N;
  float s=vB.w, s2=fract(s*7.31+.17); int t=int(vD.w+.5); vec3 k;
  float ver=length(fwidth(vL)), oud=smoothstep(2950.,3150.,vP.z); vec3 q=vL+vI*3.7; bool steen=m<3||m==${VOEG}||m==${DONKER};
  float vlek=steen?ruis(q*vec3(.035,.05,.06))-.5:0., korrel=steen?ruis(q*.35)-.5:0., roet=steen?ruis(vP*vec3(.0021,.004,.0045)+7.):0.;
  if(m==0){ k=s<.42?mix(vec3(.665,.58,.44),vec3(.735,.645,.49),s2):s<.70?mix(vec3(.62,.53,.40),vec3(.68,.585,.445),s2):s<.86?mix(vec3(.635,.52,.41),vec3(.69,.57,.45),s2):s<.96?mix(vec3(.53,.44,.335),vec3(.59,.495,.38),s2):mix(vec3(.42,.345,.265),vec3(.48,.395,.305),s2);
    k=mix(k,vec3(.65,.515,.405),clamp(vlek*1.3,0.,.35)); k=mix(k,mix(k*.83,vec3(.40,.36,.30),.24+.34*smoothstep(.35,.75,roet)*(.4+.6*s2)),oud); }
  else if(m==1) k=t==3?mix(vec3(.27,.175,.145),vec3(.42,.235,.18),s):t==4?mix(vec3(.68,.36,.25),vec3(.75,.43,.31),s):mix(mix(vec3(.52,.35,.28),vec3(.68,.49,.395),s),vec3(.40,.31,.255),.55*step(.86,s2));
  else if(m==2) k=t==1?mix(vec3(.33,.305,.265),vec3(.44,.405,.345),s):t==2?mix(vec3(.55,.54,.51),vec3(.64,.625,.585),s):t==6?vec3(.75,.69,.565):mix(vec3(.71,.64,.50),vec3(.80,.70,.51),s);
  else if(m==3) k=t==5?vec3(.90,.855,.73):vec3(.75,.69,.565); else if(m==4) k=vec3(.42,.095,.065);
  else if(m==5) k=vec3(.10,.13,.15); else if(m==6) k=vec3(.12,.12,.13); else if(m==7) k=vec3(.90,.855,.73); else if(m==${DONKER}) k=mix(mix(vec3(.455,.38,.33),vec3(.59,.50,.43),s),vec3(.29,.255,.235),.10+.58*smoothstep(.42,.72,roet)); else if(m==10) k=vec3(.58,.59,.59); else k=mix(vec3(.72,.675,.595),vec3(.62,.575,.49),oud);
  if(m==2&&t!=6) k=mix(k,vec3(.36,.345,.29),.70*smoothstep(.25,.8,N.z)); else if(m==1&&t==3) k=mix(k,vec3(.24,.225,.19),.55*smoothstep(.2,.8,N.z));
  k=lin(k);
  if(steen&&t!=6){ float fijn=clamp(1.2-ver*.35,0.,1.); k*=1.+(korrel*fijn*.22+vlek*clamp(1.2-ver*.09,0.,1.)*.42)*(m==2?.5:1.);
    float grof=clamp(1.3-ver*.16,0.,1.);
    if((m==0||m==1||m==${DONKER})&&grof>0.){ float w=ruis(q*vec3(.016,.03,.03)), pl=ruis(vec3(q.x*.036+w*3.,q.y*.05,q.z*.085+w*4.)), pf=ruis(vec3(q.x*.11+w*5.,q.y*.14,q.z*.21+w*7.)), hg=(pl*.75+pf*.38+korrel*.07)*grof*(m==0?.85:.22), naad=smoothstep(.36,.12,pl*.7+pf*.3)*grof*(m==0?.50:.14);
      k*=1.-naad; vec3 px=dFdx(vP)*.1, py=dFdy(vP)*.1, r1=cross(py,N), r2=cross(N,px); float dt=dot(px,r1); vec3 gr=sign(dt)*(dFdx(hg)*r1+dFdy(hg)*r2); N=normalize(abs(dt)*N-gr*.8); } }
  float zn=max(dot(N,zonDir),0.), sch=zn>0.?zonlicht(vZ):0.;
  vec3 hemel=mix(vec3(.30,.27,.24),vec3(.50,.55,.62),N.z*.5+.5), licht=hemel*(.72+.28*max(dot(N,V),0.))+vec3(1.32,1.20,1.02)*zn*sch;
  vec3 c=k*licht;
  if(m==5){ vec3 R=reflect(-V,N); float f=.05+.6*pow(1.-max(dot(N,V),0.),4.); c=mix(c,mix(vec3(.30,.32,.33),vec3(.62,.72,.82),smoothstep(-.1,.7,R.z)),f+.10); }
  else if(m==3||m==4){ vec3 H=normalize(V+zonDir); c+=vec3(.16)*pow(max(dot(N,H),0.),50.)*sch; }
  if(gekozen>=0.){ vec3 a=lin(vec3(.95,.50,.05)); if(vI==gekozen) c=a*(.55+.6*dot(licht,vec3(.33))); else if(vD.y==soort) c=mix(c,a*(.35+.55*dot(licht,vec3(.33))),.55); else c=mix(c,vec3(dot(c,vec3(.3,.6,.1))),.45)*.82; }
  kleur=vec4(pow(c/(1.+c*.12),vec3(1./2.2)),1.);
}`;
  const DIEP_V = PLAATS + `
uniform mat4 zon; out float vz; flat out float vm; void main(){ vec3 p, n; vec4 b, d; bool ja=plaats(p, n, b, d); vz=p.z; vm=d.x; gl_Position=ja?zon*vec4(p,1.):vec4(2.,2.,2.,1.); }`;
  const DIEP_F = `#version 300 es
precision highp float; in float vz; flat in float vm; uniform float bouw; void main(){ if(vm==${VOEG}. && vz>bouw) discard; }`;
  const GROND_V = `#version 300 es
uniform mat4 kijk, zon; out vec3 vP, vZ; void main(){ vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; vP=vec3(1793.+q.x*9000.,q.y*9000.,-2.); vec4 z=zon*vec4(vP,1.); vZ=z.xyz*.5+.5; gl_Position=kijk*vec4(vP,1.); }`;
  const GROND_F = `#version 300 es
precision highp float; in vec3 vP, vZ; out vec4 kleur;` + LICHT + `
void main(){ float r=length((vP.xy-vec2(1793.,0.))/vec2(8600.,7600.)), a=1.-smoothstep(.25,1.,r); float s=zonlicht(vZ); vec3 c=mix(vec3(.50,.51,.53),vec3(.80,.79,.76),s); a*=mix(.75,.55,s); kleur=vec4(c*a,a); }`;

  const gl = canvas.getContext('webgl2', { antialias: true, alpha: true, powerPreference: 'high-performance' });
  const stop = tekst => { meld.textContent = tekst; meld.hidden = false; app.classList.add('gv-fout'); };
  if (!gl) return stop(t('Deze browser kan het 3D-model niet tonen.', 'This browser cannot show the 3D model.'));

  function prog(v, f) {
    const p = gl.createProgram();
    for (const [s, b] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const h = gl.createShader(s); gl.shaderSource(h, b); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
    const u = {}; for (let i = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i--;) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); }
    return { p, u };
  }

  // ---------- inlezen ----------
  async function haal() {
    const r = await fetch(app.dataset.model); if (!r.ok) throw Error(r.status);
    const b = await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), n = new DataView(b).getUint32(0, true);
    const m = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))); let at = 4 + n;
    const punten = m.vorm.reduce((s, v) => s + v[1], 0), hoeken = m.vorm.reduce((s, v) => s + v[3], 0);
    m.plaats = new Float32Array(b, at, m.inst.length * 4); at += m.plaats.byteLength;
    m.punt = new Int16Array(b, at, punten * 3); at += m.punt.byteLength; at += -at & 3;
    m.hoek = new Uint16Array(b, at, hoeken * 3); return m;
  }
  // Per vorm de driehoeken los, met normalen die over ronde vlakken vloeien en op scherpe randen breken.
  function losseVorm(m, [p0, np, t0, nt]) {
    const P = m.punt.subarray(p0 * 3, (p0 + np) * 3), T = m.hoek.subarray(t0 * 3, (t0 + nt) * 3), vn = new Float32Array(nt * 3), bij = Array.from({ length: np }, () => []);
    for (let i = 0; i < nt; i++) {
      const [a, b, c] = [T[3 * i] * 3, T[3 * i + 1] * 3, T[3 * i + 2] * 3], ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], wx = P[c] - P[a], wy = P[c + 1] - P[a + 1], wz = P[c + 2] - P[a + 2];
      vn[3 * i] = uy * wz - uz * wy; vn[3 * i + 1] = uz * wx - ux * wz; vn[3 * i + 2] = ux * wy - uy * wx; for (let k = 0; k < 3; k++) bij[T[3 * i + k]].push(i);
    }
    const pos = new Int16Array(nt * 9), nor = new Int8Array(nt * 9), len = i => hypot(vn[3 * i], vn[3 * i + 1], vn[3 * i + 2]) || 1;
    for (let i = 0; i < nt; i++) for (let k = 0; k < 3; k++) {
      const p = T[3 * i + k], li = len(i); let x = 0, y = 0, z = 0;
      for (const j of bij[p]) if ((vn[3 * i] * vn[3 * j] + vn[3 * i + 1] * vn[3 * j + 1] + vn[3 * i + 2] * vn[3 * j + 2]) > .82 * li * len(j)) { x += vn[3 * j]; y += vn[3 * j + 1]; z += vn[3 * j + 2]; }
      const l = hypot(x, y, z) || 1, o = 9 * i + 3 * k; for (let q = 0; q < 3; q++) pos[o + q] = P[3 * p + q]; nor[o] = x / l * 127; nor[o + 1] = y / l * 127; nor[o + 2] = z / l * 127;
    }
    return { pos, nor };
  }

  // Steen voor steen: elk onderdeel schuift weg van dit punt, naar verhouding van zijn afstand (x, y, z).
  const SPREID = [[1793, .75], [100, 5], [0, .75]];
  let M, vao, aantal = 0, diepTex, diepFbo, prikFbo, prikMaat = '', P1, P2, P3, deel = [];
  const leegVao = gl.createVertexArray();
  function bouwOp(m) {
    M = m; const n = m.inst.length, vormen = m.vorm.map(v => losseVorm(m, v)); aantal = m.inst.reduce((s, i) => s + m.vorm[i[0]][3] * 3, 0);
    const buf = new ArrayBuffer(aantal * 16), i16 = new Int16Array(buf), i8 = new Int8Array(buf), u32 = new Uint32Array(buf);
    let o = 0;
    m.inst.forEach(([v], id) => { const { pos, nor } = vormen[v]; for (let i = 0; i < pos.length; i += 3, o++) { i16[o * 8] = pos[i]; i16[o * 8 + 1] = pos[i + 1]; i16[o * 8 + 2] = pos[i + 2]; i8[o * 16 + 8] = nor[i]; i8[o * 16 + 9] = nor[i + 1]; i8[o * 16 + 10] = nor[i + 2]; u32[o * 4 + 3] = id; } });
    // Midden en onderkant van elk onderdeel op zijn plek.
    const maat = m.vorm.map(([p0, np]) => { const lo = [9e9, 9e9, 9e9], hi = [-9e9, -9e9, -9e9]; for (let i = 0; i < np * 3; i++) { const q = m.punt[p0 * 3 + i] / 10; lo[i % 3] = min(lo[i % 3], q); hi[i % 3] = max(hi[i % 3], q); } return [lo, hi]; });
    deel = m.inst.map(([v, s, z], i) => {
      const [x, y, h, r] = m.plaats.subarray(4 * i, 4 * i + 4), [lo, hi] = maat[v], c = cos(r), d = sin(r), X = [], Z = [];
      for (const a of [lo[0], hi[0]]) for (const b of [lo[2], hi[2]]) { X.push(c * a - d * b + x); Z.push(d * a + c * b + h); }
      return { s, z, mat: m.soort[s][3], c: [(min(...X) + max(...X)) / 2, y + (lo[1] + hi[1]) / 2, (min(...Z) + max(...Z)) / 2], onder: min(...Z) };
    });
    // Houtdelen gaan uit elkaar rond het midden van hun eigen kozijn.
    const groep = new Map(); for (const d of deel) if (d.mat >= 3 && d.mat < VOEG) { const g = groep.get(d.z) || groep.set(d.z, [[9e9, 9e9, 9e9], [-9e9, -9e9, -9e9]]).get(d.z); d.c.forEach((v, i) => { g[0][i] = min(g[0][i], v); g[1][i] = max(g[1][i], v); }); }
    const rij = Math.ceil(n / BREED), tex = new Float32Array(BREED * 4 * rij * 4);
    deel.forEach((d, i) => {
      let mid = d.c, bij = [0, 0, 0];
      if (groep.has(d.z)) { const g = groep.get(d.z); mid = g[0].map((v, k) => (v + g[1][k]) / 2); bij = d.c.map((v, k) => (v - mid[k]) * [.35, 5, .22][k]); }
      const laag = d.mat === 2 ? -3300 : d.mat === 1 || d.mat === DONKER ? -1700 : d.mat === 6 || d.mat === 10 ? -2300 : d.mat >= 3 ? 1900 : / \((achter|achterwerk)\)$/.test(m.zone[d.z][0]) ? 4200 : 0;
      const a = (Math.imul(i + 1, 2654435761) >>> 0) / 4294967296;
      tex.set([...m.plaats.subarray(4 * i, 4 * i + 4), (mid[0] - 1793) * .5 + bij[0], laag + bij[1], mid[2] * .22 + bij[2], a, d.mat, d.s, d.onder, m.soort[d.s][7] || 0, ...d.c.map((v, k) => (v - SPREID[k][0]) * SPREID[k][1]), 0], i * 16);
    });
    const b = gl.createBuffer(); vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, buf, gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.SHORT, false, 16, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.BYTE, true, 16, 8); gl.enableVertexAttribArray(2); gl.vertexAttribIPointer(2, 1, gl.UNSIGNED_INT, 16, 12);
    const T = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, T); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, BREED * 4, rij, 0, gl.RGBA, gl.FLOAT, tex);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    P1 = prog(VLAK_V, VLAK_F); P2 = prog(DIEP_V, DIEP_F); P3 = prog(GROND_V, GROND_F);
    const S = min(4096, gl.getParameter(gl.MAX_TEXTURE_SIZE), matchMedia('(pointer: coarse)').matches ? 2048 : 4096);
    diepTex = gl.createTexture(); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, diepTex); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, S, S);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    diepFbo = gl.createFramebuffer(); diepFbo.S = S; gl.bindFramebuffer(gl.FRAMEBUFFER, diepFbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, diepTex, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }

  // ---------- camera ----------
  // [midden x, y, z, zichtbare hoogte, zichtbare breedte, draaiing, hoogtehoek]
  const ZICHT = { gevel: [1793, 0, 5200, 12100, 5600, -30, 3], top: [1793, 0, 8300, 4000, 3300, 24, -10], boog: [980, 0, 5650, 1900, 1900, -32, -12], kopje: [1793, 0, 5080, 900, 900, 28, -6], raam: [980, 60, 4760, 1950, 1500, 26, 4], deur: [1793, 0, 1560, 3500, 2300, -24, 2] };
  const st = { x: 1793, y: 0, z: 5200, h: 12100, b: 5600, az: -30, el: 3, uit: 0, los: 0, bouw: 99999 };
  let gekozen = -1, vies = true, wacht = 0, speelt = false;
  const afst = () => { const a = canvas.clientWidth / max(1, canvas.clientHeight), f = 2 * tan(FOV / 2); return max(st.h / f, st.b / f / a) * (1 + .5 * st.uit + .8 * st.los) + 300; };
  const kruis = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], inw = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], norm = a => { const l = hypot(...a); return a.map(v => v / l); };
  const zicht = (oog, voor, op0) => { const r = norm(kruis(voor, op0)), o = kruis(r, voor); return { r, o, m: [r[0], o[0], -voor[0], 0, r[1], o[1], -voor[1], 0, r[2], o[2], -voor[2], 0, -inw(r, oog), -inw(o, oog), inw(voor, oog), 1] }; };
  const maal = (a, b) => { const u = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let k = 0; k < 4; k++) u[j * 4 + i] += a[k * 4 + i] * b[j * 4 + k]; return u; };
  function camera() {
    const a = st.az * PI / 180, e = st.el * PI / 180, D = afst(), voor = [-sin(a) * cos(e), cos(a) * cos(e), -sin(e)], mid = [st.x + (st.x - SPREID[0][0]) * SPREID[0][1] * st.los, st.y + 500 * st.uit, st.z * (1 + .22 * st.uit + SPREID[2][1] * st.los)], oog = mid.map((v, i) => v - voor[i] * D);
    if (oog[2] < 120) oog[2] = 120; const v2 = norm(mid.map((v, i) => v - oog[i])), z = zicht(oog, v2, [0, 0, 1]), n = max(20, D * .02), f = D + 26000, k = 1 / tan(FOV / 2), as = canvas.width / canvas.height;
    return { oog, D, ...z, kijk: maal([k / as, 0, 0, 0, 0, k, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0], z.m) };
  }
  const ZON = norm([-.62, -.66, .60]);
  function zonMat() {
    const u = st.uit, l = st.los, lo = [-200 - 950 * u - 1500 * l, -300 - 3400 * u - 2000 * l, -50], hi = [3786 + 950 * u + 1500 * l, 400 + 4500 * u + 1500 * l, 10150 + 2300 * u + 7700 * l], c = lo.map((v, i) => (v + hi[i]) / 2), z = zicht(c.map((v, i) => v + ZON[i] * 20000), ZON.map(v => -v), [0, 0, 1]);
    let bx = 0, by = 0; for (let i = 0; i < 8; i++) { const p = [i & 1 ? hi[0] : lo[0], i & 2 ? hi[1] : lo[1], i & 4 ? hi[2] : lo[2]].map((v, k) => v - c[k]); bx = max(bx, abs(inw(z.r, p))); by = max(by, abs(inw(z.o, p))); }
    return maal([1 / bx, 0, 0, 0, 0, 1 / by, 0, 0, 0, 0, -2 / 40000, 0, 0, 0, -1, 1], z.m);
  }

  // ---------- tekenen ----------
  let zonNu;
  function gemeen(P) { gl.useProgram(P.p); gl.uniform1i(P.u.stuk, 0); gl.uniform1f(P.u.uit, st.uit); gl.uniform1f(P.u.los, st.los); gl.uniform1f(P.u.bouw, st.bouw); gl.uniformMatrix4fv(P.u.zon, false, zonNu); if (P.u.schaduw) gl.uniform1i(P.u.schaduw, 1); }
  function gevelVlak(cam, prik) {
    gemeen(P1); gl.uniformMatrix4fv(P1.u.kijk, false, cam.kijk); gl.uniform3fv(P1.u.oog, cam.oog); gl.uniform3fv(P1.u.zonDir, ZON); gl.uniform1i(P1.u.prik, prik ? 1 : 0); gl.uniform1f(P1.u.gekozen, gekozen); gl.uniform1f(P1.u.soort, gekozen < 0 ? -1 : deel[gekozen].s);
    gl.bindVertexArray(vao); gl.drawArrays(gl.TRIANGLES, 0, aantal);
  }
  function teken() {
    wacht = 0; if (!M) return;
    const d = min(2, devicePixelRatio || 1), b = max(1, Math.round(canvas.clientWidth * d)), h = max(1, Math.round(canvas.clientHeight * d)); if (canvas.width !== b || canvas.height !== h) { canvas.width = b; canvas.height = h; }
    gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE);
    if (vies) {
      vies = false; zonNu = zonMat(); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, null); gl.bindFramebuffer(gl.FRAMEBUFFER, diepFbo); gl.viewport(0, 0, diepFbo.S, diepFbo.S); gl.clear(gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 2); gemeen(P2); gl.bindVertexArray(vao); gl.drawArrays(gl.TRIANGLES, 0, aantal); gl.disable(gl.POLYGON_OFFSET_FILL); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.bindTexture(gl.TEXTURE_2D, diepTex);
    }
    const cam = camera(); gl.viewport(0, 0, b, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gevelVlak(cam, false);
    gl.useProgram(P3.p); gl.uniformMatrix4fv(P3.u.kijk, false, cam.kijk); gl.uniformMatrix4fv(P3.u.zon, false, zonNu); gl.uniform1i(P3.u.schaduw, 1); gl.disable(gl.CULL_FACE); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.bindVertexArray(leegVao); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.disable(gl.BLEND);
  }
  const vraag = () => { if (!wacht) wacht = requestAnimationFrame(teken); };

  function prik(x, y) {
    const w = canvas.width, h = canvas.height, px = Math.floor(x * w / canvas.clientWidth), py = h - 1 - Math.floor(y * h / canvas.clientHeight), nu = w + 'x' + h;
    if (nu !== prikMaat) {
      prikMaat = nu; if (prikFbo) { gl.deleteFramebuffer(prikFbo); gl.deleteRenderbuffer(prikFbo.k); gl.deleteRenderbuffer(prikFbo.d); }
      prikFbo = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, prikFbo); prikFbo.k = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, prikFbo.k); gl.renderbufferStorage(gl.RENDERBUFFER, gl.RGBA8, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, prikFbo.k);
      prikFbo.d = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, prikFbo.d); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, prikFbo.d);
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, prikFbo); gl.viewport(0, 0, w, h); gl.enable(gl.SCISSOR_TEST); gl.scissor(px, py, 1, 1); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE); gevelVlak(camera(), true);
    const uit = new Uint8Array(4); gl.readPixels(px, py, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, uit); gl.disable(gl.SCISSOR_TEST); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    const i = uit[0] + 256 * uit[1] + 65536 * uit[2] - 1; return i >= 0 && deel[i].mat !== VOEG ? i : -1;
  }

  // ---------- uitleg bij een steen ----------
  function kies(i) {
    gekozen = i; const vak = $('.gv-gekozen'), leeg = $('.gv-leeg'); vak.hidden = i < 0; leeg.hidden = i >= 0; app.classList.toggle('gv-kies', i >= 0); vraag(); if (i < 0) return;
    const d = deel[i], [merk, nl, eng, mat, maat, n, vol] = M.soort[d.s], laag = M.inst[i][3], steen = mat < 3, eigen = merk !== nl;
    $('.gv-naam').textContent = en ? eng : nl;
    const mm = v => v.toLocaleString(en ? 'en-GB' : 'nl-NL', { maximumFractionDigits: 1 }), lang = steen ? maat : [...maat].sort((a, b) => b - a);
    const rij = [eigen && [t('Merk', 'Mark'), merk], [t('Materiaal', 'Material'), MATNAAM[mat]], [t('Afmeting', 'Size'), lang.map(mm).join(' × ') + ' mm'], [t('Plek', 'Position'), M.zone[d.z][en ? 1 : 0]], laag && [t('Steenlaag', 'Course'), t(`${laag} van ${M.lagen}`, `${laag} of ${M.lagen}`)], [t('Inhoud', 'Volume'), (vol < .01 ? '< ' + mm(.01) : vol.toLocaleString(en ? 'en-GB' : 'nl-NL', { maximumFractionDigits: 2 })) + ' dm³']].filter(Boolean);
    $('.gv-feiten').replaceChildren(...rij.map(([a, b]) => { const v = document.createElement('div'), dt = document.createElement('dt'), dd = document.createElement('dd'); dt.textContent = a; dd.textContent = b; v.append(dt, dd); return v; }));
    $('.gv-aantal').textContent = n === 1 ? t('Deze vorm komt één keer voor.', 'This shape is used once.') : t(`Deze vorm komt ${getal(n)} keer voor. Ze zijn allemaal oranje gekleurd.`, `This shape is used ${getal(n)} times. All of them are coloured orange.`);
  }

  // ---------- bediening ----------
  // Camera (kijk) en uit elkaar schuiven (open) bewegen los van elkaar.
  const anim = { kijk: 0, open: 0 };
  function naar(doel, ms = 800) {
    const baan = 'uit' in doel ? 'open' : 'kijk'; cancelAnimationFrame(anim[baan]); const van = {}, nu = performance.now(); for (const k in doel) van[k] = st[k]; if (rustig.matches) ms = 0;
    const stap = tijd => { const f = ms ? klem((tijd - nu) / ms, 0, 1) : 1, s = f * f * (3 - 2 * f); for (const k in doel) st[k] = van[k] + (doel[k] - van[k]) * s; if (baan === 'open') { vies = true; schuif(); } vraag(); if (f < 1) anim[baan] = requestAnimationFrame(stap); }; stap(nu);
  }
  const zetZicht = n => { const z = ZICHT[n]; naar({ x: z[0], y: z[1], z: z[2], h: z[3], b: z[4], az: z[5], el: z[6] }); app.querySelectorAll('[data-zicht]').forEach(b => b.setAttribute('aria-pressed', b.dataset.zicht === n)); };
  const vrij = () => { cancelAnimationFrame(anim.kijk); app.querySelectorAll('[data-zicht]').forEach(b => b.setAttribute('aria-pressed', 'false')); };
  const zoom = f => { vrij(); const r = klem(st.h * f, 260, 17000) / st.h; st.h *= r; st.b *= r; vraag(); };
  const TOP = 10300, rBouw = $('#gv-bouw'), rUit = $('#gv-uit'), speel = $('[data-a=speel]');
  let hoogtes = [], wijze = 'uit';
  // Uit elkaar in lagen (uit) of steen voor steen (los); nog een keer klikken sluit de gevel weer.
  const zetUiteen = w => { const open = wijze === w && st[w] > .5; wijze = w; naar({ uit: 0, los: 0, [w]: open ? 0 : 1 }, 1400); };
  function schuif() {
    const af = st.bouw >= TOP; rBouw.value = af ? 1000 : st.bouw / TOP * 1000; rUit.value = max(st.uit, st.los) * 100; const uiteen = max(st.uit, st.los) > .002; app.querySelectorAll('[data-uiteen]').forEach(b => b.setAttribute('aria-pressed', uiteen && b.dataset.uiteen === wijze)); rUit.setAttribute('aria-valuetext', uiteen ? Math.round(max(st.uit, st.los) * 100) + '%' : t('dicht', 'closed'));
    let n = M.stenen; if (!af) { let a = 0, b = hoogtes.length; while (a < b) { const m = (a + b) >> 1; hoogtes[m] < st.bouw ? a = m + 1 : b = m; } n = a; }
    const s = t(`${getal(n)} van ${getal(M.stenen)} stenen`, `${getal(n)} of ${getal(M.stenen)} stones`); $('.gv-tel').textContent = s; rBouw.setAttribute('aria-valuetext', s);
    speel.textContent = speelt ? t('Pauze', 'Pause') : t('Bouw op', 'Build up');
  }
  const zetBouw = v => { st.bouw = v >= TOP ? 99999 : v; vies = true; schuif(); vraag(); };
  function speelAf() {
    speelt = !speelt; if (!speelt) return schuif(); if (st.bouw >= TOP) zetBouw(1); let oud = performance.now(), v = st.bouw;
    const stap = nu => { if (!speelt) return; v += (nu - oud) * TOP / 16000; oud = nu; if (v >= TOP) speelt = false; zetBouw(v); if (speelt) requestAnimationFrame(stap); }; requestAnimationFrame(stap);
  }
  function bediening() {
    const punten = new Map(); let knijp = 0, weg = 0, actief = false;
    const schuifMee = (dx, dy) => { const c = camera(), s = afst() * 2 * tan(FOV / 2) / canvas.clientHeight; ['x', 'y', 'z'].forEach((k, i) => { st[k] -= (c.r[i] * dx - c.o[i] * dy) * s; }); st.x = klem(st.x, -800, 4400); st.y = klem(st.y, -1500, 1500); st.z = klem(st.z, 0, 10600); };
    canvas.oncontextmenu = e => e.preventDefault();
    canvas.onpointerdown = e => { canvas.setPointerCapture(e.pointerId); punten.set(e.pointerId, [e.clientX, e.clientY]); if (punten.size === 1) weg = 0; else weg = 99; actief = true; };
    canvas.onpointermove = e => {
      const p = punten.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; punten.set(e.pointerId, [e.clientX, e.clientY]); weg += abs(dx) + abs(dy); if (weg < 5) return; vrij();
      if (punten.size === 2) { const [a, b] = [...punten.values()], d = hypot(a[0] - b[0], a[1] - b[1]); if (knijp) zoom(knijp / d); knijp = d; schuifMee(dx / 2, dy / 2); }
      else if (e.shiftKey || e.buttons & 6) schuifMee(dx, dy); else { st.az -= dx * .35; st.el = klem(st.el + dy * .3, -45, 85); }
      vraag();
    };
    const los = e => { const er = punten.delete(e.pointerId); knijp = 0; if (er && !punten.size && e.type === 'pointerup' && weg < 5 && e.button === 0) { const r = canvas.getBoundingClientRect(), i = prik(e.clientX - r.left, e.clientY - r.top); kies(i === gekozen ? -1 : i); } };
    canvas.onpointerup = canvas.onpointercancel = los;
    // Pas zoomen met het wiel als de bezoeker het model gebruikt; anders scrolt de pagina gewoon door.
    canvas.onpointerleave = () => { if (!punten.size) actief = false; };
    canvas.addEventListener('wheel', e => { if (!actief && !e.ctrlKey && !document.fullscreenElement) return; e.preventDefault(); zoom(Math.exp(klem(e.deltaY, -80, 80) * .0022)); }, { passive: false });
    canvas.onkeydown = e => { const k = { ArrowLeft: [5, 0], ArrowRight: [-5, 0], ArrowUp: [0, 5], ArrowDown: [0, -5] }[e.key]; if (k) { vrij(); st.az += k[0]; st.el = klem(st.el + k[1], -45, 85); vraag(); } else if (e.key === '+' || e.key === '=') zoom(.87); else if (e.key === '-') zoom(1.15); else if (e.key === 'Escape' && gekozen >= 0) kies(-1); else return; e.preventDefault(); };
    rBouw.oninput = () => { speelt = false; zetBouw(rBouw.value / 1000 * TOP); };
    rUit.oninput = () => { cancelAnimationFrame(anim.open); st.uit = st.los = 0; st[wijze] = rUit.value / 100; vies = true; schuif(); vraag(); };
    app.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return; if (b.dataset.zicht) return zetZicht(b.dataset.zicht); if (b.dataset.uiteen) return zetUiteen(b.dataset.uiteen);
      const a = b.dataset.a; if (a === 'in') zoom(.8); else if (a === 'uit') zoom(1.25); else if (a === 'speel') speelAf(); else if (a === 'weg') kies(-1);
      else if (a === 'vol') document.fullscreenElement ? document.exitFullscreen() : app.requestFullscreen();
      else if (a === 'begin') { speelt = false; kies(-1); zetBouw(TOP); zetZicht('gevel'); naar({ uit: 0, los: 0 }); }
    });
    if (!app.requestFullscreen) $('[data-a=vol]').hidden = true;
    new ResizeObserver(vraag).observe(canvas);
  }
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); stop(t('Het 3D-model is gestopt. Laad de pagina opnieuw.', 'The 3D model has stopped. Reload the page.')); });

  haal().then(m => {
    bouwOp(m); hoogtes = deel.filter(d => d.mat < 3).map(d => d.onder).sort((a, b) => a - b); bediening(); schuif(); app.classList.add('gv-klaar'); meld.hidden = true;
    app.querySelectorAll('button, input').forEach(b => { b.disabled = false; }); teken();
  }).catch(e => { console.error(e); stop(t('Het 3D-model kon niet laden. Laad de pagina opnieuw.', 'The 3D model could not load. Reload the page.')); });
})();
