#!/usr/bin/env node
/**
 * Zet de wekelijkse changelog van OpenAEC Origin op de productpagina.
 *
 *   node scripts/build-origin-changelog.js             ophalen en schrijven
 *   node scripts/build-origin-changelog.js --offline   alleen schrijven, uit data/origin-changelog.json
 *
 * Bron: CHANGELOG.md in OpenAECStudio/openaec-origin (Nederlands, een tabel per
 * week). De Engelse tekst per versie staat met de hand in
 * data/origin-changelog-en.json. Ontbreekt die, dan staat er op de andere
 * taalversies zolang de Nederlandse regel, met lang="nl".
 *
 * Schrijft tussen <!-- origin-log:start --> en <!-- origin-log:end --> op de
 * Nederlandse pagina en de vijf taalversies, en kiest daar de Engelse
 * schermafbeelding als die er is. Draai dit na build-i18n-pages.js, want dat
 * maakt de taalversies opnieuw uit de Nederlandse pagina.
 */
'use strict';

const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..');
const DATA = path.join(ROOT, 'data', 'origin-changelog.json');
const EN = path.join(ROOT, 'data', 'origin-changelog-en.json');
const SLUG = 'openaec-origin';
const LANGS = {
  nl: { locale: 'nl-NL', week: 'Week', to: 'tot en met', count: (n) => `${n} ${n === 1 ? 'versie' : 'versies'}` },
  en: { locale: 'en-GB', week: 'Week', to: 'to', count: (n) => `${n} ${n === 1 ? 'version' : 'versions'}` },
  fr: { locale: 'fr-FR', week: 'Semaine', to: 'au', count: (n) => `${n} ${n === 1 ? 'version' : 'versions'}` },
  tr: { locale: 'tr-TR', week: 'Hafta', to: '–', count: (n) => `${n} sürüm` },
  es: { locale: 'es-ES', week: 'Semana', to: 'al', count: (n) => `${n} ${n === 1 ? 'versión' : 'versiones'}` },
  de: { locale: 'de-DE', week: 'Woche', to: 'bis', count: (n) => `${n} ${n === 1 ? 'Version' : 'Versionen'}` },
};
const MONTHS = ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december'];

// Het jaartal staat niet in de koppen. De lijst loopt van nieuw naar oud: een
// weeknummer dat hoger is dan dat van de week erboven hoort bij het jaar ervoor.
function parse(md, year) {
  const weeks = [];
  let y = year;
  for (const block of md.split(/^## /m).slice(1)) {
    const head = /^Week (\d+) \((\d+)(?: ([a-z]+))? tot en met (\d+) ([a-z]+)\)/.exec(block);
    if (!head) continue;
    const week = Number(head[1]);
    const last = weeks[weeks.length - 1];
    if (last && week > last.week) y -= 1;
    const endMonth = MONTHS.indexOf(head[5]);
    const startMonth = head[3] ? MONTHS.indexOf(head[3]) : endMonth;
    const iso = (yr, m, d) => `${yr}-${String(m + 1).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
    const items = [...block.matchAll(/^\| ([^|]+) \| (.+) \|$/gm)]
      .filter((m) => /\d/.test(m[1]))
      .map((m) => ({ version: m[1].trim(), text: m[2].trim() }));
    if (items.length) weeks.push({ week, from: iso(startMonth > endMonth ? y - 1 : y, startMonth, Number(head[2])), to: iso(y, endMonth, Number(head[4])), items });
  }
  return weeks;
}

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const inline = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/`(.+?)`/g, '<code>$1</code>');

function render(weeks, lang, en) {
  const t = LANGS[lang];
  const day = (iso) => new Intl.DateTimeFormat(t.locale, { day: 'numeric', month: 'long', timeZone: 'UTC' }).format(new Date(`${iso}T00:00:00Z`));
  return weeks.map((w, i) => {
    const rows = w.items.map((it) => {
      const english = lang === 'nl' ? null : en[it.version];
      const attr = lang !== 'nl' && !english ? ' lang="nl"' : lang !== 'nl' && lang !== 'en' ? ' lang="en"' : '';
      return `        <li><span class="ol-v">${esc(it.version)}</span><span${attr}>${inline(english || it.text)}</span></li>`;
    }).join('\n');
    return `      <details class="ol-week"${i === 0 ? ' open' : ''}>\n        <summary><strong>${t.week} ${w.week}</strong><span>${day(w.from)} ${t.to} ${day(w.to)}</span><em>${t.count(w.items.length)}</em></summary>\n        <ul>\n${rows}\n        </ul>\n      </details>`;
  }).join('\n');
}

async function load() {
  if (process.argv.includes('--offline')) return JSON.parse(fs.readFileSync(DATA, 'utf8'));
  const headers = { Accept: 'application/vnd.github.raw', 'User-Agent': 'openaec-website' };
  if (process.env.GITHUB_TOKEN) headers.Authorization = `Bearer ${process.env.GITHUB_TOKEN}`;
  const res = await fetch('https://api.github.com/repos/OpenAECStudio/openaec-origin/contents/CHANGELOG.md', { headers });
  if (!res.ok) throw new Error(`CHANGELOG.md van Origin: ${res.status}`);
  const md = await res.text();
  const newest = Number((/^## Week (\d+)/m.exec(md) || [])[1]);
  const now = new Date();
  // In januari kan de nieuwste week nog van vorig jaar zijn.
  const year = now.getUTCFullYear() - (now.getUTCMonth() === 0 && newest > 40 ? 1 : 0);
  const weeks = parse(md, year);
  if (!weeks.length) throw new Error('geen weken gevonden in CHANGELOG.md van Origin');
  const data = { source: 'https://github.com/OpenAECStudio/openaec-origin/blob/main/CHANGELOG.md', weeks };
  fs.writeFileSync(DATA, `${JSON.stringify(data, null, 2)}\n`);
  return data;
}

async function main() {
  const { weeks } = await load();
  const en = JSON.parse(fs.readFileSync(EN, 'utf8'));
  for (const lang of Object.keys(LANGS)) {
    const file = path.join(ROOT, lang === 'nl' ? '' : lang, SLUG, 'index.html');
    if (!fs.existsSync(file)) continue;
    const old = fs.readFileSync(file, 'utf8');
    const eol = old.includes('\r\n') ? '\r\n' : '\n';
    let html = old.replace(/(<!-- origin-log:start -->)[\s\S]*?(<!-- origin-log:end -->)/, (_, a, b) => `${a}\n${render(weeks, lang, en)}\n      ${b}`.replace(/\n/g, eol));
    if (lang !== 'nl') {
      html = html.replace(/\/shared\/assets\/screenshots\/origin\/nl\/([a-z-]+\.webp)/g, (m, f) =>
        (fs.existsSync(path.join(ROOT, 'shared/assets/screenshots/origin/en', f)) ? `/shared/assets/screenshots/origin/en/${f}` : m));
    }
    if (html !== old) fs.writeFileSync(file, html);
  }
  const missing = weeks.flatMap((w) => w.items).map((i) => i.version).filter((v) => !en[v]);
  console.log(`Origin: ${weeks.length} weken, ${weeks.reduce((n, w) => n + w.items.length, 0)} versies`);
  if (missing.length) console.log(`Nog zonder Engelse tekst (data/origin-changelog-en.json): ${missing.join(', ')}`);
}

main().catch((err) => { console.error(err.message); process.exit(1); });
