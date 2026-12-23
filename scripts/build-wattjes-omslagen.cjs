/*
 * Tekent de omslagen van de reeks Constructie van gebouwen van Wattjes voor de bibliotheek.
 *
 *   node scripts/build-wattjes-omslagen.cjs        (nodig: playwright)
 *
 * De naam WATTJES is het fundament: daarop staat per deel het onderwerp, vrij opgebouwd uit
 * kleurvlakken. Schrijft academy/bibliotheek/omslag/wattjes-<n>.jpg (640 x 896).
 */
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const OUT = path.join(__dirname, '..', 'academy', 'bibliotheek', 'omslag');
const W = 600, H = 840;
const C = { rood: '#B23A25', oker: '#E0A030', groen: '#1F5148', blauw: '#24507A', nacht: '#20233A', roze: '#E08F70', papier: '#F3E7CB', zwart: '#1B1A1D', lucht: '#7FB0AE' };

const rect = (x, y, w, h, f, extra = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" ${extra}/>`;
const pad = (d, f, extra = '') => `<path d="${d}" fill="${f}" ${extra}/>`;
const lijn = (d, k, w, extra = '') => `<path d="${d}" fill="none" stroke="${k}" stroke-width="${w}" ${extra}/>`;
const cirkel = (x, y, r, f, extra = '') => `<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" ${extra}/>`;
const reeks = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join('');

/* Zeven blokletters van 72 x 150, met alleen smalle sleuven als binnenvorm. */
const LETTERS = [
  'M0 0H20L26 104L31 0H41L46 104L52 0H72L62 150H40L36 84L32 150H10Z',
  'M16 0H56L72 150H46V108H26V150H0ZM30 34L27 78H45L42 34Z',
  'M0 0H72V46H51V150H21V46H0Z',
  'M0 0H72V46H51V150H21V46H0Z',
  'M34 0H72V112L56 150H12L0 128V92H34Z',
  'M0 0H72V34H30V56H64V88H30V114H72V150H0Z',
  'M14 0H72V36H30V54H60L72 70V134L58 150H0V114H42V92H12L0 76V16Z',
];
const naam = (y, f, schaal = 1) => LETTERS.map((d, i) => `<path transform="translate(${36 + i * 76} ${y}) scale(1 ${schaal})" d="${d}" fill="${f}" fill-rule="evenodd"/>`).join('');

const GROOT = 'font-family="Space Grotesk" font-weight="700"';
const regels = (x, y, tekst, f, maat = 34, extra = '') => tekst.map((r, i) => `<text x="${x}" y="${y + i * maat * 1.06}" ${GROOT} font-size="${maat}" letter-spacing="-.6" fill="${f}" ${extra}>${r}</text>`).join('');
const cijfer = (x, y, n, f, maat = 150) => `<text x="${x}" y="${y}" ${GROOT} font-size="${maat}" letter-spacing="-8" fill="${f}">${n}</text>`;

const DELEN = {
  1: { grond: C.rood, naam: C.papier, voet: C.papier, beeld() {
    const kleur = [C.oker, C.roze, C.papier, C.nacht, C.roze, C.oker, C.rood];
    let s = '', k = 0;
    // Een muur die vrij uit elkaar valt: onderaan strak in verband, naar boven toe steeds losser.
    for (let r = 0; r < 9; r++) for (let i = -1; i < 7; i++) {
      const los = Math.max(0, r - 3), x = i * 104 + (r % 2) * 52 + los * 5 * Math.sin(i * 2 + r), y = 590 - r * 50 - los * 6 * Math.abs(Math.sin(i + r * 1.7));
      if (r > 4 && x < 300 || r > 6 && i % 2) continue;
      s += rect(x, y, 98, 44, kleur[(k++ * 5 + r) % 7], `transform="rotate(${(los * 2.6 * Math.sin(i * 3 + r * 2)).toFixed(1)} ${x + 49} ${y + 22})"`);
    }
    return s + cijfer(34, 330, 1, C.papier, 190) + regels(36, 76, ['Muren en', 'aangebouwde', 'schoorsteenen'], C.papier);
  } },
  2: { grond: C.nacht, naam: C.oker, voet: C.papier, beeld: () =>
    pad('M352 0C300 60 470 90 404 158C350 214 470 236 420 300H372C410 232 302 220 352 142C396 84 246 70 300 0Z', C.papier)
    + pad('M470 0C440 52 540 96 486 160C450 206 500 240 470 300H440C462 236 408 208 446 150C486 96 392 60 420 0Z', C.lucht)
    + rect(340, 296, 170, 26, C.oker) + rect(356, 322, 138, 200, C.rood) + reeks(5, i => rect(356 + (i % 2) * 40, 340 + i * 36, 98, 12, C.roze))
    + pad('M250 640V560L356 500H494L564 560V640Z', C.rood) + pad('M300 640V596A105 74 0 0 1 510 596V640Z', C.zwart)
    + pad('M340 640C326 600 372 596 366 552C402 576 396 600 410 566C442 594 474 604 462 640Z', C.oker) + pad('M376 640C370 616 398 610 400 590C420 610 436 616 430 640Z', C.papier)
    + cijfer(30, 590, 2, C.roze, 230) + regels(36, 76, ['Vrijstaande', 'schoorsteenen,', 'haarden en', 'smidsen'], C.papier) },
  3: { grond: C.papier, naam: C.rood, naamY: 214, voet: C.papier, beeld: () =>
    pad('M0 364H600V840H0Z', C.oker) + pad('M0 470C120 430 210 520 340 474S520 440 600 486V840H0Z', C.roze)
    + pad('M0 580C140 610 220 540 350 584S520 620 600 570V840H0Z', C.blauw) + pad('M0 700C120 660 240 730 370 694S540 680 600 716V840H0Z', C.nacht)
    + [[58, 700], [134, 640], [210, 744], [286, 676], [362, 760], [438, 650], [514, 720]].map(([x, y], i) => pad(`M${x - 6} 364H${x + 34}V${y}L${x + 14} ${y + 46}L${x - 6} ${y}Z`, [C.zwart, C.rood, C.zwart, C.papier, C.zwart, C.rood, C.zwart][i])).join('')
    + lijn('M0 630q25 -16 50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0', C.lucht, 6)
    + cijfer(470, 164, 3, C.rood, 170) + regels(36, 76, ['Funderingen', 'en kelders,', 'rioleeringen'], C.zwart) },
  4: { grond: C.oker, naam: C.nacht, voet: C.nacht, beeld() {
    const raam = (x, y, w, h, n, m, f, k, r) => `<g transform="rotate(${r} ${x + w / 2} ${y + h / 2})">` + rect(x, y, w, h, k) + reeks(n * m, i => rect(x + 9 + (i % n) * (w - 9) / n, y + 9 + Math.floor(i / n) * (h - 9) / m, (w - 9) / n - 9, (h - 9) / m - 9, i % 5 === 2 ? C.papier : f)) + '</g>';
    return pad('M330 640L330 250L600 130V640Z', C.papier) + rect(196, 250, 150, 390, C.nacht) + pad('M346 250L452 292V640H346Z', C.rood) + pad('M364 288L434 314V430L364 420ZM364 452L434 458V600L364 606Z', C.roze) + cirkel(436, 446, 8, C.oker)
      + pad('M196 640V250L346 640Z', C.blauw)
      + raam(394, 52, 130, 150, 2, 3, C.lucht, C.groen, 7) + raam(26, 316, 140, 124, 3, 2, C.lucht, C.rood, -8) + raam(462, 420, 116, 170, 2, 4, C.blauw, C.zwart, -5)
      + cijfer(26, 622, 4, C.nacht, 200) + regels(36, 76, ['Ramen,', 'deuren,', 'kozijnen'], C.nacht, 38);
  } },
  5: { grond: C.groen, naam: C.papier, voet: C.papier, beeld: () =>
    reeks(9, i => pad(`M${i * 70 - 10} ${250 + [40, 0, 70, 20, 90, 10, 56, 0, 64][i]}h62V640h-62Z`, [C.oker, C.roze, C.rood, C.oker, C.papier, C.roze, C.oker, C.rood, C.roze][i])
      + lijn(`M${i * 70 + 8} 640V${360 + i % 3 * 30}q14 -30 26 0V640`, C.groen, 3, 'opacity=".55"'))
    + lijn('M600 210H470Q440 210 440 240V396Q440 426 410 426H206Q176 426 176 456V520Q176 550 146 550H0', C.zwart, 44) + lijn('M600 210H470Q440 210 440 240V396Q440 426 410 426H206Q176 426 176 456V520Q176 550 146 550H0', C.lucht, 28)
    + lijn('M600 196H470Q426 196 426 240V396Q426 412 410 412H206', C.papier, 5)
    + [[414, 300, 52, 20], [280, 400, 20, 52], [60, 524, 20, 52], [520, 184, 20, 52]].map(v => rect(...v, C.zwart)).join('')
    + cijfer(456, 160, 5, C.oker, 170) + regels(36, 76, ['Binnen- en', 'buiten-', 'betimmeringen,', 'leidingen'], C.papier) },
  6: { grond: C.roze, naam: C.zwart, voet: C.zwart, beeld() {
    const zuil = (x, y, h, f) => pad(`M${x - 46} ${y}H${x + 46}L${x + 15} ${y + 30}V${y + h}H${x - 15}V${y + 30}Z`, f);
    return pad('M0 640V300L600 196V640Z', C.rood) + pad('M0 300L600 196V236L0 334Z', C.papier) + pad('M0 470L600 404V442L0 502Z', C.papier) + pad('M0 640V606L600 572V640Z', C.nacht)
      + [[70, 322, 158], [210, 298, 170], [350, 276, 176], [490, 254, 182]].map(([x, y, h], i) => zuil(x, y, h, i % 2 ? C.oker : C.nacht)).join('')
      + [[140, 487, 118], [280, 470, 124], [420, 455, 130], [560, 440, 140]].map(([x, y, h], i) => zuil(x, y, h, i % 2 ? C.nacht : C.oker)).join('')
      + lijn('M0 316L600 216M0 486L600 422', C.rood, 5, 'stroke-dasharray="26 12"')
      + cijfer(452, 172, 6, C.nacht, 180) + regels(36, 76, ['Vloeren, binten,', 'kolommen,', 'plafonds en', 'skeletbouw'], C.zwart, 32);
  } },
  7: { grond: C.blauw, naam: C.oker, voet: C.papier, beeld() {
    const boog = (x, r, y, kl) => kl.map((f, i) => { const s = r * (1 - i * .19); return pad(`M${x - s} 640V${y}A${s} ${s * 1.12} 0 0 1 ${x + s} ${y}V640Z`, f); }).join('');
    return boog(438, 214, 440, [C.papier, C.rood, C.papier, C.nacht]) + boog(152, 170, 500, [C.oker, C.nacht, C.roze, C.rood]) + boog(330, 118, 540, [C.zwart, C.lucht, C.zwart, C.oker])
      + reeks(9, i => { const a = Math.PI * (1.08 + i * .105), c = Math.cos(a), s = Math.sin(a) * 1.12; return lijn(`M${438 + 176 * c} ${440 + 176 * s}L${438 + 212 * c} ${440 + 212 * s}`, C.blauw, 4); })
      + cijfer(26, 300, 7, C.lucht, 210) + regels(36, 76, ['Gewelven'], C.papier, 46);
  } },
  8: { grond: C.lucht, naam: C.rood, voet: C.zwart, beeld() {
    let d = 'M0 640'; for (let i = 0; i < 8; i++) d += `V${590 - i * 50}H${(i + 1) * 56}`;
    let e = 'M600 640'; for (let i = 0; i < 6; i++) e += `V${600 - i * 40}H${600 - (i + 1) * 44}`;
    return cirkel(456, 214, 150, C.papier) + reeks(14, i => { const a = i * Math.PI / 8 - 1.2, r = 146 - i * 3, p = (t, q) => `${(456 + q * Math.cos(t)).toFixed(1)} ${(214 + q * Math.sin(t)).toFixed(1)}`; return pad(`M${p(a, 26)}L${p(a, r)}L${p(a + .34, r)}L${p(a + .34, 26)}Z`, [C.rood, C.nacht, C.oker][i % 3]); }) + cirkel(456, 214, 24, C.zwart)
      + pad(d + 'V640Z', C.nacht) + pad(e + 'V640Z', C.groen)
      + lijn('M70 478L420 166', C.oker, 14) + reeks(7, i => lijn(`M${84 + i * 56} ${540 - i * 50}V${466 - i * 50}`, C.oker, 6))
      + cijfer(64, 628, 8, C.papier, 130) + regels(36, 76, ['Trappen,', 'roltrappen,', 'liften'], C.zwart, 38);
  } },
  9: { grond: C.papier, naam: C.groen, voet: C.zwart, beeld() {
    const pannen = (x, y, w, h, f, g, r) => `<g transform="translate(${x} ${y}) rotate(${r})">` + rect(0, 0, w, h, f) + reeks(Math.ceil(h / 26), j => reeks(Math.ceil(w / 34), i => lijn(`M${i * 34 + (j % 2) * 17 - 17} ${j * 26}a17 20 0 0 0 34 0`, g, 4))) + '</g>';
    return cirkel(452, 214, 92, C.oker)
      + `<clipPath id="a"><path d="M250 640L442 300L640 640Z"/></clipPath><clipPath id="b"><path d="M-60 640L170 330L372 640Z"/></clipPath><clipPath id="c"><path d="M150 640L316 470L486 640Z"/></clipPath>`
      + rect(486, 300, 46, 130, C.nacht) + rect(478, 288, 62, 18, C.zwart)
      + `<g clip-path="url(#a)">${pannen(230, 290, 420, 360, C.rood, C.roze, 0)}</g>` + `<g clip-path="url(#b)">${pannen(-60, 320, 440, 330, C.blauw, C.lucht, 0)}</g>` + `<g clip-path="url(#c)">${rect(140, 460, 360, 190, C.oker)}${reeks(12, i => lijn(`M${150 + i * 30} 640L316 470`, C.rood, 4))}</g>`
      + lijn('M236 664L442 300L650 668', C.zwart, 16) + lijn('M-60 640L170 330L372 640', C.zwart, 16) + lijn('M150 640L316 470L486 640', C.zwart, 14)
      + cijfer(26, 330, 9, C.rood, 190) + regels(36, 76, ['Eenvoudige', 'dakconstructies', 'en dakbedekkingen'], C.zwart, 32);
  } },
  10: { grond: C.zwart, naam: C.roze, voet: C.papier, beeld: () =>
    cirkel(140, 330, 84, C.oker) + cirkel(168, 312, 80, C.zwart)
    + pad('M250 640V440H560V640Z', C.rood) + pad('M250 440C236 330 330 300 392 236L405 160L418 236C480 300 574 330 560 440Z', C.lucht)
    + reeks(5, i => lijn(`M405 236C${340 + i * 32} 300 ${270 + i * 67} 330 ${282 + i * 62} 440`, C.groen, 7)) + rect(234, 432, 342, 26, C.papier) + cirkel(405, 156, 12, C.oker)
    + reeks(4, i => pad(`M${274 + i * 72} 640V536a24 30 0 0 1 48 0V640Z`, i % 2 ? C.oker : C.nacht))
    + pad('M60 640V470L120 372L180 470V640Z', C.blauw) + pad('M44 474L120 352L196 474Z', C.roze) + lijn('M120 352V300', C.roze, 6)
    + lijn('M0 640L206 520L412 640M60 604H352M206 520V640M103 580L156 640M309 580L256 640', C.oker, 11)
    + cijfer(414, 130, 10, C.oker, 140) + regels(36, 76, ['Moderne', 'kapconstructies,', 'toren- en', 'koepeldaken'], C.papier, 32) },
};

function omslag(n) {
  const d = DELEN[n], y = d.naamY || 640;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="640" height="896">
<defs><filter id="korrel" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="3" seed="${n}"/><feColorMatrix values="0 0 0 0 .12  0 0 0 0 .1  0 0 0 0 .08  0 0 0 -1.6 .98"/></filter>
<filter id="rand"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="${n + 20}"/><feDisplacementMap in="SourceGraphic" scale="4"/></filter></defs>
${rect(0, 0, W, H, d.grond)}<g filter="url(#rand)">${d.beeld().replace(/<text[\s\S]*?<\/text>/g, '')}${naam(y, d.naam)}</g>
${(d.beeld().match(/<text[\s\S]*?<\/text>/g) || []).join('')}
<text x="36" y="818" font-family="Space Grotesk" font-weight="500" font-size="17" fill="${d.voet}">Constructie van gebouwen</text><text x="564" y="818" text-anchor="end" font-family="Space Grotesk" font-weight="500" font-size="17" fill="${d.voet}">Prof. J.G. Wattjes</text>
<rect width="${W}" height="${H}" filter="url(#korrel)" opacity=".22"/></svg>`;
}

(async () => {
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 640, height: 896 } });
  for (const n of Object.keys(DELEN).map(Number)) {
    await page.setContent(`<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&display=block"><style>body{margin:0}svg{display:block}</style>${omslag(n)}`, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    if (!await page.evaluate(() => document.fonts.check('700 30px "Space Grotesk"'))) throw new Error('lettertype niet geladen');
    fs.writeFileSync(path.join(process.argv[2] || OUT, `wattjes-${n}.jpg`), await page.screenshot({ type: 'jpeg', quality: 84 }));
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
