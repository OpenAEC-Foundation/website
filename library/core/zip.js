// A plain zip of a few files, without compression: pictures in it are compressed already.
const TABLE = Uint32Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k += 1) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; });
export function crc32(bytes) { let c = 0xffffffff; for (const b of bytes) c = TABLE[(c ^ b) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }

/** The bytes of a zip with these files, as [{ name, bytes }]; `bytes` may also be a text. */
export function zip(files, when = new Date()) {
  const text = new TextEncoder(); const parts = []; const list = []; let at = 0;
  const time = (when.getHours() << 11) | (when.getMinutes() << 5) | (when.getSeconds() >> 1); const date = ((when.getFullYear() - 1980) << 9) | ((when.getMonth() + 1) << 5) | when.getDate();
  const put = (into, numbers, ...rest) => { const head = new DataView(new ArrayBuffer(numbers.reduce((n, [size]) => n + size, 0))); let p = 0; for (const [size, value] of numbers) { if (size === 2) head.setUint16(p, value, true); else head.setUint32(p, value, true); p += size; } into.push(new Uint8Array(head.buffer), ...rest); return p + rest.reduce((n, r) => n + r.length, 0); };
  for (const file of files) {
    const name = text.encode(file.name); const bytes = typeof file.bytes === 'string' ? text.encode(file.bytes) : file.bytes; const crc = crc32(bytes);
    // Version 2.0, names in UTF-8, stored.
    const common = [[2, 20], [2, 0x0800], [2, 0], [2, time], [2, date], [4, crc], [4, bytes.length], [4, bytes.length], [2, name.length], [2, 0]];
    const start = at; at += put(parts, [[4, 0x04034b50], ...common], name, bytes);
    put(list, [[4, 0x02014b50], [2, 20], ...common, [2, 0], [2, 0], [2, 0], [4, 0], [4, start]], name);
  }
  const size = list.reduce((n, p) => n + p.length, 0); put(list, [[4, 0x06054b50], [2, 0], [2, 0], [2, files.length], [2, files.length], [4, size], [4, at], [2, 0]]);
  const all = new Uint8Array(at + list.reduce((n, p) => n + p.length, 0)); let p = 0; for (const part of [...parts, ...list]) { all.set(part, p); p += part.length; } return all;
}
