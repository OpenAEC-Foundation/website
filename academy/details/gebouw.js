// Drie kleine gebouwen in 3D, opengesneden zodat te zien is waar elk detail zit.
// Maten in millimeters; sommige lagen zijn dikker getekend dan ze zijn.
import { viewer } from '/library/viewer.js';

const COLOURS = {
  // Nieuw staal in de kleur van menie, zodat het opvalt.
  menie: [0.74, 0.24, 0.14],
  // Verbouw: wat er al staat is lichtgrijs, met een zweem van het materiaal.
  bestaand: [0.88, 0.87, 0.85], bestaandsteen: [0.83, 0.77, 0.74], oudhout: [0.83, 0.78, 0.7], oudprefab: [0.74, 0.74, 0.74], oudbeton: [0.83, 0.83, 0.82],
  beton: [0.74, 0.74, 0.73], prefab: [0.6, 0.6, 0.6], clt: [0.87, 0.74, 0.55], steen: [0.9, 0.9, 0.87], gietwerk: [0.62, 0.63, 0.64], plaat: [0.8, 0.63, 0.4], baksteen: [0.76, 0.45, 0.35], isolatie: [0.96, 0.88, 0.5],
  gevelhout: [0.72, 0.55, 0.38], dekvloer: [0.88, 0.87, 0.84], dak: [0.32, 0.33, 0.36], kozijn: [0.95, 0.95, 0.93], ruit: [0.58, 0.79, 0.84], grond: [0.82, 0.76, 0.66],
  metselwerk: [0.64, 0.33, 0.23], trasraam: [0.42, 0.26, 0.22], dakpan: [0.33, 0.34, 0.37], lat: [0.8, 0.66, 0.46], zink: [0.62, 0.65, 0.68], staal: [0.35, 0.42, 0.52], deur: [0.2, 0.33, 0.3], gevelplaat: [0.42, 0.46, 0.48], tegel: [0.7, 0.69, 0.66],
};
const looks = new Map(Object.entries(COLOURS).map(([id, colour]) => [`gebouw/${id}`, { colour, opacity: id === 'ruit' ? 0.4 : id === 'grond' ? 0.35 : 1 }]));

const box = (material, x0, x1, y0, y1, z0, z1) => ({ kind: 'extrusion', id: `${material}-${x0}-${y0}-${z0}-${x1}`, part: material, material: `gebouw/${material}`, x0, length: x1 - x0, outline: [[y0, z0], [y1, z0], [y1, z1], [y0, z1]], holes: [] });

/** Een vorm in het vlak y-z, over een lengte in x. De punten mogen in beide richtingen rondlopen. */
function shape(material, x0, x1, points) {
  const area = points.reduce((sum, [a, b], i) => { const [c, d] = points[(i + 1) % points.length]; return sum + a * d - c * b; }, 0);
  return { kind: 'extrusion', id: `${material}-${x0}-${points[0].map(Math.round).join('-')}-${Math.round(x1)}`, part: material, material: `gebouw/${material}`, x0, length: x1 - x0, outline: area > 0 ? points : [...points].reverse(), holes: [] };
}

/** Een stuk van een groter vlak: zonder omtrek, zodat er geen naden over de gevel lopen. */
const seamless = (solid) => ({ ...solid, seamless: true });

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

/**
 * Een raam of deur in een spouwmuur: een houten kozijn met glas of een dichte deur, een
 * rollaag erboven en een raamdorpel eronder. `y` is de binnenkant van de gevel, `out` de kant naar buiten.
 */
function opening(x0, x1, z0, z1, y, out, { door = false, split = 1 } = {}) {
  const deep = (material, a, b, c, d, e, f) => { const [p, q] = [y + out * c, y + out * d].sort((m, n) => m - n); return box(material, a, b, p, q, e, f); };
  const parts = [deep('trasraam', x0 - 100, x1 + 100, 330, 446, z1, z1 + 210)];
  if (!door) parts.push(deep('beton', x0 - 40, x1 + 40, 300, 500, z0 - 70, z0));
  parts.push(deep('kozijn', x0, x0 + 80, 170, 300, z0, z1), deep('kozijn', x1 - 80, x1, 170, 300, z0, z1), deep('kozijn', x0 + 80, x1 - 80, 170, 300, z0, z0 + 80), deep('kozijn', x0 + 80, x1 - 80, 170, 300, z1 - 80, z1));
  const step = (x1 - x0 - 80) / split;
  for (let i = 0; i < split; i += 1) {
    const [a, b] = [x0 + 80 + i * step, x0 + (i + 1) * step];
    if (i) parts.push(deep('kozijn', a - 80, a, 170, 300, z0 + 80, z1 - 80));
    if (door) parts.push(deep('deur', a, b, 200, 250, z0 + 80, z1 - 80), deep('ruit', a + 180, b - 180, 250, 262, z1 - 900, z1 - 260)); else parts.push(deep('ruit', a, b, 220, 245, z0 + 80, z1 - 80));
  }
  return parts;
}
/** Wat er per bouwsysteem draagt: het materiaal van de wand en van de verdiepingsvloer, en de dikte van het binnenblad. */
const SYSTEMS = {
  kalkzandsteen: { wall: 'steen', floor: 'prefab', leaf: 130 },
  gietbouw: { wall: 'gietwerk', floor: 'gietwerk', leaf: 130 },
  // Een HSB-wand is een dunne plaat met isolatie tussen de stijlen.
  hsb: { wall: 'plaat', floor: 'lat', leaf: 40, timber: true },
  clt: { wall: 'clt', floor: 'clt', leaf: 130 },
};
/** De drie lagen van een gevel met metselwerk: binnenblad, isolatie en buitenblad. */
const layersOf = ({ wall, leaf }) => [[wall, leaf], ['isolatie', 330 - leaf], ['metselwerk', 110]];
/** Die lagen elk met een eigen bovenkant, om de openingen heen. */
function brickWall(CAVITY_WALL, x0, x1, z0, tops, y, out, holes, [left, right] = [false, false]) {
  // Op een hoek lopen isolatie en metselwerk door tot tegen de lagen van de andere gevel.
  const past = [0, CAVITY_WALL[0][1], 330];
  return CAVITY_WALL.flatMap(([material], i) => {
    const [from, to] = [x0 - (left ? past[i] : 0), x1 + (right ? past[i] : 0)];
    const [a, b] = [y + out * past[i], y + out * (past[i] + CAVITY_WALL[i][1])].sort((p, q) => p - q);
    const stops = [...new Set([from, to, ...holes.flatMap((h) => [h[0], h[1]])])].sort((p, q) => p - q);
    return stops.slice(1).flatMap((right_, n) => {
      const parts = [];
      let foot = z0;
      for (const [, , low, high] of holes.filter((h) => h[0] < right_ && h[1] > stops[n]).sort((p, q) => p[2] - q[2])) { if (low > foot) parts.push(seamless(box(material, stops[n], right_, a, b, foot, low))); foot = high; }
      return [...parts, seamless(box(material, stops[n], right_, a, b, foot, tops[i]))];
    });
  });
}

/**
 * Drie rijwoningen in een van de bouwsystemen, met een pannendak, een dakkapel, een aanbouw en een
 * garage met een plat dak. Van de voorste woning is de voorkant weggesneden.
 */
function rowHouses(system = 'kalkzandsteen') {
  const build = SYSTEMS[system];
  const CAVITY_WALL = layersOf(build);
  const cavityWall = (...rest) => brickWall(CAVITY_WALL, ...rest);
  const [W, D, CUT, EAVES] = [5400, 9000, 4300, 5700];
  const [TAN, UP] = [Math.tan((40 * Math.PI) / 180), 1 / Math.cos((40 * Math.PI) / 180)];
  const END = 3 * W;
  const out = [];
  // Hoogte van de onderkant van het dak boven een plek in de diepte.
  const under = (y) => EAVES + 330 + Math.min(y, D - y) * TAN;
  const thick = 300 * UP;

  /** Een strook van het dak tussen x0 en x1, van y0 (laag) tot y1 (hoog); `back` is het achterdakvlak. */
  const roof = (x0, x1, y0, y1, back = false) => {
    const side = (y) => (back ? D - y : y);
    const layer = (material, a, b, lo, hi) => shape(material, a, b, [[side(lo[0]), under(lo[0]) + lo[1]], [side(hi[0]), under(hi[0]) + hi[1]], [side(hi[0]), under(hi[0]) + hi[2]], [side(lo[0]), under(lo[0]) + lo[2]]]);
    const parts = [layer('clt', x0, x1, [y0, 0, 40], [y1, 0, 40]), layer('isolatie', x0, x1, [y0, 40, thick], [y1, 40, thick]), layer('lat', x0, x1, [y0 - 60, thick, thick + 45], [y1, thick, thick + 45])];
    // De pannen liggen in rijen, elke rij met zijn voet op de rij eronder.
    const row = 330 / UP;
    for (let y = -640; y < y1; y += row) {
      const [lo, hi] = [Math.max(y, y0 - 130), Math.min(y + row, y1)];
      if (hi - lo < 40) continue;
      const lift = (v) => 60 * (1 - (v - y) / row);
      parts.push(layer('dakpan', x0, x1, [lo, thick + 45, thick + 85 + lift(lo)], [hi, thick + 45, thick + 85 + lift(hi)]));
    }
    return parts;
  };
  /** Een wand onder de kap, van y0 tot y1. */
  const party = (material, x0, x1, y0, y1, z0, more = 0) => shape(material, x0, x1, [[y0, z0], [y1, z0], [y1, under(y1) + more], ...(y0 < D / 2 && y1 > D / 2 ? [[D / 2, under(D / 2) + more]] : []), [y0, under(y0) + more]]);

  const DORMER = { x0: W + 1300, x1: W + 4200, y0: 600, top: 8500 };
  DORMER.y1 = (DORMER.top - EAVES - 330 - thick) / TAN;
  const EXT = { x0: 2 * W + 350, x1: END, y: -3500 };

  /** Een vloer; in HSB een plaat op balken die van wand naar wand lopen. */
  const storey = (material, a, b, c, d, z0, z1) => {
    if (!build.timber || material === 'prefab') return [box(material, a, b, c, d, z0, z1)];
    const count = Math.max(1, Math.ceil((d - c - 60) / 600));
    const joists = Array.from({ length: count + 1 }, (_, i) => c + (i * (d - c - 60)) / count);
    return [box('plaat', a, b, c, d, z1 - 35, z1), ...joists.map((y) => box(material, a, b, y, y + 60, z0, z1 - 35))];
  };
  /** Een woningscheidend blad tussen a en b. In HSB isolatie tussen twee platen. */
  const leafs = (a, b) => (!build.timber ? [[build.wall, a, b]] : [['plaat', a, a + 30], ['isolatie', a + 30, b - 30], ['plaat', b - 30, b]]);

  // Vloeren, wanden en daken van de drie woningen.
  for (const k of [0, 1, 2]) {
    const [x0, x1, front] = [k * W + (k ? 40 : 0), (k + 1) * W - (k < 2 ? 40 : 0), k ? 0 : CUT];
    out.push(box('isolatie', x0 + 150, x1 - 150, front, D, -350, -200));
    for (const z of [0, 2850, EAVES]) {
      // In de voorste woning zit het trapgat met de trap.
      const bays = k || !z ? [[x0, x1, front, D]] : [[x0, 1100, front, D], [4500, x1, front, D], [1100, 4500, front, 5300], [1100, 4500, 6300, D]];
      for (const [a, b, c, d] of bays) out.push(...storey(z ? build.floor : 'prefab', a, b, c, d, z - 200, z), box('dekvloer', Math.max(a, x0 + 140), Math.min(b, x1 - 140), c, d, z, z + 75));
    }
    const wall = (a0, b0) => leafs(a0, b0).flatMap(([material, a, b]) => [box(material, a, b, front, D, 0, 2650), box(material, a, b, front, D, 2850, EAVES - 200), party(material, a, b, Math.max(front, 0), D, EAVES)]);
    if (k) out.push(...wall(x0, x0 + 140));
    if (k < 2) out.push(...wall(x1 - 140, x1));
    out.push(...roof(k * W - (k ? 0 : 520), (k + 1) * W + (k < 2 ? 0 : 520), -330, D / 2, true));
    if (k === 0) out.push(...roof(-520, W, CUT, D / 2));
    if (k === 1) out.push(...roof(W, DORMER.x0, -330, D / 2), ...roof(DORMER.x1, 2 * W, -330, D / 2), ...roof(DORMER.x0, DORMER.x1, -330, DORMER.y0), ...roof(DORMER.x0, DORMER.x1, DORMER.y1, D / 2));
    if (k === 2) out.push(...roof(2 * W, END + 520, -330, D / 2));
    // De achtergevel, en de voorgevel van de twee achterste woningen.
    const X = k * W;
    const TOPS = [EAVES - 200, EAVES + 40, EAVES - 60];
    const rear = [[X + 900, X + 3000, 900, 2450], [X + 3700, X + 4700, 0, 2450], [X + 900, X + 2400, 3750, 5200], [X + 3300, X + 4700, 3750, 5200]];
    out.push(...cavityWall(X, X + W, -200, TOPS, D, 1, rear, [k === 0, k === 2]), ...rear.flatMap(([a, b, c, d], i) => opening(a, b, c, d, D, 1, i === 1 ? { door: true } : { split: 2 })));
    if (k === 1) {
      const holes = [[X + 700, X + 1750, 0, 2450], [X + 2400, X + 4700, 850, 2450], [X + 700, X + 2100, 3750, 5200], [X + 3000, X + 4700, 3750, 5200]];
      out.push(...cavityWall(X, X + W, -200, TOPS, 0, -1, holes), ...holes.flatMap(([a, b, c, d], i) => opening(a, b, c, d, 0, -1, i ? { split: 2 } : { door: true })), box('tegel', X + 500, X + 1950, -1500, -440, -140, -60));
    }
    if (k === 2) {
      const holes = [[X + 700, X + 2300, 3950, 5200], [X + 3000, X + 4700, 3950, 5200]];
      // De doorbraak naar de aanbouw, met een stalen ligger onder de vloer.
      out.push(...cavityWall(X, X + W, -200, TOPS, 0, -1, [[EXT.x0, EXT.x1 - 440, -200, 2620], ...holes], [false, true]), ...holes.flatMap(([a, b, c, d]) => opening(a, b, c, d, 0, -1, { split: 2 })));
      out.push(shape('staal', EXT.x0 - 200, EXT.x1 - 300, [[-120, 2440], [80, 2440], [80, 2465], [-10, 2465], [-10, 2625], [80, 2625], [80, 2650], [-120, 2650], [-120, 2625], [-30, 2625], [-30, 2465], [-120, 2465]]));
    }
  }

  // Kopgevels: elke laag loopt onder de kap door tot de nok.
  for (const [x, side, from] of [[0, -1, CUT], [END, 1, 0]]) {
    let depth = 0;
    for (const [i, [material, d]] of CAVITY_WALL.entries()) {
      const [a, b] = [x + side * depth, x + side * (depth + d)].sort((p, q) => p - q);
      const [y0, y1] = [from ? CUT : [0, -330, -440][i], [D, D + 330, D + 440][i]];
      out.push(party(material, a, b, y0, y1, -200, i ? thick - 20 : 0));
      depth += d;
    }
  }
  // Boeidelen langs de goot en windveren langs de kopgevel.
  const edge = (a, b, y0, y1, back = false) => { const side = (y) => (back ? D - y : y); return shape('kozijn', a, b, [[side(y0), under(y0) - 40], [side(y1), under(y1) - 40], [side(y1), under(y1) + thick + 60], [side(y0), under(y0) + thick + 60]]); };
  out.push(edge(W, END + 520, -355, -330), edge(-520, END + 520, -355, -330, true), edge(-545, -520, CUT, D / 2), edge(-545, -520, -355, D / 2, true), edge(END + 520, END + 545, -355, D / 2), edge(END + 520, END + 545, -355, D / 2, true));
  // Nokvorsten, goten, een regenpijp en de schoorsteen.
  const ridge = under(D / 2) + thick + 60;
  for (let x = -520; x < END + 520; x += 400) out.push(shape('dakpan', x, Math.min(x + 392, END + 520), Array.from({ length: 9 }, (_, i) => [D / 2 + 170 * Math.cos((i * Math.PI) / 8), ridge - 20 + 150 * Math.sin((i * Math.PI) / 8)])));
  const gutter = (x0, x1, y, dir) => shape('zink', x0, x1, [[0, 130], [0, 0], [150, 0], [150, 130], [135, 130], [135, 15], [15, 15], [15, 130]].map(([a, b]) => [y + dir * a, EAVES - 60 + b]));
  out.push(gutter(W, END + 520, -480, -1), gutter(-520, END + 520, D + 480, 1), box('zink', 2 * W - 40, 2 * W + 40, -530, -450, -100, EAVES - 60));
  out.push(box('metselwerk', 2 * W - 330, 2 * W + 330, 5000, 5600, under(5300) + 200, ridge + 850), box('beton', 2 * W - 400, 2 * W + 400, 4930, 5670, ridge + 850, ridge + 930), box('dakpan', 2 * W - 200, 2 * W - 20, 5210, 5390, ridge + 930, ridge + 1150), box('dakpan', 2 * W + 60, 2 * W + 240, 5210, 5390, ridge + 930, ridge + 1150));
  // De trap in de voorste woning.
  for (const base of [0, 2850]) for (let i = 0; i < 14; i += 1) out.push(box('clt', 1150 + i * 235, 1150 + (i + 1) * 235 + 30, 5350, 6250, base + 75 + (i + 1) * 190 - 45, base + 75 + (i + 1) * 190));

  // De dakkapel: voorwand met kozijn, zijwangen en een plat dak dat tegen het pannendak loopt.
  const { x0: dx0, x1: dx1, y0: dy, y1: back, top } = DORMER;
  const base = under(dy) + thick;
  const cheek = (material, a, b, y, z) => shape(material, a, b, [[y, under(y)], [back, under(back)], [back, z], [y, z]]);
  for (const [a, dir] of [[dx0, 1], [dx1, -1]]) {
    const at = (p, q) => [a + dir * p, a + dir * q].sort((m, n) => m - n);
    out.push(cheek('gevelplaat', ...at(0, 30), dy - 40, top - 330), cheek('isolatie', ...at(30, 190), dy, top - 330), cheek('clt', ...at(190, 220), dy, top - 330));
  }
  out.push(box('gevelplaat', dx0 + 30, dx1 - 30, dy - 40, dy, base - 100, base + 170), box('isolatie', dx0 + 190, dx1 - 190, dy, dy + 160, under(dy), base + 170), box('zink', dx0 - 60, dx1 + 60, dy - 330, dy - 40, base - 150, base - 90));
  const wide = (dx1 - dx0 - 60) / 3;
  for (const i of [0, 1, 2]) { const a = dx0 + 30 + i * wide; out.push(box('kozijn', a, a + 70, dy - 20, dy + 110, base + 170, top - 330), box('kozijn', a + wide - 70, a + wide, dy - 20, dy + 110, base + 170, top - 330), box('kozijn', a + 70, a + wide - 70, dy - 20, dy + 110, base + 170, base + 240), box('kozijn', a + 70, a + wide - 70, dy - 20, dy + 110, top - 400, top - 330), box('ruit', a + 70, a + wide - 70, dy + 30, dy + 55, base + 240, top - 400)); }
  out.push(box('clt', dx0, dx1, dy, back, top - 330, top - 180), box('isolatie', dx0, dx1, dy - 60, back, top - 180, top - 20), box('dak', dx0 - 60, dx1 + 60, dy - 160, back + 60, top - 20, top + 15), box('kozijn', dx0 - 100, dx1 + 100, dy - 200, dy - 160, top - 380, top + 60), box('kozijn', dx0 - 100, dx0 - 60, dy - 160, back - 250, top - 380, top + 60), box('kozijn', dx1 + 60, dx1 + 100, dy - 160, back - 250, top - 380, top + 60));

  // Het dakraam boven de aanbouw.
  const window = (x0, x1, y0, y1) => { const z = (y, h) => [y, under(y) + thick + h]; const frame = (a, b, p, q) => shape('kozijn', a, b, [z(p, 80), z(q, 80), z(q, 190), z(p, 190)]); return [frame(x0, x0 + 80, y0, y1), frame(x1 - 80, x1, y0, y1), frame(x0, x1, y0, y0 + 70), frame(x0, x1, y1 - 70, y1), shape('ruit', x0 + 80, x1 - 80, [z(y0 + 70, 150), z(y1 - 70, 150), z(y1 - 70, 175), z(y0 + 70, 175)])]; };
  out.push(...window(2 * W + 2200, 2 * W + 3300, 1500, 2500));

  // De aanbouw: aan de linkerkant opengesneden.
  const { x0: ex0, x1: ex1, y: ey } = EXT;
  const inside = ey + 440;
  out.push(box('isolatie', ex0, ex1 - 440, inside, -440, -350, -200), box('prefab', ex0, ex1 - 440, inside, -440, -200, 0), box('dekvloer', ex0, ex1 - 440, inside, -440, 0, 75));
  const sliding = [ex0 + 700, ex1 - 1000, 0, 2300];
  out.push(...cavityWall(ex0, ex1 - 440, -200, [2440, 2980, 2980], inside, -1, [sliding], [false, true]), ...opening(...sliding, inside, -1, { split: 3 }).slice(0, 1), ...opening(...sliding, inside, -1, { split: 3 }).slice(2));
  for (const [i, [material, d]] of CAVITY_WALL.entries()) { const past = [0, build.leaf, 330][i]; out.push(box(material, ex1 - 440 + past, ex1 - 440 + past + d, inside - [0, 330, 440][i], -440, -200, i ? 2980 : 2440)); }
  for (let x = ex0; x < ex1 - 500; x += 600) out.push(box('lat', x, x + 60, inside - 100, -120, 2440, 2640));
  const LIGHT = [ex0 + 1900, ex0 + 3000, -2500, -1400];
  const slab = (material, y0, y1, z0, z1) => [box(material, ex0, LIGHT[0], y0, y1, z0, z1), box(material, LIGHT[1], ex1 - 440, y0, y1, z0, z1), box(material, LIGHT[0], LIGHT[1], y0, LIGHT[2], z0, z1), box(material, LIGHT[0], LIGHT[1], LIGHT[3], y1, z0, z1)];
  out.push(...slab('clt', inside, -440, 2640, 2670), ...slab('isolatie', inside, -330, 2670, 2840), ...slab('dak', inside, -440, 2840, 2870));
  out.push(box('zink', ex0, ex1 + 20, ey - 20, inside + 20, 2980, 3020), box('zink', ex1 - 460, ex1 + 20, inside + 20, -440, 2980, 3020));
  const [lx0, lx1, ly0, ly1] = LIGHT;
  out.push(box('kozijn', lx0, lx0 + 80, ly0, ly1, 2640, 3080), box('kozijn', lx1 - 80, lx1, ly0, ly1, 2640, 3080), box('kozijn', lx0 + 80, lx1 - 80, ly0, ly0 + 80, 2640, 3080), box('kozijn', lx0 + 80, lx1 - 80, ly1 - 80, ly1, 2640, 3080), box('ruit', lx0, lx1, ly0, ly1, 3080, 3130), box('tegel', ex0, ex1, ey - 1600, ey, -140, -60));

  // De garage aan het eind van de rij, met een plat dak.
  const [gx0, gx1, gy0, gy1] = [END + 440, END + 3500, 700, 6900];
  const door = [gx0 + 350, gx1 - 650, 0, 2250];
  out.push(box('prefab', gx0, gx1 - 300, gy0 + 300, gy1, -200, 0), ...facade([[build.wall, 100], ['metselwerk', 110]], gx0, gx1, -200, 3050, gy0 + 210, -1, [door]).filter((p) => !/kozijn|ruit/.test(p.part)), ...gable([[build.wall, 100], ['metselwerk', 110]], gx1 - 210, 1, gy0 + 210, gy1, -200, 3050), box('metselwerk', gx0, gx1, gy1, gy1 + 110, -200, 3050));
  out.push(box('trasraam', door[0] - 100, door[1] + 100, gy0 - 6, gy0 + 100, door[3], door[3] + 210));
  for (let z = 0; z < 2250; z += 450) out.push(box('deur', door[0], door[1], gy0 + 120, gy0 + 160, z + 6, z + 444));
  out.push(...storey(build.floor, gx0, gx1 - 210, gy0 + 210, gy1, 2550, 2750), box('isolatie', gx0, gx1 - 210, gy0 + 210, gy1, 2750, 2900), box('dak', gx0, gx1 - 210, gy0 + 210, gy1, 2900, 2930), box('zink', gx0, gx1 + 20, gy0 - 20, gy0 + 230, 3050, 3090), box('zink', gx1 - 230, gx1 + 20, gy0 + 230, gy1 + 110, 3050, 3090));

  // Funderingsbalken op palen.
  const pile = (x, y) => box('prefab', x - 145, x + 145, y - 145, y + 145, -2700, -850);
  for (const x of [-150, W, 2 * W, END + 150]) {
    const front = x > 0 ? 0 : CUT;
    out.push(box('beton', x - 260, x + 260, front, D, -850, -350));
    for (const y of x > 0 ? [500, 4500, D - 500] : [CUT + 300, D - 500]) out.push(pile(x, y));
  }
  out.push(box('beton', W, END + 410, -500, 0, -850, -350), box('beton', -410, END + 410, D, D + 500, -850, -350), box('beton', ex0, ex1, ey - 30, ey + 470, -850, -350));
  for (const x of [1.5 * W, 2.5 * W]) out.push(pile(x, -250), pile(x, D + 250));
  for (const x of [ex0 + 300, ex1 - 300]) out.push(pile(x, ey + 220));
  // Het maaiveld; voor de opengesneden woning is het weggehaald.
  // Onder de vloeren zit een lege kruipruimte, dus de grond ligt er alleen omheen.
  const right = gx1 + 1000;
  out.push(box('grond', -1500, -410, CUT, D + 1700, -850, -140), box('grond', -410, right, D + 500, D + 1700, -850, -140), box('grond', END + 410, right, -500, D + 500, -850, -140));
  out.push(box('grond', W, right, -5600, ey, -850, -140), box('grond', W, ex0, ey, -500, -850, -140), box('grond', ex1, right, ey, -500, -850, -140));

  const line = (y, z) => [W, y, z];
  return { solids: out, marks: [
    ['fundering-langsgevel', line(-250, -300)], ['fundering-kopgevel', [-150, CUT, -300]], ['fundering-woningscheiding', line(CUT, -300)],
    ['verdiepingsvloer-langsgevel', line(-100, 2750)], ['verdiepingsvloer-kopgevel', [-60, CUT, 2750]], ['verdiepingsvloer-woningscheiding', line(CUT, 2750)],
    ['kozijn-onderdorpel', [W + 3000, -480, 820]], ['kozijn-bovendorpel', [W + 3000, -440, 2500]], ['kozijn-stijl', [W + 4700, -440, 4500]],
    ['gevelhoek', [END + 440, -440, 4400]], ['dak-woningscheiding', line(2300, under(2300) + 200)],
    ['dakvoet', line(-400, EAVES + 100)], ['nok', [0.45 * W, CUT, ridge - 150]], ['dak-kopgevel', [-300, CUT, under(CUT) + 150]],
    ['dakkapel-onderdorpel', [W + 2000, dy - 40, base + 150]], ['dakkapel-dakrand', [W + 2700, dy - 200, top - 100]], ['dakkapel-hellend-dak', [W + 3400, back, top + 20]], ['dakkapel-zijwang', [dx0, dy + 700, under(dy + 700) + thick + 60]],
    ['aanbouw-dakrand', [ex0, ey + 200, 2900]], ['aanbouw-doorbraak', [ex0, -300, 2800]], ['dakrand', [gx0 + 2300, gy0, 3000]],
    ['fundering-voordeur', [W + 1200, -440, -60]],
    ['fundering-aanbouw', [ex0, -600, -300]],
    ['fundering-schuifpui', [ex0 + 1700, ey, 0]],
    ['verdiepingsvloer-trapgat', [1100, 5300, 2800]],
    ['voordeur-bovendorpel', [W + 1200, -440, 2450]],
    ['aanbouw-gevelhoek', [END - 220, -440, 1500]],
    ['ligger-oplegging', [ex0 - 150, -60, 2500]],
    ['dakraam', [2 * W + 2750, 1500, under(1500) + thick + 150]],
    ['lichtkoepel', [lx0 + 500, ly0, 3100]],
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

/**
 * Een bestaande tussenwoning tussen twee buren, met wat er nieuw bij komt: doorbraken met staal, een
 * sparing in de vloer en een aanbouw. Bestaand is licht en grijs, nieuw heeft zijn eigen kleur.
 */
function renovation(floor = 'balklaag') {
  const [W, D, H, CUT] = [5400, 9000, 2700, 5200];
  const T = 220;
  const out = [];
  const old = (...rest) => out.push(box('bestaand', ...rest));
  // De bestaande vloer: balken met delen, een schil met druklaag, platen met kanalen, of beton uit het werk.
  const slab = (x0, x1, y0, y1, z) => {
    if (floor === 'balklaag') { out.push(box('oudhout', x0, x1, y0, y1, z - 30, z)); for (let y = y0 + 60; y + 80 <= y1; y += 600) out.push(box('oudhout', x0, x1, y, y + 80, z - 230, z - 30)); return; }
    if (floor === 'breedplaat') { out.push(box('oudprefab', x0, x1, y0, y1, z - 230, z - 170), box('oudbeton', x0, x1, y0, y1, z - 170, z)); return; }
    if (floor === 'gestort') { out.push(box('oudbeton', x0, x1, y0, y1, z - 230, z)); return; }
    for (let y = y0; y < y1; y += 1200) { const to = Math.min(y1, y + 1190); out.push({ ...box('oudprefab', x0, x1, y, to, z - 230, z), holes: Array.from({ length: Math.floor((to - y - 60) / 190) }, (_, i) => { const [a, b] = [y + 60 + i * 190, y + 180 + i * 190]; return [[a, z - 180], [a, z - 50], [b, z - 50], [b, z - 180]]; }) }); }
  };
  // Dezelfde vloer die van voor naar achter draagt, op de wanden en liggers die dwars staan.
  const slabY = (x0, x1, y0, y1, z) => {
    if (floor === 'balklaag') { out.push(box('oudhout', x0, x1, y0, y1, z - 30, z)); for (let x = x0 + 20; x + 80 <= x1; x += 600) out.push(box('oudhout', x, x + 80, y0, y1, z - 230, z - 30)); return; }
    if (floor === 'kanaalplaat') { for (let x = x0; x < x1; x += 1200) out.push(box('oudprefab', x, Math.min(x1, x + 1190), y0, y1, z - 230, z)); return; }
    slab(x0, x1, y0, y1, z);
  };
  // Fundering, begane grond en de grond eromheen.
  const [X, Y] = [2 * W, D];
  for (const x of [0, W, X]) old(x - 250, x + 250, x === 0 ? CUT : 0, Y, -900, -330);
  out.push(box('grond', -1300, -250, CUT, Y + 1300, -900, -200), box('grond', X + 250, X + 1300, -4400, Y + 1300, -900, -200), box('grond', -250, X + 250, Y + 250, Y + 1300, -900, -200), box('grond', W - 1300, W + 250, -4400, -260, -900, -200));
  // De vloeren van beide woningen; in de rechter woning komt een sparing.
  const HOLE = { x0: W + 3300, x1: W + 4700, y0: 6200, y1: 8000 };
  slab(110, W - 110, CUT, Y, 0);
  slab(W + 110, X - 110, 0, Y, 0);
  slab(W - 1700, W - 110, CUT, Y, H);
  // De vloer begint later, zodat de liggers eronder uitsteken.
  const [WALL, FLUSH, THIRD] = [2300, 4000, 5400];
  for (const [a, b] of [[0, WALL + 50], [WALL + 50, FLUSH - 100], [FLUSH + 100, THIRD + 50]]) slabY(W + 1700, X - 110, a, b, H);
  old(W + 110, X - 110, THIRD, THIRD + 100, 0, H - 235);
  slab(W + 110, X - 110, THIRD + 50, HOLE.y0, H);
  slab(W + 110, HOLE.x0, HOLE.y0, HOLE.y1, H);
  slab(HOLE.x1, X - 110, HOLE.y0, HOLE.y1, H);
  slab(W + 110, X - 110, HOLE.y1, Y, H);
  for (const [a, b, c, d] of [[HOLE.x0 - 90, HOLE.x0, HOLE.y0 - 90, HOLE.y1 + 90], [HOLE.x1, HOLE.x1 + 90, HOLE.y0 - 90, HOLE.y1 + 90], [HOLE.x0, HOLE.x1, HOLE.y0 - 90, HOLE.y0], [HOLE.x0, HOLE.x1, HOLE.y1, HOLE.y1 + 90]]) out.push(box(floor === 'balklaag' ? 'lat' : 'menie', a, b, c, d, H - 430, H - (floor === 'balklaag' ? 30 : 235)));
  // Woningscheidende wanden; in de middelste zit een doorbraak met twee gekoppelde profielen.
  const TOP = 2 * H - 300;
  old(-T, 0, CUT, Y, -330, TOP);
  old(X, X + T, 0, Y, -330, TOP);
  const PARTY = [5900, 8200];
  // Voor de snede is de wand weggelaten, zodat je in de rechter woning kijkt.
  const LOW = H + 900;
  old(W - 110, W + 110, 0, CUT, -330, -230);
  old(W - 110, W + 110, CUT, PARTY[0], -330, H - 480); old(W - 110, W + 110, PARTY[1], Y, -330, H - 480); old(W - 110, W + 110, PARTY[0], PARTY[1], -330, 0);
  old(W - 110, W + 110, CUT, PARTY[0] - 250, H - 480, H - 235); old(W - 110, W + 110, PARTY[1] + 250, Y, H - 480, H - 235);
  for (const x of [W - 110, W + 40]) out.push(box('menie', x, x + 70, PARTY[0] - 250, PARTY[1] + 250, H - 470, H - 235));
  old(W - 110, W + 110, CUT, Y, H - 235, LOW);
  // Voorgevel met ramen, en de achtergevel (y = 0) met de doorbraak naar de aanbouw.
  const layers = [['bestaand', 100], ['bestaandsteen', 100]];
  out.push(...facade([layers[0]], -T, X + T, -330, TOP, Y, 1, []), ...facade([layers[1]], -T, X + T, -330, TOP, Y + 160, 1, []));
  const OPEN = [W + 700, X - 700];
  for (const [m, a, b] of [['bestaand', -100, 0], ['bestaandsteen', -260, -160]]) {
    out.push(box(m, W, OPEN[0], a, b, -330, H - 235), box(m, OPEN[1], X + T, a, b, -330, H - 235), box(m, OPEN[0], OPEN[1], a, b, -330, -20));
    out.push(...facade([[m, 100]], W, X + T, H - 235, LOW, b, -1, []));
  }
  out.push(box('menie', OPEN[0] - 200, OPEN[1] + 200, -240, -20, H - 460, H - 250));
  // De tussenwand op een derde van de diepte, met een ligger op de wand en op een kolom.
  old(W + 110, W + 900, WALL, WALL + 100, 0, H - 235);
  old(W + 1700, X - 110, WALL, WALL + 100, H, H + 600);
  out.push(box('menie', W + 700, X - 350, WALL - 50, WALL + 150, H - 440, H - 240), box('menie', X - 480, X - 370, WALL, WALL + 110, 20, H - 440), box('menie', X - 540, X - 310, WALL - 60, WALL + 170, 0, 20), box('beton', W + 660, W + 900, WALL, WALL + 100, H - 600, H - 445));
  // Een tweede doorbraak met de ligger in de vloer.
  out.push(box('menie', W + 110, X - 110, FLUSH - 100, FLUSH + 100, H - 235, H - 5));
  old(W + 1700, X - 110, FLUSH - 50, FLUSH + 50, H, H + 600);
  // De aanbouw: fundering tegen de bestaande, vloer, gevels en een plat dak.
  const EY = -3300;
  out.push(box('beton', W + 250, X + 250, -760, -260, -900, -330), box('beton', W + 60, W + 500, EY, -760, -900, -330), box('beton', X - 230, X + 230, EY, -760, -900, -330), box('beton', W + 60, X + 230, EY - 300, EY + 200, -900, -330));
  out.push(box('beton', W + 110, X + 110, EY, -260, -230, -90), box('dekvloer', W + 300, X - 60, EY + 100, -100, -90, 0));
  const RIGHT = [['steen', 120], ['isolatie', 160], ['metselwerk', 110]];
  out.push(...gable(RIGHT, X - 60, 1, EY, -260, -230, H - 200));
  out.push(...facade(RIGHT, W + 3700, X + 330, -230, H - 200, EY, -1, []), box('kozijn', W + 300, W + 3700, EY - 200, EY - 90, 0, 90), box('kozijn', W + 300, W + 3700, EY - 200, EY - 90, H - 400, H - 300), box('ruit', W + 300, W + 3700, EY - 160, EY - 130, 90, H - 400));
  for (const x of [W + 210, W + 1950, W + 3610]) out.push(box('kozijn', x, x + 90, EY - 200, EY - 90, 0, H - 300));
  // Het dak is aan de linkerkant weggesneden, zodat de balken te zien zijn.
  for (let x = W + 300; x < X; x += 600) out.push(box('lat', x, x + 60, EY - 200, -260, H - 480, H - 290));
  out.push(box('plaat', W + 1500, X + 330, EY - 300, -260, H - 290, H - 265), box('isolatie', W + 1700, X + 330, EY - 300, -260, H - 265, H - 100), box('dak', W + 1900, X + 340, EY - 320, -260, H - 100, H - 70));
  // Het maaiveld loopt om de aanbouw heen.
  out.push(box('grond', W + 250, X + 250, -4400, EY - 330, -900, -200));
  return { solids: out, marks: [
    ['verbouw-doorbraak-ligger-onder', [W + 2600, WALL + 50, H - 340]], ['verbouw-doorbraak-ligger-in-vloer', [W + 2400, FLUSH, H - 60]],
    ['verbouw-doorbraak-oplegging-wand', [W + 780, WALL + 50, H - 500]], ['verbouw-doorbraak-oplegging-kolom', [X - 420, WALL + 50, H - 460]], ['verbouw-doorbraak-kolomvoet', [X - 420, WALL + 50, 20]],
    ['verbouw-doorbraak-woningscheiding', [W - 110, 7000, H - 360]], ['verbouw-doorbraak-achtergevel', [W + 1000, -130, H - 340]], ['verbouw-sparing-vloer', [HOLE.x0, 7000, H]],
    ['verbouw-aanbouw-fundering-bestaand', [W + 250, -300, -500]], ['verbouw-aanbouw-dak-bestaand', [X - 300, -260, H - 150]],
  ] };
}

export const BUILDINGS = { rijwoningen: rowHouses, verbouw: renovation, appartementen: apartments };

/**
 * Toont een gebouw met een nummer bij elke plek. `find` geeft bij een plek het nummer, de naam en het adres van het detail.
 * Geeft null als de browser geen 3D kan tonen.
 */
export function building(stage, which, label, find, system) {
  const canvas = document.createElement('canvas');
  canvas.tabIndex = 0;
  canvas.setAttribute('aria-label', label);
  stage.replaceChildren(canvas);
  const view = viewer(canvas, [0, 0], [0.62, -0.42]);
  if (!view) return null;
  const { solids, marks, planned = [] } = BUILDINGS[which](system);
  const english = document.documentElement.lang === 'en';
  const later = planned.map((p) => ({ at: p.at, own: { number: p.number, name: p.name[english ? 1 : 0] } }));
  const pins = [...marks.map(([id, at]) => ({ id, at, own: find(id) })), ...later].flatMap(({ id, at, own }) => {
    if (!own) return [];
    // Een detail dat nog getekend moet worden heeft een nummer zonder link.
    const pin = document.createElement(id ? 'a' : 'span');
    pin.className = id ? 'dt-pin' : 'dt-pin dt-later';
    if (id) { pin.href = own.href; pin.dataset.detail = id; }
    const name = id ? own.name : `${own.name} (${english ? 'to be drawn' : 'volgt'})`;
    pin.textContent = own.number;
    pin.title = name;
    pin.setAttribute(id ? 'aria-label' : 'data-name', `${own.number}, ${name}`);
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
  const home = () => { view.reset(); if (canvas.clientWidth > 1.2 * canvas.clientHeight) view.zoomBy(which === 'rijwoningen' ? 1.75 : which === 'verbouw' ? 1.6 : 1.4); };
  home();
  // Met alleen het scrollwiel schuift de pagina; met Ctrl erbij zoomt het gebouw.
  stage.addEventListener('wheel', (event) => { if (!event.ctrlKey && !event.metaKey) event.stopPropagation(); }, { capture: true });
  /** Een ander bouwsysteem: andere materialen op dezelfde plekken. De nummers blijven staan, hun link gaat mee. */
  const change = (next) => {
    view.show(BUILDINGS[which](next).solids, looks);
    for (const { pin } of pins) { const own = pin.dataset.detail && find(pin.dataset.detail); if (own) pin.href = own.href; }
  };
  return { home, change, drawn: marks.length, planned: later.map((p) => p.own) };
}
