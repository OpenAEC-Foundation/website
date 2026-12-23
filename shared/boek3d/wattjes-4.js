// 3D-modellen bij Wattjes deel IV: houtverbindingen, meestal uit elkaar geschoven zodat pen en gat te zien zijn.
(function (B) {
  'use strict';
  const { PI, sin, cos, tan, hypot } = Math, { HOUT, STAAL, MUUR, STEEN, GLAS } = B.h;
  const b = .1, d = b / 3;                                                             // houtzwaarte en pendikte

  const pin = (m, p, q, r = .008, mat = HOUT) => { const w = q.map((v, k) => v - p[k]), l = hypot(...w), as = w.map(v => Math.abs(v) > l * .7); m.met(([x, y, z]) => as[0] ? [p[0] + z * Math.sign(w[0]), p[1] + x, p[2] + y] : as[1] ? [p[0] + y, p[1] + z * Math.sign(w[1]), p[2] + x] : [p[0] + x, p[1] + y, p[2] + z * Math.sign(w[2])], () => m.cilinder(r, l, mat)); };
  const bout = (m, x, y0, y1, z, r = .009) => { pin(m, [x, y0 - .02, z], [x, y1 + .025, z], r, STAAL); for (const [a, e] of [[y0 - .018, y0], [y1, y1 + .018]]) m.blok(x - .02, x + .02, a, e, z - .02, z + .02, STAAL); };
  // Stijl met pen op een onderregel, uiteen getrokken over `op`.
  const penGat = (m, { pb = b, px = 0, pen = b, op = .16, toog = false, blind = false, xg = 0 } = {}) => {
    const x0 = -pb / 2 + px, x1 = pb / 2 + px, g = [x0, x1, -d / 2, d / 2, blind ? b - pen : -1, 1];
    m.stuk([-.3 + xg, .3 + xg, -b / 2, b / 2, 0, b], [g]);
    m.schuif(0, 0, op, () => m.stuk([-b / 2, b / 2, -b / 2, b / 2, b, .5], [], [[x0, x1, -d / 2, d / 2, b - pen, b]]));
    if (toog) pin(m, [px, -.16, b / 2], [px, -.055, b / 2]);
  };
  // Twee balken in elkaars verlengde: het zijaanzicht van de linker als veelhoek, de rechter puntgespiegeld.
  const las = (m, punten, { h = .2, dik = .15, uit = .16, op = .1, wig = null } = {}) => {
    m.profiel(punten.map(([x, z]) => [x * h, z * h]), 0, dik);
    m.schuif(uit, 0, op, () => m.profiel(punten.map(([x, z]) => [-x * h, h - z * h]).reverse(), 0, dik));
    if (wig) m.blok(wig[0] * h + uit / 2, wig[1] * h + uit / 2, -.09, dik + .09, wig[2] * h + op / 2, wig[3] * h + op / 2, HOUT);
  };
  // Halfhoutse kruising van een schoor onder een hoek met een regel, met een uitsnede in beide.
  const schuin = (m, x, z, hoek, bouw) => m.met(([a, y, c]) => [x + a * cos(hoek) - c * sin(hoek), y, z + a * sin(hoek) + c * cos(hoek)], bouw);
  const kruis = (m, { hoek = PI / 4, diep = .02, dubbel = true, uit = .14, vorm = 'recht' } = {}) => {
    const h = .2, t = .1, k = h / sin(hoek), zij = dubbel ? [-1, 1] : [1];
    // schoor: hart door de oorsprong, met de keep waar de trekbalk er langs gaat
    const lijn = (z, s) => [z / tan(hoek) + s * k / 2, z], onder = -.55, boven = .55, W = t / 2 - diep;
    const mid = [lijn(-h / 2, -1), lijn(-h / 2, 1), lijn(h / 2, 1), lijn(h / 2, -1)];
    m.profiel([lijn(onder, -1), lijn(onder, 1), lijn(boven, 1), lijn(boven, -1)], dubbel ? -W : -t / 2, W);
    for (const s of zij) {
      const [y0, y1] = s > 0 ? [W, t / 2] : [-t / 2, -W];
      if (vorm === 'schuin') { m.profiel([lijn(onder, -1), lijn(onder, 1), mid[1], [mid[0][0], mid[0][1] - .05]], y0, y1); m.profiel([[mid[3][0], mid[3][1]], [mid[2][0], mid[2][1] + .05], lijn(boven, 1), lijn(boven, -1)], y0, y1); }
      else if (vorm === 'loef') { m.profiel([lijn(onder, -1), lijn(onder, 1), mid[1], [0, -h / 2], [0, 0], lijn(0, -1)], y0, y1); m.profiel([mid[3], mid[2], lijn(boven, 1), lijn(boven, -1)], y0, y1); }
      else { m.profiel([lijn(onder, -1), lijn(onder, 1), mid[1], mid[0]], y0, y1); m.profiel([mid[3], mid[2], lijn(boven, 1), lijn(boven, -1)], y0, y1); }
      const a = s * (t / 2 - diep + uit), e = a + s * .06; m.blok(-.5, .55, Math.min(a, e), Math.max(a, e), -h / 2, h / 2, HOUT);
    }
    const e = t / 2 - diep + uit + .06; bout(m, 0, dubbel ? -e : -t / 2, e, 0);
  };
  const hoek = (m, { pen = 'los', op = .14 } = {}) => {                                 // hoekverbinding van twee onderregels met stijl
    const h = .12, k = .14, g = [-.02, .02, -.02, .02, -1, 1], z = h * .5;
    m.stuk([-k / 2, .5, -k / 2, k / 2, 0, h], [[-1, k / 2, -1, 1, z, 1], g]);
    m.schuif(0, 0, op, () => m.stuk([-k / 2, k / 2, -k / 2, .5, 0, h], [[-1, 1, -1, k / 2, -1, z], g]));
    if (pen) m.schuif(0, 0, 2 * op, () => m.stuk([-k / 2, k / 2, -k / 2, k / 2, h, .42], [], [[-.02, .02, -.02, .02, .01, h]]));
  };
  // Verzwaarde balk: twee balken op elkaar met deuvels of tanden en bouten.
  const verzwaar = (m, { n = 6, tand = false, open = 0, L = 2.4 } = {}) => {
    const h = .2, t = .16, dx = L / n, zigzag = tand ? Array.from({ length: n / 2 }, (_, i) => [[i * dx, 0], [(i + 1) * dx, .045]]).flat() : [[0, 0], [L / 2, 0]];
    const heel = [...zigzag, ...(tand ? zigzag.slice(0, -1).reverse().map(([x, z]) => [L - x, z]) : [[L, 0]])];
    m.profiel([[0, -h], [L, -h], ...heel.slice().reverse()], 0, t);
    m.schuif(0, 0, open, () => m.profiel([...heel, [L, h], [0, h]], 0, t));
    if (!tand) for (let i = 0; i < n; i++) if (i !== (n - 1) / 2) m.blok((i + .5) * dx - .05, (i + .5) * dx + .05, -.03, t + .03, -.035, open + .035, HOUT);
    for (let i = 1; i < n; i++) { const x = i * dx; pin(m, [x, t / 2, -h - .03], [x, t / 2, h + open + .03], .01, STAAL); m.blok(x - .035, x + .035, t / 2 - .035, t / 2 + .035, h + open, h + open + .01, STAAL); m.blok(x - .035, x + .035, t / 2 - .035, t / 2 + .035, -h - .01, -h, STAAL); }
  };
  const planken = (m, delen, { L = .5 } = {}) => { for (const p of delen) m.met(([x, y, z]) => [x, z, y], () => m.profiel(p.punten, 0, L, p.mat)); };
  const V = [28, 24];

  const F = {
    '010L-1': ['Houten schuurtje op stenen voet', [32, 20], 'y', m => {
      const L = 6, W = 4, H = 2.4, N = 3.9, t = .1, st = (x, y, z0, z1) => m.blok(x - t / 2, x + t / 2, y - t / 2, y + t / 2, z0, z1, HOUT);
      for (const y of [0, W]) { m.blok(-.12, L + .12, y - .12, y + .12, -.5, .1, MUUR); m.blok(-.05, L + .05, y - t / 2, y + t / 2, .1, .2, HOUT); m.blok(-.05, L + .05, y - t / 2, y + t / 2, H - .1, H, HOUT); m.blok(0, L, y - .04, y + .04, 1.15, 1.25, HOUT); for (let i = 0; i <= 6; i++) st(i * L / 6, y, .2, H - .1); }
      for (const x of [0, L]) { m.blok(x - .12, x + .12, .12, W - .12, -.5, .1, MUUR); m.blok(x - t / 2, x + t / 2, 0, W, .1, .2, HOUT); for (const y of [1, 2, 3]) st(x, y, .2, H + (N - H) * (1 - Math.abs(y - W / 2) / (W / 2)) - .1); }
      for (const x of [0, L / 2, L]) { for (const s of [0, 1]) m.balk([x, s ? W + .3 : -.3, H - .22], [x, W / 2, N], .08, .14); m.balk([x, 0, H], [x, W, H], .08, .14); }
      for (const f of [.02, .5, .97]) for (const s of [0, 1]) m.balk([-.2, s ? W - f * W / 2 : f * W / 2, H + f * (N - H) + .1], [L + .2, s ? W - f * W / 2 : f * W / 2, H + f * (N - H) + .1], .07, .12);
      m.dakvlak([[-.3, W + .35, H - .05], [L + .3, W + .35, H - .05], [L + .3, W / 2, N + .24], [-.3, W / 2, N + .24]], { dik: .04, mat: HOUT }); }],
    '011R-19': ['Pen-en-gatverbinding van stijl en onderdorpel', V, 'y', m => penGat(m)],
    '011R-20': ['Blinde pen en gat', V, 'y', m => penGat(m, { blind: true, pen: b * .7 })],
    '012L-22': ['Getoogde pen-en-gatverbinding', V, 'y', m => penGat(m, { toog: true, pb: b * .8 })],
    '012L-24': ['Gemenageerde pen', V, 'y', m => penGat(m, { pb: b * .62, px: .019, toog: true })],
    '012L-23': ['Opgewigde pen', V, 'y', m => { penGat(m, { pb: b * .8 }); for (const s of [-1, 1]) m.profiel([[s * .043, -.14], [s * .052, -.14], [s * .047, -.04]], -d / 2, d / 2); }],
    '012R-25': ['Tussenregel aan stijl met pen en ingelaten borst', [34, 20], 'y', m => {
      const s = [[0, -.32], [b, -.32], [b, -.05], [b - .015, -.05], [b, .05], [b, .32], [0, .32], [0, .05], [.015, -.05], [0, -.05]];
      m.profiel(s, -b / 2, -d / 2); m.profiel(s, d / 2, b / 2); m.profiel([[0, -.32], [b, -.32], [b, -.05], [0, -.05]], -d / 2, d / 2); m.profiel([[0, .05], [b, .05], [b, .32], [0, .32]], -d / 2, d / 2);
      for (const k of [1, -1]) m.schuif(b / 2 + k * .14, 0, 0, () => { const q = x => x * k; m.profiel([[q(b / 2 - .015), -.05], [q(.42), -.05], [q(.42), .05], [q(b / 2), .05]], -b / 2, b / 2); m.profiel([[q(.004), -.05], [q(b / 2 - .015), -.05], [q(b / 2), .05], [q(.004), .05]], -d / 2, d / 2); }); }],
    '013R-28': ['Pen en gat met spie-opsluiting', V, 'y', m => { m.stuk([-b / 2, b / 2, -b / 2, b / 2, -.3, .35], [[-1, 1, -d / 2, d / 2, -.05, .07]]); m.schuif(.2, 0, 0, () => { m.stuk([b / 2, .5, -b / 2, b / 2, -.05, .05], [], [[-b / 2, b / 2, -d / 2, d / 2, -.05, .05]]); }); m.profiel([[-.2, .052], [-.02, .052], [-.2, .07]], -d / 2, d / 2); }],
    '013R-29': ['Pen-en-gat-en-tand voor stijl en schuine bovenregel', [30, 18], 'y', m => {
      const a = PI / 6, z = x => x * tan(a); for (const [p, q, r] of [[-b / 2, b / 2, false], [-b / 2, -d / 2, true], [d / 2, b / 2, true]]) if (r) m.profiel([[-.08, -.4], [.08, -.4], [.08, z(.08) - .03], [.075, z(.075)], [-.08, z(-.08)]], p, q); m.profiel([[-.08, -.4], [.08, -.4], [.08, z(.08) - .03], [.075, z(.075)], [.062, z(.062) + .075], [-.08, z(-.08) + .075]], -d / 2, d / 2);
      m.schuif(0, 0, .16, () => { const p = [[-.32, z(-.32)], [.32, z(.32)], [.32, z(.32) + .16], [-.32, z(-.32) + .16]]; m.profiel(p, -b / 2, -d / 2); m.profiel(p, d / 2, b / 2); m.profiel([[-.32, z(-.32)], [-.082, z(-.082)], [-.082, z(-.082) + .16], [-.32, z(-.32) + .16]], -d / 2, d / 2); m.profiel([[.082, z(.082)], [.32, z(.32)], [.32, z(.32) + .16], [.082, z(.082) + .16]], -d / 2, d / 2); m.profiel([[-.082, z(-.082) + .08], [.082, z(.082) + .08], [.082, z(.082) + .16], [-.082, z(-.082) + .16]], -d / 2, d / 2); }); }],
    '013R-30': ['Middenstijl met twee schuine bovenregels en nokgording', [30, 18], 'y', m => middenstijl(m, .012)],
    '014L-31': ['Middenstijl met twee schuine bovenregels, variant', [30, 18], 'y', m => middenstijl(m, .03)],
    '014L-32': ['Halfhoutse overkeping van schoor en tussenregel', [30, 22], 'y', m => { const h = .14, k = h / 2 / sin(PI / 4) / 1; const L = (z, s) => [z + s * k, z], half = (p, y0, y1) => m.profiel(p, y0, y1);
      half([L(-.35, -1), L(-.35, 1), L(.35, 1), L(.35, -1)], 0, .05); half([L(-.35, -1), L(-.35, 1), L(-h / 2, 1), L(-h / 2, -1)], -.05, 0); half([L(h / 2, -1), L(h / 2, 1), L(.35, 1), L(.35, -1)], -.05, 0);
      m.schuif(0, -.18, 0, () => { m.blok(-.42, .42, -.05, 0, -h / 2, h / 2, HOUT); half([[-.42, -h / 2], L(-h / 2, -1), L(h / 2, -1), [-.42, h / 2]], 0, .05); half([L(-h / 2, 1), [.42, -h / 2], [.42, h / 2], L(h / 2, 1)], 0, .05); }); }],
    '014R-34': ['Hoekverbinding van onderregels en hoekstijl, halfhouts', [38, 28], 'y', m => hoek(m)],
    '015L-35': ['Hoekverbinding van onderregels en hoekstijl', [38, 28], 'y', m => hoek(m, { op: .1 })],
    '015L-37a': ['Pen en slobgat', [38, 26], 'z', m => { m.stuk([0, .5, 0, .14, 0, .1], [[-1, .14, -1, 1, .033, .067]]); m.schuif(-.2, 0, 0, () => m.stuk([0, .14, -.36, .14, 0, .1], [[-1, 1, 0, 1, -1, .033], [-1, 1, 0, 1, .067, 1]])); }],
    '015L-37b': ['Pen en verstekborst', [38, 26], 'z', m => { for (const [z0, z1, half] of [[0, .033, 1], [.033, .067, 0], [.067, .1, 1]]) { m.plaat(half ? [[0, 0], [.5, 0], [.5, .14], [.14, .14]] : [[.14, 0], [.5, 0], [.5, .14], [.14, .14]], z0, z1); m.schuif(-.18, 0, 0, () => m.plaat(half ? [[0, -.36], [.14, -.36], [.14, .14], [0, 0]].map(p => p) : [[0, -.36], [.14, -.36], [.14, .14], [0, .14]], z0, z1)); } }],
    '015R-37c': ['Blinde pen met verstekborst', [38, 26], 'z', m => { m.plaat([[0, 0], [.5, 0], [.5, .14], [.14, .14]], 0, .033); m.plaat([[0, 0], [.5, 0], [.5, .14], [.14, .14]], .067, .1); m.plaat([[.115, 0], [.5, 0], [.5, .14], [.115, .14]], .033, .067); m.schuif(-.18, 0, 0, () => { m.plaat([[0, -.36], [.14, -.36], [.14, .14], [0, 0]], 0, .033); m.plaat([[0, -.36], [.14, -.36], [.14, .14], [0, 0]], .067, .1); m.plaat([[0, -.36], [.14, -.36], [.14, 0], [.112, .115], [.025, .115], [.025, .025], [0, 0]], .033, .067); }); }],
    '016L-41': ['Overkeping van schoor en trekbalken, zwaluwstaart', [28, 20], 'y', m => kruis(m, { vorm: 'schuin' })],
    '016L-42': ['Overkeping met rechte loef', [28, 20], 'y', m => kruis(m, { vorm: 'loef' })],
    '016R-44': ['Schuine overkeping', [28, 20], 'y', m => kruis(m, { vorm: 'recht' })],
    '016R-45': ['Korbeel en stijl', [34, 18], 'y', m => { m.stuk([0, .1, 0, .1, -.4, .4], [[-1, .015, .02, .035, -.25, .12], [-1, .015, .065, .08, -.25, .12]]); m.schuif(-.14, 0, 0, () => { m.profiel([[0, -.25], [0, .12], [-.22, .38], [-.3, .28]], 0, .1); for (const y of [.02, .065]) m.profiel([[0, -.25], [.015, -.24], [.015, .11], [0, .12]], y, y + .015); }); pin(m, [-.34, .05, .1], [.14, .05, .1], .01, STAAL); m.blok(.1, .115, .025, .075, .075, .125, STAAL); }],
    '016R-46': ['Hangstijl en trekbalken', [30, 18], 'y', m => { m.blok(-.06, .06, 0, .1, .02, .55, HOUT); for (const y of [-.08, .12]) m.blok(-.45, .45, y, y + .06, -.18, .02, HOUT); m.blok(-.02, .02, .045, .055, -.22, .4, STAAL); for (const z of [.15, .32]) bout(m, 0, 0, .1, z); m.blok(-.05, .05, -.1, .2, -.2, -.18, STAAL); }],
    '016R-47': ['Moerbout met volgplaatje', [30, 14], 'y', m => { const zes = r => B.h.veelhoek(6, r); m.cilinder(.01, .12, STAAL, 0); m.plaat(zes(.02), -.013, 0, STAAL); m.plaat(zes(.02), .085, .103, STAAL); m.cilinder(.026, .004, STAAL, .078); for (let i = 0; i < 12; i++) m.ring(.0095, .0016, .07 + i * .004, .072 + i * .004, STAAL); }],
    '017L-48': ['Rechte liplas', V, 'y', m => las(m, [[-2.5, 0], [1.25, 0], [1.25, .5], [-1.25, .5], [-1.25, 1], [-2.5, 1]])],
    '017L-49': ['Rechte haakliplas', V, 'y', m => las(m, [[-2.5, 0], [1.2, 0], [1.2, .6], [0, .6], [0, .4], [-1.2, .4], [-1.2, 1], [-2.5, 1]])],
    '017L-50': ['Liplas met visbekborsten', V, 'y', m => { las(m, [[-2.5, 0], [1.25, 0], [1.05, .25], [1.25, .5], [-1.25, .5], [-1.05, .75], [-1.25, 1], [-2.5, 1]]); }],
    '017L-51': ['Liplas met schuine borsten', V, 'y', m => las(m, [[-2.5, 0], [1.35, 0], [1.2, .5], [-1.2, .5], [-1.35, 1], [-2.5, 1]])],
    '017R-53': ['Rechte haakliplas met tanden en wiggen', V, 'y', m => las(m, [[-2.5, 0], [1.2, 0], [1.2, .2], [1.35, .2], [1.35, .4], [.2, .4], [.2, .6], [-1.2, .6], [-1.2, .8], [-1.35, .8], [-1.35, 1], [-2.5, 1]].map(([x, z]) => [x, z]), { wig: [-.18, .18, .4, .6] })],
    '017R-55': ['Rechte stuiknaad met platen en bouten', V, 'y', m => { m.blok(-.6, -.003, 0, .15, 0, .2, HOUT); m.blok(.003, .6, 0, .15, 0, .2, HOUT); for (const z of [-.01, .2]) m.blok(-.5, .5, .035, .115, z, z + .01, STAAL); for (const x of [-.4, -.13, .13, .4]) { pin(m, [x, .075, -.04], [x, .075, .24], .01, STAAL); for (const z of [-.028, .21]) m.blok(x - .02, x + .02, .055, .095, z, z + .018, STAAL); } }],
    '017R-56': ['Schuine liplas', V, 'y', m => las(m, [[-2.5, 0], [1.3, 0], [1.3, .2], [-1.3, .8], [-1.3, 1], [-2.5, 1]])],
    '017R-57': ['Schuine haaklas', V, 'y', m => las(m, [[-2.5, 0], [1.4, 0], [1.4, .16], [.06, .42], [-.06, .58], [-1.4, .84], [-1.4, 1], [-2.5, 1]])],
    '017R-58': ['Schuine haaklas met wiggen', V, 'y', m => las(m, [[-2.5, 0], [1.6, 0], [1.68, .14], [.15, .38], [.2, .57], [-.2, .62].map((v, i) => i ? .62 : -.15), [-1.68, .86], [-1.6, 1], [-2.5, 1]], { wig: [-.15, .17, .41, .59] })],
    '017R-59': ['Hoekverbinding van stijl en twee regels met korbelen', [40, 20], 'z', m => { const t = .14; m.stuk([-t / 2, t / 2, -t / 2, t / 2, -.55, .5], [[t / 2 - .02, 1, -.02, .02, -.16, .02], [-.02, .02, t / 2 - .02, 1, -.16, .02]]); for (const k of [0, 1]) m.met(([x, y, z]) => k ? [y, x, z] : [x, y, z], () => { m.schuif(.1, 0, 0, () => { m.stuk([t / 2, .5, -t / 2, t / 2, -.14, 0], [], [[t / 2 - .02, t / 2, -.02, .02, -.14, 0]]); m.profiel([[t / 2, -.42], [t / 2, -.14], [.32, -.14]], -.03, .03); }); }); }],
    '023R-95': ['Dubbele pen', [32, 24], 'y', m => { m.stuk([-.06, .06, 0, .2, -.4, 0], [], [[-.06, .06, .03, .07, 0, .12], [-.06, .06, .13, .17, 0, .12]]); m.schuif(0, 0, .28, () => m.stuk([-.35, .35, 0, .2, 0, .14], [[-.06, .06, .03, .07, -1, .12], [-.06, .06, .13, .17, -1, .12]])); }],
    '023R-96': ['Pen en gat met lip', [32, 18], 'y', m => { m.stuk([-.35, .35, 0, .12, -.12, 0], [[-.05, .05, .04, .08, -.12, 1]]); m.schuif(0, 0, .2, () => m.stuk([-.05, .05, -.03, .12, 0, .4], [], [[-.05, .05, .04, .08, -.1, 0], [-.05, .05, -.03, -.005, -.05, 0]])); }],
    '024R-100': ['Raveling voor een balklaag', [34, 32], 'z', m => { const H = .2, W = .075; for (const x of [0, 2.4]) m.blok(x, x + W, 0, 3.6, 0, H, HOUT); m.blok(W, 2.4, 1.1, 1.1 + W, 0, H, HOUT); for (const x of [.6, 1.2, 1.8]) m.stuk([x, x + W, 1.1 + W, 3.6, 0, H], [], [[x, x + W, 1.1 - .05, 1.1 + W, .07, .13]]); m.blok(-.3, 2.8, -.22, .1, -.6, 0, MUUR); m.blok(-.3, 2.8, 3.5, 3.72, -.6, 0, MUUR); }],
    '025L-106': ['Moer- en kinderbalk met zwaluwstaart', [34, 28], 'z', m => { const s = [[-.05, 0], [.05, 0], [.075, .1], [-.075, .1]]; m.blok(-.5, .5, 0, .25, -.3, -.1, HOUT); m.blok(-.5, .5, .1, .25, -.1, 0, HOUT); m.plaat([[-.5, 0], [-.05, 0], [-.075, .1], [-.5, .1]], -.1, 0); m.plaat([[.05, 0], [.5, 0], [.5, .1], [.075, .1]], -.1, 0); m.schuif(0, 0, .22, () => { m.blok(-.075, .075, -.55, 0, -.2, 0, HOUT); m.plaat(s, -.1, 0); }); }],
    '025L-107': ['Sleutelstuk met beugels', [28, 18], 'y', m => sleutel(m, true)],
    '025L-108': ['Sleutelstuk met bouten', [28, 18], 'y', m => sleutel(m, false)],
    '025R-111': ['Balk verzwaard met deuvels en bouten', [26, 18], 'y', m => verzwaar(m)],
    '025R-112_': ['Balkverzwaring met schuine tanden', [26, 18], 'y', m => verzwaar(m, { tand: true, open: .12 })],
    '025R-116': ['Balkverzwaring met tussenruimte', [26, 18], 'y', m => verzwaar(m, { open: .06, n: 6 })],
  };
  function middenstijl(m, in_) {
    const a = PI / 6, t = .1, w = .08, r = tan(a);
    m.profiel([[-w, -.45], [w, -.45], [w, -.16], [w - in_, .12], [w, .12], [w, .3], [-w, .3], [-w, .12], [-w + in_, .12], [-w, -.16]].filter(() => true), 0, t * .33); m.profiel([[-w, -.45], [w, -.45], [w, -.16], [w - in_, .12], [w, .12], [w, .3], [-w, .3], [-w, .12], [-w + in_, .12], [-w, -.16]], t * .67, t);
    m.profiel([[-w, -.45], [w, -.45], [w, -.16], [-w, -.16]], t * .33, t * .67); m.blok(-w, w, t * .33, t * .67, .12, .2, HOUT); for (const k of [-1, 1]) m.blok(k > 0 ? .035 : -w, k > 0 ? w : -.035, t * .33, t * .67, .2, .3, HOUT);
    for (const k of [-1, 1]) m.schuif(k * .13, 0, 0, () => { m.profiel([[k * w, -.16], [k * .5, -.16 - (.5 - w) * r], [k * .5, .1 - (.5 - w) * r], [k * (w - in_), .1]], 0, t); m.profiel([[k * .02, -.13], [k * w, -.16], [k * (w - in_), .1], [k * .02, .1]], t * .36, t * .64); });
    m.schuif(0, 0, .16, () => { m.blok(-.034, .034, -.25, .35, .2, .36, HOUT); });
  }
  function sleutel(m, beugel) {
    const h = .2, t = .16; for (const k of [-1, 1]) m.profiel([[k * .003, 0], [k * .3, 0], [k * .3, .045], [k * .65, .045], [k * .65, 0], [k * 1, 0], [k * 1, h], [k * .003, h]], 0, t);
    m.profiel([[-.72, -h], [.72, -h], [.8, -h + .08], [.8, 0], [.65, 0], [.65, .043], [.3, .043], [.3, 0], [-.3, 0], [-.3, .043], [-.65, .043], [-.65, 0], [-.8, 0], [-.8, -h + .08]].map(([x, z]) => [Math.abs(x) === .65 || Math.abs(x) === .3 ? x + (Math.abs(x) === .65 ? -1 : 1) * Math.sign(x) * .002 : x, z]), 0, t);
    for (const x of [-.55, -.18, .18, .55]) if (beugel) { for (const y of [-.012, t]) m.blok(x - .025, x + .025, y, y + .012, -h - .012, h + .03, STAAL); m.blok(x - .025, x + .025, -.012, t + .012, -h - .012, -h, STAAL); m.blok(x - .03, x + .03, -.05, t + .05, h + .002, h + .014, STAAL); }
      else { pin(m, [x, t / 2, -h - .04], [x, t / 2, h + .04], .011, STAAL); for (const z of [-h - .01, h]) m.blok(x - .04, x + .04, t / 2 - .04, t / 2 + .04, z, z + .01, STAAL); }
  }
  B.boek('wattjes-4', F);
})(typeof module === 'object' ? require('./kern.js') : window.boek3d);
