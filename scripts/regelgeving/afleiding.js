'use strict';

// Derives the three filter categories of the regulations viewer from the
// structure of each regulation. Nothing here is typed in by hand per article:
//
//   gebruiksfunctie  from the steering tables ("aansturingstabellen") that
//                    say which paragraphs (leden) of which articles apply to
//                    which occupancy class. For the 1992 decree, which has no
//                    such tables, from the chapter the article is in.
//   soort bouwen     from the headings above the article.
//   thema            from the headings above the article.
//
// When a category cannot be derived for an article it is left empty and the
// viewer says so; it is never guessed.

const GEBRUIKSFUNCTIES = [
  { id: 'woonfunctie', naam: 'Woonfunctie', re: /^woonfunctie/ },
  { id: 'bijeenkomstfunctie', naam: 'Bijeenkomstfunctie', re: /^bijeenkomstfunctie/ },
  { id: 'celfunctie', naam: 'Celfunctie', re: /^celfunctie/ },
  { id: 'gezondheidszorgfunctie', naam: 'Gezondheidszorgfunctie', re: /^gezondheidszorgfunctie/ },
  { id: 'industriefunctie', naam: 'Industriefunctie', re: /^industriefunctie/ },
  { id: 'kantoorfunctie', naam: 'Kantoorfunctie', re: /^kantoorfunctie/ },
  { id: 'logiesfunctie', naam: 'Logiesfunctie', re: /^logiesfunctie/ },
  { id: 'onderwijsfunctie', naam: 'Onderwijsfunctie', re: /^onderwijsfunctie/ },
  { id: 'sportfunctie', naam: 'Sportfunctie', re: /^sportfunctie/ },
  { id: 'winkelfunctie', naam: 'Winkelfunctie', re: /^winkelfunctie/ },
  { id: 'overige-gebruiksfunctie', naam: 'Overige gebruiksfunctie', re: /^overige gebruiksfunctie/ },
  { id: 'bouwwerk-geen-gebouw', naam: 'Bouwwerk geen gebouw zijnde', re: /^bouwwerk,? geen gebouw zijnde/ },
];
const ALL_GF = (1 << GEBRUIKSFUNCTIES.length) - 1;

const SOORTEN = [
  { id: 'nieuwbouw', naam: 'Nieuwbouw' },
  { id: 'bestaande-bouw', naam: 'Bestaande bouw' },
  { id: 'verbouw', naam: 'Verbouw' },
  { id: 'gebruik', naam: 'Gebruik' },
  { id: 'bouw-en-sloop', naam: 'Bouw- en sloopwerkzaamheden' },
];

const THEMAS = [
  { id: 'veiligheid', naam: 'Veiligheid', re: /veiligheid/ },
  { id: 'gezondheid', naam: 'Gezondheid', re: /gezondheid/ },
  { id: 'duurzaamheid', naam: 'Duurzaamheid', re: /duurzaamheid|energiezuinigheid|milieu|energielabel|labelverplichting/ },
  { id: 'bruikbaarheid', naam: 'Bruikbaarheid', re: /bruikbaarheid/ },
  { id: 'toegankelijkheid', naam: 'Toegankelijkheid', re: /toegankelijkheid/ },
  { id: 'installaties', naam: 'Installaties', re: /installaties/ },
  { id: 'gebruik', naam: 'Gebruik', re: /\bgebruik van (bouwwerken|een bouwwerk)/ },
];

const text = html => html.replace(/<br>/g, ' ').replace(/<[^>]+>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
const cellHtml = cell => (typeof cell === 'string' ? cell : cell.h);

/** Expand the compact rows of a table block into a full grid of cell texts. */
function grid(tb) {
  const rows = [...tb.head, ...tb.body];
  const out = [];
  const pending = [];                         // per column: { left, value }
  for (const row of rows) {
    const line = new Array(tb.n).fill(null);
    let col = 0;
    for (const cell of row) {
      while (col < tb.n && pending[col] && pending[col].left > 0) col++;
      const cs = typeof cell === 'string' ? 1 : cell.cs || 1;
      const rs = typeof cell === 'string' ? 1 : cell.rs || 1;
      const value = text(cellHtml(cell));
      for (let c = col; c < col + cs && c < tb.n; c++) {
        line[c] = { v: value, first: c === col, top: true };
        pending[c] = { left: rs, value };
      }
      col += cs;
    }
    for (let c = 0; c < tb.n; c++) {
      if (!line[c] && pending[c] && pending[c].left > 0) line[c] = { v: pending[c].value, first: false, top: false };
      if (!line[c]) line[c] = { v: '', first: true, top: true };
      if (pending[c] && pending[c].left > 0) pending[c].left--;
    }
    out.push(line);
  }
  return out;
}

const isDash = v => /^[–—‐-]+$/.test(v);

/** Which paragraph numbers a column header such as "1", "*" or "1 en 2" names. */
function parseLid(v) {
  const s = v.replace(/\s+/g, ' ').trim();
  if (s === '*') return ['*'];
  if (/^\d+[a-z]?$/i.test(s)) return [s];
  const part = /^(\d+), ?[a-z]$/i.exec(s);          // "3, a": part a of paragraph 3
  if (part) return [part[1]];
  if (/^\d+[a-z]?( ?(,|en) ?\d+[a-z]?)+$/i.test(s)) return s.split(/,|en/).map(x => x.trim()).filter(Boolean);
  const range = /^(\d+) ?(?:t\/m|tot en met|[–-]) ?(\d+)$/.exec(s);
  if (range && +range[2] >= +range[1] && +range[2] - +range[1] < 40) {
    const list = [];
    for (let n = +range[1]; n <= +range[2]; n++) list.push(String(n));
    return list;
  }
  return null;
}

/**
 * Read one steering table. Returns null when the block is not one, otherwise
 * { kolommen: [{ artikel, leden, rijen: [{ gf, sub, geldt }] }], onbekend }.
 */
function parseSteering(tb) {
  if (tb.n < 4 || tb.head.length + tb.body.length < 5) return null;
  const g = grid(tb);
  if (!/^gebruiksfunctie/i.test(g[0][0].v)) return null;

  // The column range headed "leden van toepassing".
  let from = -1;
  let to = -1;
  for (let c = 0; c < tb.n; c++) {
    if (/leden van toepassing/i.test(g[0][c].v)) { if (from < 0) from = c; to = c; }
    else if (from >= 0 && to >= 0 && c > to && g[0][c].v) break;
  }
  if (from < 0) return null;

  // The header rows labelled "artikel" and "lid". The label sits in the last
  // label column; the columns to its right, up to the end of the "leden van
  // toepassing" range, each name one article and one paragraph.
  let artRow = -1;
  let lidRow = -1;
  let labelEnd = -1;
  for (let r = 1; r < Math.min(g.length, 12) && artRow < 0; r++) {
    for (let c = 0; c < to; c++) {
      if (g[r][c].first && /^artikel$/i.test(g[r][c].v)) {
        artRow = r;
        labelEnd = c;
        while (labelEnd + 1 < to && !g[r][labelEnd + 1].first && g[r][labelEnd + 1].v === g[r][c].v) labelEnd++;
        break;
      }
    }
  }
  if (artRow >= 0) {
    for (let r = artRow + 1; r <= artRow + 2 && r < g.length && lidRow < 0; r++) {
      const labels = g[r].slice(0, labelEnd + 1).filter(x => x.first && x.v).map(x => x.v.toLowerCase());
      const values = g[r].slice(labelEnd + 1, to + 1).map(x => x.v).filter(Boolean);
      if (labels.length === 1 && /^(lid|leden)$/.test(labels[0])) lidRow = r;
      else if (!labels.length && r === artRow + 1 && values.length && values.every(v => parseLid(v))) lidRow = r;
    }
  }
  if (artRow < 0 || lidRow < 0) return { kolommen: [], onbekend: ['koprijen "artikel" en "lid" niet gevonden'] };
  from = labelEnd + 1;

  const columns = [];
  const unknown = [];
  let current = '';
  for (let c = from; c <= to; c++) {
    const art = g[artRow][c].v.replace(/\s+/g, '').replace(/^(\d+),(\d+[a-z]?)$/i, '$1.$2');
    if (art) current = art;
    const lidText = g[lidRow][c].v;
    if (!current || !lidText) continue;
    if (!/^\d+(\.\d+)*[a-z]*$/i.test(current)) { unknown.push(`artikelkop "${current}"`); continue; }
    const leden = parseLid(lidText);
    if (!leden) { unknown.push(`artikel ${current}: lidkop "${lidText}"`); continue; }
    columns.push({ c, artikel: current, leden, rijen: [] });
  }

  // Body rows. A numbered row names an occupancy class; the rows under it
  // without a number are its subdivisions.
  let gf = -1;                 // index of the current occupancy class, -2 = rest row
  const seen = new Set();
  for (let r = lidRow + 1; r < g.length; r++) {
    const cells = g[r].slice(0, from).filter(x => x.first && x.v).map(x => x.v);
    if (!cells.length) continue;
    const label = cells.join(' ');
    const numbered = g[r][0].first && /^\d+[.)]?(\s|$)/.test(g[r][0].v);
    const name = (numbered ? (cells.length > 1 ? cells.slice(1).join(' ') : cells[0].replace(/^\d+[.)]?\s*/, '')) : label).toLowerCase();
    let sub = '';
    const idx = GEBRUIKSFUNCTIES.findIndex(f => f.re.test(name));
    if (/^alle (niet hierboven genoemde|overige|andere) gebruiksfuncties/.test(name)) gf = -2;
    else if (/^alle gebruiksfuncties/.test(name)) gf = -3;
    else if (numbered && idx >= 0) gf = idx;
    else if (numbered) { unknown.push(`rij "${label}"`); gf = -1; continue; }
    else if (cells.length === 1 && idx >= 0 && g[r][0].v === cells[0]) gf = idx;          // unnumbered main row
    else sub = cells.length > 1 && /^[a-z0-9]{1,2}[.)]?$/i.test(cells[0]) && !g[r][0].v ? cells.slice(1).join(' ') : label;
    if (gf === -1) continue;
    const marks = columns.map(col => g[r][col.c].v);
    // A class row without any positive mark is a group heading (its subdivisions
    // follow) or a class to which nothing applies; either way it adds no rule.
    if (marks.every(v => v === '') || (!sub && marks.every(v => v === '' || isDash(v)))) { if (gf >= 0) seen.add(gf); continue; }
    let mask;
    if (gf >= 0) { mask = 1 << gf; seen.add(gf); }
    else if (gf === -3) mask = ALL_GF;
    else { mask = 0; for (let i = 0; i < GEBRUIKSFUNCTIES.length; i++) if (!seen.has(i)) mask |= 1 << i; }
    columns.forEach((col, i) => {
      const v = marks[i];
      col.rijen.push({ mask, sub, geldt: v !== '' && !isDash(v) });
      if (/^\d+[a-z]?$/i.test(v) && !col.leden.includes(v) && !col.leden.includes('*') && !col.bad) col.bad = `markering "${v}" past niet bij de kolomkop`;
      if (v === '*' && !col.leden.includes('*') && !col.bad) col.bad = 'markering "*" past niet bij de kolomkop';
    });
  }
  // Cross-check: a mark repeats the paragraph number of its column. A column
  // whose marks do not match its own header is left out; when that is more
  // than a third of the columns the table is shifted and is left out as a whole.
  const bad = columns.filter(col => col.bad);
  if (bad.length * 3 > columns.length) {
    return { kolommen: [], onbekend: [`${bad.length} van ${columns.length} kolommen passen niet bij de kolomkop (eerste: artikel ${bad[0].artikel} lid ${bad[0].leden.join(',')}, ${bad[0].bad}); tabel niet gebruikt`] };
  }
  for (const col of bad) unknown.push(`kolom artikel ${col.artikel} lid ${col.leden.join(',')}: ${col.bad}; kolom niet gebruikt`);
  return { kolommen: columns.filter(col => !col.bad), onbekend: unknown };
}

/** Walk the structure and call fn(article, ancestors) for every article reference. */
function eachArticle(model, fn) {
  const visit = (items, ancestors) => {
    for (const item of items) {
      if (item.t === 'a') fn(model.artikelen[item.id], ancestors);
      else if (item.t === 's') visit(item.inhoud, [...ancestors, item]);
    }
  };
  visit(model.structuur, []);
}

function soortFromHeadings(ancestors, art, reg) {
  const own = text(art.titel || '').toLowerCase();
  if (/^\(?verbouw\b/.test(own)) return ['verbouw'];
  for (let i = ancestors.length - 1; i >= 0; i--) {
    const t = text(ancestors[i].titel || '').toLowerCase();
    const out = [];
    if (/nieuwbouw/.test(t) || (reg.bouwenIsNieuwbouw && /omtrent het bouwen van/.test(t))) out.push('nieuwbouw');
    if (/bestaande bouw|staat van bestaande/.test(t)) out.push('bestaande-bouw');
    if (/^verbouw\b/.test(t)) out.push('verbouw');
    if (/\bgebruik van (bouwwerken|een bouwwerk)|^gebruiksmelding/.test(t)) out.push('gebruik');
    if (/bouw- en sloopwerkzaamheden|sloopwerkzaamheden|bouwwerkzaamheden|sloopafval/.test(t)) out.push('bouw-en-sloop');
    if (out.length) return out;
  }
  return [];
}

function themaFromHeadings(ancestors) {
  const out = [];
  for (const node of ancestors) {
    if (!['hoofdstuk', 'afdeling', 'titeldeel'].includes(node.soort)) continue;
    const t = text(node.titel || '').toLowerCase();
    for (const thema of THEMAS) if (thema.re.test(t) && !out.includes(thema.id)) out.push(thema.id);
  }
  return THEMAS.map(t => t.id).filter(id => out.includes(id));
}

const maskToIds = mask => GEBRUIKSFUNCTIES.filter((f, i) => mask & (1 << i)).map(f => f.id);
const idsToMask = ids => (ids || []).reduce((m, id) => m | (1 << GEBRUIKSFUNCTIES.findIndex(f => f.id === id)), 0);

/**
 * Fill art.toepassing for every article of the model.
 *   soort, thema  arrays of ids (possibly empty)
 *   gf            null, or { wijze, bron, artikel?: [ids], leden?: { nr: [ids] }, deels?: { nr|'*': { gfId: [subdivisions] } } }
 *   aansturing    true for the article that holds a steering table
 */
function derive(model, reg) {
  const report = { tabellen: 0, kolommen: 0, onbekend: [], ontbrekend: [] };
  for (const art of Object.values(model.artikelen)) delete art.toepassing;

  eachArticle(model, (art, ancestors) => {
    art.toepassing = { soort: soortFromHeadings(ancestors, art, reg), thema: themaFromHeadings(ancestors), gf: null };
    if (reg.gfPerHoofdstuk) {
      for (const rule of reg.gfPerHoofdstuk) {
        if (ancestors.some(n => rule.re.test(`${n.label} ${n.nr} ${text(n.titel || '')}`))) {
          art.toepassing.gf = { wijze: 'structuur', bron: rule.bron, artikel: rule.gf.slice() };
          if (rule.deels) art.toepassing.gf.deels = { '*': Object.fromEntries(rule.gf.map(id => [id, [rule.deels]])) };
        }
      }
    }
  });

  // Steering tables.
  const collect = (blocks, found) => {
    for (const b of blocks) {
      if (b.t === 'tb') found.push(b);
      else if (b.t === 'lid') collect(b.b, found);
      else if (b.t === 'ul') b.i.forEach(item => collect(item.b, found));
    }
    return found;
  };
  for (const art of Object.values(model.artikelen)) {
    for (const tb of collect(art.inhoud, [])) {
      const parsed = parseSteering(tb);
      if (!parsed) continue;
      tb.aansturing = true;
      art.toepassing.aansturing = true;
      report.tabellen++;
      const bron = text(tb.titel || '') || `tabel bij artikel ${art.nr}`;
      parsed.onbekend.forEach(u => report.onbekend.push(`${bron}: ${u}`));
      for (const col of parsed.kolommen) {
        const target = Object.values(model.artikelen).find(a => a.nr === col.artikel);
        if (!target) { report.ontbrekend.push(`${bron}: artikel ${col.artikel} bestaat niet in deze versie`); continue; }
        report.kolommen++;
        const t = target.toepassing;
        if (!t.gf || t.gf.wijze !== 'aansturingstabel') t.gf = { wijze: 'aansturingstabel', bron, leden: {} };
        else if (!t.gf.bron.split('; ').includes(bron)) t.gf.bron += '; ' + bron;
        let mask = 0;
        const perGf = {};                 // gf index -> { all: n, on: [sub labels] }
        for (const row of col.rijen) {
          for (let i = 0; i < GEBRUIKSFUNCTIES.length; i++) {
            if (!(row.mask & (1 << i))) continue;
            const e = perGf[i] || (perGf[i] = { n: 0, on: [] });
            e.n++;
            if (row.geldt) { mask |= 1 << i; e.on.push(row.sub); }
          }
        }
        const partial = {};
        for (const [i, e] of Object.entries(perGf)) {
          if (e.on.length && e.on.length < e.n) partial[GEBRUIKSFUNCTIES[i].id] = e.on.filter(Boolean);
        }
        for (const nr of col.leden) {
          const key = nr === '*' ? '*' : nr;
          const prev = t.gf.leden[key];
          t.gf.leden[key] = maskToIds(idsToMask(prev) | mask);
          if (Object.keys(partial).length) {
            t.gf.deels = t.gf.deels || {};
            const slot = t.gf.deels[key] || (t.gf.deels[key] = {});
            for (const [id, subs] of Object.entries(partial)) slot[id] = [...new Set([...(slot[id] || []), ...subs])];
          }
        }
      }
    }
  }
  // A "*" column names the whole article.
  for (const art of Object.values(model.artikelen)) {
    const gf = art.toepassing.gf;
    if (gf && gf.leden && gf.leden['*']) { gf.artikel = gf.leden['*']; delete gf.leden['*']; }
    if (gf && gf.leden && !Object.keys(gf.leden).length) delete gf.leden;
  }
  return report;
}

/** Bit mask of occupancy classes for one paragraph: number, or -1 when not derived. */
function lidMask(art, lidNr) {
  const gf = art.toepassing && art.toepassing.gf;
  if (!gf) return -1;
  let mask = -1;
  if (gf.artikel) mask = idsToMask(gf.artikel);
  if (gf.leden && lidNr && gf.leden[lidNr]) mask = (mask < 0 ? 0 : mask) | idsToMask(gf.leden[lidNr]);
  return mask;
}

/** Bit mask for the article as a whole: union over its paragraphs, -1 when not derived. */
function articleMask(art) {
  const gf = art.toepassing && art.toepassing.gf;
  if (!gf) return -1;
  let mask = gf.artikel ? idsToMask(gf.artikel) : 0;
  for (const ids of Object.values(gf.leden || {})) mask |= idsToMask(ids);
  return mask;
}

module.exports = { GEBRUIKSFUNCTIES, SOORTEN, THEMAS, ALL_GF, derive, eachArticle, lidMask, articleMask, idsToMask, maskToIds, text, grid, parseSteering };
