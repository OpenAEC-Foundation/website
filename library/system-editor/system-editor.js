// The editor for building systems: choose a system, give the size of the wall, floor, ceiling or
// roof, and see it filled at once. The size stays when another system is chosen.
import { API, date, el, fail } from '../texts.js';
import { readPacked } from '../packed.js';
import { learn, locale, named, tr } from '../i18n.js';
import { inTurn, studio } from '../covers.js';
import { downloads } from '../downloads.js';
import { drawing } from '../drawing.js';
import { surfaceOf } from '../surface.js';
import { viewer } from '../viewer.js';
import { CUTS, LIMITS, PITCH, amounts, assemble, cutThrough, openersOf, ruleOf } from '../core/assembly.js';
import { boundsOf, isSimple, rectangle, tidied } from '../core/contour.js';
import { readFamily, resolve } from '../core/engine.js';
import { sectionStyle } from '../core/hatch.js';
import { SOURCES } from '../core/openings.js';
import { systemFile } from '../core/system-file.js';
import { SHAPES, shapeEditor } from './shape-editor.js';

// The systems that can be drawn, by the group they have in the library.
const GROUPS = [['timber-frame', 'Houtbouw'], ['masonry', 'Metselwerk'], ['stud-wall', 'Metal stud & staalframe'], ['curtain-wall', 'Vliesgevels'], ['cladding', 'Gevelbekleding'], ['floor', 'Vloeren'], ['ceiling', 'Plafonds'], ['roof', 'Hellende daken'], ['paving', 'Verharding']];
const FIRST = 'nl-kanaalplaatvloer';
const UNITS = { mm2: 'mm²', m2: 'm²', m3: 'm³', 'kg/m2': 'kg/m²', 'kg/m3': 'kg/m³', 1: '' };
const VIEWS = {
  wall: [['3d', '3D'], ['shape', 'Vorm tekenen'], ['front', 'Vooraanzicht'], ['plan', 'Plattegrond'], ['section', 'Doorsnede']],
  floor: [['3d', '3D'], ['shape', 'Vorm tekenen'], ['top', 'Bovenaanzicht'], ['section', 'Doorsnede'], ['along', 'Langsdoorsnede']],
  roof: [['3d', '3D'], ['shape', 'Vorm tekenen'], ['front', 'Vooraanzicht'], ['section', 'Doorsnede']],
};
VIEWS.ceiling = [...VIEWS.floor.slice(0, 2), ['bottom', 'Onderaanzicht'], ...VIEWS.floor.slice(3)];
// Openings to add, by the kind of surface; the first two go everywhere.
const HOLES = [['square', 'Rechthoekig', { width: 600, height: 600 }], ['round', 'Rond', { width: 300, height: 300, round: true }], ['door', 'Deur', { width: 930, sill: 0, height: 2315 }, 'wall'], ['window', 'Raam', { width: 1200, sill: 900, height: 1400 }, 'wall'], ['stairs', 'Trapgat', { width: 2400, height: 1000 }, 'floor']];
const OUTLINES = [['rectangle', 'Rechthoek'], ['corner', 'L-vorm'], ['notch', 'U-vorm'], ['gable', 'Topgevel', 'wall'], ['slanted', 'Schuin']];
const LEVELS = { ok: 'Kan zo', add: 'Onderdeel nodig', ask: 'Let op' };
/** The size to begin with, for each kind of surface. */
const START = { wall: { length: 5000, width: 2600 }, floor: { length: 6000, width: 4000 }, roof: { length: 5000, width: 3500 } };

const place = document.getElementById('content');
const number = (value, digits = 2) => new Intl.NumberFormat(locale, { maximumFractionDigits: digits }).format(value);
const load = async (address) => { const response = await fetch(address); if (!response.ok) throw new Error(`${address}: ${response.status}`); return learn(await response.json()); };
const once = (make) => { const kept = new Map(); return (key, ...more) => { if (!kept.has(key)) kept.set(key, make(key, ...more).catch((error) => { kept.delete(key); throw error; })); return kept.get(key); }; };
const familyOf = once(async (id, item) => readFamily(await load(API + item.files.family.url)));
const nodesWith = (documents, key) => documents.flatMap(({ data }) => data).filter((n) => n.attributes?.[key]);
async function materialsOf(list) {
  const [documents, facts] = await Promise.all([list.materials, list.materialValues.filter((f) => /facts/.test(f.url))].map((files) => Promise.all(files.map((file) => load(API + file.url)))));
  // The density stands with the properties of a material, else with its guide values.
  const density = new Map([...nodesWith(facts, 'openaec::material::facts').map((n) => n.attributes['openaec::material::facts']), ...nodesWith([...documents, ...facts], 'openaec::library::properties').map((n) => n.attributes['openaec::library::properties'])].filter((row) => row.density).map((row) => [row.material, row.density]));
  return new Map(nodesWith(documents, 'openaec::library::material').map(({ attributes: a }) => { const m = a['openaec::library::material']; return [m.id, { density: density.get(m.id), ...m, name: a['openaec::label'] }]; }));
}
async function hatchesOf(list) {
  const documents = await Promise.all((list.standards ?? []).map((file) => load(API + file.url)));
  return new Map(nodesWith(documents, 'openaec::library::hatch').map(({ attributes: a }) => [a['openaec::library::hatch'].key, a['openaec::library::hatch']]));
}
const previewOf = (family) => family.types.find((t) => t.id === family.identity.preview) ?? family.types[Math.min(1, family.types.length - 1)];
const lieOf = (item) => ruleOf(item.id).lie;
const choiceName = (parameter, value, materials) => { const own = parameter.choiceNames?.find((c) => c.value === value); return own ? named(Object.fromEntries(own.names.map((n) => [n.language, n.text]))) : materials.get(value)?.name ?? value; };

/** A row of buttons of which one is chosen; `set` chooses one without a click. */
function choice(label, options, chosen, pick) {
  const buttons = options.map(([value, text]) => el('button', { type: 'button', 'aria-pressed': String(value === chosen), onclick: () => { set(value); pick(value); } }, text));
  const set = (value) => buttons.forEach((button, i) => button.setAttribute('aria-pressed', String(options[i][0] === value)));
  return Object.assign(el('div', { class: 'choice', role: 'group', 'aria-label': label }, ...buttons), { set });
}

/** What the address asks for: "#/<id>/<type>?l=5000&b=2600&r=1000&o=1000,0,930,2315&p=0,0_5000,0_5000,2600". A round opening has 0 as its height. */
function asked() {
  const [path, query = ''] = window.location.hash.replace(/^#\/?/, '').split('?');
  const [id, type] = path.split('/').map((part) => { try { return decodeURIComponent(part); } catch { return ''; } });
  const given = new URLSearchParams(query);
  const size = (key) => { const v = Number(given.get(key)); return given.has(key) && Number.isFinite(v) ? v : undefined; };
  const openings = given.getAll('o').map((o) => o.split(',').map(Number)).filter((o) => o.length === 4 && o.every(Number.isFinite)).slice(0, 24).map(([at, sill, width, height]) => ({ at, sill, width, height: height || width, ...(height ? {} : { round: true }) })).filter((o) => o.width >= 10 && o.height >= 10);
  const outline = tidied((given.get('p') ?? '').split('_').map((p) => p.split(',').map(Number)).filter((p) => p.length === 2 && p.every(Number.isFinite)).slice(0, 60));
  const values = Object.fromEntries([...given].filter(([key]) => key.startsWith('v.')).map(([key, value]) => [key.slice(2), value]));
  return { id, type, length: size('l'), width: size('b'), round: size('r'), pitch: size('h'), openings, outline: isSimple(outline) ? outline : null, values };
}

async function start() {
  const list = await readPacked(`${API}nl/index.json`);
  const systems = list.families.filter((f) => ruleOf(f.id)).sort((a, b) => named(a.names).localeCompare(named(b.names), locale));
  const [materials, hatches] = await Promise.all([materialsOf(list), hatchesOf(list)]);
  const wish = asked();
  const first = systems.find((f) => f.id === wish.id) ?? systems.find((f) => f.id === FIRST) ?? systems[0];

  // What the reader chose. The size of a wall is kept apart from that of a floor and of a roof.
  const sizes = structuredClone(START);
  const rounds = { wall: 0, floor: 0 };
  const lie0 = lieOf(first);
  for (const key of ['length', 'width']) if (wish[key] !== undefined) sizes[lie0][key] = wish[key];
  if (wish.round !== undefined && lie0 in rounds) rounds[lie0] = wish.round;
  // The outline and the openings too belong to one kind of surface.
  const shapes = { wall: { contour: null, openings: [] }, floor: { contour: null, openings: [] }, roof: { contour: null, openings: [] } };
  Object.assign(shapes[lie0], { contour: wish.outline, openings: wish.openings });
  if (wish.outline) { const [u, v, l, w] = boundsOf(wish.outline); shapes[lie0].contour = wish.outline.map(([x, y]) => [x - u, y - v]); Object.assign(sizes[lie0], { length: l - u, width: w - v }); }
  const state = { item: null, family: null, type: null, values: {}, pitch: wish.pitch ?? PITCH.usual, open: false, view: '3d', cut: { plan: 0.42, section: 0.5, along: 0.5 } };
  const shapeNow = () => shapes[lieOf(state.item)];
  let made = null;
  let plain = null;

  // The list of systems of one group.
  const systemsList = el('ul', {});
  const photos = new IntersectionObserver((entries) => {
    for (const { isIntersecting, target } of entries) if (isIntersecting) { photos.unobserve(target); photograph(target); }
  }, { rootMargin: '200px' });
  async function photograph(canvas) {
    const photo = studio();
    if (!photo) return;
    try {
      const item = systems.find((f) => f.id === canvas.dataset.system);
      const family = await familyOf(item.id, item);
      await inTurn(photo, () => {
        const small = assemble(family, previewOf(family).path, { ...(item.system === 'floor' ? { length: 1600, width: 2400 } : { length: 2000, width: 1500 }), open: true });
        photo(canvas, [small.solids], materials, { width: 252, height: 168 });
      });
    } catch (error) { console.error(error); }
  }
  let group = first.system;
  const groups = GROUPS.filter(([code]) => systems.some((f) => f.system === code));
  const groupBar = el('select', { onchange: ({ target }) => { group = target.value; showList(); choose(systems.find((f) => f.system === group)); } },
    ...groups.map(([code, name]) => { const o = el('option', { value: code }, `${tr(name)} (${systems.filter((f) => f.system === code).length})`); o.selected = code === group; return o; }));
  function showList() {
    photos.disconnect();
    systemsList.replaceChildren(...systems.filter((f) => f.system === group).map((f) => {
      const picture = el('canvas', { 'aria-hidden': 'true', width: '252', height: '168', 'data-system': f.id });
      photos.observe(picture);
      return el('li', {}, el('button', { type: 'button', 'data-id': f.id, 'aria-pressed': String(f === state.item), onclick: () => choose(f) }, picture, el('span', {}, named(f.names))));
    }));
    systemsList.scrollTop = 0;
    systemsList.scrollLeft = 0;
  }

  // The picture in the middle.
  const canvas = el('canvas', { tabindex: '0', role: 'img', 'aria-label': 'Het systeem in 3D. Draai met de pijltjestoetsen, zoom met plus en min.' });
  const paper = el('div', { class: 'paper' });
  paper.hidden = true;
  const zoom = el('div', { class: 'zoom' },
    el('button', { type: 'button', 'aria-label': 'Inzoomen', onclick: () => space?.zoomBy(1.4) }, '+'),
    el('button', { type: 'button', 'aria-label': 'Uitzoomen', onclick: () => space?.zoomBy(1 / 1.4) }, '−'),
    el('button', { type: 'button', 'aria-label': 'Hele model tonen', onclick: () => space?.reset() }, 'Alles'));
  const sheet = shapeEditor({
    tr, number,
    change: ({ contour, openings }) => {
      const lie = lieOf(state.item);
      const [, , l, w] = contour ? boundsOf(contour) : [0, 0, sizes[lie].length, sizes[lie].width];
      if (l < LIMITS.length[0] || w < LIMITS.width[0] || l > LIMITS.length[1] || w > LIMITS.width[1]) { say(`Het vlak kan ${number(LIMITS.length[1] / 1000)} bij ${number(LIMITS.width[1] / 1000)} m groot zijn.`); showSheet(); return; }
      Object.assign(sizes[lie], { length: Math.round(l * 10) / 10, width: Math.round(w * 10) / 10 });
      Object.assign(shapes[lie], { contour, openings });
      showForm();
      update();
    },
    pick: (i) => { state.hole = i; for (const [k, row] of holeRows.entries()) row.classList.toggle('held', k === i); },
  });
  const shapeBar = el('div', { class: 'shape-bar' });
  const shapeFrame = el('div', { class: 'shape-frame' }, shapeBar, sheet.element, el('p', { class: 'small' }, 'Sleep een punt om het te verplaatsen en een open rondje om een punt toe te voegen. Dubbelklik op een punt om het weg te halen. Met Shift ingedrukt gaat het per 5 mm in plaats van 50.'));
  const frame = el('div', { class: 'system-frame' }, canvas, paper, shapeFrame, zoom);
  const viewBar = el('div', {});
  const openBox = el('input', { type: 'checkbox', onchange: ({ target }) => { state.open = target.checked; update(); } });
  const openRow = el('label', { class: 'check' }, openBox, el('span', {}, 'Lagen opengewerkt'));
  const cutInput = el('input', { type: 'range', min: '0', max: '100', step: '0.5', 'aria-label': 'Plaats van de doorsnede', oninput: ({ target }) => { state.cut[state.view] = Number(target.value) / 100; cutText.textContent = cutPlace(); clearTimeout(cutting); cutting = setTimeout(draw, 40); } });
  const cutText = el('span', {});
  let cutting;
  const cutRow = el('label', { class: 'system-place' }, el('span', {}, 'Plaats'), cutInput, cutText);
  const cutPlace = () => { const cut = CUTS[made.lie]?.[state.view]; return cut ? `${number((cut[1] === 'length' ? made.length : made.width) * state.cut[state.view], 0)} mm` : ''; };
  const message = el('p', { class: 'message', role: 'status' });
  const stage = el('div', { class: 'system-stage' }, el('div', { class: 'system-views' }, viewBar, openRow, cutRow), frame, message);
  let space = null;

  const kindOfView = () => (state.item.system === 'ceiling' ? 'ceiling' : made?.lie ?? lieOf(state.item));
  function showViews() {
    const views = VIEWS[kindOfView()];
    if (!views.some(([code]) => code === state.view)) state.view = '3d';
    viewBar.replaceChildren(choice('Weergave', views, state.view, (value) => { state.view = value; draw(); }));
  }
  function say(text) { message.className = 'message problem'; message.textContent = tr(text); }
  function showSheet() {
    const lie = lieOf(state.item);
    const { contour, openings } = shapes[lie];
    // Where one element ends and the next begins; a grid has that both ways.
    const lines = Object.fromEntries((made?.modules ?? []).filter((m) => m.size > 0).map((m) => [m.way, m.size]));
    sheet.draw({ points: contour ?? rectangle(sizes[lie].length, sizes[lie].width), own: Boolean(contour), openings, lines });
  }
  function showShapeBar() {
    const lie = lieOf(state.item);
    const size = sizes[lie];
    const start = (kind) => { shapes[lie].contour = SHAPES[kind](size.length, size.width); showForm(); update(); };
    if (sheet.drawing) {
      shapeBar.replaceChildren(el('span', {}, 'Klik de punten van de vorm. Klik op het eerste punt om hem te sluiten.'), el('button', { type: 'button', onclick: () => { if (!sheet.close()) say('Zet minstens drie punten, zonder dat de lijnen elkaar kruisen.'); } }, 'Vorm sluiten'), el('button', { type: 'button', onclick: () => sheet.stop() }, 'Stoppen'));
      return;
    }
    shapeBar.replaceChildren(
      el('div', { class: 'choice', role: 'group', 'aria-label': 'Vorm' }, ...OUTLINES.filter(([, , only]) => !only || only === lie).map(([kind, text]) => el('button', { type: 'button', onclick: () => start(kind) }, text)),
        el('button', { type: 'button', onclick: () => { sheet.pen(showShapeBar); showShapeBar(); } }, 'Zelf tekenen'),
        lie === 'wall' ? null : el('button', { type: 'button', title: 'Draait de vorm, zodat de elementen de andere kant op liggen', onclick: quarter }, 'Kwartslag draaien')),
      el('div', { class: 'choice', role: 'group', 'aria-label': 'Sparing toevoegen' }, el('span', {}, 'Sparing:'), ...holeButtons(lie)));
  }
  /** The surface a quarter turned under its elements. */
  function quarter() {
    const lie = lieOf(state.item);
    const { length, width } = sizes[lie];
    if (length > LIMITS.width[1]) { say(`Draaien kan tot een lengte van ${number(LIMITS.width[1])} mm.`); return; }
    const shape = shapes[lie];
    shape.contour &&= shape.contour.map(([x, y]) => [width - y, x]);
    shape.openings = shape.openings.map((o) => ({ ...o, at: width - o.sill - o.height, sill: o.at, width: o.height, height: o.width }));
    Object.assign(sizes[lie], { length: width, width: length });
    showForm();
    update();
  }
  const holeButtons = (lie) => HOLES.filter(([, , , only]) => !only || only === lie && !(lie === 'floor' && state.item.system === 'ceiling')).map(([, text, hole]) => el('button', { type: 'button', onclick: () => addHole(hole) }, text));
  function addHole(hole) {
    const lie = lieOf(state.item);
    const { openings } = shapes[lie];
    const size = sizes[lie];
    // In the middle, or beside what is there already.
    const middle = Math.max(0, Math.round((size.length - hole.width) / 100) * 50);
    const sill = hole.sill ?? Math.max(0, Math.round((size.width - hole.height) / 100) * 50);
    const taken = (at) => openings.some((o) => at < o.at + o.width + 100 && at + hole.width > o.at - 100 && sill < o.sill + o.height && sill + hole.height > o.sill);
    const places = [middle, ...Array.from({ length: 40 }, (_, i) => 300 + i * 250).filter((at) => at + hole.width <= size.length)];
    openings.push({ at: places.find((at) => !taken(at)) ?? middle, sill, ...hole, height: hole.round ? hole.width : Math.min(hole.height, Math.max(50, size.width - sill)) });
    state.hole = openings.length - 1;
    showForm();
    update();
    sheet.hold(state.hole);
  }
  /** A cut with the colours and hatches of the drawing standard; on a large surface the lines lie further apart. */
  function cutDrawing(name) {
    const reach = Math.max(CUTS[made.lie][name][1] === 'length' ? made.width : made.length, 1);
    const wider = Math.max(1, reach / 1800);
    const styles = new Map();
    const styleOf = (material) => {
      if (!styles.has(material)) {
        const { solid, fill, hatch } = sectionStyle(state.family, { material }, materials, hatches);
        const spread = hatch && !hatch.fit ? { key: hatch.key, families: hatch.families.map((f) => ({ ...f, base: f.base.map((v) => v * wider), spacing: f.spacing * wider })) } : hatch;
        styles.set(material, solid ? { solid: true } : { ...(fill ? { fill } : {}), hatch: spread ?? null });
      }
      return styles.get(material);
    };
    return { solids: [], profiles: cutThrough(made, name, state.cut[name]).map((p) => ({ ...p, ...styleOf(p.material) })) };
  }
  function draw() {
    if (!made) return;
    const flat = state.view !== '3d';
    const shaping = state.view === 'shape';
    const cut = CUTS[made.lie]?.[state.view];
    canvas.hidden = flat;
    zoom.hidden = flat;
    paper.hidden = !flat || shaping;
    shapeFrame.hidden = !shaping;
    openRow.hidden = flat || !made.layered;
    cutRow.hidden = !cut;
    if (cut) { cutInput.value = String(state.cut[state.view] * 100); cutText.textContent = cutPlace(); }
    if (!flat) { space?.show(made.solids, materials); return; }
    if (shaping) { showShapeBar(); showSheet(); return; }
    const label = `${tr('Tekening van')} ${named(state.family.names)}`;
    try {
      if (cut) {
        const result = cutDrawing(state.view);
        paper.replaceChildren(result.profiles.length ? drawing(result, { label, axes: false }) : el('p', { class: 'notice' }, 'Op deze plaats zit geen onderdeel. Verschuif de doorsnede.'));
      } else {
        // From below is from above with the model turned over.
        const solids = state.view === 'bottom' ? made.solids.map((s) => ({ ...s, points: s.points.map(([x, y, z]) => [x, -y, -z]) })) : made.solids;
        paper.replaceChildren(drawing({ solids }, { label, view: state.view === 'bottom' ? 'top' : state.view }));
      }
    } catch (error) {
      console.error(error);
      paper.replaceChildren(el('p', { class: 'notice' }, 'Deze tekening is te groot. Kies een kleiner vlak.'));
    }
  }

  // The form on the right.
  let waiting;
  const later = () => { clearTimeout(waiting); waiting = setTimeout(update, 120); };
  /** A field for one number; `write` gets it when it is within its limits. */
  function field(label, value, [least, most], write, step = 'any') {
    const input = el('input', { type: 'number', inputmode: 'decimal', step, value: String(value), ...(least === undefined ? {} : { min: String(least) }), ...(most === undefined ? {} : { max: String(most) }), oninput: () => {
      const v = input.valueAsNumber;
      const fits = Number.isFinite(v) && v >= (least ?? -Infinity) && v <= (most ?? Infinity);
      if (fits) { input.removeAttribute('aria-invalid'); write(v); later(); return; }
      input.setAttribute('aria-invalid', 'true');
      message.className = 'message problem';
      message.textContent = [least, most].every((l) => l !== undefined) ? tr(`Vul een getal in van ${number(least)} tot ${number(most)}.`) : tr('Vul een getal in.');
    } });
    return Object.assign(el('label', {}, el('span', {}, ...[label].flat()), input), { input });
  }
  const typeSelect = el('select', { onchange: ({ target }) => { state.type = state.family.types.find((t) => t.path === target.value); state.values = {}; showForm(); update(); } });
  const form = el('form', { class: 'system-form', onsubmit: (event) => event.preventDefault() });
  const inputs = new Map();

  function showForm() {
    const { family, type, item } = state;
    const lie = lieOf(item);
    const size = sizes[lie];
    const ceiling = item.system === 'ceiling';
    const widthName = { wall: 'Hoogte [mm]', floor: 'Breedte [mm]', roof: 'Daklengte langs de helling [mm]' }[lie];
    const surface = el('fieldset', {}, el('legend', {}, { wall: 'Wand', floor: ceiling ? 'Plafond' : 'Vloer', roof: 'Dakvlak' }[lie]),
      field('Lengte [mm]', size.length, LIMITS.length, (v) => stretch('length', v)), field(widthName, size.width, LIMITS.width, (v) => stretch('width', v)));
    // An outline of its own is drawn out along with its size.
    const stretch = (key, v) => { const k = key === 'length' ? 0 : 1; shapes[lie].contour &&= shapes[lie].contour.map((p) => p.map((c, i) => (i === k ? (c * v) / size[key] : c))); size[key] = v; };
    surface.append(el('div', { class: 'full' }, el('button', { type: 'button', onclick: () => { state.view = 'shape'; showViews(); draw(); frame.scrollIntoView({ block: 'nearest' }); } }, shapes[lie].contour ? 'Vorm aanpassen' : 'Eigen vorm tekenen')));
    if (lie === 'floor') {
      surface.append(Object.assign(field('Straal van de hoeken [mm]', rounds.floor, [0, 6000], (v) => { rounds.floor = v; }), { className: 'full' }));
    }
    if (lie === 'wall') {
      const radius = field('Straal van de bocht [mm]', Math.abs(rounds.wall) || 4000, LIMITS.radius, (v) => { rounds.wall = Math.sign(rounds.wall || 1) * v; });
      radius.hidden = !rounds.wall;
      const bend = choice('Vorm van de wand', [[0, 'Recht'], [1, 'Bol'], [-1, 'Hol']], Math.sign(rounds.wall), (value) => {
        rounds.wall = value * (radius.input.valueAsNumber || 4000);
        radius.hidden = !value;
        later();
      });
      radius.className = 'full';
      bend.classList.add('full');
      surface.append(bend, radius);
    }
    if (ruleOf(item.id).tilt) surface.append(Object.assign(field('Dakhelling [°]', state.pitch, [PITCH.least, PITCH.most], (v) => { state.pitch = v; }), { className: 'full' }));

    inputs.clear();
    const standard = resolve(family, type.path).values;
    const decided = new Set(Object.keys(ruleOf(item.id).sizes?.(size.length, size.width, standard) ?? {}).concat(openersOf(family)));
    const fields = family.parameters.filter((p) => ['type', 'instance'].includes(p.role) && !decided.has(p.name)).map((p) => {
      const now = state.values[p.name] ?? standard[p.name];
      const unit = UNITS[p.unit] ?? p.unit;
      const label = `${named(p.names)}${unit ? ` [${unit}]` : ''}`;
      const write = (v) => { if (v === standard[p.name]) delete state.values[p.name]; else state.values[p.name] = v; };
      if (p.kind === 'boolean') {
        const input = el('input', { type: 'checkbox', onchange: () => { write(input.checked); update(); } });
        input.checked = now;
        inputs.set(p.name, input);
        return el('label', { class: 'check full' }, input, el('span', {}, label));
      }
      if (p.kind === 'choice') {
        const input = el('select', { onchange: () => { write(input.value); update(); } }, ...p.choices.map((c) => { const o = el('option', { value: c }, choiceName(p, c, materials)); o.selected = c === now; return o; }));
        inputs.set(p.name, input);
        return el('label', { class: 'full' }, el('span', {}, label), input);
      }
      const made_ = field(label, now, [p.minimum, p.maximum], write, p.kind === 'integer' ? '1' : 'any');
      inputs.set(p.name, made_.input);
      return made_;
    });
    typeSelect.replaceChildren(...family.types.map((t) => { const o = el('option', { value: t.path }, t.name); o.selected = t === type; return o; }));
    const system = el('fieldset', {}, el('legend', {}, named(family.names)),
      el('label', { class: 'full' }, el('span', {}, 'Uitvoering'), typeSelect), ...fields,
      el('p', { class: 'small' }, el('a', { href: `../#/${item.id}/${type.id}` }, 'Bekijk dit component')));

    form.replaceChildren(surface, holesOf(lie), system);
  }

  // The openings, each with what the rules say of it.
  const holeRows = new Map();
  const verdicts = new Map();
  const general = el('div', { class: 'full' });
  function holesOf(lie) {
    holeRows.clear();
    verdicts.clear();
    const { openings } = shapes[lie];
    const [along, across, wide, high] = { wall: ['Plaats', 'Onderkant', 'Breedte', 'Hoogte'], floor: ['Plaats langs', 'Plaats dwars', 'Maat langs', 'Maat dwars'], roof: ['Plaats langs', 'Plaats omhoog', 'Maat langs', 'Maat omhoog'] }[lie];
    return el('fieldset', {}, el('legend', {}, lie === 'wall' ? 'Openingen' : 'Sparingen'), ...openings.map((o, i) => {
      const rows = [['at', along, [-20000, 20000]], ['sill', across, [-12000, 12000]], ...(o.round ? [['width', 'Diameter', [10, 12000]]] : [['width', wide, [10, 20000]], ['height', high, [10, 12000]]])];
      const verdict = el('div', { class: 'full verdict' });
      const row = el('div', { class: `system-hole${state.hole === i ? ' held' : ''}` }, el('p', { class: 'hole-name' }, `${tr(o.round ? 'Ronde sparing' : 'Rechthoekige sparing')} ${i + 1}`,
        el('button', { type: 'button', 'aria-label': `${tr('Sparing weghalen')} ${i + 1}`, onclick: () => { openings.splice(i, 1); state.hole = null; showForm(); update(); } }, 'Weghalen')),
      ...rows.map(([key, label, limits]) => field(label, Math.round(o[key] * 10) / 10, limits, (v) => { o[key] = v; if (o.round) o.height = o.width; })), verdict);
      row.addEventListener('focusin', () => { state.hole = i; for (const [k, r] of holeRows) r.classList.toggle('held', k === i); if (state.view === 'shape') sheet.hold(i); });
      holeRows.set(i, row);
      verdicts.set(i, verdict);
      return row;
    }), el('div', { class: 'choice full', role: 'group', 'aria-label': 'Sparing toevoegen' }, ...holeButtons(lie)), general);
  }
  const verdictOf = (a) => [
    el('p', { class: `level ${a.level}` }, LEVELS[a.level]), el('p', {}, ...a.text.flatMap((s) => [s, ' '])),
    a.move ? el('button', { type: 'button', onclick: () => { Object.assign(shapeNow().openings[a.opening], a.move); showForm(); update(); } }, 'Zet hem daar') : null,
    ...(a.sources ?? []).map((key) => el('p', { class: 'small' }, 'Bron: ', el('a', { href: SOURCES[key].url }, SOURCES[key].name), ', ', el('span', { translate: 'no' }, date(SOURCES[key].date)))),
  ].filter(Boolean);
  function showAdvice() {
    for (const box of verdicts.values()) box.replaceChildren();
    const rest = [];
    for (const a of made.advice) if (a.opening === undefined) rest.push(el('div', { class: 'verdict' }, ...verdictOf(a))); else verdicts.get(a.opening)?.replaceChildren(...verdictOf(a));
    general.replaceChildren(...rest, ...(made.advice.length ? [el('p', { class: 'small' }, 'Dit is een eerste controle. De fabrikant en de constructeur beslissen.')] : []));
  }

  // What is in it, and the files.
  const amountsBox = el('section', {});
  function showAmounts() {
    const { area } = made;
    // What the openings ask for, equal parts together.
    const parts = new Map();
    for (const p of made.advice.flatMap((a) => a.parts)) { const key = `${p.name}|${p.size}`; parts.set(key, { ...p, count: (parts.get(key)?.count ?? 0) + p.count }); }
    // With its layers laid open a part of it is left out of the picture, not of the amounts.
    const all = amounts(state.open && made.layered ? build(false).solids : made.solids, materials);
    const mass = all.every((a) => a.mass !== null) ? all.reduce((sum, a) => sum + a.mass, 0) : null;
    const elements = made.modules.filter((m) => m.count > 1);
    amountsBox.replaceChildren(el('h2', {}, 'Hoeveelheden'),
      el('p', {}, `${number(area)} m²`, ...elements.map((m) => `, ${number(m.count, 0)} × ${number(m.size, 1)} mm${m.last < m.size - 0.5 ? ` (${tr('laatste')} ${number(m.last, 1)} mm)` : ''}`)),
      el('table', {}, el('thead', {}, el('tr', {}, el('th', {}, 'Materiaal'), el('th', {}, 'Volume [m³]'), el('th', {}, 'Massa [kg]'))),
        el('tbody', {}, ...all.map((a) => el('tr', {}, el('td', {}, el('a', { href: `../materials/#m/${a.id}` }, materials.get(a.id)?.name ?? a.id)), el('td', {}, number(a.volume, a.volume < 0.1 ? 4 : 3)), el('td', {}, a.mass === null ? '–' : number(a.mass, a.mass < 10 ? 2 : 0))))),
        mass === null ? null : el('tfoot', {}, el('tr', {}, el('td', {}, 'Samen'), el('td', {}, ''), el('td', {}, `${number(mass, 0)} (${number(mass / area, 1)} kg/m²)`)))),
      ...(parts.size ? [el('h3', {}, 'Onderdelen bij de sparingen'), el('table', {}, el('thead', {}, el('tr', {}, el('th', {}, 'Onderdeel'), el('th', {}, 'Aantal'), el('th', {}, 'Maat'))),
        el('tbody', {}, ...[...parts.values()].map((p) => el('tr', {}, el('td', {}, p.component ? el('a', { href: `../#/${p.component}` }, p.name) : p.name), el('td', {}, String(p.count)), el('td', {}, p.size)))))] : []),
      el('p', { class: 'small' }, 'Berekend uit het model, met een gemiddelde dichtheid per materiaal. Kleine bevestigingsmiddelen die niet in het model zitten, tellen niet mee.'));
  }
  /** The class of the surface in IFC. */
  const ifcOf = () => ({ 'curtain-wall': { class: 'IfcCurtainWall' }, cladding: { class: 'IfcCovering', predefined: 'CLADDING' }, ceiling: { class: 'IfcCovering', predefined: 'CEILING' }, floor: { class: 'IfcSlab', predefined: 'FLOOR' }, paving: { class: 'IfcSlab', predefined: 'PAVING' }, roof: { class: 'IfcSlab', predefined: 'ROOF' } })[state.item.system] ?? { class: 'IfcWall' };
  const files = downloads({
    el, tr, number, materials,
    solidsOf: () => build(false).solids,
    drawing: () => ({ result: cutDrawing(CUTS[made.lie][state.view] ? state.view : 'section'), style: {} }),
    drawn: () => true,
    about: () => ({ id: state.item.id, version: state.item.version, path: state.type.path, name: `${named(state.family.names)} ${state.type.name}`, changed: true, ifc: ifcOf(), values: plain.values,
      classification: [...(state.item.classification ?? []), ...(state.type.classification ?? [])], sizes: state.family.parameters.map((p) => ({ name: p.name, title: named(p.names), unit: p.unit })) }),
    more: [['IFCX', '3d', 'ifcx', () => {
      const whole = build(false);
      const today = new Date().toISOString().slice(0, 10);
      return JSON.stringify(systemFile(state.family, state.type.path, {
        made: whole, plain, group: state.item.system, slope: state.pitch,
        colourOf: (id) => surfaceOf(id, materials.get(id)).colour,
        materialName: (id) => materials.get(id)?.name ?? id,
        about: {
          id: state.item.id, version: state.item.version, name: `${named(state.family.names)} ${state.type.name}`, date: today, page: window.location.href,
          sizes: { length: whole.length, width: whole.width, corner: whole.lie === 'floor' ? rounds.floor : 0, radius: whole.lie === 'wall' ? rounds.wall : 0, ...(whole.tilt ? { pitch: state.pitch } : {}), ...(shapeNow().contour ? { contour: shapeNow().contour } : {}), openings: shapeNow().openings, advice: whole.advice.map(({ opening, level, parts }) => ({ opening, level, parts })) },
        },
      }));
    }]],
  });
  files.append(el('p', { class: 'small' }, 'Het IFCX-bestand bevat het 3D-model en het systeem als type. In Open BIM Suite open je het als model, of neem je het type over via Bibliotheek, Importeren. Het type is een vereenvoudigde vorm; alle maten staan erbij.'));

  /** The surface as it is asked for, with its layers laid open or whole. */
  const build = (open) => {
    const lie = lieOf(state.item);
    return assemble(state.family, state.type.path, { ...sizes[lie], ...(shapes[lie].contour ? { contour: shapes[lie].contour } : {}), values: state.values, corner: lie === 'floor' ? rounds.floor : 0, radius: lie === 'wall' ? rounds.wall : 0, pitch: state.pitch, openings: shapes[lie].openings, open });
  };
  function problemOf(error) {
    if (error.rule === 'parts') return 'Dit vlak heeft te veel onderdelen om te tonen. Kies een kleiner vlak.';
    const parameter = state.family.parameters.find((p) => p.name === error.parameter);
    inputs.get(error.parameter)?.setAttribute('aria-invalid', 'true');
    if (parameter && ['minimum', 'maximum'].includes(error.rule)) return `${named(parameter.names)}: ${tr(error.rule === 'minimum' ? 'minimaal' : 'maximaal')} ${number(error.limit)} ${UNITS[parameter.unit] ?? parameter.unit}.`;
    return 'Deze combinatie van maten kan niet.';
  }
  function update() {
    clearTimeout(waiting);
    for (const input of inputs.values()) input.removeAttribute('aria-invalid');
    try {
      const next = build(state.open);
      plain = resolve(state.family, state.type.path, state.values);
      made = next;
    } catch (error) {
      if (!error.rule) console.error(error);
      message.className = 'message problem';
      message.textContent = tr(`${tr(problemOf(error))} ${tr('Je ziet nog het vorige vlak.')}`);
      frame.classList.add('old');
      return;
    }
    frame.classList.remove('old');
    message.className = 'message';
    message.textContent = '';
    draw();
    showAdvice();
    showAmounts();
    remember();
  }
  function remember() {
    const lie = made.lie;
    const query = new URLSearchParams({ l: sizes[lie].length, b: sizes[lie].width });
    if (rounds[lie]) query.set('r', rounds[lie]);
    if (made.tilt) query.set('h', state.pitch);
    const { contour, openings } = shapes[lie];
    for (const o of openings) query.append('o', [o.at, o.sill, o.width, o.round ? 0 : o.height].join());
    if (contour) query.set('p', contour.map((p) => p.map((v) => Math.round(v * 10) / 10).join()).join('_'));
    for (const [key, value] of Object.entries(state.values)) query.set(`v.${key}`, value);
    window.history.replaceState(null, '', `#/${state.item.id}/${encodeURIComponent(state.type.id)}?${query.toString().replaceAll('%2C', ',')}`);
  }
  let turn = 0;
  async function choose(item, typeId, values = {}) {
    turn += 1;
    const mine = turn;
    for (const button of systemsList.querySelectorAll('button')) button.setAttribute('aria-pressed', String(button.dataset.id === item.id));
    let family;
    try { family = await familyOf(item.id, item); } catch (error) {
      console.error(error);
      message.className = 'message problem';
      message.textContent = tr('Dit systeem kan niet geladen worden. Probeer het opnieuw.');
      return;
    }
    if (mine !== turn) return;
    Object.assign(state, { item, family, type: family.types.find((t) => t.id === typeId) ?? previewOf(family), values: {} });
    // Values from an address are text; the component says what they are.
    for (const p of family.parameters) {
      const given = values[p.name];
      if (given === undefined || !['type', 'instance'].includes(p.role)) continue;
      if (p.kind === 'boolean') state.values[p.name] = given === 'true';
      else if (p.kind === 'choice') { if (p.choices.includes(given)) state.values[p.name] = given; } else if (Number.isFinite(Number(given))) state.values[p.name] = Number(given);
    }
    document.title = `${named(family.names)} | ${tr('Systeemeditor')} | OpenAEC Library`;
    made = null;
    state.hole = null;
    showViews();
    showForm();
    update();
  }

  showList();
  place.replaceChildren(
    el('div', { class: 'system-grid' }, el('section', { class: 'system-list', 'aria-label': 'Systemen' }, el('label', {}, el('span', {}, 'Soort systeem'), groupBar), systemsList), stage, form),
    el('div', { class: 'system-below' }, amountsBox, files));
  space = viewer(canvas);
  if (!space) canvas.replaceWith(el('p', { class: 'notice' }, 'Deze browser kan geen 3D tonen. De tekeningen werken wel.'));
  await choose(first, wish.type, wish.values);
  systemsList.querySelector('[aria-pressed="true"]')?.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  window.addEventListener('hashchange', () => window.location.reload());
}

start().catch((error) => { console.error(error); fail(error); });
