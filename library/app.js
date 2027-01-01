// Library page: overview and one page per component. Text from the library only
// enters the page as text, never as HTML.
import { readPacked } from './packed.js';
import { rangeOf, readFamily, resolve } from './core/engine.js';
import { drawing } from './drawing.js';
import { cover, hasCover, inTurn, studio } from './covers.js';
import { viewer } from './viewer.js';
import { SPOKEN, lang, learn, locale, named, tr } from './i18n.js';
import { ONE_KIND, baseOf, componentsOf, formsOf, kindOf } from './forms.js';
import { opened } from './core/layers.js';
import { BODY_LENGTH, bodyOf, flatOnly, stands } from './core/views.js';
import { composerOf } from './composer.js';
import { forModel, withoutShapes } from './core/load-chart.js';
import { loadChart } from './load-chart.js';
import { motionOf } from './core/motion.js';
import { motionPanel } from './motion.js';
import { hatchParts, sectionStyle } from './core/hatch.js';
import { quantitiesOf } from './core/quantities.js';
import { levelsOf, shownAt } from './core/level.js';
import { downloads } from './downloads.js';
import { battenSpacing } from './battens.js';
import { ruleOf } from './core/assembly.js';
import { swatch } from './swatch.js';
import { icon } from './icons.js';

const API = 'api/v1/';
const COUNTRY = 'NL';
// Kinds in the order of the overview.
const CATEGORIES = { systems: 'Systemen', profiles: 'Profielen, liggers en kolommen', reinforcement: 'Wapening', walls: 'Wanden', floors: 'Vloeren', roofs: 'Daken', windows: 'Kozijnen & vliesgevels', parts: 'Detailonderdelen', timber: 'Hout', precast: 'Prefab beton', foundations: 'Fundering', sheetpiles: 'Damwanden', masonry: 'Metselwerk', stairs: 'Trappen & balustrades', fasteners: 'Bevestigingsmiddelen', castin: 'Instortvoorzieningen', services: 'Installaties & liften', ventilation: 'Klimaat & ventilatie', plumbing: 'Water & sanitair', electrical: 'Elektra & verlichting', furniture: 'Inrichting', site: 'Bouwplaats & materieel', connections: 'Prefab-verbindingen', track: 'Spoor', paving: 'Verharding', sewer: 'Riolering & putten', landscape: 'Landschap & groen', traffic: 'Verkeer & verlichting', street: 'Straatmeubilair', worldprofiles: 'Staalprofielen buitenland', hatches: 'Arceringen' };
// Kinds within a kind; the IFC class of a component says where it belongs.
const DIVISIONS = { windows: [['Deuren', 'IfcDoor'], ['Kozijnen', 'IfcWindow'], ['Vliesgevels', 'IfcCurtainWall'], ['Profielen', 'IfcMember'], ['Hang- en sluitwerk', 'IfcDiscreteAccessory']] };
// The first class is that of the whole; the others are of its parts.
const divisionOf = (item) => DIVISIONS[item.category]?.find(([, code]) => item.ifcTypes[0] === code)?.[0];
// Parts of details that belong with the frames.
const FRAME_PARTS = /\/(kozijnhout|isolatieglas)$/;
const ORDER = Object.keys(CATEGORIES);
const rank = (item) => (ORDER.includes(kindOf(item)) ? ORDER.indexOf(kindOf(item)) : ORDER.length) * 2 + (item.historic ? 1 : 0);
const UNITS = { mm2: 'mm²', m2: 'm²', m3: 'm³', 'kg/m2': 'kg/m²', 'kg/m3': 'kg/m³', 'cm2/m': 'cm²/m', 'cm3/m': 'cm³/m', 'cm4/m': 'cm⁴/m', cm2: 'cm²', cm3: 'cm³', cm4: 'cm⁴', 'm3/h': 'm³/h', 'm2K/W': 'm²·K/W', 1: '' };
const DENSITY = 7850;
const app = document.getElementById('app');

const number = (value, digits = 2) => new Intl.NumberFormat(locale, { maximumFractionDigits: digits }).format(value);
const unitOf = (parameter) => UNITS[parameter.unit] ?? parameter.unit;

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
/** Symbol such as t_w: the part after the underscore is a subscript. */
const symbolOf = (symbol) => {
  const [base, sub] = symbol.split('_');
  return el('var', {}, base, sub ? el('sub', {}, sub) : null);
};
/** "Hoogte (h)": the name, followed by the symbol when there is one. */
const labelOf = (parameter) => [named(parameter.names), ...(parameter.symbol ? [' (', symbolOf(parameter.symbol), ')'] : [])];
const plainLabel = (parameter) => `${named(parameter.names)}${parameter.symbol ? ` (${parameter.symbol.replace('_', '')})` : ''}`;
const squash = (text) => text.toLowerCase().replace(/\s+/g, '');
const link = (uri, text) => (/^https:\/\//.test(uri ?? '') ? el('a', { href: uri }, text) : text);

const cache = new Map();
function load(path) {
  if (!cache.has(path)) {
    cache.set(path, fetch(path).then((response) => {
      if (!response.ok) throw new Error(`${path}: ${response.status}`);
      return response.json();
    }).then((data) => (Array.isArray(data.data) ? learn(data) : data)).catch((error) => { cache.delete(path); throw error; }));
  }
  return cache.get(path);
}
/** The hatches of the drawing standards, by key. */
async function loadHatches(list) {
  const documents = await Promise.all((list.standards ?? []).map((file) => load(API + file.url)));
  return new Map(documents.flatMap(({ data }) => data).filter((n) => n.attributes?.['openaec::library::hatch'])
    .map((n) => [n.attributes['openaec::library::hatch'].key, n.attributes['openaec::library::hatch']]));
}
/** The size a family is shown with: the one it names, else its second. */
const previewOf = (family) => family.types.find((t) => t.id === family.identity.preview) ?? family.types[Math.min(1, family.types.length - 1)];
const loadFamily = async (item) => readFamily(await load(API + item.files.family.url));
async function loadMaterials(list) {
  const documents = await Promise.all(list.materials.map((file) => load(API + file.url)));
  return new Map(documents.flatMap(({ data }) => data).filter((n) => n.attributes['openaec::library::material'])
    .map((n) => [n.attributes['openaec::library::material'].id, { name: n.attributes['openaec::label'], ...n.attributes['openaec::library::material'] }]));
}

const remember = (key, value) => { try { localStorage.setItem(key, value); } catch { /* kept for this page only */ } };
const recall = (key) => { try { return localStorage.getItem(key); } catch { return null; } };
// The fields of work, as the API names them.
const SECTORS = [['building', 'Bouw', 'architectuur en constructie'], ['infra', 'Infra', 'grond, weg en water'], ['mep', 'Installaties (MEP)', 'klimaat, water en elektra']];
const sectors = new Set((recall('openaec-library-sectors') ?? '').split(',').filter((s) => SECTORS.some(([code]) => code === s)));
/** Whether an item is of a ticked field; nothing ticked is everything, and a hatch is of every field. */
const inSector = (item) => !sectors.size || !item.sectors || item.sectors.some((s) => sectors.has(s));
/** The tick boxes at the top; the choice holds on every page. */
const sectorBar = (changed) => el('fieldset', { class: 'sectors' }, el('legend', {}, 'Vakgebied'),
  ...SECTORS.map(([code, name, about]) => el('label', {},
    el('input', { type: 'checkbox', checked: sectors.has(code), onchange: ({ target }) => {
      if (target.checked) sectors.add(code); else sectors.delete(code);
      remember('openaec-library-sectors', [...sectors].join(','));
      changed();
    } }),
    el('span', {}, el('b', {}, name), el('small', {}, about)))),
  el('p', { class: 'small' }, 'Niets aangevinkt? Dan zie je alles.'));
// The groups of building systems, as the API names them.
const SYSTEMS = [['timber-frame', 'Houtbouw'], ['masonry', 'Metselwerk'], ['stud-wall', 'Metal stud & staalframe'], ['curtain-wall', 'Vliesgevels'], ['cladding', 'Gevelbekleding'], ['precast', 'Prefab beton'], ['floor', 'Vloeren'], ['ceiling', 'Plafonds'], ['track', 'Spoor'], ['paving', 'Verharding'], ['retaining', 'Grondkering'], ['roof', 'Hellende daken']];
/** Whether an item is of the chosen part of a field; without a part everything is. */
const inPlace = (item, place) => !place?.group || (item.group === place.group && (item.sectors ?? []).includes(place.sector));
const inSystem = (item, system) => !system || (system === 'all' ? Boolean(item.system) : item.system === system);
const pressable = (text, count, pressed, onclick) => el('button', { type: 'button', 'aria-pressed': String(pressed), onclick }, el('span', {}, text), el('small', {}, ` ${number(count, 0)}`));
const tickOnly = (code) => { sectors.clear(); if (code) sectors.add(code); remember('openaec-library-sectors', [...sectors].join(',')); };
/**
 * The way in at the top: a row for each field of work, to tick, with the parts it is about; the others
 * come after a press on "Meer". A chosen part ticks its field, and only ticked fields show their parts.
 * Choosing the same part again lets it go.
 */
function finder(list, chosen, pick) {
  const all = componentsOf(list);
  let place = chosen;
  const rows = SECTORS.map(([code, name, about]) => {
    const own = all.filter((f) => f.sectors?.includes(code));
    const { groups = [], moreGroups = [] } = (list.sectors ?? []).find((s) => s.code === code) ?? {};
    const button = (group) => {
      const count = own.filter((f) => f.group === group).length;
      return count ? [[group, pressable(named(list.groups.find((g) => g.code === group).names), count, false, () => {
        const again = place?.sector === code && place.group === group;
        if (!again) tickOnly(code);
        choose(again ? null : { sector: code, group });
      })]] : [];
    };
    const [parts, rest] = [groups.flatMap(button), moreGroups.flatMap(button)];
    const more = el('button', { type: 'button', class: 'more', 'aria-expanded': 'false', onclick: () => open(true) }, 'Meer');
    const open = (wide) => { for (const [, b] of rest) b.hidden = !wide; more.hidden = wide || !rest.length; };
    open(false);
    const tick = el('input', { type: 'checkbox', onchange: ({ target }) => {
      // With a part chosen, another field takes its place; else fields can be ticked together.
      if (target.checked && place) tickOnly(code);
      else if (target.checked) sectors.add(code); else sectors.delete(code);
      remember('openaec-library-sectors', [...sectors].join(','));
      choose(null);
    } });
    return { code, tick, open, rest, parts: [...parts, ...rest], row: el('div', { class: 'field' }, el('label', {}, tick, el('span', {}, el('b', {}, name), el('small', {}, about))),
      el('div', { class: 'parts', role: 'group', 'aria-label': name }, ...parts.map(([, b]) => b), ...rest.map(([, b]) => b), more)) };
  });
  const show = () => {
    for (const { code, tick, open, rest, parts, row } of rows) {
      tick.checked = sectors.has(code);
      row.classList.toggle('off', sectors.size > 0 && !sectors.has(code));
      for (const [group, button] of parts) button.setAttribute('aria-pressed', String(place?.sector === code && place.group === group));
      if (place?.sector === code && rest.some(([group]) => group === place.group)) open(true);
      // On a phone the parts are one row that slides: bring the chosen one into view.
      const pressed = place?.sector === code && parts.find(([group]) => group === place.group)?.[1];
      if (pressed) requestAnimationFrame(() => { const box = pressed.parentElement; box.scrollLeft += pressed.getBoundingClientRect().left - box.getBoundingClientRect().left - 24; });
    }
  };
  const choose = (next) => { place = next; show(); pick(next); };
  show();
  return Object.assign(el('fieldset', { class: 'finder' }, el('legend', {}, 'Kies een vakgebied en een onderdeel'), ...rows.map((r) => r.row)), { set: (next) => { place = next; show(); } });
}
/** Whole systems, such as a timber frame wall with all its layers, apart from the loose components. */
function systemBar(list, chosen, pick) {
  const bar = el('div', { class: 'systems', role: 'group', 'aria-label': 'Systemen' });
  const fill = (now, place) => {
    const held = componentsOf(list).filter((f) => f.system && inSector(f) && inPlace(f, place));
    const kinds = SYSTEMS.map(([code, name]) => [code, name, held.filter((f) => f.system === code).length]).filter(([, , n]) => n);
    const button = (value, text, count) => pressable(text, count, now === value, () => pick(now === value ? '' : value));
    bar.hidden = !held.length;
    bar.replaceChildren(el('b', {}, 'Alleen complete systemen'), button('all', kinds.length > 1 ? 'Alle systemen' : kinds[0]?.[1] ?? '', held.length), ...(kinds.length > 1 ? kinds.map(([code, name, n]) => button(code, name, n)) : []));
  };
  fill(chosen);
  return Object.assign(bar, { fill });
}
/** A row of buttons of which one is chosen. */
function choice(label, options, chosen, pick) {
  const buttons = options.map(([value, text]) => el('button', { type: 'button', 'aria-pressed': String(value === chosen), onclick: () => {
    for (const [i, button] of buttons.entries()) button.setAttribute('aria-pressed', String(options[i][0] === value));
    pick(value);
  } }, text));
  return el('div', { class: 'choice', role: 'group', 'aria-label': label }, ...buttons);
}
/** For a small picture: long straight bars cut short, so that what they are fixed to can be seen. */
const shortBars = (solids) => solids.map((s) => {
  if (s.kind !== 'bar' || s.points.length !== 2) return s;
  const [a, b] = s.points;
  const [length, most] = [Math.hypot(b[0] - a[0], b[1] - a[1]), (solids.length > 1 ? 9 : 12) * s.d];
  return length > most ? { ...s, points: [a, [a[0] + ((b[0] - a[0]) * most) / length, a[1] + ((b[1] - a[1]) * most) / length]] } : s;
});
/** For a small picture: a member or a floor cut short, so that its section shows well. */
function shortBody(family, type) {
  const result = resolve(family, type.path);
  const drawnOut = !result.solids.length;
  const member = ['beams', 'columns', 'timber', 'foundations'].includes(family.identity.category) && family.parameters.some((p) => p.name === 'L' && p.role === 'instance')
    // A pile keeps its length: its tip, its cage and its head belong to it.
    && !result.solids.some((s) => s.phase);
  // On sanitary ware, stairs, hardware and services a bar is a rail, a leg or a hose: that keeps its length.
  // A build-up opened in steps, so that all its layers show.
  if (result.solids.some((s) => s.rank !== undefined)) return opened(result.solids);
  if (!drawnOut && !member) return ['plumbing', 'electrical', 'ventilation', 'furniture', 'site', 'stairs', 'windows', 'landscape', 'sewer', 'paving', 'traffic', 'street'].includes(family.identity.category) ? result.solids : shortBars(result.solids);
  const loops = [...result.profiles.flatMap((p) => p.loops), ...result.solids.flatMap((s) => (s.outline ? [s.outline] : []))];
  if (!loops.length) return shortBars(bodyOf(result, family));
  const across = (i) => { const all = loops.flatMap((loop) => loop.map((c) => c[i])); return Math.max(...all) - Math.min(...all); };
  const rows = Math.max(0, ...result.profiles.map((p) => (p.ball ? 2 * p.ball.step : 0)));
  const length = Math.round(Math.max(20, rows, Math.min(BODY_LENGTH, (family.identity.category === 'foundations' ? 2.2 : 0.7) * Math.max(across(0), across(1)))));
  return drawnOut ? bodyOf(result, family, length) : resolve(family, type.path, { L: Math.max(length, family.parameters.find((p) => p.name === 'L').minimum ?? 0) }).solids;
}
/** "vanaf circa 1968": when a component was used. */
const periodOf = ({ from, to, about }) => `${tr(to ? 'van' : 'vanaf')} ${about ? `${tr('circa')} ` : ''}${from}${to ? ` ${tr('tot')} ${to}` : ''}`;
/** What a choice is called: its own name, or that of the material. */
const choiceName = (parameter, value, materials) => { const own = parameter.choiceNames?.find((c) => c.value === value); return own ? named(Object.fromEntries(own.names.map((n) => [n.language, n.text]))) : materials.get(value)?.name ?? value; };
/** The page of a supplier, by the name it has in the library. */
const supplierLink = (list, name) => { const s = (list.suppliers ?? []).find((x) => x.name === name); return s ? el('a', { href: `#/leverancier/${s.id}` }, name) : name; };

/** What was typed in the search field of the start page, for the overview to search on. */
let searchFromHome = '';

/** Where the library begins: one tile per direction to go in. */
async function home(list) {
  const hatches = await loadHatches(list);
  const materials = await loadMaterials(list);
  const tile = ({ href, title, text, facts = [], soon = false, mark = 'all', picture = mark, counted }) => el('li', counted ? { 'data-counted': counted } : {}, el(soon ? 'div' : 'a', { class: `tile way${soon ? ' soon' : ''}`, ...(soon ? {} : { href }) },
    hasCover(picture) ? el('div', { class: 'thumb', 'data-cover': picture }, icon(mark)) : null,
    el('div', { class: 'tile-text' }, el('h3', { class: 'with-icon' }, icon(mark), el('span', {}, title)), el('p', {}, text)),
    el('p', { class: 'facts' }, ...facts.map((fact) => el('span', {}, fact)))));
  const group = (title, tiles) => el('section', { class: 'group' }, el('h2', {}, title), el('ul', { class: 'tiles ways' }, ...tiles.map(tile)));
  const kind = (category, title, text) => ({ href: `#/onderdelen/${category}`, title, text, mark: category, counted: category });
  // What a tile holds of the ticked fields; a tile that holds nothing of them is not shown.
  const holds = (counted) => {
    if (counted === 'suppliers') return [`${makersOf(list).length} leveranciers`];
    const own = componentsOf(list).filter((f) => inSector(f) && (counted === 'all' || (counted === 'systems' ? f.system : kindOf(f) === counted)));
    return own.length ? [`${own.length} ${own.length === 1 ? 'component' : 'componenten'}`, ...(counted === 'all' ? [`${number(own.reduce((n, f) => n + f.types.length, 0), 0)} maten`] : [])] : [];
  };
  const recount = () => {
    for (const place of app.querySelectorAll('[data-counted]')) {
      const facts = holds(place.dataset.counted);
      place.hidden = !facts.length;
      place.querySelector('.facts').replaceChildren(...facts.map((fact) => el('span', {}, fact)));
    }
    // A heading with nothing under it goes too.
    for (const part of app.querySelectorAll('section.group')) part.hidden = [...part.querySelectorAll('.tiles > li')].every((tile) => tile.hidden);
  };
  const front = el('div', { class: 'hero-picture' });
  // Bovenaan alleen de titel, een regel uitleg en het zoekveld; het filter op vakgebied klapt open.
  const query = el('input', { type: 'search', name: 'q', autocomplete: 'off', placeholder: 'Zoek op naam, maat, code of IFC-type', 'aria-label': 'Zoek in de bibliotheek' });
  const ticked = el('small', {});
  const showTicked = () => { const names = SECTORS.filter(([code]) => sectors.has(code)).map(([, name]) => tr(name)); ticked.textContent = names.length ? ` · ${names.join(', ')}` : ''; };
  showTicked();
  const fold = el('details', { class: 'finder-fold' }, el('summary', {}, el('span', {}, 'Filter op vakgebied en onderdeel'), ticked),
    finder(list, null, (place) => { if (place) window.location.hash = `#/vakgebied/${place.sector}/${place.group}`; else { recount(); showTicked(); } }));
  app.replaceChildren(
    el('header', { class: 'home-head' },
      el('div', {}, el('h1', {}, 'OpenAEC Library'), el('p', { class: 'intro' }, 'Open bouwonderdelen met maten, tekening en 3D-model. Download ze als IFCX, IFC, DWG, PDF of voor SketchUp.')),
      el('a', { class: 'home-submit', href: 'submit/' }, 'Producten aanleveren')),
    el('form', { class: 'home-search', role: 'search', onsubmit: (event) => { event.preventDefault(); searchFromHome = query.value.trim(); window.location.hash = '#/onderdelen'; } },
      query, el('button', { type: 'submit' }, 'Zoeken')),
    fold,
    front,
    group('Alles bij elkaar', [
      { href: '#/onderdelen', title: 'Alle onderdelen', text: 'Zoek door alles, op naam, maat, code of IFC-type.', counted: 'all' },
      { href: '#/systemen/all', title: 'Systemen', text: 'HSB-wanden met stijlen en regels, metselverbanden, metal stud, vliesgevels, zinken daken, houten gevels, vloeren, plafonds en spoor.', mark: 'systems', counted: 'systems' },
    ]),
    group('Bouw', [
      kind('profiles', 'Profielen, liggers en kolommen', 'Staalprofielen, hoedliggers, kokers en buizen, als doorsnede, ligger of kolom, balken en kolommen van beton, en delen van bruggen.'),
      kind('worldprofiles', 'Staalprofielen buitenland', 'Reeksen uit de Verenigde Staten, het Verenigd Koninkrijk, Azië, Australië en Brazilië.'),
      kind('timber', 'Hout', 'Balken, regels, gelamineerde liggers, CLT, plaatmateriaal, vlonderhout, plinten en lijstwerk.'),
      kind('precast', 'Prefab beton', 'Lateien, raamdorpels, afdekbanden, vorstranden en putten, met massa per meter.'),
      kind('foundations', 'Fundering', 'Heipalen, poeren, keerwanden en prefab kelders.'),
      kind('floors', 'Vloeren', 'Kanaalplaten, breedplaten, bollenplaten, staalplaatbeton, ribben- en combinatievloeren.'),
      kind('walls', 'Wanden', 'Wanden van één laag, metalstudwanden met stijlen en platen, en een betonnen sandwichwand.'),
      kind('masonry', 'Metselwerk', 'Metselstenen, lijmblokken en stalen lateien.'),
      kind('roofs', 'Daken', 'Stalen dakplaten met hun echte doorsnede en massa per m².'),
      kind('windows', 'Kozijnen & vliesgevels', 'Deuren, kozijnen en vliesgevels met hun profielen, ook van Schüco en Reynaers.'),
      kind('stairs', 'Trappen & balustrades', 'Betontrappen met bordes, en balustrades met spijlen, glas of plaat.'),
      kind('parts', 'Detailonderdelen', 'Platen, isolatie, houten delen, folies en ankers waar bouwdetails uit bestaan.'),
    ]),
    group('Wapening en verbindingen', [
      kind('reinforcement', 'Wapening', 'Wapeningsstaven per diameter.'),
      kind('connections', 'Prefab-verbindingen', 'Stekankers, gaines, hijsankers en stekkenbakken, generiek en per leverancier, met gewicht.'),
      kind('castin', 'Instortvoorzieningen', 'Hijsankers, schroefhulzen, ankerrails, instortplaten, voegenbanden, deuvels, mantelbuizen en afstandhouders.'),
      kind('fasteners', 'Bevestigingsmiddelen', 'Bouten, moeren, ringen, schroeven, pluggen, ankers, nagels, balkschoenen en raveelijzers.'),
    ]),
    group('Infra', [
      kind('paving', 'Verharding', 'Asfalt, klinkers, tegels en grasbeton met hun opbouw, losse tegels, banden en wegprofielen, met NLCS-code.'),
      kind('sewer', 'Riolering & putten', 'Inspectieputten, kolken, putranden, buizen van beton en PVC, duikers, drainage en infiltratie.'),
      kind('sheetpiles', 'Damwanden', 'Stalen damwandplanken met hun echte doorsnede en waarden per meter wand.'),
      kind('track', 'Spoor', 'Spoorstaven van S7 tot 60E1, groefrails, een betonnen dwarsligger en ballastspoor.'),
      kind('traffic', 'Verkeer & verlichting', 'Verkeerslichten, verkeersborden, bebakening, geleiderails, geluidsschermen, lichtmasten, laadpalen en stations.'),
      kind('street', 'Straatmeubilair', 'Banken, afvalbakken, fietsparkeren, abri’s, haltepalen, containers en speeltoestellen.'),
      kind('landscape', 'Landschap & groen', 'Bomen op soort van jong tot volwassen, hagen, struiken, siergrassen, vaste planten en onderdelen voor tuin en park.'),
    ]),
    group('Installaties (MEP)', [
      kind('ventilation', 'Klimaat & ventilatie', 'Luchtkanalen, bochten, kleppen, dempers, roosters, een drycooler, een cv-ketel en verdelers.'),
      kind('plumbing', 'Water & sanitair', 'Sanitair, Geberit-frames, kranen, leidingen, afvoer, brandslanghaspels en sprinklers.'),
      kind('electrical', 'Elektra & verlichting', 'Kabelgoten, contactdozen, lampen, lichtmasten, melders, camera’s en verdelers.'),
      kind('services', 'Installaties & liften', 'Zonnepanelen, een radiator en liftkooien.'),
    ]),
    group('Inrichting en bouwplaats', [
      kind('furniture', 'Inrichting', 'Tafels, stoelen, bureaus, keukens, keukenapparaten, beeldschermen en stellingen.'),
      kind('site', 'Bouwplaats & materieel', 'Kranen tot 750 ton met lastentabel, een steigersysteem, hoogwerkers, bouwliften en voertuigen.'),
    ]),
    group('Materialen en tekenen', [
      { href: 'materials/', mark: 'materials', title: 'Materialen', text: 'Elk materiaal met arcering, warmte, sterkte en CO2, en rendermaterialen om te downloaden.', facts: [`${materials.size} materialen`, 'rendermaterialen'] },
      { href: 'co2/', mark: 'co2', title: 'CO2 per materiaal', text: 'Uitstoot per kilo, m² of m³ in elke fase, uit een openbare Duitse database. Nog te verifiëren.', facts: ['51 producten', 'te verifiëren'] },
      { href: 'generator/', mark: 'buildup', title: 'Steen- en dakpangenerator', text: 'Kies een baksteen en verband, of een dakpan, en zie de maten en de speling in 3D.', facts: [`${number((list.products ?? []).reduce((n, p) => n + p.count, 0), 0)} producten`] },
      { href: 'materials/#buildup-title', mark: 'buildup', title: 'Laagopbouw', text: 'Stel een wand, vloer of dak samen uit lagen en download die als IFCX.', facts: ['editor'] },
      { href: '#/onderdelen/hatches', mark: 'hatches', title: 'Arceringen', text: 'De arceringen van NEN 47, in zwart en in kleur.', facts: [`${hatches.size} arceringen`] },
      ...(list.symbols ? [
        { href: 'symbols/', mark: 'symbols', title: 'Symbolen', text: 'Brandveiligheid volgens NEN 1414, veiligheidsborden, elektra, meubels, detailtekeningen, stempels en meer.', facts: [`${number(list.symbols.count, 0)} symbolen`, `${list.symbols.sets - 1} sets`] },
        { href: 'symbols/#/tekencomponenten', mark: 'components', title: 'Tekencomponenten', text: 'Parametrische tekeningen: deur, wapening, stramien, sanitair en meer. Vul maten in en download.', facts: [`${list.symbols.components} componenten`] },
      ] : []),
      { href: 'codes/', mark: 'codes', title: 'Coderingen', text: 'NLCS, NL-SfB en IFC: zoek een code en zie de onderdelen die erbij horen.', facts: [`${number(list.codeLists?.[0]?.count ?? 0, 0)} NLCS-codes`] },
      ...(list.cadStandards?.length ? [{ href: 'nlcs/', mark: 'standards', title: 'NLCS', text: 'De Nederlandse CAD Standaard: lagen, lijntypen, arceringen, kleuren en symbolen, met downloads.', facts: [`${number(list.cadStandards[0].counts.layers, 0)} lagen`, `versie ${list.cadStandards[0].version}`] }] : []),
      { href: 'standards/', mark: 'standards', title: 'Tekenstandaarden', text: 'Lijnpatronen, pendiktes, lijnstijlen, teksthoogten, schalen en soorten tekeningen.', facts: ['Nederland'] },
    ]),
    group('Fabrikanten / leveranciers', [
      { href: '#/leverancier', mark: 'suppliers', title: 'Fabrikanten / leveranciers', text: 'Per fabrikant of leverancier alle producten bij elkaar.', counted: 'suppliers' },
      { href: 'submit/', mark: 'suppliers', title: 'Producten aanleveren', text: 'Voor fabrikanten en leveranciers: vraag om je producten en 3D-modellen op te nemen.', facts: ['gratis'] },
    ]),
    group('Gereedschap', [
      { href: 'system-editor/', mark: 'systems', picture: 'editor', title: 'Systeemeditor', text: 'Kies een vloer, wand, plafond of dak, geef de maten en zie meteen het resultaat. Ook met gebogen wanden en ronde hoeken.', facts: [`${list.families.filter((f) => ruleOf(f.id)).length} systemen`, 'IFCX, DWG en PDF'] },
      { href: 'lift-plan/', mark: 'site', title: 'Hijsplan', text: 'Teken in plattegrond waar de kraan staat en wat die op elke afstand draagt.', facts: ['op schaal', 'PDF, SVG en IFCX'] },
      { href: 'cad/', mark: 'cad', title: 'IFCCAD-viewer', text: 'Bekijk een 2D-tekening in IFCCAD, uit de bibliotheek of van je eigen computer.', facts: ['in de browser'] },
      { href: 'api/', mark: 'api', title: 'API', text: 'Hoe een programma de bibliotheek ophaalt.', facts: [`uitgave ${list.edition}`] },
    ]),
    group('Uitvoeren, beschrijven en rekenen', [
      { href: 'connections/', mark: 'connections', picture: 'quantities', title: 'Hoeveelheden verbindingen', text: 'Aantallen en gewicht van prefab-verbindingen, per maat en leverancier.', facts: ['staat met CSV'] },
      { href: 'techniques/', mark: 'techniques', title: 'Uitvoeringstechnieken', text: 'Hoe een bouwdeel wordt gemaakt en verwerkt, stap voor stap, met bronnen.', facts: ['2 technieken'] },
      { href: 'specifications/', mark: 'specifications', title: 'Bestekparagrafen', text: 'Eigen bestekteksten per bouwdeel, met invulvelden.', facts: ['59 paragrafen', '21 bepalingen'] },
      { href: 'norms/', mark: 'norms', title: 'Normen en formules', text: 'Formules uit de Eurocodes en de mechanica, elk met het artikel van de norm.', facts: [`${(list.texts ?? []).find((t) => t.kind === 'normen')?.count ?? ''} formules`.trim()] },
    ]),
  );
  recount();
  document.title = 'OpenAEC Library';
  // A picture is made when its tile comes into sight.
  const solidsOf = async (id) => { const family = await loadFamily(list.families.find((f) => f.id === id)); return shortBody(family, previewOf(family)); };
  const about = { list, materials, hatches, solidsOf };
  const watch = new IntersectionObserver((entries) => {
    for (const { target, isIntersecting } of entries) if (isIntersecting) { watch.unobserve(target); cover(target.dataset.cover, target, about); }
  }, { rootMargin: '300px' });
  for (const place of app.querySelectorAll('[data-cover]')) watch.observe(place);
  await cover('hero', front, { ...about, format: { ...(window.innerWidth < 640 ? { width: 640, height: 260 } : { width: 1180, height: 250 }), patience: 500 } });
}

/** What a series comes as: "doorsnede, ligger en kolom". */
const FORMS = { profiles: 'Doorsnede', beams: 'Ligger', columns: 'Kolom' };
const formNames = (forms) => { const names = forms.map((f) => tr(FORMS[f.category]).toLowerCase()); return `${names.slice(0, -1).join(', ')} ${tr('en')} ${names.at(-1)}`; };

async function overview(list, chosen, system = '', place = null) {
  const search = el('input', { type: 'search', autocomplete: 'off' });
  const families = componentsOf(list).sort((a, b) => rank(a) - rank(b));
  const [materials, hatches] = await Promise.all([loadMaterials(list), loadHatches(list)]);
  const kinds = [...new Set(families.map(kindOf)), 'hatches'];
  const kind = el('select', {}, el('option', { value: '' }, 'Alles'), ...kinds.map((k) => el('option', { value: k }, CATEGORIES[k] ?? k)));
  const classes = [...new Set(list.families.flatMap((f) => f.ifcTypes))].sort();
  const ifc = el('select', {}, el('option', { value: '' }, 'Alles'), ...classes.map((c) => el('option', { value: c }, c)));
  const found = el('p', { class: 'found', role: 'status' });
  const items = el('div', { class: 'items' });

  const photo = studio();
  let flat = !photo || recall('openaec-library-view') === '2d';
  // The tiles come from the index alone; a component is fetched when its tile comes into sight.
  // Fetching them all at once is more than a browser allows.
  const rows = families.map((item) => {
    const forms = formsOf(list, item);
    const words = [
      named(item.names), item.names.en, named(item.descriptions), ...[divisionOf(item) ?? CATEGORIES[kindOf(item)]].flatMap((name) => [name, tr(name)]), ...(item.suppliers ?? []),
      ...forms.filter((f) => f !== item).flatMap((f) => [named(f.names), f.names.en, ...f.classification.map((c) => c.code), ...f.types.flatMap((t) => [t.name, ...(t.aliases ?? [])])]),
      ...[...item.classification, ...item.types.flatMap((t) => t.classification ?? [])].map((c) => c.code), ...forms.flatMap((f) => f.ifcTypes), ...item.types.flatMap((t) => [t.name, ...(t.aliases ?? [])]),
    ].join(' ').toLowerCase();
    // One tile per component: its drawing, its name and what it holds.
    const facts = [`${item.types.length} ${item.types.length === 1 ? 'maat' : 'maten'}`, ...(item.lod ? [`LOD ${item.lod}`] : []), ...(forms.length > 1 ? [formNames(forms)] : []), ...(item.category === 'connections' ? [item.types[0].supplier ?? item.suppliers?.[0] ?? 'generiek'] : []), ...(item.period ? [periodOf(item.period)] : item.historic ? ['oude reeks'] : [])];
    const row = el('li', {}, el('a', { class: 'tile', href: `#/${item.id}` },
      el('div', { class: 'thumb' }),
      el('div', { class: 'tile-text' }, el('h3', {}, named(item.names)), el('p', {}, named(item.descriptions))),
      el('p', { class: 'facts' }, ...facts.map((fact) => el('span', {}, fact)))));
    const thumb = row.querySelector('.thumb');
    let turn = 0;
    return {
      item, words, row, forms, ifcTypes: forms.flatMap((f) => f.ifcTypes),
      picture: async (flat) => {
        turn += 1;
        const mine = turn;
        const family = await loadFamily(item);
        if (mine !== turn) return;
        const first = previewOf(family);
        const shown = resolve(family, first.path);
        // A sign for a drawing has no body: that stays a drawing.
        const onPaper = flat || flatOnly(family, shown);
        const picture = onPaper ? drawing(hatchParts(shown, family, materials, hatches), { dimensions: false, axes: item.category.endsWith('profiles'), style: sectionStyle(family, shown.values, materials, hatches) }) : el('canvas', { 'aria-hidden': 'true' });
        if (!onPaper) inTurn(photo, () => photo(picture, shortBody(family, first), materials));
        thumb.classList.toggle('model', !onPaper);
        thumb.replaceChildren(picture);
      },
    };
  });
  // The model is the base; the drawing is there for who looks for a detail. A picture is made when its tile comes into sight.
  const watch = new IntersectionObserver((entries) => {
    for (const { target, isIntersecting } of entries) {
      if (!isIntersecting) continue;
      watch.unobserve(target);
      // A picture that fails leaves its tile without one; the rest of the page stays.
      rows.find((r) => r.row === target).picture(flat).catch((error) => console.error(error));
    }
  }, { rootMargin: '300px' });
  const pictures = () => { for (const r of rows) if (r.picture) { watch.unobserve(r.row); watch.observe(r.row); } };
  const modes = choice('Weergave', [['3d', '3D'], ['2d', '2D']], flat ? '2d' : '3d', (mode) => { flat = mode === '2d' || !photo; remember('openaec-library-view', mode); pictures(); });
  // A hatch is an object of the library too: one tile per hatch of the drawing standards.
  const SETS = { nen47: 'NEN 47', openaec: 'NEN 47 in kleur' };
  for (const hatch of hatches.values()) {
    const item = { id: `arcering/${hatch.key}`, category: 'hatches', ifcTypes: [], types: [] };
    rows.push({
      item,
      words: ['arcering', 'hatch', ...Object.values(hatch.names), SETS[hatch.set] ?? hatch.set, `teken ${hatch.sign}`, hatch.key].join(' ').toLowerCase(),
      row: el('li', {}, el('a', { class: 'tile hatch-tile', href: `#/arcering/${hatch.key}` },
        el('div', { class: 'thumb' }, swatch(hatch, { fill: hatch.fill ? `rgb(${hatch.fill.join(',')})` : '#FFFFFF', width: 240, height: 150 })),
        el('div', { class: 'tile-text' }, el('h3', {}, named(hatch.names)), el('p', {}, lang === 'nl' ? hatch.names.en : hatch.names.nl)),
        el('p', { class: 'facts' }, el('span', {}, SETS[hatch.set] ?? hatch.set), el('span', {}, `teken ${hatch.sign}`)))),
    });
  }
  const filter = () => {
    clear.hidden = !(sectors.size || place || system || search.value || kind.value || ifc.value);
    const wanted = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    const hits = rows.filter((r) => inSector(r.item) && inPlace(r.item, place) && inSystem(r.item, system) && (!kind.value || kindOf(r.item) === kind.value) && (!ifc.value || (r.ifcTypes ?? []).includes(ifc.value)) && wanted.every((w) => r.words.includes(w)));
    // A search for one exact size, such as "he200a", opens that size.
    const exact = squash(search.value);
    for (const r of hits) {
      // Someone who looks for a beam or its IFC class gets the beam, not its section.
      const forms = (r.forms ?? [r.item]).filter((f) => !ifc.value || f.ifcTypes.includes(ifc.value));
      const sizes = forms.flatMap((f) => f.types.map((type) => ({ f, type })));
      const hit = exact && sizes.find(({ type }) => [type.name, ...(type.aliases ?? [])].some((n) => squash(n) === exact));
      const asked = forms.find((f) => wanted.length && FORMS[f.category] && f.category !== 'profiles' && [FORMS[f.category], tr(FORMS[f.category])].some((n) => wanted.includes(n.toLowerCase())));
      r.row.firstChild.href = hit ? `#/${hit.f.id}/${hit.type.id}` : `#/${(asked ?? forms[0]).id}`;
    }
    const tiles = (own) => el('ul', { class: 'tiles' }, ...own.map((r) => r.row));
    // Frames are also in the details: the detail itself, and the parts it is made of.
    const elsewhere = (title, links) => (links.length ? el('p', { class: 'small' }, title, ' ', ...links.flatMap(([href, names], i) => [i ? ', ' : null, el('a', { href }, named(names))])) : null);
    const framed = () => [
      elsewhere('In de detailbibliotheek:', (list.details ?? []).filter((d) => d.subject === 'opening').map((d) => [`/academy/details/#/${d.id}`, d.names])),
      elsewhere('Losse delen:', list.families.filter((f) => f.category === 'parts' && FRAME_PARTS.test(`/${f.id}`.replace(/\/nl-/, '/'))).map((f) => [`#/${f.id}`, f.names])),
    ];
    // A divided kind shows all its parts, also an empty one, unless someone is looking for something.
    const inside = (category, own) => {
      if (!DIVISIONS[category]) return [tiles(own)];
      const names = DIVISIONS[category].map(([name]) => name);
      return names.map((name) => [name, own.filter((r) => (divisionOf(r.item) ?? names[0]) === name)])
        .filter(([, part]) => part.length || (!wanted.length && !ifc.value))
        .map(([name, part]) => el('div', { class: 'division' }, el('h3', {}, name, el('small', {}, ` ${part.length}`)), part.length ? tiles(part) : el('p', { class: 'small' }, 'Nog geen onderdelen.'), ...(name === 'Kozijnen' ? framed() : [])));
    };
    // Tiles in groups by kind, in the order of the overview.
    const groups = new Map();
    for (const r of hits) groups.set(kindOf(r.item), [...(groups.get(kindOf(r.item)) ?? []), r]);
    items.replaceChildren(...[...groups].map(([category, rows]) => el('section', { class: 'group' },
      el('h2', { class: 'with-icon' }, icon(category), CATEGORIES[category] ?? category, el('small', {}, ` ${rows.length}`)),
      ...inside(category, rows))));
    found.textContent = tr(hits.length ? `${hits.length} van ${rows.length} onderdelen` : sectors.size || place || system ? 'Niets gevonden met deze filters. Wis de filters of zoek op iets anders.' : 'Niets gevonden. Zoek op een andere naam, maat of NL-SfB-code.');
  };
  // Only what the ticked fields hold can be chosen.
  const narrow = () => {
    const open = rows.filter((r) => inSector(r.item) && inPlace(r.item, place) && inSystem(r.item, system));
    for (const option of kind.options) option.hidden = option.value !== '' && !open.some((r) => kindOf(r.item) === option.value);
    for (const option of ifc.options) option.hidden = option.value !== '' && !open.some((r) => (r.ifcTypes ?? []).includes(option.value));
  };
  const fields = finder(list, place, (next) => { place = next; switched(); });
  const systems = systemBar(list, system, (code) => { system = code; switched(); });
  const clear = el('button', { type: 'button', class: 'clear', onclick: () => {
    tickOnly();
    [place, system] = [null, ''];
    for (const field of [search, kind, ifc]) field.value = '';
    fields.set(null);
    switched();
  } }, 'Filters wissen');
  const switched = () => {
    if (system && !rows.some((r) => inSector(r.item) && inPlace(r.item, place) && inSystem(r.item, system))) system = '';
    history.replaceState(null, '', place ? `#/vakgebied/${place.sector}/${place.group}${system ? `/${system}` : ''}` : system ? `#/systemen/${system}` : '#/onderdelen');
    systems.fill(system, place);
    narrow();
    for (const select of [kind, ifc]) if (select.selectedOptions[0]?.hidden) select.value = '';
    filter();
  };
  search.addEventListener('input', filter);
  if (searchFromHome) { search.value = searchFromHome; searchFromHome = ''; }
  kind.addEventListener('change', filter);
  ifc.addEventListener('change', filter);
  // An old address of beams or columns leads to the kind they are in now.
  if (kinds.includes(ONE_KIND[chosen] ?? chosen)) kind.value = ONE_KIND[chosen] ?? chosen;
  systems.fill(system, place);
  narrow();
  filter();
  app.replaceChildren(
    el('a', { class: 'back', href: '#/' }, 'Naar het begin'),
    el('h1', {}, 'Bouwonderdelen voor Nederland'),
    el('p', { class: 'intro' }, 'Kies een onderdeel, bekijk maten, tekening en model, en download het als IFCX, DWG, PDF, SVG of voor SketchUp.'),
    fields,
    systems,
    el('p', { class: 'to-editor' }, el('a', { href: 'system-editor/' }, 'Systeemeditor'), el('span', { class: 'small' }, 'Kies een systeem, geef de maten en zie meteen het resultaat.')),
    el('div', { class: 'search' }, el('label', {}, el('span', {}, 'Zoeken op naam, maat, code of IFC-type'), search), el('label', {}, el('span', {}, 'Soort'), kind), el('label', {}, el('span', {}, 'IFC-type'), ifc)),
    el('div', { class: 'found-row' }, found, clear, modes),
    items,
    el('p', { class: 'small intro' }, `Uitgave ${list.edition}. `, el('a', { href: `${API}index.json` }, 'API voor programma’s')),
  );
  pictures();
  document.title = 'OpenAEC Library';
}

function explain(error, family) {
  const parameter = family.parameters.find((p) => p.name === error.parameter);
  if (!parameter) return tr('Deze combinatie van maten kan niet.');
  const name = plainLabel(parameter);
  const unit = unitOf(parameter);
  const computed = parameter.role === 'computed';
  const now = computed && Number.isFinite(error.value) ? `${name} wordt ${number(error.value, 1)} ${unit}. ` : `${name}: `;
  if (error.rule === 'minimum') return `${now}${computed ? 'Minimaal' : 'minimaal'} ${number(error.limit)} ${unit}.`;
  if (error.rule === 'maximum') return `${now}${computed ? 'Maximaal' : 'maximaal'} ${number(error.limit)} ${unit}.`;
  if (error.rule === 'integer') return `${name}: vul een heel getal in.`;
  return `${name}: vul een getal in.`;
}

/** The IFCX of one size, open on the page: the type itself and how a model places it. */
function codeView(item, typePath) {
  const pre = el('pre', { class: 'code', tabindex: '0' });
  const note = el('p', { class: 'small' });
  // An element in a model is a node of its own that inherits the type object; the matrix holds its place in metres.
  const place = JSON.stringify({ path: '<UUID>', inherits: { type: typePath }, attributes: { 'usd::xformop': { transform: [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]] } } }, null, 2)
    .replace(/\[\s+(-?\d+),\s+(-?\d+),\s+(-?\d+),\s+(-?\d+)\s+\]/g, '[$1, $2, $3, $4]');
  const read = async () => {
    const document = await load(API + item.files.family.url);
    // The family node lists only the chosen size among its children, to keep it short.
    const nodes = document.data.filter((n) => n.path === item.path || n.path === typePath).map((n) => (n.path === item.path && n.children
      ? { ...n, children: Object.fromEntries(Object.entries(n.children).filter(([, path]) => path === typePath)) }
      : n));
    // The size comes first: that is what the page is about.
    return JSON.stringify({ header: document.header, imports: document.imports, data: nodes.reverse() }, null, 2);
  };
  const kinds = [
    ['Deze maat', read, 'Het type met zijn maten, en het component met parameters en formules.'],
    ...(item.files['3d'] && [undefined, typePath.split('/').at(-1)].includes(item.files['3d'].only) ? [['Plaatsen in een model', async () => place, 'Deze maat is een typeobject, met IFC-klasse en 3D-vorm. Een geplaatst onderdeel verwijst ernaar met inherits.']] : []),
  ];
  const tabs = kinds.map(([title, make, text]) => {
    const tab = el('button', { type: 'button', onclick: async () => {
      for (const t of tabs) t.setAttribute('aria-pressed', String(t === tab));
      note.textContent = tr(text);
      pre.textContent = await make();
      pre.scrollTop = 0;
    } }, title);
    return tab;
  });
  const copy = el('button', { type: 'button', class: 'copy', onclick: async () => {
    try { await navigator.clipboard.writeText(pre.textContent); copy.textContent = tr('Gekopieerd'); } catch { copy.textContent = tr('Kopiëren lukt niet; selecteer de tekst'); }
    setTimeout(() => { copy.textContent = tr('Kopieer code'); }, 2000);
  } }, 'Kopieer code');
  tabs[0].click();
  return el('div', { class: 'ifcx' }, el('div', { class: 'kinds' }, ...tabs, copy), note, pre,
    el('p', { class: 'small' }, 'Het hele bestand, met alle maten: ', el('a', { href: API + item.files.family.url }, 'family.ifcx')));
}

/** Choices such as a colour, by component and parameter. */
const kept = new Map();

/** The same size as a section, a beam or a column. */
function formBar(list, item, type) {
  const forms = formsOf(list, baseOf(list, item) || item);
  if (forms.length < 2) return null;
  return el('nav', { class: 'choice forms', 'aria-label': 'Vorm' }, ...forms.map((f) => el('a', { href: `#/${f.id}/${f.types.some((t) => t.id === type.id) ? type.id : ''}`, ...(f === item ? { 'aria-current': 'page' } : {}) }, FORMS[f.category])));
}

// Components that another took the place of; an old address leads to the new one.
const REPLACED = { 'nl-mobiele-kraan': 'nl-telescoopkraan-30t' };
async function component(list, id, typeId, current) {
  if (REPLACED[id]) { window.location.replace(`#/${REPLACED[id]}`); return; }
  const item = list.families.find((f) => f.id === id);
  if (!item) {
    app.replaceChildren(el('h1', {}, 'Onderdeel niet gevonden'), el('p', { class: 'notice' }, el('a', { href: '#/onderdelen' }, 'Bekijk alle onderdelen')));
    return;
  }
  const [family, materials, hatches] = await Promise.all([loadFamily(item), loadMaterials(list), loadHatches(list)]);
  if (!current()) return;
  const type = family.types.find((t) => t.id === typeId) ?? previewOf(family);
  const name = named(family.names);
  const editable = family.parameters.filter((p) => ['type', 'instance'].includes(p.role));
  const first = resolve(family, type.path);
  const standard = first.values;
  const area = item.category.endsWith('profiles');
  const steel = family.identity.material === 'staal';
  // What is only a section is drawn out here as long as the reader wants.
  const upright = stands(family);
  let reach = ['floors', 'walls', 'timber'].includes(item.category) ? BODY_LENGTH : 500;
  let waiting;
  // Every ball is a part of its own, so a floor with balls stays shorter.
  const longest = first.profiles.some((p) => p.ball) ? 4000 : LONGEST;
  const long = first.solids.length ? null : el('label', { class: 'reach' }, el('span', {}, upright ? 'Hoogte [mm]' : 'Lengte [mm]'),
    el('input', { type: 'number', inputmode: 'numeric', min: '100', max: String(longest), step: '100', value: String(reach), oninput: (event) => {
      const value = event.target.valueAsNumber;
      const fits = value >= 100 && value <= longest;
      if (fits) event.target.removeAttribute('aria-invalid'); else event.target.setAttribute('aria-invalid', 'true');
      clearTimeout(waiting);
      if (fits) waiting = setTimeout(() => { reach = value; update(); }, 250);
    } }));
  // The section box: what stays of the model along each direction, in percent.
  const standing = upright || (['columns', 'windows'].includes(item.category) && item.ifcTypes[0] !== 'IfcMember');
  const sides = standing ? ['Breedte', 'Diepte', 'Hoogte'] : ['Lengte', 'Breedte', 'Hoogte'];
  const cutBy = item.category === 'connections' ? [1, 0, 50] : standing ? [2, 1, 60] : [0, 1, 60];
  const box = sides.map(() => [0, 100]);
  const cutOpen = (on) => space?.section(on ? box.map((side) => side.map((v) => v / 100)) : null);
  const sliders = sides.map((label, axis) => [0, 1].map((end) => el('input', {
    type: 'range', min: '0', max: '100', step: '1', value: String(box[axis][end]), 'aria-label': `${tr(label)}, ${tr(end ? 'tot' : 'vanaf')}`,
    oninput: (event) => {
      const value = Number(event.target.value);
      box[axis][end] = end ? Math.max(value, box[axis][0] + 1) : Math.min(value, box[axis][1] - 1);
      event.target.value = String(box[axis][end]);
      cutOpen(true);
    },
  })));
  const slices = el('div', { class: 'slices', hidden: true }, ...sliders.flatMap((pair, axis) => [el('span', {}, sides[axis]), ...pair]));
  const knife = el('button', { type: 'button', class: 'knife', 'aria-pressed': 'false', onclick: () => {
    slices.hidden = !slices.hidden;
    knife.setAttribute('aria-pressed', String(!slices.hidden));
    canvas.classList.toggle('cut-open', !slices.hidden);
    // Opened, it cuts at once, so that the inside shows.
    box.forEach((side, axis) => side.forEach((_, end) => { side[end] = axis === cutBy[0] && end === cutBy[1] ? cutBy[2] : end * 100; }));
    sliders.forEach((pair, axis) => pair.forEach((input, end) => { input.value = String(box[axis][end]); }));
    cutOpen(!slices.hidden);
  } }, 'Doorsnijden');
  const canvas = el('canvas', { tabindex: '0', role: 'img', 'aria-label': `3D-model van ${name} ${type.name}. Draai met de pijltjestoetsen, zoom met plus en min.` });
  const model = flatOnly(family, first) ? null : el('div', { class: 'view' }, canvas, el('p', { class: 'hint' }, 'Sleep om te draaien, scrol om te zoomen'), long,
    slices, knife,
    el('div', { class: 'zoom' },
      el('button', { type: 'button', 'aria-label': 'Inzoomen', onclick: () => space?.zoomBy(1.4) }, '+'),
      el('button', { type: 'button', 'aria-label': 'Uitzoomen', onclick: () => space?.zoomBy(1 / 1.4) }, '−'),
      el('button', { type: 'button', 'aria-label': 'Hele model tonen', onclick: () => space?.reset() }, 'Alles')));
  // Beside the model one drawing: the section that belongs to its kind, or a view of the model.
  const SECTION = { windows: item.ifcTypes[0] === 'IfcMember' ? 'Doorsnede' : 'Aanzicht', connections: 'Detail', fasteners: 'Detail', castin: 'Detail' };
  // Drawn from outside, with the plan below it, instead of cut through.
  const seen = first.solids.some((s) => s.views) || (first.solids.length > 0 && first.solids.every((s) => s.kind === 'box' && !s.part));
  let view = 'section';
  let shownNow = null;
  const paper = el('div', { class: 'paper' });
  const views = choice('Tekening', [['section', flatOnly(family, first) ? 'Symbool' : first.profiles.some((p) => p.plain) ? 'Aanzicht' : upright ? 'Plattegrond' : seen ? 'Aanzicht' : SECTION[item.category] ?? 'Doorsnede'], ['top', 'Bovenaanzicht'], ['front', 'Vooraanzicht'], ['side', 'Zijaanzicht']].slice(0, flatOnly(family, first) ? 1 : 4), view, (value) => { view = value; draw(); });
  const sheet = el('div', { class: 'view sheet' }, views, paper);
  const message = el('p', { class: 'message', role: 'status' });
  const computed = el('dl');
  const inputs = new Map();

  for (const parameter of editable) {
    const boolean = parameter.kind === 'boolean';
    if (parameter.kind === 'choice') {
      // A colour that was chosen stays when the reader goes to another size.
      const key = `${id}/${parameter.name}`;
      const now = parameter.choices.includes(kept.get(key)) ? kept.get(key) : standard[parameter.name];
      inputs.set(parameter.name, el('select', { onchange: ({ target }) => kept.set(key, target.value) },
        ...parameter.choices.map((c) => el('option', { value: c, selected: c === now }, choiceName(parameter, c, materials)))));
      continue;
    }
    inputs.set(parameter.name, boolean
      ? el('input', { type: 'checkbox', checked: standard[parameter.name] })
      : el('input', { type: 'number', inputmode: 'decimal', step: parameter.kind === 'integer' ? '1' : 'any', value: String(standard[parameter.name]) }));
  }
  const read = () => Object.fromEntries(editable.map((p) => {
    const input = inputs.get(p.name);
    return [p.name, p.kind === 'boolean' ? input.checked : p.kind === 'choice' ? input.value : input.valueAsNumber];
  }));

  let space = null;
  // Work of a later phase, such as cutting off a pile head: before it, or after it.
  let after = false;
  // A build-up is shown with its layers opened in steps, or as it is.
  const layered = first.solids.some((s) => s.rank > 0);
  let stepped = layered;
  const cutting = first.solids.some((s) => s.phase?.demolished === 'cut-off') ? el('div', { class: 'phase' },
    choice('Fase', [[false, 'Voor het afhakken'], [true, 'Na het afhakken']], after, (value) => { after = value; show(shownNow.whole); }),
    el('p', { class: 'small' }, 'Oranje is de paalkop boven de afhakhoogte. Die is een eigen onderdeel met een eigen fase.')) : null;
  const layers = layered ? el('div', { class: 'phase' }, choice('Lagen', [[true, 'Lagen opengewerkt'], [false, 'Hele opbouw']], stepped, (value) => { stepped = value; show(shownNow.whole); })) : null;
  // How much of it is drawn: only the room it takes up, its main shape, or all of it.
  const levels = levelsOf(family.identity.lod, first.solids);
  let level = family.identity.lod;
  const detail = levels.length < 2 ? null : el('div', { class: 'phase' }, choice('Detailniveau', levels.map((l) => [l, `LOD ${l}`]), level, (value) => { level = value; show(shownNow.whole); }),
    el('p', { class: 'small' }, 'Dit niveau geldt ook voor de download.'));
  function show(whole, moving = false) {
    // A part that is there for a later phase stays in the files; only the picture changes.
    const phased = after ? whole.solids.filter((s) => !s.phase?.demolished) : whole.solids;
    const result = { ...whole, solids: detail ? shownAt(phased, level) : phased };
    const body = bodyOf(result, family, reach);
    shownNow = { whole, result, solids: body };
    // While something moves only the model follows; the drawing waits until it stands still.
    if (!moving) draw();
    space?.show(stepped ? opened(body) : body, materials, { moving: moving || parked });
  }
  let parked = false;
  function draw() {
    const { result, solids } = shownNow;
    const label = `${tr('Tekening van')} ${name} ${type.name}`;
    paper.replaceChildren(result.drawn === false
      ? el('p', { class: 'notice', style: 'padding:24px' }, 'Dit onderdeel komt niet op de tekening. Het blijft in het model en telt mee in de hoeveelheden.')
      : view === 'section' ? drawing(hatchParts(result, family, materials, hatches), { label, axes: area, style: sectionStyle(family, result.values, materials, hatches) }) : drawing({ solids }, { label, view }));
  }
  // A crane has its load chart below the model, and each moves the other.
  const chart = !family.loadChart ? null : loadChart({ el, number, link, named, locale, chart: family.loadChart, plan: `lift-plan/#/${id}`,
    radiusAt: (values, angle) => resolve(withoutShapes(family), type.path, { ...read(), ...forModel(family, values), [family.loadChart.angleParameter]: angle }).values[family.loadChart.radiusParameter] / 1000,
    set: (values) => {
      for (const [key, value] of Object.entries(values)) { const input = inputs.get(key); if (input.type === 'checkbox') input.checked = Boolean(value); else input.value = String(value); }
      update();
    } });
  const motion = flatOnly(family, first) ? null : motionPanel({ el, tr, number, family, range: (parameter, values) => rangeOf(family, type.path, values, parameter), labelOf: (p) => plainLabel(p),
    move: (values) => {
      for (const [key, value] of Object.entries(values)) { const input = inputs.get(key); if (input.type === 'checkbox') input.checked = Boolean(value); else input.value = String(value); }
      let result;
      try { result = resolve(family, type.path, read()); } catch { return; }
      parked = true;
      show(result, true);
      chart?.show(result.values);
      motion.show(result.values);
    },
    settle: () => { parked = true; update(); parked = false; } });
  function update() {
    for (const input of inputs.values()) input.removeAttribute('aria-invalid');
    let result;
    try {
      result = resolve(family, type.path, read());
    } catch (error) {
      inputs.get(error.parameter)?.setAttribute('aria-invalid', 'true');
      message.className = 'message problem';
      message.textContent = tr(`${explain(error, family)} De pagina toont nog de vorige maten.`);
      sheet.classList.add('old');
      model?.classList.add('old');
      return;
    }
    sheet.classList.remove('old');
    model?.classList.remove('old');
    const changed = editable.some((p) => result.values[p.name] !== standard[p.name]);
    message.className = 'message';
    message.textContent = tr(changed ? 'Je bekijkt aangepaste maten.' : 'Je bekijkt de standaardmaten.');
    show(result);
    chart?.show(result.values);
    motion?.show(result.values);
    // Profiles: area and mass per metre follow from the shape itself.
    const surface = area ? result.profiles.reduce((sum, p) => sum + p.area, 0) : 0;
    const shape = surface ? [
      el('dt', {}, 'Oppervlakte (', symbolOf('A'), ')'), el('dd', {}, `${number(surface, 0)} mm²`),
      ...(steel ? [el('dt', {}, 'Massa per meter (', symbolOf('G'), ')'), el('dd', {}, `${number((surface * DENSITY) / 1e6, 1)} kg/m`)] : []),
    ] : [];
    const weighed = item.category === 'connections' ? quantitiesOf(family, result, materials) : null;
    const PIECES = { huls: 'huls', staaf: 'staaf', schacht: 'bout', kop: 'boutkop', plaat: 'plaat', beugel: 'beugels' };
    const weights = weighed ? [
      el('dt', {}, 'Gewicht (', symbolOf('m'), ')'), el('dd', {}, `${number(weighed.mass, 3)} kg`),
      ...(weighed.parts.length > 1 ? weighed.parts.flatMap((p) => [el('dt', {}, `waarvan ${PIECES[p.name] ?? p.name}`), el('dd', {}, `${number(p.mass, 3)} kg`)]) : []),
    ] : [];
    computed.replaceChildren(...weights, ...family.parameters.filter((p) => ['computed', 'fixed'].includes(p.role) && p.ifc !== 'GrossWeight')
      .flatMap((p) => [el('dt', {}, ...labelOf(p)), el('dd', {}, p.kind === 'choice'
        ? choiceName(p, result.values[p.name], materials)
        : p.kind === 'boolean' ? (result.values[p.name] ? 'ja' : 'nee') : `${number(result.values[p.name])} ${unitOf(p)}`)]), ...shape);
  }

  // Maker, article and EAN stand with the product already.
  const aliases = type.aliases.filter((a) => a !== type.name && !Object.values(type.product ?? {}).includes(a));
  const composer = composerOf({ el, choice, family, item, type, load, API, list, loadFamily, set: (values) => {
    for (const [key, value] of Object.entries(values)) inputs.get(key).value = String(value);
    update();
  } });
  // Many sizes that are each "one thing, another": two short lists in place of a long one.
  const halves = family.types.map((t) => t.name.split(', '));
  const split = halves.length > 40 && halves.every((h) => h.length === 2);
  const pick = (k) => el('select', { onchange: ({ target }) => {
    const other = halves[family.types.indexOf(type)][1 - k];
    const same = halves.findIndex((h) => h[k] === target.value && h[1 - k] === other);
    const next = family.types[same < 0 ? halves.findIndex((h) => h[k] === target.value) : same];
    window.location.hash = `#/${id}/${next.id}`;
  } }, ...[...new Set(halves.map((h) => h[k]))].map((name) => el('option', { value: name, selected: name === halves[family.types.indexOf(type)][k] }, name[0].toUpperCase() + name.slice(1))));
  const pair = split ? [pick(0), pick(1)] : [];
  const choose = el('select', { onchange: (event) => { window.location.hash = `#/${id}/${event.target.value}`; } },
    ...family.types.map((t) => el('option', { value: t.id, selected: t === type }, t.status === 'review' ? `${t.name} (${item.category === 'windows' ? 'schematisch' : 'te controleren'})` : t.name)));
  const form = el('form', { class: 'controls', oninput: (event) => { if (event.target !== choose && !pair.includes(event.target)) update(); }, onsubmit: (event) => event.preventDefault() },
    ...(split ? [el('label', {}, el('span', {}, item.id === 'nl-metselverband' ? 'Verband' : 'Soort'), pair[0]), el('label', {}, el('span', {}, item.id === 'nl-metselverband' ? 'Steenformaat' : 'Maat'), pair[1])] : [el('label', {}, el('span', {}, 'Standaardmaat'), choose)]),
    aliases.length ? el('p', { class: 'small' }, `Ook bekend als ${aliases.join(', ')}`) : null,
    composer?.form,
    type.status === 'review' ? el('p', { class: 'warning' }, item.category === 'windows'
      ? 'Schematische doorsnede: een deel van de maten is aangenomen. Gebruik voor productie de tekening van de fabrikant.'
      : 'Deze maten wijken af van gepubliceerde tabellen en worden nog gecontroleerd.') : null,
    el('div', { class: 'pair' }, ...editable.map((p) => (p.kind === 'boolean'
      ? el('label', { class: 'check' }, inputs.get(p.name), el('span', {}, ...labelOf(p)))
      : el('label', {}, el('span', {}, ...labelOf(p), unitOf(p) ? ` [${unitOf(p)}]` : ''), inputs.get(p.name))))),
    message,
    el('button', {
      type: 'button',
      onclick: () => {
        for (const p of editable) {
          if (p.kind === 'boolean') inputs.get(p.name).checked = standard[p.name];
          else inputs.get(p.name).value = String(standard[p.name]);
          kept.delete(`${id}/${p.name}`);
        }
        update();
      },
    }, 'Terug naar standaardmaten'));

  const { provenance } = family;
  // From a generic size to the products of suppliers, and back.
  const other = (path) => {
    for (const f of list.families) {
      const t = path.startsWith(`${f.path}/types/`) && f.types.find((x) => path === `${f.path}/types/${x.id}`);
      if (t) return el('a', { href: `#/${f.id}/${t.id}` }, t.name);
    }
    return path;
  };
  const linked = (relation) => type.links.filter((l) => l.relation === relation).map((l) => other(l.target));
  const products = linked('product');
  const generic = linked('generic');
  const supply = item.category !== 'connections' && !type.product ? null : el('section', {}, el('h2', {}, type.product ? 'Product' : 'Fabrikanten / leveranciers'),
    type.product ? el('dl', {},
      el('dt', {}, 'Fabrikant / leverancier'), el('dd', {}, supplierLink(list, type.product.manufacturer)),
      el('dt', {}, 'Artikel'), el('dd', {}, type.product.article),
      ...(type.product.ean ? [el('dt', {}, 'EAN'), el('dd', {}, type.product.ean)] : []),
      ...(type.product.finish ? [el('dt', {}, 'Afwerking'), el('dd', {}, type.product.finish)] : []),
      ...(type.product.url ? [el('dt', {}, 'Productinformatie'), el('dd', {}, link(type.product.url, 'Productpagina'), ...(type.product.brochure ? [' ', tr('en'), ' ', link(type.product.brochure, 'brochure (PDF)')] : []))] : []),
      ...(type.product.mark ? [el('dt', {}, 'Merk'), el('dd', {}, type.product.mark)] : []),
      ...(generic.length ? [el('dt', {}, 'Generiek'), el('dd', {}, ...generic)] : []))
      : products.length ? el('ul', { class: 'files' }, ...products.map((p) => el('li', {}, p))) : el('p', { class: 'small' }, 'Voor deze maat is nog geen product van een leverancier gekoppeld.'),
    item.category === 'connections' ? el('p', { class: 'small' }, el('a', { href: 'connections/' }, 'Hoeveelhedenstaat van alle verbindingen')) : null);
  // How a size is sold: loose or on a strip, and the packages one in the other.
  const forms = [['loose', 'Losse schroef'], ['collated', 'Op band']].flatMap(([relation, title]) => linked(relation).map((a) => [title, a]));
  const inside = (p) => type.packages.find((x) => x.path === p.contains);
  const pieces = (p) => p.quantity * (inside(p) ? pieces(inside(p)) : 1);
  const packing = !type.packages.length && !forms.length ? null : el('section', {}, el('h2', {}, 'Verpakking'),
    el('dl', {}, ...type.packages.flatMap((p) => [
      el('dt', {}, p.name), el('dd', {}, inside(p) ? `${number(p.quantity, 0)} × ${number(pieces(inside(p)), 0)} = ${number(pieces(p), 0)}` : number(p.quantity, 0), ' (', link(p.url, p.source), ')'),
    ]), ...forms.flatMap(([title, a]) => [el('dt', {}, title), el('dd', {}, a)])),
    type.packages.length ? el('p', { class: 'small' }, 'Een prijs hoort bij een verpakking en komt uit de kostenbibliotheek. Er is nog geen prijs gekoppeld.') : null);
  // The other way round: which details use this size, and which another size of it.
  const inDetails = (list.details ?? []).filter((d) => d.families.includes(item.path));
  const usedIn = !inDetails.length ? null : el('section', {}, el('h2', {}, 'In details'),
    el('ul', { class: 'files' }, ...inDetails.map((d) => el('li', {}, el('a', { href: `/academy/details/#/${d.id}` }, named(d.names)), d.uses.includes(type.path) ? null : el('span', { class: 'small' }, ' ', 'met een andere maat')))));
  app.replaceChildren(
    el('a', { class: 'back', href: '#/onderdelen' }, 'Alle onderdelen'),
    el('h1', {}, name),
    el('p', { class: 'intro' }, named(family.descriptions)),
    ...[formBar(list, item, type)].filter(Boolean),
    ruleOf(item.id) && first.drawn !== false ? el('p', { class: 'to-editor' }, el('a', { href: `system-editor/#/${item.id}/${type.path}` }, 'Open in de systeemeditor'), el('span', { class: 'small' }, 'Vul er een eigen wand, vloer, plafond of dak mee.')) : '',
    el('div', { class: 'bench' }, el('div', {}, el('div', { class: model ? 'views' : 'views single' }, model, sheet),
      cutting,
      motion?.form,
      layers,
      detail,
      downloads({ el, tr, number, flat: flatOnly(family, first), moving: () => motionOf(family, type.path, read()), solidsOf: () => shownNow.solids, materials, drawn: () => shownNow.result.drawn !== false,
        drawing: () => ({ result: hatchParts(shownNow.result, family, materials, hatches), style: sectionStyle(family, shownNow.whole.values, materials, hatches) }),
        about: () => ({ id: item.id, path: type.path, name: type.name, version: family.identity.version, values: shownNow.whole.values, classification: [...item.classification, ...type.classification], sizes: family.parameters.map((p) => ({ name: p.name, title: plainLabel(p), unit: p.unit })), changed: editable.some((p) => shownNow.whole.values[p.name] !== standard[p.name]), level: detail && level < family.identity.lod ? level : null }) }),
      el('div', { class: 'opens' },
        // Not connected yet: the programs cannot take over a component from a page so far.
        ...['Open BIM Suite Modeler', 'Open CAD Studio'].map((program) => el('button', { type: 'button', disabled: true }, `Open in ${program}`)),
        el('p', { class: 'small' }, 'Deze knoppen werken binnenkort.'))), form),
    el('div', { class: 'details' },
      battenSpacing({ el, tr, materials, values: standard, type }),
      chart?.section,
      el('section', { class: 'wide' }, el('h2', {}, 'IFCX-code'), codeView(item, type.path)),
      el('section', {}, el('h2', {}, 'Eigenschappen'), computed,
        family.period ? el('dl', { class: 'period' }, el('dt', {}, 'Toepassingsperiode'), el('dd', {}, periodOf(family.period))) : null,
        family.period?.notes ? el('p', { class: 'small' }, named(family.period.notes)) : null,
        area && steel ? el('p', { class: 'small', style: 'margin-top:12px' }, `Oppervlakte en massa zijn uit de vorm berekend, met ${number(DENSITY, 0)} kg/m³.`) : null),
      supply,
      packing,
      usedIn,
      el('section', {}, el('h2', {}, 'Alle standaardmaten'),
        el('ul', { class: 'files' },
          ...[['family', 'Parameters en maten'], ['2d', '2D-tekeningen (IFCCAD)'], ['3d', '3D-modellen']]
            .filter(([key]) => item.files[key])
            .map(([key, text]) => el('li', {}, el('a', { href: API + item.files[key].url, download: `${item.id}-${key}.ifcx` }, text), item.files[key].only ? el('span', { class: 'small' }, ' ', 'alleen de voorbeeldmaat') : null))),
        el('p', { class: 'small' }, item.files['2d'].only || item.files['3d']?.only ? 'Bij een uitgebreid component staat in de tekening of het model alleen de voorbeeldmaat. Elke andere maat, ook je eigen, maak je met de knoppen onder de tekening.' : 'Deze bestanden bevatten alle standaardmaten. Een bestand met je eigen maten maak je met de knoppen onder de tekening.'),
        item.files['2d'].only && item.files['2d'].only !== type.id ? null : el('p', {}, el('a', { href: `cad/?file=${encodeURIComponent(`../${API}${item.files['2d'].url}`)}&drawing=${encodeURIComponent(`/types/${type.id}/`)}` }, 'Open de 2D-tekening in de IFCCAD-viewer'))),
      el('section', {}, el('h2', {}, 'Herkomst'),
        el('dl', { class: 'origin' },
          el('dt', {}, 'Versie'), el('dd', {}, family.identity.version),
          ...(family.identity.lod ? [el('dt', {}, 'Detailniveau'), el('dd', {}, `LOD ${family.identity.lod}`)] : []),
          ...(item.suppliers?.length ? [el('dt', {}, 'Fabrikant / leverancier'), el('dd', {}, ...item.suppliers.flatMap((n, i) => [i ? ', ' : null, supplierLink(list, n)]))] : []),
          el('dt', {}, 'Bron'), el('dd', {}, provenance.source),
          ...(provenance.sources ?? []).flatMap((s) => [
            el('dt', {}, s.use ?? 'Bron'),
            el('dd', {}, link(s.url, s.name), `, geraadpleegd op ${new Date(`${s.consulted}T00:00:00`).toLocaleDateString(locale, { day: 'numeric', month: 'long', year: 'numeric' })}`),
          ]),
          el('dt', {}, 'Licentie'), el('dd', {}, link('https://creativecommons.org/licenses/by/4.0/deed.nl', 'CC BY 4.0')),
          ...[...item.classification, ...type.classification].flatMap((c) => [el('dt', {}, c.system), el('dd', {}, c.code ? link(c.uri, c.code) : c.reason, c.code && c.reason ? el('small', { class: 'usual' }, c.reason) : null)])),
        provenance.note ? el('p', { class: 'small', style: 'margin-top:12px' }, provenance.note) : null)),
  );
  space = model && viewer(canvas);
  if (model && !space) model.replaceChildren(el('p', { class: 'notice', style: 'padding:24px' }, 'Deze browser kan het 3D-model niet tonen. Download het 3D-bestand hieronder.'));
  document.title = `${name} | OpenAEC Library`;
  update();
}

/** One supplier: who it is and what the library has of it. */
async function supplierPage(list, id) {
  const supplier = (list.suppliers ?? []).find((s) => s.id === id);
  if (!supplier) { await suppliersPage(list); return; }
  const [materials, photo] = [await loadMaterials(list), studio()];
  const own = list.families.filter((f) => f.suppliers?.includes(supplier.name));
  const tiles = await Promise.all(own.map(async (item) => {
    const family = await loadFamily(item);
    const thumb = el('canvas', { 'aria-hidden': 'true' });
    if (photo) inTurn(photo, () => photo(thumb, shortBody(family, previewOf(family)), materials));
    return el('li', {}, el('a', { class: 'tile', href: `#/${item.id}` }, el('div', { class: 'thumb model' }, thumb),
      el('div', { class: 'tile-text' }, el('h3', {}, named(item.names)), el('p', {}, named(item.descriptions))),
      el('p', { class: 'facts' }, el('span', {}, ((n) => `${n} ${n === 1 ? 'maat' : 'maten'}`)(sizesOf(item, supplier.name))), el('span', {}, CATEGORIES[item.category] ?? item.category))));
  }));
  const sizes = own.reduce((n, f) => n + sizesOf(f, supplier.name), 0);
  app.replaceChildren(
    el('a', { class: 'back', href: '#/leverancier' }, 'Alle fabrikanten / leveranciers'),
    el('div', { class: 'logo large' }, supplier.logo ? el('img', { src: supplier.logo, alt: `Logo ${supplier.name}` }) : el('strong', {}, supplier.name)),
    el('h1', {}, supplier.name),
    el('p', { class: 'intro' }, named(supplier.descriptions)),
    el('p', {}, 'Website: ', siteOf(supplier)),
    el('section', { class: 'group' }, el('h2', {}, 'In de bibliotheek', el('small', {}, ` ${sizes}`), el('small', {}, sizes === 1 ? ' maat' : ' maten')), el('ul', { class: 'tiles' }, ...tiles)),
    el('p', { class: 'small intro' }, 'De maten komen uit openbare documentatie van de leverancier of uit het werk van 3BM; de bron staat bij elk onderdeel. Controleer een maat bij de leverancier voordat je bestelt.'),
    el('p', { class: 'small intro' }, LOGOS),
  );
  document.title = `${supplier.name} | OpenAEC Library`;
}
/** A link to the maker's own website, shown by its address. */
const siteOf = ({ url }) => link(url, new URL(url).hostname.replace(/^www\./, ''));
const LOGOS = 'Logo’s en merknamen zijn van de fabrikanten zelf en vallen niet onder CC BY 4.0.';

/** The way in for a maker that wants its products in the library. */
const SUBMIT = () => el('p', { class: 'submit-line' }, el('span', {}, 'Fabrikant of leverancier?'), el('a', { class: 'button', href: 'submit/' }, 'Producten aanleveren'));

/** How many sizes of a component come from this supplier. */
const sizesOf = (item, name) => item.types.filter((t) => !t.supplier || t.supplier === name).length;
/** The suppliers with something in the ticked fields. */
const makersOf = (list) => (list.suppliers ?? []).filter((s) => !sectors.size || list.families.some((f) => f.suppliers?.includes(s.name) && inSector(f)));

function suppliersPage(list) {
  const makers = el('ul', { class: 'tiles ways' });
  const fill = () => makers.replaceChildren(...makersOf(list).map((s) => {
    const own = list.families.filter((f) => f.suppliers?.includes(s.name) && inSector(f));
    return el('li', {}, el('div', { class: 'tile way maker' }, el('div', { class: 'logo' }, s.logo ? el('img', { src: s.logo, alt: '' }) : el('strong', {}, s.name)),
      el('div', { class: 'tile-text' }, el('h3', {}, el('a', { href: `#/leverancier/${s.id}` }, s.name)), el('p', {}, named(s.descriptions)), el('p', { class: 'site' }, siteOf(s))),
      el('p', { class: 'facts' }, el('span', {}, `${own.length} ${own.length === 1 ? 'component' : 'componenten'}`), el('span', {}, `${own.reduce((n, f) => n + sizesOf(f, s.name), 0)} maten`))));
  }));
  fill();
  app.replaceChildren(
    el('a', { class: 'back', href: '#/' }, 'Naar het begin'),
    el('h1', {}, 'Fabrikanten / leveranciers'),
    el('p', { class: 'intro' }, 'Fabrikanten en leveranciers van wie producten in de bibliotheek staan.'),
    SUBMIT(),
    sectorBar(fill),
    makers,
    el('p', { class: 'small intro' }, LOGOS),
  );
  document.title = tr('Fabrikanten / leveranciers | OpenAEC Library');
}

// The longest a floor or a member can be drawn out in 3D, in millimetres.
const LONGEST = 12000;
let visit = 0;
/** One hatch of a drawing standard: what it looks like and how it is stored. */
async function hatchPage(list, key) {
  const file = (list.standards ?? []).find((f) => f.url.endsWith('hatches.ifcx'));
  const document_ = file ? await load(API + file.url) : { data: [] };
  const node = document_.data.find((n) => n.attributes?.['openaec::library::hatch']?.key === key);
  if (!node) {
    app.replaceChildren(el('h1', {}, 'Arcering niet gevonden'), el('p', {}, el('a', { href: '#/onderdelen' }, 'Bekijk alle onderdelen')));
    return;
  }
  const hatch = node.attributes['openaec::library::hatch'];
  const standard = document_.data.find((n) => n.attributes?.['openaec::hatchstandard']?.set === hatch.set)?.attributes['openaec::hatchstandard'];
  const fill = hatch.fill ? `rgb(${hatch.fill.join(',')})` : '#FFFFFF';
  app.replaceChildren(
    el('a', { class: 'back', href: '#/onderdelen' }, 'Alle onderdelen'),
    el('h1', {}, named(hatch.names)),
    el('p', { class: 'intro' }, `Arcering volgens ${(named(standard?.names) || hatch.set)}, teken ${hatch.sign}. Op ware grootte voor een tekening op papier.`),
    el('div', { class: 'bench' },
      el('div', { class: 'hatch-view' }, swatch(hatch, { fill, label: `Arcering ${named(hatch.names)}`, width: 600, height: 340 })),
      el('aside', {},
        el('section', {}, el('h2', {}, 'Eigenschappen'), el('dl', {},
          el('dt', {}, 'Standaard'), el('dd', {}, (named(standard?.names) || hatch.set)),
          el('dt', {}, 'Teken'), el('dd', {}, String(hatch.sign)),
          el('dt', {}, 'Tegel'), el('dd', {}, `${number(hatch.tile[0])} x ${number(hatch.tile[1])} mm`),
          el('dt', {}, 'Hoek'), el('dd', {}, `${number(hatch.angle)}°`),
          el('dt', {}, 'Schaal'), el('dd', {}, number(hatch.scale[0])),
          ...(hatch.families ? [el('dt', {}, 'Lijnen'), el('dd', {}, hatch.families.map((f) => `${number(f.angle)}°, om de ${number(f.spacing, 3)} mm`).join('; '))] : []),
          ...(hatch.fit === 'thickness' ? [el('dt', {}, 'In een laag'), el('dd', {}, 'van vlak tot vlak')] : []))),
        el('section', {}, el('h2', {}, 'Namen'), el('dl', {}, ...Object.entries(hatch.names).flatMap(([language, name]) => [el('dt', {}, language.toUpperCase()), el('dd', {}, name)]))),
        el('section', {}, el('h2', {}, 'Downloaden'), el('p', {}, el('a', { href: API + file.url, download: 'hatches.ifcx' }, 'Alle arceringen als IFCX')),
          el('p', { class: 'small' }, el('a', { href: 'standards/' }, 'Bekijk de hele tekenstandaard'))))),
    el('section', { class: 'ifcx' }, el('h2', {}, 'IFCX'), el('p', { class: 'small' }, 'Zo staat deze arcering in de bibliotheek.'), el('pre', { class: 'code' }, JSON.stringify(node, null, 2))),
  );
  document.title = `${named(hatch.names)} | OpenAEC Library`;
  app.focus();
}

/** The place that an address names; its field is ticked. */
function placeOf(list, sector, group) {
  const known = (list.sectors ?? []).find((s) => s.code === sector);
  if (!known) return null;
  tickOnly(sector);
  return [...known.groups, ...known.moreGroups].includes(group) ? { sector, group } : null;
}

async function route() {
  visit += 1;
  const mine = visit;
  const [, id, type, part, system] = window.location.hash.split('/');
  try {
    const list = await readPacked(`${API}${COUNTRY.toLowerCase()}/index.json`);
    if (id === 'arcering') await hatchPage(list, type);
    else if (id === 'leverancier') await supplierPage(list, type);
    else if (id === 'onderdelen') await overview(list, type);
    else if (id === 'vakgebied') await overview(list, undefined, SYSTEMS.some(([code]) => code === system) || system === 'all' ? system : '', placeOf(list, type, part));
    else if (id === 'systemen') await overview(list, undefined, SYSTEMS.some(([code]) => code === type) ? type : 'all');
    else if (id) await component(list, id, type, () => mine === visit);
    else await home(list);
  } catch (error) {
    console.error(error);
    app.replaceChildren(el('p', { class: 'notice problem' }, 'De bibliotheek kon niet worden geladen. Controleer je verbinding en laad de pagina opnieuw.'));
  }
}
window.addEventListener('hashchange', async (event) => {
  const before = new URL(event.oldURL).hash.split('/')[1];
  await route();
  if (window.location.hash.split('/')[1] !== before) { window.scrollTo(0, 0); app.focus({ preventScroll: true }); }
});
route();
