// Brickwork from a brick and a bond, and a tiled roof from a tile and the sizes of the roof.
// The sizes come from the product lists of the library; text from them only enters the page as text.
import { readPacked } from '../packed.js';
import { buildUp } from '../core/layers.js';
import { HEAD, acrossOf, alongOf, columnsOn, fit, rowsOn, tiledRoof } from '../core/tiles.js';
import { lang, locale } from '../i18n.js';
import { viewer } from '../viewer.js';

const API = '../api/v1/';
const L = (nl, en) => (lang === 'nl' ? nl : en);
const say = (v, digits = 0) => new Intl.NumberFormat(locale, { maximumFractionDigits: digits }).format(v);
const NS = 'http://www.w3.org/2000/svg';

function el(tag, attributes = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (name.startsWith('on')) element.addEventListener(name.slice(2), value);
    else if (name in element && typeof value !== 'string') element[name] = value;
    else element.setAttribute(name, value);
  }
  element.append(...children.filter((c) => c !== null && c !== undefined));
  return element;
}
const svg = (name, attributes = {}, ...children) => { const e = document.createElementNS(NS, name); for (const [k, v] of Object.entries(attributes)) e.setAttribute(k, v); e.append(...children); return e; };

const BONDS = [['stretcher', 'Halfsteensverband', 'Stretcher bond'], ['wild', 'Wildverband', 'Random bond'], ['raking', 'Klezorenverband', 'Raking stretcher bond'], ['stack', 'Tegelverband', 'Stack bond'], ['english', 'Staand verband', 'English bond'], ['cross', 'Kruisverband', 'Cross bond'], ['flemish', 'Vlaams verband', 'Flemish bond']];
const JOINTS = [['C9C5BC', 'Cementgrijs', 'Cement grey'], ['ECE9E1', 'Wit', 'White'], ['D8C6A1', 'Zand', 'Sand'], ['77756F', 'Donkergrijs', 'Dark grey'], ['3A3A3C', 'Antraciet', 'Anthracite']];
const METHODS = { Handvorm: 'Hand-moulded', Vormbak: 'Soft-mud moulded', Strengpers: 'Extruded', Wasserstrich: 'Water-struck' };
const WOOD = [0.8, 0.66, 0.46];

const state = {
  tab: 'steen', steen: '', verband: 'stretcher', lv: 12, sv: 10, vd: 5, voeg: 'C9C5BC', lengte: 2000, hoogte: 1500, zoek: '', wijze: '', maat: '',
  pan: 'ovh-vario', kleur: '', dak: 5600, breed: 5420, helling: 40, rijen: 0, kolommen: 0, vlakken: true,
};
const KEEP = { steen: ['steen', 'verband', 'lv', 'sv', 'vd', 'voeg', 'lengte', 'hoogte'], pan: ['pan', 'kleur', 'dak', 'breed', 'helling', 'rijen', 'kolommen', 'vlakken'] };
function readHash() {
  const [tab, query] = location.hash.slice(1).split('?');
  if (KEEP[tab]) state.tab = tab;
  for (const [key, value] of new URLSearchParams(query ?? '')) if (KEEP[state.tab].includes(key)) {
    if (typeof state[key] === 'boolean') state[key] = value === 'true';
    else if (typeof state[key] !== 'number') state[key] = value;
    else if (Number.isFinite(Number(value))) state[key] = Number(value);
  }
}
const writeHash = () => history.replaceState(null, '', `#${state.tab}?${new URLSearchParams(KEEP[state.tab].map((k) => [k, state[k]]))}`);

const rgb = (hex) => [0, 2, 4].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
const finish = (colour, shine = 0.05) => ({ colour, shine });
const chip = (tints) => el('span', { class: 'chip', 'aria-hidden': 'true' }, ...(tints ?? ['BBBBBB']).map((t) => { const i = el('i'); if (/^[0-9A-F]{6}$/i.test(t)) i.style.background = `#${t}`; return i; }));

let bricks = [];
let tiles = [];
let models = [];
let view = null;
const content = document.getElementById('content');

/* Fields that write to the state. */
const change = (key, value) => { state[key] = value; update(); };
const select = (key, label, options) => el('label', {}, el('span', {}, label), el('select', { onchange: (e) => change(key, e.target.value) }, ...options.map(([value, text]) => el('option', { value, selected: value === state[key] }, text))));
const number = (key, label, min, max, step = 1) => el('label', {}, el('span', {}, label), el('input', { type: 'number', min: String(min), max: String(max), step: String(step), value: String(state[key]), onchange: (e) => { const v = Math.min(max, Math.max(min, Number(e.target.value) || min)); e.target.value = v; change(key, v); } }));
const facts = (...rows) => el('dl', { class: 'facts' }, ...rows.filter(Boolean).map(([name, value]) => el('div', {}, el('dt', {}, name), el('dd', {}, value))));

/** A list of products to choose from, a page at a time. */
function chooser(items, chosen, text, pick, size = 60) {
  const box = el('div', { class: 'products' });
  let shown = 0;
  const more = () => {
    box.querySelector('.more')?.remove();
    for (const item of items.slice(shown, shown + size)) box.append(el('button', { type: 'button', 'aria-pressed': String(item.article === chosen), onclick: (e) => { box.querySelector('[aria-pressed="true"]')?.setAttribute('aria-pressed', 'false'); e.currentTarget.setAttribute('aria-pressed', 'true'); pick(item); } }, chip(item.tints), el('span', {}, el('b', {}, item.name), el('small', {}, text(item)))));
    shown += size;
    if (shown < items.length) box.append(el('button', { type: 'button', class: 'more', onclick: more }, L(`Nog ${items.length - shown} tonen`, `Show ${items.length - shown} more`)));
  };
  more();
  return box;
}

/** A scale from the smallest to the largest size, with the chosen one on it. */
function scale([low, high], value, unit) {
  const at = (v) => (high === low ? 300 : 40 + ((v - low) / (high - low)) * 520);
  return svg('svg', { class: 'scale', viewBox: '0 0 600 74', role: 'img', 'aria-label': `${say(low)} - ${say(high)} mm, ${say(value, 1)} mm` },
    svg('rect', { x: at(low) - (high === low ? 3 : 0), y: 34, width: Math.max(6, at(high) - at(low)), height: 10, fill: '#F3D3A2' }),
    svg('path', { d: `M${at(value)} 26V52`, stroke: '#B45309', 'stroke-width': 4 }),
    svg('text', { x: at(value), y: 18, 'text-anchor': 'middle', 'font-weight': 700 }, `${unit} ${say(value, 1)}`),
    ...(high === low ? [svg('text', { x: 300, y: 68, 'text-anchor': 'middle' }, L('geen speling', 'no play'))] : [svg('text', { x: at(low), y: 68, 'text-anchor': 'middle' }, `min. ${say(low, 1)}`), svg('text', { x: at(high), y: 68, 'text-anchor': 'middle' }, `max. ${say(high, 1)}`)]));
}

/* Brickwork. */
const sizeOf = (b) => `${say(b.l, 1)} × ${say(b.b, 1)} × ${say(b.h, 1)}`;
const wantedBricks = () => {
  const words = state.zoek.toLowerCase().split(/\s+/).filter(Boolean);
  return bricks.filter((b) => (!state.wijze || b.method === state.wijze) && (!state.maat || sizeOf(b) === state.maat) && words.every((w) => `${b.name} ${b.place} ${b.article}`.toLowerCase().includes(w)));
};
function brickChoices() {
  const list = el('div');
  const found = el('p', { class: 'found', role: 'status' });
  const refill = () => { const items = wantedBricks(); found.textContent = L(`${say(items.length)} van ${say(bricks.length)} stenen`, `${say(items.length)} of ${say(bricks.length)} bricks`); list.replaceChildren(chooser(items, state.steen, (b) => `${sizeOf(b)} mm, ${L(b.method ?? '', METHODS[b.method] ?? '')}`, (b) => change('steen', b.article))); };
  const count = new Map();
  for (const b of bricks) count.set(sizeOf(b), (count.get(sizeOf(b)) ?? 0) + 1);
  const filter = (key, label, options) => el('label', {}, el('span', {}, label), el('select', { onchange: (e) => { state[key] = e.target.value; refill(); } }, ...options.map(([v, t]) => el('option', { value: v, selected: v === state[key] }, t))));
  refill();
  return [
    el('label', {}, el('span', {}, L('Steen zoeken op naam, plaats of artikelnummer', 'Find a brick by name, place or article number')), el('input', { type: 'search', value: state.zoek, oninput: (e) => { state.zoek = e.target.value; refill(); } })),
    el('div', { class: 'two' },
      filter('wijze', L('Productiewijze', 'Production'), [['', L('Alle', 'All')], ...Object.entries(METHODS).map(([a, b]) => [a, L(a, b)])]),
      filter('maat', L('Maat (l × b × h)', 'Size (l × w × h)'), [['', L('Alle', 'All')], ...[...count].sort((a, b) => b[1] - a[1]).map(([s, n]) => [s, `${s} (${n})`])])),
    found, list,
    select('verband', L('Verband', 'Bond'), BONDS.map(([id, a, b]) => [id, L(a, b)])),
    el('div', { class: 'two' }, number('lv', L('Lintvoeg (mm)', 'Bed joint (mm)'), 2, 25, 0.5), number('sv', L('Stootvoeg (mm)', 'Head joint (mm)'), 1, 25, 0.5), number('vd', L('Voeg terugliggend (mm)', 'Joint recess (mm)'), 0, 25), select('voeg', L('Kleur voeg', 'Joint colour'), JOINTS.map(([id, a, b]) => [id, L(a, b)])), number('lengte', L('Lengte muur (mm)', 'Wall length (mm)'), 300, 6000, 10), number('hoogte', L('Hoogte muur (mm)', 'Wall height (mm)'), 200, 4000, 10)),
  ];
}
function drawBricks(result) {
  const b = bricks.find((x) => x.article === state.steen);
  const rise = b.h + state.lv;
  const module = b.l + state.sv;
  const { solids } = buildUp({ layers: [{ kind: 'bond', bond: state.verband, unit: [module, rise, state.sv, state.lv], material: 'steen', mortar: 'voeg', thickness: b.b, recess: Math.min(state.vd, b.b / 2) }] }, { length: state.lengte, height: state.hoogte });
  const tints = (b.tints ?? ['A8553A']).map(rgb);
  // The middle tint most, the dark and light one spread between them.
  const shades = [tints[0], tints[1] ?? tints[0], tints[1] ?? tints[0], tints[2] ?? tints[0], (tints[1] ?? tints[0]).map((v) => v * 1.06), (tints[1] ?? tints[0]).map((v) => v * 0.94)].map((c) => c.map((v) => Math.min(1, v)));
  view?.show(solids.flatMap((s) => (s.material === 'voeg' ? [{ ...s, seamless: true, finish: finish(rgb(state.voeg)) }] : shades.map((c, k) => ({ ...s, id: `${s.id}-${k}`, single: false, finish: finish(c), boxes: s.boxes.filter((_, i) => ((i * 7919 + (i >> 2) * 104729) % 97) % shades.length === k) })).filter((p) => p.boxes.length))), new Map());
  const each = 1e6 / (module * rise);
  const joint = 1000 * b.b * (1 - (b.l * b.h) / (module * rise)) / 1000;
  const found = fit(state.hoogte, rise - 2, rise + 2);
  const near = Math.max(1, Math.round(state.hoogte / rise));
  const half = module / 2;
  const heads = Math.max(2, Math.round((state.lengte + state.sv) / half));
  result.replaceChildren(
    facts([L('Lagenmaat', 'Course height'), `${say(rise, 1)} mm`], [L('Koppenmaat', 'Header module'), `${say(half, 1)} mm`], [L('Stenen per m²', 'Bricks per m²'), say(each, 1)], b.mass && [L('Stenen, massa per m²', 'Bricks, mass per m²'), `${say(each * b.mass)} kg`], [L('Mortel per m²', 'Mortar per m²'), `${say(joint, 1)} l`], [L('Stenen in deze muur', 'Bricks in this wall'), say(Math.ceil((each * state.lengte * state.hoogte) / 1e6))]),
    el('section', { class: 'play' }, el('h2', {}, L('Past de hoogte?', 'Does the height fit?')),
      ...(found.options.length ? [el('p', {}, L(`${say(state.hoogte)} mm is te maken met de lintvoeg binnen 2 mm van de gekozen voeg:`, `${say(state.hoogte)} mm can be built with the bed joint within 2 mm of the chosen joint:`)), el('ul', {}, ...found.options.map((o) => el('li', {}, L(`${o.count} lagen, lintvoeg ${say(o.step - b.h, 1)} mm`, `${o.count} courses, bed joint ${say(o.step - b.h, 1)} mm`))))]
        : [el('p', { class: 'problem' }, L(`${say(state.hoogte)} mm past niet binnen 2 mm op de lintvoeg.`, `${say(state.hoogte)} mm does not fit within 2 mm on the bed joint.`)), el('p', {}, L(`Kies hooguit ${say(found.below, 1)} mm of minstens ${say(found.above, 1)} mm.`, `Choose at most ${say(found.below, 1)} mm or at least ${say(found.above, 1)} mm.`))]),
      el('p', {}, L(`Op de gekozen voeg: ${near} lagen is ${say(near * rise, 1)} mm.`, `At the chosen joint: ${near} courses is ${say(near * rise, 1)} mm.`)),
      el('p', {}, L(`In de breedte: een penant van ${heads} koppen is ${say(heads * half - state.sv, 1)} mm, een opening van ${heads} koppen ${say(heads * half + state.sv, 1)} mm.`, `Across: a pier of ${heads} headers is ${say(heads * half - state.sv, 1)} mm, an opening of ${heads} headers ${say(heads * half + state.sv, 1)} mm.`))),
    source(b, L(`Maatklasse ${b.tolerance ?? '-'} en ${b.range ?? '-'}: gebakken stenen wijken per partij iets af. Meet voor het uitzetten eerst stenen van de partij.`, `Size class ${b.tolerance ?? '-'} and ${b.range ?? '-'}: fired bricks differ a little per batch. Measure bricks of the batch before setting out.`)));
}
let base = '';
const source = (item, text) => el('p', { class: 'small' }, `${text} `, el('a', { href: base + item.page, rel: 'noopener' }, L(`${item.name} bij de fabrikant`, `${item.name} at the maker`)), L('. De kleur op het scherm is een benadering.', '. The colour on screen is an approximation.'));

/* Roof tiles. */
const coloursOf = (id) => tiles.filter((t) => t.model === id);
function tileChoices() {
  const colours = coloursOf(state.pan);
  if (!colours.some((t) => t.article === state.kleur)) state.kleur = colours[0]?.article ?? '';
  return [
    el('label', {}, el('span', {}, L('Dakpan', 'Roof tile')), el('select', { onchange: (e) => { Object.assign(state, { pan: e.target.value, kleur: '', rijen: 0, kolommen: 0 }); render(); } }, ...models.map((m) => el('option', { value: m.id, selected: m.id === state.pan }, `${m.name} (${m.tile.width} × ${m.tile.length})`)))),
    el('fieldset', {}, el('span', {}, L('Kleur en afwerking', 'Colour and finish')), chooser(colours, state.kleur, (t) => (t.article ? L(`Artikel ${t.article}`, `Article ${t.article}`) : ''), (t) => change('kleur', t.article))),
    el('div', { class: 'two' }, number('dak', L('Nok tot onderkant dak, langs de helling (mm)', 'Ridge to eaves along the slope (mm)'), 1000, 15000, 10), number('breed', L('Breedte tussen de gevelpannen (mm)', 'Width between the verge tiles (mm)'), 1000, 30000, 10), number('helling', L('Dakhelling (graden)', 'Roof pitch (degrees)'), 15, 75)),
    el('label', { class: 'tick' }, el('input', { type: 'checkbox', checked: state.vlakken, onchange: (e) => change('vlakken', e.target.checked) }), el('span', {}, L('Beide dakvlakken tonen', 'Show both slopes'))),
  ];
}
/** The tiles in section with their spacing. */
function section(tile, step, along) {
  const n = along ? 3 : 4;
  const loop = along ? alongOf(tile, step) : acrossOf({ ...tile, width: tile.width - tile.cover + step, cover: step });
  const total = (n - 1) * step + (along ? tile.length : tile.width);
  const k = 940 / total;
  const [low, high] = [-32, Math.max(...loop.map((p) => p[1])) + 6];
  const H = (high - low) * k + 44;
  const X = (v) => 30 + v * k;
  const Y = (v) => (high - v) * k + 4;
  const wood = (x0, x1) => svg('rect', { x: X(x0), y: Y(0), width: (x1 - x0) * k, height: 22 * k, fill: '#EAD9B0', stroke: '#4B4B55' });
  const mark = (v) => svg('path', { d: `M${X(v)} ${H - 26}v12M${X(v) - 4} ${H - 16}l8-8`, stroke: '#2A2A32', fill: 'none' });
  const from = along ? tile.length - HEAD : 0;
  return svg('svg', { class: 'cut', viewBox: `0 0 1000 ${H}`, role: 'img', 'aria-label': along ? L('Doorsnede langs de helling', 'Section along the slope') : L('Doorsnede evenwijdig aan de nok', 'Section parallel to the ridge') },
    ...(along ? [0, 1, 2].map((i) => wood(from + i * step - 50, from + i * step)) : [wood(0, total)]),
    ...Array.from({ length: n }, (_, i) => svg('polygon', { points: loop.map(([x, z]) => `${X(x + i * step)},${Y(z)}`).join(' '), fill: '#D9A184', stroke: '#2A2A32', 'stroke-width': 1 })),
    svg('path', { d: `M${X(from)} ${H - 20}H${X(from + 2 * step)}`, stroke: '#2A2A32' }), ...[0, 1, 2].map((i) => mark(from + i * step)),
    ...[0, 1].map((i) => svg('text', { x: X(from + (i + 0.5) * step), y: H - 5, 'text-anchor': 'middle' }, say(step, 1))));
}
function drawTiles(result) {
  const { tile, pitch, name } = models.find((m) => m.id === state.pan);
  const [rows, columns] = [rowsOn(tile, state.dak), columnsOn(tile, state.breed)];
  // Without a choice the middle of the play, which leaves most room both ways.
  const best = (list, key, [a, b]) => [...list].sort((p, q) => Math.abs(p[key] - (a + b) / 2) - Math.abs(q[key] - (a + b) / 2))[0];
  const row = rows.rows.find((r) => r.rows === state.rijen) ?? best(rows.rows, 'lath', tile.lath);
  const column = columns.columns.find((c) => c.columns === state.kolommen) ?? best(columns.columns, 'cover', tile.covers);
  const [lath, cover] = [row?.lath ?? (tile.lath[0] + tile.lath[1]) / 2, column?.cover ?? tile.cover];
  const chosen = tiles.find((t) => t.article === state.kleur);
  const colour = rgb(chosen?.tints?.[0] ?? 'B85A3C');
  const shine = /verglaasd|edel|satinet/.test(chosen?.name ?? '') ? 0.6 : 0.12;
  const [r, c] = [Math.min(row?.rows ?? 6, tile.lath[1] < 150 ? 12 : 7), Math.min(column?.columns ?? 7, 9)];
  const { solids } = tiledRoof({ tile, lath, cover, rows: r, columns: c, pitch: state.helling, both: state.vlakken, ridge: true });
  view?.show(solids.map((s) => ({ ...s, finish: s.material === 'keramiek' ? finish(colour.map((v) => Math.min(1, v * (0.9 + 0.2 * (s.tint ?? 0.5)))), shine) : finish(WOOD) })), new Map());
  const part = (title, found, list, key, what, chosenOne, step, limits, unit, size) => el('section', { class: 'play' }, el('h2', {}, title),
    ...(list.length ? [
      el('p', {}, L(`${say(size)} mm past op ${list.length} ${list.length > 1 ? 'manieren' : 'manier'}:`, `${say(size)} mm fits in ${list.length} ${list.length > 1 ? 'ways' : 'way'}:`)),
      el('div', { class: 'options' }, ...list.map((o) => el('button', { type: 'button', 'aria-pressed': String(o === chosenOne), onclick: () => change(key, o[what]) }, `${o[what]} × ${say(o[what === 'rows' ? 'lath' : 'cover'], 1)}`))),
      scale(limits, step, unit),
      el('p', {}, limits[0] === limits[1] ? L('Deze pan heeft hier geen speling.', 'This tile has no play here.') : L(`Nog te schuiven per pan: ${say(step - limits[0], 1)} mm krapper of ${say(limits[1] - step, 1)} mm ruimer.`, `Left to move per tile: ${say(step - limits[0], 1)} mm closer or ${say(limits[1] - step, 1)} mm wider.`)),
    ] : [
      el('p', { class: 'problem' }, L(`${say(size)} mm past niet met hele pannen.`, `${say(size)} mm does not fit with whole tiles.`)),
      el('p', {}, L(`Kies ${say(Math.floor(found.below))} of ${say(Math.ceil(found.above))} mm, of gebruik een passtuk. Het beeld toont de middelste maat.`, `Choose ${say(Math.floor(found.below))} or ${say(Math.ceil(found.above))} mm, or use a made-to-fit tile. The picture shows the middle size.`)),
    ]));
  const each = 1e6 / (lath * cover);
  const slopes = state.vlakken ? 2 : 1;
  result.replaceChildren(
    ...(state.helling < pitch ? [el('p', { class: 'notice problem' }, L(`De kleinste dakhelling voor de ${name} is ${pitch} graden. Overleg bij een flauwer dak met de fabrikant.`, `The smallest pitch for the ${name} is ${pitch} degrees. Ask the maker about a flatter roof.`))] : []),
    facts([L('Latafstand', 'Batten spacing'), `${say(lath, 1)} mm`], [L('Dekkende breedte', 'Cover'), `${say(cover, 1)} mm`], [L('Pannen per m²', 'Tiles per m²'), say(each, 1)], chosen?.mass && [L('Massa per m²', 'Mass per m²'), `${say(each * chosen.mass)} kg`],
      ...(row && column ? [[L('Pannen', 'Tiles'), say(slopes * row.rows * (column.columns - 2))], [L('Gevelpannen', 'Verge tiles'), say(slopes * row.rows * 2)], slopes === 2 && [L('Nokvorsten', 'Ridge tiles'), say(Math.ceil(state.breed / tile.ridgeTile.step))], [L('Panlat', 'Battens'), `${say((slopes * row.rows * state.breed) / 1000)} m`]] : [])),
    part(L('Speling in de lengte: de latafstand', 'Play along the slope: the batten spacing'), rows, rows.rows, 'rijen', 'rows', row, lath, tile.lath, L('latafstand', 'spacing'), state.dak), section(tile, lath, true),
    part(L('Speling in de breedte: de dekkende breedte', 'Play across: the cover'), columns, columns.columns, 'kolommen', 'columns', column, cover, tile.covers, L('dekkend', 'cover'), state.breed), section(tile, cover, false),
    source(chosen ?? { name, page: 'dak/dakpannen.html' }, L(`Gerekend met de bovenste lat ${tile.ridge} mm uit de nok en de eerste rij ${tile.eaves} mm op de voetlat. Vorm, sluiting en hulpstukken zijn vereenvoudigd. Maten zijn nominaal: leg eerst pannen van de partij uit.`, `Worked out with the top batten ${tile.ridge} mm from the ridge and the first row ${tile.eaves} mm on the eaves batten. Shape, lock and special tiles are simplified. Sizes are nominal: lay out tiles of the batch first.`)));
  hint.textContent = L(`Getoond: ${r} rijen van ${c} pannen, met gevelpannen en nok. Sleep om te draaien, scroll met Ctrl om te zoomen.`, `Shown: ${r} rows of ${c} tiles, with verges and ridge. Drag to turn, scroll with Ctrl to zoom.`);
}

let result;
let hint;
function update() {
  writeHash();
  (state.tab === 'steen' ? drawBricks : drawTiles)(result);
}
function render() {
  const tab = (id, text) => el('button', { type: 'button', 'aria-pressed': String(state.tab === id), onclick: () => { state.tab = id; render(); } }, text);
  const canvas = el('canvas', { tabIndex: 0, 'aria-label': L('3D-beeld', '3D view') });
  const stage = el('div', { class: 'stage' }, canvas);
  stage.addEventListener('wheel', (e) => { if (!e.ctrlKey && !e.metaKey) e.stopPropagation(); }, { capture: true });
  hint = el('p', { class: 'under' }, L('Sleep om te draaien, scroll met Ctrl om te zoomen.', 'Drag to turn, scroll with Ctrl to zoom.'));
  result = el('div');
  content.replaceChildren(
    el('p', { class: 'intro' }, L('Kies een steen en een verband, of een dakpan en de maten van het dak. De maten komen van de productbladen van Wienerberger, van 23 december 2026. Het merk is een voorbeeld en geen aanbeveling.', 'Choose a brick and a bond, or a roof tile and the sizes of the roof. The sizes come from the product sheets of Wienerberger of 23 December 2026. The make is an example and not a recommendation.')),
    el('div', { class: 'tabs', role: 'group', 'aria-label': L('Soort', 'Kind') }, tab('steen', L('Metselwerk', 'Brickwork')), tab('pan', L('Dakpannen', 'Roof tiles'))),
    el('div', { class: 'desk' }, el('form', { class: 'choose', onsubmit: (e) => e.preventDefault() }, ...(state.tab === 'steen' ? brickChoices() : tileChoices())), el('div', {}, stage, hint, result)));
  view = viewer(canvas, [0, 0], state.tab === 'steen' ? [0.5, -0.25] : [-0.62, -0.62]);
  view?.zoomBy(state.tab === 'steen' ? 1.4 : 1.25);
  if (!view) stage.replaceChildren(el('p', { class: 'notice' }, L('Deze browser kan geen 3D tonen.', 'This browser cannot show 3D.')));
  update();
}

const json = async (url) => { const answer = await fetch(API + url); if (!answer.ok) throw new Error(`${answer.status} ${url}`); return answer.json(); };
try {
  document.documentElement.lang = lang;
  if (lang !== 'nl') { document.title = 'Brick and roof tile generator | OpenAEC Library'; document.querySelector('h1').textContent = 'Brick and roof tile generator'; document.querySelector('.back').textContent = 'To the library'; }
  const list = await readPacked(`${API}nl/index.json`);
  const roof = list.families.find((f) => f.id === 'nl-dakpannen');
  const [family, ...products] = await Promise.all([json(roof.files.family.url), ...list.products.map((p) => json(p.url))]);
  models = family.data.filter((n) => n.attributes['openaec::library::shape']?.tile).map((n) => ({ id: n.attributes['openaec::library::type'].id, name: n.attributes['openaec::label'].replace('Dakpan ', ''), tile: n.attributes['openaec::library::shape'].tile, pitch: Number(/minimaal (\d+)/.exec(n.attributes['openaec::library::type'].aliases.join(' '))?.[1]) }));
  for (const p of products) { const { kind, items, base: site } = p.data[0].attributes['openaec::library::products']; base = site; if (kind === 'brick') bricks = items; else tiles = items; }
  readHash();
  if (!bricks.some((b) => b.article === state.steen)) state.steen = (bricks.find((b) => b.name === 'Agena HV WF') ?? bricks[0]).article;
  if (!models.some((m) => m.id === state.pan)) state.pan = 'ovh-vario';
  if (!BONDS.some(([id]) => id === state.verband)) state.verband = 'stretcher';
  if (!JOINTS.some(([id]) => id === state.voeg)) state.voeg = JOINTS[0][0];
  render();
} catch (error) {
  content.replaceChildren(el('p', { class: 'notice problem' }, L(`De producten kunnen niet geladen worden (${error.message}).`, `The products cannot be loaded (${error.message}).`)));
}
