// The sheet of a detail, after the drawing standard: break lines where it is cut
// off, dimensions and level marks at the side, notes with a leader to the component
// they name, and the drawing frame with its title block. All of it
// follows from the detail and its components; nothing is placed by hand.
// Positions are in drawing units (mm, y up); sizes on paper are times the scale.
import { flatten } from './geometry.js';
import { inside } from './heat.js';
import { layersAlong } from './detail.js';

/** Sheet sizes the drawing standard names for details, smallest first; 20 mm at the binding edge and 10 mm elsewhere. */
const PAPERS = [['A3', 420, 297], ['A3', 297, 420], ['A2', 594, 420], ['A2', 420, 594]].map(([name, width, height]) => ({ name, width, height }));
const MARGINS = [20, 10, 10, 10];
/** Heights of capitals on paper, from the text styles of the drawing standard. */
export const TEXT = { note: 2.5, small: 1.8, field: 2.5, title: 5 };
const LINE = 4.2;
const BLOCK = { width: 180, rows: [14, 12, 9, 9] };
const BLOCK_HEIGHT = BLOCK.rows.reduce((a, b) => a + b);
/** Break lines: a thin line of long dashes, just inside the cut edge and running on past the detail. */
const BREAK = { inset: 1, over: 7 };
export const DASHES = { break: [7, 2.5], datum: [9, 1.6, 1.2, 1.6] };
const JOIN = 80;
/** Dimension chains: distance of the layers and of the total, from the notes at the sides and from the detail above and below. */
const CHAIN = { side: [5, 13], across: [10, 18], tick: 1.6, ring: 0.6, room: 18 };
const GAP = 12;
/** The least and the greatest width of a column of notes. */
const COLUMN = 46;
const WIDEST = 60;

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

/** The break lines: one along every stretch of a cut edge where the detail runs on. */
export function breakLines(detail, parts) {
  const s = detail.scale;
  const shapes = outlines(parts);
  return (detail.breaks ?? []).flatMap((edge) => {
    const { k, side, sign } = EDGES[edge];
    const base = detail.frame[side] + sign * BREAK.inset * s;
    // What lies beyond the line is left out of the drawing.
    const out = detail.frame[side] - sign * 2 * s;
    const place = (u, v) => (k === 0 ? [v, u] : [u, v]);
    return cutSpans(edge, detail, shapes).map(([a, b]) => ({
      edge, span: [a, b], points: [place(a - BREAK.over * s, base), place(b + BREAK.over * s, base)],
      beyond: [place(a - s, out), place(a - s, base), place(b + s, base), place(b + s, out)],
    }));
  });
}

/** A closed outline cut off straight along the break lines. */
export function cutOff(loop, lines) {
  let points = flatten(loop, 12).map(([x, y]) => [x, y]);
  for (const edge of new Set(lines.map((l) => l.edge))) {
    const { k, sign } = EDGES[edge];
    const level = lines.find((l) => l.edge === edge).points[0][k];
    const depth = (p) => sign * (p[k] - level);
    points = points.flatMap((p, i) => {
      const q = points[(i + 1) % points.length];
      const kept = depth(p) >= 0 ? [p] : [];
      if (depth(p) >= 0 === depth(q) >= 0) return kept;
      const t = depth(p) / (depth(p) - depth(q));
      return [...kept, [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]];
    });
  }
  return points;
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
  if (a.component.group === 'ground') return false;
  const [p, q] = [boxOf(a), boxOf(b)];
  const overlap = [0, 1].map((k) => Math.min(p[k + 2], q[k + 2]) - Math.max(p[k], q[k]));
  return Math.min(...overlap) > -2 && Math.min(...overlap) < 2 && Math.max(...overlap) > 100;
}

/** Break a text over lines of at most `width` on paper. */
export function wrap(text, height, width) {
  const lines = [''];
  for (const word of text.split(' ')) {
    const next = lines.at(-1) ? `${lines.at(-1)} ${word}` : word;
    if (lines.at(-1) && textWidth(next, height) > width) lines.push(word); else lines[lines.length - 1] = next;
  }
  return lines;
}

const turnOf = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
const crossing = ([a, b], [c, d]) => turnOf(a, b, c) * turnOf(a, b, d) < 0 && turnOf(c, d, a) * turnOf(c, d, b) < 0;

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
    for (const { at, thickness } of layers) {
      const last = spans.at(-1);
      if (last && last.thin && !room(thickness)) last.thickness += thickness; else spans.push({ at, thickness, thin: !room(thickness) });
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
  return boxes.map((b) => {
    const value = Math.round(height(b) - height(datum)) / 1000;
    const name = say(b.level.names, language);
    const text = b === datum ? `${name} = 0` : `${value ? (value < 0 ? '\u2212' : '+') : '\u00b1'}${Math.abs(value).toFixed(3).replace('.', DECIMAL[language])}  ${name}`;
    const { box } = b;
    return { component: b.level.component, datum: b === datum, y: height(b), value, text, side: b.level.side ?? (box[0] - detail.frame[0] > detail.frame[2] - box[2] ? 'right' : 'left') };
  });
}

/** Where the paper lies around the detail: the smallest sheet that holds it with its notes and dimensions. */
export function paperOf(detail, parts) {
  const s = detail.scale;
  const [x0, y0, x1, y1] = detail.frame;
  const [w, h] = [(x1 - x0) / s, (y1 - y0) / s];
  const chains = chainsOf(detail, parts);
  const has = (edge) => chains.some((c) => c.edge === edge);
  const need = { left: GAP + COLUMN + (has('left') ? CHAIN.room : 3), right: GAP + COLUMN + (has('right') ? CHAIN.room : 3), top: has('top') ? 24 : 11, bottom: has('bottom') ? 21 : 11 };
  const [left, top, right, bottom] = MARGINS;
  for (const paper of PAPERS) {
    const [W, H] = [paper.width - left - right, paper.height - top - bottom];
    let place = null;
    if (need.left + w + need.right <= W && need.top + h + need.bottom + BLOCK_HEIGHT <= H) {
      place = [need.left + (W - need.left - w - need.right) / 2, BLOCK_HEIGHT + need.bottom + (H - BLOCK_HEIGHT - need.bottom - h - need.top) / 2];
    } else if (need.left + w + BREAK.over + 3 <= W - BLOCK.width && need.top + h + need.bottom <= H) {
      // A tall detail stands beside the title block.
      place = [Math.max(need.left, W - BLOCK.width - w - BREAK.over - 3), need.bottom + (H - need.bottom - h - need.top) / 2];
    }
    if (!place) continue;
    const frame = [x0 - place[0] * s, y0 - place[1] * s, x0 + (W - place[0]) * s, y0 + (H - place[1]) * s];
    const free = { left: place[0], right: W - place[0] - w };
    const column = Object.fromEntries(['left', 'right'].map((e) => [e, Math.min(WIDEST, free[e] - GAP - (has(e) ? CHAIN.room : 3))]));
    return {
      name: paper.name, width: paper.width, height: paper.height, chains, column,
      paper: [frame[0] - left * s, frame[1] - bottom * s, frame[2] + right * s, frame[3] + top * s],
      frame, block: [frame[2] - BLOCK.width * s, frame[1], frame[2], frame[1] + BLOCK_HEIGHT * s],
    };
  }
  throw new Error(`${detail.path}: does not fit a sheet at 1:${s}`);
}

const ring = ([x, y], r) => Array.from({ length: 12 }, (_, i) => [x + r * Math.cos((i * Math.PI) / 6), y + r * Math.sin((i * Math.PI) / 6)]);

/** Dimension chains and level marks, as lines and texts. `shown` leaves out levels of parts that do not show. */
export function measuresOf(detail, parts, shown = () => true, language = 'nl') {
  const s = detail.scale;
  const { chains, column } = paperOf(detail, parts);
  const lines = [];
  const texts = [];
  const height = TEXT.note * s;
  for (const { edge, k, stops, buildUp } of chains) {
    const { side } = EDGES[edge];
    const sign = -EDGES[edge].sign;
    const upright = k === 1;
    const place = (u, v) => (upright ? [v, u] : [u, v]);
    const total = stops.length > 2;
    [stops, ...(total ? [[stops[0], stops.at(-1)]] : [])].forEach((row, i) => {
      const at = upright ? detail.frame[side] + sign * (GAP + column[edge] + CHAIN.side[i]) * s : detail.frame[side] + sign * CHAIN.across[i] * s;
      lines.push({ kind: 'dimension', buildUp, points: [place(row[0] - CHAIN.tick * s, at), place(row.at(-1) + CHAIN.tick * s, at)] });
      for (const u of row) lines.push({ kind: 'dimension', points: [place(u, at - CHAIN.tick * s), place(u, at + CHAIN.tick * s)] }, { kind: 'dimension', points: ring(place(u, at), CHAIN.ring * s), closed: true });
      row.slice(1).forEach((b, j) => {
        const a = row[j];
        const text = String(Math.round((b - a) * 10) / 10).replace('.', DECIMAL[language]);
        const fits = textWidth(text, TEXT.note) + 1.2 <= (b - a) / s;
        // Upright text reads from the right. A number too wide for its stretch stands just outside the end of the chain.
        const wide = (textWidth(text, TEXT.note) / 2 + CHAIN.tick + 0.8) * s;
        const middle = fits ? (a + b) / 2 : j === 0 ? a - wide : j === row.length - 2 ? b + wide : (a + b) / 2;
        const off = fits || j === 0 || j === row.length - 2 ? 1.2 * s : (CHAIN.tick + 0.6) * s;
        texts.push({ kind: 'dimension', text, at: upright ? [at - off, middle] : [middle, at + off], height, align: 'middle', ...(upright ? { turned: true } : {}), buildUp });
      });
    });
  }
  const seen = new Set(parts.filter(shown).map((p) => p.component.id));
  const marks = [];
  for (const level of levelsOf(detail, parts, language).sort((a, b) => b.y - a.y)) {
    if (!level.datum && !seen.has(level.component)) continue;
    const { side, y, text } = level;
    const width = (textWidth(text, TEXT.note) + 6) * s;
    const from = side === 'left' ? detail.frame[0] - GAP * s - width : detail.frame[2] + GAP * s;
    const to = side === 'left' ? detail.frame[0] - 2 * s : from + width;
    const start = side === 'left' ? from : detail.frame[2] + 2 * s;
    const link = level.component;
    lines.push({ kind: level.datum ? 'datum' : 'level', link, points: [[level.datum && side === 'right' ? detail.frame[0] - 8 * s : start, y], [level.datum && side === 'left' ? detail.frame[2] + 8 * s : to, y]] });
    const tip = from + 2.6 * s;
    // Close below another mark, the sign and its text hang under the line.
    const under = marks.some((m) => m.side === side && y + 4.4 * s > m.box[1]) ? -1 : 1;
    const base = y + under * 2.9 * s;
    lines.push({ kind: 'level', link, points: [[tip - 1.7 * s, base], [tip + 1.7 * s, base], [tip, y]], closed: true }, { kind: 'level', link, points: [[tip, base], [tip + 1.7 * s, base], [tip, y]], closed: true, filled: true });
    texts.push({ kind: 'level', text, at: [from + 6 * s, under > 0 ? y + 1.1 * s : y - 1.1 * s - height], height, link });
    marks.push({ side, y, box: under > 0 ? [from, y - 0.8 * s, from + width, y + 4.4 * s] : [from, y - 4.4 * s, from + width, y + 0.8 * s], line: [[start, y], [to, y]] });
  }
  return { lines, texts, marks };
}

/**
 * One note per type of component that `shown` lets through, with a leader to a
 * point of that component. `textFor(part, count)` gives its lines; a note knows the
 * components it names, so a change of the component changes the note. `marked`
 * lets through the components whose level marks stand on the sheet.
 */
export function notesOf(detail, parts, shown, textFor, marked = shown) {
  const s = detail.scale;
  const { frame, block, column: width } = paperOf(detail, parts);
  const { marks } = measuresOf(detail, parts, marked);
  const visible = visiblePoints(detail, outlines(parts));
  const byType = new Map();
  for (const part of parts) if (shown(part)) byType.set(part.component.type, [...(byType.get(part.component.type) ?? []), part]);
  const gap = GAP * s;
  const column = { left: detail.frame[0] - gap, right: detail.frame[2] + gap };
  const notes = [];
  for (const same of byType.values()) {
    const points = same.flatMap((part) => (visible.get(part) ?? []).map((at) => ({ part, at })));
    if (!points.length) continue;
    const count = (part) => same.filter((o) => o === part || stacked(part, o)).length;
    const most = Math.max(...same.map(count));
    const lines = textFor(same[0], most).flatMap((line) => wrap(line, TEXT.note, Math.min(width.left, width.right)));
    // Only the stack itself is counted, so the leader goes there.
    const usable = points.filter((p) => count(p.part) === most);
    const pool = usable.length ? usable : points;
    const every = Math.max(1, Math.floor(pool.length / 90));
    const ys = pool.map((p) => p.at[1]);
    notes.push({
      components: same.map((p) => p.component.id), type: same[0].component.type, lines, points: pool.filter((_, i) => i % every === 0),
      reach: Math.max(...ys) - Math.min(...ys), near: Math.min(...pool.map((p) => p.at[0])) - detail.frame[0] - (detail.frame[2] - Math.max(...pool.map((p) => p.at[0]))), high: lines.length * LINE * s,
    });
  }
  // Each note on the nearer side, moved over when that side gets much fuller.
  const load = (side) => notes.filter((n) => n.side === side).reduce((sum, n) => sum + n.high, marks.filter((m) => m.side === side).length * LINE * s);
  for (const n of notes) n.side = n.near > 0 ? 'right' : 'left';
  for (;;) {
    const [full, other] = load('left') > load('right') ? ['left', 'right'] : ['right', 'left'];
    const movable = notes.filter((n) => n.side === full).sort((a, b) => Math.abs(a.near) - Math.abs(b.near))[0];
    if (!movable || load(full) - load(other) <= 2 * movable.high + LINE * s) break;
    movable.side = other;
  }
  const top = frame[3] - 6 * s;
  for (const side of ['left', 'right']) {
    const placed = [];
    const fixed = marks.filter((m) => m.side === side);
    // Beside the title block the notes run on, down to the room for a legend.
    const floor = side === 'left' && column.left < block[0] ? frame[1] + 24 * s : block[3] + 5 * s;
    const sign = side === 'left' ? 1 : -1;
    const start = column[side] + sign * 1.5 * s;
    const own = notes.filter((n) => n.side === side).sort((a, b) => a.reach - b.reach);
    for (const n of own) {
      let best = null;
      for (let y = floor + n.high / 2; y <= top - n.high / 2; y += s) {
        if (placed.some((o) => Math.abs(o.at[1] - y) < (o.high + n.high) / 2 + 1.6 * s)) continue;
        if (fixed.some((m) => y + n.high / 2 + s > m.box[1] && y - n.high / 2 - s < m.box[3])) continue;
        const knee = [start + sign * 4 * s, y];
        for (const p of n.points) {
          const [dx, dy] = [Math.abs(p.at[0] - knee[0]), Math.abs(p.at[1] - y)];
          let cost = dy + 0.18 * dx + (dy > dx ? 2 * (dy - dx) : 0);
          if (best && cost >= best.cost) continue;
          cost += 60 * s * placed.filter((o) => crossing([knee, p.at], [o.leader[1], o.leader[2]]) || (Math.abs(o.leader[2][1] - p.at[1]) < 0.5 * s && Math.abs(o.leader[1][1] - y) < s)).length;
          cost += 12 * s * fixed.filter((m) => crossing([knee, p.at], m.line)).length;
          if (!best || cost < best.cost) best = { cost, at: [column[side], y], leader: [[start, y], knee, p.at], component: p.part.component.id };
        }
      }
      if (!best) throw new Error(`${detail.path}: no room for the note ${n.lines.join(' ')}`);
      Object.assign(n, best);
      placed.push(n);
    }
    // Two leaders that cross trade places, and so do two whose order differs from that of their parts.
    const move = (n, y) => { n.at = [n.at[0], y]; n.leader = [[n.leader[0][0], y], [n.leader[1][0], y], n.leader[2]]; };
    for (let again = true, turn = 0; again && turn < 50; turn += 1) {
      again = false;
      for (const n of placed) for (const o of placed) {
        if (n === o || n.high !== o.high) continue;
        const crossed = () => crossing(n.leader.slice(1), o.leader.slice(1));
        const [y, v] = [n.at[1], o.at[1]];
        const was = crossed();
        if (!was && !(y > v && n.leader[2][1] < o.leader[2][1])) continue;
        move(n, v); move(o, y);
        if (!was && crossed()) { move(n, y); move(o, v); continue; }
        again = true;
      }
    }
  }
  return notes.map(({ component, components, type, lines, side, at, leader, high }) => ({ component, components, type, lines, side, at, leader, height: TEXT.note * s, line: LINE * s, high }));
}

/** The frame and title block, as lines and texts. `words` gives captions and values. */
export function frameOf(detail, parts, words) {
  const s = detail.scale;
  const { name, width, height, paper, frame, block } = paperOf(detail, parts);
  const [x0, , x1, y1] = block;
  const lines = [[[x0, block[1]], [x0, y1]], [[x0, y1], [x1, y1]]];
  const texts = [];
  const rows = [
    [[1, null]],
    [[4, words.title, TEXT.title], [1, words.number, TEXT.title]],
    [[2, words.view], [1, words.discipline], [1, words.phase], [1, words.licence]],
    [[1, words.scale], [1, [words.format, name]], [1, words.date], [1, words.version], [1, words.status]],
  ];
  let top = y1;
  let logo = null;
  rows.forEach((cells, r) => {
    const tall = BLOCK.rows[r] * s;
    if (r) lines.push([[x0, top], [x1, top]]);
    const total = cells.reduce((sum, [share]) => sum + share, 0);
    let left = x0;
    cells.forEach(([share, value, size = TEXT.field], i) => {
      const w = ((x1 - x0) * share) / total;
      if (i) lines.push([[left, top], [left, top - tall]]);
      if (!value) {
        logo = [left + 2 * s, top - tall + 1.5 * s, left + 11.6 * s, top - 1.5 * s];
        texts.push({ text: words.office, at: [left + 14 * s, top - tall / 2 - 1.7 * s], height: 3.5 * s, bold: true });
        texts.push({ text: words.site, at: [x1 - 2 * s, top - tall / 2 - 1.2 * s], height: TEXT.field * s, align: 'end' });
      } else {
        const fit = Math.min(size, (w / s - 4) / (value[1].length * 0.76));
        texts.push({ text: value[0], at: [left + 2 * s, top - 3.1 * s], height: TEXT.small * s, muted: true });
        texts.push({ text: value[1], at: [left + 2 * s, top - tall + 1.9 * s], height: fit * s, bold: size === TEXT.title });
      }
      left += w;
    });
    top -= tall;
  });
  return { name, width, height, paper, frame, block, lines, texts, logo };
}

const WORDS = {
  nl: { title: 'onderwerp', number: 'bladnummer', view: 'aanzicht', discipline: ['discipline', 'Bouwkunde'], phase: ['fase', 'TO'], licence: 'licentie', scale: 'schaal', format: 'formaat', date: 'datum', version: 'versie', status: 'status', proof: 'proef' },
  en: { title: 'title', number: 'sheet', view: 'view', discipline: ['discipline', 'Architecture'], phase: ['phase', 'TO'], licence: 'licence', scale: 'scale', format: 'format', date: 'date', version: 'version', status: 'status', proof: 'trial' },
};
const say = (list, language) => list.find((n) => n.language === language)?.text ?? list[0].text;

/** What the title block of a detail says; `view` is the name of what is shown. */
export function wordsOf(detail, view, language = 'nl') {
  const w = WORDS[language];
  return {
    office: 'OpenAEC Foundation', site: 'open-aec.com',
    title: [w.title, say(detail.names, language)], number: [w.number, detail.number], view: [w.view, view],
    licence: [w.licence, detail.license.replace(/^CC-BY-(.*)$/, 'CC BY $1')], scale: [w.scale, `1:${detail.scale}`], format: w.format, discipline: w.discipline, phase: w.phase,
    date: [w.date, detail.date.split('-').reverse().join('-')], version: [w.version, detail.version], status: [w.status, w[detail.status] ?? detail.status],
  };
}
