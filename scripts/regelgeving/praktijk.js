'use strict';

/**
 * Bbl in de praktijk: the practical handbook under /wiki/regelgeving/praktijk/.
 *
 * Every chapter is one file, content/bbl-praktijk/<slug>.html: a JSON header in
 * an HTML comment, then the body. Two short codes tie the text to the decree:
 *
 *   [[4.26]]             link to the article, shown as "artikel 4.26"
 *   [[4.26|de tabel]]    the same with its own link text
 *   {{4.26|0,8 m}}       a value from article 4.26, linked to that article
 *   {{4.146|10|10%}}     the value as it stands in the text, and how to show it
 *
 * A photo is one line, <!--foto: naam.jpg | alt-tekst | bijschrift-->. The file is
 * in shared/assets/wiki-fotos/, its maker and licence in data/wiki-fotos.json.
 *
 * The build stops when a photo or its credit is missing, when an article does not exist or no longer applies, or when
 * a value is not found in that article. So after an amendment of the Bbl
 * (--fetch) the build names every number that has to be looked at again.
 */

const fs = require('fs');
const AI = require('../../content/ai-skills.js');
const skillsLine = (slug) => {
  const used = AI.bij('kennis', `/wiki/regelgeving/praktijk/${slug}/`);
  return used.length ? `<p><strong>Toetsen met AI?</strong> Dit hoofdstuk zit in de AI-skill ${used.map((s) => `<a href="/academy/ai-skills/${s.id}/">${s.t[0]}</a>`).join(' en ')}.</p>` : '';
};
const path = require('path');
const A = require('./afleiding');
const { esc, escAttr } = require('./model');

const URL_BASE = '/wiki/regelgeving/praktijk/';
const H2 = ['kort', 'eisen', 'toepassen', 'voorbeeld', 'valkuilen', 'checklist'];
const H2_TITLES = { kort: 'In het kort', eisen: 'De eisen', toepassen: 'Zo pas je het toe', voorbeeld: 'Voorbeeld', valkuilen: 'Valkuilen', checklist: 'Checklist' };

const norm = s => s.replace(/[\u00a0\u202f]/g, ' ').replace(/\s+/g, ' ').trim();

/** All text of an article, table cells included, one string per block or cell. */
function articleTexts(art) {
  const out = [];
  const visit = n => {
    if (typeof n === 'string') out.push(norm(A.text(n)));
    else if (Array.isArray(n)) n.forEach(visit);
    else if (n && typeof n === 'object') for (const [k, v] of Object.entries(n)) if (!['t', 'a', 'n', 'cs', 'rs', 'vd'].includes(k)) visit(v);
  };
  visit(art.inhoud);
  return out;
}

/** Width and height from the frame header of a JPEG. */
function jpegSize(file) {
  const b = fs.readFileSync(file);
  for (let i = 2; i < b.length - 9;) {
    if (b[i] !== 0xff) { i++; continue; }
    const m = b[i + 1];
    if (m >= 0xc0 && m <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(m)) return { h: b.readUInt16BE(i + 5), w: b.readUInt16BE(i + 7) };
    i += 2 + b.readUInt16BE(i + 2);
  }
  throw new Error(`${file}: geen maten gevonden, is dit een jpg?`);
}

/** A photo with its caption, maker and licence. */
function photo(root, name, alt, caption) {
  const file = path.join(root, 'shared', 'assets', 'wiki-fotos', name);
  const c = JSON.parse(fs.readFileSync(path.join(root, 'data', 'wiki-fotos.json'), 'utf8'))[name];
  if (!fs.existsSync(file)) throw new Error(`foto ${name} bestaat niet`);
  if (!c || !c.by || !c.license || !c.source) throw new Error(`data/wiki-fotos.json: maker, licentie of bron ontbreekt voor ${name}`);
  if (!alt || !caption) throw new Error(`foto ${name}: alt-tekst of bijschrift ontbreekt`);
  const { w, h } = jpegSize(file);
  const license = c.licenseUrl ? `<a href="${escAttr(c.licenseUrl)}" rel="license noopener">${esc(c.license)}</a>` : esc(c.license);
  return `<figure class="pk-foto${h > w ? ' is-hoog' : ''}"><img src="/shared/assets/wiki-fotos/${name}" alt="${escAttr(alt)}" width="${w}" height="${h}" loading="lazy" decoding="async"><figcaption>${caption} <small>Foto: <a href="${escAttr(c.source)}" rel="noopener">${esc(c.by)}</a>, ${license}</small></figcaption></figure>`;
}

function readChapters(root, ix) {
  const dir = path.join(root, 'content', 'bbl-praktijk');
  if (!fs.existsSync(dir)) return [];
  const texts = {};
  const errors = [];
  const chapters = fs.readdirSync(dir).filter(f => f.endsWith('.html')).map(file => {
    const raw = fs.readFileSync(path.join(dir, file), 'utf8').replace(/\r\n?/g, '\n');
    const m = /^<!--(\{[\s\S]*?\})-->\n/.exec(raw);
    if (!m) throw new Error(`content/bbl-praktijk/${file}: de kop met JSON ontbreekt`);
    const head = JSON.parse(m[1]);
    const used = new Set();
    const article = nr => {
      const art = ix.model.artikelen['art-' + nr];
      if (!art || art.status !== 'goed') { errors.push(`${file}: artikel ${nr} bestaat niet of geldt niet`); return null; }
      used.add(nr);
      return art;
    };
    let values = 0;
    let body = raw.slice(m[0].length)
      .replace(/\[\[([0-9]+\.[0-9]+[a-z]*)(?:\|([^\]]+))?\]\]/g, (all, nr, label) => (article(nr) ? `<a href="${ix.artHref('art-' + nr)}">${label || 'artikel ' + nr}</a>` : all))
      .replace(/\{\{([0-9]+\.[0-9]+[a-z]*)\|([^|}]+)(?:\|([^}]+))?\}\}/g, (all, nr, value, show) => {
        const art = article(nr);
        if (!art) return all;
        texts[nr] = texts[nr] || articleTexts(art);
        const v = norm(A.text(value));
        // not inside a longer number: 0,8 m must not match 10,8 m or 0,85 m
        const re = new RegExp('(^|[^0-9,.])' + v.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '(?![0-9]|[,.][0-9])');
        // a bare number has to fill a table cell on its own
        if (!texts[nr].some(t => (/^[0-9.,]+$/.test(v) ? t === v : re.test(t)))) errors.push(`${file}: "${v}" staat niet in artikel ${nr}`);
        values++;
        return `<a class="pk-val" href="${ix.artHref('art-' + nr)}" title="Artikel ${nr}">${show || value}</a>`;
      });
    body = body.replace(/<!--foto:\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([\s\S]+?)\s*-->/g, (all, name, alt, caption) => {
      try { return photo(root, name, alt, caption); } catch (e) { errors.push(`${file}: ${e.message}`); return all; }
    });
    if (body.includes('<!--foto')) errors.push(`${file}: onleesbare fotoregel`);
    const left = /\[\[|\{\{/.exec(body);
    if (left) errors.push(`${file}: onleesbare verwijzing bij "${body.slice(left.index, left.index + 40)}"`);
    let at = -1;
    for (const id of H2) {
      const i = body.indexOf(`<!--${id}-->`);
      if (i < 0) { errors.push(`${file}: onderdeel <!--${id}--> ontbreekt`); continue; }
      if (i < at) errors.push(`${file}: onderdeel ${id} staat niet op zijn plek`);
      at = i;
      body = body.replace(`<!--${id}-->`, `<h2 id="${id}">${H2_TITLES[id]}</h2>`);
    }
    return Object.assign(head, { slug: file.replace(/\.html$/, ''), body, values, articles: [...used] });
  }).sort((a, b) => a.nr - b.nr);
  if (errors.length) throw new Error('Bbl in de praktijk klopt niet met de wettekst:\n  ' + errors.join('\n  '));
  return chapters;
}

const GROUPS = [
  { id: 'gebouw', t: 'Ruimte en gebruik' },
  { id: 'gezond', t: 'Gezond binnenklimaat' },
  { id: 'veilig', t: 'Constructie en brand' },
  { id: 'techniek', t: 'Energie en installaties' },
  { id: 'proces', t: 'Verbouwen, vergunning en uitvoering' },
];

function side(chapters, current) {
  return `<aside class="rg-side"><details class="rg-nav pk-nav" data-rg-nav open><summary>Hoofdstukken</summary><nav aria-label="Hoofdstukken van het handboek">${GROUPS.map(g => {
    const list = chapters.filter(c => c.groep === g.id);
    return list.length ? `<p class="pk-nav-h">${g.t}</p><ul>${list.map(c => `<li><a href="${URL_BASE}${c.slug}/"${c === current ? ' aria-current="page"' : ''}>${c.nr}. ${esc(c.titel)}</a></li>`).join('')}</ul>` : '';
  }).join('')}</nav></details></aside>`;
}

/** Emits the handbook and returns its URLs. */
function buildPraktijk({ root, ix, P, chrome, emit, notice }) {
  const chapters = readChapters(root, ix);
  if (!chapters.length) return [];
  const version = P.datum(ix.model.meta.versiedatum);
  const crumb = [{ t: 'Wiki', u: '/wiki/' }, { t: 'Regelgeving', u: P.BASE }];
  const note = `<p class="rg-bron"><strong>Let op:</strong> dit is uitleg bij het Bbl, versie van ${version}, geen juridisch advies. ${notice}</p>`;
  const urls = [URL_BASE];

  chapters.forEach((c, i) => {
    const prev = chapters[i - 1];
    const next = chapters[i + 1];
    const link = (x, rel, label) => (x ? `<a rel="${rel}" href="${URL_BASE}${x.slug}/"><span>${label}</span>${x.nr}. ${esc(x.titel)}</a>` : '<span></span>');
    const body = `  <header class="rg-head surface-spot"><div class="rg-head-inner">
    <h1>${esc(c.titel)}</h1>
    <p class="rg-head-lead">${esc(c.lead)}</p>
    ${P.tools('nl', true)}
  </div></header>

  <section class="section rg-section"><div class="container"><div class="rg-layout">
      ${side(chapters, c)}
      <article class="rg-body pk-body">
${c.body.trim()}
        <h2 id="artikelen">Alle artikelen bij dit hoofdstuk</h2>
        <p class="pk-arts">${c.articles.slice().sort((a, b) => a.localeCompare(b, 'nl', { numeric: true })).map(nr => `<a href="${ix.artHref('art-' + nr)}">${nr} <span>${esc(A.text(ix.model.artikelen['art-' + nr].titel || '').replace(/^\((.*)\)$/, '$1'))}</span></a>`).join('')}</p>
        ${skillsLine(c.slug)}
        <nav class="rg-pager" aria-label="Vorige en volgende">${link(prev, 'prev', 'Vorige')}${link(next, 'next', 'Volgende')}</nav>
        ${note}
      </article>
  </div></div></section>`;
    const url = `${URL_BASE}${c.slug}/`;
    emit(`wiki/regelgeving/praktijk/${c.slug}/index.html`, P.page({
      chrome, url, body, crumbs: [...crumb, { t: 'Bbl in de praktijk', u: URL_BASE }, { t: c.titel }],
      title: `${c.titel} — Bbl in de praktijk — OpenAEC Wiki`, description: c.omschrijving,
    }));
    urls.push(url);
  });

  const cards = GROUPS.map(g => {
    const list = chapters.filter(c => c.groep === g.id);
    return list.length ? `<h2 id="${g.id}">${g.t}</h2><ul class="pk-cards">${list.map(c => `<li><a href="${URL_BASE}${c.slug}/"><strong>${c.nr}. ${esc(c.titel)}</strong><span>${esc(c.vraag)}</span></a></li>`).join('')}</ul>` : '';
  }).join('\n    ');
  const body = `  <header class="rg-head surface-spot"><div class="rg-head-inner">
    <h1>Bbl in de <span class="accent">praktijk</span></h1>
    <p class="rg-head-lead">Een praktijkhandboek bij het Bouwbesluit van nu: per onderwerp wat de eis is, hoe je die toepast en waar het vaak misgaat.</p>
    ${P.tools('nl', true)}
  </div></header>

  <section class="section rg-section"><div class="container"><div class="rg-layout">
      ${side(chapters, null)}
      <div class="rg-body pk-body">
    <h2 id="gebruik">Zo gebruik je het handboek</h2>
    <ol class="pk-steps">
      <li><strong>Bepaal de gebruiksfunctie.</strong> Een huis is een woonfunctie. Voor een kantoor of winkel gelden vaak andere waarden.</li>
      <li><strong>Bepaal de situatie.</strong> Nieuwbouw, verbouw of bestaande bouw. Elk hoofdstuk zet ze naast elkaar.</li>
      <li><strong>Zoek het onderwerp</strong> en lees eerst &ldquo;In het kort&rdquo;.</li>
      <li><strong>Klik op het getal.</strong> Elk getal linkt naar het artikel waar het in staat. Daar lees je ook de uitzonderingen.</li>
      <li><strong>Loop de checklist na</strong> voordat je de tekening of berekening de deur uit doet.</li>
    </ol>
    <div class="rg-note"><p><strong>Bouw je een huis voor een particuliere eigenaar?</strong> Dat is een huis in particulier opdrachtgeverschap, of een huis waar de eigenaar zelf gaat wonen. Dan gelden voor een aantal onderwerpen de lichtere eisen van bestaande bouw, of helemaal geen. Dat staat in ${`<a href="${ix.artHref('art-4.9')}">artikel 4.9</a>`}. De hoofdstukken zeggen erbij waar dat speelt.</p></div>
    ${cards}
    <h2 id="controle">Hoe de getallen zijn nagekeken</h2>
    <p>De ${chapters.reduce((n, c) => n + c.values, 0)} getallen met een link worden bij elke bijwerking van deze site automatisch vergeleken met de tekst van het artikel. Wijzigt het Bbl, dan komt het verschil vanzelf boven. De uitleg, de tekeningen en de voorbeelden vallen buiten die controle. Zie je een fout, meld die via de knop Feedback.</p>
    ${note}
      </div>
  </div></div></section>`;
  emit('wiki/regelgeving/praktijk/index.html', P.page({
    chrome, url: URL_BASE, body, crumbs: [...crumb, { t: 'Bbl in de praktijk' }],
    title: 'Bbl in de praktijk: handboek bij het Bouwbesluit — OpenAEC Wiki',
    description: 'Praktijkhandboek bij het Besluit bouwwerken leefomgeving: per onderwerp de eis voor nieuwbouw, verbouw en bestaande bouw, uitleg, een voorbeeld, valkuilen en een checklist.',
  }));
  return urls;
}

module.exports = { buildPraktijk, readChapters, URL_BASE };
