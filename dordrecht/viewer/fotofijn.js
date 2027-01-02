// De luchtfoto van 8 cm rond de kijker, rechtstreeks van PDOK (Beeldmateriaal Nederland, CC BY 4.0). Net als in een spel schuift er een vast venster mee:
// een textuur van N x N fototegels waar elke tegel zijn vaste hokje heeft (rest na deling door N). Loop je verder, dan komt de nieuwe tegel op de plek van
// de oude. Het geheugen groeit dus nooit, en er wordt alleen geladen wat dichtbij is. Zonder internet blijft de gewone foto staan.
const { floor, min, max, hypot } = Math;
export const RASTER = { x: -285401.92, y: 903401.92, r: 3440.64 }, OORSPRONG = [105300, 424575], JAAR = 2026;
// twee ringen: heel scherp vlakbij, iets grover tot bijna 200 m. hoog = tot die kijkhoogte heeft de ring zin
export const RINGEN = { groot: [{ z: 16, n: 8, hoog: 130 }, { z: 14, n: 8, hoog: 420 }], klein: [{ z: 15, n: 4, hoog: 120 }] };
export const maat = z => RASTER.r / 2 ** z * 256; // meter per tegel
// welke tegels horen bij een plek (meters vanaf het nulpunt van de viewer): kolom en rij van de eerste, n x n stuks
export const venster = (x, y, z, n) => { const m = maat(z); return [Math.round((x + OORSPRONG[0] - RASTER.x) / m - n / 2), Math.round((RASTER.y - y - OORSPRONG[1]) / m - n / 2)]; };
// het stuk van de kaart dat het venster bedekt: x0, y0, x1, y1 vanaf het nulpunt van de viewer
export const vak = ([i, j], z, n) => { const m = maat(z); return [RASTER.x + i * m - OORSPRONG[0], RASTER.y - (j + n) * m - OORSPRONG[1], RASTER.x + (i + n) * m - OORSPRONG[0], RASTER.y - j * m - OORSPRONG[1]]; };
const rest = (a, n) => ((a % n) + n) % n;
// waar een plek in de textuur valt: u = x * s + a, v = -y * s + b (herhaalt elke n tegels)
export const naarTextuur = (z, n) => { const s = 1 / (maat(z) * n); return [s, rest((OORSPRONG[0] - RASTER.x) * s, 1), rest((RASTER.y - OORSPRONG[1]) * s, 1)]; };
export const adres = (z, i, j) => `https://service.pdok.nl/hwh/luchtfotorgb/wmts/v1_0?service=WMTS&request=GetTile&version=1.0.0&layer=${JAAR}_orthoHR&style=default&tilematrixset=EPSG:28992&tilematrix=${String(z).padStart(2, '0')}&tilecol=${i}&tilerow=${j}&format=image/jpeg`;
export const EENHEID = 27;
// voor de grondshader: kleur van de fijne foto en hoeveel die telt (0 = niet geladen); fijnW is dezelfde plek, maar over een paar meter gemiddeld
export const FIJN = L => `uniform highp sampler2DArray fijnT; uniform vec4 fijnV[${L}]; uniform vec3 fijnS[${L}]; uniform float fijnR[${L}];
vec4 fijn(vec2 p, float pix, out vec3 breed){ vec4 c=vec4(0.); breed=vec3(0.); for(int i=${L - 1};i>=0;i--){ vec4 v=fijnV[i]; if(v.z<=v.x) continue; vec2 a=min(p-v.xy,v.zw-p); float w=clamp(min(a.x,a.y)/((v.z-v.x)*.06),0.,1.); if(w<=0.) continue;
    vec3 s=fijnS[i]; vec2 u=vec2(p.x*s.x+s.y,-p.y*s.x+s.z); vec4 q=textureLod(fijnT,vec3(u,i),max(log2(pix/fijnR[i]),0.)), b=textureLod(fijnT,vec3(u,i),log2(3.2/fijnR[i])); w*=smoothstep(.75,.98,q.a)*smoothstep(.5,.9,b.a); if(w<=0.) continue; c=mix(c,vec4(q.rgb/max(q.a,.01),1.),w); breed=mix(breed,b.rgb/max(b.a,.01),w); } return c; }
`;
export const maakFijn = ({ gl, klein, uit = false, vuil }) => {
  const K = klein ? RINGEN.klein : RINGEN.groot, n = K[0].n, PX = n * 256, NIV = Math.log2(PX) + 1, ANI = gl.getExtension('EXT_texture_filter_anisotropic'), t = gl.createTexture(), leeg = new Uint8Array(256 * 256 * 4);
  const bind = () => { gl.activeTexture(gl.TEXTURE0 + EENHEID); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); }, los = () => gl.activeTexture(gl.TEXTURE4);
  bind(); if (uit) gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 1, gl.RGBA8, 1, 1, K.length); else gl.texStorage3D(gl.TEXTURE_2D_ARRAY, NIV, gl.RGBA8, PX, PX, K.length); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, uit ? gl.NEAREST : gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, uit ? gl.NEAREST : gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.REPEAT], [gl.TEXTURE_WRAP_T, gl.REPEAT]]) gl.texParameteri(gl.TEXTURE_2D_ARRAY, a, b); if (ANI && !uit) gl.texParameterf(gl.TEXTURE_2D_ARRAY, ANI.TEXTURE_MAX_ANISOTROPY_EXT, 4); los();
  const R = K.map((k, i) => ({ ...k, i, w: null, hok: new Map(), aan: false })); let bezig = 0, mip = false, mis = 0;
  const schrijf = (i, x, y, b) => { bind(); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, x * 256, y * 256, i, 256, 256, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); los(); mip = true; };
  const V = new Float32Array(4 * K.length), S = new Float32Array(3 * K.length), RES = new Float32Array(K.length); K.forEach((k, i) => { S.set(naarTextuur(k.z, n), i * 3); RES[i] = maat(k.z) / 256; });
  // elk beeld: het venster om de kijker leggen en de dichtstbijzijnde ontbrekende tegels halen
  const beheer = (oog, doel) => { if (uit || mis > 12) return; const hoog = max(0, oog[2]), x = doel ? oog[0] + (doel.x - oog[0]) * min(1, 30 / max(hypot(doel.x - oog[0], doel.y - oog[1]), 1)) : oog[0], y = doel ? oog[1] + (doel.y - oog[1]) * min(1, 30 / max(hypot(doel.x - oog[0], doel.y - oog[1]), 1)) : oog[1];
    for (const r of R) { r.aan = hoog < r.hoog; if (!r.aan) continue; const w = venster(x, y, r.z, n), m = maat(r.z); if (!r.w || w[0] !== r.w[0] || w[1] !== r.w[1]) { r.w = w; V.set(vak(w, r.z, n), r.i * 4); for (const [h, q] of r.hok) if (q.i < w[0] || q.i >= w[0] + n || q.j < w[1] || q.j >= w[1] + n) { r.hok.delete(h); if (q.af) q.af.abort(); schrijf(r.i, rest(q.i, n), rest(q.j, n), leeg); } }
      if (bezig >= 6) continue; const L = []; for (let j = w[1]; j < w[1] + n; j++) for (let i = w[0]; i < w[0] + n; i++) { const h = rest(i, n) + n * rest(j, n); if (!r.hok.has(h)) L.push([hypot((i + .5) * m + RASTER.x - OORSPRONG[0] - x, RASTER.y - (j + .5) * m - OORSPRONG[1] - y), i, j, h]); }
      L.sort((a, b) => a[0] - b[0]); for (const [, i, j, h] of L.slice(0, 6 - bezig)) { const q = { i, j, af: new AbortController() }; r.hok.set(h, q); bezig++; fetch(adres(r.z, i, j), { signal: q.af.signal }).then(a => { if (!a.ok) throw new Error(a.status); return a.blob(); }).then(b => createImageBitmap(b)).then(b => { if (r.hok.get(h) === q) { schrijf(r.i, rest(i, n), rest(j, n), b); mis = 0; vuil(); } b.close(); }).catch(e => { if (e.name !== 'AbortError') { mis++; if (r.hok.get(h) === q) setTimeout(() => { if (r.hok.get(h) === q) r.hok.delete(h); }, 8000); } }).finally(() => { q.af = null; bezig--; if (!bezig) vuil(); }); } }
    if (mip) { mip = false; bind(); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); los(); } };
  const NUL = new Float32Array(4 * K.length); return { lagen: K.length, beheer, zet: (u, aan) => { if (!u.fijnT) return; gl.uniform1i(u.fijnT, EENHEID); const W = V.slice(); R.forEach(r => { if (!r.aan) W.fill(0, r.i * 4, r.i * 4 + 4); }); gl.uniform4fv(u.fijnV || u['fijnV[0]'], aan && !uit ? W : NUL); gl.uniform3fv(u.fijnS || u['fijnS[0]'], S); gl.uniform1fv(u.fijnR || u['fijnR[0]'], RES); }, staat: () => ({ bezig, mis, tegels: R.map(r => [...r.hok.values()].filter(q => !q.af).length) }) };
};
