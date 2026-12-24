// The load chart of a crane, tied to its model: the table shows what the crane in the picture
// carries, and a click on a load puts the crane in that position.
import { capacity, chartHolds, lengthsFor, loadOf, radiiOf, rowOf, valuesFor } from './core/load-chart.js';

/** The section of the page; `show(values)` follows the model and `set(values)` moves it. */
export function loadChart({ el, number, link, named, locale, chart, radiusAt, set, plan }) {
  const radii = radiiOf(chart);
  const several = chart.columns.length > 1;
  const cells = [];
  let now = null;
  const wanted = el('input', { type: 'number', inputmode: 'decimal', min: '0', step: '0.1', placeholder: 'bijvoorbeeld 2,5', oninput: () => mark() });
  const answer = el('p', { class: 'load-now', role: 'status' });
  const advice = el('p', { class: 'small' });
  const cell = (column, radius) => {
    const c = chart.columns[column];
    const load = c.radii.includes(radius) ? loadOf(c, radius) : null;
    if (load === null) return el('td', { class: 'empty' }, '–');
    const button = el('button', { type: 'button', title: 'Zet de kraan in deze stand', onclick: () => set(valuesFor(chart, c.length, radius, radiusAt)) }, number(load, 2));
    const td = el('td', {}, button);
    cells.push({ column, radius, load, td });
    return td;
  };
  const table = el('table', {},
    el('thead', {},
      several ? el('tr', {}, el('th', { scope: 'col', rowspan: '2' }, 'Vlucht [m]'), el('th', { scope: 'colgroup', colspan: String(chart.columns.length) }, 'Gieklengte [m]')) : null,
      el('tr', {}, ...(several ? chart.columns.map((c) => el('th', { scope: 'col' }, number(c.length, 1))) : [el('th', { scope: 'col' }, 'Vlucht [m]'), el('th', { scope: 'col' }, 'Last [t]')]))),
    el('tbody', {}, ...radii.map((radius) => el('tr', {}, el('th', { scope: 'row' }, number(radius, 2)), ...chart.columns.map((_, i) => cell(i, radius))))));
  const box = el('div', { class: 'load-table', tabindex: '0', role: 'group', 'aria-label': 'Lastentabel' }, table);

  function mark() {
    if (!now) return;
    const { load, radius, columns } = capacity(chart, now);
    const need = wanted.valueAsNumber;
    const asked = need > 0;
    const holds = chartHolds(chart, now);
    for (const c of cells) {
      const row = rowOf(chart.columns[c.column], radius);
      const here = holds && columns.includes(c.column) && row !== null && chart.columns[c.column].radii[row] === c.radius;
      c.td.className = [here ? 'here' : '', asked ? (c.load >= need ? 'enough' : 'short') : ''].join(' ').trim();
      if (here) c.td.setAttribute('aria-current', 'true'); else c.td.removeAttribute('aria-current');
    }
    answer.className = `load-now${load === null || (asked && load < need) ? ' no' : ''}`;
    answer.replaceChildren(...(!holds ? [el('span', {}, 'De tabel geldt niet voor deze stand.')]
      : load === null ? [el('span', {}, 'Deze stand valt buiten de lastentabel.')]
        : [el('b', {}, `${number(load, 2)} t`), el('span', {}, `bij ${number(radius, 1)} m vlucht`), ...(asked ? [el('span', {}, load >= need ? 'Genoeg voor deze last.' : 'Te weinig voor deze last.')] : [])]));
    const fits = asked && several ? lengthsFor(chart, need, radius) : [];
    advice.replaceChildren(...(!asked || !several || !radius ? [] : [el('span', {}, fits.length ? `Gieklengten die dit bij ${number(radius, 1)} m dragen: ${fits.map((f) => number(f.length, 1)).join(' / ')} m` : `Geen gieklengte draagt dit bij ${number(radius, 1)} m`)]));
  }
  const section = el('section', { class: 'wide load-chart' }, el('h2', {}, 'Lastentabel'),
    el('div', { class: 'load-top' },
      el('div', {}, el('span', { class: 'small' }, 'De kraan op de tekening draagt'), answer),
      el('div', {}, el('label', {}, el('span', {}, 'Last om te hijsen [t]'), wanted), advice)),
    box,
    el('p', {}, el('a', { class: 'to-plan', href: plan }, 'Teken een hijsplan met deze kraan')),
    el('p', { class: 'small' }, 'Klik op een last om de kraan in die stand te zetten. Lasten in ton. Tussen twee regels of twee gieklengten geldt de kleinste last.'),
    el('p', { class: 'small' }, 'Trek het gewicht van haakblok en hijsgereedschap van de last af, tenzij de kraanleverancier anders aangeeft.'),
    el('p', { class: 'warning' }, 'Voor een oriëntatie. Gebruik voor een hijsplan altijd de tabel van de kraan die komt.'),
    el('dl', { class: 'origin' },
      el('dt', {}, 'Tabel van'), el('dd', {}, chart.crane),
      el('dt', {}, 'Opstelling'), el('dd', {}, named(chart.setup)),
      el('dt', {}, 'Bron'), el('dd', {}, link(chart.url, chart.source), `, geraadpleegd op ${new Date(`${chart.consulted}T00:00:00`).toLocaleDateString(locale, { day: 'numeric', month: 'long', year: 'numeric' })}`)));
  return { section, show: (values) => { now = values; mark(); } };
}
