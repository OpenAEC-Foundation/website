// Render materials: a look, such as oak boards or brickwork, becomes maps that repeat without a seam. Everything is
// calculated from a few numbers; no pictures are used. The module runs in a browser and in Node.
//   bake(look, pixels) → { width, height, size: [mm, mm], colour, normal, roughness, relief } with bytes of RGBA
//   ball(look, pixels) → the bytes of a picture of a ball in that material
// A look has: texture, colour (sRGB, 0 to 1), roughness, metallic and opacity, and what its texture needs besides.

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const mix = (a, b, t) => a + (b - a) * t;
const blend = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)];
const step = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const mod = (a, n) => ((a % n) + n) % n;
const tint = (c, k) => [c[0] * k, c[1] * k, c[2] * k];

/** A number from 0 to 1 that always is the same for the same whole numbers. */
export function hash(x, y, s = 0) {
  let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul((s * 1000) | 0, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
/** Smooth noise over a grid of nx by ny cells that repeats; u and v go from 0 to 1. */
function noise(u, v, nx, ny, s) {
  const [x, y] = [u * nx, v * ny]; const [i, j] = [Math.floor(x), Math.floor(y)];
  const [fx, fy] = [x - i, y - j]; const [a, b] = [fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)];
  const at = (p, q) => hash(mod(i + p, nx), mod(j + q, ny), s);
  return mix(mix(at(0, 0), at(1, 0), a), mix(at(0, 1), at(1, 1), a), b);
}
/** Noise of several sizes on top of each other, around 0.5. */
function cloud(u, v, nx, ny, s, octaves = 4) {
  let [sum, weight, all] = [0, 1, 0];
  for (let k = 0; k < octaves; k += 1) { sum += weight * noise(u, v, nx << k, ny << k, s + k); all += weight; weight /= 2; }
  return sum / all;
}
/** Loose stones: the nearest and second nearest of scattered points, as distances in cells, and which stone it is. */
function stones(u, v, nx, ny, s, loose = 0.8) {
  const [x, y] = [u * nx, v * ny]; const [i, j] = [Math.floor(x), Math.floor(y)];
  let [near, next, who, wx, wy] = [9, 9, 0, 0, 0];
  for (let q = -1; q < 2; q += 1) for (let p = -1; p < 2; p += 1) {
    const [a, b] = [mod(i + p, nx), mod(j + q, ny)];
    const dx = i + p + 0.5 + loose * (hash(a, b, s) - 0.5) - x; const dy = j + q + 0.5 + loose * (hash(a, b, s + 1) - 0.5) - y;
    const d = Math.hypot(dx, dy);
    if (d < near) { next = near; near = d; who = hash(a, b, s + 2); wx = dx; wy = dy; } else if (d < next) next = d;
  }
  return { near, next, who, dx: wx, dy: wy };
}

/** The bonds: how many elements repeat along x and y, and which element lies at a place. */
const SHIFTS = { stack: [0], half: [0, 0.5], third: [0, 1 / 3, 2 / 3], quarter: [0, 0.25, 0.5, 0.75], wild: [0, 0.38, 0.71, 0.16, 0.55, 0.87, 0.29, 0.63] };
function layout(look) {
  const { w, l, joint = 0, bond = 'half' } = look; const [W, L] = [w + joint, l + joint];
  if (bond === 'herringbone') {
    // Elements n times as long as wide: those along x and those along y take turns.
    const n = Math.max(2, Math.round(L / W)); const [k, m] = [2 * n, Math.max(1, Math.round((look.span ?? 900) / (2 * n * W)))];
    const size = k * W * m;
    return { size: [size, size], at: (x, y) => {
      const [i, j] = [Math.floor(x / W), Math.floor(y / W)]; const p = mod(i - j, k); const [fx, fy] = [x - i * W, y - j * W]; const all = k * m;
      return p < n ? { a: p * W + fx, b: fy, len: n * W, wide: W, id: [mod(i - p, all), mod(j, all)], turned: false }
        : { a: (k - 1 - p) * W + fy, b: fx, len: n * W, wide: W, id: [mod(i, all) + all, mod(j - (k - 1 - p), all)], turned: true };
    } };
  }
  const shifts = SHIFTS[bond] ?? SHIFTS.half;
  const nx = Math.max(bond === 'stack' ? 2 : 1, Math.round((look.span ?? 900) / L)); const rounds = Math.max(1, Math.round((look.span ?? 900) / (W * shifts.length)));
  const rows = shifts.length * rounds * (shifts.length === 1 ? 1 : 1);
  return { size: [nx * L, rows * W], at: (x, y) => {
    const row = mod(Math.floor(y / W), rows); const from = x - shifts[row % shifts.length] * L; const i = Math.floor(from / L);
    return { a: from - i * L, b: y - Math.floor(y / W) * W, len: L, wide: W, id: [mod(i, nx), row], turned: false };
  } };
}
/** How far a place lies inside its element, from 0 in the joint to 1 on the face. */
const inside = (e, joint, round) => { const d = Math.min(e.a, e.len - e.a, e.b, e.wide - e.b) - joint / 2; return step(0, round, d); };
const one = (look, id, s) => { const all = [look.colour, ...(look.colours ?? [])]; return all[Math.floor(hash(id[0], id[1], s) * all.length) % all.length]; };

/** The grain of wood in an element: `a` along it and `b` across, in millimetres. */
function grain(look, a, b, id, wide) {
  const s = hash(id[0], id[1], 5); const [ring, wave] = [look.ring ?? 9, look.wave ?? 1]; const at = a + 5000 * s;
  const slope = (hash(id[0], id[1], 6) - 0.5) * 0.03; const y = b - wide / 2;
  const bend = wave * (9 * (noise(at / 900 / 97, b / 400 / 89, 97, 89, s) - 0.5) + 2.2 * (noise(at / 200 / 97, b / 70 / 89, 97, 89, s + 1) - 0.5));
  // Boards sawn through the heart show long arches in the middle, the others run straight.
  const heart = s > 0.45 ? Math.hypot(y + bend * 2, 26 + 40 * (0.5 + 0.5 * Math.sin(at / (380 + 300 * s)))) * 1.25 : y + bend * 2 + 400;
  const f = mod((heart + slope * at) / ring + 0.6 * noise(at / 60 / 97, b / 8 / 211, 97, 211, s + 4), 1);
  const late = step(0.25, 0.85, f) * (1 - step(0.9, 1, f)) * (0.6 + 0.4 * noise(at / 300 / 97, b / 30 / 89, 97, 89, s + 5));
  const fibre = 0.5 * noise(at / 120 / 211, b / 2.2 / 499, 211, 499, s + 2) + 0.5 * noise(at / 260 / 97, b / 6 / 211, 97, 211, s + 6); const pore = step(0.66, 0.9, noise(at / 26 / 499, b / 1.1 / 997, 499, 997, s + 3));
  return { late, fibre, pore };
}
const wooden = (look, e, base) => {
  const g = grain(look, e.a, e.b, e.id, e.wide); const dark = look.dark ?? tint(base, 0.62); const tone = 1 + (look.variation ?? 0.16) * (hash(e.id[0], e.id[1], 8) - 0.5) * 2;
  const c = blend(base, dark, clamp(0.62 * g.late * (look.contrast ?? 1) + 0.6 * (look.pores ?? 0.3) * g.pore));
  return { colour: tint(c, tone * (0.84 + 0.32 * g.fibre)), high: -0.12 * g.pore * (look.pores ?? 0.3) - 0.05 * g.late, rough: 0.06 * (g.fibre - 0.5) + 0.08 * g.late };
};

/**
 * Each texture gives for a look its size in millimetres and what lies at a place: the colour, the height in
 * millimetres and how much rougher it is there. x and y are millimetres, u and v the same from 0 to 1.
 */
const free = (look, usual) => look.size ?? [usual, usual];
const cells = (size, mm) => Math.max(2, Math.round(size / mm));
export const TEXTURES = {
  plain: (look) => ({ size: free(look, 200), at: (x, y, u, v) => { const n = cloud(u, v, 40, 40, 1, 3) - 0.5; return { colour: tint(look.colour, 1 + 0.03 * n), high: 0.02 * n * (look.relief ?? 1), rough: 0.05 * n }; } }),
  // Rolled or sprayed paint, plaster and render: `grain` is the size of the grains and `relief` their height.
  plaster: (look) => { const size = free(look, 400); const n = cells(size[0], look.grain ?? 6); return { size, at: (x, y, u, v) => {
    const fine = cloud(u, v, n, n, 2, 3); const wide = cloud(u, v, 5, 5, 3, 3); return { colour: tint(look.colour, 0.97 + 0.06 * fine + 0.05 * (wide - 0.5)), high: (look.relief ?? 0.4) * (fine - 0.5) * 2, rough: 0.1 * (fine - 0.5) }; } }; },
  // Trowelled plaster and microcement: long clouds that cross each other.
  trowelled: (look) => { const size = free(look, 1200); return { size, at: (x, y, u, v) => {
    const one_ = cloud(u + 0.05 * noise(u, v, 4, 4, 9), v, 3, 9, 4, 5); const two = cloud(u, v + 0.05 * noise(u, v, 4, 4, 8), 8, 3, 5, 5); const t = one_ * 0.5 + two * 0.5 - 0.5;
    return { colour: tint(look.colour, 1 + (look.variation ?? 0.35) * t), high: 0.3 * t, rough: 0.35 * t }; } }; },
  concrete: (look) => { const size = free(look, 1200); const board = look.board; return { size, at: (x, y, u, v) => {
    const wide = cloud(u, v, 4, 4, 11, 5) - 0.5; const sand = noise(u, v, 400, 400, 12) - 0.5; const p = stones(u, v, 60, 60, 13, 1);
    const pore = p.who > 0.84 ? 1 - step(0.05, 0.1 + 0.16 * (p.who - 0.84) * 6, p.near) : 0; let [high, tone] = [-1.2 * pore + 0.05 * sand, 1 + 0.32 * wide + 0.08 * sand - 0.35 * pore];
    if (board) { const n = Math.round(size[1] / board); const row = Math.floor(v * n); const f = v * n - row; const g = noise(u, v, 6, 260, 14) - 0.5; high += 0.5 * g + 0.9 * (hash(row, 1, 15) - 0.5) + 1.2 * (1 - step(0, 0.03, Math.min(f, 1 - f))); tone += 0.1 * g + 0.12 * (hash(row, 2, 15) - 0.5); }
    return { colour: tint(look.colour, tone), high, rough: 0.12 * wide + 0.1 * pore }; } }; },
  // Loose boards or strips of wood, in any bond; without a joint it is one piece.
  wood: (look) => { const lay = layout({ joint: 0, l: 1800, w: 140, bond: 'wild', ...look }); const joint = look.joint ?? 0; return { size: lay.size, at: (x, y) => {
    const e = lay.at(x, y); const base = one(look, e.id, 20); const g = wooden(look, e, base); if (!look.joint && !look.bevel) return g;
    const face = inside(e, joint, look.bevel ?? 1.2); return { colour: blend(tint(base, 0.22), g.colour, face), high: g.high + (look.depth ?? 1.5) * (face - 1), rough: g.rough + 0.2 * (1 - face) }; } }; },
  // Veneer and beams: one face of wood that repeats.
  veneer: (look) => { const lay = layout({ l: 1500, w: 300, span: 1200, ...look, bond: 'stack', joint: 0 }); return { size: lay.size, at: (x, y) => wooden(look, lay.at(x, y), look.colour) }; },
  // End grain, strands and chips of board material.
  strands: (look) => { const size = free(look, 700); const n = look.chips ?? 26; return { size, at: (x, y, u, v) => {
    let best = null; for (let k = 0; k < 3; k += 1) { const turn = [0.3, 1.25, 2.4][k]; const s = stones(u + k * 0.31, v + k * 0.17, n, Math.round(n * 0.62), 30 + 3 * k, 1); const a = turn + 1.1 * (s.who - 0.5); const along = Math.abs(s.dx * Math.cos(a) + s.dy * Math.sin(a)); const across = Math.abs(-s.dx * Math.sin(a) + s.dy * Math.cos(a)); if (along < 0.62 && across < (look.wide ?? 0.24)) { const level = s.who + k * 0.4; if (!best || level > best.level) best = { level, tone: s.who, a, edge: step(0, 0.05, Math.min(0.62 - along, (look.wide ?? 0.24) - across)) }; } }
    if (!best) return { colour: tint(look.colour, 0.72 + 0.1 * noise(u, v, 90, 90, 40)), high: -0.4, rough: 0.05 };
    const line = noise(mod(u * Math.cos(best.a) * 0.2 + v * 0, 1), mod(u * -Math.sin(best.a) + v * Math.cos(best.a), 1), 40, 330, 41);
    return { colour: tint(look.colour, (0.8 + 0.34 * best.tone) * (0.88 + 0.2 * line) * (0.85 + 0.15 * best.edge)), high: 0.25 * best.tone + 0.1 * line, rough: 0 }; } }; },
  chips: (look) => { const size = free(look, 200); const n = cells(size[0], look.grain ?? 3); return { size, at: (x, y, u, v) => { const s = stones(u, v, n, Math.round(n * 1.6), 45, 1); const f = noise(u, v, 90, 90, 46); return { colour: tint(look.colour, 0.8 + 0.34 * s.who + 0.08 * (f - 0.5)), high: 0.06 * s.who, rough: 0 }; } }; },
  // Brickwork, tiles, slabs and paving: elements w high and l long with a joint.
  masonry: (look) => { const lay = layout(look); const { joint = 0 } = look; const mortar = look.mortar ?? [0.7, 0.68, 0.64]; const rough = look.face ?? 0.5; const [sx, sy] = lay.size; const veined = look.veins ? TEXTURES.marble({ ...look, texture: 'marble', size: lay.size }) : null;
    return { size: lay.size, at: (x, y, u, v) => {
      const wobble = (look.wobble ?? 0) * (noise(u, v, cells(sx, 25), cells(sy, 25), 50) - 0.5); const e = lay.at(x, y); const f = { ...e, b: e.b + wobble, a: e.a + wobble };
      const face = joint ? inside(f, joint, look.round ?? 1.5) : 1; const base = one(look, e.id, 51); const tone = 1 + 2 * (look.variation ?? 0.12) * (hash(e.id[0], e.id[1], 52) - 0.5);
      const fine = noise(u, v, cells(sx, 1.6), cells(sy, 1.6), 53) - 0.5; const mid = cloud(u, v, cells(sx, 22), cells(sy, 22), 54, 3) - 0.5; const sand = noise(u, v, cells(sx, 1.2), cells(sy, 1.2), 55);
      const stone = veined ? veined.at(mod(x + 311 * hash(e.id[0], e.id[1], 56), sx), y, mod(u + hash(e.id[0], e.id[1], 56), 1), mod(v + hash(e.id[0], e.id[1], 57), 1)).colour : tint(base, 1 + rough * (0.3 * mid + 0.22 * fine));
      return { colour: blend(tint(mortar, 0.86 + 0.24 * sand), tint(stone, tone), face), high: (look.depth ?? 3) * (face - 1) + rough * (0.8 * mid + 0.25 * fine) + (look.tilt ?? 0) * (hash(e.id[0], e.id[1], 58) - 0.5), rough: (1 - face) * ((look.jointRoughness ?? 0.95) - look.roughness) + 0.1 * rough * fine };
    } }; },
  marble: (look) => { const size = free(look, 1500); const vein = look.vein ?? tint(look.colour, 0.55); return { size, at: (x, y, u, v) => {
    const wu = u + 0.12 * (cloud(u, v, 4, 4, 60, 4) - 0.5); const wv = v + 0.12 * (cloud(u, v, 4, 4, 61, 4) - 0.5);
    // Veins run slantwise and grow thin and thick.
    const line = (nx, ny, s, thin) => { const c = cloud(mod(wu + wv, 1), mod(wv, 1), nx, ny, s, 4) - 0.5; const wide = thin * (0.3 + 1.4 * noise(u, v, 9, 9, s + 9)); return (1 - step(wide * 0.2, wide, Math.abs(c))) * noise(u, v, 7, 7, s + 8); };
    const t = clamp(1.1 * line(2, 4, 62, 0.03) + 0.7 * line(4, 9, 67, 0.022) + 0.45 * (cloud(mod(wu + wv, 1), mod(wv, 1), 2, 6, 64, 4) - 0.42)); return { colour: blend(look.colour, vein, t * (look.contrast ?? 0.8)), high: 0, rough: 0.03 * t }; } }; },
  // Layers in stone: travertine, sandstone and slate. Holes with `holes`.
  layered: (look) => { const size = free(look, 900); return { size, at: (x, y, u, v) => {
    const bend = 0.05 * (cloud(u, v, 3, 3, 70, 3) - 0.5); const band = cloud(u, mod(v + bend, 1), 2, look.bands ?? 14, 71, 4); const s = stones(u, mod(v + bend, 1), 26, 80, 72, 1); const hole = look.holes && s.who > 0.7 ? (1 - step(0.12, 0.3, s.near)) * look.holes : 0; const split = look.split ? Math.floor(band * 9) / 9 : 0;
    return { colour: blend(tint(look.colour, 0.84 + 0.32 * band), tint(look.colour, 0.55), hole), high: -1.6 * hole + (look.split ?? 0) * split, rough: 0.2 * (band - 0.5) }; } }; },
  // Chips of stone in a binder: terrazzo, granite and exposed aggregate. Several sizes over each other.
  terrazzo: (look) => { const size = free(look, 600); const chips = look.colours ?? [tint(look.colour, 0.6), [0.95, 0.94, 0.92]]; const sizes = look.chips ?? [22, 11, 6]; return { size, at: (x, y, u, v) => {
    for (const [k, mm] of sizes.entries()) { const n = cells(size[0], mm); const s = stones(u, v, n, n, 80 + 4 * k, 1); const r = 0.2 + 0.2 * hash(Math.floor(s.who * 1e6), k, 81); const ragged = 0.1 * (noise(u, v, n * 3, n * 3, 82 + k) - 0.5); if (s.who < (look.dense ?? 0.75) && s.near + ragged < r) return { colour: tint(chips[Math.floor(hash(Math.floor(s.who * 1e6), k, 83) * chips.length)], 0.9 + 0.2 * noise(u, v, n * 4, n * 4, 84)), high: (look.relief ?? 0) * (1 - (s.near / r) ** 2), rough: (look.relief ?? 0) ? 0 : -0.03 }; }
    return { colour: tint(look.colour, 0.93 + 0.14 * noise(u, v, 200, 200, 85)), high: 0, rough: 0 }; } }; },
  // Gravel, chippings and roof granules.
  gravel: (look) => { const size = free(look, 500); const n = cells(size[0], look.grain ?? 16); return { size, at: (x, y, u, v) => {
    const s = stones(u, v, n, n, 90, 0.9); const r = clamp((s.next - s.near) / 0.5); const base = one(look, [Math.floor(s.who * 1e6), 7], 91); return { colour: tint(base, (0.3 + 0.7 * step(0, 0.45, r)) * (0.8 + 0.4 * s.who) * (0.92 + 0.16 * noise(u, v, n * 6, n * 6, 92))), high: (look.relief ?? (look.grain ?? 16) * 0.3) * Math.sqrt(r) + 1.5 * s.who, rough: 0 }; } }; },
  // Earth and sand.
  soil: (look) => { const size = free(look, 600); const n = cells(size[0], look.grain ?? 4); return { size, at: (x, y, u, v) => { const fine = noise(u, v, n, n, 95); const c = cloud(u, v, 6, 6, 96, 5); const s = stones(u, v, cells(size[0], 20), cells(size[0], 20), 97, 1); const clod = look.clods ? look.clods * (1 - step(0.1, 0.5, s.near)) : 0; return { colour: tint(look.colour, 0.72 + 0.3 * fine + 0.5 * (c - 0.4) + 0.12 * clod), high: 0.6 * fine + 6 * (c - 0.5) + 5 * clod, rough: 0 }; } }; },
  grass: (look) => { const size = free(look, 500); return { size, at: (x, y, u, v) => {
    let [best, tone] = [0, 0]; for (let k = 0; k < 5; k += 1) { const lean = [0, 1, -1, 2, -2][k]; const s = stones(mod(u + lean * v, 1), v, 130, 22, 100 + 3 * k, 1); const blade = (1 - step(0.18, 0.42, Math.abs(s.dx))) * (0.5 + 0.5 * s.who) * (1 - 0.5 * Math.abs(s.dy)); if (blade > best) { best = blade; tone = s.who; } }
    const patch = cloud(u, v, 5, 5, 118, 3); return { colour: blend(tint(look.colour, 0.28), blend(tint(look.colour, 1.15), look.dark ?? [0.55, 0.57, 0.25], 0.5 * tone * patch), clamp(best * 1.1)), high: 14 * best, rough: 0 }; } }; },
  // Fibres in all directions: mineral wool, felt, hemp and straw.
  fibres: (look) => { const size = free(look, 200); const n = look.fibre ?? 60; return { size, at: (x, y, u, v) => {
    const f = Math.max(...[[1, 0], [0, 1], [1, 1], [1, -1], [2, 1], [-1, 2]].map(([a, b], k) => { const w = 0.03 * (cloud(u, v, 6, 6, 120 + k, 2) - 0.5); const d = Math.abs(mod((a * v - b * u + w) * n * 0.5 + 0.3 * k, 1) - 0.5); return (1 - step(0.05, 0.4, d)) * (0.35 + 0.65 * noise(u, v, n >> 1, n >> 1, 126 + k)); }));
    const c = cloud(u, v, 5, 5, 133, 4); return { colour: tint(look.colour, 0.62 + 0.42 * f + 0.25 * (c - 0.5)), high: 1.6 * f + 2 * c, rough: 0 }; } }; },
  foam: (look) => { const size = free(look, 120); const n = cells(size[0], look.grain ?? 4); return { size, at: (x, y, u, v) => { const s = stones(u, v, n, n, 140, 0.7); const e = clamp((s.next - s.near) / 0.25); return { colour: tint(look.colour, (0.88 + 0.12 * e) * (0.96 + 0.08 * s.who)), high: 0.3 * e * (look.relief ?? 1), rough: 0 }; } }; },
  // Metal that is brushed, cast, hammered, spangled by zinc or rusted.
  brushed: (look) => ({ size: free(look, 150), at: (x, y, u, v) => { const n = 0.6 * noise(u, v, 4, 420, 150) + 0.4 * noise(u, v, 9, 700, 151) - 0.5; return { colour: tint(look.colour, 1 + 0.1 * n), high: 0.012 * n, rough: 0.25 * n }; } }),
  cast: (look) => ({ size: free(look, 150), at: (x, y, u, v) => { const n = cloud(u, v, 70, 70, 155, 3) - 0.5; return { colour: tint(look.colour, 1 + 0.15 * n), high: 0.25 * n, rough: 0.2 * n }; } }),
  spangle: (look) => { const size = free(look, 200); return { size, at: (x, y, u, v) => { const s = stones(u, v, 16, 16, 160, 1); const f = noise(u, v, 90, 90, 161) - 0.5; return { colour: tint(look.colour, 0.88 + 0.22 * s.who + 0.04 * f), high: 0, rough: 0.2 * (s.who - 0.5) }; } }; },
  weathered: (look) => { const size = free(look, 800); const other = look.colours ?? [tint(look.colour, 0.6)]; return { size, at: (x, y, u, v) => { const c = cloud(u, v, 5, 5, 165, 6); const d = cloud(u, v, 14, 14, 172, 5); const run = noise(u, v, 60, 3, 178); return { colour: tint(blend(look.colour, other[0], step(0.4, 0.62, c + 0.12 * (run - 0.5))), 0.82 + 0.36 * d), high: 0.35 * d, rough: 0.3 * (d - 0.5) }; } }; },
  // A pattern pressed into plate: bars that lie crosswise in turn.
  tread: (look) => { const p = look.pitch ?? 30; return { size: [8 * p, 8 * p], at: (x, y) => { const [i, j] = [Math.floor(x / p), Math.floor(y / p)]; const [a, b] = [x - (i + 0.5) * p, y - (j + 0.5) * p]; const s = (i + j) % 2 ? 1 : -1; const [m, q] = [(a + s * b) * Math.SQRT1_2, (a - s * b) * Math.SQRT1_2]; const h = clamp(1 - Math.hypot(m / (p * 0.55), q / (p * 0.13))); return { colour: tint(look.colour, 0.96 + 0.08 * h), high: 1.6 * Math.sqrt(h), rough: -0.08 * step(0, 0.4, h) }; } }; },
  // Slanting stripes that warn: two colours, each `pitch` wide.
  stripes: (look) => { const p = look.pitch ?? 70; const other = look.colours?.[0] ?? [0.03, 0.03, 0.03]; const n = 4 * p; return { size: [n, n], at: (x, y, u, v) => { const d = mod(x + y, 2 * p); const t = step(p - 0.6, p + 0.6, d) - step(2 * p - 0.6, 2 * p + 0.6, d) - step(0.6, -0.6, d); return { colour: tint(blend(look.colour, other, clamp(t)), 0.98 + 0.04 * noise(u, v, 40, 40, 191)), high: 0, rough: 0 }; } }; },
  // Wire rope, its length along x: strands that lie slanting next to each other, each of thin wires.
  rope: (look) => { const p = look.pitch ?? 6; const n = 12; const s = look.strand ?? 3; return { size: [n * p, n * p], at: (x, y, u, v) => { const a = mod((x + 2 * y) / p, 1) - 0.5; const w = 0.5 + 0.5 * Math.cos(2 * Math.PI * mod((x * 2 - y) * s / p, 1)); const h = Math.sqrt(Math.max(0, 1 - 4 * a * a)); return { colour: tint(look.colour, 0.5 + 0.5 * h + 0.12 * (w - 0.5) + 0.08 * (noise(u, v, 90, 90, 193) - 0.5)), high: 0.25 * p * h + 0.04 * p * w, rough: 0.1 * (1 - h) }; } }; },
  // Ribs of sheeting or a carpet: a wave across y.
  ribbed: (look) => { const p = look.pitch ?? 6; const n = 24; return { size: [n * p, n * p], at: (x, y, u, v) => { const w = 0.5 - 0.5 * Math.cos((2 * Math.PI * y) / p); const f = noise(u, v, 160, 160, 185) - 0.5; return { colour: tint(look.colour, 0.72 + 0.32 * w + 0.12 * f), high: (look.relief ?? p * 0.4) * w + 0.1 * f, rough: 0 }; } }; },
  // Threads over and under each other; loops of a carpet with a high `relief`.
  woven: (look) => { const p = look.pitch ?? 3; const n = 2 * Math.round((look.span ?? 90) / p / 2); return { size: [n * p, n * p], at: (x, y, u, v) => {
    const [i, j] = [Math.floor(x / p), Math.floor(y / p)]; const [a, b] = [x / p - i - 0.5, y / p - j - 0.5]; const over = (i + j) % 2 === 0; const [along, across] = over ? [a, b] : [b, a]; const h = Math.sqrt(Math.max(0, 1 - (2 * across) ** 2)) * (0.55 + 0.45 * Math.cos(Math.PI * along)); const c = one(look, over ? [j, 1] : [i, 2], 190); const f = noise(u, v, n * 5, n * 5, 191) - 0.5;
    return { colour: tint(c, (0.45 + 0.6 * h) * (1 + 0.25 * f) * (0.92 + 0.16 * hash(i, j, 192))), high: (look.relief ?? p * 0.3) * h, rough: 0 }; } }; },
  pile: (look) => { const size = free(look, 200); const n = cells(size[0], look.grain ?? 2.5); return { size, at: (x, y, u, v) => { const s = stones(u, v, n, n, 195, 1); const c = one(look, [Math.floor(s.who * 1e6), 3], 196); return { colour: tint(c, (1.1 - 0.75 * s.near) * (0.85 + 0.3 * s.who)), high: 3 * (1 - s.near), rough: 0 }; } }; },
  leather: (look) => { const size = free(look, 150); return { size, at: (x, y, u, v) => { const s = stones(mod(u + 0.02 * noise(u, v, 9, 9, 200), 1), v, 60, 60, 201, 1); const e = clamp((s.next - s.near) / 0.28); return { colour: tint(look.colour, 0.72 + 0.3 * e + 0.1 * (cloud(u, v, 4, 4, 204, 3) - 0.5)), high: 0.35 * Math.sqrt(e), rough: 0.12 * (1 - e) }; } }; },
  // Marbled sheet: linoleum and rubber.
  marbled: (look) => { const size = free(look, 900); const other = look.colours ?? [tint(look.colour, 0.8)]; return { size, at: (x, y, u, v) => { const w = 0.18 * (cloud(u, v, 5, 5, 210, 4) - 0.5); const c = cloud(mod(u + w, 1), mod(v - w, 1), 5, 30, 214, 5); const f = noise(u, v, 300, 300, 219) - 0.5; return { colour: tint(blend(look.colour, other[Math.floor(c * 1.99 * other.length) % other.length], step(0.45, 0.62, c)), 1 + 0.08 * f), high: 0.02 * f, rough: 0.05 * f }; } }; },
  water: (look) => { const size = free(look, 2400); return { size, at: (x, y, u, v) => { const c = cloud(mod(u + 0.05 * noise(u, v, 6, 6, 220), 1), v, 9, 14, 221, 5); const sharp = 1 - Math.abs(2 * c - 1); return { colour: tint(look.colour, 0.85 + 0.3 * c), high: 34 * sharp, rough: 0 }; } }; },
};

const byte = (v) => Math.round(clamp(v) * 255);
/** What lies at a place, as the middle of n by n samples over a pixel, with the slope of the surface there. */
function sample(at, size, u, v, du, dv, n) {
  const sum = { colour: [0, 0, 0], high: 0, rough: 0, dx: 0, dy: 0 };
  for (let j = 0; j < n; j += 1) for (let i = 0; i < n; i += 1) {
    const [a, b] = [(i + 0.5) / n - 0.5, (j + 0.5) / n - 0.5]; const [p, q] = [mod(u + a * du, 1), mod(v + b * dv, 1)]; const s = at(p * size[0], q * size[1], p, q);
    for (let c = 0; c < 3; c += 1) sum.colour[c] += s.colour[c] / (n * n); sum.high += s.high / (n * n); sum.rough += s.rough / (n * n);
    if (n > 1) { sum.dx += (Math.sign(a) * s.high * 4) / (n * n); sum.dy += (Math.sign(b) * s.high * 4) / (n * n); }
  }
  sum.dx /= du * size[0]; sum.dy /= dv * size[1]; return sum;
}

/** The maps of a look, `pixels` wide; the height keeps the proportion of the texture. `fine` takes 2 by 2 samples for each pixel. */
export function bake(look, pixels = 512, fine = false) {
  const make = TEXTURES[look.texture ?? 'plain'];
  if (!make) throw new Error(`Unknown texture ${look.texture}`);
  const { size, at } = make(look); const width = pixels; const height = Math.max(8, Math.round((pixels * size[1]) / size[0]));
  const count = width * height; const high = new Float32Array(count); const [colour, normal, roughness, relief] = range4(count);
  let [low, top] = [Infinity, -Infinity];
  for (let j = 0, k = 0; j < height; j += 1) for (let i = 0; i < width; i += 1, k += 1) {
    const [u, v] = [(i + 0.5) / width, (j + 0.5) / height]; const p = fine ? sample(at, size, u, v, 1 / width, 1 / height, 2) : at(u * size[0], v * size[1], u, v);
    colour.set([byte(p.colour[0]), byte(p.colour[1]), byte(p.colour[2]), 255], 4 * k);
    const r = byte(clamp((look.roughness ?? 0.5) + p.rough, 0.03, 1)); roughness.set([r, r, r, 255], 4 * k);
    high[k] = p.high; low = Math.min(low, p.high); top = Math.max(top, p.high);
  }
  const mm = size[0] / width; const span = top - low || 1;
  for (let j = 0, k = 0; j < height; j += 1) for (let i = 0; i < width; i += 1, k += 1) {
    const dx = (high[j * width + mod(i + 1, width)] - high[j * width + mod(i - 1, width)]) / (2 * mm); const dy = (high[mod(j + 1, height) * width + i] - high[mod(j - 1, height) * width + i]) / (2 * mm);
    // Green points up, as in glTF; the rows of a picture run down.
    const n = 1 / Math.hypot(dx, dy, 1); normal.set([byte(0.5 - 0.5 * dx * n), byte(0.5 + 0.5 * dy * n), byte(0.5 + 0.5 * n), 255], 4 * k);
    const h = byte((high[k] - low) / span); relief.set([h, h, h, 255], 4 * k);
  }
  return { width, height, size, depth: span, colour, normal, roughness, relief };
}
const range4 = (count) => [0, 1, 2, 3].map(() => new Uint8ClampedArray(4 * count));

// --- A picture of a ball --------------------------------------------------------------------------
const linear = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
const screen = (c) => (c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055);
const unit = (v) => { const l = Math.hypot(...v); return v.map((x) => x / l); };
const LAMPS = [[unit([-0.55, 0.6, 0.58]), 2.6], [unit([0.75, 0.25, 0.5]), 0.7]];
/** The room round the ball: a bright ceiling, a window to the left and a dim floor. Roughness blurs it. */
function room([x, y, z], rough) {
  const soft = 0.06 + 0.9 * rough; const up = 0.5 + 0.5 * y; const edge = (d, a) => step(a - soft, a + soft, d);
  return mix(0.28, 0.8, step(0.35 - soft / 2, 0.65 + soft / 2, up)) + (1.6 - 1.2 * rough) * edge(x * -0.72 + y * 0.42 + z * 0.55, 0.9) + 0.35 * (1 - rough) * edge(x * 0.9 + y * 0.1 + z * 0.4, 0.93);
}
/** A picture of a ball in this look, as bytes of RGBA with a clear background. `wide` is how many millimetres its diameter shows. */
export function ball(look, pixels = 160) {
  const { size, at } = TEXTURES[look.texture ?? 'plain'](look); const out = new Uint8ClampedArray(4 * pixels * pixels);
  const wood = look.texture === 'wood' || look.texture === 'veneer'; const wide = look.wide && look.texture !== 'strands' ? look.wide : wood ? (look.texture === 'veneer' ? 330 : clamp(5 * (look.w ?? 140), 200, 700)) : clamp(size[0] * 0.7, 60, 1400); const R = wide / 2; const metal = look.metallic ?? 0; const clear = 1 - (look.opacity ?? 1); const centre = (pixels - 1) / 2; const radius = pixels * 0.47;
  // One element of wood in the middle, not the seam between two.
  const [mu, mv] = look.texture === 'veneer' ? [0.25, 0.5 / Math.max(1, Math.round(size[1] / (look.w ?? 300)))] : [0.5, 0.5];
  for (let j = 0; j < pixels; j += 1) for (let i = 0; i < pixels; i += 1) {
    const [x, y] = [(i - centre) / radius, (centre - j) / radius]; const d2 = x * x + y * y; if (d2 > 1.03) continue;
    const z = Math.sqrt(Math.max(0, 1 - d2)); const N = [x, y, z]; const lon = Math.atan2(x, z); const lat = Math.asin(clamp(y, -1, 1));
    const [u, v] = [mod((lon * R) / size[0] + mu, 1), mod((-lat * R) / size[1] + mv, 1)]; const mm = wide / (2 * radius); const p = sample(at, size, u, v, mm / size[0], mm / size[1], 2);
    // Relief as steep as it is, but calmer towards the edge of the ball, where a pixel spans much of it.
    const calm = Math.min(1, z * 1.6) / Math.hypot(1, p.dx, p.dy); const [tx, ty] = [-p.dx * calm, p.dy * calm]; const east = [Math.cos(lon), 0, -Math.sin(lon)]; const north = [-Math.sin(lat) * Math.sin(lon), Math.cos(lat), -Math.sin(lat) * Math.cos(lon)];
    const n = unit(N.map((q, k) => q + 0.9 * (tx * east[k] + ty * north[k]))); const rough = clamp((look.roughness ?? 0.5) + p.rough, 0.05, 1); const a2 = Math.max(0.0006, rough ** 4);
    const base = p.colour.map((c) => linear(clamp(c))); const nv = Math.max(0.05, n[2]); const fresnel = (1 - Math.max(nv, 0.6 * z)) ** 5 * (1 - 0.75 * rough);
    let [diffuse, shine] = [0.42 * (0.55 + 0.45 * n[1]) + 0.12, 0]; const mirror = room([2 * n[2] * n[0], 2 * n[2] * n[1], 2 * n[2] * n[2] - 1], rough);
    for (const [L, power] of LAMPS) { const nl = Math.max(0, n[0] * L[0] + n[1] * L[1] + n[2] * L[2]); const H = unit([L[0], L[1], L[2] + 1]); const nh = Math.max(0, n[0] * H[0] + n[1] * H[1] + n[2] * H[2]); diffuse += 0.27 * power * nl; shine += (power * nl * a2) / (4 * ((nh * nh * (a2 - 1) + 1) ** 2) * (nv + 0.1)); }
    const cover = clamp((1 - Math.sqrt(d2)) * radius + 0.5); const f0 = metal ? base : [0.04, 0.04, 0.04];
    // Through clear material the light comes from behind, brighter towards the lower edge.
    const through = 0.75 + 0.5 * step(-0.2, 1, -y + 0.4 * x); const alpha = clear ? clamp(1 - clear * (1 - 0.85 * (1 - z) ** 1.6) + 0.35 * Math.min(1, shine)) : 1;
    for (let c = 0; c < 3; c += 1) { const F = f0[c] + (1 - f0[c]) * fresnel; const body = (1 - metal) * base[c] * mix(diffuse, through, clear); const light = body + F * (mirror * (metal ? 1 : 0.45) + Math.min(6, shine) * (metal ? 1 : 1.4)); out[4 * (j * pixels + i) + c] = byte(screen(light / (1 + 0.18 * light))); }
    out[4 * (j * pixels + i) + 3] = byte(cover * alpha);
  }
  return out;
}
