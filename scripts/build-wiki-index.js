#!/usr/bin/env node
/**
 * build-wiki-index.js
 *
 * Bouwt de wiki-startpagina, de zoekindex en de balk en voet van elk artikel.
 * Alle artikelen staan onder wiki/ (en en/wiki/): de eigen pagina's en de
 * artikelen die scripts/build-kennisbank.js van bouw.wiki overneemt. Het
 * script leest ze en schrijft:
 *
 *   data/wiki-index.json      zoekindex en overzicht, Nederlands
 *   data/wiki-index.en.json   hetzelfde, Engels
 *
 * Per artikel: slug, url, title, summary, category, group, headings, updated,
 * words (plus source en een hash van de inhoud). source is "wiki" (eigen pagina),
 * "bouwwiki" (overgenomen van bouw.wiki) of "boek". Onderwerp en groep komen uit
 * scripts/wiki-structure.js: tien onderwerpen. Daarna zet het de wiki-chrome
 * in elke artikelpagina, tussen markers, zodat opnieuw draaien veilig is:
 *
 *   <!-- wiki-chrome:start --> … <!-- wiki-chrome:end -->   de tabs van de
 *       Academy (Leren, Wiki, Bibliotheek; scripts/academy-tabs.js) en de balk
 *       onder de nav (kruimelpad en zoekveld), direct na <main id="main">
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
 * ("author"), als link
 * direct onder de balk (.wiki-by) en in de voet. Het script schrijft ook de auteurspagina's
 * wiki/auteurs/ en en/wiki/auteurs/ (overzicht en één pagina per auteur) en
 * vult op de startpagina het blok wiki-authors. Auteurspagina's zijn zelf geen
 * artikelen en staan niet in de index.
 *
 * Een pagina kan haar auteurs zelf noemen: <meta name="wiki-authors"
 * content="id,id">. Dat doen de bewerkte artikelen uit content/wiki/ (eerst de
 * oorspronkelijke auteur, dan de bewerker); het artikel staat dan op de pagina
 * van elke auteur. Zo'n artikel draagt ook <meta name="wiki-updated"> (de datum
 * uit de kop van het bestand, gaat voor op de commitdatum) en <meta
 * name="wiki-content"> (het bronbestand, voor de link "Bewerk deze pagina").
 * Doorverwijzingen van scripts/build-wiki-redirects.js in wiki/ zijn geen
 * artikelen en doen niet mee.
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
const { AUTHORS, AUTHOR, AUTHORS_HOME, authorUrl, creditFor, joinNames } = require('./wiki-authors');
const { BOOK_AUTHORS, BOOKS_BY_WIKI_AUTHOR } = require('./boek-auteurs');
const { SUBJECTS, TILES, SECTOR_TILES, ALL_SUBJECTS, SLUG_ORDER, placeOf } = require('./wiki-structure');
const TABS = require('./academy-tabs');
const AI = require('../content/ai-skills.js');

const ROOT = path.resolve(__dirname, '..');
const VERSION = '20261223a';
const CSS_VERSION = '20261223a';
const ORIGIN = 'https://open-aec.com';
const REPO_BLOB = 'https://github.com/OpenAEC-Foundation/website/blob/main/';
const FEEDBACK = 'https://open-feedback-studio.open-aec.com/';
const CSS_LINK = `<link rel="stylesheet" href="/shared/wiki.css?v=${CSS_VERSION}">`;
const SUMMARY_MAX = 170;
const HEADINGS_MAX = 10;
const HEADING_LEN = 70;

// Onderwerpen op de startpagina, op volgorde: de tien uit scripts/wiki-structure.js,
// daarna de tijdelijke rubrieken (lesstof, overig) zonder tegel.
const PORTALS = ALL_SUBJECTS;
const PORTAL = Object.fromEntries(PORTALS.map(p => [p.id, p]));

// Uitgelicht op de startpagina: vier artikelen achter tabs. image = een foto uit
// het artikel; zonder image de lijntekening van het onderwerp (art).
const HOME_FEATURED = [
  { key: 'wiki/stabiliteit',
    nl: { tab: 'Constructie', sub: 'Hoe een gebouw de wind naar de fundering brengt.', cap: 'Belasting, ligger en momentenlijn' },
    en: { tab: 'Structure', sub: 'How a building carries the wind down to its foundation.', cap: 'Load, beam and bending moment line' } },
  { key: 'wiki/tekeningstandaard',
    nl: { tab: 'Tekenen', sub: 'Eén afspraak voor elke bouwtekening, ook als dataset.', cap: 'Tekenblad met titelblok en maatlijnen' },
    en: { tab: 'Drawing', sub: 'One agreement for every construction drawing, also as a dataset.', cap: 'Sheet with title block and dimension lines' } },
  { key: 'bouwwiki/art-nouveau',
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
  { key: 'bouwwiki/dordtse-gevels',
    nl: '… het Dordtse metselaarsgilde op 30 januari 1584 besloot dat nieuwkomers eerst een meesterproef van een gevel moesten afleggen?',
    en: '… the Dordrecht bricklayers\' guild decided on 30 January 1584 that newcomers first had to lay a master\'s test piece of a facade?' },
  { key: 'wiki/windbelasting',
    nl: '… Nederland voor de windbelasting is verdeeld in drie windgebieden, I, II en III?',
    en: '… the Netherlands is divided into three wind regions, I, II and III, for wind load?' },
  { key: 'bouwwiki/1230-1560-gotiek',
    nl: '… de gotiek is ontstaan rond Parijs, waar rijk versierde kathedralen werden gebouwd?',
    en: '… the Gothic style arose around Paris, where richly decorated cathedrals were built?' },
  { key: 'wiki/regenwateraccumulatie',
    nl: '… doorbuiging van een plat dak het water aantrekt, en dat extra water de doorbuiging weer vergroot?',
    en: '… the deflection of a flat roof attracts water, and that extra water increases the deflection again?' },
  { key: 'bouwwiki/1525-1630-renaissance',
    nl: '… de renaissance in de 15e eeuw begon in Toscane en zich van daaruit over Europa verspreidde?',
    en: '… the Renaissance began in Tuscany in the 15th century and spread across Europe from there?' },
  { key: 'wiki/historische-normen',
    nl: '… de tijdlijn van de Nederlandse constructienormen begint bij de GBV van 1912?',
    en: '… the timeline of Dutch structural standards starts with the GBV of 1912?' },
  { key: 'bouwwiki/1600-1750-barok',
    nl: '… de barok op de renaissance volgde en het eerst in Italië verscheen?',
    en: '… the Baroque followed the Renaissance and first appeared in Italy?' },
];

// Uitgelichte artikelen in de index (data/wiki-index*.json).
const FEATURED = [
  'wiki/stabiliteit',
  'bouwwiki/1600-1750-barok',
  'wiki/windbelasting',
  'bouwwiki/dordtse-gevels',
  'wiki/tekeningstandaard',
  'bouwwiki/sonderingen-en-grondonderzoek',
  'wiki/historische-normen',
  'bouwwiki/romaans-950-1250',
  'wiki/trillingen',
  'bouwwiki/art-nouveau',
  'wiki/bestaande-bouw',
  'bouwwiki/architectuurtheorie-van-vitruvius',
  'wiki/brandwerendheid',
  'bouwwiki/bouwfouten',
];

const L = {
  nl: {
    home: '/wiki/', index: '/data/wiki-index.json', wiki: 'Wiki',
    crumbs: 'Kruimelpad', search: 'Zoek in de wiki', searchPh: 'Zoek in de wiki',
    about: 'Over dit artikel', cats: 'Categorieën', updated: 'Laatst bijgewerkt',
    edit: 'Bewerk deze pagina op GitHub', feedback: 'Feedback geven', source: 'Bron', seeAlso: 'Zie ook',
    sourceText: (url) => `overgenomen van <a href="${url}" target="_blank" rel="noopener">bouw.wiki</a>`,
    editedText: 'gebaseerd op <a href="https://bouw.wiki/" target="_blank" rel="noopener">bouw.wiki</a>, bewerkt door de OpenAEC Academy',
    articles: (n) => `${n} ${n === 1 ? 'artikel' : 'artikelen'}`,
    featured: 'Uitgelicht artikel', inArticle: 'In dit artikel', readOn: 'Lees het artikel',
    minutes: (w) => `± ${Math.max(1, Math.round(w / 200))} min lezen`,
    recent: 'Recent bijgewerkt', az: 'Alle artikelen van A tot Z', azShort: 'A–Z',
    months: ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december'],
    monthsShort: ['jan.', 'feb.', 'mrt.', 'apr.', 'mei', 'jun.', 'jul.', 'aug.', 'sep.', 'okt.', 'nov.', 'dec.'],
    stats: (all, wiki, kb, portals, books) => `<strong>${all}</strong> artikelen in ${portals} onderwerpen · ${wiki} van OpenAEC · ${kb} van bouw.wiki${books ? ` · <strong>${books}</strong> boeken in de <a href="/academy/bibliotheek/">bibliotheek</a>` : ''}`,
    nlOnly: '',
    letterNav: 'Spring naar letter',
    minShort: (w) => `± ${Math.max(1, Math.round(w / 200))} min`,
    books: 'Bibliotheek', booksCat: 'Boeken', booksHome: '/academy/bibliotheek/', tileBooksDesc: 'Gescande vakboeken en oude voorschriften, te lezen op deze site.',
    booksCount: (n, pages) => `${n} boeken · ${pages.toLocaleString('nl-NL')} pagina's`,
    regs: 'Regelgeving', regsHome: '/wiki/regelgeving/', courses: 'Cursussen',
    tileRegs: 'Regelgeving: Bbl en Bouwbesluiten', tileRegsDesc: 'De volledige wetstekst, met zoeken en filters.',
    regsCount: (n, a) => `${n} regelingen · ${a.toLocaleString('nl-NL')} artikelen`,
    regsTop: [['/wiki/regelgeving/bbl/', 'Bbl, de geldende regels'], ['/wiki/regelgeving/zoeken/', 'Zoek in de wetstekst'], ['/academy/bouwbesluit-voor-beginners/', 'Cursus voor beginners']],
    sectors: 'Per soort bouw', sectorsLead: 'Waar let je op bij een villa, een stal of een gemaal? Per sector de aandachtspunten voor ontwerp, regels en uitvoering.',
    sectorAll: 'Alle sectoren naast elkaar', sectorAllDesc: 'Vergelijk ze in één tabel.',
    subjects: 'Onderwerpen', bySubject: 'Artikelen per onderwerp',
    featuredShort: 'Uitgelicht', featuredAll: 'Uitgelichte artikelen',
    factTime: 'Leestijd', factSubject: 'Onderwerp', factUpdated: 'Bijgewerkt',
    azCard: 'Wiki van A tot Z', azAll: (n) => `Alle ${n} artikelen van A tot Z`,
    didYouKnow: 'Wist je dat', prev: 'Vorige artikelen', next: 'Volgende artikelen',
    by: 'Door', author: 'Auteur', authors: 'Auteurs', authorsTitle: 'Auteurs van de wiki', allAuthors: 'Alle auteurs',
    authorsLead: 'Wie de artikelen in deze wiki en de boeken in de bibliotheek schreef. Klik op een naam voor het werk van die auteur.',
    authorsWiki: 'Schrijvers van de wiki', authorsBook: 'Schrijvers van de boeken',
    authorsBooks: (url) => `Van enkele <a href="${url}">boeken</a> is de schrijver onbekend of ontbreken betrouwbare gegevens; die hebben geen eigen pagina.`,
    booksBy: (name) => `Boeken van ${name}`, booksN: (n) => `${n} ${n === 1 ? 'boek' : 'boeken'}`, readBook: 'Lees het boek', aboutBook: 'Over dit boek',
    aboutAuthor: 'Lees ook in de wiki', sources: 'Bronnen', bookAuthorDesc: (name, role) => `${name}: ${role.charAt(0).toLowerCase() + role.slice(1)}. Leven, werk en de boeken om online te lezen.`,
    articlesBy: (name) => `Artikelen van ${name}`,
    authorDesc: (name, role, n) => `${name}: ${role.charAt(0).toLowerCase() + role.slice(1)}. ${n} artikelen in de OpenAEC-wiki, per onderwerp.`,
    authorsDesc: 'De auteurs van de OpenAEC-wiki en de artikelen die zij schreven over bouwen, constructief rekenen en tekenen.',
    and: 'en',
    nlBadge: 'Nederlandse bouwkennis',
    nlNote: 'Deze kennis gaat uit van de Nederlandse bouwpraktijk, regelgeving en normen (Bbl, NEN, Eurocodes met Nederlandse bijlage).',
  },
  en: {
    home: '/en/wiki/', index: '/data/wiki-index.en.json', wiki: 'Wiki',
    crumbs: 'Breadcrumb', search: 'Search the wiki', searchPh: 'Search the wiki',
    about: 'About this article', cats: 'Categories', updated: 'Last updated',
    edit: 'Edit this page on GitHub', feedback: 'Give feedback', source: 'Source', seeAlso: 'See also',
    sourceText: (url) => `taken over from <a href="${url}" target="_blank" rel="noopener">bouw.wiki</a> and translated`,
    editedText: 'based on <a href="https://bouw.wiki/" target="_blank" rel="noopener">bouw.wiki</a>, edited by the OpenAEC Academy',
    articles: (n) => `${n} ${n === 1 ? 'article' : 'articles'}`,
    featured: 'Featured article', inArticle: 'In this article', readOn: 'Read the article',
    minutes: (w) => `about ${Math.max(1, Math.round(w / 200))} min read`,
    recent: 'Recently updated', az: 'All articles from A to Z', azShort: 'A–Z',
    months: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
    monthsShort: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
    stats: (all, wiki, kb, portals, books) => `<strong>${all}</strong> articles in ${portals} subjects · ${wiki} by OpenAEC · ${kb} from bouw.wiki${books ? ` · <strong>${books}</strong> books in the <a href="/en/academy/bibliotheek/">library</a>` : ''}`,
    nlOnly: ' <span class="wiki-lang" lang="en">(Dutch)</span>',
    letterNav: 'Jump to letter',
    minShort: (w) => `about ${Math.max(1, Math.round(w / 200))} min`,
    books: 'Library', booksCat: 'Books', booksHome: '/en/academy/bibliotheek/', tileBooksDesc: 'Scanned handbooks and old codes, to read on this site.',
    booksCount: (n, pages) => `${n} books · ${pages.toLocaleString('en-US')} pages`,
    regs: 'Regulations', regsHome: '/en/wiki/regelgeving/', courses: 'Courses',
    tileRegs: 'Dutch building regulations', tileRegsDesc: 'The full legal text (in Dutch), with search and filters.',
    regsCount: (n, a) => `${n} decrees · ${a.toLocaleString('en-US')} articles`,
    regsTop: [['/en/wiki/regelgeving/', 'What the Bbl and Bouwbesluit are'], ['/wiki/regelgeving/zoeken/', 'Search the legal text (Dutch)'], ['/en/academy/bouwbesluit-voor-beginners/', 'Course for beginners']],
    sectors: 'By type of construction', sectorsLead: 'What do you watch for with a villa, a barn or a pumping station? Points of attention for design, rules and construction in each sector.',
    sectorAll: 'All sectors side by side', sectorAllDesc: 'Compare them in one table.',
    subjects: 'Subjects', bySubject: 'Articles by subject',
    featuredShort: 'Featured', featuredAll: 'Featured articles',
    factTime: 'Reading time', factSubject: 'Subject', factUpdated: 'Updated',
    azCard: 'Wiki from A to Z', azAll: (n) => `All ${n} articles from A to Z`,
    didYouKnow: 'Did you know', prev: 'Previous articles', next: 'Next articles',
    by: 'By', author: 'Author', authors: 'Authors', authorsTitle: 'Authors of the wiki', allAuthors: 'All authors',
    authorsLead: 'Who wrote the articles in this wiki and the books in the library. Click a name for the work of that author.',
    authorsWiki: 'Writers of the wiki', authorsBook: 'Writers of the books',
    authorsBooks: (url) => `For some <a href="${url}">books</a> the writer is unknown or reliable information is missing; they have no page of their own.`,
    booksBy: (name) => `Books by ${name}`, booksN: (n) => `${n} ${n === 1 ? 'book' : 'books'}`, readBook: 'Read the book', aboutBook: 'About this book',
    aboutAuthor: 'Also in the wiki', sources: 'Sources', bookAuthorDesc: (name, role) => `${name}: ${role.charAt(0).toLowerCase() + role.slice(1)}. Life, work and the books to read online (in Dutch).`,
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
    out = execFileSync('git', ['log', '--format=%x01%cs', '--name-only', '--', 'wiki', 'en/wiki'],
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
    const out = execFileSync('git', ['status', '--porcelain', '--untracked-files=all', '--', 'wiki', 'en/wiki'],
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

const BOUWWIKI_MARK = '<!-- generated by scripts/build-kennisbank.js -->';
const REDIRECT_MARK = '<!-- redirect: scripts/build-wiki-redirects.js';
const metaOf = (html, name) => decode((html.match(new RegExp(`<meta name="${name}" content="([^"]*)"`)) || [, ''])[1]).trim();
const GIT_DATES = gitDates();
const DIRTY = dirtyFiles();

function readArticle(file, lang) {
  const raw = fs.readFileSync(file, 'utf8');
  const html = raw.replace(/\r\n/g, '\n');
  const r = rel(file);
  // Overgenomen van bouw.wiki: de pagina draagt de marker van build-kennisbank.js.
  // Een eigen artikel uit content/wiki/ zonder bron op bouw.wiki heeft geen isBasedOn.
  const source = html.includes(BOUWWIKI_MARK) && html.includes('"isBasedOn"') ? 'bouwwiki' : 'wiki';
  const slug = r.replace(/^en\//, '').replace(/\/index\.html$/, '').replace(/^wiki\//, '');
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
  // Wat de pagina zelf noemt: auteurs, datum en bronbestand (bewerkte artikelen).
  const authorIds = metaOf(html, 'wiki-authors').split(',').map(x => x.trim()).filter(Boolean);
  const updatedMeta = metaOf(html, 'wiki-updated') || null;
  const contentFile = metaOf(html, 'wiki-content') || null;
  return { file, rel: r, lang, source, slug, url, title, desc, pill, headings, words, hash, basedOn, links, authorIds, updatedMeta, contentFile, crlf: raw.includes('\r\n') };
}

function categorize(a) {
  const p = placeOf(a.slug);
  return { portal: p.subject, groupNl: p.nl, groupEn: p.en, groupOrder: p.order, placed: p.known };
}

// De boeken (academy/bibliotheek/<id>/, scripts/build-boeken.js) zijn geen
// artikelen. De pagina per boek komt als boek in de zoekindex (gegevens uit
// data/boeken.json); de bibliotheekpagina en de lezer niet.
// De auteurspagina's (wiki/auteurs/) schrijft dit script zelf; het zijn geen artikelen.
const isAuthorPage = (f) => /(^|\/)wiki\/auteurs\//.test(rel(f));
// De regelgevingspagina's (wiki/regelgeving/) maakt scripts/build-regelgeving.js; het zijn geen artikelen (zie regulationEntries).
const isRegelgeving = (f) => /(^|\/)wiki\/regelgeving\//.test(rel(f));
const BOOKS = readJson(path.join(ROOT, 'data', 'boeken.json'));
function bookEntries(lang) {
  if (!BOOKS) return [];
  const prefix = lang === 'en' ? 'en/' : '';
  const groups = new Map(BOOKS.groups.map(g => [g.id, g[lang].title]));
  return BOOKS.books
    .filter(b => b.id !== 'lezen' && fs.existsSync(path.join(ROOT, prefix + 'academy', 'bibliotheek', b.id, 'index.html')))
    .map(b => {
      const x = b[lang];
      const summary = trim(x.desc, SUMMARY_MAX);
      const o = {
        slug: b.id, url: `/${prefix}academy/bibliotheek/${b.id}/`, title: x.title, summary,
        category: L[lang].booksCat, categoryId: 'boeken', group: `${L[lang].booksCat} · ${groups.get(b.group) || ''}`.replace(/ · $/, ''),
        headings: [x.by || x.author].filter(Boolean), updated: (BOOKS.date || '').slice(0, 10), words: 0, pages: b.pages,
        source: 'boek',
      };
      o.hash = crypto.createHash('sha1').update([x.title, x.by, x.desc, b.pages].join('|')).digest('hex').slice(0, 12);
      if (b.lang && b.lang !== 'nl') o.bookLang = b.lang;
      return o;
    });
}
// De schrijvers van de boeken: vindbaar in de zoekbalk, met hun boektitels als kopjes.
function bookAuthorEntries(lang) {
  const byId = new Map((BOOKS ? BOOKS.books : []).map(b => [b.id, b]));
  return BOOK_AUTHORS.map(p => {
    const x = p[lang];
    const headings = [p.fullName, ...p.books.map(id => byId.get(id)[lang].title)].filter(Boolean).slice(0, HEADINGS_MAX);
    return {
      slug: p.id, url: authorUrl(p.id, lang), title: p.name, summary: trim(x.role, SUMMARY_MAX),
      category: L[lang].authors, categoryId: 'auteurs', group: L[lang].authors, headings, updated: '', words: 0, source: 'auteur',
      hash: crypto.createHash('sha1').update([p.name, x.role, ...headings].join('|')).digest('hex').slice(0, 12),
    };
  });
}
// Regelgeving en cursussen: geen wiki-artikelen, wel vindbaar in de zoekbalk.
// Per tekstpagina van het Bbl en de Bouwbesluiten één regel (bron:
// data/regelgeving/, gemaakt door scripts/build-regelgeving.js). Bij het geldende
// Bbl staan de artikelen als kopjes met een anker, zodat "artikel 4.51" of
// "brandcompartiment" meteen bij het artikel uitkomt. De tekst zelf doorzoek je op
// /wiki/regelgeving/zoeken/; de zoekbalk verwijst daarheen.
const REG = readJson(path.join(ROOT, 'data', 'regelgeving', 'index.json'));
const pageHead = (html) => ({
  title: text((html.match(/<h1[^>]*>([\s\S]*?)<\/h1>/) || [, ''])[1]),
  desc: decode((html.match(/<meta name="description" content="([^"]*)"/) || [, ''])[1]).trim(),
  h2: [...html.matchAll(/<h2[^>]*>([\s\S]*?)<\/h2>/g)].map(m => trim(text(m[1]), HEADING_LEN)).filter(Boolean),
});
function readPage(url) {
  const file = path.join(ROOT, url, 'index.html');
  return fs.existsSync(file) ? pageHead(fs.readFileSync(file, 'utf8')) : null;
}
function regulationEntries(lang) {
  if (!REG) return [];
  const t = L[lang];
  const out = [];
  const add = (o) => out.push({ slug: o.url.replace(/^\/|\/$/g, ''), category: t.regs, categoryId: 'wetstekst', headings: [], ...o, source: 'regelgeving', ...(lang === 'en' && !o.url.startsWith('/en/') ? { lang: 'nl' } : {}) });
  const home = readPage(t.regsHome);
  if (home) add({ url: t.regsHome, title: home.title, summary: trim(home.desc, SUMMARY_MAX), group: t.regs });
  for (const reg of REG.regelingen) {
    const z = readJson(path.join(ROOT, reg.bestanden.zoekindex.slice(1)));
    const valid = reg.status === 'geldend';
    const old = valid ? {} : { old: true };
    add({ url: reg.url, title: reg.titel, summary: trim(reg.samenvatting, SUMMARY_MAX), group: `${t.regs} · ${reg.kort}`, ...old });
    z.paginas.forEach((slug, i) => {
      const page = readPage(z.basis + slug);
      if (!page) return;
      const arts = z.items.filter(x => x.k === 'a' && x.p === i);
      const range = arts.length ? `, art. ${arts[0].n}${arts.length > 1 ? ` – ${arts[arts.length - 1].n}` : ''}` : '';
      const o = { url: `${z.basis}${slug}/`, title: page.title, summary: `${reg.titel}${range}`, group: `${t.regs} · ${reg.kort}`, ...old };
      if (valid && arts.length) {
        o.headings = arts.map(x => trim(`Artikel ${x.n} ${x.t}`, HEADING_LEN));
        o.anchors = arts.map(x => x.a);
      } else o.headings = page.h2.filter(h => h !== page.title);
      add(o);
    });
  }
  return out;
}
const COURSES = ['bouwbesluit-voor-beginners'];
function courseEntries(lang) {
  return COURSES.map(id => {
    const url = `/${lang === 'en' ? 'en/' : ''}academy/${id}/`;
    const page = readPage(url);
    return page && { slug: id, url, title: page.title, summary: trim(page.desc, SUMMARY_MAX), category: L[lang].courses, categoryId: 'cursussen', group: L[lang].courses, headings: page.h2.slice(0, HEADINGS_MAX), source: 'cursus' };
  }).filter(Boolean);
}
// Een doorverwijzing op het adres van een samengevoegd artikel is geen artikel.
const isRedirect = (f) => fs.readFileSync(f, 'utf8').includes(REDIRECT_MARK);
const nlFiles = walk(path.join(ROOT, 'wiki')).filter(f => rel(f) !== 'wiki/index.html' && !isAuthorPage(f) && !isRegelgeving(f) && !isRedirect(f));
const enFiles = walk(path.join(ROOT, 'en', 'wiki')).filter(f => rel(f) !== 'en/wiki/index.html' && !isAuthorPage(f) && !isRegelgeving(f) && !isRedirect(f));

const nl = nlFiles.map(f => readArticle(f, 'nl'));
const en = enFiles.map(f => readArticle(f, 'en'));
const nlByKey = new Map(nl.map(a => [`${a.source}/${a.slug}`, a]));

for (const a of nl) Object.assign(a, categorize(a));
for (const a of en) {
  const twin = nlByKey.get(`${a.source}/${a.slug}`);
  Object.assign(a, categorize(a));
  a.twin = twin || null;
}
for (const a of nl) a.twin = en.find(e => e.source === a.source && e.slug === a.slug) || null;
// Auteurs per artikel: { author, authors }.
for (const a of [...nl, ...en]) a.credit = creditFor(a.source, a.authorIds);

// Engelse index: Nederlandse artikelen zonder vertaling doen mee, gemarkeerd als Nederlands.
const enIndexArticles = [...en, ...nl.filter(a => !a.twin && a.source === 'wiki').map(a => ({ ...a, nlOnly: true }))];

function updatedDate(a, prev) {
  if (a.updatedMeta) return a.updatedMeta;
  const p = prev && prev.get(a.url);
  if (p && p.hash === a.hash && p.updated) return p.updated;
  const git = GIT_DATES.get(a.rel);
  if (p && DIRTY.has(a.rel)) return isoDay(new Date());
  if (git) return git;
  return isoDay(fs.statSync(a.file).mtime);
}

function buildIndex(list, lang, outFile) {
  const prevJson = readJson(outFile);
  const prev = prevJson ? new Map(prevJson.articles.filter(x => x.source === 'wiki' || x.source === 'bouwwiki').map(x => [x.url, x])) : null;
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
    if (a.credit.author) o.author = a.credit.author;
    if (a.credit.authors.length > 1) o.authors = a.credit.authors;
    if (a.nlOnly) o.lang = 'nl';
    return o;
  });
  const data = {
    generated: 'scripts/build-wiki-index.js',
    lang,
    count: articles.length,
    books: books.length,
    categories: PORTALS.map(p => ({ id: p.id, name: lang === 'en' ? p.en : p.nl, count: list.filter(a => a.portal === p.id).length, ...(p.temporary ? { temporary: true } : {}) })).filter(c => c.count),
    authors: AUTHORS.map(p => ({ id: p.id, name: p.name, role: p[lang].role, url: authorUrl(p.id, lang),
      count: list.filter(a => a.credit.authors.includes(p.id)).length })),
    featured: FEATURED.map(k => { const a = list.find(x => `${x.source}/${x.slug}` === k && !x.nlOnly); return a ? a.url : null; }).filter(Boolean),
    articles: articles.concat(books, bookAuthorEntries(lang), courseEntries(lang), regulationEntries(lang)),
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
// "Door <naam>" of "Door <naam> en <naam>".
function creditHtml(credit, lang, label) {
  if (credit && credit.authors && credit.authors.length) return `${label} ${joinNames(credit.authors.map(id => authorLink(id, lang, true)), L[lang].and)}`;
  return '';
}

function barHtml(lang, crumbs, indent = '  ', badge = true, credit = null) {
  const by = creditHtml(credit, lang, L[lang].by);
  const t = L[lang];
  const items = crumbs.map((c, i) => i === crumbs.length - 1
    ? `<li aria-current="page">${esc(c.name)}</li>`
    : `<li><a href="${c.url}">${esc(c.name)}</a></li>`).join('');
  return `<!-- wiki-chrome:start -->
${TABS.barHtml(lang, 'wiki', indent)}
${TABS.topHtml(lang, items, { by, badge: badge ? `<span class="nl-kennis" title="${esc(t.nlNote)}">${t.nlBadge}</span>` : '', indent })}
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
  const by = creditHtml(a.credit, lang, (a.credit.authors.length > 1 ? t.authors : t.author) + ':');
  if (by) rows.splice(1, 0, `<p class="wiki-foot-author">${by}</p>`);
  if (a.contentFile && a.source === 'bouwwiki') rows.push(`<p>${t.source}: ${t.editedText}</p>`);
  else if (a.source === 'bouwwiki' && a.basedOn) rows.push(`<p>${t.source}: ${t.sourceText(esc(a.basedOn))}</p>`);
  rows.push(`<p class="wiki-foot-actions"><a href="${REPO_BLOB}${a.contentFile || a.rel}" target="_blank" rel="noopener">${t.edit}</a> <a href="${FEEDBACK}">${t.feedback}</a></p>`);
  const used = AI.bij('kennis', `/wiki/${a.slug}/`);
  if (used.length) {
    const k = lang === 'en' ? 1 : 0;
    rows.splice(1, 0, `<p><span>${k ? 'Used by AI skills' : 'Gebruikt door AI-skills'}:</span> ${used.map(s => `<a href="${k ? '/en' : ''}/academy/ai-skills/${s.id}/">${esc(s.t[k])}</a>`).join(', ')}</p>`);
  }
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
  html = TABS.ensureCss(html);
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

// ---------------------------------------------------------------------------
// Startpagina's

// Miniatuur per onderwerp (shared/assets/wiki/thumbs/, veld thumb in
// scripts/wiki-structure.js): foto voor bouwstijlen en architectuurtheorie,
// lijntekening voor de technische onderwerpen.
const THUMB_URL = '/shared/assets/wiki/thumbs/';
function thumbSrc(portal) {
  return THUMB_URL + (PORTAL[portal] || PORTAL.overig).thumb;
}
function thumbImg(portal, size, cls = 'wiki-thumb') {
  return `<img class="${cls}" src="${thumbSrc(portal)}" alt="" width="${size}" height="${size}" loading="lazy" decoding="async">`;
}

const TILE_URL = '/shared/assets/wiki/tegels/';
const tileImg = (img) => `<img src="${TILE_URL}${img}" alt="" width="360" height="180" loading="lazy" decoding="async">`;
// Kennistegel: tekening, titel, omschrijving, directe links naar artikelen en het
// aantal. De titellink bedekt de hele tegel; de losse links liggen erboven.
function tileHtml({ href, img, title, desc, top = [], count }) {
  const links = top.length ? `<ul class="wiki-tile-top">${top.map(([u, x]) => `<li><a href="${u}">${esc(x)}</a></li>`).join('')}</ul>` : '';
  return `            <li class="wiki-tile">${tileImg(img)}<div class="wiki-tile-body"><h3><a href="${href}">${esc(title)}</a></h3><p class="wiki-tile-desc">${esc(desc)}</p>${links}<p class="wiki-tile-count">${count}</p></div></li>`;
}

function tilesHtml(list, lang) {
  const t = L[lang];
  const bySlug = new Map(list.map(a => [a.slug, a]));
  const tiles = SUBJECTS.filter(p => !p.sectors).map(p => {
    const x = TILES[p.id];
    if (!x) throw new Error(`wiki-structure: onderwerp ${p.id} heeft geen tegel`);
    const top = x.top.map(s => bySlug.get(s)).filter(Boolean).slice(0, 3).map(a => [a.url, a.title.replace(/ \(\d{4}[^)]*\)$/, '').replace(/:.*$/, '')]);
    return tileHtml({ href: `#cat-${p.id}`, img: x.img, title: x[lang], desc: lang === 'en' ? p.den : p.dnl, top, count: t.articles(list.filter(a => a.portal === p.id).length) });
  });
  if (REG) {
    const n = REG.regelingen.reduce((sum, x) => sum + x.telling.artikelen, 0);
    const at = SUBJECTS.filter(p => !p.sectors).findIndex(p => p.id === 'regelgeving');
    tiles.splice(at, 0, tileHtml({ href: t.regsHome, img: 'regels.svg', title: t.tileRegs, desc: t.tileRegsDesc, top: t.regsTop, count: t.regsCount(REG.regelingen.length, n) }));
  }
  const books = bookEntries(lang);
  if (books.length) tiles.push(tileHtml({ href: t.booksHome, img: 'bibliotheek.svg', title: t.books, desc: t.tileBooksDesc, top: books.slice(0, 2).map(b => [b.url, b.title]), count: t.booksCount(books.length, BOOKS.totalPages) }));
  const sectors = SECTOR_TILES.map(x => ({ x, a: bySlug.get(x.slug) })).filter(o => o.a)
    .map(({ x, a }) => ({ url: a.url, img: x.img, title: x[lang], desc: lang === 'en' ? x.den : x.dnl }));
  const all = bySlug.get('sectoren');
  if (all) sectors.push({ url: all.url, img: 'sector-overzicht.svg', title: t.sectorAll, desc: t.sectorAllDesc });
  return `<section class="wiki-sec" aria-labelledby="wiki-subjects-h">
          <div class="wiki-sec-head">
            <h2 id="wiki-subjects-h">${t.subjects}</h2>
            <p class="wiki-nl-line"><span class="nl-kennis">${t.nlBadge}</span> ${t.nlNote}</p>
          </div>
          <ul class="wiki-tiles">
${tiles.join('\n')}
          </ul>
        </section>
        <section class="wiki-sec" aria-labelledby="wiki-sectors-h">
          <div class="wiki-sec-head">
            <h2 id="wiki-sectors-h">${t.sectors}</h2>
            <p class="wiki-nl-line">${t.sectorsLead}</p>
          </div>
          <ul class="wiki-tiles wiki-tiles-sm">
${sectors.map(o => `            <li class="wiki-tile">${tileImg(o.img)}<div class="wiki-tile-body"><h3><a href="${o.url}">${esc(o.title)}</a></h3><p class="wiki-tile-desc">${esc(o.desc)}</p></div></li>`).join('\n')}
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

// Groepen en artikelen in de volgorde van scripts/wiki-structure.js; wat daar
// niet staat komt achteraan, op alfabet.
function groupOrder(a) { return a.groupOrder; }
function slugOrder(a) { const i = SLUG_ORDER.indexOf(a.slug); return i < 0 ? 9999 : i; }

function portalsHtml(list, lang) {
  const t = L[lang];
  const cards = PORTALS.map(p => {
    const items = list.filter(a => a.portal === p.id);
    if (!items.length) return '';
    const groups = [];
    for (const a of items) {
      let g = groups.find(x => x.name === a.group);
      if (!g) groups.push(g = { name: a.group, items: [] });
      g.items.push(a);
    }
    groups.sort((x, y) => groupOrder(x.items[0]) - groupOrder(y.items[0]));
    const gHtml = groups.map(g => {
      g.items.sort((x, y) => slugOrder(x) - slugOrder(y) || collator.compare(x.title, y.title));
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

// Aantal geschreven artikelen per auteur.
function authorCounts(id, list) {
  return { written: list.filter(a => a.credit.authors.includes(id)) };
}
function countText(c, lang) {
  return L[lang].articles(c.written.length);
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
  const nKb = list.filter(a => a.source === 'bouwwiki').length;
  const parts = {
    'wiki-stats': t.stats(list.length, nWiki, nKb, SUBJECTS.length, data.books),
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
  html = TABS.applyTabs(html, lang, 'wiki');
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
  ${TABS.CSS_LINK}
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

// Boeken als omslagen; een klik op de omslag opent de lezer.
function authorBooksHtml(name, ids, lang) {
  if (!ids || !ids.length) return '';
  const t = L[lang];
  const items = ids.map(id => {
    const b = BOOKS.books.find(k => k.id === id);
    if (!b) throw new Error(`boek-auteurs: boek "${id}" staat niet in data/boeken.json`);
    const x = b[lang];
    const read = `${t.booksHome}lezen/?boek=${id}`;
    return `      <li class="wiki-book"><a class="wiki-book-cover" href="${read}" tabindex="-1" aria-hidden="true"><img src="${b.cover.src}" alt="" width="${b.cover.width}" height="${b.cover.height}" loading="lazy" decoding="async"></a>
        <h3><a href="${read}">${esc(x.title)}</a></h3>
        <p class="wiki-tile-desc">${esc(x.desc)}</p>
        <p class="wiki-book-links"><a href="${read}" aria-label="${esc(t.readBook)}: ${esc(x.title)}">${t.readBook}</a> <a href="${t.booksHome}${id}/" aria-label="${esc(t.aboutBook)}: ${esc(x.title)}">${t.aboutBook}</a></p></li>`;
  }).join('\n');
  return `<section class="wiki-sec" aria-labelledby="wiki-books-h">
    <h2 class="wiki-sec-title" id="wiki-books-h">${esc(t.booksBy(name))} <small>${t.booksN(ids.length)}</small></h2>
    <ul class="wiki-books">
${items}
    </ul></section>`;
}

// Pagina van een schrijver van boeken (scripts/boek-auteurs.js).
function bookAuthorPage(p, list, lang) {
  const t = L[lang];
  const x = p[lang];
  const about = p.articles.map(slug => list.find(a => a.slug === slug)).filter(Boolean);
  const body = `  <header class="product-head surface-spot wiki-home-head wiki-author-head">
    <div class="product-head-inner">
      <p class="pill-label">${t.wiki} · ${t.author}</p>
      <h1>${esc(p.name)}</h1>
      <p class="lead">${esc(x.role)}.</p>
      <p class="wiki-stats">${p.life ? `${p.life} · ` : ''}${t.booksN(p.books.length)}</p>
    </div>
  </header>

  <section class="section wiki-home"><div class="container">
    <div class="wiki-author-bio">
${x.bio.map(b => `      <p>${esc(b)}</p>`).join('\n')}
    </div>
    ${authorBooksHtml(p.name, p.books, lang)}
${about.length ? `    <h2 class="wiki-sec-title wiki-author-h">${t.aboutAuthor}</h2>
    <ul class="wiki-author-about">
${about.map(a => `      <li><a href="${a.url}">${esc(a.title)}</a></li>`).join('\n')}
    </ul>
` : ''}    <p class="wiki-author-src">${t.sources}: ${p.sources.map(([n, u]) => `<a href="${u}" target="_blank" rel="noopener">${esc(n)}</a>`).join(', ')}.</p>
    <p class="wiki-author-back"><a href="${AUTHORS_HOME[lang]}">${t.allAuthors}</a> · <a href="${t.booksHome}">${t.books}</a></p>
  </div></section>`;
  const person = { '@type': 'Person', name: p.fullName || p.name, description: x.role };
  if (p.fullName) person.alternateName = p.name;
  if (p.birth) person.birthDate = p.birth;
  if (p.death) person.deathDate = p.death;
  const same = p.sources.map(r => r[1]).filter(u => /wikipedia\.org/.test(u));
  if (same.length) person.sameAs = same;
  return authorShell(lang, {
    path: `${p.id}/`,
    title: `${p.name} — ${t.author} — OpenAEC Wiki`,
    description: t.bookAuthorDesc(p.name, x.role),
    ogType: 'profile',
    crumbs: [{ name: t.wiki, url: t.home }, { name: t.authors, url: AUTHORS_HOME[lang] }, { name: p.name }],
    body,
    ld: (canonical) => [
      { '@type': 'ProfilePage', '@id': `${canonical}#webpage`, url: canonical, inLanguage: lang, name: p.name,
        isPartOf: { '@id': `${ORIGIN}/#website` }, breadcrumb: { '@id': `${canonical}#breadcrumb` },
        mainEntity: { ...person, '@id': `${canonical}#person`, url: canonical } },
      ldCrumbs(lang, canonical, [{ name: p.name, url: canonical }]),
    ],
  });
}

function authorPage(p, list, lang) {
  const t = L[lang];
  const x = p[lang];
  const c = authorCounts(p.id, list);
  const more = x.more ? ` <a href="${x.more.url}">${esc(x.more.text)}</a>.` : '';
  const body = `  <header class="product-head surface-spot wiki-home-head wiki-author-head">
    <div class="product-head-inner">
      <p class="pill-label">${t.wiki} · ${t.author}</p>
      <h1>${esc(p.name)}</h1>
      <p class="lead">${esc(x.role)}.${more}</p>
      <p class="wiki-stats"><strong>${c.written.length}</strong> ${t.articles(c.written.length).replace(/^\d+ /, '')}</p>
    </div>
  </header>

  <section class="section wiki-home"><div class="container">
    ${portalsHtml(c.written, lang).replace(/<h2 class="wiki-sec-title" id="wiki-portals-h">[^<]*<\/h2>/, `<h2 class="wiki-sec-title" id="wiki-portals-h">${esc(t.articlesBy(p.name))} <small>${t.articles(c.written.length)}</small></h2>`)}
    ${authorBooksHtml(p.name, BOOKS_BY_WIKI_AUTHOR[p.id], lang)}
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
  const bookCards = BOOK_AUTHORS.map(p =>
    `      <li><a class="wiki-author-card" href="${authorUrl(p.id, lang)}"><strong>${esc(p.name)}</strong><span class="wiki-tile-desc">${esc(p[lang].role)}</span><span class="wiki-tile-count">${p.life ? `${p.life} · ` : ''}${t.booksN(p.books.length)}</span></a></li>`).join('\n');
  const body = `  <header class="product-head surface-spot wiki-home-head wiki-author-head">
    <div class="product-head-inner">
      <p class="pill-label">${t.wiki}</p>
      <h1>${t.authorsTitle}</h1>
      <p class="lead">${t.authorsLead}</p>
    </div>
  </header>

  <section class="section wiki-home"><div class="container">
    <h2 class="wiki-sec-title">${t.authorsBook}</h2>
    <ul class="wiki-author-list">
${bookCards}
    </ul>
    <h2 class="wiki-sec-title wiki-author-h">${t.authorsWiki}</h2>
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
  for (const p of BOOK_AUTHORS) {
    f = path.join(dir, p.id, 'index.html');
    fs.mkdirSync(path.dirname(f), { recursive: true });
    writeIfChanged(f, bookAuthorPage(p, list, lang), keepCrlf(f));
  }
}

// ---------------------------------------------------------------------------

const size = (f) => (fs.statSync(f).size / 1024).toFixed(1) + ' KB';
console.log('Wiki-index gebouwd');
console.log(`  NL: ${nlData.count} artikelen (${nl.filter(a => a.source === 'wiki').length} eigen, ${nl.filter(a => a.source === 'bouwwiki').length} van bouw.wiki) → data/wiki-index.json (${size(path.join(ROOT, 'data', 'wiki-index.json'))})`);
console.log(`  EN: ${enData.count} artikelen (${enIndexArticles.filter(a => a.nlOnly).length} alleen in het Nederlands) → data/wiki-index.en.json (${size(path.join(ROOT, 'data', 'wiki-index.en.json'))})`);
console.log(`  Boeken in de zoekindex: ${nlData.books} (NL), ${enData.books} (EN)`);
console.log('  Onderwerpen: ' + nlData.categories.map(c => `${c.name} (${c.count})`).join(', '));
const other = nl.filter(a => !a.placed);
if (other.length) console.log('  LET OP, zonder plek in scripts/wiki-structure.js (Overig): ' + other.map(a => a.rel).join(', '));
console.log('  Auteurs: ' + AUTHORS.map(p => `${p.name} (${countText(authorCounts(p.id, nl), 'nl')})`).join(', '));
console.log(`  Bestanden geschreven of bijgewerkt: ${written}`);
