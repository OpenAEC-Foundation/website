// Pictures of components, as photographed in a studio. Each picture is the mean
// of many exposures, each with the light from another place in the lamp or the
// sky; that gives soft shadows, darker corners and smooth edges. Without
// WebGL 2 the simple pictures of the viewer take their place.
import { DEMOLISHED, shownMeshes } from './core/geometry.js';
import { KINDS, SURFACE, grainOf, looseBrick, surfaceOf } from './surface.js';
import { photographer as simple, shaded } from './viewer.js';

const EXPOSURES = 64;
const TURN = [-0.65, -0.4];
const MAP = 1024;

const MODEL = `#version 300 es
precision highp float;
layout(location=0) in vec3 position; layout(location=1) in vec3 normal;
uniform vec4 place; uniform mat4 eye; uniform vec2 jitter; uniform float lift;
out vec3 world; out vec3 local; out vec3 facing;
void main() {
  local = position; world = position * place.w + place.xyz; facing = normal;
  gl_Position = eye * vec4(world, 1.0);
  gl_Position.xy += jitter * gl_Position.w;
  gl_Position.z -= lift * gl_Position.w;
}`;
const LOOK = `#version 300 es
precision highp float; precision highp sampler2DShadow;
in vec3 world; in vec3 local; in vec3 facing; out vec4 result;
uniform sampler2DShadow dark; uniform mat4 lamp; uniform vec3 light; uniform float sky; uniform vec3 from; uniform float texel;
uniform vec4 colour; uniform float kind; uniform float shine; uniform float axis; uniform float seed; uniform float pixel; uniform float part; uniform vec2 frame;
${SURFACE}
float seen(vec3 n) {
  vec4 at = lamp * vec4(world + n * texel * 2.0, 1.0);
  vec3 q = at.xyz * 0.5 + 0.5;
  if (any(lessThan(q, vec3(0.0))) || any(greaterThan(q, vec3(1.0)))) return 1.0;
  return texture(dark, vec3(q.xy, q.z - 0.0015));
}
void main() {
  if (part > 1.5) { result = vec4(colour.rgb * colour.a, colour.a); return; }
  if (part > 0.5) { // the table: nothing but the shadow on it
    float shade = (1.0 - seen(vec3(0.0, 0.0, 1.0))) * (sky > 0.5 ? 1.25 * light.z : 0.5);
    // The shadow fades out before the edge of the picture.
    vec2 rim = min(gl_FragCoord.xy, frame - gl_FragCoord.xy) / (0.09 * frame.y);
    shade *= smoothstep(0.0, 1.0, rim.x) * smoothstep(0.0, 1.0, rim.y);
    result = vec4(vec3(0.05, 0.045, 0.05) * shade, shade);
    return;
  }
  vec3 n = normalize(facing), view = normalize(from - world);
  vec3 base = pow(surface(kind, colour.rgb, local, n, axis, pixel, seed), vec3(2.2));
  // Clay and wood come out of the camera brighter than they are.
  if ((kind > 2.5 && kind < 3.5) || (kind > 5.5 && kind < 6.5)) base = mix(base, vec3(dot(base, vec3(0.3, 0.6, 0.1))), 0.2);
  float lit = max(0.0, dot(n, light));
  if (lit > 0.0) lit *= seen(n);
  vec3 sun = sky > 0.5 ? vec3(1.02, 1.06, 1.12) * 3.0 : vec3(1.0, 0.95, 0.88) * 2.5;
  // Light that the table throws back.
  vec3 glow = base * (lit * sun + vec3(0.13, 0.125, 0.12) + 0.12 * max(0.0, -n.z));
  float metal = (kind > 0.5 && kind < 1.5) || kind > 11.5 ? 1.0 : 0.0;
  float edge = pow(1.0 - max(0.0, dot(n, view)), 5.0);
  vec3 mirror = room(reflect(-view, n));
  float bright = sky > 0.5 ? 0.0 : pow(max(0.0, dot(n, normalize(light + view))), mix(18.0, 70.0, shine)) * (lit > 0.0 ? 1.0 : 0.0);
  vec3 outward = metal > 0.5
    ? glow * mix(0.9, 0.55, shine) + mirror * base * shine * 0.6 + vec3(bright) * shine * 0.8
    : glow + mirror * (0.02 + 0.35 * edge) * shine + vec3(bright) * shine * 0.5;
  float a = min(1.0, colour.a + (colour.a < 1.0 ? 0.5 * edge : 0.0));
  result = vec4(outward * a, a);
}`;
const DEPTH = `#version 300 es
precision mediump float; void main() {}`;
const WHOLE = `#version 300 es
void main() { gl_Position = vec4(gl_VertexID == 1 ? 3.0 : -1.0, gl_VertexID == 2 ? 3.0 : -1.0, 0.0, 1.0); }`;
const COPY = `#version 300 es
precision highp float; uniform sampler2D image; uniform float share; out vec4 result;
void main() {
  vec4 c = texelFetch(image, ivec2(gl_FragCoord.xy), 0);
  if (share > 0.0) { result = c; return; }
  c *= -share;
  vec3 v = c.rgb / max(c.a, 1e-4);
  v = v * (2.51 * v + 0.03) / (v * (2.43 * v + 0.59) + 0.14);
  result = vec4(pow(clamp(v, 0.0, 1.0), vec3(1.0 / 2.2)) * c.a, c.a);
}`;

const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const unit = (v) => { const l = Math.hypot(...v); return v.map((x) => x / l); };
const crossed = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
/** Points spread evenly over a square, in an order that is even at every length. */
const spread = (i) => [(0.5 + i * 0.7548776662466927) % 1, (0.5 + i * 0.5698402909980532) % 1];

const [CA, SA, CB, SB] = [Math.cos(TURN[0]), Math.sin(TURN[0]), Math.cos(TURN[1]), Math.sin(TURN[1])];
const RIGHT = [CA, -SA, 0];
const UP = [-SB * SA, -SB * CA, CB];
const TOWARD = [-CB * SA, -CB * CA, -SB];
const LAMP = unit([0, 1, 2].map((i) => -0.62 * RIGHT[i] + 0.42 * [-SA, -CA, 0][i] + 0.95 * [0, 0, 1][i]));

/**
 * One studio takes the pictures of a page, in every format; a second one would have to be
 * prepared as well. Wait for `ready` before the first picture.
 */
export function photographer() {
  const canvas = document.createElement('canvas');
  const gl = canvas.getContext('webgl2', { antialias: false, alpha: true, premultipliedAlpha: true, preserveDrawingBuffer: true });
  if (!gl || !(gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float'))) return fallback();
  const program = (vertex, fragment) => {
    const p = gl.createProgram();
    for (const [type, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) { const s = gl.createShader(type); gl.shaderSource(s, source); gl.compileShader(s); gl.attachShader(p, s); }
    gl.linkProgram(p);
    const names = new Map();
    return { p, at: (name) => { if (!names.has(name)) names.set(name, gl.getUniformLocation(p, name)); return names.get(name); } };
  };
  const [look, depth, copy] = [program(MODEL, LOOK), program(MODEL, DEPTH), program(WHOLE, COPY)];

  const ratio = Math.min(Math.max(window.devicePixelRatio || 1, 1.5), 2);
  const texture = (format, w, h, filter = gl.NEAREST) => {
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texStorage2D(gl.TEXTURE_2D, 1, format, w, h);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, filter], [gl.TEXTURE_MAG_FILTER, filter], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    return t;
  };
  const target = (attachments) => {
    const f = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, f);
    for (const [point, t] of attachments) gl.framebufferTexture2D(gl.FRAMEBUFFER, point, gl.TEXTURE_2D, t, 0);
    return f;
  };
  const shadowMap = texture(gl.DEPTH_COMPONENT24, MAP, MAP, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE);
  const shadowOf = target([[gl.DEPTH_ATTACHMENT, shadowMap]]);
  const formats = new Map();
  /** Where a picture of this size is made: one exposure, and the sum of them all. */
  const formatOf = (width, height) => {
    const key = `${width}x${height}`;
    if (!formats.has(key)) {
      const [W, H] = [Math.round(width * ratio), Math.round(height * ratio)];
      const [one, sum] = [texture(gl.RGBA16F, W, H), texture(gl.RGBA16F, W, H)];
      const [single, total] = [target([[gl.COLOR_ATTACHMENT0, one], [gl.DEPTH_ATTACHMENT, texture(gl.DEPTH_COMPONENT24, W, H)]]), target([[gl.COLOR_ATTACHMENT0, sum]])];
      formats.set(key, { W, H, one, sum, single, total });
    }
    return formats.get(key);
  };
  formatOf(460, 300);
  if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) return fallback();
  const array = gl.createVertexArray();
  gl.bindVertexArray(array);
  const buffer = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
  for (const [i, offset] of [[0, 0], [1, 12]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, gl.FLOAT, false, 24, offset); }

  /** One picture of one or more things beside each other; `sets` holds the solids of each. */
  function photograph(sets, materials, { W, H, one, sum, single, total }, patience, exposures = EXPOSURES) {
    if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; }
    const data = []; const groups = []; const things = [];
    for (const solids of sets) {
      const meshes = shownMeshes(solids, 3).filter(({ mesh }) => mesh.faces.length);
      const all = meshes.flatMap(({ mesh }) => mesh.points);
      if (!all.length) continue;
      const low = [0, 1, 2].map((i) => all.reduce((m, p) => Math.min(m, p[i]), Infinity));
      const high = [0, 1, 2].map((i) => all.reduce((m, p) => Math.max(m, p[i]), -Infinity));
      const middle = [0, 1, 2].map((i) => (i === 2 ? low[2] : (low[i] + high[i]) / 2));
      const flat = all.map((p) => p.map((v, i) => v - middle[i]));
      const reachOf = (axis) => flat.reduce(([a, b], p) => [Math.min(a, dot(p, axis)), Math.max(b, dot(p, axis))], [Infinity, -Infinity]);
      const [x, y] = [reachOf(RIGHT), reachOf(UP)];
      things.push({ x, flat, scale: sets.length > 1 ? 1 / Math.max(x[1] - x[0], 1.15 * (y[1] - y[0])) : 1, first: groups.length });
      meshes.forEach(({ solid, mesh }, i) => {
        const material = materials.get(solid.material);
        const { kind, colour: own, shine, opacity } = surfaceOf(solid.material, material, solid.finish);
        const colour = solid.phase?.demolished ? DEMOLISHED : own;
        const { triangles, edges } = shaded(mesh, middle);
        const first = data.length / 6;
        for (const v of triangles) data.push(v);
        for (const v of edges) data.push(v);
        groups.push({ thing: things.length - 1, kind: KINDS[kind === 'brick' && looseBrick(solid, mesh.points) ? 'clay' : kind], colour: [...colour.map((v) => (solid.shade ? v * 0.93 : v)), opacity], shine, axis: grainOf(solid, mesh.points), seed: solid.tint ?? (i * 0.618) % 1, first, count: triangles.length / 6, lines: edges.length / 6 });
      });
    }
    if (!groups.length) return false;
    // Beside each other from left to right, on one table.
    let at = 0;
    for (const t of things) { t.move = at - t.x[0] * t.scale; at += (t.x[1] - t.x[0]) * t.scale + 0.12; t.place = [...RIGHT.map((v) => v * t.move), t.scale]; }
    const points = things.flatMap((t) => t.flat.map((p) => p.map((v, i) => v * t.scale + t.place[i])));
    const mid = [0, 1, 2].map((i) => points.reduce(([a, b], p) => [Math.min(a, p[i]), Math.max(b, p[i])], [Infinity, -Infinity])).map(([a, b]) => (a + b) / 2);
    const radius = points.reduce((m, p) => Math.max(m, Math.hypot(...p.map((v, i) => v - mid[i]))), 0) || 1;

    // A camera with a long lens; what it sees decides the frame.
    const far = 7 * radius;
    const eyeAt = mid.map((v, i) => v + TOWARD[i] * far);
    const seen = points.map((p) => { const d = p.map((v, i) => v - mid[i]); const w = 1 - dot(d, TOWARD) / far; return [dot(d, RIGHT) / w, dot(d, UP) / w]; });
    const [x, y] = [0, 1].map((k) => seen.reduce(([a, b], p) => [Math.min(a, p[k]), Math.max(b, p[k])], [Infinity, -Infinity]));
    const scale = Math.min((0.84 * W) / (x[1] - x[0]), (0.8 * H) / (y[1] - y[0])); // pixels for a millimetre
    const [kx, ky] = [(2 * scale) / W, (2 * scale) / H];
    const [cx, cy] = [(x[0] + x[1]) / 2, (y[0] + y[1]) / 2 - (0.02 * H) / scale];
    const row = (axis, k) => [...axis.map((v) => v * k), -dot(axis, mid) * k];
    const depthRow = row(TOWARD, -1 / far); // 0 in the middle, growing away from the camera
    const w = [...depthRow]; w[3] += 1;
    const [r0, r1] = [row(RIGHT, kx).map((v, i) => v - cx * kx * w[i]), row(UP, ky).map((v, i) => v - cy * ky * w[i])];
    const deep = 5 * radius / far;
    const r2 = depthRow.map((v) => v / deep);
    const column = (rows) => new Float32Array([0, 1, 2, 3].flatMap((c) => rows.map((r) => r[c])));
    const eye = column([r0, r1, r2, w]);

    // The table, wide enough for the longest shadow.
    const table = data.length / 6; const T = 6 * radius;
    for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) data.push(mid[0] + a * T, mid[1] + b * T, 0, 0, 0, 1);
    gl.bindVertexArray(array);
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.DYNAMIC_DRAW);
    const solid = groups.filter((g) => g.colour[3] >= 1); const clear = groups.filter((g) => g.colour[3] < 1);
    const texel = (2 * radius) / MAP;

    gl.bindFramebuffer(gl.FRAMEBUFFER, total);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    const began = performance.now();
    let count = 0;
    while (count < exposures) {
      const sky = count % 2; const [u, v] = spread(count >> 1);
      let light;
      if (sky) { const z = u; const s = Math.sqrt(1 - z * z); light = [s * Math.cos(2 * Math.PI * v), s * Math.sin(2 * Math.PI * v), z]; }
      else { const side = unit(crossed(LAMP, [0, 0, 1])); const over = crossed(side, LAMP); const s = 0.13 * Math.sqrt(u); light = unit(LAMP.map((l, i) => l + s * (Math.cos(2 * Math.PI * v) * side[i] + Math.sin(2 * Math.PI * v) * over[i]))); }
      const side = unit(crossed(Math.abs(light[2]) > 0.99 ? [1, 0, 0] : [0, 0, 1], light)); const over = crossed(light, side);
      const lamp = column([row(side, 1 / radius), row(over, 1 / radius), row(light, -1 / radius), [0, 0, 0, 1]]);

      gl.bindFramebuffer(gl.FRAMEBUFFER, shadowOf);
      gl.viewport(0, 0, MAP, MAP);
      gl.useProgram(depth.p);
      gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      gl.uniformMatrix4fv(depth.at('eye'), false, lamp);
      gl.uniform2f(depth.at('jitter'), 0, 0); gl.uniform1f(depth.at('lift'), 0);
      for (const g of solid) { gl.uniform4fv(depth.at('place'), things[g.thing].place); gl.drawArrays(gl.TRIANGLES, g.first, g.count); }

      gl.bindFramebuffer(gl.FRAMEBUFFER, single);
      gl.viewport(0, 0, W, H);
      gl.useProgram(look.p);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.bindTexture(gl.TEXTURE_2D, shadowMap);
      gl.uniformMatrix4fv(look.at('eye'), false, eye); gl.uniformMatrix4fv(look.at('lamp'), false, lamp);
      const [jx, jy] = spread(count + 7);
      gl.uniform2f(look.at('jitter'), (2 * jx - 1) / W, (2 * jy - 1) / H);
      gl.uniform3fv(look.at('light'), light); gl.uniform1f(look.at('sky'), sky); gl.uniform3fv(look.at('from'), eyeAt); gl.uniform1f(look.at('texel'), texel);
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.uniform2f(look.at('frame'), W, H); gl.uniform1f(look.at('part'), 1); gl.uniform4f(look.at('place'), 0, 0, 0, 1); gl.uniform1f(look.at('lift'), -0.0004);
      gl.depthMask(false);
      gl.drawArrays(gl.TRIANGLES, table, 6);
      const paint = (g) => {
        const own = things[g.thing].place;
        gl.uniform4fv(look.at('place'), own);
        gl.uniform1f(look.at('part'), 0); gl.uniform1f(look.at('lift'), 0);
        gl.uniform4fv(look.at('colour'), g.colour); gl.uniform1f(look.at('kind'), g.kind); gl.uniform1f(look.at('shine'), g.shine);
        gl.uniform1f(look.at('axis'), g.axis); gl.uniform1f(look.at('seed'), g.seed); gl.uniform1f(look.at('pixel'), ratio / (scale * own[3]));
        gl.drawArrays(gl.TRIANGLES, g.first, g.count);
        gl.uniform1f(look.at('part'), 2); gl.uniform1f(look.at('lift'), 0.0006);
        gl.uniform4f(look.at('colour'), 0.02, 0.02, 0.025, g.colour[3] < 1 ? 0.25 : 0.4);
        gl.drawArrays(gl.LINES, g.first + g.count, g.lines);
      };
      gl.enable(gl.CULL_FACE);
      gl.depthMask(true); solid.forEach(paint);
      gl.depthMask(false); clear.forEach(paint);
      gl.depthMask(true);

      gl.bindFramebuffer(gl.FRAMEBUFFER, total);
      gl.useProgram(copy.p);
      gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE);
      gl.blendFunc(gl.ONE, gl.ONE);
      gl.bindTexture(gl.TEXTURE_2D, one);
      gl.uniform1f(copy.at('share'), 1);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      count += 1;
      // On a slow computer: fewer exposures, rather than a page that hangs.
      if (count % 16 === 0) { gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.FLOAT, new Float32Array(4)); if (performance.now() - began > patience) break; }
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.disable(gl.BLEND);
    gl.bindTexture(gl.TEXTURE_2D, sum);
    gl.uniform1f(copy.at('share'), -1 / count);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    return true;
  }
  // The browser prepares the programs the first time, which can take seconds. That happens
  // in the background: ask whether it is done, make one trial exposure, and wait for that too.
  const pause = () => new Promise((next) => { setTimeout(next, 30); });
  let instead = null;
  const prepare = async () => {
    const parallel = gl.getExtension('KHR_parallel_shader_compile');
    const programs = [look, depth, copy].map(({ p }) => p);
    while (parallel && !gl.isContextLost() && !programs.every((p) => gl.getProgramParameter(p, parallel.COMPLETION_STATUS_KHR))) await pause();
    const wrong = programs.filter((p) => !gl.getProgramParameter(p, gl.LINK_STATUS));
    if (wrong.length) { console.warn(...wrong.map((p) => gl.getProgramInfoLog(p))); instead = fallback(); return; }
    const trial = new Map([['staal', { colour: [0, 0, 0], opacity: 1 }]]);
    photograph([[{ kind: 'box', id: 'trial', material: 'staal', x0: 0, x1: 1, y0: 0, y1: 1, z0: 0, z1: 1 }]], trial, formatOf(460, 300), 1000, 2);
    const fence = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
    gl.flush();
    for (let i = 0; i < 400 && !gl.isContextLost() && gl.getSyncParameter(fence, gl.SYNC_STATUS) !== gl.SIGNALED; i += 1) await pause();
    gl.deleteSync(fence);
  };
  /** `patience` is the most time the picture may take, in milliseconds. */
  const take = (picture, sets, materials, { width = 460, height = 300, patience = 220 } = {}) => {
    if (instead) { instead(picture, sets, materials); return; }
    const format = formatOf(width, height);
    const drawn = photograph(Array.isArray(sets[0]) ? sets : [sets], materials, format, patience);
    picture.width = format.W; picture.height = format.H;
    if (drawn) picture.getContext('2d').drawImage(canvas, 0, 0);
  };
  return Object.assign(take, { ready: prepare(), lost: () => gl.isContextLost() });
}
/** The pictures of the viewer; those hold one thing at a time. */
function fallback() {
  const photo = simple();
  return photo && Object.assign((picture, sets, materials) => photo(picture, Array.isArray(sets[0]) ? sets[0] : sets, materials), { ready: Promise.resolve(), lost: () => false });
}
