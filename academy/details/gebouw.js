// Twee kleine gebouwen in 3D, opengesneden zodat te zien is waar elk detail zit.
// Maten in millimeters; wanden en vloeren zijn dikker getekend dan ze zijn.
import { viewer } from '/library/viewer.js';

const COLOURS = {
  beton: [0.74, 0.74, 0.73], prefab: [0.6, 0.6, 0.6], clt: [0.87, 0.74, 0.55], steen: [0.8, 0.8, 0.79], baksteen: [0.76, 0.45, 0.35], isolatie: [0.96, 0.88, 0.5],
  gevelhout: [0.72, 0.55, 0.38], dekvloer: [0.88, 0.87, 0.84], dak: [0.32, 0.33, 0.36], kozijn: [0.95, 0.95, 0.93], ruit: [0.58, 0.79, 0.84], grond: [0.82, 0.76, 0.66],
};
const looks = new Map(Object.entries(COLOURS).map(([id, colour]) => [`gebouw/${id}`, { colour, opacity: id === 'ruit' ? 0.4 : id === 'grond' ? 0.35 : 1 }]));

const box = (material, x0, x1, y0, y1, z0, z1) => ({ kind: 'extrusion', id: `${material}-${x0}-${y0}-${z0}-${x1}`, part: material, material: `gebouw/${material}`, x0, length: x1 - x0, outline: [[y0, z0], [y1, z0], [y1, z1], [y0, z1]], holes: [] });

/** Een gevel langs x, van lagen in de diepte, met ramen erin. `layers` telt van binnen (y = 0) naar buiten. */
function facade(layers, x0, x1, z0, z1, inner, out, windows = []) {
  const parts = [];
  const inside = [...windows].sort((a, b) => a[0] - b[0]);
  let depth = 0;
  for (const [material, d] of layers) {
    const [a, b] = [inner + out * depth, inner + out * (depth + d)].sort((p, q) => p - q);
    let from = x0;
    for (const [wx0, wx1, wz0, wz1] of inside) {
      if (wx0 > from) parts.push(box(material, from, wx0, a, b, z0, z1));
      if (wz0 > z0) parts.push(box(material, wx0, wx1, a, b, z0, wz0));
      if (wz1 < z1) parts.push(box(material, wx0, wx1, a, b, wz1, z1));
      from = wx1;
    }
    if (from < x1) parts.push(box(material, from, x1, a, b, z0, z1));
    depth += d;
  }
  for (const [wx0, wx1, wz0, wz1] of inside) {
    const [a, b] = [inner + out * 150, inner + out * 260].sort((p, q) => p - q);
    parts.push(box('kozijn', wx0, wx0 + 90, a, b, wz0, wz1), box('kozijn', wx1 - 90, wx1, a, b, wz0, wz1), box('kozijn', wx0 + 90, wx1 - 90, a, b, wz0, wz0 + 90), box('kozijn', wx0 + 90, wx1 - 90, a, b, wz1 - 90, wz1));
    parts.push(box('ruit', wx0 + 90, wx1 - 90, a + 40, a + 70, wz0 + 90, wz1 - 90));
  }
  return parts;
}
/** Een kopgevel langs y; `layers` telt van binnen naar buiten. */
const gable = (layers, x, out, y0, y1, z0, z1) => { let depth = 0; return layers.map(([material, d]) => { const [a, b] = [x + out * depth, x + out * (depth + d)].sort((p, q) => p - q); depth += d; return box(material, a, b, y0, y1, z0, z1); }); };

/** Drie rijwoningen in kalkzandsteen. Van de voorste is de voorkant weggesneden. */
function rowHouses() {
  const [W, D, CUT] = [5400, 9000, 4300];
  const wall = [['steen', 130], ['isolatie', 200], ['baksteen', 110]];
  const out = [box('grond', -1400, 3 * W + 1400, CUT, D + 1400, -900, -120), box('grond', W, 3 * W + 1400, -1400, CUT, -900, -120)];
  const levels = [[-200, 0], [2800, 3000], [5800, 6000]];
  for (const k of [0, 1, 2]) {
    const [x0, x1, front] = [k * W + (k ? 50 : 0), (k + 1) * W - (k < 2 ? 50 : 0), k ? 0 : CUT];
    for (const [i, [z0, z1]] of levels.entries()) { out.push(box('prefab', x0, x1, front, D, z0, z1)); out.push(i < 2 ? box('dekvloer', x0 + 150, x1 - 150, front, D, z1, z1 + 80) : box('isolatie', x0, x1, front, D, z1, z1 + 220)); }
    out.push(box('dak', x0, x1, front, D, 6220, 6260), box('isolatie', x0 + 200, x1 - 200, front, D, -380, -200));
    for (const [z0, z1] of [[0, 2800], [3000, 5800]]) {
      if (k) out.push(box('steen', x0, x0 + 150, front, D, z0, z1));
      if (k < 2) out.push(box('steen', x1 - 150, x1, front, D, z0, z1));
    }
    const windows = [[k * W + 1500, k * W + 3900, 900, 2500], [k * W + 1500, k * W + 3900, 3900, 5500]];
    for (const [z0, z1, some] of [[-200, 2900, windows.slice(0, 1)], [2900, 6500, windows.slice(1)]]) {
      if (k) out.push(...facade(wall, k * W, (k + 1) * W, z0, z1, 0, -1, some));
      out.push(...facade(wall, k * W, (k + 1) * W, z0, z1, D, 1, some));
    }
  }
  out.push(...gable(wall, 0, -1, CUT, D, -200, 6500), ...gable(wall, 3 * W, 1, 0, D, -200, 6500));
  for (const x of [-100, W, 2 * W, 3 * W + 100]) {
    const front = x > 0 ? 0 : CUT;
    out.push(box('beton', x - 260, x + 260, front, D, -900, -380));
    for (const y of [front + 260, D - 260]) out.push(box('prefab', x - 145, x + 145, y - 145, y + 145, -2300, -900));
  }
  out.push(box('beton', W + 260, 3 * W, -300, 200, -900, -200));
  return { solids: out, marks: [
    ['fundering-ks-langsgevel', [W, -100, -250]], ['fundering-ks-kopgevel', [-100, CUT, -250]], ['fundering-ks-woningscheiding', [W, CUT, -250]],
    ['verdiepingsvloer-ks-langsgevel', [W, -100, 2900]], ['verdiepingsvloer-ks-woningscheiding', [W, CUT, 2900]],
    ['kozijn-ks-onderdorpel', [2.5 * W, -300, 900]], ['kozijn-ks-bovendorpel', [2.5 * W, -300, 2500]], ['kozijn-ks-stijl', [W + 3900, -300, 4700]],
    ['gevelhoek-ks', [3 * W + 200, -300, 4200]], ['dakrand-ks', [2.1 * W, -200, 6400]],
  ] };
}

/** Een klein appartementengebouw in CLT en HSB, met een galerij en een trappenhuis. */
function apartments() {
  const [W, D, CUT, H] = [6400, 9000, 4300, 3000];
  const hsb = [['clt', 60], ['isolatie', 260], ['gevelhout', 80]];
  const solid = [['clt', 170], ['isolatie', 220], ['gevelhout', 80]];
  const END = 2 * W + 3200;
  const out = [box('grond', -1400, END + 1400, CUT, D + 1400, -900, -120), box('grond', W, END + 1400, -1900, CUT, -900, -120)];
  const floors = [0, 1, 2, 3];
  for (const k of [0, 1]) {
    const [x0, x1, front] = [k * W + (k ? 40 : 0), (k + 1) * W - 40, k ? 0 : CUT];
    for (const f of floors) {
      const z = f * H;
      if (f === 0) { out.push(box('beton', x0 - (k ? 80 : 0), x1 + 80, front, D, -240, 0), box('isolatie', x0 + 250, x1 - 250, front, D, -400, -240)); } else out.push(box('clt', x0, x1, front, D, z - 220, z));
      if (f < 3) out.push(box('dekvloer', x0 + 200, x1 - 200, front, D, z, z + 170)); else out.push(box('isolatie', x0, x1, front, D, z, z + 260), box('dak', x0, x1, front, D, z + 260, z + 300));
      if (f === 3) continue;
      if (k) out.push(box('isolatie', x0, x0 + 150, front, D, z, z + H - 220)); else out.push(box('isolatie', x1 - 150, x1, front, D, z, z + H - 220));
      if (k) out.push(box('isolatie', x1 - 150, x1, front, D, z, z + H - 220));
      const windows = [[k * W + 1000, k * W + 2600, z + 1000, z + 2600], [k * W + 3900, k * W + 5000, z + 220, z + 2600]];
      const top = f === 2 ? 3 * H + 560 : z + H - 110;
      if (k) out.push(...facade(hsb, W, 2 * W, f ? z - 110 : 0, top, 0, -1, windows));
      out.push(...facade(hsb, k * W, (k + 1) * W, f ? z - 110 : 0, top, D, 1, windows.slice(0, 1)));
      // De galerij is de CLT-vloer die naar buiten doorloopt, met een laag tegels.
      if (k && f) out.push(box('clt', W, END, -1800, -400, z - 220, z), box('isolatie', W, END, -1800, -400, z, z + 60), box('beton', W, END, -1800, -400, z + 100, z + 150));
    }
  }
  out.push(...gable(solid, 0, -1, CUT, D, 0, 3 * H + 560));
  // Het trappenhuis: een betonwand tegen de woning en een CLT-wand aan het eind.
  for (const f of floors) if (f) out.push(box('clt', 2 * W + 260, END, 0, D, f * H - 220, f * H));
  out.push(box('beton', 2 * W + 260, END, 0, D, -240, 0), box('prefab', 2 * W, 2 * W + 220, 0, D, 0, 3 * H), ...gable(solid, END, 1, 0, D, 0, 3 * H + 560), ...facade(solid, 2 * W, END, 0, 3 * H + 560, 0, -1, [1, 2, 0].map((f) => [2 * W + 1100, 2 * W + 2300, f * H + 300, f * H + 2500]).slice(0, 1)), box('isolatie', 2 * W, END, 0, D, 3 * H, 3 * H + 260), box('dak', 2 * W, END, 0, D, 3 * H + 260, 3 * H + 300));
  for (const x of [-100, W, 2 * W + 100, END + 100]) out.push(box('beton', x - 260, x + 260, x > 0 ? 0 : CUT, D, -900, -240));
  out.push(box('beton', W + 260, END, -350, 200, -900, -240));
  return { solids: out, marks: [
    ['fundering-hsb-gevel', [1.5 * W, -400, -100]], ['fundering-clt-gevel', [-100, CUT, -100]], ['fundering-woningscheiding', [W, CUT, -100]],
    ['verdiepingsvloer-hsb-gevel', [W, -100, H - 100]], ['galerij-clt', [W, -1200, 2 * H - 100]], ['vloer-langs-betonwand', [2 * W, 0, H + 700]],
    ['kozijn-hsb-gevel', [W + 2600, -350, 1900]], ['gevelhoek-clt-hsb', [-300, D, 1.5 * H]], ['vloer-tussen-kozijnen', [W + 1800, -350, H - 300]], ['galerij-kozijn', [W + 4450, -350, 2 * H + 220]],
    ['woningscheiding-hsb', [W, CUT, H - 100]], ['dak-woningscheiding', [W, CUT, 3 * H + 100]], ['dak-trappenhuis', [2 * W + 100, 0, 3 * H + 200]],
    ['dakrand-clt', [-150, 0.8 * D, 3 * H + 500]], ['dakrand-kozijn', [W + 1800, -300, 3 * H + 400]],
  ] };
}

export const BUILDINGS = { rijwoningen: rowHouses, appartementen: apartments };

/**
 * Toont een gebouw met een nummer bij elke plek. `number` geeft het nummer en de naam bij een detail.
 * Geeft null als de browser geen 3D kan tonen.
 */
export function building(stage, which, label, number) {
  const canvas = document.createElement('canvas');
  canvas.tabIndex = 0;
  canvas.setAttribute('aria-label', label);
  stage.replaceChildren(canvas);
  const view = viewer(canvas, [0, 0], [0.62, -0.42]);
  if (!view) return null;
  const { solids, marks } = BUILDINGS[which]();
  const pins = marks.flatMap(([id, at]) => {
    const own = number(id);
    if (!own) return [];
    const pin = document.createElement('a');
    pin.className = 'dt-pin';
    pin.href = `#/${id}`;
    pin.dataset.detail = id;
    pin.textContent = own.number;
    pin.title = own.name;
    pin.setAttribute('aria-label', `${own.number}, ${own.name}`);
    const [dot, stem] = [document.createElement('i'), document.createElement('b')];
    dot.className = 'dt-dot';
    stem.className = 'dt-stem';
    stage.append(stem, dot, pin);
    return [{ pin, dot, stem, at }];
  });
  // Nummers die over elkaar vallen schuiven uit elkaar; een lijntje wijst naar de plek.
  const arrange = () => {
    const placed = [];
    for (const p of pins.map((x) => ({ ...x, spot: view.place(x.at) })).sort((a, b) => a.spot[1] - b.spot[1])) {
      const [x, y] = p.spot;
      const [w, h] = [p.pin.offsetWidth + 6, p.pin.offsetHeight + 4];
      let best = null;
      for (let r = 26; r < 150 && !best; r += 10) for (const turn of [-90, -60, -120, -30, -150, 0, 180, 60, 120, 90]) {
        const c = [x + 1.35 * r * Math.cos((turn * Math.PI) / 180), y + r * Math.sin((turn * Math.PI) / 180)];
        if (placed.every((q) => Math.abs(q[0] - c[0]) > (q[2] + w) / 2 || Math.abs(q[1] - c[1]) > (q[3] + h) / 2)) { best = c; break; }
      }
      const [cx, cy] = best ?? [x, y - 26];
      placed.push([cx, cy, w, h]);
      p.pin.style.transform = `translate(${cx}px, ${cy}px) translate(-50%, -50%)`;
      p.dot.style.transform = `translate(${x}px, ${y}px) translate(-50%, -50%)`;
      p.stem.style.width = `${Math.hypot(cx - x, cy - y)}px`;
      p.stem.style.transform = `translate(${x}px, ${y}px) rotate(${Math.atan2(cy - y, cx - x)}rad)`;
    }
  };
  view.follow(arrange);
  view.show(solids, looks);
  const home = () => { view.reset(); if (canvas.clientWidth > 1.2 * canvas.clientHeight) view.zoomBy(1.4); };
  home();
  // Met alleen het scrollwiel schuift de pagina; met Ctrl erbij zoomt het gebouw.
  stage.addEventListener('wheel', (event) => { if (!event.ctrlKey && !event.metaKey) event.stopPropagation(); }, { capture: true });
  return { home };
}
