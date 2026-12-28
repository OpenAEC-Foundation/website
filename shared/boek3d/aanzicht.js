// Maakt van een 3D-model een werktekening: vooraanzicht, zijaanzicht, bovenaanzicht, doorsnede en isometrie.
// Alleen wat vanuit de kijkrichting te zien is wordt getekend. Elk aanzicht is een blok, met daarin een blok per
// onderdeel (met de naam van het materiaal of het staalprofiel). Uitvoer: SVG en IFCCAD (shared/boek-ifccad.js).
(function (g) {
  'use strict';
  const { PI, min, max, abs, hypot, round, floor, ceil, atan2, sin, cos } = Math, punt = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const NAAM = {
    nl: ['Metselwerk', 'Natuursteen', 'Muur', 'Beton', 'Vulling', 'Hout', 'Glas', 'Baksteen', 'Mortel', 'Staal', 'Lood of zink', 'Dakpan', 'Lei', 'Grond', 'Porselein', 'Hout', 'Natuursteen', 'Gele baksteen', 'Donkere baksteen', 'Rood glas', 'Groen glas', 'Blauw glas', 'Geel glas', 'Geel koper', 'Brons', 'Wit marmer', 'Zwart marmer', 'Rood marmer', 'Groen marmer', 'Geel marmer', 'Grijs marmer', 'Notenhout', 'Ahornhout', 'Witte tegel', 'Zwarte tegel', 'Rode tegel', 'Gele tegel', 'Bruine tegel', 'Blauwe tegel', 'Groene tegel'],
    en: ['Brickwork', 'Natural stone', 'Wall', 'Concrete', 'Fill', 'Timber', 'Glass', 'Brick', 'Mortar', 'Steel', 'Lead or zinc', 'Roof tile', 'Slate', 'Ground', 'Porcelain', 'Timber', 'Natural stone', 'Yellow brick', 'Dark brick', 'Red glass', 'Green glass', 'Blue glass', 'Yellow glass', 'Brass', 'Bronze', 'White marble', 'Black marble', 'Red marble', 'Green marble', 'Yellow marble', 'Grey marble', 'Walnut', 'Maple', 'White tile', 'Black tile', 'Red tile', 'Yellow tile', 'Brown tile', 'Blue tile', 'Green tile'],
  };
  const WOORD = { nl: { voor: 'Vooraanzicht', links: 'Linkerzijaanzicht', rechts: 'Rechterzijaanzicht', boven: 'Bovenaanzicht', snede: 'Doorsnede', iso: 'Isometrie', staal: 'Staalprofielen', deel: 'doorsnede', arc: 'arcering', titel: 'Titels', maat: 'Nagebouwd naar de tekening in het boek; maten bij benadering.' }, en: { voor: 'Front view', links: 'Left view', rechts: 'Right view', boven: 'Top view', snede: 'Section', iso: 'Isometric view', staal: 'Steel sections', deel: 'section', arc: 'hatch', titel: 'Titles', maat: 'Rebuilt from the drawing in the book; dimensions are approximate.' } };
  // Op een Duitse pagina komen de woorden uit duits.js (Engels → Duits).
  const du = s => g.boekDuits?.[s] || s, stoffen = en => en ? NAAM.en.map(du) : NAAM.nl, woorden = en => en ? Object.fromEntries(Object.entries(WOORD.en).map(([k, s]) => [k, du(s)])) : WOORD.nl;
  // Arcering per materiaal: hoeken in graden en afstand als deel van de tekening; null is een dicht vlak.
  const ARCEER = [[[45], 1], [[45, 135], 1.6], [[45], 1.4], [[45, 135], 1], [[135], 1.6], [[45], 1.8], null, [[45], 1], [[135], .7], null, null, [[45], .7], [[135], .6], [[45, 90], 1.8], [[45], .8], [[45], 1.8], [[45, 135], 1.6], [[45], 1], [[45], .6], null, null, null, null, null, null, null, null, null, null, null, null, [[45], 1.8], [[45], 1.8], null, null, null, null, null, null, null], VUL = { 33: '#efe8da', 34: '#36343a', 35: '#c08a78', 36: '#e5cc98', 37: '#8d7263', 38: '#b4c9d6', 39: '#94a998', 6: '#cfe3ea', 19: '#dba9a2', 20: '#b5cfbb', 21: '#aabdd8', 22: '#f0dcae', 23: '#c79a3e', 24: '#7d5a37', 25: '#efece6', 26: '#3a3a3e', 27: '#b98a80', 28: '#8aa294', 29: '#e2cfa2', 30: '#b9bdc1', 9: '#2f3338', 10: '#5c6670' };
  const PX = 1500;

  // Een rond lichaam bestaat uit stukken die tegen elkaar staan. De vlakken daartussen zitten binnenin en vervallen.
  function schoon(m) {
    const P = m.pos, N = P.length / 3, weg = new Uint8Array(N / 3); let i = 0;
    while (i < N) {
      const nr = m.nr[i], zag = new Map(); let j = i; while (j < N && m.nr[j] === nr) j += 3;
      if (j - i > 60) for (let t = i; t < j; t += 3) {
        const s = [0, 1, 2].map(k => [0, 1, 2].map(q => round(P[3 * (t + k) + q] * 1e4 + .013)).join()).sort().join(';'), o = zag.get(s); if (o !== undefined) { weg[o] = weg[t / 3] = 1; zag.delete(s); } else zag.set(s, t / 3);
      }
      i = j;
    }
    const pos = [], nr = [], mat = []; for (let t = 0; t < N / 3; t++) if (!weg[t]) for (let k = 3 * t; k < 3 * t + 3; k++) { pos.push(P[3 * k], P[3 * k + 1], P[3 * k + 2]); nr.push(m.nr[k]); mat.push(m.mat[k]); }
    return { ...m, pos, nr, mat };
  }
  // ---- Een aanzicht: zichtbare lijnen per onderdeel, en bij een doorsnede de snijvlakken ----
  function kijk(m, voor, rechts, op, vlak = null) {
    const P = m.pos, N = P.length / 3, X = new Float32Array(N), Y = new Float32Array(N), D = new Float32Array(N); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (let i = 0; i < N; i++) {
      const a = P[3 * i], b = P[3 * i + 1], c = P[3 * i + 2]; X[i] = a * rechts[0] + b * rechts[1] + c * rechts[2]; Y[i] = a * op[0] + b * op[1] + c * op[2]; D[i] = a * voor[0] + b * voor[1] + c * voor[2];
      if (X[i] < x0) x0 = X[i]; if (X[i] > x1) x1 = X[i]; if (Y[i] < y0) y0 = Y[i]; if (Y[i] > y1) y1 = Y[i];
    }
    const maat = max(x1 - x0, y1 - y0, 1e-6), S = PX / maat, W = ceil((x1 - x0) * S) + 5, H = ceil((y1 - y0) * S) + 5, Z = new Float32Array(W * H).fill(1e9), px = x => (x - x0) * S + 2, py = y => (y - y0) * S + 2, dk = vlak ?? -1e9, eps = maat * .0012;
    // Diepte van alles wat er staat.
    for (let i = 0; i < N; i += 3) {
      const ax = px(X[i]), ay = py(Y[i]), bx = px(X[i + 1]), by = py(Y[i + 1]), cx = px(X[i + 2]), cy = py(Y[i + 2]), det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); if (abs(det) < 1e-6) continue;
      if (D[i] < dk && D[i + 1] < dk && D[i + 2] < dk) continue;
      const u0 = max(0, ceil(min(ax, bx, cx) - .5)), u1 = min(W - 1, floor(max(ax, bx, cx) + .5)), v0 = max(0, ceil(min(ay, by, cy) - .5)), v1 = min(H - 1, floor(max(ay, by, cy) + .5));
      // Per regel direct van de ene rand naar de andere.
      const pu = (cy - ay) / det, qu = -(by - ay) / det, d0 = D[i], dp = D[i + 1] - d0, dq = D[i + 2] - d0;
      for (let v = v0; v <= v1; v++) {
        const p0 = (-ax * (cy - ay) - (cx - ax) * (v - ay)) / det, q0 = ((bx - ax) * (v - ay) + ax * (by - ay)) / det; let a = u0, b = u1;
        for (let e = 0; e < 3; e++) { const c = e === 0 ? p0 : e === 1 ? q0 : 1 - p0 - q0, k = e === 0 ? pu : e === 1 ? qu : -pu - qu; if (k > 1e-12) a = max(a, ceil((-1e-6 - c) / k)); else if (k < -1e-12) b = min(b, floor((-1e-6 - c) / k)); else if (c < -1e-6) b = -1; }
        for (let u = a, o = v * W + a; u <= b; u++, o++) { const d = d0 + (p0 + pu * u) * dp + (q0 + qu * u) * dq; if (d >= dk && d < Z[o]) Z[o] = d; }
      }
    }
    const uit = new Map(), deel = (nr, mat) => { let o = uit.get(nr); if (!o) uit.set(nr, o = { nr, mat, lijn: [], snede: [] }); return o; }, soort = new Map(); for (let i = 0; i < N; i++) if (!soort.has(m.nr[i])) soort.set(m.nr[i], round(m.mat[i]));
    // Snijvlakken: per onderdeel de doorsnijding van de driehoeken met het vlak.
    if (vlak !== null) {
      const per = new Map(), v = vlak + maat * 1.3e-5;
      for (let i = 0; i < N; i += 3) { const q = []; for (let k = 0; k < 3; k++) { const a = i + k, b = i + (k + 1) % 3; if ((D[a] < v) !== (D[b] < v)) { const t = (v - D[a]) / (D[b] - D[a]); q.push([X[a] + t * (X[b] - X[a]), Y[a] + t * (Y[b] - Y[a])]); } } if (q.length === 2 && hypot(q[0][0] - q[1][0], q[0][1] - q[1][1]) > maat * 1e-6) { if (!per.has(m.nr[i])) per.set(m.nr[i], []); per.get(m.nr[i]).push(q); } }
      for (const [nr, l] of per) {
        const vormen = keten(l, maat * 2e-5).filter(k => k.dicht); if (!vormen.length) continue; deel(nr, soort.get(nr)).snede = vormen.map(k => k.p);
        // Het snijvlak dekt af wat erachter zit.
        const lo = max(0, floor(min(...l.map(q => min(py(q[0][1]), py(q[1][1])))))), hi = min(H - 1, ceil(max(...l.map(q => max(py(q[0][1]), py(q[1][1]))))));
        for (let r = lo; r <= hi; r++) { const xs = []; for (const [a, b] of l) { const ya = py(a[1]), yb = py(b[1]); if ((ya <= r) !== (yb <= r)) xs.push(px(a[0]) + (r - ya) / (yb - ya) * (px(b[0]) - px(a[0]))); } xs.sort((a, b) => a - b); for (let k = 0; k + 1 < xs.length; k += 2) for (let u = max(0, ceil(xs[k])); u <= min(W - 1, xs[k + 1]); u++) Z[r * W + u] = vlak; }
      }
    }
    // Lijnen van het model, plus de omtrek van ronde vormen (rand tussen voor- en achterkant).
    const L = []; for (let i = 0; i < m.lines.length; i += 6) L.push([m.lnr[i / 3], [m.lines[i], m.lines[i + 1], m.lines[i + 2]], [m.lines[i + 3], m.lines[i + 4], m.lines[i + 5]]]);
    omtrek(m, voor, (nr, a, b) => L.push([nr, a, b]));
    const dek = new Int32Array(W * H).fill(-1), hoek = [], diep = (u, v) => { u = min(W - 2, max(1, round(u))); v = min(H - 2, max(1, round(v))); let d = -1e9; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) d = max(d, Z[(v + b) * W + u + a]); return d; };
    for (const [nr, a, b] of L) {
      let da = punt(a, voor), db = punt(b, voor), A = [punt(a, rechts), punt(a, op)], B = [punt(b, rechts), punt(b, op)]; if (da < dk - 1e-9 && db < dk - 1e-9) continue;
      if ((da < dk || db < dk) && abs(db - da) > 1e-7) { const t = (dk - da) / (db - da), q = [A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])]; if (da < dk) { A = q; da = dk; } else { B = q; db = dk; } }
      const u0 = px(A[0]), v0 = py(A[1]), du = px(B[0]) - u0, dv = py(B[1]) - v0, l = hypot(du, dv); if (l < .35) continue; const n = max(2, ceil(l / 1.1)), id = hoek.length, h = (atan2(dv, du) + 2 * PI) % PI; hoek.push(h);
      const zie = [], al = []; for (let i = 0; i <= n; i++) {
        const t = i / n, u = u0 + du * t, v = v0 + dv * t; zie.push(da + (db - da) * t <= diep(u, v) + eps);
        let ja = false; const U = round(u), V = round(v); for (let p = -1; p < 2 && !ja; p++) for (let q = -1; q < 2; q++) { const o = dek[(V + q) * W + U + p]; if (o >= 0 && o !== id) { const e = abs(hoek[o] - h); if (min(e, PI - e) < .06) { ja = true; break; } } } al.push(ja);
      }
      const vlek = (R, w, k) => { for (let i = 0; i <= n;) { let j = i; while (j <= n && R[j] === R[i]) j++; if (R[i] === w && j - i < k && !(i === 0 && j > n)) for (let q = i; q < j; q++) R[q] = !w; i = j; } };
      vlek(zie, false, 3); vlek(zie, true, 3); vlek(al, true, 4); vlek(al, false, 3);
      for (let i = 0; i <= n;) { if (!zie[i] || al[i]) { i++; continue; } let j = i; while (j <= n && zie[j] && !al[j]) j++; const t0 = i / n, t1 = (j - 1) / n; if (t1 > t0) { deel(nr, soort.get(nr) ?? 0).lijn.push([[A[0] + t0 * (B[0] - A[0]), A[1] + t0 * (B[1] - A[1])], [A[0] + t1 * (B[0] - A[0]), A[1] + t1 * (B[1] - A[1])]]); for (let q = i; q < j; q++) dek[round(v0 + dv * q / n) * W + round(u0 + du * q / n)] = id; } i = j; }
    }
    // De echte omvang van wat getekend is.
    const b = [1e9, 1e9, -1e9, -1e9]; for (const o of uit.values()) for (const p of [...o.lijn.flat(), ...o.snede.flat()]) { b[0] = min(b[0], p[0]); b[1] = min(b[1], p[1]); b[2] = max(b[2], p[0]); b[3] = max(b[3], p[1]); }
    for (const o of uit.values()) o.lijn = keten(o.lijn, maat * 4e-4).map(k => ({ ...k, rond: k.dicht && cirkel(k.p) }));
    return { b, delen: [...uit.values()] };
  }
  // Alle ribben uit de vlakken zelf: een knik van meer dan 28 graden, of de rand waar een rond lichaam van voor naar achter gaat.
  function omtrek(m, voor, zet) {
    const P = m.pos, N = P.length / 3; let i = 0;
    while (i < N) {
      const nr = m.nr[i]; let j = i; while (j < N && m.nr[j] === nr) j += 3;
      const nrs = new Map(), rand = new Map(), knoop = k => { const s = round(P[3 * k] * 1e4 + .013) + ',' + round(P[3 * k + 1] * 1e4 + .013) + ',' + round(P[3 * k + 2] * 1e4 + .013); let v = nrs.get(s); if (v === undefined) nrs.set(s, v = nrs.size); return v; };
      for (let t = i; t < j; t += 3) {
        const a = [P[3 * t], P[3 * t + 1], P[3 * t + 2]], x = [P[3 * t + 3] - a[0], P[3 * t + 4] - a[1], P[3 * t + 5] - a[2]], y = [P[3 * t + 6] - a[0], P[3 * t + 7] - a[1], P[3 * t + 8] - a[2]], n = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]], l = hypot(...n), f = { n: n.map(v => v / (l || 1)), v: punt(n, voor) / (l || 1) < -1e-4 }, K = [knoop(t), knoop(t + 1), knoop(t + 2)];
        if (l > 1e-13) for (let e = 0; e < 3; e++) { const p = K[e], q = K[(e + 1) % 3]; if (p === q) continue; const s = min(p, q) * 1e6 + max(p, q), o = rand.get(s); if (o) o.f.push(f); else rand.set(s, { f: [f], a: t + e, b: t + (e + 1) % 3 }); }
      }
      for (const o of rand.values()) if (o.f.length === 2 && (punt(o.f[0].n, o.f[1].n) < .88 || o.f[0].v !== o.f[1].v)) zet(nr, [P[3 * o.a], P[3 * o.a + 1], P[3 * o.a + 2]], [P[3 * o.b], P[3 * o.b + 1], P[3 * o.b + 2]]);
      i = j;
    }
  }
  // Losse stukken aan elkaar tot lijnen en gesloten vormen; punten op een rechte lijn vervallen.
  function keten(L, tol) {
    const knoop = new Map(), sl = p => round(p[0] / tol) + ',' + round(p[1] / tol), vind = p => { const X = round(p[0] / tol), Y = round(p[1] / tol); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const k = knoop.get((X + a) + ',' + (Y + b)); if (k) return k; } const k = { p, s: [] }; knoop.set(sl(p), k); return k; };
    const S = []; for (const [a, b] of L) { const s = { k: [vind(a), vind(b)] }; if (s.k[0] === s.k[1]) continue; s.k[0].s.push(s); s.k[1].s.push(s); S.push(s); }
    const weg = new Set(), uit = [], loop = (s, k) => { const r = []; while (k.s.length === 2) { const n = k.s.find(q => !weg.has(q)); if (!n) break; weg.add(n); k = n.k[0] === k ? n.k[1] : n.k[0]; r.push(k); } return r; };
    for (const s of S) {
      if (weg.has(s)) continue; weg.add(s); let r = [s.k[0], s.k[1], ...loop(s, s.k[1])]; const dicht = r.length > 3 && r[0] === r[r.length - 1]; if (dicht) r.pop(); else r = [...loop(s, s.k[0]).reverse(), ...r];
      let p = r.map(k => k.p); const recht = (a, b, c) => { const x = c[0] - a[0], y = c[1] - a[1], l = hypot(x, y); return l > 0 && abs((b[0] - a[0]) * y - (b[1] - a[1]) * x) / l < tol * .35; };
      const q = []; p.forEach((b, i) => { const a = q[q.length - 1] || dicht && p[p.length - 1], c = p[i + 1] || dicht && p[0]; if (!a || !c || !recht(a, b, c)) q.push(b); }); p = q; if (p.length > 1) uit.push({ p, dicht: dicht && p.length > 2 });
    }
    return uit;
  }
  function cirkel(p) { if (p.length < 12) return null; const c = [0, 1].map(k => p.reduce((s, q) => s + q[k], 0) / p.length), r = p.map(q => hypot(q[0] - c[0], q[1] - c[1])), R = r.reduce((a, b) => a + b, 0) / r.length; return r.every(v => abs(v - R) < R * .012) ? { c, r: R } : null; }

  // ---- Het blad: aanzichten op hun plaats, zoals op een werktekening ----
  function blad(m, en = false) {
    m = schoon(m);
    const t = woorden(en), [az, el] = m.zicht, a = az * PI / 180, e = max(12, min(60, abs(el))) * PI / 180, iso = [sin(a) * cos(e), cos(a) * cos(e), -sin(e)];
    // De kant waar het model naar toe gekeerd is, is de voorkant.
    const kw = round(az / 90), H = k => { const h = k * PI / 2, v = [round(sin(h)), round(cos(h)), 0]; return [v, [v[1], -v[0], 0], [0, 0, 1]]; }, rest = az - kw * 90, kant = rest >= 0 ? 1 : -1;
    // Snijvlak door het midden (of waar het boek snijdt), dwars op de aangegeven as.
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < m.pos.length; i++) { lo[i % 3] = min(lo[i % 3], m.pos[i]); hi[i % 3] = max(hi[i % 3], m.pos[i]); }
    const as = 'xyz'.indexOf(m.snij), F = H(kw), sv = as === 2 ? [[0, 0, -1], F[1], F[0]] : [kw, kw + kant, kw + 2, kw - kant].map(H).find(q => q[0][as]), k = sv[0][as], vanaf = k > 0 ? lo[as] : hi[as];
    let snij = vanaf + k * (hi[as] - lo[as]) * (m.diep || .5); if (as === 2 && m.stap) snij = lo[2] + (round((snij - lo[2]) / m.stap[0]) + .5) * m.stap[0];
    const rI = [cos(a), -sin(a), 0], oI = [sin(a) * sin(e), cos(a) * sin(e), cos(e)];
    const A = { voor: kijk(m, ...F), zij: kijk(m, ...H(kw + kant)), boven: kijk(m, [0, 0, -1], F[1], F[0]), snede: kijk(m, sv[0], sv[1], sv[2], k * snij), iso: kijk(m, iso, rI, oI) };
    const Bm = b => [b[2] - b[0], b[3] - b[1]], M = max(...Object.values(A).map(q => max(...Bm(q.b)))), gat = M * .13, V = [], zet = (naam, q, x, y) => V.push({ naam, dx: x - q.b[0], dy: y - q.b[1], b: [x, y, x + Bm(q.b)[0], y + Bm(q.b)[1]], delen: q.delen });
    // Zoals gebruikelijk: het aanzicht van links staat rechts van het vooraanzicht, het bovenaanzicht eronder.
    const [vw, vh] = Bm(A.voor.b), [zw, zh] = Bm(A.zij.b), [bw, bh] = Bm(A.boven.b), [sw, sh] = Bm(A.snede.b), [iw, ih] = Bm(A.iso.b), links = kant > 0, zx = links ? vw + gat : -gat - zw, x1 = max(vw, links ? zx + zw : 0);
    zet(t.voor, A.voor, 0, 0); zet(links ? t.links : t.rechts, A.zij, zx, A.zij.b[1] - A.voor.b[1]); zet(t.boven, A.boven, 0, -gat - bh); zet(t.snede, A.snede, links ? zx : zx + zw - sw, -gat - max(sh, 0));
    const rx = max(x1, V[3].b[2], bw) + gat; zet(t.iso, A.iso, rx, -(gat + max(bh, sh)) / 2 + (vh - gat) / 2 - ih / 2 + gat / 2);
    const kader = V.reduce((s, v) => [min(s[0], v.b[0]), min(s[1], v.b[1]), max(s[2], v.b[2]), max(s[3], v.b[3])], [1e9, 1e9, -1e9, -1e9]);
    return { titel: m.naam, V, kader, M, en, t, heet: m.heet || [], mm: m.mm || 1000, veel: m.midden.length > 260 };
  }
  // Losse onderdelen krijgen een naam: het staalprofiel, of het materiaal met een volgnummer.
  function namen(b) {
    const N = stoffen(b.en), tel = {}, uit = new Map(), prof = {};
    for (const v of b.V) for (const d of v.delen) if (!uit.has(d.nr)) { const p = b.heet[d.nr]; let n = b.heet[d.nr] || N[d.mat]; if (p) prof[p] = (prof[p] || 0) + 1; if (!b.veel) n += ' ' + (tel[n] = (tel[n] || 0) + 1); uit.set(d.nr, n); }
    return { uit, prof };
  }
  const regels = b => [profielregel(b), b.t.maat].filter(Boolean), profielregel = b => { const { prof } = namen(b), l = Object.entries(prof).map(([n, k]) => (k > 1 ? k + ' × ' : '') + n); return l.length ? b.t.staal + ': ' + l.join(', ') : ''; };

  // De tekening is in millimeters.
  function svg(b) {
    const schaal = b.mm;
    const f = v => +(v * schaal).toFixed(schaal > 100 ? 1 : 2), K = b.kader, r = b.M * .06, W = f(K[2] - K[0] + 2 * r), Hh = f(K[3] - K[1] + 4 * r), X = x => f(x - K[0] + r), Y = y => f(K[3] - y + r), h = f(b.M * .034), defs = [], pat = new Map();
    const N = stoffen(b.en), pad = (p, dx, dy, dicht) => 'M' + p.map(q => X(q[0] + dx) + ' ' + Y(q[1] + dy)).join('L') + (dicht ? 'Z' : '');
    ARCEER.forEach((q, i) => { if (!q) return; const s = f(b.M * .011 * q[1]); pat.set(i, `a${i}`); defs.push(`<pattern id="a${i}" width="${s}" height="${s}" patternUnits="userSpaceOnUse" patternTransform="rotate(${-q[0][0]})"><path d="M0 0H${s}${q[0][1] ? `M0 0V${s}` : ''}" style="stroke:#6b6455;stroke-width:.8"/></pattern>`); });
    const { uit } = namen(b), esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
    const lijf = b.V.map(v => `<g id="${esc(v.naam)}">` + v.delen.filter(d => d.lijn.length || d.snede.length).map(d => `<g data-deel="${esc(uit.get(d.nr) || N[d.mat])}">` + (d.snede.length ? `<path class="s" fill-rule="evenodd" style="fill:${VUL[d.mat] || `url(#${pat.get(d.mat)})`}" d="${d.snede.map(p => pad(p, v.dx, v.dy, true)).join('')}"/>` : '') + (d.lijn.some(l => !l.rond) ? `<path d="${d.lijn.filter(l => !l.rond).map(l => pad(l.p, v.dx, v.dy, l.dicht)).join('')}"/>` : '') + d.lijn.filter(l => l.rond).map(l => `<circle cx="${X(l.rond.c[0] + v.dx)}" cy="${Y(l.rond.c[1] + v.dy)}" r="${f(l.rond.r)}"/>`).join('') + '</g>').join('') + `<text x="${X((v.b[0] + v.b[2]) / 2)}" y="${Y(v.b[1]) + h * 1.6}">${esc(v.naam)}</text></g>`).join('\n');
    const R = regels(b);
    return `<svg class="b2d" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${Hh}"><title>${esc(b.titel)}</title><defs>${defs.join('')}</defs><style>.b2d path,.b2d circle{fill:none;stroke:#1c1a17;stroke-width:1;stroke-linejoin:round;stroke-linecap:round;vector-effect:non-scaling-stroke}.b2d .s{stroke-width:2}.b2d text{font:${h}px Inter,Arial,sans-serif;fill:#1c1a17;text-anchor:middle}</style>\n${lijf}\n${R.map((p, i) => `<text style="text-anchor:end" x="${W - f(r)}" y="${+(Hh - h * (.7 + 1.5 * (R.length - 1 - i))).toFixed(1)}">${esc(p)}</text>`).join('')}</svg>`;
  }
  function ifccad(b, id) {
    const T = new g.boekIfccad.Tekening(id, b.titel, 'mm'), s = b.mm, N = stoffen(b.en), { uit } = namen(b), h = b.M * .034 * s, Q = v => p => [(p[0] + v.dx) * s, (p[1] + v.dy) * s];
    for (const v of b.V) T.blok(v.naam, () => {
      const groep = new Map(); for (const d of v.delen) { if (!d.lijn.length && !d.snede.length) continue; const n = uit.get(d.nr) || N[d.mat]; if (!groep.has(n)) groep.set(n, []); groep.get(n).push(d); }
      for (const [n, l] of groep) T.blok(`${v.naam} - ${n}`, () => { for (const d of l) {
        const mat = N[d.mat], q = Q(v);
        if (d.snede.length) { const r = d.snede.map(p => p.map(q)), A = ARCEER[d.mat]; T.vlak(T.laag(`${mat} ${b.t.arc}`, .13, [], [120, 114, 100]), r, A ? A[0] : null, A ? b.M * .011 * A[1] * s : 1); const la = T.laag(`${mat} ${b.t.deel}`, .5); for (const p of r) T.lijn(la, p, true); }
        if (d.lijn.length) { const la = T.laag(mat, .25); for (const k of d.lijn) k.rond ? T.cirkel(la, q(k.rond.c), k.rond.r * s) : T.lijn(la, k.p.map(q), k.dicht); }
      } });
      T.tekst(T.laag(b.t.titel, .18), [(v.b[0] + v.b[2]) / 2 * s, v.b[1] * s - h * 1.6], h, v.naam, true);
    });
    const K = b.kader.map(v => v * s); regels(b).forEach((p, i) => T.tekst(T.laag(b.t.titel, .18), [K[0], K[1] - h * (4 + 1.6 * i)], h, p));
    return T.json([K[0], K[1] - h * 6, K[2], K[3]]);
  }
  g.boek3dAanzicht = { blad, svg, ifccad };
  if (typeof module !== 'undefined') module.exports = g.boek3dAanzicht;
})(typeof window !== 'undefined' ? window : globalThis);
