// Outlines are counter-clockwise lists of [x, y, bulge] in millimetres. A bulge
// is tan(angle / 4) of the arc to the next point, as in CAD polylines.
const ARC_STEPS = 6;

/** Replace arcs by short straight pieces. */
export function flatten(outline, steps = ARC_STEPS) {
  return outline.flatMap(([x1, y1, bulge = 0], index) => {
    if (!bulge) return [[x1, y1]];
    const [x2, y2] = outline[(index + 1) % outline.length];
    const offset = (1 - bulge * bulge) / (4 * bulge);
    const cx = (x1 + x2) / 2 - (y2 - y1) * offset;
    const cy = (y1 + y2) / 2 + (x2 - x1) * offset;
    const start = Math.atan2(y1 - cy, x1 - cx);
    const radius = Math.hypot(x1 - cx, y1 - cy);
    const sweep = 4 * Math.atan(bulge);
    return Array.from({ length: steps }, (_, i) => {
      const angle = start + (sweep * i) / steps;
      return i === 0 ? [x1, y1] : [cx + radius * Math.cos(angle), cy + radius * Math.sin(angle)];
    });
  });
}

const cross = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);

/** Ear clipping for a simple counter-clockwise polygon. */
export function triangulate(points) {
  const left = points.map((_, i) => i);
  const triangles = [];
  while (left.length > 3) {
    const ear = left.findIndex((current, i) => {
      const before = left[(i + left.length - 1) % left.length];
      const after = left[(i + 1) % left.length];
      const [a, b, c] = [points[before], points[current], points[after]];
      if (cross(a, b, c) <= 1e-9) return false;
      return !left.some((other) => {
        if (other === before || other === current || other === after) return false;
        const p = points[other];
        // A point at a corner of the ear, as the two sides of a cut have, is not inside it.
        if ([a, b, c].some((q) => Math.abs(q[0] - p[0]) < 1e-9 && Math.abs(q[1] - p[1]) < 1e-9)) return false;
        return cross(a, b, p) >= -1e-9 && cross(b, c, p) >= -1e-9 && cross(c, a, p) >= -1e-9;
      });
    });
    if (ear < 0) {
      // A point on a straight line between its neighbours carries no triangle: leave it out.
      const flat = left.findIndex((current, i) => Math.abs(cross(points[left[(i + left.length - 1) % left.length]], points[current], points[left[(i + 1) % left.length]])) <= 1e-9);
      if (flat < 0) throw new Error('Outline cannot be divided into triangles');
      left.splice(flat, 1);
      continue;
    }
    triangles.push([left[(ear + left.length - 1) % left.length], left[ear], left[(ear + 1) % left.length]]);
    left.splice(ear, 1);
  }
  triangles.push(left);
  return triangles;
}

/** Whether the segments a-b and c-d cross each other somewhere between their ends. */
const crosses = (a, b, c, d) => cross(a, b, c) * cross(a, b, d) < -1e-12 && cross(c, d, a) * cross(c, d, b) < -1e-12;

/** Whether p lies on the segment a-b, between its ends. */
const touches = (a, b, p) => Math.abs(cross(a, b, p)) < 1e-9 && (p[0] - a[0]) * (p[0] - b[0]) + (p[1] - a[1]) * (p[1] - b[1]) < -1e-9;

/** Whether p lies on the inner side of the corner a-b-c of a counter-clockwise polygon; a corner can occur twice, once per side of a cut. */
const opensTo = (a, b, c, p) => (cross(a, b, c) > 0 ? cross(a, b, p) > 0 && cross(b, c, p) > 0 : cross(a, b, p) > 0 || cross(b, c, p) > 0);

/**
 * One polygon of an outline and its holes: each hole is joined to the outline
 * by a cut that crosses nothing. Returns indices into the given points; a cut
 * is walked twice, so an index can occur twice.
 */
function joined(loops, points) {
  let ring = loops[0];
  for (const hole of loops.slice(1)) {
    const edges = [ring, ...loops.slice(1)].flatMap((loop) => loop.map((p, i) => [p, loop[(i + 1) % loop.length]]));
    let best = null;
    for (let h = 0; h < hole.length; h += 1) {
      for (let r = 0; r < ring.length; r += 1) {
        const [a, b] = [points[hole[h]], points[ring[r]]];
        const far = Math.hypot(a[0] - b[0], a[1] - b[1]);
        if (best && far >= best.far) continue;
        if (!opensTo(points[ring[(r + ring.length - 1) % ring.length]], b, points[ring[(r + 1) % ring.length]], a)) continue;
        if (edges.some(([c, d]) => ![c, d].includes(hole[h]) && ![c, d].includes(ring[r]) && (crosses(a, b, points[c], points[d]) || touches(a, b, points[c])))) continue;
        best = { h, r, far };
      }
    }
    if (!best) throw new Error('A hole cannot be joined to its outline');
    ring = [...ring.slice(0, best.r + 1), ...hole.slice(best.h), ...hole.slice(0, best.h + 1), ...ring.slice(best.r)];
  }
  return ring;
}

/**
 * Closed mesh of an extrusion along +x; the outline lies in the y-z plane.
 * Holes run clockwise and go all the way through.
 */
function prism(outline, length, holes = []) {
  const loops = [outline, ...holes].map((loop) => flatten(loop));
  const flat = loops.flat();
  const n = flat.length;
  const points = [...flat.map(([y, z]) => [0, y, z]), ...flat.map(([y, z]) => [length, y, z])];
  let start = 0;
  const indexed = loops.map((loop) => { const ids = loop.map((_, i) => start + i); start += loop.length; return ids; });
  const ring = holes.length ? joined(indexed, flat) : indexed[0];
  const caps = triangulate(ring.map((i) => flat[i])).map((t) => t.map((i) => ring[i]));
  const faces = [...caps.map(([a, b, c]) => [a, c, b]), ...caps.map((t) => t.map((i) => i + n))];
  for (const ids of indexed) {
    ids.forEach((i, k) => {
      const j = ids[(k + 1) % ids.length];
      faces.push([i, j, j + n], [i, j + n, i + n]);
    });
  }
  return { points, faces };
}

const TURNS = 24;
const around = Array.from({ length: TURNS }, (_, k) => [Math.cos((2 * Math.PI * k) / TURNS), Math.sin((2 * Math.PI * k) / TURNS)]);

/** The line of a bar: its corners rounded with radius r, as short pieces, and its true length. */
export function centreline(corners, r, name = 'bar') {
  const points = [corners[0]];
  let length = 0;
  let from = corners[0];
  let used = 0;
  const unit = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < 1e-9) throw new Error(`Node "${name}": two corners are the same`); return [(b[0] - a[0]) / l, (b[1] - a[1]) / l, l]; };
  for (let i = 1; i < corners.length - 1; i += 1) {
    const [a, b] = [unit(corners[i - 1], corners[i]), unit(corners[i], corners[i + 1])];
    const turn = Math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]);
    if (Math.abs(turn) < 1e-9) continue;
    const cut = r * Math.tan(Math.abs(turn) / 2);
    if (cut + used > a[2] + 1e-6 || cut > b[2] + 1e-6) throw new Error(`Node "${name}": no room for the bend`);
    const start = [corners[i][0] - a[0] * cut, corners[i][1] - a[1] * cut];
    length += Math.hypot(start[0] - from[0], start[1] - from[1]) + r * Math.abs(turn);
    const side = Math.sign(turn);
    const centre = [start[0] - a[1] * r * side, start[1] + a[0] * r * side];
    const steps = Math.max(2, Math.ceil(Math.abs(turn) / (Math.PI / 16)));
    for (let k = 0; k <= steps; k += 1) {
      const angle = (turn * k) / steps;
      const [dx, dy] = [start[0] - centre[0], start[1] - centre[1]];
      points.push([centre[0] + dx * Math.cos(angle) - dy * Math.sin(angle), centre[1] + dx * Math.sin(angle) + dy * Math.cos(angle)]);
    }
    from = points.at(-1);
    used = cut;
  }
  const last = corners.at(-1);
  length += Math.hypot(last[0] - from[0], last[1] - from[1]);
  points.push(last);
  return { points: points.filter((p, i) => i === 0 || Math.hypot(p[0] - points[i - 1][0], p[1] - points[i - 1][1]) > 1e-6), length };
}

const signedArea = (loop) => loop.reduce((sum, [x1, y1], i) => { const [x2, y2] = loop[(i + 1) % loop.length]; return sum + (x1 * y2 - x2 * y1) / 2; }, 0);

function turned({ section }) {
  const loop = signedArea(section) > 0 ? section : [...section].reverse();
  const points = [];
  const rings = loop.map(([x, r]) => {
    const first = points.length;
    if (r < 1e-9) { points.push([x, 0, 0]); return () => first; }
    points.push(...around.map(([c, s]) => [x, r * c, r * s]));
    return (k) => first + (k % TURNS);
  });
  const faces = [];
  loop.forEach(([, r], i) => {
    const j = (i + 1) % loop.length;
    if (r < 1e-9 && loop[j][1] < 1e-9) return;
    for (let k = 0; k < TURNS; k += 1) {
      const [a, b, c, d] = [rings[i](k), rings[j](k), rings[j](k + 1), rings[i](k + 1)];
      if (a !== d) faces.push([a, c, d]);
      if (b !== c) faces.push([a, b, c]);
    }
  });
  return { points, faces };
}

/** Directions square to a line in its plane, halfway the bend at each corner. */
function normals(line) {
  return line.map((p, i) => {
    const [a, b] = [line[Math.max(0, i - 1)], line[Math.min(line.length - 1, i + 1)]];
    const unit = ([x, y]) => { const l = Math.hypot(x, y) || 1; return [x / l, y / l]; };
    const [u, v] = [unit([p[0] - a[0], p[1] - a[1]]), unit([b[0] - p[0], b[1] - p[1]])];
    const [tx, ty] = unit([u[0] + v[0], u[1] + v[1]]);
    return [-ty, tx];
  });
}

/** Radii along a bar: even, or growing evenly to its end. */
function radiiOf({ points, d, di, dEnd = d, diEnd = di }) {
  const way = [0];
  for (let i = 1; i < points.length; i += 1) way.push(way[i - 1] + Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]));
  const at = (from, to) => way.map((w) => (from + ((to - from) * w) / way.at(-1)) / 2);
  return { outside: at(d, dEnd), inside: at(di, diEnd) };
}

function bent(bar) {
  const { points: line, di, y } = bar;
  const { outside, inside } = radiiOf(bar);
  const across = normals(line);
  const points = [];
  const tube = (radii) => line.map(([x, z], i) => {
    const r = radii[i];
    const first = points.length;
    points.push(...around.map(([c, s]) => [x + across[i][0] * r * c, y + r * s, z + across[i][1] * r * c]));
    return (k) => first + (k % TURNS);
  });
  const outer = tube(outside);
  const inner = di > 0 ? tube(inside) : null;
  const faces = [];
  const quad = (a, b, c, e) => faces.push([a, c, b], [a, e, c]);
  const ends = inner ?? [0, line.length - 1].map((i) => { points.push([line[i][0], y, line[i][1]]); const at = points.length - 1; return () => at; });
  const [head, tail] = [ends[0], ends.at(-1)];
  for (let k = 0; k < TURNS; k += 1) {
    for (let i = 0; i < line.length - 1; i += 1) {
      quad(outer[i](k), outer[i](k + 1), outer[i + 1](k + 1), outer[i + 1](k));
      if (inner) quad(inner[i](k + 1), inner[i](k), inner[i + 1](k), inner[i + 1](k + 1));
    }
    const [first, last] = [outer[0], outer.at(-1)];
    if (inner) {
      quad(first(k + 1), first(k), head(k), head(k + 1));
      quad(last(k), last(k + 1), tail(k + 1), tail(k));
    } else faces.push([first(k), first(k + 1), head(k)], [last(k + 1), last(k), tail(k)]);
  }
  return { points, faces };
}

/** The exact volume of a solid in mm3; round parts are not counted as the polygons of their mesh. */
export function solidVolume(solid) {
  if (solid.kind === 'bar') {
    const { d, di, dEnd = d, diEnd = di, length } = solid;
    const cone = (a, b) => (Math.PI * (a * a + a * b + b * b)) / 12;
    return (cone(d, dEnd) - cone(di, diEnd)) * length;
  }
  if (solid.kind === 'turn') {
    // Guldin: the area of the half section times the way of its centre of gravity.
    const { section } = solid;
    const moment = section.reduce((sum, [x1, r1], i) => { const [x2, r2] = section[(i + 1) % section.length]; return sum + ((r1 + r2) * (x1 * r2 - x2 * r1)) / 6; }, 0);
    return Math.abs(2 * Math.PI * moment);
  }
  return Math.abs(volumeOf(meshOf(solid)));
}

/** Mesh of one solid, in millimetres. */
export function meshOf(solid) {
  if (solid.kind === 'turn') return turned(solid);
  if (solid.kind === 'bar') return bent(solid);
  const { x0 = 0, x1, y0, y1, z0, z1 } = solid;
  const { points, faces } = solid.kind === 'extrusion'
    ? prism(solid.outline, solid.length, solid.holes)
    : prism([[y0, z0], [y1, z0], [y1, z1], [y0, z1]], x1 - x0);
  // An extrusion that stands up has its outline in the x-y plane and its length along z.
  if (solid.axis === 'z') return { points: points.map(([x, y, z]) => [y, z, x + x0]), faces };
  return { points: points.map(([x, y, z]) => [x + x0, y, z]), faces };
}

/** Signed volume; positive when all faces point outwards. */
export function volumeOf({ points, faces }) {
  return faces.reduce((sum, [a, b, c]) => {
    const [p, q, r] = [points[a], points[b], points[c]];
    return sum + (p[0] * (q[1] * r[2] - q[2] * r[1])
      - p[1] * (q[0] * r[2] - q[2] * r[0])
      + p[2] * (q[0] * r[1] - q[1] * r[0])) / 6;
  }, 0);
}

const rectangle = (x0, y0, x1, y1) => [[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0]];

const circle = (y, z, r) => [[y - r, z, 1], [y + r, z, 1]];

/**
 * Embedded parts: seen from the side, with the bore of tubes and sockets shown, and to
 * the left what shows from the face of the concrete, marked as a second view.
 */
function embedded(solids) {
  const side = [];
  const face = [];
  const holes = [];
  for (const s of solids) {
    const add = (outline, extra = {}) => side.push({ layer: 'elevation', outline, group: `side-${s.id}`, ...extra });
    if (s.kind === 'turn') {
      const mirrored = s.section.map(([x, r]) => [x, -r, 0]).reverse();
      const top = s.section.map(([x, r]) => [x, r, 0]);
      if (s.section.some(([, r]) => r < 1e-9)) {
        // A massive part: one outline, without its axis.
        const from = s.section.findIndex(([, r], i) => r >= 1e-9 && s.section.at(i - 1)[1] < 1e-9);
        const half = [...s.section.slice(from), ...s.section.slice(0, from)].filter(([, r]) => r >= 1e-9);
        add([...half.map(([x, r]) => [x, r, 0]), ...half.reverse().map(([x, r]) => [x, -r, 0])]);
      } else { add(top); add(mirrored); }
      const radii = s.section.map(([, r]) => r);
      for (const r of new Set([Math.max(...radii), Math.min(...radii)])) if (r > 1e-9) face.push(circle(0, 0, r));
    } else if (s.kind === 'bar') {
      const across = normals(s.points);
      const { outside, inside } = radiiOf(s);
      const band = (radii) => [...s.points.map(([x, z], i) => [x + across[i][0] * radii[i], z + across[i][1] * radii[i], 0]), ...s.points.map(([x, z], i) => [x - across[i][0] * radii[i], z - across[i][1] * radii[i], 0]).reverse()];
      // Bars behind each other are one line on the side view.
      if (!side.some((l) => l.points === s.points)) for (const radii of [outside, inside]) if (radii[0] > 0) add(band(radii), { points: s.points });
      const zs = s.points.map((p) => p[1]);
      const [low, high, r] = [Math.min(...zs), Math.max(...zs), Math.max(...outside)];
      face.push(high - low < 1e-6 ? circle(s.y, low, r) : [[s.y - r, low, 0], [s.y + r, low, 0], [s.y + r, high, 0], [s.y - r, high, 0]]);
    } else if (s.kind === 'extrusion') {
      const zs = flatten(s.outline).map((p) => p[1]);
      add(rectangle(s.x0 ?? 0, Math.min(...zs), (s.x0 ?? 0) + s.length, Math.max(...zs)));
      face.push(s.outline);
      holes.push(...(s.holes ?? []));
    } else {
      add(rectangle(s.x0, s.z0, s.x1, s.z1));
      face.push(rectangle(s.y0, s.z0, s.y1, s.z1));
    }
  }
  const left = Math.min(...side.flatMap((l) => l.outline.map((p) => p[0])));
  const right = Math.max(...face.flatMap((o) => flatten(o, 24).map((p) => p[0])));
  const high = Math.max(...face.flatMap((o) => flatten(o, 24).map((p) => p[1]))) - Math.min(...face.flatMap((o) => flatten(o, 24).map((p) => p[1])));
  const shift = left - right - Math.max(40, high * 0.4);
  return [
    ...side.map(({ points, ...line }) => line),
    ...[...face, ...holes].map((outline, i) => ({ layer: 'elevation', view: 'face', group: `face-${i}`, outline: outline.map(([y, z, bulge = 0]) => [y + shift, z, bulge]) })),
  ];
}

/**
 * 2D linework: a profile or the section of an extrusion, or the front view of boxes with
 * the horizontal section below it. That section is taken halfway up the first
 * pane of glass, or halfway up the whole when there is no glass.
 */
export function lineworkOf(solids, profiles = []) {
  if (solids.some((s) => s.kind === 'turn' || s.kind === 'bar' || s.embedded)) return embedded(solids);
  const lines = [
    ...profiles.flatMap((p) => p.loops.map((outline) => ({ layer: p.layer ?? 'section', outline, group: p.id, ...(p.open ? { open: true } : {}), ...(p.hatch ? { hatch: p.hatch } : {}) }))),
    ...solids.filter((s) => s.kind === 'extrusion').flatMap((s) => [s.outline, ...(s.holes ?? [])].map((outline) => ({ layer: 'section', outline, group: `solid-${s.id}` }))),
  ];
  const boxes = solids.filter((s) => s.kind === 'box');
  if (!boxes.length) return lines;
  // A member built from parts that all run its whole length is drawn as its cross-section.
  const span = (s) => [s.x0 ?? 0, s.kind === 'box' ? s.x1 : (s.x0 ?? 0) + s.length];
  const [from, to] = span(solids[0]);
  if (solids.some((s) => s.part) && solids.every((s) => Math.abs(span(s)[0] - from) < 1e-6 && Math.abs(span(s)[1] - to) < 1e-6)) {
    return [...lines, ...boxes.map((s) => ({ layer: 'section', outline: rectangle(s.y0, s.z0, s.y1, s.z1) }))];
  }
  for (const s of boxes) {
    lines.push({ layer: s.material === 'glass' ? 'glass' : 'elevation', outline: rectangle(s.x0, s.z0, s.x1, s.z1) });
  }
  const bottom = Math.min(...boxes.map((s) => s.z0));
  const top = Math.max(...boxes.map((s) => s.z1));
  const back = Math.max(...boxes.map((s) => s.y1));
  const pane = boxes.find((s) => s.material === 'glass');
  const cut = pane ? (pane.z0 + pane.z1) / 2 : (bottom + top) / 2;
  const shift = bottom - back - 250;
  for (const s of boxes.filter((box) => box.z0 < cut && box.z1 > cut)) {
    lines.push({
      layer: s.material === 'glass' ? 'glass' : 'section',
      outline: rectangle(s.x0, s.y0 + shift, s.x1, s.y1 + shift),
    });
  }
  return lines;
}
