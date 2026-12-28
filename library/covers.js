// The pictures of the start page. Building parts are photographed in the studio,
// from the models of the library itself; the rest is drawn.
import { photographer } from './studio.js';
import { swatch } from './swatch.js';

const NS = 'http://www.w3.org/2000/svg';
const INK = '#2A2A32';
const AMBER = '#D97706';
function svg(name, attributes = {}, ...children) {
  const element = document.createElementNS(NS, name);
  for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
  element.append(...children);
  return element;
}
const sheet = (width, height, ...parts) => svg('svg', { viewBox: `0 0 ${width} ${height}`, 'aria-hidden': 'true' }, ...parts);
const line = (points, attributes = {}) => svg('polyline', { points: points.map((p) => p.join()).join(' '), fill: 'none', stroke: INK, 'stroke-width': 1.6, ...attributes });

let kept;
/** The studio, kept for the next visit to a page. */
export function studio() {
  if (kept === undefined || kept?.lost()) kept = photographer();
  return kept;
}

let queue = Promise.resolve();
/** Pictures are made one after another, with room between them for the page to answer. */
export const inTurn = (photo, work) => { queue = queue.then(() => photo.ready).then(() => new Promise((next) => { setTimeout(next); })).then(work).catch((error) => console.error(error)); return queue; };

const box = (id, material, [x0, x1], [y0, y1], [z0, z1]) => ({ kind: 'box', id, material, x0, x1, y0, y1, z0, z1 });
const SAMPLES = ['metselwerk-baksteen', 'hout-eiken', 'beton', 'isolatie-steenwol', 'metaal-koper'];
/** Blocks of materials, and a cavity wall with its layers laid open. */
const MODELS = {
  materials: () => SAMPLES.map((material, i) => [box(`sample-${i}`, material, [0, i === 1 ? 330 : 300], [0, 300], [0, 300])]),
  buildup: () => [[
    box('outer', 'metselwerk-baksteen', [0, 1000], [0, 100], [0, 420]),
    box('insulation', 'isolatie-pir', [0, 1000], [140, 260], [0, 640]),
    box('inner', 'kalkzandsteen', [0, 1000], [260, 410], [0, 860]),
    box('finish', 'gips', [0, 1000], [410, 430], [0, 860]),
  ]],
};
// What stands in the picture of each tile, from left to right.
const FAMILIES = {
  systems: ['nl-hsb-buitenwand', 'nl-metselverband', 'nl-houten-balklaag'],
  editor: ['nl-spouwmuur', 'nl-kanaalplaatvloer', 'nl-dakpannen'],
  paving: ['nl-verharding-betonstraatsteen', 'nl-verharding-asfalt', 'nl-trottoirband'],
  sewer: ['nl-inspectieput-vierkant', 'nl-put-kunststof', 'nl-putrand-rond'],
  landscape: ['nl-boom-zomereik', 'nl-haag-beuk', 'nl-lavendel'],
  traffic: ['nl-verkeerslichtmast', 'nl-lichtmast-arm', 'nl-afzetkegel'],
  street: ['nl-abri', 'nl-falco-linea-afvalbak', 'nl-grijsen-nietje'],
  track: ['nl-ballastspoor', 'nl-spoorstaaf'],
  hero: ['nl-kolom-heb', 'damwand-az', 'nl-kanaalplaatvloer', 'nl-ligger-gelamineerd-vuren', 'nl-hoedligger-gelast', 'nl-vast-kozijn', 'boutanker'],
  all: ['hea', 'nl-ligger-gelamineerd-vuren', 'boutanker'],
  profiles: ['nl-kolom-heb', 'nl-ligger-ipe', 'koker-warm'],
  worldprofiles: ['us-w-shapes', 'uk-pfc', 'us-l-angles'],
  timber: ['nl-balk-vuren-gezaagd', 'nl-ligger-gelamineerd-vuren', 'nl-clt-vloer-klh'],
  precast: ['nl-raamdorpel-beton', 'nl-put-beton'],
  sheetpiles: ['damwand-az', 'damwand-larssen'],
  foundations: ['nl-poer-opstorting', 'nl-poer-trapezium'],
  masonry: ['nl-metselsteen', 'nl-stalen-latei'],
  stairs: ['nl-betontrap'],
  fasteners: ['nl-schroef-torx', 'nl-bout-moer', 'nl-doorsteekanker'],
  castin: ['nl-kogelkopanker', 'nl-ankerrail-instort', 'nl-instortplaat'],
  services: ['nl-liftkooi', 'nl-zonnepaneel'],
  ventilation: ['nl-bocht-rond', 'nl-t-stuk-rechthoekig', 'nl-dakkap'],
  plumbing: ['nl-toilet-inbouwreservoir', 'nl-wastafel', 'nl-afsluiter'],
  electrical: ['nl-bocht-kabelgoot', 'nl-wandcontactdoos', 'nl-armatuur-paneel'],
  furniture: ['nl-stoel', 'nl-bank', 'nl-oven'],
  site: ['nl-torenkraan-62m', 'nl-telescoopkraan-60t'],
  floors: ['nl-kanaalplaatvloer', 'nl-bollenplaatvloer'],
  roofs: ['nl-dakplaat-staal', 'nl-sandwichpaneel-dak'],
  walls: ['nl-metalstudwand', 'nl-sandwichwand-beton'],
  windows: ['nl-vast-kozijn', 'nl-vliesgevel-schuco-fw50'],
  parts: ['nl-kozijnhout', 'nl-isolatieglas', 'nl-hoekanker'],
  reinforcement: ['beugel', 'wapeningsstaaf', 'haarspeld'],
  connections: ['stekanker', 'boutanker-met-plaat'],
  suppliers: ['nl-profiel-schuco-living', 'hakron-boutanker'],
  quantities: ['hijsanker', 'gaine-gebogen', 'plaatanker'],
  techniques: ['nl-kanaalplaatvloer', 'damwand-az'],
};

/** The four most different samples beside each other. */
const four = (children) => { const grid = document.createElement('div'); grid.className = 'four'; grid.append(...children); return grid; };
const mark = (text) => { const m = document.importNode(new DOMParser().parseFromString(text, 'image/svg+xml').documentElement, true); m.setAttribute('aria-hidden', 'true'); return m; };

const DRAWN = {
  hatches: ({ hatches }) => {
    const all = [...hatches.values()];
    const colour = all.filter((h) => h.fill);
    const pick = (colour.length >= 4 ? colour : all);
    const chosen = ['metselwerk', 'beton', 'isolatie', 'hout'].map((word) => pick.find((h) => h.names.nl.toLowerCase().includes(word))).filter(Boolean);
    for (const h of pick) if (chosen.length < 4 && !chosen.includes(h)) chosen.push(h);
    return four(chosen.map((h) => swatch(h, { fill: h.fill ? `rgb(${h.fill.join(',')})` : '#FFFFFF', width: 140, height: 84 })));
  },
  symbols: ({ list }) => four((list.symbols.samples ?? []).map(mark)),
  components: ({ list }) => four((list.symbols.componentSamples ?? []).map(mark)),
  // Lines as they are on a drawing: from thick to thin, and what each pattern says.
  standards: () => sheet(280, 160, ...[[3.6, ''], [2.4, ''], [1.8, '12 5'], [1.4, '26 5 3 5'], [1.4, '26 5 3 5 3 5'], [0.8, '']].map(([width, dash], i) => line([[22, 25 + i * 22], [258, 25 + i * 22]], { 'stroke-width': width, ...(dash ? { 'stroke-dasharray': dash } : {}), ...(i === 3 ? { stroke: AMBER } : {}) }))),
  // A small plan: walls, a door, a window and a size.
  cad: () => sheet(280, 160,
    svg('path', { d: 'M40,24H240V130H160V122H232V32H48V122H112V130H40Z', fill: INK }),
    svg('path', { d: 'M100,24h64v8h-64z', fill: '#FFF', stroke: INK, 'stroke-width': 1.2 }),
    line([[100, 28], [164, 28]], { 'stroke-width': 1 }),
    line([[112, 126], [112, 78]], { 'stroke-width': 2 }),
    svg('path', { d: 'M112,78A48,48 0 0 1 160,126', fill: 'none', stroke: INK, 'stroke-width': 0.9, 'stroke-dasharray': '5 3' }),
    line([[40, 146], [240, 146]], { stroke: AMBER, 'stroke-width': 1.2 }),
    ...[40, 112, 160, 240].map((x) => line([[x - 4, 150], [x + 4, 142]], { stroke: AMBER, 'stroke-width': 1.6 })),
    line([[140, 12], [140, 110]], { stroke: AMBER, 'stroke-width': 0.9, 'stroke-dasharray': '16 4 2 4' })),
  api: ({ list }) => {
    const code = document.createElement('pre');
    const part = (text, name) => { const s = document.createElement('span'); s.className = name; s.textContent = text; return s; };
    code.append(part('GET', 'verb'), ' api/v1/nl/index.json\n\n{\n  ', part('"country"', 'key'), `: "${list.country}",\n  `, part('"edition"', 'key'), `: "${list.edition}",\n  `, part('"families"', 'key'), ': [ … ]\n}');
    code.className = 'snippet';
    code.setAttribute('aria-hidden', 'true');
    return code;
  },
  // A page with paragraphs, and a field to fill in.
  specifications: () => sheet(280, 160,
    svg('path', { d: 'M74,8H188L208,28V160H74Z', fill: '#FFF', stroke: INK, 'stroke-width': 1.4 }),
    svg('path', { d: 'M188,8V28H208', fill: 'none', stroke: INK, 'stroke-width': 1.4 }),
    ...[36, 88, 140].flatMap((y, i) => [
      svg('rect', { x: 88, y: y - 5, width: [62, 78, 54][i], height: 6, fill: INK }),
      ...[14, 24, 34].slice(0, i === 2 ? 1 : 3).map((down, k) => line([[88, y + down - 2], [k === 2 ? 150 : 194, y + down - 2]], { stroke: '#A9A49C', 'stroke-width': 2.2 })),
    ]),
    svg('rect', { x: 146, y: 54, width: 48, height: 12, rx: 2, fill: '#FEF3C7', stroke: AMBER, 'stroke-width': 1.3 })),
  // A beam on two supports under a load, with its bending moment.
  norms: () => {
    const moment = Array.from({ length: 41 }, (_, i) => [50 + i * 4.5, 70 + 44 * (1 - ((i - 20) / 20) ** 2)]);
    const write = (text, x, y, more = {}) => { const t = svg('text', { x, y, style: `fill:${INK};font:500 17px 'Space Grotesk',system-ui,sans-serif`, 'text-anchor': 'middle', ...more }); t.append(text); return t; };
    return sheet(280, 160,
      svg('polygon', { points: moment.map((p) => p.join()).join(' '), fill: '#FEF3C7' }), line(moment, { stroke: AMBER }),
      line([[50, 26], [230, 26]], { 'stroke-width': 1.2 }),
      ...Array.from({ length: 10 }, (_, i) => svg('path', { d: `M${50 + i * 20},26V60m-3.500,-7l3.500,7l3.500,-7`, fill: 'none', stroke: INK, 'stroke-width': 1.2 })),
      svg('rect', { x: 46, y: 63, width: 188, height: 7, fill: INK }),
      ...[50, 230].map((x) => svg('path', { d: `M${x},70l-8,14h16z`, fill: '#FFF', stroke: INK, 'stroke-width': 1.5 })),
      write('q', 36, 42, { 'font-style': 'italic' }), write('M = q · L² / 8', 140, 146));
  },
};

/** Puts the picture of `name` in `place`; without one the icon that is there stays. */
export async function cover(name, place, { list, materials, hatches, solidsOf, format }) {
  if (DRAWN[name]) { place.classList.add('drawn'); place.replaceChildren(DRAWN[name]({ list, hatches })); return; }
  const photo = studio();
  if (!photo) return;
  const wanted = (FAMILIES[name] ?? []).slice(0, format?.width < 800 ? 4 : 9).filter((id) => list.families.some((f) => f.id === id));
  const sets = MODELS[name] ? MODELS[name]() : (await Promise.all(wanted.map((id) => solidsOf(id).catch(() => null)))).filter(Boolean);
  if (!sets.length) return;
  const picture = document.createElement('canvas');
  picture.setAttribute('aria-hidden', 'true');
  await inTurn(photo, () => {
    photo(picture, sets, materials, format);
    place.classList.add('model');
    place.replaceChildren(picture);
  });
}
export const hasCover = (name) => Boolean(DRAWN[name] || MODELS[name] || FAMILIES[name]);
