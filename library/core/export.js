// A component as a file for another program, in the sizes that are filled in: its drawing as lines
// and areas on layers, and that as SVG, as PDF or as commands for the module that writes DWG; and
// its model as commands for that module or as COLLADA, which most modelling programs open.
import { flatten, meshOf } from './geometry.js';
import { familiesFor, linesOver } from './hatch.js';
import { HATCH_SCALE, IFCCAD_ID, LAYERS, PATTERNS, SCHEMA_ID, drawingNodes } from './ifccad.js';
import { drawingOf, viewOf } from './views.js';

const tidy = (value, digits = 4) => Number(value.toFixed(digits)) + 0;
const boundsOf = (loops) => loops.flat().reduce((b, [x, y]) => ({ x0: Math.min(b.x0, x), y0: Math.min(b.y0, y), x1: Math.max(b.x1, x), y1: Math.max(b.y1, y) }), { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity });
const flat = (outline) => flatten(outline, 12);

/**
 * The drawing of a component as items on layers, those below first: `fill` an area in one colour,
 * `hatch` an area with lines, `line` an outline and `text`. A part that is seen and not cut gets
 * its side view next to its front view and the view from above.
 */
export function sheetOf({ solids, profiles }, style = {}, { dimensions = true, number = String } = {}) {
  const lines = drawingOf(solids, profiles);
  const seen = !profiles.length && solids.some((s) => s.views);
  // The sizes go on the view that shows the length: the front, or else the side.
  const sized = ['front', 'side'].find((v) => lines.some((l) => l.view === v));
  const main = boundsOf(lines.filter((l) => l.layer !== 'axis' && (!sized || l.view === sized)).map((l) => flat(l.outline)));
  const items = [];
  const groups = new Map();
  lines.forEach((l, i) => { const key = l.group ?? `line-${i}`; groups.set(key, [...(groups.get(key) ?? []), l]); });
  const areas = [...groups.values()].filter(([l]) => !l.open);
  for (const group of areas) {
    const [line] = group;
    if (!['section', 'insulation', 'demolished'].includes(line.layer)) continue;
    const loops = group.map((l) => l.outline);
    const black = (style.solid && line.hatch !== null) || line.solid;
    const fill = line.layer === 'demolished' ? null : black ? style.solid ?? [0, 0, 0] : (line.fill ?? style.fill);
    if (fill) items.push({ kind: 'fill', layer: line.layer, rgb: black ? fill : fill.map((v) => Math.round(v * 255)), loops });
    const hatch = line.hatch === undefined ? style.hatch : line.hatch;
    if (hatch && !black && line.layer !== 'demolished') items.push({ kind: 'hatch', layer: line.layer, loops, families: familiesFor(hatch, boundsOf(loops.map(flat)), HATCH_SCALE) });
  }
  for (const { layer, outline, open } of lines) items.push({ kind: 'line', layer, closed: !open, outline });
  if (seen) {
    const side = viewOf(solids, 'side').lines;
    const box = boundsOf(side.filter((l) => l.layer !== 'axis').map((l) => l.outline));
    const right = main.x1 + Math.max(0.35 * Math.max(main.x1 - main.x0, main.y1 - main.y0), 0.1 * (box.x1 - box.x0)) - box.x0;
    for (const { layer, outline, open } of side) items.push({ kind: 'line', layer, closed: !open, outline: outline.map(([x, y, ...rest]) => [x + right, y, ...rest]) });
  }
  if (dimensions && Number.isFinite(main.x0)) {
    const size = Math.max(main.x1 - main.x0, main.y1 - main.y0);
    const [gap, tick, height] = [0.09 * size, 0.012 * size, 0.032 * size];
    const line = (...outline) => items.push({ kind: 'line', layer: 'dimension', closed: false, outline });
    const [y, x] = [main.y1 + gap, main.x0 - gap];
    line([main.x0, y], [main.x1, y]);
    line([x, main.y0], [x, main.y1]);
    for (const at of [main.x0, main.x1]) { line([at, main.y1 + 0.2 * gap], [at, y + tick]); line([at - tick, y - tick], [at + tick, y + tick]); }
    for (const at of [main.y0, main.y1]) { line([main.x0 - 0.2 * gap, at], [x - tick, at]); line([x - tick, at - tick], [x + tick, at + tick]); }
    items.push({ kind: 'text', layer: 'dimension', at: [(main.x0 + main.x1) / 2, y + tick], height, text: number(tidy(main.x1 - main.x0, 1)) });
    items.push({ kind: 'text', layer: 'dimension', at: [x - tick, (main.y0 + main.y1) / 2], height, text: number(tidy(main.y1 - main.y0, 1)), turned: true });
  }
  const box = boundsOf(items.flatMap((i) => (i.kind === 'line' ? [flat(i.outline)] : i.kind === 'text' ? [[[i.at[0] - (i.turned ? i.height : 0), i.at[1]], [i.at[0], i.at[1] + (i.turned ? 0 : i.height)]]] : [])));
  return { items, box, layers: Object.keys(LAYERS).filter((key) => items.some((i) => i.layer === key)) };
}

/** The drawing as an IFCCAD document of its own; `path` is that of the size it started from. */
export function ifccadOf(result, style, { path, name: title, version, date, values }) {
  const data = drawingNodes(path, title, result, style);
  data[0].attributes['openaec::library::values'] = values;
  const rows = data.map((node) => `    ${JSON.stringify(node)}`).join(',\n');
  const header = { id: `urn:openaec${path.replaceAll('/', ':')}:${version}:2d`, ifcxVersion: 'ifcx_alpha', dataVersion: version, author: 'OpenAEC Foundation', timestamp: `${date}T00:00:00Z` };
  return `{\n  "header": ${JSON.stringify(header)},\n  "imports": ${JSON.stringify([{ uri: IFCCAD_ID }, { uri: SCHEMA_ID }])},\n  "schemas": {},\n  "data": [\n${rows}\n  ]\n}\n`;
}

// --- Commands for the DWG module ----------------------------------------------------------------
const name = (text) => String(text).replace(/[\s<>/\\":;?*|=`,]+/g, ' ').trim();
const corners = (outline) => `${outline.length} ${outline.map(([x, y, b = 0]) => `${tidy(x)} ${tidy(y)} ${tidy(b, 9)}`).join(' ')}`;
const layerLine = ({ name: title, rgb, weight = 0.25, pattern = 0 }) => `L ${rgb.join(' ')} ${Math.round(weight * 100)} ${PATTERNS[pattern].name.replaceAll(' ', '_')} ${name(title)}`;
const patternLines = () => PATTERNS.slice(1).map((p) => `Y ${p.pattern.length} ${p.pattern.map((d) => d.length).join(' ')} ${p.name}`);

export function drawingCommands({ items, layers }) {
  const at = (key) => layers.indexOf(key);
  return [...patternLines(), ...layers.map((key) => layerLine(LAYERS[key])), ...items.flatMap((i) => {
    if (i.kind === 'fill') return [`F ${at(i.layer)} ${i.rgb.join(' ')} ${i.loops.length} ${i.loops.map(corners).join(' ')}`];
    if (i.kind === 'hatch') return [`H ${at(i.layer)} ${i.families.length} ${i.families.map((f) => `${tidy((f.angle * Math.PI) / 180, 9)} ${tidy(f.base[0])} ${tidy(f.base[1])} ${tidy(f.spacing)}`).join(' ')} ${i.loops.length} ${i.loops.map(corners).join(' ')}`];
    if (i.kind === 'text') return [`T ${at(i.layer)} ${tidy(i.at[0])} ${tidy(i.at[1])} ${tidy(i.height)} ${i.turned ? 1 : 0} ${i.text}`];
    return [`P ${at(i.layer)} ${i.closed ? 1 : 0} ${corners(i.outline)}`];
  })].join('\n');
}

/** A mesh has numbers of two bytes for its corners, so a large part goes in pieces. */
const MOST = 32000;
// Edges between faces that meet at a smaller angle are not drawn.
const CREASE = Math.cos((32 * Math.PI) / 180);
export function modelCommands(solids, { colourOf, materialName }) {
  const materials = [...new Set(solids.map((s) => s.material))];
  const lines = materials.map((id) => {
    const { colour } = colourOf(solids.find((s) => s.material === id));
    return layerLine({ name: materialName(id), rgb: colour.map((v) => Math.round(v * 255)) });
  });
  for (const solid of solids) {
    const { points, faces } = meshOf(solid);
    const keys = new Map();
    const place = points.map((p) => { const key = p.map((v) => Math.round(v * 1e3)).join(); if (!keys.has(key)) keys.set(key, [keys.size, p]); return keys.get(key)[0]; });
    const merged = [...keys.values()].map(([, p]) => p);
    const sound = faces.map((f) => f.map((i) => place[i])).filter(([a, b, c]) => a !== b && b !== c && a !== c);
    const normals = sound.map(([a, b, c]) => {
      const [u, v] = [b, c].map((i) => merged[i].map((n, k) => n - merged[a][k]));
      const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
      const l = Math.hypot(...n) || 1;
      return n.map((w) => w / l);
    });
    const sides = new Map();
    sound.forEach((f, t) => f.forEach((a, k) => { const b = f[(k + 1) % 3]; const key = a < b ? `${a},${b}` : `${b},${a}`; sides.set(key, [...(sides.get(key) ?? []), t]); }));
    const smooth = (a, b) => {
      const both = sides.get(a < b ? `${a},${b}` : `${b},${a}`);
      return both.length > 1 && both.every((t) => normals[t].reduce((s, n, i) => s + n * normals[both[0]][i], 0) > CREASE);
    };
    const { colour } = colourOf(solid);
    let [own, list] = [new Map(), []];
    const close = () => {
      if (list.length) lines.push(`M ${materials.indexOf(solid.material)} 1 ${colour.map((v) => Math.round(v * 255)).join(' ')} ${own.size} ${list.length} ${[...own.keys()].map((i) => merged[i].map((v) => tidy(v, 3)).join(' ')).join(' ')} ${list.join(' ')}`);
      [own, list] = [new Map(), []];
    };
    for (const f of sound) {
      if (own.size + 3 > MOST || list.length >= MOST) close();
      list.push(f.map((a, k) => { if (!own.has(a)) own.set(a, own.size + 1); return (smooth(a, f[(k + 1) % 3]) ? -1 : 1) * own.get(a); }).join(' '));
    }
    close();
  }
  return lines.join('\n');
}

// --- SVG and PDF ---------------------------------------------------------------------------------
const rgbOf = (item) => item.rgb ?? LAYERS[item.layer].rgb;
const xml = (text) => String(text).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
/** The drawing at full size: one millimetre in the drawing is one on the page. */
export function svgOf({ items, box }, { title }) {
  const size = Math.max(box.x1 - box.x0, box.y1 - box.y0);
  // A line on paper of 0.25 mm, when the drawing is as wide as a page.
  const thin = size / 180;
  const margin = 0.04 * size;
  const [w, h] = [box.x1 - box.x0 + 2 * margin, box.y1 - box.y0 + 2 * margin].map((v) => tidy(v, 2));
  const path = (outline, closed) => `M${flat(closed ? outline : [...outline.slice(0, -1), outline.at(-1).slice(0, 2)]).map(([x, y]) => `${tidy(x, 3)},${tidy(-y, 3)}`).join('L')}${closed ? 'Z' : ''}`;
  let clips = 0;
  const rows = items.map((i) => {
    const colour = `rgb(${rgbOf(i).join(',')})`;
    const pen = tidy(thin * (LAYERS[i.layer].weight ?? 0.25), 4);
    if (i.kind === 'fill') return `<path fill="${colour}" fill-rule="evenodd" d="${i.loops.map((l) => path(l, true)).join('')}"/>`;
    if (i.kind === 'text') return `<text font-family="Arial, sans-serif" font-size="${tidy(i.height * 1.3, 3)}" fill="${colour}" text-anchor="middle" transform="translate(${tidy(i.at[0], 3)} ${tidy(-i.at[1], 3)})${i.turned ? ' rotate(-90)' : ''}">${xml(i.text)}</text>`;
    if (i.kind === 'hatch') {
      clips += 1;
      const lines = linesOver(i.families, boundsOf(i.loops.map(flat)));
      return `<clipPath id="h${clips}"><path clip-rule="evenodd" d="${i.loops.map((l) => path(l, true)).join('')}"/></clipPath><path clip-path="url(#h${clips})" fill="none" stroke="${colour}" stroke-width="${tidy(thin * 0.13, 4)}" d="${lines.map((l) => path(l, false)).join('')}"/>`;
    }
    const dashes = PATTERNS[LAYERS[i.layer].pattern ?? 0].pattern.map((d) => tidy(Math.abs(d.length) * thin * 0.3, 3)).join(' ');
    return `<path fill="none" stroke="${colour}" stroke-width="${pen}" stroke-linejoin="round"${dashes ? ` stroke-dasharray="${dashes}"` : ''} d="${path(i.outline, i.closed)}"/>`;
  });
  return `<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="${w}mm" height="${h}mm" viewBox="${[box.x0 - margin, -box.y1 - margin, w, h].map((v) => tidy(v, 3)).join(' ')}">\n<title>${xml(title)}</title>\n${rows.join('\n')}\n</svg>\n`;
}

const SCALES = [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000];
/** One page A4 on its side, at the largest usual scale that fits, with a title block. */
export function pdfOf({ items, box }, { title, rows = [], scaleText = 'Schaal', number = String }) {
  const [W, H, edge, foot] = [297, 210, 10, 22];
  const [w, h] = [box.x1 - box.x0, box.y1 - box.y0];
  const scale = SCALES.find((s) => w / s <= W - 2 * edge - 14 && h / s <= H - 2 * edge - foot - 14) ?? Math.ceil(Math.max(w / (W - 2 * edge - 14), h / (H - 2 * edge - foot - 14)));
  const [dx, dy] = [W / 2 - (box.x0 + box.x1) / 2 / scale, (H + foot) / 2 - (box.y0 + box.y1) / 2 / scale];
  const at = ([x, y]) => `${tidy(x / scale + dx, 3)} ${tidy(y / scale + dy, 3)}`;
  const path = (outline, closed) => `${flat(closed ? outline : [...outline.slice(0, -1), outline.at(-1).slice(0, 2)]).map((p, i) => `${at(p)} ${i ? 'l' : 'm'}`).join('\n')}${closed ? ' h' : ''}`;
  const ink = (rgb, op) => `${rgb.map((v) => tidy(v / 255, 3)).join(' ')} ${op}`;
  // Text in the set of Western Europe; another sign becomes a question mark.
  const WIDE = { '–': '\x96', '—': '\x97', '’': '\x92', '‘': '\x91', '€': '\x80', '…': '\x85', '≥': '>=', '≤': '<=' };
  const said = (text) => `(${[...String(text)].map((c) => WIDE[c] ?? (c.charCodeAt(0) < 256 ? c : '?')).join('').replace(/[\\()]/g, '\\$&')})`;
  const width = (text, size) => 0.52 * size * String(text).length;
  const write = (text, x, y, size, { bold, turned, middle } = {}) => {
    const back = middle ? width(text, size) / 2 : 0;
    return `BT /F${bold ? 2 : 1} ${size} Tf ${turned ? `0 1 -1 0 ${tidy(x, 3)} ${tidy(y - back, 3)}` : `1 0 0 1 ${tidy(x - back, 3)} ${tidy(y, 3)}`} Tm ${said(text)} Tj ET`;
  };
  const body = ['2.834645669 0 0 2.834645669 0 0 cm 1 j 1 J'];
  for (const i of items) {
    if (i.kind === 'fill') body.push(`${ink(i.rgb, 'rg')} ${i.loops.map((l) => path(l, true)).join(' ')} f*`);
    else if (i.kind === 'hatch') body.push(`q ${i.loops.map((l) => path(l, true)).join(' ')} W* n ${ink(rgbOf(i), 'RG')} 0.13 w ${linesOver(i.families, boundsOf(i.loops.map(flat))).map((l) => path(l, false)).join(' ')} S Q`);
    else if (i.kind === 'text') { const [x, y] = at(i.at).split(' ').map(Number); body.push(ink(rgbOf(i), 'rg'), write(i.text, x - (i.turned ? 0.6 : 0), y + (i.turned ? 0 : 0.6), 2.5, { turned: i.turned, middle: true })); } else {
      const dashes = PATTERNS[LAYERS[i.layer].pattern ?? 0].pattern.map((d) => Math.abs(d.length) * 0.3);
      body.push(`${ink(rgbOf(i), 'RG')} ${LAYERS[i.layer].weight ?? 0.25} w [${dashes.join(' ')}] 0 d ${path(i.outline, i.closed)} S`);
    }
  }
  body.push(`[] 0 d ${ink([42, 42, 50], 'RG')} 0.35 w ${edge} ${edge} ${W - 2 * edge} ${H - 2 * edge} re S ${edge} ${edge + foot} m ${W - edge} ${edge + foot} l S`, ink([42, 42, 50], 'rg'), write(title, edge + 4, edge + foot - 8, 5, { bold: true }));
  rows.forEach((row, i) => body.push(write(row, edge + 4 + (i > 1 ? 130 : 0), edge + foot - 14 - (i % 2) * 4.5, 3)));
  body.push(write(`${scaleText} ${scale < 1 ? `${number(tidy(1 / scale, 2))}:1` : `1:${number(scale)}`}`, W - edge - 40, edge + foot - 8, 4, { bold: true }));
  const stream = body.join('\n');
  const objects = [
    '<< /Type /Catalog /Pages 2 0 R >>', '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
    '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 841.89 595.276] /Contents 4 0 R /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> >>',
    `<< /Length ${stream.length} >>\nstream\n${stream}\nendstream`,
    ...['Helvetica', 'Helvetica-Bold'].map((font) => `<< /Type /Font /Subtype /Type1 /BaseFont /${font} /Encoding /WinAnsiEncoding >>`),
    `<< /Title ${said(title)} /Producer (OpenAEC) >>`,
  ];
  let text = '%PDF-1.4\n';
  const starts = objects.map((o, i) => { const start = text.length; text += `${i + 1} 0 obj\n${o}\nendobj\n`; return start; });
  const table = text.length;
  text += `xref\n0 ${objects.length + 1}\n0000000000 65535 f \n${starts.map((s) => `${String(s).padStart(10, '0')} 00000 n \n`).join('')}trailer\n<< /Size ${objects.length + 1} /Root 1 0 R /Info 7 0 R >>\nstartxref\n${table}\n%%EOF\n`;
  return Uint8Array.from(text, (c) => c.charCodeAt(0));
}

// --- COLLADA --------------------------------------------------------------------------------------
/** The model as COLLADA, in millimetres with z up: one node for each part and one colour for each look. */
export function colladaOf(solids, { title, colourOf, materialName }) {
  const looks = new Map();
  const parts = solids.map((solid, i) => {
    const { colour, opacity } = colourOf(solid);
    const key = `${solid.material}|${colour}|${opacity}`;
    if (!looks.has(key)) looks.set(key, { id: `look${looks.size + 1}`, colour, opacity, name: materialName(solid.material) });
    const { points, faces } = meshOf(solid);
    return { id: `part${i + 1}`, name: solid.id, points, faces, look: looks.get(key).id };
  });
  const all = [...looks.values()];
  return `<?xml version="1.0" encoding="utf-8"?>
<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">
<asset><contributor><author>OpenAEC Foundation</author></contributor><title>${xml(title)}</title><unit name="millimeter" meter="0.001"/><up_axis>Z_UP</up_axis></asset>
<library_effects>${all.map((l) => `<effect id="${l.id}-fx"><profile_COMMON><technique sid="common"><lambert><diffuse><color>${l.colour.map((v) => tidy(v, 4)).join(' ')} 1</color></diffuse>${l.opacity < 1 ? `<transparent opaque="A_ONE"><color>1 1 1 1</color></transparent><transparency><float>${tidy(l.opacity, 3)}</float></transparency>` : ''}</lambert></technique></profile_COMMON></effect>`).join('')}</library_effects>
<library_materials>${all.map((l) => `<material id="${l.id}" name="${xml(l.name)}"><instance_effect url="#${l.id}-fx"/></material>`).join('')}</library_materials>
<library_geometries>${parts.map((p) => `<geometry id="${p.id}" name="${xml(p.name)}"><mesh><source id="${p.id}-p"><float_array id="${p.id}-a" count="${3 * p.points.length}">${p.points.map((q) => q.map((v) => tidy(v, 3)).join(' ')).join(' ')}</float_array><technique_common><accessor source="#${p.id}-a" count="${p.points.length}" stride="3"><param name="X" type="float"/><param name="Y" type="float"/><param name="Z" type="float"/></accessor></technique_common></source><vertices id="${p.id}-v"><input semantic="POSITION" source="#${p.id}-p"/></vertices><triangles count="${p.faces.length}" material="look"><input semantic="VERTEX" source="#${p.id}-v" offset="0"/><p>${p.faces.flat().join(' ')}</p></triangles></mesh></geometry>`).join('\n')}</library_geometries>
<library_visual_scenes><visual_scene id="scene"><node id="component" name="${xml(title)}">${parts.map((p) => `<node id="${p.id}-n" name="${xml(p.name)}"><instance_geometry url="#${p.id}"><bind_material><technique_common><instance_material symbol="look" target="#${p.look}"/></technique_common></bind_material></instance_geometry></node>`).join('')}</node></visual_scene></library_visual_scenes>
<scene><instance_visual_scene url="#scene"/></scene>
</COLLADA>
`;
}
