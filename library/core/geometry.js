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
        if (edges.some(([c, d]) => ![c, d].includes(hole[h]) && ![c, d].includes(ring[r]) && crosses(a, b, points[c], points[d]))) continue;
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

/** Mesh of one solid, in millimetres. */
export function meshOf(solid) {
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

/**
 * 2D linework: a profile or the section of an extrusion, or the front view of boxes with
 * the horizontal section below it. That section is taken halfway up the first
 * pane of glass, or halfway up the whole when there is no glass.
 */
export function lineworkOf(solids, profiles = []) {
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
