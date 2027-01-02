// De grond buiten het stationsgebied van dichtbij: laadt per tegel de klassekaart en de kleur van de bestrating (bouw/stadsgrond.py) en
// geeft ze aan de grondshader in grondverf.js. omgeving.js gebruikt maakGrond.
import { maakFijn } from './fotofijn.js?v=304900';
import { ZUINIG } from './zuinig.js?v=304900';
const { abs, max, min, hypot, floor, ceil, cos, sin, PI } = Math;
// hoogte (cm boven -30 m) op het maaiveld van een tegel, met dezelfde driehoeken als raster() in omgeving.js
export const opGrond = (h, n, cel, x, y) => { const u = min(max(x / cel, 0), n - 1.0001), v = min(max(y / cel, 0), n - 1.0001), i = floor(u), j = floor(v), p = u - i, q = v - j, a = h[j * n + i], b = h[j * n + i + 1], c = h[(j + 1) * n + i], d = h[(j + 1) * n + i + 1]; return p >= q ? a + (b - a) * p + (d - b) * q : a + (d - c) * p + (c - a) * q; };
// strepen als driehoeken op het maaiveld: per hoekpunt x, y (m in de tegel) en hoogte (cm); lange strepen in stukken, zodat ze de grond volgen
export const streepVorm = (L, h, n, cel) => { const v = [], zet = (x, y) => v.push(x, y, opGrond(h, n, cel, x, y) + 1.5);
  for (const [x, y, l, r, b, s] of L) { const c = cos(r), d = sin(r), op = (a, w) => zet(x + c * a - d * w, y + d * a + c * w); if (s === 2) { op(l / 2, 0); op(-l / 2, b / 2); op(-l / 2, -b / 2); continue; } // haaientand
    const m = ceil(l / 2.5); for (let i = 0; i < m; i++) { const p = -l / 2 + l * i / m, q = p + l / m, w = b / 2; op(p, -w); op(q, -w); op(q, w); op(p, -w); op(q, w); op(p, w); } } return new Float32Array(v); };
// schakelaar voor stadsbelijning.js: die heeft eigen strepen (dan hier niet) en tekent de verhoogde stoep per tegel met de grondshader
export const EXTRA = { strepen: true, stoep: null };
export const maakGrond = ({ gl, map, klein, vuil, haal, lees16 }) => {
  const R = klein ? 180 : 430, H = 250; let bezig = 0;
  const maak = (b, glad) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, t); if (b) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, b); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([118, 114, 106, 255]));
    for (const [a, v] of [[gl.TEXTURE_MIN_FILTER, glad], [gl.TEXTURE_MAG_FILTER, glad], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, v); return t; };
  const leeg = maak(null, gl.LINEAR), fijn = maakFijn({ gl, klein, uit: ZUINIG, vuil });
  const pak = async (naam, moet) => { const a = await fetch(`${map}stad/grond/${naam}.webp?v=304900`); if (!a.ok) { if (moet) throw new Error('geen grondkaart ' + naam); return null; } return createImageBitmap(await a.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); }; // getallen, dus geen kleuromzetting
  const ST = new Map(); haal(map + 'stad/grond/strepen.bin?v=304900').then(({ kop, B }) => { const k = kop.p.map(p => lees16(B, p, kop.n)); let o = 0; for (const [x, y, n] of kop.tegels) { const L = []; for (let i = o; i < o + n; i++) L.push([k[0][i] / 100, k[1][i] / 100, k[2][i] / 100, k[3][i] / 65535 * 2 * PI, B[kop.b + i] / 100, B[kop.s + i]]); o += n; ST.set(x + '_' + y, L); } vuil(); }).catch(e => console.warn('strepen op de weg', e.message));
  const streep = t => { if (t.gr.v !== undefined) return t.gr.v; const L = ST.get(`${t.x - H}_${t.y - H}`); if (!L) return null; const d = streepVorm(L, t.d.hz, t.d.n, t.d.cel), b = gl.createBuffer(), a = gl.createVertexArray(); gl.bindVertexArray(a); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 12, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 1, gl.FLOAT, false, 12, 8); return t.gr.v = { a, b, n: d.length / 3 }; };
  const los = t => { if (!t.gr) return; if (t.gr.v) { gl.deleteBuffer(t.gr.v.b); gl.deleteVertexArray(t.gr.v.a); } gl.deleteTexture(t.gr.g); if (t.gr.k !== leeg) gl.deleteTexture(t.gr.k); t.gr = null; };
  return {
    fijn,
    beheer(T, oog, doel) { fijn.beheer(oog, doel); for (const t of T) { const v = hypot(max(abs(t.x - oog[0]) - H, 0), max(abs(t.y - oog[1]) - H, 0), max(oog[2] - 10, 0)); if (t.gr && v > R * 1.4) los(t); if (t.gr || t.grBezig || t.grMis || v > R || bezig >= 3) continue;
      t.grBezig = true; bezig++; Promise.all([pak(t.naam, true), pak(t.naam + 'k', false)]).then(([g, k]) => { t.gr = { g: maak(g, gl.NEAREST), k: k ? maak(k, gl.LINEAR) : leeg }; g.close(); if (k) k.close(); vuil(); }).catch(e => { t.grMis = true; console.warn(e.message); }).finally(() => { t.grBezig = false; bezig--; }); } },
    // eigen = deze tegel toont zijn eigen luchtfoto; anders is er geen fijne grond
    bind(p, t, eigen) { const q = eigen && t.gr; gl.uniform1i(p.u.grondT, 19); gl.uniform1i(p.u.kleurT, 20); gl.uniform1f(p.u.grondA, q ? 1 : 0); fijn.zet(p.u, !!eigen); if (!q) return; gl.activeTexture(gl.TEXTURE19); gl.bindTexture(gl.TEXTURE_2D, q.g); gl.activeTexture(gl.TEXTURE20); gl.bindTexture(gl.TEXTURE_2D, q.k); gl.activeTexture(gl.TEXTURE4); },
    // witte strepen, zebra's en haaientanden op de weg, met dezelfde shader als de grond
    strepen(p, Z) { let n = 0; if (EXTRA.stoep) for (const t of Z) { if (!t.gr || !t.d || !t.f || !EXTRA.stoep.heeft(t)) continue; gl.activeTexture(gl.TEXTURE10); gl.bindTexture(gl.TEXTURE_2D, t.d.water); gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, t.f); this.bind(p, t, true); gl.uniform4f(p.u.fv, t.x - H, t.y - H, 2 * H, 2 * H); n += EXTRA.stoep.teken(p, t); }
      if (!EXTRA.strepen) return n; let e = 0; for (const t of Z) { if (!t.gr || !t.d || !t.f) continue; const v = streep(t); if (!v) continue; if (!e) { e = 1; gl.uniform1f(p.u.grof, 1); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-1, -4); gl.vertexAttrib2f(2, 0, 0); } gl.activeTexture(gl.TEXTURE10); gl.bindTexture(gl.TEXTURE_2D, t.d.water); gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, t.f); this.bind(p, t, true);
      gl.uniform4f(p.u.fv, t.x - H, t.y - H, 2 * H, 2 * H); gl.uniform4f(p.u.los, t.x - H, t.y - H, 1, 0); gl.bindVertexArray(v.a); gl.drawArrays(gl.TRIANGLES, 0, v.n); n += v.n / 3; } if (e) { gl.uniform1f(p.u.grof, 0); gl.disable(gl.POLYGON_OFFSET_FILL); } return n; },
    geen: p => { gl.uniform1f(p.u.grondA, 0); fijn.zet(p.u, false); },
  };
};
