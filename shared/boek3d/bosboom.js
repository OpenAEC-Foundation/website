// 3D-modellen bij Simon Bosboom, Cort onderwys vande vyf colommen (1694).
(function (B, K) {
  'use strict';
  const { PI, sin, cos, sqrt, hypot, max } = Math;
  const { lerp, STEEN, RIB, MUUR, HOUT, GLAS, LEI, LOOD, GROND } = B.h;
  const { prof, lijst, zuil, voetstuk, hoofdgestel, fronton, boogmuur, omlijsting, deur, voluut, LEEST } = K;
  const F = {}, V = [28, 12];
  const klein = (m, f, bouw) => m.met(p => p.map(v => v * f), bouw);
  const orde = { t: 'toscaans', d: 'dorisch', i: 'ionisch', r: 'romeins', k: 'korinthisch' }, naam = { t: 'Toscaanse', d: 'Dorische', i: 'Ionische', r: 'Romeinse', k: 'Korinthische' };

  // De hele orde: voetstuk, zuil en een stuk hoofdgestel.
  for (const [id, o] of [['009R', 't'], ['016R', 'd'], ['021R', 'i'], ['031R', 'r'], ['036R', 'k']]) F[id] = [naam[o] + ' orde, geheel', V, 'x', m => klein(m, .5, () => {
    const z = voetstuk(m, orde[o]), t = zuil(m, orde[o], 0, 0, z, { groef: o !== 't' }), r = LEEST[orde[o]].top / 2; hoofdgestel(m, orde[o], [-r, r, -r, r], t);
  })];
  // Voetstuk met de voet van de zuil.
  for (const [id, o, p] of [['010R', 't'], ['022R', 'i'], ['032R', 'r'], ['037R', 'k', 1]]) F[id] = [naam[o] + ' voetstuk en zuilvoet', [30, 18], 'x', m => klein(m, .5, () => {
    const z = voetstuk(m, orde[o], 0, 0, 0, { paneel: p }); m.schuif(0, 0, z, () => { const a = K.voet(m, orde[o]); K.schacht(m, a, a + 1.3, 1, o === 't' ? 0 : 24); });
  })];
  // Kapiteel met hoofdgestel; de zijde rechts loopt door langs de gevel.
  for (const [id, o] of [['017R', 'd'], ['023R', 'i'], ['033R', 'r'], ['038R', 'k']]) F[id] = [naam[o] + ' kapiteel en hoofdgestel', [38, -4], 'x', m => klein(m, .5, () => {
    const L = LEEST[orde[o]], r = L.top / 2, h = 1.6; K.schacht(m, -h, 0, L.top, L.groef); const t = K.kapiteel(m, orde[o], 0); hoofdgestel(m, orde[o], [-r, 3.4, -r, r], t, { vrij: [1, 0, 1, 1] });
  })];
  // Deuren.
  F['011R'] = ['Toscaanse deur', V, 'x', m => { omlijsting(m, 1.6, 3.2, 0, [[.1, .04], [.16, .08], [.05, .12]]); deur(m, 1.6, 3.2, .1, [1.4, 1]); m.blok(-1.11, 1.11, -.06, .25, 3.51, 3.8, RIB); lijst(m, [-1.11, 1.11, -.06, .25], 3.8, prof([['o', .08, .07], ['r', .03, .02], ['r', .1, .12], ['k', .1, .1], ['r', .03, .01]]), [1, 1, 1, 0]); }];
  F['019R'] = ['Dorische deur met fronton', V, 'x', m => { omlijsting(m, 1.5, 3, 0, [[.1, .04], [.12, .08], [.05, .12]], .12); deur(m, 1.5, 3, .1, [1.1, 1.1, .8]); m.blok(-1.05, 1.05, -.06, .25, 3.27, 3.5, RIB); const z = lijst(m, [-1.05, 1.05, -.06, .25], 3.5, prof([['o', .08, .07], ['r', .09, .12], ['k', .07, .07], ['r', .03, .01]]), [1, 1, 1, 0]); fronton(m, -1.32, 1.32, -.33, .25, z, { hoog: .5, uit: .2, dik: .16 }); }];
  F['029R'] = ['Ionische deur met rond fronton en consoles', V, 'x', m => { omlijsting(m, 1.5, 3.1, 0, [[.1, .04], [.12, .08], [.05, .12]]); m.blok(-1.04, 1.04, -.06, .25, 3.37, 3.62, RIB); for (const s of [-1, 1]) { m.blok(s * 1.02, s * 1.24, -.04, .25, 0, 3.62, RIB); K.console(m, s * 1.13, .18, -.04, 2.95, .67, .24); } const z = lijst(m, [-1.24, 1.24, -.28, .25], 3.62, prof([['o', .07, .06], ['r', .09, .1], ['k', .07, .06], ['r', .03, .01]]), [1, 1, 1, 0]); fronton(m, -1.47, 1.47, -.51, .25, z, { hoog: .56, uit: .32, dik: .17, soort: 'rond' }); }];
  F['034R'] = ['Romeinse deur met consoles', V, 'x', m => { omlijsting(m, 1.5, 3.1, 0, [[.09, .03], [.11, .07], [.05, .12]], .1); m.blok(-1.2, 1.2, -.06, .25, 3.35, 3.65, RIB); for (const s of [-1, 1]) { m.blok(s * 1, s * 1.2, -.04, .25, 0, 3.65, RIB); K.console(m, s * 1.1, .17, -.04, 2.9, .75, .24); } let z = lijst(m, [-1.2, 1.2, -.28, .25], 3.65, prof([['o', .06, .05]]), [1, 1, 1, 0]); for (let i = 0; i < 21; i++) m.blok(-1.24 + i * .12, -1.17 + i * .12, -.4, -.28, z, z + .08, RIB); lijst(m, [-1.2, 1.2, -.28, .25], z, prof([['r', .08, .05], ['r', .09, .12], ['o', .08, .07], ['r', .03, .01]]), [1, 1, 1, 0]); }];
  F['041R'] = ['Korinthische deur met hangende consoles', V, 'x', m => { omlijsting(m, 1.6, 3.4, 0, [[.08, .03], [.1, .06], [.1, .09], [.05, .14]], .12); m.blok(-1.34, 1.34, -.06, .25, 3.73, 3.98, RIB); for (const s of [-1, 1]) { m.blok(s * 1.13, s * 1.34, -.04, .25, 0, 3.98, RIB); K.console(m, s * 1.235, .18, -.04, 2.95, 1.03, .28); } lijst(m, [-1.34, 1.34, -.32, .25], 3.98, prof([['o', .07, .06], ['r', .1, .12], ['r', .03, .02], ['o', .1, .09], ['r', .03, .01]]), [1, 1, 1, 0]); }];
  F['040R'] = ['Console van de Korinthische deur', [58, 6], 'x', m => { m.blok(-.5, 1.1, 0, .25, -.3, 1.45, RIB); K.console(m, 0, .3, 0, 0, 1.15, .42); for (const [a, e] of [[.32, .04], [.45, .08], [.6, .13]]) m.profiel([[a, -.3], [1.1, -.3], [1.1, 1.05 - a * .3], [a, 1.05 - a * .3]].map(([x, z]) => [x, z]), -e, 0, RIB); lijst(m, [-.5, 1.1, -.44, .25], 1.15, prof([['o', .07, .06], ['r', .1, .1], ['r', .03, .02], ['o', .1, .09], ['r', .03, .01]]), [1, 0, 1, 0]); }];
  // Poorten met zuilen; rechtsonder in de plaat staat de plattegrond.
  const poort = (o, front) => m => klein(m, .5, () => {
    const L = LEEST[orde[o]], r = L.top / 2, c = 3.05, H = .7 + L.H; boogmuur(m, 2.15, H - 3.1, H, c + 1.15, .5, 1.7);
    for (const s of [-1, 1]) { lijst(m, [s * c - (.75), s * c + .75, -.72, 1.7], 0, prof([['r', .62], ['h', .08, -.04]])); zuil(m, orde[o], s * c, 0, .7); m.blok(s * c - .38, s * c + .38, .3, .5, .7, H, RIB); }
    const e = hoofdgestel(m, orde[o], [-c - r - .1, c + r + .1, -r, 1.7], H, { vrij: [1, 1, 1, 0] }), x = c + r + .1 + e.uit;
    if (front) fronton(m, -x, x, -r - e.uit, 1.7, e.z, { uit: e.uit * .85, dik: .55 });
  });
  for (const [id, o, f] of [['013R', 't', 1], ['020R', 'd', 1], ['030R', 'i'], ['035R', 'r'], ['042R', 'k']]) F[id] = [naam[o] + ' poort' + (f ? ' met fronton' : ''), V, 'x', poort(o, f)];
  // Schoorsteenmantels met schildering.
  const mantel = zuilen => m => {
    m.blok(-1.75, 1.75, .3, .9, 0, 5.2, MUUR); for (const s of [-1, 1]) m.blok(s * 1.05, s * 1.75, -.25, .3, 0, 2.35, RIB); m.blok(-1.05, 1.05, .26, .3, 0, 2.35, STEEN);
    if (zuilen) for (const s of [-1, 1]) klein(m, .285, () => zuil(m, 'dorisch', s * 5.05, -1.6, 0)); else for (const s of [-1, 1]) m.blok(s * .92, s * 1.05, -.3, .3, 0, 2.35, RIB);
    const y = zuilen ? -.62 : -.3; let z = lijst(m, [-1.75, 1.75, y, .3], 2.3, prof([['r', .2], ['r', .06, .04], ['r', .3, -.02], ['o', .1, .1], ['r', .06, .08], ['k', .08, .07], ['r', .03, .01]]), [1, 1, 1, 0]);
    m.blok(-1.6, 1.6, -.05, .3, z, 4.95, RIB); m.blok(-1.3, 1.3, -.07, -.05, z + .3, 4.7, HOUT); for (const [a, e] of [[0, .16], [.09, .1]]) { const X = 1.42 - a, b = z + .18 + a, t = 4.82 - a; for (const s of [-1, 1]) m.blok(s * X, s * (X - .09), -.05 - e, 0, b, t, HOUT); m.blok(-X, X, -.05 - e, 0, b, b + .09, HOUT); m.blok(-X, X, -.05 - e, 0, t - .09, t, HOUT); }
    lijst(m, [-1.6, 1.6, -.05, .3], 4.95, prof([['o', .1, .08], ['r', .08, .1], ['k', .1, .09], ['r', .03, .01]]), [1, 1, 1, 0]);
  };
  F['014R'] = ['Schoorsteenmantel met schildering', V, 'x', mantel(0)]; F['015R'] = ['Schoorsteenmantel op zuilen', V, 'x', mantel(1)];
  F['012R'] = ['Recht en rond fronton', [28, 14], 'x', m => { const P = prof([['o', .08, .07], ['r', .12, .12], ['r', .03, .02]]); lijst(m, [-2, 2, 0, .6], 0, P, [1, 1, 1, 0]); fronton(m, -2.21, 2.21, -.21, .6, P.h, { hoog: .82, uit: .25, dik: .2 }); m.schuif(5.6, 0, 0, () => { lijst(m, [-2, 2, 0, .6], 0, P, [1, 1, 1, 0]); fronton(m, -2.21, 2.21, -.21, .6, P.h, { hoog: .92, uit: .25, dik: .2, soort: 'rond' }); }); }];
  // De Ionische krul.
  F['024L'] = ['Krul van het Ionische kapiteel', [22, 10], 'y', m => voluut(m, 0, 0, 1, 0, .35, -1, { slag: 3 })]; F['024R'] = ['Krul van het Ionische kapiteel, grote maat', [22, 10], 'y', m => voluut(m, 0, 0, 1.4, 0, .5, 1, { slag: 3 })];
  F['026R'] = ['Ionisch kapiteel, voorzijde', [12, 8], 'y', m => { K.schacht(m, -.9, 0, .83, 24); K.kapiteel(m, 'ionisch', 0); }]; F['027R'] = ['Ionisch kapiteel, zijkant', [72, 10], 'x', m => { K.schacht(m, -.9, 0, .83, 0); K.kapiteel(m, 'ionisch', 0); }];
  // Lijsten van voetstuk, impost en deur, op ware vorm.
  const lijsten = (...s) => [[32, 12], 'x', m => s.forEach((d, i) => { const P = prof(d); m.schuif(0, 0, (s.length - 1 - i) * 1.05, () => { m.blok(0, 1.1, 0, .5, -.3, 0, RIB); lijst(m, [0, 1.1, 0, .5], 0, P, [1, 0, 1, 0]); m.blok(0, 1.1, 0, .5, P.h, P.h + .04, RIB); }); })];
  F['018R'] = ['Dorische lijsten', ...lijsten([['r', .06, .03], ['o', .1, .08], ['r', .12, .14], ['k', .1, .09], ['r', .04, .01]], [['r', .1, .03], ['h', .08, .07], ['r', .12, .1], ['o', .08, .06], ['r', .03, .01]], [['t', .05, .03], ['r', .12, .02], ['k', .1, .08], ['r', .1, .04]])];
  F['028R'] = ['Ionische lijsten', ...lijsten([['t', .3, .09], ['o', .08, .06], ['r', .1, .12], ['o', .1, .09], ['r', .03, .01]], [['r', .1, .03], ['r', .1, .03], ['k', .08, .07], ['r', .1, .06], ['o', .07, .06], ['r', .03, .01]], [['r', .1, .03], ['h', .1, .08], ['r', .12, .03], ['r', .03, .02]])];
  F['039R'] = ['Korinthische lijsten', ...lijsten([['o', .08, .06], ['r', .1, .05], ['k', .06, .05], ['r', .12, .13], ['o', .11, .1], ['r', .03, .01]], [['r', .1, .03], ['t', .03, .015], ['r', .12, .03], ['k', .08, .07], ['r', .1, .06], ['o', .07, .06], ['r', .03, .01]], [['t', .05, .03], ['h', .1, .08], ['r', .12, .03], ['o', .06, .05], ['r', .03, .01]])];
  // Verstek op een schuine hoek: dezelfde lijst om een hoek van 135 graden.
  const verstek = P => m => { for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i]; if (b[1] - a[1] < 1e-6) continue; const t = Math.tan(PI / 8); for (const k of [0, 1]) m.lichaam((u, v, w) => { const e = lerp(a[0], b[0], v), z = lerp(a[1], b[1], v), d = e * w - .5 * (1 - w), y = -d, x = lerp(-d * t, 1.8, u); if (!k) return [x, y, z]; const X = -x; return [X * cos(PI / 4) - y * sin(PI / 4), y * cos(PI / 4) - X * sin(PI / 4), z]; }, 1, 1, RIB, 'u0 v1'); } };
  F['043R'] = ['Kroonlijst om een schuine hoek', [20, 10], 'x', verstek(prof([['r', .5], ['r', .04, .04], ['r', .3, -.02], ['o', .1, .08], ['r', .03, .02], ['r', .16, .28], ['o', .14, .12], ['r', .04, .01]]))];
  F['044R'] = ['Voetlijst om een schuine hoek', [20, 14], 'x', verstek(prof([['r', .5, .3], ['r', .1, .06], ['o', .12, -.08], ['h', .1, -.12], ['r', .25, 0], ['t', .16, .09], ['s', .1, .04], ['t', .1, .06], ['r', .04, -.05], ['r', .3, -.04]]))];
  // De achtkante kerk.
  const R = 11, a8 = i => PI / 8 + i * PI / 4, pt = (r, i) => [r * cos(a8(i)), r * sin(a8(i))];
  const wanden = (m, H, kap) => {
    m.rond(8, 0, i => { const A = R * cos(PI / 8), T = A * Math.tan(PI / 8), rr = 1.75, zi = 5.8, q = B.h.boog(rr); const h = H;
      m.schuif(A - 1, 0, 0, () => { if (h > zi + rr) { m.boogmuur(0, 1, (s, d) => { const [y, z] = q(s, d); return [y, z + zi]; }, h, T, MUUR); for (const s of [-1, 1]) m.blok(0, 1, s * rr, s * T, 0, zi, MUUR); m.blok(0, 1, -rr, rr, 0, 1.6, MUUR); m.blok(.45, .5, -rr, rr, 1.6, zi, GLAS); m.lichaam((u, v, w) => [.45 + .05 * w, rr * cos(PI * u) * v, zi + rr * sin(PI * u) * v], 24, 1, GLAS, ''); for (const y of [-.9, 0, .9]) m.blok(.38, .56, y - .06, y + .06, 1.6, zi + sqrt(rr * rr - y * y), RIB); }
        else { for (const s of [-1, 1]) m.blok(0, 1, s * rr, s * T, 0, h, MUUR); m.blok(0, 1, -rr, rr, 0, 1.6, MUUR); } }); });
    m.rond(8, PI / 8, () => { m.blok(R - 1.2, R + .5, -.9, .9, 0, H, RIB); });
  };
  const zuilen4 = (m, H) => { for (const [x, y] of [[4.6, 0], [0, 4.6], [-4.6, 0], [0, -4.6]]) klein(m, 1, () => m.schuif(x, y, 0, () => m.met(p => p.map(v => v * .95), () => H ? K.schacht(m, 0, H / .95, 1, 0) : zuil(m, 'dorisch')))); };
  F['045R'] = ['Plattegrond van de achtkante kerk, muren tot 3 m', [20, 42], 'z', m => { m.plaat([...Array(8)].map((_, i) => pt(R + .8, i)), -.3, 0, RIB); wanden(m, 3); zuilen4(m, 3); m.schuif(6.6, 6.6, 0, () => m.draaiwerk([[.4, 0], [.4, .9], [1, 1.1], [1, 2.1], [1.08, 2.2]], { n: 8, mat: HOUT })); }];
  const kerk = (m, dak = true) => {
    const H = 10.2; m.plaat([...Array(8)].map((_, i) => pt(R + .9, i)), -.4, 0, RIB); wanden(m, H);
    const om = (r, z, P, mat = RIB) => { for (let k = 1; k < P.length; k++) { const a = P[k - 1], b = P[k]; if (b[1] - a[1] < 1e-6) continue; m.rond(8, 0, () => { const t = Math.tan(PI / 8), A = r * cos(PI / 8); m.lichaam((u, v, w) => { const x = lerp(A - 1.2, A + lerp(a[0], b[0], v), w); return [x, x * t * (2 * u - 1), z + lerp(a[1], b[1], v)]; }, 1, 1, mat, 'u0 u1 v1'); }); } return z + P.h; };
    let z = om(R, H, prof([['r', .5, .1], ['r', .1, .1], ['r', .6, -.1], ['o', .25, .2], ['r', .2, .5], ['k', .25, .2], ['r', .08, .03]]));
    if (dak) m.rond(8, 0, () => { const t = Math.tan(PI / 8); m.lichaam((u, v, w) => { const r = lerp(R * cos(PI / 8) + .3, 2.3, 1 - cos(v * PI / 2) ** .8) - .3 * (1 - w), x = max(.5, r); return [x, x * t * (2 * u - 1), z + 6.4 * sin(v * PI / 2) - .25 * (1 - w)]; }, 1, 16, LEI, 'u0 u1'); });
    z += 6.2; if (!dak) return; z = om(2.7, z, prof([['r', .7, .1], ['o', .2, .15], ['r', .1, .05]]));
    m.rond(8, PI / 8, () => m.blok(1.75, 2.25, -.22, .22, z, z + 3.6, RIB)); m.rond(8, 0, () => { m.schuif(1.7, 0, z, () => { const q = B.h.boog(.55); m.boogmuur(0, .3, (s, d) => { const [y, h] = q(s, d); return [y, h + 2.5]; }, 3.6, .8, RIB); }); });
    z = om(2.3, z + 3.6, prof([['r', .2, .05], ['o', .2, .2], ['r', .12, .12]])); m.draaiwerk([...Array(17)].map((_, i) => { const t = i / 16; return [2.15 * cos(t * PI / 2) ** .7 * (1 + .12 * sin(PI * t)) + .12, z + 2.4 * t]; }), { mat: LOOD, n: 8 }); z += 2.4;
    m.draaiwerk([[.2, z], [.12, z + .5], [.12, z + .7]], { mat: LOOD }); m.draaiwerk([...Array(13)].map((_, i) => [.4 * sin(PI * i / 12) + .02, z + .7 + .4 * (1 - cos(PI * i / 12))]), { mat: LOOD }); m.cilinder(.05, 3, LOOD, z + 1.5); m.blok(-.6, .6, -.04, .04, z + 3.4, z + 3.5, LOOD);
  };
  F['046R'] = ['Achtkante kerk, blik naar binnen', [18, 14], 'y', m => { kerk(m); zuilen4(m); for (const s of [-1, 1]) { m.met(([x, y, z]) => [(x - y) / sqrt(2), (x + y) / sqrt(2), z], () => { m.blok(-3.7, 3.7, s * 3.25 - .35, s * 3.25 + .35, 7.6, 8.6, RIB); m.blok(s * 3.25 - .35, s * 3.25 + .35, -3.7, 3.7, 7.6, 8.6, RIB); }); } }, .56];
  F['047R'] = ['Achtkante kerk met koepeldak en lantaarn', [22, 10], 'x', m => kerk(m)];
  // Kappen.
  F['048R'] = ['Achtkante torenkap van hout', [24, 16], 'x', m => {
    const r = 3, h = 5; m.rond(8, PI / 8, () => { m.balk([r, 0, 0], [.1, 0, h], .16, .2); m.balk([0, 0, .1], [r, 0, .1], .16, .2); m.balk([r * .55, 0, .2], [r * .72, 0, h * .28], .12, .12); m.balk([0, 0, 1.2], [r * .56, 0, h * .44 - .1], .12, .14); });
    m.rond(8, 0, () => { const p = k => { const A = k * cos(PI / 8), T = k * sin(PI / 8); return [A, T]; }; for (const [k, z] of [[r, 0], [r * .56, h * .44], [r * .25, h * .75]]) { const [A, T] = p(k); m.balk([A, -T, z], [A, T, z], .14, .16); } }); m.blok(-.14, .14, -.14, .14, 0, h + .9, HOUT); }];
  F['049R'] = ['Kruisdak met kilkepers', [30, 32], 'x', m => { const a = 2, L = 5, h = 2.4; for (let i = 0; i < 4; i++) m.draai(i * PI / 2, () => { for (const s of [-1, 1]) m.dakvlak(s > 0 ? [[L, a, 0], [a, a, 0], [0, 0, h], [L, 0, h]] : [[a, -a, 0], [L, -a, 0], [L, 0, h], [0, 0, h]], { mat: LEI }); m.wand([L - .05, -a], [L - .05, a], -2.2, 0, 0, { top: [a, h - .12] }); for (const s of [-1, 1]) m.blok(a, L, s * a, s * (a - .25), -2.2, -.1, MUUR); }); }];
  F['051R'] = ['Bol op een voetstuk', [28, 14], 'x', m => { const z = voetstuk(m, 'dorisch', 0, 0, 0, { h: 1.6 }); let q = lijst(m, [-.6, .6, -.6, .6], z, prof([['r', .12], ['h', .1, -.2]])); m.draaiwerk([[.4, q], [.28, q + .14], [.26, q + .2]]); q += .2; m.draaiwerk([...Array(25)].map((_, i) => { const t = .06 + .94 * i / 24; return [.72 * sin(PI * t) + .001, q - .025 + .72 * (1 - cos(PI * t))]; })); }];
  B.boek('bosboom', F);
})(typeof module === 'object' ? require('./kern.js') : window.boek3d, (typeof module === 'object' ? require('./klassiek.js') : 0, (typeof module === 'object' ? require('./kern.js') : window.boek3d).klassiek));
