#!/usr/bin/env node
/**
 * Zet de extensies uit data/extensions.json als kaarten op /extensions/ en in het
 * tabblad Extensies op de homepage, in het Nederlands en de vijf taalversies. De beschrijvingen zijn er in het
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
  nl: { for: 'Voor', by: 'Door', soon: 'Binnenkort', builtin: 'Zit erin', view: 'Bekijk', all: 'Alle tools', experimental: 'Experimenteel', install: 'Installeer in de tool', enable: 'Zet aan in de tool' },
  en: { for: 'For', by: 'By', soon: 'Coming soon', builtin: 'Built in', view: 'View', all: 'All tools', experimental: 'Experimental', install: 'Install in the tool', enable: 'Turn on in the tool' },
  fr: { for: 'Pour', by: 'Par', soon: 'Bientôt', builtin: 'Intégrée', view: 'Voir', all: 'Tous les outils', experimental: 'Expérimental', install: 'À installer dans l’outil', enable: 'À activer dans l’outil' },
  tr: { for: 'Araç:', by: 'Geliştiren:', soon: 'Yakında', builtin: 'Yerleşik', view: 'Görüntüle', all: 'Tüm araçlar', experimental: 'Deneysel', install: 'Araç içinden kurun', enable: 'Araç içinden açın' },
  es: { for: 'Para', by: 'Por', soon: 'Próximamente', builtin: 'Incluida', view: 'Ver', all: 'Todas las herramientas', experimental: 'Experimental', install: 'Instalar en la herramienta', enable: 'Activar en la herramienta' },
  de: { for: 'Für', by: 'Von', soon: 'Demnächst', builtin: 'Enthalten', view: 'Ansehen', all: 'Alle Tools', experimental: 'Experimentell', install: 'Im Tool installieren', enable: 'Im Tool einschalten' },
};
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
const icon = (f) => `/shared/assets/app-icons/${f}`;

for (const e of extensions) if (!hosts.some((h) => h.id === e.host)) throw new Error(`onbekende tool "${e.host}" bij ${e.name}`);

function filters(t) {
  const btn = (id, label, img, n) => `        <button type="button" class="ext-filter" data-host="${id}" aria-pressed="${id === 'all'}">${img ? `<img src="${icon(img)}" alt="" width="22" height="22">` : ''}${label} <span>${n}</span></button>`;
  return [btn('all', t.all, '', extensions.length), ...hosts.map((h) => btn(h.id, h.name, h.icon, extensions.filter((e) => e.host === h.id).length))].join('\n');
}

/** Hoe je de extensie krijgt: installeren of aanzetten doe je in de tool zelf. */
function how(t, lang, host, e) {
  if (e.soon) return '';
  const where = host.install || host.enable;
  if (!where) return '';
  const dutch = lang === 'nl';
  return `\n          <p class="ext-how">${host.install ? t.install : t.enable}: <strong${dutch || lang === 'en' ? '' : ' lang="en"'}>${dutch ? where.nl : where.en}</strong></p>`;
}

function cards(t, lang, list) {
  return list.map((e) => {
    const host = hosts.find((h) => h.id === e.host);
    const name = lang === 'nl' && e.nameNl ? e.nameNl : e.name;
    const text = lang === 'nl' ? e.nl : (e[lang] || e.en);
    const own = lang === 'nl' || lang === 'en' || !!e[lang];
    const page = e.url && e.url.startsWith('/') && lang !== 'nl' ? `/${lang}${e.url}` : e.url;
    const ext = e.url && !e.url.startsWith('/') ? ' target="_blank" rel="noopener"' : '';
    const badge = e.soon ? `<em class="ext-badge is-soon">${t.soon}</em>` : e.experimental ? `<em class="ext-badge">${t.experimental}</em>` : e.builtin ? `<em class="ext-badge">${t.builtin}</em>` : '';
    return `        <article class="ext-card" data-host="${e.host}">
          <p class="ext-host"><img src="${icon(host.icon)}" alt="" width="20" height="20" loading="lazy">${t.for} ${host.name}${badge}</p>
          <h3>${esc(name)}</h3>
          <p class="ext-text"${own ? '' : ' lang="en"'}>${esc(text)}</p>${how(t, lang, host, e)}
          <p class="ext-foot"><span>${t.by} ${esc(e.by)}</span>${page ? `<a href="${page}"${ext} aria-label="${t.view}: ${esc(name)}">${t.view} &rarr;</a>` : ''}</p>
        </article>`;
  }).join('\n');
}

// Op de homepage staan de extensies met een eigen tegel ("tile") al in het raster;
// de rest komt daaronder, in het tabblad Extensies.
const home = extensions.filter((e) => !e.tile);
for (const lang of Object.keys(T)) {
  for (const [page, list] of [['extensions/index.html', extensions], ['index.html', home]]) {
    const file = path.join(ROOT, lang === 'nl' ? '' : lang, page);
    if (!fs.existsSync(file)) continue;
    const old = fs.readFileSync(file, 'utf8');
    const eol = old.includes('\r\n') ? '\r\n' : '\n';
    const fill = (html, name, body) => {
      if (!html.includes(`<!-- ${name}:start -->`)) throw new Error(`${file}: markering ${name} ontbreekt`);
      return html.replace(new RegExp(`(<!-- ${name}:start -->)[\\s\\S]*?(<!-- ${name}:end -->)`), (_, a, b) => `${a}\n${body}\n        ${b}`.replace(/\n/g, eol));
    };
    const html = fill(fill(old, 'ext-filters', filters(T[lang])), 'ext-cards', cards(T[lang], lang, list));
    if (html !== old) fs.writeFileSync(file, html);
  }
}
console.log(`Extensies: ${extensions.length} kaarten voor ${hosts.length} tools`);
