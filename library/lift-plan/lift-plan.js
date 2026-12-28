// Page that draws a lift plan from above, true to scale, with a crane of the library.
import { readPacked } from '../packed.js';
import { API, el, fail } from '../texts.js';
import { learn, locale, named, tr } from '../i18n.js';
import { readFamily, resolve } from '../core/engine.js';
import { viewOf } from '../core/views.js';
import { checksOf, feetOf, fits, hanging, lengthFor, marksOf, planDocument, stance, tailOf } from '../core/lift-plan.js';

const KEY = 'openaec-lift-plan';
const PAPERS = { A4: [297, 210], A3: [420, 297], A2: [594, 420], A1: [841, 594] };
const SCALES = [100, 200, 250, 500, 1000];
const NS = 'http://www.w3.org/2000/svg';
const number = (value, digits = 1) => new Intl.NumberFormat(locale, { minimumFractionDigits: digits, maximumFractionDigits: digits }).format(value);
const json = async (address) => { const response = await fetch(address); if (!response.ok) throw new Error(String(response.status)); return response.json(); };
const make = (name, attributes = {}, text) => { const e = document.createElementNS(NS, name); for (const [k, v] of Object.entries(attributes)) e.setAttribute(k, v); if (text !== undefined) e.textContent = text; return e; };
// Written as a style, as the stylesheet of the library has its own text for drawings.
const letters = (x, y, text, { size, align = 'start', colour = '#2A2A32', weight = 400, halo = false, middle = false }) => make('text', { x: x.toFixed(2), y: y.toFixed(2), style: `font: ${weight} ${size}px Inter, Arial, sans-serif; text-anchor: ${align}; fill: ${colour}; dominant-baseline: ${middle ? 'central' : 'auto'};${halo ? ' paint-order: stroke; stroke: #FFF; stroke-width: 0.9px;' : ' stroke: none;'}` }, text);
const rgb = (c) => `rgb(${c.join(',')})`;
const START = {
  title: '', crane_id: 'nl-telescoopkraan-60t', length: null, crane: { x: 0, y: -4 }, turn: 0, show: 'place', around: false,
  load: 2.5, gear: 0.6, wide: 3, deep: 1.2, loadTurn: 0, pick: { x: -14, y: -4 }, place: { x: 6, y: 13 },
  areas: [{ id: 'g1', kind: 'building', name: 'Nieuwbouw', x: 8, y: 16, wide: 24, deep: 12, high: 6, turn: 0 }, { id: 'g2', kind: 'road', name: 'Bouwweg', x: 0, y: -4, wide: 64, deep: 6, high: 0, turn: 0 }],
  paper: 'A3', scale: 200, middle: { x: 0, y: -1 },
};

async function show() {
  const list = await readPacked(`${API}nl/index.json`);
  const cranes = list.families.filter((f) => f.category === 'site' && /kraan/.test(f.id));
  const families = new Map();
  const familyOf = async (id) => {
    if (!families.has(id)) families.set(id, json(`${API}${cranes.find((c) => c.id === id).files.family.url}`).then((d) => readFamily(learn(d))));
    return families.get(id);
  };
  const saved = () => { try { return JSON.parse(localStorage.getItem(KEY)); } catch { return null; } };
  const plan = { ...structuredClone(START), title: tr('Hijsplan'), ...read(saved()) };
  const wanted = window.location.hash.slice(2);
  if (cranes.some((c) => c.id === wanted)) { plan.crane_id = wanted; plan.length = null; }
  if (!cranes.some((c) => c.id === plan.crane_id)) plan.crane_id = cranes[0].id;
  let family; let chart; let drawn = null; let drawnFor = ''; let state; let zoom = 1; let waiting; let ground = null; let marks = [];

  /** Takes over only what a saved plan should hold, so that a broken file does no harm. */
  function read(from) {
    if (!from || typeof from !== 'object') return {};
    const at = (p) => p && Number.isFinite(p.x) && Number.isFinite(p.y);
    const made = {};
    for (const [key, value] of Object.entries(START)) {
      const given = from[key];
      if (key === 'areas') { if (Array.isArray(given)) made.areas = given.filter((a) => at(a) && [a.wide, a.deep, a.high, a.turn].every(Number.isFinite)).slice(0, 60).map((a, i) => ({ id: `g${i + 1}`, kind: ['building', 'road', 'forbidden'].includes(a.kind) ? a.kind : 'building', name: String(a.name ?? '').slice(0, 60), x: a.x, y: a.y, wide: Math.max(0.1, a.wide), deep: Math.max(0.1, a.deep), high: a.high, turn: a.turn })); }
      else if (key === 'length') { if (Number.isFinite(given)) made.length = given; }
      else if (key === 'paper') { if (Object.hasOwn(PAPERS, given)) made.paper = given; }
      else if (key === 'scale') { if (SCALES.includes(given)) made.scale = given; }
      else if (key === 'show') { if (['pick', 'place'].includes(given)) made.show = given; }
      else if (value && typeof value === 'object') { if (at(given)) made[key] = { x: given.x, y: given.y }; }
      else if (typeof given === typeof value && (typeof given !== 'number' || Number.isFinite(given))) made[key] = typeof given === 'string' ? given.slice(0, 80) : given;
    }
    return made;
  }
  const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(plan)); } catch { /* Private window: the plan lasts as long as the page. */ } };

  // --- The sheet ---
  const stage = el('div', { class: 'lift-stage' });
  const checks = el('ul', { class: 'lift-checks', 'aria-live': 'polite' });
  const sheetSize = () => PAPERS[plan.paper];
  const mm = () => 1000 / plan.scale;
  const toPaper = (p) => { const [w, h] = sheetSize(); return [w / 2 + (p.x - plan.middle.x) * mm(), h / 2 - (p.y - plan.middle.y) * mm()]; };
  const things = { crane: () => plan.crane, pick: () => plan.pick, place: () => plan.place };
  const thing = (id) => things[id]?.() ?? plan.areas.find((a) => a.id === id);
  const labels = () => ({ crane: tr('Kraan'), pick: tr('Plek om op te pakken'), place: tr('Plek om neer te zetten') });

  function paint() {
    const [w, h] = sheetSize();
    const svg = make('svg', { xmlns: NS, viewBox: `0 0 ${w} ${h}`, width: `${w}mm`, height: `${h}mm`, 'font-family': 'Inter, Arial, sans-serif', role: 'group', 'aria-label': tr('Hijsplan in bovenaanzicht') });
    svg.style.width = `${zoom * 100}%`; svg.style.height = 'auto'; svg.style.setProperty('--paper', `${w}mm`);
    svg.append(make('rect', { width: w, height: h, fill: '#FFF' }));
    if (ground) { const [x, y] = toPaper({ x: ground.x - ground.wide / 2, y: ground.y + (ground.wide * ground.ratio) / 2 }); svg.append(make('image', { href: ground.url, x, y, width: ground.wide * mm(), height: ground.wide * ground.ratio * mm(), opacity: '0.6', preserveAspectRatio: 'none' })); }
    const clip = make('clipPath', { id: 'sheet' }); clip.append(make('rect', { x: 8, y: 8, width: w - 16, height: h - 16 })); svg.append(clip);
    const body = make('g', { 'clip-path': 'url(#sheet)', 'stroke-linejoin': 'round' }); svg.append(body);
    // A grid of five metres, so that places can be read off.
    const step = plan.scale >= 500 ? 20 : plan.scale >= 200 ? 10 : 5;
    const half = [w / 2 / mm(), h / 2 / mm()];
    let d = '';
    for (let x = Math.ceil((plan.middle.x - half[0]) / step) * step; x < plan.middle.x + half[0]; x += step) d += `M${toPaper({ x, y: 0 })[0]},0V${h}`;
    for (let y = Math.ceil((plan.middle.y - half[1]) / step) * step; y < plan.middle.y + half[1]; y += step) d += `M0,${toPaper({ x: 0, y })[1]}H${w}`;
    body.append(make('path', { d, stroke: '#E4E0DA', 'stroke-width': 0.12, fill: 'none' }));
    const groups = new Map();
    const into = (mark) => {
      if (!mark.id) return body;
      if (!groups.has(mark.id)) {
        const item = thing(mark.id);
        const g = make('g', { 'data-id': mark.id, tabindex: '0', role: 'button', 'aria-label': `${labels()[mark.id] ?? item.name}. ${tr('Sleep, of verplaats met de pijltjestoetsen.')}` });
        groups.set(mark.id, g); body.append(g);
      }
      return groups.get(mark.id);
    };
    const pathOf = (points, close) => `M${points.map((p) => toPaper(p).map((v) => v.toFixed(2)).join(',')).join('L')}${close ? 'Z' : ''}`;
    const lines = new Map(); // thin lines of one kind in one path: a crane has a thousand
    for (const m of marks) {
      const stroke = { stroke: rgb(m.colour), 'stroke-width': m.width, ...(m.dash ? { 'stroke-dasharray': m.dash.join(' ') } : {}) };
      if (m.kind === 'areas') into(m).append(make('path', { d: m.loops.map((l) => pathOf(l, true)).join(''), fill: rgb(m.fill), stroke: rgb(m.fill), 'stroke-width': 0.05 }));
      else if (m.kind === 'area') into(m).append(make('path', { d: pathOf(m.points, true), fill: rgb(m.fill), ...stroke }));
      else if (m.kind === 'circle') { const [cx, cy] = toPaper(m.at); body.append(make('circle', { cx, cy, r: m.radius * mm(), fill: m.fill ? rgb(m.fill) : 'none', 'fill-opacity': m.tint ?? 0, ...stroke })); }
      else if (m.kind === 'line' && m.id) { const key = `${m.id}`; if (!lines.has(key)) { const p = make('path', { fill: 'none', ...stroke }); lines.set(key, [p, []]); into(m).append(p); } lines.get(key)[1].push(pathOf(m.points)); }
      else if (m.kind === 'line') body.append(make('path', { d: pathOf(m.points), fill: 'none', ...stroke }));
      else if (m.kind === 'text') { const [x, y] = toPaper(m.at); into(m).append(letters(x, y, m.text, { size: m.height, align: m.align, colour: rgb(m.colour), weight: m.bold ? 600 : 400, halo: true, middle: m.middle })); }
    }
    for (const [p, all] of lines.values()) p.setAttribute('d', all.join(''));
    // A grip round each thing that moves, large enough for a finger.
    for (const [id, g] of groups) { const [cx, cy] = toPaper(thing(id)); g.prepend(make('circle', { class: 'grip', cx, cy, r: id === 'crane' ? 7 : 6, fill: 'transparent', stroke: 'none' })); }
    svg.append(...frame(w, h));
    const focused = stage.querySelector('[data-id]:focus')?.dataset.id;
    stage.replaceChildren(svg);
    if (focused) stage.querySelector(`[data-id="${focused}"]`)?.focus({ preventScroll: true });
  }
  /** The frame with the scale bar and the title block. */
  function frame(w, h) {
    const line = { stroke: '#2A2A32', 'stroke-width': 0.5, fill: 'none' };
    const [bw, bh] = [Math.min(150, w * 0.5), 34];
    const [x, y] = [w - 8 - bw, h - 8 - bh];
    const write = (tx, ty, text, size = 2.8, weight = 400) => letters(tx, ty, text, { size, weight });
    const rows = [[tr('Kraan'), named(cranes.find((c) => c.id === plan.crane_id).names)], ...(chart.lengthParameter ? [[tr('Gieklengte'), `${number(plan.length)} m`]] : []), [tr('Op de haak'), tr(`${number(hanging(plan), 2)} t, waarvan last ${number(plan.load, 2)} t`)], [tr('Lastentabel'), chart.crane]];
    const bar = 5 * (plan.scale >= 500 ? 4 : plan.scale >= 200 ? 2 : 1);
    const [sx, sy] = [14, h - 16];
    return [make('rect', { x: 8, y: 8, width: w - 16, height: h - 16, ...line }), make('rect', { x, y, width: bw, height: bh, ...line, fill: '#FFF' }),
      write(x + 4, y + 6.5, plan.title, 4.2, 600), ...rows.flatMap(([k, v], i) => [write(x + 4, y + 12.5 + i * 4.3, k, 2.8, 600), write(x + 30, y + 12.5 + i * 4.3, v)]),
      write(x + 4, y + bh - 2.6, `${tr(`Schaal 1:${plan.scale} op ${plan.paper}`)}    ${new Date().toLocaleDateString(locale)}`, 2.6), write(x + bw - 47, y + bh - 2.6, tr('Oriëntatie, geen goedgekeurd hijsplan'), 2.3, 600),
      make('rect', { x: sx - 3, y: sy - 7, width: 2 * bar * mm() + 18, height: 12, fill: '#FFF', 'fill-opacity': 0.85 }),
      ...[0, 1].map((i) => make('rect', { x: sx + i * bar * mm(), y: sy, width: bar * mm(), height: 1.6, fill: i ? '#FFF' : '#2A2A32', stroke: '#2A2A32', 'stroke-width': 0.25 })), ...[0, 1, 2].map((i) => write(sx + i * bar * mm(), sy - 1.5, `${i * bar}${i === 2 ? ' m' : ''}`, 2.6))];
  }

  // --- What follows from the plan ---
  function work() {
    const type = family.types[0];
    state = { stands: Object.fromEntries(['pick', 'place'].map((k) => [k, stance(family, type, plan, plan[k], resolve)])) };
    const seen = state.stands[plan.show] ?? state.stands.pick ?? state.stands.place;
    const made = seen?.made ?? resolve(family, type.path);
    state.seen = seen;
    state.feet ??= feetOf(made);
    state.tail = tailOf(made.values);
    state.checks = checksOf(plan, chart, state.stands, state.feet, state.tail);
    marks = marksOf(plan, chart, { ...state, drawn, scale: plan.scale, locale, words: tr });
    paint(); tell(); keep();
    // The view of the crane takes a moment, so it follows when the plan stands still.
    const key = JSON.stringify([plan.crane_id, seen?.values ?? null]);
    clearTimeout(waiting);
    if (key !== drawnFor) waiting = setTimeout(() => {
      const values = seen ? { ...seen.values } : undefined;
      drawn = viewOf(resolve(family, type.path, values).solids, 'top'); drawnFor = key;
      marks = marksOf(plan, chart, { ...state, drawn, scale: plan.scale, locale, words: tr });
      if (!dragging) paint();
    }, 220);
  }
  function tell() {
    const line = (ok, text) => el('li', { class: ok ? 'yes' : 'no' }, el('b', {}, ok ? 'Akkoord' : 'Let op'), el('span', {}, text));
    checks.replaceChildren(...state.checks.map((c) => {
      const where = c.place === 'pick' ? 'Oppakken' : 'Neerzetten';
      if (c.kind === 'load' && c.load === null) return line(c.ok, `${where}: ${number(c.radius)} m valt buiten de lastentabel van deze gieklengte.`);
      if (c.kind === 'load') return line(c.ok, `${where}: ${number(c.need, 2)} t van de ${number(c.load, 2)} t bij ${number(c.radius)} m (${number(c.use * 100, 0)}%)${c.head ? `, giekkop op ${number(c.head)} m` : ''}`);
      // The name is the user's own, so only what is said about it gets translated.
      const about = (text) => document.createTextNode(`${c.name}${tr(`X: ${text}`).slice(1)}`);
      if (c.kind === 'boom') return line(c.ok, c.room < 0 ? about(`de giek raakt het gebouw`) : about(`${number(c.room)} m vrij onder de giek`));
      if (c.kind === 'tail') return line(c.ok, c.gap < 0 ? about(`de ballast raakt dit bij het zwenken`) : about(`${number(c.gap)} m vrij van de draaiende ballast`));
      if (c.kind === 'feet') return line(c.ok, about(`de kraan staat hier op of te dicht tegenaan`));
      return line(c.ok, c.ok ? about(`de last blijft erbuiten`) : about(`de last gaat over dit gebied`));
    }));
  }

  // --- Moving things on the sheet ---
  let dragging = null;
  const spotOf = (event) => { const p = new DOMPoint(event.clientX, event.clientY).matrixTransform(stage.firstChild.getScreenCTM().inverse()); const [w, h] = sheetSize(); return { x: plan.middle.x + (p.x - w / 2) / mm(), y: plan.middle.y - (p.y - h / 2) / mm() }; };
  const tidy = (v) => Math.round(v * 10) / 10;
  let frameAsked = 0;
  stage.addEventListener('pointerdown', (event) => {
    const id = event.target.closest('[data-id]')?.dataset.id;
    if (!id || event.button) return;
    const at = spotOf(event); const item = thing(id);
    dragging = { id, dx: item.x - at.x, dy: item.y - at.y };
    stage.setPointerCapture(event.pointerId);
    event.preventDefault();
    stage.querySelector(`[data-id="${id}"]`).focus({ preventScroll: true });
  });
  stage.addEventListener('pointermove', (event) => {
    if (!dragging) return;
    const at = spotOf(event); const item = thing(dragging.id);
    item.x = tidy(at.x + dragging.dx); item.y = tidy(at.y + dragging.dy);
    cancelAnimationFrame(frameAsked); frameAsked = requestAnimationFrame(work);
  });
  const drop = () => { if (!dragging) return; dragging = null; fill(); work(); };
  stage.addEventListener('pointerup', drop); stage.addEventListener('pointercancel', drop);
  stage.addEventListener('keydown', (event) => {
    const id = event.target.closest?.('[data-id]')?.dataset.id;
    const by = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[event.key];
    if (!id || !by) return;
    event.preventDefault();
    const item = thing(id); const step = event.shiftKey ? 5 : 0.5;
    item.x = tidy(item.x + by[0] * step); item.y = tidy(item.y + by[1] * step);
    fill(); work();
  });

  // --- The form ---
  const fields = [];
  const say = el('p', { class: 'small full', role: 'status' });
  /** A number that follows the plan: `get` and `set` reach into it. */
  const field = (label, get, set, { step = 0.5, min = -500, max = 500, wide } = {}) => {
    const input = el('input', { type: 'number', inputmode: 'decimal', step: String(step), min: String(min), max: String(max) });
    input.addEventListener('input', () => { const v = input.valueAsNumber; const ok = v >= min && v <= max; input.toggleAttribute('aria-invalid', !ok); if (ok) { set(v); work(); } });
    fields.push(() => { if (document.activeElement !== input || input.valueAsNumber !== get()) input.value = String(get()); });
    return el('label', wide ? { class: 'full' } : {}, el('span', {}, label), input);
  };
  const fill = () => fields.forEach((f) => f());
  const choice = (label, options, get, set, wide = true) => {
    const select = el('select', { onchange: () => { set(select.value); } }, ...options.map(([v, t]) => el('option', { value: String(v) }, t)));
    fields.push(() => { select.value = String(get()); });
    return el('label', wide ? { class: 'full' } : {}, el('span', {}, label), select);
  };
  const lengths = el('select', { onchange: () => { plan.length = Number(lengths.value); work(); } });
  const lengthBox = el('label', { class: 'full' }, el('span', {}, 'Gieklengte [m]'), lengths);
  fields.push(() => { lengths.value = String(plan.length); });
  async function take(id, length) {
    plan.crane_id = id;
    family = await familyOf(id); chart = family.loadChart;
    state = undefined; drawn = null; drawnFor = '';
    lengthBox.hidden = !chart.lengthParameter;
    lengths.replaceChildren(...chart.columns.map((c) => el('option', { value: String(c.length) }, number(c.length))));
    plan.length = chart.columns.some((c) => c.length === length) ? length : lengthFor(plan, chart) ?? chart.columns[Math.floor(chart.columns.length / 2)].length;
    fill(); work();
  }
  const best = el('button', { type: 'button', class: 'full', onclick: () => {
    const found = lengthFor(plan, chart);
    say.textContent = tr(found === null ? 'Geen gieklengte van deze kraan draagt de last op beide plekken.' : 'De kortste gieklengte die de last op beide plekken draagt is gekozen.');
    if (found !== null) { plan.length = found; fill(); work(); }
  } }, 'Kies de kortste gieklengte');
  const smallest = el('button', { type: 'button', class: 'full', onclick: async () => {
    say.textContent = tr('Kranen vergelijken…');
    const all = await Promise.all(cranes.map(async (c) => { const f = await familyOf(c.id); return { id: c.id, chart: f.loadChart, most: f.types[0].values.mq }; }));
    const able = all.filter((c) => c.chart && fits(plan, c.chart)).sort((a, b) => a.most - b.most);
    if (!able.length) { say.textContent = tr('Geen kraan uit de bibliotheek draagt deze last op beide plekken.'); return; }
    say.textContent = `${tr('Deze kranen dragen de last op beide plekken:')} ${able.map((c) => named(cranes.find((k) => k.id === c.id).names)).join('; ')}.`;
    await take(able[0].id, null);
  } }, 'Zoek de lichtste kraan');
  const areas = el('div', { class: 'full', style: 'display:grid;gap:10px' });
  const KINDS = [['building', 'Gebouw'], ['road', 'Weg of verharding'], ['forbidden', 'Verboden gebied']];
  function rows() {
    areas.replaceChildren(...plan.areas.map((a) => {
      const own = (label, key, min, max) => { const input = el('input', { type: 'number', inputmode: 'decimal', step: '0.5', min: String(min), max: String(max), value: String(a[key]) }); input.addEventListener('input', () => { const v = input.valueAsNumber; const ok = v >= min && v <= max; input.toggleAttribute('aria-invalid', !ok); if (ok) { a[key] = v; work(); } }); return el('label', {}, el('span', {}, label), input); };
      const name = el('input', { type: 'text', maxlength: '60', value: a.name }); name.addEventListener('input', () => { a.name = name.value; work(); });
      const kind = el('select', { onchange: () => { a.kind = kind.value; work(); } }, ...KINDS.map(([v, t]) => el('option', { value: v, ...(a.kind === v ? { selected: '' } : {}) }, t)));
      return el('div', { class: 'area', role: 'group', 'aria-label': a.name }, el('label', {}, el('span', {}, 'Naam'), name), el('label', {}, el('span', {}, 'Soort'), kind), own('Lengte', 'wide', 0.5, 500), own('Diepte', 'deep', 0.5, 500), own('Hoogte', 'high', 0, 200), own('Hoek [°]', 'turn', -180, 180),
        el('button', { type: 'button', onclick: () => { plan.areas = plan.areas.filter((x) => x !== a); rows(); work(); } }, 'Verwijderen'));
    }));
  }
  const add = (kind, name, wide, deep, high) => { const id = `g${1 + Math.max(0, ...plan.areas.map((a) => Number(a.id.slice(1))))}`; plan.areas.push({ id, kind, name: tr(name), x: tidy(plan.middle.x), y: tidy(plan.middle.y + 10), wide, deep, high, turn: 0 }); rows(); work(); };
  const groundBox = el('div', { class: 'full', style: 'display:grid;gap:10px' });
  const picture = el('input', { type: 'file', accept: 'image/png,image/jpeg,image/webp', onchange: () => {
    const file = picture.files[0]; if (!file) return;
    const reader = new FileReader();
    reader.onload = () => { const image = new Image(); image.onload = () => { ground = { url: reader.result, ratio: image.naturalHeight / image.naturalWidth, wide: 60, x: plan.middle.x, y: plan.middle.y }; groundRows(); work(); }; image.onerror = () => { say.textContent = tr('Deze afbeelding kan niet gelezen worden.'); }; image.src = reader.result; };
    reader.readAsDataURL(file);
  } });
  function groundRows() {
    const own = (label, key, min) => { const input = el('input', { type: 'number', step: '0.5', value: String(ground[key]) }); input.addEventListener('input', () => { if (input.valueAsNumber >= min) { ground[key] = input.valueAsNumber; work(); } }); return el('label', {}, el('span', {}, label), input); };
    groundBox.replaceChildren(own('Breedte van de afbeelding [m]', 'wide', 1), own('Midden, x [m]', 'x', -1e4), own('Midden, y [m]', 'y', -1e4), el('button', { type: 'button', onclick: () => { ground = null; picture.value = ''; groundBox.replaceChildren(); work(); } }, 'Ondergrond weghalen'));
  }
  const title = el('input', { type: 'text', maxlength: '80', oninput: () => { plan.title = title.value; work(); } });
  fields.push(() => { if (document.activeElement !== title) title.value = plan.title; });
  const around = el('input', { type: 'checkbox', onchange: () => { plan.around = around.checked; work(); } });
  fields.push(() => { around.checked = plan.around; });
  const give = (name, text, type) => { const url = URL.createObjectURL(new Blob([text], { type })); const a = el('a', { href: url, download: name }); a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000); };
  const openFile = el('input', { type: 'file', accept: '.json,application/json', onchange: async () => {
    const file = openFile.files[0]; if (!file) return;
    try { Object.assign(plan, structuredClone(START), read(JSON.parse(await file.text()))); if (!cranes.some((c) => c.id === plan.crane_id)) plan.crane_id = START.crane_id; rows(); await take(plan.crane_id, plan.length); say.textContent = tr('Hijsplan geopend.'); } catch { say.textContent = tr('Dit bestand is geen hijsplan.'); }
    openFile.value = '';
  } });

  const form = el('form', { class: 'lift-form', onsubmit: (event) => event.preventDefault() },
    el('fieldset', {}, el('legend', {}, 'Kraan'),
      choice('Kraan', cranes.map((c) => [c.id, named(c.names)]), () => plan.crane_id, (v) => { say.textContent = ''; take(v, null).catch(fail); }), lengthBox, best, smallest, say,
      field('Kraan, x [m]', () => plan.crane.x, (v) => { plan.crane.x = v; }), field('Kraan, y [m]', () => plan.crane.y, (v) => { plan.crane.y = v; }), field('Wagen gedraaid [°]', () => plan.turn, (v) => { plan.turn = v; }, { step: 5, min: -360, max: 360 }),
      choice('Kraan getekend bij', [['pick', 'Oppakken'], ['place', 'Neerzetten']], () => plan.show, (v) => { plan.show = v; work(); }, false),
      el('label', { class: 'check full' }, around, el('span', {}, 'Andere kant op zwenken'))),
    el('fieldset', {}, el('legend', {}, 'Last'),
      field('Gewicht last [t]', () => plan.load, (v) => { plan.load = v; }, { step: 0.1, min: 0, max: 800 }), field('Haakblok en gereedschap [t]', () => plan.gear, (v) => { plan.gear = v; }, { step: 0.1, min: 0, max: 100 }),
      field('Lengte last [m]', () => plan.wide, (v) => { plan.wide = v; }, { min: 0.1, max: 100 }), field('Breedte last [m]', () => plan.deep, (v) => { plan.deep = v; }, { min: 0.1, max: 50 }), field('Last gedraaid [°]', () => plan.loadTurn, (v) => { plan.loadTurn = v; }, { step: 5, min: -360, max: 360, wide: true }),
      field('Oppakken, x [m]', () => plan.pick.x, (v) => { plan.pick.x = v; }), field('Oppakken, y [m]', () => plan.pick.y, (v) => { plan.pick.y = v; }), field('Neerzetten, x [m]', () => plan.place.x, (v) => { plan.place.x = v; }), field('Neerzetten, y [m]', () => plan.place.y, (v) => { plan.place.y = v; })),
    el('fieldset', {}, el('legend', {}, 'Terrein'), areas,
      el('button', { type: 'button', onclick: () => add('building', 'Gebouw', 12, 8, 6) }, 'Gebouw erbij'), el('button', { type: 'button', onclick: () => add('forbidden', 'Verboden gebied', 8, 8, 0) }, 'Verboden gebied erbij'),
      el('label', { class: 'full' }, el('span', {}, 'Tekening of luchtfoto als ondergrond'), picture), groundBox, el('p', { class: 'small full' }, 'De afbeelding blijft op je eigen computer.')),
    el('fieldset', {}, el('legend', {}, 'Blad'),
      el('label', { class: 'full' }, el('span', {}, 'Titel'), title), field('Midden blad, x [m]', () => plan.middle.x, (v) => { plan.middle.x = v; }, { step: 1 }), field('Midden blad, y [m]', () => plan.middle.y, (v) => { plan.middle.y = v; }, { step: 1 })),
    el('fieldset', {}, el('legend', {}, 'Bewaren'),
      el('button', { type: 'button', onclick: () => give('hijsplan.json', JSON.stringify(plan, null, 2), 'application/json') }, 'Hijsplan opslaan'),
      el('button', { type: 'button', onclick: () => { Object.assign(plan, structuredClone(START), { title: tr('Hijsplan') }); rows(); take(plan.crane_id, null).catch(fail); } }, 'Opnieuw beginnen'),
      el('label', { class: 'full' }, el('span', {}, 'Opgeslagen hijsplan openen'), openFile)));

  const bar = el('div', { class: 'lift-bar' },
    choice('Papier', Object.keys(PAPERS).map((p) => [p, p]), () => plan.paper, (v) => { plan.paper = v; work(); }, false), choice('Schaal', SCALES.map((s) => [s, `1:${s}`]), () => plan.scale, (v) => { plan.scale = Number(v); work(); }, false),
    el('button', { type: 'button', 'aria-label': 'Uitzoomen', onclick: () => { zoom = Math.max(1, zoom / 1.4); paint(); } }, '−'), el('button', { type: 'button', 'aria-label': 'Inzoomen', onclick: () => { zoom = Math.min(5, zoom * 1.4); paint(); } }, '+'),
    el('button', { type: 'button', class: 'push', onclick: () => { const style = document.getElementById('page-size') ?? document.head.appendChild(el('style', { id: 'page-size' })); style.textContent = `@page { size: ${plan.paper} landscape; margin: 0; }`; window.print(); } }, 'Afdrukken of PDF'),
    el('button', { type: 'button', onclick: () => { const copy = stage.firstChild.cloneNode(true); copy.removeAttribute('style'); give('hijsplan.svg', new XMLSerializer().serializeToString(copy), 'image/svg+xml'); } }, 'SVG'),
    el('button', { type: 'button', onclick: () => give('hijsplan.ifcx', `${JSON.stringify(planDocument(marks, { name: plan.title || 'Hijsplan', scale: plan.scale }), null, 2)}\n`, 'application/json') }, 'IFCX'));
  const main = el('div', { class: 'lift-main' }, bar, stage, el('p', { class: 'lift-hint' }, 'Sleep de kraan, de last en de gebouwen naar hun plek. Groene cirkels dragen de last, grijze niet. De oranje stippellijn is de draaicirkel van de ballast. Onderweg houdt de last zijn richting.'), checks,
    el('p', { class: 'warning' }, 'Voor een oriëntatie. Een hijsplan heeft de tabel van de echte kraan, de draagkracht van de grond, de stempeldruk en de wind nodig, en een controle door een bevoegd persoon.'));
  document.getElementById('content').replaceChildren(el('div', { class: 'lift-grid' }, form, main));
  rows();
  await take(plan.crane_id, plan.length);
}
show().catch((error) => { console.error(error); fail(error); });
