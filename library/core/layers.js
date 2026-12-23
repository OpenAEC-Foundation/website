// A built-up wall, floor or ceiling: layers from the outside to the inside, or from the
// top down. Every layer gives its parts in space and its cut through the build-up.
// Places are counted along the wall (u), up the wall or across the floor (v) and into it (w).

import { crossed, cutHeight, stonesOf } from './paving.js';

const EPS = 1e-6;

/**
 * Stretchers and headers without a fixed pattern, the same every time: one to four stretchers, then
 * a header. Every course starts a quarter further, so that joints do not lie right above each other.
 */
function wildRun(module, course) {
  let seed = (course * 7919 + 17) % 2147483647;
  const next = () => { seed = (seed * 48271) % 2147483647; return seed / 2147483647; };
  const run = Array.from({ length: 9 }, () => [...Array(1 + Math.floor(next() * 4)).fill(module), module / 2]).flat();
  return [run, (((course * 3) % 4) * module) / 4];
}
/** The bricks of one course: each its start and its length, with a joint between them. */
export function courseOf(bond, course, [module, , joint], length) {
  const half = module / 2;
  const quarter = module / 4;
  // What repeats along a course, and where it starts.
  const [run, start] = {
    stretcher: [[module], course % 2 ? half : 0],
    stack: [[module], 0],
    raking: [[module], (course % 4) * quarter],
    english: course % 2 ? [[half], quarter] : [[module], 0],
    cross: course % 2 ? [[half], quarter] : [[module], course % 4 ? half : 0],
    flemish: [[module, half], course % 2 ? 3 * quarter : 0],
    wild: wildRun(module, course),
  }[bond] ?? (() => { throw new Error(`Unknown bond "${bond}"`); })();
  const whole = run.reduce((a, b) => a + b, 0);
  const bricks = [];
  let at = start - whole;
  for (let i = 0; at < length - EPS; i += 1) {
    const size = run[i % run.length];
    const [from, to] = [Math.max(0, at), Math.min(length, at + size - joint)];
    if (to - from > EPS) bricks.push([from, to]);
    at += size;
  }
  return bricks;
}
export const BONDS = ['stretcher', 'stack', 'raking', 'english', 'cross', 'flemish'];

/** Places next to each other over a length: pieces of `size` with a gap between them; no size is one piece. */
function pieces(length, size, gap = 0) {
  if (!size) return [[0, length]];
  const out = [];
  for (let at = 0; at < length - EPS; at += size) out.push([at, Math.min(length, at + size - gap)]);
  return out;
}
/** What is left of a length between the given places. */
function between(length, places) {
  const ends = [0, ...places.flat(), length];
  return Array.from({ length: ends.length / 2 }, (_, i) => [ends[2 * i], ends[2 * i + 1]]).filter(([a, b]) => b - a > EPS);
}
/** Studs on their centres, from one end; the last one closes the other end. */
function studs(length, width, spacing) {
  const out = [];
  for (let at = 0; at < length - 1.5 * width; at += spacing) out.push([at, at + width]);
  return [...out, [length - width, length]];
}

/** The parts of one layer: boxes as [u0, u1, v0, v1, w0, w1], per material, and channels. */
function partsOf(layer, { length, height, spacing }, id) {
  const { kind, thickness: t, material } = layer;
  if (kind === 'gap') return [];
  if (kind === 'sheet') {
    const [w, h] = layer.size ?? [];
    return [{ id, material, ifc: layer.ifc ?? 'IfcCovering', boxes: pieces(length, w, layer.gap).flatMap(([a, b]) => pieces(height, h, layer.gap).map(([c, d]) => [a, b, c, d, 0, t])) }];
  }
  if (kind === 'battens') {
    // Battens across run along the wall, the others up; what lies between them can be filled.
    const span = layer.across ? height : length;
    const places = studs(span, layer.width, layer.spacing);
    const turned = ([a, b]) => (layer.across ? [0, length, a, b, 0, t] : [a, b, 0, height, 0, t]);
    return [
      { id, material, ifc: 'IfcMember', boxes: places.map(turned) },
      ...(layer.fill ? [{ id: `${id}-vulling`, material: layer.fill, ifc: 'IfcBuildingElementPart', filling: true, boxes: between(span, places).map(turned) }] : []),
    ];
  }
  if (kind === 'frame') {
    const { width, plate = 0 } = layer;
    const step = layer.fixed ? layer.spacing : spacing ?? layer.spacing;
    const places = studs(length, width, step);
    const bays = between(length, places);
    const filling = layer.fill ? [{ id: `${id}-vulling`, material: layer.fill, ifc: 'IfcBuildingElementPart', filling: true, boxes: bays.map(([a, b]) => [a, b, plate, height - plate, 0, t]) }] : [];
    if (!layer.steel) {
      return [
        { id, material, ifc: 'IfcMember', boxes: places.map(([a, b]) => [a, b, plate, height - plate, 0, t]) },
        ...(plate ? [{ id: `${id}-regel`, material, ifc: 'IfcMember', boxes: [[0, length, 0, plate, 0, t], [0, length, height - plate, height, 0, t]] }] : []),
        ...filling,
      ];
    }
    // A folded channel: its web across the wall and its flanges along the boards.
    const s = layer.steel;
    const channel = (a) => [[a, 0], [a + width, 0], [a + width, s], [a + s, s], [a + s, t - s], [a + width, t - s], [a + width, t], [a, t]];
    return [
      { id, material, ifc: 'IfcMember', channels: places.map(([a]) => channel(a)), from: s, to: height - s },
      { id: `${id}-regel`, material, ifc: 'IfcMember', boxes: [[0, length, 0, s, 0, t], [0, length, height - s, height, 0, t]] },
      ...(layer.fill ? [{ id: `${id}-vulling`, material: layer.fill, ifc: 'IfcBuildingElementPart', filling: true, boxes: places.map(([a], i) => [a + s, places[i + 1]?.[0] ?? length, s, height - s, s, t - s]).filter(([a, b]) => b - a > 2 * width) }] : []),
    ];
  }
  if (kind === 'bond') {
    // The unit is the brick with its joints: its length, its height and the head joint; the bed joint may differ.
    const [, rise, headJoint, joint = headJoint] = layer.unit;
    const back = layer.recess ?? 0;
    const [bricks, joints] = [[], []];
    for (let c = 0; c * rise < height - EPS; c += 1) {
      const [low, high] = [c * rise, Math.min(height, (c + 1) * rise - joint)];
      const course = courseOf(layer.bond, c, layer.unit, length);
      bricks.push(...course.map(([a, b]) => [a, b, low, high, 0, t]));
      joints.push(...between(length, course).map(([a, b]) => [a, b, low, high, back, t]));
      if (high < height - EPS) joints.push([0, length, high, Math.min(height, high + joint), back, t]);
    }
    return [{ id, material, ifc: 'IfcBuildingElementPart', single: true, boxes: bricks }, { id: `${id}-voeg`, material: layer.mortar, ifc: 'IfcBuildingElementPart', boxes: joints }];
  }
  if (kind === 'stones') {
    // Paving stones in a pattern. The cut runs through the most stones near the middle.
    const shapes = stonesOf(layer.lay, layer.unit, length, height);
    return [{ id, material, ifc: 'IfcBuildingElementPart', single: true, shapes, cut: crossed(shapes, cutHeight(shapes, height, layer.unit[1] + layer.unit[2])) }];
  }
  if (kind === 'grid') {
    // Slabs with square openings, `openings` along and across, filled with soil.
    const [long, wide, joint] = layer.unit;
    const [nu, nv] = layer.openings;
    const [ou, ov] = layer.opening;
    const [gu, gv] = [(long - nu * ou) / (nu + 1), (wide - nv * ov) / (nv + 1)];
    if (!(gu > 0 && gv > 0)) throw new Error('the openings do not fit in the slab');
    const [slabs, holes] = [[], []];
    for (let a = 0; a + long <= length + EPS; a += long + joint) for (let c = 0; c + wide <= height + EPS; c += wide + joint) {
      const inside = Array.from({ length: nu * nv }, (_, i) => { const [u, v] = [a + gu + (i % nu) * (ou + gu), c + gv + Math.floor(i / nu) * (ov + gv)]; return [u, u + ou, v, v + ov]; });
      holes.push(...inside);
      slabs.push({ outline: [[a, c], [a + long, c], [a + long, c + wide], [a, c + wide]], holes: inside.map(([p, q, r, s]) => [[p, r], [p, s], [q, s], [q, r]]) });
    }
    if (!slabs.length) throw new Error('no slab fits in this length and width');
    const first = holes[0];
    const v = (first[2] + first[3]) / 2;
    const [bars, soil] = [crossed(slabs.map((s) => s.outline), v), holes.filter((h) => h[2] < v && h[3] > v).map(([p, q]) => [p, q])];
    return [
      { id, material, ifc: 'IfcBuildingElementPart', single: true, shapes: slabs.map((s) => s.outline), holes: slabs.map((s) => s.holes), cut: bars.flatMap(([p, q]) => between(q - p, soil.filter(([s]) => s > p && s < q).map((x) => x.map((w) => w - p))).map((x) => x.map((w) => w + p))) },
      { id: `${id}-vulling`, material: layer.fill, ifc: 'IfcBuildingElementPart', boxes: holes.map(([p, q, r, s]) => [p, q, r, s, 0, t]), cut: soil },
    ];
  }
  throw new Error(`Unknown kind of layer "${kind}"`);
}

/** The layers with the first brickwork in bricks of another size: length, height and width, the head and bed joint, and how deep the joint lies. */
function laid(layers, { length, height, width, head, bed, recess, ...materials }) {
  if (recess >= width) throw new Error('the joint lies deeper than the brick is wide');
  const k = layers.findIndex((l) => l.kind === 'bond');
  return layers.map((l, i) => (i === k ? { ...l, unit: [length + head, height + bed, head, bed], thickness: width, recess, ...materials } : l));
}

/**
 * The solids and the cut of a build-up. `lay` is wall or floor; `face` draws the
 * front instead of the cut, as for a brick pattern. The cut of a wall is its plan
 * halfway up; that of a floor stands on its edge, with the top above.
 */
export function buildUp({ lay = 'wall', face = false, layers: given }, { length, height, spacing, brick }) {
  const layers = brick ? laid(given, brick) : given;
  const total = layers.reduce((sum, l) => sum + l.thickness, 0);
  if (!(length > 0 && height > 0 && total > 0)) throw new Error('needs layers, a length and a height');
  const floor = lay === 'floor';
  const solids = [];
  const profiles = [];
  const loop = (a, b, c, d) => (floor ? [[a, -d, 0], [b, -d, 0], [b, -c, 0], [a, -c, 0]] : [[a, c - total / 2, 0], [b, c - total / 2, 0], [b, d - total / 2, 0], [a, d - total / 2, 0]]);
  let at = 0;
  let rank = 0;
  layers.forEach((layer, k) => {
    const parts = partsOf(layer, { length, height, spacing }, `laag-${k + 1}`);
    const filled = parts.some((p) => p.filling);
    for (const p of parts) {
      const common = { material: p.material, model: true, part: { ifc: p.ifc }, rank: rank + (filled && !p.filling ? 1 : 0) };
      const place = ([a, b, c, d, e, f]) => (floor ? [a, b, c, d, -at - f, -at - e] : [a, b, at + e - total / 2, at + f - total / 2, c, d]);
      if (p.boxes?.length) solids.push({ ...common, kind: 'blocks', id: p.id, ...(p.single ? { single: true } : {}), boxes: p.boxes.map(place) });
      if (p.shapes && !floor) throw new Error('paving lies flat');
      const flat = (points) => points.map(([u, v]) => [u, v, 0]);
      for (const [i, shape] of (p.shapes ?? []).entries()) solids.push({ ...common, kind: 'extrusion', id: `${p.id}-${i + 1}`, axis: 'z', outline: flat(shape), ...(p.holes ? { holes: p.holes[i].map(flat) } : {}), x0: -at - layer.thickness, length: layer.thickness });
      for (const [i, outline] of (p.channels ?? []).entries()) solids.push({ ...common, kind: 'extrusion', id: `${p.id}-${i + 1}`, axis: 'z', outline: outline.map(([u, w]) => [u, at + w - total / 2, 0]), x0: p.from, length: p.to - p.from });
      if (face) continue;
      const cut = (loops) => profiles.push(...loops.map((l) => ({ layer: 'section', material: p.material, loops: [l] })));
      if (p.cut) { cut(p.cut.map(([a, b]) => loop(a, b, at, at + layer.thickness))); continue; }
      cut((p.boxes ?? []).filter(([, , c, d]) => c < height / 2 + EPS && d > height / 2 + EPS).map(([a, b, , , e, f]) => loop(a, b, at + e, at + f)));
      cut((p.channels ?? []).map((outline) => outline.map(([u, w]) => [u, at + w - total / 2, 0])));
    }
    if (parts.length) rank += filled ? 2 : 1;
    at += layer.thickness;
  });
  // The front of a pattern: the joints as one area, with the bricks on it.
  if (face) {
    const [bricks, joints] = partsOf(layers[0], { length, height, spacing }, 'laag-1');
    profiles.push({ layer: 'section', plain: true, material: joints.material, loops: [[[0, 0, 0], [length, 0, 0], [length, height, 0], [0, height, 0]]] },
      ...bricks.boxes.map(([a, b, c, d]) => ({ layer: 'section', plain: true, material: bricks.material, loops: [[[a, c, 0], [b, c, 0], [b, d, 0], [a, d, 0]]] })));
  }
  return { solids, profiles };
}

/** The build-up opened in steps, so that every layer shows: the first layer is the shortest, the last keeps its length. */
export function opened(solids) {
  const layered = solids.filter((s) => s.rank !== undefined);
  const last = Math.max(0, ...layered.map((s) => s.rank));
  if (!last) return solids;
  const length = Math.max(...layered.flatMap((s) => (s.boxes ? s.boxes.map((b) => b[1]) : s.outline.map((p) => p[0]))));
  return solids.flatMap((s) => {
    if (s.rank === undefined) return [s];
    const end = length * (0.22 + (0.78 * s.rank) / last);
    if (s.boxes) {
      const boxes = s.boxes.filter((b) => b[0] < end - EPS).map((b) => [b[0], Math.min(b[1], end), ...b.slice(2)]);
      return boxes.length ? [{ ...s, boxes }] : [];
    }
    return Math.max(...s.outline.map((p) => p[0])) <= end + EPS ? [s] : [];
  });
}
