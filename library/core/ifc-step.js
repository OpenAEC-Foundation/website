// The model of a component as IFC 4.3 in the text form that every IFC program opens (ISO 10303-21):
// a project with one storey, on it the element, its type and its shape. What was drawn out of a
// section stays that, with its arcs; everything else is a net of triangles.
import { flatten, meshOf, volumeOf } from './geometry.js';

// The classes of elements and what stands behind the eight things every element has. Most have only
// a predefined type; `$` is one that may stay empty and `T` the predefined type.
const COMMON = 'Actuator AirTerminal AirTerminalBox AirToAirHeatRecovery Alarm AudioVisualAppliance Beam Bearing Boiler BuildingElementPart BuildingElementProxy Burner CableCarrierFitting CableCarrierSegment CableFitting CableSegment CaissonFoundation Chiller Chimney Coil Column CommunicationsAppliance Compressor Condenser Controller ConveyorSegment CooledBeam CoolingTower Course Covering CurtainWall Damper DiscreteAccessory DistributionBoard DistributionChamberElement DuctFitting DuctSegment DuctSilencer EarthworksFill ElectricAppliance ElectricDistributionBoard ElectricFlowStorageDevice ElectricFlowTreatmentDevice ElectricGenerator ElectricMotor ElectricTimeControl Engine EvaporativeCooler Evaporator Fan Fastener Filter FireSuppressionTerminal FlowInstrument FlowMeter Footing Furniture GeographicElement HeatExchanger Humidifier ImpactProtectionDevice Interceptor JunctionBox Kerb Lamp LightFixture LiquidTerminal MedicalDevice Member MobileTelecommunicationsAppliance MooringDevice MotorConnection NavigationElement Outlet Pavement PipeFitting PipeSegment Plate ProtectiveDevice ProtectiveDeviceTrippingUnit Pump Rail Railing Ramp RampFlight ReinforcedSoil Roof SanitaryTerminal Sensor ShadingDevice Sign Signal Slab SolarDevice SpaceHeater StackTerminal Stair SwitchingDevice SystemFurnitureElement Tank TrackElement Transformer TransportElement TubeBundle UnitaryControlElement UnitaryEquipment Valve Vehicle VibrationDamper VibrationIsolator Wall WasteTerminal';
const BARE = 'BuiltElement DeepFoundation CivilElement DistributionElement DistributionControlElement DistributionFlowElement EnergyConversionDevice FlowController FlowFitting FlowMovingDevice FlowSegment FlowStorageDevice FlowTerminal FlowTreatmentDevice FurnishingElement Borehole';
const TAILS = {
  ...Object.fromEntries(COMMON.split(' ').map((c) => [`Ifc${c}`, ['T']])), ...Object.fromEntries(BARE.split(' ').map((c) => [`Ifc${c}`, []])),
  IfcPile: ['T', '$'], IfcDoor: ['$', '$', 'T', '$', '$'], IfcWindow: ['$', '$', 'T', '$', '$'], IfcStairFlight: ['$', '$', '$', '$', 'T'], IfcElementAssembly: ['$', 'T'], IfcMechanicalFastener: ['$', '$', 'T'],
  IfcReinforcingBar: ['$', '$', '$', '$', 'T', '$'], IfcReinforcingMesh: [...'$$$$$$$$$', 'T'], IfcTendon: ['$', 'T', ...'$$$$$$$'], IfcTendonAnchor: ['$', 'T'], IfcTendonConduit: ['$', 'T'],
};
// The same for the types of them, behind the nine things every type has.
const TYPE_TAILS = {
  IfcDoor: ['T', '.NOTDEFINED.', '$', '$'], IfcWindow: ['T', '.NOTDEFINED.', '$', '$'], IfcMechanicalFastener: ['T', '$', '$'], IfcFurniture: ['.NOTDEFINED.', 'T'],
  IfcReinforcingBar: ['T', ...'$$$$$$'], IfcReinforcingMesh: ['T', ...'$$$$$$$$$$'], IfcTendon: ['T', '$', '$', '$'],
};
// Classes without a type, or with one that only stands for the types under it.
const UNTYPED = new Set('EarthworksFill ReinforcedSoil DistributionControlElement DistributionFlowElement EnergyConversionDevice FlowController FlowFitting FlowMovingDevice FlowSegment FlowStorageDevice FlowTerminal FlowTreatmentDevice Borehole'.split(' ').map((c) => `Ifc${c}`));
// What is not an element that can stand on a storey becomes the element that comes nearest.
const NEAREST = [[/ProfileDef$/, 'IfcMember'], [/^Ifc(Road|Railway|Bridge)$/, 'IfcElementAssembly'], [/^IfcSpace$/, 'IfcBuildingElementProxy', 'PROVISIONFORSPACE'], [/./, 'IfcBuildingElementProxy']];
const LENGTHWISE = new Set(['IfcBeam', 'IfcColumn', 'IfcMember', 'IfcPile']);

/**
 * The class an element gets in a file: { class, typeClass, predefined }. `asked` is what the page says
 * itself; without that it is the class in the classification of the component.
 */
export function classFor({ ifc: asked, classification = [] } = {}) {
  const given = asked?.class ?? classification.find((c) => c.system === 'IFC 4.3')?.code ?? 'IfcBuildingElementProxy';
  const known = Object.hasOwn(TAILS, given);
  const [, code, own] = known ? [null, given] : NEAREST.find(([test]) => test.test(given));
  return { class: code, typeClass: UNTYPED.has(code) ? null : known && asked?.typeClass ? asked.typeClass : `${code}Type`, predefined: (known && asked?.predefined) || own || null };
}

// --- Words of the file ------------------------------------------------------------------------------
const real = (value, digits = 4) => { const v = Number(value.toFixed(digits)) + 0; const text = String(v); return text.includes('e') ? v.toExponential().replace('e', 'E').replace(/^(-?\d+)E/, '$1.E') : text.includes('.') ? text : `${text}.`; };
/** Text with every sign outside the plain ones by its number. */
export function said(text) {
  if (text === null || text === undefined || text === '') return '$';
  return `'${String(text).replace(/[\r\n\t]+/g, ' ').replace(/\\/g, '\\\\').replace(/'/g, "''").replace(/[^ -~]+/g, (signs) => `\\X2\\${Array.from({ length: signs.length }, (_, i) => signs.charCodeAt(i).toString(16).toUpperCase().padStart(4, '0')).join('')}\\X0\\`)}'`;
}
const SIGNS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$';
/** An IFC number of 22 signs that is always the same for the same words. */
export function guidOf(words) {
  // Four sums of 32 bits, mixed with each other at the end.
  const sums = [0x9e3779b9, 0x243f6a88, 0xb7e15162, 0x85a308d3];
  const factors = [597399067, 2869860233, 951274213, 2716044179];
  for (const sign of words) {
    const code = sign.codePointAt(0);
    for (let i = 0; i < 4; i += 1) sums[i] = (sums[(i + 1) % 4] ^ Math.imul(sums[i] ^ code, factors[i])) >>> 0;
  }
  for (let round = 0; round < 4; round += 1) for (let i = 0; i < 4; i += 1) sums[i] = (sums[(i + 1) % 4] + Math.imul(sums[i] ^ (sums[i] >>> 15), factors[(i + round) % 4])) >>> 0;
  let number = sums.reduce((n, s) => (n << 32n) | BigInt(s), 0n);
  let text = '';
  for (let i = 0; i < 22; i += 1) { text = SIGNS[Number(number & 63n)] + text; number >>= 6n; }
  return text;
}

const MEASURES = { mm: ['IFCLENGTHMEASURE', 1], m: ['IFCLENGTHMEASURE', 1000], deg: ['IFCPLANEANGLEMEASURE', 1], m2: ['IFCAREAMEASURE', 1], m3: ['IFCVOLUMEMEASURE', 1], kg: ['IFCMASSMEASURE', 1], t: ['IFCMASSMEASURE', 1000], W: ['IFCPOWERMEASURE', 1], kW: ['IFCPOWERMEASURE', 1000], A: ['IFCELECTRICCURRENTMEASURE', 1], '%': ['IFCRATIOMEASURE', 0.01] };
/** A size as a value of IFC and the unit that is left to say in words. */
function valueOf(value, unit) {
  if (typeof value === 'boolean') return ['IFCBOOLEAN', value ? '.T.' : '.F.'];
  if (typeof value !== 'number') return ['IFCLABEL', said(value)];
  const [measure, times] = MEASURES[unit] ?? [];
  if (measure) return [measure, real(value * times, 6)];
  return [unit && unit !== '1' ? 'IFCREAL' : Number.isInteger(value) ? 'IFCINTEGER' : 'IFCREAL', !(unit && unit !== '1') && Number.isInteger(value) ? String(value) : real(value, 6), unit && unit !== '1' ? unit : null];
}

// --- Shapes -----------------------------------------------------------------------------------------
const near = (p) => p.map((v) => Math.round(v * 1e3)).join();
/** The outlines and the length of a part that is a section drawn out, or null when it is not only that. */
export function drawnOut(solid, mesh) {
  if (solid.kind !== 'extrusion' || !(solid.length > 0) || !['x', 'z', undefined].includes(solid.axis)) return null;
  const up = solid.axis === 'z';
  const x0 = solid.x0 ?? 0;
  const loops = [solid.outline, ...(solid.holes ?? [])].map((loop) => loop.filter(([x, y], i) => { const [u, v] = loop[(i + 1) % loop.length]; return Math.hypot(u - x, v - y) > 1e-6; }));
  if (loops.some((l) => l.length < 2 || (l.length === 2 && !l.every((c) => c[2])))) return null;
  // Only when its corners are exactly those of the net: a part can also be turned, moved or repeated.
  const place = up ? ([a, b], along) => [a, b, along] : ([a, b], along) => [along, a, b];
  const wanted = new Set(loops.flatMap((l) => flatten(l)).flatMap((p) => [near(place(p, x0)), near(place(p, x0 + solid.length))]));
  const there = new Set(mesh.points.map(near));
  if (wanted.size !== there.size || [...wanted].some((key) => !there.has(key))) return null;
  return { up, x0, length: solid.length, loops };
}

/** A net as the bodies it is made of, that share no corner. */
function bodiesOf({ corners, sides, closed }) {
  const above = corners.map((_, i) => i);
  const top = (i) => { let at = i; while (above[at] !== at) { above[at] = above[above[at]]; at = above[at]; } return at; };
  for (const [a, b, c] of sides) { above[top(a)] = top(b); above[top(b)] = top(c); }
  const bodies = new Map();
  for (const f of sides) {
    const key = top(f[0]);
    if (!bodies.has(key)) bodies.set(key, { corners: [], sides: [], closed, place: new Map() });
    const one = bodies.get(key);
    one.sides.push(f.map((i) => { if (!one.place.has(i)) { one.place.set(i, one.corners.length); one.corners.push(corners[i]); } return one.place.get(i); }));
  }
  return [...bodies.values()];
}

/** The nets of a mesh: their corners, the triangles turned outwards, and whether they are closed. */
function netsOf({ points, faces }) {
  const made = (keyOf) => {
    const keys = new Map();
    const corners = [];
    const place = (i) => { const key = keyOf(i); if (!keys.has(key)) { keys.set(key, corners.length); corners.push(points[i]); } return keys.get(key); };
    const sides = faces.map((f) => f.map(place)).filter(([a, b, c]) => a !== b && b !== c && a !== c);
    const edges = new Map();
    for (const f of sides) for (let k = 0; k < 3; k += 1) { const key = f[k] * corners.length + f[(k + 1) % 3]; edges.set(key, (edges.get(key) ?? 0) + 1); }
    return { corners, sides, closed: sides.length > 3 && [...edges].every(([key, n]) => n === 1 && edges.get((key % corners.length) * corners.length + Math.floor(key / corners.length)) === 1) };
  };
  const [own, joined] = [made((i) => i), made((i) => near(points[i]))];
  // Blocks that touch are closed apart and not together: a program would drop the sides between them.
  const nets = joined.closed || !own.closed ? [joined] : bodiesOf(own);
  return nets.filter((n) => n.sides.length).map((net) => (volumeOf({ points: net.corners, faces: net.sides }) < 0 ? { ...net, sides: net.sides.map(([p, q, r]) => [p, r, q]) } : net));
}

/**
 * The file. `about` is what the page knows of the component:
 *   id, path, name, version      of the component and the size; `values` what is filled in
 *   page                         the address it comes from
 *   classification               [{ system, code, uri }] of the component and of the size
 *   sizes                        [{ name, title, unit }] of the parameters, in the order of the form
 *   ifc                          { class, typeClass, predefined }, when the page says itself what it is
 *   date                         the day it was made
 * `colourOf` gives the colour and opacity of a part and `materialName` the name of a material.
 */
export function ifcOf(solids, { title, colourOf, materialName }, about) {
  const rows = [];
  const add = (entity, ...values) => { rows.push(`#${rows.length + 1}=${entity.toUpperCase()}(${values.join(',')});`); return `#${rows.length}`; };
  const once = new Map();
  const same = (entity, ...values) => { const key = `${entity}(${values}`; if (!once.has(key)) once.set(key, add(entity, ...values)); return once.get(key); };
  const list = (items) => `(${items.join(',')})`;
  const seed = JSON.stringify([about.id, about.version, about.path, about.values ?? null, about.ifc ?? null, solids.length]);
  const guid = (part) => `'${guidOf(`${seed}|${part}`)}'`;
  const kind = classFor(about);

  const parts = solids.map((solid) => ({ solid, mesh: meshOf(solid) })).filter(({ mesh }) => mesh.faces.length).map(({ solid, mesh }) => ({ solid, mesh, out: drawnOut(solid, mesh) }));
  if (!parts.length) throw new Error('There is no model to write');

  // Units and the frame everything stands in.
  const si = (unit, prefix, name) => add('IfcSIUnit', '*', `.${unit}.`, prefix ? `.${prefix}.` : '$', `.${name}.`);
  const radian = si('PLANEANGLEUNIT', null, 'RADIAN');
  const none = add('IfcDimensionalExponents', 0, 0, 0, 0, 0, 0, 0);
  const degree = add('IfcConversionBasedUnit', none, '.PLANEANGLEUNIT.', "'DEGREE'", add('IfcMeasureWithUnit', 'IFCPLANEANGLEMEASURE(0.017453292519943295)', radian));
  const units = add('IfcUnitAssignment', list([si('LENGTHUNIT', 'MILLI', 'METRE'), si('AREAUNIT', null, 'SQUARE_METRE'), si('VOLUMEUNIT', null, 'CUBIC_METRE'), si('MASSUNIT', 'KILO', 'GRAM'), si('TIMEUNIT', null, 'SECOND'), si('POWERUNIT', null, 'WATT'), si('ELECTRICCURRENTUNIT', null, 'AMPERE'), degree]));
  const point = (...p) => same('IfcCartesianPoint', list(p.map((v) => real(v))));
  const direction = (...d) => same('IfcDirection', list(d.map((v) => real(v))));
  const frame = same('IfcAxis2Placement3D', point(0, 0, 0), '$', '$');
  const context = add('IfcGeometricRepresentationContext', '$', "'Model'", 3, '1.E-3', frame, '$');
  const body = add('IfcGeometricRepresentationSubContext', "'Body'", "'Model'", '*', '*', '*', '*', context, '$', '.MODEL_VIEW.', '$');
  const placed = (above) => add('IfcLocalPlacement', above ?? '$', frame);

  const project = add('IfcProject', guid('project'), '$', said(title), said('OpenAEC Library, CC BY 4.0'), '$', '$', '$', list([context]), units);
  const [groundAt, houseAt, floorAt] = [0, 1, 2].reduce((all) => [...all, placed(all.at(-1))], []);
  const site = add('IfcSite', guid('site'), '$', said('Terrein'), '$', '$', groundAt, '$', '$', '.ELEMENT.', '$', '$', '$', '$', '$');
  const building = add('IfcBuilding', guid('building'), '$', said('Gebouw'), '$', '$', houseAt, '$', '$', '.ELEMENT.', '$', '$', '$');
  const storey = add('IfcBuildingStorey', guid('storey'), '$', said('Begane grond'), '$', '$', floorAt, '$', '$', '.ELEMENT.', '0.');
  const under = (name, whole, ...pieces) => add('IfcRelAggregates', guid(name), '$', '$', '$', whole, list(pieces));
  under('in-project', project, site);
  under('in-site', site, building);
  under('in-building', building, storey);

  // Colours and materials.
  const styleOf = (solid) => {
    const { colour, opacity } = colourOf(solid);
    const rgb = same('IfcColourRgb', '$', ...colour.map((v) => real(Math.max(0, Math.min(1, v)))));
    const name = said(materialName(solid.material));
    return same('IfcSurfaceStyle', name, '.BOTH.', list([same('IfcSurfaceStyleRendering', rgb, real(1 - (opacity ?? 1)), '$', '$', '$', '$', '$', '$', '.NOTDEFINED.')]));
  };
  const materialOf = (id) => same('IfcMaterial', said(materialName(id)), said(`https://open-aec.com/library/materials/#m/${id}`), '$');

  // The shape of each part.
  const curveOf = (loop) => {
    const corners = loop.map(([x, y]) => [x, y]);
    const pieces = [];
    let run = [1];
    const close = () => { if (run.length > 1) pieces.push(`IFCLINEINDEX(${list(run)})`); };
    loop.forEach(([x, y, bulge = 0], i) => {
      const next = ((i + 1) % loop.length) + 1;
      if (!bulge) { run.push(next); return; }
      close();
      // The middle of an arc lies on the side it bends to, a share of half the chord away.
      const [u, v] = loop[next - 1];
      corners.push([(x + u) / 2 + (bulge * (v - y)) / 2, (y + v) / 2 - (bulge * (u - x)) / 2]);
      pieces.push(`IFCARCINDEX(${list([i + 1, corners.length, next])})`);
      run = [next];
    });
    close();
    return add('IfcIndexedPolyCurve', add('IfcCartesianPointList2D', list(corners.map(([x, y]) => `(${real(x, 6)},${real(y, 6)})`)), '$'), list(pieces), '.F.');
  };
  const profileOf = (out, name) => { const [outline, ...holes] = out.loops.map(curveOf); return holes.length ? add('IfcArbitraryProfileDefWithVoids', '.AREA.', said(name), outline, list(holes)) : add('IfcArbitraryClosedProfileDef', '.AREA.', said(name), outline); };
  const shapeOf = (part, swept) => {
    const { solid, out, mesh } = part;
    const items = [];
    if (swept) {
      part.profile = profileOf(out, about.name);
      const at = out.up ? add('IfcAxis2Placement3D', point(0, 0, out.x0), '$', '$') : add('IfcAxis2Placement3D', point(out.x0, 0, 0), direction(1, 0, 0), direction(0, 1, 0));
      items.push(add('IfcExtrudedAreaSolid', part.profile, at, direction(0, 0, 1), real(out.length)));
    } else {
      for (const { corners, sides, closed } of netsOf(mesh)) items.push(add('IfcTriangulatedFaceSet', add('IfcCartesianPointList3D', list(corners.map((p) => `(${p.map((v) => real(v)).join(',')})`)), '$'), '$', closed ? '.T.' : '.F.', list(sides.map((f) => `(${f.map((i) => i + 1).join(',')})`)), '$'));
    }
    for (const item of items) add('IfcStyledItem', item, list([styleOf(solid)]), '$');
    return items;
  };
  // One representation holds one kind of shapes.
  const shapesOf = (some) => {
    const swept = some.every((p) => p.out);
    const items = some.flatMap((p) => shapeOf(p, swept).map((item) => ({ part: p, item })));
    const shape = (of) => add('IfcShapeRepresentation', body, "'Body'", swept ? "'SweptSolid'" : "'Tessellation'", list(of.map((i) => i.item)));
    return { swept, items, shape, whole: items.length ? shape(items) : null };
  };

  const elementOf = (code, key, name, place, shape, predefined) => add(code, guid(key), '$', said(name), '$', '$', place, shape ?? '$', said(about.id), ...TAILS[code].map((v) => (v === 'T' ? (predefined ? `.${predefined}.` : '$') : v)));
  const madeOf = (key, items, material) => add('IfcRelAssociatesMaterial', guid(key), '$', '$', '$', list(items), material);

  // The sizes that are filled in and where the component comes from.
  const property = (name, about_, [measure, value, unit]) => add('IfcPropertySingleValue', said(name), said([about_, unit].filter(Boolean).join(', ')), `${measure}(${value})`, '$');
  const setOf = (key, name, properties) => (properties.length ? [add('IfcPropertySet', guid(key), '$', said(name), '$', list(properties))] : []);
  const values = about.values ?? {};
  const titles = new Map((about.sizes ?? []).map((s) => [s.name, s]));
  const names = new Set();
  const filled = [...new Set([...titles.keys(), ...Object.keys(values)])].filter((n) => ['number', 'boolean', 'string'].includes(typeof values[n]) && values[n] !== '' && (typeof values[n] !== 'number' || Number.isFinite(values[n]))).map((n) => {
    const { title: words = n, unit } = titles.get(n) ?? {};
    // Two sizes can have one name; then the sign tells them apart.
    const name = names.has(words) ? `${words} [${n}]` : words;
    names.add(name);
    return property(name, n, valueOf(/^material/.test(n) && typeof values[n] === 'string' ? materialName(values[n]) : values[n], unit));
  });
  const facts = [['Component', about.id], ['Type', about.path], ['Version', about.version], ['Source', about.page], ['Licence', 'CC BY 4.0']].filter(([, v]) => v).map(([n, v]) => property(n, '', ['IFCLABEL', said(v)]));
  const sets = [...setOf('sizes', 'OpenAEC_Sizes', filled), ...setOf('facts', 'OpenAEC_Library', facts)];

  // Parts with a class of their own become elements in the whole; else the whole has one shape.
  const divided = parts.length > 1 && parts.some((p) => p.solid.part?.ifc);
  const place = placed(floorAt);
  let element;
  let map = null;
  let material = null;
  const materials = [...new Set(parts.map((p) => p.solid.material))];
  if (divided) {
    element = elementOf(kind.class, 'element', about.name, place, null, kind.typeClass ? null : kind.predefined);
    const pieces = parts.flatMap((part, i) => {
      const { whole } = shapesOf([part]);
      if (!whole) return [];
      const { ifc = 'IfcBuildingElementPart', predefinedType } = part.solid.part ?? {};
      const code = Object.hasOwn(TAILS, ifc) ? ifc : 'IfcBuildingElementPart';
      return [[elementOf(code, `part-${i}`, part.solid.id ?? `${i + 1}`, placed(place), add('IfcProductDefinitionShape', '$', '$', list([whole])), code === ifc ? predefinedType : null), part.solid.material]];
    });
    under('parts', element, ...pieces.map(([id]) => id));
    for (const id of materials) { const items = pieces.filter(([, m]) => m === id).map(([e]) => e); if (items.length) madeOf(`material-${id}`, items, materialOf(id)); }
  } else {
    const { swept, items, shape, whole } = shapesOf(parts);
    if (!whole) throw new Error('There is no model to write');
    let own = whole;
    if (kind.typeClass) {
      // The type holds the shape, so that it can be placed again and again.
      map = add('IfcRepresentationMap', frame, whole);
      own = add('IfcShapeRepresentation', body, "'Body'", "'MappedRepresentation'", list([add('IfcMappedItem', map, add('IfcCartesianTransformationOperator3D', '$', '$', point(0, 0, 0), '1.', '$'))]));
    }
    const definition = add('IfcProductDefinitionShape', '$', '$', list([own]));
    element = elementOf(kind.class, 'element', about.name, place, definition, kind.typeClass ? null : kind.predefined);
    // A bar has its section with its material; of several materials each is tied to its own shapes.
    const bar = LENGTHWISE.has(kind.class) && swept;
    if (bar) material = add('IfcMaterialProfileSet', said(about.name), '$', list(items.map(({ part }) => add('IfcMaterialProfile', said(part.solid.id), '$', materialOf(part.solid.material), part.profile, '$', '$'))), '$');
    else if (materials.length === 1) material = materialOf(materials[0]);
    else {
      material = add('IfcMaterialConstituentSet', said(about.name), '$', list(materials.map((id) => add('IfcMaterialConstituent', said(id), '$', materialOf(id), '$', '$'))));
      for (const id of materials) { const of = items.filter((i) => i.part.solid.material === id); if (of.length) add('IfcShapeAspect', list([shape(of)]), said(id), '$', '.U.', map ?? definition); }
    }
  }

  const type = kind.typeClass && add(kind.typeClass, guid('type'), '$', said(about.name), '$', '$', sets.length ? list(sets) : '$', map ? list([map]) : '$', said(about.path?.split('/').pop()), '$', ...(TYPE_TAILS[kind.class] ?? (TAILS[kind.class].length ? ['T'] : [])).map((v) => (v === 'T' ? `.${kind.predefined ?? 'NOTDEFINED'}.` : v)));
  const both = type ? [element, type] : [element];
  if (type) add('IfcRelDefinesByType', guid('of-type'), '$', '$', '$', list([element]), type);
  sets.forEach((set, i) => add('IfcRelDefinesByProperties', guid(`set-${i}`), '$', '$', '$', list([element]), set));
  if (material) madeOf('material', both, material);
  add('IfcRelContainedInSpatialStructure', guid('on-storey'), '$', '$', '$', list([element]), storey);

  // The codes, each with the place where its meaning stands.
  const codes = new Map((about.classification ?? []).filter((c) => c.code && c.system !== 'IFC 4.3').map((c) => [`${c.system}|${c.code}`, c]));
  for (const [key, { system, code, uri }] of codes) add('IfcRelAssociatesClassification', guid(`code-${key}`), '$', '$', '$', list(both), add('IfcClassificationReference', said(uri), said(code), '$', same('IfcClassification', '$', '$', '$', said(system), '$', '$', '$'), '$', '$'));

  const day = `${about.date ?? '2000-01-01'}T00:00:00`;
  return `ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('ViewDefinition [NotAssigned]'),'2;1');
FILE_NAME(${said(title)},'${day}',('OpenAEC Foundation'),('OpenAEC Foundation'),'OpenAEC Library','OpenAEC Library','CC BY 4.0');
FILE_SCHEMA(('IFC4X3_ADD2'));
ENDSEC;
DATA;
${rows.join('\n')}
ENDSEC;
END-ISO-10303-21;
`;
}
