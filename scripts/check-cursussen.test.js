/**
 * Rekent elke som in de korte cursussen na en vergelijkt de getallen in het Nederlands en Engels.
 * Draai met: node --test scripts/check-cursussen.test.js
 */
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { cursussen } = require('../content/functieprofielen-cursussen.js');
const { domains } = require('../content/functieprofielen-domeinen.js');

const SUP = { '²': 2, '³': 3, '⁴': 4, '⁶': 6 };
// getallen naar gewone schrijfwijze: nl 1.943,5 en en 1,943.5 worden 1943.5
const plain = (s, i) => i ? s.replace(/(\d),(?=\d{3}(?!\d))/g, '$1') : s.replace(/(\d)\.(?=\d{3}(?!\d))/g, '$1').replace(/(\d),(?=\d)/g, '$1.');
const calc = (s) => {
  const js = s.replace(/⅛/g, '(1/8)').replace(/½/g, '(1/2)').replace(/¼/g, '(1/4)')
    .replace(/√(\d+(?:\.\d+)?)/g, 'Math.sqrt($1)').replace(/√(?=\()/g, 'Math.sqrt').replace(/([²³⁴⁶])/g, (m) => `**${SUP[m]}`).replace(/×/g, '*').replace(/−/g, '-');
  if (!/^[\d\s.+\-*/()Mathsqr]+$/.test(js)) return NaN;
  try { return Function(`return (${js})`)(); } catch { return NaN; }
};
// eenheden waarbij links kN en m staan en rechts N of mm: factor 1000, of 1.000.000 bij Nmm naar kNm
const SCALE = [1, 1000, 1e6];

const pairs = (c) => [c.doel, c.opdracht, c.meet, ...c.voorbeeld, ...c.uitleg.flat(), ...c.vragen.flat()];

test('elke som in de cursussen klopt', () => {
  let n = 0;
  const fout = [];
  for (const [code, c] of Object.entries(cursussen)) for (const p of pairs(c)) p.forEach((text, i) => {
    const s = plain(text, i);
    const re = /([\d(⅛½¼√][\d\s.()²³⁴⁶⅛½¼√×+−/]*[×+−/√][\d\s.()²³⁴⁶⅛½¼√×+−/]*?)\s*(?:=|is ongeveer|geeft|gives)\s*(\d+(?:\.\d+)?)/g;
    for (const m of s.matchAll(re)) {
      const left = calc(m[1].trim());
      if (Number.isNaN(left)) continue;
      n++;
      const right = Number(m[2]);
      const dec = (m[2].split('.')[1] || '').length;
      // naar beneden afgeronde personen, en duizendtallen als 578.000
      const round = dec ? 0.51 * 10 ** -dec : /000$/.test(m[2]) ? 510 : /personen|people/.test(s) ? 1 : 0.51;
      const ok = SCALE.some((f) => Math.abs(left / f - right) <= Math.max(round, 0));
      if (!ok) fout.push(`${code}: ${m[1].trim()} = ${right}, maar het is ${left}`);
    }
  });
  assert.deepEqual(fout, []);
  assert.ok(n > 120, `Te weinig sommen gevonden: ${n}`);
  console.log(`${n} sommen nagerekend`);
});

test('Nederlands en Engels hebben dezelfde getallen', () => {
  // artikelnummers zoals 4.218 zijn geen duizendtallen
  const nums = (s, i) => (plain(s.replace(/\b\d\.\d{3}[a-z]?\b(?=[^|]*)/g, (m, at) => (/\b(art\.|artikel|article)[^()]*$/.test(s.slice(0, at)) ? '' : m)), i).match(/\d+(?:\.\d+)?/g) || []).sort().join(' ');
  const fout = [];
  for (const [code, c] of Object.entries(cursussen)) for (const [nl, en] of pairs(c)) if (nums(nl, 0) !== nums(en, 1)) fout.push(`${code}: ${nl} | ${en}`);
  assert.deepEqual(fout, []);
});

test('elke cursus hoort bij een onderwerp en adressen zijn uniek', () => {
  const count = Object.fromEntries(domains.map((d) => [d[0], d[3].length]));
  const seen = new Set();
  for (const [code, c] of Object.entries(cursussen)) {
    const [d, n] = code.split('-');
    assert.ok(Number(n) >= 1 && Number(n) <= count[d], `Onbekende code ${code}`);
    assert.ok(!seen.has(d + c.slug), `Dubbel adres ${c.slug}`);
    seen.add(d + c.slug);
  }
});
