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
 * en/wiki/index.html vult het de blokken wiki-stats, wiki-home (onderwerptegels,
 * uitgelicht, A tot Z, wist je dat), wiki-recent, wiki-portals en wiki-az. De
 * miniaturen van de onderwerpen staan in shared/assets/wiki/thumbs/. Het label
 * "Nederlandse bouwkennis" (.nl-kennis) staat in de balk van elk artikel en op
 * de startpagina.
 *
 * Auteurs (scripts/wiki-authors.js): elk artikel krijgt zijn auteur in de index
 * ("author", of "bookAuthor" en "addedBy" bij gescande boekpagina's), als link
 * direct onder de balk (.wiki-by) en in de voet. Het script schrijft ook de auteurspagina's
 * wiki/auteurs/ en en/wiki/auteurs/ (overzicht en één pagina per auteur) en
 * vult op de startpagina het blok wiki-authors. Auteurspagina's zijn zelf geen
 * artikelen en staan niet in de index.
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
const { AUTHORS, AUTHOR, SCANS, AUTHORS_HOME, authorUrl, creditFor } = require('./wiki-authors');

const ROOT = path.resolve(__dirname, '..');
const VERSION = '20261221f';
const ORIGIN = 'https://open-aec.com';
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

// Uitgelicht op de startpagina: vier artikelen achter tabs. image = een foto uit
// het artikel; zonder image de lijntekening van het onderwerp (art).
const HOME_FEATURED = [
  { key: 'wiki/stabiliteit',
    nl: { tab: 'Constructie', sub: 'Hoe een gebouw de wind naar de fundering brengt.', cap: 'Belasting, ligger en momentenlijn' },
    en: { tab: 'Structure', sub: 'How a building carries the wind down to its foundation.', cap: 'Load, beam and bending moment line' } },
  { key: 'wiki/tekeningstandaard',
    nl: { tab: 'Tekenen', sub: 'Eén afspraak voor elke bouwtekening, ook als dataset.', cap: 'Tekenblad met titelblok en maatlijnen' },
    en: { tab: 'Drawing', sub: 'One agreement for every construction drawing, also as a dataset.', cap: 'Sheet with title block and dimension lines' } },
  { key: 'kennisbank/1895-1915-art-nouveau',
    image: { src: '/shared/assets/kennisbank/trappenhuis-van-hotel-tassel.jpg', w: 457, h: 614 },
    nl: { tab: 'Bouwstijlen', sub: 'Vloeiende lijnen, ijzer en glas rond 1900.', cap: 'Trappenhuis van Hôtel Tassel, Brussel' },
    en: { tab: 'Styles', sub: 'Flowing lines, iron and glass around 1900.', cap: 'Staircase of Hôtel Tassel, Brussels' } },
  { key: 'wiki/historische-normen', art: 'regelgeving',
    nl: { tab: 'Normen', sub: 'Welke norm gold toen dit gebouw werd ontworpen?', cap: 'Van oude voorschriften tot de Eurocodes' },
    en: { tab: 'Standards', sub: 'Which standard applied when this building was designed?', cap: 'From early codes to the Eurocodes' } },
];

// Wist je dat: korte feiten uit de samenvatting van een artikel. De startpagina
// toont de eerste; wiki.js kiest elke dag de volgende.
const FACTS = [
  { key: 'kennisbank/1584-1795-dordtse-gevels',
    nl: '… het Dordtse metselaarsgilde op 30 januari 1584 besloot dat nieuwkomers eerst een meesterproef van een gevel moesten afleggen?',
    en: '… the Dordrecht bricklayers\' guild decided on 30 January 1584 that newcomers first had to lay a master\'s test piece of a facade?' },
  { key: 'wiki/windbelasting',
    nl: '… Nederland voor de windbelasting is verdeeld in drie windgebieden, I, II en III?',
    en: '… the Netherlands is divided into three wind regions, I, II and III, for wind load?' },
  { key: 'kennisbank/1230-1560-gotiek',
    nl: '… de gotiek is ontstaan rond Parijs, waar rijk versierde kathedralen werden gebouwd?',
    en: '… the Gothic style arose around Paris, where richly decorated cathedrals were built?' },
  { key: 'wiki/regenwateraccumulatie',
    nl: '… doorbuiging van een plat dak het water aantrekt, en dat extra water de doorbuiging weer vergroot?',
    en: '… the deflection of a flat roof attracts water, and that extra water increases the deflection again?' },
  { key: 'kennisbank/1525-1630-renaissance',
    nl: '… de renaissance in de 15e eeuw begon in Toscane en zich van daaruit over Europa verspreidde?',
    en: '… the Renaissance began in Tuscany in the 15th century and spread across Europe from there?' },
  { key: 'wiki/historische-normen',
    nl: '… de tijdlijn van de Nederlandse constructienormen begint bij de GBV van 1912?',
    en: '… the timeline of Dutch structural standards starts with the GBV of 1912?' },
  { key: 'kennisbank/1600-1750-barok',
    nl: '… de barok op de renaissance volgde en het eerst in Italië verscheen?',
    en: '… the Baroque followed the Renaissance and first appeared in Italy?' },
];

// Uitgelichte artikelen in de index (data/wiki-index*.json).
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
    stats: (all, wiki, kb, portals, books) => `<strong>${all}</strong> artikelen · ${wiki} wikipagina's · ${kb} van bouw.wiki${books ? ` · <strong>${books}</strong> boeken` : ''} · ${portals} onderwerpen`,
    nlOnly: '',
    letterNav: 'Spring naar letter',
    minShort: (w) => `± ${Math.max(1, Math.round(w / 200))} min`,
    kbHome: '/kennisbank/', tileAz: 'Alle artikelen A–Z', tileAzDesc: 'De volledige lijst, op alfabet.',
    tileKb: 'Artikelen van bouw.wiki', tileKbDesc: 'Alle overgenomen artikelen bij elkaar, per groep.',
    books: 'Boeken', booksHome: '/kennisbank/boeken/', tileBooksDesc: 'Gescande vakboeken en oude voorschriften, te lezen op deze site.',
    booksCount: (n, pages) => `${n} boeken · ${pages.toLocaleString('nl-NL')} pagina's`,
    subjects: 'Onderwerpen', bySubject: 'Artikelen per onderwerp',
    featuredShort: 'Uitgelicht', featuredAll: 'Uitgelichte artikelen',
    factTime: 'Leestijd', factSubject: 'Onderwerp', factUpdated: 'Bijgewerkt',
    azCard: 'Wiki van A tot Z', azAll: (n) => `Alle ${n} artikelen van A tot Z`,
    didYouKnow: 'Wist je dat', prev: 'Vorige artikelen', next: 'Volgende artikelen',
    by: 'Door', author: 'Auteur', authors: 'Auteurs', authorsTitle: 'Auteurs van de wiki', allAuthors: 'Alle auteurs',
    authorsLead: 'Wie de artikelen in deze wiki schreef. Klik op een naam voor alle artikelen van die auteur.',
    authorsBooks: (url) => `De <a href="${url}">boeken</a> in de kennisbank hebben hun eigen auteurs; die staan bij elk boek.`,
    scanBy: (book, link) => `Boek: ${book} · op de wiki gezet door ${link}`,
    scanPages: (n) => `${n} ${n === 1 ? 'boekpagina' : 'boekpagina\'s'}`,
    scanTitle: (book) => `Op de wiki gezet: boekpagina's van ${book}`,
    scanNote: (book) => `Gescande pagina's uit het boek Berekening van Constructies. De auteur van het boek is ${book}.`,
    articlesBy: (name) => `Artikelen van ${name}`,
    authorDesc: (name, role, n) => `${name}: ${role.charAt(0).toLowerCase() + role.slice(1)}. ${n} artikelen in de OpenAEC-wiki, per onderwerp.`,
    authorsDesc: 'De auteurs van de OpenAEC-wiki en de artikelen die zij schreven over bouwen, constructief rekenen en tekenen.',
    and: 'en',
    nlBadge: 'Nederlandse bouwkennis',
    nlNote: 'Deze kennis gaat uit van de Nederlandse bouwpraktijk, regelgeving en normen (Bbl, NEN, Eurocodes met Nederlandse bijlage).',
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
    stats: (all, wiki, kb, portals, books) => `<strong>${all}</strong> articles · ${wiki} wiki pages · ${kb} from bouw.wiki${books ? ` · <strong>${books}</strong> books` : ''} · ${portals} subjects`,
    nlOnly: ' <span class="wiki-lang" lang="en">(Dutch)</span>',
    letterNav: 'Jump to letter',
    minShort: (w) => `about ${Math.max(1, Math.round(w / 200))} min`,
    kbHome: '/en/kennisbank/', tileAz: 'All articles A–Z', tileAzDesc: 'The full list, in alphabetical order.',
    tileKb: 'Articles from bouw.wiki', tileKbDesc: 'All imported articles together, by group.',
    books: 'Books', booksHome: '/en/kennisbank/boeken/', tileBooksDesc: 'Scanned handbooks and old codes, to read on this site.',
    booksCount: (n, pages) => `${n} books · ${pages.toLocaleString('en-US')} pages`,
    subjects: 'Subjects', bySubject: 'Articles by subject',
    featuredShort: 'Featured', featuredAll: 'Featured articles',
    factTime: 'Reading time', factSubject: 'Subject', factUpdated: 'Updated',
    azCard: 'Wiki from A to Z', azAll: (n) => `All ${n} articles from A to Z`,
    didYouKnow: 'Did you know', prev: 'Previous articles', next: 'Next articles',
    by: 'By', author: 'Author', authors: 'Authors', authorsTitle: 'Authors of the wiki', allAuthors: 'All authors',
    authorsLead: 'Who wrote the articles in this wiki. Click a name for all articles by that author.',
    authorsBooks: (url) => `The <a href="${url}">books</a> in the knowledge base have their own authors; they are named with each book.`,
    scanBy: (book, link) => `Book: ${book} · added to the wiki by ${link}`,
    scanPages: (n) => `${n} ${n === 1 ? 'book page' : 'book pages'}`,
    scanTitle: (book) => `Added to the wiki: book pages by ${book}`,
    scanNote: (book) => `Scanned pages from the book Berekening van Constructies (Calculation of Structures). The author of the book is ${book}.`,
    articlesBy: (name) => `Articles by ${name}`,
    authorDesc: (name, role, n) => `${name}: ${role.charAt(0).toLowerCase() + role.slice(1)}. ${n} articles in the OpenAEC wiki, by subject.`,
    authorsDesc: 'The authors of the OpenAEC wiki and the articles they wrote on building, structural design and drawing.',
    and: 'and',
    nlBadge: 'Dutch building knowledge',
    nlNote: 'This knowledge is based on Dutch building practice, regulations and standards (Bbl, NEN, Eurocodes with the Dutch national annex). It may not apply in other countries.',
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

// De boekenafdeling (kennisbank/boeken/, scripts/build-boeken.js) zet haar eigen
// wikibalk; die pagina's zijn geen artikelen. De pagina per boek komt als boek in
// de zoekindex (gegevens uit data/boeken.json); het overzicht en de lezer
// (kennisbank/boeken/lezen/) niet.
const isBook = (f) => /(^|\/)kennisbank\/boeken\//.test(rel(f));
// De auteurspagina's (wiki/auteurs/) schrijft dit script zelf; het zijn geen artikelen.
const isAuthorPage = (f) => /(^|\/)wiki\/auteurs\//.test(rel(f));
const BOOKS = readJson(path.join(ROOT, 'data', 'boeken.json'));
function bookEntries(lang) {
  if (!BOOKS) return [];
  const prefix = lang === 'en' ? 'en/' : '';
  const groups = new Map(BOOKS.groups.map(g => [g.id, g[lang].title]));
  return BOOKS.books
    .filter(b => b.id !== 'lezen' && fs.existsSync(path.join(ROOT, prefix + 'kennisbank', 'boeken', b.id, 'index.html')))
    .map(b => {
      const x = b[lang];
      const summary = trim(x.desc, SUMMARY_MAX);
      const o = {
        slug: b.id, url: `/${prefix}kennisbank/boeken/${b.id}/`, title: x.title, summary,
        category: L[lang].books, categoryId: 'boeken', group: `${L[lang].books} · ${groups.get(b.group) || ''}`.replace(/ · $/, ''),
        headings: [x.by || x.author].filter(Boolean), updated: (BOOKS.date || '').slice(0, 10), words: 0, pages: b.pages,
        source: 'boek',
      };
      o.hash = crypto.createHash('sha1').update([x.title, x.by, x.desc, b.pages].join('|')).digest('hex').slice(0, 12);
      if (b.lang && b.lang !== 'nl') o.bookLang = b.lang;
      return o;
    });
}
const nlFiles = [...walk(path.join(ROOT, 'wiki')), ...walk(path.join(ROOT, 'kennisbank'))]
  .filter(f => !/^(wiki|kennisbank)\/index\.html$/.test(rel(f)) && !isBook(f) && !isAuthorPage(f));
const enFiles = [...walk(path.join(ROOT, 'en', 'wiki')), ...walk(path.join(ROOT, 'en', 'kennisbank'))]
  .filter(f => !/^en\/(wiki|kennisbank)\/index\.html$/.test(rel(f)) && !isBook(f) && !isAuthorPage(f));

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
// Auteur per artikel: { author } of { bookAuthor, addedBy } (gescande boekpagina's).
for (const a of [...nl, ...en]) a.credit = creditFor(a.source, a.groupNl);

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
  const prev = prevJson ? new Map(prevJson.articles.filter(x => x.source !== 'boek').map(x => [x.url, x])) : null;
  for (const a of list) {
    a.updated = updatedDate(a, prev);
    a.category = lang === 'en' ? PORTAL[a.portal].en : PORTAL[a.portal].nl;
    a.group = lang === 'en' && !a.nlOnly ? (a.groupEn || a.groupNl) : a.groupNl;
    if (lang === 'en' && a.nlOnly) a.group = a.groupEn || a.groupNl;
  }
  list.sort((x, y) => collator.compare(x.title, y.title));
  const books = bookEntries(lang);
  const articles = list.map(a => {
    const o = {
      slug: a.slug, url: a.url, title: a.title, summary: trim(a.desc, SUMMARY_MAX),
      category: a.category, categoryId: a.portal, group: a.group,
      headings: a.headings.slice(0, HEADINGS_MAX), updated: a.updated, words: a.words,
      source: a.source, hash: a.hash,
    };
    Object.assign(o, a.credit);
    if (a.nlOnly) o.lang = 'nl';
    return o;
  });
  const data = {
    generated: 'scripts/build-wiki-index.js',
    lang,
    count: articles.length,
    books: books.length,
    categories: PORTALS.map(p => ({ id: p.id, name: lang === 'en' ? p.en : p.nl, count: list.filter(a => a.portal === p.id).length })).filter(c => c.count),
    authors: AUTHORS.map(p => ({ id: p.id, name: p.name, role: p[lang].role, url: authorUrl(p.id, lang),
      count: list.filter(a => a.credit.author === p.id).length, added: list.filter(a => a.credit.addedBy === p.id).length })),
    featured: FEATURED.map(k => { const a = list.find(x => `${x.source}/${x.slug}` === k && !x.nlOnly); return a ? a.url : null; }).filter(Boolean),
    articles: articles.concat(books),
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

function authorLink(id, lang, rel) {
  return `<a href="${authorUrl(id, lang)}"${rel ? ' rel="author"' : ''}>${esc(AUTHOR[id].name)}</a>`;
}
// "Door <naam>" of, bij een gescande boekpagina, "Boek: … · op de wiki gezet door <naam>".
function creditHtml(credit, lang, label) {
  const t = L[lang];
  if (credit && credit.author) return `${label} ${authorLink(credit.author, lang, true)}`;
  if (credit && credit.addedBy) return t.scanBy(esc(credit.bookAuthor), authorLink(credit.addedBy, lang, false));
  return '';
}

function barHtml(lang, crumbs, indent = '  ', badge = true, credit = null) {
  const by = creditHtml(credit, lang, L[lang].by);
  const t = L[lang];
  const items = crumbs.map((c, i) => i === crumbs.length - 1
    ? `<li aria-current="page">${esc(c.name)}</li>`
    : `<li><a href="${c.url}">${esc(c.name)}</a></li>`).join('');
  return `<!-- wiki-chrome:start -->
${indent}<div class="wiki-bar" data-wiki-lang="${lang}" data-wiki-index="${t.index}">
${indent}  <div class="wiki-bar-inner">
${indent}    <nav class="wiki-crumbs" aria-label="${t.crumbs}"><ol>${items}</ol></nav>${badge ? `
${indent}    <span class="nl-kennis" title="${esc(t.nlNote)}">${t.nlBadge}</span>` : ''}
${indent}    <form class="wiki-search" role="search" action="${t.home}" method="get">
${indent}      <label class="wiki-sr" for="wiki-q">${t.search}</label>
${indent}      <input id="wiki-q" class="wiki-q" name="q" type="search" placeholder="${t.searchPh}" autocomplete="off" spellcheck="false">
${indent}    </form>
${indent}  </div>
${indent}</div>${by ? `
${indent}<div class="wiki-by"><span>${by}</span></div>` : ''}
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
  const by = creditHtml(a.credit, lang, t.author + ':');
  if (by) rows.splice(1, 0, `<p class="wiki-foot-author">${by}</p>`);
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
    applyChrome(a.file, barHtml(lang, crumbs, '  ', true, a.credit), footHtml(a, lang, list), a.crlf);
  }
}
chromeFor(nl, 'nl');
chromeFor(enIndexArticles, 'en');

// Kennisbank-overzichten: alleen de balk.
for (const [file, lang] of [[path.join(ROOT, 'kennisbank', 'index.html'), 'nl'], [path.join(ROOT, 'en', 'kennisbank', 'index.html'), 'en']]) {
  if (!fs.existsSync(file)) continue;
  const t = L[lang];
  const crlf = fs.readFileSync(file, 'utf8').includes('\r\n');
  applyChrome(file, barHtml(lang, [{ name: t.wiki, url: t.home }, { name: t.kb }], '  ', false), null, crlf);
}

// ---------------------------------------------------------------------------
// Startpagina's

// Miniatuur per onderwerp (shared/assets/wiki/thumbs/): foto voor architectuur,
// lijntekening voor de technische onderwerpen.
const THUMB_URL = '/shared/assets/wiki/thumbs/';
const THUMB_EXT = { architectuur: 'jpg' };
function thumbSrc(portal) {
  const id = PORTAL[portal] ? portal : 'overig';
  return `${THUMB_URL}${id}.${THUMB_EXT[id] || 'svg'}`;
}
function thumbImg(portal, size, cls = 'wiki-thumb') {
  return `<img class="${cls}" src="${thumbSrc(portal)}" alt="" width="${size}" height="${size}" loading="lazy" decoding="async">`;
}

function tilesHtml(list, lang) {
  const t = L[lang];
  const tiles = PORTALS.map(p => {
    const n = list.filter(a => a.portal === p.id).length;
    if (!n) return '';
    const desc = lang === 'en' ? p.den : p.dnl;
    return `            <li><a class="wiki-tile" href="#cat-${p.id}">${thumbImg(p.id, 88)}<span class="wiki-tile-body"><span class="wiki-tile-count">${t.articles(n)}</span><strong>${esc(lang === 'en' ? p.en : p.nl)}</strong>${desc ? `<span class="wiki-tile-desc">${esc(desc)}</span>` : ''}</span></a></li>`;
  }).filter(Boolean);
  // Twee ingangen erbij (A–Z en de boeken), zodat het raster van drie kolommen vol is.
  // Zonder boeken staat op die plek de ingang naar de kennisbank.
  const extra = (href, img, count, title, desc) => `            <li><a class="wiki-tile" href="${href}"><img class="wiki-thumb" src="${THUMB_URL}${img}" alt="" width="88" height="88" loading="lazy" decoding="async"><span class="wiki-tile-body"><span class="wiki-tile-count">${count}</span><strong>${title}</strong><span class="wiki-tile-desc">${desc}</span></span></a></li>`;
  const nKb = list.filter(a => a.source === 'kennisbank').length;
  tiles.push(extra('#a-z', 'a-z.svg', t.articles(list.length), t.tileAz, t.tileAzDesc));
  const nBooks = bookEntries(lang).length;
  if (nBooks) tiles.push(extra(t.booksHome, 'boeken.svg', t.booksCount(nBooks, BOOKS.totalPages), t.books, t.tileBooksDesc));
  else if (nKb) tiles.push(extra(t.kbHome, 'kennisbank.svg', t.articles(nKb), t.tileKb, t.tileKbDesc));
  return `<section class="wiki-sec" aria-labelledby="wiki-subjects-h">
          <div class="wiki-sec-head">
            <h2 id="wiki-subjects-h">${t.subjects}</h2>
            <p class="wiki-nl-line"><span class="nl-kennis">${t.nlBadge}</span> ${t.nlNote}</p>
          </div>
          <ul class="wiki-tiles">
${tiles.join('\n')}
          </ul>
        </section>`;
}

function featHtml(list, lang) {
  const t = L[lang];
  const items = HOME_FEATURED.map(f => ({ f, a: list.find(x => `${x.source}/${x.slug}` === f.key) })).filter(x => x.a);
  if (!items.length) return '';
  const tabs = items.map(({ f }, i) => `<button type="button" class="wiki-pill" role="tab" id="wf-tab-${i + 1}" aria-controls="wf-${i + 1}" aria-selected="${i === 0}"${i ? ' tabindex="-1"' : ''}>${esc(f[lang].tab)}</button>`).join('');
  const panels = items.map(({ f, a }, i) => {
    const img = f.image
      ? `<img src="${f.image.src}" alt="" width="${f.image.w}" height="${f.image.h}"${i ? ' loading="lazy"' : ''} decoding="async">`
      : `<img class="wiki-feat-art" src="${thumbSrc(f.art || a.portal)}" alt="" width="240" height="240"${i ? ' loading="lazy"' : ''} decoding="async">`;
    return `            <article class="wiki-feat-card" id="wf-${i + 1}" aria-labelledby="wf-title-${i + 1}"${i ? ' hidden' : ''}>
              <a class="wiki-feat-media${f.image ? '' : ' is-art'}" href="${a.url}" tabindex="-1" aria-hidden="true">${img}<span class="wiki-feat-cap">${esc(f[lang].cap)}</span></a>
              <div class="wiki-feat-body">
                <p class="wiki-kicker">${t.featuredShort} · ${esc(a.category)}</p>
                <h3 id="wf-title-${i + 1}"><a href="${a.url}">${esc(a.title)}</a>${a.nlOnly ? t.nlOnly : ''}</h3>
                <p class="wiki-feat-sub">${esc(f[lang].sub)}</p>
                <p class="wiki-feat-sum">${esc(trim(a.desc, 260))}</p>
                <dl class="wiki-feat-facts"><div><dt>${t.factTime}</dt><dd>${t.minShort(a.words)}</dd></div><div><dt>${t.factSubject}</dt><dd>${esc(a.group && a.group !== a.category ? a.group : a.category)}</dd></div><div><dt>${t.factUpdated}</dt><dd><time datetime="${a.updated}">${fmtDate(a.updated, lang)}</time></dd></div></dl>
                <p class="wiki-feat-go"><a class="btn btn-primary" href="${a.url}">${t.readOn}</a></p>
              </div>
            </article>`;
  }).join('\n');
  return `<section class="wiki-feat" data-wiki-feat aria-labelledby="wiki-feat-h">
            <h2 class="wiki-sr" id="wiki-feat-h">${t.featuredAll}</h2>
            <div class="wiki-feat-tabs" role="tablist" aria-label="${t.featuredAll}" hidden>${tabs}</div>
${panels}
          </section>`;
}

function azCardHtml(list, data, lang) {
  const t = L[lang];
  const rows = data.categories.map(c => `<li><a href="#cat-${c.id}"><span>${esc(c.name)}</span><span class="wiki-azcard-n">${c.count}</span></a></li>`).join('');
  const facts = FACTS.map(f => ({ f, a: list.find(x => `${x.source}/${x.slug}` === f.key && !x.nlOnly) })).filter(x => x.a);
  const factHtml = facts.length ? `
            <section class="wiki-fact" data-wiki-facts aria-labelledby="wiki-fact-h">
              <h2 id="wiki-fact-h">${t.didYouKnow}</h2>
${facts.map(({ f, a }, i) => `              <p${i ? ' hidden' : ''}>${esc(f[lang])} <a href="${a.url}">${esc(a.title)} →</a></p>`).join('\n')}
            </section>` : '';
  return `<div class="wiki-feature-side">
            <section class="wiki-azcard" aria-labelledby="wiki-azcard-h">
              <h2 id="wiki-azcard-h">${t.azCard}</h2>
              <ul class="wiki-azcard-list">${rows}</ul>
              <p class="wiki-azcard-all"><a class="wiki-more" href="#a-z">${t.azAll(list.length)} →</a></p>
            </section>${factHtml}
          </div>`;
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
            <div class="wiki-portal-head">${thumbImg(p.id, 48, 'wiki-thumb wiki-thumb-sm')}<div>
              <h3 class="wiki-portal-title" id="cat-${p.id}-h">${esc(lang === 'en' ? p.en : p.nl)} <small>${t.articles(items.length)}</small></h3>${desc ? `
              <p class="wiki-portal-desc">${esc(desc)}</p>` : ''}
            </div></div>
${gHtml.replace(/<(\/?)h3/g, '<$1h4')}
          </section>`;
  }).filter(Boolean).join('\n');
  return `<h2 class="wiki-sec-title" id="wiki-portals-h">${t.bySubject}</h2>
        <div class="wiki-portals">
${cards}
        </div>`;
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
  return `<section class="wiki-sec wiki-recent-sec" data-wiki-row aria-labelledby="wiki-recent-h">
        <div class="wiki-sec-head wiki-sec-head-row">
          <h2 id="wiki-recent-h">${t.recent}</h2>
          <div class="wiki-row-nav" hidden><button type="button" data-dir="-1" aria-label="${t.prev}">‹</button><button type="button" data-dir="1" aria-label="${t.next}">›</button></div>
        </div>
        <ol class="wiki-recent-row">
${items.map(a => `          <li><a class="wiki-rcard" href="${a.url}">${thumbImg(a.portal, 64)}<span class="wiki-tile-body"><span class="wiki-tile-count"><time datetime="${a.updated}">${fmtShort(a.updated, lang)}</time> · ${esc(a.category)}</span><strong>${esc(a.title)}</strong></span></a></li>`).join('\n')}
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

// Aantallen per auteur: geschreven artikelen en op de wiki gezette boekpagina's.
function authorCounts(id, list) {
  return { written: list.filter(a => a.credit.author === id), added: list.filter(a => a.credit.addedBy === id) };
}
function countText(c, lang) {
  const t = L[lang];
  return [c.written.length ? t.articles(c.written.length) : '', c.added.length ? t.scanPages(c.added.length) : ''].filter(Boolean).join(` ${t.and} `);
}
// Eén regel op de startpagina, in "Hoe werkt deze wiki".
function authorsLineHtml(list, lang) {
  const t = L[lang];
  const items = AUTHORS.map(p => `${authorLink(p.id, lang)} (${countText(authorCounts(p.id, list), lang)})`);
  return `${t.authors}: ${items.join(', ')}. <a href="${AUTHORS_HOME[lang]}">${t.allAuthors}</a>`;
}

function buildHome(file, list, data, lang) {
  if (!fs.existsSync(file)) { console.warn(`  ! ${rel(file)} ontbreekt, startpagina overgeslagen`); return; }
  const t = L[lang];
  const raw = fs.readFileSync(file, 'utf8');
  let html = raw.replace(/\r\n/g, '\n');
  const nWiki = list.filter(a => a.source === 'wiki').length;
  const nKb = list.filter(a => a.source === 'kennisbank').length;
  const parts = {
    'wiki-stats': t.stats(list.length, nWiki, nKb, data.categories.length, data.books),
    'wiki-home': `\n        ${tilesHtml(list, lang)}\n        <div class="wiki-feature-row">\n          ${featHtml(list, lang)}\n          ${azCardHtml(list, data, lang)}\n        </div>\n        `,
    'wiki-recent': `\n      ${recentHtml(list, lang)}\n      `,
    'wiki-portals': `\n        ${portalsHtml(list, lang)}\n        `,
    'wiki-az': `\n    ${azHtml(list, lang)}\n    `,
    'wiki-authors': authorsLineHtml(list, lang),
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
// Auteurspagina's: wiki/auteurs/ (overzicht) en wiki/auteurs/<id>/, plus Engels.
// Kop, navigatie en voettekst komen van de wiki-startpagina van die taal.

function pageShell(lang) {
  const home = fs.readFileSync(path.join(ROOT, lang === 'en' ? 'en/wiki/index.html' : 'wiki/index.html'), 'utf8').replace(/\r\n/g, '\n');
  const pick = (re, what) => { const m = home.match(re); if (!m) throw new Error(`wiki-startpagina (${lang}): ${what} niet gevonden`); return m[0]; };
  return {
    style: pick(/<link rel="stylesheet" href="\/shared\/style\.css[^"]*">/, 'style.css'),
    nav: pick(/<div id="shared-nav"><!-- nav:start -->[\s\S]*?<!-- nav:end --><\/div>\n<script src="\/shared\/nav\.js[^"]*"><\/script>\n<script src="\/shared\/feedback\.js[^"]*" defer><\/script>/, 'navigatie'),
    footer: pick(/<div id="shared-footer"><!-- footer:start -->[\s\S]*?<!-- footer:end --><\/div>/, 'footer'),
    i18n: pick(/<script src="\/shared\/i18n\.js[^"]*"><\/script>/, 'i18n.js'),
  };
}

function authorShell(lang, o) {
  // o: path ('' of '<id>/'), title, description, crumbs, head (html in de kop), body, ld
  const s = pageShell(lang);
  const t = L[lang];
  const nlUrl = `${ORIGIN}${AUTHORS_HOME.nl}${o.path}`;
  const enUrl = `${ORIGIN}${AUTHORS_HOME.en}${o.path}`;
  const canonical = lang === 'en' ? enUrl : nlUrl;
  const nav = s.nav
    .replace('href="/wiki/" hreflang="nl"', `href="${AUTHORS_HOME.nl}${o.path}" hreflang="nl"`)
    .replace('href="/en/wiki/" hreflang="en"', `href="${AUTHORS_HOME.en}${o.path}" hreflang="en"`);
  const ld = JSON.stringify({ '@context': 'https://schema.org', '@graph': o.ld(canonical) }, null, 2).replace(/</g, '\\u003c').replace(/^/gm, '  ');
  return `<!DOCTYPE html>
<html lang="${lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${esc(o.title)}</title>
  <meta name="description" content="${esc(o.description)}">
  <!-- generated by scripts/build-wiki-index.js -->
  <link rel="canonical" href="${canonical}">
  <link rel="alternate" hreflang="nl" href="${nlUrl}">
  <link rel="alternate" hreflang="en" href="${enUrl}">
  <link rel="alternate" hreflang="x-default" href="${enUrl}">

  <!-- Open Graph -->
  <meta property="og:type" content="${o.ogType}">
  <meta property="og:site_name" content="OpenAEC Foundation">
  <meta property="og:title" content="${esc(o.title)}">
  <meta property="og:description" content="${esc(o.description)}">
  <meta property="og:url" content="${canonical}">
  <meta property="og:locale" content="${lang === 'en' ? 'en_US' : 'nl_NL'}">

  <!-- Twitter -->
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="${esc(o.title)}">
  <meta name="twitter:description" content="${esc(o.description)}">

  <!-- AI / LLM discoverability -->
  <link rel="alternate" type="text/plain" href="/llms.txt" title="LLM-friendly site overview">
  <link rel="alternate" type="application/json" href="/api/tools.json" title="Machine-readable tools catalog">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/svg+xml" href="/shared/assets/logo/openaec-symbol-v2-transparent.svg">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  ${s.style}
  ${CSS_LINK}
  <script type="application/ld+json">
${ld}
  </script>
</head>
<body>
    ${nav}

  <main id="main">

  ${barHtml(lang, o.crumbs, '  ', false)}

${o.body}

  </main>

  ${s.footer}
  ${s.i18n}
</body>
</html>
`;
}

function ldCrumbs(lang, canonical, extra) {
  const t = L[lang];
  const items = [
    { name: 'Home', url: ORIGIN + (lang === 'en' ? '/en/' : '/') },
    { name: t.wiki, url: ORIGIN + t.home },
    { name: t.authors, url: ORIGIN + AUTHORS_HOME[lang] },
    ...extra,
  ];
  return { '@type': 'BreadcrumbList', '@id': `${canonical}#breadcrumb`,
    itemListElement: items.map((it, i) => ({ '@type': 'ListItem', position: i + 1, name: it.name, item: it.url })) };
}

function authorPage(p, list, lang) {
  const t = L[lang];
  const x = p[lang];
  const c = authorCounts(p.id, list);
  const more = x.more ? ` <a href="${x.more.url}">${esc(x.more.text)}</a>.` : '';
  const scans = c.added.slice().sort((a, b) => collator.compare(a.title, b.title));
  const scanHtml = scans.length ? `
    <h2 class="wiki-sec-title wiki-author-h">${esc(t.scanTitle(SCANS.bookAuthor))}</h2>
    <section class="wiki-portal wiki-author-scans">
      <p class="wiki-portal-desc">${esc(t.scanNote(SCANS.bookAuthor))}</p>
      <div class="wiki-portal-group"><ul>${scans.map(a => `<li><a href="${a.url}">${esc(a.title)}</a></li>`).join('')}</ul></div>
    </section>` : '';
  const body = `  <header class="product-head surface-spot wiki-home-head wiki-author-head">
    <div class="product-head-inner">
      <p class="pill-label">${t.wiki} · ${t.author}</p>
      <h1>${esc(p.name)}</h1>
      <p class="lead">${esc(x.role)}.${more}</p>
      <p class="wiki-stats"><strong>${c.written.length}</strong> ${t.articles(c.written.length).replace(/^\d+ /, '')}${c.added.length ? ` · ${t.scanPages(c.added.length)}` : ''}</p>
    </div>
  </header>

  <section class="section wiki-home"><div class="container">
    ${portalsHtml(c.written, lang).replace(/<h2 class="wiki-sec-title" id="wiki-portals-h">[^<]*<\/h2>/, `<h2 class="wiki-sec-title" id="wiki-portals-h">${esc(t.articlesBy(p.name))} <small>${t.articles(c.written.length)}</small></h2>`)}${scanHtml}
    <p class="wiki-author-back"><a href="${AUTHORS_HOME[lang]}">${t.allAuthors}</a> · <a href="${t.home}">${t.wiki}</a></p>
  </div></section>`;
  return authorShell(lang, {
    path: `${p.id}/`,
    title: `${p.name} — ${t.author} — OpenAEC Wiki`,
    description: t.authorDesc(p.name, x.role, c.written.length),
    ogType: 'profile',
    crumbs: [{ name: t.wiki, url: t.home }, { name: t.authors, url: AUTHORS_HOME[lang] }, { name: p.name }],
    body,
    ld: (canonical) => [
      { '@type': 'ProfilePage', '@id': `${canonical}#webpage`, url: canonical, inLanguage: lang, name: p.name,
        isPartOf: { '@id': `${ORIGIN}/#website` }, breadcrumb: { '@id': `${canonical}#breadcrumb` },
        mainEntity: { '@type': 'Person', '@id': `${canonical}#person`, name: p.name, url: canonical, description: x.role } },
      ldCrumbs(lang, canonical, [{ name: p.name, url: canonical }]),
    ],
  });
}

function authorsPage(list, lang) {
  const t = L[lang];
  const cards = AUTHORS.map(p => {
    const c = authorCounts(p.id, list);
    return `      <li><a class="wiki-author-card" href="${authorUrl(p.id, lang)}"><strong>${esc(p.name)}</strong><span class="wiki-tile-desc">${esc(p[lang].role)}</span><span class="wiki-tile-count">${countText(c, lang)}</span></a></li>`;
  }).join('\n');
  const body = `  <header class="product-head surface-spot wiki-home-head wiki-author-head">
    <div class="product-head-inner">
      <p class="pill-label">${t.wiki}</p>
      <h1>${t.authorsTitle}</h1>
      <p class="lead">${t.authorsLead}</p>
    </div>
  </header>

  <section class="section wiki-home"><div class="container">
    <ul class="wiki-author-list">
${cards}
    </ul>
    <p class="wiki-author-back">${t.authorsBooks(t.booksHome)}</p>
  </div></section>`;
  return authorShell(lang, {
    path: '',
    title: `${t.authorsTitle} — OpenAEC`,
    description: t.authorsDesc,
    ogType: 'website',
    crumbs: [{ name: t.wiki, url: t.home }, { name: t.authors }],
    body,
    ld: (canonical) => [
      { '@type': 'CollectionPage', '@id': `${canonical}#webpage`, url: canonical, inLanguage: lang, name: t.authorsTitle,
        isPartOf: { '@id': `${ORIGIN}/#website` }, breadcrumb: { '@id': `${canonical}#breadcrumb` } },
      ldCrumbs(lang, canonical, []),
    ],
  });
}

for (const [lang, list] of [['nl', nl], ['en', enIndexArticles]]) {
  const dir = path.join(ROOT, ...(lang === 'en' ? ['en'] : []), 'wiki', 'auteurs');
  const keepCrlf = (f) => fs.existsSync(f) && fs.readFileSync(f, 'utf8').includes('\r\n');
  let f = path.join(dir, 'index.html');
  writeIfChanged(f, authorsPage(list, lang), keepCrlf(f));
  for (const p of AUTHORS) {
    f = path.join(dir, p.id, 'index.html');
    writeIfChanged(f, authorPage(p, list, lang), keepCrlf(f));
  }
}

// ---------------------------------------------------------------------------

const size = (f) => (fs.statSync(f).size / 1024).toFixed(1) + ' KB';
console.log('Wiki-index gebouwd');
console.log(`  NL: ${nlData.count} artikelen (${nl.filter(a => a.source === 'wiki').length} wiki, ${nl.filter(a => a.source === 'kennisbank').length} kennisbank) → data/wiki-index.json (${size(path.join(ROOT, 'data', 'wiki-index.json'))})`);
console.log(`  EN: ${enData.count} artikelen (${enIndexArticles.filter(a => a.nlOnly).length} alleen in het Nederlands) → data/wiki-index.en.json (${size(path.join(ROOT, 'data', 'wiki-index.en.json'))})`);
console.log(`  Boeken in de zoekindex: ${nlData.books} (NL), ${enData.books} (EN)`);
console.log('  Onderwerpen: ' + nlData.categories.map(c => `${c.name} (${c.count})`).join(', '));
const other = nl.filter(a => a.portal === 'overig');
if (other.length) console.log('  Zonder onderwerp (Overig): ' + other.map(a => a.rel).join(', '));
console.log('  Auteurs: ' + AUTHORS.map(p => `${p.name} (${countText(authorCounts(p.id, nl), 'nl')})`).join(', '));
console.log(`  Bestanden geschreven of bijgewerkt: ${written}`);
