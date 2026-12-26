// Calculates pictures of materials beside the page, so that it keeps answering.
import { bake, ball } from '../core/texture.js';
import { gltf, mapNames, materialX } from '../core/material-files.js';
import { zip } from '../core/zip.js';

const png = async (bytes, width, height) => {
  const canvas = new OffscreenCanvas(width, height); canvas.getContext('2d').putImageData(new ImageData(bytes, width, height), 0, 0);
  return new Uint8Array(await (await canvas.convertToBlob({ type: 'image/png' })).arrayBuffer());
};
const JOBS = {
  ball: ({ look, pixels }) => { const bytes = ball(look, pixels); return [{ bytes }, [bytes.buffer]]; },
  maps: ({ look, pixels }) => { const maps = bake(look, pixels, true); return [maps, ['colour', 'normal', 'roughness', 'relief'].map((k) => maps[k].buffer)]; },
  async files({ id, name, look, pixels, more }) {
    const maps = bake(look, pixels, pixels <= 1024); const names = mapNames(id);
    const packed = new Uint8ClampedArray(maps.roughness); const metal = Math.round((look.metallic ?? 0) * 255); for (let k = 0; k < packed.length; k += 4) { packed[k] = 255; packed[k + 2] = metal; }
    const files = []; for (const [key, bytes] of [['colour', maps.colour], ['normal', maps.normal], ['roughness', maps.roughness], ['relief', maps.relief], ['packed', packed]]) files.push({ name: names[key], bytes: await png(bytes, maps.width, maps.height) });
    files.push({ name: `${id}.mtlx`, bytes: materialX(id, name, look, maps.size, maps.depth) }, { name: `${id}.gltf`, bytes: gltf(id, name, look, maps.size) }, ...more);
    const bytes = zip(files); return [{ bytes }, [bytes.buffer]];
  },
};
self.onmessage = async ({ data }) => {
  try { const [result, move] = await JOBS[data.job](data); self.postMessage({ key: data.key, result }, move); } catch (error) { self.postMessage({ key: data.key, error: String(error?.message ?? error) }); }
};
