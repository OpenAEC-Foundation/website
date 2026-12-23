// Hatches of a drawing standard. A hatch is a tile with marks, in millimetres
// on paper with y down, laid side by side, scaled and then turned clockwise by
// its angle. For drawing, a hatch of whole lines is easier as line families:
// parallel lines at a fixed distance, with y up.
import { NAMES } from './views.js';

const near = (a, b) => Math.abs(a - b) < 1e-9;

/**
 * The line families of a hatch whose marks are all lines that cross the whole
 * tile; null when the hatch has other marks, which only a tile can draw.
 * Angles in degrees, counter-clockwise with y up; lengths in millimetres on paper.
 */
export function familiesOf(hatch) {
  const [w, h] = hatch.tile;
  const [sx, sy] = hatch.scale ?? [1, 1];
  if (!near(sx, sy)) return null;
  const turn = (hatch.angle * Math.PI) / 180;
  const families = [];
  for (const mark of hatch.marks) {
    if (mark.kind !== 'line' || mark.points.length !== 2) return null;
    const [[x1, y1], [x2, y2]] = mark.points;
    const [dx, dy] = [x2 - x1, y2 - y1];
    // The distance between the repeats of a line that runs through every tile.
    let period;
    if (near(dx, 0) && near(Math.abs(dy), h)) period = w;
    else if (near(dy, 0) && near(Math.abs(dx), w)) period = h;
    else if (near(Math.abs(dx), w) && near(Math.abs(dy), h)) period = (w * h) / Math.hypot(w, h);
    else return null;
    // Turned clockwise on paper with y down, which is the same angle with the sign changed when y is up.
    const place = ([x, y]) => [sx * (x * Math.cos(turn) - y * Math.sin(turn)), -sx * (x * Math.sin(turn) + y * Math.cos(turn))];
    const angle = -((Math.atan2(dy, dx) + turn) * 180) / Math.PI;
    families.push({ angle: Number((((angle % 180) + 180) % 180).toFixed(6)), base: place([x1, y1]).map((v) => Number(v.toFixed(6)) + 0), spacing: Number((period * sx).toFixed(6)), width: mark.width });
  }
  return families.length ? families : null;
}

/**
 * The lines of line families over a rectangle, each as two points; the caller
 * clips them to the hatched area. `scale` is drawing units per millimetre on paper.
 */
export function linesOver(families, { x0, y0, x1, y1 }, scale = 1) {
  const lines = [];
  const centre = [(x0 + x1) / 2, (y0 + y1) / 2];
  const reach = Math.hypot(x1 - x0, y1 - y0) / 2;
  for (const { angle, base, spacing } of families) {
    const t = (angle * Math.PI) / 180;
    const [ux, uy] = [Math.cos(t), Math.sin(t)];
    const [nx, ny] = [-uy, ux];
    const step = spacing * scale;
    if (!(step > 0) || (2 * reach) / step > 4000) continue;
    // Distance from the base line to the centre, along the normal.
    const offset = (centre[0] - base[0] * scale) * nx + (centre[1] - base[1] * scale) * ny;
    const first = Math.ceil((offset - reach) / step);
    const last = Math.floor((offset + reach) / step);
    for (let k = first; k <= last; k += 1) {
      const d = k * step - offset;
      const [px, py] = [centre[0] + d * nx, centre[1] + d * ny];
      lines.push([[px - reach * ux, py - reach * uy], [px + reach * ux, py + reach * uy]]);
    }
  }
  return lines;
}

/**
 * The line families of a hatch for one hatched area, in drawing units. A hatch
 * that fits the thickness, as insulation does, is one zigzag from face to face:
 * each line starts where the one before it ends, whatever the thickness. The
 * lines of a board run `across` it, those of wood cut lengthwise `along` it. Any
 * other hatch keeps its direction; `scale` is drawing units per millimetre on paper.
 */
export function familiesFor(hatch, { x0, y0, x1, y1 }, scale = 1) {
  const flat = y1 - y0 <= x1 - x0;
  // Lines along or across a layer lie evenly about its middle.
  if (hatch.fit === 'along' || hatch.fit === 'across') return hatch.families.map((f) => ({ ...f, angle: (hatch.fit === 'along') === flat ? 0 : 90, base: [(x0 + x1) / 2, (y0 + y1) / 2], spacing: f.spacing * scale }));
  if (hatch.fit !== 'thickness') return hatch.families.map((f) => ({ ...f, base: f.base.map((v) => v * scale), spacing: f.spacing * scale }));
  const thickness = flat ? y1 - y0 : x1 - x0;
  // The angle of the lines with the faces: the sharp one of the hatch's own lines.
  const lean = Math.min(...hatch.families.map((f) => (f.angle > 90 ? 180 - f.angle : f.angle)));
  // A line and the one that leans the other way take up one tooth of the zigzag together.
  const spacing = 2 * thickness * Math.cos((lean * Math.PI) / 180);
  const turn = flat ? 0 : 90;
  return [lean, 180 - lean].map((angle) => ({ angle: angle + turn, base: [x0, y0], spacing }));
}

/**
 * The marks of a hatch that only a tile can draw, laid over a rectangle: lists
 * of points, in drawing units with y up; one point is a dot. A hatch that fits
 * the thickness gets a tile as high as the layer. The caller clips them.
 */
export function marksOver(hatch, { x0, y0, x1, y1 }, scale = 1) {
  if (hatch.angle) return [];
  const flat = y1 - y0 <= x1 - x0;
  const fit = hatch.fit === 'thickness';
  const [sx, sy] = fit ? Array(2).fill((flat ? y1 - y0 : x1 - x0) / hatch.tile[1]) : hatch.scale.map((v) => Math.abs(v) * scale);
  const [w, h] = [hatch.tile[0] * sx, hatch.tile[1] * sy];
  if (!(w > 0 && h > 0) || ((x1 - x0) / w) * ((y1 - y0) / h) > 4000) return [];
  const upright = fit && !flat;
  const [across, up] = upright ? [y1 - y0, x1 - x0] : [x1 - x0, y1 - y0];
  // A layer keeps its marks where they are on the paper; one that fits starts at its own corner.
  const [ox, oy] = fit ? [0, 0] : [Math.floor(x0 / w) * w - x0, Math.floor(y0 / h) * h - y0];
  const shapes = hatch.marks.flatMap((m) => (m.kind === 'line' ? [m.points] : m.kind === 'dots' ? m.points.map((p) => [p]) : []));
  const out = [];
  for (let u = ox; u < across - 1e-6; u += w) for (let v = oy; v < up - 1e-6; v += h) {
    for (const shape of shapes) {
      const placed = shape.map(([x, y]) => [u + x * sx, v + (hatch.tile[1] - y) * sy]);
      if (placed.every((p) => p[0] < 0 || p[0] > across || p[1] < 0 || p[1] > up)) continue;
      out.push(placed.map(([p, q]) => (upright ? [x0 + q, y0 + p] : [x0 + p, y0 + q])));
    }
  }
  return out;
}

/** The hatch that the pattern of a material names, with whatever marks it has. */
export function hatchOf(material, hatches) {
  const sign = /^NEN47_(\d+a?)_/.exec(material?.pattern ?? '')?.[1];
  return (sign && (hatches?.get(`nen47-${sign}`) ?? hatches?.get(`openaec-${sign}`))) || null;
}

/**
 * How a cut through a family is shown: steel is solid black; another material
 * gets the hatch its pattern names ("NEN47_17_isolatie" is sign 17 of NEN 47),
 * when that hatch has line families. `hatches` maps a hatch key to its hatch.
 */
export function sectionStyle(family, values, materials, hatches) {
  const name = values?.material ?? family.identity.material;
  const material = materials?.get(NAMES[name] ?? name);
  const sign = /^NEN47_(\d+a?)_/.exec(material?.pattern ?? '')?.[1];
  if (name === 'steel' || sign === '18') return { solid: [0, 0, 0] };
  // Wood cut lengthwise has a sign of its own.
  const hatch = sign && hatches?.get(`nen47-${values?.grain === 'along' && ['12', '13'].includes(sign) ? 14 : sign}`);
  return {
    ...(hatch?.families ? { hatch: { key: hatch.key, families: hatch.families, ...(hatch.fit ? { fit: hatch.fit } : {}) } } : {}),
    // Black on anything but steel means that the material has no colour of its own.
    ...(material?.colour?.some(Boolean) ? { fill: material.colour } : {}),
  };
}

/** What a part that is cut looks like by its own material: solid black for steel, else in the colour of the material. */
function lookOf(name, family, materials) {
  const { solid, fill } = sectionStyle(family, { material: name }, materials);
  return solid ? { solid: true } : fill ? { fill } : {};
}

/**
 * Every part of a section gets the colour of its own material, as the coloured
 * hatches of the library have it. A frame profile or a built-up wall or floor
 * joins several materials, so there each part gets its own hatch as well.
 */
export function hatchParts(result, family, materials, hatches) {
  const layered = ['walls', 'systems', 'track', 'paving'].includes(family.identity.category) && new Set(result.profiles.map((p) => p.material)).size > 1;
  const own = layered || family.identity.category === 'windows';
  const hatchFor = (p) => (own && !p.hatch ? { hatch: (p.plain ? null : sectionStyle(family, { material: p.material, grain: p.grain }, materials, hatches).hatch) ?? null } : {});
  return {
    ...result,
    profiles: result.profiles.map((p) => (p.open || !p.material ? p : { ...p, ...(p.solid ? {} : lookOf(p.material, family, materials)), ...hatchFor(p) })),
    solids: result.solids.map((s) => ({ ...s, cut: lookOf(s.material, family, materials) })),
  };
}
