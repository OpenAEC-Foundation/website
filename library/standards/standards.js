// Shows the drawing standards of the library. Text from the files only reaches
// the page as text.
import { readPacked } from '../packed.js';
import { MM, swatch } from '../swatch.js';
import { SPOKEN, locale, named, tr } from '../i18n.js';

const API = '../api/v1/';
const NS = 'http://www.w3.org/2000/svg';
const number = new Intl.NumberFormat(locale, { maximumFractionDigits: 2 });

function el(tag, attributes = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
  element.append(...children.filter((child) => child !== null && child !== undefined).map(tr));
  return element;
}
function svg(name, attributes = {}, ...children) {
  const element = document.createElementNS(NS, name);
  for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
  element.append(...children.map(tr));
  return element;
}

/** A line of a width and a pattern, both in millimetres on paper. */
function lineSample(width, dashes = []) {
  const stroke = Math.max(width * MM, 0.6);
  return svg('svg', { class: 'sample', viewBox: '0 0 260 16', 'aria-hidden': 'true' }, svg('line', {
    x1: 4, y1: 8, x2: 256, y2: 8, stroke: 'currentColor', 'stroke-width': stroke,
    // Dashes are multiples of the line width; a dot is half a width.
    ...(dashes.length ? { 'stroke-dasharray': dashes.map((d) => Math.max(d * width * MM, 0.8)).join(' ') } : {}),
  }));
}

/** A swatch of a hatch on its own fill, or on white. */
const hatchSample = (hatch) => swatch(hatch, { fill: hatch.fill ? `rgb(${hatch.fill.join(',')})` : '#FFFFFF', label: `Arcering ${named(hatch.names)}` });

const table = (head, rows) => el('table', {}, el('thead', {}, el('tr', {}, ...head.map((h) => el('th', {}, h)))), el('tbody', {}, ...rows.map((cells) => el('tr', {}, ...cells.map((c) => el('td', {}, c))))));
const section = (title, text, ...content) => el('section', {}, el('h2', {}, title), text ? el('p', { class: 'small' }, text) : null, ...content);
const VIEWS = { plan: 'plattegrond', 'ceiling-plan': 'plafondplan', section: 'doorsnede', elevation: 'aanzicht', model: '3D' };
const DISCIPLINES = { general: 'algemeen', architecture: 'bouwkundig', structure: 'constructie', services: 'installaties' };

async function show() {
  const list = await readPacked(`${API}nl/index.json`);
  const files = await Promise.all(list.standards.map(async (file) => ({ file, document: await (await fetch(API + file.url)).json() })));
  const all = files.flatMap(({ document }) => document.data);
  const of = (attribute) => all.filter((n) => n.attributes?.[attribute]).map((n) => n.attributes[attribute]);
  const [standard] = of('openaec::drawing::standard');
  const pens = new Map(of('openaec::drawing::pen').map((p) => [p.key, p]));
  const linePatterns = new Map(of('openaec::drawing::linestyle').map((p) => [p.key, p]));
  const hatches = of('openaec::library::hatch');
  const sets = of('openaec::hatchstandard');
  const source = all.find((n) => n.attributes?.['openaec::drawing::standard'])?.attributes['openaec::library::provenance'];

  document.getElementById('standards').replaceChildren(
    section(`Standaard ${named(standard.names)}`, source?.note,
      el('dl', { class: 'origin' },
        el('dt', {}, 'Schalen'), el('dd', {}, standard.scales.map((s) => `1:${s}`).join(', ')),
        el('dt', {}, 'Arceringen'), el('dd', {}, named(sets.find((s) => s.key === standard.hatches)?.names) || standard.hatches),
        el('dt', {}, 'Bestanden'), el('dd', {}, ...files.flatMap(({ file }, i) => [i ? ', ' : '', el('a', { href: API + file.url, download: '' }, file.url.split('/').pop())])))),
    section('Pendiktes', 'De breedte van een lijn op papier.',
      table(['Naam', 'Breedte', 'Voorbeeld'], [...pens.values()].map((p) => [named(p.names), `${number.format(p.width)} mm`, lineSample(p.width)]))),
    section('Lijnpatronen', 'De vijftien basislijnen van ISO 128-2. Getekend met een lijn van 0,35 mm.',
      table(['Nr.', 'Naam', 'Streep en tussenruimte', 'Voorbeeld'], [...linePatterns.values()].map((p) => [String(p.number ?? ''), named(p.names), p.dashes.length ? p.dashes.map((d) => number.format(d)).join(' · ') : 'geen', lineSample(0.35, p.dashes)]))),
    section('Lijnstijlen', 'Een lijnstijl is een pendikte met een lijnpatroon.',
      table(['Naam', 'Pen', 'Patroon', 'Voorbeeld'], of('openaec::drawing::line').map((l) => [named(l.names), named(pens.get(l.pen)?.names) || l.pen, named(linePatterns.get(l.pattern)?.names) || l.pattern, lineSample(pens.get(l.pen)?.width ?? 0.25, linePatterns.get(l.pattern)?.dashes)]))),
    section('Tekststijlen', 'De hoogte van tekst op papier.',
      table(['Naam', 'Hoogte', 'Voorbeeld'], of('openaec::drawing::textstyle').map((t) => [named(t.names), `${number.format(t.height)} mm`, el('span', { style: `font-size:${t.height * MM}px;line-height:1` }, 'Abc 123')]))),
    section('Soorten tekeningen', 'Wat voor tekening het is, en waarmee zij getekend wordt.',
      table(['Naam', 'Zicht', 'Discipline', 'Schalen', 'Doorgesneden', 'Erachter', 'Tekst'], of('openaec::drawing::kind').map((k) => [
        `${named(k.names)}${k.origin === 'practice' ? ' *' : ''}`, VIEWS[k.view] ?? k.view, DISCIPLINES[k.discipline] ?? k.discipline, k.scales.map((s) => `1:${s}`).join(', '),
        named(pens.get(k.cut)?.names) || k.cut, named(pens.get(k.beyond)?.names) || k.beyond, `${k.text} mm`,
      ])),
      el('p', { class: 'small' }, '* Gebruikelijk in de praktijk; het INB-Template heeft er geen tekening van, en de schalen zijn een voorstel.')),
    ...sets.map((set) => section(`Arceringen: ${named(set.names)}`, 'Op ware grootte voor een tekening op papier.',
      el('ul', { class: 'swatches' }, ...hatches.filter((h) => h.set === set.set).map((h) => el('li', {}, hatchSample(h), el('span', {}, named(h.names)), el('small', {}, `teken ${h.sign}`)))))),
  );
}

show().catch((error) => {
  const place = document.getElementById('standards');
  place.replaceChildren(el('p', { class: 'notice problem' }, `De standaarden kunnen niet geladen worden (${error.message}).`));
});
