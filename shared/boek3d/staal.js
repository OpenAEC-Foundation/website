// Buizen, profielstaal, bouten en ander draai- en smeedwerk voor de 3D-modellen. Maten in meters.
(function (B) {
  'use strict';
  const { PI, sin, cos, sqrt, hypot, max, min } = Math, { lerp, veelhoek, STAAL, BETON, HOUT } = B.h;
  const min3 = (a, b) => a.map((v, i) => v - b[i]), plus = (a, b, k = 1) => a.map((v, i) => v + b[i] * k), eenheid = a => { const l = hypot(...a) || 1; return a.map(v => v / l); };
  const kruis = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], punt = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  // Lijn met afgeronde hoeken.
  const bocht = (P, r = .1, n = 6) => P.flatMap((p, i) => {
    if (!i || i === P.length - 1) return [p];
    const a = min3(P[i - 1], p), b = min3(P[i + 1], p), k = min(r, hypot(...a) * .49, hypot(...b) * .49), q = plus(p, eenheid(a), k), s = plus(p, eenheid(b), k);
    return Array.from({ length: n + 1 }, (_, j) => { const t = j / n; return p.map((v, c) => (1 - t) ** 2 * q[c] + 2 * t * (1 - t) * v + t * t * s[c]); });
  });
  // Ronde staaf of buis (wand > 0) langs een lijn.
  const buis = (m, P, r, { mat = STAAL, n = 14, wand = 0 } = {}) => {
    const N = P.length - 1, T = P.map((_, i) => eenheid(min3(P[min(N, i + 1)], P[max(0, i - 1)]))); let u = eenheid(kruis(T[0], Math.abs(T[0][2]) < .9 ? [0, 0, 1] : [1, 0, 0]));
    const A = T.map(t => { u = eenheid(plus(u, t, -punt(u, t))); return [u, kruis(t, u)]; });
    m.lichaam((s, v, w) => { const i = Math.round(v * N), a = 2 * PI * s, R = wand ? lerp(r - wand, r, w) : r * w; return P[i].map((c, k) => c + R * (cos(a) * A[i][0][k] + sin(a) * A[i][1][k])); }, n, N, mat, 'v0 v1');
  };
  // Draai een model zodat z langs x of y komt te liggen, met de oorsprong op x, y, z.
  const liggend = (m, x, y, z, as, bouw) => m.met(as === 'x' ? ([a, b, c]) => [x + c, y + a, z + b] : ([a, b, c]) => [x + b, y + c, z + a], bouw);
  // Doorsneden: hoogte h, breedte b, lijf t, flens f. Een maat uit de staaltabel krijgt het echte profiel uit de bibliotheek
  // (profielen.js); alleen wat daar niet in staat wordt met de opgegeven of geschatte dikten getekend.
  const rond = (P, R) => P.flatMap((p, i) => {
    const r = R[i]; if (!r) return [p]; const n = P.length, a = min3(P[(i + n - 1) % n], p), b = min3(P[(i + 1) % n], p), u = eenheid(a), v = eenheid(b), k = min(r, hypot(...a) * .48, hypot(...b) * .48), h = Math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1]))), c = eenheid([u[0] + v[0], u[1] + v[1]]), q = plus(p, c, k / cos(h / 2)), R1 = k * Math.tan(h / 2), s = plus(p, u, k), t = plus(p, v, k), a0 = Math.atan2(s[1] - q[1], s[0] - q[0]); let da = Math.atan2(t[1] - q[1], t[0] - q[0]) - a0; da -= 2 * PI * Math.round(da / (2 * PI));
    return Array.from({ length: 8 }, (_, j) => [q[0] + R1 * cos(a0 + da * j / 7), q[1] + R1 * sin(a0 + da * j / 7)]);
  });
  const I0 = (h, b, t = h * .04 + .003, f = h * .06 + .003) => { const s = b < h * .7 ? min(f * .45, (b - t) * .035) : 0, r = min(t * 1.2, f * 1.1, (b - t) * .2), e = min(f * .5, r); return rond([[-b / 2, 0], [b / 2, 0], [b / 2, f - s], [t / 2, f + s], [t / 2, h - f - s], [b / 2, h - f + s], [b / 2, h], [-b / 2, h], [-b / 2, h - f + s], [-t / 2, h - f - s], [-t / 2, f + s], [-b / 2, f - s]], [0, 0, e, r, r, e, 0, 0, e, r, r, e]); };
  const U0 = (h, b, t = h * .045 + .003, f = h * .06 + .003) => { const s = min(f * .4, (b - t) * .04), r = min(t * 1.2, f * 1.1, (b - t) * .3), e = min(f * .5, r); return rond([[0, 0], [b, 0], [b, f - s], [t, f + s], [t, h - f - s], [b, h - f + s], [b, h], [0, h]], [0, 0, e, r, r, e, 0, 0]); };
  const L0 = (a, b, t = .012) => { const r = min(t, (min(a, b) - t) * .4), e = min(t * .5, r); return rond([[0, 0], [b, 0], [b, t], [t, t], [t, a], [0, a]], [0, 0, e, r, e, 0]); };
  // Doorsnede die weet welk profiel het is; de naam blijft bij verschuiven en spiegelen behouden en staat in de viewer.
  class Vorm extends Array { map(f) { const r = super.map(f); r.naam = this.naam; return r; } slice(...a) { const r = super.slice(...a); r.naam = this.naam; return r; } }
  const heet = (naam, punten) => { const v = Vorm.from(punten); v.naam = naam; return v; };
  // Zoekt het gewalste profiel bij de maten: hoogte binnen 4,5%, breedte binnen `ruim`, dikte (indien gegeven) binnen 40%. Maten in m of cm.
  const zoek = (reeksen, h, b, t, ruim = .15) => {
    const k = h > 3 ? 10 : 1000; let best = null, d0 = 9;
    for (const naam of reeksen) for (const p of B.profielen?.[naam] || []) {
      const dh = Math.abs(p[1] / (h * k) - 1), db = Math.abs(p[2] / (b * k) - 1), dt = t ? Math.abs(p[3] / (t * k) - 1) : 0, d = dh * 3 + db + dt * .2;
      if (dh < .045 && db < ruim && dt < .4 && d < d0) { d0 = d; best = [naam, ...p.slice(1).map((v, i) => i === 6 ? v : v / k)]; best.naam = p[0]; }
    }
    return best;
  };
  // Echte doorsnede: flenzen onder helling (NP 14%, UNP 8%), afgeronde binnenhoeken en flensranden.
  const Iv = ([, h, b, t, f, r, r2 = 0, g = 0]) => { const e = f - g / 100 * b / 4, i = f + g / 100 * (b / 4 - t / 2); return rond([[-b / 2, 0], [b / 2, 0], [b / 2, e], [t / 2, i], [t / 2, h - i], [b / 2, h - e], [b / 2, h], [-b / 2, h], [-b / 2, h - e], [-t / 2, h - i], [-t / 2, i], [-b / 2, e]], [0, 0, r2, r, r, r2, 0, 0, r2, r, r, r2]); };
  const Uv = ([, h, b, t, f, r, r2 = 0, g = 0]) => { const e = f - g / 100 * b / 2, i = f + g / 100 * (b / 2 - t); return rond([[0, 0], [b, 0], [b, e], [t, i], [t, h - i], [b, h - e], [b, h], [0, h]], [0, 0, r2, r, r, r2, 0, 0]); };
  const Lv = (a, b, t, r, r2) => rond([[0, 0], [b, 0], [b, t], [t, t], [t, a], [0, a]], [0, 0, r2, r, r2, 0]);
  const Tv = ([, h, b, t, f, r, r2, r3]) => { const g = .02, e = f - g * b / 4, i = f + g * b / 4, q = g * h / 2; return rond([[-b / 2, 0], [b / 2, 0], [b / 2, e], [t / 2 + q, i], [t / 2 - q, h], [-t / 2 + q, h], [-t / 2 - q, i], [-b / 2, e]], [0, 0, r2, r, r3, r3, r, r2]); };
  const I = (h, b, t, f) => { const p = zoek(b < h * .6 ? ['NP'] : ['DIN', 'DIFF'], h, b, t, .4); return p ? heet(p.naam, Iv(p)) : I0(h, b, t, f); };
  const U = (h, b, t, f) => { const p = zoek(['UNP'], h, b, t, .25); return p ? heet(p.naam, Uv(p)) : U0(h, b, t, f); };
  const L = (a, b = a, t = undefined) => { const o = Math.abs(b), p = zoek(a === o ? ['L'] : ['LO'], max(a, o), min(a, o), 0), lijst = p && B.profielen[p[0]].filter(q => Math.abs(q[1] / p[1] - q[2] / p[2]) < 1e-6).filter(q => q[1] / 1000 === p[1] || q[1] / 10 === p[1]); if (!p || b < 0) return L0(a, b, t); const k = a > 3 ? 10 : 1000, w = (t ?? max(a, o) / 10) * k, q = lijst.sort((x, y) => Math.abs(x[3] - w) - Math.abs(y[3] - w))[0]; if (!q || t && Math.abs(q[3] / w - 1) > .35) return L0(a, b, t); return Math.abs(max(a, o) * k - q[1]) < 1 && Math.abs(min(a, o) * k - q[2]) < 1 ? heet(q[0], Lv(a, b, q[3] / k, q[4] / k, q[5] / k)) : Lv(a, b, q[3] / k, q[4] / k, q[5] / k); };
  const T = (h, b, t) => { const p = zoek(['T'], h, b, t); return p ? heet(p.naam, Tv(p)) : null; };
  // Profiel met een vast nummer, zoals in de tekening staat: NP(12), UNP(14), DIN(20).
  const nr = (naam, teken) => n => { const p = B.profielen[naam].find(q => q[1] === Math.round(n * 10)); if (!p) throw new Error('geen profiel ' + naam + ' ' + n); return heet(p[0], teken([naam, ...p.slice(1).map((v, i) => i === 6 ? v : v / 1000)])); };
  const NP = nr('NP', Iv), UNP = nr('UNP', Uv), DIN = nr('DIN', Iv);
  const spiegel = p => p.map(([x, z]) => [-x, z]).reverse();
  // Profiel van a naar b; de onderkant midden van de doorsnede loopt over de lijn, `op` wijst omhoog.
  const ligger = (m, a, b, vorm, { mat = STAAL, op = [0, 0, 1] } = {}) => { const d = eenheid(min3(b, a)), s = eenheid(kruis(d, op)), o = kruis(s, d); m.met(([x, y, z]) => a.map((v, i) => v + s[i] * x + d[i] * y + o[i] * z), () => m.profiel(vorm, 0, hypot(...min3(b, a)), mat)); };
  const moer = (m, r, z0, z1, mat = STAAL) => m.plaat(veelhoek(6, r), z0, z1, mat);
  // Klinknagel: bolle kop naar buiten (langs de z-as van het assenstelsel).
  const klink = (m, r = .018) => m.draaiwerk([[r, 0], [r * .9, r * .45], [r * .5, r * .8], [r * .05, r * .92]], { mat: STAAL, n: 16 });
  // Taps toelopende ronde pijp.
  const schacht = (m, z0, z1, R0, R1, t0, t1, mat = BETON, n = 44) => m.lichaam((u, v, w) => { const a = 2 * PI * u, R = lerp(R0, R1, v) - lerp(t0, t1, v) * (1 - w); return [R * cos(a), R * sin(a), lerp(z0, z1, v)]; }, n, 1, mat, 'v0 v1');
  // Kruisgreep van een kraan, met spindel naar boven.
  const greep = (m, k = 1) => m.groep(() => { m.cilinder(.12 * k, .9 * k, STAAL); liggend(m, 0, 0, .95 * k, 'x', () => m.draaiwerk([[.05 * k, -.6 * k], [.1 * k, -.55 * k], [.07 * k, -.2 * k], [.16 * k, 0], [.07 * k, .2 * k], [.1 * k, .55 * k], [.05 * k, .6 * k]], { mat: STAAL, n: 14 })); });
  const ketel = (m, x0, x1, y, z, r, mat = STAAL) => liggend(m, x0, y, z, 'x', () => m.draaiwerk([[r * .5, -r * .16], [r * .85, -r * .08], [r, 0], [r, x1 - x0], [r * .85, x1 - x0 + r * .08], [r * .5, x1 - x0 + r * .16]], { mat, n: 40 }));
  B.staal = { rond, bocht, buis, liggend, I, U, L, T, NP, UNP, DIN, spiegel, ligger, moer, klink, schacht, greep, ketel };
})(typeof module === 'object' ? require('./kern.js') : window.boek3d);
