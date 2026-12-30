'use strict';
// Bewaakt Academy > Details: elk detail verwijst alleen naar onderdelen die in
// de bibliotheek op deze site staan, en de bestanden van de viewer bestaan.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const read = (p) => fs.readFileSync(path.join(ROOT, p), 'utf8');
const index = JSON.parse(read('library/api/v1/nl/index.json'));

test('elk detail verwijst alleen naar onderdelen uit de bibliotheek', () => {
  assert.ok(index.details.length >= 5, 'er staan minder dan 5 details in de bibliotheek');
  const types = new Set();
  for (const f of index.families) {
    const family = JSON.parse(read(`library/api/v1/${f.files.family.url}`));
    for (const n of family.data) types.add(n.path);
  }
  for (const item of index.details) {
    const detail = JSON.parse(read(`library/api/v1/${item.files.detail.url}`));
    const parts = detail.data.map((n) => n.attributes?.['openaec::detail::component']).filter(Boolean);
    assert.ok(parts.length, `${item.id} heeft geen onderdelen`);
    for (const p of parts) assert.ok(types.has(p.type), `${item.id}: ${p.type} staat niet in de bibliotheek`);
    assert.ok(fs.existsSync(path.join(ROOT, 'library/api/v1', item.files['2d'].url)), `${item.id}: de tekening ontbreekt`);
  }
});

test('de viewer laadt alleen bestanden die er zijn', () => {
  for (const page of ['academy/details/index.html', 'en/academy/details/index.html']) {
    for (const [, url] of read(page).matchAll(/(?:href|src)="(\/academy\/details\/[^"?]+\.(?:js|css))/g)) assert.ok(fs.existsSync(path.join(ROOT, url)), `${page}: ${url}`);
  }
  for (const file of ['details.js', 'heat-worker.js', 'gebouw.js', 'ruimte.js', 'feedback.js']) {
    for (const [, url] of read(`academy/details/${file}`).matchAll(/from '(\/[^'?]+)(?:\?[^']*)?'/g)) assert.ok(fs.existsSync(path.join(ROOT, url)), `${file}: ${url}`);
  }
});

const SYSTEMS = ['kalkzandsteen', 'gietbouw', 'hsb', 'clt'];
const FLOORS = ['balklaag', 'breedplaat', 'kanaalplaat', 'gestort'];
const placed = index.details.filter((d) => d.place);
const housing = placed.filter((d) => SYSTEMS.includes(d.systems[0].system));
const halls = placed.filter((d) => d.number.startsWith('H-'));
const flats = placed.filter((d) => ['stapelbouw', 'houtbouw'].includes(d.systems[0].system));
const renovation = placed.filter((d) => ![housing, halls, flats].some((list) => list.includes(d)) && !/^[RZ]-/.test(d.number));
const others = index.details.filter((d) => !d.place);

test('elk detail heeft precies één plek in de 3D-gebouwen', () => {
  // Een appartementengebouw leent plekken van de seriematige woningbouw; binnen één gebouw staat elke plek er één keer.
  const perBuilding = read('academy/details/gebouw.js').split(/\r?\n(?=(?:export )?function )/).map((part) => [...part.matchAll(/\['([a-z0-9-]+)', (?:\[(?!')|line\()/g)].map((m) => m[1]));
  for (const own of perBuilding) assert.equal(new Set(own).size, own.length, `een plek staat dubbel: ${own.filter((m, i) => own.indexOf(m) !== i)}`);
  const marks = [...new Set(perBuilding.flat())];
  assert.deepEqual([...marks].sort(), [...new Set([...housing, ...renovation, ...flats].map((d) => d.place)), ...others.map((d) => d.id)].sort());
  // Een nummer hoort bij één plek; dezelfde plek heeft in een ander gebouw een eigen nummer.
  const byNumber = new Map();
  for (const d of [...housing, ...renovation, ...flats, ...others]) byNumber.set(d.number, new Set([...(byNumber.get(d.number) ?? []), d.place ?? d.id]));
  for (const [number, places] of byNumber) assert.equal(places.size, 1, `nummer ${number} staat bij ${[...places].join(' en ')}`);
});

test('wat het appartementengebouw van de woningbouw leent, bestaat daar', () => {
  const [, system, places] = read('academy/details/details.js').match(/const LENT = \{ stapelbouw: \{ system: '([a-z-]+)', places: \[([^\]]+)\]/);
  for (const [, place] of places.matchAll(/'([a-z-]+)'/g)) assert.equal(housing.filter((d) => d.place === place && d.systems.some((s) => s.system === system)).length, 1, place);
});

test('elke plek in de woning heeft in elk bouwsysteem één detail, met hetzelfde nummer en dezelfde naam', () => {
  const places = new Set(housing.map((d) => d.place));
  assert.equal(places.size, 29);
  for (const place of places) {
    const here = housing.filter((d) => d.place === place);
    for (const system of SYSTEMS) assert.equal(here.filter((d) => d.systems.some((s) => s.system === system)).length, 1, `${place}: ${system}`);
    assert.equal(new Set(here.map((d) => `${d.number} ${d.names.nl} ${d.names.en}`)).size, 1, `${place} heeft meer dan één naam of nummer`);
  }
});

test('de villa wijst alleen plekken aan die een detail hebben, en de nummers van de hal zijn uniek', () => {
  const source = read('academy/details/gebouw.js');
  const villa = source.slice(source.indexOf('function villa('), source.indexOf('export const HALL_PLACES'));
  const marks = [...villa.slice(villa.lastIndexOf('return {')).matchAll(/(?:'([a-z-]+)'|\b([a-z]+)): \[/g)].map((m) => m[1] ?? m[2]);
  assert.ok(marks.length >= 15);
  for (const place of marks) assert.ok(housing.some((d) => d.place === place), place);
  const numbers = [...source.matchAll(/\['(H-\d+)'/g)].map((m) => m[1]);
  assert.equal(numbers.length, 25);
  assert.equal(new Set(numbers).size, 25);
});

test('elke plek in de stalen hal heeft één detail, met het nummer en de naam uit het 3D-model', () => {
  const source = read('academy/details/gebouw.js');
  const from = source.indexOf('export const HALL_PLACES');
  const block = source.slice(from, source.indexOf('};', from));
  const found = [...block.matchAll(/(?:'([a-z-]+)'|\b([a-z]+)): \['(H-\d+)', '([^']+)', '([^']+)'(?:, \{ (roof|facade|crane): '([a-z]+)' \})?\]/g)];
  const names = Object.fromEntries(found.map((m) => [m[1] ?? m[2], [m[3], m[4], m[5]]]));
  // Een paar plekken bestaan maar bij één dak of gevel, of alleen met een kraanbaan.
  const only = Object.fromEntries(found.filter((m) => m[6]).map((m) => [m[1] ?? m[2], { [m[6]]: m[7] }]));
  assert.deepEqual(only, { 'hoge-plint': { facade: 'sandwich' }, elementnaad: { facade: 'beton' }, kraanbaan: { crane: 'met' }, dakafvoer: { roof: 'plat' } });
  const all = halls.filter((d) => d.systems.some((s) => s.system === 'staal'));
  // Bij elk dak en elke gevel heeft een plek precies één detail.
  for (const roof of ['hellend', 'plat']) for (const facade of ['sandwich', 'binnendoos', 'gevelplaat', 'beton']) {
    const here = all.filter((d) => (!d.roof || d.roof === roof) && (!d.facade || d.facade === facade));
    const wanted = Object.keys(names).filter((place) => (only[place]?.roof ?? roof) === roof && (only[place]?.facade ?? facade) === facade);
    assert.deepEqual(here.map((d) => d.number).sort(), wanted.map((place) => names[place][0]).sort(), `${roof}, ${facade}`);
  }
  for (const d of all) assert.deepEqual(d.roof === 'plat' ? [d.number] : [d.number, d.names.nl, d.names.en], names[d.place].slice(0, d.roof === 'plat' ? 1 : 3), d.id);
  assert.equal(new Set(all.map((d) => d.place)).size, 25);
});

test('in de voorbeeldhal heeft elke gevel een andere opbouw, en elk nummer hoort bij zijn eigen gevel', () => {
  const source = read('academy/details/gebouw.js');
  const [, sides] = source.match(/const SIDES = \{ ([^}]+) \};/);
  assert.deepEqual([...sides.matchAll(/: '([a-z]+)'/g)].map((m) => m[1]).sort(), ['beton', 'binnendoos', 'gevelplaat', 'sandwich']);
  assert.match(source, /function hall\(system = 'staal', \{ roof = 'hellend', facade = MIXED, crane = 'zonder' \} = \{\}\)/);
  const [, on] = source.match(/const ON = \{ ([^}]+) \};/);
  for (const [, quoted, bare] of on.matchAll(/(?:'([a-z-]+)'|\b([a-z]+)): '/g)) assert.ok(halls.some((d) => d.place === (quoted ?? bare)), quoted ?? bare);
  assert.match(read('academy/details/details.js'), /hall: \{ roof: 'hellend', facade: MIXED, crane: 'zonder' \}/);
});

test('elke plek bij verbouw heeft voor elke bestaande vloer één detail', () => {
  const places = new Set(renovation.map((d) => d.place));
  assert.equal(places.size, 11);
  for (const place of places) assert.deepEqual(renovation.filter((d) => d.place === place).flatMap((d) => d.systems.map((s) => s.system)).sort(), [...FLOORS].sort(), place);
});

test('elke plek in het restauratiegebouw heeft een detail, met de bron erbij', () => {
  const source = read('academy/details/gebouw.js');
  const from = source.indexOf('function restoration()');
  const block = source.slice(from, source.indexOf('Een vrijstaande villa', from));
  const marks = [...block.matchAll(/\bat\('([a-z-]+)'/g)].map((m) => `restauratie-${m[1]}`);
  const own = index.details.filter((d) => d.number.startsWith('R-'));
  assert.equal(own.length, 20);
  assert.deepEqual([...marks].sort(), own.map((d) => d.place).sort());
  for (const item of own) assert.match(read(`library/api/v1/${item.files.detail.url}`), /Stichting ERM/, item.id);
});

test('elke plek in het ziekenhuis heeft een detail, en niets verwijst naar een bestaand project', () => {
  const source = read('academy/details/gebouw.js');
  const from = source.indexOf('function hospital()');
  const block = source.slice(from, source.indexOf('export const BUILDINGS', from));
  const marks = [...block.matchAll(/\bat\('([a-z-]+)'/g)].map((m) => `ziekenhuis-${m[1]}`);
  const own = index.details.filter((d) => d.number.startsWith('Z-'));
  assert.equal(own.length, 40);
  assert.equal(new Set(marks).size, marks.length);
  assert.deepEqual([...marks].sort(), own.map((d) => d.place).sort());
  for (const item of own) {
    const detail = JSON.parse(read(`library/api/v1/${item.files.detail.url}`)).data[0].attributes;
    assert.deepEqual(detail['openaec::library::provenance'], { source: 'Eigen principedetails voor ziekenhuizen', rights: 'own', note: 'Opgezet uit onderdelen van de bibliotheek, met gangbare maten.' }, item.id);
  }
  assert.match(read('academy/details/details.js'), /ziekenhuis: \{ systems: \['ziekenhuis'\]/);
});

test('het titelblok toont het logo van de stichting in de kleuren van de huisstijl', () => {
  const code = read('academy/details/details.js');
  const [, logo] = code.match(/href: '(\/shared\/assets\/logo\/openaec-logo-liggend-donker\.svg)'/);
  assert.equal(read(logo.slice(1)), read('docs/huisstijl/logo/openaec-logo-liggend-donker.svg'));
  const style = read('academy/details/details.css');
  for (const [name, colour] of [['dark', '#1C1917'], ['accent', '#F08C0A'], ['sand', '#FAF4EA']]) assert.match(style, new RegExp(`\\.dt-fill-${name} \\{ fill: ${colour}`));
});

test('een verdiepingsdetail staat niet op peil = 0, en elke peilmaat is in te vullen', () => {
  for (const item of index.details.filter((d) => d.id.startsWith('verdiepingsvloer-'))) {
    const detail = JSON.parse(read(`library/api/v1/${item.files.detail.url}`)).data.map((n) => n.attributes?.['openaec::detail']).find(Boolean);
    assert.equal(detail.datumAt, 3000, item.id);
  }
  assert.match(read('academy/details/details.js'), /level\(measures, levelsOf\(detail, parts, lang\)\)/);
});

test('elke tegel en elke tekening draagt de vermelding concept', () => {
  const code = read('academy/details/details.js');
  assert.match(code, /class: 'dt-stamped' }, DRAFT\(\)/);
  assert.match(code, /class: 'dt-stamp' }, DRAFT\(\)/);
});

test('de pagina zelf meldt bovenaan dat alle details concept zijn', () => {
  for (const [page, word] of [['academy/details/index.html', 'Concept'], ['en/academy/details/index.html', 'Draft']]) {
    assert.match(fs.readFileSync(path.join(__dirname, '..', page), 'utf8'), new RegExp(`class="dt-notice"[^>]*><strong>${word}`), page);
  }
});

test('de kubus kijkt vanaf elke kant, rand en hoek recht naar het model, met de bovenkant boven', async () => {
  const { SIDES, seen, towards } = await import(`data:text/javascript;base64,${Buffer.from(read('academy/details/ruimte.js')).toString('base64')}`);
  const near = (a, b) => a.every((v, i) => Math.abs(v - b[i]) < 1e-9);
  assert.equal(SIDES.length, 6);
  for (const { id, out, right, up } of SIDES) {
    const turn = towards(out);
    assert.ok(near(seen(turn, out), [0, 0, 1]), `${id}: de kant kijkt niet naar de lezer`);
    assert.ok(near(seen(turn, right), [1, 0, 0]) && near(seen(turn, up), [0, 1, 0]), `${id}: de kant staat scheef of in spiegelbeeld`);
  }
  for (const x of [-1, 0, 1]) for (const y of [-1, 0, 1]) for (const z of [-1, 0, 1]) {
    if (!x && !y && !z) continue;
    const size = Math.hypot(x, y, z);
    assert.ok(near(seen(towards([x, y, z]), [x, y, z]), [0, 0, size]), `${[x, y, z]}: de kijkrichting klopt niet`);
    if (x || y) assert.ok(seen(towards([x, y, z]), [0, 0, 1])[1] > 0, `${[x, y, z]}: het model staat op zijn kop`);
  }
});

test('een kant van de sectionbox blijft binnen het model en gaat niet voorbij de overkant', async () => {
  const { pushed } = await import(`data:text/javascript;base64,${Buffer.from(read('academy/details/ruimte.js')).toString('base64')}`);
  const box = [[0, 1], [0.2, 0.6], [0, 1]];
  assert.deepEqual(pushed(box, 1, 1, 5)[1], [0.2, 1]);
  assert.deepEqual(pushed(box, 1, 0, -5)[1], [0, 0.6]);
  assert.ok(pushed(box, 1, 1, 0)[1][1] > 0.2);
  assert.ok(pushed(box, 1, 0, 1)[1][0] < 0.6);
  assert.deepEqual(box, [[0, 1], [0.2, 0.6], [0, 1]], 'de oude box is veranderd');
});

test('de viewer kent alles wat de kubus en de sectionbox vragen', () => {
  const viewer = read('library/viewer.js').match(/return \{ (show,[^}]*) \};/)[1].split(', ');
  for (const [, name] of read('academy/details/ruimte.js').matchAll(/\bview\.(\w+)/g)) assert.ok(viewer.includes(name), `view.${name} bestaat niet in library/viewer.js`);
});
