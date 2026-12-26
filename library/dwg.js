// Loads the module that writes DWG when the first file is asked for, and hands it the commands of
// core/export.js. The module is made from tools/library/dwg.
let loading = null;

async function load() {
  const answer = await fetch(new URL('dwg.wasm', import.meta.url));
  if (!answer.ok) throw new Error(`dwg.wasm: ${answer.status}`);
  return moduleOf(await answer.arrayBuffer());
}

/** The functions of the module. It only asks the page for a clock; the rest it names is never used. */
export async function moduleOf(bytes) {
  const compiled = await WebAssembly.compile(bytes);
  const imports = {};
  for (const { module, name, kind } of WebAssembly.Module.imports(compiled)) {
    if (kind === 'function') (imports[module] ??= {})[name] = /_throw_/.test(name) ? () => { throw new Error('The drawing cannot be written'); }
      : /_now_/.test(name) ? () => performance.now() : /_performance_|_static_accessor_/.test(name) ? () => 1 : () => 0;
  }
  return (await WebAssembly.instantiate(compiled, imports)).exports;
}

/** The DWG file for a list of commands, as bytes. */
export function write({ memory, room, draw }, commands) {
  const text = new TextEncoder().encode(commands);
  const at = room(text.length);
  new Uint8Array(memory.buffer).set(text, at);
  const answer = draw(at, text.length);
  const size = new DataView(memory.buffer).getUint32(answer + 1, true);
  const body = new Uint8Array(memory.buffer).slice(answer + 5, answer + 5 + size);
  if (!new Uint8Array(memory.buffer)[answer]) throw new Error(new TextDecoder().decode(body));
  return body;
}

export async function dwg(commands) {
  loading ??= load().catch((error) => { loading = null; throw error; });
  try {
    return write(await loading, commands);
  } catch (error) {
    // After a failure inside, the module starts afresh.
    loading = null;
    throw error;
  }
}
