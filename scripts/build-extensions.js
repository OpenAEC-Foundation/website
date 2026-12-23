#!/usr/bin/env node
/**
 * Zet de extensies uit data/extensions.json als kaarten op /extensions/, op de
 * Nederlandse pagina en de vijf taalversies. De beschrijvingen zijn er in het
 * Nederlands en Engels; de andere talen tonen de Engelse tekst (lang="en").
 *
 *   node scripts/build-extensions.js
 *
 * Draai dit na build-i18n-pages.js: dat maakt de taalversies opnieuw uit de
 * Nederlandse pagina. Een extensie toevoegen is een regel in de JSON.
 */
'use strict';

const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..');
const { hosts, extensions } = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/extensions.json'), 'utf8'));
const T = {
  nl: { for: 'Voor', by: 'Door', soon: 'Binnenkort', builtin: 'Zit erin', view: 'Bekijk', all: 'Alle tools' },
  en: { for: 'For', by: 'By', soon: 'Coming soon', builtin: 'Built in', view: 'View', all: 'All tools' },
  fr: { for: 'Pour', by: 'Par', soon: 'Bientôt', builtin: 'Intégrée', view: 'Voir', all: 'Tous les outils' },
  tr: { for: 'Araç:', by: 'Geliştiren:', soon: 'Yakında', builtin: 'Yerleşik', view: 'Görüntüle', all: 'Tüm araçlar' },
  es: { for: 'Para', by: 'Por', soon: 'Próximamente', builtin: 'Incluida', view: 'Ver', all: 'Todas las herramientas' },
  de: { for: 'Für', by: 'Von', soon: 'Demnächst', builtin: 'Enthalten', view: 'Ansehen', all: 'Alle Tools' },
};
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
const icon = (f) => `/shared/assets/app-icons/${f}`;

for (const e of extensions) if (!hosts.some((h) => h.id === e.host)) throw new Error(`onbekende tool "${e.host}" bij ${e.name}`);

function filters(t) {
  const btn = (id, label, img, n) => `        <button type="button" class="ext-filter" data-host="${id}" aria-pressed="${id === 'all'}">${img ? `<img src="${icon(img)}" alt="" width="22" height="22">` : ''}${label} <span>${n}</span></button>`;
  return [btn('all', t.all, '', extensions.length), ...hosts.map((h) => btn(h.id, h.name, h.icon, extensions.filter((e) => e.host === h.id).length))].join('\n');
}

function cards(t, lang) {
  return extensions.map((e) => {
    const host = hosts.find((h) => h.id === e.host);
    const name = lang === 'nl' && e.nameNl ? e.nameNl : e.name;
    const text = lang === 'nl' ? e.nl : e.en;
    const page = e.url && e.url.startsWith('/') && lang !== 'nl' ? `/${lang}${e.url}` : e.url;
    const ext = e.url && !e.url.startsWith('/') ? ' target="_blank" rel="noopener"' : '';
    const badge = e.soon ? `<em class="ext-badge is-soon">${t.soon}</em>` : e.builtin ? `<em class="ext-badge">${t.builtin}</em>` : '';
    return `        <article class="ext-card" data-host="${e.host}">
          <p class="ext-host"><img src="${icon(host.icon)}" alt="" width="20" height="20" loading="lazy">${t.for} ${host.name}${badge}</p>
          <h3>${esc(name)}</h3>
          <p class="ext-text"${lang === 'nl' || lang === 'en' ? '' : ' lang="en"'}>${esc(text)}</p>
          <p class="ext-foot"><span>${t.by} ${esc(e.by)}</span>${page ? `<a href="${page}"${ext} aria-label="${t.view}: ${esc(name)}">${t.view} &rarr;</a>` : ''}</p>
        </article>`;
  }).join('\n');
}

for (const lang of Object.keys(T)) {
  const file = path.join(ROOT, lang === 'nl' ? '' : lang, 'extensions', 'index.html');
  if (!fs.existsSync(file)) continue;
  const old = fs.readFileSync(file, 'utf8');
  const eol = old.includes('\r\n') ? '\r\n' : '\n';
  const fill = (html, name, body) => html.replace(new RegExp(`(<!-- ${name}:start -->)[\\s\\S]*?(<!-- ${name}:end -->)`), (_, a, b) => `${a}\n${body}\n        ${b}`.replace(/\n/g, eol));
  const html = fill(fill(old, 'ext-filters', filters(T[lang])), 'ext-cards', cards(T[lang], lang));
  if (html !== old) fs.writeFileSync(file, html);
}
console.log(`Extensies: ${extensions.length} kaarten voor ${hosts.length} tools`);
