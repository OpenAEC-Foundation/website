// A system of the size that was asked for as one IFCX file, for Open BIM Suite and others. It holds the
// type with its materials, which the library of that program reads, and the model of the surface itself.
import { materialNode, materialsOf, suiteType, keyOf } from './suite-type.js';

const IFC = 'https://identifier.buildingsmart.org/uri/buildingsmart/ifc/4.3/class/';
const classed = (code) => ({ code, uri: IFC + code });
// The class of the surface, of its type and of one part of it, by the group it has in Open BIM Suite.
const CLASSES = {
  curtain_wall: ['IfcCurtainWall', 'IfcMember'],
  cladding: ['IfcCovering', 'IfcBuildingElementPart', 'CLADDING'],
  ceiling: ['IfcCovering', 'IfcBuildingElementPart', 'CEILING'],
  floor: ['IfcSlab', 'IfcBuildingElementPart', 'FLOOR'],
  roof: ['IfcSlab', 'IfcBuildingElementPart', 'ROOF'],
};
const WALL = ['IfcWall', 'IfcBuildingElementPart'];
const metres = (value) => Number((value / 1000).toFixed(6)) + 0;
const NAME = 'bsi::ifc::prop::Name';

/** What the type of a system is in Open BIM Suite, with the materials it names. */
export function suiteNodes(family, typePath, made, plain, { group, slope, code } = {}) {
  const type = suiteType(family, plain.type, { made, plain, group, pitch: made.modules[0]?.size ?? 0, slope });
  if (code) type.code = code;
  // Also the materials of the model itself, so that every one that is named has its colour and hatch.
  const materials = [...new Set([...materialsOf(type), ...made.solids.map((s) => keyOf(s.material))])].map((key) => ({ path: `/library/materials/${key}`, attributes: { [NAME]: materialNode(key).names.nl, 'openaec::material': materialNode(key) } }));
  return { type, materials };
}

/**
 * `made` is what assemble() gives, `plain` the component as it is in the library with the same values.
 * `about` says what was asked for: id, version, name, date, page and the sizes; `colourOf` the colour of
 * a material as three parts of one, `materialName` its name.
 */
export function systemFile(family, typePath, { made, plain, group, slope, code, about, colourOf, materialName }) {
  const { type, materials } = suiteNodes(family, typePath, made, plain, { group, slope, code });
  const [whole, piece, kind] = CLASSES[type.group] ?? WALL;
  const at = `/system/${type.id}`;
  const spatial = [['project', 'IfcProject', about.name], ['site', 'IfcSite', 'Terrein'], ['building', 'IfcBuilding', 'Gebouw'], ['storey', 'IfcBuildingStorey', 'Begane grond']];
  const paths = spatial.map((_, i) => `${at}/${spatial.slice(0, i + 1).map(([key]) => key).join('/')}`);
  const surface = `${at}/surface`;
  const parts = made.solids.filter((s) => s.faces.length);
  const { sizes, page, date, id, version, name } = about;
  return {
    header: { id: `urn:openaec:library:system:${type.id}`, ifcxVersion: 'ifcx_alpha', dataVersion: version, author: 'OpenAEC Foundation', timestamp: `${date}T00:00:00Z` },
    imports: [{ uri: 'https://ifcx.dev/@standards.buildingsmart.org/ifc/core/ifc@v5a.ifcx' }, { uri: 'https://ifcx.dev/@standards.buildingsmart.org/ifc/core/prop@v5a.ifcx' }, { uri: 'https://ifcx.dev/@openusd.org/usd@v1.ifcx' }],
    schemas: {},
    data: [
      ...materials,
      {
        path: typePath,
        attributes: {
          'bsi::ifc::class': classed(`${whole}Type`), [NAME]: name, ...(kind ? { 'bsi::ifc::prop::PredefinedType': kind } : {}),
          'openaec::systemtype': type,
          'openaec::system': { component: id, version, type: typePath, url: page, licence: 'CC BY 4.0', ...sizes, unit: 'mm', values: plain.values },
        },
      },
      ...spatial.map(([, code_, label], i) => ({
        path: paths[i],
        children: i + 1 < spatial.length ? { [spatial[i + 1][0]]: paths[i + 1] } : { surface },
        attributes: { 'bsi::ifc::class': classed(code_), [NAME]: label, ...(code_ === 'IfcBuildingStorey' ? { 'bsi::ifc::prop::Elevation': 0 } : {}) },
      })),
      {
        path: surface,
        children: Object.fromEntries(parts.map((_, i) => [`part-${i + 1}`, `${surface}/part-${i + 1}`])),
        inherits: { type: typePath },
        attributes: { 'bsi::ifc::class': classed(whole), [NAME]: name },
      },
      ...parts.map((s, i) => ({
        path: `${surface}/part-${i + 1}`,
        attributes: {
          'bsi::ifc::class': classed(piece),
          [NAME]: materialName(s.material),
          'bsi::ifc::material': { code: keyOf(s.material), uri: `https://open-aec.com/library/materials/#m/${s.material}` },
          'openaec::library::material': s.material,
          // A trimmer, a lintel or a stud that is there because of an opening.
          ...(s.added ? { 'openaec::system::for-opening': true } : {}),
          'bsi::ifc::presentation::diffuseColor': colourOf(s.material),
          'usd::usdgeom::mesh': { points: s.points.map((p) => p.map(metres)), faceVertexIndices: s.faces.flatMap((f) => f.slice(2).flatMap((c, k) => [f[0], f[k + 1], c])) },
        },
      })),
    ],
  };
}
