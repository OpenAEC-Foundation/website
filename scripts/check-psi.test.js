// Rekent de psi-waarde van elk detail met een warmteberekening, in de standaardstand en met elke
// keuze aan of uit. Een grof raster is genoeg: het gaat om sommen die stuklopen of geen warmte
// doorlaten omdat de lucht in het rekenmodel het bouwdeel niet raakt, niet om de derde decimaal.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { Worker, isMainThread, parentPort, workerData } = require('node:worker_threads');

const root = path.join(__dirname, '..');
const read = (url) => JSON.parse(fs.readFileSync(path.join(root, 'library/api/v1', url), 'utf8'));
const core = (file) => import(pathToFileURL(path.join(root, 'library/core', file)));

/** Rekent een deel van de details; zo lopen er een paar tegelijk. */
async function check({ part, parts: share }) {
  const { compose, defaultsOf, heatOf, readDetail, vary } = await core('detail.js');
  const { readFamily } = await core('engine.js');
  const list = read('nl/index.json');
  const properties = new Map(list.materials.flatMap((f) => read(f.url).data).map((n) => n.attributes?.['openaec::library::properties']).filter(Boolean).map((p) => [p.material, p]));
  const families = new Map();
  const family = (id) => {
    if (!families.has(id)) families.set(id, readFamily(read(list.families.find((f) => f.path === id).files.family.url)));
    return families.get(id);
  };
  const wrong = [];
  let count = 0;
  for (const item of list.details.filter((_, i) => i % share === part)) {
    const detail = readDetail(read(item.files.detail.url));
    if (!detail.heat) continue;
    const parts = new Map(item.families.map((id) => [id, family(id)]));
    const standard = defaultsOf(detail);
    const switches = (detail.parameters ?? []).filter((p) => p.choices?.length === 2 && p.choices.every((c) => c.value === 0 || c.value === 1));
    for (const values of [{}, ...switches.map((p) => ({ [p.name]: 1 - standard[p.name] }))]) {
      const name = `${item.id} ${JSON.stringify(values)}`;
      const d = vary(detail, values);
      if (!d.heat) continue;
      count += 1;
      try {
        const { L2D, balance, f, nta } = heatOf(d, compose(d, parts), properties, { fine: 20, coarse: 120 });
        if (!(L2D > 0.05) || !(balance < 1e-3) || !(f > 0.15 && f < 1) || !(Math.abs(nta.psi) < 1.4)) wrong.push(`${name}: L2D ${L2D}, f ${f}, psi ${nta.psi}`);
      } catch (error) { wrong.push(`${name}: ${error.message}`); }
    }
  }
  return { count, wrong };
}

if (!isMainThread) check(workerData).then((answer) => parentPort.postMessage(answer));
else {
test('elke psi-berekening geeft een geldige uitkomst', async () => {
  const PARTS = 6;
  const answers = await Promise.all(Array.from({ length: PARTS }, (_, part) => new Promise((done, fail) => new Worker(__filename, { workerData: { part, parts: PARTS } }).on('message', done).on('error', fail))));
  const count = answers.reduce((sum, a) => sum + a.count, 0);
  assert.ok(count > 300, `maar ${count} sommen gevonden`);
  assert.deepEqual(answers.flatMap((a) => a.wrong), []);
});

test('de pagina vervangt een uitgevallen rekenworker', () => {
  const page = fs.readFileSync(path.join(root, 'academy/details/details.js'), 'utf8');
  assert.match(page, /worker\.onerror = \(event\) => halt\(/, 'een fout in de worker moet hem opruimen');
  assert.match(page, /worker\?\.terminate\(\);\s+worker = null;/, 'halt moet de worker weggooien');
});
}
