// A support that carries the brick outer leaf of a cavity wall: an angle under the bricks,
// brackets of two cheeks and a back plate, and the fixing in the structure. x runs along the
// facade, the face of the structure is y = 0 with the cavity at y < 0, and the bricks stand on z = 0.
const loop = (points) => points.map(([y, z, bulge = 0]) => [y, z, bulge]);
const extrusion = (id, material, outline, x0, length, ifc) => ({ kind: 'extrusion', id, material, outline: loop(outline), x0, length, views: true, part: { ifc } });
const box = (id, material, [x0, x1], [y0, y1], [z0, z1], ifc) => ({ kind: 'box', id, material, x0, x1, y0, y1, z0, z1, part: { ifc } });
const QUARTER = Math.tan(Math.PI / 8);
// Nut: width across flats and height; washer: outside diameter and thickness (ISO 4032 and ISO 7089).
const NUTS = { 12: [18, 10.8, 24, 2.5], 16: [24, 14.8, 30, 3] };
// Cast-in channel: height, depth, wall and the mouth.
const RAILS = { 12: [38, 17, 3, 18], 16: [50, 30, 3, 22] };

/** Where the brackets stand: as far apart as asked at most, with the same distance to both ends. */
export function bracketsAt(length, spacing, end) {
  const clear = length - 2 * end;
  if (clear < 0) throw new Error('the length is too short for a bracket');
  const bays = Math.max(1, Math.ceil(clear / spacing - 1e-9));
  return clear < 1 ? [length / 2] : Array.from({ length: bays + 1 }, (_, i) => end + (i * clear) / bays);
}

/**
 * `cavity` from the bricks to the structure, `below` how far the underside of the structure lies above
 * the bearing, `leg` and `upright` the legs of the angle and `t` its thickness, `rise` from the
 * underside of the structure to the fixing, `web` the width of a bracket, `plate` its thickness.
 */
export function shelfAngle({ length, cavity, below, leg, upright, t, rise, web, plate, spacing, end, bolt, embed, fixing, material }) {
  if (!NUTS[bolt]) throw new Error(`no fixing M${bolt}`);
  if (!['rail', 'anchor'].includes(fixing)) throw new Error(`unknown fixing "${fixing}"`);
  const [sw, k, washer, tw] = NUTS[bolt];
  const front = t - cavity;
  if (front > -60) throw new Error('the cavity is too narrow for a bracket');
  if (web - 2 * plate < sw + 4) throw new Error('the bracket is too narrow for the nut');
  const middle = below + rise;
  const top = middle + 45;
  if (upright > top - 10) throw new Error('the angle is higher than the bracket');
  const press = below + 44;
  if (middle - press < 40) throw new Error('the fixing lies too close to the pressure bolt');
  const steel = 'IfcPlate';
  const solids = [extrusion('hoeklijn', material, [
    [-cavity - leg, -t], [-cavity - t, -t, QUARTER], [front, t], [front, upright], [-cavity, upright], [-cavity, t, -QUARTER], [-cavity - t, 0], [-cavity - leg, 0],
  ], 0, length, 'IfcMember')];
  // Below the structure the cheek keeps clear of it.
  const back = below > 20 ? [[Math.min(front + 70, -5), 8], [Math.min(front + 70, -5), below - 15], [-1, below + 12]] : [[-1, below + 12]];
  const cheek = [[front, 8], ...(below > 20 ? [] : [[-25, 8]]), ...back, [-1, top], [-Math.min(45, -front - 10), top], [front, Math.min(upright + 15, top - 5)]];
  bracketsAt(length, spacing, end).forEach((x, i) => {
    const n = i + 1;
    const [a, b] = [x - web / 2, x + web / 2];
    const inside = [a + plate, b - plate];
    const turn = (id, section, more = {}) => ({ kind: 'turn', id: `${id}-${n}`, material, section, quarter: true, move: [x, 0, 0], part: { ifc: 'IfcMechanicalFastener' }, ...more });
    const at = (z) => ({ move: [x, 0, z] });
    solids.push(
      extrusion(`wang-${2 * n - 1}`, material, cheek, a, plate, steel), extrusion(`wang-${2 * n}`, material, cheek, b - plate, plate, steel),
      box(`rugplaat-${n}`, material, inside, [-1 - plate, -1], [press + 22, top], steel),
      box(`stelplaat-${n}`, material, [inside[0] + 1, inside[1] - 1], [-6 - plate, -1 - plate], [middle - 20, middle + 20], steel),
      // The pressure bolt keeps the bracket upright against the structure.
      box(`drukplaat-${n}`, material, inside, [-34, -28], [press - 15, press + 15], steel),
      turn('drukbout', [[-46, 0], [0, 0], [0, 6], [-46, 6]], at(press)),
      turn('drukmoer', [[-28, 6], [-17.2, 6], [-17.2, 18 / Math.sqrt(3)], [-28, 18 / Math.sqrt(3)]], { sides: 6, ...at(press) }),
    );
    const face = -6 - plate;
    solids.push(
      turn('ring', [[face - tw, bolt / 2], [face, bolt / 2], [face, washer / 2], [face - tw, washer / 2]], at(middle)),
      turn('moer', [[face - tw - k, bolt / 2], [face - tw, bolt / 2], [face - tw, sw / Math.sqrt(3)], [face - tw - k, sw / Math.sqrt(3)]], { sides: 6, ...at(middle) }),
      turn(fixing === 'rail' ? 'hamerkopbout' : 'anker', [[face - tw - k - 6, 0], [fixing === 'rail' ? 8 : embed, 0], [fixing === 'rail' ? 8 : embed, bolt / 2], [face - tw - k - 6, bolt / 2]], at(middle)),
      ...(fixing === 'rail' ? [box(`hamerkop-${n}`, material, [x - bolt, x + bolt], [3.5, 3.5 + bolt / 2], [middle - bolt * 0.6 - 3, middle + bolt * 0.6 + 3], 'IfcMechanicalFastener')] : []),
    );
  });
  if (fixing === 'rail') {
    const [h, d, s, mouth] = RAILS[bolt];
    const [half, lip] = [h / 2, mouth / 2];
    solids.push(extrusion('ankerrail', material, [[0, middle - half], [d, middle - half], [d, middle + half], [0, middle + half], [0, middle + lip], [s, middle + lip], [s, middle + half - s], [d - s, middle + half - s], [d - s, middle - half + s], [s, middle - half + s], [s, middle - lip], [0, middle - lip]], 0, length, 'IfcDiscreteAccessory'));
  }
  return solids;
}
