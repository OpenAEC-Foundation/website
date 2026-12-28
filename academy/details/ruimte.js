// De bediening van een 3D-model: een kubus rechtsboven om een aanzicht te kiezen, en
// een sectionbox met grepen om het model door te snijden. Het detail en het gebouw
// gebruiken allebei dit bestand; het tekenen en het snijden zelf doet de viewer.

const QUARTER = Math.PI / 2;
const [HALF, BAND] = [27, 0.56];
// Een greep staat zo ver buiten de box; dichter dan dit op elkaar komen twee kanten niet.
const [OUT, THIN] = [24, 0.01];

const svg = (tag, attributes = {}, ...children) => {
  const element = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
  element.append(...children);
  return element;
};

/** De zes kanten: waar hij naar wijst, en wat er rechts en boven is als je er recht op kijkt. */
export const SIDES = [
  { id: 'voor', out: [0, -1, 0], right: [1, 0, 0], up: [0, 0, 1], names: ['Voor', 'Front'] },
  { id: 'achter', out: [0, 1, 0], right: [-1, 0, 0], up: [0, 0, 1], names: ['Achter', 'Back'] },
  { id: 'links', out: [-1, 0, 0], right: [0, -1, 0], up: [0, 0, 1], names: ['Links', 'Left'] },
  { id: 'rechts', out: [1, 0, 0], right: [0, 1, 0], up: [0, 0, 1], names: ['Rechts', 'Right'] },
  { id: 'boven', out: [0, 0, 1], right: [1, 0, 0], up: [0, 1, 0], names: ['Boven', 'Top'] },
  { id: 'onder', out: [0, 0, -1], right: [1, 0, 0], up: [0, -1, 0], names: ['Onder', 'Bottom'] },
];

/** Een punt zoals je het ziet: naar rechts, naar boven en naar de kijker toe. */
export const seen = ([across, up], [x, y, z]) => {
  const [ca, sa, cb, sb] = [Math.cos(across), Math.sin(across), Math.cos(up), Math.sin(up)];
  const deep = sa * x + ca * y;
  return [ca * x - sa * y, cb * z - sb * deep, -sb * z - cb * deep];
};

/** De draaiing waarbij je vanuit deze richting naar het model kijkt. Recht van boven staat de voorkant onderaan. */
export const towards = ([x, y, z]) => {
  const flat = Math.hypot(x, y);
  return [flat < 1e-9 ? 0 : Math.atan2(-x, -y), -Math.atan2(z, flat)];
};

/** Een schuif van een kant van de box, binnen het model en niet voorbij de overkant. */
export const pushed = (box, axis, end, value) => box.map((side, i) => (i !== axis ? [...side]
  : end ? [side[0], Math.min(1, Math.max(side[0] + THIN, value))] : [Math.max(0, Math.min(side[1] - THIN, value)), side[1]]));

const whole = () => [[0, 1], [0, 1], [0, 1]];

/** De kubus. `front` is hoe ver de voorkant van het model gedraaid ligt ten opzichte van −y. */
function cube(view, { english, front, home }) {
  const word = (nl, en) => (english ? en : nl);
  const root = svg('svg', { class: 'dt-cube', viewBox: '-50 -50 100 100', role: 'group', 'aria-label': word('Kijkrichting', 'View direction') });
  const cells = [];
  const faces = SIDES.map((side) => {
    const [name] = [side.names[english ? 1 : 0]];
    const group = svg('g', { class: `dt-cube-side dt-cube-${side.id}` });
    const steps = [-1, -BAND, BAND, 1];
    for (const u of [-1, 0, 1]) for (const v of [-1, 0, 1]) {
      const to = [0, 1, 2].map((k) => side.out[k] + u * side.right[k] + v * side.up[k]);
      const middle = !u && !v;
      const cell = svg('polygon', { class: 'dt-cube-cell', 'data-to': to.join(), ...(middle ? { role: 'button', tabindex: '0', 'aria-label': word(`Aanzicht ${name.toLowerCase()}`, `${name} view`) } : {}) });
      cells.push({ cell, side, corners: [[u, v], [u + 1, v], [u + 1, v + 1], [u, v + 1]].map(([i, j]) => [steps[i + 1], steps[j + 1]]) });
      group.append(cell);
    }
    const edge = svg('polygon', { class: 'dt-cube-edge' });
    const text = svg('text', { class: 'dt-cube-name', 'text-anchor': 'middle', 'dominant-baseline': 'central', 'font-size': 14.5 }, name);
    group.append(edge, text);
    root.append(group);
    return { side, group, edge, text };
  });
  // Recht op een kant zie je de buren niet; vier driehoekjes brengen je erheen.
  const nexts = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([u, v]) => {
    const tip = svg('polygon', { class: 'dt-cube-next', role: 'button', tabindex: '0', points: [[41, 0], [34, -6.5], [34, 6.5]].map(([a, b]) => `${u * a - v * b},${-v * a - u * b}`).join(' ') });
    root.append(tip);
    return { tip, u, v };
  });

  const now = () => { const [across, up] = view.camera().turn; return [across + front, up]; };
  const go = (to) => { const [across, up] = towards(to); view.turnTo(across - front, up); };
  const update = () => {
    const turn = now();
    const flat = (p) => { const [x, y] = seen(turn, p); return [HALF * x, -HALF * y]; };
    const on = ({ out, right, up }, u, v) => flat([0, 1, 2].map((k) => out[k] + u * right[k] + v * up[k]));
    const points = (list) => list.map((p) => p.map((n) => n.toFixed(2)).join()).join(' ');
    let straight = null;
    for (const { side, group, edge, text } of faces) {
      const facing = seen(turn, side.out)[2];
      group.style.display = facing > 0.02 ? '' : 'none';
      if (facing <= 0.02) continue;
      if (facing > 0.9995) straight = side;
      edge.setAttribute('points', points([[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([u, v]) => on(side, u, v))));
      const [r, t, c] = [flat(side.right), flat(side.up), flat(side.out)];
      text.setAttribute('transform', `matrix(${[r[0], r[1], -t[0], -t[1]].map((n) => (n / HALF).toFixed(4)).join(' ')} ${c[0].toFixed(2)} ${c[1].toFixed(2)})`);
      // Schuin van opzij is de naam niet meer te lezen.
      text.style.opacity = facing > 0.24 ? 1 : 0;
    }
    for (const { cell, side, corners } of cells) cell.setAttribute('points', points(corners.map(([u, v]) => on(side, u, v))));
    for (const { tip, u, v } of nexts) {
      tip.style.display = straight ? '' : 'none';
      if (!straight) continue;
      const to = SIDES.find(({ out }) => { const [x, y] = seen(turn, out); return Math.hypot(x - u, y - v) < 0.1; });
      // Tijdens het draaien om de as staat een buur even schuin; dan is er geen driehoekje.
      if (!to) { tip.style.display = 'none'; continue; }
      tip.dataset.to = to.out.join();
      tip.setAttribute('aria-label', word(`Aanzicht ${to.names[0].toLowerCase()}`, `${to.names[1]} view`));
    }
  };
  view.follow(update);

  const target = (node) => node.closest?.('[data-to]')?.dataset.to ?? null;
  const light = (to) => { for (const { cell } of cells) cell.classList.toggle('dt-on', cell.dataset.to === to); };
  let held = null;
  root.addEventListener('pointerdown', (event) => {
    if (event.button) return;
    held = { to: target(event.target), x: event.clientX, y: event.clientY, moved: false };
    root.setPointerCapture(event.pointerId);
  });
  root.addEventListener('pointermove', (event) => {
    if (!held) { light(target(event.target)); return; }
    const [dx, dy] = [event.clientX - held.x, event.clientY - held.y];
    if (!held.moved && Math.hypot(dx, dy) < 4) return;
    // Slepen draait het model mee met de kubus.
    if (!held.moved) { held.moved = true; light(null); }
    [held.x, held.y] = [event.clientX, event.clientY];
    view.rotate(dx * 0.02, dy * 0.02);
  });
  root.addEventListener('pointerup', () => {
    if (held && !held.moved && held.to) go(held.to.split(',').map(Number));
    held = null;
  });
  root.addEventListener('pointercancel', () => { held = null; });
  root.addEventListener('pointerleave', () => light(null));
  root.addEventListener('keydown', (event) => {
    const step = { ArrowLeft: [-0.12, 0], ArrowRight: [0.12, 0], ArrowUp: [0, -0.12], ArrowDown: [0, 0.12] }[event.key];
    const to = event.key === 'Enter' || event.key === ' ' ? target(event.target) : null;
    if (!step && !to) return;
    event.preventDefault();
    if (step) view.rotate(...step); else go(to.split(',').map(Number));
  });

  const label = word('Beginstand', 'Reset view');
  const back = document.createElement('button');
  back.type = 'button';
  back.className = 'dt-cube-home';
  back.title = label;
  back.setAttribute('aria-label', label);
  back.append(svg('svg', { viewBox: '0 0 20 20', 'aria-hidden': 'true' }, svg('path', { d: 'M3 10 10 3.5 17 10M5 8.6V16.5H15V8.6', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.8, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' })));
  back.addEventListener('click', home);
  const holder = document.createElement('div');
  holder.className = 'dt-cube-place';
  holder.append(back, root);
  return holder;
}

/** De omtrek van de box en een greep op elke kant. `changed` krijgt de box na elke schuif, of null als hij uit is. */
function sectionBox(host, view, { english, front, sizes, changed }) {
  const word = (nl, en) => (english ? en : nl);
  const root = svg('svg', { class: 'dt-box' });
  root.style.display = 'none';
  const lines = [0, 1, 2].flatMap((axis) => [[0, 0], [1, 0], [0, 1], [1, 1]].map(([p, q]) => {
    const [u, v] = [(axis + 1) % 3, (axis + 2) % 3];
    const line = svg('line', { class: 'dt-box-line' });
    root.append(line);
    return { line, axis, sides: [[u, p], [v, q]], ends: [0, 1].map((e) => { const at = [0, 0, 0]; at[axis] = e; at[u] = p; at[v] = q; return at; }) };
  }));
  let box = null;
  let waiting = 0;
  let last = null;

  /** De naam van een kant zoals die op de kubus staat. */
  const nameOf = (axis, end) => {
    const out = [0, 0, 0];
    out[axis] = end ? 1 : -1;
    const [x, y, z] = seen([-front, 0], out);
    // Vanaf de voorkant gezien: rechts, omhoog en naar de kijker.
    const side = Math.abs(x) > 0.5 ? (x > 0 ? 'rechts' : 'links') : Math.abs(y) > 0.5 ? (y > 0 ? 'boven' : 'onder') : z > 0 ? 'voor' : 'achter';
    return SIDES.find((s) => s.id === side).names[english ? 1 : 0];
  };
  const grips = [0, 1, 2].flatMap((axis) => [0, 1].map((end) => {
    const name = nameOf(axis, end);
    const grip = svg('g', { class: 'dt-box-grip', role: 'slider', tabindex: '0', 'aria-label': word(`Sectionbox, kant ${name.toLowerCase()}`, `Section box, ${name.toLowerCase()} side`), 'aria-valuemin': 0, 'aria-valuemax': 100, 'data-side': name },
      svg('circle', { class: 'dt-box-touch', r: 22 }), svg('circle', { class: 'dt-box-dot', r: 12 }),
      svg('path', { class: 'dt-box-arrow', d: 'M-7.5 0H7.5M-4 -3.5 -7.5 0 -4 3.5M4 -3.5 7.5 0 4 3.5' }));
    root.append(grip);
    return { grip, axis, end };
  }));
  const text = svg('text', { class: 'dt-box-size', 'text-anchor': 'middle' });
  root.append(text);

  const at = (part) => { const { middle, reach } = view.extent(); return view.place(part.map((v, k) => middle[k] + (2 * v - 1) * reach[k])); };
  /** Hoe het scherm meeschuift als een kant van het begin naar het eind van het model gaat. */
  const track = (axis) => {
    const [from, to] = [0, 1].map((e) => { const p = [0.5, 0.5, 0.5]; p[axis] = e; return at(p); });
    return [to[0] - from[0], to[1] - from[1]];
  };
  const spots = () => grips.map(({ axis, end }) => {
    const middle = box.map(([a, b]) => (a + b) / 2);
    middle[axis] = box[axis][end];
    const [x, y] = at(middle);
    const [dx, dy] = track(axis);
    const length = Math.hypot(dx, dy);
    const way = (end ? 1 : -1) / (length || 1);
    return { x: x + dx * way * OUT, y: y + dy * way * OUT, turn: (Math.atan2(dy, dx) * 180) / Math.PI, length };
  });

  const update = () => {
    if (!box) return;
    const [width, height] = [host.clientWidth, host.clientHeight];
    root.setAttribute('viewBox', `0 0 ${width} ${height}`);
    const turn = view.camera().turn;
    const shows = (axis, end) => { const out = [0, 0, 0]; out[axis] = end ? 1 : -1; return seen(turn, out)[2] > 1e-6; };
    for (const { line, sides, ends } of lines) {
      const [from, to] = ends.map((e) => at(e.map((k, axis) => box[axis][k])));
      for (const [name, value] of [['x1', from[0]], ['y1', from[1]], ['x2', to[0]], ['y2', to[1]]]) line.setAttribute(name, value.toFixed(1));
      line.classList.toggle('dt-far', !sides.some(([axis, end]) => shows(axis, end)));
    }
    spots().forEach(({ x, y, turn: angle, length }, i) => {
      const { grip, axis, end } = grips[i];
      // Een kant die je recht aankijkt kun je niet verschuiven.
      grip.style.display = length < 40 ? 'none' : '';
      grip.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${angle.toFixed(1)})`);
      grip.setAttribute('aria-valuenow', Math.round(100 * box[axis][end]));
    });
    const own = grips.findIndex(({ grip }) => grip === last);
    text.style.display = sizes && own >= 0 ? '' : 'none';
    if (own < 0) return;
    const { axis } = grips[own];
    const size = Math.round((box[axis][1] - box[axis][0]) * 2 * view.extent().reach[axis]);
    text.textContent = `${size.toLocaleString(english ? 'en' : 'nl')} mm`;
    const { x, y } = spots()[own];
    text.setAttribute('x', Math.max(40, Math.min(width - 40, x)));
    text.setAttribute('y', y > 48 ? y - 22 : y + 34);
  };
  view.follow(update);

  // Snijden kost bij een groot model tijd: hooguit één keer per beeld.
  const apply = () => { waiting ||= requestAnimationFrame(() => { waiting = 0; view.section(box); }); };
  const push = (axis, end, value) => { box = pushed(box, axis, end, value); changed(box); apply(); };
  const show = (grip) => { last = grip; update(); };
  for (const { grip, axis, end } of grips) {
    let held = null;
    // Met een vinger schuift de kant, niet de pagina.
    grip.addEventListener('touchstart', (event) => event.preventDefault(), { passive: false });
    grip.addEventListener('pointerdown', (event) => {
      if (event.button) return;
      event.preventDefault();
      grip.setPointerCapture(event.pointerId);
      grip.focus({ preventScroll: true });
      held = { x: event.clientX, y: event.clientY, value: box[axis][end], track: track(axis) };
      show(grip);
    });
    grip.addEventListener('pointermove', (event) => {
      if (!held) return;
      const [dx, dy] = held.track;
      push(axis, end, held.value + ((event.clientX - held.x) * dx + (event.clientY - held.y) * dy) / (dx * dx + dy * dy));
    });
    for (const name of ['pointerup', 'pointercancel']) grip.addEventListener(name, () => { held = null; });
    grip.addEventListener('dblclick', () => push(axis, end, end));
    grip.addEventListener('focus', () => show(grip));
    grip.addEventListener('blur', () => show(null));
    grip.addEventListener('keydown', (event) => {
      const step = (event.shiftKey ? 0.1 : 0.01) * ({ ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[event.key] ?? 0);
      const value = event.key === 'Home' ? 0 : event.key === 'End' ? 1 : step ? box[axis][end] + step : null;
      if (value === null) return;
      event.preventDefault();
      push(axis, end, value);
    });
  }

  /** Past de box met zijn grepen niet in beeld, dan gaat het model net zo ver weg tot hij past. */
  const fit = () => {
    const [width, height] = [host.clientWidth, host.clientHeight];
    const points = () => [...lines.flatMap(({ ends }) => ends.map((e) => at(e))), ...spots().filter((s) => s.length >= 40).map(({ x, y }) => [x, y])];
    if (points().every(([x, y]) => x > 14 && y > 14 && x < width - 14 && y < height - 14)) return;
    const { turn } = view.camera();
    view.aim({ turn, zoom: 1, shift: [0, 0] });
    const zoom = Math.min(...lines.flatMap(({ ends }) => ends.map((e) => at(e))).map(([x, y]) => Math.min((width / 2 - OUT - 18) / Math.max(1, Math.abs(x - width / 2)), (height / 2 - OUT - 18) / Math.max(1, Math.abs(y - height / 2)))));
    view.aim({ turn, zoom, shift: [0, 0] });
  };
  const set = (next) => {
    box = next;
    last = null;
    root.style.display = box ? '' : 'none';
    changed(box);
    view.section(box);
  };
  return { root, set, fit, on: () => Boolean(box) };
}

/**
 * Zet de kubus en de sectionbox op een model. `host` is het vak om het canvas heen; `box` is een box van eerder.
 * Met `sizes` staat bij het slepen de maat van de box erbij.
 */
export function navigation(host, view, { english = false, front = 0, sizes = false, box = null, home = view.reset, changed = () => {} } = {}) {
  const section = sectionBox(host, view, { english, front, sizes, changed });
  host.append(section.root, cube(view, { english, front, home }));
  if (box) section.set(box);
  return {
    /** Aan rond het hele model, of uit. */
    section: (on) => { section.set(on ? whole() : null); if (on) section.fit(); },
    sectioned: section.on,
  };
}

/** De knoppen voor de sectionbox. `current` geeft de bediening van het model dat nu in beeld is. */
export function boxButtons(english, current, attributes = {}) {
  const make = (text) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = text;
    for (const [name, value] of Object.entries(attributes)) button.setAttribute(name, value);
    return button;
  };
  const [toggle, whole_] = [make(english ? 'Section box' : 'Sectionbox'), make(english ? 'Reset box' : 'Box herstellen')];
  const sync = () => {
    const on = Boolean(current()?.sectioned());
    toggle.setAttribute('aria-pressed', String(on));
    whole_.hidden = !on;
  };
  toggle.addEventListener('click', () => { current()?.section(!current().sectioned()); sync(); });
  whole_.addEventListener('click', () => current()?.section(true));
  sync();
  return { nodes: [toggle, whole_], sync };
}
