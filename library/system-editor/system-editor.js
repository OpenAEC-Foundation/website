// The editor for building systems: choose a system, give the size of the wall, floor, ceiling or
// roof, and see it filled at once. The size stays when another system is chosen.
import { API, el, fail } from '../texts.js';
import { readPacked } from '../packed.js';
import { learn, locale, named, tr } from '../i18n.js';
import { inTurn, studio } from '../covers.js';
import { downloads } from '../downloads.js';
import { drawing } from '../drawing.js';
import { surfaceOf } from '../surface.js';
import { viewer } from '../viewer.js';
import { CUTS, LIMITS, PITCH, amounts, assemble, cutThrough, openersOf, ruleOf, surfaceArea } from '../core/assembly.js';
import { readFamily, resolve } from '../core/engine.js';
import { sectionStyle } from '../core/hatch.js';
import { systemFile } from '../core/system-file.js';

// The systems that can be drawn, by the group they have in the library.
const GROUPS = [['timber-frame', 'Houtbouw'], ['masonry', 'Metselwerk'], ['stud-wall', 'Metal stud & staalframe'], ['curtain-wall', 'Vliesgevels'], ['cladding', 'Gevelbekleding'], ['floor', 'Vloeren'], ['ceiling', 'Plafonds'], ['roof', 'Hellende daken'], ['paving', 'Verharding']];
const FIRST = 'nl-kanaalplaatvloer';
const UNITS = { mm2: 'mm²', m2: 'm²', m3: 'm³', 'kg/m2': 'kg/m²', 'kg/m3': 'kg/m³', 1: '' };
const VIEWS = {
  wall: [['3d', '3D'], ['front', 'Vooraanzicht'], ['plan', 'Plattegrond'], ['section', 'Doorsnede']],
  floor: [['3d', '3D'], ['top', 'Bovenaanzicht'], ['section', 'Doorsnede'], ['along', 'Langsdoorsnede']],
  roof: [['3d', '3D'], ['front', 'Vooraanzicht'], ['section', 'Doorsnede']],
};
VIEWS.ceiling = [VIEWS.floor[0], ['bottom', 'Onderaanzicht'], ...VIEWS.floor.slice(2)];
const HOLES = { door: { width: 930, sill: 0, height: 2315 }, window: { width: 1200, sill: 900, height: 1400 } };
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

/** What the address asks for: "#/<id>/<type>?l=5000&b=2600&r=1000&o=1000,0,930,2315". */
function asked() {
  const [path, query = ''] = window.location.hash.replace(/^#\/?/, '').split('?');
  const [id, type] = path.split('/').map((part) => { try { return decodeURIComponent(part); } catch { return ''; } });
  const given = new URLSearchParams(query);
  const size = (key) => { const v = Number(given.get(key)); return given.has(key) && Number.isFinite(v) ? v : undefined; };
  const openings = given.getAll('o').map((o) => o.split(',').map(Number)).filter((o) => o.length === 4 && o.every(Number.isFinite)).slice(0, 12).map(([at, sill, width, height]) => ({ at, sill, width, height }));
  const values = Object.fromEntries([...given].filter(([key]) => key.startsWith('v.')).map(([key, value]) => [key.slice(2), value]));
  return { id, type, length: size('l'), width: size('b'), round: size('r'), pitch: size('h'), openings, values };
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
  const state = { item: null, family: null, type: null, values: {}, openings: wish.openings, pitch: wish.pitch ?? PITCH.usual, open: false, view: '3d', cut: { plan: 0.42, section: 0.5, along: 0.5 } };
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
  const frame = el('div', { class: 'system-frame' }, canvas, paper, zoom);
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
    const cut = CUTS[made.lie]?.[state.view];
    canvas.hidden = flat;
    zoom.hidden = flat;
    paper.hidden = !flat;
    openRow.hidden = flat || !made.layered;
    cutRow.hidden = !cut;
    if (cut) { cutInput.value = String(state.cut[state.view] * 100); cutText.textContent = cutPlace(); }
    if (!flat) { space?.show(made.solids, materials); return; }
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
      field('Lengte [mm]', size.length, LIMITS.length, (v) => { size.length = v; }), field(widthName, size.width, LIMITS.width, (v) => { size.width = v; }));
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

    const holes = lie === 'wall' ? el('fieldset', {}, el('legend', {}, 'Openingen'), ...state.openings.map((o, i) => el('div', { class: 'system-hole' },
      ...[['at', 'Plaats', [-20000, 20000]], ['width', 'Breedte', [50, 20000]], ['sill', 'Onderkant', [0, 12000]], ['height', 'Hoogte', [50, 12000]]].map(([key, label, limits]) => field(label, o[key], limits, (v) => { o[key] = v; })),
      el('button', { type: 'button', onclick: () => { state.openings.splice(i, 1); showForm(); update(); } }, 'Opening weghalen'))),
    el('div', { class: 'choice full' }, ...[['door', 'Deur toevoegen'], ['window', 'Raam toevoegen']].map(([kind, text]) => el('button', { type: 'button', onclick: () => {
      const hole = HOLES[kind];
      // Beside what is there already.
      const after = Math.max(0, ...state.openings.map((o) => o.at + o.width));
      const at = after + 500 + hole.width <= size.length ? after + 500 : Math.max(0, Math.round((size.length - hole.width) / 2));
      state.openings.push({ at, ...hole, height: Math.min(hole.height, Math.max(50, size.width - hole.sill)) });
      showForm();
      update();
    } }, text)))) : null;
    form.replaceChildren(...[surface, system, holes].filter(Boolean));
  }

  // What is in it, and the files.
  const amountsBox = el('section', {});
  function showAmounts() {
    const area = surfaceArea({ length: made.length, width: made.width, corner: made.lie === 'floor' ? rounds.floor : 0, openings: state.openings.filter(() => made.lie === 'wall').map(clipped).filter((o) => o.width > 0 && o.height > 0), lie: made.lie });
    // With its layers laid open a part of it is left out of the picture, not of the amounts.
    const all = amounts(state.open && made.layered ? build(false).solids : made.solids, materials);
    const mass = all.every((a) => a.mass !== null) ? all.reduce((sum, a) => sum + a.mass, 0) : null;
    const elements = made.modules.filter((m) => m.count > 1);
    amountsBox.replaceChildren(el('h2', {}, 'Hoeveelheden'),
      el('p', {}, `${number(area)} m²`, ...elements.map((m) => `, ${number(m.count, 0)} × ${number(m.size, 1)} mm${m.last < m.size - 0.5 ? ` (${tr('laatste')} ${number(m.last, 1)} mm)` : ''}`)),
      el('table', {}, el('thead', {}, el('tr', {}, el('th', {}, 'Materiaal'), el('th', {}, 'Volume [m³]'), el('th', {}, 'Massa [kg]'))),
        el('tbody', {}, ...all.map((a) => el('tr', {}, el('td', {}, el('a', { href: `../materials/#m/${a.id}` }, materials.get(a.id)?.name ?? a.id)), el('td', {}, number(a.volume, a.volume < 0.1 ? 4 : 3)), el('td', {}, a.mass === null ? '–' : number(a.mass, a.mass < 10 ? 2 : 0))))),
        mass === null ? null : el('tfoot', {}, el('tr', {}, el('td', {}, 'Samen'), el('td', {}, ''), el('td', {}, `${number(mass, 0)} (${number(mass / area, 1)} kg/m²)`)))),
      el('p', { class: 'small' }, 'Berekend uit het model, met een gemiddelde dichtheid per materiaal. Kleine bevestigingsmiddelen die niet in het model zitten, tellen niet mee.'));
  }
  const clipped = (o) => { const [a, b] = [Math.max(0, o.at), Math.min(made.length, o.at + o.width)]; const [c, d] = [Math.max(0, o.sill), Math.min(made.width, o.sill + o.height)]; return { at: a, sill: c, width: b - a, height: d - c }; };
  const files = downloads({
    el, tr, number, materials,
    solidsOf: () => build(false).solids,
    drawing: () => ({ result: cutDrawing(CUTS[made.lie][state.view] ? state.view : 'section'), style: {} }),
    drawn: () => true,
    about: () => ({ id: state.item.id, version: state.item.version, path: state.type.path, name: `${named(state.family.names)} ${state.type.name}`, changed: true }),
    more: [['IFCX', '3d', 'ifcx', () => {
      const whole = build(false);
      const today = new Date().toISOString().slice(0, 10);
      return JSON.stringify(systemFile(state.family, state.type.path, {
        made: whole, plain, group: state.item.system, slope: state.pitch,
        colourOf: (id) => surfaceOf(id, materials.get(id)).colour,
        materialName: (id) => materials.get(id)?.name ?? id,
        about: {
          id: state.item.id, version: state.item.version, name: `${named(state.family.names)} ${state.type.name}`, date: today, page: window.location.href,
          sizes: { length: whole.length, width: whole.width, corner: whole.lie === 'floor' ? rounds.floor : 0, radius: whole.lie === 'wall' ? rounds.wall : 0, ...(whole.tilt ? { pitch: state.pitch } : {}), openings: whole.lie === 'wall' ? state.openings : [] },
        },
      }));
    }]],
  });
  files.append(el('p', { class: 'small' }, 'Het IFCX-bestand bevat het 3D-model en het systeem als type. In Open BIM Suite open je het als model, of neem je het type over via Bibliotheek, Importeren. Het type is een vereenvoudigde vorm; alle maten staan erbij.'));

  /** The surface as it is asked for, with its layers laid open or whole. */
  const build = (open) => {
    const lie = lieOf(state.item);
    return assemble(state.family, state.type.path, { ...sizes[lie], values: state.values, corner: lie === 'floor' ? rounds.floor : 0, radius: lie === 'wall' ? rounds.wall : 0, pitch: state.pitch, openings: lie === 'wall' ? state.openings : [], open });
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
    showAmounts();
    remember();
  }
  function remember() {
    const lie = made.lie;
    const query = new URLSearchParams({ l: sizes[lie].length, b: sizes[lie].width });
    if (rounds[lie]) query.set('r', rounds[lie]);
    if (made.tilt) query.set('h', state.pitch);
    if (lie === 'wall') for (const o of state.openings) query.append('o', [o.at, o.sill, o.width, o.height].join());
    for (const [key, value] of Object.entries(state.values)) query.set(`v.${key}`, value);
    window.history.replaceState(null, '', `#/${state.item.id}/${encodeURIComponent(state.type.id)}?${query}`);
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
    document.title = `${named(family.names)} | ${tr('Systeemeditor')} | OpenAEC`;
    made = null;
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
