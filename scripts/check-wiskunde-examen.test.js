/**
 * Trekt van elke examenvraag wiskunde honderden keren nieuwe getallen en controleert vraag en antwoord.
 * Draai met: node --test scripts/check-wiskunde-examen.test.js
 */
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const x = require('../academy/functieprofielen/wiskunde-examen.js');
const { stappen, onderwerpen, functies, cursussen } = require('../content/functieprofielen-cursussen-wiskunde.js');

let seed = 7;
const r = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
// rekent een uitleg na die alleen uit een som bestaat
const som = (s) => {
  const js = s.replace(/[{}]/g, '').replace(/\.$/, '').replace(/½/g, '0.5').replace(/×/g, '*').replace(/−/g, '-').replace(/(tan|cos) (\d+)°/g, 'Math.$1($2*Math.PI/180)');
  return /[a-zλ]/i.test(js.replace(/Math\.(tan|cos|PI)/g, '')) ? null : Function(`return (${js})`)();
};

test('elke vraag heeft altijd een net antwoord dat goed wordt gerekend', () => {
  let sommen = 0;
  for (let k = 0; k < 500; k++) for (let stap = 1; stap <= 4; stap++) for (const { c, v } of x.maak(stap, r)) {
    assert.equal(v.length, 7, c);
    assert.ok(Number.isFinite(v[2]) && v[2] > 0, `${c}: ${v[0]} geeft ${v[2]}`);
    for (const i of [0, 1, 5, 6]) assert.ok(!/NaN|undefined|Infinity|\{|\d\.\d{5}/.test(x.tekst(v[i], i % 2 === (i > 4 ? 0 : 1))), `${c}: ${v[i]}`);
    assert.equal((v[0].match(/\{[^}]+\}/g) || []).sort().join(), (v[1].match(/\{[^}]+\}/g) || []).sort().join(), c);
    for (const en of [false, true]) assert.ok(x.goed(x.schrijf(v[2], en), v), `${c}: ${v[0]} keurt ${x.schrijf(v[2], en)} af`);
    assert.ok(!x.goed(x.schrijf(v[2] * 1.2 + 1, false), v), `${c}: te ruime marge`);
    const s = som(v[5]);
    if (s !== null) { sommen++; assert.ok(Math.abs(s - v[2]) <= Math.max(v[4], 0.01), `${c}: ${v[5]} is ${s}, niet ${v[2]}`); }
  }
  assert.ok(sommen > 5000, `te weinig nagerekend: ${sommen}`);
});

test('getallen worden gelezen zoals mensen ze typen', () => {
  const v = ['', '', 1500, '', 0];
  for (const s of ['1500', '1.500', '1,500', '1 500', '1500,0']) assert.ok(x.goed(s, v), s);
  assert.ok(x.goed('0,125', ['', '', 0.125, '', 0]));
  assert.ok(!x.goed('0.125', ['', '', 125, '', 0]));
  for (const s of ['', 'abc', '1,2,3']) assert.equal(x.lees(s).length, 0, s);
});

test('stappen, onderwerpen en functies sluiten op elkaar aan', () => {
  assert.deepEqual(stappen.map((s) => s.c), x.STAPPEN);
  assert.deepEqual(Object.keys(onderwerpen), x.STAPPEN.flat());
  assert.deepEqual(Object.keys(cursussen), x.STAPPEN.flat());
  const used = new Set(Object.values(functies).flatMap((f) => f.split(' ').map((s) => `WIS-${s.split(':')[0]}`)));
  assert.equal(used.size, 12, 'elk onderwerp hoort bij minstens één functie');
});
