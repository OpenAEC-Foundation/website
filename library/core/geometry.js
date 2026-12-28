import { boulderMesh, leafMesh, limbMesh } from './plants.js';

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
    // To look at, a wide arc gets as many pieces per degree as a rounded corner.
    const count = steps > ARC_STEPS ? Math.ceil(steps * Math.max(1, Math.abs(sweep) / (Math.PI / 2))) : steps;
    return Array.from({ length: count }, (_, i) => {
      const angle = start + (sweep * i) / count;
      return i === 0 ? [x1, y1] : [cx + radius * Math.cos(angle), cy + radius * Math.sin(angle)];
    });
  });
}

const cross = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);

/**
 * A profile of a frame that runs along x or up along z. Its outline has the
 * distance from the grid line and the depth; `side` says to which side it lies.
 * Each corner ends at a place of its own, so a mitre fits the profile it meets.
 */
function strut({ outline, axis, side, at, ends }) {
  const loop = outline.map(([u, v]) => [u, v]);
  const { points, faces } = prism(loop, 1);
  const n = loop.length;
  const placed = points.map((_, i) => {
    const [u, v] = loop[i % n];
    const along = ends[i < n ? 0 : 1][i % n];
    return axis === 'z' ? [at + side * u, v, along] : [along, v, at + side * u];
  });
  // Seen from the other side the faces turn round.
  return { points: placed, faces: (axis === 'z') === (side > 0) ? faces : faces.map(([a, b, c]) => [a, c, b]) };
}

/** A section round a corner: from the end of the leg along x, by the mitre, to the end of the leg along y. */
function cornered({ outline, length }) {
  const loop = outline.map(([u, v]) => [u, v]);
  const n = loop.length;
  const points = [...loop.map(([u, v]) => [length, u, v]), ...loop.map(([u, v]) => [u, u, v]), ...loop.map(([u, v]) => [u, length, v])];
  const caps = triangulate(loop);
  const faces = [...caps, ...caps.map(([a, b, c]) => [2 * n + a, 2 * n + c, 2 * n + b])];
  for (const start of [0, n]) for (let i = 0; i < n; i += 1) { const j = (i + 1) % n; faces.push([start + i, start + n + j, start + j], [start + i, start + n + i, start + n + j]); }
  return { points, faces };
}

/** A section of distances from the z-axis and heights, swept round that axis from the x-axis over an angle in degrees. */
function sweptRound({ section, angle }, fine) {
  const loop = signedArea(section) > 0 ? section : [...section].reverse();
  const [n, steps] = [loop.length, Math.max(2, Math.ceil((angle / 6) * fine))];
  const points = Array.from({ length: steps + 1 }, (_, k) => (k * angle * Math.PI) / (180 * steps)).flatMap((a) => loop.map(([r, z]) => [r * Math.cos(a), r * Math.sin(a), z]));
  const faces = [];
  for (let k = 0; k < steps; k += 1) for (let i = 0; i < n; i += 1) { const [a, b] = [k * n + i, k * n + ((i + 1) % n)]; faces.push([a, b + n, b], [a, a + n, b + n]); }
  for (const [a, b, c] of triangulate(loop)) faces.push([a, b, c], [steps * n + a, steps * n + c, steps * n + b]);
  return { points, faces };
}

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
        if (cross(a, b, p) < -1e-9 || cross(b, c, p) < -1e-9 || cross(c, a, p) < -1e-9) return false;
        // A point at a corner of the ear, as the two sides of a cut have, is not inside it.
        return ![a, b, c].some((q) => Math.abs(q[0] - p[0]) < 1e-9 && Math.abs(q[1] - p[1]) < 1e-9);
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
 * is walked twice, so an index can occur twice. A hole that only sees other
 * holes waits until one of those is part of the outline.
 */
export function joined(loops, points) {
  let ring = loops[0];
  const waiting = loops.slice(1);
  for (let skipped = 0; waiting.length;) {
    const hole = waiting.shift();
    const edges = [ring, ...loops.slice(1)].flatMap((loop) => loop.map((p, i) => {
      const [c, d] = [points[p], points[loop[(i + 1) % loop.length]]];
      return { p, q: loop[(i + 1) % loop.length], c, d, left: Math.min(c[0], d[0]) - 1e-6, right: Math.max(c[0], d[0]) + 1e-6, low: Math.min(c[1], d[1]) - 1e-6, high: Math.max(c[1], d[1]) + 1e-6 };
    }));
    // Whether an edge stands in the way of the cut a-b; most edges are nowhere near it.
    const blocked = (from, to, a, b) => {
      const [left, right] = a[0] < b[0] ? [a[0], b[0]] : [b[0], a[0]];
      const [low, high] = a[1] < b[1] ? [a[1], b[1]] : [b[1], a[1]];
      for (const e of edges) {
        if (e.left > right || e.right < left || e.low > high || e.high < low) continue;
        if (e.p === from || e.q === from || e.p === to || e.q === to) continue;
        if (crosses(a, b, e.c, e.d) || touches(a, b, e.c)) return true;
      }
      return false;
    };
    // The shortest cut that is free: try them from short to long, and of equal ones the first.
    const [n, far] = [ring.length, new Float64Array(hole.length * ring.length)];
    for (let h = 0; h < hole.length; h += 1) for (let r = 0; r < n; r += 1) far[h * n + r] = Math.hypot(points[hole[h]][0] - points[ring[r]][0], points[hole[h]][1] - points[ring[r]][1]);
    const free = (k) => {
      const [h, r] = [Math.floor(k / n), k % n];
      const [a, b] = [points[hole[h]], points[ring[r]]];
      return opensTo(points[ring[(r + n - 1) % n]], b, points[ring[(r + 1) % n]], a) && !blocked(hole[h], ring[r], a, b);
    };
    let found = -1;
    // Nearly always one of the first few is free; sorting them all is for the rest.
    for (let tries = 0; tries < 12 && found < 0; tries += 1) {
      let k = 0;
      for (let i = 1; i < far.length; i += 1) if (far[i] < far[k]) k = i;
      if (far[k] === Infinity) break;
      if (free(k)) found = k;
      far[k] = Infinity;
    }
    if (found < 0) found = Array.from(far.keys()).filter((k) => far[k] < Infinity).sort((a, b) => far[a] - far[b] || a - b).find(free) ?? -1;
    const best = found < 0 ? null : { h: Math.floor(found / n), r: found % n };
    if (!best) {
      skipped += 1;
      waiting.push(hole);
      if (skipped >= waiting.length) throw new Error('A hole cannot be joined to its outline');
      continue;
    }
    skipped = 0;
    ring = [...ring.slice(0, best.r + 1), ...hole.slice(best.h), ...hole.slice(0, best.h + 1), ...ring.slice(best.r)];
  }
  return ring;
}

/**
 * Closed mesh of an extrusion along +x; the outline lies in the y-z plane.
 * Holes run clockwise and go all the way through.
 */
function prism(outline, length, holes = [], steps = ARC_STEPS) {
  const loops = [outline, ...holes].map((loop) => flatten(loop, steps));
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
/** What a later phase takes away, such as a pile head above the cut-off level, has a colour of its own. */
export const DEMOLISHED = [0.93, 0.6, 0.12];
const ring = (turns) => Array.from({ length: turns }, (_, k) => [Math.cos((2 * Math.PI * k) / turns), Math.sin((2 * Math.PI * k) / turns)]);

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

// Pitch of the ISO metric coarse thread, per nominal diameter.
const PITCH = { 6: 1, 8: 1.25, 10: 1.5, 12: 1.75, 14: 2, 16: 2, 18: 2.5, 20: 2.5, 22: 2.5, 24: 3, 27: 3, 30: 3.5, 33: 3.5, 36: 4, 39: 4, 42: 4.5, 48: 5 };
/** Radius at the bottom of a thread, from its nominal diameter. */
const rootOf = (thread) => thread / 2 - 0.6134 * (PITCH[thread] ?? thread / 9);

/** A half section as it looks up close: sharp corners taken off, and the thread cut as rings. */
function detailed(loop, thread, bevel = true) {
  const small = Math.min(1.2, Math.max(...loop.map((p) => p[1])) * 0.08);
  const beveled = loop.flatMap((p, i) => {
    const [a, b] = [loop.at(i - 1), loop[(i + 1) % loop.length]];
    const [before, after] = [Math.hypot(p[0] - a[0], p[1] - a[1]), Math.hypot(b[0] - p[0], b[1] - p[1])];
    if (!bevel || p[1] < 1e-9 || cross(a, p, b) / (before * after) < 0.8 || Math.min(before, after) < 3 * small) return [p];
    const toward = (q, l) => [p[0] + ((q[0] - p[0]) * small) / l, p[1] + ((q[1] - p[1]) * small) / l];
    return [toward(a, before), toward(b, after)];
  });
  if (!thread) return beveled;
  const [top, root, pitch] = [thread / 2, rootOf(thread), PITCH[thread] ?? thread / 9];
  return beveled.flatMap((p, i) => {
    const b = beveled[(i + 1) % beveled.length];
    const way = b[0] - p[0];
    const count = Math.floor(Math.abs(way) / pitch);
    if (Math.abs(p[1] - top) > 1e-6 || Math.abs(b[1] - top) > 1e-6 || !count) return [p];
    return [p, ...Array.from({ length: count }, (_, k) => [[p[0] + (way * (k + 0.5)) / count, root], [p[0] + (way * (k + 1)) / count, top]]).flat().slice(0, -1)];
  });
}

/** The head of a hexagon bolt: a cone takes the corners off its outer face. */
function hexagonHead({ x0, length, hexagon: sw }, turns) {
  const { radius, drop, flat } = hexagonOf(sw);
  const angles = Array.from({ length: turns }, (_, k) => (2 * Math.PI * k) / turns);
  const at = (x, r, t) => [x, r * Math.cos(t), r * Math.sin(t)];
  const points = [
    ...angles.map((t) => at(x0, radius(t), t)), ...angles.map((t) => at(x0 + length - drop(t), radius(t), t)), ...angles.map((t) => at(x0 + length, flat, t)),
    [x0, 0, 0], [x0 + length, 0, 0],
  ];
  const faces = [];
  angles.forEach((_, i) => {
    const j = (i + 1) % turns;
    for (const from of [0, turns]) faces.push([from + i, from + j, from + turns + j], [from + i, from + turns + j, from + turns + i]);
    faces.push([3 * turns, j, i], [3 * turns + 1, 2 * turns + i, 2 * turns + j]);
  });
  return { points, faces };
}
/** Of a hexagon with width sw: its radius and how far its chamfer goes down at an angle, and the radius of its flat face. */
function hexagonOf(sw) {
  const flat = 0.475 * sw;
  const sixth = Math.PI / 3;
  const radius = (t) => sw / 2 / Math.cos(((((t + sixth / 2) % sixth) + sixth) % sixth) - sixth / 2);
  return { flat, radius, drop: (t) => (radius(t) - flat) * Math.tan(Math.PI / 6) };
}

function turned({ section, thread, across }, turns, close) {
  const around = ring(turns);
  // The six flats of a nut cut off what sticks out of them.
  const reach = around.map((_, k) => (across ? sixSided(across / 2)((2 * Math.PI * k) / turns) : Infinity));
  const whole = signedArea(section) > 0 ? section : [...section].reverse();
  const loop = close ? detailed(whole, thread, !across) : whole;
  const points = [];
  const rings = loop.map(([x, r], i) => {
    const first = points.length;
    if (r < 1e-9) { points.push([x, 0, 0]); return () => first; }
    // Where a flat cuts the chamfer, the corner comes at the place along the chamfer where they meet.
    const low = across ? [loop.at(i - 1), loop[(i + 1) % loop.length]].sort((a, b) => a[1] - b[1])[0] : null;
    points.push(...around.map(([c, s], k) => {
      if (r <= reach[k]) return [x, r * c, r * s];
      const at = low[1] < reach[k] ? low[0] + ((x - low[0]) * (reach[k] - low[1])) / (r - low[1]) : x;
      return [at, reach[k] * c, reach[k] * s];
    }));
    return (k) => first + (k % turns);
  });
  const faces = [];
  loop.forEach(([, r], i) => {
    const j = (i + 1) % loop.length;
    if (r < 1e-9 && loop[j][1] < 1e-9) return;
    for (let k = 0; k < turns; k += 1) {
      const [a, b, c, d] = [rings[i](k), rings[j](k), rings[j](k + 1), rings[i](k + 1)];
      if (a !== d) faces.push([a, c, d]);
      if (b !== c) faces.push([a, b, c]);
    }
  });
  return { points, faces };
}

/**
 * A tube along x with one or two tubes that leave it, open to each other. Where they
 * meet, both have the same corners, so that the surface is closed.
 */
function teed({ x0, x1, d, di, db, dbi, angle, length, both }, turns) {
  const n = 2 * Math.ceil(turns / 4);
  const [sin, cos] = [Math.sin((angle * Math.PI) / 180), Math.cos((angle * Math.PI) / 180)];
  const points = [];
  const faces = [];
  const known = new Map();
  const at = (p) => { const key = p.map((v) => Math.round(v * 1e6) + 0).join(); if (!known.has(key)) { known.set(key, points.length); points.push(p); } return known.get(key); };
  const face = (a, b, c, flip) => { if (a !== b && b !== c && a !== c) faces.push(flip ? [a, c, b] : [a, b, c]); };
  const quad = (a, b, c, e, flip) => { face(a, b, c, flip); face(a, c, e, flip); };
  const skins = [[d / 2, db / 2, false], [di / 2, dbi / 2, true]].map(([R, r, flip]) => {
    // Round the run, the opening takes the angles up to `most` on both sides of the top.
    const round = Array.from({ length: n + 1 }, (_, k) => -Math.PI / 2 + (Math.PI * k) / n);
    const opening = round.map((t) => {
      const y = r * Math.sin(t);
      const z = Math.sqrt(Math.max(0, R * R - y * y));
      const x = (side) => { const across = side * r * Math.cos(t); return across * sin + ((z + across * cos) / sin) * cos; };
      return { y, z, left: x(-1), right: x(1) };
    });
    const most = Math.asin(Math.min(1, r / R));
    const plain = (from, to) => { const steps = Math.max(1, Math.round(((to - from) / (2 * Math.PI)) * turns)); return to - from < 1e-9 ? [] : Array.from({ length: steps - 1 }, (_, i) => from + ((to - from) * (i + 1)) / steps).map((t) => ({ y: R * Math.sin(t), z: R * Math.cos(t) })); };
    const lower = both ? [...plain(most, Math.PI - most), ...[...opening].reverse().map((o) => ({ ...o, z: -o.z })), ...plain(Math.PI + most, 2 * Math.PI - most)] : plain(most, 2 * Math.PI - most);
    const lines = [...opening, ...lower].map(({ y, z, left, right }) => ({ start: at([x0, y, z]), end: at([x1, y, z]), ...(left === undefined ? {} : { left: at([left, y, z]), right: at([right, y, z]) }) }));
    lines.forEach((a, i) => {
      const b = lines[(i + 1) % lines.length];
      const open = (from) => i >= from && i < from + n;
      if (open(0) || (both && open(lines.length - plain(Math.PI + most, 2 * Math.PI - most).length - n - 1))) {
        quad(a.start, a.left, b.left, b.start, flip);
        quad(a.right, a.end, b.end, b.right, flip);
        return;
      }
      // The ends of an opening are corners of the whole strip beside it.
      const chain = (l) => [l.start, ...(l.left === undefined ? [] : [l.left]), l.end];
      const [p, q] = [chain(a), chain(b)];
      if (p.length === q.length) for (let k = 1; k < p.length; k += 1) quad(p[k - 1], p[k], q[k], q[k - 1], flip);
      else if (p.length > 2) { face(p[0], p[1], q[0], flip); face(p[1], q[1], q[0], flip); face(p[1], p[2], q[1], flip); }
      else { face(p[0], q[1], q[0], flip); face(p[0], p[1], q[1], flip); face(p[1], q[2], q[1], flip); }
    });
    const branch = (sign) => {
      const ends = [...opening.map((o, k) => [round[k], o.right, o]), ...opening.slice(1, -1).reverse().map((o, k) => [Math.PI - round[n - 1 - k], o.left, o])];
      const base = ends.map(([, x, { y, z }]) => at([x, y, sign * z]));
      const top = ends.map(([t]) => { const across = r * Math.cos(t); return at([length * cos + across * sin, r * Math.sin(t), sign * (length * sin - across * cos)]); });
      base.forEach((a, k) => { const j = (k + 1) % base.length; quad(a, base[j], top[j], top[k], flip !== (sign < 0)); });
      return top;
    };
    const turnsOf = lines.map(({ start }) => { const t = Math.atan2(points[start][1], points[start][2]); return t < -1e-9 ? t + 2 * Math.PI : Math.max(0, t); });
    return { start: lines.map((l) => l.start), end: lines.map((l) => l.end), turnsOf, tops: both ? [branch(1), branch(-1)] : [branch(1)] };
  });
  const [outer, inner] = skins;
  const cap = (a, b, flip) => a.forEach((_, k) => { const j = (k + 1) % a.length; quad(a[k], a[j], b[j], b[k], flip); });
  // The run may have other angles outside than inside: walk round both rings at once.
  const zip = (side, flip) => {
    const [a, b] = skins.map((skin) => skin[side].map((point, i) => [skin.turnsOf[i], point]).sort((p, q) => p[0] - q[0]));
    const next = (ring, i) => (i < ring.length ? ring[i][0] : ring[i - ring.length][0] + 2 * Math.PI);
    for (let i = 0, j = 0; i < a.length || j < b.length;) {
      const [p, q] = [a[i % a.length][1], b[j % b.length][1]];
      if (j >= b.length || (i < a.length && next(a, i + 1) <= next(b, j + 1))) { i += 1; face(p, a[i % a.length][1], q, flip); }
      else { j += 1; face(p, b[j % b.length][1], q, flip); }
    }
  };
  if (outer.start.length === inner.start.length) {
    cap(outer.start, inner.start, false);
    cap(outer.end, inner.end, true);
  } else {
    zip('start', false);
    zip('end', true);
  }
  outer.tops.forEach((top, i) => cap(top, inner.tops[i], i > 0));
  return { points, faces };
}

/** The outline of the recess in the head of a screw: a star with six points or a cross, as a radius per angle. */
function recessOf({ drive, size }) {
  // A hexagon head is turned from outside: only its middle is marked, without a recess.
  if (drive === 'hexagon') return () => 0.2 * size;
  if (drive === 'socket') return sixSided(size / 2);
  if (drive === 'torx') return (t) => size * (0.4325 + 0.0675 * Math.cos(6 * t));
  return (t) => {
    const off = Math.abs(((t + Math.PI / 4) % (Math.PI / 2)) - Math.PI / 4);
    return Math.min(size / 2, (0.13 * size) / Math.max(Math.sin(off), 1e-9));
  };
}
/**
 * The outside of the head and the shank, as places along the screw with a radius. Countersunk is
 * straight, bugle hollow, washer a wide disc on a cone, pan a dome, and hex six sides on a round
 * flange. The third value marks the rings with six sides; their radius is that of the flats.
 */
function headOf({ dk, k, shank, head, size }) {
  const [R, neck] = [dk / 2, shank / 2];
  if (head === 'cylinder') return [[0, R], [k, R], [k, neck]];
  if (head === 'washer') return [[0, R], [0.4 * k, R], [0.45 * k, neck + 0.4 * (R - neck)], [k, neck]];
  if (head === 'pan') return [...Array.from({ length: 6 }, (_, i) => { const a = (Math.PI / 2) * (0.38 + (0.62 * i) / 5); return [0.75 * k * (1 - (Math.sin(Math.PI / 2 - a) / Math.sin(Math.PI / 2 * 0.62))), R * Math.sin(a)]; }).map(([x, r]) => [Math.max(0, x), r]), [k, R], [k, neck]];
  if (head === 'hex') return [[0, size / 2, 6], [0.82 * k, size / 2, 6], [0.84 * k, R], [k, R], [k, neck]];
  const rim = Math.min(0.4, 0.15 * k);
  const steps = head === 'bugle' ? 8 : 1;
  return [[0, R], [rim, R], ...Array.from({ length: steps }, (_, i) => {
    const f = (i + 1) / steps;
    return [rim + f * (k - rim), neck + (R - neck) * (1 - f) ** (steps > 1 ? 2 : 1)];
  })];
}
/** The radius of a hexagon at an angle, from the radius to its flats. */
const sixSided = (flat) => (t) => { const a = ((t % (Math.PI / 3)) + Math.PI / 3) % (Math.PI / 3); return flat / Math.cos(a - Math.PI / 6); };
/** How far the point of a screw runs, and how full the screw still is at a place along it. */
const pointOf = ({ d, blunt }) => (blunt ? 0 : 1.4 * d);
const fullAt = (s, x) => (s.blunt ? 1 : Math.min(1, Math.max(0, (s.length - x) / pointOf(s))));

/**
 * A screw: rings from the bottom of its recess, over the head and the shank to
 * its point. Up close the thread winds round the core; from afar it is a plain
 * shaft as wide as the thread, so that the files stay small.
 */
function screwed(s, turns, close) {
  const recess = recessOf(s);
  const deep = s.drive === 'hexagon' ? 0 : 0.6 * s.k;
  const start = s.length - s.thread;
  const even = (x, r) => ({ x, r: () => r });
  const rings = [
    { x: deep, r: (t) => (s.drive === 'torx' ? 1 : 0.45) * recess(t) }, { x: 0, r: recess },
    ...headOf(s).map(([x, r, sides]) => (sides ? { x, r: sixSided(r) } : even(x, r))),
  ];
  if (start > s.k + 1e-6) rings.push(even(start, s.shank / 2));
  if (close) {
    const count = Math.ceil((s.thread / s.pitch) * 10);
    for (let i = 1; i < count; i += 1) {
      const x = start + (s.thread * i) / count;
      const grown = Math.min(1, (x - start) / s.pitch);
      rings.push({ x, r: (t) => {
        const phase = (((x - start) / s.pitch - t / (2 * Math.PI)) % 1 + 1) % 1;
        const ridge = Math.max(0, 1 - Math.abs(phase - 0.5) * 3.4) * grown;
        return fullAt(s, x) * (s.core / 2 + ((s.d - s.core) / 2) * ridge);
      } });
    }
    if (s.blunt) rings.push(even(s.length, s.core / 2));
  } else rings.push(even(start + 0.02 * s.d, s.d / 2), even(s.length - pointOf(s), s.d / 2));
  const angles = Array.from({ length: turns }, (_, k) => (2 * Math.PI * k) / turns);
  const points = [[1.25 * deep, 0, 0], ...rings.flatMap(({ x, r }) => angles.map((t) => [x, r(t) * Math.cos(t), r(t) * Math.sin(t)])), [s.length, 0, 0]];
  const [last, at] = [points.length - 1, (i, k) => 1 + i * turns + (k % turns)];
  const faces = [];
  for (let k = 0; k < turns; k += 1) {
    faces.push([0, at(0, k + 1), at(0, k)], [last, at(rings.length - 1, k), at(rings.length - 1, k + 1)]);
    for (let i = 0; i < rings.length - 1; i += 1) faces.push([at(i, k), at(i + 1, k + 1), at(i + 1, k)], [at(i, k), at(i, k + 1), at(i + 1, k + 1)]);
  }
  return { points, faces };
}

/** Both sides of a screw as it is drawn: teeth on either side, half a turn apart, with the lines between them. */
function screwSides(s) {
  const start = s.length - s.thread;
  const count = Math.floor((s.thread - 0.3 * s.pitch) / s.pitch);
  const tooth = (x, r) => [x, r * fullAt(s, x)];
  const side = (shift) => [
    ...headOf(s).map(([x, r, sides]) => [x, sides ? r / Math.cos(Math.PI / 6) : r]), ...(start > s.k + 1e-6 ? [[start, s.shank / 2]] : []),
    ...Array.from({ length: count }, (_, i) => start + (i + shift) * s.pitch).flatMap((x) => [tooth(x + 0.2 * s.pitch, s.core / 2), tooth(x + 0.5 * s.pitch, s.d / 2), tooth(x + 0.8 * s.pitch, s.core / 2)]).filter(([x]) => x < s.length - 0.05 * s.d),
  ];
  const [up, down] = [side(0), side(0.5)];
  const crests = (list) => list.filter(([x, r]) => x > start && Math.abs(r - (s.d / 2) * fullAt(s, x)) < 1e-9);
  const [over, under] = [crests(up), crests(down)];
  return { outline: [...up, ...(s.blunt ? [[s.length, s.core / 2], [s.length, -s.core / 2]] : [[s.length, 0]]), ...down.map(([x, r]) => [x, -r]).reverse()], threads: under.map(([x, r], i) => [over[i], [x, -r]]) };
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

function bent(bar, turns) {
  const around = ring(turns);
  const { points: line, di, y } = bar;
  const { outside, inside } = radiiOf(bar);
  const across = normals(line);
  const points = [];
  const tube = (radii) => line.map(([x, z], i) => {
    const r = radii[i];
    const first = points.length;
    points.push(...around.map(([c, s]) => [x + across[i][0] * r * c, y + r * s, z + across[i][1] * r * c]));
    return (k) => first + (k % turns);
  });
  const outer = tube(outside);
  const inner = di > 0 ? tube(inside) : null;
  const faces = [];
  const quad = (a, b, c, e) => faces.push([a, c, b], [a, e, c]);
  const ends = inner ?? [0, line.length - 1].map((i) => { points.push([line[i][0], y, line[i][1]]); const at = points.length - 1; return () => at; });
  const [head, tail] = [ends[0], ends.at(-1)];
  for (let k = 0; k < turns; k += 1) {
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

/**
 * A section swept round the z axis along a helix: the blade of a screw pile, or
 * with pitch 0 a closed hoop. The section is given as radius and height. A square
 * one goes round straight corners; its radius is then half its width.
 */
function swept({ section, pitch, turns, z0 = 0, start = 0, square }, steps) {
  const loop = signedArea(section) > 0 ? section : [...section].reverse();
  const count = Math.max(2, Math.ceil(turns * steps));
  const [points, faces, n] = [[], [], loop.length];
  for (let i = 0; i <= count; i += 1) {
    const [angle, rise] = [((start + (turns * i) / count) * 2 * Math.PI), (pitch * turns * i) / count];
    const wide = square ? 1 / Math.max(Math.abs(Math.cos(angle)), Math.abs(Math.sin(angle))) : 1;
    for (const [r, z] of loop) points.push([wide * r * Math.cos(angle), wide * r * Math.sin(angle), z0 + z + rise]);
  }
  for (let i = 0; i < count; i += 1) {
    for (let k = 0; k < n; k += 1) {
      const [a, b] = [i * n + k, i * n + ((k + 1) % n)];
      // The same diagonal above and below, so that the blade is equally thick everywhere.
      if (loop[k][0] <= loop[(k + 1) % n][0]) faces.push([a, b + n, b], [a, a + n, b + n]);
      else faces.push([a, a + n, b], [b, a + n, b + n]);
    }
  }
  for (const [a, b, c] of triangulate(loop)) faces.push([a, b, c], [count * n + a, count * n + c, count * n + b]);
  return { points, faces };
}

/** The exact volume of a solid in mm3; round parts are not counted as the polygons of their mesh. */
export function solidVolume(solid) {
  if (solid.pose) {
    const { pose, ...one } = solid;
    return pose.reduce((n, { copies }) => n * (copies?.length ?? 1), solidVolume(one));
  }
  if (solid.kind === 'bar') {
    const { d, di, dEnd = d, diEnd = di, length } = solid;
    const cone = (a, b) => (Math.PI * (a * a + a * b + b * b)) / 12;
    return (cone(d, dEnd) - cone(di, diEnd)) * length;
  }
  if (solid.screw) return volumeOf(screwed(solid.screw, 96, true));
  if (solid.across) return volumeOf(turned(solid, 96, false));
  if (solid.kind === 'turn' || solid.kind === 'sweep') {
    // Guldin: the area of the half section times the way of its centre of gravity.
    // A swept section names its radius first.
    const section = solid.kind === 'sweep' ? solid.section.map(([r, z]) => [z, r]) : solid.section;
    const moment = section.reduce((sum, [x1, r1], i) => { const [x2, r2] = section[(i + 1) % section.length]; return sum + ((r1 + r2) * (x1 * r2 - x2 * r1)) / 6; }, 0);
    return Math.abs((solid.square ? 8 : 2 * Math.PI) * moment) * (solid.turns ?? 1);
  }
  // A head counts as the whole hexagon: its chamfer is not a size of the source.
  return Math.abs(volumeOf(meshOf({ ...solid, hexagon: undefined })));
}

/**
 * Mesh of one solid, in millimetres; `fine` is how many times finer round parts are
 * divided. A finer mesh is for looking at: it also shows threads and broken edges,
 * which the sizes in the files leave out.
 */
/** Lifts a point from x towards z and then turns it round z, both in degrees. */
export function aimed([lean, swing]) {
  const [c, s, u, v] = [lean, swing].flatMap((a) => [Math.cos((a * Math.PI) / 180), Math.sin((a * Math.PI) / 180)]);
  return ([x, y, z]) => { const out = x * c - z * s; return [out * u - y * v, out * v + y * u, x * s + z * c]; };
}

export function meshOf(solid, fine = 1, close = fine > 1) {
  const mesh = placedOn(solid, shapeOf(solid, fine, close));
  return solid.pose ? { ...mesh, ...solid.pose.reduce(posed, mesh) } : mesh;
}

/** The place of a pose as nine numbers for the turning, by columns, and three for the way. */
export const STILL = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0];
const stepOf = ({ aim, move }) => { const turn = aim ? aimed(aim) : (p) => p; return [...turn([1, 0, 0]), ...turn([0, 1, 0]), ...turn([0, 0, 1]), ...move]; };
/** First the place `a`, then the place `b`. */
export function stacked(a, b) {
  const by = (x, y, z, t) => [0, 1, 2].map((i) => b[i] * x + b[3 + i] * y + b[6 + i] * z + t * b[9 + i]);
  return [...by(a[0], a[1], a[2], 0), ...by(a[3], a[4], a[5], 0), ...by(a[6], a[7], a[8], 0), ...by(a[9], a[10], a[11], 1)];
}
export const placed = (m, [x, y, z]) => [m[0] * x + m[3] * y + m[6] * z + m[9], m[1] * x + m[4] * y + m[7] * z + m[10], m[2] * x + m[5] * y + m[8] * z + m[11]];

/**
 * A solid as its shape and the places where that shape stands. Whoever moves a model then only has to
 * change places. More than `most` places stay in the shape, up to the last pose that repeats.
 */
export function standsOf(solid, most = 24) {
  const { pose = [], ...one } = solid;
  if (pose.reduce((n, { copies }) => n * (copies?.length ?? 1), 1) <= most) {
    const places = pose.reduce((all, step) => { const on = stepOf(step); return all.flatMap((m) => (step.copies ?? [[0, 0, 0]]).map((c) => stacked(stacked(m, [...STILL.slice(0, 9), ...c]), on))); }, [STILL]);
    return { shape: one, places };
  }
  const last = pose.findLastIndex((step) => step.copies) + 1;
  return { shape: { ...one, pose: pose.slice(0, last) }, places: [pose.slice(last).reduce((m, step) => stacked(m, stepOf(step)), STILL)] };
}

/** A mesh put in a pose: repeated, lifted and turned, and moved. */
function posed({ points, faces }, { aim, move: [dx, dy, dz], copies }) {
  let [all, sides] = [points, faces];
  if (copies) {
    all = copies.flatMap(([cx, cy, cz]) => points.map(([x, y, z]) => [x + cx, y + cy, z + cz]));
    sides = copies.flatMap((_, k) => faces.map((f) => f.map((i) => i + k * points.length)));
  }
  if (aim) all = all.map(aimed(aim));
  return { points: all.map(([x, y, z]) => [x + dx, y + dy, z + dz]), faces: sides };
}

function placedOn(solid, mesh) {
  if (solid.aim) mesh.points = mesh.points.map(aimed(solid.aim));
  if (!solid.quarter && !solid.move) return mesh;
  const [dx, dy, dz] = solid.move ?? [0, 0, 0];
  return { ...mesh, points: mesh.points.map(([x, y, z]) => (solid.quarter ? [dx - y, x + dy, z + dz] : [x + dx, y + dy, z + dz])) };
}

/** A body through rings, each a height at the back and front, a back and front, a width and middle, and two exponents. */
function lofted({ rings, closed }, turns) {
  const power = (v, n) => Math.sign(v) * Math.abs(v) ** (2 / n);
  const around = ring(turns);
  const points = rings.flatMap(([[zb, zf], [back, front], [width, middle], [nb, nf]]) => {
    const [centre, half] = [(back + front) / 2, Math.abs(back - front) / 2];
    // The back lies where y is highest, or lowest if the body points the other way.
    const up = back > front;
    return around.map(([c, s]) => {
      const n = s > 0 === up ? nb : nf;
      const y = power(Math.abs(s) < 1e-9 ? 0 : s, n);
      return [middle + (width / 2) * power(Math.abs(c) < 1e-9 ? 0 : c, n), centre + half * y, (zb + zf) / 2 + ((zb - zf) / 2) * (up ? y : -y)];
    });
  });
  const faces = [];
  const bands = closed ? rings.length : rings.length - 1;
  for (let i = 0; i < bands; i += 1) {
    const [a, b] = [i * turns, ((i + 1) % rings.length) * turns];
    for (let k = 0; k < turns; k += 1) { const n = (k + 1) % turns; faces.push([a + k, a + n, b + n], [a + k, b + n, b + k]); }
  }
  if (!closed) {
    const last = (rings.length - 1) * turns;
    for (let k = 1; k < turns - 1; k += 1) faces.push([0, k + 1, k], [last, last + k, last + k + 1]);
  }
  return { points, faces };
}

/** Many blocks as one part, such as the bricks or the studs of a layer. */
/** Straight bars between points in space, each with flat ends. */
function rodded({ lines, d, sides }) {
  const [points, faces] = [[], []];
  // A square bar is d across its flats and lies on one of them.
  const [r, turned] = sides === 4 ? [d * Math.SQRT1_2, Math.PI / 4] : [d / 2, 0];
  for (const [a, b] of lines) {
    const way = b.map((v, i) => v - a[i]);
    const length = Math.hypot(...way);
    const [x, y, z] = way.map((v) => v / length);
    const flat = Math.hypot(x, y);
    const u = flat > 1e-6 ? [-y / flat, x / flat, 0] : [1, 0, 0];
    const w = [y * u[2] - z * u[1], z * u[0] - x * u[2], x * u[1] - y * u[0]];
    const first = points.length;
    for (const end of [a, b]) {
      for (let k = 0; k < sides; k += 1) {
        const t = turned + (2 * Math.PI * k) / sides;
        points.push(end.map((v, i) => v + r * (Math.cos(t) * u[i] + Math.sin(t) * w[i])));
      }
    }
    for (let k = 0; k < sides; k += 1) {
      const n = (k + 1) % sides;
      faces.push([first + k, first + n, first + sides + n], [first + k, first + sides + n, first + sides + k]);
      if (k && k < sides - 1) faces.push([first, first + n, first + k], [first + sides, first + sides + k, first + sides + n]);
    }
  }
  return { points, faces };
}

function blocks(boxes) {
  const [points, faces] = [[], []];
  for (const [x0, x1, y0, y1, z0, z1] of boxes) {
    const first = points.length;
    points.push([x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]);
    faces.push(...[[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]].map((f) => f.map((i) => first + i)));
  }
  return { points, faces };
}

function shapeOf(solid, fine, close) {
  if (solid.kind === 'blocks') return blocks(solid.boxes);
  if (solid.kind === 'mesh') return { points: solid.points, faces: solid.faces };
  if (solid.kind === 'loft') return lofted(solid, 2 * TURNS * fine);
  if (solid.kind === 'bend') return sweptRound(solid, fine);
  if (solid.kind === 'boulder') return boulderMesh(solid);
  if (solid.kind === 'limbs') return limbMesh(solid.limbs, fine);
  if (solid.kind === 'leaves') return leafMesh(solid.leaves, solid.wide);
  if (solid.kind === 'turn') {
    const mesh = solid.screw ? screwed(solid.screw, TURNS * fine, close) : turned(solid, solid.sides ?? (solid.across ? 2 : 1) * TURNS * fine, close);
    // Standing up, its axis is the z axis.
    if (solid.axis === 'z') return { ...mesh, points: mesh.points.map(([x, y, z]) => [y, z, x]) };
    // `at` is the place of its axis across the floor or wall it is part of.
    const [ay, az] = solid.at ?? [0, 0];
    return ay || az ? { ...mesh, points: mesh.points.map(([x, y, z]) => [x, y + ay, z + az]) } : mesh;
  }
  if (solid.kind === 'strut') return strut(solid);
  if (solid.kind === 'corner') return cornered(solid);
  if (solid.kind === 'rods') return rodded(solid);
  if (solid.kind === 'tee') return teed(solid, TURNS * fine);
  if (solid.kind === 'sweep') return swept(solid, TURNS * fine);
  if (solid.hexagon) return hexagonHead(solid, TURNS * fine);
  if (solid.kind === 'bar') return bent(solid, TURNS * fine);
  if (solid.kind === 'frustum') {
    const level = (b, d, z) => [[-b / 2, -d / 2, z], [b / 2, -d / 2, z], [b / 2, d / 2, z], [-b / 2, d / 2, z]];
    const sides = [0, 1, 2, 3].flatMap((i) => { const j = (i + 1) % 4; return [[i, j, j + 4], [i, j + 4, i + 4]]; });
    return { points: [...level(solid.b0, solid.d0, solid.z0), ...level(solid.b1, solid.d1, solid.z1)], faces: [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], ...sides] };
  }
  const { x0 = 0, x1, y0, y1, z0, z1 } = solid;
  const { points, faces } = solid.kind === 'extrusion'
    ? prism(solid.outline, solid.length, solid.holes, ARC_STEPS * fine)
    : prism([[y0, z0], [y1, z0], [y1, z1], [y0, z1]], x1 - x0);
  // An extrusion that stands up has its outline in the x-y plane and its length along z.
  if (solid.axis === 'z') return { points: points.map(([x, y, z]) => [y, z, x + x0]), faces };
  return { points: points.map(([x, y, z]) => [x + x0, y, z]), faces };
}

/** The parts of a picture: some are split up, so that each piece can have its own tint. */
export function shownSolids(all) {
  // Loose bricks come in seven tints, spread over the wall.
  const solids = all.flatMap((s) => (s.single && s.boxes ? Array.from({ length: 7 }, (_, k) => ({ ...s, tint: (k + 1) / 7, boxes: s.boxes.filter((_b, i) => (i * i + 3 * i + (i >> 3)) % 7 === k) })).filter((p) => p.boxes.length) : s.kind === 'leaves' && s.leaves.length > 60 ? Array.from({ length: 4 }, (_, k) => ({ ...s, tone: 0.84 + 0.1 * k, leaves: s.leaves.filter((_l, i) => (i * i + i) % 7 % 4 === k) })).filter((p) => p.leaves.length) : [s]));
  return solids;
}
/** The meshes as a picture shows them: a screw is turned round, so that its head and the recess in it face the viewer. */
export function shownMeshes(all, fine) {
  const solids = shownSolids(all);
  const meshes = solids.map((solid) => ({ solid, mesh: meshOf(solid, fine) }));
  if (!solids.some((s) => s.screw)) return meshes;
  return meshes.map(({ solid, mesh }) => ({ solid, mesh: { ...mesh, points: mesh.points.map(([x, y, z]) => [-x, -y, z]) } }));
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

/** The corners of a half section along its outside and along its bore, both in order of x. */
function chains(section) {
  const loop = signedArea(section) > 0 ? section : [...section].reverse();
  const heads = (i, sign) => {
    const [before, at, after] = [loop.at(i - 1), loop[i], loop[(i + 1) % loop.length]];
    return sign * (at[0] - before[0]) > 1e-9 || sign * (after[0] - at[0]) > 1e-9;
  };
  return { outer: loop.filter((_, i) => heads(i, -1)).reverse(), inner: loop.filter((_, i) => heads(i, 1)) };
}

/** Heights of the edges of an extrusion that show when it is seen from the side, along y. */
function edgesSeen(outline) {
  const loop = flatten(outline);
  const zs = loop.map((p) => p[1]);
  const [low, high] = [Math.min(...zs), Math.max(...zs)];
  const sharp = outline.filter(([, , bulge], i) => !bulge && !outline.at(i - 1)[2]);
  const seen = sharp.filter(([y, z]) => z > low + 1e-6 && z < high - 1e-6 && !loop.some(([y1, z1], i) => {
    const [y2, z2] = loop[(i + 1) % loop.length];
    if (Math.abs(z2 - z1) < 1e-9 || z < Math.min(z1, z2) - 1e-9 || z > Math.max(z1, z2) + 1e-9) return false;
    return y1 + ((y2 - y1) * (z - z1)) / (z2 - z1) < y - 1e-6;
  }));
  return [...new Set(seen.map((p) => Number(p[1].toFixed(6))))];
}

const near = (p, q) => Math.abs(p[0] - q[0]) < 1e-6 && Math.abs(p[1] - q[1]) < 1e-6;
const extent = (outlines) => {
  const points = outlines.flatMap((o) => flatten(o, 24));
  const [xs, ys] = [points.map((p) => p[0]), points.map((p) => p[1])];
  return { x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) };
};

/**
 * Embedded parts, drawn as a section through their axis with to the left what shows from the
 * face of the concrete, marked as a second view. Sockets, plates and sheet are cut; bars and
 * bolts are not, as is usual on a drawing. The edges behind the cut show as view lines, and
 * every round part has its centre line.
 */
function embedded(solids) {
  const cut = [];
  const seen = [];
  const faces = [];
  const paths = [];
  const across = new Set();
  const levels = new Set();
  const turns = solids.some((s) => s.kind === 'turn');
  const round = turns || solids.some((s) => s.kind === 'bar');
  const region = (list, layer, group, ...outlines) => list.push(...outlines.map((outline) => ({ layer, view: 'side', group, outline })));
  const edge = (list, ...outline) => list.push({ layer: 'elevation', view: 'side', open: true, outline });
  const face = (x, outlines, layer = 'elevation') => faces.push({ x, layer, outlines });
  const reach = [];
  for (const s of solids) {
    if (s.screw) {
      const { outline, threads } = screwSides(s.screw);
      const closed = (points) => points.map(([x, y]) => [x, y, 0]);
      region(seen, 'elevation', `side-${s.id}`, closed(outline));
      for (const line of threads) edge(seen, ...closed(line));
      for (const [x, r] of headOf(s.screw).filter((_, i, all) => i === 1 || i === all.length - 1)) edge(seen, [x, -r, 0], [x, r, 0]);
      if (s.screw.drive === 'hexagon') for (const side of [-1, 1]) edge(seen, [0, (side * s.screw.size) / Math.sqrt(3) / 2, 0], [0.82 * s.screw.k, (side * s.screw.size) / Math.sqrt(3) / 2, 0]);
      const star = Array.from({ length: 72 }, (_, i) => (i * Math.PI) / 36).map((t) => { const r = (s.screw.drive === 'hexagon' ? sixSided(s.screw.size / 2) : recessOf(s.screw))(t); return [r * Math.cos(t), r * Math.sin(t)]; });
      face(0, [circle(0, 0, s.screw.dk / 2), closed(star)]);
      reach.push(0, s.screw.length);
      across.add(0);
      levels.add(0);
    } else if (s.kind === 'turn') {
      const { outer, inner } = chains(s.section);
      const hollow = s.section.every(([, r]) => r > 1e-9);
      reach.push(outer[0][0], outer.at(-1)[0]);
      const mirrored = (line) => [...line.map(([x, r]) => [x, r, 0]), ...[...line].reverse().map(([x, r]) => [x, -r, 0])];
      // The chamfer of a nut shows as its rim, not as a line across.
      const shoulders = (line) => (s.across && line === outer ? [] : [...new Set(line.slice(1, -1).map((p) => p[0]))].filter((x) => x > line[0][0] + 1e-6 && x < line.at(-1)[0] - 1e-6));
      const widest = (line, x) => Math.max(...line.filter((p) => Math.abs(p[0] - x) < 1e-6).map((p) => p[1]));
      const bore = hollow ? inner[0][1] : 0;
      if (hollow) {
        region(cut, 'elevation', `bore-${s.id}`, mirrored(inner));
        for (const x of shoulders(inner)) edge(cut, [x, -widest(inner, x), 0], [x, widest(inner, x), 0]);
        const wall = signedArea(s.section) > 0 ? s.section : [...s.section].reverse();
        region(cut, 'section', `cut-${s.id}`, wall.map(([x, r]) => [x, r, 0]));
        region(cut, 'section', `cut-${s.id}-2`, wall.map(([x, r]) => [x, -r, 0]).reverse());
        inner.forEach(([x, r], i) => { if (i && r < inner[i - 1][1] - 1e-6) face(x, [circle(0, 0, inner[i - 1][1]), circle(0, 0, r)]); });
      } else {
        const line = outer.filter(([, r]) => r > 1e-9);
        region(seen, 'elevation', `side-${s.id}`, mirrored(line));
        for (const x of shoulders(line)) edge(seen, [x, -widest(line, x), 0], [x, widest(line, x), 0]);
      }
      if (s.across) {
        const full = outer.filter(([, r]) => r > s.across / 2).map((p) => p[0]);
        for (const side of [-1, 1]) edge(seen, [Math.min(...full), (side * s.across) / Math.sqrt(3) / 2, 0], [Math.max(...full), (side * s.across) / Math.sqrt(3) / 2, 0]);
      }
      // A thread shows as two thin lines at its root.
      if (s.thread) {
        const threaded = (hollow ? inner : outer).filter(([, r]) => Math.abs(r - s.thread / 2) < 1e-6).map((p) => p[0]);
        const root = rootOf(s.thread);
        if (threaded.length > 1) for (const z of [-root, root]) edge(hollow ? cut : seen, [Math.min(...threaded), z, 0], [Math.max(...threaded), z, 0]);
      }
      let shown = bore;
      const six = s.across ? [0, 1, 2, 3, 4, 5].map((i) => (i * Math.PI) / 3).map((a) => [(Math.cos(a) * s.across) / Math.sqrt(3), (Math.sin(a) * s.across) / Math.sqrt(3), 0]) : null;
      if (six) face(outer[0][0], [six, circle(0, 0, 0.475 * s.across)]);
      for (const [x, r] of outer) if (r > shown + 1e-6 && !(six && r > 0.48 * s.across)) { face(x, hollow ? [circle(0, 0, r), circle(0, 0, bore)] : [circle(0, 0, r)]); shown = r; }
      across.add(0);
      levels.add(0);
    } else if (s.kind === 'bar') {
      const { points } = s;
      const square = normals(points);
      const { outside, inside } = radiiOf(s);
      const offset = (radii, sign) => points.map(([x, z], i) => [x + sign * square[i][0] * radii[i], z + sign * square[i][1] * radii[i], 0]);
      const loop = near(points[0], points.at(-1));
      // Bars behind each other are one line on the side view.
      if (!paths.some((p) => p.of === points)) {
        for (const [name, radii] of [['side', outside], ['bore', inside]]) {
          if (!(radii[0] > 0)) continue;
          const [one, two] = [offset(radii, 1), offset(radii, -1).reverse()];
          if (loop) region(seen, 'elevation', `${name}-${s.id}`, one.slice(1), two.slice(1));
          else region(seen, 'elevation', `${name}-${s.id}`, [...one, ...two]);
        }
        paths.push({ of: points, line: points, loop });
      }
      const [xs, zs] = [points.map((p) => p[0]), points.map((p) => p[1])];
      const [front, low, high, r] = [Math.min(...xs), Math.min(...zs), Math.max(...zs), Math.max(...outside)];
      across.add(s.y);
      // Where a leg runs towards the viewer, the bar shows its round side.
      const level = (z) => points.some((p, i) => i && Math.abs(p[1] - z) < 1e-6 && Math.abs(points[i - 1][1] - z) < 1e-6);
      if (high - low > 1e-6) face(front + 1e-3, [[[s.y - r, low, level(low) ? 1 : 0], [s.y + r, low, 0], [s.y + r, high, level(high) ? 1 : 0], [s.y - r, high, 0]]]);
      for (const z of [low, high]) if (level(z)) levels.add(z);
      for (const [end, next, i] of [[points[0], points[1], 0], [points.at(-1), points.at(-2), -1]]) {
        if (end[0] > front + 1e-6 || Math.abs(end[1] - next[1]) > 1e-6 || next[0] < end[0]) continue;
        face(front, [circle(s.y, end[1], outside.at(i)), ...(inside.at(i) > 0 ? [circle(s.y, end[1], inside.at(i))] : [])]);
      }
    } else if (s.kind === 'extrusion') {
      const from = s.x0 ?? 0;
      const zs = flatten(s.outline).map((p) => p[1]);
      const [low, high] = [Math.min(...zs), Math.max(...zs)];
      reach.push(from, from + s.length);
      if (s.hexagon) {
        const { flat, radius, drop } = hexagonOf(s.hexagon);
        const to = from + s.length;
        const shoulder = to - drop(Math.PI / 2);
        region(seen, 'elevation', `side-${s.id}`, [[from, low, 0], [shoulder, low, 0], [to, -flat, 0], [to, flat, 0], [shoulder, high, 0], [from, high, 0]]);
        for (const z of edgesSeen(s.outline)) edge(seen, [from, z, 0], [shoulder, z, 0]);
        edge(seen, ...Array.from({ length: 37 }, (_, k) => Math.PI / 2 + (k * Math.PI) / 36).map((t) => [to - drop(t), radius(t) * Math.sin(t), 0]));
      } else if (turns && s.part?.ifc === 'IfcPlate') region(cut, 'section', `cut-${s.id}`, rectangle(from, low, from + s.length, high));
      else {
        region(seen, 'elevation', `side-${s.id}`, rectangle(from, low, from + s.length, high));
        for (const z of edgesSeen(s.outline)) edge(seen, [from, z, 0], [from + s.length, z, 0]);
      }
      // A long member shows its cross-section, a plate or a bolt head its face.
      face(from, [s.outline, ...(s.holes ?? [])], !round && s.length > high - low ? 'section' : 'elevation');
    } else {
      region(cut, 'section', `cut-${s.id}`, rectangle(s.x0, s.z0, s.x1, s.z1));
      face(s.x0, [rectangle(s.y0, s.z0, s.y1, s.z1)]);
    }
  }
  const side = [...cut, ...seen];
  const all = extent(side.map((l) => l.outline));
  const front = extent(faces.flatMap((f) => f.outlines));
  const over = Math.max(all.x1 - all.x0, all.y1 - all.y0) * 0.04;

  // Centre lines, a little past the ends. What lies on the axis of a socket is one line with it.
  const axes = [];
  if (turns || !round) {
    const z = turns ? 0 : (all.y0 + all.y1) / 2;
    axes.push([[Math.min(...reach), z], [Math.max(...reach), z]]);
    if (!turns) { across.add((front.x0 + front.x1) / 2); levels.add(z); }
  }
  for (const { line, loop } of paths) {
    const before = axes.find((a) => near(a.at(-1), line[0]) || (turns && a === axes[0] && Math.abs(line[0][1]) < 1e-6 && Math.abs(line[1][1]) < 1e-6 && line[0][0] <= a.at(-1)[0] && line[0][0] >= a[0][0]));
    if (before) before.splice(before.length - 1, 1, ...line);
    else axes.push(loop ? line.map((p) => p) : [...line]);
  }
  const beyond = (p, q) => { const l = Math.hypot(p[0] - q[0], p[1] - q[1]); return [p[0] + ((p[0] - q[0]) * over) / l, p[1] + ((p[1] - q[1]) * over) / l]; };
  const centre = (outline, view) => ({ layer: 'axis', view, open: true, outline: outline.map(([x, y]) => [x, y, 0]) });
  const sideAxes = axes.map((a) => centre(near(a[0], a.at(-1)) ? a : [beyond(a[0], a[1]), ...a.slice(1, -1), beyond(a.at(-1), a.at(-2))], 'side'));
  const shift = all.x0 - front.x1 - Math.max(3.5 * over, (front.y1 - front.y0) * 0.4);
  const faceAxes = [
    ...[...across].map((y) => [[y + shift, front.y0 - over], [y + shift, front.y1 + over]]),
    ...[...levels].map((z) => [[front.x0 + shift - over, z], [front.x1 + shift + over, z]]),
  ].map((line) => centre(line, 'face'));
  return [
    ...side,
    // What lies nearer covers what lies behind it.
    ...faces.sort((a, b) => b.x - a.x).flatMap(({ layer, outlines }, i) => outlines.map((outline) => ({ layer, view: 'face', group: `face-${i}`, outline: outline.map(([y, z, bulge = 0]) => [y + shift, z, bulge]) }))),
    ...sideAxes,
    ...faceAxes,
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
    ...profiles.flatMap((p) => p.loops.map((outline) => ({ layer: p.layer ?? 'section', outline, group: p.id, ...(p.open ? { open: true } : {}), ...(p.hatch ? { hatch: p.hatch } : {}), ...(p.solid ? { solid: true } : {}), ...(p.fill ? { fill: p.fill } : {}), ...(p.depicts ? { depicts: p.depicts } : {}) }))),
    ...solids.filter((s) => s.kind === 'extrusion').flatMap((s) => [s.outline, ...(s.holes ?? [])].map((outline) => ({ layer: 'section', outline, group: `solid-${s.id}`, ...s.cut }))),
  ];
  const boxes = solids.filter((s) => s.kind === 'box');
  if (!boxes.length) return lines;
  // A member built from parts that all run its whole length is drawn as its cross-section.
  const span = (s) => [s.x0 ?? 0, s.kind === 'box' ? s.x1 : (s.x0 ?? 0) + s.length];
  const [from, to] = span(solids[0]);
  if (solids.some((s) => s.part) && solids.every((s) => Math.abs(span(s)[0] - from) < 1e-6 && Math.abs(span(s)[1] - to) < 1e-6)) {
    return [...lines, ...boxes.map((s) => ({ layer: 'section', outline: rectangle(s.y0, s.z0, s.y1, s.z1), ...s.cut }))];
  }
  for (const s of boxes) {
    lines.push({ layer: s.material === 'glas' ? 'glass' : 'elevation', outline: rectangle(s.x0, s.z0, s.x1, s.z1) });
  }
  const bottom = Math.min(...boxes.map((s) => s.z0));
  const top = Math.max(...boxes.map((s) => s.z1));
  const back = Math.max(...boxes.map((s) => s.y1));
  const pane = boxes.find((s) => s.material === 'glas');
  const cut = pane ? (pane.z0 + pane.z1) / 2 : (bottom + top) / 2;
  const shift = bottom - back - 250;
  for (const s of boxes.filter((box) => box.z0 < cut && box.z1 > cut)) {
    lines.push({
      layer: s.material === 'glas' ? 'glass' : 'section',
      outline: rectangle(s.x0, s.y0 + shift, s.x1, s.y1 + shift),
      ...(s.material === 'glas' ? {} : s.cut),
    });
  }
  return lines;
}
