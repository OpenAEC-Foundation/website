// The model of a component in the sizes that are filled in, as IFCX: a project with one storey, on it the
// element with its parts, and the size as its type. The shapes are those of the other files.
import { meshOf } from './geometry.js';
import { classFor } from './ifc-step.js';
import { bodyNodes } from './motion.js';

const IFC = 'https://identifier.buildingsmart.org/uri/buildingsmart/ifc/4.3/class/';
const NAME = 'bsi::ifc::prop::Name';
const classed = (code) => ({ code, uri: IFC + code });
const metres = (value) => Number((value / 1000).toFixed(7)) + 0;

/**
 * `about` and the looks are those of ifcOf() in ifc-step.mjs; `about.motion` is that of motionOf() in
 * motion.mjs, for a component that moves. The answer is the text of the file.
 */
export function modelIfcxOf(solids, { title, colourOf, materialName }, about) {
  const kind = classFor(about);
  const at = `${about.path}/3d`;
  const spatial = [['project', 'IfcProject', title], ['site', 'IfcSite', 'Terrein'], ['building', 'IfcBuilding', 'Gebouw'], ['storey', 'IfcBuildingStorey', 'Begane grond']];
  const paths = spatial.map((_, i) => `${at}/${spatial.slice(0, i + 1).map(([key]) => key).join('/')}`);
  const element = `${at}/element`;
  const looks = (solid) => {
    const { colour, opacity } = colourOf(solid);
    const render = solid.finish?.render;
    return {
      'bsi::ifc::class': classed(solid.part?.ifc ?? 'IfcBuildingElementPart'), [NAME]: materialName(solid.material),
      'bsi::ifc::material': { code: solid.material, uri: `https://open-aec.com/library/materials/#m/${solid.material}` },
      'openaec::library::material': solid.material,
      ...(render ? { 'openaec::links': [{ relation: 'render', target: `/library/nl/render-materials/${render}` }] } : {}),
      'bsi::ifc::presentation::diffuseColor': colour, 'bsi::ifc::presentation::opacity': opacity,
    };
  };
  const tree = about.motion ? bodyNodes(element, solids, about.motion, looks) : null;
  const parts = tree ? tree.nodes : solids.map((solid) => ({ solid, mesh: meshOf(solid) })).filter(({ mesh }) => mesh.faces.length);
  if (!parts.length) throw new Error('There is no model to write');
  const nodes = [
    {
      path: about.path,
      attributes: {
        'bsi::ifc::class': classed(kind.typeClass ?? kind.class), [NAME]: about.name, ...(kind.predefined ? { 'bsi::ifc::prop::PredefinedType': kind.predefined } : {}),
        'openaec::library::values': about.values ?? {},
        'openaec::library::source': { component: about.id, version: about.version, url: about.page, licence: 'CC BY 4.0', unit: 'mm', classification: (about.classification ?? []).filter((c) => c.code).map(({ system, code, uri }) => ({ system, code, ...(uri ? { uri } : {}) })) },
      },
    },
    ...spatial.map(([, code, label], i) => ({
      path: paths[i],
      children: i + 1 < spatial.length ? { [spatial[i + 1][0]]: paths[i + 1] } : { element },
      attributes: { 'bsi::ifc::class': classed(code), [NAME]: label, ...(code === 'IfcBuildingStorey' ? { 'bsi::ifc::prop::Elevation': 0 } : {}) },
    })),
    { path: element, children: tree ? tree.children : Object.fromEntries(parts.map((_, i) => [`part-${i + 1}`, `${element}/part-${i + 1}`])), inherits: { type: about.path }, attributes: { 'bsi::ifc::class': classed(kind.class), [NAME]: about.name } },
    ...(tree ? tree.nodes : parts.map(({ solid, mesh }, i) => ({
      path: `${element}/part-${i + 1}`,
      attributes: { ...looks(solid), 'usd::usdgeom::mesh': { points: mesh.points.map((p) => p.map(metres)), faceVertexIndices: mesh.faces.flat() } },
    }))),
  ];
  const rows = nodes.map((node) => `    ${JSON.stringify(node)}`).join(',\n');
  const header = { id: `urn:openaec${about.path.replaceAll('/', ':')}:${about.version}:3d`, ifcxVersion: 'ifcx_alpha', dataVersion: about.version, author: 'OpenAEC Foundation', timestamp: `${about.date}T00:00:00Z` };
  const imports = ['https://ifcx.dev/@standards.buildingsmart.org/ifc/core/ifc@v5a.ifcx', 'https://ifcx.dev/@standards.buildingsmart.org/ifc/core/prop@v5a.ifcx', 'https://ifcx.dev/@openusd.org/usd@v1.ifcx'].map((uri) => ({ uri }));
  return `{\n  "header": ${JSON.stringify(header)},\n  "imports": ${JSON.stringify(imports)},\n  "schemas": {},\n  "data": [\n${rows}\n  ]\n}\n`;
}
