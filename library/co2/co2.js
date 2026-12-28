// The CO2 values of materials, straight from the IFCX file of the library.
// Text from the file only reaches the page as text.
import { readPacked } from '../packed.js';
import { lang, locale, named } from '../i18n.js';

const API = '../api/v1/';
const t = (nl, en) => (lang === 'nl' ? nl : en);
const main = document.getElementById('co2');
const UNITS = { kg: 'kg', m2: 'm²', m3: 'm³' };
const number = (v) => new Intl.NumberFormat(locale, { maximumSignificantDigits: 3 }).format(v);

function el(tag, attributes = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (name.startsWith('on')) element.addEventListener(name.slice(2), value);
    else if (value !== null && value !== undefined) element.setAttribute(name, value);
  }
  element.append(...children.flat().filter((c) => c !== null && c !== undefined));
  return element;
}

const STAGES = [
  ['A1-A3', t('Maken', 'Making'), ['A1-A3']], ['A4-A5', t('Vervoer en bouw', 'Transport and building'), ['A4', 'A5']],
  ['C1-C4', t('Sloop en verwerking', 'Demolition and processing'), ['C1', 'C2', 'C3', 'C4']], ['D', t('Na de levensduur', 'Beyond its life'), ['D']],
];
/** The values of a stage per unit: one sum, or one per scenario when the source gives several. */
function stage(row, modules) {
  const mine = row.values.filter((v) => modules.includes(v.module));
  if (!mine.length) return [];
  const scenarios = [...new Set(mine.map((v) => v.scenario).filter(Boolean))];
  const sum = (s) => mine.filter((v) => !v.scenario || v.scenario === s).reduce((n, v) => n + v.value, 0) / row.amount;
  return scenarios.length ? scenarios.map((s) => ({ scenario: s, value: sum(s) })) : [{ value: sum() }];
}
const cell = (list) => el('td', { class: 'n' }, list.map(({ scenario, value }) => (scenario ? el('div', { class: value < 0 ? 'low' : null }, number(value), el('small', {}, scenario)) : el('span', { class: value < 0 ? 'low' : null }, number(value)))));

const start = async () => {
  const json = async (url) => { const r = await fetch(API + url, { cache: 'no-cache' }); if (!r.ok) throw new Error(String(r.status)); return r.json(); };
  const list = await readPacked(`${API}nl/index.json`);
  const file = list.materialValues.find((f) => f.kind === 'co2').url;
  const rows = (await json(file)).data.map((n) => n.attributes['openaec::material::environment']);
  const search = el('input', { type: 'search', autocomplete: 'off', oninput: () => draw() });
  const found = el('p', { class: 'found', role: 'status' });
  const tables = el('div');

  function draw() {
    const wanted = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    const shown = rows.filter((r) => { const words = [...r.names, ...r.group].map((n) => n.text).concat(r.material ?? '', r.owner).join(' ').toLowerCase(); return wanted.every((w) => words.includes(w)); });
    found.textContent = shown.length ? t(`${shown.length} van ${rows.length} producten`, `${shown.length} of ${rows.length} products`) : t('Niets gevonden. Zoek op een ander materiaal.', 'Nothing found. Search for another material.');
    tables.replaceChildren(...[...new Set(shown.map((r) => named(r.group)))].map((title) => {
      const mine = shown.filter((r) => named(r.group) === title);
      return el('section', {}, el('h2', {}, title, el('small', {}, `  ${mine.length}`)),
        el('div', { class: 'wide', tabindex: '0', role: 'region', 'aria-label': title }, el('table', {},
          el('thead', {}, el('tr', {}, el('th', { scope: 'col' }, t('Materiaal', 'Material')), el('th', { scope: 'col' }, t('Per', 'Per')), ...STAGES.map(([code, name]) => el('th', { scope: 'col', class: 'n' }, name, el('small', {}, code))), el('th', { scope: 'col', class: 'from' }, t('Bron', 'Source')))),
          el('tbody', {}, mine.map((r) => el('tr', {},
            el('th', { scope: 'row' }, named(r.names), lang === 'nl' ? el('small', {}, r.original) : null),
            el('td', {}, UNITS[r.unit], el('small', {}, [r.density && `${number(r.density)} kg/m³`, r.thickness && `${number(r.thickness)} mm`, r.mass && `${number(r.mass)} kg/m²`].filter(Boolean).join(', '))),
            ...STAGES.map(([, , modules]) => cell(stage(r, modules))),
            el('td', { class: 'from' }, el('details', { class: 'detail' }, el('summary', {}, r.owner), el('ul', {},
              el('li', {}, el('a', { href: r.url, rel: 'noopener' }, r.source), `, ${t('versie', 'version')} ${r.version}`),
              el('li', {}, t(`Peiljaar ${r.reference}, geldig tot en met ${r.valid}`, `Reference year ${r.reference}, valid through ${r.valid}`)),
              el('li', {}, t(`Gelezen op ${r.read}`, `Read on ${r.read}`)), el('li', {}, `UUID ${r.uuid}`))))))))));
    }));
  }

  document.title = `${t('CO2 per materiaal', 'CO2 per material')} | OpenAEC Library`;
  document.documentElement.lang = lang;
  main.replaceChildren(
    el('a', { class: 'back', href: '../materials/' }, t('Naar de materialen', 'To the materials')), el('h1', {}, t('CO2 per materiaal', 'CO2 per material')),
    el('p', { class: 'intro' }, t('Uitstoot van broeikasgassen in kg CO2-equivalent (GWP-totaal, EN 15804+A2), per kilo, m² of m³.', 'Greenhouse gas emissions in kg CO2 equivalent (GWP total, EN 15804+A2), per kilo, m² or m³.')),
    el('div', { class: 'co2-notice' }, el('strong', {}, t('Nog te verifiëren', 'Still to be verified')), t('De waarden komen uit een Duitse database, vaak van één fabrikant. Gebruik ze om te vergelijken in een vroeg ontwerp. Voor een officiële MPG-berekening zijn de gegevens van de Nationale Milieudatabase verplicht; die staan hier niet in.', 'The values come from a German database, often from one maker. Use them to compare in an early design. An official Dutch MPG calculation requires the data of the National Environmental Database, which is not included here.')),
    el('p', { class: 'small' }, t('Een min betekent opgeslagen of vermeden uitstoot. Hout slaat CO2 op bij het maken en geeft die weer af bij de verwerking; tel die fasen dus samen. Fase D telt niet mee in het totaal van het gebouw. Bij S1, S2 en dergelijke geeft de bron meer dan één manier van verwerken. Een leeg vak: de bron geeft geen waarde.', 'A minus means stored or avoided emissions. Timber stores CO2 when made and releases it when processed, so add up those stages. Stage D does not count in the total of the building. With S1, S2 and the like, the source gives more than one way of processing. An empty cell: the source gives no value.')),
    el('div', { class: 'tools' }, el('label', {}, el('span', {}, t('Zoeken op materiaal of eigenaar', 'Search by material or owner')), search)),
    found, tables, el('p', { class: 'small' }, el('a', { href: API + file, download: '' }, t('Deze waarden als IFCX', 'These values as IFCX')), ' ', el('a', { href: 'https://www.oekobaudat.de/', rel: 'noopener' }, 'ÖKOBAUDAT')),
  );
  draw();
};
start().catch((error) => { main.replaceChildren(el('p', { class: 'problem' }, t(`De waarden kunnen niet geladen worden (${error.message}).`, `The values cannot be loaded (${error.message}).`))); });
