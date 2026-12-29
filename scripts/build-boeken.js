#!/usr/bin/env node
/**
 * build-boeken.js
 *
 * Bouwt de boekpagina's en de lezer van de bibliotheek: alle gescande boeken
 * uit de repository OpenAEC-Foundation/open-books, te lezen op de site zelf.
 * Er is één boekenpagina: academy/bibliotheek/index.html. Die is met de hand
 * geschreven; dit script maakt de pagina per boek en de lezer eronder.
 *
 * Inputs:
 *   - de bestandslijst van open-books via `gh api` (of, met --offline, de
 *     bewaarde kopie data/open-books-tree.json)
 *   - academy/bibliotheek/index.html, met en/ en de/ ervoor voor Engels en Duits:
 *     titel, auteur, jaar, onderwerp, omschrijving, omslag en "Zie ook" per
 *     boek. Die pagina is de bron, zodat de lijsten gelijk blijven. Bestaat
 *     ze niet meer, dan komen deze gegevens uit de vorige data/boeken.json.
 *   - wiki/index.html en en/wiki/index.html: navigatie, footer en de
 *     ?v=-waarden van de gedeelde bestanden; Duits menu en Duitse voet komen
 *     van de/open-books/index.html (scripts/build-i18n-pages.js)
 *
 * Outputs (allemaal gecommit, niet met de hand aanpassen):
 *   - data/open-books-tree.json   bewaarde bestandslijst (pad + grootte)
 *   - data/boeken.json            per boek de gegevens en de pagina's op volgorde
 *   - academy/bibliotheek/<id>/index.html       pagina per boek  (+ en/, de/)
 *   - academy/bibliotheek/lezen/index.html      de lezer         (+ en/, de/)
 *   De formules (academy/bibliotheek/formules/) zijn er alleen in het Nederlands en
 *   Engels; de Duitse pagina's verwijzen naar de Engelse.
 *
 * Tot december 2026 stonden deze pagina's onder kennisbank/boeken/, met een
 * eigen overzicht. Die adressen verwijzen door (data/wiki-redirects.json).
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
const TABS = require('./academy-tabs');

const ROOT = path.resolve(__dirname, '..');
const OFFLINE = process.argv.includes('--offline');
const REPO = 'OpenAEC-Foundation/open-books';
const ORIGIN = 'https://open-aec.com';
const TREE_FILE = path.join(ROOT, 'data', 'open-books-tree.json');
const DATA_FILE = path.join(ROOT, 'data', 'boeken.json');
// Eigen markering: scripts/build-academy-tabs.js slaat pagina's met deze
// markering over, en dit script ruimt alleen mappen op die haar dragen.
const MARK = '<!-- gegenereerd door scripts/build-boeken.js; niet met de hand aanpassen -->';
const ASSET_V = '20261225';           // ?v= van shared/boeken.css en shared/boeken-lezer.js
// Boeken met een eigen 3D-pagina buiten de modellen per tekening.
const PAGE_3D = { nazari: 'academy/dordtse-gevel/' };

// Eigen document en modelbestanden bij een boek: [pad, naam NL, naam EN, naam DE, grootte in MB].
const EIGEN_BESTANDEN = {
  nazari: [
    ['academy/dordtse-gevel/Dordtse-gevel-Hofstraat-10.pdf', 'Document met alle tekeningen (pdf)', 'Document with all drawings (PDF, in Dutch)', 'Dokument mit allen Zeichnungen (PDF, niederländisch)', 26],
    ['academy/dordtse-gevel/Dordtse-gevel-Hofstraat-10.ifcx', 'Model van de gevel (IFCX)', 'Facade model (IFCX)', 'Modell der Fassade (IFCX)', 10],
    ['academy/dordtse-gevel/Dordtse-gevel-Hofstraat-10.ifc', 'Model van de gevel (IFC4)', 'Facade model (IFC4)', 'Modell der Fassade (IFC4)', 10],
  ],
};
const IMAGE_EXT = /\.(png|jpe?g|gif|webp)$/i;

// Mappen in open-books die geen boek zijn.
const SKIP_FOLDERS = new Set(['.github', '.idea', 'PR', 'Python']);

// De leesuitgave neemt ook de overzichtsbladen mee. Blad 584 van boek I
// staat onder de naam ].jpg in map III. De originele paden blijven bruikbaar.
const { AUTHOR_BY_BOOK } = require('./boek-auteurs');

// Downloads per boek: vaste bestanden van één Open Books-uitgave, dus de link
// start meteen de download. [soort, bestand, grootte in MB].
const DOWNLOAD_BASE = 'https://github.com/OpenAEC-Foundation/open-books/releases/download/boeken-2026-12/';
const DOWNLOADS = {
  'gbv-1950': [['zip', 'gbv.zip', 18]],
  'vb-1974': [['zip', 'vb.zip', 119]],
  'vandepitte-1': [['zip', 'vandepitte-1.zip', 178]],
  'vandepitte-2': [['zip', 'vandepitte-2.zip', 201]],
  'vandepitte-3': [['zip', 'vandepitte-3.zip', 209]],
  'bernoulli': [['zip', 'bernoulli.zip', 190]],
  'entstehung': [['zip', 'statik.zip', 24]],
  'potma': [['zip', 'staal.zip', 170]],
  'zwiers': [['zip', 'zwiers.zip', 134]],
  'paneeldeuren': [['zip', 'paneeldeuren.zip', 20]],
  'wattjes-1': [['pdf', 'Wattjes-01.pdf', 121], ['zip', 'wattjes-01.zip', 146]],
  'wattjes-2': [['pdf', 'Wattjes-02.pdf', 80], ['zip', 'wattjes-02.zip', 96]],
  'wattjes-3': [['pdf', 'Wattjes-03.pdf', 204], ['zip', 'wattjes-03.zip', 252]],
  'wattjes-4': [['pdf', 'Wattjes-04.pdf', 158], ['zip', 'wattjes-04.zip', 177]],
  'wattjes-5': [['pdf', 'Wattjes-05.pdf', 93], ['zip', 'wattjes-05.zip', 109]],
  'wattjes-6': [['pdf', 'Wattjes-06.pdf', 135], ['zip', 'wattjes-06.zip', 162]],
  'wattjes-7': [['pdf', 'Wattjes-07.pdf', 72], ['zip', 'wattjes-07.zip', 93]],
  'wattjes-8': [['pdf', 'Wattjes-08.pdf', 89], ['zip', 'wattjes-08.zip', 103]],
  'wattjes-9': [['pdf', 'Wattjes-09.pdf', 140], ['zip', 'wattjes-09.zip', 154]],
  'wattjes-10': [['pdf', 'Wattjes-10.pdf', 140], ['zip', 'wattjes-10.zip', 177]],
  'gugel-platen': [['zip', 'gugel-platen.zip', 312]],
  'gugel-tekst': [['zip', 'gugel.zip', 186]],
  'bosboom': [['zip', 'bosboom.zip', 22]],
  'nazari': [['zip', 'nazari.zip', 7]],
};
const PDF_BOOK = 'Nazari Dordtse Gevel.pdf';
const READER_VERSION = '20261226-2';

// Taal van het boek zelf (standaard Nederlands).
const BOOK_LANG = { entstehung: 'de' };

// Boeken met nagebouwde tekst: daarvan maakt de browser een EPUB.
const EPUB = /^(wattjes-\d+|zwiers|gugel-tekst|paneeldeuren)$/;
// Extra verwijzingen die niet op de bibliotheekpagina staan: { '<id>': [{ nl: { href, label }, en: { href, label }, de: { href, label } }] }.
const EXTRA_RELATED = {};

// Mapnamen onder academy/bibliotheek/ die geen boek-id mogen zijn.
const RESERVED = new Set(['lezen', 'omslag', 'modellen', 'tekeningen', 'formules']);

// `prefix` is het begin van de adressen in de taal zelf; `over` dat van pagina's die er niet in elke taal zijn (wiki, cursussen, Academy).
const TXT = {
  nl: {
    lang: 'nl', locale: 'nl_NL', prefix: '', over: '',
    wiki: 'Wiki', academy: 'Academy', books: 'Bibliotheek', crumbs: 'Kruimelpad',
    // Zelfde label als in de wikibalk van de artikelen (scripts/build-wiki-index.js).
    nlBadge: 'Nederlandse bouwkennis',
    nlNote: 'Deze kennis gaat uit van de Nederlandse bouwpraktijk, regelgeving en normen (Bbl, NEN, Eurocodes met Nederlandse bijlage).',
    searchWiki: 'Zoek in de wiki',
    badge: 'Nederlandse bouwkennis',
    pill: 'OpenAEC Academy · bibliotheek',
    notice: '<strong>Vrij te gebruiken:</strong> we plaatsen alleen boeken die, voor zover na te gaan, vrij zijn van auteursrechten. Klopt dat niet voor een boek? Meld het via <a href="mailto:info@open-aec.com">info@open-aec.com</a>, dan halen we het direct weg.',
    pages: n => `${fmt(n, 'nl')} scans`,
    read: 'Lezen', about: 'Over dit boek', readThis: 'Lees dit boek', resume: 'Verder bij scan {p}',
    continueTitle: 'Verder lezen', downloads: 'Downloads', dlPdf: 'Boek als pdf', dlZip: 'Tekeningen als SVG en IFCCAD (zip)', github: 'Scans op GitHub', pageWord: 'pagina',
    coverAlt: (t, own) => `${own ? 'Omslag van' : 'Scan uit'} ${t}`,
    author: 'Auteur', year: 'Jaar', subject: 'Onderwerp', size: 'Omvang', source: 'Bron', language: 'Taal',
    sourceText: 'Gescand door <a href="/open-books/">OpenBooks</a>',
    langNames: { nl: 'Nederlands', de: 'Duits' },
    bookTitle: (t, by) => `${t}${by ? ' — ' + by : ''} | OpenAEC Bibliotheek`,
    bookDesc: (b, t) => `${t.title}${t.by ? ' (' + t.by + ')' : ''}: ${t.desc} ${fmt(b.pages, 'nl')} gescande pagina's, gratis online te lezen.`,
    goto: 'Ga naar scan', open: 'Open', seeAlso: 'Zie ook', moreIn: g => `Meer in ${g}`,
    backToBooks: '← Alle boeken', backShort: 'Boeken',
    readerTitle: 'Boeken lezen — lezer | OpenAEC Bibliotheek',
    readerDesc: 'Lees de boeken van OpenBooks, zoek in de tekst, pas de opmaak aan en vergelijk met de originele scans.',
    readerH1: 'Boeken lezen',
    noscript: 'De lezer heeft JavaScript nodig. Bekijk het <a href="/academy/bibliotheek/">overzicht van de boeken</a> of de scans op <a href="https://github.com/OpenAEC-Foundation/open-books">GitHub</a>.',
    ui: {
      view: 'Weergave', fitP: 'Hele pagina in beeld', fitW: 'Passend op breedte', fitH: 'Passend op hoogte', zoomOut: 'Uitzoomen', zoomIn: 'Inzoomen',
      spread: 'Twee pagina\'s naast elkaar', overview: 'Overzicht van alle pagina\'s', full: 'Volledig scherm',
      download: 'Deze scan downloaden', folder: 'Map op GitHub', info: 'Over dit boek',
      prev: 'Vorige pagina', next: 'Volgende pagina', page: 'Pagina', pageNav: 'Bladeren', slider: 'Schuif naar pagina',
      close: 'Overzicht sluiten', thumbs: 'Miniaturen tonen',
    },
  },
  en: {
    lang: 'en', locale: 'en_US', prefix: '/en', over: '/en',
    wiki: 'Wiki', academy: 'Academy', books: 'Library', crumbs: 'Breadcrumb',
    nlBadge: 'Dutch building knowledge',
    nlNote: 'This knowledge is based on Dutch building practice, regulations and standards (Bbl, NEN, Eurocodes with the Dutch national annex). It may not apply in other countries.',
    searchWiki: 'Search the wiki',
    badge: 'Dutch building knowledge',
    pill: 'OpenAEC Academy · library',
    notice: '<strong>Free to use:</strong> we only publish books that, as far as we can tell, are free of copyright. Is that wrong for a book? Tell us at <a href="mailto:info@open-aec.com">info@open-aec.com</a> and we will take it down right away.',
    pages: n => `${fmt(n, 'en')} scans`,
    read: 'Read', about: 'About this book', readThis: 'Read this book', resume: 'Continue at scan {p}',
    continueTitle: 'Continue reading', downloads: 'Downloads', dlPdf: 'Book as PDF', dlZip: 'Drawings as SVG and IFCCAD (zip)', github: 'Scans on GitHub', pageWord: 'page',
    coverAlt: (t, own) => `${own ? 'Cover of' : 'Scan from'} ${t}`,
    author: 'Author', year: 'Year', subject: 'Subject', size: 'Length', source: 'Source', language: 'Language',
    sourceText: 'Scanned by <a href="/en/open-books/">OpenBooks</a>',
    langNames: { nl: 'Dutch', de: 'German' },
    bookTitle: (t, by) => `${t}${by ? ' — ' + by : ''} | OpenAEC Library`,
    bookDesc: (b, t) => `${t.title}${t.by ? ' (' + t.by + ')' : ''}: ${t.desc} ${fmt(b.pages, 'en')} scanned pages, free to read online.`,
    goto: 'Go to scan', open: 'Open', seeAlso: 'See also', moreIn: g => `More in ${g}`,
    backToBooks: '← All books', backShort: 'Books',
    readerTitle: 'Read books — reader | OpenAEC Library',
    readerDesc: 'Read OpenBooks titles, search the text, adjust the layout and compare the original scans.',
    readerH1: 'Read books',
    noscript: 'The reader needs JavaScript. See the <a href="/en/academy/bibliotheek/">list of books</a> or the scans on <a href="https://github.com/OpenAEC-Foundation/open-books">GitHub</a>.',
    ui: {
      view: 'View', fitP: 'Fit whole page', fitW: 'Fit to width', fitH: 'Fit to height', zoomOut: 'Zoom out', zoomIn: 'Zoom in',
      spread: 'Two pages side by side', overview: 'Overview of all pages', full: 'Full screen',
      download: 'Download this scan', folder: 'Folder on GitHub', info: 'About this book',
      prev: 'Previous page', next: 'Next page', page: 'Page', pageNav: 'Turn pages', slider: 'Slide to page',
      close: 'Close overview', thumbs: 'Show thumbnails',
    },
  },
  de: {
    lang: 'de', locale: 'de_DE', prefix: '/de', over: '/en',
    wiki: 'Wiki', academy: 'Academy', books: 'Bibliothek', crumbs: 'Navigationspfad',
    nlBadge: 'Niederländisches Bauwissen',
    nlNote: 'Dieses Wissen beruht auf der niederländischen Baupraxis und auf niederländischen Vorschriften und Normen (Bbl, NEN, Eurocodes mit niederländischem Anhang). In anderen Ländern kann etwas anderes gelten.',
    searchWiki: 'Im Wiki suchen (englisch)',
    badge: 'Niederländisches Bauwissen',
    pill: 'OpenAEC Academy · Bibliothek',
    notice: '<strong>Frei nutzbar:</strong> Wir veröffentlichen nur Bücher, die nach unserer Kenntnis frei von Urheberrechten sind. Trifft das auf ein Buch nicht zu? Schreiben Sie an <a href="mailto:info@open-aec.com">info@open-aec.com</a>, dann nehmen wir es sofort herunter.',
    pages: n => `${fmt(n, 'de')} Scans`,
    read: 'Lesen', about: 'Über dieses Buch', readThis: 'Dieses Buch lesen', resume: 'Weiter bei Scan {p}',
    continueTitle: 'Weiterlesen', downloads: 'Downloads', dlPdf: 'Buch als PDF', dlZip: 'Zeichnungen als SVG und IFCCAD (ZIP)', github: 'Scans auf GitHub', pageWord: 'Seite',
    coverAlt: (t, own) => `${own ? 'Einband von' : 'Scan aus'} ${t}`,
    author: 'Autor', year: 'Jahr', subject: 'Thema', size: 'Umfang', source: 'Quelle', language: 'Sprache',
    sourceText: 'Gescannt von <a href="/de/open-books/">OpenBooks</a>',
    langNames: { nl: 'Niederländisch', de: 'Deutsch' },
    bookTitle: (t, by) => `${t}${by ? ' — ' + by : ''} | OpenAEC Bibliothek`,
    bookDesc: (b, t) => `${t.title}${t.by ? ' (' + t.by + ')' : ''}: ${t.desc} ${fmt(b.pages, 'de')} gescannte Seiten, kostenlos online zu lesen.`,
    goto: 'Gehe zu Scan', open: 'Öffnen', seeAlso: 'Siehe auch', moreIn: g => `Mehr zum Thema ${g}`,
    backToBooks: '← Alle Bücher', backShort: 'Bücher',
    readerTitle: 'Bücher lesen — Leseansicht | OpenAEC Bibliothek',
    readerDesc: 'Lesen Sie die Bücher von OpenBooks, durchsuchen Sie den Text, passen Sie das Layout an und vergleichen Sie mit den Originalscans.',
    readerH1: 'Bücher lesen',
    noscript: 'Die Leseansicht braucht JavaScript. Sehen Sie sich die <a href="/de/academy/bibliotheek/">Übersicht der Bücher</a> oder die Scans auf <a href="https://github.com/OpenAEC-Foundation/open-books">GitHub</a> an.',
    ui: {
      view: 'Ansicht', fitP: 'Ganze Seite anzeigen', fitW: 'An Breite anpassen', fitH: 'An Höhe anpassen', zoomOut: 'Verkleinern', zoomIn: 'Vergrößern',
      spread: 'Zwei Seiten nebeneinander', overview: 'Übersicht aller Seiten', full: 'Vollbild',
      download: 'Diesen Scan herunterladen', folder: 'Ordner auf GitHub', info: 'Über dieses Buch',
      prev: 'Vorherige Seite', next: 'Nächste Seite', page: 'Seite', pageNav: 'Blättern', slider: 'Zur Seite schieben',
      close: 'Übersicht schließen', thumbs: 'Miniaturen anzeigen',
    },
  },
};

// Talen van de bibliotheek. Een tekst die niet in TXT staat: kies(taal, Nederlands, Engels, Duits).
const LANGS = Object.keys(TXT);
const kies = (lang, nl, en, de) => ({ nl, en, de })[lang];

// ---------- hulpjes ----------

function fmt(n, lang) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, lang === 'en' ? ',' : '.'); }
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
    for (const a of g[4].matchAll(/<article class="[^"]*bi-book[^"]*"([^>]*)>([\s\S]*?)<\/article>/g)) {
      // Wat niet op de plank staat (volledige titel, tekst, verwijzingen, map met scans) staat in de attributen van het boek.
      const body = a[2], attr = n => { const m = a[1].match(new RegExp(` data-${n}="([^"]*)"`)); return m ? unesc(m[1]) : null; };
      const cover = body.match(/<img src="(\/academy\/bibliotheek\/omslag\/([a-z0-9-]+)\.jpg)"[^>]*\swidth="(\d+)" height="(\d+)"/);
      const h3 = body.match(/<h3>([\s\S]*?)<\/h3>/), by = body.match(/<p class="bi-by">([\s\S]*?)<\/p>/);
      const title = attr('titel') || (h3 && unesc(h3[1])), byText = attr('door') || (by ? unesc(by[1]) : ''), folder = attr('map'), scans = attr('scans');
      if (!cover || !title || !folder) throw new Error(`${rel}: een boek zonder omslag, titel of GitHub-map (${title || '?'})`);
      const related = JSON.parse(attr('zie') || '[]').map(([href, label]) => ({ href, label }));
      const parts = byText.split(' · ');
      const year = parts.length > 1 && /\d{4}/.test(parts[parts.length - 1]) ? parts.pop() : '';
      books.push({
        id: cover[2], group: g[1], folder: decodeURIComponent(folder),
        cover: { src: cover[1], width: Number(cover[3]), height: Number(cover[4]) },
        scans: scans ? Number(scans) : null,
        text: { title, author: parts.join(' · '), year, by: byText, desc: attr('tekst') || '', related },
      });
    }
  }
  if (!books.length) throw new Error(`${rel}: geen boeken gevonden; is de opmaak van de bibliotheekpagina veranderd?`);
  return { groups, books };
}

function loadMeta() {
  const NL = 'academy/bibliotheek/index.html', EN = 'en/academy/bibliotheek/index.html', DE = 'de/academy/bibliotheek/index.html';
  if (![NL, EN, DE].every(exists)) {
    if (!fs.existsSync(DATA_FILE)) throw new Error('academy/bibliotheek/ ontbreekt en er is geen eerdere data/boeken.json om de boekgegevens uit te halen');
    console.log('  bibliotheekpagina niet gevonden: boekgegevens uit de bestaande data/boeken.json');
    const old = JSON.parse(fs.readFileSync(DATA_FILE, 'utf8'));
    return { groups: old.groups, books: old.books.map(b => ({ id: b.id, group: b.group, folder: b.folder, cover: b.cover, scans: null, nl: b.nl, en: b.en, de: b.de })) };
  }
  const nl = parseLibrary(NL), andere = { en: ['Engelse', parseLibrary(EN)], de: ['Duitse', parseLibrary(DE)] };
  // Hetzelfde boek of dezelfde groep op de pagina's in de andere talen.
  const elders = (soort, id, wat, geef) => Object.fromEntries(Object.entries(andere).map(([lang, [naam, lib]]) => {
    const x = lib[soort].find(y => y.id === id);
    if (!x) throw new Error(`${wat} ${id} ontbreekt op de ${naam} bibliotheekpagina`);
    return [lang, geef(x, naam)];
  }));
  return {
    groups: nl.groups.map(g => ({ id: g.id, nl: { title: g.title, intro: g.intro }, ...elders('groups', g.id, 'groep', x => ({ title: x.title, intro: x.intro })) })),
    books: nl.books.map(b => ({
      id: b.id, group: b.group, folder: b.folder, cover: b.cover, scans: b.scans, nl: b.text,
      ...elders('books', b.id, 'boek', (x, naam) => {
        if (x.folder !== b.folder) throw new Error(`boek ${b.id}: de GitHub-map verschilt tussen de Nederlandse en ${naam} bibliotheekpagina`);
        return x.text;
      }),
    })),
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
  const pdf = tree.files.find(([name]) => name === PDF_BOOK);
  if (pdf) {
    byFolder.set(PDF_BOOK, Array.from({length: 16}, (_, i) => ({
      name: String(i + 1).padStart(3, '0') + '.webp', size: Math.ceil(pdf[1] / 16),
    })));
  }
  const third = meta.books.find(b => b.id === 'vandepitte-3').folder;
  const first = meta.books.find(b => b.id === 'vandepitte-1').folder;
  const recovered = byFolder.get(third).find(f => f.name === '].jpg');
  if (recovered && !byFolder.get(first).some(f => f.name === '1_584.jpg')) {
    byFolder.set(third, byFolder.get(third).filter(f => f !== recovered));
    byFolder.get(first).push({ name: '1_584.jpg', size: recovered.size });
  }
  const known = new Set(meta.books.map(b => b.folder));
  const unknown = [...byFolder.keys()].filter(f => !known.has(f));
  if (unknown.length) console.warn(`  LET OP: mappen in open-books zonder boek op de bibliotheekpagina (overgeslagen): ${unknown.join(' | ')}`);

  const warnings = [];
  const books = meta.books.map(m => {
    const all = byFolder.get(m.folder);
    if (!all) throw new Error(`boek ${m.id}: map "${m.folder}" bestaat niet in open-books op ${tree.sha.slice(0, 7)}`);
    const used = [...all].sort((a, b) => naturalCompare(a.name, b.name));
    if (m.id === 'vandepitte-2' || m.id === 'vandepitte-3') {
      // De overzichtspagina (_00) staat voor het voorwoord (_000).
      used.sort((a, b) => Number(b.name.endsWith('_00.jpg')) - Number(a.name.endsWith('_00.jpg')));
    }
    if (m.scans != null && m.scans !== all.length) warnings.push(`${m.id}: de bibliotheekpagina noemt ${m.scans} scans, de map telt er ${all.length}`);
    for (const lang of LANGS) {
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
      nl: m.nl, en: m.en, de: m.de,
      ...(m.id === 'nazari' ? { local: '/data/leesboeken/nazari/' } : {}),
      ...(m.id === 'vandepitte-1' && recovered ? { sources: {'1_584.jpg': third + '/].jpg'} } : {}),
      files: used.map(f => f.name),
    };
  });
  const ids = new Set();
  for (const b of books) {
    if (ids.has(b.id) || RESERVED.has(b.id)) throw new Error(`boek-id "${b.id}" is dubbel of gereserveerd`);
    ids.add(b.id);
  }
  warnings.forEach(w => console.warn('  LET OP: ' + w));
  return {
    _: 'Gegenereerd door scripts/build-boeken.js. Gebruik waar aanwezig local of sources. Standaardadres: raw + "/" + folder + "/" + bestand uit files, elk deel URL-gecodeerd.',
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
  const tpl = read(lang === 'nl' ? 'wiki/index.html' : 'en/wiki/index.html');
  const pick = (re, what) => { const m = tpl.match(re); if (!m) throw new Error(`wiki-startpagina (${lang}): ${what} niet gevonden`); return m[0]; };
  const v = name => { const m = tpl.match(new RegExp(name.replace(/[.]/g, '\\.') + '\\?v=([0-9a-z]+)')); if (!m) throw new Error(`wiki-startpagina (${lang}): versie van ${name} niet gevonden`); return m[1]; };
  const analytics = read('shared/nav.js').match(/analytics\.js\?v=(\d+)/);
  const NAV = /<div id="shared-nav"><!-- nav:start -->[\s\S]*?<!-- nav:end --><\/div>/, FOOT = /<div id="shared-footer"><!-- footer:start -->[\s\S]*?<!-- footer:end --><\/div>/;
  if (lang === 'de') return germanChrome(NAV, FOOT, { ...chrome('en').v, wikiJs: READER_VERSION });   // de Duitse teksten in wiki.js zijn nieuw: eigen waarde, zodat geen oude kopie telt
  return {
    nav: pick(NAV, 'navigatie'),
    footer: pick(FOOT, 'footer'),
    v: { style: v('style.css'), nav: v('nav.js'), feedback: v('feedback.js'), wikiCss: v('wiki.css'), wikiJs: v('wiki.js'), i18n: v('i18n.js'), analytics: analytics ? analytics[1] : ASSET_V },
  };
}

// De wiki is er niet in het Duits. Menu en voet komen daarom van een Duitse pagina die scripts/build-i18n-pages.js uit shared/nav.html en
// shared/footer.html vertaalt; links naar Academy en wiki gaan naar het Engels, en van de taalknoppen blijven alleen de talen van de bibliotheek.
function germanChrome(NAV, FOOT, v) {
  const rel = 'de/open-books/index.html', tpl = read(rel);
  const pick = (re, what) => { const m = tpl.match(re); if (!m) throw new Error(`${rel}: ${what} niet gevonden`); return m[0].replace(/href="\/(academy|wiki)\/"/g, 'href="/en/$1/"'); };
  return { nav: pick(NAV, 'navigatie').replace(/\n *<a class="lang-btn[^"]*" data-lang="(?!nl|en|de)[^\n]*/g, ''), footer: pick(FOOT, 'footer'), v };
}

function ld(obj) { return '  <script type="application/ld+json">\n' + JSON.stringify(obj, null, 2).replace(/</g, '\\u003c').replace(/^/gm, '  ') + '\n  </script>'; }

function head({ t, c, title, desc, rel, robots, extraLd, wiki = true, langs = LANGS }) {
  const urlIn = lang => `${ORIGIN}${TXT[lang].prefix}/${rel}`, self = urlIn(t.lang);
  return `<!DOCTYPE html>
<html lang="${t.lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${esc(title)}</title>
  <meta name="description" content="${esc(desc)}">
  <link rel="canonical" href="${self}">
${langs.map(l => `  <link rel="alternate" hreflang="${l}" href="${urlIn(l)}">`).join('\n')}
  <link rel="alternate" hreflang="x-default" href="${urlIn('en')}">
${robots ? `  <meta name="robots" content="${robots}">\n` : ''}${t.lang === 'nl' ? '' : `  <meta name="i18n-static" content="${t.lang}">\n`}  ${MARK}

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
  <link rel="icon" href="/favicon.ico?v=20261229" sizes="32x32">
  <link rel="icon" type="image/svg+xml" href="/shared/assets/logo/openaec-symbol-v2-transparent.svg?v=20261225">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png?v=20261229">
  <link rel="stylesheet" href="/shared/style.css?v=${c.v.style}">
${wiki ? `  <link rel="stylesheet" href="/shared/wiki.css?v=${c.v.wikiCss}">\n  ${TABS.CSS_LINK}\n` : ''}  <link rel="stylesheet" href="/shared/boeken.css?v=${ASSET_V}">
${wiki ? '' : `  <link rel="stylesheet" href="/shared/boeken-tekst.css?v=${READER_VERSION}">\n  <link rel="stylesheet" href="/shared/boek3d/viewer.css?v=${READER_VERSION}">\n`}${extraLd ? ld(extraLd) + '\n' : ''}</head>`;
}

// De taalknoppen in de overgenomen navigatie wijzen naar de pagina zelf.
function navFor(c, rel, lang, langs) {
  const nav = c.nav
    .replace(/(<a class="lang-btn[^"]*" data-lang="nl" href=")[^"]*"/, `$1/${rel}"`)
    .replace(/(<a class="lang-btn[^"]*" data-lang="en" href=")[^"]*"/, `$1/en/${rel}"`);
  if (!langs.includes('de')) return nav;
  const knop = `<a class="lang-btn${lang === 'de' ? ' active' : ''}" data-lang="de" href="/de/${rel}" hreflang="de">DE</a>`, oud = /<(a|button) class="lang-btn[^"]*" data-lang="de"[^>]*>DE<\/\1>/;
  return oud.test(nav) ? nav.replace(oud, knop) : nav.replace(/\n( *)<a class="lang-btn[^"]*" data-lang="en"[^\n]*/, (en, wit) => `${en}\n${wit}${knop}`);
}

function wikiBar(t, c, crumbs, badge = true) {
  const p = t.prefix;
  const items = crumbs.map((x, i) => i === crumbs.length - 1 ? `<li aria-current="page">${esc(x.label)}</li>` : `<li><a href="${x.href}">${esc(x.label)}</a></li>`);
  return `  <!-- wiki-chrome:start -->
${TABS.barHtml(t.lang, 'bibliotheek')}
${TABS.topHtml(t.lang, items.join(''), { badge: badge ? `<span class="nl-kennis" title="${esc(t.nlNote)}">${t.nlBadge}</span>` : '' })}
  <script src="/shared/wiki.js?v=${c.v.wikiJs}" defer></script>
  <!-- wiki-chrome:end -->`;
}

function shell({ t, c, rel, headHtml, main, scripts = '', langs = LANGS }) {
  return `${headHtml}
<body>
    ${navFor(c, rel, t.lang, langs)}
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
  if (x.author && !/onbekend|unknown|unbekannt/i.test(x.author)) o.author = { '@type': b.group === 'normen' ? 'Organization' : 'Person', name: x.author };
  const jaar = x.year.match(/^\d{4}(?=–|$)/);   // bij een werk in delen: het eerste jaar
  if (jaar) o.datePublished = jaar[0];
  return o;
}

function libraryUrl(t) { return `${t.prefix}/academy/bibliotheek/`; }
function readerUrl(t, id) { return `${libraryUrl(t)}lezen/?boek=${id}`; }
function bookUrl(t, id) { return `${libraryUrl(t)}${id}/`; }
function githubFolder(b) {
  if (b.local) return `https://github.com/${REPO}/blob/main/${encPath(b.folder)}`;
  return `https://github.com/${REPO}/tree/main/${encPath(b.folder)}`; }

function bookPage(data, b, lang, c) {
  const t = TXT[lang], x = b[lang], rel = `academy/bibliotheek/${b.id}/`;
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
        { name: t.academy, url: `${ORIGIN}${t.over}/academy/` },
        { name: t.books, url: `${ORIGIN}${libraryUrl(t)}` },
        { name: x.title, url },
      ]),
    ],
  };
  const rows = [
    [t.author, AUTHOR_BY_BOOK[b.id] ? `<a href="${t.over}/wiki/auteurs/${AUTHOR_BY_BOOK[b.id]}/">${esc(x.author)}</a>` : esc(x.author)],
    ...(x.year ? [[t.year, esc(x.year)]] : []),
    [t.subject, `<a href="${libraryUrl(t)}#bi-${b.group}">${esc(g.title)}</a>`],
    [t.size, t.pages(b.pages)],
    [t.language, t.langNames[b.lang] || b.lang],
    [t.source, t.sourceText],
    ...(DOWNLOADS[b.id] ? [[t.downloads, [
      ...(EIGEN_BESTANDEN[b.id] || []).map(([f, nl, en, de, mb]) => `<a href="/${f}" download>${kies(lang, nl, en, de)}</a>, ${mb} MB`),
      ...DOWNLOADS[b.id].map(([k, f, mb]) => `<a href="${DOWNLOAD_BASE}${f}">${k === 'pdf' ? t.dlPdf : t.dlZip}</a>, ${mb} MB`),
    ].join('<br>')]] : []),
  ];
  const main = `${wikiBar(t, c, [{ href: `${t.over}/academy/`, label: t.academy }, { href: libraryUrl(t), label: t.books }, { label: x.title }], b.lang === 'nl')}

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label">${t.pill}</p>
      <h1>${esc(x.title)}</h1>
      <p class="lead">${esc(x.by)}</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="bk-wrap bk-detail" data-book="${b.id}">
      <p><a href="${libraryUrl(t)}">${t.backToBooks}</a></p>
      <div class="bk-detail-grid">
        <a class="bk-detail-cover" href="${readerUrl(t, b.id)}" aria-label="${esc(t.readThis)}: ${esc(x.title)}"><img src="${b.cover.src}" alt="${esc(t.coverAlt(x.title, b.id.startsWith('wattjes-')))}" width="${b.cover.width}" height="${b.cover.height}" decoding="async"></a>
        <div>
          <p class="bk-detail-desc">${esc(x.desc)}</p>
          <dl class="bk-facts">
${rows.map(r => `            <div><dt>${r[0]}</dt><dd>${r[1]}</dd></div>`).join('\n')}
          </dl>
          <div class="bk-links">
            <a class="btn btn-primary" href="${readerUrl(t, b.id)}">${t.readThis}</a>
            <a class="btn btn-secondary" href="${readerUrl(t, b.id)}&amp;scan=1">${kies(lang, 'Originele scans', 'Original scans', 'Originalscans')}</a>
            <a class="btn btn-secondary" id="bk-resume" href="${readerUrl(t, b.id)}" data-tpl="${esc(t.resume)}" hidden></a>
            ${EIGEN_BESTANDEN[b.id] ? `<a class="btn btn-secondary" href="/${EIGEN_BESTANDEN[b.id][0][0]}">${kies(lang, 'Document over de gevel (pdf)', 'Document about the facade (PDF)', 'Dokument über die Fassade (PDF)')}</a>\n            ` : ''}${PAGE_3D[b.id] ? `<a class="btn btn-secondary" href="${t.over}/${PAGE_3D[b.id]}">${kies(lang, 'Bekijk de gevel in 3D', 'View the facade in 3D', 'Fassade in 3D (englisch)')}</a>\n            ` : ''}${PLATES[b.id].length ? `<a class="btn btn-secondary" href="${libraryUrl(t)}tekeningen/?boek=${b.id}">${modelsOf(b.id).length ? kies(lang, 'Tekeningen en 3D-modellen', 'Drawings and 3D models', 'Zeichnungen und 3D-Modelle') : kies(lang, 'Tekeningen', 'Drawings', 'Zeichnungen')}</a>\n            ` : ''}${EPUB.test(b.id) ? `<button type="button" class="btn btn-secondary" data-epub="${b.id}" data-version="${READER_VERSION}" data-busy="${kies(lang, 'EPUB maken', 'Making EPUB', 'EPUB wird erstellt')}" data-fail="${kies(lang, 'Niet gelukt, probeer opnieuw', 'Failed, try again', 'Fehlgeschlagen, erneut versuchen')}">${kies(lang, 'Download als EPUB', 'Download as EPUB', 'Als EPUB herunterladen')}</button>`+'\n            ' : ''}<a class="btn btn-secondary" href="${githubFolder(b)}" target="_blank" rel="noopener">${t.github}</a>${fs.existsSync(path.join(FORMULAS, b.id + '.js')) ? `
            <a class="btn btn-secondary" href="${t.over}/academy/bibliotheek/formules/${b.id}/">${kies(lang, 'Formules uit dit boek', 'Formulas from this book', 'Formeln aus diesem Buch (englisch)')}</a>` : ''}
          </div>
          <form class="bk-goto" action="${libraryUrl(t)}lezen/" method="get">
            <input type="hidden" name="boek" value="${b.id}"><input type="hidden" name="zijde" value="L">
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
  const scripts = `${EPUB.test(b.id) ? `  <script src="/shared/boeken-epub.js?v=${READER_VERSION}" defer></script>\n` : ''}  <script>
  (function () {
    try {
      var pos = JSON.parse(localStorage.getItem('openaec-boeken-positie') || '{}') || {};
      var p = pos[${JSON.stringify(b.id)}] && pos[${JSON.stringify(b.id)}].p;
      var a = document.getElementById('bk-resume');
      if (p > 1 && a) { a.href += '&p=' + p + (pos[${JSON.stringify(b.id)}].side ? '&zijde=' + pos[${JSON.stringify(b.id)}].side : ''); a.textContent = a.getAttribute('data-tpl').replace('{p}', p); a.hidden = false; }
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

// Alle 3D-modellen uit de boeken op één pagina; de gegevens komen uit scripts/build-boek3d.cjs.
const MODELS = path.join(ROOT, 'data', 'leesboeken', '3d');
const modelsOf = id => { const f = path.join(MODELS, id + '.json'); return fs.existsSync(f) ? Object.entries(JSON.parse(fs.readFileSync(f, 'utf8')).figuren) : []; };
// Engelse en Duitse namen van de boeken en van de 3D-modellen, voor de overzichten; op de boekpagina blijft de oorspronkelijke titel staan.
const ENGLISH = {
  'gugel-platen': 'Architectural Form (plates)', 'gugel-tekst': 'Architectural Form (text volume)', bosboom: 'Brief Instruction on the Five Columns', zwiers: 'Timber Construction', paneeldeuren: 'Panel Doors',
  potma: 'Steel Structures: Theory, Calculation and Execution', 'gbv-1950': 'Reinforced Concrete Code G.B.V. 1950', 'vb-1974': 'Concrete Code VB 1974/1984 (NEN 3880)', entstehung: 'The Structural Calculation: Origin, Consequences and Checking',
  'vandepitte-1': 'Analysis of Structures, volume I', 'vandepitte-2': 'Analysis of Structures, volume II', 'vandepitte-3': 'Analysis of Structures, volume III',
};
const GERMAN = {
  'gugel-platen': 'Architektonische Formenlehre (Tafeln)', 'gugel-tekst': 'Architektonische Formenlehre (Textband)', bosboom: 'Kurzer Unterricht von den fünf Säulen', zwiers: 'Holzkonstruktionen', paneeldeuren: 'Füllungstüren',
  potma: 'Stahlkonstruktionen: Theorie, Berechnung und Ausführung', 'gbv-1950': 'Stahlbetonvorschriften G.B.V. 1950', 'vb-1974': 'Betonvorschriften VB 1974/1984 (NEN 3880)',
  'vandepitte-1': 'Berechnung von Tragwerken, Band I', 'vandepitte-2': 'Berechnung von Tragwerken, Band II', 'vandepitte-3': 'Berechnung von Tragwerken, Band III',
};
const bookName = (o, lang) => lang === 'nl' ? o.x.title : o.b.id.startsWith('wattjes-') ? kies(lang, '', 'Construction of Buildings, volume ', 'Konstruktion von Gebäuden, Band ') + o.b.id.slice(8) : kies(lang, {}, ENGLISH, GERMAN)[o.b.id] || o.x.title;
const translations = (f, lang) => { const p = path.join(ROOT, 'data', 'leesboeken', 'vertaling', `${f}.${lang}.json`); return lang === 'en' || fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, 'utf8')) : {}; };
const modelNames = {}, namesIn = (f, lang) => modelNames[f + lang] ||= translations(f, lang);
// 'Plaat V · 6 · Deuren' wordt 'Plate V · 6 · Doors'; de tweelingbroer hiervan staat in shared/boek3d/laden.js. Een titel die nog niet in het Duits is, blijft Engels.
function modelName(id, label, lang) {
  const d = label.split(' · '), k = d.pop(), f = id === 'gugel-platen' ? id : 'titels';
  for (const [taal, plaat] of [['de', 'Tafel '], ['en', 'Plate ']].slice(lang === 'de' ? 0 : 1)) {
    const l = namesIn(f, taal);
    if (l[label]) return l[label];
    if (l[k]) return [...d.map(x => x.replace(/^Plaat /, plaat)), l[k]].join(' · ');
  }
  throw new Error(`Engelse titel ontbreekt in data/leesboeken/vertaling/: ${id}: ${label}`);
}
// Alleen Duitse pagina's laden de Duitse teksten voor de scripts.
const germanScript = lang => lang === 'de' ? `  <script src="/shared/boek3d/duits.js?v=${READER_VERSION}"></script>\n` : '';
function modelsPage(data, lang, c) {
  const t = TXT[lang], nl = lang === 'nl', rel = 'academy/bibliotheek/modellen/', url = `${ORIGIN}${t.prefix}/${rel}`;
  const books = data.books.map(b => ({ b, x: b[lang], models: modelsOf(b.id) })).filter(o => o.models.length);
  const total = books.reduce((n, o) => n + o.models.length, 0);
  const title = kies(lang, '3D-modellen uit de bouwkundeboeken | OpenAEC Bibliotheek', '3D models from the building books | OpenAEC Library', '3D-Modelle aus alten Baufachbüchern | OpenAEC Bibliothek');
  const desc = kies(lang, `${total} tekeningen uit oude bouwkundeboeken als 3D-model: metselverbanden, gewelven, trappen, kappen, houtverbindingen en de klassieke orden. Draai, doorsnijd en download ze.`,
    `${total} drawings from old Dutch building books as 3D models: brick bonds, vaults, stairs, roofs, timber joints and the classical orders. Turn, section and download them.`,
    `${fmt(total, lang)} Zeichnungen aus alten niederländischen Baufachbüchern als 3D-Modell: Mauerverbände, Gewölbe, Treppen, Dächer, Holzverbindungen und Säulenordnungen. Drehen, schneiden und herunterladen.`);
  const name = kies(lang, '3D-modellen', '3D models', '3D-Modelle');
  const ldObj = { '@context': 'https://schema.org', '@graph': [
    { '@type': 'CollectionPage', '@id': url, url, name, description: desc, inLanguage: lang, isAccessibleForFree: true, publisher: PUBLISHER },
    breadcrumbLd([{ name: 'Home', url: `${ORIGIN}${t.prefix}/` }, { name: t.academy, url: `${ORIGIN}${t.over}/academy/` }, { name: t.books, url: `${ORIGIN}${libraryUrl(t)}` }, { name, url }]),
  ] };
  const card = (id, [file, label]) => {
    const n = file.replace(/\.\w+$/, ''), num = n.slice(5).replace(/_+$/, '');
    return `<a class="m3-kaart" href="${readerUrl(t, id)}&amp;p=${parseInt(n, 10)}&amp;zijde=${n[3]}" data-file="${esc(file)}"${nl ? '' : ` data-nl="${esc(label)}"`}><img src="/data/leesboeken/3d/beeld/${id}/${encodeURIComponent(n)}.webp?v=${READER_VERSION}" alt="" width="300" height="230" loading="lazy"><strong>${num ? `Fig. ${esc(num)}. ` : ''}${esc(nl ? label : modelName(id, label, lang))}</strong></a>`;
  };
  const main = `${wikiBar(t, c, [{ href: `${t.over}/academy/`, label: t.academy }, { href: libraryUrl(t), label: t.books }, { label: name }])}

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label">${t.pill}</p>
      <h1>${name}</h1>
      <p class="lead">${kies(lang, `${total} tekeningen uit de boeken, ruimtelijk nagebouwd. Klik op een model om het te draaien en door te snijden.`, `${total} drawings from the books, rebuilt in 3D. Click a model to turn it and cut it open.`, `${fmt(total, lang)} Zeichnungen aus den Büchern, räumlich nachgebaut. Klicken Sie auf ein Modell, um es zu drehen und aufzuschneiden.`)}</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="bk-wrap m3" id="m3" data-lang="${lang}" data-version="${READER_VERSION}">
      <p class="m3-nota"><strong>${kies(lang, 'Concept, eerste versie.', 'Draft, first version.', 'Entwurf, erste Fassung.')}</strong> ${kies(lang, 'De modellen zijn met AI uit de tekeningen gehaald en kloppen nog niet overal. Zie je een fout? Open het model, klik op het onderdeel en kies Feedback.', 'The models were made from the drawings with AI and are not correct everywhere yet. Do you see a mistake? Open the model, click the part and choose Feedback.', 'Die Modelle wurden mithilfe von KI aus den Zeichnungen abgeleitet und stimmen noch nicht überall. Sehen Sie einen Fehler? Öffnen Sie das Modell, klicken Sie auf das Bauteil und wählen Sie Feedback.')}</p>
      <p>${kies(lang, 'De modellen volgen de tekening in het boek. Maten die niet op de tekening staan, zijn geschat. Elk model is te downloaden als IFCX, het open bestandsformaat voor bouwmodellen.', 'The models follow the drawing in the book. Dimensions that the drawing does not give are estimates. Every model can be downloaded as IFCX, the open file format for building models.', 'Die Modelle folgen der Zeichnung im Buch. Maße, die nicht in der Zeichnung stehen, sind geschätzt. Jedes Modell können Sie als IFCX herunterladen, das offene Dateiformat für Bauwerksmodelle.')}</p>
      <div class="bk-filter m3-filter" role="search" hidden>
        <input type="search" id="m3-zoek" aria-label="${kies(lang, 'Zoek een model', 'Search models', 'Modell suchen')}" placeholder="${kies(lang, 'Zoek, bijvoorbeeld trap of kruisgewelf', 'Search, for example stairs or groin vault', 'Suchen, z. B. Treppe oder Kreuzgewölbe')}">
        <select id="m3-boek" aria-label="${kies(lang, 'Boek', 'Book', 'Buch')}"><option value="">${kies(lang, 'Alle boeken', 'All books', 'Alle Bücher')}</option>${books.map(o => `<option value="${o.b.id}">${esc(shortTitle(o, lang))} (${o.models.length})</option>`).join('')}</select>
      </div>
      <p class="bk-count" id="m3-tel" aria-live="polite"></p>
${books.map(o => `      <section class="m3-boek" id="m3-${o.b.id}" data-boek="${o.b.id}" data-titel="${esc(o.x.title + ' ' + o.x.desc)}">
        <h2>${esc(bookName(o, lang))}</h2>
        <p>${esc(o.x.desc)}${nl || bookName(o, lang) === o.x.title ? '' : ` ${kies(lang, '', 'Dutch title', 'Niederländischer Titel')}: <span lang="nl">${esc(o.x.title)}</span>.`} <a href="${readerUrl(t, o.b.id)}">${t.readThis}</a></p>
        <div class="m3-rij">
${o.models.map(m => '          ' + card(o.b.id, m)).join('\n')}
        </div>
      </section>`).join('\n')}
      <noscript><p>${kies(lang, 'Voor de 3D-weergave is JavaScript nodig. Zonder JavaScript opent een model de bladzijde in het boek.', 'The 3D view needs JavaScript.', 'Für die 3D-Ansicht ist JavaScript nötig. Ohne JavaScript öffnet ein Modell die Seite im Buch.')}</p></noscript>
    </div>
  </div></section>`;
  const scripts = `${germanScript(lang)}  <script src="/shared/boek3d/laden.js?v=${READER_VERSION}"></script>\n  <script src="/shared/boek3d/modellen.js?v=${READER_VERSION}"></script>\n`;
  return shell({ t, c, rel, headHtml: head({ t, c, title, desc, rel, extraLd: ldObj }).replace('</head>', `<link rel="stylesheet" href="/shared/boek3d/viewer.css?v=${READER_VERSION}">\n</head>`), main, scripts });
}

// Alle tekeningen van een boek: bestand, maat, figuurnummers, bijschrift, naam van het 3D-model en of er een vectorversie is.
function platesOf(id) {
  const f = path.join(ROOT, 'data', 'leesboeken', 'opmaak', id + '.json');
  if (!fs.existsSync(f)) return [];
  const o = JSON.parse(fs.readFileSync(f, 'utf8')), models = Object.fromEntries(modelsOf(id)), vectors = new Set(o.vectors || []), out = [];
  for (const [pid, blocks] of Object.entries(o.pages)) for (const b of blocks) {
    const fig = b[0] === 'f' && o.figures[b[1]];
    if (fig) out.push([b[1], fig[0][0], fig[0][1], fig[1], String(b[2] || '').replace(/\s+/g, ' ').slice(0, 160), models[b[1]] || '', vectors.has(b[1]) ? 1 : 0]);
  }
  const seen = new Set(out.map(x => x[0]));
  for (const [file, [size, nums]] of Object.entries(o.figures)) if (!seen.has(file)) out.push([file, size[0], size[1], nums, '', models[file] || '', vectors.has(file) ? 1 : 0]);
  // Titelbladen voorin zijn geen tekeningen.
  const title = x => parseInt(x[0], 10) < 9 && !x[3].length && !x[4] && !x[5];
  return out.filter(x => !title(x)).sort((a, b) => a[0].slice(0, 4).localeCompare(b[0].slice(0, 4)));
}
const shortTitle = (o, lang) => o.b.id.startsWith('wattjes-') ? 'Wattjes ' + o.b.id.slice(8) + ': ' + o.x.desc.replace(/\.$/, '') : bookName(o, lang);
function platesPage(data, lang, c) {
  const t = TXT[lang], nl = lang === 'nl', rel = 'academy/bibliotheek/tekeningen/', url = `${ORIGIN}${t.prefix}/${rel}`;
  const books = data.books.map(b => ({ b, x: b[lang], n: PLATES[b.id].length, m: modelsOf(b.id).length })).filter(o => o.n);
  const total = books.reduce((n, o) => n + o.n, 0), models = books.reduce((n, o) => n + o.m, 0);
  const name = kies(lang, 'Tekeningen en 3D-modellen', 'Drawings and 3D models', 'Zeichnungen und 3D-Modelle');
  const title = kies(lang, 'Tekeningen en 3D-modellen per boek | OpenAEC Bibliotheek', 'Drawings and 3D models per book | OpenAEC Library', 'Zeichnungen und 3D-Modelle nach Buch | OpenAEC Bibliothek');
  const desc = kies(lang, `${total} tekeningen uit oude bouwkundeboeken, per boek bij elkaar en doorzoekbaar. Van ${models} tekeningen is er een 3D-model.`, `${total} drawings from old Dutch building books, grouped per book and searchable. ${models} of them have a 3D model.`, `${fmt(total, lang)} Zeichnungen aus alten niederländischen Baufachbüchern, nach Büchern geordnet und durchsuchbar. Zu ${fmt(models, lang)} Zeichnungen gibt es ein 3D-Modell.`);
  const ldObj = { '@context': 'https://schema.org', '@graph': [
    { '@type': 'CollectionPage', '@id': url, url, name, description: desc, inLanguage: lang, isAccessibleForFree: true, publisher: PUBLISHER },
    breadcrumbLd([{ name: 'Home', url: `${ORIGIN}${t.prefix}/` }, { name: t.academy, url: `${ORIGIN}${t.over}/academy/` }, { name: t.books, url: `${ORIGIN}${libraryUrl(t)}` }, { name, url }]),
  ] };
  const main = `${wikiBar(t, c, [{ href: `${t.over}/academy/`, label: t.academy }, { href: libraryUrl(t), label: t.books }, { label: name }])}

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label">${t.pill}</p>
      <h1>${name}</h1>
      <p class="lead">${desc}</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="bk-wrap m3" id="pl" data-lang="${lang}" data-version="${READER_VERSION}" data-lezer="${libraryUrl(t)}lezen/?boek=">
      <div class="bk-filter m3-filter" role="search" hidden>
        <select id="pl-boek" aria-label="${kies(lang, 'Boek', 'Book', 'Buch')}"><option value="">${kies(lang, 'Kies een boek', 'Choose a book', 'Buch auswählen')}</option>${books.map(o => `<option value="${o.b.id}">${esc(shortTitle(o, lang))} (${o.n})</option>`).join('')}</select>
      </div>
      <div class="bk-filter pl-extra" id="pl-extra" hidden>
        <input type="search" id="pl-zoek" aria-label="${kies(lang, 'Zoek in de tekeningen van dit boek', 'Search the drawings of this book', 'In den Zeichnungen dieses Buches suchen')}" placeholder="${kies(lang, 'Zoek op woord of figuurnummer', 'Search by Dutch word or figure number', 'Wort oder Nummer der Abbildung')}">
        <label id="pl-alleen"><input type="checkbox" id="pl-3d"> ${kies(lang, 'Alleen met 3D-model', 'Only with a 3D model', 'Nur mit 3D-Modell')}</label>
        <button type="button" class="btn btn-secondary btn-sm" id="pl-zip">${kies(lang, 'Alle tekeningen: SVG en IFCCAD (ZIP)', 'All drawings: SVG and IFCCAD (ZIP)', 'Alle Zeichnungen: SVG und IFCCAD (ZIP)')}</button>
      </div>
      <p class="bk-count" id="pl-tel" aria-live="polite"></p>
      <ul class="pl-boeken" id="pl-boeken">
${books.map(o => `        <li><a href="${libraryUrl(t)}tekeningen/?boek=${o.b.id}">${esc(shortTitle(o, lang))} <span>${o.n}${o.m ? `, ${o.m} in 3D` : ''}</span></a></li>`).join('\n')}
      </ul>
      <div class="m3-rij" id="pl-rij"></div>
      <noscript><p>${kies(lang, 'Voor dit overzicht is JavaScript nodig. De tekeningen staan ook in de boeken zelf.', 'This overview needs JavaScript. The drawings are also in the books themselves.', 'Für diese Übersicht ist JavaScript nötig. Die Zeichnungen stehen auch in den Büchern selbst.')}</p></noscript>
    </div>
  </div></section>`;
  const scripts = `${germanScript(lang)}  <script src="/shared/boek3d/laden.js?v=${READER_VERSION}"></script>\n  <script src="/shared/boek-ifccad.js?v=${READER_VERSION}"></script>\n  <script src="/shared/boek3d/platen.js?v=${READER_VERSION}"></script>\n`;
  return shell({ t, c, rel, headHtml: head({ t, c, title, desc, rel, extraLd: ldObj }).replace('</head>', `<link rel="stylesheet" href="/shared/boek3d/viewer.css?v=${READER_VERSION}">\n</head>`), main, scripts });
}

// De knop naar de tekeningen op elke boektegel van de (verder met de hand geschreven) bibliotheekpagina.
function tileButtons(html, t) {
  const met3d = kies(t.lang, 'Tekeningen en 3D', 'Drawings and 3D', 'Zeichnungen und 3D'), alleen2d = kies(t.lang, 'Tekeningen', 'Drawings', 'Zeichnungen');
  return html.replace(/(<a class="bi-lees" href="[^"]*lezen\/\?boek=([a-z0-9-]+)">[^<]*<\/a>)(?:<a data-tekeningen[^>]*>[^<]*<\/a>)?/g, (m, read, id) => {
    const n = PLATES[id]?.length, m3 = modelsOf(id).length;
    const [href, label] = PAGE_3D[id] ? [`${t.over}/${PAGE_3D[id]}`, met3d] : [`${libraryUrl(t)}tekeningen/?boek=${id}`, m3 ? met3d : alleen2d];
    return read + (n || PAGE_3D[id] ? `<a data-tekeningen href="${href}">${label}</a>` : '');
  });
}

// Formules uit de rekenboeken: een overzicht dat in alle boeken zoekt en een pagina per boek. De gegevens staan in content/formules/<boek>.js.
const { mathml } = require('./mathml');
const FORMULAS = path.join(ROOT, 'content', 'formules');
const formulaBooks = () => fs.readdirSync(FORMULAS).filter(f => f.endsWith('.js')).sort().map(f => require(path.join(FORMULAS, f)));
// Zoeklijst voor het overzicht: per formule [boek, id, titel NL, titel EN, onderwerp NL, onderwerp EN].
const formulaIndex = () => JSON.stringify(formulaBooks().flatMap(o => o.formules.map(f => [o.boek, f.id, f.nl[0], f.en[0], ...o.onderwerpen[f.o]]))).replace(/\],\[/g, '],\n[') + '\n';
const indexVersion = () => require('crypto').createHash('sha1').update(formulaIndex()).digest('hex').slice(0, 10);
function formulasPage(data, lang, c, only) {
  const t = TXT[lang], nl = lang === 'nl', k = nl ? 0 : 1, home = 'academy/bibliotheek/formules/', rel = home + (only ? only + '/' : ''), url = `${ORIGIN}${t.prefix}/${rel}`;
  const books = formulaBooks().filter(o => !only || o.boek === only).map(o => ({ ...o, x: data.books.find(b => b.id === o.boek)[lang] })), total = books.reduce((n, o) => n + o.formules.length, 0);
  const overview = nl ? 'Formules' : 'Formulas', bookName = only && books[0].x.title + (books[0].x.volume ? ` ${books[0].x.volume}` : ''), name = only ? (nl ? `Formules uit ${bookName}` : `Formulas from ${bookName}`) : overview;
  const title = only ? `${name} | OpenAEC` : nl ? 'Formules uit de constructieboeken | OpenAEC Bibliotheek' : 'Formulas from the structural engineering books | OpenAEC Library';
  const from = only ? bookName : nl ? 'oude constructieboeken' : 'old structural engineering books';
  const desc = nl ? `${total} formules uit ${from}, met uitleg, eenheden en een rekenveld. Elke formule verwijst naar de bladzijde in het boek.` : `${total} formulas from ${from}, with explanation, units and a calculator. Every formula links to its page in the book.`;
  const crumbs = [{ name: 'Home', url: `${ORIGIN}${t.prefix}/` }, { name: t.academy, url: `${ORIGIN}${t.over}/academy/` }, { name: t.books, url: `${ORIGIN}${libraryUrl(t)}` }, { name: overview, url: `${ORIGIN}${t.prefix}/${home}` }];
  if (only) crumbs.push({ name: bookName, url });
  const ldObj = { '@context': 'https://schema.org', '@graph': [
    { '@type': 'CollectionPage', '@id': url, url, name, description: desc, inLanguage: lang, isAccessibleForFree: true, publisher: PUBLISHER },
    breadcrumbLd(crumbs),
  ] };
  const num = v => nl ? String(v).replace('.', ',') : String(v);
  const card = (o, f) => {
    const tex = nl ? f.tex : f.tex.replace(/\{,\}/g, '.'), m = (s, b) => mathml(s, b), vb = f.vb && f.vb[0];
    return `<article class="fm-kaart" id="${o.boek}-${f.id}"><h3>${esc(f[lang][0])}</h3><div class="fm-tex">${m(tex, true)}</div>${f[lang][1] ? `<p>${esc(f[lang][1])}</p>` : ''}${f.let ? `<p class="fm-let">${esc(f.let[k])}</p>` : ''}
          ${!f.reken ? `<ul class="fm-sym">${f.sym.map(s => `<li>${m(s[0], false)} ${esc(s[3 + k])}${s[2] ? ` <i>(${esc(s[2])})</i>` : ''}</li>`).join('')}</ul>` : `<form data-reken="${esc(f.reken)}" data-eenheid="${esc(f.uit[1])}" autocomplete="off">${f.sym.map(s => `<label><span>${m(s[0], false)} ${esc(s[3 + k])}${s[2] ? ` <i>(${esc(s[2])})</i>` : ''}</span><input name="${s[1]}" inputmode="decimal" value="${vb ? num(vb[s[1]]) : ''}"></label>`).join('')}<div class="fm-uit"><span>${m(f.uit[0], false)}</span><output>–</output></div></form>`}
          <p class="fm-voet"><a href="${readerUrl(t, o.boek)}&amp;p=${parseInt(f.p, 10)}&amp;zijde=${f.p[3]}">${esc(/^blz\./.test(f.nr) ? (nl ? f.nr.replace('blz.', 'Bladzijde') : f.nr.replace('blz.', 'Page').replace('geval', 'case')) : (nl ? 'Nr. ' : 'No. ') + f.nr)} ${nl ? 'in het boek' : 'in the book'}</a><button type="button" data-tex="${esc(tex)}">${nl ? 'Kopieer LaTeX' : 'Copy LaTeX'}</button></p></article>`;
  };
  const groups = books.flatMap(o => Object.entries(o.onderwerpen).map(([id, names]) => ({ o, id: `fm-${o.boek}-${id}`, name: names[k], list: o.formules.filter(f => f.o === id) })));
  const main = `${wikiBar(t, c, [{ href: `${t.over}/academy/`, label: t.academy }, { href: libraryUrl(t), label: t.books }, ...(only ? [{ href: `${t.prefix}/${home}`, label: overview }, { label: bookName }] : [{ label: overview }])])}

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label">${t.pill}</p>
      <h1>${esc(name)}</h1>
      <p class="lead">${nl ? `${total} formules uit ${only ? 'dit boek' : 'de constructieboeken'}, met een veld om ze zelf na te rekenen.` : `${total} formulas from ${only ? 'this book' : 'the structural engineering books'}, each with fields to work it out yourself.`}</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="bk-wrap" id="fm" data-lang="${lang}"${only ? '' : ` data-index="/data/formules.json?v=${indexVersion()}"`}>
      <p class="bi-notice"><strong>${nl ? 'Historische formules.' : 'Historical formulas.'}</strong> ${nl ? 'Ze gebruiken de eenheden en veiligheden van toen, in de oudere boeken nog kg, cm en ton. Reken een constructie van nu volgens de Eurocode.' : 'They use the units and safety factors of their time; the older books still use kg, cm and tonnes. Design present-day structures to the Eurocodes.'}</p>
      <div class="bk-filter fm-filter" role="search" hidden>
        <input type="search" id="fm-zoek" aria-label="${nl ? 'Zoek een formule' : 'Search formulas'}" placeholder="${nl ? 'Zoek, bijvoorbeeld knik of doorbuiging' : 'Search, for example buckling or deflection'}">
        ${only ? `<select id="fm-onderwerp" aria-label="${nl ? 'Onderwerp' : 'Subject'}"><option value="">${nl ? 'Alle onderwerpen' : 'All subjects'}</option>${groups.map(g => `<option value="${g.id}">${esc(g.name)} (${g.list.length})</option>`).join('')}</select>` : ''}
      </div>
      <p class="bk-count" id="fm-tel" aria-live="polite"></p>
${only ? groups.map(g => `      <section class="fm-groep" id="${g.id}">
        <h2>${esc(g.name)}</h2>
        <div class="fm-rij">
          ${g.list.map(f => card(g.o, f)).join('\n          ')}
        </div>
      </section>`).join('\n') : `      <ul class="fm-treffers" id="fm-treffers" hidden></ul>
${books.map(o => `      <section class="fm-boek">
        <h2><a href="${t.prefix}/${home}${o.boek}/">${esc(o.x.title)}${o.x.volume ? ` ${esc(o.x.volume)}` : ''}</a></h2>
        <p>${o.formules.length} ${overview.toLowerCase()}. <a href="${readerUrl(t, o.boek)}">${t.readThis}</a></p>
        <ul class="fm-onderwerpen">${groups.filter(g => g.o === o).map(g => `<li><a href="${t.prefix}/${home}${o.boek}/#${g.id}">${esc(g.name)} <span>${g.list.length}</span></a></li>`).join('')}</ul>
      </section>`).join('\n')}`}
      <noscript><p>${nl ? 'Voor zoeken en narekenen is JavaScript nodig.' : 'Searching and calculating need JavaScript.'}</p></noscript>
    </div>
  </div></section>`;
  const scripts = `  <script src="/shared/boek-formules.js?v=${READER_VERSION}"></script>\n`, langs = ['nl', 'en'];
  return shell({ t, c, rel, langs, headHtml: head({ t, c, title, desc, rel, langs, extraLd: ldObj }).replace('</head>', `<link rel="stylesheet" href="/shared/boek-formules.css?v=${READER_VERSION}">\n</head>`), main, scripts });
}

function readerPage(data, lang, c) {
  const t = TXT[lang], u = t.ui, rel = 'academy/bibliotheek/lezen/';
  const btn = (id, ic, label, extra = '') => `<button type="button" class="bl-btn" id="${id}" aria-label="${esc(label)}" title="${esc(label)}"${extra}>${icon(ic)}</button>`;
  const headHtml = head({ t, c, title: t.readerTitle, desc: t.readerDesc, rel, robots: 'noindex, follow', wiki: false });
  return `${headHtml}
<body class="bl-body">
  <div class="bl-app" id="bl-app" data-lang="${lang}" data-data="/data/boeken.json?v=${data.sha.slice(0, 10)}-${READER_VERSION}" data-edition="${READER_VERSION}" data-books="${libraryUrl(t)}">
    <header class="bl-top">
      <a class="bl-back" id="bl-back" href="${libraryUrl(t)}">${icon('back')}<span>${t.backShort}</span></a>
      <div class="bl-heading">
        <h1 id="bl-title">${t.readerH1}</h1>
        <p id="bl-author"></p>
      </div>
      <a class="bl-back" id="bl-read" hidden>${kies(lang, 'Leesstand', 'Reading view', 'Leseansicht')}</a>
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
        <a class="bl-btn" id="bl-info" href="${libraryUrl(t)}" aria-label="${esc(u.info)}" title="${esc(u.info)}">${icon('info')}</a>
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
${germanScript(lang)}  <script src="/shared/boeken-epub.js?v=${READER_VERSION}"></script>
  <script src="/shared/boek3d/laden.js?v=${READER_VERSION}"></script>
  <script src="/shared/boek-ifccad.js?v=${READER_VERSION}"></script>
  <script src="/shared/boeken-tekst.js?v=${READER_VERSION}"></script>
  <script src="/shared/boeken-lezer.js?v=${READER_VERSION}"></script>
</body>
</html>
`;
}

// ---------- uitvoeren ----------

const data = buildData();
let written = writeData(data) ? 1 : 0;
const PLATES = Object.fromEntries(data.books.map(b => [b.id, platesOf(b.id)]));
for (const [id, l] of Object.entries(PLATES)) if (l.length && write(`data/leesboeken/platen/${id}.json`, '[\n' + l.map(x => JSON.stringify(x)).join(',\n') + '\n]\n')) written++;
const pages = [];
for (const lang of LANGS) {
  const c = chrome(lang);
  const pre = lang === 'nl' ? '' : lang + '/';
  pages.push([`${pre}academy/bibliotheek/lezen/index.html`, readerPage(data, lang, c)]);
  pages.push([`${pre}academy/bibliotheek/modellen/index.html`, modelsPage(data, lang, c)]);
  pages.push([`${pre}academy/bibliotheek/tekeningen/index.html`, platesPage(data, lang, c)]);
  pages.push([`${pre}academy/bibliotheek/index.html`, tileButtons(read(`${pre}academy/bibliotheek/index.html`), TXT[lang])]);
  if (lang !== 'de') pages.push([`${pre}academy/bibliotheek/formules/index.html`, formulasPage(data, lang, c)]);
  if (lang !== 'de') for (const o of formulaBooks()) pages.push([`${pre}academy/bibliotheek/formules/${o.boek}/index.html`, formulasPage(data, lang, c, o.boek)]);
  for (const b of data.books) pages.push([`${pre}academy/bibliotheek/${b.id}/index.html`, bookPage(data, b, lang, c)]);
}
for (const [rel, html] of pages) if (write(rel, html)) written++;
if (write('data/formules.json', formulaIndex())) written++;

// Mappen van boeken die niet meer bestaan opruimen (alleen wat dit script zelf maakte).
for (const pre of ['', 'en/', 'de/']) {
  const dir = path.join(ROOT, pre, 'academy', 'bibliotheek');
  const keep = new Set(['lezen', 'modellen', 'tekeningen', 'formules', ...data.books.map(b => b.id)]);
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (!e.isDirectory() || keep.has(e.name)) continue;
    const f = path.join(dir, e.name, 'index.html');
    if (fs.existsSync(f) && fs.readFileSync(f, 'utf8').includes(MARK)) {
      fs.rmSync(path.join(dir, e.name), { recursive: true, force: true });
      console.log(`  verwijderd: ${pre}academy/bibliotheek/${e.name}/`);
    }
  }
}

console.log(`open-books ${data.sha.slice(0, 7)} (${data.date}): ${data.books.length} boeken, ${data.totalPages} pagina's`);
for (const b of data.books) console.log(`  ${b.id.padEnd(14)} ${String(b.pages).padStart(4)}  ${b.nl.title}${b.excluded ? `   (${b.excluded.length} overgeslagen)` : ''}`);
console.log(`${pages.length} pagina's, ${written} bestand(en) gewijzigd`);
