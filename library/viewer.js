// Small WebGL viewer: drag or use the arrow keys to turn the model.
import { meshOf } from './core/geometry.js';

const VERTEX = `attribute vec3 position; attribute vec3 normal; uniform vec2 turn; uniform vec4 view; varying float light;
vec3 rotate(vec3 p) {
  float a = turn.x, b = turn.y;
  vec3 q = vec3(cos(a) * p.x - sin(a) * p.y, sin(a) * p.x + cos(a) * p.y, p.z);
  return vec3(q.x, cos(b) * q.z - sin(b) * q.y, -sin(b) * q.z - cos(b) * q.y);
}
void main() {
  vec3 p = rotate(position), n = rotate(normal);
  light = 0.5 + 0.5 * max(0.0, dot(n, normalize(vec3(-0.35, 0.65, 0.7))));
  gl_Position = vec4(p.x * view.x, p.y * view.y, -p.z * view.z, 1.0);
}`;
const FRAGMENT = `precision mediump float; uniform vec4 colour; varying float light;
void main() { gl_FragColor = vec4(colour.rgb * light * colour.a, colour.a); }`;

const start = { turn: [-0.65, -0.38] };

export function viewer(canvas) {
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
  const [turnAt, viewAt, colourAt] = ['turn', 'view', 'colour'].map(uniform);

  let groups = [];
  let radius = 1;
  const turn = [...start.turn];

  function draw() {
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    const [width, height] = [canvas.clientWidth, canvas.clientHeight];
    if (!width || !height) return;
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const scale = 0.94 / radius;
    const short = Math.min(width, height);
    gl.uniform2fv(turnAt, turn);
    gl.uniform4f(viewAt, (scale * short) / width, (scale * short) / height, 0.9 / radius, 1);
    for (const { colour, first, count } of groups) {
      const clear = colour[3] < 1;
      (clear ? gl.enable : gl.disable).call(gl, gl.BLEND);
      gl.depthMask(!clear);
      gl.uniform4fv(colourAt, colour);
      gl.drawArrays(gl.TRIANGLES, first, count);
    }
    gl.depthMask(true);
  }

  function show(solids, materials) {
    const meshes = solids.map((solid) => ({ solid, mesh: meshOf(solid) }));
    const all = meshes.flatMap(({ mesh }) => mesh.points);
    const middle = [0, 1, 2].map((i) => {
      const values = all.map((p) => p[i]);
      return (Math.min(...values) + Math.max(...values)) / 2;
    });
    radius = Math.max(...all.map((p) => Math.hypot(...p.map((v, i) => v - middle[i]))));
    const data = [];
    groups = [];
    const opaqueFirst = (a, b) => materials.get(b.solid.material).opacity - materials.get(a.solid.material).opacity;
    for (const { solid, mesh } of meshes.sort(opaqueFirst)) {
      const { colour, opacity } = materials.get(solid.material);
      const first = data.length / 6;
      for (const face of mesh.faces) {
        const [a, b, c] = face.map((i) => mesh.points[i].map((v, k) => v - middle[k]));
        const [u, v] = [b.map((n, i) => n - a[i]), c.map((n, i) => n - a[i])];
        const normal = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
        const length = Math.hypot(...normal) || 1;
        for (const point of [a, b, c]) data.push(...point, ...normal.map((n) => n / length));
      }
      groups.push({ colour: [...colour, opacity], first, count: data.length / 6 - first });
    }
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.DYNAMIC_DRAW);
    draw();
  }

  const rotate = (dx, dy) => {
    turn[0] += dx;
    turn[1] = Math.max(-1.5, Math.min(1.5, turn[1] - dy));
    draw();
  };
  canvas.addEventListener('pointerdown', (event) => canvas.setPointerCapture(event.pointerId));
  canvas.addEventListener('pointermove', (event) => {
    if (canvas.hasPointerCapture(event.pointerId)) rotate(event.movementX * 0.01, event.movementY * 0.01);
  });
  canvas.addEventListener('keydown', (event) => {
    const step = { ArrowLeft: [-0.12, 0], ArrowRight: [0.12, 0], ArrowUp: [0, -0.12], ArrowDown: [0, 0.12] }[event.key];
    if (!step) return;
    event.preventDefault();
    rotate(...step);
  });
  new ResizeObserver(draw).observe(canvas);
  return { show };
}
