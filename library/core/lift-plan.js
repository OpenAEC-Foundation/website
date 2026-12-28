// A lift plan seen from above: a crane on a site, with the loads of its chart as circles
// round it, a place where the load is picked up and one where it is put down, and buildings.
// Places are in metres, x to the right and y up; angles in degrees, against the clock.
import { meshOf } from './geometry.js';
import { forModel, loadOf, valuesFor, withoutShapes } from './load-chart.js';

const rad = (d) => (d * Math.PI) / 180;
const deg = (r) => (r * 180) / Math.PI;
const between = (a) => ((((a + 180) % 360) + 360) % 360) - 180;
const round = (v, d = 3) => Math.round(v * 10 ** d) / 10 ** d;
export const distance = (a, b) => Math.hypot(b.x - a.x, b.y - a.y);
export const bearing = (a, b) => deg(Math.atan2(b.y - a.y, b.x - a.x));
/** What hangs on the hook: the load with the hook block and the lifting gear. */
export const hanging = (plan) => plan.load + plan.gear;

/** The column of the chart for a boom length in metres; a chart without lengths has one. */
export const columnAt = (chart, length) => (chart.lengthParameter ? chart.columns.find((c) => c.length === length) : chart.columns[0]);
/** The circles of the chart at one boom length: what may hang at each radius, at least `step` metres apart. */
export function ringsOf(chart, length, need = 0, step = 0) {
  const column = columnAt(chart, length);
  const rings = [];
  column.radii.forEach((radius, i) => {
    const last = i === column.radii.length - 1;
    if (rings.length && radius - rings.at(-1).radius < step && !last) return;
    if (last && rings.length && radius - rings.at(-1).radius < step) rings.pop();
    rings.push({ radius, load: column.loads[i], enough: column.loads[i] >= need });
  });
  return rings;
}
/** The nearest and the farthest radius where a load may hang at one boom length, or null. */
export function reachOf(chart, length, need) {
  const { radii, loads } = columnAt(chart, length);
  const first = loads.findIndex((v) => v >= need);
  if (first < 0) return null;
  let last = first;
  while (loads[last + 1] >= need) last += 1;
  return { from: radii[first], to: radii[last] };
}

const booms = new WeakMap();
/** The way the boom points in the drawing without slewing, in degrees: 180 for a crane that drives with its boom ahead. */
export function boomOf(family, type, resolve) {
  if (!booms.has(family)) {
    const hook = resolve(family, type.path).solids.filter((s) => s.id.startsWith('haakblok')).flatMap((s) => meshOf(s).points.map((p) => p[0]));
    booms.set(family, hook.length && hook.reduce((sum, x) => sum + x, 0) > 0 ? 0 : 180);
  }
  return booms.get(family);
}

/** The crane on its place: the values of its model with the hook above a point. Null when it cannot stand so. */
export function stance(family, type, plan, target, resolve) {
  const chart = family.loadChart;
  const radius = distance(plan.crane, target);
  const radiusAt = (values, angle) => resolve(withoutShapes(family), type.path, { ...forModel(family, values), [chart.angleParameter]: angle }).values[chart.radiusParameter] / 1000;
  const values = forModel(family, valuesFor(chart, plan.length, radius, radiusAt));
  values.s = round(between(bearing(plan.crane, target) - plan.turn - boomOf(family, type, resolve)), 2);
  if (chart.angleParameter) values.hk = 2000;
  try {
    const made = resolve(family, type.path, values);
    if (Math.abs(made.values[chart.radiusParameter] / 1000 - radius) > 0.05) return null;
    return { values, made, radius, head: headOf(made.values), jib: chart.angleParameter ? radius : Math.max(radius, (made.values.lg ?? 0) / 1000), angle: chart.angleParameter ? values[chart.angleParameter] : null };
  } catch { return null; }
}
/** The height of the boom head in metres, where the model gives it. */
export const headOf = (values) => (values.Hk !== undefined ? (values.Hk + values.hk) / 1000 : values.Hh !== undefined ? values.Hh / 1000 : null);
/** The radius that the counterweight sweeps, in metres. */
export const tailOf = (values) => values.Rb && values.Rb / 1000;
/** The feet of the crane, in metres from its middle: its outriggers, or the corners of its base. */
export function feetOf(made) {
  const pads = made.solids.filter((s) => /^stempel-\d+-voet$/.test(s.id)).map((s) => { const { points } = meshOf(s); const at = (i) => { const v = points.map((p) => p[i]); return (Math.min(...v) + Math.max(...v)) / 2000; }; return { x: at(0), y: at(1) }; });
  if (pads.length) return pads;
  const half = (made.values.bv ?? made.values.bs ?? 4000) / 2000;
  return [[1, 1], [-1, 1], [-1, -1], [1, -1]].map(([x, y]) => ({ x: x * half, y: y * half }));
}
/** From the drawing of the crane to the site. */
export const placed = (plan, { x, y }) => { const [c, s] = [Math.cos(rad(plan.turn)), Math.sin(rad(plan.turn))]; return { x: plan.crane.x + x * c - y * s, y: plan.crane.y + x * s + y * c }; };

// Areas: { x, y } is the middle, `wide` along its own x, `deep` along its own y.
const inside = (area, p) => { const [c, s] = [Math.cos(rad(area.turn ?? 0)), Math.sin(rad(area.turn ?? 0))]; const [dx, dy] = [p.x - area.x, p.y - area.y]; return { x: dx * c + dy * s, y: dy * c - dx * s }; };
export const cornersOf = (area) => { const [c, s] = [Math.cos(rad(area.turn ?? 0)), Math.sin(rad(area.turn ?? 0))]; return [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, k]) => { const [x, y] = [(i * area.wide) / 2, (k * area.deep) / 2]; return { x: area.x + x * c - y * s, y: area.y + x * s + y * c }; }); };
/** How far a point lies from an area; 0 inside it. */
export function gapTo(area, p) { const q = inside(area, p); return Math.hypot(Math.max(0, Math.abs(q.x) - area.wide / 2), Math.max(0, Math.abs(q.y) - area.deep / 2)); }
/** The part of the line from a to b over an area grown by `room`, as two fractions; null when it passes by. */
export function crossing(area, a, b, room = 0) {
  const [p, q] = [inside(area, a), inside(area, b)];
  let [low, high] = [0, 1];
  for (const [from, to, half] of [[p.x, q.x, area.wide / 2 + room], [p.y, q.y, area.deep / 2 + room]]) {
    const run = to - from;
    if (Math.abs(run) < 1e-9) { if (Math.abs(from) > half) return null; continue; }
    const [t0, t1] = [(-half - from) / run, (half - from) / run].sort((u, v) => u - v);
    [low, high] = [Math.max(low, t0), Math.min(high, t1)];
  }
  return low <= high ? [low, high] : null;
}

/** Whether two areas lie over each other: no side of either keeps them apart. */
export function overlap(a, b) {
  const [p, q] = [cornersOf(a), cornersOf(b)];
  return [a.turn ?? 0, (a.turn ?? 0) + 90, b.turn ?? 0, (b.turn ?? 0) + 90].every((angle) => {
    const along = (c) => c.x * Math.cos(rad(angle)) + c.y * Math.sin(rad(angle));
    const [u, v] = [p.map(along), q.map(along)];
    return Math.min(...u) < Math.max(...v) - 1e-9 && Math.min(...v) < Math.max(...u) - 1e-9;
  });
}
/** The load at a place; it keeps its direction on the way. */
const loadAt = (plan, at) => ({ ...at, wide: plan.wide, deep: plan.deep, turn: plan.loadTurn ?? 0 });

/** The way of the load: the crane slews at the radius where it picked up, the short way round, and then goes to the other radius. */
export function pathOf(plan) {
  const [from, to] = [bearing(plan.crane, plan.pick), bearing(plan.crane, plan.place)];
  let turn = between(to - from);
  if (plan.around) turn += turn > 0 ? -360 : 360;
  const [r0, r1] = [distance(plan.crane, plan.pick), distance(plan.crane, plan.place)];
  const steps = Math.max(2, Math.ceil(Math.abs(turn) / 2));
  const at = (angle, r) => ({ x: plan.crane.x + r * Math.cos(rad(angle)), y: plan.crane.y + r * Math.sin(rad(angle)) });
  return { turn, points: [...Array.from({ length: steps + 1 }, (_, i) => at(from + (turn * i) / steps, r0)), at(to, r1)] };
}

const BOOM_HALF = 0.8; // half the depth and half the width of a boom, with a little room; our own assumption
/** The least room between the boom and the top of a building while the hook hangs at `point`; null when it passes by. */
export function roomOver(building, crane, point, { head, angle }) {
  const cut = crossing(building, crane, point, BOOM_HALF);
  if (!cut || head === null) return null;
  const radius = distance(crane, point);
  const low = angle === null ? head : head - (1 - cut[0]) * radius * Math.tan(rad(angle));
  return low - BOOM_HALF - building.high;
}

/**
 * All checks of a plan. `stands` holds the stance above the place to pick up and the one to put down.
 * Each check: { kind, ok, place?, ...numbers }.
 */
export function checksOf(plan, chart, stands, feet, tail) {
  const need = hanging(plan);
  const checks = [];
  for (const place of ['pick', 'place']) {
    const stand = stands[place];
    const radius = distance(plan.crane, plan[place]);
    const load = stand ? loadOf(columnAt(chart, plan.length), radius) : null;
    checks.push({ kind: 'load', place, radius, load, need, use: load ? need / load : null, head: stand?.head ?? null, ok: load !== null && load >= need });
  }
  const path = pathOf(plan);
  const corners = feet.map((f) => placed(plan, f));
  for (const area of plan.areas) {
    if (area.kind === 'road') continue;
    if (area.kind === 'forbidden') {
      // Each step in pieces of at most half a metre, as the last one goes straight in or out.
      const hit = path.points.some((p, i) => { const from = path.points[i - 1] ?? p; const n = Math.max(1, Math.ceil(distance(from, p) * 2)); return Array.from({ length: n + 1 }, (_, k) => ({ x: from.x + ((p.x - from.x) * k) / n, y: from.y + ((p.y - from.y) * k) / n })).some((at) => overlap(area, loadAt(plan, at))); });
      checks.push({ kind: 'forbidden', name: area.name, ok: !hit });
      continue;
    }
    // Sampled over the whole slew, at both radii, as the boom is lowest at the larger one. A level jib reaches beyond its hook.
    const rooms = ['pick', 'place'].flatMap((k) => (stands[k] ? path.points.map((p) => { const [a, r] = [bearing(plan.crane, p), stands[k].jib]; return roomOver(area, plan.crane, { x: plan.crane.x + r * Math.cos(rad(a)), y: plan.crane.y + r * Math.sin(rad(a)) }, stands[k]); }) : [])).filter((v) => v !== null);
    if (rooms.length) checks.push({ kind: 'boom', name: area.name, room: Math.min(...rooms), ok: Math.min(...rooms) >= 0.5 });
    const under = corners.some((p) => gapTo(area, p) < 0.5) || gapTo(area, plan.crane) === 0 || corners.some((p, i) => crossing(area, p, corners[(i + 1) % corners.length]));
    if (under) checks.push({ kind: 'feet', name: area.name, ok: false });
    else if (tail) { const gap = gapTo(area, plan.crane) - tail; if (gap < 3) checks.push({ kind: 'tail', name: area.name, gap, ok: gap >= 0.5 }); }
  }
  return checks;
}

/** The shortest boom length that carries the load at both places, or null. */
export function lengthFor(plan, chart) {
  const need = hanging(plan);
  const both = [plan.pick, plan.place].map((p) => distance(plan.crane, p));
  return chart.columns.find((c) => both.every((r) => { const load = loadOf(c, r); return load !== null && load >= need; }))?.length ?? null;
}
/** Whether a chart holds a boom length that carries the load at both places. */
export const fits = (plan, chart) => { const need = hanging(plan); return chart.columns.some((c) => [plan.pick, plan.place].every((p) => { const load = loadOf(c, distance(plan.crane, p)); return load !== null && load >= need; })); };

// --- The drawing -------------------------------------------------------------------------------------
const INK = [42, 42, 50]; const GREY = [120, 116, 110]; const GREEN = [22, 120, 60]; const RED = [185, 28, 28]; const AMBER = [180, 83, 9];
export const LAYERS = { ground: 'Terrein', building: 'Gebouwen', crane: 'Kraan', rings: 'Lastcirkels', load: 'Last en hijsweg', text: 'Tekst' };
const num = (v, d, locale) => new Intl.NumberFormat(locale, { minimumFractionDigits: d, maximumFractionDigits: d }).format(v);

/**
 * The marks of the plan. Places are in metres on the site; `width`, `dash` and `height` are in
 * millimetres on paper. `scale` is 1 to that number.
 */
export function marksOf(plan, chart, { stands, feet, tail, drawn, checks, scale, locale = 'nl-NL', words = (t) => t }) {
  const marks = [];
  const mm = scale / 1000;
  const put = (layer, mark) => marks.push({ layer, colour: INK, width: 0.25, ...mark });
  const need = hanging(plan);
  const text = (layer, at, value, more = {}) => put(layer, { kind: 'text', at, text: value, height: 3, ...more });
  for (const area of plan.areas) {
    const points = cornersOf(area);
    const road = area.kind === 'road'; const no = area.kind === 'forbidden';
    put(road ? 'ground' : 'building', { kind: 'area', points, fill: road ? [226, 224, 220] : no ? [252, 226, 224] : [214, 210, 203], colour: no ? RED : INK, width: road ? 0.18 : 0.5, id: area.id, ...(no ? { dash: [3, 1.5] } : {}) });
    // In its upper left corner, where the load seldom comes.
    const [corner, across] = [points[3], points[2]]; const a = Math.atan2(across.y - corner.y, across.x - corner.x);
    const [inX, inY] = [2 * mm, 4.6 * mm];
    const spot = (row) => ({ x: corner.x + inX * Math.cos(a) + (inY + row * 4 * mm) * Math.sin(a), y: corner.y + inX * Math.sin(a) - (inY + row * 4 * mm) * Math.cos(a) });
    text('text', spot(0), area.name, { id: area.id, colour: no ? RED : INK, bold: !road });
    if (area.high && !road && !no) text('text', spot(1), `h = ${num(area.high, 1, locale)} m`, { id: area.id });
  }
  const reach = reachOf(chart, plan.length, need);
  // The loads stand along a steep line, as far as they can from the load and its lines.
  const busy = [plan.pick, plan.place].map((p) => bearing(plan.crane, p));
  const free = (a) => Math.min(...busy.map((b) => Math.abs(between(a - b))));
  const [ray] = [270, 260, 280, 250, 290, 240, 300, 90, 80, 100, 70, 110, 60, 120].sort((a, b) => Math.min(40, free(b)) - Math.min(40, free(a)));
  const rings = ringsOf(chart, plan.length, need, 9 * mm);
  const late = []; // over the crane and the load
  if (reach) put('rings', { kind: 'circle', at: plan.crane, radius: reach.to, fill: GREEN, tint: 0.07, colour: GREEN, width: 0.7 });
  for (const ring of rings) {
    if (!(reach && ring.radius === reach.to)) put('rings', { kind: 'circle', at: plan.crane, radius: ring.radius, colour: ring.enough ? GREEN : GREY, width: 0.18, ...(ring.enough ? {} : { dash: [2, 1.2] }) });
    { const a = rad(ray); late.push(() => text('rings', { x: plan.crane.x + ring.radius * Math.cos(a), y: plan.crane.y + ring.radius * Math.sin(a) }, `${num(ring.radius, ring.radius % 1 ? 1 : 0, locale)} m / ${num(ring.load, 1, locale)} t`, { align: 'middle', middle: true, height: 2.7, colour: ring.enough ? GREEN : GREY, bold: ring.enough })); }
  }
  if (tail) put('crane', { kind: 'circle', at: plan.crane, radius: tail, colour: AMBER, width: 0.35, dash: [4, 1.5, 0.6, 1.5] });
  if (drawn) {
    const path = (outline) => outline.map(([x, y]) => placed(plan, { x: x / 1000, y: y / 1000 }));
    put('crane', { kind: 'areas', loops: drawn.faces.map((f) => path(f.outline)), fill: [250, 214, 110], id: 'crane' });
    for (const line of drawn.lines) if (line.layer !== 'axis') put('crane', { kind: 'line', points: path(line.outline), width: 0.09, id: 'crane' });
  }
  for (const foot of feet) { const p = placed(plan, foot); put('crane', { kind: 'line', points: [{ x: p.x - 1.4 * mm, y: p.y }, { x: p.x + 1.4 * mm, y: p.y }], width: 0.3 }); put('crane', { kind: 'line', points: [{ x: p.x, y: p.y - 1.4 * mm }, { x: p.x, y: p.y + 1.4 * mm }], width: 0.3 }); }
  put('load', { kind: 'line', points: pathOf(plan).points, colour: AMBER, width: 0.6, dash: [3, 1.6] });
  for (const place of ['pick', 'place']) {
    const at = plan[place];
    const check = checks.find((c) => c.kind === 'load' && c.place === place);
    const colour = check.ok ? GREEN : RED;
    put('load', { kind: 'area', points: cornersOf(loadAt(plan, at)), fill: check.ok ? [205, 232, 212] : [250, 208, 204], colour, width: 0.5, id: place });
    put('load', { kind: 'line', points: [plan.crane, at], colour, width: 0.25, dash: [6, 1.5, 1, 1.5] });
    // Written away from the crane, so that the text stands free of the boom.
    const a = rad(bearing(plan.crane, at)); const own = a - rad(plan.loadTurn ?? 0); const off = Math.min(plan.wide / 2 / Math.max(1e-6, Math.abs(Math.cos(own))), plan.deep / 2 / Math.max(1e-6, Math.abs(Math.sin(own)))) + 3 * mm;
    const spot = { x: at.x + off * Math.cos(a), y: at.y + off * Math.sin(a) };
    const align = Math.cos(a) > 0.3 ? 'start' : Math.cos(a) < -0.3 ? 'end' : 'middle';
    const up = Math.sin(a) >= 0 ? 1 : 0;
    [words(place === 'pick' ? 'Oppakken' : 'Neerzetten'), `R = ${num(check.radius, 1, locale)} m`, check.load === null ? words('buiten de tabel') : `${num(need, 2, locale)} / ${num(check.load, 2, locale)} t = ${num(check.use * 100, 0, locale)}%`]
      .forEach((t, i) => text('load', { x: spot.x, y: spot.y + (up ? 2 - i : -i - 0.8) * 4 * mm }, t, { align, bold: i === 0, colour, height: 3.1 }));
  }
  for (const write of late) write();
  return marks;
}

/** The plan as an IFCX document with a drawing in IFCCAD: real size in millimetres, each kind on its own layer. */
export function planDocument(marks, { name, scale }) {
  const root = '/hijsplan/2d';
  const mm = (p) => [round(p.x * 1000), round(p.y * 1000)];
  const layers = Object.keys(LAYERS);
  const entities = [];
  const put = (mark, attributes, colour) => entities.push({ path: `${root}/e${entities.length + 1}`, attributes: { 'ifccad::entity': { layer: `${root}/layer/${layers.indexOf(mark.layer)}`, appearance: { color: { mode: 'Explicit', value: { rgb: colour ?? mark.colour } }, ...(mark.width ? { lineWeight: { mode: 'Explicit', value: mark.width } } : {}) } }, ...attributes } });
  const line = (vertices, closed, bulges) => ({ 'ifccad::geom::planarPolyline': { vertices, closed, ...(bulges ? { bulges } : {}) } });
  const solid = (loops) => ({ 'ifccad::hatch': { areaRule: 'normal', fill: { kind: 'solid' }, loops: loops.map((l) => ({ boundary: { kind: 'polyline', vertices: l.map(mm) } })) } });
  for (const mark of marks) {
    if (mark.kind === 'circle') { const [x, y] = mm(mark.at); const r = round(mark.radius * 1000); put(mark, line([[x + r, y], [x - r, y]], true, [1, 1])); }
    else if (mark.kind === 'line') put(mark, line(mark.points.map(mm), false));
    else if (mark.kind === 'area') { put(mark, solid([mark.points]), mark.fill); put(mark, line(mark.points.map(mm), true)); }
    else if (mark.kind === 'text') put(mark, { 'ifccad::geom::placement': { origin: [...mm(mark.at), 0], xAxis: [1, 0, 0], yAxis: [0, 1, 0] }, 'ifccad::mText': { style: `${root}/textStyle/1`, height: round(mark.height * 0.72 * scale), attachment: `${mark.middle ? 'middle' : 'bottom'}${{ start: 'Left', middle: 'Center', end: 'Right' }[mark.align ?? 'start']}`, content: [{ inlines: [{ kind: 'run', text: mark.text }] }] } });
  }
  return {
    header: { id: 'urn:openaec:lift-plan', ifcxVersion: 'ifcx_alpha', dataVersion: '1.0.0', author: '', timestamp: new Date(0).toISOString() },
    imports: ['urn:example:ifccad:0.1.0', 'urn:openaec:library:schema:0.1.0'].map((uri) => ({ uri })),
    schemas: {},
    data: [
      { path: '/hijsplan', children: { drawing: root }, attributes: { 'openaec::label': name } },
      {
        path: root,
        children: { model: `${root}/layout/1`, linePattern0: `${root}/linePattern/0`, textStyle1: `${root}/textStyle/1`, ...Object.fromEntries(layers.map((_, i) => [`layer${i}`, `${root}/layer/${i}`])) },
        attributes: { 'openaec::label': name, 'ifccad::drawing': { lengthUnit: 'mm', profileVersion: '0.1.0', nextBlockId: 1, nextEntityId: entities.length + 1, nextLayerId: layers.length, nextLayoutId: 2, nextLinePatternId: 1, nextModelWindowId: 1, nextSymbolSourceId: 1, nextTextStyleId: 2, nextUcsId: 1 } },
      },
      { path: `${root}/layout/1`, children: Object.fromEntries(entities.map((e, i) => [String(i), e.path])), attributes: { 'ifccad::layout': { kind: 'Model', tabIndex: 0 } } },
      { path: `${root}/linePattern/0`, attributes: { 'ifccad::linePattern': { name: 'Continuous', pattern: [] } } },
      { path: `${root}/textStyle/1`, attributes: { 'ifccad::textStyle': { name: 'Arial', font: { family: 'Arial' } } } },
      ...layers.map((key, i) => ({ path: `${root}/layer/${i}`, attributes: { 'ifccad::layer': { name: LAYERS[key], appearance: { color: { rgb: INK }, linePattern: `${root}/linePattern/0`, lineWeight: 0.25, opacity: 1 } } } })),
      ...entities,
    ],
  };
}
