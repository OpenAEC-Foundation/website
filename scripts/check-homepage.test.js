// Guards the homepage: complete translations, existing files, live counters and the contact dialog.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const read = (f) => fs.readFileSync(path.join(ROOT, f), 'utf8').replace(/\r\n/g, '\n');
const LANGS = ['nl', 'en', 'fr', 'tr', 'es', 'de'];
const html = read('index.html');
const start = html.indexOf('const translations = {');
const body = html.slice(0, start);
const dict = new Function('return ' + html.slice(start + 21, html.indexOf('\n    };', start) + 6))();
const dig = (o, k) => k.split('.').reduce((x, p) => (x == null ? x : x[p]), o);

test('every home.* text exists in all six languages', () => {
  const keys = [...new Set([...body.matchAll(/data-i18n="(home\.[^"]+)"/g)].map((m) => m[1]))];
  assert.ok(keys.length > 60, `only ${keys.length} keys found`);
  for (const l of LANGS) for (const k of keys) assert.equal(typeof dig(dict[l], k), 'string', `${l}: ${k} ontbreekt`);
});

test('scripts, styles and images of the homepage exist and nothing points at a proposal', () => {
  const files = [...html.matchAll(/(?:src|srcset|href)="\/(shared\/(?:home|assets\/home)[^"?]*)/g)].map((m) => m[1]);
  files.push('shared/home/tafereel.js', 'shared/home/tafereel.bin', 'shared/home/muziek.js');
  for (const f of files) assert.ok(fs.existsSync(path.join(ROOT, f)), `${f} ontbreekt`);
  for (const f of ['index.html', 'shared/home.css', 'shared/home.js', 'shared/home/hero.js']) assert.doesNotMatch(read(f), /voorstel/, f);
  assert.doesNotMatch(body, /name="robots" content="noindex"/);
});

test('tool counts match the cards in the page and in every language', () => {
  const cards = [...html.matchAll(/<article class="tool-card([^"]*)"([^>]*)>/g)].filter((m) => !/data-categories="STD"/.test(m[2]));
  const soon = cards.filter((m) => /is-soon/.test(m[1])).length;
  const want = { total: cards.length, soon, ready: cards.length - soon };
  for (const [k, n] of Object.entries(want)) {
    const found = [...html.matchAll(new RegExp(`data-tools-${k}>(\\d+)<`, 'g'))].map((m) => +m[1]);
    assert.equal(found.length, 1 + LANGS.length, k);
    assert.ok(found.every((x) => x === n), `${k}: ${found} in plaats van ${n}`);
  }
});

test('sections, contact dialog and language copies are in place', () => {
  const order = ['id="sector"', 'id="foundation"', 'data-dl', 'id="ecosysteem"', 'id="nieuws"', 'id="doelstellingen"', 'id="partner"', 'id="contact"'];
  const at = order.map((s) => body.indexOf(s));
  assert.ok(at.every((x) => x > 0), 'onderdeel ontbreekt');
  assert.deepEqual(at, [...at].sort((a, b) => a - b), 'volgorde');
  assert.match(html, /<dialog class="ct" id="contact"/);
  for (const l of LANGS.slice(1)) assert.ok(read(`${l}/index.html`).includes(dict[l].home.sector.title), `${l}/index.html loopt achter`);
});
