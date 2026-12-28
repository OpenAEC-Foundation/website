// Shows the drawing symbols of the library and draws the parametric components.
// Text from the files only reaches the page as text; drawings are made of marks.
import { templateOf } from '../core/components.js';
import { component, componentDocument, inputsOf, startOf, svgOf } from '../core/symbols.js';
import { SPOKEN, lang, locale, named, tr } from '../i18n.js';

const API = '../api/v1/';
const place = document.getElementById('symbols');
const trail = document.getElementById('trail');
const GROUPS = [
  ['components', 'Tekencomponenten', 'Tekeningen met eigen maten. Vul in, bekijk en download.'],
  ['blocks', 'Tekeningen op ware grootte', 'Meubels, sanitair, groen en onderdelen voor details.'],
  ['fire', 'Brandveiligheid', 'Symbolen voor plattegronden van brandweer en ontruiming.'],
  ['safety', 'Veiligheidsborden', 'Verbod, gebod, waarschuwing, vluchtweg en blusmiddelen.'],
  ['electrical', 'Elektra', 'Symbolen voor installatietekeningen, per land.'],
  ['hvac', 'Klimaatinstallaties', 'Ventilatie en verwarming.'],
  ['process', 'Processchema', 'Pompen, afsluiters en vaten.'],
  ['walls', 'Wandtypen', 'Aanduiding van wanden op een plattegrond.'],
  ['north', 'Noordpijlen', 'Voor situatie en plattegrond.'],
  ['hatches', 'Arceringen', 'Lijnpatronen per materiaal.'],
  ['steel', 'Staalprofielen', 'Doorsneden als tekensymbool. De profielen met maten staan in de bibliotheek zelf.'],
  ['stamps', 'Stempels', 'Status van een tekening, in de taal van het land.'],
];

function el(tag, attributes = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) if (value !== null && value !== undefined) element.setAttribute(name, SPOKEN.has(name) ? tr(value) : value);
  element.append(...children.flat().filter((child) => child !== null && child !== undefined).map(tr));
  return element;
}
/** An SVG made by the library's own writer, as an element. */
function drawing(text, label) {
  const svg = document.importNode(new DOMParser().parseFromString(text, 'image/svg+xml').documentElement, true);
  svg.setAttribute('class', 'mark');
  if (label) { svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', label); } else svg.setAttribute('aria-hidden', 'true');
  return svg;
}
const own = (names) => names?.[lang] ?? names?.nl ?? '';
const load = async (url) => { const answer = await fetch(url); if (!answer.ok) throw new Error(`${answer.status} ${url}`); return answer.json(); };
const file = (name, text, type) => el('a', { class: 'file', href: URL.createObjectURL(new Blob([text], { type })), download: name }, name.endsWith('.svg') ? 'SVG' : 'IFCX');
const country = (code) => { try { return new Intl.DisplayNames([locale], { type: 'region' }).of(code); } catch { return code; } };

let index;
const documents = new Map();
const setOf = async (set) => {
  if (!documents.has(set.id)) documents.set(set.id, load(API + set.files.symbols.url).catch((error) => { documents.delete(set.id); throw error; }));
  const { data } = await documents.get(set.id);
  return { root: data[0], nodes: new Map(data.slice(1).map((n) => [n.attributes['openaec::library::symbol'].key, n])) };
};

function page(title, path, ...content) {
  document.title = `${tr(title)} | OpenAEC Library`;
  trail.replaceChildren(el('a', { href: '../' }, 'Bibliotheek'), ...path.flatMap(([text, href]) => [' / ', el('a', { href }, text)]));
  place.replaceChildren(el('h1', {}, title), ...content.flat().filter(Boolean));
}
// A tile for a set, or for one group within the components.
const tilesOf = (set) => (set.groups
  ? set.groups.map((g) => tile({ ...set, names: g.names, samples: g.samples, symbols: set.symbols.filter((s) => s.group === g.key) }, `${set.id}/groep:${g.key}`, set.group === 'components' ? 'componenten' : 'tekeningen'))
  : [tile(set)]);
const tile = (set, href = set.id, unit = 'symbolen') => el('li', {}, el('a', { class: 'tile', href: `#/${href}` },
  el('div', { class: 'thumb samples' }, set.samples.map((s) => drawing(s))),
  el('div', { class: 'tile-text' }, el('h3', {}, own(set.names))),
  el('div', { class: 'facts' }, el('span', {}, `${set.symbols.length} ${unit}`), set.standard ? el('span', {}, set.standard) : null, set.country ? el('span', {}, country(set.country)) : null)));

/* ---- start and search -------------------------------------------------- */

const plain = (text) => text.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
function home() {
  const total = index.sets.reduce((n, s) => n + s.symbols.length, 0);
  const field = el('input', { type: 'search', id: 'find', placeholder: 'Bijvoorbeeld brandblusser, stramien of wandcontactdoos', autocomplete: 'off' });
  const hits = el('ul', { class: 'hits-list' });
  const count = el('p', { class: 'small', role: 'status' });
  const groups = el('div', {}, GROUPS.map(([key, title, text]) => {
    const sets = index.sets.filter((s) => s.group === key);
    if (!sets.length) return null;
    const head = [el('h2', {}, title), el('p', { class: 'small' }, text)];
    // Many sets of the same kind stay closed until asked for.
    return sets.length > 6
      ? el('section', {}, head, el('ul', { class: 'tiles' }, sets.slice(0, 4).flatMap(tilesOf)), el('details', {}, el('summary', {}, `Nog ${sets.length - 4} sets`), el('ul', { class: 'tiles' }, sets.slice(4).flatMap(tilesOf))))
      : el('section', {}, head, el('ul', { class: 'tiles' }, sets.flatMap(tilesOf)));
  }));
  const search = () => {
    const words = plain(field.value).split(/\s+/).filter(Boolean);
    groups.hidden = words.length > 0;
    const found = words.length ? index.sets.flatMap((set) => set.symbols.map((s) => ({ set, s }))).filter(({ set, s }) => { const text = plain(`${s.names.nl} ${s.names.en} ${set.names.nl} ${set.names.en} ${set.standard ?? ''}`); return words.every((w) => text.includes(w)); }) : [];
    count.textContent = words.length ? tr(found.length ? `${found.length} gevonden${found.length > 60 ? ', eerste 60 getoond' : ''}` : 'Niets gevonden. Probeer een korter woord.') : '';
    hits.replaceChildren(...found.slice(0, 60).map(({ set, s }) => el('li', {}, el('a', { href: `#/${set.id}/${s.id}` }, own(s.names)), ' ', el('small', {}, own(set.names)))));
  };
  field.addEventListener('input', search);
  page('Symbolen', [], el('p', { class: 'intro' }, `${total} symbolen en tekencomponenten voor bouwtekeningen. Download ze los als SVG of IFCX, of een hele set als IFCCAD-tekening.`),
    el('div', { class: 'search' }, el('label', { for: 'find' }, 'Zoek een symbool', field)), count, hits, groups);
}

/* ---- one set ----------------------------------------------------------- */

async function showSet(set, group) {
  const { root, nodes } = await setOf(set);
  const { sources, note } = root.attributes['openaec::library::provenance'];
  const grid = (symbols) => el('ul', { class: `marks ${set.group}` }, symbols.map((s) => el('li', {}, el('a', { href: `#/${set.id}/${s.id}` },
    drawing(svgOf(nodes.get(s.id).attributes['openaec::library::symbol'])), el('span', {}, own(s.names))))));
  const only = set.groups?.find((g) => g.key === group);
  page(only ? own(only.names) : own(set.names), [['Symbolen', '#/'], ...(only ? [[own(set.names), `#/${set.id}`]] : [])],
    el('dl', { class: 'origin' },
      set.standard ? [el('dt', {}, 'Norm'), el('dd', {}, set.standard)] : [],
      set.country ? [el('dt', {}, 'Land'), el('dd', {}, country(set.country))] : [],
      el('dt', {}, 'Hele set'), el('dd', {}, el('a', { href: API + set.files.symbols.url, download: `${set.id}.ifcx` }, 'IFCX'), ', ', el('a', { href: API + set.files['2d'].url, download: `${set.id}-2d.ifcx` }, 'IFCCAD-tekening'), ', ', el('a', { href: `../cad/?file=${encodeURIComponent(`../${API.slice(3)}${set.files['2d'].url}`)}` }, 'bekijk in de viewer')),
      el('dt', {}, 'Bron'), el('dd', {}, sources.flatMap((s, i) => [i ? ', ' : '', s.url ? el('a', { href: s.url, rel: 'noopener' }, s.name) : s.name, s.consulted ? ` (${new Date(s.consulted).toLocaleDateString(locale)})` : '']))),
    note ? el('p', { class: 'small' }, note) : null,
    set.groups ? set.groups.filter((g) => !group || g.key === group).map((g) => el('section', {}, only ? null : el('h2', {}, own(g.names)), grid(set.symbols.filter((s) => s.group === g.key)))) : grid(set.symbols));
}

/* ---- one symbol -------------------------------------------------------- */

const code = (value) => {
  const text = JSON.stringify(value, null, 2);
  const copy = el('button', { type: 'button', class: 'copy' }, 'Kopieer');
  copy.addEventListener('click', async () => { await navigator.clipboard.writeText(text); copy.textContent = tr('Gekopieerd'); });
  return el('section', { class: 'ifcx' }, el('div', { class: 'kinds' }, el('h2', {}, 'IFCX-code'), copy), el('pre', { class: 'code', tabindex: '0' }, text));
};
async function showSymbol(set, entry) {
  const { root, nodes } = await setOf(set);
  const node = nodes.get(entry.id);
  const symbol = node.attributes['openaec::library::symbol'];
  const title = own(entry.names);
  const path = [['Symbolen', '#/'], [own(set.names), `#/${set.id}`]];
  if (entry.template) { await showComponent(entry, node, title, path); return; }
  const at = set.symbols.indexOf(entry);
  const beside = (step, text) => { const s = set.symbols[at + step]; return s ? el('a', { href: `#/${set.id}/${s.id}` }, text) : null; };
  const alone = { header: { id: `urn:openaec${node.path.replaceAll('/', ':')}`, ifcxVersion: 'ifcx_alpha', dataVersion: '1.0.0', author: 'OpenAEC Foundation', timestamp: '1970-01-01T00:00:00Z' }, imports: [{ uri: 'urn:openaec:library:schema:0.1.0' }], schemas: {}, data: [node] };
  page(title, path,
    el('div', { class: 'plate' }, drawing(svgOf(symbol), title)),
    el('p', { class: 'get' }, 'Download als ', file(`${entry.id}.svg`, svgOf(symbol, title), 'image/svg+xml'), ' ', file(`${entry.id}.ifcx`, `${JSON.stringify(alone, null, 1)}\n`, 'application/json')),
    el('dl', { class: 'origin' },
      entry.names.nl !== entry.names.en ? [el('dt', {}, lang === 'nl' ? 'Engels' : 'Nederlands'), el('dd', { lang: lang === 'nl' ? 'en' : 'nl' }, document.createTextNode(lang === 'nl' ? entry.names.en : entry.names.nl))] : [],
      // The drawing has half a millimetre of paper round it.
      symbol.scale ? [el('dt', {}, 'Ware maat'), el('dd', {}, `${symbol.size.map((v) => Math.round((v - 1) * symbol.scale * 10) / 10).map((v) => v.toLocaleString(locale)).join(' x ')} mm`), el('dt', {}, 'Getekend op schaal'), el('dd', {}, `1:${symbol.scale}`)] : [],
      set.standard ? [el('dt', {}, 'Norm'), el('dd', {}, set.standard)] : []),
    el('p', { class: 'small' }, root.attributes['openaec::library::provenance'].note),
    el('p', { class: 'beside' }, beside(-1, 'Vorige'), ' ', beside(1, 'Volgende')),
    code(node));
}

/* ---- one component ----------------------------------------------------- */

let templates;
const labelOf = (o) => (lang === 'en' && o.labelEn ? o.labelEn : tr(o.label ?? String(o.value)));
let serial = 0;
/** An input for a parameter; calls back with a value that fits the parameter. */
function input(p, value, changed) {
  serial += 1;
  const id = `p${serial}`;
  let field;
  if (p.type === 'enum') {
    field = el('select', { id }, p.options.map((o, i) => el('option', { value: i }, document.createTextNode(labelOf(o)))));
    field.value = String(p.options.findIndex((o) => o.value === value));
    field.addEventListener('change', () => changed(p.options[Number(field.value)].value));
  } else if (p.type === 'boolean') {
    field = el('input', { id, type: 'checkbox' });
    field.checked = !!value;
    field.addEventListener('change', () => changed(field.checked));
    return el('label', { for: id, class: 'check' }, field, document.createTextNode(labelOf(p)));
  } else {
    const isNumber = p.type === 'number';
    field = el('input', { id, type: isNumber ? 'number' : 'text', min: p.min, max: p.max, step: isNumber ? 'any' : null });
    field.value = value ?? '';
    field.addEventListener('input', () => {
      const v = isNumber ? Number(field.value) : field.value;
      const fits = !isNumber || (field.value !== '' && Number.isFinite(v) && v >= (p.min ?? -Infinity) && v <= (p.max ?? Infinity));
      field.setAttribute('aria-invalid', String(!fits));
      changed(fits ? v : undefined);
    });
  }
  const unit = p.unit && p.unit !== 'mm' ? ` (${p.unit})` : p.unit ? ' (mm)' : '';
  const range = p.type === 'number' && Number.isFinite(p.min) && Number.isFinite(p.max) ? el('small', {}, document.createTextNode(`${p.min} – ${p.max}`)) : null;
  return el('label', { for: id }, el('span', {}, document.createTextNode(labelOf(p) + unit), ' ', range), field);
}
/** A list, such as the appliances of a kitchen unit. */
function listInput(p, values, changed) {
  const box = el('fieldset', { class: 'list' });
  const write = (next) => { if (next) { values[p.key] = next; changed(); } show(); };
  function show() {
    const [kind, ...rest] = p.items;
    const add = el('select', { 'aria-label': 'Onderdeel toevoegen' }, el('option', { value: '' }, 'Onderdeel toevoegen'), kind.options.map((o) => el('option', { value: o.value }, document.createTextNode(labelOf(o)))));
    add.addEventListener('change', () => write(p.add(values[p.key], values, add.value)));
    box.replaceChildren(el('legend', {}, document.createTextNode(labelOf(p))), ...values[p.key].map((item, i) => {
      const remove = el('button', { type: 'button' }, 'Verwijder');
      remove.addEventListener('click', () => write(p.remove(values[p.key], i, values)));
      return el('div', { class: 'item' }, [kind, ...rest].map((q) => {
        const one = input(q, item[q.key], () => {});
        // The list keeps parts from overlapping, so it is read again when the input is done.
        one.lastElementChild.addEventListener('change', (e) => {
          const v = q.type === 'enum' ? q.options[Number(e.target.value)].value : Number(e.target.value);
          write(q.type === 'enum' || Number.isFinite(v) ? p.update(values[p.key], i, { [q.key]: v }, values) : null);
        });
        return one;
      }), remove);
    }), add);
  }
  show();
  return box;
}

async function showComponent(entry, node, title, path) {
  templates ??= await import('../core/open-pdf-studio/templates.js');
  const template = templateOf(templates, entry.template);
  await templates.laadTemplateDataVoor([{ type: 'parametricSymbol', symbolId: entry.template }]);
  const { source, url, commit, license } = node.attributes['openaec::library::template'];
  const origin = { id: entry.template, source, url, commit, license };
  const inputs = inputsOf(templates, template);
  let values = structuredClone(startOf(templates, template));
  const wrong = new Set();
  const plate = el('div', { class: 'plate' });
  const status = el('p', { class: 'small', role: 'status' });
  const get = el('p', { class: 'get' });
  const codePlace = el('div');
  const form = el('form', { class: 'values' });
  form.addEventListener('submit', (e) => e.preventDefault());
  let links = [];
  const draw = () => {
    if (wrong.size) { status.textContent = tr('Een waarde valt buiten het bereik. De tekening toont de laatste geldige invoer.'); return; }
    try {
      const drawn = component(templates, template, values);
      plate.replaceChildren(drawing(svgOf(drawn), title));
      status.textContent = drawn.scale ? tr(`Getekend op schaal 1:${drawn.scale}, in punten op papier.`) : tr('Zonder vaste schaal.');
      links.forEach((a) => URL.revokeObjectURL(a.href));
      const made = componentDocument({ id: entry.id, names: entry.names, parameters: values, drawn, source: origin });
      links = [file(`${entry.id}.svg`, svgOf(drawn, title), 'image/svg+xml'), file(`${entry.id}.ifcx`, `${JSON.stringify(made, null, 1)}\n`, 'application/json')];
      get.replaceChildren(tr('Download als '), links[0], ' ', links[1]);
      codePlace.replaceChildren(code(made.data[0]));
    } catch (error) { status.textContent = tr(`Dit kan niet getekend worden: ${error.message}.`); }
  };
  const fill = () => {
    wrong.clear();
    form.replaceChildren(...inputs.map((p) => (p.type === 'list' ? listInput(p, values, draw) : input(p, values[p.key], (v) => {
      if (v === undefined) wrong.add(p.key); else { wrong.delete(p.key); values[p.key] = v; }
      draw();
    }))));
    if (!inputs.length) form.replaceChildren(el('p', { class: 'small' }, 'Dit onderdeel heeft geen invoer.'));
    else {
      const reset = el('button', { type: 'button' }, 'Beginwaarden');
      reset.addEventListener('click', () => { values = structuredClone(startOf(templates, template)); fill(); });
      form.append(reset);
    }
    draw();
  };
  page(title, path, el('div', { class: 'maker' }, el('div', { class: 'result' }, plate, status, get), form),
    el('p', { class: 'small' }, 'Tekencode: ', el('a', { href: url, rel: 'noopener' }, source), ', ', el('a', { href: template.draw ? 'https://creativecommons.org/licenses/by/4.0/' : '../core/open-pdf-studio/LICENSE.txt' }, license), '.'), codePlace);
  fill();
}

/* ---- route ------------------------------------------------------------- */

let turn = 0;
async function route() {
  turn += 1;
  const mine = turn;
  try {
    index ??= await load(`${API}symbols/index.json`);
    const [, setId, id] = decodeURIComponent(location.hash).split('/');
    const set = index.sets.find((s) => s.id === setId);
    const group = set?.groups?.find((g) => `groep:${g.key}` === id)?.key;
    const entry = set?.symbols.find((s) => s.id === id);
    if (setId && (!set || (id && !entry && !group))) page('Niet gevonden', [['Symbolen', '#/']], el('p', {}, 'Dit symbool bestaat niet of is verplaatst. Zoek het op vanaf de pagina Symbolen.'));
    else if (entry) await showSymbol(set, entry);
    else if (set) await showSet(set, group);
    else home();
    if (mine === turn) scrollTo(0, 0);
  } catch (error) { place.replaceChildren(el('p', { class: 'notice problem' }, `De symbolen kunnen niet geladen worden (${error.message}).`)); }
}
addEventListener('hashchange', route);
route();
