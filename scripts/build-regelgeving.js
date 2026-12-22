#!/usr/bin/env node
/**
 * build-regelgeving.js
 *
 * The Dutch building regulations in the wiki: the Besluit bouwwerken
 * leefomgeving (Bbl) and its predecessors Bouwbesluit 2012, Bouwbesluit 2003
 * and the first Bouwbesluit (1992). Laws and decrees are free of copyright
 * (Auteurswet art. 11); the text is copied from the Basiswettenbestand (BWB).
 *
 * Reads   data/regelgeving/<slug>.json            the stored text (default)
 *         the BWB repository                      with --fetch
 * Writes  data/regelgeving/<slug>.json            text and structure
 *         data/regelgeving/<slug>.ifcx            the same as IFCX
 *         data/regelgeving/<slug>.zoek.json       search index of the viewer
 *         data/regelgeving/index.json             catalogue of the collection
 *         wiki/regelgeving/praktijk/**            the practical handbook, from content/bbl-praktijk/
 *         wiki/regelgeving/**                     overview, index, text pages, viewer
 *         en/wiki/regelgeving/index.html          English overview
 *         sitemap.xml                             the URLs of those pages
 *
 * Usage
 *   node scripts/build-regelgeving.js             rebuild from the stored JSON
 *   node scripts/build-regelgeving.js --offline   the same, said out loud
 *   node scripts/build-regelgeving.js --fetch     download the XML again and rebuild
 *       --cache <dir>   where the XML is kept (default: the system temp folder);
 *                       a file that is already there is not downloaded again
 *       --refresh       download even when the cache has the file
 *   node scripts/build-regelgeving.js --check     write nothing, exit 1 when files would change
 *
 * The XML itself (about 22 MB for the four texts) is not kept in the repo.
 * A second run without new source data writes 0 files.
 */

'use strict';

const fs = require('fs');
const os = require('os');
const path = require('path');
const { buildModel, esc, escAttr } = require('./regelgeving/model');
const A = require('./regelgeving/afleiding');
const P = require('./regelgeving/paginas');
const { buildIfcx } = require('./regelgeving/ifcx');
const { buildPraktijk } = require('./regelgeving/praktijk');

const ROOT = path.resolve(__dirname, '..');
const DATA = path.join(ROOT, 'data', 'regelgeving');
const REPO = 'https://repository.officiele-overheidspublicaties.nl/bwb';
const PAGE_BUDGET = 230 * 1024;      // size of the stored content of one text page, a proxy for its HTML

const NONRESIDENTIAL = ['bijeenkomstfunctie', 'celfunctie', 'gezondheidszorgfunctie', 'industriefunctie', 'kantoorfunctie', 'logiesfunctie', 'onderwijsfunctie', 'sportfunctie', 'winkelfunctie', 'overige-gebruiksfunctie'];
const STRUCTUUR_1992 = 'de indeling in hoofdstukken; dit besluit kent nog geen gebruiksfuncties';

const REGS = [
  {
    slug: 'bbl', bwb: 'BWBR0041297', titel: 'Besluit bouwwerken leefomgeving', kort: 'Bbl', lidwoord: 'het',
    van: '2024-01-01', tot: null, versie: null, vervangt: 'bouwbesluit-2012', publicatie: 'Stb. 2018, 291',
    samenvatting: 'De geldende rijksregels voor bouwwerken onder de Omgevingswet: bestaande bouw, nieuwbouw, verbouw, gebruik en bouw- en sloopwerkzaamheden.',
  },
  {
    slug: 'bouwbesluit-2012', bwb: 'BWBR0030461', titel: 'Bouwbesluit 2012', kort: 'Bouwbesluit 2012', lidwoord: 'het',
    van: '2012-04-01', tot: '2023-12-31', versie: '2023-09-07', vervangt: 'bouwbesluit-2003', vervangenDoor: 'bbl', publicatie: 'Stb. 2011, 416',
    samenvatting: 'Gold van 1 april 2012 tot en met 31 december 2023. Voegde de bouwtechnische eisen, de gebruikseisen en de regels voor bouwen en slopen samen in één besluit.',
  },
  {
    slug: 'bouwbesluit-2003', bwb: 'BWBR0012727', titel: 'Bouwbesluit 2003', kort: 'Bouwbesluit 2003', lidwoord: 'het',
    van: '2003-01-01', tot: '2012-03-31', versie: '2011-01-01', vervangt: 'bouwbesluit-1992', vervangenDoor: 'bouwbesluit-2012', publicatie: 'Stb. 2001, 410',
    samenvatting: 'Gold van 1 januari 2003 tot 1 april 2012. Voerde de gebruiksfuncties en de tabellen per afdeling in, met aparte paragrafen voor nieuwbouw en bestaande bouw.',
    opmerking: 'Opgenomen is de laatste volledige versie (geldig van 1 januari 2011 tot en met 31 maart 2012). Op 1 april 2012 verviel het besluit op vier artikelen na; die stonden nog tot 1 juli 2012 in het Basiswettenbestand.',
  },
  {
    slug: 'bouwbesluit-1992', bwb: 'BWBR0005321', titel: 'Bouwbesluit (1992)', kort: 'Bouwbesluit 1992', lidwoord: 'het',
    van: '1992-10-01', tot: '2002-12-31', versie: '2000-01-01', vervangenDoor: 'bouwbesluit-2003', publicatie: 'Besluit van 16 december 1991',
    samenvatting: 'Het eerste landelijke Bouwbesluit, in werking van 1 oktober 1992 tot en met 31 december 2002. Ingedeeld naar soort bouwwerk: woningen, woonwagens, niet tot bewoning bestemde gebouwen en bouwwerken geen gebouw zijnde.',
    opmerking: 'Het Basiswettenbestand bevat van dit besluit alleen de versie die gold van 1 januari 2000 tot en met 31 december 2002. Eerdere versies staan er niet in.',
    bouwenIsNieuwbouw: true,
    gfPerHoofdstuk: [
      { re: /woningen en woongebouwen/i, gf: ['woonfunctie'], bron: STRUCTUUR_1992 },
      { re: /woonwagens/i, gf: ['woonfunctie'], deels: 'woonwagens en standplaatsen', bron: STRUCTUUR_1992 },
      { re: /niet tot bewoning bestemde gebouwen/i, gf: NONRESIDENTIAL, bron: STRUCTUUR_1992 },
      { re: /^Titel \S+ Kantoorgebouwen/i, gf: ['kantoorfunctie'], bron: STRUCTUUR_1992 },
      { re: /^Titel \S+ Logiesverblijven/i, gf: ['logiesfunctie'], bron: STRUCTUUR_1992 },
      { re: /bouwwerken, geen gebouw zijnde/i, gf: ['bouwwerk-geen-gebouw'], bron: STRUCTUUR_1992 },
    ],
  },
];
const OWN_BWB = new Set(REGS.map(r => r.bwb));
const NOTICE = 'De officiële publicatie op wetten.overheid.nl en officielebekendmakingen.nl is de gezaghebbende tekst.';

// ── command line ─────────────────────────────────────────────────────────

const argv = process.argv.slice(2);
const flag = name => argv.includes(name);
const option = name => { const i = argv.indexOf(name); return i >= 0 ? argv[i + 1] : null; };
const FETCH = flag('--fetch');
const CHECK = flag('--check');
const CACHE = option('--cache') || path.join(os.tmpdir(), 'openaec-regelgeving');
if (FETCH && flag('--offline')) { console.error('--fetch en --offline gaan niet samen'); process.exit(2); }

// ── writing: only when the content changed ───────────────────────────────

const written = [];
const kept = new Set();
function emit(rel, content) {
  const file = path.join(ROOT, rel);
  kept.add(path.normalize(file));
  const isText = typeof content === 'string';
  if (fs.existsSync(file)) {
    const old = fs.readFileSync(file);
    if (isText ? old.toString('utf8').replace(/\r\n/g, '\n') === content : old.equals(content)) return;
  }
  written.push(rel);
  if (CHECK) return;
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, content);
}

// ── source: the BWB repository ───────────────────────────────────────────

async function download(url, binary) {
  const res = await fetch(url, { headers: { 'User-Agent': 'regelgeving-builder' } });
  if (!res.ok) throw new Error(`${url}: HTTP ${res.status}`);
  return binary ? Buffer.from(await res.arrayBuffer()) : res.text();
}

async function cached(name, url, binary) {
  const file = path.join(CACHE, name);
  if (fs.existsSync(file) && !flag('--refresh')) return binary ? fs.readFileSync(file) : fs.readFileSync(file, 'utf8');
  const data = await download(url, binary);
  fs.mkdirSync(CACHE, { recursive: true });
  fs.writeFileSync(file, data);
  return data;
}

async function fetchModel(reg) {
  const manifest = await download(`${REPO}/${reg.bwb}/manifest.xml`);
  const versions = [...manifest.matchAll(/<expression label="([^"]+)"><metadata><datum_inwerkingtreding>([^<]+)<\/datum_inwerkingtreding><einddatum>([^<]+)<\/einddatum>/g)]
    .map(m => ({ label: m[1], van: m[2], tot: m[3] }));
  const today = new Date().toISOString().slice(0, 10);
  const version = reg.versie
    ? versions.find(v => v.van === reg.versie)
    : versions.filter(v => v.van <= today && today <= v.tot).pop();
  if (!version) throw new Error(`${reg.bwb}: geen versie gevonden${reg.versie ? ' met datum ' + reg.versie : ' die vandaag geldt'}`);
  const xmlUrl = `${REPO}/${reg.bwb}/${version.label}/xml/${reg.bwb}_${version.label}.xml`;
  const xml = await cached(`${reg.bwb}-${version.van}.xml`, xmlUrl);
  const model = buildModel(xml, { ownBwb: OWN_BWB });
  if (model.meta.bwbId !== reg.bwb) throw new Error(`${xmlUrl}: bevat ${model.meta.bwbId}, niet ${reg.bwb}`);
  model.warnings.forEach(w => console.warn(`  let op (${reg.slug}): ${w}`));
  model.meta.versieTot = version.tot === '9999-12-31' ? null : version.tot;
  model.meta.bronXml = xmlUrl;
  model.meta.afbeeldingen = model.afbeeldingen;
  for (const name of model.afbeeldingen) {
    const data = await cached(`${reg.bwb}-${name}`, `${REPO}/${reg.bwb}/${version.label}/xml/${name}`, true);
    emit(`wiki/regelgeving/${reg.slug}/afbeeldingen/${name}`, data);
  }
  return { meta: model.meta, structuur: model.structuur, artikelen: model.artikelen };
}

function readModel(reg) {
  const file = path.join(DATA, `${reg.slug}.json`);
  if (!fs.existsSync(file)) throw new Error(`data/regelgeving/${reg.slug}.json ontbreekt; draai eerst met --fetch`);
  const stored = JSON.parse(fs.readFileSync(file, 'utf8'));
  for (const name of stored.meta.afbeeldingen || []) kept.add(path.normalize(path.join(ROOT, 'wiki', 'regelgeving', reg.slug, 'afbeeldingen', name)));
  return { meta: stored.meta, structuur: stored.structuur, artikelen: stored.artikelen };
}

function modelJson(model) {
  const ids = Object.keys(model.artikelen);
  return '{"schema":"openaec-regelgeving/1",\n"meta":' + JSON.stringify(model.meta) + ',\n"structuur":' + JSON.stringify(model.structuur)
    + ',\n"artikelen":{\n' + ids.map(id => JSON.stringify(id) + ':' + JSON.stringify(model.artikelen[id])).join(',\n') + '\n}}\n';
}

// ── index of one regulation: keys, pages, anchors ────────────────────────

function indexRegulation(reg, model) {
  const info = new Map();           // structural node -> { key, parent, size, page }
  const nodes = [];
  const artPage = {};               // article id -> page
  const byVd = new Map();
  const SOORT_KEY = { 'sub-paragraaf': 'subparagraaf', titeldeel: 'titel' };

  const sizeOf = node => {
    let n = 200;
    for (const item of node.inhoud) {
      if (item.t === 'a') n += JSON.stringify(model.artikelen[item.id]).length;
      else if (item.t === 's') n += sizeOf(item);
      else n += JSON.stringify(item).length;
    }
    info.get(node).size = n;
    return n;
  };
  const collect = (items, parent) => {
    for (const item of items) {
      if (item.t !== 's') continue;
      info.set(item, { parent, base: P.slugify(`${SOORT_KEY[item.soort] || item.soort}-${item.nr}`) || item.soort });
      nodes.push(item);
      collect(item.inhoud, item);
    }
  };
  collect(model.structuur, null);
  const count = {};
  nodes.forEach(n => { const b = info.get(n).base; count[b] = (count[b] || 0) + 1; });
  const taken = new Set();
  for (const n of nodes) {
    const i = info.get(n);
    let key = count[i.base] > 1 && i.parent ? `${info.get(i.parent).key}-${i.base}` : i.base;
    for (let k = 2; taken.has(key); k++) key = `${i.base}-${k}`;
    taken.add(key);
    i.key = key;
    if (n.vd) byVd.set(n.vd, { kind: 's', node: n });
  }
  for (const art of Object.values(model.artikelen)) if (art.vd) byVd.set(art.vd, { kind: 'a', art });

  const pages = [];
  const assign = node => {
    const i = info.get(node);
    const whole = i.size <= PAGE_BUDGET || !node.inhoud.some(x => x.t === 's');
    const pg = { node, slug: i.key, whole, url: `${P.BASE}${reg.slug}/${i.key}/` };
    pages.push(pg);
    const own = (n, direct) => {
      info.get(n).page = pg;
      for (const item of n.inhoud) {
        if (item.t === 'a') artPage[item.id] = pg;
        else if (item.t === 's') { if (direct && !whole) assign(item); else own(item, false); }
      }
    };
    own(node, true);
  };
  for (const item of model.structuur) if (item.t === 's') { sizeOf(item); assign(item); }

  const base = `https://wetten.overheid.nl/${reg.bwb}/${model.meta.versiedatum}`;
  return {
    reg, model, info, pages, artPage, byVd,
    sourceUrl: vd => (vd ? `${base}#${vd.replace(/^\//, '').replace(/\//g, '_')}` : base),
    nodeHref: node => { const i = info.get(node); return i.page.node === node ? i.page.url : `${i.page.url}#${i.key}`; },
    artHref: id => `${artPage[id].url}#${id}`,
    /** Find the article or section a path points at; trims parts the page does not know (lid, onderdeel). */
    find(vd) {
      let p = vd;
      let rest = '';
      while (p) {
        const hit = byVd.get(p);
        if (hit) return Object.assign({ rest }, hit);
        const cut = p.lastIndexOf('/');
        if (cut <= 0) return null;
        rest = p.slice(cut) + rest;
        p = p.slice(0, cut);
      }
      return null;
    },
  };
}

// ── search index ─────────────────────────────────────────────────────────

function searchText(blocks) {
  const out = [];
  for (const b of blocks) {
    if (b.t === 'p' || b.t === 'h') out.push(A.text(b.h));
    else if (b.t === 'ul') for (const item of b.i) out.push(((item.n ? item.n + ' ' : '') + searchText(item.b)).trim());
    else if (b.t === 'tb') {
      const title = b.titel ? A.text(b.titel) : 'Tabel';
      if (b.aansturing) out.push(`[${title}: aansturingstabel, zie de pagina]`);
      else {
        const rows = [...b.head, ...b.body].map(r => r.map(c => A.text(typeof c === 'string' ? c : c.h)).filter(Boolean).join(' | ')).filter(Boolean).join(' ; ');
        out.push(`[${title}] ${rows.length > 3000 ? rows.slice(0, 3000) + ' …' : rows}`);
      }
    }
  }
  return out.join('\n');
}

// ── page bodies ──────────────────────────────────────────────────────────

function periodText(reg, model, lang) {
  const d = iso => P.datum(iso, lang);
  if (lang === 'en') return reg.tot ? `in force from ${d(reg.van)} until ${d(reg.tot)}` : `in force since ${d(reg.van)}`;
  return reg.tot ? `gold van ${d(reg.van)} tot en met ${d(reg.tot)}` : `geldt sinds ${d(reg.van)}`;
}

function versionText(reg, model) {
  const m = model.meta;
  return reg.tot
    ? `laatste versie in het Basiswettenbestand, geldig van ${P.datum(m.versiedatum)}${m.versieTot ? ' tot en met ' + P.datum(m.versieTot) : ''}`
    : `versie geldend vanaf ${P.datum(m.versiedatum)}`;
}

function sourceNote(ix) {
  const { reg, model } = ix;
  return `<p class="rg-bron"><strong>Bron:</strong> <a href="${ix.sourceUrl('')}" rel="noopener external">${esc(model.meta.citeertitel || reg.titel)}</a> (${reg.bwb}), ${versionText(reg, model)}, overgenomen uit het Basiswettenbestand. ${NOTICE}</p>`;
}

function oldBanner(reg, byslug) {
  if (!reg.tot) return '';
  const next = byslug[reg.vervangenDoor];
  return `<p class="rg-oud" role="note"><strong>Vervallen regeling.</strong> ${esc(reg.titel)} ${periodText(reg)}${next ? ` en is vervangen door <a href="${P.BASE}${next.slug}/">${esc(next.lidwoord + ' ' + next.titel)}</a>` : ''}. De tekst staat hier als naslag, bijvoorbeeld voor bestaande gebouwen en oude vergunningen.</p>`;
}

function quickSearch(reg) {
  return `<form class="rg-quick" action="${P.BASE}zoeken/" method="get" role="search"><input type="hidden" name="r" value="${reg.slug}"><label class="wiki-sr" for="rg-quick-q">Zoek in ${esc(reg.kort)}</label><input id="rg-quick-q" name="q" type="search" placeholder="Woord of artikelnr." autocomplete="off" spellcheck="false"><button type="submit" class="btn btn-primary">Zoek</button></form>`;
}

function articleRange(ix, node) {
  const ids = [];
  const walk = n => n.inhoud.forEach(x => { if (x.t === 'a') ids.push(x.id); else if (x.t === 's') walk(x); });
  walk(node);
  if (!ids.length) return '';
  const first = ix.model.artikelen[ids[0]].nr;
  const last = ix.model.artikelen[ids[ids.length - 1]].nr;
  return ids.length === 1 ? `art. ${first}` : `art. ${first} t/m ${last}`;
}

/**
 * The table of contents in the left column of every page of a regulation. The
 * first two levels are always there; deeper levels and the articles only for
 * the page that is open (pg; null on the index page).
 */
function sideNav(ix, pg) {
  const { reg, model } = ix;
  const regUrl = `${P.BASE}${reg.slug}/`;
  const path = new Set();
  for (let n = pg && pg.node; n; n = ix.info.get(n).parent) path.add(n);
  const plain = s => A.text(s || '').replace(/^\((.*)\)$/, '$1');
  const items = (list, depth) => list.map(item => {
    if (item.t === 'a') {
      if (!pg || ix.artPage[item.id] !== pg) return '';
      const art = model.artikelen[item.id];
      return `<li class="rg-nav-art"><a href="#${item.id}"><span>${esc(art.nr)}</span> ${esc(plain(art.titel))}</a></li>`;
    }
    if (item.t !== 's') return '';
    const here = !!pg && ix.info.get(item).page === pg;
    const open = path.has(item) || here;
    const current = pg && pg.node === item;
    const href = here && !current ? `#${ix.info.get(item).key}` : ix.nodeHref(item);
    const link = `<a href="${href}"${current ? ' aria-current="page"' : ''}><span>${esc(P.heading(item))}</span> ${esc(plain(item.titel))}</a>`;
    const sub = depth < 1 || open ? items(item.inhoud, depth + 1) : '';
    return sub ? `<li><details${open ? ' open' : ''}><summary>${link}</summary><ol>${sub}</ol></details></li>` : `<li>${link}</li>`;
  }).join('');
  return `<aside class="rg-side">${quickSearch(reg)}
        <details class="rg-nav rg-toc" data-rg-nav open><summary>Inhoudsopgave</summary><nav aria-label="Inhoudsopgave ${escAttr(reg.kort)}"><ol><li><a href="${regUrl}"${pg ? '' : ' aria-current="page"'}>Over ${esc(/^Bouwbesluit/.test(reg.kort) ? 'het ' + reg.kort : reg.lidwoord + ' ' + reg.kort)}</a></li>${items(model.structuur, 0)}</ol></nav></details>
      </aside>`;
}

function build(ixs) {
  const chrome = P.loadChrome(ROOT, 'nl');
  const chromeEn = P.loadChrome(ROOT, 'en');
  const byBwb = Object.fromEntries(ixs.map(ix => [ix.reg.bwb, ix]));
  const bySlug = Object.fromEntries(REGS.map(r => [r.slug, r]));
  const urls = [];

  const split = raw => { const i = raw.indexOf('|'); return [raw.slice(0, i), raw.slice(i + 1)]; };
  const resolveHref = raw => {
    const [bwb, vd] = split(raw);
    const ix = byBwb[bwb];
    const hit = ix && ix.find(vd);
    if (!hit) return null;
    if (hit.kind === 's') return ix.nodeHref(hit.node);
    const lid = /^\/Lid(\d+[a-z]?)(\/|$)/i.exec(hit.rest);
    return ix.artHref(hit.art.id) + (lid ? `-lid-${lid[1]}` : '');
  };
  const external = raw => {
    const [bwb, vd] = split(raw);
    const ix = byBwb[bwb];
    return ix ? ix.sourceUrl(vd) : `https://wetten.overheid.nl/${bwb}#${vd.replace(/^\//, '').replace(/\//g, '_')}`;
  };
  const resolveNode = raw => {
    const [bwb, vd] = split(raw);
    const ix = byBwb[bwb];
    const hit = ix && ix.find(vd);
    if (!hit) return null;
    return { slug: ix.reg.slug, key: hit.kind === 's' ? ix.info.get(hit.node).key : hit.art.id };
  };

  const catalogue = [];

  for (const ix of ixs) {
    const { reg, model } = ix;
    const regUrl = `${P.BASE}${reg.slug}/`;
    const items = [];                                   // search index items
    const groups = [];
    const pageSlugs = ix.pages.map(p => p.slug);
    const begripIds = new Set();
    let currentPage = null;
    let currentGroup = -1;
    let inDefinitions = false;

    const r = P.makeRenderer({
      resolveHref,
      external,
      definitions: () => inDefinitions,
      imageUrl: name => `${regUrl}afbeeldingen/${name}`,
      begrip(term, html) {
        let id = 'begrip-' + P.slugify(term);
        for (let n = 2; begripIds.has(id); n++) id = `begrip-${P.slugify(term)}-${n}`;
        begripIds.add(id);
        items.push({ k: 'b', n: '', t: term.replace(/:$/, ''), p: pageSlugs.indexOf(currentPage.slug), a: id, g: currentGroup, c: 'Begripsbepaling', s: 0, th: 0, gf: -1, l: [['', A.text(html), -1]] });
        return id;
      },
    });

    const soortMask = ids => ids.reduce((m, id) => m | (1 << A.SOORTEN.findIndex(s => s.id === id)), 0);
    const themaMask = ids => ids.reduce((m, id) => m | (1 << A.THEMAS.findIndex(s => s.id === id)), 0);

    const stats = { artikelen: 0, geldend: 0, vervallen: 0, nogniet: 0, leden: 0, tabellen: 0, aansturingstabellen: 0, metGebruiksfunctie: 0, zonderGebruiksfunctie: 0 };
    stats.tabellen = (JSON.stringify(model.structuur).match(/"t":"tb"/g) || []).length;
    A.eachArticle(model, art => {
      stats.artikelen++;
      stats[art.status === 'goed' ? 'geldend' : art.status === 'vervallen' ? 'vervallen' : 'nogniet']++;
      stats.leden += art.inhoud.filter(b => b.t === 'lid').length;
      JSON.stringify(art.inhoud).replace(/"t":"tb"/g, () => { stats.tabellen++; return ''; });
      if (art.toepassing.aansturing) stats.aansturingstabellen += (JSON.stringify(art.inhoud).match(/"aansturing":true/g) || []).length;
      if (art.toepassing.gf) stats.metGebruiksfunctie++; else stats.zonderGebruiksfunctie++;
    });

    // ── text pages ──
    ix.pages.forEach((pg, pageIndex) => {
      currentPage = pg;
      let hasGf = false;
      // the top-level ancestor is the result group in the viewer
      let top = pg.node;
      while (ix.info.get(top).parent) top = ix.info.get(top).parent;
      let gi = groups.findIndex(g => g.node === top);
      if (gi < 0) { groups.push({ node: top, t: [P.heading(top), A.text(top.titel || '')].filter(Boolean).join(' '), p: pageSlugs.indexOf(ix.info.get(top).page.slug) }); gi = groups.length - 1; }
      currentGroup = gi;

      const renderItems = (list, trail) => {
        let out = '';
        let loose = [];
        const flush = () => {
          if (!loose.length) return;
          inDefinitions = /begrip/i.test(trail.join(' '));
          out += `<div class="rg-loose">${r.blocks(loose)}</div>`;
          inDefinitions = false;
          loose = [];
        };
        for (const item of list) {
          if (item.t === 'a') {
            flush();
            const art = model.artikelen[item.id];
            inDefinitions = /begrip/i.test(trail.join(' ') + ' ' + art.titel);
            out += P.articleHtml(art, r, ix);
            inDefinitions = false;
            const t = art.toepassing;
            if (t.gf && !t.aansturing) hasGf = true;
            const leden = [];
            const direct = art.inhoud.filter(b => b.t !== 'lid');
            if (direct.length) leden.push(['', searchText(direct), t.aansturing ? -1 : A.lidMask(art, '')]);
            for (const b of art.inhoud) if (b.t === 'lid') leden.push([b.n, searchText(b.b), t.aansturing ? -1 : A.lidMask(art, b.n)]);
            const entry = { k: 'a', n: art.nr, t: A.text(art.titel || '').replace(/^\((.*)\)$/, '$1'), p: pageIndex, a: art.id, g: gi, c: trail.join(' › '), s: soortMask(t.soort), th: themaMask(t.thema), gf: t.aansturing ? -1 : A.articleMask(art), l: leden };
            if (t.aansturing) entry.st = 1;
            if (art.status !== 'goed') entry.x = art.status;
            if (t.gf && !t.aansturing) entry.br = t.gf.wijze === 'aansturingstabel' ? t.gf.bron : 'indeling in hoofdstukken';
            if (t.gf && t.gf.deels && !t.aansturing) {
              entry.d = {};
              for (const [key, per] of Object.entries(t.gf.deels)) {
                const list = Object.entries(per).filter(([, only]) => only.length).map(([id, only]) => [A.GEBRUIKSFUNCTIES.findIndex(f => f.id === id), only.join('; ')]);
                if (list.length) entry.d[key] = list;
              }
              if (!Object.keys(entry.d).length) delete entry.d;
            }
            items.push(entry);
          } else if (item.t === 's') {
            flush();
            const i = ix.info.get(item);
            const label = P.heading(item);
            const title = item.titel ? r.inline(item.titel) : '';
            if (i.page !== pg) {
              out += `<a class="rg-sublink" href="${i.page.url}"><span class="rg-sublink-nr">${esc(label)}</span><span class="rg-sublink-t">${title}</span><span class="rg-sublink-m">${esc(articleRange(ix, item))}</span></a>`;
              continue;
            }
            const off = item.status === 'vervallen' ? ' <span class="rg-badge rg-badge-off">Vervallen</span>' : '';
            out += `<section class="rg-sec rg-sec-${item.soort}" id="${i.key}"><h2><span class="rg-sec-nr">${esc(label)}</span> ${title}${off}</h2>${renderItems(item.inhoud, [...trail, [label, A.text(item.titel || '')].filter(Boolean).join(' ')])}</section>`;
          } else loose.push(item);
        }
        flush();
        return out;
      };

      // trail: the headings above this page plus the page itself
      const chain = [];
      for (let n = pg.node; n; n = ix.info.get(n).parent) chain.unshift(n);
      const trail = chain.map(n => [P.heading(n), A.text(n.titel || '')].filter(Boolean).join(' '));
      const loose = pg.node.inhoud.filter(x => x.t !== 'a' && x.t !== 's');
      if (loose.length) {
        const txt = searchText(loose.filter(b => !(b.t === 'ul' && b.k === 'o')));
        if (txt.trim()) items.push({ k: 'x', n: '', t: trail[trail.length - 1], p: pageIndex, a: '', g: gi, c: trail.slice(0, -1).join(' › '), s: 0, th: 0, gf: -1, l: [['', txt, -1]] });
      }
      const content = renderItems(pg.node.inhoud, trail);

      const label = P.heading(pg.node);
      const titleText = A.text(pg.node.titel || '');
      const full = [label, titleText].filter(Boolean).join(' ');
      const prev = ix.pages[pageIndex - 1];
      const next = ix.pages[pageIndex + 1];
      const pageName = p => [P.heading(p.node), A.text(p.node.titel || '')].filter(Boolean).join(' ');
      const crumbs = [{ t: 'Wiki', u: '/wiki/' }, { t: 'Regelgeving', u: P.BASE }, { t: reg.kort, u: regUrl }];
      chain.slice(0, -1).forEach(n => crumbs.push({ t: P.heading(n), u: ix.nodeHref(n) }));
      crumbs.push({ t: label || titleText });
      const gfSelect = hasGf ? `<div class="rg-filter"><label for="rg-gf">Toon voor gebruiksfunctie</label><select id="rg-gf" data-rg-gf${reg.gfPerHoofdstuk ? ' data-rg-bron="structuur"' : ''}><option value="">Alle gebruiksfuncties</option>${A.GEBRUIKSFUNCTIES.map(f => `<option value="${f.id}">${esc(f.naam)}</option>`).join('')}</select><p class="rg-filter-note" data-rg-gf-note hidden></p></div>` : '';
      const pager = `<nav class="rg-pager" aria-label="Vorige en volgende">${prev ? `<a rel="prev" href="${prev.url}"><span>Vorige</span>${esc(pageName(prev))}</a>` : '<span></span>'}${next ? `<a rel="next" href="${next.url}"><span>Volgende</span>${esc(pageName(next))}</a>` : '<span></span>'}</nav>`;
      const body = `  <header class="rg-head surface-spot"><div class="rg-head-inner">
    <h1>${esc(label)}${titleText ? ` <span class="accent">${esc(titleText)}</span>` : ''}</h1>
    <p class="rg-head-lead"><a href="${regUrl}">${esc(reg.titel)}</a>, ${esc(versionText(reg, model).replace(/^laatste versie in het Basiswettenbestand, geldig van /, 'versie van ').replace(/^versie geldend vanaf /, 'versie van '))}</p>
    ${P.tools('nl', true)}
  </div></header>

  <section class="section rg-section"><div class="container">
    ${oldBanner(reg, bySlug)}
    <div class="rg-layout">
      ${sideNav(ix, pg)}
      <div class="rg-body" data-rg-text>
${gfSelect}
${content}
        ${pager}
        ${sourceNote(ix)}
      </div>
    </div>
  </div></section>`;
      const arts = articleRange(ix, pg.node);
      emit(`wiki/regelgeving/${reg.slug}/${pg.slug}/index.html`, P.page({
        chrome, url: pg.url, crumbs, body,
        title: `${full} — ${reg.kort} — OpenAEC Wiki`,
        description: `${full} van ${reg.lidwoord} ${reg.titel}${arts ? ` (${arts})` : ''}: de volledige officiële tekst, ${versionText(reg, model)}. Met een anker per artikel en doorzoekbaar.`.replace(/\s+/g, ' '),
      }));
      urls.push(pg.url);
    });

    // ── index page of the regulation ──
    const sizeKb = rel => { const f = path.join(ROOT, rel); return fs.existsSync(f) ? Math.round(fs.statSync(f).size / 1024) : 0; };
    const derivation = model.meta.afleiding || { onbekend: [], ontbrekend: [] };
    const gfNote = reg.gfPerHoofdstuk
      ? `<p>Dit besluit kent nog geen gebruiksfuncties. Het filter op gebruiksfunctie volgt hier de indeling in hoofdstukken: woningen en woongebouwen, woonwagens, niet tot bewoning bestemde gebouwen (met de titels voor kantoorgebouwen en logiesgebouwen) en bouwwerken geen gebouw zijnde.</p>`
      : `<p>Het filter op gebruiksfunctie volgt de aansturingstabellen van het besluit zelf: ${stats.aansturingstabellen} tabellen wijzen per gebruiksfunctie de leden aan die gelden. Voor ${stats.metGebruiksfunctie} van de ${stats.artikelen} artikelen is dat zo afgeleid; de overige artikelen (algemene bepalingen, aansturingsartikelen, procedures) staan in geen tabel en worden als &ldquo;niet aangestuurd&rdquo; getoond.${derivation.onbekend.length + derivation.ontbrekend.length ? ` Op ${derivation.onbekend.length + new Set(derivation.ontbrekend).size} plaatsen kon een tabel niet of niet helemaal worden gelezen; die artikelen blijven &ldquo;niet aangestuurd&rdquo;.` : ''}</p>`;
    const prevReg = bySlug[reg.vervangt];
    const nextReg = bySlug[reg.vervangenDoor];
    const regBody = `  <header class="product-head surface-spot"><div class="product-head-inner">
    <p class="pill-label"><a href="${P.BASE}" style="color: inherit; text-decoration: none;">Regelgeving</a> · ${reg.tot ? 'vervallen' : 'geldend'}</p>
    <h1>${reg.slug === 'bbl' ? 'Besluit bouwwerken <span class="accent">leefomgeving</span>' : esc(reg.titel)}</h1>
    <p class="lead">${esc(reg.samenvatting)}</p>
    ${P.tools('nl', true)}
  </div></header>

  <section class="section rg-section"><div class="container"><div class="rg-layout">
      ${sideNav(ix, null)}
      <div class="rg-body rg-narrow">
    ${oldBanner(reg, bySlug)}
    ${ix.pages[0] ? `<nav class="rg-pager rg-start" aria-label="Begin met lezen"><a href="${ix.pages[0].url}"><span>Begin met lezen</span>${esc([P.heading(ix.pages[0].node), A.text(ix.pages[0].node.titel || '')].filter(Boolean).join(' '))}</a></nav>` : ''}
    <dl class="rg-facts">
      <div><dt>Officiële titel</dt><dd>${esc(model.meta.opschrift)}</dd></div>
      <div><dt>Geldigheid</dt><dd>${esc(periodText(reg).replace(/^./, c => c.toUpperCase()))}</dd></div>
      <div><dt>Versie hier</dt><dd>${esc(versionText(reg, model).replace(/^./, c => c.toUpperCase()))}</dd></div>
      <div><dt>Bron</dt><dd><a href="${ix.sourceUrl('')}" rel="noopener external">wetten.overheid.nl/${reg.bwb}</a> · ${esc(reg.publicatie)}</dd></div>
      <div><dt>Omvang</dt><dd>${stats.artikelen} artikelen (${stats.geldend} met tekst${stats.vervallen ? `, ${stats.vervallen} vervallen` : ''}${stats.nogniet ? `, ${stats.nogniet} nog niet in werking` : ''}), ${stats.leden} leden, ${stats.tabellen} tabellen</dd></div>
      ${prevReg || nextReg ? `<div><dt>Voor en na</dt><dd>${prevReg ? `Verving <a href="${P.BASE}${prevReg.slug}/">${esc(prevReg.titel)}</a>` : ''}${prevReg && nextReg ? ' · ' : ''}${nextReg ? `Vervangen door <a href="${P.BASE}${nextReg.slug}/">${esc(nextReg.titel)}</a>` : ''}</dd></div>` : ''}
    </dl>
    ${reg.opmerking ? `<p class="rg-note">${esc(reg.opmerking)}</p>` : ''}
    ${sourceNote(ix)}

    <h2 id="filters">Zoeken en categorieën</h2>
    <p>In <a href="${P.BASE}zoeken/?r=${reg.slug}">de viewer</a> doorzoek je alle artikelen en zet je categorieën aan en uit: gebruiksfunctie, soort bouwen en thema.</p>
    ${gfNote}

    <h2 id="downloads">Downloads</h2>
    <p>De volledige tekst als gestructureerde data, vrij te gebruiken. Wetten en besluiten zijn vrij van auteursrecht (Auteurswet, artikel 11).</p>
    <ul class="rg-downloads">
      <li><a href="/data/regelgeving/${reg.slug}.ifcx" download>${reg.slug}.ifcx</a><span>IFCX: één node per hoofdstuk, afdeling, artikel en lid, met toepassing en verwijzingen</span></li>
      <li><a href="/data/regelgeving/${reg.slug}.json" download>${reg.slug}.json</a><span>JSON: structuur, artikelen, tabellen en de afgeleide categorieën</span></li>
    </ul>

    ${model.meta.aanhef.length ? `<details class="rg-fold"><summary>Aanhef</summary>${r.blocks(model.meta.aanhef)}</details>` : ''}
    ${model.meta.slot.length ? `<details class="rg-fold"><summary>Slotformulier en ondertekening</summary>${r.blocks(model.meta.slot)}</details>` : ''}
      </div>
    </div></div></section>`;
    emit(`wiki/regelgeving/${reg.slug}/index.html`, P.page({
      chrome, url: regUrl, body: regBody,
      crumbs: [{ t: 'Wiki', u: '/wiki/' }, { t: 'Regelgeving', u: P.BASE }, { t: reg.kort }],
      title: `${reg.titel}: volledige tekst — OpenAEC Wiki`,
      description: `${reg.titel} (${reg.bwb}), ${periodText(reg)}: de volledige officiële tekst per hoofdstuk, doorzoekbaar en met filters op gebruiksfunctie, soort bouwen en thema. Ook als IFCX en JSON.`,
    }));
    urls.push(regUrl);

    // ── data files ──
    model.meta.telling = stats;
    emit(`data/regelgeving/${reg.slug}.zoek.json`, '{"v":1,"slug":' + JSON.stringify(reg.slug) + ',"titel":' + JSON.stringify(reg.titel) + ',"kort":' + JSON.stringify(reg.kort)
      + ',"versiedatum":' + JSON.stringify(model.meta.versiedatum) + ',"basis":' + JSON.stringify(regUrl) + ',"paginas":' + JSON.stringify(pageSlugs)
      + ',"groepen":' + JSON.stringify(groups.map(g => ({ t: g.t, p: g.p }))) + ',\n"items":[\n' + items.map(i => JSON.stringify(i)).join(',\n') + '\n]}\n');
    const ifcx = buildIfcx(model, {
      reg, xmlUrl: model.meta.bronXml, gfOrder: A.GEBRUIKSFUNCTIES.map(f => f.id),
      resolve: resolveNode, external,
      pageOf: id => P.ORIGIN + ix.artHref(id),
      nodeKey: node => ix.info.get(node).key,
    });
    emit(`data/regelgeving/${reg.slug}.ifcx`, ifcx.json);
    emit(`data/regelgeving/${reg.slug}.json`, modelJson(model));
    catalogue.push({
      slug: reg.slug, titel: reg.titel, kort: reg.kort, bwbId: reg.bwb, van: reg.van, tot: reg.tot, versiedatum: model.meta.versiedatum, versieTot: model.meta.versieTot || null,
      status: reg.tot ? 'vervallen' : 'geldend', vervangt: reg.vervangt || null, vervangenDoor: reg.vervangenDoor || null,
      url: regUrl, bron: ix.sourceUrl(''), bronXml: model.meta.bronXml, samenvatting: reg.samenvatting,
      telling: stats, paginas: ix.pages.length, ifcxNodes: ifcx.nodes, zoekItems: items.length,
      bestanden: { json: `/data/regelgeving/${reg.slug}.json`, ifcx: `/data/regelgeving/${reg.slug}.ifcx`, zoekindex: `/data/regelgeving/${reg.slug}.zoek.json` },
    });
  }

  // ── catalogue ──
  const categories = {
    gebruiksfunctie: A.GEBRUIKSFUNCTIES.map(f => ({ id: f.id, naam: f.naam })),
    soortBouwen: A.SOORTEN.map(s => ({ id: s.id, naam: s.naam })),
    thema: A.THEMAS.map(t => ({ id: t.id, naam: t.naam })),
  };
  emit('data/regelgeving/index.json', JSON.stringify({
    schema: 'openaec-regelgeving-catalogus/1',
    toelichting: `Nederlandse bouwregelgeving, overgenomen uit het Basiswettenbestand. ${NOTICE}`,
    overzicht: P.BASE, viewer: `${P.BASE}zoeken/`, categorieen: categories, regelingen: catalogue,
  }, null, 2) + '\n');

  // ── viewer ──
  const chips = (name, list, label) => `<fieldset class="rg-group"><legend>${label}</legend><div class="rg-chips">${list.map(x => `<button type="button" class="rg-chip" data-rg-${name}="${x.id}" aria-pressed="false">${esc(x.naam)}</button>`).join('')}</div></fieldset>`;
  const config = { regelingen: catalogue.map(c => ({ slug: c.slug, titel: c.titel, kort: c.kort, index: c.bestanden.zoekindex, status: c.status, van: c.van, tot: c.tot, versiedatum: c.versiedatum, artikelen: c.telling.artikelen })), categorieen: categories };
  const viewerBody = `  <header class="rg-head surface-spot"><div class="rg-head-inner">
    <p class="pill-label"><a href="${P.BASE}">Regelgeving</a> · viewer</p>
    <h1>Bouwregelgeving <span class="accent">doorzoeken</span></h1>
    <p class="rg-head-lead">Zoek in de volledige tekst van het Bbl en de Bouwbesluiten van 2012, 2003 en 1992, en zet categorieën aan en uit.</p>
    ${P.tools('nl', true)}
  </div></header>

  <section class="section rg-section"><div class="container">
    <div class="rg-viewer" id="rg-viewer">
      <form class="rg-panel" id="rg-panel" role="search" aria-label="Zoeken en filteren">
        <div class="rg-searchrow">
          <label class="wiki-sr" for="rg-q">Zoek in de regelgeving</label>
          <input id="rg-q" name="q" type="search" placeholder="Zoek: brandcompartiment, meetniveau, 4.17 …" autocomplete="off" spellcheck="false">
          <button type="submit" class="btn btn-primary">Zoek</button>
        </div>
        <fieldset class="rg-group"><legend>Regeling</legend><div class="rg-chips">${catalogue.map((c, i) => `<label class="rg-check"><input type="checkbox" name="r" value="${c.slug}"${i === 0 ? ' checked' : ''}> <span>${esc(c.kort)}</span> <small>${c.status === 'geldend' ? 'geldend' : c.van.slice(0, 4) + '–' + (c.tot || '').slice(0, 4)}</small></label>`).join('')}</div></fieldset>
        ${chips('gf', categories.gebruiksfunctie, 'Gebruiksfunctie')}
        ${chips('sb', categories.soortBouwen, 'Soort bouwen')}
        ${chips('th', categories.thema, 'Thema')}
        <div class="rg-options">
          <label class="rg-check"><input type="checkbox" id="rg-onb" checked> <span>Ook artikelen tonen waarvoor de categorie niet is afgeleid</span></label>
          <button type="button" class="rg-reset" id="rg-reset">Wis alle filters</button>
        </div>
        <p class="rg-legend">Geen keuze in een groep betekent: alles. Meer keuzes in één groep tellen als &ldquo;of&rdquo;, groepen onderling als &ldquo;en&rdquo;. Bij een gebruiksfunctie zie je alleen de artikelen en leden die de aansturingstabellen daarvoor aanwijzen. Artikelen die in geen tabel staan, krijgen het label <span class="rg-tag rg-tag-q">niet aangestuurd</span>: daarvoor is niet afgeleid of ze gelden.</p>
      </form>
      <div class="rg-results" id="rg-results" aria-live="polite">
        <noscript><p class="rg-note">De viewer werkt met JavaScript. Zonder JavaScript lees je de teksten via de inhoudsopgave van elke regeling: ${catalogue.map(c => `<a href="${c.url}">${esc(c.kort)}</a>`).join(', ')}.</p></noscript>
        <p class="rg-status" id="rg-status">Zoekindex laden…</p>
        <div id="rg-list"></div>
      </div>
    </div>
    <p class="rg-bron"><strong>Bron:</strong> Basiswettenbestand, ${catalogue.map(c => `${esc(c.kort)} (${c.bwbId}, versie ${P.datum(c.versiedatum)})`).join('; ')}. ${NOTICE}</p>
    <script type="application/json" id="rg-config">${JSON.stringify(config).replace(/</g, '\\u003c')}</script>
  </div></section>`;
  emit('wiki/regelgeving/zoeken/index.html', P.page({
    chrome, url: `${P.BASE}zoeken/`, body: viewerBody,
    crumbs: [{ t: 'Wiki', u: '/wiki/' }, { t: 'Regelgeving', u: P.BASE }, { t: 'Zoeken en filteren' }],
    title: 'Bouwregelgeving doorzoeken: Bbl en Bouwbesluiten — OpenAEC Wiki',
    description: 'Doorzoek de volledige tekst van het Besluit bouwwerken leefomgeving en de Bouwbesluiten 2012, 2003 en 1992. Filter op gebruiksfunctie, nieuwbouw of bestaande bouw en thema.',
  }));
  urls.push(`${P.BASE}zoeken/`);

  // ── practical handbook ──
  urls.push(...buildPraktijk({ root: ROOT, ix: ixs.find(x => x.reg.slug === 'bbl'), P, chrome, emit, notice: NOTICE }));

  // ── overview, Dutch and English ──
  const order = REGS.slice().reverse();
  const cat = Object.fromEntries(catalogue.map(c => [c.slug, c]));
  const timeline = lang => `<ol class="rg-timeline">${order.map(reg => {
    const c = cat[reg.slug];
    const years = `${reg.van.slice(0, 4)}–${reg.tot ? String(+reg.tot.slice(0, 4) + (reg.tot.endsWith('12-31') ? 1 : 0)) : (lang === 'en' ? 'now' : 'nu')}`;
    const next = bySlug[reg.vervangenDoor];
    const facts = lang === 'en'
      ? `${c.telling.artikelen} articles · ${c.telling.tabellen} tables · ${P.datum(reg.van, 'en')} – ${reg.tot ? P.datum(reg.tot, 'en') : 'in force'}`
      : `${c.telling.artikelen} artikelen · ${c.telling.tabellen} tabellen · ${P.datum(reg.van)} – ${reg.tot ? P.datum(reg.tot) : 'geldend'}`;
    const repl = next ? (lang === 'en' ? `Replaced by ${next.titel}.` : `Vervangen door ${next.lidwoord} ${next.titel}.`) : (lang === 'en' ? 'The rules in force today.' : 'De regels die nu gelden.');
    return `<li class="rg-time${reg.tot ? '' : ' rg-time-now'}"><span class="rg-time-y">${years}</span><div class="rg-time-b"><h3><a href="${P.BASE}${reg.slug}/"${lang === 'en' ? ' hreflang="nl"' : ''}>${esc(reg.titel)}</a></h3><p>${esc(lang === 'en' ? reg.samenvattingEn : reg.samenvatting)} ${esc(repl)}</p><p class="rg-time-m">${esc(facts)} · ${c.bwbId}</p></div></li>`;
  }).join('')}</ol>`;

  const overviewBody = `  <header class="product-head surface-spot"><div class="product-head-inner">
    <p class="pill-label"><a href="/wiki/" style="color: inherit; text-decoration: none;">Wiki</a> · regelgeving</p>
    <h1>Bouwregelgeving: Bbl en de <span class="accent">Bouwbesluiten</span></h1>
    <p class="lead">De volledige tekst van het Besluit bouwwerken leefomgeving en zijn voorgangers, per artikel te lezen, te doorzoeken en te filteren op gebruiksfunctie.</p>
    <p><a class="btn btn-primary" href="${P.BASE}zoeken/">Zoeken en filteren</a> <a class="btn btn-ghost" href="${P.BASE}praktijk/">Bbl in de praktijk</a> <a class="btn btn-ghost" href="${P.BASE}bbl/">Naar het Bbl</a></p>
    ${P.tools('nl', false)}
  </div></header>

  <section class="section rg-section"><div class="container rg-narrow">
    <p class="nl-kennis-note"><span class="nl-kennis">Nederlandse bouwkennis</span> Dit is Nederlandse wet- en regelgeving, in het Nederlands.</p>
    <h2 id="tijdlijn">Vier besluiten, één lijn</h2>
    <p>Sinds 1992 staan de technische eisen aan bouwwerken in één landelijk besluit. Dat besluit is drie keer vervangen. Voor een bestaand gebouw of een oude vergunning heb je vaak de tekst van toen nodig; daarom staan alle vier hier.</p>
    ${timeline('nl')}

    <h2 id="gebruik">Wat je hier kunt</h2>
    <ul class="rg-plain">
      <li><strong>Lezen.</strong> Elke regeling heeft een inhoudsopgave en pagina's per hoofdstuk, afdeling of paragraaf. Elk artikel heeft een eigen anker en een knop om de link te kopiëren. Tabellen staan er als echte tabellen in.</li>
      <li><strong>Zoeken.</strong> <a href="${P.BASE}zoeken/">De viewer</a> doorzoekt alle artikelen van de regelingen die je aanvinkt, op woord of artikelnummer.</li>
      <li><strong>Categorieën aan en uit.</strong> Kies een gebruiksfunctie (woonfunctie, kantoorfunctie, …), nieuwbouw of bestaande bouw en een thema. Je ziet dan alleen de artikelen en leden die daarvoor gelden.</li>
      <li><strong>Toepassen.</strong> <a href="${P.BASE}praktijk/">Bbl in de praktijk</a> legt per onderwerp uit wat de eis is, hoe je die toepast en waar het vaak misgaat.</li>
      <li><strong>Hergebruiken.</strong> Elke regeling is te downloaden als IFCX en als JSON.</li>
    </ul>

    <h2 id="filters">Hoe de categorieën tot stand komen</h2>
    <p>De categorieën zijn afgeleid uit de regelingen zelf, niet met de hand toegekend. De gebruiksfunctie komt uit de aansturingstabellen: de tabellen waarin het besluit per gebruiksfunctie aangeeft welke leden van welke artikelen gelden. Soort bouwen en thema volgen uit de koppen van hoofdstukken, afdelingen en paragrafen. Waar een artikel in geen tabel staat, of een tabel in de bron niet klopt, zeggen we dat erbij en raden we niet.</p>
    <p>Het Bouwbesluit van 1992 kent nog geen gebruiksfuncties. Daar volgt het filter de hoofdstukken: woningen en woongebouwen, woonwagens, niet tot bewoning bestemde gebouwen en bouwwerken geen gebouw zijnde.</p>

    <h2 id="bron">Bron en status</h2>
    <p>Wetten, besluiten en verordeningen zijn vrij van auteursrecht (Auteurswet, artikel 11). De teksten zijn overgenomen uit het Basiswettenbestand van de overheid, de bron achter wetten.overheid.nl.</p>
    <ul class="rg-plain">${catalogue.map(c => `<li><a href="${c.url}">${esc(c.titel)}</a>: ${c.bwbId}, ${c.status === 'geldend' ? 'versie geldend vanaf ' + P.datum(c.versiedatum) : 'laatste versie, van ' + P.datum(c.versiedatum)}. <a href="${c.bron}" rel="noopener external">Officiële tekst</a></li>`).join('')}</ul>
    <p class="rg-bron"><strong>Let op:</strong> ${NOTICE} Het Bbl wordt geregeld gewijzigd; de datum bij elke tekst zegt welke versie je leest. De ministeriële regelingen bij deze besluiten (de Omgevingsregeling, de Regeling Bouwbesluit 2012 en de Regeling Bouwbesluit 2003) staan hier niet.</p>
  </div></section>`;
  emit('wiki/regelgeving/index.html', P.page({
    chrome, url: P.BASE, body: overviewBody,
    alternates: { nl: P.BASE, en: '/en' + P.BASE },
    crumbs: [{ t: 'Wiki', u: '/wiki/' }, { t: 'Regelgeving' }],
    title: 'Bouwregelgeving: Bbl en Bouwbesluit 2012, 2003 en 1992 — OpenAEC Wiki',
    description: 'De volledige tekst van het Besluit bouwwerken leefomgeving (Bbl) en de Bouwbesluiten van 2012, 2003 en 1992. Per artikel te lezen, doorzoekbaar en te filteren op gebruiksfunctie.',
  }));
  urls.unshift(P.BASE);

  const enBody = `  <header class="product-head surface-spot"><div class="product-head-inner">
    <p class="pill-label"><a href="/en/wiki/" style="color: inherit; text-decoration: none;">Wiki</a> · regulations</p>
    <h1>Dutch building regulations: the Bbl and the <span class="accent">Bouwbesluit</span></h1>
    <p class="lead">The full official text of the Dutch building decree in force and its three predecessors, readable per article, searchable and filterable by occupancy class. The texts are in Dutch.</p>
    <p><a class="btn btn-primary" href="${P.BASE}zoeken/" hreflang="nl">Search and filter (Dutch)</a> <a class="btn btn-ghost" href="${P.BASE}bbl/" hreflang="nl">Open the Bbl (Dutch)</a></p>
    ${P.tools('en', false)}
  </div></header>

  <section class="section rg-section"><div class="container rg-narrow">
    <p class="nl-kennis-note"><span class="nl-kennis">Dutch building knowledge</span> This is Dutch legislation. The law text is only available in Dutch; this page explains what you are looking at.</p>
    <h2 id="what">What these are</h2>
    <p>Since 1992 the technical requirements for buildings in the Netherlands have been laid down in one national decree. It sets minimum requirements for structural and fire safety, health, usability, accessibility, energy performance and building services, for new buildings, existing buildings and alterations. The decree has been replaced three times. For an existing building or an old permit you often need the text that applied at the time, so all four are here.</p>
    ${timeline('en')}

    <h2 id="terms">A few terms</h2>
    <ul class="rg-plain">
      <li><strong>Bbl</strong> (Besluit bouwwerken leefomgeving): the decree in force since 1 January 2024, under the Environment and Planning Act (Omgevingswet).</li>
      <li><strong>Bouwbesluit</strong>: Building Decree, the name of the three earlier versions.</li>
      <li><strong>Gebruiksfunctie</strong>: occupancy class. There are twelve, from residential (woonfunctie) and office (kantoorfunctie) to structures that are not buildings.</li>
      <li><strong>Nieuwbouw, bestaande bouw, verbouw</strong>: new construction, existing buildings, alteration. Each has its own level of requirements.</li>
      <li><strong>Aansturingstabel</strong>: the steering table at the start of each section that says which paragraphs of which articles apply to which occupancy class. The filters on this site are derived from these tables.</li>
    </ul>

    <h2 id="use">What you can do</h2>
    <ul class="rg-plain">
      <li>Read each decree chapter by chapter, with an anchor and a copy-link button for every article.</li>
      <li>Search the full text of one or more decrees in the <a href="${P.BASE}zoeken/" hreflang="nl">viewer</a> and switch categories on and off: occupancy class, type of construction and theme.</li>
      <li>Download each decree as IFCX and as JSON: ${catalogue.map(c => `<a href="${c.bestanden.ifcx}" download>${c.slug}.ifcx</a>`).join(', ')}.</li>
    </ul>

    <h2 id="source">Source and status</h2>
    <p>Dutch laws and decrees are free of copyright (Auteurswet, article 11). The texts are copied from the Basiswettenbestand, the government database behind wetten.overheid.nl.</p>
    <ul class="rg-plain">${catalogue.map(c => `<li><a href="${c.url}" hreflang="nl">${esc(c.titel)}</a>: ${c.bwbId}, ${c.status === 'geldend' ? 'version in force from ' + P.datum(c.versiedatum, 'en') : 'last version, of ' + P.datum(c.versiedatum, 'en')}. <a href="${c.bron}" rel="noopener external" hreflang="nl">Official text</a></li>`).join('')}</ul>
    <p class="rg-bron"><strong>Note:</strong> the official publication on wetten.overheid.nl and officielebekendmakingen.nl is the authoritative text. The Bbl is amended regularly; the date shown with each text tells you which version you are reading. The ministerial regulations that go with these decrees are not included.</p>
  </div></section>`;
  emit('en/wiki/regelgeving/index.html', P.page({
    lang: 'en', chrome: chromeEn, url: '/en' + P.BASE, body: enBody,
    alternates: { nl: P.BASE, en: '/en' + P.BASE },
    crumbs: [{ t: 'Wiki', u: '/en/wiki/' }, { t: 'Regulations' }],
    title: 'Dutch building regulations: Bbl and Bouwbesluit 2012, 2003 and 1992 — OpenAEC Wiki',
    description: 'What the Dutch building decrees are (Bbl and the Bouwbesluit of 2012, 2003 and 1992), with links to the full official Dutch text, searchable and filterable by occupancy class.',
  }));
  urls.push('/en' + P.BASE);
  return urls;
}

// ── sitemap ──────────────────────────────────────────────────────────────

function updateSitemap(urls) {
  const file = path.join(ROOT, 'sitemap.xml');
  const raw = fs.readFileSync(file, 'utf8');
  const eol = raw.includes('\r\n') ? '\r\n' : '\n';
  const own = new RegExp(`^[ \\t]*<url><loc>${P.ORIGIN}(/en)?${P.BASE}[^<]*</loc>.*\\n`, 'gm');
  let sm = raw.replace(/\r\n/g, '\n').replace(own, '');
  const rows = urls.map(u => {
    const depth = u.replace(/^\/en/, '').split('/').length;
    const priority = depth <= 5 ? '0.7' : '0.5';
    return `  <url><loc>${P.ORIGIN}${u}</loc><changefreq>monthly</changefreq><priority>${priority}</priority></url>\n`;
  }).join('');
  sm = sm.replace(/<\/urlset>/, rows + '</urlset>');
  const out = eol === '\n' ? sm : sm.replace(/\n/g, eol);
  if (out === raw) return;
  written.push('sitemap.xml');
  if (!CHECK) fs.writeFileSync(file, out);
}

/** Remove text pages of an earlier run that no longer exist (a chapter that was split differently). */
function prune() {
  for (const name of [...REGS.map(reg => reg.slug), 'praktijk']) {
    const dir = path.join(ROOT, 'wiki', 'regelgeving', name);
    if (!fs.existsSync(dir)) continue;
    const visit = d => {
      for (const e of fs.readdirSync(d, { withFileTypes: true })) {
        const p = path.join(d, e.name);
        if (e.isDirectory()) { visit(p); if (!CHECK && !fs.readdirSync(p).length) fs.rmdirSync(p); }
        else if (!kept.has(path.normalize(p))) { written.push(path.relative(ROOT, p).split(path.sep).join('/') + ' (verwijderd)'); if (!CHECK) fs.unlinkSync(p); }
      }
    };
    visit(dir);
  }
}

// ── main ─────────────────────────────────────────────────────────────────

const EN_SUMMARY = {
  bbl: 'The national rules for structures under the Environment and Planning Act: existing buildings, new construction, alteration, use, and construction and demolition work.',
  'bouwbesluit-2012': 'In force from 1 April 2012 until 31 December 2023. Merged the technical requirements, the rules for use and the rules for construction and demolition into one decree.',
  'bouwbesluit-2003': 'In force from 1 January 2003 until 1 April 2012. Introduced the occupancy classes and the tables per section, with separate parts for new and existing buildings.',
  'bouwbesluit-1992': 'The first national Building Decree, in force from 1 October 1992 until 31 December 2002. Organised by type of structure: dwellings, caravans, non-residential buildings and structures that are not buildings.',
};

(async () => {
  console.log(`Regelgeving bouwen (${FETCH ? 'bron: Basiswettenbestand, cache ' + CACHE : 'bron: data/regelgeving/*.json'})`);
  const ixs = [];
  for (const reg of REGS) {
    reg.samenvattingEn = EN_SUMMARY[reg.slug];
    const model = FETCH ? await fetchModel(reg) : readModel(reg);
    const report = A.derive(model, reg);
    model.meta = Object.assign({}, model.meta, {
      slug: reg.slug, titel: reg.titel, kort: reg.kort, van: reg.van, tot: reg.tot,
      bron: `https://wetten.overheid.nl/${reg.bwb}/${model.meta.versiedatum}`,
      kennisgeving: `Overgenomen uit het Basiswettenbestand. ${NOTICE}`,
      afleiding: { aansturingstabellen: report.tabellen, kolommen: report.kolommen, onbekend: report.onbekend, ontbrekend: [...new Set(report.ontbrekend)] },
    });
    ixs.push(indexRegulation(reg, model));
    console.log(`  ${reg.slug}: ${Object.keys(model.artikelen).length} artikelen, versie ${model.meta.versiedatum}, ${report.tabellen} aansturingstabellen`
      + (report.onbekend.length + report.ontbrekend.length ? `, ${report.onbekend.length + new Set(report.ontbrekend).size} niet afgeleid` : ''));
  }
  const urls = build(ixs);
  prune();
  updateSitemap(urls);
  console.log(`  ${urls.length} pagina's; ${written.length} bestanden ${CHECK ? 'zouden wijzigen' : 'geschreven'}`);
  if (written.length && written.length <= 12) written.forEach(f => console.log('    ' + f));
  if (CHECK && written.length) process.exit(1);
})().catch(e => { console.error('Fout: ' + e.message); process.exit(1); });
