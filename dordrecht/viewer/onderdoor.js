// De vloer onder viaducten, in bakken met keerwanden en in korte tunnels (gemaakt door bouw/onderdoor.py, getekend door stadskade.js). Het maaiveld is
// een raster van 5 m en kan geen wand of landhoofd aan; op deze plekken zakt het en ligt hier een eigen net op de juiste hoogte. In de open lucht ziet
// het er precies zo uit als de grond ernaast; onder een dek staat op de luchtfoto het dek, dus daar komt de bestrating uit de BGT.
const { hypot } = Math;
// een tegel uitlezen: hoekpunten van 20 bytes (plek, normaal, aard, legrichting, kleur, licht) en driehoeken, met de staande wanden erachter
export const leesVloer = (kop, B, lees16, lees32) => {
  const v = kop.vloer; if (!v) return null; const [X, Y, Z, K] = v.p.map(p => lees16(B, p, v.n)), b = v.b.map(p => B.subarray(p, p + v.n)), W = v.w.map(p => lees16(B, p, v.m)), S = B.subarray(v.s, v.s + v.m), n = v.n + v.m * 4, d = new DataView(new ArrayBuffer(n * 20)), I = new Uint32Array(v.t * 3 + v.m * 6), T = lees32(B, v.i, v.t * 3);
  const punt = (i, x, y, z, nx, ny, a, r, k, l) => { const o = i * 20; d.setFloat32(o, x, true); d.setFloat32(o + 4, y, true); d.setFloat32(o + 8, z, true); d.setInt8(o + 12, nx); d.setInt8(o + 13, ny); d.setUint8(o + 14, a); d.setUint8(o + 15, r); d.setUint8(o + 16, k[0]); d.setUint8(o + 17, k[1]); d.setUint8(o + 18, k[2]); d.setUint8(o + 19, l); };
  for (let i = 0; i < v.n; i++) punt(i, X[i] / 80 - 20 + kop.x, Y[i] / 80 - 20 + kop.y, Z[i] / 100 - 30, b[0][i] << 24 >> 24, b[1][i] << 24 >> 24, b[2][i], b[3][i], [(K[i] >> 11) * 255 / 31, (K[i] >> 5 & 63) * 255 / 63, (K[i] & 31) * 255 / 31], b[4][i]);
  I.set(T); for (let i = 0, o = v.n, t = T.length; i < v.m; i++, o += 4, t += 6) { const [x0, y0, x1, y1] = [0, 1, 2, 3].map(k => W[k][i] / 80 - 20 + (k & 1 ? kop.y : kop.x)), [a, c, e, f] = [4, 5, 6, 7].map(k => W[k][i] / 100 - 30), l = hypot(x1 - x0, y1 - y0) || 1, nx = -(y1 - y0) / l * 127, ny = (x1 - x0) / l * 127; // het lage vlak ligt links: daar kijkt de wand heen
    [[x0, y0, a], [x1, y1, c], [x1, y1, f], [x0, y0, e]].forEach((q, k) => punt(o + k, ...q, nx, ny, S[i], 255, [128, 126, 120], 0)); I.set([o, o + 2, o + 1, o, o + 3, o + 2], t); }
  return { d: d.buffer, n, I, vloer: v.n, wanden: v.m };
};
export const VLOER_V = `layout(location=0) in vec3 q; layout(location=1) in vec2 n; layout(location=2) in vec2 a; layout(location=3) in vec4 k; uniform mat4 PV; out vec3 vP; flat out vec3 vN; out vec2 nN; flat out int vA, vR; out vec3 vC; out float vD;
void main(){ vP=q; vN=vec3(0,0,1); nN=n; vA=int(a.x+.5); vR=int(a.y+.5); vC=k.rgb/255.; vD=k.a*.25; gl_Position=PV*vec4(q,1.); }`;
// STRAAT = de functies van grondverf.js; zonder die functies alleen de foto of een effen kleur
export const vloerF = straat => `
in vec2 nN; flat in int vA, vR; in vec3 vC; in float vD; uniform vec4 pv;
${straat ? `vec3 onderDek(int s, float h, vec3 b, float pix, float g0, vec2 dx, vec2 dy){
  float co=cos(h), si=sin(h), L=dot(b,vec3(.3,.59,.11)), wolk=korrel(vP.xy,.3,g0,7.); vec2 p=vP.xy, q=vec2(co*p.x+si*p.y,co*p.y-si*p.x), v=vec2(length(vec2(co*dx.x+si*dx.y,co*dy.x+si*dy.y)),length(vec2(co*dx.y-si*dx.x,co*dy.y-si*dy.x)))+1e-4, e; vec3 c;
  if(s==1||s==4) c=mix(b,s==4?vec3(1.5,.82,.7)*L:vec3(1.,.99,.96)*L,s==4?.55:.75)*(s==4?.86:.74)*mix(.5,1.5,korrel(p,40.,g0,1.))*mix(.92,1.08,korrel(p,3.7,g0,2.))*mix(.8,1.2,wolk);
  else if(s==2||s==7){ e=elleboog(q,v,.105,.0028); c=mix(b,vec3(1.22,.94,.8)*L,.45)*mix(.72,1.28,e.x)*(1.-.5*e.y)*mix(.82,1.18,wolk)*mix(.8,1.2,korrel(p,16.,g0,1.)); }
  else if(s==3){ e=blokken(q,v,vec2(.3),.5,.0028); c=mix(b,vec3(1.03,1.,.93)*L,.5)*mix(.86,1.14,e.x)*(1.-.45*e.y)*mix(.84,1.16,wolk)*mix(.88,1.12,korrel(p,26.,g0,1.)); }
  else if(s==15){ e=blokken(q,v,vec2(.21,.105),.5,.0028); c=b*mix(.76,1.24,e.x)*(1.-.48*e.y)*mix(.84,1.16,wolk)*mix(.86,1.14,korrel(p,24.,g0,1.)); }
  else if(s==5){ e=blokken(q,v,vec2(2.),0.,.007); c=mix(b,vec3(1.03,1.,.94)*L,.4)*mix(.94,1.06,e.x)*(1.-.55*e.y)*mix(.82,1.18,wolk)*mix(.86,1.14,korrel(p,13.,g0,1.)); }
  else if(s==14) c=b*mix(.45,1.55,smoothstep(.2,.8,korrel(p,14.,g0,1.)))*mix(.8,1.2,korrel(p,3.1,g0,2.))*mix(.85,1.15,wolk);
  else c=mix(b,vec3(1.12,1.,.78)*L*1.15,.6)*mix(.55,1.45,smoothstep(.2,.8,korrel(p,19.,g0,1.)))*mix(.75,1.25,korrel(p,2.3,g0,2.))*mix(.8,1.2,wolk); // onder een dek groeit weinig: kale grond
  return c; }` : ''}
void main(){ vec2 dx=dFdx(vP.xy), dy=dFdy(vP.xy); if(kern()) discard; float ver=length(oog-vP), pix=ver*beeldpunt, g0=log2(pix*8.), sp=0., vis=.85, vl=fbm(vP*vec3(.6,.6,.25),g0); int vlag=vA>>4&3; bool wand=vR==255;
  vec3 N=normalize(vec3(nN,wand?0.:sqrt(max(1.-dot(nN,nN),1e-4)))), eigen=pow(vC,vec3(2.2))*vec3(1.42,1.3,1.12), c=eigen;
  if(wand){ if(dot(oog-vP,N)<0.) discard; float u=dot(vP.xy,vec2(-N.y,N.x)); vis=.65; if((vA&15)==1) c=vec3(.17,.14,.09)*(.65+.7*vl); // aarden kant van een sloot
    else c=vec3(.36,.35,.32)*(.7+.55*vl)*(1.-.4*kvoeg(u/6.,.004,pix/.06))*(1.-.12*smoothstep(.55,.9,fbm(vec3(u*1.7,vP.z*.12,3.),g0))); }
  else if((vA&128)!=0){ c=vec3(.33,.32,.3)*(.75+.4*vl); }
  else if((vA&64)!=0){ float e=.25, f=clamp(1.3-ver/500.,.06,1.); vec3 q=vP*vec3(.5,.5,1.); float a=fbm(q,g0); N=normalize(vec3((a-fbm(q+vec3(e,0,0),g0))*.7*f,(a-fbm(q+vec3(0,e,0),g0))*.7*f,1.)); c=min(eigen,vec3(.12))*.22+vec3(.008,.017,.018); sp=1.; }
  else if(vlag==0){ vec2 uv=(vP.xy-pv.xy)/pv.z; if(pv.w>.5) c=pow(texture(beeld,vec2(uv.x,1.-uv.y)).rgb,vec3(2.2))*vec3(1.42,1.3,1.12); vec3 v=c*mix(1.,mix(.8,1.2,fbm(vP*2.3,g0+1.)),clamp(1.4-pix/.12,0.,1.));
    ${straat ? 'float dicht=grondA*(1.-smoothstep(240.,420.,ver)); c=dicht>.004?mix(v,straat(uv,c,pix,g0,dx,dy),dicht):v;' : 'c=v;'} }
  else ${straat ? 'c=onderDek(vA&15,float(vR)*.0490874,eigen,pix,g0,dx,dy)' : 'c=eigen*(.8+.4*vl)'};
  if(vlag==2&&(!wand||(vA&15)==0)){ float dag=exp(-vD/7.); uit=belicht(c,normalize(vec3(.001,0,1)-zon*zon.z),.05+.7*dag,c*vec3(.15,.145,.13)*(1.-.6*dag),0.); } // in een tunnel: geen zon, daglicht bij de mond, verderop lampen
  else uit=belicht(c,N,vis,vec3(0),sp); }`;
// het net naar de videokaart: geeft { v, b, n } zoals velVao in stadskade.js
export const vloerVao = (G, V) => { const { gl } = G, b = G.buffer(V.d), i = G.buffer(V.I, gl.ELEMENT_ARRAY_BUFFER), v = gl.createVertexArray(); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER, b); for (const [k, n, s, norm, o] of [[0, 3, gl.FLOAT, false, 0], [1, 2, gl.BYTE, true, 12], [2, 2, gl.UNSIGNED_BYTE, false, 14], [3, 4, gl.UNSIGNED_BYTE, false, 16]]) { gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, n, s, norm, 20, o); } gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, i); gl.bindVertexArray(null); return { v, b: [b, i], n: V.I.length }; };
