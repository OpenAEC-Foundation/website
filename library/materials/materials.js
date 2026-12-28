// The materials of the library with what they do and what they look like, and an editor for a
// layered build-up. Text from the files only reaches the page as text; nothing leaves the browser.
import { readPacked } from '../packed.js';
import { familiesFor, linesOver } from '../core/hatch.js';
import { lookOf, mapNames } from '../core/material-files.js';
import { SPOKEN, learn, locale, named, tr } from '../i18n.js';
import { swatch } from '../swatch.js';
import { ask, ballView, mapView } from './looks.js';

const API = '../api/v1/';
const NS = 'http://www.w3.org/2000/svg';
const number = new Intl.NumberFormat(locale, { maximumFractionDigits: 1 });
const $ = (id) => document.getElementById(id);
const CATEGORIES = {
  concrete: 'Beton', brick: 'Metselwerk', stone: 'Steen', wood: 'Hout', steel: 'Staal', metal: 'Metaal', aluminium: 'Aluminium', insulation: 'Isolatie',
  gypsum: 'Gips', glass: 'Glas', ceramic: 'Keramiek', plastic: 'Kunststof', earth: 'Grond', air: 'Lucht', other: 'Overig',
};
const GROUPS = {
  paint: 'Verf en coating', plaster: 'Pleister en stuc', concrete: 'Beton', brick: 'Metselwerk', wood: 'Hout', floor: 'Vloeren', tiles: 'Tegels en keramiek', stone: 'Natuursteen', metal: 'Metaal', glass: 'Glas',
  roof: 'Daken', ground: 'Grond en bestrating', fabric: 'Stof en leer', plastic: 'Kunststof', insulation: 'Isolatie', other: 'Overig',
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

let renders = [];
let standardLook = new Map();
let facts = new Map();
let heat = new Map();
const tables = { physical: new Map(), environment: new Map(), grades: new Map() };
let makers = new Map();
const hatchView = (m, size) => { const steel = signOf(m) === '18'; return swatch(steel ? null : hatchOf(m), { fill: steel ? '#16161B' : css(m.colour), label: `Arcering van ${m.name}`, ...size }); };
const hex = (colour) => `#${colour.map((c) => Math.round(c * 255).toString(16).padStart(2, '0')).join('').toUpperCase()}`;
const figure = (v, digits = 3) => new Intl.NumberFormat(locale, { maximumSignificantDigits: digits }).format(v);
const save = (bytes, name, type) => { const link = el('a', { href: URL.createObjectURL(new Blob([bytes], { type })), download: name }); link.click(); setTimeout(() => URL.revokeObjectURL(link.href), 10000); };

const materialTile = (m) => {
  const look = standardLook.get(m.id); const values = heat.get(m.id);
  return el('li', {}, el('a', { class: 'tile look-tile', href: `#m/${m.id}` },
    el('div', { class: 'thumb' }, look ? ballView(look.id, look.look, `Voorbeeld van ${m.name}`) : null, hatchView(m, { width: 120, height: 120 })),
    el('div', { class: 'tile-text' }, el('h3', {}, m.name), el('p', { class: 'mono' }, naakt(m))),
    el('p', { class: 'facts' }, ...[values?.conductivity ? `λ ${figure(values.conductivity)} W/(m·K)` : null, values?.density ? `${number.format(values.density)} kg/m³` : null].filter(Boolean).map((fact) => el('span', {}, fact)))));
};
const lookTile = (r) => el('li', {}, el('a', { class: 'tile look-tile', href: `#r/${r.id}` },
  el('div', { class: 'thumb' }, ballView(r.id, r.look, `Voorbeeld van ${r.name}`)), el('div', { class: 'tile-text' }, el('h3', {}, r.name))));

function drawList(kind) {
  const [all, groups, tile, count] = kind === 'rendermaterialen' ? [renders, GROUPS, lookTile, 'rendermaterialen'] : [materials, CATEGORIES, materialTile, 'materialen'];
  const wanted = $('search').value.toLowerCase().split(/\s+/).filter(Boolean);
  const hits = all.filter((m) => wanted.every((w) => m.words.includes(w)));
  const byGroup = new Map();
  for (const m of hits) byGroup.set(m.category, [...(byGroup.get(m.category) ?? []), m]);
  $('items').replaceChildren(...Object.keys(groups).filter((key) => byGroup.has(key)).map((key) => el('section', { class: 'group' },
    el('h2', {}, groups[key], el('small', {}, ` ${byGroup.get(key).length}`)), el('ul', { class: 'tiles look-tiles' }, ...byGroup.get(key).map(tile)))));
  $('found').textContent = tr(hits.length ? `${hits.length} van ${all.length} ${count}` : 'Niets gevonden. Zoek op een andere naam of soort.');
}

/** A table with a heading, or nothing when it has no rows. */
const table = (title, head, rows, note) => (rows.length ? el('section', { class: 'value-part' }, el('h2', {}, title), el('div', { class: 'scroll' }, el('table', {}, head ? el('thead', {}, el('tr', {}, ...head.map((h) => el('th', { scope: 'col' }, h)))) : null, el('tbody', {}, ...rows.map((r) => el('tr', {}, ...r.map((cell, i) => el(i ? 'td' : 'th', i ? {} : { scope: 'row' }, cell ?? '–'))))))), note ? el('p', { class: 'small' }, ...[note].flat()) : null) : null);

function materialView(m) {
  const look = standardLook.get(m.id); const own = heat.get(m.id) ?? {}; const f = facts.get(m.id) ?? { physical: [], environment: [], grades: [] }; const sign = signOf(m);
  const from = (source, assumed) => (source ? `${source}${assumed ? ' (aanname)' : ''}` : '–');
  const physical = [
    own.density ? ['Dichtheid', `${number.format(own.density)} kg/m³`, from(own.conductivitySource, own.assumed)] : null,
    own.conductivity ? ['Warmtegeleiding λ', `${figure(own.conductivity)} W/(m·K)`, from(own.conductivitySource, own.assumed)] : null,
    f.specificHeat ? ['Soortelijke warmte c', `${number.format(f.specificHeat)} J/(kg·K)`, from(f.source, f.assumed)] : null,
    f.specificHeat && own.density ? ['Warmteopslag per volume', `${number.format((f.specificHeat * own.density) / 1000)} kJ/(m³·K)`, 'berekend: c × dichtheid'] : null,
    f.emissivity ? ['Emissiviteit ε', figure(f.emissivity, 2), from(f.source, f.assumed)] : null,
    own.reactionToFire ? ['Brandklasse', own.reactionToFire, from(own.reactionToFireSource)] : null,
    own.charringRate ? ['Inbrandsnelheid', `${figure(own.charringRate)} mm/min`, from(own.charringRateSource)] : null,
  ].filter(Boolean);
  const tested = f.physical.map((id) => tables.physical.get(id)).filter(Boolean); const cell = (v, digits) => (v === undefined || v === null ? '–' : figure(v, digits));
  const co2 = f.environment.map((id) => tables.environment.get(id)).filter(Boolean); const grades = f.grades.map((id) => tables.grades.get(id)).filter(Boolean); const signs = new Map([['fck', 'fck'], ['fy', 'fy'], ['fyk', 'fyk'], ['fmk', 'fm,k'], ['fk', 'fk'], ['fo', 'fo'], ['fb', 'fb']]);
  const finishes = renders.filter((r) => r.material === m.id && !r.standard);
  return [
    el('div', { class: 'material-top' },
      el('div', { class: 'material-pictures' }, look ? ballView(look.id, look.look, `Voorbeeld van ${m.name}`, 440, true) : null, el('div', { class: 'hatch-box' }, hatchView(m, { width: 200, height: 130 }), el('p', { class: 'small' }, sign ? `NEN 47 teken ${sign}` : 'eigen arcering'))),
      el('div', {}, el('h2', { class: 'material-name', tabindex: '-1' }, m.name), el('p', { class: 'mono' }, naakt(m)), el('p', {}, CATEGORIES[m.category] ?? 'Overig'),
        el('div', { class: 'buildup-actions' }, el('button', { type: 'button', onclick: () => { layers.push({ material: m.id, thickness: 100 }); drawLayers(); location.hash = 'laagopbouw'; } }, 'Als laag toevoegen'), look ? el('a', { class: 'button', href: `#r/${look.id}` }, 'Rendermateriaal') : null))),
    table('Fysische eigenschappen', ['Eigenschap', 'Waarde', 'Bron'], physical),
    table('Vergelijkbare materialen uit de tabel', ['Materiaal', 'λ droog', 'λ vochtig', 'μ', 'kg/m³', 'uitzetting 10⁻⁶/K'], tested.map((p) => [named(p.names), cell(p.conductivity), cell(p.conductivityWet), cell(p.mu), p.density ? number.format(p.density) : '–', cell(p.expansion)]), 'λ in W/(m·K). Richtwaarden uit Open Heatloss Studio; neem de waarde van het gekozen product.'),
    table('Sterkteklassen', ['Klasse', 'Sterkte', 'E', 'Norm'], grades.map((g) => { const main = g.values.find((v) => signs.has(v.quantity)) ?? g.values[0]; const stiff = g.values.find((v) => v.quantity === 'E'); return [g.name, main ? `${signs.get(main.quantity) ?? main.quantity} = ${figure(main.value, 4)} ${main.unit}` : '–', stiff ? `${number.format(stiff.value)} ${stiff.unit}` : '–', g.standard]; }), el('a', { href: '../values/' }, 'Alle waarden per klasse')),
    table('CO2 bij het maken (A1-A3)', ['Product', 'kg CO2-eq.', 'per', 'Bron'], co2.map((e) => [named(e.names), figure(e.values.find((v) => v.module === 'A1-A3').value), `${e.amount === 1 ? '' : `${number.format(e.amount)} `}${e.unit}`, el('a', { href: e.url, rel: 'noopener' }, e.source)]), ['Nog te verifiëren. ', el('a', { href: '../co2/' }, 'Alle fasen en een rekenvoorbeeld')]),
    table('Producten van fabrikanten', ['Product', 'Fabrikant', 'λ', 'Brandklasse'], (makers.get(m.id) ?? []).map((p) => [el('a', { href: p.url, rel: 'noopener' }, p.name), p.maker, cell(p.conductivity), p.reactionToFire ?? '–'])),
    finishes.length ? el('section', { class: 'value-part' }, el('h2', {}, 'Afwerkingen'), el('ul', { class: 'tiles look-tiles' }, ...finishes.map(lookTile))) : null,
    el('details', { class: 'code' }, el('summary', {}, 'IFCX van dit materiaal'), el('pre', {}, JSON.stringify([...m.nodes, ...(look ? [look.node] : [])], null, 1))),
  ];
}

function lookView(r) {
  const material = materials.find((m) => m.id === r.material); const status = el('p', { class: 'found', role: 'status' }); const maps = el('div', { class: 'maps' }, el('p', { class: 'small' }, 'Kaarten berekenen…')); const sizeText = el('span', {}, '…'); const names = mapNames(r.id);
  const own = `${JSON.stringify({ header: { id: `urn:openaec:library:render:${r.id}:1.0.0`, ifcxVersion: 'ifcx_alpha', dataVersion: '1.0.0', author: 'OpenAEC Library', timestamp: new Date().toISOString() }, imports: [{ uri: 'urn:openaec:library:schema:0.1.0' }, ...(material ? [{ uri: material.document }] : [])], schemas: {}, data: [r.node] }, null, 1)}\n`;
  const get = (pixels) => el('button', { type: 'button', onclick: async (event) => {
    const button = event.currentTarget; button.disabled = true; status.className = 'found'; status.textContent = tr('Kaarten berekenen…');
    try {
      const licence = `OpenAEC Library, ${r.name}\nCC BY 4.0, OpenAEC Foundation\nhttps://open-aec.com/library/materials/#r/${r.id}\n`;
      const { bytes } = await ask({ job: 'files', id: r.id, name: r.name, look: r.look, pixels, more: [{ name: `${r.id}.ifcx`, bytes: own }, { name: 'LICENSE.txt', bytes: licence }] });
      save(bytes, `${r.id}-${pixels}.zip`, 'application/zip'); status.textContent = tr('Klaar.');
    } catch (error) { status.className = 'found problem'; status.textContent = tr(`Downloaden lukt niet (${error.message}).`); } finally { button.disabled = false; }
  } }, `Download ${pixels} px`);
  ask({ job: 'maps', look: r.look, pixels: 384 }).then((m) => {
    sizeText.textContent = `${number.format(m.size[0])} × ${number.format(m.size[1])} mm`;
    maps.replaceChildren(...[['colour', 'Kleur'], ['normal', 'Normaal'], ['roughness', 'Ruwheid'], ['relief', 'Hoogte']].map(([key, label]) => el('figure', {}, mapView(m[key], m.width, m.height, `${label} van ${r.name}`), el('figcaption', {}, label, el('small', { class: 'mono' }, names[key])))));
  }, (error) => { maps.replaceChildren(el('p', { class: 'found problem' }, `De kaarten kunnen niet berekend worden (${error.message}).`)); });
  return [
    el('div', { class: 'material-top' },
      el('div', { class: 'material-pictures' }, ballView(r.id, r.look, `Voorbeeld van ${r.name}`, 440, true)),
      el('div', {}, el('h2', { class: 'material-name', tabindex: '-1' }, r.name), el('p', {}, GROUPS[r.category] ?? 'Overig'),
        el('table', {}, el('tbody', {}, ...[
          ['Materiaal', material ? el('a', { href: `#m/${material.id}` }, material.name) : '–'], ['Kleur', el('span', { class: 'mono' }, hex(r.look.colour))], ['Ruwheid', figure(r.look.roughness, 2)], ['Metaal', r.look.metallic ? 'ja' : 'nee'],
          ...(r.look.opacity < 1 ? [['Dekking', figure(r.look.opacity, 2)]] : []), ['Ware grootte van de kaart', sizeText],
        ].map(([label, value]) => el('tr', {}, el('th', { scope: 'row' }, label), el('td', {}, value))))),
        el('div', { class: 'buildup-actions' }, get(1024), get(2048)),
        el('p', { class: 'small' }, 'Zip met PNG-kaarten, MaterialX, glTF en IFCX. De kaarten herhalen zonder naad. Eigen werk, CC BY 4.0.'), status)),
    el('section', { class: 'value-part' }, el('h2', {}, 'Kaarten'), maps),
    el('details', { class: 'code' }, el('summary', {}, 'IFCX van dit rendermateriaal'), el('pre', {}, own)),
  ];
}

let last = 'materialen';
/** Shows the part that the address names: a list, the editor, one material or one render material. */
function route() {
  const [kind, id] = decodeURIComponent(location.hash.slice(1)).split('/');
  const one = kind === 'm' ? materials.find((m) => m.id === id) : kind === 'r' ? renders.find((r) => r.id === id) : null;
  const tab = one ? (kind === 'r' ? 'rendermaterialen' : 'materialen') : kind === 'rendermaterialen' ? kind : ['laagopbouw', 'buildup-title'].includes(kind) ? 'laagopbouw' : 'materialen';
  for (const link of document.querySelectorAll('[data-tab]')) { if (link.dataset.tab === tab) link.setAttribute('aria-current', 'page'); else link.removeAttribute('aria-current'); }
  $('detail').hidden = !one; $('buildup-part').hidden = Boolean(one) || tab !== 'laagopbouw'; $('list-part').hidden = Boolean(one) || tab === 'laagopbouw';
  if (one) {
    $('detail').replaceChildren(...(kind === 'r' ? lookView(one) : materialView(one)).filter(Boolean)); document.title = `${tr(one.name)} | OpenAEC Library`;
    $('detail').scrollIntoView({ block: 'start' }); $('detail').querySelector('.material-name').focus({ preventScroll: true });
    return;
  }
  $('detail').replaceChildren(); document.title = `${tr('Materialen')} | OpenAEC Library`;
  if (tab !== 'laagopbouw') { if (tab !== last) $('search').value = ''; last = tab; drawList(tab); }
}

async function start() {
  const json = async (address) => { const response = await fetch(address); if (!response.ok) throw new Error(String(response.status)); return response.json(); };
  const list = await readPacked(`${API}nl/index.json`);
  const [materialFiles, standardFiles, valueFiles] = await Promise.all([Promise.all(list.materials.map((f) => json(API + f.url).then(learn))), Promise.all(list.standards.map((f) => json(API + f.url))),
    Promise.all(list.materialValues.map((f) => json(API + f.url).then(learn)))]);
  const rows = (attribute) => [...materialFiles, ...valueFiles].flatMap((d) => d.data).filter((n) => n.attributes?.[attribute]).map((n) => ({ node: n, row: n.attributes[attribute] }));
  for (const [key, attribute] of [['physical', 'physical'], ['environment', 'environment'], ['grades', 'grade']]) tables[key] = new Map(rows(`openaec::material::${attribute}`).map(({ row }) => [row.id, row]));
  facts = new Map(rows('openaec::material::facts').map(({ row }) => [row.material, row]));
  const properties = rows('openaec::library::properties');
  // The properties of a material, else the guide values that stand with its facts.
  heat = new Map([...facts.values()].filter((f) => f.density).map((f) => [f.material, { density: f.density, conductivity: f.conductivity, conductivitySource: f.source, assumed: f.assumed }]));
  for (const { row } of properties) heat.set(row.material, row);
  makers = new Map(); for (const { row } of rows('openaec::material::product')) makers.set(row.material, [...(makers.get(row.material) ?? []), row]);
  hatches = new Map(standardFiles.flatMap((d) => d.data).filter((n) => n.attributes?.['openaec::library::hatch']).map((n) => [n.attributes['openaec::library::hatch'].key, n.attributes['openaec::library::hatch']]));
  materials = materialFiles.flatMap((d) => d.data.filter((n) => n.attributes?.['openaec::library::material']).map((n) => {
    const material = n.attributes['openaec::library::material'];
    const name = n.attributes['openaec::label'];
    return { category: 'other', base: '', ...material, name, path: n.path, nodes: [n, ...properties.filter(({ row }) => row.material === material.id).map(({ node }) => node)], document: d.header.id, colour: material.colour ?? [0.8, 0.8, 0.8], words: [name, tr(name), CATEGORIES[material.category] ?? material.category, naakt(material), material.grade ?? ''].join(' ').toLowerCase() };
  })).sort((a, b) => a.name.localeCompare(b.name, 'nl'));
  const nameOf = new Map(materials.map((m) => [m.id, m.name]));
  renders = rows('openaec::material::render').map(({ node, row }) => { const name = node.attributes['openaec::label']; return { id: row.id, material: row.material, standard: row.standard, category: row.group, look: lookOf(row), name, node, words: [name, tr(name), GROUPS[row.group] ?? '', nameOf.get(row.material) ?? ''].join(' ').toLowerCase() }; }).sort((a, b) => a.name.localeCompare(b.name, 'nl'));
  standardLook = new Map(renders.filter((r) => r.standard).map((r) => [r.material, r]));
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
  $('search').addEventListener('input', () => drawList(last));
  window.addEventListener('hashchange', route);
  drawLayers();
  route();
}

start().catch((error) => { $('found').className = 'found problem'; $('found').textContent = tr(`De materialen kunnen niet geladen worden (${error.message}).`); });
