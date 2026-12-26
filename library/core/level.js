// How much of a component is shown: the whole, its main shape, or only the room it takes up.
import { meshOf } from './geometry.js';

/** The levels there can be; a component has those below its own, and its own. */
export const LEVELS = [100, 200, 300, 350, 400];
/** A part smaller than this share of the whole is left out at a level. */
const LEAST = { 200: 0.22, 300: 0.05, 350: 0.02 };

const sizes = new WeakMap();
/** The least and the greatest x, y and z of a solid. */
function extentOf(solid) {
  if (!sizes.has(solid)) {
    sizes.set(solid, meshOf(solid).points.reduce(([low, high], p) => [low.map((v, i) => Math.min(v, p[i])), high.map((v, i) => Math.max(v, p[i]))], [[Infinity, Infinity, Infinity], [-Infinity, -Infinity, -Infinity]]));
  }
  return sizes.get(solid);
}
const across = ([low, high]) => Math.hypot(...low.map((v, i) => high[i] - v));

/** Which levels a component can be shown at: a single shape has nothing to leave out. */
export function levelsOf(lod, solids) {
  if (!lod || solids.length < 2) return [];
  return LEVELS.filter((level) => level < lod && (level === 100 || shownAt(solids, level).length < solids.length)).concat(lod);
}

/** The solids that belong to a level. At 100 a component is the box around it, at a higher level the parts that matter at that size. */
export function shownAt(solids, level) {
  if (!solids.length || !(level in LEAST) && level !== 100) return solids;
  const extents = solids.map(extentOf);
  const whole = extents.reduce(([low, high], [l, h]) => [low.map((v, i) => Math.min(v, l[i])), high.map((v, i) => Math.max(v, h[i]))]);
  const most = extents.reduce((best, e, i) => (across(e) > across(extents[best]) ? i : best), 0);
  if (level === 100) {
    const [[x0, y0, z0], [x1, y1, z1]] = whole;
    return [{ kind: 'box', id: 'omvang', material: solids[most].material, ...(solids[most].finish ? { finish: solids[most].finish } : {}), x0, x1, y0, y1, z0, z1, views: true }];
  }
  const least = LEAST[level] * across(whole);
  return solids.filter((_, i) => i === most || across(extents[i]) >= least);
}
