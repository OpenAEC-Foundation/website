'use strict';

// Writes one regulation as an IFCX document (ifcx_alpha envelope: header,
// imports, schemas and a flat `data` array of nodes with `path`, `children`
// and `attributes`). The attribute namespace is `openaec::regulation`; the
// schema is described in docs/superpowers/specs/2026-12-22-regelgeving-ifcx.md.

const { text: plainText, eachArticle } = require('./afleiding');

const S = (dataType, extra) => Object.assign({ dataType }, extra || {});
const opt = schema => Object.assign({}, schema, { optional: true });
const arr = value => ({ dataType: 'Array', arrayRestrictions: { value } });
const obj = values => ({ dataType: 'Object', objectRestrictions: { values } });

const CELL = obj({ text: S('String'), colSpan: opt(S('Integer')), rowSpan: opt(S('Integer')) });
const TABLE = obj({
  title: opt(S('String')),
  columns: S('Integer'),
  steering: opt(S('Boolean')),
  header: arr(arr(CELL)),
  rows: arr(arr(CELL)),
});

const SCHEMAS = {
  'openaec::label': { value: S('String') },
  'openaec::links': { value: arr(obj({ relation: S('String'), target: S('Reference') })) },
  'openaec::regulation::document': {
    value: obj({
      title: S('String'),
      officialTitle: S('String'),
      identifier: S('String'),
      kind: S('String'),
      language: S('String'),
      jurisdiction: S('String'),
      versionDate: S('String'),
      validFrom: S('String'),
      validTo: opt(S('String')),
      status: S('String'),
      replaces: opt(S('String')),
      replacedBy: opt(S('String')),
      sourceUrl: S('String'),
      sourceXml: S('String'),
      notice: S('String'),
    }),
  },
  'openaec::regulation::section': {
    value: obj({ kind: S('String'), label: S('String'), number: S('String'), title: S('String'), status: S('String'), sourceUrl: opt(S('String')) }),
  },
  'openaec::regulation::article': {
    value: obj({ number: S('String'), title: S('String'), status: S('String'), sourceUrl: S('String'), versionDate: S('String'), page: S('String') }),
  },
  'openaec::regulation::paragraph': { value: obj({ number: S('String'), status: opt(S('String')) }) },
  'openaec::regulation::text': {
    value: obj({
      text: S('String'),
      tables: opt(arr(TABLE)),
      images: opt(arr(obj({ file: S('String'), caption: opt(S('String')) }))),
    }),
  },
  'openaec::regulation::appliesTo': {
    value: obj({
      derivation: S('String'),
      source: opt(S('String')),
      gebruiksfuncties: opt(arr(S('String'))),
      partial: opt(arr(obj({ gebruiksfunctie: S('String'), only: arr(S('String')) }))),
      soortBouwen: arr(S('String')),
      themas: arr(S('String')),
      steeringArticle: opt(S('Boolean')),
    }),
  },
  'openaec::regulation::references': {
    value: arr(obj({ label: S('String'), target: opt(S('Reference')), document: opt(S('String')), path: opt(S('String')), url: opt(S('String')) })),
  },
};

/** Plain text and tables of a list of blocks (paragraphs of an article excluded). */
function textOf(blocks, indent) {
  const lines = [];
  const tables = [];
  const images = [];
  const pad = indent || '';
  for (const b of blocks) {
    if (b.t === 'p' || b.t === 'h') lines.push(pad + plainText(b.h));
    else if (b.t === 'ul') {
      for (const item of b.i) {
        const inner = textOf(item.b, pad + '  ');
        const first = inner.lines.shift() || '';
        lines.push(pad + (item.n ? item.n + ' ' : '– ') + first.trim());
        lines.push(...inner.lines);
        tables.push(...inner.tables);
        images.push(...inner.images);
      }
    } else if (b.t === 'tb') {
      const cell = c => {
        if (typeof c === 'string') return { text: plainText(c) };
        const out = { text: plainText(c.h) };
        if (c.cs) out.colSpan = c.cs;
        if (c.rs) out.rowSpan = c.rs;
        return out;
      };
      const table = { columns: b.n, header: b.head.map(r => r.map(cell)), rows: b.body.map(r => r.map(cell)) };
      if (b.titel) table.title = plainText(b.titel);
      if (b.aansturing) table.steering = true;
      tables.push(table);
      lines.push(pad + `[${table.title || 'tabel'}]`);
    } else if (b.t === 'img') {
      const image = { file: b.src };
      if (b.cap) image.caption = plainText(b.cap);
      images.push(image);
      lines.push(pad + `[afbeelding ${b.src}]`);
    }
  }
  return { lines, tables, images };
}

function textAttr(blocks) {
  const t = textOf(blocks);
  if (!t.lines.length && !t.tables.length && !t.images.length) return null;
  const out = { text: t.lines.join('\n') };
  if (t.tables.length) out.tables = t.tables;
  if (t.images.length) out.images = t.images;
  return out;
}

/**
 * ctx: { reg, base, resolve(ref) -> { slug, kind, id, anchor, vd } | null, pageOf(artId), nodeKey(node) }
 */
function buildIfcx(model, ctx) {
  const reg = ctx.reg;
  const root = `/regelgeving/${reg.slug}`;
  const nodes = [];
  const sourceBase = `https://wetten.overheid.nl/${model.meta.bwbId}/${model.meta.versiedatum}`;
  const sourceOf = vd => (vd ? `${sourceBase}#${vd.replace(/^\//, '').replace(/\//g, '_')}` : sourceBase);

  const references = (blocks) => {
    const out = [];
    const seen = new Set();
    const scan = html => {
      const re = /<a (r|x)="([^"]*)">(.*?)<\/a>/g;
      let m;
      while ((m = re.exec(html))) {
        const label = plainText(m[3]);
        const raw = m[2].replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
        const key = m[1] + raw + '|' + label;
        if (seen.has(key)) continue;
        seen.add(key);
        if (m[1] === 'x') { out.push({ label, url: raw }); continue; }
        const hit = ctx.resolve(raw);
        if (!hit) { out.push({ label, url: ctx.external(raw) }); continue; }
        const path = `/regelgeving/${hit.slug}/${hit.key}`;
        if (hit.slug === reg.slug) out.push({ label, target: path });
        else out.push({ label, document: `urn:openaec:regelgeving:${hit.slug}`, path });
      }
    };
    const visit = list => {
      for (const b of list) {
        if (b.t === 'p' || b.t === 'h') scan(b.h);
        else if (b.t === 'ul') b.i.forEach(i => visit(i.b));
        else if (b.t === 'lid') visit(b.b);
        else if (b.t === 'tb') [...b.head, ...b.body].forEach(r => r.forEach(c => scan(typeof c === 'string' ? c : c.h)));
      }
    };
    visit(blocks);
    return out;
  };

  const applies = (art, lidNr) => {
    const t = art.toepassing || { soort: [], thema: [], gf: null };
    const out = { derivation: t.gf ? t.gf.wijze : 'none', soortBouwen: t.soort, themas: t.thema };
    if (t.gf) {
      out.source = t.gf.bron;
      let ids = null;
      if (lidNr !== undefined && t.gf.leden && t.gf.leden[lidNr]) ids = t.gf.leden[lidNr];
      else if (t.gf.artikel) ids = t.gf.artikel;
      else if (lidNr === undefined) {
        const set = new Set();
        Object.values(t.gf.leden || {}).forEach(list => list.forEach(id => set.add(id)));
        ids = ctx.gfOrder.filter(id => set.has(id));
      }
      if (ids) out.gebruiksfuncties = ids;
      else out.derivation = 'none';
      const partial = t.gf.deels && t.gf.deels[lidNr === undefined ? '*' : (t.gf.leden && t.gf.leden[lidNr] ? lidNr : '*')];
      if (partial && ids) {
        const list = Object.entries(partial).filter(([, only]) => only.length).map(([gebruiksfunctie, only]) => ({ gebruiksfunctie, only }));
        if (list.length) out.partial = list;
      }
    }
    if (t.aansturing && lidNr === undefined) out.steeringArticle = true;
    return out;
  };

  const children = {};
  const addNode = (path, attributes, kids) => {
    const node = { path };
    if (kids && Object.keys(kids).length) node.children = kids;
    node.attributes = attributes;
    nodes.push(node);
  };

  const visit = (items, parentKids) => {
    const loose = [];
    for (const item of items) {
      if (item.t === 'a') {
        const art = model.artikelen[item.id];
        const path = `${root}/${art.id}`;
        parentKids[art.id] = path;
        const kids = {};
        const direct = art.inhoud.filter(b => b.t !== 'lid');
        const leden = art.inhoud.filter(b => b.t === 'lid');
        const attrs = {
          'openaec::label': `${art.label} ${art.nr}`.trim() + (art.titel ? ' ' + plainText(art.titel) : ''),
          'openaec::regulation::article': {
            number: art.nr, title: plainText(art.titel || ''), status: art.status,
            sourceUrl: sourceOf(art.vd), versionDate: model.meta.versiedatum, page: ctx.pageOf(art.id),
          },
          'openaec::regulation::appliesTo': applies(art),
        };
        const t = textAttr(direct);
        if (t) attrs['openaec::regulation::text'] = t;
        const refs = references(art.inhoud);
        if (refs.length) {
          attrs['openaec::regulation::references'] = refs;
          const links = [...new Set(refs.filter(r => r.target).map(r => r.target))].map(target => ({ relation: 'references', target }));
          if (links.length) attrs['openaec::links'] = links;
        }
        const used = new Set();
        leden.forEach((lid, i) => {
          let key = 'lid-' + (lid.n || String(i + 1)).replace(/[^0-9A-Za-z]+/g, '-');
          while (used.has(key)) key += 'x';
          used.add(key);
          kids[key] = `${path}/${key}`;
        });
        addNode(path, attrs, kids);
        leden.forEach((lid, i) => {
          const key = Object.keys(kids)[i];
          const lidAttrs = {
            'openaec::label': `${art.label} ${art.nr} lid ${lid.n}`.trim(),
            'openaec::regulation::paragraph': Object.assign({ number: lid.n }, lid.status ? { status: lid.status } : {}),
            'openaec::regulation::appliesTo': applies(art, lid.n),
          };
          const lt = textAttr(lid.b);
          if (lt) lidAttrs['openaec::regulation::text'] = lt;
          addNode(kids[key], lidAttrs);
        });
      } else if (item.t === 's') {
        const key = ctx.nodeKey(item);
        const path = `${root}/${key}`;
        parentKids[key] = path;
        const kids = {};
        const index = nodes.length;
        nodes.push(null);
        const own = visit(item.inhoud, kids);
        const attrs = {
          'openaec::label': [item.label, item.nr, plainText(item.titel || '')].filter(Boolean).join(' '),
          'openaec::regulation::section': {
            kind: item.soort, label: item.label, number: item.nr, title: plainText(item.titel || ''), status: item.status,
            sourceUrl: sourceOf(item.vd),
          },
        };
        const t = textAttr(own);
        if (t) attrs['openaec::regulation::text'] = t;
        const refs = references(own);
        if (refs.length) attrs['openaec::regulation::references'] = refs;
        const node = { path };
        if (Object.keys(kids).length) node.children = kids;
        node.attributes = attrs;
        nodes[index] = node;
      } else loose.push(item);
    }
    return loose;
  };

  nodes.push(null);
  visit(model.structuur, children);
  const doc = {
    title: reg.titel, officialTitle: model.meta.opschrift, identifier: model.meta.bwbId, kind: model.meta.soort || 'AMvB',
    language: 'nl', jurisdiction: 'NL', versionDate: model.meta.versiedatum, validFrom: reg.van,
    status: reg.tot ? 'vervallen' : 'geldend',
    sourceUrl: sourceBase,
    sourceXml: ctx.xmlUrl,
    notice: 'Kopie van de officiële tekst uit het Basiswettenbestand. De officiële publicatie op wetten.overheid.nl en officielebekendmakingen.nl is de gezaghebbende tekst.',
  };
  if (reg.tot) doc.validTo = reg.tot;
  if (reg.vervangt) doc.replaces = `urn:openaec:regelgeving:${reg.vervangt}`;
  if (reg.vervangenDoor) doc.replacedBy = `urn:openaec:regelgeving:${reg.vervangenDoor}`;
  const rootAttrs = { 'openaec::label': reg.titel, 'openaec::regulation::document': doc };
  const preamble = textAttr([...model.meta.aanhef, ...model.meta.slot]);
  if (preamble) rootAttrs['openaec::regulation::text'] = preamble;
  nodes[0] = { path: root, children, attributes: rootAttrs };

  const header = {
    id: `urn:openaec:regelgeving:${reg.slug}`,
    ifcxVersion: 'ifcx_alpha',
    dataVersion: model.meta.versiedatum,
    author: 'OpenAEC Foundation',
    timestamp: `${model.meta.versiedatum}T00:00:00Z`,
    openaecProfile: 'openaec-regulation:0.1',
  };
  // One node per line: valid JSON that still gives readable diffs.
  const out = '{"header":' + JSON.stringify(header) + ',\n"imports":[],\n"schemas":' + JSON.stringify(SCHEMAS) + ',\n"data":[\n'
    + nodes.map(n => JSON.stringify(n)).join(',\n') + '\n]}\n';
  return { json: out, nodes: nodes.length, id: header.id };
}

module.exports = { buildIfcx, SCHEMAS, textOf };
