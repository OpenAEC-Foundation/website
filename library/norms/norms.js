// Formulas of standards and mechanics. Text from the file only reaches the page as text;
// the typeset formulas go through KaTeX, which escapes what it is given.
import { API, el, fail, loadTexts, sourcesOf } from '../texts.js';

const math = (tex) => {
  const span = el('span', { class: 'math' });
  try { window.katex.render(tex, span, { throwOnError: false, strict: 'ignore' }); } catch { span.textContent = tex; }
  return span;
};

function worked(formula) {
  const lines = formula.lines ?? [];
  const inputs = lines.filter((l) => l.kind === 'input');
  const steps = lines.filter((l) => l.kind !== 'input');
  if (!steps.length && !inputs.length) return el('pre', { class: 'code' }, formula.code);
  return el('div', { class: 'worked' },
    steps.length ? el('div', { class: 'steps' }, ...steps.map((l) => (l.kind === 'text'
      ? el('p', { class: 'step-text' }, l.text)
      : el('div', { class: 'step' },
        el('div', { class: 'step-formula' }, math(`\\displaystyle ${l.name} = ${l.expression}`)),
        el('div', { class: 'step-result' }, l.result ? `= ${l.result}` : ''),
        el('div', { class: 'step-note' }, l.note ?? ''))))) : null,
    inputs.length ? el('div', { class: 'inputs' },
      el('span', { class: 'inputs-label' }, 'Voorbeeld met'),
      ...inputs.map((l) => el('span', { class: 'input' }, math(l.name), ` = ${l.result}`))) : null);
}

function copyButton(code) {
  const button = el('button', { type: 'button', class: 'copy' }, 'Kopieer rekenfragment');
  button.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(code); button.textContent = 'Gekopieerd'; } catch { button.textContent = 'Kopiëren lukt niet; selecteer de tekst'; }
    setTimeout(() => { button.textContent = 'Kopieer rekenfragment'; }, 2000);
  });
  return button;
}

async function show() {
  const { file, document: doc } = await loadTexts('normen');
  const of = (attribute) => doc.data.filter((n) => n.attributes?.[attribute]).map((n) => n.attributes[attribute]);
  const groups = of('openaec::library::formulaGroup');
  const formulas = of('openaec::library::formula');
  const source = doc.data[0].attributes['openaec::library::provenance'];
  const count = (g) => formulas.filter((f) => f.group === g.id).length;
  const search = el('input', { type: 'search', autocomplete: 'off' });
  const list = el('div', {});
  const found = el('p', { class: 'found', role: 'status' });
  const words = new Map(formulas.map((f) => [f.id, [f.names.nl, f.names.en, f.reference ?? '', f.explanation?.nl ?? '', f.code].join(' ').toLowerCase()]));
  let group = groups.find((g) => `#${g.id}` === location.hash) ?? null;
  const tabs = el('nav', { class: 'norm-tabs', 'aria-label': 'Norm' });
  const draw = () => {
    const wanted = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    const hits = formulas.filter((f) => (wanted.length || !group || f.group === group.id) && wanted.every((w) => words.get(f.id).includes(w)));
    tabs.replaceChildren(
      ...[null, ...groups.filter((g) => count(g))].map((g) => {
        const button = el('button', { type: 'button', class: (g?.id ?? '') === (group?.id ?? '') && !wanted.length ? 'on' : '' }, g ? g.names.nl.replace(' — ', ' ') : 'Alles', el('small', {}, ` ${g ? count(g) : formulas.length}`));
        button.addEventListener('click', () => { group = g; search.value = ''; history.replaceState(null, '', g ? `#${g.id}` : location.pathname); draw(); });
        return button;
      }));
    found.textContent = hits.length ? `${hits.length} van ${formulas.length} formules` : 'Niets gevonden. Zoek op een ander woord, artikel of symbool.';
    list.replaceChildren(...groups.filter((g) => hits.some((f) => f.group === g.id)).map((g) => el('section', { class: 'text-section' },
      el('h2', {}, g.names.nl),
      ...hits.filter((f) => f.group === g.id).map((f) => el('article', { class: 'formula-card', id: f.id },
        el('header', {}, el('h3', {}, f.names.nl), f.reference ? el('span', { class: 'reference' }, f.reference) : null),
        f.explanation ? el('p', { class: 'explanation' }, f.explanation.nl) : null,
        worked(f),
        el('details', {}, el('summary', {}, 'Rekenfragment'), el('pre', { class: 'code' }, f.code), copyButton(f.code)))),
    )));
  };
  search.addEventListener('input', draw);
  document.getElementById('content').replaceChildren(
    el('p', { class: 'small' }, source.note, ' ', el('a', { href: API + file.url, download: 'formules.ifcx' }, 'Download als IFCX')),
    el('div', { class: 'search' }, el('label', {}, el('span', {}, 'Zoeken op naam, artikel of symbool'), search)),
    tabs,
    found,
    list,
    el('section', { class: 'text-section' }, el('h2', {}, 'Bronnen'), sourcesOf(source.sources)),
  );
  draw();
}
const ready = () => (window.katex ? show().catch(fail) : setTimeout(ready, 50));
ready();
