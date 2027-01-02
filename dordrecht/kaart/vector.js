// Een kaart uit vlakken in plaats van beeldpunten: scherp op elke schaal en elk perceel is aan te klikken. Nu: het kadaster van 1832 (bouw/kadaster1832.py).
// soort: [wat het was, kleur]. 15 is bebouwd
export const SOORT = [['Straat, kade of onbekend', '#F4EFE3'], ['Weiland', '#DBE7C3'], ['Moestuin', '#E9E3B4'], ['Begraafplaats', '#C9C9B9'], ['Erf', '#EADFCB'], ['Dijk', '#CFC4A8'], ['Bouwland', '#F3E4BF'], ['Bos en grienden', '#A9C08F'], ['Boomgaard', '#CFD99C'], ['Zand', '#F2E6BD'], ['Water', '#A9CBD8'], ['Natte grond', '#C5D8C4'], ['Riet', '#CFE0CF'], ['Hooiland', '#DFE8B6'], ['Siertuin', '#BCD6A0'], ['Gebouw', '#C9725A']];
export const LEGENDA = [15, 4, 2, 14, 8, 6, 1, 13, 7, 12, 5, 10].map(i => SOORT[i]);
const TEGEL = 500;
// een ring staat als verschillen in 1/schaal meter
export const ring = (r, schaal) => { const P = new Float64Array(r.length); let x = 0, y = 0; for (let i = 0; i < r.length; i += 2) { P[i] = (x += r[i]) / schaal; P[i + 1] = (y += r[i + 1]) / schaal; } return P; };
const inRing = (P, x, y) => { let in_ = false; for (let i = 0, j = P.length - 2; i < P.length; j = i, i += 2) if ((P[i + 1] > y) !== (P[j + 1] > y) && x < (P[j] - P[i]) * (y - P[i + 1]) / (P[j + 1] - P[i + 1]) + P[i]) in_ = !in_; return in_; };
export const binnen = (V, x, y) => inRing(V[0], x, y) && !V.slice(1).some(g => inRing(g, x, y));
// oppervlak, omtrek en zwaartepunt van een ring
export const maten = P => { let a = 0, o = 0, u = 0, v = 0; const x0 = P[0], y0 = P[1]; for (let i = 0, j = P.length - 2; i < P.length; j = i, i += 2) { const ax = P[j] - x0, ay = P[j + 1] - y0, bx = P[i] - x0, by = P[i + 1] - y0, k = ax * by - bx * ay; a += k; u += (ax + bx) * k; v += (ay + by) * k; o += Math.hypot(bx - ax, by - ay); } return { m2: Math.abs(a) / 2, om: o, x: x0 + (a ? u / a / 3 : 0), y: y0 + (a ? v / a / 3 : 0) }; };
const kader = P => { let a = Infinity, b = Infinity, c = -Infinity, d = -Infinity; for (let i = 0; i < P.length; i += 2) { a = Math.min(a, P[i]); c = Math.max(c, P[i]); b = Math.min(b, P[i + 1]); d = Math.max(d, P[i + 1]); } return [a, b, c, d]; };
// percelen per vak van 100 m, om snel te vinden wat er op een plek ligt
const rooster = L => { const R = new Map(); for (const p of L) for (let i = Math.floor(p.k[0] / 100); i <= p.k[2] / 100; i++) for (let j = Math.floor(p.k[1] / 100); j <= p.k[3] / 100; j++) { const s = i * 1e4 + j; R.has(s) ? R.get(s).push(p) : R.set(s, [p]); } return (x, y) => (R.get(Math.floor(x / 100) * 1e4 + Math.floor(y / 100)) || []).filter(p => x >= p.k[0] && x <= p.k[2] && y >= p.k[1] && y <= p.k[3] && binnen(p.V, x, y)); };
export const ontleed = D => { const q = vlakken(D); return { ...q, bij: rooster(q.percelen) }; };
const vlakken = D => ({ ...D, grond: D.grond.map(v => v.map(r => ring(r, D.schaal))), water: D.water.map(v => v.map(r => ring(r, D.schaal))), gebouwen: D.gebouwen.map(v => v.map(r => ring(r, D.schaal))),
  percelen: D.percelen.map(([soort, gem, sectie, nr, m2, v]) => { const V = v.map(r => ring(r, D.schaal)), m = maten(V[0]); return { soort, gemeente: D.gemeenten[gem], sectie, nr, m2, V, k: kader(V[0]), x: m.x, y: m.y, smal: 2 * m.m2 / m.om, goed: binnen(V, m.x, m.y) }; }) });
// het perceel op een plek; het kleinste wint
export const perceel = (D, x, y) => D.bij(x, y).sort((a, b) => a.m2 - b.m2)[0] || null;
// ---- tekenen: per vak van 500 m een pad per kleur, zodat slepen vlot blijft ----
const pad = (p, V) => { for (const P of V) { p.moveTo(P[0], P[1]); for (let i = 2; i < P.length; i += 2) p.lineTo(P[i], P[i + 1]); p.closePath(); } };
export const maakTekenaar = D => {
  const T = new Map(), vak = k => { const s = `${Math.floor((k[0] + k[2]) / 2 / TEGEL)},${Math.floor((k[1] + k[3]) / 2 / TEGEL)}`; let t = T.get(s); if (!t) T.set(s, t = { k: [...k], kleur: new Map(), lijn: new Path2D(), huis: new Path2D(), L: [] }); t.k = [Math.min(t.k[0], k[0]), Math.min(t.k[1], k[1]), Math.max(t.k[2], k[2]), Math.max(t.k[3], k[3])]; return t; };
  for (const p of D.percelen) { const t = vak(p.k); if (!t.kleur.has(p.soort)) t.kleur.set(p.soort, new Path2D()); pad(t.kleur.get(p.soort), p.V); pad(t.lijn, p.V); if (p.nr && p.goed && p.soort !== 10) t.L.push(p); }
  for (const V of D.gebouwen) { const k = kader(V[0]), t = vak(k), m = maten(V[0]); pad(t.huis, V); for (const p of D.bij(m.x, m.y)) if (p.soort !== 15) { p.huis = true; if (p.x >= k[0] && p.x <= k[2] && p.y >= k[1] && p.y <= k[3] && binnen(V, p.x, p.y)) p.licht = true; } }
  const grond = new Path2D(), water = new Path2D(); for (const V of D.grond) pad(grond, V); for (const V of D.water) pad(water, V);
  // mid: midden in beeld [x, y] vanaf het nulpunt, r: meters per css-beeldpunt, d: beeldpunten per css-beeldpunt
  return (C, [mx, my], r, W, H, d) => { const Z = [mx - W / 2 * r, my - H / 2 * r, mx + W / 2 * r, my + H / 2 * r], Q = [...T.values()].filter(t => t.k[0] < Z[2] && t.k[2] > Z[0] && t.k[1] < Z[3] && t.k[3] > Z[1]);
    C.save(); C.transform(1 / r, 0, 0, -1 / r, W / 2 - mx / r, H / 2 + my / r); C.fillStyle = SOORT[0][1]; C.fill(grond, 'evenodd'); C.fillStyle = SOORT[10][1]; C.fill(water, 'evenodd');
    for (const t of Q) for (const [s, p] of t.kleur) { C.fillStyle = SOORT[s][1]; C.fill(p, 'evenodd'); }
    C.lineJoin = 'round'; C.strokeStyle = `rgba(74,58,42,${Math.min(.85, Math.max(.14, 1.3 / r))})`; C.lineWidth = Math.min(1, Math.max(.45, 1.1 / r)) * r; for (const t of Q) C.stroke(t.lijn);
    C.fillStyle = SOORT[15][1]; C.strokeStyle = r < 2.5 ? '#6B2F22' : 'transparent'; C.lineWidth = Math.min(1.2, .9 / r) * r; for (const t of Q) { C.fill(t.huis, 'evenodd'); if (r < 2.5) C.stroke(t.huis); } C.restore();
    if (r < .55) { C.font = '500 11px Inter, sans-serif'; C.textAlign = 'center'; C.textBaseline = 'middle'; for (const t of Q) for (const p of t.L) { if (p.smal / r < 9 || p.x < Z[0] || p.x > Z[2] || p.y < Z[1] || p.y > Z[3]) continue; C.fillStyle = p.soort === 15 || p.licht ? '#FFF6EE' : '#3B2F22'; C.fillText(p.nr, W / 2 + (p.x - mx) / r, H / 2 - (p.y - my) / r); } C.textBaseline = 'alphabetic'; } };
};
