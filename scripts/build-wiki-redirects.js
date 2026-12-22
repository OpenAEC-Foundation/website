#!/usr/bin/env node
/**
 * build-wiki-redirects.js
 *
 * Laat oude adressen werken: alles onder /kennisbank/ en /en/kennisbank/, en
 * de adressen van wiki-artikelen die in een ander artikel zijn opgegaan. De
 * site is statisch, dus een verhuizing heeft twee lagen, uit twee bronnen:
 *
 *   data/wiki-redirects.json   { from, to, kind, reason, query? } per oud adres.
 *                              De plek waar je een verhuizing met de hand
 *                              vastlegt. Een oud adres mag ook onder /wiki/ of
 *                              /en/wiki/ liggen (kind "samengevoegd": artikel
 *                              opgegaan in een eigen wikipagina).
 *   content/wiki/*.nl.md       merged_from in de kop van een bewerkt artikel
 *                              (scripts/wiki-content.js). Elke oude slug krijgt
 *                              vanzelf /wiki/<oud>/ en /en/wiki/<oud>/ → het
 *                              nieuwe artikel, met het anker. Niet ook nog in
 *                              de lijst zetten.
 *
 * Ketens worden opgelost: wijst een regel naar een adres dat zelf doorverwijst
 * (/kennisbank/x/ → /wiki/x/ → /wiki/nieuw/#x), dan gaat hij in één stap naar
 * het einddoel.
 *
 * Uitvoer (gecommit, niet met de hand aanpassen):
 *
 *   <from>index.html           een stubpagina op elk oud adres: noindex, canonical
 *                              naar het nieuwe adres, meta refresh en een zichtbare
 *                              link (hetzelfde patroon als open-calculations-studio/).
 *                              Met "query": true stuurt een klein script de
 *                              querystring mee (de lezer: ?boek=…&p=…).
 *   deploy/wiki-redirects.conf nginx-regels met een echte 301 per adres. Dit
 *                              bestand moet één keer in de serverconfiguratie
 *                              worden opgenomen (buiten deze repo). Daarna zijn
 *                              de stubs alleen nog een vangnet.
 *
 * De mappen kennisbank/ en en/kennisbank/ zijn helemaal van dit script: alles
 * wat er staat en geen stub uit de lijst is, wordt verwijderd als het een
 * gegenereerde pagina is. In wiki/ en en/wiki/ ruimt het alleen zijn eigen
 * stubs op en overschrijft het nooit een pagina die geen stub is. De stubs hebben geen gedeelde navigatie en geen
 * data-i18n, staan niet in sitemap.xml, en "kennisbank" staat in de SKIP_DIRS
 * van de scripts die pagina's scannen.
 *
 * Het script stopt met een fout als een doel niet bestaat of als een oud adres
 * twee keer in de lijst staat. Draai het na build-kennisbank.js, build-boeken.js
 * en build-wiki-index.js:
 *
 *   node scripts/build-wiki-redirects.js
 */

'use strict';

const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const ORIGIN = 'https://open-aec.com';
const LIST = path.join(ROOT, 'data', 'wiki-redirects.json');
const CONF = path.join(ROOT, 'deploy', 'wiki-redirects.conf');
const MARK = '<!-- redirect: scripts/build-wiki-redirects.js, bron data/wiki-redirects.json -->';
const OWNED = ['kennisbank', 'en/kennisbank'];
// Pagina's die een generator ooit in kennisbank/ zette; die mag dit script opruimen.
const GENERATED = [MARK, 'scripts/build-kennisbank.js', 'scripts/build-boeken.js'];

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const decode = (s) => s.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, '\'');

const { merges } = require('./wiki-content');

const { redirects: listed } = JSON.parse(fs.readFileSync(LIST, 'utf8'));

// Samengevoegde artikelen uit content/wiki/: oud adres → nieuw artikel met anker.
const derived = [];
for (const [old, m] of merges()) {
  const to = `/wiki/${m.to}/${m.anchor ? '#' + m.anchor : ''}`;
  const reason = `opgegaan in het artikel ${m.to}`;
  derived.push({ from: `/wiki/${old}/`, to, kind: 'samengevoegd', reason, derived: true });
  derived.push({ from: `/en/wiki/${old}/`, to: m.en ? '/en' + to : to, kind: 'samengevoegd', reason, derived: true });
}
const redirects = [...listed.map(r => ({ ...r })), ...derived];

// Ketens oplossen: een doel dat zelf een oud adres is, wordt het einddoel.
{
  const byFrom = new Map(redirects.map(r => [r.from, r]));
  for (const r of redirects) {
    const hops = new Set([r.from]);
    for (;;) {
      const next = byFrom.get(r.to.replace(/[#?].*$/, ''));
      if (!next || /[?]/.test(r.to)) break;
      if (hops.has(next.from)) { console.error(`Kring in de doorverwijzingen bij ${r.from}`); process.exit(1); }
      hops.add(next.from);
      // Een eigen anker van de regel gaat voor; anders het anker van de volgende stap.
      const own = (r.to.match(/#.*$/) || [''])[0];
      r.to = own && !/#/.test(next.to) ? next.to + own : next.to;
    }
  }
}

// ---------- controleren ----------

const problems = [];
const seen = new Set();
function targetFile(to) {
  const p = to.replace(/[#?].*$/, '');
  return path.join(ROOT, p.replace(/^\//, ''), p.endsWith('/') ? 'index.html' : '');
}
for (const r of redirects) {
  if (!/^\/(en\/)?kennisbank\/([^?#]*\/)?$/.test(r.from) && !/^\/(en\/)?wiki\/[a-z0-9-]+\/$/.test(r.from)) problems.push(`${r.from}: oud adres moet onder /kennisbank/ of /en/kennisbank/ liggen, of een artikel onder /wiki/ of /en/wiki/ zijn, en op / eindigen`);
  if (seen.has(r.from)) problems.push(`${r.from}: staat twee keer in de lijst`);
  seen.add(r.from);
  if (!r.reason) problems.push(`${r.from}: geen reden`);
  if (!/^\/[^/]/.test(r.to) || /^\/(en\/)?kennisbank\//.test(r.to)) problems.push(`${r.from}: doel ${r.to} is geen adres buiten /kennisbank/`);
  else if (!fs.existsSync(targetFile(r.to))) problems.push(`${r.from}: doel ${r.to} bestaat niet`);
  else {
    const frag = (r.to.match(/#(.+)$/) || [])[1];
    if (frag && !new RegExp(`\\sid="${frag.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}"`).test(fs.readFileSync(targetFile(r.to), 'utf8'))) problems.push(`${r.from}: anker #${frag} staat niet op ${r.to.replace(/#.*$/, '')}`);
  }
}
if (problems.length) {
  console.error('data/wiki-redirects.json klopt niet:\n  ' + problems.join('\n  '));
  process.exit(1);
}

// ---------- stubpagina's ----------

function titleOf(to) {
  const html = fs.readFileSync(targetFile(to), 'utf8');
  const m = html.match(/<title>([\s\S]*?)<\/title>/);
  return m ? decode(m[1].trim()) : 'OpenAEC';
}

function stub(r) {
  const en = r.from.startsWith('/en/');
  const title = titleOf(r.to);
  const canonical = ORIGIN + r.to.replace(/#.*$/, '');
  const refresh = `<meta http-equiv="refresh" content="0; url=${esc(r.to)}">`;
  // Met een querystring: het script stuurt hem mee; zonder JavaScript de gewone refresh.
  const go = r.query
    ? `<script>location.replace(${JSON.stringify(r.to)} + location.search + location.hash);</script>\n  <noscript>${refresh}</noscript>`
    : refresh;
  return `<!DOCTYPE html>
<html lang="${en ? 'en' : 'nl'}">
<head>
  <meta charset="UTF-8">
  <title>${esc(title)}</title>
  <meta name="robots" content="noindex">
  ${MARK}
  ${go}
  <link rel="canonical" href="${esc(canonical)}">
</head>
<body>
  <p>${en ? 'This page has moved:' : 'Deze pagina is verhuisd:'} <a href="${esc(r.to)}">${esc(title)}</a></p>
</body>
</html>
`;
}

let written = 0;
const keep = new Set();
for (const r of redirects) {
  const file = path.join(ROOT, r.from.replace(/^\//, ''), 'index.html');
  keep.add(path.resolve(file));
  const html = stub(r);
  if (fs.existsSync(file) && fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n') === html) continue;
  // Buiten kennisbank/ nooit een echte pagina overschrijven.
  if (fs.existsSync(file) && !OWNED.some(d => r.from.startsWith(`/${d}/`)) && !GENERATED.some(m => fs.readFileSync(file, 'utf8').includes(m))) {
    console.error(`${r.from}: op dit adres staat een pagina die geen doorverwijzing is. Haal de pagina weg of de regel.`);
    process.exit(1);
  }
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, html);
  written++;
}

// Opruimen: gegenereerde pagina's in kennisbank/ die niet (meer) in de lijst staan.
let removed = 0;
const strange = [];
function sweep(dir) {
  if (!fs.existsSync(dir)) return;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) { sweep(p); if (!fs.readdirSync(p).length) fs.rmdirSync(p); continue; }
    if (keep.has(path.resolve(p))) continue;
    const own = e.name === 'index.html' && GENERATED.some(m => fs.readFileSync(p, 'utf8').includes(m));
    if (own) { fs.rmSync(p); removed++; } else strange.push(path.relative(ROOT, p).split(path.sep).join('/'));
  }
}
for (const d of OWNED) sweep(path.join(ROOT, d));
// In wiki/ en en/wiki/ alleen de eigen stubs die niet meer in de lijst staan.
for (const d of ['wiki', 'en/wiki']) {
  const dir = path.join(ROOT, d);
  if (!fs.existsSync(dir)) continue;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const f = path.join(dir, e.name, 'index.html');
    if (!e.isDirectory() || keep.has(path.resolve(f)) || !fs.existsSync(f) || !fs.readFileSync(f, 'utf8').includes(MARK)) continue;
    fs.rmSync(f); removed++;
    if (!fs.readdirSync(path.join(dir, e.name)).length) fs.rmdirSync(path.join(dir, e.name));
  }
}

// Een oud adres hoort niet in sitemap.xml.
const sitemap = fs.existsSync(path.join(ROOT, 'sitemap.xml')) ? fs.readFileSync(path.join(ROOT, 'sitemap.xml'), 'utf8') : '';
const inSitemap = redirects.filter(r => sitemap.includes(`<loc>${ORIGIN}${r.from}</loc>`)).map(r => r.from);

// ---------- nginx ----------

// Een exacte location per adres, met en zonder slash aan het eind. $is_args$args
// neemt de querystring mee; een doel met een eigen querystring krijgt die niet.
const lines = [
  '# Generated by scripts/build-wiki-redirects.js from data/wiki-redirects.json.',
  '# Do not edit by hand. Include it once inside the server block of open-aec.com:',
  '#     include /etc/nginx/snippets/wiki-redirects.conf;',
  '# It gives every old address (under /kennisbank/, and merged wiki articles) a real',
  '# 301. Until it is included, the stub pages catch those addresses.',
  '',
];
for (const r of redirects) {
  const target = r.to.includes('?') ? r.to : r.to.replace(/(#.*)?$/, (h) => '$is_args$args' + (h || ''));
  const bare = r.from.replace(/\/$/, '');
  lines.push(`location = ${bare} { return 301 ${target}; }`);
  lines.push(`location = ${r.from} { return 301 ${target}; }`);
}
const conf = lines.join('\n') + '\n';
let confWritten = false;
if (!fs.existsSync(CONF) || fs.readFileSync(CONF, 'utf8').replace(/\r\n/g, '\n') !== conf) { fs.writeFileSync(CONF, conf); confWritten = true; }

const kinds = {};
for (const r of redirects) kinds[r.kind] = (kinds[r.kind] || 0) + 1;
console.log(`Redirects: ${redirects.length} oude adressen (${Object.entries(kinds).map(([k, n]) => `${n} ${k}`).join(', ')})`);
console.log(`  stubpagina's geschreven: ${written}, oude pagina's verwijderd: ${removed}, nginx-bestand ${confWritten ? 'bijgewerkt' : 'ongewijzigd'}`);
if (inSitemap.length) console.log(`  LET OP, deze oude adressen staan nog in sitemap.xml (haal ze eruit): ${inSitemap.join(', ')}`);
if (strange.length) console.log('  LET OP, onbekende bestanden in kennisbank/ (blijven staan): ' + strange.join(', '));
