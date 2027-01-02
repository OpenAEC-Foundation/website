// De regenboogvlakken in de oversteken op het kruispunt voor het station. Hoekpunten en volgorde van de kleuren zijn afgelezen van de luchtfoto van 8 cm (2026).
const { abs, hypot, round } = Math;
// vier hoekpunten in meters (links achter, rechts achter, rechts voor, links voor), langs welke kant de stroken op rij liggen, en de kleuren
const P = 'paars', B = 'blauw', G_ = 'groen', Y = 'geel', O = 'oranje', R = 'rood';
export const VLAK = [
  { h: [[98.1, 42.4], [106.6, 41.1], [106.1, 36.8], [97.4, 38.3]], dwars: false, k: [P, B, G_, Y, O, R, P, B, G_, Y, O, R] },
  { h: [[80.9, 30.9], [85.9, 30.1], [85, 26.3], [80.2, 27.3]], dwars: true, k: [P, B, G_, Y, O, R] },
  { h: [[112.6, 25], [117.4, 24.2], [116.6, 20.5], [112, 21.5]], dwars: true, k: [P, B, G_, Y, O, R] }];
export const KLEUR = { paars: [.3, .12, .36], blauw: [.06, .22, .42], groen: [.1, .33, .16], geel: [.74, .55, .1], oranje: [.7, .25, .05], rood: [.55, .07, .06] };
const meng = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
// elke strook als vierhoek, met de klok mee
export const stroken = V => V.k.map((kleur, i) => { const [a, b, c, d] = V.h, n = V.k.length, s = i / n, t = (i + 1) / n; return { kleur, q: V.dwars ? [meng(a, d, s), meng(b, c, s), meng(b, c, t), meng(a, d, t)] : [meng(a, b, s), meng(a, b, t), meng(d, c, t), meng(d, c, s)] }; });
export const maakLaag = async G => {
  const Z = (x, y) => (G.hoogteKern || G.hoogte)(x, y), { gl, V } = G, MID = [99, 31], S = 22, f = 65535 / (2 * S), Q = VLAK.flatMap(stroken), rij = []; let z0 = null;
  const bouw = () => { const M = [...MID, Z(...MID)]; z0 = M[2];
    for (const kleur in KLEUR) { const L = Q.filter(q => q.kleur === kleur), d = new DataView(new ArrayBuffer(L.length * 48)), id = []; L.forEach(({ q }, j) => { q.forEach(([x, y], i) => { const o = (j * 4 + i) * 12; [x - M[0], y - M[1], Z(x, y) + .03 - M[2]].forEach((e, k) => d.setUint16(o + k * 2, round((e + S) * f), true)); d.setUint16(o + 6, G.LAKM, true); d.setInt8(o + 10, 127); }); id.push(j * 4, j * 4 + 2, j * 4 + 1, j * 4, j * 4 + 3, j * 4 + 2); });
      V['regenboog_' + kleur] = { vb: G.buffer(d.buffer), ib: G.buffer(new Uint32Array(id), gl.ELEMENT_ARRAY_BUFFER), t: id.length, los: [-S, -S, -S, 1 / f] }; rij.push(G.maakRij('regenboog_' + kleur, new Float32Array([...M, 0, ...KLEUR[kleur], 0]))); } };
  const vast = (PV, oog) => { if (!oog || hypot(oog[0] - MID[0], oog[1] - MID[1], oog[2]) > 700) return 0; if (!rij.length || abs(Z(...MID) - z0) > .01) { rij.length = 0; bouw(); }
    const p = G.P.voer; gl.useProgram(p.p); gl.uniformMatrix4fv(p.u.PV, false, PV); gl.uniform3f(p.u.sLo, -1e5, -1e5, -1e3); gl.uniform3f(p.u.sHi, 1e5, 1e5, 1e3); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-3, -6);
    for (const r of rij) { gl.uniform4fv(p.u.los, r.g.los); gl.bindVertexArray(r.vao); gl.drawElementsInstanced(gl.TRIANGLES, r.g.t, gl.UNSIGNED_INT, 0, 1); } gl.disable(gl.POLYGON_OFFSET_FILL); gl.bindVertexArray(null); return Q.length * 2; };
  return { laag: 'straat', vast };
};
