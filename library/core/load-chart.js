// Reads the load chart of a crane: what it carries at a boom length and a radius.
// Lengths and radii in the chart are in metres, loads in tonnes; those of the model are in mm.

/** Whether the model stands as the chart was made: its outriggers out, its jib level. */
export const chartHolds = (chart, values) => (chart.conditions ?? []).every((c) => Number(values[c.parameter]) === c.value);

/** The row that counts for a radius: the first that is at least as far out. Null outside the chart. */
export function rowOf(column, radius) {
  if (radius < column.radii[0] - 0.02) return null; // a model angle is rounded
  const row = column.radii.findIndex((r) => r >= radius - 1e-6);
  return row < 0 ? null : row;
}
/** The load at a radius; between two rows the smallest of both, as a short radius may be held back by strength. */
export function loadOf(column, radius) {
  const row = rowOf(column, radius);
  if (row === null) return null;
  return row && column.radii[row] - radius > 0.02 ? Math.min(column.loads[row - 1], column.loads[row]) : column.loads[row];
}

/** The columns that count for a boom length: its own, or both beside it when it lies between two. */
export function columnsOf(chart, length) {
  if (!chart.lengthParameter) return [0];
  const own = chart.columns.findIndex((c) => Math.abs(c.length - length) < 1e-6);
  if (own >= 0) return [own];
  const next = chart.columns.findIndex((c) => c.length > length);
  return next > 0 ? [next - 1, next] : [];
}
/** What the crane carries with these values of the model: { load, radius, columns, row }; load is null outside the chart. */
export function capacity(chart, values) {
  const radius = Math.round(values[chart.radiusParameter]) / 1000;
  const columns = columnsOf(chart, chart.lengthParameter ? values[chart.lengthParameter] / 1000 : null);
  const loads = columns.map((i) => loadOf(chart.columns[i], radius));
  const known = chartHolds(chart, values) && loads.length && loads.every((v) => v !== null);
  return { load: known ? Math.min(...loads) : null, radius, columns };
}
/** The boom lengths that carry a load at a radius, the shortest first. */
export const lengthsFor = (chart, load, radius) => chart.columns.map((c) => ({ length: c.length, load: loadOf(c, radius) })).filter((c) => c.load !== null && c.load >= load);
/** All radii of the chart, from near to far. */
export const radiiOf = (chart) => [...new Set(chart.columns.flatMap((c) => c.radii))].sort((a, b) => a - b);

/** The values that put the hook at a radius. `radiusAt` gives the radius in metres for an angle; a steeper boom comes closer. */
export function valuesFor(chart, length, radius, radiusAt) {
  const set = Object.fromEntries((chart.conditions ?? []).map((c) => [c.parameter, c.value]));
  if (chart.lengthParameter) set[chart.lengthParameter] = Math.round(length * 1000);
  if (!chart.angleParameter) return { ...set, [chart.radiusParameter]: Math.round(radius * 1000) };
  let [low, high] = chart.angles;
  for (let i = 0; i < 24; i += 1) { const middle = (low + high) / 2; if (radiusAt(set, middle) > radius) low = middle; else high = middle; }
  // Rounded up, so that the hook does not come out beyond the row.
  return { ...set, [chart.angleParameter]: Math.min(chart.angles[1], Math.ceil(high * 100) / 100) };
}
/** Values as the model takes them: a yes or no is no number there. */
export const forModel = (family, values) => Object.fromEntries(Object.entries(values).map(([name, v]) => [name, family.parameters.find((p) => p.name === name)?.kind === 'boolean' ? Boolean(v) : v]));
const bare = new WeakMap();
/** The component without what it draws, for when only its values count: many times faster. */
export const withoutShapes = (family) => { if (!bare.has(family)) bare.set(family, { ...family, graph: { ...family.graph, nodes: [] } }); return bare.get(family); };
