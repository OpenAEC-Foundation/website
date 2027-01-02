// Kades, oevers, muren, hekken, hagen, steigers en afdaken buiten het stationsgebied (gemaakt door bouw/stadskade.py), per vak van 500 m.
// Het maaiveld is een raster van 5 m en loopt daardoor scheef het water in. Langs de waterkant ligt hier een strook op kadehoogte tot aan
// de rand, een muur tot onder water en een strook vlak water ervoor. Dat water en de voet van de muur liggen deels achter het scheve
// maaiveld; ze krijgen de diepte van de plek waar de kijklijn het maaiveld kan raken (zie VOOR), niet dichterbij.
import { leesVloer, VLOER_V, vloerF, vloerVao } from './onderdoor.js?v=304800'; // de grond onder viaducten en in tunnels
const { min, max, hypot, floor, cos, sin } = Math;
const VER = { kade: 2600, riet: 420, laag: 480, muur: 900, vorm: 1000 }; // tot hoe ver iets getekend wordt, in meters
const SOORT = { MUUR: 0, SCHERM: 1, SCHUT: 2, SPIJL: 3, GAAS: 4, HAAG: 5, STAM: 6, TREDE: 7, BOLDER: 8 };
export const VORM = [0, 5, 9, 10, 11, 12, 13]; // vlakken: muur, haag, hout, beton, dak, staal, steen als nummer in de shader

// ---- een vak uitlezen: los van WebGL, zodat de test het ook kan ----
export const leesVak = ({ kop, B }, lees16, lees32) => {
  const u = { x: kop.x, y: kop.y, loop: null, blok: null, vorm: null, vloer: lees32 ? leesVloer(kop, B, lees16, lees32) : null };
  if (kop.loop) { const l = kop.loop, n = l.n.reduce((a, b) => a + b, 0), a = l.p.map(p => lees16(B, p, n)), f = (k, s, o = 0) => Float32Array.from(a[k], v => v / s - o);
    u.loop = { s: l.s, n: l.n, peil: l.peil, x: f(0, 80, 20 - kop.x), y: f(1, 80, 20 - kop.y), nx: f(2, 8000, 2), ny: f(3, 8000, 2), r: [4, 5, 6, 7, 8].map(k => f(k, 100, 30)), lift: f(9, 100), ww: f(10, 10), lw: f(11, 10), land: a[12], nat: a[13] }; }
  if (kop.blok) { const l = kop.blok, n = l.n.reduce((a, b) => a + b, 0), a = l.p.map(p => lees16(B, p, n)), d = new Float32Array(n * 10); let s = 0, c = 0;
    for (let i = 0; i < n; i++) { while (i - c >= l.n[s]) c += l.n[s++]; d.set([a[0][i] / 80 - 20 + kop.x, a[1][i] / 80 - 20 + kop.y, a[4][i] / 100 - 30, a[5][i] / 100 - 30, a[2][i] / 200, a[3][i] / 10000, a[6][i] / 100, a[7][i] / 200, a[8][i], s], i * 10); }
    u.blok = { n: l.n, d }; }
  if (kop.vorm) { const l = kop.vorm, m = l.r.map(r => r.reduce((a, b) => a + b, 0)), n = m.reduce((a, b) => a + b, 0), a = l.p.map(p => lees16(B, p, n)), t = l.t.reduce((a, b) => a + b, 0);
    u.vorm = { s: l.s, r: l.r, m, t: l.t, k: l.k, x: Float32Array.from(a[0], v => v / 80 - 100 + kop.x), y: Float32Array.from(a[1], v => v / 80 - 100 + kop.y), z0: Float32Array.from(a[2], v => v / 100 - 30), z1: Float32Array.from(a[3], v => v / 100 - 30), i: lees16(B, l.i, t) }; }
  return u;
};
const kl = k => [(k >> 10 & 31) * 8.226, (k >> 5 & 31) * 8.226, (k & 31) * 8.226];
class Vel { // hoekpunten van 40 bytes: plek, langs, dwars, twee hoogten, normaal en deel, kleur en soort
  constructor() { this.f = new Float32Array(9 * 4096); this.n = 0; this.i = []; }
  punt(x, y, z, u, v, a, b, nx, ny, nz, deel, k, soort) { if (this.n * 9 + 9 > this.f.length) { const g = new Float32Array(this.f.length * 2); g.set(this.f); this.f = g; } const o = this.n * 9; this.f.set([x, y, z, u, v, a, b], o);
    const q = new Uint8Array(this.f.buffer, o * 4 + 28, 8); q[0] = nx * 127; q[1] = ny * 127; q[2] = nz * 127; q[3] = deel; q[4] = k[0]; q[5] = k[1]; q[6] = k[2]; q[7] = soort; return this.n++; }
  vier(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
}
// dwarsdoorsnede langs de waterkant: 0 water, 1 muur, 2 strook land, 3 riet
export const maakLoop = L => {
  const W = new Vel(), M = new Vel(), R = new Vel(), AF = [0, 1.2, 3, 5, 7.5]; let o = 0;
  L.s.forEach((s, q) => { const n = L.n[q], p = L.peil[q]; let u = 0, w0 = null, l0 = null, m0 = -1, r0 = null;
    for (let i = o; i < o + n; i++) { const x = L.x[i], y = L.y[i], nx = L.nx[i], ny = L.ny[i], ln = hypot(nx, ny) || 1; if (i > o) u += hypot(x - L.x[i - 1], y - L.y[i - 1]); const land = kl(L.land[i]), nat = kl(L.nat[i]), top = L.r[0][i], a = p + L.lift[i], b = max(a, top);
      if (s === 6) { const r = [-.5, .5, 1.7, 3].map((d, k) => { const e = d * .7, z = p - .1 + max(0, e) * .06; return [R.punt(x + nx * e, y + ny * e, z, u + k * 3.7, 0, a, b, 0, 0, 1, 3, land, s), R.punt(x + nx * e, y + ny * e, z + 2.1, u + k * 3.7, 2.1, a, b, 0, 0, 1, 3, land, s)]; }); if (r0) r.forEach(([c, d], k) => R.vier(r0[k][0], c, d, r0[k][1])); r0 = r; continue; }
      const w = [0, .5, 1].map(f => W.punt(x - nx * L.ww[i] * f, y - ny * L.ww[i] * f, p + .02, u, -L.ww[i] * f, a, b, 0, 0, 1, 0, nat, s)); if (w0) for (let k = 0; k < 2; k++) W.vier(w0[k], w[k], w[k + 1], w0[k + 1]); w0 = w;
      if (s !== 5) { const m = M.punt(x, y, p - 1.5 /* ook bij laag water staat de muur nog in het water */, u, p, a, b, -nx / ln, -ny / ln, 0, 1, land, s); M.punt(x, y, top, u, p, a, b, -nx / ln, -ny / ln, 0, 1, land, s); if (m0 >= 0) M.vier(m0, m, m + 1, m0 + 1); m0 = m; }
      const l = AF.map((d, k) => { const e = L.lw[i] * d / 7.5; return M.punt(x + nx * e, y + ny * e, L.r[k][i], u, e, a, p, 0, 0, 1, 2, land, s); }); if (l0) for (let k = 0; k < 4; k++) M.vier(l0[k], l[k], l[k + 1], l0[k + 1]); l0 = l; }
    o += n; });
  return { W, M, R };
};
// hoogte van de getekende strook land langs het water en bij een brug: (x, y) -> m NAP, of null waar geen strook ligt
export const maakStrook = L => { const { M } = maakLoop(L), f = M.f, q = new Uint8Array(f.buffer), c = new Map(); for (let i = 0; i < M.i.length; i += 3) { const [a, b, d] = [M.i[i], M.i[i + 1], M.i[i + 2]]; if (q[a * 36 + 31] !== 2 || q[b * 36 + 31] !== 2 || q[d * 36 + 31] !== 2) continue;
    const t = [f[a * 9], f[a * 9 + 1], f[a * 9 + 2], f[b * 9], f[b * 9 + 1], f[b * 9 + 2], f[d * 9], f[d * 9 + 1], f[d * 9 + 2]]; for (let u = Math.floor(min(t[0], t[3], t[6]) / 4); u <= Math.floor(max(t[0], t[3], t[6]) / 4); u++) for (let v = Math.floor(min(t[1], t[4], t[7]) / 4); v <= Math.floor(max(t[1], t[4], t[7]) / 4); v++) { const k = u * 1e5 + v; c.has(k) ? c.get(k).push(t) : c.set(k, [t]); } }
  return (x, y) => { const L = c.get(Math.floor(x / 4) * 1e5 + Math.floor(y / 4)); let z = null; if (L) for (const t of L) { const e = t[3] - t[0], g = t[4] - t[1], h = t[6] - t[0], k = t[7] - t[1], D = e * k - g * h; if (Math.abs(D) < 1e-9) continue; const a = ((x - t[0]) * k - (y - t[1]) * h) / D, b = ((y - t[1]) * e - (x - t[0]) * g) / D; if (a > -1e-4 && b > -1e-4 && a + b < 1.0001) { const w = t[2] + a * (t[5] - t[2]) + b * (t[8] - t[2]); if (z === null || w > z) z = w; } } return z; }; };
// ligt een van deze punten binnen de veelhoek van hoekpunt a tot b
export const bevat = (F, a, n, P) => P.some(([x, y]) => { let in_ = false; for (let i = a, j = a + n - 1; i < a + n; j = i++) if (F.y[i] > y !== F.y[j] > y && x < (F.x[j] - F.x[i]) * (y - F.y[i]) / (F.y[j] - F.y[i]) + F.x[i]) in_ = !in_; return in_; });
// blok met een veelhoek als grondvlak; zonder = punten waar een eigen gebouw de steiger of brug zelf meebrengt
export const maakVorm = (F, wel, zonder = []) => { const V = new Vel(); let o = 0, t = 0; F.s.forEach((s, q) => { const m = F.m[q]; if (wel(s) && !bevat(F, o, F.r[q][0], zonder)) { const [ka, kb] = F.k[q].map(kl), S = VORM[s]; let e = o;
    for (const r of F.r[q]) { let u = 0; for (let i = 0; i < r; i++) { const a = e + i, b = e + (i + 1) % r, dx = F.x[b] - F.x[a], dy = F.y[b] - F.y[a], l = hypot(dx, dy); if (l < .01) continue; const nx = dy / l, ny = -dx / l, h = F.z1[a] - F.z0[a], g = F.z1[b] - F.z0[b];
      const p = V.punt(F.x[a], F.y[a], F.z0[a], u, 0, h, h, nx, ny, 0, 0, ka, S); V.punt(F.x[b], F.y[b], F.z0[b], u + l, 0, g, g, nx, ny, 0, 0, ka, S); V.punt(F.x[b], F.y[b], F.z1[b], u + l, g, g, g, nx, ny, 0, 0, ka, S); V.punt(F.x[a], F.y[a], F.z1[a], u, h, h, h, nx, ny, 0, 0, ka, S); V.vier(p, p + 1, p + 2, p + 3); u += l; } e += r; }
    const p = V.n; for (let i = o; i < o + m; i++) V.punt(F.x[i], F.y[i], F.z1[i], F.x[i] - F.x[o], F.y[i] - F.y[o], F.z1[i] - F.z0[i], 1, 0, 0, 1, 1, kb, S); for (let i = t; i < t + F.t[q]; i++) V.i.push(p + F.i[i]); }
  o += m; t += F.t[q]; }); return V; };

// ---- shaders ----
const PATROON = `
float kran(vec2 p){ return h13(vec3(p,7.31)); }
float kvoeg(float v, float w, float pix){ float f=abs(fract(v)-.5)*2.; return mix(smoothstep(1.-w*2.,1.-w,f),w*1.5,clamp(pix,0.,1.)); }
vec3 ksteen(vec3 c, vec2 p, float pix){ float r=floor(p.y/.075), x=p.x/.22+.5*mod(r,2.), v=max(kvoeg(x,.06,pix/.05),kvoeg(p.y/.075,.16,pix/.03)); return mix(c*mix(.78+.44*kran(vec2(floor(x),r)),1.,clamp(pix/.1,0.,1.)),vec3(.36,.34,.31),v*.5); }
vec2 kkei(vec2 p){ vec2 i=floor(p), f=p-i; float a=9., b=9., w=0.; for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ vec2 g=vec2(x,y), k=i+g, d=g+vec2(kran(k),kran(k+31.7))*.8+.1-f; float e=dot(d,d); if(e<a){ b=a; a=e; w=kran(k+5.3); } else if(e<b) b=e; } return vec2(sqrt(b)-sqrt(a),w); }`;
const KADE_V = `layout(location=0) in vec3 q; layout(location=1) in vec4 l; layout(location=2) in vec4 n; layout(location=3) in vec4 k; uniform mat4 PV; uniform float tij; out vec3 vP; flat out vec3 vN; out vec4 vL; flat out int vD, vS; out vec3 vC;
void main(){ vP=q; vec3 m=n.xyz; m=mix(m,m-256.,step(128.,m)); vN=m/127.; vD=int(n.w+.5); vL=l; if(vD==0&&abs(q.z-.95)<.006) vP.z+=tij; if(vD==1&&abs(l.y-.93)<.006) vL.y+=tij; vC=k.rgb/255.; vS=int(k.w+.5); gl_Position=PV*vec4(vP,1.); }`;
const KADE_F = `
in vec4 vL; flat in int vD, vS; in vec3 vC; uniform mat4 PV; uniform vec4 pv; uniform float voor;
// VOOR: schuif de diepte langs de kijklijn naar de hoogte van het scheve maaiveld ervoor; alleen de ruimte tussen het water en die hoogte telt mee
void main(){ vec3 r=oog-vP; float ver=length(r), hor=length(r.xy), pix=ver*beeldpunt, g0=log2(pix*8.), k=voor<-.5?0.:.003; /* de echte diepte zonder verschuiving: anders ligt het water voor het kielzog en de schaduw van boten */ if(vD==1&&dot(r,vN)<0.) discard;
  if(voor>.5&&voor<1.5&&vD<2){ float top=ver>430.?vL.w:vL.z; if(top>vP.z) k=max(k,min(oog.z>top?(top-vP.z)/(oog.z-vP.z):1.,(ver>430.?16.:10.)/max(hor,.1))); }
  vec4 d=PV*vec4(vP+r*min(k,.85),1.); gl_FragDepth=voor>1.5?1.:clamp(d.z/d.w*.5+.5,0.,1.); if(voor<-.5||voor>1.5) return; // alleen diepte
  vec2 uv=(vP.xy-pv.xy)/pv.z; vec3 f=pv.w>.5?texture(beeld,vec2(uv.x,1.-uv.y)).rgb:vC, c=pow(f,vec3(2.2))*vec3(1.42,1.3,1.12), N=vN; float vis=.85, sp=0.; vec2 p=vec2(vL.x,vP.z);
  if(vD==0){ float e=.25, a=clamp(1.3-ver/500.,.06,1.); vec3 q=vP*vec3(.5,.5,1.); float b=fbm(q,g0); N=normalize(vec3((b-fbm(q+vec3(e,0,0),g0))*.7*a,(b-fbm(q+vec3(0,e,0),g0))*.7*a,1.)); c=c*.22+vec3(.008,.017,.018); sp=1.; vis=.85-.35*exp(vL.y*1.6)*step(.4,vL.w-vP.z); }
  else if(vD==1){ float z=vP.z-vL.y, vl=fbm(vP*vec3(.6,.6,.25),g0), t=vL.w-vP.z;
    if(vS==1){ c=ksteen(vec3(.2,.115,.075)*(.75+.5*vl),p,pix); if(t<.3&&vL.w>vL.y+.6) c=mix(vec3(.36,.345,.31)*(.8+.4*vl),vec3(.1),kvoeg(vL.x,.012,pix/.03)*.6); }
    else if(vS==2){ c=vec3(.34,.33,.3)*(.7+.6*vl); c*=1.-.45*kvoeg(vL.x/6.,.004,pix/.06); }
    else if(vS==3){ float a=fract(vL.x/1.2)*4., s=a<1.?1.:a<2.?0.:a<3.?-1.:0.; vec3 lang=vec3(-vN.y,vN.x,0.); N=normalize(vN+lang*s*.75*clamp(1.5-pix/.25,0.,1.)); c=mix(vec3(.12,.08,.06),vec3(.2,.105,.055),vl)*(a>=1.&&a<2.?.62:1.); if(t<.45) { c=vec3(.38,.37,.34)*(.8+.4*vl); N=vN; } }
    else { float a=floor(vL.x/.22); c=vec3(.13,.1,.07)*(.7+.6*kran(vec2(a,2.)))*(1.-.5*kvoeg(vL.x/.22,.07,pix/.05)); }
    float nat=smoothstep(.75,.1,z+vl*.35-.15); c=mix(c,c*.38+vec3(.006,.014,.005),nat); vis=.6; }
  else if(vD==2){ vec3 c0=c; c*=mix(1.,mix(.8,1.2,fbm(vP*2.3,g0+1.)),clamp(1.4-pix/.12,0.,1.)); STRAATJE float vl=fbm(vP*.9,g0);
    if(vS==1&&vL.y<.42) c=mix(vec3(.4,.385,.35)*(.75+.45*vl),vec3(.09),kvoeg(vL.x,.012,pix/.03)*.6); else if((vS==2||vS==3)&&vL.y<.5) c=vec3(.4,.39,.36)*(.75+.45*vl); else if(vS==4&&vL.y<.1) c=vec3(.15,.115,.08);
    if(vS==5){ vec2 s=kkei(vec2(vL.x,vL.y)*2.6); float st=1.-smoothstep(2.6,4.6,vL.y+vl*1.5-.7); c=mix(c,mix(c,vec3(.23,.225,.21),.55)*mix(mix(.35,1.,smoothstep(.02,.2,s.x))*(.6+.75*s.y),.85,clamp(pix/.3,0.,1.)),st); float w=smoothstep(.5,.05,vP.z-vL.w); c*=1.-.45*w*st; } }
  else { if(ver>420.) discard; float s=vL.x*16., i=floor(s+vL.y*(kran(vec2(floor(s),3.))-.5)*1.2), h=1.15+.95*kran(vec2(i,1.))*(.6+.5*fbm(vec3(vP.xy*.35,1.),g0)), br=mix(.5,.05,vL.y/h), a=abs(fract(s+vL.y*(kran(vec2(floor(s),3.))-.5)*1.2)-.5), dek=vL.y>h?0.:pix<.03?step(a,br):br*2.;
    if(vL.y>h-.28&&vL.y<h&&kran(vec2(i,9.))>.45) dek=max(dek,step(a,.34)); if(h13(vec3(gl_FragCoord.xy,zaad+4.))>=dek||pix>=.03&&h13(vec3(gl_FragCoord.yx,zaad))>.8) discard;
    c=mix(vec3(.34,.25,.13),vec3(.12,.17,.045),jaar.x*(1.-.6*jaar.y))*(.65+.6*kran(vec2(i,6.))); if(vL.y>h-.28) c=mix(c,vec3(.23,.16,.11),.6); vis=.25+.6*vL.y/h; }
  uit=belicht(c,N,vis,vec3(0),sp); }`;
// treden en steigers liggen vaak net onder het afgevlakte maaiveld: hun diepte schuift een stukje naar het oog
const DING_UIT = 'uniform mat4 PV; uniform vec3 oog; out vec3 vP; flat out vec3 vN; out vec3 vL; out float vH; flat out int vS; flat out vec3 vC;';
const BLOK_V = `layout(location=0) in vec4 q; layout(location=1) in vec3 n; layout(location=2) in vec4 a; layout(location=3) in vec4 b; layout(location=4) in vec2 k; ${DING_UIT}
void main(){ float y=b.y; mat2 R=mat2(cos(y),sin(y),-sin(y),cos(y)); vS=int(k.y+.5); float voet=vS<6?.3:0., r=vS==8?q.w:1.; vec2 p=vec2(q.x*(vS==6||vS==8?b.w:b.x),q.y*b.w)*r; vP=vec3(a.xy+R*p,mix(a.z,a.w,q.x+.5)+q.z*(b.z+voet)-voet);
  vN=vec3(R*n.xy,n.z); vL=vec3((q.x+.5)*b.x,p.y,q.z*(b.z+voet)-voet); vH=b.z; int c=int(k.x+.5); vC=pow(vec3(c>>10&31,c>>5&31,c&31)/31.,vec3(2.2)); gl_Position=PV*vec4(vP,1.); if(vS==7){ vec3 r=oog-vP; vec4 d=PV*vec4(vP+r*min(.8/length(r),.5),1.); gl_Position.z=d.z/d.w*gl_Position.w; } }`;
const VORM_V = `layout(location=0) in vec3 q; layout(location=1) in vec4 l; layout(location=2) in vec4 n; layout(location=3) in vec4 k; ${DING_UIT}
void main(){ vP=q; vec3 m=n.xyz; vN=mix(m,m-256.,step(128.,m))/127.; vL=vec3(l.xy,l.y); vH=l.z; vS=int(k.w+.5); vC=pow(k.rgb/255.,vec3(2.2)); gl_Position=PV*vec4(q,1.); if(vS==9||vS==12){ vec3 r=oog-vP; vec4 d=PV*vec4(vP+r*min(.8/length(r),.5),1.); gl_Position.z=d.z/d.w*gl_Position.w; } }`;
const DING_F = `
in vec3 vL; in float vH; flat in int vS; flat in vec3 vC;
void main(){ float ver=length(oog-vP), pix=ver*beeldpunt, g0=log2(pix*8.), vl=fbm(vP*1.3,g0), vis=.75, sp=0.; vec3 c=vC, N=vN; bool plat=N.z>.5; float x=abs(N.z)>.5?vL.x:vL.x, z=vL.z;
  if(vS==0){ bool st=c.r>c.b*1.45; c=plat||st&&vH-z<.07?vec3(.34,.32,.29)*(.75+.4*vl):st?ksteen(c*(.72+.4*vl),vec2(x,vP.z),pix):c*(.75+.45*vl)*(1.-.35*kvoeg(x/6.,.004,pix/.06)); } // baksteen of beton, naar de kleur
  else if(vS==1){ float p=fract(x/4.); c*=(.8+.3*vl)*(p<.04?.5:1.)*(1.-.25*kvoeg(z/.5,.05,pix/.1)); }
  else if(vS==2){ float a=floor(x/.14); c*=(.7+.5*kran(vec2(a,floor(vP.x+vP.y))))*(1.-.55*kvoeg(x/.14,.06,pix/.04)); if(fract(x/1.8)<.05) c*=.8; }
  else if(vS==3){ float w=.022, dek=z>vH-.05||abs(z-.12)<.02||fract(x/2.4)<.025?1.:0.; if(dek<.5){ float a=abs(fract(x/.12)-.5)*.12; dek=pix<w?step(a,w*.5):w/.12; } if(h13(vec3(gl_FragCoord.xy,zaad+2.))>=dek) discard; }
  else if(vS==4){ float dek=fract(x/2.6)<.025||z>vH-.03?1.:0.; if(dek<.5){ vec2 a=abs(fract(vec2(x,z)/.1)-.5)*.1; dek=pix<.005?step(min(a.x,a.y),.0025):.06; } if(h13(vec3(gl_FragCoord.xy,zaad+2.))>=dek) discard; }
  else if(vS==5){ float a=fbm(vP*3.1,g0+.5), e=.12; vec3 q=vP*3.1; N=normalize(N+vec3(a-fbm(q+vec3(e*3.,0,0),g0),a-fbm(q+vec3(0,e*3.,0),g0),a-fbm(q+vec3(0,0,e*3.),g0))*1.6*clamp(1.5-pix/.2,0.,1.)); c*=.35+1.25*a; vis=plat?.9:.35+.5*clamp(z/max(vH,.1),0.,1.); }
  else if(vS==6||vS==9){ float a=plat?fract(dot(vP.xy,vec2(.8,.6))/.16):fract(x/.2); c*=(.75+.5*vl)*(vS==9?1.-.45*smoothstep(.86,.95,a)*clamp(1.4-pix/.05,0.,1.):1.); }
  else if(vS==8) c*=.8+.6*vl;
  else if(vS==11){ if(!plat) c*=.8; else c*=.9+.2*vl; }
  else if(vS==12){ c*=(.85+.25*vl)*(plat?1.:1.-.2*kvoeg(z/1.8,.02,pix/.1)); sp=.12; }
  else if(vS==13){ vec2 s=kkei(plat?vP.xy*1.6:vec2(x,vP.z)*1.6); c*=mix(.4,1.,smoothstep(.02,.2,s.x))*(.6+.7*s.y); }
  else c*=.75+.45*vl;
  if(!plat&&vS!=5) vis*=.65+.35*clamp(z/.8,0.,1.); uit=belicht(c,N,vis,vec3(0),sp); }`;

export const maakLaag = async G => {
  const { gl } = G, L = await (await fetch(G.map + 'stad/kade/lijst.json?v=304800')).json();
  // licht, mist en schaduw precies zoals bij het maaiveld: neem het gedeelde stuk uit die shader over
  const bron = gl.getShaderSource(gl.getAttachedShaders(G.P.maaiveld.p).find(s => gl.getShaderParameter(s, gl.SHADER_TYPE) === gl.FRAGMENT_SHADER)), a0 = bron.indexOf('in vec3 vP;'), a1 = bron.indexOf('}', bron.indexOf('bool kern()')) + 1, a2 = bron.indexOf('void main'); if (a0 < 0 || a1 < 1 || a2 < 0 || !bron.includes('vec4 belicht(')) throw new Error('licht van het maaiveld niet gevonden');
  const LICHT = G.KOP + 'uniform sampler2D beeld;' + bron.slice(a0, a1) + PATROON, P = { blok: G.maak(G.KOP + BLOK_V, LICHT + DING_F), vorm: G.maak(G.KOP + VORM_V, LICHT + DING_F) };
  // de bestrating van dichtbij (stadsgrond.js) loopt door tot aan de rand van de kade; is die er niet, dan de luchtfoto
  let GR = null; const kaal = () => G.maak(G.KOP + KADE_V, LICHT + KADE_F.replace('STRAATJE', '')); P.kade = null;
  if (bron.includes('vec3 straat(vec2 u, vec3 foto_, float pix, float g0, vec2 dx, vec2 dy)')) try { const q = G.maak(G.KOP + KADE_V, G.KOP + 'uniform sampler2D beeld;' + bron.slice(a0, a2) + PATROON + KADE_F.replace('void main(){', 'void main(){ vec2 dx=dFdx(vP.xy), dy=dFdy(vP.xy);').replace('STRAATJE', 'float dicht=grondA*(1.-smoothstep(240.,420.,ver)); if(dicht>.004) c=mix(c,straat(uv,c0,pix,g0,dx,dy),dicht);')); await G.gereed(q); void q.u; GR = (await import('./stadsgrond.js?v=304800')).maakGrond({ gl, map: G.map, klein: G.klein, vuil: G.vuil, haal: G.haal, lees16: G.lees16 }); P.kade = q; } catch (e) { console.warn('stadskade zonder bestrating', e); GR = null; }
  P.kade ||= kaal(); P.vloer = G.maak(G.KOP + VLOER_V, (GR ? G.KOP + 'uniform sampler2D beeld;' + bron.slice(a0, a2) + PATROON : LICHT) + vloerF(!!GR)); await G.gereed(...Object.values(P));
  for (const [n, q] of Object.entries(P)) { G.P['stadskade_' + n] = q; G.zetLicht(q); gl.useProgram(q.p); // via G.P krijgt het programma de schaduwkaart van dichtbij; de stand van nu een keer overnemen
    for (const u in q.u) { if (['PV', 'beeld', 'grondT', 'kleurT', 'grondA'].includes(u) || !G.P.maaiveld.u[u]) continue; const v = gl.getUniform(G.P.maaiveld.p, G.P.maaiveld.u[u]), l = q.u[u]; if (v == null) continue; if (v.length === 16) gl.uniformMatrix4fv(l, false, v); else if (v.length) gl[`uniform${v.length}fv`](l, v); else if (['zonk', 'zonn', 'ruisT', 'lampT'].includes(u)) gl.uniform1i(l, v); else if (typeof v === 'number') gl.uniform1f(l, v); }
    if (q.u.beeld) gl.uniform1i(q.u.beeld, 21); if (q.u.heel) gl.uniform1f(q.u.heel, 0); }
  // ---- vormen voor de losse balken en palen ----
  const kubus = () => { const v = []; for (let k = 0; k < 3; k++) for (const t of [0, 1]) { if (k === 2 && !t) continue; const n = [0, 0, 0]; n[k] = t * 2 - 1; const h = [[0, 0], [1, 0], [1, 1], [0, 1]].map(([a, b]) => { const q = [0, 0, 0]; q[k] = t; q[(k + 1) % 3] = a; q[(k + 2) % 3] = b; return [q[0] - .5, q[1] - .5, q[2], 1, ...n]; }); for (const i of t ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2]) v.push(...h[i]); } return new Float32Array(v); };
  const rond = () => { const v = [], R = [[0, .85], [.68, .8], [.72, 1.3], [.95, 1.3], [1, 1.1]], N = 8, p = (i, [z, r]) => [cos(i / N * 6.2832) * .5, sin(i / N * 6.2832) * .5, z, r]; for (let i = 0; i < N; i++) { const a = (i + .5) / N * 6.2832, n = [cos(a), sin(a), 0]; for (let k = 0; k < 4; k++) { const h = [p(i, R[k]), p(i + 1, R[k]), p(i + 1, R[k + 1]), p(i, R[k + 1])]; for (const j of [0, 1, 2, 0, 2, 3]) v.push(...h[j], ...n); } v.push(0, 0, 1, 1, 0, 0, 1, ...p(i, R[4]), 0, 0, 1, ...p(i + 1, R[4]), 0, 0, 1); } return new Float32Array(v); };
  const [KU, RO] = [kubus(), rond()].map(d => ({ b: G.buffer(d), n: d.length / 7 }));
  const velVao = V => { if (!V.n) return null; const b = G.buffer(V.f.subarray(0, V.n * 9)), i = G.buffer(new Uint32Array(V.i), gl.ELEMENT_ARRAY_BUFFER), v = gl.createVertexArray(); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER, b); [[3, gl.FLOAT, 0], [4, gl.FLOAT, 12], [4, gl.UNSIGNED_BYTE, 28], [4, gl.UNSIGNED_BYTE, 32]].forEach(([n, t, o], k) => { gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, n, t, false, 36, o); }); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, i); gl.bindVertexArray(null); return { v, b: [b, i], n: V.i.length }; };
  const rijVao = (g, b, a, n) => { if (!n) return null; const v = gl.createVertexArray(); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER, g.b); for (const [k, m, o] of [[0, 4, 0], [1, 3, 16]]) { gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, m, gl.FLOAT, false, 28, o); } gl.bindBuffer(gl.ARRAY_BUFFER, b); for (const [k, m, o] of [[2, 4, 0], [3, 4, 16], [4, 2, 32]]) { gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, m, gl.FLOAT, false, 40, a * 40 + o); gl.vertexAttribDivisor(k, 1); } gl.bindVertexArray(null); return { v, g: g.n, n }; };
  const T = L.vak.map(([x, y, h]) => ({ x: x + 250, y: y + 250, h: h + 4, naam: `${x + 105300}_${y + 424575}`, d: null, f: null, bezig: false, mis: 0 }));
  const zonder = await fetch(G.map + 'stad/iconen/iconen.json?v=304800').then(a => a.json()).then(q => q.gebouwen.flatMap(g => g.zonder || [])).catch(() => []);
  const laad = async t => { t.bezig = true; try { const u = leesVak(await G.haal(`${G.map}stad/kade/${t.naam}.bin?v=304800`), G.lees16, G.lees32), d = { b: [] }; const houd = q => { if (q && q.b) d.b.push(...q.b); return q; };
      if (u.loop) { const { W, M, R } = maakLoop(u.loop); d.water = houd(velVao(W)); d.kade = houd(velVao(M)); d.riet = houd(velVao(R)); }
      if (u.blok) { const b = G.buffer(u.blok.d), n = u.blok.n; d.b.push(b); d.muur = rijVao(KU, b, 0, n[0] + n[1]); d.laag = rijVao(KU, b, n[0] + n[1], n[2] + n[3] + n[4] + n[5]); const q = n.slice(0, 6).reduce((a, c) => a + c, 0); d.stam = rijVao(KU, b, q, n[6] + n[7]); d.bolder = rijVao(RO, b, q + n[6] + n[7], n[8]); }
      if (u.vloer) d.vloer = houd(vloerVao(G, u.vloer));
      if (u.vorm) { d.groen = houd(velVao(maakVorm(u.vorm, s => s < 2))); d.vorm = houd(velVao(maakVorm(u.vorm, s => s >= 2, zonder))); }
      t.d = d; G.vuil(); } catch (e) { t.mis++; console.warn('stadskade', t.naam, e); } t.bezig = false; };
  const prent = async t => { t.bezig = true; try { const a = await fetch(`${G.map}stad/${t.naam}.webp?v=304800`); if (!a.ok) throw new Error('geen foto'); const b = await createImageBitmap(await a.blob()); t.f = gl.createTexture(); gl.activeTexture(gl.TEXTURE21); gl.bindTexture(gl.TEXTURE_2D, t.f); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, b); gl.generateMipmap(gl.TEXTURE_2D); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.activeTexture(gl.TEXTURE4); b.close(); G.vuil(); } catch (e) { t.mis++; console.warn('stadskade', t.naam, e); } t.bezig = false; };
  const weg = t => { if (t.d) { for (const b of t.d.b) gl.deleteBuffer(b); for (const q of Object.values(t.d)) if (q && q.v) gl.deleteVertexArray(q.v); } t.d = null; if (t.f) gl.deleteTexture(t.f); t.f = null; };
  const R = G.klein ? .45 : 1; let zaad = 0;
  const vast = (PV, oog) => { let n = 0, open = 0; const Z = [];
    for (const t of T) { t.v = hypot(max(Math.abs(t.x - oog[0]) - 250, 0), max(Math.abs(t.y - oog[1]) - 250, 0), oog[2]); if (t.bezig) open++; if (t.v > VER.kade * R * 1.3 && (t.d || t.f)) weg(t); else if (t.f && t.v > 1200) { gl.deleteTexture(t.f); t.f = null; } if (t.v < VER.kade * R) Z.push(t); }
    Z.sort((a, b) => a.v - b.v); for (const t of Z) { if (open >= 4) break; if (t.bezig || t.mis > 2) continue; if (!t.d) { open++; laad(t); } else if (!t.f && (t.d.kade || t.d.vloer) && t.v < 700 && !G.klein) { open++; prent(t); } }
    if (GR) GR.beheer(T.filter(t => t.d && (t.d.kade || t.d.vloer) || t.gr), oog);
    const S = Z.filter(t => t.d && G.inbeeld(t, PV, 380)); if (!S.length) return 0;
    const ls = G.licht(), d = G.cam.d, voet = d < .5, f = hypot(PV[1], PV[5], PV[9]), bp = 2 / (f * gl.drawingBufferHeight); zaad = (zaad + 1) % 97;
    const zet = p => { gl.useProgram(p.p); gl.uniformMatrix4fv(p.u.PV, false, PV); gl.uniform3fv(p.u.oog, oog); gl.uniform1f(p.u.beeldpunt, bp); gl.uniform1f(p.u.zaad, zaad); if (ls) gl.uniform4f(p.u.weer, ls.nat, ls.dek, ls.mist / (voet ? 1 : max(1, d / 160)), max(voet ? 2 : d * .85, min(400, .024 / ls.mist * 3))); return p; };
    const vel = q => { if (!q) return; gl.bindVertexArray(q.v); gl.drawElements(gl.TRIANGLES, q.n, gl.UNSIGNED_INT, 0); n += q.n / 3; }, rij = q => { if (!q) return; gl.bindVertexArray(q.v); gl.drawArraysInstanced(gl.TRIANGLES, 0, q.g, q.n); n += q.g / 3 * q.n; };
    let p = P.kade; gl.activeTexture(gl.TEXTURE21); const beeld = t => { gl.bindTexture(gl.TEXTURE_2D, t.f); gl.uniform4f(p.u.pv, t.x - 250, t.y - 250, 500, t.f ? 1 : 0); if (GR) { GR.bind(p, t, !!t.f); gl.activeTexture(gl.TEXTURE21); } };
    if (S.some(t => t.d.vloer)) { p = zet(P.vloer); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-1, -2); for (const t of S) if (t.d.vloer) { beeld(t); vel(t.d.vloer); } gl.disable(gl.POLYGON_OFFSET_FILL); } p = zet(P.kade); // eerst de vloer: die ligt op de rand precies op het maaiveld
    // eerst het water en de voet van de muur: die winnen van het scheve maaiveld ervoor. Daarna krijgen die plekken hun echte diepte terug (stencil), anders zakt een boot of paal dicht bij de kade weg achter dat maaiveld
    const nabij = S.filter(t => t.v < (G.klein ? 250 : 700)), ver = S.filter(t => !nabij.includes(t)), nat = L => { for (const t of L) { beeld(t); vel(t.d.water); vel(t.d.kade); } }, diep = (v, L) => { gl.uniform1f(p.u.voor, v); for (const t of L) { vel(t.d.water); vel(t.d.kade); } };
    gl.uniform1f(p.u.voor, 1); gl.depthMask(false); nat(ver); if (nabij.length) { gl.clearStencil(0); gl.clear(gl.STENCIL_BUFFER_BIT); gl.enable(gl.STENCIL_TEST); gl.stencilFunc(gl.ALWAYS, 1, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.REPLACE); nat(nabij);
      gl.depthMask(true); gl.colorMask(false, false, false, false); gl.stencilFunc(gl.EQUAL, 1, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP); gl.depthFunc(gl.ALWAYS); diep(2, nabij); gl.depthFunc(gl.LEQUAL); diep(-1, nabij); gl.colorMask(true, true, true, true); gl.disable(gl.STENCIL_TEST); }
    gl.depthMask(true); gl.depthFunc(gl.LEQUAL);
    gl.uniform1f(p.u.voor, 0); for (const t of S) { beeld(t); vel(t.d.kade); if (t.v < VER.riet * R) vel(t.d.riet); } gl.activeTexture(gl.TEXTURE4);
    const str = G.LAAG.straat; p = zet(P.vorm); for (const t of S) if (t.v < VER.vorm * R) { vel(t.d.vorm); if (str) vel(t.d.groen); }
    p = zet(P.blok); for (const t of S) { if (t.v < VER.laag * R) { rij(t.d.stam); rij(t.d.bolder); if (str) rij(t.d.laag); } if (str && t.v < VER.muur * R) rij(t.d.muur); }
    gl.bindVertexArray(null); return n; };
  return { naam: 'stadskade', vast, stand: () => ({ vakken: T.filter(t => t.d).length, fotos: T.filter(t => t.f).length, bezig: T.filter(t => t.bezig).length }) };
};
