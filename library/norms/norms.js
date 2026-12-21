// Formulas of standards and mechanics. Text from the file only reaches the page as text.
import { API, el, fail, loadTexts, sourcesOf } from '../texts.js';

async function show() {
  const { file, document: doc } = await loadTexts('normen');
  const of = (attribute) => doc.data.filter((n) => n.attributes?.[attribute]).map((n) => n.attributes[attribute]);
  const groups = of('openaec::library::formulaGroup');
  const formulas = of('openaec::library::formula');
  const source = doc.data[0].attributes['openaec::library::provenance'];
  const search = el('input', { type: 'search', autocomplete: 'off' });
  const list = el('div', {});
  const found = el('p', { class: 'found', role: 'status' });
  const words = (f) => [f.names.nl, f.names.en, f.reference ?? '', f.explanation?.nl ?? '', f.code].join(' ').toLowerCase();
  const draw = () => {
    const wanted = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    const hits = formulas.filter((f) => wanted.every((w) => words(f).includes(w)));
    found.textContent = hits.length ? `${hits.length} van ${formulas.length} formules` : 'Niets gevonden. Zoek op een ander woord, artikel of symbool.';
    list.replaceChildren(...groups.filter((g) => hits.some((f) => f.group === g.id)).map((g) => el('section', { class: 'text-section', id: g.id },
      el('h2', {}, g.names.nl, el('small', {}, ` ${hits.filter((f) => f.group === g.id).length}`)),
      ...hits.filter((f) => f.group === g.id).map((f) => el('article', { class: 'text-card formula', id: f.id },
        el('h3', {}, f.names.nl),
        f.reference ? el('p', { class: 'facts' }, el('span', {}, f.reference)) : null,
        f.explanation ? el('p', {}, f.explanation.nl) : null,
        el('details', {}, el('summary', {}, 'Rekenfragment'), el('pre', { class: 'code' }, f.code)))),
    )));
  };
  search.addEventListener('input', draw);
  document.getElementById('content').replaceChildren(
    el('p', { class: 'small' }, source.note, ' ', el('a', { href: API + file.url, download: 'formules.ifcx' }, 'Download als IFCX')),
    el('p', { class: 'facts' }, ...groups.map((g) => el('a', { href: `#${g.id}` }, g.names.nl))),
    el('div', { class: 'search' }, el('label', {}, el('span', {}, 'Zoeken op naam, artikel of symbool'), search)),
    found,
    list,
    el('section', { class: 'text-section' }, el('h2', {}, 'Bronnen'), sourcesOf(source.sources)),
  );
  draw();
}
show().catch(fail);
