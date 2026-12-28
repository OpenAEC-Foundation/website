// What moves in a component: a crane that slews, a door that opens, a car in a lift.
// The attribute openaec::library::motion names the joints. Each joint belongs to a parameter of the
// component, so there is one description: whoever sets the parameter gets the shape in that position.
// A joint that also names a pose moves everything that stands in that pose as one stiff body. Such a
// joint leaves with the model, in the terms of UsdPhysics (a revolute or a prismatic joint).
import { STILL, stacked, meshOf, standsOf } from './geometry.js';
import { rangeOf, resolve } from './engine.js';

const AXES = ['X', 'Y', 'Z'];
const near = (a, b, by = 1e-6) => Math.abs(a - b) <= by;

/** The joints that a reader can move: one for each parameter, with its limits. */
export function handlesOf(family) {
  const seen = new Set();
  return (family.motion?.joints ?? []).flatMap((joint) => {
    if (seen.has(joint.parameter)) return [];
    seen.add(joint.parameter);
    const parameter = family.parameters.find((p) => p.name === joint.parameter);
    return [{ joint, parameter, minimum: parameter.minimum, maximum: parameter.maximum }];
  });
}

/**
 * The bodies of a model as a tree, and the parts with the body they belong to. A body is a pose; its
 * place is that in its parent. Places that repeat stay in the shape of a part.
 */
export function bodiesOf(solids) {
  const bodies = new Map();
  const parts = solids.map((solid) => {
    const { pose = [], ...one } = solid;
    const last = pose.findLastIndex((step) => step.copies) + 1;
    const chain = pose.slice(last);
    chain.forEach((step, i) => {
      if (bodies.has(step.id)) return;
      const { places: [place] } = standsOf({ pose: [step] });
      bodies.set(step.id, { id: step.id, parent: chain[i + 1]?.id ?? null, place });
    });
    return { solid, shape: last ? { ...one, pose: pose.slice(0, last) } : one, body: chain[0]?.id ?? null };
  });
  // A body after the one it stands in.
  const depth = (id) => (id === null ? 0 : 1 + depth(bodies.get(id).parent));
  return { bodies: [...bodies.values()].sort((a, b) => depth(a.id) - depth(b.id)), parts };
}

/** The place of a body in the model. */
export function placeIn(bodies, id) {
  const body = bodies.find((b) => b.id === id);
  return body ? stacked(body.place, placeIn(bodies, body.parent)) : STILL;
}

/** Where a body stands on its joint: an angle in degrees round the axis, or a way along it in mm. */
function positionOf(place, kind, axis) {
  if (kind === 'slide') return place[9 + AXES.indexOf(axis)];
  return ((axis === 'Z' ? Math.atan2(place[1], place[0]) : Math.atan2(-place[2], place[0])) * 180) / Math.PI;
}

/** The joints of a size in the position that `values` gives, with their limits, for in a model. */
export function jointsOf(family, typePath, values = {}) {
  const made = new Map();
  const set = (more) => {
    const key = JSON.stringify(more);
    if (!made.has(key)) made.set(key, bodiesOf(resolve(family, typePath, { ...values, ...more }).solids).bodies);
    return made.get(key);
  };
  const { solids, values: all } = resolve(family, typePath, values);
  const now = bodiesOf(solids).bodies;
  return (family.motion?.joints ?? []).filter((j) => j.pose && now.some((b) => b.id === j.pose)).map((joint) => {
    const [minimum, maximum] = rangeOf(family, typePath, all, joint.parameter);
    const placeOf = (bodies) => bodies.find((b) => b.id === joint.pose).place;
    const [low, high] = [minimum, maximum].map((v) => placeOf(set({ [joint.parameter]: v, ...(joint.needs ? { [joint.needs]: true } : {}) })));
    const own = now.find((b) => b.id === joint.pose);
    let ends = [low, high].map((p) => positionOf(p, joint.kind, joint.axis));
    let position = positionOf(own.place, joint.kind, joint.axis);
    const from = own.place.slice(9);
    if (joint.kind === 'slide') {
      // The way is measured from where the parameter is smallest.
      from[AXES.indexOf(joint.axis)] = ends[0];
      position -= ends[0];
      ends = [0, ends[1] - ends[0]];
    } else if (near(maximum - minimum, 360)) ends = [-180, 180];
    return { ...joint, parent: own.parent, from, position, lower: Math.min(...ends), upper: Math.max(...ends), turned: ends[1] < ends[0] };
  });
}

/** What is wrong with the description of the motion of a component; an empty list when it is right. */
export function motionProblems(family) {
  const { joints = [], links = [] } = family.motion ?? {};
  const problems = [];
  const nodes = new Map(family.graph.nodes.map((n) => [n.id, n]));
  const ids = new Set();
  for (const joint of joints) {
    const say = (text) => problems.push(`motion "${joint.id}": ${text}`);
    if (ids.has(joint.id)) say('occurs twice');
    ids.add(joint.id);
    const parameter = family.parameters.find((p) => p.name === joint.parameter);
    if (!parameter) { say(`unknown parameter "${joint.parameter}"`); continue; }
    if (parameter.role !== 'instance' || !Number.isFinite(parameter.minimum) || !Number.isFinite(parameter.maximum)) say(`"${joint.parameter}" needs a minimum and a maximum that a reader can set`);
    if (!['rotate', 'slide'].includes(joint.kind)) say(`unknown kind "${joint.kind}"`);
    if (joint.needs && family.parameters.find((p) => p.name === joint.needs)?.kind !== 'boolean') say(`"${joint.needs}" is not a yes or no`);
    if (joint.pose) {
      if (nodes.get(joint.pose)?.type !== 'pose@1') say(`"${joint.pose}" is not a pose`);
      if (!(joint.kind === 'slide' ? AXES : ['Y', 'Z']).includes(joint.axis)) say('needs an axis');
    }
  }
  for (const link of links) {
    for (const end of [link.from, link.to]) if (end.pose && nodes.get(end.pose)?.type !== 'pose@1') problems.push(`motion "${link.id}": "${end.pose}" is not a pose`);
    for (const part of link.parts) if (!nodes.has(part)) problems.push(`motion "${link.id}": unknown part "${part}"`);
  }
  return problems;
}

/** The bodies of a component with one parameter from its smallest to its largest, in `steps` steps. */
export function positionsOf(family, typePath, parameter, values = {}, steps = 4) {
  const [minimum, maximum] = rangeOf(family, typePath, resolve(family, typePath, values).values, parameter);
  return Array.from({ length: steps + 1 }, (_, i) => bodiesOf(resolve(family, typePath, { ...values, [parameter]: minimum + ((maximum - minimum) * i) / steps }).solids));
}

/**
 * Whether a body really moves as its joint says when the parameter changes: only round or along its own
 * axis, and with parts that keep their shape. `values` puts the component in a position where it can move.
 */
export function movesAsSaid(family, typePath, joint, values = {}, steps = 4, at = positionsOf(family, typePath, joint.parameter, values, steps)) {
  const places = at.map(({ bodies }) => bodies.find((b) => b.id === joint.pose)?.place);
  if (places.some((p) => !p)) return `"${joint.pose}" holds nothing`;
  const positions = places.map((p) => positionOf(p, joint.kind, joint.axis));
  if (positions.every((p) => near(p, positions[0]))) return 'does not move';
  const k = AXES.indexOf(joint.axis);
  for (const p of places) {
    if (joint.kind === 'slide') {
      if (p.some((v, i) => i !== 9 + k && !near(v, places[0][i], 1e-4))) return 'moves in another way than along its axis';
    } else if (p.slice(9).some((v, i) => !near(v, places[0][9 + i], 1e-4)) || !near(Math.abs(p[4 * k]), 1)) return 'moves in another way than round its axis';
  }
  const shapes = at.map(({ parts }) => JSON.stringify(parts.filter((p) => p.body === joint.pose).map((p) => p.shape)));
  return shapes.every((s) => s === shapes[0]) ? null : 'has parts that change their shape';
}

/** The mesh of a part in its own body. */
export const bodyMesh = (part, fine) => meshOf(part.shape, fine);

const tidy = (value, digits) => Number(value.toFixed(digits)) + 0;
const metres = (value) => tidy(value / 1000, 7);
/** A place as the matrix of a USD transform: rows of four, the way it moves in the last one, in metres. */
const transformOf = (m) => ({ transform: [0, 3, 6].map((i) => [...m.slice(i, i + 3).map((v) => tidy(v, 9)), 0]).concat([[...m.slice(9).map(metres), 1]]) });
const still = (m) => m.every((v, i) => near(v, STILL[i], 1e-9));

/**
 * A model that moves as a tree of IFCX nodes: each body holds its parts and the bodies on it, and has its
 * place in the one before it. A shape that occurs more often is there once. Then the joints between the
 * bodies, and what stretches between two of them. Lengths are in metres and angles in degrees.
 * `about(solid)` gives the attributes of a part.
 */
export function bodyNodes(root, solids, { joints = [], links = [] }, about) {
  const { bodies, parts } = bodiesOf(solids);
  const pathOf = (id) => (id === null ? root : `${root}/body-${id}`);
  const children = new Map([[null, {}], ...bodies.map((b) => [b.id, {}])]);
  const nodes = [];
  for (const b of bodies) children.get(b.parent)[`body-${b.id}`] = pathOf(b.id);
  for (const { solid, shape, body } of parts) {
    const { shape: one, places } = standsOf(shape);
    const { points, faces } = meshOf(one);
    if (!faces.length) continue;
    const mesh = { 'usd::usdgeom::mesh': { faceVertexIndices: faces.flat(), points: points.map((p) => p.map(metres)) } };
    const path = `${root}/${solid.id}`;
    if (places.length === 1) {
      nodes.push({ path, attributes: { ...about(solid), ...(still(places[0]) ? {} : { 'usd::xformop': transformOf(places[0]) }), ...mesh } });
      children.get(body)[solid.id] = path;
    } else {
      nodes.push({ path: `${path}/shape`, attributes: { ...about(solid), ...mesh } });
      places.forEach((place, i) => {
        nodes.push({ path: `${path}/${i + 1}`, children: { shape: `${path}/shape` }, attributes: { 'usd::xformop': transformOf(place) } });
        children.get(body)[`${solid.id}-at-${i + 1}`] = `${path}/${i + 1}`;
      });
    }
  }
  const there = new Set(bodies.map((b) => b.id));
  const shown = new Set(parts.map((p) => p.solid.id));
  const joined = joints.map(({ id, kind, axis, pose, parent, from, position, lower, upper, parameter, needs }) => {
    const size = kind === 'slide' ? metres : (v) => tidy(v, 4);
    return { path: `${root}/joint-${id}`, attributes: { 'openaec::library::joint': { id, type: kind === 'slide' ? 'PhysicsPrismaticJoint' : 'PhysicsRevoluteJoint', axis, body0: pathOf(parent), body1: pathOf(pose), localPos0: from.map(metres), localPos1: [0, 0, 0], lowerLimit: size(lower), upperLimit: size(upper), position: size(position), parameter, ...(needs ? { needs } : {}) } } };
  });
  const stretched = links.filter((l) => [l.from, l.to].every((e) => !e.pose || there.has(e.pose))).map(({ id, kind, from, to, parts: names }) => ({
    path: `${root}/link-${id}`,
    attributes: { 'openaec::library::link': { id, kind, body0: pathOf(from.pose ?? null), body1: pathOf(to.pose ?? null), localPos0: from.at.map(metres), localPos1: to.at.map(metres), parts: [...shown].filter((s) => names.some((n) => s === n || s.startsWith(`${n}-`))).map((s) => `${root}/${s}`) } },
  }));
  for (const [key, all] of [['joint', joined], ['link', stretched]]) for (const n of all) children.get(null)[`${key}-${n.path.split(`/${key}-`).at(-1)}`] = n.path;
  return {
    children: children.get(null),
    nodes: [...bodies.map((b) => ({ path: pathOf(b.id), children: children.get(b.id), attributes: still(b.place) ? {} : { 'usd::xformop': transformOf(b.place) } })), ...nodes, ...joined, ...stretched],
  };
}

/** The joints and links of a size, for bodyNodes(); null for a component that stands still. */
export const motionOf = (family, typePath, values) => (family.motion ? { joints: jointsOf(family, typePath, values), links: family.motion.links ?? [] } : null);
