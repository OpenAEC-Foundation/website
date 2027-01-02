// Vormen op de daken buiten het stationsgebied: dakkapellen, schoorstenen, opbouwen, dakranden en zonnepanelen (gemaakt door bouw/stadsdak.py).
// Alles is een doos op een dakvlak; plek, maat en kleur komen uit de hoogtemeting en de luchtfoto, de afwerking (kozijn, zijwang, lamellen) is geschat.
// Nok, goot, windveer, daktrim en zink (soort 7 tot en met 11) komen uit de vorm van het dak zelf: huisverf.js maakt ze als de tegel er is.
import { randenVan } from './huisverf.js?v=304300';
const { min, max, hypot, abs } = Math;
export const SOORT = ['dakkapel', 'schoorsteen', 'installatie', 'dakrand', 'zonnepanelen', 'raam', 'lichtkoepel', 'nok', 'goot', 'windveer', 'daktrim', 'zink'];
const VER = [640, 420, 600, 600, 640, 450, 640, 330, 260, 240, 300, 200], VERRAND = 330, R20 = 20;

// per ding 14 getallen: plek (3), richting, lengte, breedte, hoogte, helling, kleur (3), soort, panelen naast en boven elkaar
// dakvormen binnen een van de vakken [x0, y0, z0, x1, y1, z1] krijgen maat nul
export const zonder = (d, vakken) => { for (let i = 0; i < d.length; i += 14) if (vakken.some(v => d[i] > v[0] - .5 && d[i] < v[3] + .5 && d[i + 1] > v[1] - .5 && d[i + 1] < v[4] + .5)) d.fill(0, i + 4, i + 7); return d; };
// en binnen een omtrek [[x, y, ...], ...]
export const zonderVlak = (d, L) => { for (let i = 0; i < d.length; i += 14) { const x = d[i], y = d[i + 1]; if (L.some(g => x > g.vak[0] && x < g.vak[3] && y > g.vak[1] && y < g.vak[4] && g.omtrek.some(p => { let c = false; for (let e = 0, f = p.length - 2; e < p.length; f = e, e += 2) if (p[e + 1] > y !== p[f + 1] > y && x < (p[f] - p[e]) * (y - p[e + 1]) / (p[f + 1] - p[e + 1]) + p[e]) c = !c; return c; }))) d.fill(0, i + 4, i + 7); } return d; };
export const leesDak = ({ kop, B }, lees16) => {
  const n = kop.n, k = kop.p.map(p => lees16(B, p, n)), d = new Float32Array(n * 14);
  for (let i = 0; i < n; i++) { const c = k[7][i]; d.set([k[0][i] / 100 - R20 + kop.x, k[1][i] / 100 - R20 + kop.y, k[2][i] / 100 - 30, k[3][i] / 1e4, k[4][i] / 100, k[5][i] / 100, k[6][i] / 100, B[kop.helling + i] / 200, (c >> 11) / 31, (c >> 5 & 63) / 63, (c & 31) / 31, B[kop.s + i], B[kop.nu + i], B[kop.nv + i]], i * 14); }
  return d;
};

const DAK_V = `layout(location=0) in vec3 q; layout(location=1) in vec3 n; layout(location=2) in vec4 a; layout(location=3) in vec4 b; layout(location=4) in vec4 c; layout(location=5) in vec2 e;
uniform mat4 PV; out vec3 vP, vL; flat out vec3 vN, vK, vM, vF, vD, vO; flat out int vS; flat out vec2 vA;
void main(){ float y=a.w, h=b.w; mat3 R=mat3(cos(y),sin(y),0.,-sin(y),cos(y),0.,0.,0.,1.)*mat3(cos(h),0.,-sin(h),0.,1.,0.,sin(h),0.,cos(h)); vL=q*b.xyz; vP=R*vL+a.xyz; vN=R*n; vD=R[1]; vO=R[2]; vF=n; vM=b.xyz; vK=c.rgb; vS=int(c.a+.5); vA=e; gl_Position=PV*vec4(vP,1.); }`;
// x wijst hellingafwaarts (de voorkant), y langs de goot, z omhoog
const DAK_F = `in vec3 vL; flat in vec3 vK, vM, vF, vD, vO; flat in int vS; flat in vec2 vA;
float lijn(float x, float w, float p){ return 1.-smoothstep(w*.5,w*.5+p,abs(x)); }
float ramen(vec2 p, vec2 h, float pix, out float kozijn){ float n=max(1.,floor(h.x*2./1.05+.35)), w=h.x*2./n, x=mod(p.x+h.x,w), d=min(min(x,w-x)-.05,h.y-abs(p.y)-.05); kozijn=smoothstep(-.06-pix,-.06+pix,min(h.x-abs(p.x),h.y-abs(p.y))); return smoothstep(-pix,pix+.005,d); }
void main(){ if(kern()) discard; vec3 N=normalize(vN), c=pow(vK,vec3(2.2)), gloei=vec3(0); float pix=length(oog-vP)*beeldpunt, g0=log2(pix*8.), sp=0., vis=.85, id=h13(floor(vP*0.)+vec3(vM*17.3+vK*9.1)), ver=clamp(1.4-pix/.09,0.,1.); bool top=vF.z>.5;
  if(vS==0||vS==5){ vec3 wit=vec3(.66,.66,.63), wang=id<.5?wit*.9:id<.72?vec3(.2,.21,.22):id<.86?vec3(.3,.3,.29):vec3(.17,.1,.055); float r=vM.z-vL.z;
    if(top) c=vS==5?wit:mix(c*mix(.88,1.1,fbm(vP*1.7,g0)),vec3(.4),lijn(min(vM.x*.5-abs(vL.x),vM.y*.5-abs(vL.y))-.04,.06,pix)*.7);
    else if(vF.x>.5){ float onder=vS==5?.12:vA.x*.01, boven=vM.z-.2, k; vec2 h=vec2(vM.y*.5-.1,(boven-onder)*.5); c=wit; if(h.y>.16){ float g=ramen(vec2(vL.y,vL.z-(boven+onder)*.5),h,pix,k); float gord=step(.55,fract(id*7.7+floor((vL.y+h.x)/1.05)*.37)); vec3 glas=mix(vec3(.022,.028,.034),vec3(.22,.21,.19),gord*smoothstep(.0,.05,vL.z-mix(onder,boven,.55))*.6); c=mix(c,glas,g); sp=.45*g; float cel=h13(vec3(floor((vL.y+h.x)/1.05),floor(id*911.),3.)); if(cel>1.-avond.z) gloei=vec3(1.,.6,.27)*.42*avond.y*g; } c*=mix(1.,.55,smoothstep(.03,.0,abs(r-.17))*ver); }
    else { c=wang; c*=1.-.3*lijn(mod(vL.z,.18)-.09,.012,pix)*ver*step(id,.86); if(r<.17) c=wit; } }
  else if(vS==1){ vec3 st=vK.r>vK.b*1.12||id>.45?mix(c,vec3(.23,.115,.075),.62):mix(c,vec3(.33,.32,.3),.5); // gemetseld, of een pijp of kap
    if(vM.x<.62){ c=mix(c,vec3(.3),.35); if(!top) c*=.85; }
    else if(top){ vec2 p=abs(vL.xy); c=mix(vec3(.36,.35,.32),vec3(.02),smoothstep(.13+pix,.13-pix,max(p.x,p.y-max(0.,vM.y*.5-.3)))); }
    else { float u=abs(vF.x)>.5?vL.y:vL.x; vec2 s=vec2(u/.21,vL.z/.0625); s.x+=.5*mod(floor(s.y),2.); vec2 f=fract(s); float z=clamp(1.5-pix/.0625*1.6,0.,1.); c=st*mix(1.,mix(.8,1.2,h13(vec3(floor(s),id*31.)))*(1.-.3*step(f.y,.16)),z); if(vM.z-vL.z<.12) c=vec3(.36,.35,.32); } }
  else if(vS==2){ if(top){ float r=max(vM.x,vM.y); c*=mix(.9,1.06,fbm(vP*1.3,g0)); c*=1.-.35*lijn(min(vM.x*.5-abs(vL.x),vM.y*.5-abs(vL.y))-.05,.03,pix); }
    else { float u=abs(vF.x)>.5?vL.y:vL.x; c=mix(c,vec3(.34,.35,.35),.55); if(vM.z>.9){ c*=1.-.45*lijn(mod(vL.z,.11)-.055,.04,pix)*ver*step(.12,vL.z)*step(vL.z,vM.z-.12); c*=1.-.4*lijn(mod(u+vM.x,1.2)-.6,.025,pix); } else c*=1.-.25*lijn(mod(u+vM.x,1.)-.5,.03,pix); } }
  else if(vS==3){ c=top?mix(c,vec3(.42,.42,.41),.25):mix(c,vec3(.3),.4); c*=1.-.3*lijn(mod(vL.x+500.,3.)-1.5,.012,pix)*ver; }
  else if(vS==6){ vec2 h=vM.xy*.5-abs(vL.xy); float m=min(h.x,h.y);
    if(vM.z<.12){ float g=top?smoothstep(.06-pix*.5,.06+pix,m):0.; c=mix(vec3(.16,.17,.18),mix(vec3(.02,.026,.034),vec3(.2,.19,.17),step(.7,id)*.7),g); sp=.5*g; if(id<avond.z*.6) gloei=vec3(1.,.62,.3)*.34*avond.y*g; } // dakraam: donker kader met glas
    else { bool dw=vM.y>vM.x; float l=dw?vL.y:vL.x, L=max(vM.x,vM.y), n=max(1.,floor(L/1.1+.5)), b=(dw?vL.x:vL.y)/(min(vM.x,vM.y)*.5); float wit=smoothstep(.03-pix*.5,.03+pix,m)*(top?1.:step(.45*vM.z,vL.z)); c=mix(vec3(.34,.35,.35),mix(c,vec3(.6,.63,.64),.55),wit); c*=1.-.3*wit*lijn(mod(l+L*.5+L/n*.5,L/n)-L/n*.5,.035,pix)*step(1.5,n); if(top) N=normalize(N+(dw?vec3(0):vD)*b*.5); sp=.28*wit; if(id<avond.z*.5) gloei=vec3(.95,.9,.78)*.25*avond.y*wit; } } // lichtkoepel of lichtstraat op een opstand
  else if(vS==7){ float y=clamp(vL.y/(vM.y*.5),-1.,1.); N=normalize(vD*y*.9+vO*sqrt(max(1.-y*y,.04))); c*=(1.-.5*lijn(mod(vL.x+500.,.36)-.18,.02,pix)*clamp(1.4-pix/.06,0.,1.))*mix(.88,1.1,h13(vec3(floor((vL.x+500.18)/.36),id*77.,2.))); } // nokvorsten, rond
  else if(vS==8){ if(top){ float r=abs(vL.y)/(vM.y*.5); c=mix(c,vec3(.03,.03,.028),smoothstep(.86,.7,r)); } else c*=1.-.2*lijn(mod(vL.x+500.,2.)-1.,.02,pix); if(vF.y!=0.) c*=mix(.8,1.05,vL.z/vM.z); } // goot: van boven een donkere geul
  else if(vS==9||vS==10||vS==11){ c*=1.-.25*lijn(mod(vL.x+500.,3.)-1.5,.012,pix)*ver; if(vS==11){ sp=.1; c*=mix(.9,1.06,fbm(vP*1.3,g0)); } }
  else { // panelen: cellen, zilveren of zwarte lijst, spiegelt de lucht
    float licht=dot(vK,vec3(.333)); bool blauw=vK.b>vK.r*1.18+.02&&licht>.2; vec3 cel=blauw?vec3(.012,.021,.046):vec3(.012,.014,.02), rand=licht>.27||blauw?vec3(.42,.43,.45):vec3(.035); 
    if(top){ vec2 p=(vL.xy+vM.xy*.5)/vM.xy*vA.yx, f=fract(p), m=vM.xy/vA.yx, d=min(f,1.-f)*m; float r=1.-smoothstep(.018-pix*.5,.018+pix,min(d.x,d.y)); vec2 g=abs(fract(f*(m.x>m.y?vec2(10.,6.):vec2(6.,10.)))-.5)*m/(m.x>m.y?vec2(10.,6.):vec2(6.,10.)); float z=clamp(1.3-pix/.02,0.,1.); c=mix(cel*(.85+.3*h13(vec3(floor(p),id*7.))),cel*2.2+.008,z*smoothstep(max(m.x,m.y)*.05-.012,max(m.x,m.y)*.05,max(g.x,g.y))*.6); c=mix(c,rand,r*clamp(.028/max(pix,.028),.35,1.)); sp=.3*(1.-r*.7); }
    else c=rand*.5; }
  uit=belicht(c,N,vis,gloei,sp); }`;

export const maakLaag = async (G, U) => {
  const { gl } = G, L = await (await fetch(G.map + 'stad/dak/lijst.json?v=304300')).json();
  // licht, mist en schaduw precies zoals bij het maaiveld: neem het gedeelde stuk uit die shader over
  const M = G.P.maaiveld, bron = gl.getShaderSource(gl.getAttachedShaders(M.p).find(s => gl.getShaderParameter(s, gl.SHADER_TYPE) === gl.FRAGMENT_SHADER)), a0 = bron.indexOf('in vec3 vP;'), a1 = bron.indexOf('}', bron.indexOf('bool kern()')) + 1;
  if (a0 < 0 || a1 < 1 || !bron.includes('vec4 belicht(')) throw new Error('licht van het maaiveld niet gevonden');
  const P = G.maak(G.KOP + DAK_V, G.KOP + bron.slice(a0, a1) + DAK_F); await G.gereed(P); G.P.stadsdak = P; G.zetLicht(P); gl.useProgram(P.p);
  for (const u in P.u) { if (u === 'PV' || !M.u[u]) continue; const v = gl.getUniform(M.p, M.u[u]), l = P.u[u]; if (v == null) continue; if (v.length === 16) gl.uniformMatrix4fv(l, false, v); else if (v.length) gl[`uniform${v.length}fv`](l, v); else if (['zonk', 'zonn', 'ruisT', 'lampT'].includes(u)) gl.uniform1i(l, v); else if (typeof v === 'number') gl.uniform1f(l, v); }
  if (P.u.heel) gl.uniform1f(P.u.heel, 0);
  // kubus zonder onderkant: x en y rond het midden, z van 0 tot 1
  const v = []; for (let k = 0; k < 3; k++) for (const t of [0, 1]) { if (k === 2 && !t) continue; const n = [0, 0, 0]; n[k] = t * 2 - 1; const h = [[0, 0], [1, 0], [1, 1], [0, 1]].map(([a, b]) => { const q = [0, 0, 0]; q[k] = t; q[(k + 1) % 3] = a; q[(k + 2) % 3] = b; return [q[0] - .5, q[1] - .5, q[2], ...n]; }); for (const i of t ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2]) v.push(...h[i]); }
  const kubus = G.buffer(new Float32Array(v)), HOEK = v.length / 6;
  const rij = (b, a) => { const o = gl.createVertexArray(); gl.bindVertexArray(o); gl.bindBuffer(gl.ARRAY_BUFFER, kubus); for (const k of [0, 1]) { gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, 3, gl.FLOAT, false, 24, k * 12); } gl.bindBuffer(gl.ARRAY_BUFFER, b); for (const [k, m, q] of [[2, 4, 0], [3, 4, 16], [4, 4, 32], [5, 2, 48]]) { gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, m, gl.FLOAT, false, 56, a * 56 + q); gl.vertexAttribDivisor(k, 1); } gl.bindVertexArray(null); return o; };
  const T = L.vak.map(([x, y, h]) => ({ x: x + 250, y: y + 250, h: h + 4, naam: `${x + 105300}_${y + 424575}`, d: null, bezig: false, mis: 0 }));
  // binnen een tegel op vakken van 125 m, en daarin op soort
  const IC = await fetch(G.map + 'stad/iconen/iconen.json?v=304300').then(a => a.json()).then(d => d.gebouwen.filter(g => g.vervangt.length).map(g => g.vak)).catch(() => []); IC.push([-438, 448, 0, -346, 494, 0], [-347, 425, 0, -313, 494, 0]); // en het oude stadskantoor (stadskantoor.js)
  const RO = await fetch(G.map + 'stad/recon/recon.json?v=304300').then(a => a.json()).then(d => d.gebouwen.filter(g => g.vervangt.length)).catch(() => []); // waar een model naar de bouwtekening staat (stadsrecon.js)
  const laad = async t => { t.bezig = true; try { const q = await G.haal(`${G.map}stad/dak/${t.naam}.bin?v=304300`), b = G.buffer(zonderVlak(zonder(leesDak(q, G.lees16), IC), G.LAAG.recon === 0 ? [] : RO)), r = []; let o = 0;
      for (const [i, j, n] of q.kop.vak) { const c = { x: q.kop.x + i * 125 + 62.5, y: q.kop.y + j * 125 + 62.5, h: t.h, s: [] }; n.forEach((m, s) => { if (m) c.s.push([s, rij(b, o), m]); o += m; }); r.push(c); }
      t.d = { b, r }; G.vuil(); } catch (e) { t.mis++; console.warn('stadsdak', t.naam, e); } t.bezig = false; };
  const weg = t => { gl.deleteBuffer(t.d.b); for (const c of t.d.r) for (const [, o] of c.s) gl.deleteVertexArray(o); t.d = null; };
  // de randen van een tegel: per vak van 125 m en per soort achter elkaar gezet
  const maakRand = t => { const f = randenVan(t.naam); if (!f) return; const x0 = t.x - 250, y0 = t.y - 250, n = f.length / 14, S = SOORT.length, sl = new Uint16Array(n), tel = new Uint32Array(16 * S + 1), q = k => max(0, min(3, Math.floor(k / 125))); for (let i = 0; i < n; i++) { sl[i] = (q(f[i * 14 + 1] - y0) * 4 + q(f[i * 14] - x0)) * S + f[i * 14 + 11]; tel[sl[i] + 1]++; } for (let i = 0; i < 16 * S; i++) tel[i + 1] += tel[i];
    const o = new Float32Array(f.length), p = tel.slice(); for (let i = 0; i < n; i++) o.set(f.subarray(i * 14, i * 14 + 14), p[sl[i]]++ * 14); const b = G.buffer(zonderVlak(zonder(o, IC), G.LAAG.recon === 0 ? [] : RO)), r = []; for (let v = 0; v < 16; v++) { const c = { x: x0 + v % 4 * 125 + 62.5, y: y0 + (v >> 2) * 125 + 62.5, h: t.h, s: [] }; for (let s = 0; s < S; s++) { const a = tel[v * S + s], m = tel[v * S + s + 1] - a; if (m) c.s.push([s, rij(b, a), m]); } if (c.s.length) r.push(c); } t.e = { b, r }; };
  const wegRand = t => { gl.deleteBuffer(t.e.b); for (const c of t.e.r) for (const [, o] of c.s) gl.deleteVertexArray(o); t.e = null; };
  const af = (c, h, oog) => hypot(max(abs(oog[0] - c.x) - h, 0), max(abs(oog[1] - c.y) - h, 0), max(oog[2] - c.h, 0)), KL = G.klein ? .5 : 1; let zaad = 0;
  const vast = (PV, oog) => { if (U.M.omgeving() && U.M.omgeving().heeftThema()) return 0; let n = 0, open = 0;
    for (const t of T) { t.v = af(t, 250, oog); if (t.bezig) open++; if (t.d && t.v > 1100) weg(t); if (t.e && t.v > 600) wegRand(t); }
    for (const t of [...T].sort((a, b) => a.v - b.v)) { if (open >= 4 || t.v > 700 * KL) break; if (!t.d && !t.bezig && t.mis < 3) { open++; laad(t); } }
    for (const t of T) if (!t.e && t.v < VERRAND * KL) { maakRand(t); if (t.e) { G.vuil(); break; } } // een per keer, dan hapert het niet
    const Z = [], kies = (L, ver) => { for (const c of L) { c.v = af(c, 62.5, oog); if (c.v < ver * KL && G.inbeeld(c, PV, 105)) Z.push(c); } }; for (const t of T) { if (t.d && t.v < 640 * KL) kies(t.d.r, 640); if (t.e && t.v < VERRAND * KL) kies(t.e.r, VERRAND); }
    if (!Z.length) return 0; Z.sort((a, b) => a.v - b.v);
    const ls = G.licht(), d = G.cam.d, voet = d < .5, u = P.u; zaad = (zaad + 1) % 97; gl.useProgram(P.p); gl.uniformMatrix4fv(u.PV, false, PV); gl.uniform3fv(u.oog, oog); gl.uniform1f(u.beeldpunt, 2 / (hypot(PV[1], PV[5], PV[9]) * gl.drawingBufferHeight)); if (u.zaad) gl.uniform1f(u.zaad, zaad);
    if (ls && u.weer) gl.uniform4f(u.weer, ls.nat, ls.dek, ls.mist / (voet ? 1 : max(1, d / 160)), max(voet ? 2 : d * .85, min(400, .024 / ls.mist * 3)));
    for (const c of Z) for (const [s, o, m] of c.s) if (c.v < VER[s] * KL) { gl.bindVertexArray(o); gl.drawArraysInstanced(gl.TRIANGLES, 0, HOEK, m); n += m * HOEK / 3; }
    gl.bindVertexArray(null); return n; };
  return { laag: 'gebouwen', vast, herlaad: () => { for (const t of T) { if (t.d) weg(t); if (t.e) wegRand(t); } G.vuil(); }, staat: () => ({ tegels: T.length, geladen: T.filter(t => t.d).length }) };
};
