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
const reverse = (loop) => loop.map((p, i) => [p[0], p[1], -(loop[(i + loop.length - 1) % loop.length][2])]).reverse();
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

/** Rectangular hollow section. */
export function rectangleHollow({ h, b, t, ro = 0, ri = 0 }) {
  positive('Hollow section', { h, b, t });
  if (2 * t >= Math.min(h, b)) fail('Hollow section', 'the wall is too thick');
  const box = (w, d, r) => rounded([[-w / 2, -d / 2, r], [w / 2, -d / 2, r], [w / 2, d / 2, r], [-w / 2, d / 2, r]], 'Hollow section');
  return [box(b, h, ro), reverse(box(b - 2 * t, h - 2 * t, ri))];
}

/**
 * Sheet pile, as a sketch from its catalogue sizes: one pile of width b. A U or
 * hat pile is a flange of width f on two sloping webs, hp high; a Z pile is two
 * flanges of width f joined by a sloping web over the height hp; a straight pile
 * is a flat web. Interlocks are left out. tf and tw are the flange and web thickness.
 */
export function sheetPile({ kind, b, hp, tf, tw, f }) {
  if (kind === 'straight') return rectangle({ b, h: tw });
  positive('Sheet pile', { b, hp, tf, tw, f });
  if (kind === 'Z') {
    const run = b - 2 * f;
    if (run < 0 || tf >= hp) fail('Sheet pile', 'the sizes do not fit together');
    const across = (tw * Math.hypot(hp, run)) / hp;
    const edge = (side) => (y) => b / 2 - f + (side * across) / 2 - ((y + hp / 2) / hp) * run;
    const [left, right] = [edge(-1), edge(1)];
    return centre([[
      [left(-hp / 2), -hp / 2, 0], [b / 2, -hp / 2, 0], [b / 2, -hp / 2 + tf, 0], [right(-hp / 2 + tf), -hp / 2 + tf, 0],
      [right(hp / 2), hp / 2, 0], [-b / 2, hp / 2, 0], [-b / 2, hp / 2 - tf, 0], [left(hp / 2 - tf), hp / 2 - tf, 0],
    ]]);
  }
  const run = (b - f) / 2;
  const across = (tw * Math.hypot(hp, run)) / hp;
  const inner = b / 2 - across - ((hp - tf) / hp) * run;
  if (run < 0 || tf >= hp || !(inner > 0)) fail('Sheet pile', 'the sizes do not fit together');
  return centre([[
    [-b / 2, 0, 0], [-b / 2 + across, 0, 0], [-inner, hp - tf, 0], [inner, hp - tf, 0],
    [b / 2 - across, 0, 0], [b / 2, 0, 0], [f / 2, hp, 0], [-f / 2, hp, 0],
  ]]);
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

export const solidCircle = ({ d }) => {
  positive('Circle', { d });
  return [circle(d / 2)];
};

/** Exact area of loops with arcs: holes count negative because they run clockwise. */
/**
 * A free section from loops of [x, y] corners. The largest loop is the outside,
 * the others are holes; their direction is put right and the whole is centred.
 */
export function outline(loops) {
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
  const [cx, cy] = [(Math.min(...xs) + Math.max(...xs)) / 2, (Math.min(...ys) + Math.max(...ys)) / 2];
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
