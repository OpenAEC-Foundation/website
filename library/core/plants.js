// Plants: a tree that branches from its trunk to every part of its crown, hedges and shrubs
// full of leaves, and tufts of grass and flowers. A plant is made from its sizes and a number
// that seeds the chances, so the same sizes always give the same plant.

/** Chances that are the same on every computer, from 0 to 1. */
export function chances(seed) {
  let a = Math.round(seed) >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const dome = (t, top, foot = 0) => (t < top ? foot + (1 - foot) * Math.sqrt(Math.max(0, 1 - ((top - t) / top) ** 2)) : Math.sqrt(Math.max(0, 1 - ((t - top) / (1 - top)) ** 2)));
/** How wide a crown is at t of its height, from 0 at its foot to 1 at its top, as a part of its largest width. */
export const CROWNS = {
  round: (t) => dome(t, 0.46, 0.25),
  egg: (t) => dome(t, 0.34, 0.3),
  oval: (t) => dome(t, 0.45, 0.2) ** 1.1,
  ball: (t) => dome(t, 0.5),
  pyramid: (t) => (t < 0.16 ? 0.55 + 2.8 * t : Math.max(0, 1 - ((t - 0.16) / 0.84) ** 1.25)),
  cone: (t) => (t < 0.06 ? 0.8 + 3.3 * t : Math.max(0, 1 - (t - 0.06) / 0.94) ** 0.92),
  column: (t) => (t < 0.35 ? 0.5 + 1.43 * t : (1 - ((t - 0.35) / 0.65) ** 3) ** 0.6),
  vase: (t) => (t < 0.72 ? 0.22 + 0.78 * (t / 0.72) ** 0.9 : Math.sqrt(Math.max(0, 1 - ((t - 0.72) / 0.28) ** 2))),
  umbrella: (t) => (t < 0.45 ? 0.35 + 1.45 * t : Math.sqrt(Math.max(0, 1 - ((t - 0.45) / 0.55) ** 2))),
  weeping: (t) => Math.sqrt(Math.max(0, 1 - t ** 2.4)) * (0.9 + 0.1 * Math.min(1, 4 * t)),
  block: () => 1,
};

const apart = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const mm = (p) => p.map((v) => Math.round(v * 10) / 10);

/** Points spread evenly through a crown, more of them near its outside. */
function tipsOf({ h, d, depth, clear, form, tips }, chance) {
  const wide = CROWNS[form];
  const high = h - clear;
  const made = [];
  for (let tries = 0; made.length < tips && tries < 60 * tips; tries += 1) {
    const t = 0.03 + 0.95 * chance();
    if (chance() > (0.25 + 0.75 * wide(t)) * wide(t)) continue;
    const out = 0.3 + 0.62 * Math.sqrt(chance());
    let [x, y] = [0, 0];
    if (form === 'block') [x, y] = [(2 * chance() - 1) * 0.94, (2 * chance() - 1) * 0.94];
    else { const a = 2 * Math.PI * chance(); [x, y] = [out * wide(t) * Math.cos(a), out * wide(t) * Math.sin(a)]; }
    const p = [(x * d) / 2, (y * depth) / 2, clear + t * high];
    // Tips keep some distance, so that no part of the crown stays empty.
    const room = 0.62 * Math.cbrt((d * depth * high) / tips) * (1 - tries / (60 * tips));
    if (made.every((q) => apart(p, q) > room)) made.push(p);
  }
  return made;
}

/** The trunk and branches: every tip is joined to the place that keeps both the branch and the way to the ground short. */
function skeleton({ h, d, trunk, clear, form, stems, droop }, tips, chance) {
  const knots = [{ at: [0, 0, 0], up: null, way: 0 }];
  const add = (at, up) => { knots.push({ at, up, way: knots[up].way + apart(at, knots[up].at) }); return knots.length - 1; };
  const leader = clear + (h - clear) * ({ column: 0.86, pyramid: 0.86, cone: 0.95, oval: 0.62, egg: 0.6, block: 0.55, umbrella: 0.4, vase: 0.2, ball: 0.3, weeping: 0.6 }[form] ?? 0.45);
  for (let s = 0; s < stems; s += 1) {
    const a = 2 * Math.PI * ((s + 0.3 * chance()) / stems);
    const lean = stems > 1 ? 0.2 * d : 0;
    let up = 0;
    const steps = 7;
    for (let k = 1; k <= steps; k += 1) {
      const z = (leader * k) / steps;
      const sway = 0.012 * h * Math.min(1, z / Math.max(clear, 1)) * (chance() - 0.5);
      up = add([Math.cos(a) * lean * (k / steps) ** 0.8 + sway, Math.sin(a) * lean * (k / steps) ** 0.8 + 0.012 * h * (chance() - 0.5) * (z > clear ? 1 : 0.4), z], up);
    }
  }
  const foot = [0, 0, clear];
  const ends = [];
  for (const tip of [...tips].sort((p, q) => apart(p, foot) - apart(q, foot))) {
    let [best, least] = [0, Infinity];
    knots.forEach((knot, i) => {
      if (knot.at[2] < 0.75 * clear) return;
      const far = apart(tip, knot.at);
      // A branch climbs; it only goes down where the crown weeps.
      const down = Math.max(0, knot.at[2] - tip[2] + 0.25 * far);
      const cost = far + 0.4 * knot.way + (form === 'weeping' ? 0.2 : 1.6) * down;
      if (cost < least) [best, least] = [i, cost];
    });
    const from = knots[best].at;
    const far = apart(tip, from);
    const bend = tip.map((v, i) => (v + from[i]) / 2 + (chance() - 0.5) * 0.12 * far);
    bend[2] += (droop ? 0.22 : -0.06) * far;
    ends.push(add(tip, add(bend, best)));
  }
  // What a branch carries decides how thick it is.
  const load = knots.map(() => 0);
  for (const end of ends) for (let i = end; i !== null; i = knots[i].up) load[i] += 1;
  const most = Math.max(...load);
  const thick = (i) => (trunk / 2) * Math.max(0.035, (load[i] / most) ** 0.46) * (stems > 1 ? 0.75 : 1);
  const limbs = knots.flatMap((knot, i) => {
    if (knot.up === null || !load[i]) return [];
    const r = thick(i);
    const under = knots[knot.up];
    const r0 = knot.up === 0 ? 1.35 * r : Math.min(thick(knot.up), 1.6 * r);
    return [[mm(under.at), mm(knot.at), mm([r0])[0], mm([r])[0]]];
  });
  return { limbs, ends: ends.map((i) => knots[i].at) };
}

/** A conifer: a straight trunk to the top with whorls of branches that hang a little. */
function whorls({ h, d, trunk, clear, form, tips }, chance) {
  const [limbs, places] = [[], []];
  const high = h - clear;
  const count = Math.max(8, Math.round(Math.sqrt(tips) * 1.5));
  const at = (z) => Math.max(0.05, 1 - z / h) * (trunk / 2);
  limbs.push([[0, 0, 0], mm([0, 0, 0.5 * h]), mm([1.25 * at(0)])[0], mm([at(0.5 * h)])[0]], [mm([0, 0, 0.5 * h]), mm([0, 0, 0.985 * h]), mm([at(0.5 * h)])[0], mm([at(0.985 * h)])[0]]);
  for (let k = 0; k < count; k += 1) {
    const t = (k + 0.4) / count;
    const reach = (CROWNS[form](t) * d) / 2;
    const n = Math.max(4, Math.round(8 - 3.5 * t));
    for (let i = 0; i < n; i += 1) {
      const a = 2 * Math.PI * ((i + (k % 2) / 2 + 0.25 * chance()) / n);
      const long = reach * (0.86 + 0.16 * chance());
      const z = clear + t * high;
      const point = (s) => [Math.cos(a) * long * s, Math.sin(a) * long * s, z + long * (0.12 * s - 0.34 * s * s)];
      const r = Math.max(0.0012 * h, 0.35 * at(z));
      limbs.push([mm([0, 0, z]), mm(point(0.55)), mm([r])[0], mm([0.6 * r])[0]], [mm(point(0.55)), mm(point(1)), mm([0.6 * r])[0], mm([0.15 * r])[0]]);
      const parts = Math.max(2, Math.round((8 * long) / (d / 2)));
      for (let m = 1; m <= parts; m += 1) places.push({ at: point(m / parts), a, wide: 0.24 * long * (1.15 - m / parts) + 0.02 * d });
    }
  }
  return { limbs, places };
}

/** Leaves round a place: each a point, the way it points in degrees round z and up, and its length. */
const leafAt = (p, chance, size, up = [-50, 50]) => [...mm(p), Math.round(360 * chance()), Math.round(up[0] + (up[1] - up[0]) * chance()), Math.round(size * (0.75 + 0.5 * chance()))];

/** The parts of a tree: its limbs, each with two ends and two radii, and its leaves. */
export function treeOf({ h, d, trunk, clear, form, depth = d, tips = 150, leaves = 8, leaf, seed = 1, stems = 1, droop = false, whorled = false }) {
  const chance = chances(seed * 7919 + Math.round(h));
  const size = leaf ?? 0.042 * d + 0.01 * h;
  if (whorled) {
    const { limbs, places } = whorls({ h, d, trunk, clear, form, tips }, chance);
    const found = places.flatMap(({ at: [x, y, z], a, wide }) => [-1, 0, 1].map((s) => {
      const off = s * wide * (0.6 + 0.4 * chance());
      return [...mm([x - Math.sin(a) * off, y + Math.cos(a) * off, z - 0.12 * Math.abs(off) - 0.02 * size * chance()]), Math.round((a * 180) / Math.PI + s * 38 + 16 * (chance() - 0.5)), Math.round(-32 + 26 * chance()), Math.round(size * (0.9 + 0.5 * chance()))];
    }));
    for (let k = 0; k < 5; k += 1) found.push([0, 0, Math.round(h - size * 0.55), k * 72, 78, Math.round(size)]);
    return { limbs, leaves: found };
  }
  const { limbs, ends } = skeleton({ h, d, trunk, clear, form, stems, droop }, tipsOf({ h, d, depth, clear, form, tips }, chance), chance);
  const cloud = 0.6 * Math.cbrt((d * depth * (h - clear)) / tips);
  const inside = ([x, y, z]) => {
    const t = Math.min(0.995, Math.max(0, (z - clear) / (h - clear)));
    // Half a leaf stays free, so that the crown keeps to its sizes.
    const [wide, deep, top] = [d / 2 - 0.4 * size, depth / 2 - 0.4 * size, h - 0.4 * size];
    if (form === 'block') return [Math.max(-wide, Math.min(wide, x)), Math.max(-deep, Math.min(deep, y)), Math.min(top, Math.max(clear, z))];
    const most = CROWNS[form](t) * (1 - (0.8 * size) / d);
    const out = Math.hypot((2 * x) / d, (2 * y) / depth);
    const k = out > most ? most / out : 1;
    return [k * x, k * y, Math.min(top, clear + t * (h - clear))];
  };
  const found = ends.flatMap((end) => Array.from({ length: leaves }, () => leafAt(inside(end.map((v) => v + (chance() + chance() - 1) * 1.7 * cloud)), chance, size)));
  if (droop) {
    // Twigs that hang down from the outside of the crown.
    for (const end of ends) {
      if (Math.hypot(end[0], end[1]) < 0.28 * d) continue;
      const low = clear * (0.35 + 0.5 * chance());
      const long = Math.min(end[2] - low, 0.5 * h);
      const n = Math.max(3, Math.round(long / (0.7 * size)));
      limbs.push([mm(end), mm([end[0] * 1.06, end[1] * 1.06, end[2] - long]), mm([0.012 * trunk + 2])[0], 2]);
      for (let k = 1; k <= n; k += 1) found.push(leafAt([end[0] * (1 + (0.06 * k) / n), end[1] * (1 + (0.06 * k) / n), end[2] - (long * k) / n], chance, size, [-88, -55]));
    }
  }
  return { limbs, leaves: found };
}

/** Leaves over the outside of a clipped or a loose shape that stands on z: a box, a ball, or a mound that is widest low down. */
export function foliageOf({ b, l, h, z = 0, form, leaf, count, seed = 1 }) {
  const chance = chances(seed * 104729 + Math.round(b + l + h));
  const found = [];
  if (form === 'box') {
    const sides = [[l * h, 0], [l * h, 1], [b * h, 2], [b * h, 3], [b * l, 4]];
    const all = sides.reduce((sum, [area]) => sum + area, 0);
    for (const [area, side] of sides) {
      for (let k = Math.round((count * area) / all); k > 0; k -= 1) {
        const [u, v] = [chance(), chance()];
        const inset = 0.3 * leaf + 0.18 * leaf * chance();
        const p = [
          [inset - b / 2, (u - 0.5) * (l - leaf), z + v * (h - leaf / 2)], [b / 2 - inset, (u - 0.5) * (l - leaf), z + v * (h - leaf / 2)],
          [(u - 0.5) * (b - leaf), inset - l / 2, z + v * (h - leaf / 2)], [(u - 0.5) * (b - leaf), l / 2 - inset, z + v * (h - leaf / 2)],
          [(u - 0.5) * (b - leaf), (v - 0.5) * (l - leaf), z + h - inset]][side];
        found.push(leafAt(p, chance, leaf, side === 4 ? [-15, 45] : [-60, 60]));
      }
    }
    return found;
  }
  for (let k = 0; k < count; k += 1) {
    // Evenly over the outside: equal steps in height and turns by the golden angle.
    const s = (k + 0.5) / count;
    const a = k * 2.39996 + 0.3 * chance();
    const up = form === 'ball' ? 2 * s - 1 : s;
    const r = Math.sqrt(Math.max(0, 1 - up ** (form === 'ball' ? 2 : 2.4))) * (0.86 + 0.14 * chance());
    const at = form === 'ball' ? z + h / 2 + (up * h) / 2 * 0.94 : z + up * h * 0.94;
    found.push(leafAt([(Math.cos(a) * r * (b - leaf * 0.6)) / 2, (Math.sin(a) * r * (l - leaf * 0.6)) / 2, at], chance, leaf, [-35, 60]));
  }
  return found;
}

/** Blades or stems that rise from one place and bend outwards, with a flower at the end of some of them. */
export function tuftOf({ h, d, foot = 0.14 * d, count, blade, bend = 0.5, flowers = 0, flower = 0, seed = 1, z = 0, leafy = 0 }) {
  const chance = chances(seed * 15485863 + Math.round(h + d));
  const [limbs, heads, leaves] = [[], [], []];
  for (let k = 0; k < count + flowers; k += 1) {
    const stem = k >= count;
    const a = k * 2.39996 + 0.5 * chance();
    const out = stem ? Math.sqrt((k - count + 0.5) / flowers) : Math.sqrt((k + 0.5) / count);
    const high = (stem ? h : h * (flowers ? 0.72 : 1)) * (0.8 + 0.2 * chance());
    const reach = Math.min(d / 2, (stem ? 0.62 : 1) * (0.25 + 0.75 * out) * (d / 2));
    const [c, s] = [Math.cos(a), Math.sin(a)];
    const r0 = (foot / 2) * out;
    const point = (t) => { const r = r0 + (reach - r0) * t ** 1.2; const up = high * (1 - bend) * t + high * bend * (1 - (1 - t) ** 2) - (stem ? 0 : high * bend * 0.55 * t ** 4); return mm([c * r, s * r, z + up]); };
    const steps = stem ? [0, 0.5, 1] : [0, 0.3, 0.6, 0.82, 1];
    const w = stem ? 0.6 * blade : blade;
    for (let i = 1; i < steps.length; i += 1) limbs.push([point(steps[i - 1]), point(steps[i]), mm([w * (1 - 0.8 * steps[i - 1] ** 2)])[0], mm([Math.max(0.12 * w, w * (1 - 0.8 * steps[i] ** 2))])[0]]);
    // Leaflets on both sides of a blade, as on a fern, or round a stem, as on bamboo.
    if (leafy && !stem) for (let i = 0, n = Math.max(3, Math.round((1.3 * Math.hypot(high, reach)) / leafy)); i < n; i += 1) {
      const t = 0.22 + (0.78 * (i + 0.5)) / n;
      const [x, y, up] = point(t);
      const size = leafy * (1.15 - 0.75 * t);
      for (const q of [-1, 1]) leaves.push([...mm([x - q * s * size * 0.45, y + q * c * size * 0.45, up]), Math.round((a * 180) / Math.PI + q * 62), Math.round(-22 + 20 * chance()), Math.round(size)]);
    }
    if (stem) heads.push([...point(1), Math.round((a * 180) / Math.PI)]);
  }
  return { limbs, heads: heads.map((p) => [...p, flower]), leaves };
}

/** A natural stone that lies on the ground: a round body with uneven sides. */
export function boulderMesh({ b, l, h, seed = 1 }) {
  // Few, flat faces: a broken stone, not a pebble.
  const [turns, rows] = [11, 6];
  const points = [[0, 0, 0]];
  for (let j = 1; j < rows; j += 1) {
    const s = j / rows;
    for (let i = 0; i < turns; i += 1) {
      const a = (2 * Math.PI * i) / turns;
      const r = Math.sin(Math.PI * s) ** 0.5 * (0.88 + 0.07 * Math.sin(3 * a + seed + 5 * s) + 0.05 * Math.cos(7 * a - 2 * seed + 9 * s));
      points.push([(r * b * Math.cos(a)) / 2, (r * l * Math.sin(a)) / 2, h * ((1 - Math.cos(Math.PI * s)) / 2)]);
    }
  }
  points.push([0, 0, h]);
  const at = (j, i) => 1 + (j - 1) * turns + (i % turns);
  const faces = [];
  for (let i = 0; i < turns; i += 1) {
    faces.push([0, at(1, i + 1), at(1, i)], [points.length - 1, at(rows - 1, i), at(rows - 1, i + 1)]);
    for (let j = 1; j < rows - 1; j += 1) faces.push([at(j, i), at(j, i + 1), at(j + 1, i + 1)], [at(j, i), at(j + 1, i + 1), at(j + 1, i)]);
  }
  return { points, faces };
}

/** Limbs as tapered bars: thin ones with three sides, thick ones with eight. */
export function limbMesh(limbs, fine = 1) {
  const [points, faces] = [[], []];
  const largest = limbs.reduce((m, l) => Math.max(m, l[2]), 0);
  for (const [a, b, r0, r1] of limbs) {
    const sides = r0 > 0.35 * largest ? (fine > 1 ? 12 : 8) : r0 > 0.1 * largest ? 5 : 3;
    const way = b.map((v, i) => v - a[i]);
    const length = Math.hypot(...way);
    if (length < 1e-6) continue;
    const [x, y, z] = way.map((v) => v / length);
    const flat = Math.hypot(x, y);
    const u = flat > 1e-6 ? [-y / flat, x / flat, 0] : [1, 0, 0];
    const w = [y * u[2] - z * u[1], z * u[0] - x * u[2], x * u[1] - y * u[0]];
    const first = points.length;
    for (const [end, r] of [[a, r0], [b, r1]]) for (let k = 0; k < sides; k += 1) { const t = (2 * Math.PI * k) / sides; points.push(end.map((v, i) => v + r * (Math.cos(t) * u[i] + Math.sin(t) * w[i]))); }
    for (let k = 0; k < sides; k += 1) {
      const n = (k + 1) % sides;
      faces.push([first + k, first + n, first + sides + n], [first + k, first + sides + n, first + sides + k]);
      if (k && k < sides - 1) faces.push([first, first + n, first + k], [first + sides, first + sides + k, first + sides + n]);
    }
  }
  return { points, faces };
}

/** Leaves as folded diamonds: closed, with four faces, `wide` times as wide as they are long. */
export function leafMesh(leaves, wide = 0.7) {
  const [points, faces] = [[], []];
  for (const [x, y, z, turn, lift, size] of leaves) {
    const [ct, st, cl, sl] = [turn, lift].flatMap((a) => [Math.cos((a * Math.PI) / 180), Math.sin((a * Math.PI) / 180)]);
    const first = points.length;
    for (const [u, v, w] of [[-size / 2, 0, 0], [size / 2, 0, 0], [-0.05 * size, (size * wide) / 2, 0.14 * size], [-0.05 * size, (-size * wide) / 2, 0.14 * size]]) {
      const [out, up] = [u * cl - w * sl, u * sl + w * cl];
      points.push([x + out * ct - v * st, y + out * st + v * ct, z + up]);
    }
    faces.push([first, first + 2, first + 1], [first, first + 1, first + 3], [first, first + 3, first + 2], [first + 1, first + 2, first + 3]);
  }
  return { points, faces };
}

/** The outline of a round crown: the outermost leaf in every direction. */
function aroundOf(at, all, [cx, cy, rx, ry]) {
  const n = 26;
  const reach = new Array(n).fill(0);
  const edge = new Array(n).fill(null);
  at.forEach(([x, y], i) => {
    const [u, v] = [(x - cx) / rx, (y - cy) / ry];
    const k = Math.floor(((Math.atan2(v, u) + Math.PI) / (2 * Math.PI)) * n) % n;
    const r = Math.hypot(u, v);
    if (r > reach[k]) { reach[k] = r; edge[k] = [x + (u / r) * 0.2 * all[i].size, y + (v / r) * 0.2 * all[i].size]; }
  });
  return edge.filter(Boolean);
}

/** The outline of a crown from the side: its left and right end at every height, with waves of about one size. */
function besideOf(at, [x0, x1, y0, y1]) {
  const [w, h] = [x1 - x0, y1 - y0];
  const step = Math.max(0.13 * Math.min(w, h), 0.02 * Math.max(w, h));
  const rows = Math.max(4, Math.min(40, Math.round(h / step)));
  const ends = Array.from({ length: rows }, () => [Infinity, -Infinity]);
  for (const [x, y] of at) { const row = ends[Math.min(rows - 1, Math.floor(((y - y0) / h) * rows))]; row[0] = Math.min(row[0], x); row[1] = Math.max(row[1], x); }
  const levels = ends.map(([lo, hi], i) => [lo, hi, i === 0 ? y0 : i === rows - 1 ? y1 : y0 + ((i + 0.5) * h) / rows]).filter(([lo, hi]) => lo <= hi);
  const loop = [...levels.map(([, hi, y]) => [hi, y]), ...levels.map(([lo, , y]) => [lo, y]).reverse()];
  return loop.flatMap((p, i) => {
    const q = loop[(i + 1) % loop.length];
    const n = Math.max(1, Math.round(Math.hypot(q[0] - p[0], q[1] - p[1]) / (1.2 * step)));
    return Array.from({ length: n }, (_, k) => [p[0] + ((q[0] - p[0]) * k) / n, p[1] + ((q[1] - p[1]) * k) / n]);
  }).filter((p, i, list) => !i || Math.hypot(p[0] - list[i - 1][0], p[1] - list[i - 1][1]) > 0.3 * step);
}

/**
 * The drawing of plants in one view, as a landscape drawing shows them: a crown as a wavy
 * outline, the trunk with its edges and the branches as lines. `flat` gives a place on the
 * sheet, `plan` tells that it is seen from above.
 */
export function plantLines(solids, flat, plan) {
  const [lines, faces] = [[], []];
  const line = (outline) => lines.push({ layer: 'elevation', open: true, outline });
  const spots = (solid, [x, y, z]) => (solid.pose ?? [{ move: [0, 0, 0] }]).reduce((at, { move: [dx, dy, dz], copies = [[0, 0, 0]] }) => at.flatMap(([px, py, pz]) => copies.map(([cx, cy, cz]) => [px + cx + dx, py + cy + dy, pz + cz + dz])), [[x, y, z]]);
  const crowns = solids.filter((s) => s.kind === 'leaves');
  for (const solid of crowns) {
    const all = solid.leaves.map((leaf) => ({ at: spots(solid, leaf), size: leaf[5] }));
    const copies = all[0]?.at.length ?? 0;
    for (let c = 0; c < copies; c += 1) {
      const at = all.map((l) => flat(l.at[c]).slice(0, 2));
      
      const range = (k) => at.reduce(([lo, hi], p) => [Math.min(lo, p[k]), Math.max(hi, p[k])], [Infinity, -Infinity]);
      const [[x0, x1], [y0, y1]] = [range(0), range(1)];
      if (solid.loose) {
        // One round shape per flower.
        for (let i = 0; i < at.length; i += solid.loose) {
          const flower = at.slice(i, i + solid.loose);
          const r = 0.25 * all[i].size;
          const [a, b] = [0, 1].map((k) => flower.reduce(([lo, hi], p) => [Math.min(lo, p[k] - r), Math.max(hi, p[k] + r)], [Infinity, -Infinity]));
          const [mx, my] = [(a[0] + a[1]) / 2, (b[0] + b[1]) / 2];
          line([[mx, b[0], 0.35], [a[1], my, 0.35], [mx, b[1], 0.35], [a[0], my, 0.35], [mx, b[0], 0]]);
        }
        continue;
      }
      const [cx, cy, rx, ry] = [(x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 || 1, (y1 - y0) / 2 || 1];
      const around = !solid.square && Math.max(rx, ry) < 1.6 * Math.min(rx, ry) ? aroundOf(at, all, [cx, cy, rx, ry]) : besideOf(at, [x0, x1, y0, y1]);
      if (around.length < 3) continue;
      const outline = around.map(([x, y]) => [x, y, 0.38]);
      line([...outline, [around[0][0], around[0][1], 0]]);
      faces.push({ outline: around, clear: false });
      // Some leaf masses inside the crown, more towards its shaded side.
      const step = Math.max(1, Math.floor(at.length / 34));
      const lobe = 0.11 * Math.min(rx, ry) + 0.02 * Math.max(rx, ry);
      for (let i = 0; i < at.length; i += step) {
        const [x, y] = at[i];
        const [u, v] = [(x - cx) / rx, (y - cy) / ry];
        if (Math.hypot(u, v) > 0.86 || u - v < -0.25) continue;
        line([[x - lobe, y, 0.5], [x + lobe, y, 0]]);
      }
    }
  }
  const evergreen = solids.some((s) => s.kind === 'leaves' && s.dense);
  for (const solid of solids.filter((s) => s.kind === 'limbs')) {
    const largest = solid.limbs.reduce((m, l) => Math.max(m, l[2]), 0);
    // Of a tuft only some of its blades, and fewer when it stands in a field.
    const many = solid.blades !== undefined && Math.max(1, Math.ceil(solid.blades / (spots(solid, [0, 0, 0]).length > 6 ? 7 : 26)));
    const chosen = many ? solid.limbs.filter((_l, i) => (i < 4 * solid.blades ? Math.floor(i / 4) % many === 0 : many === 1 || Math.floor((i - 4 * solid.blades) / 2) % Math.ceil(many / 3) === 0)) : [...solid.limbs].sort((p, q) => q[2] - p[2]).slice(0, 170);
    const under = Math.min(Infinity, ...crowns.filter((s) => !s.loose).flatMap((s) => s.leaves.map((l) => l[2])));
    for (const [a, b, r0, r1] of chosen) {
      const [from, to] = [spots(solid, a), spots(solid, b)];
      for (const [i, start] of from.entries()) {
        const [p, q] = [flat(start), flat(to[i])];
        const way = [q[0] - p[0], q[1] - p[1]];
        const length = Math.hypot(...way);
        if (plan && start[2] < 1 && r0 > 0.5 * largest && largest > 25) line([[p[0] - r0, p[1], 1], [p[0] + r0, p[1], 1], [p[0] - r0, p[1], 0]]);
        if (length < 1 || (evergreen && !plan && a[2] > under + r0)) continue;
        const side = [-way[1] / length, way[0] / length];
        if (!plan && r0 > 0.16 * largest && largest > 25) for (const s of [-1, 1]) line([[p[0] + s * r0 * side[0], p[1] + s * r0 * side[1]], [q[0] + s * r1 * side[0], q[1] + s * r1 * side[1]]]);
        else line([p.slice(0, 2), q.slice(0, 2)]);
      }
    }
  }
  return { lines, faces };
}
