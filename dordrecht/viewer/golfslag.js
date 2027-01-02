// Golven op het water: de deining die in de shader en onder de boot dezelfde is, en het golfpatroon achter een varend schip.
// De deining is een som van golven waarvan lengtes en richtingen niet op elkaar passen, dus het beeld herhaalt niet. De ruwheid hangt af van de wind
// en van de afstand tot de oever: in een haven is het rustig, op de Oude Maas en de Merwede loopt er golfslag. Hoogtes en verhoudingen zijn geschat.
const { sin, cos, PI, min, max, hypot, exp, sqrt, abs, atan2 } = Math, klem = (v, a, b) => max(a, min(b, v)), zacht = (a, b, v) => { const t = klem((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, G_ = 9.81;
// richting ten opzichte van de wind (rad), lengte (m), aandeel in de helling
export const DEINING = [[-.62, 4.73, .3], [.31, 7.37, .34], [-.19, 11.91, .33], [.87, 9.13, .27], [.07, 17.57, .24], [-1.13, 26.9, .16]];
// helling van het water (gemiddelde uitslag); oever = afstand tot de kant in meters. Zelfde formule als in de shader
export const ruwte = (wind, oever) => (.045 + .0105 * min(wind, 16)) * (.28 + .84 * zacht(.03, .6, min(oever, 255) / 255));
export const maakDeining = () => { const f = DEINING.map((_, i) => i * 2.399), u = new Float32Array(DEINING.length * 4); let hw = null, sterk = 1;
  const D = { u, richting: () => hw || 0,
    // de wind draait de golven pas als hij echt van richting verandert; ze zakken dan even in en komen uit de nieuwe richting terug
    stap(dt, wind, h) { if (hw === null) hw = h; const a = abs(atan2(sin(h - hw), cos(h - hw))) > .35; sterk = klem(sterk + (a ? -dt : dt) / 3, 0, 1); if (a && sterk <= 0) hw = h;
      DEINING.forEach(([r, L, s], i) => { const k = 2 * PI / L; f[i] = (f[i] + sqrt(G_ * k) * dt) % (2 * PI); u[i * 4] = cos(hw + r) * k; u[i * 4 + 1] = sin(hw + r) * k; u[i * 4 + 2] = s * sterk; u[i * 4 + 3] = f[i]; }); return D; },
    // hoogte in meters en helling van de deining op een plek; ruw uit ruwte()
    op(x, y, ruw, uit = [0, 0, 0]) { uit[0] = uit[1] = uit[2] = 0; for (let i = 0; i < DEINING.length; i++) { const kx = u[i * 4], ky = u[i * 4 + 1], k = hypot(kx, ky) || 1, a = kx * x + ky * y - u[i * 4 + 3], s = u[i * 4 + 2] * ruw; uit[0] += s / k * sin(a); uit[1] += s * kx / k * cos(a); uit[2] += s * ky / k * cos(a); } return uit; } }; D.stap(0, 3, 0); hw = null; return D; };
// in de shader: helling (xy), hoogte en de helling die door de afstand is weggemiddeld. m: twee plekken in de vlagen, zodat de ene golf hier sterker is en de andere daar
export const DEINING_F = n => `uniform vec4 dein[${DEINING.length}];
vec4 deining(vec2 p, float pix, vec2 m){ vec4 o=vec4(0); for(int i=0;i<${n};i++){ vec4 g=dein[i]; float k=length(g.xy), a=dot(g.xy,p)-g.w, q=k*pix*.8, l=exp(-q*q), s=g.z*(i%3==0?mix(.35,1.6,m.x):i%3==1?mix(1.6,.35,m.x):mix(.4,1.5,m.y)); o.xy+=g.xy/k*(s*l*cos(a)); o.z+=s*l*sin(a)*2.; o.w+=s*s*(1.-l*l)*.5; } return o; }`;

// ---- golven achter een schip: het patroon van Kelvin ----
// X = meters achter de boeg, Y = opzij, v = m/s. Geeft per golfsysteem (uitwaaierend en dwars) de fase en de golflengte; buiten de wig van 19,5 graden null
export const KELVIN = Math.asin(1 / 3);
export const kelvin = (X, Y, v) => { const a = abs(Y) / max(X, 1e-6), d = 1 - 8 * a * a, k0 = G_ / (v * v); if (d < 0) return null; const f = T => ({ fase: k0 * sqrt(1 + T * T) * (X + abs(Y) * T), golf: 2 * PI / (k0 * (1 + T * T)), hoek: Math.atan(T) }); return { uit: f((1 + sqrt(d)) / max(4 * a, 1e-6)), dwars: f(a < 1e-4 ? a : (1 - sqrt(d)) / (4 * a)) }; };
export const LEEF = 34; // seconden dat een spoor te zien blijft
// hoe breed het kielzog links en rechts mag zijn zonder in een bocht over zichzelf heen te vouwen. R: per dwarslijn [x, y, normaal x, normaal y, breedte]
export const zogbreed = R => { const B = R.map(q => [q[4], q[4]]); for (let i = 1; i < R.length; i++) { const [a, b] = [R[i - 1], R[i]], dx = b[0] - a[0], dy = b[1] - a[1], l = hypot(dx, dy) || 1, k = ((b[2] - a[2]) * dx + (b[3] - a[3]) * dy) / l; for (const j of [0, 1]) { const v = k * (j ? 1 : -1); if (v < -1e-6) { const m = .8 * l / -v; B[i][j] = min(B[i][j], m); B[i - 1][j] = min(B[i - 1][j], m); } } }
  for (const s of [1, -1]) for (let i = s > 0 ? 1 : R.length - 2; i >= 0 && i < R.length; i += s) { const l = hypot(R[i][0] - R[i - s][0], R[i][1] - R[i - s][1]); for (const j of [0, 1]) B[i][j] = min(B[i][j], B[i - s][j] + l * .5); } return B; }; // en geen sprongen in de breedte
// halve breedte van het golfpatroon op leeftijd t (s) bij snelheid v: langzaam de hele wig, snel smaller, want korte golven lopen langzaam
export const halveBreedte = (b, v, t) => b * .5 + 2.5 + min(v * t * .38, t * 3.4 + 2);

// het spoor van een boot die je zelf vaart: punten met plek, koers, snelheid en tijdstip
export const maakSpoor = (leef = LEEF) => { const P = []; let lx = 0, ly = 0, lt = -9; return { P,
  zet(x, y, h, v, t) { if (P.length && hypot(x - lx, y - ly) < 1.1 && t - lt < .25) return; lx = x; ly = y; lt = t; P.push([x, y, h, v, t]); while (P.length && t - P[0][4] > leef) P.shift(); }, wis() { P.length = 0; lt = -9; },
  // dwarslijnen vanaf de boeg naar achteren: [x, y, nx, ny, breedte, leeftijd, snelheid]; dichtbij fijn, verder weg grover
  rijen(x, y, h, v, t, b, n = 72) { const R = [], zet = (px, py, ph, pv, pt) => R.push([px, py, sin(ph), -cos(ph), halveBreedte(b, pv, t - pt), t - pt, pv]); zet(x, y, h, v, t); let laatst = t, [vx, vy] = [x, y]; const m = P.length;
    for (let i = m - 1; i >= 0 && R.length < n; i--) { const q = P[i], oud = t - q[4], stap = max(.02, oud * .07), d = hypot(q[0] - vx, q[1] - vy); if (laatst - q[4] < stap && i || d < .5) continue; zet(...q); laatst = q[4]; [vx, vy] = q; } return R; } }; };

// ---- tekenen: elk spoor gaat als lint naar een eigen beeld (helling xy en schuim), dat de watershader erbij optelt ----
export const ZOG_V = `layout(location=0) in vec4 q; layout(location=1) in vec4 m; layout(location=2) in float s; uniform mat4 PV; out vec2 w; out vec4 k; out vec2 n; out vec2 P; uniform float hoogteZ;
void main(){ w=q.zw; k=m; n=vec2(cos(s),sin(s)); P=q.xy; gl_Position=PV*vec4(q.xy,hoogteZ,1.); }`;
// w = leeftijd en afstand opzij, k = snelheid, lengte, breedte, halve breedte van het lint; n = vaarrichting
export const ZOG_F = `in vec2 w; in vec4 k; in vec2 n; in vec2 P; out vec4 uit; uniform sampler3D ruisT; uniform float t;
float r(vec2 p, float z){ return textureLod(ruisT,vec3(p,z),0.).r; }
void main(){ float T=w.x, y=abs(w.y), v=max(k.x,.3), L=k.y, b=k.z*.5, zij=w.y<0.?-1.:1., X=v*T, kr=smoothstep(.7,3.,v), snel=smoothstep(5.,14.,v), rand=1.-smoothstep(.7,1.,y/k.w), in_=smoothstep(0.,.06*L/v+.02,T);
  // golven: twee systemen die samen het V-patroon geven, zie kelvin() hierboven
  float Y=max(y-b*.35,.02), x=max(X-L*.1*snel,.2), a=Y/x, d=1.-8.*a*a, k0=9.81/(v*v), D=sqrt(max(d,0.)), T1=(1.+D)/max(4.*a,1e-3), T2=(1.-D)/max(4.*a,1e-3), binnen=smoothstep(-.35,.05,d); vec2 h=vec2(0); float hoog=0.;
  float g1=6.2832/(k0*(1.+T1*T1)), f1=k0*sqrt(1.+T1*T1)*(x+Y*T1), l0=clamp(L*.42,2.6,9.), e1=log(g1/l0)/.85, A=min(.05+v*.021,.26)*min(1.25,sqrt(k.z/2.4)), uitd=exp(-T/(5.+L*.12))*(1.-.35*smoothstep(.5,1.,y/k.w))+.16*exp(-T/15.);
  float a1=A*exp(-e1*e1)*uitd*binnen*(1.+1.2*exp(-d*d*22.)), s1=1.-smoothstep(1.,2.6,fwidth(f1)); vec2 r1=vec2(1.,T1)/sqrt(1.+T1*T1); h+=r1*min(a1*6.2832/g1,.42)*cos(f1)*s1; hoog+=a1*sin(f1)*s1;
  float g2=6.2832/(k0*(1.+T2*T2)), f2=k0*sqrt(1.+T2*T2)*(x+Y*T2), a2=A*.8*uitd*binnen*smoothstep(1.5*L+22.,L*.6,g2)*(1.-snel), s2=1.-smoothstep(1.,2.6,fwidth(f2)); h+=vec2(1.,T2)/sqrt(1.+T2*T2)*a2*6.2832/g2*cos(f2)*s2;
  // de boeggolf: een rug die van de romp wegloopt, met een krul van schuim die snel uitdooft
  float yb=b*.8+T*(1.5+min(v,9.)*.13)*exp(-T*.05), wb=.22+T*.26, eb=(y-yb)/wb, rug=exp(-eb*eb); h.y+=-eb*rug*min(A*1.7,.3)*exp(-T/3.2)/max(wb,.35)*.55; 
  // schroefwater: glad en wit vlak achter de boot, daarna losse slierten
  float na=smoothstep(.62*L/v,.95*L/v+.05,T), ts=max(T-L/v,0.), bw=b*(.85+.3*snel)+sqrt(ts)*(.34+.05*v*.5)+.1, k1=r(P*.09+.3,.2+t*.006), k2=r(P*.31,.6+t*.013), kn=k1*.55+k2*.45, bol=smoothstep(.3,.7,kn), kant=smoothstep(bw*(1.12+.25*bol),bw*.35,y);
  float was=na*kant*(exp(-ts/2.6)*1.05+.62*exp(-ts/(7.+.25*v))*bol+.34*exp(-ts/19.)*smoothstep(.48,.72,kn)), rib=na*exp(-pow((y-bw*.92)/(.16+ts*.05),2.))*exp(-ts/8.)*.55*bol;
  float krul=rug*exp(-T/(1.1+.055*v))*(.45+.75*bol), vel=smoothstep(b+1.5+.06*v,b*.5,y)*(1.-na)*smoothstep(.12*L/v,.45*L/v,T)*snel*.9;
  float schuim=clamp((was+rib+krul*smoothstep(1.2,5.,v)+vel)*kr,0.,1.); h*=kr*(1.-.55*was); h.x+=(k1-.5)*was*.5; h.y+=(k2-.5)*was*.5;
  float weg=rand*in_*(1.-smoothstep(${(LEEF * .72).toFixed(1)},${(LEEF - 1).toFixed(1)},T)); vec2 o=vec2(-n.x,-n.y)*h.x+vec2(n.y,-n.x)*zij*h.y; // langs het spoor naar achteren en dwars naar buiten
  float dek=weg*smoothstep(0.,.1,max(schuim,length(h)*2.5)); uit=vec4(o*.5/.8+.502,schuim,dek); }`;
// eenheden in de watershader: z.xy terug naar helling
export const ZOG_LEES = 'vec3 leesZog(vec4 z){ return vec3((z.xy-.502)*1.6,z.b); }';

// maakt en vult het beeld; bronnen geven lijsten { R: dwarslijnen, l, b }
export const maakZog = (G, eenheid) => { const { gl, klein } = G, RIJ = 74, VEEL = klein ? 6 : 24, N = 9, F = new Float32Array(VEEL * RIJ * 2 * N), P = G.maak(G.KOP + ZOG_V, G.KOP + ZOG_F), vb = G.buffer(F, gl.ARRAY_BUFFER, gl.DYNAMIC_DRAW), ix = []; for (let s = 0; s < VEEL; s++) for (let i = 0; i < RIJ - 1; i++) { const o = (s * RIJ + i) * 2; ix.push(o, o + 1, o + 2, o + 2, o + 1, o + 3); } const ib = G.buffer(new Uint16Array(ix), gl.ELEMENT_ARRAY_BUFFER), vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, vb); for (const [l, n, o] of [[0, 4, 0], [1, 4, 16], [2, 1, 32]]) { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, N * 4, o); } gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bindVertexArray(null);
  const t = gl.createTexture(), f = gl.createFramebuffer(); let w = 0, h = 0, leeg = true; const maat = (a, b) => { if (a === w && b === h) return; w = a; h = b; gl.activeTexture(gl.TEXTURE0 + eenheid); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.activeTexture(gl.TEXTURE4); };
  return { P, tex: t, aan: () => !leeg,
    teken(PV, lijst, z, tijd) { const L = lijst.filter(q => q.R.length > 1).sort((a, b) => (a.ver || 0) - (b.ver || 0)).slice(0, VEEL); leeg = !L.length; if (leeg) return 0; const deel = klein ? 3 : 2; maat(max(1, gl.drawingBufferWidth / deel | 0), max(1, gl.drawingBufferHeight / deel | 0)); const terug = gl.getParameter(gl.FRAMEBUFFER_BINDING), vp = gl.getParameter(gl.VIEWPORT), tellen = [];
      L.forEach((q, s) => { const n = min(RIJ, q.R.length), B = zogbreed(q.R); let o = s * RIJ * 2 * N; for (let i = 0; i < n; i++) { const [x, y, nx, ny, , oud, v] = q.R[i], koers = atan2(nx, -ny); for (const e of [0, 1]) { const br = B[i][e] * (e ? 1 : -1); F[o++] = x + nx * br; F[o++] = y + ny * br; F[o++] = oud; F[o++] = br; F[o++] = v; F[o++] = q.l; F[o++] = q.b; F[o++] = q.R[i][4]; F[o++] = koers; } } tellen.push(n); });
      gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferSubData(gl.ARRAY_BUFFER, 0, F.subarray(0, L.length * RIJ * 2 * N)); gl.activeTexture(gl.TEXTURE0 + eenheid); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE4); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.viewport(0, 0, w, h); gl.clearColor(.502, .502, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      const u = P.u; gl.useProgram(P.p); gl.uniformMatrix4fv(u.PV, false, PV); gl.uniform1f(u.hoogteZ, z); gl.uniform1f(u.t, tijd % 1000); gl.uniform1i(u.ruisT, 3); gl.bindVertexArray(vao); tellen.forEach((n, s) => gl.drawElements(gl.TRIANGLES, (n - 1) * 6, gl.UNSIGNED_SHORT, s * (RIJ - 1) * 12)); gl.bindVertexArray(null); gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.bindFramebuffer(gl.FRAMEBUFFER, terug); gl.viewport(...vp); return L.length; } }; };
