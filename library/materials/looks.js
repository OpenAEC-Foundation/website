// Pictures of materials: a few workers calculate them, the latest question first.
const waiting = []; const open = new Map(); let next = 0; let workers = null;

function begin() {
  const count = Math.max(1, Math.min(4, (navigator.hardwareConcurrency ?? 2) - 1));
  workers = Array.from({ length: count }, () => {
    const worker = new Worker(new URL('baker.js', import.meta.url), { type: 'module' }); const own = { worker, busy: null };
    const end = (act) => { const job = open.get(own.busy); open.delete(own.busy); own.busy = null; if (job) act(job); work(); };
    worker.onmessage = ({ data }) => end((job) => (data.error ? job.no(new Error(data.error)) : job.ok(data.result)));
    worker.onerror = (event) => { event.preventDefault(); end((job) => job.no(new Error(event.message || 'worker'))); };
    return own;
  });
}
function work() { for (const own of workers) if (own.busy === null && waiting.length) { const job = waiting.pop(); own.busy = job.key; open.set(job.key, job); own.worker.postMessage({ ...job.ask, key: job.key }); } }
export function ask(question) {
  if (!workers) begin();
  return new Promise((ok, no) => { next += 1; waiting.push({ key: next, ask: question, ok, no }); work(); });
}

const balls = new Map();
const ballOf = (id, look, pixels) => { const key = `${id} ${pixels}`; if (!balls.has(key)) balls.set(key, ask({ job: 'ball', look, pixels }).then(({ bytes }) => new ImageData(bytes, pixels, pixels))); return balls.get(key); };
const seen = new IntersectionObserver((entries) => { for (const { target, isIntersecting } of entries) if (isIntersecting) { seen.unobserve(target); target.draw(); } }, { rootMargin: '200px' });

/** A canvas with the ball of a look; it is drawn when it comes into sight, or at once. */
export function ballView(id, look, label, pixels = 220, now = false) {
  const canvas = document.createElement('canvas'); canvas.width = pixels; canvas.height = pixels; canvas.className = look.opacity < 1 ? 'ball clear' : 'ball'; canvas.setAttribute('role', 'img'); canvas.setAttribute('aria-label', label);
  canvas.draw = () => ballOf(id, look, pixels).then((image) => canvas.getContext('2d').putImageData(image, 0, 0), () => canvas.classList.add('failed'));
  if (now) canvas.draw(); else seen.observe(canvas);
  return canvas;
}
/** A canvas with a map from `bake`. */
export function mapView(bytes, width, height, label) {
  const canvas = document.createElement('canvas'); canvas.width = width; canvas.height = height; canvas.setAttribute('role', 'img'); canvas.setAttribute('aria-label', label);
  canvas.getContext('2d').putImageData(new ImageData(bytes, width, height), 0, 0); return canvas;
}
