/**
 * check-tutorials.cjs: speelt elke tutorial helemaal af in een browser en controleert of hij nog klopt.
 *
 *   node scripts/check-tutorials.cjs [--beelden]
 *
 * Fout als: een knop niet meer bestaat, een [[knoptekst]] nergens in beeld komt, of de app gegevens vraagt die de
 * nagebootste achterkant niet kent. Met --beelden maakt hij ook de schermafbeeldingen (shared/assets/tutorials/<id>/).
 * Nodig: playwright met chromium (niet in deze repo; de workflow installeert het).
 */
'use strict';
const fs = require('fs'), http = require('http'), path = require('path');
const { chromium } = require('playwright');
const ROOT = path.resolve(__dirname, '..'), BEELD = process.argv.includes('--beelden');
const TYPE = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => {
  let f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(ROOT)) { r.writeHead(403); return r.end(); }
  if (f.endsWith(path.sep)) f = path.join(f, 'index.html');
  fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'Content-Type': TYPE[path.extname(f)] || 'application/octet-stream' }); r.end(e ? '' : b); });
});
const knoppen = (s) => [...s.matchAll(/\[\[(.+?)\]\]/g)].map((m) => m[1]);

(async () => {
  await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
  const basis = `http://127.0.0.1:${server.address().port}`, browser = await chromium.launch(), fouten = [];
  const defs = fs.readdirSync(path.join(ROOT, 'content/tutorials')).filter((f) => /^[\w-]+\.js$/.test(f)).map((f) => require(path.join(ROOT, 'content/tutorials', f)));
  try {
    // Elke stap werkt los, dus ze gaan tegelijk (vier vensters).
    const werk = defs.flatMap((d) => d.stappen.map((s, i) => [d, s, i]));
    await Promise.all([1, 2, 3, 4].map(async () => { for (let w; (w = werk.shift());) await speel(...w); }));
    async function speel(d, s, i) {
      const p = await browser.newPage({ viewport: { width: 1420, height: 1000 }, deviceScaleFactor: 1.5, locale: 'nl-NL', timezoneId: 'Europe/Amsterdam' });
      // Alleen onze eigen bestanden: de controle hangt niet af van andere sites.
      await p.route('**/*', (r) => (r.request().url().startsWith(basis) ? r.continue() : r.abort()));
      p.on('pageerror', (e) => fouten.push(`${d.id}: fout in de pagina: ${e.message}`));
      await p.goto(`${basis}/academy/tutorials/${d.id}/`);
      await p.waitForFunction(() => window.tutorialSpeler);
      if (i === 0) { // de startknop moet echt aan te klikken zijn
        await p.click('.tut-start', { timeout: 5000 }).catch(() => fouten.push(`${d.id}: de startknop is niet aan te klikken`));
        await p.waitForSelector('.tut[data-staat="speelt"]', { timeout: 3000 }).catch(() => fouten.push(`${d.id}: de startknop doet niets`));
      }
      {
        const u = await p.evaluate((k) => window.tutorialSpeler.test(k), i), waar = `${d.id}, stap ${i + 1} (${s.titel[0]})`;
        if (!u.goed) fouten.push(`${waar}: ${u.fout}`);
        for (const c of new Set(u.onbekend)) fouten.push(`${waar}: de app vraagt "${c}", dat kent de nagebootste achterkant niet`);
        for (const k of new Set(s.tekst.flatMap(knoppen))) if (!u.gezien.toLowerCase().includes(k.toLowerCase())) fouten.push(`${waar}: "${k}" staat niet in beeld`);
        if (BEELD && u.goed) {
          await p.evaluate(([k, tot]) => window.tutorialSpeler.test(k, tot), [i, s.beeldNa ?? null]);
          await p.waitForTimeout(1200);
          const dir = path.join(ROOT, 'shared/assets/tutorials', d.id); fs.mkdirSync(dir, { recursive: true });
          await p.locator('.tut-doek').screenshot({ path: path.join(dir, `stap-${i + 1}.jpg`), type: 'jpeg', quality: 82 });
        }
      }
      await p.close();
    }
  } finally { await browser.close(); server.close(); }
  if (fouten.length) { console.error(`Tutorials kloppen niet meer:\n- ${fouten.join('\n- ')}`); process.exit(1); }
  console.log(`Tutorials: ${defs.length} afgespeeld, alles klopt`);
})().catch((e) => { console.error(e); process.exit(1); });
