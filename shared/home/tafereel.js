// 3D-versie van het beeld bovenaan de homepage. Eigen kleine WebGL2-viewer, zonder bibliotheek.
// Begint in precies dezelfde stand als het plaatje; slepen draait, + en - zoomen, pijltjestoetsen werken ook.
// Wat stilstaat wordt één keer getekend en daarna verfijnd en bewaard; alleen wat beweegt (auto's, kraan, vliegtuig,
// vogels, rook, lichten en datastromen) komt er elk beeld opnieuw overheen.
// De muis duwt de rook opzij; een klik laat schoorstenen, kraan, verkeer, meeuwen, vliegtuig en ramen reageren.
// Wereld in meters: x naar rechts, y naar achteren, z omhoog. Het model (tafereel.bin) is gzip: lengte, JSON, gegevens.
const { sin, cos, PI, min, max, sqrt, hypot, round } = Math, klem = (v, a, b) => max(a, min(b, v));
const AZ = 22 * PI / 180, R = [cos(AZ), sin(AZ), 0], F = [-sin(AZ), cos(AZ), 0], BREED = 88, D = 130, OOG = 30, HOR = 137.5 / 2200, BOVEN = .16;
const DRAAI = [-35.4, 45, 4], ZON = [-.4356, -.726, .5324];
const maal = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; };
const schuif = (x, y, z) => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]);
const om = (as, h) => { const c = cos(h), s = sin(h); return new Float32Array(as === 'z' ? [c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1] : [1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]); };
const punt = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], norm = a => { const l = hypot(...a); return a.map(v => v / l); }, kruis = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const kijkAs = (r, u, b, p) => new Float32Array([r[0], u[0], b[0], 0, r[1], u[1], b[1], 0, r[2], u[2], b[2], 0, -punt(r, p), -punt(u, p), -punt(b, p), 1]);
const V0 = kijkAs(R, [0, 0, 1], F.map(v => -v), [R[0] * -16 + F[0] * -122, R[1] * -16 + F[1] * -122, OOG]);
const V0I = (() => { const p = [R[0] * -16 + F[0] * -122, R[1] * -16 + F[1] * -122, OOG]; return new Float32Array([...R, 0, 0, 0, 1, 0, -F[0], -F[1], 0, 0, ...p, 1]); })();

const RUIS = `
float h13(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float fbm(vec3 p, float g){ return clamp((textureLod(ruisT,p*.125,max(g,0.)).r*.62+textureLod(ruisT,p.yzx*.0437+.31,max(g-1.5,0.)).r*.38-.5)*1.3+.5,0.,1.); }`; // g: vervaging, zodat patronen in de verte niet gaan flikkeren
const KOP = '#version 300 es\nprecision highp float; precision highp int; precision highp sampler2DShadow; precision highp sampler2DArrayShadow; precision highp sampler2D; precision highp sampler3D;\n';
const VLAK_V = KOP + `layout(location=0) in vec3 q; layout(location=1) in vec3 n; layout(location=2) in uint m;
uniform mat4 PV, M; uniform vec4 los; out vec3 vP, vN; flat out int vM; invariant gl_Position;
void main(){ vP=(M*vec4(q*los.w+los.xyz,1.)).xyz; vN=mat3(M)*n; vM=int(m); gl_Position=PV*vec4(vP,1.); }`;
const BLAD_V = KOP + `layout(location=0) in vec3 q; uniform mat4 PV, M; uniform vec4 los; uniform vec2 maat; uniform int mt; out vec3 vP, vN; flat out int vM; flat out float vR; invariant gl_Position;
float h(float n){ return fract(sin(n*12.9898+4.1)*43758.5453); }
void main(){ float i=float(gl_InstanceID); vec3 p=q*los.w+los.xyz, a=normalize(vec3(h(i)-.5,h(i+.31)-.5,(h(i+.57)-.5)*(1.-maat.y))+1e-4), b=normalize(cross(a,vec3(h(i+.11)-.5,h(i+.23)-.5,h(i+.41)-.5)+1e-3));
  int k=gl_VertexID; float s=maat.x*(.6+.7*h(i+.77)); vec2 e=k==0||k==3?vec2(-1,0):k==1?vec2(0,.55):k==2||k==4?vec2(1,0):vec2(0,-.55);
  p+=(a*e.x+b*e.y)*s; vP=(M*vec4(p,1.)).xyz; vec3 mid=los.xyz+los.w*32767.*vec3(1.,1.,.8); vec3 u=maat.y<-1.?vec3(0,0,1):normalize(p-vec3(mid.xy,min(mid.z,p.z+.5)));
  vN=normalize(mat3(M)*(u+cross(a,b)*.45)); vM=mt; vR=h(i+.91); gl_Position=PV*vec4(vP,1.); }`;
const DIEP_F = KOP + 'void main(){}';
const licht = (LAGEN, blad) => KOP + `in vec3 vP, vN; flat in int vM; ${blad ? 'flat in float vR;' : ''} out vec4 uit;
uniform sampler2D mat; uniform sampler2DShadow zonk; uniform sampler2DArrayShadow hemel; uniform mat4 ZM, HM[${LAGEN}]; uniform vec3 oog, zon, HD[${LAGEN}]; uniform float tijd, dekking, zaad, beeldpunt; uniform sampler3D ruisT;
${RUIS}
vec3 agx(vec3 v){ v=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104)*v;
  v=clamp((log2(max(v,1e-10))+12.47393)/16.5,0.,1.); vec3 a=v*v, b=a*a; v=15.5*b*a-40.14*b*v+31.96*b-6.868*a*v+.4298*a+.1191*v-.00232;
  v=pow(max(v,0.),vec3(1.16)); float l=dot(v,vec3(.2126,.7152,.0722)); v=l+(v-l)*1.03;
  return clamp(mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116)*v,0.,1.); }
vec3 lucht(vec3 d){ float h=clamp(d.z,0.,1.); vec3 c=mix(vec3(.62,.34,.16),vec3(.16,.2,.3),smoothstep(0.,.45,h)); return c*.7; }
void main(){
  vec4 A=texelFetch(mat,ivec2(0,vM),0), B=texelFetch(mat,ivec2(1,vM),0), C=texelFetch(mat,ivec2(2,vM),0); int soort=int(B.x+.5);
  vec3 V=normalize(oog-vP), N, G=normalize(cross(dFdx(vP),dFdy(vP))); if(dot(G,V)<0.) G=-G; N=dot(vN,vN)>.1?normalize(vN):G; ${blad ? '' : 'if(dot(N,G)<0.) N=-N;'}
  vec3 c=pow(A.rgb,vec3(2.2)), gloei=vec3(0); float ruw=A.a, al=B.w, afst=length(oog-vP), fijn=clamp(1.3-afst/140.,.12,1.), pix=afst*beeldpunt, g0=log2(pix*8.);
  float ver=dot(vP.xy,vec2(-.3746,.9272));
  if(soort==10){ float r=length(vP.xy-vec2(-35.,45.)); al*=smoothstep(B.y,B.z,ver)*(1.-smoothstep(150.,640.,r)); uit=vec4(agx(c*C.x*1.46)*al,al)*dekking; return; }
  if(C.z>0.) al*=1.-smoothstep(C.y,C.z,ver);
  vec3 t=normalize(abs(N.z)>.95?vec3(1,0,0):vec3(-N.y,N.x,0)); vec2 uv=vec2(dot(vP,t),vP.z);
  ${blad ? 'c=mix(c*.6,min(c*2.3,vec3(1)),vR);' : `
  if(soort==1){ if(abs(N.z)<.9){ float rij=floor(uv.y/.09); vec2 s=vec2(uv.x/.3+mod(rij,2.)*.5,uv.y/.09); vec2 f=fract(s); float w=pix/.09, v=1.-smoothstep(.0,.09+w,min(f.y,1.-f.y)); v=max(v,1.-smoothstep(0.,.03+pix/.3,min(f.x,1.-f.x)));
      float k=h13(vec3(floor(s),1.)), zicht=clamp(1.4-w*1.6,0.,1.); c*=mix(1.,mix(.72,1.3,k),zicht); c=mix(c,c*1.1+.07,v*.65*zicht); } c*=mix(.68,1.16,smoothstep(.3,.7,fbm(vP*.9,g0))); }
  else if(soort==2||soort==6){ float n=fbm(vP*(soort==2?4.:5.)*max(B.y,.15),g0+2.2); c*=mix(1.,mix(soort==2?.62:.75,soort==2?1.25:1.2,smoothstep(.3,.7,n)),fijn); }
  else if(soort==3||soort==4){ float n=fbm(vP*(soort==3?vec3(.8,.8,5.)*1.6*B.y:vec3(1.1,1.1,9.)*B.y),g0+2.); bool hout=soort==4&&B.y!=1.; c*=mix(1.,mix(soort==3?.68:hout?.78:.45,soort==3?1.28:hout?1.18:1.6,smoothstep(.3,.7,n)),hout?fijn:1.); }
  else if(soort==5){ c*=mix(.6,1.45,smoothstep(.3,.7,fbm(vP*1.2*B.y,g0+.3))); }
  else if(soort==7){ float s=uv.x/(.3*B.y); float g=abs(fract(s)-.5)*2.; float z=clamp(1.2-pix/(.3*B.y)*2.,0.,1.); c*=mix(1.,mix(.62,1.14,smoothstep(.2,.8,g)),z); }
  else if(soort==9){ vec3 d=normalize(cross(N,t)); vec2 s=vec2(dot(vP,t)/.26,dot(vP,d)/.32); float z=clamp(1.3-pix/.32*1.5,0.,1.); c*=mix(1.,mix(.66,1.18,.5+.5*sin(s.x*6.283))*mix(.7,1.08,fract(-s.y)),z)*mix(.75,1.3,fbm(vP*2.,g0+1.)); }
  else if(soort==8){ vec3 q=vP-N*.02, cel=floor(q/vec3(1.9,1.9,3.05)); float k=h13(cel+7.3); if(k>1.-B.y){ float s=mix(.35,1.,(k-1.+B.y)/B.y)*mix(.35,1.15,smoothstep(.35,.65,fbm(q*vec3(1.1,1.1,.8)+3.,g0)))*mix(.4,2.,smoothstep(.7,2.9,mod(q.z,3.05))); gloei=vec3(1.,.5,.13)*s*1.15; } }`}
  if(soort==11){ float e=.25; vec3 w=vP*vec3(.35,.8,1.); float a=fbm(w,g0); N=normalize(vec3((a-fbm(w+vec3(e,0,0),g0))*.8*fijn,(a-fbm(w+vec3(0,e,0),g0))*.8*fijn,1.)); ruw=.1; }
  // zon met zachte schaduwrand en licht van de hemel uit meerdere richtingen
  vec4 zp=ZM*vec4(vP+G*.09+zon*.04,1.); float zl=0.; vec2 px=vec2(1./float(textureSize(zonk,0).x)); float dr=h13(vec3(gl_FragCoord.xy,3.+zaad))*6.283;
  if(all(greaterThan(zp.xyz,vec3(.002)))&&all(lessThan(zp.xyz,vec3(.998)))){ for(int i=0;i<4;i++){ float a=dr+float(i)*2.4, r=sqrt((float(i)+.5)/4.)*1.9; zl+=textureLod(zonk,vec3(zp.xy+vec2(cos(a),sin(a))*r*px,zp.z),0.); } zl*=.25; } else zl=1.;
  float nl=dot(N,zon); vec3 L=vec3(4.2,3.36,2.44)*max(nl,0.)*zl/3.1416; float som=.001, vis=0.; vec3 hl=vec3(0);
  for(int k_=0;k_<${LAGEN / 4};k_++){ int i=k_*4+int(zaad)%4; float w=max(dot(N,HD[i]),0.); if(w>0.){ vec4 p=HM[i]*vec4(vP+G*.3+HD[i]*.12,1.); vec2 j=(vec2(h13(vec3(gl_FragCoord.xy,float(i)+zaad)),h13(vec3(gl_FragCoord.yx,float(i)+.5+zaad)))-.5)*2.2/float(textureSize(hemel,0).x);
    float s=all(greaterThan(p.xyz,vec3(.001)))&&all(lessThan(p.xyz,vec3(.999)))?textureGrad(hemel,vec4(p.xy+j,float(i),p.z),vec2(0),vec2(0)):1.; vis+=w*s; } som+=w; }
  vis/=som; L+=vec3(.231,.275,.374)*(vis*.85+.15)*(.75+.25*N.z)+vec3(.2,.15,.1)*(.62-.38*N.z)*(.45+.55*vis);
  for(int i=0;i<5;i++){ vec3 d=vec3(-36.4,5.+float(i)*12.,5.2)-vP; float r=dot(d,d); if(r<220.) L+=vec3(6.6,4.5,2.3)*max(dot(N,d)/sqrt(r),0.)/max(r,.6)*(1.-r/220.); }
  ${blad ? 'L+=vec3(4.2,3.36,2.44)*max(-nl,0.)*zl*.14;' : ''}
  vec3 H=normalize(V+zon), T=reflect(-V,N); float fr=pow(1.-max(dot(N,V),0.),5.), gl=1.-ruw, f0=mix(.04,.6,B.z);
  vec3 kl=c*L*(1.-B.z*.45); float macht=exp2(2.+gl*9.); vec3 sp=vec3(4.2,3.36,2.44)*zl*max(nl,0.)*pow(max(dot(N,H),0.),macht)*(macht+8.)/25.*(f0+(1.-f0)*fr)*gl; sp=min(sp,vec3(3.));
  vec3 refl=lucht(T)*(f0+(1.-f0)*fr)*gl*gl*mix(vec3(1),c*2.,B.z)*(soort==8?1.6:1.);
  if(soort==11) refl*=1.6;
  vec3 k=kl+sp+refl*(.35+.65*vis)+gloei+c*C.x;
  uit=vec4(agx(k*1.46),1.)*al*dekking; }`;
const ROOK_V = KOP + `uniform mat4 PV; uniform vec3 c, rx, ry; uniform vec2 s; out vec2 uv; void main(){ vec2 e=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; uv=e; gl_Position=PV*vec4(c+rx*e.x*s.x+ry*e.y*s.y,1.); }`;
// soort 0 rook, 1 lichtpunt, 2 schaduwvlek
const ROOK_F = KOP + `in vec2 uv; uniform vec3 kl; uniform float dek, z; uniform int soort; uniform sampler3D ruisT; out vec4 uit; ${RUIS}
void main(){ float l=length(uv); if(soort==1){ float g=max(1.-l,0.); uit=vec4(kl*(pow(g,6.)*1.4+pow(g,2.)*.32)*dek,0.); return; } if(soort==2){ uit=vec4(0,0,0,(1.-smoothstep(.35,1.,l))*dek); return; }
  float d=z*.6; vec2 q=mat2(cos(d),sin(d),-sin(d),cos(d))*uv; float n=fbm(vec3(q*1.25,z),0.), m=fbm(vec3(q*3.1+7.,z*1.6),0.); float a=(1.-smoothstep(.15,1.,l+(m-.5)*.5))*smoothstep(.22,.6,n*.72+m*.28)*dek; uit=vec4(kl*(.7+.32*uv.y+(n-.5)*.7+(m-.5)*.5)*a,a); }`;
// ramen die aan- en uitgaan en glinsteringen op het water, bovenop het bewaarde beeld
const GLOEI_F = KOP + `in vec3 vP, vN; flat in int vM; out vec4 uit; uniform sampler2D mat; uniform sampler3D ruisT; uniform vec3 oog; uniform vec4 golf; uniform float tijd; ${RUIS}
void main(){ vec4 B=texelFetch(mat,ivec2(1,vM),0); vec3 V=normalize(oog-vP);
  if(B.x>10.5){ vec3 w=vP*vec3(1.6,3.8,1.); float n=fbm(w+vec3(tijd*.1,tijd*.5,tijd*.35),0.)*fbm(w*1.6-vec3(tijd*.3,tijd*.14,0),0.)*4.; uit=vec4(vec3(1.,.72,.42)*smoothstep(1.35,2.1,n)*.26*clamp(1.7-length(oog-vP)/170.,.15,1.),0.); return; }
  vec3 N=normalize(cross(dFdx(vP),dFdy(vP))); if(dot(N,V)<0.) N=-N; vec3 q=vP-N*.02, cel=floor(q/vec3(1.9,1.9,3.05)); float k=h13(cel+7.3), h=h13(cel+2.1), s=sin(tijd*(.1+.12*h)+h*50.);
  float g=golf.w*(1.-smoothstep(golf.z*.8,golf.z,distance(gl_FragCoord.xy,golf.xy))); vec3 vl=vec3(1.,.67,.3)*(.45+.4*smoothstep(.7,2.9,mod(q.z,3.05))); if(g>.01){ uit=vec4(vl*g*(.45+.75*k),0.); return; }
  if(h>.45){ uit=vec4(0); return; } float a=smoothstep(.72,.76,s); if(k>1.-B.y) uit=vec4(.004,.006,.009,1.)*a*.86; else uit=vec4(vec3(1.,.67,.3)*(.45+.4*smoothstep(.7,2.9,mod(q.z,3.05)))*a,0.); }`;
// datastromen: een kromme met lichtkoppen die erlangs schieten
const STROOM_V = KOP + `uniform mat4 PV; uniform vec3 p[4]; uniform vec2 scherm; uniform float dikte, tekst; out float t; out float d; out float vrij;
vec3 b(float t){ float s=1.-t; return s*s*s*p[0]+3.*s*s*t*p[1]+3.*s*t*t*p[2]+t*t*t*p[3]; }
void main(){ t=float(gl_VertexID>>1)/80.; d=float(gl_VertexID&1)*2.-1.; vec4 a=PV*vec4(b(t),1.), c=PV*vec4(b(t+.004),1.); vec2 r=(c.xy/max(c.w,.1)-a.xy/max(a.w,.1))*scherm; r=normalize(r+1e-5); float w=dikte*clamp(130./max(a.w,8.),.55,3.); a.xy+=vec2(-r.y,r.x)*d*w/scherm*2.*a.w; if(a.w<5.) a=vec4(0,0,2,1); vec2 q=a.xy/a.w; vrij=1.-tekst*(1.-smoothstep(-.02,.2,q.x))*smoothstep(-.12,.06,q.y); gl_Position=a; }`;
const STROOM_F = KOP + `in float t, d, vrij; uniform vec3 kl; uniform vec4 loop; out vec4 uit;
void main(){ float rand=1.-abs(d), f=fract(t*loop.y-loop.x+loop.z), kop=pow(f,14.)+pow(f,3.)*.16, eind=smoothstep(0.,.06,t)*smoothstep(1.,.94,t); float bits=step(.35,fract(t*loop.y*26.-loop.x*9.));
  uit=vec4((kl*(.17+kop*(1.+.6*bits))+vec3(1.,.93,.8)*pow(f,60.)*1.1)*smoothstep(0.,.8,rand)*eind*loop.w*vrij,0.); }`;
const DEK_V = KOP + `out vec2 uv; void main(){ uv=vec2(gl_VertexID&1,gl_VertexID>>1)*2.; gl_Position=vec4(uv*2.-1.,0.,1.); }`;
const KOPIE_F = KOP + `in vec2 uv; uniform sampler2D beeld; uniform float dek; uniform vec2 deel; out vec4 uit; void main(){ uit=texture(beeld,uv*deel)*dek; }`;
// randen gladstrijken (FXAA)
const GLAD_F = KOP + `in vec2 uv; uniform sampler2D beeld; uniform vec2 px, deel; out vec4 uit; float L(vec4 c){ return dot(c.rgb,vec3(.3,.59,.11))+c.a*.25; }
void main(){ vec2 u=uv*deel, m_=deel-px; vec4 m=texture(beeld,u); float a=L(texture(beeld,min(u+px*vec2(-1,-1),m_))), b=L(texture(beeld,min(u+px*vec2(1,-1),m_))), c=L(texture(beeld,min(u+px*vec2(-1,1),m_))), e=L(texture(beeld,min(u+px,m_))), l=L(m), lo=min(l,min(min(a,b),min(c,e))), hi=max(l,max(max(a,b),max(c,e)));
  if(hi-lo<.06){ uit=m; return; } vec2 r=vec2(-((a+b)-(c+e)),(a+c)-(b+e)); r=clamp(r/(min(abs(r.x),abs(r.y))+max((a+b+c+e)*.03,.008)),-6.,6.)*px;
  vec4 s=.5*(texture(beeld,u-r/6.)+texture(beeld,u+r/6.)), w=s*.5+.25*(texture(beeld,u-r*.5)+texture(beeld,u+r*.5)); float lw=L(w); uit=lw<lo||lw>hi?s:w; }`;

export async function start(doek, { bestand, beeld, labels, klaar, bezig }) {
  const gl = doek.getContext('webgl2', { antialias: false, alpha: true, premultipliedAlpha: true, powerPreference: 'high-performance' });
  if (!gl) throw new Error('geen WebGL2');
  const klein = matchMedia('(max-width:900px),(pointer:coarse)').matches, LAGEN = klein ? 8 : 16, ZK = min(klein ? 2048 : 4096, gl.getParameter(gl.MAX_TEXTURE_SIZE)), HK = klein ? 512 : 1024;
  const tijden = [], stip = n => tijden.push(n + ' ' + round(performance.now())); stip('begin');
  const antwoord = await fetch(bestand); if (!antwoord.ok) throw new Error('model niet geladen');
  const buf = await new Response(antwoord.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  stip('model binnen'); const jl = new DataView(buf).getUint32(0, true), kop = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, jl))), B = new Uint8Array(buf, 4 + jl);
  const lees16 = (p, n, v) => { const o = new Uint16Array(n); let a = 0; for (let i = 0; i < n; i++) { const x = B[p + i] | B[p + n + i] << 8; a = v ? a + (x >> 1 ^ -(x & 1)) & 65535 : x; o[i] = a; } return o; };
  const lees32 = (p, n) => { const o = new Uint32Array(n); let a = 0; for (let i = 0; i < n; i++) { const x = (B[p + i] | B[p + n + i] << 8 | B[p + 2 * n + i] << 16 | B[p + 3 * n + i] << 24) >>> 0; a += x >>> 1 ^ -(x & 1); o[i] = a; } return o; };
  const maak = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); gl.attachShader(p, o); p['s' + t] = o; } gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p) + gl.getShaderInfoLog(p['s' + gl.VERTEX_SHADER]) + gl.getShaderInfoLog(p['s' + gl.FRAGMENT_SHADER]));
    const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n.replace('[0]', '')] = gl.getUniformLocation(p, n); } return { p, u }; };
  const P = { vlak: maak(VLAK_V, licht(LAGEN)), blad: maak(BLAD_V, licht(LAGEN, true)), vd: maak(VLAK_V, DIEP_F), bd: maak(BLAD_V, DIEP_F), rook: maak(ROOK_V, ROOK_F), gloei: maak(VLAK_V, GLOEI_F), stroom: maak(STROOM_V, STROOM_F), kopie: maak(DEK_V, KOPIE_F), glad: maak(DEK_V, GLAD_F) };
  stip('programma’s'); // vlakken
  const groep = {};
  for (const [naam, g] of Object.entries(kop.groep)) {
    const x = g.p.map(p => lees16(p, g.n, true)), m = lees16(g.m, g.n, true), d = new DataView(new ArrayBuffer(g.n * 12));
    for (let i = 0, o = 0; i < g.n; i++, o += 12) { for (let k = 0; k < 3; k++) { d.setUint16(o + 2 * k, x[k][i], true); d.setUint8(o + 8 + k, B[g.no[k] + i]); } d.setUint16(o + 6, m[i], true); }
    const vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, d.buffer, gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, false, 12, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.BYTE, true, 12, 8); gl.enableVertexAttribArray(2); gl.vertexAttribIPointer(2, 1, gl.UNSIGNED_SHORT, 12, 6);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, lees32(g.i, g.t), gl.STATIC_DRAW); groep[naam] = { vao, t: g.t, los: [...g.lo, g.s] };
  }
  // blaadjes: elk punt wordt een vierhoekje
  const blad = kop.blad.map(b => { const x = b.p.map(p => lees16(p, b.n)), a = new Uint16Array(b.n * 4); for (let i = 0; i < b.n; i++) for (let k = 0; k < 3; k++) a[i * 4 + k] = x[k][i]; const vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, a, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, false, 8, 0); gl.vertexAttribDivisor(0, 1); return { vao, n: klein ? b.n >> 1 : b.n, los: [...b.lo, b.s], maat: [b.maat * (klein ? 1.32 : 1), b.plat] }; });
  const boom = kop.boom.map(([w, m, ...q]) => ({ b: blad[w], m, M: new Float32Array([q[0], q[4], q[8], 0, q[1], q[5], q[9], 0, q[2], q[6], q[10], 0, q[3], q[7], q[11], 1]) }));
  const SOORT = { steen: 1, korrel: 2, klei: 3, veen: 4, gras: 5, asfalt: 6, ribbel: 7, glas: 8, pan: 9, kaart: 10 }, mt = new Float32Array(kop.mat.length * 12);
  kop.mat.forEach((m, i) => mt.set([...m.k, m.r, m.n === 'havenwater' ? 11 : SOORT[m.s] || 0, m.h, m.m, m.n === 'k_pand' ? .6 : m.a, m.l, ...(m.f || [0, 0]), 0], i * 12));
  const tex = (eenheid, soort) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + eenheid); gl.bindTexture(soort, t); return t; };
  tex(0, gl.TEXTURE_2D); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, 3, kop.mat.length, 0, gl.RGBA, gl.FLOAT, mt); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
  // ruis als driedimensionaal plaatje, naadloos herhaald
  { const n = 64, w = new Uint8Array(n * n * n), roosters = [8, 16, 32].map(c => { const g = new Float32Array(c * c * c); let z = c * 7919; for (let i = 0; i < g.length; i++) { z = Math.imul(z ^ z >>> 15, 2246822519) + 0x9e3779b9 | 0; g[i] = (z >>> 0) / 4294967296; } return [c, g]; }), g_ = [.58, .28, .14];
    for (let z = 0, i = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++, i++) { let s = 0; for (let k = 0; k < 3; k++) { const [c, g] = roosters[k], q = c / n, X = x * q, Y = y * q, Z = z * q, a = X | 0, b = Y | 0, d = Z | 0, v = f => f * f * (3 - 2 * f), u = v(X - a), p = v(Y - b), o = v(Z - d), a1 = (a + 1) % c, b1 = (b + 1) % c * c, d1 = (d + 1) % c * c * c, b0 = b * c, d0 = d * c * c, m = (e, f, h) => e + (f - e) * h;
      s += g_[k] * m(m(m(g[a + b0 + d0], g[a1 + b0 + d0], u), m(g[a + b1 + d0], g[a1 + b1 + d0], u), p), m(m(g[a + b0 + d1], g[a1 + b0 + d1], u), m(g[a + b1 + d1], g[a1 + b1 + d1], u), p), o); } w[i] = s * 255; }
    tex(3, gl.TEXTURE_3D); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage3D(gl.TEXTURE_3D, 0, gl.R8, n, n, n, 0, gl.RED, gl.UNSIGNED_BYTE, w); gl.generateMipmap(gl.TEXTURE_3D); gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); }
  const zet = s => { gl.texParameteri(s, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(s, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(s, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(s, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texParameteri(s, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(s, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL); };
  const zonT = tex(1, gl.TEXTURE_2D); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, ZK, ZK); zet(gl.TEXTURE_2D);
  const hemT = tex(2, gl.TEXTURE_2D_ARRAY); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 1, gl.DEPTH_COMPONENT16, HK, HK, LAGEN); zet(gl.TEXTURE_2D_ARRAY);
  const zonM = (d, r) => { const x = norm(kruis(Math.abs(d[2]) > .95 ? [0, 1, 0] : [0, 0, 1], d)), y = kruis(d, x), V = kijkAs(x, y, d, [-38, 58, 10]); return maal(new Float32Array([1 / r, 0, 0, 0, 0, 1 / r, 0, 0, 0, 0, -1 / (r * 1.3), 0, 0, 0, 0, 1]), V); };
  const STIL = schuif(0, 0, 0), HALF = new Float32Array([.5, 0, 0, 0, 0, .5, 0, 0, 0, 0, .5, 0, .5, .5, .5, 1]);
  const HD = [...Array(LAGEN)].map((_, i) => { const z = sqrt(.03 + .94 * (i + .5) / LAGEN), a = i * 2.39996 + .4, r = sqrt(1 - z * z); return [r * cos(a), r * sin(a), z]; });
  const ZW = zonM(ZON, 104), HW = HD.map(d => zonM(d, 118)), HMs = new Float32Array(LAGEN * 16); HW.forEach((m, i) => HMs.set(maal(HALF, m), i * 16));
  const teken = (prog, blade, PV, welke, deel = 1) => {
    gl.useProgram(prog.p); gl.uniformMatrix4fv(prog.u.PV, false, PV); gl.uniformMatrix4fv(prog.u.M, false, STIL);
    for (const n of welke) { const g = groep[n]; gl.uniform4fv(prog.u.los, g.los); gl.bindVertexArray(g.vao); gl.drawElements(gl.TRIANGLES, g.t, gl.UNSIGNED_INT, 0); }
    if (!blade) return; gl.useProgram(blade.p); gl.uniformMatrix4fv(blade.u.PV, false, PV);
    for (const b of boom) { gl.uniformMatrix4fv(blade.u.M, false, b.M); gl.uniform4fv(blade.u.los, b.b.los); gl.uniform2f(blade.u.maat, b.b.maat[0] / sqrt(deel), b.b.maat[1]); if (blade.u.mt) gl.uniform1i(blade.u.mt, b.m); gl.bindVertexArray(b.b.vao); gl.drawArraysInstanced(gl.TRIANGLES, 0, 6, b.b.n * deel | 0); }
  };
  stip('gegevens'); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
  const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 2);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, zonT, 0); gl.viewport(0, 0, ZK, ZK); gl.clear(gl.DEPTH_BUFFER_BIT); teken(P.vd, P.bd, ZW, ['dicht']);
  const adem = () => new Promise(r => setTimeout(r, 0));
  for (const [i, m] of HW.entries()) { await adem(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, hemT, 0, i); gl.viewport(0, 0, HK, HK); gl.clear(gl.DEPTH_BUFFER_BIT); teken(P.vd, P.bd, m, ['dicht'], .2); }
  gl.disable(gl.POLYGON_OFFSET_FILL); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  for (const q of Object.values(P)) { gl.useProgram(q.p); if (q.u.ruisT) gl.uniform1i(q.u.ruisT, 3); if (q.u.beeld) gl.uniform1i(q.u.beeld, 4); if (q.u.mat) gl.uniform1i(q.u.mat, 0); }
  for (const q of [P.vlak, P.blad]) { gl.useProgram(q.p); gl.uniform1i(q.u.mat, 0); gl.uniform1i(q.u.zonk, 1); gl.uniform1i(q.u.hemel, 2); gl.uniformMatrix4fv(q.u.ZM, false, maal(HALF, ZW)); gl.uniformMatrix4fv(q.u.HM, false, HMs); gl.uniform3fv(q.u.HD, HD.flat()); gl.uniform3fv(q.u.zon, ZON); gl.uniform1f(q.u.dekking, 1); }
  gl.finish(); stip('schaduw'); // stand: draaiing, helling en afstand; doel en huidige waarde
  const S = { a: 0, h: 0, z: 0 }, T = { a: 0, h: 0, z: 0 }, HM_ = 62 * PI / 180, rustig = matchMedia('(prefers-reduced-motion:reduce)').matches;
  let W = 0, H = 0, vuil = true, zicht = true, vorige = 0, eerste = true, duur = .02, fijnheid = 1, stap = 0, strook = 0, stroken = 1, klok = 0;
  const VERFIJN = klein ? 8 : 16, zweef = gl.getExtension('EXT_color_buffer_float'), vol = Object.entries(groep).filter(([n]) => n.startsWith('los_')).map(([n, g]) => ({ n: n.slice(4), g, p: kop.los[n.slice(4)] }));
  // doelen: S = stilstaande scène, A = verfijnd gemiddelde, B = beeld met bewegende delen
  const doel = {}; const maakDoel = (naam, diepte, form) => { const d = doel[naam] ||= { f: gl.createFramebuffer(), t: gl.createTexture(), r: diepte ? gl.createRenderbuffer() : null }; gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, d.t); gl.texImage2D(gl.TEXTURE_2D, 0, form ? gl.RGBA16F : gl.RGBA8, W, H, 0, gl.RGBA, form ? gl.HALF_FLOAT : gl.UNSIGNED_BYTE, null); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
    gl.bindFramebuffer(gl.FRAMEBUFFER, d.f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, d.t, 0); if (d.r) { gl.bindRenderbuffer(gl.RENDERBUFFER, d.r); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, W, H); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, d.r); } };
  const kijk = () => { // eerst om het draaipunt draaien, dan kantelen om de as van het scherm, dan dichterbij
    const c = [DRAAI[0] * V0[0] + DRAAI[1] * V0[4] + DRAAI[2] * V0[8] + V0[12], DRAAI[0] * V0[1] + DRAAI[1] * V0[5] + DRAAI[2] * V0[9] + V0[13], DRAAI[0] * V0[2] + DRAAI[1] * V0[6] + DRAAI[2] * V0[10] + V0[14]];
    const los = new Float32Array(V0); los[12] = los[13] = los[14] = 0; return maal(schuif(c[0], c[1], c[2] + S.z - 48 * (1 - cos(S.a))), maal(om('x', S.h), maal(los, maal(om('z', S.a), schuif(-DRAAI[0], -DRAAI[1], -DRAAI[2]))))); };
  const maten = () => { const r = doek.getBoundingClientRect(), d = min(devicePixelRatio || 1, 2, (klein ? 1500 : 2100) / r.width), w = round(r.width * d), h = round(r.height * d); if (!w || (w === W && h === H)) return; W = doek.width = w; H = doek.height = h; maakDoel('S', true); maakDoel('A', true, zweef); maakDoel('B', true); vuil = true; };
  new ResizeObserver(maten).observe(doek); new IntersectionObserver(e => { zicht = e[e.length - 1].isIntersecting; }).observe(doek);
  const lab = labels ? [...labels.children].map(e => [e, e.style.transform || '']) : [];
  const blok = (p, M) => maal(M, schuif(-p[0], -p[1], -p[2])), zacht = v => { v = klem(v, 0, 1); return v * v * (3 - 2 * v); }, rond = (v, a, b) => a + ((v - a) % (b - a) + (b - a)) % (b - a);
  const schaal = z => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, z, 0, 0, 0, 0, 1]);
  const kraanP = kop.los.kraan, fietsers = vol.filter(v => v.n.startsWith('fietser')), autos = vol.filter(v => v.n.startsWith('auto')).flatMap(v => [[v, 0], [v, 60]]);
  // reacties: extra tijd per onderdeel, laatste klik en de (vertraagde) plek van de muis, van -1 tot 1
  const extra = { weg: 0, kraan: 0, vlieg: 0, stroom: 0 }, haast = { weg: 0, kraan: 0, stroom: 0, vlieg: 0 }, stoot = kop.rook.map(() => -99), muis = { x: 0, y: 0, nx: 0, ny: 0, vx: 0, aan: 0, in: false }; let schrik = -99, golf = [0, 0, -99], laatste = null, onder = null;
  const scherm = (PV, p) => { const w = PV[3] * p[0] + PV[7] * p[1] + PV[11] * p[2] + PV[15]; return [(PV[0] * p[0] + PV[4] * p[1] + PV[8] * p[2] + PV[12]) / w, (PV[1] * p[0] + PV[5] * p[1] + PV[9] * p[2] + PV[13]) / w, w]; };
  // wat ligt er onder de muis?
  function raak(x, y) {
    if (!laatste) return null; const { PV, los, f, vh } = laatste, op = []; let best = null, min_ = 1;
    kop.rook.forEach(([p, r0], j) => { const ver = p[1] > 300; for (const z of ver ? [0, 12, 24] : [0, 5, 10]) op.push({ n: 'rook', j, c: [p[0], p[1], p[2] - z], r: ver ? 15 : 3.2 }); });
    for (const l of los) { if (l.auto && l.dek > .5) op.push({ n: 'weg', c: [l.x, l.y + 2.1, .8], r: 3 }); if (l.v.n === 'last') { const M = l.M; op.push({ n: 'kraan', c: [M[12], M[13], M[14]], r: 5 }); } if (l.vlieg) op.push({ n: 'vlieg', c: l.vlieg, r: 22 }); }
    for (const z of [0, 7, 14]) op.push({ n: 'kraan', c: [kraanP[0], kraanP[1], kraanP[2] - z], r: 4 }); op.push({ n: 'meeuw', c: [13.4, 11.4, 2.3], r: 3.2 });
    for (const o of op) { const q = scherm(PV, o.c); if (q[2] < 5) continue; const d = hypot(q[0] - x, (q[1] - y) / vh) / max(o.r * f / q[2], .012); if (d < min_) { min_ = d; best = o; } } return best;
  }
  function tik(x, y) {
    if (rustig || !laatste) return; const alles = x === undefined, o = alles ? null : raak(x, y), n = o && o.n; golf = [alles ? 0 : x, alles ? 0 : y, klok]; haast.stroom = 1.6;
    if (alles) { stoot.fill(klok); haast.weg = haast.kraan = 4; schrik = klok; return; }
    if (n === 'rook') stoot[o.j] = klok; else if (n === 'weg') haast.weg = 3.5; else if (n === 'kraan') haast.kraan = 5; else if (n === 'meeuw' && klok - schrik > 7) schrik = klok;
    else if (!n) { const px = new Uint8Array(4); gl.bindFramebuffer(gl.FRAMEBUFFER, doel.B.f); gl.readPixels(round((x + 1) / 2 * laatste.w), round((y + 1) / 2 * laatste.h), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      if (px[3] < 60 && !laatste.los.some(l => l.vlieg)) { klok = max(klok, 4.1); extra.vlieg = 7.4 - (klok - 4) % 46; haast.vlieg = 3; } } // lucht: daar komt een vliegtuig aan
  }
  // waar alles is op tijdstip t (seconden); op t = 0 staat alles zoals op het plaatje
  function plaatsen(t) {
    const uit = [], f = fietsers.map(v => { const op = v.p[0] > -33.4, y = rond(v.p[1] + (op ? 4.2 : -4.2) * t, 3, 118); uit.push({ v, M: schuif(v.p[0], y, 0), dek: zacht((y - 3) / 3) * zacht((118 - y) / 25), w: [v.p[0], y, .35, .95] }); return [op, y]; });
    for (const [v, bij] of autos) { const op = v.p[0] > -33.4, y = rond(v.p[1] + bij + (op ? 8.6 : -8.6) * (t + extra.weg), 1.5, 122); let x = v.p[0]; for (const [o, yf] of f) if (o === op) x += (op ? -.85 : .85) * Math.exp(-(((y + 2.1 - yf) / 7) ** 2)); const dek = zacht((y - 1.5) / 3) * zacht((122 - y) / 30); uit.push({ v, M: schuif(x, y, 0), dek, auto: op ? 1 : -1, x, y }); }
    const vlucht = zacht((t - schrik) / 1.2) * (1 - zacht((t - schrik - 3.5) / 3)), c = (t + extra.kraan) % 48, hoek = -2.27 * (zacht((c - 3) / 14) - zacht((c - 31) / 14)), L = 5.4 * (zacht((c - 18) / 5) - zacht((c - 25) / 5)), draai = maal(schuif(...kraanP), maal(om('z', hoek), schuif(-kraanP[0], -kraanP[1], -kraanP[2])));
    for (const v of vol) {
      if (v.n === 'kraan') uit.push({ v, M: maal(draai, schuif(...v.p)), dek: 1 });
      else if (v.n === 'kabel') uit.push({ v, M: maal(draai, maal(schuif(...v.p), schaal(1 + L / 3))), dek: 1 });
      else if (v.n === 'last') uit.push({ v, M: maal(draai, schuif(v.p[0], v.p[1], v.p[2] - L)), dek: 1 });
      else if (v.n.startsWith('meeuw')) { const i = +v.n.slice(5), k = t * (.5 + i * .04) + i; uit.push({ v, M: maal(schuif(v.p[0] + sin(k) * 1.5 - sin(i) * 1.5 + sin(i * 2.4 + t * .9) * 5 * vlucht, v.p[1] + cos(k * .8) - cos(i * .8) + cos(i * 2.4 + t * .9) * 5 * vlucht, v.p[2] + sin(k * 1.3) * .5 + (5 + i % 4 * 1.6) * vlucht), schaal(t ? 1.8 * sin(t * (7 + i % 3) + i + vlucht * 9) : 1)), dek: 1 }); }
      else if (v.n === 'vliegtuig') { const k = ((t - 4 + extra.vlieg) % 46 + 46) % 46 / 30, u = -560 + 1150 * k, d = 760; if (t > 4 && k < 1) { const p = [R[0] * (u - 16) + F[0] * (d - 122), R[1] * (u - 16) + F[1] * (d - 122), 66 + 14 * k]; uit.push({ v, M: maal(schuif(...p), om('z', AZ)), dek: 1, vlieg: p }); } }
    }
    return uit;
  }
  // datastromen tussen de gebouwen, langs de wegen en dwars door het beeld
  const plek = { huis: [-6, 6, 9.5], gevels: [-44.5, 1, 10], drijf: [-57, -5, 4], boog: [1, 42, 15.5], hoek: [-17, 66, 20.5], toren: [-28.7, 111, 25], kerk: [-12.6, 103, 38], bouw: [-50, 103, 23], fabriek: [-86, 126, 12], hal: [-54, 66, 9], akker: [18.6, 12.2, 3.2] }, AMBER = [1, .56, .1], BLAUW = [.3, .66, 1];
  const boogje = (a, b, kl, s, h = .22) => { a = plek[a]; b = plek[b]; const l = hypot(a[0] - b[0], a[1] - b[1]) * h + 3, m = k => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, max(a[2], b[2]) + l]; return { p: [a, m(.25), m(.75), b], kl, s, n: 1.6, w: .85 }; }, recht = (a, b, kl, s, n) => { const m = k => a.map((v, i) => v + (b[i] - v) * k); return { p: [a, m(1 / 3), m(2 / 3), b], kl, s, n, w: .7 }; };
  const stromen = [boogje('huis', 'boog', AMBER, .16), boogje('huis', 'gevels', BLAUW, .13), boogje('gevels', 'drijf', AMBER, .2, .4), boogje('boog', 'hoek', BLAUW, .19), boogje('hoek', 'toren', AMBER, .15), boogje('toren', 'kerk', BLAUW, .2), boogje('hal', 'bouw', AMBER, .17), boogje('bouw', 'fabriek', BLAUW, .15), boogje('hal', 'hoek', AMBER, .14), boogje('akker', 'boog', BLAUW, .12), boogje('gevels', 'hal', AMBER, .13), boogje('kerk', 'boog', AMBER, .16),
    recht([-33.4, 700, .5], [-33.4, 60, .5], AMBER, .1, 6), recht([-32.6, 60, .5], [-32.6, 700, .5], BLAUW, .08, 5), recht([-560, 56.5, .5], [-34, 56.5, .5], AMBER, .09, 5), recht([620, 57.3, .5], [-34, 57.3, .5], BLAUW, .08, 5),
    { p: [[260, 640, 30], [60, 260, 66], [-30, 90, 40], [-120, -86, 22]], kl: AMBER, s: .07, n: 1.3, w: 1 }, { p: [[-420, 560, 20], [-160, 210, 60], [-20, 40, 44], [70, -84, 20]], kl: BLAUW, s: .06, n: 1.2, w: .9 }, { p: [[330, 520, 26], [120, 200, 58], [0, 60, 30], [-90, -88, 34]], kl: AMBER, s: .085, n: 1.4, w: .8 }];
  const lampen = [0, 1, 2, 3, 4].map(i => [-36.4, 5 + 12 * i, 5.4]);
  const kopieer = (van, w, h, dek) => { gl.useProgram(P.kopie.p); gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, van.t); gl.uniform1f(P.kopie.u.dek, dek); gl.uniform2f(P.kopie.u.deel, w / W, h / H); gl.bindVertexArray(null); gl.drawArrays(gl.TRIANGLES, 0, 3); };
  const diepte = (van, naar, w, h) => { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, van.f); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, naar.f); gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.DEPTH_BUFFER_BIT, gl.NEAREST); };
  function frame(nu) { requestAnimationFrame(frame); beeldje(nu); }
  function beeldje(nu) {
    if (!zicht || document.hidden || !W) return; const dt = min(.05, max(0, (nu - vorige) / 1000)); vorige = nu; let beweegt = false; if (!rustig) klok += dt;
    for (const [k, v] of [['weg', 3], ['kraan', 3.5], ['stroom', 2.5], ['vlieg', 3]]) { extra[k] += dt * v * zacht(haast[k]); haast[k] = max(0, haast[k] - dt); }
    { const q = 1 - Math.exp(-dt * 10), ox = muis.x; muis.x += (muis.nx - muis.x) * q; muis.y += (muis.ny - muis.y) * q; muis.vx += ((dt ? klem((muis.x - ox) / dt, -3, 3) : 0) - muis.vx) * q; muis.aan += ((muis.in && !beweegt ? 1 : 0) - muis.aan) * q * .6; }
    for (const k of ['a', 'h', 'z']) { const v = T[k] - S[k]; if (Math.abs(v) > 1e-4) { S[k] += rustig ? v : v * (1 - Math.exp(-dt * 9)); beweegt = true; } else S[k] = T[k]; }
    if (beweegt && !eerste) { duur += (dt - duur) * .15; if (duur > .036 && fijnheid > .45) { fijnheid *= .86; duur = .024; } } else if (!beweegt && fijnheid < 1) { fijnheid = 1; vuil = true; }
    if (rustig && !vuil && !beweegt && stap >= VERFIJN) return;
    const w = round(W * fijnheid), h = round(H * fijnheid), V = kijk(), f = D / BREED * 2, vh = W / H, yo = BOVEN + HOR, n = 4, v_ = 1800;
    const PM = new Float32Array([f, 0, 0, 0, 0, f * vh, 0, 0, 0, -(1 - 2 * yo * vh), -(v_ + n) / (v_ - n), -1, 0, 0, -2 * v_ * n / (v_ - n), 0]), PV = maal(PM, V);
    const oog = [0, 1, 2].map(i => -(V[i * 4] * V[12] + V[i * 4 + 1] * V[13] + V[i * 4 + 2] * V[14])), t = klok;
    if (vuil || beweegt) { stap = 0; strook = 0; } vuil = false;
    // 1. wat stilstaat: één keer tekenen, daarna in stappen verfijnen met kleine verschuivingen
    if (stap < (zweef ? VERFIJN : 1)) {
      const deel = stap ? stroken : 1, y0 = round(h * strook / deel), y1 = round(h * (strook + 1) / deel), hal = (i, b) => { let q = 0, g = 1; while (i) { g /= b; q += g * (i % b); i = i / b | 0; } return q; }, jx = stap ? hal(stap, 2) - .5 : 0, jy = stap ? hal(stap, 3) - .5 : 0, PJ = new Float32Array(PM); PJ[8] += jx * 2 / w; PJ[9] += jy * 2 / h; const Q = maal(PJ, V), b0 = performance.now();
      gl.bindFramebuffer(gl.FRAMEBUFFER, doel.S.f); gl.viewport(0, 0, w, h); gl.enable(gl.SCISSOR_TEST); gl.scissor(0, y0, w, y1 - y0); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      for (const q of [P.vlak, P.blad]) { gl.useProgram(q.p); gl.uniform3fv(q.u.oog, oog); gl.uniform1f(q.u.zaad, stap); gl.uniform1f(q.u.beeldpunt, 2 / (f * w)); gl.uniform1f(q.u.dekking, 1); }
      gl.colorMask(false, false, false, false); teken(P.vd, P.bd, Q, ['ver', 'dicht']); gl.colorMask(true, true, true, true); gl.depthMask(false); teken(P.vlak, P.blad, Q, ['ver', 'dicht']); teken(P.vlak, null, Q, ['kaart']); gl.depthMask(true); gl.disable(gl.SCISSOR_TEST);
      if (++strook >= deel) { strook = 0; if (!stap) diepte(doel.S, doel.A, w, h); gl.bindFramebuffer(gl.FRAMEBUFFER, doel.A.f); gl.viewport(0, 0, w, h); gl.disable(gl.DEPTH_TEST); gl.blendColor(0, 0, 0, 1 / (stap + 1)); gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE_MINUS_CONSTANT_ALPHA); kopieer(doel.S, w, h, 1); gl.enable(gl.DEPTH_TEST); stap++; }
      if (stap === 1 && !beweegt) { stroken = dt > .03 ? 5 : 2; }
    }
    // 2. bewaard beeld met daaroverheen alles wat leeft
    diepte(doel.A, doel.B, w, h); gl.bindFramebuffer(gl.FRAMEBUFFER, doel.B.f); gl.viewport(0, 0, w, h); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); kopieer(doel.A, w, h, 1); gl.enable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    const los = plaatsen(t); laatste = { PV, los, f, vh, w, h }; const rx = [V[0], V[4], V[8]], ry = [V[1], V[5], V[9]], naar = [V[2], V[6], V[10]], r_ = P.rook.u;
    const vlek = (soort, c, a, b, s, kl, dek, z = 0) => { gl.uniform1i(r_.soort, soort); gl.uniform3fv(r_.c, c); gl.uniform3fv(r_.rx, a); gl.uniform3fv(r_.ry, b); gl.uniform2fv(r_.s, s); gl.uniform3fv(r_.kl, kl); gl.uniform1f(r_.dek, dek); gl.uniform1f(r_.z, z); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }, licht_ = (c, s, kl, dek) => vlek(1, c.map((v, i) => v + naar[i] * .4), rx, ry, [s, s], kl, dek);
    const rookAan = () => { gl.useProgram(P.rook.p); gl.uniformMatrix4fv(r_.PV, false, PV); gl.bindVertexArray(null); gl.depthMask(false); };
    rookAan(); for (const l of los) if (l.auto) { vlek(2, [l.x, l.y + 2.15, .055], [1, 0, 0], [0, 1, 0], [1.35, 2.75], [0, 0, 0], .62 * l.dek); }
    gl.useProgram(P.gloei.p); gl.uniformMatrix4fv(P.gloei.u.PV, false, PV); gl.uniformMatrix4fv(P.gloei.u.M, false, STIL); gl.uniform3fv(P.gloei.u.oog, oog); gl.uniform1f(P.gloei.u.tijd, t); { const g = t - golf[2]; gl.uniform4f(P.gloei.u.golf, (golf[0] + 1) / 2 * w, (golf[1] + 1) / 2 * h, g * w * .7 + 1, zacht(g / .1) * (1 - zacht((g - 1.4) / 1.6))); } gl.uniform4fv(P.gloei.u.los, groep.gloei.los); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-1, -1); gl.bindVertexArray(groep.gloei.vao); gl.drawElements(gl.TRIANGLES, groep.gloei.t, gl.UNSIGNED_INT, 0); gl.disable(gl.POLYGON_OFFSET_FILL);
    gl.depthMask(true); const q = P.vlak; gl.useProgram(q.p); gl.uniformMatrix4fv(q.u.PV, false, PV); gl.uniform3fv(q.u.oog, oog); gl.uniform1f(q.u.zaad, 1); gl.uniform1f(q.u.beeldpunt, 2 / (f * w));
    for (const l of los) { if (l.dek < .01) continue; gl.uniform1f(q.u.dekking, l.dek); gl.uniformMatrix4fv(q.u.M, false, blok(l.v.p, l.M)); gl.uniform4fv(q.u.los, l.v.g.los); gl.bindVertexArray(l.v.g.vao); gl.drawElements(gl.TRIANGLES, l.v.g.t, gl.UNSIGNED_INT, 0); }
    rookAan(); const N = klein ? 16 : 30, pluim = (c, r, kl, dek, z) => {
      if (muis.aan > .01) { const q = scherm(PV, c), dx = q[0] - muis.x, dy = (q[1] - muis.y) / vh, d = hypot(dx, dy) + 1e-4, k = zacht(1 - d / .15) * muis.aan; if (k > 0) { const m = k * q[2] / f, a = m * (dx / d * .07 + klem(muis.vx, -1.2, 1.2) * .06), b = m * dy / d * .07; c = c.map((v, i) => v + rx[i] * a + ry[i] * b); dek *= 1 - .35 * k; } }
      vlek(0, c, rx, ry, [r * 1.2, r], kl, dek, z); };
    kop.rook.forEach(([p, r0, r1, l, st, , dek], j) => { const ver = p[1] > 300, kl = ver ? [1, .9, .78] : [.92, .8, .68], R1 = r1 * (ver ? 1.35 : 1.7), op = st * (ver ? 2.1 : 2.4), tempo = ver ? .034 : .06, sterk = ver ? .8 : .72, sinds = t - stoot[j];
      for (let i = 0; i < N; i++) { const k = (i / N + t * tempo) % 1, r = r0 * .9 + (R1 - r0) * k ** .8, golft = sin(k * 9 - t * 1.1 + j * 2) * r * .3 * k, u = l * k ** 1.3 + golft; pluim([p[0] + R[0] * u, p[1] + R[1] * u, p[2] + r * .1 + op * k ** .7 + cos(k * 7 - t * .8 + j) * r * .14 * k], r, kl, sterk * (.8 + .2 * sin(i * 2.4)) * min(1, k * 12) * (1 - k) ** 1.15, i * 3.7 + t * .22); }
      if (sinds < 7) for (let i = 0; i < 12; i++) { const k = (sinds - i * .11) / 5.2; if (k <= 0 || k >= 1) continue; const h = 1 - (1 - k) ** 2.2, r = r0 * (1 + 3.4 * h * (.75 + .25 * sin(i * 1.9))), u = l * .55 * k ** 1.5 + sin(i * 2.4) * r0 * 1.7 * h; pluim([p[0] + R[0] * u, p[1] + R[1] * u, p[2] + r * .1 + op * 1.7 * h + cos(i * 2.4) * r0 * h], r, [1, .93, .84], .95 * min(1, k * 14) * (1 - k), i * 5.1 + t * .3); } });
    { const o = muis.in && muis.aan > .3 ? raak(muis.x, muis.y) : null, n = o ? o.n : null; if (n !== onder) { onder = n; doek.style.cursor = n ? 'pointer' : ''; } if (o) licht_(o.c, o.r * 1.5, AMBER, .5 * muis.aan); }
    for (const l of los) { // koplampen, achterlichten en licht op de weg
      if (l.auto) { const s = l.auto, voor = s > 0 ? l.y + 4.25 : l.y, achter = s > 0 ? l.y : l.y + 4.25, k = l.dek; vlek(1, [l.x, voor + s * 4.2, .12], [1, 0, 0], [0, 1, 0], [1.9, 5], [1, .82, .5], .42 * k); const ziet = (oog[1] - voor) * s > 0; for (const e of [-.61, .61]) { licht_([l.x + e, voor + s * .05, .62], ziet ? .8 : .35, [1, .9, .7], k * (ziet ? 1 : .4)); licht_([l.x + e, achter - s * .05, .78], ziet ? .22 : .5, [1, .08, .03], k * (ziet ? .3 : .9)); } }
      if (l.vlieg) { const p = l.vlieg, c = AZ, z = (x, y, h) => [p[0] + cos(c) * x - sin(c) * y, p[1] + sin(c) * x + cos(c) * y, p[2] + h]; licht_(z(-6, -17.4, 1), 4, [1, .1, .05], .9); licht_(z(-6, 17.4, 1), 4, [.1, 1, .3], .9); if (t % 1.2 < .12) licht_(z(-2, 0, -2.4), 14, [1, 1, 1], 1); licht_(z(19, 0, -.4), 5, [1, .95, .8], .8); }
    }
    for (const p of lampen) licht_(p, 2.4, [1, .66, .3], .8); const knip = zacht(sin(t * 2.6) * 2); licht_([kraanP[0], kraanP[1], kraanP[2] + 8], 1.7, [1, .08, .04], knip); for (const [p] of kop.rook) licht_([p[0], p[1], p[2] - 1.4], p[1] > 300 ? 8 : 1.6, [1, .08, .04], zacht(sin(t * 2.1 + p[0]) * 2));
    // datastromen
    if (t > .6 || rustig) { const s_ = P.stroom, aan = rustig ? 1 : zacht((t - .6) / 2.5); gl.useProgram(s_.p); gl.uniformMatrix4fv(s_.u.PV, false, PV); gl.uniform2f(s_.u.scherm, w, h); gl.uniform1f(s_.u.tekst, matchMedia('(min-width:901px)').matches ? 1 : 0); /* geen lijnen door de kop */ gl.uniform1f(s_.u.dikte, max(1.8, w / 560)); stromen.forEach((q, i) => { gl.uniform3fv(s_.u.p, q.vlak ||= q.p.flat()); gl.uniform3fv(s_.u.kl, q.kl); gl.uniform4f(s_.u.loop, (t + extra.stroom) * q.s * q.n, q.n, i * .37, q.w * aan * (1 + zacht(haast.stroom) * .8)); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 162); });
      const v = los.find(l => l.vlieg); if (v) { const p = v.vlieg, a = p.map((x, i) => x - R[i] * 24), b = p.map((x, i) => x - R[i] * 190); gl.uniform3fv(s_.u.p, [...b, ...b.map((x, i) => x + (a[i] - x) / 3), ...b.map((x, i) => x + (a[i] - x) / 1.5), ...a]); gl.uniform3f(s_.u.kl, 1, .8, .62); gl.uniform4f(s_.u.loop, 0, .98, 0, .55); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 162); }
      rookAan(); Object.values(plek).forEach((p, i) => licht_(p, 1.5, i % 2 ? AMBER : BLAUW, aan * (.45 + .35 * sin(t * 1.7 + i * 1.9)))); }
    gl.depthMask(true);
    // 3. randen gladstrijken en op het scherm zetten
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.useProgram(P.glad.p); gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, doel.B.t); gl.uniform2f(P.glad.u.px, 1 / W, 1 / H); gl.uniform2f(P.glad.u.deel, w / W, h / H); gl.bindVertexArray(null); gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (lab.length && (beweegt || eerste)) { const s = doek.clientWidth / BREED, z = maal(V, V0I), p = D * s, m = maal(schuif(0, 0, p), maal(new Float32Array([z[0], -z[1], z[2], 0, -z[4], z[5], -z[6], 0, z[8], -z[9], z[10], 0, z[12] * s, -z[13] * s, z[14] * s, 1]), schuif(0, 0, -p)));
      const o = klem((cos(S.a) - .25) * 4, 0, 1); labels.style.opacity = o; labels.style.visibility = o ? '' : 'hidden'; const tk = 'matrix3d(' + [...m].map(v => +v.toFixed(5)).join() + ') '; for (const [e, oud] of lab) e.style.transform = tk + oud; }
    if (eerste) { eerste = false; stip('eerste beeld'); klaar && klaar(); }
  }
  maten(); requestAnimationFrame(frame);
  const zetStand = (a, h, z) => { T.a = a; T.h = klem(h, -.09, HM_); T.z = klem(z, -90, 118); bezig && bezig(T); };
  return { tik, wijs: (x, y) => { muis.in = !rustig && x !== undefined; if (muis.in) { if (muis.aan < .02) { muis.x = x; muis.y = y; } muis.nx = x; muis.ny = y; } else doek.style.cursor = onder = ''; }, draai: (da, dh) => zetStand(T.a + da, T.h + dh, T.z), zoom: d => zetStand(T.a, T.h, T.z + d), terug: () => zetStand(round(T.a / (2 * PI)) * 2 * PI, 0, 0), stand: T, nu: S, boven: BOVEN, tijden, tijd: v => { klok = v; vuil = true; }, meet: () => { const px = new Uint8Array(4), m = f => { const t0 = performance.now(); for (let i = 0; i < 6; i++) { f(); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); } return round((performance.now() - t0) / 6); }; return 'draaiend ' + m(() => { vuil = true; beeldje(performance.now()); }) + ' ms, stil ' + m(() => { stap = 99; vuil = false; beeldje(performance.now()); }) + ' ms op ' + W + 'x' + H; } };
}
