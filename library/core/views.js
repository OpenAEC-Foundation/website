// Views of a model on the sheet: seen from above, from the front and from the
// side, with the lines that lie behind something left out. The model is the
// base; a component that only has a cross-section gets a body from it first.
import { flatten, lineworkOf, meshOf } from './geometry.js';

/** The views; right and up are the directions on the sheet, and what has the larger depth lies in front. */
export const VIEWS = {
  top: { right: ([x]) => x, up: ([, y]) => y, depth: ([, , z]) => z },
  front: { right: ([x]) => x, up: ([, , z]) => z, depth: ([, y]) => -y },
  side: { right: ([, y]) => -y, up: ([, , z]) => z, depth: ([x]) => -x },
};
// Faces that meet at a smaller angle than this belong to one round surface.
const CREASE = Math.cos((32 * Math.PI) / 180);

/** The length over which a cross-section is drawn out to a body, in millimetres. */
export const BODY_LENGTH = 1000;

// The floors name their materials in general; the library has them as these.
const NAMES = { concrete: 'beton-prefab', insulation: 'isolatie-eps' };

/** Whether a component stands up: its section is a plan, drawn out upwards. */
export const stands = (family) => family.identity.category === 'walls' || family.classification.some((c) => c.code === 'IfcWall');

/** Where lugs lie along a floor: one at each end, and more between them at most `pitch` apart. */
export function lugPlaces({ length: lug, pitch }, length) {
  if (length <= lug) return [[0, length]];
  const count = Math.max(1, Math.ceil((length - lug) / pitch - 1e-9));
  return Array.from({ length: count + 1 }, (_, i) => { const x = ((length - lug) * i) / count; return [x, x + lug]; });
}

/**
 * The solids of a component. One that is only a cross-section is drawn out over
 * `length`: a wall stands up, anything else lies along x.
 */
export function bodyOf({ solids, profiles, values }, family, length = BODY_LENGTH) {
  const known = (name) => NAMES[name] ?? name;
  if (solids.length) return solids;
  const up = stands(family);
  const balls = profiles.filter((p) => p.ball).map((p) => p.ball);
  if (balls.length) {
    // The element as it comes to the site: the plate with the balls on it, without the concrete cast later.
    const plate = profiles.find((p) => !p.open && known(p.material) === 'beton-prefab');
    const [ys, zs] = [0, 1].map((i) => plate.loops[0].map((c) => c[i]));
    const slab = { kind: 'box', id: 'plate', material: 'beton-prefab', x0: 0, x1: length, y0: Math.min(...ys), y1: Math.max(...ys), z0: Math.min(...zs), z1: Math.max(...zs) };
    const half = (d) => Array.from({ length: 17 }, (_, i) => [-(d / 2) * Math.cos((i * Math.PI) / 16), i % 16 ? (d / 2) * Math.sin((i * Math.PI) / 16) : 0]);
    return [slab, ...balls.flatMap(({ y, z, d, step }, i) => {
      const count = Math.max(1, Math.floor(length / step));
      return Array.from({ length: count }, (_, k) => ({ kind: 'turn', id: `ball-${i + 1}-${k + 1}`, material: 'plastic', at: [y, z], section: half(d).map(([x, r]) => [x + length / 2 + (k - (count - 1) / 2) * step, r]) }));
    })];
  }
  const lugs = profiles.filter((p) => p.lug).flatMap((p) => {
    const places = lugPlaces(p.lug, length);
    const piece = (id, material, [from, to]) => ({ kind: 'extrusion', id: `${p.id}-${id}`, material, outline: p.loops[0], length: to - from, x0: from });
    // Between the lugs the insulation goes on under the rib.
    return [...places.map((place, i) => piece(`lug-${i + 1}`, known(p.material), place)),
      ...places.slice(1).map(([to], i) => [places[i][1], to]).filter(([from, to]) => to - from > 1e-6).map((gap, i) => piece(`fill-${i + 1}`, known('insulation'), gap))];
  });
  // Boards that lie across follow each other along the length.
  const across = profiles.filter((p) => p.across).flatMap((p) => {
    const count = Math.max(1, Math.round(length / p.across));
    const width = length / count;
    return Array.from({ length: count }, (_, i) => ({ kind: 'extrusion', id: `${p.id}-${i + 1}`, material: p.material, outline: p.loops[0], length: width, x0: i * width, shade: i % 2, ...(up ? { axis: 'z' } : {}) }));
  });
  return [...lugs, ...across, ...profiles.filter((p) => !p.open && !p.lug && !p.across).map((p) => ({
    kind: 'extrusion', id: `${p.id}-body`, material: known(p.material ?? values?.material ?? family.identity.material ?? 'generiek'),
    outline: p.loops[0], ...(p.loops.length > 1 ? { holes: p.loops.slice(1) } : {}), length, x0: 0, ...(p.shade ? { shade: p.shade } : {}), ...(up ? { axis: 'z' } : {}),
  }))];
}

/** Where round parts have their centre lines, as lines in space. */
function centreLines(solids) {
  const lines = [];
  // A moulded thing such as a toilet has no centre lines, nor has a part that was put beside the axis.
  if (solids.some((s) => s.kind === 'loft' || s.quarter || s.move)) return lines;
  const upright = solids.filter((s) => s.views && ['turn', 'sweep'].includes(s.kind));
  if (upright.length) {
    const zs = solids.flatMap((s) => meshOf(s).points.map((p) => p[2]));
    const [low, high] = zs.reduce(([a, b], z) => [Math.min(a, z), Math.max(b, z)], [Infinity, -Infinity]);
    return [[[0, 0, low], [0, 0, high]]];
  }
  const turns = solids.filter((s) => s.kind === 'turn' && !s.at);
  if (turns.length) {
    const xs = [...turns.flatMap((s) => s.section.map((p) => p[0])), ...solids.filter((s) => s.embedded).flatMap((s) => [s.x0 ?? 0, (s.x0 ?? 0) + s.length])];
    lines.push([[Math.min(...xs), 0, 0], [Math.max(...xs), 0, 0]]);
  }
  for (const s of solids) if (s.kind === 'bar') lines.push(s.points.map(([x, z]) => [x, s.y, z]));
  return lines;
}

/** The lines and the visible faces of the solids in one view. */
export function viewOf(solids, name) {
  const { right, up, depth } = VIEWS[name];
  const flat = (p) => [right(p), up(p), depth(p)];
  const covers = [];
  const edges = [];
  const faces = [];
  for (const solid of solids) {
    const clear = solid.material === 'glass';
    const demolished = Boolean(solid.phase?.demolished);
    const { points, faces: triangles } = meshOf(solid, 2, false);
    const at = points.map(flat);
    const keys = new Map();
    const corner = points.map((p) => { const key = p.map((v) => Math.round(v * 1e3)).join(); if (!keys.has(key)) keys.set(key, keys.size); return keys.get(key); });
    const sides = new Map();
    for (const t of triangles) {
      const [a, b, c] = t.map((i) => at[i]);
      const [p, q, r] = t.map((i) => points[i]);
      const [u, v] = [q.map((n, i) => n - p[i]), r.map((n, i) => n - p[i])];
      const cross = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
      const length = Math.hypot(...cross);
      if (length < 1e-9) continue;
      const normal = cross.map((n) => n / length);
      const facing = depth(normal);
      if (facing > 1e-6) { faces.push({ outline: [a, b, c].map(([x, y]) => [x, y]), clear, ...(demolished ? { demolished } : {}) }); if (!clear) covers.push([a, b, c]); }
      t.forEach((i, k) => {
        const j = t[(k + 1) % 3];
        const key = [corner[i], corner[j]].sort((m, n) => m - n).join();
        const side = sides.get(key);
        if (side) side.push({ normal, facing }); else { sides.set(key, [{ normal, facing }]); edges.push({ ends: [at[i], at[j]], sides: sides.get(key) }); }
      });
    }
  }
  const all = edges.flatMap((e) => e.ends);
  const [xs, ys] = [all.map((p) => p[0]), all.map((p) => p[1])];
  const least = (values) => values.reduce((m, v) => Math.min(m, v), Infinity);
  const most = (values) => values.reduce((m, v) => Math.max(m, v), -Infinity);
  const [x0, y0] = [least(xs), least(ys)];
  const size = Math.max(most(xs) - x0, most(ys) - y0) || 1;
  // Finer cells for a model with many parts, so that a cell never holds many faces.
  const cells = Math.max(48, Math.min(512, Math.round(Math.sqrt(covers.length))));
  const cell = (v, from) => Math.max(0, Math.min(cells - 1, Math.floor(((v - from) / size) * cells)));
  const grid = new Map();
  for (const triangle of covers) {
    const [tx, ty] = [triangle.map((p) => p[0]), triangle.map((p) => p[1])];
    for (let i = cell(Math.min(...tx), x0); i <= cell(Math.max(...tx), x0); i += 1) {
      for (let j = cell(Math.min(...ty), y0); j <= cell(Math.max(...ty), y0); j += 1) {
        const key = i * cells + j;
        if (grid.has(key)) grid.get(key).push(triangle); else grid.set(key, [triangle]);
      }
    }
  }
  const slack = size * 1e-4;
  const hidden = ([x, y, z]) => (grid.get(cell(x, x0) * cells + cell(y, y0)) ?? []).some(([a, b, c]) => {
    const area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
    if (Math.abs(area) < 1e-9) return false;
    const u = ((b[0] - x) * (c[1] - y) - (b[1] - y) * (c[0] - x)) / area;
    const v = ((c[0] - x) * (a[1] - y) - (c[1] - y) * (a[0] - x)) / area;
    const w = 1 - u - v;
    return u > -1e-6 && v > -1e-6 && w > -1e-6 && u * a[2] + v * b[2] + w * c[2] > z + slack;
  });
  const lines = [];
  const drawn = new Set();
  for (const { ends: [a, b], sides } of edges) {
    if (!sides.some((s) => s.facing > 1e-6)) continue;
    const sharp = sides.some((s) => s.normal.reduce((sum, n, i) => sum + n * sides[0].normal[i], 0) <= CREASE);
    const outer = sides.some((s) => s.facing <= 1e-6);
    if (!sharp && !outer) continue;
    const length = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (length < size * 1e-5) continue;
    const key = [a, b].map((p) => `${Math.round(p[0] * 100)},${Math.round(p[1] * 100)}`).sort().join(';');
    const count = Math.max(1, Math.ceil((length / size) * 80));
    const point = (t) => a.map((v, i) => v + (b[i] - v) * t);
    let from = null;
    const close = (to) => { if (from !== null) { lines.push([point(from).slice(0, 2), point(to).slice(0, 2)]); drawn.add(key); } from = null; };
    if (drawn.has(key)) continue;
    for (let k = 0; k < count; k += 1) {
      if (hidden(point((k + 0.5) / count))) close(k / count); else from ??= k / count;
    }
    close(1);
  }
  const over = size * 0.04;
  const axes = centreLines(solids).flatMap((line) => {
    const path = line.map((p) => flat(p).slice(0, 2)).filter((p, i, list) => !i || Math.hypot(p[0] - list[i - 1][0], p[1] - list[i - 1][1]) > 1e-6);
    // Seen along its length a centre line is a cross.
    if (path.length < 2) { const [[x, y]] = path; const r = Math.min(size, 4 * over); return [[[x - r, y], [x + r, y]], [[x, y - r], [x, y + r]]]; }
    const beyond = (p, q) => { const l = Math.hypot(p[0] - q[0], p[1] - q[1]); return [p[0] + ((p[0] - q[0]) * over) / l, p[1] + ((p[1] - q[1]) * over) / l]; };
    return [[beyond(path[0], path[1]), ...path.slice(1, -1), beyond(path.at(-1), path.at(-2))]];
  });
  return {
    faces,
    lines: [...lines.map((outline) => ({ layer: 'elevation', open: true, outline })), ...axes.map((outline) => ({ layer: 'axis', open: true, outline }))],
  };
}

/**
 * The own drawing of a component. A frame built from profiles is drawn as seen
 * from outside, with the horizontal section through its lowest panes under it.
 * A part that is seen and not cut gets its front, with the view from above below it.
 */
export function drawingOf(solids, profiles = []) {
  if (solids.some((s) => s.views)) {
    const points = solids.flatMap((s) => meshOf(s).points);
    const [zs, ys] = [points.map((p) => p[2]), points.map((p) => p[1])];
    const [front, top] = ['front', 'top'].map((name) => viewOf(solids, name).lines);
    // The gap goes with the size of the part, so that a small one does not lie far from its plan.
    const shift = Math.min(...zs) - Math.max(...ys) - Math.min(250, Math.max(20, 0.25 * (Math.max(...zs) - Math.min(...zs))));
    // What a later phase takes away is an area of its own under the lines.
    const gone = solids.filter((s) => s.phase?.demolished).flatMap((s) => {
      const xs = flatten(s.outline).map((p) => p[0]);
      const [x0, x1] = [Math.min(...xs), Math.max(...xs)];
      return [{ layer: 'demolished', view: 'front', outline: [[x0, s.x0, 0], [x1, s.x0, 0], [x1, s.x0 + s.length, 0], [x0, s.x0 + s.length, 0]] }];
    });
    return [...gone, ...front.map((l) => ({ ...l, view: 'front' })), ...top.map((l) => ({ ...l, outline: l.outline.map(([x, y, ...rest]) => [x, y + shift, ...rest]) }))];
  }
  if (!solids.some((s) => s.kind === 'strut')) return lineworkOf(solids, profiles);
  const box = (x0, y0, x1, y1) => [[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0]];
  const panes = solids.filter((s) => s.kind === 'box');
  const lowest = panes.reduce((a, b) => (b.z0 < a.z0 ? b : a));
  const height = (lowest.z0 + lowest.z1) / 2;
  const points = solids.flatMap((s) => meshOf(s).points);
  const bottom = Math.min(...points.map((p) => p[2]));
  const shift = bottom - Math.max(...points.map((p) => p[1])) - 250;
  const cut = solids.filter((s) => (s.kind === 'box' ? s.z0 < height && s.z1 > height : s.axis === 'z' && Math.min(...s.ends[0]) < height && Math.max(...s.ends[1]) > height));
  // At the size of a whole frame a hatch would only be noise, so the section stays plain.
  return [
    ...panes.filter((s) => s.sight !== undefined && s.y0 === Math.min(...panes.map((p) => p.y0))).map((s) => ({ layer: 'glass', view: 'front', outline: box(s.x0 + s.sight, s.z0 + s.sight, s.x1 - s.sight, s.z1 - s.sight) })),
    ...viewOf(solids, 'front').lines.map((l) => ({ ...l, view: 'front' })),
    ...cut.map((s) => (s.kind === 'box'
      ? { layer: s.material === 'glass' ? 'glass' : 'section', hatch: null, outline: box(s.x0, s.y0 + shift, s.x1, s.y1 + shift) }
      : { layer: 'section', hatch: null, outline: (s.side > 0 ? s.outline : [...s.outline].reverse()).map(([u, v]) => [s.at + s.side * u, v + shift, 0]) })),
  ];
}
