#!/usr/bin/env node
/**
 * build-release-notes-i18n.js
 *
 * Release notes come from GitHub in the language the developer wrote them in,
 * often Dutch. The translations live in data/release-notes-i18n/<lang>.json,
 * one entry per line, keyed by repo and text without version numbers (the same
 * key build-news-weeks.js uses).
 *
 * The browser cannot use that store directly: it is large and its key needs
 * SHA-1. This script writes one small file per repo and language,
 * data/release-notes-i18n/repo/<repo>.<lang>.json, keyed by a short hash of the
 * exact line. shared/release-notes.js loads it for the visitor's language.
 *
 * Inputs:  data/release-notes/<repo>.json, data/release-notes-i18n/<lang>.json
 * Outputs: data/release-notes-i18n/repo/<repo>.<lang>.json
 *
 * Run after generate-release-notes.js: `node scripts/build-release-notes-i18n.js`
 */
'use strict';

const fs = require('fs');
const path = require('path');
const { LANGS, storeId, lineKey, loadStore } = require('./lib/release-notes-i18n.js');

const ROOT = path.resolve(__dirname, '..');
const SRC = path.join(ROOT, 'data', 'release-notes');
const OUT = path.join(ROOT, 'data', 'release-notes-i18n', 'repo');

const stores = Object.fromEntries(LANGS.map((l) => [l, loadStore(ROOT, l)]));
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });

let files = 0;
const available = [];
const totals = Object.fromEntries(LANGS.map((l) => [l, 0]));
for (const f of fs.readdirSync(SRC).filter((n) => n.endsWith('.json')).sort()) {
  const repo = f.slice(0, -5);
  const data = JSON.parse(fs.readFileSync(path.join(SRC, f), 'utf8'));
  const lines = new Set();
  for (const g of data.groups || []) for (const r of g.releases || []) for (const c of r.changes || []) lines.add(String(c));
  for (const lang of LANGS) {
    const map = {};
    for (const line of lines) {
      const tr = stores[lang][storeId(repo, line)];
      if (tr && tr !== line) map[lineKey(line)] = tr;
    }
    const n = Object.keys(map).length;
    if (!n) continue;
    fs.writeFileSync(path.join(OUT, `${repo}.${lang}.json`), JSON.stringify(map) + '\n');
    files++;
    available.push(repo + '.' + lang);
    totals[lang] += n;
  }
}
// The widget reads this list first, so it never asks for a file that is not there.
fs.writeFileSync(path.join(OUT, 'index.json'), JSON.stringify(available) + '\n');
console.log(`✓ release-notes-i18n/repo: ${files} bestanden (${LANGS.map((l) => `${l} ${totals[l]}`).join(', ')})`);
