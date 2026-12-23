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
  // Nok- of hoekkeperdoorsnede, uitgetrokken langs y: lijst van [punten, materiaal, y0, y1].
  const strook = (m, delen, L = 1) => { for (const [p, mat = HOUT, y0 = 0, y1 = L] of delen) m.profiel(p, y0, y1, mat); };
  const rh = (x0, x1, z0, z1) => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];
  // Plaat langs de helling: van afstand a tot b onder hoek h, op hoogte z (loodrecht), dikte d.
  const hel = (h, a, b, z, d, k = 1, top = 0) => { const c = cos(h), s = sin(h), q = (u, w) => [k * u, top - abs(u) * s / c + w / c]; return [q(a, z), q(b, z), q(b, z + d), q(a, z + d)]; };
  // hoekkeper (dal = 1: kilkeper). lagen: beschot op sporen op keper.
  function keper(m, { h = PI / 6, dal = false, spoor = 0, keperH = .2, keperB = .09, ruiter = 0, klos = 0, gording = 0, goot = false, op = 0 } = {}) {
    const k = dal ? -1 : 1, b = .022, lijn = (a, e, z, d, s) => hel(h, a, e, z, d, s).map(([x, z2]) => [x, dal ? -z2 + 2 * 0 + (z * 2 + d) / cos(h) : z2]), delen = [];
    for (const s of [-1, 1]) { delen.push([lijn(0, .55, -b, b, s), HOUT]); if (spoor) for (const y of [.08, .62]) delen.push([lijn(op ? .001 : keperB / 2, .55, -b - spoor, spoor, s), HOUT, y, y + .07]); if (goot) delen.push([lijn(0, .16, .02, .006, s), LOOD]); }
    const top = dal ? b / cos(h) * 0 - b : -b - .005; delen.push([rh(-keperB / 2, keperB / 2, top - keperH - (dal ? .03 : 0), top - (dal ? .03 : .025)), HOUT]);
    if (gording) { const z = top - keperH - .025; delen.push([rh(-.55, .55, z - gording, z), HOUT, .3, .42]); }
    strook(m, delen); if (ruiter) m.blok(-.022, .022, 0, 1, 0, ruiter, HOUT); if (klos) for (const s of [-1, 1]) m.blok(s > 0 ? .022 : -.07, s > 0 ? .07 : -.022, 0, 1, -.01, .035, HOUT);
  }
  // Roevendak van zink op beschot.
  const roef = (m, { n = 3, a = .7, L = 1.6, kraal = true, hoogte = .05, open = false } = {}) => { m.blok(-.1, n * a + .1, 0, L, -.025, 0, HOUT); for (let i = 0; i <= n; i++) { const x = i * a; m.profiel([[x - .02, 0], [x + .02, 0], [x + .026, hoogte], [x - .026, hoogte]], 0, L, HOUT); m.blok(x - .032, x + .032, open ? .5 : 0, L, hoogte, hoogte + .005, LOOD); for (const s of [-1, 1]) m.blok(s > 0 ? x + .026 : x - .032, s > 0 ? x + .032 : x - .026, open ? .5 : 0, L, hoogte - .025, hoogte, LOOD); if (i < n) { m.blok(x + .024, x + a - .024, 0, L, .001, .005, LOOD); m.blok(x + .024, x + .028, 0, L, 0, hoogte - .005, LOOD); m.blok(x + a - .028, x + a - .024, 0, L, 0, hoogte - .005, LOOD); } } if (kraal) m.met(([x, y, z]) => [z, y - .015, x - .012], () => m.schuif(0, 0, -.1, () => m.cilinder(.014, n * a + .2, LOOD))); m.blok(-.1, n * a + .1, .03, .12, -.2, -.025, HOUT); };
  // Golfplaat op gordingen.
  const golf = (m, { B = 1.5, L = 2.2, p = .12, a = .03, h = .3, gord = [.3, 1.1, 1.9], mat = LOOD, rijen = 1 } = {}) => { const S = sin(h), C = cos(h), P = (x, l, z) => [x, l * C - z * S, l * S + z * C]; for (let r = 0; r < rijen; r++) { const l0 = r * L / rijen, l1 = (r + 1) * L / rijen + (r < rijen - 1 ? .15 : 0); m.lichaam((u, v, w) => P(u * B, lerp(l0, l1, v), a * sin(u * B / p * 2 * PI) + a + .006 * w + (1 - v) * r * .012 + (rijen - r) * .001), Math.round(B / p) * 10, 1, mat, 'v0 v1'); } m.met(([x, y, z]) => P(x, y, z), () => { for (const g of gord) m.blok(-.15, B + .15, g - .04, g + .04, -.16, 0, HOUT); }); };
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
    '023R-68': ['Nok op nokgording', V, 'y', m => nok(m, {})],
    '023R-69': ['Nok met nokruiter', V, 'y', m => nok(m, { ruiter: .14 })],
    '023R-70': ['Nokruiter met aangespijkerde latten', V, 'y', m => nok(m, { ruiter: .12, lat: true })],
    '023R-71': ['Beschot bevestigd op de muurplaat', V, 'y', m => voet(m, 'plaat')],
    '023R-72': ['Beschot bevestigd op binnenboeibord', V, 'y', m => voet(m, 'boei')],
    '023R-73': ['Beschot bevestigd op boeigording', V, 'y', m => voet(m, 'gording')],
    '024R-76': ['Goot op de muur, sporen op de muurplaat', V, 'y', m => { voet(m, 'plaat'); m.blok(-.42, -.02, 0, 1, .1, .125, HOUT); m.blok(-.445, -.42, 0, 1, .02, .27, HOUT); m.blok(-.42, -.02, 0, 1, .125, .13, LOOD); }],
    '024R-77': ['Sporen rustend op de nok, pasgezaagd tegen elkaar', V, 'y', m => nok(m, { sporen: true })],
    '025R-80': ['Spant van twee spruiten', V, 'y', m => spant(m, { makelaar: false, gord: [.5] })],
    '026R-83': ['Spant met makelaar en hanenbalk', V, 'y', m => spant(m, { trekplaat: .45 })],
    '027L-87': ['Spant met makelaar, blokkelen en schoren', V, 'y', m => spant(m, { trekplaat: .5, blokkeel: 1, h: 4.8, schoor: .78, L: 8 })],
    '028L-89': ['Hollands spant met makelaar en schoren', V, 'y', m => spant(m, { L: 11, h: 5.6, trekplaat: .48, blokkeel: 1, schoor: .75, gord: [.25, .5, .76] })],
    '028R-91': ['Hollands spant met doorgaande makelaar', V, 'y', m => spant(m, { L: 11, h: 5.6, trekplaat: .48, blokkeel: 1, schoor: .75, hang: true, gord: [.25, .5, .76] })],
    '029L-94': ['Hangkap', V, 'y', m => { spant(m, { L: 9, h: 2.6, hang: true, schoor: .6, gord: [.33, .66] }); }],
    '029R-93': ['Hollands spant voor grote overspanning', V, 'y', m => spant(m, { L: 13, h: 7, trekplaat: .5, blokkeel: 1, schoor: .75, gord: [.2, .4, .6, .8], n: 4 })],
    '031R-99': ['Balk ondersteund door twee schoren', V, 'y', m => onder(m, false)],
    '031R-100': ['Balk met schoren en sleutelstuk', V, 'y', m => onder(m, true)],
    '032R-104': ['Hoekkeper met gordingen', V, 'z', m => { m.balk([-1.2, -1.2, 0], [.4, .4, 1.1], .1, .2); m.balk([-.4, -.5, .43], [1, -.5, .43], .08, .16); m.balk([-.5, -.4, .43], [-.5, 1, .43], .08, .16); }],
    '032R-105': ['Hoekkeper met ruiter', V, 'y', m => keper(m, { ruiter: .1 })],
    '032R-106': ['Hoekkeper met ruiter en klossen', V, 'y', m => keper(m, { ruiter: .1, klos: 1 })],
    '032R-107': ['Hoekkeper met sporen', V, 'y', m => keper(m, { spoor: .1 })],
    '035R-119': ['Hoekkeper met sporen en ruiter op klossen', V, 'y', m => keper(m, { spoor: .1, ruiter: .1, klos: 1 })],
    '035R-121': ['Hoekkeper op gording', V, 'y', m => keper(m, { spoor: .1, ruiter: .1, gording: .18 })],
    '035R-123': ['Hoekkeper op makelaar en gordingen', V, 'z', m => { m.balk([-1.3, -1.3, 0], [.5, .5, 1.24], .1, .2); for (const k of [0, 1]) m.met(([x, y, z]) => k ? [y, x, z] : [x, y, z], () => { m.balk([-.6, -.7, .3], [1.1, -.7, .3], .08, .18); for (const x of [-.2, .35, .9]) m.balk([x, -1.4, .02], [x, min(x, .45) - .02, 1.3], .06, .08); }); }],
    '036L-125a': ['Dakstoel met wolfeind en hoekkepers', V, 'z', m => { const a = 3.5, h = 3.4, L = 8, P = (x, y, z) => [x, y, z]; for (const y of [-a, a]) m.blok(-.2, L, y - .11, y + .11, -.9, 0, MUUR); m.blok(-.22, 0, -a - .11, a + .11, -.9, 0, MUUR); for (const x of [a, a + 2.6]) { m.balk([x, -a, .1], [x, a, .1], .08, .2); m.balk([x, -a, .1], [x, 0, h], .1, .18); m.balk([x, a, .1], [x, 0, h], .1, .18); m.balk([x, 0, .1], [x, 0, h], .14, .14, { op: [0, 1, 0] }); } m.balk([0, -a, .15], [a, 0, h + .05], .1, .2); m.balk([0, a, .15], [a, 0, h + .05], .1, .2); m.balk([0, 0, .1], [a, 0, h], .1, .18); m.balk([a - .05, 0, h + .16], [L, 0, h + .16], .08, .2); for (const f of [.35, .68]) { const t = a * (1 - f), z = h * f + .22; m.balk([a * f, -t, z], [L, -t, z], .08, .16); m.balk([a * f, t, z], [L, t, z], .08, .16); m.balk([a * f, -t, z], [a * f, t, z], .08, .16); } }],
    '038L-129': ['Kilkeper', V, 'y', m => keper(m, { dal: true, goot: true })],
    '038L-130': ['Kilkeper met sporen', V, 'y', m => keper(m, { dal: true, spoor: .1, goot: true })],
    '038L-132': ['Kilkeper met kilgoot', V, 'y', m => keper(m, { dal: true, spoor: .1, goot: true, keperH: .14 })],
    '039L-138': ['Kilkeper op gording', V, 'y', m => keper(m, { dal: true, spoor: .1, goot: true, gording: .16 })],
    '041L-147': ['Voet van een kilkeper op de inwendige muurhoek', V, 'z', m => { m.blok(-1, 0, 0, .33, -.5, 0, STEEN); m.blok(-.33, 0, .33, 1.3, -.5, 0, STEEN); m.blok(-1, .02, .02, .22, 0, .08, HOUT); m.blok(-.2, .02, .22, 1.3, 0, .08, HOUT); m.balk([-.1, .1, .14], [-.8, .8, .95], .1, .18); }],
    '042R-153b': ['Makelaar met dubbele trekbalken in acht richtingen', V, 'z', m => makelaar(m, 4)],
    '042R-154': ['Makelaar met acht trekbalken', [30, 50], 'z', m => makelaar(m, 4, true)],
    '044R-156': ['Kap van een woonhuis met windverband', V, 'y', m => { spant(m, { L: 9, h: 4.6, trekplaat: .5, schoor: .75, n: 3 }); nokschoor(m, 4.6, 3, 3.2); }],
    '044R-157': ['Kap met zolder en nokschoren', V, 'y', m => { spant(m, { L: 9, h: 4.6, trekplaat: .55, blokkeel: 1, n: 4 }); nokschoor(m, 4.6, 4, 3.2); }],
    '046L-160': ['Kap met hanenbalk en blokkelen', V, 'y', m => { spant(m, { L: 10, h: 4.4, trekplaat: .55, blokkeel: 1, schoor: .8, n: 3 }); nokschoor(m, 4.4, 3, 3.2); }],
    '050L-162': ['Zinken roefbedekking', V, 'x', m => roef(m, { n: 1, open: true })],
    '050R-167': ['Roef met schuif en val', V, 'x', m => { roef(m, { n: 1, L: .8, open: true }); m.schuif(0, .8, .08, () => roef(m, { n: 1, L: .8, kraal: false })); }],
    '052L-176': ['Roefeind met kraal', V, 'x', m => roef(m, { n: 1, L: .6 })],
    '053R-188': ['Roevendak met vier schilden', V, 'z', m => { const L = 6, W = 4.4, h = 1.6, c = W / 2, u = [[0, 0, 0], [L, 0, 0], [L, W, 0], [0, W, 0]], a = [c, c, h], b = [L - c, c, h]; dak(m, [[u[0], u[1], b, a], [u[2], u[3], a, b], [u[1], u[2], b], [u[3], u[0], a]], null, { mat: LOOD }); for (let x = .4; x < L; x += .52) { const t = min(x, L - x, c), z = t * h / c; for (const s of [0, 1]) m.balk([x, s ? W : 0, .03], [x, s ? W - t : t, z + .03], .05, .05, { mat: LOOD }); } for (let y = .4; y < W; y += .52) { const t = min(y, W - y), z = t * h / c; m.balk([0, y, .03], [t, y, z + .03], .05, .05, { mat: LOOD }); m.balk([L, y, .03], [L - t, y, z + .03], .05, .05, { mat: LOOD }); } for (const [p, q] of [[u[0], a], [u[3], a], [u[1], b], [u[2], b], [a, b]]) m.balk([p[0], p[1], p[2] + .04], [q[0], q[1], q[2] + .04], .06, .06, { mat: LOOD }); }],
    '055R-205': ['Gegolfd plaatijzer met haken op gording', V, 'y', m => golf(m, { gord: [.4, 1.7] })],
    '056L-208': ['Golfplaten met overlap op houten gording', V, 'y', m => golf(m, { rijen: 2, gord: [.2, 1.12, 2] })],
  };
  const zadelRij = (m, L, W, zn) => { dak(m, [[[-O, 0, H], [L + O, 0, H], [L + O, W / 2, zn], [-O, W / 2, zn]], [[L + O, W, H], [-O, W, H], [-O, W / 2, zn], [L + O, W / 2, zn]]]); m.wand([0, 0], [0, W], 0, H, H, { top: [W / 2, zn - .16] }); m.wand([L, W], [L, 0], 0, H, H, { top: [W / 2, zn - .16] }); };
  function geknikt(m, hol) { const L = 7, W = 4.6, k = .9, h1 = H + .6, h = 5.6, c = W / 2; if (!hol) { const u = [[-.7, -.7], [L + .7, -.7], [L + .7, W + .7], [-.7, W + .7]].map(p => [...p, H - .2]), t = [[k - .3, k - .3], [L - k + .3, k - .3], [L - k + .3, W - k + .3], [k - .3, W - k + .3]].map(p => [...p, h1 + .2]), a = [c, c, h], b = [L - c, c, h]; dak(m, u.map((p, i) => [p, u[(i + 1) % 4], t[(i + 1) % 4], t[i]]), recht(L, W)); dak(m, [[t[0], t[1], b, a], [t[1], t[2], b], [t[2], t[3], a, b], [t[3], t[0], a]]); return; }
    recht(L, W).forEach((p, i, r) => m.wand(p, r[(i + 1) % 4], 0, H, H)); const f = t => t < .35 ? .19 * (t / .35) ** 1.6 : .19 + (t - .35) / .65 * .81, z = t => H - .2 + f(t) * (h - H + .2); for (const [a, b, c2, d] of [[[-.7, -.7], [L + .7, -.7], [L - c, c], [c, c]], [[L + .7, -.7], [L + .7, W + .7], [L - c, c], [L - c, c]], [[L + .7, W + .7], [-.7, W + .7], [c, c], [L - c, c]], [[-.7, W + .7], [-.7, -.7], [c, c], [c, c]]]) m.lichaam((u, v, w) => { const t = v * .9995; return [lerp(lerp(a[0], b[0], u), lerp(d[0], c2[0], u), t), lerp(lerp(a[1], b[1], u), lerp(d[1], c2[1], u), t), z(t) - .12 * w]; }, 1, 18, PAN, 'u0 u1 v0'); }
  function mansarde(m, L, W, nok) { const k = .9, h1 = 4.6, h = 5.7, cx = L / 2, cy = W / 2, u = [[-.25, -.25], [L + .25, -.25], [L + .25, W + .25], [-.25, W + .25]].map(p => [...p, H - .1]), t = [[k, k], [L - k, k], [L - k, W - k], [k, W - k]].map(p => [...p, h1]), a = [cx - nok, cy, h], b = [cx + nok, cy, h]; dak(m, u.map((p, i) => [p, u[(i + 1) % 4], t[(i + 1) % 4], t[i]]), recht(L, W)); dak(m, nok ? [[t[0], t[1], b, a], [t[1], t[2], b], [t[2], t[3], a, b], [t[3], t[0], a]] : t.map((p, i) => [p, t[(i + 1) % 4], a])); }
  function plat(m, vier) { const L = 7, W = 5, k = 1.5, h = 4.5, u = [[-O, -O], [L + O, -O], [L + O, W + O], [-O, W + O]].map(p => [...p, H - .1]), i0 = vier ? k : -O, i1 = vier ? L - k : L + O, t = [[i0, k], [i1, k], [i1, W - k], [i0, W - k]].map(p => [...p, h]); dak(m, [[u[0], u[1], t[1], t[0]], [u[2], u[3], t[3], t[2]], ...(vier ? [[u[1], u[2], t[2], t[1]], [u[3], u[0], t[0], t[3]]] : [])]); m.plaat(t.map(p => [p[0], p[1]]), h - .08, h + .02, LOOD); recht(L, W).forEach((p, i, r) => { const q = r[(i + 1) % 4]; if (vier || i % 2 === 0) m.wand(p, q, 0, H, H); else { m.wand(p, q, 0, H, H); m.prisma([[0, H], [W, H], [W - k, h - .16], [k, h - .16]], (s, z, w) => [p[0] + (i === 1 ? -1 : 1) * .22 * w, i === 1 ? s : W - s, z], MUUR); } }); }
  function schel(m, n) { const p = [[0, 0], [8, 0], [8, 4.2], [0, 6.4]], a = [2.6, n > 1 ? 2.7 : 2.45, 5], b = [5.8, n > 1 ? 2.3 : 2.45, 5], u = [[-O, -O], [8 + O, -O], [8 + O, 4.2 + O], [-O, 6.4 + O]].map(q => [...q, H - .1]); p.forEach((q, i) => m.wand(q, p[(i + 1) % 4], 0, H, H)); m.dakvlak([u[1], u[2], b], {}); m.dakvlak([u[3], u[0], a], {}); scheluw(m, u[2], u[3], a, b); if (n > 1) scheluw(m, u[0], u[1], b, a); else scheluw(m, u[0], u[1], b, a); }
  function zaag(m, sch) { const n = 4, w = 2.4, L = 6, hz = 4; for (let i = 0; i < n; i++) { const x = i * w; m.lichaam((u, v, t) => [lerp(x, x + w - sch, u), lerp(-O, L + O, v), lerp(H, hz, u) - .12 * t], 1, 1, PAN); m.lichaam((u, v, t) => [lerp(x + w - sch, x + w, u) - .03 * t, lerp(0, L, v), lerp(hz - .1, H, u)], 1, 1, GLAS); for (let y = 0; y <= L; y += .75) m.balk([x + w - sch, y, hz - .06], [x + w, y, H + .02], .04, .05, { op: [1, 0, 0] }); for (const y of [0, L - .22]) m.prisma([[x, 0], [x + w, 0], [x + w, H], [x + w - sch - .001, hz - .14], [x, H - .13]], (a, z, t) => [a, y + .22 * t, z], MUUR); } m.blok(-.22, 0, 0, L, 0, H - .13, MUUR); m.blok(n * w, n * w + .22, 0, L, 0, H, MUUR); }
  function beschot(m, vast) { const P = (bouw) => m.met(([x, y, z]) => [x, y * cos(.6) - z * sin(.6), y * sin(.6) + z * cos(.6)], bouw); P(() => { for (let i = 0; i < 7; i++) m.blok(i * .18 + .002, (i + 1) * .18 - .002, 0, 1.2, 0, .022, HOUT); if (vast) for (let i = 0; i < 4; i++) m.blok(i * .36 - .02, i * .36 + .03, 0, 1.2, .022, .036, HOUT); else for (const x of [.09, .45, .81, 1.17]) m.blok(x - .02, x + .02, 0, 1.2, .022, .036, HOUT); for (const y of [.12, .45, .78, 1.1]) m.blok(-.05, 1.31, y, y + .04, .036, .06, HOUT); for (const y of [.25, 1]) m.blok(-.1, 1.36, y - .04, y + .04, -.18, 0, HOUT); }); }
  function nok(m, { ruiter = 0, lat = false, sporen = false } = {}) { const h = PI / 4, d = .1; const delen = []; for (const s of [-1, 1]) { delen.push([hel(h, 0, .6, -.022, .022, s)]); if (sporen) for (const y of [.1, .7]) delen.push([hel(h, 0, .6, -.022 - d, d, s), HOUT, y, y + .07]); else delen.push([hel(h, .09, .62, -.22, .16, s), HOUT, .4, .5]); } const z = sporen ? -(.022 + d) / cos(h) - .02 : -.06; delen.push([rh(-.045, .045, z - .2, z), HOUT]); if (!sporen) delen.push([rh(-.07, .07, z - .75, z - .2), HOUT, .39, .51]); strook(m, delen); if (ruiter) m.blok(-.02, .02, 0, 1, -.02, ruiter, HOUT); if (lat) for (const s of [-1, 1]) m.blok(s > 0 ? .02 : -.05, s > 0 ? .05 : -.02, 0, 1, .0, .04, HOUT); }
  function voet(m, soort) { const h = PI / 4; m.blok(0, .33, 0, 1, -.7, 0, STEEN); m.blok(0, .3, 0, 1, 0, .1, HOUT); m.met(([x, y, z]) => [x, y, z], () => m.schuif(.14, .5, -.5, () => m.cilinder(.01, .66, STAAL))); m.blok(.11, .17, .47, .53, .1, .125, STAAL); const lijn = (a, b, z, d) => { const c = cos(h), s = sin(h), q = (u, w) => [u * c - w * s, u * s + w * c]; return [q(a, z), q(b, z), q(b, z + d), q(a, z + d)]; }; const o = soort === 'plaat' ? [-.02, .1] : [-.02, .3]; m.schuif(o[0], 0, o[1], () => { m.profiel(lijn(soort === 'plaat' ? -.12 : 0, 1, 0, .022), 0, 1); for (const a of [.2, .55, .9]) m.profiel(lijn(a, a + .04, .036, .024), 0, 1); for (const y of [.1, .5, .9]) m.profiel(lijn(.0, 1, .022, .014), y - .02, y + .02); }); if (soort === 'boei') m.profiel([[-.03, .1], [0, .1], [.09, .39], [.06, .39]], 0, 1); if (soort === 'gording') { m.profiel([[.12, .28], [.24, .16], [.34, .26], [.22, .38]].map(([x, z]) => [x + .03, z + .03]), 0, 1); m.profiel([[.2, .1], [.42, .1], [.42, .3], [.36, .3]], .4, .6); m.blok(.33, 1, .42, .58, -.2, 0, HOUT); } if (soort === 'plaat') m.blok(.33, .9, .42, .58, -.2, 0, HOUT); }
  function onder(m, sleutel) { const L = 5, a = L / 2; for (const x of [-a, a]) m.blok(x - .22, x + .22, -.5, 6.9, -1.8, 0, MUUR); for (const y of [0, 3.2, 6.4]) { m.balk([-a - .2, y, .12], [a + .2, y, .12], .16, .24); const t = sleutel ? .7 : .08; if (sleutel) m.balk([-t, y, -.1], [t, y, -.1], .16, .2); for (const s of [-1, 1]) m.balk([s * (a - .22), y, -1.35], [s * t, y, -.1], .16, .18); } }
  function makelaar(m, n, vol = false) { m.plaat(veelhoek(8, .11, PI / 8), -.25, vol ? .5 : .7, HOUT); for (let i = 0; i < n; i++) { const a = i * PI / n, z = i % 2 ? .1 : 0, d = .13, c = cos(a), s = sin(a); for (const k of [-1, 1]) m.balk([-1 * c - k * d * s, -1 * s + k * d * c, z + i * .001], [c - k * d * s, s + k * d * c, z + i * .001], .05, .1); if (!vol) for (const k of [-1, 1]) m.balk([k * .85 * c, k * .85 * s, z + .06], [k * .1 * c, k * .1 * s, .6], .08, .1); } }
  function nokschoor(m, h, n, d) { for (let k = 0; k < n; k++) for (const s of [-1, 1]) { const y = k * d + s * .9; if (y < -.5 || y > (n - 1) * d + .5) continue; m.balk([0, k * d + s * .06, h - .95], [0, y, h + .1], .09, .11); } }
  B.boek('wattjes-9', F);
})(typeof module === 'object' ? require('./kern.js') : window.boek3d);
