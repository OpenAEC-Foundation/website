// A building system over a whole wall, floor, ceiling or roof: what the editor shows and hands out.
// A component of the library shows a small piece of the system; here it fills the size that is asked
// for. How a system fills a surface is said in RULES; what sticks out is sawn off.
import { areaOf, boundsOf as edgesOf, cellsOf, openingOf, rectangle, rounded, tidied, without } from './contour.js';
import { behind, bentAlong, inCells, inTriangles, pierced, sliceOf, welded } from './cutting.js';
import { resolve } from './engine.js';
import { meshOf, volumeOf } from './geometry.js';
import { openingRules } from './openings.js';
import { bodyOf } from './views.js';

const up = (v) => Math.max(1, Math.ceil(v - 1e-6));

// The rules. Each gets the length and the width (or height) of the surface and the sizes of the type,
// and says which sizes of the component go with them.
/** The component has a length and a width, or height, of its own. */
const own = (u, v) => ({ sizes: (L, W) => ({ [u]: L, [v]: W }) });
/** Whole modules next to each other, a by c. */
const modules = (more = {}) => ({ sizes: (L, W, v) => ({ nx: up(L / v.a), ny: up(W / v.c), ...more }), modules: (v) => [v.a, v.c] });
/** Boards or sheets above each other, `bw` apart, over the length. */
const boards = { sizes: (L, W, v) => ({ n: up(W / v.bw), L }), modules: (v) => [null, v.bw], longest: 6000 };
/** A cross-section that is drawn out over the length, element next to element. */
const elements = (pitch) => ({ repeat: pitch ?? ((v) => v.bw ?? v.b) });
/** Tiles on battens. */
const tiles = (row, column) => ({ sizes: (L, W, v) => ({ rijen: up(W / v[row]), kolommen: up(L / (column ? v[column] : v.b)) }), modules: (v) => [column ? v[column] : v.b, v[row]] });
// Elements that leave a joint open lie on the whole width of their module.
const grid = (v) => Math.ceil((v.bw ?? v.b) / 5 - 0.01) * 5;

const wall = (rule, more) => ({ lie: 'wall', ...rule, ...more });
const floor = (rule, more) => ({ lie: 'floor', ...rule, ...more });

export const RULES = [
  // Walls.
  [/^nl-(hsb-(buiten|binnen)wand|staalframewand|gevelbekleding|spouwmuur|metselverband)$/, wall(own('L', 'h'))],
  [/^nl-metalstudwand(-gyproc)?$/, wall(elements((v, wide) => wide))],
  [/^nl-clt-wand-klh$/, wall({ sizes: (L) => ({ b: L / up(L / 3500) }), again: (v, L) => L / up(L / 3500) })],
  [/^nl-vliesgevel-(?!deur$|raam$)/, wall({ sizes: (L, W) => ({ n: up(L / 1500), m: up(W / 1500), bx: L / up(L / 1500), hz: W / up(W / 1500) }), modules: () => [1500, 1500] })],
  [/^nl-(zweeds-rabat|bevelsiding|rabatdeel|rhombusdeel)$/, wall(boards)],
  [/^nl-sandwichpaneel-gevel$/, wall({ ...boards, longest: 12000, turn: ([x, y, z]) => [x, -z, y] })],
  // Floors.
  [/^nl-(kanaalplaatvloer|appartementenvloer|leidingplaatvloer|ribbenvloer|siegwartvloer|vbi-(kanaalplaat|appartementen|leiding)vloer|van-nieuwpoort-(installatie|kanaalplaat|ribcassette)vloer)$/, floor(elements(grid))],
  [/^nl-(isolatieplaatvloer|breedplaatvloer|bollenplaatvloer|tt-plaatvloer|staalplaatbetonvloer|combinatievloer|ps-isolatievloer|massieve-plaatvloer|vbi-(isolatieplaat|ps-isolatie)vloer|van-nieuwpoort-geisoleerde-kanaalplaatvloer)$/, floor(elements())],
  [/^nl-van-nieuwpoort-(breedplaat|polyplaat)vloer$/, floor({ sizes: (L) => ({ L }), again: (v) => v.bw })],
  [/^nl-clt-vloer-klh$/, floor({ sizes: (L, W) => ({ b: W / up(W / 3500) }), again: (v, L, W) => W / up(W / 3500) })],
  [/^nl-houten-balklaag$/, floor(own('L', 'h'))],
  [/^nl-verhoogde-vloer$/, floor({ sizes: (L, W, v) => ({ nx: up(L / v.m), ny: up(W / v.m) }), modules: (v) => [v.m, v.m] })],
  // Ceilings.
  [/^nl-systeemplafond$/, floor(own('L', 'h'))],
  [/^nl-(plafond-(mineraal-(t24|verdiept|verdekt)|metaal-(inleg|inklem|panelen)|houten-(tegel|latten)|houtwolcement|gips(-geperforeerd|-regelwerk|-klimaat)?|lamellen-(hout|metaal)|open-raster|strekmetaal|viltlamellen|viltraster|kunststof-schroten|spanfolie|cleanroom)|inteco-pareaulux-(30bd|hout|heartfelt))$/, floor(own('L', 'b'))],
  [/^nl-plafond-metaal-gang$/, floor(own('L', 'b'), { most: { width: 3000 } })],
  [/^nl-(plafond-klimaat-metaal|inteco-(meandro|meandro-clean|meandro-v|mecuro|oxzero|phaseo-pack))$/, floor(modules())],
  // Paving.
  [/^nl-verharding-(asfalt|betonstraatsteen|betontegel|grasbeton|halfverharding|straatbaksteen)$/, floor(own('L', 'b'))],
  // Roofs: the length along the gutter and the length of the slope. The metal ones are drawn flat, with
  // the slope along x: they are turned, so that the gutter runs along x, and lifted to their pitch.
  // Their slope runs along x; the eaves come in front, like those of the other roofs.
  [/^nl-(dakpannen|betondakpannen)$/, { lie: 'roof', turn: ([x, y, z]) => [-y, x, z], ...tiles('lat', 'dekkend') }],
  [/^nl-felsplaat-zink$/, { lie: 'roof', turn: ([x, y, z]) => [-y, x, z], tilt: true, sizes: (L, W, v) => ({ n: up(L / v.bw), L: W }), modules: (v) => [v.bw, null] }],
  [/^nl-roevenbekleding-zink$/, { lie: 'roof', turn: ([x, y, z]) => [-y, x, z], tilt: true, sizes: (L, W, v) => ({ n: up(L / v.bd), L: W }), modules: (v) => [v.bd, null] }],
  [/^nl-leien-dakvlak$/, { lie: 'roof', sizes: (L, W) => ({ Bw: L, Lw: W }) }],
  [/^nl-sandwichpaneel-dak$/, { lie: 'roof', turn: ([x, y, z]) => [-y, x, z], tilt: true, sizes: (L, W, v) => ({ n: up(L / v.bw), L: W }), modules: (v) => [v.bw, null] }],
];
/** The pitch of a roof whose component has none of its own, in degrees. */
export const PITCH = { least: 3, most: 75, usual: 30 };
export const ruleOf = (id) => RULES.find(([name]) => name.test(id))?.[1] ?? null;

const boundsOf = (meshes) => meshes.reduce((box, { points }) => points.reduce((b, p) => { for (let k = 0; k < 3; k += 1) { if (p[k] < b[0][k]) b[0][k] = p[k]; if (p[k] > b[1][k]) b[1][k] = p[k]; } return b; }, box), [[Infinity, Infinity, Infinity], [-Infinity, -Infinity, -Infinity]]);
const shifted = (mesh, [dx, dy, dz]) => ({ points: mesh.points.map(([x, y, z]) => [x + dx, y + dy, z + dz]), faces: mesh.faces });

/** What belongs to a part and not to its shape. */
const lookOf = ({ id, material, part, finish, tone, shade, tint, rank, seamless, model, phase }) => Object.fromEntries(Object.entries({ id, material, part, finish, tone, shade, tint, rank, seamless, model, phase }).filter(([, v]) => v !== undefined));
/** Every solid as meshes, loose blocks each on their own. */
function meshed(solid) {
  if (solid.kind !== 'blocks') return [{ look: lookOf(solid), mesh: welded(meshOf(solid)) }];
  return solid.boxes.map((box, i) => ({ look: { ...lookOf(solid), ...(solid.single ? { tint: ((i * i + 3 * i + (i >> 3)) % 7 + 1) / 7 } : {}) }, mesh: welded(meshOf({ kind: 'blocks', boxes: [box] })) }));
}
/** More than this is no longer something to look at in a browser. */
function roomFor(pieces, times = 1) {
  if (pieces.length * times > LIMITS.pieces || pieces.reduce((sum, p) => sum + p.mesh.faces.length, 0) * times > LIMITS.faces) throw Object.assign(new Error('too many parts'), { rule: 'parts' });
}
/** Pieces of the same part in one mesh again. */
function gathered(pieces) {
  const parts = new Map();
  for (const { look, mesh } of pieces) {
    if (!mesh.faces.length) continue;
    const key = `${look.id}|${look.tint ?? ''}`;
    if (!parts.has(key)) parts.set(key, { ...look, ...(look.tint ? { id: `${look.id}-${Math.round(look.tint * 7)}` } : {}), kind: 'mesh', points: [], faces: [] });
    const part = parts.get(key);
    const first = part.points.length;
    for (const p of mesh.points) part.points.push(p);
    for (const f of inTriangles(mesh).faces) part.faces.push(f.map((i) => i + first));
  }
  return [...parts.values()];
}

export const LIMITS = { length: [300, 20000], width: [300, 12000], radius: [500, 50000], pieces: 9000, faces: 900000 };

/** The sizes that the surface decides have no largest value here: that one is for the small piece in the library. */
const loosened = (family, names) => ({ ...family, parameters: family.parameters.map(({ maximum, ...p }) => (names.includes(p.name) || maximum === undefined ? p : { ...p, maximum })) });

// Sizes that only lay a small example open, to show what lies behind: rows left out, and a set-back of each layer.
const OPENERS = ['o', 'u'];
/** The sizes of a component that lay it open; they belong to `open`, not to the system itself. */
export const openersOf = (family) => family.parameters.filter((p) => OPENERS.includes(p.name) && p.minimum === 0 && ['type', 'instance'].includes(p.role)).map((p) => p.name);

/**
 * A system over a surface.
 *   length, width  of the surface; the width of a wall is its height, that of a roof the length of its slope
 *   values         other sizes of the component
 *   contour        the outline of the surface, [[u, v], …], when it is no rectangle; it then says the length and width too
 *   corner         radius of the corners of a floor or ceiling
 *   radius         radius of a wall on a curve, 0 for a straight one; below 0 it bends the other way
 *   pitch          of a roof that is drawn flat, in degrees
 *   openings       { at, sill, width, height }, or { at, sill, width, round: true } with the width as diameter; they may lie over the edge
 *   open           shows the layers of a build-up in steps
 * Gives the parts as meshes with their place in millimetres, counts of the elements, and what the
 * openings ask for: a trimmer, a lintel or extra studs are among the parts.
 */
export function assemble(family, typePath, { length, width, contour, values = {}, corner = 0, radius = 0, pitch: slope = PITCH.usual, openings = [], open = false }) {
  const rule = ruleOf(family.identity.id);
  if (!rule) throw new Error(`${family.identity.id} is no system that fills a surface`);
  let outline = null;
  if (contour) {
    const [u, v] = edgesOf(contour);
    outline = tidied(contour.map((p) => [p[0] - u, p[1] - v]));
    [, , length, width] = edgesOf(outline);
  }
  const openers = openersOf(family);
  if (!open) values = { ...values, ...Object.fromEntries(openers.map((name) => [name, 0])) };
  // An outline of its own is that of one slope.
  if (outline && family.parameters.some((p) => p.name === 'vlakken')) values = { ...values, vlakken: 1 };
  const plain = resolve(family, typePath, values);
  const v = plain.values;
  const upright = rule.lie === 'wall';
  // Boards come in lengths: over a longer wall there are more of them in one row.
  const lengths = rule.longest ? up(length / rule.longest) : 1;
  const sizes = rule.sizes?.(length / lengths, width, v) ?? {};
  const result = rule.sizes ? resolve(loosened(family, Object.keys(sizes)), typePath, { ...values, ...sizes }) : plain;
  let pieces = bodyOf(result, family, upright ? width : length).filter((s) => s.model !== false && !s.phase?.demolished).flatMap(meshed);
  // A turn keeps the inside in: all of them are turns and no mirror images.
  if (rule.turn) pieces = pieces.map(({ look, mesh }) => ({ look, mesh: { points: mesh.points.map(rule.turn), faces: mesh.faces } }));
  roomFor(pieces);
  if (!pieces.length) throw new Error('nothing to show');
  // Roof tiles lie at their pitch already: they are laid flat for as long as they are sawn.
  const tiled = rule.lie === 'roof' && !rule.tilt;
  const steep = tiled && (outline || openings.length) ? ((result.values.helling ?? 0) * Math.PI) / 180 : 0;
  if (steep) pieces = leant(pieces, -steep);
  const start = boundsOf(pieces.map((p) => p.mesh));
  // The surface begins at 0: along x, and across it along y, or up along z for a wall.
  const across = upright ? 2 : 1;
  const along = rule.repeat && upright ? start[1][0] - start[0][0] : 0;
  pieces = pieces.map(({ look, mesh }) => ({ look, mesh: shifted(mesh, start[0].map((c, k) => (upright && k === 1 ? 0 : -c))) }));
  // The boxes of the parts before anything is sawn, for the rules about openings: along, across and through.
  const flat = (b) => (upright ? [b[0], b[1], b[4], b[5], b[2], b[3]] : b);
  let bars = !openings.length || rule.turn ? [] : bodyOf(result, family, upright ? width : length).filter((s) => s.model !== false && !s.phase?.demolished).flatMap((s) => (s.kind === 'blocks' ? s.boxes : [boundsOf([meshOf(s)])].map(([p, q]) => [p[0], q[0], p[1], q[1], p[2], q[2]])).map((b) => ({ material: s.material, unit: Boolean(s.single), box: flat(b.map((c, k) => (upright && k >> 1 === 1 ? c : c - start[0][k >> 1]))) })));
  const modules = [];
  // Element next to element: over the length of a wall, over the width of a floor.
  const pitch = rule.repeat ? rule.repeat(v, along) : rule.again?.(v, length, width);
  const next = (pitch, axis, reach) => {
    const count = up(reach / pitch);
    roomFor(pieces, count);
    const [one, few] = [pieces, bars];
    bars = Array.from({ length: count }, (_, i) => few.map((bar) => ({ ...bar, box: bar.box.map((c, k) => (k >> 1 === (axis ? 1 : 0) ? c + i * pitch : c)) }))).flat();
    pieces = Array.from({ length: count }, (_, i) => one.map(({ look, mesh }) => { const move = [0, 0, 0]; move[axis] = i * pitch; return { look: { ...look, id: `${look.id}-${i + 1}`, element: i + 1, ...(i % 2 ? { shade: 1 } : {}) }, mesh: shifted(mesh, move) }; })).flat();
    modules.push({ way: axis === 0 ? 'u' : 'v', count, size: Math.round(pitch * 10) / 10, last: Math.round((reach - (count - 1) * pitch) * 10) / 10 });
  };
  if (lengths > 1) next(length / lengths, 0, length);
  if (pitch) next(pitch, upright ? 0 : 1, upright ? length : width);
  for (const [i, size] of (rule.modules?.(result.values) ?? []).entries()) {
    if (!size) continue;
    const reach = i ? width : length;
    const count = up(reach / size);
    modules.push({ way: 'uv'[i], count, size, last: Math.round((reach - (count - 1) * size) * 10) / 10 });
  }
  const shape = rounded(outline ?? rectangle(length, width), rule.lie === 'floor' ? corner : 0);
  const cells = cellsOf(shape);
  const areas = cells.map((cell) => cell.map(([p]) => p));
  const holes = openings.map((o) => ({ ...o, outline: openingOf(o) }));
  const { advice, added, cuts } = openingRules(holes, { id: family.identity.id, length, width, outline: shape, cells: areas, pitch: modules[0]?.size, last: modules[0]?.last, values: result.values, steel: result.type.shape?.build?.layers.find((l) => l.kind === 'frame')?.steel, bars });
  // Roof tiles stay whole along the edges of a plain roof; anything else is sawn to size.
  pieces = trimmed(pieces, { cells: tiled && !outline ? null : cells, holes: holes.map((o) => o.outline), cuts, added, upright });
  if (steep) { pieces = leant(pieces, steep); }
  const ranked = pieces.some((p) => p.look.rank > 0);
  const layered = ranked || openers.length > 0;
  if (open && ranked) pieces = stepped(pieces, length);
  // A cut through a wall on a curve is that through the wall before it was bent.
  const straight = upright && radius ? gathered(pieces) : null;
  if (straight) {
    // Bent, and turned so that both ends lie on one line in front.
    const half = -length / radius / 2;
    const [c, s] = [Math.cos(half), Math.sin(half)];
    pieces = pieces.map(({ look, mesh }) => { const bent = bentAlong(mesh, radius); return { look, mesh: { points: bent.points.map(([x, y, z]) => [x * c - y * s, x * s + y * c, z]), faces: bent.faces } }; });
  }
  if (rule.tilt) {
    const [c, s] = [Math.cos((slope * Math.PI) / 180), Math.sin((slope * Math.PI) / 180)];
    pieces = pieces.map(({ look, mesh }) => ({ look, mesh: { points: mesh.points.map(([x, y, z]) => [x, y * c - z * s, y * s + z * c]), faces: mesh.faces } }));
  }
  const solids = gathered(pieces);
  const area = without(areas, holes.map((o) => o.outline)).reduce((sum, p) => sum + areaOf(p), 0) / 1e6;
  return { ...(straight ? { straight } : {}), layered, length, width, outline: shape, area, advice, type: result.type, values: result.values, solids, profiles: [], modules, lie: rule.lie, tilt: Boolean(rule.tilt) };
}

/** Parts turned about the length, up by an angle in radians. */
function leant(pieces, angle) {
  const [c, s] = [Math.cos(angle), Math.sin(angle)];
  return pieces.map(({ look, mesh }) => ({ look, mesh: { points: mesh.points.map(([x, y, z]) => [x, y * c - z * s, y * s + z * c]), faces: mesh.faces } }));
}
/** The parts within the outline, without the openings, and with what the openings ask for in the place that was cut for it. */
function trimmed(pieces, { cells, holes, cuts, added, upright }) {
  const [side, deep] = upright ? [2, 1] : [1, 2];
  const within = (mesh, openings) => openings.reduce((m, o) => (m.faces.length ? pierced(m, o, upright) : m), cells ? inCells(mesh, cells, upright) : mesh);
  const makes = cuts.map(([u0, u1, v0, v1, w0, w1]) => ({ outline: [[u0, v0], [u1, v0], [u1, v1], [u0, v1]], w0, w1 }));
  const left = pieces.map(({ look, mesh }) => {
    let now = within(mesh, holes);
    if (makes.length && now.faces.length) {
      const [low, high] = boundsOf([now]).map((p) => p[deep]);
      for (const m of makes) if (now.faces.length && high > m.w0 + 1 && low < m.w1 - 1) now = pierced(now, m.outline, upright);
    }
    return { look, mesh: now };
  });
  return left.concat(added.map(({ id, material, box: b, open }) => {
    const at = [[b[0], b[1]], [], []];
    at[side] = [b[2], b[3]];
    at[deep] = [b[4], b[5]];
    return { look: { id, material, added: true }, mesh: within(welded(meshOf({ kind: 'blocks', boxes: [at.flat()] })), open ? holes : []) };
  }));
}

/** The build-up opened in steps, so that every layer shows: the first layer is the shortest, the last keeps its length. */
function stepped(pieces, length) {
  const last = Math.max(...pieces.map((p) => p.look.rank ?? 0));
  return pieces.map(({ look, mesh }) => (look.rank === undefined ? { look, mesh } : { look, mesh: behind(mesh, [1, 0, 0], length * (0.22 + (0.78 * look.rank) / last)) }));
}

/** The cuts that go with each kind of surface: the direction that is looked along, and which size it is a part of. */
export const CUTS = {
  wall: { plan: [[0, 0, 1], 'width'], section: [[1, 0, 0], 'length'] },
  floor: { section: [[1, 0, 0], 'length'], along: [[0, -1, 0], 'width'] },
  roof: { section: [[1, 0, 0], 'length'] },
};
/** One cut through a system, at a part from 0 to 1 of its length or width: an area for every piece that is cut. */
export function cutThrough({ solids, straight, lie, length, width }, name, part) {
  const [n, size] = CUTS[lie][name];
  // Just beside a round number, so that the cut does not run along a joint.
  const at = (size === 'length' ? length : width) * part + 0.137;
  const from = name === 'section' && straight ? straight : solids;
  return from.flatMap((s) => sliceOf(s, n, n[1] < 0 ? -at : at).map((loops, i) => ({ id: `${s.id}-${i}`, material: s.material, loops, area: 0 })));
}

/** What there is of each material: volume in m³ and, where the density is known, the mass in kg. */
export function amounts(solids, materials) {
  const found = new Map();
  for (const s of solids) found.set(s.material, (found.get(s.material) ?? 0) + Math.abs(volumeOf(s)) / 1e9);
  return [...found].map(([id, volume]) => ({ id, volume, mass: materials.get(id)?.density ? volume * materials.get(id).density : null })).sort((a, b) => b.volume - a.volume);
}
