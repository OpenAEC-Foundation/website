// What a part weighs, for a bill of quantities: the exact volume of each piece
// times the density of its material. A piece whose material has no density, such
// as a recess, counts as nothing. A family can state its weight with a parameter
// named GrossWeight in IFC, for a shape that says nothing about its weight, such
// as a corrugated duct.
import { solidVolume } from './geometry.js';

export function quantitiesOf(family, { solids, values }, materials) {
  const stated = family.parameters.find((p) => p.ifc === 'GrossWeight');
  if (stated) return { mass: values[stated.name], parts: [], stated: true };
  const pieces = new Map();
  for (const solid of solids) {
    const density = materials.get(solid.material)?.density;
    if (!density) continue;
    const name = solid.id.replace(/-\d+$/, '');
    const piece = pieces.get(name) ?? { name, material: solid.material, count: 0, mass: 0 };
    piece.count += 1;
    piece.mass += (solidVolume(solid) * density) / 1e9;
    pieces.set(name, piece);
  }
  const parts = [...pieces.values()];
  return { mass: parts.reduce((sum, p) => sum + p.mass, 0), parts };
}
