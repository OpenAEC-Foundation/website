'use strict';

// A small, dependency-free XML reader for the Basiswettenbestand (BWB)
// "toestand" files. It only supports what those files use: elements,
// attributes, text, comments, processing instructions and the five
// predefined entities plus numeric character references.

const ENTITIES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };

function decode(s) {
  return s.replace(/&(#x?[0-9a-fA-F]+|\w+);/g, (m, e) => {
    if (e[0] !== '#') return ENTITIES[e] === undefined ? m : ENTITIES[e];
    const code = e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
    return Number.isFinite(code) ? String.fromCodePoint(code) : m;
  });
}

/** Parse an XML string into { tag, attrs, children } nodes; text is a string child. */
function parse(src) {
  const root = { tag: '#root', attrs: {}, children: [] };
  const stack = [root];
  const token = /<!--[\s\S]*?-->|<\?[\s\S]*?\?>|<!\[CDATA\[([\s\S]*?)\]\]>|<\/([^\s>]+)\s*>|<([^\s>\/!?]+)((?:\s+[^\s=>\/]+\s*=\s*(?:"[^"]*"|'[^']*'))*)\s*(\/?)>|([^<]+)/g;
  let m;
  while ((m = token.exec(src))) {
    const top = stack[stack.length - 1];
    if (m[1] !== undefined) top.children.push(m[1]);
    else if (m[2]) { if (stack.length > 1) stack.pop(); }
    else if (m[3]) {
      const el = { tag: m[3], attrs: {}, children: [] };
      if (m[4]) {
        m[4].replace(/([^\s=]+)\s*=\s*(?:"([^"]*)"|'([^']*)')/g, (x, k, a, b) => {
          el.attrs[k] = decode(a === undefined ? b : a);
          return x;
        });
      }
      top.children.push(el);
      if (!m[5]) stack.push(el);
    } else if (m[6] !== undefined) top.children.push(decode(m[6]));
  }
  return root;
}

const kids = (el, tag) => el.children.filter(c => typeof c !== 'string' && (!tag || c.tag === tag));
const kid = (el, tag) => kids(el, tag)[0];

function walk(el, fn) {
  if (typeof el === 'string') return;
  fn(el);
  for (const c of el.children) walk(c, fn);
}

module.exports = { parse, kids, kid, walk };
