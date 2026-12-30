// Zeven kleine gebouwen in 3D, opengesneden zodat te zien is waar elk detail zit.
// Maten in millimeters; sommige lagen zijn dikker getekend dan ze zijn.
import { viewer } from '/library/viewer.js?v=20261228b';
import { navigation } from '/academy/details/ruimte.js?v=20261228a';

const COLOURS = {
  // Nieuw staal in de kleur van menie, zodat het opvalt.
  menie: [0.74, 0.24, 0.14],
  // Ziekenhuis: lichte wanden, kozijnen en de afwerking van een verpleegafdeling.
  gips: [0.93, 0.92, 0.89], wandtegel: [0.55, 0.75, 0.8], linoleum: [0.74, 0.69, 0.6], gietvloer: [0.45, 0.63, 0.57], kozijnstaal: [0.4, 0.46, 0.52], hardhout: [0.55, 0.33, 0.2], deurblad: [0.82, 0.66, 0.45], laken: [0.72, 0.84, 0.9], balie: [0.75, 0.55, 0.34], hpl: [0.3, 0.48, 0.58], lamp: [1, 0.93, 0.6], doek: [0.85, 0.5, 0.2], aluminium: [0.68, 0.71, 0.74], gevelpaneel: [0.42, 0.47, 0.52],
  // Verbouw: wat er al staat is lichtgrijs, met een zweem van het materiaal.
  bestaand: [0.88, 0.87, 0.85], bestaandsteen: [0.83, 0.77, 0.74], oudhout: [0.83, 0.78, 0.7], oudprefab: [0.74, 0.74, 0.74], oudbeton: [0.83, 0.83, 0.82],
  // Restauratie: oude pannen en oude steen zijn flets, nieuw werk heeft zijn volle kleur.
  oudepan: [0.74, 0.6, 0.54], epoxy: [0.5, 0.66, 0.52], vorst: [0.72, 0.36, 0.25], lei: [0.4, 0.44, 0.52], leilicht: [0.47, 0.51, 0.59], leidonker: [0.34, 0.375, 0.45], lood: [0.6, 0.62, 0.65],
  beton: [0.74, 0.74, 0.73], prefab: [0.6, 0.6, 0.6], clt: [0.87, 0.74, 0.55], steen: [0.9, 0.9, 0.87], gietwerk: [0.62, 0.63, 0.64], plaat: [0.8, 0.63, 0.4], baksteen: [0.76, 0.45, 0.35], isolatie: [0.96, 0.88, 0.5],
  gevelhout: [0.72, 0.55, 0.38], dekvloer: [0.88, 0.87, 0.84], dak: [0.32, 0.33, 0.36], kozijn: [0.95, 0.95, 0.93], ruit: [0.58, 0.79, 0.84], grond: [0.82, 0.76, 0.66],
  metselwerk: [0.64, 0.33, 0.23], trasraam: [0.42, 0.26, 0.22], dakpan: [0.33, 0.34, 0.37], lat: [0.8, 0.66, 0.46], zink: [0.62, 0.65, 0.68], staal: [0.35, 0.42, 0.52], deur: [0.2, 0.33, 0.3], cltdwars: [0.76, 0.62, 0.43], cprofiel: [0.66, 0.7, 0.74], gelamineerd: [0.85, 0.66, 0.42], paneel: [0.72, 0.75, 0.77], cellenbeton: [0.93, 0.93, 0.9], steenwol: [0.84, 0.62, 0.61], rubber: [0.2, 0.2, 0.21], kraan: [0.95, 0.72, 0.2], dakplaat: [0.8, 0.82, 0.83], gording: [0.55, 0.6, 0.66], gevelplaat: [0.42, 0.46, 0.48], tegel: [0.7, 0.69, 0.66],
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
  // Staalframe: koudgevormde C-stijlen met platen en isolatie, en een vloer op stalen liggers.
  staalframe: { wall: 'plaat', floor: 'cprofiel', leaf: 40, timber: true },
};

/** Een C-profiel dat langs x loopt, met zijn rug op y. */
const channel = (material, x0, x1, y, z0, z1, b = 60, t = 9) => shape(material, x0, x1, [[y, z0], [y + b, z0], [y + b, z0 + 30], [y + b - t, z0 + 30], [y + b - t, z0 + t], [y + t, z0 + t], [y + t, z1 - t], [y + b - t, z1 - t], [y + b - t, z1 - 30], [y + b, z1 - 30], [y + b, z1], [y, z1]]);
/** De kanalen van een plaat die langs x draagt, tussen y0 en y1. */
const coresIn = (y0, y1, z0, z1) => { const n = Math.max(0, Math.floor((y1 - y0 - 60) / 190)); const [m, r] = [(z0 + z1) / 2, (z1 - z0) / 2 - 32]; const from = y0 + (y1 - y0 - n * 190) / 2 + 95; return Array.from({ length: n }, (_, i) => Array.from({ length: 10 }, (_v, k) => [from + i * 190 + 72 * Math.cos((-k * Math.PI) / 5), m + r * Math.sin((-k * Math.PI) / 5)])); };
/**
 * Een vloer van z0 tot z1 die langs x draagt, zoals hij in het echt is opgebouwd: platen met kanalen,
 * gestort beton met wapening, lagen CLT of balken met een plaat. `open` laat de bovenste laag eerder ophouden.
 */
function floorOf(material, a, b, c, d, z0, z1, open = false) {
  if (material === 'prefab') {
    const out = [];
    for (let y = c; y < d - 1; y += 1200) { const to = Math.min(d, y + 1190); out.push({ ...box('prefab', a, b, y, to, z0, z1), holes: coresIn(y, to, z0, z1) }); }
    return out;
  }
  if (material === 'breedplaat') {
    // Prefab schillen met tralieliggers; de druklaag begint bij de open kant een stuk verder terug.
    const from = open ? c + 1000 : c;
    const out = [box('gietwerk', a, b, from, d, z0 + 60, z1)];
    for (let y = c; y < d - 1; y += 2400) {
      const to = Math.min(d, y + 2390);
      out.push(box('prefab', a, b, y, to, z0, z0 + 60));
      if (open) for (let g = y + 300; g < Math.min(to, from); g += 500) out.push(box('staal', a, b, g - 60, g - 48, z0 + 60, z0 + 76), box('staal', a, b, g + 48, g + 60, z0 + 60, z0 + 76), box('staal', a, b, g - 7, g + 7, z0 + 145, z0 + 160), ...Array.from({ length: Math.floor((b - a) / 200) }, (_, i) => box('staal', a + i * 200 + 90, a + i * 200 + 100, g - 5, g + 5, z0 + 60, z0 + 145)));
    }
    return out;
  }
  if (material === 'clt') return [0, 1, 2, 3, 4].map((i) => box(i % 2 ? 'cltdwars' : 'clt', a, b, c, d, z0 + (i * (z1 - z0)) / 5, z0 + ((i + 1) * (z1 - z0)) / 5));
  if (material === 'gietwerk') return [box('gietwerk', a, b, c, d, z0, z1), ...(open ? [40, z1 - z0 - 40].flatMap((h) => Array.from({ length: Math.floor((b - a - 200) / 300) }, (_, i) => box('staal', a + 150 + i * 300, a + 166 + i * 300, c - 260, c, z0 + h - 8, z0 + h + 8))) : [])];
  const count = Math.max(1, Math.ceil((d - c - 60) / 600));
  const at = Array.from({ length: count + 1 }, (_, i) => c + (i * (d - c - 60)) / count);
  return [box('plaat', a, b, open ? c + 1300 : c, d, z1 - 35, z1), ...at.map((y) => (material === 'cprofiel' ? channel(material, a, b, y, z0, z1 - 35) : box(material, a, b, y, y + 60, z0, z1 - 35)))];
}
// Een gegolfde dakpan: de golf over een dekbreedte van 204 mm, met de wel over de sluiting van de volgende.
const [TILE, SCHERF, FLIP] = [204, 12, 20];
const WAVE = [[0, 22], [50, 5], [100, 0], [135, 12], [165, 40], [190, 46], [TILE, 42]];
/**
 * De pannen op een dakvlak van 40 graden tussen x0 en x1, van y0 (laag) tot y1 (hoog): rij voor rij,
 * elke rij met zijn voet op de rij eronder. `at(y)` is de hoogte van de panlatten, `verge` zijn de
 * kanten met een gevelpan (-1 links, 1 rechts) en D is de diepte van het huis.
 */
function tileRows(x0, x1, y0, y1, D, at, back = false, verge = []) {
  const [first, count] = [-460, 21];
  const row = (D / 2 - first) / count;
  const slope = (40 * Math.PI) / 180;
  const lean = slope - Math.atan(FLIP / (row / Math.cos(slope)));
  const wave = (from, to) => {
    const points = [];
    for (let k = Math.floor((from + 1000) / TILE); k * TILE - 1000 < to; k++) for (const [u, z] of WAVE) points.push([k * TILE - 1000 + u, z]);
    const height = (x) => { const i = points.findIndex((p) => p[0] >= x); if (i < 1) return points[0][1]; const [[a, p], [b, q]] = [points[i - 1], points[i]]; return b - a ? p + ((q - p) * (x - a)) / (b - a) : q; };
    return [[from, height(from)], ...points.filter(([x]) => x > from + 1 && x < to - 1), [to, height(to)]];
  };
  // Van onderaf gezien ligt de wel rechts; op het achterdakvlak kijk je de andere kant op.
  const place = back ? (x) => D - x : (x) => x;
  const closed = (points) => [...points, ...points.map(([x, z]) => [x, z - SCHERF]).reverse()];
  const sections = [];
  const [a, b] = [place(x0), place(x1)].sort((p, q) => p - q);
  for (let x = a; x < b - 1; x += 8 * TILE) sections.push(closed(wave(x, Math.min(b, x + 8 * TILE))));
  for (const side of verge) {
    const edge = place(side < 0 ? x0 : x1);
    const dir = (back ? -1 : 1) * side;
    const roll = (r) => Array.from({ length: 7 }, (_, i) => [edge + dir * (-20 - r * Math.cos((i * Math.PI) / 6)), 4 + r * Math.sin((i * Math.PI) / 6)]);
    const loop = [...roll(45), [edge + dir * 25, -95], [edge + dir * 13, -95], ...roll(33).reverse()];
    sections.push(dir > 0 ? loop : loop.reverse());
  }
  const out = [];
  for (let k = 0; k < count; k++) {
    const y = first + k * row;
    const [lo, hi] = [Math.max(y, y0 - 130), Math.min(y + row + 45, y1)];
    if (hi - lo < 60) continue;
    const [from, to] = [(lo - y) / Math.cos(lean), (hi - y) / Math.cos(lean)];
    const foot = at(y) + (SCHERF + FLIP) / Math.cos(slope);
    for (const outline of sections) {
      const turned = outline.map(([x, z]) => [back ? place(x) : -x, z]);
      const area = turned.reduce((sum, [p, q], i) => { const [r, t] = turned[(i + 1) % turned.length]; return sum + p * t - r * q; }, 0);
      out.push(seamless({ ...shape('dakpan', from, to, area > 0 ? turned : turned.reverse()), aim: [(lean * 180) / Math.PI, back ? -90 : 90], move: [0, back ? D - y : y, foot] }));
    }
  }
  return out;
}
/** De nokvorsten van x0 tot x1: halfronde vorsten van 225 mm breed, elk met een kraag over de vorige. */
function ridgeTiles(x0, x1, y, z) {
  const half = (r) => [...Array.from({ length: 13 }, (_, i) => [y + r * Math.cos((i * Math.PI) / 12), z + r * Math.sin((i * Math.PI) / 12)]), ...Array.from({ length: 13 }, (_, i) => [y - (r - 13) * Math.cos((i * Math.PI) / 12), z + (r - 13) * Math.sin((i * Math.PI) / 12)])];
  const count = Math.round((x1 - x0) / 322);
  const step = (x1 - x0) / count;
  return Array.from({ length: count }, (_, i) => x0 + i * step).flatMap((x) => [seamless(shape('dakpan', x, x + step, half(113))), seamless(shape('dakpan', x, x + 45, half(121)))]);
}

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
  // Tot waar de drie vloeren van de voorste woning doorlopen: de onderste het verst.
  const FRONT = [300, 1300, 2500];
  const out = [];
  // Hoogte van de onderkant van het dak boven een plek in de diepte.
  const under = (y) => EAVES + 330 + Math.min(y, D - y) * TAN;
  const thick = 300 * UP;

  /** Een strook van het dak tussen x0 en x1, van y0 (laag) tot y1 (hoog); `back` is het achterdakvlak. */
  const roof = (x0, x1, y0, y1, back = false) => {
    const side = (y) => (back ? D - y : y);
    const layer = (material, a, b, lo, hi) => shape(material, a, b, [[side(lo[0]), under(lo[0]) + lo[1]], [side(hi[0]), under(hi[0]) + hi[1]], [side(hi[0]), under(hi[0]) + hi[2]], [side(lo[0]), under(lo[0]) + lo[2]]]);
    const parts = [layer('clt', x0, x1, [y0, 0, 40], [y1, 0, 40]), layer('isolatie', x0, x1, [y0, 40, thick], [y1, 40, thick]), layer('lat', x0, x1, [y0 - 60, thick, thick + 45], [y1, thick, thick + 45])];
    const verge = [...(x0 === -470 ? [-1] : []), ...(x1 === END + 470 ? [1] : [])];
    return [...parts, ...tileRows(x0, x1, y0, y1, D, (y) => under(y) + thick + 45, back, verge)];
  };
  /** Een wand onder de kap, van y0 tot y1. */
  const party = (material, x0, x1, y0, y1, z0, more = 0) => shape(material, x0, x1, [[y0, z0], [y1, z0], [y1, under(y1) + more], ...(y0 < D / 2 && y1 > D / 2 ? [[D / 2, under(D / 2) + more]] : []), [y0, under(y0) + more]]);

  const DORMER = { x0: W + 1300, x1: W + 4200, y0: 600, top: 8500 };
  DORMER.y1 = (DORMER.top - EAVES - 330 - thick) / TAN;
  const EXT = { x0: 2 * W + 350, x1: END, y: -3500 };

  /** Een woningscheidend blad tussen a en b. In HSB isolatie tussen twee platen. */
  const leafs = (a, b) => (!build.timber ? [[build.wall, a, b]] : [['plaat', a, a + 30], ['isolatie', a + 30, b - 30], ['plaat', b - 30, b]]);

  // Vloeren, wanden en daken van de drie woningen.
  for (const k of [0, 1, 2]) {
    const [x0, x1, front] = [k * W + (k ? 40 : 0), (k + 1) * W - (k < 2 ? 40 : 0), k ? 0 : CUT];
    out.push(box('isolatie', x0 + 150, x1 - 150, k ? 0 : FRONT[0] + 500, D, -350, -200));
    for (const [n, z] of [0, 2850, EAVES].entries()) {
      // De vloeren van de voorste woning steken trapsgewijs uit de doorsnede, zodat te zien is hoe ze zijn opgebouwd.
      const [from, screed] = k ? [front, front] : [FRONT[n], FRONT[n] + 1900];
      // In de voorste woning zit het trapgat met de trap.
      const bays = k || !z ? [[x0, x1, from, D]] : [[x0, x1, from, 5300], [x0, 1100, 5300, 6300], [4500, x1, 5300, 6300], [x0, x1, 6300, D]];
      for (const [a, b, c, d] of bays) out.push(...floorOf(z ? build.floor : 'prefab', a, b, c, d, z - 200, z, !k && c === from), box('dekvloer', Math.max(a, x0 + 140), Math.min(b, x1 - 140), c === from ? screed : c, d, z, z + 75));
    }
    const wall = (a0, b0) => leafs(a0, b0).flatMap(([material, a, b]) => [box(material, a, b, front, D, 0, 2650), box(material, a, b, front, D, 2850, EAVES - 200), party(material, a, b, Math.max(front, 0), D, EAVES)]);
    if (k) out.push(...wall(x0, x0 + 140));
    if (k < 2) out.push(...wall(x1 - 140, x1));
    out.push(...roof(k * W - (k ? 0 : 470), (k + 1) * W + (k < 2 ? 0 : 470), -330, D / 2, true));
    if (k === 0) out.push(...roof(-470, W, CUT, D / 2));
    if (k === 1) out.push(...roof(W, DORMER.x0, -330, D / 2), ...roof(DORMER.x1, 2 * W, -330, D / 2), ...roof(DORMER.x0, DORMER.x1, -330, DORMER.y0), ...roof(DORMER.x0, DORMER.x1, DORMER.y1, D / 2));
    if (k === 2) out.push(...roof(2 * W, END + 470, -330, D / 2));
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
      // De kopgevel vooraan is een eigen onderdeel, dat de lezer weg kan laten.
      out.push({ ...party(material, a, b, y0, y1, -200, i ? thick - 20 : 0), ...(from ? { gable: true } : {}) });
      depth += d;
    }
  }
  // Bij een geraamte steken de eerste stijlen van de kopgevel uit de doorsnede.
  if (build.timber) for (const [z0, z1] of [[0, 2650], [2850, EAVES - 200]]) {
    const wood = build.floor;
    for (const y of [CUT - 640, CUT - 1240]) if (z0 === 0 || y > FRONT[1] + 300) out.push({ ...box(wood, -200, -40, y, y + 50, z0 + 40, z1 - 40), gable: true });
    const start = CUT - 1240;
    out.push({ ...box(wood, -200, -40, start, CUT, z0, z0 + 40), gable: true }, { ...box(wood, -200, -40, start, CUT, z1 - 40, z1), gable: true });
  }
  // Boeidelen langs de goot; de gevelpannen hangen voor het metselwerk van de kopgevel.
  const edge = (a, b, y0, y1, back = false) => { const side = (y) => (back ? D - y : y); return shape('kozijn', a, b, [[side(y0), under(y0) - 40], [side(y1), under(y1) - 40], [side(y1), under(y1) + thick + 60], [side(y0), under(y0) + thick + 60]]); };
  out.push(edge(W, END + 470, -355, -330), edge(-470, END + 470, -355, -330, true));
  // Nokvorsten, goten, een regenpijp en de schoorsteen.
  const ridge = under(D / 2) + thick + 60;
  out.push(...ridgeTiles(-495, END + 495, D / 2, ridge - 32));
  const gutter = (x0, x1, y, dir) => shape('zink', x0, x1, [[0, 130], [0, 0], [150, 0], [150, 130], [135, 130], [135, 15], [15, 15], [15, 130]].map(([a, b]) => [y + dir * a, EAVES - 60 + b]));
  out.push(gutter(W, END + 470, -480, -1), gutter(-470, END + 470, D + 480, 1), box('zink', 2 * W - 40, 2 * W + 40, -530, -450, -100, EAVES - 60));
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
  out.push(...floorOf(build.floor, gx0, gx1 - 210, gy0 + 210, gy1, 2550, 2750), box('isolatie', gx0, gx1 - 210, gy0 + 210, gy1, 2750, 2900), box('dak', gx0, gx1 - 210, gy0 + 210, gy1, 2900, 2930), box('zink', gx0, gx1 + 20, gy0 - 20, gy0 + 230, 3050, 3090), box('zink', gx1 - 230, gx1 + 20, gy0 + 230, gy1 + 110, 3050, 3090));

  // Funderingsbalken op palen.
  const pile = (x, y) => box('prefab', x - 145, x + 145, y - 145, y + 145, -2700, -850);
  for (const x of [-150, W, 2 * W, END + 150]) {
    const front = x > 0 ? 0 : FRONT[0] + 300;
    out.push(box('beton', x - 260, x + 260, front, D, -850, -350));
    for (const y of x > 0 ? [500, 4500, D - 500] : [FRONT[0] + 800, 4700, D - 500]) out.push(pile(x, y));
  }
  out.push(box('beton', W, END + 410, -500, 0, -850, -350), box('beton', -410, END + 410, D, D + 500, -850, -350), box('beton', ex0, ex1, ey - 30, ey + 470, -850, -350));
  for (const x of [1.5 * W, 2.5 * W]) out.push(pile(x, -250), pile(x, D + 250));
  for (const x of [ex0 + 300, ex1 - 300]) out.push(pile(x, ey + 220));
  // Het maaiveld; voor de opengesneden woning is het weggehaald.
  // Onder de vloeren zit een lege kruipruimte, dus de grond ligt er alleen omheen.
  const right = gx1 + 1000;
  out.push(box('grond', -1500, -410, FRONT[0] + 300, D + 1700, -850, -140), box('grond', -410, right, D + 500, D + 1700, -850, -140), box('grond', END + 410, right, -500, D + 500, -850, -140));
  out.push(box('grond', W, right, -5600, ey, -850, -140), box('grond', W, ex0, ey, -500, -850, -140), box('grond', ex1, right, ey, -500, -850, -140));

  const line = (y, z) => [W, y, z];
  return { solids: out, marks: [
    ['fundering-langsgevel', line(-250, -300)], ['fundering-kopgevel', [-150, FRONT[0] + 300, -300]], ['fundering-woningscheiding', line(CUT, -300)],
    ['verdiepingsvloer-langsgevel', line(-100, 2750)], ['verdiepingsvloer-kopgevel', [-60, CUT, 2750]], ['verdiepingsvloer-woningscheiding', line(CUT, 2750)],
    ['kozijn-onderdorpel', [W + 3000, -480, 820]], ['kozijn-bovendorpel', [W + 3000, -440, 2500]], ['kozijn-stijl', [W + 4700, -440, 4500]],
    ['gevelhoek', [END + 440, -440, 4400]], ['dak-woningscheiding', line(2300, under(2300) + 200)],
    ['dakvoet', line(-400, EAVES + 100)], ['nok', [0.45 * W, CUT, ridge - 150]], ['dak-kopgevel', [-300, CUT, under(CUT) + 150]],
    ['dakkapel-onderdorpel', [W + 2000, dy - 40, base + 150]], ['dakkapel-dakrand', [W + 2700, dy - 200, top - 100]], ['dakkapel-hellend-dak', [W + 3400, back, top + 20]], ['dakkapel-zijwang', [dx0, dy + 700, under(dy + 700) + thick + 60]],
    ['aanbouw-dakrand', [ex0, ey + 200, 2900]], ['aanbouw-doorbraak', [ex0, -300, 2800]], ['dakrand', [gx0 + 2300, gy0, 3000]],
    ['fundering-voordeur', [W + 1200, -440, -60]],
    ['fundering-schuifpui', [ex0 + 1700, ey, 0]],
    ['verdiepingsvloer-trapgat', [1100, 5300, 2800]],
    ['voordeur-bovendorpel', [W + 1200, -440, 2450]],
    ['aanbouw-gevelhoek', [END - 220, -440, 1500]],
    ['ligger-oplegging', [ex0 - 150, -60, 2500]],
    ['dakraam', [2 * W + 2750, 1500, under(1500) + thick + 150]],
    ['lichtkoepel', [lx0 + 500, ly0, 3100]],
  ] };
}

/** Een klein appartementengebouw in een van de twee bouwsystemen, met de nummers van beide. */
function apartments(system = 'stapelbouw') {
  const [stacked, timber] = [stackedApartments(), timberApartments()];
  return { solids: (system === 'houtbouw' ? timber : stacked).solids, marks: [...stacked.marks, ...timber.marks] };
}

/** Wanden van kalkzandsteen, breedplaatvloeren en metselwerk, met een galerij, balkons en een open getekend trappenhuis. */
function stackedApartments() {
  const [W, D, CUT, H, SLAB] = [6400, 9000, 4300, 3000, 260];
  const END = 2 * W + 3200;
  const TOP = 3 * H + 560;
  const layers = layersOf({ wall: 'steen', leaf: 100 });
  const bearing = [['steen', 300], ['isolatie', 230], ['metselwerk', 110]];
  const out = [box('grond', -1400, END + 1400, CUT, D + 1400, -900, -200), box('grond', W, END + 1400, -1900, CUT, -900, -200)];
  /** Een gevel: het binnenblad staat per verdieping tussen de vloeren, isolatie en metselwerk lopen door. */
  const wall = (x0, x1, y, side, holes, ends) => out.push(
    ...brickWall(layers, x0, x1, -200, [0, TOP, TOP], y, side, holes, ends).filter((p) => p.part !== 'steen'),
    ...[0, 1, 2].flatMap((f) => brickWall(layers, x0, x1, f * H, [(f + 1) * H - SLAB, 0, 0], y, side, holes.filter((h) => h[2] >= f * H && h[2] < (f + 1) * H)).filter((p) => p.part === 'steen')),
    // De geveldrager onder het metselwerk van de bovenste laag, met de vrije voeg eronder.
    box('trasraam', x0, x1, ...[y + side * 335, y + side * 446].sort((a, b) => a - b), 2 * H - 190, 2 * H - 165),
    box('steen', x0, x1, ...[y, y + side * 100].sort((a, b) => a - b), 3 * H, TOP), box('zink', x0 - (ends[0] ? 340 : 0), x1 + (ends[1] ? 340 : 0), ...[y - side * 20, y + side * 460].sort((a, b) => a - b), TOP, TOP + 40));
  /** Een hek van staal met spijlen, langs x. */
  const rail = (x0, x1, y, z) => out.push(box('staal', x0, x1, y, y + 40, z + 1000, z + 1040), box('staal', x0, x1, y, y + 40, z + 80, z + 110), ...Array.from({ length: Math.round((x1 - x0) / 400) + 1 }, (_, i, all = Math.round((x1 - x0) / 400)) => box('staal', x0 + (i * (x1 - x0 - 30)) / all, x0 + (i * (x1 - x0 - 30)) / all + 30, y, y + 30, z, z + 1000)));
  for (const k of [0, 1]) {
    const [x0, x1, front] = [k * W + (k ? 150 : 0), (k + 1) * W - 150, k ? 0 : CUT];
    out.push(box('isolatie', x0 + 100, x1 - 100, front, D, -350, -200), ...floorOf('prefab', x0 + 10, x1 - 10, front, D, -200, 0));
    for (const f of [1, 2, 3]) out.push(...floorOf('breedplaat', k * W - (k ? 0 : 300), (k + 1) * W, k ? -100 : CUT - 1000, D + 100, f * H - SLAB, f * H, !k));
    for (const f of [0, 1, 2]) out.push(box('dekvloer', x0, x1, front, D, f * H, f * H + 90));
    out.push(box('isolatie', k * W - (k ? 0 : 300), (k + 1) * W, k ? 0 : CUT, D, 3 * H, 3 * H + 160), box('dak', k * W - (k ? 0 : 300), (k + 1) * W, k ? 0 : CUT, D, 3 * H + 160, 3 * H + 180));
    // De achtergevel met balkons, en de voorgevel aan de galerij.
    const rear = [0, 1, 2].flatMap((f) => [[k * W + 900, k * W + 2700, f * H + 900, f * H + 2450], [k * W + 3900, k * W + 4900, f * H + 90, f * H + 2450]]);
    wall(k ? W : 0, (k + 1) * W + (k ? 150 : 0), D, 1, rear, [!k, false]);
    out.push(...rear.flatMap(([a, b, c, d], i) => opening(a, b, c, d, D, 1, i % 2 ? { door: true } : { split: 2 })));
    for (const f of [1, 2]) { out.push(box('prefab', k * W + 3300, k * W + 5500, D + 300, D + 2000, f * H - 250, f * H - 50), box('tegel', k * W + 3300, k * W + 5500, D + 450, D + 2000, f * H + 30, f * H + 80)); rail(k * W + 3300, k * W + 5500, D + 1950, f * H - 50); }
    if (!k) continue;
    const holes = [0, 1, 2].flatMap((f) => [[W + 900, W + 2900, f * H + 900, f * H + 2450], [W + 4200, W + 5200, f * H + 90, f * H + 2450]]);
    wall(W - 150, 2 * W + 150, 0, -1, holes, [false, false]);
    out.push(...holes.flatMap(([a, b, c, d], i) => opening(a, b, c, d, 0, -1, i % 2 ? { door: true } : { split: 2 })));
  }
  // De woningscheidende wand en de wand van het trappenhuis, met op elke laag een woningtoegangsdeur.
  const DOOR = [250, 1250];
  for (const f of [0, 1, 2]) {
    const [z, top] = [f * H, (f + 1) * H - SLAB];
    out.push(box('steen', W - 150, W + 150, -100, D + 100, z, top));
    out.push(box('steen', 2 * W - 150, 2 * W + 150, -100, DOOR[0], z, top), box('steen', 2 * W - 150, 2 * W + 150, DOOR[1], D + 100, z, top), box('steen', 2 * W - 150, 2 * W + 150, ...DOOR, z + 2450, top), box('deur', 2 * W - 30, 2 * W + 30, ...DOOR, z + 90, z + 2450));
  }
  // Het trappenhuis: vloeren met een sparing, en per laag een rechte trap die in de sponning van het bordes ligt.
  // Hij loopt van achter naar voren omhoog, zodat zijn bovenkant aan de open kant ligt.
  const [S0, S1, HEAD, FOOT] = [2 * W + 350, 2 * W + 1550, 1500, 5250];
  const [RISE, GO] = [H / 16, (HEAD - FOOT) / 15];
  const steps = Array.from({ length: 15 }, (_, i) => [[FOOT + i * GO, i * RISE], [FOOT + i * GO, (i + 1) * RISE]]).flat();
  for (const f of [0, 1, 2]) {
    const z = f * H;
    if (f) out.push(...[[2 * W + 150, END, 0, HEAD], [S1 + 50, END, HEAD, FOOT], [2 * W + 150, END, FOOT, D]].map(([a, b, c, d]) => box('prefab', a, b, c, d, z - 200, z)));
    if (f < 2) out.push(shape('beton', S0, S1, [...steps, [HEAD + 10, 15 * RISE], [HEAD + 10, H], [HEAD - 110, H], [HEAD - 110, H - 98], [HEAD, H - 98], [HEAD, H - 360], [FOOT + 2 * GO, 0]].map(([y, h]) => [y, z + h])));
  }
  out.push(...floorOf('prefab', 2 * W + 160, END - 10, 0, D, -200, 0), ...floorOf('breedplaat', 2 * W, END + 300, -100, D + 100, 3 * H - SLAB, 3 * H), box('isolatie', 2 * W, END, 0, D, 3 * H, 3 * H + 160), box('dak', 2 * W, END, 0, D, 3 * H + 160, 3 * H + 180));
  wall(2 * W + 150, END, D, 1, [], [false, true]);
  // De kopgevels zijn dragend: een zwaar binnenblad, isolatie en metselwerk.
  out.push(...gable(bearing, 0, -1, CUT, D, -200, TOP), box('zink', -660, 20, CUT, D + 460, TOP, TOP + 40), ...gable(bearing, END, 1, 0, D, -200, TOP), box('zink', END - 20, END + 660, -20, D + 460, TOP, TOP + 40));
  // Op de eerste verdieping een galerij, los van de gevel op consoles en kolommen; daarboven een balkon.
  out.push(box('prefab', W, END, -1900, -460, H - 120, H + 60));
  rail(W, END, -1880, H + 60);
  out.push(box('prefab', W + 3500, W + 5900, -1900, -300, 2 * H - 250, 2 * H - 50), box('tegel', W + 3500, W + 5900, -1900, -450, 2 * H + 30, 2 * H + 80));
  rail(W + 3500, W + 5900, -1880, 2 * H - 50);
  for (const x of [W + 60, 1.5 * W, 2 * W, END - 200]) out.push(box('staal', x, x + 140, -1860, -1720, -200, H - 120));
  for (const x of [0, W, 2 * W, END]) out.push(box('beton', x - 300, x + 300, x > 0 ? -100 : CUT, D, -900, -350));
  out.push(box('beton', W + 300, END, -450, 100, -900, -350));
  return { solids: out, marks: [
    ['fundering-langsgevel', [1.5 * W, -430, -180]], ['appartement-fundering-woningscheiding', [W, -100, -350]],
    ['appartement-vloer-langsgevel', [W, -100, 2 * H - 100]], ['appartement-vloer-woningscheiding', [W - 150, CUT - 400, H - 100]], ['appartement-balkon', [W + 5100, -1000, 2 * H + 80]], ['appartement-galerij', [W + 4700, -900, H + 60]],
    ['appartement-trapbordes', [2 * W + 950, HEAD, 2 * H]], ['appartement-geveldrager', [W + 1600, -446, 2 * H - 180]],
    ['kozijn-onderdorpel', [W + 1400, -440, 2 * H + 900]], ['kozijn-bovendorpel', [W + 1900, -440, 2 * H + 2450]], ['kozijn-stijl', [W + 2900, -440, 1500]], ['gevelhoek', [-640, D, 1.5 * H]], ['appartement-wand-gevel', [W - 150, -100, H + 1300]],
    ['appartement-woningentree', [2 * W + 150, DOOR[0], 2 * H + 90]], ['appartement-dakrand', [W + 4600, -440, TOP]], ['appartement-dak-woningscheiding', [W, CUT, 3 * H + 100]],
  ] };
}

/** Een klein appartementengebouw in CLT en HSB, met een galerij en een trappenhuis. */
function timberApartments() {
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
    ['verbouw-aanbouw-fundering-bestaand', [W + 250, -300, -500]], ['verbouw-aanbouw-fundering-los', [W + 1500, -200, 0]], ['verbouw-aanbouw-dak-bestaand', [X - 300, -260, H - 150]],
  ] };
}

/**
 * Het koetshuis tegen de topgevel van het oude huis, met een leien dak en een steekkap erin. Rechts liggen de
 * lagen open: beschot, isolatie, een nieuwe onderlaag en de leien. De leien zijn groter getekend dan ze zijn.
 * `x` is de topgevel; de voorgevel van het koetshuis staat 1400 voor die van het huis.
 */
function coachHouse(x) {
  const [L, FRONT, BACK, T, EAVE, PITCH] = [4800, -1400, 3400, 300, 2900, 0.95];
  const [RIDGE, END, OPEN] = [(FRONT + BACK) / 2, x + L, x + L - 1150];
  const [MID, HALF] = [x + 1900, 900];
  const [BED, TOP] = [240, 290];
  const roofAt = (y) => EAVE + Math.min(y - FRONT, BACK - y) * PITCH;
  const out = [];
  const old = (...rest) => out.push(seamless(box('bestaandsteen', ...rest)));
  const strip = (material, x0, x1, a, b, lo, hi) => shape(material, x0, x1, [[a, roofAt(a) + lo], [b, roofAt(b) + lo], [b, roofAt(b) + hi], [a, roofAt(a) + hi]]);
  /** Een vorm in het vlak x-z, over een diepte van y0 tot y1. */
  const across = (material, y0, y1, points) => ({ ...shape(material, y0, y1, points.map(([px, pz]) => [-px, pz])), aim: [0, 90], move: [0, 0, 0] });

  // De muren, met inrijdeuren in de voorgevel en een hooiluik in de steekkap.
  const [LEFT, RIGHT, HEAD] = [MID - 750, MID + 750, 2350];
  old(x, LEFT, FRONT, FRONT + T, -600, EAVE); old(RIGHT, END, FRONT, FRONT + T, -600, EAVE); old(LEFT, RIGHT, FRONT, FRONT + T, HEAD, EAVE); old(LEFT, RIGHT, FRONT, FRONT + T, -600, -60);
  old(x, END, BACK - T, BACK, -600, EAVE);
  out.push(seamless(shape('bestaandsteen', x, x + T, [[FRONT, -600], [0, -600], [0, roofAt(0)], [FRONT, EAVE]])));
  out.push(shape('bestaandsteen', END - T, END, [[FRONT, -600], [BACK, -600], [BACK, EAVE], [RIDGE, roofAt(RIDGE)], [FRONT, EAVE]]));
  out.push(box('oudhout', x, END - T, FRONT + T, BACK - T, -80, 0));
  out.push(box('deur', LEFT, MID - 8, FRONT + 90, FRONT + 150, -40, HEAD), box('deur', MID + 8, RIGHT, FRONT + 90, FRONT + 150, -40, HEAD), box('oudbeton', LEFT - 120, RIGHT + 120, FRONT - 14, FRONT + 60, HEAD, HEAD + 190));
  out.push(across('bestaandsteen', FRONT - 80, FRONT + T, [[MID - HALF - 40, EAVE - 70], [MID + HALF + 40, EAVE - 70], [MID, EAVE + HALF * PITCH]]), box('deur', MID - 230, MID + 230, FRONT - 110, FRONT - 80, EAVE - 20, EAVE + 440));

  // Sporen en beschot, met de isolatie erop en een nieuwe onderlaag voor de leien.
  for (let at = x + 200; at < END - T; at += 640) out.push(strip('oudhout', at, at + 110, FRONT + 60, RIDGE, -140, 0), strip('oudhout', at, at + 110, RIDGE, BACK - 60, -140, 0));
  for (const [material, lo, hi, end] of [['oudhout', 0, 30, END - 60], ['isolatie', 30, 210, OPEN + 650], ['lat', 210, BED, OPEN + 250]]) out.push(strip(material, x, end, FRONT - 60, RIDGE, lo, hi), strip(material, x, END - 60, RIDGE, BACK + 60, lo, hi));

  // De leien, rij voor rij in halfsteensverband; elke rij ligt met zijn voet op de rij eronder.
  const [WIDE, ROW] = [300, 170];
  const shade = (row, k) => ['lei', 'leilicht', 'lei', 'leidonker', 'lei', 'leilicht', 'leidonker'][(row * 3 + k * 5 + row * k) % 7];
  const row = (n, from, to, limit, draw) => {
    for (let k = 0, a = from - (n % 2) * (WIDE / 2); a < to - 20; k += 1, a += WIDE) if (a + WIDE <= limit || limit >= to) draw(shade(n, k), Math.max(a, from) + 4, Math.min(a + WIDE, to) - 4);
  };
  for (const back of [false, true]) {
    const side = (y) => (back ? FRONT + BACK - y : y);
    for (let n = 0, y = FRONT - 110; y < RIDGE - 40; n += 1, y += ROW) {
      const head = Math.min(y + ROW + 30, RIDGE);
      const slate = (material, a, b) => out.push(shape(material, a, b, [[side(y), roofAt(side(y)) + BED + 12], [side(head), roofAt(side(head)) + BED], [side(head), roofAt(side(head)) + BED + 22], [side(y), roofAt(side(y)) + TOP]]));
      // Rond de steekkap lopen de leien tot net onder het andere dakvlak.
      const gap = back ? 0 : HALF - (y - FRONT) - 130;
      if (gap > 0) { row(n, x, MID - gap, Infinity, slate); row(n, MID + gap, END, OPEN - n * 70, slate); } else row(n, x, END - 40, back ? Infinity : OPEN - n * 70, slate);
    }
  }
  // De steekkap: twee kleine dakvlakken en in elke kil een goot van zink.
  const small = (u) => EAVE + (HALF - u) * PITCH;
  for (const dir of [-1, 1]) {
    for (let n = 0, u = HALF + 60; u > 40; n += 1, u -= ROW) {
      const head = Math.max(u - ROW - 30, 0);
      row(n, FRONT - 150, FRONT + HALF - head, Infinity, (material, a, b) => out.push(across(material, a, b, [[MID + dir * u, small(u) + BED + 12], [MID + dir * head, small(head) + BED], [MID + dir * head, small(head) + BED + 22], [MID + dir * u, small(u) + TOP]])));
    }
    out.push(across('lat', FRONT - 200, FRONT - 150, [[MID, small(0) - 40], [MID + dir * (HALF + 90), small(HALF + 90) - 40], [MID + dir * (HALF + 90), small(HALF + 90) + TOP + 20], [MID, small(0) + TOP + 20]]));
    const lean = Math.atan(PITCH / Math.SQRT2);
    const rise = Math.sin(lean);
    const reach = (HALF * Math.SQRT2) / Math.cos(lean);
    out.push({ ...shape('zink', 0, reach, [[-95, 95 * rise + 4], [0, 4], [95, 95 * rise + 4], [95, 95 * rise + 14], [0, 14], [-95, 95 * rise + 14]]), aim: [(lean * 180) / Math.PI, dir < 0 ? 45 : 135], move: [MID + dir * HALF, FRONT, EAVE + TOP + 22] });
  }
  out.push(across('lood', FRONT - 205, FRONT + HALF, [[MID - 150, small(150) + TOP + 6], [MID - 35, small(35) + TOP + 6], [MID - 35, small(0) + TOP + 80], [MID + 35, small(0) + TOP + 80], [MID + 35, small(35) + TOP + 6], [MID + 150, small(150) + TOP + 6], [MID, small(0) + TOP - 60]]));
  // Lood op de nok en langs de topgevel, een windveer aan de vrije kant en de houten goot.
  const high = roofAt(RIDGE) + TOP;
  out.push(shape('lood', x, OPEN - 1000, [[RIDGE - 200, high - 184], [RIDGE - 45, high - 37], [RIDGE - 45, high + 110], [RIDGE + 45, high + 110], [RIDGE + 45, high - 37], [RIDGE + 200, high - 184], [RIDGE, high - 60]]));
  out.push(strip('lood', x, x + 14, 0, RIDGE, BED, 470), strip('lood', x, x + 14, RIDGE, BACK, BED, 470), strip('lat', x - 60, x, FRONT - 190, 0, -40, TOP + 30));
  const gutter = (a, b) => out.push(shape('lat', a, b, [[0, -190], [0, 0], [-30, 0], [-30, -150], [-330, -150], [-330, 0], [-400, 0], [-360, -190]].map(([y, z]) => [FRONT + y, EAVE + z])), box('zink', a, b, FRONT - 325, FRONT - 35, EAVE - 148, EAVE - 130));
  gutter(x, MID - HALF - 110); gutter(MID + HALF + 110, END);
  return { solids: out, spots: { roof: [OPEN - 420, FRONT + 850, roofAt(FRONT + 850) + TOP], eaves: [x + 400, FRONT - 400, EAVE - 80], ridge: [MID - 500, RIDGE, high + 110], wall: [x + 14, 260, roofAt(260) + 400], verge: [x - 60, FRONT + 550, roofAt(FRONT + 550) + 150], valley: [MID - HALF / 2, FRONT + HALF / 2, roofAt(FRONT + HALF / 2) + TOP + 10], insulation: [OPEN + 450, FRONT + 1650, roofAt(FRONT + 1650) + 210] } };
}

/**
 * Een oud huis met een trapgevel, een steil pannendak en houten balklagen, en een koetshuis met een leien dak
 * ernaast. De hoek vooraan is weggesneden. Oud werk is licht, wat is hersteld heeft kleur.
 */
function restoration() {
  const [D, W, T, EAVE, FLOOR] = [10400, 7200, 330, 5700, 3100];
  const [CX, CY] = [3700, 3300];
  const PITCH = 1.1;
  const roofAt = (y) => EAVE + 40 + Math.min(y, W - y) * PITCH;
  const out = [];
  const old = (...rest) => out.push(box('bestaandsteen', ...rest));
  // De voet van de weggesneden muren blijft staan; daar rust ook de begane grond op.
  old(0, D, 0, T, -600, -250); old(0, T, T, CY, -600, -250);
  out.push(box('oudhout', T, D - T, T, W - T, -80, 0));
  out.push(box('grond', -1100, 0, 0, W + 1100, -600, -200), box('grond', -1100, D, -1100, 0, -600, -200), box('grond', D - 1100, D, -2500, -1100, -600, -200), box('grond', D, D + 5900, -2500, -1400, -600, -200));
  // De langsgevel met vensters, de achterkant en de topgevel achteraan.
  const LOW = [[CX + 1000, CX + 2200, 900, 2500], [D - 1900, D - 700, 900, 2500]];
  const HIGH = [[CX + 1000, CX + 2200, 3900, 5150], [D - 1900, D - 700, 3900, 5150]];
  out.push(...[...facade([['bestaandsteen', T]], CX, D, -250, FLOOR, T, -1, LOW), ...facade([['bestaandsteen', T]], CX, D, FLOOR, EAVE, T, -1, HIGH)].map((s) => (s.part === 'bestaandsteen' ? seamless(s) : s)));
  for (const [a, b, z] of [...LOW, ...HIGH]) out.push(box('oudbeton', a - 60, b + 60, -50, 120, z - 90, z));
  old(0, D, W - T, W, -250, EAVE);
  out.push(shape('bestaandsteen', D - T, D, [[T, -250], [W - T, -250], [W - T, roofAt(W - T) - 120], [W / 2, roofAt(W / 2) - 120], [T, roofAt(T) - 120]]));
  // De trapgevel: elke trede steekt boven het dak uit.
  const STEP = 620;
  for (const [a, b, c, d] of [[CY, 4300, -250, 2500], [5500, W - T, -250, 2500], [4300, 5500, -250, 700], [CY, W - T, 2500, EAVE]]) out.push(seamless(box('bestaandsteen', 0, T, a, b, c, d)));
  out.push(box('kozijn', 90, 200, 4300, 5500, 700, 790), box('kozijn', 90, 200, 4300, 5500, 2410, 2500), box('kozijn', 90, 200, 4300, 4390, 790, 2410), box('kozijn', 90, 200, 5410, 5500, 790, 2410), box('kozijn', 90, 200, 4860, 4940, 790, 2410), box('ruit', 130, 160, 4390, 5410, 790, 2410));
  for (let k = 0; ; k += 1) {
    const far = Math.min(W, W - (k * STEP) / PITCH + 420);
    if (far < W / 2 + 350) break;
    old(0, T, Math.max(CY, W - far), far, EAVE + k * STEP, EAVE + (k + 1) * STEP);
    out.push(box('oudbeton', -40, T + 40, Math.max(CY, W - far) - (W - far > CY ? 40 : 0), far + 40, EAVE + (k + 1) * STEP, EAVE + (k + 1) * STEP + 60));
  }
  // Twee balklagen van gevel tot gevel. Bij de snede heeft elke laag een herstelde balkkop.
  for (const [z, fix] of [[FLOOR, 'lat'], [EAVE, 'epoxy']]) {
    out.push(box('oudhout', T, CX, CY + 250, W - T, z - 45, z), box('oudhout', CX + 500, D - T, T, W - T, z - 45, z));
    for (let x = T + 500, n = 0; x < D - T - 200; x = n ? x + 1050 : CX + 30) {
      if (x < CX - 200) { out.push(box('oudhout', x, x + 210, CY, W - 120, z - 325, z - 45), box('oudhout', x + 1050, x + 1260, CY, W - 120, z - 325, z - 45), box('oudhout', x + 2100, x + 2310, CY, W - 120, z - 325, z - 45)); n = 0; x = CX + 30; }
      if (n) out.push(box('oudhout', x, x + 210, 120, W - 120, z - 325, z - 45));
      else if (fix === 'epoxy') out.push(box(fix, x, x + 210, 120, 800, z - 325, z - 45), box('oudhout', x, x + 210, 800, W - 120, z - 325, z - 45));
      else out.push(shape(fix, x, x + 210, [[120, z - 325], [1550, z - 325], [1550, z - 290], [700, z - 80], [700, z - 45], [120, z - 45]]), shape('oudhout', x, x + 210, [[1550, z - 325], [W - 120, z - 325], [W - 120, z - 45], [700, z - 45], [700, z - 80], [1550, z - 290]]));
      n += 1;
    }
  }
  // Binnenisolatie op de verdieping.
  out.push(...facade([['isolatie', 90]], CX, D - T, FLOOR, EAVE - 330, T, 1, HIGH).filter((s) => s.part === 'isolatie'));
  // Achterzetraam achter het venster op de verdieping.
  const [A, B, Z0, Z1] = HIGH[0];
  out.push(box('lat', A, B, T + 20, T + 80, Z0, Z0 + 80), box('lat', A, B, T + 20, T + 80, Z1 - 80, Z1), box('lat', A, A + 80, T + 20, T + 80, Z0 + 80, Z1 - 80), box('lat', B - 80, B, T + 20, T + 80, Z0 + 80, Z1 - 80), box('ruit', A + 80, B - 80, T + 40, T + 60, Z0 + 80, Z1 - 80));
  // Herstel aan de vensters beneden: een aangeheelde dorpel en een nieuwe voet onder een stijl.
  out.push(box('menie', LOW[0][0] + 85, LOW[0][1] - 85, 50, 90, 902, 975), shape('menie', LOW[1][0] - 4, LOW[1][0] + 94, [[62, 900], [186, 900], [186, 1300], [62, 1550]]));
  // Metselwerk: een scheur met staven in de voegen, en een opnieuw gemetselde buitenschil.
  const CRACK = CX + 3050;
  for (let k = 0; k < 9; k += 1) out.push(box('trasraam', CRACK + k * 75, CRACK + k * 75 + 26, -6, 0, 1100 + k * 190, 1290 + k * 190), box('trasraam', CRACK + k * 75, CRACK + (k + 1) * 75 + 26, -6, 0, 1290 + k * 190 - 24, 1290 + k * 190));
  for (const k of [1, 4, 7]) out.push(box('menie', CRACK + k * 75 - 560, CRACK + k * 75 + 600, -14, 0, 1240 + k * 190, 1275 + k * 190));
  out.push(box('metselwerk', CX, CX + 850, -12, 110, -190, 1500));
  // Het dak: sporen, beschot, isolatie en pannen, bij de snede stap voor stap teruggelegd.
  const strip = (material, x0, x1, a, b, lo, hi) => shape(material, x0, x1, [[a, roofAt(a) + lo], [b, roofAt(b) + lo], [b, roofAt(b) + hi], [a, roofAt(a) + hi]]);
  const TOP = W / 2;
  for (let x = T + 150; x < D - T; x += 850) out.push(strip('oudhout', x, x + 130, x < CX ? CY : 150, TOP, -150, 0), strip('oudhout', x, x + 130, TOP, W - 150, -150, 0));
  const layers = [['oudhout', 0, 30, 350], ['isolatie', 30, 220, 900], ['oudepan', 220, 330, 1600]];
  for (const [material, lo, hi, back] of layers) out.push(strip(material, CX + back, D, material === 'oudepan' ? -230 : -60, TOP, lo, hi), strip(material, T, CX + back, CY + back * 0.35, TOP, lo, hi), strip(material, T, D, TOP, W + (material === 'oudepan' ? 230 : 60), lo, hi));
  out.push(shape('vorst', T, D, [[TOP - 170, roofAt(TOP) + 190], [TOP + 170, roofAt(TOP) + 190], [TOP + 110, roofAt(TOP) + 430], [TOP - 110, roofAt(TOP) + 430]]));
  // Lood langs de trapgevel, een windveer achteraan en de houten goot op klossen.
  out.push(strip('zink', T, T + 230, CY + 560, TOP - 170, 330, 350), box('zink', T, T + 14, CY + 560, CY + 1500, roofAt(CY + 560) + 330, roofAt(CY + 560) + 480));
  out.push(strip('lat', D, D + 70, -260, TOP, -40, 390), strip('lat', D, D + 70, TOP, W + 260, -40, 390));
  for (let x = CX + 60; x < D; x += 900) out.push(box('oudhout', x, x + 110, -420, 0, EAVE - 330, EAVE - 230));
  out.push(shape('lat', CX, D, [[0, EAVE - 230], [0, EAVE - 40], [-30, EAVE - 40], [-30, EAVE - 190], [-370, EAVE - 190], [-370, EAVE - 40], [-440, EAVE - 40], [-400, EAVE - 230]]), box('zink', CX, D, -365, -35, EAVE - 188, EAVE - 170));
  const slates = coachHouse(D);
  out.push(...slates.solids);
  const { roof, eaves, ridge, wall, verge, valley, insulation } = slates.spots;
  const at = (id, spot) => [`restauratie-${id}`, spot];
  return { solids: out, marks: [
    at('balkkop-houtlas', [CX + 30, 900, FLOOR - 180]), at('balkkop-epoxy', [CX + 30, 450, EAVE - 180]), at('scheur-lintvoegwapening', [CRACK + 350, -15, 2060]), at('buitenschil-inboeten', [CX + 420, -15, 600]),
    at('onderdorpel-aangeheeld', [LOW[0][0] + 600, 50, 940]), at('kozijnstijl-aangelast', [LOW[1][0] + 40, 60, 1250]), at('achterzetraam', [(A + B) / 2, 60, (Z0 + Z1) / 2]), at('binnenisolatie-balkkop', [CX, T + 60, FLOOR + 900]),
    at('dakvoet-bakgoot', [CX + 2600, -430, EAVE - 100]), at('dak-buitenisolatie', [CX + 1250, 1500, roofAt(1500) + 220]), at('nok-mortel', [CX + 3000, TOP, roofAt(TOP) + 430]), at('dak-topgevel-lood', [T + 120, CY + 700, roofAt(CY + 700) + 350]), at('dakrand-windveer', [D + 40, 1300, roofAt(1300) + 390]),
    at('leien-dakvlak', roof), at('leien-dakvoet', eaves), at('leien-nok', ridge), at('leien-opgaand-werk', wall), at('leien-dakrand', verge), at('leien-kil', valley), at('leien-buitenisolatie', insulation),
  ] };
}

/**
 * Een vrijstaande villa in een van de bouwsystemen: twee lagen met een pannendak en een lage vleugel met
 * een plat dak. De hoek vooraan is weggesneden. De details zijn die van de seriematige woningbouw.
 */
function villa(system = 'kalkzandsteen') {
  const build = SYSTEMS[system];
  const layers = layersOf(build);
  const wall = (...rest) => brickWall(layers, ...rest);
  const [W, D, CUT, EAVES] = [10800, 9000, 4300, 5700];
  const [TAN, UP] = [Math.tan((40 * Math.PI) / 180), 1 / Math.cos((40 * Math.PI) / 180)];
  const MID = 5000;
  const FRONT = [300, 1300, 2500];
  const under = (y) => EAVES + 330 + Math.min(y, D - y) * TAN;
  const thick = 300 * UP;
  const out = [];
  const band = (material, a, b, y0, y1, lo, hi, back) => { const side = (y) => (back ? D - y : y); return shape(material, a, b, [[side(y0), under(y0) + lo], [side(y1), under(y1) + lo], [side(y1), under(y1) + hi], [side(y0), under(y0) + hi]]); };
  const roof = (a, b, y0, back = false) => {
    out.push(band('clt', a, b, y0, D / 2, 0, 40, back), band('isolatie', a, b, y0, D / 2, 40, thick, back), band('lat', a, b, y0 - 60, D / 2, thick, thick + 45, back));
    out.push(...tileRows(a, b, y0, D / 2, D, (y) => under(y) + thick + 45, back, [...(a === -470 ? [-1] : []), ...(b === W + 470 ? [1] : [])]));
  };
  const gableWall = (material, a, b, y0, y1, more) => shape(material, a, b, [[y0, -200], [y1, -200], [y1, under(y1) + more], ...(y0 < D / 2 ? [[D / 2, under(D / 2) + more]] : []), [y0, under(y0) + more]]);

  // De vloeren steken links trapsgewijs uit de doorsnede.
  out.push(box('isolatie', 150, W - 150, FRONT[0] + 500, D, -350, -200));
  for (const [n, z] of [0, 2850, EAVES].entries()) {
    // In een villa zijn de verdiepingsvloeren bij kalkzandsteen van breedplaat.
    const kind = !z ? 'prefab' : build.floor === 'prefab' ? 'breedplaat' : build.floor;
    out.push(...floorOf(kind, 0, MID, FRONT[n], D, z - 200, z, true), box('dekvloer', 140, MID, FRONT[n] + 1900, D, z, z + 75));
    out.push(...floorOf(kind, MID, W, 0, D, z - 200, z), box('dekvloer', MID, W - 140, 0, D, z, z + 75));
  }
  for (const [z0, z1] of [[0, 2650], [2850, EAVES - 200]]) out.push(box(build.wall, MID - 60, MID + 60, CUT, D, z0, z1));
  // De gevels.
  const TOPS = [EAVES - 200, EAVES + 40, EAVES - 60];
  const front = [[MID + 500, MID + 1650, 0, 2450], [MID + 2500, MID + 5000, 850, 2450], [MID + 700, MID + 2300, 3750, 5200], [MID + 3200, MID + 4900, 3750, 5200]];
  const rear = [[900, 3900, 0, 2450], [5200, 7000, 900, 2450], [900, 2700, 3750, 5200], [5200, 7000, 3750, 5200], [8200, 9700, 3750, 5200]];
  out.push(...wall(MID, W, -200, TOPS, 0, -1, front, [false, true]), ...front.flatMap(([a, b, c, d], i) => opening(a, b, c, d, 0, -1, i ? { split: 2 } : { door: true })));
  out.push(...wall(0, W, -200, TOPS, D, 1, rear, [true, true]), ...rear.flatMap(([a, b, c, d], i) => opening(a, b, c, d, D, 1, { split: i ? 2 : 3 })));
  let depth = 0;
  for (const [i, [material, d]] of layers.entries()) {
    const past = [0, 330, 440][i];
    out.push({ ...gableWall(material, -depth - d, -depth, CUT, D + past, i ? thick - 20 : 0), gable: true }, gableWall(material, W + depth, W + depth + d, -past, D + past, i ? thick - 20 : 0));
    depth += d;
  }
  // Het dak, met gevelpannen langs beide kopgevels en een nok.
  roof(-470, MID, CUT); roof(MID, W + 470, -330); roof(-470, W + 470, -330, true);
  out.push(band('kozijn', MID, W + 470, -355, -330, -40, thick + 60), band('kozijn', -470, W + 470, -355, -330, -40, thick + 60, true));
  const ridge = under(D / 2) + thick + 60;
  out.push(...ridgeTiles(-495, W + 495, D / 2, ridge - 32));
  const gutter = (a, b, y, dir) => shape('zink', a, b, [[0, 130], [0, 0], [150, 0], [150, 130], [135, 130], [135, 15], [15, 15], [15, 130]].map(([p, q]) => [y + dir * p, EAVES - 60 + q]));
  out.push(gutter(MID, W + 470, -480, -1), gutter(-470, W + 470, D + 480, 1));
  const z = (y, h) => [y, under(y) + thick + h];
  const [r0, r1, s0, s1] = [MID + 2200, MID + 3400, 1500, 2600];
  for (const [a, b, p, q] of [[r0, r0 + 80, s0, s1], [r1 - 80, r1, s0, s1], [r0, r1, s0, s0 + 70], [r0, r1, s1 - 70, s1]]) out.push(shape('kozijn', a, b, [z(p, 80), z(q, 80), z(q, 190), z(p, 190)]));
  out.push(shape('ruit', r0 + 80, r1 - 80, [z(s0 + 70, 150), z(s1 - 70, 150), z(s1 - 70, 175), z(s0 + 70, 175)]));

  // De lage vleugel met een grote pui en een plat dak.
  const [X0, X1, Y0, Y1] = [W + 440, W + 5600, 1500, 7800];
  const pui = [X0 + 700, X1 - 900, 0, 2350];
  out.push(box('isolatie', X0, X1, Y0, Y1, -350, -200), ...floorOf('prefab', X0, X1, Y0, Y1, -200, 0), box('dekvloer', X0, X1, Y0, Y1, 0, 75));
  out.push(...wall(X0, X1, -200, [2700, 3240, 3240], Y0, -1, [pui], [false, true]), ...opening(...pui, Y0, -1, { split: 3 }).filter((p) => p.part !== 'beton'), ...wall(X0, X1, -200, [2700, 3240, 3240], Y1, 1, [], [false, true]));
  let side = 0;
  for (const [i, [material, d]] of layers.entries()) { const past = [0, 330, 440][i]; out.push(box(material, X1 + side, X1 + side + d, Y0 - past, Y1 + past, -200, i ? 3240 : 2700)); side += d; }
  const L = [X0 + 2000, X0 + 3200, 4000, 5200];
  for (const [a, b, c, d] of [[X0, L[0], Y0, Y1], [L[1], X1, Y0, Y1], [L[0], L[1], Y0, L[2]], [L[0], L[1], L[3], Y1]]) out.push(box(build.floor === 'prefab' ? 'prefab' : build.floor === 'gietwerk' ? 'gietwerk' : 'clt', a, b, c, d, 2700, 2900), box('isolatie', a, b, c, d, 2900, 3080), box('dak', a, b, c, d, 3080, 3110));
  out.push(box('kozijn', L[0], L[0] + 80, L[2], L[3], 2900, 3330), box('kozijn', L[1] - 80, L[1], L[2], L[3], 2900, 3330), box('kozijn', L[0], L[1], L[2], L[2] + 80, 2900, 3330), box('kozijn', L[0], L[1], L[3] - 80, L[3], 2900, 3330), box('ruit', ...L, 3330, 3380));
  out.push(box('zink', X0, X1 + 460, Y0 - 460, Y0 - 300, 3240, 3280), box('zink', X0, X1 + 460, Y1 + 300, Y1 + 460, 3240, 3280), box('zink', X1 + 300, X1 + 460, Y0 - 300, Y1 + 300, 3240, 3280), box('tegel', X0, X1, Y0 - 2300, Y0 - 450, -140, -60), box('tegel', MID + 200, MID + 1950, -1700, -440, -140, -60));

  // Fundering en grond.
  const pile = (x, y) => box('prefab', x - 145, x + 145, y - 145, y + 145, -2700, -850);
  out.push(box('beton', -410, 110, FRONT[0] + 300, D, -850, -350), box('beton', W - 110, W + 410, 0, D, -850, -350), box('beton', MID, W + 410, -500, 0, -850, -350), box('beton', -410, W + 410, D, D + 500, -850, -350), box('beton', X0, X1 + 440, Y0 - 470, Y0, -850, -350), box('beton', X0, X1 + 440, Y1, Y1 + 470, -850, -350), box('beton', X1, X1 + 440, Y0, Y1, -850, -350));
  for (const [x, y] of [[-150, 1100], [-150, 4700], [-150, D + 250], [3600, D + 250], [7200, D + 250], [W + 150, D + 250], [MID + 300, -250], [8000, -250], [W + 150, -250], [X1 + 220, Y0 - 230], [X1 + 220, Y1 + 230], [X0 + 2600, Y0 - 230], [X0 + 2600, Y1 + 230]]) out.push(pile(x, y));
  const right = X1 + 1500;
  out.push(box('grond', -1500, -410, FRONT[0] + 300, D + 1700, -850, -140), box('grond', -410, right, D + 500, D + 1700, -850, -140), box('grond', W + 410, right, Y1 + 470, D + 500, -850, -140), box('grond', X1 + 440, right, Y0 - 470, Y1 + 470, -850, -140), box('grond', W + 410, right, -1900, Y0 - 470, -850, -140), box('grond', MID, W + 410, -1900, -500, -850, -140));
  return { solids: out, marks: Object.entries({
    'fundering-langsgevel': [MID + 3300, -400, -300], 'fundering-kopgevel': [-150, FRONT[0] + 300, -300], 'fundering-voordeur': [MID + 1100, -440, -60], 'fundering-schuifpui': [X0 + 2200, Y0 - 440, 0],
    'verdiepingsvloer-langsgevel': [MID, -100, 2750], 'verdiepingsvloer-kopgevel': [-60, CUT, 2750],
    'kozijn-onderdorpel': [MID + 3700, -480, 820], 'kozijn-bovendorpel': [MID + 3700, -440, 2500], 'kozijn-stijl': [MID + 5000, -440, 4500], 'voordeur-bovendorpel': [MID + 1100, -440, 2450],
    gevelhoek: [W + 440, -440, 4400], dakvoet: [MID + 800, -400, EAVES + 100], nok: [0.3 * W, CUT, ridge - 150], 'dak-kopgevel': [-300, CUT, under(CUT) + 150],
    dakraam: [(r0 + r1) / 2, s0, under(s0) + thick + 150], dakrand: [X1 + 440, Y0 + 2500, 3240], lichtkoepel: [L[0] + 600, L[2], 3350],
  }) };
}

/** De plekken in de demonstratiehal, voor elk materiaal. `only` staat bij een plek die maar bij één dak of gevel bestaat, of alleen met een kraanbaan. */
export const HALL_PLACES = {
  kolomvoet: ['H-01', 'Fundering met kolomvoet', 'Foundation with column base'], plint: ['H-02', 'Gevel op de funderingsbalk', 'Facade on the foundation beam'],
  knie: ['H-03', 'Kolom met dakligger', 'Column with roof beam'], 'nok-spant': ['H-04', 'Nok van het spant', 'Ridge of the frame'], gording: ['H-05', 'Dak op het spant', 'Roof on the frame'],
  'dakrand-langs': ['H-06', 'Dakrand met goot', 'Eaves with gutter'], 'dakrand-kop': ['H-07', 'Dakrand van de kopgevel', 'Roof edge of the end wall'], 'gevel-kolom': ['H-08', 'Gevel tegen de kolom', 'Facade against the column'],
  'hoek-hal': ['H-09', 'Hoek van de gevel', 'Corner of the facade'], overheaddeur: ['H-10', 'Overheaddeur, bovenkant', 'Overhead door, head'], windverband: ['H-11', 'Windverband op de kolom', 'Bracing on the column'], lichtstraat: ['H-12', 'Lichtstraat in de nok', 'Rooflight along the ridge'],
  'deur-onder': ['H-13', 'Overheaddeur, onderkant', 'Overhead door, foot'], 'deur-zij': ['H-14', 'Overheaddeur, zijkant', 'Overhead door, jamb'], laadkuil: ['H-15', 'Laadkuil met dockleveller', 'Loading dock with leveller'], loopdeur: ['H-16', 'Loopdeur, onderkant', 'Personnel door, foot'],
  'raam-onder': ['H-17', 'Raam in de gevel, onderkant', 'Window in the facade, sill'], 'raam-boven': ['H-18', 'Raam in de gevel, bovenkant', 'Window in the facade, head'], tussenvloer: ['H-19', 'Tussenvloer tegen de gevel', 'Intermediate floor at the facade'], vloerrand: ['H-20', 'Vloerrand met hekwerk', 'Floor edge with balustrade'],
  'hoge-plint': ['H-21', 'Hoge betonplint onder het paneel', 'High concrete plinth below the panel', { facade: 'sandwich' }], elementnaad: ['H-22', 'Naad tussen elementen', 'Joint between elements', { facade: 'beton' }], brandwand: ['H-23', 'Brandwand onder het dak', 'Fire wall below the roof'],
  kraanbaan: ['H-24', 'Kraanbaan aan de kolom', 'Crane runway on the column', { crane: 'met' }], dakafvoer: ['H-25', 'Afvoer in het platte dak', 'Outlet in the flat roof', { roof: 'plat' }],
};
/** De hal waarin elke gevel een andere opbouw heeft: per gevel de opbouw, en per plek de gevel waar het nummer staat. */
export const MIXED = 'gemengd';
const SIDES = { voor: 'beton', links: 'gevelplaat', rechts: 'sandwich', achter: 'binnendoos' };
const ON = { 'dakrand-kop': 'links', 'raam-onder': 'links', 'raam-boven': 'links', tussenvloer: 'achter', 'hoge-plint': 'rechts' };
/** De gevelopbouw die bij een plek hoort, als elke gevel een andere heeft. */
export const facadeAt = (place, facade) => (facade === MIXED ? SIDES[ON[place] ?? 'voor'] : facade);

/** Hoe een gevel is opgebouwd: de lagen van binnen naar buiten, gemeten vanaf de kolom, met de maat van de platen langs en omhoog. */
const CLAD = {
  sandwich: { from: 350, layers: [['paneel', 120, 250, 1100, 0]] },
  binnendoos: { from: 350, layers: [['cprofiel', 0, 129, 0, 600], ['isolatie', 130, 190, 0, 0], ['paneel', 191, 226, 414, 0, 24]] },
  gevelplaat: { from: 350, layers: [['cprofiel', 0, 129, 0, 600], ['isolatie', 130, 190, 0, 0], ['gording', 191, 217, 600, 0, 540], ['gevelplaat', 218, 226, 1200, 2500, 10]] },
  beton: { from: -350, layers: [['prefab', 40, 140, 6000, [2850, 4300], 20], ['isolatie', 141, 259, 0, 0], ['beton', 260, 330, 6000, [2850, 4300], 20]] },
};

/**
 * Een demonstratiehal van 30 bij 18 meter met spanten om de 6 meter, in staal, gelamineerd hout of
 * prefab beton. De hoek vooraan is open, zodat de draagconstructie te zien is. Het dak helt of is plat.
 * De gevel is overal gelijk, of elke gevel heeft een andere opbouw; een betonnen hal heeft altijd wanden van beton.
 * Een kraanbaan met loopkraan is een keuze.
 */
function hall(system = 'staal', { roof = 'hellend', facade = MIXED, crane = 'zonder' } = {}) {
  const [LONG, WIDE, STEP, H] = [30000, 18000, 6000, 6000];
  const [flat, concrete] = [roof === 'plat', system === 'beton'];
  const TAN = flat ? 0 : Math.tan((6 * Math.PI) / 180);
  const out = [];
  const [steel, timber] = [system === 'staal', system === 'hout'];
  const BEAM = steel ? 450 : timber ? 760 : 800;
  /** De onderkant van het dak op een plek in de breedte. */
  const roofAt = (y) => H + Math.min(y, WIDE - y) * TAN;
  const MIDDLE = WIDE / 2;
  const slanted = (material, x0, x1, y0, y1, lo, hi) => shape(material, x0, x1, [[y0, roofAt(y0) + lo], ...(y0 < MIDDLE && y1 > MIDDLE ? [[MIDDLE, roofAt(MIDDLE) + lo]] : []), [y1, roofAt(y1) + lo], [y1, roofAt(y1) + hi], ...(y0 < MIDDLE && y1 > MIDDLE ? [[MIDDLE, roofAt(MIDDLE) + hi]] : []), [y0, roofAt(y0) + hi]]);
  // Bij staal en hout liggen er gordingen op het spant; op beton en bij een plat dak draagt de dakplaat zelf van spant naar spant.
  const PURLIN = flat ? 0 : steel ? 200 : timber ? 240 : 0;
  const top = -PURLIN;

  for (let i = 0; i <= LONG / STEP; i += 1) {
    const x = i * STEP;
    for (const [y, out_] of [[0, -1], [WIDE, 1]]) {
      const inward = -out_;
      const span = (a, b) => [y + inward * a, y + inward * b].sort((p, q) => p - q);
      out.push(box('beton', x - 800, x + 800, ...span(-655, 945), -1200, -800), box('beton', x - 300, x + 300, ...span(-410, 450), -800, steel ? -380 : -80));
      const head = roofAt(0) + top;
      if (steel) {
        const [f0, f1] = [span(0, 14), span(276, 290)];
        out.push(box('menie', x - 150, x + 150, ...f0, -330, head), box('menie', x - 150, x + 150, ...f1, -330, head), box('menie', x - 6, x + 6, ...span(14, 276), -330, head), box('staal', x - 160, x + 160, ...span(-35, 325), -350, -330));
      } else if (timber) out.push(box('gelamineerd', x - 100, x + 100, ...span(0, 560), 60, head - BEAM + 90), box('staal', x - 8, x + 8, ...span(90, 470), -80, 320), box('staal', x - 130, x + 130, ...span(20, 540), -80, -60));
      else out.push(box('prefab', x - 220, x + 220, ...span(0, 440), -80, head - BEAM + 40), box('prefab', x - 220, x - 130, ...span(0, 440), head - BEAM + 40, head), box('prefab', x + 130, x + 220, ...span(0, 440), head - BEAM + 40, head));
    }
    if (steel) {
      // Een gewalste ligger met een vute aan de kolom en een kopplaat in de nok.
      for (const [a, b] of [[0, MIDDLE], [MIDDLE, WIDE]]) out.push(slanted('menie', x - 95, x + 95, a, b, top - 15, top), slanted('menie', x - 95, x + 95, a, b, top - BEAM, top - BEAM + 15), slanted('menie', x - 5, x + 5, a, b, top - BEAM + 15, top - 15));
      for (const m of [(v) => v, (v) => WIDE - v]) out.push(shape('menie', x - 5, x + 5, [[m(300), roofAt(300) + top - BEAM], [m(1800), roofAt(1800) + top - BEAM], [m(300), roofAt(300) + top - BEAM - 420]]));
      out.push(box('staal', x - 100, x + 100, MIDDLE - 18, MIDDLE + 18, roofAt(MIDDLE) + top - BEAM - 30, roofAt(MIDDLE) + top));
    } else if (timber) out.push(shape('gelamineerd', x - 100, x + 100, [[0, roofAt(0) + top - BEAM + 90], [MIDDLE - 900, roofAt(0) + top - BEAM + 90], [MIDDLE + 900, roofAt(0) + top - BEAM + 90], [WIDE, roofAt(0) + top - BEAM + 90], [WIDE, roofAt(WIDE) + top], [MIDDLE, roofAt(MIDDLE) + top], [0, roofAt(0) + top]]));
    else {
      // Een I-ligger met een horizontale onderkant en een top die met het dak meeloopt.
      const low = roofAt(0) + top - BEAM + 40;
      out.push(box('prefab', x - 120, x + 120, 0, WIDE, low, low + 180), slanted('prefab', x - 120, x + 120, 0, WIDE, top - 180, top), shape('prefab', x - 60, x + 60, [[0, low + 180], [WIDE, low + 180], [WIDE, roofAt(WIDE) + top - 180], [MIDDLE, roofAt(MIDDLE) + top - 180], [0, roofAt(0) + top - 180]]));
    }
  }
  // Gordingen en gevelregels.
  if (PURLIN) for (let y = 150; y <= MIDDLE - 200; y += 1470) for (const [v, back] of [[y, false], [WIDE - y - 80, true]]) {
    const z = roofAt(back ? v + 80 : v) + top;
    out.push(steel ? channel('gording', -100, LONG + 100, v, z, z + PURLIN, 75, 8) : box('lat', -100, LONG + 100, v, v + 90, z, z + PURLIN));
  }
  // De gevels. Vooraan en links begint de gevel pas voorbij de open hoek.
  const OPEN = [12000, 7200];
  const DOORS = [[19000, 23000], [25500, 29000]];
  const PASS = [16600, 17700];
  const PANE = [9300, 11500, 1000, 2200];
  const PARAPET = flat ? 450 : 380;
  const kind = (side) => (concrete ? 'beton' : facade === MIXED ? SIDES[side] : facade);
  const depth = (side) => { const all = CLAD[kind(side)].layers; return { in: all[0][1], last: all.at(-1)[1], out: all.at(-1)[2] }; };
  const [front, left, right, back] = ['voor', 'links', 'rechts', 'achter'].map(depth);
  /** De bovenkant van een lange gevel: tegen het dak aan, of als rand erboven. */
  const EDGE = concrete || flat ? H + PARAPET : H - 38;
  const gableTop = (y) => roofAt(y) + PARAPET;
  /** Een stuk gevel: `s` loopt langs de gevel, `d` is de diepte vanaf de kolom. De bovenkant van een kopgevel volgt het dak. */
  const piece = (side, material, s0, s1, a, b, z0, z1) => {
    if (side === 'voor' || side === 'achter') return z1 > z0 ? [box(material, s0, s1, ...(side === 'voor' ? [-b, -a] : [WIDE + a, WIDE + b]), z0, z1)] : [];
    const [x0, x1] = side === 'rechts' ? [LONG + 150 + a, LONG + 150 + b] : [-150 - b, -150 - a];
    // De plekken waar de schuine bovenkant een plaatnaad snijdt.
    const cuts = TAN ? [z0, z1].flatMap((z) => { const y = (z - H - PARAPET) / TAN; return y > 0 && y < MIDDLE ? [y, WIDE - y] : []; }) : [];
    const at = [s0, ...[...cuts, MIDDLE].filter((y) => y > s0 && y < s1), s1].sort((p, q) => p - q).filter((y) => gableTop(y) >= z0 - 1);
    if (at.length < 2) return [];
    const top = at.map((y) => [y, Math.min(z1, gableTop(y))]).filter(([y, z], i, list) => !i || i === list.length - 1 || z !== list[i - 1][1] || z !== list[i + 1][1]);
    const made = shape(material, x0, x1, [[at[0], z0], [at.at(-1), z0], ...top.reverse()].filter(([y, z], i, list) => { const [p, q] = list[(i + 1) % list.length]; return Math.hypot(y - p, z - q) > 1; }));
    return [side === 'links' ? { ...made, gable: true } : made];
  };
  /** Bekleedt een deel van een gevel. `open` laat bij de open hoek de binnenste lagen verder uitsteken, `turn` houdt ze bij een gesloten hoek juist korter. */
  const clad = (side, s0, s1, z0, z1, { open = false, ends = [0, 0], as = kind(side) } = {}) => CLAD[as].layers.flatMap(([material, a, b, wide, high, gap = 8], i, all) => {
    const outer = i === all.length - 1;
    const from = s0 - (outer ? 0 : open ? [1500, 700, 300][i] : ends[0]);
    const to = s1 - (outer ? 0 : ends[1]);
    const levels = (Array.isArray(high) ? high : high ? Array.from({ length: 30 }, (_, k) => 350 + (k + 1) * high) : []).filter((z) => z > z0 + 50 && z < z1 - 50);
    const rows = [z0, ...levels].map((z, k, list) => [z + (k ? gap / 2 : 0), k < list.length - 1 ? list[k + 1] - gap / 2 : z1]);
    // De naden van betonelementen vallen op de kolommen; andere platen tellen vanaf het begin van het stuk.
    const first = wide === STEP ? Math.floor(from / STEP) * STEP : from;
    const columns = wide ? Array.from({ length: Math.ceil((to - first) / wide) }, (_, k) => [Math.max(from, first + k * wide + (k ? gap / 2 : 0)), Math.min(to, first + (k + 1) * wide - gap / 2)]) : [[from, to]];
    if (wide && to - columns.at(-1)[1] < gap) columns.at(-1)[1] = to;
    return columns.filter(([p, q]) => q - p > 5).flatMap(([p, q]) => rows.flatMap(([lo, hi]) => piece(side, material, p, q, a, b, lo, hi)));
  });
  const RAIL = steel ? 'gording' : 'lat';
  const foot = (side) => CLAD[kind(side)].from;
  /** Een lange gevel met deuren; aan de einden loopt alleen de buitenste laag door tot de hoek. */
  const along = (side, holes, s0, open) => {
    const [zero, s1] = [s0, LONG + 150 + right.out];
    let from = zero;
    for (const [a, b, top] of [...holes, [s1, s1, 0]]) {
      out.push(...clad(side, from, a, foot(side), EDGE, { open: open && from === zero, ends: [!open && from === zero ? -(left.out - left.in) : 0, a === s1 ? right.out - right.in : 0] }));
      if (b > a) out.push(...clad(side, a, b, top, EDGE));
      from = b;
    }
  };
  along('voor', [[...PASS, 2150], ...DOORS.map((d) => [...d, 4300])].sort((a, b) => a[0] - b[0]), OPEN[0], true);
  along('achter', [], -150 - left.out, false);
  // De kopgevels staan tussen de buitenste lagen van de lange gevels. Links zit een raam.
  const ENDS = [-front.last, WIDE + back.last];
  out.push(...clad('links', OPEN[1], PANE[0], foot('links'), 9000, { open: true }), ...clad('links', PANE[0], PANE[1], foot('links'), PANE[2]), ...clad('links', PANE[0], PANE[1], PANE[3], 9000), ...clad('links', PANE[1], ENDS[1], foot('links'), 9000));
  const HIGH = 1400;
  const lifted = kind('rechts') === 'sandwich';
  if (lifted) out.push(...clad('rechts', ...ENDS, -350, HIGH, { as: 'beton' }), box('zink', LONG + 150 + 118, LONG + 150 + 365, ...ENDS, HIGH, HIGH + 26));
  out.push(...clad('rechts', ...ENDS, lifted ? HIGH + 30 : foot('rechts'), 9000));
  { // Het raam in de linker kopgevel, met de regels van het aluminium kozijn.
    const [y0, y1, z0, z1] = PANE;
    const [a, b] = [-150 - left.out + 45, -150 - left.out + 120];
    for (const s of [box('kozijn', a, b, y0, y1, z0, z0 + 65), box('kozijn', a, b, y0, y1, z1 - 65, z1), ...[y0, (y0 + y1) / 2 - 32, y1 - 65].map((y) => box('kozijn', a, b, y, y + 65, z0 + 65, z1 - 65)), box('ruit', a + 25, a + 49, y0 + 65, y1 - 65, z0 + 65, z1 - 65), box('zink', a - 80, a, y0 - 20, y1 + 20, z0 - 25, z0)]) out.push({ ...s, gable: true });
  }
  // Sandwichpanelen staan rechtop en zitten op liggende gevelregels.
  const rails = [1300, 2900, 4500, flat ? 5800 : 5914];
  if (kind('voor') === 'sandwich') for (const z of rails) for (const [a, b] of z < 4300 ? [[-150, PASS[0]], ...(z < 2150 ? [[PASS[1], DOORS[0][0]]] : [[PASS[0], DOORS[0][0]]]), [DOORS[0][1], DOORS[1][0]], [DOORS[1][1], LONG + 150]] : [[-150, LONG + 150]]) out.push(box(RAIL, a, b, -120, 0, z, z + 70));
  if (kind('achter') === 'sandwich') for (const z of rails) out.push(box(RAIL, -150, LONG + 150, WIDE, WIDE + 120, z, z + 70));
  if (kind('links') === 'sandwich') for (const z of rails) for (const [a, b] of z > PANE[2] && z < PANE[3] ? [[0, PANE[0]], [PANE[1], WIDE]] : [[0, WIDE]]) out.push(box(RAIL, -270, -150, a, b, z, z + 70));
  if (kind('rechts') === 'sandwich') for (const z of [1700, ...rails.slice(1)]) out.push(box(RAIL, LONG + 150, LONG + 270, 0, WIDE, z, z + 70));
  // De vloer, de funderingsbalken en de plint. Onder een betonnen gevel is geen aparte plint nodig.
  out.push(box('gietwerk', 100, LONG - 100, 100, WIDE - 100, -200, 0), box('isolatie', 100, LONG - 100, 100, WIDE - 100, -350, -200));
  const sill = (side, a, b, top) => (side === 'voor' ? box('prefab', a, b, -310, -40, -350, top) : box('prefab', a, b, WIDE + 40, WIDE + 310, -350, top));
  if (kind('voor') !== 'beton') for (const [a, b, top] of [[-460, PASS[0], 350], [...PASS, -20], [PASS[1], DOORS[0][0], 350], [...DOORS[0], -15], [DOORS[0][1], DOORS[1][0], 350], [DOORS[1][1], LONG + 460, 350]]) out.push(sill('voor', a, b, top));
  else out.push(box('beton', ...PASS, -330, -40, -350, -20), box('beton', ...DOORS[0], -330, -40, -350, -15));
  if (kind('achter') !== 'beton') out.push(sill('achter', -460, LONG + 460, 350));
  if (kind('links') !== 'beton') out.push(box('prefab', -460, -190, -40, WIDE + 40, -350, 350));
  if (kind('rechts') !== 'beton' && !lifted) out.push(box('prefab', LONG + 190, LONG + 460, -40, WIDE + 40, -350, 350));
  for (const [a, b, c, d] of [[-460, DOORS[1][0] - 700, -410, 40], [-460, LONG + 460, WIDE - 60, WIDE + 390], [-460, -190, 40, WIDE - 60], [LONG + 190, LONG + 460, 40, WIDE - 60]]) out.push(box('beton', a, b, c, d, -980, -380));
  // De overheaddeuren en de loopdeur. Tegen beton staan de deuren iets verder naar buiten.
  const SHIFT = front.in === 40 ? -40 : 0;
  for (const [a, b] of DOORS) { for (let z = 0; z < 4300; z += 540) out.push(box(z === 1620 ? 'ruit' : 'deur', a - 60, b + 60, 22 + SHIFT, 62 + SHIFT, z + 6, Math.min(4340, z + 534))); if (SHIFT === 0) out.push(box('kozijn', a, a + 22, -front.out - 4, 0, 0, 4300), box('kozijn', b - 22, b, -front.out - 4, 0, 0, 4300), box('kozijn', a, b, -front.out - 4, 0, 4278, 4300)); }
  out.push(box('deur', PASS[0] + 60, PASS[1] - 60, -200, -140, 14, 2090), box('kozijn', PASS[0], PASS[0] + 60, -215, -125, 0, 2150), box('kozijn', PASS[1] - 60, PASS[1], -215, -125, 0, 2150), box('kozijn', PASS[0] + 60, PASS[1] - 60, -215, -125, 2090, 2150), box('staal', PASS[1] - 180, PASS[1] - 100, -235, -200, 1000, 1040));
  // De laadkuil: het terrein ligt daar 1,2 meter lager, met een keerwand en een dockleveller.
  const [d0, d1] = DOORS[1];
  out.push(box('beton', d0 - 700, LONG + 460, -410, -60, -1650, -380), box('beton', d0, d1, -330, -60, -380, -10), box('beton', d0 - 300, d1 + 300, -660, 290, -1950, -1650), box('staal', d0 + 750, d1 - 750, -310, 1690, 0, 14), ...[d0 + 420, d1 - 620].map((x) => box('rubber', x, x + 200, -430, -330, -560, -60)));
  // Het dak: stalen dakplaat, isolatie en dakbedekking, met een lichtstraat in de nok.
  const LIGHT = 900;
  const RIB = flat ? 106 : 35;
  const deck = (x0, x1, y0, y1) => { out.push(slanted('dakplaat', x0, x1, y0, y1, 0, RIB), slanted('isolatie', x0 + 250, x1, y0, y1, RIB, RIB + 160), slanted('dak', x0 + 500, x1, y0, y1, RIB + 160, RIB + 170)); };
  // Een plat dak ligt binnen de gevel; een hellend dak loopt eroverheen naar de goot.
  const over = (d) => (flat || concrete ? d.in : d.out + 9);
  const END = LONG + 150 + right.in;
  deck(OPEN[0], END, -over(front), MIDDLE - LIGHT); deck(3000, END, MIDDLE + LIGHT, WIDE + over(back));
  const z = (y, h) => [y, roofAt(y) + h];
  out.push(shape('ruit', OPEN[0], LONG - 1000, [z(MIDDLE - LIGHT, RIB + 265), [MIDDLE, roofAt(MIDDLE) + RIB + 585], z(MIDDLE + LIGHT, RIB + 265), [MIDDLE, roofAt(MIDDLE) + RIB + 545]]));
  for (const y of [MIDDLE - LIGHT - 60, MIDDLE + LIGHT]) out.push(shape('kozijn', OPEN[0], LONG - 1000, [z(y, 0), z(y + 60, 0), z(y + 60, RIB + 295), z(y, RIB + 295)]));
  out.push(slanted('dak', LONG - 1000, END, MIDDLE - LIGHT, MIDDLE + LIGHT, 0, RIB + 170));
  if (flat) for (const x of [15000, 21000, 27000]) for (const y of [2500, WIDE - 2500]) out.push(box('staal', x - 130, x + 130, y - 130, y + 130, H + RIB + 170, H + RIB + 270));
  // Goten langs de lange kanten, of een afdekking als de gevel boven het dak uitsteekt.
  for (const [side, d] of [['voor', front], ['achter', back]]) {
    const [x0, sign, base] = side === 'voor' ? [OPEN[0], -1, 0] : [-150 - left.out, 1, WIDE];
    const across = (a, b) => [base + sign * a, base + sign * b].sort((p, q) => p - q);
    if (flat || concrete) out.push(box('zink', x0, LONG + 165 + right.out, ...across(d.in - 15, d.out + 15), EDGE, EDGE + 40));
    else out.push(box('zink', x0, LONG + 150 + right.out, ...across(d.out + 34, d.out + 234), H - 55, H + 115));
  }
  const cap = (d) => [130 + d.in, 170 + d.out];
  out.push(slanted('zink', LONG + cap(right)[0], LONG + cap(right)[1], -front.out - 20, WIDE + back.out + 20, PARAPET, PARAPET + 40), { ...slanted('zink', -cap(left)[1], -cap(left)[0], OPEN[1], WIDE + back.out + 20, PARAPET, PARAPET + 40), gable: true });
  // Windverbanden: kruisen in het tweede vak, in beide langsgevels en in het dak.
  const rod = (x, y, z0, dx, dz) => ({ ...box('staal', 0, Math.hypot(dx, dz), -18, 18, -18, 18), id: `verband-${x}-${y}-${z0}`, aim: [(Math.atan2(dz, dx) * 180) / Math.PI, 0], move: [x, y, z0] });
  if (!concrete) for (const y of [150, WIDE - 150]) out.push(rod(STEP + 150, y, 250, STEP - 300, H - 1100), rod(STEP + 150, y, H - 850, STEP - 300, 1100 - H));
  // De tussenvloer achterin: kanaalplaten met een druklaag op stalen liggers, en een hekwerk langs de vrije rand.
  const [LOFT, LEVEL] = [12000, 3000];
  const INSIDE = steel ? 0 : timber ? 560 : 440;
  for (const [i, y] of [LOFT + 146, WIDE - INSIDE - 156].entries()) out.push(...[[2280, 2294], [2556, 2570]].map(([a, b]) => box('menie', i ? 150 : 0, 2 * STEP - 150, y - 150, y + 150, a, b)), box('menie', i ? 150 : 0, 2 * STEP - 150, y - 5, y + 5, 2294, 2556));
  for (const x of [150, STEP, 2 * STEP - 300]) out.push(...[[-150, -136], [136, 150]].map(([a, b]) => box('menie', x - 150, x + 150, LOFT + 146 + a, LOFT + 146 + b, 0, 2280)), box('menie', x - 5, x + 5, LOFT + 10, LOFT + 282, 0, 2280));
  for (let x = 150; x < 2 * STEP - 160; x += 1200) out.push(box('prefab', x, Math.min(x + 1190, 2 * STEP - 150), LOFT + 60, WIDE - INSIDE - 70, 2580, 2900));
  out.push(box('gietwerk', 150, 2 * STEP - 150, LOFT + 2, WIDE - INSIDE - 12, 2900, LEVEL), box('staal', 150, 2 * STEP - 150, LOFT, LOFT + 2, 2580, LEVEL));
  for (let x = 210; x <= 2 * STEP - 200; x += 1445) out.push(box('staal', x - 20, x + 20, LOFT + 70, LOFT + 90, LEVEL, LEVEL + 980));
  for (const [a, b] of [[960, 1000], [380, 405], [680, 705], [10, 160]]) out.push(box('staal', 190, 2 * STEP - 190, LOFT + 66, LOFT + 94, LEVEL + a, LEVEL + b));
  // De brandwand staat naast het spant en stopt onder het dak; vooraan is hij opengesneden.
  const [cut, gap] = [5200, flat ? 36 : PURLIN + 36];
  out.push(shape('cellenbeton', 2 * STEP + 125, 2 * STEP + 325, [[cut, 0], [WIDE - 20, 0], [WIDE - 20, roofAt(WIDE - 20) - gap], ...(flat ? [] : [[MIDDLE, roofAt(MIDDLE) - gap]]), [cut, roofAt(cut) - gap]]), slanted('steenwol', 2 * STEP + 125, 2 * STEP + 325, cut, WIDE - 20, -gap, 0));
  // Een kraanbaan aan consoles in de eerste twee vakken, met een loopkraan.
  const COLUMN = steel ? 290 : timber ? 560 : 440;
  const mirrored = (y, m) => (m ? WIDE - y : y);
  if (crane === 'met') for (const m of [false, true]) {
    const across = (a, b) => [mirrored(a, m), mirrored(b, m)].sort((p, q) => p - q);
    for (const x of [0, STEP, 2 * STEP]) out.push(shape('menie', x - 100, x + 100, [[COLUMN, 3850], [COLUMN + 520, 4000], [COLUMN + 520, 4200], [COLUMN, 4200]].map(([y, v]) => [mirrored(y, m), v])));
    const y = COLUMN + 320;
    out.push(...[[4220, 4234], [4496, 4510]].map(([a, b]) => box('menie', -100, 2 * STEP + 100, ...across(y - 150, y + 150), a, b)), box('menie', -100, 2 * STEP + 100, ...across(y - 5, y + 5), 4234, 4496), box('staal', -100, 2 * STEP + 100, ...across(y - 25, y + 25), 4510, 4540), box('kraan', 2300, 4300, ...across(y - 90, y + 90), 4540, 4760));
  }
  if (crane === 'met') out.push(...[2800, 3550].map((x) => box('kraan', x, x + 250, COLUMN + 230, WIDE - COLUMN - 230, 4590, 4880)), box('staal', 2850, 3750, 7600, 8300, 4300, 4590), box('staal', 3290, 3310, 7940, 7960, 3300, 4300), box('kraan', 3230, 3370, 7890, 8010, 3080, 3300));
  // Het maaiveld, met het lagere laadterrein voor de tweede deur.
  const YARD = [d0 - 700, LONG + 460];
  out.push(box('grond', -2500, LONG + 2500, WIDE + 390, WIDE + 2500, -1200, -70), box('grond', LONG + 460, LONG + 2500, -3500, WIDE + 390, -1200, -70), box('tegel', OPEN[0] + 3200, YARD[0] - 200, -3500, -330, -200, -20));
  out.push(box('gietwerk', ...YARD, -3500, -330, -1400, -1200), box('beton', YARD[0] - 200, YARD[0], -3500, -330, -1400, -20), box('beton', YARD[1], YARD[1] + 200, -3500, -330, -1400, -20));
  const FACE = -front.out - 10;
  return { solids: out, marks: Object.entries({
    kolomvoet: [STEP, 0, -60], plint: [OPEN[0] + 700, FACE, 100], knie: [STEP, 0, H - 300], 'nok-spant': [STEP, MIDDLE, roofAt(MIDDLE) - 400], gording: [2 * STEP, 4500, roofAt(4500)],
    'dakrand-langs': [OPEN[0] + 3000, FACE - 140, EDGE + 100], 'dakrand-kop': [-150 - left.out, 13500, roofAt(13500) + PARAPET], 'gevel-kolom': [3 * STEP, FACE, 3500], 'hoek-hal': [LONG + 150 + right.out, FACE, 3000], overheaddeur: [21000, FACE, 4350], windverband: [STEP + 400, 150, 600], lichtstraat: [18000, MIDDLE - LIGHT, roofAt(MIDDLE) + 300],
    'deur-onder': [21600, FACE, 0], 'deur-zij': [DOORS[0][0], FACE, 1900], laadkuil: [(d0 + d1) / 2, -320, -40], loopdeur: [(PASS[0] + PASS[1]) / 2, FACE, 0], 'raam-onder': [-150 - left.out, 11000, PANE[2]], 'raam-boven': [-150 - left.out, 9900, PANE[3]],
    tussenvloer: [9500, WIDE - 100, LEVEL], vloerrand: [4200, LOFT, LEVEL], 'hoge-plint': [LONG + 150 + 330, 9000, HIGH], elementnaad: [14800, FACE, 2850], brandwand: [2 * STEP + 225, cut, roofAt(cut) - gap], kraanbaan: [STEP, COLUMN + 320, 4300], dakafvoer: [21000, 2500, H + RIB + 270],
  }) };
}

/**
 * Een verpleegafdeling op de eerste verdieping van een ziekenhuis, zonder dak, zodat je in de kamers kijkt.
 * Drie patiëntenkamers met een badkamer liggen aan de voorgevel; aan de overkant van de gang liggen een balie,
 * een spreekkamer, een behandelkamer en een trappenhuis van beton. De indeling is bedacht voor de details.
 */
function hospital() {
  const [BAY, LONG, FRONT, HALL, DEEP] = [6600, 19800, 5600, 2800, 13800];
  const [F, TOP] = [3600, 6300];
  const [C1, C2] = [FRONT, FRONT + 150 + HALL];
  const out = [];
  /** Een wand langs x of langs y: twee huiden met isolatie ertussen, met deuropeningen [van, tot, hoogte]. */
  const wall = (along, from, to, at, holes = [], { deep = 150, tiled = 0, top = TOP } = {}) => {
    const put = (material, a, b, c, d, z0, z1) => (along === 'x' ? box(material, a, b, c, d, z0, z1) : box(material, c, d, a, b, z0, z1));
    const piece = (a, b, z0) => out.push(put('gips', a, b, at, at + 25, z0, top), ...(deep > 150 ? [put('isolatie', a, b, at + 25, at + 85, z0, top - 1), put('isolatie', a, b, at + 105, at + 165, z0, top - 1)] : [put('isolatie', a, b, at + 25, at + deep - 25, z0, top - 1)]), put('gips', a, b, at + deep - 25, at + deep, z0, top), ...(tiled ? [put('wandtegel', a, b, ...(tiled > 0 ? [at + deep, at + deep + 14] : [at - 14, at]), z0, top)] : []));
    let start = from;
    for (const [a, b, h = 2300] of holes) { if (a > start) piece(start, a, F); if (F + h < top) piece(a, b, F + h); start = b; }
    if (start < to) piece(start, to, F);
  };
  /** Een kozijn in zo'n wand, met een deurblad en desgewenst glas naast de deur. */
  const frame = (along, a, b, at, { steel = false, glass, h = 2300, deep = 150, ajar } = {}) => {
    const colour = steel ? 'kozijnstaal' : 'hardhout';
    const put = (material, p, q, c, d, z0, z1) => (along === 'x' ? box(material, p, q, c, d, z0, z1) : box(material, c, d, p, q, z0, z1));
    const [c, d] = [at - 12, at + deep + 12];
    out.push(put(colour, a, a + 60, c, d, F, F + h), put(colour, b - 60, b, c, d, F, F + h), put(colour, a + 60, b - 60, c, d, F + h - 60, F + h));
    const last = glass ?? b;
    if (glass) out.push(put(colour, glass - 45, glass + 45, c, d, F, F + h - 60), put(colour, glass + 45, b - 60, c, d, F, F + 70), put('ruit', glass + 45, b - 60, at + 60, at + 76, F + 70, F + h - 60));
    if (ajar) return;
    out.push(put('deurblad', a + 60, last - (glass ? 45 : 60), at, at + 45, F + 8, F + h - 60));
  };
  const bed = (x, y) => out.push(box('kozijn', x, x + 950, y, y + 2050, F + 350, F + 430), box('laken', x + 30, x + 920, y + 30, y + 2020, F + 430, F + 590), box('kozijn', x + 150, x + 800, y + 1620, y + 1960, F + 590, F + 690), box('kozijnstaal', x, x + 950, y + 2050, y + 2090, F + 150, F + 1000), box('kozijnstaal', x, x + 950, y - 40, y, F + 150, F + 850), ...[[60, 80], [830, 80], [60, 1900], [830, 1900]].map(([a, b]) => box('staal', x + a, x + a + 60, y + b, y + b + 60, F, F + 350)));

  // Het skelet: begane grond, kolommen, verdiepingsvloer en de fundering eronder.
  const COLUMNS = [150, BAY, 2 * BAY, LONG - 150];
  out.push(box('grond', -1500, LONG + 1500, -1500, DEEP + 1500, -900, -250), box('gietwerk', -250, LONG + 250, -100, DEEP + 100, -250, 0), box('gietwerk', -100, LONG + 100, -60, DEEP + 60, F - 330, F - 50));
  for (const x of COLUMNS) for (const y of [350, C1 + 75, C2 + 75, DEEP - 350]) out.push(box('beton', x - 175, x + 175, y - 175, y + 175, 0, F - 330), box('beton', x - 700, x + 700, y - 700, y + 700, -800, -250));
  // De vloerafwerking: linoleum, en een gietvloer in de badkamers.
  out.push(box('linoleum', 0, LONG, 0, DEEP, F - 50, F));
  // De vliesgevel, met glas, dichte vakken voor de wanden en stijlen; op de begane grond loopt hij door.
  const mullions = (y, side, closed) => {
    const [a, b] = side < 0 ? [y - 150, y] : [y, y + 150];
    const pane = side < 0 ? [y - 130, y - 100] : [y + 100, y + 130];
    const xs = Array.from({ length: 13 }, (_, i) => (i * LONG) / 12);
    for (const [z0, z1] of [[0, F - 330], [F - 50, TOP]]) {
      for (const x of xs) out.push(box('aluminium', x - 35, x + 35, a, b, z0, z1));
      for (const [i, x] of xs.slice(0, -1).entries()) out.push(...[z0, z1 - 60].map((z) => box('aluminium', x + 35, xs[i + 1] - 35, a, b, z, z + 60)), box('ruit', x + 35, xs[i + 1] - 35, ...pane, z0 + 60, z1 - 60));
    }
    out.push(box('gevelpaneel', -35, LONG + 35, ...pane, F - 330, F - 50));
    for (const [p, q] of closed) out.push(box('gevelpaneel', p, q, a + 20, b - 10, F - 50, TOP));
  };
  // De dubbele wand staat voor een smal dicht vak, de enkele wanden op een stijl of een paneel.
  mullions(-60, -1, [[2 * BAY - 350, 2 * BAY + 350]]);
  mullions(DEEP + 60, 1, [[2 * BAY + 1300, 2 * BAY + 2000]]);
  for (const [x0, x1] of [[-160, -10], [LONG + 10, LONG + 160]]) out.push(box('beton', x0, x1, -60, DEEP + 60, 0, F - 330), box('beton', x0, x1, -60, DEEP + 60, F - 50, x0 < 0 ? F + 900 : TOP));

  // De gangwand aan de kamerkant: per kamer een deur, en bij de eerste kamer een houten pui met glas.
  const DOORS = [0, 1, 2].map((k) => [k * BAY + 600, k * BAY + 1700]);
  wall('x', 0, LONG, C1, [[600, 3000], DOORS[1], DOORS[2]]);
  frame('x', 600, 3000, C1, { glass: 1750 });
  for (const [a, b] of DOORS.slice(1)) frame('x', a, b, C1, { steel: true });
  // De wanden tussen de kamers: één op een gevelstijl, één dubbele voor een dicht vak.
  out.push(box('gips', BAY - 45, BAY + 45, -60, 260, F, TOP));
  wall('y', 260, C1, BAY - 75);
  wall('y', -60, C1, 2 * BAY - 95, [], { deep: 190 });
  // In elke kamer een badkamer tegen de gang, met tegels, een gietvloer en een schuifdeur.
  for (const k of [0, 1, 2]) {
    const [x0, x1, y0] = [k * BAY + 3900, (k + 1) * BAY - (k === 1 ? 95 : 75), 3300];
    const twice = k === 2;
    const deep = twice ? 190 : 150;
    out.push(box('gietvloer', x0 + 150, x1, y0 + deep, C1, F, F + 6));
    wall('y', y0 + deep, C1, x0, [], { tiled: 1 });
    wall('x', x0, x1, y0, [[x0 + 600, x0 + 1600]], { deep, tiled: 1 });
    frame('x', x0 + 600, x0 + 1600, y0, { steel: true, deep, ajar: true });
    // De deur hangt voor de wand en staat half open; de rail loopt over twee deurbreedten.
    out.push(box('deurblad', x0 + 100, x0 + 1150, y0 - 70, y0 - 28, F + 8, F + 2260), box('aluminium', x0 + 60, x0 + 1700, y0 - 85, y0 - 2, F + 2260, F + 2350));
    out.push(box('kozijn', x1 - 620, x1 - 20, C1 - 700, C1 - 350, F + 380, F + 460), box('kozijn', x1 - 200, x1 - 20, C1 - 720, C1 - 330, F + 460, F + 850), box('kozijn', x0 + 700, x0 + 1250, C1 - 480, C1 - 20, F + 780, F + 880));
    bed(k * BAY + 1500, 900);
  }

  // De gang: een dubbele brandwerende deur dwars op de looproute. Een blad staat open tegen een kleefmagneet.
  const FIRE = 2 * BAY + 300;
  out.push(...[[C1 + 150, C1 + 230], [C2 - 80, C2]].map(([a, b]) => box('hardhout', FIRE, FIRE + 150, a, b, F, F + 2400)), box('hardhout', FIRE, FIRE + 150, C1 + 230, C2 - 80, F + 2320, F + 2400));
  out.push(box('deurblad', FIRE + 50, FIRE + 95, C1 + 235, C1 + 1540, F + 8, F + 2320), box('deurblad', FIRE - 1300, FIRE, C2 - 100, C2 - 55, F + 8, F + 2320), box('staal', FIRE - 1120, FIRE - 1050, C2 - 55, C2, F + 1900, F + 1970));
  // Stootvaste wandbekleding langs de kern van beton, met licht erachter.
  const CORE = 2 * BAY + 3300;
  out.push(box('gietwerk', CORE, LONG, C2, C2 + 250, F, TOP), box('gietwerk', CORE, CORE + 250, C2 + 250, DEEP, F, TOP), box('hpl', CORE - 10, LONG, C2 - 95, C2 - 60, F + 100, F + 2050), box('isolatie', CORE, LONG, C2 - 60, C2 - 10, F, F + 1980), box('lamp', CORE, LONG, C2 - 55, C2 - 15, F + 1980, F + 2000));
  // De trap in de kern.
  out.push(...Array.from({ length: 10 }, (_, i) => box('beton', CORE + 1200 + i * 270, CORE + 1470 + i * 270, C2 + 900, C2 + 2100, F + i * 170, F + (i + 1) * 170)));

  // De wand aan de overkant van de gang: de balie, een spreekkamer met een stalen pui en een behandelkamer met een pendeldeur.
  const DESK = [700, 3900];
  const SCREEN = [BAY + 700, BAY + 3300];
  const SWING = [2 * BAY + 1000, 2 * BAY + 2100];
  wall('x', 0, DESK[0], C2);
  wall('x', DESK[1] + 350, CORE, C2, [[BAY - 1500, BAY - 500], [...SCREEN], [...SWING]]);
  frame('x', BAY - 1500, BAY - 500, C2, { ajar: true, steel: true });
  // De schuifdeur in de wand staat half open en verdwijnt in de kast.
  out.push(box('deurblad', BAY - 1050, BAY - 60, C2 + 52, C2 + 98, F + 8, F + 2240));
  frame('x', ...SCREEN, C2, { glass: BAY + 1850, steel: true });
  frame('x', ...SWING, C2, { ajar: true });
  out.push(box('deurblad', SWING[0] + 65, SWING[1] - 65, C2 + 52, C2 + 98, F + 8, F + 2240));
  // De kolom naast de balie, het lage wandje met het blad en het rolscherm onder een betonbalk.
  out.push(box('beton', DESK[1], DESK[1] + 350, C2 - 100, C2 + 250, F, TOP), box('gips', DESK[0], DESK[1], C2, C2 + 150, F, F + 1000), box('balie', DESK[0] - 20, DESK[1], C2 - 330, C2 + 160, F + 1000, F + 1045), box('beton', 0, DESK[1], C2, C2 + 250, TOP - 200, TOP + 100), box('gips', DESK[0], DESK[1], C2, C2 + 150, F + 2250, TOP - 200), box('kozijnstaal', DESK[0], DESK[1], C2 + 150, C2 + 340, F + 2260, F + 2450), box('doek', DESK[0] + 40, DESK[1] - 40, C2 + 172, C2 + 178, F + 1700, F + 2260), box('hardhout', DESK[1] - 70, DESK[1], C2, C2 + 150, F + 1045, F + 2250), box('balie', DESK[0] + 300, DESK[1] - 500, C2 + 900, C2 + 1600, F + 700, F + 740));
  // Achter de balie een glazen pui tot onder de vloer, met een koppeling.
  const REAR = C2 + 2400;
  out.push(...[300, 2100, 2170, 3960].map((x) => box('hardhout', x, x + 60, REAR, REAR + 150, F, F + 2500)), ...[[360, 2100], [2230, 3960]].flatMap(([a, b]) => [box('hardhout', a, b, REAR, REAR + 150, F, F + 70), box('hardhout', a, b, REAR, REAR + 150, F + 2440, F + 2500), box('ruit', a, b, REAR + 60, REAR + 76, F + 70, F + 2440)]), box('beton', 0, 4250, REAR - 50, REAR + 200, F + 2520, TOP + 100));
  // De wanden tussen de ruimten; de spreekkamer heeft een dubbele wand tegen de kern en een kast met twee schuifdeuren.
  wall('y', C2 + 150, DEEP + 60, 4250);
  wall('y', C2 + 150, DEEP + 60, BAY - 60);
  wall('y', C2 + 150, DEEP + 60, 2 * BAY + 550);
  wall('x', 2 * BAY + 700, CORE, C2 + 2900, [], { deep: 190 });
  wall('x', BAY + 90, 2 * BAY + 550, DEEP - 900, [[BAY + 800, BAY + 4200]]);
  frame('x', BAY + 800, BAY + 4200, DEEP - 900, { steel: true, ajar: true });
  out.push(box('deurblad', BAY + 860, BAY + 2550, DEEP - 880, DEEP - 840, F + 8, F + 2240), box('deurblad', BAY + 2450, BAY + 4140, DEEP - 820, DEEP - 780, F + 8, F + 2240));
  // Een sprong in de wand met een houten kozijn.
  wall('x', 4400, 5400, C2 + 1900);
  wall('y', C2 + 2050, C2 + 2600, 5250);
  frame('y', C2 + 2600, C2 + 3600, 5250, {});
  out.push(box('balie', BAY + 1500, BAY + 3100, C2 + 1300, C2 + 2050, F + 700, F + 740), box('kozijn', 2 * BAY + 1500, 2 * BAY + 2300, C2 + 900, C2 + 2500, F + 550, F + 700));

  const at = (id, x, y, z) => [`ziekenhuis-${id}`, [x, y, F + z]];
  return { solids: out, marks: [
    at('wand-vloer', BAY + 75, 1500, 60), at('wand-vloer-nat', 3900, 4700, 60), at('wand-hoek', 3900, 3300, 1400), at('wand-t', BAY - 75, C1, 2700), at('wand-beton', CORE, C2 + 75, 2700), at('wand-dubbel-beton', CORE, C2 + 3000, 2700),
    at('wand-gevelstijl', BAY, 0, 2700), at('wand-gevelpaneel', 2 * BAY + 625, DEEP + 60, 2700), at('wand-dubbel-gevel', 2 * BAY, -60, 2700), at('kolom-deur', DESK[1] + 350, C2 - 100, 1900), at('wandbekleding-onder', CORE + 1300, C2 - 95, 120), at('wandbekleding-licht', CORE + 2600, C2 - 80, 2040),
    at('deur-staal-stijl', DOORS[1][1], C1, 1300), at('deur-staal-boven', DOORS[1][0] + 500, C1, 2300), at('deur-onder', DOORS[2][0] + 500, C1, 20), at('deur-staal-hoek', DOORS[2][0], C1 + 75, 2300), at('deur-magneet', FIRE - 1080, C2 - 90, 1950), at('deur-dubbel', FIRE + 75, C1 + 1540, 1500), at('deur-hout-sprong', 5325, C2 + 2600, 2300),
    at('pui-hout-stijl', 1750, C1, 1200), at('pui-hout-boven', 2350, C1, 2300), at('pui-hout-onder', 2350, C1, 50), at('pui-hout-koppel', 2130, REAR, 1500), at('pui-hout-beton', 3200, REAR, 2510), at('pendeldeur', SWING[0], C2, 1300),
    at('pui-staal-stijl', BAY + 1850, C2, 1200), at('pui-staal-boven', BAY + 2600, C2, 2300), at('pui-staal-onder', BAY + 2600, C2, 50), at('schuifdeur-in-wand', BAY - 500, C2, 1200), at('schuifdeur-in-wand-boven', BAY - 1000, C2, 2300),
    at('schuifdeur-voor-wand', 4500, 3230, 1100), at('schuifdeur-voor-wand-boven', 5000, 3230, 2310), at('schuifdeur-dorpel', 5300, 3350, 20), at('schuifdeur-dubbele-wand', 2 * BAY + 4500, 3230, 1100), at('schuifdeur-dubbele-wand-boven', 2 * BAY + 5000, 3230, 2310),
    at('schuifdeur-dubbel', BAY + 2500, DEEP - 880, 1200), at('schuifdeur-dubbel-boven', BAY + 3300, DEEP - 880, 2300), at('balie-stijl', DESK[1] - 40, C2, 1700), at('balie-blad', 1500, C2 - 330, 1045), at('balie-rolscherm', 2500, C2 + 100, 2300),
  ] };
}

export const BUILDINGS = { rijwoningen: rowHouses, villa, verbouw: renovation, restauratie: restoration, appartementen: apartments, hal: hall, ziekenhuis: hospital };

/**
 * Toont een gebouw met een nummer bij elke plek. `find` geeft bij een plek het nummer, de naam en het adres van het detail.
 * Geeft null als de browser geen 3D kan tonen.
 */
/** De plekken met een nummer in een gebouw. */
export const placesIn = (which) => BUILDINGS[which]().marks.map(([id]) => id);

export function building(stage, which, label, find, system, { gable = true, roof, facade, crane, english = false } = {}) {
  const canvas = document.createElement('canvas');
  canvas.tabIndex = 0;
  canvas.setAttribute('aria-label', label);
  stage.replaceChildren(canvas);
  const view = viewer(canvas, [0, 0], which === 'ziekenhuis' ? [0.62, -0.85] : [0.62, -0.42]);
  if (!view) return null;
  let now = { system, gable, roof, facade, crane };
  /** Wat er te zien is: zonder de kopgevel als de lezer die weglaat. */
  const visible = () => { const made = BUILDINGS[which](now.system, now); return { ...made, solids: made.solids.filter((s) => now.gable || !s.gable) }; };
  const { solids, marks } = visible();
  /** Vult een nummer. Een detail dat nog getekend moet worden heeft een nummer zonder link. */
  const name = (pin, own) => {
    const text = own.href ? own.name : `${own.name} (${english ? 'to be drawn' : 'volgt'})`;
    pin.className = own.href ? 'dt-pin' : 'dt-pin dt-later';
    if (own.href) pin.href = own.href; else pin.removeAttribute('href');
    pin.textContent = own.number;
    pin.title = text;
    pin.setAttribute('aria-label', `${own.number}, ${text}`);
  };
  const pins = marks.map(([id, at]) => {
    const pin = document.createElement('a');
    pin.dataset.detail = id;
    const [dot, stem] = [document.createElement('i'), document.createElement('b')];
    dot.className = 'dt-dot';
    stem.className = 'dt-stem';
    stage.append(stem, dot, pin);
    return { pin, dot, stem, at };
  });
  /** Elk nummer krijgt zijn detail; een plek die er bij dit systeem niet is verdwijnt. */
  const number = () => {
    for (const { pin, dot, stem } of pins) {
      const own = find(pin.dataset.detail);
      for (const part of [pin, dot, stem]) part.style.display = own ? '' : 'none';
      if (own) name(pin, own);
    }
  };
  number();
  // Nummers die over elkaar vallen schuiven uit elkaar; een lijntje wijst naar de plek.
  const arrange = () => {
    // De kubus rechtsboven houdt zijn plek; een nummer op een weggesneden plek gaat weg.
    const corner = stage.querySelector('.dt-cube-place');
    const placed = corner ? [[corner.offsetLeft + corner.offsetWidth / 2, corner.offsetTop + corner.offsetHeight / 2, corner.offsetWidth, corner.offsetHeight]] : [];
    for (const { pin, dot, stem, at } of pins) for (const part of [pin, dot, stem]) part.style.visibility = view.inside(at) ? '' : 'hidden';
    for (const p of pins.filter((x) => !x.pin.style.display && !x.pin.style.visibility).map((x) => ({ ...x, spot: view.place(x.at) })).sort((a, b) => a.spot[1] - b.spot[1])) {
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
  const home = () => { view.reset(); if (canvas.clientWidth > 1.2 * canvas.clientHeight) view.zoomBy({ rijwoningen: 1.75, verbouw: 1.6, restauratie: 1.65, villa: 1.6, hal: 1.65, ziekenhuis: 1.45 }[which] ?? 1.4); };
  home();
  const room = navigation(stage, view, { english, home });
  // Met alleen het scrollwiel schuift de pagina; met Ctrl erbij zoomt het gebouw.
  stage.addEventListener('wheel', (event) => { if (!event.ctrlKey && !event.metaKey) event.stopPropagation(); }, { capture: true });
  /** Een ander bouwsysteem, of met of zonder kopgevel. De nummers blijven staan, hun link gaat mee. */
  const change = (next) => {
    now = { ...now, ...next };
    number();
    view.show(visible().solids, looks);
  };
  return { home, change, section: room.section, sectioned: room.sectioned };
}
