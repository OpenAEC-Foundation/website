// De overkant: een ring van 3 tot 4 km om de stadstegels heen, met Zwijndrecht, Papendrecht, Sliedrecht, 's-Gravendeel, Moerdijk en de Biesbosch.
// Gemaakt door bouw/overkant.py: dichtbij tegels van 1 km (foto 1 m per beeldpunt), daarbuiten van 2 km (2 m per beeldpunt). De grond tekent met de
// shader van omgeving.js, zodat kleur, water, sneeuw en mist gelijk zijn aan de stad. Er wordt pas iets geladen als de rand te zien kan zijn.
// Gebouwen: huizen en rijen als een rechthoek met zadel-, schild- of plat dak (24 bytes per stuk), grotere gebouwen als blok op hun eigen omtrek, en kerken
// en torens met hun eigen dakvlakken. Maten en hoogten komen uit de 3D BAG, de dakkleur uit de luchtfoto; de ramen zijn verzonnen.
import { omgevingShaders } from './omgeving.js?v=304600';
const { min, max, hypot, abs, floor, round, sqrt } = Math;
export const ROK = 400; // cm

// ---- grond ----
// hoekpunten: het raster van n x n, met daarna lagere kopieen van elke lijn tussen de vakken van 500 m, voor de rok. k = aantal vakken per zijde
export const ringPunten = (h, n, cel, k) => {
  const s = (n - 1) / k, N = n * n, d = new DataView(new ArrayBuffer((N + 2 * (k + 1) * n) * 8));
  const zet = (o, i, j, zak) => { const l = max(i - 1, 0), r = min(i + 1, n - 1), b = max(j - 1, 0), t = min(j + 1, n - 1), dx = (h[j * n + l] - h[j * n + r]) * .01 / ((r - l) * cel), dy = (h[b * n + i] - h[t * n + i]) * .01 / ((t - b) * cel), L = hypot(dx, dy, 1);
    d.setUint8(o, i); d.setUint8(o + 1, j); d.setUint16(o + 2, max(0, h[j * n + i] - zak), true); d.setInt8(o + 4, dx / L * 127); d.setInt8(o + 5, dy / L * 127); };
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) zet((j * n + i) * 8, i, j, 0);
  for (let q = 0; q <= k; q++) for (let i = 0; i < n; i++) { zet((N + q * n + i) * 8, i, q * s, ROK); zet((N + (k + 1 + q) * n + i) * 8, q * s, i, ROK); }
  return d.buffer;
};
// driehoeken op elke 'stap' punten: alleen de vakken die de stad niet zelf tekent, met een rok langs elke rand
export const ringRaster = (n, vak, stap) => {
  const k = sqrt(vak.length), s = (n - 1) / k, N = n * n, uit = [], heeft = (a, b) => a >= 0 && b >= 0 && a < k && b < k && vak[b * k + a];
  for (let b = 0; b < k; b++) for (let a = 0; a < k; a++) { if (!vak[b * k + a]) continue; const i0 = a * s, j0 = b * s;
    for (let j = j0; j < j0 + s; j += stap) for (let i = i0; i < i0 + s; i += stap) { const p = j * n + i, q = p + stap, r = p + stap * n; uit.push(p, q, r + stap, p, r + stap, r); }
    const rand = (vol, laag) => { for (let t = 0; t < s; t += stap) uit.push(vol(t), laag(t), laag(t + stap), vol(t), laag(t + stap), vol(t + stap)); };
    if (!heeft(a, b - 1)) rand(t => j0 * n + i0 + t, t => N + b * n + i0 + t);
    if (!heeft(a, b + 1)) rand(t => (j0 + s) * n + i0 + s - t, t => N + (b + 1) * n + i0 + s - t);
    if (!heeft(a - 1, b)) rand(t => (j0 + s - t) * n + i0, t => N + (k + 1 + a) * n + j0 + s - t);
    if (!heeft(a + 1, b)) rand(t => (j0 + t) * n + i0 + s, t => N + (k + 2 + a) * n + j0 + t); }
  return new Uint16Array(uit);
};

// hoogte in meters op een plek in de tegel (m vanaf de hoek)
export const opHoogte = ({ h, n, cel }, x, y) => { const u = min(max(x / cel, 0), n - 1.001), v = min(max(y / cel, 0), n - 1.001), i = floor(u), j = floor(v), a = u - i, b = v - j, k = j * n + i; return ((h[k] * (1 - a) + h[k + 1] * a) * (1 - b) + (h[k + n] * (1 - a) + h[k + n + 1] * a) * b) / 100 - 30; };

// ---- gebouwen ----
// een huis: hoekpunten u, v (-1 of 1), hoogte (0 grond, 1 goot, 2 nok) en vlak (0 en 1 lange muren, 2 en 3 kopmuren, 4 en 5 topgevel of schild, 6 en 7 dak)
export const huisVorm = () => { const P = [], vier = (f, ...q) => { for (const k of [0, 1, 2, 0, 2, 3]) P.push(...q[k], f); };
  vier(0, [-1, -1, 0], [1, -1, 0], [1, -1, 1], [-1, -1, 1]); vier(1, [1, 1, 0], [-1, 1, 0], [-1, 1, 1], [1, 1, 1]); vier(2, [-1, 1, 0], [-1, -1, 0], [-1, -1, 1], [-1, 1, 1]); vier(3, [1, -1, 0], [1, 1, 0], [1, 1, 1], [1, -1, 1]);
  P.push(-1, 1, 1, 4, -1, -1, 1, 4, -1, 0, 2, 4, 1, -1, 1, 5, 1, 1, 1, 5, 1, 0, 2, 5); vier(6, [-1, -1, 1], [1, -1, 1], [1, 0, 2], [-1, 0, 2]); vier(7, [1, 1, 1], [-1, 1, 1], [-1, 0, 2], [1, 0, 2]); return new Int8Array(P); };
// een omtrek in driehoeken knippen; de ring loopt linksom
export const knip = P => { const I = P.map((_, i) => i), T = [], kr = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); let i = 0, mis = 0;
  while (I.length > 3 && mis < I.length) { const n = I.length, a = I[i % n], b = I[(i + 1) % n], c = I[(i + 2) % n], [A, B, C] = [P[a], P[b], P[c]], o = kr(A, B, C); let ok = o > 0; if (ok) for (const k of I) if (k !== a && k !== b && k !== c && kr(A, B, P[k]) > 0 && kr(B, C, P[k]) > 0 && kr(C, A, P[k]) > 0) { ok = false; break; }
    if (ok || o === 0) { if (ok) T.push(a, b, c); I.splice((i + 1) % n, 1); mis = 0; } else { i++; mis++; } } if (I.length === 3) T.push(...I); return T; };
// blokken, kerken en brugdekken naar een net: 24 bytes per punt. x, y, z, vlag (1 muur, soort << 1, toeval << 8); plek langs de muur, lengte, hoogte boven de grond, hoogte van de muur; dakkleur, muurkleur; normaal
export const blokNet = (kop, B, lees16) => {
  const uit = [], ix = [], klein = []; let n = 0; const punt = (x, y, z, vlag, a, L, h, H, k, m, nx, ny, nz) => { uit.push(x, y, z, vlag, a, L, h, H, k, m, (nx * 127 & 255) | (ny * 127 & 255) << 8, nz * 127 & 255); n++; }, r = (b, i, m) => B[b + i * m];
  const b = kop.blok; if (b) { const X = lees16(B, b.p[0], b.t), Y = lees16(B, b.p[1], b.t), [N, Z, D, K] = [2, 3, 4, 5].map(i => lees16(B, b.p[i], b.n)); let o = 0;
    for (let i = 0; i < b.n; i++) { const m = N[i], z0 = Z[i], h = D[i], z = z0 + h, naar = i < b.groot ? ix : klein, v = r(b.b[1], i, 1) << 1 | r(b.b[2], i, 1) << 8, mu = r(b.b[0], i, 1), P = [];
      for (let k = 0; k < m; k++) { P.push([X[o + k], Y[o + k]]); const q = o + (k + 1) % m, dx = X[q] - X[o + k], dy = Y[q] - Y[o + k], L = hypot(dx, dy) || 1, s = n; for (const [e, t] of [[0, 0], [1, 0], [1, 1], [0, 1]]) punt(e ? X[q] : X[o + k], e ? Y[q] : Y[o + k], t ? z : z0 - 30, v | 1, e ? L : 0, L, t ? h : 0, h, K[i], mu, dy / L, -dx / L, 0); naar.push(s, s + 1, s + 2, s, s + 2, s + 3); }
      const s = n; for (const [x, y] of P) punt(x, y, z, v, 0, 0, h, h, K[i], mu, 0, 0, 1); for (const k of knip(P)) naar.push(s + k); o += m; } }
  const q = kop.kerk; if (q) { const [X, Y, Z] = [0, 1, 2].map(i => lees16(B, q.p[i], q.t * 3)), [W, D, Z0, K] = [3, 4, 5, 6].map(i => lees16(B, q.p[i], q.n)); let o = 0;
    for (let i = 0; i < q.n; i++) for (let t = 0; t < W[i] + D[i]; t++, o += 3) { const u = [X[o + 1] - X[o], Y[o + 1] - Y[o], Z[o + 1] - Z[o]], v = [X[o + 2] - X[o], Y[o + 2] - Y[o], Z[o + 2] - Z[o]], a = u[1] * v[2] - u[2] * v[1], b_ = u[2] * v[0] - u[0] * v[2], c = u[0] * v[1] - u[1] * v[0], l = hypot(a, b_, c); if (!l) continue; const nx = a / l, ny = b_ / l, wand = t < W[i];
      for (let k = o; k < o + 3; k++) punt(X[k], Y[k], Z[k], (wand ? 1 : 0) | r(q.b[2], i, 1) << 1 | r(q.b[1], i, 1) << 8, wand ? max(0, round(-ny * X[k] + nx * Y[k] + 30000)) : 0, 60000, max(0, Z[k] - Z0[i]), 60000, K[i], r(q.b[0], i, 1), nx, ny, c / l); ix.push(n - 3, n - 2, n - 1); } }
  return { n, d: new Uint16Array(uit), i: new Uint32Array([...ix, ...klein]), groot: ix.length }; // de kleine blokken achteraan, die vallen ver weg weg
};
// muurkleuren zoals gevelkleur() in bouw/stad.py: oude baksteen, latere steen, hal
const MUUR = [[120, 78, 62], [138, 92, 72], [104, 74, 62], [150, 108, 82], [166, 128, 98], [128, 86, 74], [164, 134, 104], [178, 160, 134], [140, 102, 82], [188, 180, 164], [156, 120, 94], [120, 88, 74], [170, 172, 172], [190, 190, 186], [140, 146, 150], [204, 202, 196]];
const UIT = `out vec3 vP; flat out vec3 vN, vK; out vec4 vE; flat out vec4 vM; uniform mat4 PV; uniform vec3 vak;
const vec3 MUUR[16]=vec3[16](${MUUR.map(k => `vec3(${k.map(v => (v / 255).toFixed(4))})`).join(',')});
vec3 muur(uint m){ return MUUR[m>>4u]+(float(m&15u)-7.5)*.0042; } vec3 dak(uint k){ return vec3(k>>11u,k>>5u&63u,k&31u)/vec3(31.,63.,31.); }
`; // vE: meters langs de muur, meters boven de grond, plek in de luchtfoto. vM: lengte en hoogte van de muur (0: dak), soort, toeval. vak: hoek en maat van de tegel
const HUIS_V = `layout(location=0) in vec4 q; layout(location=1) in vec4 a; layout(location=2) in vec2 b; layout(location=3) in vec4 c; layout(location=4) in uvec4 d; layout(location=5) in uint k; ` + UIT + `
void main(){ float l=a.z*.05, w=a.w*.05, hk=b.x*${(Math.PI / 65535).toExponential(9)}, z0=b.y*.05-30., gA=c.x*.2, gB=c.y*.2, no=c.z*.2, r=c.w/255.; vec2 s=vec2(d.x>>4u,d.x&15u)/15.; int f=int(q.w+.5); // s: schild, deel van de halve lengte
  float u=q.x*l, v=q.y*w, z=q.z<.5?-1.5:q.y<0.?gA:gB; if(q.z>1.5){ z=no; v=(2.*r-1.)*w; u=q.x<0.?-l+s.x*l:l-s.y*l; }
  bool wand=f<4||f==4&&s.x<.01||f==5&&s.y<.01; float g=(gA+gB)*.5; vec3 n=f==0?vec3(0,-1,0):f==1?vec3(0,1,0):f==2?vec3(-1,0,0):f==3?vec3(1,0,0):f==4?vec3(g-no,0,s.x*l+1e-4):f==5?vec3(no-g,0,s.y*l+1e-4):f==6?vec3(0,gA-no,2.*w*r+1e-4):vec3(0,no-gB,2.*w*(1.-r)+1e-4);
  vec2 e=vec2(cos(hk),sin(hk)), m=a.xy*.05; mat2 R=mat2(e.x,e.y,-e.y,e.x); vP=vec3(vak.xy+m+R*vec2(u,v),z0+z); vN=normalize(vec3(R*n.xy,n.z)); vec2 p=(m+R*vec2(u,v)*.88)/vak.z;
  vE=vec4(f<2?u+l:v+w,z,p.x,1.-p.y); vM=vec4(wand?(f<2?2.*l:2.*w):0.,f==0?gA:f==1?gB:min(gA,gB),float(d.z),float(d.w)/255.); vK=wand?muur(d.y):dak(k); gl_Position=PV*vec4(vP,1.); }`;
const BLOK_V = `layout(location=0) in uvec4 q; layout(location=1) in vec4 e; layout(location=2) in uvec2 k; layout(location=3) in vec3 n; ` + UIT + `
void main(){ bool wand=(q.w&1u)>0u; vec2 m=vec2(q.xy)*.05-400.; vP=vec3(vak.xy+m,float(q.z)*.05-30.); vN=n; vE=vec4(e.x*.05,e.z*.05,m.x/vak.z,1.-m.y/vak.z); vM=vec4(wand?e.y*.05:0.,e.w*.05,float(q.w>>1u&127u),float(q.w>>8u)/255.); vK=wand?muur(k.y):dak(k.x); gl_Position=PV*vec4(vP,1.); }`;
const HUIS_F = licht => `flat in vec3 vK; in vec4 vE; flat in vec4 vM; uniform sampler2D beeld;
` + licht + `
// deel van een beeldpunt van p meter dat bedekt is door [a,b], ook in elke periode B: zo flikkert er ver weg niets (zie huisverf.js)
float balk(float x, float a, float b, float p){ return clamp((min(x+p*.5,b)-max(x-p*.5,a))/p,0.,1.); }
float som(float x, float B, float a, float w){ return floor(x/B)*w+clamp(mod(x,B)-a,0.,w); }
float rij(float x, float B, float a, float b, float p){ return (som(x+p*.5,B,a,b-a)-som(x-p*.5,B,a,b-a))/p; }
void main(){ vec3 N=normalize(vN), c=pow(vK,vec3(2.2)), gloei=vec3(0); float pix=length(oog-vP)*beeldpunt, g0=log2(pix*8.), spiegel=0., vis=.85; int so=int(vM.z+.5);
  if(vM.x>0.){ float h=vE.y, x=vE.x, L=vM.x, H=vM.y; vis=mix(.5,.85,smoothstep(0.,7.,h)); c*=mix(.86,1.1,fbm(vP*.5,g0)); vec2 p=max(vec2(length(vec2(dFdx(x),dFdy(x))),length(vec2(dFdx(h),dFdy(h)))),vec2(1e-3));
    // per soort: hoogte van een laag, breedte van een vak, breedte van het raam, onder- en bovenkant
    float V=2.85, B=2.75, b=1.25, y0=.85, y1=2.2, n=floor((H+.4)/V); if(so==1){ V=2.9; B=3.5; b=2.4; y0=.5; n=floor((H+.4)/V); } else if(so==2){ V=3.4; B=3.2; b=2.8; y0=.9; y1=2.6; n=floor((H+.4)/V); } else if(so==3){ V=max(H,3.); B=7.; b=5.2; y0=V-1.7; y1=V-.8; n=vM.w>.45?1.:0.; } else if(so==4){ V=9.; B=4.6; b=1.5; y0=3.; y1=7.4; n=L>1000.?2.:floor((H+3.)/V); } else if(so>5) n=0.;
    float laag=floor(max(h,0.)/V), y=h-laag*V; if(L<900.) B=L/max(1.,floor(L/B+.5)); if(so==5){ c=mix(vec3(.5,.55,.54),vec3(.8),rij(x,1.6,0.,.12,p.x)*.7); spiegel=.3; }
    else if(laag<n&&L>1.8&&h>0.){ float m=B*.5, r=h13(vec3(floor(x/B),laag,floor(vM.w*255.+.5)+floor(dot(N.xy,vec2(3.,7.))*4.))), ver=smoothstep(.35,1.1,max(p.x/B,p.y/V)), om=rij(x,B,m-b*.5-.07,m+b*.5+.07,p.x)*balk(y,y0-.07,y1+.07,p.y), gl=rij(x,B,m-b*.5,m+b*.5,p.x)*balk(y,y0,y1,p.y);
      gl*=1.-.75*rij(x,B,m-.04,m+.04,p.x)*step(p.x,.3); c=mix(c,so==2||so==3?vec3(.1,.105,.11):vec3(.55,.54,.5),om); c=mix(c,vec3(.03,.038,.045)*(1.+1.5*step(.7,fract(r*13.))*(1.-ver)),gl);
      float aan=so==4?0.:so==3?.15:mix(step(1.-avond.z,r),avond.z,ver); gloei=(so==2?vec3(1.,.8,.55):vec3(1.,.6,.27))*.42*(.4+.6*mix(fract(r*41.),.5,ver))*avond.y*gl*aan; spiegel=.13*gl*(1.-aan*avond.y); } }
  else if(so==7) c=pow(texture(beeld,vE.zw).rgb,vec3(2.2))*vec3(1.42,1.3,1.12); // brugdek: dezelfde foto en kleur als de grond
  else { c=mix(c,pow(texture(beeld,vE.zw).rgb,vec3(2.2)),so==4?.35:.6); c=max(mix(vec3(dot(c,vec3(.3,.55,.15))),c,1.12),0.)*vec3(.85,.8,.74); if(so==5){ c=mix(c,vec3(.45,.5,.5),.4); spiegel=.15; } else c*=mix(.9,1.1,fbm(vP*.8,g0)); }
  uit=belicht(c,N,vis,gloei,spiegel); }`;

// ---- bomen: een hobbelige bol met een rafelige rand, dichtbij met een stam. zijden rondom, lagen = hoogtes van 0 (onder) tot 1 (top) ----
export const boomVorm = (zijden, lagen, stam) => { const P = [], op = (i, t) => P.push(Math.cos(i / zijden * 2 * Math.PI), Math.sin(i / zijden * 2 * Math.PI), t); for (let q = 0; q + 1 < lagen.length; q++) for (let i = 0; i < zijden; i++) { const a = lagen[q], b = lagen[q + 1]; op(i, a); op(i + 1, a); op(i + 1, b); if (b < 1) { op(i, a); op(i + 1, b); op(i, b); } }
  if (stam) for (let i = 0; i < 3; i++) { const p = k => [Math.cos(k * 2.0944), Math.sin(k * 2.0944)]; for (const [k, t] of [[i, -1], [i + 1, -1], [i + 1, -2], [i, -1], [i + 1, -2], [i, -2]]) P.push(...p(k), t); } return new Float32Array(P); };
const BOOM_V = `layout(location=0) in vec3 q; layout(location=1) in vec3 a; layout(location=2) in vec3 b; out vec3 vP, nN; flat out vec3 vN, vK; uniform mat4 PV; uniform vec3 vak; uniform vec2 ver;
float h(float n){ return fract(sin(n*12.9898+4.1)*43758.5453); }
void main(){ float H=b.x*.2, R=b.y*.1, s=b.z/255., t=max(q.z,0.), d=s*6.283, z0=H*(.12+.12*fract(s*17.3)), br=t<.001?.3:t>.999?0.:pow(sin(3.1416*pow(t,.82)),.62); R*=ver.x; br*=1.+.42*(h(floor(q.x*9.)+floor(q.y*9.)*17.+t*5.+s*91.)-.5); bool stam=q.z<-.5; if(stam) br=.05+.02*step(-1.5,q.z);
  vec2 e=mat2(cos(d),sin(d),-sin(d),cos(d))*q.xy; vP=vec3(vak.xy+a.xy*.05+e*R*br,a.z*.05-30.+(stam?(q.z<-1.5?z0+H*.12:-.5):z0+(H-z0)*t)); vN=vec3(0,0,1); nN=stam?vec3(e,0.):vec3(e*br,(t-.42)*1.5);
  float g=h(s*31.+3.); vec3 k=g<.3?vec3(.2,.27,.085):g<.55?vec3(.225,.29,.09):g<.75?vec3(.165,.24,.08):g<.9?vec3(.215,.265,.08):vec3(.25,.29,.11); vK=stam?vec3(-1.):k*k*1.02*mix(.75,1.25,h(s*57.)); gl_Position=PV*vec4(vP,1.); }`; // kleuren zoals de boomkronen in stad.js
// lantaarns in de avond: een lichtpunt dat ver weg minstens anderhalf beeldpunt groot blijft, met evenveel licht. mist: begin en dichtheid
const LAMP_V = `layout(location=0) in vec3 p; uniform mat4 PV; uniform vec3 rx, ry, oog; uniform vec4 maat; out vec2 uv; flat out float k;
void main(){ vec2 e=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; uv=e; float d=distance(p,oog), r=max(3.,d*maat.x*1.5); k=maat.y*pow(3./r,1.4)*exp(-max(d-maat.w,0.)*maat.z); gl_Position=PV*vec4(p+(rx*e.x+ry*e.y)*r,1.); }`;
const LAMP_F = `in vec2 uv; flat in float k; out vec4 uit; void main(){ float g=max(1.-length(uv),0.); uit=vec4(vec3(1.,.74,.42)*(pow(g,6.)*1.3+pow(g,2.2)*.28)*k,0.); }`;
const BOOM_F = licht => `in vec3 nN; flat in vec3 vK;
` + licht + `
void main(){ vec3 V=normalize(oog-vP), N=normalize(nN), c=vK; float pix=length(oog-vP)*beeldpunt, g0=log2(pix*8.), kaal=1.-jaar.x, a=fbm(vP*.55,g0), b=fbm(vP*vec3(2.1,2.1,2.6)+7.,g0+1.), grof=clamp(1.5-pix*.6,0.,1.);
  if(c.x<0.){ uit=belicht(vec3(.09,.075,.055),N,.5,vec3(0),0.); return; }
  if(abs(dot(N,V))*1.35+.2<mix(.42,b*.62+a*.5,grof)) discard; if(kaal>0.&&h13(vec3(gl_FragCoord.xy,zaad+9.))<kaal*.6) discard;
  float l=smoothstep(.2,.8,b*.62+a*.38); c*=mix(1.,mix(.42,1.75,l),grof); c=mix(c,mix(vec3(.30,.15,.022),vec3(.24,.075,.018),a)*mix(.6,1.3,l),jaar.y*smoothstep(.1,.6,a+jaar.y*.3-.1)); c=mix(c,vec3(.062,.05,.04)*mix(.7,1.3,l),smoothstep(.55,.95,kaal));
  N=normalize(N+(vec3(b,a,fract(b*5.))-.5)*.9*grof); uit=belicht(c,N,mix(.35,1.,smoothstep(-.7,.7,N.z)),vec3(0),0.); }`;

// ---- wat er geladen moet zijn ----
// een regel uit lijst.json: naam, hoek, maat, hoogste punt en als bits welke vakken van 500 m er zijn
export const leesTegel = ([naam, x, y, m, h, bits]) => { const k = m / 500, c = []; for (let i = 0; i < k * k; i++) if (bits >> i & 1) c.push(x + i % k * 500, y + floor(i / k) * 500); return { naam, x, y, m, h, c }; };
// afstand van een punt tot het dichtstbijzijnde vak van een tegel
export const tot = (t, x, y) => { let d = 1e9; for (let i = 0; i < t.c.length; i += 2) d = min(d, hypot(max(t.c[i] - x, x - t.c[i] - 500, 0), max(t.c[i + 1] - y, y - t.c[i + 1] - 500, 0))); return d; };
// hoe ver je de ring in kijkt: niets zolang er alleen huizen voor staan, en verder naarmate je hoger bent. dichtst = afstand tot de dichtstbijzijnde tegel
export const zicht = (dichtst, hoog, klein) => dichtst > 1000 + 14 * max(hoog, 0) ? 0 : klein ? min(5000, 2500 + 4 * hoog) : min(14000, 5500 + 10 * max(hoog, 0));
export const stapVan = (m, v) => m === 1000 ? v < 700 ? 1 : v < 2000 ? 2 : v < 5000 ? 5 : 10 : v < 2000 ? 1 : v < 5000 ? 2 : v < 9000 ? 4 : 10;
export const fotoVan = (m, v, klein) => (v < (m === 1000 ? 1600 : 3200) ? 1024 : v < 9000 ? 512 : 256) / (klein ? 2 : 1);

export const maakLaag = async (G, { M } = {}) => {
  const { gl, klein, lees16 } = G, V = '?v=304600', MAP = G.map + 'stad/overkant/', ANI = gl.getExtension('EXT_texture_filter_anisotropic');
  const L = await fetch(MAP + 'lijst.json' + V).then(a => { if (!a.ok) throw new Error('overkant/lijst.json'); return a.json(); });
  const T = L.tegels.map(leesTegel).map(t => ({ ...t, mx: t.x + t.m / 2, my: t.y + t.m / 2, d: null, f: null, px: 0, v: 1e9 }));
  const beeld = t => ({ x: t.mx, y: t.my, h: t.h }), inBeeld = (t, PV) => G.inbeeld(beeld(t), PV, t.m * .71);
  const prent = bron => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); bron(); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.generateMipmap(gl.TEXTURE_2D); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); if (ANI) gl.texParameterf(gl.TEXTURE_2D, ANI.TEXTURE_MAX_ANISOTROPY_EXT, 8); return t; };

  // ---- shaders, pas gemaakt als de rand in zicht komt: het licht komt uit omgeving.js, de beginwaarden van het programma voor de stadshuizen; daarna doen ze mee
  // met wat stad.js bijwerkt ----
  const maakLicht = () => { const F = omgevingShaders({ KOP: '', LUCHT: '', AGX: '', RUIS: G.LF.slice(G.LF.indexOf('float h13('), G.LF.indexOf('#ifdef KAMER')) }).water[1], a = F.indexOf('in vec3 vP;'), b = F.indexOf('uniform float heel;'); if (a < 0 || b < 0) throw new Error('het licht van omgeving.js is veranderd'); return F.slice(a, b); };
  let P = null, D = null, LA = null, start = null; const maakShaders = async () => { const LICHT = maakLicht(), HF = G.KOP + HUIS_F(LICHT), DF = G.KOP + 'in vec3 vP; void main(){ }', P_ = { huis: G.maak(G.KOP + HUIS_V, HF), blok: G.maak(G.KOP + BLOK_V, HF), boom: G.maak(G.KOP + BOOM_V, G.KOP + BOOM_F(LICHT)) }, LA_ = G.maak(G.KOP + LAMP_V, G.KOP + LAMP_F), D_ = { huis: G.maak(G.KOP + HUIS_V, DF), blok: G.maak(G.KOP + BLOK_V, DF), boom: G.maak(G.KOP + BOOM_V, DF) }; await G.gereed(LA_, ...Object.values(P_), ...Object.values(D_)); for (const [n, p] of Object.entries(P_)) { erf(p); G.zetLicht(p); G.P['overkant_' + n] = p; } D = D_; LA = LA_; P = P_; };
  const erf = p => { const a = G.P.huis.p; gl.useProgram(p.p); for (let i = 0; i < gl.getProgramParameter(p.p, gl.ACTIVE_UNIFORMS); i++) { const { name, type } = gl.getActiveUniform(p.p, i), l = gl.getUniformLocation(a, name), m = gl.getUniformLocation(p.p, name); if (!l || !m || name === 'PV') continue; const v = gl.getUniform(a, l);
    if (type === gl.FLOAT) gl.uniform1f(m, v); else if (type === gl.FLOAT_VEC2) gl.uniform2fv(m, v); else if (type === gl.FLOAT_VEC3) gl.uniform3fv(m, v); else if (type === gl.FLOAT_VEC4) gl.uniform4fv(m, v); else if (type === gl.FLOAT_MAT4) gl.uniformMatrix4fv(m, false, v); else if (typeof v === 'number') gl.uniform1i(m, v); } gl.uniform3f(p.u.sLo, 0, 0, 0); gl.uniform3f(p.u.sHi, 0, 0, 0); if (p.u.beeld) gl.uniform1i(p.u.beeld, 4);
    const S = G.licht(), u = p.u; if (S) for (const [n, v] of [['avond', [S.lamp, S.raam, S.aan, S.dag]], ['jaar', [S.blad, S.herfst]]]) if (u[n]) gl[`uniform${v.length}fv`](u[n], v); }; // wat het programma van de huizen niet heeft
  let zaad = 0; const begin = (p, PV, oog) => { const u = p.u, L_ = G.licht(), c = G.cam.d, voet = c < .5; gl.useProgram(p.p); gl.uniformMatrix4fv(u.PV, false, PV); gl.uniform3fv(u.oog, oog); gl.uniform1f(u.zaad, zaad); gl.uniform1f(u.beeldpunt, 2 / (hypot(PV[1], PV[5], PV[9]) * gl.drawingBufferHeight)); if (L_) gl.uniform4f(u.weer, L_.nat, L_.dek, L_.mist / (voet ? 1 : max(1, c / 160)), max(voet ? 2 : c * .85, min(400, .024 / L_.mist * 3))); return u; }; // oog, korrel en mist zoals zetLicht in stad.js
  const HV = huisVorm(), hvb = G.buffer(HV), HN = HV.length / 4, BV = [[7, [0, .22, .52, .82, 1], true], [6, [0, .4, .8, 1], false], [4, [0, .5, 1], false]].map(q => boomVorm(...q)).map(v => ({ b: G.buffer(v), n: v.length / 3 }));
  const attr = (l, n, soort, norm, stap, o, per = 0) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, soort, norm, stap, o); if (per) gl.vertexAttribDivisor(l, 1); }, attrI = (l, n, soort, stap, o, per = 0) => { gl.enableVertexAttribArray(l); gl.vertexAttribIPointer(l, n, soort, stap, o); if (per) gl.vertexAttribDivisor(l, 1); };

  // ---- een tegel inlezen en weer loslaten ----
  const CEL = new Map(), cel = (x, y) => (floor(x / 500) + 200) * 1000 + floor(y / 500) + 200, cellen = (t, f) => { const k = t.m / 500; t.d.vak.forEach((v, i) => { if (v) f(cel(t.x + (i % k) * 500, t.y + floor(i / k) * 500)); }); }; // welke geladen tegel waar ligt, per vak van 500 m
  const IX = new Map(), index = (n, vak, stap) => { const k = n + ':' + vak.join('') + ':' + stap; if (!IX.has(k)) { const d = ringRaster(n, vak, stap); IX.set(k, { b: G.buffer(d, gl.ELEMENT_ARRAY_BUFFER), n: d.length }); } return IX.get(k); };
  const lees = async t => { const { kop, B } = await G.haal(MAP + t.naam + '.bin' + V), { n, cel, p } = kop.h, z = lees16(B, p, n * n), h = new Uint16Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) h[j * n + i] = z[j * n + (j & 1 ? n - 1 - i : i)] * 5;
    const d = { n, cel, vak: kop.vak, h, gb: G.buffer(ringPunten(h, n, cel, sqrt(kop.vak.length))) }; d.water = prent(() => gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 400, 400, 0, gl.RED, gl.UNSIGNED_BYTE, B.subarray(kop.water, kop.water + 160000)));
    d.grond = gl.createVertexArray(); gl.bindVertexArray(d.grond); gl.bindBuffer(gl.ARRAY_BUFFER, d.gb); for (const [l, q, soort, norm, o] of [[0, 2, gl.UNSIGNED_BYTE, false, 0], [1, 1, gl.UNSIGNED_SHORT, false, 2], [2, 2, gl.BYTE, true, 4]]) { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, q, soort, norm, 8, o); } gl.bindVertexArray(null);
    const k = kop.huis; if (k) { const q = k.p.map(p => lees16(B, p, k.n)), v = new DataView(new ArrayBuffer(k.n * 24)); for (let i = 0, o = 0; i < k.n; i++, o += 24) { for (let e = 0; e < 6; e++) v.setUint16(o + e * 2, q[e][i], true); for (let e = 0; e < 8; e++) v.setUint8(o + 12 + e, B[k.b[e] + i]); v.setUint16(o + 20, q[6][i], true); }
      d.hb = G.buffer(v.buffer); d.klasse = k.klasse; d.huis = gl.createVertexArray(); gl.bindVertexArray(d.huis); gl.bindBuffer(gl.ARRAY_BUFFER, hvb); attr(0, 4, gl.BYTE, false, 4, 0); gl.bindBuffer(gl.ARRAY_BUFFER, d.hb); attr(1, 4, gl.UNSIGNED_SHORT, false, 24, 0, 1); attr(2, 2, gl.UNSIGNED_SHORT, false, 24, 8, 1); attr(3, 4, gl.UNSIGNED_BYTE, false, 24, 12, 1); attrI(4, 4, gl.UNSIGNED_BYTE, 24, 16, 1); attrI(5, 1, gl.UNSIGNED_SHORT, 24, 20, 1); gl.bindVertexArray(null); }
    const w = kop.boom; if (w) { const q = w.p.map(p => lees16(B, p, w.n)), v = new DataView(new ArrayBuffer(w.n * 12)); for (let i = 0, o = 0; i < w.n; i++, o += 12) for (let e = 0; e < 3; e++) { v.setUint16(o + e * 2, q[e][i], true); v.setUint8(o + 8 + e, B[w.b[e] + i]); } d.wb = G.buffer(v.buffer); d.wk = w.klasse; d.boom = BV.map(m => { const a = gl.createVertexArray(); gl.bindVertexArray(a); gl.bindBuffer(gl.ARRAY_BUFFER, m.b); attr(0, 3, gl.FLOAT, false, 12, 0); gl.bindBuffer(gl.ARRAY_BUFFER, d.wb); attr(1, 3, gl.UNSIGNED_SHORT, false, 12, 0, 1); attr(2, 3, gl.UNSIGNED_BYTE, false, 12, 8, 1); return a; }); gl.bindVertexArray(null); }
    const g = kop.golf; if (g) { const [x, y] = g.p.map(p => lees16(B, p, g.n)), z = lees16(B, g.z, g.n), v = new Uint16Array(g.n * 4); for (let i = 0; i < g.n; i++) v.set([x[i] * 5, y[i] * 5, z[i]], i * 4); d.ob = G.buffer(v); d.oi = G.buffer(G.lees32(B, g.i, g.t), gl.ELEMENT_ARRAY_BUFFER); d.on = g.t; d.golf = gl.createVertexArray(); gl.bindVertexArray(d.golf); gl.bindBuffer(gl.ARRAY_BUFFER, d.ob); attr(0, 3, gl.UNSIGNED_SHORT, false, 8, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, d.oi); gl.bindVertexArray(null); }
    const l = kop.lamp; if (l) { const [x, y] = l.p.map(p => lees16(B, p, l.n)), v = new Float32Array(l.n * 3); for (let i = 0; i < l.n; i++) v.set([t.x + x[i], t.y + y[i], opHoogte(d, x[i], y[i]) + 6.5], i * 3); d.lb = G.buffer(v); d.ln = l.n; d.lamp = gl.createVertexArray(); gl.bindVertexArray(d.lamp); gl.bindBuffer(gl.ARRAY_BUFFER, d.lb); attr(0, 3, gl.FLOAT, false, 12, 0, 1); gl.bindVertexArray(null); }
    const b = blokNet(kop, B, lees16); if (b.n) { d.bb = G.buffer(b.d); d.bi = G.buffer(b.i, gl.ELEMENT_ARRAY_BUFFER); d.bn = b.i.length; d.bg = b.groot; d.blok = gl.createVertexArray(); gl.bindVertexArray(d.blok); gl.bindBuffer(gl.ARRAY_BUFFER, d.bb); attrI(0, 4, gl.UNSIGNED_SHORT, 24, 0); attr(1, 4, gl.UNSIGNED_SHORT, false, 24, 8); attrI(2, 2, gl.UNSIGNED_SHORT, 24, 16); attr(3, 3, gl.BYTE, true, 24, 20); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, d.bi); gl.bindVertexArray(null); }
    return d; };
  const foto = async (t, px) => { const a = await fetch(MAP + t.naam + '.webp' + V); if (!a.ok) throw new Error('niet geladen: ' + t.naam); const b = await createImageBitmap(await a.blob(), px < 1024 ? { resizeWidth: px, resizeHeight: px, resizeQuality: 'medium' } : {}), f = prent(() => gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, b)); b.close(); return f; };
  const weg = t => { const d = t.d; if (d) cellen(t, c => CEL.delete(c)); if (t.f) gl.deleteTexture(t.f); t.f = null; t.px = 0; t.d = null; if (!d) return; for (const b of [d.gb, d.hb, d.bb, d.bi, d.wb, d.ob, d.oi, d.lb]) if (b) gl.deleteBuffer(b); for (const v of [d.grond, d.huis, d.blok, d.golf, d.lamp, ...(d.boom || [])]) if (v) gl.deleteVertexArray(v); gl.deleteTexture(d.water); };
  // buiten de ring: een watermasker en een scherpere foto (2 MB, niet op een telefoon) in de plaats van de grove uit omgeving.js
  let ruim = 0; const verte = async S => { const O = S.omtrek && S.omtrek(); if (!O || ruim) return; ruim = 1; try { const [b, { kop, B }] = await Promise.all([klein ? null : fetch(MAP + 'omtrek.webp' + V).then(a => { if (!a.ok) throw new Error('omtrek.webp'); return a.blob(); }).then(a => createImageBitmap(a)), G.haal(MAP + 'omtrek.bin' + V)]), nieuw = (n, f) => { const oud = O[n]; O[n] = prent(f); gl.deleteTexture(oud); };
    if (b) { nieuw('f', () => gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, b)); b.close(); } nieuw('w', () => gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, kop.n, kop.n, 0, gl.RED, gl.UNSIGNED_BYTE, B.subarray(kop.p, kop.p + kop.n * kop.n))); G.vuil(); } catch (e) { console.warn('overkant', e); } };
  let bezig = 0, laatst = -1e9; const beheer = (PV, oog) => {
    const S = M && M.omgeving && M.omgeving(), hoog = oog[2]; let dichtst = 1e9; for (const t of T) { t.v = tot(t, oog[0], oog[1]); dichtst = min(dichtst, t.v); } const R = zicht(dichtst, hoog, klein);
    for (const t of T) if ((t.d || t.f) && !t.laadt && t.v > max(R, 1500) * 1.4 + 500) weg(t);
    if (!R || S && S.staat().bezig > 3) return; if (!P) { start ||= maakShaders().catch(e => console.warn('overkant', e)); return; } const wil = T.filter(t => t.v < R && (t.mis || 0) < 3 && inBeeld(t, PV)).sort((a, b) => a.v - b.v);
    if (S && !bezig && wil.length && wil.every(t => t.f)) verte(S);
    for (const t of wil) { if (bezig >= (klein ? 2 : 4)) break; if (t.laadt) continue; const px = fotoVan(t.m, hypot(t.v, hoog), klein), beter = !t.f || px > t.px || px * 4 <= t.px; if (t.d && !beter) continue;
      t.laadt = true; bezig++; Promise.all([t.d || lees(t), beter ? foto(t, px) : null]).then(([d, f]) => { if (!t.d) { t.d = d; cellen(t, c => CEL.set(c, t)); } if (f) { if (t.f) gl.deleteTexture(t.f); t.f = f; t.px = px; } G.vuil(); }).catch(e => { t.mis = (t.mis || 0) + 1; console.warn('overkant', t.naam, e); }).finally(() => { t.laadt = false; bezig--; }); } };

  // ---- tekenen ----
  const grond = (PV, Z) => { const p = G.P.maaiveld, u = p.u; let n = 0; gl.useProgram(p.p); gl.uniformMatrix4fv(u.PV, false, PV); gl.uniform1f(u.grondA, 0); { const S = M && M.omgeving && M.omgeving(); if (S && S.zomerWijd) S.zomerWijd(p); } if (kaart) gl.uniform3f(u.oudM, kaart.over, kaart.dek, 0);
    for (const t of Z) { const d = t.d, ix = index(d.n, d.vak, stapVan(t.m, t.v)); gl.activeTexture(gl.TEXTURE10); gl.bindTexture(gl.TEXTURE_2D, d.water); gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, t.f); gl.uniform4f(u.fv, t.x, t.y, t.m, t.m); gl.uniform4f(u.los, t.x, t.y, d.cel, 0); gl.bindVertexArray(d.grond); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ix.b); gl.drawElements(gl.TRIANGLES, ix.n, gl.UNSIGNED_SHORT, 0); n += ix.n / 3; }
    return n; };
  // ver weg alleen wat hoog of groot is. Zonder oog: alleen de diepte, voor het schaduwbeeld rond de plek waar je kijkt
  const zet = (p, PV) => { gl.useProgram(p.p); gl.uniformMatrix4fv(p.u.PV, false, PV); return p.u; };
  const huizen = (PV, oog, Z) => { const u = oog ? begin(P.huis, PV, oog) : zet(D.huis, PV); let n = 0; for (const t of Z) { const d = t.d; if (!d.huis) continue; const m = d.klasse[0] + (t.v < (klein ? 2500 : 6000) ? d.klasse[1] : 0) + (t.v < (klein ? 1200 : 2600) ? d.klasse[2] : 0); if (!m) continue; if (oog) gl.bindTexture(gl.TEXTURE_2D, t.f); gl.uniform3f(u.vak, t.x, t.y, t.m); gl.bindVertexArray(d.huis); gl.drawArraysInstanced(gl.TRIANGLES, 0, HN, m); n += m * HN / 3; } return n; };
  const blokken = (PV, oog, Z) => { const u = oog ? begin(P.blok, PV, oog) : zet(D.blok, PV); let n = 0; for (const t of Z) { const d = t.d; if (!d.blok) continue; if (oog) gl.bindTexture(gl.TEXTURE_2D, t.f); gl.uniform3f(u.vak, t.x, t.y, t.m); const m = t.v < (klein ? 1200 : 3000) ? d.bn : d.bg; if (!m) continue; gl.bindVertexArray(d.blok); gl.drawElements(gl.TRIANGLES, m, gl.UNSIGNED_INT, 0); n += m / 3; } return n; };
  const bomen = (PV, oog, Z) => { const u = oog ? begin(P.boom, PV, oog) : zet(D.boom, PV); let n = 0; for (const t of Z) { const d = t.d, v = t.v; if (!d.boom || v > (klein ? 900 : 3000)) continue; const m = d.wk[0] + (v < 2000 ? d.wk[1] : 0) + (v < 1100 ? d.wk[2] : 0), q = !oog || v > 1300 ? 2 : v > 450 || klein ? 1 : 0; if (!m) continue; gl.uniform3f(u.vak, t.x, t.y, t.m); gl.uniform2f(u.ver, v > 1300 ? 1.12 : 1, 0); gl.bindVertexArray(d.boom[q]); gl.drawArraysInstanced(gl.TRIANGLES, 0, BV[q].n, m); n += m * BV[q].n / 3; } return n; };
  let kaart = null; // een oude kaart over het terrein loopt in de ring door
  if (M && M.stadKlaar) M.stadKlaar.then(S => { if (!S) return; const oud = S.teken, hoog = S.hoogte; S.hoogte = (x, y) => { const t = CEL.get(cel(x, y)); return t ? opHoogte(t.d, x - t.x, y - t.y) : hoog(x, y); }; // ook in de ring staat de camera op de grond
    S.teken = (PV, oog, ...r) => { const n = oud(PV, oog, ...r); if (oog) kaart = r[3]; if (!oog && !klein && P) { const Z = T.filter(t => t.d && inBeeld(t, PV)); if (Z.length) { for (const t of Z) t.v = 0; if (G.LAAG.gebouwen) { huizen(PV, null, Z); blokken(PV, null, Z); } if (G.LAAG.bomen) bomen(PV, null, Z); gl.bindVertexArray(null); } } return n; }; }); // net als stadsbrug.js: stad.js vraagt lagen niet om hun schaduw
  const doos = () => !!(M && M.doos && M.doos.aan); // bij een doorsnede blijft alleen over wat in de doos staat
  // ---- elk beeld: golven en lantaarns ----
  // de golven van stadswater.js lopen door: zijn programma heeft in dit beeld alles al ingesteld, behalve de camera als het na deze laag komt
  const golven = (PV, S) => { const p = G.P.bewegendstad; if (!p) return; const Z = T.filter(t => t.d && t.d.golf && t.f && t.v < (klein ? 2500 : 8500) && inBeeld(t, PV)); if (!Z.length) return; const u = p.u, i0 = PV[3] ? 0 : PV[7] ? 1 : 2, q = PV[i0 * 4 + 2] / PV[i0 * 4 + 3];
    gl.useProgram(p.p); gl.uniformMatrix4fv(u.PV, false, PV); gl.uniform1f(u.naar, (PV[14] - q * PV[15]) * .007); gl.uniform3fv(u.oog, S.oog); gl.uniform1f(u.beeldpunt, 2 / (S.f * gl.drawingBufferHeight)); gl.enable(gl.BLEND); gl.depthMask(false); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    for (const t of Z) { gl.uniform4f(u.los, t.x, t.y, -30, .05); gl.bindVertexArray(t.d.golf); gl.vertexAttrib1f(1, 1); gl.drawElements(gl.TRIANGLES, t.d.on, gl.UNSIGNED_INT, 0); } gl.bindVertexArray(null); gl.disable(gl.BLEND); gl.depthMask(true); };
  const lampen = (PV, S) => { const L_ = G.licht(); if (!L_ || L_.lamp < .02 || !G.LAAG.straat) return; const Z = T.filter(t => t.d && t.d.lamp && t.f && inBeeld(t, PV)); if (!Z.length) return; const u = LA.u, c = G.cam.d; gl.useProgram(LA.p); gl.uniformMatrix4fv(u.PV, false, PV); gl.uniform3fv(u.rx, S.r); gl.uniform3fv(u.ry, S.u); gl.uniform3fv(u.oog, S.oog); gl.uniform4f(u.maat, 2 / (S.f * gl.drawingBufferHeight), .8 * L_.lamp, L_.mist / max(1, c / 160), max(c * .85, min(400, .024 / L_.mist * 3)));
    gl.enable(gl.BLEND); gl.depthMask(false); gl.blendFunc(gl.ONE, gl.ONE); for (const t of Z) { gl.bindVertexArray(t.d.lamp); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, t.d.ln); } gl.bindVertexArray(null); gl.disable(gl.BLEND); gl.depthMask(true); };
  return {
    vast: (PV, oog) => { if (!P || doos()) return 0; const Z = T.filter(t => t.d && t.f && inBeeld(t, PV)); if (!Z.length) return 0; zaad = (zaad + 1) % 4; for (const t of Z) t.v = hypot(tot(t, oog[0], oog[1]), max(oog[2] - 20, 0)); Z.sort((a, b) => a.v - b.v); gl.activeTexture(gl.TEXTURE4); const n = (G.LAAG.gebouwen ? huizen(PV, oog, Z) + blokken(PV, oog, Z) : 0) + (G.LAAG.bomen ? bomen(PV, oog, Z) : 0) + grond(PV, Z); gl.bindVertexArray(null); return n; },
    levend: (PV, S, t) => { if (t - laatst > .2) { laatst = t; beheer(PV, S.oog); } if (P && !doos()) { golven(PV, S); lampen(PV, S); } },
    staat: () => ({ tegels: T.length, geladen: T.filter(t => t.d).length, fotos: T.filter(t => t.f).length, bezig })
  };
};
