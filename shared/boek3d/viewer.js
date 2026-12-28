// Toont een model uit een boek in 3D (vormen: kern.js en het bestand per boek): draaien, zoomen, doorsnijden,
// uit elkaar schuiven, onderdelen kiezen en verbergen, feedback geven en downloaden als IFCX. Eigen kleine WebGL2-viewer, zonder bibliotheek.
(function () {
  'use strict';
  const { sin, cos, PI, min, max, hypot } = Math;
  const VLAK = `#version 300 es
layout(location=0) in vec3 pos; layout(location=1) in vec3 nor; layout(location=2) in vec2 tex; layout(location=3) in float mat; layout(location=4) in vec4 deel;
uniform mat4 kijk, zon; uniform vec3 los; uniform vec2 kies; out vec3 n, p; out vec4 s; out vec2 t; flat out int m; flat out float aan, stuk;
void main(){ n=nor; stuk=abs(deel.w); p=pos+deel.xyz*los; t=tex; m=int(mat+.5); aan=kies.x>.5&&abs(deel.w-kies.x)<.5?1.:kies.y>.5&&abs(deel.w-kies.y)<.5?.4:0.; s=zon*vec4(p,1.); gl_Position=deel.w<0.?vec4(2.,2.,2.,1.):kijk*vec4(p,1.); }`;
  // Schaduw: het model gezien vanaf de zon.
  const DIEP = `#version 300 es
layout(location=0) in vec3 pos; layout(location=4) in vec4 deel; uniform mat4 zon; uniform vec3 los; out vec3 p; void main(){ p=pos+deel.xyz*los; gl_Position=deel.w<0.?vec4(2.,2.,2.,1.):zon*vec4(p,1.); }`;
  const ZWART = `#version 300 es
precision highp float; in vec3 p; uniform vec4 snij; void main(){ if(dot(p,snij.xyz)>snij.w) discard; }`;
  const KLEUR = `#version 300 es
precision highp float; precision highp sampler2DShadow; in vec3 n, p; in vec4 s; in vec2 t; flat in int m; flat in float aan, stuk; out vec4 uit;
uniform vec4 snij; uniform vec3 oog; uniform float gravure, fijn, korrel; uniform sampler2DShadow schaduw;
float lijn(float x, float dik){ float w=fwidth(x), d=abs(fract(x-.5)-.5); return (1.-smoothstep(dik, dik+w*1.2, d))*clamp(1.4-w*2.2,0.,1.); }
float ruis(vec2 v){ return fract(sin(dot(v,vec2(12.9898,78.233)))*43758.5453); }
float wolk(vec2 v){ vec2 i=floor(v), f=fract(v); f=f*f*(3.-2.*f); return mix(mix(ruis(i),ruis(i+vec2(1,0)),f.x),mix(ruis(i+vec2(0,1)),ruis(i+vec2(1,1)),f.x),f.y); }
// Ruis die vervaagt als de korrel kleiner wordt dan een beeldpunt.
float vlok(vec2 v){ vec2 w=fwidth(v); return (wolk(v)-.5)*clamp(1.5-1.5*max(w.x,w.y),0.,1.); }
float zonlicht(){ vec3 q=s.xyz*.5+.5; if(q.x<0.||q.y<0.||q.x>1.||q.y>1.) return 1.; float e=1./2048., u=0.; for(int i=0;i<9;i++) u+=texture(schaduw,vec3(q.xy+vec2(i%3-1,i/3-1)*e*1.3,q.z)); return u/9.; }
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
  else if(m==15){ basis=vec3(.80,.64,.45); maat=vec2(9.,9.); dik=0.; }
  else if(m==16){ basis=vec3(.86,.79,.66); maat=vec2(9.,9.); dik=0.; }
  else if(m==17){ basis=vec3(.87,.72,.45); maat=vec2(9.,9.); dik=0.; }
  else if(m==18){ basis=vec3(.27,.24,.25); maat=vec2(9.,9.); dik=0.; }
  else if(m>32){ basis=m==33?vec3(.92,.89,.82):m==34?vec3(.16,.15,.16):m==35?vec3(.67,.30,.20):m==36?vec3(.87,.70,.40):m==37?vec3(.40,.25,.18):m==38?vec3(.53,.66,.75):vec3(.34,.47,.37); maat=vec2(9.,9.); dik=0.; }
  else if(m>30){ basis=m==31?vec3(.47,.31,.20):vec3(.88,.75,.54); maat=vec2(9.,9.); dik=0.; }
  else if(m>24){ basis=m==25?vec3(.93,.91,.87):m==26?vec3(.19,.19,.21):m==27?vec3(.60,.29,.23):m==28?vec3(.27,.41,.34):m==29?vec3(.86,.70,.44):vec3(.63,.65,.67); maat=vec2(9.,9.); dik=0.; }
  else if(m>22){ basis=m==23?vec3(.80,.62,.28):vec3(.52,.38,.24); maat=vec2(9.,9.); dik=0.; }
  else if(m>18){ basis=m==19?vec3(.70,.24,.21):m==20?vec3(.38,.60,.45):m==21?vec3(.27,.43,.66):vec3(.93,.74,.36); maat=vec2(9.,9.); dik=0.; }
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
  float zon1=max(0.,dot(N,L)); if(zon1>0.) zon1*=mix(1.,zonlicht(),smoothstep(0.,.12,zon1));
  float licht=.46+.38*zon1+.34*max(0.,dot(N,V))+.06*N.z;
  if(gravure>.5){
    // Arcering van de gravure: hoe donkerder het vlak, hoe zwaarder de lijn.
    float s=clamp(1.02-licht,0.,.6), g=m==0||m==2?lijn(t.y/.065,.05+s*.55):lijn((p.x+p.y*.6+p.z)*fijn*2.,.02+s*.4);
    uit=vec4(mix(vec3(.975,.96,.92),vec3(.13,.12,.11),max(max(g*.9,voeg*.35),om)),1.); uit.rgb=mix(uit.rgb,vec3(.15,.45,.92),aan*.5); return;
  }
  bool los1=m==7||m==17||m==18; float v=los1?t.x-.5:dik>0.?ruis(vec2(rij,floor(x)))-.5:0., ver=los1?1.2:clamp(1.-fwidth(t.y/maat.y)*1.5,0.,1.);
  if(m==5||m==31||m==32){
    // Langshout: lange vlammen in de nerf; elk stuk heeft een eigen tint.
    float tint=ruis(vec2(floor(t.y/100.),3.)), y=mod(t.y,100.)/korrel, x1=t.x/korrel;
    v=(tint-.5)*2.4+vlok(vec2(x1*.025,y*.9)+tint*40.)*2.2+vlok(vec2(x1*.05,y*3.1)+tint*90.)*2.4+vlok(vec2(x1*.3,y*9.)+tint*20.)*1.4; ver=1.;
  } else if(m==15){
    float d=length(t/korrel+vec2(7.3,4.1)+wolk(t/korrel*.3)*.8); v=(lijn(d*.7,.12)-.4)*-1.5; ver=1.;
  } else if(m==3||m==4||m==13||m==8||m==16){ v=vlok(t/korrel*1.3+p.xy/korrel)*1.6+vlok((t+p.xy)/korrel*4.)*1.2; ver=1.; }
  else if(m>32){ v=(ruis(vec2(stuk,2.))-.5)*1.3+vlok(vec2(p.x+p.y*.6,p.z+p.y*.8)/korrel*3.+stuk*7.3)*.8; ver=1.; }
  else if(m>24){ v=(ruis(vec2(stuk,2.))-.5)*1.4+vlok(vec2(p.x+p.y*.6,p.z+p.y*.8)/korrel*.2+stuk*7.3)*1.6; ver=1.; }
  vec3 k=basis*(1.+v*(m==0||los1?.24:m==13?.16:.07)*ver); k=mix(k,m==0?vec3(.86,.80,.71):basis*.72,voeg*.85);
  if(m>24&&m<31){
    // Aders van gepolijst marmer; elke plaat heeft zijn eigen tekening.
    vec2 q=vec2(p.x+p.y*.6,p.z+p.y*.8)/korrel*.09+stuk*vec2(3.7,5.1), w=fwidth(q); float a=wolk(q)+.5*wolk(q*2.3+7.)+.25*wolk(q*5.1+3.), ader=(1.-smoothstep(.0,.075,abs(a-.875)))*clamp(1.3-3.*max(w.x,w.y),0.,1.);
    k=mix(k,m==25?vec3(.70,.69,.68):m==26?vec3(.62,.61,.58):m==27?vec3(.84,.66,.58):m==28?vec3(.62,.74,.65):m==29?vec3(.66,.46,.26):vec3(.86,.87,.87),ader*(m==25||m==29?.42:.34));
  }
  if(m==9||m==10||m==14||m==6||m>18&&m<31){ vec3 H=normalize(L+V); k+=(m==23?vec3(.42,.36,.22):m==24?vec3(.30,.24,.17):vec3(m==9?.28:.22))*pow(max(0.,dot(N,H)),m==9||m==23||m==24?26.:40.)/max(licht,.5); }
  k=mix(k,vec3(.10,.42,.95),aan*.72);
  uit=vec4(min(vec3(1.),k*licht)*(1.-.6*om),1.);
}`;
  const LIJN = `#version 300 es
layout(location=0) in vec3 pos; layout(location=4) in vec4 deel; uniform mat4 kijk; uniform vec3 los; uniform float voor; out vec3 p; void main(){ p=pos+deel.xyz*los; gl_Position=kijk*vec4(p,1.); gl_Position.z+=voor; if(deel.w<0.) gl_Position=vec4(2.,2.,2.,1.); }`;
  const INKT = `#version 300 es
precision highp float; in vec3 p; uniform vec4 snij; uniform float sterk; out vec4 uit; void main(){ if(dot(p,snij.xyz)>snij.w) discard; uit=vec4(vec3(.13,.11,.10)*sterk,sterk); }`;

  function kijker(canvas) {
    const gl = canvas.getContext('webgl2', { antialias: true, alpha: true, preserveDrawingBuffer: true });
    if (!gl) return null;
    const prog = (a, b) => { const p = gl.createProgram(); for (const [s, t] of [[gl.VERTEX_SHADER, a], [gl.FRAGMENT_SHADER, b]]) { const h = gl.createShader(s); gl.shaderSource(h, t); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); } gl.linkProgram(p); const u = {}; for (const n of ['kijk', 'snij', 'oog', 'gravure', 'fijn', 'sterk', 'zon', 'los', 'kies', 'korrel', 'schaduw', 'voor']) u[n] = gl.getUniformLocation(p, n); return { p, u }; };
    const vlak = prog(VLAK, KLEUR), lijn = prog(LIJN, INKT), diep = prog(DIEP, ZWART), VAK = 2048;
    const kaart = gl.createTexture(), beeld = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, kaart); gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, VAK, VAK, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    gl.bindFramebuffer(gl.FRAMEBUFFER, beeld); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, kaart, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    const st = { az: 0, el: 20, dist: 1, schuif: [0, 0], gravure: false, snede: 1, as: 'x', los: 0, kies: 0, zweef: 0, weg: new Set() };
    let model, vaoV, vaoL, bufs = [], wacht = 0, dicht = 0;
    const buf = (loc, data, n) => { const b = gl.createBuffer(); bufs.push(b); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, n, gl.FLOAT, false, 0, 0); return b; };
    // Uit elkaar: waar elk onderdeel heen schuift. Metselwerk gaat eerst per laag omhoog en dan steen voor steen
    // opzij, zonder de mortel; de stenen houden hun maat en het beeld zoomt alleen uit voor zover dat moet.
    function schuiven(m) {
      const soort = new Uint8Array(m.midden.length); for (let i = 0; i < m.nr.length; i += 3) soort[m.nr[i]] = Math.round(m.mat[i]);
      let bak = 0; soort.forEach((k, i) => { if (i && k === 7) bak++; }); m.metsel = bak > 7 && bak > .6 * (soort.filter(k => k !== 8).length - 1); m.mortel = soort.map(k => k === 8);
      m.weg = m.midden.map((c, i) => i ? c.map((v, j) => (v - m.c[j]) * (m.metsel ? 1 : .6)) : [0, 0, 0]);
      if (m.metsel) {
        if (m.stap) { const n = Math.round((m.hi[2] - m.lo[2]) / m.stap[0]) - 1; m.weg = m.midden.map((c, i) => i ? [(c[0] - m.c[0]) * .42, (c[1] - m.c[1]) * .42, (Math.floor((c[2] - m.lo[2]) / m.stap[0]) - n / 2) * m.stap[0] * 1.5] : [0, 0, 0]); }
        else m.weg = m.weg.map(v => [v[0] * .45, 0, v[2] * .6]);
      }
      const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < m.pos.length; i++) { const k = m.nr[i / 3 | 0]; if (m.metsel && m.mortel[k]) continue; const v = m.pos[i] + m.weg[k][i % 3]; lo[i % 3] = min(lo[i % 3], v); hi[i % 3] = max(hi[i % 3], v); }
      m.lo2 = lo; m.hi2 = hi;
    }
    const glad = v => { v = min(1, max(0, v)); return v * v * (3 - 2 * v); };
    const uiteen = () => { if (!model.metsel) return [st.los, st.los, st.los]; const h = glad((st.los - .35) / .65); return [h, h, glad(st.los / .6)]; };
    const groei = () => { const { lo, hi, lo2, hi2, c } = model, L = uiteen(); return max(1, hypot(...c.map((m, i) => max(hi[i] + (hi2[i] - hi[i]) * L[i] - m, m - lo[i] - (lo2[i] - lo[i]) * L[i]))) / hypot(...c.map((m, i) => hi[i] - m)) * (1 + .04 * min(1, st.los * 3))); }, zonderMortel = () => model.metsel && st.los > .002;
    // Per punt: hoe ver het onderdeel wegschuift en zijn nummer (negatief: verborgen).
    let delen = [], mortelWeg = false; const deel = nr => { const a = new Float32Array(nr.length * 4); for (let i = 0; i < nr.length; i++) { const k = nr[i]; a.set(model.weg[k], 4 * i); a[4 * i + 3] = st.weg.has(k) || mortelWeg && model.mortel[k] ? -k : k; } return a; };
    function vulDelen() { [model.nr, model.lnr].forEach((nr, i) => { gl.bindBuffer(gl.ARRAY_BUFFER, delen[i]); gl.bufferData(gl.ARRAY_BUFFER, deel(nr), gl.STATIC_DRAW); }); }
    function verberg() { vulDelen(); teken(); }
    function laad(m) {
      bufs.forEach(b => gl.deleteBuffer(b)); bufs = []; model = m; dicht = lijnmaat(m);
      const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < m.pos.length; i++) { lo[i % 3] = min(lo[i % 3], m.pos[i]); hi[i % 3] = max(hi[i % 3], m.pos[i]); }
      m.lo = lo; m.hi = hi; m.c = lo.map((v, i) => (v + hi[i]) / 2); m.r = hypot(...hi.map((v, i) => v - lo[i])) / 2; if (hi[2] - lo[2] > 1.7 * m.r) m.r *= 1.12; schuiven(m); mortelWeg = false;
      st.weg.clear(); st.kies = st.zweef = 0; st.los = 0;
      vaoV = gl.createVertexArray(); gl.bindVertexArray(vaoV); buf(0, m.pos, 3); buf(1, m.nor, 3); buf(2, m.tex, 2); buf(3, m.mat, 1); const v = buf(4, deel(m.nr), 4);
      vaoL = gl.createVertexArray(); gl.bindVertexArray(vaoL); buf(0, m.lines, 3); delen = [v, buf(4, deel(m.lnr), 4)];
      begin();
    }
    function begin() { Object.assign(st, { az: model.zicht[0], el: model.zicht[1], dist: 1, schuif: [0, 0], as: model.snij, snede: 1 - model.diep, los: 0, kies: 0 }); if (st.weg.size) { st.weg.clear(); verberg(); } teken(); }
    // Randlijnen zijn altijd een beeldpunt dik. Bij een plaat vol huizen lopen ze van een afstand in elkaar en wordt alles zwart;
    // dan tekenen we ze lichter. `lijnmaat` is de lijnlengte per oppervlak, `dekking` de grootte van een beeldpunt in het model.
    function lijnmaat({ pos: P, lines: L }) {
      let vlak = 0, lang = 0;
      for (let i = 0; i < P.length; i += 9) { const a = P[i + 3] - P[i], b = P[i + 4] - P[i + 1], c = P[i + 5] - P[i + 2], d = P[i + 6] - P[i], e = P[i + 7] - P[i + 1], f = P[i + 8] - P[i + 2]; vlak += hypot(b * f - c * e, c * d - a * f, a * e - b * d) / 2; }
      for (let i = 0; i < L.length; i += 6) lang += hypot(L[i + 3] - L[i], L[i + 4] - L[i + 1], L[i + 5] - L[i + 2]);
      return lang / (vlak || 1);
    }
    const dekking = () => 2 * .98 * model.r * st.dist * groei() * max(1, 1.12 * canvas.height / canvas.width) / canvas.height;
    function matrix(b, h) {
      const a = st.az * PI / 180, e = st.el * PI / 180;
      const voor = [-sin(-a) * cos(e), cos(-a) * cos(e), -sin(e)], rechts = [cos(-a), sin(-a), 0], op = [rechts[1] * voor[2] - rechts[2] * voor[1], rechts[2] * voor[0] - rechts[0] * voor[2], rechts[0] * voor[1] - rechts[1] * voor[0]];
      // Passend maken op de omtrek van het model in dit aanzicht, niet op de omhullende bol.
      // `vrij` is de hoogte in beeldpunten van de werkbalk onderin: het model komt daarboven.
      const q0 = min(.4, (st.vrij || 0) / (canvas.clientHeight || 1)), f = 3.6, G = groei(), D = model.r * f * .98 * st.dist * G * max(1 / (1 - q0), 1.12 * h / b), oog = model.c.map((v, i) => v - voor[i] * D - rechts[i] * st.schuif[0] * model.r - op[i] * st.schuif[1] * model.r);
      const n = max(D * .01, D - model.r * 2.5 * G), v = D + model.r * 2.5 * G, sx = f * h / b, dot = q => q[0] * oog[0] + q[1] * oog[1] + q[2] * oog[2], A = (v + n) / (v - n), B = -2 * v * n / (v - n);
      const m = [sx * rechts[0], f * op[0], A * voor[0], voor[0], sx * rechts[1], f * op[1], A * voor[1], voor[1], sx * rechts[2], f * op[2], A * voor[2], voor[2], -sx * dot(rechts), -f * dot(op), -A * dot(voor) + B, -dot(voor)];
      for (let i = 0; i < 16; i += 4) m[i + 1] += q0 * m[i + 3];
      return { m, oog, voor, rechts, op, sx, f, B, q0 };
    }
    // Het model recht vanaf de zon gezien, met de schaduw als dieptekaart.
    function zonnen() { const l = hypot(.45, .6, .85), z = [.45 / l, .6 / l, -.85 / l], k = hypot(z[0], z[1]), x = [z[1] / k, -z[0] / k, 0], y = [x[1] * z[2] - x[2] * z[1], x[2] * z[0] - x[0] * z[2], x[0] * z[1] - x[1] * z[0]], R = 1 / (model.r * groei() * 1.02), c = model.c, d = q => -(q[0] * c[0] + q[1] * c[1] + q[2] * c[2]) * R; return [x[0] * R, y[0] * R, z[0] * R, 0, x[1] * R, y[1] * R, z[1] * R, 0, x[2] * R, y[2] * R, z[2] * R, 0, d(x), d(y), d(z), 1]; }
    function vlakVan() { const i = 'xyz'.indexOf(st.as), a = model.zicht[0] * PI / 180, naar = [-sin(a), -cos(a), 1], k = naar[i] >= 0 ? 1 : -1, s = [0, 0, 0]; s[i] = k; const L = uiteen()[i], a1 = (model.lo[i] + (model.lo2[i] - model.lo[i]) * L) * k, a2 = (model.hi[i] + (model.hi2[i] - model.hi[i]) * L) * k, lo = min(a1, a2), hi = max(a1, a2); let w = lo + (hi - lo) * st.snede; if (i === 2 && model.stap && !st.los) w = model.lo[2] + Math.round((w - model.lo[2]) / model.stap[0]) * model.stap[0] - (model.stap[0] - model.stap[1]); return [...s, st.snede >= .999 ? 1e6 : w + 1e-4]; }
    function nu() {
      wacht = 0; if (!model) return; if (mortelWeg !== zonderMortel()) { mortelWeg = !mortelWeg; vulDelen(); }
      const d = min(2, window.devicePixelRatio || 1), b = max(1, Math.round(canvas.clientWidth * d)), h = max(1, Math.round(canvas.clientHeight * d));
      if (canvas.width !== b || canvas.height !== h) { canvas.width = b; canvas.height = h; }
      const { m, oog, B } = matrix(b, h), s = vlakVan(), zon = zonnen(), N = model.pos.length / 3; gl.enable(gl.DEPTH_TEST);
      if (!st.gravure) {
        gl.bindFramebuffer(gl.FRAMEBUFFER, beeld); gl.viewport(0, 0, VAK, VAK); gl.clear(gl.DEPTH_BUFFER_BIT); gl.disable(gl.BLEND); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(2.5, 6);
        gl.useProgram(diep.p); gl.uniformMatrix4fv(diep.u.zon, false, zon); gl.uniform4fv(diep.u.snij, s); gl.uniform3fv(diep.u.los, uiteen()); gl.bindVertexArray(vaoV); gl.drawArrays(gl.TRIANGLES, 0, N); gl.disable(gl.POLYGON_OFFSET_FILL); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      }
      gl.viewport(0, 0, b, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.useProgram(vlak.p); gl.uniformMatrix4fv(vlak.u.kijk, false, m); gl.uniform4fv(vlak.u.snij, s); gl.uniform3fv(vlak.u.oog, oog); gl.uniform1f(vlak.u.gravure, st.gravure ? 1 : 0); gl.uniform1f(vlak.u.fijn, 28 / model.r); gl.uniform1f(vlak.u.korrel, max(.0008, min(.022, model.r * .011))); gl.uniform3fv(vlak.u.los, uiteen()); gl.uniform2f(vlak.u.kies, st.kies, st.zweef); gl.uniformMatrix4fv(vlak.u.zon, false, zon); gl.bindTexture(gl.TEXTURE_2D, kaart); gl.bindVertexArray(vaoV);
      // Waar twee lichamen elkaar raken wint het snijvlak van het lichaam ervoor.
      gl.enable(gl.CULL_FACE); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 4); gl.cullFace(gl.BACK); gl.drawArrays(gl.TRIANGLES, 0, N);
      gl.disable(gl.POLYGON_OFFSET_FILL); if (s[3] < 1e5) { gl.cullFace(gl.FRONT); gl.drawArrays(gl.TRIANGLES, 0, N); } gl.disable(gl.CULL_FACE);
      // Randlijnen iets naar voren, naar verhouding van de afstand tot het oog: ongeveer anderhalf beeldpunt, ook van dichtbij.
      // Een vaste diepte werd bij inzoomen centimeters dik; dan schenen de lijnen van stenen achterin door de muur.
      gl.useProgram(lijn.p); gl.uniform1f(lijn.u.voor, B * .00085); gl.uniformMatrix4fv(lijn.u.kijk, false, m); gl.uniform4fv(lijn.u.snij, s); gl.uniform3fv(lijn.u.los, uiteen()); gl.uniform1f(lijn.u.sterk, (st.gravure ? .95 : .6) * max(.2, min(1, .2 / (dicht * dekking())))); gl.bindVertexArray(vaoL); gl.drawArrays(gl.LINES, 0, model.lines.length / 3);
    }
    function teken() { if (!wacht) wacht = requestAnimationFrame(nu); }
    // Welk onderdeel ligt onder dit punt van het beeld? Geeft [nummer, materiaal] of null.
    function wijs(px, py) {
      const b = canvas.clientWidth, h = canvas.clientHeight, { oog, voor, rechts, op, sx, f, q0 } = matrix(b, h), X = (2 * px / b - 1) / sx, Y = (1 - 2 * py / h - q0) / f, d = voor.map((v, i) => v + rechts[i] * X + op[i] * Y), s = vlakVan(), P = model.pos, L = uiteen(); let best = 1e9, uit = null;
      for (let i = 0; i < P.length; i += 9) {
        const nr = model.nr[i / 3]; if (st.weg.has(nr) || mortelWeg && model.mortel[nr]) continue; const w = model.weg[nr], o = [w[0] * L[0], w[1] * L[1], w[2] * L[2]];
        const ax = P[i] + o[0], ay = P[i + 1] + o[1], az = P[i + 2] + o[2], ex = P[i + 3] + o[0] - ax, ey = P[i + 4] + o[1] - ay, ez = P[i + 5] + o[2] - az, gx = P[i + 6] + o[0] - ax, gy = P[i + 7] + o[1] - ay, gz = P[i + 8] + o[2] - az;
        const hx = d[1] * gz - d[2] * gy, hy = d[2] * gx - d[0] * gz, hz = d[0] * gy - d[1] * gx, det = ex * hx + ey * hy + ez * hz; if (det > -1e-14 && det < 1e-14) continue;
        const tx = oog[0] - ax, ty = oog[1] - ay, tz = oog[2] - az, u = (tx * hx + ty * hy + tz * hz) / det; if (u < 0 || u > 1) continue;
        const qx = ty * ez - tz * ey, qy = tz * ex - tx * ez, qz = tx * ey - ty * ex, v = (d[0] * qx + d[1] * qy + d[2] * qz) / det; if (v < 0 || u + v > 1) continue;
        const t = (gx * qx + gy * qy + gz * qz) / det; if (t > 0 && t < best && s[0] * (oog[0] + d[0] * t) + s[1] * (oog[1] + d[1] * t) + s[2] * (oog[2] + d[2] * t) <= s[3]) { best = t; uit = [nr, Math.round(model.mat[i / 3])]; }
      }
      return uit;
    }
    // Buitenmaat van een onderdeel in mm: breedte, diepte en hoogte.
    function maat(nr) { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; model.nr.forEach((k, i) => { if (k === nr) for (let j = 0; j < 3; j++) { const v = model.pos[3 * i + j]; lo[j] = min(lo[j], v); hi[j] = max(hi[j], v); } }); return hi.map((v, j) => Math.round((v - lo[j]) * model.mm)); }
    return { st, laad, teken, nu, begin, wijs, verberg, maat, get model() { return model; } };
  }

  const NAMEN = ['Metselwerk', 'Natuursteen', 'Muur', 'Beton', 'Vulling', 'Hout', 'Glas', 'Baksteen', 'Mortel', 'Staal of ijzer', 'Lood of zink', 'Dakpan', 'Lei', 'Grond', 'Porselein', 'Hout', 'Natuursteen', 'Gele baksteen', 'Donkere baksteen', 'Rood glas', 'Groen glas', 'Blauw glas', 'Geel glas', 'Geel koper', 'Brons', 'Wit marmer', 'Zwart marmer', 'Rood marmer', 'Groen marmer', 'Geel marmer', 'Grijs marmer', 'Notenhout', 'Ahornhout', 'Witte tegel', 'Zwarte tegel', 'Rode tegel', 'Gele tegel', 'Bruine tegel', 'Blauwe tegel', 'Groene tegel'];
  // Profielnaam zoals in de bibliotheek, met de oude schrijfwijze van de boeken erbij: INP 120 (NP 12).
  const profiel = n => n && n.replace(/^([IU])NP (\d+)$/, (t, s, h) => t + ' (' + (s === 'U' ? 'U ' : '') + 'NP ' + h / 10 + ')');
  const NAMES = ['Brickwork', 'Natural stone', 'Wall', 'Concrete', 'Fill', 'Timber', 'Glass', 'Brick', 'Mortar', 'Steel or iron', 'Lead or zinc', 'Roof tile', 'Slate', 'Ground', 'Porcelain', 'Timber', 'Natural stone', 'Yellow brick', 'Dark brick', 'Red glass', 'Green glass', 'Blue glass', 'Yellow glass', 'Brass', 'Bronze', 'White marble', 'Black marble', 'Red marble', 'Green marble', 'Yellow marble', 'Grey marble', 'Walnut', 'Maple', 'White tile', 'Black tile', 'Red tile', 'Yellow tile', 'Brown tile', 'Blue tile', 'Green tile'];
  // Iconen van het venster: lijnen op een raster van 24, in de kleur van de knop.
  const ICOON = {
    terug: '<path d="M14.5 6l-6 6 6 6"/>', verder: '<path d="M9.5 6l6 6-6 6"/>', dicht: '<path d="M6.5 6.5l11 11m0-11l-11 11"/>',
    beide: '<rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M12 5v14"/>',
    laad: '<path d="M12 4v11m0 0l-4.2-4.2M12 15l4.2-4.2M5 19.5h14"/>', boek: '<path d="M12 6.5C10 5 7 4.6 3.5 4.8v13.4c3.5-.2 6.5.2 8.5 1.7 2-1.5 5-1.9 8.5-1.7V4.8C17 4.6 14 5 12 6.5zm0 0v13.2"/>',
    meld: '<path d="M4 6.5A2.5 2.5 0 0 1 6.5 4h11A2.5 2.5 0 0 1 20 6.5v7a2.5 2.5 0 0 1-2.5 2.5H11l-4.5 4v-4A2.5 2.5 0 0 1 4 13.5z"/>',
    snede: '<path d="M12 3.5l7.5 4.2v8.6L12 20.5l-7.5-4.2V7.7z"/><path d="M12 3.5v17" stroke-dasharray="2.2 2.2"/><path d="M12 7.5l7 4M12 12l7 4" opacity=".55"/>',
    los: '<rect x="8.75" y="8.75" width="6.5" height="6.5" rx="1"/><path d="M12 5.5V2.5m0 0l-1.8 1.8M12 2.5l1.8 1.8M12 18.5v3m0 0l-1.8-1.8M12 21.5l1.8-1.8M5.5 12h-3m0 0l1.8-1.8M2.5 12l1.8 1.8M18.5 12h3m0 0l-1.8-1.8M21.5 12l-1.8 1.8"/>',
    onder: '<path d="M3.5 8.5L12 4.5l8.5 4L12 12.5z"/><path d="M12 21v-5.5m0 0l-2.3 2.3M12 15.5l2.3 2.3"/>',
    gravure: '<circle cx="12" cy="12" r="8.5"/><path d="M6.2 14.2l8-8M7.3 18l10.7-10.7M11.3 19.2l7.9-7.9"/>',
    begin: '<path d="M5 12a7.3 7.3 0 1 0 2.3-5.3L4.5 9.3"/><path d="M4.5 4.7v4.6h4.6"/>',
    weg: '<path d="M4 4l16 16M9.9 5.8A9.3 9.3 0 0 1 12 5.6c4.6 0 7.7 3.5 9 6.4a13 13 0 0 1-2.8 3.9M6.3 7.7A13.2 13.2 0 0 0 3 12c1.3 2.9 4.4 6.4 9 6.4 1.5 0 2.9-.4 4.1-1"/>',
    alleen: '<circle cx="12" cy="12" r="3"/><path d="M4 8.5V6a2 2 0 0 1 2-2h2.5M15.5 4H18a2 2 0 0 1 2 2v2.5M20 15.5V18a2 2 0 0 1-2 2h-2.5M8.5 20H6a2 2 0 0 1-2-2v-2.5"/>',
    alles: '<path d="M3 12c1.3-2.9 4.4-6.4 9-6.4s7.7 3.5 9 6.4c-1.3 2.9-4.4 6.4-9 6.4S4.3 14.9 3 12z"/><circle cx="12" cy="12" r="2.7"/>',
  };
  // Op een Duitse pagina staat duits.js voor dit bestand: Engelse tekst → Duits. Voor de rest van de code is Duits een vorm van Engels.
  const du = s => window.boekDuits?.[s] || s, stof = (en, k) => en ? du(NAMES[k]) : NAMEN[k];
  const ic = n => `<svg class="g3-ic" viewBox="0 0 24 24" aria-hidden="true">${ICOON[n]}</svg>`;
  // Venster. opties: {boek, file, titel, en, scan: Promise<url>, naam, stap(d), link: [tekst, adres]}
  let doos, kijk; const glijder = { nr: 0 };
  const menu = (aan = doos.querySelector('.g3-menu').hidden) => { doos.querySelector('.g3-menu').hidden = !aan; doos.querySelector('[data-a=menu]').setAttribute('aria-expanded', aan); doos.querySelector('.g3-menu p').textContent = ''; };
  const mededeling = tekst => { const p = doos.querySelector('.g3-beeld .g3-uitleg'); p.textContent = tekst; p.classList.add('g3-vast'); };
  const uitleg = t => t('Klik op een onderdeel om het te kiezen. Slepen draait, scrollen zoomt, rechts slepen verschuift', 'Click a part to select it. Drag to turn, scroll to zoom, right-drag to move');
  function open(o) {
    const id = o.file.replace(/\.\w+$/, ''), t = (nl, en) => o.en ? du(en) : nl;
    if (!doos) {
      doos = document.createElement('dialog'); doos.id = 'g3';
      const kop = (a, nl, en, klas = '') => `<button type="button" class="g3-rond ${klas}" data-a="${a}" aria-label="${t(nl, en)}" data-tip="${t(nl, en)}">${ic(a)}</button>`;
      const gereed = (a, nl, en, kort) => `<button type="button" data-a="${a}" aria-pressed="false" aria-label="${t(nl, en)}"${kort ? '' : ` data-tip="${t(nl, en)}"`}>${ic(a)}${kort ? `<span>${t(nl, en)}</span>` : ''}</button>`;
      const bestand = (a, nl, en, soort) => `<button type="button" data-a="${a}"><span>${t(nl, en)}</span><small>${soort}</small></button>`;
      doos.innerHTML = `<header><div class="g3-stap">${kop('terug', 'Vorig model', 'Previous model')}${kop('verder', 'Volgend model', 'Next model')}</div>
<div class="g3-titel"><h2></h2><span class="g3-concept">${t('Concept, eerste versie', 'Draft, first version')}</span></div>
<span class="g3-zicht" role="group" aria-label="${t('Weergave', 'View')}"><button type="button" data-z="2d">2D</button><button type="button" data-z="beide" aria-label="${t('Naast elkaar', 'Side by side')}" data-tip="${t('Naast elkaar', 'Side by side')}">${ic('beide')}</button><button type="button" data-z="3d">3D</button></span>
<a class="g3-link">${ic('boek')}<span></span></a>
<div class="g3-laad"><button type="button" data-a="menu" aria-expanded="false" aria-controls="g3-menu" aria-label="Download">${ic('laad')}<span>Download</span></button><div class="g3-menu" id="g3-menu" hidden>${bestand('ifcx', '3D-model', '3D model', 'IFCX')}${bestand('cad', '2D-tekening', '2D drawing', 'IFCCAD')}${bestand('svg', '2D-tekening', '2D drawing', 'SVG')}<p role="status"></p></div></div>
<button type="button" class="g3-meld" data-a="meld" aria-expanded="false" aria-label="Feedback">${ic('meld')}<span>Feedback</span></button>${kop('dicht', 'Sluiten', 'Close', 'g3-sluit')}</header>
<div class="g3-werk"><section class="g3-2d" aria-label="2D"><div class="g3-kop"><button type="button" data-tab="plat">${t('2D-tekening', '2D drawing')}</button><button type="button" data-tab="boek">${t('Uit het boek', 'From the book')}</button><button type="button" data-tab="tekst" hidden>${t('Toelichting', 'Explanation')}</button></div><div class="g3-blad"></div><p class="g3-uitleg">${t('Slepen verschuift, scrollen zoomt, dubbelklikken past de tekening weer', 'Drag to move, scroll to zoom, double-click to fit')}</p></section>
<div class="g3-beeld"><canvas tabindex="0"></canvas><div class="g3-deel" role="status" hidden><span></span><small></small><div><button type="button" data-a="weg">${ic('weg')}${t('Verberg', 'Hide')}</button><button type="button" data-a="alleen">${ic('alleen')}${t('Alleen dit', 'Only this')}</button><button type="button" data-a="meld">${ic('meld')}Feedback</button></div></div><button type="button" class="g3-alles" data-a="alles" hidden>${ic('alles')}${t('Alles tonen', 'Show all')}</button><p class="g3-uitleg">${uitleg(t)}</p>
<div class="g3-balk"><div class="g3-schuif" data-voor="snede" hidden><span class="g3-as" role="group" aria-label="${t('Richting van de doorsnede', 'Direction of the section')}">${[['x', 'Breedte', 'Width'], ['y', 'Diepte', 'Depth'], ['z', 'Hoogte', 'Height']].map(([k, a, b]) => `<button type="button" data-as="${k}">${t(a, b)}</button>`).join('')}</span><input type="range" data-s="snede" min="0" max="1" step=".005" aria-label="${t('Doorsnede', 'Section')}"></div><div class="g3-schuif" data-voor="los" hidden><span>${t('Uit elkaar', 'Pull apart')}</span><input type="range" data-s="los" min="0" max="1" step=".01" value="0" aria-label="${t('Uit elkaar', 'Pull apart')}"></div>
<div class="g3-knoppen" role="toolbar" aria-label="3D">${gereed('snede', 'Doorsnede', 'Section', 1)}${gereed('los', 'Uit elkaar', 'Pull apart', 1)}<i></i>${gereed('onder', 'Van onderen', 'From below')}${gereed('gravure', 'Gravure', 'Engraving')}${kop('begin', 'Beginstand', 'Reset view')}</div></div></div>${formulier(t)}</div>`;
      document.body.append(doos);
      const c = doos.querySelector('canvas'); kijk = kijker(c); if (kijk) { waak(c); kijk.st.vrij = 66; }
      doos.addEventListener('keydown', e => { doos.classList.add('g3-toets'); e.stopPropagation(); });
      if (kijk) besturing(c); meldknoppen();
      for (const q of doos.querySelectorAll('[data-s]')) q.oninput = () => { glijder[q.dataset.s] = 0; kijk.st[q.dataset.s] = q.dataset.s === 'los' ? +q.value : 1 - q.value; q.style.setProperty('--vol', q.value * 100 + '%'); kijk.teken(); };
      // De uitleg verdwijnt zodra iemand het beeld gebruikt, en anders na acht seconden.
      const klaar = () => doos.classList.add('g3-bekend'); setTimeout(klaar, 8000); doos.querySelector('.g3-werk').addEventListener('pointerdown', klaar); doos.querySelector('.g3-werk').addEventListener('wheel', klaar, { passive: true });
      doos.onclick = e => {
        const knop = e.target.closest('button'), { a, z, tab, as } = knop?.dataset || {}, s = kijk?.st;
        if (a !== 'menu' && !e.target.closest('.g3-menu')) menu(false);
        if (z) return zicht(z); if (tab) return void blad(tab); if (as) { s.as = as; stand(); return kijk.teken(); } if (!a) return;
        if (a === 'dicht') return doos.close(); if (a === 'menu') return menu();
        if (a === 'meld') return meld(e.target.closest('header') ? undefined : true);
        if (a === 'terug' || a === 'verder') return doos.stap?.(a === 'verder' ? 1 : -1);
        if (!s) return;
        // Doorsnede en uit elkaar: aan zet de schuif erbij, uit brengt het model weer heel terug.
        if (a === 'snede' || a === 'los') { const aan = knop.getAttribute('aria-pressed') !== 'true'; rijtje(a, aan); return glij(a, a === 'los' ? (aan ? .45 : 0) : aan ? .5 : 1); }
        if (a === 'onder') s.el = s.el < 0 ? Math.abs(kijk.model.zicht[1]) : -32;
        if (a === 'gravure') { s.gravure = !s.gravure; knop.setAttribute('aria-pressed', s.gravure); }
        if (a === 'begin') { kijk.begin(); stand(); wijs(null); }
        if (a === 'weg' && s.kies) { s.weg.add(s.kies); wijs(null); kijk.verberg(); }
        if (a === 'alleen' && s.kies) { s.weg.clear(); kijk.model.midden.forEach((m, i) => { if (i !== s.kies) s.weg.add(i); }); kijk.verberg(); }
        if (a === 'alles') { s.weg.clear(); kijk.verberg(); }
        doos.querySelector('.g3-alles').hidden = !s.weg.size;
        if (a === 'ifcx') return void ifcx(knop);
        if (a === 'svg' || a === 'cad') return void plat2d(knop, a);
        kijk.teken(); if (a === 'onder') onder();
      };
      new ResizeObserver(() => kijk?.teken()).observe(c.parentElement);
    }
    const rijtje = (k, aan) => { doos.querySelector(`[data-voor=${k}]`).hidden = !aan; doos.querySelector(`.g3-knoppen [data-a=${k}]`).setAttribute('aria-pressed', aan); };
    const stand = () => {
      for (const q of doos.querySelectorAll('[data-s]')) { const k = q.dataset.s; q.value = k === 'los' ? kijk.st.los : 1 - kijk.st.snede; q.style.setProperty('--vol', q.value * 100 + '%'); if (!glijder[k]) rijtje(k, +q.value > 0); }
      for (const q of doos.querySelectorAll('[data-as]')) q.setAttribute('aria-pressed', q.dataset.as === kijk.st.as);
    };
    // Vloeiend naar een andere stand; `glijder` houdt bij welke beweging nog loopt.
    const glij = (k, naar) => {
      const van = kijk.st[k], t0 = performance.now(), duur = matchMedia('(prefers-reduced-motion:reduce)').matches ? 1 : 380, nr = glijder[k] = ++glijder.nr;
      const stap = nu => { if (glijder[k] !== nr) return; const f = min(1, max(0, (nu - t0) / duur)), g = 1 - (1 - f) ** 3; kijk.st[k] = van + (naar - van) * g; stand(); kijk.teken(); if (f < 1) requestAnimationFrame(stap); else glijder[k] = 0; };
      requestAnimationFrame(stap);
    };
    const wijs = w => { const d = doos.querySelector('.g3-deel'); kijk.st.kies = w?.[0] || 0; kijk.st.zweef = 0; d.hidden = !kijk.st.kies; doos.deel = ''; if (kijk.st.kies) { const maat = kijk.maat(w[0]); d.firstChild.textContent = doos.deel = profiel(kijk.model.heet?.[w[0]]) || stof(doos.dataset.en, w[1]); d.children[1].textContent = zeg('circa ', 'approx. ') + maat.join(' × ') + ' mm'; } meldDeel(); kijk.teken(); };
    doos.wijs = wijs; doos.dataset.en = o.en ? '1' : '';
    const onder = () => doos.querySelector('[data-a=onder]').setAttribute('aria-pressed', kijk.st.el < 0);
    doos.onpointerup = onder;
    glijder.snede = glijder.los = 0; menu(false); doos.querySelector('h2').textContent = o.titel; const naar = doos.querySelector('.g3-link'); naar.hidden = !o.link; if (o.link) { [naar.lastChild.textContent, naar.href] = o.link; naar.setAttribute('aria-label', o.link[0]); }
    doos.scan = o.scan || Promise.reject(Error('scan')); doos.scan.catch(() => {}); doos.dataset.naam = o.naam; doos.stap = o.stap; doos.querySelector('.g3-blad').dataset.toont = ''; doos.bron = [o.boek, id]; meldLeeg();
    doos.querySelector('[data-tab=tekst]').hidden = !UITLEG[o.boek]; if (doos.tab === 'tekst' && !UITLEG[o.boek]) doos.tab = 'plat';
    if (!doos.open) doos.showModal();
    if (!kijk) { mededeling(t('Deze browser kan geen 3D tonen.', 'This browser cannot show 3D.')); doos.querySelector('.g3-balk').hidden = doos.querySelector('.g3-laad').hidden = true; doos.tab = 'boek'; zicht('beide'); return; }
    kijk.laad(boek3d.bouw(o.boek, id)); if (o.stand) terug(o.stand); stand(); wijs(null); doos.querySelector('.g3-alles').hidden = true; { const nr = +o.deel, i = nr > 0 ? kijk.model.nr.indexOf(nr) : -1; if (i >= 0) wijs([nr, Math.round(kijk.model.mat[i])]); } doos.querySelector('.g3-knoppen [data-a=los]').hidden = kijk.model.midden.length < 3; onder(); doos.querySelector('canvas').focus();
    zicht(doos.dataset.zicht || 'beide');
  }
  // Feedback: een paneel naast het model, zodat je onder het schrijven kunt draaien en een ander onderdeel kunt kiezen.
  // De melding gaat naar Open Feedback Studio, net als shared/feedback.js, en wordt een openbaar issue. De link in de
  // melding opent het model in dezelfde stand met hetzelfde onderdeel gekozen.
  const MELDEN = 'https://open-feedback-studio.pages.dev/api/feedback', REPO = 'OpenAEC-Foundation/website', kladden = new Map();
  const SOORT = [['fout', 'bug', 'Klopt niet', 'Not correct'], ['mist', 'bug', 'Er mist iets', 'Something is missing'], ['idee', 'general', 'Idee of vraag', 'Idea or question']];
  const zeg = (nl, en) => doos.dataset.en ? du(en) : nl;
  const formulier = t => `<form class="g3-form" aria-label="Feedback" novalidate hidden><h3>${t('Wat klopt er niet?', 'What is not right?')}</h3>
<p>${t('Dit model is een eerste versie. Vergelijk het met de tekening uit het boek en vertel wat beter kan.', 'This model is a first version. Compare it with the drawing from the book and tell us what can be better.')}</p>
<p class="g3-over" role="status"></p><div class="g3-soort" role="group" aria-label="${t('Soort', 'Type')}">${SOORT.map(([k, , a, b], i) => `<button type="button" data-soort="${k}" aria-pressed="${!i}">${t(a, b)}</button>`).join('')}</div>
<label>${t('Je opmerking', 'Your comment')}<textarea maxlength="4000" rows="5" placeholder="${t('Bijvoorbeeld: het anker loopt door tot in de muur', 'For example: the anchor runs into the wall')}"></textarea></label>
<label>${t('E-mailadres (niet verplicht)', 'Email address (optional)')}<input type="email" autocomplete="email"></label><input class="g3-val" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<p class="g3-klein">${t('Je opmerking komt openbaar op GitHub te staan, je e-mailadres niet.', 'Your comment will be public on GitHub, your email address will not.')}</p><p class="g3-fout" role="alert"></p>
<div class="g3-stuur"><button type="submit">${t('Versturen', 'Send')}</button><button type="button" data-a="meld">${t('Sluiten', 'Close')}</button></div></form>`;
  const form = () => doos.querySelector('.g3-form');
  function meld(open = form().hidden) { const f = form(); f.hidden = !open; doos.querySelector('.g3-meld').setAttribute('aria-expanded', open); if (open) { meldDeel(); if (matchMedia('(pointer:fine)').matches) f.querySelector('textarea').focus({ preventScroll: true }); } }
  function meldDeel() { form().querySelector('.g3-over').textContent = !kijk || doos.dataset.zicht === '2d' ? '' : doos.deel ? zeg('Gekozen onderdeel: ', 'Selected part: ') + doos.deel : zeg('Klik op het onderdeel dat je bedoelt, of schrijf over het hele model.', 'Click the part you mean, or write about the whole model.'); }
  // Ander model: de tekst die je nog niet verstuurde blijft bij het model waar hij over ging.
  function meldLeeg() { const f = form(); f.querySelector('textarea').value = kladden.get(doos.dataset.naam) || ''; f.querySelector('.g3-fout').textContent = ''; f.classList.remove('g3-klaar'); }
  // De stand van het beeld in de link: draaien, afstand, verschuiven, doorsnede en uit elkaar.
  const nuStand = () => { const s = kijk.st; return [s.az, s.el, s.dist, ...s.schuif, s.snede, s.los].map(v => +v.toFixed(3)).join('_') + '_' + s.as; };
  function terug(tekst) { const d = tekst.split('_'), v = d.slice(0, 7).map(Number), s = kijk.st; if (d.length !== 8 || !v.every(Number.isFinite) || !/^[xyz]$/.test(d[7])) return; Object.assign(s, { az: v[0], el: max(-89, min(89, v[1])), dist: max(.15, min(3, v[2])), schuif: [v[3], v[4]], snede: max(0, min(1, v[5])), los: max(0, min(1, v[6])), as: d[7] }); }
  function plek() { const q = new URLSearchParams({ boek: doos.bron[0], model: doos.bron[1] }); if (kijk) { if (kijk.st.kies) q.set('deel', kijk.st.kies); q.set('stand', nuStand()); } return 'https://open-aec.com' + (!doos.dataset.en ? '' : window.boekDuits ? '/de' : '/en') + '/academy/bibliotheek/modellen/?' + q; }
  function meldknoppen() {
    const f = form(), vak = f.querySelector('textarea'), mail = f.querySelector('[type=email]'), fout = f.querySelector('.g3-fout'), stuur = f.querySelector('[type=submit]');
    vak.oninput = () => { kladden.set(doos.dataset.naam, vak.value); fout.textContent = ''; f.classList.remove('g3-klaar'); };
    f.querySelector('.g3-soort').onclick = e => { const k = e.target.closest('button'); if (k) for (const q of k.parentNode.children) q.setAttribute('aria-pressed', q === k); };
    doos.oncancel = e => { if (e.target !== doos) return; if (!doos.querySelector('.g3-menu').hidden) { e.preventDefault(); menu(false); doos.querySelector('[data-a=menu]').focus(); } else if (!f.hidden) { e.preventDefault(); meld(false); } };
    f.onsubmit = async e => {
      e.preventDefault(); if (f.website.value) return; const tekst = vak.value.trim(), naam = doos.dataset.naam;
      if (tekst.length < 10) { fout.textContent = zeg('Schrijf minstens 10 tekens.', 'Write at least 10 characters.'); return vak.focus(); }
      if (mail.value.trim() && !mail.checkValidity()) { fout.textContent = zeg('Dit e-mailadres klopt niet.', 'This email address is not valid.'); return mail.focus(); }
      const [, category, nl, en] = SOORT.find(s => s[0] === f.querySelector('.g3-soort [aria-pressed=true]').dataset.soort);
      const titel = ('3D-model ' + naam + ': ' + doos.querySelector('h2').textContent).slice(0, 120), deel = doos.deel ? doos.deel + ' (' + kijk.st.kies + ')' : zeg('hele model', 'whole model');
      const melding = { app: 'website', category, appVersion: 'website', message: titel + '\n\n' + tekst + '\n\n' + zeg('Soort: ', 'Type: ') + zeg(nl, en) + '\n' + zeg('Onderdeel: ', 'Part: ') + deel + '\n' + zeg('Bekijk in 3D: ', 'View in 3D: ') + plek() };
      if (mail.value.trim()) melding.email = mail.value.trim();
      stuur.disabled = true; fout.textContent = zeg('Bezig met versturen', 'Sending');
      try {
        const r = await fetch(MELDEN, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(melding) }), j = await r.json().catch(() => ({}));
        if (r.ok && j.success) {
          kladden.delete(naam); if (doos.dataset.naam === naam) vak.value = ''; f.classList.add('g3-klaar'); fout.textContent = zeg('Bedankt, je feedback is verstuurd.', 'Thank you, your feedback has been sent.');
          if (typeof j.githubIssueUrl === 'string' && j.githubIssueUrl.startsWith('https://github.com/' + REPO + '/')) { const l = document.createElement('a'); l.href = j.githubIssueUrl; l.target = '_blank'; l.rel = 'noopener'; l.textContent = zeg('Bekijk op GitHub', 'View on GitHub'); fout.append(' ', l); }
        } else fout.textContent = r.status === 429 ? zeg('Je hebt veel verstuurd in korte tijd. Probeer het over een uur opnieuw.', 'You have sent a lot in a short time. Try again in an hour.') : r.status === 409 ? zeg('Deze melding is al binnen.', 'We already have this report.') : r.status === 400 ? zeg('De melding is niet geaccepteerd. Controleer de tekst.', 'The report was not accepted. Check the text.') : zeg('Versturen is niet gelukt. Probeer het opnieuw.', 'Sending failed. Please try again.');
      } catch { fout.textContent = zeg('Versturen is niet gelukt. Controleer je verbinding en probeer het opnieuw.', 'Sending failed. Check your connection and try again.'); }
      stuur.disabled = false;
    };
  }
  const bewaar = (inhoud, type, eind, naam = doos.dataset.naam) => { const l = document.createElement('a'); l.href = URL.createObjectURL(new Blob([inhoud], { type })); l.download = naam + eind; l.click(); setTimeout(() => URL.revokeObjectURL(l.href), 5e3); };
  // De schrijver wordt pas geladen als iemand downloadt; de link in het bestand wijst terug naar het model.
  async function ifcx(knop) {
    const m = kijk.model, naam = doos.dataset.naam, titel = doos.querySelector('h2').textContent, bron = plek().replace(/&(deel|stand)=[^&]*/g, ''), en = !!doos.dataset.en; knop.disabled = true;
    try { await boek3dLaden.ifcx(); await new Promise(r => setTimeout(r, 30)); bewaar(boek3dIfcx.schrijf(m, { id: 'urn:openaec:boeken:' + naam + ':3d', titel, bron, en, plaat: doos.bron[0] === 'gugel-platen', naam: (nr, k) => profiel(m.heet?.[nr]) || stof(en, k), stof: k => stof(en, k) }), 'application/json', '.ifcx', naam); menu(false); }
    catch { mislukt(); }
    knop.disabled = false;
  }
  const mislukt = () => { doos.querySelector('.g3-menu p').textContent = zeg('Niet gelukt, probeer het opnieuw.', 'Failed, please try again.'); };
  // De werktekening van het model dat nu open is; ook te downloaden als hij nog niet in beeld is geweest.
  async function platte() {
    const naam = doos.dataset.naam; if (doos.plat?.naam === naam) return doos.plat.blad;
    await boek3dLaden.tekening(); await new Promise(r => setTimeout(r, 60)); if (doos.dataset.naam !== naam) throw Error('ander model');
    const blad = boek3dAanzicht.blad(kijk.model, !!doos.dataset.en); doos.plat = { naam, blad }; return blad;
  }
  async function plat2d(knop, a) {
    const naam = doos.dataset.naam; knop.disabled = true;
    try { const b = { ...await platte() }; if (doos.dataset.en) b.titel = doos.querySelector('h2').textContent; a === 'svg' ? bewaar(boek3dAanzicht.svg(b), 'image/svg+xml', '-2d.svg', naam) : bewaar(boek3dAanzicht.ifccad(b, 'urn:openaec:boeken:' + naam + ':2d'), 'application/json', '-2d.ifccad', naam); menu(false); }
    catch { mislukt(); }
    knop.disabled = false;
  }
  // Links de tekening (uit het boek, of de werktekening van het model uit aanzicht.js), rechts het 3D-model.
  function zicht(z) {
    doos.dataset.zicht = z; for (const q of doos.querySelectorAll('[data-z]')) q.setAttribute('aria-pressed', q.dataset.z === z);
    doos.querySelector('.g3-2d').hidden = z === '3d'; doos.querySelector('.g3-beeld').hidden = z === '2d';
    meldDeel(); if (z !== '3d') blad(); if (z !== '2d') kijk?.teken();
  }
  // Toelichting per figuur: ons bijschrift en de tekst uit het boek zelf, op een Engelse of Duitse pagina vertaald. Wat er nog niet in het Duits is, staat er in het Engels.
  const UITLEG = { 'gugel-platen': 'gugel-toelichting' }, uitleggen = new Map();
  const haalUitleg = (boek, taal) => { const u = '/data/leesboeken/' + UITLEG[boek] + taal + '.json'; if (!uitleggen.has(u)) uitleggen.set(u, fetch(u + '?v=' + boek3dLaden.versie()).then(r => { if (!r.ok) throw Error(r.status); return r.json(); }).catch(e => { uitleggen.delete(u); throw e; })); return uitleggen.get(u); };
  async function toelichting(boek, id, en) { const d = en && window.boekDuits && await haalUitleg(boek, '.de').catch(() => null); return d?.[id] || (await haalUitleg(boek, en ? '.en' : ''))[id]; }
  function uitlegBlad(vak, d) {
    const maak = (soort, tekst, klas) => { const n = document.createElement(soort); n.textContent = tekst; if (klas) n.className = klas; return n; }, uit = maak('div', '', 'g3-toel');
    for (const [nr, f] of Object.entries(d?.figuren || {})) { uit.append(maak('h3', 'Fig. ' + nr), maak('p', f.t)); if (f.u) uit.append(maak('blockquote', f.u)); }
    if (!uit.childElementCount) uit.append(maak('p', zeg('Bij deze plaat is nog geen toelichting.', 'There is no explanation for this plate yet.')));
    else uit.append(maak('p', zeg('De ingesprongen tekst komt uit het boek van Prof. E.H. Gugel.', 'Text from the book by Prof. E.H. Gugel, translated from the Dutch with the help of AI.'), 'g3-bron'));
    vak.onwheel = vak.onpointerdown = vak.onpointermove = vak.onpointerup = vak.onpointercancel = vak.ondblclick = null; vak.replaceChildren(uit); uit.tabIndex = 0;
  }
  async function blad(tab = doos.tab || 'plat') {
    const vak = doos.querySelector('.g3-blad'), en = !!doos.dataset.en, naam = doos.dataset.naam, sleutel = naam + ' ' + tab; doos.tab = tab;
    for (const q of doos.querySelectorAll('[data-tab]')) q.setAttribute('aria-pressed', q.dataset.tab === tab);
    if (vak.dataset.toont === sleutel) return; vak.dataset.toont = sleutel; vak.textContent = zeg('Tekening laden', 'Loading the drawing'); vak.classList.toggle('g3-lees', tab === 'tekst');
    const weg = () => vak.dataset.toont !== sleutel;
    try {
      if (tab === 'tekst') { const d = await toelichting(...doos.bron, en); if (!weg()) uitlegBlad(vak, d); return; }
      if (tab === 'boek') {
        const u = await doos.scan, img = new Image(); img.src = u; await img.decode(); if (weg()) return;
        vak.innerHTML = `<svg viewBox="0 0 ${img.naturalWidth} ${img.naturalHeight}"><image width="${img.naturalWidth}" height="${img.naturalHeight}"/></svg>`; vak.querySelector('image').setAttribute('href', u);
      } else {
        // Eerst het 3D-beeld laten verschijnen; het uitrekenen van de aanzichten kan even duren.
        const plat = await platte(); if (weg()) return; vak.innerHTML = boek3dAanzicht.svg(plat); vak.querySelector('title')?.remove(); // de titel staat al boven het venster
      }
    } catch { if (!weg()) { vak.dataset.toont = ''; vak.textContent = tab === 'tekst' ? zeg('De toelichting kan niet worden geladen.', 'The explanation could not be loaded.') : zeg('De tekening kan niet worden getoond.', 'The drawing could not be shown.'); } return; }
    const s = vak.firstElementChild; s.setAttribute('role', 'img'); s.setAttribute('aria-label', (tab === 'boek' ? zeg('Tekening in het boek: ', 'Drawing in the book: ') : zeg('2D-tekening: ', '2D drawing: ')) + doos.querySelector('h2').textContent); bladzoom(vak, s);
  }
  // Scrollen zoomt, slepen verschuift, dubbelklikken past de tekening weer.
  function bladzoom(vak, s) {
    const vol = s.viewBox.baseVal, [W, H] = [vol.width, vol.height], v = [0, 0, W, H], zet = () => s.setAttribute('viewBox', v.map(q => +q.toFixed(3)).join(' ')), schaal = () => max(v[2] / vak.clientWidth, v[3] / vak.clientHeight), punten = new Map(); let knijp = 0;
    const zoom = (f, x, y) => { const k = vak.getBoundingClientRect(), q = schaal(), px = v[0] + v[2] / 2 + (x - k.x - k.width / 2) * q, py = v[1] + v[3] / 2 + (y - k.y - k.height / 2) * q; f = max(W / 60, min(W * 1.5, v[2] * f)) / v[2]; v[0] = px - (px - v[0]) * f; v[1] = py - (py - v[1]) * f; v[2] *= f; v[3] *= f; zet(); };
    vak.onwheel = e => { e.preventDefault(); zoom(Math.exp(max(-60, min(60, e.deltaY)) * .004), e.clientX, e.clientY); };
    vak.onpointerdown = e => { vak.setPointerCapture(e.pointerId); punten.set(e.pointerId, [e.clientX, e.clientY]); };
    vak.onpointermove = e => { const p = punten.get(e.pointerId); if (!p) return; const q = schaal() / punten.size; v[0] -= (e.clientX - p[0]) * q; v[1] -= (e.clientY - p[1]) * q; punten.set(e.pointerId, [e.clientX, e.clientY]); if (punten.size === 2) { const [a, b] = [...punten.values()], d = hypot(a[0] - b[0], a[1] - b[1]); if (knijp) zoom(knijp / d, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); knijp = d; } zet(); };
    vak.onpointerup = vak.onpointercancel = e => { punten.delete(e.pointerId); knijp = 0; };
    vak.ondblclick = () => { v.splice(0, 4, 0, 0, W, H); zet(); };
  }
  // De videokaart kan het beeld laten vallen, bijvoorbeeld als het geheugen vol is. Dan komt er een nieuw beeld in dezelfde stand;
  // lukt dat na drie keer niet, dan zeggen we dat.
  function waak(c, keer = 0) {
    c.addEventListener('webglcontextlost', () => setTimeout(() => {
      const oud = kijk, nieuw = c.cloneNode(), k = keer < 3 && (c.replaceWith(nieuw), kijker(nieuw));
      if (!k) { mededeling(zeg('Het 3D-beeld is gestopt. Sluit andere zware programma\u2019s en open het model opnieuw.', 'The 3D view has stopped. Close other heavy programs and open the model again.')); return; }
      kijk = k; besturing(nieuw); waak(nieuw, keer + 1); const { st, model } = oud; if (model) { k.laad(model); Object.assign(k.st, st); k.teken(); }
    }, 600), { once: true });
  }
  function besturing(c) {
    const s = kijk.st, punten = new Map(); let knijp = 0, tik = null, boven = null;
    // Het onderdeel onder de muis licht op; bij heel grote modellen niet, omdat zoeken dan te lang duurt.
    const zweef = w => { const nr = w?.[0] || 0; if (nr !== s.zweef) { s.zweef = nr; c.style.cursor = nr ? 'pointer' : ''; kijk.teken(); } };
    c.onpointerleave = () => { boven = null; if (!punten.size) zweef(null); };
    c.oncontextmenu = e => e.preventDefault();
    const zoom = f => { s.dist = max(.15, min(3, s.dist * f)); kijk.teken(); };
    c.onpointerdown = e => { c.setPointerCapture(e.pointerId); boven = null; c.style.cursor = ''; tik = !punten.size && !e.button && [e.clientX, e.clientY]; punten.set(e.pointerId, [e.clientX, e.clientY]); };
    c.onpointermove = e => {
      const p = punten.get(e.pointerId); if (!p) { if (e.pointerType === 'mouse' && kijk.model?.pos.length < 3e6) { if (!boven) requestAnimationFrame(() => { if (!boven) return; const k = c.getBoundingClientRect(), [x, y] = boven; boven = null; if (!punten.size) zweef(kijk.wijs(x - k.x, y - k.y)); }); boven = [e.clientX, e.clientY]; } return; } const dx = e.clientX - p[0], dy = e.clientY - p[1]; if (tik && hypot(e.clientX - tik[0], e.clientY - tik[1]) > 4) tik = null; if (tik) return; punten.set(e.pointerId, [e.clientX, e.clientY]);
      const h = c.clientHeight, sch = 2 * s.dist / h;
      if (punten.size === 2) { const [a, b] = [...punten.values()], d = hypot(a[0] - b[0], a[1] - b[1]); if (knijp) zoom(knijp / d); knijp = d; s.schuif[0] += dx * sch / 2; s.schuif[1] -= dy * sch / 2; }
      else if (e.shiftKey || e.buttons & 6) { s.schuif[0] += dx * sch; s.schuif[1] -= dy * sch; }
      else { s.az += dx * .4; s.el = max(-89, min(89, s.el + dy * .4)); }
      kijk.teken();
    };
    c.onpointerup = c.onpointercancel = e => { punten.delete(e.pointerId); knijp = 0; if (tik && e.type === 'pointerup') { const k = c.getBoundingClientRect(), w = kijk.wijs(e.clientX - k.x, e.clientY - k.y); doos.wijs(w && w[0] !== s.kies ? w : null); } tik = null; };
    c.addEventListener('wheel', e => { e.preventDefault(); zoom(Math.exp(max(-60, min(60, e.deltaY)) * .003)); }, { passive: false });
    c.onkeydown = e => { const k = { ArrowLeft: [-6, 0], ArrowRight: [6, 0], ArrowUp: [0, 6], ArrowDown: [0, -6] }[e.key]; if (k) { s.az += k[0]; s.el = max(-89, min(89, s.el + k[1])); } else if (e.key === '+' || e.key === '=') zoom(.88); else if (e.key === '-') zoom(1.14); else return; e.preventDefault(); kijk.teken(); };
  }
  window.boek3dViewer = { open, kijker };
})();
