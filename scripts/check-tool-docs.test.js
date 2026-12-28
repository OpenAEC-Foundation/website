// Bewaakt /documentatie/ en het weeknieuws: elke pagina hoort bij data, staat in de sitemap en heeft een versie of status.
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('fs'), path = require('path');
const R = path.join(__dirname, '..'), lees = f => fs.readFileSync(path.join(R, f), 'utf8');
const slugs = fs.readdirSync(path.join(R, 'data/tool-docs')).map(f => f.replace(/\.json$/, ''));
test('elke tool met API-data heeft een pagina, een link en een sitemapregel', () => {
  const over = lees('documentatie/index.html'), kaart = lees('sitemap.xml');
  assert.ok(slugs.length >= 15, 'te weinig tools met documentatie');
  for (const s of slugs) {
    assert.ok(fs.existsSync(path.join(R, 'documentatie', s, 'index.html')), `pagina ontbreekt: ${s}`);
    assert.ok(over.includes(`/documentatie/${s}/`), `geen link naar ${s}`);
    assert.ok(kaart.includes(`/documentatie/${s}/</loc>`), `niet in sitemap: ${s}`);
  }
});
test('weeknieuws: nieuwste week eerst, elke week heeft beeld en inhoud', () => {
  const w = JSON.parse(lees('data/news-weeks.json'));
  assert.deepEqual(w.map(x => x.id), w.map(x => x.id).sort().reverse());
  for (const x of w) assert.ok(x.beeld && (x.berichten.length || x.releases.length), `lege week ${x.id}`);
});
test('weeknieuws: de totalen kloppen en de teksten staan in elke taal', () => {
  const log = JSON.parse(lees('data/collection-log.json')), gezien = new Set();
  for (const s of Object.values(log)) { const ids = Object.values(s).flatMap(g => Object.values(g).flat()); assert.equal(new Set(ids).size, ids.length, 'aanwinst dubbel in het logboek'); }
  for (const x of JSON.parse(lees('data/news-weeks.json'))) {
    assert.equal(x.verbeteringen, x.releases.reduce((n, r) => n + (r.verbeteringen || 0), 0), x.id);
    assert.equal(x.totaal, x.verbeteringen + Object.values(x.collectie).reduce((n, c) => n + c.aantal, 0), x.id);
    if (!x.notities) continue;
    for (const l of ['nl', 'en', 'fr', 'tr', 'es', 'de']) {
      const d = JSON.parse(lees(`data/week-notes/${x.id}.${l}.json`));
      for (const r of x.releases.filter(r => r.verbeteringen)) {
        const regels = d[r.bron].flatMap(b => b[1]);
        assert.equal(regels.length, r.verbeteringen, `${x.id} ${l} ${r.bron}`);
        assert.ok(regels.every(s => s && s.trim()), `lege regel ${x.id} ${l} ${r.bron}`);
        if (l === 'nl') { assert.ok(!gezien.has(x.id + r.bron)); gezien.add(x.id + r.bron); }
      }
    }
  }
});
