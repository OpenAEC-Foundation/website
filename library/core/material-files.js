// A render material as files for other programs: MaterialX and glTF 2.0, that point at the maps next to them.
const linear = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
const n = (v) => Number(v.toFixed(5));
const xml = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

/** The look as `bake` and `ball` take it, from the attribute openaec::material::render. */
export const lookOf = ({ texture, colour, roughness, metallic, opacity, settings }) => ({ ...JSON.parse(settings || '{}'), texture, colour, roughness, metallic, opacity });
/** The names of the maps. In the packed one red is without shading, green is roughness and blue is metal, as glTF wants it. */
export const mapNames = (id) => ({ colour: `${id}_basecolor.png`, normal: `${id}_normal.png`, roughness: `${id}_roughness.png`, relief: `${id}_height.png`, packed: `${id}_orm.png` });

/** MaterialX 1.38, with the standard surface; the maps repeat at their true size in metres. */
export function materialX(id, name, look, size, depth) {
  const names = mapNames(id); const [w, h] = size.map((s) => n(s / 1000)); const key = id.replaceAll('-', '_'); const clear = 1 - (look.opacity ?? 1);
  const map = (what, type, space) => `    <tiledimage name="${what}" type="${type}">
      <input name="file" type="filename" value="${names[what]}"${space ? ` colorspace="${space}"` : ''} />
      <input name="uvtiling" type="vector2" value="1, 1" />
      <input name="realworldimagesize" type="vector2" value="${w}, ${h}" />
      <input name="realworldtilesize" type="vector2" value="1, 1" />
    </tiledimage>`;
  return `<?xml version="1.0"?>
<materialx version="1.38" colorspace="lin_rec709">
  <!-- ${xml(name)}. OpenAEC Library, CC BY 4.0. Size of the maps: ${n(size[0])} x ${n(size[1])} mm, relief ${n(depth)} mm. Texture coordinates in metres. -->
  <nodegraph name="NG_${key}">
${map('colour', 'color3', 'srgb_texture')}
${map('roughness', 'float')}
${map('normal', 'vector3')}
    <normalmap name="bumped" type="vector3">
      <input name="in" type="vector3" nodename="normal" />
    </normalmap>
    <output name="colour_out" type="color3" nodename="colour" />
    <output name="roughness_out" type="float" nodename="roughness" />
    <output name="normal_out" type="vector3" nodename="bumped" />
  </nodegraph>
  <standard_surface name="SR_${key}" type="surfaceshader">
    <input name="base" type="float" value="1" />
    <input name="base_color" type="color3" nodegraph="NG_${key}" output="colour_out" />
    <input name="specular_roughness" type="float" nodegraph="NG_${key}" output="roughness_out" />
    <input name="metalness" type="float" value="${n(look.metallic ?? 0)}" />
    <input name="specular_IOR" type="float" value="1.5" />
${clear ? `    <input name="transmission" type="float" value="${n(clear)}" />\n    <input name="transmission_color" type="color3" value="${look.colour.map((c) => n(linear(c))).join(', ')}" />\n` : ''}    <input name="normal" type="vector3" nodegraph="NG_${key}" output="normal_out" />
  </standard_surface>
  <surfacematerial name="${key}" type="material">
    <input name="surfaceshader" type="surfaceshader" nodename="SR_${key}" />
  </surfacematerial>
</materialx>
`;
}

/** glTF 2.0: the material on a plate of one metre, with the maps at their true size. */
export function gltf(id, name, look, size) {
  const names = mapNames(id); const [u, v] = size.map((s) => 1000 / s); const clear = 1 - (look.opacity ?? 1);
  const numbers = new Float32Array([-0.5, 0, 0.5, 0.5, 0, 0.5, 0.5, 0, -0.5, -0.5, 0, -0.5, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, v, u, v, u, 0, 0, 0]);
  const bytes = new Uint8Array(numbers.byteLength + 12); bytes.set(new Uint8Array(numbers.buffer)); bytes.set(new Uint8Array(new Uint16Array([0, 1, 2, 0, 2, 3]).buffer), numbers.byteLength);
  const accessor = (byteOffset, type, more = {}) => ({ bufferView: 0, byteOffset, componentType: 5126, count: 4, type, ...more });
  const document = {
    asset: { version: '2.0', generator: 'OpenAEC Library', copyright: 'OpenAEC Foundation, CC BY 4.0' },
    ...(clear ? { extensionsUsed: ['KHR_materials_transmission', 'KHR_materials_ior'] } : {}),
    scene: 0, scenes: [{ nodes: [0] }], nodes: [{ mesh: 0, name }], meshes: [{ name, primitives: [{ attributes: { POSITION: 0, NORMAL: 1, TEXCOORD_0: 2 }, indices: 3, material: 0 }] }],
    materials: [{
      name, pbrMetallicRoughness: { baseColorTexture: { index: 0 }, metallicRoughnessTexture: { index: 1 }, metallicFactor: 1, roughnessFactor: 1 }, normalTexture: { index: 2 },
      ...(clear ? { extensions: { KHR_materials_transmission: { transmissionFactor: n(clear) }, KHR_materials_ior: { ior: 1.5 } } } : {}),
      extras: { id, source: 'https://open-aec.com/library/materials/', sizeMillimetres: size.map(n) },
    }],
    textures: [0, 1, 2].map((source) => ({ sampler: 0, source })), samplers: [{ magFilter: 9729, minFilter: 9987, wrapS: 10497, wrapT: 10497 }], images: [names.colour, names.packed, names.normal].map((uri) => ({ uri })),
    accessors: [accessor(0, 'VEC3', { min: [-0.5, 0, -0.5], max: [0.5, 0, 0.5] }), accessor(48, 'VEC3'), accessor(96, 'VEC2'), { bufferView: 1, componentType: 5123, count: 6, type: 'SCALAR' }],
    bufferViews: [{ buffer: 0, byteOffset: 0, byteLength: 128, target: 34962 }, { buffer: 0, byteOffset: 128, byteLength: 12, target: 34963 }],
    buffers: [{ byteLength: 140, uri: `data:application/octet-stream;base64,${btoa(String.fromCharCode(...bytes))}` }],
  };
  return `${JSON.stringify(document, null, 1)}\n`;
}
