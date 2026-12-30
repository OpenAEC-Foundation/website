// A building detail: a list of library components with their place. This module
// puts them together and works out build-ups, heat loss and fire data. Pure and
// dependency-free apart from its neighbours, so the checks and the page share it.
import { framesIn } from './thermal.js';
import { resolve } from './engine.js';
import { evaluate } from './formula.js';
import { flatten } from './geometry.js';
import { inside, solve, stillAir } from './heat.js';
import { isEdge } from './sheet.js';
import { HEAD, cutAt, partsOf, riseOf } from './tiles.js';

const FULL = 'openaec::detail';
export const familyPath = (typePath) => typePath.split('/types/')[0];
/** Every family a detail can ask for, whatever is chosen in it. */
export const familiesOf = ({ components, behind }) => [...new Set([...components, ...behind].flatMap((c) => [c.type, ...(c.variants ?? []).map((v) => v.typeBy)]).map(familyPath))];
const textOf = (list, language) => list?.find((n) => n.language === language)?.text;

/** The detail in a document, with the values its parameters have by default; `source` keeps all of its parts. */
export function readDetail(document) {
  const source = sourceOf(document);
  return { ...vary(source), source };
}

const valuesOf = ({ values = [] }) => Object.fromEntries(values.map((v) => [v.parameter, v.number ?? v.text ?? v.boolean]));

function sourceOf(document) {
  const root = document.data.find((n) => n.attributes?.[FULL]);
  if (!root) throw new Error('This document holds no detail');
  const a = root.attributes;
  const byPath = new Map(document.data.map((n) => [n.path, n]));
  return {
    path: root.path,
    documentId: document.header.id,
    date: document.header.timestamp.slice(0, 10),
    label: a['openaec::label'],
    names: a['openaec::library::names'],
    descriptions: a['openaec::library::descriptions'],
    provenance: a['openaec::library::provenance'],
    ...a[FULL],
    behind: Object.entries(root.children ?? {}).flatMap(([id, path]) => { const b = byPath.get(path)?.attributes?.['openaec::detail::behind']; return b ? [{ id, path, mirror: false, ...b, values: valuesOf(b) }] : []; }),
    components: Object.entries(root.children ?? {}).filter(([, path]) => !byPath.get(path)?.attributes?.['openaec::detail::behind']).map(([id, path]) => {
      const component = byPath.get(path)?.attributes?.['openaec::detail::component'];
      if (!component) throw new Error(`${path}: is not a component of the library`);
      return { id, path, position: [0, 0], rotation: 0, mirror: false, ...component, values: valuesOf(component) };
    }),
  };
}

/** The values of a detail as it stands in the library. */
export const defaultsOf = (detail) => Object.fromEntries((detail.parameters ?? []).map((p) => [p.name, p.default]));

/** The choices of a parameter that go with the values of the others: a product comes in its own sizes. */
export const offered = ({ choices }, scope) => choices.filter((c) => !c.when || evaluate(c.when, (name) => scope[name]) === true);

/** The ranges in which a parameter takes any number, with the values of the others; empty for one that only has choices. */
export const rangesOf = ({ range = [] }, scope) => range.filter((r) => !r.when || evaluate(r.when, (name) => scope[name]) === true);
/** The nearest value a parameter with a range takes. */
const nearest = (value, ranges) => ranges.map(({ min, max }) => Math.min(max, Math.max(min, value))).reduce((a, b) => (Math.abs(b - value) < Math.abs(a - value) ? b : a));

/** The values a detail gets: a size that the chosen product does not come in gives way to the nearest one it does. */
export function settled(detail, values = {}) {
  const scope = { ...defaultsOf(detail), ...values };
  for (const p of detail.parameters ?? []) {
    if (p.range) {
      if (!Number.isFinite(scope[p.name])) throw new Error(`${detail.path}: ${p.name} cannot be ${scope[p.name]}`);
      const ranges = rangesOf(p, scope);
      if (ranges.length) scope[p.name] = nearest(scope[p.name], ranges);
      continue;
    }
    if (!p.choices.some((c) => c.value === scope[p.name])) throw new Error(`${detail.path}: ${p.name} cannot be ${scope[p.name]}`);
    const open = offered(p, scope).map((c) => c.value);
    // A size that goes with another choice, such as the width of a beam that is not there, stays as it is.
    if (open.length && !open.includes(scope[p.name])) scope[p.name] = open.reduce((a, b) => (Math.abs(b - scope[p.name]) < Math.abs(a - scope[p.name]) ? b : a));
  }
  return scope;
}

/**
 * The detail with other values for its parameters: parts that a value switches
 * off are left out, and every size with a formula is worked out anew.
 */
export function vary({ source, ...given }, values = {}) {
  const detail = source ?? given;
  if (!detail.parameters?.length) return { ...detail, source: detail };
  const scope = settled(detail, values);
  const work = (text) => evaluate(text, (name) => scope[name]);
  const here = (item) => !item.when || work(item.when) === true;
  const set = (item) => {
    if (!item.formulas?.length && !item.typeBy) return item;
    const copy = structuredClone(item);
    for (const { at, expression } of item.formulas ?? []) {
      const keys = at.split('.');
      const last = keys.pop();
      const target = keys.reduce((o, k) => o?.[k], copy);
      if (!target || !(last in target)) throw new Error(`${item.path}: no ${at}`);
      target[last] = work(expression);
    }
    const typeBy = item.variants?.find((v) => work(v.when) === true)?.typeBy ?? item.typeBy;
    if (typeBy) copy.type = typeBy.replace(/\{([^}]+)\}/g, (_, text) => work(text));
    return copy;
  };
  const components = detail.components.filter(here).map(set);
  // The heat calculation can be bound to one of the choices.
  const cold = detail.heat?.when && !here(detail.heat);
  const there = new Set(components.map((c) => c.id));
  const own = set(detail);
  return {
    ...own, ...(cold ? { heat: undefined } : {}), source: detail, components, behind: detail.behind.filter(here).map(set),
    ...(own.levels ? { levels: own.levels.filter((l) => there.has(l.component) && here(l)) } : {}),
    ...(own.sizes ? { sizes: own.sizes.filter(here) } : {}),
  };
}

/** Parts drawn on top of a build-up that take no room in it, and that the heat calculation leaves out. */
const EXTRA = new Set(['foil', 'seal', 'rebar', 'pile', 'nib', 'core']);
const inBuildUp = (part) => !EXTRA.has(part.component.group);

/** Brick of 210 x 100 x 50 in a joint of 12.5: what repeats in a wall that is cut, upright or lying. */
const COURSE = { vertical: { brick: 50, joint: 12.5 }, horizontal: { brick: 210, joint: 10 } };
/** The bed below the first course on a foundation. */
const BED = 15;
/**
 * The mortar joints of brickwork, as rectangles. The courses start at the bottom;
 * a wall that runs on below the drawing, or that ends under another one, counts down from its top.
 */
export function jointsOf(part, detail) {
  // A soldier course is one brick on end, with a joint above it.
  if (part.component.type.includes('/steenlaag/types/rollaag-')) return part.profiles.map(({ loops: [loop] }) => { const [xs, ys] = [0, 1].map((k) => loop.map((p) => p[k])); return [Math.min(...xs), Math.max(...ys) - COURSE.vertical.joint, Math.max(...xs), Math.max(...ys)]; });
  if (!/\/steenlaag\/types\/baksteen-/.test(part.component.type)) return [];
  const { brick, joint } = COURSE[detail.plane === 'horizontal' ? 'horizontal' : 'vertical'];
  return part.profiles.flatMap(({ loops: [loop] }) => {
    const [xs, ys] = [0, 1].map((k) => loop.map((p) => p[k]));
    const box = [[Math.min(...xs), Math.max(...xs)], [Math.min(...ys), Math.max(...ys)]];
    // A wall that stands has its courses above each other, also where only a low piece of it is drawn.
    const k = part.component.rotation === 90 || box[1][1] - box[1][0] > box[0][1] - box[0][0] ? 1 : 0;
    const [from, to] = box[k];
    const edge = detail.frame[k];
    const down = part.component.group === 'structure' || (k === 1 && from < edge && detail.frame[3] > to);
    // On a foundation the first course lies on a bed of its own. The other joints take up what the height
    // leaves over; where that is too much, a layer of mortar closes the top.
    if (k && part.component.group === 'structure') {
      const first = from + BED + brick;
      const n = Math.max(1, Math.round((to - first) / (brick + joint)));
      const own = (to - first) / n - brick;
      const fits = own >= 7 && own <= 17;
      const pitch = brick + (fits ? own : joint);
      const count = fits ? n : Math.floor((to - first + 0.01) / pitch);
      const at = [[from, from + BED], ...Array.from({ length: count }, (_, i) => [first + i * pitch, first + (i + 1) * pitch - brick])];
      if (to - first - count * pitch > 0.01) at.push([first + count * pitch, to]);
      return at.map(([a, b]) => [box[0][0], a, box[0][1], b]);
    }
    const joints = [];
    for (let u = brick; u < to - from; u += brick + joint) {
      const [a, b] = down ? [to - u - joint, to - u] : [from + u, from + u + joint];
      const own = [Math.max(a, from), Math.min(b, to)];
      if (own[1] > own[0]) joints.push(k ? [box[0][0], own[0], box[0][1], own[1]] : [own[0], box[1][0], own[1], box[1][1]]);
    }
    return joints;
  });
}

/**
 * Lines of a part that lies behind the section, drawn dashed and without a hatch: a bearing nib as a
 * crossed rectangle, an open head joint as no more than a cross, the cores of a slab that ends on the wall as two
 * lines. Null for any other part.
 */
export function hiddenOf(part) {
  const nib = part.component.type.includes('/oplegnok/');
  const joint = part.component.type.includes('/stootvoeg/');
  if (!nib && !joint && !part.component.type.includes('/kanaal/types/kop-')) return null;
  const all = part.profiles[0].loops[0];
  const [xs, ys] = [0, 1].map((k) => all.map((p) => p[k]));
  const [a, b, c, d] = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
  const round = [[[a, b], [c, b]], [[c, b], [c, d]], [[c, d], [a, d]], [[a, d], [a, b]]];
  const cross = [[[a, b], [c, d]], [[a, d], [c, b]]];
  return joint ? cross : nib ? [...round, ...cross] : [[[a, b], [c, b]], [[a, d], [c, d]]];
}

/** A soldier course is always drawn as a whole brick on end with a cross, corner to corner. */
export function crossOf(part) {
  if (!part.component.type.includes('/steenlaag/types/rollaag-')) return [];
  const all = part.profiles.flatMap((q) => q.loops.flat());
  const [xs, ys] = [0, 1].map((k) => all.map((q) => q[k]));
  const [a, b, c, d] = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys) - COURSE.vertical.joint];
  return [[[a, b], [c, d]], [[a, d], [c, b]]];
}

/** Concrete cast in place that touches is one piece, and so is sand: per piece the parts and the outline around them. */
export function castPieces(parts) {
  const ONE = { structure: 'beton-tpg', ground: 'grondstof-zand' };
  const cast = parts.filter((p) => p.profiles.every((q) => q.material === ONE[p.component.group] && q.loops.length === 1 && q.loops[0].every(([x, y], i, l) => { const [u, v] = l[(i + 1) % l.length]; return x === u || y === v; })));
  const boxes = cast.flatMap((part) => part.profiles.map((q) => { const [xs, ys] = [0, 1].map((k) => q.loops[0].map((p) => p[k])); return { part, box: [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)] }; }));
  const pieces = [];
  for (const b of boxes) {
    // New concrete against old keeps its joint.
    const touches = pieces.filter((piece) => piece[0].part.component.group === b.part.component.group && piece[0].part.component.state === b.part.component.state).filter((piece) => piece.some(({ box }) => { const [w, h] = [0, 1].map((k) => Math.min(box[k + 2], b.box[k + 2]) - Math.max(box[k], b.box[k])); return w >= 0 && h >= 0 && w + h > 0; }));
    for (const t of touches) pieces.splice(pieces.indexOf(t), 1);
    pieces.push([...touches.flat(), b]);
  }
  return pieces.filter((p) => p.length > 1).map((piece) => {
    const lines = (k) => [...new Set(piece.flatMap(({ box }) => [box[k], box[k + 2]]))].sort((a, b) => a - b);
    const [xs, ys] = [lines(0), lines(1)];
    const full = (i, j) => i >= 0 && j >= 0 && i + 1 < xs.length && j + 1 < ys.length && piece.some(({ box }) => box[0] <= xs[i] && box[2] >= xs[i + 1] && box[1] <= ys[j] && box[3] >= ys[j + 1]);
    // Every side of a filled cell without a neighbour is a piece of the outline, with the concrete on its left.
    const next = new Map();
    const add = (a, b) => next.set(a.join(), [...(next.get(a.join()) ?? []), [a, b]]);
    const take = (key) => { const [edge, ...rest] = next.get(key) ?? []; if (rest.length) next.set(key, rest); else next.delete(key); return edge; };
    for (let i = 0; i + 1 < xs.length; i += 1) for (let j = 0; j + 1 < ys.length; j += 1) {
      if (!full(i, j)) continue;
      const [a, b, c, d] = [[xs[i], ys[j]], [xs[i + 1], ys[j]], [xs[i + 1], ys[j + 1]], [xs[i], ys[j + 1]]];
      if (!full(i, j - 1)) add(a, b);
      if (!full(i + 1, j)) add(b, c);
      if (!full(i, j + 1)) add(c, d);
      if (!full(i - 1, j)) add(d, a);
    }
    const loops = [];
    while (next.size) {
      const loop = [];
      for (let edge = take(next.keys().next().value); edge; edge = take(edge[1].join())) loop.push(edge[0]);
      loops.push(loop.filter(([x, y], i, l) => { const [[a, b], [c, d]] = [l.at(i - 1), l[(i + 1) % l.length]]; return !((a === x && x === c) || (b === y && y === d)); }));
    }
    return { parts: piece.map((p) => p.part), loops };
  });
}

/** A loop turned and moved to its place; whole quarter turns stay exact. */
function placed(loop, { position, rotation, mirror }) {
  const t = (rotation * Math.PI) / 180;
  const [cos, sin] = rotation % 90 ? [Math.cos(t), Math.sin(t)] : [Math.round(Math.cos(t)), Math.round(Math.sin(t))];
  return loop.map(([px, y, bulge = 0]) => {
    const x = mirror ? -px : px;
    return [position[0] + x * cos - y * sin, position[1] + x * sin + y * cos, mirror ? -bulge : bulge];
  });
}

/** Every component worked out with its family and set in its place. `families` maps a path to a family. */
export function compose(detail, families) {
  return bedded(detail, detail.components.map((component) => {
    const family = families.get(familyPath(component.type));
    if (!family) throw new Error(`${component.path}: ${component.type} is not in the library`);
    const result = resolve(family, component.type, component.values);
    if (!result.profiles.length) throw new Error(`${component.path}: ${component.type} has no section`);
    return {
      component, family, type: result.type, values: result.values,
      profiles: result.profiles.map((p) => ({ id: `${component.id}-${p.id}`, material: p.material ?? result.values.material, grain: component.grain ?? p.grain, open: p.open, loops: p.loops.map((loop) => placed(loop, component)) })),
    };
  }));
}

const TIE = /\/spouwanker\//;
/** How far a cavity tie may be moved to reach a joint: just over half a course. */
const REACH = 35;
/** Cavity ties lie in a bed joint: each one goes to the joint nearest to where it was put, whatever the choices do to the courses. */
function bedded(detail, parts) {
  if (detail.plane === 'horizontal' || !parts.some((p) => TIE.test(p.component.type))) return parts;
  const joints = parts.filter((p) => p.component.type.includes('/steenlaag/types/baksteen-')).flatMap((p) => jointsOf(p, detail));
  return parts.map((part) => {
    if (!TIE.test(part.component.type)) return part;
    const { position: [x, y], rotation, mirror } = part.component;
    // Its waved end lies 20 to 45 deep in the outer leaf; its middle is half its thickness off its place.
    const [[tip, middle]] = placed([[part.values.L - 20, part.values.d / 2]], { position: [x, y], rotation, mirror });
    const [near] = joints.filter(([x0, , x1]) => x0 <= tip && x1 >= tip).map(([, a, , b]) => (a + b) / 2 - middle).sort((a, b) => Math.abs(a) - Math.abs(b));
    if (near === undefined || Math.abs(near) > REACH) return part;
    return { ...part, component: { ...part.component, position: [x, y + near] }, profiles: part.profiles.map((p) => ({ ...p, loops: p.loops.map((loop) => loop.map(([u, v, ...more]) => [u, v + near, ...more])) })) };
  });
}

/** The directions one can look at a type from: the axis across the view and the sign that points to the eye. */
const SEEN = { left: { across: 1, eye: -1 }, right: { across: 1, eye: 1 }, bottom: { across: 0, eye: -1 }, top: { across: 0, eye: 1 } };

/**
 * What shows behind the section: a type of the library seen from one side. Every
 * corner that faces the eye gives a line, less the stretches behind the parts
 * that are cut; what they hide altogether is left out. A view that leaves out parts
 * asks again with the parts it keeps: a stud then shows where its insulation is gone.
 */
export function behindOf(detail, families, parts) {
  const cut = parts.flatMap((p) => p.profiles.filter((q) => !q.open).map((q) => q.loops.map((l) => flatten(l, 12))));
  return (detail.behind ?? []).map((item) => {
    const family = families.get(familyPath(item.type));
    if (!family) throw new Error(`${item.path}: ${item.type} is not in the library`);
    if (!SEEN[item.seen]) throw new Error(`${item.path}: ${item.seen} is not a side`);
    const result = resolve(family, item.type, item.values);
    const { across, eye } = SEEN[item.seen];
    const loops = result.profiles.filter((p) => !p.open).flatMap((p) => p.loops.map((l) => flatten(l, 12)));
    const free = (point) => {
      const probe = [...point];
      probe[1 - across] += eye * 0.05;
      const sides = [-0.05, 0.05].map((d) => { const q = [...probe]; q[across] += d; return q; });
      return sides.some((q) => !loops.some((loop) => loop.some((a, i) => {
        const b = loop[(i + 1) % loop.length];
        if ((a[across] > q[across]) === (b[across] > q[across])) return false;
        const at = a[1 - across] + ((b[1 - across] - a[1 - across]) * (q[across] - a[across])) / (b[across] - a[across]);
        return (at - q[1 - across]) * eye > 0;
      })));
    };
    const depths = [...new Set(loops.flat().filter(free).map((p) => Math.round(p[across] * 100) / 100))].sort((a, b) => a - b);
    // The lines run along `ahead`; their depth is measured along `aside`. A rotation turns both.
    const turn = ((item.rotation ?? 0) * Math.PI) / 180;
    const [c, s] = [Math.cos(turn), Math.sin(turn)];
    const sign = item.mirror ? -1 : 1;
    const [ahead, aside] = (item.along === 'y' ? [[0, 1], [sign, 0]] : [[1, 0], [0, sign]]).map(([x, y]) => [x * c - y * s, x * s + y * c]);
    const place = (u, depth) => [0, 1].map((k) => Math.round((item.position[k] + ahead[k] * u + aside[k] * depth) * 1e6) / 1e6);
    const lines = depths.flatMap((depth) => {
      const [from, to] = [place(0, depth), place(item.length, depth)];
      const side = ([x, y]) => (x - from[0]) * ahead[1] - (y - from[1]) * ahead[0];
      const stops = [0, item.length];
      for (const part of cut) for (const loop of part) loop.forEach((a, i) => {
        const b = loop[(i + 1) % loop.length];
        const [p, q] = [side(a), side(b)];
        if ((p > 0) === (q > 0)) return;
        const t = p / (p - q);
        stops.push([0, 1].reduce((sum, k) => sum + (a[k] + (b[k] - a[k]) * t - from[k]) * ahead[k], 0));
      });
      const sorted = stops.filter((u) => u >= 0 && u <= item.length).sort((a, b) => a - b);
      const shown = [];
      for (let i = 1; i < sorted.length; i += 1) {
        const [a, b] = [sorted[i - 1], sorted[i]];
        const [x, y] = place((a + b) / 2, depth);
        if (b - a < 4 || cut.some((part) => inside(part, x, y))) continue;
        if (shown.length && shown.at(-1)[1] === a) shown.at(-1)[1] = b; else shown.push([a, b]);
      }
      return shown.map(([a, b]) => [a ? place(a, depth) : from, b === item.length ? to : place(b, depth)]);
    });
    const loop = [[0, depths[0]], [item.length, depths[0]], [item.length, depths.at(-1)], [0, depths.at(-1)]].map(([u, depth]) => place(u, depth));
    return { behind: true, component: { ...item, id: item.id }, family, type: result.type, values: result.values, material: result.profiles[0].material ?? result.values.material, loop, lines };
  }).filter((b) => b.lines.length);
}

const EDGES = { left: [0, -1], right: [0, 1], bottom: [1, -1], top: [1, 1] };

/** What the heat calculation leaves out: a whole group, or a family with or without its type. Cladding that is the insulation itself stays. */
const leftOut = ({ leaveOut = [] }) => {
  const groups = new Set(leaveOut);
  const kinds = leaveOut.filter((x) => x.includes('/')).map((x) => `/${x}`);
  return ({ component: { group, type } }) => (groups.has(group) && !(group === 'cladding' && INSULATING.test(type))) || kinds.some((k) => type.replace('/types/', '/').includes(k));
};
const INSULATING = /\/(sandwichpaneel|betonplint)\//;

/** A profiled sheet seen along its ribs is drawn as one block, but it is thin steel with air between: the share of steel in its depth. */
const SHEETS = [['dakplaat/types/langs-35', 0.027], ['dakplaat/types/langs-106', 0.015]];
const conductionOf = (part, material, properties) => {
  const conductivity = properties.get(material)?.conductivity;
  if (!conductivity) throw new Error(`No conductivity for ${material}`);
  return conductivity * (SHEETS.find(([type]) => part.component.type.endsWith(type))?.[1] ?? 1);
};

/** The model for the heat flow: parts that count, with the cut edges running on. */
function heatModel(detail, parts, properties) {
  const { heat } = detail;
  const skip = leftOut(heat);
  const run = ([x, y]) => {
    const p = [x, y];
    for (const { edge, at, from, along, extend } of heat.cuts) {
      // A sloping roof is cut square to itself and runs on along its slope.
      if (from) { if ((x - from[0]) * along[0] + (y - from[1]) * along[1] > -0.5) { p[0] += along[0] * extend; p[1] += along[1] * extend; } continue; }
      const [k, sign] = EDGES[edge];
      if (Math.abs(p[k] - at) < 0.01) p[k] += sign * extend;
    }
    return p;
  };
  const regions = parts.filter((p) => inBuildUp(p) && !skip(p)).flatMap((p) => p.profiles.filter((q) => !q.open).map((q) => {
    const conductivity = conductionOf(p, q.material, properties);
    return { component: p.component.id, name: p.type.name, material: q.material, conductivity, loops: q.loops.map((loop) => flatten(loop, 24).map(run)) };
  }));
  // An enclosed air layer conducts like the resistance ISO 6946 gives it; joists drawn in it come on top.
  regions.unshift(...(heat.voids ?? []).map(({ x0, y0, x1, y1, resistance }, i) => ({ component: `lucht-${i + 1}`, name: 'lucht', material: null, conductivity: (y1 - y0) / 1000 / resistance, loops: [[[x0, y0], [x1, y0], [x1, y1], [x0, y1]].map(run)] })));
  // Nibs at a distance along the wall: where one lies, each layer conducts as the mean of nib and layer along the length.
  if (heat.nibs) {
    const share = heat.nibs.length / heat.nibs.spacing;
    const boxOf = (loop) => { const [xs, ys] = [0, 1].map((k) => loop.map((p) => p[k])); return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]; };
    const upright = (loop) => loop.every(([x, y], i) => { const [u, v] = loop[(i + 1) % loop.length]; return x === u || y === v; });
    const layers = regions.filter((r) => r.loops.length === 1 && upright(r.loops[0])).map((r) => ({ ...r, box: boxOf(r.loops[0]) }));
    for (const part of parts.filter((p) => p.component.group === 'nib')) for (const q of part.profiles) {
      const own = boxOf(q.loops[0].map(run));
      const conductivity = properties.get(q.material)?.conductivity;
      if (!conductivity) throw new Error(`No conductivity for ${q.material}`);
      for (const r of layers) {
        const [x0, y0, x1, y1] = [0, 1, 2, 3].map((k) => (k < 2 ? Math.max : Math.min)(own[k], r.box[k]));
        if (x1 - x0 > 0.01 && y1 - y0 > 0.01) regions.push({ component: part.component.id, name: part.type.name, material: q.material, conductivity: share * conductivity + (1 - share) * r.conductivity, loops: [[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]] });
      }
    }
  }
  const zones = heat.zones.map((z) => {
    const [[x0, y0], [x1, y1]] = [run([z.x0, z.y0]), run([z.x1, z.y1])];
    return { side: z.side, x0, y0, x1, y1, temperature: z.side === 'inside' ? heat.inside : heat.outside, resistance: z.resistance };
  });
  return { regions, zones, run };
}

/** The layers a line from inside to outside goes through. */
export function layersAlong(parts, [ax, ay], [bx, by]) {
  const length = Math.hypot(bx - ax, by - ay);
  const at = (t) => [ax + ((bx - ax) * t) / length, ay + ((by - ay) * t) / length];
  const regions = parts.filter(inBuildUp).flatMap((p) => p.profiles.filter((q) => !q.open).map((q) => ({ part: p, material: q.material, grain: q.grain, loops: q.loops.map((l) => flatten(l, 24)) })));
  const stops = [0, length];
  for (const { loops } of regions) {
    for (const loop of loops) {
      loop.forEach(([x1, y1], i) => {
        const [x2, y2] = loop[(i + 1) % loop.length];
        const [dx, dy, ex, ey] = [(bx - ax) / length, (by - ay) / length, x2 - x1, y2 - y1];
        const det = dx * ey - dy * ex;
        if (Math.abs(det) < 1e-9) return;
        const t = ((x1 - ax) * ey - (y1 - ay) * ex) / det;
        const s = ((x1 - ax) * dy - (y1 - ay) * dx) / det;
        if (t > 0 && t < length && s >= -1e-9 && s <= 1 + 1e-9) stops.push(t);
      });
    }
  }
  const sorted = stops.sort((p, q) => p - q).filter((v, i, all) => !i || v - all[i - 1] > 1e-6);
  // `at` is the distance from the start of the line to the layer.
  const layers = [];
  for (let i = 1; i < sorted.length; i += 1) {
    const [x, y] = at((sorted[i - 1] + sorted[i]) / 2);
    const hit = [...regions].reverse().find((r) => inside(r.loops, x, y));
    const last = layers.at(-1);
    const thickness = sorted[i] - sorted[i - 1];
    // Parts at a slope meet up to rounding; such a sliver is no air layer.
    if (last && !hit && thickness < 0.05) { last.thickness += thickness; continue; }
    // Lamellae of one panel are one layer of the build-up.
    if (last && last.part === (hit?.part ?? null) && last.material === (hit?.material ?? null)) last.thickness += thickness;
    else layers.push({ part: hit?.part ?? null, material: hit?.material ?? null, at: sorted[i - 1], thickness });
  }
  // Air at either end is the room or the outside, not a layer.
  while (layers.length && !layers[0].part) layers.shift();
  while (layers.length && !layers.at(-1).part) layers.pop();
  return layers;
}

/** Foils that a line from inside to outside goes through, with their distance from its start. */
export function foilsAlong(parts, from, to) {
  return parts.filter((p) => p.component.group === 'foil').flatMap((part) => { const [hit] = layersAlong([{ ...part, component: { ...part.component, group: 'finish' } }], from, to); return hit ? [{ part, material: hit.material, at: hit.at, thickness: hit.thickness }] : []; });
}

/**
 * What a build-up weighs per square metre, layer by layer, in kilograms. The
 * studs beside the insulation count along, at their distance; what lies behind
 * or in front of the line, such as rails and fixings, does not.
 */
export function weightOf(layers, properties, studs = new Map(), spacing = 600) {
  const density = (material) => { const v = properties.get(material)?.density; if (!v) throw new Error(`No density for ${material}`); return v; };
  const rows = layers.map((l) => {
    if (!l.material) return { ...l, mass: 0 };
    const stud = studs.get(l);
    const share = stud ? stud.width / spacing : 0;
    return { ...l, mass: (l.thickness / 1000) * ((1 - share) * density(l.material) + (stud ? share * density(stud.material) : 0)) };
  });
  return { rows, mass: rows.reduce((sum, r) => sum + r.mass, 0) };
}

/** What counts for the Rc: cladding and fixings stand outside the insulation, unless the cladding is the insulation. */
export const insulating = (parts) => parts.filter((p) => !['cladding', 'connector'].includes(p.component.group) || INSULATING.test(p.component.type));

export function buildUp(detail, parts, id) {
  const line = detail.buildUps.find((b) => b.id === id);
  if (!line) throw new Error(`${detail.path}: unknown build-up ${id}`);
  return layersAlong(parts, line.from, line.to);
}

/** U of a floor on the ground, ISO 13370: w is the wall thickness, resistance that of the floor itself. */
export function groundFloorU({ B, w, conductivity, resistance, rsi = 0.17, rse = 0.04 }) {
  const dt = w + conductivity * (rsi + resistance + rse);
  return dt < B
    ? ((2 * conductivity) / (Math.PI * B + dt)) * Math.log((Math.PI * B) / dt + 1)
    : conductivity / (0.457 * B + dt);
}

/**
 * Psi by the sizes of NTA 8800. A facade is measured over the thickness of the
 * floors, a roof or facade up to the middle of a wall between dwellings, and the rest
 * on the inside. A window is measured between its reveals on the inside, so what
 * the frame has behind the reveal is part of the junction. A strip of facade
 * between two windows is a surface of its own.
 */
function psiOfNta(detail, parts, properties, { L2D, taken, flanks, resistanceOf }) {
  const { nta } = detail.heat;
  if (!nta) return null;
  const surfaces = flanks.map((f) => ({ id: f.id, U: f.U, length: f.nta ?? (nta.middle ? f.outer : f.inner) }));
  if (nta.strip) surfaces.push({ id: nta.strip.buildUp, U: 1 / (0.26 + resistanceOf(nta.strip.buildUp)), length: Math.abs(nta.strip.to - nta.strip.from) / 1000 });
  const frames = nta.reveals ? framesIn(detail, parts, properties) : [];
  const hidden = (nta.reveals ?? []).map(({ pane, at }) => {
    const frame = frames.find((f) => f.pane === pane);
    if (!frame) throw new Error(`${detail.path}: no pane ${pane}`);
    return { pane, size: frame.hidden(at) / 1000, Uf: frame.Uf };
  });
  const windows = taken - hidden.reduce((sum, h) => sum + h.size * h.Uf, 0);
  return { psi: L2D - windows - surfaces.reduce((sum, f) => sum + f.U * f.length, 0), surfaces, windows };
}

/** Heat loss of a detail: L2D, U per flank, psi by inner and outer sizes, and the f factor. */
export function heatOf(detail, parts, properties, { fine = detail.heat?.fill ? 3 : 2, coarse = 40 } = {}) {
  const { heat } = detail;
  if (!heat) return null;
  const { regions, zones, run } = heatModel(detail, parts, properties);
  const difference = heat.inside - heat.outside;
  const far = Math.max(...heat.cuts.map((c) => c.extend));
  const grid = { fine, coarse: Math.max(coarse, far / 25) };
  const intoModel = (result, list) => list.reduce((sum, z, i) => sum + (z.side === 'inside' ? result.flow[i] : 0), 0) / difference;
  // Where the air fills what is open, the sloping cuts are the ends of the model.
  if (heat.fill) Object.assign(grid, { fill: true, ends: heat.cuts.filter((c) => c.from) });
  const result = solve({ parts: regions, zones, ...grid });
  const L2D = intoModel(result, zones);
  const loss = -zones.reduce((sum, z, i) => sum + (z.side === 'inside' ? 0 : result.flow[i]), 0) / difference;

  const edgeAt = (edge) => { const c = heat.cuts.find((x) => x.edge === edge); return c.at + EDGES[edge][1] * c.extend; };
  const skip = leftOut(heat);
  const counted = parts.filter((p) => !skip(p));
  const resistanceOf = (id) => buildUp(detail, counted, id).reduce((sum, l) => {
    if (!l.material && heat.voids) return sum + heat.voids[0].resistance;
    if (!l.material && heat.fill) return sum + l.thickness / 1000 / stillAir(l.thickness);
    if (!l.material) throw new Error(`${detail.path}: an open layer in ${id}`);
    return sum + l.thickness / 1000 / conductionOf(l.part, l.material, properties);
  }, 0);
  const flanks = heat.flanks.map((flank) => {
    const resistance = resistanceOf(flank.buildUp);
    const sloping = heat.cuts.find((c) => c.edge === flank.edge && c.from);
    // Along a slope a flank runs from a point to the end of the roof, and a flank between two junctions up to `to`.
    const reach = (v) => (flank.to !== undefined ? Math.abs(flank.to - v) : sloping ? sloping.extend + (sloping.from[0] - v[0]) * sloping.along[0] + (sloping.from[1] - v[1]) * sloping.along[1] : Math.abs(edgeAt(flank.edge) - v)) / 1000;
    const [inner, outer] = [flank.innerAt ?? flank.inner, flank.outerAt ?? flank.outer];
    const lengths = { inner: reach(inner), outer: outer === undefined ? null : reach(outer), ...(flank.nta === undefined ? {} : { nta: reach(flank.nta) }) };
    const U = flank.ground
      ? groundFloorU({ B: 2 * lengths.inner, w: flank.ground.wall / 1000, conductivity: flank.ground.conductivity, resistance, rsi: flank.rsi, rse: flank.rse })
      : 1 / (flank.rsi + resistance + flank.rse);
    return { id: flank.buildUp, U, resistance, ...lengths };
  });
  let taken = 0;
  if (heat.alone) {
    const only = new Set(heat.alone.components);
    // The rest of the detail keeps its room, so that the air does not run round the frame.
    const alone = heat.fill ? regions.map((r) => (only.has(r.component) ? r : { ...r, conductivity: 0 })) : regions.filter((r) => only.has(r.component));
    taken = intoModel(solve({ parts: alone, zones, ...grid }), zones);
  }
  const psi = (side) => (flanks.some((f) => f[side] === null) ? null : L2D - taken - flanks.reduce((sum, f) => sum + f.U * f[side], 0));
  // Surface temperature with the higher resistance of a sheltered corner.
  const damp = solve({ parts: regions, zones: zones.map((z) => (z.side === 'inside' ? { ...z, resistance: 0.25 } : z)), ...grid });
  const lowest = Math.min(...zones.flatMap((z, i) => (z.side === 'inside' ? [damp.lowest[i]] : [])));
  return { L2D, alone: taken, balance: Math.abs(loss - L2D) / L2D, flanks, psi: { inner: psi('inner'), outer: psi('outer') }, nta: psiOfNta(detail, parts, properties, { L2D, taken, flanks, resistanceOf }), lowest, f: (lowest - heat.outside) / difference, field: result, run };
}

/** What the materials along a build-up say about fire. The start of charring follows EN 1995-1-2, 3.4.3.3. */
export function fireOf(layers, properties) {
  const boards = [];
  for (const l of layers) { if (l.material !== 'gips') break; boards.push(...Array(1).fill(l.thickness)); }
  const behind = layers[boards.length];
  const timber = behind && properties.get(behind.material)?.charringRate;
  const protective = boards.length === 1 ? boards[0] : boards.length === 2 ? boards[0] + boards[1] / 2 : null;
  return { boards, charringStart: protective && timber ? 2.8 * protective - 14 : null, behind: behind?.part?.type.name ?? null };
}

export const nameOf = (item, language) => textOf(item.names, language) ?? textOf(item.names, 'nl');

/** Rules for a detail in the library; an empty list means all is well. */
export function checkDetail(detail, families, properties) {
  const problems = [];
  const say = (message) => problems.push(`${detail.path}: ${message}`);
  if (!/^\/library\/[a-z]{2}\/details\/[a-z0-9-]+$/.test(detail.path)) say('path must be /library/<country>/details/<id>');
  if (!detail.components.length) say('has no components');
  for (const language of ['nl', 'en']) if (!textOf(detail.names, language)) say(`name in ${language} is missing`);
  if (!detail.provenance?.source || !detail.provenance?.rights) say('source or rights are missing');
  if (!detail.number) say('has no sheet number');
  for (const p of detail.parameters ?? []) {
    if (!/^[a-z]\w*$/.test(p.name) || !textOf(p.names, 'nl') || !textOf(p.names, 'en')) say(`${p.name}: name is missing`);
    const within = (value) => p.range.some((r) => r.min <= value && value <= r.max);
    if (p.range ? !within(p.default) : !p.choices.some((c) => c.value === p.default)) say(`${p.name}: ${p.default} is not one of its choices`);
    // Sizes that are listed for a parameter with a range have to lie in it.
    if (p.range) for (const c of p.choices) if (!within(c.value)) say(`${p.name}: ${c.value} lies outside its range`);
  }
  for (const edge of detail.breaks ?? []) if (!isEdge(edge)) say(`${edge} is not an edge`);
  for (const c of (detail.source ?? detail).components) {
    const family = families.get(familyPath(c.type ?? ''));
    if (!family?.types.some((t) => t.path === c.type)) say(`${c.id}: ${c.type} is not a type in the library`);
    if (!c.group) say(`${c.id}: has no group`);
  }
  if (problems.length) return problems;
  try {
    const parts = compose(detail, families);
    for (const p of parts) for (const q of p.profiles) if (!properties.get(q.material)) say(`${p.component.id}: no properties for ${q.material}`);
    behindOf(detail, families, parts);
    for (const l of detail.levels ?? []) if (!detail.components.some((c) => c.id === l.component) || !['top', 'bottom'].includes(l.edge)) say(`level at ${l.component}: no such component or edge`);
    if (detail.levels && detail.levels.filter((l) => l.datum).length !== 1) say('needs one datum among its levels');
    for (const b of detail.buildUps ?? []) if (!buildUp(detail, parts, b.id).length) say(`${b.id}: goes through nothing`);
    // Every choice has to give a detail that can be drawn.
    for (const p of detail.parameters ?? []) for (const { value, when } of p.choices) {
      const [, by, is] = when?.match(/^(\w+) == (\d+)$/) ?? [];
      const other = vary(detail, { [p.name]: value, ...(by ? { [by]: Number(is) } : {}) });
      const made = compose(other, families);
      behindOf(other, families, made);
      for (const b of other.buildUps ?? []) if (!buildUp(other, made, b.id).length) say(`${p.name} = ${value}: ${b.id} goes through nothing`);
      if (other.levels && other.levels.filter((l) => l.datum).length !== 1) say(`${p.name} = ${value}: needs one datum`);
    }
  } catch (error) { say(error.message); }
  return problems;
}

/** What a note says about a component: the name of its type, and how many lie face to face. */
export const noteText = (name, count) => `${count > 1 ? `${count}× ` : ''}${name}`;

/** How far the layers step back in the opened model, so that each one shows. */
const STEP = { structure: 0, core: 0, pile: 0, nib: 0, rebar: 0, foil: 200, seal: 200, ground: 0, frame: 0, glass: 0, membrane: 90, timber: 90, insulation: 180, board: 300, finish: 420, cladding: 420 };
export const DEPTH = 1000;
const areaOf = (loop) => loop.reduce((sum, [x1, y1], i) => { const [x2, y2] = loop[(i + 1) % loop.length]; return sum + (x1 * y2 - x2 * y1) / 2; }, 0);

/**
 * The detail as a model: every section drawn out over its depth. An upright
 * section lies in the y-z plane and faces +x; a horizontal one stands along z.
 * `opened` lets the layers step back. An anchor is a piece of its own width, a pile is square.
 */
/** How a view shows a part: 'full', 'faint', or null when it leaves the part out. */
export function shownAs(view, { component }) {
  // An entry is a family, or a group and a family.
  if (view.leaveOut?.some((entry) => { const [folder, group] = entry.split('/').reverse(); return component.type.includes(`/${folder}/types/`) && (!group || group === component.group); })) return null;
  return view.full.includes(component.group) ? 'full' : view.faint.includes(component.group) ? 'faint' : null;
}

/**
 * What a view puts on its sheet. A structural view only holds what bears or loads: sizes, levels and
 * break lines then follow from those parts alone, with the levels still measured from the finished floor.
 */
export function forView(detail, parts, view) {
  const own = view.scale ? { ...detail, scale: view.scale } : detail;
  if (view.style !== 'structural') return { detail: own, parts };
  const kept = parts.filter((p) => shownAs(view, p));
  const there = new Set(kept.map((p) => p.component.id));
  const datum = own.levels?.find((l) => l.datum);
  const ys = datum && parts.find((p) => p.component.id === datum.component).profiles.flatMap((p) => p.loops.flat()).map((q) => q[1]);
  return { detail: { ...own, style: view.style, ...(datum ? { datumY: datum.edge === 'top' ? Math.max(...ys) : Math.min(...ys) } : {}), levels: (own.levels ?? []).filter((l) => there.has(l.component)) }, parts: kept };
}

/** Room is left out of the model, and so are cores that lie lengthwise in their slab. */
const EMPTY = /\/(kruipruimte\/|stootvoeg\/|kanaal\/types\/kop-)/;
/** How wide steel is that a section shows lengthwise: its web and its flanges, or a plate. The middle lies where the bolts are. */
const WIDE = {
  spantligger: { lijf: 9.4, flens: 190 }, dakligger: { lijf: 9.4, flens: 190 }, spantkolom: { lijf: 8.5, flens: 300, kopplaat: 300 }, vute: { lijf: 9.4, flens: 190 }, trekstang: 24, 'schetsplaat-gaffel': 12, 'schetsplaat-gaffel/gaffel-m24': 40, 'deurloopwerk/looprail': 30, 'deurloopwerk/looprol': 16, 'deurloopwerk/torsieveer': 900,
  // A post on its base plate, with rails that run on; a bracket is a web between flanges.
  hekwerk: { 'vorm-1': 50, 'vorm-2': 120, vorm: DEPTH }, kraanconsole: { 'vorm-1': 12, vorm: 200 }, 'dockleveller-doorsnede': { 'vorm-5': 70, vorm: DEPTH }, 'elementanker/klemplaat-m16': 70, 'elementanker/bout-m16': 24,
  // Wires in a joint: two that run on with the wall, a zigzag wire between them, and a hook in one head joint.
  'lintvoegwapening-doorsnede': { 'vorm-3': 4, vorm: DEPTH }, 'lateihaak-doorsnede': 4,
  // Old timber: a beam, a rafter or a jamb is as wide as it is, not as deep as the model.
  'balkhout/eiken-250': 220, 'balkhout/eiken-20': 210, 'balkhout/eiken-70': 120, epoxymortel: 220, 'houtlas/balk-250-bestaand': 220, 'houtlas/balk-250-nieuw': 220, 'houtlas/stijl-90-bestaand': 114, 'houtlas/stijl-90-nieuw': 114, 'spoorvoet/spoor-100-40': 100, 'spoorvoet/nok-100-40': 100, 'spoorvoet/klos-105x120': 100, 'houtengoot/klos-345x62': 90, toognagel: 124, lasbout: 50, 'leinagel/rvs-3x32': 10, 'leilood/trotseerlood-30': 30, glasvezelstaaf: 20,
  // A bracket is a thin plate between a base plate and its anchors; a cast-in channel runs on along the floor.
  galerijconsole: { lijf: 12, flens: 160, anker: 16 }, geveldragerconsole: { lijf: 8, flens: 60, ankerrail: DEPTH, railanker: 10, bout: 12, moer: 21 },
  'staalligger/hea200-lijf': 6.5, 'staalligger/hea300-lijf': 8.5, 'staalligger/hea300-lijfdikte': 262, 'staalligger/flens-10': 200, 'staalligger/flens-14': 300, 'staalligger/plaat-20': 300, 'staalligger/schot-8': 95, 'staalligger/schot-12': 290, 'staalligger/koker-100': 100,
};
const MIDDLE = DEPTH - 285;
/** Brickwork in elevation: the wall, with what is set into it just proud of its face. */
const FACES = { 'staand-1840x1000': [250, 20], inboeting: [130, 14], 'trap-1000': [250, 17], 'rvs-6': [30, 10], 'schieter-560': [175, 135], 'spoor-100': [250, 150], 'deel-180': [150, 122], 'koper-kop-10': [122, 110], 'aanzicht-95': [122, 112] };
function widthOf({ component }, profile) {
  const [folder, id] = component.type.split('/types/').map((s) => s.split('/').pop());
  if (FACES[id]) return FACES[id].map((v) => DEPTH - v);
  // Copper nails lie below the slates, which step back in the opened model.
  if (id === 'koper-3x32') return [DEPTH - 460, DEPTH - 450];
  const wide = WIDE[`${folder}/${id}`] ?? WIDE[folder];
  if (!wide) return null;
  const shape = profile.id.slice(component.id.length + 1);
  const node = shape.replace(/-\d+$/, '');
  if (!wide[shape] && wide[node] === DEPTH) return [0, DEPTH];
  const own = typeof wide === 'number' ? wide : wide[shape] ?? wide[node] ?? (profile.id.endsWith('lijf') || profile.material === 'staal-aanzicht' ? wide.lijf : profile.id.endsWith('kopplaat') ? wide.kopplaat : wide.flens);
  return [MIDDLE - own / 2, MIDDLE + own / 2];
}
/** How far apart counter battens lie, and how wide battens are. */
const [STUDS, LATH] = [600, 50];
/**
 * Roof tiles and battens in space. The section shows one tile; behind it lie the others of the roof,
 * between `from` and `to` along the depth. Null for any other part.
 */
function roofed(part, profile, loops, from, to, [left, right]) {
  const { component, family } = part;
  const [, folder, id] = component.type.match(/\/([^/]+)\/types\/([^/]+)$/) ?? [];
  if (!['dakpan', 'lat'].includes(folder)) return null;
  const base = { kind: 'extrusion', part: component.id, material: profile.material, holes: [] };
  const drawn = (key, x0, x1, outline) => ({ ...base, id: `${profile.id}-${key}`, x0, length: x1 - x0, outline });
  const lengthwise = component.rotation % 90 !== 0;
  const [outline] = loops;
  const rows = (lath) => Array.from({ length: Math.ceil((to - from) / lath) }, (_, k) => to - k * lath);
  if (folder === 'lat') return rows(id.startsWith('panlat') ? 312 : STUDS).map((x, k) => drawn(k + 1, Math.max(from, x - LATH), x, outline));
  const { tile, lath, step } = family.types.find((t) => t.id === id).shape;
  if (step) {
    // Ridge tiles: each has a collar that lies over the one before.
    const middle = [0, 1].map((k) => (k ? Math.min(...outline.map((p) => p[1])) : (Math.min(...outline.map((p) => p[0])) + Math.max(...outline.map((p) => p[0]))) / 2));
    const collar = outline.map((p) => p.map((v, k) => middle[k] + (v - middle[k]) * 1.06));
    return rows(step).flatMap((x, k) => [drawn(k + 1, Math.max(from, x - step), x, outline), ...(k ? [drawn(`${k + 1}-wel`, Math.max(from, x - 45), x, collar)] : [])]);
  }
  const rise = riseOf(tile, lath);
  const lean = (Math.atan(rise) * 180) / Math.PI;
  const reach = tile.length - HEAD;
  const [px, py] = component.position;
  const mirrored = (loop) => loop.map(([a, b]) => [-a, b]).reverse();
  if (!lengthwise) {
    // Across the slope the rows run away from the section, which goes through a batten.
    return rows(lath).flatMap((x, k) => {
      const foot = x - LATH + reach;
      return partsOf(tile, lath, { verge: id.startsWith('gevelpan') }).flatMap(([name, whole, a, b]) => {
        const [start, end] = [Math.max(a, foot - to), Math.min(b, foot - from)];
        const xs = whole.map((p) => p[0] + px);
        if (Math.min(...xs) > right - 1 || Math.max(...xs) < left + 1) return [];
        const loop = Math.min(...xs) >= left && Math.max(...xs) <= right ? whole : cutAt(whole, left - px, right - px);
        return end - start < 1 || loop.length < 3 ? [] : [{ ...drawn(`${k + 1}${name}`, start, end, mirrored(loop)), seamless: name !== '', aim: [-lean, 180], move: [foot, px, py + rise * reach] }];
      });
    });
  }
  // Along the slope the tiles lie beside each other; the section goes through the trough of one.
  const angle = (component.rotation * Math.PI) / 180;
  const side = component.mirror ? -1 : 1;
  const down = [side * Math.cos(angle), side * Math.sin(angle)];
  const [y, z] = [0, 1].map((k) => [px, py][k] + down[k] * reach + [-Math.sin(angle), Math.cos(angle)][k] * rise * reach);
  const slope = (Math.asin(-down[1]) * 180) / Math.PI;
  const turn = down[0] < 0 ? 1 : -1;
  const count = Math.ceil((to - from) / tile.cover) + 2;
  return Array.from({ length: count }, (_, k) => k - 1).flatMap((k) => {
    // The lock lies on the left for who looks up the slope.
    const x = to - turn * tile.cover / 2 - k * tile.cover;
    const [low, high] = turn > 0 ? [from - x, to - x] : [x - to, x - from];
    return partsOf(tile, lath).flatMap(([name, loop, a, b]) => {
      const xs = loop.map((p) => p[0]);
      if (Math.min(...xs) >= high - 1 || Math.max(...xs) <= low + 1) return [];
      const kept = Math.min(...xs) >= low && Math.max(...xs) <= high ? loop : cutAt(loop, low, high);
      return kept.length < 3 ? [] : [{ ...drawn(`${k + 2}${name}`, a, b, mirrored(kept)), seamless: name !== '', aim: [slope - lean, 90 * turn], move: [x, y, z] }];
    });
  });
}
/** Slates in double cover: rows this far apart, this long and wide; they lean by `rise` per row. */
const SLATES = { row: 105, length: 300, width: 200, thick: 6 };
/** What is left of a flat outline where `at(point)` is above zero. */
const kept = (loop, at) => loop.flatMap((p, i) => {
  const q = loop[(i + 1) % loop.length];
  const [a, b] = [at(p), at(q)];
  return [...(a >= 0 ? [p] : []), ...((a < 0) !== (b < 0) ? [p.map((v, k) => v + ((q[k] - v) * a) / (a - b))] : [])];
});
const [along, plus, minus, times] = [(a, b) => a.reduce((sum, v, k) => sum + v * b[k], 0), (a, b) => a.map((v, k) => v + b[k]), (a, b) => a.map((v, k) => v - b[k]), (a, f) => a.map((v) => v * f)];
/** A flat plate in space: its corners at the lower face, `thick` along the normal n. */
function plateOf(base, corners, n) {
  const [lean, swing] = [Math.asin(n[2]), Math.atan2(n[1], n[0])];
  const [ey, ez] = [[-Math.sin(swing), Math.cos(swing), 0], [-Math.sin(lean) * Math.cos(swing), -Math.sin(lean) * Math.sin(swing), Math.cos(lean)]];
  const loop = corners.map((p) => [ey, ez].map((e) => along(minus(p, corners[0]), e)));
  return { ...base, x0: 0, length: SLATES.thick, outline: areaOf(loop) > 0 ? loop : loop.reverse(), aim: [lean, swing].map((a) => (a * 180) / Math.PI), move: corners[0] };
}
/**
 * Slates in space, in half bond. A section shows one per row, or three layers of them; behind it lie the others,
 * between `from` and `to` along the depth. `beds` are the heights of the layers in a section along the ridge.
 */
function slated(part, profile, [outline], from, to, beds, first) {
  const { component } = part;
  const [, id] = component.type.match(/\/lei\/types\/([^/]+)$/) ?? [];
  if (!id) return null;
  const base = { kind: 'extrusion', part: component.id, material: profile.material, holes: [] };
  const { row, length, width, thick } = SLATES;
  if (id.startsWith('aanzicht')) {
    // The roof is seen square on: the head lies on the boarding and the tail on the row below.
    const [px, py] = component.position;
    return [{ ...base, id: profile.id, x0: 0, length: thick, outline: outline.map(([y, z]) => [y - px, z - py]), aim: [(Math.asin(thick / row) * 180) / Math.PI, 0], move: [DEPTH - 122, px, py] }];
  }
  const odd = Number(component.id.split('-').at(-1)) % 2;
  if (id.startsWith('lengte')) {
    // Along the slope they lie side by side, with a joint of two millimetres.
    return Array.from({ length: Math.ceil((to - from) / width) + 1 }, (_, k) => to - k * width + odd * (width / 2)).flatMap((x, k) => {
      const [a, b] = [Math.max(from, x - width + 1), Math.min(to, x - 1)];
      return b - a < 5 ? [] : [{ ...base, id: `${profile.id}-${k + 1}`, x0: a, length: b - a, outline }];
    });
  }
  if (id.startsWith('dwars')) {
    // Across the slope every second row has the same joints. The section goes through the heads of the first.
    const layer = beds.indexOf(component.position[1]);
    const lean = Math.asin((beds[1] - beds[0]) / row);
    const flat = outline.map(([y, z]) => [y, z - component.position[1]]);
    return Array.from({ length: layer ? Math.ceil((to - from + length) / row / 2) : 1 }, (_, k) => layer + 2 * k).flatMap((r) => {
      const head = to - 40 - r * row;
      const [a, b] = [Math.max(0, from - head), Math.min(length, to - head)];
      return b - a < 5 ? [] : [{ ...base, id: `${profile.id}-${r + 1}`, x0: a, length: b - a, outline: flat, aim: [(lean * 180) / Math.PI, 0], move: [head, 0, beds[0]] }];
    });
  }
  if (!id.startsWith('schuin')) return [];
  // Beside a valley the rows run down to it at an angle. The nine slates that the section cuts on a slope share all the others.
  const share = (Number(component.id.split('-').at(-1)) - 1) % 9;
  const side = component.mirror ? -1 : 1;
  const pitch = ((component.mirror ? 360 - component.rotation : component.rotation) * Math.PI) / 180 + Math.atan(thick / 172);
  const up = [0, side * Math.cos(pitch), Math.sin(pitch)];
  const normal = [0, -side * Math.sin(pitch), Math.cos(pitch)];
  // In the slope: the way up, and square to it; the valley runs up towards the back.
  const [g, h] = [plus(times(up, 0.609), [-0.793, 0, 0]), plus(times(up, -0.793), [-0.609, 0, 0])];
  const lean = thick / row;
  const tilted = plus(normal, times(g, lean));
  const n = times(tilted, 1 / Math.hypot(...tilted));
  // The lower corner of the first slate, 250 below its head along the section.
  const foot = [to, ...first];
  const o = minus(foot, times(normal, (250 * thick) / 172));
  return Array.from({ length: 16 }, (_, k) => k - 4).flatMap((k) => Array.from({ length: 12 }, (_, j) => j - 7).flatMap((j) => {
    const [head, t] = [0.609 * 250 + k * row, (j + (Math.abs(k) % 2) / 2) * width];
    const corners = [[head - length, t + 1], [head, t + 1], [head, t + width - 1], [head - length, t + width - 1]];
    const across = ([s, q]) => 0.609 * s - 0.793 * q;
    const depth = ([s, q]) => to - 0.793 * s - 0.609 * q;
    const cut = [across, (p) => 590 - across(p), (p) => to - depth(p), (p) => depth(p) - from].reduce((loop, at) => (loop.length ? kept(loop, at) : loop), corners);
    if (cut.length < 3 || Math.abs(areaOf(cut)) < 400) return [];
    return [{ ...plateOf(base, cut.map(([s, q]) => plus(plus(plus(o, times(g, s)), times(h, q)), times(normal, lean * (head - s)))), n), id: `${profile.id}-${k}-${j}` }];
  })).filter((_, i) => i % 9 === share);
}
/** A cavity tie is round: its wire, disc and plug are turned round its axis. Only the wave is bent out of the wire. */
function tieOf({ component, values: { L, d, p: disc } }, profile, standing, outline) {
  const node = profile.id.slice(component.id.length + 1);
  const base = { id: profile.id, part: component.id, material: profile.material };
  if (node.startsWith('golf')) return [{ ...base, kind: 'extrusion', x0: MIDDLE - d / 2, length: d, outline, holes: [], ...(standing ? { axis: 'z' } : {}) }];
  const [from, to, r] = { staaf: [0, L - 45, d / 2], 'plug-onder': [0, 45, d], houtdraad: [2, 44, 3.2], schotel: [disc, disc + 3, 30], hals: [disc + 3, disc + 12, 5] }[node.replace(/-\d+$/, '')] ?? [];
  if (r === undefined) return [];
  const [[a, b]] = placed([[0, d / 2]], component);
  return [{ ...base, kind: 'turn', section: [[from, 0], [to, 0], [to, r], [from, r]], aim: standing ? [0, component.rotation] : [component.rotation, 90], move: standing ? [a, b, MIDDLE] : [MIDDLE, a, b] }];
}
/**
 * A section through a roof outlet shows two halves. In the model each half goes
 * round the pipe: a square sump in the roof, a round hole and a round pipe.
 */
function drainOf(part, profile, x) {
  const loop = flatten(profile.loops[0], 6);
  const base = { kind: 'extrusion', part: part.component.id, material: profile.material, holes: [] };
  const [low, high] = [Math.min(...loop.map((q) => q[0])) - x, Math.max(...loop.map((q) => q[0])) - x];
  if (low < 0 !== high < 0 || high - low < 4 && part.component.type.includes('/dakafvoer-doorsnede/')) {
    // A bar of the leaf guard: as long as the round opening is wide there.
    const half = Math.sqrt(Math.max(0, 62 ** 2 - ((low + high) / 2) ** 2));
    return [{ ...base, id: profile.id, x0: DEPTH / 2 - half, length: 2 * half, outline: loop.map(([a, b]) => [a, b]) }];
  }
  const side = high > 0 ? 1 : -1;
  const levels = [...new Set(loop.map((q) => q[1]))].sort((a, b) => a - b);
  const path = (r, form) => (form === 'whole' ? [[0, 0], [0, r], [DEPTH, r], [DEPTH, 0]]
    : form === 'square' ? [[-r, 0], [-r, r], [r, r], [r, 0]].map(([a, b]) => [DEPTH / 2 + a, b])
      : Array.from({ length: 17 }, (_, i) => [DEPTH / 2 - r * Math.cos((i * Math.PI) / 16), r * Math.sin((i * Math.PI) / 16)]));
  return levels.slice(1).map((top, i) => {
    const middle = (top + levels[i]) / 2;
    const at = loop.flatMap(([a, b], k) => { const [c, d] = loop[(k + 1) % loop.length]; return b < middle === d < middle ? [] : [Math.abs(a + ((c - a) * (middle - b)) / (d - b) - x)]; });
    const [inner, outer] = [Math.min(...at), Math.max(...at)];
    const ring = [...path(outer, outer > 800 ? 'whole' : outer > 250 ? 'square' : 'round'), ...path(inner, inner > 250 ? 'square' : 'round').reverse()].map(([a, b]) => [a, x + side * b]);
    return { ...base, id: levels.length > 2 ? `${profile.id}-${i + 1}` : profile.id, x0: levels[i], length: top - levels[i], outline: areaOf(ring) > 0 ? ring : ring.reverse(), axis: 'z' };
  });
}

const corners4 = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
export function solidsOf(detail, parts, { opened = true } = {}) {
  const standing = detail.plane === 'horizontal';
  const drain = standing ? null : parts.find((p) => p.component.type.includes('/dakafvoer-doorsnede/'))?.component.position[0] ?? null;
  // A core that the break line cuts in two would stick out beside the end of its slab.
  const span = (loops) => { const xs = loops.flat().map(([x]) => x); return [Math.min(...xs), Math.max(...xs)]; };
  const slabs = parts.filter((p) => p.component.type.includes('/betonlaag/types/kanaalplaat-')).map((p) => span(p.profiles.flatMap((q) => q.loops)));
  const beside = (part, profile) => { if (!part.component.type.includes('/kanaal/')) return false; const [a, b] = span(profile.loops); return !slabs.some(([from, to]) => a > from - 0.1 && b < to + 0.1); };
  // Where the drawing breaks off, the tiles of a roof end with the batten below them.
  const battens = parts.filter((p) => p.component.type.includes('/lat/types/panlat-')).map((p) => span(p.profiles.flatMap((q) => q.loops)));
  const ends = [['left', -Infinity, (b) => Math.min(...b.map((s) => s[0]))], ['right', Infinity, (b) => Math.max(...b.map((s) => s[1]))]].map(([side, none, end]) => (battens.length && detail.breaks?.includes(side) ? end(battens) : none));
  const beds = [...new Set(parts.filter((p) => p.component.type.includes('/lei/types/dwars-')).map((p) => p.component.position[1]))].sort((a, b) => a - b);
  // Where the slates beside a valley start, on either slope.
  const corners = new Map(parts.filter((p) => p.component.type.includes('/lei/types/schuin-')).reverse().map((p) => [p.component.mirror ?? false, p.component.position]));
  return parts.filter((p) => !EMPTY.test(p.component.type)).flatMap((part) => part.profiles.filter((p) => !p.open && !beside(part, p)).flatMap((p) => {
    const { group } = part.component;
    if (drain !== null && !part.component.type.includes('/schroef/')) return drainOf(part, p, drain);
    const anchor = group === 'connector';
    // A rail that runs along a plan is only as high as its section.
    const [from, to] = (standing ? (/\/(gordinglengte|elementanker)\//.test(part.component.type) ? [DEPTH - 320, DEPTH - 250] : null) : widthOf(part, p)) || (part.component.type.includes('/schroef/') ? [DEPTH - 289, DEPTH - 281] : anchor ? [DEPTH - 330, DEPTH - 240] : part.component.type.includes('/heipaal/') ? [DEPTH - 20 - part.values.d, DEPTH - 20] : group === 'pile' ? [-2, DEPTH + 2] : group === 'nib' ? [DEPTH - 260, DEPTH - 60] : [0, DEPTH - (opened ? STEP[group] ?? 0 : 0)]);
    const loops = p.loops.map((l) => flatten(l, 6).filter(([x, y], i, all) => { const [u, v] = all.at(i - 1); return Math.hypot(x - u, y - v) > 1e-6; }));
    const big = loops.reduce((a, b) => (Math.abs(areaOf(b)) > Math.abs(areaOf(a)) ? b : a));
    const turned = (loop, sign) => (Math.sign(areaOf(loop)) === sign ? loop : [...loop].reverse()).map(([x, y]) => [x, y]);
    if (TIE.test(part.component.type)) return tieOf(part, p, standing, turned(big, 1));
    if (part.component.type.includes('/tegeldrager-doorsnede/') && !standing) {
      // A support is round, and stands below each crossing of the joints. Its spacer is a small plate.
      const [xs, ys] = [0, 1].map((k) => big.map((q) => q[k]));
      const [r, cy, z0, high] = [(Math.max(...xs) - Math.min(...xs)) / 2, (Math.max(...xs) + Math.min(...xs)) / 2, Math.min(...ys), Math.max(...ys) - Math.min(...ys)];
      if (high < 0.1) return [];
      return [152, 456, 760].map((cx, i) => ({
        kind: 'extrusion', id: `${p.id}-${i + 1}`, part: part.component.id, material: p.material, x0: z0, length: high, holes: [], axis: 'z',
        outline: r < 5 ? [[cx - 25, cy - r], [cx + 25, cy - r], [cx + 25, cy + r], [cx - 25, cy + r]] : Array.from({ length: 32 }, (_, k) => [cx + r * Math.cos((k * Math.PI) / 16), cy + r * Math.sin((k * Math.PI) / 16)]),
      }));
    }
    if (part.component.type.includes('/heipaal/types/rond-') && !standing) {
      // A round pile stands: its circle is drawn out along the height.
      const [xs, ys] = [0, 1].map((k) => big.map((q) => q[k]));
      const [r, cy] = [(Math.max(...xs) - Math.min(...xs)) / 2, (Math.max(...xs) + Math.min(...xs)) / 2];
      const circle = Array.from({ length: 32 }, (_, i) => [DEPTH - 20 - r + r * Math.cos((i * Math.PI) / 16), cy + r * Math.sin((i * Math.PI) / 16)]);
      return [{ kind: 'extrusion', id: p.id, part: part.component.id, material: p.material, x0: Math.min(...ys), length: Math.max(...ys) - Math.min(...ys), outline: circle, holes: [], axis: 'z' }];
    }
    if (!standing && part.component.type.includes('/steenlaag/types/rollaag-')) {
      // A soldier course: bricks on end beside each other, the mortar just behind their face. They count back from the section, which goes through a brick.
      const { brick, joint } = COURSE.vertical;
      const [xs, ys] = [0, 1].map((k) => big.map((q) => q[k]));
      const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
      const row = (id, material, start, end, outline) => ({ kind: 'extrusion', id: `${p.id}-${id}`, part: part.component.id, material, x0: start, length: end - start, outline, holes: [] });
      return [
        row('voeg', 'mortel', from, to, corners4(x0 + 3, y0 + 3, x1 - 3, y1)),
        ...Array.from({ length: Math.ceil((to - from) / (brick + joint)) }, (_, k) => to - k * (brick + joint)).filter((end) => end - from > 1).map((end, k) => row(`steen-${k + 1}`, p.material, Math.max(from, end - brick), end, corners4(x0, y0, x1, y1 - joint))),
      ];
    }
    const roof = standing ? null : slated(part, p, [turned(big, 1)], from, to, beds, corners.get(part.component.mirror ?? false)) ?? roofed(part, p, [turned(big, 1)], from, to, ends);
    if (roof) return roof;
    return [{ kind: 'extrusion', id: p.id, part: part.component.id, material: p.material, x0: from, length: to - from, outline: turned(big, 1), holes: loops.filter((l) => l !== big).map((l) => turned(l, -1)), ...(standing ? { axis: 'z' } : {}) }];
  }));
}
