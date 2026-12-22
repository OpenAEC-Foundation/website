// Specification paragraphs. Text from the file only reaches the page as text.
import { API, el, fail, loadTexts, sourcesOf } from '../texts.js';
import { tr } from '../i18n.js';

const LINES = [['description', 'Omschrijving'], ['materials', 'Materialen'], ['execution', 'Uitvoering'], ['delivery', 'Oplevering']];
const LINE_NAMES = Object.fromEntries(LINES);

/** A text with its fields shown: {veld} becomes the label of the field, {gegeven:x} and {feit:x} their name. */
function filled(text, fields) {
  const labels = new Map(fields.map((f) => [f.id, f.label]));
  return tr(text).split(/(\{[^}]+\})/).filter(Boolean).map((part) => {
    const [, name] = /^\{(.+)\}$/.exec(part) ?? [];
    if (!name) return part;
    return el('mark', {}, labels.get(name) ?? tr(name.replace(/^(gegeven|feit):/, '').replaceAll('_', ' ')));
  });
}

async function show() {
  const { file, document: doc } = await loadTexts('bestek');
  const of = (attribute) => doc.data.filter((n) => n.attributes?.[attribute]).map((n) => n.attributes[attribute]);
  const sections = of('openaec::library::clauseSection');
  const clauses = of('openaec::library::clause');
  const provisions = of('openaec::library::provision');
  const source = doc.data[0].attributes['openaec::library::provenance'];
  const search = el('input', { type: 'search', autocomplete: 'off' });
  const list = el('div', {});
  const found = el('p', { class: 'found', role: 'status' });
  const words = (c) => [c.title, c.description, c.materials, c.execution, c.delivery, ...c.tags, ...c.ifc].flatMap((t) => [t, tr(t)]).join(' ').toLowerCase();
  const draw = () => {
    const wanted = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    const hits = clauses.filter((c) => wanted.every((w) => words(c).includes(w)));
    found.textContent = tr(hits.length ? `${hits.length} van ${clauses.length} paragrafen` : 'Niets gevonden. Zoek op een ander woord, bouwdeel of IFC-type.');
    list.replaceChildren(...sections.filter((s) => hits.some((c) => c.section === s.id)).map((s, index) => el('section', { class: 'text-section', id: s.id },
      el('h2', {}, `${String(sections.indexOf(s)).padStart(2, '0')} ${tr(s.title)}`),
      el('p', { class: 'small' }, ...filled(s.introduction, [])),
      ...hits.filter((c) => c.section === s.id).map((c) => el('article', { class: 'text-card' },
        el('h3', {}, c.title),
        el('dl', { class: 'clause' }, ...LINES.flatMap(([key, label]) => [el('dt', {}, label), el('dd', {}, ...filled(c[key], c.fields))])),
        c.fields.length ? el('details', {}, el('summary', {}, `${c.fields.length} ${c.fields.length === 1 ? 'invulveld' : 'invulvelden'}`),
          el('ul', {}, ...c.fields.map((f) => el('li', {}, el('strong', {}, f.label), f.unit ? ` [${f.unit}]` : '', f.options ? `: ${f.options.map(tr).join(', ')}` : '', f.required ? ' (verplicht)' : '')))) : null,
        el('p', { class: 'facts' }, ...c.ifc.map((code) => el('span', {}, code)))))),
    ));
  };
  search.addEventListener('input', draw);
  document.getElementById('content').replaceChildren(
    el('p', { class: 'small' }, source.note, ' ', el('a', { href: API + file.url, download: 'bestek.ifcx' }, 'Download als IFCX')),
    el('div', { class: 'search' }, el('label', {}, el('span', {}, 'Zoeken in de paragrafen'), search)),
    found,
    list,
    el('section', { class: 'text-section' }, el('h2', {}, 'Aanvullende bepalingen'), el('p', { class: 'small' }, 'Standaardzinnen die je per paragraaf aanzet. Ze komen achter de regel die erbij staat.'),
      el('dl', { class: 'clause provisions' }, ...provisions.flatMap((p) => [el('dt', {}, p.title, el('small', {}, ` ${LINE_NAMES[p.line]}`)), el('dd', {}, ...filled(p.text, p.fields))]))),
    el('section', { class: 'text-section' }, el('h2', {}, 'Bronnen'), sourcesOf(source.sources)),
  );
  draw();
}
show().catch(fail);
