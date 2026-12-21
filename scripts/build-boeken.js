#!/usr/bin/env node
/**
 * build-boeken.js
 *
 * Bouwt de boekenafdeling van de kennisbank: alle gescande boeken uit de
 * repository OpenAEC-Foundation/open-books, met een lezer op de site zelf.
 *
 * Inputs:
 *   - de bestandslijst van open-books via `gh api` (of, met --offline, de
 *     bewaarde kopie data/open-books-tree.json)
 *   - academy/bibliotheek/index.html en en/academy/bibliotheek/index.html:
 *     titel, auteur, jaar, onderwerp, omschrijving, omslag en "Zie ook" per
 *     boek. Die pagina is de bron, zodat beide lijsten gelijk blijven. Bestaat
 *     ze niet meer, dan komen deze gegevens uit de vorige data/boeken.json.
 *   - kennisbank/index.html en en/kennisbank/index.html: navigatie, footer en
 *     de ?v=-waarden van de gedeelde bestanden
 *
 * Outputs (allemaal gecommit, niet met de hand aanpassen):
 *   - data/open-books-tree.json   bewaarde bestandslijst (pad + grootte)
 *   - data/boeken.json            per boek de gegevens en de pagina's op volgorde
 *   - kennisbank/boeken/index.html              overzicht        (+ en/)
 *   - kennisbank/boeken/<id>/index.html         pagina per boek  (+ en/)
 *   - kennisbank/boeken/lezen/index.html        de lezer         (+ en/)
 *
 * De afbeeldingen zelf staan niet in deze repo. De lezer haalt ze van
 * raw.githubusercontent.com op een vaste commit, zodat een pagina niet breekt
 * als er in open-books iets wordt hernoemd.
 *
 * Draaien:  node scripts/build-boeken.js            (haalt de lijst opnieuw op)
 *           node scripts/build-boeken.js --offline  (gebruikt de bewaarde lijst)
 */

'use strict';

const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..');
const OFFLINE = process.argv.includes('--offline');
const REPO = 'OpenAEC-Foundation/open-books';
const ORIGIN = 'https://open-aec.com';
const TREE_FILE = path.join(ROOT, 'data', 'open-books-tree.json');
const DATA_FILE = path.join(ROOT, 'data', 'boeken.json');
// Niet de markering van build-kennisbank.js gebruiken: dat script ruimt mappen
// in kennisbank/ op die zijn eigen markering dragen en die het niet kent.
const MARK = '<!-- gegenereerd door scripts/build-boeken.js; niet met de hand aanpassen -->';
const ASSET_V = '20261221';           // ?v= van shared/boeken.css en shared/boeken-lezer.js
const IMAGE_EXT = /\.(png|jpe?g|gif|webp)$/i;

// Mappen in open-books die geen boek zijn.
const SKIP_FOLDERS = new Set(['.github', '.idea', 'PR', 'Python']);

// Losse afbeeldingen in een boekmap die geen pagina van het boek zijn.
const EXCLUDE = {
  'vandepitte-2': { '2_00.jpg': 'schermafdruk van een inhoudsopgave op een website, geen scan' },
  'vandepitte-3': {
    '3_00.jpg': 'schermafdruk van een inhoudsopgave op een website, geen scan',
    '].jpg': 'losse pagina met een ongeldige naam; hoort niet in de paginavolgorde',
  },
};

// Taal van het boek zelf (standaard Nederlands).
const BOOK_LANG = { entstehung: 'de' };

// Extra verwijzingen die niet op de bibliotheekpagina staan.
const EXTRA_RELATED = {
  'vandepitte-1': [{
    nl: { href: '/kennisbank/#berekening-van-constructies', label: 'Uitgewerkte pagina\'s in de kennisbank' },
    en: { href: '/en/kennisbank/#berekening-van-constructies', label: 'Transcribed pages in the knowledge base' },
  }],
};

const TXT = {
  nl: {
    lang: 'nl', locale: 'nl_NL', prefix: '',
    wiki: 'Wiki', kb: 'Kennisbank', books: 'Boeken', crumbs: 'Kruimelpad',
    // Zelfde label als in de wikibalk van de artikelen (scripts/build-wiki-index.js).
    nlBadge: 'Nederlandse bouwkennis',
    nlNote: 'Deze kennis gaat uit van de Nederlandse bouwpraktijk, regelgeving en normen (Bbl, NEN, Eurocodes met Nederlandse bijlage).',
    searchWiki: 'Zoek in de wiki',
    badge: 'Nederlandse bouwkennis',
    indexTitle: 'Boeken — oude bouwkundige boeken online lezen | OpenAEC Kennisbank',
    indexDesc: n => `${n} gescande boeken over beton, staal, hout, mechanica en architectuur. Gratis online te lezen, met een eigen link voor elke pagina.`,
    indexPill: 'Kennisbank · Boeken',
    indexH1: 'Boe<span class="accent">ken</span>',
    indexLead: (n, p) => `${n} oude boeken over bouwen en rekenen, gescand door OpenBooks. Samen ${p} pagina's, direct te lezen op deze site.`,
    indexIntro: 'Oude voorschriften voor beton, handboeken over staal en hout, de reeks van Wattjes en klassieke architectuur. Open een boek in de lezer, blader erdoorheen en deel de link van de pagina die je nodig hebt. De boeken staan ook in de <a href="/academy/bibliotheek/">bibliotheek van de Academy</a>; de scans komen van <a href="/open-books/">OpenBooks</a>.',
    notice: '<strong>Vrij te gebruiken:</strong> we plaatsen alleen boeken die, voor zover na te gaan, vrij zijn van auteursrechten. Klopt dat niet voor een boek? Meld het via <a href="mailto:info@open-aec.com">info@open-aec.com</a>, dan halen we het direct weg.',
    searchPh: 'Zoek op titel, auteur of jaar', searchLabel: 'Zoek in de boeken',
    all: 'Alles', countTpl: '{n} van {t} boeken', empty: 'Geen boek gevonden. Probeer een ander woord.',
    pages: n => `${fmt(n, 'nl')} pagina's`,
    read: 'Lezen', about: 'Over dit boek', readThis: 'Lees dit boek', resume: 'Verder lezen op pagina {p}',
    continueTitle: 'Verder lezen', github: 'Scans op GitHub', pageWord: 'pagina',
    coverAlt: t => `Scan uit ${t}`,
    author: 'Auteur', year: 'Jaar', subject: 'Onderwerp', size: 'Omvang', source: 'Bron', language: 'Taal',
    sourceText: 'Gescand door <a href="/open-books/">OpenBooks</a>',
    langNames: { nl: 'Nederlands', de: 'Duits' },
    bookTitle: (t, by) => `${t}${by ? ' — ' + by : ''} | OpenAEC Boeken`,
    bookDesc: (b, t) => `${t.title}${t.by ? ' (' + t.by + ')' : ''}: ${t.desc} ${fmt(b.pages, 'nl')} gescande pagina's, gratis online te lezen.`,
    goto: 'Ga naar pagina', open: 'Open', seeAlso: 'Zie ook', moreIn: g => `Meer in ${g}`,
    backToBooks: '← Alle boeken', backShort: 'Boeken',
    readerTitle: 'Boeken lezen — lezer | OpenAEC Kennisbank',
    readerDesc: 'Lezer voor de gescande boeken van OpenBooks: bladeren, zoomen, twee pagina\'s naast elkaar en een eigen link per pagina.',
    readerH1: 'Boeken lezen',
    noscript: 'De lezer heeft JavaScript nodig. Bekijk het <a href="/kennisbank/boeken/">overzicht van de boeken</a> of de scans op <a href="https://github.com/OpenAEC-Foundation/open-books">GitHub</a>.',
    ui: {
      view: 'Weergave', fitP: 'Hele pagina in beeld', fitW: 'Passend op breedte', fitH: 'Passend op hoogte', zoomOut: 'Uitzoomen', zoomIn: 'Inzoomen',
      spread: 'Twee pagina\'s naast elkaar', overview: 'Overzicht van alle pagina\'s', full: 'Volledig scherm',
      download: 'Deze scan downloaden', folder: 'Map op GitHub', info: 'Over dit boek',
      prev: 'Vorige pagina', next: 'Volgende pagina', page: 'Pagina', pageNav: 'Bladeren', slider: 'Schuif naar pagina',
      close: 'Overzicht sluiten', thumbs: 'Miniaturen tonen',
    },
  },
  en: {
    lang: 'en', locale: 'en_US', prefix: '/en',
    wiki: 'Wiki', kb: 'Knowledge base', books: 'Books', crumbs: 'Breadcrumb',
    nlBadge: 'Dutch building knowledge',
    nlNote: 'This knowledge is based on Dutch building practice, regulations and standards (Bbl, NEN, Eurocodes with the Dutch national annex). It may not apply in other countries.',
    searchWiki: 'Search the wiki',
    badge: 'Dutch building knowledge',
    indexTitle: 'Books — read old Dutch building books online | OpenAEC Knowledge base',
    indexDesc: n => `${n} scanned books on concrete, steel, timber, mechanics and architecture. Free to read online, with a link of its own for every page.`,
    indexPill: 'Knowledge base · Books',
    indexH1: 'Boo<span class="accent">ks</span>',
    indexLead: (n, p) => `${n} old books on building and structural design, scanned by OpenBooks. ${p} pages in total, readable right on this site.`,
    indexIntro: 'Old concrete codes, handbooks on steel and timber, the Wattjes series and classical architecture. Open a book in the reader, leaf through it and share the link of the page you need. Most books are in Dutch. They are also listed in the <a href="/en/academy/bibliotheek/">Academy library</a>; the scans come from <a href="/en/open-books/">OpenBooks</a>.',
    notice: '<strong>Free to use:</strong> we only publish books that, as far as we can tell, are free of copyright. Is that wrong for a book? Tell us at <a href="mailto:info@open-aec.com">info@open-aec.com</a> and we will take it down right away.',
    searchPh: 'Search by title, author or year', searchLabel: 'Search the books',
    all: 'All', countTpl: '{n} of {t} books', empty: 'No book found. Try another word.',
    pages: n => `${fmt(n, 'en')} pages`,
    read: 'Read', about: 'About this book', readThis: 'Read this book', resume: 'Continue on page {p}',
    continueTitle: 'Continue reading', github: 'Scans on GitHub', pageWord: 'page',
    coverAlt: t => `Scan from ${t}`,
    author: 'Author', year: 'Year', subject: 'Subject', size: 'Length', source: 'Source', language: 'Language',
    sourceText: 'Scanned by <a href="/en/open-books/">OpenBooks</a>',
    langNames: { nl: 'Dutch', de: 'German' },
    bookTitle: (t, by) => `${t}${by ? ' — ' + by : ''} | OpenAEC Books`,
    bookDesc: (b, t) => `${t.title}${t.by ? ' (' + t.by + ')' : ''}: ${t.desc} ${fmt(b.pages, 'en')} scanned pages, free to read online.`,
    goto: 'Go to page', open: 'Open', seeAlso: 'See also', moreIn: g => `More in ${g}`,
    backToBooks: '← All books', backShort: 'Books',
    readerTitle: 'Read books — reader | OpenAEC Knowledge base',
    readerDesc: 'Reader for the scanned books of OpenBooks: turn pages, zoom, two pages side by side and a link of its own for every page.',
    readerH1: 'Read books',
    noscript: 'The reader needs JavaScript. See the <a href="/en/kennisbank/boeken/">list of books</a> or the scans on <a href="https://github.com/OpenAEC-Foundation/open-books">GitHub</a>.',
    ui: {
      view: 'View', fitP: 'Fit whole page', fitW: 'Fit to width', fitH: 'Fit to height', zoomOut: 'Zoom out', zoomIn: 'Zoom in',
      spread: 'Two pages side by side', overview: 'Overview of all pages', full: 'Full screen',
      download: 'Download this scan', folder: 'Folder on GitHub', info: 'About this book',
      prev: 'Previous page', next: 'Next page', page: 'Page', pageNav: 'Turn pages', slider: 'Slide to page',
      close: 'Close overview', thumbs: 'Show thumbnails',
    },
  },
};

// ---------- hulpjes ----------

function fmt(n, lang) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, lang === 'nl' ? '.' : ','); }
function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function unesc(s) {
  return String(s).replace(/<[^>]+>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"')
    .replace(/&#0?39;|&apos;/g, "'").replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').trim();
}
function encPath(p) { return p.split('/').map(encodeURIComponent).join('/'); }
function read(rel) { return fs.readFileSync(path.join(ROOT, rel), 'utf8').replace(/\r\n?/g, '\n'); }
function exists(rel) { return fs.existsSync(path.join(ROOT, rel)); }
function write(rel, content) {
  const file = path.join(ROOT, rel);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  if (fs.existsSync(file) && fs.readFileSync(file, 'utf8') === content) return false;
  fs.writeFileSync(file, content);
  return true;
}
function gh(args) {
  return execFileSync('gh', ['api', ...args], { encoding: 'utf8', maxBuffer: 256 * 1024 * 1024 });
}

// Natuurlijke volgorde: cijferreeksen tellen als getal ("p9" voor "p10"), en
// "001" komt voor "001b". De extensie doet niet mee.
function naturalCompare(a, b) {
  const ta = a.replace(/\.[^.]+$/, '').match(/\d+|\D+/g) || [];
  const tb = b.replace(/\.[^.]+$/, '').match(/\d+|\D+/g) || [];
  for (let i = 0; i < Math.min(ta.length, tb.length); i++) {
    const x = ta[i], y = tb[i];
    const nx = /^\d/.test(x), ny = /^\d/.test(y);
    if (nx && ny) {
      const d = Number(x) - Number(y);
      if (d) return d;
      if (x.length !== y.length) return y.length - x.length;   // "001" voor "1"
    } else if (nx !== ny) {
      return nx ? -1 : 1;                                       // cijfers voor letters
    } else {
      const c = x.toLowerCase() < y.toLowerCase() ? -1 : x.toLowerCase() > y.toLowerCase() ? 1 : 0;
      if (c) return c;
    }
  }
  return ta.length - tb.length || (a < b ? -1 : a > b ? 1 : 0);
}

// ---------- 1. bestandslijst van open-books ----------

function loadTree() {
  if (OFFLINE) {
    if (!fs.existsSync(TREE_FILE)) throw new Error('--offline: data/open-books-tree.json ontbreekt; draai eerst zonder --offline');
    return JSON.parse(fs.readFileSync(TREE_FILE, 'utf8'));
  }
  const commit = JSON.parse(gh([`repos/${REPO}/commits/HEAD`]));
  const tree = JSON.parse(gh([`repos/${REPO}/git/trees/${commit.sha}?recursive=1`]));
  if (tree.truncated) throw new Error('GitHub gaf een afgekapte bestandslijst terug; de boeken zouden onvolledig zijn');
  const out = {
    repo: REPO,
    sha: commit.sha,
    date: commit.commit.committer.date,
    files: tree.tree.filter(e => e.type === 'blob').map(e => [e.path, e.size]),
  };
  const json = '{\n' +
    `  "repo": ${JSON.stringify(out.repo)},\n  "sha": ${JSON.stringify(out.sha)},\n  "date": ${JSON.stringify(out.date)},\n` +
    '  "files": [\n' + out.files.map(f => '    ' + JSON.stringify(f)).join(',\n') + '\n  ]\n}\n';
  write('data/open-books-tree.json', json);
  return out;
}

// ---------- 2. gegevens per boek van de bibliotheekpagina ----------

function parseLibrary(rel) {
  const html = read(rel);
  const groups = [];
  const books = [];
  const groupRe = /<section class="bi-group" data-group="([^"]+)"[^>]*>\s*<h2[^>]*>([\s\S]*?)<\/h2>\s*(?:<p class="bi-group-intro">([\s\S]*?)<\/p>)?([\s\S]*?)<\/section>/g;
  for (const g of html.matchAll(groupRe)) {
    groups.push({ id: g[1], title: unesc(g[2]), intro: g[3] ? g[3].trim() : '' });
    for (const a of g[4].matchAll(/<article class="[^"]*bi-book[^"]*"[^>]*>([\s\S]*?)<\/article>/g)) {
      const body = a[1];
      const cover = body.match(/<img src="(\/academy\/bibliotheek\/omslag\/([a-z0-9-]+)\.jpg)"[^>]*\swidth="(\d+)" height="(\d+)"/);
      const title = body.match(/<h3>([\s\S]*?)<\/h3>/);
      const by = body.match(/<p class="bi-by">([\s\S]*?)<\/p>/);
      const desc = body.match(/<p>([\s\S]*?)<\/p>/);
      const folder = body.match(/open-books\/tree\/[^/"]+\/([^"]+)"/);
      const scans = body.match(/<span class="ac-tag">([\d.,]+) scans<\/span>/);
      if (!cover || !title || !folder) throw new Error(`${rel}: een boek zonder omslag, titel of GitHub-map (${title ? unesc(title[1]) : '?'})`);
      const relP = body.match(/<p class="bi-rel">([\s\S]*?)<\/p>/);
      const related = relP ? [...relP[1].matchAll(/<a href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/g)].map(m => ({ href: m[1], label: unesc(m[2]) })) : [];
      const byText = by ? unesc(by[1]) : '';
      const parts = byText.split(' · ');
      const year = parts.length > 1 && /\d{4}/.test(parts[parts.length - 1]) ? parts.pop() : '';
      books.push({
        id: cover[2], group: g[1], folder: decodeURIComponent(folder[1]),
        cover: { src: cover[1], width: Number(cover[3]), height: Number(cover[4]) },
        scans: scans ? Number(scans[1].replace(/[.,]/g, '')) : null,
        text: { title: unesc(title[1]), author: parts.join(' · '), year, by: byText, desc: desc ? unesc(desc[1]) : '', related },
      });
    }
  }
  if (!books.length) throw new Error(`${rel}: geen boeken gevonden; is de opmaak van de bibliotheekpagina veranderd?`);
  return { groups, books };
}

function loadMeta() {
  const NL = 'academy/bibliotheek/index.html', EN = 'en/academy/bibliotheek/index.html';
  if (!exists(NL) || !exists(EN)) {
    if (!fs.existsSync(DATA_FILE)) throw new Error('academy/bibliotheek/ ontbreekt en er is geen eerdere data/boeken.json om de boekgegevens uit te halen');
    console.log('  bibliotheekpagina niet gevonden: boekgegevens uit de bestaande data/boeken.json');
    const old = JSON.parse(fs.readFileSync(DATA_FILE, 'utf8'));
    return { groups: old.groups, books: old.books.map(b => ({ id: b.id, group: b.group, folder: b.folder, cover: b.cover, scans: null, nl: b.nl, en: b.en })) };
  }
  const nl = parseLibrary(NL), en = parseLibrary(EN);
  const enBooks = new Map(en.books.map(b => [b.id, b]));
  const enGroups = new Map(en.groups.map(g => [g.id, g]));
  return {
    groups: nl.groups.map(g => {
      const e = enGroups.get(g.id);
      if (!e) throw new Error(`groep ${g.id} ontbreekt op de Engelse bibliotheekpagina`);
      return { id: g.id, nl: { title: g.title, intro: g.intro }, en: { title: e.title, intro: e.intro } };
    }),
    books: nl.books.map(b => {
      const e = enBooks.get(b.id);
      if (!e) throw new Error(`boek ${b.id} ontbreekt op de Engelse bibliotheekpagina`);
      if (e.folder !== b.folder) throw new Error(`boek ${b.id}: de GitHub-map verschilt tussen de Nederlandse en Engelse bibliotheekpagina`);
      return { id: b.id, group: b.group, folder: b.folder, cover: b.cover, scans: b.scans, nl: b.text, en: e.text };
    }),
  };
}

// ---------- 3. boeken samenstellen ----------

function buildData() {
  const tree = loadTree();
  const meta = loadMeta();
  const byFolder = new Map();
  for (const [p, size] of tree.files) {
    const i = p.indexOf('/');
    if (i < 0) continue;                                  // los bestand in de hoofdmap (openingsbeeld, pdf, script)
    const folder = p.slice(0, i), name = p.slice(i + 1);
    if (SKIP_FOLDERS.has(folder) || name.includes('/') || !IMAGE_EXT.test(name)) continue;
    if (!byFolder.has(folder)) byFolder.set(folder, []);
    byFolder.get(folder).push({ name, size });
  }
  const known = new Set(meta.books.map(b => b.folder));
  const unknown = [...byFolder.keys()].filter(f => !known.has(f));
  if (unknown.length) console.warn(`  LET OP: mappen in open-books zonder boek op de bibliotheekpagina (overgeslagen): ${unknown.join(' | ')}`);

  const warnings = [];
  const books = meta.books.map(m => {
    const all = byFolder.get(m.folder);
    if (!all) throw new Error(`boek ${m.id}: map "${m.folder}" bestaat niet in open-books op ${tree.sha.slice(0, 7)}`);
    const skip = EXCLUDE[m.id] || {};
    const used = all.filter(f => !skip[f.name]).sort((a, b) => naturalCompare(a.name, b.name));
    const excluded = all.filter(f => skip[f.name]).map(f => ({ file: f.name, reason: skip[f.name] }));
    for (const name of Object.keys(skip)) if (!all.some(f => f.name === name)) warnings.push(`${m.id}: uit te sluiten bestand "${name}" bestaat niet meer`);
    if (m.scans != null && m.scans !== all.length) warnings.push(`${m.id}: de bibliotheekpagina noemt ${m.scans} scans, de map telt er ${all.length}`);
    for (const lang of ['nl', 'en']) {
      for (const x of (EXTRA_RELATED[m.id] || [])) if (!m[lang].related.some(r => r.href === x[lang].href)) m[lang].related.push(x[lang]);
      for (const r of m[lang].related) {
        if (!r.href.startsWith('/')) continue;
        const target = r.href.replace(/#.*$/, '').replace(/^\//, '');
        if (!exists(target + (target === '' || target.endsWith('/') ? 'index.html' : ''))) warnings.push(`${m.id}: verwijzing ${r.href} bestaat niet`);
      }
    }
    return {
      id: m.id, group: m.group, lang: BOOK_LANG[m.id] || 'nl', folder: m.folder, cover: m.cover,
      pages: used.length, bytes: used.reduce((s, f) => s + f.size, 0),
      nl: m.nl, en: m.en,
      ...(excluded.length ? { excluded } : {}),
      files: used.map(f => f.name),
    };
  });
  const ids = new Set();
  for (const b of books) {
    if (ids.has(b.id) || b.id === 'lezen') throw new Error(`boek-id "${b.id}" is dubbel of gereserveerd`);
    ids.add(b.id);
  }
  warnings.forEach(w => console.warn('  LET OP: ' + w));
  return {
    _: 'Gegenereerd door scripts/build-boeken.js. Adres van een pagina: raw + "/" + folder + "/" + bestand uit files, elk deel URL-gecodeerd.',
    repo: REPO, sha: tree.sha, date: tree.date,
    raw: `https://raw.githubusercontent.com/${REPO}/${tree.sha}`,
    totalPages: books.reduce((s, b) => s + b.pages, 0),
    groups: meta.groups,
    books,
  };
}

function writeData(data) {
  // Eén boek per blok, de bestandsnamen op één regel: leesbare diffs zonder
  // dat het bestand onnodig groot wordt.
  const head = { ...data }; delete head.books;
  let json = JSON.stringify(head, null, 2).replace(/\n}$/, ',\n  "books": [\n');
  json += data.books.map(b => {
    const rest = { ...b }; delete rest.files;
    return '    ' + JSON.stringify(rest).replace(/}$/, '') + ',\n      "files": ' + JSON.stringify(b.files) + '}';
  }).join(',\n');
  json += '\n  ]\n}\n';
  JSON.parse(json);
  return write('data/boeken.json', json);
}

// ---------- 4. pagina's ----------

function chrome(lang) {
  const tpl = read(lang === 'nl' ? 'kennisbank/index.html' : 'en/kennisbank/index.html');
  const pick = (re, what) => { const m = tpl.match(re); if (!m) throw new Error(`kennisbank-pagina (${lang}): ${what} niet gevonden`); return m[0]; };
  const v = name => { const m = tpl.match(new RegExp(name.replace(/[.]/g, '\\.') + '\\?v=([0-9a-z]+)')); if (!m) throw new Error(`kennisbank-pagina (${lang}): versie van ${name} niet gevonden`); return m[1]; };
  const analytics = read('shared/nav.js').match(/analytics\.js\?v=(\d+)/);
  return {
    nav: pick(/<div id="shared-nav"><!-- nav:start -->[\s\S]*?<!-- nav:end --><\/div>/, 'navigatie'),
    footer: pick(/<div id="shared-footer"><!-- footer:start -->[\s\S]*?<!-- footer:end --><\/div>/, 'footer'),
    v: { style: v('style.css'), nav: v('nav.js'), feedback: v('feedback.js'), wikiCss: v('wiki.css'), wikiJs: v('wiki.js'), i18n: v('i18n.js'), analytics: analytics ? analytics[1] : ASSET_V },
  };
}

function ld(obj) { return '  <script type="application/ld+json">\n' + JSON.stringify(obj, null, 2).replace(/</g, '\\u003c').replace(/^/gm, '  ') + '\n  </script>'; }

function head({ t, c, title, desc, rel, robots, extraLd, wiki = true }) {
  const nlUrl = `${ORIGIN}/${rel}`, enUrl = `${ORIGIN}/en/${rel}`, self = t.lang === 'nl' ? nlUrl : enUrl;
  return `<!DOCTYPE html>
<html lang="${t.lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${esc(title)}</title>
  <meta name="description" content="${esc(desc)}">
  <link rel="canonical" href="${self}">
  <link rel="alternate" hreflang="nl" href="${nlUrl}">
  <link rel="alternate" hreflang="en" href="${enUrl}">
  <link rel="alternate" hreflang="x-default" href="${enUrl}">
${robots ? `  <meta name="robots" content="${robots}">\n` : ''}${t.lang === 'en' ? '  <meta name="i18n-static" content="en">\n' : ''}  ${MARK}

  <!-- Open Graph -->
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="OpenAEC Foundation">
  <meta property="og:title" content="${esc(title)}">
  <meta property="og:description" content="${esc(desc)}">
  <meta property="og:url" content="${self}">
  <meta property="og:locale" content="${t.locale}">

  <!-- Twitter -->
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="${esc(title)}">
  <meta name="twitter:description" content="${esc(desc)}">

  <!-- AI / LLM discoverability -->
  <link rel="alternate" type="text/plain" href="/llms.txt" title="LLM-friendly site overview">
  <link rel="alternate" type="application/json" href="/api/tools.json" title="Machine-readable tools catalog">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/svg+xml" href="/shared/assets/logo/openaec-symbol-v2-transparent.svg">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="stylesheet" href="/shared/style.css?v=${c.v.style}">
${wiki ? `  <link rel="stylesheet" href="/shared/wiki.css?v=${c.v.wikiCss}">\n` : ''}  <link rel="stylesheet" href="/shared/boeken.css?v=${ASSET_V}">
${extraLd ? ld(extraLd) + '\n' : ''}</head>`;
}

// De taalknoppen in de overgenomen navigatie wijzen naar de kennisbank zelf.
function navFor(c, rel) {
  return c.nav
    .replace(/(<a class="lang-btn[^"]*" data-lang="nl" href=")[^"]*"/, `$1/${rel}"`)
    .replace(/(<a class="lang-btn[^"]*" data-lang="en" href=")[^"]*"/, `$1/en/${rel}"`);
}

function wikiBar(t, c, crumbs, badge = true) {
  const p = t.prefix;
  const items = [`<li><a href="${p}/wiki/">${t.wiki}</a></li>`]
    .concat(crumbs.map((x, i) => i === crumbs.length - 1 ? `<li aria-current="page">${esc(x.label)}</li>` : `<li><a href="${x.href}">${esc(x.label)}</a></li>`));
  return `  <!-- wiki-chrome:start -->
  <div class="wiki-bar" data-wiki-lang="${t.lang}" data-wiki-index="/data/wiki-index${t.lang === 'en' ? '.en' : ''}.json">
    <div class="wiki-bar-inner">
      <nav class="wiki-crumbs" aria-label="${t.crumbs}"><ol>${items.join('')}</ol></nav>${badge ? `
      <span class="nl-kennis" title="${esc(t.nlNote)}">${t.nlBadge}</span>` : ''}
      <form class="wiki-search" role="search" action="${p}/wiki/" method="get">
        <label class="wiki-sr" for="wiki-q">${t.searchWiki}</label>
        <input id="wiki-q" class="wiki-q" name="q" type="search" placeholder="${t.searchWiki}" autocomplete="off" spellcheck="false">
      </form>
    </div>
  </div>
  <script src="/shared/wiki.js?v=${c.v.wikiJs}" defer></script>
  <!-- wiki-chrome:end -->`;
}

function shell({ t, c, rel, headHtml, main, scripts = '' }) {
  return `${headHtml}
<body>
    ${navFor(c, rel)}
<script src="/shared/nav.js?v=${c.v.nav}"></script>
<script src="/shared/feedback.js?v=${c.v.feedback}" defer></script>

  <main id="main">

${main}

  </main>

  ${c.footer}
${scripts}  <script src="/shared/i18n.js?v=${c.v.i18n}"></script>
</body>
</html>
`;
}

function breadcrumbLd(items) {
  return {
    '@type': 'BreadcrumbList',
    itemListElement: items.map((x, i) => ({ '@type': 'ListItem', position: i + 1, name: x.name, item: x.url })),
  };
}

const PUBLISHER = { '@type': 'Organization', name: 'OpenAEC Foundation', url: ORIGIN + '/' };

function bookLd(b, t, url) {
  const x = b[t.lang];
  const o = {
    '@type': 'Book', '@id': url + '#book', name: x.title, url,
    inLanguage: b.lang, numberOfPages: b.pages, bookFormat: 'https://schema.org/EBook', isAccessibleForFree: true,
    image: ORIGIN + b.cover.src, description: x.desc,
  };
  if (x.author && !/onbekend|unknown/i.test(x.author)) o.author = { '@type': b.group === 'normen' ? 'Organization' : 'Person', name: x.author };
  if (/^\d{4}$/.test(x.year)) o.datePublished = x.year;
  return o;
}

function readerUrl(t, id) { return `${t.prefix}/kennisbank/boeken/lezen/?boek=${id}`; }
function bookUrl(t, id) { return `${t.prefix}/kennisbank/boeken/${id}/`; }
function githubFolder(b) { return `https://github.com/${REPO}/tree/main/${encPath(b.folder)}`; }

function indexPage(data, lang, c) {
  const t = TXT[lang], rel = 'kennisbank/boeken/';
  const url = `${ORIGIN}${t.prefix}/${rel}`;
  const n = data.books.length;
  const desc = t.indexDesc(n);
  const group = id => data.groups.find(g => g.id === id);
  const card = b => {
    const x = b[lang];
    const search = [b.nl.title, b.nl.desc, b.nl.by, b.en.title, b.en.desc, group(b.group).nl.title, group(b.group).en.title].join(' ').toLowerCase();
    return `          <article class="card-lift bk-book" data-book="${b.id}" data-group="${b.group}" data-search="${esc(search)}">
            <a class="bk-cover" href="${bookUrl(t, b.id)}" tabindex="-1" aria-hidden="true"><img src="${b.cover.src}" alt="${esc(t.coverAlt(x.title))}" width="${b.cover.width}" height="${b.cover.height}" loading="lazy" decoding="async"></a>
            <div class="bk-meta"><span class="bk-tag">${t.pages(b.pages)}</span>${x.year ? `<span class="bk-tag">${esc(x.year)}</span>` : ''}</div>
            <h3><a href="${bookUrl(t, b.id)}">${esc(x.title)}</a></h3>
            <p class="bk-by">${esc(x.author)}</p>
            <p>${esc(x.desc)}</p>
            <div class="bk-links"><a class="btn btn-primary btn-sm" href="${readerUrl(t, b.id)}" data-read="${b.id}">${t.read}</a><a class="btn btn-secondary btn-sm" href="${bookUrl(t, b.id)}">${t.about}</a></div>
          </article>`;
  };
  const groups = data.groups.map(g => {
    const books = data.books.filter(b => b.group === g.id);
    return `        <section class="bk-group" id="bk-${g.id}" data-group="${g.id}" aria-labelledby="bk-h-${g.id}">
          <h2 id="bk-h-${g.id}">${esc(g[lang].title)} <small>${books.length}</small></h2>
${g[lang].intro ? `          <p class="bk-group-intro">${g[lang].intro}</p>\n` : ''}          <div class="bk-books">
${books.map(card).join('\n')}
          </div>
        </section>`;
  }).join('\n\n');
  const ldObj = {
    '@context': 'https://schema.org',
    '@graph': [
      {
        '@type': 'CollectionPage', '@id': url + '#collection', name: lang === 'nl' ? 'OpenAEC Kennisbank — Boeken' : 'OpenAEC Knowledge base — Books',
        description: desc, inLanguage: lang, url, publisher: PUBLISHER,
        mainEntity: {
          '@type': 'ItemList', numberOfItems: n,
          itemListElement: data.books.map((b, i) => ({ '@type': 'ListItem', position: i + 1, url: `${ORIGIN}${bookUrl(t, b.id)}`, name: b[lang].title })),
        },
      },
      breadcrumbLd([
        { name: 'Home', url: `${ORIGIN}${t.prefix}/` },
        { name: t.kb, url: `${ORIGIN}${t.prefix}/kennisbank/` },
        { name: t.books, url },
      ]),
    ],
  };
  const main = `${wikiBar(t, c, [{ href: `${t.prefix}/kennisbank/`, label: t.kb }, { label: t.books }])}

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label">${t.indexPill}</p>
      <h1>${t.indexH1}</h1>
      <p class="bk-badge"><span class="bk-flag" aria-hidden="true"></span>${t.badge}</p>
      <p class="lead">${t.indexLead(n, fmt(data.totalPages, lang))}</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="bk-wrap">
      <p>${t.indexIntro}</p>
      <p class="bk-notice">${t.notice}</p>
      <div class="bk-continue" id="bk-continue" hidden>
        <h2>${t.continueTitle}</h2>
        <div class="bk-continue-list" id="bk-continue-list"></div>
      </div>
      <div class="bk-filter" role="search" hidden>
        <input id="bk-q" type="search" placeholder="${t.searchPh}" aria-label="${t.searchLabel}" autocomplete="off">
        <button type="button" data-group="all" aria-pressed="true">${t.all}</button>
${data.groups.map(g => `        <button type="button" data-group="${g.id}" aria-pressed="false">${esc(g[lang].title)}</button>`).join('\n')}
      </div>
      <p class="bk-count" id="bk-count" aria-live="polite"></p>
      <p class="bk-empty" id="bk-empty">${t.empty}</p>

${groups}
    </div>
  </div></section>`;
  const scripts = `  <script>
  (function () {
    var T = ${JSON.stringify({ count: t.countTpl, page: t.pageWord })};
    var q = document.getElementById('bk-q');
    var filter = document.querySelector('.bk-filter');
    var btns = Array.prototype.slice.call(filter.querySelectorAll('button'));
    var books = Array.prototype.slice.call(document.querySelectorAll('.bk-book'));
    var groups = Array.prototype.slice.call(document.querySelectorAll('.bk-group'));
    var count = document.getElementById('bk-count');
    var empty = document.getElementById('bk-empty');
    var group = 'all';
    function norm(s) { return s.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase(); }
    function apply() {
      var words = norm(q.value).split(/\\s+/).filter(Boolean);
      var shown = 0;
      books.forEach(function (b) {
        var hay = norm(b.getAttribute('data-search'));
        var ok = (group === 'all' || b.getAttribute('data-group') === group) && words.every(function (w) { return hay.indexOf(w) !== -1; });
        b.hidden = !ok; if (ok) shown++;
      });
      groups.forEach(function (g) { g.hidden = !g.querySelector('.bk-book:not([hidden])'); });
      count.textContent = T.count.replace('{n}', shown).replace('{t}', books.length);
      empty.style.display = shown ? 'none' : 'block';
    }
    btns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        group = btn.getAttribute('data-group');
        btns.forEach(function (x) { x.setAttribute('aria-pressed', x === btn ? 'true' : 'false'); });
        apply();
      });
    });
    q.addEventListener('input', apply);
    filter.hidden = false;
    apply();

    // Verder lezen: de lezer bewaart per boek de laatste pagina in localStorage.
    var pos = {};
    try { pos = JSON.parse(localStorage.getItem('openaec-boeken-positie') || '{}') || {}; } catch (e) {}
    var found = [];
    books.forEach(function (b) {
      var id = b.getAttribute('data-book'), p = pos[id] && pos[id].p;
      if (!(p > 1)) return;
      var read = b.querySelector('[data-read]');
      var href = read.getAttribute('href') + '&p=' + p;
      read.setAttribute('href', href);
      found.push({ t: pos[id].t || 0, href: href, title: b.querySelector('h3').textContent, p: p });
    });
    found.sort(function (a, b) { return b.t - a.t; });
    var list = document.getElementById('bk-continue-list');
    found.slice(0, 4).forEach(function (f) {
      var a = document.createElement('a');
      a.className = 'bk-continue-item';
      a.href = f.href;
      var strong = document.createElement('strong');
      strong.textContent = f.title;
      var span = document.createElement('span');
      span.textContent = T.page + ' ' + f.p;
      a.appendChild(strong); a.appendChild(span);
      list.appendChild(a);
    });
    if (found.length) document.getElementById('bk-continue').hidden = false;
  })();
  </script>
`;
  return shell({ t, c, rel, headHtml: head({ t, c, title: t.indexTitle, desc, rel, extraLd: ldObj }), main, scripts });
}

function bookPage(data, b, lang, c) {
  const t = TXT[lang], x = b[lang], rel = `kennisbank/boeken/${b.id}/`;
  const url = `${ORIGIN}${t.prefix}/${rel}`;
  const g = data.groups.find(g => g.id === b.group)[lang];
  const title = t.bookTitle(x.title, x.by);
  const desc = t.bookDesc(b, x);
  const others = data.books.filter(o => o.group === b.group && o.id !== b.id);
  const ldObj = {
    '@context': 'https://schema.org',
    '@graph': [
      Object.assign(bookLd(b, t, url), {
        publisher: PUBLISHER,
        potentialAction: { '@type': 'ReadAction', target: `${ORIGIN}${readerUrl(t, b.id)}` },
      }),
      breadcrumbLd([
        { name: 'Home', url: `${ORIGIN}${t.prefix}/` },
        { name: t.kb, url: `${ORIGIN}${t.prefix}/kennisbank/` },
        { name: t.books, url: `${ORIGIN}${t.prefix}/kennisbank/boeken/` },
        { name: x.title, url },
      ]),
    ],
  };
  const rows = [
    [t.author, esc(x.author)],
    ...(x.year ? [[t.year, esc(x.year)]] : []),
    [t.subject, `<a href="${t.prefix}/kennisbank/boeken/#bk-${b.group}">${esc(g.title)}</a>`],
    [t.size, t.pages(b.pages)],
    [t.language, t.langNames[b.lang] || b.lang],
    [t.source, t.sourceText],
  ];
  const main = `${wikiBar(t, c, [{ href: `${t.prefix}/kennisbank/`, label: t.kb }, { href: `${t.prefix}/kennisbank/boeken/`, label: t.books }, { label: x.title }], b.lang === 'nl')}

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label">${t.indexPill}</p>
      <h1>${esc(x.title)}</h1>
      <p class="lead">${esc(x.by)}</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="bk-wrap bk-detail" data-book="${b.id}">
      <p><a href="${t.prefix}/kennisbank/boeken/">${t.backToBooks}</a></p>
      <div class="bk-detail-grid">
        <a class="bk-detail-cover" href="${readerUrl(t, b.id)}" aria-label="${esc(t.readThis)}: ${esc(x.title)}"><img src="${b.cover.src}" alt="${esc(t.coverAlt(x.title))}" width="${b.cover.width}" height="${b.cover.height}" decoding="async"></a>
        <div>
          <p class="bk-detail-desc">${esc(x.desc)}</p>
          <dl class="bk-facts">
${rows.map(r => `            <div><dt>${r[0]}</dt><dd>${r[1]}</dd></div>`).join('\n')}
          </dl>
          <div class="bk-links">
            <a class="btn btn-primary" href="${readerUrl(t, b.id)}">${t.readThis}</a>
            <a class="btn btn-secondary" id="bk-resume" href="${readerUrl(t, b.id)}" data-tpl="${esc(t.resume)}" hidden></a>
            <a class="btn btn-secondary" href="${githubFolder(b)}" target="_blank" rel="noopener">${t.github}</a>
          </div>
          <form class="bk-goto" action="${t.prefix}/kennisbank/boeken/lezen/" method="get">
            <input type="hidden" name="boek" value="${b.id}">
            <label for="bk-p">${t.goto}</label>
            <input id="bk-p" name="p" type="number" min="1" max="${b.pages}" inputmode="numeric" placeholder="1–${b.pages}" required>
            <button class="btn btn-secondary btn-sm" type="submit">${t.open}</button>
          </form>
        </div>
      </div>
${x.related.length ? `      <h2>${t.seeAlso}</h2>
      <ul class="bk-related">
${x.related.map(r => `        <li><a href="${r.href}">${esc(r.label)}</a></li>`).join('\n')}
      </ul>
` : ''}${others.length ? `      <h2>${esc(t.moreIn(g.title))}</h2>
      <ul class="bk-related">
${others.map(o => `        <li><a href="${bookUrl(t, o.id)}">${esc(o[lang].title)}</a> <span>${esc(o[lang].desc)}</span></li>`).join('\n')}
      </ul>
` : ''}      <p class="bk-notice">${t.notice}</p>
    </div>
  </div></section>`;
  const scripts = `  <script>
  (function () {
    try {
      var pos = JSON.parse(localStorage.getItem('openaec-boeken-positie') || '{}') || {};
      var p = pos[${JSON.stringify(b.id)}] && pos[${JSON.stringify(b.id)}].p;
      var a = document.getElementById('bk-resume');
      if (p > 1 && a) { a.href += '&p=' + p; a.textContent = a.getAttribute('data-tpl').replace('{p}', p); a.hidden = false; }
    } catch (e) {}
  })();
  </script>
`;
  return shell({ t, c, rel, headHtml: head({ t, c, title, desc, rel, extraLd: ldObj }), main, scripts });
}

const ICONS = {
  back: '<path d="M15 5l-7 7 7 7"/>',
  fitP: '<rect x="6" y="3.5" width="12" height="17" rx="1"/><path d="M9.5 8h5M9.5 12h5M9.5 16h3"/>',
  fitW: '<path d="M3 12h18M7 8l-4 4 4 4M17 8l4 4-4 4"/>',
  fitH: '<path d="M12 3v18M8 7l4-4 4 4M8 17l4 4 4-4"/>',
  minus: '<circle cx="11" cy="11" r="7"/><path d="M8 11h6M20 20l-4-4"/>',
  plus: '<circle cx="11" cy="11" r="7"/><path d="M8 11h6M11 8v6M20 20l-4-4"/>',
  spread: '<path d="M12 6v13M3 5h6a3 3 0 013 3M21 5h-6a3 3 0 00-3 3M3 5v13h6a3 3 0 013 1 3 3 0 013-1h6V5"/>',
  grid: '<rect x="4" y="4" width="6" height="6"/><rect x="14" y="4" width="6" height="6"/><rect x="4" y="14" width="6" height="6"/><rect x="14" y="14" width="6" height="6"/>',
  full: '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
  download: '<path d="M12 4v11M7 11l5 5 5-5M5 20h14"/>',
  folder: '<path d="M3 7a1 1 0 011-1h5l2 2h8a1 1 0 011 1v9a1 1 0 01-1 1H4a1 1 0 01-1-1z"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7v1"/>',
  prev: '<path d="M15 5l-7 7 7 7"/>',
  next: '<path d="M9 5l7 7-7 7"/>',
  close: '<path d="M6 6l12 12M18 6L6 18"/>',
};
function icon(name) { return `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name]}</svg>`; }

function readerPage(data, lang, c) {
  const t = TXT[lang], u = t.ui, rel = 'kennisbank/boeken/lezen/';
  const btn = (id, ic, label, extra = '') => `<button type="button" class="bl-btn" id="${id}" aria-label="${esc(label)}" title="${esc(label)}"${extra}>${icon(ic)}</button>`;
  const headHtml = head({ t, c, title: t.readerTitle, desc: t.readerDesc, rel, robots: 'noindex, follow', wiki: false });
  return `${headHtml}
<body class="bl-body">
  <div class="bl-app" id="bl-app" data-lang="${lang}" data-data="/data/boeken.json?v=${data.sha.slice(0, 10)}" data-books="${t.prefix}/kennisbank/boeken/">
    <header class="bl-top">
      <a class="bl-back" id="bl-back" href="${t.prefix}/kennisbank/boeken/">${icon('back')}<span>${t.backShort}</span></a>
      <div class="bl-heading">
        <h1 id="bl-title">${t.readerH1}</h1>
        <p id="bl-author"></p>
      </div>
      <div class="bl-tools" id="bl-tools" role="toolbar" aria-label="${u.view}" hidden>
        ${btn('bl-fit-p', 'fitP', u.fitP, ' aria-pressed="false"')}
        ${btn('bl-fit-w', 'fitW', u.fitW, ' aria-pressed="false"')}
        ${btn('bl-fit-h', 'fitH', u.fitH, ' aria-pressed="false"')}
        ${btn('bl-zoom-out', 'minus', u.zoomOut)}
        <span class="bl-zoom" id="bl-zoom" aria-hidden="true"></span>
        ${btn('bl-zoom-in', 'plus', u.zoomIn)}
        ${btn('bl-spread', 'spread', u.spread, ' aria-pressed="false"')}
        ${btn('bl-overview-btn', 'grid', u.overview, ' aria-pressed="false" aria-controls="bl-overview"')}
        ${btn('bl-full', 'full', u.full, ' aria-pressed="false"')}
        ${btn('bl-download', 'download', u.download)}
        <a class="bl-btn" id="bl-folder" href="https://github.com/${REPO}" target="_blank" rel="noopener" aria-label="${esc(u.folder)}" title="${esc(u.folder)}">${icon('folder')}</a>
        <a class="bl-btn" id="bl-info" href="${t.prefix}/kennisbank/boeken/" aria-label="${esc(u.info)}" title="${esc(u.info)}">${icon('info')}</a>
      </div>
    </header>

    <main id="main" class="bl-main">
      <noscript><p class="bl-message">${t.noscript}</p></noscript>
      <div class="bl-list" id="bl-list" hidden></div>
      <div class="bl-stage" id="bl-stage" tabindex="0" hidden>
        <div class="bl-pages" id="bl-pages"></div>
      </div>
      <button type="button" class="bl-side bl-side-prev" id="bl-side-prev" aria-label="${esc(u.prev)}" title="${esc(u.prev)}" hidden>${icon('prev')}</button>
      <button type="button" class="bl-side bl-side-next" id="bl-side-next" aria-label="${esc(u.next)}" title="${esc(u.next)}" hidden>${icon('next')}</button>
      <div class="bl-toast" id="bl-toast" role="status" hidden></div>
      <div class="bl-overview" id="bl-overview" hidden>
        <div class="bl-overview-bar">
          <label class="bl-check"><input type="checkbox" id="bl-thumbs"> <span id="bl-thumbs-label">${u.thumbs}</span></label>
          <button type="button" class="bl-btn" id="bl-overview-close" aria-label="${esc(u.close)}" title="${esc(u.close)}">${icon('close')}</button>
        </div>
        <div class="bl-grid" id="bl-grid"></div>
      </div>
    </main>

    <nav class="bl-bottom" id="bl-bottom" aria-label="${u.pageNav}" hidden>
      <button type="button" class="bl-btn" id="bl-prev" aria-label="${esc(u.prev)}" title="${esc(u.prev)}">${icon('prev')}</button>
      <label class="bl-pageno"><span class="bl-sr">${u.page}</span><input type="number" id="bl-page" min="1" inputmode="numeric"><span id="bl-total"></span></label>
      <input type="range" id="bl-range" min="1" step="1" aria-label="${esc(u.slider)}">
      <button type="button" class="bl-btn" id="bl-next" aria-label="${esc(u.next)}" title="${esc(u.next)}">${icon('next')}</button>
    </nav>
    <p class="bl-sr" id="bl-live" aria-live="polite"></p>
  </div>
  <script id="openaec-analytics-loader" src="/shared/analytics.js?v=${c.v.analytics}" defer></script>
  <script src="/shared/boeken-lezer.js?v=${ASSET_V}"></script>
</body>
</html>
`;
}

// ---------- uitvoeren ----------

const data = buildData();
let written = writeData(data) ? 1 : 0;
const pages = [];
for (const lang of ['nl', 'en']) {
  const c = chrome(lang);
  const pre = lang === 'nl' ? '' : 'en/';
  pages.push([`${pre}kennisbank/boeken/index.html`, indexPage(data, lang, c)]);
  pages.push([`${pre}kennisbank/boeken/lezen/index.html`, readerPage(data, lang, c)]);
  for (const b of data.books) pages.push([`${pre}kennisbank/boeken/${b.id}/index.html`, bookPage(data, b, lang, c)]);
}
for (const [rel, html] of pages) if (write(rel, html)) written++;

// Mappen van boeken die niet meer bestaan opruimen (alleen wat dit script zelf maakte).
for (const pre of ['', 'en/']) {
  const dir = path.join(ROOT, pre, 'kennisbank', 'boeken');
  const keep = new Set(['lezen', ...data.books.map(b => b.id)]);
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (!e.isDirectory() || keep.has(e.name)) continue;
    const f = path.join(dir, e.name, 'index.html');
    if (fs.existsSync(f) && fs.readFileSync(f, 'utf8').includes(MARK)) {
      fs.rmSync(path.join(dir, e.name), { recursive: true, force: true });
      console.log(`  verwijderd: ${pre}kennisbank/boeken/${e.name}/`);
    }
  }
}

console.log(`open-books ${data.sha.slice(0, 7)} (${data.date}): ${data.books.length} boeken, ${data.totalPages} pagina's`);
for (const b of data.books) console.log(`  ${b.id.padEnd(14)} ${String(b.pages).padStart(4)}  ${b.nl.title}${b.excluded ? `   (${b.excluded.length} overgeslagen)` : ''}`);
console.log(`${pages.length} pagina's, ${written} bestand(en) gewijzigd`);
