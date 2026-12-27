// A building system in the form that Open BIM Suite reads as a type of its own, "openaec::systemtype":
// a face with a grid, members on its lines and panels between them, and layers on either side. It is a
// plainer form than that of the library. What it cannot hold stays in the library's own keys on the same
// node. Sizes here are in metres; what lies outside or above is positive.

/** Materials by the key they have in Open BIM Suite, with their names in Dutch, English, German and French. */
const MATERIALS = {
  concrete: [['beton', 'concrete', 'Beton', 'béton'], 'concrete', [185, 185, 185]],
  'precast-concrete': [['prefab beton', 'precast concrete', 'Betonfertigteil', 'béton préfabriqué'], 'concrete', [190, 190, 186]],
  'hollow-core-concrete': [['kanaalplaat', 'hollow-core slab', 'Spannbeton-Hohldiele', 'dalle alvéolée'], 'concrete', [185, 185, 185]],
  'topping-concrete': [['opstort', 'structural topping', 'Aufbeton', 'béton de clavetage'], 'concrete', [196, 196, 192]],
  brick: [['metselwerk', 'brickwork', 'Mauerwerk', 'maçonnerie'], 'brick', [205, 140, 115]],
  'sand-lime': [['kalkzandsteen', 'sand-lime brick', 'Kalksandstein', 'brique silico-calcaire'], 'sand-lime', [225, 220, 205]],
  insulation: [['isolatie', 'insulation', 'Dämmung', 'isolant'], 'insulation', [240, 225, 150]],
  'insulation-pir': [['isolatie PIR', 'PIR insulation', 'PIR-Dämmung', 'isolant PIR'], 'insulation', [240, 225, 150]],
  'insulation-eps': [['isolatie EPS', 'EPS insulation', 'EPS-Dämmung', 'isolant PSE'], 'insulation', [240, 240, 240]],
  'mineral-wool': [['minerale wol', 'mineral wool', 'Mineralwolle', 'laine minérale'], 'insulation', [236, 214, 120]],
  timber: [['hout', 'timber', 'Holz', 'bois'], 'timber', [205, 165, 115]],
  hardwood: [['hardhout', 'hardwood', 'Hartholz', 'bois feuillu'], 'timber', [150, 100, 65]],
  clt: [['kruislaaghout', 'cross-laminated timber', 'Brettsperrholz', 'bois lamellé-croisé'], 'timber', [214, 178, 128]],
  'timber-cladding': [['houten gevelbekleding', 'timber cladding', 'Holzverschalung', 'bardage bois'], 'timber', [205, 165, 115]],
  plywood: [['multiplex', 'plywood', 'Sperrholz', 'contreplaqué'], 'timber', [222, 196, 150]],
  mdf: [['MDF', 'MDF', 'MDF', 'MDF'], 'timber', [190, 160, 120]],
  'gypsum-board': [['gipsplaat', 'gypsum board', 'Gipskartonplatte', 'plaque de plâtre'], 'gypsum', [240, 240, 236]],
  'mineral-fibre': [['mineraalvezel', 'mineral fibre', 'Mineralfaser', 'fibre minérale'], 'generic', [238, 238, 232]],
  steel: [['staal', 'steel', 'Stahl', 'acier'], 'steel', [95, 100, 110]],
  'galvanised-steel': [['verzinkt staal', 'galvanised steel', 'verzinkter Stahl', 'acier galvanisé'], 'steel', [176, 182, 188]],
  'stainless-steel': [['roestvast staal', 'stainless steel', 'Edelstahl', 'acier inoxydable'], 'steel', [200, 205, 210]],
  aluminium: [['aluminium', 'aluminium', 'Aluminium', 'aluminium'], 'generic', [196, 200, 206]],
  zinc: [['zink', 'zinc', 'Zink', 'zinc'], 'generic', [150, 160, 168]],
  glass: [['glas', 'glass', 'Glas', 'verre'], 'generic', [160, 200, 225]],
  'roof-tile': [['dakpannen', 'roof tiles', 'Dachziegel', 'tuiles'], 'brick', [165, 85, 60]],
  'concrete-roof-tile': [['betonpannen', 'concrete roof tiles', 'Betondachsteine', 'tuiles en béton'], 'generic', [88, 90, 94]],
  'natural-stone': [['natuursteen', 'natural stone', 'Naturstein', 'pierre naturelle'], 'generic', [150, 150, 145]],
  asphalt: [['asfalt', 'asphalt', 'Asphalt', 'enrobé'], 'generic', [70, 70, 72]],
  sand: [['zand', 'sand', 'Sand', 'sable'], 'generic', [225, 205, 155]],
  gravel: [['grind', 'gravel', 'Kies', 'gravier'], 'generic', [170, 165, 155]],
  earth: [['grond', 'earth', 'Erdreich', 'terre'], 'generic', [150, 115, 80]],
  textile: [['textiel', 'textile', 'Textil', 'textile'], 'generic', [200, 190, 175]],
  plastic: [['kunststof', 'plastic', 'Kunststoff', 'plastique'], 'generic', [225, 225, 225]],
  mortar: [['mortel', 'mortar', 'Mörtel', 'mortier'], 'generic', [228, 224, 212]],
  grout: [['voegmortel', 'grout', 'Fugenmörtel', 'coulis'], 'generic', [210, 208, 200]],
  sealant: [['kit', 'sealant', 'Dichtstoff', 'mastic'], 'generic', [110, 110, 110]],
  air: [['spouw', 'air cavity', 'Luftschicht', "lame d'air"], 'air', [175, 182, 195]],
  generic: [['algemeen', 'generic', 'allgemein', 'générique'], 'generic', [175, 182, 195]],
};
const KEYS = [
  [/^beton-prefab$/, 'precast-concrete'], [/^beton/, 'concrete'], [/^kalkzandsteen/, 'sand-lime'], [/^metselwerk/, 'brick'], [/^mortel/, 'mortar'],
  [/^isolatie-(steen|glas)wol/, 'mineral-wool'], [/^isolatie-pir/, 'insulation-pir'], [/^isolatie-eps/, 'insulation-eps'], [/^isolatie/, 'insulation'],
  [/^hout.*multiplex/, 'plywood'], [/^hout.*mdf/, 'mdf'], [/^hout-plaatmateriaal/, 'plywood'], [/^hout-vuren-clt/, 'clt'], [/^hout-(eiken|merbau|beuken)/, 'hardwood'], [/^hout/, 'timber'],
  [/^gips/, 'gypsum-board'], [/^staal-thermisch/, 'galvanised-steel'], [/^staal-rvs/, 'stainless-steel'], [/^staal/, 'steel'], [/^metaal-zink/, 'zinc'], [/^metaal/, 'aluminium'],
  [/^glas$/, 'glass'], [/^natuursteen/, 'natural-stone'], [/^keramiek/, 'roof-tile'], [/asfalt/, 'asphalt'], [/zand/, 'sand'], [/grind|split/, 'gravel'], [/grond$/, 'earth'], [/^textiel/, 'textile'], [/^(kunststof|epdm)/, 'plastic'],
];
/** The key that a material of the library has in Open BIM Suite. */
export const keyOf = (material) => KEYS.find(([name]) => name.test(material ?? ''))?.[1] ?? 'generic';
export const materialNode = (key) => { const [[nl, en, de, fr], hatch, colour] = MATERIALS[key]; return { key, names: { nl, en, de, fr }, hatch, colour }; };

const m = (mm) => Math.round(mm * 1e3) / 1e6;
// A layer without joints has a grid larger than any wall.
const WHOLE = 50;
const LEAST = 0.0001;
const PATTERNS = { stretcher: 'running_bond', stack: 'stack', raking: 'quarter', english: 'english', cross: 'english_cross', flemish: 'flemish', running: 'running_bond', herringbone: 'running_bond' };
const grid = (bay, row, pattern) => ({ bay: bay || WHOLE, row: row || WHOLE, ...(pattern && pattern !== 'stack' ? { pattern } : {}) });
const panels = (material, thickness) => ({ material: material ? keyOf(material) : 'air', thickness: Math.max(LEAST, m(thickness)) });
const members = (width, depth, material, more = {}) => ({ width: Math.max(LEAST, m(width)), depth: Math.max(LEAST, m(depth)), material, ...more });
const PLATES = { bottom_plates: 1, top_plates: 1 };

/** One layer of a build-up of the library: its depth, and what the suite calls it. */
function layerOf(layer, upright) {
  const t = layer.thickness;
  if (layer.kind === 'gap') return { t, grid: grid(), panels: panels(null, t) };
  if (layer.kind === 'sheet') { const [a, b] = layer.size ?? [0, 0]; return { t, grid: grid(m(a), m(b)), panels: panels(layer.material, t) }; }
  if (layer.kind === 'battens') return { t, grid: layer.across ? grid(0, m(layer.spacing)) : grid(m(layer.spacing)), members: members(layer.width, t, keyOf(layer.material)), panels: panels(layer.fill, t) };
  if (layer.kind === 'frame') {
    const framing = upright ? { framing: { ...PLATES, header: m(layer.steel ? 150 : 200) } } : {};
    return { t, main: true, grid: grid(m(layer.spacing), upright ? 3 : 4.8), members: members(layer.width, t, keyOf(layer.material), { ...framing, ...(layer.steel ? { gauge: { thickness: m(layer.steel), lip: 0.015 } } : {}) }), panels: panels(layer.fill, t) };
  }
  // Bricks, stones and grids of concrete: the module holds the piece and its joint.
  const [a, b, joint = 0] = layer.unit;
  const bond = layer.kind === 'bond';
  const back = layer.recess ? 2 * layer.recess : 0;
  return { t, bond, grid: grid(m(bond ? a : a + joint), m(bond ? b : b + joint), PATTERNS[layer.bond ?? layer.lay]), members: members(joint || 1, t - back, bond ? keyOf(layer.mortar ?? 'mortel') : 'sand'), panels: panels(layer.material, t) };
}

/** Layers from the outside in, or from the top down, with their places counted from the middle of the face. */
function stacked(layers, face) {
  const half = layers[face].t / 2;
  let edge = half;
  const out = [];
  for (let i = face - 1; i >= 0; i -= 1) { out.push({ offset: m(edge + layers[i].t / 2), ...plain(layers[i]) }); edge += layers[i].t; }
  edge = half;
  for (let i = face + 1; i < layers.length; i += 1) { out.push({ offset: -m(edge + layers[i].t / 2), ...plain(layers[i]) }); edge += layers[i].t; }
  return out;
}
const plain = ({ grid: g, members: on, panels: between, lapped }) => ({ grid: g, ...(on ? { members: on } : {}), panels: between, ...(lapped ? { lapped } : {}) });
/** Panels edge to edge still have a line between them. */
const joint = (depth, material = 'air') => members(2, depth, material);
const board = (material, t, a = 0, b = 0, pattern) => ({ t, grid: grid(m(a), m(b), pattern), panels: panels(material, t) });
const on = (material, t, width, spacing, across, fill) => ({ t, grid: across ? grid(0, m(spacing)) : grid(m(spacing)), members: members(width, t, keyOf(material)), panels: panels(fill, t) });

/** The largest hole of a slab and how many there are, when they are holes like those of a hollow-core slab. */
function coresOf(result) {
  const holes = result.profiles.flatMap((p) => p.loops.slice(1)).map((l) => [0, 1].map((k) => { const all = l.map((q) => q[k]); return Math.max(...all) - Math.min(...all); }));
  return holes;
}

// The systems without a recipe of layers; each says its layers from the outside in, which is the face, and the rest.
const GROUPS = { 'timber-frame': 'timber_frame', masonry: 'masonry', 'stud-wall': 'metal_stud', 'curtain-wall': 'curtain_wall', cladding: 'cladding', precast: 'precast', floor: 'floor', ceiling: 'ceiling', roof: 'roof', paving: 'floor' };
const OWN = [
  [/^nl-metalstudwand/, ({ v }) => {
    const [a, b] = v.platen ? [v.platen, v.platen] : [v.voor, v.achter];
    const t = v.plaat ?? 12.5;
    const face = { t: v.stijl, grid: grid(0.6, 3), members: members(50, v.stijl, 'galvanised-steel', { framing: { ...PLATES, header: 0.05 }, gauge: { thickness: 0.0006, lip: 0.006 } }), panels: panels(v.isolatie === 0 ? null : 'isolatie-glaswol', v.stijl) };
    const boards = (n) => Array.from({ length: n }, () => board('gips', t, 1200, 3000));
    // Two rows of studs stand one behind the other.
    const rows = v.rijen > 1 ? [face, face] : [face];
    return { layers: [...boards(a), ...rows, ...boards(b)], face: a };
  }],
  [/^nl-clt-wand/, ({ v }) => ({ group: 'mass_timber', layers: [{ ...board('hout-vuren-clt', v.h, 3500, 3500), members: joint(v.h) }], face: 0 })],
  [/^nl-clt-vloer/, ({ v }) => ({ group: 'floor', layers: [{ ...board('hout-vuren-clt', v.h, 3500, 12000), members: joint(v.h) }], face: 0, whole: true })],
  [/^nl-vliesgevel/, ({ v, bounds }) => ({ layers: [{ t: 24, grid: grid(m(v.bx), m(v.hz)), members: members(v.W - v.n * v.bx, bounds[1][1] - bounds[0][1], 'aluminium'), panels: panels('glas', 24) }], face: 0 })],
  [/^nl-(zweeds-rabat|bevelsiding|rabatdeel|rhombusdeel)$/, ({ v }) => { const t = v.d ?? v.d2; return { layers: [{ ...board('hout', t, 4800, v.bw, 'running_bond'), panels: { ...panels('hout', t), material: 'timber-cladding' }, members: members(v.v ?? 2, t / 2, 'air') }, on('hout', 28, 45, 600)], face: 0 }; }],
  // A foil on the inside counts as a tenth of a millimetre, the least that a layer can be.
  [/^nl-sandwichpaneel-(gevel|dak)$/, ({ v, roof }) => ({ group: roof ? 'roof' : 'sandwich_panel', layers: [board('staal', v.to, v.bw, 12000), { ...board('isolatie-pir', v.d, v.bw, 12000), members: joint(v.d, 'sealant') }, v.ti < 0.1 ? board('aluminium', 0.1, v.bw, 12000) : board('staal', v.ti, v.bw, 12000)], face: 1 })],
  [/^nl-(beton)?dakpannen$/, ({ v, id }) => ({ layers: [{ t: 40, lapped: true, grid: grid(m(v.dekkend), m(v.lat)), panels: { material: /beton/.test(id) ? 'concrete-roof-tile' : 'roof-tile', thickness: 0.02 } }, { t: 25, grid: grid(0, m(v.lat)), members: members(38, 25, 'timber'), panels: panels(null, 25) }], face: 1 })],
  [/^nl-leien-dakvlak$/, ({ v }) => ({ layers: [{ t: 2 * v.t, lapped: true, grid: grid(m(v.w), m(v.s), 'running_bond'), panels: panels('natuursteen', v.t) }, { t: 25, grid: grid(0, m(v.s)), members: members(38, 25, 'timber'), panels: panels(null, 25) }], face: 1 })],
  [/^nl-(felsplaat|roevenbekleding)-zink$/, ({ v }) => ({ layers: [on('metaal-zink', v.hf ?? v.bl, v.hf ? 6 : v.bv, v.bw ?? v.bd), board('metaal-zink', v.t), { ...board('hout-plaatmateriaal', 18, 2400, 1200), members: joint(18) }], face: 2 })],
  [/^nl-verhoogde-vloer$/, ({ v }) => ({ layers: [{ ...board('hout-plaatmateriaal', v.t, v.m, v.m), members: joint(v.t) }], face: 0, lying: m(v.h - v.t / 2) })],
  [/^nl-(plafond|inteco)-/, ({ v, solids, bounds }) => {
    // What is seen from below decides: the material with the largest area that faces down there.
    const found = new Map();
    for (const { material, points, faces } of solids) {
      for (const f of faces) {
        const [p, q, r] = f.map((i) => points[i]);
        const down = ((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])) / -2;
        if (down > 0 && Math.max(p[2], q[2], r[2]) < bounds[0][2] + Math.min(30, (v.h ?? 60) / 2)) found.set(material, (found.get(material) ?? 0) + down);
      }
    }
    const material = [...found].sort((a, b) => b[1] - a[1])[0]?.[0] ?? 'gips';
    // Slats and lamellae: the members are what is seen, with air between them.
    if (v.w && v.m && v.h && v.w < v.m) return { layers: [{ t: v.h, grid: grid(m(v.m), v.mx ? m(v.m) : 1.2), members: members(v.w, v.h, keyOf(material)), panels: panels(null, v.h) }], face: 0, division: 'centred' };
    const t = v.t ?? v.d ?? v.h ?? 15;
    return { layers: [{ t: Math.max(t, 38), grid: grid(m(v.a ?? 1200), m(v.c ?? 2400)), members: members(v.tw ?? 24, 38, 'galvanised-steel'), panels: { ...panels(material, t), ...(keyOf(material) === 'mineral-wool' ? { material: 'mineral-fibre' } : {}) } }], face: 0, division: 'centred' };
  }],
  [/vloer$/, ({ v, plain: result, pitch }) => {
    const holes = coresOf(result);
    const depth = v.h;
    // Slabs with a row of like holes are hollow slabs; anything else is a slab of its own material.
    const wide = holes.filter(([w, h]) => h > 0.3 * v.h && w > 20);
    const middle = wide.sort((a, b) => a[0] * a[1] - b[0] * b[1])[Math.floor(wide.length / 2)];
    const cores = wide.length > 2 && middle[1] < v.h ? { count: Math.round(wide.length), width: m(middle[0]), height: m(middle[1]) } : null;
    const material = result.profiles[0]?.material ?? result.solids[0]?.material;
    return { layers: [{ ...board(material, depth, pitch, 12000), members: members(Math.max(2, pitch - v.b), depth, 'grout'), panels: { ...panels(material, depth), ...(cores ? { material: 'hollow-core-concrete' } : {}) } }], face: 0, whole: true, ...(cores ? { cores } : {}) };
  }],
];

/**
 * The type of a component in the form of Open BIM Suite. `made` is what assemble() gives; `plain` the
 * component as it is in the library, with the sizes that were chosen.
 */
export function suiteType(family, type, { made, plain: result, group, pitch, slope }) {
  const id = family.identity.id;
  const build = type.shape?.build;
  const upright = made.lie === 'wall';
  const bounds = made.solids.reduce((b, s) => s.points.reduce((b2, p) => [b2[0].map((v, k) => Math.min(v, p[k])), b2[1].map((v, k) => Math.max(v, p[k]))], b), [[Infinity, Infinity, Infinity], [-Infinity, -Infinity, -Infinity]]);
  let own;
  if (build) {
    const layers = build.layers.map((l) => layerOf(l, upright));
    // The face is the frame; without one the leaf that carries, which is the innermost of masonry; else the first with members.
    const pick = (test) => layers.findLastIndex(test);
    const face = [(l) => l.main, (l) => l.bond, (l) => l.members].map(pick).find((i) => i >= 0) ?? 0;
    if (!layers[face].members) layers[face] = { ...layers[face], members: joint(layers[face].t) };
    own = { layers, face };
    if (group === 'cladding' || group === 'stud-wall') own.group = group === 'cladding' ? 'cladding' : 'steel_frame';
  } else {
    own = OWN.find(([name]) => name.test(id))?.[1]({ id, v: result.values, plain: result, solids: made.solids, bounds, pitch, roof: made.lie === 'roof' });
  }
  const { layers, face } = own;
  const name = own.group ?? GROUPS[group];
  const outer = stacked(layers, face);
  return {
    id: type.path.replace(/^\/library\//, '').replace('/types/', '/').replaceAll('/', '.'),
    group: name,
    ...plain(layers[face]),
    ...(outer.length ? { layers: outer } : {}),
    ...(upright ? {} : { lying: own.lying ?? (name === 'ceiling' ? 2.6 : name === 'roof' ? 3 : 0) }),
    ...(name === 'masonry' ? { lintel: { height: 0.1, bearing: 0.1 } } : {}),
    ...(own.whole ? { whole: true } : {}),
    ...(own.cores ? { cores: own.cores } : {}),
    ...(own.division ? { division: own.division } : {}),
    ...(name === 'roof' ? { pitch: slope } : {}),
  };
}
/** The keys of all materials that a type names. */
export const materialsOf = (type) => [...new Set([type, ...(type.layers ?? [])].flatMap((l) => [l.members?.material, l.panels.material]).filter(Boolean))];
