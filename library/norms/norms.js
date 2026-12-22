// Formulas of standards and mechanics. Text from the file only reaches the page as text;
// the typeset formulas go through KaTeX, which escapes what it is given.
import { API, el, fail, loadTexts, sourcesOf } from '../texts.js';
import { named, tr } from '../i18n.js';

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
    try { await navigator.clipboard.writeText(code); button.textContent = tr('Gekopieerd'); } catch { button.textContent = tr('Kopiëren lukt niet; selecteer de tekst'); }
    setTimeout(() => { button.textContent = tr('Kopieer rekenfragment'); }, 2000);
  });
  return button;
}

const editionText = (edition) => (edition ? `${edition.year}${edition.changes.map((c) => ` + ${c.code}:${c.year}`).join('')}` : '');

/** The nodes around a formula: the standard and clause it comes from, the formulas that feed it and those it feeds. */
function nodes(formula, graph, go) {
  const node = (kind, label, detail, action) => {
    const box = el(action ? 'button' : 'div', { class: `node node-${kind}`, ...(action ? { type: 'button' } : {}) }, el('span', { class: 'node-kind' }, { standard: 'Norm', clause: 'Artikel', from: 'Komt uit', this: 'Deze formule', to: 'Gaat naar' }[kind]), el('strong', {}, label), detail ? el('span', { class: 'node-detail' }, detail) : null);
    if (action) box.addEventListener('click', action);
    return box;
  };
  const standard = formula.source ? graph.standards.get(formula.source.standard) : null;
  const clause = formula.source ? graph.clauses.get(formula.source.clause) : null;
  const from = (formula.uses ?? []).map((u) => ({ symbol: u.symbol, formula: graph.byPath.get(u.formula) })).filter((u) => u.formula);
  const to = graph.usedBy.get(formula.id) ?? [];
  if (!standard && !from.length && !to.length) return null;
  const column = (...children) => el('div', { class: 'node-column' }, ...children.filter(Boolean));
  // One node per formula, with every quantity it gives or takes.
  const merged = (list) => [...list.reduce((map, u) => map.set(u.formula.id, { formula: u.formula, symbol: [...new Set([...(map.get(u.formula.id)?.symbol.split(', ') ?? []), u.symbol.replaceAll('_', ' ')])].join(', ') }), new Map()).values()];
  const many = (all, kind) => { const list = merged(all); return [
    ...list.slice(0, 4).map((u) => node(kind, named(u.formula.names), u.symbol, () => go.formula(u.formula))),
    list.length > 4 ? el('span', { class: 'node-more' }, `en ${list.length - 4} meer`) : null,
  ]; };
  return el('div', { class: 'nodes', role: 'group', 'aria-label': 'Herkomst en samenhang' },
    standard ? column(
      node('standard', standard.id, formula.source.edition ? `uitgave ${editionText(formula.source.edition)}` : 'uitgave niet vastgelegd', () => go.search(standard.id)),
      clause?.clause ? node('clause', clause.clause, `${clause.count} ${clause.count === 1 ? 'formule' : 'formules'}`, () => go.search(`${standard.id} ${clause.clause}`)) : null) : null,
    from.length ? column(...many(from, 'from')) : null,
    column(node('this', named(formula.names), formula.reference?.replace(/^NEN(-EN)? [\d-]+ /, '') ?? '')),
    to.length ? column(...many(to, 'to')) : null);
}

async function show() {
  const { file, document: doc } = await loadTexts('normen');
  const of = (attribute) => doc.data.filter((n) => n.attributes?.[attribute]).map((n) => n.attributes[attribute]);
  const groups = of('openaec::library::formulaGroup');
  const formulas = of('openaec::library::formula');
  const nodeOf = (attribute) => doc.data.filter((n) => n.attributes?.[attribute]);
  const graph = {
    byPath: new Map(nodeOf('openaec::library::formula').map((n) => [n.path, n.attributes['openaec::library::formula']])),
    standards: new Map(nodeOf('openaec::library::standard').map((n) => [n.path, n.attributes['openaec::library::standard']])),
    clauses: new Map(nodeOf('openaec::library::standardClause').map((n) => [n.path, { ...n.attributes['openaec::library::standardClause'], count: Object.keys(n.children ?? {}).length }])),
    usedBy: new Map(),
  };
  for (const f of formulas) for (const u of f.uses ?? []) {
    const giver = graph.byPath.get(u.formula);
    if (giver) graph.usedBy.set(giver.id, [...(graph.usedBy.get(giver.id) ?? []), { symbol: u.symbol, formula: f }]);
  }
  const source = doc.data[0].attributes['openaec::library::provenance'];
  const count = (g) => formulas.filter((f) => f.group === g.id).length;
  const search = el('input', { type: 'search', autocomplete: 'off' });
  const list = el('div', {});
  const found = el('p', { class: 'found', role: 'status' });
  const words = new Map(formulas.map((f) => [f.id, [f.names.nl, f.names.en, f.reference ?? '', f.explanation?.nl ?? '', f.explanation?.en ?? '', f.code].join(' ').toLowerCase()]));
  const asked = formulas.find((f) => `#${f.id}` === location.hash);
  let group = groups.find((g) => `#${g.id}` === location.hash || g.id === asked?.group) ?? null;
  const tabs = el('nav', { class: 'norm-tabs', 'aria-label': 'Norm' });
  let draw = () => {};
  const go = {
    search: (text) => { search.value = text; draw(); search.scrollIntoView({ block: 'start' }); },
    formula: (f) => { search.value = ''; group = groups.find((g) => g.id === f.group) ?? null; history.replaceState(null, '', `#${f.id}`); draw(); document.getElementById(f.id)?.scrollIntoView({ block: 'start' }); document.getElementById(f.id)?.focus(); },
  };
  draw = () => {
    const wanted = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    const hits = formulas.filter((f) => (wanted.length || !group || f.group === group.id) && wanted.every((w) => words.get(f.id).includes(w)));
    tabs.replaceChildren(
      ...[null, ...groups.filter((g) => count(g))].map((g) => {
        const button = el('button', { type: 'button', class: (g?.id ?? '') === (group?.id ?? '') && !wanted.length ? 'on' : '' }, g ? named(g.names).replace(' — ', ' ') : 'Alles', el('small', {}, ` ${g ? count(g) : formulas.length}`));
        button.addEventListener('click', () => { group = g; search.value = ''; history.replaceState(null, '', g ? `#${g.id}` : location.pathname); draw(); });
        return button;
      }));
    found.textContent = tr(hits.length ? `${hits.length} van ${formulas.length} formules` : 'Niets gevonden. Zoek op een ander woord, artikel of symbool.');
    list.replaceChildren(...groups.filter((g) => hits.some((f) => f.group === g.id)).map((g) => el('section', { class: 'text-section' },
      el('h2', {}, named(g.names)),
      ...hits.filter((f) => f.group === g.id).map((f) => el('article', { class: 'formula-card', id: f.id, tabindex: '-1' },
        el('header', {}, el('h3', {}, named(f.names)), f.reference ? el('span', { class: 'reference' }, f.reference) : null),
        f.explanation ? el('p', { class: 'explanation' }, named(f.explanation)) : null,
        worked(f),
        nodes(f, graph, go),
        el('details', {}, el('summary', {}, 'Rekenfragment'), el('pre', { class: 'code' }, f.code), copyButton(f.code)))),
    )));
  };
  search.addEventListener('input', draw);
  document.getElementById('content').replaceChildren(
    el('p', { class: 'small' }, source.note, ' ', el('a', { href: API + file.url, download: 'formules.ifcx' }, 'Download als IFCX')),
    el('div', { class: 'search' }, el('label', {}, el('span', {}, 'Zoeken op naam, artikel of symbool'), search)),
    tabs,
    el('details', { class: 'standards' }, el('summary', {}, `Normen waar de formules naar verwijzen (${graph.standards.size})`),
      el('ul', {}, ...[...graph.standards.values()].map((s) => {
        const button = el('button', { type: 'button', class: 'linklike' }, s.id);
        button.addEventListener('click', () => go.search(s.id));
        return el('li', {}, button, s.names ? ` ${named(s.names)}` : '', el('span', { class: 'node-detail' }, s.edition ? ` · uitgave ${editionText(s.edition)}` : ' · uitgave niet vastgelegd'));
      }))),
    found,
    list,
    el('section', { class: 'text-section' }, el('h2', {}, 'Bronnen'), sourcesOf(source.sources)),
  );
  draw();
  if (asked) document.getElementById(asked.id)?.scrollIntoView({ block: 'start' });
}
const ready = () => (window.katex ? show().catch(fail) : setTimeout(ready, 50));
ready();
