// The sheet on which the outline of a surface and its openings are drawn: drag a corner, pull a new one
// out of the middle of a side, or set the whole outline point by point. Sizes are in millimetres.
import { areaOf, boundsOf, isSimple, rectangle, spansAt, tidied } from '../core/contour.js';

const NS = 'http://www.w3.org/2000/svg';
const make = (name, attributes = {}, ...children) => {
  const element = document.createElementNS(NS, name);
  for (const [key, value] of Object.entries(attributes)) if (key.startsWith('on')) element.addEventListener(key.slice(2), value); else element.setAttribute(key, value);
  element.append(...children.filter((c) => c !== null && c !== undefined));
  return element;
};
const STEP = 50;
const round = (v, step = STEP) => Math.round(v / step) * step;
const pathOf = (points) => `M${points.map(([x, y]) => `${x},${-y}`).join('L')}Z`;

/** Outlines to begin with, for a surface of the given size. */
export const SHAPES = {
  rectangle: () => null,
  corner: (l, w) => [[0, 0], [l, 0], [l, round(w * 0.5)], [round(l * 0.55), round(w * 0.5)], [round(l * 0.55), w], [0, w]],
  notch: (l, w) => [[0, 0], [l, 0], [l, w], [round(l * 0.65), w], [round(l * 0.65), round(w * 0.55)], [round(l * 0.35), round(w * 0.55)], [round(l * 0.35), w], [0, w]],
  gable: (l, w) => [[0, 0], [l, 0], [l, round(w * 0.6)], [round(l / 2), w], [0, round(w * 0.6)]],
  slanted: (l, w) => [[0, 0], [l, 0], [l, round(w * 0.6)], [0, w]],
};

/**
 * `change(shape)` gets { contour, openings } when something was changed, with the outline from 0 up;
 * `pick(i)` says which opening was touched. `draw(...)` shows what there is now.
 */
export function shapeEditor({ tr, number, change, pick }) {
  const svg = make('svg', { class: 'shape-sheet', role: 'group', 'aria-label': tr('Vorm van het vlak. Versleep de punten, of loop erlangs met Tab en verplaats ze met de pijltjestoetsen.') });
  let now = { points: rectangle(1000, 1000), own: false, openings: [], lines: null, upright: false };
  let chosen = null;
  let pen = null;
  let view = [0, 0, 1, 1];
  let unit = 1;

  const copy = () => ({ points: now.points.map((p) => [...p]), openings: now.openings.map((o) => ({ ...o })), own: now.own });
  function finish(next) {
    const points = tidied(next.points);
    if (!isSimple(points)) { render(); return; }
    // The outline starts at 0 again, and the openings go along.
    const [u, v] = boundsOf(points);
    change({ contour: next.own ? points.map(([x, y]) => [x - u, y - v]) : null, openings: next.openings.map((o) => ({ ...o, at: o.at - u, sill: o.sill - v })) });
  }
  const placeOf = (event) => { const m = svg.getScreenCTM(); return [(event.clientX - m.e) / m.a, -(event.clientY - m.f) / m.d]; };
  /** To the grid, or to the height or the line of another corner that is near. */
  function snapped([x, y], others, fine) {
    const near = (v, k) => { const o = others.map((p) => p[k]).sort((a, b) => Math.abs(a - v) - Math.abs(b - v))[0]; return o !== undefined && Math.abs(o - v) < 7 * unit ? o : round(v, fine ? 5 : STEP); };
    return [near(x, 0), near(y, 1)];
  }
  /** Follows the pointer from here until it is let go. */
  function follow(event, move, done) {
    event.preventDefault();
    event.stopPropagation();
    svg.setPointerCapture(event.pointerId);
    let moved = false;
    const onMove = (e) => { if (e.pointerId !== event.pointerId) return; moved = true; move(placeOf(e), e.shiftKey); };
    const stop = (e) => {
      if (e.pointerId !== event.pointerId) return;
      for (const [name, f] of [['pointermove', onMove], ['pointerup', stop], ['pointercancel', stop]]) svg.removeEventListener(name, f);
      done(moved && e.type === 'pointerup');
    };
    svg.addEventListener('pointermove', onMove);
    svg.addEventListener('pointerup', stop);
    svg.addEventListener('pointercancel', stop);
  }
  const ARROWS = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] };
  /** Arrow keys move, Delete takes away. */
  const keys = (move, remove) => (event) => {
    const way = ARROWS[event.key];
    if (way) { event.preventDefault(); const step = event.shiftKey ? 5 : STEP; move(way.map((v) => v * step)); }
    if (['Delete', 'Backspace'].includes(event.key)) { event.preventDefault(); remove(); }
  };

  function removeCorner(i) {
    if (now.points.length <= 3) return;
    const next = copy();
    next.points.splice(i, 1);
    next.own = true;
    chosen = null;
    finish(next);
  }
  function dragCorner(event, i, fresh) {
    const next = copy();
    if (fresh) next.points.splice(i, 0, placeOf(event));
    next.own = true;
    chosen = { corner: i };
    follow(event, (p, fine) => { next.points[i] = snapped(p, next.points.filter((_, k) => k !== i), fine); render(next); }, (moved) => (moved ? finish(next) : render()));
  }
  function dragOpening(event, i, resize) {
    pick(i);
    chosen = { opening: i };
    const next = copy();
    const o = next.openings[i];
    const [start, was] = [placeOf(event), { ...o }];
    const edges = [...next.points, ...next.openings.filter((_, k) => k !== i).flatMap((q) => [[q.at, q.sill], [q.at + q.width, q.sill + (q.round ? q.width : q.height)]])];
    follow(event, (p, fine) => {
      const [dx, dy] = [p[0] - start[0], p[1] - start[1]];
      if (resize && o.round) o.width = Math.max(50, round(was.width + 2 * dx, fine ? 5 : 10));
      else if (resize) { const [x, y] = snapped([was.at + was.width + dx, was.sill + was.height + dy], edges, fine); o.width = Math.max(50, x - o.at); o.height = Math.max(50, y - o.sill); } else {
        const [x, y] = snapped([was.at + dx, was.sill + dy], edges, fine);
        // Also its far side takes the line of a corner that is near.
        const [w, h] = [was.width, was.round ? was.width : was.height];
        const [x2, y2] = snapped([was.at + dx + w, was.sill + dy + h], edges, fine);
        o.at = edges.some((e) => e[0] === x2) ? x2 - w : x;
        o.sill = edges.some((e) => e[1] === y2) ? y2 - h : y;
      }
      if (resize && o.round) { o.at = was.at - (o.width - was.width) / 2; o.sill = was.sill - (o.width - was.width) / 2; }
      render(next);
    }, (moved) => (moved ? finish(next) : render()));
  }

  function frame(points, openings) {
    const all = [...points, ...openings.flatMap((o) => [[o.at, o.sill], [o.at + o.width, o.sill + (o.round ? o.width : o.height)]])];
    const [x0, y0, x1, y1] = boundsOf(all);
    const edge = Math.max(x1 - x0, y1 - y0) * 0.09 + 100;
    view = [x0 - edge, -y1 - edge, x1 - x0 + 2 * edge, y1 - y0 + 2 * edge];
    svg.setAttribute('viewBox', view.join(' '));
  }
  function render(next) {
    const shown = next ?? now;
    if (!next && !pen) frame(shown.points, shown.openings);
    const box = svg.getBoundingClientRect();
    unit = box.width ? Math.max(view[2] / box.width, view[3] / box.height) : view[2] / 700;
    const px = (v) => v * unit;
    const text = (x, y, value, more = {}) => make('text', { x, y: -y, 'font-size': px(12), 'text-anchor': 'middle', 'dominant-baseline': 'central', ...more }, value);
    const kids = [];
    // A grid of metres.
    const lines = [];
    for (let x = Math.ceil(view[0] / 1000) * 1000; x < view[0] + view[2]; x += 1000) lines.push(`M${x},${view[1]}v${view[3]}`);
    for (let y = Math.ceil(view[1] / 1000) * 1000; y < view[1] + view[3]; y += 1000) lines.push(`M${view[0]},${y}h${view[2]}`);
    kids.push(make('path', { class: 'shape-grid', d: lines.join('') }));
    if (pen) {
      const all = pen.at ? [...pen.points, pen.at] : pen.points;
      if (all.length) kids.push(make('path', { class: 'shape-pen', d: `M${all.map(([x, y]) => `${x},${-y}`).join('L')}` }));
      if (pen.at && pen.points.length) { const [a, b] = [pen.points.at(-1), pen.at]; kids.push(text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + px(12), number(Math.hypot(b[0] - a[0], b[1] - a[1]), 0))); }
      pen.points.forEach(([x, y], i) => kids.push(make('circle', { class: `shape-corner${i ? '' : ' first'}`, cx: x, cy: -y, r: px(i ? 5 : 8) })));
      if (pen.at) kids.push(make('circle', { class: 'shape-more', cx: pen.at[0], cy: -pen.at[1], r: px(4) }));
      const again = svg.contains(document.activeElement);
      svg.replaceChildren(...kids);
      if (again) svg.focus();
      return;
    }
    const { points, openings } = shown;
    const fine = !next || isSimple(tidied(points));
    kids.push(make('path', { class: `shape-area${fine ? '' : ' wrong'}`, d: pathOf(points) }));
    // Where one element ends and the next begins.
    if (now.lines && !next) {
      const d = [];
      const [x0, y0, x1, y1] = boundsOf(points);
      const turned = points.map(([x, y]) => [y, x]);
      const { u, v } = now.lines;
      if (v && (y1 - y0) / v < 80) for (let y = v; y < y1 - 1; y += v) for (const [a, b] of spansAt(points, y + 0.01)) d.push(`M${a},${-y}H${b}`);
      if (u && (x1 - x0) / u < 80) for (let x = u; x < x1 - 1; x += u) for (const [a, b] of spansAt(turned, x + 0.01)) d.push(`M${x},${-a}V${-b}`);
      kids.push(make('path', { class: 'shape-lines', d: d.join('') }));
    }
    openings.forEach((o, i) => {
      const [w, h] = [o.width, o.round ? o.width : o.height];
      const [cx, cy] = [o.at + w / 2, o.sill + h / 2];
      const held = chosen?.opening === i;
      const remove = () => { const n = copy(); n.openings.splice(i, 1); chosen = null; finish(n); };
      kids.push(make('g', { class: `shape-hole${held ? ' held' : ''}`, tabindex: '0', role: 'button', 'data-key': `o${i}`, 'aria-label': `${tr('Sparing')} ${i + 1}: ${number(o.at, 0)}, ${number(o.sill, 0)} mm`,
        onpointerdown: (e) => dragOpening(e, i, false), onfocus: () => { pick(i); },
        onkeydown: keys(([x, y]) => { const n = copy(); n.openings[i].at += x; n.openings[i].sill += y; chosen = { opening: i }; finish(n); }, remove) },
      o.round ? make('circle', { cx, cy: -cy, r: w / 2 }) : make('rect', { x: o.at, y: -(o.sill + h), width: w, height: h }),
      text(cx, cy, String(i + 1), { class: 'shape-number' })));
      if (held) kids.push(text(cx, o.sill - px(12), o.round ? `Ø ${number(w, 0)}` : `${number(w, 0)} × ${number(h, 0)}`));
      const grip = o.round ? [o.at + w, cy] : [o.at + w, o.sill + h];
      kids.push(make('rect', { class: 'shape-grip', x: grip[0] - px(5), y: -grip[1] - px(5), width: px(10), height: px(10), onpointerdown: (e) => dragOpening(e, i, true) }));
    });
    const outward = areaOf(points) < 0 ? -1 : 1;
    points.forEach((a, i) => {
      const b = points[(i + 1) % points.length];
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (l < px(26)) return;
      const n = [((b[1] - a[1]) / l) * outward, ((a[0] - b[0]) / l) * outward];
      const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
      const angle = (() => { let t = (-Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI; if (t > 90.01) t -= 180; else if (t <= -89.99) t += 180; return t; })();
      const [tx, ty] = [m[0] + n[0] * px(17), m[1] + n[1] * px(17)];
      kids.push(text(tx, ty, number(l, 0), { transform: `rotate(${angle} ${tx} ${-ty})` }));
      if (!next && l > px(60)) kids.push(make('circle', { class: 'shape-more', cx: m[0], cy: -m[1], r: px(5), onpointerdown: (e) => dragCorner(e, i + 1, true) }, make('title', {}, tr('Sleep om hier een punt te maken'))));
    });
    points.forEach(([x, y], i) => kids.push(make('circle', { class: `shape-corner${chosen?.corner === i ? ' held' : ''}`, cx: x, cy: -y, r: px(7), tabindex: '0', role: 'button', 'data-key': `p${i}`, 'aria-label': `${tr('Punt')} ${i + 1}: ${number(x, 0)}, ${number(y, 0)} mm`,
      onpointerdown: (e) => dragCorner(e, i, false), ondblclick: () => removeCorner(i),
      onkeydown: keys(([dx, dy]) => { const n = copy(); n.points[i] = [n.points[i][0] + dx, n.points[i][1] + dy]; n.own = true; chosen = { corner: i }; finish(n); }, () => removeCorner(i)) })));
    // The same handle keeps the keyboard after the sheet is drawn again.
    const key = svg.contains(document.activeElement) ? document.activeElement.dataset.key : null;
    svg.replaceChildren(...kids);
    if (key) svg.querySelector(`[data-key="${key}"]`)?.focus();
  }

  svg.addEventListener('pointermove', (event) => { if (pen) { pen.at = snapped(placeOf(event), pen.points, event.shiftKey); render(); } });
  svg.addEventListener('pointerdown', (event) => {
    if (!pen) { chosen = null; pick(null); render(); return; }
    const p = snapped(placeOf(event), pen.points, event.shiftKey);
    const [first] = pen.points;
    if (pen.points.length > 2 && Math.hypot(p[0] - first[0], p[1] - first[1]) < 12 * unit) { close(); return; }
    pen.points.push(p);
    render();
  });
  svg.addEventListener('keydown', (event) => { if (!pen) return; if (event.key === 'Escape') stop(); if (event.key === 'Enter') close(); });
  function close() {
    const points = tidied(pen.points);
    if (!isSimple(points)) return false;
    const { done } = pen;
    pen = null;
    done();
    finish({ points, openings: [], own: true });
    return true;
  }
  function stop() { const done = pen?.done; pen = null; done?.(); render(); }
  new ResizeObserver(() => { if (svg.isConnected) render(); }).observe(svg);

  return {
    element: svg,
    draw(next) { now = next; if (chosen?.opening >= next.openings.length || chosen?.corner >= next.points.length) chosen = null; render(); },
    hold(i) { chosen = i === null ? null : { opening: i }; render(); },
    /** Set a new outline point by point; `done` is called when it is ready or given up. */
    pen(done) { pen = { points: [], at: null, done }; svg.setAttribute('tabindex', '-1'); render(); svg.focus(); },
    close, stop,
    get drawing() { return Boolean(pen); },
  };
}
