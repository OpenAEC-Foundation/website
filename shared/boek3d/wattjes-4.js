// 3D-modellen bij Wattjes deel IV: houtverbindingen, meestal uit elkaar geschoven zodat pen en gat te zien zijn.
(function (B) {
  'use strict';
  const { PI, sin, cos, tan, hypot, sign, max, min } = Math, { HOUT, STAAL, MUUR, STEEN, GLAS, LOOD, PAN, GROND, lerp, veelhoek } = B.h;
  const b = .1, d = b / 3;                                                             // houtzwaarte en pendikte

  // ---- Een stuk hout uit rechte delen, zonder naden: de delen sluiten op elkaar aan en ribben die in een
  // doorlopend vlak vallen, gaan eraf. e(punten, van, tot, as) is een veelhoek met dikte langs x, y of z;
  // van en tot mogen een (lineaire) functie van de plaats zijn. `nerf` is de richting van de draad.
  const een = (m, nerf, bouw) => m.groep(() => {
    const D = [], p0 = m.pos.length, l0 = m.lines.length, fn = f => typeof f === 'function' ? f : () => f, min3 = (p, q) => p.map((v, k) => v - q[k]);
    const kr = (p, q) => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]], pt = (p, q) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
    const e = (P, van, tot, as = 'y') => {
      const A = fn(van), C = fn(tot), zet = as === 'y' ? (u, v, w) => [u, w, v] : as === 'z' ? (u, v, w) => [u, v, w] : (u, v, w) => [w, u, v];
      const pb = m.pos.length; m.prisma(P, (u, v, w) => zet(u, v, lerp(A(u, v), C(u, v), w)), HOUT); const lo = [9, 9, 9].map(v => v * 1e3), hi = lo.map(v => -v); for (let i = pb; i < m.pos.length; i++) { lo[i % 3] = min(lo[i % 3], m.pos[i]); hi[i % 3] = max(hi[i % 3], m.pos[i]); }
      const o = m.tf(zet(0, 0, 0)), X = min3(m.tf(zet(1, 0, 0)), o), Y = min3(m.tf(zet(0, 1, 0)), o), Z = min3(m.tf(zet(0, 0, 1)), o), det = pt(X, kr(Y, Z)), N = [kr(Y, Z), kr(Z, X), kr(X, Y)].map(q => q.map(v => v / det));
      D.push({ P, A, C, lo, hi, naar: p => { const q = min3(p, o); return N.map(n => pt(n, q)); } });
    };
    e.blok = (x0, x1, y0, y1, z0, z1) => e([[x0, z0], [x1, z0], [x1, z1], [x0, z1]], y0, y1);
    bouw(e);
    const in_ = (q, p, t) => { const [u, v, w] = q.naar(p), a = q.A(u, v), c = q.C(u, v); if (w < min(a, c) - t || w > max(a, c) + t) return false;
      let r = false; const P = q.P; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [x1, y1] = P[i], [x2, y2] = P[j]; if (y1 > v !== y2 > v && u < (x2 - x1) * (v - y1) / (y2 - y1) + x1) r = !r; const l2 = (x2 - x1) ** 2 + (y2 - y1) ** 2, s = max(0, min(1, ((u - x1) * (x2 - x1) + (v - y1) * (y2 - y1)) / l2)); if (hypot(u - x1 - s * (x2 - x1), v - y1 - s * (y2 - y1)) < t) return true; } return r; };
    // Een rib blijft staan als het hout er rondom niet precies een halve cirkel vult.
    const M = 48, bij = (p, q) => D.filter(k => p.every((v, i) => min(v, q[i]) < k.hi[i] + 3e-4 && max(v, q[i]) > k.lo[i] - 3e-4)), rib = (p, t, D) => { let u = kr(t, Math.abs(t[2]) < .9 ? [0, 0, 1] : [1, 0, 0]); const l = hypot(...u); u = u.map(v => v / l); const v = kr(t, u), s = []; for (let i = 0; i < M; i++) { const h = 2 * PI * (i + .37) / M, q = p.map((c, k) => c + 2e-4 * (cos(h) * u[k] + sin(h) * v[k])); s.push(D.some(k => in_(k, q, 1e-6))); } return !(s.every((q, i) => q !== s[(i + M / 2) % M]) && s.filter((q, i) => q !== s[(i + 1) % M]).length === 2 || s.every(q => q === s[0])); };
    const L = m.lines.splice(l0), gehad = new Set();
    for (let i = 0; i < L.length; i += 6) {
      const p = L.slice(i, i + 3), q = L.slice(i + 3, i + 6), r = min3(q, p), l = hypot(...r); const naam = [p, q].map(a => a.map(v => Math.round(v * 1e5)).join()).sort().join('|'); if (l < 1e-6 || gehad.has(naam)) continue; gehad.add(naam); const N = bij(p, q), T = [0, 1], op = t => p.map((v, k) => v + r[k] * t);
      for (const k of N) { const a = k.naar(p), c = k.naar(q), snij = (f, g) => { if ((f > 0) !== (g > 0)) { const t = f / (f - g); if (t > 1e-4 && t < 1 - 1e-4 && in_(k, op(t), 1e-5)) T.push(t); } };
        k.P.forEach((s, j) => { const w = k.P[(j + 1) % k.P.length], f = x => (w[0] - s[0]) * (x[1] - s[1]) - (w[1] - s[1]) * (x[0] - s[0]); snij(f(a), f(c)); }); for (const f of [k.A, k.C]) snij(a[2] - f(a[0], a[1]), c[2] - f(c[0], c[1])); }
      T.sort((x, y) => x - y); let begin = null; const t = r.map(v => v / l);
      for (let j = 1; j < T.length; j++) { if (T[j] - T[j - 1] < 1e-5) continue; const staat = rib(op((T[j] + T[j - 1]) / 2), t, N); if (staat && begin === null) begin = T[j - 1]; if (!staat && begin !== null) { m.lines.push(...op(begin), ...op(T[j - 1])); begin = null; } }
      if (begin !== null) m.lines.push(...op(begin), ...q);
    }
    for (let i = p0 / 3; i < m.mat.length; i++) m.mat[i] = HOUT; m.nerf(p0, min3(m.tf(nerf), m.tf([0, 0, 0])));
  });
  const X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1], vak = (x0, x1, z0, z1) => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]], sp = P => P.map(([x, z]) => [-x, z]);
  // Bolle veelhoek met ronde gaten [x, z, r]: elk gat deelt de veelhoek in een stuk eronder en een stuk erboven.
  const gaten = (P, H) => H.reduce((S, [x, z, r]) => S.flatMap(p => {
    const zs = p.map(q => q[1]); if (min(...zs) > z - r || max(...zs) < z + r) return [p];
    return [1, -1].map(k => { const uit = [], n = p.length; for (let i = 0; i < n; i++) { const a = p[i], c = p[(i + 1) % n], f = k * (a[1] - z), g = k * (c[1] - z); if (f >= 0) uit.push(a); if (f >= 0 !== g >= 0) { const t = f / (f - g), q = a[0] + (c[0] - a[0]) * t; uit.push([q, z]); if (f >= 0) { const s = a[0] + c[0] > 2 * x ? 1 : -1; for (let j = 0; j <= 16; j++) uit.push([x + s * r * cos(PI * j / 16), z + k * r * sin(PI * j / 16)]); } } } return uit; });
  }), [P]);
  // Assenstelsel met z van p naar q.
  const langs = (m, p, q, bouw) => { const w = q.map((v, k) => v - p[k]), l = hypot(...w), c = w.map(v => v / l), a = Math.abs(c[2]) > .9 ? X : Z, u0 = [a[1] * c[2] - a[2] * c[1], a[2] * c[0] - a[0] * c[2], a[0] * c[1] - a[1] * c[0]], lu = hypot(...u0), u = u0.map(v => v / lu), v = [c[1] * u[2] - c[2] * u[1], c[2] * u[0] - c[0] * u[2], c[0] * u[1] - c[1] * u[0]]; m.met(([x, y, z]) => p.map((o, k) => o + u[k] * x + v[k] * y + c[k] * z), () => bouw(l)); };
  // Moerbout tussen de vlakken p (kop) en q (moer), met ringen; toognagel, spits aan de kant van q.
  const moerbout = (m, p, q, r = .009) => m.groep(() => langs(m, p, q, l => { m.cilinder(r, l + 3.6 * r, STAAL, -.4 * r); for (const [z, h] of [[-.4 * r, .4 * r], [l, .4 * r]]) m.cilinder(3 * r, h, STAAL, z); m.plaat(veelhoek(6, 2 * r), -1.8 * r, -.4 * r, STAAL); m.plaat(veelhoek(6, 2 * r), l + .4 * r, l + 2.2 * r, STAAL); }));
  const nagel = (m, p, q, r = .007) => langs(m, p, q, l => m.draaiwerk([[r * 1.25, 0], [r, l * .12], [r * .8, l * .85], [r * .25, l]], { mat: HOUT, n: 8 }));
  const strip = (m, x0, x1, y0, y1, z, dik, lip) => m.groep(() => { m.blok(x0, x1, y0, y1, min(z, z + dik), max(z, z + dik), STAAL); for (const x of [x0, x1 - Math.abs(dik)]) m.blok(x, x + Math.abs(dik), y0, y1, min(z, z - lip), max(z, z - lip), STAAL); });

  // Stijl met pen op een onderregel, uiteen getrokken over `op`. De pen loopt van x0 tot x1.
  const penGat = (m, { x0 = -b / 2, x1 = b / 2, pen = b, op = .19, toog = true, wig = false } = {}) => {
    const zp = b - pen, v = wig ? .01 : 0, H = toog ? [[(x0 + x1) / 2, b * .56, .0075]] : [];
    een(m, X, e => {
      for (const [p, q] of [[-b / 2, -d / 2], [d / 2, b / 2]]) for (const P of gaten(vak(-.3, .3, 0, b), H)) e(P, p, q);
      e([[-.3, 0], [x0 - v, 0], [x0, b], [-.3, b]], -d / 2, d / 2); e([[x1 + v, 0], [.3, 0], [.3, b], [x1, b]], -d / 2, d / 2); if (zp > 0) e.blok(x0, x1, -d / 2, d / 2, 0, zp);
    });
    m.schuif(0, 0, op, () => een(m, Z, e => {
      e.blok(-b / 2, b / 2, -b / 2, b / 2, b, .48); if (!wig) { for (const P of gaten(vak(x0, x1, zp, b), H)) e(P, -d / 2, d / 2); return; }
      const s = .02, k = .0016, z = b * .28; e.blok(x0, x1, -d / 2, d / 2, z, b); e.blok(x0, x0 + s - k, -d / 2, d / 2, 0, z); e.blok(x0 + s + k, x1 - s - k, -d / 2, d / 2, 0, z); e.blok(x1 - s + k, x1, -d / 2, d / 2, 0, z);
    }));
    if (toog) nagel(m, [H[0][0], -.24, H[0][1]], [H[0][0], -.075, H[0][1]]);
    if (wig) for (const x of [x0 + .02, x1 - .02]) m.profiel([[x - .005, -.13], [x + .005, -.13], [x + .001, -.045], [x - .001, -.045]], -d / 2, d / 2);
  };
  // Twee balken in elkaars verlengde: het zijaanzicht van de linker als veelhoek, de rechter puntgespiegeld.
  const las = (m, punten, { h = .2, dik = .15, uit = .16, op = .1, wig = null } = {}) => {
    m.profiel(punten.map(([x, z]) => [x * h, z * h]), 0, dik);
    m.schuif(uit, 0, op, () => m.profiel(punten.map(([x, z]) => [-x * h, h - z * h]).reverse(), 0, dik));
    // Twee tegen elkaar in geslagen wiggen in een sleuf van l bij k langs de richting a.
    if (wig) { const { l, k, a } = wig, P = (u, v) => [uit / 2 + (u * cos(a) + v * sin(a)) * h, op / 2 + h / 2 + (-u * sin(a) + v * cos(a)) * h]; for (const s of [-1, 1]) m.prisma([[-l / 2, -.05], [-l / 2, dik + .05], [s * l * .16, dik + .05], [-s * l * .16, -.05]].map(([u, y]) => [s * u, s < 0 ? dik - y : y]), (u, y, w) => { const [x, z] = P(u, lerp(-k / 2, k / 2, w)); return [x, y, z]; }, HOUT); }
  };
  // Schoor van 10 x 20 onder 45 graden tussen twee trekbalken van 6 x 20; de voorste en achterste zijn weggeschoven.
  const kruis = (m, { diep = .02, uit = .3, vorm = 'recht', bouten = [[0, 0]] } = {}) => {
    const h = .2, t = .1, k = h / sin(PI / 4), L = (z, s) => [z + s * k / 2, z], W = t / 2 - diep, zak = .028, onder = [[-.446, -h / 2]], boven = [[-.293, h / 2], [-.446, -.054]];
    een(m, [1, 0, 1], e => {
      e([L(-.42, -1), L(-.42, 1), L(.42, 1), L(.42, -1)], -W, W);
      for (const s of [-1, 1]) { const f = (P, a = W) => s > 0 ? e(P, a, t / 2) : e(P, -t / 2, typeof a === 'function' ? (x, z) => -a(x, z) : -a);
        f([L(-.42, -1), L(-.42, 1), L(-h / 2, 1), L(-h / 2, -1)]);
        if (vorm === 'zwaluw') f([L(h / 2, -1), L(h / 2 - zak, 1), L(.42, 1), L(.42, -1)]); else f([L(h / 2, -1), L(h / 2, 1), L(.42, 1), L(.42, -1)]);
        if (vorm === 'loef') f([[0, -h / 2], L(-h / 2, 1), L(h / 2, 1), [0, h / 2]]);
        if (vorm === 'schuin') { const y = (x, z) => W + diep * (x - z + k / 2) / k, P = [L(-h / 2, -1), L(-h / 2, 1), L(h / 2, 1), L(h / 2, -1)]; if (s > 0) e(P, W, y); else e(P, (x, z) => -y(x, z), -W); } }
    });
    for (const s of [-1, 1]) m.schuif(0, s * uit, 0, () => een(m, X, e => {
      const f = (P, a, c) => s > 0 ? e(P, a, c) : e(P, -c, typeof a === 'function' ? (x, z) => -a(x, z) : -a), heel = [...onder, [.52, -h / 2], [.52, h / 2], ...boven]; f(heel, t / 2, W + .06);
      if (vorm === 'zwaluw') f([...onder, [.52, -h / 2], [.52, h / 2], L(h / 2, 1), L(h / 2 - zak, 1), L(h / 2, -1), ...boven], W, t / 2);
      else if (vorm === 'loef') { f([...onder, [0, -h / 2], [0, h / 2], ...boven], W, t / 2); f([L(-h / 2, 1), [.52, -h / 2], [.52, h / 2], L(h / 2, 1)], W, t / 2); }
      else { f([...onder, L(-h / 2, -1), L(h / 2, -1), ...boven], W, t / 2); f([L(-h / 2, 1), [.52, -h / 2], [.52, h / 2], L(h / 2, 1)], W, t / 2); f([L(-h / 2, -1), L(-h / 2, 1), L(h / 2, 1), L(h / 2, -1)], (x, z) => W + diep * (x - z + k / 2) / k, t / 2); }
    }));
    const y = W + .06 + uit; for (const [x, z] of bouten) moerbout(m, [x, y, z], [x, -y, z]);
  };
  // Hoek van twee onderregels, halfhouts of met een haaktand van een vijfde van de hoogte, en de pen van de hoekstijl.
  const hoek = (m, { tand = false, op = .14 } = {}) => {
    const h = tand ? .1 : .12, k = .14, p = tand ? .025 : .02, g = [-p, p, -p, p, -1, 1], z = tand ? h * .4 : h * .5, x = -k / 2 + .4 * k;
    m.stuk([-k / 2, .5, -k / 2, k / 2, 0, h], tand ? [[-1, x, -1, 1, h * .6, 1], [x - .001, k / 2, -1, 1, z, 1], g] : [[-1, k / 2, -1, 1, z, 1], g]);
    m.schuif(0, 0, op, () => m.stuk([-k / 2, k / 2, -k / 2, .5, 0, h], tand ? [[-1, x, -1, k / 2, -1, h * .6], [x - .001, 1, -1, k / 2, -1, z], g] : [[-1, 1, -1, k / 2, -1, z], g]));
    m.schuif(0, 0, 2 * op, () => m.stuk([-k / 2, k / 2, -k / 2, k / 2, h, .42], [], [[-p, p, -p, p, .01, h]]));
  };
  const V = [28, 24];

  const F = {
    '010L-1': ['Houten schuurtje op stenen voet', [-30, 18], 'y', m => {
      const W = 5.66, H = 2.3, N = 3.9, S = [.075, 1.0, 1.93, 3.73, 4.66, W - .075], dakz = x => H + (N - H) * (1 - Math.abs(x - W / 2) / (W / 2)), bl = (...a) => m.blok(...a, HOUT);
      // voet met twee versnijdingen; voor de deur loopt hij onder de vloer door
      for (const [a, c, x, y] of [[0, W, 0, 0], [0, W, 0, W - .22]]) { m.blok(a, c, y, y + .22, -.45, y ? .2 : 0, STEEN); m.blok(a - .1, c + .1, y - .1, y + .32, -.6, -.45, STEEN); m.blok(a - .165, c + .165, y - .165, y + .385, -.75, -.6, STEEN); }
      for (const [a, c] of [[0, S[2]], [S[3], W]]) m.blok(a, c, 0, .22, 0, .2, STEEN);
      for (const x of [0, W - .22]) { m.blok(x, x + .22, .22, W - .22, -.45, .2, STEEN); m.blok(x - .1, x + .32, .32, W - .32, -.6, -.45, STEEN); m.blok(x - .165, x + .385, .385, W - .385, -.75, -.6, STEEN); }
      m.blok(.22, W - .22, .22, W - .22, -.12, 0, GROND);
      const stijl = (x, y, z0, z1, a, c) => bl(x - a / 2, x + a / 2, y - c / 2, y + c / 2, z0, z1);
      for (const y of [.075, W - .075]) { // voor- en achtergevel
        for (const [a, c] of y < 1 ? [[0, S[2]], [S[3], W]] : [[0, W]]) bl(a, c, y - .075, y + .075, .2, .3); bl(0, W, y - .075, y + .075, 2.2, H);
        S.forEach((x, i) => { stijl(x, y, y < 1 && (i === 2 || i === 3) ? 0 : .3, 2.2, i % 5 ? .08 : .15, .15); if (i % 5) stijl(x, y, H, dakz(x) - .05, .08, .15); }); stijl(W / 2, y, H, N - .05, .15, .15);
        for (const s of [0, 1]) { const x = q => s ? W - q : q; bl(min(x(.15), x(S[2])), max(x(.15), x(S[2])), y - .03, y + .03, 1.24, 1.32); m.balk([x(.2), y, .3], [x(.92), y, 2.2], .06, .1); m.balk([x(.05), y, H - .02], [x(W / 2 - .06), y, N - .1], .08, .15); }
      }
      for (const x of [.075, W - .075]) { // langsgevels met raam
        bl(x - .075, x + .075, .15, W - .15, .2, .3); bl(x - .075, x + .075, .15, W - .15, 2.2, H); for (const y of S.slice(1, -1)) stijl(x, y, .3, 2.2, .15, .08); stijl(x, W / 2, .3, 2.2, .15, .08);
        for (const s of [0, 1]) { const y = q => s ? W - q : q; bl(x - .03, x + .03, min(y(.15), y(S[2])), max(y(.15), y(S[2])), 1.24, 1.32); m.balk([x, y(.2), .3], [x, y(.92), 2.2], .06, .1); }
        bl(x - .06, x + .06, S[2], S[3], 1.42, 1.5); for (const [a, c] of [[S[2] + .04, W / 2 - .04], [W / 2 + .04, S[3] - .04]]) m.groep(() => { m.blok(x - .005, x + .005, a, c, 1.5, 2.2, GLAS); for (let i = 0; i <= 4; i++) { const y = lerp(a + .02, c - .02, i / 4), r = i % 4 ? .012 : .025; bl(x - .02, x + .02, y - r, y + r, 1.5, 2.2); } for (const z of [1.52, 1.85, 2.18]) bl(x - .02, x + .02, a, c, z - .015, z + .015); }); }
      for (const y of [S[2], S[3]]) { // de twee spanten: dubbele trekbalk, benen, makelaar, hanenbalken en schoren
        for (const s of [-1, 1]) { bl(0, W, y + s * .065 - .032, y + s * .065 + .032, 2.24, 2.4); bl(1.45, W - 1.45, y + s * .065 - .032, y + s * .065 + .032, 3.0, 3.14); m.balk([W / 2 + s * (W / 2 - .02), y, H], [W / 2 + s * .05, y, N - .12], .066, .165); m.balk([W / 2 + s * (W / 2 - .12), y, 1.55], [W / 2 + s * (W / 2 - 1.0), y, dakz(1.0) - .1], .064, .15); moerbout(m, [W / 2 + s * 2.35, y - .1, 2.32], [W / 2 + s * 2.35, y + .1, 2.32], .012); }
        bl(W / 2 - .075, W / 2 + .075, y - .032, y + .032, 2.1, N - .02); }
      // nok, gordingen en het beschot op het verste dakvlak; planken op achtergevel en linkergevel
      bl(W / 2 - .033, W / 2 + .033, -.15, W + .15, N - .1, N + .07); for (const f of [.34, .68]) for (const s of [-1, 1]) { const x = W / 2 + s * W / 2 * (1 - f); m.balk([x, -.15, dakz(x) + .1], [x, W + .15, dakz(x) + .1], .065, .165, { op: [s * .49, 0, .87] }); }
      m.dakvlak([[-.25, -.2, H + .11], [-.25, W + .2, H + .11], [W / 2, W + .2, N + .25], [W / 2, -.2, N + .25]], { dik: .03, mat: HOUT });
      m.groep(() => { for (let z = .15; z < 2.25; z += .17) { m.balk([-.045, 0, z + .09], [-.045, W, z + .09], .025, .19, { op: [.12, 0, 1] }); m.balk([0, W + .045, z + .09], [W, W + .045, z + .09], .025, .19, { op: [0, -.12, 1] }); } });
      m.groep(() => { for (const [a, c] of [[S[2] + .04, W / 2 - .005], [W / 2 + .005, S[3] - .04]]) { for (let i = 0; i < 6; i++) bl(lerp(a, c, i / 6), lerp(a, c, (i + 1) / 6) - .004, .02, .045, .04, 2.18); for (const z of [.2, 1.05, 1.95]) bl(a, c, .045, .075, z, z + .14); } }); }],
    '011R-19': ['Pen-en-gatverbinding van stijl en onderdorpel', V, 'y', m => penGat(m, { pen: b * .88 })],
    '011R-20': ['Blinde pen en gat', V, 'y', m => penGat(m, { pen: b * .66 })],
    '012L-22': ['Getoogde pen-en-gatverbinding', V, 'y', m => penGat(m)],
    '012L-24': ['Gemenageerde pen', V, 'y', m => penGat(m, { x0: -b / 2 + .001, x1: .018, pen: b * .9 })],
    '012L-23': ['Opgewigde pen', [28, 14], 'y', m => penGat(m, { toog: false, wig: true, op: .2 })],
    '012R-25': ['Tussenregel aan stijl met pen en ingelaten borst', [34, 20], 'y', m => {
      const r = b / 2, in_ = .015, onder = [[-r, -.34], [r, -.34], [r, -r], [-r, -r]], boven = [[-r, r], [r, r], [r, .34], [-r, .34]];
      een(m, Z, e => { e(onder, -r, r); e(boven, -r, r); for (const [p, q] of [[-r, -d / 2], [d / 2, r]]) e([[-r + in_, -r], [r - in_, -r], [r, r], [-r, r]], p, q); });
      for (const k of [1, -1]) m.schuif(k * .15, 0, 0, () => een(m, X, e => { const q = P => k > 0 ? P : sp(P); e(q([[r - in_, -r], [.4, -r], [.4, r], [r, r]]), -r, r); e(q([[.004, -r], [r - in_, -r], [r, r], [.004, r]]), -d / 2, d / 2); })); }],
    '013R-28': ['Pen en gat met spie-opsluiting', [28, 22], 'y', m => { const r = b / 2, u = .25, g = [-r - d, -r + .004];
      een(m, Z, e => { e.blok(-r, r, -r, r, -.3, -r); e.blok(-r, r, -r, r, r, .32); for (const [p, q] of [[-r, -d / 2], [d / 2, r]]) e([[-r, -r], [r - .02, -r], [r, r], [-r, r]], p, q); });
      m.schuif(u, 0, 0, () => een(m, X, e => { e([[r - .02, -r], [.42, -r], [.42, r], [r, r]], -r, r); const D = d / 2; e([[g[1], -r], [r - .02, -r], [r, r], [g[1], r]], -D, D); e.blok(-r - .11, g[0], -D, D, -r, r); e.blok(g[0], g[1], -D, D, -r, -d / 2); e.blok(g[0], g[1], -D, D, d / 2, r); }));
      m.schuif(u, -.18, 0, () => m.plaat([[g[1] - .001, -.075], [g[1] - .001, .075], [g[0] + .008, .075], [g[0] - .006, -.075]], -d / 2 + .001, d / 2 - .001)); }],
    '013R-29': ['Pen-en-gat-en-tand voor stijl en schuine bovenregel', [30, 16], 'y', m => {
      const r = b / 2, z = x => x * tan(PI / 6), t = .02, H = [[-.022, .012, .0065], [.024, .045, .0065]], pen = [[-r, z(-r)], [r, z(r) + t], [r - .012, z(r) + .062], [-r + .002, z(-r) + .048]], lijf = [[-.3, .3], [.3, .3]], h = .15;
      een(m, Z, e => { e([[-r, -.4], [r, -.4], [r, z(r) + t], [-r, z(-r)]], -r, r); for (const P of gaten(pen, H)) e(P, -d / 2, d / 2); });
      m.schuif(0, 0, .17, () => een(m, [1, 0, tan(PI / 6)], e => { e([[-.32, z(-.32)], [-r, z(-r)], [-r, z(-r) + h], [-.32, z(-.32) + h]], -r, r); e([[r, z(r)], [.32, z(.32)], [.32, z(.32) + h], [r, z(r) + h]], -r, r);
        for (const [p, q] of [[-r, -d / 2], [d / 2, r]]) for (const P of gaten([pen[0], pen[1], [r, z(r) + h], [-r, z(-r) + h]], H)) e(P, p, q); e([pen[0], pen[3], pen[2], pen[1], [r, z(r) + h], [-r, z(-r) + h]], -d / 2, d / 2); }));
      for (const [x, y] of H) nagel(m, [x, -.24, y + .17], [x, -.08, y + .17], .006); }],
    '013R-30': ['Middenstijl met twee schuine bovenregels en nokgording', [30, 16], 'y', m => middenstijl(m)],
    '014L-31': ['Middenstijl met twee schuine bovenregels, variant', [30, 16], 'y', m => middenstijl(m, true)],
    '014L-32': ['Halfhoutse overkeping van schoor en tussenregel', [52, 18], 'y', m => {
      // de kepen lopen niet van hoek tot hoek: elke borst begint haaks en gaat dan schuin naar de volgende hoek
      const T = [0, .088], R = [.057, 0], O = [0, -.088], L = [-.057, 0], l = [-.034, .004], r = [.034, -.004], t = [.004, .058], o = [-.004, -.058], u = [.543, .84], w = .055, ver = (p, s) => [p[0] + u[0] * s, p[1] + u[1] * s];
      const lid = y => een(m, [u[0], 0, u[1]], e => { const La = ver(L, -.34), Oa = ver(O, -.297), Tb = ver(T, .297), Rb = ver(R, .34); e([La, Oa, O, R, r, Rb, Tb, T, l, L].filter(p => p !== r && p !== l), y, y + w); e([La, Oa, O, o, L], y - w, y); e([T, t, R, Rb, Tb], y - w, y); });
      lid(0); m.schuif(0, -.32, 0, () => m.met(([x, y, z]) => [-x, -y, z], () => lid(0))); }],
    '014R-34': ['Hoekverbinding van onderregels en hoekstijl, halfhouts', [38, 28], 'y', m => hoek(m)],
    '015L-35': ['Hoekverbinding van onderregels met haaktand en hoekstijl', [38, 28], 'y', m => hoek(m, { tand: true })],
    '015L-37a': ['Pen en slobgat', [38, 26], 'z', m => { m.stuk([0, .5, 0, .14, 0, .1], [[-1, .14, -1, 1, .033, .067]]); m.schuif(-.2, 0, 0, () => m.stuk([0, .14, -.36, .14, 0, .1], [[-1, 1, 0, 1, -1, .033], [-1, 1, 0, 1, .067, 1]])); }],
    '015L-37b': ['Pen en verstekborst', [150, 32], 'z', m => verstek(m, false)],
    '015R-37c': ['Blinde pen met verstekborst', [150, 32], 'z', m => verstek(m, true)],
    '016L-41': ['Overkeping van schoor en trekbalken, zwaluwstaart', [52, 20], 'y', m => kruis(m, { vorm: 'zwaluw' })],
    '016L-42': ['Overkeping met rechte loef', [52, 20], 'y', m => kruis(m, { vorm: 'loef', bouten: [[-.08, -.046], [.084, .046]] })],
    '016R-44': ['Schuine overkeping', [52, 20], 'y', m => kruis(m, { vorm: 'schuin' })],
    '016R-45': ['Korbeel en stijl', [46, 16], 'y', m => { // de wangen van de korbeel vallen in twee schuin verdiepte kepen, de dam ertussen past in een groef
      const t = .1, k = t / 3, v = .016, u = .24; een(m, Z, e => { e([[0, -.36], [t, -.36], [t, .3], [0, .3]], k, 2 * k); for (const y of [0, 2 * k]) e([[0, -.36], [t, -.36], [t, .3], [0, .3], [0, 0], [v, -.2], [0, -.2]], y, y + k); });
      m.schuif(-u, 0, 0, () => een(m, [-.485, 0, .873], e => { const P = [[0, 0], [-.118, .213], [-.2035, .1668], [0, -.2]]; e(P, k, 2 * k); for (const y of [0, 2 * k]) e([[v, -.2], ...P], y, y + k); }));
      const z = -.012; m.blok(-u - .117, -u - .085, .02, .08, z - .03, z + .02, STAAL); moerbout(m, [-u - .117, t / 2, z], [t, t / 2, z], .008); }],
    '016R-46': ['Hangstijl en trekbalken', [30, 14], 'y', m => { const w = .075, c = .0275, y = .0825, T = .145;
      een(m, Z, e => { e.blok(-w, w, -c, c, .025, .62); for (const s of [-1, 1]) e([[s * c, T + .012], [s * y, T + .012], [s * y, .405], [s * (y - .012), .42], [s * c, .42]], -w, w, 'x'); });
      for (const s of [-1, 1]) { m.blok(-.3, .3, min(s * c, s * y), max(s * c, s * y), 0, T, HOUT); const Y0 = s * y, Y1 = s * (y + .009), P = (P2) => m.profiel(P2, min(Y0, Y1), max(Y0, Y1), STAAL);
        m.groep(() => { P([[-.02, .37], [-.022, .345], ...oog(.315, 1), [-.022, .285], [-.022, .225], ...oog(.195, 1), [-.022, .165], [-.022, .06], [-.008, .04], [.008, .04], [.022, .06], [.022, .165], ...oog(.195, -1), [.022, .225], [.022, .285], ...oog(.315, -1), [.022, .345], [.02, .37]].reverse()); m.schuif(0, s * (y + .0045), 0, () => { m.cilinder(.008, .115, STAAL, -.06); m.plaat(veelhoek(6, .015), -.032, -.016, STAAL); }); }); }
      m.blok(-.03, .03, -.125, .125, -.014, 0, STAAL); for (const z of [.195, .315]) moerbout(m, [0, y + .009, z], [0, -y - .009, z], .0085); }],
    '016R-47': ['Moerbout met volgplaatje', [30, 14], 'y', m => { const zes = r => veelhoek(6, r); m.cilinder(.01, .12, STAAL, 0); m.plaat(zes(.02), -.013, 0, STAAL); m.plaat(zes(.02), .085, .103, STAAL); m.cilinder(.026, .004, STAAL, .078); for (let i = 0; i < 12; i++) m.ring(.0095, .0016, .07 + i * .004, .072 + i * .004, STAAL); }],
    '017L-48': ['Rechte liplas', V, 'y', m => las(m, [[-2.5, 0], [1.25, 0], [1.25, .5], [-1.25, .5], [-1.25, 1], [-2.5, 1]])],
    '017L-49': ['Rechte haakliplas', V, 'y', m => las(m, [[-2.5, 0], [1.2, 0], [1.2, .6], [0, .6], [0, .4], [-1.2, .4], [-1.2, 1], [-2.5, 1]])],
    '017L-50': ['Liplas met visbekborsten', V, 'y', m => { las(m, [[-2.5, 0], [1.25, 0], [1.05, .25], [1.25, .5], [-1.25, .5], [-1.05, .75], [-1.25, 1], [-2.5, 1]]); }],
    '017L-51': ['Liplas met schuine borsten', V, 'y', m => las(m, [[-2.5, 0], [1.15, 0], [1.35, .5], [-1.35, .5], [-1.15, 1], [-2.5, 1]])],
    '017R-53': ['Rechte haakliplas met tanden en wiggen', V, 'y', m => las(m, [[-2.7, 0], [1.5, 0], [1.5, .4], [1.7, .4], [1.7, .6], [.2, .6], [.2, .4], [-1.7, .4], [-1.7, .6], [-1.5, .6], [-1.5, 1], [-2.7, 1]], { wig: { l: .4, k: .2, a: 0 } })],
    '017R-55': ['Rechte en schuine stuiknaad met platen en bouten', [28, 20], 'y', m => { for (const [y, s] of [[.42, 0], [0, .045]]) m.schuif(0, y, 0, () => {
      m.profiel([[-.62, 0], [s - .002, 0], [-s - .002, .2], [-.62, .2]], 0, .15); m.profiel([[s + .002, 0], [.62, 0], [.62, .2], [-s + .002, .2]], 0, .15);
      strip(m, -.5, .5, .04, .11, .2, .01, .025); strip(m, -.5, .5, .04, .11, 0, -.01, -.025); for (const x of [-.42, -.14, .14, .42]) moerbout(m, [x, .075, -.01], [x, .075, .21], .01); }); }],
    '017R-56': ['Schuine liplas', V, 'y', m => las(m, [[-2.5, 0], [1.3, 0], [1.3, .2], [-1.3, .8], [-1.3, 1], [-2.5, 1]])],
    '017R-57': ['Schuine haaklas', V, 'y', m => las(m, [[-2.7, 0], [1.5, 0], [1.5, .16], [.07, .6], [-.07, .4], [-1.5, .84], [-1.5, 1], [-2.7, 1]].map(([x, z]) => [x === .07 ? .03 : x === -.07 ? -.03 : x, z]))],
    '017R-58': ['Schuine haaklas met wiggen', V, 'y', m => { const a = .28, u = (s, n) => [s * cos(a) + n * sin(a), .5 - s * sin(a) + n * cos(a)], E = u(1.65, .1), k = E[1] / cos(a), G = [E[0] - k * sin(a), 0], om = ([x, z]) => [-x, 1 - z]; las(m, [[-2.9, 0], G, E, u(.2, .1), u(.2, -.1), om(E), om(G), [-2.9, 1]], { wig: { l: .4, k: .2, a } }); }],
    '017R-59': ['Hoekverbinding van twee stijlen en twee regels met korbelen', [40, 16], 'z', m => { const t = .14, r = t / 2, v = .015, u = .13, bus = (s, z0, z1) => s ? [-.02, .02, r - .05, 1, z0, z1] : [r - .05, 1, -.02, .02, z0, z1], keep = (s, q) => s ? [q > 0 ? .02 : -.05, q > 0 ? .05 : -.02, r - v, 1, -.42, -.14] : [r - v, 1, q > 0 ? .02 : -.05, q > 0 ? .05 : -.02, -.42, -.14];
      m.stuk([-r, r, -r, r, -.56, 0], [bus(0, -.14, 1), bus(1, -.14, 1), ...[0, 1].flatMap(s => [-1, 1].map(q => keep(s, q)))]); m.stuk([-r, r, -r, r, .002, .42]);
      for (const s of [0, 1]) m.met(([x, y, z]) => s ? [y, x, z] : [x, y, z], () => {
        m.schuif(u, 0, 0, () => { m.stuk([r, .42, -r, r, -.14, 0], [], [[r - .05, r, -.02, .02, -.14, 0]]); m.schuif(0, 0, -.06, () => een(m, [.6, 0, .8], e => { e([[r, -.42], [r + .05, -.42], [.27, -.14], [r, -.14]], -.05, .05); for (const q of [-1, 1]) e.blok(r - v, r, min(q * .02, q * .05), max(q * .02, q * .05), -.42, -.14); })); });
        // strip met vier bouten over de naad tussen beide stijlen
        m.groep(() => { m.blok(-r - .012, -r, -.03, .03, -.2, .2, STAAL); for (const z of [-.16, -.055, .055, .16]) langs(m, [-r - .012, 0, z], [-r - .1, 0, z], () => { m.cilinder(.02, .004, STAAL); m.plaat(veelhoek(6, .017), .004, .02, STAAL); m.cilinder(.009, .032, STAAL); }); }); }); }],
    '023R-95': ['Dubbele pen', [32, 28], 'y', m => { m.stuk([-.06, .06, 0, .2, -.36, 0], [], [[-.06, .06, .03, .07, 0, .14], [-.06, .06, .13, .17, 0, .14]]); m.schuif(0, 0, .24, () => m.stuk([-.35, .35, 0, .2, 0, .14], [[-.06, .06, .03, .07, -1, 1], [-.06, .06, .13, .17, -1, 1]])); }],
    '023R-96': ['Pen en gat met lip', [32, 16], 'y', m => { const w = .055, D = .15, L = .05; m.blok(-.35, .35, .006, D - .006, -.2, -.004, HOUT); m.groep(() => { m.blok(-.35, .35, 0, D, -.004, 0, LOOD); for (const y of [0, D - .005]) m.blok(-.35, .35, y, y + .005, -.2, -.004, LOOD); });
      m.stuk([-.35, .35, 0, D, 0, .08], [[-w, w, D / 3, 2 * D / 3, -1, 1]]);
      m.schuif(0, 0, .22, () => een(m, Z, e => { e.blok(-w, w, 0, D, .08, .42); e.blok(-w, w, D / 3, 2 * D / 3, 0, .08); e([[0, .42], [-L, .42], [-L, .022], [-L + .004, .013], [-L + .012, .01], [0, .01]], -w, w, 'x'); })); }],
    '024R-100': ['Raveling voor een balklaag', [-24, 36], 'z', m => { const w = .08, H = .2, B0 = 3.5, D = 4.6, gat = 2.35, Yb = [.25, .9, 1.55, 2.13, 2.71, 3.29, 3.87, 4.4];
      // muren aan drie zijden, balken op de muren; tussen twee doorgaande balken ligt de raveelbalk met de korte balken
      for (const [x0, x1, y0, y1] of [[-.24, 0, -.1, D + .24], [B0, B0 + .24, -.1, D + .24], [0, B0, D, D + .24]]) { m.blok(x0, x1, y0, y1, -.5, 0, STEEN); m.blok(x0 - (x0 < 0 ? 0 : -.12), x1 - (x0 < 0 ? .12 : 0), y0 + (y0 > 1 ? .12 : 0), y1, 0, H, STEEN); }
      const spie = (x, y, as) => m.met(([a, c, z]) => as ? [x + c, y + a, z] : [x + a, y + c, z], () => m.profiel([[0, -.01], [.02, -.01], [.045, H + .03], [0, H + .03]], -.013, .013));
      Yb.forEach((y, i) => { const kort = i > 2 && i < 6; if (!kort) { const r = i === 2 || i === 6; m.stuk([-.12, B0 + .12, y - w / 2, y + w / 2, 0, H], r ? [[gat, gat + w, y - 1, y + 1, H / 3, 2 * H / 3]] : []); return; }
        // verloren lip: boven tot twee derde in de raveelbalk, onder een oplegging van een vijfde
        een(m, X, e => { e.blok(-.12, gat, y - w / 2, y + w / 2, 0, H); e([[gat, H / 3], [gat + .018, H / 3], [gat + .018, H * .72], [gat + w * .66, H], [gat, H]], y - w / 2, y + w / 2); }); });
      een(m, Y, e => { const y0 = Yb[2] + w / 2, y1 = Yb[6] - w / 2; let y = y0; for (const c of Yb.slice(3, 6)) { e.blok(gat, gat + w, y, c - w / 2, 0, H); e([[gat, 0], [gat + w, 0], [gat + w, H], [gat + w * .66, H], [gat + .018, H * .72], [gat + .018, H / 3], [gat, H / 3]], c - w / 2, c + w / 2); y = c + w / 2; } e.blok(gat, gat + w, y, y1, 0, H);
        e.blok(gat, gat + w, y0 - w - .16, y0, H / 3, 2 * H / 3); e.blok(gat, gat + w, y1, y1 + w + .16, H / 3, 2 * H / 3); });
      m.schuif(gat + w / 2, Yb[2] - w / 2, 0, () => m.met(([x, y, z]) => [y, -x, z], () => m.profiel([[0, .02], [.03, .02], [.045, H - .02], [0, H - .02]], -.014, .014))); m.schuif(gat + w / 2, Yb[6] + w / 2, 0, () => m.met(([x, y, z]) => [y, x, z], () => m.profiel([[0, .02], [.03, .02], [.045, H - .02], [0, H - .02]], -.014, .014))); }],
    '025L-106': ['Moer- en kinderbalken met zwaluwstaart', [34, 34], 'z', m => { const w = .1, H = .27, h = .115, k = .055, z = H - h * .55, q = [.075, .015], nek = .03, eind = .05;
      // aan beide kanten een inkeping van een paar centimeter en daarachter de zwaluwstaart, halve balkhoogte diep
      een(m, Y, e => { e.blok(-w, w, -.45, .45, 0, H - h); e.blok(-w, w, -.45, -k, H - h, H); e.blok(-w, w, k, .45, H - h, H); e.blok(-q[0], q[0], -k, k, H - h, z); e.blok(-q[1], q[1], -k, k, z, H); for (const s of [-1, 1]) for (const c of [-1, 1]) e([[s * q[0], c * nek], [s * q[1], c * eind], [s * q[1], c * k], [s * q[0], c * k]], z, H, 'z'); });
      for (const s of [-1, 1]) m.schuif(s * .1, 0, .13, () => een(m, X, e => { e.blok(min(s * q[0], s * .55), max(s * q[0], s * .55), -k, k, H - h, H); e([[s * q[0], -nek], [s * q[0], nek], [s * q[1], eind], [s * q[1], -eind]], z, H, 'z'); })); }],
    '025L-107': ['Sleutelstuk met beugels', [28, 20], 'y', m => sleutel(m, true)],
    '025L-108': ['Sleutelstuk met bouten', [28, 16], 'y', m => sleutel(m, false)],
    '025R-111': ['Twee losse balken op elkaar, onbelast en doorgebogen', [18, 12], 'y', m => { const h = .14, t = .16, L = 2.4, n = 24, R = 4.2, boog = (x, z) => { const a = x / R; return [(R - z) * sin(a), R - (R - z) * cos(a)]; };
      const oplegging = (x, z) => m.profiel([[x, z], [x - .07, z - .12], [x + .07, z - .12]], -.02, t + .02, STAAL), streep = (P, z0, z1) => { const [a, c] = [P(z0), P(z1)], l = .004; m.profiel([[a[0] - l, a[1]], [a[0] + l, a[1]], [c[0] + l, c[1]], [c[0] - l, c[1]]], -.003, .001, STAAL); };
      m.schuif(0, 0, .75, () => { for (const z of [0, h]) m.blok(-L / 2, L / 2, 0, t, z + .001, z + h - .001, HOUT); for (let i = -4; i <= 4; i++) streep(z => [i * L / 10, z], h - .035, h + .035); for (const s of [-1, 1]) oplegging(s * (L / 2 - .12), 0); });
      // elke balk buigt om zijn eigen hart: op de naad rekt de bovenste en stuikt de onderste, zodat de merken verspringen
      for (const z of [0, h]) { m.lichaam((u, v, w) => { const a = L * (u - .5) / (R - z - h / 2), q = R - z - v * h; return [q * sin(a), t * w, R - q * cos(a)]; }, n, 1, HOUT); for (let i = -4; i <= 4; i++) { const x = i * L / 10, a = x / (R - (z + h / 2)); streep(q => [(R - q) * sin(a), R - (R - q) * cos(a)], z ? h : h - .035, z ? h + .035 : h); } }
      for (const s of [-1, 1]) { const [x, z] = boog(s * (L / 2 - .12), 0); oplegging(x, z); } langs(m, [0, t / 2, .56], [0, t / 2, 2 * h + .005], l => { m.cilinder(.012, l - .07, STAAL); m.draaiwerk([[.035, l - .07], [.001, l]], { mat: STAAL, n: 16 }); }); }],
    '025R-112_': ['Balkverzwaring met duvels en met schuine tanden', [22, 14], 'y', m => { m.schuif(0, 0, .62, () => verzwaar(m, ['duvel', 'duvel', 'schei', 'wig'])); tanden(m); }],
    '025R-116': ['Balkverzwaring met tussenruimte', [22, 14], 'y', m => verzwaar(m, ['duvel', 'duvel', 'duvel', 'duvel'], { open: .04, k: .12, l: .16 })],
  };
  // Oog van een strip om een bout op hoogte z, linker (1) of rechter (-1) helft.
  function oog(z, s) { return Array.from({ length: 9 }, (_, i) => { const a = lerp(-.93, .93, i / 8); return [-s * .037 * cos(a), z - .037 * sin(a) * s]; }); }
  // Hoek met pen en gat, de borsten in verstek; blind: de pen blijft binnen de buitenkanten.
  function verstek(m, blind) {
    const k = .14, u = .024, lagen = f => { for (const [z0, z1, mid] of [[0, .033, 0], [.033, .067, 1], [.067, .1, 0]]) f(z0, z1, mid); };
    een(m, X, e => lagen((a, c, mid) => e(!mid ? [[k, 0], [.5, 0], [.5, k], [0, k]] : blind ? [[k, 0], [.5, 0], [.5, k], [0, k], [u, k - u], [k, k - u]] : [[k, 0], [.5, 0], [.5, k], [k, k]], a, c, 'z')));
    m.schuif(0, -.2, 0, () => een(m, Y, e => lagen((a, c, mid) => e(!mid ? [[0, -.36], [k, -.36], [k, 0], [0, k]] : blind ? [[0, -.36], [k, -.36], [k, k - u], [u, k - u], [0, k]] : [[0, -.36], [k, -.36], [k, k], [0, k]], a, c, 'z'))));
  }
  // Middenstijl met gaffel voor de nokgording; de borst van de regels is onderin (gewoon) of bovenin (variant) ingelaten.
  function middenstijl(m, variant) {
    const w = .08, t = .1, r = .597, zb = -.178, in_ = variant ? .024 : .02, zs = zb + in_ * r, xp = variant ? .004 : .02, X1 = .42, L = [0, t / 3, 2 * t / 3, t], uit = .14, H = variant ? [[.0435, -.035, .006], [.052, -.13, .006]] : [[.056, -.035, .006], [.043, -.134, .006]], af = x => zb - (x - w) * r;
    const wang = variant ? [[[0, zb], [w, zb], [w - in_, 0], [0, 0]]] : [[[0, zb], [w, zb], [w - in_, zs], [0, zs]], [[0, zs], [w - in_, zs], [w, 0], [0, 0]]];
    const kop = s => [[0, 0], [w, 0], [w, .148], [w - .035, .168], [s, .168], [s, .068], [0, .068]], pen = variant ? [[xp, af(xp)], [w, zb], [w - in_, 0], [xp, 0]] : [[xp, af(xp)], [w, zb], [w - in_, zs], [w, 0], [xp, 0]], bol = variant ? [pen] : [[[xp, zs], [w - in_, zs], [w, 0], [xp, 0]]];
    een(m, Z, e => {
      e(vak(-w, w, -.45, zb), 0, t);
      for (const q of [P => P, sp]) { for (const i of [0, 2]) for (const P of wang.flatMap(p => gaten(p, H))) e(q(P), L[i], L[i + 1]);
        e(q([[0, zb], [w, zb], [xp, af(xp)], [xp, 0], [0, 0]]), L[1], L[2]); if (variant) e(q(kop(.033)), 0, t); else { e(q(kop(.033)), 0, .022); e(q(kop(.02)), .022, t - .022); e(q(kop(.033)), t - .022, t); } }
      if (variant) e([[t * .3, .068], [t * .7, .068], [t * .5, .088]], -.033, .033, 'x');
    });
    for (const s of [1, -1]) m.schuif(s * uit, 0, 0, () => een(m, [s, 0, -r], e => {
      const q = s > 0 ? P => P : sp; e(q([[w, zb], [X1, af(X1)], [X1, af(X1) - zb], [w, 0], [w - in_, variant ? 0 : zs]]), 0, t);
      const P = variant ? gaten(pen, H) : [...gaten(bol[0], H), [[xp, zs], [xp, af(xp)], [w - in_, zs]]]; for (const p of P) e(q(p), L[1], L[2]);
    }));
    for (const s of [1, -1]) for (const [x, z] of H) nagel(m, [s * x, -.19, z], [s * x, -.04, z], .0055);
    m.schuif(0, 0, .15, () => een(m, Y, e => { const z0 = .068, z1 = .235, g = .033; if (variant) { for (const [y0, y1] of [[-.22, t * .3], [t * .7, .32]]) e(vak(-g, g, z0, z1), y0, y1); e([[t * .3, z0], [t * .5, z0 + .02], [t * .7, z0], [t * .7, z1], [t * .3, z1]], -g, g, 'x'); } else { e(vak(-g, g, z0, z1), -.22, .022); e(vak(-.02, .02, z0, z1), .022, t - .022); for (const s of [-1, 1]) e(vak(min(s * .02, s * g), max(s * .02, s * g), .168, z1), .022, t - .022); e(vak(-g, g, z0, z1), t - .022, .32); } }));
  }
  // Klos onder een stuiknaad, met tanden in beide balken; beugels met dwarsplaten of doorgaande bouten.
  function sleutel(m, beugel) {
    const h = .2, t = .16, v = .036, U = [-.45, -.15, .15, .45];
    for (const k of [-1, 1]) m.profiel([[.002, 0], [.3, 0], [.3, v], [.62, v], [.62, 0], [.78, 0], [.78, h], [.002, h]].map(([x, z]) => [k * x, z]), 0, t);
    m.profiel([[-.62, v], [-.3, v], [-.3, 0], [.3, 0], [.3, v], [.62, v], [.62, -h + .07], [.55, -h], [-.55, -h], [-.62, -h + .07]].map(([x, z]) => [x, z - .001]), 0, t);
    const y = beugel ? [0, t] : [t / 2 - .04, t / 2 + .04]; strip(m, -.52, .52, ...y, h, .009, .025); strip(m, -.52, .52, ...y, -h, -.009, -.025);
    for (const x of U) if (!beugel) moerbout(m, [x, t / 2, -h - .009], [x, t / 2, h + .009], .01); else m.groep(() => {
      m.blok(x - .02, x + .02, -.012, t + .012, -h - .021, -h - .009, STAAL); m.blok(x - .025, x + .025, -.045, t + .045, h + .009, h + .021, STAAL);
      for (const s of [0, 1]) { const y0 = s ? t : -.01; m.profiel([[x - .02, -h - .021], [x + .02, -h - .021], [x + .02, h - .045], [x + .009, h - .02], [x - .009, h - .02], [x - .02, h - .045]], y0, y0 + .01, STAAL); m.schuif(x, y0 + .005, 0, () => { m.cilinder(.009, .095, STAAL, h - .03); m.plaat(veelhoek(6, .017), h + .021, h + .038, STAAL); }); } });
  }
  // Twee balken op elkaar met bouten en daartussen duvels, scheien of wiggen; `open` is de tussenruimte.
  function verzwaar(m, soorten, { open = 0, k = .04, l = .15 } = {}) {
    const h = .2, t = .16, n = soorten.length, a = .5, L = n * a + .24, X0 = i => .12 + (i + .5) * a, z0 = h - (k - open) / 2, z1 = z0 + k, v = .022, dv = i => soorten[i] === 'schei' ? v : 0;
    const rij = (diep, f) => soorten.flatMap((_, i) => f(X0(i), dv(i)));
    m.profiel([[0, 0], [L, 0], [L, h], ...rij(1, (x, s) => [[x - l / 2, h], [x - l / 2 + s, h], [x - l / 2, z0], [x + l / 2, z0], [x + l / 2 - s, h]].filter((_, i) => i)).reduce((A, _, i, R) => i % 4 ? A : [R.slice(i, i + 4), ...A], []).flatMap(p => [p[3], p[2], p[1], p[0]]), [0, h]], 0, t);
    m.schuif(0, 0, h + open, () => m.profiel([[0, h], [0, 0], ...rij(1, (x, s) => [[x - l / 2 + s, 0], [x - l / 2, z1 - h - open], [x + l / 2, z1 - h - open], [x + l / 2 - s, 0]]), [L, 0], [L, h]], 0, t));
    soorten.forEach((q, i) => { const x = X0(i), u = l / 2 - .001, a0 = z0 + .001, a1 = z1 - .001, zm = (z0 + z1) / 2; if (q === 'schei') m.profiel([[x - u, a0], [x + u, a0], [x + u - v, zm], [x + u, a1], [x - u, a1], [x - u + v, zm]], -.012, t + .012); else if (q === 'wig') for (const s of [-1, 1]) m.plaat([[x + s * u, -.05], [x + s * u, t + .05], [x + .03, s > 0 ? t + .05 : -.05], [x + .03, s > 0 ? t + .05 : -.05]].filter((_, j) => j < 2).concat(s > 0 ? [[x - .022, t + .05], [x + .022, -.05]] : [[x - .024, t + .05], [x + .02, -.05]]), a0, a1); else m.profiel(vak(x - u, x + u, a0, a1), -.012, t + .012); });
    for (let i = 0; i <= n; i++) { const x = .12 + i * a; if (open) m.blok(x - .06, x + .06, 0, t, h, h + open, HOUT); for (const z of [-.008, 2 * h + open]) m.blok(x - .04, x + .04, t / 2 - .04, t / 2 + .04, z, z + .008, STAAL); moerbout(m, [x, t / 2, -.008], [x, t / 2, 2 * h + open + .008], .01); }
  }
  // Getande balk: de bovenste balk in twee helften met een metalen plaat ertussen, de tanden lopen naar het midden op.
  function tanden(m) {
    const h = .36, t = .16, n = 6, s = .19, v = .04, L = n * s, z = i => h * .4 + (h * .2) * i / n, T = Array.from({ length: n }, (_, i) => [[-L + i * s, z(i) - (i ? v * .5 : 0)], [-L + (i + 1) * s, z(i + 1) + v * .5]]).flat(); T.at(-1)[1] = h * .6;
    m.profiel([[-L, 0], [L, 0], ...sp(T), ...T.slice(0, -1).reverse()], 0, t);
    for (const k of [-1, 1]) m.profiel([...T.slice(0, -1), [-.004, h * .6], [-.004, h], [-L, h]].map(([x, q]) => [-k * x, q + .001]), 0, t);
    m.blok(-.004, .004, -.006, t + .006, h * .6, h + .006, STAAL); for (const x of [-4.5, -2.5, -.5, .5, 2.5, 4.5].map(q => q * s)) { for (const q of [-.008, h]) m.blok(x - .04, x + .04, t / 2 - .04, t / 2 + .04, q, q + .008, STAAL); moerbout(m, [x, t / 2, -.008], [x, t / 2, h + .008], .01); }
  }
  B.boek('wattjes-4', F);
})(typeof module === 'object' ? require('./kern.js') : window.boek3d);
