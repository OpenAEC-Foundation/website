#!/usr/bin/env node
/**
 * build-wiki-index.js
 *
 * Maakt van /wiki/ en /kennisbank/ één wiki. Het script leest alle artikelen
 * (wiki/**, kennisbank/** en de Engelse kopieën onder en/) en schrijft:
 *
 *   data/wiki-index.json      zoekindex en overzicht, Nederlands
 *   data/wiki-index.en.json   hetzelfde, Engels
 *
 * Per artikel: slug, url, title, summary, category, group, headings, updated,
 * words (plus source en een hash van de inhoud). Daarna zet het de wiki-chrome
 * in elke artikelpagina, tussen markers, zodat opnieuw draaien veilig is:
 *
 *   <!-- wiki-chrome:start --> … <!-- wiki-chrome:end -->   balk onder de nav
 *       (kruimelpad en zoekveld), direct na <main id="main">
 *   <!-- wiki-foot:start --> … <!-- wiki-foot:end -->       onder het artikel:
 *       categorieën, laatst bijgewerkt, bewerken op GitHub, bron, zie ook
 *
 * plus <link rel="stylesheet" href="/shared/wiki.css?v=…"> in de kop. De
 * artikeltekst zelf blijft onaangeroerd. Op de startpagina's wiki/index.html en
 * en/wiki/index.html vult het de blokken wiki-stats, wiki-home, wiki-recent en
 * wiki-az.
 *
 * "Laatst bijgewerkt": de datum van de laatste commit van het bestand. Een
 * hash over de artikeltekst (zonder chrome, nav en schema) voorkomt dat een
 * nieuwe chrome-run alle datums naar vandaag zet: is de tekst gelijk aan de
 * vorige run, dan blijft de vorige datum staan. Niet in git: de mtime.
 *
 * Draai dit na build-kennisbank.js, build-wiki-tekeningstandaard.js en na het
 * toevoegen of wijzigen van een wikiartikel:
 *
 *   node scripts/build-wiki-index.js
 *
 * Geen externe afhankelijkheden.
 */

'use strict';

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { execFileSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..');
const VERSION = '20261221';
const REPO_BLOB = 'https://github.com/OpenAEC-Foundation/website/blob/main/';
const FEEDBACK = 'https://open-feedback-studio.open-aec.com/';
const CSS_LINK = `<link rel="stylesheet" href="/shared/wiki.css?v=${VERSION}">`;
const SUMMARY_MAX = 170;
const HEADINGS_MAX = 10;
const HEADING_LEN = 70;

// Onderwerpen (portalen) op de startpagina, op volgorde.
const PORTALS = [
  { id: 'constructief', nl: 'Constructief rekenen', en: 'Structural design',
    dnl: 'Belastingen, stabiliteit, vervorming en de keuzes in een rekenrapport.',
    den: 'Loads, stability, deflection and the choices in a structural calculation report.' },
  { id: 'tekenen', nl: 'Tekenen en tekenstandaard', en: 'Drawing and drawing standards',
    dnl: 'Wat er op een bouwtekening hoort, per fase en per discipline.',
    den: 'What belongs on a construction drawing, by stage and by discipline.' },
  { id: 'architectuur', nl: 'Bouwstijlen en architectuur', en: 'Architectural styles and architecture',
    dnl: 'Van romaans tot hedendaags, Nederlandse stijlen en architectuurtheorie.',
    den: 'From Romanesque to contemporary, Dutch styles and architectural theory.' },
  { id: 'bouwfysica', nl: 'Bouwfysica', en: 'Building physics',
    dnl: 'Warmte, vocht, daglicht en ventilatie.',
    den: 'Heat, moisture, daylight and ventilation.' },
  { id: 'regelgeving', nl: 'Regelgeving en normen', en: 'Regulations and standards',
    dnl: 'Vergunningen, bouwregels, NEN-normen en codering.',
    den: 'Permits, building regulations, NEN standards and coding.' },
  { id: 'geotechniek', nl: 'Geotechniek', en: 'Geotechnics',
    dnl: 'Grondonderzoek, sonderingen en funderen.',
    den: 'Site investigation, cone penetration tests and foundations.' },
  { id: 'bouwpraktijk', nl: 'Bouwpraktijk', en: 'Construction practice',
    dnl: 'Werken in een bureau: kwaliteit, verantwoordelijkheid, archief.',
    den: 'Working in a practice: quality, responsibility, archives.' },
  { id: 'software', nl: 'Software', en: 'Software',
    dnl: 'Modelleerafspraken, GIS en rekenmodellen.',
    den: 'Modelling conventions, GIS and calculation models.' },
  { id: 'opleiding', nl: 'Opleiding', en: 'Education',
    dnl: 'Lesstof, kennisniveaus en leren in de bouw.',
    den: 'Course material, knowledge levels and learning in construction.' },
  { id: 'overzicht', nl: 'Overzichtspagina\'s', en: 'Overview pages',
    dnl: 'Ingangen naar grotere onderwerpen.',
    den: 'Entry points to larger subjects.' },
  { id: 'overig', nl: 'Overig', en: 'Other', dnl: '', den: '' },
];
const PORTAL = Object.fromEntries(PORTALS.map(p => [p.id, p]));

// Wikipagina's: onderwerp en groep (de groepen van de oude startpagina).
const WIKI_GROUPS = {
  'gevolgklasse-en-betrouwbaarheid': 'uitgangspunten',
  'ontwerplevensduur': 'uitgangspunten',
  'brandwerendheid': 'uitgangspunten',
  'materialen-in-de-constructie': 'uitgangspunten',
  'conservering-staal': 'uitgangspunten',
  'blijvende-belastingen': 'belastingen',
  'veranderlijke-belastingen': 'belastingen',
  'sneeuwbelasting': 'belastingen',
  'windbelasting': 'belastingen',
  'regenwateraccumulatie': 'belastingen',
  'verticale-belastingafdracht': 'constructie',
  'stabiliteit': 'constructie',
  'vervormingseisen': 'constructie',
  'trillingen': 'constructie',
  'montage-en-bouwfase': 'constructie',
  'historische-normen': 'bestaand',
  'bestaande-bouw': 'bestaand',
  'dnr-2025': 'contract',
  'drijfvermogen-en-diepgang': 'contract',
  'tekeningstandaard': 'tekeningstandaard',
};
const GROUP_NAMES = {
  uitgangspunten: { portal: 'constructief', nl: 'Uitgangspunten', en: 'Basis of design' },
  belastingen: { portal: 'constructief', nl: 'Belastingen', en: 'Loads' },
  constructie: { portal: 'constructief', nl: 'Constructie en bruikbaarheid', en: 'Structure and serviceability' },
  bestaand: { portal: 'constructief', nl: 'Bestaande bouw', en: 'Existing buildings' },
  contract: { portal: 'constructief', nl: 'Contract en bijzondere bouwwerken', en: 'Contracts and special structures' },
  tekeningstandaard: { portal: 'tekenen', nl: 'Tekeningstandaard', en: 'Drawing standard' },
  wiki: { portal: 'overig', nl: 'Wiki', en: 'Wiki' },
};
// Kennisbank: groep (pill-label van de Nederlandse pagina) → onderwerp.
const KB_PORTAL = {
  'Overzichtspagina\'s': 'overzicht',
  'Bouwstijlen': 'architectuur',
  'Nederlandse architectuur': 'architectuur',
  'Architectuurtheorie': 'architectuur',
  'Bouwfysica': 'bouwfysica',
  'Regelgeving': 'regelgeving',
  'Normen en codering': 'regelgeving',
  'Tekenwerk': 'tekenen',
  'Constructief ontwerp': 'constructief',
  'Berekening van Constructies (gescande boekpagina\'s)': 'constructief',
  'Geotechniek': 'geotechniek',
  'Bouwpraktijk': 'bouwpraktijk',
  'Software': 'software',
  'Opleiding': 'opleiding',
};

// Uitgelichte artikelen: elke dag het volgende uit deze lijst.
const FEATURED = [
  'wiki/stabiliteit',
  'kennisbank/1600-1750-barok',
  'wiki/windbelasting',
  'kennisbank/dauwpunt-berekeningen',
  'wiki/tekeningstandaard',
  'kennisbank/sonderingen-en-grondonderzoek',
  'wiki/historische-normen',
  'kennisbank/nen-2580',
  'wiki/trillingen',
  'kennisbank/1895-1915-art-nouveau',
  'wiki/bestaande-bouw',
  'kennisbank/architectuurtheorie-van-vitruvius',
  'wiki/brandwerendheid',
  'kennisbank/bouwfouten',
];

const L = {
  nl: {
    home: '/wiki/', index: '/data/wiki-index.json', wiki: 'Wiki', kb: 'Kennisbank',
    crumbs: 'Kruimelpad', search: 'Zoek in de wiki', searchPh: 'Zoek in de wiki',
    about: 'Over dit artikel', cats: 'Categorieën', updated: 'Laatst bijgewerkt',
    edit: 'Bewerk deze pagina op GitHub', feedback: 'Feedback geven', source: 'Bron', seeAlso: 'Zie ook',
    sourceText: (url) => `overgenomen van <a href="${url}" target="_blank" rel="noopener">bouw.wiki</a>`,
    articles: (n) => `${n} ${n === 1 ? 'artikel' : 'artikelen'}`,
    featured: 'Uitgelicht artikel', inArticle: 'In dit artikel', readOn: 'Lees het artikel',
    minutes: (w) => `± ${Math.max(1, Math.round(w / 200))} min lezen`,
    recent: 'Recent bijgewerkt', az: 'Alle artikelen van A tot Z', azShort: 'A–Z',
    months: ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december'],
    monthsShort: ['jan.', 'feb.', 'mrt.', 'apr.', 'mei', 'jun.', 'jul.', 'aug.', 'sep.', 'okt.', 'nov.', 'dec.'],
    stats: (all, wiki, kb, portals) => `<strong>${all}</strong> artikelen · ${wiki} wikipagina's · ${kb} van bouw.wiki · ${portals} onderwerpen`,
    nlOnly: '',
    letterNav: 'Spring naar letter',
  },
  en: {
    home: '/en/wiki/', index: '/data/wiki-index.en.json', wiki: 'Wiki', kb: 'Knowledge base',
    crumbs: 'Breadcrumb', search: 'Search the wiki', searchPh: 'Search the wiki',
    about: 'About this article', cats: 'Categories', updated: 'Last updated',
    edit: 'Edit this page on GitHub', feedback: 'Give feedback', source: 'Source', seeAlso: 'See also',
    sourceText: (url) => `taken over from <a href="${url}" target="_blank" rel="noopener">bouw.wiki</a> and translated`,
    articles: (n) => `${n} ${n === 1 ? 'article' : 'articles'}`,
    featured: 'Featured article', inArticle: 'In this article', readOn: 'Read the article',
    minutes: (w) => `about ${Math.max(1, Math.round(w / 200))} min read`,
    recent: 'Recently updated', az: 'All articles from A to Z', azShort: 'A–Z',
    months: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
    monthsShort: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
    stats: (all, wiki, kb, portals) => `<strong>${all}</strong> articles · ${wiki} wiki pages · ${kb} from bouw.wiki · ${portals} subjects`,
    nlOnly: ' <span class="wiki-lang" lang="en">(Dutch)</span>',
    letterNav: 'Jump to letter',
  },
};

// ---------------------------------------------------------------------------
// Hulpfuncties

const esc = (s) => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

function decode(s) {
  return s.replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, '\'')
    .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n))
    .replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16)))
    .replace(/&[a-z]+;/gi, ' ');
}
function text(html) {
  return decode(html.replace(/<(script|style|svg)[\s\S]*?<\/\1>/gi, ' ')
    .replace(/<\/?(span|a|em|strong|b|i|small|sub|sup|abbr|code|mark|time|u)\b[^>]*>/gi, '')
    .replace(/<[^>]+>/g, ' ')).replace(/\s+/g, ' ').trim();
}
function trim(s, n) {
  if (s.length <= n) return s;
  const cut = s.slice(0, n - 1);
  return cut.slice(0, Math.max(cut.lastIndexOf(' '), n - 20)).replace(/[\s,;:.–—-]+$/, '') + '…';
}
function block(name, html) {
  return new RegExp(`<!-- ${name}:start -->[\\s\\S]*?<!-- ${name}:end -->`);
}
function stripChrome(html) {
  return html.replace(block('wiki-chrome'), '').replace(block('wiki-foot'), '');
}
function sortKey(s) { return s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); }
const collator = new Intl.Collator('nl', { numeric: true, sensitivity: 'base' });

function walk(dir, out = []) {
  if (!fs.existsSync(dir)) return out;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, out);
    else if (e.name === 'index.html') out.push(p);
  }
  return out;
}
const rel = (f) => path.relative(ROOT, f).split(path.sep).join('/');

// Laatste commitdatum per bestand, in één git-aanroep.
function gitDates() {
  const dates = new Map();
  let out = '';
  try {
    out = execFileSync('git', ['log', '--format=%x01%cs', '--name-only', '--', 'wiki', 'kennisbank', 'en/wiki', 'en/kennisbank'],
      { cwd: ROOT, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  } catch (e) { return dates; }
  let current = null;
  for (const line of out.split('\n')) {
    const l = line.trim();
    if (!l) continue;
    if (l.startsWith('\x01')) { current = l.slice(1); continue; }
    if (current && !dates.has(l)) dates.set(l, current);
  }
  return dates;
}
function dirtyFiles() {
  try {
    const out = execFileSync('git', ['status', '--porcelain', '--untracked-files=all', '--', 'wiki', 'kennisbank', 'en/wiki', 'en/kennisbank'],
      { cwd: ROOT, encoding: 'utf8' });
    return new Set(out.split('\n').filter(Boolean).map(l => l.slice(3).trim().replace(/^"|"$/g, '')));
  } catch (e) { return new Set(); }
}
function isoDay(d) { return d.toISOString().slice(0, 10); }

function readJson(file) {
  try { return JSON.parse(fs.readFileSync(file, 'utf8')); } catch (e) { return null; }
}

// ---------------------------------------------------------------------------
// Artikelen lezen

const GIT_DATES = gitDates();
const DIRTY = dirtyFiles();

function readArticle(file, lang) {
  const raw = fs.readFileSync(file, 'utf8');
  const html = raw.replace(/\r\n/g, '\n');
  const r = rel(file);
  const source = /(^|\/)kennisbank\//.test(r) ? 'kennisbank' : 'wiki';
  const slug = r.replace(/^en\//, '').replace(/\/index\.html$/, '').replace(/^(wiki|kennisbank)\//, '');
  const url = '/' + r.replace(/index\.html$/, '');
  const main = (stripChrome(html).match(/<main[^>]*>([\s\S]*?)<\/main>/) || [, ''])[1];
  const h1 = (main.match(/<h1[^>]*>([\s\S]*?)<\/h1>/) || [, ''])[1];
  const title = text(h1);
  // De vaste aanloop "Uitleg voor startende constructeurs:" zegt in een lijst niets; weg ermee.
  const desc = decode((html.match(/<meta name="description" content="([^"]*)"/) || [, ''])[1]).trim()
    .replace(/^(?:heldere |a clear |an )?(?:uitleg|explanation) (?:voor|for) (?:startende|beginning|starting) (?:constructeurs|structural engineers):\s*/i, '')
    .replace(/^\p{Ll}/u, (c) => c.toUpperCase());
  const pill = text((main.match(/<p class="pill-label">([\s\S]*?)<\/p>/) || [, ''])[1]);
  const body = main.replace(/<aside class="kb-source"[\s\S]*?<\/aside>/g, '');
  const headings = [...body.matchAll(/<h2[^>]*>([\s\S]*?)<\/h2>/g)]
    .map(m => trim(text(m[1]), HEADING_LEN)).filter(Boolean);
  const words = text(main).split(' ').filter(w => /[\p{L}\p{N}]/u.test(w)).length;
  const hash = crypto.createHash('sha1').update(main.replace(/\s+/g, ' ')).digest('hex').slice(0, 12);
  const basedOn = (html.match(/"isBasedOn":\s*"([^"]+)"/) || [])[1] || null;
  const links = new Set([...main.matchAll(/href="(\/[^"#?]*)/g)].map(m => m[1]));
  return { file, rel: r, lang, source, slug, url, title, desc, pill, headings, words, hash, basedOn, links, crlf: raw.includes('\r\n') };
}

function categorize(a, nlPill) {
  if (a.source === 'wiki') {
    const g = WIKI_GROUPS[a.slug] || 'wiki';
    return { portal: GROUP_NAMES[g].portal, groupNl: GROUP_NAMES[g].nl, groupEn: GROUP_NAMES[g].en };
  }
  const groupNl = (nlPill || '').replace(/^Kennisbank\s*·\s*/, '').trim();
  const portal = KB_PORTAL[groupNl] || 'overig';
  return { portal, groupNl: groupNl || 'Overig' };
}

const nlFiles = [...walk(path.join(ROOT, 'wiki')), ...walk(path.join(ROOT, 'kennisbank'))]
  .filter(f => !/^(wiki|kennisbank)\/index\.html$/.test(rel(f)));
const enFiles = [...walk(path.join(ROOT, 'en', 'wiki')), ...walk(path.join(ROOT, 'en', 'kennisbank'))]
  .filter(f => !/^en\/(wiki|kennisbank)\/index\.html$/.test(rel(f)));

const nl = nlFiles.map(f => readArticle(f, 'nl'));
const en = enFiles.map(f => readArticle(f, 'en'));
const nlByKey = new Map(nl.map(a => [`${a.source}/${a.slug}`, a]));

for (const a of nl) Object.assign(a, categorize(a, a.pill));
for (const a of en) {
  const twin = nlByKey.get(`${a.source}/${a.slug}`);
  Object.assign(a, categorize(a, twin ? twin.pill : ''));
  if (a.source === 'kennisbank') a.groupEn = a.pill.replace(/^Knowledge base\s*·\s*/, '').trim() || a.groupNl;
  a.twin = twin || null;
}
for (const a of nl) a.twin = en.find(e => e.source === a.source && e.slug === a.slug) || null;

// Engelse index: Nederlandse artikelen zonder vertaling doen mee, gemarkeerd als Nederlands.
const enIndexArticles = [...en, ...nl.filter(a => !a.twin && a.source === 'wiki').map(a => ({ ...a, nlOnly: true }))];

function updatedDate(a, prev) {
  const p = prev && prev.get(a.url);
  if (p && p.hash === a.hash && p.updated) return p.updated;
  const git = GIT_DATES.get(a.rel);
  if (p && DIRTY.has(a.rel)) return isoDay(new Date());
  if (git) return git;
  return isoDay(fs.statSync(a.file).mtime);
}

function buildIndex(list, lang, outFile) {
  const prevJson = readJson(outFile);
  const prev = prevJson ? new Map(prevJson.articles.map(x => [x.url, x])) : null;
  for (const a of list) {
    a.updated = updatedDate(a, prev);
    a.category = lang === 'en' ? PORTAL[a.portal].en : PORTAL[a.portal].nl;
    a.group = lang === 'en' && !a.nlOnly ? (a.groupEn || a.groupNl) : a.groupNl;
    if (lang === 'en' && a.nlOnly) a.group = a.groupEn || a.groupNl;
  }
  list.sort((x, y) => collator.compare(x.title, y.title));
  const articles = list.map(a => {
    const o = {
      slug: a.slug, url: a.url, title: a.title, summary: trim(a.desc, SUMMARY_MAX),
      category: a.category, categoryId: a.portal, group: a.group,
      headings: a.headings.slice(0, HEADINGS_MAX), updated: a.updated, words: a.words,
      source: a.source, hash: a.hash,
    };
    if (a.nlOnly) o.lang = 'nl';
    return o;
  });
  const data = {
    generated: 'scripts/build-wiki-index.js',
    lang,
    count: articles.length,
    categories: PORTALS.map(p => ({ id: p.id, name: lang === 'en' ? p.en : p.nl, count: list.filter(a => a.portal === p.id).length })).filter(c => c.count),
    featured: FEATURED.map(k => { const a = list.find(x => `${x.source}/${x.slug}` === k && !x.nlOnly); return a ? a.url : null; }).filter(Boolean),
    articles,
  };
  // Eén artikel per regel: klein en toch leesbaar in een diff.
  const json = '{\n' + Object.entries(data).map(([k, v]) => k === 'articles'
    ? `  "articles": [\n${v.map(x => '    ' + JSON.stringify(x)).join(',\n')}\n  ]`
    : `  ${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(',\n') + '\n}\n';
  writeIfChanged(outFile, json);
  return data;
}

let written = 0;
function writeIfChanged(file, content, crlf) {
  if (crlf) content = content.replace(/\r?\n/g, '\r\n');
  if (fs.existsSync(file) && fs.readFileSync(file, 'utf8') === content) return false;
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, content);
  written++;
  return true;
}

const nlData = buildIndex(nl, 'nl', path.join(ROOT, 'data', 'wiki-index.json'));
const enData = buildIndex(enIndexArticles, 'en', path.join(ROOT, 'data', 'wiki-index.en.json'));

// ---------------------------------------------------------------------------
// Chrome in de artikelen

function fmtDate(iso, lang) {
  const [y, m, d] = iso.split('-').map(Number);
  return lang === 'en' ? `${d} ${L.en.months[m - 1]} ${y}` : `${d} ${L.nl.months[m - 1]} ${y}`;
}
function fmtShort(iso, lang) {
  const [, m, d] = iso.split('-').map(Number);
  return lang === 'en' ? `${d} ${L.en.monthsShort[m - 1]}` : `${d} ${L.nl.monthsShort[m - 1]}`;
}
function subId(name) { return 'sub-' + sortKey(name).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }

function barHtml(lang, crumbs, indent = '  ') {
  const t = L[lang];
  const items = crumbs.map((c, i) => i === crumbs.length - 1
    ? `<li aria-current="page">${esc(c.name)}</li>`
    : `<li><a href="${c.url}">${esc(c.name)}</a></li>`).join('');
  return `<!-- wiki-chrome:start -->
${indent}<div class="wiki-bar" data-wiki-lang="${lang}" data-wiki-index="${t.index}">
${indent}  <div class="wiki-bar-inner">
${indent}    <nav class="wiki-crumbs" aria-label="${t.crumbs}"><ol>${items}</ol></nav>
${indent}    <form class="wiki-search" role="search" action="${t.home}" method="get">
${indent}      <label class="wiki-sr" for="wiki-q">${t.search}</label>
${indent}      <input id="wiki-q" class="wiki-q" name="q" type="search" placeholder="${t.searchPh}" autocomplete="off" spellcheck="false">
${indent}    </form>
${indent}  </div>
${indent}</div>
${indent}<script src="/shared/wiki.js?v=${VERSION}" defer></script>
${indent}<!-- wiki-chrome:end -->`;
}

function relatedFor(a, list) {
  const pool = list.filter(x => x.url !== a.url && !a.links.has(x.url));
  const ring = (arr) => {
    arr = arr.slice().sort((x, y) => collator.compare(x.title, y.title));
    const i = arr.findIndex(x => collator.compare(x.title, a.title) > 0);
    return i <= 0 ? arr : arr.slice(i).concat(arr.slice(0, i));
  };
  const same = ring(pool.filter(x => x.portal === a.portal && x.group === a.group));
  const portal = ring(pool.filter(x => x.portal === a.portal && x.group !== a.group));
  return same.concat(portal).slice(0, 4);
}

function footHtml(a, lang, list) {
  const t = L[lang];
  const cats = [`<a href="${t.home}#cat-${a.portal}">${esc(a.category)}</a>`];
  if (a.group && a.group !== a.category) cats.push(`<a href="${t.home}#${subId(a.portal + '-' + a.group)}">${esc(a.group)}</a>`);
  const rows = [
    `<p class="wiki-foot-cats"><span>${t.cats}:</span> ${cats.join(' ')}</p>`,
    `<p>${t.updated} <time datetime="${a.updated}">${fmtDate(a.updated, lang)}</time></p>`,
  ];
  if (a.source === 'kennisbank' && a.basedOn) rows.push(`<p>${t.source}: ${t.sourceText(esc(a.basedOn))}</p>`);
  rows.push(`<p class="wiki-foot-actions"><a href="${REPO_BLOB}${a.rel}" target="_blank" rel="noopener">${t.edit}</a> <a href="${FEEDBACK}">${t.feedback}</a></p>`);
  const rel = relatedFor(a, list);
  const see = rel.length ? `
      <nav class="wiki-seealso" aria-label="${t.seeAlso}">
        <h2>${t.seeAlso}</h2>
        <ul>
${rel.map(x => `          <li><a href="${x.url}">${esc(x.title)}</a>${x.nlOnly ? t.nlOnly : ''}<span>${esc(trim(x.desc, 110))}</span></li>`).join('\n')}
        </ul>
      </nav>` : '';
  return `<!-- wiki-foot:start -->
  <section class="wiki-foot" aria-label="${t.about}">
    <div class="wiki-foot-inner">
      <div class="wiki-foot-meta">
        ${rows.join('\n        ')}
      </div>${see}
    </div>
  </section>
  <!-- wiki-foot:end -->`;
}

function ensureCss(html) {
  if (/<link rel="stylesheet" href="\/shared\/wiki\.css[^"]*">/.test(html)) {
    return html.replace(/<link rel="stylesheet" href="\/shared\/wiki\.css[^"]*">/, CSS_LINK);
  }
  return html.replace(/\n<\/head>/, `\n  ${CSS_LINK}\n</head>`);
}

function applyChrome(file, bar, foot, crlf) {
  let html = fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n');
  html = ensureCss(html);
  if (block('wiki-chrome').test(html)) html = html.replace(block('wiki-chrome'), () => bar);
  else html = html.replace(/(<main id="main">\n?)/, (m) => `${m}\n  ${bar}\n`);
  if (foot != null) {
    if (block('wiki-foot').test(html)) html = html.replace(block('wiki-foot'), () => foot);
    else html = html.replace(/\n([ \t]*)<\/main>/, (m, sp) => `\n  ${foot}\n\n${sp}</main>`);
  }
  if (!block('wiki-chrome').test(html)) throw new Error(`geen <main id="main"> in ${rel(file)}`);
  writeIfChanged(file, html, crlf);
}

function chromeFor(list, lang) {
  const t = L[lang];
  for (const a of list) {
    if (a.nlOnly) continue;
    const crumbs = [
      { name: t.wiki, url: t.home },
      { name: a.category, url: `${t.home}#cat-${a.portal}` },
      { name: a.title },
    ];
    applyChrome(a.file, barHtml(lang, crumbs), footHtml(a, lang, list), a.crlf);
  }
}
chromeFor(nl, 'nl');
chromeFor(enIndexArticles, 'en');

// Kennisbank-overzichten: alleen de balk.
for (const [file, lang] of [[path.join(ROOT, 'kennisbank', 'index.html'), 'nl'], [path.join(ROOT, 'en', 'kennisbank', 'index.html'), 'en']]) {
  if (!fs.existsSync(file)) continue;
  const t = L[lang];
  const crlf = fs.readFileSync(file, 'utf8').includes('\r\n');
  applyChrome(file, barHtml(lang, [{ name: t.wiki, url: t.home }, { name: t.kb }]), null, crlf);
}

// ---------------------------------------------------------------------------
// Startpagina's

function dayNumber(d = new Date()) { return Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000); }

function featuredHtml(a, lang) {
  const t = L[lang];
  const heads = a.headings.slice(0, 5);
  return `<article class="wiki-featured" id="wiki-featured" aria-labelledby="wiki-featured-title">
          <p class="wiki-kicker">${t.featured}</p>
          <h2 id="wiki-featured-title"><a href="${a.url}">${esc(a.title)}</a>${a.nlOnly ? t.nlOnly : ''}</h2>
          <p class="wiki-featured-meta"><a href="#cat-${a.portal}">${esc(a.category)}</a> · ${t.minutes(a.words)}</p>
          <p class="wiki-featured-sum">${esc(a.desc)}</p>${heads.length ? `
          <p class="wiki-featured-toc"><span>${t.inArticle}:</span> ${heads.map(h => `<span class="wiki-chip">${esc(h)}</span>`).join(' ')}</p>` : ''}
          <p><a class="wiki-more" href="${a.url}">${t.readOn} →</a></p>
        </article>`;
}

// Wikigroepen eerst, in de volgorde van GROUP_NAMES; dan de kennisbank in de volgorde van KB_PORTAL.
function groupOrder(a) {
  if (a.source === 'wiki') return Object.keys(GROUP_NAMES).indexOf(WIKI_GROUPS[a.slug] || 'wiki');
  const i = Object.keys(KB_PORTAL).indexOf(a.groupNl);
  return 100 + (i < 0 ? 99 : i);
}

function portalsHtml(list, lang) {
  const t = L[lang];
  const cards = PORTALS.map(p => {
    const items = list.filter(a => a.portal === p.id);
    if (!items.length) return '';
    const groups = [];
    for (const a of items) {
      let g = groups.find(x => x.name === a.group);
      if (!g) groups.push(g = { name: a.group, items: [], wiki: a.source === 'wiki' });
      g.items.push(a);
    }
    groups.sort((x, y) => groupOrder(x.items[0]) - groupOrder(y.items[0]));
    const gHtml = groups.map(g => {
      g.items.sort((x, y) => collator.compare(x.title, y.title));
      const head = groups.length > 1 || g.name !== (lang === 'en' ? p.en : p.nl)
        ? `<h3 id="${subId(p.id + '-' + g.name)}">${esc(g.name)} <small>${g.items.length}</small></h3>` : '';
      return `            <div class="wiki-portal-group">${head}<ul>${g.items.map(a => `<li><a href="${a.url}">${esc(a.title)}</a>${a.nlOnly ? t.nlOnly : ''}</li>`).join('')}</ul></div>`;
    }).join('\n');
    const desc = lang === 'en' ? p.den : p.dnl;
    return `          <section class="wiki-portal" id="cat-${p.id}" aria-labelledby="cat-${p.id}-h">
            <h2 id="cat-${p.id}-h">${esc(lang === 'en' ? p.en : p.nl)} <small>${t.articles(items.length)}</small></h2>${desc ? `
            <p class="wiki-portal-desc">${esc(desc)}</p>` : ''}
${gHtml}
          </section>`;
  }).filter(Boolean).join('\n');
  return cards;
}

function recentHtml(list, lang) {
  const t = L[lang];
  // Nieuwste eerst; bij dezelfde datum om en om een wikipagina en een bouw.wiki-artikel.
  const byDate = new Map();
  for (const a of list.filter(x => !x.nlOnly && /^[\p{L}\p{N}]/u.test(x.title)).sort((x, y) => collator.compare(x.title, y.title))) {
    if (!byDate.has(a.updated)) byDate.set(a.updated, { wiki: [], kb: [] });
    byDate.get(a.updated)[a.source === 'wiki' ? 'wiki' : 'kb'].push(a);
  }
  const items = [];
  for (const d of [...byDate.keys()].sort().reverse()) {
    const { wiki, kb } = byDate.get(d);
    for (let i = 0; i < Math.max(wiki.length, kb.length); i++) {
      if (wiki[i]) items.push(wiki[i]);
      if (kb[i]) items.push(kb[i]);
    }
  }
  items.length = Math.min(items.length, 8);
  return `<section class="wiki-side-box" aria-labelledby="wiki-recent-h">
          <h2 id="wiki-recent-h">${t.recent}</h2>
          <ol class="wiki-recent">
${items.map(a => `            <li><a href="${a.url}">${esc(a.title)}</a><span><time datetime="${a.updated}">${fmtShort(a.updated, lang)}</time> · ${esc(a.category)}</span></li>`).join('\n')}
          </ol>
        </section>`;
}

function azHtml(list, lang) {
  const t = L[lang];
  const letters = new Map();
  for (const a of list.slice().sort((x, y) => collator.compare(x.title, y.title))) {
    const c = sortKey(a.title).charAt(0);
    const key = /[a-z]/.test(c) ? c.toUpperCase() : '0–9';
    if (!letters.has(key)) letters.set(key, []);
    letters.get(key).push(a);
  }
  const keys = [...letters.keys()];
  const id = (k) => 'az-' + (k === '0–9' ? '0' : k.toLowerCase());
  return `<section class="wiki-az" id="a-z" aria-labelledby="a-z-h">
      <h2 id="a-z-h">${t.az} <small>${t.articles(list.length)}</small></h2>
      <nav class="wiki-az-letters" aria-label="${t.letterNav}">${keys.map(k => `<a href="#${id(k)}">${k}</a>`).join('')}</nav>
      <div class="wiki-az-cols">
${keys.map(k => `        <div class="wiki-az-group"><h3 id="${id(k)}">${k}</h3><ul>${letters.get(k).map(a => `<li><a href="${a.url}">${esc(a.title)}</a>${a.nlOnly ? t.nlOnly : ''}</li>`).join('')}</ul></div>`).join('\n')}
      </div>
    </section>`;
}

function buildHome(file, list, data, lang) {
  if (!fs.existsSync(file)) { console.warn(`  ! ${rel(file)} ontbreekt, startpagina overgeslagen`); return; }
  const t = L[lang];
  const raw = fs.readFileSync(file, 'utf8');
  let html = raw.replace(/\r\n/g, '\n');
  const feat = data.featured.map(u => list.find(a => a.url === u)).filter(Boolean);
  const today = feat.length ? feat[dayNumber() % feat.length] : list[0];
  const nWiki = list.filter(a => a.source === 'wiki').length;
  const nKb = list.filter(a => a.source === 'kennisbank').length;
  const parts = {
    'wiki-stats': t.stats(list.length, nWiki, nKb, data.categories.length),
    'wiki-home': `\n        ${featuredHtml(today, lang)}\n        <div class="wiki-portals">\n${portalsHtml(list, lang)}\n        </div>\n        `,
    'wiki-recent': `\n        ${recentHtml(list, lang)}\n        `,
    'wiki-az': `\n    ${azHtml(list, lang)}\n    `,
  };
  for (const [name, content] of Object.entries(parts)) {
    if (!block(name).test(html)) throw new Error(`blok ${name} ontbreekt in ${rel(file)}`);
    html = html.replace(block(name), () => `<!-- ${name}:start -->${content}<!-- ${name}:end -->`);
  }
  html = ensureCss(html).replace(/\/shared\/wiki\.js\?v=[^"]*/g, `/shared/wiki.js?v=${VERSION}`);
  writeIfChanged(file, html, raw.includes('\r\n'));
}
buildHome(path.join(ROOT, 'wiki', 'index.html'), nl, nlData, 'nl');
buildHome(path.join(ROOT, 'en', 'wiki', 'index.html'), enIndexArticles, enData, 'en');

// ---------------------------------------------------------------------------

const size = (f) => (fs.statSync(f).size / 1024).toFixed(1) + ' KB';
console.log('Wiki-index gebouwd');
console.log(`  NL: ${nlData.count} artikelen (${nl.filter(a => a.source === 'wiki').length} wiki, ${nl.filter(a => a.source === 'kennisbank').length} kennisbank) → data/wiki-index.json (${size(path.join(ROOT, 'data', 'wiki-index.json'))})`);
console.log(`  EN: ${enData.count} artikelen (${enIndexArticles.filter(a => a.nlOnly).length} alleen in het Nederlands) → data/wiki-index.en.json (${size(path.join(ROOT, 'data', 'wiki-index.en.json'))})`);
console.log('  Onderwerpen: ' + nlData.categories.map(c => `${c.name} (${c.count})`).join(', '));
const other = nl.filter(a => a.portal === 'overig');
if (other.length) console.log('  Zonder onderwerp (Overig): ' + other.map(a => a.rel).join(', '));
console.log(`  Bestanden geschreven of bijgewerkt: ${written}`);
