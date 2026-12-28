// The least and the largest batten spacing of a roof tile, each as a section up the slope.
import { hangs, upSlope } from './core/battens.js';
import { locale } from './i18n.js';

const NS = 'http://www.w3.org/2000/svg';
const make = (name, attributes, text) => {
  const element = document.createElementNS(NS, name);
  for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
  if (text !== undefined) element.textContent = text;
  return element;
};
const size = new Intl.NumberFormat(locale, { maximumFractionDigits: 1, useGrouping: false });
const pathOf = (points) => `M${points.map(([x, z]) => `${x},${-z}`).join('L')}Z`;

/** One section; `wide` gives both drawings the same scale. */
function section(tile, lath, { label, colour, wood, wide }) {
  const { tiles, battens, counter, hooks, overlap, foot, head } = upSlope(tile, lath);
  const font = 24;
  const [low, high] = [counter[2], Math.max(...tiles.flat().map((p) => p[1]))];
  const x0 = counter[0] - 30;
  const [above, below] = [-high - 40, -low + 45];
  const svg = make('svg', { class: 'drawing', viewBox: `${x0} ${above - 50} ${wide + 60} ${below - above + 65}`, role: 'img', 'aria-label': label });
  svg.append(make('path', { class: 'section', 'vector-effect': 'non-scaling-stroke', style: `fill:${wood}`, d: pathOf([[counter[0], counter[2]], [counter[1], counter[2]], [counter[1], counter[3]], [counter[0], counter[3]]]) }));
  for (const b of battens) svg.append(make('path', { class: 'section', 'vector-effect': 'non-scaling-stroke', style: `fill:${wood}`, d: pathOf(b) }));
  for (const t of tiles) svg.append(make('path', { class: 'section', 'vector-effect': 'non-scaling-stroke', style: `fill:${colour}`, d: pathOf(t) }));
  const line = (kind, a, b, c, d) => svg.append(make('line', { class: kind, 'vector-effect': 'non-scaling-stroke', x1: a, y1: b, x2: c, y2: d }));
  const span = (from, to, y, text, start) => {
    for (const x of [from, to]) { line('extension', x, start, x, y + (start > y ? -8 : 8)); line('dimension', x - 7, y + 7, x + 7, y - 7); }
    line('dimension', from, y, to, y);
    svg.append(make('text', { x: (from + to) / 2, y: y - 9, 'font-size': font }, text));
  };
  hooks.slice(1).forEach((h, i) => span(hooks[i], h, below, size.format(lath), 0));
  // The overlap lies between the foot of the second tile and the head of the first.
  span(foot, head, above, size.format(overlap), -high + 15);
  span(counter[0], foot, above, size.format(lath), -high + 15);
  return svg;
}

/** The section of the page with both drawings, or null for a component that does not hang on battens. */
export function battenSpacing({ el, tr, materials, values, type }) {
  const tile = hangs(values, type);
  if (!tile) return null;
  const css = (name, other) => { const c = materials?.get(name)?.colour; return c?.some(Boolean) ? `rgb(${c.map((v) => Math.round(v * 255)).join(' ')})` : other; };
  const own = values.kleur ?? values.material;
  const looks = { colour: !own || own === 'keramiek' ? '#D08A63' : css(own, '#D08A63'), wood: css('hout-vuren-c18', '#E9C98F') };
  const cases = tile.least === tile.most ? [['Panlatafstand', tile.least]] : [['Kleinste panlatafstand', tile.least], ['Grootste panlatafstand', tile.most]];
  const wide = tile.length + 2 * tile.most + 60;
  return el('section', { class: 'wide battens' }, el('h2', {}, tr('Doorsnede met panlatafstand')),
    el('div', {}, ...cases.map(([title, lath]) => el('figure', {},
      el('figcaption', {}, el('b', {}, `${tr(title)} ${size.format(lath)} mm`), `, ${tr('overlap')} ${size.format(tile.length - lath)} mm`),
      section(tile, lath, { ...looks, wide, label: `${tr(title)} ${size.format(lath)} mm` })))),
    el('p', { class: 'small' }, tr('Gemeten langs de helling, van bovenkant panlat tot bovenkant panlat. De pan is als vlakke strook getekend; de golf en de zijsluiting staan in de andere aanzichten.')),
    tile.least === tile.most ? el('p', { class: 'small' }, tr('Bij deze pan ligt de panlatafstand vast.')) : null);
}
