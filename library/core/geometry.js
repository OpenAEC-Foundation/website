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
        return cross(a, b, p) >= -1e-9 && cross(b, c, p) >= -1e-9 && cross(c, a, p) >= -1e-9;
      });
    });
    if (ear < 0) throw new Error('Outline cannot be divided into triangles');
    triangles.push([left[(ear + left.length - 1) % left.length], left[ear], left[(ear + 1) % left.length]]);
    left.splice(ear, 1);
  }
  triangles.push(left);
  return triangles;
}

/** Closed mesh of an extrusion along +x; the outline lies in the y-z plane. */
function prism(outline, length) {
  const flat = flatten(outline);
  const n = flat.length;
  const points = [...flat.map(([y, z]) => [0, y, z]), ...flat.map(([y, z]) => [length, y, z])];
  const caps = triangulate(flat);
  const faces = [...caps.map(([a, b, c]) => [a, c, b]), ...caps.map((t) => t.map((i) => i + n))];
  for (let i = 0; i < n; i += 1) {
    const j = (i + 1) % n;
    faces.push([i, j, j + n], [i, j + n, i + n]);
  }
  return { points, faces };
}

/** Mesh of one solid, in millimetres. */
export function meshOf(solid) {
  const { x0 = 0, x1, y0, y1, z0, z1 } = solid;
  const { points, faces } = solid.kind === 'extrusion'
    ? prism(solid.outline, solid.length)
    : prism([[y0, z0], [y1, z0], [y1, z1], [y0, z1]], x1 - x0);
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
    ...solids.filter((s) => s.kind === 'extrusion').map((s) => ({ layer: 'section', outline: s.outline })),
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
