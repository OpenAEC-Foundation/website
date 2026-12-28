// The shape of a surface on its own plane: its outline, which may have hollow corners, and the
// openings in it. u runs along the length and v across it, or up for a wall, both in millimetres.
import { triangulate } from './geometry.js';

const EPS = 1e-6;
const turnAt = (a, b, c) => (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]);
export const areaOf = (points) => points.reduce((sum, [x, y], i) => { const [a, b] = points[(i + 1) % points.length]; return sum + (x * b - a * y) / 2; }, 0);
export const boundsOf = (points) => points.reduce((b, [x, y]) => [Math.min(b[0], x), Math.min(b[1], y), Math.max(b[2], x), Math.max(b[3], y)], [Infinity, Infinity, -Infinity, -Infinity]);
export const rectangle = (length, width) => [[0, 0], [length, 0], [length, width], [0, width]];

/** The outline the right way round, without double corners and corners on a straight side. */
export function tidied(points) {
  let kept = points.filter((p, i) => { const q = points[(i + 1) % points.length]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > 0.5; });
  kept = kept.filter((p, i) => { const [a, b] = [kept.at(i - 1), kept[(i + 1) % kept.length]]; return Math.abs(turnAt(a, p, b)) > 1e-4 * Math.hypot(b[0] - a[0], b[1] - a[1]) + EPS; });
  return areaOf(kept) < 0 ? kept.reverse() : kept;
}

/** Whether an outline encloses one area without crossing itself. */
export function isSimple(points) {
  if (points.length < 3 || Math.abs(areaOf(points)) < 1e4) return false;
  const side = (a, b, p) => Math.sign(Math.round(turnAt(a, b, p) * 1e3));
  const between = (a, b, p) => Math.min(a[0], b[0]) - EPS <= p[0] && p[0] <= Math.max(a[0], b[0]) + EPS && Math.min(a[1], b[1]) - EPS <= p[1] && p[1] <= Math.max(a[1], b[1]) + EPS;
  const meet = (a, b, c, d) => {
    const [p, q, r, s] = [side(a, b, c), side(a, b, d), side(c, d, a), side(c, d, b)];
    return (p !== q && r !== s) || (!p && between(a, b, c)) || (!q && between(a, b, d)) || (!r && between(c, d, a)) || (!s && between(c, d, b));
  };
  const n = points.length;
  for (let i = 0; i < n; i += 1) for (let j = i + 2; j < n; j += 1) if ((j + 1) % n !== i && meet(points[i], points[i + 1], points[j], points[(j + 1) % n])) return false;
  return true;
}

/** Every corner on a circle of radius r, or less where the sides beside it are too short; the points lie on the circle. */
export function rounded(points, r, step = 7.5) {
  if (!(r > 0)) return points;
  return tidied(points.flatMap((p, i) => {
    const [a, b] = [points.at(i - 1), points[(i + 1) % points.length]];
    const [la, lb] = [Math.hypot(a[0] - p[0], a[1] - p[1]), Math.hypot(b[0] - p[0], b[1] - p[1])];
    const [u, v] = [[(a[0] - p[0]) / la, (a[1] - p[1]) / la], [(b[0] - p[0]) / lb, (b[1] - p[1]) / lb]];
    const half = Math.acos(Math.min(1, Math.max(-1, u[0] * v[0] + u[1] * v[1]))) / 2;
    const back = Math.min(r / Math.tan(half), la / 2, lb / 2);
    const radius = back * Math.tan(half);
    const middle = [(u[0] + v[0]) / 2, (u[1] + v[1]) / 2].map((c, _, m) => c / Math.hypot(...m));
    const centre = p.map((c, k) => c + middle[k] * (radius / Math.sin(half)));
    const [from, to] = [u, v].map((w) => Math.atan2(p[1] + w[1] * back - centre[1], p[0] + w[0] * back - centre[0]));
    let sweep = to - from;
    if (sweep > Math.PI) sweep -= 2 * Math.PI; else if (sweep < -Math.PI) sweep += 2 * Math.PI;
    const count = Math.max(1, Math.round((Math.abs(sweep) * 180) / Math.PI / step));
    return Array.from({ length: count + 1 }, (_, k) => [centre[0] + radius * Math.cos(from + (sweep * k) / count), centre[1] + radius * Math.sin(from + (sweep * k) / count)]);
  }));
}

/** The outline of one opening. A round one has its width as diameter. */
export function openingOf({ at, sill, width, height, round }) {
  if (!round) return [[at, sill], [at + width, sill], [at + width, sill + height], [at, sill + height]];
  // As many sides as look round, a little further out, so that the area is that of the circle.
  const [r, count] = [width / 2, 24];
  const out = r * Math.sqrt((2 * Math.PI) / count / Math.sin((2 * Math.PI) / count));
  return Array.from({ length: count }, (_, i) => { const a = (2 * Math.PI * (i + 0.5)) / count; return [at + r + out * Math.cos(a), sill + r + out * Math.sin(a)]; });
}

/**
 * An outline in convex cells, only divided between its own corners. Every cell is a list of sides
 * [a, b, own], where `own` says that the side is one of the outline and not one that was drawn to divide it.
 */
export function cellsOf(points) {
  const n = points.length;
  let cells = triangulate(points).map((t) => [...t]);
  const convex = (cell) => cell.every((p, i) => turnAt(points[p], points[cell[(i + 1) % cell.length]], points[cell[(i + 2) % cell.length]]) > -EPS);
  // Two cells with a side in common become one where that leaves no hollow corner.
  for (let again = true; again;) {
    again = false;
    for (let i = 0; i < cells.length && !again; i += 1) for (let j = i + 1; j < cells.length && !again; j += 1) {
      const at = cells[i].findIndex((p, k) => { const q = cells[i][(k + 1) % cells[i].length]; const other = cells[j].indexOf(q); return other >= 0 && cells[j][(other + 1) % cells[j].length] === p; });
      if (at < 0) continue;
      const [one, start] = [cells[i], cells[j].indexOf(cells[i][at])];
      const both = [...one.slice(at + 1), ...one.slice(0, at + 1), ...Array.from({ length: cells[j].length - 2 }, (_, k) => cells[j][(start + 1 + k) % cells[j].length])];
      if (!convex(both)) continue;
      cells = [...cells.filter((_, k) => k !== i && k !== j), both];
      again = true;
    }
  }
  return cells.map((cell) => cell.map((p, i) => { const q = cell[(i + 1) % cell.length]; return [points[p], points[q], q === (p + 1) % n]; }));
}
/** All that lies outside a convex opening, in cells that run from its middle through its corners. */
export function aroundOf(points) {
  const middle = [0, 1].map((k) => points.reduce((sum, p) => sum + p[k], 0) / points.length);
  return points.map((a, i) => { const b = points[(i + 1) % points.length]; return [[b, a, true], [middle, a, false], [b, middle, false]]; });
}
/** The line through a side as a normal that points out of the cell, and a distance. */
export const lineOf = ([a, b]) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]); const n = [(b[1] - a[1]) / l, (a[0] - b[0]) / l]; return [n, n[0] * a[0] + n[1] * a[1]]; };

/** What is left of convex areas without a number of convex openings, as convex areas. */
export function without(areas, openings) {
  const clipped = (area, [n, d]) => area.flatMap((p, i) => {
    const q = area[(i + 1) % area.length];
    const [s, t] = [p, q].map((c) => c[0] * n[0] + c[1] * n[1] - d);
    return [...(s <= EPS ? [p] : []), ...((s < -EPS && t > EPS) || (s > EPS && t < -EPS) ? [[p[0] + (s / (s - t)) * (q[0] - p[0]), p[1] + (s / (s - t)) * (q[1] - p[1])]] : [])];
  });
  let left = areas;
  for (const opening of openings) {
    const cells = aroundOf(opening).map((cell) => cell.map(lineOf));
    left = left.flatMap((area) => cells.map((cell) => cell.reduce(clipped, area)).filter((a) => a.length > 2 && areaOf(a) > EPS));
  }
  return left;
}
/** The parts of a line at height v that lie inside an outline, from left to right. */
export function spansAt(points, v) {
  const met = points.flatMap((a, i) => { const b = points[(i + 1) % points.length]; return (a[1] > v) !== (b[1] > v) ? [a[0] + ((v - a[1]) / (b[1] - a[1])) * (b[0] - a[0])] : []; }).sort((a, b) => a - b);
  return Array.from({ length: met.length >> 1 }, (_, i) => [met[2 * i], met[2 * i + 1]]);
}
