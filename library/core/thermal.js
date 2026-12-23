// The heat resistance of build-ups and the U values of windows. Pure, so the
// checks and the page share it. Conductivities come from the library.
import { compose } from './detail.js';
import { flatten } from './geometry.js';
import { solve } from './heat.js';

/** Unventilated cavity of 25 mm or more, by the direction of the heat flow (ISO 6946, table 8). */
const CAVITY = { side: 0.18, up: 0.16, down: 0.21 };
/** Surface resistances by the direction of the heat flow (ISO 6946, table 7). */
const RSI = { side: 0.13, up: 0.1, down: 0.17 };
const RSE = 0.04;
/** Studs of a timber-frame layer where the detail gives no spacing. */
export const STUD_SPACING = 600;

/**
 * Rc of a build-up. `layers` come from buildUp, without the cladding. A layer of
 * insulation between studs has `stud: { width, conductivity }`; then the result is
 * the mean of the upper and lower limit of ISO 6946.
 */
export function rcOf(layers, properties, { direction = 'side', studs = new Map(), spacing = STUD_SPACING, rse = RSE } = {}) {
  const rows = layers.map((l) => {
    if (!l.material) return { ...l, resistance: CAVITY[direction] };
    const conductivity = properties.get(l.material)?.conductivity;
    if (!conductivity) throw new Error(`No conductivity for ${l.material}`);
    const stud = studs.get(l);
    return { ...l, conductivity, resistance: l.thickness / 1000 / conductivity, ...(stud ? { stud: { ...stud, share: stud.width / spacing, resistance: l.thickness / 1000 / stud.conductivity } } : {}) };
  });
  const between = RSI[direction] + rse;
  const plain = rows.reduce((sum, r) => sum + r.resistance, 0);
  const framed = rows.filter((r) => r.stud);
  if (!framed.length) return { rows, plain, rc: plain, U: 1 / (between + plain) };
  // The studs of all framed layers lie behind each other.
  const share = Math.max(...framed.map((r) => r.stud.share));
  const through = between + rows.reduce((sum, r) => sum + (r.stud?.resistance ?? r.resistance), 0);
  const upper = 1 / ((1 - share) / (between + plain) + share / through);
  const lower = between + rows.reduce((sum, r) => sum + (r.stud ? 1 / ((1 - share) / r.resistance + share / r.stud.resistance) : r.resistance), 0);
  const total = (upper + lower) / 2;
  return { rows, plain, share, upper, lower, rc: total - between, U: 1 / total };
}

/** The studs that belong to the insulation of a build-up: a timber section in the detail as deep as the layer. */
export function studsOf(layers, parts, properties) {
  const found = new Map();
  for (const layer of layers) {
    if (!layer.part || layer.part.component.group !== 'insulation') continue;
    const timber = parts.find((p) => p.component.type.includes('/houten-deel/') && p.component.group === 'timber' && Math.max(p.values.b, p.values.h) === layer.thickness);
    if (timber) found.set(layer, { width: Math.min(timber.values.b, timber.values.h), material: timber.profiles[0].material, conductivity: properties.get(timber.profiles[0].material).conductivity });
  }
  return found;
}

/** By the use of a build-up: direction of the heat, resistance outside, and what the Dutch building code asks of new buildings. */
const USES = { facade: ['side', 0.13, 4.7], band: ['side', 0.13, null], roof: ['up', 0.04, 6.3], ground: ['down', 0, 3.7], 'inner-floor': ['up', 0.1, null], 'inner-wall': ['side', 0.13, null] };

/** The Rc of a build-up of a detail, with its studs and the value the Bbl asks for; null where both sides are outside. The cladding must be left out of `layers`. */
export function heatOfBuildUp(use, layers, parts, properties) {
  if (use === 'outside') return null;
  if (!USES[use]) throw new Error(`${use} is not a use of a build-up`);
  const [direction, rse, asked] = USES[use];
  return { ...rcOf(layers, properties, { direction, rse, studs: studsOf(layers, parts, properties) }), asked };
}

const boxOf = (part) => {
  const points = part.profiles.flatMap((p) => p.loops.flatMap((l) => flatten(l, 8)));
  const [xs, ys] = [points.map((p) => p[0]), points.map((p) => p[1])];
  return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
};

/** ISO 10077-2 puts a panel in the place of the glass, so the pane itself plays no part in Uf. */
const PANEL = 0.035;
const PANE_RESISTANCE = 0.17;
/** The visible panel; the standard asks for 190 mm at least. */
const VISIBLE = 250;

/**
 * Uf of every window in a detail: the frame around each pane, solved on its own.
 * What touches the building lets no heat through. The pane must run to an edge.
 */
export const framesOf = (detail, families, properties, mesh) => framesIn(detail, compose(detail, families), properties, mesh);
export function framesIn(detail, parts, properties, { fine = 1.5, coarse = 15 } = {}) {
  const frames = parts.filter((p) => p.component.group === 'frame' && !p.component.type.includes('stelkozijn')).map((p) => ({ part: p, box: boxOf(p) }));
  return parts.filter((p) => p.component.group === 'glass').map((pane) => {
    const glass = boxOf(pane);
    // Along the pane, and across it from inside to outside.
    const along = glass[2] - glass[0] > glass[3] - glass[1] ? 0 : 1;
    const across = 1 - along;
    const touching = [];
    let grown = true;
    const boxes = [glass];
    while (grown) {
      grown = false;
      for (const f of frames) {
        if (touching.includes(f) || !boxes.some((b) => [0, 1].every((k) => f.box[k] <= b[k + 2] + 3 && f.box[k + 2] >= b[k] - 3))) continue;
        touching.push(f); boxes.push(f.box); grown = true;
      }
    }
    if (!touching.length) throw new Error(`${pane.component.path}: a pane without a frame`);
    const middle = (b) => (b[along] + b[along + 2]) / 2;
    const depth = (glass[across] + glass[across + 2]) / 2;
    const forward = middle(glass) > touching.reduce((sum, f) => sum + middle(f.box), 0) / touching.length ? 1 : -1;
    const u = (v) => v * forward;
    const from = Math.min(...touching.flatMap(({ box }) => [u(box[along]), u(box[along + 2])]));
    // How far the frame reaches over the pane, on each of its faces.
    const reach = [glass[across], glass[across + 2]].map((face, side) => Math.max(...touching.filter(({ box }) => (side ? box[across + 2] > face + 1 : box[across] < face - 1)).flatMap(({ part }) => part.profiles.flatMap((p) => p.loops.flatMap((l) => flatten(l, 8)))
      .filter((p) => (side ? p[across] > face - 0.5 : p[across] < face + 0.5)).map((p) => u(p[along]))), -Infinity)).filter(Number.isFinite);
    const to = Math.max(...reach);
    const width = to - from;
    const end = to + VISIBLE;
    const point = (a, c) => (along ? [c, a * forward] : [a * forward, c]);
    const start = Math.min(u(glass[along]), u(glass[along + 2]));
    const box = (a0, c0, a1, c1) => { const [p, q] = [point(a0, c0), point(a1, c1)]; return { x0: Math.min(p[0], q[0]), y0: Math.min(p[1], q[1]), x1: Math.max(p[0], q[0]), y1: Math.max(p[1], q[1]) }; };
    const panel = [point(start, glass[across]), point(end, glass[across]), point(end, glass[across + 2]), point(start, glass[across + 2])];
    const all = touching.map((f) => f.box);
    const [low, high] = [Math.min(...all.map((b) => b[across])) - 20, Math.max(...all.map((b) => b[across + 2])) + 20];
    // Which side of the pane is inside follows from the air zones of the detail.
    const inner = detail.heat?.zones.find((z) => z.side === 'inside');
    const insideLow = inner ? [(inner.x0 + inner.x1) / 2, (inner.y0 + inner.y1) / 2][across] < depth : true;
    const zones = [
      { ...box(from, low, end, glass[across]), temperature: insideLow ? 20 : 0, resistance: insideLow ? 0.13 : 0.04 },
      { ...box(from, glass[across + 2], end, high), temperature: insideLow ? 0 : 20, resistance: insideLow ? 0.04 : 0.13 },
    ];
    const model = [{ loops: [panel], conductivity: PANEL }, ...touching.flatMap(({ part }) => part.profiles.filter((p) => !p.open).map((p) => ({ loops: p.loops.map((l) => flatten(l, 16)), conductivity: properties.get(p.material).conductivity })))];
    const result = solve({ parts: model, zones, fine, coarse });
    const L2D = Math.abs(result.flow[0]) / 20;
    const Up = 1 / (PANE_RESISTANCE + (glass[across + 2] - glass[across]) / 1000 / PANEL);
    // `edge` is the outer side of the frame, `hidden` how much of it lies behind a reveal at `at`.
    return { pane: pane.component.id, edge: from * forward, hidden: (at) => u(at) - from, parts: touching.map((f) => f.part.component.id), width, L2D, balance: Math.abs(result.flow[0] + result.flow[1]) / Math.abs(result.flow[0]), Uf: (L2D - Up * VISIBLE / 1000) / (width / 1000) };
  });
}

/** Uw of a window with one pane, with the same frame all round (ISO 10077-1). Sizes in mm. */
export function uwOf({ width, height, frame, Ug, Uf, psi }) {
  const [w, h] = [width - 2 * frame, height - 2 * frame].map((v) => v / 1000);
  if (!(w > 0 && h > 0)) throw new Error('The frame leaves no room for glass');
  const whole = (width * height) / 1e6;
  const glass = w * h;
  return { Uw: (glass * Ug + (whole - glass) * Uf + 2 * (w + h) * psi) / whole, glass, edge: 2 * (w + h), around: 2 * (width + height) / 1000, whole };
}

/** Leak in dm3/s at 10 Pa of a joint: `rate` in m3/(h m) at `pressure` Pa, with the usual exponent of 2/3. */
export const leakOf = ({ rate, pressure }, length) => (rate * (10 / pressure) ** (2 / 3) * length) / 3.6;
