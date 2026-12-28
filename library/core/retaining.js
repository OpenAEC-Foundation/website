// A wall of steel sheet piles, with what belongs to it: a capping, a waling of two channels
// and grout anchors. x runs along the wall, y points into the retained soil and z = 0 is the
// top of the capping, or of the piles when there is none.
import { reverse, uShape } from './profiles.js';

const rad = (degrees) => (degrees * Math.PI) / 180;

/** The piles of a wall next to each other: every other one is turned, so that the interlocks meet. */
export function pilesOf({ outline, shape }, count, width, height) {
  const ys = outline.map((p) => p[1]);
  const [low, high] = [Math.min(...ys), Math.max(...ys)];
  // A U pile has its locks in the middle of the wall: its flange lies half the height of the wall away.
  const edge = outline.filter((p) => p[0] < Math.min(...outline.map((q) => q[0])) + 20).map((p) => p[1]);
  const down = shape === 'U' && (Math.min(...edge) + Math.max(...edge)) / 2 > (low + high) / 2;
  const first = outline.map(([x, y]) => (shape === 'U' ? (down ? [-x, -y + height / 2 + low] : [x, y + height / 2 - high]) : [x, y]));
  // Half a turn keeps the direction of the outline; a mirrored one runs the other way round.
  const second = shape === 'U' ? first.map(([x, y]) => [-x, -y]) : first.map(([x, y]) => [-x, y]).reverse();
  return Array.from({ length: count }, (_, i) => {
    const at = (i - (count - 1) / 2) * width;
    return (i % 2 ? second : first).map(([x, y]) => [Math.round((x + at) * 100) / 100, Math.round(y * 100) / 100, 0]);
  });
}

const extrusion = (id, material, outline, x0, length, ifc, more = {}) => ({ kind: 'extrusion', id, material, outline, x0, length, views: true, part: { ifc }, ...more });
const loop = (points) => points.map(([y, z]) => [y, z, 0]);

/** Two channels on their side, web to web with a gap, against a face at y = face; their middle at z = middle. */
export function walingOf({ h, b, tw, tf, r, r2, slope }, gap, face, middle) {
  const [section] = uShape({ h, b, tw, tf, r, r2, slope });
  const back = Math.min(...section.map((p) => p[0]));
  // The channel stands with its web at the left; a quarter turn lays the web flat, flanges up.
  const upper = section.map(([x, y, bulge]) => [-y + face - h / 2, x - back + middle + gap / 2, bulge]);
  const lower = reverse(section.map(([x, y, bulge]) => [-y + face - h / 2, middle - gap / 2 - (x - back), -(bulge || 0)]));
  return [upper, lower];
}

/** A wall of sheet piles; `cap`, `waling` and `anchor` are left out when the wall has none. */
export function sheetWall(pile, { count, width, height, length, cap, waling, anchor }) {
  if (!Number.isInteger(count) || count < 2) throw new Error('needs two piles or more');
  const solids = [];
  const whole = count * width;
  const top = cap ? (cap.kind === 'concrete' ? cap.embed - cap.height : -cap.thickness) : 0;
  pilesOf(pile, count, width, height).forEach((outline, i) => solids.push(extrusion(`plank-${i + 1}`, 'staal', outline, top - length, length, 'IfcPile', { axis: 'z' })));
  if (cap?.kind === 'concrete') {
    if (!(cap.width > height)) throw new Error('the capping beam is narrower than the wall');
    // The beam is cast round the heads of the piles.
    solids.push(extrusion('deksloof', 'beton', loop([[-cap.width / 2, -cap.height], [cap.width / 2, -cap.height], [cap.width / 2, 0], [-cap.width / 2, 0]]), -whole / 2, whole, 'IfcBeam'));
  } else if (cap) {
    const [half, t] = [height / 2 + 15 + cap.thickness, cap.thickness];
    solids.push(extrusion('afdekkap', 'staal-thermisch-verzinkt', loop([[-half, -cap.height], [-half + t, -cap.height], [-half + t, -t], [half - t, -t], [half - t, -cap.height], [half, -cap.height], [half, 0], [-half, 0]]), -whole / 2, whole, 'IfcCovering'));
  }
  if (!waling) return solids;
  const face = -height / 2;
  const middle = -waling.depth;
  if (waling.depth < (cap?.height ?? 0) + waling.gap / 2 + waling.b) throw new Error('the waling runs into the capping');
  if (waling.depth + waling.b > length) throw new Error('the waling lies below the piles');
  walingOf(waling, waling.gap, face, middle).forEach((outline, i) => solids.push(extrusion(`gording-${i + 1}`, 'staal', outline, -whole / 2, whole, 'IfcBeam')));
  if (!anchor) return solids;
  const { angle, every, d, di, free, bond, grout, plate, thickness: t, nut } = anchor;
  if (!(angle >= 0 && angle <= 60)) throw new Error('the angle of the anchors must lie between 0 and 60 degrees');
  if (plate < waling.gap + 40) throw new Error('the anchor plate is smaller than the gap between the channels');
  if (!Number.isInteger(every) || every < 1) throw new Error('needs a whole number of piles between the anchors');
  const [cos, sin] = [Math.cos(rad(angle)), Math.sin(rad(angle))];
  // The anchor crosses the middle of the waling, and its plate lies on the outside of it.
  const outside = face - waling.h - t;
  const rise = (waling.h / 2 + t) * Math.tan(rad(angle));
  const half = 0.8 * d + 20;
  const seat = half * sin;
  const aim = [-angle, 90];
  const lies = (id, x, material, section, ifc, more = {}) => ({ kind: 'turn', id, material, section, part: { ifc }, aim, move: [x, outside, middle + rise], views: true, ...more });
  const tube = (from, to, outer, inner) => (inner > 0 ? [[from, inner / 2], [to, inner / 2], [to, outer / 2], [from, outer / 2]] : [[from, 0], [to, 0], [to, outer / 2], [from, outer / 2]]);
  const number = Math.max(1, Math.floor(count / every));
  for (let i = 0; i < number; i += 1) {
    const x = (i - (number - 1) / 2) * every * width;
    const name = (part) => `anker-${i + 1}-${part}`;
    solids.push(
      { kind: 'box', id: name('plaat'), material: 'staal', x0: x - plate / 2, x1: x + plate / 2, y0: outside, y1: outside + t, z0: middle + rise - plate / 2, z1: middle + rise + plate / 2, views: true, part: { ifc: 'IfcPlate' } },
      ...(angle > 0 ? [extrusion(name('wig'), 'staal', loop([[outside, middle + rise + half], [outside - 2 * half * cos * sin, middle + rise + half - 2 * half * cos * cos], [outside, middle + rise - half]]), x - half, 2 * half, 'IfcPlate')] : []),
      lies(name('moer'), x, 'staal', tube(-seat - nut, -seat, 1.75 * d, d), 'IfcMechanicalFastener', { sides: 6 }),
      lies(name('staaf'), x, 'staal', tube(-seat - nut - 60, free + bond, d, di), 'IfcTendonAnchor'),
      lies(name('grout'), x, 'mortel-cement', tube(free, free + bond, grout, d), 'IfcTendonAnchor'),
    );
  }
  return solids;
}
