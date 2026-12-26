// Thin sheets: a middle line with the thickness of the sheet around it.

/** The outline of a sheet of thickness t around its middle line; corners keep the thickness. */
export function sheetOutline(line, t) {
  const normals = line.slice(1).map(([x, y], i) => { const [u, v] = line[i]; const l = Math.hypot(x - u, y - v); return [(v - y) / l, (x - u) / l]; });
  const side = (s) => line.map(([x, y], i) => {
    const [a, b] = [normals[Math.max(0, i - 1)], normals[Math.min(normals.length - 1, i)]];
    const k = (s * t) / 2 / (1 + a[0] * b[0] + a[1] * b[1]);
    return [x + (a[0] + b[0]) * k, y + (a[1] + b[1]) * k];
  });
  return [...side(-1), ...side(1).reverse()];
}

/** The same outline, counter-clockwise. */
export function turningLeft(loop) {
  const area = loop.reduce((sum, [x, y], i) => { const [u, v] = loop[(i + 1) % loop.length]; return sum + x * v - u * y; }, 0);
  return area < 0 ? [...loop].reverse() : loop;
}
