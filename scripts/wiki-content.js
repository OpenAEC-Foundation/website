/**
 * wiki-content.js
 *
 * Leest de bewerkte wiki-artikelen uit content/wiki/. Eén plek voor
 * scripts/build-kennisbank.js (bouwt de pagina's), scripts/wiki-structure.js
 * (onderwerp en groep), scripts/build-wiki-redirects.js (oude adressen) en
 * scripts/wiki-content-new.js (begin van een nieuw bestand).
 *
 *   content/wiki/<slug>.nl.md   het artikel, Nederlands. De kop (front matter)
 *                               van dit bestand geldt voor beide talen.
 *   content/wiki/<slug>.en.md   hetzelfde artikel in het Engels. In de kop
 *                               alleen title en description.
 *
 * Kop van het Nederlandse bestand:
 *
 *   ---
 *   title: Checklists per tekening
 *   description: Eén zin voor zoekmachines en de index, hooguit 160 tekens.
 *   subject: tekenen/checklists          sleutel uit GROUPS in wiki-structure.js
 *   authors: [lara-nazari, maarten-vroegindeweij]     ids uit wiki-authors.js
 *   updated: 2026-12-22
 *   sources:                             titel | adres op bouw.wiki | revisie
 *     - Voorschriften palenplan | https://bouw.wiki/wiki/Voorschriften_palenplan | 2286
 *   merged_from:                         oude slugs, met het anker in het nieuwe artikel
 *     - voorschriften-palenplan#palenplan
 *   ---
 *
 * Een bestand met de slug van een overgenomen artikel vervangt dat artikel.
 * Een slug in merged_from wordt niet meer gebouwd en verwijst door naar dit
 * artikel. De volledige uitleg staat in content/wiki/README.md.
 */

'use strict';

const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const DIR = path.join(ROOT, 'content', 'wiki');
const SLUG = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const LIST_KEYS = new Set(['authors', 'sources', 'merged_from']);

/** Kop en tekst van een bestand. Lijsten: "[a, b]" op één regel of "- a" per regel. */
function parse(text, file) {
  text = text.replace(/^\uFEFF/, '').replace(/\r\n/g, '\n');
  const m = text.match(/^---\n([\s\S]*?)\n---\n?/);
  if (!m) throw new Error(`${file}: geen kop (--- … ---) aan het begin`);
  const meta = {};
  let key = null;
  for (const line of m[1].split('\n')) {
    if (!line.trim() || /^\s*#/.test(line)) continue;
    const item = line.match(/^\s+-\s+(.*)$/);
    if (item) {
      if (!key || !Array.isArray(meta[key])) throw new Error(`${file}: lijstregel zonder sleutel: ${line.trim()}`);
      meta[key].push(unquote(item[1].trim()));
      continue;
    }
    const kv = line.match(/^([a-z_]+):\s*(.*)$/);
    if (!kv) throw new Error(`${file}: regel in de kop niet begrepen: ${line}`);
    key = kv[1];
    const v = kv[2].trim();
    if (LIST_KEYS.has(key)) {
      meta[key] = v ? v.replace(/^\[|\]$/g, '').split(',').map(s => unquote(s.trim())).filter(Boolean) : [];
    } else {
      meta[key] = unquote(v);
    }
  }
  return { meta, body: text.slice(m[0].length) };
}
function unquote(s) {
  return s.replace(/^"(.*)"$/, '$1').replace(/^'(.*)'$/, '$1');
}

let cache = null;

/**
 * Alle bewerkte artikelen: [{ slug, title, description, subject, authors,
 * updated, sources: [{ title, url, revision }], merged: [{ slug, anchor }],
 * nl: { file, rel, body }, en: { file, rel, title, description, body } | null }].
 */
function readContent() {
  if (cache) return cache;
  const out = [];
  if (!fs.existsSync(DIR)) return (cache = out);
  const problems = [];
  const files = fs.readdirSync(DIR).filter(f => f.endsWith('.md') && f !== 'README.md').sort();
  for (const f of files) {
    const m = f.match(/^(.+)\.(nl|en)\.md$/);
    if (!m || !SLUG.test(m[1])) { problems.push(`${f}: naam moet <slug>.nl.md of <slug>.en.md zijn (kleine letters, cijfers, streepjes)`); continue; }
    if (m[2] === 'en' && !files.includes(`${m[1]}.nl.md`)) problems.push(`${f}: het Nederlandse bestand ${m[1]}.nl.md ontbreekt`);
  }
  for (const f of files.filter(x => x.endsWith('.nl.md'))) {
    const slug = f.replace(/\.nl\.md$/, '');
    if (!SLUG.test(slug)) continue;
    const rel = `content/wiki/${f}`;
    let nl;
    try { nl = parse(fs.readFileSync(path.join(DIR, f), 'utf8'), rel); } catch (e) { problems.push(e.message); continue; }
    const a = nl.meta;
    for (const k of ['title', 'description', 'subject', 'updated']) if (!a[k]) problems.push(`${rel}: ${k} ontbreekt in de kop`);
    if (a.updated && !/^\d{4}-\d{2}-\d{2}$/.test(a.updated)) problems.push(`${rel}: updated moet jjjj-mm-dd zijn`);
    if (!a.authors || !a.authors.length) problems.push(`${rel}: authors ontbreekt in de kop`);
    const sources = (a.sources || []).map((s) => {
      const p = s.split('|').map(x => x.trim());
      if (p.length < 2 || !/^https?:\/\//.test(p[1])) problems.push(`${rel}: bron "${s}" moet "titel | adres | revisie" zijn`);
      return { title: p[0], url: p[1], revision: p[2] || '' };
    });
    const merged = (a.merged_from || []).map((s) => {
      const [old, anchor] = s.split('#');
      if (!SLUG.test(old)) problems.push(`${rel}: merged_from "${s}" is geen slug`);
      if (old === slug) problems.push(`${rel}: merged_from noemt het artikel zelf; een bestand met dezelfde slug vervangt het oude artikel al`);
      return { slug: old, anchor: anchor || '' };
    });
    let en = null;
    const enFile = path.join(DIR, `${slug}.en.md`);
    if (fs.existsSync(enFile)) {
      const enRel = `content/wiki/${slug}.en.md`;
      try {
        const p = parse(fs.readFileSync(enFile, 'utf8'), enRel);
        for (const k of ['title', 'description']) if (!p.meta[k]) problems.push(`${enRel}: ${k} ontbreekt in de kop`);
        en = { file: enFile, rel: enRel, title: p.meta.title, description: p.meta.description, body: p.body };
      } catch (e) { problems.push(e.message); }
    }
    out.push({
      slug, title: a.title, description: a.description, subject: a.subject, authors: a.authors || [],
      updated: a.updated, sources, merged, nl: { file: path.join(DIR, f), rel, body: nl.body }, en,
    });
  }
  const seen = new Map();
  for (const a of out) {
    for (const m of a.merged) {
      if (seen.has(m.slug)) problems.push(`${a.nl.rel}: ${m.slug} staat ook in merged_from van ${seen.get(m.slug)}`);
      seen.set(m.slug, a.slug);
      if (out.some(x => x.slug === m.slug)) problems.push(`${a.nl.rel}: ${m.slug} staat in merged_from maar heeft ook een eigen bestand`);
    }
  }
  if (problems.length) throw new Error('content/wiki klopt niet:\n  ' + problems.join('\n  '));
  return (cache = out);
}

/** Oude slug → { to: nieuwe slug, anchor, en: heeft het nieuwe artikel een Engelse versie }. */
function merges() {
  const map = new Map();
  for (const a of readContent()) for (const m of a.merged) map.set(m.slug, { to: a.slug, anchor: m.anchor, en: !!a.en });
  return map;
}

module.exports = { DIR, parse, readContent, merges };
