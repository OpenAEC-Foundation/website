// Reads IFCCAD drawings from an IFCX document and flattens one layout to
// simple things to draw: stroked paths, filled areas and texts, in drawing
// units. No page or canvas here, so the same code runs in a test.

const A = 'ifccad::';
const ARC_STEP = Math.PI / 24;
const identity = [1, 0, 0, 1, 0, 0];
/** m after n: first n, then m. Matrices are [a, b, c, d, e, f] for x' = a x + c y + e, y' = b x + d y + f. */
const multiply = (m, n) => [
  m[0] * n[0] + m[2] * n[1], m[1] * n[0] + m[3] * n[1],
  m[0] * n[2] + m[2] * n[3], m[1] * n[2] + m[3] * n[3],
  m[0] * n[4] + m[2] * n[5] + m[4], m[1] * n[4] + m[3] * n[5] + m[5],
];
const apply = (m, [x, y]) => [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]];
const placement = (p) => (p ? [p.xAxis?.[0] ?? 1, p.xAxis?.[1] ?? 0, p.yAxis?.[0] ?? 0, p.yAxis?.[1] ?? 1, p.origin?.[0] ?? 0, p.origin?.[1] ?? 0] : identity);

/** Points along an arc of an ellipse around the origin; a circle has equal radii. */
function arcPoints(rx, ry, start = 0, sweep = 2 * Math.PI) {
  const steps = Math.max(2, Math.ceil(Math.abs(sweep) / ARC_STEP));
  return Array.from({ length: steps + 1 }, (_, i) => {
    const t = start + (sweep * i) / steps;
    return [rx * Math.cos(t), ry * Math.sin(t)];
  });
}

/** A polyline with bulges as plain points; a bulge is tan(angle / 4) of the arc to the next vertex. */
export function bulged(vertices, bulges = [], closed = false) {
  const out = [];
  const n = vertices.length;
  for (let i = 0; i < n; i += 1) {
    const [x1, y1] = vertices[i];
    out.push([x1, y1]);
    const bulge = bulges[i] ?? 0;
    if (!bulge || (i === n - 1 && !closed)) continue;
    const [x2, y2] = vertices[(i + 1) % n];
    const chord = Math.hypot(x2 - x1, y2 - y1);
    if (!chord) continue;
    const angle = 4 * Math.atan(bulge);
    const radius = chord / (2 * Math.sin(angle / 2));
    const middle = [(x1 + x2) / 2, (y1 + y2) / 2];
    const reach = radius * Math.cos(angle / 2);
    const centre = [middle[0] - (reach * (y2 - y1)) / chord, middle[1] + (reach * (x2 - x1)) / chord];
    const from = Math.atan2(y1 - centre[1], x1 - centre[0]);
    const steps = Math.max(1, Math.ceil(Math.abs(angle) / ARC_STEP));
    for (let k = 1; k < steps; k += 1) {
      const t = from + (angle * k) / steps;
      out.push([centre[0] + Math.abs(radius) * Math.cos(t), centre[1] + Math.abs(radius) * Math.sin(t)]);
    }
  }
  return out;
}

/** The boundary of one hatch loop as points. */
function loopPoints(boundary) {
  if (boundary.kind === 'polyline' || boundary.vertices) return bulged(boundary.vertices ?? [], boundary.bulges, true);
  const around = (b, rx, ry, start, sweep) => {
    const x = b.xAxis ?? [1, 0];
    const length = Math.hypot(x[0], x[1]) || 1;
    const frame = [x[0] / length, x[1] / length, -x[1] / length, x[0] / length, b.center?.[0] ?? 0, b.center?.[1] ?? 0];
    return arcPoints(rx, ry, start, sweep).map((p) => apply(frame, p));
  };
  if (boundary.kind === 'circle') return around(boundary, boundary.radius, boundary.radius);
  if (boundary.kind === 'ellipse') return around(boundary, boundary.semiMajorRadius, boundary.semiMinorRadius);
  return (boundary.edges ?? []).flatMap((edge) => {
    if (edge.kind === 'line') return [edge.start, edge.end];
    if (edge.kind === 'circularArc') return around(edge, edge.radius, edge.radius, edge.startParameter, edge.sweepParameter);
    if (edge.kind === 'ellipticArc') return around(edge, edge.semiMajorRadius, edge.semiMinorRadius, edge.startParameter, edge.sweepParameter);
    return [];
  });
}

const textOf = (content) => (content ?? []).map((part) => (part.inlines ? part.inlines.map((run) => run.text ?? '').join('') : part.text ?? ''));
const ALIGN = { Left: 'left', Center: 'center', Right: 'right' };
const BASE = { top: 'top', middle: 'middle', bottom: 'alphabetic' };

/** Index the document: nodes by path, and every layout of every drawing. */
export function read(document) {
  if (!Array.isArray(document?.data)) throw new Error('geen IFCX-document');
  const nodes = new Map();
  // Later nodes with the same path add to earlier ones, as layers of IFCX do.
  for (const node of document.data) {
    const known = nodes.get(node.path);
    nodes.set(node.path, known
      ? { path: node.path, children: { ...known.children, ...node.children }, attributes: { ...known.attributes, ...node.attributes } }
      : { path: node.path, children: node.children ?? {}, attributes: node.attributes ?? {} });
  }
  const layouts = [];
  for (const node of nodes.values()) {
    if (!node.attributes[`${A}drawing`]) continue;
    const mine = Object.values(node.children).map((path) => nodes.get(path)).filter((child) => child?.attributes[`${A}layout`]);
    for (const layout of mine) {
      const { kind, name } = layout.attributes[`${A}layout`];
      const title = node.attributes['openaec::label'] ?? node.path;
      layouts.push({ path: layout.path, drawing: node.path, label: `${title} · ${name ?? (kind === 'Paper' ? 'Papier' : 'Model')}`, tabIndex: layout.attributes[`${A}layout`].tabIndex ?? 0 });
    }
  }
  return { nodes, layouts };
}

/** Everything to draw of one layout, with its layers and bounds. */
export function flatten({ nodes, layouts }, layoutPath) {
  const layout = layouts.find((l) => l.path === layoutPath);
  if (!layout) throw new Error('onbekende tekening');
  const items = [];
  const skipped = {};
  const counts = new Map();
  let count = 0;
  const layerOf = (path) => nodes.get(path)?.attributes[`${A}layer`];
  const rgbOf = (colour) => (Array.isArray(colour?.rgb) ? colour.rgb : null);

  function walk(path, matrix, inherited, depth) {
    const node = nodes.get(path);
    if (!node || depth > 12) return;
    const a = node.attributes;
    const entity = a[`${A}entity`] ?? a[`${A}dimensionGraphicsPart`];
    if (entity?.visible === false) return;
    const layer = entity?.layer ?? inherited.layer;
    const own = entity?.appearance ?? {};
    const explicit = own.color?.mode === 'Explicit' ? own.color.value : null;
    const style = {
      layer,
      rgb: explicit ? rgbOf(explicit) : own.color?.mode === 'ByBlock' ? inherited.rgb : rgbOf(layerOf(layer)?.appearance?.color) ?? null,
      weight: own.lineWeight?.mode === 'Explicit' ? own.lineWeight.value : layerOf(layer)?.appearance?.lineWeight,
    };
    const local = multiply(matrix, placement(a[`${A}geom::placement`]));
    const put = (item) => {
      items.push({ ...style, ...item });
      counts.set(layer, (counts.get(layer) ?? 0) + 1);
      count += 1;
    };
    const stroke = (points, closed = false, m = local) => put({ kind: 'stroke', paths: [{ points: points.map((p) => apply(m, p)), closed }] });

    for (const [key, value] of Object.entries(a)) {
      if (!key.startsWith(A)) continue;
      const kind = key.slice(A.length);
      if (kind === 'geom::lineSegment') stroke([value.start, value.end], false, matrix);
      else if (kind === 'geom::planarPolyline' || kind === 'geom::spatialPolyline') stroke(bulged(value.vertices ?? [], value.bulges, value.closed), Boolean(value.closed), matrix);
      else if (kind === 'geom::circle') stroke(arcPoints(value.radius, value.radius), true);
      else if (kind === 'geom::arc') stroke(arcPoints(value.radius, value.radius, value.startParameter, value.sweepParameter));
      else if (kind === 'geom::ellipse') stroke(arcPoints(value.semiMajorRadius, value.semiMinorRadius), true);
      else if (kind === 'geom::ellipseArc') stroke(arcPoints(value.semiMajorRadius, value.semiMinorRadius, value.startParameter, value.sweepParameter));
      else if (kind === 'geom::point') stroke([[0, 0], [0, 0]]);
      else if (kind === 'geom::solid' || kind === 'geom::trace') {
        // Four corners are stored in a Z order: 1, 2, 4, 3 goes round.
        const c = value.corners ?? [];
        const round = c.length === 4 ? [c[0], c[1], c[3], c[2]] : c;
        put({ kind: 'fill', alpha: 1, paths: [{ points: round.map((p) => apply(matrix, p)), closed: true }] });
      } else if (kind === 'hatch') {
        const paths = (value.loops ?? []).map((loop) => ({ points: loopPoints(loop.boundary ?? {}).map((p) => apply(local, p)), closed: true })).filter((p) => p.points.length > 2);
        const families = value.fill?.kind === 'linePattern' ? (value.fill.families ?? []).filter((f) => !f.dashes?.length && Math.abs(f.offset?.[1] ?? 0) > 1e-9) : [];
        if (!paths.length) continue;
        if (value.fill?.kind === 'solid') put({ kind: 'fill', alpha: 1, paths });
        else if (families.length) {
          // The lines of each family, in the frame of the hatch; they are clipped to the area when drawn.
          const scale = Math.hypot(local[0], local[1]) || 1;
          const turned = Math.atan2(local[1], local[0]);
          put({
            kind: 'pattern', paths,
            families: families.map((f) => ({ angle: ((f.angle + turned) * 180) / Math.PI, base: apply(local, f.basePoint ?? [0, 0]), spacing: Math.abs(f.offset[1]) * scale })),
          });
        } else put({ kind: 'fill', alpha: 0.18, paths }); // dashed or other patterns: a light tint
      } else if (kind === 'text' || kind === 'mText') {
        const lines = textOf(value.content).filter((line) => line.trim());
        const height = value.height ?? value.layout?.height ?? nodes.get(value.style)?.attributes[`${A}textStyle`]?.creationHeight ?? 2.5;
        const attach = /^(top|middle|bottom)(Left|Center|Right)$/.exec(value.attachment ?? '') ?? [null, 'bottom', 'Left'];
        const scale = Math.hypot(local[0], local[1]);
        if (lines.length) {
          put({
            kind: 'text', lines, at: apply(local, [0, 0]), height: height * scale,
            angle: Math.atan2(local[1], local[0]) + (value.rotation ?? 0), align: ALIGN[attach[2]], baseline: BASE[attach[1]],
          });
        }
      } else if (kind === 'blockInstance') {
        const definition = nodes.get(value.definition);
        const block = definition?.attributes[`${A}blockDefinition`];
        if (definition) {
          const t = value.transform ?? {};
          const [sx, sy] = [t.scale?.[0] ?? 1, t.scale?.[1] ?? t.scale?.[0] ?? 1];
          const [cos, sin] = [Math.cos(t.rotation ?? 0), Math.sin(t.rotation ?? 0)];
          const base = block?.basePoint ?? [0, 0];
          let m = multiply(matrix, placement(t.placement));
          m = multiply(m, [cos, sin, -sin, cos, 0, 0]);
          m = multiply(m, [sx, 0, 0, sy, 0, 0]);
          m = multiply(m, [1, 0, 0, 1, -base[0], -base[1]]);
          for (const child of Object.values(definition.children)) walk(child, m, style, depth + 1);
        }
      } else if (kind.startsWith('geom::') && kind !== 'geom::placement') skipped[kind] = (skipped[kind] ?? 0) + 1;
      else if (['viewport', 'opaqueEntity'].includes(kind)) skipped[kind] = (skipped[kind] ?? 0) + 1;
    }
    // A dimension keeps its drawn parts below it, in its own placement; a block instance was followed above.
    if (!a[`${A}blockInstance`] && !a[`${A}blockDefinition`]) {
      for (const child of Object.values(node.children)) if (child !== path) walk(child, local, style, depth + 1);
    }
  }

  const root = nodes.get(layoutPath);
  for (const child of Object.values(root.children)) walk(child, identity, { layer: undefined, rgb: null }, 0);

  let bounds = null;
  for (const item of items) {
    const points = item.kind === 'text' ? [item.at] : item.paths.flatMap((p) => p.points);
    for (const [x, y] of points) {
      if (!Number.isFinite(x) || !Number.isFinite(y)) continue;
      bounds = bounds
        ? { x0: Math.min(bounds.x0, x), y0: Math.min(bounds.y0, y), x1: Math.max(bounds.x1, x), y1: Math.max(bounds.y1, y) }
        : { x0: x, y0: y, x1: x, y1: y };
    }
  }
  // Fills first, then lines, then text, so that nothing hides behind a hatch.
  const order = { fill: 0, pattern: 1, stroke: 2, text: 3 };
  items.sort((p, q) => order[p.kind] - order[q.kind]);
  const layers = [...counts.keys()].filter(Boolean).map((path) => {
    const layer = layerOf(path);
    return { path, name: layer?.name ?? path.split('/').pop(), rgb: rgbOf(layer?.appearance?.color), visible: layer?.visible !== false && layer?.frozen !== true, count: counts.get(path) };
  }).sort((p, q) => p.name.localeCompare(q.name, 'nl', { numeric: true }));
  return { items, layers, bounds, count, skipped, unit: nodes.get(layout.drawing)?.attributes[`${A}drawing`]?.lengthUnit };
}
