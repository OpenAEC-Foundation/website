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
  // GEEL en ZWART zijn losse gele en donkere baksteen, GLASROOD, GLASGROEN, GLASBLAUW en GLASGEEL zijn stukken gekleurd glas in lood, KOPER is geel koper en BRONS is brons. MARMER (wit) tot en met GRIJSMARMER zijn gepolijste marmersoorten; NOTEN en AHORN zijn donker en licht hout voor inlegwerk; TEGELWIT tot en met TEGELGROEN zijn gebakken vloertegels. Een nieuw materiaal krijgt ook een kleur in viewer.js en ifcx.js, een naam in viewer.js en aanzicht.js en een arcering in aanzicht.js.
  const STEEN = 0, RIB = 1, MUUR = 2, BETON = 3, VUL = 4, HOUT = 5, GLAS = 6, BAK = 7, MORTEL = 8, STAAL = 9, LOOD = 10, PAN = 11, LEI = 12, GROND = 13, WIT = 14, KOPS = 15, BLOK = 16, GEEL = 17, ZWART = 18, GLASROOD = 19, GLASGROEN = 20, GLASBLAUW = 21, GLASGEEL = 22, KOPER = 23, BRONS = 24, MARMER = 25, ZWARTMARMER = 26, ROODMARMER = 27, GROENMARMER = 28, GEELMARMER = 29, GRIJSMARMER = 30, NOTEN = 31, AHORN = 32, TEGELWIT = 33, TEGELZWART = 34, TEGELROOD = 35, TEGELGEEL = 36, TEGELBRUIN = 37, TEGELBLAUW = 38, TEGELGROEN = 39, hout = m => m === HOUT || m === NOTEN || m === AHORN, steentje = m => m === BAK || m === GEEL || m === ZWART;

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
      if (hout(mat)) {
        // De nerf loopt langs de langste kant; bij rondhout langs de as, bij gebogen hout met de bocht mee.
        const R = [[Q(0, .5, .5), Q(1, .5, .5)], [Q(.5, 0, .5), Q(.5, 1, .5)], [Q(.5, .5, 0), Q(.5, .5, 1)]].map(([a, b]) => b.map((c, k) => c - a[k])), l = R.map(q => hypot(...q));
        if (nu === 1 && nv === 1) this.nerf(begin, R[l.indexOf(max(...l))]); else if (nv === 1 && nu > 6 && l[0] < 1e-4) this.nerf(begin, R[1]);
      }
      const trek = (f, n) => { let p = f(0); for (let i = 1; i <= n; i++) { const q = f(i / n); if (hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) > 1e-5) this.lines.push(...p, ...q); p = q; } };
      for (const w of [0, 1]) { if (/u0/.test(rand)) trek(t => Q(0, t, w), nv); if (/u1/.test(rand)) trek(t => Q(1, t, w), nv); if (/v0/.test(rand)) trek(t => Q(t, 0, w), nu); if (/v1/.test(rand)) trek(t => Q(t, 1, w), nu); }
      this.lichamen++;
    }
    // Hout vanaf punt `begin` met de nerf in richting d. De tint van het stuk zit in de honderdtallen van de tweede maat.
    nerf(begin, d, kops = .75) {
      const { pos: p, nor: n, tex: t, mat } = this, l = hypot(...d) || 1, tint = 100 * (1 + Math.floor(this.gok() * 60)), a = d.map(v => v / l), b = abs(a[2]) < .9 ? [a[1], -a[0], 0] : [0, a[2], -a[1]], lb = hypot(...b), c = b.map(v => v / lb), e = [a[1] * c[2] - a[2] * c[1], a[2] * c[0] - a[0] * c[2], a[0] * c[1] - a[1] * c[0]];
      const o = p.slice(begin, begin + 3), punt = (i, q) => (p[i] - o[0]) * q[0] + (p[i + 1] - o[1]) * q[1] + (p[i + 2] - o[2]) * q[2];
      for (let i = begin; i < p.length; i += 3) {
        const j = i / 3, k = n[i] * a[0] + n[i + 1] * a[1] + n[i + 2] * a[2], y = punt(i, c), z = punt(i, e);
        if (abs(k) > kops && mat[j] === HOUT) { mat[j] = KOPS; t[2 * j] = y; t[2 * j + 1] = z; } else { const s = abs(n[i] * c[0] + n[i + 1] * c[1] + n[i + 2] * c[2]) > .7; t[2 * j] = punt(i, a); t[2 * j + 1] = tint + 50 + (s ? z : y); }
      }
    }
    // Draaiwerk in hout: de nerf loopt langs de as, en bij een platte schijf of rozet in het vlak, zoals het uit een plank komt.
    draainerf(van, p, as, mat) {
      if (!hout(mat) || this.pos.length === van) return;
      const lang = Math.abs(p.at(-1)[1] - p[0][1]), breed = 2 * max(...p.map(q => q[0])), k = lang >= breed * .6 ? as : 3 - as, O = this.tf([0, 0, 0]);
      this.nerf(van, this.tf([0, 1, 2].map(i => i === k ? 1 : 0)).map((v, i) => v - O[i]));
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
    // Een paal die in de grond doorloopt: onderaan geen punt maar een afbreeklijn in 3D. De rand vormt een S; aan een kant kijk je in het breukvlak.
    paal(r, z0, z1, mat = HOUT, onder = r) {
      const begin = this.pos.length, h = PI * .16, breuk = (x, y) => { const a = x * cos(h) - y * sin(h), b = -x * sin(h) - y * cos(h); return z0 + 1.15 * onder * a * b; };
      this.lichaam((u, v, w) => { const x = v * cos(2 * PI * u), y = v * sin(2 * PI * u), q = lerp(onder, r, w); return [q * x, q * y, lerp(breuk(x, y), z1, w)]; }, 28, 6, mat, 'v1');
      if (mat === HOUT) this.nerf(begin, [0, 0, 1], .45);
    }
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
      // Meten waar het stuk dikte heeft: bij een verstek kan een hoekpunt precies op nul uitkomen.
      const dik = q => { const a = Q(q, 0), b = Q(q, 1); return hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); }, d0 = dik(p[0]);
      const c = d0 > 1e-3 ? p[0] : p.reduce((u, q) => { const d = dik(q); return d > u[1] + 1e-9 ? [q, d] : u; }, [p[0], d0])[0], e = 1e-3, m0 = Q(c, .5), D = [Q([c[0] + e, c[1]], .5), Q([c[0], c[1] + e], .5), Q(c, .5 + e)].map(q => q.map((v, k) => (v - m0[k]) / e));
      const om = D[0][0] * (D[1][1] * D[2][2] - D[1][2] * D[2][1]) - D[0][1] * (D[1][0] * D[2][2] - D[1][2] * D[2][0]) + D[0][2] * (D[1][0] * D[2][1] - D[1][1] * D[2][0]) < 0;
      const t0 = tint ?? this.gok(), glad = omtrek.glad, drie = (a, b, d, ta, tb, td, ka, kb, kd) => {
        if (om) [b, d, tb, td] = [d, b, td, tb];
        const x = b.map((v, k) => v - a[k]), y = d.map((v, k) => v - a[k]), N = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]], l = hypot(...N); if (l < 1e-12) return;
        this.pos.push(...a, ...b, ...d); if (om) [kb, kd] = [kd, kb]; for (const h of [ka, kb, kd]) { this.nor.push(...h || N.map(v => v / l)); this.mat.push(mat); } this.tex.push(...ta, ...tb, ...td);
      };
      const plek = steentje(mat) || mat === MORTEL ? () => [t0, 0] : q => [q[0], q[1]];
      for (const [i, j, k] of driehoeken(p)) { const a = p[i], b = p[j], d = p[k]; drie(Q(a, 1), Q(b, 1), Q(d, 1), plek(a), plek(b), plek(d)); drie(Q(a, 0), Q(d, 0), Q(b, 0), plek(a), plek(d), plek(b)); }
      // Ronde leden (omtrek.glad): op een flauwe knik krijgen beide zijvlakken dezelfde richting.
      const rand = glad && p.map((a, i) => { const b = p[(i + 1) % n], x = b[0] - a[0], y = b[1] - a[1], l = hypot(x, y) || 1; return [y / l, -x / l]; }), kant = (i, j) => { const a = rand[i], b = rand[j], v = a[0] * b[0] + a[1] * b[1] > .95 ? [a[0] + b[0], a[1] + b[1]] : a, s = om ? -1 : 1, u = [0, 1, 2].map(k => D[1][k] * v[0] - D[0][k] * v[1]), [x, y, z] = D[2], w = [u[1] * z - u[2] * y, u[2] * x - u[0] * z, u[0] * y - u[1] * x], l = hypot(...w) * s; return w.map(q => q / l); };
      let s = 0; for (let i = 0; i < n; i++) {
        const a = p[i], b = p[(i + 1) % n], l = hypot(b[0] - a[0], b[1] - a[1]), A = Q(a, 0), B = Q(b, 0), C = Q(b, 1), E = Q(a, 1), h = hypot(...E.map((v, k) => v - A[k]));
        const t = steentje(mat) || mat === MORTEL ? [[t0, 0], [t0, 0], [t0, 0], [t0, 0]] : [[s, 0], [s + l, 0], [s + l, h], [s, h]]; s += l;
        const g = glad && kant(i, (i + n - 1) % n), g1 = glad && kant(i, (i + 1) % n); drie(A, B, C, t[0], t[1], t[2], g, g1, g1); drie(A, C, E, t[0], t[2], t[3], g, g1, g);
        if (mat !== MORTEL) {
          this.lines.push(...A, ...B, ...E, ...C); const v = p[(i + n - 1) % n], x1 = a[0] - v[0], y1 = a[1] - v[1], x2 = b[0] - a[0], y2 = b[1] - a[1];
          if (abs(x1 * y2 - y1 * x2) > .22 * hypot(x1, y1) * hypot(x2, y2)) this.lines.push(...A, ...E);
        }
      }
      if (hout(mat)) {
        const w = D[2], d = [0, 0, 0]; let l = hypot(...w); w.forEach((v, k) => { d[k] = v; });
        p.forEach((a, i) => { const b = p[(i + 1) % n], q = [b[0] - a[0], b[1] - a[1]], v = D[0].map((x, k) => x * q[0] + D[1][k] * q[1]), h = hypot(...v); if (h > l) { l = h; v.forEach((x, k) => { d[k] = x; }); } });
        // Een boog of krul bestaat uit korte randen: is geen rand langer dan de diepte, dan telt de lengte van de hele omtrek.
        if (l === hypot(...w)) {
          const maat = [...Array(12).keys()].map(k => { const c = cos(k * PI / 12), s = sin(k * PI / 12); let lo = Infinity, hi = -Infinity; for (const q of p) { const m = q[0] * c + q[1] * s; if (m < lo) lo = m; if (m > hi) hi = m; } return hi - lo; });
          let k = maat[0] > maat[6] ? 0 : 6; for (let i = 0; i < 12; i++) if (maat[i] / maat[(i + 6) % 12] > max(1.25, 1.05 * maat[k] / maat[(k + 6) % 12])) k = i;
          const v = D[0].map((x, j) => x * cos(k * PI / 12) + D[1][j] * sin(k * PI / 12)), L = maat[k] * hypot(...v);
          if (L > 1.05 * l && (maat[k] > 1.25 * maat[(k + 6) % 12] || L > 2.5 * l)) v.forEach((x, j) => { d[j] = x; });
        }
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
    // Een doorsnede langs een pad: `ringen` is per punt [plaats, richting (al verlengd voor het verstek), knik];
    // P(a, b, v) zet een punt op zijn plaats. Flauwe knikken in pad en doorsnede worden rond getekend.
    veeg(ringen, dicht, prof, P, mat) {
      this.deel(); const begin = this.pos.length, n = ringen.length, m = prof.length, tot = dicht ? n : n - 1;
      const Q = (i, j) => { const [c, r] = ringen[i % n], [u, v] = prof[j % m]; return this.tf(P(c[0] + r[0] * u, c[1] + r[1] * u, v)); }, O = this.tf(P(0, 0, 0)), X = this.tf(P(1, 0, 0)), Y = this.tf(P(0, 1, 0)), Z = this.tf(P(0, 0, 1));
      // Richtingen lopen via de uitproducten van de assen mee, zodat ze ook bij een scheef gezet onderdeel loodrecht op het vlak staan.
      const as3 = [X, Y, Z].map(e => e.map((v, k) => v - O[k])), uitp = (p, q) => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]], cof = [uitp(as3[1], as3[2]), uitp(as3[2], as3[0]), uitp(as3[0], as3[1])], spiegel = as3[0].reduce((t, v, k) => t + v * cof[0][k], 0) < 0 ? -1 : 1;
      const vec = (x, y, z) => { const w = [0, 1, 2].map(k => spiegel * (cof[0][k] * x + cof[1][k] * y + cof[2][k] * z)), l = hypot(...w) || 1; return w.map(e => e / l); };
      let opp = 0; for (let j = 0; j < m; j++) { const a = prof[j], b = prof[(j + 1) % m]; opp += a[0] * b[1] - b[0] * a[1]; }
      const kant = prof.map((a, j) => { const b = prof[(j + 1) % m], x = b[0] - a[0], y = b[1] - a[1], l = (hypot(x, y) || 1) * (opp < 0 ? -1 : 1); return [y / l, -x / l]; }), glad = (a, b) => a[0] * b[0] + a[1] * b[1] > .9 ? [a[0] + b[0], a[1] + b[1]] : a;
      const rij = Array.from({ length: tot }, (_, i) => { const a = ringen[i][0], b = ringen[(i + 1) % n][0], w = ringen[i][3]; if (w) return w; const x = b[0] - a[0], y = b[1] - a[1], l = hypot(x, y) || 1; return [-y / l, x / l]; });
      const buur = (i, e) => { const j = dicht ? (i + e + tot) % tot : i + e; return rij[j] ? glad(rij[i], rij[j]) : rij[i]; }, wijs = (w, k) => { const l = hypot(...w) || 1; return vec(w[0] / l * k[0], w[1] / l * k[0], k[1]); };
      const s = [0]; for (let i = 1; i <= tot; i++) { const a = Q(i - 1, 0), b = Q(i, 0); s.push(s[i - 1] + hypot(...a.map((v, k) => v - b[k]))); }
      const drie = (a, b, c, na, nb, nc, ta, tb, tc) => { const x = b.map((v, k) => v - a[k]), y = c.map((v, k) => v - a[k]), N = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]; if (hypot(...N) < 1e-12) return; if (N.reduce((q, v, k) => q + v * (na[k] + nb[k] + nc[k]), 0) < 0) [b, c, nb, nc, tb, tc] = [c, b, nc, nb, tc, tb]; this.pos.push(...a, ...b, ...c); this.nor.push(...na, ...nb, ...nc); this.tex.push(...ta, ...tb, ...tc); this.mat.push(mat, mat, mat); };
      let t = 0; for (let j = 0; j < m; j++) {
        const a = prof[j], b = prof[(j + 1) % m], l = hypot(b[0] - a[0], b[1] - a[1]), k0 = glad(kant[j], kant[(j + m - 1) % m]), k1 = glad(kant[j], kant[(j + 1) % m]); if (l < 1e-9) continue;
        const scherp = k0 === kant[j];
        for (let i = 0; i < tot; i++) {
          const w0 = buur(i, -1), w1 = buur(i, 1), A = Q(i, j), B = Q(i + 1, j), C = Q(i + 1, j + 1), D = Q(i, j + 1), T = [[s[i], t], [s[i + 1], t], [s[i + 1], t + l], [s[i], t + l]];
          const nA = wijs(w0, k0), nB = wijs(w1, k0), nC = wijs(w1, k1), nD = wijs(w0, k1);
          drie(A, B, C, nA, nB, nC, T[0], T[1], T[2]); drie(A, C, D, nA, nC, nD, T[0], T[2], T[3]);
          if (scherp) this.lines.push(...A, ...B);
          if ((dicht || i) && w0 === rij[i] && ringen[i][2]) this.lines.push(...A, ...D);
        }
        t += l;
      }
      if (!dicht) for (const [i, w] of [[0, rij[0]], [n - 1, rij[tot - 1]]]) {
        const p = opp < 0 ? prof.map((_, j) => m - 1 - j) : prof.map((_, j) => j), r = vec(w[1] * (i ? 1 : -1), -w[0] * (i ? 1 : -1), 0);
        for (const h of driehoeken(p.map(j => prof[j]))) { const [a, b, c] = h.map(j => p[j]); drie(Q(i, a), Q(i, b), Q(i, c), r, r, r, prof[a], prof[b], prof[c]); }
        for (let j = 0; j < m; j++) this.lines.push(...Q(i, j), ...Q(i, j + 1));
      }
      if (hout(mat) && !dicht) { const w = Q(1, 0).map((v, k) => v - Q(0, 0)[k]); this.nerf(begin, hypot(...w) > 1e-9 ? w : Z.map((v, k) => v - O[k])); } this.lichamen++;
    }
    // Opgebouwde gevel (scripts/boekgevels.py): vormen [materiaal, as, van, tot, omtrek, scheefte], maten in mm.
    // Een omtrek van vier getallen is een rechthoek; de scheefte laat begin of eind meelopen met de omtrek.
    // As 4 is een lijst langs een pad in het gevelvlak: [materiaal, 4, pad (x, z), dicht, doorsnede (links van het pad, y)];
    // `dicht` is 1 voor een gesloten pad en 2 voor een open pad met loodrecht afgesneden einden (de helling van een fronton),
    // 3 voor waterpas afgesneden einden (een schuine lijst die doodloopt op een kroonlijst), 4 en 5 voor alleen het begin of alleen het einde waterpas (het andere loodrecht), 6 en 7 voor alleen het begin of alleen het einde loodrecht;
    // as 5 hetzelfde in plattegrond: pad (x, y), doorsnede (links van het pad, z). As 6 en 7 zijn draaiwerk om een
    // staande as (x, y) of een as naar voren (x, z), met de doorsnede (straal, hoogte of y) en zo nodig groeven [aantal, diepte];
    // een derde getal erachter snijdt het op de as door: -1 laat de linkerhelft staan, 2 de rechterhelft.
    // As 12 is een zuilschacht: [materiaal, 12, x, y, doorsnede van onder naar boven, [aantal groeven, diepte, steeg, van, tot, half]].
    // Een groep {g: [...]} is een onderdeel; met `m` (3 rijen van 4) is hij verplaatst, gedraaid of om een hoek gespiegeld.
    // {l: [...], h: [dx, dz, ...]} zijn losse onderdelen die zich herhalen, {l: [...], e: [...]} staan ook nog eens met elke matrix (12 getallen) in e, en met z: 1 alleen daar.
    // As 9 is een bol stuk (kraal, ei, bloemblad): [materiaal, 9, x, z, [halve breedte, op, neer, y, hoogte, draaiing, punt], helling];
    // as 10 een hoogteveld [materiaal, 10, x, z, [vakje, aantal breed, y, hoogte, effen, vloeiend], letters, drager]: `effen` haalt zo vaak de trapjes van de letters eruit, `vloeiend` haalt ze uit de omtrek en met `drager` (uitsprong per rij) volgt het een gebogen voorkant; as 11 een ronde steel [materiaal, 11, pad, y, [r begin, r eind, hoogte], dikte per punt].
    // As 8 is een klassiek onderdeel uit klassiek.js: [materiaal, 8, x, y, maten, 'soort:orde'].
    opbouw(d) {
      const zet = ([mat, as, a, b, q, ka = 0, kb = 0, k = 1]) => {
        if (as === 4) return this.veeg(langs(paren(a), b), b === 1, paren(q), (x, z, y) => [x, y, z], mat);
        if (as === 10) return this.veld(a / 1000, b / 1000, q.map((v, i) => i === 1 || i > 3 ? v : v / 1000), ka, mat, kb);
        if (as === 11) return this.buis(paren(a), b / 1000, q.map((v, i) => i < 2 ? v / 1000 : v), mat, ka && ka.map(v => v / 1000));
        if (as === 9) return this.bult(a / 1000, b / 1000, q.map((v, i) => i < 5 ? v / 1000 : v), ka, mat);
        if (as === 8) return this.element(ka, a / 1000, b / 1000, q.map(v => v / 1000), mat);
        if (as === 5) return this.veeg(langs(paren(a), b), b === 1, paren(q), (x, y, z) => [x, y, z], mat);
        if (as === 6 || as === 7) { const p = paren(q), half = k === 1 ? 0 : k; const van = this.pos.length; this.veeg(omtrek(a / 1000, b / 1000, p, ka, kb, half), !half, p, as === 6 ? (x, y, z) => [x, y, z] : (x, z, y) => [x, y, z], mat); return this.draainerf(van, p, as === 6 ? 2 : 1, mat); }
        if (as === 12) { const van = this.pos.length, p = paren(q); this.schacht(a / 1000, b / 1000, p, ka, mat); return this.draainerf(van, p, 2, mat); }
        const o = paren(q.length === 4 ? [q[0], q[1], q[2], q[1], q[2], q[3], q[0], q[3]] : q), l = (p, w) => lerp(a / 1000 + ka * p[k], b / 1000 + kb * p[k], w); o.glad = !steentje(mat) && mat !== MORTEL && q.length > 16;
        this.prisma(o, as === 3 ? (e, z, w) => [lerp(a[0] / 1000 + e * a[2], b[0] / 1000 + e * b[2], w), lerp(a[1] / 1000 + e * a[3], b[1] / 1000 + e * b[3], w), z] : as === 0 ? (x, z, w) => [x, l([x, z], w), z] : as === 1 ? (y, z, w) => [l([y, z], w), y, z] : (x, y, w) => [x, y, l([x, y], w)], mat, steentje(mat) || mat === MORTEL || mat === BLOK ? this.gok() : null);
      };
      const groep = v => this.groep(() => v.g.forEach(u => u.g ? doe(u) : zet(u)));
      const doe = ({ g, m, w, n }) => { if (n) { const van = this.pos.length, lijn = this.lines.length; doe({ g, m, w }); if (!w) this.eenDraad(van, g, m); return this.naadloos(lijn, van); } if (w && w[2]) return this.buig(w, () => doe({ g, m })); if (w) { const van = this.pos.length, lijn = this.lines.length; doe({ g, m }); return this.welf(van, lijn, w); } if (!m) return groep({ g }); this.met(p => [0, 4, 8].map(i => m[i] * p[0] + m[i + 1] * p[1] + m[i + 2] * p[2] + m[i + 3] / 1000), () => groep({ g })); };
      const alles = l => { for (const v of l) if (v.l) reeks(v); else v.g ? doe(v) : zet(v); };
      const reeks = ({ l, h = [0, 0], e = [], z }) => { if (!z) for (let i = 0; i < h.length; i += 2) this.met(p => [p[0] + h[i] / 1000, p[1], p[2] + h[i + 1] / 1000], () => alles(l)); for (let k = 0; k < e.length; k += 12) this.met(p => [k, k + 4, k + 8].map(i => e[i] * p[0] + e[i + 1] * p[1] + e[i + 2] * p[2] + e[i + 3] / 1000), () => alles(l)); };
      // De tekening van een vloer is van boven gezien en die van een zoldering van onderen: `l` legt hem plat (1) of hangt hem op (-1).
      if (d.l) this.met(p => [p[0], p[2] * d.l, -p[1] * d.l], () => alles(d.d)); else alles(d.d);
    }
    // Een houten vlak dat uit stukken bestaat is één plank: de nerf loopt overal langs de langste kant van het geheel.
    eenDraad(van, g, m) {
      const plat = e => Array.isArray(e) ? hout(e[0]) && e[1] === 0 ? [e[4]] : [null] : e.l ? e.l.flatMap(plat) : [null], v = g.flatMap(plat); if (v.length < 2 || v.includes(null)) return;
      const maat = d => { const w = v.flatMap(q => q.filter((_, i) => i % 2 === d)); return w.reduce((a, b) => max(a, b)) - w.reduce((a, b) => min(a, b)); }, P = p => this.tf(m ? [0, 4, 8].map(i => m[i] * p[0] + m[i + 1] * p[1] + m[i + 2] * p[2]) : p), o = P([0, 0, 0]);
      for (let i = van / 3; i < this.mat.length; i++) if (this.mat[i] === KOPS) this.mat[i] = HOUT;
      this.nerf(van, P(maat(0) >= maat(1) ? [1, 0, 0] : [0, 0, 1]).map((c, k) => c - o[k]));
    }
    // Een vlak met een gat bestaat uit twee helften: de naad ertussen staat er dubbel en valt weg.
    // Raken twee stukken van verschillend materiaal elkaar, dan is het geen naad maar een kleurgrens: die blijft één keer staan.
    naadloos(van, vlak) {
      const l = this.lines.splice(van), n = new Map(), s = (i, d) => l.slice(i + d, i + d + 3).map(v => v.toFixed(5)).join(), k = i => { const a = s(i, 0), b = s(i, 3); return a < b ? a + ';' + b : b + ';' + a; };
      for (let i = 0; i < l.length; i += 6) n.set(k(i), (n.get(k(i)) || 0) + 1);
      const M = this.mat, soort = i => M[i] === KOPS ? HOUT : M[i], grens = new Set(); let bont = false; for (let i = vlak / 3 + 1; i < M.length && !bont; i++) bont = soort(i) !== soort(i - 1);
      if (bont) {
        const eerst = new Map(), P = this.pos, q = i => P.slice(3 * i, 3 * i + 3).map(v => v.toFixed(5)).join();
        for (let t = vlak / 3; t < M.length; t += 3) { const h = [q(t), q(t + 1), q(t + 2)]; for (let e = 0; e < 3; e++) { const a = h[e], b = h[(e + 1) % 3], z = a < b ? a + ';' + b : b + ';' + a; if (!(n.get(z) > 1)) continue; const o = eerst.get(z); if (o === undefined) eerst.set(z, soort(t)); else if (o !== soort(t)) grens.add(z); } }
      }
      for (let i = 0; i < l.length; i += 6) { const z = k(i); if (n.get(z) === 1 || grens.delete(z)) this.lines.push(...l.slice(i, i + 6)); }
    }
    // Buig wat vanaf `van` getekend is om een bolle of holle lijst: hoogte van het verste punt en de straal (negatief is hol).
    welf(van, lijn, [z0, R]) {
      const d = z => { const u = z - z0 / 1000; return [u * u / R * 500, u / R * 1000]; };
      for (let i = van; i < this.pos.length; i += 3) { const [w, k] = d(this.pos[i + 2]), n = [this.nor[i], this.nor[i + 1], this.nor[i + 2] - k * this.nor[i + 1]], l = hypot(...n) || 1; this.pos[i + 1] += w; for (let j = 0; j < 3; j++) this.nor[i + j] = n[j] / l; }
      for (let i = lijn; i < this.lines.length; i += 3) this.lines[i + 1] += d(this.lines[i + 2])[0];
    }
    // Een plaat die naar voren of naar achteren omkrult: `bouw` tekent hem vlak op zijn eigen plaats, daarna buigt hij vanaf `p0` met straal R langs x (as 1) of langs de hoogte (as 2).
    // As 3 wikkelt een uitslag om een staande as op x = p0 en diepte u: op straal R is de uitslag op ware breedte, de uitsprong voor het vlak is de afstand tot de as.
    buig([p0, R, as, u0 = 0], bouw) {
      const tf = this.tf, van = this.pos.length, lijn = this.lines.length, k = as === 2 ? 2 : 0, O = tf([0, 0, 0]), A = [[1, 0, 0], [0, 1, 0], [0, 0, 1]].map(p => tf(p).map((v, i) => v - O[i]));
      this.tf = p => p; bouw(); this.tf = tf;
      const x = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], C = [x(A[1], A[2]), x(A[2], A[0]), x(A[0], A[1])], om = as === 3, s = A[0][0] * C[0][0] + A[0][1] * C[0][1] + A[0][2] * C[0][2] < 0 ? -1 : 1, plek = (l, i) => { const p = [l[i], l[i + 1], l[i + 2]], u = p[k] - p0 / 1000; if (om) { const a = u / R * 1000; tf([p0 / 1000 - p[1] * sin(a), p[1] * cos(a) - u0 / 1000, p[2]]).forEach((v, j) => { l[i + j] = v; }); return a; } p[1] += u * u / R * 500; tf(p).forEach((v, j) => { l[i + j] = v; }); return u / R * 1000; };
      for (let i = van; i < this.pos.length; i += 3) { const r = -this.pos[i + 1], h = plek(this.pos, i); let n = [this.nor[i], this.nor[i + 1], this.nor[i + 2]]; if (om) { const c = cos(h), e = sin(h), q = n[0] * R / 1000 / max(r, 1e-4); n = [c * q - e * n[1], e * q + c * n[1], n[2]]; } else n[k] -= h * n[1]; const N = [0, 1, 2].map(j => s * (n[0] * C[0][j] + n[1] * C[1][j] + n[2] * C[2][j])), l = hypot(...N) || 1; for (let j = 0; j < 3; j++) this.nor[i + j] = N[j] / l; }
      for (let i = lijn; i < this.lines.length; i += 3) plek(this.lines, i);
      if (s < 0) for (let i = van / 3; i < this.pos.length / 3; i += 3) for (const [l, n] of [[this.pos, 3], [this.nor, 3], [this.tex, 2], [this.mat, 1]]) for (let j = 0; j < n; j++) [l[(i + 1) * n + j], l[(i + 2) * n + j]] = [l[(i + 2) * n + j], l[(i + 1) * n + j]];
    }
    // Een zuilschacht met halfronde groeven. `diep` is een deel van de straal en `steeg` het deel van de steek dat vlak blijft; vanaf `van` en tot `tot` (hoogten) lopen de groeven rond uit. `half` boven 2 is een snede te lood, zoveel mm links van de as; alleen het linkerdeel blijft over.
    schacht(cx, cy, prof, [n, diep, steeg = 0, van = null, tot = null, half = 0], mat) {
      this.deel(); const snede = half > 2 ? -half / 1000 : null; if (snede !== null) half = 0; const M = 6, W = PI / n * (1 - steeg), kant = half === 2 ? -1 : 1, R = z => { let i = 1; while (i < prof.length - 1 && prof[i][1] < z) i++; const [r0, z0] = prof[i - 1], [r1, z1] = prof[i]; return lerp(r0, r1, (z - z0) / (z1 - z0 || 1)); };
      const [v, t] = [van, tot].map(e => e === null ? null : e / 1000), einde = z => R(z) * sin(W), open = z => { let s = 1; for (const [e, k] of [[v, 1], [t, -1]]) if (e !== null) { const u = (z - e) * k / einde(e); s = min(s, u <= 0 ? 0 : u >= 1 ? 1 : sqrt(1 - (1 - u) ** 2)); } return s; };
      const Z = prof.map(p => p[1]); for (const [e, k] of [[v, 1], [t, -1]]) if (e !== null) for (let i = 0; i < 6; i++) Z.push(e + k * einde(e) * (1 - cos(PI * i / 10)));
      const zs = Z.sort((a, b) => a - b).filter((z, i, l) => !i || z - l[i - 1] > 2e-5), J = zs.length - 1, rs = zs.map(R), ss = zs.map(open);
      const O = this.tf([0, 0, 0]), A = [[1, 0, 0], [0, 1, 0], [0, 0, 1]].map(p => this.tf(p).map((w, k) => w - O[k])), wijs = w => { const u = [0, 1, 2].map(k => A[0][k] * w[0] + A[1][k] * w[1] + A[2][k] * w[2]), l = hypot(...u) || 1; return u.map(e => e / l); };
      const kol = []; for (let k = 0; k <= (half ? n / 2 : n - 1); k++) for (let m = half && !k ? M / 2 : 0; m <= (half && k === n / 2 ? M / 2 : M); m++) kol.push([k, m]);
      const plek = (k, m, j) => { const a = -PI / 2 - kant * (2 * PI * k / n - cos(PI * m / M) * W * ss[j]), r = rs[j] * (1 - diep * sin(PI * m / M) * ss[j]); return [r * cos(a), r * sin(a), a]; };
      // Wat voorbij de snede ligt, valt samen met het punt waar de omtrek de snede kruist: voor of achter.
      const ring = zs.map((_, j) => { const q = kol.map(([k, m]) => plek(k, m, j)); if (snede === null) return q; const rand = [], van = []; q.forEach((p, i) => { const e = q[(i + 1) % q.length], u = p[0] > snede, v = kol[i][0] < n / 4; if (u !== e[0] > snede && u === v && (v || !rand[1])) { const t = (snede - p[0]) / (e[0] - p[0]); rand[v ? 0 : 1] = [snede, lerp(p[1], e[1], t), lerp(p[2], e[2], t), 1]; van[v ? 0 : 1] = i; } }); return q.map((p, i) => i <= van[0] || kol[i][0] >= n * .75 ? rand[0] : i > van[1] ? rand[1] : p); });
      const P = kol.map((_, i) => zs.map((z, j) => { const [x, y, a] = ring[j][i]; return [this.tf([cx + x, cy + y, z]), [a * rs[j], z]]; }));
      const hel = j => { const a = max(0, j - 1), b = min(J, j + 1); return (rs[b] - rs[a]) / (zs[b] - zs[a]); }, bol = kol.map(([k, m]) => zs.map((z, j) => { const a = plek(k, m, j)[2]; return wijs([cos(a), sin(a), -hel(j)]); }));
      const hol = kol.map(([k, m]) => zs.map((z, j) => { const a = plek(k, max(0, m - 1), j), b = plek(k, min(M, m + 1), j), c = plek(k, m, max(0, j - 1)), d = plek(k, m, min(J, j + 1)), u = [b[0] - a[0], b[1] - a[1], 0], w = [d[0] - c[0], d[1] - c[1], zs[min(J, j + 1)] - zs[max(0, j - 1)]], N = [u[1] * w[2], -u[0] * w[2], u[0] * w[1] - u[1] * w[0]], h = plek(k, m, j)[2], g = N[0] * cos(h) + N[1] * sin(h); return ss[j] < .05 || !g ? wijs([cos(h), sin(h), -hel(j)]) : wijs(N.map(e => g < 0 ? -e : e)); }));
      const zin = snede === null ? 0 : A[0][0] * (A[1][1] * A[2][2] - A[1][2] * A[2][1]) - A[0][1] * (A[1][0] * A[2][2] - A[1][2] * A[2][0]) + A[0][2] * (A[1][0] * A[2][1] - A[1][1] * A[2][0]); let wand = false; // bij een snede volgt de draairichting uit de volgorde langs de omtrek
      const drie = (...q) => { const x = [0, 1, 2].map(k => q[1][0][k] - q[0][0][k]), y = [0, 1, 2].map(k => q[2][0][k] - q[0][0][k]), N = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]; if (hypot(...N) < (wand ? 1e-15 : 1e-12)) return; if (wand ? zin > 0 : N.reduce((s, e, k) => s + e * (q[0][1][k] + q[1][1][k] + q[2][1][k]), 0) < 0) q = [q[0], q[2], q[1]]; for (const [p, h, s] of q) { this.pos.push(...p); this.nor.push(...h); this.tex.push(...s); this.mat.push(mat); } };
      const L = kol.length, lijn = (a, b) => this.lines.push(...a, ...b);
      for (let i = 0; i < (half ? L - 1 : L); i++) { const e = (i + 1) % L, vlak = kol[i][1] === M, N = vlak ? bol : hol, g = (c, j) => [P[c][j][0], N[c][j], P[c][j][1]];
        for (let j = 0; j < J; j++) { const s = snede !== null && [[i, j], [e, j], [i, j + 1], [e, j + 1]].every(([c, h]) => ring[h][c][3]) ? wijs([1, 0, 0]) : null, f = (c, h) => s ? [P[c][h][0], s, P[c][h][1]] : g(c, h); wand = snede !== null; drie(f(i, j), f(e, j), f(e, j + 1)); drie(f(i, j), f(e, j + 1), f(i, j + 1)); wand = false; }
        for (const [j, z] of [[0, -1], [J, 1]]) { const h = wijs([0, 0, z]); if (snede === null) drie([this.tf([cx, cy, zs[j]]), h, [0, 0]], [P[i][j][0], h, P[i][j][1]], [P[e][j][0], h, P[e][j][1]]); lijn(P[i][j][0], P[e][j][0]); } }
      kol.forEach(([, m], i) => { if (m === 0 || m === M || half && (!i || i === L - 1)) for (let j = 0; j < J; j++) if (ss[j] || ss[j + 1] || half && (!i || i === L - 1)) lijn(P[i][j][0], P[i][j + 1][0]); });
      if (snede !== null) for (const [j, z] of [[0, -1], [J, 1]]) { const h = wijs([0, 0, z]), q = ring[j].filter((p, i, l) => { const e = l[(i + 1) % l.length]; return hypot(p[0] - e[0], p[1] - e[1]) > 1e-6; }).map(p => [p[0], p[1]]).reverse(); for (const f of driehoeken(q)) drie(...f.map(e => [this.tf([cx + q[e][0], cy + q[e][1], zs[j]]), h, q[e]])); }
      if (half) { const r = c => zs.map((z, j) => [plek(...kol[c], j)[1], z]), q = [...r(L - 1), ...r(0).reverse()], h = wijs([half === 2 ? -1 : 1, 0, 0]); for (const f of driehoeken(q)) drie(...f.map(e => [this.tf([cx, cy + q[e][0], q[e][1]]), h, q[e]])); }
      this.lichamen++;
    }
    // Een ronde steel of krul op het gevelvlak: pad (x, z), diepte y, [dikte aan het begin, aan het eind, hoogte t.o.v. de halve dikte].
    buis(p, y, [r0, r1, f = 1], mat, dikte) {
      this.deel(); const n = p.length, m = r0 > .004 || r1 > .004 ? 6 : 4, O = this.tf([0, 0, 0]), A = [[1, 0, 0], [0, 1, 0], [0, 0, 1]].map(q => this.tf(q).map((v, k) => v - O[k]));
      const L = [0]; for (let i = 1; i < n; i++) L.push(L[i - 1] + hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
      const T = p.map((_, i) => { const a = p[max(0, i - 1)], b = p[min(n - 1, i + 1)], l = hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; }), r = i => dikte ? dikte[i] : lerp(r0, r1, L[i] / (L[n - 1] || 1)), q = p.map((c, i) => [c, T[i], r(i)]), eind = (i, k) => [[1, 0], [.65, .76]].map(([d, h]) => [[p[i][0] + k * T[i][0] * r(i) * d, p[i][1] + k * T[i][1] * r(i) * d], T[i], r(i) * h]);
      const w = [...eind(0, -1), ...q, ...eind(n - 1, 1).reverse()], R = w.map(([c, t, d]) => Array.from({ length: m + 1 }, (_, j) => { const a = PI * j / m, u = cos(a), v = sin(a), N = [-t[1] * u, -v / f, t[0] * u], l = [0, 1, 2].map(k => A[0][k] * N[0] + A[1][k] * N[1] + A[2][k] * N[2]), h = hypot(...l) || 1; return [this.tf([c[0] - t[1] * u * d, y - f * v * d, c[1] + t[0] * u * d]), l.map(e => e / h), [c[0], c[1]]]; }));
      const D = A[0][0] * (A[1][1] * A[2][2] - A[1][2] * A[2][1]) - A[0][1] * (A[1][0] * A[2][2] - A[1][2] * A[2][0]) + A[0][2] * (A[1][0] * A[2][1] - A[1][1] * A[2][0]), drie = (a, b, c) => { for (const [e, h, t] of D < 0 ? [a, c, b] : [a, b, c]) { this.pos.push(...e); this.nor.push(...h); this.tex.push(...t); this.mat.push(mat); } };
      for (let i = 1; i < w.length; i++) { for (let j = 0; j < m; j++) { drie(R[i - 1][j], R[i][j + 1], R[i][j]); drie(R[i - 1][j], R[i - 1][j + 1], R[i][j + 1]); } for (const j of [0, m]) this.lines.push(...R[i - 1][j][0], ...R[i][j][0]); }
      const N = rug(A), g = (i, j) => [R[i][j][0], N, R[i][j][2]]; for (let i = 1; i < w.length; i++) { drie(g(i - 1, 0), g(i, 0), g(i, m)); drie(g(i - 1, 0), g(i, m), g(i - 1, m)); }
      this.lichamen++;
    }
    // Beeldhouwwerk als hoogteveld: linksboven (x, z), maat van een vakje, aantal vakjes breed, hoogten als letters (A is het vlak).
    veld(x, z, [cel, nx, y, hoog, effen = 0, vloeiend = 0], tekst, mat, drager) {
      this.deel(); const ny = tekst.length / nx, W = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_', H = Array.from(tekst, (c, k) => k < nx || k >= nx * (ny - 1) || !(k % nx) || k % nx === nx - 1 ? 0 : W.indexOf(c) / 63); for (; effen > 0; effen--) { const o = H.slice(); o.forEach((v, k) => { if (!v) return; let t = 0, g = 0; for (const a of [-1, 0, 1]) for (const b of [-1, 0, 1]) { const w = o[k + a * nx + b], q = (2 - abs(a)) * (2 - abs(b)); if (w) { t += w * q; g += q; } } H[k] = t / g; }); }
      const h = (i, j) => H[max(0, min(ny - 1, j)) * nx + max(0, min(nx - 1, i))], O = this.tf([0, 0, 0]), A = [[1, 0, 0], [0, 1, 0], [0, 0, 1]].map(q => this.tf(q).map((v, k) => v - O[k]));
      const U = j => { if (!drager) return 0; const a = max(0, min(ny - 1, j)), b = Math.floor(a), f = a - b; return (f ? lerp(drager[b], drager[b + 1], f) : drager[b]) / 1000; }, S = j => (U(j + 1) - U(j - 1)) / 2 / cel, P = (i, j, d) => { const s = S(j), l = hypot(1, s); return [x + i * cel, y - U(j) - d / l, z - j * cel + d * s / l]; };
      const plek = {}; // de randpunten van een vloeiende omtrek schuiven naar het midden van hun buren
      if (vloeiend) for (const vol of [0, 1]) {
        const buur = (k, f) => [-1, 0, 1].flatMap(a => [-1, 0, 1].map(b => (a || b) && (k % nx) + b >= 0 && (k % nx) + b < nx && f(k + a * nx + b) ? k + a * nx + b : -1)).filter(e => e >= 0), rij = []; H.forEach((v, k) => { if (!!v === !!vol && buur(k, e => e < H.length && e >= 0 && !!H[e] !== !!vol).length) { rij.push(k); plek[k] = [k % nx, k / nx | 0]; } });
        const wie = new Set(rij), L = rij.map(k => buur(k, e => wie.has(e))); for (let n = 0; n < vloeiend; n++) { const q = rij.map((k, m) => L[m].length < 2 ? plek[k] : [0, 1].map(e => plek[k][e] / 2 + L[m].reduce((t, w) => t + plek[w][e], 0) / L[m].length / 2)); rij.forEach((k, m) => { plek[k] = q[m]; }); }
      }
      const Q = (i, j, d) => { const e = plek[j * nx + i]; return P(e ? e[0] : i, e ? e[1] : j, d); };
      const V = Array.from(H, (v, k) => { const i = k % nx, j = k / nx | 0, hol = drager && [[1, 0], [0, 1]].map(([a, b]) => { const p = P(i - a, j - b, hoog * h(i - a, j - b)), q = P(i + a, j + b, hoog * h(i + a, j + b)); return q.map((c, e) => c - p[e]); }), N = hol ? [hol[1][1] * hol[0][2] - hol[1][2] * hol[0][1], hol[1][2] * hol[0][0] - hol[1][0] * hol[0][2], hol[1][0] * hol[0][1] - hol[1][1] * hol[0][0]] : [(h(i + 1, j) - h(i - 1, j)) * -hoog / 2 / cel, -1, (h(i, j + 1) - h(i, j - 1)) * hoog / 2 / cel], l = [0, 1, 2].map(e => A[0][e] * N[0] + A[1][e] * N[1] + A[2][e] * N[2]), g = hypot(...l); return [this.tf(Q(i, j, v ? hoog * v : -.0004)), l.map(e => e / g), [i * cel, j * cel]]; });
      const D = A[0][0] * (A[1][1] * A[2][2] - A[1][2] * A[2][1]) - A[0][1] * (A[1][0] * A[2][2] - A[1][2] * A[2][0]) + A[0][2] * (A[1][0] * A[2][1] - A[1][1] * A[2][0]), drie = (a, b, c) => { for (const [e, n, t] of D < 0 ? [a, c, b] : [a, b, c]) { this.pos.push(...e); this.nor.push(...n); this.tex.push(...t); this.mat.push(mat); } };
      const N = rug(A), g = (i, j) => [this.tf(Q(i, j, -.0004)), N, [i * cel, j * cel]], los = (i, j) => plek[j * nx + i] || i > 0 && plek[j * nx + i - 1] || i < nx - 1 && plek[j * nx + i + 1];
      for (let j = 0; j < ny - 1; j++) {
        let van = -1; const sluit = i => { if (van >= 0 && vloeiend) { const [a, b] = [j, j + 1].map(r => { const l = []; for (let e = van; e <= i; e++) if (e === van || e === i || los(e, r)) l.push(e); return l; }); let m = 0, n = 0; while (m < a.length - 1 || n < b.length - 1) { if (n >= b.length - 1 || m < a.length - 1 && a[m + 1] <= b[n + 1]) { drie(g(a[m], j), g(a[m + 1], j), g(b[n], j + 1)); m++; } else { drie(g(a[m], j), g(b[n + 1], j + 1), g(b[n], j + 1)); n++; } } } else if (van >= 0) { drie(g(van, j), g(i, j + 1), g(van, j + 1)); drie(g(van, j), g(i, j), g(i, j + 1)); } van = -1; };
        for (let i = 0; i < nx - 1; i++) { const a = j * nx + i, b = a + 1, c = a + nx, d = c + 1; if (!(H[a] || H[b] || H[c] || H[d])) { sluit(i); continue; } if (van < 0) van = i; drie(V[a], V[c], V[d]); drie(V[a], V[d], V[b]); }
        sluit(nx - 1);
      }
      this.lichamen++;
    }
    // Een bol stuk op het gevelvlak: halve breedte rx, hoogte naar boven en naar beneden, diepte van de rand, hoogte en draaiing.
    bult(cx, cz, [rx, op, neer, y0, hoog, draai = 0, punt = 0], hel, mat) {
      this.deel(); const n = max(8, min(20, 4 * Math.round(sqrt(max(rx, op) * 1000) * .9))), m = rx > .006 ? 4 : 3, ca = cos(draai * PI / 180), sa = sin(draai * PI / 180), O = this.tf([0, 0, 0]), A = [[1, 0, 0], [0, 1, 0], [0, 0, 1]].map(p => this.tf(p).map((v, k) => v - O[k]));
      const P = (i, j) => { const a = 2 * PI * i / n, b = PI / 2 * j / m, s = sin(a) * cos(b), rz = s > 0 ? op : neer, c = cos(a) * cos(b) * (punt && (punt > 0 || s > 0) ? abs(cos(a)) ** abs(punt) : 1), x = rx * c, z = rz * s, u = x * ca - z * sa, w = x * sa + z * ca, N = [c / rx * ca - s / rz * sa, -sin(b) / hoog, c / rx * sa + s / rz * ca]; N[2] -= hel * N[1]; const q = [0, 1, 2].map(k => A[0][k] * N[0] + A[1][k] * N[1] + A[2][k] * N[2]), l = hypot(...q) || 1; return [this.tf([cx + u, y0 + hel * w - hoog * sin(b), cz + w]), q.map(v => v / l), [u, w]]; };
      const R = Array.from({ length: n + 1 }, (_, i) => Array.from({ length: m + 1 }, (_, j) => P(i, j))), D = A[0][0] * (A[1][1] * A[2][2] - A[1][2] * A[2][1]) - A[0][1] * (A[1][0] * A[2][2] - A[1][2] * A[2][0]) + A[0][2] * (A[1][0] * A[2][1] - A[1][1] * A[2][0]);
      const drie = l => { for (const [p, q, t] of D < 0 ? [l[0], l[2], l[1]] : l) { this.pos.push(...p); this.nor.push(...q); this.tex.push(...t); this.mat.push(mat); } };
      for (let i = 0; i < n; i++) { for (let j = 0; j < m; j++) { drie([R[i][j], R[i + 1][j], R[i + 1][j + 1]]); if (j < m - 1) drie([R[i][j], R[i + 1][j + 1], R[i][j + 1]]); } this.lines.push(...R[i][0][0], ...R[i + 1][0][0]); }
      const N = rug(A, hel), M = [this.tf([cx, y0, cz]), N, [0, 0]], g = i => [R[i][0][0], N, R[i][0][2]]; for (let i = 0; i < n; i++) drie([M, g(i + 1), g(i)]);
      this.lichamen++;
    }
  }
  // De richting van de platte rug van een bol stuk, een steel of een hoogteveld: van de kijker af.
  const rug = (A, hel = 0) => { const n = [0, 1, 2].map(k => A[1][k] - hel * A[2][k]), l = hypot(...n) || 1; return n.map(v => v / l); };
  // Ringen voor `veeg`: langs een pad met verstek in de hoeken, of rond een as met zo nodig groeven (cannelures).
  function langs(p, soort) {
    const dicht = soort === 1, n = p.length, r = p.map((a, i) => { const b = p[(i + 1) % n], x = b[0] - a[0], y = b[1] - a[1], l = hypot(x, y) || 1; return [-y / l, x / l]; });
    return p.map((c, i) => { if (soort > 1 && (!i || i === n - 1) && soort !== (i ? 6 : 7)) { const q = i ? r[n - 2] : r[0]; return [c, soort === 2 || soort > 5 || soort === (i ? 4 : 5) ? [0, 1 / q[1]] : [1 / q[0], 0], true]; } const v = i || dicht ? r[(i + n - 1) % n] : r[0], w = i < n - 1 || dicht ? r[i] : r[n - 2], k = 1 + v[0] * w[0] + v[1] * w[1]; return [c, [(v[0] + w[0]) / k, (v[1] + w[1]) / k], k < 1.9]; });
  }
  // Met half = -1 blijft alleen de linkerhelft staan en met 2 alleen de rechterhelft: doorgesneden op de as.
  function omtrek(cx, cy, prof, groef = 0, diep = 0, half = 0) {
    const R = max(...prof.map(q => q[0])), n = groef ? groef * 5 : max(12, min(48, 4 * Math.round(sqrt(R * 1000) * 2.2)));
    return Array.from({ length: half ? n / 2 + 1 : n }, (_, e) => { const i = half ? e + (half < 0 ? n : -n) / 4 : e, diepte = j => groef ? 1 - diep * sin(PI * ((j % 5 + 5) % 5) / 5) ** .7 : 1, a = -2 * PI * i / n, b = -2 * PI * (i + 1) / n, g = diepte(i), k = diepte(i + 1), h = -2 * PI * (i + .5) / n, x = cos(b) * k - cos(a) * g, y = sin(b) * k - sin(a) * g, l = hypot(x, y); return [[cx, cy], [cos(a) * g, sin(a) * g], !!groef && i % 5 === 0, groef ? [-y / l, x / l] : [cos(h), sin(h)]]; });
  }
  const paren = q => { const u = []; for (let i = 0; i < q.length; i += 2) u.push([q[i] / 1000, q[i + 1] / 1000]); return u; };
  // Verdeel een veelhoek (linksom, zonder gaten) in driehoeken.
  function driehoeken(p) {
    const ix = p.map((_, i) => i), uit = [], kr = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); let rond = 0;
    // Ruimer oordeel over een oor: punten mogen de rand raken (tot op `e`, voor afrondingen), als er maar geen punt binnen ligt en geen lijn de nieuwe zijde kruist.
    const ruim = (ix, i, e) => {
      const n = ix.length, a = p[ix[(i + n - 1) % n]], b = p[ix[i]], c = p[ix[(i + 1) % n]]; if (kr(a, b, c) <= 1e-14) return false;
      return !ix.some((h, j) => { const q = p[h], r = p[ix[(j + 1) % n]], u = kr(a, c, q), v = kr(a, c, r); return kr(a, b, q) > e && kr(b, c, q) > e && kr(c, a, q) > e || (u > e && v < -e || u < -e && v > e) && kr(q, r, a) * kr(q, r, c) < 0; });
    };
    // Haarlijnen eerst: dubbele punten en punten waar de lijn over zichzelf terugloopt (tot 0,05 mm naast elkaar).
    for (let i = 0; i < ix.length && ix.length > 3;) {
      const n = ix.length, [h, j, l] = [ix[(i + n - 1) % n], ix[i], ix[(i + 1) % n]], [a, b, c] = [p[h], p[j], p[l]], u = hypot(b[0] - a[0], b[1] - a[1]), v = hypot(c[0] - b[0], c[1] - b[1]), k = kr(a, b, c);
      if (min(u, v) < 1e-7 || (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]) < 0 && abs(k) < 5e-5 * max(u, v)) { if (abs(k) > 1e-14) uit.push([h, j, l]); ix.splice(i, 1); i = max(0, i - 2); } else i++;
    }
    while (ix.length > 3) {
      // Geen oor meer te vinden (punten op één lijn of een lijn die zichzelf raakt): neem het platste punt.
      if (rond >= ix.length) { const n = ix.length, k = ix.map((b, i) => kr(p[ix[(i + n - 1) % n]], p[b], p[ix[(i + 1) % n]])); let i = k.reduce((u, v, j) => abs(v) < abs(k[u]) ? j : u, 0); if (abs(k[i]) > 1e-14) { for (const e of [1e-13, 1e-9, 1e-8, 1e-7]) { const r = k.findIndex((_, j) => ruim(ix, j, e)); if (r >= 0) { i = r; break; } } } if (abs(k[i]) > 1e-14) uit.push([ix[(i + n - 1) % n], ix[i], ix[(i + 1) % n]]); ix.splice(i, 1); rond = 0; continue; }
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
  const elementen = {};
  Model.prototype.element = function (soort, x, y, maten, mat) { const [k, o] = soort.split(':'), van = this.mat.length; elementen[k](this, o, x, y, maten); for (let i = van; i < this.mat.length; i++) if (this.mat[i] === RIB) this.mat[i] = mat; };
  const api = { elementen, boek, stenen, bouw, lijst: id => Object.keys(boeken[id] || {}), naam: (id, n) => boeken[id]?.[n]?.[0], heeft: (id, n) => !!boeken[id]?.[n], Model,
    h: { lerp, ellips, boog, opHoogte, recht, veelhoek, kwart, spiegel, schaal, STEEN, RIB, MUUR, BETON, VUL, HOUT, GLAS, BAK, MORTEL, STAAL, LOOD, PAN, LEI, GROND, WIT, KOPS, BLOK, GEEL, ZWART, GLASROOD, GLASGROEN, GLASBLAUW, GLASGEEL, KOPER, BRONS, MARMER, ZWARTMARMER, ROODMARMER, GROENMARMER, GEELMARMER, GRIJSMARMER, NOTEN, AHORN, TEGELWIT, TEGELZWART, TEGELROOD, TEGELGEEL, TEGELBRUIN, TEGELBLAUW, TEGELGROEN } };
  if (typeof module === 'object') module.exports = api; else root.boek3d = api;
})(typeof window === 'undefined' ? globalThis : window);
