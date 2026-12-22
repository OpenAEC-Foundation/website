/**
 * academy-tabs.js
 *
 * De drie tabs van de OpenAEC Academy: Leren (/academy/), Wiki (/wiki/) en
 * Bibliotheek (/academy/bibliotheek/). Eén plek voor de HTML, zodat de tabs op
 * elke pagina gelijk zijn. Gebruikt door:
 *
 *   scripts/build-wiki-index.js    wiki-artikelen, auteurspagina's, wiki-startpagina
 *   scripts/build-boeken.js        boekpagina's
 *   scripts/build-academy-tabs.js  de Academy-pagina's en de bibliotheekpagina
 *
 * De opmaak staat in shared/academy-tabs.css. Verhoog VERSION als dat bestand
 * verandert en draai de drie scripts opnieuw.
 */

'use strict';

const VERSION = '20261222';
const CSS_LINK = `<link rel="stylesheet" href="/shared/academy-tabs.css?v=${VERSION}">`;
const CSS_RE = /<link rel="stylesheet" href="\/shared\/academy-tabs\.css[^"]*">/;
const BLOCK_RE = /<!-- academy-tabs:start -->[\s\S]*?<!-- academy-tabs:end -->/;

const TABS = [
  { id: 'leren', path: '/academy/', nl: 'Leren', en: 'Learn' },
  { id: 'wiki', path: '/wiki/', nl: 'Wiki', en: 'Wiki' },
  { id: 'bibliotheek', path: '/academy/bibliotheek/', nl: 'Bibliotheek', en: 'Library' },
];
const LABEL = { nl: 'Delen van de OpenAEC Academy', en: 'Parts of the OpenAEC Academy' };

/** De tabs als één regel HTML. active = 'leren', 'wiki' of 'bibliotheek'. */
function tabsHtml(lang, active) {
  const l = lang === 'en' ? 'en' : 'nl';
  const pre = l === 'en' ? '/en' : '';
  const items = TABS.map(t => `<li><a href="${pre}${t.path}"${t.id === active ? ' aria-current="page"' : ''}>${t[l]}</a></li>`).join('');
  return `<nav class="acad-tabs" aria-label="${LABEL[l]}"><div class="acad-tabs-inner"><a class="acad-tabs-brand" href="${pre}/academy/">OpenAEC Academy</a><ul>${items}</ul></div></nav>`;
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

module.exports = { VERSION, CSS_LINK, TABS, tabsHtml, tabsBlock, ensureCss, applyTabs };
