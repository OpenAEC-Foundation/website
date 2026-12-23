// 3D-modellen bij Wattjes deel VIII: trappen van hout, staal, steen en gewapend beton.
(function (B) {
  'use strict';
  const { PI, sin, cos, tan, hypot, atan2, max, min, abs, floor } = Math, { lerp, HOUT, STAAL, MUUR, STEEN, RIB, BETON } = B.h;
  const OP = .185, AAN = .24;

  // Straal vanuit (0,0) tot de rand van een rechthoek.
  const rand = (a, [x0, x1, y0, y1]) => { const c = cos(a), s = sin(a); let t = 1e9; if (c > 1e-9) t = min(t, x1 / c); if (c < -1e-9) t = min(t, x0 / c); if (s > 1e-9) t = min(t, y1 / s); if (s < -1e-9) t = min(t, y0 / s); return [c * t, s * t]; };
  const hoeken = ([x0, x1, y0, y1], a0, a1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]].filter(p => p[0] || p[1]).map(p => { let a = atan2(p[1], p[0]); while (a < a0 - 1e-9) a += 2 * PI; return [a, p]; }).filter(([a]) => a > a0 + 1e-6 && a < a1 - 1e-6).sort((p, q) => p[0] - q[0]).map(q => q[1]);

  /* Een trap als route: ['recht', n], ['kwart', n] of ['half', n] (n treden in de draai; 1 is een bordes).
     De route draait linksom; de binnenzijde ligt links. */
  function trap(m, route, { W = .9, op = OP, aan = AAN, dik = .04, mat = HOUT, stoot = true, boom = .045, leuning = true, paal = true, gat = .1, z = 0, massief = false, steun = 0, buiten = false } = {}) {
    let P = [0, 0], a = 0; const rot = (x, y) => [P[0] + cos(a) * x - sin(a) * y, P[1] + sin(a) * x + cos(a) * y], wel = mat === HOUT ? .03 : 0;
    const paalOp = (p, z0, h = 1.15) => { if (paal) m.blok(p[0] - .045, p[0] + .045, p[1] - .045, p[1] + .045, z0, z0 + h, HOUT); };
    const zij = (p, q, za, zb, dz = .24) => { if (!boom) return; const l = hypot(q[0] - p[0], q[1] - p[1]); if (l < .02) return; const dx = (q[0] - p[0]) / l, dy = (q[1] - p[1]) / l; m.prisma([[0, za - dz], [l, zb - dz], [l, zb + .05], [0, za + .05]], (s, h, w) => [p[0] + dx * s - dy * boom * (w - .5), p[1] + dy * s + dx * boom * (w - .5), h], mat === BETON || mat === STEEN ? mat : mat); };
    const rail = (p, q, za, zb, n) => { if (!leuning) return; m.balk([...p, za + .95], [...q, zb + .95], .05, .06, { mat: HOUT }); for (let i = 0; i < n; i++) for (const f of [.25, .75]) { const k = (i + f) / n; m.balk([lerp(p[0], q[0], k), lerp(p[1], q[1], k), lerp(za, zb, k) + .04], [lerp(p[0], q[0], k), lerp(p[1], q[1], k), lerp(za, zb, k) + .93], .024, .024, { mat: mat === HOUT ? HOUT : STAAL, op: [0, 1, 0] }); } };
    const plaat = (pts, zt, d = dik) => massief ? m.plaat(pts, max(0, zt - massief), zt, mat) : m.plaat(pts, zt - d, zt, mat);
    const staand = (p, q, z0, z1) => { if (!stoot || massief) return; const l = hypot(q[0] - p[0], q[1] - p[1]); m.prisma([[0, z0], [l, z0], [l, z1], [0, z1]], (s, h, w) => [p[0] + (q[0] - p[0]) * s / l - (q[1] - p[1]) / l * .02 * -w, p[1] + (q[1] - p[1]) * s / l + (q[0] - p[0]) / l * .02 * w, h], mat); };
    paalOp(rot(0, 0), z);
    for (const [soort, n, extra] of route) {
      if (soort === 'recht') {
        const z0 = z; for (let i = 0; i < n; i++) { const x = i * aan; staand(rot(x, -W), rot(x, 0), z, z + op - dik); z += op; plaat([rot(x - wel, -W), rot(x + aan, -W), rot(x + aan, 0), rot(x - wel, 0)], z); }
        const L = n * aan, za = z0 + op, zb = z + op; zij(rot(0, 0), rot(L, 0), za - .02, zb - .02); zij(rot(0, -W), rot(L, -W), za - .02, zb - .02); rail(rot(0, 0), rot(L, 0), z0 + op * .5, z + op * .5, n); if (buiten) rail(rot(0, -W), rot(L, -W), z0 + op * .5, z + op * .5, n);
        P = rot(L, 0);
      } else if (soort === 'bordes') { z += op; staand(rot(0, -W), rot(0, 0), z - op, z - dik); plaat([rot(0, -W), rot(extra || W, -W), rot(extra || W, 0), rot(0, 0)], z, massief || max(dik, .12)); P = rot(extra || W, 0); }
      else if (soort === 'halfbordes') { z += op; staand(rot(0, -W), rot(0, 0), z - op, z - dik); plaat([rot(0, -W), rot(W, -W), rot(W, W + gat), rot(0, W + gat)], z, .16); paalOp(rot(0, 0), z - .4, 1.5); P = rot(0, gat); a += PI; paalOp(P, z - .4, 1.5); }
      else {
        const half = soort === 'half', eind = half ? PI : PI / 2, box = half ? [0, W, -W, W] : [0, W, -W, 0], rot2 = p => rot(p[0], p[1]);
        for (let i = 0; i < n; i++) {
          const a0 = -PI / 2 + eind * i / n, a1 = -PI / 2 + eind * (i + 1) / n, p0 = rand(a0, box), p1 = rand(a1, box), k = hoeken(box, a0, a1);
          staand(rot2(p0), rot(0, 0), z, z + op - dik); z += op; const w = p => p.map((v, j) => v), pts = [[0, 0], p0, ...k, p1].filter((p, j, r) => !j || hypot(p[0] - r[j - 1][0], p[1] - r[j - 1][1]) > 1e-6);
          plaat(pts.map(rot2), z, n === 1 ? max(dik, .12) : dik);
          const keten = [p0, ...k, p1], len = keten.slice(1).map((p, j) => hypot(p[0] - keten[j][0], p[1] - keten[j][1])), tot = len.reduce((x, y) => x + y, 0); let s = 0;
          for (let j = 1; j < keten.length; j++) { zij(rot2(keten[j - 1]), rot2(keten[j]), z + (n === 1 ? 0 : op * s / tot) - .02, z + (n === 1 ? 0 : op * (s + len[j - 1]) / tot) - .02); s += len[j - 1]; }
        }
        paalOp(rot(0, 0), z - op * n - .1, op * n + 1.1); a += eind;
      }
    }
    return { P, a, z };
  }
  // Wenteltrap: treden als sectoren rond een spil of schalmgat.
  function spil(m, { n = 16, r = .06, R = .9, hoek = 2 * PI, a0 = 0, op = OP, dik = .04, mat = HOUT, spilMat = mat, leuning = true, vorm = null, massief = 0, stoot = false, boom = false, wang = false, zuil = true } = {}) {
    const rad = a => vorm ? rand(a, vorm) : [R * cos(a), R * sin(a)], da = hoek / n;
    for (let i = 0; i < n; i++) {
      const a = a0 + i * da, b = a + da, bu = [], bi = [], N = vorm ? 1 : 5;
      for (let k = 0; k <= N; k++) { const t = a + da * k / N; bu.push(rad(t)); bi.push([r * cos(t), r * sin(t)]); }
      const buiten = vorm ? [rad(a), ...hoeken(vorm, a, b), rad(b)] : bu, z = (i + 1) * op;
      m.plaat([...buiten, ...bi.reverse()], massief ? max(0, z - massief) : z - dik, z, mat);
      if (stoot) m.balk([r * cos(a), r * sin(a), z - op / 2], [...rad(a), z - op / 2], .02, op, { mat });
      if (leuning) { const p = rad(a + da / 2), q = rad(a + da * 1.5), f = .97; m.balk([p[0] * f, p[1] * f, z], [p[0] * f, p[1] * f, z + .9], .022, .022, { mat: STAAL, op: [0, 1, 0] }); if (i < n - 1) m.balk([p[0] * f, p[1] * f, z + .9], [q[0] * f, q[1] * f, z + op + .9], .045, .045, { mat: mat === HOUT ? HOUT : STAAL }); }
    }
    const slang = (q, w, dz) => m.lichaam((u, v, t) => { const a = a0 + hoek * u, k = q + (t - .5) * w; return [k * cos(a), k * sin(a), hoek * u / da * op + op * .9 + lerp(-dz, .04, v)]; }, max(8, n * 3), 1, mat, 'v0 v1 u0 u1');
    if (wang) slang(r, .04, .26); if (boom && !vorm) slang(R, .04, .26);
    if (zuil && !wang) m.cilinder(r, n * op + (leuning ? 1.05 : .1), spilMat);
  }
  // Trap in een getand of vol profiel van steen of beton: [aantal, x, z] langs één arm.
  const arm = (m, n, { x = 0, z = 0, W = 1.2, y = 0, op = .175, aan = .27, dik = .12, mat = BETON, kant = 1 } = {}) => {
    const p = [[x, z]]; for (let i = 0; i < n; i++) p.push([x + kant * i * aan, z + (i + 1) * op], [x + kant * (i + 1) * aan, z + (i + 1) * op]);
    const k = dik / cos(atan2(op, aan)); p.push([x + kant * n * aan, z + n * op - k], [x + kant * k * aan / op, z]); m.profiel(p, y, y + W, mat); return [x + kant * n * aan, z + n * op];
  };
  const vak = (m, bx, H = 2.9) => { const [x0, x1, y0, y1] = bx; m.blok(x0, x1, y1, y1 + .22, -.1, H, MUUR); m.blok(x1, x1 + .22, y0, y1 + .22, -.1, H, MUUR); };
  const vloer = (m, x0, x1, y0, y1, z = 0, mat = HOUT) => m.blok(x0, x1, y0, y1, z - .12, z, mat);
  // Halve trap plus spiegelbeeld in y.
  const dubbel = (m, y, bouw) => { bouw(); m.met(([a, b, c]) => [a, 2 * y - b, c], bouw); };
  const V = [38, 24];

  // Stukje steektrap met boom, treden, stootborden en wel (fig. 31 en 34).
  const steek = (m, n, { W = .9, open = false, keep = false, dik = .035, bodem = true } = {}) => {
    if (bodem) m.blok(-.35, .9, -.15, W + .15, -.05, 0, HOUT);
    for (let i = 0; i < n; i++) { const x = i * AAN, z = (i + 1) * OP; m.blok(x - .035, x + AAN + (open ? 0 : .01), 0, W, z - dik, z, HOUT); if (!open) { m.blok(x, x + .02, 0, W, z - OP, z - dik, HOUT); m.blok(x - .015, x, 0, W, z - dik - .02, z - dik, HOUT); } }
    const L = n * AAN, H = n * OP; m.profiel([[-.08, 0], [.2, 0], [L, H - .2], [L, H + .1], [L - .06, H + .1]], W, W + .045);
    if (keep) { const p = [[0, 0]]; for (let i = 0; i < n; i++) p.push([i * AAN, (i + 1) * OP - dik], [(i + 1) * AAN, (i + 1) * OP - dik]); p.push([L, H - .3], [.3, 0]); m.profiel(p, -.045, 0); } else m.profiel([[-.08, 0], [.2, 0], [L, H - .2], [L, H + .1], [L - .06, H + .1]], -.045, 0);
  };
  const F = {
    '010R-2': ['Rechte steektrap', V, 'y', m => trap(m, [['recht', 15]])],
    '010R-3': ['Scheluwe steektrap', V, 'y', m => waaier(m, 14, .55, 0)],
    '011L-4': ['Dubbel-scheluwe steektrap', V, 'y', m => waaier(m, 14, .55, .55)],
    '011L-5': ['Steektrap met gebogen aantreden', V, 'y', m => { for (let i = 0; i < 15; i++) { const k = max(0, 1 - i / 7) * .55, z = (i + 1) * OP, f = t => [i * AAN - k * t * t, -.9 * (1 - t)], g = t => [(i + 1) * AAN - max(0, 1 - (i + 1) / 7) * .55 * t * t, -.9 * (1 - t)], T = [0, .25, .5, .75, 1]; m.plaat([...T.map(f), ...T.slice().reverse().map(g)], z - .04, z); } m.profiel([[0, 0], [.25, 0], [3.6, 2.6], [3.6, 2.85]], -.945, -.9); m.profiel([[-.55, 0], [.1, 0], [3.6, 2.6], [3.6, 2.85], [.3, .5]], 0, .045); }],
    '011R-6': ['Spiltrap met twee kwarten', V, 'z', m => { trap(m, [['recht', 3], ['half', 9], ['recht', 3]], { W: .8, gat: 0 }); }],
    '011R-7': ['Spiltrap in vierkant trappenhuis', [48, 26], 'z', m => { spil(m, { n: 14, r: .06, vorm: [-.8, .8, -.8, .8], hoek: 2 * PI * .97, leuning: false, stoot: true }); m.blok(.8, .86, -.8, .86, 0, 3.4, HOUT); m.blok(-.86, .8, .8, .86, 0, 3.4, HOUT); }],
    '011R-8': ['Achtkante spiltrap met drie kwarten', [48, 26], 'z', m => { const r = .95, oct = a => { const b = ((a % (PI / 4)) + PI / 4) % (PI / 4) - PI / 8; return r * cos(PI / 8) / cos(b); }, n = 15; for (let i = 0; i < n; i++) { const a = i * PI / 9, b = a + PI / 9, z = (i + 1) * .2, mids = []; for (let k = 0; k <= 8; k++) { const t = PI / 4 * k; if (t > a + .001 && t < b - .001) mids.push([r * cos(t), r * sin(t)]); } m.plaat([[0, 0], [oct(a) * cos(a), oct(a) * sin(a)], ...mids, [oct(b) * cos(b), oct(b) * sin(b)]], z - .04, z); m.balk([0, 0, z - .1], [oct(a) * cos(a), oct(a) * sin(a), z - .1], .02, .18); } m.cilinder(.07, 3.9, HOUT); }],
    '012L-12': ['Rechte bordestrap', V, 'y', m => trap(m, [['recht', 8], ['bordes', 1, 1], ['recht', 8]])],
    '012L-13': ['Normale bordestrap met half bordes', V, 'z', m => trap(m, [['recht', 8], ['halfbordes'], ['recht', 8]], { W: 1 })],
    '012R-15': ['Bordestrap met twee armen haaks op elkaar', V, 'z', m => trap(m, [['recht', 9], ['kwart', 1], ['recht', 5]])],
    '013L-18': ['Dubbele bordestrap', [50, 36], 'z', m => { const W = 1.4; trap(m, [['recht', 9]], { W, buiten: true }); const x = 9 * AAN, z = 10 * OP; m.blok(x, x + 1.2, -W - 1.35, 1.35, z - .14, z, HOUT); dubbel(m, -W / 2, () => m.met(([p, q, r]) => [x - p, .2 + 1.1 - q - 1.1 + 0, r], () => trap(m, [['recht', 7]], { W: 1.05, z, buiten: true }))); }],
    '013L-19': ['Dubbele bordestrap met vijf armen', [50, 36], 'z', m => { const W = 1.3; trap(m, [['recht', 7]], { W, buiten: true }); const x = 7 * AAN, z = 8 * OP; m.blok(x, x + 1, -W, 0, z - .14, z, HOUT); dubbel(m, -W / 2, () => { m.met(([p, q, r]) => [x + 1 + q, p, r], () => trap(m, [['recht', 4]], { W: 1, z })); const y = 4 * AAN, z2 = z + 5 * OP; m.blok(x, x + 1, y, y + 1, z2 - .14, z2, HOUT); m.met(([p, q, r]) => [x - p, y + 1 + q + 0, r], () => m.met(([p, q, r]) => [p, -1 - q, r], () => trap(m, [['recht', 5]], { W: 1, z: z2 }))); }); }],
    '013R-22': ['Trap met onderkwart', V, 'z', m => trap(m, [['kwart', 6], ['recht', 9]])],
    '013R-23': ['Trap met bovenkwart', V, 'z', m => trap(m, [['recht', 9], ['kwart', 6]])],
    '013R-24': ['Trap met twee kwarten', V, 'z', m => trap(m, [['kwart', 5], ['recht', 7], ['kwart', 5]])],
    '014L-26': ['Trap met tussenkwart', V, 'z', m => trap(m, [['recht', 6], ['kwart', 5], ['recht', 5]])],
    '014L-27': ['Trap met twee tussenkwarten', V, 'z', m => trap(m, [['recht', 3], ['kwart', 5], ['recht', 2], ['kwart', 5], ['recht', 3]])],
    '014L-28': ['Trap met halve wenteling', V, 'z', m => trap(m, [['recht', 4], ['half', 9], ['recht', 4]])],
    '014L-29': ['Trap met onderkwart en kwartbordes', V, 'z', m => trap(m, [['kwart', 5], ['recht', 7], ['kwart', 1], ['recht', 3]])],
    '014R-31c': ['Open steektrap', V, 'y', m => steek(m, 5, { open: true, bodem: false })],
    '014R-32': ['Keldertrap op stenen vloer', V, 'y', m => { m.blok(-.4, 1.3, -.2, 1.1, -.15, 0, STEEN); steek(m, 8, { open: true, bodem: false }); }],
    '015L-33': ['Pakhuistrap', V, 'y', m => { vloer(m, -.5, 1.2, -.3, 1.3); steek(m, 11, { W: 1, open: true, bodem: false, dik: .05 }); m.blok(-.25, -.05, -.2, 1.2, 0, .14, HOUT); }],
    '015L-34a': ['Constructie van een steektrap met stootborden', V, 'y', m => steek(m, 5, { keep: true })],
    '017R-39': ['Eenvoudige bordestrap in een trappenhuis', V, 'z', m => { const W = 1; vak(m, [-.3, 2.95, -W, W + .1]); vloer(m, -.3, 2.95, -W, W + .1, 0); trap(m, [['recht', 8], ['halfbordes'], ['recht', 8]], { W }); }],
    '020R-46': ['Trappaal op bloktrede', V, 'y', m => { m.blok(-.3, .3, -.3, .3, 0, .18, HOUT); m.blok(-.05, .05, -.05, .05, .18, 1.2, HOUT); m.profiel([[.05, .2], [.6, .62], [.6, .92], [.05, .5]], -.02, .02); m.cilinder(.008, .25, STAAL, .05); m.schuif(0, 0, 1.2, () => m.draaiwerk([[.05, 0], [.05, .02], [.035, .05], [0, .06]], { mat: HOUT })); }],
    '021R-51': ['Bordes met twee trapbomen', V, 'z', m => { m.blok(0, 1.1, -1, 1.1, 1.6, 1.76, HOUT); m.blok(-.06, .06, 0, .1, 1.2, 2.9, HOUT); m.profiel([[-1.3, .52], [0, 1.52], [0, 1.82], [-1.3, .82]], -.02, .02); m.profiel([[-1.3, 2.75], [0, 1.72], [0, 2.02], [-1.3, 3.05]], .08, .12); }],
    '024L-58a': ['Trapbalustrade', [30, 16], 'y', m => { trap(m, [['recht', 7]], { W: 1 }); m.blok(7 * AAN, 7 * AAN + 1.8, -1, .05, 8 * OP - .14, 8 * OP, HOUT); const x = 7 * AAN, z = 8 * OP; m.balk([x, 0, z + .95], [x + 1.8, 0, z + .95], .05, .06); for (let i = 1; i < 15; i++) m.blok(x + i * .12 - .012, x + i * .12 + .012, -.012, .012, z, z + .93, HOUT); m.blok(x + 1.72, x + 1.82, -.05, .05, z, z + 1.1, HOUT); }],
    '027R-70': ['Verdreven steektrap met één schuin eind', V, 'y', m => waaier(m, 13, .4, 0)],
    '029R-72': ['Dubbel-scheluwe steektrap, verdreven', V, 'y', m => waaier(m, 13, .4, .4)],
    '029R-73': ['Dubbel-scheluwe steektrap, treden straalsgewijs', V, 'y', m => waaier(m, 13, .55, .55)],
    '032R-80': ['Spiltrappen tussen muren', [48, 26], 'z', m => { spil(m, { n: 16, r: .09, vorm: [-1, 1, -1, 1], hoek: 2 * PI, leuning: false, stoot: true, massief: 0 }); m.blok(1, 1.22, -1, 1.22, 0, 3.8, MUUR); m.blok(-1, 1, 1, 1.22, 0, 3.8, MUUR); }],
    '033R-83': ['Holle ronde spil', [48, 30], 'z', m => spilknoop(m, .24, true)],
    '033R-84': ['Ronde spil met treden', [48, 30], 'z', m => spilknoop(m, .15, false)],
    '036R-93a': ['Trap met onderkwart en verdreven treden', V, 'z', m => trap(m, [['kwart', 6], ['recht', 8]], { W: .95 })],
    '037R-96': ['Trap met onderkwart, dertien treden', V, 'z', m => trap(m, [['kwart', 5], ['recht', 8]])],
    '039L-98': ['Trap met twee kwarten, verdreven', V, 'z', m => trap(m, [['kwart', 6], ['recht', 4], ['kwart', 6]])],
    '039L-99': ['Trap met tussenkwart, verdreven', V, 'z', m => trap(m, [['recht', 5], ['kwart', 5], ['recht', 6]])],
    '045R-112': ['Trap met twee kwarten in een trappenhuis', [215, 26], 'z', m => { const t = 6 * AAN; vloer(m, -1, t + 1, -1, .1); m.blok(-1, t + 1, -1.27, -1.05, -.1, 3.4, MUUR); trap(m, [['kwart', 6], ['recht', 6], ['kwart', 5]], {}); }],
    '061L-140': ['Halfronde trap', [-120, 24], 'z', m => spil(m, { n: 16, r: .75, R: 1.75, hoek: PI, wang: true, boom: true, stoot: true })],
    '062R-145': ['Slingertrap', [-120, 24], 'z', m => spil(m, { n: 17, r: .5, R: 1.5, hoek: 1.35 * PI, wang: true, boom: true, stoot: true })],
    '063R-150': ['Houten wenteltrap met geboorde spil', [30, 18], 'z', m => spil(m, { n: 26, r: .09, R: 1, hoek: 3.3 * PI })],
    '068R-157': ['IJzeren ladder', [35, 14], 'y', m => { for (const y of [0, .45]) { m.balk([0, y, 0], [.9, y, 3.4], .012, .06, { mat: STAAL, op: [1, 0, 0] }); m.balk([.9, y, 3.4], [1.25, y, 3.75], .012, .05, { mat: STAAL }); } for (let i = 1; i < 12; i++) m.balk([.9 * i / 12, 0, 3.4 * i / 12], [.9 * i / 12, .45, 3.4 * i / 12], .022, .022, { mat: STAAL }); }],
    '069L-161': ['Stalen trap met bomen van U-staal', V, 'y', m => staal(m, 9)],
    '069R-168': ['Stalen trap met gevouwen treden en asfalt', V, 'y', m => staal(m, 4, { stoot: true })],
    '070L-170': ['Stalen bordestrap', V, 'z', m => trap(m, [['recht', 8], ['halfbordes'], ['recht', 8]], { mat: STAAL, W: 1.1, dik: .03, stoot: false, boom: .03, paal: false })],
    '071R-176': ['Stalen trap met roostertreden', V, 'y', m => { for (const y of [0, .9]) m.profiel([[-.05, 0], [.12, 0], [2.4, 1.72], [2.4, 1.92], [2.3, 1.92]], y - .006, y + .006, STAAL); for (let i = 0; i < 9; i++) { const x = .1 + i * .26, z = (i + 1) * .2; for (let k = 0; k < 7; k++) m.blok(x + k * .035, x + k * .035 + .005, .01, .89, z - .03, z, STAAL); for (let k = 1; k < 9; k++) m.blok(x, x + .22, k * .1 - .003, k * .1 + .003, z - .02, z - .01, STAAL); } for (const y of [0, .9]) { for (const x of [.1, 1.2, 2.3]) m.balk([x, y, x * .75], [x, y, x * .75 + 1], .03, .03, { mat: STAAL, op: [0, 1, 0] }); m.balk([.1, y, 1.07], [2.3, y, 2.72], .035, .035, { mat: STAAL }); } }],
    '074L-188a': ['Stalen spiltrap', [30, 18], 'z', m => spil(m, { n: 15, r: .05, R: .95, hoek: 2 * PI, mat: STAAL, dik: .02 })],
    '075L-189': ['Stalen spiltrap met boom', [30, 18], 'z', m => spil(m, { n: 24, r: .06, R: 1, hoek: 3 * PI, mat: STAAL, dik: .02, boom: true, stoot: true })],
    '075R-197a': ['Stalen wenteltrap met schalmgat', [-120, 24], 'z', m => spil(m, { n: 17, r: .5, R: 1.5, hoek: 1.25 * PI, mat: STAAL, dik: .02, wang: true, boom: true })],
    '077L-191': ['Open stalen spiltrap', [30, 14], 'z', m => spil(m, { n: 22, r: .045, R: .85, hoek: 2.8 * PI, mat: STAAL, dik: .015 })],
    '078L-200': ['Gietijzeren spiltrap', [30, 18], 'z', m => spil(m, { n: 12, r: .075, R: .85, hoek: 2 * PI, mat: STAAL, dik: .03, stoot: true, op: .2 })],
    '080R-205': ['Gemetseld bordes met trap en boog', V, 'y', m => stoep(m, 6)],
    '080R-206': ['Stenen stoep op boog met leuning', V, 'y', m => { stoep(m, 6); for (let i = 0; i < 6; i++) m.balk([i * .3 + .15, .06, (i + 1) * .17], [i * .3 + .15, .06, (i + 1) * .17 + .9], .022, .022, { mat: STAAL, op: [0, 1, 0] }); m.balk([.15, .06, 1.07], [1.65, .06, 1.92], .04, .04, { mat: STAAL }); m.balk([1.65, .06, 1.92], [3.4, .06, 1.92], .04, .04, { mat: STAAL }); for (const x of [2.1, 2.7, 3.3]) m.balk([x, .06, 1.02], [x, .06, 1.92], .022, .022, { mat: STAAL, op: [0, 1, 0] }); }],
    '080R-207': ['Gemetselde treden met dekplaat', V, 'y', m => { for (let i = 0; i < 4; i++) { m.blok(i * .3, 1.4, 0, 1.2, i * .17, (i + 1) * .17 - .05, STEEN); m.blok(i * .3 - .03, i < 3 ? (i + 1) * .3 + .02 : 1.4, -.02, 1.22, (i + 1) * .17 - .05, (i + 1) * .17, RIB); } }],
    '081R-211': ['Gemetselde bordestrap', [38, 24], 'z', m => { const W = 1.1; vak(m, [-.2, 3.1, -W, W + .3], 3.4); m.blok(-.2, 2, 0, .3, -.1, 1.5, STEEN); trap(m, [['recht', 8], ['halfbordes'], ['recht', 8]], { W, gat: .3, mat: STEEN, massief: .26, boom: 0, leuning: false, paal: false }); }],
    '082L-213': ['Gemetselde wenteltrap', [30, 20], 'z', m => { spil(m, { n: 20, r: .12, R: .95, hoek: 2.5 * PI, mat: STEEN, massief: .3, leuning: false }); }],
    '082R-216': ['Zandstenen bloktreden op stalen balk', V, 'y', m => { for (let i = 0; i < 5; i++) m.profiel([[i * .28 - .02, i * .17], [(i + 1) * .28 + .03, i * .17 + .1], [(i + 1) * .28 + .03, (i + 1) * .17], [i * .28 - .02, (i + 1) * .17]], 0, 1.2, RIB); m.blok(-.1, .5, -.05, 1.25, -.35, 0, MUUR); for (const y of [.15, 1.05]) m.balk([.3, y, -.02], [1.6, y, .77], .06, .12, { mat: STAAL }); }],
    '084L-221': ['Natuurstenen spiltrap in een ronde toren', [30, 26], 'z', m => { spil(m, { n: 18, r: .11, R: 1.1, hoek: 2 * PI, mat: RIB, massief: .2, leuning: false }); m.lichaam((u, v, w) => { const a = .6 + u * PI * 1.1, r = 1.1 + .25 * w; return [r * cos(a), r * sin(a), v * 3.6]; }, 40, 1, MUUR, 'v0 v1 u0 u1'); }],
    '084R-223': ['Trede van een natuurstenen spiltrap', [40, 30], 'z', m => { m.cilinder(.11, .18, RIB); m.plaat([[.05, -.09], [1.2, -.19], [1.32, -.15], [1.32, .17], [1.2, .22], [.05, .09]], 0, .18, RIB); }],
    '084R-224': ['Wenteltrap van natuursteen, vrijdragend', [30, 18], 'z', m => spil(m, { n: 24, r: .1, R: 1.1, hoek: 2.6 * PI, mat: RIB, massief: .24, leuning: false })],
    '085L-226': ['Hardstenen treden met spiegelbinten', [40, 24], 'y', m => hardsteen(m, .05)],
    '085L-227': ['Hardstenen treden met rechte onderkant', [40, 24], 'y', m => hardsteen(m, 0)],
    '085R-231': ['Vrijdragende hardstenen wenteltrap', [30, 20], 'z', m => { spil(m, { n: 22, r: .32, R: 1.2, hoek: 2.2 * PI, mat: RIB, massief: .22, leuning: false, zuil: false }); }],
    '087R-237': ['Betontrap tussen twee bordessen', V, 'y', m => beton1(m)],
    '087R-238': ['Betonnen steektrap', V, 'y', m => { const [x, z] = arm(m, 12, { W: 1.3 }); m.blok(-1, 0, 0, 1.3, -.14, 0, BETON); m.blok(x, x + 1, 0, 1.3, z - .14, z, BETON); }],
    '089R-244': ['Betonnen bordestrap', V, 'z', m => bordesBeton(m, 1)],
    '090L-245a': ['Betonnen trappenhuis over drie verdiepingen', [32, 18], 'z', m => bordesBeton(m, 3)],
    '093R-256_': ['Trap van gevouwen beton', V, 'y', m => { const p = []; for (let i = 0; i < 6; i++) p.push([i * .28, i * .175], [i * .28, (i + 1) * .175]); p.push([1.68, 1.05]); m.profiel([...p, ...p.slice().reverse().map(([x, z]) => [x + .06, z - .06])], 0, 1.2, BETON); }],
    '094L-255': ['Trap langs vier wanden met open schalmgat', [40, 34], 'z', m => trap(m, [['recht', 6], ['kwart', 1], ['recht', 6], ['kwart', 1], ['recht', 6], ['kwart', 1], ['recht', 6]], { W: 1.1, mat: BETON, massief: .24, boom: 0, paal: false })],
    '096L-274': ['Betonnen spiltrap uit losse treden', [30, 20], 'z', m => spil(m, { n: 16, r: .1, R: 1.05, hoek: 2 * PI, mat: BETON, dik: .06 })],
    '096L-275': ['Spiltrap van losse betontreden met leuning', [30, 14], 'z', m => spil(m, { n: 28, r: .09, R: .9, hoek: 4 * PI, mat: BETON, dik: .05 })],
  };
  function waaier(m, n, a, b) { const W = .95, L = n * AAN + a + b, x0 = t => 0, bu = i => i * L / n, bi = i => a + i * (L - a - b) / n; for (let i = 0; i < n; i++) { const z = (i + 1) * OP; m.plaat([[bu(i) - .03, 0], [bu(i + 1), 0], [bi(i + 1), W], [bi(i) - .03, W]], z - .04, z); m.balk([bu(i), 0, z - OP / 2 - .02], [bi(i), W, z - OP / 2 - .02], .02, OP - .04); } const H = n * OP, s = [.0, -.24]; m.profiel([[-.05, 0], [.2, 0], [L, H - .12], [L, H + .18]], -.045, 0); m.profiel([[a - .05, 0], [a + .2, 0], [L - b, H - .12], [L - b, H + .18]], W, W + .045); }
  function spilknoop(m, r, hol) { const n = 14; for (let i = 1; i < n; i++) { const a = i * 2 * PI / n, b = a + 2 * PI / n * 1.05, z = i * .12; m.plaat([[r * cos(a), r * sin(a)], [cos(a), sin(a)], [cos(b), sin(b)], [r * cos(b), r * sin(b)]], z - .04, z); } if (hol) m.ring(r - .04, .04, 0, n * .12 + .3, HOUT); else m.cilinder(r, n * .12 + .3, HOUT); }
  function staal(m, n, { stoot = false } = {}) { const L = n * .25, H = n * .19; for (const y of [0, .95]) { const s = y ? -1 : 1, p = [[-.06, 0], [.2, 0], [L, H - .16], [L, H + .08], [L - .05, H + .08]]; m.profiel(p, y - .005, y + .005, STAAL); } for (let i = 0; i < n; i++) { const x = i * .25, z = (i + 1) * .19; m.blok(x, x + .27, .01, .94, z - .045, z, stoot ? BETON : HOUT); m.blok(x, x + .27, .01, .94, z - .053, z - .045, STAAL); if (stoot) m.blok(x, x + .006, .01, .94, z - .19, z - .05, STAAL); for (const y of [.005, .9]) m.blok(x + .03, x + .24, y, y + .05, z - .062, z - .053, STAAL); } if (!stoot) for (const y of [0, .95]) { for (const x of [.1, L / 2, L - .15]) m.balk([x, y, x * .76 + .05], [x, y, x * .76 + 1], .03, .03, { mat: STAAL, op: [0, 1, 0] }); m.balk([.1, y, 1.07], [L - .15, y, (L - .15) * .76 + 1], .04, .04, { mat: STAAL }); } }
  function stoep(m, n) { const W = 1.4, H = n * .17, x1 = n * .3; for (let i = 0; i < n; i++) m.blok(i * .3 - .02, (i + 1) * .3 + .02, 0, W, (i + 1) * .17 - .06, (i + 1) * .17, RIB); m.blok(x1, x1 + 1.8, 0, W, H - .08, H, RIB);
    const r = .75, cx = x1 + .55, p = [[0, -.4]]; for (let i = 0; i < n; i++) p.push([i * .3, i * .17 + .1], [(i + 1) * .3, i * .17 + .1]); p.push([x1 + 1.8, H - .09], [x1 + 1.8, -.4]); const q = [[cx + r, -.4]]; for (let i = 0; i <= 14; i++) q.push([cx + r * cos(PI * i / 14), -.15 + r * sin(PI * i / 14)]); q.push([cx - r, -.4]); m.profiel([...p, ...q], .02, W - .02, MUUR); }
  function hardsteen(m, prof) { for (let i = 0; i < 5; i++) { const x = i * .29, z = i * .17; m.profiel([[x, z + .02], [x + .04, z], [x + .3, z + .15 - prof], [x + .32, z + .17], [x + .29, z + .17], [x, z + .17]].filter((p, k) => k !== 4), 0, 1.4, RIB); m.blok(x, x + .29, 1.4, 1.62, -.3, z + .17, MUUR); } }
  function beton1(m) { const [x, z] = arm(m, 8, { x: 1, W: 1.3 }); m.blok(-.2, 1, 0, 1.3, -.14, 0, BETON); m.blok(x, x + 1.2, 0, 1.3, z - .14, z, BETON); for (const [a, h] of [[-.42, 0], [x + 1.2, z]]) m.blok(a, a + .22, 0, 1.3, h - .6, h + .4, MUUR); }
  function bordesBeton(m, n) { const W = 1.2, g = .15; for (let k = 0; k < n; k++) m.schuif(0, 0, k * 2.8, () => { m.blok(-1.2, 0, 0, 2 * W + g, -.15, 0, BETON); const [x, z] = arm(m, 8, { W }); m.blok(x, x + 1.2, 0, 2 * W + g, z - .15, z, BETON); arm(m, 8, { x, z, W, y: W + g, kant: -1 }); for (let i = 0; i < 8; i++) m.balk([i * .27 + .13, W - .04, (i + 1) * .175], [i * .27 + .13, W - .04, (i + 1) * .175 + .9], .02, .02, { mat: STAAL, op: [0, 1, 0] }); m.balk([.13, W - .04, 1.07], [2.02, W - .04, 2.3], .04, .04, { mat: STAAL }); }); m.blok(-1.2, 0, 0, 2 * W + g, n * 2.8 - .15, n * 2.8, BETON); }
  B.boek('wattjes-8', F);
})(typeof module === 'object' ? require('./kern.js') : window.boek3d);
