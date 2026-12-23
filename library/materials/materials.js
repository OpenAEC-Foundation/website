// The materials of the library, and an editor for a layered build-up. Text from
// the files only reaches the page as text; nothing leaves the browser.
import { familiesFor, linesOver } from '../core/hatch.js';
import { SPOKEN, learn, locale, tr } from '../i18n.js';
import { swatch } from '../swatch.js';

const API = '../api/v1/';
const NS = 'http://www.w3.org/2000/svg';
const number = new Intl.NumberFormat(locale, { maximumFractionDigits: 1 });
const $ = (id) => document.getElementById(id);
const CATEGORIES = {
  concrete: 'Beton', brick: 'Metselwerk', stone: 'Steen', wood: 'Hout', steel: 'Staal', metal: 'Metaal', aluminium: 'Aluminium', insulation: 'Isolatie',
  gypsum: 'Gips', glass: 'Glas', ceramic: 'Keramiek', plastic: 'Kunststof', earth: 'Grond', air: 'Lucht', other: 'Overig',
};
const ROLES = { wall: ['Wand', 'van buiten naar binnen', 'IfcWall'], floor: ['Vloer', 'van boven naar beneden', 'IfcSlab'], roof: ['Dak', 'van boven naar beneden', 'IfcSlab'], ceiling: ['Plafond', 'van boven naar beneden', 'IfcCovering'] };
// A build-up is drawn for a scale of 1:5; a hatch is given in millimetres on paper.
const HATCH_SCALE = 5;

function el(tag, attributes = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (name.startsWith('on')) element.addEventListener(name.slice(2), value);
    else if (name in element && typeof value !== 'string') element[name] = value;
    else element.setAttribute(name, SPOKEN.has(name) ? tr(value) : value);
  }
  element.append(...children.filter((child) => child !== null && child !== undefined).map(tr));
  return element;
}
function svg(name, attributes = {}, ...children) {
  const element = document.createElementNS(NS, name);
  for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
  element.append(...children.map(tr));
  return element;
}
const css = (colour) => `rgb(${colour.map((c) => Math.round(c * 255)).join(',')})`;
const signOf = (material) => /^NEN47_(\d+a?)_/.exec(material.pattern ?? '')?.[1];
/** The name by NAA.K.T.: name and characteristic; the application is not recorded with the materials. */
const naakt = (material) => [material.base, material.type].filter(Boolean).join('_');

let materials = [];
let hatches = new Map();
let clips = 0;
const layers = [];

const hatchOf = (material) => hatches.get(`nen47-${signOf(material)}`);

/** The section of the build-up: a metre of it, each layer in its colour with its hatch. */
function drawSection() {
  const role = $('role').value;
  const upright = role === 'wall';
  const total = layers.reduce((sum, l) => sum + l.thickness, 0);
  const long = Math.max(400, Math.min(1000, total * 2.2));
  const [width, height] = upright ? [total, long] : [long, total];
  const pad = Math.max(width, height) * 0.06;
  const view = svg('svg', { viewBox: `${-pad} ${-pad} ${width + 2 * pad} ${height + 2 * pad}`, role: 'img', 'aria-label': `Doorsnede van ${$('name').value}` });
  let at = 0;
  for (const layer of layers) {
    const material = materials.find((m) => m.id === layer.material);
    // In drawing units with y up; the picture has y down.
    const box = upright ? { x0: at, x1: at + layer.thickness, y0: 0, y1: height } : { x0: 0, x1: width, y0: height - at - layer.thickness, y1: height - at };
    const rect = { x: box.x0, y: height - box.y1, width: box.x1 - box.x0, height: box.y1 - box.y0 };
    const steel = signOf(material) === '18';
    // A cavity is left empty.
    const empty = material.category === 'air';
    view.append(svg('rect', { ...rect, fill: steel ? '#16161B' : empty ? '#FFFFFF' : css(material.colour), 'fill-opacity': steel || empty ? 1 : 0.55 }));
    const hatch = hatchOf(material);
    if (hatch?.families && !steel) {
      clips += 1;
      view.append(svg('clipPath', { id: `layer-${clips}` }, svg('rect', rect)));
      const lines = linesOver(familiesFor(hatch, box, HATCH_SCALE), box);
      view.append(svg('path', {
        class: 'hatch', 'clip-path': `url(#layer-${clips})`, 'vector-effect': 'non-scaling-stroke',
        d: lines.map(([[x1, y1], [x2, y2]]) => `M${x1},${height - y1}L${x2},${height - y2}`).join(''),
      }));
    }
    view.append(svg('rect', { ...rect, fill: 'none', stroke: '#2A2A32', 'stroke-width': 1.2, 'vector-effect': 'non-scaling-stroke' }));
    at += layer.thickness;
  }
  $('section').replaceChildren(view);
  $('total').textContent = tr(`${layers.length} ${layers.length === 1 ? 'laag' : 'lagen'}, samen ${number.format(total)} mm dik.`);
  $('order').textContent = tr(`Lagen ${ROLES[role][1]}.`);
  $('code').textContent = JSON.stringify(documentOf(), null, 1);
}

/** The build-up as an IFCX document, in the form Open BIM Suite reads: thickness in metres. */
function documentOf() {
  const name = $('name').value.trim() || 'Laagopbouw';
  const id = name.toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'laagopbouw';
  const role = $('role').value;
  const used = [...new Set(layers.map((l) => l.material))].map((key) => materials.find((m) => m.id === key));
  return {
    header: { id: `urn:openaec:library:buildup:${id}:1.0.0`, ifcxVersion: 'ifcx_alpha', dataVersion: '1.0.0', author: 'OpenAEC Library', timestamp: new Date().toISOString() },
    imports: [{ uri: 'urn:openaec:library:schema:0.1.0' }, ...[...new Set(used.map((m) => m.document))].map((uri) => ({ uri }))],
    schemas: {},
    data: [{
      path: `/library/buildup/${id}`,
      attributes: {
        'openaec::label': name,
        'bsi::ifc::class': { code: ROLES[role][2], uri: `https://identifier.buildingsmart.org/uri/buildingsmart/ifc/4.3/class/${ROLES[role][2]}` },
        'openaec::buildup': { id, role, name, layers: layers.map((l) => ({ material: l.material, thickness: Number((l.thickness / 1000).toFixed(6)) })) },
        'openaec::links': used.map((m) => ({ relation: 'material', target: m.path })),
      },
    }],
  };
}

function drawLayers() {
  $('layers').replaceChildren(...layers.map((layer, index) => {
    const pick = el('select', { 'aria-label': `Materiaal van laag ${index + 1}`, onchange: (event) => { layer.material = event.target.value; drawSection(); } },
      ...Object.entries(CATEGORIES).filter(([key]) => materials.some((m) => m.category === key)).map(([key, label]) => el('optgroup', { label },
        ...materials.filter((m) => m.category === key).map((m) => el('option', { value: m.id, selected: m.id === layer.material }, m.name)))));
    const thick = el('input', { type: 'number', inputmode: 'decimal', min: '0.1', step: 'any', value: String(layer.thickness), 'aria-label': `Dikte van laag ${index + 1} in millimeters`,
      oninput: (event) => { if (event.target.valueAsNumber > 0) { layer.thickness = event.target.valueAsNumber; drawSection(); } } });
    const move = (by) => () => { const to = index + by; if (to < 0 || to >= layers.length) return; layers.splice(to, 0, ...layers.splice(index, 1)); drawLayers(); };
    return el('li', {}, pick, el('label', { class: 'thick' }, thick, el('span', {}, 'mm')),
      el('button', { type: 'button', 'aria-label': `Laag ${index + 1} omhoog`, disabled: index === 0, onclick: move(-1) }, '↑'),
      el('button', { type: 'button', 'aria-label': `Laag ${index + 1} omlaag`, disabled: index === layers.length - 1, onclick: move(1) }, '↓'),
      el('button', { type: 'button', 'aria-label': `Laag ${index + 1} verwijderen`, disabled: layers.length === 1, onclick: () => { layers.splice(index, 1); drawLayers(); } }, '×'));
  }));
  drawSection();
}

function drawMaterials() {
  const wanted = $('search').value.toLowerCase().split(/\s+/).filter(Boolean);
  const hits = materials.filter((m) => wanted.every((w) => m.words.includes(w)));
  const groups = new Map();
  for (const m of hits) groups.set(m.category, [...(groups.get(m.category) ?? []), m]);
  $('items').replaceChildren(...Object.keys(CATEGORIES).filter((key) => groups.has(key)).map((key) => el('section', { class: 'group' },
    el('h2', {}, CATEGORIES[key], el('small', {}, ` ${groups.get(key).length}`)),
    el('ul', { class: 'tiles material-tiles' }, ...groups.get(key).map((m) => {
      const sign = signOf(m);
      return el('li', {}, el('div', { class: 'tile' },
        el('div', { class: 'thumb' }, swatch(sign === '18' ? null : hatchOf(m), { fill: sign === '18' ? '#16161B' : css(m.colour), label: `Arcering van ${m.name}`, width: 240, height: 110 })),
        el('div', { class: 'tile-text' }, el('h3', {}, m.name), el('p', { class: 'mono' }, naakt(m))),
        el('p', { class: 'facts' }, ...[sign ? `NEN 47 teken ${sign}` : 'eigen arcering', ...(m.grade ? [m.grade] : [])].map((fact) => el('span', {}, fact))),
        el('p', { class: 'tile-action' }, el('button', { type: 'button', onclick: () => { layers.push({ material: m.id, thickness: 100 }); drawLayers(); $('buildup-title').scrollIntoView({ behavior: 'smooth', block: 'start' }); } }, 'Als laag toevoegen'))));
    })))));
  $('found').textContent = tr(hits.length ? `${hits.length} van ${materials.length} materialen` : 'Niets gevonden. Zoek op een andere naam of soort.');
}

async function start() {
  const json = async (address) => { const response = await fetch(address); if (!response.ok) throw new Error(String(response.status)); return response.json(); };
  const list = await json(`${API}nl/index.json`);
  const [materialFiles, standardFiles] = await Promise.all([Promise.all(list.materials.map((f) => json(API + f.url).then(learn))), Promise.all(list.standards.map((f) => json(API + f.url)))]);
  hatches = new Map(standardFiles.flatMap((d) => d.data).filter((n) => n.attributes?.['openaec::library::hatch']).map((n) => [n.attributes['openaec::library::hatch'].key, n.attributes['openaec::library::hatch']]));
  materials = materialFiles.flatMap((d) => d.data.filter((n) => n.attributes?.['openaec::library::material']).map((n) => {
    const material = n.attributes['openaec::library::material'];
    const name = n.attributes['openaec::label'];
    return { category: 'other', base: '', ...material, name, path: n.path, document: d.header.id, colour: material.colour ?? [0.8, 0.8, 0.8], words: [name, tr(name), CATEGORIES[material.category] ?? material.category, naakt(material), material.grade ?? ''].join(' ').toLowerCase() };
  })).sort((a, b) => a.name.localeCompare(b.name, 'nl'));
  // A cavity wall to start from, of materials the library has.
  const find = (...parts) => materials.find((m) => parts.every((p) => m.id.includes(p)))?.id;
  const air = materials.find((m) => m.category === 'air')?.id;
  const begin = [[find('baksteen') ?? find('metselwerk'), 100], [air, 40], [find('isolatie', 'pir') ?? find('isolatie'), 120], [find('kalkzandsteen') ?? find('beton'), 100]].filter(([id]) => id);
  layers.push(...(begin.length ? begin : [[materials[0].id, 100]]).map(([material, thickness]) => ({ material, thickness })));
  $('role').addEventListener('change', drawSection);
  $('name').addEventListener('input', drawSection);
  $('add').addEventListener('click', () => { layers.push({ material: layers.at(-1).material, thickness: 100 }); drawLayers(); });
  $('download').addEventListener('click', () => {
    const document_ = documentOf();
    const link = el('a', { href: URL.createObjectURL(new Blob([`${JSON.stringify(document_, null, 1)}\n`], { type: 'application/json' })), download: `${document_.data[0].attributes['openaec::buildup'].id}.ifcx` });
    link.click();
    URL.revokeObjectURL(link.href);
  });
  $('search').addEventListener('input', drawMaterials);
  drawLayers();
  drawMaterials();
}

start().catch((error) => { $('found').className = 'found problem'; $('found').textContent = tr(`De materialen kunnen niet geladen worden (${error.message}).`); });
