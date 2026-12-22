// Execution techniques. Text from the file only reaches the page as text.
import { API, el, fail, loadTexts, sourcesOf } from '../texts.js';
import { named } from '../i18n.js';

async function show() {
  const { list, file, document: doc } = await loadTexts('uitvoering');
  const techniques = doc.data.filter((n) => n.attributes?.['openaec::library::technique']).map((n) => n.attributes['openaec::library::technique']);
  const families = new Map(list.families.map((f) => [f.id, f]));
  const wanted = window.location.hash.slice(1);
  document.getElementById('content').replaceChildren(
    el('p', { class: 'small' }, `${techniques.length} technieken. `, el('a', { href: API + file.url, download: 'technieken.ifcx' }, 'Download als IFCX')),
    ...techniques.map((t) => el('article', { class: 'text-card', id: t.id },
      el('h2', {}, t.title),
      el('p', { class: 'lead' }, t.summary),
      t.options.length ? el('section', {}, el('h3', {}, 'Methoden'), el('dl', { class: 'options' }, ...t.options.flatMap((o) => [el('dt', {}, o.name), el('dd', {}, o.text)]))) : null,
      el('section', {}, el('h3', {}, 'Werkwijze'), el('ol', { class: 'steps' }, ...t.steps.map((s) => el('li', {}, el('strong', {}, s.title), el('p', {}, s.text))))),
      el('section', {}, el('h3', {}, 'Let op'), el('ul', {}, ...t.attention.map((a) => el('li', {}, a)))),
      el('section', {}, el('h3', {}, 'Hoort bij'), el('p', { class: 'facts' },
        ...t.families.filter((id) => families.has(id)).map((id) => el('a', { href: `../#/${id}` }, named(families.get(id).names))), ...t.ifc.map((c) => el('span', {}, c)))),
      el('section', {}, el('h3', {}, 'Bronnen'), sourcesOf(t.sources)))),
  );
  if (wanted) document.getElementById(wanted)?.scrollIntoView();
}
show().catch(fail);
