// Cutting and bending meshes, for a system that fills a floor or a wall: an element at an edge is
// sawn off, a wall gets its openings, and a wall on a curve follows it. A mesh here is a closed body
// of faces, each seen from outside; what is cut is closed again with a face. While it is cut a face
// can have more than three corners, always without a hollow one; `inTriangles` makes triangles of it.
import { joined, triangulate } from './geometry.js';

const EPS = 1e-6;
/** Closer to a plane than this, in millimetres, a corner lies on it. */
const ON = 1e-3;
const dot = (p, q) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
const cross = (u, v) => [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];

/** A mesh in which corners at the same place are one corner, so that its faces share their edges. */
export function welded(mesh) {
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
/** An area with holes in triangles; null when its outline cannot be divided that way. */
function filled(loops) {
  const points = loops.flat();
  try {
    let first = 0;
    const ring = loops.length > 1 ? joined(loops.map((l) => { first += l.length; return l.map((_, i) => first - l.length + i); }), points) : points.map((_, i) => i);
    return triangulate(ring.map((i) => points[i])).map((t) => t.map((i) => points[ring[i]].at));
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
function parted(mesh, n, d) {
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
    if (near >= 0) continue;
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
      const other = edges.get(`${a},${b}`);
      if (other) { if (other === 1) edges.delete(`${a},${b}`); else edges.set(`${a},${b}`, other - 1); } else edges.set(`${b},${a}`, (edges.get(`${b},${a}`) ?? 0) + 1);
    });
  }
  return { points, faces, edges: [...edges].flatMap(([key, count]) => Array(count).fill(key.split(',').map(Number))) };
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
  if (mesh.faces.length > 400 && planes.length > 4) {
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

/** A mesh with a rectangular opening right through it along y: from u0 to u1 and from v0 to v1. */
export function pierced(mesh, [u0, u1, v0, v1]) {
  const [xs, zs] = [0, 2].map((k) => mesh.points.reduce(([lo, hi], p) => [Math.min(lo, p[k]), Math.max(hi, p[k])], [Infinity, -Infinity]));
  if (xs[1] <= u0 + EPS || xs[0] >= u1 - EPS || zs[1] <= v0 + EPS || zs[0] >= v1 - EPS) return [mesh];
  const [X, Z] = [[1, 0, 0], [0, 0, 1]];
  const less = (n) => n.map((v) => -v || 0);
  // Left and right of it over the whole height, and what is left under and over it.
  const middle = within(mesh, [[X, u1], [less(X), -u0]]);
  return [within(mesh, [[X, u0]]), within(mesh, [[less(X), -u1]]), within(middle, [[Z, v0]]), within(middle, [[less(Z), -v1]])].filter((m) => m.faces.length);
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

/** The planes round a rectangle from 0 to length and 0 to width, with its corners rounded by r. */
export function rounded(length, width, r, step = 7.5) {
  const planes = [[[-1, 0, 0], 0], [[1, 0, 0], length], [[0, -1, 0], 0], [[0, 1, 0], width]];
  if (!(r > 0)) return planes;
  const corners = [[length - r, width - r, 0], [r, width - r, 90], [r, r, 180], [length - r, r, 270]];
  const count = Math.round(90 / step);
  // Each plane touches the circle halfway between two of its points, so that the points lie on the circle.
  const flat = r * Math.cos(((step / 2) * Math.PI) / 180);
  for (const [cx, cy, from] of corners) {
    for (let k = 0; k < count; k += 1) {
      const a = ((from + (k + 0.5) * step) * Math.PI) / 180;
      const n = [Math.cos(a), Math.sin(a), 0];
      planes.push([n, cx * n[0] + cy * n[1] + flat]);
    }
  }
  return planes;
}
