// Bouwstenen voor de 3D-modellen bij de boeken (meter, z omhoog, x langs de as). De modellen zelf staan
// per boek in een eigen bestand ernaast: elk bestand meldt zich aan met boek3d.boek(id, figuren).
// Een lichaam is een vervormde kubus: P(u, v, w) geeft een punt; w loopt door de dikte.
// Bogen zijn functies q(s, d) -> [y, z]: s van de geboorte (0) naar de kruin (1), d is de afstand
// buiten het binnenwelfvlak. Zo sluiten binnen- en buitenkant op graten en kelen vanzelf aan.
(function (root) {
  'use strict';
  const { PI, sin, cos, acos, asin, tan, sqrt, hypot, min, max, abs } = Math;
  const lerp = (a, b, t) => a + (b - a) * t;
  // Materialen: steen met voegen, natuursteen, muur, beton, vulling, hout, glas, losse baksteen, mortel,
  // staal, lood of zink, dakpan, lei, grond, wit porselein of email. KOPS is kopshout: dat kiest de kern zelf. BLOK is natuursteen uit één stuk, zonder getekende voegen.
  const STEEN = 0, RIB = 1, MUUR = 2, BETON = 3, VUL = 4, HOUT = 5, GLAS = 6, BAK = 7, MORTEL = 8, STAAL = 9, LOOD = 10, PAN = 11, LEI = 12, GROND = 13, WIT = 14, KOPS = 15, BLOK = 16;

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
    constructor() { this.pos = []; this.nor = []; this.tex = []; this.mat = []; this.lines = []; this.tf = p => p; this.lichamen = 0; this.zaad = 7; this.delen = []; this.nest = 0; }
    // `naam` is de profielnaam bij gewalst staal.
    // Een los onderdeel begint: de viewer kan het aanwijzen en uit elkaar schuiven. Alles binnen `groep` is één onderdeel.
    deel(los = false, naam = '') { if (!this.nest || los) this.delen.push([this.pos.length / 3, this.lines.length / 3, los, naam]); }
    groep(bouw) { this.deel(); this.nest++; bouw(); this.nest--; }
    // Alles wat binnen `bouw` gemaakt wordt, gaat door de vervorming f.
    met(f, bouw) { const oud = this.tf; this.tf = p => oud(f(p)); bouw(); this.tf = oud; }
    lijn(...punten) { if (!this.nest && !this.delen.at(-1)?.[2]) this.deel(true); for (let i = 1; i < punten.length; i++) { const a = punten[i - 1], b = punten[i], n = max(1, Math.round(hypot(...a.map((v, k) => v - b[k])) / .3)); for (let k = 0; k < n; k += 1) { const p = t => this.tf(a.map((v, j) => lerp(v, b[j], t))); this.lines.push(...p((k + .2) / n), ...p((k + .8) / n)); } } }
    lichaam(P, nu = 1, nv = 1, mat = STEEN, rand = 'u0 u1 v0 v1') {
      this.deel(); const Q = (u, v, w) => this.tf(P(u, v, w));
      // Draairichting: bij een gespiegelde vorm staan de vlakken binnenstebuiten.
      let det = 0; const e = 1e-3;
      for (const [u, v] of [[.5, .5], [.3, .4], [.7, .6], [.5, .2], [.4, .8]]) {
        const p = Q(u, v, .5), D = [Q(u + e, v, .5), Q(u, v + e, .5), Q(u, v, .5 + e)].map(q => q.map((c, k) => (c - p[k]) / e));
        det += D[0][0] * (D[1][1] * D[2][2] - D[1][2] * D[2][1]) - D[0][1] * (D[1][0] * D[2][2] - D[1][2] * D[2][0]) + D[0][2] * (D[1][0] * D[2][1] - D[1][1] * D[2][0]);
      }
      const om = det < 0, begin = this.pos.length;
      this.vlak((a, b) => Q(a, b, 1), nu, nv, mat, om); this.vlak((a, b) => Q(a, b, 0), nu, nv, mat, !om);
      this.vlak((a, b) => Q(1, a, b), nv, 1, mat, om, true); this.vlak((a, b) => Q(0, a, b), nv, 1, mat, !om, true);
      this.vlak((a, b) => Q(b, 1, a), 1, nu, mat, om, true); this.vlak((a, b) => Q(b, 0, a), 1, nu, mat, !om, true);
      this.keerOm(begin);
      if (mat === HOUT) {
        // De nerf loopt langs de langste kant; bij rondhout langs de as, bij gebogen hout met de bocht mee.
        const R = [[Q(0, .5, .5), Q(1, .5, .5)], [Q(.5, 0, .5), Q(.5, 1, .5)], [Q(.5, .5, 0), Q(.5, .5, 1)]].map(([a, b]) => b.map((c, k) => c - a[k])), l = R.map(q => hypot(...q));
        if (nu === 1 && nv === 1) this.nerf(begin, R[l.indexOf(max(...l))]); else if (nv === 1 && nu > 6 && l[0] < 1e-4) this.nerf(begin, R[1]);
      }
      const trek = (f, n) => { let p = f(0); for (let i = 1; i <= n; i++) { const q = f(i / n); if (hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) > 1e-5) this.lines.push(...p, ...q); p = q; } };
      for (const w of [0, 1]) { if (/u0/.test(rand)) trek(t => Q(0, t, w), nv); if (/u1/.test(rand)) trek(t => Q(1, t, w), nv); if (/v0/.test(rand)) trek(t => Q(t, 0, w), nu); if (/v1/.test(rand)) trek(t => Q(t, 1, w), nu); }
      this.lichamen++;
    }
    // Hout vanaf punt `begin` met de nerf in richting d. De tint van het stuk zit in de honderdtallen van de tweede maat.
    nerf(begin, d) {
      const { pos: p, nor: n, tex: t, mat } = this, l = hypot(...d) || 1, tint = 100 * (1 + Math.floor(this.gok() * 60)), a = d.map(v => v / l), b = abs(a[2]) < .9 ? [a[1], -a[0], 0] : [0, a[2], -a[1]], lb = hypot(...b), c = b.map(v => v / lb), e = [a[1] * c[2] - a[2] * c[1], a[2] * c[0] - a[0] * c[2], a[0] * c[1] - a[1] * c[0]];
      const o = p.slice(begin, begin + 3), punt = (i, q) => (p[i] - o[0]) * q[0] + (p[i + 1] - o[1]) * q[1] + (p[i + 2] - o[2]) * q[2];
      for (let i = begin; i < p.length; i += 3) {
        const j = i / 3, k = n[i] * a[0] + n[i + 1] * a[1] + n[i + 2] * a[2], y = punt(i, c), z = punt(i, e);
        if (abs(k) > .75) { mat[j] = KOPS; t[2 * j] = y; t[2 * j + 1] = z; } else { const s = abs(n[i] * c[0] + n[i + 1] * c[1] + n[i + 2] * c[2]) > .7; t[2 * j] = punt(i, a); t[2 * j + 1] = tint + 50 + (s ? z : y); }
      }
    }
    // Knikken en sprongen in P misleiden de afgeleide hierboven: is de inhoud toch negatief, draai dan alle driehoeken om.
    keerOm(begin) {
      const { pos: p, nor: n, tex: t } = this, o = p.slice(begin, begin + 3); let inhoud = 0;
      for (let i = begin; i < p.length; i += 9) {
        const [a, b, c, d, e, f, g, h, k] = p.slice(i, i + 9).map((q, j) => q - o[j % 3]);
        inhoud += a * (e * k - f * h) - b * (d * k - f * g) + c * (d * h - e * g);
      }
      if (inhoud > -1e-9) return;
      for (let i = begin; i < p.length; i++) n[i] = -n[i];
      for (let i = begin; i < p.length; i += 9) {
        for (let j = 3; j < 6; j++) { [p[i + j], p[i + j + 3]] = [p[i + j + 3], p[i + j]]; [n[i + j], n[i + j + 3]] = [n[i + j + 3], n[i + j]]; }
        const q = i / 3 * 2; for (let j = 2; j < 4; j++) [t[q + j], t[q + j + 2]] = [t[q + j + 2], t[q + j]];
      }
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
    blok(x0, x1, y0, y1, z0, z1, mat = MUUR) {
      // Metselwerk: de lagen liggen op alle staande vlakken horizontaal.
      if (mat === STEEN || mat === MUUR) {
        this.lichaam((u, v, w) => [lerp(x0, x1, u), lerp(y0, y1, w), lerp(z0, z1, v)], 1, 1, mat, '');
        for (const z of [z0, z1]) { const r = [[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z], [x0, y0, z]].map(q => this.tf(q)); for (let i = 1; i < 5; i++) this.lines.push(...r[i - 1], ...r[i]); }
        return;
      }
      this.lichaam((u, v, w) => [lerp(x0, x1, u), lerp(y0, y1, v), lerp(z0, z1, w)], 1, 1, mat);
    }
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
    ring(...a) { this.groep(() => this._ring(...a)); }
    _ring(r, dik, z0, z1, mat = MUUR, vorm = () => 1) { for (let i = 0; i < 4; i++) this.lichaam((u, v, w) => { const a = (i + u) * PI / 2, k = vorm(a); return [(r + dik * w) * k * cos(a), (r + dik * w) * k * sin(a), lerp(z0, z1, v)]; }, 24, 1, mat, 'v0 v1'); }
    // Omwentelingskoepel uit boog q, van s0 tot s1.
    koepel(...a) { this.groep(() => this._koepel(...a)); }
    _koepel(q, th, { s0 = 0, s1 = 1, mat = STEEN, vorm = () => 1, deel = 4 } = {}) { for (let i = 0; i < deel; i++) this.lichaam((u, v, w) => { const [r, z] = q(lerp(s0, s1, v), w * th), a = (i + u) * PI / 2, k = vorm(a, r); return [r * k * cos(a), r * k * sin(a), z]; }, 24, 24, mat, s1 < 1 ? 'v0 v1' : 'v0'); }
    // Bolvlak boven een rechthoek 2A x 2B, vanaf de cirkel rin (pendentiefs) of het midden.
    hangbol(...a) { this.groep(() => this._hangbol(...a)); }
    _hangbol(A, B, R, th, { rin = 0, z = 0, mat = STEEN, punten = null } = {}) {
      const rand = punten || [[A, -B], [A, B], [-A, B], [-A, -B]];
      rand.forEach((p, i) => { const p2 = rand[(i + 1) % rand.length];
        this.lichaam((u, v, w) => { const x = lerp(p[0], p2[0], u), y = lerp(p[1], p2[1], u), l = hypot(x, y), k = lerp(rin / l, 1, v), r = k * l; return [k * x, k * y, sqrt(max(0, (R + w * th) ** 2 - r * r)) + z]; }, 28, 18, mat, rin ? 'v0 v1' : 'v1'); });
    }
    // Muur in het vlak x = x0..x0+dik met een boogopening; dicht tot hoogte H.
    boogmuur(...a) { this.groep(() => this._boogmuur(...a)); }
    _boogmuur(x0, dik, q, H, breed, mat = MUUR, voet = 0) {
      for (const k of [-1, 1]) { this.lichaam((u, v, w) => { const [y, z] = q(u, 0); return [x0 + dik * w, k * y, lerp(z, H, v)]; }, 24, 1, mat, 'u0 v0 v1'); const e = q(0, 0)[0]; if (breed > e) this.blok(x0, x0 + dik, k * e, k * breed, -voet, H, mat); }
    }
    trap(n, x0, dx, y0, y1, z0, dz, dik = .1) { for (let i = 0; i < n; i++) this.blok(x0 + i * dx, x0 + (i + 1) * dx, y0, y1, z0 + i * dz - dik, z0 + (i + 1) * dz, RIB); }
    plat(punten) { this.lijn(...[...punten, punten[0]].map(p => [...p, 0])); }
    // Recht lichaam op een veelhoek zonder gaten: P(x, y, w) plaatst een punt van de omtrek; w loopt door de dikte.
    prisma(omtrek, P, mat = BAK, tint = null) {
      this.deel(false, omtrek.naam); const begin = this.pos.length;
      let o = 0; for (let i = 0, n = omtrek.length; i < n; i++) { const a = omtrek[i], b = omtrek[(i + 1) % n]; o += a[0] * b[1] - b[0] * a[1]; }
      const p = o < 0 ? [...omtrek].reverse() : omtrek, n = p.length, Q = (q, w) => this.tf(P(q[0], q[1], w));
      const c = p[0], e = 1e-3, m0 = Q(c, .5), D = [Q([c[0] + e, c[1]], .5), Q([c[0], c[1] + e], .5), Q(c, .5 + e)].map(q => q.map((v, k) => (v - m0[k]) / e));
      const om = D[0][0] * (D[1][1] * D[2][2] - D[1][2] * D[2][1]) - D[0][1] * (D[1][0] * D[2][2] - D[1][2] * D[2][0]) + D[0][2] * (D[1][0] * D[2][1] - D[1][1] * D[2][0]) < 0;
      const t0 = tint ?? this.gok(), glad = omtrek.glad, drie = (a, b, d, ta, tb, td, ka, kb, kd) => {
        if (om) [b, d, tb, td] = [d, b, td, tb];
        const x = b.map((v, k) => v - a[k]), y = d.map((v, k) => v - a[k]), N = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]], l = hypot(...N); if (l < 1e-12) return;
        this.pos.push(...a, ...b, ...d); if (om) [kb, kd] = [kd, kb]; for (const h of [ka, kb, kd]) { this.nor.push(...h || N.map(v => v / l)); this.mat.push(mat); } this.tex.push(...ta, ...tb, ...td);
      };
      const plek = mat === BAK || mat === MORTEL ? () => [t0, 0] : q => [q[0], q[1]];
      for (const [i, j, k] of driehoeken(p)) { const a = p[i], b = p[j], d = p[k]; drie(Q(a, 1), Q(b, 1), Q(d, 1), plek(a), plek(b), plek(d)); drie(Q(a, 0), Q(d, 0), Q(b, 0), plek(a), plek(d), plek(b)); }
      // Ronde leden (omtrek.glad): op een flauwe knik krijgen beide zijvlakken dezelfde richting.
      const rand = glad && p.map((a, i) => { const b = p[(i + 1) % n], x = b[0] - a[0], y = b[1] - a[1], l = hypot(x, y) || 1; return [y / l, -x / l]; }), kant = (i, j) => { const a = rand[i], b = rand[j], v = a[0] * b[0] + a[1] * b[1] > .95 ? [a[0] + b[0], a[1] + b[1]] : a, w = [0, 1, 2].map(k => D[0][k] * v[0] + D[1][k] * v[1]), l = hypot(...w); return w.map(q => q / l); };
      let s = 0; for (let i = 0; i < n; i++) {
        const a = p[i], b = p[(i + 1) % n], l = hypot(b[0] - a[0], b[1] - a[1]), A = Q(a, 0), B = Q(b, 0), C = Q(b, 1), E = Q(a, 1), h = hypot(...E.map((v, k) => v - A[k]));
        const t = mat === BAK || mat === MORTEL ? [[t0, 0], [t0, 0], [t0, 0], [t0, 0]] : [[s, 0], [s + l, 0], [s + l, h], [s, h]]; s += l;
        const g = glad && kant(i, (i + n - 1) % n), g1 = glad && kant(i, (i + 1) % n); drie(A, B, C, t[0], t[1], t[2], g, g1, g1); drie(A, C, E, t[0], t[2], t[3], g, g1, g);
        if (mat !== MORTEL) {
          this.lines.push(...A, ...B, ...E, ...C); const v = p[(i + n - 1) % n], x1 = a[0] - v[0], y1 = a[1] - v[1], x2 = b[0] - a[0], y2 = b[1] - a[1];
          if (abs(x1 * y2 - y1 * x2) > .22 * hypot(x1, y1) * hypot(x2, y2)) this.lines.push(...A, ...E);
        }
      }
      if (mat === HOUT) {
        const w = D[2], d = [0, 0, 0]; let l = hypot(...w); w.forEach((v, k) => { d[k] = v; });
        p.forEach((a, i) => { const b = p[(i + 1) % n], q = [b[0] - a[0], b[1] - a[1]], v = D[0].map((x, k) => x * q[0] + D[1][k] * q[1]), h = hypot(...v); if (h > l) { l = h; v.forEach((x, k) => { d[k] = x; }); } });
        this.nerf(begin, d);
      }
      this.lichamen++;
    }
    // Hout, steen of beton uit rechthoekige delen: vol(x, y, z) zegt of er materiaal zit. Alleen echte
    // buitenvlakken en ribben komen in het model, dus een pen of gat geeft geen naden.
    rooster(xs, ys, zs, vol, mat = HOUT) {
      this.deel(); const begin = this.pos.length;
      const net = a => [...new Set(a.map(v => +v.toFixed(5)))].sort((p, q) => p - q), A = [net(xs), net(ys), net(zs)], N = A.map(a => a.length - 1), mid = (k, i) => (A[k][i] + A[k][i + 1]) / 2;
      const cel = new Map(), V = (i, j, k) => { if (i < 0 || j < 0 || k < 0 || i >= N[0] || j >= N[1] || k >= N[2]) return false; const s = i + ',' + j + ',' + k; if (!cel.has(s)) cel.set(s, !!vol(mid(0, i), mid(1, j), mid(2, k))); return cel.get(s); };
      const T = p => this.tf(p), o = T([0, 0, 0]), D = [T([1, 0, 0]), T([0, 1, 0]), T([0, 0, 1])].map(q => q.map((v, k) => v - o[k]));
      const om = D[0][0] * (D[1][1] * D[2][2] - D[1][2] * D[2][1]) - D[0][1] * (D[1][0] * D[2][2] - D[1][2] * D[2][0]) + D[0][2] * (D[1][0] * D[2][1] - D[1][1] * D[2][0]) < 0;
      const lang = [0, 1, 2].reduce((m, k) => A[k][N[k]] - A[k][0] > A[m][N[m]] - A[m][0] ? k : m, 0);
      for (let i = 0; i < N[0]; i++) for (let j = 0; j < N[1]; j++) for (let k = 0; k < N[2]; k++) { if (!V(i, j, k)) continue;
        for (let as = 0; as < 3; as++) for (const kant of [0, 1]) {
          const c = [i, j, k]; c[as] += kant ? 1 : -1; if (V(...c)) continue;
          const [b1, b2] = [(as + 1) % 3, (as + 2) % 3], I = [i, j, k], P = (u, v) => { const p = []; p[as] = A[as][I[as] + kant]; p[b1] = A[b1][I[b1] + u]; p[b2] = A[b2][I[b2] + v]; return p; };
          let H = [P(0, 0), P(1, 0), P(1, 1), P(0, 1)]; if ((kant === 0) !== om) H = H.reverse();
          const Q = H.map(T), x = Q[1].map((v, n) => v - Q[0][n]), y = Q[3].map((v, n) => v - Q[0][n]), n = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]], l = hypot(...n) || 1;
          for (const t of [0, 1, 2, 0, 2, 3]) { this.pos.push(...Q[t]); this.nor.push(n[0] / l, n[1] / l, n[2] / l); this.mat.push(mat); const q = H[t], d = (lang + 1) % 3 === as ? (lang + 2) % 3 : (lang + 1) % 3; this.tex.push(as === lang ? q[b1] : q[lang], as === lang ? q[b2] : q[d]); }
        }
      }
      if (mat === HOUT) this.nerf(begin, D[lang]);
      for (let as = 0; as < 3; as++) { const b1 = (as + 1) % 3, b2 = (as + 2) % 3;
        for (let i = 0; i < N[as]; i++) for (let j = 0; j <= N[b1]; j++) for (let k = 0; k <= N[b2]; k++) {
          const v = [[-1, -1], [0, -1], [0, 0], [-1, 0]].map(([p, q]) => { const c = []; c[as] = i; c[b1] = j + p; c[b2] = k + q; return V(...c); }), n = v.filter(Boolean).length;
          if (n === 1 || n === 3 || n === 2 && v[0] === v[2]) { const p = u => { const c = []; c[as] = A[as][i + u]; c[b1] = A[b1][j]; c[b2] = A[b2][k]; return T(c); }; this.lines.push(...p(0), ...p(1)); }
        } }
      this.lichamen++;
    }
    // Eén stuk: een blok [x0,x1,y0,y1,z0,z1], met delen eraf en delen erbij (pennen).
    stuk(blok, af = [], bij = [], mat = HOUT) {
      const al = [blok, ...af, ...bij], in_ = (b, x, y, z) => x > b[0] && x < b[1] && y > b[2] && y < b[3] && z > b[4] && z < b[5], k = i => al.flatMap(b => [b[i], b[i + 1]]);
      this.rooster(k(0), k(2), k(4), (x, y, z) => bij.some(b => in_(b, x, y, z)) || in_(blok, x, y, z) && !af.some(b => in_(b, x, y, z)), mat);
    }
    // Plank of balk met een zijaanzicht als veelhoek in x en z, dik van y0 tot y1.
    profiel(punten, y0, y1, mat = HOUT) { this.prisma(punten, (x, z, w) => [x, lerp(y0, y1, w), z], mat); }
    // Plaat op een veelhoek in plattegrond, van z0 tot z1 (z1 mag een functie van x en y zijn).
    plaat(punten, z0, z1, mat = HOUT) { const a = typeof z0 === 'function' ? z0 : () => z0, b = typeof z1 === 'function' ? z1 : () => z1; this.prisma(punten, (x, y, w) => [x, y, lerp(a(x, y), b(x, y), w)], mat); }
    // Dakvlak door drie of meer punten [x, y, z], met lijnen langs de goot; de dikte ligt eronder.
    dakvlak(p, { dik = .12, mat = PAN } = {}) {
      let n = [0, 0, 0]; for (let i = 1; i < p.length - 1; i++) { const x = p[i].map((v, k) => v - p[0][k]), y = p[i + 1].map((v, k) => v - p[0][k]); n = [n[0] + x[1] * y[2] - x[2] * y[1], n[1] + x[2] * y[0] - x[0] * y[2], n[2] + x[0] * y[1] - x[1] * y[0]]; }
      const z = (x, y) => p[0][2] - (n[0] * (x - p[0][0]) + n[1] * (y - p[0][1])) / n[2], g = hypot(n[0], n[1]) || 1, l = hypot(...n) || 1;
      const van = this.tex.length; this.prisma(p.map(q => [q[0], q[1]]), (x, y, w) => [x, y, z(x, y) - dik * (1 - w)], mat);
      for (let i = van / 2, e = this.tex.length / 2; i < e; i++) { const x = this.tex[2 * i], y = this.tex[2 * i + 1]; this.tex[2 * i] = (-n[1] * x + n[0] * y) / g; this.tex[2 * i + 1] = (n[0] * x + n[1] * y) / g * l / abs(n[2] || 1); }
    }
    wand(a, b, z0, za, zb, { dik = .22, top = null, mat = MUUR } = {}) {
      const l = hypot(b[0] - a[0], b[1] - a[1]), dx = (b[0] - a[0]) / l, dy = (b[1] - a[1]) / l;
      this.prisma([[0, z0], [l, z0], [l, zb], ...(top ? [top] : []), [0, za]], (s, z, w) => [a[0] + dx * s - dy * dik * w, a[1] + dy * s + dx * dik * w, z], mat);
    }
    gok() { this.zaad = (this.zaad * 1103515245 + 12345) % 2147483648; return this.zaad / 2147483648; }
    // Rechthoekig hout (of staal) van a naar b; `op` is de richting van de hoogte.
    balk(a, b, breed, hoog, { mat = HOUT, op = [0, 0, 1] } = {}) {
      const d = b.map((v, k) => v - a[k]), l = hypot(...d), x = d.map(v => v / l); let y = [op[1] * x[2] - op[2] * x[1], op[2] * x[0] - op[0] * x[2], op[0] * x[1] - op[1] * x[0]]; const ly = hypot(...y); y = ly > 1e-6 ? y.map(v => v / ly) : [0, 1, 0];
      const z = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]];
      this.lichaam((u, v, w) => a.map((c, k) => c + d[k] * u + y[k] * breed * (v - .5) + z[k] * hoog * (w - .5)), 1, 1, mat);
    }
    // Draailichaam: profiel [[straal, hoogte], ...] van onder naar boven, om de z-as.
    draaiwerk(...a) { this.groep(() => this._draaiwerk(...a)); }
    _draaiwerk(profiel, { mat = RIB, n = 48, van = 0, tot = 2 * PI, groef = null } = {}) {
      const L = [0]; for (let i = 1; i < profiel.length; i++) L.push(L[i - 1] + hypot(profiel[i][0] - profiel[i - 1][0], profiel[i][1] - profiel[i - 1][1]));
      for (let i = 1; i < profiel.length; i++) {
        const [r0, z0] = profiel[i - 1], [r1, z1] = profiel[i]; if (abs(z1 - z0) < 1e-6) continue;
        this.lichaam((u, v, w) => { const h = van + (tot - van) * u, r = max(1e-4, lerp(r0, r1, v) * (groef ? groef(h, lerp(z0, z1, v)) : 1)) * w; return [r * cos(h), r * sin(h), lerp(z0, z1, v)]; }, n, 1, mat, '');
      }
    }
    // Stenen uit een tekening van het boek (scripts/build-boekstenen.py), maten in mm.
    lagen(d, { hoog = .055, voeg = .01, aantal = 8 } = {}) {
      const L = d.l.length; for (let i = 0; i < (L > 1 ? aantal : 1); i++) {
        const { b, m } = d.l[i % L], z = i * (hoog + voeg), P = (x, y, w) => [x, y, z + hoog * w];
        for (const q of b) this.prisma(paren(q), P, BAK); for (const q of m) this.prisma(paren(q), (x, y, w) => [x, y, lerp(z - voeg, z + hoog - .003, w)], MORTEL);
      }
      this.stap = [hoog + voeg, hoog + voeg / 2];
    }
    gevel(d, { diep = .21, mat = BAK } = {}) {
      for (const { b, m, h, r } of d.l) {
        for (const q of b) { const t = this.gok(); this.prisma(paren(q), (x, y, w) => [x, lerp(diep, r ? -.03 : 0, w), y], mat, t); }
        for (const q of h || []) this.prisma(paren(q), (x, y, w) => [x, lerp(diep * .75, diep * .35, w), y], HOUT);
        for (const q of m) this.prisma(paren(q), (x, y, w) => [x, lerp(diep - .004, .006, w), y], MORTEL);
      }
    }
    // Opgebouwde gevel (scripts/boekgevels.py): vormen [materiaal, as, van, tot, omtrek, scheefte], maten in mm.
    // Een omtrek van vier getallen is een rechthoek; de scheefte laat begin of eind meelopen met de omtrek.
    opbouw(d) {
      const zet = ([mat, as, a, b, q, ka = 0, kb = 0, k = 1]) => {
        const o = paren(q.length === 4 ? [q[0], q[1], q[2], q[1], q[2], q[3], q[0], q[3]] : q), l = (p, w) => lerp(a / 1000 + ka * p[k], b / 1000 + kb * p[k], w); o.glad = mat !== BAK && mat !== MORTEL && q.length > 16;
        this.prisma(o, as === 3 ? (e, z, w) => [lerp(a[0] / 1000 + e * a[2], b[0] / 1000 + e * b[2], w), lerp(a[1] / 1000 + e * a[3], b[1] / 1000 + e * b[3], w), z] : as === 0 ? (x, z, w) => [x, l([x, z], w), z] : as === 1 ? (y, z, w) => [l([y, z], w), y, z] : (x, y, w) => [x, y, l([x, y], w)], mat, mat === BAK || mat === MORTEL || mat === BLOK ? this.gok() : null);
      };
      for (const v of d.d) v.g ? this.groep(() => v.g.forEach(zet)) : zet(v);
    }
  }
  const paren = q => { const u = []; for (let i = 0; i < q.length; i += 2) u.push([q[i] / 1000, q[i + 1] / 1000]); return u; };
  // Verdeel een veelhoek (linksom, zonder gaten) in driehoeken.
  function driehoeken(p) {
    const ix = p.map((_, i) => i), uit = [], kr = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); let rond = 0;
    while (ix.length > 3 && rond < ix.length) {
      const n = ix.length, i = rond % n, a = ix[(i + n - 1) % n], b = ix[i], c = ix[(i + 1) % n], k = kr(p[a], p[b], p[c]);
      if (k > 1e-14 && !ix.some(j => j !== a && j !== b && j !== c && kr(p[a], p[b], p[j]) >= 0 && kr(p[b], p[c], p[j]) >= 0 && kr(p[c], p[a], p[j]) >= 0 && hypot(p[j][0] - p[a][0], p[j][1] - p[a][1]) > 1e-9 && hypot(p[j][0] - p[c][0], p[j][1] - p[c][1]) > 1e-9)) { uit.push([a, b, c]); ix.splice(i, 1); rond = 0; } else rond++;
    }
    if (ix.length === 3) uit.push([...ix]); return uit;
  }

  const recht = (A, B) => [[A, -B], [A, B], [-A, B], [-A, -B]];
  const veelhoek = (n, r, a0 = 0) => Array.from({ length: n }, (_, i) => [r * cos(a0 + i * 2 * PI / n), r * sin(a0 + i * 2 * PI / n)]);
  const kwart = (lijnen, n = 4) => { const uit = []; for (let i = 0; i < n; i++) { const a = i * 2 * PI / n, r = ([x, y]) => [x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)]; for (const [p, q] of lijnen) uit.push([r(p), r(q)]); } return uit; };
  const spiegel = lijnen => lijnen.flatMap(([p, q]) => [[p, q], [[-p[0], p[1]], [-q[0], q[1]]], [[p[0], -p[1]], [q[0], -q[1]]], [[-p[0], -p[1]], [-q[0], -q[1]]]]);
  const schaal = (lijnen, a, b = a) => lijnen.map(l => l.map(([x, y]) => [x * a, y * b]));

  // Aanmelden per boek. Een figuur is [naam, [draaiing, hoogte], snijrichting, m => ..., diepte van de eerste snede].
  // Een model staat in meters; `mm` op de figuur (millimeters per eenheid) is voor modellen in een andere maat.
  const boeken = {};
  function boek(id, F) { boeken[id] = Object.assign(boeken[id] || {}, F); }
  // Tekeningen waarvan de stenen uit de tekening zelf komen (data/leesboeken/3d/<boek>-stenen.json).
  function stenen(id, data) {
    const F = {}; for (const [k, d] of Object.entries(data)) F[k] = d.s === 'opbouw' ? [d.n, d.z || [-24, 12], 'x', m => m.opbouw(d)] : d.s === 'lagen' ? [d.n, d.z || [-35, 38], 'z', m => m.lagen(d, d.o)] : [d.n, d.z || [-24, 12], 'x', m => m.gevel(d, d.o)];
    boek(id, F);
  }
  function bouw(id, naam) {
    const f = boeken[id]?.[naam]; if (!f) return null; const m = new Model(); f[3](m);
    return { naam: f[0], zicht: f[1], snij: f[2], diep: f[4] || 0, stap: m.stap || null, mm: f.mm || 1000, pos: new Float32Array(m.pos), nor: new Float32Array(m.nor), tex: new Float32Array(m.tex), mat: new Float32Array(m.mat), lines: new Float32Array(m.lines), lichamen: m.lichamen, ...onderdelen(m) };
  }
  // Per punt het nummer van het onderdeel (0 is los lijnwerk) en per onderdeel het midden.
  function onderdelen(m) {
    const N = m.pos.length / 3, K = m.lines.length / 3, nr = new Float32Array(N), lnr = new Float32Array(K), midden = [[0, 0, 0]], heet = [''], D = m.delen.filter((d, i) => { const e = m.delen[i + 1] || [N, K]; return e[0] > d[0] || e[1] > d[1]; });
    D.forEach((d, i) => {
      const [p1, l1] = D[i + 1] || [N, K]; if (d[2] || p1 === d[0]) return;
      const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let k = d[0] * 3; k < p1 * 3; k++) { lo[k % 3] = min(lo[k % 3], m.pos[k]); hi[k % 3] = max(hi[k % 3], m.pos[k]); }
      nr.fill(midden.length, d[0], p1); lnr.fill(midden.length, d[1], l1); midden.push(lo.map((v, k) => (v + hi[k]) / 2)); heet.push(d[3] || '');
    });
    return { nr, lnr, midden, heet };
  }
  const api = { boek, stenen, bouw, lijst: id => Object.keys(boeken[id] || {}), naam: (id, n) => boeken[id]?.[n]?.[0], Model,
    h: { lerp, ellips, boog, opHoogte, recht, veelhoek, kwart, spiegel, schaal, STEEN, RIB, MUUR, BETON, VUL, HOUT, GLAS, BAK, MORTEL, STAAL, LOOD, PAN, LEI, GROND, WIT, KOPS, BLOK } };
  if (typeof module === 'object') module.exports = api; else root.boek3d = api;
})(typeof window === 'undefined' ? globalThis : window);
