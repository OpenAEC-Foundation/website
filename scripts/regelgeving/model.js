'use strict';

// Turns one BWB "toestand" XML file into the regulation model that is stored
// as data/regelgeving/<slug>.json. The model keeps the official text and
// structure and nothing else: the publication metadata that makes up most of
// the XML is dropped.
//
// Shape (all keys Dutch, like the source):
//   meta       citeertitel, opschrift, bwbId, versiedatum, aanhef, slot
//   structuur  ordered items; an item is a block, an article reference
//              { t: 'a', id } or a structural node { t: 's', soort, ... }
//   artikelen  id -> { id, nr, label, titel, status, vd, inhoud }
//
// Blocks: { t: 'p', h } paragraph, { t: 'h', h } heading inside a text,
// { t: 'ul', k, i: [{ n, b }] } list, { t: 'tb', ... } table,
// { t: 'img', ... } figure, { t: 'lid', n, b } numbered paragraph of an
// article. `h` is a small, closed HTML dialect: sup, sub, b, em, u,
// i (editorial note), a r="<bwb>|<path>" (reference inside the collection)
// and a x="<url>" (reference to another law).

const { parse, kids, kid } = require('./xml');

const STRUCTURE = new Set(['hoofdstuk', 'afdeling', 'paragraaf', 'sub-paragraaf', 'titeldeel', 'bijlage', 'divisie']);

function esc(s) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}
function escAttr(s) {
  return esc(s).replace(/"/g, '&quot;');
}

function plain(el) {
  if (typeof el === 'string') return el;
  if (el.tag === 'meta-data') return '';
  return el.children.map(plain).join('');
}
const squash = s => s.replace(/\s+/g, ' ').trim();

function buildModel(xml, options) {
  const ownBwb = options.ownBwb;          // Set of BWB ids that are part of the collection
  const warnings = [];
  const warn = msg => { if (!warnings.includes(msg)) warnings.push(msg); };
  const images = [];

  function link(el) {
    const a = el.attrs;
    const inner = inline(el.children);
    if (!inner) return '';
    if (a['bwb-ng-variabel-deel'] && a['bwb-id'] && ownBwb.has(a['bwb-id'])) {
      return `<a r="${escAttr(a['bwb-id'] + '|' + a['bwb-ng-variabel-deel'])}">${inner}</a>`;
    }
    const doc = a.doc || '';
    if (/^https?:\/\//.test(doc)) return `<a x="${escAttr(doc)}">${inner}</a>`;
    if (/^(jci)?1\.\d+:/.test(doc)) return `<a x="${escAttr('https://wetten.overheid.nl/' + doc)}">${inner}</a>`;
    if (a.reeks === 'Celex' && /^[0-9A-Z()]+$/.test(doc)) {
      return `<a x="${escAttr('https://eur-lex.europa.eu/legal-content/NL/TXT/?uri=CELEX:' + doc)}">${inner}</a>`;
    }
    return inner;
  }

  function inlineRaw(nodes) {
    let out = '';
    for (const c of nodes) {
      if (typeof c === 'string') { out += esc(c); continue; }
      switch (c.tag) {
        case 'meta-data': break;
        case 'sup': out += `<sup>${inlineRaw(c.children)}</sup>`; break;
        case 'inf': out += `<sub>${inlineRaw(c.children)}</sub>`; break;
        case 'nadruk': {
          const type = c.attrs.type || '';
          const tag = /vet/.test(type) ? 'b' : type === 'ondlijn' ? 'u' : 'em';
          out += `<${tag}>${inlineRaw(c.children)}</${tag}>`;
          break;
        }
        case 'intref':
        case 'extref': out += link(c); break;
        case 'redactie': out += `<i>${inlineRaw(c.children)}</i>`; break;
        case 'al': out += inlineRaw(c.children) + ' '; break;
        default:
          warn(`inline element <${c.tag}> is kept as plain text`);
          out += inlineRaw(c.children);
      }
    }
    return out;
  }
  function inline(nodes) {
    return squash(inlineRaw(nodes)).replace(/<(b|em|u|sup|sub)>\s*<\/\1>/g, '');
  }

  // ── tables (CALS) ──────────────────────────────────────────────────────
  function tableBlocks(el) {
    const titleEl = kid(el, 'title');
    const title = titleEl ? inline(titleEl.children) : '';
    const out = [];
    for (const tgroup of kids(el, 'tgroup')) {
      const specs = kids(tgroup, 'colspec');
      const declared = parseInt(tgroup.attrs.cols, 10) || specs.length || 0;
      const colIndex = {};
      specs.forEach((s, i) => {
        const n = parseInt(s.attrs.colnum, 10);
        if (s.attrs.colname) colIndex[s.attrs.colname] = Number.isFinite(n) ? n - 1 : i;
      });
      let width = declared;
      const occupied = [];          // rows still covered by a cell from above, per column
      const convertRows = rows => rows.map(row => {
        const cells = [];
        let cursor = 0;
        const fill = upTo => {
          while (cursor < upTo) {
            if (occupied[cursor] > 0) { cursor++; continue; }
            cells.push('');
            cursor++;
          }
        };
        for (const entry of kids(row, 'entry')) {
          const a = entry.attrs;
          while (occupied[cursor] > 0) cursor++;
          let start = cursor;
          if (a.namest && colIndex[a.namest] !== undefined) start = colIndex[a.namest];
          else if (a.colname && colIndex[a.colname] !== undefined) start = colIndex[a.colname];
          if (start < cursor) start = cursor;
          let end = start;
          if (a.nameend && colIndex[a.nameend] !== undefined) end = Math.max(start, colIndex[a.nameend]);
          fill(start);
          const cs = end - start + 1;
          const rs = (parseInt(a.morerows, 10) || 0) + 1;
          const parts = [];
          for (const c of entry.children) {
            if (typeof c === 'string') { if (c.trim()) parts.push(esc(squash(c))); continue; }
            if (c.tag === 'al') { const h = inline(c.children); if (h) parts.push(h); }
            else if (c.tag !== 'meta-data') { warn(`table cell element <${c.tag}> is kept as text`); const h = inline(c.children); if (h) parts.push(h); }
          }
          const h = parts.join('<br>');
          const align = a.align === 'center' ? 'c' : a.align === 'right' ? 'r' : '';
          if (cs === 1 && rs === 1 && !align) cells.push(h);
          else {
            const cell = { h };
            if (cs > 1) cell.cs = cs;
            if (rs > 1) cell.rs = rs;
            if (align) cell.a = align;
            cells.push(cell);
          }
          for (let c = start; c <= end; c++) occupied[c] = rs;
          cursor = end + 1;
          if (cursor > width) width = cursor;
        }
        fill(width);
        for (let c = 0; c < width; c++) if (occupied[c] > 0) occupied[c]--;
        return cells;
      });
      const head = kid(tgroup, 'thead') ? convertRows(kids(kid(tgroup, 'thead'), 'row')) : [];
      const body = kid(tgroup, 'tbody') ? convertRows(kids(kid(tgroup, 'tbody'), 'row')) : [];
      const block = { t: 'tb', n: width, head, body };
      if (title && !out.length) block.titel = title;
      out.push(block);
    }
    return out;
  }

  // ── blocks ─────────────────────────────────────────────────────────────
  function blocks(nodes) {
    const out = [];
    for (const c of nodes) {
      if (typeof c === 'string') {
        if (c.trim()) out.push({ t: 'p', h: esc(squash(c)) });
        continue;
      }
      switch (c.tag) {
        case 'meta-data':
        case 'kop':
          break;
        case 'al': {
          const h = inline(c.children);
          if (h) out.push({ t: 'p', h });
          break;
        }
        case 'tussenkop': {
          const h = inline(c.children);
          if (h) out.push({ t: 'h', h });
          break;
        }
        case 'lijst': {
          const items = kids(c, 'li').map(li => {
            const nr = kid(li, 'li.nr');
            const item = { b: blocks(li.children.filter(x => typeof x === 'string' || x.tag !== 'li.nr')) };
            if (nr) item.n = squash(plain(nr));
            return item;
          });
          out.push({ t: 'ul', k: c.attrs.type === 'ongemarkeerd' ? 'o' : 'e', i: items });
          break;
        }
        case 'table': {
          const made = tableBlocks(c);
          // Older texts put the table title in a heading just before the table.
          const prev = out[out.length - 1];
          if (made.length && !made[0].titel && prev && prev.t === 'h' && /^(<[a-z]+>)*\s*tabel\b/i.test(prev.h)) {
            made[0].titel = prev.h.replace(/<\/?(em|b|u)>/g, '');
            out.pop();
          }
          out.push(...made);
          break;
        }
        case 'plaatje': {
          const ill = kid(c, 'illustratie');
          if (ill && ill.attrs.naam) {
            const block = { t: 'img', src: ill.attrs.naam };
            if (ill.attrs.breedte) block.w = parseInt(ill.attrs.breedte, 10);
            if (ill.attrs.hoogte) block.hh = parseInt(ill.attrs.hoogte, 10);
            const cap = kid(c, 'bijschrift');
            if (cap) block.cap = inline(cap.children);
            images.push(ill.attrs.naam);
            out.push(block);
          }
          break;
        }
        case 'lid': {
          const nr = kid(c, 'lidnr');
          const lid = { t: 'lid', n: nr ? squash(plain(nr)).replace(/\.$/, '') : '', b: blocks(c.children.filter(x => typeof x === 'string' || x.tag !== 'lidnr')) };
          if (c.attrs.status && c.attrs.status !== 'goed') lid.status = c.attrs.status;
          out.push(lid);
          break;
        }
        default:
          warn(`block element <${c.tag}> is flattened`);
          out.push(...blocks(c.children));
      }
    }
    return out;
  }

  // ── structure ──────────────────────────────────────────────────────────
  const artikelen = {};
  let unnamed = 0;

  function heading(el) {
    const kop = kid(el, 'kop');
    const part = tag => (kop && kid(kop, tag) ? kid(kop, tag) : null);
    return {
      label: part('label') ? squash(plain(part('label'))) : '',
      nr: part('nr') ? squash(plain(part('nr'))) : '',
      titel: part('titel') ? inline(part('titel').children) : '',
    };
  }

  function article(el) {
    const h = heading(el);
    let key = h.nr ? h.nr.replace(/[^0-9A-Za-z.]+/g, '-').replace(/^-+|-+$/g, '') : '';
    if (!key) key = 'zonder-nummer-' + (++unnamed);
    let id = 'art-' + key;
    for (let n = 2; artikelen[id]; n++) id = `art-${key}-${n}`;
    const art = { id, nr: h.nr, label: h.label || 'Artikel', titel: h.titel, status: el.attrs.status || 'goed' };
    if (el.attrs['bwb-ng-variabel-deel']) art.vd = el.attrs['bwb-ng-variabel-deel'];
    art.inhoud = blocks(el.children);
    artikelen[id] = art;
    return { t: 'a', id };
  }

  function structure(nodes) {
    const out = [];
    const loose = [];
    const flush = () => { if (loose.length) { out.push(...blocks(loose)); loose.length = 0; } };
    for (const c of nodes) {
      if (typeof c === 'string') { if (c.trim()) loose.push(c); continue; }
      if (c.tag === 'artikel') { flush(); out.push(article(c)); }
      else if (STRUCTURE.has(c.tag)) {
        flush();
        const h = heading(c);
        const node = { t: 's', soort: c.tag, label: h.label, nr: h.nr, titel: h.titel, status: c.attrs.status || 'goed' };
        if (c.attrs['bwb-ng-variabel-deel']) node.vd = c.attrs['bwb-ng-variabel-deel'];
        node.inhoud = structure(c.children);
        out.push(node);
      } else if (c.tag !== 'kop' && c.tag !== 'meta-data') loose.push(c);
    }
    flush();
    return out;
  }

  const root = parse(xml);
  const toestand = kid(root, 'toestand');
  const wetgeving = toestand && kid(toestand, 'wetgeving');
  if (!wetgeving) throw new Error('not a BWB toestand file: <toestand><wetgeving> is missing');
  const body = kid(wetgeving, 'wet-besluit') || kid(wetgeving, 'regeling') || wetgeving;

  const paragraphs = (el, tags) => {
    const out = [];
    const visit = node => {
      if (typeof node === 'string' || node.tag === 'meta-data') return;
      if (tags.includes(node.tag)) { const h = inline(node.children); if (h) out.push({ t: 'p', h }); return; }
      node.children.forEach(visit);
    };
    if (el) visit(el);
    return out;
  };

  const aanhef = paragraphs(kid(body, 'aanhef'), ['wij', 'considerans.al', 'al']);
  const slot = [];
  const sluiting = kid(body, 'wetsluiting') || kid(body, 'regeling-sluiting');
  if (sluiting) {
    for (const c of kids(sluiting)) {
      if (c.tag === 'slotformulering') slot.push(...paragraphs(c, ['al']));
      else if (c.tag === 'gegeven' || c.tag === 'dagtekening') {
        const dag = c.tag === 'dagtekening' ? c : kid(c, 'dagtekening');
        if (dag) slot.push({ t: 'p', h: esc([kid(dag, 'plaats'), kid(dag, 'datum')].filter(Boolean).map(x => squash(plain(x))).join(', ')) });
        const koning = kid(c, 'koning');
        if (koning) slot.push({ t: 'p', h: esc(squash(plain(koning))) });
      } else if (c.tag === 'ondertekening' || c.tag === 'uitgifte') {
        if (c.tag === 'uitgifte' && kid(c, 'datum')) slot.push({ t: 'p', h: esc('Uitgegeven ' + squash(plain(kid(c, 'datum')))) });
        const signs = c.tag === 'uitgifte' ? kids(c, 'ondertekening') : [c];
        for (const s of signs) {
          let functie = '';
          for (const x of kids(s)) {
            if (x.tag === 'functie') functie = squash(plain(x));
            else if (x.tag === 'naam') { slot.push({ t: 'p', h: esc(squash((functie ? functie + ' ' : '') + plain(x).replace(/\s+/g, ' '))) }); functie = ''; }
          }
          if (functie) slot.push({ t: 'p', h: esc(functie) });
        }
      }
    }
  }

  const structuur = [];
  for (const c of kids(body)) {
    if (c.tag === 'wettekst' || c.tag === 'regeling-tekst') structuur.push(...structure(c.children));
    else if (STRUCTURE.has(c.tag)) structuur.push(...structure([c]));
  }

  const citeertitel = kid(wetgeving, 'citeertitel');
  const intitule = kid(wetgeving, 'intitule');
  const meta = {
    bwbId: toestand.attrs['bwb-id'] || '',
    versiedatum: toestand.attrs.inwerkingtreding || '',
    soort: wetgeving.attrs.soort || '',
    citeertitel: citeertitel ? squash(plain(citeertitel)) : '',
    opschrift: intitule ? squash(plain(intitule)) : '',
    aanhef,
    slot,
  };
  return { meta, structuur, artikelen, afbeeldingen: [...new Set(images)], warnings };
}

module.exports = { buildModel, esc, escAttr };
