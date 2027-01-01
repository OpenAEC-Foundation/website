// Roof tiles: the section of a tile with its side lock, how many rows and columns fit a roof
// within the play of the tile, and a tiled roof in space. Pure and dependency-free.
//
// Of a tile, x runs up the slope from its foot, y across the slope from its lock on the left to
// its cover on the right, and z stands on the roof with 0 on top of the tile battens.
const round = (v) => Math.round(v * 100) / 100;
const smooth = (t) => (1 - Math.cos(Math.PI * Math.min(1, Math.max(0, t)))) / 2;
const RAD = Math.PI / 180;
/** The rim that joins the lock of a tile to its body. */
const RIM = 8;
/** Between the lock of a tile and the cover of its neighbour. */
const CLEAR = 3;

/** Heights along the cover of a tile as [part of the cover, part of the height]; between them the line is smooth. */
const FORMS = {
  // One wave: a hollow trough and a round roll over the lock.
  wave: [[0, 0.3], [0.47, 0], [0.53, 0], [1.02, 1], [1.3, 0.5]],
  // A nearly flat tile with a roll over the lock.
  roll: [[0, 0.12], [0.1, 0], [0.62, 0], [0.92, 1], [1.02, 1], [1.2, 0.55]],
  // Two rolls over the width of one tile.
  double: [[0, 0.1], [0.1, 0], [0.3, 0], [0.46, 1], [0.54, 1], [0.7, 0], [0.84, 0], [0.98, 1], [1.02, 1], [1.12, 0.6]],
  // Flat, with two shallow troughs.
  troughs: [[0, 1], [0.1, 1], [0.18, 0], [0.38, 0], [0.46, 1], [0.6, 1], [0.68, 0], [0.88, 0], [0.96, 1], [1.2, 1]],
  flat: [[0, 1], [1.4, 1]],
};
const line = (points, u) => {
  const i = points.findIndex(([a]) => a > u);
  if (i < 0) return points.at(-1)[1];
  if (!i) return points[0][1];
  const [[a, p], [b, q]] = [points[i - 1], points[i]];
  return p + (q - p) * smooth((u - a) / (b - a));
};
const FLAT = new Set(['flat', 'troughs']);

/** The upper side of a tile at y, beside its lock. */
function topOf({ form, cover, height, thickness: t }) {
  const [low, high] = FLAT.has(form) ? [height - (form === 'troughs' ? 7 : 0), height] : [t, height];
  return (y) => low + (high - low) * line(FORMS[form], y / cover);
}

const steps = (from, to, n) => Array.from({ length: n + 1 }, (_, i) => from + ((to - from) * i) / n);
/** The outline between two lines over y, against the clock. */
const between = (ys, under, over) => [...ys.map((y) => [round(y), round(under(y))]), ...[...ys].reverse().map((y) => [round(y), round(over(y))])];
const fineness = (form) => (form === 'flat' ? 1 : form === 'troughs' ? 14 : form === 'double' ? 22 : 16);

/** Small ribs on a line: each is [from, to, height], with a height below zero for one that hangs. */
const ribbed = (ys, at, ribs) => [
  ...ys.filter((y) => !ribs.some(([a, b]) => y >= a && y <= b)).map((y) => [y, at(y)]),
  ...ribs.flatMap(([a, b, h]) => [[a, at(a)], [a + 1, at((a + b) / 2) + h], [b - 1, at((a + b) / 2) + h], [b, at(b)]]),
].sort((p, q) => p[0] - q[0]);
const tidy = (side) => side.map(([y, z]) => [round(y), round(z)]).filter((p, i, all) => !i || p[0] !== all[i - 1][0] || p[1] !== all[i - 1][1]);

/**
 * The lower and upper side of a tile, both from left to right, in three stretches: the lock below
 * the previous tile, the body, and the cover over the lock of the next one. The lock is a pad with
 * two upright ribs, and a rib below the cover hangs between them: that keeps the water out.
 */
function sidesOf(tile, fine = 1) {
  const { width, cover, thickness: t, form } = tile;
  const over = width - cover;
  const top = topOf(tile);
  const under = (y) => Math.max(0, top(y) - t);
  const n = fineness(form) * fine;
  const few = Math.max(1, Math.round(n / 3));
  // The lock stays clear of the cover above it.
  const lid = (y) => Math.max(t * 0.8, top(y + cover) - t - CLEAR);
  const pad = (y) => Math.min(top(y), lid(y));
  const low = (y) => Math.max(0, pad(y) - (pad(y) < top(y) - 0.5 ? t * 0.8 : t));
  const [first, second] = [4, over * 0.55];
  const room = (y) => lid(y) - pad(y);
  const ribs = [first, second].map((y) => [y, y + 6, Math.min(13, room(y), room(y + 6))]).filter(([, , h]) => h > 3);
  const middle = (first + 6 + second) / 2;
  const drop = Math.min(12, room(middle) + CLEAR - 5);
  const hook = ribs.length > 1 && drop > 3 ? [[cover + middle - 3, cover + middle + 3, -drop]] : [];
  const ys = steps(over, cover, n);
  const step = top(over) - pad(over) > 0.6;
  return {
    lock: [ribbed(steps(0, over, few), low, []), ribbed(steps(0, over, few), pad, ribs)],
    body: step ? rimmed(ys, under, top, [low(over), pad(over)]) : [ys.map((y) => [y, under(y)]), ys.map((y) => [y, top(y)])],
    cover: [ribbed(steps(cover, width, few), under, hook), steps(cover, width, few).map((y) => [y, top(y)])],
  };
}
/** The lower and upper side of the body with the rim that joins it to a lock that lies lower. */
function rimmed(ys, under, over, [low, high]) {
  const at = ys[0] + RIM;
  const rest = [at, ...ys.filter((y) => y > at)];
  const [down, up] = [Math.min(low, under(at)), Math.max(high, over(at))];
  return [[[ys[0], down], [at, down], ...rest.map((y) => [y, under(y)])], [[ys[0], up], [at, up], ...rest.map((y) => [y, over(y)])]];
}
const looped = ([lower, upper]) => [...tidy(lower), ...tidy(upper).reverse()];

/**
 * The section across a tile in its pieces: `body` from the lock to the end of the cover, `cover`
 * the piece that lies over the lock of the next tile, and `lock` the piece below the previous one.
 * The lock follows the cover above it, so that two tiles always fit.
 */
export function piecesOf(tile) {
  if (tile.width - tile.cover < 1) return { body: between([0, tile.cover], () => 0, () => tile.thickness) };
  return Object.fromEntries(Object.entries(sidesOf(tile)).map(([name, sides]) => [name, looped(sides)]));
}
/** The whole section across a tile as one outline, for a drawing. */
export function acrossOf(tile) {
  const { width, cover, form } = tile;
  const over = width - cover;
  if (over < 1) return between([0, cover], () => 0, () => tile.thickness);
  const { lock, body, cover: lid } = sidesOf(tile, form === 'flat' ? 1 : 2);
  // A flat tile stands on two ribs.
  const low = height0(tile);
  const feet = FLAT.has(form) && low > 4 ? [over + (cover - over) * 0.25, over + (cover - over) * 0.78].flatMap((y) => [[y - 9, low], [y - 9, 0], [y + 9, 0], [y + 9, low]]) : [];
  const under = feet.length ? [body[0][0], ...feet, body[0].at(-1)] : body[0];
  return looped([[...lock[0], ...under, ...lid[0]], [...lock[1], ...body[1], ...lid[1]]]);
}
/** What closes a verge tile on the right instead of its cover: the roll that turns down over the edge. */
function flangeOf(tile, drop) {
  const { width, cover, thickness: t } = tile;
  const top = topOf(tile);
  if (!FLAT.has(tile.form)) {
    // From its highest point the roll goes round until it hangs down.
    const [z, down] = [top(cover), Math.min(top(cover) * 0.55, width - cover)];
    const round_ = (inset) => steps(0, 90, 10).map((a) => [cover + (width - cover - inset) * Math.sin(a * RAD), z - down + (down - inset) * Math.cos(a * RAD)]);
    return [[...round_(t), [width - t, -drop]], [...round_(0), [width, -drop]]];
  }
  const ys = steps(cover, width - t, 5);
  return [[...ys.map((y) => [y, Math.max(0, top(y) - t)]), [width - t, -drop]], [...ys.map((y) => [y, top(y)]), [width - t * 0.4, top(width - t) - t * 0.25], [width, top(width - t) - t * 0.9], [width, -drop]]];
}
/** A verge tile on the right: the whole tile, of which the end of the cover turns down over the edge. */
export function vergeOf(tile, drop = 95) {
  const { lock, body } = sidesOf(tile, 2);
  const flange = flangeOf(tile, drop);
  return looped([[...lock[0], ...body[0], ...flange[0]], [...lock[1], ...body[1], ...flange[1]]]);
}
/**
 * What one tile is made of in space: [name, outline, from, to] along the tile from its foot. The
 * cover ends where the next row lies over it, and the lock begins there, so that nothing cuts through.
 */
export function partsOf(tile, lath, { verge = false, drop = 95 } = {}) {
  const { length } = tile;
  const pieces = piecesOf(tile);
  return [['', pieces.body, 0, length], ['-wel', verge ? looped(flangeOf(tile, drop)) : pieces.cover, 0, lath], ['-sluiting', pieces.lock, length - lath, length]].filter(([, loop]) => loop);
}
const height0 = (tile) => round(topOf(tile)(tile.cover * 0.3) - tile.thickness);

/**
 * The section along a tile through its trough, lying on a batten: x = 0 is the foot. The tile
 * rises towards its foot, which lies on the head of the tile below; `hook` is the batten behind
 * which its nib grips.
 */
export function alongOf(tile, lath) {
  const { length, thickness: t, form } = tile;
  const low = FLAT.has(form) ? height0(tile) : 0;
  const rise = riseOf(tile, lath);
  const at = (x, z) => [round(x), round(z + rise * (length - HEAD - x))];
  const nib = length - HEAD + 2;
  return [
    ...(low > 4 ? [at(0, low - 5), at(10, low - 5), at(16, low)] : FLAT.has(form) ? [at(0, low)] : [at(1, 1 - LIP), at(13, 1 - LIP), at(18, 0)]), ...(low > 4 ? [at(nib - 44, low), at(nib - 40, 0), at(nib - 8, 0)] : []),
    ...(low > 4 ? [] : [at(nib - 0.5, low)]), at(nib, -16), at(nib + 9, -16), at(nib + 14, low),
    at(length, low), ...(FLAT.has(form) ? [at(length, low + t)] : HEADS.flatMap(([a, b]) => [at(length - a, t), at(length - a - 1, t + 6), at(length - b + 1, t + 6), at(length - b, t)])),
    ...(FLAT.has(form) ? [] : [at(2, t)]), at(0, low + t - (FLAT.has(form) ? 0 : 2)),
  ];
}
/** How far the head of a tile reaches past the upper edge of its batten. */
export const HEAD = 24;
/** A hollow tile rests on the one below with a lip below its foot; two ribs across its head stop the water there. */
const LIP = 9;
const HEADS = [[0, 9], [34, 42]];
/** How much a tile rises per mm towards its foot, to lie on the one below. */
export const riseOf = ({ thickness, form }, lath) => (thickness + (FLAT.has(form) ? 1 : LIP)) / lath;
/** A solid drawn out along y, up the slope: seen from its foot the lock of a tile lies on the left. */
const upSlope = (id, material, loop, from, to, more = {}) => ({ kind: 'extrusion', id, material, x0: from, length: to - from, outline: loop.map(([x, z]) => [-x, z, 0]).reverse(), aim: [0, 90], views: true, part: { ifc: 'IfcCovering' }, ...more });
const block = (x0, x1, z0, z1) => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];
/** One loose tile with its foot at y = 0. `side` makes it a verge tile: 'links' or 'rechts', seen from the eaves. */
export function looseTile(tile, lath, { side = 'geen', material = 'keramiek', drop = 95 } = {}) {
  const { width, cover, length, thickness: t, form, verge } = tile;
  const over = width - cover;
  const flat = FLAT.has(form) || over < 1;
  const top = topOf(tile);
  const under = (x) => Math.max(0, top(x) - t);
  const pieces = piecesOf(tile);
  const board = 12;
  // Where the flange stands; the same places as on a whole roof.
  const left = side === 'links' ? cover - verge[0] + over / 2 - 6 : -Infinity;
  const right = side === 'rechts' ? verge[1] + over / 2 + 6 : Infinity;
  const kept = (loop) => { const xs = loop.map((p) => p[0]); return Math.min(...xs) >= left && Math.max(...xs) <= right ? loop : cutAt(loop, left, right); };
  const out = [];
  const add = (name, loop, from, to, more) => { if (loop?.length > 2) out.push(upSlope(name, material, loop, from, to, more)); };
  const smooth = { seamless: true };
  add('pan', kept(pieces.body), 0, length);
  if (pieces.cover) {
    // A hollow verge tile on the right turns down in a round; a flat one has a straight edge.
    const round_ = side === 'rechts' && !flat;
    add('wel', round_ ? looped(flangeOf({ ...tile, width: Math.max(right + board, cover + 2.5 * t) }, drop)) : kept(pieces.cover), 0, round_ ? length : lath, smooth);
    if (side !== 'links') add('sluiting', kept(pieces.lock), length - lath, length, smooth);
    // Nothing lies over the left side of a left verge tile, so it has no lock.
    else if (left < over) { const xs = steps(left, over, 8); add('rand', looped([xs.map((x) => [x, under(x)]), xs.map((x) => [x, top(x)])]), 0, length, smooth); }
  }
  if (side === 'links') add('zijkant', block(left - board, left, -drop, (flat ? height0(tile) + t : top(left)) + 8), 0, length);
  if (side === 'rechts' && flat) add('zijkant', block(right, right + board, -drop, height0(tile) + t + 8), 0, length);
  // Below: the nibs that hang behind the batten, and what a tile rests on.
  const low = FLAT.has(form) ? height0(tile) : 0;
  const [a, b] = [Math.max(over, left), Math.min(cover, right)];
  const nib = length - HEAD;
  const places = FLAT.has(form) || form === 'double' ? [0.25, 0.75].map((k) => a + (b - a) * k) : [Math.min(Math.max(cover / 2, a + 20), b - 20)];
  places.forEach((x, i) => add(`neus-${i + 1}`, block(x - 18, x + 18, -16, low + 2), nib, nib + 14));
  if (low > 4) places.forEach((x, i) => add(`rib-${i + 1}`, block(x - 9, x + 9, 0, low), 20, nib));
  if (!flat) {
    const [lower, upper] = sidesOf(tile).body.map((edge) => tidy(edge).filter(([x]) => x >= a && x <= b));
    const band = (edge, h) => (h > 0 ? [...edge, ...edge.map(([x, z]) => [x, z + h]).reverse()] : [...edge.map(([x, z]) => [x, z + h]), ...[...edge].reverse()]);
    HEADS.forEach(([p, q], i) => add(`kopribbe-${i + 1}`, band(upper, 6), length - q, length - p));
    add('voetlip', band(lower, 1 - LIP), 1, 13);
  }
  return out;
}
/** One loose ridge tile along x, with the collar that lies over the one before. */
export function looseRidge({ width, step, angular = false }, material = 'keramiek') {
  const solid = (id, loop, x0, x1) => ({ kind: 'extrusion', id, material, x0, length: x1 - x0, outline: loop.map(([y, z]) => [y, z, 0]), views: true, part: { ifc: 'IfcCovering' } });
  return [solid('vorst', ridgeOf(width, angular), 0, step + 45), solid('kraag', ridgeOf(width + 16, angular, 13), 0, 45)];
}

/** The roll beside the section along a tile, from the foot to the head: what is seen behind the cut. */
export function rollOf(tile, lath) {
  const { length, thickness: t, height } = tile;
  const rise = riseOf(tile, lath);
  const at = (x, z) => [round(x), round(z + rise * (length - HEAD - x))];
  return [at(0, t - 2), at(0, height - 7), at(2, height - 2), at(7, height), at(length - 20, height), at(length - 9, height - 5), at(length - 9, t)];
}

/**
 * How `count` steps between `minimum` and `maximum` fill `total`: every number that fits, with its
 * step, and the nearest totals when none does.
 */
export function fit(total, minimum, maximum) {
  const [from, to] = [Math.max(1, Math.ceil(total / maximum - 1e-9)), Math.floor(total / minimum + 1e-9)];
  const options = Array.from({ length: Math.max(0, to - from + 1) }, (_, i) => ({ count: from + i, step: round(total / (from + i)) }));
  return { options, below: round((from - 1) * maximum), above: round(from * minimum) };
}
/** The rows on a slope measured along the battens, from the ridge to the front of the eaves batten. */
export function rowsOn(tile, slope) {
  const free = slope - tile.ridge - tile.eaves;
  const found = fit(free, tile.lath[0], tile.lath[1]);
  const total = (v) => round(v + tile.ridge + tile.eaves);
  // The first row lies on the eaves batten, so there is one row more than there are steps.
  return { rows: found.options.map(({ count, step }) => ({ rows: count + 1, lath: step, play: [round(tile.lath[0] - step), round(tile.lath[1] - step)] })), below: total(found.below), above: total(found.above) };
}
/** The columns between two gables; the verge tiles take their own width at both ends. */
export function columnsOn(tile, width) {
  const free = width - tile.verge[0] - tile.verge[1];
  const found = fit(free, tile.covers[0], tile.covers[1]);
  const total = (v) => round(v + tile.verge[0] + tile.verge[1]);
  return { columns: found.options.map(({ count, step }) => ({ columns: count + 2, cover: step, play: [round(tile.covers[0] - step), round(tile.covers[1] - step)] })), below: total(found.below), above: total(found.above) };
}

const arc = (r, from, to, n) => steps(from, to, n).map((a) => [round(r * Math.cos(a * RAD)), round(r * Math.sin(a * RAD))]);
/** The section of a ridge tile, `width` wide inside, with its springing at z = 0; angular or half round. */
export function ridgeOf(width, angular = false, t = 14) {
  const r = width / 2;
  if (!angular) return [...arc(r + t, 0, 180, 30), ...arc(r, 180, 0, 30)];
  const [a, b, h] = [r + t, r * 0.32, r * 0.62];
  return [[a, 0], [b + t * 0.6, h + t], [-b - t * 0.6, h + t], [-a, 0], [-r, 0], [-b, h], [b, h], [r, 0]].map((p) => p.map(round));
}

/**
 * What makes the outer tiles of a roof verge tiles: on each side a `strip` that carries the tile on to
 * its edge where the lock or the cover would be, and the `flange` that hangs down from it. `left` and
 * `right` are the places of the flange in the tile. A roll at the right turns down in a round.
 */
function vergeParts(tile, { left, right }, drop = 95, board = 12) {
  const { width, cover, thickness: t, form } = tile;
  const over = width - cover;
  const top = topOf(tile);
  const under = (y) => Math.max(0, top(y) - t);
  const strip = (from, to) => { if (to - from < 0.5) return null; const ys = steps(from, to, 8); return looped([ys.map((y) => [y, under(y)]), ys.map((y) => [y, top(y)])]); };
  const hang = (x0, x1, z) => block(x0, x1, -drop, z);
  const out = {};
  if (left !== undefined) out.left = { strip: strip(left, over), flange: hang(left - board, left, top(left) + 6) };
  if (right !== undefined) {
    const round_ = !FLAT.has(form) && over >= 1 && right + board >= cover + 2 * t;
    out.right = round_ ? { flange: looped(flangeOf({ ...tile, width: right + board }, drop)) } : { strip: strip(cover, right), flange: hang(right, right + board, top(right) + 6) };
  }
  return out;
}

/**
 * A tiled roof in space. `tile` is a model, `lath` and `cover` the chosen steps, `rows` and `columns`
 * how many tiles there are. With `pitch` the roof stands: its ridge lies along y above x = 0 and
 * `both` adds the other slope. Without a pitch it lies flat with its foot at x = 0. `verge` gives
 * the outer tiles their flange, `ridge` lays the ridge tiles.
 */
export function tiledRoof({ tile: model, lath, cover, rows, columns, pitch = 0, both = false, verge = true, ridge = false, material = 'keramiek', wood = 'hout-vuren-c18', battens = true }) {
  const tile = { ...model, width: model.width - model.cover + cover, cover };
  const lock = model.width - model.cover;
  const { length } = tile;
  const rise = riseOf(tile, lath);
  const lean = Math.atan(rise) / RAD;
  const pieces = piecesOf(tile);
  const parts = partsOf(tile, lath);
  // Of the first row the battens start at the eaves; the ridge lies `tile.ridge` above the last.
  const top = tile.eaves + (rows - 1) * lath;
  const slope = top + tile.ridge;
  const wide = verge ? tile.verge[0] + tile.verge[1] + (columns - 2) * cover : columns * cover;
  const [c, s] = [Math.cos(pitch * RAD), Math.sin(pitch * RAD)];
  const solids = [];
  const sides = both && pitch ? [0, 1] : [0];
  /** Puts something of the flat roof, tilted by `tilt`, on its slope: x, y and z are places on the flat roof. */
  const put = (side, solid, [x, across, z], tilt = 0) => {
    // Seen from the eaves the lock lies on the left. Up the slope along x that is where y is highest.
    const y = solid.outline ? wide - across : across;
    if (solid.outline) solid = { ...solid, outline: solid.outline.map(([a, ...rest]) => [-a, ...rest]).reverse() };
    if (!pitch) return { ...solid, views: true, ...(tilt ? { aim: [-tilt, 0] } : {}), move: [x, y, z] };
    const [u, up] = [x * c - z * s - slope * c, x * s + z * c - slope * s];
    return { ...solid, views: true, aim: [pitch - tilt, side ? 180 : 0], move: side ? [-u, wide - y, up] : [u, y, up] };
  };
  const extrusion = (id, outline, from, to, ifc, m = material, more = {}) => ({ kind: 'extrusion', id, material: m, outline: outline.map(([y, z]) => [y, z, 0]), x0: from, length: to - from, part: { ifc }, ...more });
  const highest = Math.max(...pieces.body.map((p) => p[1]));
  for (const side of sides) {
    const name = side ? 'achter' : 'voor';
    for (let r = 0; r < rows; r += 1) {
      // Every row hooks behind its own batten; a tile laid in bond shifts half a tile.
      const hook = tile.eaves + r * lath;
      const foot = hook + HEAD - length;
      const lift = rise * (length - HEAD);
      const shift = tile.bond && r % 2 ? cover / 2 : 0;
      const count = columns + (shift ? 1 : 0);
      // Up to the next row; the upper row goes on below the ridge.
      const seen = r < rows - 1 ? lath : length - 2;
      const places = Array.from({ length: count }, (_, k) => (verge ? tile.verge[0] - cover + k * cover - shift - lock * 0.5 : k * cover - shift));
      // The tiles at both edges: the first and the last of which a part of the body is left.
      const [low, high] = verge ? [-6, wide + 6] : [0, wide + lock];
      const first = places.findIndex((at) => low - at < cover - 1);
      const last = places.findLastIndex((at) => high - at > lock + 1);
      for (const [k, at] of places.entries()) {
        if (verge && (k < first || k > last)) continue;
        const id = `pan-${name}-${r + 1}-${k + 1}`;
        const tint = { tint: (((r * 7 + k * 3 + r * k) % 7) + 1) / 7 };
        const lay = (part, loop, from, to, more) => { if (loop?.length > 2) solids.push(put(side, extrusion(part, loop, from, to, 'IfcCovering', material, { ...tint, seamless: true, ...more }), [foot, at, lift], lean)); };
        const edges = verge ? vergeParts(tile, { left: k === first ? low - at : undefined, right: k === last ? high - at : undefined }) : {};
        const clip = (loop) => { const xs = loop.map((p) => p[0] + at); return Math.min(...xs) >= low - 0.01 && Math.max(...xs) <= high + 0.01 ? loop : cutAt(loop, low - at, high - at); };
        for (const [part, loop, from, to] of parts) {
          if ((part === '-wel' && edges.right) || (part === '-sluiting' && edges.left)) continue;
          // No row lies over the upper one, so there the cover runs on to the head of the tile.
          lay(`${id}${part}`, clip(loop), from, part === '-wel' && r === rows - 1 ? length : to, { seamless: part !== '' });
        }
        for (const [edge, { strip, flange }] of Object.entries(edges).filter(([, e]) => e)) {
          const word = edge === 'left' ? 'links' : 'rechts';
          lay(`${id}-rand-${word}`, strip, 0, length);
          // A round edge reaches a little below the next row, or a slit would show under its foot.
          lay(`gevelpan-${name}-${word}-${r + 1}`, flange, 0, strip === undefined ? Math.min(seen + 14, length - 2) : seen);
        }
      }
      if (battens) solids.push(put(side, { kind: 'box', id: `panlat-${name}-${r + 1}`, material: wood, x0: 0, x1: 50, y0: 0, y1: wide, z0: -22, z1: 0, part: { ifc: 'IfcMember' } }, [hook - 50, 0, 0]));
    }
    if (battens) for (const [i, y] of studs(wide, 50, 600).entries()) solids.push(put(side, { kind: 'box', id: `tengel-${name}-${i + 1}`, material: wood, x0: 0, x1: slope, y0: 0, y1: 50, z0: 0, z1: 25, part: { ifc: 'IfcMember' } }, [0, y, -47]));
  }
  if (ridge && pitch) {
    const { width, step } = tile.ridgeTile;
    const angular = FLAT.has(tile.form) || !lock;
    const loop = ridgeOf(width, angular);
    // The ridge tile rests on the rolls of the upper row.
    const z = ((highest + 4) - (width / 2 + 7) * s) / c;
    const collar = ridgeOf(width + 16, angular, 13);
    const total = wide + (verge ? 36 : 0);
    const n = Math.max(1, Math.ceil(total / step));
    for (let i = 0; i < n; i += 1) {
      const from = -(verge ? 18 : 0) + (i * total) / n;
      const turned = (outline) => outline.map(([a, b]) => [-a, b]).reverse();
      const place = { views: true, aim: [0, 90], move: [0, from, z] };
      solids.push({ ...extrusion(`vorst-${i + 1}`, turned(loop), 0, total / n, 'IfcCovering'), ...place, tint: ((i % 7) + 1) / 7 }, { ...extrusion(`vorst-${i + 1}-wel`, turned(collar), 0, 45, 'IfcCovering'), ...place, tint: ((i % 7) + 1) / 7 });
    }
    if (battens) solids.push({ kind: 'box', id: 'ruiter', material: wood, x0: -14, x1: 14, y0: 0, y1: wide, z0: z - 60, z1: z + width / 2 - (angular ? width * 0.2 : 4), part: { ifc: 'IfcMember' } });
  }
  return { solids, size: { slope: round(slope), width: round(wide), rise: round(slope * s), span: round(slope * c) } };
}

/** The section across that roof: the tiles, a batten and its counter battens, each as [material, outline]. */
export function acrossRoof(model, cover, columns, wood = 'hout-vuren-c18') {
  const tile = { ...model, width: model.width - model.cover + cover, cover };
  const wide = columns * cover;
  const box = (x0, x1, y0, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
  return [
    ...Array.from({ length: columns }, (_, k) => [undefined, acrossOf(tile).map(([y, z]) => [round(y + k * cover), z])]),
    [wood, box(0, wide, -22, 0)], ...studs(wide, 50, 600).map((y) => [wood, box(round(y), round(y + 50), -47, -22)]),
  ];
}

const studs = (length, width, spacing) => { const n = Math.max(1, Math.round((length - width) / spacing)); return Array.from({ length: n + 1 }, (_, i) => (i * (length - width)) / n); };
/** A loop without what lies left of `low` or right of `high`. */
export function cutAt(loop, low, high) {
  const half = (points, inside, edge) => points.flatMap((p, i) => {
    const q = points[(i + 1) % points.length];
    const [a, b] = [inside(p[0]), inside(q[0])];
    const cross = a === b ? [] : [[edge, p[1] + ((q[1] - p[1]) * (edge - p[0])) / (q[0] - p[0])]];
    return [...(a ? [p] : []), ...cross];
  });
  return half(half(loop, (x) => x >= low, low), (x) => x <= high, high).map((p) => p.map(round)).filter((p, i, all) => { const q = all.at(i - 1); return Math.hypot(p[0] - q[0], p[1] - q[1]) > 0.01; });
}
