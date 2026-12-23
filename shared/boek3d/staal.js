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
  // Doorsneden: hoogte h, breedte b, lijf t, flens f.
  const I = (h, b, t = h * .04 + .003, f = h * .06 + .003) => [[-b / 2, 0], [b / 2, 0], [b / 2, f], [t / 2, f], [t / 2, h - f], [b / 2, h - f], [b / 2, h], [-b / 2, h], [-b / 2, h - f], [-t / 2, h - f], [-t / 2, f], [-b / 2, f]];
  const U = (h, b, t = h * .045 + .003, f = h * .06 + .003) => [[0, 0], [b, 0], [b, f], [t, f], [t, h - f], [b, h - f], [b, h], [0, h]];
  const L = (a, b = a, t = .012) => [[0, 0], [b, 0], [b, t], [t, t], [t, a], [0, a]];
  const spiegel = p => p.map(([x, z]) => [-x, z]).reverse();
  // Profiel van a naar b; de onderkant midden van de doorsnede loopt over de lijn, `op` wijst omhoog.
  const ligger = (m, a, b, vorm, { mat = STAAL, op = [0, 0, 1] } = {}) => { const d = eenheid(min3(b, a)), s = eenheid(kruis(d, op)), o = kruis(s, d); m.met(([x, y, z]) => a.map((v, i) => v + s[i] * x + d[i] * y + o[i] * z), () => m.profiel(vorm, 0, hypot(...min3(b, a)), mat)); };
  const moer = (m, r, z0, z1, mat = STAAL) => m.plaat(veelhoek(6, r), z0, z1, mat);
  // Klinknagel: bolle kop naar buiten (langs de z-as van het assenstelsel).
  const klink = (m, r = .018) => m.draaiwerk([[r, 0], [r * .9, r * .45], [r * .5, r * .8], [r * .05, r * .92]], { mat: STAAL, n: 10 });
  // Taps toelopende ronde pijp.
  const schacht = (m, z0, z1, R0, R1, t0, t1, mat = BETON, n = 44) => m.lichaam((u, v, w) => { const a = 2 * PI * u, R = lerp(R0, R1, v) - lerp(t0, t1, v) * (1 - w); return [R * cos(a), R * sin(a), lerp(z0, z1, v)]; }, n, 1, mat, 'v0 v1');
  // Kruisgreep van een kraan, met spindel naar boven.
  const greep = (m, k = 1) => { m.cilinder(.12 * k, .9 * k, STAAL); liggend(m, 0, 0, .95 * k, 'x', () => m.draaiwerk([[.05 * k, -.6 * k], [.1 * k, -.55 * k], [.07 * k, -.2 * k], [.16 * k, 0], [.07 * k, .2 * k], [.1 * k, .55 * k], [.05 * k, .6 * k]], { mat: STAAL, n: 14 })); };
  const ketel = (m, x0, x1, y, z, r, mat = STAAL) => liggend(m, x0, y, z, 'x', () => m.draaiwerk([[r * .5, -r * .16], [r * .85, -r * .08], [r, 0], [r, x1 - x0], [r * .85, x1 - x0 + r * .08], [r * .5, x1 - x0 + r * .16]], { mat, n: 40 }));
  B.staal = { bocht, buis, liggend, I, U, L, spiegel, ligger, moer, klink, schacht, greep, ketel };
})(typeof module === 'object' ? require('./kern.js') : window.boek3d);
