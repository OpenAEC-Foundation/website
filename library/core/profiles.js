// Cross-sections as closed loops of [x, y, bulge] in millimetres, centred on
// their bounding box as an IFC profile definition is. The outer loop runs
// counter-clockwise, holes run clockwise. A bulge is tan(angle / 4) of the arc
// to the next point; a positive bulge turns left.

const fail = (shape, message) => { throw new Error(`${shape}: ${message}`); };
const positive = (shape, values) => {
  for (const [name, value] of Object.entries(values)) {
    if (!(Number.isFinite(value) && value > 0)) fail(shape, `${name} must be larger than 0`);
  }
};

/**
 * Polygon with rounded corners. Each corner is [x, y, radius]; the corners run
 * counter-clockwise. A radius of 0 keeps the sharp corner.
 */
export function rounded(corners, shape = 'Profile') {
  const n = corners.length;
  return corners.flatMap(([x, y, r], i) => {
    if (!r) return [[x, y, 0]];
    const [px, py] = corners[(i + n - 1) % n];
    const [qx, qy] = corners[(i + 1) % n];
    const [ux, uy] = [px - x, py - y].map((v, _, a) => v / Math.hypot(...a));
    const [vx, vy] = [qx - x, qy - y].map((v, _, a) => v / Math.hypot(...a));
    const angle = Math.acos(Math.max(-1, Math.min(1, ux * vx + uy * vy)));
    const reach = r / Math.tan(angle / 2);
    if (reach > Math.hypot(px - x, py - y) + 1e-9 || reach > Math.hypot(qx - x, qy - y) + 1e-9) {
      fail(shape, 'a radius is too large for its corner');
    }
    const left = (x - px) * (qy - y) - (y - py) * (qx - x) > 0;
    const bulge = (left ? 1 : -1) * Math.tan((Math.PI - angle) / 4);
    return [[x + ux * reach, y + uy * reach, bulge], [x + vx * reach, y + vy * reach, 0]];
  });
}

const centre = (loops) => {
  const points = loops.flat();
  const mid = [0, 1].map((k) => (Math.min(...points.map((p) => p[k])) + Math.max(...points.map((p) => p[k]))) / 2);
  return loops.map((loop) => loop.map(([x, y, b]) => [x - mid[0], y - mid[1], b]));
};
/** The same outline the other way round. */
export const reverse = (loop) => loop.map((p, i) => [p[0], p[1], -(loop[(i + loop.length - 1) % loop.length][2])]).reverse();
const circle = (radius) => [[radius, 0, 1], [-radius, 0, 1]];

/** Flange thickness at distance x from the web centre line, for sloped flanges. */
const flange = (tf, slope, reference) => (x) => tf + (slope / 100) * (reference - x);

/** I-shape, with parallel (slope 0) or sloped flanges; tf is measured halfway the outstand. */
export function iShape({ h, b, tw, tf, r = 0, r2 = 0, slope = 0 }) {
  positive('I-shape', { h, b, tw, tf });
  const t = flange(tf, slope, (b + tw) / 4);
  const [H, B, W] = [h / 2, b / 2, tw / 2];
  if (tw >= b || 2 * t(W) >= h) fail('I-shape', 'the sizes do not fit together');
  return centre([rounded([
    [-B, -H, 0], [B, -H, 0], [B, -H + t(B), r2], [W, -H + t(W), r], [W, H - t(W), r], [B, H - t(B), r2],
    [B, H, 0], [-B, H, 0], [-B, H - t(B), r2], [-W, H - t(W), r], [-W, -H + t(W), r], [-B, -H + t(B), r2],
  ], 'I-shape')]);
}

/** U-shape (channel), web on the left; tf is measured halfway the flange width. */
export function uShape({ h, b, tw, tf, r = 0, r2 = 0, slope = 0 }) {
  positive('U-shape', { h, b, tw, tf });
  const t = flange(tf, slope, b / 2);
  const H = h / 2;
  if (tw >= b || 2 * t(tw) >= h) fail('U-shape', 'the sizes do not fit together');
  return centre([rounded([
    [0, -H, 0], [b, -H, 0], [b, -H + t(b), r2], [tw, -H + t(tw), r], [tw, H - t(tw), r], [b, H - t(b), r2], [b, H, 0], [0, H, 0],
  ], 'U-shape')]);
}

/** T-shape, flange at the top. */
export function tShape({ h, b, tw, tf, r = 0, r2 = 0, r3 = 0 }) {
  positive('T-shape', { h, b, tw, tf });
  if (tw >= b || tf >= h) fail('T-shape', 'the sizes do not fit together');
  const [B, W] = [b / 2, tw / 2];
  return centre([rounded([
    [-W, 0, r3], [W, 0, r3], [W, h - tf, r], [B, h - tf, r2], [B, h, 0], [-B, h, 0], [-B, h - tf, r2], [-W, h - tf, r],
  ], 'T-shape')]);
}

/** L-shape (angle), legs along the bottom and the left. */
export function lShape({ h, b, t, r = 0, r2 = 0 }) {
  positive('L-shape', { h, b, t });
  if (t >= b || t >= h) fail('L-shape', 'the sizes do not fit together');
  return centre([rounded([[0, 0, 0], [b, 0, 0], [b, t, r2], [t, t, r], [t, h, r2], [0, h, 0]], 'L-shape')]);
}

/** Cold-formed channel with lips, web on the left; `ro` and `ri` are the outer and inner radius of the bends. */
export function cShape({ h, b, t, c, ro = 0, ri = 0 }) {
  positive('C-shape', { h, b, t, c });
  if (2 * c >= h || t >= c || 2 * t >= b) fail('C-shape', 'the sizes do not fit together');
  return centre([rounded([
    [0, 0, ro], [b, 0, ro], [b, c, 0], [b - t, c, 0], [b - t, t, ri], [t, t, ri],
    [t, h - t, ri], [b - t, h - t, ri], [b - t, h - c, 0], [b, h - c, 0], [b, h, ro], [0, h, ro],
  ], 'C-shape')]);
}

/** Rectangular hollow section. */
export function rectangleHollow({ h, b, t, ro = 0, ri = 0 }) {
  positive('Hollow section', { h, b, t });
  if (2 * t >= Math.min(h, b)) fail('Hollow section', 'the wall is too thick');
  const box = (w, d, r) => rounded([[-w / 2, -d / 2, r], [w / 2, -d / 2, r], [w / 2, d / 2, r], [-w / 2, d / 2, r]], 'Hollow section');
  return [box(b, h, ro), reverse(box(b - 2 * t, h - 2 * t, ri))];
}

/** Circular hollow section. */
export function circleHollow({ d, t }) {
  positive('Tube', { d, t });
  if (2 * t >= d) fail('Tube', 'the wall is too thick');
  return [circle(d / 2), reverse(circle(d / 2 - t))];
}

export const rectangle = ({ b, h }) => {
  positive('Rectangle', { b, h });
  return [[[-b / 2, -h / 2, 0], [b / 2, -h / 2, 0], [b / 2, h / 2, 0], [-b / 2, h / 2, 0]]];
};

/** A round flange with a bore and n bolt holes, the first two evenly round the vertical. */
export function roundFlange({ d, di, k, m, n }) {
  positive('Flange', { d, di, k, m });
  if (!Number.isInteger(n) || n < 1) fail('Flange', 'the number of holes must be a whole number');
  if (k + m >= d || k - m <= di) fail('Flange', 'the holes do not fit between the bore and the rim');
  const at = (r, i) => { const t = (2 * Math.PI * (i + 0.5)) / n; return [r * Math.sin(t), r * Math.cos(t)]; };
  return [circle(d / 2), reverse(circle(di / 2)), ...Array.from({ length: n }, (_, i) => { const [x, y] = at(k / 2, i); return reverse(circle(m / 2)).map(([a, b, ...bulge]) => [a + x, b + y, ...bulge]); })];
}

export const solidCircle = ({ d }) => {
  positive('Circle', { d });
  return [circle(d / 2)];
};

/** Exact area of loops with arcs: holes count negative because they run clockwise. */
/**
 * A free section from loops of [x, y] corners. The largest loop is the outside,
 * the others are holes; their direction is put right and the whole is centred.
 */
export function outline(loops, keep = false) {
  const signed = (loop) => loop.reduce((sum, [x, y], i) => {
    const [nx, ny] = loop[(i + 1) % loop.length];
    return sum + (x * ny - nx * y) / 2;
  }, 0);
  const sorted = loops.map((loop) => ({ loop, area: signed(loop) })).sort((a, b) => Math.abs(b.area) - Math.abs(a.area));
  for (const { loop, area } of sorted) {
    if (loop.length < 3 || !(Math.abs(area) > 1e-9)) fail('Outline', 'a loop has no area');
  }
  const xs = sorted[0].loop.map(([x]) => x);
  const ys = sorted[0].loop.map(([, y]) => y);
  const [cx, cy] = keep ? [0, 0] : [(Math.min(...xs) + Math.max(...xs)) / 2, (Math.min(...ys) + Math.max(...ys)) / 2];
  return sorted.map(({ loop, area }, i) => {
    const turned = (area > 0) === (i === 0) ? loop : [...loop].reverse();
    return turned.map(([x, y]) => [x - cx, y - cy, 0]);
  });
}

export function areaOf(loops) {
  return loops.reduce((sum, loop) => sum + loop.reduce((part, [x1, y1, bulge = 0], i) => {
    const [x2, y2] = loop[(i + 1) % loop.length];
    let segment = 0;
    if (bulge) {
      const angle = 4 * Math.atan(Math.abs(bulge));
      const radius = Math.hypot(x2 - x1, y2 - y1) / (2 * Math.sin(angle / 2));
      segment = Math.sign(bulge) * (radius * radius / 2) * (angle - Math.sin(angle));
    }
    return part + (x1 * y2 - x2 * y1) / 2 + segment;
  }, 0), 0);
}

/**
 * Flat-bottomed rail. `k` is the width of the head at the point where its corners
 * begin; `hk` and `hf` are the heights at which the sloped undersides of the head and
 * the tops of the foot meet in the middle of the web, from the top and from the bottom.
 */
export function railShape({ h, b, k, tw, hk, hf }) {
  positive('Rail', { h, b, k, tw, hk, hf });
  // Corners, edges and slopes go with the size: measured on a rail of 159 mm high.
  const s = h / 159;
  const [slope, edge, corner] = [1 / 2.75, 11 * s, 14.1 * s];
  const [B, W] = [b / 2, tw / 2];
  // The head widens downwards by 1 in 20, until it meets its sloped underside.
  const low = (hk - (k / 2 - corner / 20) * slope) / (1 + slope / 20);
  const wide = k / 2 + (low - corner) / 20;
  // The foot rises by 1 in 10 from its edge, then by the slope up to the web.
  const bend = (hf - edge - b / 20) / (slope - 0.1);
  const knee = edge + (B - bend) / 10;
  if (!(low < h && bend > W && bend < B && hf < h - hk)) fail('Rail', 'the sizes do not fit together');
  // The top is one wide arc between two round corners; its corner point lies a little above it.
  const n = Math.min(s, k / 70);
  const drop = 2.2 * n;
  const over = 300 * n * (Math.hypot(1, drop / (k / 2)) - 1);
  const side = [
    [B, 0, 2 * s], [B, edge, 3 * s], [bend, knee, 20 * s], [W, hf - W * slope, 16 * s],
    [W, h - hk + W * slope, 14 * s], [wide, h - low, 3 * s], [k / 2 - corner / 20, h + over - drop, 13 * n],
  ];
  // Centred on its height, which the arc of the top reaches between its corner points.
  return [rounded([...side, [0, h + over, 300 * n], ...side.map(([x, y, r]) => [-x, y, r]).reverse()], 'Rail').map(([x, y, bulge]) => [x, y - h / 2, bulge])];
}

/**
 * Grooved rail, as in a street. `c` is the width of the whole head, `c1` that of the
 * part the wheel runs on and `c2` that of the groove. The other sizes are those of the
 * drawing of a rail of 180 mm high; the web stands 15.1 mm from the edge of the groove.
 */
export function groovedRailShape({ h, b, tw, c, c1, c2 }) {
  positive('Grooved rail', { h, b, tw, c, c1, c2 });
  const [B, W, edge] = [b / 2, tw / 2, 15.1];
  const [left, inner, outer] = [edge - c1, edge + c2, edge + c - c1];
  const down = (d) => h - d;
  const foot = 8 + (B - W) / 10;
  // Where the outside of the lip, 1 in 6, meets the underside of the head, 1 in 5.
  const x = (outer - (69.1 - 14) / 6) / (1 - 1 / 30);
  if (!(left < -W && inner < outer && inner - edge > 11)) fail('Grooved rail', 'the sizes do not fit together');
  return centre([rounded([
    [-B, 0, 3], [B, 0, 3], [B, 8, 3], [W, foot, 10], [W, down(69.1 - W / 5), 10], [x, down(69.1 - x / 5), 35],
    [outer, down(14), 0], [outer, down(6), 5], [inner, down(6), 3], [inner, down(14), 0], [inner - 33 / 6, down(47), 11],
    [edge + 33 / 6, down(47), 11], [edge, down(14), 0], [edge, h, 11], [left, down(1), 5],
    [left, down(41.2 + left / 5), 15], [-W, down(41.2 - W / 5), 10], [-W, foot, 10], [-B, 8, 3],
  ], 'Grooved rail')]);
}
