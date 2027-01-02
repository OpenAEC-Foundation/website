// Een lichte shader voor losse voorwerpen die elk beeld opnieuw getekend worden (windmolens, boeien, bakens): hetzelfde zonlicht, dezelfde lucht, mist en
// sneeuw als de rest van de stad, zonder het rekenwerk voor stenen en ramen. De browser vertaalt hem daardoor ook veel sneller dan het volledige licht (G.LF).
// De hoekpuntshader van de laag geeft: out vec3 vP (plek), out vec3 vN (normaal), flat out vec3 vT (kleur, 0 tot 1).
const { min, max } = Math;
const FS = bron => `in vec3 vP, vN; flat in vec3 vT; out vec4 uit; uniform vec3 oog, zon; uniform float beeldpunt; uniform sampler3D ruisT;
${bron}
void main(){ vec3 V=oog-vP; float afst=length(V); V/=afst; vec3 N=normalize(vN); if(dot(N,V)<0.) N=-N; vec3 c=pow(vT,vec3(2.2))*.92; c*=1.-.1*weer.x; c=mix(c,vec3(.72,.76,.84),weer.y*smoothstep(.6,.95,N.z)*.8); float nl=max(dot(N,zon),0.), s=pow(max(dot(N,normalize(V+zon)),0.),60.);
  vec3 L=zonK*nl/3.1416+hemK*(.72+.28*N.z)+mix(grK,hemK*.8,weer.y*.5)*(.62-.38*N.z); vec3 k=mix(c*L+zonK*s*.05,lucht(normalize(vec3(-V.xy,max(-V.z,0.)+.02))),1.-exp(-max(afst-weer.w,0.)*weer.z)); uit=vec4(agx(k*bel),1.); }`;

export const maakEenvoud = async (G, vs) => {
  const { gl } = G, P = G.maak(G.KOP + vs, G.KOP + FS(G.LF.slice(G.LF.indexOf('float h13'), G.LF.indexOf('#ifdef KAMER')))); await G.gereed(P); let vast = false, lucht = null;
  const zet = LS => { const u = P.u; if (!vast) { vast = true; for (const [n, e] of [['hemel', 2], ['ruisT', 3], ['lampT', 11]]) if (u[n]) gl.uniform1i(u[n], e); } if (lucht === LS) return; lucht = LS;
    for (const [n, v] of [['zon', LS.richting], ['zonE', LS.zonR], ['zonK', LS.zonK], ['hemK', LS.hemK], ['grK', LS.grK], ['lZ', LS.zenit], ['lH', LS.horizon], ['lG', LS.gloed]]) if (u[n]) gl.uniform3fv(u[n], v); if (u.bel) gl.uniform1f(u.bel, LS.bel); };
  // klaarzetten voor een beeld; geeft de grootte van een beeldpunt per meter afstand
  const begin = (PV, S) => { const LS = G.licht(), cam = G.cam, u = P.u, pix = 2 / (S.f * gl.drawingBufferHeight); gl.useProgram(P.p); zet(LS); gl.uniformMatrix4fv(u.PV, false, PV); gl.uniform3fv(u.oog, S.oog); if (u.beeldpunt) gl.uniform1f(u.beeldpunt, pix); gl.uniform4f(u.weer, LS.nat, LS.dek, LS.mist / max(1, cam.d / 160), max(cam.d * .85, min(400, .024 / LS.mist * 3))); return pix; };
  return { P, begin };
};
// hoekpunten { p: [x, y, z], k: [r, g, b] 0-255, deel: 0 of 1 } met driehoeken I naar buffers: 20 bytes per punt (plek, normaal + deel, kleur); normalen gemiddeld over de vlakken eromheen
export const inpakken = (P, K, D, I) => {
  const N = P.map(() => [0, 0, 0]); for (let i = 0; i < I.length; i += 3) { const [a, b, c] = [I[i], I[i + 1], I[i + 2]], u = P[b].map((v, k) => v - P[a][k]), v = P[c].map((w, k) => w - P[a][k]), n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; for (const q of [a, b, c]) n.forEach((w, k) => { N[q][k] += w; }); }
  const d = new DataView(new ArrayBuffer(P.length * 20)); P.forEach((p, i) => { const l = Math.hypot(...N[i]) || 1; p.forEach((w, k) => d.setFloat32(i * 20 + k * 4, w, true)); N[i].forEach((w, k) => d.setInt8(i * 20 + 12 + k, Math.round(w / l * 127))); d.setInt8(i * 20 + 15, (D ? D[i] : 0) * 127); K[i].forEach((w, k) => d.setUint8(i * 20 + 16 + k, w)); }); return { d: d.buffer, i: new Uint16Array(I), N };
};
export const bindEenvoud = (gl, b, ib) => { gl.bindBuffer(gl.ARRAY_BUFFER, b); for (const [l, k, t, o] of [[0, 3, gl.FLOAT, 0], [1, 4, gl.BYTE, 12], [2, 4, gl.UNSIGNED_BYTE, 16]]) { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, k, t, l > 0, 20, o); } gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); };
