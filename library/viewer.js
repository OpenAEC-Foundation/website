// Small WebGL viewer: drag or use the arrow keys to turn the model, scroll, pinch
// or use + and - to zoom, and drag with Shift to move it.
import { meshOf } from './core/geometry.js';

const VERTEX = `attribute vec3 position; attribute vec3 normal; uniform vec2 turn; uniform vec4 view; uniform vec2 shift; uniform float lift; varying vec3 facing;
vec3 rotate(vec3 p) {
  float a = turn.x, b = turn.y;
  vec3 q = vec3(cos(a) * p.x - sin(a) * p.y, sin(a) * p.x + cos(a) * p.y, p.z);
  return vec3(q.x, cos(b) * q.z - sin(b) * q.y, -sin(b) * q.z - cos(b) * q.y);
}
void main() {
  vec3 p = rotate(position);
  facing = rotate(normal);
  gl_Position = vec4(p.x * view.x + shift.x, p.y * view.y + shift.y, -p.z * view.z - lift, 1.0);
}`;
// Light per pixel: a main light, a softer one from the other side, light from above and a small shine.
const FRAGMENT = `precision mediump float; uniform vec4 colour; uniform float flat_; varying vec3 facing;
void main() {
  if (flat_ > 0.5) { gl_FragColor = vec4(colour.rgb * colour.a, colour.a); return; }
  vec3 n = normalize(facing);
  vec3 key = normalize(vec3(-0.35, 0.65, 0.7));
  float light = 0.42 + 0.46 * max(0.0, dot(n, key)) + 0.12 * max(0.0, dot(n, normalize(vec3(0.8, -0.1, 0.5)))) + 0.1 * n.y;
  float shine = 0.16 * pow(max(0.0, dot(n, normalize(key + vec3(0.0, 0.0, 1.0)))), 32.0);
  gl_FragColor = vec4(min(vec3(1.0), colour.rgb * light + shine) * colour.a, colour.a);
}`;
// Round parts are divided this much finer on screen than in the files.
const FINE = 3;
// Faces that meet at a smaller angle than this belong to one round surface.
const CREASE = Math.cos((32 * Math.PI) / 180);

/** Triangles with smooth normals over round surfaces, and the sharp edges between surfaces. */
function shaded({ points, faces }, middle) {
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

const start = { turn: [-0.65, -0.38] };

// Black is how a drawing shows steel and unnamed material in section; it is not what they look like.
const looks = (id, { colour }) => (Math.max(...colour) > 0 ? colour : /staal/.test(id) ? [0.55, 0.57, 0.62] : [0.78, 0.77, 0.75]);

/** `size` is for a canvas that is not on the page, such as the one that makes the pictures. */
export function viewer(canvas, size = [0, 0], from = start.turn) {
  const gl = canvas.getContext('webgl', { antialias: true });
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
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  for (const [name, offset] of [['position', 0], ['normal', 12]]) {
    const at = gl.getAttribLocation(program, name);
    gl.enableVertexAttribArray(at);
    gl.vertexAttribPointer(at, 3, gl.FLOAT, false, 24, offset);
  }
  const uniform = (name) => gl.getUniformLocation(program, name);
  const [turnAt, viewAt, colourAt, shiftAt, flatAt, liftAt] = ['turn', 'view', 'colour', 'shift', 'flat_', 'lift'].map(uniform);

  let groups = [];
  let radius = 1;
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
    for (const { colour, first, count, lines } of groups) {
      const clear = colour[3] < 1;
      (clear ? gl.enable : gl.disable).call(gl, gl.BLEND);
      gl.depthMask(!clear);
      gl.uniform4fv(colourAt, colour);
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
  }

  function show(solids, materials) {
    const meshes = solids.map((solid) => ({ solid, mesh: meshOf(solid, FINE) }));
    const all = meshes.flatMap(({ mesh }) => mesh.points);
    const middle = [0, 1, 2].map((i) => {
      const values = all.map((p) => p[i]);
      return (Math.min(...values) + Math.max(...values)) / 2;
    });
    radius = Math.max(...all.map((p) => Math.hypot(...p.map((v, i) => v - middle[i]))));
    const [ca, sa, cb, sb] = [Math.cos(from[0]), Math.sin(from[0]), Math.cos(from[1]), Math.sin(from[1])];
    half = [0, 0];
    for (const p of all) {
      const [x, y, z] = p.map((v, i) => v - middle[i]);
      half[0] = Math.max(half[0], Math.abs(ca * x - sa * y));
      half[1] = Math.max(half[1], Math.abs(cb * z - sb * (sa * x + ca * y)));
    }
    if (!meshes.length) { groups = []; draw(); return; }
    const data = [];
    groups = [];
    const opaqueFirst = (a, b) => materials.get(b.solid.material).opacity - materials.get(a.solid.material).opacity;
    for (const { solid, mesh } of meshes.sort(opaqueFirst)) {
      const material = materials.get(solid.material);
      const [colour, { opacity }] = [looks(solid.material, material), material];
      const { triangles, edges } = shaded(mesh, middle);
      const first = data.length / 6;
      for (const value of triangles) data.push(value);
      for (const value of edges) data.push(value);
      groups.push({ solid, colour: [...colour, opacity], first, count: triangles.length / 6, lines: edges.length / 6 });
    }
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.DYNAMIC_DRAW);
    draw();
  }

  const rotate = (dx, dy) => {
    turn[0] += dx;
    turn[1] = Math.max(-1.5, Math.min(1.5, turn[1] - dy));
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
  const reset = () => { zoom = 1; shift[0] = 0; shift[1] = 0; turn[0] = from[0]; turn[1] = from[1]; draw(); };

  /** The solid under (x, y), in canvas pixels: each is drawn in a colour of its own and one pixel is read back. */
  const at = (x, y) => {
    draw();
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.disable(gl.BLEND);
    gl.uniform1f(flatAt, 1);
    gl.uniform1f(liftAt, 0);
    groups.forEach(({ first, count }, i) => {
      gl.uniform4f(colourAt, ((i + 1) & 255) / 255, ((i + 1) >> 8) / 255, 0, 1);
      gl.drawArrays(gl.TRIANGLES, first, count);
    });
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
  return { show, zoomBy, reset, at };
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
