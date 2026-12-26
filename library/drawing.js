// 2D drawing as SVG: the shape, centre lines for a profile, and the overall sizes.
import { flatten } from './core/geometry.js';
import { familiesFor, linesOver } from './core/hatch.js';
import { drawingOf, viewOf } from './core/views.js';
import { locale } from './i18n.js';

// Sections are drawn for a scale of 1:10; a hatch is given in millimetres on paper.
const HATCH_SCALE = 10;
let clips = 0;

const NS = 'http://www.w3.org/2000/svg';
const make = (name, attributes, text) => {
  const element = document.createElementNS(NS, name);
  for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
  if (text !== undefined) element.textContent = text;
  return element;
};
const size = new Intl.NumberFormat(locale, { maximumFractionDigits: 1, useGrouping: false });

/** SVG path of a loop with real arcs; y points down on screen. */
function pathOf(outline, open = false) {
  const [x0, y0] = outline[0];
  return `M${x0},${-y0}${(open ? outline.slice(0, -1) : outline).map(([x1, y1, bulge = 0], i) => {
    const [x2, y2] = outline[(i + 1) % outline.length];
    if (!bulge) return `L${x2},${-y2}`;
    const radius = Math.hypot(x2 - x1, y2 - y1) / (2 * Math.sin(2 * Math.atan(Math.abs(bulge))));
    return `A${radius},${radius} 0 ${Math.abs(bulge) > 1 ? 1 : 0} ${bulge > 0 ? 0 : 1} ${x2},${-y2}`;
  }).join('')}${open ? '' : 'Z'}`;
}

/** Centre of gravity of loops; holes run the other way and count negative. */
function centroidOf(loops) {
  let [area, cx, cy] = [0, 0, 0];
  for (const loop of loops) {
    const points = flatten(loop, 48);
    points.forEach(([x1, y1], i) => {
      const [x2, y2] = points[(i + 1) % points.length];
      const cross = x1 * y2 - x2 * y1;
      area += cross / 2;
      cx += ((x1 + x2) * cross) / 6;
      cy += ((y1 + y2) * cross) / 6;
    });
  }
  return [cx / area, cy / area];
}

// Bounds over the arcs as well, not only over the corner points: a circle is
// stored as two points with arcs between them.
function bounds(lines) {
  const points = lines.flatMap((l) => flatten(l.outline, 24));
  return points.reduce((b, [x, y]) => ({ x0: Math.min(b.x0, x), x1: Math.max(b.x1, x), y0: Math.min(b.y0, y), y1: Math.max(b.y1, y) }), { x0: Infinity, x1: -Infinity, y0: Infinity, y1: -Infinity });
}

/**
 * A long, slender part drawn shorter: the stretch where nothing changes is left
 * out between two break lines. Returns the lines, where the break is and how much
 * length it hides, so that a size can still give the real length.
 */
function shortened(lines) {
  const side = lines.filter((l) => l.view === 'side' && l.layer !== 'axis');
  if (!side.length) return { lines };
  const box = bounds(side);
  const spans = [box.x1 - box.x0, box.y1 - box.y0];
  const i = spans[0] > spans[1] ? 0 : 1;
  const cross = Math.max(spans[1 - i], spans[i] / 60);
  if (spans[i] < 6 * cross) return { lines };
  const from = i ? lines.filter((l) => l.layer !== 'axis') : side;
  const stops = [...new Set(from.flatMap((l) => l.outline.map((p) => p[i])))].sort((a, b) => a - b);
  const gap = stops.slice(1).map((b, k) => [stops[k], b]).sort((a, b) => (b[1] - b[0]) - (a[1] - a[0]))[0];
  const free = gap[1] - gap[0];
  const hidden = Math.min(spans[i] - 5 * cross, free - 1.5 * cross);
  if (hidden < spans[i] * 0.15) return { lines };
  const middle = (gap[0] + gap[1]) / 2;
  const moved = lines.map((l) => (i === 0 && l.view !== 'side' ? l : { ...l, outline: l.outline.map((p) => p.map((v, k) => (k === i && v > middle ? v - hidden : v))) }));
  return { lines: moved, hidden, i, at: middle - hidden / 2 };
}

/** A drawing of a component: its own section, or with `view` one of the views of its model. */
export function drawing({ solids, profiles = [] }, { view, dimensions = true, label = '', axes = true, style = {} } = {}) {
  const seen = view ? viewOf(solids, view) : null;
  const { lines, hidden = 0, i: along, at } = seen ?? (solids.some((s) => s.screw) ? { lines: drawingOf(solids, profiles) } : shortened(drawingOf(solids, profiles)));
  const all = bounds(lines);
  // Sizes go on the side view of an embedded part, or on the front view of a frame.
  const front = seen ? lines.filter((l) => l.layer !== 'axis') : lines.some((l) => l.view === 'front') ? lines.filter((l) => l.view === 'front' && l.layer !== 'axis') : lines.some((l) => l.view === 'side') ? lines.filter((l) => l.view === 'side' && l.layer !== 'axis') : lines.filter((l) => l.layer === 'elevation' && !l.open);
  const main = bounds(front.length ? front : lines);
  const scale = Math.max(all.x1 - all.x0, all.y1 - all.y0);
  const profile = !seen && profiles.length > 0 && !solids.length;
  const side = dimensions ? scale * 0.16 : scale * 0.03;
  const edge = dimensions && profile ? scale * 0.1 : scale * 0.03;
  const svg = make('svg', {
    viewBox: [all.x0 - side, -all.y1 - side, all.x1 - all.x0 + side + edge, all.y1 - all.y0 + side + edge].join(' '),
    ...(label ? { role: 'img', 'aria-label': label } : { 'aria-hidden': 'true' }),
  });
  if (seen) {
    // The faces as one flat area, with their lines over it.
    for (const [kind, clear] of [['elevation', false], ['demolished', false], ['glass', true]]) {
      const d = seen.faces.filter((f) => f.clear === clear && Boolean(f.demolished) === (kind === 'demolished')).map(({ outline }) => `M${outline.map(([x, y]) => `${x},${-y}`).join('L')}Z`).join('');
      if (d) svg.append(make('path', { class: `${kind} face`, d }));
    }
  }
  // Glass first, so the edges of the frame stay whole. Loops of one profile
  // form one shape, so a hole stays open.
  const groups = new Map();
  for (const line of [...lines].sort((a, b) => (b.layer === 'glass') - (a.layer === 'glass'))) {
    const key = line.group ?? Symbol('line');
    groups.set(key, [...(groups.get(key) ?? []), line]);
  }
  // Only parts that touch need a light edge between them; on a thin lone part it would eat the steel.
  const lone = groups.size === 1;
  // The colour of the material, under its hatch.
  const rgb = (value) => value && `rgb(${value.map((c) => Math.round(c * 255)).join(',')})`;
  const colour = (line) => (['section', 'insulation'].includes(line.layer) && !style.solid && !line.solid ? rgb(line.fill ?? style.fill) : undefined);
  for (const group of groups.values()) {
    const { layer } = group[0];
    if (layer === 'axis') continue;
    svg.append(make('path', {
      class: (style.solid || group[0].solid) && layer === 'section' && !group[0].open ? `section solid${lone || group[0].solid ? ' lone' : ''}` : layer,
      ...(group[0].open ? { style: 'fill:none' } : colour(group[0]) ? { style: `fill:${colour(group[0])}` } : {}),
      'fill-rule': 'evenodd',
      'vector-effect': 'non-scaling-stroke',
      'stroke-width': layer === 'section' ? 1.4 : 1,
      d: group.map(({ outline, open }) => pathOf(outline, open)).join(''),
    }));
  }
  // The hatch of a region: the lines of its standard, clipped to the region.
  for (const group of groups.values()) {
    const { open, layer } = group[0];
    const hatch = group[0].hatch === null ? undefined : group[0].hatch ?? (layer === 'section' ? style.hatch : undefined);
    if (!hatch || open || style.solid || group[0].solid) continue;
    clips += 1;
    const clip = make('clipPath', { id: `hatch-${clips}` });
    clip.append(make('path', { 'clip-rule': 'evenodd', d: group.map(({ outline }) => pathOf(outline)).join('') }));
    const lines = make('path', {
      class: 'hatch',
      'clip-path': `url(#hatch-${clips})`,
      'vector-effect': 'non-scaling-stroke',
      d: linesOver(familiesFor(hatch, bounds(group), HATCH_SCALE), bounds(group)).map(([[x1, y1], [x2, y2]]) => `M${x1},${-y1}L${x2},${-y2}`).join(''),
    });
    svg.append(clip, lines);
  }
  if (hidden) {
    // Two break lines across each view that is shortened, with nothing between them.
    const wide = scale * 0.012;
    for (const view of along ? ['side', 'face'] : ['side']) {
      const box = bounds(lines.filter((l) => l.view === view && l.layer !== 'axis'));
      const [a, b] = along ? [box.x0, box.x1] : [box.y0, box.y1];
      const past = Math.max((b - a) * 0.18, wide);
      const [low, high, mid] = [a - past, b + past, (a + b) / 2];
      const jag = (offset) => [[low, 0], [mid - past / 2, 0], [mid - past / 6, wide], [mid + past / 6, -wide], [mid + past / 2, 0], [high, 0]].map(([v, u]) => (along ? [v, -(at + offset + u)] : [at + offset + u, -v]));
      const [one, two] = [jag(-wide), jag(wide)];
      const d = (points) => `M${points.map((p) => p.join(',')).join('L')}`;
      svg.append(make('path', { class: 'gap', d: `${d([...one, ...[...two].reverse()])}Z` }));
      for (const edge of [one, two]) svg.append(make('path', { class: 'break', 'vector-effect': 'non-scaling-stroke', d: d(edge) }));
    }
  }
  for (const { layer, outline } of lines) {
    if (layer === 'axis') svg.append(make('path', { class: 'axis', 'vector-effect': 'non-scaling-stroke', d: pathOf(outline, true) }));
  }
  const line = (kind, x1, y1, x2, y2) => svg.append(make('line', { class: kind, 'vector-effect': 'non-scaling-stroke', x1, y1, x2, y2 }));
  if (profile && axes) {
    // Centre lines through the centre of gravity, a little past the edges.
    const over = scale * 0.06;
    // Of the whole section: a built-up section has more than one part.
    const [cx, cy] = centroidOf(profiles.filter((p) => !p.open).flatMap((p) => p.loops));
    line('axis', all.x0 - over, -cy, all.x1 + over, -cy);
    line('axis', cx, -all.y1 - over, cx, -all.y0 + over);
  }
  if (!dimensions) return svg;
  const [gap, tick, font, reach] = [scale * 0.07, scale * 0.012, scale * 0.04, scale * 0.015];
  const top = -main.y1 - gap;
  for (const x of [main.x0, main.x1]) line('extension', x, -main.y1 - reach, x, top - reach);
  line('dimension', main.x0, top, main.x1, top);
  for (const x of [main.x0, main.x1]) line('dimension', x - tick, top + tick, x + tick, top - tick);
  svg.append(make('text', { x: (main.x0 + main.x1) / 2, y: top - tick * 1.6, 'font-size': font }, size.format(main.x1 - main.x0 + (along === 0 ? hidden : 0))));
  // Beside a front view the height goes on the outside, not between the views.
  const from = lines.some((l) => l.view === 'face') ? all.x0 : main.x0;
  const left = from - gap;
  for (const y of [-main.y0, -main.y1]) line('extension', from - reach, y, left - reach, y);
  line('dimension', left, -main.y1, left, -main.y0);
  for (const y of [-main.y0, -main.y1]) line('dimension', left - tick, y + tick, left + tick, y - tick);
  const middle = -(main.y0 + main.y1) / 2;
  const x = left - tick * 1.6;
  svg.append(make('text', { x, y: middle, 'font-size': font, transform: `rotate(-90 ${x} ${middle})` }, size.format(main.y1 - main.y0 + (along === 1 ? hidden : 0))));
  return svg;
}
