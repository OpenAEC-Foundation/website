// The drawing of a component as IFCCAD nodes: its layers, line patterns, outlines, hatches and texts.
// Apart from the documents that go around it, so that the page can make one of the sizes filled in.
import { familiesFor } from './hatch.js';
import { drawingOf } from './views.js';

export const SCHEMA_ID = 'urn:openaec:library:schema:0.1.0';
export const IFCCAD_ID = 'urn:example:ifccad:0.1.0';
const tidy = (value, digits) => Number(value.toFixed(digits)) + 0;
export const reference = (path) => [{ relation: 'depicts', target: path }];
// Sections are drawn for a scale of 1:10; a hatch is given in millimetres on paper.
export const HATCH_SCALE = 10;

export const LAYERS = {
  section: { name: 'Doorsnede', rgb: [42, 42, 50], weight: 0.5 },
  elevation: { name: 'Aanzicht', rgb: [90, 90, 100], weight: 0.25 },
  glass: { name: 'Glas', rgb: [37, 99, 235], weight: 0.18 },
  insulation: { name: 'Isolatie', rgb: [176, 124, 20], weight: 0.25 },
  demolished: { name: 'Te slopen', rgb: [217, 119, 6], weight: 0.35, pattern: 2 },
  axis: { name: 'Hartlijn', rgb: [107, 107, 117], weight: 0.18, pattern: 1 },
  break: { name: 'Afbreeklijn', rgb: [42, 42, 50], weight: 0.25, pattern: 2 },
  hidden: { name: 'Verborgen lijn', rgb: [42, 42, 50], weight: 0.25, pattern: 4 },
  dimension: { name: 'Maatvoering', rgb: [42, 42, 50], weight: 0.18 },
  datum: { name: 'Peillijn', rgb: [42, 42, 50], weight: 0.18, pattern: 3 },
  level: { name: 'Peilmaat', rgb: [42, 42, 50], weight: 0.18 },
  note: { name: 'Tekst', rgb: [42, 42, 50], weight: 0.18 },
  sheet: { name: 'Kader', rgb: [42, 42, 50], weight: 0.5 },
};
// Line patterns in drawing units: a dash is positive, a gap negative.
export const PATTERNS = [
  { name: 'Continuous', pattern: [] },
  { name: 'Hartlijn', pattern: [12, -3, 2, -3].map((length) => ({ length })) },
  // For the sheet of a detail, at 1:5.
  { name: 'Afbreeklijn', pattern: [35, -12.5].map((length) => ({ length })) },
  { name: 'Peillijn', pattern: [45, -8, 6, -8].map((length) => ({ length })) },
  { name: 'Verborgen lijn', pattern: [15, -7.5].map((length) => ({ length })) },
];

/** The box around the outlines of a region; arcs are close enough by their end points. */
function boundsOf(group) {
  const points = group.flatMap(({ outline }) => outline);
  const [xs, ys] = [points.map((p) => p[0]), points.map((p) => p[1])];
  return { x0: Math.min(...xs), y0: Math.min(...ys), x1: Math.max(...xs), y1: Math.max(...ys) };
}

/** `extra` holds what a sheet adds: lines and texts on a layer of their own, with the node each belongs to. */
export function drawingNodes(typePath, name, { solids, profiles, drawn = true, extra = [] }, style = {}) {
  const root = `${typePath}/2d`;
  const lines = drawn ? drawingOf(solids, profiles) : [];
  const used = Object.keys(LAYERS).filter((key) => [...lines, ...extra].some((l) => l.layer === key));
  const layerPath = (key) => `${root}/layer/${used.indexOf(key)}`;
  const patterns = PATTERNS.slice(0, 1 + Math.max(0, ...used.map((key) => LAYERS[key].pattern ?? 0)));
  const entities = lines.map(({ layer, outline, open, depicts }, index) => ({
    path: `${root}/e${index + 1}`,
    attributes: {
      'ifccad::entity': { layer: layerPath(layer) },
      'ifccad::geom::planarPolyline': {
        vertices: outline.map(([x, y]) => [tidy(x, 4), tidy(y, 4)]),
        closed: !open,
        ...(outline.some((p) => p[2]) ? { bulges: outline.map((p) => tidy(p[2] ?? 0, 9)) } : {}),
      },
      'openaec::links': reference(depicts ?? typePath),
    },
  }));
  // A hatched region gets one hatch of its loops, in the line families of its standard.
  const regions = new Map();
  // A cut region: closed, in the section layer. Loops of one profile form one region.
  const cut = lines.filter((l) => !l.open && (l.layer === 'section' || l.layer === 'insulation')).map((l, i) => ({ ...l, group: l.group ?? `line-${i}`, hatch: l.hatch === undefined ? style.hatch : l.hatch }));
  const black = (l) => (style.solid && l.hatch !== null) || l.solid;
  const filled = cut.filter((l) => black(l) || (l.fill ?? style.fill));
  if (filled.length) {
    // Steel is filled in black, any other material in its own colour, under its hatch.
    const solids = new Map();
    for (const line of filled) solids.set(line.group, [...(solids.get(line.group) ?? []), line]);
    for (const group of solids.values()) {
      entities.push({
        path: `${root}/e${entities.length + 1}`,
        attributes: {
          'ifccad::entity': { layer: layerPath(group[0].layer), appearance: { color: { mode: 'Explicit', value: { rgb: black(group[0]) ? style.solid ?? [0, 0, 0] : (group[0].fill ?? style.fill).map((v) => Math.round(v * 255)) } } } },
          'ifccad::hatch': {
            areaRule: 'normal',
            fill: { kind: 'solid' },
            loops: group.map(({ outline }) => ({ boundary: { kind: 'polyline', vertices: outline.map(([x, y]) => [tidy(x, 4), tidy(y, 4)]), ...(outline.some((p) => p[2]) ? { bulges: outline.map((p) => tidy(p[2] ?? 0, 9)) } : {}) } })),
          },
          'openaec::links': reference(group[0].depicts ?? typePath),
        },
      });
    }
  }
  for (const line of cut.filter((l) => l.hatch && !style.solid && !l.solid)) regions.set(line.group, [...(regions.get(line.group) ?? []), line]);
  for (const group of regions.values()) {
    const { hatch, layer } = group[0];
    entities.push({
      path: `${root}/e${entities.length + 1}`,
      attributes: {
        'ifccad::entity': { layer: layerPath(layer) },
        'ifccad::hatch': {
          areaRule: 'normal',
          fill: {
            kind: 'linePattern',
            name: hatch.key,
            families: familiesFor(hatch, boundsOf(group), style.scale ?? HATCH_SCALE).map((f) => ({
              angle: tidy((f.angle * Math.PI) / 180, 9), basePoint: f.base.map((v) => tidy(v, 4)), offset: [0, tidy(f.spacing, 4)], dashes: [],
            })),
          },
          loops: group.map(({ outline }) => ({ boundary: { kind: 'polyline', vertices: outline.map(([x, y]) => [tidy(x, 4), tidy(y, 4)]), ...(outline.some((p) => p[2]) ? { bulges: outline.map((p) => tidy(p[2] ?? 0, 9)) } : {}) } })),
        },
        'openaec::links': reference(group[0].depicts ?? typePath),
      },
    });
  }
  for (const { layer, points, closed, text, at, height, attachment = 'bottomLeft', turned, link } of extra) {
    entities.push({
      path: `${root}/e${entities.length + 1}`,
      attributes: {
        'ifccad::entity': { layer: layerPath(layer) },
        ...(points ? { 'ifccad::geom::planarPolyline': { vertices: points.map(([x, y]) => [tidy(x, 4), tidy(y, 4)]), closed: !!closed } } : {
          'ifccad::geom::placement': { origin: [tidy(at[0], 4), tidy(at[1], 4), 0], ...(turned ? { xAxis: [0, 1, 0], yAxis: [-1, 0, 0] } : { xAxis: [1, 0, 0], yAxis: [0, 1, 0] }) },
          'ifccad::mText': { height: tidy(height, 4), attachment, content: text.map((line) => ({ inlines: [{ kind: 'run', text: line }] })) },
        }),
        ...(link ? { 'openaec::links': reference(link) } : {}),
      },
    });
  }
  return [
    {
      path: root,
      children: {
        model: `${root}/layout/1`, ...Object.fromEntries(patterns.map((_, i) => [`linePattern${i}`, `${root}/linePattern/${i}`])), ...Object.fromEntries(used.map((key, i) => [`layer${i}`, layerPath(key)])),
      },
      attributes: {
        'openaec::label': `${name} 2D`,
        'ifccad::drawing': {
          lengthUnit: 'mm', profileVersion: '0.1.0', nextBlockId: 1, nextEntityId: entities.length + 1, nextLayerId: used.length, nextLayoutId: 2, nextLinePatternId: patterns.length, nextModelWindowId: 1, nextSymbolSourceId: 1, nextUcsId: 1,
        },
      },
    },
    { path: `${root}/layout/1`, children: Object.fromEntries(entities.map((e, i) => [String(i), e.path])), attributes: { 'ifccad::layout': { kind: 'Model', tabIndex: 0 } } },
    ...patterns.map((pattern, i) => ({ path: `${root}/linePattern/${i}`, attributes: { 'ifccad::linePattern': pattern } })),
    ...used.map((key) => ({
      path: layerPath(key),
      attributes: {
        'ifccad::layer': {
          name: LAYERS[key].name,
          appearance: { color: { rgb: LAYERS[key].rgb }, linePattern: `${root}/linePattern/${LAYERS[key].pattern ?? 0}`, lineWeight: LAYERS[key].weight, opacity: 1 },
        },
      },
    })),
    ...entities,
  ];
}
