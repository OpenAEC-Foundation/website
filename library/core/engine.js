// Resolves a library family: type values, then formulas, then constraints,
// then nodes. Pure and dependency-free, so the build and the web page share it.
import { sheetOutline, turningLeft } from './sheet-metal.js';
import { evaluate } from './formula.js';
import { centreline } from './geometry.js';
import { shelfAngle } from './facade.js';
import { buildUp } from './layers.js';
import { roadOf } from './paving.js';
import { CROWNS, foliageOf, treeOf, tuftOf } from './plants.js';
import { panFrom, panOf } from './pan.js';
import { sheetWall } from './retaining.js';
import { acrossRoof, looseRidge, tiledRoof } from './tiles.js';
import {
  areaOf, cShape, circleHollow, groovedRailShape, iShape, lShape, outline, railShape, rectangle, rectangleHollow, roundFlange, solidCircle, tShape, uShape,
} from './profiles.js';

export const PARAMETRIC_VERSION = '0.1';

const own = (object, key) => Object.prototype.hasOwnProperty.call(object, key);
const box = ({ x0, x1, y0, y1, z0, z1, material }, id) => {
  if (!(x1 > x0 && y1 > y0 && z1 > z0)) throw new Error(`Node "${id}": no room left for this part`);
  return { kind: 'box', id, material, x0, x1, y0, y1, z0, z1 };
};

/** The bodies of a pressed tile: the tile has the name of its node, what lies on it a number behind it. */
const pressed = (parts, id, material) => parts.map(({ id: name, points, faces }) => ({ kind: 'mesh', id: name === 'pan' ? id : `${id}-${name}`, material, points, faces, views: true }));
const numbers = (...names) => Object.fromEntries(names.map((n) => [n, 'number']));
const profileNode = (make, ...names) => ({ inputs: numbers(...names), run: (v) => ({ profile: make(v) }) });

const member = (axis) => ({
  inputs: { profile: 'port', length: 'number', material: 'text' },
  optional: { model: 'flag' },
  replaces: 'profile',
  run: (v, id) => {
    if (!(v.length > 0)) throw new Error(`Node "${id}": length must be larger than 0`);
    const [outline, ...holes] = v.profile;
    return { solids: [{ kind: 'extrusion', id, material: v.material, outline, ...(holes.length ? { holes } : {}), length: v.length, ...(axis === 'z' ? { axis } : {}), ...(v.model ? { model: true } : {}) }] };
  },
});

/** A rectangle b wide round y = middle, from z = z0 over t. */
const rectangleAt = (b, z0, t, middle = 0) => [[middle - b / 2, z0, 0], [middle + b / 2, z0, 0], [middle + b / 2, z0 + t, 0], [middle - b / 2, z0 + t, 0]];

const part = (ifc) => (ifc ? { part: { ifc } } : {});

/**
 * Turned a quarter round the z axis, so that x points along y, and then moved. In place
 * of that quarter turn, `lean` lifts x towards z and `swing` then turns it round z, in degrees.
 */
const PLACING = { axis: 'text', ...numbers('dx', 'dy', 'dz', 'lean', 'swing') };
const placed = ({ axis, dx = 0, dy = 0, dz = 0, lean, swing }, id) => {
  if (axis !== undefined && axis !== 'y') throw new Error(`Node "${id}": unknown axis "${axis}"`);
  return { ...(axis ? { quarter: true } : {}), ...(lean !== undefined || swing !== undefined ? { aim: [lean ?? 0, swing ?? 0], views: true } : {}), ...(dx || dy || dz ? { move: [dx, dy, dz] } : {}) };
};

/** The middles of `count` things in a row, `step` apart, evenly round 0. */
const middles = (count, step, id) => {
  if (!Number.isInteger(count) || count < 1) throw new Error(`Node "${id}": count must be a whole number from 1`);
  return Array.from({ length: count }, (_, i) => (i - (count - 1) / 2) * step);
};

/** Fixed node types. A changed meaning gets a new version next to the old one. */
export const NODE_TYPES = {
  'iShape@1': profileNode(iShape, 'h', 'b', 'tw', 'tf', 'r', 'r2', 'slope'),
  'uShape@1': profileNode(uShape, 'h', 'b', 'tw', 'tf', 'r', 'r2', 'slope'),
  'tShape@1': profileNode(tShape, 'h', 'b', 'tw', 'tf', 'r', 'r2', 'r3'),
  'lShape@1': profileNode(lShape, 'h', 'b', 't', 'r', 'r2'),
  'cShape@1': profileNode(cShape, 'h', 'b', 't', 'c', 'ro', 'ri'),
  'rectangleHollow@1': profileNode(rectangleHollow, 'h', 'b', 't', 'ro', 'ri'),
  'circleHollow@1': profileNode(circleHollow, 'd', 't'),
  'rectangle@1': profileNode(rectangle, 'b', 'h'),
  'rail@1': profileNode(railShape, 'h', 'b', 'k', 'tw', 'hk', 'hf'),
  'groovedRail@1': profileNode(groovedRailShape, 'h', 'b', 'tw', 'c', 'c1', 'c2'),
  'circle@1': profileNode(solidCircle, 'd'),
  // A round flange: a bore di and n holes of m on a circle k.
  'flange@1': profileNode(roundFlange, 'd', 'di', 'k', 'm', 'n'),
  // Ballasted track along x, with the top of the rails at z = 0: two rails, sleepers across and
  // the ballast they lie in. The cut is taken through a sleeper.
  'track@1': {
    inputs: { profile: 'port', ...numbers('gauge', 'railHeight', 'railHead', 'pad', 'sleeperLength', 'sleeperWidth', 'sleeperTop', 'sleeperHeight', 'spacing', 'depth', 'shoulder', 'length'), rail: 'text', sleeper: 'text', ballast: 'text' },
    replaces: 'profile',
    run: ({ profile, gauge, railHeight, railHead, pad, sleeperLength, sleeperWidth, sleeperTop, sleeperHeight, spacing, depth, shoulder, length, rail, sleeper, ballast }, id) => {
      if (!(spacing > sleeperWidth && length > spacing)) throw new Error(`Node "${id}": the sleepers need room between them`);
      const model = { model: true };
      const y = (gauge + railHead) / 2;
      const top = -railHeight - pad;
      const rails = [-y, y].map((at) => profile[0].map(([u, v, bulge]) => [u + at, v - railHeight / 2, bulge]));
      const [low, level] = [top - sleeperHeight - depth, top - 25];
      const half = sleeperLength / 2 + shoulder;
      const bed = [[-half - 1.5 * (level - low), low, 0], [half + 1.5 * (level - low), low, 0], [half, level, 0], [-half, level, 0]];
      const count = Math.max(1, Math.floor((length - sleeperWidth) / spacing) + 1);
      const first = (length - (count - 1) * spacing - sleeperWidth) / 2;
      const rectangleOf = (a, b, c, d) => [[a, c, 0], [b, c, 0], [b, d, 0], [a, d, 0]];
      const pads = rails.map((r) => { const xs = r.map((p) => p[0]); return [Math.min(...xs), Math.max(...xs)]; });
      const cut = (material, loop) => ({ layer: 'section', material, loops: [loop] });
      return {
        solids: [
          { kind: 'extrusion', id: 'ballast', material: ballast, outline: bed, length, ...model, part: { ifc: 'IfcCourse' } },
          ...Array.from({ length: count }, (_, i) => ({ kind: 'frustum', id: `dwarsligger-${i + 1}`, material: sleeper, b0: sleeperWidth, d0: sleeperLength, b1: sleeperTop, d1: sleeperLength, z0: top - sleeperHeight, z1: top, move: [first + i * spacing + sleeperWidth / 2, 0, 0], ...model, part: { ifc: 'IfcTrackElement' } })),
          ...rails.map((outline, i) => ({ kind: 'extrusion', id: `spoorstaaf-${i + 1}`, material: rail, outline, length, ...model, part: { ifc: 'IfcRail' } })),
          { kind: 'blocks', id: 'onderlegplaten', material: 'epdm', ...model, part: { ifc: 'IfcTrackElement' }, boxes: Array.from({ length: count }, (_, i) => pads.map(([a, b]) => [first + i * spacing + (sleeperWidth - sleeperTop) / 2, first + i * spacing + (sleeperWidth + sleeperTop) / 2, a, b, top, top + pad])).flat() },
        ],
        // In the section the ballast stops at the sleeper.
        profiles: [cut(ballast, [...bed.slice(0, 3), [sleeperLength / 2, level, 0], [sleeperLength / 2, top - sleeperHeight, 0], [-sleeperLength / 2, top - sleeperHeight, 0], [-sleeperLength / 2, level, 0], bed[3]]), cut(sleeper, rectangleOf(-sleeperLength / 2, sleeperLength / 2, top - sleeperHeight, top)), ...pads.map(([a, b]) => cut('epdm', rectangleOf(a, b, top, top + pad))), ...rails.map((r) => cut(rail, r))],
      };
    },
  },
  // A build-up of layers that the type carries: studs, boards, brickwork and what lies between them.
  'buildUp@1': {
    inputs: { length: 'number', height: 'number' },
    // The size of the bricks and their joints, when they can be chosen; all six go together.
    optional: { spacing: 'number', ...numbers('brickLength', 'brickHeight', 'brickWidth', 'headJoint', 'bedJoint', 'recess'), brick: 'text', mortar: 'text' },
    run: ({ brickLength, brickHeight, brickWidth, headJoint, bedJoint, recess, brick, mortar, ...v }, id, type) => {
      if (!type.shape?.build) throw new Error(`Node "${id}": this type has no layers`);
      return buildUp(type.shape.build, { ...v, ...(brickLength ? { brick: { length: brickLength, height: brickHeight, width: brickWidth, head: headJoint, bed: bedJoint, recess, ...(brick ? { material: brick } : {}), ...(mortar ? { mortar } : {}) } } : {}) });
    },
  },
  // A roof of the tile that a type holds, on its battens. The batten spacing and the cover stay within the play of the tile.
  'tiledRoof@1': {
    inputs: { ...numbers('lath', 'cover', 'rows', 'columns', 'pitch', 'slopes'), material: 'text' },
    run: ({ slopes, ...v }, id, type) => {
      const tile = type.shape?.tile;
      if (!tile) throw new Error(`Node "${id}": this type has no tile`);
      for (const [name, value, [low, high]] of [['batten spacing', v.lath, tile.lath], ['cover', v.cover, tile.covers]]) if (value < low - 1e-6 || value > high + 1e-6) throw new Error(`Node "${id}": the ${name} must be ${low} to ${high} mm for this tile`);
      const { solids } = tiledRoof({ ...v, tile, both: slopes === 2, ridge: true });
      return { solids, profiles: acrossRoof(tile, v.cover, v.columns).map(([material, loop]) => ({ layer: 'section', material: material ?? v.material, loops: [loop.map(([x, y]) => [x, y, 0])] })) };
    },
  },
  // One loose roof tile that a type holds, or a verge tile when `side` is links or rechts.
  'roofTile@1': {
    inputs: { lath: 'number', material: 'text' },
    optional: { side: 'text', ...numbers('wide', 'foot', 'head') },
    run: ({ lath, side = 'geen', material, wide, foot, head }, id, type) => {
      const tile = type.shape?.tile;
      if (!tile) throw new Error(`Node "${id}": this type has no tile`);
      if (!['geen', 'links', 'rechts'].includes(side)) throw new Error(`Node "${id}": unknown side "${side}"`);
      return { solids: pressed(panFrom(tile, { lath, side, ...type.shape.piece, ...(wide > 0 ? { verge: { ...type.shape.piece?.verge, ...(side === 'geen' ? {} : { kind: side }), wide, ...(foot > 0 ? { foot, head } : {}) } } : {}) }), id, material) };
    },
  },
  // One loose ridge tile with a collar.
  'ridgeTile@1': {
    inputs: { material: 'text' },
    run: ({ material }, id, type) => {
      if (!type.shape?.ridgeTile) throw new Error(`Node "${id}": this type has no ridge tile`);
      return { solids: looseRidge(type.shape.ridgeTile, material) };
    },
  },
  // The cross-section of a road that a type holds, drawn out along x.
  'road@1': {
    inputs: { length: 'number' },
    run: ({ length }, id, type) => {
      if (!type.shape?.road) throw new Error(`Node "${id}": this type has no strips`);
      return roadOf(type.shape.road, length);
    },
  },
  // An angle on brackets that carries a brick outer leaf. `fixing` is a cast-in rail or an anchor.
  'shelfAngle@1': {
    inputs: { ...numbers('length', 'cavity', 'below', 'leg', 'upright', 't', 'rise', 'web', 'plate', 'spacing', 'end', 'bolt', 'embed'), fixing: 'text', material: 'text' },
    run: (v) => ({ solids: shelfAngle(v) }),
  },
  // A wall of the sheet pile that a type holds. `cap` is none, concrete or steel; with a
  // waling depth it has a waling of two channels, and with an anchor diameter its anchors.
  'sheetWall@1': {
    inputs: { ...numbers('count', 'width', 'height', 'length'), cap: 'text' },
    optional: numbers('capWidth', 'capHeight', 'capThickness', 'capEmbed', 'walingDepth', 'gap', 'h', 'b', 'tw', 'tf', 'r', 'r2', 'slope', 'anchor', 'anchorBore', 'angle', 'every', 'free', 'bond', 'grout', 'plate', 'plateThickness', 'nut'),
    run: (v, id, type) => {
      if (!type.shape?.pile) throw new Error(`Node "${id}": this type has no sheet pile`);
      if (!['none', 'concrete', 'steel'].includes(v.cap)) throw new Error(`Node "${id}": unknown capping "${v.cap}"`);
      const { count, width, height, length } = v;
      return { solids: sheetWall(type.shape.pile, {
        count, width, height, length,
        ...(v.cap === 'none' ? {} : { cap: { kind: v.cap, width: v.capWidth, height: v.capHeight, thickness: v.capThickness, embed: v.capEmbed } }),
        ...(v.walingDepth ? { waling: { depth: v.walingDepth, gap: v.gap, h: v.h, b: v.b, tw: v.tw, tf: v.tf, r: v.r, r2: v.r2, slope: v.slope } } : {}),
        ...(v.anchor ? { anchor: { d: v.anchor, di: v.anchorBore, angle: v.angle, every: v.every, free: v.free, bond: v.bond, grout: v.grout, plate: v.plate, thickness: v.plateThickness, nut: v.nut } } : {}),
      }) };
    },
  },
  // The fixed section that a type carries: regions of one material each, and loose lines.
  'typeShape@1': {
    inputs: {},
    // Concrete lugs under the ribs at the left and the right side, `lug` long and at most `pitch` apart.
    optional: { lugsLeft: 'flag', lugsRight: 'flag', lug: 'number', pitch: 'number' },
    run: ({ lugsLeft = false, lugsRight = false, lug, pitch }, id, type) => {
      if (!type.shape) throw new Error(`Node "${id}": this type has no shape`);
      const bulged = (loop) => loop.map(([x, y]) => [x, y, 0]);
      const sides = [...(lugsLeft ? ['left'] : []), ...(lugsRight ? ['right'] : [])];
      const { lugs = [], cuts = [] } = type.shape;
      if (sides.length && !lugs.length) throw new Error(`Node "${id}": this type has no lugs`);
      const around = sides.length ? cuts.find((c) => c.sides === (sides.length > 1 ? 'both' : sides[0])).loops : null;
      const [concrete, insulation] = ['beton-prefab', 'isolatie-eps'].map((m) => type.shape.regions.find((r) => r.material === m));
      // The section goes through the lugs, so the insulation stops beside them.
      const regions = around
        ? [...type.shape.regions.filter((r) => r !== insulation), ...around.map((loop) => ({ ...insulation, loops: [loop] })), ...lugs.filter((l) => sides.includes(l.side)).map((l) => ({ ...concrete, loops: [l.loop], lug: { side: l.side, length: lug, pitch } }))]
        : type.shape.regions;
      return {
        profiles: [
          ...regions.map((r) => ({ layer: r.material === 'isolatie-eps' ? 'insulation' : 'section', material: r.material, ...(r.hatch ? { hatch: r.hatch } : {}), ...(r.material === 'staal' ? { solid: true } : {}), ...(r.lug ? { lug: r.lug } : {}), loops: r.loops.map(bulged) })),
          ...(type.shape.lines ?? []).map((line) => ({ layer: 'elevation', open: true, loops: [bulged(line)] })),
          // Hollow balls cast into the floor: each is a circle in the section, and a row along the floor.
          ...(type.shape.balls?.centres ?? []).map(([y, z]) => ({ layer: 'elevation', open: true, ball: { y, z, d: type.shape.balls.d, step: type.shape.balls.step }, loops: [Array.from({ length: 49 }, (_, i) => [y + (type.shape.balls.d / 2) * Math.cos((i * Math.PI) / 24), z + (type.shape.balls.d / 2) * Math.sin((i * Math.PI) / 24), 0])] })),
        ],
      };
    },
  },
  // One of the sections that a type carries under a name, turned over `angle` degrees and then moved: a
  // blade, its holder and its carrier are drawn out and repeated each in their own way.
  'typeProfile@1': {
    inputs: { name: 'text' },
    optional: numbers('angle', 'dy', 'dz'),
    run: ({ name, angle = 0, dy = 0, dz = 0 }, id, type) => {
      const loops = type.shape?.profiles?.find((p) => p.name === name)?.loops;
      if (!loops) throw new Error(`Node "${id}": this type has no section "${name}"`);
      const [c, s] = [Math.cos((angle * Math.PI) / 180), Math.sin((angle * Math.PI) / 180)];
      return { profile: loops.map((loop) => loop.map(([y, z]) => [y * c - z * s + dy, y * s + z * c + dz, 0])) };
    },
  },
  // The plates that a type carries, as a folded or punched article has them: each a thickness over an
  // outline with holes, lying (axis z, outline in x and y), upright (axis y, outline in -x and z) or
  // sideways (no axis, outline in y and z), and turned and moved where it slopes.
  'typeParts@1': {
    inputs: { material: 'text' },
    run: ({ material }, id, type) => {
      if (!type.shape?.parts?.length) throw new Error(`Node "${id}": this type has no parts`);
      // Parts of one name are numbered, so that each body has a path of its own in the model.
      const times = new Map();
      const numbered = (name) => { const n = (times.get(name) ?? 0) + 1; times.set(name, n); return type.shape.parts.filter((p) => p.id === name).length > 1 ? `${name}-${n}` : name; };
      return { solids: type.shape.parts.map(({ id: name, axis, from, length, loops, aim, move, material: own }) => {
        if (!(length > 0) || ![undefined, 'y', 'z'].includes(axis)) throw new Error(`Node "${id}": part "${name}" has no size`);
        const [outline, ...holes] = loops.map((loop) => loop.map(([x, y, bulge = 0]) => [x, y, bulge]));
        return { kind: 'extrusion', id: `${id}-${numbered(name)}`, material: own ?? material, x0: from, length, outline, ...(holes.length ? { holes } : {}), views: true, ...(axis === 'z' ? { axis } : axis ? { quarter: true } : {}), ...(aim ? { aim } : {}), ...(move ? { move } : {}) };
      }) };
    },
  },
  // One roof tile, pressed in one piece: its sizes come from the component, the kind of face and lock from its type.
  'pressedTile@1': {
    inputs: { ...numbers('b', 'l', 'cover', 'lath', 't', 'h'), material: 'text' },
    run: ({ b, l, cover, lath, t, h, material }, id, type) => {
      if (!type.shape?.pan) throw new Error(`Node "${id}": this type has no tile`);
      return { solids: pressed(panOf({ b, l, c: cover, lath, t, h }, type.shape.pan), id, material) };
    },
  },
  // Glued laminated timber: `count` lamellas on top of each other, along x.
  'lamellas@1': {
    inputs: { b: 'number', h: 'number', count: 'number', length: 'number', material: 'text' },
    run: ({ b, h, count, length, material }, id) => {
      if (!Number.isInteger(count) || count < 2 || !(length > 0)) throw new Error(`Node "${id}": needs a length and two or more whole lamellas`);
      const t = h / count;
      return { solids: Array.from({ length: count }, (_, i) => ({ kind: 'extrusion', id: `${id}-${i + 1}`, material, x0: 0, length, shade: i % 2, outline: rectangleAt(b, i * t - h / 2, t) })) };
    },
  },
  // Cross-laminated timber: the layers of the type from face to face. Layers
  // that run along show their boards in the section; a layer across is one
  // region there, and its boards, `board` wide, follow each other along the length.
  'crossLayers@1': {
    inputs: { b: 'number', board: 'number', material: 'text' },
    run: ({ b, board, material }, id, type) => {
      const layers = type.shape?.layers;
      if (!layers?.length || !(board > 0) || !(b > 0)) throw new Error(`Node "${id}": needs layers, a width and a board width`);
      const count = Math.max(1, Math.round(b / board));
      let at = -layers.reduce((sum, l) => sum + l.thickness, 0) / 2;
      return {
        profiles: layers.flatMap(({ thickness, along, hatch }) => {
          const base = { layer: 'section', material, hatch };
          const from = at;
          at += thickness;
          if (!along) return [{ ...base, across: board, loops: [rectangleAt(b, from, thickness)] }];
          const w = b / count;
          return Array.from({ length: count }, (_, i) => ({ ...base, shade: i % 2, loops: [rectangleAt(w, from, thickness, (i + 0.5) * w - b / 2)] }));
        }),
      };
    },
  },
  // A section moved to its place in a built-up section; the moved one replaces the original.
  'place@1': {
    inputs: { profile: 'port', dx: 'number', dy: 'number' },
    replaces: 'profile',
    run: ({ profile, dx, dy }) => ({ profile: profile.map((loop) => loop.map(([x, y, bulge]) => [x + dx, y + dy, bulge])) }),
  },
  // The section of a profiled sheet: the middle line that the type carries, with thickness t around it.
  'sheet@1': {
    inputs: { t: 'number' },
    run: ({ t }, id, type) => {
      if (!type.shape?.sheet) throw new Error(`Node "${id}": this type has no sheet`);
      if (!(t > 0)) throw new Error(`Node "${id}": t must be larger than 0`);
      return { profile: [sheetOutline(type.shape.sheet, t).map(([y, z]) => [y, z, 0])] };
    },
  },
  // The section of a sandwich panel of thickness d: an outer and an inner sheet and the core between
  // them. The type holds the outer sheet from the top face, the inner sheet from the bottom face, and
  // for each corner of the core the face it goes with (1 is outer), so that the thickness is free.
  'panel@1': {
    inputs: { d: 'number', outer: 'number', inner: 'number' },
    run: ({ d, outer, inner }, id, type) => {
      const shape = type.shape?.panel;
      if (!shape) throw new Error(`Node "${id}": this type has no panel`);
      const [low, high] = [Math.min(...shape.outer.map((p) => p[1])), Math.max(...shape.inner.map((p) => p[1]))];
      if (!(outer > 0 && inner > 0) || d + low <= high) throw new Error(`Node "${id}": the panel is too thin for its sheets`);
      const skin = (line, t, z0) => [sheetOutline(line, t).map(([y, z]) => [y, z + z0, 0])];
      return { outer: skin(shape.outer, outer, d - outer / 2), inner: skin(shape.inner, inner, inner / 2), core: [turningLeft(shape.core.map(([y, z, top]) => [y, top ? d + z - outer : z + inner, 0]))] };
    },
  },
  // A free section: loops of corners, each corner an x and a y formula. Its middle comes at 0;
  // with `keep` it stays at its own place, so that parts fit each other.
  'outline@1': { inputs: { loops: 'loops' }, optional: { keep: 'flag' }, run: (v) => ({ profile: outline(v.loops, v.keep) }) },
  // A free section of one material, at its own place; several make a layered part. `grain` says whether wood is cut along or across.
  // With `solid` it is black on the drawing, as the lines and areas of a symbol are.
  'region@1': {
    inputs: { loops: 'loops', material: 'text' },
    optional: { grain: 'text', solid: 'flag' },
    run: ({ loops, material, grain, solid }) => ({ profiles: [{ layer: 'section', material, ...(grain ? { grain } : {}), ...(solid ? { solid } : {}), loops: loops.map((loop) => loop.map(([x, y]) => [x, y, 0])) }] }),
  },
  // A section that repeats: `count` times over `step` sideways and `rise` upwards, drawn out along x
  // from x0. Along x it can repeat too, as clips and battens do. With a count of 0 it is not there.
  'row@1': {
    inputs: { profile: 'port', ...numbers('count', 'x0', 'length'), material: 'text' },
    optional: { ...numbers('step', 'rise', 'countX', 'stepX'), grain: 'text', ifc: 'text' },
    replaces: 'profile',
    run: ({ profile, count, x0, length, material, step = 0, rise = 0, countX = 1, stepX = 0, grain, ifc }, id) => {
      if (!(length > 0) || [count, countX].some((n) => !Number.isInteger(n) || n < 0)) throw new Error(`Node "${id}": needs a length and whole counts from 0`);
      const rows = Array.from({ length: countX ? count : 0 }, (_, i) => profile.map((loop) => loop.map(([y, z, bulge]) => [y + i * step, z + i * rise, bulge])));
      return {
        solids: rows.flatMap(([outline, ...holes], i) => Array.from({ length: countX }, (_, k) => ({ kind: 'extrusion', id: `${id}-${i * countX + k + 1}`, material, x0: x0 + k * stepX, length, outline, ...(holes.length ? { holes } : {}), model: true, ...part(ifc) }))),
        profiles: rows.map((loops) => ({ layer: 'section', material, ...(grain ? { grain } : {}), loops })),
      };
    },
  },
  // A section drawn out to a member: along x as a beam lies, or up along z as a column stands.
  'extrude@1': member('x'),
  'extrudeUp@1': member('z'),
  'box@1': {
    inputs: { x0: 'number', x1: 'number', y0: 'number', y1: 'number', z0: 'number', z1: 'number', material: 'text' },
    run: (v, id) => ({ solids: [box(v, id)] }),
  },
  // The side of a straight flight of stairs that rises along y: `count` risers with
  // as many treads, the top one level with the floor. `t` is the thickness of the
  // slab, square to its slope; the nib at the top rests on the landing.
  'flight@1': {
    inputs: numbers('count', 'riser', 'going', 't', 'nibDepth', 'nibHeight'),
    run: ({ count, riser, going, t, nibDepth, nibHeight }, id) => {
      const drop = (t * Math.hypot(riser, going)) / going;
      const [run, rise] = [count * going, count * riser];
      if (!Number.isInteger(count) || count < 2 || !(riser > 0 && going > 0 && t > 0 && nibDepth > 0 && nibHeight > 0)) throw new Error(`Node "${id}": needs two or more whole risers and positive sizes`);
      if (nibHeight >= drop || drop >= rise) throw new Error(`Node "${id}": the slab is too thin for its nib or too thick for its rise`);
      const steps = Array.from({ length: count }, (_, i) => count - 1 - i).flatMap((i) => [[i * going, (i + 1) * riser, 0], [i * going, i * riser, 0]]);
      return { profile: [[[(drop * going) / riser, 0, 0], [run, rise - drop, 0], [run, rise - nibHeight, 0], [run + nibDepth, rise - nibHeight, 0], [run + nibDepth, rise, 0], ...steps]] };
    },
  },
  // A block that tapers evenly from a rectangle b0 x d0 at z0 to b1 x d1 at z1.
  'frustum@1': {
    inputs: { b0: 'number', d0: 'number', b1: 'number', d1: 'number', z0: 'number', z1: 'number', material: 'text' },
    run: ({ material, ...v }, id) => {
      if (!(v.z1 > v.z0) || ![v.b0, v.d0, v.b1, v.d1].every((s) => s > 0)) throw new Error(`Node "${id}": no room left for this part`);
      return { solids: [{ kind: 'frustum', id, material, ...v, views: true }] };
    },
  },
  // A section drawn out along x from x0, as a part that is seen and not cut.
  // With `model` it is for the model only, and regions of the family are its drawing.
  'piece@1': {
    inputs: { profile: 'port', x0: 'number', length: 'number', material: 'text' },
    optional: { ...PLACING, model: 'flag' },
    replaces: 'profile',
    run: ({ profile: [outline, ...holes], x0, length, material, model, ...place }, id) => {
      if (!(length > 0)) throw new Error(`Node "${id}": length must be larger than 0`);
      return { solids: [{ kind: 'extrusion', id, material, x0, length, outline, ...(holes.length ? { holes } : {}), ...(model ? { model } : { views: true }), ...placed(place, id) }] };
    },
  },
  // A smooth body through rings that lie above each other: a toilet, a basin, a bath.
  // Each ring is a loop of four pairs: its height at the back and at the front, its back
  // and front along y, its width and the middle of it along x, and how square its back and
  // its front are (2 is an ellipse, more is squarer). Rings that go down again inside make
  // the bowl. With ends "ring" the last ring joins the first, as in a toilet seat.
  'loft@1': {
    inputs: { rings: 'loops', material: 'text' },
    optional: { ends: 'text' },
    run: ({ rings, material, ends }, id) => {
      if (rings.length < 2 || rings.some((r) => r.length !== 4 || !(r[2][0] > 0) || r[1][0] === r[1][1] || r[3].some((n) => !(n >= 1)))) throw new Error(`Node "${id}": needs two rings or more, each with a size`);
      if (ends !== undefined && ends !== 'ring') throw new Error(`Node "${id}": unknown ends "${ends}"`);
      return { solids: [{ kind: 'loft', id, material, rings, ...(ends ? { closed: true } : {}), views: true }] };
    },
  },
  // A tree from its height, the width of its crown, its trunk and the clear height under the crown.
  // `form` is the shape of the crown, `seed` another tree of the same sizes, `stems` more than one
  // trunk, `whorled` a conifer with whorls of branches and `droop` hanging twigs. Without leaves it is a winter tree.
  'tree@1': {
    inputs: { ...numbers('h', 'd', 'trunk', 'clear'), form: 'text', material: 'text', foliage: 'text' },
    optional: { ...numbers('depth', 'tips', 'density', 'leaf', 'seed', 'stems'), leaves: 'flag', whorled: 'flag', droop: 'flag', dense: 'flag' },
    run: ({ h, d, trunk, clear, form, material, foliage, depth, tips, density, leaf, seed, stems, leaves = true, whorled, droop, dense }, id) => {
      if (!(d > 0 && trunk > 0 && clear >= 0 && h > clear)) throw new Error(`Node "${id}": the crown needs room above the trunk`);
      if (!Object.hasOwn(CROWNS, form)) throw new Error(`Node "${id}": unknown form "${form}"`);
      const made = treeOf({ h, d, trunk, clear, form, depth, tips, leaves: density, leaf, seed, stems, whorled, droop });
      return { solids: [{ kind: 'limbs', id: `${id}-hout`, material, limbs: made.limbs, views: true }, ...(leaves ? [{ kind: 'leaves', id: `${id}-blad`, material: foliage, leaves: made.leaves, ...(dense || whorled ? { dense: true } : {}), ...(form === 'block' ? { square: true } : {}), views: true }] : [])] };
    },
  },
  // A section of corners (distance from the z-axis, height) swept round that axis over an angle, as a kerb in a corner.
  'bend@1': {
    inputs: { section: 'loops', angle: 'number', material: 'text' },
    run: ({ section, angle, material }, id) => {
      if (section.length !== 1 || section[0].some(([r]) => !(r >= 0)) || !(angle > 0 && angle <= 350)) throw new Error(`Node "${id}": needs one section beside the axis and an angle up to 350`);
      return { solids: [{ kind: 'bend', id, material, section: section[0].map(([r, z]) => [r, z]), angle, views: true }] };
    },
  },
  // A natural stone of b by l by h with uneven sides; another `seed` is another stone.
  'boulder@1': {
    inputs: { ...numbers('b', 'l', 'h', 'seed'), material: 'text' },
    run: ({ material, ...rest }, id) => {
      if (![rest.b, rest.l, rest.h].every((v) => v > 0)) throw new Error(`Node "${id}": needs sizes`);
      return { solids: [{ kind: 'boulder', id, material, ...rest, views: true }] };
    },
  },
  // Leaves over the outside of a box, a ball or a mound, b by l by h, that stands on z.
  'foliage@1': {
    inputs: { ...numbers('b', 'l', 'h', 'leaf', 'count'), form: 'text', material: 'text' },
    optional: numbers('z', 'seed', 'wide'),
    run: ({ material, wide, ...rest }, id) => {
      if (![rest.b, rest.l, rest.h, rest.leaf].every((v) => v > 0) || !(rest.count >= 8 && rest.count <= 6000)) throw new Error(`Node "${id}": needs sizes and 8 to 6000 leaves`);
      if (!['box', 'ball', 'mound'].includes(rest.form)) throw new Error(`Node "${id}": unknown form "${rest.form}"`);
      return { solids: [{ kind: 'leaves', id, material, leaves: foliageOf(rest), ...(wide ? { wide } : {}), dense: true, ...(rest.form === 'box' ? { square: true } : {}), views: true }] };
    },
  },
  // A tuft of `count` blades or stems that bend outwards, with `flowers` stems that carry a flower:
  // a spike, a ball, a disc of petals or a plume.
  'tuft@1': {
    inputs: { ...numbers('h', 'd', 'count', 'blade'), material: 'text' },
    optional: { ...numbers('foot', 'bend', 'flowers', 'flower', 'seed', 'z', 'leafy'), kind: 'text', bloom: 'text' },
    run: ({ material, kind = 'ball', bloom = material, ...rest }, id) => {
      if (!(rest.h > 0 && rest.d > 0 && rest.blade > 0) || !Number.isInteger(rest.count) || rest.count < 0) throw new Error(`Node "${id}": needs sizes and a whole number of blades`);
      const { limbs, heads, leaves } = tuftOf(rest);
      const petals = heads.flatMap(([x, y, z, a, f]) => {
        if (kind === 'spike' || kind === 'plume') return Array.from({ length: kind === 'plume' ? 7 : 9 }, (_, k) => [x, y, Math.round(z + (k * f) / 9), a + 137 * k, kind === 'plume' ? 62 : 38, Math.round((kind === 'plume' ? 0.55 : 0.3) * f)]);
        if (kind === 'disc') return Array.from({ length: 7 }, (_, k) => [Math.round(x + 0.28 * f * Math.cos((k * 2 * Math.PI) / 7)), Math.round(y + 0.28 * f * Math.sin((k * 2 * Math.PI) / 7)), z, Math.round((k * 360) / 7), 8, Math.round(0.55 * f)]);
        if (kind !== 'ball') throw new Error(`Node "${id}": unknown flower "${kind}"`);
        return Array.from({ length: 14 }, (_, k) => { const up = (2 * (k + 0.5)) / 14 - 1; const r = 0.38 * f * Math.sqrt(1 - up * up); const t = k * 2.39996; return [Math.round(x + r * Math.cos(t)), Math.round(y + r * Math.sin(t)), Math.round(z + 0.38 * f * up), Math.round((t * 180) / Math.PI) % 360, Math.round(70 * up), Math.round(0.42 * f)]; });
      });
      return { solids: [{ kind: 'limbs', id, material, limbs, blades: rest.count, views: true }, ...(leaves.length ? [{ kind: 'leaves', id: `${id}-blad`, material, leaves, wide: 0.3, views: true }] : []), ...(petals.length ? [{ kind: 'leaves', id: `${id}-bloem`, material: bloom, leaves: petals, loose: petals.length / heads.length, views: true }] : [])] };
    },
  },
  // Upright bars of one section, `count` in a row along x, `step` apart.
  'posts@1': {
    inputs: { profile: 'port', x: 'number', count: 'number', step: 'number', z0: 'number', length: 'number', material: 'text' },
    replaces: 'profile',
    run: ({ profile: [loop, ...holes], x, count, step, z0, length, material }, id) => {
      if (!(length > 0) || !Number.isInteger(count) || count < 1) throw new Error(`Node "${id}": needs a length and a whole count from 1`);
      return { solids: Array.from({ length: count }, (_, i) => {
        const moved = (l) => l.map(([u, v, bulge]) => [u + x + i * step, v, bulge]);
        return { kind: 'extrusion', id: `${id}-${i + 1}`, material, axis: 'z', x0: z0, length, outline: moved(loop), ...(holes.length ? { holes: holes.map(moved) } : {}), views: true };
      }) };
    },
  },
  // A section that goes round a corner of 90 degrees with a mitre, such as a corner element of
  // a retaining wall. The outline has the distance to the outer face, inwards, and the height;
  // the outer faces meet in the origin and each leg is `length` long, measured there.
  'corner@1': {
    inputs: { profile: 'port', length: 'number', material: 'text' },
    replaces: 'profile',
    run: ({ profile: [outline, ...holes], length, material }, id) => {
      if (holes.length) throw new Error(`Node "${id}": a corner takes one outline`);
      if (outline.some(([u]) => u >= length)) throw new Error(`Node "${id}": the legs are too short for this section`);
      return { solids: [{ kind: 'corner', id, material, length, outline, views: true }] };
    },
  },
  // A straight part that stands up from z0, as an element that is seen and not cut.
  // `demolished` names the phase in which it goes, such as a pile head above the
  // cut-off level; a part to be demolished may have no length, and is then not there.
  'standing@1': {
    inputs: { profile: 'port', z0: 'number', length: 'number', material: 'text' },
    optional: { ifc: 'text', demolished: 'text' },
    replaces: 'profile',
    run: ({ profile: [outline, ...holes], z0, length, material, ifc, demolished }, id) => {
      if (demolished !== undefined && length === 0) return { solids: [] };
      if (!(length > 0)) throw new Error(`Node "${id}": length must be larger than 0`);
      return { solids: [{ kind: 'extrusion', id, material, axis: 'z', x0: z0, length, outline, ...(holes.length ? { holes } : {}), views: true, ...(ifc ? part(ifc) : {}), ...(demolished ? { phase: { demolished } } : {}) }] };
    },
  },
  // A half section, as height and radius, turned round the z axis.
  'turnUp@1': {
    inputs: { section: 'loops', material: 'text' },
    optional: { ifc: 'text', ...PLACING },
    run: ({ section, material, ifc, ...place }, id) => {
      if (section.length !== 1 || section[0].length < 3 || section[0].some(([, r]) => r < 0)) throw new Error(`Node "${id}": needs one half section with radii from 0`);
      return { solids: [{ kind: 'turn', id, material, axis: 'z', section: section[0], views: true, ...(ifc ? part(ifc) : {}), ...placed(place, id) }] };
    },
  },
  // Blades that wind up round the z axis from z0: `count` of them, evenly spread, each
  // `turns` long, from radius r0 to r1.
  'blade@1': {
    inputs: { ...numbers('r0', 'r1', 't', 'pitch', 'turns', 'count', 'z0'), material: 'text' },
    run: ({ r0, r1, t, pitch, turns, count, z0, material }, id) => {
      if (!(r0 > 0 && r1 > r0 && t > 0 && turns > 0 && Number.isInteger(count) && count > 0)) throw new Error(`Node "${id}": needs a blade wider than its tube, and a whole count`);
      if (pitch * Math.min(1, turns * count) < t || (turns > 1 / count && pitch / count <= t)) throw new Error(`Node "${id}": the blade runs into itself`);
      return { solids: Array.from({ length: count }, (_, i) => ({ kind: 'sweep', id: count > 1 ? `${id}-${i + 1}` : id, material, section: [[r0, 0], [r1, 0], [r1, t], [r0, t]], pitch, turns, z0, start: i / count, views: true, ...part('IfcPlate') })) };
    },
  },
  // Prestressing strands of seven wires that stand up, evenly along a square or a circle:
  // `width` is the distance between the outer strands, centre to centre.
  'strands@1': {
    inputs: { ...numbers('width', 'count', 'd', 'z0', 'length'), shape: 'text', material: 'text' },
    run: ({ width, count, d, z0, length, shape, material }, id) => {
      const square = shape === 'square';
      if (!['square', 'round'].includes(shape) || !(d > 0 && width > 2 * d && length > 0) || !Number.isInteger(count) || count < 3 || (square && (count < 4 || count % 2))) throw new Error(`Node "${id}": these strands do not fit`);
      const h = width / 2;
      // On a square one strand in each corner, and the others evenly along the sides, two sides first.
      const [across, up] = [Math.ceil((count - 4) / 4), Math.floor((count - 4) / 4)];
      const along = (n) => Array.from({ length: n }, (_, i) => -h + (width * (i + 1)) / (n + 1));
      const places = square
        ? [[-h, -h], [h, -h], [h, h], [-h, h], ...along(across).flatMap((y) => [[-h, y], [h, y]]), ...along(up).flatMap((x) => [[x, -h], [x, h]])]
        : Array.from({ length: count }, (_, i) => [h * Math.cos((2 * Math.PI * i) / count), h * Math.sin((2 * Math.PI * i) / count)]);
      // Six wires round one: the outline runs from one groove between two wires to the next.
      const groove = (d / 3) * Math.cos(Math.PI / 6);
      return { solids: places.map(([x, y], i) => ({
        kind: 'extrusion', id: `${id}-${i + 1}`, material, axis: 'z', x0: z0, length, views: true, ...part('IfcTendon'),
        outline: Array.from({ length: 6 }, (_, k) => [x + groove * Math.cos((k * Math.PI) / 3), y + groove * Math.sin((k * Math.PI) / 3), Math.sqrt(3)]),
      })) };
    },
  },
  // A wire wound round strands or bars from z0 up, square or round; `width` is its inside width.
  'spiral@1': {
    inputs: { ...numbers('width', 'wire', 'pitch', 'z0', 'length'), shape: 'text', material: 'text' },
    // `flat` makes it of flat wire that much wide, as a spring washer is.
    optional: { flat: 'number', ifc: 'text' },
    run: ({ width, wire, pitch, z0, length, shape, material, flat, ifc = 'IfcReinforcingBar' }, id) => {
      if (!['square', 'round'].includes(shape) || !(wire > 0 && width > 2 * wire && pitch > wire && length > wire)) throw new Error(`Node "${id}": this spiral does not fit`);
      const section = flat ? [[width / 2, 0], [width / 2 + flat, 0], [width / 2 + flat, wire], [width / 2, wire]] : Array.from({ length: 8 }, (_, k) => [(width + wire) / 2 + (wire / 2) * Math.cos((k * Math.PI) / 4), (wire / 2) * (1 + Math.sin((k * Math.PI) / 4))]);
      return { solids: [{ kind: 'sweep', id, material, section, pitch, turns: (length - wire) / pitch, z0, ...(shape === 'square' ? { square: true, start: 1 / 8 } : {}), views: true, ...part(ifc) }] };
    },
  },
  // A round cage of reinforcement standing up from z0: bars inside hoops, `d` over the
  // hoops, the hoops at most `step` apart up to `hooped`.
  'cage@1': {
    inputs: { ...numbers('d', 'count', 'bar', 'hoop', 'step', 'z0', 'length', 'hooped'), material: 'text' },
    run: ({ d, count, bar, hoop, step, z0, length, hooped, material }, id) => {
      const r = d / 2 - hoop - bar / 2;
      if (!(Number.isInteger(count) && count > 1 && bar > 0 && hoop > 0 && step > 0 && length > 0 && hooped > hoop && r > bar)) throw new Error(`Node "${id}": the cage does not fit`);
      const more = { material, views: true, ...part('IfcReinforcingBar') };
      const spaces = Math.max(1, Math.ceil((hooped - hoop) / step - 1e-9));
      const round = Array.from({ length: 8 }, (_, k) => [(d - hoop) / 2 + (hoop / 2) * Math.cos((k * Math.PI) / 4), (hoop / 2) * (1 + Math.sin((k * Math.PI) / 4))]);
      return { solids: [
        ...Array.from({ length: count }, (_, i) => {
          const [x, y] = [r * Math.cos((2 * Math.PI * i) / count), r * Math.sin((2 * Math.PI * i) / count)];
          return { kind: 'extrusion', id: `${id}-staaf-${i + 1}`, axis: 'z', x0: z0, length, outline: [[x + bar / 2, y, 1], [x - bar / 2, y, 1]], ...more };
        }),
        ...Array.from({ length: spaces + 1 }, (_, i) => ({ kind: 'sweep', id: `${id}-beugel-${i + 1}`, section: round, pitch: 0, turns: 1, z0: z0 + ((hooped - hoop) * i) / spaces, ...more })),
      ] };
    },
  },
  // A steel plate: a box that is an element of its own.
  'plate@1': {
    inputs: { x0: 'number', x1: 'number', y0: 'number', y1: 'number', z0: 'number', z1: 'number', material: 'text' },
    run: (v, id) => ({ solids: [{ ...box(v, id), part: { ifc: 'IfcPlate' } }] }),
  },
  // A fillet weld along x: a triangle in the corner (y, z) with legs dy and dz,
  // whose signs say to which side the weld lies. The throat follows from the legs.
  'weld@1': {
    inputs: { x0: 'number', x1: 'number', y: 'number', z: 'number', dy: 'number', dz: 'number', material: 'text' },
    run: ({ x0, x1, y, z, dy, dz, material }, id) => {
      if (!(x1 > x0) || !dy || !dz) throw new Error(`Node "${id}": a weld needs a length and two legs`);
      const corners = [[y, z, 0], [y + dy, z, 0], [y, z + dz, 0]];
      const throat = Math.abs(dy * dz) / Math.hypot(dy, dz);
      return {
        solids: [{
          kind: 'extrusion', id, material, x0, length: x1 - x0, outline: dy * dz > 0 ? corners : corners.reverse(),
          part: { ifc: 'IfcFastener', predefinedType: 'WELD', weld: { kind: 'fillet', throat, legs: [Math.abs(dy), Math.abs(dz)], length: x1 - x0 } },
        }],
      };
    },
  },
  // A part turned round the x axis: loops[0] is its half section, each corner a
  // place along x and a radius. A socket, a tube and an anchor with a foot are such parts.
  'turn@1': {
    // `thread` is the nominal diameter of a thread; the faces at that diameter carry it.
    inputs: { section: 'loops', material: 'text' },
    // `sides` is the number of flat sides round it, 6 for a nut; without it the part is round.
    // `across` is the width across the flats of a hexagon that cuts off what sticks out: a nut with a round bore and turned corners.
    optional: { thread: 'number', sides: 'number', across: 'number', ifc: 'text', ...PLACING },
    run: ({ section, material, ifc, thread, sides, across, ...place }, id) => {
      if (across !== undefined && !(across > 0 && sides === undefined)) throw new Error(`Node "${id}": across must be larger than 0, without sides`);
      if (sides !== undefined && !(Number.isInteger(sides) && sides > 2)) throw new Error(`Node "${id}": sides must be a whole number from 3`);
      const corners = section[0].filter((p, i, all) => { const q = all[(i + 1) % all.length]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-6; });
      if (section.length !== 1 || corners.length < 3 || corners.some(([, r]) => r < 0)) throw new Error(`Node "${id}": needs one half section with radii from 0`);
      return { solids: [{ kind: 'turn', id, material, section: corners, ...(thread ? { thread } : {}), ...(sides ? { sides } : {}), ...(across ? { across } : {}), ...part(ifc), ...placed(place, id) }] };
    },
  },
  // A wood or drywall screw along x, the top of its head at 0. `head` is countersunk,
  // bugle, washer, pan, hex or cylinder, `drive` torx, phillips, hexagon or socket with its size,
  // and `blunt` gives the flat end of a bolt; `count` lays more side by side.
  'screw@1': {
    inputs: { ...numbers('d', 'core', 'shank', 'dk', 'k', 'length', 'thread', 'pitch', 'size'), material: 'text', head: 'text', drive: 'text' },
    optional: { ...numbers('count', 'step'), blunt: 'flag' },
    run: ({ material, count = 0, step = 0, ...screw }, id) => {
      const { d, core, shank, dk, k, length, thread, pitch, size, head, drive } = screw;
      if (!['countersunk', 'bugle', 'washer', 'pan', 'hex', 'cylinder'].includes(head) || !['torx', 'phillips', 'hexagon', 'socket'].includes(drive) || (head === 'hex') !== (drive === 'hexagon')) throw new Error(`Node "${id}": unknown head or drive`);
      if (!(core > 0 && core < d && shank > 0 && shank < dk && d < dk && size > 0 && (drive === 'hexagon' ? size <= dk : size < dk) && k > 0 && pitch > 0)) throw new Error(`Node "${id}": the sizes of the screw do not fit each other`);
      if (!(thread > 1.4 * d && thread + k <= length + 1e-6)) throw new Error(`Node "${id}": the thread does not fit the length`);
      if (!Number.isInteger(count) || count < 0) throw new Error(`Node "${id}": count must be a whole number`);
      const section = [[0, 0], [length, 0], [length - (screw.blunt ? 0 : 1.4 * d), d / 2], [length - thread, d / 2], [length - thread, shank / 2], [k, shank / 2], [0, dk / 2]];
      const one = { kind: 'turn', id, material, section, screw, ...part('IfcMechanicalFastener') };
      return { solids: count ? Array.from({ length: count }, (_, i) => ({ ...one, id: `${id}-${i + 1}`, at: [i * step, 0], views: true })) : [one] };
    },
  },
  // The body of a pipe tee: a tube d/di along x from x0 to x1, and a tube db/dbi that leaves it at
  // x = 0 under `angle` degrees and ends at `length` from the axis, open to each other. With `both`
  // a second one leaves it on the other side.
  'tee@1': {
    inputs: { ...numbers('x0', 'x1', 'd', 'di', 'db', 'dbi', 'angle', 'length'), material: 'text' },
    optional: { both: 'flag', ifc: 'text', ...PLACING },
    run: ({ material, both = false, ifc, x0, x1, d, di, db, dbi, angle, length, ...place }, id) => {
      if (!(di > 0 && d > di && dbi > 0 && db > dbi && db <= d + 1e-6 && dbi <= di + 1e-6)) throw new Error(`Node "${id}": the branch does not fit the pipe`);
      if (!(angle > 0 && angle < 180)) throw new Error(`Node "${id}": the angle must lie between 0 and 180 degrees`);
      const [sin, cos] = [Math.sin((angle * Math.PI) / 180), Math.cos((angle * Math.PI) / 180)];
      const reach = (d / 2 + (db / 2) * Math.abs(cos)) / sin;
      const sides = [-1, 1].map((side) => (side * db) / 2 * sin + ((d / 2 + (side * db * cos) / 2) / sin) * cos);
      if (!(length > reach)) throw new Error(`Node "${id}": the branch ends inside the pipe`);
      if (!(x0 < sides[0] - 1e-6 && x1 > sides[1] + 1e-6)) throw new Error(`Node "${id}": the pipe is shorter than the opening for its branch`);
      return { solids: [{ kind: 'tee', id, material, x0, x1, d, di, db: Math.min(d, db), dbi: Math.min(di, dbi), angle, length, ...(both ? { both } : {}), views: true, ...part(ifc), ...placed(place, id) }] };
    },
  },
  // A round bar or tube along a line in the x-z plane, with bends of radius r at
  // its corners, repeated `count` times along y. di is the bore; 0 for a bar.
  'bar@1': {
    inputs: { path: 'loops', d: 'number', di: 'number', r: 'number', y: 'number', count: 'number', step: 'number', material: 'text' },
    optional: { ifc: 'text', ...PLACING },
    run: ({ path, d, di, r, y, count, step, material, ifc, ...place }, id) => {
      if (path.length !== 1 || !(d > di) || di < 0) throw new Error(`Node "${id}": needs one line and a diameter larger than its bore`);
      if (!Number.isInteger(count) || count < 1) throw new Error(`Node "${id}": count must be a whole number from 1`);
      const { points, length } = centreline(path[0], r, id);
      return { solids: Array.from({ length: count }, (_, k) => ({ kind: 'bar', id: count > 1 ? `${id}-${k + 1}` : id, material, points, length, d, di, y: y + k * step, ...part(ifc), ...placed(place, id) })) };
    },
  },
  // A tube along a line like that of a bar, that widens evenly from d/di at its start to dEnd/diEnd.
  'horn@1': {
    inputs: { path: 'loops', d: 'number', di: 'number', dEnd: 'number', diEnd: 'number', r: 'number', material: 'text', ifc: 'text' },
    run: ({ path, r, material, ifc, ...sizes }, id) => {
      if (path.length !== 1 || !(sizes.d > sizes.di) || !(sizes.dEnd > sizes.diEnd) || !(sizes.di > 0) || !(sizes.diEnd > 0)) throw new Error(`Node "${id}": needs one line and a wall at both ends`);
      const { points, length } = centreline(path[0], r, id);
      return { solids: [{ kind: 'bar', id, material, points, length, ...sizes, y: 0, ...part(ifc) }] };
    },
  },
  // A section drawn out along x from x0: a bolt head or a plate that stands across the axis.
  'prism@1': {
    inputs: { profile: 'port', x0: 'number', length: 'number', material: 'text', ifc: 'text' },
    replaces: 'profile',
    run: ({ profile, x0, length, material, ifc }, id) => {
      if (!(length > 0)) throw new Error(`Node "${id}": length must be larger than 0`);
      const [loop, ...holes] = profile;
      return { solids: [{ kind: 'extrusion', id, material, x0, length, outline: loop, ...(holes.length ? { holes } : {}), embedded: true, ...part(ifc) }] };
    },
  },
  // The head of a hexagon bolt, from x0 over k along x: sw across flats, its outer face chamfered.
  'hexHead@1': {
    inputs: { x0: 'number', k: 'number', sw: 'number', material: 'text', ifc: 'text' },
    run: ({ x0, k, sw, material, ifc }, id) => {
      if (!(k > 0) || !(sw > 0)) throw new Error(`Node "${id}": needs a height and a width across flats`);
      const [flat, corner] = [sw / 2, sw / Math.sqrt(3)];
      const corners = [[flat, corner / 2, 0], [0, corner, 0], [-flat, corner / 2, 0], [-flat, -corner / 2, 0], [0, -corner, 0], [flat, -corner / 2, 0]];
      return { solids: [{ kind: 'extrusion', id, material, x0, length: k, outline: corners, embedded: true, hexagon: sw, ...part(ifc) }] };
    },
  },
  // A profile of a frame or curtain wall, along x or up along z, from `from` to `to`.
  // The grid line of the profile lies at `at`, its outline to the side `side` of it.
  // A mitre moves each corner of an end by its distance from the grid line: 1 or -1
  // for 45 degrees; with `fold` both halves do so alike, as a mullion between two
  // mitred corners. `count` repeats it sideways, `runs` in its own direction.
  'strut@1': {
    inputs: { section: 'loops', axis: 'text', side: 'number', at: 'number', from: 'number', to: 'number', material: 'text' },
    optional: { mitreFrom: 'number', mitreTo: 'number', count: 'number', step: 'number', runs: 'number', runStep: 'number', fold: 'flag' },
    run: ({ section, axis, side, at, from, to, material, mitreFrom = 0, mitreTo = 0, count = 1, step = 0, runs = 1, runStep = 0, fold = false }, id) => {
      if (section.length !== 1 || !['x', 'z'].includes(axis) || Math.abs(side) !== 1) throw new Error(`Node "${id}": needs one outline, an axis x or z and a side 1 or -1`);
      if (![count, runs].every((n) => Number.isInteger(n) && n >= 0)) throw new Error(`Node "${id}": count and runs must be whole numbers`);
      const outline = section[0].map(([u, v]) => [u, v, 0]);
      const end = (place, mitre) => outline.map(([u]) => place + mitre * (fold ? Math.abs(u) : u));
      return { solids: Array.from({ length: count * runs }, (_, k) => {
        const [i, j] = [k % count, Math.floor(k / count)];
        const ends = [end(from + j * runStep, mitreFrom), end(to + j * runStep, mitreTo)];
        if (ends[0].some((v, c) => v >= ends[1][c])) throw new Error(`Node "${id}": no room left for this part`);
        return { kind: 'strut', id: count * runs > 1 ? `${id}-${k + 1}` : id, material, outline, axis, side, at: at + i * step, ends, part: { ifc: 'IfcMember' } };
      }) };
    },
  },
  // Socket outlets side by side along y, `step` apart, on a frame whose face lies at x:
  // a round cup with two pins each.
  'outlets@1': {
    inputs: { ...numbers('count', 'step', 'x'), material: 'text', pin: 'text' },
    run: ({ count, step, x, material, pin }, id) => ({ solids: middles(count, step, id).flatMap((y, i) => [
      { kind: 'turn', id: `${id}-${i + 1}`, material, section: [[x, 0], [x + 1, 0], [x + 1, 20], [x + 4, 20], [x + 4, 27], [x, 27]], at: [y, 0], views: true },
      ...[-9.5, 9.5].map((dy, k) => ({ kind: 'turn', id: `${id}-${i + 1}-bus-${k + 1}`, material: pin, section: [[x + 1, 0], [x + 1.5, 0], [x + 1.5, 2.5], [x + 1, 2.5]], at: [y + dy, 0], views: true })),
    ]) }),
  },
  // Rockers of light switches, placed like the socket outlets.
  'rockers@1': {
    inputs: { ...numbers('count', 'step', 'x'), material: 'text' },
    run: ({ count, step, x, material }, id) => ({ solids: middles(count, step, id).map((y, i) => box({ x0: x, x1: x + 5, y0: y - 27, y1: y + 27, z0: -27, z1: 27, material }, `${id}-${i + 1}`)) }),
  },
  // Panes in a grid, `columns` wide and `rows` high; `sight` is how far a frame covers their edges.
  'panes@1': {
    inputs: { x0: 'number', x1: 'number', y0: 'number', y1: 'number', z0: 'number', z1: 'number', columns: 'number', stepX: 'number', rows: 'number', stepZ: 'number', sight: 'number', material: 'text' },
    run: ({ columns, stepX, rows, stepZ, sight, ...pane }, id) => ({ solids: Array.from({ length: columns * rows }, (_, k) => {
      const [dx, dz] = [(k % columns) * stepX, Math.floor(k / columns) * stepZ];
      return { ...box({ ...pane, x0: pane.x0 + dx, x1: pane.x1 + dx, z0: pane.z0 + dz, z1: pane.z1 + dz }, `${id}-${k + 1}`), sight, part: { ifc: 'IfcPlate' } };
    }) }),
  },
  // Straight bars of one size between points in space. Each bar is a loop of three pairs:
  // from and to along x, along y and along z. `sides` gives the flat sides round them, 4 for a square bar.
  'rods@1': {
    inputs: { lines: 'loops', d: 'number', material: 'text' },
    optional: { sides: 'number', ifc: 'text' },
    run: ({ lines, d, material, sides = 8, ifc }, id) => {
      if (!(d > 0) || !Number.isInteger(sides) || sides < 3 || lines.some((l) => l.length !== 3)) throw new Error(`Node "${id}": needs a size and three pairs for each bar`);
      const all = lines.map((l) => [0, 1].map((end) => l.map((pair) => pair[end]))).filter(([a, b]) => Math.hypot(...a.map((v, i) => v - b[i])) > 1e-6);
      return { solids: all.length ? [{ kind: 'rods', id, material, d, sides, lines: all, views: true, ...part(ifc) }] : [] };
    },
  },
  // A lattice along x from 0 to `length` in `bays` bays, for a mast or a boom: four chords round
  // b x h, or with the form "triangle" two below and one above. Its underside lies at z = 0.
  // b1, h1 and z1 are its width, height and underside at the far end.
  'lattice@1': {
    inputs: { ...numbers('length', 'bays', 'b', 'h', 'chord', 'brace'), material: 'text', form: 'text' },
    optional: { ...numbers('b1', 'h1', 'z1', 'sides'), ifc: 'text' },
    run: ({ length, bays, b, h, chord, brace, material, form, b1 = b, h1 = h, z1 = 0, sides = 8, ifc }, id) => {
      if (!(length > 0 && b > 0 && h > 0 && b1 > 0 && h1 > 0 && chord > 0 && brace > 0) || !Number.isInteger(bays) || bays < 1) throw new Error(`Node "${id}": needs positive sizes and a whole number of bays`);
      if (!['square', 'triangle'].includes(form)) throw new Error(`Node "${id}": unknown form "${form}"`);
      const at = (t, y, z) => [t * length, y * (b + t * (b1 - b)), t * z1 + z * (h + t * (h1 - h))];
      const corners = form === 'square' ? [[-0.5, 0], [0.5, 0], [0.5, 1], [-0.5, 1]] : [[-0.5, 0], [0.5, 0], [0, 1]];
      const place = (corner, t) => at(t, ...corners[corner]);
      const bracing = corners.flatMap((_, k) => {
        const next = (k + 1) % corners.length;
        return Array.from({ length: bays }, (_i, i) => [place(i % 2 ? next : k, i / bays), place(i % 2 ? k : next, (i + 1) / bays)])
          .concat(Array.from({ length: bays + 1 }, (_i, i) => [place(k, i / bays), place(next, i / bays)]));
      });
      const rods = (name, lines, d) => ({ kind: 'rods', id: `${id}-${name}`, material, d, sides, lines, views: true, ...part(ifc) });
      return { solids: [rods(1, corners.map((_, k) => [place(k, 0), place(k, 1)]), chord), rods(2, bracing, brace)] };
    },
  },
  // A place for other parts, which take it as their input `pose`: first repeated along x, y and z,
  // then with x lifted towards z over `lean` and turned round z over `swing`, in degrees, and then
  // moved. A pose may stand in another pose, as a boom stands on the turntable of a crane.
  // With a count of 0 its parts are not there. `at` lists other places, each an x and a y.
  'pose@1': {
    inputs: {},
    optional: { ...numbers('lean', 'swing', 'dx', 'dy', 'dz', 'countX', 'stepX', 'countY', 'stepY', 'countZ', 'stepZ'), at: 'loops', pose: 'port' },
    run: ({ lean = 0, swing = 0, dx = 0, dy = 0, dz = 0, countX = 1, stepX = 0, countY = 1, stepY = 0, countZ = 1, stepZ = 0, at, pose = [] }, id) => {
      const counts = [countX, countY, countZ];
      if (counts.some((n) => !Number.isInteger(n) || n < 0)) throw new Error(`Node "${id}": a count must be a whole number`);
      if (!pose || counts.includes(0)) return { pose: null };
      const grid = Array.from({ length: countX * countY * countZ }, (_, i) => [(i % countX) * stepX, (Math.floor(i / countX) % countY) * stepY, Math.floor(i / (countX * countY)) * stepZ]);
      const copies = at ? at[0].flatMap(([x, y]) => grid.map(([gx, gy, gz]) => [x + gx, y + gy, gz])) : grid;
      return { pose: [{ id, ...(lean || swing ? { aim: [lean, swing] } : {}), move: [dx, dy, dz], ...(at || copies.length > 1 ? { copies } : {}) }, ...pose] };
    },
  },
  'divide@1': {
    inputs: { from: 'number', to: 'number', count: 'number', divider: 'number' },
    run: ({ from, to, count, divider }, id) => {
      if (!Number.isInteger(count) || count < 1) throw new Error(`Node "${id}": count must be a whole number from 1`);
      const size = (to - from - (count - 1) * divider) / count;
      if (!(size > 0)) throw new Error(`Node "${id}": no room left for ${count} parts`);
      const start = (i) => from + i * (size + divider);
      return {
        bays: Array.from({ length: count }, (_, i) => [start(i), start(i) + size]),
        dividers: Array.from({ length: count - 1 }, (_, i) => [start(i) + size, start(i + 1)]),
      };
    },
  },
  'boxes@1': {
    inputs: { spans: 'port', y0: 'number', y1: 'number', z0: 'number', z1: 'number', material: 'text' },
    run: ({ spans, ...rest }, id) => ({ solids: spans.map(([x0, x1], i) => box({ ...rest, x0, x1 }, `${id}-${i + 1}`)) }),
  },
};

const plain = ({ number, text, boolean }) => number ?? text ?? boolean;

/** Collect a family and its types from an IFCX document. */
export function readFamily(document) {
  const nodes = document.data ?? [];
  const root = nodes.find((n) => n.attributes?.['openaec::library::family']);
  if (!root) throw new Error('This document holds no library family');
  const attribute = (name) => root.attributes[name];
  return {
    path: root.path,
    identity: attribute('openaec::library::family'),
    names: attribute('openaec::library::names') ?? [],
    descriptions: attribute('openaec::library::descriptions') ?? [],
    classification: attribute('openaec::library::classification') ?? [],
    provenance: attribute('openaec::library::provenance'),
    period: attribute('openaec::library::period'),
    loadChart: attribute('openaec::library::loadChart'),
    motion: attribute('openaec::library::motion'),
    composition: attribute('openaec::library::composition'),
    appearance: attribute('openaec::library::appearance') ?? [],
    parameters: attribute('openaec::parametric::parameters') ?? [],
    formulas: attribute('openaec::parametric::formulas') ?? [],
    constraints: attribute('openaec::parametric::constraints') ?? [],
    graph: attribute('openaec::nodes') ?? { version: PARAMETRIC_VERSION, nodes: [] },
    types: nodes.filter((n) => n.attributes?.['openaec::library::type']).map((n) => {
      const type = n.attributes['openaec::library::type'];
      return {
        path: n.path,
        id: type.id,
        shape: n.attributes['openaec::library::shape'],
        links: n.attributes['openaec::links'] ?? [],
        product: n.attributes['openaec::library::product'],
        appearance: n.attributes['openaec::library::appearance'] ?? [],
        classification: n.attributes['openaec::library::classification'] ?? [],
        packages: nodes.filter((p) => p.attributes?.['openaec::library::package'] && p.path.startsWith(`${n.path}/packages/`)).map((p) => ({ path: p.path, name: p.attributes['openaec::label'], ...p.attributes['openaec::library::package'] })),
        status: type.status,
        name: n.attributes['openaec::label'],
        aliases: type.aliases ?? [],
        values: Object.fromEntries(type.values.map((v) => [v.parameter, plain(v)])),
      };
    }),
  };
}

function checkValue(parameter, value) {
  const { name, kind, minimum, maximum, unit = '' } = parameter;
  // The extra fields let a page explain the problem in its own language.
  const fail = (message, rule = 'kind', limit) => {
    throw Object.assign(new Error(`${name}: ${message}`), { parameter: name, rule, limit, value });
  };
  if (kind === 'boolean') return typeof value === 'boolean' ? value : fail('must be yes or no');
  if (kind === 'choice') return parameter.choices?.includes(value) ? value : fail('is not one of the choices');
  if (typeof value !== 'number' || !Number.isFinite(value)) return fail('must be a number');
  if (kind === 'integer' && !Number.isInteger(value)) return fail('must be a whole number', 'integer');
  const shown = Number(value.toFixed(2));
  if (minimum !== undefined && value < minimum) return fail(`${shown} is below the minimum of ${minimum} ${unit}`.trim(), 'minimum', minimum);
  if (maximum !== undefined && value > maximum) return fail(`${shown} is above the maximum of ${maximum} ${unit}`.trim(), 'maximum', maximum);
  return value;
}

function resolveValues(family, type, overrides) {
  const parameters = new Map(family.parameters.map((p) => [p.name, p]));
  const formulas = new Map(family.formulas.map((f) => [f.parameter, f.expression]));
  const given = [...Object.keys(type.values), ...Object.keys(overrides)];
  for (const name of [...given, ...formulas.keys()]) {
    if (!parameters.has(name)) throw new Error(`Unknown parameter "${name}"`);
  }
  for (const name of given) {
    if (formulas.has(name)) throw new Error(`"${name}" follows from a formula and cannot be set`);
  }
  for (const name of Object.keys(overrides)) {
    if (parameters.get(name).role === 'fixed') throw new Error(`"${name}" is fixed by the type and cannot be set`);
  }
  const values = {};
  const busy = [];
  const valueOf = (name) => {
    if (own(values, name)) return values[name];
    const parameter = parameters.get(name);
    if (!parameter) return undefined;
    if (busy.includes(name)) {
      throw new Error(`Formulas depend on each other: ${[...busy.slice(busy.indexOf(name)), name].join(' → ')}`);
    }
    busy.push(name);
    let value;
    if (formulas.has(name)) value = evaluate(formulas.get(name), valueOf);
    else if (own(overrides, name)) value = overrides[name];
    else if (own(type.values, name)) value = type.values[name];
    else value = parameter.default && plain(parameter.default);
    if (value === undefined) throw new Error(`${name}: has no value`);
    busy.pop();
    values[name] = checkValue(parameter, value);
    return values[name];
  };
  for (const name of parameters.keys()) valueOf(name);
  return values;
}

/**
 * How far one parameter can go from where it stands, with the others left alone: the hook of a crane
 * cannot run past a jib that is shorter than the longest. `values` are those of a resolved size.
 */
export function rangeOf(family, typePath, values, name) {
  const type = family.types.find((t) => t.path === typePath);
  const derived = new Set(family.formulas.map((f) => f.parameter));
  const given = Object.fromEntries(family.parameters.filter((p) => p.role !== 'fixed' && !derived.has(p.name) && own(values, p.name)).map((p) => [p.name, values[p.name]]));
  const { minimum, maximum, kind } = family.parameters.find((p) => p.name === name);
  const holds = (value) => { try { resolveValues(family, type, { ...given, [name]: value }); return true; } catch { return false; } };
  return [minimum, maximum].map((end) => {
    if (holds(end)) return end;
    let [good, bad] = [values[name], end];
    while (Math.abs(bad - good) > (kind === 'integer' ? 1 : (maximum - minimum) / 4000)) {
      const middle = kind === 'integer' ? Math.trunc((good + bad) / 2) : (good + bad) / 2;
      if (kind === 'integer' && middle === good) break;
      if (holds(middle)) good = middle; else bad = middle;
    }
    return good;
  });
}

function applyConstraints(family, values) {
  const planes = {};
  const hidden = new Set();
  let drawn = true;
  const nodeIds = new Set(family.graph.nodes.map((n) => n.id));
  const look = (name) => {
    if (own(planes, name)) return planes[name];
    return own(values, name) ? values[name] : undefined;
  };
  for (const c of family.constraints) {
    const fail = (message) => { throw new Error(`Constraint "${c.id}": ${message}`); };
    if (c.kind === 'visible') {
      if (!nodeIds.has(c.node)) fail(`unknown node "${c.node}"`);
      const shown = evaluate(c.when, look);
      if (typeof shown !== 'boolean') fail('needs a condition');
      if (!shown) hidden.add(c.node);
    } else if (c.kind === 'drawn') {
      // Whether the part shows on a drawing; it keeps its model and its weight.
      drawn = evaluate(c.when, look);
      if (typeof drawn !== 'boolean') fail('needs a condition');
    } else if (c.kind === 'offset' || c.kind === 'align') {
      if (look(c.plane) !== undefined) fail(`"${c.plane}" is already fixed`);
      const base = c.from === undefined ? 0 : planes[c.from];
      if (base === undefined) fail(`unknown plane "${c.from}"`);
      planes[c.plane] = c.kind === 'align' ? base : base + evaluate(c.distance, look);
    } else fail(`unknown kind "${c.kind}"`);
  }
  return { planes, hidden, look, drawn };
}

function runNodes(family, hidden, look, type) {
  const outputs = new Map();
  const solids = [];
  const profiles = [];
  const replaced = new Set();
  for (const node of family.graph.nodes) {
    const fail = (message) => { throw new Error(`Node "${node.id}": ${message}`); };
    const definition = own(NODE_TYPES, node.type) ? NODE_TYPES[node.type] : fail(`unknown type "${node.type}"`);
    if (outputs.has(node.id)) fail('occurs twice');
    const given = new Map(node.inputs.map((i) => [i.name, i]));
    for (const name of given.keys()) if (name !== 'pose' && !own(definition.inputs, name) && !own(definition.optional ?? {}, name)) fail(`unknown input "${name}"`);
    const input = {};
    let skip = hidden.has(node.id);
    const optional = { ...definition.optional, pose: 'port' };
    const wanted = [...Object.entries(definition.inputs), ...Object.entries(optional).filter(([name]) => given.has(name))];
    for (const [name, kind] of wanted) {
      const source = given.get(name) ?? fail(`input "${name}" is missing`);
      if (skip) continue;
      if (kind === 'port') {
        const [from, port] = String(source.from).split('.');
        if (!outputs.has(from)) fail(`"${from}" must come first`);
        if (definition.replaces === name) replaced.add(from);
        const result = outputs.get(from);
        if (result === null) { skip = true; continue; }
        if (!own(result, port)) fail(`"${from}" has no output "${port}"`);
        input[name] = result[port];
      } else if (kind === 'loops') {
        if (!Array.isArray(source.loops) || !source.loops.length) fail(`input "${name}" needs loops`);
        input[name] = source.loops.map((loop) => loop.map(({ x, y }) => [x, y].map((expression) => {
          const value = evaluate(expression, look);
          return typeof value === 'number' ? value : fail(`input "${name}" needs numbers`);
        })));
      } else if (kind === 'text') {
        input[name] = source.expression === undefined ? source.text : evaluate(source.expression, look);
        if (typeof input[name] !== 'string') fail(`input "${name}" needs text`);
      } else if (kind === 'flag') {
        input[name] = evaluate(source.expression, look);
        if (typeof input[name] !== 'boolean') fail(`input "${name}" needs yes or no`);
      } else {
        input[name] = evaluate(source.expression, look);
        if (typeof input[name] !== 'number') fail(`input "${name}" needs a number`);
      }
    }
    const { pose, ...plainly } = input;
    let result = skip ? null : definition.run(own(definition.optional ?? {}, 'pose') ? input : plainly, node.id, type);
    if (result?.solids && pose !== undefined) result = { ...result, solids: pose ? result.solids.map((s) => ({ ...s, pose, views: true })) : [] };
    outputs.set(node.id, result);
    if (result?.solids) solids.push(...result.solids);
    if (result?.profile) profiles.push({ id: node.id, loops: result.profile, area: areaOf(result.profile) });
    for (const [i, p] of (result?.profiles ?? []).entries()) profiles.push({ id: `${node.id}-${i + 1}`, ...p, area: p.open ? 0 : areaOf(p.loops) });
  }
  return { solids, profiles: profiles.filter((p) => !replaced.has(p.id)) };
}

/** Work out one type, optionally with other values. */
export function resolve(family, typePath, overrides = {}) {
  if (family.graph.version !== PARAMETRIC_VERSION) throw new Error(`Unknown node schema version ${family.graph.version}`);
  const type = family.types.find((t) => t.path === typePath);
  if (!type) throw new Error(`Unknown type ${typePath}`);
  const values = resolveValues(family, type, overrides);
  const { planes, hidden, look, drawn } = applyConstraints(family, values);
  const made = runNodes(family, hidden, look, type);
  const finish = new Map([...(family.appearance ?? []), ...(type.appearance ?? [])].map(({ part, ...rest }) => [part, rest]));
  // The colour of a part, by its own name or by that of the node it comes from; a type goes before the family.
  const finished = (s) => { const own = finish.get(s.id) ?? finish.get(s.id.replace(/-\d+$/, '')); return own ? { ...s, finish: own } : s; };
  return { type, values, planes, drawn, ...made, ...(finish.size ? { solids: made.solids.map(finished) } : {}) };
}
