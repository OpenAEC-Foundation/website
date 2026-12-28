// Cutting and bending meshes, for a system that fills a floor or a wall: an element at an edge is
// sawn off, a wall gets its openings, and a wall on a curve follows it. A mesh here is a closed body
// of faces, each seen from outside; what is cut is closed again with a face. While it is cut a face
// can have more than three corners, always without a hollow one; `inTriangles` makes triangles of it.
import { aroundOf, boundsOf, lineOf } from './contour.js';
import { joined } from './geometry.js';

const EPS = 1e-6;
/** Two corners as one number: the first times this, and the second. */
const SIDE = 2 ** 24;
/** Closer to a plane than this, in millimetres, a corner lies on it. */
const ON = 1e-3;
const dot = (p, q) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
const cross = (u, v) => [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];

/** A mesh in which corners at the same place are one corner, so that its faces share their edges. */
export function welded(mesh, tell = false) {
  // Corners by the cell of a thousandth of a millimetre they are in; one in a cell beside it is the same corner.
  const [points, cells, cellOf] = [[], new Map(), []];
  const mark = (x, y, z) => (Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791)) | 0;
  const find = (x, y, z) => cells.get(mark(x, y, z))?.find((i) => cellOf[i][0] === x && cellOf[i][1] === y && cellOf[i][2] === z);
  const place = (p) => {
    const cell = [Math.round(p[0] * 1e3), Math.round(p[1] * 1e3), Math.round(p[2] * 1e3)];
    const [x, y, z] = cell;
    let found = find(x, y, z);
    for (let i = 0; i < 27 && found === undefined; i += 1) if (i !== 13) found = find(x + (i % 3) - 1, y + (Math.floor(i / 3) % 3) - 1, z + Math.floor(i / 9) - 1);
    if (found !== undefined) return found;
    const key = mark(x, y, z);
    if (cells.has(key)) cells.get(key).push(points.length); else cells.set(key, [points.length]);
    cellOf.push(cell);
    points.push(p);
    return points.length - 1;
  };
  const at = mesh.points.map(place);
  if (tell) return { points, at };
  return { points, faces: mesh.faces.map((f) => f.map((i) => at[i]).filter((p, i, all) => p !== all[(i + 1) % all.length])).filter((f) => f.length > 2) };
}

/** Loops from the edges of a cut, each from one corner to another. In a closed body every corner is left as often as it is reached. */
function chained(edges) {
  const from = new Map();
  for (const [a, b] of edges) if (from.has(a)) from.get(a).push(b); else from.set(a, [b]);
  const loops = [];
  for (const [start, list] of from) {
    while (list.length) {
      const loop = [];
      let at = start;
      do {
        loop.push(at);
        at = from.get(at)?.pop();
      } while (at !== undefined && at !== start);
      // An open end: the body was not closed there, and the area is left out.
      if (at === start && loop.length > 2) loops.push(loop);
    }
  }
  return loops;
}
const areaOf = (loop) => loop.reduce((sum, [x, y], i) => { const [a, b] = loop[(i + 1) % loop.length]; return sum + (x * b - a * y) / 2; }, 0);
const inside = ([x, y], loop) => loop.reduce((odd, [x1, y1], i) => { const [x2, y2] = loop[(i + 1) % loop.length]; return (y1 > y) !== (y2 > y) && x < ((x2 - x1) * (y - y1)) / (y2 - y1) + x1 ? !odd : odd; }, false);
/** Whether a loop turns the same way at every corner. */
const hollowFree = (loop) => loop.every(([x, y], i) => { const [[a, b], [c, d]] = [loop[(i + 1) % loop.length], loop[(i + 2) % loop.length]]; return (a - x) * (d - b) - (b - y) * (c - a) >= -1e-6; });
/**
 * An outline in triangles, ear by ear. Only a corner that is not itself pointed can lie in an ear, and
 * the search goes on where the last ear was, so that an outline of a thousand corners is no trouble.
 */
function ears(points) {
  const n = points.length;
  const [before, after, gone, blunt] = [new Int32Array(n), new Int32Array(n), new Uint8Array(n), new Uint8Array(n)];
  const turn = (a, b, c) => (points[b][0] - points[a][0]) * (points[c][1] - points[a][1]) - (points[b][1] - points[a][1]) * (points[c][0] - points[a][0]);
  for (let i = 0; i < n; i += 1) { before[i] = (i + n - 1) % n; after[i] = (i + 1) % n; }
  const look = (i) => { blunt[i] = turn(before[i], i, after[i]) <= 1e-9 ? 1 : 0; };
  for (let i = 0; i < n; i += 1) look(i);
  // From left to right, so that only the corners over the width of an ear are looked at.
  let inWay = Array.from({ length: n }, (_, i) => i).filter((i) => blunt[i]).sort((i, j) => points[i][0] - points[j][0]);
  const same = (p, q) => Math.abs(points[p][0] - points[q][0]) < 1e-9 && Math.abs(points[p][1] - points[q][1]) < 1e-9;
  const free = (a, b, c) => {
    const [p, q, s] = [points[a], points[b], points[c]];
    const [x0, x1, y0, y1] = [Math.min(p[0], q[0], s[0]), Math.max(p[0], q[0], s[0]), Math.min(p[1], q[1], s[1]), Math.max(p[1], q[1], s[1])];
    let [low, high] = [0, inWay.length];
    while (low < high) { const m = (low + high) >> 1; if (points[inWay[m]][0] < x0) low = m + 1; else high = m; }
    for (; low < inWay.length; low += 1) {
      const i = inWay[low];
      const [x, y] = points[i];
      if (x > x1) return true;
      if (y < y0 || y > y1 || gone[i] || !blunt[i] || i === a || i === b || i === c) continue;
      if (turn(a, b, i) >= -1e-9 && turn(b, c, i) >= -1e-9 && turn(c, a, i) >= -1e-9 && !same(i, a) && !same(i, b) && !same(i, c)) return false;
    }
    return true;
  };
  const triangles = [];
  const drop = (i) => { gone[i] = 1; const [a, b] = [before[i], after[i]]; after[a] = b; before[b] = a; look(a); look(b); return b; };
  let [left, at, tried] = [n, 0, 0];
  while (left > 3) {
    const [a, c] = [before[at], after[at]];
    if (!blunt[at] && free(a, at, c)) {
      triangles.push([a, at, c]);
      at = after[drop(at)];
      left -= 1;
      tried = 0;
      if (left % 256 === 0) inWay = inWay.filter((i) => !gone[i] && blunt[i]);
      continue;
    }
    at = c;
    tried += 1;
    if (tried <= left) continue;
    // A corner on a straight side carries no triangle and goes; without one the outline touches itself.
    let flat = at;
    for (let i = 0; i < left && Math.abs(turn(before[flat], flat, after[flat])) > 1e-9; i += 1) flat = after[flat];
    if (Math.abs(turn(before[flat], flat, after[flat])) > 1e-9) throw new Error('outline cannot be divided');
    at = drop(flat);
    left -= 1;
    tried = 0;
  }
  triangles.push([before[at], at, after[at]]);
  return triangles;
}
/** An area with holes in triangles; null when its outline cannot be divided that way. */
function filled(loops) {
  const points = loops.flat();
  try {
    let first = 0;
    const ring = loops.length > 1 ? joined(loops.map((l) => { first += l.length; return l.map((_, i) => first - l.length + i); }), points) : points.map((_, i) => i);
    return ears(ring.map((i) => points[i])).map((t) => t.map((i) => points[ring[i]].at));
  } catch {
    return null;
  }
}
/**
 * For an outline that touches itself, as one that is cut again and again can: strips from corner to
 * corner, between the first and the second side that is met, the third and the fourth, and so on.
 */
function banded(loops) {
  const sides = loops.flatMap((l) => l.map((p, i) => [p, l[(i + 1) % l.length]])).filter(([a, b]) => Math.abs(a[1] - b[1]) > EPS).map(([a, b]) => (a[1] < b[1] ? [a, b] : [b, a]));
  const heights = [...new Set(loops.flat().map((p) => p[1]))].sort((a, b) => a - b).filter((y, i, all) => !i || y - all[i - 1] > EPS);
  const corners = [];
  const on = ([a, b], y) => { const t = Math.min(1, Math.max(0, (y - a[1]) / (b[1] - a[1]))); return a.place.map((v, k) => v + t * (b.place[k] - v)); };
  const x = ([a, b], y) => a[0] + ((y - a[1]) / (b[1] - a[1])) * (b[0] - a[0]);
  heights.slice(1).forEach((high, i) => {
    const [low, middle] = [heights[i], (heights[i] + high) / 2];
    const met = sides.filter(([a, b]) => a[1] < middle && b[1] > middle).sort((s, t) => x(s, middle) - x(t, middle));
    for (let k = 0; k + 1 < met.length; k += 2) {
      const [p, q, r, s] = [on(met[k], low), on(met[k + 1], low), on(met[k + 1], high), on(met[k], high)];
      corners.push([p, q, r], [p, r, s]);
    }
  });
  return corners;
}

export const inTriangles = ({ points, faces }) => ({ points, faces: faces.flatMap((f) => f.slice(2).map((c, i) => [f[0], f[i + 1], c])) });

/** The part of a mesh behind a plane, the points p with n · p <= d, closed with a face on the cut. */
export function behind(mesh, n, d) {
  const made = parted(mesh, n, d);
  if (!made.edges) return made;
  const { points, faces, edges } = made;
  for (const { outer, holes } of regionsOf(points, edges, n)) {
    if (!holes.length && hollowFree(outer)) { faces.push(outer.map((p) => p.at)); continue; }
    const triangles = filled([outer, ...holes]);
    if (triangles) faces.push(...triangles);
    else for (const corners of banded([outer, ...holes])) faces.push(corners.map((p) => points.push(p) - 1));
  }
  return tidied({ points, faces });
}

/**
 * What a plane cuts of a mesh, as areas on that plane, each with its outline first and then its holes.
 * On the sheet z points up, or y when the plane lies flat; seen against n.
 */
export function sliceOf(mesh, n, d) {
  const { points, edges } = parted(mesh, n, d);
  if (!edges) return [];
  // Corners of the triangles on a straight side are not corners of the outline.
  const apart = (loop) => {
    const kept = [];
    // A corner that lies this close to the one before it says nothing about the direction of a side.
    for (const p of loop) if (!kept.length || Math.hypot(p[0] - kept.at(-1)[0], p[1] - kept.at(-1)[1]) > 0.05) kept.push(p);
    return kept;
  };
  const straight = (all) => apart(all).filter((p, i, loop) => { const [a, b] = [loop.at(i - 1), loop[(i + 1) % loop.length]]; return Math.abs((p[0] - a[0]) * (b[1] - a[1]) - (p[1] - a[1]) * (b[0] - a[0])) > 1e-3 * Math.hypot(b[0] - a[0], b[1] - a[1]); }).map(([x, y]) => [x, y, 0]);
  return regionsOf(points, edges, n).map(({ outer, holes }) => [outer, ...holes].map(straight).filter((l) => l.length > 2)).filter((l) => l.length);
}

/** Only the corners that a face uses. */
function tidied({ points, faces }) {
  const [kept, at] = [[], new Int32Array(points.length).fill(-1)];
  for (const face of faces) for (const i of face) if (at[i] < 0) at[i] = kept.push(points[i]) - 1;
  return { faces: faces.map((f) => (f.length === 3 ? [at[f[0]], at[f[1]], at[f[2]]] : f.map((i) => at[i]))), points: kept };
}

/**
 * The faces behind a plane, still open at the cut, and the edges of the area that closes them. The two
 * faces along an edge get the same corner where it is cut, so what comes out is as closed as what went in.
 */
function parted(mesh, n, d, open = false) {
  const away = new Float64Array(mesh.points.length);
  mesh.points.forEach((p, i) => { const v = dot(p, n) - d; away[i] = Math.abs(v) <= ON ? 0 : v; });
  let [front, back] = [false, false];
  for (const v of away) { if (v > 0) front = true; else if (v < 0) back = true; }
  if (!front) return mesh;
  if (!back) return { points: [], faces: [] };
  const [points, faces, cuts, edges] = [[...mesh.points], [], new Map(), new Map()];
  const cutOf = (a, b) => {
    const [p, q] = a < b ? [a, b] : [b, a];
    const key = p * mesh.points.length + q;
    if (!cuts.has(key)) {
      const t = away[p] / (away[p] - away[q]);
      cuts.set(key, points.push(points[p].map((v, i) => v + t * (points[q][i] - v))) - 1);
    }
    return cuts.get(key);
  };
  const flat = (i) => i >= mesh.points.length || away[i] === 0;
  for (const face of mesh.faces) {
    let [far, near] = [-Infinity, Infinity];
    for (const i of face) { if (away[i] > far) far = away[i]; if (away[i] < near) near = away[i]; }
    // A face in the plane itself goes: the new area takes its place where there is something behind it.
    // At an open cut it stays with the body it belongs to.
    if (near >= 0) { if (open && far === 0 && dot(normalOf(mesh.points, face), n) > 0) faces.push(face); continue; }
    if (far < 0) { faces.push(face); continue; }
    const kept = [];
    face.forEach((a, k) => {
      const b = face[(k + 1) % face.length];
      if (away[a] <= 0) kept.push(a);
      if (away[a] * away[b] < 0) kept.push(cutOf(a, b));
    });
    if (kept.length < 3) continue;
    faces.push(kept);
    // The new area runs along these edges the other way; an edge between two kept faces is no edge of it.
    kept.forEach((a, k) => {
      const b = kept[(k + 1) % kept.length];
      if (!flat(a) || !flat(b)) return;
      const [there, back] = [a * SIDE + b, b * SIDE + a];
      const other = edges.get(there);
      if (other) { if (other === 1) edges.delete(there); else edges.set(there, other - 1); } else edges.set(back, (edges.get(back) ?? 0) + 1);
    });
  }
  return { points, faces, edges: [...edges].flatMap(([key, count]) => Array(count).fill([Math.floor(key / SIDE), key % SIDE])) };
}

/** The areas that the edges of a cut enclose, in two directions on the plane; every corner keeps its number as `at`. */
function regionsOf(points, edges, n) {
  // Two directions in the plane, with n towards the eye.
  const v = Math.abs(n[2]) > 0.9 ? [0, Math.sign(n[2]), 0] : [0, 0, 1];
  const w = cross(v, n);
  const flat = chained(edges).map((loop) => loop.map((i) => { const q = [dot(points[i], w), dot(points[i], v)]; q.at = i; q.place = points[i]; return q; }));
  // The outside of the body runs the right way round, a hole the other way.
  const outers = flat.filter((l) => areaOf(l) > EPS);
  const holes = flat.filter((l) => areaOf(l) < -EPS);
  return outers.map((outer) => ({ outer, holes: holes.filter((h) => inside(h[0], outer) && !outers.some((o) => o !== outer && Math.abs(areaOf(o)) < Math.abs(areaOf(outer)) && inside(h[0], o))) }));
}

/** The part of a mesh inside a set of planes, each a normal and a distance. */
export function within(mesh, planes) {
  // Of a large part most faces lie well inside every plane: they stay as they are and wait until the rest is cut.
  if (mesh.faces.length > 400 && planes.length > 1) {
    const near = mesh.points.map((p) => planes.some(([n, d]) => dot(p, n) > d - 1));
    const [busy, still] = [[], []];
    for (const f of mesh.faces) (f.some((i) => near[i]) ? busy : still).push(f);
    if (still.length) return together(sawn(tidied({ points: mesh.points, faces: busy }), planes), tidied({ points: mesh.points, faces: still }));
  }
  return sawn(mesh, planes);
}
/** Two halves of one body again; a corner that both have is still the same one. */
function together(one, other) {
  const [points, at] = [[...one.points], new Map(one.points.map((p, i) => [p, i]))];
  const place = other.points.map((p) => at.get(p) ?? points.push(p) - 1);
  const faces = one.faces;
  for (const f of other.faces) faces.push(f.map((i) => place[i]));
  return { points, faces };
}
function sawn(mesh, planes) {
  let [now, box] = [mesh, boxOf(mesh)];
  for (const [n, d] of planes) {
    if (!now.faces.length) return now;
    // Most parts lie on one side of most planes, and the box around them already says so.
    const [near, far] = [0, 1].map((end) => n.reduce((sum, c, k) => sum + c * box[(c > 0) === Boolean(end) ? 1 : 0][k], 0));
    if (far <= d) continue;
    if (near >= d) return { points: [], faces: [] };
    now = behind(now, n, d);
    box = boxOf(now);
  }
  return now;
}
function boxOf({ points }) {
  const box = [[Infinity, Infinity, Infinity], [-Infinity, -Infinity, -Infinity]];
  for (const p of points) for (let k = 0; k < 3; k += 1) { if (p[k] < box[0][k]) box[0][k] = p[k]; if (p[k] > box[1][k]) box[1][k] = p[k]; }
  return box;
}

/** The direction a face looks in; its length is twice the area. */
const normalOf = (points, face) => face.reduce((sum, i, k) => { const add = cross(points[i], points[face[(k + 1) % face.length]]); return sum.map((v, j) => v + add[j]); }, [0, 0, 0]);

/**
 * A mesh in the cells of an area, each a list of sides as `cellsOf` and `aroundOf` give them. A side of
 * the area itself is closed with a face. One that only divides it is not: what is on both sides of it is
 * joined again, so that no seam is left. `upright` says that the area stands, with v along z.
 */
export function inCells(mesh, cells, upright) {
  const box = boxOf(mesh);
  const up = upright ? 2 : 1;
  const parts = [];
  for (const cell of cells) {
    const planes = cell.map((side) => { const [[a, b], d] = lineOf(side); return { own: side[2], a, b, d, n: upright ? [a, 0, b] : [a, b, 0] }; });
    const end = ({ a, b }, far) => a * box[(a > 0) === far ? 1 : 0][0] + b * box[(b > 0) === far ? 1 : 0][up];
    const met = planes.filter((p) => end(p, true) > p.d);
    // Wholly in this cell, or wholly out of it.
    if (!met.length) return mesh;
    if (planes.some((p) => end(p, false) >= p.d)) continue;
    let now = within(mesh, met.filter((p) => p.own).map((p) => [p.n, p.d]));
    for (const { n, d } of met.filter((p) => !p.own)) if (now.faces.length) { const { points, faces } = parted(now, n, d, true); now = { points, faces }; }
    if (now.faces.length) parts.push(now);
  }
  return rejoined(parts, mesh);
}
/** Parts of one body that were cut apart and left open where they met. A corner of the body itself is still the same one in every part. */
function rejoined(parts, body) {
  if (!parts.length) return { points: [], faces: [] };
  const at = new Map(body.points.map((p, i) => [p, i]));
  const [fresh, faces] = [[], []];
  for (const part of parts) {
    if (part.points === body.points) { for (const f of part.faces) faces.push(f); continue; }
    const place = new Int32Array(part.points.length).fill(-1);
    for (const f of part.faces) faces.push(f.map((i) => {
      if (place[i] < 0) place[i] = at.get(part.points[i]) ?? body.points.length + fresh.push(part.points[i]) - 1;
      return place[i];
    }));
  }
  // Only the corners of the cuts still have to find each other.
  const first = body.points.length;
  const one = welded({ points: fresh, faces: [] }, true);
  return mended(tidied({ points: [...body.points, ...one.points], faces: faces.map((f) => (f.some((i) => i >= first) ? f.map((i) => (i < first ? i : first + one.at[i - first])).filter((p, i, all) => p !== all[(i + 1) % all.length]) : f)).filter((f) => f.length > 2) }));
}
/** Two faces that meet along a line, of which one has a corner halfway: the other gets that corner too. */
function mended({ points, faces }) {
  const seen = new Map();
  for (const f of faces) for (let i = 0; i < f.length; i += 1) {
    const [a, b] = [f[i], f[i + 1 < f.length ? i + 1 : 0]];
    const [k, way] = a < b ? [a * SIDE + b, 1] : [b * SIDE + a, -1];
    const count = (seen.get(k) ?? 0) + way;
    if (count) seen.set(k, count); else seen.delete(k);
  }
  if (!seen.size) return { points, faces };
  const corners = [...new Set([...seen.keys()].flatMap((k) => [Math.floor(k / SIDE), k % SIDE]))].sort((a, b) => points[a][0] - points[b][0]);
  const lone = (a, b) => (a < b ? (seen.get(a * SIDE + b) ?? 0) > 0 : (seen.get(b * SIDE + a) ?? 0) < 0);
  const touched = new Uint8Array(points.length);
  for (const i of corners) touched[i] = 1;
  const halfway = (a, b) => {
    const [p, q] = [points[a], points[b]];
    const along = q.map((v, k) => v - p[k]);
    const length = Math.hypot(...along);
    const [low, high] = [0, 1, 2].map((k) => [Math.min(p[k], q[k]) - ON, Math.max(p[k], q[k]) + ON]).reduce(([l, h], [x, y]) => [[...l, x], [...h, y]], [[], []]);
    let [from, to] = [0, corners.length];
    while (from < to) { const m = (from + to) >> 1; if (points[corners[m]][0] < low[0]) from = m + 1; else to = m; }
    const found = [];
    for (let i = from; i < corners.length && points[corners[i]][0] <= high[0]; i += 1) {
      const c = corners[i];
      const s = points[c];
      if (c === a || c === b || s[1] < low[1] || s[1] > high[1] || s[2] < low[2] || s[2] > high[2]) continue;
      const to_ = s.map((v, k) => v - p[k]);
      const t = dot(to_, along) / length;
      if (t > ON && t < length - ON && Math.hypot(...to_.map((v, k) => v - (along[k] * t) / length)) < 2 * ON) found.push([t, c]);
    }
    return found.sort((s, t) => s[0] - t[0]).map(([, c]) => c);
  };
  return { points, faces: faces.map((f) => (f.some((a, i) => touched[a] && lone(a, f[(i + 1) % f.length])) ? f.flatMap((a, i) => { const b = f[(i + 1) % f.length]; return lone(a, b) ? [a, ...halfway(a, b)] : [a]; }) : f)) };
}
/**
 * A mesh with a convex opening right through it. Only what lies within a frame round the opening is cut
 * towards its corners; a face outside the frame stays as it is.
 */
export function pierced(mesh, opening, upright) {
  const [box, [u0, v0, u1, v1], up] = [boxOf(mesh), boundsOf(opening), upright ? 2 : 1];
  if (box[1][0] <= u0 + ON || box[0][0] >= u1 - ON || box[1][up] <= v0 + ON || box[0][up] >= v1 - ON) return mesh;
  const frame = (far) => [[u0 - far, v0 - far], [u1 + far, v0 - far], [u1 + far, v1 + far], [u0 - far, v1 + far]];
  const planes = (outline, sign = 1) => outline.map((p, i) => { const [[a, b], d] = lineOf([p, outline[(i + 1) % 4]]); return [(upright ? [a, 0, b] : [a, b, 0]).map((c) => c * sign), d * sign]; });
  const [GAP, SPARE] = [7.3, 13.1];
  const [busy, still] = [[], []];
  for (const f of mesh.faces) {
    let [a, b, c, d] = [Infinity, -Infinity, Infinity, -Infinity];
    for (const i of f) { const p = mesh.points[i]; if (p[0] < a) a = p[0]; if (p[0] > b) b = p[0]; if (p[up] < c) c = p[up]; if (p[up] > d) d = p[up]; }
    (b > u0 - SPARE && a < u1 + SPARE && d > v0 - SPARE && c < v1 + SPARE ? busy : still).push(f);
  }
  const parts = still.length ? [{ points: mesh.points, faces: still }] : [];
  // Outside the frame: four pieces, open on all sides.
  const near = busy.length ? tidied({ points: mesh.points, faces: busy }) : { points: [], faces: [] };
  for (const cell of aroundOf(frame(GAP))) {
    let now = near;
    for (const side of cell) if (now.faces.length) { const [[a, b], d] = lineOf(side); const { points, faces } = parted(now, upright ? [a, 0, b] : [a, b, 0], d, true); now = { points, faces }; }
    if (now.faces.length) parts.push(now);
  }
  // Within it: a closed piece that is a little larger, cut towards the corners, and then to the frame.
  const inner = within(mesh, planes(frame(SPARE)));
  const edge = planes(frame(GAP));
  for (const cell of inner.faces.length ? aroundOf(opening) : []) {
    const [own, ...rest] = cell.map((side) => { const [[a, b], d] = lineOf(side); return [upright ? [a, 0, b] : [a, b, 0], d]; });
    let now = within(inner, [own]);
    for (const [n, d] of [...rest, ...edge]) if (now.faces.length) { const { points, faces } = parted(now, n, d, true); now = { points, faces }; }
    if (now.faces.length) parts.push(now);
  }
  return rejoined(parts, mesh);
}

/**
 * A mesh on a curve: x runs along the curve at y = 0 with the given radius, to the left (y above 0) as
 * the centre side. The faces are first cut in strips, so that a long straight side follows the curve.
 */
export function bentAlong(mesh, radius, step = 4) {
  const strip = (Math.abs(radius) * step * Math.PI) / 180;
  const [points, faces] = [[], []];
  // Every face goes in pieces between the lines of the strips.
  for (const face of mesh.faces) {
    const polygon = [face.map((i) => mesh.points[i])];
    const ends = polygon[0].map((p) => p[0]);
    const [a, b] = [Math.min(...ends), Math.max(...ends)];
    for (let k = Math.floor(a / strip + 1e-9) + 1; k * strip < b - EPS; k += 1) polygon.push(...splitAt(polygon.pop(), k * strip));
    for (const p of polygon) if (p.length > 2) faces.push(p.map(([x, y, z]) => { const [t, r] = [x / radius, radius - y]; return points.push([r * Math.sin(t), radius - r * Math.cos(t), z]) - 1; }));
  }
  return welded({ points, faces });
}
/** A flat polygon in two at a value of x: the part before it, and the part after it. */
function splitAt(polygon, x) {
  const [before, after] = [[], []];
  polygon.forEach((p, i) => {
    const q = polygon[(i + 1) % polygon.length];
    if (p[0] <= x + EPS) before.push(p);
    if (p[0] >= x - EPS) after.push(p);
    if ((p[0] < x - EPS && q[0] > x + EPS) || (p[0] > x + EPS && q[0] < x - EPS)) {
      const t = (x - p[0]) / (q[0] - p[0]);
      const at = p.map((v, k) => (k ? v + t * (q[k] - v) : x));
      before.push(at);
      after.push(at);
    }
  });
  return [before, after];
}
