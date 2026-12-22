// Steady heat flow in two dimensions, for the linear thermal transmittance of a
// detail. The detail is cut into a grid whose lines follow the edges of its
// parts; each cell holds one material. Pure and dependency-free, so the checks
// and the web page share it. Lengths in millimetres, everything else in SI.
//
// Method: finite volumes with the temperature in the middle of each cell and
// the resistances of two half cells in series between them, which is exact for
// layers along the grid. Checked against test cases 1 and 2 of ISO 10211.

const near = (a, b) => Math.abs(a - b) < 1e-6;

/** Grid lines through all stops, with cells of at most `fine` at a stop that grow to at most `coarse`. */
function gridLines(stops, fine, coarse) {
  const sorted = [...stops].sort((a, b) => a - b).filter((v, i, all) => !i || !near(v, all[i - 1]));
  const lines = [sorted[0]];
  for (let i = 1; i < sorted.length; i += 1) {
    const [from, to] = [sorted[i - 1], sorted[i]];
    const half = (to - from) / 2;
    const steps = [];
    let [sum, size] = [0, fine];
    while (sum < half) { steps.push(size); sum += size; size = Math.min(size * 1.35, coarse); }
    const f = half / sum;
    let at = from;
    for (const s of steps) { at += s * f; lines.push(at); }
    for (const s of [...steps].reverse().slice(0, -1)) { at += s * f; lines.push(at); }
    lines.push(to);
  }
  return lines;
}

/** Even-odd test of a point against the loops of a region. */
export function inside(loops, x, y) {
  let odd = false;
  for (const loop of loops) {
    for (let i = 0, j = loop.length - 1; i < loop.length; j = i, i += 1) {
      const [[x1, y1], [x2, y2]] = [loop[i], loop[j]];
      if ((y1 > y) !== (y2 > y) && x < ((x2 - x1) * (y - y1)) / (y2 - y1) + x1) odd = !odd;
    }
  }
  return odd;
}

/**
 * Solve one model.
 * parts: [{ loops, conductivity }], a later part lies over an earlier one.
 * zones: [{ x0, y0, x1, y1, temperature, resistance }] of air; `resistance` is a
 *        number or { side, up, down } by the direction of the heat flow out of the zone.
 * Whatever is neither part nor zone, and the edge of the model, lets no heat through.
 */
export function solve({ parts, zones, fine = 2, coarse = 40 }) {
  const boxes = parts.map(({ loops }) => {
    const points = loops.flat();
    const [xs, ys] = [points.map((p) => p[0]), points.map((p) => p[1])];
    return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
  });
  const [xs, ys] = [0, 1].map((k) => gridLines([
    ...parts.flatMap((p) => p.loops.flat().map((q) => q[k])),
    ...zones.flatMap((z) => (k ? [z.y0, z.y1] : [z.x0, z.x1])),
  ], fine, coarse));
  const [nx, ny] = [xs.length - 1, ys.length - 1];
  const count = nx * ny;
  const lambda = new Float64Array(count);
  const zoneOf = new Int16Array(count).fill(-1);
  for (let j = 0; j < ny; j += 1) {
    const y = (ys[j] + ys[j + 1]) / 2;
    for (let i = 0; i < nx; i += 1) {
      const x = (xs[i] + xs[i + 1]) / 2;
      const n = j * nx + i;
      for (let k = parts.length - 1; k >= 0; k -= 1) {
        const [x0, y0, x1, y1] = boxes[k];
        if (x > x0 && x < x1 && y > y0 && y < y1 && inside(parts[k].loops, x, y)) { lambda[n] = parts[k].conductivity; break; }
      }
      if (!lambda[n]) zoneOf[n] = zones.findIndex((z) => x > z.x0 && x < z.x1 && y > z.y0 && y < z.y1);
    }
  }
  // Conductances to the right and up, the diagonal, and the known side.
  const [east, north, diagonal, known] = [0, 0, 0, 0].map(() => new Float64Array(count));
  const surfaces = [];
  const surface = (cell, zone, width, half, direction) => {
    const { temperature, resistance } = zones[zone];
    const rs = typeof resistance === 'number' ? resistance : resistance[direction];
    const g = width / 1000 / (half / 1000 / lambda[cell] + rs);
    diagonal[cell] += g;
    known[cell] += g * temperature;
    surfaces.push({ cell, zone, g, rs, width });
  };
  for (let j = 0; j < ny; j += 1) {
    const dy = ys[j + 1] - ys[j];
    for (let i = 0; i < nx; i += 1) {
      const dx = xs[i + 1] - xs[i];
      const n = j * nx + i;
      for (const [m, exists, width, a, b, plus, minus] of [
        [n + 1, i + 1 < nx, dy, dx / 2, i + 1 < nx ? (xs[i + 2] - xs[i + 1]) / 2 : 0, 'side', 'side'],
        // From a zone above, heat goes down; from one below, up.
        [n + nx, j + 1 < ny, dx, dy / 2, j + 1 < ny ? (ys[j + 2] - ys[j + 1]) / 2 : 0, 'down', 'up'],
      ]) {
        if (!exists) continue;
        if (lambda[n] && lambda[m]) {
          const g = width / (a / lambda[n] + b / lambda[m]);
          (m === n + 1 ? east : north)[n] = g;
          diagonal[n] += g;
          diagonal[m] += g;
        } else if (lambda[n] && zoneOf[m] >= 0) surface(n, zoneOf[m], width, a, plus);
        else if (lambda[m] && zoneOf[n] >= 0) surface(m, zoneOf[n], width, b, minus);
      }
    }
  }
  if (!surfaces.length) throw new Error('No part of the model touches the air');
  const t = conjugateGradients({ nx, count, east, north, diagonal, known, active: lambda });
  const flow = zones.map(() => 0);
  const lowest = zones.map(() => Infinity);
  const highest = zones.map(() => -Infinity);
  for (const { cell, zone, g, rs, width } of surfaces) {
    const q = g * (zones[zone].temperature - t[cell]);
    flow[zone] += q;
    const face = zones[zone].temperature - (q / (width / 1000)) * rs;
    lowest[zone] = Math.min(lowest[zone], face);
    highest[zone] = Math.max(highest[zone], face);
  }
  return { xs, ys, nx, ny, temperature: t, conductivity: lambda, flow, lowest, highest, cells: count };
}

/** Conjugate gradients, preconditioned with an incomplete Cholesky factor. */
function conjugateGradients({ nx, count, east, north, diagonal, known, active }) {
  const [t, r, z, p, ap, d] = Array.from({ length: 6 }, () => new Float64Array(count));
  for (let n = 0; n < count; n += 1) {
    // A cell without any path to the air keeps an own value and takes no part.
    if (!active[n] || !(diagonal[n] > 0)) { d[n] = 0; continue; }
    let v = diagonal[n];
    if (n % nx && d[n - 1]) v -= east[n - 1] ** 2 * d[n - 1];
    if (n >= nx && d[n - nx]) v -= north[n - nx] ** 2 * d[n - nx];
    d[n] = 1 / v;
  }
  const precondition = () => {
    for (let n = 0; n < count; n += 1) {
      let v = r[n];
      if (n % nx) v += east[n - 1] * z[n - 1];
      if (n >= nx) v += north[n - nx] * z[n - nx];
      z[n] = v * d[n];
    }
    for (let n = count - 1; n >= 0; n -= 1) {
      let v = 0;
      if ((n + 1) % nx) v += east[n] * z[n + 1];
      if (n + nx < count) v += north[n] * z[n + nx];
      z[n] += v * d[n];
    }
  };
  const dot = (a, b) => { let s = 0; for (let n = 0; n < count; n += 1) s += a[n] * b[n]; return s; };
  r.set(known);
  precondition();
  p.set(z);
  let rz = dot(r, z);
  const goal = rz * 1e-20;
  for (let k = 0; k < 6000 && rz > goal && rz > 0; k += 1) {
    for (let n = 0; n < count; n += 1) {
      let v = diagonal[n] * p[n];
      if (n % nx) v -= east[n - 1] * p[n - 1];
      if ((n + 1) % nx) v -= east[n] * p[n + 1];
      if (n >= nx) v -= north[n - nx] * p[n - nx];
      if (n + nx < count) v -= north[n] * p[n + nx];
      ap[n] = v;
    }
    const alpha = rz / dot(p, ap);
    for (let n = 0; n < count; n += 1) { t[n] += alpha * p[n]; r[n] -= alpha * ap[n]; }
    precondition();
    const next = dot(r, z);
    const beta = next / rz;
    rz = next;
    for (let n = 0; n < count; n += 1) p[n] = z[n] + beta * p[n];
  }
  if (!(rz <= goal * 1e6)) throw new Error('The heat flow did not settle');
  return t;
}

/** Temperature at a point, by straight lines between the middles of the cells of the material there. */
export function temperatureAt({ xs, ys, nx, ny, temperature, conductivity }, x, y) {
  const near1 = (lines, v, n) => {
    let i = lines.findIndex((l) => l > v + 1e-9) - 1;
    if (i < 0) i = v <= lines[0] ? 0 : n - 1;
    return i;
  };
  const n = near1(ys, y, ny) * nx + near1(xs, x, nx);
  return conductivity[n] ? temperature[n] : null;
}
