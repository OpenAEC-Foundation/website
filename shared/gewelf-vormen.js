// De gewelven van Wattjes deel VII als massieve 3D-vormen (meter, z omhoog, x langs de as).
// Een lichaam is een vervormde kubus: P(u, v, w) geeft een punt; w loopt door de dikte.
// Bogen zijn functies q(s, d) -> [y, z]: s van de geboorte (0) naar de kruin (1), d is de afstand
// buiten het binnenwelfvlak. Zo sluiten binnen- en buitenkant op graten en kelen vanzelf aan.
(function (root) {
  'use strict';
  const { PI, sin, cos, acos, asin, tan, sqrt, hypot, min, max, abs } = Math;
  const lerp = (a, b, t) => a + (b - a) * t;
  // Materialen: steen met voegen, natuursteen, muur, beton, vulling, hout, glas.
  const STEEN = 0, RIB = 1, MUUR = 2, BETON = 3, VUL = 4, HOUT = 5, GLAS = 6;

  // ---- Bogen ----
  const ellips = (h, f) => (s, d = 0) => [(h + d) * cos(PI / 2 * s), (f + d) * sin(PI / 2 * s)];
  // Halfcirkel, spitsboog (f > h) of segmentboog (f < h).
  function boog(h, f = h) {
    if (f > h * 1.001) { const R = (h * h + f * f) / (2 * h), c = h - R; return (s, d = 0) => { const a = acos(-c / (R + d)) * s; return [c + (R + d) * cos(a), (R + d) * sin(a)]; }; }
    if (f < h * .999) { const R = (h * h + f * f) / (2 * f), a0 = asin(h / R); return (s, d = 0) => { const a = a0 * (1 - s); return [(R + d) * sin(a), (R + d) * cos(a) - R + f]; }; }
    return ellips(h, h);
  }
  // Waar op de boog ligt hoogte z?
  function opHoogte(q, z, d) { let a = 0, b = 1; for (let i = 0; i < 30; i++) { const m = (a + b) / 2; if (q(m, d)[1] < z) a = m; else b = m; } return (a + b) / 2; }

  class Model {
    constructor() { this.pos = []; this.nor = []; this.tex = []; this.mat = []; this.lines = []; this.tf = p => p; this.lichamen = 0; }
    // Alles wat binnen `bouw` gemaakt wordt, gaat door de vervorming f.
    met(f, bouw) { const oud = this.tf; this.tf = p => oud(f(p)); bouw(); this.tf = oud; }
    lijn(...punten) { for (let i = 1; i < punten.length; i++) { const a = punten[i - 1], b = punten[i], n = max(1, Math.round(hypot(...a.map((v, k) => v - b[k])) / .3)); for (let k = 0; k < n; k += 1) { const p = t => this.tf(a.map((v, j) => lerp(v, b[j], t))); this.lines.push(...p((k + .2) / n), ...p((k + .8) / n)); } } }
    lichaam(P, nu = 1, nv = 1, mat = STEEN, rand = 'u0 u1 v0 v1') {
      const Q = (u, v, w) => this.tf(P(u, v, w));
      // Draairichting: bij een gespiegelde vorm staan de vlakken binnenstebuiten.
      let det = 0; const e = 1e-3;
      for (const [u, v] of [[.5, .5], [.3, .4], [.7, .6], [.5, .2], [.4, .8]]) {
        const p = Q(u, v, .5), D = [Q(u + e, v, .5), Q(u, v + e, .5), Q(u, v, .5 + e)].map(q => q.map((c, k) => (c - p[k]) / e));
        det += D[0][0] * (D[1][1] * D[2][2] - D[1][2] * D[2][1]) - D[0][1] * (D[1][0] * D[2][2] - D[1][2] * D[2][0]) + D[0][2] * (D[1][0] * D[2][1] - D[1][1] * D[2][0]);
      }
      const om = det < 0;
      this.vlak((a, b) => Q(a, b, 1), nu, nv, mat, om); this.vlak((a, b) => Q(a, b, 0), nu, nv, mat, !om);
      this.vlak((a, b) => Q(1, a, b), nv, 1, mat, om, true); this.vlak((a, b) => Q(0, a, b), nv, 1, mat, !om, true);
      this.vlak((a, b) => Q(b, 1, a), 1, nu, mat, om, true); this.vlak((a, b) => Q(b, 0, a), 1, nu, mat, !om, true);
      const trek = (f, n) => { let p = f(0); for (let i = 1; i <= n; i++) { const q = f(i / n); if (hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) > 1e-5) this.lines.push(...p, ...q); p = q; } };
      for (const w of [0, 1]) { if (/u0/.test(rand)) trek(t => Q(0, t, w), nv); if (/u1/.test(rand)) trek(t => Q(1, t, w), nv); if (/v0/.test(rand)) trek(t => Q(t, 0, w), nu); if (/v1/.test(rand)) trek(t => Q(t, 1, w), nu); }
      this.lichamen++;
    }
    vlak(F, na, nb, mat, om, dwars = false) {
      const p = [], n = [], len = (a, b) => hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
      for (let i = 0; i <= na; i++) { p.push([]); for (let j = 0; j <= nb; j++) p[i].push(F(i / na, j / nb)); }
      for (let i = 0; i < na; i++) { n.push([]); for (let j = 0; j < nb; j++) {
        const a = p[i][j], b = p[i + 1][j], c = p[i + 1][j + 1], d = p[i][j + 1], x = c.map((v, k) => v - a[k]), y = d.map((v, k) => v - b[k]);
        let m = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]; const l = hypot(...m); m = l > 1e-10 ? m.map(v => (om ? -v : v) / l) : null; n[i].push(m);
      } }
      // Plaats in het metselwerk: langs de laag vanaf het midden, en de laaghoogte langs de boog.
      const lang = p.map(r => r.reduce((t, q, j) => j ? t + len(q, r[j - 1]) : 0, 0)); let h = na >> 1; if (lang[h] < .5 * max(...lang)) h = lang.indexOf(max(...lang)); const course = [0]; for (let j = 1; j <= nb; j++) course.push(course[j - 1] + len(p[h][j], p[h][j - 1]));
      const along = p.map(() => []); for (let j = 0; j <= nb; j++) { let s = 0; const r = [0]; for (let i = 1; i <= na; i++) r.push(s += len(p[i][j], p[i - 1][j])); for (let i = 0; i <= na; i++) along[i][j] = r[i] - s / 2; }
      const hoek = (i, j, own) => { let s = [0, 0, 0]; for (const [a, b] of [[i - 1, j - 1], [i - 1, j], [i, j - 1], [i, j]]) { const m = n[a]?.[b]; if (m && m[0] * own[0] + m[1] * own[1] + m[2] * own[2] > .8) s = s.map((v, k) => v + m[k]); } const l = hypot(...s) || 1; return s.map(v => v / l); };
      for (let i = 0; i < na; i++) for (let j = 0; j < nb; j++) {
        const own = n[i][j]; if (!own) continue;
        const q = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]];
        for (const t of om ? [[0, 2, 1], [0, 3, 2]] : [[0, 1, 2], [0, 2, 3]]) for (const k of t) { const [a, b] = q[k]; this.pos.push(...p[a][b]); this.nor.push(...hoek(a, b, own)); this.tex.push(...(dwars ? [course[b], along[a][b]] : [along[a][b], course[b]])); this.mat.push(mat); }
      }
    }

    // ---- Bouwstenen ----
    blok(x0, x1, y0, y1, z0, z1, mat = MUUR) { this.lichaam((u, v, w) => [lerp(x0, x1, u), lerp(y0, y1, v), lerp(z0, z1, w)], 1, 1, mat); }
    // Eén helft van een welfvlak: x loopt van a(y) tot b(y); `kap` is een steekkap {x, h, f, z, uit}.
    helft(q, th, a, b, kant = 1, kap = null, mat = STEEN, rand) {
      const punt = (v, w, x) => { const [y, z] = q(v, w * th); return [x(y, z, w * th), kant * y, z]; };
      if (!kap) { this.lichaam((u, v, w) => punt(v, w, y => lerp(a(y), b(y), u)), 10, 24, mat, rand); return; }
      const k = boog(kap.h, kap.f || kap.h), z0 = kap.z || 0, top = d => opHoogte(q, z0 + k(1, d)[1], d);
      const half = (z, d) => z <= z0 ? k(0, d)[0] : k(opHoogte(k, z - z0, d), d)[0] * (z - z0 >= k(1, d)[1] ? 0 : 1);
      const glij = v => 1 - (1 - v) * (1 - v);
      for (const zij of [-1, 1]) this.lichaam((u, v, w) => punt(glij(v) * top(w * th), w, (y, z, d) => lerp(kap.x + zij * half(z, d), zij < 0 ? a(y) : b(y), u)), 6, 26, mat, 'u0 u1 v0');
      this.lichaam((u, v, w) => punt(lerp(top(w * th), 1, v), w, y => lerp(a(y), b(y), u)), 10, 18, mat, 'u0 u1 v1');
      const op = (z, d) => q(opHoogte(q, max(0, z), d), d)[0];
      for (const zij of [-1, 1]) {
        this.lichaam((u, v, w) => { const d = w * th, [x, z] = k(v, d); return [kap.x + zij * x, kant * lerp(op(z + z0, d), kap.uit, u), z + z0]; }, 8, 20, mat, 'u0 u1 v0');
        if (z0 > .01) this.lichaam((u, v, w) => { const z = v * z0, d = w * th; return [kap.x + zij * (kap.h + d), kant * lerp(op(z, d), kap.uit, u), z]; }, 1, 8, mat);
      }
    }
    ton(L, q, th, { x0 = 0, kappen = [], mat = STEEN, rand } = {}) {
      for (const kant of [-1, 1]) {
        const rij = kappen.filter(k => !k.kant || k.kant === kant).sort((a, b) => a.x - b.x);
        if (!rij.length) { this.helft(q, th, () => x0 - L / 2, () => x0 + L / 2, kant, null, mat, rand); continue; }
        const g = [x0 - L / 2, ...rij.slice(1).map((k, i) => (k.x + rij[i].x) / 2), x0 + L / 2];
        rij.forEach((k, i) => this.helft(q, th, () => g[i], () => g[i + 1], kant, k, mat));
      }
    }
    // Gewelfkap (kruisgewelf): blijft open aan de kant x = A; `bol` tilt het midden op.
    kap(A, B, q, th, { bol = 0, mat = STEEN } = {}) {
      for (const kant of [-1, 1]) this.lichaam((u, v, w) => { const [y, z] = q(v, w * th), x = lerp(min(A, y * A / B), A, u); return [x, kant * y, z + bol * (1 - (x / A) ** 2)]; }, 12, 24, mat);
    }
    // Gewelfschild (kloostergewelf) op een zijde van een regelmatige n-hoek met apothema A.
    schild(n, A, q, th, { kap = null, mat = STEEN, schuif = 0 } = {}) { const t = tan(PI / n); this.helft(q, th, y => -y * t - schuif, y => y * t + schuif, 1, kap, mat); }
    rond(n, hoek0, bouw) { for (let i = 0; i < n; i++) this.draai(hoek0 + i * 2 * PI / n, () => bouw(i)); }
    draai(a, bouw) { const c = cos(a), s = sin(a); this.met(([x, y, z]) => [c * x - s * y, s * x + c * y, z], bouw); }
    schuif(dx, dy, dz, bouw) { this.met(([x, y, z]) => [x + dx, y + dy, z + dz], bouw); }
    // Rib onder een boog die van `van` (op de geboorte) naar `naar` loopt.
    rib(van, naar, q, { b = .16, h = .2, op = .02, mat = RIB, stelt = 0, tot = 1 } = {}) {
      const D = hypot(van[0] - naar[0], van[1] - naar[1]), dx = (van[0] - naar[0]) / D, dy = (van[1] - naar[1]) / D;
      this.lichaam((u, v, w) => { const [r, z] = q(v * tot, lerp(-h, op, w)), t = (u - .5) * b; return [naar[0] + dx * r - dy * t, naar[1] + dy * r + dx * t, z + stelt * min(1, v * 5)]; }, 1, 26, mat);
    }
    boogrib(a, b, q, opt) { const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; this.rib(a, m, q, opt); this.rib(b, m, q, opt); }
    // Ribben volgens een patroon in plattegrond, geprojecteerd op het vlak z = hoogte(x, y).
    patroon(lijnen, hoogte, { b = .1, h = .16, mat = RIB } = {}) {
      for (const [p, q] of lijnen) { const l = hypot(q[0] - p[0], q[1] - p[1]); if (l < .01) continue; const nx = -(q[1] - p[1]) / l * b / 2, ny = (q[0] - p[0]) / l * b / 2;
        this.lichaam((u, v, w) => { const x = lerp(p[0], q[0], v), y = lerp(p[1], q[1], v), s = 2 * u - 1; return [x + nx * s, y + ny * s, hoogte(x, y) + lerp(-h, .03, w)]; }, 1, max(6, Math.ceil(l * 7)), mat); }
    }
    // Ribgewelf op een willekeurige veelhoek: per hoekpunt een rib naar het midden, per zijde een schildboog.
    ribgewelf(punten, { c = [0, 0], hc, f, th = .14, steek = 0, ribben = true, gordel = true, stelt = 0, muren = 0, mat = STEEN }) {
      const n = punten.length;
      punten.forEach((p, i) => {
        const p2 = punten[(i + 1) % n], m = [(p[0] + p2[0]) / 2, (p[1] + p2[1]) / 2], half = hypot(p[0] - p2[0], p[1] - p2[1]) / 2;
        const top = typeof f === 'function' ? f(half, i) : f ?? half, st = typeof stelt === 'function' ? stelt(i) : stelt, q = boog(half, top - st);
        for (const e of [p, p2]) {
          const D = hypot(e[0] - c[0], e[1] - c[1]), g = ellips(D, hc), a = [(e[0] - c[0]) / D, (e[1] - c[1]) / D], b = [(e[0] - m[0]) / half, (e[1] - m[1]) / half];
          this.lichaam((u, v, w) => { const [r, z] = g(v, w * th), [r2, z2] = q(v, w * th); return [lerp(c[0] + a[0] * r, m[0] + b[0] * r2, u), lerp(c[1] + a[1] * r, m[1] + b[1] * r2, u), lerp(z, z2 + st * min(1, v * 5), u) + steek * 4 * u * (1 - u) * sin(PI / 2 * v) ** 2]; }, 14, 24, mat);
        }
        if (gordel) this.boogrib(p, p2, q, { b: .22, h: .2, op: .1, stelt: st });
        if (ribben) this.rib(p, c, ellips(hypot(p[0] - c[0], p[1] - c[1]), hc));
        if (muren) this.poot(p, .34, muren);
      });
      if (ribben) this.schuif(c[0], c[1], hc - .26, () => this.cilinder(.2, .3));
      this.lijn(...[...punten, punten[0]].map(p => [...p, -muren])); if (ribben) for (const p of punten) this.lijn([...p, -muren], [...c, -muren]);
    }
    poot([x, y], b, h, mat = MUUR) { this.blok(x - b / 2, x + b / 2, y - b / 2, y + b / 2, -h, 0, mat); }
    cilinder(r, h, mat = RIB, z = 0) { this.lichaam((u, v, w) => [r * w * cos(2 * PI * u), r * w * sin(2 * PI * u), z + v * h], 32, 1, mat, 'v0 v1'); }
    // Ringmuur; `vorm(hoek)` vermenigvuldigt de straal.
    ring(r, dik, z0, z1, mat = MUUR, vorm = () => 1) { for (let i = 0; i < 4; i++) this.lichaam((u, v, w) => { const a = (i + u) * PI / 2, k = vorm(a); return [(r + dik * w) * k * cos(a), (r + dik * w) * k * sin(a), lerp(z0, z1, v)]; }, 24, 1, mat, 'v0 v1'); }
    // Omwentelingskoepel uit boog q, van s0 tot s1.
    koepel(q, th, { s0 = 0, s1 = 1, mat = STEEN, vorm = () => 1, deel = 4 } = {}) { for (let i = 0; i < deel; i++) this.lichaam((u, v, w) => { const [r, z] = q(lerp(s0, s1, v), w * th), a = (i + u) * PI / 2, k = vorm(a, r); return [r * k * cos(a), r * k * sin(a), z]; }, 24, 24, mat, s1 < 1 ? 'v0 v1' : 'v0'); }
    // Bolvlak boven een rechthoek 2A x 2B, vanaf de cirkel rin (pendentiefs) of het midden.
    hangbol(A, B, R, th, { rin = 0, z = 0, mat = STEEN, punten = null } = {}) {
      const rand = punten || [[A, -B], [A, B], [-A, B], [-A, -B]];
      rand.forEach((p, i) => { const p2 = rand[(i + 1) % rand.length];
        this.lichaam((u, v, w) => { const x = lerp(p[0], p2[0], u), y = lerp(p[1], p2[1], u), l = hypot(x, y), k = lerp(rin / l, 1, v), r = k * l; return [k * x, k * y, sqrt(max(0, (R + w * th) ** 2 - r * r)) + z]; }, 28, 18, mat, rin ? 'v0 v1' : 'v1'); });
    }
    // Muur in het vlak x = x0..x0+dik met een boogopening; dicht tot hoogte H.
    boogmuur(x0, dik, q, H, breed, mat = MUUR, voet = 0) {
      for (const k of [-1, 1]) { this.lichaam((u, v, w) => { const [y, z] = q(u, 0); return [x0 + dik * w, k * y, lerp(z, H, v)]; }, 24, 1, mat, 'u0 v0 v1'); const e = q(0, 0)[0]; if (breed > e) this.blok(x0, x0 + dik, k * e, k * breed, -voet, H, mat); }
    }
    trap(n, x0, dx, y0, y1, z0, dz, dik = .1) { for (let i = 0; i < n; i++) this.blok(x0 + i * dx, x0 + (i + 1) * dx, y0, y1, z0 + i * dz - dik, z0 + (i + 1) * dz, RIB); }
    plat(punten) { this.lijn(...[...punten, punten[0]].map(p => [...p, 0])); }
  }

  const recht = (A, B) => [[A, -B], [A, B], [-A, B], [-A, -B]];
  const veelhoek = (n, r, a0 = 0) => Array.from({ length: n }, (_, i) => [r * cos(a0 + i * 2 * PI / n), r * sin(a0 + i * 2 * PI / n)]);
  const kwart = (lijnen, n = 4) => { const uit = []; for (let i = 0; i < n; i++) { const a = i * 2 * PI / n, r = ([x, y]) => [x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)]; for (const [p, q] of lijnen) uit.push([r(p), r(q)]); } return uit; };
  const spiegel = lijnen => lijnen.flatMap(([p, q]) => [[p, q], [[-p[0], p[1]], [-q[0], q[1]]], [[p[0], -p[1]], [q[0], -q[1]]], [[-p[0], -p[1]], [-q[0], -q[1]]]]);
  const schaal = (lijnen, a, b = a) => lijnen.map(l => l.map(([x, y]) => [x * a, y * b]));

  // Stergewelf: vier spitse kappen met het ribpatroon erop. Patroon in eenheden van de halve zijde.
  function ster(m, lijnen, { A = 2, B = 2, f = 1.25, bol = .45, th = .12, wand = true, ring = 0 } = {}) {
    const qx = boog(B, f * B), qy = boog(A, f * B);
    m.kap(A, B, qx, th, { bol }); m.draai(PI, () => m.kap(A, B, qx, th, { bol }));
    m.draai(PI / 2, () => m.kap(B, A, qy, th, { bol })); m.draai(-PI / 2, () => m.kap(B, A, qy, th, { bol }));
    const R = (1 + f * f) / 2, prof = t => sqrt(max(0, R * R - (min(1, t) - 1 + R) ** 2)) * B;
    const hoogte = (x, y) => { const a = abs(x) / A, b = abs(y) / B; return prof2(min(a, b), a >= b ? qx : qy, a >= b ? B : A) + bol * (1 - max(a, b) ** 2); };
    const prof2 = (t, q, h) => { let lo = 0, hi = 1; for (let i = 0; i < 24; i++) { const s = (lo + hi) / 2; if (q(s)[0] > t * h) lo = s; else hi = s; } return q((lo + hi) / 2)[1]; };
    m.patroon(schaal(lijnen, A, B), hoogte); if (ring) m.schuif(0, 0, hoogte(0, 0) - .2, () => m.ring(.13, .09, 0, .24, RIB));
    if (wand) for (const s of [-1, 1]) { m.boogrib([s * A, -B], [s * A, B], qx, { b: .2, h: .18, op: .1 }); m.boogrib([-A, s * B], [A, s * B], qy, { b: .2, h: .18, op: .1 }); }
    m.lijn(...[...recht(A, B), [A, -B]].map(p => [...p, 0])); for (const [p, q] of schaal(lijnen, A, B)) m.lijn([...p, 0], [...q, 0]);
  }
  const DIAG = [[[0, 0], [1, 1]]];

  // Tongewelf in doorsnede: rechtstanden, gewelf, vulling en vloer (fig. 87 - 92).
  function kelder(m, r, th, { gordel = 0, L = 3.2, twee = false } = {}) {
    const q = boog(r), b = th + .28, een = () => {
      m.ton(L, q, th);
      if (gordel) for (const x of [-L / 2 + .25, L / 2 - .25]) m.ton(.5, (s, d) => q(s, d + th), gordel, { x0: x });
      const o = th + gordel, top = r + o + .12;
      for (const k of [-1, 1]) m.lichaam((u, v, w) => { const [y, z] = q(u, o); return [lerp(-L / 2, L / 2, w), k * y, lerp(z, top, v)]; }, 24, 1, VUL, 'v1');
      m.blok(-L / 2, L / 2, -r - b, r + b, top, top + .1, HOUT);
      for (const k of [-1, 1]) { m.blok(-L / 2, L / 2, k * r, k * (r + b + .1), -1.1, 0, MUUR); m.blok(-L / 2, L / 2, k * (r + o), k * (r + b + .1), 0, top, MUUR); }
    };
    if (twee) for (const s of [-1, 1]) m.schuif(0, s * (r + b / 2 + .15), 0, een); else een();
  }

  // ---- De figuren. zicht = [draaiing, hoogte] in graden; snij = richting van de doorsnede ----
  const F = {
    '007L-1': ['Tongewelf met steekkap', [-38, 24], 'x', m => { const q = boog(1.6); m.ton(5, q, .22, { kappen: [{ x: 0, h: .62, z: .35, uit: 2.1, kant: -1 }] }); m.blok(-2.5, 2.5, 1.6, 2.1, -1.3, 0); m.blok(-2.5, -.62, -2.1, -1.6, -1.3, 0); m.blok(.62, 2.5, -2.1, -1.6, -1.3, 0); m.blok(-.62, .62, -2.1, -1.6, -1.3, 0); }],
    '007R-2': ['Troggewelf of vlak tongewelf', [-62, 14], 'x', m => { const q = boog(2, .45); m.ton(2.6, q, .22); for (const k of [-1, 1]) { m.blok(-1.3, 1.3, k * 2, k * 2.5, -1.5, 1.25); m.blok(-1.3, 1.3, k * 1.85, k * 2.65, -1.7, -1.5); m.blok(-1.3, 1.3, k * 1.7, k * 2.8, -1.9, -1.7); m.lichaam((u, v, w) => { const [y, z] = q(u, .22); return [lerp(-1.3, 1.3, w), k * min(2, y), lerp(z, .85, v)]; }, 16, 1, VUL, ''); } m.blok(-1.3, 1.3, -2, 2, .85, .97, HOUT); }],
    '007R-3': ['Scheef tongewelf', [-58, 30], 'x', m => m.met(([x, y, z]) => [x + y * .55, y, z], () => { m.ton(4, boog(1.6), .2); for (const k of [-1, 1]) m.blok(-2, 2, k * 1.6, k * 2, -.8, 0); m.plat(recht(2, 1.6)); })],
    '007R-4': ['Wigvormig tongewelf', [-42, 26], 'x', m => { for (const k of [-1, 1]) { m.lichaam((u, v, w) => { const x = lerp(-2.4, 2.4, u), h = lerp(.45, 1.6, u), [y, z] = ellips(h, 1.6)(v, w * .18); return [x, k * y, z]; }, 24, 24); m.lichaam((u, v, w) => [lerp(-2.4, 2.4, u), k * (lerp(.45, 1.6, u) + w * .35), lerp(-.7, 0, v)], 1, 1, MUUR); } }],
    '007R-6': ['Ringvormig tongewelf', [-70, 34], 'x', m => { const om = b => m.met(([x, y, z]) => { const a = x / 5; return [(5 - y) * sin(a), 5 - (5 - y) * cos(a), z]; }, b); om(() => { for (const k of [-1, 1]) { m.lichaam((u, v, w) => { const [y, z] = boog(1.3)(v, w * .18); return [lerp(-4.2, 4.2, u), k * y, z]; }, 40, 24); m.lichaam((u, v, w) => [lerp(-4.2, 4.2, u), k * (1.3 + .35 * w), lerp(-.9, 0, v)], 40, 1, MUUR); } }); }],
    '008L-7': ['Schroefvormig tongewelf onder een wenteltrap', [-30, -14], 'y', m => { const H = 3.4, d = 2 * PI * .9; for (const k of [-1, 1]) m.lichaam((u, v, w) => { const [y, z] = boog(.8, .42)(v, w * .18), a = u * d, r = 1.35 + k * y; return [r * cos(a), r * sin(a), z + u * H]; }, 72, 10, STEEN, 'u0 u1 v0'); const n = 20; for (let i = 0; i < n; i++) m.lichaam((u, v, w) => { const a = (i + u) / n * d, r = lerp(.5, 2.2, v); return [r * cos(a), r * sin(a), lerp((i - .2) / n * H + .5, (i + 1) / n * H + .62, w)]; }, 4, 1, RIB); m.cilinder(.55, H + 2.2, MUUR, -.9); }],
    '008L-8h': ['Stijgend tongewelf onder een steektrap', [-52, 18], 'x', m => { m.met(([x, y, z]) => [x, y, z + .55 * x], () => { m.ton(5, boog(1.2, .5), .2); }); for (const k of [1]) m.lichaam((u, v, w) => { const x = lerp(-2.5, 2.5, u); return [x, k * lerp(1.2, 1.55, w), lerp(-2.6, .55 * x + 1, v)]; }, 1, 1, MUUR); m.trap(14, -2.5, 5 / 14, -1.2, 1.2, -.65, 5 * .55 / 14, .1); }],
    '008R-9c': ['Trapsgewijs verspringend stijgend tongewelf', [-50, 10], 'x', m => { for (let i = 0; i < 6; i++) m.schuif(i * .6 - 1.5, 0, i * .4, () => { m.ton(.6, boog(1.3), .24); for (const k of [-1, 1]) m.blok(-.3, .3, k * 1.3, k * 1.7, -1 - i * .4, 0); m.trap(2, -.3, .3, -1.3, 1.3, 1.62, .2, .1); }); }],
    '008R-1l': ['Tongewelf met cylindrische steekkappen en gordelbogen', [-40, -24], 'x', m => { const q = boog(2); m.ton(5.4, q, .2, { kappen: [-1.35, 1.35].map(x => ({ x, h: .75, z: .3, uit: 2.5 })) }); for (const x of [-2.6, 0, 2.6]) m.ton(.32, (s, d) => q(s, d - .16), .18, { x0: x, mat: RIB }); for (const k of [-1, 1]) for (const x of [-2.6, 0, 2.6]) m.blok(x - .3, x + .3, k * 2, k * 2.5, -1.8, .1); for (const k of [-1, 1]) for (const x of [-1.35, 1.35]) m.schuif(x, k * 2.25, 0, () => m.draai(PI / 2, () => m.boogmuur(-.25, .5, boog(.75), .2, 1.05, MUUR, 0))); }],
    '008R-12': ['Gewelfkap en gewelfschild: de delen van een doorsneden tongewelf', [-50, 30], 'x', m => { const q = boog(1.5); m.schuif(1.1, 0, 0, () => m.kap(1.5, 1.5, q, .15)); m.schuif(-1.1, 0, 0, () => m.draai(PI, () => m.kap(1.5, 1.5, q, .15))); for (const s of [0, PI]) m.draai(s, () => m.schuif(0, 1.1, 0, () => m.schild(4, 1.5, q, .15))); }],
    '009L-13': ['Kloostergewelf', [-32, 28], 'y', m => { m.rond(4, 0, () => m.schild(4, 2, boog(2), .18)); m.rond(4, 0, () => m.blok(-2.35, 2.0, 2, 2.35, -.5, 0)); }],
    '009L-14': ['Kloostergewelf met vier steekkappen', [-35, 22], 'y', m => { m.rond(4, 0, () => m.schild(4, 2.2, boog(2.2), .18, { kap: { x: 0, h: .85, z: .35, uit: 2.75 } })); m.plat(recht(2.2, 2.2)); }],
    '009L-15': ['Kloostergewelf op achthoekigen plattegrond', [-20, 26], 'y', m => { m.rond(8, 0, () => m.schild(8, 2.1, boog(2.1), .18)); m.rond(8, 0, () => m.lichaam((u, v, w) => { const y = 2.1 + .3 * w; return [(2 * u - 1) * y * tan(PI / 8), y, lerp(-1.1, 0, v)]; }, 1, 1, MUUR)); }],
    '009L-16': ['Kloostergewelf op achthoekigen plattegrond met acht steekkappen', [-22, 22], 'y', m => { m.rond(8, 0, () => m.schild(8, 2.6, boog(2.6), .16, { kap: { x: 0, h: .72, f: 1.15, z: .3, uit: 3.1 } })); m.plat(veelhoek(8, 2.6 / cos(PI / 8), PI / 8)); }],
    '009L-17': ['Open of overhoeksch kloostergewelf', [-20, 24], 'y', m => { const A = 2.6, q = boog(A); m.draai(PI / 4, () => m.rond(4, 0, () => { m.helft(q, .16, y => -max(0, min(y, A - y)), y => max(0, min(y, A - y))); })); m.plat(recht(A / sqrt(2), A / sqrt(2))); }],
    '009L-18': ['Overhoeksch kloostergewelf op achthoekigen plattegrond', [-14, 22], 'y', m => { const A = 2.6, t = tan(PI / 8); m.rond(8, 0, () => m.helft(boog(A, A * .92), .16, y => -max(0, min(y * t, (A - y) / t)), y => max(0, min(y * t, (A - y) / t)))); m.plat(veelhoek(8, A)); }],
    '009R-19': ['Muldengewelf', [-38, 30], 'x', m => { const q = boog(1.5), s = 1.1; m.rond(2, 0, () => m.schild(4, 1.5, q, .16, { schuif: s })); for (const k of [0, PI]) m.draai(k, () => m.schuif(s, 0, 0, () => m.draai(-PI / 2, () => m.schild(4, 1.5, q, .16)))); for (const k of [-1, 1]) { m.blok(-2.9, 2.9, k * 1.5, k * 1.8, -.5, 0); m.blok(k * 2.6, k * 2.9, -1.5, 1.5, -.5, 0); } }],
    '009R-20': ['Spiegelgewelf', [-38, 30], 'x', m => { const r = .95, W = 1.7, L = 2.7, q0 = boog(r); const zij = (H, X) => m.lichaam((u, v, w) => { const [y, z] = q0(v, w * .16), a = y - r; return [(2 * u - 1) * (X + a), H + a, z]; }, 12, 20); m.rond(2, 0, () => zij(W, L)); m.draai(PI / 2, () => m.rond(2, 0, () => zij(L, W))); m.blok(-(L - r), L - r, -(W - r), W - r, r, r + .16, STEEN); for (const k of [-1, 1]) { m.blok(-L - .3, L + .3, k * W, k * (W + .3), -.5, 0); m.blok(k * L, k * (L + .3), -W, W, -.5, 0); } }],
    '009R-21': ['Kruisgewelf', [-28, 22], 'y', m => { m.rond(4, 0, () => m.kap(2, 2, boog(2), .16)); m.plat(recht(2, 2)); m.lijn([2, 2, 0], [-2, -2, 0]); m.lijn([2, -2, 0], [-2, 2, 0]); }],
    '010R-23': ['Normandisch kruisgewelf', [-32, 26], 'y', m => m.ribgewelf(recht(2, 2), { hc: 2.75, f: 2, steek: .25, th: .2, muren: .6 })],
    '010R-27': ['Zesdeelig kruisgewelf', [-30, 20], 'y', m => m.ribgewelf([[2.4, -2.2], [2.4, 2.2], [0, 2.2], [-2.4, 2.2], [-2.4, -2.2], [0, -2.2]], { hc: 3.1, f: h => h > 2 ? 2.7 : 1.9, muren: .8 })],
    '011L-28': ['Zesdeelig kruisgewelf', [-36, 24], 'y', m => m.ribgewelf([[2.6, -2], [2.6, 2], [0, 2], [-2.6, 2], [-2.6, -2], [0, -2]], { hc: 2.9, f: h => h > 1.9 ? 2.6 : 2.1, ribben: true })],
    '010R-25': ['Zesdeelig kruisgewelf', [-30, 24], 'y', m => m.ribgewelf([[2.4, -2.2], [2.4, 2.2], [0, 2.2], [-2.4, 2.2], [-2.4, -2.2], [0, -2.2]], { hc: 2.7, f: h => h > 2 ? 2.4 : 1.8, ribben: false })],
    '011L-30': ['Gothisch kruisgewelf op rechthoekig veld', [-30, 20], 'y', m => m.ribgewelf(recht(1.4, 2.3), { hc: 2.75, f: 2.6, muren: .7 })],
    '011L-32': ['Kruisgewelf met rechte kruinlijn', [-60, 12], 'x', m => m.ribgewelf(recht(2, 2), { hc: 2, f: 2, muren: 1 }), .5],
    '011L-33': ['Kruisgewelf met rechte steek', [-60, 12], 'x', m => m.ribgewelf(recht(2, 2), { hc: 2.5, f: 2, muren: 1 }), .5],
    '011L-34': ['Kruisgewelf met afloopende kruinlijn', [-60, 12], 'x', m => m.ribgewelf(recht(2, 2), { hc: 1.75, f: 2.15, muren: 1 }), .5],
    '011L-36': ['Kruisgewelf met gebogen kruinlijn zonder verhooging', [-60, 12], 'x', m => m.ribgewelf(recht(2, 2), { hc: 2.05, f: 2, steek: .22, muren: 1 }), .5],
    '011L-37': ['Kruisgewelf met gebogen afloopende kruinlijn', [-60, 12], 'x', m => m.ribgewelf(recht(2, 2), { hc: 1.75, f: 2.05, steek: .24, muren: 1 }), .5],
    '011R-38': ['Kruisgewelf met niet-doorgaande gebogen steek', [-60, 12], 'x', m => m.ribgewelf(recht(2, 2), { hc: 2.5, f: 2, steek: .2, muren: 1 }), .5],
    '011R-39': ['Stijgend kruisgewelf', [-55, 16], 'y', m => m.met(([x, y, z]) => [x, y, z - .32 * x], () => m.ribgewelf(recht(2.4, 1.7), { hc: 2.1, f: 1.8, steek: .1, muren: .9 }))],
    '011R-40': ['Kruisgewelf boven gedeelte van kooromgang', [-60, 32], 'y', m => m.ribgewelf([[1.6, -2.2], [1.6, 2.2], [-1.6, 1.1], [-1.6, -1.1]], { hc: 2.4, f: 2.1, muren: 1 })],
    '011R-41m': ['Kruisgewelf met verhoogden muraalboog', [-26, 18], 'y', m => m.ribgewelf(recht(2.3, 1.3), { hc: 3, f: 2.9, stelt: i => i % 2 ? 0 : 1.1, muren: 0 })],
    '011R-43': ['Achtdeelig kruisgewelf op achtkanten plattegrond', [-14, 26], 'y', m => m.ribgewelf(veelhoek(8, 2.5, PI / 8), { hc: 2.5, f: 1.5, muren: .8 })],
    '011R-45': ['Stergewelf', [-28, -30], 'y', m => ster(m, kwart([[[0, 0], [1, 1]], [[0, 0], [1, 0]], [[1, 1], [.72, .28]], [[1, 1], [.28, .72]], [[.72, .28], [1, 0]], [[.28, .72], [0, 1]], [[.72, .28], [0, 0]], [[.28, .72], [0, 0]]]))],
    '011R-46': ['Stergewelf', [-28, -30], 'y', m => ster(m, kwart([[[1, 1], [0.42, 0.42]], [[1, 1], [0.6, 0]], [[1, 1], [0, 0.6]], [[0.6, 0], [1, 0.22]], [[0.6, 0], [1, -0.22]], [[0.42, 0.42], [0.42, 0.18]], [[0.42, 0.42], [0.18, 0.42]], [[0.42, 0.18], [0.6, 0]], [[0.18, 0.42], [0, 0.6]], [[0.42, 0.18], [0, 0]], [[0.18, 0.42], [0, 0]]]))],
    '012L-47': ['Stergewelf', [-28, -30], 'y', m => ster(m, spiegel([[[1, 1], [0, .48]], [[1, 1], [.42, .24]], [[0, .48], [.42, -.24]], [[.42, .24], [0, .24]], [[.42, .24], [1, 0]]]))],
    '012L-48': ['Stergewelf', [-28, -30], 'y', m => ster(m, kwart([[[1, 1], [0, 0.52]], [[1, 1], [0.52, 0]], [[1, 1], [0.36, 0.35]], [[0.36, 0.35], [0.52, 0]], [[0.36, 0.35], [0.11, 0.25]], [[0.11, 0.25], [0, 0.52]], [[0.11, 0.25], [0, 0]]]))],
    '012L-49': ['Stergewelf', [-28, -30], 'y', m => ster(m, kwart([[[1, 1], [.48, 0]], [[1, 1], [0, .48]], [[0, 0], [.48, 0]], [[0, 0], [.34, .34]], [[.34, .34], [.6, .25]], [[.34, .34], [.25, .6]]]), { ring: 1 })],
    '012L-50': ['Stergewelf', [-28, -30], 'y', m => ster(m, kwart([[[1, 1], [.5, 0]], [[1, 1], [0, .5]], [[0, 0], [.5, 0]], [[0, 0], [.33, .33]], [[1, 0], [.33, .33]], [[0, 1], [.33, .33]]]), { ring: 1 })],
    '012L-51': ['Stergewelf', [-28, -30], 'y', m => ster(m, kwart([[[1, 1], [.5, .13]], [[1, 1], [.13, .5]], [[.5, .13], [.74, 0]], [[.5, -.13], [.74, 0]], [[.74, 0], [1, 0]], [[.5, .13], [0, 0]], [[.13, .5], [0, 0]]]), { ring: 1 })],
    '012L-53': ['Stergewelf', [-28, -30], 'y', m => ster(m, spiegel([[[1, 1], [0.34, 0.51]], [[1, 1], [0.68, 0.25]], [[0.34, 0.51], [0, 0.76]], [[0, 0.76], [0.3, 1]], [[0.34, 0.51], [0.34, 0]], [[0, 0.76], [0, 0.25]], [[0, 0.25], [0.34, 0]], [[0.34, 0], [0.68, 0.25]], [[0.68, 0.25], [1, 0]]]))],
    '012L-52': ['Stergewelf', [-28, -30], 'y', m => ster(m, spiegel([[[1, 1], [.24, .22]], [[1, 1], [.66, 0]], [[1, 1], [0, .66]], [[.66, 0], [1, .2]], [[0, .66], [.2, 1]], [[.24, .22], [.66, 0]], [[.24, .22], [0, .66]], [[.24, .22], [0, 0]]]))],
    '012L-54': ['Stergewelf in aansluiting op de koorafsluiting', [-24, -30], 'y', m => { m.schuif(0, 2, 0, () => m.ribgewelf([[2, -2], [2, .2], [1, 1.6], [-1, 1.6], [-2, .2], [-2, -2]], { c: [0, -.7], hc: 2.9, f: h => h > 1.5 ? 2.4 : 1.7 })); m.schuif(0, -2, 0, () => ster(m, [...kwart(DIAG), [[0, 0], [.2, 1]], [[0, 0], [-.2, 1]], [[0, 0], [.2, -1]], [[0, 0], [-.2, -1]]], { f: 1.2, bol: .5 })); }],
    '012L-55': ['Stergewelf', [-22, 20], 'y', m => ster(m, kwart([[[0, 0], [1, 1]], [[1, 1], [.5, 0]], [[1, 1], [0, .5]], [[0, 0], [.5, 0]]]))],
    '012R-57': ['Beginsel van het netgewelf', [-36, 26], 'y', m => { const q = boog(1.8, 2.2), h = (x, y) => { let a = 0, b = 1; for (let i = 0; i < 22; i++) { const s = (a + b) / 2; if (q(s)[0] > abs(y)) a = s; else b = s; } return q((a + b) / 2)[1]; }; m.ton(5.4, q, .12, { kappen: [-1.8, 0, 1.8].map(x => ({ x, h: .8, f: 1.35, z: .02, uit: 2.1 })) }); const net = []; for (let i = -1; i <= 1; i++) for (const s of [-1, 1]) { net.push([[i * 1.8 - .9, -s * 1.8], [i * 1.8 + .9, 0]], [[i * 1.8 + .9, -s * 1.8], [i * 1.8 - .9, 0]]); } m.patroon(net, h); }],
    '012R-58': ['Netgewelf', [-34, -28], 'y', m => { const p = kwart([[[0, 0], [0.35, 0]], [[0, 0], [0.24, 0.25]], [[0.59, 0.6], [0, 0.35]], [[0.59, 0.6], [0.35, 0]], [[0, 0.84], [0.24, 0.25]], [[0.84, 0], [0.24, 0.25]], [[0.59, 0.6], [0.84, 0]], [[0.59, 0.6], [0, 0.84]], [[1, 1], [0.59, 0.6]], [[0.84, 0], [1, 0.38]], [[0.84, 0], [1, -0.38]]]); for (const s of [-1, 1]) m.schuif(s * 2, 0, 0, () => ster(m, p, { bol: .35 })); }],
    '012R-60m': ['Waaiergewelf', [-45, -26], 'y', m => { const A = 2, H = 1.9, q = ellips(A, H), th = .12; m.rond(4, 0, () => { m.met(([x, y, z]) => [A - x, A - y, z], () => { m.lichaam((u, v, w) => { const [y, z] = q(v, w * th), r = max(.03, A - y), a = u * PI / 2; return [r * cos(a), r * sin(a), z]; }, 24, 24, STEEN, 'u0 u1 v1'); for (let i = 0; i <= 8; i++) { const a = i * PI / 16; m.lichaam((u, v, w) => { const [y, z] = q(v, 0), r = max(.03, A - y), t = (u - .5) * .05; return [r * cos(a) - sin(a) * t, r * sin(a) + cos(a) * t, z - .07 * (1 - w)]; }, 1, 24, RIB); } }); m.lichaam((u, v, w) => { const a = u * PI / 2; return [(A - A * cos(a)) * (1 - v), (A - A * sin(a)) * (1 - v), H + w * th]; }, 24, 4, RIB, 'v0'); }); m.schuif(0, 0, H - .12, () => { m.ring(.38, .07, 0, .14, RIB); m.cilinder(.12, .14); }); m.plat(recht(A, A)); }],
    '013L-62': ['Cirkelvormige koepel', [-30, 24], 'y', m => { m.koepel(boog(2), .22); m.ring(2, .3, -.3, 0); }, .5],
    '013L-63': ['Spitsboogvormige koepel', [-30, 18], 'y', m => { m.koepel(boog(1.7, 2.4), .16); m.ring(1.7, .3, -.7, 0); }],
    '013L-64': ['Vlakke koepel', [-30, 22], 'y', m => { m.koepel(boog(2.2, .75), .16); m.ring(2.2, .3, -.5, 0); }],
    '013L-65': ['Spitsboogvormige koepel op achtkanten plattegrond', [-20, 22], 'y', m => { m.rond(8, 0, () => { m.schild(8, 1.8, boog(1.8, 2.5), .15); m.lichaam((u, v, w) => { const y = 1.8 + .25 * w; return [(2 * u - 1) * y * tan(PI / 8), y, lerp(-.9, 0, v)]; }, 1, 1, MUUR); }); }],
    '013L-66': ['Schermkoepel', [-20, 22], 'y', m => { const n = 16; m.rond(n, 0, () => { const t = PI / n; m.lichaam((u, v, w) => { const a = (2 * u - 1) * t, [r, z] = boog(1.5, 2.2)(v, w * .13), k = 1 + .14 * cos(a / t * PI / 2) * min(1, r / .4); return [r * k * sin(a), r * k * cos(a), z]; }, 10, 24, STEEN, 'u0 u1 v0'); m.lichaam((u, v, w) => { const a = (2 * u - 1) * t, k = 1 + .14 * cos(a / t * PI / 2), r = (1.5 + .13 * w) * k; return [r * sin(a), r * cos(a), lerp(-2.1, 0, v)]; }, 10, 1, MUUR, 'u0 u1 v0'); }); }],
    '013R-67': ['Bolvormige hangkoepel', [-30, 24], 'y', m => { hang(m); }], '013R-68': ['Bolvormige hangkoepel', [-24, 28], 'y', m => hang(m)], '014L-77': ['Bolvormige hangkoepel op rechthoekigen plattegrond', [-24, 26], 'y', m => hang(m, 2.3, 1.6)], '015L-86': ['Boheemsch gewelf als hangkoepel op rechthoekigen plattegrond', [-30, 24], 'y', m => hang(m, 2.2, 1.6)],
    '013R-69': ['Hangkoepel met gordelbogen', [-32, -22], 'y', m => { m.hangbol(1.8, 1.8, 1.8 * sqrt(2), .18); m.rond(4, 0, () => m.ton(.6, boog(1.8), .3, { x0: 2.1, mat: RIB })); for (const p of recht(2.1, 2.1)) m.poot(p, .6, 1.4); }],
    '013R-71': ['Beginsel der pendentiefs', [-28, 26], 'y', m => { m.hangbol(1.8, 1.8, 1.8 * sqrt(2), .14, { rin: 1.8 }); m.plat(recht(1.8, 1.8)); }],
    '014L-72': ['Beginsel der pendentiefs, met de koepel erboven', [-28, 22], 'y', m => { m.hangbol(1.8, 1.8, 1.8 * sqrt(2), .14, { rin: 1.8 }); m.schuif(0, 0, 1.8, () => m.koepel(boog(1.8), .14)); m.plat(recht(1.8, 1.8)); }],
    '014L-73': ['Pendentiefkoepel', [-30, 20], 'y', m => pendentief(m)], '014L-74m': ['Pendentiefkoepel met lantaarn', [-30, -20], 'y', m => pendentief(m, 0, true)], '014L-75': ['Pendentiefkoepel met tamboer', [-28, 20], 'y', m => pendentief(m, 1.2)],
    '014L-76': ['Koepel met lantaarn', [-30, 16], 'y', m => { m.koepel(boog(2.2), .22, { s1: .86 }); m.ring(2.2, .35, -.5, 0); lantaarn(m, 2.12, .5); }, .5],
    '014R-81': ['Hangkoepel tusschen vier tongewelven', [-30, 24], 'y', m => { const a = 1.7; m.hangbol(a, a, a * sqrt(2), .16, { rin: 1.45 }); m.schuif(0, 0, sqrt(2 * a * a - 1.45 ** 2), () => { m.ring(1.45, .2, -.05, .28, RIB); m.schuif(0, 0, .28, () => m.koepel(boog(1.45, .7), .16)); }); m.rond(4, 0, () => { m.ton(1.1, boog(a), .16, { x0: a + .55 }); for (const k of [-1, 1]) m.blok(a, a + 1.1, k * a, k * (a + .35), -1.2, 0); }); }],
    '014R-82': ['Boheemsch gewelf op rechthoekigen plattegrond', [-34, 24], 'y', m => boheems(m, 2.6, 1.9, 5.2)], '014R-83': ['Boheemsch gewelf op achtkanten plattegrond', [-20, 26], 'y', m => { const p = veelhoek(8, 2.3, PI / 8), R = 4.4; m.hangbol(0, 0, R, .16, { z: -sqrt(R * R - 2.3 ** 2), punten: p }); m.rond(8, 0, () => { const y = 2.3 * cos(PI / 8), r = sqrt(R * R - y * y); m.lichaam((u, v, w) => { const x = (2 * u - 1) * 2.3 * sin(PI / 8) * (y + .3 * w) / y; return [x, y + .3 * w, lerp(-1, sqrt(max(0, r * r - min(abs(x), 2.3 * sin(PI / 8)) ** 2)) - sqrt(R * R - 2.3 ** 2), v)]; }, 14, 1, MUUR); }); }],
    '015L-84': ['Boheemsch gewelf als tongewelf met gebogen richtlijn', [-32, 26], 'y', m => { const q = boog(1.6, .75), R = 6; m.met(([x, y, z]) => [x, y, z + sqrt(R * R - x * x) - sqrt(R * R - 2.5 ** 2)], () => { for (const k of [-1, 1]) m.lichaam((u, v, w) => { const [y, z] = q(v, w * .16); return [lerp(-2.5, 2.5, u), k * y, z]; }, 24, 16); }); m.plat(recht(2.5, 1.6)); for (const p of recht(2.5, 1.6)) m.poot(p, .3, .7); }],
    '015L-85': ['Boheemsch gewelf als ellipsoïde', [-32, 28], 'y', m => { const k = 1.55; m.met(([x, y, z]) => [x * k, y, z * .8], () => m.hangbol(1.6, 1.6, 1.6 * sqrt(2), .16)); m.plat(recht(1.6 * k, 1.6)); }],
    '015L-87': ['Halfsteens tongewelf', [-66, 14], 'x', m => kelder(m, 1.5, .11)], '015L-880': ['Halfsteens tongewelf met gordelbogen', [-66, 14], 'x', m => kelder(m, 1.7, .11, { gordel: .11 })], '015R-89': ['Steens tongewelf', [-66, 14], 'x', m => kelder(m, 2.2, .22)], '015R-90': ['Steens tongewelf met gordelbogen', [-66, 14], 'x', m => kelder(m, 2.5, .22, { gordel: .11 })], '015R-92': ['Tongewelf van negen meter', [-66, 14], 'x', m => kelder(m, 3, .22, { gordel: .22 })],
    '016R-99': ['Tongewelf met krans en steekkap', [-46, 22], 'x', m => { m.ton(5, boog(1.6), .26, { kappen: [{ x: .4, h: .7, z: .3, uit: 2, kant: -1 }] }); m.met(p => p, () => m.ton(.4, (s, d) => boog(1.6)(s, d + .26), .12, { x0: -2.3, mat: RIB })); }],
    '026R-135': ['Kruisgewelf in schuin verband', [-32, 24], 'y', m => { m.rond(4, 0, () => m.kap(2, 2, boog(2), .24)); }],
    '028L-142': ['Kruisgewelf op rechthoekigen plattegrond', [-26, 20], 'y', m => { const f = 1.9, qa = boog(1.9), qb = ellips(2.8, f); m.rond(2, 0, () => m.kap(2.8, 1.9, qa, .15)); m.draai(PI / 2, () => m.rond(2, 0, () => m.kap(1.9, 2.8, qb, .15))); m.plat(recht(2.8, 1.9)); m.lijn([2.8, 1.9, 0], [-2.8, -1.9, 0]); m.lijn([2.8, -1.9, 0], [-2.8, 1.9, 0]); }],
    '044R-216e': ['Ribkoepel met lantaarn op een vierkanten onderbouw', [-28, 14], 'y', m => { m.rond(12, 0, () => { m.schild(12, 2, boog(2), .15); const q = boog(2 / cos(PI / 12), 2); m.draai(PI / 12, () => m.rib([0, 2 / cos(PI / 12)], [0, 0], q, { b: .12, h: .16, tot: .9 })); }); lantaarn(m, 1.98, .42); m.ring(2, .35, -.35, 0, RIB); m.schuif(0, 0, -2.6, () => { m.hangbol(2, 2, 2 * sqrt(2), .2, { rin: 2, z: .25 }); m.rond(4, 0, () => m.boogmuur(2, .4, boog(2), 2.25, 2.4, MUUR, 1)); }); }, .5],
    '049R-232': ['Twee Boheemsche gewelven naast elkaar', [-38, 24], 'y', m => { for (const s of [-1, 1]) m.schuif(s * 2.05, 0, 0, () => boheems(m, 1.9, 1.9, 4.2)); }],
    '053L-241b': ['Kruisgewelf op rechthoekig veld', [-28, 22], 'y', m => m.ribgewelf(recht(2.7, 1.6), { hc: 2.2, f: h => h > 2 ? 2.1 : 1.7, ribben: false, gordel: false, steek: .12 })],
    '065L-274': ['Betonnen schaalgewelf met randbint en dwarsverstijving', [-36, 24], 'x', m => { const q = boog(1.6, .8); m.ton(6, q, .08, { mat: BETON }); for (const k of [-1, 1]) { m.blok(-3, 3, k * 1.6, k * 1.75, -.35, .08, BETON); for (const x of [-3, 3]) { m.lichaam((u, v, w) => { const [y, z] = q(u, 0); return [x - Math.sign(x) * .15 * w, k * y, lerp(-.25, z, v)]; }, 20, 1, BETON, 'v0 v1 u0'); m.blok(x, x - Math.sign(x) * .22, k * 1.55, k * 1.77, -1.3, -.25, BETON); } } }],
    '065R-276a': ['Veelhoekkoepel van gewapend beton', [-20, 24], 'y', m => { m.rond(4, 0, () => m.schild(4, 2, boog(2, 1.15), .08, { mat: BETON })); for (const p of recht(2, 2)) m.poot(p, .16, .9, BETON); m.rond(4, 0, () => m.blok(-2.08, 2.08, 1.95, 2.08, -.18, .02, BETON)); }],
    '065R-277': ['Achthoekige koepel, naar de randen open', [-14, 24], 'y', m => { const A = 2.5, t = tan(PI / 8); m.rond(8, 0, () => m.helft(boog(A, 1.4), .07, y => -max(0, min(y * t, (A - y) / t)), y => max(0, min(y * t, (A - y) / t)), 1, null, BETON)); for (const p of veelhoek(8, A)) m.poot(p, .14, .6, BETON); m.plat(veelhoek(8, A)); }],
    '065R-278': ['Halfkoepel als muziektent', [-58, 18], 'y', m => { for (const i of [0, 1]) m.lichaam((u, v, w) => { const [r, z] = boog(1.9)(v, w * .1), a = (i + u) * PI / 2; return [r * cos(a), r * sin(a) * 1.25, z]; }, 24, 24, BETON, 'v0'); m.lichaam((u, v, w) => { const a = u * PI, r = 1.9 + .25 * w; return [r * cos(a), r * sin(a) * 1.25, lerp(-.95, 0, v)]; }, 40, 1, BETON); for (const k of [-1, 1]) m.lichaam((u, v, w) => { const [y, z] = boog(1.9)(v, lerp(0, .22, w)); return [k * y, lerp(-.18, .02, u), z]; }, 1, 24, BETON); }],
    '066L-279': ['Drie halve koepels tegen een tongewelf', [-125, 30], 'y', m => klaver(m, false)], '066L-280': ['Koepel tusschen drie halve koepels en een tongewelf', [-125, 30], 'y', m => klaver(m, true)],
    '066L-281a': ['Schaalkoepel op zeshoekigen plattegrond', [-8, 18], 'y', m => { const p = veelhoek(6, 2.5, 0), R = 3.3, z = -sqrt(R * R - 2.5 ** 2); m.hangbol(0, 0, R, .08, { z, punten: p, mat: BETON }); m.rond(6, 0, () => { const y = 2.5 * cos(PI / 6), r = sqrt(R * R - y * y); m.lichaam((u, v, w) => { const x = (2 * u - 1) * 1.25; return [x, y - .1 * w, lerp(0, sqrt(r * r - x * x) + z, v)]; }, 20, 1, BETON, 'v0 v1'); m.blok(-1.25, 1.25, y - .1, y, -1, 0, BETON); }); }],
    '066L-281b': ['Omwentelingskoepels op kolomafstanden', [-34, 24], 'y', m => { for (const i of [-1, 0, 1]) m.schuif(i * 3.4, 0, 0, () => { const A = 1.6, B = 2.1, R = 3.6, z = -sqrt(R * R - A * A - B * B); m.hangbol(A, B, R, .07, { z, mat: BETON }); for (const k of [-1, 1]) { m.lichaam((u, v, w) => { const x = (2 * u - 1) * A; return [x, k * (B - .08 * w), lerp(-.1, sqrt(R * R - B * B - x * x) + z, v)]; }, 20, 1, BETON, 'v0 v1'); m.lichaam((u, v, w) => { const y = (2 * u - 1) * B; return [k * (A - .08 * w), y, lerp(-.1, sqrt(R * R - A * A - y * y) + z, v)]; }, 20, 1, BETON, 'v0 v1'); } }); for (const k of [-1, 1]) { m.blok(-5.1, 5.1, k * 2, k * 2.25, -.8, 0, BETON); m.blok(k * 4.95, k * 5.15, -2, 2, -.8, 0, BETON); } }],
    '066L-282': ['Hal met drie dwarse schaalgewelven', [-35, 26], 'x', m => { for (const i of [-1, 0, 1]) m.schuif(i * 1.7, 0, 0, () => { const R = 9; const lang = y => sqrt(R * R - y * y) - sqrt(R * R - 9); for (const k of [-1, 1]) m.lichaam((u, v, w) => { const [x, z] = boog(.8, .38)(v, w * .06), y = lerp(-3, 3, u); return [k * x, y, z + lang(y)]; }, 24, 10, BETON); for (const x of [-.8, .8]) { m.lichaam((u, v, w) => { const y = lerp(-3, 3, u); return [x + .06 * (w - .5), y, lang(y) + .1 * v]; }, 24, 1, BETON); m.blok(x - .06, x + .06, -3, 3, -.14, 0, BETON); for (let j = -2.5; j < 2.6; j += .5) m.blok(x - .04, x + .04, j - .04, j + .04, 0, lang(j), BETON); for (const k of [-1, 1]) m.lichaam((u, v, w) => [x + .1 * (u - .5), k * lerp(3.35, 2.95, v) + .22 * (w - .5), lerp(-1.4, 0, v)], 1, 1, BETON); } }); }],
    '066R-283': ['Koepel van 75 m met rondgang', [-30, 20], 'y', m => { m.koepel(boog(2.2, 1.25), .06, { mat: BETON }); m.ring(2.15, .12, -.12, .05, BETON); m.ring(2.3, .75, -.1, 0, BETON); for (let i = 0; i < 24; i++) m.draai(i * PI / 12, () => { m.blok(2.1, 2.22, -.05, .05, -.75, -.1, BETON); }); m.ring(3, .08, -.75, 0, BETON); }],
  };
  function hang(m, A = 1.8, B = 1.8) { m.hangbol(A, B, hypot(A, B), .16); m.plat(recht(A, B)); m.lijn([A, B, 0], [-A, -B, 0]); m.lijn([A, -B, 0], [-A, B, 0]); }
  function lantaarn(m, z, r) { m.schuif(0, 0, z, () => { m.ring(r, .16, -.06, .14, RIB); for (let i = 0; i < 8; i++) m.draai(i * PI / 4, () => m.blok(r, r + .1, -.05, .05, .14, .75, RIB)); m.ring(r - .02, .16, .75, .85, RIB); m.schuif(0, 0, .85, () => m.koepel(boog(r + .12, .4), .06, { mat: RIB })); }); }
  function pendentief(m, tamboer = 0, top = false) {
    const a = 1.8; m.hangbol(a, a, a * sqrt(2), .18, { rin: a });
    m.schuif(0, 0, a, () => { m.ring(a, .24, -.02, .16, RIB); if (tamboer) m.ring(a, .2, .16, .16 + tamboer, MUUR); m.schuif(0, 0, .16 + tamboer, () => { m.koepel(boog(a), .16, { s1: top ? .85 : 1 }); if (top) lantaarn(m, 1.74, .42); }); });
    m.rond(4, 0, () => m.ton(.45, boog(a), .24, { x0: a + .225, mat: RIB })); for (const p of recht(a + .225, a + .225)) m.poot(p, .45, 1.2);
  }
  function boheems(m, A, B, R) {
    const z = -sqrt(R * R - A * A - B * B); m.hangbol(A, B, R, .16, { z });
    for (const [a, b, s] of [[A, B, 0], [B, A, PI / 2]]) m.draai(s, () => m.rond(2, 0, () => { const r = sqrt(R * R - a * a), f = r + z, q = boog(b, f); m.ton(.35, q, .28, { x0: a + .175, mat: RIB }); }));
    for (const p of recht(A + .17, B + .17)) m.poot(p, .36, 1.1);
  }
  function klaver(m, midden) {
    const r = 1.4, th = .07, q = boog(r); const laag = midden ? .75 : 1;
    const dop = (h) => m.draai(h, () => { for (const i of [0, 1]) m.lichaam((u, v, w) => { const [y, z] = boog(r, r * laag)(v, w * th), a = (i + u) * PI / 2; return [y * cos(a), r + y * sin(a), z]; }, 20, 20, BETON, 'v0'); m.lichaam((u, v, w) => { const a = u * PI, k = r + th * w; return [k * cos(a), r + k * sin(a), lerp(-.8, 0, v)]; }, 40, 1, BETON, 'v0 v1'); });
    dop(0); dop(PI / 2); dop(-PI / 2);
    m.draai(PI, () => { for (const k of [-1, 1]) { m.lichaam((u, v, w) => { const [x, z] = boog(r, r * laag)(v, w * th); return [k * x, lerp(r, r + 2.2, u), z]; }, 6, 20, BETON); m.blok(k * r, k * (r + th), r, r + 2.2, -.8, 0, BETON); } });
    if (midden) { m.met(([x, y, z]) => [x, y, z * laag], () => m.hangbol(r, r, r * sqrt(2), th, { mat: BETON })); } else m.rond(4, 0, () => m.kap(r, r, q, th, { mat: BETON }));
  }

  function bouw(id) { const f = F[id]; if (!f) return null; const m = new Model(); f[3](m); return { naam: f[0], zicht: f[1], snij: f[2], diep: f[4] || 0, pos: new Float32Array(m.pos), nor: new Float32Array(m.nor), tex: new Float32Array(m.tex), mat: new Float32Array(m.mat), lines: new Float32Array(m.lines), lichamen: m.lichamen }; }
  const api = { bouw, lijst: Object.keys(F), naam: id => F[id]?.[0] };
  if (typeof module === 'object') module.exports = api; else root.gewelfVormen = api;
})(typeof window === 'undefined' ? globalThis : window);
