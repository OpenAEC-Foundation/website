/**
 * academy-tabs.js
 *
 * De tabs van de OpenAEC Academy: Leren (/academy/leren/), Wiki (/wiki/),
 * Bibliotheek (/academy/bibliotheek/) en Details (/academy/details/). Eén plek voor de HTML, zodat de tabs op
 * elke pagina gelijk zijn. Gebruikt door:
 *
 *   scripts/build-wiki-index.js    wiki-artikelen, auteurspagina's, wiki-startpagina
 *   scripts/build-boeken.js        boekpagina's
 *   scripts/build-academy-tabs.js  de Academy-pagina's en de bibliotheekpagina
 *
 * Op wiki- en boekpagina's staat in dezelfde balk ook het zoekveld (barHtml).
 * Kruimelpad, auteur en label staan daar niet in: die horen bij de kop van het
 * artikel (topHtml), zodat er boven een artikel één balk staat.
 *
 * De opmaak staat in shared/academy-tabs.css. Verhoog VERSION als dat bestand
 * verandert en draai de drie scripts opnieuw.
 */

'use strict';

const VERSION = '20261225';
const CSS_LINK = `<link rel="stylesheet" href="/shared/academy-tabs.css?v=${VERSION}">`;
const CSS_RE = /<link rel="stylesheet" href="\/shared\/academy-tabs\.css[^"]*">/;
const BLOCK_RE = /<!-- academy-tabs:start -->[\s\S]*?<!-- academy-tabs:end -->/;

const TABS = [
  { id: 'leren', path: '/academy/leren/', nl: 'Leren', en: 'Learn', de: 'Lernen' },
  { id: 'wiki', path: '/wiki/', nl: 'Wiki', en: 'Wiki', de: 'Wiki' },
  { id: 'bibliotheek', path: '/academy/bibliotheek/', nl: 'Bibliotheek', en: 'Library', de: 'Bibliothek' },
  { id: 'details', path: '/academy/details/', nl: 'Details', en: 'Details', de: 'Details' },
  { id: 'ai-skills', path: '/academy/ai-skills/', nl: 'AI-skills', en: 'AI skills', de: 'KI-Skills' },
];
const LABEL = { nl: 'Delen van de OpenAEC Academy', en: 'Parts of the OpenAEC Academy', de: 'Bereiche der OpenAEC Academy' };

// Van de Academy is alleen de bibliotheek in het Duits; de andere tabs wijzen op een Duitse pagina naar het Engels.
const langOf = lang => (lang === 'en' || lang === 'de' ? lang : 'nl');
const prefixOf = (l, id) => (l === 'nl' ? '' : l === 'de' && id === 'bibliotheek' ? '/de' : '/en');

/** De tabs als één regel HTML. active = 'overzicht' (de voorpagina), 'leren', 'wiki', 'bibliotheek' of 'details'. */
function tabsHtml(lang, active) {
  const l = langOf(lang);
  const items = TABS.map(t => `<li><a href="${prefixOf(l, t.id)}${t.path}"${t.id === active ? ' aria-current="page"' : ''}>${t[l]}</a></li>`).join('');
  return `<nav class="acad-tabs" aria-label="${LABEL[l]}"><div class="acad-tabs-inner"><a class="acad-tabs-brand" href="${prefixOf(l)}/academy/"${active === 'overzicht' ? ' aria-current="page"' : ''}>OpenAEC Academy</a><ul>${items}</ul></div></nav>`;
}

const SEARCH = {
  nl: { label: 'Zoek in de wiki', home: '/wiki/', index: '/data/wiki-index.json', crumbs: 'Kruimelpad' },
  en: { label: 'Search the wiki', home: '/en/wiki/', index: '/data/wiki-index.en.json', crumbs: 'Breadcrumb' },
  de: { label: 'Im Wiki suchen (englisch)', home: '/en/wiki/', index: '/data/wiki-index.en.json', crumbs: 'Navigationspfad' },
};

/** Eén balk met de tabs links en het zoekveld van de wiki rechts (shared/wiki.js). */
function barHtml(lang, active, indent = '  ') {
  const l = langOf(lang);
  const s = SEARCH[l];
  const tabs = tabsHtml(l, active).match(/<a class="acad-tabs-brand"[\s\S]*?<\/ul>/)[0];
  return `${indent}<div class="acad-tabs wiki-bar" data-wiki-lang="${l}" data-wiki-index="${s.index}"><div class="acad-tabs-inner">
${indent}  <nav class="acad-tabs-nav" aria-label="${LABEL[l]}">${tabs}</nav>
${indent}  <form class="wiki-search" role="search" action="${s.home}" method="get">
${indent}    <label class="wiki-sr" for="wiki-q">${s.label}</label>
${indent}    <input id="wiki-q" class="wiki-q" name="q" type="search" placeholder="${s.label}" autocomplete="off" spellcheck="false">
${indent}  </form>
${indent}</div></div>`;
}

/** Bovenste regel van de artikelkop: kruimelpad links, auteur en label rechts. items en by zijn HTML. */
function topHtml(lang, items, { by = '', badge = '', indent = '  ' } = {}) {
  const l = langOf(lang);
  const meta = [by && `<span class="wiki-by">${by}</span>`, badge].filter(Boolean).join('');
  return `${indent}<div class="wiki-top"><div class="wiki-top-inner">
${indent}  <nav class="wiki-crumbs" aria-label="${SEARCH[l].crumbs}"><ol>${items}</ol></nav>${meta ? `
${indent}  <div class="wiki-top-meta">${meta}</div>` : ''}
${indent}</div></div>`;
}

/** De tabs tussen markers, voor pagina's die geen wiki-balk van een script krijgen. */
function tabsBlock(lang, active) {
  return `<!-- academy-tabs:start -->${tabsHtml(lang, active)}<!-- academy-tabs:end -->`;
}

/** Zet de link naar academy-tabs.css in de kop (of werkt de versie bij). */
function ensureCss(html) {
  if (CSS_RE.test(html)) return html.replace(CSS_RE, CSS_LINK);
  return html.replace(/\n<\/head>/, `\n  ${CSS_LINK}\n</head>`);
}

/** Zet of vervangt het tabsblok direct na <main id="main"> en zorgt voor de css. */
function applyTabs(html, lang, active) {
  const block = tabsBlock(lang, active);
  if (BLOCK_RE.test(html)) html = html.replace(BLOCK_RE, () => block);
  else {
    if (!/<main\b[^>]*\bid="main"[^>]*>/.test(html)) throw new Error('geen <main id="main"> gevonden');
    html = html.replace(/(<main\b[^>]*\bid="main"[^>]*>)/, (m) => `${m}\n  ${block}`);
  }
  return ensureCss(html);
}

module.exports = { VERSION, CSS_LINK, TABS, tabsHtml, tabsBlock, barHtml, topHtml, ensureCss, applyTabs };
