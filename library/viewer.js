// Small WebGL viewer: drag or use the arrow keys to turn the model, scroll, pinch
// or use + and - to zoom, and drag with Shift to move it.
import { DEMOLISHED, shownMeshes } from './core/geometry.js';
import { KINDS, SURFACE, grainOf, looseBrick, surfaceOf } from './surface.js';

const VERTEX = `attribute vec3 position; attribute vec3 normal; uniform vec2 turn; uniform vec4 view; uniform vec2 shift; uniform float lift; varying vec3 facing; varying vec3 place; varying vec3 own;
vec3 rotate(vec3 p) {
  float a = turn.x, b = turn.y;
  vec3 q = vec3(cos(a) * p.x - sin(a) * p.y, sin(a) * p.x + cos(a) * p.y, p.z);
  return vec3(q.x, cos(b) * q.z - sin(b) * q.y, -sin(b) * q.z - cos(b) * q.y);
}
void main() {
  vec3 p = rotate(position);
  place = position;
  facing = rotate(normal);
  own = normal;
  gl_Position = vec4(p.x * view.x + shift.x, p.y * view.y + shift.y, -p.z * view.z - lift, 1.0);
}`;
// Light per pixel: a main light, a softer one from the other side, light from above and a small shine.
const FRAGMENT = `#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
uniform vec4 colour; uniform float flat_; uniform vec3 low; uniform vec3 high; varying vec3 facing; varying vec3 place; varying vec3 own;
uniform vec4 look; uniform float pixel;
${SURFACE}
void main() {
  // What lies outside the section box is cut away.
  if (any(lessThan(place, low)) || any(greaterThan(place, high))) discard;
  if (flat_ > 0.5) { gl_FragColor = vec4(colour.rgb * colour.a, colour.a); return; }
  vec3 n = normalize(facing);
  vec3 key = normalize(vec3(-0.35, 0.65, 0.7));
  float light = 0.56 + 0.5 * max(0.0, dot(n, key)) + 0.12 * max(0.0, dot(n, normalize(vec3(0.8, -0.1, 0.5)))) + 0.1 * n.y;
  float shine = 0.16 * pow(max(0.0, dot(n, normalize(key + vec3(0.0, 0.0, 1.0)))), 32.0);
  vec3 base = surface(look.x, colour.rgb, place, normalize(own), look.z, pixel, look.w);
  // Metal mirrors the room a little; the reflection is worked out in the view, where y is up.
  vec3 mirror = reflect(vec3(0.0, 0.0, -1.0), n);
  float metal = look.x > 0.5 && look.x < 1.5 ? 1.0 : 0.0;
  vec3 result = base * light * (1.0 - 0.3 * metal * look.y) + base * room(vec3(mirror.x, -mirror.z, mirror.y)) * 0.32 * metal * look.y + shine * (0.5 + look.y);
  gl_FragColor = vec4(min(vec3(1.0), result) * colour.a, colour.a);
}`;
// Round parts are divided this much finer on screen than in the files.
const FINE = 3;
// Faces that meet at a smaller angle than this belong to one round surface.
const CREASE = Math.cos((32 * Math.PI) / 180);

/** Triangles with smooth normals over round surfaces, and the sharp edges between surfaces. */
export function shaded({ points, faces }, middle) {
  const at = points.map((p) => p.map((v, k) => v - middle[k]));
  // Points in the same place are one corner, also where a part is built from several rings.
  const keys = new Map();
  const corner = points.map((p) => { const key = p.map((v) => Math.round(v * 1e4)).join(); if (!keys.has(key)) keys.set(key, keys.size); return keys.get(key); });
  const flat = [];
  const round = new Map();
  for (const face of faces) {
    const [a, b, c] = face.map((i) => at[i]);
    const [u, v] = [b.map((n, i) => n - a[i]), c.map((n, i) => n - a[i])];
    const cross = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    const length = Math.hypot(...cross);
    if (length < 1e-9) continue;
    const item = { face, cross, normal: cross.map((n) => n / length) };
    flat.push(item);
    for (const i of face) round.set(corner[i], [...(round.get(corner[i]) ?? []), item]);
  }
  const dot = (p, q) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
  const triangles = [];
  const sides = new Map();
  for (const { face, normal } of flat) {
    face.forEach((i, k) => {
      const sum = [0, 0, 0];
      for (const other of round.get(corner[i])) if (dot(other.normal, normal) > CREASE) other.cross.forEach((v, n) => { sum[n] += v; });
      const length = Math.hypot(...sum) || 1;
      triangles.push(...at[i], ...sum.map((v) => v / length));
      const j = face[(k + 1) % 3];
      const key = [corner[i], corner[j]].sort((p, q) => p - q).join();
      const side = sides.get(key);
      if (side) side.normals.push(normal); else sides.set(key, { ends: [at[i], at[j]], normals: [normal] });
    });
  }
  const edges = [];
  for (const { ends, normals } of sides.values()) if (normals.length < 2 || normals.some((n) => dot(n, normals[0]) <= CREASE)) for (const end of ends) edges.push(...end, 0, 0, 1);
  return { triangles, edges };
}

/** The light on a crown falls as on one round mass: every leaf leans towards the outside of the crown. */
function softened(triangles, points, middle) {
  const ends = [0, 1, 2].map((k) => points.reduce(([lo, hi], p) => [Math.min(lo, p[k]), Math.max(hi, p[k])], [Infinity, -Infinity]));
  const [mid, half] = [ends.map(([lo, hi], k) => (lo + hi) / 2 - middle[k]), ends.map(([lo, hi]) => (hi - lo) / 2 || 1)];
  for (let i = 0; i < triangles.length; i += 6) {
    const out = [0, 1, 2].map((k) => (triangles[i + k] - mid[k]) / half[k]);
    const size = Math.hypot(...out) || 1;
    const mixed = out.map((v, k) => 0.72 * (v / size) + 0.4 * triangles[i + 3 + k] + (k === 2 ? 0.18 : 0));
    const length = Math.hypot(...mixed) || 1;
    for (let k = 0; k < 3; k += 1) triangles[i + 3 + k] = mixed[k] / length;
  }
}

const start = { turn: [-0.65, -0.38] };

/** `size` is for a canvas that is not on the page, such as the one that makes the pictures. */
export function viewer(canvas, size = [0, 0], from = start.turn) {
  const gl = canvas.getContext('webgl', { antialias: true, stencil: true });
  if (!gl) return null;
  const program = gl.createProgram();
  for (const [type, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    gl.attachShader(program, shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return null;
  gl.useProgram(program);
  gl.enable(gl.DEPTH_TEST);
  gl.enable(gl.CULL_FACE);
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  // One buffer for the model, one for the faces and lines where the section box cuts it.
  const [whole, cutting] = [gl.createBuffer(), gl.createBuffer()];
  const attach = (buffer) => {
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    for (const [name, offset] of [['position', 0], ['normal', 12]]) {
      const at = gl.getAttribLocation(program, name);
      gl.enableVertexAttribArray(at);
      gl.vertexAttribPointer(at, 3, gl.FLOAT, false, 24, offset);
    }
  };
  attach(whole);
  const uniform = (name) => gl.getUniformLocation(program, name);
  const [turnAt, viewAt, colourAt, shiftAt, flatAt, liftAt, lowAt, highAt] = ['turn', 'view', 'colour', 'shift', 'flat_', 'lift', 'low', 'high'].map(uniform);
  const [lookAt, pixelAt] = ['look', 'pixel'].map(uniform);

  const FAR = 1e9;
  const open = () => [[-FAR, -FAR, -FAR], [FAR, FAR, FAR]];
  const clip = ([low, high]) => { gl.uniform3fv(lowAt, low); gl.uniform3fv(highAt, high); };
  let model = new Float32Array();
  // The size of the model from its middle, the section box as parts of that size, and the planes that cut.
  let reach = [0, 0, 0];
  let box = null;
  let limits = open();
  let planes = [];

  /** Works out where the planes of the section box cut the model. */
  function cut() {
    limits = open();
    planes = [];
    if (!box) return;
    const data = [];
    box.forEach(([from, to], axis) => [from, to].forEach((part, end) => {
      if (end ? part >= 1 : part <= 0) return;
      const at = (2 * part - 1) * reach[axis];
      limits[end][axis] = at;
      const [u, v] = [(axis + 1) % 3, (axis + 2) % 3];
      const normal = [0, 0, 0];
      normal[axis] = end ? 1 : -1;
      const face = data.length / 6;
      for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) {
        const p = [0, 0, 0];
        p[axis] = at;
        p[u] = a * reach[u];
        p[v] = b * reach[v];
        data.push(...p, ...normal);
      }
      // The outline of the cut: where the triangles of the model go through the plane.
      const start = data.length / 6;
      for (const { first, count } of groups) {
        for (let i = first * 6; i < (first + count) * 6; i += 18) {
          const over = [0, 6, 12].map((k) => model[i + k + axis] - at);
          if (over.every((d) => d >= 0) || over.every((d) => d < 0)) continue;
          for (let k = 0; k < 3; k += 1) {
            const n = (k + 1) % 3;
            if ((over[k] >= 0) === (over[n] >= 0)) continue;
            const t = over[k] / (over[k] - over[n]);
            for (let c = 0; c < 3; c += 1) data.push(model[i + k * 6 + c] + t * (model[i + n * 6 + c] - model[i + k * 6 + c]));
            data.push(...normal);
          }
        }
      }
      planes.push({ axis, end, at, normal, face, start, lines: data.length / 6 - start });
    }));
    gl.bindBuffer(gl.ARRAY_BUFFER, cutting);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.DYNAMIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, whole);
  }

  /**
   * Closes the cut faces: a point of a plane lies inside a part when more back than front faces are behind it.
   * With `mark` every solid is filled on its own, in the colour that tells which one it is.
   */
  function caps(mark) {
    const parts = new Map();
    for (const group of groups) parts.set(mark ? group : group.key, [...(parts.get(mark ? group : group.key) ?? []), group]);
    const [ca, sa, cb, sb] = [Math.cos(turn[0]), Math.sin(turn[0]), Math.cos(turn[1]), Math.sin(turn[1])];
    gl.enable(gl.STENCIL_TEST);
    gl.disable(gl.CULL_FACE);
    for (const { axis, end, at, normal: [x, y, z], face, start, lines } of planes) {
      // A plane that faces away does not show.
      if (-sb * z - cb * (sa * x + ca * y) <= 1e-6) continue;
      // Only this plane cuts while counting; the face itself is cut by the others.
      const alone = open();
      alone[end][axis] = at;
      const others = limits.map((side) => [...side]);
      others[end][axis] = end ? FAR : -FAR;
      for (const list of parts.values()) {
        const { colour, look } = list[0];
        attach(whole);
        clip(alone);
        gl.clear(gl.STENCIL_BUFFER_BIT);
        gl.stencilFunc(gl.ALWAYS, 0, 255);
        gl.stencilOpSeparate(gl.BACK, gl.KEEP, gl.KEEP, gl.INCR_WRAP);
        gl.stencilOpSeparate(gl.FRONT, gl.KEEP, gl.KEEP, gl.DECR_WRAP);
        gl.colorMask(false, false, false, false);
        gl.disable(gl.DEPTH_TEST);
        for (const { first, count } of list) gl.drawArrays(gl.TRIANGLES, first, count);
        attach(cutting);
        clip(others);
        gl.stencilFunc(gl.NOTEQUAL, 0, 255);
        gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP);
        gl.colorMask(true, true, true, true);
        gl.enable(gl.DEPTH_TEST);
        gl.depthMask(mark || colour[3] >= 1);
        gl.uniform4fv(colourAt, mark ? mark(list[0]) : colour);
        gl.uniform4fv(lookAt, look);
        gl.uniform1f(flatAt, mark ? 1 : 0);
        gl.uniform1f(liftAt, 0);
        gl.drawArrays(gl.TRIANGLES, face, 6);
      }
      if (mark) continue;
      gl.stencilFunc(gl.ALWAYS, 0, 255);
      gl.uniform4f(colourAt, 0.1, 0.1, 0.13, 0.9);
      gl.uniform1f(flatAt, 1);
      gl.uniform1f(liftAt, 0.003);
      gl.drawArrays(gl.LINES, start, lines);
    }
    gl.disable(gl.STENCIL_TEST);
    gl.enable(gl.CULL_FACE);
    gl.depthMask(true);
    attach(whole);
  }

  let groups = [];
  let radius = 1;
  let centre = [0, 0, 0];
  const followers = [];
  let half = [1, 1];
  const turn = [...from];
  let zoom = 1;
  const shift = [0, 0];

  function draw() {
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    const [width, height] = [canvas.clientWidth || size[0], canvas.clientHeight || size[1]];
    if (!width || !height) return;
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    // A picture fills its frame as seen from the start; a model that can be turned keeps room for every side.
    const [short, scale] = size[0] ? [1, 0.88 * Math.min(width / half[0], height / half[1])] : [Math.min(width, height), (0.94 * zoom) / radius];
    gl.uniform2fv(turnAt, turn);
    gl.uniform2fv(shiftAt, shift);
    gl.uniform4f(viewAt, (scale * short) / width, (scale * short) / height, 0.9 / radius, 1);
    clip(limits);
    gl.uniform1f(pixelAt, 2 / (scale * short));
    for (const { colour, look, first, count, lines } of groups) {
      const clear = colour[3] < 1;
      (clear ? gl.enable : gl.disable).call(gl, gl.BLEND);
      gl.depthMask(!clear);
      gl.uniform4fv(colourAt, colour);
      gl.uniform4fv(lookAt, look);
      gl.uniform1f(flatAt, 0);
      gl.uniform1f(liftAt, 0);
      gl.drawArrays(gl.TRIANGLES, first, count);
      // Sharp edges as thin lines, just in front of the faces.
      gl.enable(gl.BLEND);
      gl.uniform4f(colourAt, 0.1, 0.1, 0.13, 0.55);
      gl.uniform1f(flatAt, 1);
      gl.uniform1f(liftAt, 0.002);
      gl.drawArrays(gl.LINES, first + count, lines);
    }
    gl.depthMask(true);
    if (planes.length) caps();
    for (const then of followers) then();
  }

  /** Where a point of the model lies on the canvas, in its pixels. */
  const place = (point) => {
    const [width, height] = [canvas.clientWidth, canvas.clientHeight];
    const [px, py, pz] = point.map((v, i) => v - centre[i]);
    const [ca, sa, cb, sb] = [Math.cos(turn[0]), Math.sin(turn[0]), Math.cos(turn[1]), Math.sin(turn[1])];
    const scale = (0.94 * zoom * Math.min(width, height)) / radius;
    const [x, y] = [ca * px - sa * py, cb * pz - sb * (sa * px + ca * py)];
    return [((x * scale) / width + shift[0] + 1) * width / 2, (1 - (y * scale) / height - shift[1]) * height / 2];
  };
  /** Calls `then` after every drawing, for texts that move along with the model. */
  const follow = (then) => { followers.push(then); };

  /** Cuts the model open: for x, y and z the part that stays, from 0 to 1; null shows the whole model. */
  const section = (next) => { box = next; cut(); draw(); };
  /** Whether a point of the model is left by the section box. */
  const inside = (point) => point.every((v, i) => v - centre[i] >= limits[0][i] && v - centre[i] <= limits[1][i]);
  /** The middle of the model and its size to every side of it, along x, y and z. */
  const extent = () => ({ middle: [...centre], reach: [...reach] });

  function show(solids, materials) {
    const meshes = shownMeshes(solids, FINE);
    const all = meshes.flatMap(({ mesh }) => mesh.points);
    const middle = [0, 1, 2].map((i) => {
      const values = all.map((p) => p[i]);
      return (values.reduce((m, v) => Math.min(m, v), Infinity) + values.reduce((m, v) => Math.max(m, v), -Infinity)) / 2;
    });
    centre = middle;
    radius = all.reduce((m, p) => Math.max(m, Math.hypot(...p.map((v, i) => v - middle[i]))), 0);
    const [ca, sa, cb, sb] = [Math.cos(from[0]), Math.sin(from[0]), Math.cos(from[1]), Math.sin(from[1])];
    half = [0, 0];
    for (const p of all) {
      const [x, y, z] = p.map((v, i) => v - middle[i]);
      half[0] = Math.max(half[0], Math.abs(ca * x - sa * y));
      half[1] = Math.max(half[1], Math.abs(cb * z - sb * (sa * x + ca * y)));
    }
    reach = [0, 1, 2].map((i) => all.reduce((m, p) => Math.max(m, p[i] - middle[i]), 0));
    if (!meshes.length) { groups = []; cut(); draw(); return; }
    const data = [];
    groups = [];
    const clear = ({ solid }) => surfaceOf(solid.material, materials.get(solid.material), solid.finish).opacity;
    const opaqueFirst = (a, b) => clear(b) - clear(a);
    for (const [i, { solid, mesh }] of meshes.sort(opaqueFirst).entries()) {
      const { kind, colour: own, shine, opacity } = surfaceOf(solid.material, materials.get(solid.material), solid.finish);
      const plain = solid.phase?.demolished ? DEMOLISHED : own;
      // Every other board is a little darker, so that boards side by side show.
      const colour = plain.map((v) => Math.min(1, v * (solid.shade ? 0.93 : 1) * (solid.tone ?? 1)));
      const { triangles, edges } = shaded(mesh, middle);
      const plant = solid.kind === 'leaves' || solid.kind === 'limbs';
      if (solid.kind === 'leaves') softened(triangles, mesh.points, middle);
      const first = data.length / 6;
      for (const value of triangles) data.push(value);
      if (!solid.seamless && !plant) for (const value of edges) data.push(value);
      groups.push({ solid, key: `${solid.material} ${solid.shade ?? 0} ${solid.tone ?? ''} ${solid.phase?.demolished ?? ''} ${solid.finish?.colour ?? ''}`, colour: [...colour, opacity], look: [KINDS[kind === 'brick' && looseBrick(solid, mesh.points) ? 'clay' : kind], shine, grainOf(solid, mesh.points), solid.tint ?? (i * 0.618) % 1], first, count: triangles.length / 6, lines: solid.seamless || plant ? 0 : edges.length / 6 });
    }
    model = new Float32Array(data);
    gl.bufferData(gl.ARRAY_BUFFER, model, gl.DYNAMIC_DRAW);
    cut();
    draw();
  }

  const UP = Math.PI / 2;
  let moving = 0;
  const halt = () => { cancelAnimationFrame(moving); moving = 0; };
  const rotate = (dx, dy) => {
    halt();
    turn[0] += dx;
    turn[1] = Math.max(-UP, Math.min(UP, turn[1] - dy));
    draw();
  };
  /** Turns to another side in a short movement, the shortest way round; at once for who wants no movement. */
  const turnTo = (across, up) => {
    halt();
    const begin = [...turn];
    const round = 2 * Math.PI;
    const end = [begin[0] + ((((across - begin[0]) % round) + 1.5 * round) % round) - round / 2, up];
    const still = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    let since = null;
    const step = (now) => {
      since ??= now;
      const part = still ? 1 : Math.min(1, (now - since) / 280);
      const eased = 1 - (1 - part) ** 3;
      for (const i of [0, 1]) turn[i] = begin[i] + (end[i] - begin[i]) * eased;
      moving = part < 1 ? requestAnimationFrame(step) : 0;
      draw();
    };
    moving = requestAnimationFrame(step);
  };
  /** The way of looking: how far the model is turned, its zoom and its shift; `aim` takes it up again. */
  const camera = () => ({ turn: [...turn], zoom, shift: [...shift] });
  const aim = (next) => {
    halt();
    for (const i of [0, 1]) { turn[i] = next.turn[i]; shift[i] = next.shift[i]; }
    zoom = next.zoom;
    draw();
  };
  /** Zoom by a factor; what is under (x, y), in canvas pixels, stays in place. */
  const zoomBy = (factor, x = canvas.clientWidth / 2, y = canvas.clientHeight / 2) => {
    const next = Math.max(0.5, Math.min(40, zoom * factor));
    const at = [(2 * x) / canvas.clientWidth - 1, 1 - (2 * y) / canvas.clientHeight];
    for (const i of [0, 1]) shift[i] = at[i] - ((at[i] - shift[i]) * next) / zoom;
    zoom = next;
    draw();
  };
  const move = (dx, dy) => {
    shift[0] += (2 * dx) / canvas.clientWidth;
    shift[1] -= (2 * dy) / canvas.clientHeight;
    draw();
  };
  const reset = () => { halt(); zoom = 1; shift[0] = 0; shift[1] = 0; turn[0] = from[0]; turn[1] = from[1]; draw(); };

  /** The solid under (x, y), in canvas pixels: each is drawn in a colour of its own and one pixel is read back. */
  const at = (x, y) => {
    draw();
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.disable(gl.BLEND);
    clip(limits);
    gl.uniform1f(flatAt, 1);
    gl.uniform1f(liftAt, 0);
    const mark = (group) => { const i = groups.indexOf(group) + 1; return [(i & 255) / 255, (i >> 8) / 255, 0, 1]; };
    for (const group of groups) {
      gl.uniform4fv(colourAt, mark(group));
      gl.drawArrays(gl.TRIANGLES, group.first, group.count);
    }
    if (planes.length) caps(mark);
    const ratio = canvas.width / canvas.clientWidth;
    const pixel = new Uint8Array(4);
    gl.readPixels(Math.round(x * ratio), canvas.height - 1 - Math.round(y * ratio), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
    draw();
    return groups[pixel[0] + (pixel[1] << 8) - 1]?.solid ?? null;
  };

  const pointers = new Map();
  const spread = () => { const [a, b] = [...pointers.values()]; return Math.hypot(a.x - b.x, a.y - b.y); };
  canvas.addEventListener('pointerdown', (event) => {
    canvas.setPointerCapture(event.pointerId);
    pointers.set(event.pointerId, { x: event.offsetX, y: event.offsetY });
  });
  for (const name of ['pointerup', 'pointercancel']) canvas.addEventListener(name, (event) => pointers.delete(event.pointerId));
  canvas.addEventListener('pointermove', (event) => {
    if (!pointers.has(event.pointerId)) return;
    const before = pointers.size === 2 ? spread() : 0;
    pointers.set(event.pointerId, { x: event.offsetX, y: event.offsetY });
    if (pointers.size === 2) {
      // Two fingers: pinch to zoom around the point between them.
      const [a, b] = [...pointers.values()];
      if (before > 0) zoomBy(spread() / before, (a.x + b.x) / 2, (a.y + b.y) / 2);
    } else if (event.shiftKey || event.buttons === 4) move(event.movementX, event.movementY);
    else rotate(event.movementX * 0.01, event.movementY * 0.01);
  });
  canvas.addEventListener('wheel', (event) => {
    event.preventDefault();
    zoomBy(Math.exp(-event.deltaY * (event.deltaMode ? 0.05 : 0.0015)), event.offsetX, event.offsetY);
  }, { passive: false });
  canvas.addEventListener('dblclick', reset);
  canvas.addEventListener('keydown', (event) => {
    const step = { ArrowLeft: [-0.12, 0], ArrowRight: [0.12, 0], ArrowUp: [0, -0.12], ArrowDown: [0, 0.12] }[event.key];
    const factor = { '+': 1.25, '=': 1.25, '-': 0.8 }[event.key];
    if (!step && !factor && event.key !== '0') return;
    event.preventDefault();
    if (step) rotate(...step);
    else if (factor) zoomBy(factor);
    else reset();
  });
  new ResizeObserver(draw).observe(canvas);
  return { show, zoomBy, reset, section, inside, extent, at, place, follow, rotate, turnTo, camera, aim };
}

/** Pictures of models: one hidden viewer draws them all, since a page can hold only a few. */
export function photographer(width = 440, height = 270) {
  const canvas = document.createElement('canvas');
  const view = viewer(canvas, [width, height]);
  if (!view) return null;
  return (target, solids, materials) => {
    view.show(solids, materials);
    target.width = canvas.width;
    target.height = canvas.height;
    target.getContext('2d').drawImage(canvas, 0, 0);
  };
}
