'use strict';

// HTML for the regulation pages under /wiki/regelgeving/: the overview, one
// index page per regulation, the text pages and the viewer. Navigation,
// footer and the version queries of the shared files are copied from an
// existing wiki page, so these pages follow the rest of the wiki.

const fs = require('fs');
const path = require('path');
const A = require('./afleiding');
const { esc, escAttr } = require('./model');
const TABS = require('../academy-tabs');

const ORIGIN = 'https://open-aec.com';
const BASE = '/wiki/regelgeving/';
const ASSET_VERSION = '20261225';
const COURSE = '/academy/bouwbesluit-voor-beginners/';
const MONTHS = ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december'];
const MONTHS_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

function datum(iso, lang) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || '');
  if (!m) return iso || '';
  return `${+m[3]} ${(lang === 'en' ? MONTHS_EN : MONTHS)[+m[2] - 1]} ${m[1]}`;
}

// ── chrome copied from an existing wiki page ─────────────────────────────

function loadChrome(root, lang) {
  const rel = lang === 'en' ? 'en/wiki/stabiliteit/index.html' : 'wiki/stabiliteit/index.html';
  const html = fs.readFileSync(path.join(root, rel), 'utf8').replace(/\r\n?/g, '\n');
  const cut = (from, to, what) => {
    const a = html.indexOf(from);
    const b = html.indexOf(to, a + from.length);
    if (a < 0 || b < 0) throw new Error(`${rel}: ${what} niet gevonden; de regelgevingspagina's nemen dat deel van deze pagina over`);
    return html.slice(a, b);
  };
  const version = file => {
    const m = new RegExp(file.replace(/[.]/g, '\\.') + '\\?v=([0-9A-Za-z]+)').exec(html);
    if (!m) throw new Error(`${rel}: versie van ${file} niet gevonden`);
    return m[1];
  };
  const self = lang === 'en' ? '/en/wiki/stabiliteit/' : '/wiki/stabiliteit/';
  return {
    nav: cut('<div id="shared-nav">', '<main', 'navigatie').trimEnd(),
    footer: cut('<div id="shared-footer">', '</body>', 'footer').trimEnd(),
    bar: cut('<!-- wiki-chrome:start -->', '<!-- wiki-chrome:end -->', 'wikibalk'),
    style: version('/shared/style.css?v=20261229'),
    wikiCss: version('/shared/wiki.css?v=20261225'),
    wikiJs: version('/shared/wiki.js'),
    self,
    other: lang === 'en' ? '/wiki/stabiliteit/' : '/en/wiki/stabiliteit/',
  };
}

function wikiBar(chrome, crumbs, lang) {
  const items = crumbs.map((c, i) => (i === crumbs.length - 1
    ? `<li aria-current="page">${esc(c.t)}</li>`
    : `<li><a href="${escAttr(c.u)}">${esc(c.t)}</a></li>`)).join('');
  let bar = chrome.bar.replace(/<ol>[\s\S]*?<\/ol>/, `<ol>${items}</ol>`);
  bar = bar.replace(/<span class="wiki-by">[\s\S]*?<\/span>/, '');
  return bar + '<!-- wiki-chrome:end -->';
}

/**
 * De regel onder de kop: links de cursus voor wie hier nieuw is, rechts de
 * keuze smal of breed. De breedte staat in localStorage (openaec-rg-breed) en
 * geldt voor alle pagina's van de regelgeving; shared/regelgeving.js bedient de
 * knoppen en toont ze pas als er JavaScript is.
 */
function tools(lang, width) {
  const en = lang === 'en';
  const course = en
    ? `<p class="rg-course"><strong>New to these rules?</strong> <a href="/en${COURSE}">Take the course: building regulations for beginners</a></p>`
    : `<p class="rg-course"><strong>Nieuw hier?</strong> <a href="${COURSE}">Volg de cursus Bouwbesluit voor beginners</a></p>`;
  const buttons = width
    ? '<div class="rg-width" role="group" aria-label="Breedte van de pagina" hidden><button type="button" data-rg-width="smal" aria-pressed="true">Smal</button><button type="button" data-rg-width="breed" aria-pressed="false">Breed</button></div>'
    : '';
  return `<div class="rg-tools">${course}${buttons}</div>`;
}

/** One complete page. o: { lang, url, title, description, crumbs, body, alternates, scripts, chrome, enUrl } */
function page(o) {
  const lang = o.lang || 'nl';
  const chrome = o.chrome;
  const canonical = ORIGIN + o.url;
  const alt = o.alternates
    ? `\n  <link rel="alternate" hreflang="nl" href="${ORIGIN}${o.alternates.nl}">\n  <link rel="alternate" hreflang="en" href="${ORIGIN}${o.alternates.en}">\n  <link rel="alternate" hreflang="x-default" href="${ORIGIN}${o.alternates.en}">`
    : '';
  const nlUrl = lang === 'en' ? o.alternates.nl : o.url;
  const enUrl = lang === 'en' ? o.url : (o.alternates ? o.alternates.en : '/en' + BASE);
  const nav = chrome.nav
    .split(`href="${chrome.self}"`).join(`href="${lang === 'en' ? enUrl : nlUrl}"`)
    .split(`href="${chrome.other}"`).join(`href="${lang === 'en' ? nlUrl : enUrl}"`);
  const title = escAttr(o.title);
  const desc = escAttr(o.description);
  return `<!DOCTYPE html>
<html lang="${lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${esc(o.title)}</title>
  <meta name="description" content="${desc}">
  <link rel="canonical" href="${canonical}">${alt}

  <!-- Open Graph -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="OpenAEC Foundation">
  <meta property="og:title" content="${title}">
  <meta property="og:description" content="${desc}">
  <meta property="og:url" content="${canonical}">
  <meta property="og:locale" content="${lang === 'en' ? 'en_US' : 'nl_NL'}">

  <!-- Twitter -->
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="${title}">
  <meta name="twitter:description" content="${desc}">

  <!-- AI / LLM discoverability -->
  <link rel="alternate" type="text/plain" href="/llms.txt" title="LLM-friendly site overview">
  <link rel="alternate" type="application/json" href="/api/tools.json" title="Machine-readable tools catalog">
  <link rel="icon" href="/favicon.ico?v=20261229" sizes="32x32">
  <link rel="icon" type="image/svg+xml" href="/shared/assets/logo/openaec-symbol-v2-transparent.svg?v=20261225">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png?v=20261229">
  <link rel="stylesheet" href="/shared/style.css?v=${chrome.style}">
  <link rel="stylesheet" href="/shared/wiki.css?v=${chrome.wikiCss}">
  ${TABS.CSS_LINK}
  <link rel="stylesheet" href="/shared/regelgeving.css?v=${ASSET_VERSION}">
  <script>try{if(localStorage.getItem('openaec-rg-breed')==='1')document.documentElement.classList.add('rg-breed')}catch(e){}</script>
</head>
<body>
    ${nav}

  <main id="main">

  ${wikiBar(chrome, o.crumbs, lang)}

${o.body}
  </main>

  ${chrome.footer.replace(/(\n[ \t]*<script src="\/shared\/i18n\.js)/, `\n  <script src="/shared/regelgeving.js?v=${ASSET_VERSION}" defer></script>$1`)}
</body>
</html>
`;
}

// ── text rendering ───────────────────────────────────────────────────────

function slugify(s) {
  return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}

function makeRenderer(ctx) {
  // ctx: { resolveHref(raw) -> href|null, external(raw) -> url, imageUrl(name), begrip(term) -> id }
  const inline = h => h
    .replace(/<a r="([^"]*)">/g, (m, raw) => {
      const decoded = raw.replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
      const href = ctx.resolveHref(decoded);
      return href ? `<a href="${escAttr(href)}">` : `<a href="${escAttr(ctx.external(decoded))}" rel="noopener external">`;
    })
    .replace(/<a x="([^"]*)">/g, '<a href="$1" rel="noopener external">')
    .replace(/<i>/g, '<span class="rg-red">').replace(/<\/i>/g, '</span>');

  const cell = (c, tag) => {
    if (typeof c === 'string') return `<${tag}>${inline(c)}</${tag}>`;
    const attrs = (c.cs ? ` colspan="${c.cs}"` : '') + (c.rs ? ` rowspan="${c.rs}"` : '') + (c.a ? ` class="${c.a === 'c' ? 'c' : 'r'}"` : '');
    return `<${tag}${attrs}>${inline(c.h)}</${tag}>`;
  };

  function table(b) {
    const label = b.titel ? A.text(b.titel) : 'Tabel';
    const head = b.head.length ? `<thead>${b.head.map(r => `<tr>${r.map(c => cell(c, 'th')).join('')}</tr>`).join('')}</thead>` : '';
    const body = `<tbody>${b.body.map(r => `<tr>${r.map(c => cell(c, 'td')).join('')}</tr>`).join('')}</tbody>`;
    const cls = 'rg-table' + (b.aansturing ? ' rg-steer' : '') + (b.n > 8 ? ' rg-wide' : '');
    const cap = b.titel ? `<caption>${inline(b.titel)}${b.aansturing ? ' <span class="rg-tag">aansturingstabel</span>' : ''}</caption>` : '';
    return `<div class="table-scroll rg-tablewrap" tabindex="0" role="region" aria-label="${escAttr(label)}"><table class="${cls}">${cap}${head}${body}</table></div>`;
  }

  // A definition opens with the term and a colon: emphasised in the newer
  // texts, plain in the oldest one. Only looked for where definitions are
  // expected (an unnumbered list, or under a heading that says "begrip").
  function term(h, plainAllowed) {
    const m = /^\s*((?:<(?:b|em)>\s*)+)([^<]{2,120}?)\s*((?:<\/(?:b|em)>\s*)+)(:?)/.exec(h);
    if (m && (/:$/.test(m[2]) || m[4])) return m[2].replace(/:$/, '').trim();
    if (plainAllowed && !m) {
      const p = /^([a-zà-ÿ][^:<;.]{1,70}): \S/.exec(h);
      if (p) return p[1].trim();
    }
    return '';
  }

  function blocks(list) {
    let out = '';
    const defs = ctx.definitions();
    for (const b of list) {
      if (b.t === 'p') {
        const t = defs ? term(b.h, false) : '';
        out += `<p${t ? ` id="${ctx.begrip(t, b.h)}"` : ''}>${inline(b.h)}</p>`;
      }
      else if (b.t === 'h') out += `<p class="rg-tussenkop">${inline(b.h)}</p>`;
      else if (b.t === 'ul') {
        out += `<ul class="rg-list${b.k === 'o' ? ' rg-list-o' : ''}">`;
        for (const item of b.i) {
          let id = '';
          const first = item.b[0];
          let inner;
          if ((b.k === 'o' || defs) && first && first.t === 'p') {
            const t = term(first.h, defs);
            if (t) { id = ctx.begrip(t, first.h); inner = `<p>${inline(first.h)}</p>` + blocks(item.b.slice(1)); }
          }
          if (inner === undefined) inner = blocks(item.b);
          out += `<li${id ? ` id="${id}"` : ''}>${item.n ? `<span class="rg-li-nr">${esc(item.n)}</span>` : ''}<div>${inner}</div></li>`;
        }
        out += '</ul>';
      } else if (b.t === 'tb') out += table(b);
      else if (b.t === 'img') {
        out += `<figure class="rg-fig"><img src="${escAttr(ctx.imageUrl(b.src))}" alt="${escAttr(b.cap ? A.text(b.cap) : 'Afbeelding uit de officiële tekst')}"${b.w ? ` width="${b.w}"` : ''}${b.hh ? ` height="${b.hh}"` : ''} loading="lazy">${b.cap ? `<figcaption>${inline(b.cap)}</figcaption>` : ''}</figure>`;
      }
    }
    return out;
  }
  return { inline, blocks };
}

const gfNames = ids => (ids.length === A.GEBRUIKSFUNCTIES.length
  ? 'alle gebruiksfuncties'
  : ids.map(id => A.GEBRUIKSFUNCTIES.find(f => f.id === id).naam.toLowerCase()).join(', '));

function appliesHtml(art) {
  const t = art.toepassing;
  if (!t || !t.gf) return '';
  const gf = t.gf;
  const partial = key => {
    const p = gf.deels && gf.deels[key];
    if (!p) return '';
    const parts = Object.entries(p).filter(([, only]) => only.length).map(([id, only]) => `${A.GEBRUIKSFUNCTIES.find(f => f.id === id).naam.toLowerCase()} alleen: ${only.join('; ')}`);
    return parts.length ? ` <span class="rg-deels">(${esc(parts.join(' · '))})</span>` : '';
  };
  const rows = [];
  if (gf.artikel) rows.push(`<li><b>Hele artikel:</b> ${gf.artikel.length ? esc(gfNames(gf.artikel)) : 'geen gebruiksfunctie'}${partial('*')}</li>`);
  for (const [nr, ids] of Object.entries(gf.leden || {})) {
    rows.push(`<li><b>Lid ${esc(nr)}:</b> ${ids.length ? esc(gfNames(ids)) : 'geen gebruiksfunctie'}${partial(nr)}</li>`);
  }
  const how = gf.wijze === 'aansturingstabel' ? `volgens ${esc(gf.bron.replace(/^Tabel/, 'tabel').replace(/; Tabel/g, ' en tabel'))}` : esc(gf.bron);
  return `<details class="rg-toep"><summary>Geldt voor (${how})</summary><ul>${rows.join('')}</ul></details>`;
}

function articleHtml(art, r, ctx) {
  const mask = A.articleMask(art);
  const t = art.toepassing || {};
  const status = art.status === 'vervallen' ? '<span class="rg-badge rg-badge-off">Vervallen</span>'
    : art.status === 'nogniet' ? '<span class="rg-badge rg-badge-off">Nog niet in werking</span>' : '';
  const attrs = (mask >= 0 && !t.aansturing ? ` data-gf="${mask}"` : '') + (t.aansturing ? ' data-st="1"' : '');
  let body = '';
  const used = new Set();
  for (const b of art.inhoud) {
    if (b.t !== 'lid') { body += r.blocks([b]); continue; }
    let key = (b.n || 'x').replace(/[^0-9A-Za-z]+/g, '-');
    while (used.has(key)) key += 'x';
    used.add(key);
    const lm = t.aansturing ? -1 : A.lidMask(art, b.n);
    body += `<div class="rg-lid" id="${art.id}-lid-${key}"${lm >= 0 ? ` data-gf="${lm}"` : ''}><span class="rg-lidnr">${esc(b.n)}</span><div class="rg-lid-b">${r.blocks(b.b)}</div></div>`;
  }
  const titel = art.titel ? ` <span class="rg-art-t">${r.inline(art.titel)}</span>` : '';
  return `<article class="rg-art${art.status !== 'goed' ? ' rg-art-off' : ''}" id="${art.id}"${attrs}>
<header class="rg-art-h"><h3><a class="rg-nr" href="#${art.id}">${esc(art.label)} ${esc(art.nr)}</a>${titel}</h3>${status}<div class="rg-art-tools"><button type="button" class="rg-copy" data-rg-copy="${art.id}">Kopieer link</button><a href="${escAttr(ctx.sourceUrl(art.vd))}" rel="noopener external" title="Dit artikel op wetten.overheid.nl">Officiële tekst</a></div></header>
${body}${appliesHtml(art)}
</article>
`;
}

function heading(node) {
  return [node.label, node.nr].filter(Boolean).join(' ');
}

module.exports = { page, tools, loadChrome, makeRenderer, articleHtml, heading, datum, slugify, gfNames, ORIGIN, BASE, ASSET_VERSION };
