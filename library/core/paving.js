// Stones of a pavement laid in a pattern, seen from above, and the cross-section of a road.
const EPS = 1e-6;

/** The part of a convex shape inside the rectangle from 0 to length and 0 to height. */
function clipped(shape, length, height) {
  let out = shape;
  for (const [axis, limit, sign] of [[0, 0, 1], [0, length, -1], [1, 0, 1], [1, height, -1]]) {
    const inside = (p) => sign * (p[axis] - limit);
    const next = [];
    out.forEach((p, i) => {
      const q = out[(i + 1) % out.length];
      const [a, b] = [inside(p), inside(q)];
      if (a >= 0) next.push(p);
      if ((a > 0 && b < 0) || (a < 0 && b > 0)) next.push([0, 1].map((k) => p[k] + ((q[k] - p[k]) * a) / (a - b)));
    });
    out = next;
    if (out.length < 3) return null;
  }
  return out;
}
const areaOf = (shape) => shape.reduce((sum, [x, y], i) => { const [u, v] = shape[(i + 1) % shape.length]; return sum + (x * v - u * y) / 2; }, 0);
const cornersOf = ([a, b, c, d]) => [[a, c], [b, c], [b, d], [a, d]];

/** The stones of a herringbone between whole numbers of modules: a stone is n modules long. */
function herringbone(n, m, long, wide, [x0, x1], [y0, y1]) {
  const out = [];
  for (let x = x0; x <= x1; x += 1) {
    for (let y = y0; y <= y1; y += 1) {
      const turn = (((x - y) % (2 * n)) + 2 * n) % (2 * n);
      if (turn === 0) out.push([x * m, x * m + long, y * m, y * m + wide]);
      if (turn === 2 * n - 1) out.push([x * m, x * m + wide, y * m, y * m + long]);
    }
  }
  return out;
}

export const LAYS = ['running', 'stack', 'elbow', 'herringbone', 'basket'];

/**
 * The stones over a length and a height, each a convex outline. `unit` is the length and
 * the width of a stone and its joint. An elbow bond lies square to the edge, a herringbone
 * under 45 degrees.
 */
export function stonesOf(lay, [long, wide, joint], length, height) {
  if (!LAYS.includes(lay)) throw new Error(`Unknown pattern "${lay}"`);
  if (!(long > 0 && wide > 0 && joint >= 0)) throw new Error('a stone needs a size');
  let shapes;
  if (lay === 'running' || lay === 'stack') {
    shapes = [];
    for (let r = 0; r * (wide + joint) < height; r += 1) {
      for (let at = lay === 'running' && r % 2 ? -(long + joint) / 2 : 0; at < length; at += long + joint) shapes.push([at, at + long, r * (wide + joint), r * (wide + joint) + wide]);
    }
    shapes = shapes.map(cornersOf);
  } else {
    // These patterns only close when the length is a whole number of widths.
    const n = Math.round((long + joint) / (wide + joint));
    const m = (long + joint) / n;
    if (n < 2 || wide > m + EPS) throw new Error('this pattern needs stones that are a whole number of times as long as they are wide');
    if (lay === 'basket') {
      shapes = [];
      const block = n * m;
      for (let i = 0; i * block < length; i += 1) for (let j = 0; j * block < height; j += 1) for (let k = 0; k < n; k += 1) {
        const [x, y] = [i * block, j * block];
        shapes.push((i + j) % 2 ? [x + k * m, x + k * m + wide, y, y + long] : [x, x + long, y + k * m, y + k * m + wide]);
      }
      shapes = shapes.map(cornersOf);
    } else if (lay === 'elbow') {
      shapes = herringbone(n, m, long, wide, [-n, Math.ceil(length / m)], [-n, Math.ceil(height / m)]).map(cornersOf);
    } else {
      const s = Math.SQRT1_2;
      const reach = Math.ceil((s * (length + height)) / m) + n;
      const low = -Math.ceil((s * height) / m) - n;
      shapes = herringbone(n, m, long, wide, [low, reach], [low - Math.ceil((s * length) / m), reach]).map((b) => cornersOf(b).map(([x, y]) => [s * (x - y), s * (x + y)]));
    }
  }
  return shapes.map((shape) => clipped(shape, length, height)).filter((shape) => shape && areaOf(shape) > 1);
}

/** Where a line at height v runs through shapes: from and to along the length. */
export function crossed(shapes, v) {
  return shapes.flatMap((shape) => {
    const xs = shape.flatMap((p, i) => {
      const q = shape[(i + 1) % shape.length];
      return (p[1] - v) * (q[1] - v) < 0 ? [p[0] + ((q[0] - p[0]) * (v - p[1])) / (q[1] - p[1])] : [];
    });
    return xs.length === 2 && Math.abs(xs[1] - xs[0]) > EPS ? [[Math.min(...xs), Math.max(...xs)]] : [];
  }).sort((a, b) => a[0] - b[0]);
}
/** The height near the middle at which a cut runs through the most stone. */
export function cutHeight(shapes, height, step) {
  let best = [height / 2, -1];
  for (let i = 0; i < 9; i += 1) {
    const v = height / 2 + ((i % 2 ? 1 : -1) * Math.ceil(i / 2) * step) / 9 + 0.013;
    const covered = crossed(shapes, v).reduce((sum, [a, b]) => sum + b - a, 0);
    if (covered > best[1] + 1) best = [v, covered];
  }
  return best[0];
}

/**
 * The cross-section of a road from its middle outwards, y across and z up. A strip has a
 * width, a fall in percent and layers; a kerb stands on a concrete bed and lifts what follows.
 */
export function roadOf({ left, right }, length) {
  if (!(length > 0)) throw new Error('needs a length');
  const parts = [];
  for (const [side, strips] of [[1, right], [-1, left]]) {
    let [y, z] = [0, 0];
    strips.forEach((strip, i) => {
      const id = `${side > 0 ? 'rechts' : 'links'}-${i + 1}`;
      const add = (name, material, loop, ifc) => parts.push({ id: `${id}-${name}`, material, ifc, outline: (side > 0 ? loop : [...loop].reverse()).map(([u, v]) => [side * u, v, 0]) });
      const next = y + strip.width;
      if (strip.kerb) {
        const { rise, height, batter = 0, material, bed, bedThickness: t } = strip.kerb;
        const [top, foot] = [z + rise, z + rise - height];
        add('band', material, [[y, foot], [next, foot], [next, top], [y + batter, top], [y, z]], 'IfcKerb');
        if (bed) add('stelbed', bed, [[y, foot - t], [next + t, foot - t], [next + t, foot + height / 3], [next, foot + height / 3], [next, foot], [y, foot]], 'IfcBuildingElementPart');
        z = top;
      } else {
        const end = z + (strip.fall * strip.width) / 100;
        let depth = 0;
        strip.layers.forEach((layer, k) => {
          const below = depth + layer.thickness;
          add(`laag-${k + 1}`, layer.material, [[y, z - below], [next, end - below], [next, end - depth], [y, z - depth]], 'IfcCourse');
          depth = below;
        });
        z = end;
      }
      y = next;
    });
  }
  return {
    solids: parts.map(({ id, material, outline, ifc }) => ({ kind: 'extrusion', id, material, outline, x0: 0, length, model: true, part: { ifc } })),
    profiles: parts.map(({ material, outline }) => ({ layer: 'section', material, loops: [outline] })),
  };
}
