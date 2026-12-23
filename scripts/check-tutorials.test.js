// Bewaakt de schrijfregels van de tutorials (kort, belangrijke woorden gemarkeerd, twee talen) en dat alles gebouwd is.
// Of de stappen nog kloppen met de app, controleert scripts/check-tutorials.cjs in een browser.
'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), DIR = path.join(ROOT, 'content/tutorials');
for (const f of fs.readdirSync(DIR).filter((x) => /^[\w-]+\.js$/.test(x))) {
  const d = require(path.join(DIR, f));
  test(`${d.id}: kort en duidelijk`, () => {
    assert.ok(d.stappen.length <= 7, 'hoogstens 7 stappen');
    for (const s of d.stappen) {
      assert.equal(s.titel.length, 2); assert.equal(s.tekst.length, 2);
      s.tekst.forEach((t, i) => {
        const woorden = t.replace(/\*\*|\[\[|\]\]/g, '').split(/\s+/).filter((w) => /[\p{L}\d]/u.test(w)).length, vet = (t.match(/\*\*.+?\*\*/g) || []).length;
        assert.ok(woorden <= (i ? 30 : 25), `"${s.titel[i]}" heeft ${woorden} woorden`); // Engels met de vertaling van de knoppen erbij
        assert.ok(vet >= 1 && vet <= 3, `"${s.titel[i]}": 1 tot 3 gemarkeerde woorden`);
      });
      assert.deepEqual(...s.tekst.map((t) => (t.match(/\[\[.+?\]\]/g) || []).sort()), `"${s.titel[0]}": zelfde knoppen in beide talen`);
    }
  });
  test(`${d.id}: gebouwd uit een release`, () => {
    const r = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/tutorials', `${d.id}.json`), 'utf8'));
    for (const p of d.bouw.paginas) assert.match(fs.readFileSync(path.join(ROOT, 'tutorial-apps', d.id, p), 'utf8'), new RegExp(`noindex[\\s\\S]*__tutorialVersie="${r.versie}"[\\s\\S]*mock\\.${r.mock}\\.js`));
    for (const pre of ['', 'en/']) {
      const h = fs.readFileSync(path.join(ROOT, pre, 'academy/tutorials', d.id, 'index.html'), 'utf8');
      assert.ok(h.includes(r.versie) && h.includes(r.download), 'pagina hoort bij deze release');
    }
    d.stappen.forEach((_, i) => assert.ok(fs.existsSync(path.join(ROOT, 'shared/assets/tutorials', d.id, `stap-${i + 1}.jpg`)), `schermafbeelding ${i + 1}`));
  });
}
