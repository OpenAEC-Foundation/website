// De routes van de buslijnen als gekleurde lijnen over de weg. Rijden er meer lijnen door een straat, dan liggen ze naast elkaar.
// Gegevens en kleuren: stadsbus.js en bouw/stadsbus.py. Afspraken: STADSLAGEN.md.
import { laadBus, kleurVan, LIJNKLEUR } from './stadsbus.js?v=304300';
const LIJN_V = `layout(location=0) in vec4 q; layout(location=1) in vec4 r; layout(location=2) in vec4 k; uniform mat4 PV; uniform vec3 oog; uniform float pix; out float rand; flat out vec3 kl; out float dik;
void main(){ float v=distance(oog,q.xyz), b=max(.55,v*pix*1.9), zij=r.w*2.-1.; vec3 P=q.xyz+vec3(r.xy,0.)*(q.w*b*2.1+zij*b*1.45); P+=normalize(oog-P)*min(.5+v*.012,v*.3); rand=zij*1.45; dik=b/(v*pix); kl=k.rgb; gl_Position=PV*vec4(P,1.); }`;
const LIJN_F = `in float rand, dik; flat in vec3 kl; out vec4 uit; void main(){ float a=abs(rand), s=.5/dik; float vul=1.-smoothstep(1.-s,1.+s,a), al=(1.-smoothstep(1.45-s*1.6,1.45,a))*mix(.55,1.,vul); uit=vec4(mix(vec3(.04,.05,.08),kl,vul)*al,al); }`;

// punten voor de band: per lijn en been een strook met links en rechts een punt; geeft per lijn het begin en aantal hoekpunten
export function maakBanden(D, o16) { const V = [], IX = [], deel = new Map(); let w = 0; const per = D.K.kaart.map(([l, b, n]) => { const s = w; w += n; return { l, b: D.been[b], s, n }; });
  for (let l = 0; l < D.K.lijn.length; l++) { const van = IX.length; for (const q of per) { if (q.l !== l) continue; const b = q.b, pt = []; for (let i = 0; i < q.n; i++) pt.push([b.o + min_(i * 2, b.n - 1), (o16[q.s + i] - 100) / 10]); if (pt[pt.length - 1][0] !== b.o + b.n - 1) pt.push([b.o + b.n - 1, pt[pt.length - 1][1]]); if (pt.length < 2) continue;
      pt.forEach(([i, off], j) => { const a = pt[Math.max(0, j - 1)][0], c = pt[min_(pt.length - 1, j + 1)][0], dx = D.X[c] - D.X[a], dy = D.Y[c] - D.Y[a], m = Math.hypot(dx, dy) || 1, k = V.length / 8; for (const zij of [0, 1]) V.push(D.X[i], D.Y[i], D.Z[i] + .25, off, dy / m, -dx / m, l, zij); if (j) IX.push(k - 2, k - 1, k, k - 1, k + 1, k); }); }
    if (IX.length > van) deel.set(D.K.lijn[l][0], [van, IX.length - van]); }
  return { V: new Float32Array(V), IX: new Uint32Array(IX), deel }; }
const min_ = Math.min;

export const maakLaag = async (G, U) => {
  const { gl } = G; let T = null, P = null, alleen = '', aan = false, D = null; const kop = G.UIT_V && G.KOP;
  const bouw = async () => { if (T) return; D = await laadBus(G); if (T) return; const B = maakBanden(D, D.o16); P ||= G.maak(kop + LIJN_V, kop + LIJN_F); const kl = new Uint8Array(B.V.length / 2); for (let i = 0; i < B.V.length / 8; i++) { const c = kleurVan(D.K.lijn[B.V[i * 8 + 6]][0]); for (let q = 0; q < 3; q++) kl[i * 4 + q] = parseInt(c.slice(1 + q * 2, 3 + q * 2), 16); }
    const vb = G.buffer(B.V), kb = G.buffer(kl), ib = G.buffer(B.IX, gl.ELEMENT_ARRAY_BUFFER), vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, vb); for (const l of [0, 1]) { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 4, gl.FLOAT, false, 32, l * 16); } gl.bindBuffer(gl.ARRAY_BUFFER, kb); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 4, gl.UNSIGNED_BYTE, true, 4, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bindVertexArray(null); T = { vao, deel: B.deel, volgorde: [...B.deel.keys()].sort((a, b) => (a in LIJNKLEUR) - (b in LIJNKLEUR)) }; };
  const levend = (PV, S) => { if (!T || !aan) return; gl.useProgram(P.p); gl.uniformMatrix4fv(P.u.PV, false, PV); gl.uniform3fv(P.u.oog, S.oog); gl.uniform1f(P.u.pix, 2 / (S.f * gl.canvas.height) * (gl.canvas.height / (gl.canvas.clientHeight || gl.canvas.height))); gl.enable(gl.BLEND); gl.depthMask(false); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.bindVertexArray(T.vao);
    for (const l of T.volgorde) { if (alleen && l !== alleen) continue; const [a, n] = T.deel.get(l); gl.drawElements(gl.TRIANGLES, n, gl.UNSIGNED_INT, a * 4); } gl.bindVertexArray(null); gl.disable(gl.BLEND); gl.depthMask(true); };
  // keuze voor een enkele lijn, onder het vakje
  const paneel = document.createElement('div'), keus = document.createElement('select'); paneel.hidden = true; keus.setAttribute('aria-label', 'Welke buslijn'); keus.append(new Option('Alle lijnen', '')); for (const l of Object.keys(LIJNKLEUR)) keus.append(new Option('Lijn ' + l, l)); keus.style.maxWidth = '100%'; paneel.append(keus); keus.addEventListener('change', () => { alleen = keus.value; });
  const schakel = async a => { aan = a; paneel.hidden = !a; if (!a) return; try { await bouw(); const n = new Map(D.K.lijn); for (const o of keus.options) if (o.value && n.has(o.value)) o.textContent = `${o.value}: ${n.get(o.value)}`; } catch (e) { console.warn('buslijnen', e); } };
  return { laag: 'buslijnen', knop: 'Buslijnen op de kaart', aan: false, schakel, paneel, levend, legenda: { naam: 'Buslijnen', kleuren: [...Object.entries(LIJNKLEUR).map(([l, k]) => ['Lijn ' + l, k]), ['Andere lijnen', kleurVan('')]], noot: 'De kleuren zijn van ons, niet van de vervoerder.', bron: 'dienstregeling Qbuzz' } };
};
