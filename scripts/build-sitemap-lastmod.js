#!/usr/bin/env node
/**
 * Zet <lastmod> op elke URL in sitemap.xml.
 *
 * De datum is de dag waarop de inhoud van de pagina voor het laatst veranderde.
 * Dat staat in data/sitemap-lastmod.json: per URL een hash van de pagina en de
 * datum. Is de hash gelijk, dan blijft de datum staan; anders wordt het vandaag.
 * Zo werkt het ook in de dagelijkse workflow, waar git maar één commit kent.
 *
 *   node scripts/build-sitemap-lastmod.js          bijwerken
 *   node scripts/build-sitemap-lastmod.js --seed   ontbrekende datums uit de
 *                                                  git-geschiedenis halen (eenmalig,
 *                                                  heeft de volledige geschiedenis nodig)
 *
 * Draait als laatste stap: build-i18n-pages.js schrijft de taal-URL's opnieuw
 * en build-schema.js wijzigt de pagina's nog.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { execFileSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..');
const ORIGIN = 'https://open-aec.com';
const SITEMAP = path.join(ROOT, 'sitemap.xml');
const STORE = path.join(ROOT, 'data', 'sitemap-lastmod.json');
const SEED = process.argv.includes('--seed');

function fileFor(url) {
  let p = decodeURIComponent(url.slice(ORIGIN.length)).replace(/[?#].*$/, '');
  if (p.endsWith('/')) p += 'index.html';
  return p.replace(/^\//, '');
}

// Wat bij elke run meeverandert zonder dat de inhoud wijzigt, telt niet mee.
function hashOf(file) {
  const text = fs.readFileSync(path.join(ROOT, file), 'utf8')
    .replace(/\r\n?/g, '\n')
    .replace(/"dateModified":\s*"[^"]*"/g, '')
    .replace(/\?v=[0-9a-z.]+/gi, '');
  return crypto.createHash('sha1').update(text).digest('hex').slice(0, 12);
}

// Eén doorloop van de geschiedenis: de nieuwste commitdatum per bestand.
function gitDates(files) {
  const want = new Set(files);
  const dates = {};
  const out = execFileSync('git', ['log', '--format=%x01%cs', '--name-only', '--no-renames', 'HEAD'],
    { cwd: ROOT, encoding: 'utf8', maxBuffer: 1024 * 1024 * 1024 });
  let date = '';
  for (const line of out.split('\n')) {
    if (line.charCodeAt(0) === 1) date = line.slice(1);
    else if (line && want.has(line) && !dates[line]) dates[line] = date;
  }
  return dates;
}

const today = new Date().toISOString().slice(0, 10);
const store = fs.existsSync(STORE) ? JSON.parse(fs.readFileSync(STORE, 'utf8')) : {};
const lines = fs.readFileSync(SITEMAP, 'utf8').replace(/\r\n?/g, '\n').split('\n');
const rowRe = /^(\s*<url><loc>)([^<]+)(<\/loc>)(?:<lastmod>[^<]*<\/lastmod>)?(.*<\/url>)\s*$/;

const rows = [];
lines.forEach((line, i) => {
  const m = line.match(rowRe);
  if (!m || !m[2].startsWith(ORIGIN)) return;
  const file = fileFor(m[2]);
  if (fs.existsSync(path.join(ROOT, file))) rows.push({ i, m, url: m[2].slice(ORIGIN.length), file });
});

const seeded = SEED ? gitDates(rows.filter(r => !store[r.url]).map(r => r.file)) : {};
const next = {};
let changed = 0, kept = 0;
for (const r of rows) {
  const hash = hashOf(r.file);
  const old = store[r.url];
  let date;
  if (old && old[0] === hash) { date = old[1]; kept++; }
  else { date = (!old && seeded[r.file]) || today; changed++; }
  next[r.url] = [hash, date];
  lines[r.i] = `${r.m[1]}${r.m[2]}${r.m[3]}<lastmod>${date}</lastmod>${r.m[4]}`;
}

fs.writeFileSync(SITEMAP, lines.join('\n'));
const sorted = {};
for (const k of Object.keys(next).sort()) sorted[k] = next[k];
fs.writeFileSync(STORE, JSON.stringify(sorted, null, 0).replace(/\],/g, '],\n') + '\n');
console.log(`  sitemap.xml: ${rows.length} URL's met lastmod, ${changed} nieuw of gewijzigd, ${kept} ongewijzigd`);
