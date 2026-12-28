// What materials look like in a picture. The colours of the library are those of
// a drawing, where steel is black; here each material gets its real look: a
// colour, a structure, and how much it shines.

export const KINDS = { plain: 0, metal: 1, concrete: 2, wood: 3, wool: 4, foam: 5, brick: 6, ground: 7, smooth: 8, clay: 9, stripes: 10, rope: 11, tread: 12 };
const LOOKS = [
  [/corten/, 'metal', [0.5, 0.29, 0.18], 0.15],
  [/rvs|stainless/, 'metal', [0.76, 0.77, 0.79], 0.9],
  [/betonstaal|rebar/, 'metal', [0.47, 0.43, 0.41], 0.35],
  [/verzinkt|sheet|zink/, 'metal', [0.7, 0.73, 0.76], 0.6],
  [/gietijzer/, 'metal', [0.27, 0.28, 0.3], 0.3],
  [/koper/, 'metal', [0.76, 0.44, 0.3], 0.8],
  [/messing/, 'metal', [0.8, 0.68, 0.38], 0.8],
  [/aluminium|^metaal$/, 'metal', [0.8, 0.81, 0.83], 0.7],
  [/lood/, 'metal', [0.46, 0.48, 0.52], 0.3],
  [/gelakt/, 'smooth', null, 0.45],
  [/staal|steel/, 'metal', [0.58, 0.605, 0.64], 0.6],
  [/prefab/, 'concrete', [0.7, 0.7, 0.68]],
  [/kalkzandsteen|cellenbeton/, 'concrete', [0.87, 0.86, 0.83]],
  [/^mortel-(wit|zand|donkergrijs|antraciet)$/, 'concrete', null],
  [/^beton|mortel|zandcement|vezelcement/, 'concrete', [0.75, 0.74, 0.71]],
  [/^metselwerk-(oranje|geel|zand|bruin|paars|grijs|antraciet|wit)$/, 'brick', null],
  [/metselwerk/, 'brick', [0.64, 0.33, 0.23]],
  [/steenwol/, 'wool', [0.71, 0.65, 0.43]],
  [/glaswol|^isolatie$/, 'wool', [0.94, 0.82, 0.45]],
  [/foamglas/, 'foam', [0.24, 0.25, 0.27]],
  [/kooltherm/, 'foam', [0.87, 0.6, 0.53]],
  [/eps/, 'foam', [0.95, 0.96, 0.97]],
  [/^isolatie-/, 'foam', null],
  [/mdf|spaan/, 'foam', null],
  [/^hout|timber|riet/, 'wood', null],
  [/grind|split/, 'ground', [0.6, 0.57, 0.52]],
  [/asfalt/, 'ground', [0.2, 0.2, 0.21]],
  [/gras/, 'ground', [0.42, 0.56, 0.26]],
  [/grondstof-(grond|klei|veen)/, 'ground', [0.4, 0.3, 0.22]],
  [/zand$/, 'ground', [0.82, 0.71, 0.52]],
  [/natuursteen/, 'concrete', null],
  [/epdm|bitumen/, 'smooth', [0.1, 0.1, 0.11]],
  [/textiel/, 'wool', null],
  [/beplanting/, 'ground', null],
  [/rubber/, 'smooth', null, 0.15],
  [/pvc|kunststof|keramiek/, 'smooth', null],
];
/** How a part with a render material of its own looks; its colour comes from the part. */
const RENDERED = [
  [/^chroom|gepolijst/, 'metal', 0.95],
  [/^glas-/, 'smooth', 1, 0.34],
  [/^lampglas/, 'smooth', 1],
  [/^rubber/, 'smooth', 0.12],
  [/^tranenplaat/, 'tread', 0.45],
  [/^staalkabel/, 'rope', 0.35],
  [/^waarschuwing/, 'stripes', 0.35],
  [/verzinkt|^aluminium|^rvs|^staal/, 'metal', 0.55],
  [/^lak-/, 'smooth', 0.7],
  [/^hout-/, 'wood', 0.3],
  [/^(textiel|wolstof|linnen|vilt|tapijt)/, 'wool', 0.05],
  [/^beton/, 'concrete', 0.15],
  [/^beplanting/, 'ground', 0.1],
];
/** Whether brickwork is a loose brick: then no pattern of joints goes over it. */
export function looseBrick(solid, points) {
  if (solid.single) return true;
  const [thin, , long] = [0, 1, 2].map((i) => { let [a, b] = [Infinity, -Infinity]; for (const p of points) { a = Math.min(a, p[i]); b = Math.max(b, p[i]); } return b - a; }).sort((a, b) => a - b);
  return thin <= 100 && long <= 300;
}
/** Colour, structure, shine and opacity of a material in a picture. */
export function surfaceOf(id, material, finish) {
  // A part with a colour of its own, such as a painted frame: smooth, with its own shine.
  if (finish) {
    const [, kind, shine, opacity = 1] = RENDERED.find(([test]) => test.test(finish.render ?? '')) ?? [null, 'smooth', 0.4];
    return { kind, colour: finish.colour, shine: finish.shine ?? shine, opacity };
  }
  const { colour, opacity } = material;
  if (/^(glas|glass|isolatieglas)/.test(id)) return { kind: 'smooth', colour: [0.58, 0.79, 0.84], shine: 1, opacity: Math.min(opacity, 0.42) };
  const [, kind, own, shine] = LOOKS.find(([test]) => test.test(id)) ?? [null, 'plain', null];
  // Black and red stand for "no material chosen" in a drawing.
  return { kind, colour: own ?? (Math.max(...colour) > 0 && id !== 'onbekend' ? colour : [0.8, 0.79, 0.77]), shine: shine ?? (kind === 'smooth' ? 0.4 : 0.05), opacity };
}

/** The direction of the grain: along what is drawn out, else along the longest side. */
export function grainOf(solid, points) {
  if (solid.kind === 'extrusion' && !solid.embedded) {
    // A board that lies across is drawn out over its width; its grain is along its own length.
    const along = [0, 1].map((i) => { const all = solid.outline.map((c) => c[i]); return Math.max(...all) - Math.min(...all); });
    if (!(/^hout|timber/.test(solid.material) && Math.max(...along) > 3 * solid.length)) return solid.axis === 'z' ? 2 : 0;
  }
  const size = [0, 1, 2].map((i) => { let [a, b] = [Infinity, -Infinity]; for (const p of points) { a = Math.min(a, p[i]); b = Math.max(b, p[i]); } return b - a; });
  return size.indexOf(Math.max(...size));
}

/**
 * GLSL: the colour of a surface at a place in the model, in millimetres. `pixel`
 * is the size of a pixel there: a structure never gets finer than can be seen.
 */
export const SURFACE = `
float hash(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float noise(vec3 p) {
  vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z);
}
vec3 surface(float kind, vec3 base, vec3 p, vec3 n, float axis, float pixel, float seed) {
  vec3 q = axis < 0.5 ? p : axis < 1.5 ? p.yzx : p.zxy; // x along the grain
  if (kind < 0.5) return base * (0.98 + 0.04 * noise(p / max(6.0, 3.0 * pixel)));
  if (kind < 1.5) return base * (0.95 + 0.1 * noise(vec3(q.x * 0.01, q.yz / max(1.5, 2.0 * pixel))));
  if (kind < 2.5) {
    float cloud = noise(p / max(90.0, 26.0 * pixel)) - 0.5, grain = noise(p / max(3.0, 1.6 * pixel)) - 0.5;
    float pore = smoothstep(0.83, 0.9, noise(p / max(8.0, 3.2 * pixel) + 17.0));
    return base * (1.0 + 0.13 * cloud + 0.13 * grain - 0.22 * pore);
  }
  if (kind < 3.5) {
    // Year rings around a heart beside the beam: lines along a side, arcs on the end.
    float wide = max(7.0, 6.0 * pixel);
    vec2 heart = vec2(2.6, -4.3) * wide * (2.0 + seed);
    float wave = 1.3 * noise(vec3(q.x / (55.0 * wide), q.yz / (5.0 * wide)) + seed * 7.0);
    float ring = fract(length(q.yz - heart) / wide + wave);
    float late = smoothstep(0.25, 0.85, ring) * (1.0 - smoothstep(0.9, 1.0, ring));
    float fibre = noise(vec3(q.x / (24.0 * wide), q.yz / max(1.2, 1.4 * pixel)));
    return base * mix(vec3(1.03), vec3(0.82, 0.68, 0.52), 0.5 * late) * (0.92 + 0.14 * fibre) * (0.94 + 0.12 * fract(seed * 5.7));
  }
  if (kind < 4.5) {
    float s = max(5.0, 2.4 * pixel);
    float f = noise(vec3(p.xy / (5.0 * s), p.z / s)) + noise(vec3(p.x / s, p.yz / (4.0 * s)) + 9.0);
    return base * (0.72 + 0.28 * f);
  }
  if (kind < 5.5) return base * (0.93 + 0.13 * noise(p / max(3.5, 2.0 * pixel)));
  if (kind < 6.5) {
    float s = max(1.0, 5.0 * pixel / 60.0);
    vec2 at = (abs(n.z) > 0.7 ? p.xy : vec2(abs(n.x) > abs(n.y) ? p.y : p.x, p.z)) / s;
    float row = floor(at.y / 60.0);
    at.x += mod(row, 2.0) * 110.0;
    vec2 cell = vec2(floor(at.x / 220.0), row), in_ = vec2(mod(at.x, 220.0), mod(at.y, 60.0));
    float soft = pixel / s;
    float brick = smoothstep(0.0, soft + 1.0, min(min(in_.x, 210.0 - in_.x), min(in_.y, 50.0 - in_.y)));
    float tone = hash(vec3(cell, 3.0));
    vec3 clay = base * (0.78 + 0.42 * tone) * mix(vec3(1.0), vec3(1.05, 0.93, 0.86), hash(vec3(cell, 8.0))) * (0.9 + 0.2 * noise(p / max(4.0, 2.0 * pixel)));
    return mix(vec3(0.74, 0.71, 0.66), clay, brick);
  }
  if (kind > 11.5) {
    // Tread plate: raised drops that lie across each other; from far away only a little texture.
    vec2 at = (abs(n.z) > 0.6 ? p.xy : abs(n.x) > abs(n.y) ? p.yz : p.xz) / 34.0;
    vec2 cell = floor(at), f = fract(at) - 0.5;
    if (mod(cell.x + cell.y, 2.0) > 0.5) f = f.yx;
    float drop = smoothstep(1.0, 0.55, length(vec2(f.x * 5.5, f.y * 2.4) + 0.0));
    return base * (0.93 + 0.32 * drop * clamp(9.0 / max(pixel, 0.1) - 0.4, 0.0, 1.0));
  }
  if (kind > 10.5) {
    // The strands of a wire rope run round it aslant.
    float turn = atan(q.z, q.y) / 6.2832, lay = max(150.0, 24.0 * pixel);
    float strand = abs(fract(q.x / lay * 6.0 + turn) - 0.5) * 2.0;
    return base * (0.62 + 0.5 * strand);
  }
  if (kind > 9.5) {
    vec2 at = abs(n.z) > 0.7 ? p.xy : vec2(abs(n.x) > abs(n.y) ? p.y : p.x, p.z);
    vec3 other = base.g < 0.4 ? vec3(0.93) : vec3(0.06);
    return mix(base, other, step(0.5, fract((at.x + at.y) / 260.0)));
  }
  if (kind > 8.5) return base * (0.74 + 0.5 * fract(seed * 7.3)) * mix(vec3(1.0), vec3(1.06, 0.92, 0.84), fract(seed * 3.7)) * (0.9 + 0.2 * noise(p / max(4.0, 2.0 * pixel)));
  if (kind < 7.5) return base * (0.55 + 0.55 * noise(p / max(9.0, 3.0 * pixel)) + 0.35 * noise(p / max(3.0, 1.5 * pixel)));
  return base;
}
// The room the model stands in: light from above, a lamp left and a window behind the camera.
vec3 room(vec3 r) {
  float up = 0.5 + 0.5 * r.z;
  vec3 light = mix(vec3(0.32, 0.31, 0.3), vec3(0.95, 0.98, 1.02), smoothstep(0.25, 0.85, up));
  return light + 1.1 * smoothstep(0.72, 0.95, dot(r, normalize(vec3(-0.3, -0.55, 0.75))));
}
`;
