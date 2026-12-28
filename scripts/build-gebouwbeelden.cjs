/**
 * build-gebouwbeelden.cjs
 *
 * Maakt de plaatjes van gebouwen op de Academy en de wiki (shared/assets/academy/gebouwen/*.webp).
 * Vijf gebouwen komen van de detailpagina (academy/details/gebouw.js) en de gevel van
 * /academy/dordtse-gevel/; de stal, het kantoor, het gemaal
 * en de brug staan hieronder. Alles wordt getekend met library/viewer.js, dus één stijl.
 *
 * Nodig: playwright. Chromium schrijft zelf webp. Draai een webserver in de hoofdmap en dan:
 *
 *   node scripts/build-gebouwbeelden.cjs http://localhost:4500 [naam …]
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const UIT = path.join(__dirname, '..', 'shared', 'assets', 'academy', 'gebouwen');
const [HOST = 'http://localhost:4500', ...keuze] = process.argv.slice(2);

// Naam -> knop op de detailpagina, of 0 voor een eigen model uit MODELLEN hieronder.
const BEELDEN = { rijwoningen: 'Seriematige woningbouw', villa: 'Villabouw', verbouw: 'Verbouw', appartementen: 'Appartementen', hal: 'Hallenbouw', gevel: 'gevel', stal: 0, kantoor: 0, gemaal: 0, brug: 0 };

/** Draait in de pagina: maten in millimeters, x is de lengte, y de diepte (voor is negatief), z de hoogte. */
async function teken({ naam, breed, hoog }) {
  const { viewer } = await import('/library/viewer.js');
  const KLEUR = {
    beton: [0.74, 0.74, 0.73], prefab: [0.62, 0.62, 0.62], gietwerk: [0.7, 0.7, 0.69], metselwerk: [0.64, 0.33, 0.23], isolatie: [0.96, 0.88, 0.5], dak: [0.32, 0.33, 0.36], kozijn: [0.95, 0.95, 0.93], ruit: [0.58, 0.79, 0.84],
    grond: [0.82, 0.76, 0.66], hout: [0.8, 0.62, 0.4], gevelhout: [0.62, 0.46, 0.31], zink: [0.62, 0.65, 0.68], deur: [0.2, 0.33, 0.3], menie: [0.74, 0.24, 0.14], gras: [0.56, 0.66, 0.4], water: [0.42, 0.63, 0.74], asfalt: [0.36, 0.37, 0.4], streep: [0.97, 0.97, 0.95], stro: [0.93, 0.79, 0.42],
  };
  const DOORZICHT = { ruit: 0.45, water: 0.72, grond: 0.4 };
  const looks = new Map(Object.entries(KLEUR).map(([k, colour]) => [`beeld/${k}`, { colour, opacity: DOORZICHT[k] || 1 }]));
  let n = 0;
  /** Een doorsnede in het vlak y-z, over een lengte in x. */
  const vorm = (k, x0, x1, punten) => {
    const opp = punten.reduce((s, [a, b], i) => { const [c, d] = punten[(i + 1) % punten.length]; return s + a * d - c * b; }, 0);
    n += 1;
    return { kind: 'extrusion', id: `${k}-${n}`, part: k, material: `beeld/${k}`, x0, length: x1 - x0, outline: opp > 0 ? punten : [...punten].reverse(), holes: [] };
  };
  const blok = (k, x0, x1, y0, y1, z0, z1) => vorm(k, x0, x1, [[y0, z0], [y1, z0], [y1, z1], [y0, z1]]);

  const MODELLEN = {
    stal() { // ligboxenstal: open zijgevels, open nok, mestkelder onder de vloer
      const u = [], L = 30000, B = 18000, H = 3600, M = B / 2, TAN = 0.36, OPEN = 10000;
      const z = (y) => H + Math.min(y, B - y) * TAN;
      const schuin = (k, x0, x1, y0, y1, a, b) => vorm(k, x0, x1, [[y0, z(y0) + a], [y1, z(y1) + a], [y1, z(y1) + b], [y0, z(y0) + b]]);
      u.push(blok('beton', 0, L, 0, B, -2300, -2050), blok('beton', 0, L, 0, 250, -2050, -250), blok('beton', 0, L, B - 250, B, -2050, -250), blok('beton', 0, L, 5800, 6000, -2050, -250), blok('beton', 0, L, 12000, 12200, -2050, -250), blok('beton', L - 250, L, 250, B - 250, -2050, -250));
      u.push(blok('gietwerk', 0, L, 0, B, -250, 0), blok('grond', -2500, L + 2500, -3500, -50, -2300, -150), blok('grond', L + 50, L + 2500, -50, B + 2500, -2300, -150), blok('grond', -2500, L + 50, B + 50, B + 2500, -2300, -150));
      for (let x = 150; x <= L; x += 4950) {
        for (const y of [100, 5900, 11900, B - 300]) u.push(blok('menie', x - 90, x + 90, y, y + 200, 0, z(y + 100) - 200));
        u.push(schuin('menie', x - 80, x + 80, 0, M - 300, -330, -30), schuin('menie', x - 80, x + 80, M + 300, B, -330, -30));
      }
      for (let y = 200; y < M - 400; y += 1650) u.push(schuin('hout', -200, L + 200, y, y + 90, -30, 150), schuin('hout', -200, L + 200, B - y - 90, B - y, -30, 150));
      u.push(schuin('dak', OPEN, L + 500, -900, M - 700, 150, 230), schuin('dak', 5000, L + 500, M + 700, B + 900, 150, 230));
      u.push(blok('beton', OPEN, L, -120, 40, 0, 1100), blok('beton', 0, L, B - 40, B + 120, 0, 1100), blok('gevelhout', OPEN, L, -100, 0, 2900, H - 60));
      const top = [[0, 0], [B, 0], [B, z(B) + 130], [M + 700, z(M + 700) + 130], [M - 700, z(M - 700) + 130], [0, z(0) + 130]];
      u.push(vorm('gevelhout', L, L + 100, top));
      for (let x = 900; x < L - 1500; x += 1200) for (const y of [2400, 14600]) u.push(blok('zink', x, x + 50, y, y + 2300, 950, 1010), blok('zink', x, x + 50, y + 2250, y + 2300, 0, 1000));
      for (const y of [2400, 14600]) u.push(blok('stro', 600, L - 1000, y, y + 2300, 0, 140));
      u.push(blok('zink', 300, L - 700, 7200, 7260, 1050, 1110), blok('zink', 300, L - 700, 10740, 10800, 1050, 1110));
      for (let x = 1200; x < L - 2500; x += 3400) u.push(blok('stro', x, x + 1900, 8300, 9600, 0, 700));
      return u;
    },
    kantoor() { // vier lagen met kolommen, vloeren en een glasgevel
      const u = [], L = 27000, B = 15000, V = 3700, N = 4, X = 9000, Y = 7500;
      u.push(blok('grond', -2500, L + 2500, B, B + 2500, -1200, -100), blok('grond', L, L + 2500, -3500, B, -1200, -100), blok('beton', 0, L, 0, B, -500, 0));
      for (let i = 0; i < N; i += 1) {
        const z = i * V, t = z + V;
        for (let x = 300; x <= L; x += 6600) for (const y of [300, 7300, B - 700]) u.push(blok('prefab', x, x + 400, y, y + 400, z, t - 320));
        u.push(blok('beton', X, L, 0, Y, t - 320, t), blok('beton', 0, L, Y, B, t - 320, t));
        if (i < 3) u.push(blok('beton', 0, X, 0, Y, t - 320, t));
        u.push(blok('metselwerk', 18000, 18250, 5000, 11000, z, t - 320), blok('metselwerk', 22750, 23000, 5000, 11000, z, t - 320), blok('metselwerk', 18250, 22750, 10750, 11000, z, t - 320));
        const voor = (a, b, y0, y1) => { u.push(blok('ruit', a, b, y0 + 60, y0 + 90, z, t - 320), blok('gevelhout', a, b, y0 - 40, y1, t - 480, t + 260)); for (let x = a; x <= b; x += 1500) u.push(blok('kozijn', x - 45, x + 45, y0, y1, z, t)); };
        voor(X, L, -200, -20); voor(0, L, B + 20, B + 200);
        u.push(blok('ruit', L + 60, L + 90, 0, B, z, t - 320), blok('gevelhout', L + 20, L + 240, -240, B + 240, t - 480, t + 260));
        for (let y = 0; y <= B; y += 1500) u.push(blok('kozijn', L + 20, L + 200, y - 45, y + 45, z, t));
        for (let x = 1500; x < 8000; x += 3000) for (const y of [1500, 9500]) if (i < 3) u.push(blok('hout', x, x + 1600, y, y + 800, z + 700, z + 760), blok('zink', x + 100, x + 1500, y + 300, y + 500, z, z + 700));
      }
      const T = N * V;
      u.push(blok('isolatie', X, L, 0, Y, T, T + 160), blok('isolatie', 0, L, Y, B, T, T + 160), blok('dak', X + 400, L, 0, Y + 400, T + 160, T + 180), blok('dak', 400, L, Y + 400, B, T + 160, T + 180));
      u.push(blok('zink', 13000, 16500, 9000, 11500, T + 400, T + 2100), blok('zink', 18000, 23000, 5000, 11000, T + 180, T + 2600));
      for (let x = 11000; x < 25000; x += 1900) u.push(vorm('dak', x, x + 1600, [[900, T + 250], [2700, T + 900], [2700, T + 960], [900, T + 310]]));
      return u;
    },
    gemaal() { // een gemaal in de dijk: links hoog water, voor laag water
      const u = [], L = 34000, A = 12000, C = 22000;
      const dijk = [[-9000, -3200], [-5500, 0], [0, 3000], [4000, 3000], [11000, -400], [15000, -3200]];
      for (const [a, b] of [[0, A], [C, L]]) u.push(vorm('grond', a, b, [[-20000, -5200], [22000, -5200], [22000, -3200], [-20000, -3200]]), vorm('gras', a, b, dijk));
      for (const [a, b] of [[0, A], [C, L]]) u.push(blok('asfalt', a, b, 600, 3400, 3000, 3060));
      u.push(blok('grond', A, C, -20000, 22000, -5200, -3200));
      u.push(blok('water', 0, L, -20000, -9000, -3200, -1600), blok('water', A, C, -9000, -7000, -3200, -1600), blok('water', 0, L, 11500, 22000, -3200, 900));
      // de betonnen bak met wanden, vloer en persleidingen
      u.push(blok('beton', A - 500, A, -9500, 13500, -4200, 3300), blok('beton', C, C + 500, -9500, 13500, -4200, 3300), blok('beton', A, C, -9500, 13500, -4200, -3200), blok('beton', 16700, 17300, -9500, -1000, -3200, 1800));
      u.push(blok('beton', A, C, -7000, 13500, 2700, 3300));
      for (const x of [A + 300, 17600]) { for (let i = 0; i < 9; i += 1) u.push(blok('zink', x + 200 + i * 430, x + 260 + i * 430, -8300, -8200, -3200, 1500)); u.push(blok('menie', x, x + 4000, -8400, -8150, 1500, 1750)); }
      for (const x of [A + 1400, 18700]) u.push(blok('deur', x, x + 1700, 11300, 13400, -2500, 900));
      // het gebouw erop
      const [x0, x1, y0, y1, z0, z1] = [12500, 21500, -5200, 3800, 3300, 7000];
      u.push(blok('metselwerk', x0, x1, y1 - 300, y1, z0, z1), blok('metselwerk', x1 - 300, x1, y0, y1, z0, z1));
      const raam = [[13600, 15200], [16200, 17800], [18800, 20400]];
      let v = x0; for (const [a, b] of raam) { u.push(blok('metselwerk', v, a, y0, y0 + 300, z0, z1), blok('metselwerk', a, b, y0, y0 + 300, z0, z0 + 700), blok('metselwerk', a, b, y0, y0 + 300, z1 - 500, z1), blok('kozijn', a, b, y0 + 100, y0 + 160, z0 + 700, z0 + 800), blok('kozijn', a, a + 90, y0 + 90, y0 + 170, z0 + 700, z1 - 500), blok('kozijn', b - 90, b, y0 + 90, y0 + 170, z0 + 700, z1 - 500), blok('ruit', a, b, y0 + 130, y0 + 150, z0 + 700, z1 - 500)); v = b; }
      u.push(blok('metselwerk', v, x1, y0, y0 + 300, z0, z1), blok('metselwerk', x0, x0 + 300, y0, -1900, z0, z1), blok('metselwerk', x0, x0 + 300, 500, y1, z0, z1), blok('metselwerk', x0, x0 + 300, -1900, 500, z0 + 2700, z1), blok('deur', x0 + 80, x0 + 180, -1900, 500, z0, z0 + 2700));
      const m = (y0 + y1) / 2;
      u.push(vorm('metselwerk', x0, x0 + 300, [[y0, z1], [y1, z1], [m, z1 + 3300]]), vorm('metselwerk', x1 - 300, x1, [[y0, z1], [y1, z1], [m, z1 + 3300]]));
      u.push(vorm('dak', x0 - 400, x1 + 400, [[y0 - 500, z1 - 330], [m, z1 + 3400], [m, z1 + 3640], [y0 - 500, z1 - 90]]), vorm('dak', x0 - 400, x1 + 400, [[y1 + 500, z1 - 330], [m, z1 + 3400], [m, z1 + 3640], [y1 + 500, z1 - 90]]));
      return u;
    },
    brug() { // viaduct over een weg: landhoofden, pijlers, liggers en een dek
      const u = [], W = 11000, E = 25000, H = 6200;
      u.push(blok('grond', -9000, W + 9000, -E - 9000, E + 9000, -1500, 0));
      for (const s of [1, -1]) {
        const k = (y, z) => [s * y, z];
        u.push(vorm('gras', -4200, W + 4200, [k(19000, 0), k(E + 9000, 0), k(E + 9000, H - 700), k(E - 500, H - 700)]), vorm('beton', -200, W + 200, [k(E - 1800, H - 2600), k(E + 200, H - 2600), k(E + 200, H + 1050), k(E - 500, H + 1050), k(E - 500, H - 500), k(E - 1800, H - 500)]));
        u.push(vorm('asfalt', 700, W - 700, [k(E + 200, H - 700), k(E + 9000, H - 700), k(E + 9000, H + 1050), k(E + 200, H + 1050)]));
        for (const x of [900, 4600, 8300]) u.push(blok('prefab', x, x + 1200, ...(s > 0 ? [7200, 8600] : [-8600, -7200]), 0, H - 1300));
        u.push(blok('prefab', 200, W - 200, ...(s > 0 ? [6900, 8900] : [-8900, -6900]), H - 1300, H - 500));
        u.push(blok('asfalt', -9000, W + 9000, ...(s > 0 ? [1200, 6300] : [-6300, -1200]), 0, 60));
        for (let x = -8600; x < W + 8500; x += 2600) u.push(blok('streep', x, x + 1300, ...(s > 0 ? [3680, 3820] : [-3820, -3680]), 60, 75));
      }
      for (let x = 500; x < W - 1000; x += 1750) u.push(blok('beton', x, x + 1000, -E + 500, E - 500, H - 500, H + 550));
      u.push(blok('beton', 0, W, -E + 500, E - 500, H + 550, H + 850), blok('asfalt', 700, W - 700, -E + 500, E - 500, H + 850, H + 1000));
      for (const x of [0, W - 350]) u.push(blok('beton', x, x + 350, -E - 200, E + 200, H + 850, H + 1300), blok('zink', x + 120, x + 220, -E - 200, E + 200, H + 2150, H + 2250), blok('zink', x + 130, x + 210, -E - 200, E + 200, H + 1700, H + 1760));
      for (let y = -E; y <= E; y += 2500) for (const x of [0, W - 350]) u.push(blok('zink', x + 120, x + 220, y, y + 100, H + 1300, H + 2150));
      for (let y = -E + 1500; y < E - 2000; y += 3600) u.push(blok('streep', W / 2 - 70, W / 2 + 70, y, y + 1800, H + 1000, H + 1015));
      return u;
    },
  };

  document.body.innerHTML = `<div style="width:${breed}px;height:${hoog}px;background:#fff"><canvas style="display:block;width:100%;height:100%"></canvas></div>`;
  const canvas = document.querySelector('canvas');
  const view = viewer(canvas, [0, 0], [0.62, -0.42]);
  view.show(MODELLEN[naam](), looks);
  view.reset();
  view.zoomBy({ stal: 1.5, kantoor: 1.2, gemaal: 1.3, brug: 1.3 }[naam]);
}

/** Snijdt het wit weg, zet het gebouw midden op 1200 x 800 en geeft webp terug. */
async function knip({ url, vrij }) {
  const im = new Image(); im.src = url; await im.decode();
  const c = document.createElement('canvas'); c.width = im.width; c.height = im.height;
  const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0);
  const beeld = g.getImageData(0, 0, c.width, c.height), d = beeld.data;
  if (vrij) { // de zachte ondergrond wit maken, vanaf de rand naar binnen
    const licht = (i) => Math.max(d[4 * i], d[4 * i + 1], d[4 * i + 2]) - Math.min(d[4 * i], d[4 * i + 1], d[4 * i + 2]) < 16 && d[4 * i] > 120;
    const gezien = new Uint8Array(c.width * c.height), rij = [];
    const neem = (i) => { if (!gezien[i] && licht(i)) { gezien[i] = 1; rij.push(i); } };
    for (let x = 0; x < c.width; x += 1) { neem(x); neem((c.height - 1) * c.width + x); }
    for (let y = 0; y < c.height; y += 1) { neem(y * c.width); neem(y * c.width + c.width - 1); }
    while (rij.length) { const i = rij.pop(), x = i % c.width; d[4 * i] = d[4 * i + 1] = d[4 * i + 2] = 255; if (x) neem(i - 1); if (x < c.width - 1) neem(i + 1); if (i >= c.width) neem(i - c.width); if (i < c.width * (c.height - 1)) neem(i + c.width); }
    g.putImageData(beeld, 0, 0);
  }
  let [a, b, e, f] = [c.width, c.height, 0, 0];
  for (let y = 0; y < c.height; y += 1) for (let x = 0; x < c.width; x += 1) { const i = 4 * (y * c.width + x); if (d[i] < 246 || d[i + 1] < 246 || d[i + 2] < 246) { if (x < a) a = x; if (x > e) e = x; if (y < b) b = y; if (y > f) f = y; } }
  const [W, H, rand] = [1200, 800, 44], s = Math.min((W - 2 * rand) / (e - a), (H - 2 * rand) / (f - b));
  const o = document.createElement('canvas'); o.width = W; o.height = H;
  const h = o.getContext('2d'); h.fillStyle = '#fff'; h.fillRect(0, 0, W, H); h.imageSmoothingQuality = 'high';
  h.drawImage(c, a, b, e - a, f - b, (W - s * (e - a)) / 2, (H - s * (f - b)) / 2, s * (e - a), s * (f - b));
  return o.toDataURL('image/webp', 0.86);
}

(async () => {
  fs.mkdirSync(UIT, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const context = await browser.newContext({ viewport: { width: 1200, height: 1100 }, deviceScaleFactor: 1.5 });
  const namen = Object.keys(BEELDEN).filter((n) => !keuze.length || keuze.includes(n));
  const maak = async (naam) => {
    const page = await context.newPage();
    page.on('pageerror', (e) => console.error(naam, e.message));
    let png;
    if (naam === 'gevel') {
      await page.goto(`${HOST}/academy/dordtse-gevel/`);
      await page.addStyleTag({ content: '.gv-beeld{background:#fff!important}.gv-beeld>:not(canvas){visibility:hidden!important}' });
      await page.waitForTimeout(4500);
      png = await (await page.$('.gv-beeld canvas')).screenshot();
    } else if (BEELDEN[naam]) {
      await page.goto(`${HOST}/academy/details/`);
      await page.addStyleTag({ content: '.dt-stage{width:1080px!important;height:960px!important;border:0!important;border-radius:0!important}.dt-cube-place{display:none!important}' });
      await page.waitForSelector('.dt-stage canvas');
      await page.evaluate((knop) => {
        [...document.querySelectorAll('label')].find((l) => l.textContent.includes('Nummers')).querySelector('input').click();
        [...document.querySelectorAll('button')].find((b) => b.textContent.trim() === knop).click();
      }, BEELDEN[naam]);
      await page.waitForTimeout(1200);
      png = await (await page.$('.dt-stage canvas')).screenshot();
    } else {
      await page.goto(`${HOST}/404.html`);
      await page.addStyleTag({ content: 'body{margin:0!important;padding:0!important;background:#fff!important}' });
      await page.evaluate(teken, { naam, breed: 1200, hoog: 800 });
      await page.waitForTimeout(700);
      png = await page.screenshot({ clip: { x: 0, y: 0, width: 1200, height: 800 } });
    }
    await page.setContent('<p></p>');
    const webp = await page.evaluate(knip, { url: `data:image/png;base64,${png.toString('base64')}`, vrij: naam === 'gevel' });
    fs.writeFileSync(path.join(UIT, `${naam}.webp`), Buffer.from(webp.split(',')[1], 'base64'));
    await page.close();
  };
  for (const naam of namen) await maak(naam);
  await browser.close();
  console.log(`Gebouwbeelden: ${namen.length} geschreven`);
})().catch((e) => { console.error(e); process.exit(1); });
