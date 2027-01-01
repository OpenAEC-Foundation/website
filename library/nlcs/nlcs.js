// NLCS, the Dutch CAD standard, as a page: layers with their pen, line types, hatches, colours and
// symbols. Text from the files only reaches the page as text.
import { readPacked } from '../packed.js';
import { API, el } from '../texts.js';
import { lang, locale } from '../i18n.js';
import { csvFile, hatchWidth, layHatch, layLine, layerName, linFile, patFile, penOf } from './layers.js';

const PAGE = 60;
const NS = 'http://www.w3.org/2000/svg';
const amount = (n) => new Intl.NumberFormat(locale).format(n);
const millimetres = (n) => `${new Intl.NumberFormat(locale).format(n)} mm`;
const svg = (name, attributes = {}, ...children) => { const e = document.createElementNS(NS, name); for (const [k, v] of Object.entries(attributes)) e.setAttribute(k, v); e.append(...children); return e; };
const fixed = (v) => v.toFixed(2);
/** White, yellow and other pale colours do not show on this page: they get a dark ground. */
const pale = (hex) => { const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)); return 0.3 * r + 0.59 * g + 0.11 * b > 165; };

let standard;
let shapes;
let colours;
let linetypes;

/** A line type drawn out, with its shapes and letters. */
function lineSample(type, { hex = '#1C1917', weight = 0.25, width = 60 } = {}) {
  const { dashes, marks } = layLine(type?.pieces ?? [], width);
  const lines = dashes.map(([a, b]) => `M${fixed(a)} 0H${fixed(Math.max(b, a + 0.05))}`);
  const parts = [];
  for (const { at, shape, text, scale, x = 0, y = 0, rotation = 0 } of marks) {
    if (text !== undefined) { const t = svg('text', { x: fixed(at + x), y: fixed(-y), 'font-size': fixed(scale * 1.35), fill: hex, stroke: 'none' }); t.textContent = text; parts.push(t); continue; }
    const place = `translate(${fixed(at + x)} ${fixed(-y)}) rotate(${-rotation}) scale(${scale} ${-scale})`;
    parts.push(svg('path', { transform: place, d: (shapes.get(shape) ?? []).map((l) => `M${l.map((p) => p.join(' ')).join('L')}`).join(''), 'stroke-width': fixed(Math.max(0.2, weight) / scale) }));
  }
  return svg('svg', { class: `nlcs-line${pale(hex) ? ' on-dark' : ''}`, viewBox: `-1 -4.5 ${width + 2} 9`, 'aria-hidden': 'true' },
    svg('g', { fill: 'none', stroke: hex, 'stroke-width': fixed(Math.max(0.2, weight)), 'stroke-linecap': 'round', translate: 'no' }, svg('path', { d: lines.join('') }), ...parts));
}
function hatchSample(hatch) {
  const w = hatchWidth(hatch.lines); const h = w * 0.6;
  const d = layHatch(hatch.lines, w, h).map(([[a, b], [c, e]]) => `M${a.toPrecision(5)} ${(h - b).toPrecision(5)}L${c.toPrecision(5)} ${(h - e).toPrecision(5)}`).join('');
  return svg('svg', { class: 'nlcs-hatch', viewBox: `0 0 ${w} ${h}`, 'aria-hidden': 'true' }, svg('path', { d, fill: 'none', stroke: '#1C1917', 'stroke-width': 1, 'vector-effect': 'non-scaling-stroke' }));
}
const swatchOf = (number) => el('span', { class: 'nlcs-colour' }, el('i', { style: `background:${colours.get(number) ?? '#FFF'}` }), String(number));

function save(name, content) {
  const address = URL.createObjectURL(new Blob([content], { type: 'text/plain;charset=utf-8' }));
  const a = el('a', { href: address, download: name });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(address), 5000);
}
const option = (value, label) => el('option', { value }, label);
const field = (label, input) => el('label', {}, el('span', {}, label), input);

/** A list to search, a page at a time. `draw` makes the rows of what is found. */
function finder({ items, words, choices = [], placeholder, unit, draw, top }) {
  const search = el('input', { type: 'search', autocomplete: 'off', placeholder });
  const found = el('p', { class: 'found', role: 'status' });
  const place = el('div', {});
  const more = el('button', { type: 'button', class: 'button', onclick: () => { shown += PAGE; show(); } }, 'Toon meer');
  let shown = PAGE;
  function show() {
    const asked = search.value.toLowerCase().split(/[\s_-]+/).filter(Boolean);
    const matches = items.filter((i) => asked.every((w) => words(i).includes(w)) && choices.every((c) => !c.test || !c.input.value || c.test(i, c.input.value)));
    found.textContent = `${amount(matches.length)} ${unit}`;
    place.replaceChildren(draw(matches.slice(0, shown)));
    more.hidden = matches.length <= shown;
  }
  for (const input of [search, ...choices.map((c) => c.input)]) input.addEventListener('input', () => { shown = PAGE; show(); });
  show();
  return el('div', {}, top, el('form', { class: 'code-search', onsubmit: (e) => e.preventDefault() }, field('Zoeken', search), ...choices.map((c) => field(c.label, c.input))), found, place, more);
}
const table = (head, rows) => el('div', { class: 'scroll' }, el('table', {}, el('thead', {}, el('tr', {}, ...head.map((h) => el('th', { scope: 'col' }, h)))), el('tbody', {}, ...rows)));
const words = (text) => text.toLowerCase().replace(/[_-]/g, ' ');

function layers() {
  const status = el('select', {}, ...standard.statuses.filter((s) => s.code !== 'X').map((s) => option(s.code, `${s.code} · ${s.name}`)));
  const discipline = el('select', {}, ...standard.disciplines.filter((d) => d.code !== 'XX').map((d) => option(d.code, `${d.code} · ${d.name}`)));
  const element = el('select', {}, ...[['G', 'G · geometrie'], ['A', 'A · arcering'], ['S', 'S · symbool']].map(([v, l]) => option(v, l)));
  const group = el('select', {}, option('', 'Alle'), ...standard.groups.filter((g) => standard.objects.some((o) => o.code.startsWith(`${g.code}-`))).sort((a, b) => a.code.localeCompare(b.code)).map((g) => option(g.code, `${g.code} · ${g.name}`)));
  const choice = () => ({ status: status.value, discipline: discipline.value, element: element.value });
  const about = el('p', { class: 'small' }, 'Een laagnaam bestaat uit status, discipline, hoofdgroep, object en element, bijvoorbeeld N-WE-GC-DAMWAND_STAAL-G. Kies hieronder de status en de discipline; de naam, kleur, dikte en lijn volgen vanzelf.');
  return finder({
    // The layers of the drawing sheet itself come last.
    items: [...standard.objects].sort((a, b) => (a.discipline === 'XX') - (b.discipline === 'XX')), words: (o) => words(o.code), placeholder: 'bijvoorbeeld damwand of trottoirband', unit: 'lagen', top: about,
    choices: [{ label: 'Status', input: status }, { label: 'Discipline', input: discipline }, { label: 'Hoofdgroep', input: group, test: (o, v) => o.code.startsWith(`${v}-`) }, { label: 'Element', input: element, test: (o, v) => v === 'G' || (o.elements ?? []).includes(v) }],
    draw: (rows) => table(['Laag', 'Kleur', 'Dikte', 'Lijntype'], rows.map((o) => {
      const pen = penOf(o, status.value, standard.statuses);
      const name = layerName(o, choice());
      return el('tr', {}, el('th', { scope: 'row', translate: 'no' }, name), ...(pen ? [el('td', {}, swatchOf(pen.colour)), el('td', { class: 'nowrap' }, millimetres(pen.lineweight)), el('td', {}, lineSample(linetypes.get(pen.linetype), { hex: colours.get(pen.colour), weight: pen.lineweight }), el('small', { translate: 'no' }, pen.linetype))] : [el('td', { colspan: '3' }, 'Niet in gebruik bij deze status')]));
    })),
  });
}
const lines = () => {
  const group = el('select', {}, option('', 'Alle'), ...standard.groups.filter((g) => standard.linetypes.some((l) => l.group === g.code)).sort((a, b) => a.code.localeCompare(b.code)).map((g) => option(g.code, `${g.code} · ${g.name}`)));
  return finder({ items: standard.linetypes, words: (l) => words(l.name), placeholder: 'bijvoorbeeld gas of geluid', unit: 'lijntypen', choices: [{ label: 'Hoofdgroep', input: group, test: (l, v) => l.group === v }],
    draw: (rows) => table(['Naam', 'Voorbeeld'], rows.map((l) => el('tr', {}, el('th', { scope: 'row', translate: 'no' }, l.name), el('td', {}, lineSample(l, { width: 90 }))))) });
};
const librariesOf = (kind) => el('select', {}, option('', 'Alle'), ...standard.libraries.filter((l) => l.kind === kind).map((l) => option(l.code, `${l.code} · ${l.name}`)));
const hatches = () => finder({ items: standard.hatches, words: (h) => words(`${h.name} ${h.description}`), placeholder: 'bijvoorbeeld beton of klinkers', unit: 'arceringen', choices: [{ label: 'Bibliotheek', input: librariesOf('hatch'), test: (h, v) => h.library === v }],
  draw: (rows) => el('ul', { class: 'nlcs-hatches' }, ...rows.map((h) => el('li', {}, hatchSample(h), el('small', { translate: 'no' }, h.name)))) });
const FILES = 'https://github.com/nl-digigo/NLCS/raw/main/symbolen/autocad/';
const symbols = () => finder({ items: standard.symbols, words: (s) => words(s.name), placeholder: 'bijvoorbeeld bolder of lichtmast', unit: 'symbolen', choices: [{ label: 'Bibliotheek', input: librariesOf('symbol'), test: (s, v) => s.library === v }],
  top: el('p', { class: 'small' }, 'De symbolen zijn DWG-bestanden. De links halen ze op bij DigiGO, dat ze beheert.'),
  draw: (rows) => table(['Symbool', 'Bestand'], rows.map((s) => el('tr', {}, el('th', { scope: 'row', translate: 'no' }, s.name), el('td', {}, s.file ? el('a', { href: FILES + s.file.split('/').map(encodeURIComponent).join('/') }, 'DWG') : 'Geen bestand bij de bron')))) });
const inks = () => el('div', {},
  el('h2', {}, 'Lijndikten'), table(['Dikte', 'Dunner', 'Dikker', 'Voorbeeld'], standard.lineweights.map((w) => el('tr', {}, el('th', { scope: 'row' }, millimetres(w.width)), el('td', {}, w.thinner ? millimetres(w.thinner) : ''), el('td', {}, w.thicker ? millimetres(w.thicker) : ''), el('td', {}, lineSample(null, { weight: w.width }))))),
  el('p', { class: 'small' }, 'Lijngroep 0,35 gebruikt 0,18, 0,35 en 0,7 mm. Dunner en dikker geven aan waar je naar uitwijkt als een tekening anders niet leesbaar is.'),
  el('h2', {}, 'Statussen'), table(['Code', 'Betekenis', 'Getekend als'], standard.statuses.map((s) => el('tr', {}, el('th', { scope: 'row' }, s.code), el('td', {}, s.name), el('td', {}, s.shownAs)))),
  el('h2', {}, 'Kleuren'), el('ul', { class: 'nlcs-colours' }, ...standard.colours.map((c) => el('li', { title: c.hex }, swatchOf(c.number)))));
function downloads(file) {
  const status = el('select', {}, ...standard.statuses.filter((s) => s.code !== 'X').map((s) => option(s.code, `${s.code} · ${s.name}`)));
  const discipline = el('select', {}, ...standard.disciplines.filter((d) => d.code !== 'XX').map((d) => option(d.code, `${d.code} · ${d.name}`)));
  const button = (label, run) => el('button', { type: 'button', class: 'button', onclick: run }, label);
  return el('div', {},
    el('h2', {}, 'Lagen'), el('p', {}, 'Een tabel met elke laag van één status en discipline, met kleur, lijndikte en lijntype. Opent in een rekenblad.'),
    el('form', { class: 'code-search', onsubmit: (e) => e.preventDefault() }, field('Status', status), field('Discipline', discipline), button('Lagen als CSV', () => save(`NLCS-lagen-${status.value}-${discipline.value}.csv`, csvFile(standard, { status: status.value, discipline: discipline.value })))),
    el('h2', {}, 'Lijntypen en arceringen'), el('p', {}, 'Voor tekenprogramma’s die LIN- en PAT-bestanden lezen. De lijntypen gebruiken het vormenbestand NLCS.shx; zet dat in dezelfde map.'),
    el('p', { class: 'nlcs-buttons' }, button('Lijntypen (LIN)', () => save('NLCS.lin', linFile(standard))), button('Arceringen (PAT)', () => save('NLCS.pat', patFile(standard))), el('a', { class: 'button', href: 'https://github.com/nl-digigo/NLCS/raw/main/lijntypes/autocad/NLCS.shx' }, 'NLCS.shx bij DigiGO')),
    el('h2', {}, 'De hele standaard'), el('p', { class: 'nlcs-buttons' }, el('a', { class: 'button', href: API + file.url, download: 'nlcs-standard.ifcx' }, 'Alles als IFCX')));
}

async function show() {
  const [file] = (await readPacked(`${API}nl/index.json`)).cadStandards ?? [];
  if (!file) throw new Error('niet in de bibliotheek');
  const { attributes } = (await readPacked(API + file.url)).data[0];
  standard = attributes['openaec::library::cadstandard'];
  shapes = new Map(standard.shapes.map((s) => [s.name, s.lines]));
  // Colour 7 is black on a white sheet and white on a black screen; here it is black.
  colours = new Map(standard.colours.map((c) => [c.number, c.number === 7 ? '#000000' : c.hex]));
  linetypes = new Map(standard.linetypes.map((l) => [l.name, l]));
  const tabs = [['lagen', 'Lagen', layers], ['lijntypen', 'Lijntypen', lines], ['arceringen', 'Arceringen', hatches], ['symbolen', 'Symbolen', symbols], ['kleuren', 'Kleuren en dikten', inks], ['downloads', 'Downloads', () => downloads(file)]];
  const place = el('div', { class: 'nlcs-part' });
  const bar = el('div', { class: 'kinds', role: 'group', 'aria-label': 'Onderdeel van NLCS' }, ...tabs.map(([id, name]) => el('button', { type: 'button', 'data-id': id, onclick: () => { history.replaceState(null, '', `#${id}`); choose(id); } }, name)));
  function choose(id) {
    const [key, , make] = tabs.find((t) => t[0] === id) ?? tabs[0];
    for (const button of bar.children) button.setAttribute('aria-pressed', String(button.dataset.id === key));
    place.replaceChildren(make());
  }
  window.addEventListener('hashchange', () => choose(window.location.hash.slice(1)));
  const source = el('p', { class: 'small nlcs-source' }, el('a', { href: standard.uri }, lang === 'nl' ? `Bron: NLCS ${standard.version} van DigiGO, ${standard.licence}` : `Source: NLCS ${standard.version} by DigiGO, ${standard.licence}`), '. ', el('span', {}, 'Ingekort en omgezet door OpenAEC. DigiGO beheert de standaard; bij verschil geldt de bron.'), ' ', el('a', { href: '../codes/#nlcs' }, 'Onderdelen met een NLCS-code'));
  document.getElementById('content').replaceChildren(bar, place, source);
  choose(window.location.hash.slice(1));
}
show().catch((error) => document.getElementById('content').replaceChildren(el('p', { class: 'notice problem' }, `De standaard kan niet geladen worden (${error.message}).`)));
