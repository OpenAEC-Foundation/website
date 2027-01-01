// The rules of NLCS without the page: the name of a layer, its pen, and how a line type and a hatch
// are laid out. Lengths are millimetres on paper and y points up.

/** Status X, discipline XX and main group AL only go together. */
export function layerName(object, { status, discipline, element = 'G' }) {
  const [s, d] = object.discipline === 'XX' ? ['X', 'XX'] : [status, discipline];
  const elements = object.elements ?? [];
  const last = elements.includes(element) ? element : elements[0];
  return [s, d, object.code, last].filter(Boolean).join('-');
}
/** The pen for a status; one that is shown as another status takes its pen. */
export function penOf(object, status, statuses) {
  const shown = object.discipline === 'XX' ? 'B' : statuses.find((s) => s.code === status)?.shownAs ?? status;
  return object.pens.find((p) => p.statuses.includes(shown));
}

/** A line type from 0 to `width`: its dashes, dots, and the shapes and texts with their place. */
export function layLine(pieces, width) {
  const [dashes, marks] = [[], []];
  const whole = pieces.reduce((n, p) => n + Math.abs(p.length ?? 0), 0);
  if (!pieces.length || !(whole > 0)) return { dashes: [[0, width]], marks };
  let at = 0;
  while (at < width) {
    for (const piece of pieces) {
      if (at >= width && piece.length !== undefined) break;
      if (piece.length === undefined) { if (at < width) marks.push({ ...piece, at }); continue; }
      if (piece.length >= 0) dashes.push([at, Math.min(width, at + piece.length)]);
      at += Math.abs(piece.length);
    }
  }
  return { dashes, marks };
}

const LIMIT = 6000;
/** The pieces of line of a hatch inside a rectangle from 0, 0 to w, h. */
export function layHatch(families, w, h) {
  const found = [];
  const corners = [[0, 0], [w, 0], [w, h], [0, h]];
  for (const { angle, base, step, dashes } of families) {
    const a = (angle * Math.PI) / 180;
    const [cos, sin] = [Math.cos(a), Math.sin(a)];
    const along = corners.map(([x, y]) => (x - base[0]) * cos + (y - base[1]) * sin);
    const across = corners.map(([x, y]) => -(x - base[0]) * sin + (y - base[1]) * cos);
    if (!step[1]) continue;
    const [first, last] = [Math.min(...across) / step[1], Math.max(...across) / step[1]].sort((p, q) => p - q);
    const period = (dashes ?? []).reduce((n, d) => n + Math.abs(d), 0);
    for (let k = Math.ceil(first); k <= last && found.length < LIMIT; k += 1) {
      const place = (u) => [base[0] + u * cos - k * step[1] * sin, base[1] + u * sin + k * step[1] * cos];
      const [from, to] = [Math.min(...along), Math.max(...along)];
      if (!(period > 0)) { found.push([place(from), place(to)]); continue; }
      let u = k * step[0] + Math.floor((from - k * step[0]) / period) * period;
      while (u < to && found.length < LIMIT) for (const d of dashes) { if (d >= 0) found.push([place(u), place(u + Math.max(d, 0.02 * period))]); u += Math.abs(d); }
    }
  }
  return found;
}
/** How wide a sample must be to show the pattern a few times. */
export function hatchWidth(families) {
  const steps = families.map((f) => Math.max(Math.abs(f.step[1]), (f.dashes ?? []).reduce((n, d) => n + Math.abs(d), 0) / 2)).filter((s) => s > 0);
  return Math.min(4000, Math.max(24, 4 * Math.max(...steps, 0)));
}

// --- Files for a drawing program ------------------------------------------------------------------
const EOL = '\r\n';
export const linFile = (standard) => [`;; NLCS ${standard.version}, DigiGO, ${standard.licence}. ${standard.uri}`, ...standard.linetypes.filter((l) => l.definition).flatMap((l) => [`*${l.name},${l.name}`, l.definition])].join(EOL) + EOL;
export const patFile = (standard) => [`;; NLCS ${standard.version}, DigiGO, ${standard.licence}. ${standard.uri}`, ...standard.hatches.flatMap((h) => [`*${h.name},${h.description}`, ...h.lines.map((l) => [l.angle, ...l.base, ...l.step, ...(l.dashes ?? [])].join(','))])].join(EOL) + EOL;
/** All layers of a status and discipline as a table; a comma in a name puts it between quotes. */
export function csvFile(standard, choice) {
  const cell = (v) => (/[;"\n]/.test(String(v)) ? `"${String(v).replaceAll('"', '""')}"` : String(v));
  const rows = standard.objects.flatMap((o) => { const pen = penOf(o, choice.status, standard.statuses); return pen ? [...new Set((o.elements ?? ['']).map((element) => layerName(o, { ...choice, element })))].map((name) => [name, pen.colour, pen.lineweight, pen.linetype]) : []; });
  return `\uFEFF${[['laag', 'kleur', 'lijndikte_mm', 'lijntype'], ...rows].map((r) => r.map(cell).join(';')).join(EOL)}${EOL}`;
}
