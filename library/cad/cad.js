// IFCCAD viewer: reads an IFCX document with IFCCAD drawings and draws one
// layout on a canvas. Text from the file only reaches the page as text.
import { flatten, read } from './ifccad.js';
import { SPOKEN, locale, named, tr } from '../i18n.js';
import { linesOver } from '../core/hatch.js';

const $ = (id) => document.getElementById(id);
const canvas = $('sheet');
const stage = $('stage');
const context = canvas.getContext('2d');
const number = new Intl.NumberFormat(locale);

let model = null; // the parsed document
let drawing = null; // primitives of the chosen layout
const hidden = new Set(); // layer paths switched off
const view = { scale: 1, x: 0, y: 0 };
let dark = false;

function el(tag, attributes = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (name.startsWith('on')) element.addEventListener(name.slice(2), value);
    else if (name in element && typeof value !== 'string') element[name] = value;
    else element.setAttribute(name, SPOKEN.has(name) ? tr(value) : value);
  }
  element.append(...children.map(tr));
  return element;
}

/** A colour that shows on the current background: the foreground colour, or a too pale or too dark one, is replaced. */
function colourOf(rgb) {
  const ink = dark ? [235, 235, 238] : [42, 42, 50];
  if (!rgb) return ink;
  const light = (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255;
  if (!dark && light > 0.82) return rgb.map((v) => Math.round(v * 0.55));
  if (dark && light < 0.2) return rgb.map((v) => Math.round(v + (255 - v) * 0.6));
  return rgb;
}
/** Whether an item lies on an area that was filled before it; then its colour does not depend on the background. */
function onFill(item) {
  item.over ??= drawing.items.slice(0, drawing.items.indexOf(item)).some((other) => {
    if (other.kind !== 'fill' || other.alpha !== 1) return false;
    const points = other.paths.flatMap((p) => p.points);
    other.box ??= [0, 1].map((k) => [Math.min(...points.map((p) => p[k])), Math.max(...points.map((p) => p[k]))]);
    const at = item.at ?? item.paths[0].points[0];
    return other.box.every(([from, to], k) => at[k] >= from && at[k] <= to);
  });
  return item.over;
}
const css = (rgb, alpha = 1) => `rgba(${rgb.join(',')},${alpha})`;

function paint() {
  const ratio = Math.min(window.devicePixelRatio || 1, 2);
  const [width, height] = [stage.clientWidth, stage.clientHeight];
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  context.setTransform(ratio, 0, 0, ratio, 0, 0);
  context.clearRect(0, 0, width, height);
  if (!drawing) return;
  const sx = (x) => x * view.scale + view.x;
  const sy = (y) => -y * view.scale + view.y;
  context.lineJoin = 'round';
  context.lineCap = 'round';
  for (const item of drawing.items) {
    if (hidden.has(item.layer)) continue;
    let colour = colourOf(item.rgb);
    if (item.rgb && colour !== item.rgb && ((item.kind === 'fill' && item.alpha === 1) || onFill(item))) colour = item.rgb;
    if (item.kind === 'text') {
      const size = item.height * view.scale;
      if (size < 3) continue;
      context.save();
      context.translate(sx(item.at[0]), sy(item.at[1]));
      context.rotate(-item.angle);
      context.font = `${size}px Inter, system-ui, sans-serif`;
      context.textBaseline = item.baseline;
      context.textAlign = item.align;
      context.fillStyle = css(colour);
      item.lines.forEach((line, i) => context.fillText(line, 0, i * size * 1.35));
      context.restore();
      continue;
    }
    context.beginPath();
    for (const path of item.paths) {
      path.points.forEach(([x, y], i) => (i ? context.lineTo(sx(x), sy(y)) : context.moveTo(sx(x), sy(y))));
      if (path.closed) context.closePath();
    }
    if (item.kind === 'pattern') {
      // Hatch lines over what is in view of the area, clipped to the area.
      const xs = item.paths.flatMap((p) => p.points.map((q) => q[0]));
      const ys = item.paths.flatMap((p) => p.points.map((q) => q[1]));
      const box = {
        x0: Math.max(Math.min(...xs), (0 - view.x) / view.scale), x1: Math.min(Math.max(...xs), (width - view.x) / view.scale),
        y0: Math.max(Math.min(...ys), (view.y - height) / view.scale), y1: Math.min(Math.max(...ys), view.y / view.scale),
      };
      const spacing = Math.min(...item.families.map((f) => f.spacing)) * view.scale;
      if (box.x1 > box.x0 && box.y1 > box.y0) {
        context.save();
        context.clip('evenodd');
        if (spacing < 2.5) {
          // Too fine to tell the lines apart: a tint instead.
          context.fillStyle = css(colour, 0.25);
          context.fillRect(sx(box.x0), sy(box.y1), (box.x1 - box.x0) * view.scale, (box.y1 - box.y0) * view.scale);
        } else {
          context.beginPath();
          for (const [[x1, y1], [x2, y2]] of linesOver(item.families, box)) { context.moveTo(sx(x1), sy(y1)); context.lineTo(sx(x2), sy(y2)); }
          context.strokeStyle = css(colour);
          context.lineWidth = 0.7;
          context.stroke();
        }
        context.restore();
      }
    } else if (item.kind === 'fill') {
      context.fillStyle = css(colour, item.alpha);
      context.fill('evenodd');
    } else {
      context.strokeStyle = css(colour);
      // Line weight in millimetres on paper; never thinner than a hairline.
      context.lineWidth = Math.max(0.7, Math.min(4, (item.weight ?? 0.25) * 3));
      context.stroke();
    }
  }
}
let waiting = false;
const redraw = () => { if (!waiting) { waiting = true; requestAnimationFrame(() => { waiting = false; paint(); }); } };

function fit() {
  if (!drawing?.bounds) return;
  const [width, height] = [stage.clientWidth, stage.clientHeight];
  const { x0, y0, x1, y1 } = drawing.bounds;
  const scale = 0.92 * Math.min(width / Math.max(x1 - x0, 1e-9), height / Math.max(y1 - y0, 1e-9));
  view.scale = Number.isFinite(scale) && scale > 0 ? scale : 1;
  view.x = width / 2 - ((x0 + x1) / 2) * view.scale;
  view.y = height / 2 + ((y0 + y1) / 2) * view.scale;
  redraw();
}
function zoomBy(factor, x = stage.clientWidth / 2, y = stage.clientHeight / 2) {
  view.x = x - (x - view.x) * factor;
  view.y = y - (y - view.y) * factor;
  view.scale *= factor;
  redraw();
}

function showLayout(path) {
  drawing = flatten(model, path);
  hidden.clear();
  for (const layer of drawing.layers) if (layer.visible === false) hidden.add(layer.path);
  $('layers').replaceChildren(...drawing.layers.map((layer) => el('li', {}, el('label', {},
    el('input', { type: 'checkbox', checked: !hidden.has(layer.path), onchange: (event) => { hidden[event.target.checked ? 'delete' : 'add'](layer.path); redraw(); } }),
    el('i', { style: `background:${css(layer.rgb ?? [42, 42, 50])}` }),
    el('span', {}, layer.name),
    el('small', {}, number.format(layer.count))))));
  const skipped = Object.entries(drawing.skipped);
  $('facts').replaceChildren(
    el('dt', {}, 'Objecten'), el('dd', {}, number.format(drawing.count)),
    el('dt', {}, 'Eenheid'), el('dd', {}, drawing.unit ?? 'onbekend'),
    ...(drawing.bounds ? [el('dt', {}, 'Afmeting'), el('dd', {}, `${number.format(Math.round(drawing.bounds.x1 - drawing.bounds.x0))} x ${number.format(Math.round(drawing.bounds.y1 - drawing.bounds.y0))}`)] : []),
    ...(skipped.length ? [el('dt', {}, 'Niet getekend'), el('dd', {}, skipped.map(([kind, n]) => `${kind} (${number.format(n)})`).join(', '))] : []),
  );
  fit();
}

function open(text, name, wanted) {
  try {
    model = read(JSON.parse(text));
  } catch (error) {
    model = null; drawing = null; redraw();
    $('status').className = 'found problem';
    $('status').textContent = tr(`${name} kan niet gelezen worden: ${error.message}`);
    return;
  }
  const select = $('layout');
  select.replaceChildren(...model.layouts.map((l) => el('option', { value: l.path }, l.label)));
  select.disabled = model.layouts.length < 2;
  const first = model.layouts.find((l) => wanted && l.path.includes(wanted)) ?? model.layouts[0];
  $('status').className = 'found';
  if (!first) {
    drawing = null; redraw();
    $('status').textContent = tr(`${name} bevat geen IFCCAD-tekening.`);
    return;
  }
  select.value = first.path;
  $('status').textContent = tr(`${name}: ${number.format(model.layouts.length)} ${model.layouts.length === 1 ? 'tekening' : 'tekeningen'}.`);
  showLayout(first.path);
}
const openFile = async (file) => open(await file.text(), file.name);

$('file').addEventListener('change', (event) => { const [file] = event.target.files; if (file) openFile(file); });
$('layout').addEventListener('change', (event) => showLayout(event.target.value));
$('zoom-in').addEventListener('click', () => zoomBy(1.4));
$('zoom-out').addEventListener('click', () => zoomBy(1 / 1.4));
$('fit').addEventListener('click', fit);
$('ground').addEventListener('click', (event) => {
  dark = !dark;
  stage.classList.toggle('dark', dark);
  event.target.setAttribute('aria-pressed', String(dark));
  redraw();
});
for (const name of ['dragenter', 'dragover']) stage.addEventListener(name, (event) => { event.preventDefault(); stage.classList.add('over'); });
for (const name of ['dragleave', 'drop']) stage.addEventListener(name, () => stage.classList.remove('over'));
stage.addEventListener('drop', (event) => { event.preventDefault(); const [file] = event.dataTransfer.files; if (file) openFile(file); });

const pointers = new Map();
const spread = () => { const [a, b] = [...pointers.values()]; return Math.hypot(a.x - b.x, a.y - b.y); };
canvas.addEventListener('pointerdown', (event) => { canvas.setPointerCapture(event.pointerId); pointers.set(event.pointerId, { x: event.offsetX, y: event.offsetY }); });
for (const name of ['pointerup', 'pointercancel']) canvas.addEventListener(name, (event) => pointers.delete(event.pointerId));
canvas.addEventListener('pointermove', (event) => {
  if (!pointers.has(event.pointerId)) return;
  const before = pointers.size === 2 ? spread() : 0;
  const old = pointers.get(event.pointerId);
  pointers.set(event.pointerId, { x: event.offsetX, y: event.offsetY });
  if (pointers.size === 2) {
    const [a, b] = [...pointers.values()];
    if (before > 0) zoomBy(spread() / before, (a.x + b.x) / 2, (a.y + b.y) / 2);
  } else {
    view.x += event.offsetX - old.x;
    view.y += event.offsetY - old.y;
    redraw();
  }
});
canvas.addEventListener('wheel', (event) => {
  event.preventDefault();
  zoomBy(Math.exp(-event.deltaY * (event.deltaMode ? 0.05 : 0.0015)), event.offsetX, event.offsetY);
}, { passive: false });
canvas.addEventListener('dblclick', fit);
canvas.addEventListener('keydown', (event) => {
  const step = { ArrowLeft: [40, 0], ArrowRight: [-40, 0], ArrowUp: [0, 40], ArrowDown: [0, -40] }[event.key];
  const factor = { '+': 1.25, '=': 1.25, '-': 0.8 }[event.key];
  if (!step && !factor && event.key !== '0') return;
  event.preventDefault();
  if (step) { view.x += step[0]; view.y += step[1]; redraw(); } else if (factor) zoomBy(factor); else fit();
});
new ResizeObserver(redraw).observe(stage);

// A file of this site can be opened by its address: ?file=../api/v1/...&drawing=<part of a path>.
const query = new URLSearchParams(window.location.search);
if (query.get('file')) {
  const address = new URL(query.get('file'), window.location.href);
  if (address.origin === window.location.origin) {
    $('status').textContent = tr('Tekening laden…');
    fetch(address).then((response) => (response.ok ? response.text() : Promise.reject(new Error(String(response.status)))))
      .then((text) => open(text, decodeURIComponent(address.pathname.split('/').slice(-3).join('/')), query.get('drawing')))
      .catch((error) => { $('status').className = 'found problem'; $('status').textContent = tr(`De tekening kan niet geladen worden (${error.message}).`); });
  }
}
