// The list of all components is large and the server sends it as it is. Next to it stands a packed copy,
// about a tenth of the size, that the browser unpacks itself.

const asked = async (url, options) => { const answer = await fetch(url, options); if (!answer.ok) throw new Error(`${answer.status} ${url}`); return answer; };

/** Reads a JSON file by its packed copy, or the file itself where that copy or the unpacking is not there. */
export async function readPacked(url, options) {
  if (typeof DecompressionStream === 'function') {
    try {
      const blob = await (await asked(`${url}.gz`, options)).blob();
      const [a, b] = new Uint8Array(await blob.slice(0, 2).arrayBuffer());
      // A server can also unpack it on the way.
      const stream = a === 0x1f && b === 0x8b ? blob.stream().pipeThrough(new DecompressionStream('gzip')) : blob.stream();
      return await new Response(stream).json();
    } catch { /* Then the file itself. */ }
  }
  return (await asked(url, options)).json();
}
