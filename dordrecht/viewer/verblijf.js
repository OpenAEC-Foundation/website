// Een opengewerkt gebouw: het gebouw zelf gaat weg en de woningen, winkels en kantoren erin (verblijfsobjecten uit de BAG) komen ervoor in de plaats.
// De gegevens komen uit verblijf.json (gemaakt door bouw/verblijf.py). De verdeling over de verdiepingen is een schatting.
const { hypot, max, min, abs, round } = Math;
export const KLEUR = { woning: [.93, .78, .52], kantoor: [.42, .64, .86], winkel: [.88, .45, .58], bijeenkomst: [.62, .5, .84], zorg: [.4, .76, .62], onderwijs: [.36, .72, .8], bedrijf: [.72, .62, .5], logies: [.85, .6, .4], overig: [.68, .7, .74] };
const kleurVan = f => KLEUR[f.split(' en ')[0]] || KLEUR.overig, KIES = [.98, .6, .05];
const VS = `#version 300 es
precision highp float; layout(location=0) in vec3 q; layout(location=1) in vec4 k; uniform mat4 PV; out vec4 v; void main(){ v=k; gl_Position=PV*vec4(q,1.); }`, FS = `#version 300 es
precision highp float; in vec4 v; out vec4 uit; void main(){ uit=vec4(v.rgb*v.a,v.a); }`;
// dossier van het archief: vanaf waar je de scans kunt zien
export const inzage = j => j <= 1960 ? 'scans online' : j <= 1980 ? 'digitaal in de studiezaal' : 'op te vragen bij het archief';
const ARCHIEF = 'https://www.regionaalarchiefdordrecht.nl/archief/?mivast=46&mizig=445&miadt=46&milang=nl';
export const zoekArchief = (straat, nr) => `${ARCHIEF}&miview=tbl&mip1=Dordrecht&mip2=${encodeURIComponent(straat)}${nr ? '&mip3=' + nr : ''}`;
export function driehoeken(p) { // een vlak zonder gaten in driehoeken, met de punten linksom
  let a = 0; const n = p.length; for (let i = 0, j = n - 1; i < n; j = i++) a += p[j][0] * p[i][1] - p[i][0] * p[j][1]; const v = [...p.keys()], u = []; if (a < 0) v.reverse();
  const kr = (a, b, c) => (p[b][0] - p[a][0]) * (p[c][1] - p[a][1]) - (p[b][1] - p[a][1]) * (p[c][0] - p[a][0]);
  for (let rond = 0; v.length > 3 && rond < v.length;) { const m = v.length, i = rond % m, a = v[(i + m - 1) % m], b = v[i], c = v[(i + 1) % m]; if (kr(a, b, c) > -1e-9 && !v.some(q => q !== a && q !== b && q !== c && kr(a, b, q) >= 0 && kr(b, c, q) >= 0 && kr(c, a, q) >= 0)) { u.push(a, b, c); v.splice(i, 1); rond = 0; } else rond++; }
  if (v.length >= 3) for (let i = 1; i < v.length - 1; i++) u.push(v[0], v[i], v[i + 1]); return u;
}
export function maakVerblijf(gl, data, PD) {
  const sh = (t, b) => { const s = gl.createShader(t); gl.shaderSource(s, b); gl.compileShader(s); return s; }, prog = gl.createProgram(); gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog); let plek;
  const maakV = () => { const vao = gl.createVertexArray(), b = gl.createBuffer(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, b); for (const [i, n, o] of [[0, 3, 0], [1, 4, 12]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 28, o); } gl.bindVertexArray(null); return { vao, b, n: 0 }; }, zet = (o, v) => { gl.bindBuffer(gl.ARRAY_BUFFER, o.b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.DYNAMIC_DRAW); o.n = v.length / 7; };
  const dicht = maakV(), glas = maakV(), lijn = maakV(), door = maakV(); let P = null, U = [], nr = -1, keus = -1, gat = new Float32Array(2), gatN = 0, gatZ = [0, 0];
  const punten = l => { const u = []; for (let i = 0; i < l.length; i += 2) u.push([l[i] / 10, l[i + 1] / 10]); return u; };
  const inhoud = i => { const q = data.pand[PD.bag[i]]; if (!q) return null; return q.lijst ||= (q.u || []).map(([st, n, pc, fu, m2, stand, vorm], k) => ({ k, i, straat: data.straat[st], nr: n, num: parseInt(n), letter: (n.match(/^\d+([A-Za-z]?)/) || [])[1].toUpperCase(), postcode: pc, functie: data.functie[fu], m2, stand: ['', 'nog niet in gebruik', 'wordt verbouwd'][stand], vorm: vorm.map(([l, ...c]) => ({ l, p: punten(c), a: q.z[0] + l * q.z[1] + .08, b: q.z[0] + (l + 1) * q.z[1] - .1 })), lagen: [...new Set(vorm.map(v => v[0]))].sort((a, b) => a - b), vanaf: q.z[2] })); };
  const bouw = () => {
    const d = [], g = [], l = [], o = []; U.forEach((u, k) => { const gekozen = k === keus, weg = keus >= 0 && !gekozen, tint = .93 + .07 * ((k * 7) % 5 - 2) / 2, kl = gekozen ? KIES : kleurVan(u.functie).map(v => v * tint), al = weg ? .2 : 1, naar = weg ? g : d, r = gekozen ? [1, .95, .8, 1] : weg ? [.1, .12, .18, .25] : [.12, .13, .18, .8];
      for (const v of u.vorm) { const { p, a, b } = v, n = p.length, w = (x, y, z, h) => naar.push(x, y, z, kl[0] * h, kl[1] * h, kl[2] * h, al); let op = 0; for (let e = 0, f = n - 1; e < n; f = e++) op += p[f][0] * p[e][1] - p[e][0] * p[f][1];
        for (const t of (v.d ||= driehoeken(p))) w(p[t][0], p[t][1], b, 1.04); for (const t of v.d) w(p[t][0], p[t][1], a, .5);
        for (let e = 0; e < n; e++) { const s = p[e], t = p[(e + 1) % n], m = hypot(t[0] - s[0], t[1] - s[1]) || 1, nx = (t[1] - s[1]) / m * (op < 0 ? -1 : 1), ny = -(t[0] - s[0]) / m * (op < 0 ? -1 : 1), h = .8 + .16 * (nx * -.45 + ny * -.9), h0 = h * .82; w(...s, a, h0); w(...t, a, h0); w(...t, b, h); w(...s, a, h0); w(...t, b, h); w(...s, b, h); for (const z of [a, b]) l.push(...s, z, ...r, ...t, z, ...r); if (n < 9 || abs(nx * (p[(e + n - 1) % n][1] - s[1]) - ny * (p[(e + n - 1) % n][0] - s[0])) > 0) l.push(...s, a, ...r, ...s, b, ...r); } } });
    if (gatN) for (let e = 0; e < gatN; e++) { const a = [gat[e * 2], gat[e * 2 + 1]], f = (e + 1) % gatN, b = [gat[f * 2], gat[f * 2 + 1]], r = [1, .72, .2, .9]; o.push(...a, gatZ[0] - .1, ...r, ...b, gatZ[0] - .1, ...r); }
    zet(dicht, d); zet(glas, g); zet(lijn, l); zet(door, o);
  };
  const straalOp = (u, o, d, tot) => { let bt = tot; for (const v of u.vorm) { const { p, a, b } = v, n = p.length, in_ = (x, y) => { let c = false; for (let e = 0, f = n - 1; e < n; f = e++) if (p[e][1] > y !== p[f][1] > y && x < (p[f][0] - p[e][0]) * (y - p[e][1]) / (p[f][1] - p[e][1]) + p[e][0]) c = !c; return c; };
    if (abs(d[2]) > 1e-6) for (const z of [a, b]) { const t = (z - o[2]) / d[2]; if (t > .3 && t < bt && in_(o[0] + d[0] * t, o[1] + d[1] * t)) bt = t; }
    for (let e = 0, f = n - 1; e < n; f = e++) { const ex = p[e][0] - p[f][0], ey = p[e][1] - p[f][1], w = d[0] * ey - d[1] * ex; if (abs(w) < 1e-9) continue; const qx = p[f][0] - o[0], qy = p[f][1] - o[1], t = (qx * ey - qy * ex) / w, s = (qx * d[1] - qy * d[0]) / w; if (t > .3 && t < bt && s >= 0 && s <= 1) { const z = o[2] + d[2] * t; if (z >= a && z <= b) bt = t; } } } return bt; };
  const raak = (o, d, tot = 1e9) => { let k = -1, t = tot; U.forEach((u, i) => { const s = straalOp(u, o, d, t); if (s < t) { t = s; k = i; } }); return k < 0 ? null : { t, k }; };
  const tekeningen = (i, u) => { const q = data.pand[PD.bag[i]] || {}, D = k => { const [jaar, titel, code, id, van, tot, letter, wat] = data.dossier[k]; return { jaar, eind: +(jaar.match(/\d{4}/g) || [0]).pop(), titel, wat, van, tot, letter, url: `${ARCHIEF}&miview=ldt&micode=${code}&minr=${id}&miaet=14` }; }, past = d => !u || !d.van || u.num >= d.van && u.num <= d.tot && (!d.letter || d.letter === u.letter); return { scans: (q.s || []).map(k => { const [f, titel, id, mb] = data.scan[k]; return { titel, mb, bestand: '../archief/regionaal-archief-dordrecht/' + f, url: 'https://beeldbank.regionaalarchiefdordrecht.nl/search/detail/id/' + id }; }), nu: (q.d || []).map(D).filter(past), eerder: (q.e || []).map(D).filter(past) }; };
  return {
    inhoud, tekeningen, raak, open: () => nr, keus: () => U[keus] || null, lijst: () => U,
    zet(i) { if (i === nr) { if (keus >= 0) { keus = -1; bouw(); } return; } nr = i; keus = -1; U = i >= 0 && inhoud(i) || []; if (U.length) { const g = data.pand[PD.bag[i]].g; gat = new Float32Array(g.map(v => v / 10)); gatN = g.length / 2; const z = data.pand[PD.bag[i]].z; gatZ = [z[0] + .2, max(PD.z1[i], z[0] + z[1] * z[2]) + 9]; } else gatN = 0; bouw(); },
    kies(k) { keus = k; bouw(); },
    knip(u) { if (!u.gatN) return; gl.uniform1i(u.gatN, gatN); if (gatN) { gl.uniform2fv(u.gatP, gat); let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (let e = 0; e < gatN; e++) { a = min(a, gat[e * 2]); c = max(c, gat[e * 2]); b = min(b, gat[e * 2 + 1]); d = max(d, gat[e * 2 + 1]); } gl.uniform4f(u.gatV, a, b, c, d); gl.uniform2f(u.gatZ, ...gatZ); } },
    teken(PV) { if (!U.length) return; plek ||= gl.getUniformLocation(prog, 'PV'); gl.useProgram(prog); gl.uniformMatrix4fv(plek, false, PV); const doe = (o, w) => { if (o.n) { gl.bindVertexArray(o.vao); gl.drawArrays(w, 0, o.n); } }; gl.disable(gl.BLEND); gl.depthMask(true); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 1); doe(dicht, gl.TRIANGLES); gl.disable(gl.POLYGON_OFFSET_FILL); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); doe(glas, gl.TRIANGLES); doe(lijn, gl.LINES); doe(door, gl.LINES); gl.disable(gl.BLEND); gl.depthMask(true); gl.bindVertexArray(null); },
    // plek voor een nummer: midden op het grootste vlak van de laagste laag
    midden(k) { const u = U[k]; return u.mid ||= (() => { let b = null, bo = 0; for (const v of u.vorm) { let o = 0, x = 0, y = 0; for (let e = 0, f = v.p.length - 1; e < v.p.length; f = e++) { const w = v.p[f][0] * v.p[e][1] - v.p[e][0] * v.p[f][1]; o += w; x += (v.p[f][0] + v.p[e][0]) * w; y += (v.p[f][1] + v.p[e][1]) * w; } if (abs(o) > bo * 1.05) { bo = abs(o); b = [x / (3 * o), y / (3 * o), (v.a + v.b) / 2]; } } return b; })(); },
    maat: () => ({ PV: round(dicht.n + glas.n) })
  };
}
