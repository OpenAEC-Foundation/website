// The sheet of a detail: break lines where it is cut off, notes with a leader to
// the component they name, and the drawing frame with its title block. All of it
// follows from the detail and its components; nothing is placed by hand.
// Positions are in drawing units (mm, y up); sizes on paper are times the scale.
import { flatten } from './geometry.js';
import { inside } from './heat.js';

/** Paper of the OpenAEC house style: A3 across, 20 mm at the binding edge and 10 mm elsewhere. */
export const PAPER = { name: 'A3', width: 420, height: 297, margins: [20, 10, 10, 10] };
/** Heights of capitals on paper, from the text styles of the drawing standard. */
export const TEXT = { note: 3.5, small: 1.8, field: 2.5, title: 5 };
const LINE = 5.6;
const BLOCK = { width: 180, rows: [14, 12, 9, 9] };
const BLOCK_HEIGHT = BLOCK.rows.reduce((a, b) => a + b);
/** Break lines: distance from the edge, how far they run on, and the size of the zigzag. */
const BREAK = { inset: 4, over: 3, amplitude: 2.6, half: 2.4 };
const JOIN = 80;

const EDGES = { left: { k: 0, side: 0, sign: 1 }, right: { k: 0, side: 2, sign: -1 }, bottom: { k: 1, side: 1, sign: 1 }, top: { k: 1, side: 3, sign: -1 } };
export const isEdge = (edge) => edge in EDGES;

/** Room a text takes: capitals of `height`, in the width of an average letter. */
export const textWidth = (text, height) => text.length * height * 0.76;

const outlines = (parts) => parts.flatMap((part) => part.profiles.map((p) => {
  const loops = p.loops.map((l) => flatten(l, 12));
  const all = loops.flat();
  return { part, open: p.open, loops, box: [Math.min(...all.map((q) => q[0])), Math.min(...all.map((q) => q[1])), Math.max(...all.map((q) => q[0])), Math.max(...all.map((q) => q[1]))] };
}));

/** The break lines: one along every stretch of a cut edge where the detail runs on. */
export function breakLines(detail, parts) {
  const s = detail.scale;
  const { frame } = detail;
  const cut = new Set(detail.breaks ?? []);
  const lines = [];
  for (const edge of cut) {
    const { k, side, sign } = EDGES[edge];
    const at = frame[side];
    const along = 1 - k;
    const spans = [];
    for (const { open, loops } of outlines(parts)) {
      if (open) continue;
      for (const loop of loops) loop.forEach((p, i) => {
        const q = loop[(i + 1) % loop.length];
        if (Math.abs(p[k] - at) < 0.5 && Math.abs(q[k] - at) < 0.5 && Math.abs(p[along] - q[along]) > 0.5) spans.push([Math.min(p[along], q[along]), Math.max(p[along], q[along])]);
      });
    }
    spans.sort((a, b) => a[0] - b[0]);
    const joined = [];
    for (const [a, b] of spans) { const last = joined.at(-1); if (last && a - last[1] <= JOIN) last[1] = Math.max(last[1], b); else joined.push([a, b]); }
    const [low, high] = k === 0 ? ['bottom', 'top'] : ['left', 'right'];
    for (const [a, b] of joined) {
      // Two cut edges that meet share a corner; elsewhere the line runs on past the detail.
      const from = cut.has(low) && a - frame[along] < 1 ? frame[along] + BREAK.inset * s : a - BREAK.over * s;
      const to = cut.has(high) && frame[along + 2] - b < 1 ? frame[along + 2] - BREAK.inset * s : b + BREAK.over * s;
      const size = Math.min(1, (b - a) / (8 * s));
      const [middle, half, amplitude] = [(a + b) / 2, BREAK.half * s * size, BREAK.amplitude * s * size];
      const base = at + sign * BREAK.inset * s;
      const place = (u, v) => (k === 0 ? [v, u] : [u, v]);
      const points = [[from, base], [middle - half, base], [middle - half / 2, base + amplitude], [middle + half / 2, base - amplitude], [middle + half, base], [to, base]].map(([u, v]) => place(u, v));
      // What lies beyond the line, to be left out of the drawing.
      const out = at - sign * 2 * s;
      const [u0, u1] = [Math.min(from, a - s), Math.max(to, b + s)];
      const beyond = [place(u0, out), place(u0, base), ...points.slice(1, -1), place(u1, base), place(u1, out)];
      lines.push({ edge, span: [a, b], points, beyond });
    }
  }
  return lines;
}

/** A closed outline cut off along the break lines, so that it ends in their zigzag. */
export function cutOff(loop, lines) {
  let points = flatten(loop, 12).map(([x, y]) => [x, y]);
  for (const { edge, points: line } of lines) {
    const { k, sign } = EDGES[edge];
    const along = 1 - k;
    const level = (u) => {
      for (let i = 1; i < line.length; i += 1) if (u <= line[i][along]) { const [a, b] = [line[i - 1], line[i]]; return u <= a[along] ? a[k] : a[k] + ((b[k] - a[k]) * (u - a[along])) / (b[along] - a[along]); }
      return line.at(-1)[k];
    };
    const depth = (p) => sign * (p[k] - level(p[along]));
    if (points.every((p) => depth(p) >= -1e-6) || points.every((p) => depth(p) <= 1e-6)) {
      if (points.every((p) => depth(p) <= 1e-6)) return [];
      continue;
    }
    const made = [];
    points.forEach((p, i) => {
      const q = points[(i + 1) % points.length];
      if (depth(p) >= 0) made.push({ p, edge: false });
      if (depth(p) >= 0 !== depth(q) >= 0) {
        let [a, b] = [0, 1];
        const at = (t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
        const first = depth(p) >= 0;
        for (let n = 0; n < 40; n += 1) { const m = (a + b) / 2; if (depth(at(m)) >= 0 === first) a = m; else b = m; }
        made.push({ p: at((a + b) / 2), edge: true, out: first });
      }
    });
    // Between leaving and coming back the outline follows the break line.
    points = made.flatMap(({ p, edge: onLine, out }, i) => {
      const next = made[(i + 1) % made.length];
      if (!onLine || !out || !next.edge) return [p];
      const [u, v] = [p[along], next.p[along]];
      const between = line.filter((c) => c[along] > Math.min(u, v) + 1e-6 && c[along] < Math.max(u, v) - 1e-6);
      return [p, ...(u < v ? between : between.reverse())];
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

/** Where the paper lies around the detail: the frame, and the box of the title block. */
export function paperOf(detail) {
  const s = detail.scale;
  const [x0, y0, x1, y1] = detail.frame;
  const [left, top, right, bottom] = PAPER.margins;
  const room = { x: (PAPER.width - left - right) / 2, y: (PAPER.height - top - bottom - BLOCK_HEIGHT) / 2 };
  const middle = [(x0 + x1) / 2, (y0 + y1) / 2];
  const frame = [middle[0] - room.x * s, middle[1] - (room.y + BLOCK_HEIGHT) * s, middle[0] + room.x * s, middle[1] + room.y * s];
  return {
    paper: [frame[0] - left * s, frame[1] - bottom * s, frame[2] + right * s, frame[3] + top * s],
    frame, block: [frame[2] - BLOCK.width * s, frame[1], frame[2], frame[1] + BLOCK_HEIGHT * s],
  };
}

/**
 * One note per type of component that `shown` lets through, with a leader to a
 * point of that component. `textFor(part, count)` gives its lines; a note knows the
 * components it names, so a change of the component changes the note.
 */
export function notesOf(detail, parts, shown, textFor) {
  const s = detail.scale;
  const { frame, block } = paperOf(detail);
  const visible = visiblePoints(detail, outlines(parts));
  const byType = new Map();
  for (const part of parts) if (shown(part)) byType.set(part.component.type, [...(byType.get(part.component.type) ?? []), part]);
  const gap = 12 * s;
  const column = { left: detail.frame[0] - gap, right: detail.frame[2] + gap };
  const width = (column.left - frame[0]) / s - 5;
  const notes = [];
  for (const same of byType.values()) {
    const points = same.flatMap((part) => (visible.get(part) ?? []).map((at) => ({ part, at })));
    if (!points.length) continue;
    const count = (part) => same.filter((o) => o === part || stacked(part, o)).length;
    const most = Math.max(...same.map(count));
    const lines = textFor(same[0], most).flatMap((line) => wrap(line, TEXT.note, width));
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
  const load = (side) => notes.filter((n) => n.side === side).reduce((sum, n) => sum + n.high, 0);
  for (const n of notes) n.side = n.near > 0 ? 'right' : 'left';
  for (;;) {
    const [full, other] = load('left') > load('right') ? ['left', 'right'] : ['right', 'left'];
    const movable = notes.filter((n) => n.side === full).sort((a, b) => Math.abs(a.near) - Math.abs(b.near))[0];
    if (!movable || load(full) - load(other) <= 2 * movable.high + LINE * s) break;
    movable.side = other;
  }
  const floor = block[3] + 5 * s;
  const top = frame[3] - 6 * s;
  for (const side of ['left', 'right']) {
    const placed = [];
    const sign = side === 'left' ? 1 : -1;
    const start = column[side] + sign * 1.5 * s;
    const own = notes.filter((n) => n.side === side).sort((a, b) => a.reach - b.reach);
    for (const n of own) {
      let best = null;
      for (let y = floor + n.high / 2; y <= top - n.high / 2; y += s) {
        if (placed.some((o) => Math.abs(o.at[1] - y) < (o.high + n.high) / 2 + 1.6 * s)) continue;
        const knee = [start + sign * 4 * s, y];
        for (const p of n.points) {
          const [dx, dy] = [Math.abs(p.at[0] - knee[0]), Math.abs(p.at[1] - y)];
          let cost = dy + 0.18 * dx + (dy > dx ? 2 * (dy - dx) : 0);
          if (best && cost >= best.cost) continue;
          cost += 60 * s * placed.filter((o) => crossing([knee, p.at], [o.leader[1], o.leader[2]]) || (Math.abs(o.leader[2][1] - p.at[1]) < 0.5 * s && Math.abs(o.leader[1][1] - y) < s)).length;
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
export function frameOf(detail, words) {
  const s = detail.scale;
  const { paper, frame, block } = paperOf(detail);
  const [x0, , x1, y1] = block;
  const lines = [[[x0, block[1]], [x0, y1]], [[x0, y1], [x1, y1]]];
  const texts = [];
  const rows = [
    [[1, null]],
    [[4, words.title, TEXT.title], [1, words.number, TEXT.title]],
    [[4, words.view], [1, words.licence]],
    [[1, words.scale], [1, words.format], [1, words.date], [1, words.version], [1, words.status]],
  ];
  let top = y1;
  let logo = null;
  rows.forEach((cells, r) => {
    const height = BLOCK.rows[r] * s;
    if (r) lines.push([[x0, top], [x1, top]]);
    const total = cells.reduce((sum, [share]) => sum + share, 0);
    let left = x0;
    cells.forEach(([share, value, size = TEXT.field], i) => {
      const w = ((x1 - x0) * share) / total;
      if (i) lines.push([[left, top], [left, top - height]]);
      if (!value) {
        logo = [left + 2 * s, top - height + 1.5 * s, left + 11.6 * s, top - 1.5 * s];
        texts.push({ text: words.office, at: [left + 14 * s, top - height / 2 - 1.7 * s], height: 3.5 * s, bold: true });
        texts.push({ text: words.site, at: [x1 - 2 * s, top - height / 2 - 1.2 * s], height: TEXT.field * s, align: 'end' });
      } else {
        const fit = Math.min(size, (w / s - 4) / (value[1].length * 0.76));
        texts.push({ text: value[0], at: [left + 2 * s, top - 3.1 * s], height: TEXT.small * s, muted: true });
        texts.push({ text: value[1], at: [left + 2 * s, top - height + 1.9 * s], height: fit * s, bold: size === TEXT.title });
      }
      left += w;
    });
    top -= height;
  });
  return { paper, frame, block, lines, texts, logo };
}

const WORDS = {
  nl: { title: 'onderwerp', number: 'bladnummer', view: 'aanzicht', licence: 'licentie', scale: 'schaal', format: 'formaat', date: 'datum', version: 'versie', status: 'status', proof: 'proef' },
  en: { title: 'title', number: 'sheet', view: 'view', licence: 'licence', scale: 'scale', format: 'format', date: 'date', version: 'version', status: 'status', proof: 'trial' },
};
const say = (list, language) => list.find((n) => n.language === language)?.text ?? list[0].text;

/** What the title block of a detail says; `view` is the name of what is shown. */
export function wordsOf(detail, view, language = 'nl') {
  const w = WORDS[language];
  return {
    office: 'OpenAEC Foundation', site: 'open-aec.com',
    title: [w.title, say(detail.names, language)], number: [w.number, detail.number], view: [w.view, view],
    licence: [w.licence, detail.license.replace(/^CC-BY-(.*)$/, 'CC BY $1')], scale: [w.scale, `1:${detail.scale}`], format: [w.format, PAPER.name],
    date: [w.date, detail.date.split('-').reverse().join('-')], version: [w.version, detail.version], status: [w.status, w[detail.status] ?? detail.status],
  };
}
