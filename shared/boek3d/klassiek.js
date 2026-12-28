// Klassieke bouworden voor de 3D-modellen: lijstwerk, zuilen, kapitelen, hoofdgestellen, poorten en frontons.
// Maten in modulen: 1 is de dikte van de zuil onderaan. De voorgevel kijkt naar -y.
(function (B) {
  'use strict';
  const { PI, sin, cos, sqrt, hypot, min, max, abs, exp } = Math;
  const { lerp, RIB, HOUT } = B.h;

  // Lijstwerk van onder naar boven: [soort, hoogte, uitsprong]. r = recht (springt eerst), k = kwartrond,
  // h = hol, o = ojief, t = rondstaf, s = holle keel, p = schuin.
  function prof(delen, e = 0) {
    const uit = [[e, 0]]; let z = 0;
    for (const [s, h, d = 0] of delen) {
      if (s === 'r') { e += d; uit.push([e, z, 1], [e, z + h, 1]); }
      else {
        const n = s === 'p' ? 1 : 6;
        for (let i = 1; i <= n; i++) {
          const t = i / n, a = t * PI / 2;
          const [x, y] = s === 'k' ? (d >= 0 ? [d * sin(a), 1 - cos(a)] : [d * (1 - cos(a)), sin(a)]) : s === 'h' ? (d >= 0 ? [d * (1 - cos(a)), sin(a)] : [d * sin(a), 1 - cos(a)])
            : s === 'o' ? [d * (1 - cos(PI * t)) / 2, t] : s === 't' ? [d * sin(PI * t), (1 - cos(PI * t)) / 2] : s === 's' ? [-d * sin(PI * t), t] : [d * t, t];
          uit.push([e + x, z + y * h, i === n ? 1 : 0]);
        }
        if (!'ts'.includes(s)) e += d;
      }
      z += h;
    }
    uit.h = z; uit.e = e; return uit;
  }
  // Lijst om een rechthoek [x0, x1, y0, y1]; `vrij` geeft per zijde of de lijst daar uitspringt.
  function lijst(m, [x0, x1, y0, y1], z, P, vrij = [1, 1, 1, 1], mat = RIB) {
    for (let i = 1; i < P.length; i++) {
      const a = P[i - 1], b = P[i]; if (b[1] - a[1] < 1e-6) continue;
      m.lichaam((u, v, w) => { const e = lerp(a[0], b[0], v); return [lerp(x0 - e * vrij[0], x1 + e * vrij[1], u), lerp(y0 - e * vrij[2], y1 + e * vrij[3], w), z + lerp(a[1], b[1], v)]; }, 1, 1, mat, 'u0 u1' + (b[2] ? ' v1' : '') + (a[2] || i === 1 ? ' v0' : ''));
    }
    return z + P.h;
  }
  const rond = (m, r, z, P, opt) => { m.draaiwerk(P.map(([e, h]) => [r + e, z + h]), opt); return z + P.h; };

  const LEEST = { // hoogten in modulen: zuil met voet en kapiteel, bovendikte, aantal groeven, delen van het hoofdgestel
    toscaans: { H: 7, top: .78, groef: 0, arch: .5, fries: .55, kap: .5 },
    dorisch: { H: 8, top: .8, groef: 20, arch: .5, fries: .75, kap: .5 },
    ionisch: { H: 9, top: .83, groef: 24, arch: .6, fries: .6, kap: .45 },
    romeins: { H: 10, top: .85, groef: 24, arch: .7, fries: .65, kap: 1.17 },
    korinthisch: { H: 10, top: .86, groef: 24, arch: .7, fries: .65, kap: 1.17 }
  };
  const VOET = {
    toscaans: [['r', .22, .18], ['t', .2, .0]], attisch: [['t', .15, .07], ['r', .03, -.02], ['s', .1, .06], ['r', .03, -.02], ['t', .1, .06], ['r', .04, -.05]]
  };
  function voet(m, orde, z = 0) {
    lijst(m, [-.68, .68, -.68, .68], z, prof([['r', .17]])); z += .17;
    if (orde === 'toscaans' || orde === 'dorisch') { m.draaiwerk(prof([['t', .2, .1]], .57).map(([e, h]) => [e, z + h])); z += .2; if (orde === 'dorisch') { m.draaiwerk(prof([['t', .09, .05]], .54).map(([e, h]) => [e, z + h])); z += .09; } m.draaiwerk([[.55, z], [.55, z + .05], [.5, z + .13]]); return z + .13; }
    m.draaiwerk(prof(VOET.attisch, .6).map(([e, h]) => [e, z + h])); z += .45; m.draaiwerk([[.55, z], [.52, z + .04], [.5, z + .1]]); return z + .1;
  }
  // Schacht met zwelling en groeven; `half` laat het onderste derde glad.
  function schacht(m, z0, z1, top, groef, { glad = 0 } = {}) {
    const n = groef ? groef * 5 : 48, L = z1 - z0, r = t => t < 1 / 3 ? .5 : lerp(.5, top / 2, ((t - 1 / 3) / (2 / 3)) ** 1.6);
    m.lichaam((u, v, w) => {
      const a = 2 * PI * u, k = groef ? ((u * groef) % 1 + 1) % 1 : 0, in_ = groef && k > .1 && k < .9 ? sin(PI * (k - .1) / .8) : 0, eind = min(1, max(0, (min(v - glad, 1 - v) * L - .06) / .1));
      const R = (r(v) - .035 * in_ * sqrt(eind)) * w; return [R * cos(a), R * sin(a), z0 + L * v];
    }, n, groef ? 40 : 16, RIB, '');
  }
  // Voluut: een opgerolde band in het vlak x-z, dik van y0 tot y1.
  function voluut(m, cx, cz, R, y0, y1, kant = 1, { slag = 2.6, begin = PI / 2 } = {}) {
    const q = .8 / (2 * PI) * 1.05, r = a => R * exp(-q * a);
    m.lichaam((u, v, w) => { const a = 2 * PI * u; return [cx + R * .78 * w * cos(a), lerp(y0 + .035, y1 - .035, v), cz + R * .78 * w * sin(a)]; }, 32, 1, RIB, '');
    m.lichaam((u, v, w) => { const a = u * slag * 2 * PI, h = begin + kant * a, d = lerp(.76, 1, w) * r(a); return [cx + d * cos(h), lerp(y0, y1, v), cz + d * sin(h)]; }, 90, 1, RIB, 'v0 v1');
    m.lichaam((u, v, w) => { const a = 2 * PI * u; return [cx + R * .16 * w * cos(a), lerp(y0 - .02, y1 + .02, v), cz + R * .16 * w * sin(a)]; }, 24, 1, RIB, 'v0 v1');
  }
  // Blad dat tegen de klok van het kapiteel opkrult.
  function blad(m, hoek, r, z, h, b, krul = .2) {
    m.draai(hoek, () => m.lichaam((u, v, w) => {
      const s = 2 * u - 1, t = v, breed = b * (.75 + .5 * sin(PI * min(1, t * 1.05)) * .6) * (t > .7 ? sqrt(max(.02, 1 - ((t - .7) / .32) ** 2)) : 1), nerf = .018 * cos(s * PI * 5) - .03 * s * s, om = max(0, t - .62) / .38;
      return [r + .02 + nerf + .05 * w + krul * om * om, s * breed / 2, z + h * (t < .8 ? t : .8 + .2 * sin((t - .8) / .2 * PI * .75))];
    }, 20, 14, RIB, ''));
  }
  function holplaat(b, uit = .12, n = 8) { // dekplaat met holle zijden en afgesneden hoeken
    const p = []; for (let k = 0; k < 4; k++) for (let i = 0; i <= n; i++) { const t = lerp(-1, 1, i / n) * .9, d = b - uit * (1 - (t / .9) ** 2), a = k * PI / 2; p.push([d * cos(a) - t * b * sin(a), d * sin(a) + t * b * cos(a)]); } return p;
  }
  function kapiteel(m, orde, z) {
    const R = LEEST[orde].top / 2;
    if (orde === 'toscaans' || orde === 'dorisch') {
      z = rond(m, R, z - .08, prof([['t', .08, .06]])); z = rond(m, R, z, prof([['r', .16], ['r', .04, .03], ['r', .03, .02], ['k', .13, .13]]));
      if (orde === 'dorisch') m.rond(8, PI / 8, () => m.lichaam((u, v, w) => { const a = 2 * PI * u; return [R + .03 * w, .055 * v * cos(a), z - .28 + .055 * v * sin(a)]; }, 12, 1, RIB, 'v1'));
      return lijst(m, [-R - .16, R + .16, -R - .16, R + .16], z, prof(orde === 'dorisch' ? [['r', .1], ['o', .05, .05], ['r', .03, .01]] : [['r', .16, .01]]));
    }
    if (orde === 'ionisch') {
      const t0 = z; z = rond(m, R, z - .06, prof([['t', .06, .05]])); z = rond(m, R, z, prof([['k', .16, .12]]));
      m.blok(-.56, .56, -.42, .42, z, z + .14, RIB);
      for (const s of [-1, 1]) voluut(m, s * .52, t0 - .02, .29, -.46, .46, -s);
      return lijst(m, [-.56, .56, -.5, .5], z + .14, prof([['o', .06, .06], ['r', .03, .01]]));
    }
    const h = 1, b = [[R, z], [R + .01, z + .3], [R + .03, z + .6], [R + .1, z + .85], [R + .19, z + h]];
    rond(m, R, z - .07, prof([['t', .07, .055]])); m.draaiwerk(b);
    for (let i = 0; i < 8; i++) { blad(m, i * PI / 4, R, z, .42, .36, .15); blad(m, (i + .5) * PI / 4, R + .015, z, .72, .38, .19); }
    const hoeken = f => m.rond(4, PI / 4, f);
    if (orde === 'romeins') { rond(m, R + .08, z + .74, prof([['t', .06, .04], ['k', .16, .14]])); hoeken(() => voluut(m, R + .33, z + .76, .24, -.09, .09, -1)); }
    else { hoeken(() => { voluut(m, R + .36, z + .87, .13, -.06, .06, -1); m.lichaam((u, v, w) => { const t = v; return [R + .02 + .3 * t * t + .05 * w, (u - .5) * .12, z + .5 + .42 * t]; }, 1, 10, RIB, 'u0 u1'); }); m.rond(4, 0, () => { for (const s of [-1, 1]) m.met(([x, y, zz]) => [y, x, zz], () => voluut(m, s * .1, z + .86, .09, R + .12, R + .19, s)); }); }
    m.plaat(holplaat(.7), z + h, z + h + .1, RIB); m.plaat(holplaat(.75), z + h + .1, z + h + .17, RIB);
    m.rond(4, 0, () => { m.schuif(.6, 0, z + h + .06, () => m.lichaam((u, v, w) => { const a = 2 * PI * u, r = .1 * v * (1 + .18 * cos(5 * a)); return [.07 * w * (1 - v * v * .7), r * cos(a), r * sin(a)]; }, 40, 4, RIB, '')); });
    return z + h + .17;
  }
  // Hele zuil op hoogte z; geeft de bovenkant van het kapiteel.
  function zuil(m, orde, x = 0, y = 0, z = 0, { H = LEEST[orde].H, groef = 0, kort = 0 } = {}) {
    const L = LEEST[orde]; let top;
    m.schuif(x, y, z, () => { const a = voet(m, orde); schacht(m, a, H - L.kap, L.top, groef === true ? L.groef : groef); top = kapiteel(m, orde, H - L.kap); });
    return z + top;
  }
  const VOETSTUK = { toscaans: 2.1, dorisch: 2.3, ionisch: 2.5, romeins: 2.7, korinthisch: 2.8 };
  function voetstuk(m, orde, x = 0, y = 0, z = 0, { h = VOETSTUK[orde], paneel = 0 } = {}) {
    const rijk = orde !== 'toscaans', onder = prof(rijk ? [['r', .22, .2], ['t', .08, .02], ['h', .1, -.1], ['r', .04, -.04]] : [['r', .3, .12], ['p', .06, -.1]]), boven = prof(rijk ? [['r', .04, .03], ['h', .08, .07], ['r', .1, .06], ['o', .06, .04], ['r', .03, .01]] : [['h', .1, .08], ['r', .12, .04]]);
    const r = [x - .7, x + .7, y - .7, y + .7]; lijst(m, r, z, onder); const a = z + onder.h, b = z + h - boven.h;
    if (paneel) m.schuif(x, y, 0, () => { m.blok(-.66, .66, -.66, .66, a, b, RIB); m.rond(4, 0, () => { m.blok(.66, .7, -.7, -.5, a, b, RIB); m.blok(.66, .7, .5, .7, a, b, RIB); m.blok(.66, .7, -.5, .5, a, a + .2, RIB); m.blok(.66, .7, -.5, .5, b - .2, b, RIB); }); });
    else m.blok(...r, a, b, RIB);
    return lijst(m, r, b, boven);
  }
  // Hoofdgestel op de rechthoek van de architraaf.
  function hoofdgestel(m, orde, vak, z, { vrij = [1, 1, 1, 1], as = [] } = {}) {
    const L = LEEST[orde], [x0, x1, y0, y1] = vak, V = { toscaans: [['r', .42], ['r', .08, .05]], dorisch: [['r', .2], ['r', .22, .03], ['r', .08, .04]], ionisch: [['r', .14], ['r', .17, .025], ['r', .19, .025], ['o', .07, .06], ['r', .03, .01]] }[orde] || [['r', .16], ['t', .03, .015], ['r', .19, .03], ['t', .03, .015], ['r', .19, .03], ['o', .07, .06], ['r', .03, .01]];
    z = lijst(m, vak, z, prof(V), vrij); const f = z, bol = orde === 'ionisch';
    z = lijst(m, vak, z, bol ? prof([['t', L.fries, .08]]) : prof([['r', L.fries, .02]]), vrij);
    // Rij blokjes langs de zijden die uitspringen.
    const rij = (e, stap, b, d, za, zb, wat) => { const doe = (l, P, v) => { if (!v) return; const n = max(1, Math.round(l / stap)); for (let i = 0; i <= n; i++) P(l * i / n); }; const een = wat || ((mm) => mm.blok(-b / 2, b / 2, -d, 0, za, zb, RIB));
      doe(x1 - x0 + 2 * e - b, t => m.schuif(x0 - e + b / 2 + t, y0 - e, 0, () => een(m)), vrij[2]);
      doe(y1 - y0 + (vrij[3] ? 2 : 1) * e - b, t => m.schuif(x0 - e, y0 - e + b / 2 + t, 0, () => m.draai(-PI / 2, () => een(m))), vrij[0]); };
    if (orde === 'dorisch') { const zf = f, h = L.fries, tri = mm => { for (const s of [-1, 0, 1]) mm.blok(s * .17 - .06, s * .17 + .06, -.05, .01, zf, zf + h - .06, RIB); mm.blok(-.25, .25, -.03, .01, zf, zf + h, RIB); mm.blok(-.27, .27, -.07, .01, zf + h - .06, zf + h, RIB); for (let i = 0; i < 6; i++) mm.schuif(-.2 + .08 * i, -.09, zf - .16, () => mm.draaiwerk([[.032, 0], [.02, .08]], { n: 8 })); mm.blok(-.25, .25, -.1, 0, zf - .08, zf - .04, RIB); }; rij(.02, 1.25, .5, 0, 0, 0, tri); }
    const K = { toscaans: [[['o', .12, .1], ['r', .04, .03], ['k', .1, .1], ['r', .16, .22], ['r', .04, .02], ['k', .12, .12]]], dorisch: [[['r', .08, .06], ['h', .07, .06]], [['r', .14, .02]], [['r', .03, .1], ['r', .16, .22], ['o', .06, .05], ['h', .11, .1], ['r', .04, .01]]], ionisch: [[['o', .08, .06], ['r', .03, .02]], [['r', .14, .02]], [['k', .09, .1], ['r', .15, .2], ['o', .05, .04], ['r', .02, .01], ['o', .13, .12], ['r', .04, .01]]] }[orde] || [[['o', .08, .06], ['r', .03, .02], ['r', .1, .04], ['k', .08, .07]], [['r', .17, .02]], [['r', .03, .26], ['r', .15, .05], ['o', .05, .04], ['r', .02, .01], ['o', .15, .13], ['r', .04, .01]]];
    let e = .02; K.forEach((d, i) => { const P = prof(d, e); const z0 = z; z = lijst(m, vak, z, P, vrij); e = P.e;
      if (i === 1) orde === 'romeins' || orde === 'korinthisch' ? rij(e, .62, .2, .22, z0 + .02, z0 + .17, mm => mm.prisma([[0, 0], [.17, 0], [.23, .05], [.23, .15], [0, .15]], (d, h, w) => [.2 * (w - .5), -d, z0 + .02 + h], RIB)) : rij(e, .16, .1, .08, z0, z0 + .13); });
    return { z, uit: e };
  }
  // Fronton op de kroonlijst: driehoek of boog.
  function fronton(m, x0, x1, y0, y1, z, { hoog = (x1 - x0) * .215, uit = .3, soort = 'recht', dik = .32 } = {}) {
    const c = (x0 + x1) / 2, h = (x1 - x0) / 2;
    if (soort === 'recht') {
      m.profiel([[x0 + dik, z], [x1 - dik, z], [c, z + hoog - dik * .4]], y0 + uit, y1, RIB);
      const a = Math.atan2(hoog, h), P = [[0, .3], [.09, .22], [.1, .1], [.26, .06], [.28, 0], [dik, 0]];
      for (const s of [-1, 1]) for (let i = 1; i < P.length; i++) { const d0 = P[i - 1][0], d1 = P[i][0], in_ = max(P[i][1], P[i - 1][1]) === P[i - 1][1] ? P[i][1] : P[i - 1][1]; const v = k => k / cos(a);
        m.profiel([[c + s * h, z], [c, z + hoog + dik * .6 - v(dik - d1)], [c, z + hoog + dik * .6 - v(dik - d0)], [c + s * h, z + .001 + (d1 - d0)]].map(([x, q]) => [x, q]), y0 + uit * (1 - i / (P.length - 1)), y1, RIB); }
    } else {
      const f = hoog, R = (h * h + f * f) / (2 * f), a0 = Math.asin(min(1, h / R)), pt = (t, d) => { const a = lerp(-a0, a0, t); return [c + (R - d) * sin(a), z + f - R + (R - d) * cos(a)]; };
      const seg = []; for (let i = 0; i <= 28; i++) { const q = pt(i / 28, dik); if (q[1] >= z - 1e-6) seg.push(q); } m.profiel([[seg[0][0], z], ...seg.slice(1, -1), [seg.at(-1)[0], z]].filter((q, i, l) => !i || hypot(q[0] - l[i - 1][0], q[1] - l[i - 1][1]) > 1e-4), y0 + uit, y1, RIB);
      const D = [0, .09, .14, .24, dik]; for (let i = 1; i < D.length; i++) m.lichaam((u, v, w) => { const [x, q] = pt(u, lerp(D[i], D[i - 1], w)); return [x, lerp(y0 + uit * (i - 1) / 3.2, y1, v), max(z, q)]; }, 36, 1, RIB, 'v0');
    }
  }
  // Boog in een muur van x0 tot x1: halve opening r om x = 0, geboorte op zi, muur van y0 tot y1 tot hoogte H.
  function boogmuur(m, r, zi, H, breed, y0, y1, { lijst: uit = .06, imposten = true, sluitsteen = true } = {}) {
    for (const s of [-1, 1]) { m.blok(s * r, s * breed, y0, y1, 0, H, RIB); m.lichaam((u, v, w) => { const a = PI / 2 * u; return [s * r * cos(a), lerp(y0, y1, w), lerp(zi + r * sin(a), H, v)]; }, 20, 1, RIB, 'v0'); }
    for (const [d0, d1, e] of [[0, .16, uit * .6], [.16, .3, uit], [.3, .37, uit * 1.6]]) m.lichaam((u, v, w) => { const a = PI * u, R = r + lerp(d0, d1, v); return [R * cos(a), lerp(y0 - e, y0, w), zi + R * sin(a)]; }, 40, 1, RIB, 'v0 v1');
    if (imposten) for (const s of [-1, 1]) lijst(m, [min(s * r, s * breed), max(s * r, s * breed), y0, y1], zi - .3, prof([['r', .08, .03], ['h', .07, .05], ['r', .1, .03], ['r', .05, .03]]));
    if (sluitsteen) m.profiel([[-.14, zi + r - .03], [.14, zi + r - .03], [.24, H], [-.24, H]], y0 - .2, y0 + .05, RIB);
  }
  // Omlijsting van een opening b x h met trappen [breedte, uitsprong] van binnen naar buiten.
  function omlijsting(m, b, h, y, trappen, oren = 0) {
    let d = 0; for (const [w, e] of trappen) {
      const x = b / 2 + d; for (const s of [-1, 1]) m.profiel([[s * x, 0], [s * (x + w), 0], [s * (x + w), h + d + w], [s * x, h + d]], y - e, y + .25, RIB);
      m.profiel([[-x, h + d], [x, h + d], [x + w, h + d + w], [-x - w, h + d + w]], y - e, y + .25, RIB); d += w;
    }
    if (oren) for (const s of [-1, 1]) m.blok(s * (b / 2 + d - .05), s * (b / 2 + d + oren), y - trappen.at(-1)[1], y + .25, h + d - .9, h + d, RIB);
    return d;
  }
  // Paneeldeur in twee vleugels.
  function deur(m, b, h, y, rijen, mat = HOUT) {
    const w = b / 2, st = .16; for (const s of [-1, 1]) {
      const X = (a, c) => [min(s * a, s * c), max(s * a, s * c)]; m.blok(...X(.008, w), y, y + .1, 0, h, mat);
      m.blok(...X(.008, st), y - .06, y, 0, h, mat); m.blok(...X(w - st, w), y - .06, y, 0, h, mat);
      let z = 0; const vrij = h - (rijen.length + 1) * st * 1.2, som = rijen.reduce((a, c) => a + c, 0);
      for (const r of [...rijen, 0]) { m.blok(...X(st, w - st), y - .06, y, z, z + st * 1.2, mat); z += st * 1.2; if (r) { const k = vrij * r / som, [p, q] = X(st, w - st); m.lichaam((u, v, t) => { const e = lerp(0, .07, t); return [lerp(p + .06 + e, q - .06 - e, u), y - .045 * t, lerp(z + .06 + e, z + k - .06 - e, v)]; }, 1, 1, mat); z += k; } }
    }
  }
  // Console met twee voluten, plat tegen de muur: zijaanzicht in y-z.
  function console_(m, x, b, y, z, h, uit) {
    m.met(([p, q, r]) => [x + q, y - p, r], () => { const P = []; for (let i = 0; i <= 24; i++) { const t = i / 24; P.push([uit * (.3 + .7 * t ** 1.6 + .16 * sin(2 * PI * t)), z + h * t]); } m.profiel([[0, z], ...P, [0, z + h]], -b / 2, b / 2, RIB); voluut(m, uit * .72, z + h - uit * .42, uit * .42, -b / 2 - .03, b / 2 + .03, 1); voluut(m, uit * .3, z + uit * .15, uit * .24, -b / 2 - .03, b / 2 + .03, -1); });
  }
  // Kapiteel uit de opgebouwde platen: onderkant, straal bij de hals, hoogte en straal in de diepte.
  B.elementen.kapiteel = (m, orde, x, y, [z, r, h, ry]) => { const R = LEEST[orde].top / 2, H = { toscaans: .43, dorisch: .45, ionisch: .39, romeins: 1.17, korinthisch: 1.17 }[orde]; m.met(([a, b, c]) => [x + a * r / R, y + b * ry / R, z + c * h / H], () => kapiteel(m, orde, 0)); };
  B.klassiek = { prof, lijst, rond, voet, schacht, voluut, blad, kapiteel, zuil, voetstuk, hoofdgestel, fronton, boogmuur, omlijsting, deur, console: console_, LEEST, VOETSTUK };
})(typeof module === 'object' ? require('./kern.js') : window.boek3d);
