// A roof tile as one piece of clay or concrete: a grid across the tile and up the slope, with the height of
// its upper and its lower face in every point. So a roll can taper, edges are eased, and the locks, the ribs,
// the lips and the nibs run into the tile, as they do when it is pressed.
//   x across the tile from the left, y up the slope from the foot, z up from the top of the batten.

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = (v) => { const u = clamp(v); return u * u * (3 - 2 * u); };
/** 1 between a and b, down to 0 over r on both sides. */
const plateau = (v, a, b, r) => smooth((v - a) / r + 1) * smooth((b - v) / r + 1);
/** A quarter of a circle: how far an edge of radius r lies below its face at a distance d from its side. */
const ease = (d, r) => (d >= r ? 0 : r - Math.sqrt(Math.max(0, r * r - (r - Math.max(0, d)) ** 2)));
const bow = (x, at, half) => (Math.abs(x - at) < half ? (1 + Math.cos((Math.PI * (x - at)) / half)) / 2 : 0);

/** The upper face across the tile, as a height above the underside of its trough. `seen` runs from 0 to `c`. */
const FORMS = {
  wave: ({ c, over, t, h, p = 1.5, n = 1, crest = 0.42 }) => { const at = c + over * crest; return (x) => t + (h - t) * ((1 + Math.cos((2 * Math.PI * n * (x - at)) / c)) / 2) ** p; },
  roll: ({ b, c, over, t, h, w = over / 2 + 10, n = 1, dish = 3 }) => {
    const rolls = Array.from({ length: n }, (_, i) => b - w - (i * c) / n);
    return (x) => {
      const u = (((x - over) * n) / c) % 1; const bed = t + dish * Math.abs(2 * (u < 0 ? u + 1 : u) - 1) ** 3;
      return Math.max(bed, ...rolls.map((at) => { const d = Math.abs(x - at) / w; const foot = 1.22; return d < 1 ? t + (h - t) * (0.1 + 0.9 * (1 - d * d) ** 0.55) : d < foot ? t + (h - t) * 0.1 * smooth((foot - d) / (foot - 1)) : 0; }));
    };
  },
  soft: ({ b, c, over, t, h, w = over / 2 + 0.17 * c }) => {
    const at = b - w; const rise = 0.42 * (h - t);
    return (x) => { const u = clamp((x - over) / (at - w - over)); return t + rise * (1 - u) ** 2.2 + (h - t) * (x > at ? bow(x, at, w * 1.75) : bow(x, at, w * 1.15)); };
  },
  troughs: ({ c, over, t, h, n = 2, strip = 0.12, p = 4, middle = 1 }) => (x) => {
    let u = (x - over) / c; if (u < 0) u += 1;
    const s = strip / 2; const v = (u * n) % 1; const inner = clamp((v - s * n * 0.6) / (1 - 1.2 * s * n));
    const place = Math.round(u * n); const side = place === 0 || place === n;
    return t + (h - t) * (side ? 1 : middle) * Math.abs(2 * inner - 1) ** p + (1 - Math.abs(2 * inner - 1) ** p) * 0;
  },
  // A section through knots: parts of the cover from the left, with the height there as a part of the profile.
  knots: ({ c, t, h, knots, soft = true }) => (x) => {
    const u = x / c; const i = knots.findIndex(([a]) => a > u);
    if (i <= 0) return t + (h - t) * knots.at(i)[1];
    const [[a, p], [b, q]] = [knots[i - 1], knots[i]]; const f = (u - a) / (b - a);
    return t + (h - t) * (p + (q - p) * (soft ? smooth(f) : f));
  },
  flat: ({ t, camber = 0, c, over }) => (x) => t + camber * (1 - (2 * clamp((x - over) / c) - 1) ** 2),
  ribbed: ({ c, over, t, h, ribs = 0, edge = 15, wide = 26 }) => {
    const at = Array.from({ length: ribs }, (_, i) => over + (c * (i + 0.5)) / ribs);
    return (x) => { const y = x < over ? x + c : x; const side = Math.min(Math.abs(y - over), Math.abs(y - over - c)); return t + (h - t) * Math.max(1 - smooth((side - edge * 0.45) / (edge * 0.75)), ...at.map((a) => 0.8 * (1 - smooth((Math.abs(y - a) - wide * 0.25) / (wide * 0.35))))); };
  },
};

// Reliefs on the face: bodies of their own, so that their outline stays sharp. Each is a pile of rings or a bent bar.
/** Rings of the same number of points above each other, closed below and above. */
function pile(rings) {
  const n = rings[0].length; const points = rings.flat(); const faces = [];
  for (let i = 0; i < rings.length - 1; i += 1) for (let k = 0; k < n; k += 1) { const q = (k + 1) % n; const [a, b] = [i * n, (i + 1) * n]; faces.push([a + k, a + q, b + q], [a + k, b + q, b + k]); }
  const mean = (ring) => [0, 1, 2].map((d) => ring.reduce((sum, p) => sum + p[d], 0) / n);
  points.push(mean(rings[0]), mean(rings.at(-1)));
  const [low, high] = [points.length - 2, points.length - 1]; const last = (rings.length - 1) * n;
  for (let k = 0; k < n; k += 1) { const q = (k + 1) % n; faces.push([low, q, k], [high, last + k, last + q]); }
  return { points, faces };
}
const RELIEFS = {
  /** A leaf with a bulge in its middle. */
  hart: ({ x, y, w, k, z, rise }) => {
    const side = (s) => Array.from({ length: 24 }, (_, i) => { const v = s * (1 - (2 * i) / 24); return [s * (w / 2) * (0.3 * Math.max(0, 1 - v * v) ** 0.8 + 0.7 * Math.exp(-((v / 0.24) ** 2))) * (Math.abs(v) === 1 ? 0 : 1), (-v * k) / 2]; });
    const loop = [...side(1), ...side(-1)];
    return pile([[1, 0], [1, 0.45], [0.9, 0.62], [0.68, 0.72], [0.62, 0.95], [0.54, 1]].map(([f, u]) => loop.map(([px, py]) => [x + px * f, y + py * f, z + rise * u])));
  },
  ruit: ({ x, y, w, k, z, rise }) => pile([[1, 0], [1, 0.4], [0.92, 0.58], [0.7, 0.62], [0.64, 0.92], [0.57, 1]].map(([f, u]) => [[0, -k / 2], [w / 2, 0], [0, k / 2], [-w / 2, 0]].map(([px, py]) => [x + px * f, y + py * f, z + rise * u]))),
  bol: ({ x, y, w, z, rise }) => pile(Array.from({ length: 7 }, (_, i) => { const a = (i * Math.PI) / 13; return Array.from({ length: 28 }, (_u, j) => [x + (w / 2) * Math.cos(a) * Math.cos((j * Math.PI) / 14), y + (w / 2) * Math.cos(a) * Math.sin((j * Math.PI) / 14), z + rise * Math.sin(a)]); })),
  rib: ({ x, y, w, k, z, rise, lean = 0 }) => {
    const a = (lean * Math.PI) / 180;
    return pile([[0, 0], [0, 0.6], [0.8, 0.9], [2, 1]].map(([d, u]) => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([p, q]) => { const [px, py] = [p * (w / 2 - d), q * (k / 2 - d)]; return [x + px * Math.cos(a) - py * Math.sin(a), y + px * Math.sin(a) + py * Math.cos(a), z + rise * u]; })));
  },
  /** Half a ring, w across and k broad. */
  maan: ({ x, y, w, k, z, rise }) => {
    const r = w / 2; const n = 30; const section = [[-k / 2, 0], [k / 2, 0], [k / 2, 0.6], [k / 2 - 2, 1], [2 - k / 2, 1], [-k / 2, 0.6]]; const m = section.length;
    const points = Array.from({ length: n + 1 }, (_, i) => { const a = (Math.PI * i) / n; return section.map(([d, u]) => [x + (r + d) * Math.cos(a), y + (r + d) * Math.sin(a), z + rise * u]); }).flat(); const faces = [];
    for (let i = 0; i < n; i += 1) for (let j = 0; j < m; j += 1) { const q = (j + 1) % m; const [a, b] = [i * m, (i + 1) * m]; faces.push([a + j, a + q, b + q], [a + j, b + q, b + j]); }
    for (let j = 1; j < m - 1; j += 1) faces.push([0, j + 1, j], [n * m, n * m + j, n * m + j + 1]);
    return { points, faces: faces.map(([a, b, c]) => [a, c, b]) };
  },
};

/** Lines of a grid: every place that matters with two beside it, and enough between them. */
function lines(from, to, marks, most) {
  const all = [...new Set([from, to, ...marks.filter((v) => v > from && v < to)].map((v) => Math.round(v * 100) / 100))].sort((a, b) => a - b);
  const kept = all.filter((v, i) => !i || v === to || v - all[i - 1] > 0.25);
  return kept.flatMap((v, i) => { if (!i) return [v]; const gap = v - kept[i - 1]; const n = Math.max(1, Math.ceil(gap / most)); return Array.from({ length: n }, (_, k) => kept[i - 1] + (gap * (k + 1)) / n); });
}
const around = (v, r) => [v - r, v - r / 2, v, v + r / 2, v + r];

/** The closed mesh of a grid. `inside(i, j)` leaves out cells; `at` puts a point of the grid in its place. */
function skin(xs, ys, top, bottom, inside, at) {
  const [n, m] = [xs.length, ys.length]; const points = []; const faces = []; const index = new Map();
  const point = (i, j, up) => {
    const key = (j * n + i) * 2 + (up ? 1 : 0);
    if (!index.has(key)) { const [x, y] = at(xs[i], ys[j]); const [high, low] = [top(xs[i], ys[j]), bottom(xs[i], ys[j])]; index.set(key, points.length); points.push([x, y, up ? Math.max(high, low + 0.4) : low]); }
    return index.get(key);
  };
  const cell = (i, j) => i >= 0 && j >= 0 && i < n - 1 && j < m - 1 && inside((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2);
  const quad = (a, b, c, d) => faces.push([a, b, c], [a, c, d]);
  for (let j = 0; j < m - 1; j += 1) for (let i = 0; i < n - 1; i += 1) {
    if (!cell(i, j)) continue;
    const [a, b, c, d] = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]];
    quad(...[a, b, c, d].map((p) => point(...p, true)));
    quad(...[d, c, b, a].map((p) => point(...p, false)));
    for (const [p, q, beside] of [[a, b, [i, j - 1]], [b, c, [i + 1, j]], [c, d, [i, j + 1]], [d, a, [i - 1, j]]]) if (!cell(...beside)) quad(point(...p, false), point(...q, false), point(...q, true), point(...p, true));
  }
  return { points, faces };
}

/**
 * A tile with a lock on its left side and at its head. b is its width, l its length, c its cover, lath the batten
 * spacing, t its thickness and h the height of its section. `side` gives it a flap over the verge.
 */
function interlocking({ b, l, c, lath, t, h, form, shape = {}, raised = 0, nibs = 1, reliefs, ribsUnder = 0, joint = false, taper = 0.028, foot = 'recht', rise = 0, headLock = true, verge, cut }) {
  const over = b - c; const lap = l - lath; const plainProfile = FORMS[form]({ b, c, over, t, h, ...shape });
  // A verge tile: `wide` its width, its side hangs `foot` below the battens at the foot and `head` at the head.
  // On the left a tile with rolls has one on both sides; `dubbel` is that tile without a side.
  const left = verge && verge.kind !== 'rechts'; const right = verge?.kind === 'rechts';
  const [x0, x1] = [left ? b - verge.wide : 0, right ? verge.wide : b];
  const middle = left && !['flat', 'troughs', 'ribbed'].includes(form) ? (x0 + b) / 2 : -Infinity;
  const profile = (x) => plainProfile(x < middle ? 2 * middle - x : x);
  const hangs = verge?.foot ? (x) => (left ? x < x0 + t : x > x1 - t) : () => false;
  const flat = form === 'flat'; const base = raised;
  const r = Math.min(4, t * 0.32); // The easing of the edges.
  const cover = c + Math.min(6, over * 0.12); // From here on the tile lies over the lock of the next one.
  const lift = headLock ? Math.min(6, t * 0.45) : 0; // The step down to the head, where the next tile lies.
  const seen = l - 0.62 * lap; // The end of the visible face.
  // Where the lock begins, and the corner that is left out at the head.
  const [inner, outer, corner] = [0.5 * lap, 0.78 * lap, l - 0.56 * lap];
  const [split, wall] = [over * 0.42, Math.min(9, over * 0.2)];
  // The thickness is measured square to the face: the steeper it is, the more it takes upward.
  const slope = (x) => (profile(x + 0.5) - profile(x - 0.5));
  const under = (x) => { const s = slope(x); return profile(x) - t * Math.min(2.1, Math.hypot(1, s)); };
  const sheet = (x) => base + profile(x);
  const back = (x) => Math.max(base, base + under(x));
  // The lock: a gutter between two ribs, that stay under the cover of the tile beside it.
  const roof = (x) => back(x + c) - 1.5;
  const least = Math.min(...Array.from({ length: 9 }, (_, i) => roof((over * i) / 8)));
  const floor = Math.max(5, least - 13);
  const gutter = (x) => {
    const ribs = Math.max(plateau(x, 1.5, wall, 1.8), over > 26 ? plateau(x, split, split + wall * 0.7, 1.8) : 0);
    return floor + ribs * Math.max(0, Math.min(roof(x) - floor, 14));
  };
  // Ribs over the head follow the face, with a dip between them.
  const headRibs = (y) => (headLock ? 6 * Math.max(plateau(y, l - 11, l - 5, 2.5), lap > 60 ? plateau(y, seen + 4, seen + 8, 2.5) * 0.9 : 0, lap > 74 ? plateau(y, l - 0.34 * lap, l - 0.34 * lap + 5, 2.5) * 0.8 : 0) : 0);
  const footLine = (x) => (foot === 'segment' ? rise * ((2 * clamp((x - over) / (b - over)) - 1) ** 2) : 0);
  const mid = (over + b) / 2;
  const locked = (x) => !left && x < over - 1e-6;
  const top = (x, y) => {
    if (locked(x)) return gutter(x) - ease(l - y, 2);
    const down = lift * smooth((y - seen) / 3) * (headLock ? 1 : 0);
    const raw = sheet(x) - down + (y > seen ? headRibs(y) * smooth((x - over) / 5) * smooth((c + 0.2 * over - x) / 5) : 0);
    const eased = Math.max(ease(y, r), ease(l - y, 2), ease(x1 - x, r), left ? ease(x - x0, r) : x < over + r && y < seen ? ease(x - over, Math.min(r, 2.5)) : 0);
    return raw - eased - (joint ? 5 * plateau(x, mid - 1.5, mid + 1.5, 1.5) : 0);
  };
  // Nibs under the lowest places of the head, a rib along the foot that closes on the tile below, and stiffening ribs.
  const half = nibs === 1 ? 24 : 17;
  const spots = Array.from({ length: nibs }, (_, i) => {
    const [e0, e1] = [left ? Math.max(x0 + t, over - (b - x0 - c) / 2) : over, Math.min(c, x1 - (right ? t : 0))]; const [from, to] = [e0 + ((e1 - e0) * i) / nibs + half + 4, e0 + ((e1 - e0) * (i + 1)) / nibs - half - 4]; let best = (from + to) / 2; let least = Infinity;
    for (let x = from; x <= to; x += 4) { const cost = Math.max(...[-half, 0, half].map((d) => back(x + d))) + 0.03 * Math.abs(x - (from + to) / 2); if (cost < least) [best, least] = [x, cost]; }
    return best;
  });
  const [n0, n1] = [l - 24, l - 10];
  const stiff = Array.from({ length: ribsUnder }, (_, i) => over + ((i + 0.5) * (c - over)) / ribsUnder);
  const bottom = (x, y) => {
    if (locked(x)) return Math.max(0, floor - 7) * smooth((over - x) / 6);
    if (hangs(x) && y > 2 && y < l - 75) return -(verge.foot + ((verge.head - verge.foot) * y) / (l - 75));
    let z = back(x);
    // The cover ends above the ribs of the lock below it.
    if (x > cover && !right) z = Math.min(Math.max(z, floor + 1.5), base + profile(x) - 0.55 * t);
    if (headLock && y > seen) z = Math.min(z, sheet(x) - lift - 5);
    for (const at of stiff) z = Math.min(z, z - (z - 0) * plateau(x, at - 3, at + 3, 2) * plateau(y, 18, l - 40, 6));
    // The end of the cover hooks behind the outer rib of the lock.
    const hook = x > cover && !right ? plateau(x, c + wall + 3.5, c + split - 3, 2) * plateau(y, 6, l - 0.66 * lap, 4) : 0;
    if (hook && over > 26) z -= hook * Math.max(0, z - floor - 2.5);
    const [lip0, lip1] = [left ? x0 + t : over, right ? x1 - t : cover];
    const lips = x > lip0 + 6 && x < lip1 ? Math.max(plateau(y, 6, 13, 2), lap > 66 ? plateau(y, 0.5 * lap, 0.5 * lap + 6, 2) : 0) * smooth((x - lip0 - 6) / 3) * smooth((lip1 - x) / 3) : 0;
    z -= lips * Math.min(7, 3 + lift);
    for (const at of spots) z += (-16 - z) * plateau(x, at - half + 4, at + half - 4, 4) * plateau(y, n0 + 0.6, n1 - 3, y < (n0 + n1) / 2 ? 0.6 : 5);
    return z + Math.max(ease(y, 1.5), 0);
  };
  const [halfRib, profileStep] = [2.5, flat ? 40 : form === 'knots' ? c / 64 : Math.max(5, c / 34)];
  const all = lines(x0, x1, [...around(1.5, 1.5), ...around(wall, 1.8), ...around(split, 1.8), ...around(split + wall * 0.7, 1.8), over - 6, over - 3, over - 0.3, over, over + 0.6, over + 1.5, over + r, c, cover - 0.3, cover, c + wall + 1.5, c + wall + 3.5, c + split - 3, c + split - 1, b - r, b - r * 0.5, b - r * 0.2, b - r * 0.05, x0 + r * 0.05, x0 + r * 0.2, x0 + r * 0.5, x0 + r, x1 - r * 0.05, x1 - r * 0.2, x1 - r * 0.5, x1 - r, ...(verge?.foot ? [left ? x0 + t : x1 - t].flatMap((v) => [v - 0.3, v]) : []), ...(middle > 0 ? [middle] : []),
    ...spots.flatMap((s) => [s - half, s - half + 4, s + half - 4, s + half]), ...stiff.flatMap((s) => [s - 5, s - 3, s + 3, s + 5]), ...(form === 'roll' ? Array.from({ length: shape.n ?? 1 }, (_, i) => { const w = shape.w ?? over / 2 + 10; const at = b - w - (i * c) / (shape.n ?? 1); return [-1.22, -1.1, -1, -0.985, -0.95, -0.88, -0.75, -0.55, -0.3, 0, 0.3, 0.55, 0.75, 0.88, 0.95, 0.985, 1].map((f) => at + f * w); }).flat() : []),
    ...(joint ? [mid - 3, mid - 1.5, mid + 1.5, mid + 3] : [])], profileStep);
  // A narrower tile leaves out a strip; what lies to its right closes up.
  const [gap0, gap1] = cut ?? [Infinity, Infinity];
  const xs = cut ? [...all.filter((x) => x < gap0 - 0.3), gap0, gap1, ...all.filter((x) => x > gap1 + 0.3)] : all;
  const ys = lines(0, l, [1.9, 2.1, l - 75.2, l - 75, r * 0.05, r * 0.2, r * 0.5, r, 4, 6, 13, 15, 0.5 * lap - 2, 0.5 * lap, 0.5 * lap + 6, 0.5 * lap + 8, inner, outer, seen - 0.2, seen + 0.5, seen + 1.5, seen + 3, seen + 5, seen + 8, seen + 10.5, corner, l - 0.34 * lap - halfRib, l - 0.34 * lap, l - 0.34 * lap + 5, l - 0.34 * lap + 5 + halfRib, n0, n0 + 0.6, n1 - 3, n1, n1 + 2, l - 13.5, l - 11, l - 5, l - 2.5, l - 0.8, l - 0.2], 60);
  const inside = (x, y) => (!left && x < over && headLock ? y > (x < split - 1.8 ? outer : inner) : !(headLock && !right && x > cover && y > corner));
  // The tile is a little narrower at its head, and its foot can be curved.
  const at = (x, y) => [x - (x >= gap1 ? gap1 - gap0 : 0) - (headLock && !verge && !cut && x > over ? taper * over * 1.2 * (y / l) * ((x - over) / (b - over)) : 0), y + footLine(x) * (1 - clamp(y / seen))];
  const ornaments = (reliefs ?? []).map((r, i) => {
    const [x, y, w, k] = [over + r.x * c, r.y * seen, r.w * c, (r.k ?? 0) * seen + (r.thick ?? 0)];
    return { id: `ornament-${i + 1}`, ...RELIEFS[r.kind]({ ...r, x, y, w, k, z: sheet(x) - 2, rise: r.rise + 2 }) };
  });
  return [{ id: 'pan', ...skin(xs, ys, top, bottom, inside, at) }, ...ornaments];
}

/** The old pantile without locks: the roll lies over the edge of the next tile, and two corners are left out. */
function hollow({ b, l, c, lath, t, h, shape = {} }) {
  const over = b - c; const lap = l - lath; const profile = FORMS.wave({ b, c, over, t, h, p: 1.35, crest: 0.4, ...shape });
  const slope = (x) => profile(x + 0.5) - profile(x - 0.5); const r = Math.min(4, t * 0.32);
  const sink = (x) => (x < over ? (t + 1.5) * smooth((over - x) / (0.7 * over)) : 0);
  const top = (x, y) => profile(x) - sink(x) - Math.max(ease(y, r), ease(l - y, r), ease(x, r), ease(b - x, r));
  const low = (x) => Math.max(0, profile(x) - sink(x) - t * Math.min(2.1, Math.hypot(1, slope(x))));
  const mid = over + 0.42 * (c - over); const [n0, n1] = [l - 24, l - 10];
  const bottom = (x, y) => { const z = low(x); return z + (-16 - z) * plateau(x, mid - 18, mid + 18, 5) * plateau(y, n0 + 0.6, n1 - 3, y < (n0 + n1) / 2 ? 0.6 : 5) + ease(y, 1.5); };
  // The corners are cut askew: at the foot on the left and at the head on the right.
  const [cut, wide] = [0.92 * lap, over * 0.86];
  const xs = lines(0, b, [r * 0.1, r * 0.5, r, wide * 0.5, wide, b - wide, b - wide * 0.5, b - r, b - r * 0.5, b - r * 0.1, mid - 23, mid - 18, mid + 18, mid + 23], Math.max(5, b / 40));
  const ys = lines(0, l, [r * 0.1, r * 0.5, r, l - r, l - r * 0.5, l - r * 0.1, n0, n0 + 0.6, n1 - 3, n1, n1 + 2], 40);
  const at = (x, y) => { const v = y / l; const from = cut * smooth((wide - x) / 5 + 0.5); const to = l - cut * smooth((x - (b - wide)) / 5 + 0.5); return [x - 0.02 * b * v * (x / b), from + (to - from) * v]; };
  const place = (x, y) => at(x, y)[1];
  return [{ id: 'pan', ...skin(xs, ys, (x, y) => top(x, y), (x, y) => bottom(x, place(x, y)), () => true, at) }];
}

const FEET = {
  recht: () => 0,
  rond: (u, rise) => rise * (1 - Math.sqrt(Math.max(0, 1 - u * u))),
  korfboog: (u, rise) => rise * (1 - Math.max(0, 1 - Math.abs(u) ** 2.3) ** (1 / 2.3)),
  segment: (u, rise) => rise * u * u,
  punt: (u, rise) => rise * Math.abs(u),
  'ronde-hoek': (u, rise, b) => { const d = (1 - Math.abs(u)) * (b / 2); return d < rise ? rise - Math.sqrt(Math.max(0, rise * rise - (rise - d) ** 2)) : 0; },
  lobben: (u, rise) => { const v = 2 * Math.abs(u) - 1; return rise * (1 - Math.sqrt(Math.max(0, 1 - v * v))); },
};
const RISE = { rond: 0.5, korfboog: 0.3, segment: 0.2, punt: 0.42, 'ronde-hoek': 0.14, lobben: 0.36 };

/** A plain tile: slightly curved up its length and across, with eased edges, tapered nibs and nail holes. */
function plain({ b, l, t, foot = 'recht', rise, nibs = 2, grooves = 0, camber = 3 }) {
  const up = rise ?? (RISE[foot] ?? 0) * b; const line = (x) => FEET[foot]((2 * x) / b - 1, up, b); const r = Math.min(3, t * 0.25);
  const spots = nibs === 1 ? [b / 2] : [0.27 * b, 0.73 * b]; const [n0, n1] = [l - 19, l - 4];
  const holes = (nibs === 1 ? [0.22, 0.78] : [0.38, 0.62]).map((f) => [b * f, l - 32]);
  const curve = (x, y) => camber * (1 - ((2 * y) / l - 1) ** 2) + 0.35 * camber * (1 - ((2 * x) / b - 1) ** 2);
  const at = (x, v) => { const from = line(x); return [x, from + (l - from) * v]; };
  const gap = (x) => (foot === 'lobben' ? Math.abs(x - b / 2) : Infinity);
  const groove = (x, y) => (grooves ? 2 * (1 - Math.abs(Math.sin((Math.PI * grooves * x) / b)) ** 0.6) * smooth((y - line(x) - 8) / 8) * smooth((l - 55 - y) / 8) : 0);
  const away = (x, v) => Math.min(x, b - x, v * (l - line(x)) / Math.max(1, Math.hypot(1, (line(Math.min(b, x + 1)) - line(Math.max(0, x - 1))) / 2)), (1 - v) * l);
  const top = (x, v) => { const y = at(x, v)[1]; const d = Math.min(...holes.map(([hx, hy]) => Math.hypot(x - hx, y - hy))); return t + curve(x, y) - ease(away(x, v), r) - groove(x, y) - (d < 6 ? 2 * (1 - d / 6) : 0) - (gap(x) < 1.6 ? 1.2 * smooth((l - 70 - y) / 10) : 0); };
  const bottom = (x, v) => { const y = at(x, v)[1]; const z = curve(x, y); return z + (-13 - z) * Math.max(...spots.map((s) => plateau(x, s - 10, s + 10, 4))) * plateau(y, n0 + 0.6, n1 - 2, y < (n0 + n1) / 2 ? 0.6 : 5) + ease(away(x, v), 1); };
  const fine = foot === 'recht' ? [] : Array.from({ length: 37 }, (_, i) => (b / 2) * (1 - Math.cos((Math.PI * i) / 36)));
  const lobes = foot === 'lobben' ? Array.from({ length: 21 }, (_, i) => (b / 4) * (1 - Math.cos((Math.PI * i) / 20))).flatMap((x) => [x, x + b / 2]) : [];
  const xs = lines(0, b, [r * 0.1, r * 0.4, r, b - r, b - r * 0.4, b - r * 0.1, ...spots.flatMap((s) => [s - 14, s - 10, s + 10, s + 14]), ...holes.flatMap(([x]) => around(x, 6)), ...fine, ...lobes, ...(foot === 'lobben' ? [b / 2 - 1.6, b / 2 + 1.6] : []), ...(grooves ? Array.from({ length: grooves * 8 + 1 }, (_, i) => (b * i) / (grooves * 8)) : [])], 14);
  const vs = lines(0, 1000, [r * 0.1, r * 0.4, r, 12, 20, l - 70, l - 60, l - 38, l - 32, l - 26, n0, n0 + 0.6, n1 - 2, n1, l - r, l - r * 0.4, l - r * 0.1].map((y) => (1000 * y) / l), 90).map((v) => v / 1000);
  return [{ id: 'pan', ...skin(xs, vs, top, bottom, () => true, at) }];
}

/** The flap of a plain verge tile: it hangs over the gable along the part of the tile that stays in sight. */
function flap({ kind, wide, foot, head }, { b, lath, t }) {
  const [x0, x1] = kind === 'rechts' ? [wide - t, wide] : [b - wide, b - wide + t]; const [y0, y1] = [2, Math.max(lath - 2, 20)]; const [e, z] = [Math.min(2, t / 5), t * 0.6];
  // Rings from the lower edge to inside the tile; the lowest one is a little smaller, so that the edge is eased.
  const ring = (i, low, high) => [[x0 + i, y0 + i, low], [x1 - i, y0 + i, low], [x1 - i, y1 - i, high], [x0 + i, y1 - i, high]];
  return { id: 'zijkant', ...pile([ring(e, -foot, -head), ring(0, -foot + e, -head + e), ring(0, z, z)]) };
}

/** Every solid of a tile, from the sizes of its component and what its type says of the shape. */
export function panOf({ b, l, c, lath, t, h }, { form, ...own }) {
  if (![b, l, c, lath, t].every((v) => v > 0) || c > b || lath > l) throw new Error('A roof tile needs a cover and a batten spacing within its sizes');
  if (form === 'leipan') return plain({ b, l, t, ...own });
  if (form === 'hol') return hollow({ b, l, c, lath, t, h, ...own });
  if (!FORMS[form]) throw new Error(`Unknown form of roof tile "${form}"`);
  return interlocking({ b, l, c, lath, t, h, form, ...own });
}

/** The kind of face of the tiles that are known by their section on the roof. */
const KINDS = {
  wave: { form: 'wave', shape: { p: 1.45 } }, roll: { form: 'roll' }, troughs: { form: 'troughs', nibs: 2, shape: { n: 2, strip: 0.14, p: 5 } }, flat: { form: 'flat', raised: 11, nibs: 2, ribsUnder: 4 },
  double: { form: 'knots', nibs: 2, shape: { knots: [[0, 0.1], [0.12, 0], [0.27, 0], [0.45, 1], [0.55, 1], [0.73, 0], [0.8, 0], [0.96, 1], [1.04, 1], [1.14, 0.55]] } },
};
/** The solids of such a tile at a batten spacing, whole, as a verge tile (`side`, `verge`) or without a strip (`cut`). */
export function panFrom(tile, { lath = (tile.lath[0] + tile.lath[1]) / 2, side = 'geen', verge, cut, ...more } = {}) {
  const { form, width: b, length: l, cover: c, height: h, thickness: t } = tile;
  const edge = verge ?? (side === 'geen' ? undefined : { kind: side, wide: b, foot: 95, head: 70 });
  if (b - c < 4) return [...plain({ b, l, t, ...more }), ...(edge?.foot ? [flap({ wide: b, ...edge }, { b, lath, t })] : [])];
  return panOf({ b, l, c, lath, t, h }, { ...KINDS[form], ...more, ...(edge ? { verge: edge } : {}), ...(cut ? { cut } : {}) });
}
