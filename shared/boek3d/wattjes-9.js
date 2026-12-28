// 3D-modellen bij Wattjes deel IX: dakvormen, houten spanten, kepers en dakbedekkingen.
(function (B) {
  'use strict';
  const { PI, sin, cos, tan, hypot, atan2, max, min, abs } = Math, { lerp, veelhoek, HOUT, STAAL, MUUR, STEEN, BETON, PAN, LEI, LOOD, GLAS } = B.h;
  const V = [32, 24], H = 2.6;

  // Dak uit vlakken met de muren eronder. vlakken: lijst van punten [x, y, z]; muur: omtrek met hoogten.
  const dak = (m, vlakken, muur, { z0 = 0, mat = PAN } = {}) => { for (const v of vlakken) m.dakvlak(v, { dik: .14, mat }); if (muur) muur.forEach((p, i) => { const q = muur[(i + 1) % muur.length]; m.wand(p, q, z0, p[2] || H, q[2] || H, { dik: .22, top: p[3] ? [p[3][0], p[3][1]] : null }); }); };
  const O = .3;                                                                          // overstek
  // Schilddak op een vierhoek met de nok tussen n0 en n1.
  const schild = (m, p, n0, n1, zn, opt) => { const c = p.reduce((a, q) => [a[0] + q[0] / 4, a[1] + q[1] / 4], [0, 0]), u = p.map(q => { const d = hypot(q[0] - c[0], q[1] - c[1]); return [q[0] + (q[0] - c[0]) / d * O, q[1] + (q[1] - c[1]) / d * O, H - .1]; }), a = [...n0, zn], b = [...n1, zn]; const zelfde = hypot(n0[0] - n1[0], n0[1] - n1[1]) < .01; dak(m, [zelfde ? [u[0], u[1], a] : [u[0], u[1], b, a], [u[1], u[2], b], zelfde ? [u[2], u[3], a] : [u[2], u[3], a, b], [u[3], u[0], a]], p, opt); };
  const recht = (L, W) => [[0, 0], [L, 0], [L, W], [0, W]];
  // Zadeldak langs x met topgevels.
  const zadel = (m, L, W, zn, { x0 = 0, y0 = 0, z0 = 0, h = H, muren = true } = {}) => m.schuif(x0, y0, 0, () => { const s = (zn - h) / (W / 2), g = O * s; dak(m, [[[-O, -O, h - g], [L + O, -O, h - g], [L + O, W / 2, zn], [-O, W / 2, zn]], [[L + O, W + O, h - g], [-O, W + O, h - g], [-O, W / 2, zn], [L + O, W / 2, zn]]], muren ? [[0, 0, h], [L, 0, h, [W / 2, zn - .16]], [L, W, h], [0, W, h, [W / 2, zn - .16]]] : null, { z0 }); });
  // Twee snijdende daken in L-vorm: hoofddak langs x (breed W), vleugel langs -y (breed w) tegen de rechterkant.
  const snijdend = (m, { L = 8, W = 4, w = 3.4, D = 3, zn = 4.8, zv = 4.8, schilden = false } = {}) => {
    const x1 = L, x0 = L - w, s = (zn - H) / (W / 2), t = (zv - H) / (w / 2), mx = (x0 + x1) / 2, yk = (zv - H) / s, g = O * s, k = schilden ? W / 2 : 0;
    dak(m, [
      [[-O, W + O, H - g], [L + O, W + O, H - g], [L + O - (schilden ? k + O : 0), W / 2, zn], [-O + (schilden ? k + O : 0), W / 2, zn]].reverse(),
      [[-O, -O, H - g], [x0 - O * s / t * 0 - O, -O, H - g], [x0, 0, H], [mx, yk, zv], [x1, 0, H], [L + O, 0, H], [L + O - (schilden ? k + O : 0), W / 2, zn], [-O + (schilden ? k + O : 0), W / 2, zn]].filter((p, i, r) => !i || hypot(p[0] - r[i - 1][0], p[1] - r[i - 1][1]) > .02),
      [[x0 - O, -D - O, H - O * t], [mx, -D - O, zv], [mx, yk, zv], [x0, 0, H], [x0 - O, -O, H - O * t]].reverse(),
      [[x1 + O, -D - O, H - O * t], [x1 + O, 0, H - O * t], [x1, 0, H], [mx, yk, zv], [mx, -D - O, zv]].reverse(),
      ...(schilden ? [[[-O, -O, H - g], [k, W / 2, zn], [-O, W + O, H - g]], [[L + O, 0, H], [L + O, W + O, H - g], [L - k, W / 2, zn]]] : [])], null);
    const T = (a, b, top) => m.wand(a, b, 0, H, H, { dik: .22, top });
    T([0, 0], [x0, 0]); T([x0, 0], [x0, -D]); T([x0, -D], [x1, -D], [w / 2, zv - .16]); T([x1, -D], [x1, 0]); T([x1, 0], [x1, W], schilden ? null : [W / 2, zn - .16]); T([x1, W], [0, W]); T([0, W], [0, 0], schilden ? null : [W / 2, zn - .16]);
  };
  const tent = (m, n, r, top, { kapvorm = null, a0 = PI / n, h = H } = {}) => { const p = veelhoek(n, r, a0), q = veelhoek(n, r + O, a0); p.forEach((a, i) => { const b = p[(i + 1) % n]; m.wand(a, b, 0, h, h); });
    if (kapvorm) { const K = 12; for (let i = 0; i < n; i++) { const a = q[i], b = q[(i + 1) % n]; m.lichaam((u, v, w) => { const t = v * (1 - .0005), f = 1 - t, z = h - .1 + kapvorm(t) * (top - h) - .12 * w, x = lerp(a[0], b[0], u) * f, y = lerp(a[1], b[1], u) * f; return [x * (1 - .03 * w), y * (1 - .03 * w), z]; }, 1, K, PAN, 'u0 u1 v0'); } } else q.forEach((a, i) => m.dakvlak([[...a, h - .1], [...q[(i + 1) % n], h - .1], [0, 0, top]], { dik: .12 })); };
  // Scheluw vlak: lineair tussen twee lijnen.
  const scheluw = (m, a, b, c, d) => m.lichaam((u, v, w) => { const p = a.map((x, k) => lerp(x, b[k], u)), q = d.map((x, k) => lerp(x, c[k], u)); const r = p.map((x, k) => lerp(x, q[k], v)); r[2] -= .12 * w; return r; }, 14, 6, PAN, 'u0 u1 v0 v1');

  /* Houten spant. staven: [a, b, breed, hoog, dikte (y), laag]; knopen in meters. n spanten op afstand d met gordingen. */
  function kap(m, staven, { n = 3, d = 3.2, gordingen = [], nok = null, muur = null, delen = true, mat = HOUT, spoor = false } = {}) {
    for (let k = 0; k < n; k++) for (const [a, b, h = .16, t = .1, y = 0, mt] of staven) for (const s of y ? [-1, 1] : [0]) m.balk([a[0], k * d + s * y, a[1]], [b[0], k * d + s * y, b[1]], t, h, { mat: mt || mat, op: [0, 0, 1] });
    const Y = [-.5, (n - 1) * d + .5]; for (const [x, z, br = .1, h = .18, hoek = 0] of gordingen) m.met(([p, q, r]) => [x + p * cos(hoek) - r * sin(hoek), q, z + p * sin(hoek) + r * cos(hoek)], () => m.blok(-br / 2, br / 2, Y[0], Y[1], -h / 2, h / 2, mat));
    if (muur) for (const x of muur[0]) m.blok(x - .11, x + .11, Y[0], Y[1], muur[1] - 1, muur[1], MUUR);
  }
  // Symmetrisch Hollands spant uit de belangrijkste maten.
  function spant(m, { L = 8, h = 4.2, makelaar = true, trekplaat = 0, blokkeel = 0, schoor = false, n = 3, gord = [.35, .68], dubbel = true, hang = false } = {}) {
    const a = L / 2, s = h / a, P = f => [-a + a * f, h * f], Q = f => [a - a * f, h * f], st = [];
    st.push([[-a - .15, 0], [a + .15, 0], .22, .07, dubbel ? .09 : 0]); st.push([P(-.02), [0, h], .2, .1], [Q(-.02), [0, h], .2, .1]);
    if (makelaar) st.push([[0, trekplaat && !hang ? h * trekplaat - .15 : hang ? -.1 : 0], [0, h - .1], .16, .16]);
    if (trekplaat) st.push([P(trekplaat), Q(trekplaat), .2, .07, .09]);
    if (blokkeel) st.push([[-a + .25, .1], P(trekplaat).map((v, i) => i ? v - .2 : v + .5), .2, .12], [[a - .25, .1], Q(trekplaat).map((v, i) => i ? v - .2 : v - .5), .2, .12]);
    if (schoor) { const z = trekplaat ? h * trekplaat : .15; st.push([[0, z], P(schoor === true ? .62 : schoor), .15, .1], [[0, z], Q(schoor === true ? .62 : schoor), .15, .1]); }
    const hk = atan2(h, a), g = gord.flatMap(f => { const p = P(f), q = Q(f), e = .19; return [[p[0] - e * sin(hk), p[1] + e * cos(hk), .1, .18, hk], [q[0] + e * sin(hk), q[1] + e * cos(hk), .1, .18, -hk]]; });
    kap(m, st, { n, gordingen: [...g, [0, h + .2, .1, .22], [-a - .02, .19, .2, .1], [a + .02, .19, .2, .1]], muur: [[-a, a], -.12] });
  }
  // Doorsnede over een hoekkeper (s = -1) of kilkeper (s = 1), daken onder 30 graden, uitgetrokken langs de keper.
  // Dakdelen: [x0, x1, t0, t1, mat, ys, voor]: van x0 tot x1 uit het hart, t0 en t1 zijn hoogten boven het dakvlak;
  // `voor` geeft de punten van de kopse kant, van onder naar boven. Kernstukken: [halve breedte, top onder het dakvlak, onderkant, sponning].
  const keper = (m, s, kern, dak, { L = 1.1, h = PI / 6, voor = .3 } = {}) => {
    const T = tan(h), z = (x, t) => s * x * T + t, ver = (x, t) => { const u = x - s * t * sin(h) * cos(h); return [u, z(u, t)]; }, G = [[.42, .52], [.92, 1.02]], S = [[.36, .41], [.66, .71], [.96, 1.01]];
    for (const [x0, x1, t0, t1, mat = HOUT, ys, kop] of dak) for (const k of [-1, 1]) for (const [a, b] of ys === 'gording' ? G : ys === 'spoor' ? S : [[ys ?? voor, L]]) m.profiel([...(kop || [[x0, z(x0, t0)], [x0, z(x0, t1)]]).slice().reverse(), ver(x1, t0), ver(x1, t1)].map(([x, q]) => [k * x, q]), a, b, mat);
    for (const [b, t, o, sp] of kern) m.profiel([[-b, o], [b, o], [b, z(b, t)], ...(sp ? [[sp[0], z(sp[0], t)], [sp[0], sp[1]], [-sp[0], sp[1]], [-sp[0], z(sp[0], t)]] : [[0, t]]), [-b, z(b, t)]], 0, L);
  };
  const recht2 = (m, x, z0, z1, L = 1.1, mat = HOUT) => m.blok(-x, x, 0, L, z0, z1, mat);
  // Klossen of latten aan weerszijden van een ruiter, de bovenkant onder het beschot langs.
  const klos = (m, a, b, t, o, L = 1.1) => { for (const k of [-1, 1]) m.profiel([[a, o], [b, o], [b, t - b * tan(PI / 6)], [a, t - a * tan(PI / 6)]].map(([x, z]) => [k * x, z]), 0, L); };
  // Hoekkeper in de ruimte: de keper stijgt langs y, de gordingen lopen waterpas onder 45 graden weg, de daken staan onder 45 graden.
  const hoekdak = m => { const w = Math.SQRT1_2, H = (y, t) => [0, y, y * w + t], op = [0, -w / hypot(1, w), 1 / hypot(1, w)], as = [0, 1 / hypot(1, w), w / hypot(1, w)];
    // balk van de keper af: begint precies tegen het vlak x = s * hw; `diep` is de afstand onder het dakvlak
    const af = (s, y, soort, hw, diep, b, h, len) => { const n = [s * w * w, -w * w, w], d = soort === 'gording' ? [s * w, w, 0] : [s * .5, -.5, -w], q = soort === 'gording' ? [-s * .5, .5, w] : [s * w, w, 0]; m.lichaam((u, v, t) => { const o = H(y, 0).map((c, k) => c - n[k] * (diep + h * (1 - t)) + q[k] * b * (v - .5)), t0 = (s * hw - o[0]) / d[0], l = lerp(t0, len, u); return o.map((c, k) => c + d[k] * l); }, 1, 1, HOUT); };
    const langs = (P, y0, y1) => m.prisma(P, (x, z, t) => { const y = lerp(y0, y1, t); return [x, y * as[1] + z * op[1], y * as[2] + z * op[2]]; }, HOUT);
    return { af, langs }; };
  const boutje = (m, x, y, z, as, r = .012) => m.groep(() => m.met(as === 'y' ? ([a, b, c]) => [x + a, y - c, z + b] : ([a, b, c]) => [x + a, y + b, z + c], () => { m.cilinder(2 * r, .004, STAAL); m.plaat(veelhoek(6, 1.5 * r), .004, .02, STAAL); m.cilinder(.75 * r, .03, STAAL); }));
  // Dun zink langs een gezette lijn in x en z.
  const zink = (m, P, y0, y1, d = .0009) => { const n = P.map((p, i) => { const a = P[max(0, i - 1)], b = P[min(P.length - 1, i + 1)], u = (q, r) => { const l = hypot(r[0] - q[0], r[1] - q[1]) || 1; return [(r[0] - q[0]) / l, (r[1] - q[1]) / l]; }, e = i ? u(a, p) : u(p, b), f = i < P.length - 1 ? u(p, b) : e, c = [e[0] + f[0], e[1] + f[1]], l = hypot(...c) || 1, k = 1 / max(.35, (e[0] * c[0] + e[1] * c[1]) / l); return [-c[1] / l * k, c[0] / l * k]; }); m.groep(() => { for (let i = 1; i < P.length; i++) m.profiel([P[i - 1], P[i], [P[i][0] + n[i][0] * d, P[i][1] + n[i][1] * d], [P[i - 1][0] + n[i - 1][0] * d, P[i - 1][1] + n[i - 1][1] * d]], y0, y1, LOOD); }); };
  // Roeflat (boven breder dan onder) met opstanden van de zinken bladen en de roef eroverheen.
  const LAT = [[-.0116, 0], [.0116, 0], [.0163, .05], [-.0163, .05]];
  const opstand = (m, k, y0, y1, breed = .035) => zink(m, [[k * (.0185 + breed), .0004], [k * .0185, .0004], [k * .0185, .043], [k * .0205, .043], [k * .0205, .034]], y0, y1);
  // Hooggegolfd zink, van onderen gezien: de haken zitten aan de gording en zijn onder de golven gesoldeerd.
  const golf = (m, ijzer) => { const Bb = 1.44, L = 1.7, p = .12, a = .026, h = .42, S = sin(h), C = cos(h), P = ([x, l, z]) => [x, l * C - z * S, l * S + z * C], gz = ijzer ? .012 : 0;
    m.met(P, () => { const blad = (l0, l1, til) => m.lichaam((u, v, w) => [u * Bb, lerp(l0, l1, v), a - a * cos(u * Bb / p * 2 * PI) + til + .004 * w + gz], 192, 1, LOOD, 'v0 v1'); blad(0, .92, 0); blad(.8, L, .0045);
      for (const g of [.42, 1.22]) {
        if (ijzer) { m.met(([x, y, z]) => [z, y, x], () => m.prisma(B.staal.L(.12, .12, .011).map(([p, q]) => [gz - p, g + .06 - q]), (z, l, w) => [z, l, lerp(-.12, Bb + .12, w)], STAAL)); }
        else m.blok(-.12, Bb + .12, g - .045, g + .045, -.15, 0, HOUT);
        // haak: been tegen de gording (of om de flens), tong schuin omhoog tot onder de kruin van de golf
        for (let i = 1; i < 12; i += 3) { const x = (i + .5) * p, b = .017, zt = gz + 2 * a - .004, Q = ijzer ? [[g - .08, gz - .018], [g - .064, gz - .018], [g - .064, gz + .002], [g + .03, gz + .002], [g + .09, zt], [g + .17, zt]] : [[g + .047, -.075], [g + .047, .002], [g + .1, zt], [g + .18, zt]];
          m.groep(() => { for (let j = 1; j < Q.length; j++) { const [y0, z0] = Q[j - 1], [y1, z1] = Q[j]; m.balk([x, y0, z0], [x, y1, z1], 2 * b, .004, { mat: STAAL, op: Math.abs(z1 - z0) > Math.abs(y1 - y0) ? [0, 1, 0] : [0, 0, 1] }); } if (!ijzer) for (const z of [-.025, -.055]) m.met(([q, r, t]) => [x + q, g + .049 + t, z + r], () => m.cilinder(.005, .004, STAAL)); }); }
      }
      // onder de ijzeren gordingen een spantbeen van twee hoekijzers
      if (ijzer) for (const s of [-1, 1]) m.met(([x, y, z]) => [.5 + s * x, y, z], () => { m.profiel(B.staal.L(.1, .1, .012).map(([p, q]) => [.006 + p, gz - .12 - q]), -.1, L + .05, STAAL); });
    }); };
  const F = {
    '011R-5': ['Achtkant tentdak', V, 'y', m => tent(m, 8, 2, 6.5)],
    '012R-11': ['Gebogen tentdak', V, 'y', m => tent(m, 4, 2.6, 5.6, { kapvorm: t => sin(t * PI / 2), a0: PI / 4 })],
    '013R-19': ['Geknikt dak met scherpe overgang', V, 'y', m => geknikt(m, 0)],
    '013R-19_': ['Geknikt dak met holle overgang', V, 'y', m => geknikt(m, 1)],
    '014L-21': ['Gebroken schilddak (mansarde)', V, 'y', m => mansarde(m, 7, 4.6, 1.4)],
    '014L-22': ['Gebroken tentdak (mansarde)', V, 'y', m => mansarde(m, 4.8, 4.8, 0)],
    '014L-26': ['Kap met plat en twee schilden', V, 'y', m => plat(m, false)],
    '014L-27': ['Kap met plat en vier schilden', V, 'y', m => plat(m, true)],
    '014R-29': ['Kap met zak', V, 'y', m => { const L = 7, W = 6, h = 4.6, k = 1.6, q = 3.6; const u = [[-O, -O], [L + O, -O], [L + O, W + O], [-O, W + O]].map(p => [...p, H - .1]), t = [[k, k], [L - k, k], [L - k, W - k], [k, W - k]].map(p => [...p, h]), z = [[W / 2, W / 2, q], [L - W / 2, W / 2, q]]; dak(m, u.map((p, i) => [p, u[(i + 1) % 4], t[(i + 1) % 4], t[i]]), recht(L, W)); dak(m, [[t[0], t[1], z[1], z[0]], [t[1], t[2], z[1]], [t[2], t[3], z[0], z[1]], [t[3], t[0], z[0]]]); }],
    '015L-31': ['Torendak van vierkant naar achtkant', [30, 16], 'y', m => { const r = 1.6, h = 5, top = 12, k = h + 1.6, q = veelhoek(4, r * Math.SQRT2 + .2, PI / 4), o = veelhoek(8, r * 1.02, PI / 8); veelhoek(4, r * Math.SQRT2, PI / 4).forEach((a, i, p) => m.wand(a, p[(i + 1) % 4], 0, h, h)); o.forEach((a, i) => { const b = o[(i + 1) % 8]; m.dakvlak([[...a, k], [...b, k], [0, 0, top]], { mat: LEI }); }); for (let i = 0; i < 4; i++) { const a = q[i], b = q[(i + 1) % 4], c = o[(2 * i + 1) % 8], d = o[(2 * i + 2) % 8], e = o[2 * i]; m.dakvlak([[...a, h], [...b, h], [...d, k], [...c, k]], { mat: LEI }); m.dakvlak([[...a, h], [...c, k], [...e, k]], { mat: LEI }); } }],
    '015L-34': ['Schilddak op trapeziumvormige plattegrond', V, 'y', m => schild(m, [[0, 0], [8, 0], [6.8, 4.6], [0, 4.6]], [2.3, 2.3], [5.2, 2.3], 5)],
    '015L-35': ['Schilddak op trapeziumvormige plattegrond, twee schuine einden', V, 'y', m => schild(m, [[1.4, 0], [6.8, 0], [8.2, 4.6], [0, 4.6]], [3, 2.4], [5.2, 2.4], 5)],
    '015R-36': ['Schilddak met één scheluw dakvlak', V, 'y', m => schel(m, 1)],
    '015R-37': ['Schilddak met twee scheluwe dakvlakken', V, 'y', m => schel(m, 2)],
    '016R-42': ['Snijdende zadeldaken van gelijke hoogte', V, 'y', m => snijdend(m, { w: 4, zv: 4.8 })],
    '016R-43': ['Snijdende zadeldaken met ongelijk hoge nok', V, 'y', m => snijdend(m, { w: 3, zv: 4 })],
    '017L-46': ['Snijdende schilddaken', V, 'y', m => snijdend(m, { w: 3, zv: 4, schilden: true })],
    '018R-59': ['Aaneengeschakelde zadeldaken', V, 'y', m => { for (let i = 0; i < 3; i++) m.met(([x, y, z]) => [y + i * 3, x, z], () => zadelRij(m, 7, 3, 4.3)); m.wand([9, 0], [9, 7], 0, H, H); m.wand([0, 7], [0, 0], 0, H, H); }],
    '019L-61': ['Aaneengeschakelde schilddaken', V, 'y', m => { for (let i = 0; i < 3; i++) m.met(([x, y, z]) => [y + i * 3, x, z], () => { const k = 1.5, h = H, z = 4.2; dak(m, [[[-O, 0, h], [k, 1.5, z], [-O, 3, h]], [[7 + O, 0, h], [7 + O, 3, h], [7 - k, 1.5, z]], [[-O, 0, h], [7 + O, 0, h], [7 - k, 1.5, z], [k, 1.5, z]], [[7 + O, 3, h], [-O, 3, h], [k, 1.5, z], [7 - k, 1.5, z]]]); }); [[0, 0], [9, 0], [9, 7], [0, 7]].forEach((p, i, r) => m.wand(p, r[(i + 1) % 4], 0, H, H)); }],
    '019L-62': ['Zaagdak met staande lichten', V, 'y', m => zaag(m, 0)],
    '019L-63': ['Zaagdak met schuine lichten', V, 'y', m => zaag(m, .7)],
    '022R-6': ['Losse tengel op beschot', V, 'y', m => beschot(m, false)],
    '022R-67': ['Vaste tengel op beschot', V, 'y', m => beschot(m, true)],
    '023R-68': ['Nok op nokgording', V, 'y', m => nok(m)],
    '023R-69': ['Nok met nokruiter', V, 'y', m => nok(m, { kruis: 1 })],
    '023R-70': ['Nokruiter met aangespijkerde latten', V, 'y', m => nok(m, { ruiter: 1 })],
    '023R-71': ['Beschot bevestigd op de muurplaat', V, 'y', m => voet(m, 'plaat')],
    '023R-72': ['Beschot bevestigd op binnenboeibord', V, 'y', m => voet(m, 'boei')],
    '023R-73': ['Beschot bevestigd op boeigording', V, 'y', m => boeigording(m)],
    '024R-76': ['Goot op de muur, sporen op de muurplaat', V, 'y', m => { voet(m, 'plaat'); m.blok(-.42, -.02, 0, 1, .1, .125, HOUT); m.blok(-.445, -.42, 0, 1, .02, .27, HOUT); m.blok(-.42, -.02, 0, 1, .125, .13, LOOD); }],
    '024R-77': ['Sporen rustend op de nok, pasgezaagd tegen elkaar', V, 'y', m => nok(m, { sporen: 1 })],
    '025R-80': ['Spant van twee spruiten', V, 'y', m => spant(m, { makelaar: false, gord: [.5] })],
    '026R-83': ['Spant met makelaar en hanenbalk', V, 'y', m => spant(m, { trekplaat: .45 })],
    '027L-87': ['Spant met makelaar, blokkelen en schoren', V, 'y', m => spant(m, { trekplaat: .5, blokkeel: 1, h: 4.8, schoor: .78, L: 8 })],
    '028L-89': ['Hollands spant met makelaar en schoren', V, 'y', m => spant(m, { L: 11, h: 5.6, trekplaat: .48, blokkeel: 1, schoor: .75, gord: [.25, .5, .76] })],
    '028R-91': ['Hollands spant met doorgaande makelaar', V, 'y', m => spant(m, { L: 11, h: 5.6, trekplaat: .48, blokkeel: 1, schoor: .75, hang: true, gord: [.25, .5, .76] })],
    '029L-94': ['Hangkap', V, 'y', m => { spant(m, { L: 9, h: 2.6, hang: true, schoor: .6, gord: [.33, .66] }); }],
    '029R-93': ['Hollands spant voor grote overspanning', V, 'y', m => spant(m, { L: 13, h: 7, trekplaat: .5, blokkeel: 1, schoor: .75, gord: [.2, .4, .6, .8], n: 4 })],
    '031R-99': ['Balk ondersteund door twee schoren', V, 'y', m => onder(m, false)],
    '031R-100': ['Balk met schoren en sleutelstuk', V, 'y', m => onder(m, true)],
    '032R-104': ['Verbinding van gordingen met de hoekkeperbalk', [64, 40], 'z', m => { const { af, langs } = hoekdak(m); langs([[-.055, -.25], [.055, -.25], [.055, -.034], [.018, 0], [-.018, 0], [-.055, -.034]], -.38, .5); for (const s of [-1, 1]) af(s, 0, 'gording', .055, .006, .085, .2, .5); }],
    '032R-105': ['Hoekkeperbalk met hoekruiter', V, 'y', m => { keper(m, -1, [[.045, -.028, -.23, [.021, -.13]]], [[.021, .5, -.028, 0], [.045, .5, -.19, -.028, HOUT, 'gording']]); recht2(m, .021, -.13, .12); }],
    '032R-106': ['Hoge hoekruiter met klossen op de gordingen', V, 'y', m => { keper(m, -1, [], [[.021, .5, -.028, 0], [0, .5, -.21, -.028, HOUT, 'gording', [[0, -.21], [0, -.15], [.021, -.15], [.021, -.105], [.056, -.105], [.056, -.0603]]]]); recht2(m, .021, -.15, .14); klos(m, .021, .056, -.028, -.105); }],
    '032R-107': ['Smal hoekspoor op de hoekkeperbalk', V, 'y', m => { keper(m, -1, [[.017, -.028, -.13]], [[0, .5, -.028, 0], [.017, .5, -.12, -.028, HOUT, 'spoor'], [.038, .5, -.28, -.12, HOUT, 'gording']]); recht2(m, .038, -.33, -.13); }],
    '035R-119': ['Hoekkeperplanken bij een gordingenkap', V, 'y', m => { keper(m, -1, [], [[.017, .55, -.026, 0], [0, .16, -.06, -.026, HOUT, 0], [0, .55, -.19, -.026, HOUT, 'gording', [[.045, -.216], [.045, -.15], [0, -.15], [0, -.06], [.16, -.1524], [.16, -.1184]]]]); recht2(m, .045, -.33, -.152); m.profiel([[-.017, -.036], [0, -.026], [.017, -.036], [.017, .09], [-.017, .09]], 0, 1.1); }],
    '035R-121': ['Hoekspoor met ruiter op de hoekkeperbalk', V, 'y', m => { keper(m, -1, [[.036, -.026, -.13]], [[.021, .5, -.026, 0], [.036, .5, -.1, -.026, HOUT, 'spoor'], [.046, .5, -.29, -.1, HOUT, 'gording']]); recht2(m, .046, -.33, -.13); recht2(m, .046, -.53, -.332); m.profiel([[-.021, -.038], [0, -.026], [.021, -.038], [.021, .12], [-.021, .12]], 0, 1.1); }],
    '035R-123': ['Hoekkeperspoor met aandraagvlakjes, gekeept over de gordingen', [-28, 24], 'z', m => { const { af, langs } = hoekdak(m), D = .1, G = .19; langs([[-.055, -.62], [.055, -.62], [.055, -.36], [-.055, -.36]], -.75, 1.0);
      langs([[-.06, -.31], [.06, -.31], [.06, -.075], [.02, -.035], [-.02, -.035], [-.06, -.075]], -.5, 1.0); langs([[-.022, -.035], [.022, -.035], [.022, .1], [-.022, .1]], -.5, 1.0); langs([[-.045, .1], [.045, .1], [.045, .125], [-.045, .125]], -.5, 1.0);
      for (const s of [-1, 1]) { af(s, .05, 'gording', .06, D + .015, .09, G, .95); for (const y of [.42, .78]) af(s, y, 'spoor', .06, .015, .07, D, 1.0); } }],
    '036L-125a': ['Dakstoel met wolfeind en hoekkepers', V, 'z', m => { const a = 3.5, h = 3.4, L = 8, P = (x, y, z) => [x, y, z]; for (const y of [-a, a]) m.blok(-.2, L, y - .11, y + .11, -.9, 0, MUUR); m.blok(-.22, 0, -a - .11, a + .11, -.9, 0, MUUR); for (const x of [a, a + 2.6]) { m.balk([x, -a, .1], [x, a, .1], .08, .2); m.balk([x, -a, .1], [x, 0, h], .1, .18); m.balk([x, a, .1], [x, 0, h], .1, .18); m.balk([x, 0, .1], [x, 0, h], .14, .14, { op: [0, 1, 0] }); } m.balk([0, -a, .15], [a, 0, h + .05], .1, .2); m.balk([0, a, .15], [a, 0, h + .05], .1, .2); m.balk([0, 0, .1], [a, 0, h], .1, .18); m.balk([a - .05, 0, h + .16], [L, 0, h + .16], .08, .2); for (const f of [.35, .68]) { const t = a * (1 - f), z = h * f + .22; m.balk([a * f, -t, z], [L, -t, z], .08, .16); m.balk([a * f, t, z], [L, t, z], .08, .16); m.balk([a * f, -t, z], [a * f, t, z], .08, .16); } }],
    '038L-129': ['Kilkeperbalk onder een beschoten dak', V, 'y', m => keper(m, 1, [[.045, -.03, -.27]], [[0, .55, -.03, 0], [.045, .55, -.22, -.03, HOUT, 'gording']])],
    '038L-130': ['Smal kilspoor op de kilkeperbalk, zonder kilgoot', V, 'y', m => { keper(m, 1, [[.034, -.03, -.095]], [[0, .55, -.03, 0], [.034, .55, -.115, -.03, HOUT, 'spoor'], [.047, .55, -.31, -.115, HOUT, 'gording']]); recht2(m, .047, -.345, -.095); }],
    '038L-132': ['Kilkeperbalk met kilgoot voor een gordingendak', V, 'y', m => kilgoot(m, false)],
    '039L-138': ['Vulstukken op de kilkeperbalk tussen de sporen', V, 'y', m => kilgoot(m, true)],
    '041L-147': ['Kilplanken in uitkepingen van de muurplaten', [45, 30], 'z', m => { const w = .24, q3 = Math.sqrt(3), d = [1 / q3, 1 / q3, 1 / q3];
      m.blok(-1.1, .24, 0, .24, -.6, -.1, STEEN); m.blok(0, .24, -1.1, 0, -.6, -.1, STEEN); m.plaat([[-1.1, 0], [0, 0], [.24, .24], [-1.1, .24]], -.1, 0, HOUT); m.plaat([[0, -1.1], [.24, -1.1], [.24, .24], [0, 0]], -.1, 0, HOUT);
      // beide planken liggen in een dakvlak van 45 graden en stuiten in de kil tegen elkaar; de voet is langs de muur gezaagd
      for (const k of [0, 1]) m.met(([x, y, z]) => k ? [y, x, z] : [x, y, z], () => { const e = [-2, 1, 1].map(v => v / Math.sqrt(6)), n = [0, -Math.SQRT1_2, Math.SQRT1_2], b = (a0, a1, z0, z1, van, tot, mat = HOUT) => m.lichaam((u, v, t) => { const q = n.map((c, i) => c * lerp(z0, z1, t) + e[i] * lerp(a0, a1, v)), h = lerp(z0, z1, t) * Math.SQRT2 * (1 - v) * (a0 ? 0 : 1) * .4082 / .8165, t0 = van - q[1] / d[1], l = lerp(t0, tot, u); return q.map((c, i) => c + d[i] * l - e[i] * h); }, 1, 1, mat);
        b(0, w, .002, .034, 0, 1.25); b(w - .045, w - .01, .034, .062, .05, 1.25); b(w + .012, w + .04, .002, .06, .3, 1.25); });
      m.balk([.24, .24, .1], [.78, .78, .64], .09, .16); }],
    '042R-153b': ['Makelaar met dubbele trekbalken in acht richtingen', V, 'z', m => makelaar(m, 4)],
    '042R-154': ['Haanhouten van een tentdak op drie hoogten', [20, 56], 'z', m => haanhouten(m)],
    '044R-156': ['Kap van een woonhuis met windverband', V, 'y', m => { spant(m, { L: 9, h: 4.6, trekplaat: .5, schoor: .75, n: 3 }); nokschoor(m, 4.6, 3, 3.2); }],
    '044R-157': ['Kap met zolder en nokschoren', V, 'y', m => { spant(m, { L: 9, h: 4.6, trekplaat: .55, blokkeel: 1, n: 4 }); nokschoor(m, 4.6, 4, 3.2); }],
    '046L-160': ['Kap met hanenbalk en blokkelen', V, 'y', m => { spant(m, { L: 10, h: 4.4, trekplaat: .55, blokkeel: 1, schoor: .8, n: 3 }); nokschoor(m, 4.4, 3, 3.2); }],
    '050L-162': ['Hollandse of Belgische roefconstructie', [-30, 22], 'y', m => { m.blok(-.045, .048, 0, .2, -.018, 0, HOUT); m.profiel(LAT, 0, .2); opstand(m, -1, 0, .08, .024); opstand(m, 1, 0, .08, .024);
      const kapje = b => [[-b + .0022, .0335], [-b + .0022, .0315], [-b, .0315], [-b, .052], [b, .052], [b, .0315], [b - .0022, .0315], [b - .0022, .0335]]; zink(m, kapje(.0235).reverse(), 0, .062);
      // klang om de lat, met omgezette lippen waar de opstand en de roef in haken
      zink(m, [[.0215, .03], [.0215, .0415], [.0195, .0415], [.0125, .004], [.0172, .0508], [-.0172, .0508], [-.0125, .004], [-.0195, .0415], [-.0215, .0415], [-.0215, .03]].filter((_, i) => i !== 3 && i !== 6), .12, .155); for (const k of [-1, 1]) m.profiel([[k * .012, .003], [k * .013, .003], [k * .0185, .0415], [k * .0172, .0508]], .12, .155, LOOD); }],
    '050R-167': ['Dak met trappen voor Hollandse roefconstructie', [-38, 18], 'x', m => { const h = .3, b = .6, lat = (x, y0, y1, z) => m.met(([a, y, c]) => [x + a * 1.6, y, z + c * 1.6], () => m.profiel(LAT, y0, y1)); m.met(([x, y, z]) => [x, y * cos(h) - z * sin(h), y * sin(h) + z * cos(h)], () => {
      // onderste vlak tot voorbij de trap; het bovenste beschot ligt voor op een klos en loopt achter tot op het onderste uit
      for (let i = 0; i < 4; i++) { m.blok(i * b / 4, (i + 1) * b / 4 - .002, 0, 1.7, -.025, 0, HOUT); m.lichaam((u, v, w) => [lerp(i * b / 4, (i + 1) * b / 4 - .002, u), lerp(.55, 1.45, v), lerp(.07, .001, v) + .025 * w], 1, 1, HOUT); } m.blok(0, b, .58, .63, 0, .066, HOUT);
      for (const x of [.09, b - .09]) { lat(x, 0, .58, 0); m.met(([p, y, z]) => [p, y, z + lerp(.095, .026, (y - .55) / .9)], () => lat(x, .55, 1.45, 0)); lat(x, 1.45, 1.7, .012); }
      for (const y of [.12, .95, 1.55]) m.blok(-.12, b + .12, y, y + .08, -.2, -.025, HOUT); }); }],
    '052L-176': ['Ondereind van de roeflat met opstanden van de zinken bladen', [34, 20], 'x', m => { m.blok(-.07, .07, 0, .2, -.02, 0, HOUT); m.blok(-.07, .07, .018, .075, -.075, -.02, HOUT); m.blok(-.075, .075, .0145, .0165, -.085, -.012, LOOD);
      m.met(([x, y, z]) => [x, y + (y < .01 ? (z / .05) * .006 : 0), z], () => m.profiel(LAT, .004, .2)); for (const k of [-1, 1]) { opstand(m, k, .003, .17, .05); // blad met kraal aan de voet
        m.met(([x, y, z]) => [min(k * .0185, k * .0725) + z, y - .008, x - .0095], () => m.lichaam((u, v, w) => { const a = PI / 2 - 1.75 * 2 * PI * u, r = .0098 - .0035 * u - .0009 * (1 - w); return [r * sin(a), r * cos(a) * 1, v * .054]; }, 40, 1, LOOD, 'v0 v1'));
        m.profiel([[k * .0125, 0], [k * .0185, 0], [k * .0185, .043], [k * .0168, .043]], .0015, .003, LOOD); }
      // aangesoldeerd eindstuk voor de kop van de lat, tot over de kraal
      m.met(([x, y, z]) => [x, y - .003 - (.05 - z) * .12 + .004, z], () => m.profiel([[-.0135, -.022], [.0135, -.022], [.0185, .049], [-.0185, .049]], 0, .001, LOOD)); }],
    '053R-188': ['Roevendak met vier schilden', V, 'z', m => { const L = 6, W = 4.4, h = 1.6, c = W / 2, u = [[0, 0, 0], [L, 0, 0], [L, W, 0], [0, W, 0]], a = [c, c, h], b = [L - c, c, h]; dak(m, [[u[0], u[1], b, a], [u[2], u[3], a, b], [u[1], u[2], b], [u[3], u[0], a]], null, { mat: LOOD }); for (let x = .4; x < L; x += .52) { const t = min(x, L - x, c), z = t * h / c; for (const s of [0, 1]) m.balk([x, s ? W : 0, .03], [x, s ? W - t : t, z + .03], .05, .05, { mat: LOOD }); } for (let y = .4; y < W; y += .52) { const t = min(y, W - y), z = t * h / c; m.balk([0, y, .03], [t, y, z + .03], .05, .05, { mat: LOOD }); m.balk([L, y, .03], [L - t, y, z + .03], .05, .05, { mat: LOOD }); } for (const [p, q] of [[u[0], a], [u[3], a], [u[1], b], [u[2], b], [a, b]]) m.balk([p[0], p[1], p[2] + .04], [q[0], q[1], q[2] + .04], .06, .06, { mat: LOOD }); }],
    '055R-205': ['Hooggegolfd zink met haken op houten gordingen', [152, -26], 'y', m => golf(m, false)],
    '056L-208': ['Hooggegolfd zink op ijzeren gordingen', [152, -26], 'y', m => golf(m, true)],
  };
  const zadelRij = (m, L, W, zn) => { dak(m, [[[-O, 0, H], [L + O, 0, H], [L + O, W / 2, zn], [-O, W / 2, zn]], [[L + O, W, H], [-O, W, H], [-O, W / 2, zn], [L + O, W / 2, zn]]]); m.wand([0, 0], [0, W], 0, H, H, { top: [W / 2, zn - .16] }); m.wand([L, W], [L, 0], 0, H, H, { top: [W / 2, zn - .16] }); };
  function geknikt(m, hol) { const L = 7, W = 4.6, k = .9, h1 = H + .6, h = 5.6, c = W / 2; if (!hol) { const u = [[-.7, -.7], [L + .7, -.7], [L + .7, W + .7], [-.7, W + .7]].map(p => [...p, H - .2]), t = [[k - .3, k - .3], [L - k + .3, k - .3], [L - k + .3, W - k + .3], [k - .3, W - k + .3]].map(p => [...p, h1 + .2]), a = [c, c, h], b = [L - c, c, h]; dak(m, u.map((p, i) => [p, u[(i + 1) % 4], t[(i + 1) % 4], t[i]]), recht(L, W)); dak(m, [[t[0], t[1], b, a], [t[1], t[2], b], [t[2], t[3], a, b], [t[3], t[0], a]]); return; }
    recht(L, W).forEach((p, i, r) => m.wand(p, r[(i + 1) % 4], 0, H, H)); const f = t => t < .35 ? .19 * (t / .35) ** 1.6 : .19 + (t - .35) / .65 * .81, z = t => H - .2 + f(t) * (h - H + .2); for (const [a, b, c2, d] of [[[-.7, -.7], [L + .7, -.7], [L - c, c], [c, c]], [[L + .7, -.7], [L + .7, W + .7], [L - c, c], [L - c, c]], [[L + .7, W + .7], [-.7, W + .7], [c, c], [L - c, c]], [[-.7, W + .7], [-.7, -.7], [c, c], [c, c]]]) m.lichaam((u, v, w) => { const t = v * .9995; return [lerp(lerp(a[0], b[0], u), lerp(d[0], c2[0], u), t), lerp(lerp(a[1], b[1], u), lerp(d[1], c2[1], u), t), z(t) - .12 * w]; }, 1, 18, PAN, 'u0 u1 v0'); }
  function mansarde(m, L, W, nok) { const k = .9, h1 = 4.6, h = 5.7, cx = L / 2, cy = W / 2, u = [[-.25, -.25], [L + .25, -.25], [L + .25, W + .25], [-.25, W + .25]].map(p => [...p, H - .1]), t = [[k, k], [L - k, k], [L - k, W - k], [k, W - k]].map(p => [...p, h1]), a = [cx - nok, cy, h], b = [cx + nok, cy, h]; dak(m, u.map((p, i) => [p, u[(i + 1) % 4], t[(i + 1) % 4], t[i]]), recht(L, W)); dak(m, nok ? [[t[0], t[1], b, a], [t[1], t[2], b], [t[2], t[3], a, b], [t[3], t[0], a]] : t.map((p, i) => [p, t[(i + 1) % 4], a])); }
  function plat(m, vier) { const L = 7, W = 5, k = 1.5, h = 4.5, u = [[-O, -O], [L + O, -O], [L + O, W + O], [-O, W + O]].map(p => [...p, H - .1]), i0 = vier ? k : -O, i1 = vier ? L - k : L + O, t = [[i0, k], [i1, k], [i1, W - k], [i0, W - k]].map(p => [...p, h]); dak(m, [[u[0], u[1], t[1], t[0]], [u[2], u[3], t[3], t[2]], ...(vier ? [[u[1], u[2], t[2], t[1]], [u[3], u[0], t[0], t[3]]] : [])]); m.plaat(t.map(p => [p[0], p[1]]), h - .08, h + .02, LOOD); recht(L, W).forEach((p, i, r) => { const q = r[(i + 1) % 4]; if (vier || i % 2 === 0) m.wand(p, q, 0, H, H); else { m.wand(p, q, 0, H, H); m.prisma([[0, H], [W, H], [W - k, h - .16], [k, h - .16]], (s, z, w) => [p[0] + (i === 1 ? -1 : 1) * .22 * w, i === 1 ? s : W - s, z], MUUR); } }); }
  function schel(m, n) { const p = [[0, 0], [8, 0], [8, 4.2], [0, 6.4]], a = [2.6, n > 1 ? 2.7 : 2.45, 5], b = [5.8, n > 1 ? 2.3 : 2.45, 5], u = [[-O, -O], [8 + O, -O], [8 + O, 4.2 + O], [-O, 6.4 + O]].map(q => [...q, H - .1]); p.forEach((q, i) => m.wand(q, p[(i + 1) % 4], 0, H, H)); m.dakvlak([u[1], u[2], b], {}); m.dakvlak([u[3], u[0], a], {}); scheluw(m, u[2], u[3], a, b); if (n > 1) scheluw(m, u[0], u[1], b, a); else scheluw(m, u[0], u[1], b, a); }
  function zaag(m, sch) { const n = 4, w = 2.4, L = 6, hz = 4; for (let i = 0; i < n; i++) { const x = i * w; m.lichaam((u, v, t) => [lerp(x, x + w - sch, u), lerp(-O, L + O, v), lerp(H, hz, u) - .12 * t], 1, 1, PAN); m.lichaam((u, v, t) => [lerp(x + w - sch, x + w, u) - .03 * t, lerp(0, L, v), lerp(hz - .1, H, u)], 1, 1, GLAS); for (let y = 0; y <= L; y += .75) m.balk([x + w - sch, y, hz - .06], [x + w, y, H + .02], .04, .05, { op: [1, 0, 0] }); for (const y of [0, L - .22]) m.prisma([[x, 0], [x + w, 0], [x + w, H], [x + w - sch - .001, hz - .14], [x, H - .13]], (a, z, t) => [a, y + .22 * t, z], MUUR); } m.blok(-.22, 0, 0, L, 0, H - .13, MUUR); m.blok(n * w, n * w + .22, 0, L, 0, H, MUUR); }
  function beschot(m, vast) { const P = (bouw) => m.met(([x, y, z]) => [x, y * cos(.6) - z * sin(.6), y * sin(.6) + z * cos(.6)], bouw); P(() => { for (let i = 0; i < 7; i++) m.blok(i * .18 + .002, (i + 1) * .18 - .002, 0, 1.2, 0, .022, HOUT); if (vast) for (let i = 0; i < 4; i++) m.blok(i * .36 - .02, i * .36 + .03, 0, 1.2, .022, .036, HOUT); else for (const x of [.09, .45, .81, 1.17]) m.blok(x - .02, x + .02, 0, 1.2, .022, .036, HOUT); for (const y of [.12, .45, .78, 1.1]) m.blok(-.05, 1.31, y, y + .04, .036, .06, HOUT); for (const y of [.25, 1]) m.blok(-.1, 1.36, y - .04, y + .04, -.18, 0, HOUT); }); }
// Nok onder 45 graden: middenstijl met gaffel, twee spruiten met pen en toognagels, gordingen en beschot.
  function nok(m, { kruis = 0, ruiter = 0, sporen = 0 } = {}) {
    const L = 1, d = .03, y0 = .12, y1 = .24, X1 = .62, sp = P => P.map(([x, z]) => [-x, z]), strook2 = (x0, t0, t1, x1 = X1) => [[x0, -x0 + t0], [x1 + t0 / 2, -x1 + t0 / 2], [x1 + t1 / 2, -x1 + t1 / 2], [x0, -x0 + t1]], zij = f => { f(P => P, 1); f(sp, -1); };
    zij(q => m.profiel(q(strook2(ruiter || kruis ? .018 : 0, -d, 0)), sporen ? .22 : .34, L));
    if (sporen) { zij(q => { for (const y of [.1, .5, .88]) m.profiel(q([[0, -d], [0, -.3], [.07, -.3], [.07, -.35], [X1 - .14, -X1 - .14], [X1 - d / 2, -X1 - d / 2]]), y, y + .07); }); m.blok(-.07, .07, 0, L, -.62, -.3, HOUT); return; }
    const nagel = (x, z) => m.met(([a, b, c]) => [x + a, y0 - .012 + c, z + b], () => m.cilinder(.0075, .03, HOUT));
    if (kruis) { // spruiten halfhouts over elkaar gespijkerd, de nokgording op zijn kant in de kruising
      m.profiel([[0, -d], [.054, -.084], [0, -.138], [-.054, -.084]], 0, L); recht2(m, .018, -d, .11, L);
      zij((q, k) => { const y = k > 0 ? y0 : (y0 + y1) / 2; m.profiel(q([[-.105, -.245], [0, -.14], [.44, -.58], [.335, -.685]].map(([x, z]) => [x, z])), y, y + (y1 - y0) / 2); m.profiel(q([[.4, -.4 - d], [.45, -.45 - d], [.395, -.395 - .14 + 0], [.345, -.345 - .14]].map(([x, z]) => [x, z])), 0, L); });
      for (const a of [-1, 0, 1]) for (const b of [-1, 0, 1]) nagel((a + b) * .026, -.245 + (a - b) * .026);
    } else {
      const w = .078, g = .028, z0 = ruiter ? -.1 : -.16, kop = [[-w, -1], [w, -1], [w, -.48], [w - .018, -.28], [w, -.28], [w, -w - d], [g + (ruiter ? .03 : 0), -g - (ruiter ? .03 : 0) - d]], b2 = g + (ruiter ? .03 : 0);
      m.profiel([...kop, [b2, z0], [-b2, z0], ...sp(kop).reverse()], y0, y1);
      if (ruiter) { recht2(m, .018, z0, .12, L); zij(q => m.profiel(q([[.018, z0], [b2, z0], [b2, -b2 - d], [.018, -.018 - d]]), 0, L)); } else m.profiel([[-g, z0], [g, z0], [g, -g - d], [0, -d], [-g, -g - d]], 0, L);
      // spruit: boven ingelaten, onderlangs tegen de stijl; de gording vult de hoogte tot het beschot
      zij(q => { m.profiel(q([[w, -.48], [.42, -.822], [.52, -.722], [w, -.28], [w - .018, -.28]]), y0, y1); m.profiel(q([[.4, -.4 - d], [.46, -.46 - d], [.375, -.375 - .202], [.315, -.315 - .202]]), 0, L); });
      zij((q, k) => { nagel(k * .04, -.33); nagel(k * .048, -.43); });
    }
  }
  // Kil met planken, ingelaten in de gordingen (of sporen), met zink bekleed; latten dragen het einde van het beschot.
  function kilgoot(m, vul) {
    const T = tan(PI / 6), p = .2, t = vul ? -.09 : -.19, z = (x, q) => x * T + q; keper(m, 1, [[.046, -.036, vul ? -.1 : -.26]], [[.155, .55, 0, .026], [0, p, -.036, 0], [0, .15, .001, .004, LOOD, .12], [.046, .55, t, 0, HOUT, vul ? 'spoor' : 'gording', [[.046, z(.046, t)], [.046, z(.046, -.036)], [p, z(p, -.036)], [p, z(p, 0)]]], ...(vul ? [[.046, .55, -.25, t, HOUT, 'gording']] : [])]);
    if (vul) recht2(m, .046, -.3, -.101);
  }
  // Boeigording: schuin boeibord op de muurplaat, het beschot begint op de gording; de spruit staat met een pen in de trekbalk.
  function boeigording(m) {
    m.blok(0, .33, 0, 1, -.72, -.02, STEEN); m.profiel([[0, 0], [.1, 0], [.12, .02], [.18, .02], [.2, 0], [.31, 0], [.31, .11], [0, .11]].map(([x, z]) => [x, z - .02]), 0, 1); m.schuif(.15, .22, 0, () => { m.cilinder(.01, .72, STAAL, -.58); m.plaat([[-.035, -.035], [.035, -.035], [.035, .035], [-.035, .035]], .09, .097, STAAL); m.plaat(veelhoek(6, .02), .097, .115, STAAL); });
    m.profiel([[0, .09], [.056, .09], [.236, .27], [.208, .298]], 0, 1); const S = (a, b, z0, z1) => { const q = (u, w) => [.12 + (u - w) * Math.SQRT1_2, .21 + (u + w) * Math.SQRT1_2]; return [q(a, z0), q(b, z0), q(b, z1), q(a, z1)]; };
    m.profiel(S(.165, .265, -.165, 0), 0, 1); for (let i = 0; i < 6; i++) m.profiel(S(.11, .95, .001, .022), i / 6, (i + 1) / 6 - .003); for (const y of [.1, .5, .9]) m.profiel(S(.11, .95, .022, .036), y - .02, y + .02); for (const a of [.14, .5, .86]) m.profiel(S(a, a + .04, .036, .062), 0, 1);
    m.profiel([[.25, -.13], [.36, -.13], [.94, .45], [.83, .56], [.25, .1]].map(([x, z]) => [x, z]).slice(0, 4).concat([[.3, .03], [.25, -.02]]).filter((_, i) => i !== 5).concat([[.25, -.02]]), .46, .54); for (const y of [.39, .54]) m.profiel([[.16, -.27], [1, -.27], [1, -.02], [.11, -.02]], y, y + .07); boutje(m, .345, .39, -.075, 'y', .014);
  }
  // Tentdak: twee dubbele haanhouten kruisen op verschillende hoogte, de diagonale stuiten eronder tegen de makelaar; gezette strips met bouten.
  function haanhouten(m) {
    m.plaat(veelhoek(8, .13, PI / 8), -.3, .75, HOUT); const g = .12, b = .06, h = .16, R = 1.15; for (const s of [-1, 1]) { m.blok(-R, R, min(s * g, s * (g + b)), max(s * g, s * (g + b)), .12, .12 + h, HOUT); m.blok(min(s * g, s * (g + b)), max(s * g, s * (g + b)), -R, R, -.04, .12, HOUT); }
    for (let i = 0; i < 4; i++) { m.draai(PI / 4 + i * PI / 2, () => { for (const s of [-1, 1]) m.blok(.03 + g + b, R + .05, min(s * g * .6, s * (g * .6 + b)), max(s * g * .6, s * (g * .6 + b)), -.2, -.04, HOUT); });
      // strip langs de zijkant van twee naburige diagonalen, om de binnenhoek gezet
      m.draai(i * PI / 2, () => { const o = (g * .6 + b) * Math.SQRT2; for (const s of [-1, 1]) m.met(([u, v, z]) => [o + (u - v) * Math.SQRT1_2, s * (u + v) * Math.SQRT1_2, z], () => { m.blok(.0, .42, -.012, 0, -.155, -.085, STAAL); for (const u of [.16, .34]) m.met(([p, q, r]) => [u + p, -.012 - r, -.12 + q], () => { m.plaat(veelhoek(6, .018), 0, .014, STAAL); m.cilinder(.009, .024, STAAL); }); }); }); }
  }
  function voet(m, soort) { const h = PI / 4; m.blok(0, .33, 0, 1, -.7, 0, STEEN); m.blok(0, .3, 0, 1, 0, .1, HOUT); m.met(([x, y, z]) => [x, y, z], () => m.schuif(.14, .5, -.5, () => m.cilinder(.01, .66, STAAL))); m.blok(.11, .17, .47, .53, .1, .125, STAAL); const lijn = (a, b, z, d) => { const c = cos(h), s = sin(h), q = (u, w) => [u * c - w * s, u * s + w * c]; return [q(a, z), q(b, z), q(b, z + d), q(a, z + d)]; }; const o = soort === 'plaat' ? [-.02, .1] : [-.02, .3]; m.schuif(o[0], 0, o[1], () => { m.profiel(lijn(soort === 'plaat' ? -.12 : 0, 1, 0, .022), 0, 1); for (const a of [.2, .55, .9]) m.profiel(lijn(a, a + .04, .036, .024), 0, 1); for (const y of [.1, .5, .9]) m.profiel(lijn(.0, 1, .022, .014), y - .02, y + .02); }); if (soort === 'boei') m.profiel([[-.03, .1], [0, .1], [.09, .39], [.06, .39]], 0, 1); if (soort === 'gording') { m.profiel([[.12, .28], [.24, .16], [.34, .26], [.22, .38]].map(([x, z]) => [x + .03, z + .03]), 0, 1); m.profiel([[.2, .1], [.42, .1], [.42, .3], [.36, .3]], .4, .6); m.blok(.33, 1, .42, .58, -.2, 0, HOUT); } if (soort === 'plaat') m.blok(.33, .9, .42, .58, -.2, 0, HOUT); }
  function onder(m, sleutel) { const L = 5, a = L / 2; for (const x of [-a, a]) m.blok(x - .22, x + .22, -.5, 6.9, -1.8, 0, MUUR); for (const y of [0, 3.2, 6.4]) { m.balk([-a - .2, y, .12], [a + .2, y, .12], .16, .24); const t = sleutel ? .7 : .08; if (sleutel) m.balk([-t, y, -.1], [t, y, -.1], .16, .2); for (const s of [-1, 1]) m.balk([s * (a - .22), y, -1.35], [s * t, y, -.1], .16, .18); } }
  function makelaar(m, n, vol = false) { m.plaat(veelhoek(8, .11, PI / 8), -.25, vol ? .5 : .7, HOUT); for (let i = 0; i < n; i++) { const a = i * PI / n, z = i % 2 ? .1 : 0, d = .13, c = cos(a), s = sin(a); for (const k of [-1, 1]) m.balk([-1 * c - k * d * s, -1 * s + k * d * c, z + i * .001], [c - k * d * s, s + k * d * c, z + i * .001], .05, .1); if (!vol) for (const k of [-1, 1]) m.balk([k * .85 * c, k * .85 * s, z + .06], [k * .1 * c, k * .1 * s, .6], .08, .1); } }
  function nokschoor(m, h, n, d) { for (let k = 0; k < n; k++) for (const s of [-1, 1]) { const y = k * d + s * .9; if (y < -.5 || y > (n - 1) * d + .5) continue; m.balk([0, k * d + s * .06, h - .95], [0, y, h + .1], .09, .11); } }
  B.boek('wattjes-9', F);
})(typeof module === 'object' ? require('./kern.js') : window.boek3d);
