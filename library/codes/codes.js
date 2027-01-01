// The codes in the library: the objects of NLCS, and the classes of RAW, IMBOR, Rijkswaterstaat, NL-SfB, STABU, ETIM and IFC that the
// components use, each with those components. Text from the files only reaches the page as text.
import { readPacked } from '../packed.js';
import { API, el, link } from '../texts.js';
import { learn, locale, named } from '../i18n.js';
import { baseOf } from '../forms.js';

const LIMIT = 300;
const amount = (n) => new Intl.NumberFormat(locale).format(n);
const json = async (address) => { const response = await fetch(address); if (!response.ok) throw new Error(String(response.status)); return response.json(); };
const NS = 'http://www.w3.org/2000/svg';

/** A line in the colour and the width of the object; white shows as grey on this page. */
function sample({ colour, lineweight, linetype }) {
  if (!colour || !lineweight) return '';
  const picture = document.createElementNS(NS, 'svg');
  picture.setAttribute('viewBox', '0 0 56 12');
  picture.setAttribute('class', 'line-sample');
  picture.setAttribute('aria-hidden', 'true');
  const line = document.createElementNS(NS, 'line');
  const pale = [1, 3, 5].every((i) => parseInt(colour.slice(i, i + 2), 16) > 225);
  for (const [key, value] of Object.entries({ x1: 2, x2: 54, y1: 6, y2: 6, stroke: pale ? '#9A9AA2' : colour, 'stroke-width': Math.max(1.5, lineweight * 6), ...(linetype === 'CONTINUOUS' ? {} : { 'stroke-dasharray': '9 5' }) })) line.setAttribute(key, value);
  picture.append(line);
  return picture;
}

async function show() {
  const list = await readPacked(`${API}nl/index.json`);
  const files = await Promise.all((list.codeLists ?? []).map(async (file) => ({ file, codes: learn(await json(API + file.url)).data[0].attributes['openaec::library::codelist'] })));
  const [nlcs] = files;
  // Every use of a code: by a whole component, or by some of its sizes.
  const uses = new Map();
  const note = (system, code, family, type) => {
    const key = `${system}|${code}`;
    const found = uses.get(key) ?? new Map();
    const row = found.get(family.id) ?? { family, types: [] };
    if (type) row.types.push(type);
    uses.set(key, found.set(family.id, row));
  };
  const uris = new Map();
  const chapters = new Map();
  for (const f of list.families) {
    for (const c of f.classification) if (c.code) { note(c.system, c.code, f); if (c.uri) uris.set(`${c.system}|${c.code}`, c.uri); if (['STABU2', 'RAW 2020'].includes(c.system)) chapters.set(`${c.system}|${c.code}`, c.reason); }
    for (const t of f.types) for (const c of t.classification ?? []) note(c.system, c.code, f, t);
  }
  // A section and the beam and column made of it stand here once.
  const together = (rows) => rows.filter((r, i) => { const base = baseOf(list, r.family) || r.family; return rows.findIndex((o) => (baseOf(list, o.family) || o.family) === base) === i; });
  const used = (system, code) => el('span', { class: 'uses' }, ...together([...(uses.get(`${system}|${code}`)?.values() ?? [])]).flatMap(({ family, types }, i) => [i ? '; ' : null,
    el('a', { href: `../#/${family.id}${types.length && types.length < family.types.length ? `/${types[0].id}` : ''}` }, named((baseOf(list, family) || family).names))]));
  const systems = [
    ...(nlcs ? [{ id: 'nlcs', name: 'NLCS', about: 'Objecten van de Nederlandse CAD Standaard, met kleur, lijndikte en lijntype voor nieuw werk.', groups: nlcs.codes.groups,
      rows: nlcs.codes.codes.map((c) => ({ ...c, system: nlcs.codes.system })) }] : []),
    ...[['raw', 'RAW', 'RAW 2020', 'De hoofdstukken van een RAW-bestek voor grond-, weg- en waterbouw, in eigen woorden. De volledige tekst is van CROW.', ['Over RAW, bij CROW', 'https://www.crow.nl/raw']],
      ['imbor', 'IMBOR', 'IMBOR 2025', 'De objecten van IMBOR, de standaard voor beheer van de openbare ruimte. Een code opent de definitie bij CROW.', ['Bron: IMBOR 2025 van CROW, CC BY-ND 4.0', 'https://github.com/Stichting-CROW/imbor']],
      ['rws', 'Rijkswaterstaat', 'RWS OTL', 'De objecten van de objecttypenbibliotheek (OTL) van Rijkswaterstaat. Een code opent de definitie.', ['Bron: OTL van Rijkswaterstaat, CC BY 4.0', 'https://github.com/rws-nl/rws-otl']],
      ['sfb', 'NL-SfB', 'NL-SfB 2005', 'De elementcodes die onderdelen in deze bibliotheek gebruiken.'], ['stabu', 'STABU', 'STABU2', 'De hoofdstukken van een STABU-bestek. STABU deelt in naar soort werk en NL-SfB naar deel van het gebouw, dus de nummers van de twee hebben niets met elkaar te maken.', ['Over STABU, bij Ketenstandaard', 'https://ketenstandaard.nl/stabu-facts/wat-is-de-stabu2-besteksystematiek/']],
      ['etim', 'ETIM', 'ETIM 10.1', 'De productklassen van ETIM voor installatiedelen en bevestigingsmiddelen.', ['Bron: ETIM International, ODC-By', 'https://www.etim-international.com/']],
      ['ifc', 'IFC', 'IFC 4.3', 'De IFC-klassen die onderdelen in deze bibliotheek gebruiken.']].map(([id, name, system, about, source]) => ({ id, name, about, source,
      rows: [...uses.keys()].filter((k) => k.startsWith(`${system}|`)).map((k) => ({ system, code: k.slice(system.length + 1) })).sort((a, b) => a.code.localeCompare(b.code, 'nl', { numeric: true })) })),
  ];

  let system = systems.find((s) => s.id === window.location.hash.slice(1)) ?? systems[0];
  const search = el('input', { type: 'search', autocomplete: 'off', placeholder: 'bijvoorbeeld trottoirband of damwand' });
  const group = el('select', {});
  const only = el('input', { type: 'checkbox' });
  const picked = el('label', {}, el('span', {}, 'Hoofdgroep'), group);
  const about = el('p', { class: 'small' });
  const found = el('p', { class: 'found', role: 'status' });
  const table = el('div', { class: 'scroll' });
  const tabs = el('div', { class: 'kinds', role: 'group', 'aria-label': 'Codering' }, ...systems.map((s) => el('button', { type: 'button', 'data-id': s.id, onclick: () => { history.replaceState(null, '', `#${s.id}`); choose(s); } }, s.name)));
  function rows() {
    const words = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    const matches = system.rows.filter((r) => words.every((w) => r.code.toLowerCase().includes(w)) && (!group.value || !system.groups || r.group === group.value) && (!only.checked || uses.has(`${r.system}|${r.code}`)));
    const wide = system.id === 'nlcs';
    found.textContent = `${amount(matches.length)} codes${matches.length > LIMIT ? `, de eerste ${LIMIT} staan hieronder` : ''}`;
    if (document.documentElement.lang !== 'nl') found.textContent = `${amount(matches.length)} codes${matches.length > LIMIT ? `, the first ${LIMIT} are below` : ''}`;
    table.replaceChildren(el('table', {},
      el('thead', {}, el('tr', {}, ...['Code', ...(wide ? ['Lijn'] : []), 'Onderdelen'].map((h) => el('th', { scope: 'col' }, h)))),
      el('tbody', {}, ...matches.slice(0, LIMIT).map((r) => el('tr', {}, el('th', { scope: 'row', translate: 'no' }, link(wide ? undefined : uris.get(`${r.system}|${r.code}`), r.code), chapters.has(`${r.system}|${r.code}`) ? el('small', { class: 'usual', translate: 'yes' }, chapters.get(`${r.system}|${r.code}`)) : null),
        ...(wide ? [el('td', { class: 'pen' }, sample(r), r.lineweight ? `${new Intl.NumberFormat(locale).format(r.lineweight)} mm` : '')] : []), el('td', {}, used(r.system, r.code)))))));
  }
  function choose(next) {
    system = next;
    for (const button of tabs.children) button.setAttribute('aria-pressed', String(button.dataset.id === system.id));
    about.replaceChildren(...[el('span', {}, system.about)], ...(system.id === 'nlcs' ? [' ', el('a', { href: API + nlcs.file.url, download: 'nlcs.ifcx' }, 'Download als IFCX'), ' ', el('a', { href: nlcs.codes.uri }, 'Bron: NLCS 5.02 van DigiGO, CC BY 4.0')] : []), ...(system.source ? [' ', el('a', { href: system.source[1] }, system.source[0])] : []));
    picked.hidden = !system.groups;
    group.replaceChildren(el('option', { value: '' }, 'Alle'), ...(system.groups ?? []).filter((g) => system.rows.some((r) => r.group === g.code)).map((g) => el('option', { value: g.code }, `${g.code} ${g.name}`)));
    // Only what the library has, at first: the whole list is long.
    only.checked = system.id === 'nlcs';
    rows();
  }
  for (const input of [search, group, only]) input.addEventListener('input', rows);
  document.getElementById('content').replaceChildren(tabs, about,
    el('form', { class: 'code-search', onsubmit: (event) => event.preventDefault() }, el('label', {}, el('span', {}, 'Zoek een code'), search), picked, el('label', { class: 'tick' }, only, el('span', {}, 'Alleen codes met onderdelen'))),
    found, table);
  choose(system);
}
show().catch((error) => document.getElementById('content').replaceChildren(el('p', { class: 'notice problem' }, `De codes kunnen niet geladen worden (${error.message}).`)));
