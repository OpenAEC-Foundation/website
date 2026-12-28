// The section up the slope of a tiled roof, with the tiles at a chosen batten spacing.
// Measured along the slope: x runs from the eaves to the ridge, z stands square on the battens.

const BATTEN = [50, 22];
const NIB = [14, 18];
const HEAD = 16;
const round = (v) => Math.round(v * 1000) / 1000;

/** What the drawing needs of a tile, or null when the component is not one that hangs on battens with some play. */
export function hangs(values, type) {
  const { l, lmin, lmax } = values;
  if (![l, lmin, lmax].every((v) => Number.isFinite(v) && v > 0) || lmin > lmax || lmax > l) return null;
  const t = [values.t, type?.shape?.tile?.thickness].find((v) => v > 0) ?? 14;
  return { length: l, thickness: t, least: lmin, most: lmax };
}

/**
 * `rows` tiles at batten spacing `lath`. Every tile hooks behind its batten and rests with its foot
 * on the tile below, which sets the tilt: over one spacing a tile comes up by its own thickness.
 */
export function upSlope({ length, thickness: t }, lath, rows = 3) {
  const tilt = t / lath;
  const tiles = [];
  const battens = [];
  for (let r = 0; r < rows; r += 1) {
    const hook = r * lath;
    const head = hook + HEAD;
    const under = (x) => (head - x) * tilt;
    const foot = head - length;
    tiles.push([[foot, under(foot)], [hook, under(hook)], [hook, under(hook) - NIB[1]], [hook + NIB[0], under(hook + NIB[0]) - NIB[1]], [head, under(head)], [head, under(head) + t], [foot, under(foot) + t]].map((p) => p.map(round)));
    battens.push([[hook - BATTEN[0], -BATTEN[1]], [hook, -BATTEN[1]], [hook, 0], [hook - BATTEN[0], 0]].map((p) => p.map(round)));
  }
  // Below the first row there is no tile to rest on, so a higher batten carries its foot.
  const foot = HEAD - length;
  battens.push([[foot + 20, -BATTEN[1]], [foot + 20 + BATTEN[0], -BATTEN[1]], [foot + 20 + BATTEN[0], (length - 20 - BATTEN[0]) * tilt], [foot + 20, (length - 20) * tilt]].map((p) => p.map(round)));
  return { tiles, battens, counter: [foot, (rows - 1) * lath + 60, -BATTEN[1] - 25, -BATTEN[1]].map(round), hooks: Array.from({ length: rows }, (_, r) => round(r * lath)), overlap: round(length - lath), foot: round(foot + lath), head: HEAD };
}
