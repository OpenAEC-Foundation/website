// The sheet of a detail, after the drawing standard: break lines where it is cut
// off, dimensions and level marks in columns at the side, one list per build-up,
// notes beside the component they name, and the drawing frame with its title
// block. All of it follows from the detail and its components; nothing is placed
// by hand. Positions are in drawing units (mm, y up); sizes on paper are times
// the scale.
import { flatten } from './geometry.js';
import { inside } from './heat.js';
import { jointsOf, layersAlong, noteText } from './detail.js';

/** Sheet sizes the drawing standard names for details, smallest first; 20 mm at the binding edge and 10 mm elsewhere. */
const PAPERS = [['A4', 297, 210], ['A4', 210, 297], ['A3', 420, 297], ['A3', 297, 420], ['A2', 594, 420], ['A2', 420, 594], ['A1', 841, 594]].map(([name, width, height]) => ({ name, width, height }));
const MARGINS = [20, 10, 10, 10];
/** Heights of capitals on paper, from the text styles of the drawing standard. */
export const TEXT = { note: 2.5, small: 1.8, field: 2.5, title: 5 };
const LINE = 4.2;
/** The title block on paper: the name of the office on the left, the sheet number in the upper right corner. */
const BLOCK = { width: 180, name: 48, number: 33, rows: [17, 9, 9, 9] };
const BLOCK_HEIGHT = BLOCK.rows.reduce((a, b) => a + b);
/** Break lines: a thin freehand line just inside the cut edge, running on past the detail. `wave` is how far it swings. */
const BREAK = { inset: 2, over: 4, wave: 0.55, step: 1.2 };
const JOIN = 80;
const COURSES = { nl: 'lagenmaat', en: 'courses' };
/** Dimension chains: distance of the layers and of the total from the detail. */
const CHAIN = { side: [7, 14], across: [8, 15], tick: 1.3, room: 17 };
/** Level marks: distance from the detail or its dimensions, and room beside the text. */
const LEVEL = { gap: 5, room: 7 };
/** Free space for texts is kept on a grid of cells of this size on paper. */
const CELL = 1;
const COLUMN = 60;

const EDGES = { left: { k: 0, side: 0, sign: 1 }, right: { k: 0, side: 2, sign: -1 }, bottom: { k: 1, side: 1, sign: 1 }, top: { k: 1, side: 3, sign: -1 } };
export const isEdge = (edge) => edge in EDGES;

/** Room a text takes: capitals of `height`, in the width of an average letter. */
export const textWidth = (text, height) => text.length * height * 0.76;

const outlines = (parts) => parts.flatMap((part) => part.profiles.map((p) => {
  const loops = p.loops.map((l) => flatten(l, 12));
  const all = loops.flat();
  return { part, open: p.open, loops, box: [Math.min(...all.map((q) => q[0])), Math.min(...all.map((q) => q[1])), Math.max(...all.map((q) => q[0])), Math.max(...all.map((q) => q[1]))] };
}));

/** The stretches of a cut edge where the detail is cut through. */
function cutSpans(edge, detail, shapes) {
  const { k, side, sign } = EDGES[edge];
  const along = 1 - k;
  const at = detail.frame[side] + sign * 0.5;
  const [low, high] = [detail.frame[along], detail.frame[along + 2]];
  const spans = [];
  for (const { open, loops } of shapes) {
    if (open) continue;
    const hits = [];
    for (const loop of loops) loop.forEach((p, i) => {
      const q = loop[(i + 1) % loop.length];
      if ((p[k] > at) !== (q[k] > at)) hits.push(p[along] + ((q[along] - p[along]) * (at - p[k])) / (q[k] - p[k]));
    });
    hits.sort((a, b) => a - b);
    for (let i = 0; i + 1 < hits.length; i += 2) { const [a, b] = [Math.max(low, hits[i]), Math.min(high, hits[i + 1])]; if (b - a > 0.5) spans.push([a, b]); }
  }
  spans.sort((a, b) => a[0] - b[0]);
  const joined = [];
  for (const [a, b] of spans) { const last = joined.at(-1); if (last && a - last[1] <= JOIN) last[1] = Math.max(last[1], b); else joined.push([a, b]); }
  return joined;
}

/** How far the break line swings at a place along it; the same everywhere, so that lines and outlines meet. */
const swing = (u, s) => BREAK.wave * s * (Math.sin(u / (4.2 * s)) + 0.6 * Math.sin(u / (1.86 * s) + 1));
const waved = (a, b, s) => { const n = Math.max(2, Math.ceil(Math.abs(b - a) / (BREAK.step * s))); return Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n); };

/**
 * A pile in elevation is drawn as the pile symbol of Open PDF Studio: an outline without hatch, a
 * dashed head in the beam, and a round end with an open arc on the left and a filled lens on the right.
 * A square pile has the same end in straight lines, as in the Academy lesson on structural drawings.
 */
const PILE = { bulge: 21.5 / 250, slant: 0.24, head: 30 / 250 };
const isPile = (part) => part.component.type.includes('/heipaal/');
const bow = (from, to, y, depth) => Array.from({ length: 13 }, (_, i) => { const t = i / 12; return [from + (to - from) * t, y - depth * 4 * t * (1 - t)]; });
function pileEnds(detail, parts) {
  if (!(detail.breaks ?? []).includes('bottom')) return [];
  const s = detail.scale;
  const base = detail.frame[1] + BREAK.inset * s;
  const out = detail.frame[1] - 2 * s;
  return outlines(parts.filter(isPile)).map(({ part, box: [a, , b, top] }) => {
    const [middle, depth, head] = [(a + b) / 2, PILE.bulge * (b - a), PILE.head * (b - a)];
    if (!part.component.type.includes('/types/rond-')) {
      const [high, low] = [base + PILE.slant * (b - a), base];
      const points = [[a, low], [middle, (low + high) / 2], [b, low]];
      return { edge: 'bottom', pile: part, base, scale: s, span: [a, b], top, points, lens: [[middle, (low + high) / 2], [b, high], [b, low]], open: true, head: [[a, top], [a, top + head], [b, top + head], [b, top]], beyond: [[a, out], ...points, [b, out]] };
    }
    const [left, right] = [bow(a, middle, base + depth, depth), bow(middle, b, base + depth, depth)];
    const points = [...left, ...right.slice(1)];
    return { edge: 'bottom', pile: part, base, scale: s, span: [a, b], top, points, lens: [...right, ...bow(b, middle, base + depth, -depth).slice(1, -1)], head: [[a, top], [a, top + head], [b, top + head], [b, top]], beyond: [[a, out], ...points, [b, out]] };
  });
}

/** The break lines: one along every stretch of a cut edge where the detail runs on. */
export function breakLines(detail, parts, behind = []) {
  const s = detail.scale;
  const piles = pileEnds(detail, parts);
  // An empty crawl space has nothing to break off.
  const cut = parts.filter((p) => !p.component.type.includes('/kruipruimte/') && !(piles.length && isPile(p)));
  const shapes = [...outlines(cut), ...behind.map((b) => ({ open: false, loops: [b.loop] }))];
  return (detail.breaks ?? []).flatMap((edge) => {
    const { k, side, sign } = EDGES[edge];
    const base = detail.frame[side] + sign * BREAK.inset * s;
    // What lies beyond the line is left out of the drawing.
    const out = detail.frame[side] - sign * 2 * s;
    const place = (u, v) => (k === 0 ? [v, u] : [u, v]);
    // Beside a pile the line stops against its side.
    const sides = edge === 'bottom' ? piles.map((p) => p.span) : [];
    const spans = sides.reduce((all, [c, d]) => all.flatMap(([a, b]) => (d <= a || c >= b ? [[a, b]] : [[a, c], [d, b]].filter(([m, n]) => n - m > 0.5))), cutSpans(edge, detail, shapes));
    const reach = (u, sign) => (sides.some((p) => p.includes(u)) ? u : u + sign * BREAK.over * s);
    return spans.map(([a, b]) => {
      const points = waved(reach(a, -1), reach(b, 1), s).map((u) => place(u, base + swing(u, s)));
      return { edge, base, scale: s, span: [a, b], points, beyond: [place(reach(a, -1), out), ...points, place(reach(b, 1), out)] };
    });
  }).concat(piles);
}

/** A closed outline cut off along the break lines, so that it ends in their wave. */
export function cutOff(loop, all, part = null) {
  const own = all.find((l) => l.pile && l.pile === part);
  if (own) return [...own.points, [own.span[1], own.top], [own.span[0], own.top]];
  const lines = all.filter((l) => !l.pile);
  let points = flatten(loop, 12).map(([x, y]) => [x, y]);
  for (const edge of new Set(lines.map((l) => l.edge))) {
    const { k, sign } = EDGES[edge];
    const { base, scale } = lines.find((l) => l.edge === edge);
    const depth = (p) => sign * (p[k] - base);
    points = points.flatMap((p, i) => {
      const q = points[(i + 1) % points.length];
      const kept = depth(p) >= 0 ? [p] : [];
      if (depth(p) >= 0 === depth(q) >= 0) return kept;
      const t = depth(p) / (depth(p) - depth(q));
      const r = [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
      r[k] = base;
      return [...kept, r];
    });
    points = points.flatMap((p, i) => {
      const q = points[(i + 1) % points.length];
      if (p[k] !== base) return [p];
      const at = (u) => { const r = [0, 0]; r[1 - k] = u; r[k] = base + swing(u, scale); return r; };
      return q[k] === base ? waved(p[1 - k], q[1 - k], scale).slice(0, -1).map(at) : [at(p[1 - k])];
    });
  }
  return points;
}

/** Soil runs up to a pile: a rectangle that lies across it is left out behind it. */
export function besidePiles(loop, lines) {
  const [xs, ys] = [0, 1].map((k) => loop.map((p) => p[k]));
  const [x0, y0, x1, y1] = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
  const at = lines.filter((l) => l.pile && l.span[0] > x0 && l.span[1] < x1 && y1 <= l.top + 0.5).map((l) => l.span).sort((a, b) => a[0] - b[0]);
  const edges = [x0, ...at.flat(), x1];
  return at.length ? Array.from({ length: at.length + 1 }, (_, i) => [[edges[2 * i], y0], [edges[2 * i + 1], y0], [edges[2 * i + 1], y1], [edges[2 * i], y1]]) : [loop];
}

/** A line cut off at the break lines; null when nothing is left. */
export function cutLine([a, b], detail) {
  const s = detail.scale;
  let ends = [[...a], [...b]];
  for (const edge of detail.breaks ?? []) {
    const { k, side, sign } = EDGES[edge];
    const base = detail.frame[side] + sign * BREAK.inset * s;
    const limit = (p) => base + swing(p[1 - k], s);
    if (ends.every((p) => sign * (p[k] - limit(p)) < 0)) return null;
    ends = ends.map((p) => { const q = [...p]; if (sign * (p[k] - limit(p)) < 0) q[k] = limit(p); return q; });
  }
  return ends;
}

/** Points where a component shows: inside it, not under another one and clear of the cut edges. */
function visiblePoints(detail, shapes) {
  const s = detail.scale;
  const step = 3 * s;
  const clear = (edge) => ((detail.breaks ?? []).includes(edge) ? (BREAK.inset + 4) * s : 0);
  const [x0, y0, x1, y1] = [detail.frame[0] + clear('left'), detail.frame[1] + clear('bottom'), detail.frame[2] - clear('right'), detail.frame[3] - clear('top')];
  const found = new Map();
  const spread = (a, b) => { const n = Math.max(1, Math.ceil((b - a) / step)); return Array.from({ length: n }, (_, i) => a + ((i + 0.5) * (b - a)) / n); };
  shapes.forEach(({ part, open, loops, box }, index) => {
    // A line beside a cut section, such as the roll of a roof tile, has no spot: the note points at the cut.
    if (open && shapes.some((o) => o.part === part && !o.open)) return;
    const points = [];
    if (open) for (const l of loops) l.slice(1).forEach((q, i) => points.push([(q[0] + l[i][0]) / 2, (q[1] + l[i][1]) / 2]));
    else {
      // Lines across in both directions: the middle of a thin part is always hit.
      for (const k of [0, 1]) {
        const along = 1 - k;
        for (const v of spread(Math.max(box[along], along ? y0 : x0), Math.min(box[along + 2], along ? y1 : x1))) {
          const hits = [];
          for (const loop of loops) loop.forEach((p, i) => {
            const q = loop[(i + 1) % loop.length];
            if ((p[along] > v) !== (q[along] > v)) hits.push(p[k] + ((q[k] - p[k]) * (v - p[along])) / (q[along] - p[along]));
          });
          hits.sort((a, b) => a - b);
          for (let i = 0; i + 1 < hits.length; i += 2) {
            const [a, b] = [Math.max(hits[i], k ? y0 : x0), Math.min(hits[i + 1], k ? y1 : x1)];
            if (b > a) for (const u of b - a < 2 * step ? [(a + b) / 2] : spread(a, b)) points.push(k ? [v, u] : [u, v]);
          }
        }
      }
    }
    const above = shapes.slice(index + 1).filter((o) => !o.open && o.box[0] < box[2] && o.box[2] > box[0] && o.box[1] < box[3] && o.box[3] > box[1]);
    const kept = points.filter(([x, y]) => x >= x0 && x <= x1 && y >= y0 && y <= y1
      && !above.some((o) => x > o.box[0] && x < o.box[2] && y > o.box[1] && y < o.box[3] && inside(o.loops, x, y)));
    found.set(part, [...(found.get(part) ?? []), ...kept]);
  });
  return found;
}

const boxOf = (part) => { const all = part.profiles.flatMap((p) => p.loops.flat()); return [Math.min(...all.map((q) => q[0])), Math.min(...all.map((q) => q[1])), Math.max(...all.map((q) => q[0])), Math.max(...all.map((q) => q[1]))]; };
/** Whether two equal sheets lie face to face, as two layers of plasterboard do. */
function stacked(a, b) {
  if (a.component.group === 'ground' || a.component.type.includes('/wandvlak/')) return false;
  const [p, q] = [boxOf(a), boxOf(b)];
  const overlap = [0, 1].map((k) => Math.min(p[k + 2], q[k + 2]) - Math.max(p[k], q[k]));
  return Math.min(...overlap) > -2 && Math.min(...overlap) < 2 && Math.max(...overlap) > 100;
}

/** Break a text over lines of at most `width` on paper. */
export function wrap(text, height, width) {
  const lines = [''];
  // A number stays with its unit.
  for (const word of text.replace(/(\d) (mm|W)/g, '$1\u00a0$2').split(' ')) {
    const next = lines.at(-1) ? `${lines.at(-1)} ${word}` : word;
    if (lines.at(-1) && textWidth(next, height) > width) lines.push(word); else lines[lines.length - 1] = next;
  }
  return lines.map((l) => l.replaceAll('\u00a0', ' '));
}

const turnOf = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
const crossing = (l, m) => {
  const [a, b, c, d] = [l[0], l[1], m[0], m[1]];
  // Lines that lie apart are the most common, and the quickest to tell.
  for (let k = 0; k < 2; k += 1) if ((a[k] < c[k] && a[k] < d[k] && b[k] < c[k] && b[k] < d[k]) || (a[k] > c[k] && a[k] > d[k] && b[k] > c[k] && b[k] > d[k])) return false;
  return turnOf(a, b, c) * turnOf(a, b, d) < 0 && turnOf(c, d, a) * turnOf(c, d, b) < 0;
};

const DECIMAL = { nl: ',', en: '.' };

/** The chains of dimensions: the layers of every build-up that runs to a cut edge, at that edge. */
function chainsOf(detail, parts) {
  const s = detail.scale;
  const cut = new Set(detail.breaks ?? []);
  const chains = [];
  for (const { id, from, to } of detail.buildUps ?? []) {
    const k = Math.abs(to[0] - from[0]) > Math.abs(to[1] - from[1]) ? 0 : 1;
    const along = 1 - k;
    const layers = layersAlong(parts, from, to);
    if (!layers.some((l) => l.part)) continue;
    const ends = (list) => [list[0]?.at, list.at(-1) && list.at(-1).at + list.at(-1).thickness].map((v) => Math.round(v * 10)).join();
    // The build-up has to reach the edge unchanged: there its dimensions stand.
    const edge = Object.keys(EDGES).filter((e) => cut.has(e) && EDGES[e].k === along && !chains.some((c) => c.edge === e)).filter((e) => {
      const move = (p) => { const q = [...p]; q[along] = detail.frame[EDGES[e].side] + EDGES[e].sign * 1.3; return q; };
      return ends(layersAlong(parts, move(from), move(to))) === ends(layers);
    }).sort((a, b) => Math.abs(detail.frame[EDGES[a].side] - from[along]) - Math.abs(detail.frame[EDGES[b].side] - from[along]))[0];
    if (!edge) continue;
    // Layers too thin for their own number are measured together.
    const room = (thickness) => thickness / s >= textWidth(String(Math.round(thickness)), TEXT.note) + 1.2;
    const spans = [];
    // A skin of less than a millimetre is measured with the panel it belongs to.
    const measured = [];
    for (const l of layers) {
      const last = measured.at(-1);
      if (last && l.part && last.part === l.part && Math.min(last.thickness, l.thickness) < 1) last.thickness += l.thickness; else measured.push({ ...l });
    }
    for (const { at, thickness } of measured) {
      const last = spans.at(-1);
      if (last && last.thin && !room(thickness)) last.thickness += thickness; else spans.push({ at, thickness, thin: !room(thickness) });
    }
    // Inside the chain a number may stand over its thin layer, unless it would touch the one beside it.
    const wide = ({ thickness }) => textWidth(String(Math.round(thickness * 10) / 10), TEXT.note);
    for (let i = 1; i < spans.length - 1; i += 1) {
      const [last, own, next] = spans.slice(i - 1, i + 2);
      const touches = (o) => (wide(own) + wide(o)) / 2 + 0.4 > (own.thickness + o.thickness) / 2 / s;
      if (!own.thin || !(touches(last) || touches(next))) continue;
      last.thickness += own.thickness;
      spans.splice(i, 1);
      i -= 1;
    }
    const sign = Math.sign(to[k] - from[k]);
    const stops = [spans[0].at, ...spans.map((l) => l.at + l.thickness)].map((v) => from[k] + sign * v).sort((a, b) => a - b);
    chains.push({ buildUp: id, edge, k, stops });
  }
  return chains;
}

/** The heights of a detail against its datum, each the top or underside of a component. */
export function levelsOf(detail, parts, language = 'nl') {
  const boxes = (detail.levels ?? []).map((level) => {
    const part = parts.find((p) => p.component.id === level.component);
    if (!part) throw new Error(`${detail.path}: no component ${level.component} for a level`);
    return { level, box: boxOf(part) };
  });
  const height = ({ level, box }) => box[level.edge === 'top' ? 3 : 1];
  const datum = boxes.find((b) => b.level.datum);
  const zero = detail.datumY ?? (datum ? height(datum) : 0);
  return boxes.map((b) => {
    // `datumAt` is the height of the datum itself, for a floor that is not at zero.
    const value = Math.round(height(b) - zero + (detail.datumAt ?? 0)) / 1000;
    const name = say(b.level.names, language);
    const text = b === datum && !detail.datumAt ? `${name} = 0` : `${value ? (value < 0 ? '\u2212' : '+') : '\u00b1'}${Math.abs(value).toFixed(3).replace('.', DECIMAL[language])}  ${name}`;
    const { box } = b;
    // A structural drawing gives its levels in millimetres against peil.
    const mm = Math.round(value * 1000);
    return { component: b.level.component, datum: b === datum, y: height(b), value, text: detail.style === 'structural' ? `${mm ? (mm < 0 ? '\u2212' : '+') : ''}${Math.abs(mm)} P` : text, side: detail.style === 'structural' ? 'left' : b.level.side ?? (box[0] - detail.frame[0] > detail.frame[2] - box[2] ? 'right' : 'left') };
  });
}

/** The heights a structural drawing measures between, without those that coincide. */
const heightsOf = (detail, parts) => {
  const ys = (detail.levels ?? []).length ? levelsOf(detail, parts).map((l) => l.y).sort((a, b) => a - b) : [];
  return ys.filter((y, i) => !i || y - ys[i - 1] > 1);
};

const BEARING = /\/(steenlaag\/types\/(kalkzandsteen|poriso|baksteen|waalformaat)|betonlaag\/types\/wand|clt-paneel\/|wandvlak\/types\/(?!metselwerk))/;
/**
 * The axis of a structural drawing: through the pile, else the steel section, else the bearing
 * walls. Null for a section seen from above or one without any of them.
 */
export function axisOf(detail, parts) {
  if (detail.style !== 'structural' || detail.plane === 'horizontal') return null;
  const boxes = (test) => parts.filter((p) => test(p.component.type, p)).map(boxOf);
  const tall = ([x0, y0, x1, y1]) => y1 - y0 > x1 - x0;
  const own = [boxes((t) => t.includes('/heipaal/')), boxes((t) => (t.includes('/staalprofiel/') && !t.includes('/koker-')) || t.endsWith('/koker-100')), boxes((t) => /\/funderings(balk|rib)\//.test(t)), boxes((t, p) => BEARING.test(t) && p.component.bearing !== false && p.component.group === 'structure' && !(p.component.rotation % 90)).filter(tall)].find((list) => list.length);
  if (!own) return null;
  // Walls above and below each other share one axis; two leaves have it between them.
  const x = Math.round((Math.min(...own.map((b) => b[0])) + Math.max(...own.map((b) => b[2]))) * 5) / 10;
  return x > detail.frame[0] + 20 && x < detail.frame[2] - 20 ? { x, name: 'A' } : null;
}
/** The axis on paper: its line runs from below the detail up to a bubble with its letter. */
const AXIS = { over: 5, bubble: 3.5 };

const layouts = new WeakMap();
/** Room for the level marks on each side, in the longest language. */
function levelRoom(detail, parts) {
  const room = { left: 0, right: 0 };
  for (const language of Object.keys(DECIMAL)) for (const l of levelsOf(detail, parts, language)) room[l.side] = Math.max(room[l.side], textWidth(l.text, TEXT.note) + LEVEL.room);
  return room;
}

/** The place of the detail on a sheet, or null when it does not fit. */
function placeOn(paper, detail, chains, levels, axis) {
  const s = detail.scale;
  const [x0, y0, x1, y1] = detail.frame;
  const [w, h] = [(x1 - x0) / s, (y1 - y0) / s];
  const has = (edge) => chains.some((c) => c.edge === edge);
  const need = Object.fromEntries(['left', 'right'].map((e) => [e, 3 + (has(e) ? CHAIN.room : 0) + (levels[e] ? LEVEL.gap + levels[e] : 0)]));
  need.top = (has('top') ? 21 : 6) + (axis ? 2 * AXIS.bubble + 2 : 0);
  need.bottom = (has('bottom') ? 21 : 6) + (axis ? AXIS.over : 0);
  const [left, top, right, bottom] = MARGINS;
  const [W, H] = [paper.width - left - right, paper.height - top - bottom];
  let place = null;
  if (need.left + w + need.right <= W && need.top + h + need.bottom + BLOCK_HEIGHT <= H) {
    place = [need.left + (W - need.left - w - need.right) / 2, BLOCK_HEIGHT + need.bottom + (H - BLOCK_HEIGHT - need.bottom - h - need.top) / 2];
  } else if (need.left + w + need.right <= W - BLOCK.width && need.top + h + need.bottom <= H) {
    // A tall detail stands beside the title block.
    place = [need.left + (W - BLOCK.width - need.left - w - need.right) / 2, need.bottom + (H - need.bottom - h - need.top) / 2];
  }
  if (!place) return null;
  const frame = [x0 - place[0] * s, y0 - place[1] * s, x0 + (W - place[0]) * s, y0 + (H - place[1]) * s];
  return {
    name: paper.name, width: paper.width, height: paper.height, chains, levels, axis,
    paper: [frame[0] - left * s, frame[1] - bottom * s, frame[2] + right * s, frame[3] + top * s],
    frame, block: [frame[2] - BLOCK.width * s, frame[1], frame[2], frame[1] + BLOCK_HEIGHT * s],
  };
}

/** Where the paper lies around the detail: the smallest sheet that holds it with its texts and dimensions. */
export function paperOf(detail, parts) {
  const known = layouts.get(parts);
  if (known?.detail === detail) return known.sheet;
  let chains = chainsOf(detail, parts);
  const levels = levelRoom(detail, parts);
  const axis = axisOf(detail, parts);
  if (detail.style === 'structural') {
    // The heights stand in one chain with the level marks; the layers of a floor need no chain of their own then.
    const stops = heightsOf(detail, parts);
    if (stops.length > 1) chains = [...chains.filter((c) => c.k === 0), { buildUp: 'peilen', edge: 'left', k: 1, stops, marks: true }];
  }
  for (const paper of PAPERS) {
    // A detail at 1:5 needs the room of an A3 for its texts.
    if (paper.name === 'A4' && detail.scale < 10) continue;
    // Beside the title block a structural sheet explains its codes, so it lies.
    if (detail.style === 'structural' && paper.height > paper.width) continue;
    const sheet = placeOn(paper, detail, chains, levels, axis);
    if (!sheet) continue;
    layouts.set(parts, { detail, sheet });
    return sheet;
  }
  throw new Error(`${detail.path}: does not fit a sheet at 1:${detail.scale}`);
}

/**
 * The courses of the facade brickwork, as a repeating size beside the wall: the longest stretch with
 * free room beside it, of ten courses at most. Null for a section that is not upright.
 */
export function coursesOf(detail, parts) {
  if (detail.plane === 'horizontal' || detail.style === 'structural') return null;
  const s = detail.scale;
  const brick = parts.filter((p) => p.component.group === 'cladding' && jointsOf(p, detail).length);
  const rest = outlines(parts.filter((p) => p.component.group !== 'connector'));
  const [x0, y0, x1, y1] = detail.frame;
  let best = null;
  for (const part of brick) {
    const joints = jointsOf(part, detail).map(([a, b, c, d]) => [(b + d) / 2, a, c]).sort((p, q) => p[0] - q[0]);
    const [, left, right] = joints[0];
    for (const [side, face] of [[1, right], [-1, left]]) {
      const [near, far] = [face + side * 1.5 * s, face + side * 13 * s].sort((a, b) => a - b);
      if (near < x0 || far > x1) continue;
      const free = (a, b) => !rest.some(({ box }) => box[0] < far && box[2] > near && box[1] < b && box[3] > a);
      let run = [];
      for (const [y] of joints) {
        if (y < y0 + 5 * s || y > y1 - 5 * s) continue;
        const last = run.at(-1);
        run = last === undefined || (free(last, y) && y - last < 70) ? [...run, y] : [y];
        if (run.length > (best?.stops.length ?? 2) && run.length <= 11) best = { at: face + side * 11 * s, stops: [...run] };
      }
    }
  }
  return best;
}

/** Dimension chains and level marks, as lines and texts. `shown` leaves out levels of parts that do not show, `sized` the sizes of parts that are only drawn lightly. */
export function measuresOf(detail, parts, shown = () => true, language = 'nl', sized = shown) {
  const s = detail.scale;
  const { chains, levels, axis } = paperOf(detail, parts);
  const structural = detail.style === 'structural';
  /** The mark at the end of a dimension: a stroke, or a small ring on a structural drawing. */
  const ends = (x, y, t) => (structural
    ? { kind: 'dimension', ring: true, closed: true, points: Array.from({ length: 12 }, (_, i) => [x + 0.55 * s * Math.cos((i * Math.PI) / 6), y + 0.55 * s * Math.sin((i * Math.PI) / 6)]) }
    : { kind: 'dimension', heavy: true, points: [[x - 0.8 * t, y - 0.8 * t], [x + 0.8 * t, y + 0.8 * t]] });
  const lines = [];
  const texts = [];
  const height = TEXT.note * s;
  for (const { edge, k, stops, buildUp, marks: levelled } of chains) {
    const { side } = EDGES[edge];
    const sign = -EDGES[edge].sign;
    const upright = k === 1;
    const place = (u, v) => (upright ? [v, u] : [u, v]);
    const total = stops.length > 2;
    [stops, ...(total ? [[stops[0], stops.at(-1)]] : [])].forEach((row, i) => {
      const at = detail.frame[side] + sign * ((upright ? CHAIN.side : CHAIN.across)[i] + (levelled ? LEVEL.gap + levels[edge] - CHAIN.side[0] : 0)) * s;
      const t = CHAIN.tick * s;
      lines.push({ kind: 'dimension', buildUp, points: [place(row[0] - t, at), place(row.at(-1) + t, at)] });
      for (const u of row) lines.push({ kind: 'dimension', points: [place(u, at - t), place(u, at + t)] }, ends(...place(u, at), t));
      row.slice(1).forEach((b, j) => {
        const a = row[j];
        const text = String(Math.round((b - a) * 10) / 10).replace('.', DECIMAL[language]);
        const fits = textWidth(text, TEXT.note) + 1.2 <= (b - a) / s;
        // Upright text reads from the right. A number too wide for its stretch stands just outside the end of the chain.
        const wide = (textWidth(text, TEXT.note) / 2 + CHAIN.tick + 0.8) * s;
        const middle = fits ? (a + b) / 2 : j === 0 ? a - wide : j === row.length - 2 ? b + wide : (a + b) / 2;
        const off = fits || j === 0 || j === row.length - 2 ? 1.1 * s : (CHAIN.tick + 0.6) * s;
        texts.push({ kind: 'dimension', text, at: upright ? [at - off, middle] : [middle, at + off], height, align: 'middle', ...(upright ? { turned: true } : {}), buildUp });
      });
    });
  }
  // Sizes of the structure stand in the drawing itself, and only with the parts they belong to.
  for (const { along, at, stops: outer, group, parameter } of detail.sizes ?? []) {
    if (!parts.some((p) => p.component.group === group && sized(p))) continue;
    // Sizes that place a part, such as a lintel above its frame, are too small for the scale of a structural drawing.
    if (structural && parameter) continue;
    const upright = along === 'y';
    const place = (u, v) => (upright ? [v, u] : [u, v]);
    // The chain with the levels has the height already.
    if (structural && upright && chains.some((c) => c.marks)) continue;
    // Across, a width is measured from the axis as well.
    const stops = structural && !upright && axis && outer.every((x) => Math.abs(x - axis.x) > 20) && axis.x > outer[0] && axis.x < outer.at(-1) ? [...outer, axis.x].sort((a, b) => a - b) : outer;
    const t = CHAIN.tick * s;
    lines.push({ kind: 'dimension', points: [place(stops[0] - t, at), place(stops.at(-1) + t, at)] });
    for (const u of stops) lines.push({ kind: 'dimension', points: [place(u, at - t), place(u, at + t)] }, ends(...place(u, at), t));
    stops.slice(1).forEach((b, j) => {
      const text = String(Math.round((b - stops[j]) * 10) / 10).replace('.', DECIMAL[language]);
      // One size too small for its number: the number stands past its end, or higher above it.
      const tight = stops.length === 2 && textWidth(text, TEXT.note) + 1.2 > (b - stops[0]) / s;
      const at2 = upright ? [at - 1.1 * s, tight ? b + (textWidth(text, TEXT.note) / 2 + CHAIN.tick + 0.8) * s : (stops[j] + b) / 2] : [(stops[j] + b) / 2, at + (tight ? CHAIN.tick + 0.6 : 1.1) * s];
      texts.push({ kind: 'dimension', text, at: at2, height, align: 'middle', ...(upright ? { turned: true } : {}), ...(parameter ? { parameter } : {}) });
    });
  }
  const courses = coursesOf(detail, parts.filter((p) => p.component.group !== 'cladding' || sized(p)));
  if (courses) {
    const { at, stops } = courses;
    const t = CHAIN.tick * s;
    const n = stops.length - 1;
    const mm = (v) => String(Math.round(v * 10) / 10).replace('.', DECIMAL[language]);
    lines.push({ kind: 'dimension', points: [[at, stops[0] - t], [at, stops.at(-1) + t]] });
    for (const u of stops) lines.push({ kind: 'dimension', points: [[at - t, u], [at + t, u]] }, { kind: 'dimension', heavy: true, points: [[at - 0.8 * t, u - 0.8 * t], [at + 0.8 * t, u + 0.8 * t]] });
    const sum = `${n} × ${mm((stops[n] - stops[0]) / n)} = ${mm(stops[n] - stops[0])}`;
    const text = [`${COURSES[language]} ${sum}`, sum, mm((stops[n] - stops[0]) / n)].find((x) => textWidth(x, TEXT.note) <= (stops[n] - stops[0]) / s);
    if (text) texts.push({ kind: 'dimension', text, at: [at - 1.8 * s, (stops[0] + stops[n]) / 2], height, align: 'middle', turned: true });
  }
  const seen = new Set(parts.filter(shown).map((p) => p.component.id));
  const marks = [];
  for (const level of levelsOf(detail, parts, language).sort((a, b) => b.y - a.y)) {
    if (!level.datum && !seen.has(level.component)) continue;
    const { side, y, text, component: link } = level;
    // One width for all marks on a side, so that they stand in a column.
    const width = levels[side] * s;
    const start = (LEVEL.gap + (chains.some((c) => c.edge === side && !c.marks) ? CHAIN.room : 0)) * s;
    const from = side === 'left' ? detail.frame[0] - start - width : detail.frame[2] + start;
    // The datum runs on as one long line through the whole drawing.
    const reach = level.datum ? [Math.min(from, detail.frame[0] - 4 * s), Math.max(from + width, detail.frame[2] + 4 * s)] : [from, from + width];
    lines.push({ kind: level.datum ? 'datum' : 'level', link, points: reach.map((x) => [x, y]) });
    const tip = from + 2.6 * s;
    // Close below another mark, the sign and its text hang under the line.
    const under = marks.some((m) => m.side === side && y + 4.4 * s > m.box[1]) ? -1 : 1;
    const base = y + under * 2.7 * s;
    lines.push({ kind: 'level', link, points: [[tip - 1.6 * s, base], [tip + 1.6 * s, base], [tip, y]], closed: true, ...(level.datum ? { filled: true } : {}) });
    texts.push({ kind: 'level', text, at: [from + 5.6 * s, under > 0 ? y + 1.1 * s : y - 1.1 * s - height], height, link });
    marks.push({ side, y, box: under > 0 ? [from, y - 0.8 * s, from + width, y + 4.4 * s] : [from, y - 4.4 * s, from + width, y + 0.8 * s], line: [[from, y], [from + width, y]] });
  }
  // What is taken away: a dashed outline with a cross.
  for (const [a, b, c, d] of detail.demolished ?? []) lines.push(...[[[a, b], [c, b]], [[c, b], [c, d]], [[c, d], [a, d]], [[a, d], [a, b]], [[a, b], [c, d]], [[a, d], [c, b]]].map((points) => ({ kind: 'demolished', points })));
  if (axis) {
    const top = detail.frame[3] + (chains.some((c) => c.edge === 'top') ? 21 : 6) * s;
    const [r, y] = [AXIS.bubble * s, top + AXIS.bubble * s];
    lines.push({ kind: 'axis', points: [[axis.x, detail.frame[1] - AXIS.over * s], [axis.x, top]] },
      { kind: 'axis', ring: true, closed: true, points: Array.from({ length: 36 }, (_, i) => [axis.x + r * Math.cos((i * Math.PI) / 18), y + r * Math.sin((i * Math.PI) / 18)]) });
    texts.push({ kind: 'axis', text: axis.name, at: [axis.x, y - 0.5 * TEXT.note * s], height, align: 'middle', bold: true });
  }
  return { lines, texts, marks };
}

/** Which cells of the sheet are free for a text. */
function freeSpace(detail, parts, behind, sheet, taken) {
  const s = detail.scale;
  const size = CELL * s;
  const [fx, fy, gx, gy] = sheet.frame;
  const [cols, rows] = [Math.floor((gx - fx) / size), Math.floor((gy - fy) / size)];
  const full = new Uint8Array(cols * rows);
  const set = (x, y) => { const [i, j] = [Math.floor((x - fx) / size), Math.floor((y - fy) / size)]; if (i >= 0 && j >= 0 && i < cols && j < rows) full[j * cols + i] = 1; };
  const box = ([x0, y0, x1, y1]) => {
    const [i0, i1] = [Math.max(0, Math.floor((x0 - fx) / size)), Math.min(cols - 1, Math.floor((x1 - fx) / size))];
    for (let j = Math.max(0, Math.floor((y0 - fy) / size)); j <= Math.min(rows - 1, Math.floor((y1 - fy) / size)); j += 1) for (let i = i0; i <= i1; i += 1) full[j * cols + i] = 1;
  };
  const [x0, y0, x1, y1] = detail.frame;
  const within = (x, y) => x >= x0 && x <= x1 && y >= y0 && y <= y1;
  for (const { open, loops } of [...outlines(parts), ...behind.map((b) => ({ loops: [b.loop] }))]) {
    for (const loop of loops) loop.forEach((a, i) => {
      if (open && i === loop.length - 1) return;
      const b = loop[(i + 1) % loop.length];
      const n = Math.max(1, Math.ceil((Math.hypot(b[0] - a[0], b[1] - a[1]) / size) * 2));
      for (let t = 0; t <= n; t += 1) { const [x, y] = [a[0] + ((b[0] - a[0]) * t) / n, a[1] + ((b[1] - a[1]) * t) / n]; if (within(x, y)) set(x, y); }
    });
    if (open) continue;
    for (let j = 0; j < rows; j += 1) {
      const y = fy + (j + 0.5) * size;
      if (y < y0 || y > y1) continue;
      const hits = loops.flatMap((loop) => loop.flatMap((a, i) => { const b = loop[(i + 1) % loop.length]; return (a[1] > y) !== (b[1] > y) ? [a[0] + ((b[0] - a[0]) * (y - a[1])) / (b[1] - a[1])] : []; })).sort((a, b) => a - b);
      for (let i = 0; i + 1 < hits.length; i += 2) { const [a, b] = [Math.max(hits[i], x0), Math.min(hits[i + 1], x1)]; if (b > a) box([a, y, b, y]); }
    }
  }
  for (const t of taken) box(t);
  const drawn = full.slice();
  box([sheet.block[0] - 3 * s, fy, gx, sheet.block[3] + 3 * s]);
  box([fx, fy, fx + 3 * s, gy]); box([gx - 3 * s, fy, gx, gy]); box([fx, fy, gx, fy + 3 * s]); box([fx, gy - 3 * s, gx, gy]);
  const sum = new Int32Array((cols + 1) * (rows + 1));
  for (let j = 0; j < rows; j += 1) for (let i = 0; i < cols; i += 1) sum[(j + 1) * (cols + 1) + i + 1] = full[j * cols + i] + sum[j * (cols + 1) + i + 1] + sum[(j + 1) * (cols + 1) + i] - sum[j * (cols + 1) + i];
  return {
    size, cols, rows, origin: [fx, fy],
    free: ([a, b, c, d]) => {
      const [i0, j0, i1, j1] = [Math.floor((a - fx) / size), Math.floor((b - fy) / size), Math.floor((c - fx) / size) + 1, Math.floor((d - fy) / size) + 1];
      if (i0 < 0 || j0 < 0 || i1 > cols || j1 > rows) return false;
      return sum[j1 * (cols + 1) + i1] - sum[j0 * (cols + 1) + i1] - sum[j1 * (cols + 1) + i0] + sum[j0 * (cols + 1) + i0] === 0;
    },
    /** The share of a line, in units, that runs over the drawing. */
    over: ([a, b], [c, d]) => {
      const n = Math.max(1, Math.ceil(Math.hypot(c - a, d - b) / (2 * size)));
      let hit = 0;
      for (let t = 0; t <= n; t += 1) hit += drawn[Math.floor((b + ((d - b) * t) / n - fy) / size) * cols + Math.floor((a + ((c - a) * t) / n - fx) / size)] ? 1 : 0;
      return (hit / (n + 1)) * Math.hypot(c - a, d - b);
    },
  };
}

const overlap = (a, b, room = 0) => a[0] < b[2] + room && a[2] > b[0] - room && a[1] < b[3] + room && a[3] > b[1] - room;
/** Whether a line passes through a rectangle. It is asked very often, so most lines are sent off at once. */
function through(line, box) {
  const [ax, ay, bx, by] = [line[0][0], line[0][1], line[1][0], line[1][1]];
  if ((ax < box[0] && bx < box[0]) || (ax > box[2] && bx > box[2]) || (ay < box[1] && by < box[1]) || (ay > box[3] && by > box[3])) return false;
  let from = 0;
  let to = 1;
  for (let k = 0; k < 2; k += 1) {
    const p = k ? ay : ax;
    const d = (k ? by : bx) - p;
    if (Math.abs(d) < 1e-9) { if (p < box[k] || p > box[k + 2]) return false; continue; }
    const t = (box[k] - p) / d;
    const v = (box[k + 2] - p) / d;
    from = Math.max(from, Math.min(t, v));
    to = Math.min(to, Math.max(t, v));
  }
  return from < to;
}

/** The layers of a build-up as rows: equal sheets that lie together are one row. */
function rowsOf(layers, shown, words) {
  const rows = [];
  for (const layer of layers) {
    const last = rows.at(-1);
    const middle = layer.at + layer.thickness / 2;
    if (last && layer.part && last.part?.component.type === layer.part.component.type) { if (last.of !== layer.part) last.count += 1; last.of = layer.part; last.thickness += layer.thickness; last.stops.push(middle); } else rows.push({ part: layer.part, of: layer.part, count: 1, thickness: layer.thickness, stops: [middle] });
  }
  return rows.filter((r) => !r.part || shown(r.part)).map((r) => ({ ...r, name: r.part ? words.name(r.part, r.count) : words.air, extra: r.part ? words.extra(r.part) : '' }));
}
/** The words of the texts on a sheet; `extraOf` adds what counts in a view. */
export function textWords(language, nameOf = (part) => part.type.name, extraOf = () => []) {
  const [air, total, seen, there] = { nl: ['Luchtspouw', 'Totaal', 'aanzicht', 'bestaand'], en: ['Cavity', 'Total', 'beyond', 'existing'] }[language];
  /** What stands there already says so. */
  const old = (part, text) => (part.component.state === 'existing' ? `${text}, ${there}` : text);
  return {
    air, total,
    name: (part, count) => noteText(bareName(nameOf(part)), count), extra: (part) => extraOf(part).join(', '),
    note: (part, count) => (part.component.mark ? [say(part.component.mark, language)] : part.behind ? [old(part, `${nameOf(part)}, ${seen}`)] : [nameOf(part) ? old(part, noteText(nameOf(part), count)) : '', ...extraOf(part)]),
  };
}
/** The name of a type without its thickness, which stands in a column of its own. */
export const bareName = (name) => name.replace(/,? \d+([.,]\d+)? mm$/, '');

const SIZED = (id) => id.replace(/^[a-z-]+-/, '');
const LABELS = {
  // The codes of the Academy lesson on structural drawings; `codesOf` explains them on the sheet.
  nl: {
    schroef: (id) => `${id.startsWith('beton') ? 'betonschroef' : id.startsWith('bout') ? 'bout' : id.startsWith('lijmanker') ? 'lijmanker' : 'schroef'} ${SIZED(id).replace('m', 'M')}`, hoekanker: (id) => `hoekanker ${id.replace('drager-', '')}`, vloerdruklaag: (id, d) => `druklaag ${d}`, balkonplaat: (id, d) => `prefab plaat ${d}`, bordes: (id, d) => `prefab bordes ${d}`, trapkop: () => 'prefab trap', koudebrugblok: () => 'koudebrugonderbreking', geveldragerconsole: () => 'geveldrager, M12', galerijconsole: () => 'galerijconsole', oplegnok: () => 'oplegnok', oplegblok: (id, size) => `oplegblok h=${size}`,
    wandvlak: (id) => ({ hardsteen: 'hardsteen', poriso: 'PORISO', beton: 'BW', metselwerk: 'MW' }[id] ?? 'KZST'), trede: (id, size) => `trede ${size} mm`,
    steenlaag: (id, d) => (/^(kimblok|rollaag)/.test(id) ? '' : `${/^(baksteen|waalformaat)/.test(id) ? 'MW' : id.startsWith('poriso') ? 'PORISO' : 'KZST'} ${d}`),
    funderingsbalk: (id) => `BB ${id}`, funderingsrib: (id) => `rib ${id}`, betonlaag: (id, d) => (id.startsWith('strook') ? `betonstrook ${d}` : `${id.startsWith('kanaalplaat-app') ? 'APV' : id.startsWith('kanaalplaat-leiding') ? 'LPV' : id.startsWith('kanaalplaat') ? 'KPV' : id.startsWith('wandpaneel') ? 'cellenbeton' : id.startsWith('wand') ? 'BW' : id.startsWith('breedplaat') ? 'BPV, schil' : id.startsWith('druklaag') ? 'druklaag' : 'TPG'} ${d}`),
    grondvloer: (id) => (id.startsWith('rib') ? 'RCV 350' : 'PS-combinatievloer, ligger'), grondvloerdruklaag: () => 'druklaag 50',
    heipaal: (id, d) => `prefab paal ${id.startsWith('rond') ? `\u00d8${d}` : `${d}x${d}`}`, latei: (id) => `latei ${id}`, muurplaat: (id) => `HB ${id}`, 'houten-deel': (id, d, state) => `${id.startsWith('38x') ? 'SLS' : 'HB'} ${id}${id === '71x196' && state === 'existing' ? ' hoh 600' : ''}`,
    betonsandwich: () => 'prefab sandwich 290', elementanker: (id) => (id === 'bout-m16' ? 'M16 in ankerrail' : 'klemplaat, M16'), vloerranddoken: () => 'L80x80x8 met doken', kraanconsole: () => 'console 500x350', 'dockleveller-doorsnede': () => 'dockleveller',
    poer: (id) => `poer ${id}`, dakplaat: (id, d) => `staaldak ${d}`, dakplaatgolf: (id, d) => `staaldak ${d}/${d === '35' ? 207 : 250}`, dakligger: () => 'IPE450', betonplint: () => 'prefab plint 270', spantligger: () => 'IPE450', spantkolom: () => 'HEA300', vute: () => 'vute uit IPE450', gordinglengte: (id) => `${id.toUpperCase()}x70x2,5`, gording: (id) => `C${id.slice(1)}x2,5`, trekstang: () => 'trekstang M24',
    'lateihaak-doorsnede': (id, h) => `lateihaak ${h}`, natuursteenlatei: () => 'hardsteen 100x175', opdekdeur: () => 'deurblad 72',
    balkdrager: () => 'balkdrager', aangieting: () => 'aanstorten',
  },
  en: { 'lateihaak-doorsnede': (id, h) => `lintel hook ${h}`, natuursteenlatei: () => 'bluestone 100x175', opdekdeur: () => 'door leaf 72', betonsandwich: () => 'precast sandwich 290', elementanker: (id) => (id === 'bout-m16' ? 'M16 in channel' : 'clamping plate, M16'), vloerranddoken: () => 'L80x80x8 with anchors', kraanconsole: () => 'bracket 500x350', 'dockleveller-doorsnede': () => 'dock leveller', vloerdruklaag: (id, d) => `topping ${d}`, balkonplaat: (id, d) => `precast slab ${d}`, bordes: (id, d) => `precast landing ${d}`, trapkop: () => 'precast stair', koudebrugblok: () => 'thermal break', geveldragerconsole: () => 'brick support, M12', galerijconsole: () => 'gallery bracket', poer: (id) => `pad ${id}`, dakplaat: (id, d) => `steel deck ${d}`, dakplaatgolf: (id, d) => `steel deck ${d}/${d === '35' ? 207 : 250}`, dakligger: () => 'IPE450', betonplint: () => 'precast plinth 270', spantligger: () => 'IPE450', spantkolom: () => 'HEA300', vute: () => 'haunch from IPE450', gordinglengte: (id) => `${id.toUpperCase()}x70x2.5`, gording: (id) => `C${id.slice(1)}x2.5`, trekstang: () => 'tie rod M24', balkdrager: () => 'joist hanger', aangieting: () => 'concrete infill', schroef: (id) => `${id.startsWith('beton') ? 'concrete screw' : id.startsWith('bout') ? 'bolt' : id.startsWith('lijmanker') ? 'bonded anchor' : 'screw'} ${SIZED(id).replace('m', 'M')}`, hoekanker: (id) => `angle bracket ${id.replace('drager-', '')}`, oplegnok: () => 'bearing nib', oplegblok: (id, size) => `concrete padstone h=${size}`, wandvlak: (id) => (id === 'metselwerk' ? 'brickwork' : id === 'poriso' ? 'Poriso blocks' : 'sand-lime brick'), trede: (id, size) => `tread ${size} mm`, steenlaag: (id, d) => (id.startsWith('kimblok') ? '' : `${id.startsWith('rollaag') ? 'soldier course' : id.startsWith('baksteen') ? 'brickwork' : id.startsWith('poriso') ? 'Poriso blocks' : 'sand-lime brick'} ${d} mm`), funderingsbalk: (id) => `beam ${id}`, grondvloer: (id) => (id.startsWith('rib') ? 'rib cassette floor 350' : 'beam and block floor, beam'), grondvloerdruklaag: () => 'topping 50', betonlaag: (id, d) => `${id.startsWith('kanaalplaat-app') ? 'apartment slab' : id.startsWith('kanaalplaat-leiding') ? 'slab with pipe grooves' : id.startsWith('kanaalplaat') ? 'hollow-core slab' : id.startsWith('wandpaneel') ? 'aerated concrete' : id.startsWith('wand') ? 'concrete wall' : id.startsWith('vloer') ? 'concrete floor' : id.startsWith('breedplaat') ? 'floor plank' : id.startsWith('druklaag') ? 'topping' : 'concrete strip'} ${d}`, heipaal: (id, d) => `precast pile ${id.startsWith('rond') ? `\u00d8${d}` : `${d}x${d}`}`, latei: (id) => `lintel ${id}`, muurplaat: (id) => `wall plate ${id}` },
};
const PLAIN = { lateiprofiel: (id) => id.replace('catnic-pg', 'Catnic PG'), 'lintvoegwapening-doorsnede': () => 'Murfor RND/S', staalligger: (id, size) => (/^(hea|heb|ipe|unp)\d/.test(id) ? id.split('-')[0].toUpperCase() : id === 'koker-100' ? 'K100/5' : id.startsWith('flens') ? '' : `strip ${size} mm`), 'clt-paneel': (id) => `CLT D ${id.split('-')[1]} mm`, staalprofiel: (id) => (id === 'koker-120x5' ? 'K120/5' : id === 'kraanrail-50x30' ? 'rail 50x30' : id.toUpperCase()), hoeklijn: (id) => (id === 'gordingsteun' ? 'L150x80x8' : `L${id.replace('drager-', '')}`), 'houten-deel': (id) => id };
/** The short label of a part on a structural drawing; empty when it needs none. */
export function labelOf(part, name, language = 'nl') {
  const [, folder, id] = part.component.type.match(/\/([^/]+)\/types\/([^/]+)$/);
  const label = LABELS[language][folder] ?? PLAIN[folder];
  return label ? label(id, id.split('-').at(-1), part.component.state) : name.replace(/, (\d)/, ' $1');
}

/** What the codes in the labels of a Dutch structural drawing stand for, in the order of the lesson. */
const CODES = { KPV: 'kanaalplaatvloer', APV: 'appartementenvloer', LPV: 'leidingplaatvloer', RCV: 'ribcassettevloer', BPV: 'breedplaatvloer', TPG: 'ter plaatse gestort beton', BW: 'betonwand', BB: 'betonbalk', KZST: 'kalkzandsteen', PORISO: 'keramische blokken', MW: 'metselwerk', HB: 'houten balk', SLS: 'geschaafd vuren', CLT: 'kruislaaghout', 'hoh': 'hart op hart', P: 'peil, bovenkant afgewerkte vloer' };
/** The codes that the given labels use, each with its meaning. */
export const codesOf = (labels) => { const used = new Set(labels.flatMap((l) => l.split(/[ ,]+/))); return Object.entries(CODES).filter(([code]) => used.has(code)); };

/** One list per build-up, with a leader through its layers. */
function listsOf(detail, parts, shown, words, space, language) {
  const s = detail.scale;
  const lists = [];
  // A structural drawing has labels beside its parts instead of build-ups.
  if (detail.style === 'structural') return lists;
  for (const b of detail.buildUps ?? []) {
    const { id, from, to, names } = b;
    const k = Math.abs(to[0] - from[0]) > Math.abs(to[1] - from[1]) ? 0 : 1;
    const along = 1 - k;
    const layers = layersAlong(parts, from, to);
    const rows = rowsOf(layers, shown, words);
    if (rows.filter((r) => r.part).length < 2) continue;
    // A list reads from top to bottom, or from the inside to the outside.
    if (k === 1 && to[1] > from[1]) rows.reverse();
    const sign = Math.sign(to[k] - from[k]);
    const faces = [layers[0].at, layers.at(-1).at + layers.at(-1).thickness].map((v) => from[k] + sign * v).sort((p, q) => p - q);
    const complete = layers.every((l) => !l.part || shown(l.part));
    const number = (v) => String(Math.round(v * 10) / 10).replace('.', DECIMAL[language]);
    const label = (r) => (r.extra ? `${r.name}, ${r.extra}` : r.name);
    const title = say(names, language);
    const wide = Math.max(textWidth(title, TEXT.note) * 1.06, ...rows.map((r) => textWidth(label(r), TEXT.note) + 3 + textWidth(number(r.thickness), TEXT.note)), complete ? textWidth(words.total, TEXT.note) + 9 : 0) * s;
    const high = (LINE * (rows.length + (complete ? 1.3 : 0)) + TEXT.note / 2 + 0.8) * s;
    const signature = (list) => list.map((l) => `${l.part?.component.type}/${Math.round((l.at) * 10)}`).join();
    const own = signature(layers);
    const [low, top] = [detail.frame[along], detail.frame[along + 2]];
    let best = null;
    for (let u = low + 7 * s; u <= top - 7 * s; u += 3 * s) {
      const move = (p) => { const q = [...p]; q[along] = u; return q; };
      if (signature(layersAlong(parts, move(from), move(to))) !== own) continue;
      const edge = Math.min(u - low, top - u) / s;
      for (const end of [1, -1]) {
        const face = end > 0 ? faces[1] : faces[0];
        for (let far = 3; far <= 95; far += 1) {
          const v = face + end * far * s;
          const point = (p, q) => (k === 1 ? [q, p] : [p, q]);
          for (const turn of k === 1 ? [1, -1] : [end]) {
            // The title stands level with the end of the leader, the rows below it.
            const corner = k === 1 ? [u + turn * 3 * s, v] : [v, u];
            const x = turn > 0 ? corner[0] + 1.2 * s : corner[0] - 1.2 * s - wide;
            const box = [x, corner[1] - high, x + wide, corner[1] + 1.6 * s];
            const reach = point(face + end * 1.6 * s, u);
            const line = k === 1 ? [[u, v], corner] : [reach, corner];
            // Below the drawing the leader comes down past the rows of its list.
            const cost = far + edge * 0.25 + (k === 1 && end < 0 ? 12 : 0) + (k === 1 && turn < 0 ? 3 : 0) + (k === 0 && end < 0 ? 2 : 0);
            if (best && cost >= best.cost) continue;
            const room = 1.4 * s;
            const grown = [box[0] - room, box[1] - room, box[2] + room, box[3] + room];
            if (!space.free(grown)) continue;
            const stalk = [reach, point(v, u)];
            const strip = [Math.min(stalk[0][0], stalk[1][0]), Math.min(stalk[0][1], stalk[1][1]), Math.max(stalk[0][0], stalk[1][0]), Math.max(stalk[0][1], stalk[1][1])];
            if (!space.free(strip)) continue;
            if (lists.some((o) => overlap(grown, o.box, 1.5 * s) || o.lines.some((l) => through(l, grown)) || overlap(strip, o.box, 1 * s))) continue;
            const stops = rows.flatMap((r) => r.stops).map((t) => from[k] + sign * t);
            const deep = end > 0 ? Math.min(...stops) : Math.max(...stops);
            best = { cost, box, lines: k === 1 ? [[point(deep, u), [u, v]], line] : [[point(deep, u), corner]], dots: stops.map((t) => point(t, u)), x, y: corner[1] };
          }
        }
      }
    }
    if (!best) continue;
    const { box, lines, dots, x, y } = best;
    const base = (i) => y - i * LINE * s - (TEXT.note * s) / 2;
    lists.push({
      buildUp: id, box, lines, dots, height: TEXT.note * s,
      title: { text: title, at: [x, base(0)] },
      rows: rows.map((r, i) => ({ type: r.part?.component.type ?? null, component: r.part?.component.id ?? null, name: label(r), size: number(r.thickness), at: [x, base(i + 1)], end: [x + wide, base(i + 1)] })),
      total: complete ? { name: words.total, size: number(rows.reduce((sum, r) => sum + r.thickness, 0)), at: [x, base(rows.length + 1.3)], end: [x + wide, base(rows.length + 1.3)], rule: [[x, base(rows.length) - 1.25 * s], [x + wide, base(rows.length) - 1.25 * s]] } : null,
    });
  }
  return lists;
}

/**
 * The texts of a sheet: a list per build-up, and one note for every other type of
 * component that `shown` lets through, in the free space beside it with a leader
 * to a point of that component. `words` gives the names: `note(part, count)` the
 * lines of a note, `name` and `extra` those of a row. `marked` lets through the
 * components whose level marks stand on the sheet.
 */
export function textsOf(detail, parts, { behind = [], shown = () => true, marked = shown, words, language = 'nl' }) {
  const s = detail.scale;
  const sheet = paperOf(detail, parts);
  const measures = measuresOf(detail, parts, marked, language, shown);
  const across = (l) => [Math.min(...l.points.map((p) => p[0])) - 0.4 * s, Math.min(...l.points.map((p) => p[1])) - 0.4 * s, Math.max(...l.points.map((p) => p[0])) + 0.4 * s, Math.max(...l.points.map((p) => p[1])) + 0.4 * s];
  const written = measures.texts.filter((t) => t.kind === 'dimension').map((t) => { const [w, h, [x, y]] = [textWidth(t.text, t.height) / 2, t.height, t.at]; return t.turned ? [x - h, y - w, x, y + w] : [x - w, y, x + w, y + h]; });
  // The codes of a structural drawing are explained beside the title block, or above it where the detail stands beside it.
  const states = [...parts, ...behind].some((p) => p.component.state) ? [['existing', 'bestaand', 'existing'], ['new', 'nieuw', 'new'], ...(detail.demolished ? [['demolished', 'te slopen', 'to be demolished']] : [])].map(([sample, nl, en]) => ['', language === 'nl' ? nl : en, sample]) : [];
  const codes = [...states, ...(detail.style === 'structural' && language === 'nl' ? codesOf([...parts, ...behind].filter(shown).flatMap((p) => words.note(p, 1)).concat('P')) : [])];
  const [legendX, legendY] = detail.frame[1] > sheet.block[3] ? [sheet.frame[0] + 5 * s, sheet.frame[1] + 5 * s] : [sheet.block[0], sheet.block[3] + 6 * s];
  const legend = codes.map(([code, meaning, sample], i) => ({ code, meaning, ...(sample ? { sample } : {}), at: [legendX, legendY + (codes.length - 1 - i) * LINE * s], end: [legendX + 17 * s, legendY + (codes.length - 1 - i) * LINE * s], height: 2.2 * s }));
  const taken = [...(legend.length ? [[legendX, legendY - s, legendX + (17 + Math.max(...codes.map(([, m]) => textWidth(m, 2.2)))) * s, legendY + codes.length * LINE * s]] : []), ...measures.lines.map(across), ...measures.marks.map((m) => m.box), ...written, ...breakLines(detail, parts, behind).flatMap((b) => b.points.slice(1).map((p, i) => across({ points: [b.points[i], p] })))];
  const space = freeSpace(detail, parts, behind, sheet, taken);
  const lists = listsOf(detail, parts, shown, words, space, language);
  const listed = new Set(lists.flatMap((l) => l.rows.map((r) => r.type)));
  const seen = [...behind.map((b) => ({ ...b, profiles: [{ loops: [b.loop] }] })), ...parts];
  const visible = visiblePoints(detail, outlines(seen));
  const byType = new Map();
  for (const part of seen) {
    if (!shown(part) || (!part.behind && listed.has(part.component.type))) continue;
    // On a small scale insulation is only named in the lists of the build-ups.
    if (s >= 10 && part.component.group === 'insulation' && !part.component.mark) continue;
    if ((part.component.group === 'core' && !part.component.mark) || !words.note(part, 1)[0]) continue;
    // Reinforcement goes by what its mark says: a stirrup and its third leg share one note.
    const key = part.component.group === 'rebar' && part.component.mark ? `${say(part.component.mark, 'nl')}${part.component.type.includes('/wapeningsdoorsnede/') ? part.component.position[1] : ''}` : `${part.component.type}${part.component.state ?? ''}${part.behind ? '#behind' : ''}${part.component.mark ? say(part.component.mark, 'nl') : ''}`;
    byType.set(key, [...(byType.get(key) ?? []), part]);
  }
  const wanted = [];
  for (const [key, same] of byType) {
    const points = same.flatMap((part) => (visible.get(part) ?? []).map((at) => ({ part, at })));
    if (!points.length) continue;
    const count = (part) => (part.behind ? 1 : same.filter((o) => o === part || stacked(part, o)).length);
    const most = Math.max(...same.map(count));
    const usable = points.filter((p) => count(p.part) === most);
    const every = Math.max(1, Math.floor(usable.length / 18));
    const lines = words.note(same[0], most).flatMap((line) => wrap(line, TEXT.note, COLUMN));
    wanted.push({
      key, type: same[0].component.type, behind: Boolean(same[0].behind), components: same.map((p) => p.component.id), lines, points: usable.filter((_, i) => i % every === 0),
      wide: Math.max(...lines.map((l) => textWidth(l, TEXT.note))) * s, high: ((lines.length - 1) * LINE + TEXT.note) * s,
    });
  }
  // A layer of bars is pointed out from its side, with one line through all its bars.
  for (const n of wanted) {
    const same = byType.get(n.key);
    if (same.length < 2 || !same.every((p) => p.component.type.includes('/wapeningsdoorsnede/') && p.component.position[1] === same[0].component.position[1])) continue;
    const xs = same.map((p) => p.component.position[0]).sort((a, b) => a - b);
    const y = same[0].component.position[1];
    // The line runs inside the concrete, beside the bars, with a short leg to each of them.
    const around = parts.filter((p) => p.component.group === 'structure').map(boxOf).find(([a, b, c, d]) => xs[0] > a && xs[0] < c && y > b && y < d);
    const off = around ? (y > (around[1] + around[3]) / 2 + 1 ? -1 : y < (around[1] + around[3]) / 2 - 1 ? 1 : 0) * Math.min(3.2 * s, (around[3] - around[1]) / 5) : 0;
    n.row = [xs[0] + Math.abs(off) / 2, xs.at(-1) - Math.abs(off) / 2];
    n.legs = xs.map((x, i) => [[x + (i < xs.length / 2 ? 1 : -1) * Math.abs(off) / 2, y + off], [x, y]]);
    n.points = [0, 1].map((k) => ({ part: same[k ? same.length - 1 : 0], at: [n.row[k], y + off] }));
  }
  // Parts with the least room to point at go first.
  wanted.sort((a, b) => a.points.length - b.points.length || b.points[0].at[1] - a.points[0].at[1]);
  const notes = [];
  const drawn = lists.flatMap((l) => l.lines);
  const { size, origin: [ox, oy], cols, rows } = space;
  const place = (n, others, now = null) => {
    let best = now;
    const lines = [...drawn, ...others.flatMap((o) => [[o.leader[0], o.leader[1]], [o.leader[1], o.leader[2]]])];
    const [left, right, low, high] = [Math.min(...n.points.map((p) => p.at[0])), Math.max(...n.points.map((p) => p.at[0])), Math.min(...n.points.map((p) => p.at[1])), Math.max(...n.points.map((p) => p.at[1]))];
    // The nearest spots first, so that the far ones are soon left out.
    const [cx, cy] = [(left + right) / 2, (low + high) / 2];
    const heights = Array.from({ length: rows - 6 }, (_, i) => i + 3).sort((a, b) => Math.abs(oy + a * size - cy) - Math.abs(oy + b * size - cy));
    const columns = others.map((o) => ({ side: o.side, x: o.at[0] }));
    const spots = [...new Set([...columns.map((c) => c.x), ...Array.from({ length: Math.floor(cols / 3) }, (_, i) => ox + i * 3 * size)])].sort((a, b) => Math.abs(a - cx) - Math.abs(b - cx));
    for (const side of ['right', 'left']) {
      const sign = side === 'right' ? 1 : -1;
      for (const x of spots) {
        const aligned = columns.some((c) => c.side === side && Math.abs(c.x - x) < 0.01);
        const extra = aligned ? 0 : columns.some((c) => c.side === side && Math.abs(c.x - x) < 12 * s) ? 14 : 7;
        const [x0, x1] = side === 'right' ? [x, x + n.wide] : [x - n.wide, x];
        if (x0 < ox || x1 > ox + cols * size) continue;
        const [start, knee] = [x - sign * 1.2 * s, x - sign * 3.6 * s];
        if (sign > 0 ? knee <= left : knee >= right) continue;
        for (const j of heights) {
          const y = oy + j * size;
          // The nearest the points can be, from the rectangle around them.
          const reach = sign > 0 ? knee - right : left - knee;
          if (best && Math.hypot(Math.max(0, reach), Math.max(0, low - y, y - high)) / s + extra >= best.cost) continue;
          const box = [x0 - 0.8 * s, y - n.high / 2 - 0.9 * s, x1 + 0.8 * s, y + n.high / 2 + 0.9 * s];
          if (!space.free(box)) continue;
          if (others.some((o) => overlap(box, o.box, 0.3 * s)) || lists.some((l) => overlap(box, l.box, 1.2 * s)) || lines.some((l) => through(l, box))) continue;
          // Lines that the short level piece beside the text already crosses.
          const struck = new Set(lines.filter((l) => crossing([[start, y], [knee, y]], l)));
          for (const p of n.points) {
            const [dx, dy] = [sign * (knee - p.at[0]), Math.abs(p.at[1] - y)];
            if (dx <= 0) continue;
            let cost = (Math.hypot(dx, dy) + 0.8 * Math.max(0, dy - dx)) / s + extra;
            if (best && cost >= best.cost) continue;
            // A layer is reached from the side the text stands on.
            if (n.row && p.at[0] !== n.row[sign > 0 ? 1 : 0]) continue;
            const line = [[knee, y], p.at];
            cost += 45 * (struck.size + lines.filter((l) => !struck.has(l) && crossing(line, l)).length);
            if (best && cost >= best.cost) continue;
            if (others.some((o) => through(line, o.box)) || lists.some((l) => through(line, l.box)) || measures.marks.some((m) => through(line, m.box))) continue;
            cost += (0.5 * space.over(...line)) / s;
            if (!best || cost < best.cost) best = { cost, side, box, at: [x, y], leader: [[start, y], [knee, y], p.at], component: p.part.component.id };
          }
        }
      }
    }
    return best;
  };
  for (const n of wanted) {
    const best = place(n, notes);
    if (!best) throw new Error(`${detail.path}: no room for the note ${n.lines.join(' ')}`);
    notes.push({ ...n, ...best });
  }
  // With all notes in place, each one gets a second chance at a better spot.
  for (let turn = 0; turn < 5; turn += 1) for (let i = 0; i < notes.length; i += 1) {
    const n = notes[i];
    const others = notes.filter((_, j) => j !== i);
    const lines = [...drawn, ...others.flatMap((o) => [[o.leader[0], o.leader[1]], [o.leader[1], o.leader[2]]])];
    const crossed = lines.filter((l) => crossing([n.leader[1], n.leader[2]], l) || crossing([n.leader[0], n.leader[1]], l)).length;
    // Only a note whose leader crosses another, or that stands far off, has something to gain.
    if (!crossed && n.cost < 45) continue;
    const { side, box, at, leader, component } = n;
    notes[i] = { ...n, ...place(n, others, { cost: Math.max(n.cost, 45 * crossed), side, box, at, leader, component }) };
  }
  // Two leaders that still cross: take both notes away and set them down again, the other one first.
  const legs = (n) => [[n.leader[0], n.leader[1]], [n.leader[1], n.leader[2]]];
  const crosses = (n, all) => all.filter((o) => o !== n && legs(n).some((l) => legs(o).some((m) => crossing(l, m)))).length;
  for (let i = 0; i < notes.length; i += 1) for (let j = i + 1; j < notes.length; j += 1) {
    if (!crosses(notes[i], [notes[j]])) continue;
    const rest = notes.filter((_, k) => k !== i && k !== j);
    const before = crosses(notes[i], notes) + crosses(notes[j], notes);
    for (const [a, b] of [[i, j], [j, i]]) {
      const first = place(notes[a], rest);
      const one = first && { ...notes[a], ...first };
      const second = one && place(notes[b], [...rest, one]);
      if (!second) continue;
      const other = { ...notes[b], ...second };
      const all = [...rest, one, other];
      if (crosses(one, all) + crosses(other, all) >= before) continue;
      [notes[a], notes[b]] = [one, other];
      break;
    }
  }
  // What still crosses then stands in the way of a third note: set all three down again.
  const ORDERS = [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]];
  const loosen = (i, j) => {
    for (let k = 0; k < notes.length; k += 1) {
      if (k === i || k === j) continue;
      const three = [i, j, k];
      const before = three.reduce((sum, n) => sum + crosses(notes[n], notes), 0);
      for (const order of ORDERS) {
        const all = notes.filter((_, n) => !three.includes(n));
        const put = [];
        for (const n of order) { const spot = place(notes[three[n]], all); if (!spot) break; put[n] = { ...notes[three[n]], ...spot }; all.push(put[n]); }
        if (put.filter(Boolean).length < 3 || put.reduce((sum, n) => sum + crosses(n, all), 0) >= before) continue;
        three.forEach((n, at) => { notes[n] = put[at]; });
        return;
      }
    }
  };
  for (let i = 0; i < notes.length; i += 1) for (let j = i + 1; j < notes.length; j += 1) if (crosses(notes[i], [notes[j]])) loosen(i, j);
  // Two notes of one column that cross even now change places, within the room they take together.
  for (let i = 0; i < notes.length; i += 1) for (let j = i + 1; j < notes.length; j += 1) {
    if (!crosses(notes[i], [notes[j]]) || notes[i].side !== notes[j].side || Math.abs(notes[i].at[0] - notes[j].at[0]) > 0.01) continue;
    const [low, high] = [notes[i], notes[j]].sort((m, n) => m.at[1] - n.at[1]);
    const moved = (n, y) => ({ ...n, at: [n.at[0], y], box: [n.box[0], n.box[1] + y - n.at[1], n.box[2], n.box[3] + y - n.at[1]], leader: [[n.leader[0][0], y], [n.leader[1][0], y], n.leader[2]] });
    const [up, down] = [moved(low, high.at[1] + (high.high - low.high) / 2), moved(high, low.at[1] - (low.high - high.high) / 2)];
    const rest = notes.filter((n) => n !== low && n !== high);
    const all = [...rest, up, down];
    if (crosses(up, all) + crosses(down, all) >= crosses(low, notes) + crosses(high, notes)) continue;
    if ([up, down].some((n) => !space.free(n.box) || lists.some((l) => overlap(n.box, l.box, 1.2 * s) || through([n.leader[1], n.leader[2]], l.box)) || all.some((o) => o !== n && (overlap(n.box, o.box, 0.3 * s) || through([n.leader[1], n.leader[2]], o.box) || through([o.leader[1], o.leader[2]], n.box))))) continue;
    [notes[notes.indexOf(low)], notes[notes.indexOf(high)]] = [up, down];
  }
  return { lists, notes: notes.map(({ component, components, type, behind: far, lines, side, at, leader, high, box, row, legs }) => ({ component, components, type, behind: far, lines, side, at, leader: row ? [...leader, [row[side === 'left' ? 1 : 0], leader[2][1]]] : leader, box, height: TEXT.note * s, line: LINE * s, high, ...(legs ? { legs } : {}) })), legend };
}

/**
 * The frame and title block. `words` gives captions and values. `fills` are the coloured fields, `lines` the outline,
 * `rules` the thin lines between the cells, `logo` the place of the logo and `bar` a scale bar.
 * The sheet number stands in the corner, where the eye looks for it when leafing through.
 */
export function frameOf(detail, parts, words) {
  const s = detail.scale;
  const { name, width, height, paper, frame, block } = paperOf(detail, parts);
  const [x0, y0, x1, y1] = block;
  // Millimetres on paper, from the lower left corner of the block.
  const at = (x, y) => [x0 + x * s, y0 + y * s];
  const field = (tone, a, b, c, d, round = 0) => ({ tone, box: [...at(a, b), ...at(c, d)], round: round * s });
  const { width: wide, name: side, number, rows } = BLOCK;
  const [top, ...rest] = rows;
  const fills = [field('dark', 0, 0, side, BLOCK_HEIGHT), field('accent', wide - number, BLOCK_HEIGHT - top, wide, BLOCK_HEIGHT)];
  const lines = [[at(0, 0), at(0, BLOCK_HEIGHT)], [at(0, BLOCK_HEIGHT), at(wide, BLOCK_HEIGHT)]];
  const rules = [];
  const texts = [{ text: words.site, at: at(side / 2, 6.2), height: TEXT.field * s, align: 'middle', tone: 'light' }];

  // The title takes two lines when it is long, and only then a smaller letter.
  const room = wide - side - number - 6;
  // The heading letter is narrower than that of the notes.
  const narrow = room / 0.9;
  const fits = [6, 5.2, 4.4, 3.9, 3.6, 3.3, 3].map((size) => ({ size, lines: wrap(words.title[1], size, narrow) })).find((f) => f.size === 3 || (f.lines.length <= (f.size > 4 ? 1 : 2) && f.lines.every((l) => textWidth(l, f.size) <= narrow)));
  const first = BLOCK_HEIGHT - 2.8 - TEXT.small;
  texts.push({ text: words.title[0], at: at(side + 3, first), height: TEXT.small * s, muted: true });
  const middle = BLOCK_HEIGHT - top + (top - 4.6) / 2;
  fits.lines.forEach((line, i) => texts.push({ text: line, at: at(side + 3, middle + ((fits.lines.length - 1) / 2 - i) * fits.size * 1.4 - fits.size / 2), height: fits.size * s, bold: true, heading: true }));
  texts.push({ text: words.number[0], at: at(wide - number + 3, first), height: TEXT.small * s, tone: 'accent' });
  const big = Math.min(7.5, (number - 6) / (words.number[1].length * 0.78));
  texts.push({ text: words.number[1], at: at(wide - number + 3, middle - big / 2 - 0.4), height: big * s, bold: true, heading: true, tone: 'accent' });

  let bar = null;
  let y = BLOCK_HEIGHT - top;
  [[[3, words.view], [1, words.discipline]], [[2, words.scale], [1, [words.format, name]], [1, words.date]], [[1, words.phase], [1, words.version], [1, words.licence], [1, words.status, true]]].forEach((cells, r) => {
    const tall = rest[r];
    rules.push([at(side, y), at(wide, y)]);
    let left = side;
    for (const [share, [caption, value], pill] of cells) {
      const w = ((wide - side) * share) / 4;
      if (left > side) rules.push([at(left, y), at(left, y - tall)]);
      const size = Math.min(TEXT.field, (w - 5) / (value.length * 0.7));
      const base = y - tall + (pill ? 1.8 : 2);
      texts.push({ text: caption, at: at(left + 3, y - 3.4), height: TEXT.small * s, muted: true });
      if (pill) fills.push(field('sand', left + 3, base - 0.8, left + 7 + textWidth(value, size) * 0.9, base + size + 0.8, size / 2 + 0.8));
      texts.push({ text: value, at: at(left + 3, base), height: size * s, ...(pill ? { at: at(left + 5 + textWidth(value, size) * 0.45, base), align: 'middle', bold: true, tone: 'draft' } : {}) });
      // Twenty millimetres on paper, in five parts: it stays right when the sheet is printed at another size.
      if (value === words.scale[1]) bar = { box: [...at(left + 16, base + 0.2), ...at(left + 36, base + 1.6)], parts: 5, text: { text: `${20 * s} mm`, at: at(left + 38, base), height: TEXT.small * s, muted: true } };
      left += w;
    }
    y -= tall;
  });
  return { name, width, height, paper, frame, block, fills, lines, rules, texts, logo: { name: words.office, box: [...at(6, 15), ...at(side - 6, 36)] }, bar };
}

const WORDS = {
  nl: { title: 'onderwerp', number: 'bladnummer', view: 'aanzicht', discipline: ['discipline', 'Bouwkunde'], phase: ['fase', 'TO'], licence: 'licentie', scale: 'schaal', format: 'formaat', date: 'datum', version: 'versie', status: 'status', proof: 'concept' },
  en: { title: 'title', number: 'sheet', view: 'view', discipline: ['discipline', 'Architecture'], phase: ['phase', 'TO'], licence: 'licence', scale: 'scale', format: 'format', date: 'date', version: 'version', status: 'status', proof: 'draft' },
};
const say = (list, language) => list.find((n) => n.language === language)?.text ?? list[0].text;

/** What the title block of a detail says; `view` is the name of what is shown. */
/** The building systems a housing detail can be drawn for. */
export const FLOOR_NAMES = {
  nl: { balklaag: 'houten balklaag', breedplaat: 'breedplaatvloer', kanaalplaat: 'kanaalplaatvloer', gestort: 'gestorte betonvloer' },
  en: { balklaag: 'timber joists', breedplaat: 'plank floor', kanaalplaat: 'hollow-core slab', gestort: 'cast concrete slab' },
};
/** The name of a building system, or of the existing floor in a renovation. */
export const systemNameOf = (system, language) => SYSTEM_NAMES[language][system] ?? FLOOR_NAMES[language][system] ?? HALL_NAMES[language][system] ?? APARTMENT_NAMES[language][system];
/** What an apartment building is made of. */
export const APARTMENT_NAMES = { nl: { stapelbouw: 'kalkzandsteen en beton', houtbouw: 'CLT en HSB' }, en: { stapelbouw: 'masonry and concrete', houtbouw: 'CLT and timber frame' } };
/** What the frame of a hall is made of. */
export const HALL_NAMES = { nl: { staal: 'staal', hout: 'hout', beton: 'prefab beton', monument: 'monument', ziekenhuis: 'ziekenhuis' }, en: { staal: 'steel', hout: 'timber', beton: 'precast concrete', monument: 'historic building', ziekenhuis: 'hospital' } };
/** The roof and the facade a detail of a hall is drawn for; without one it holds for both. */
export const HALL_PARTS = {
  nl: { hellend: 'hellend dak', plat: 'plat dak', sandwich: 'sandwichpaneel', binnendoos: 'binnendoos', gevelplaat: 'gevelplaten', beton: 'betonsandwich' },
  en: { hellend: 'pitched roof', plat: 'flat roof', sandwich: 'sandwich panel', binnendoos: 'liner tray', gevelplaat: 'facade boards', beton: 'concrete sandwich' },
};
export const SYSTEM_NAMES = {
  nl: { kalkzandsteen: 'kalkzandsteen', gietbouw: 'gietbouw', hsb: 'HSB', clt: 'CLT' },
  en: { kalkzandsteen: 'sand-lime brick', gietbouw: 'cast concrete', hsb: 'timber frame', clt: 'CLT' },
};

/** The words of the title block. `system` is the system drawn; without it a detail made for one system names that one. */
export function wordsOf(detail, view, language = 'nl', system = detail.systems?.length === 1 ? detail.systems[0].system : null) {
  const w = WORDS[language];
  return {
    office: 'OpenAEC Foundation', site: 'open-aec.com',
    title: [w.title, say(detail.names, language)], number: [w.number, detail.number], view: [w.view, [view, system && systemNameOf(system, language), ...[detail.roof, detail.facade].map((p) => p && HALL_PARTS[language][p])].filter(Boolean).join(', ')],
    licence: [w.licence, detail.license.replace(/^CC-BY-(.*)$/, 'CC BY $1')], scale: [w.scale, `1:${detail.scale}`], format: w.format, discipline: w.discipline, phase: w.phase,
    date: [w.date, detail.date.split('-').reverse().join('-')], version: [w.version, detail.version], status: [w.status, w[detail.status] ?? detail.status],
  };
}
