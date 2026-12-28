// The tables of material values, straight from the IFCX files of the library.
// Text from the files only reaches the page as text.
import { readPacked } from '../packed.js';
import { lang, locale, named } from '../i18n.js';

const API = '../api/v1/';
const t = (nl, en) => (lang === 'nl' ? nl : en);
const main = document.getElementById('values');
const number = (v, most = 3, least = 0) => new Intl.NumberFormat(locale, { maximumFractionDigits: most, minimumFractionDigits: least }).format(v);

function el(tag, attributes = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (name.startsWith('on')) element.addEventListener(name.slice(2), value);
    else if (value !== null && value !== undefined) element.setAttribute(name, value);
  }
  element.append(...children.flat().filter((c) => c !== null && c !== undefined));
  return element;
}

/** Sources, editions and years that are written in Dutch in the files. Titles of publications stay as they are. */
const WORDS = [
  ['Rekenkern van Open FEM Studio', 'Engine of Open FEM Studio'], ['Materialendatabase van Open Heatloss Studio', 'Material database of Open Heatloss Studio'],
  ['Richtwaarde uit Open Heatloss Studio; neem de waarde van het gekozen product.', 'Guide value of Open Heatloss Studio; use the value of the product you choose.'],
  ['Aanname, geen normwaarde: vraag bij een gebouw een meting van de luchtdichtheid.', 'Assumption, not a value from a standard: for a building, ask for an air tightness test.'],
  ['Duitse spoorrichtlijn', 'German railway guideline'], ['Britse spoorrichtlijn', 'British railway guideline'], [', tabel ', ', table '], [', bijlage ', ', annex '], [' en VBC', ' and VBC'],
  ['versie ', 'version '], ['januari', 'January'], ['oktober', 'October'], ['19e eeuw', '19th century'], ['vanaf ', 'from '], ['tot ', 'up to '],
];
const word = (text) => (lang === 'nl' || !text ? text : WORDS.reduce((s, [nl, en]) => s.replace(nl, en), text));

const KINDS = {
  concrete: t('Beton', 'Concrete'), reinforcement: t('Betonstaal', 'Reinforcing steel'), steel: t('Constructiestaal', 'Structural steel'), timber: t('Gezaagd hout', 'Sawn timber'),
  glulam: t('Gelamineerd hout', 'Glued laminated timber'), aluminium: t('Aluminium', 'Aluminium'), masonry: t('Metselwerk', 'Masonry'),
};
/** How a property is written at the top of a column. */
const SIGNS = {
  fck: ['f', 'ck'], fck_cube: ['f', 'ck,kubus'], fcm: ['f', 'cm'], fcd: ['f', 'cd'], fctm: ['f', 'ctm'], fctk: ['f', 'ctk'], fctd: ['f', 'ctd'], E: ['E', ''], E005: ['E', '0,05'], G: ['G', ''], fy: ['f', 'y'], fyd: ['f', 'yd'], fu: ['f', 'u'], k: ['k', ''], euk: ['ε', 'uk'],
  fmk: ['f', 'm'], ft0k: ['f', 't,0'], ft90k: ['f', 't,90'], fc0k: ['f', 'c,0'], fc90k: ['f', 'c,90'], fvk: ['f', 'v'], rhok: ['ρ', 'k'], haz: ['f', 'o,haz'], fb: ['f', 'b'], fm: ['f', 'm'], fk: ['f', 'k'], fkm: ['f', 'gem'], fd: ['f', 'd'],
};
const sign = (id) => { const [a, b] = SIGNS[id]; return [a, ...(b ? [el('sub', {}, t(b, b.replace('kubus', 'cube').replace('gem', 'mean').replace(',05', '.05')))] : [])]; };

let quantities = new Map();
const link = (url, text) => (url ? el('a', { href: url, rel: 'noopener' }, text) : text);
const market = (code) => ({ BE: t('Belgische uitgave', 'Belgian edition'), UK: t('Britse uitgave', 'British edition'), DE: t('Duitse uitgave', 'German edition') }[code]);
const column = (head, cell, more = {}) => ({ head, cell, ...more });
const num = (head, unit, pick, most, least) => column(head, (r) => { const v = pick(r); return v === undefined ? '' : number(v, most, least); }, { unit, n: true, raw: pick });

function strength(period) {
  return ({ grades }) => Object.entries(KINDS).map(([kind, title]) => {
    const rows = grades.filter((g) => g.period === period && g.kind === kind);
    const used = [...quantities.keys()].filter((q) => rows.some((r) => r.values.some((v) => v.quantity === q)));
    const of = (r, q) => r.values.find((v) => v.quantity === q)?.value;
    return {
      title, rows, used, words: (r) => [title, named(r.names), r.name, r.standard, r.years],
      columns: [
        column(t('Klasse', 'Class'), (r) => named(r.names), { th: true }),
        ...(period === 'historic' ? [column(t('Periode', 'Period'), (r) => word(r.years) ?? '')] : []),
        ...used.map((q) => num(q, quantities.get(q).unit, (r) => of(r, q))),
        column(t('Norm en bron', 'Standard and source'), (r) => [el('strong', {}, word(r.standard)), el('br'), link(r.url, word(r.source)), ...(r.notes ? [el('br'), named(r.notes)] : [])], { from: true, raw: (r) => [word(r.standard), word(r.source), r.url, r.notes && named(r.notes)].filter(Boolean).join('; ') }),
      ],
    };
  });
}

const TABS = {
  nu: { name: t('Sterkte, huidige norm', 'Strength, current standard'), about: t('Karakteristieke waarden volgens de Eurocodes, zoals Open FEM Studio ermee rekent.', 'Characteristic values of the Eurocodes, as Open FEM Studio uses them.'), tables: strength('current') },
  oud: { name: t('Sterkte, oude normen', 'Strength, old standards'), about: t('Voor het beoordelen van bestaande gebouwen. De waarden komen uit openbare bronnen en niet uit de oude norm zelf; controleer ze bij een echte beoordeling.', 'For assessing existing buildings. The values come from public sources and not from the old standard itself; check them in a real assessment.'), tables: strength('historic') },
  warmte: {
    name: t('Warmte en vocht', 'Heat and moisture'), about: t('Waarden per soort materiaal. Met een echt product reken je met de gedeclareerde waarde van dat product.', 'Values per kind of material. With a real product, use the declared value of that product.'),
    tables: ({ physical }) => [...new Set(physical.map((m) => named(m.group)))].map((title) => ({
      title, rows: physical.filter((m) => named(m.group) === title), words: (m) => [title, named(m.names), m.maker],
      columns: [
        column(t('Materiaal', 'Material'), (m) => [named(m.names), ...(m.maker ? [el('small', {}, m.maker)] : [])], { th: true, raw: (m) => [m.maker, named(m.names)].filter(Boolean).join(' ') }),
        num('λ', 'W/(m·K)', (m) => m.conductivity), num(t('λ nat', 'λ wet'), 'W/(m·K)', (m) => m.conductivityWet), num('R', 'm²K/W', (m) => m.resistance),
        num('μ', '-', (m) => m.mu, 0), num('sd', 'm', (m) => m.sd), num('ρ', 'kg/m³', (m) => m.density, 0), num('α', '10⁻⁶/K', (m) => m.expansion),
        column(t('Bron', 'Source'), (m) => word(m.source), { from: true }),
      ],
    })),
  },
  producten: {
    name: t('Producten van fabrikanten', 'Products of makers'), about: t('De warmteweerstand Rd van een hele plaat, zoals de fabrikant die opgeeft. Die waarde is afgerond en gaat voor op dikte gedeeld door λ.', 'The thermal resistance Rd of a whole board, as declared by the maker. That value is rounded and goes before thickness divided by λ.'),
    tables: ({ products }) => [...new Set(products.map((p) => named(p.kinds)))].map((title) => ({
      title, rows: products.filter((p) => named(p.kinds) === title), words: (p) => [title, p.maker, p.name],
      columns: [
        column(t('Product', 'Product'), (p) => [p.name, el('small', {}, p.maker)], { th: true, raw: (p) => `${p.maker} ${p.name}` }),
        column('λ', (p) => (p.range ? `${number(p.range[0])}–${number(p.range[1])}` : number(p.conductivity)), { unit: 'W/(m·K)', n: true }),
        column(t('Rd per dikte', 'Rd per thickness'), (p) => el('ul', { class: 'boards' }, p.boards.map((b) => el('li', {}, `${number(b.thickness)} mm: `, el('strong', {}, number(b.resistance, 2, 2))))), { unit: 'm²K/W', raw: (p) => p.boards.map((b) => `${b.thickness} mm: ${number(b.resistance, 2, 2)}`).join(' | ') }),
        num('ρ', 'kg/m³', (p) => p.density), num(t('Druksterkte', 'Strength'), 'N/mm²', (p) => p.strength), column(t('Brandklasse', 'Reaction to fire'), (p) => p.reactionToFire ?? ''),
        column(t('Bron', 'Source'), (p) => [link(p.url, t('Blad van de fabrikant', 'Sheet of the maker')), el('br'), [word(p.edition), market(p.market), t(`gelezen op ${p.read}`, `read on ${p.read}`)].filter(Boolean).join(', ')], { from: true, raw: (p) => [p.url, word(p.edition), market(p.market), p.read].filter(Boolean).join('; ') }),
      ],
    })),
  },
  kozijnen: {
    name: t('Glas, kozijn en voegen', 'Glass, frame and joints'), about: t('Waarmee de U-waarde van een raam en de schatting van het luchtlek in de details zijn gerekend.', 'What the U value of a window and the estimate of the air leak in the details are worked out with.'),
    tables: ({ windows }) => [['glazing', t('Glas', 'Glass'), num('U', 'W/(m²·K)', (w) => w.U, 1, 1)], ['frame', t('Kozijn', 'Frame'), num('U', 'W/(m²·K)', (w) => w.U, 1, 1)], ['spacer', t('Afstandhouder in het glas', 'Spacer in the glass'), num('ψ', 'W/(m·K)', (w) => w.psi, 2, 2)], ['joint', t('Voegen', 'Joints'), num(t('Luchtlek bij 10 Pa', 'Leak at 10 Pa'), 'm³/(h·m)', (w) => w.leak.rate)]].map(([kind, title, value]) => ({
      title, rows: windows.filter((w) => w.kind === kind), words: (w) => [title, named(w.names)],
      columns: [column(t('Naam', 'Name'), (w) => [named(w.names), ...(w.descriptions ? [el('small', {}, named(w.descriptions))] : [])], { th: true, raw: (w) => [w.names, w.descriptions].filter(Boolean).map(named).join('. ') }), value, column(t('Bron', 'Source'), (w) => word(w.source), { from: true })],
    })),
  },
};

const start = async () => {
  const json = async (url) => { const r = await fetch(API + url, { cache: 'no-cache' }); if (!r.ok) throw new Error(String(r.status)); return r.json(); };
  const list = await readPacked(`${API}nl/index.json`);
  const files = Object.fromEntries(await Promise.all(list.materialValues.map(async (f) => [f.kind, { url: f.url, nodes: (await json(f.url)).data }])));
  const rows = (file, attribute) => files[file].nodes.map((n) => n.attributes[attribute]);
  quantities = new Map(files.quantities.nodes.map((n) => [n.attributes['openaec::material::quantity'].id, { ...n.attributes['openaec::material::quantity'], names: n.attributes['openaec::library::names'] }]));
  const data = { grades: rows('strength', 'openaec::material::grade'), physical: rows('physical', 'openaec::material::physical'), products: rows('products', 'openaec::material::product'), windows: rows('windows', 'openaec::window::value') };
  const FILE = { nu: 'strength', oud: 'strength', warmte: 'physical', producten: 'products', kozijnen: 'windows' };

  const search = el('input', { type: 'search', autocomplete: 'off', oninput: () => draw() });
  const tables = el('div');
  const found = el('p', { class: 'found', role: 'status' });
  const about = el('p', { class: 'intro' });
  const tabs = el('nav', { class: 'tabs', 'aria-label': t('Tabellen', 'Tables') }, Object.entries(TABS).map(([id, tab]) => el('a', { href: `#${id}`, 'data-tab': id }, tab.name)));
  const source = el('p', { class: 'small' });
  const current = () => (TABS[location.hash.slice(1)] ? location.hash.slice(1) : 'nu');
  const shown = () => {
    const wanted = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    return TABS[current()].tables(data).map((g) => ({ ...g, rows: g.rows.filter((r) => wanted.every((w) => g.words(r).filter(Boolean).join(' ').toLowerCase().includes(w))) })).filter((g) => g.rows.length);
  };
  const head = (c) => (SIGNS[c.head] && quantities.has(c.head) ? sign(c.head) : [c.head]);

  function draw() {
    const id = current();
    for (const a of tabs.children) if (a.dataset.tab === id) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    about.textContent = TABS[id].about;
    const groups = shown();
    const count = groups.reduce((sum, g) => sum + g.rows.length, 0);
    found.textContent = count ? t(`${count} ${count === 1 ? 'regel' : 'regels'}`, `${count} ${count === 1 ? 'row' : 'rows'}`) : t('Niets gevonden. Zoek op een andere naam, soort of norm.', 'Nothing found. Search for another name, kind or standard.');
    tables.replaceChildren(...groups.map((g) => {
      // A column without any value in this table is left out.
      const columns = g.columns.filter((c) => !c.raw || g.rows.some((r) => { const v = c.raw(r); return v !== undefined && v !== ''; }));
      return el('section', {}, el('h2', {}, g.title, el('small', {}, `  ${g.rows.length}`)),
        el('div', { class: 'wide', tabindex: '0', role: 'region', 'aria-label': g.title }, el('table', {},
          el('thead', {}, el('tr', {}, columns.map((c) => el('th', { scope: 'col', class: c.n ? 'n' : c.from ? 'from' : null }, head(c), c.unit && c.unit !== '-' ? el('small', {}, c.unit) : null)))),
          el('tbody', {}, g.rows.map((r) => el('tr', {}, columns.map((c) => el(c.th ? 'th' : 'td', { scope: c.th ? 'row' : null, class: c.n ? 'n' : c.from ? 'from' : null }, c.cell(r)))))))),
        g.used ? el('dl', { class: 'legend' }, g.used.map((q) => el('div', {}, el('dt', {}, sign(q)), ' ', el('dd', {}, named(quantities.get(q).names).toLowerCase())))) : null);
    }));
    source.replaceChildren(el('a', { href: API + files[FILE[id]].url, download: '' }, t('Deze tabel als IFCX', 'This table as IFCX')));
  }

  /** The rows on screen, for a spreadsheet: semicolons, and a mark so that it reads UTF-8. */
  function sheet() {
    const quote = (v) => `"${String(v ?? '').replaceAll('"', '""')}"`;
    const plain = (c, r) => { const v = (c.raw ?? c.cell)(r); return typeof v === 'number' ? new Intl.NumberFormat(locale, { maximumFractionDigits: 6, useGrouping: false }).format(v) : v; };
    const lines = shown().flatMap((g) => [[g.title], g.columns.map((c) => `${c.head}${c.unit && c.unit !== '-' ? ` [${c.unit}]` : ''}`), ...g.rows.map((r) => g.columns.map((c) => plain(c, r))), []]);
    const a = el('a', { href: URL.createObjectURL(new Blob([`\uFEFF${lines.map((l) => l.map(quote).join(';')).join('\r\n')}`], { type: 'text/csv' })), download: `openaec-${FILE[current()]}-${current()}.csv` });
    a.click();
    URL.revokeObjectURL(a.href);
  }

  document.title = `${t('Materiaaleigenschappen', 'Material properties')} | OpenAEC Library`;
  document.documentElement.lang = lang;
  main.replaceChildren(
    el('a', { class: 'back', href: '../materials/' }, t('Naar de materialen', 'To the materials')), el('h1', {}, t('Materiaaleigenschappen', 'Material properties')), tabs, about,
    el('div', { class: 'tools' }, el('label', {}, el('span', {}, t('Zoeken op naam, soort of norm', 'Search by name, kind or standard')), search), el('button', { type: 'button', onclick: sheet }, t('Download voor Excel (CSV)', 'Download for Excel (CSV)'))),
    found, tables, source,
  );
  window.addEventListener('hashchange', () => { search.value = ''; draw(); });
  draw();
};
start().catch((error) => { main.replaceChildren(el('p', { class: 'problem' }, t(`De tabellen kunnen niet geladen worden (${error.message}).`, `The tables cannot be loaded (${error.message}).`))); });
