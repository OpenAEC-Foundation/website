#!/usr/bin/env node
/**
 * wiki-content-new.js
 *
 * Maakt het begin van een bewerkt wiki-artikel: content/wiki/<slug>.nl.md en
 * <slug>.en.md met een ingevulde kop. De bronnen (titel, adres en revisie op
 * bouw.wiki) haalt het uit de import in master-builder-library. Daarna schrijf
 * je zelf de tekst. Bestaande bestanden blijven staan.
 *
 *   node scripts/wiki-content-new.js <nieuwe-slug> <groep> <oude-slug> [<oude-slug> …]
 *
 *   node scripts/wiki-content-new.js tekeningen-controleren tekenen/controleren \
 *        controle-stukken-van-derden kwaliteit-tekenwerk
 *
 * <groep> is een sleutel uit GROUPS in scripts/wiki-structure.js. Is de nieuwe
 * slug gelijk aan een oude slug, dan vervangt het bestand dat artikel en komt
 * die slug niet in merged_from. Zet achter elke regel in merged_from zelf het
 * anker van het hoofdstuk waar de oude tekst nu staat (slug#anker).
 * Zie content/wiki/README.md.
 */

'use strict';

const fs = require('fs');
const path = require('path');
const { GROUPS } = require('./wiki-structure');
const { DIR } = require('./wiki-content');

const SRC = path.resolve(process.env.WIKI_IMPORT || 'C:/Users/rickd/Documents/GitHub/master-builder-library');
const [slug, group, ...old] = process.argv.slice(2);
if (!slug || !group || !old.length) { console.error('Gebruik: node scripts/wiki-content-new.js <nieuwe-slug> <groep> <oude-slug> [<oude-slug> …]'); process.exit(1); }
if (!GROUPS[group]) { console.error(`Groep "${group}" bestaat niet. Kies uit:\n  ${Object.keys(GROUPS).join('\n  ')}`); process.exit(1); }

// Zelfde slug-regel als scripts/build-kennisbank.js.
function slugify(s) {
  return String(s).normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/ß/g, 'ss').replace(/æ/g, 'ae').replace(/œ/g, 'oe').replace(/ø/g, 'o')
    .toLowerCase().replace(/&[a-z#0-9]+;/g, ' ').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').replace(/-{2,}/g, '-');
}
const bySlug = new Map();
for (const f of fs.readdirSync(path.join(SRC, 'raw')).filter(x => x.endsWith('.md')).sort()) {
  const head = fs.readFileSync(path.join(SRC, 'raw', f), 'utf8').split(/\r?\n---/)[0];
  const get = (k) => ((head.match(new RegExp(`^${k}:\\s*"?(.*?)"?\\s*$`, 'm')) || [])[1] || '');
  const title = get('original_title') || f.replace(/\.md$/, '').replace(/_/g, ' ');
  bySlug.set(slugify(title), { title, url: get('source_url'), rev: get('wiki_revision'), file: f });
}
const missing = old.filter(o => !bySlug.has(o));
if (missing.length) { console.error(`Niet in de import gevonden: ${missing.join(', ')}`); process.exit(1); }

const today = new Date().toISOString().slice(0, 10);
const merged = old.filter(o => o !== slug);
const nl = `---
title: TITEL
description: Eén zin voor zoekmachines en de index, hooguit 160 tekens.
subject: ${group}
authors: [lara-nazari, maarten-vroegindeweij]
updated: ${today}
sources:
${old.map(o => { const s = bySlug.get(o); return `  - ${s.title} | ${s.url} | ${s.rev}`; }).join('\n')}
${merged.length ? `merged_from:\n${merged.map(o => `  - ${o}`).join('\n')}\n` : ''}---

Inleiding in twee of drie zinnen.

## Eerste hoofdstuk {#eerste-hoofdstuk}

`;
const en = `---
title: TITLE
description: One sentence for search engines and the index, at most 160 characters.
---

Introduction in two or three sentences.

## First chapter {#eerste-hoofdstuk}

`;
fs.mkdirSync(DIR, { recursive: true });
for (const [name, text] of [[`${slug}.nl.md`, nl], [`${slug}.en.md`, en]]) {
  const file = path.join(DIR, name);
  if (fs.existsSync(file)) { console.log(`bestaat al, niet overschreven: content/wiki/${name}`); continue; }
  fs.writeFileSync(file, text);
  console.log(`gemaakt: content/wiki/${name}`);
}
console.log('Brontekst om te bewerken:');
for (const o of old) console.log(`  ${path.join(SRC, 'raw', bySlug.get(o).file)}`);
