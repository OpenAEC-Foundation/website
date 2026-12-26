#!/usr/bin/env node
/**
 * build-academy-tabs.js
 *
 * Zet de tabs "Leren · Wiki · Bibliotheek · Details" (scripts/academy-tabs.js) op de
 * pagina's van de Academy: elke index.html onder academy/ en en/academy/, en de
 * Duitse bibliotheekpagina (de/academy/bibliotheek/).
 * Het blok staat tussen <!-- academy-tabs:start --> en <!-- academy-tabs:end -->,
 * direct na <main id="main">, plus een link naar shared/academy-tabs.css in de
 * kop. Opnieuw draaien is veilig; een tweede run schrijft niets.
 *
 * Overgeslagen: de boekpagina's en de lezer onder academy/bibliotheek/ (die
 * maakt scripts/build-boeken.js, met de tabs er al in) en pagina's zonder
 * gedeelde navigatie.
 *
 * Draai dit na scripts/academy/build-consultant.js en na het toevoegen van een
 * Academy-pagina:
 *
 *   node scripts/build-academy-tabs.js
 */

'use strict';

const fs = require('fs');
const path = require('path');
const { applyTabs } = require('./academy-tabs');

const ROOT = path.resolve(__dirname, '..');
const BOOK_MARK = 'scripts/build-boeken.js';

function walk(dir, out = []) {
  if (!fs.existsSync(dir)) return out;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, out);
    else if (e.name === 'index.html') out.push(p);
  }
  return out;
}

let written = 0, skipped = 0, total = 0;
for (const [dir, lang] of [['academy', 'nl'], ['en/academy', 'en'], ['de/academy/bibliotheek', 'de']]) {
  for (const file of walk(path.join(ROOT, dir))) {
    const rel = path.relative(ROOT, file).split(path.sep).join('/');
    const raw = fs.readFileSync(file, 'utf8');
    if (raw.includes(BOOK_MARK) || !raw.includes('id="shared-nav"')) { skipped++; continue; }
    total++;
    const crlf = raw.includes('\r\n');
    const active = /^(?:en\/)?academy\/index\.html$/.test(rel) ? 'overzicht' : /(?:^|\/)academy\/ai-skills\//.test(rel) ? 'ai-skills' : (rel.match(/(?:^|\/)academy\/(bibliotheek|details)\/index\.html$/) || [])[1] || 'leren';
    let html;
    try { html = applyTabs(raw.replace(/\r\n/g, '\n'), lang, active); } catch (e) { throw new Error(`${rel}: ${e.message}`); }
    if (crlf) html = html.replace(/\n/g, '\r\n');
    if (html !== raw) { fs.writeFileSync(file, html); written++; }
  }
}
console.log(`Academy-tabs: ${total} pagina's, ${written} geschreven, ${skipped} overgeslagen`);
