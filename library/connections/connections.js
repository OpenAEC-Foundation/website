// Bill of quantities of the connections: numbers, weight and supplier.
import { readPacked } from '../packed.js';
import { API, el, fail } from '../texts.js';
import { locale, named, tr } from '../i18n.js';

const number = (value, digits = 2) => new Intl.NumberFormat(locale, { minimumFractionDigits: digits, maximumFractionDigits: digits }).format(value);
const json = async (address) => { const response = await fetch(address); if (!response.ok) throw new Error(String(response.status)); return response.json(); };

async function show() {
  const [rows, list] = await Promise.all([json(`${API}nl/connections.json`), readPacked(`${API}nl/index.json`)]);
  const names = new Map(list.families.map((f) => [f.id, named(f.names)]));
  const byPath = new Map(rows.map((r) => [r.path, r]));
  const counts = new Map();
  const search = el('input', { type: 'search', autocomplete: 'off' });
  const supplier = el('select', {}, ...['Alles', 'Generiek', ...new Set(rows.map((r) => r.product?.manufacturer).filter(Boolean))].map((s) => el('option', { value: s }, s)));
  const only = el('input', { type: 'checkbox' });
  const total = el('p', { class: 'found', role: 'status' });
  const body = el('tbody');
  const lines = [...rows].sort((a, b) => Boolean(a.product) - Boolean(b.product) || names.get(a.family).localeCompare(names.get(b.family), 'nl')).map((row) => {
    const sum = el('td', { class: 'amount' }, '');
    const input = el('input', { type: 'number', min: '0', step: '1', inputmode: 'numeric', 'aria-label': `Aantal ${row.name}` });
    input.addEventListener('input', () => {
      const n = Math.max(0, Math.floor(input.valueAsNumber || 0));
      if (n) counts.set(row, n); else counts.delete(row);
      sum.textContent = n ? number(n * row.mass) : '';
      add();
    });
    const other = row.product ? byPath.get(row.generic) : null;
    return {
      row,
      words: [row.name, names.get(row.family), row.product?.manufacturer, row.product?.article, row.product?.mark, row.product?.finish].join(' ').toLowerCase(),
      line: el('tr', {}, el('td', {}, el('a', { href: `../#/${row.family}/${row.type}` }, row.name)), el('td', {}, names.get(row.family)),
        el('td', {}, row.product ? [row.product.manufacturer, row.product.mark && `merk ${row.product.mark}`].filter(Boolean).join(', ') : row.products.length ? `generiek, ${row.products.length} ${row.products.length === 1 ? 'product' : 'producten'}` : 'generiek'),
        el('td', {}, other ? el('a', { href: `../#/${other.family}/${other.type}` }, other.name) : ''),
        el('td', { class: 'amount' }, number(row.mass, 3)), el('td', { class: 'count' }, input), sum),
    };
  });
  function add() {
    const pieces = [...counts.values()].reduce((a, b) => a + b, 0);
    const mass = [...counts].reduce((sum, [row, n]) => sum + n * row.mass, 0);
    total.textContent = tr(pieces ? `${pieces} stuks, samen ${number(mass)} kg` : 'Nog geen aantallen ingevuld.');
    save.disabled = !pieces;
  }
  const filter = () => {
    const wanted = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    body.replaceChildren(...lines.filter(({ row, words }) => wanted.every((w) => words.includes(w))
      && (supplier.value === 'Alles' || (row.product?.manufacturer ?? 'Generiek') === supplier.value)
      && (!only.checked || counts.has(row))).map(({ line }) => line));
  };
  const save = el('button', { type: 'button', onclick: () => {
    const cell = (v) => `"${String(v ?? '').replaceAll('"', '""')}"`;
    const plain = (v) => String(Number(v.toFixed(3))).replace('.', ',');
    // The path is the key that a cost library refers to.
    const text = [['Aantal', 'Naam', 'Soort', 'Fabrikant / leverancier', 'Artikel', 'Afwerking', 'Gewicht per stuk [kg]', 'Gewicht totaal [kg]', 'Object'].map(tr),
      ...[...counts].map(([r, n]) => [n, r.name, names.get(r.family), r.product?.manufacturer, r.product?.article, r.product?.finish, plain(r.mass), plain(n * r.mass), r.path])].map((r) => r.map(cell).join(';')).join('\r\n');
    const url = URL.createObjectURL(new Blob([`\uFEFF${text}`], { type: 'text/csv' }));
    el('a', { href: url, download: 'prefab-verbindingen.csv' }).click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } }, 'Download als CSV');
  search.addEventListener('input', filter);
  supplier.addEventListener('change', filter);
  only.addEventListener('change', filter);
  filter();
  add();
  document.getElementById('content').replaceChildren(
    el('div', { class: 'search' }, el('label', {}, el('span', {}, 'Zoeken op naam, artikel of merk'), search), el('label', {}, el('span', {}, 'Fabrikant / leverancier'), supplier),
      el('label', { class: 'check' }, only, el('span', {}, 'Alleen ingevulde regels'))),
    total, save,
    el('div', { class: 'schedule' }, el('table', {}, el('thead', {}, el('tr', {}, ...['Maat', 'Soort', 'Fabrikant / leverancier', 'Generiek', 'Gewicht [kg]', 'Aantal', 'Totaal [kg]'].map((t) => el('th', { scope: 'col' }, t)))), body)),
    el('p', { class: 'small' }, 'Het gewicht volgt uit de vorm en 7850 kg/m³ voor staal of 8000 kg/m³ voor rvs. Bij stekkenbakken telt alleen de wapening; bij gaines is de blikdikte een aanname van 0,3 mm.'),
  );
}
show().catch(fail);
