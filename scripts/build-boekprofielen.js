// Haalt de staalprofielen voor de 3D-modellen bij de boeken uit de bibliotheek (library/api) en schrijft
// shared/boek3d/profielen.js: per reeks de naam en de maten in mm. Draaien na een wijziging in die families.
'use strict';
const fs = require('fs'), path = require('path'), ROOT = path.join(__dirname, '..'), FAM = path.join(ROOT, 'library/api/v1/families');
const REEKS = { NP: ['inp', ['h', 'b', 'tw', 'tf', 'r', 'r2', 'slope']], UNP: ['unp', ['h', 'b', 'tw', 'tf', 'r', 'r2', 'slope']], DIN: ['din', ['h', 'b', 'tw', 'tf', 'r']], DIFF: ['differdinger-b', ['h', 'b', 'tw', 'tf', 'r', 'r2', 'slope']], L: ['l', ['h', 'b', 't', 'r', 'r2']], LO: ['l-ongelijk', ['h', 'b', 't', 'r', 'r2']], T: ['t', ['h', 'b', 'tw', 'tf', 'r', 'r2', 'r3']] };
const uit = {};
for (const [naam, [map, velden]] of Object.entries(REEKS)) {
  const versie = fs.readdirSync(path.join(FAM, map)).filter(v => /^\d+\.\d+\.\d+$/.test(v)).sort((a, b) => a.localeCompare(b, 'en', { numeric: true })).pop(), dir = path.join(FAM, map, versie, 'types');
  uit[naam] = fs.readdirSync(dir).map(f => JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'))).filter(d => d.status === 'active').map(d => { const v = Object.fromEntries(d.values.map(x => [x.name, x.value])); return [d.name, ...velden.map(k => v[k] ?? 0)]; }).sort((a, b) => a[1] - b[1] || a[2] - b[2] || a[3] - b[3]);
}
const tekst = `// Gemaakt door scripts/build-boekprofielen.js uit de bibliotheek (library/api). Niet met de hand wijzigen.
// Per reeks: naam, dan de maten in mm (I, U en T: h, b, lijf, flens, r, r2, helling in %; L: h, b, t, r, r2).
(function (B) { B.profielen = {
${Object.entries(uit).map(([k, l]) => `  ${k}: ${JSON.stringify(l)}`).join(',\n')}
}; })(typeof module === 'object' ? require('./kern.js') : window.boek3d);
`;
const doel = path.join(ROOT, 'shared/boek3d/profielen.js'); if (!fs.existsSync(doel) || fs.readFileSync(doel, 'utf8').replace(/\r\n/g, '\n') !== tekst) { fs.writeFileSync(doel, tekst); console.log('geschreven', Object.entries(uit).map(([k, l]) => k + ' ' + l.length).join(', ')); } else console.log('ongewijzigd');
