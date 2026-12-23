// Drawing symbols. A symbol is a list of marks in its own box, with y down:
//   line { points, closed?, width, dash?, colour? }
//   area { loops, colour? }           the second loop and further cut holes
//   text { text, at, height, align, middle?, bold?, colour? }
// Everything that draws a symbol (page, SVG, IFCCAD) works on those marks.
// No page and no files here, so the same code runs in a browser and in a test.

const tidy = (v, digits = 2) => { const r = Math.round(v * 10 ** digits) / 10 ** digits; return Object.is(r, -0) ? 0 : r; };
const point = ([x, y]) => [tidy(x), tidy(y)];
const STEP = Math.PI / 24;
const BLACK = [0, 0, 0];

/** Points on an arc of a circle or an ellipse. */
export function arc(cx, cy, rx, ry, from = 0, sweep = 2 * Math.PI, turn = 0) {
  const steps = Math.max(2, Math.ceil(Math.abs(sweep) / STEP));
  const [c, s] = [Math.cos(turn), Math.sin(turn)];
  return Array.from({ length: steps + 1 }, (_, i) => {
    const t = from + (sweep * i) / steps;
    const [x, y] = [rx * Math.cos(t), ry * Math.sin(t)];
    return [cx + c * x - s * y, cy + s * x + c * y];
  });
}

/* ---- hatches ---------------------------------------------------------- */

const inside = (loops, [x, y]) => loops.reduce((odd, loop) => {
  let hit = odd;
  for (let i = 0, j = loop.length - 1; i < loop.length; j = i, i += 1) {
    const [[x1, y1], [x2, y2]] = [loop[i], loop[j]];
    if ((y1 > y) !== (y2 > y) && x < ((x2 - x1) * (y - y1)) / (y2 - y1) + x1) hit = !hit;
  }
  return hit;
}, false);

/** The lines of a hatch within loops. A family is { angle, base, offset: [along, across], dashes }; dashes [0] are dots. */
export function hatchMarks(families, loops, { scale = 1, width = 0.4, colour } = {}) {
  const all = loops.flat();
  const marks = [];
  const tint = colour ? { colour } : {};
  for (const { angle, base = [0, 0], offset, dashes = [] } of families) {
    const t = (-angle * Math.PI) / 180; // y runs down
    const [u, v] = [[Math.cos(t), Math.sin(t)], [Math.sin(t), -Math.cos(t)]];
    const origin = [base[0] * scale, -base[1] * scale];
    const along = ([x, y]) => (x - origin[0]) * u[0] + (y - origin[1]) * u[1];
    const across = ([x, y]) => (x - origin[0]) * v[0] + (y - origin[1]) * v[1];
    const at = (a, b) => [origin[0] + a * u[0] + b * v[0], origin[1] + a * u[1] + b * v[1]];
    const step = Math.abs(offset[1]) * scale;
    if (!(step > 0)) continue;
    const range = all.map(across);
    for (let k = Math.ceil(Math.min(...range) / step); k * step <= Math.max(...range); k += 1) {
      const b = k * step + 1e-7;
      const cuts = loops.flatMap((loop) => loop.flatMap((p, i) => {
        const q = loop[(i + 1) % loop.length];
        const [bp, bq] = [across(p), across(q)];
        return (bp > b) === (bq > b) ? [] : [along(p) + ((along(q) - along(p)) * (b - bp)) / (bq - bp)];
      })).sort((p, q) => p - q);
      for (let i = 0; i + 1 < cuts.length; i += 2) {
        const [from, to] = [cuts[i], cuts[i + 1]];
        const shift = k * (offset[0] ?? 0) * scale;
        const lengths = dashes.map((d) => Math.abs(d) * scale);
        const period = lengths.length === 1 && !lengths[0] ? Math.abs(offset[0] || offset[1]) * scale : lengths.reduce((n, d) => n + d, 0) * (lengths.length % 2 ? 2 : 1);
        if (!dashes.length || !(period > 0)) marks.push({ kind: 'line', points: [at(from, b), at(to, b)].map(point), width, ...tint });
        else if (lengths.length === 1 && !lengths[0]) {
          for (let a = Math.ceil((from - shift) / period) * period + shift; a <= to; a += period) marks.push({ kind: 'area', loops: [arc(...at(a, b), width, width).filter((_, n) => n % 8 === 0).map(point)], ...tint });
        } else {
          for (let start = Math.floor((from - shift) / period) * period + shift; start < to; start += period) {
            const [x, y] = [Math.max(start, from), Math.min(start + lengths[0], to)];
            if (y > x) marks.push({ kind: 'line', points: [at(x, b), at(y, b)].map(point), width, ...tint });
          }
        }
      }
    }
  }
  return marks;
}

/** The triangle wave of insulation, over the height of a loop. */
function waveMarks(loop) {
  const xs = loop.map((p) => p[0]); const ys = loop.map((p) => p[1]);
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const step = Math.max((y1 - y0) / Math.tan(Math.PI / 3), 0.5);
  const reach = ((y1 - y0) / 2) * 0.92;
  const marks = [];
  for (let x = x0 - step, side = -1; x < x1; x += step, side = -side) {
    let [p, q] = [[x, (y0 + y1) / 2 + side * reach], [x + step, (y0 + y1) / 2 - side * reach]];
    const on = (edge) => [edge, p[1] + ((q[1] - p[1]) * (edge - p[0])) / (q[0] - p[0])];
    if (q[0] <= x0) continue;
    const [a, b] = [p[0] < x0 ? on(x0) : p, q[0] > x1 ? on(x1) : q];
    if (inside([loop], [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2])) marks.push({ kind: 'line', points: [a, b].map(point), width: 0.4 });
  }
  return marks;
}

/* ---- components ------------------------------------------------------- */

const PATTERNS = {
  'diagonal-left': [{ angle: 45, offset: [0, 10] }],
  'wood-grain': [{ angle: 0, offset: [0, 5] }, { angle: 0, base: [0, 2], offset: [0, 12], dashes: [15, -8] }],
};
const rgb = (colour) => {
  const hex = /^#([0-9a-f]{6})$/i.exec(colour ?? '')?.[1];
  return hex ? [0, 2, 4].map((i) => parseInt(hex.slice(i, i + 2), 16)) : null;
};

/** The drawing commands of a component as marks. */
export function marksOf(commands, basic = 1) {
  const tinted = (colour) => { const own = rgb(colour); return own && own.some(Boolean) ? { colour: own } : {}; };
  const xy = (p) => point([p.x, p.y]);
  return commands.filter(Boolean).flatMap((c) => {
    const width = tidy(c.lineWidth ?? basic * (c.lineWidthFactor > 0 ? c.lineWidthFactor : 1));
    const dash = Array.isArray(c.dash) && c.dash.length ? { dash: c.dash.map((d) => tidy(d)) } : {};
    if (c.kind === 'line') return [{ kind: 'line', points: [point([c.x1, c.y1]), point([c.x2, c.y2])], width, ...dash }];
    if (c.kind === 'circle') return [{ kind: 'line', points: arc(c.cx, c.cy, c.r, c.r).slice(0, -1).map(point), closed: true, width }];
    if (c.kind === 'arc') {
      const turn = 2 * Math.PI;
      let sweep = c.a1 - c.a0;
      if (Math.abs(sweep) >= turn) sweep = c.ccw ? -turn : turn;
      else sweep = c.ccw ? -((((-sweep) % turn) + turn) % turn) : ((sweep % turn) + turn) % turn;
      return [{ kind: 'line', points: arc(c.cx, c.cy, c.r, c.r, c.a0, sweep).map(point), width, ...dash }];
    }
    if (c.kind === 'polyline') {
      const points = (c.points ?? []).map(xy);
      if (points.length < 2) return [];
      return [...(c.fill ? [{ kind: 'area', loops: [points], ...tinted(c.fill) }] : []), { kind: 'line', points, ...(c.close ? { closed: true } : {}), width, ...dash }];
    }
    if (c.kind === 'rings') {
      const loops = c.loops.filter((l) => l?.length > 2).map((l) => l.map(xy));
      return [...(c.fill ? [{ kind: 'area', loops }] : []), ...(c.stroke === false ? [] : loops.map((points) => ({ kind: 'line', points, closed: true, width })))];
    }
    if (c.kind === 'hatch') {
      const loops = c.loops.map((l) => l.map(xy));
      if (c.pattern === 'solid') return [{ kind: 'area', loops, ...tinted(c.color) }];
      const families = PATTERNS[c.pattern];
      if (!families) throw new Error(`unknown hatch ${c.pattern}`);
      return hatchMarks(families.map((f) => ({ ...f, angle: f.angle + (c.angle ?? 0) })), loops, { scale: (c.scale ?? 100) / 100, ...tinted(c.color) });
    }
    if (c.kind === 'zigzag') return [...(c.bg ? [{ kind: 'area', loops: [c.loop.map(xy)], ...(rgb(c.bg) ? { colour: rgb(c.bg) } : {}) }] : []), ...waveMarks(c.loop.map(xy))];
    if (c.kind === 'text') return c.text ? [{ kind: 'text', text: String(c.text), at: point([c.x, c.y]), height: tidy(c.size || 12), align: 'middle', middle: true, ...(c.bold ? { bold: true } : {}) }] : [];
    throw new Error(`unknown drawing command ${c.kind}`);
  });
}

const SCALES = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000];
const POINT = 72 / 25.4;
/** The box a component is drawn in, in points on paper, and the scale of a component with a real size. */
export function boxOf(template, parameters, room = 340) {
  const { width, height } = template.defaultSize ?? { width: 100, height: 100 };
  const real = template.realSizeMm?.(parameters);
  if (real?.width > 0 || real?.height > 0) {
    const scale = SCALES.find((s) => (Math.max(real.width ?? 0, real.height ?? 0) * POINT) / s <= room) ?? 2000;
    const h = real.height > 0 ? (real.height * POINT) / scale : height;
    // A view of a bar along its length has no length of its own.
    return { width: real.width > 0 ? (real.width * POINT) / scale : Math.max(h * 4, 120), height: h, scale };
  }
  if (template.breedteBijHoogte) return { width: template.breedteBijHoogte(parameters, height), height };
  if (['door', 'window'].includes(template.id)) return { width: parameters.width / 5, height: (height / width) * (parameters.width / 5) };
  return { width, height };
}

/** Bounds of marks; a text takes about 0.55 of its height per letter. */
export function boundsOf(marks) {
  const box = [Infinity, Infinity, -Infinity, -Infinity];
  const add = (x, y) => { box[0] = Math.min(box[0], x); box[1] = Math.min(box[1], y); box[2] = Math.max(box[2], x); box[3] = Math.max(box[3], y); };
  for (const m of marks) {
    if (m.kind === 'text') {
      const wide = m.text.length * m.height * 0.6;
      const x = m.at[0] - (m.align === 'middle' ? wide / 2 : m.align === 'end' ? wide : 0);
      const y = m.at[1] + (m.middle ? m.height / 2 : m.height * 0.2);
      add(x, y - m.height); add(x + wide, y);
    } else for (const [x, y] of m.kind === 'area' ? m.loops.flat() : m.points) { const w = (m.width ?? 0) / 2; add(x - w, y - w); add(x + w, y + w); }
  }
  return box;
}
/** Move marks so that they lie in a box from the origin, with a margin around them. */
export function settled(marks, margin = 4) {
  const [x0, y0, x1, y1] = boundsOf(marks);
  const move = ([x, y]) => point([x - x0 + margin, y - y0 + margin]);
  return {
    size: [tidy(x1 - x0 + 2 * margin), tidy(y1 - y0 + 2 * margin)],
    marks: marks.map((m) => (m.kind === 'text' ? { ...m, at: move(m.at) } : m.kind === 'area' ? { ...m, loops: m.loops.map((l) => l.map(move)) } : { ...m, points: m.points.map(move) })),
  };
}

/** Facade elements keep their division in lists; these inputs stand for the usual cases. */
export function facadeInputs(templates, id) {
  const options = (list) => list.map((t) => ({ value: t.id, label: t.naam, labelEn: t.nameEn }));
  const [frames, panels] = [templates.stijlTypenVoor(id), templates.paneelTypenVoor(id)];
  return [
    { key: 'lengte', label: 'Lengte', labelEn: 'Length', type: 'number', unit: 'mm', default: id === 'kozijn' ? 1800 : 3600, min: 300, max: 12000, step: 50 },
    { key: 'velden', label: 'Aantal velden', labelEn: 'Number of fields', type: 'number', default: id === 'kozijn' ? 2 : 3, min: 1, max: 20, step: 1 },
    { key: 'stijl', label: 'Stijl', labelEn: 'Mullion', type: 'enum', default: frames[0].id, options: options(frames) },
    { key: 'eerste', label: 'Vulling eerste veld', labelEn: 'Filling of the first field', type: 'enum', default: id === 'kozijn' ? 'draairaam' : 'glas', options: options(panels) },
    { key: 'overig', label: 'Vulling overige velden', labelEn: 'Filling of the other fields', type: 'enum', default: 'glas', options: options(panels) },
  ];
}
/** The inputs of a component. A choice may be given as a bare value; here each has a value and a label. */
export const inputsOf = (templates, template) => (template.gevelelement ? facadeInputs(templates, template.id) : (template.params ?? []).filter((p) => !p.hidden))
  .map((p) => (p.options ? { ...p, options: p.options.map((o) => (typeof o === 'object' ? o : { value: o, label: String(o) })) } : p));
export function startOf(templates, template) {
  if (template.draw) return Object.fromEntries(template.params.map((p) => [p.key, p.default]));
  return template.gevelelement ? Object.fromEntries(inputsOf(templates, template).map((p) => [p.key, p.default])) : templates.defaultParams(template);
}

const proper = (marks) => {
  if (!marks.length) throw new Error('er valt met deze waarden niets te tekenen');
  if (marks.some((m) => (m.kind === 'text' ? m.at : m.kind === 'area' ? m.loops.flat(2) : m.points.flat()).some((v) => !Number.isFinite(v)))) throw new Error('deze waarden geven geen geldige tekening');
  return marks;
};
// Lines in the pens of the drawing standards, from 0.13 to 0.7 mm.
const PENS = [0.13, 0.18, 0.25, 0.35, 0.5, 0.7].map((mm) => tidy(mm * POINT));
const penned = (marks) => marks.map((m) => (m.width ? { ...m, width: PENS.reduce((best, w) => (Math.abs(w - m.width) < Math.abs(best - m.width) ? w : best)) } : m));

/** A component drawn with its parameters: { size, marks, scale? }. */
export function component(templates, template, parameters) {
  if (template.draw) {
    const { marks, scale } = template.draw(parameters);
    return { ...settled(proper(marks)), ...(scale > 1 ? { scale } : {}) };
  }
  let own = parameters;
  if (template.gevelelement) {
    const { lengte, velden, stijl, eerste, overig } = parameters;
    const divided = templates.verdeelGelijk({ lengte, kader: [stijl, stijl], stijlen: [] }, template.id, velden);
    if (!divided.ok) throw new Error('de velden passen niet in deze lengte');
    own = { ...divided.params, stijlen: divided.params.stijlen.map((s) => ({ ...s, type: stijl })), panelen: divided.params.panelen.map((_, i) => ({ type: i ? overig : eerste })) };
  }
  const { width, height, scale } = boxOf(template, own);
  const commands = template.render(own, { x: 0, y: 0, width, height }) ?? [];
  return { ...settled(penned(proper(marksOf(commands)))), ...(scale ? { scale } : {}) };
}

/* ---- writing ---------------------------------------------------------- */

const escape = (text) => String(text).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const css = (colour) => (colour ? `rgb(${colour.join(',')})` : '#000');
/** One symbol as an SVG document. */
export function svgOf({ size, marks }, title = '') {
  const list = (points) => points.map((p) => p.join(',')).join(' ');
  const body = marks.map((m) => {
    if (m.kind === 'line') return `<${m.closed ? 'polygon' : 'polyline'} points="${list(m.points)}" fill="none" stroke="${css(m.colour)}" stroke-width="${m.width}"${m.dash ? ` stroke-dasharray="${m.dash.join(' ')}" stroke-linecap="butt"` : ''}/>`;
    if (m.kind === 'area') return `<path d="${m.loops.map((l) => `M${l.map((p) => p.join(' ')).join('L')}Z`).join('')}" fill="${css(m.colour)}" fill-rule="evenodd"/>`;
    return `<text x="${m.at[0]}" y="${m.at[1]}" style="font:${m.bold ? 'bold ' : ''}${m.height}px Arial,Helvetica,sans-serif;fill:${css(m.colour)};text-anchor:${m.align}"${m.middle ? ' dominant-baseline="central"' : ''}>${escape(m.text)}</text>`;
  }).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${size.join(' ')}" stroke-linejoin="round" stroke-linecap="round">${title ? `<title>${escape(title)}</title>` : ''}${body}</svg>`;
}

/** The strokes of a dashed line, so that a drawing keeps them in every program. */
export function strokes({ points, closed, dash }) {
  if (!dash?.some((d) => d > 0)) return [{ points, closed: !!closed }];
  const pattern = dash.length % 2 ? [...dash, ...dash] : dash;
  const line = closed ? [...points, points[0]] : points;
  const made = []; let [i, left] = [0, pattern[0]]; let stroke = [line[0]];
  for (let k = 0; k + 1 < line.length; k += 1) {
    let from = line[k]; const to = line[k + 1];
    let length = Math.hypot(to[0] - from[0], to[1] - from[1]);
    while (length > left) {
      const t = left / length;
      from = [from[0] + (to[0] - from[0]) * t, from[1] + (to[1] - from[1]) * t];
      length -= left;
      if (stroke) { stroke.push(from); made.push(stroke); stroke = null; } else stroke = [from];
      i = (i + 1) % pattern.length; left = pattern[i];
    }
    left -= length;
    if (stroke) stroke.push(to);
  }
  if (stroke?.length > 1) made.push(stroke);
  return made.map((own) => ({ points: own, closed: false }));
}

/**
 * One IFCCAD drawing with every symbol of a set, in rows, each with its name.
 * Each entity points at the symbol it belongs to. A symbol with a scale is put down in its real size.
 */
export function cadNodes(root, title, symbols) {
  const layers = { symbol: `${root}/layer/symbolen`, name: `${root}/layer/namen` };
  const style = `${root}/textStyle/1`;
  const entities = [];
  const put = (layer, path, attributes, colour, width) => entities.push({
    path: `${root}/e${entities.length + 1}`,
    attributes: {
      'ifccad::entity': {
        layer: layers[layer],
        ...(colour || width ? { appearance: { ...(colour ? { color: { mode: 'Explicit', value: { rgb: colour } } } : {}), ...(width ? { lineWeight: { mode: 'Explicit', value: width } } : {}) } } : {}),
      },
      ...attributes,
      'openaec::links': [{ relation: 'depicts', target: path }],
    },
  });
  const write = (layer, path, text, [x, y], height, attachment, colour, bold) => put(layer, path, {
    'ifccad::geom::placement': { origin: [tidy(x), tidy(y), 0], xAxis: [1, 0, 0], yAxis: [0, 1, 0] },
    'ifccad::mText': { style, height: tidy(height), attachment, content: [{ ...(bold ? { characterFormat: { font: { family: 'Arial', bold: true } } } : {}), inlines: [{ kind: 'run', text }] }] },
  }, colour);
  const wide = Math.max(900, ...symbols.map((s) => s.size[0]));
  const ordered = [...symbols].sort((a, b) => (a.scale ?? 1) - (b.scale ?? 1));
  let [x, y, row, last] = [0, 0, 0, ordered[0]?.scale ?? 1];
  for (const { path, name, size, marks, scale: k = 1 } of ordered) {
    const cell = (Math.max(size[0], name.length * 2.6) + 16) * k;
    if (x && (x + cell > wide * k || k !== last)) { x = 0; y -= row + 24 * Math.max(k, last); row = 0; }
    last = k;
    const at = ([u, v]) => [tidy(x + u * k), tidy(y - v * k)];
    for (const m of marks) {
      if (m.kind === 'line') for (const { points, closed } of strokes(m)) put('symbol', path, { 'ifccad::geom::planarPolyline': { vertices: points.map(at), closed } }, m.colour, m.width);
      else if (m.kind === 'area') put('symbol', path, { 'ifccad::hatch': { areaRule: 'normal', fill: { kind: 'solid' }, loops: m.loops.map((l) => ({ boundary: { kind: 'polyline', vertices: l.map(at) } })) } }, m.colour);
      // CAD measures a text by its capitals.
      else write('symbol', path, m.text, at(m.at), m.height * 0.72 * k, `${m.middle ? 'middle' : 'bottom'}${{ start: 'Left', middle: 'Center', end: 'Right' }[m.align]}`, m.colour, m.bold);
    }
    write('name', path, name, [x, y - (size[1] + 8) * k], 4 * k, 'bottomLeft');
    x += cell;
    row = Math.max(row, size[1] * k);
  }
  const layer = (path, name, colour, weight) => ({ path, attributes: { 'ifccad::layer': { name, appearance: { color: { rgb: colour }, linePattern: `${root}/linePattern/0`, lineWeight: weight, opacity: 1 } } } });
  return [
    {
      path: root,
      children: { model: `${root}/layout/1`, linePattern0: `${root}/linePattern/0`, layer0: layers.symbol, layer1: layers.name, textStyle1: style },
      attributes: {
        'openaec::label': title,
        'ifccad::drawing': { lengthUnit: 'mm', profileVersion: '0.1.0', nextBlockId: 1, nextEntityId: entities.length + 1, nextLayerId: 2, nextLayoutId: 2, nextLinePatternId: 1, nextModelWindowId: 1, nextSymbolSourceId: 1, nextTextStyleId: 2, nextUcsId: 1 },
      },
    },
    { path: `${root}/layout/1`, children: Object.fromEntries(entities.map((e, i) => [String(i), e.path])), attributes: { 'ifccad::layout': { kind: 'Model', tabIndex: 0 } } },
    { path: `${root}/linePattern/0`, attributes: { 'ifccad::linePattern': { name: 'Continuous', pattern: [] } } },
    { path: style, attributes: { 'ifccad::textStyle': { name: 'Arial', font: { family: 'Arial' } } } },
    layer(layers.symbol, 'Symbolen', BLACK, 0.25), layer(layers.name, 'Namen', [90, 90, 98], 0.13),
    ...entities,
  ];
}

/** An IFCX document with one drawn component and the values it was drawn with. */
export function componentDocument({ id, names, parameters, drawn, source }) {
  const path = `/component/${id}`;
  return {
    header: { id: `urn:openaec:component:${id}`, ifcxVersion: 'ifcx_alpha', dataVersion: '1.0.0', author: '', timestamp: '1970-01-01T00:00:00Z' },
    imports: [{ uri: 'urn:openaec:library:schema:0.1.0' }],
    schemas: {},
    data: [{
      path,
      attributes: {
        'openaec::label': names.nl,
        'openaec::library::names': [{ language: 'nl', text: names.nl }, { language: 'en', text: names.en }],
        'openaec::library::symbol': { key: id, set: 'tekencomponenten', size: drawn.size, marks: drawn.marks },
        'openaec::library::template': { ...source, ...(drawn.scale ? { scale: drawn.scale } : {}), values: Object.entries(parameters).map(([parameter, v]) => ({ parameter, ...(typeof v === 'number' ? { number: v } : typeof v === 'boolean' ? { boolean: v } : { text: typeof v === 'string' ? v : JSON.stringify(v) }) })) },
      },
    }],
  };
}
