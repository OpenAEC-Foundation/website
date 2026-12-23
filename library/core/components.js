// Drawing components of the library itself. They take the place of the plainer template of the
// same name. Each is drawn in real millimetres with y down and put on paper at a scale, with
// fixed pens and letter heights, so that drawings of different components fit together.
import { arc, hatchMarks } from './symbols.js';

const POINT = 72 / 25.4;
// Pens and letters in millimetres on paper.
const PENS = { cut: 0.5, bold: 0.7, view: 0.25, thin: 0.13, axis: 0.18, hidden: 0.25 };
const DASHES = { axis: [6, 1.2, 0.8, 1.2], hidden: [2, 1], above: [3, 1.2, 0.8, 1.2, 0.8, 1.2] };
// Hatches after NEN 47, spacing in millimetres on paper, with a light tint of the material.
const line = (angle, spacing, at = 0) => ({ angle, base: [0, at], offset: [0, spacing] });
const HATCHES = {
  baksteen: { tint: [244, 219, 207], lines: [line(45, 3), line(45, 3, 0.9)] },
  kalkzandsteen: { tint: [236, 236, 232], lines: [line(45, 1.6)] },
  beton: { tint: [226, 230, 232], lines: [line(45, 3), { ...line(45, 3, 1.5), dashes: [2.4, 1.2] }] },
  prefab: { tint: [220, 228, 233], lines: [line(45, 2)] },
  isolatie: { tint: [253, 243, 201], lines: [line(60, 1.8), line(120, 1.8)] },
  gips: { tint: [246, 246, 246], lines: [line(90, 1.2)] },
  hout: { tint: [246, 230, 200], lines: [line(45, 1.4)] },
  hardhout: { tint: [232, 205, 170], lines: [line(45, 1.6), line(135, 1.6)] },
  langs: { tint: [246, 230, 200], lines: [line(0, 1.6)] },
};
const nl = (v, digits = 0) => Number(v).toFixed(digits).replace('.', ',');

/** A sheet at a scale: `real` sizes in, marks in points on paper out. */
function sheet(scale) {
  const k = POINT / scale;
  const marks = [];
  const at = ([x, y]) => [Math.round(x * k * 100) / 100, Math.round(y * k * 100) / 100];
  const me = {
    marks, scale,
    /** Paper millimetres as a real size. */
    mm: (v) => v * scale,
    line(points, pen = 'view', { closed = false, dash, colour } = {}) {
      const style = DASHES[dash ?? pen];
      marks.push({ kind: 'line', points: points.map(at), ...(closed ? { closed } : {}), width: Math.round(PENS[pen] * POINT * 100) / 100, ...(style ? { dash: style.map((d) => Math.round(d * POINT * 100) / 100) } : {}), ...(colour ? { colour } : {}) });
      return me;
    },
    shape: (points, pen = 'view', more = {}) => me.line(points, pen, { ...more, closed: true }),
    box: (x0, y0, x1, y1, pen = 'view', more = {}) => me.shape([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], pen, more),
    circle: (x, y, r, pen = 'view', more = {}) => me.shape(arc(x, y, r, r).slice(0, -1), pen, more),
    arc: (x, y, r, from, sweep, pen = 'view', more = {}) => me.line(arc(x, y, r, r, from, sweep), pen, more),
    area(loops, colour) { marks.push({ kind: 'area', loops: loops.map((l) => l.map(at)), ...(colour ? { colour } : {}) }); return me; },
    dot: (x, y, r, colour) => me.area([arc(x, y, r, r).slice(0, -1)], colour),
    /** What is cut: a tint, the hatch of its material and a thick line round it. */
    cut(loops, material, { colour = true, pen = 'cut' } = {}) {
      const { tint, lines } = HATCHES[material];
      if (colour) me.area(loops, tint);
      marks.push(...hatchMarks(lines, loops.map((l) => l.map(at)), { scale: POINT, width: PENS.thin * POINT }));
      for (const loop of loops) me.shape(loop, pen);
      return me;
    },
    text(text, x, y, height = 2.5, { align = 'middle', bold = false, colour } = {}) {
      // The letter height is that of the capitals.
      if (String(text)) marks.push({ kind: 'text', text: String(text), at: at([x, y]), height: Math.round((height / 0.72) * POINT * 100) / 100, align, middle: true, ...(bold ? { bold } : {}), ...(colour ? { colour } : {}) });
      return me;
    },
    /** An arrowhead at a point, pointing along an angle in radians. */
    arrow(x, y, turn, size = 2.5) {
      const [l, w] = [size * scale, size * scale * 0.17];
      const [c, s] = [Math.cos(turn), Math.sin(turn)];
      return me.area([[[x, y], [x - l * c + w * s, y - l * s - w * c], [x - l * c - w * s, y - l * s + w * c]]]);
    },
    /** A dimension between two points on one line, `off` paper millimetres beside it. */
    size(a, b, off, text) {
      const upright = Math.abs(a[0] - b[0]) < 1e-6;
      const d = off * scale; const [gap, over, tick] = [1.5, 1.5, 1.2].map((v) => v * scale);
      const side = Math.sign(off);
      const move = ([x, y], v) => (upright ? [x + v, y] : [x, y + v]);
      for (const p of [a, b]) {
        me.line([move(p, side * gap), move(p, d + side * over)], 'thin');
        const [x, y] = move(p, d);
        me.line([[x - tick, y + tick], [x + tick, y - tick]], 'view');
      }
      me.line([move(a, d), move(b, d)], 'thin');
      const [x, y] = move([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], d);
      const label = text ?? nl(Math.round(Math.hypot(a[0] - b[0], a[1] - b[1])));
      return upright ? me.text(label, x + side * 1.2 * scale, y, 1.8, { align: side > 0 ? 'start' : 'end' }) : me.text(label, x, y - 1.8 * scale, 1.8);
    },
  };
  return me;
}

// Inputs.
const E = (label, labelEn = label) => ({ label, labelEn });
const num = (key, names, value, min, max, unit = 'mm', step = 1) => ({ key, ...names, type: 'number', unit, default: value, min, max, step });
const text = (key, names, value) => ({ key, ...names, type: 'string', default: value });
const yes = (key, names, value) => ({ key, ...names, type: 'boolean', default: value });
const pick = (key, names, value, options) => ({ key, ...names, type: 'enum', default: value, options: options.map(([v, a, b]) => ({ value: v, ...E(a, b) })) });
const scaleOf = (value, values) => pick('schaal', E('Schaal', 'Scale'), value, values.map((v) => [v, `1:${v}`, `1:${v}`]));
const COLOUR = yes('kleur', E('In kleur', 'In colour'), true);
const SIZES = yes('maten', E('Maatvoering', 'Dimensions'), true);
const WALLS = [['baksteen', 'Baksteen', 'Brick'], ['kalkzandsteen', 'Kalkzandsteen', 'Calcium silicate'], ['beton', 'Beton', 'Concrete'], ['prefab', 'Prefab beton', 'Precast concrete'], ['hout', 'Houtskeletbouw', 'Timber frame'], ['gips', 'Gips', 'Gypsum']];
const mirrored = (marks) => { for (const m of marks) { if (m.kind === 'text') { m.at[0] = -m.at[0]; m.align = { start: 'end', end: 'start', middle: 'middle' }[m.align]; } else for (const p of m.kind === 'area' ? m.loops.flat() : m.points) p[0] = -p[0]; } };
const flipped = (marks) => { for (const m of marks) { if (m.kind === 'text') m.at[1] = -m.at[1]; else for (const p of m.kind === 'area' ? m.loops.flat() : m.points) p[1] = -p[1]; } };
/** The drawing at the side of an opening: the wall with its break line. */
const wallEnd = (s, x, side, depth, layers, colour) => {
  const out = x + side * s.mm(9);
  let y = -depth / 2;
  for (const [material, t] of layers) {
    if (material) s.cut([[[x, y], [out, y], [out, y + t], [x, y + t]]], material, { colour, pen: 'thin' }).line([[out, y], [x, y], [x, y + t], [out, y + t]], 'cut');
    y += t;
  }
  const [m, h] = [s.mm(1.2), s.mm(2)];
  s.line([[out, -depth / 2 - h], [out, -m], [out + side * m, -m / 2], [out - side * m, m / 2], [out, m], [out, depth / 2 + h]], 'thin');
};
/** Timber frame member in plan: a rebated jamb. */
const jamb = (s, x, side, b, d, y, rebate, colour) => s.cut([[[x, y], [x + side * b, y], [x + side * b, y + rebate], [x + side * (b - 17), y + rebate], [x + side * (b - 17), y + d], [x, y + d]]], 'hout', { colour });

const wallLayers = (p) => (p.wand === 'spouwmuur' ? [['baksteen', 100], [null, 40], ['isolatie', p.isolatie], ['kalkzandsteen', 100]] : [[p.wand, p.dikte]]);
const WALL_IN = (value, dikte) => [
  pick('wand', E('Wand', 'Wall'), value, [['spouwmuur', 'Spouwmuur', 'Cavity wall'], ...WALLS]),
  num('dikte', E('Wanddikte (enkele wand)', 'Wall thickness (single wall)'), dikte, 50, 500), num('isolatie', E('Isolatie (spouwmuur)', 'Insulation (cavity wall)'), 140, 40, 300),
];

const DOOR = {
  params: [
    num('breedte', E('Dagmaat breedte', 'Clear width'), 880, 500, 2400, 'mm', 10), pick('soort', E('Soort', 'Kind'), 'enkel', [['enkel', 'Enkele deur', 'Single door'], ['dubbel', 'Dubbele deur', 'Double door'], ['schuif', 'Schuifdeur', 'Sliding door']]),
    pick('draai', E('Draairichting', 'Hand'), 'links', [['links', 'Links', 'Left'], ['rechts', 'Rechts', 'Right']]), pick('naar', E('Draait naar', 'Opens to'), 'binnen', [['binnen', 'Binnen', 'Inside'], ['buiten', 'Buiten', 'Outside']]),
    num('hoek', E('Openingshoek', 'Opening angle'), 90, 15, 180, '°'), ...WALL_IN('kalkzandsteen', 100),
    num('stijl', E('Breedte stijl', 'Jamb width'), 67, 30, 150), num('diepte', E('Diepte stijl', 'Jamb depth'), 114, 60, 250), num('blad', E('Dikte deurblad', 'Leaf thickness'), 40, 25, 90), yes('dorpel', E('Dorpel', 'Threshold'), false), SIZES, COLOUR, scaleOf(20, [5, 10, 20, 50, 100]),
  ],
  draw(p) {
    const s = sheet(p.schaal);
    const layers = wallLayers(p);
    const depth = layers.reduce((n, [, t]) => n + t, 0);
    const w = p.breedte;
    const [d, rebate] = [Math.max(p.diepte, p.blad + 25), p.blad];
    // Inside lies at the bottom; the frame stands flush with the side the door opens to.
    const y = depth / 2 - d;
    const face = depth / 2;
    if (p.soort === 'schuif') {
      for (const side of [-1, 1]) wallEnd(s, (side * w) / 2, side, depth, layers, p.kleur);
      const x = p.draai === 'links' ? -1 : 1;
      const from = (-x * w) / 2 - x * 30;
      s.cut([[[from, face + 15], [from + x * (w + 60), face + 15], [from + x * (w + 60), face + 15 + p.blad], [from, face + 15 + p.blad]]], 'hout', { colour: p.kleur, pen: 'view' });
      s.box(from + x * (w + 60), face + 15, from + 2 * x * (w + 45), face + 15 + p.blad, 'thin', { dash: 'hidden' });
      const [a, b] = [x * w * 0.15, x * w * 0.75];
      const h = face + 15 + p.blad + s.mm(4);
      s.line([[a, h], [b, h]], 'thin').arrow(b, h, x > 0 ? 0 : Math.PI, 2);
      for (const e of [-depth / 2, face]) s.line([[-w / 2, e], [w / 2, e]], 'thin');
      if (p.maten) s.size([-w / 2, -depth / 2], [w / 2, -depth / 2], -8);
      return s;
    }
    const outer = w / 2 + p.stijl - 17;
    for (const side of [-1, 1]) {
      wallEnd(s, side * (outer + 10), side, depth, layers, p.kleur);
      s.cut([[[side * outer, y], [side * w / 2 - side * 17, y], [side * w / 2 - side * 17, face - rebate], [side * w / 2, face - rebate], [side * w / 2, face], [side * outer, face]]], 'hout', { colour: p.kleur });
    }
    if (p.dorpel) s.box(-w / 2, y, w / 2, face, 'view'); else s.line([[-w / 2 + 17, y], [w / 2 - 17, y]], 'thin');
    const turn = (p.hoek * Math.PI) / 180;
    const leaf = (hinge, side, width) => {
      const at = (u, v) => { const [c, q] = [Math.cos(turn), Math.sin(turn)]; return [hinge + side * (u * c + v * q), face + (u * q - v * c)]; };
      s.cut([[at(0, 0), at(width, 0), at(width, p.blad), at(0, p.blad)]], 'langs', { colour: p.kleur, pen: 'view' });
      // The handle, on both faces.
      for (const v of [-45, p.blad + 45]) s.line([at(width - 60, v < 0 ? 0 : p.blad), at(width - 60, v), at(width - 175, v)], 'view');
      const [from, sweep] = side > 0 ? [0, turn] : [Math.PI, -turn];
      s.arc(hinge, face, width, from, sweep, 'thin');
    };
    const gap = 3;
    if (p.soort === 'dubbel') { leaf(-w / 2 + gap, 1, w / 2 - 1.5 * gap); leaf(w / 2 - gap, -1, w / 2 - 1.5 * gap); } else leaf(-w / 2 + gap, 1, w - 2 * gap);
    if (p.draai === 'rechts' && p.soort === 'enkel') mirrored(s.marks);
    if (p.naar === 'buiten') flipped(s.marks);
    if (p.maten) {
      const edge = p.naar === 'buiten' ? 1 : -1;
      s.size([-w / 2, (edge * depth) / 2], [w / 2, (edge * depth) / 2], edge * 8);
    }
    return s;
  },
};

const WINDOW = {
  params: [
    num('breedte', E('Breedte kozijn', 'Frame width'), 1200, 400, 6000, 'mm', 10), pick('soort', E('Vulling', 'Filling'), 'draai', [['vast', 'Vast glas', 'Fixed glass'], ['draai', 'Draairaam', 'Casement'], ['draaikiep', 'Draaikiepraam', 'Tilt and turn']]),
    pick('draai', E('Scharnieren', 'Hinges'), 'links', [['links', 'Links', 'Left'], ['rechts', 'Rechts', 'Right']]), pick('glas', E('Glas', 'Glazing'), 'triple', [['dubbel', 'Dubbel glas', 'Double glazing'], ['triple', 'Triple glas', 'Triple glazing']]), ...WALL_IN('spouwmuur', 200),
    num('stijl', E('Breedte stijl', 'Jamb width'), 67, 40, 150), num('diepte', E('Diepte stijl', 'Jamb depth'), 114, 80, 250), yes('bank', E('Vensterbank en waterslag', 'Window board and sill'), true), SIZES, COLOUR, scaleOf(20, [5, 10, 20, 50, 100]),
  ],
  draw(p) {
    const s = sheet(p.schaal);
    const layers = wallLayers(p);
    const depth = layers.reduce((n, [, t]) => n + t, 0);
    const half = p.breedte / 2;
    // In a cavity wall the frame stands in the insulation; the brick covers a part of it.
    const y = p.wand === 'spouwmuur' ? -depth / 2 + 125 : -Math.min(p.diepte, depth) / 2;
    const cover = p.wand === 'spouwmuur' ? 45 : -10;
    for (const side of [-1, 1]) {
      let top = -depth / 2;
      for (const [i, [material, t]] of layers.entries()) {
        const x = side * (half - (i === 0 && p.wand === 'spouwmuur' ? cover : -10));
        const out = side * (half + 10) + side * s.mm(9);
        if (material) s.cut([[[x, top], [out, top], [out, top + t], [x, top + t]]], material, { colour: p.kleur, pen: 'thin' }).line([[out, top], [x, top], [x, top + t], [out, top + t]], 'cut');
        top += t;
      }
      const out = side * (half + 10) + side * s.mm(9);
      const [m, h] = [s.mm(1.2), s.mm(2)];
      s.line([[out, -depth / 2 - h], [out, -m], [out + side * m, -m / 2], [out - side * m, m / 2], [out, m], [out, depth / 2 + h]], 'thin');
      jamb(s, side * half, -side, p.stijl, p.diepte, y, 48, p.kleur);
    }
    const rebated = half - p.stijl + 17;
    const sash = p.soort === 'vast' ? 0 : 54;
    const glassAt = sash ? y + 48 + 14 : y + 48;
    const pack = p.glas === 'triple' ? [4, 14, 4, 14, 4] : [4, 16, 4];
    const thick = pack.reduce((a, b) => a + b, 0);
    const [a, b] = [-rebated + (sash ? sash - 12 : 0), rebated - (sash ? sash - 12 : 0)];
    if (sash) for (const side of [-1, 1]) {
      const x = side * (rebated - 3);
      s.cut([[[x, y + 48], [x - side * sash, y + 48], [x - side * sash, y + 48 + 14], [x - side * (sash - 14), y + 48 + 14], [x - side * (sash - 14), y + 48 + 68], [x, y + 48 + 68]]], 'hout', { colour: p.kleur });
      s.cut([[[x - side * (sash - 14), glassAt + thick], [x - side * sash, glassAt + thick], [x - side * sash, y + 48 + 68], [x - side * (sash - 14), y + 48 + 68]]], 'hout', { colour: p.kleur, pen: 'view' });
    } else for (const side of [-1, 1]) s.cut([[[side * rebated, glassAt + thick], [side * (rebated - 17), glassAt + thick], [side * (rebated - 17), y + p.diepte], [side * rebated, y + p.diepte]]], 'hout', { colour: p.kleur, pen: 'view' });
    if (p.kleur) s.area([[[a, glassAt], [b, glassAt], [b, glassAt + thick], [a, glassAt + thick]]], [214, 235, 242]);
    let g = glassAt;
    for (const [i, t] of pack.entries()) { if (i % 2 === 0) s.box(a, g, b, g + t, 'thin'); g += t; }
    for (const x of [a, b]) s.line([[x, glassAt], [x, glassAt + thick]], 'view');
    if (p.bank) {
      const e = depth / 2;
      if (y + p.diepte < e) s.line([[-half - 40, e], [-half - 40, e + 30], [half + 40, e + 30], [half + 40, e]], 'view');
      s.line([[-half + cover, -depth / 2], [-half + cover, -depth / 2 - 30], [half - cover, -depth / 2 - 30], [half - cover, -depth / 2]], 'view').line([[-half + p.stijl, y], [half - p.stijl, y]], 'thin');
    }
    if (p.soort !== 'vast') {
      const w = 2 * (rebated - 3); const h = -rebated + 3; const f = y + 48 + 68;
      const turn = Math.PI / 6;
      s.line([[h, f], [h + w * Math.cos(turn), f + w * Math.sin(turn)]], 'thin', { dash: 'hidden' }).arc(h, f, w, 0, turn, 'thin', { dash: 'hidden' });
    }
    if (p.draai === 'rechts') mirrored(s.marks);
    if (p.maten) s.size([-half, -depth / 2 - (p.bank ? 30 : 0)], [half, -depth / 2 - (p.bank ? 30 : 0)], -7);
    if (p.soort === 'draaikiep') s.text('DK', 0, depth / 2 + s.mm(p.bank ? 5 : 4), 1.8);
    return s;
  },
};

const FILLS = [['vast', 'Vast glas', 'Fixed glass'], ['draai', 'Draairaam', 'Casement'], ['kiep', 'Kiepraam', 'Tilt window'], ['draaikiep', 'Draaikiepraam', 'Tilt and turn'], ['paneel', 'Dicht paneel', 'Solid panel'], ['deur', 'Deur', 'Door']];
const GLASS = [226, 240, 245];
/** One field in elevation between its frame members, with the lines of how it opens. */
const field = (s, kind, x0, y0, x1, y1, colour) => {
  const solid = kind === 'paneel';
  const edge = ['draai', 'kiep', 'draaikiep', 'deur'].includes(kind) ? Math.min(kind === 'deur' ? 110 : 60, (x1 - x0) / 4, (y1 - y0) / 4) : 0;
  if (edge) { if (colour) s.area([[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]], HATCHES.hout.tint); s.box(x0, y0, x1, y1, 'view'); }
  const low = kind === 'deur' ? edge * 1.8 : edge;
  const [a, b, c, d] = [x0 + edge, y0 + edge, x1 - edge, y1 - low];
  if (colour) s.area([[[a, b], [c, b], [c, d], [a, d]]], solid ? HATCHES.gips.tint : GLASS);
  s.box(a, b, c, d, 'view');
  if (solid) s.line([[a, b], [c, d]], 'thin').line([[a, d], [c, b]], 'thin');
  // The point of the lines lies on the side of the hinges.
  if (['draai', 'draaikiep', 'deur'].includes(kind)) s.line([[x1, y0], [x0, (y0 + y1) / 2], [x1, y1]], 'thin', { dash: 'hidden' });
  if (['kiep', 'draaikiep'].includes(kind)) s.line([[x0, y1], [(x0 + x1) / 2, y0], [x1, y1]].map(([x, y]) => [x, y0 + y1 - y]), 'thin', { dash: 'hidden' });
  if (kind === 'deur') s.line([[x1 - edge / 2, y0 + (y1 - y0) * 0.54], [x1 - edge / 2 - 110, y0 + (y1 - y0) * 0.54]], 'cut');
};
const FACADE_IN = (b, h, n, member, depth, first, scale) => [
  pick('weergave', E('Weergave', 'View'), 'aanzicht', [['aanzicht', 'Aanzicht van buiten', 'Elevation from outside'], ['plattegrond', 'Plattegrond', 'Plan']]), num('breedte', E('Breedte', 'Width'), b, 400, 30000, 'mm', 10), num('hoogte', E('Hoogte', 'Height'), h, 400, 12000, 'mm', 10), num('velden', E('Aantal velden', 'Number of fields'), n, 1, 20, null),
  pick('eerste', E('Eerste veld', 'First field'), first, FILLS), pick('overig', E('Andere velden', 'Other fields'), 'vast', FILLS), num('stijl', E('Breedte stijl', 'Member width'), member, 30, 120), num('diepte', E('Diepte stijl', 'Member depth'), depth, 50, 300),
];
function facade(p, rows, curtain) {
  const s = sheet(p.schaal);
  const [B, H, m] = [p.breedte, p.hoogte, p.stijl];
  const wide = (B - (p.velden + 1) * m) / p.velden;
  if (wide < 60) throw new Error('er passen niet zoveel velden in deze breedte');
  const kind = (i) => (i ? p.overig : p.eerste);
  const left = (i) => m + i * (wide + m);
  if (p.weergave === 'aanzicht') {
    if (p.kleur) s.area([[[0, 0], [B, 0], [B, H], [0, H]]], curtain ? [222, 226, 229] : HATCHES.hout.tint);
    s.box(0, 0, B, H, 'cut');
    let y = m;
    rows.forEach((h, r) => {
      if (h < 60) throw new Error('er passen niet zoveel regels in deze hoogte');
      const main = r === rows.length - 1;
      for (let i = 0; i < p.velden; i += 1) field(s, main || curtain ? (curtain && !main ? 'vast' : kind(i)) : 'vast', left(i), y, left(i) + wide, y + h, p.kleur);
      y += h + m;
    });
    // Vertical members run through; the rails stand between them.
    for (let i = 0; i <= p.velden; i += 1) for (const x of [i * (wide + m), i * (wide + m) + m]) if (x > 0 && x < B) s.line([[x, 0], [x, H]], 'thin');
    if (p.maten) {
      s.size([B, 0], [B, H], p.velden > 1 ? 7 : 6);
      if (p.velden > 1) for (let i = 0; i < p.velden; i += 1) s.size([i ? left(i) - m / 2 : 0, H], [i === p.velden - 1 ? B : left(i + 1) - m / 2, H], 6);
      s.size([0, H], [B, H], p.velden > 1 ? 12 : 6);
    }
    return s;
  }
  const d = p.diepte;
  const g = curtain ? 20 : d * 0.42;
  const [t0, t1] = [g, g + 32];
  for (let i = 0; i < p.velden; i += 1) {
    const [x0, x1] = [left(i) - 12, left(i) + wide + 12];
    const solid = kind(i) === 'paneel';
    const box = [[x0, t0], [x1, t0], [x1, t1], [x0, t1]];
    if (solid) s.cut([box], 'isolatie', { colour: p.kleur, pen: 'view' });
    else { if (p.kleur) s.area([box], [214, 235, 242]); for (const [a, b] of [[0, 4], [28, 32]]) s.box(x0, t0 + a, x1, t0 + b, 'thin'); }
    if (['draai', 'draaikiep', 'deur'].includes(kind(i))) {
      const turn = kind(i) === 'deur' ? Math.PI / 2 : Math.PI / 6;
      s.line([[left(i), d], [left(i) + wide * Math.cos(turn), d + wide * Math.sin(turn)]], kind(i) === 'deur' ? 'cut' : 'thin', kind(i) === 'deur' ? {} : { dash: 'hidden' }).arc(left(i), d, wide, 0, turn, 'thin', kind(i) === 'deur' ? {} : { dash: 'hidden' });
    }
  }
  for (let i = 0; i <= p.velden; i += 1) {
    const x = i * (wide + m);
    if (curtain) {
      // A hollow section behind the glass, with a cover cap in front of it.
      const outer = [[x, t1 + 8], [x + m, t1 + 8], [x + m, t1 + 8 + d], [x, t1 + 8 + d]];
      const w = 3;
      s.area([outer, [[x + w, t1 + 8 + w], [x + m - w, t1 + 8 + w], [x + m - w, t1 + 5 + d], [x + w, t1 + 5 + d]]]).shape(outer, 'view');
      s.area([[[x, 0], [x + m, 0], [x + m, 12], [x, 12]]], [255, 255, 255]).box(x, 0, x + m, 12, 'cut').box(x + m / 2 - 5, 12, x + m / 2 + 5, t1 + 8, 'thin');
    } else {
      const [a, b] = [i ? 12 : 0, i < p.velden ? 12 : 0];
      s.cut([[[x, 0], [x + m, 0], ...(b ? [[x + m, t0], [x + m - b, t0], [x + m - b, t1], [x + m, t1]] : []), [x + m, d], [x, d], ...(a ? [[x, t1], [x + a, t1], [x + a, t0], [x, t0]] : [])]], 'hout', { colour: p.kleur });
    }
  }
  if (p.maten) {
    if (p.velden > 1) for (let i = 0; i < p.velden; i += 1) s.size([i ? left(i) - m / 2 : 0, 0], [i === p.velden - 1 ? B : left(i + 1) - m / 2, 0], -5);
    s.size([0, 0], [B, 0], p.velden > 1 ? -11 : -5);
  }
  return s;
}
const FRAME = {
  params: [...FACADE_IN(1800, 1500, 2, 67, 114, 'draaikiep'), num('bovenlicht', E('Hoogte bovenlicht (0 is geen)', 'Height of the top light (0 is none)'), 0, 0, 1500, 'mm', 10), SIZES, COLOUR, scaleOf(20, [10, 20, 50, 100])],
  draw: (p) => facade(p, p.bovenlicht ? [p.bovenlicht, p.hoogte - 3 * p.stijl - p.bovenlicht] : [p.hoogte - 2 * p.stijl], false),
};
const CURTAIN = {
  params: [...FACADE_IN(3600, 3000, 3, 50, 150, 'vast'), num('regels', E('Aantal velden boven elkaar', 'Fields above each other'), 2, 1, 12, null), SIZES, COLOUR, scaleOf(50, [10, 20, 50, 100])],
  draw: (p) => facade(p, Array(p.regels).fill((p.hoogte - (p.regels + 1) * p.stijl) / p.regels), true),
};

const STAIRS = {
  params: [
    num('treden', E('Aantal optreden', 'Number of risers'), 16, 3, 40, null), num('aantrede', E('Aantrede', 'Going'), 230, 150, 400), num('optrede', E('Optrede', 'Riser'), 185, 100, 230), num('breedte', E('Breedte', 'Width'), 1000, 600, 4000, 'mm', 10),
    pick('richting', E('Looprichting', 'Direction'), 'op', [['op', 'Op', 'Up'], ['af', 'Af', 'Down']]), num('wel', E('Wel', 'Nosing'), 40, 0, 60), yes('snede', E('Doorsnijdingslijn', 'Cut line'), true), yes('nummers', E('Tredenummers', 'Tread numbers'), true), yes('leuning', E('Leuningen', 'Handrails'), true), SIZES, scaleOf(50, [20, 50, 100]),
  ],
  draw(p) {
    const s = sheet(p.schaal);
    const goings = p.treden - 1;
    const [L, B, a] = [goings * p.aantrede, p.breedte, p.aantrede];
    // The plan is cut a little over a metre above the floor; what lies above is dashed.
    const k = p.snede ? Math.min(goings - 1, Math.max(1, Math.round(1200 / p.optrede))) : goings;
    const slope = p.snede ? a * 0.9 : 0;
    const cutX = k * a;
    const seen = (x) => !p.snede || x <= cutX;
    s.line([[0, 0], [p.snede ? cutX - slope : L, 0]], 'cut').line([[0, B], [p.snede ? cutX + slope : L, B]], 'cut');
    if (p.snede) for (const y of [0, B]) s.line([[cutX + (y ? slope : -slope), y], [L, y]], 'hidden');
    for (let i = 0; i <= goings; i += 1) {
      const x = i * a;
      if (!p.snede) { s.line([[x, 0], [x, B]], 'view'); if (p.wel && i < goings) s.line([[x + p.wel, 0], [x + p.wel, B]], 'thin', { dash: 'hidden' }); continue; }
      // Where the slanting cut crosses a tread, one side is drawn and the other is dashed.
      const y = Math.min(B, Math.max(0, (B * (x - (cutX - slope))) / (2 * slope)));
      if (y < B) s.line([[x, y], [x, B]], 'view');
      if (y > 0) s.line([[x, 0], [x, y]], 'hidden');
      if (p.wel && seen(x) && i < k - 1) s.line([[x + p.wel, 0], [x + p.wel, B]], 'thin', { dash: 'hidden' });
    }
    if (p.snede) {
      const at = (t) => [cutX - slope + 2 * slope * t, B * t];
      const m = s.mm(1.5);
      const [u, v] = [at(0.45), at(0.55)];
      s.line([at(-0.05), u, [u[0] + m, (u[1] + v[1]) / 2 - m / 2], [v[0] - m, (u[1] + v[1]) / 2 + m / 2], v, at(1.05)], 'view');
    }
    if (p.leuning) for (const y of [60, B - 60]) s.line([[0, y], [p.snede ? cutX - slope + (2 * slope * y) / B : L, y]], 'thin');
    const [from, to] = p.richting === 'op' ? [0, L] : [L, 0];
    s.circle(from, B / 2, s.mm(0.9), 'view').line([[from + Math.sign(to - from) * s.mm(0.9), B / 2], [to, B / 2]], 'axis', { dash: 'view' }).arrow(to, B / 2, to > from ? 0 : Math.PI, 3);
    s.text(p.richting === 'op' ? 'op' : 'af', from - Math.sign(to - from) * s.mm(3.6), B / 2, 2);
    if (p.nummers) for (let i = 1; i <= goings; i += 1) if (i === 1 || i === goings || i % 5 === 0) s.text(i, (i - 0.5) * a, B * 0.8, 1.8);
    if (p.maten) s.size([0, B], [L, B], 7, `${goings} x ${nl(a)} = ${nl(L)}`).size([L, 0], [L, B], 7).text(`${p.treden} optreden van ${nl(p.optrede)}, hoogte ${nl(p.treden * p.optrede)}`, L / 2, -s.mm(4), 2);
    return s;
  },
};

const WALL = {
  params: [
    num('lengte', E('Lengte', 'Length'), 1500, 200, 20000, 'mm', 10),
    pick('wand', E('Opbouw', 'Build-up'), 'spouwmuur', [['spouwmuur', 'Spouwmuur', 'Cavity wall'], ['hsb', 'Houtskeletbouw met metselwerk', 'Timber frame with brickwork'], ['metalstud', 'Metal stud', 'Metal stud'], ...WALLS.filter(([v]) => !['hout', 'gips'].includes(v))]),
    num('dikte', E('Wanddikte (enkele wand)', 'Wall thickness (single wall)'), 200, 50, 600), num('isolatie', E('Isolatie', 'Insulation'), 140, 40, 300), yes('namen', E('Lagen benoemen', 'Name the layers'), true), SIZES, COLOUR, scaleOf(20, [10, 20, 50]),
  ],
  draw(p) {
    const s = sheet(p.schaal);
    const NAMES = { baksteen: 'metselwerk', kalkzandsteen: 'kalkzandsteen', isolatie: 'isolatie', beton: 'beton', prefab: 'prefab beton', gips: 'gipsplaat', stijl: 'stijlen en isolatie', spouw: 'luchtspouw' };
    const layers = {
      spouwmuur: [['baksteen', 100], ['spouw', 40], ['isolatie', p.isolatie], ['kalkzandsteen', 100]], hsb: [['baksteen', 100], ['spouw', 40], ['stijl', p.isolatie], ['gips', 12.5], ['gips', 12.5]],
      metalstud: [['gips', 12.5], ['gips', 12.5], ['stijl', Math.min(p.isolatie, 100)], ['gips', 12.5], ['gips', 12.5]],
    }[p.wand] ?? [[p.wand, p.dikte]];
    const total = layers.reduce((n, [, t]) => n + t, 0);
    const L = p.lengte;
    let y = 0;
    const rows = [];
    for (const [material, t] of layers) {
      const loop = [[0, y], [L, y], [L, y + t], [0, y + t]];
      if (material === 'stijl') {
        s.cut([loop], 'isolatie', { colour: p.kleur, pen: 'view' });
        for (let x = 0; x + 38 <= L; x += 600) {
          if (p.wand === 'hsb') s.cut([[[x, y], [x + 38, y], [x + 38, y + t], [x, y + t]]], 'hout', { colour: p.kleur, pen: 'view' });
          else s.line([[x + 48, y + 2], [x + 2, y + 2], [x + 2, y + t - 2], [x + 48, y + t - 2]], 'cut');
        }
      } else if (material !== 'spouw') s.cut([loop], material, { colour: p.kleur, pen: 'thin' }).line([loop[0], loop[1]], material === 'gips' || material === 'isolatie' ? 'view' : 'cut').line([loop[2], loop[3]], material === 'gips' || material === 'isolatie' ? 'view' : 'cut');
      const last = rows.at(-1);
      if (last?.material === material) { last.t += t; last.count += 1; } else rows.push({ material, y, t, count: 1 });
      y += t;
    }
    for (const x of [0, L]) { const [m, h] = [s.mm(1.2), s.mm(2)]; s.line([[x, -h], [x, total / 2 - m], [x + m, total / 2 - m / 2], [x - m, total / 2 + m / 2], [x, total / 2 + m], [x, total + h]], 'thin'); }
    if (p.maten) s.size([L, 0], [L, total], 7);
    if (p.namen) rows.forEach((r, i) => {
      const x = L * 0.25 + i * s.mm(1.5);
      const to = -s.mm(4 + 4 * (rows.length - 1 - i));
      s.dot(x, r.y + r.t / 2, s.mm(0.45)).line([[x, r.y + r.t / 2], [x, to], [L * 0.25 + rows.length * s.mm(1.5) + s.mm(2), to]], 'thin');
      const thick = r.count > 1 ? `${r.count} x ${nl(r.t / r.count, 1)}` : nl(r.t);
      s.text(`${NAMES[r.material]} ${thick}`, L * 0.25 + rows.length * s.mm(1.5) + s.mm(3), to, 2, { align: 'start' });
    });
    return s;
  },
};

const FORMATS = [['waal', 'Waalformaat', 'Waal format', 210, 100, 50, 12.5], ['dik', 'Dikformaat', 'Thick format', 210, 100, 65, 10], ['ijssel', 'IJsselformaat', 'IJssel format', 160, 78, 41, 10], ['hilversum', 'Hilversums formaat', 'Hilversum format', 240, 90, 40, 10], ['moduul', 'Moduul 50', 'Modular 50', 190, 90, 50, 12.5], ['lijmblok', 'Lijmblok', 'Glued block', 437, 100, 198, 2]];
const COURSES = {
  params: [
    pick('formaat', E('Steenformaat', 'Brick format'), 'waal', FORMATS.map(([v, a, b]) => [v, a, b])), num('lagen', E('Aantal lagen', 'Number of courses'), 16, 1, 60, null),
    pick('aanzicht', E('Aanzicht', 'View'), 'doorsnede', [['doorsnede', 'Doorsnede', 'Section'], ['gevel', 'Gevel, halfsteensverband', 'Façade, stretcher bond']]), num('lengte', E('Lengte gevel', 'Length of façade'), 880, 200, 5000), SIZES, COLOUR, scaleOf(10, [5, 10, 20]),
  ],
  draw(p) {
    const s = sheet(p.schaal);
    const [, , , ls, bs, hs, joint] = FORMATS.find(([v]) => v === p.formaat);
    const head = p.formaat === 'lijmblok' ? 3 : 10;
    const rise = hs + joint;
    const wide = p.aanzicht === 'gevel' ? p.lengte : bs;
    const material = p.formaat === 'lijmblok' ? 'kalkzandsteen' : 'baksteen';
    const height = p.lagen * rise;
    if (p.kleur) s.area([[[0, 0], [wide, 0], [wide, -height], [0, -height]]], [232, 230, 225]);
    for (let i = 0; i < p.lagen; i += 1) {
      const y = -i * rise;
      if (p.aanzicht === 'doorsnede') { s.cut([[[0, y], [wide, y], [wide, y - hs], [0, y - hs]]], material, { colour: p.kleur, pen: 'view' }); continue; }
      for (let x = i % 2 ? -(ls + head) / 2 : 0; x < wide; x += ls + head) {
        const [a, b] = [Math.max(0, x), Math.min(wide, x + ls)];
        if (b - a < 5) continue;
        if (p.kleur) s.area([[[a, y], [b, y], [b, y - hs], [a, y - hs]]], [[224, 176, 156], [214, 162, 142], [231, 188, 168]][(i * 5 + Math.round(x / ls) * 3 + 30) % 3]);
        s.box(a, y, b, y - hs, 'thin');
      }
    }
    if (p.maten) {
      // Every tenth course has its height, as on a gauge rod.
      const off = wide + s.mm(3);
      s.line([[off, 0], [off, -height]], 'view');
      for (let i = 0; i <= p.lagen; i += 1) {
        const ten = i % 5 === 0 || i === p.lagen;
        s.line([[off, -i * rise], [off + s.mm(ten ? 3 : 1.5), -i * rise]], ten ? 'view' : 'thin');
        if (ten && !(p.lagen - i > 0 && p.lagen - i < 2)) s.text(`${i}  =  ${nl(i * rise, Number.isInteger(i * rise) ? 0 : 1)}`, off + s.mm(4), -i * rise, 1.8, { align: 'start' });
      }
      if (p.aanzicht === 'gevel') s.size([0, 0], [wide, 0], 6); else s.size([0, 0], [wide, 0], 6);
      s.text(`lagenmaat ${nl(rise, 1)}`, wide / 2, -height - s.mm(3), 2);
    }
    return s;
  },
};

const lines = (s, rows, x, y, step) => rows.forEach(([value, height, more], i) => s.text(value, x, y + i * step, height, more));
const wideOf = (value, height) => String(value).length * height * 0.8;
const STAMP = [text('nummer', E('Nummer', 'Number'), '0.01'), text('naam', E('Naam', 'Name'), 'Woonkamer'), num('oppervlakte', E('Oppervlakte', 'Area'), 32.4, 0, 100000, 'm²', 0.1), num('hoogte', E('Hoogte', 'Height'), 2600, 0, 50000), num('peil', E('Vloerpeil', 'Floor level'), 0, -100000, 1000000)];
const levelText = (v) => (v === 0 ? '±0' : `${v > 0 ? '+' : '-'}${nl(Math.abs(v))}`);
/** The level mark: a triangle with its point on the surface, one half filled. */
const levelMark = (s, x, y, size, filled = 'half') => {
  const [w, h] = [size, size];
  if (filled !== 'open') s.area([filled === 'full' ? [[x - w, y - h], [x + w, y - h], [x, y]] : [[x, y - h], [x + w, y - h], [x, y]]]);
  return s.shape([[x - w, y - h], [x + w, y - h], [x, y]], 'view');
};
const ROOM = {
  params: [...STAMP, yes('kader', E('Kader', 'Frame'), true)],
  draw(p) {
    const s = sheet(1);
    const rows = [[p.naam, 3.5, { bold: true }], [`${nl(p.oppervlakte, 1)} m²`, 2.5]];
    const w = Math.max(30, wideOf(p.naam, 3.5) + 6, wideOf(p.nummer, 2.5) + 8);
    if (p.kader) s.box(0, 0, w, 24, 'view').line([[0, 6], [w, 6]], 'thin').line([[0, 18], [w, 18]], 'thin').line([[w / 2, 18], [w / 2, 24]], 'thin');
    s.text(p.nummer, w / 2, 3.1, 2.5, { bold: true });
    lines(s, rows, w / 2, 9.8, 4.9);
    s.text(`h ${nl(p.hoogte)}`, w / 4, 21.1, 1.8).text(`vl ${levelText(p.peil)}`, (3 * w) / 4, 21.1, 1.8);
    return s;
  },
};
const SPACE = {
  params: [num('lengte', E('Lengte', 'Length'), 5400, 500, 50000, 'mm', 10), num('breedte', E('Breedte', 'Width'), 3600, 500, 50000, 'mm', 10), text('nummer', E('Nummer', 'Number'), '0.01'), text('naam', E('Naam', 'Name'), 'Woonkamer'), num('hoogte', E('Hoogte', 'Height'), 2600, 0, 50000), yes('kruis', E('Hoeklijnen', 'Diagonals'), false), SIZES, COLOUR, scaleOf(100, [50, 100, 200])],
  draw(p) {
    const s = sheet(p.schaal);
    const [L, B] = [p.lengte, p.breedte];
    if (p.kleur) s.area([[[0, 0], [L, 0], [L, B], [0, B]]], [232, 241, 247]);
    if (p.kruis) s.line([[0, 0], [L, B]], 'thin', { dash: 'axis' }).line([[0, B], [L, 0]], 'thin', { dash: 'axis' });
    s.box(0, 0, L, B, 'axis');
    // Marks in the corners, as the limit of the space.
    const m = s.mm(2.5);
    for (const [x, y, a, b] of [[0, 0, 1, 1], [L, 0, -1, 1], [L, B, -1, -1], [0, B, 1, -1]]) s.line([[x + a * m, y], [x, y], [x, y + b * m]], 'cut');
    const c = B / 2 - s.mm(4.6);
    s.text(p.nummer, L / 2, c, 2).text(p.naam, L / 2, c + s.mm(4.2), 3, { bold: true }).text(`${nl((L * B) / 1e6, 1)} m²`, L / 2, c + s.mm(8.4), 2.2).text(`h ${nl(p.hoogte)}`, L / 2, c + s.mm(12), 1.8);
    if (p.maten) s.size([0, B], [L, B], 6).size([L, 0], [L, B], 6);
    return s;
  },
};
const GRID = {
  params: [text('label', E('Letter of cijfer', 'Letter or number'), 'A'), pick('richting', E('Richting', 'Direction'), 'staand', [['staand', 'Staand', 'Vertical'], ['liggend', 'Liggend', 'Horizontal']]), pick('bollen', E('Bollen', 'Bubbles'), 'begin', [['begin', 'Aan het begin', 'At the start'], ['einde', 'Aan het einde', 'At the end'], ['beide', 'Aan beide einden', 'At both ends']]), num('lengte', E('Lengte op papier', 'Length on paper'), 70, 20, 1000), num('diameter', E('Diameter bol op papier', 'Bubble diameter on paper'), 9, 5, 20)],
  draw(p) {
    const s = sheet(1);
    const at = (v) => (p.richting === 'staand' ? [0, v] : [v, 0]);
    const r = p.diameter / 2;
    s.line([at(0), at(p.lengte)], 'axis');
    for (const [on, v] of [[p.bollen !== 'einde', -r], [p.bollen !== 'begin', p.lengte + r]]) if (on) s.circle(...at(v), r, 'view').text(p.label, ...at(v), Math.min(3.5, p.diameter * 0.39), { bold: true });
    return s;
  },
};
const LEVEL = {
  params: [num('peil', E('Hoogte ten opzichte van peil', 'Height from datum'), 0, -100000, 1000000), text('naam', E('Omschrijving', 'Description'), 'bk vloer'), pick('soort', E('Soort maat', 'Kind of level'), 'afgewerkt', [['afgewerkt', 'Afgewerkt (half gevuld)', 'Finished (half filled)'], ['ruw', 'Ruw (gevuld)', 'Structural (filled)'], ['bestaand', 'Bestaand (open)', 'Existing (open)']]), yes('nap', E('Hoogte in NAP erbij', 'Add height to NAP'), false), num('napPeil', E('Peil in NAP', 'Datum in NAP'), 0.5, -10, 400, 'm', 0.01), yes('lijn', E('Hulplijn', 'Reference line'), true)],
  draw(p) {
    const s = sheet(1);
    levelMark(s, 6, 0, 3, { afgewerkt: 'half', ruw: 'full', bestaand: 'open' }[p.soort]);
    const w = Math.max(24, wideOf(p.naam, 2) + 4);
    s.line([[9, -3], [9 + w, -3]], 'view');
    s.text(p.peil === 0 ? 'P = 0' : levelText(p.peil), 11, -5.4, 2.8, { align: 'start', bold: true }).text(p.naam, 11, -0.9, 1.8, { align: 'start' });
    if (p.nap) { const v = p.napPeil + p.peil / 1000; s.text(`NAP ${v < 0 ? '-' : '+'}${nl(Math.abs(v), 2)} m`, 11, -9.4, 1.8, { align: 'start' }); }
    if (p.lijn) s.line([[0, 0], [12 + w, 0]], 'thin');
    return s;
  },
};
const NORTH = {
  params: [num('hoek', E('Hoek van het noorden', 'Angle of north'), 0, -360, 360, '°'), num('diameter', E('Diameter op papier', 'Diameter on paper'), 24, 10, 80), yes('zon', E('Zonnebaan (21 juni en 21 december)', 'Sun path (21 June and 21 December)'), false), yes('streken', E('Windstreken', 'Compass points'), true)],
  draw(p) {
    const s = sheet(1);
    const r = p.diameter / 2;
    const a = ((p.hoek - 90) * Math.PI) / 180;
    const at = (radius, turn) => [radius * Math.cos(a + turn), radius * Math.sin(a + turn)];
    s.circle(0, 0, r, 'view');
    for (let i = 0; i < 36; i += 1) s.line([at(r, (i * Math.PI) / 18), at(r - (i % 9 ? 0.9 : 2) * (r / 12), (i * Math.PI) / 18)], i % 9 ? 'thin' : 'view');
    const [tip, tail, w] = [at(r * 0.92, 0), at(r * 0.72, Math.PI), r * 0.26];
    const side = (k) => [w * Math.cos(a + (k * Math.PI) / 2) - 0.72 * r * Math.cos(a) * 0.8, w * Math.sin(a + (k * Math.PI) / 2) - 0.72 * r * Math.sin(a) * 0.8];
    s.area([[tip, side(1), [0.4 * tail[0], 0.4 * tail[1]]]]).shape([tip, side(1), [0.4 * tail[0], 0.4 * tail[1]], side(-1)], 'view');
    s.text('N', ...at(r + 2.8, 0), 3.5, { bold: true });
    if (p.streken) for (const [name, t] of [['O', 1], ['Z', 2], ['W', 3]]) s.text(name, ...at(r + 2.3, (t * Math.PI) / 2), 1.8);
    if (p.zon) for (const [date, rise] of [['21 juni', 48], ['21 dec', 128]]) {
      // Where the sun comes up and goes down in the middle of the Netherlands.
      const from = (rise * Math.PI) / 180;
      const own = r + (rise < 90 ? 9 : 6);
      s.arc(0, 0, own, a + from, 2 * Math.PI - 2 * from, 'thin', { dash: 'hidden' });
      s.dot(...at(own, from), 0.6).dot(...at(own, -from), 0.6).text(date, ...at(own + 5, rise < 90 ? from : from * 1.02), 1.6);
    }
    return s;
  },
};

const DIAMETERS = [6, 8, 10, 12, 16, 20, 25, 32].map((d) => [d, `Ø${d}`, `Ø${d}`]);
/** A bent bar as a band of its own thickness, along straight legs with round corners. */
function bar(s, points, d, radius, { closed = false } = {}) {
  const n = points.length;
  const path = [];
  points.forEach((q, i) => {
    if (!closed && (i === 0 || i === n - 1)) { path.push(q); return; }
    const [p, r] = [points[(i + n - 1) % n], points[(i + 1) % n]];
    const unit = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; };
    const [u, v] = [unit(q, p), unit(q, r)];
    const half = Math.acos(Math.max(-1, Math.min(1, u[0] * v[0] + u[1] * v[1]))) / 2;
    if (half > Math.PI / 2 - 0.01) { path.push(q); return; }
    const reach = radius / Math.tan(half);
    const [a, b] = [[q[0] + u[0] * reach, q[1] + u[1] * reach], [q[0] + v[0] * reach, q[1] + v[1] * reach]];
    const m = [u[0] + v[0], u[1] + v[1]]; const l = Math.hypot(...m);
    const c = [q[0] + (m[0] / l) * (radius / Math.sin(half)), q[1] + (m[1] / l) * (radius / Math.sin(half))];
    const from = Math.atan2(a[1] - c[1], a[0] - c[0]);
    let sweep = Math.atan2(b[1] - c[1], b[0] - c[0]) - from;
    if (sweep > Math.PI) sweep -= 2 * Math.PI; if (sweep < -Math.PI) sweep += 2 * Math.PI;
    path.push(...arc(c[0], c[1], radius, radius, from, sweep));
  });
  const all = closed ? [...path, path[0]] : path;
  const edge = (side) => all.map((q, i) => {
    const [a, b] = [all[i - 1] ?? (closed ? all[all.length - 2] : q), all[i + 1] ?? (closed ? all[1] : q)];
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    return [q[0] - ((b[1] - a[1]) / l) * side * (d / 2), q[1] + ((b[0] - a[0]) / l) * side * (d / 2)];
  });
  return s.area([[...edge(1), ...edge(-1).reverse()]]);
}
const STIRRUP = {
  params: [num('b', E('Breedte balk', 'Beam width'), 300, 150, 3000, 'mm', 10), num('h', E('Hoogte balk', 'Beam height'), 500, 150, 3000, 'mm', 10), num('dekking', E('Dekking', 'Cover'), 30, 10, 75), pick('diameter', E('Diameter', 'Diameter'), 8, DIAMETERS.slice(0, 5)), num('afstand', E('Afstand', 'Spacing'), 150, 50, 600, 'mm', 5), pick('vorm', E('Vorm', 'Shape'), 'gesloten', [['gesloten', 'Gesloten beugel', 'Closed stirrup'], ['open', 'Open beugel', 'Open stirrup'], ['speld', 'Haarspeld', 'Hairpin']]), yes('beton', E('Betondoorsnede', 'Concrete section'), true), SIZES, COLOUR, scaleOf(10, [5, 10, 20])],
  draw(p) {
    const s = sheet(p.schaal);
    const d = p.diameter;
    const c = p.dekking + d / 2;
    const [x0, x1, y0, y1] = [c, p.b - c, c, p.h - c];
    const r = 2 * d + d / 2;
    if (x1 - x0 < 4 * r || y1 - y0 < 4 * r) throw new Error('de beugel past niet in deze balk');
    if (p.beton) { if (p.kleur) s.area([[[0, 0], [p.b, 0], [p.b, p.h], [0, p.h]]], HATCHES.beton.tint); s.box(0, 0, p.b, p.h, 'view'); }
    const hook = Math.max(10 * d, 70) / Math.SQRT2;
    if (p.vorm === 'gesloten') {
      bar(s, [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], d, r, { closed: true });
      // The two hooks of 135 degrees in one corner.
      const [t, q] = [Math.SQRT2 - 1, r * (1 - Math.SQRT1_2)];
      bar(s, [[x0, y0 + r], [x0, y0 + r + t * r], [x0 + q + hook, y0 + 2 * r - q + hook]], d, r * 0.999);
      bar(s, [[x0 + r, y0], [x0 + r + t * r, y0], [x0 + 2 * r - q + hook, y0 + q + hook]], d, r * 0.999);
    } else if (p.vorm === 'open') bar(s, [[x0 + 5 * d + r, y0], [x0, y0], [x0, y1], [x1, y1], [x1, y0], [x1 - 5 * d - r, y0]], d, r);
    else bar(s, [[x0, y0], [x0, y1], [x1, y1], [x1, y0]], d, r);
    const [w, h] = [p.b - 2 * p.dekking, p.h - 2 * p.dekking];
    if (p.maten) s.size([p.dekking, p.h], [p.b - p.dekking, p.h], 6, nl(w)).size([0, p.dekking], [0, p.h - p.dekking], -6, nl(h));
    const from = p.b + s.mm(4);
    const cut = p.vorm === 'gesloten' ? 2 * (w + h) + 20 * d : p.vorm === 'open' ? w + 2 * h + 10 * d : w + 2 * h;
    s.line([[x1, p.h * 0.4], [from, p.h * 0.4]], 'thin').arrow(x1 + d / 2, p.h * 0.4, Math.PI, 1.6);
    s.text(`${p.vorm === 'speld' ? 'hsp' : 'bgl'} Ø${d}-${nl(p.afstand)}`, from + s.mm(1), p.h * 0.4, 2.5, { align: 'start', bold: true }).text(`lengte ca. ${nl(Math.round(cut / 10) * 10)}`, from + s.mm(1), p.h * 0.4 + s.mm(4), 1.8, { align: 'start' });
    return s;
  },
};
const BARS = {
  params: [num('aantal', E('Aantal', 'Number'), 5, 1, 40, null), pick('diameter', E('Diameter', 'Diameter'), 16, DIAMETERS), num('hoh', E('Afstand hart op hart', 'Centre spacing'), 60, 20, 500, 'mm', 5), text('merk', E('Merk', 'Mark'), '1'), text('tekst', E('Toevoeging', 'Addition'), 'onder'), scaleOf(10, [5, 10, 20])],
  draw(p) {
    const s = sheet(p.schaal);
    const last = (p.aantal - 1) * p.hoh;
    const up = -s.mm(9);
    for (let i = 0; i < p.aantal; i += 1) { s.dot(i * p.hoh, 0, p.diameter / 2).line([[i * p.hoh, 0], [i * p.hoh + s.mm(4), up]], 'thin'); }
    const x = last + s.mm(4);
    s.line([[s.mm(4), up], [x + s.mm(6), up]], 'view').circle(x + s.mm(9), up, s.mm(3), 'view').text(p.merk, x + s.mm(9), up, 2.2);
    s.text(`${p.aantal}Ø${p.diameter}`, x + s.mm(13.5), up, 2.8, { align: 'start', bold: true }).text(p.tekst, x + s.mm(13.5), up + s.mm(4), 1.8, { align: 'start' });
    return s;
  },
};

const WOODS = [['hout', 'Naaldhout', 'Softwood'], ['hardhout', 'Loofhout', 'Hardwood']];
const TIMBER = {
  params: [num('b', E('Breedte', 'Width'), 71, 10, 400), num('h', E('Hoogte', 'Height'), 196, 10, 2000), pick('soort', E('Houtsoort', 'Wood'), 'hout', WOODS), pick('aanzicht', E('Aanzicht', 'View'), 'doorsnede', [['doorsnede', 'Kopse doorsnede', 'Cross-section'], ['langs', 'Langsdoorsnede', 'Lengthwise section'], ['zij', 'Aanzicht', 'Side view']]), num('lamel', E('Lameldikte (0 is massief)', 'Lamella thickness (0 is solid)'), 0, 0, 50), num('lengte', E('Lengte bij langs en aanzicht', 'Length for the long views'), 600, 100, 12000), SIZES, COLOUR, scaleOf(5, [1, 2, 5, 10, 20])],
  draw(p) {
    const s = sheet(p.schaal);
    const w = p.aanzicht === 'doorsnede' ? p.b : p.lengte;
    const loop = [[0, 0], [w, 0], [w, p.h], [0, p.h]];
    if (p.aanzicht === 'zij') { if (p.kleur) s.area([loop], HATCHES.hout.tint); s.shape(loop, 'view'); } else s.cut([loop], p.aanzicht === 'langs' ? 'langs' : p.soort, { colour: p.kleur });
    if (p.lamel >= 5) for (let y = p.lamel; y < p.h - 1; y += p.lamel) s.line([[0, y], [w, y]], 'view');
    if (p.aanzicht === 'doorsnede') { const o = s.mm(4); s.line([[p.b / 2, -o], [p.b / 2, p.h + o]], 'axis').line([[-o, p.h / 2], [p.b + o, p.h / 2]], 'axis'); }
    if (p.maten) { if (p.aanzicht === 'doorsnede') s.size([0, p.h], [p.b, p.h], 9); s.size([w, 0], [w, p.h], 9); }
    s.text(`${nl(p.b)} x ${nl(p.h)}`, w / 2, -s.mm(7), 2.5, { bold: true });
    return s;
  },
};
const ROUND = {
  params: [num('diameter', E('Diameter', 'Diameter'), 400, 150, 3000), pick('materiaal', E('Materiaal', 'Material'), 'beton', [['beton', 'Beton', 'Concrete'], ['prefab', 'Prefab beton', 'Precast concrete'], ...WOODS]), num('staven', E('Aantal staven', 'Number of bars'), 8, 0, 40, null), pick('staaf', E('Diameter staven', 'Bar diameter'), 16, DIAMETERS), pick('beugel', E('Diameter beugel', 'Stirrup diameter'), 8, DIAMETERS.slice(0, 5)), num('dekking', E('Dekking', 'Cover'), 35, 10, 120), SIZES, COLOUR, scaleOf(10, [5, 10, 20, 50])],
  draw(p) {
    const s = sheet(p.schaal);
    const r = p.diameter / 2;
    s.cut([arc(0, 0, r, r).slice(0, -1)], p.materiaal, { colour: p.kleur });
    const concrete = ['beton', 'prefab'].includes(p.materiaal);
    if (concrete && p.staven) {
      const hoop = r - p.dekking;
      const ring = hoop - p.beugel - p.staaf / 2;
      if (ring < p.staaf) throw new Error('de wapening past niet in deze doorsnede');
      s.area([arc(0, 0, hoop, hoop).slice(0, -1), arc(0, 0, hoop - p.beugel, hoop - p.beugel).slice(0, -1)]);
      for (let i = 0; i < p.staven; i += 1) { const a = (i / p.staven) * 2 * Math.PI - Math.PI / 2; s.dot(ring * Math.cos(a), ring * Math.sin(a), p.staaf / 2); }
      const [x, y] = [r + s.mm(6), -r * 0.7];
      s.line([[ring * Math.cos(-0.785), ring * Math.sin(-0.785)], [r * 0.95, y], [x, y]], 'thin').text(`${p.staven}Ø${p.staaf}`, x + s.mm(1), y, 2.2, { align: 'start', bold: true }).text(`bgl Ø${p.beugel}`, x + s.mm(1), y + s.mm(3.8), 1.8, { align: 'start' });
    }
    const o = r + s.mm(4);
    s.line([[-o, 0], [o, 0]], 'axis').line([[0, -o], [0, o]], 'axis');
    if (p.maten) s.size([-r, r], [r, r], 8, `Ø${nl(p.diameter)}`);
    return s;
  },
};

const PILE = {
  params: [pick('vorm', E('Vorm', 'Shape'), 'vierkant', [['vierkant', 'Vierkant', 'Square'], ['rond', 'Rond', 'Round'], ['buis', 'Stalen buis', 'Steel tube']]), num('maat', E('Schachtmaat', 'Shaft size'), 320, 80, 2000, 'mm', 10), text('nummer', E('Paalnummer', 'Pile number'), '1'), num('niveau', E('Paalpuntniveau', 'Pile toe level'), -14, -80, 50, 'm', 0.1), num('kop', E('Afhakhoogte', 'Cut-off level'), -900, -20000, 20000), num('belasting', E('Paalbelasting (0 is geen)', 'Pile load (0 is none)'), 650, 0, 100000, 'kN'), COLOUR, scaleOf(50, [20, 50, 100, 200])],
  draw(p) {
    const s = sheet(p.schaal);
    const h = p.maat / 2;
    const o = h + s.mm(3);
    const loop = p.vorm === 'vierkant' ? [[-h, -h], [h, -h], [h, h], [-h, h]] : arc(0, 0, h, h).slice(0, -1);
    if (p.kleur) s.area([loop], HATCHES.prefab.tint);
    s.shape(loop, 'cut');
    if (p.vorm === 'buis') s.circle(0, 0, h - Math.max(8, s.mm(0.5)), 'view');
    s.area([p.vorm === 'vierkant' ? [[0, 0], [h, -h], [h, h]] : [[0, 0], ...arc(0, 0, h, h, -Math.PI / 4, Math.PI / 2)]]);
    if (p.vorm === 'vierkant') s.line([[-h, -h], [h, h]], 'thin').line([[-h, h], [h, -h]], 'thin');
    s.line([[-o, 0], [o, 0]], 'axis').line([[0, -o], [0, o]], 'axis');
    const x = o + s.mm(1);
    s.circle(x + s.mm(3), -s.mm(5), s.mm(3), 'view').text(p.nummer, x + s.mm(3), -s.mm(5), 2.5, { bold: true });
    const rows = [`${p.vorm === 'vierkant' ? `${nl(p.maat)}x${nl(p.maat)}` : `Ø${nl(p.maat)}`}`, `ppn ${p.niveau < 0 ? '-' : '+'}${nl(Math.abs(p.niveau), 2)} m NAP`, `afh ${levelText(p.kop)}`, ...(p.belasting ? [`${nl(p.belasting)} kN`] : [])];
    rows.forEach((row, i) => s.text(row, x + (i ? 0 : s.mm(7.5)), i ? s.mm(-3.6 + i * 3.2) + s.mm(1.6) : -s.mm(5), 1.8, { align: 'start' }));
    return s;
  },
};
const TOE = {
  params: [num('niveau', E('Paalpuntniveau', 'Pile toe level'), -14, -80, 50, 'm', 0.1), num('kop', E('Bovenkant paal', 'Top of pile'), -0.9, -80, 50, 'm', 0.1), text('referentie', E('Referentie', 'Reference'), 'NAP'), text('zone', E('Gebied', 'Zone'), 'A')],
  draw(p) {
    const s = sheet(1);
    const f = (v) => `${v < 0 ? '-' : '+'}${nl(Math.abs(v), 2)} m ${p.referentie}`;
    const w = Math.max(46, wideOf(f(p.niveau), 2.2) + 24);
    s.box(0, 0, w, 15, 'view').line([[10, 0], [10, 15]], 'view').line([[10, 7.5], [w, 7.5]], 'thin').text(p.zone, 5, 7.6, 4, { bold: true });
    s.text('bk paal', 12, 3.9, 1.8, { align: 'start' }).text(f(p.kop), w - 2, 3.9, 2.2, { align: 'end' }).text('ppn', 12, 11.4, 1.8, { align: 'start' }).text(f(p.niveau), w - 2, 11.4, 2.2, { align: 'end', bold: true });
    return s;
  },
};
const CPT = {
  params: [text('nummer', E('Nummer', 'Number'), 'DKM-01'), num('maaiveld', E('Maaiveld', 'Ground level'), 0.35, -20, 400, 'm', 0.01), num('diepte', E('Sondeerdiepte', 'Depth of the sounding'), -25, -120, 300, 'm', 0.1), yes('kleef', E('Met kleefmeting', 'With sleeve friction'), true), yes('water', E('Met waterspanning', 'With pore pressure'), false), yes('uitgevoerd', E('Uitgevoerd', 'Carried out'), true)],
  draw(p) {
    const s = sheet(1);
    const [w, h] = [3.6, 6.2];
    const loop = [[-w, -h], [w, -h], [0, 0]];
    if (p.uitgevoerd) s.area([loop]);
    s.shape(loop, 'cut').line([[-6, 0], [6, 0]], 'axis').line([[0, -9.5], [0, 4]], 'axis');
    if (p.kleef) s.line([[-w, -h - 1.4], [w, -h - 1.4]], 'cut');
    if (p.water) s.circle(0, -h - (p.kleef ? 3.4 : 2), 1.2, 'view');
    const f = (v) => `${v < 0 ? '-' : '+'}${nl(Math.abs(v), 2)}`;
    s.text(p.nummer, 7.5, -5.4, 2.8, { align: 'start', bold: true }).text(`mv ${f(p.maaiveld)} m NAP`, 7.5, -1.3, 1.8, { align: 'start' }).text(`tot ${f(p.diepte)} m NAP`, 7.5, 2, 1.8, { align: 'start' });
    return s;
  },
};

const SUPPORT = {
  params: [pick('type', E('Soort', 'Kind'), 'scharnier', [['scharnier', 'Scharnier', 'Pinned'], ['rol', 'Rol', 'Roller'], ['inklemming', 'Inklemming', 'Fixed'], ['veer', 'Veer', 'Spring'], ['rotatieveer', 'Rotatieveer', 'Rotational spring']]), text('naam', E('Naam', 'Name'), 'A'), yes('reacties', E('Reactiekrachten', 'Reactions'), false), num('staaf', E('Lengte staaf op papier', 'Member length on paper'), 18, 0, 60)],
  draw(p) {
    const s = sheet(1);
    const ground = (y, half) => { s.line([[-half, y], [half, y]], 'cut'); for (let x = -half + 0.4; x <= half - 0.2; x += 1.5) s.line([[x + 0.6, y], [x - 0.9, y + 1.8]], 'thin'); };
    const [w, h] = [2.6, 4.4];
    if (p.staaf) s.line([[0, 0], [p.staaf, 0]], 'bold');
    let low = h;
    if (p.type === 'inklemming') {
      s.line([[0, -4], [0, 4]], 'bold');
      for (let y = -3.6; y <= 4.2; y += 1.4) s.line([[0, y - 0.4], [-1.8, y + 1]], 'thin');
    } else if (p.type === 'veer' || p.type === 'rotatieveer') {
      if (p.type === 'veer') {
        s.line([[0, 0], [0, 1.2], ...Array.from({ length: 7 }, (_, i) => [i % 2 ? -1.6 : 1.6, 1.8 + i * 0.9]), [0, 8], [0, 9.2]], 'view'); low = 9.2;
      } else {
        const spiral = Array.from({ length: 73 }, (_, i) => { const a = (i * Math.PI) / 18; const r = 0.4 + i * 0.035; return [r * Math.cos(a), 0.2 + r * Math.sin(a)]; });
        const [ex, ey] = spiral.at(-1);
        low = 7;
        s.line(spiral, 'view').line([[ex, ey], [ex, low]], 'view');
      }
      ground(low, 3.6);
    } else {
      s.shape([[0, 0], [w, h], [-w, h]], 'cut');
      if (p.type === 'rol') { for (const x of [-1.5, 1.5]) s.circle(x, h + 0.95, 0.7, 'view'); low = h + 1.9; }
      ground(low, 4);
    }
    if (p.type !== 'inklemming') s.area([arc(0, 0, 0.9, 0.9).slice(0, -1)], [255, 255, 255]).circle(0, 0, 0.9, 'cut');
    s.text(p.naam, p.type === 'inklemming' ? -4.5 : -4.6, p.type === 'inklemming' ? 0 : 1, 2.8, { bold: true });
    if (p.reacties) {
      const y = low + 11;
      s.line([[0, y], [0, low + 5]], 'view').arrow(0, low + 3, -Math.PI / 2, 2.6).text(`R${p.naam};v`, 1.6, y - 2, 2, { align: 'start' });
      if (p.type !== 'rol' && p.type !== 'veer') s.line([[-15, 0], [-9, 0]], 'view').arrow(-7, 0, 0, 2.6).text(`R${p.naam};h`, -12, -2.4, 2);
      if (p.type === 'inklemming') s.arc(0, 0, 6.5, Math.PI * 0.62, Math.PI * 0.76, 'view').arrow(...[6.5 * Math.cos(Math.PI * 1.38), 6.5 * Math.sin(Math.PI * 1.38)], Math.PI * 1.9, 2.4).text(`M${p.naam}`, -3, -8.6, 2);
    }
    return s;
  },
};
const LOADS = [['G', 'Blijvend (G)', 'Permanent (G)'], ['Q', 'Veranderlijk (Q)', 'Variable (Q)'], ['F', 'Kracht (F)', 'Force (F)']];
const FORCE = {
  params: [pick('symbool', E('Soort', 'Kind'), 'F', LOADS), text('index', E('Index', 'Index'), 'Ed'), num('kracht', E('Kracht', 'Force'), 10, 0, 1000000, 'kN', 0.1), num('hoek', E('Hoek met de loodlijn', 'Angle from vertical'), 0, -180, 180, '°'), num('lengte', E('Lengte pijl op papier', 'Arrow length on paper'), 14, 6, 60), yes('ontbind', E('Ontbonden in x en z', 'Resolved in x and z'), false)],
  draw(p) {
    const s = sheet(1);
    const a = ((90 - p.hoek) * Math.PI) / 180;
    const [dx, dy] = [Math.cos(a), Math.sin(a)];
    const from = [-dx * p.lengte, -dy * p.lengte];
    s.line([from, [-dx * 3, -dy * 3]], 'cut').arrow(0, 0, a, 3.6).dot(0, 0, 0.5);
    if (p.ontbind && Math.abs(dx) > 0.02 && Math.abs(dy) > 0.02) {
      s.line([from, [from[0], 0], [0, 0]], 'hidden').arrow(from[0], 0, dy > 0 ? Math.PI / 2 : -Math.PI / 2, 2).arrow(0, 0, dx > 0 ? 0 : Math.PI, 2);
      s.text(nl(Math.abs(p.kracht * dx), 1), from[0] / 2, dy > 0 ? 2.6 : -2.6, 1.8).text(nl(Math.abs(p.kracht * dy), 1), from[0] - Math.sign(dx) * 1.4, from[1] / 2, 1.8, { align: dx > 0 ? 'end' : 'start' });
    }
    const up = dy >= 0 ? -1 : 1;
    s.text(`${p.symbool}${p.index} = ${nl(p.kracht, Number.isInteger(p.kracht) ? 0 : 1)} kN`, from[0], from[1] + up * 2.6, 2.5, { bold: true });
    return s;
  },
};
const MOMENT = {
  params: [text('index', E('Index', 'Index'), 'Ed'), num('waarde', E('Waarde', 'Value'), 10, 0, 1000000, 'kNm', 0.1), pick('richting', E('Richting', 'Direction'), 'rechtsom', [['rechtsom', 'Rechtsom', 'Clockwise'], ['linksom', 'Linksom', 'Anticlockwise']]), num('straal', E('Straal op papier', 'Radius on paper'), 6, 3, 30)],
  draw(p) {
    const s = sheet(1);
    const r = p.straal;
    const [from, sweep] = [Math.PI * 0.8, Math.PI * 1.36];
    const end = from + sweep;
    const lead = 2.6 / r;
    s.arc(0, 0, r, from, sweep - lead * 0.6, 'cut').arrow(r * Math.cos(end), r * Math.sin(end), end + Math.PI / 2 - lead * 0.45, 3.4).dot(0, 0, 0.5);
    if (p.richting === 'linksom') mirrored(s.marks);
    s.text(`M${p.index} = ${nl(p.waarde, Number.isInteger(p.waarde) ? 0 : 1)} kNm`, 0, -r - 2.8, 2.5, { bold: true });
    return s;
  },
};

const CRANE = {
  params: [num('vlucht', E('Vlucht', 'Reach'), 50, 10, 90, 'm'), num('contra', E('Contragiek', 'Counter-jib'), 14, 5, 30, 'm'), num('voet', E('Fundatie of kruisframe', 'Base or cross frame'), 6, 2, 12, 'm', 0.1), num('hoek', E('Stand van de giek', 'Position of the jib'), 25, -180, 180, '°'), num('top', E('Last aan de top', 'Load at the tip'), 1.5, 0, 50, 't', 0.1), num('max', E('Grootste last', 'Largest load'), 8, 0, 200, 't', 0.1), yes('ringen', E('Afstandsringen', 'Distance rings'), true), COLOUR, scaleOf(1000, [200, 500, 1000])],
  draw(p) {
    const s = sheet(p.schaal);
    const [R, C, F] = [p.vlucht, p.contra, p.voet].map((v) => v * 1000);
    if (p.kleur) s.area([arc(0, 0, R, R).slice(0, -1)], [255, 247, 224]);
    s.circle(0, 0, R, 'view', { dash: 'above' });
    if (p.ringen) for (let r = 10000; r < R - 2000; r += 10000) s.circle(0, 0, r, 'thin', { dash: 'hidden' }).text(`${r / 1000}`, 0, r, 1.6);
    s.box(-F / 2, -F / 2, F / 2, F / 2, 'view').line([[-F / 2, -F / 2], [F / 2, F / 2]], 'thin').line([[-F / 2, F / 2], [F / 2, -F / 2]], 'thin');
    const a = (-p.hoek * Math.PI) / 180;
    const at = (u, v) => [u * Math.cos(a) - v * Math.sin(a), u * Math.sin(a) + v * Math.cos(a)];
    const h = Math.max(700, s.mm(0.8));
    const jib = [at(0, -h), at(R - 1500, -h), at(R, 0), at(R - 1500, h), at(0, h)];
    s.area([jib], [255, 255, 255]).shape(jib, 'cut');
    const bay = Math.max(2500, s.mm(4));
    const zig = [];
    for (let u = h, k = 0; u < R - 1500; u += bay, k += 1) zig.push(at(u, k % 2 ? h : -h));
    s.line(zig, 'thin');
    s.area([[at(-C, -h), at(0, -h), at(0, h), at(-C, h)]], [255, 255, 255]).shape([at(-C, -h), at(0, -h), at(0, h), at(-C, h)], 'cut');
    s.area([[at(-C, -h * 1.8), at(-C + C * 0.25, -h * 1.8), at(-C + C * 0.25, h * 1.8), at(-C, h * 1.8)]], [70, 74, 80]);
    const m = Math.max(1000, s.mm(1.2));
    s.area([[at(-m, -m), at(m, -m), at(m, m), at(-m, m)]], [255, 255, 255]).shape([at(-m, -m), at(m, -m), at(m, m), at(-m, m)], 'cut').line([at(-m, -m), at(m, m)], 'view').line([at(-m, m), at(m, -m)], 'view');
    const [hx, hy] = at(R * 0.7, 0);
    s.area([arc(hx, hy, s.mm(1), s.mm(1)).slice(0, -1)], [232, 134, 0]).circle(hx, hy, s.mm(1), 'view');
    s.text(`vlucht ${nl(p.vlucht)} m`, 0, -R * 0.62, 2.5, { bold: true }).text(`${nl(p.top, 1)} t aan de top, ${nl(p.max, 1)} t maximaal`, 0, -R * 0.62 + s.mm(4), 1.8);
    return s;
  },
};
const VEHICLES = [['auto', 'Personenauto', 'Car', 4.8, 1.8, 2.8, 0.95, 5.9], ['bestel', 'Bestelbus', 'Van', 5.9, 2.0, 3.6, 1.0, 6.7], ['bakwagen', 'Bakwagen', 'Rigid lorry', 10.0, 2.55, 5.6, 1.4, 10.2], ['vuilnis', 'Vuilniswagen', 'Refuse lorry', 10.2, 2.55, 5.3, 1.5, 10.5], ['brandweer', 'Brandweerauto', 'Fire engine', 8.0, 2.55, 4.5, 1.5, 9.0]];
/** The outline of a vehicle seen from above, its nose at x = 0 and along negative x. */
const vehicle = (s, put, l, w, van) => {
  const r = van ? 150 : 500;
  const corner = (x, y, a) => arc(x, y, r, r, a, Math.PI / 2);
  s.shape([...corner(-r, -w / 2 + r, -Math.PI / 2), ...corner(-r, w / 2 - r, 0), ...corner(-l + r, w / 2 - r, Math.PI / 2), ...corner(-l + r, -w / 2 + r, Math.PI)].slice(0, -1).map(put), 'view');
  if (van) return s.line([put([-l * 0.22, -w / 2]), put([-l * 0.22, w / 2])], 'thin').shape([[-300, -w * 0.42], [-700, -w * 0.38], [-700, w * 0.38], [-300, w * 0.42]].map(put), 'thin');
  s.shape([[-l * 0.27, -w * 0.41], [-l * 0.4, -w * 0.35], [-l * 0.4, w * 0.35], [-l * 0.27, w * 0.41]].map(put), 'thin').shape([[-l * 0.74, -w * 0.35], [-l * 0.86, -w * 0.4], [-l * 0.86, w * 0.4], [-l * 0.74, w * 0.35]].map(put), 'thin');
  for (const side of [-1, 1]) s.line([[-l * 0.42, side * w * 0.36], [-l * 0.72, side * w * 0.36]].map(put), 'thin').shape([[-l * 0.36, side * w * 0.5], [-l * 0.33, side * w * 0.57], [-l * 0.31, side * w * 0.5]].map(put), 'thin');
  return s;
};
const TURNING = {
  params: [pick('voertuig', E('Voertuig', 'Vehicle'), 'vuilnis', VEHICLES.map(([v, a, b]) => [v, a, b])), num('straal', E('Buitenstraal voorwiel (0 is die van het voertuig)', 'Outer radius front wheel (0 is that of the vehicle)'), 0, 0, 40, 'm', 0.1), num('hoek', E('Bocht', 'Bend'), 180, 30, 360, '°'), num('marge', E('Vrije ruimte', 'Clearance'), 0.5, 0, 3, 'm', 0.1), COLOUR, scaleOf(200, [100, 200, 500])],
  draw(p) {
    const s = sheet(p.schaal);
    const [, name, , l, w, base, nose, own] = VEHICLES.find(([v]) => v === p.voertuig);
    const R = p.straal || own;
    // The rear axle turns round the centre; the front wheel runs over R.
    if (R <= base + w / 2) throw new Error('de straal is te klein voor dit voertuig');
    const rear = Math.sqrt(R * R - base * base) - w;
    if (rear <= 0) throw new Error('de straal is te klein voor dit voertuig');
    const outer = Math.hypot(rear + w, base + nose);
    const [ri, ro] = [Math.max(0, rear - p.marge) * 1000, (outer + p.marge) * 1000];
    const turn = (p.hoek * Math.PI) / 180;
    const [a, sweep] = [-Math.PI, turn];
    const whole = p.hoek >= 360;
    const band = (r0, r1) => (whole ? [arc(0, 0, r1, r1).slice(0, -1), arc(0, 0, r0, r0).slice(0, -1)] : [[...arc(0, 0, r1, r1, a, sweep), ...arc(0, 0, r0, r0, a + sweep, -sweep)]]);
    if (p.kleur) { s.area(band(ri, ro), [226, 236, 226]); s.area(band(rear * 1000, outer * 1000), [203, 222, 203]); }
    for (const [r, pen, dash] of [[ri, 'thin', 'hidden'], [rear * 1000, 'view'], [R * 1000, 'thin', 'axis'], [outer * 1000, 'view'], [ro, 'thin', 'hidden']]) s.arc(0, 0, r, a, sweep, pen, { dash });
    const at = a + Math.min(turn * 0.5, Math.PI * 0.5) ;
    const middle = (rear + w / 2) * 1000;
    // Forward is the direction in which the angle grows.
    const put = ([x, y]) => { const [u, v] = [x + (base + nose) * 1000, middle - y]; const [c, q] = [Math.cos(at), Math.sin(at)]; return [v * c - u * q, v * q + u * c]; };
    vehicle(s, put, l * 1000, w * 1000, p.voertuig !== 'auto');
    const o = s.mm(2.5);
    s.line([[-o, 0], [o, 0]], 'thin').line([[0, -o], [0, o]], 'thin');
    const e = a + sweep * 0.86;
    s.line([[0, 0], [outer * 1000 * Math.cos(e), outer * 1000 * Math.sin(e)]], 'thin').arrow(outer * 1000 * Math.cos(e), outer * 1000 * Math.sin(e), e, 2);
    const low = whole ? ro : Math.max(0, ro * Math.sin(a + sweep), 0);
    s.text(name, 0, low + s.mm(5), 2.5, { bold: true }).text(`buiten R ${nl(outer, 1)} m, binnen R ${nl(rear, 1)} m`, 0, low + s.mm(9), 1.8).text(`vrije ruimte ${nl(p.marge, 1)} m`, 0, low + s.mm(12.4), 1.8);
    return s;
  },
};
const CABIN = {
  params: [num('lengte', E('Lengte', 'Length'), 6000, 2000, 15000, 'mm', 10), num('breedte', E('Breedte', 'Width'), 2450, 1500, 6000, 'mm', 10), pick('gebruik', E('Gebruik', 'Use'), 'schaft', [['schaft', 'Schaftruimte', 'Canteen'], ['kantoor', 'Kantoor', 'Office'], ['toilet', 'Toiletunit', 'Toilet unit'], ['opslag', 'Opslagcontainer', 'Storage container']]), text('nummer', E('Nummer', 'Number'), 'K1'), num('lagen', E('Aantal lagen', 'Number of storeys'), 1, 1, 4, null), SIZES, COLOUR, scaleOf(100, [50, 100, 200])],
  draw(p) {
    const s = sheet(p.schaal);
    const [L, B, t] = [p.lengte, p.breedte, 100];
    const outer = [[0, 0], [L, 0], [L, B], [0, B]];
    const inner = [[t, t], [L - t, t], [L - t, B - t], [t, B - t]];
    if (p.kleur) s.area([outer], [238, 242, 246]);
    const [d0, d1] = p.gebruik === 'opslag' ? [L - t, L] : [L - 1200, L - 300];
    s.area([outer, inner], [70, 74, 80]);
    const opening = (x0, y0, x1, y1) => s.area([[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]], [255, 255, 255]);
    if (p.gebruik === 'opslag') { opening(L - t, 150, L, B - 150); const h = (B - 300) / 2; for (const [y, k] of [[150, -1], [B - 150, 1]]) s.line([[L, y], [L + h * 0.7, y + k * h * 0.7]], 'cut').arc(L, y, h, k < 0 ? -Math.PI / 4 : Math.PI / 4, k < 0 ? (3 * Math.PI) / 4 : (-3 * Math.PI) / 4, 'thin'); } else {
      opening(d0, B - t, d1, B);
      s.line([[d0, B], [d0, B + d1 - d0]], 'cut').arc(d0, B, d1 - d0, 0, Math.PI / 2, 'thin');
      const n = Math.max(1, Math.floor((L - 1800) / 2000));
      for (let i = 0; i < n; i += 1) { const x = 700 + i * 2000; opening(x, 0, x + 1200, t); s.box(x, 0, x + 1200, t, 'thin').line([[x, t / 2], [x + 1200, t / 2]], 'thin'); }
      if (p.gebruik === 'schaft') for (let x = 700; x + 1200 < d0 - 200; x += 2000) { s.box(x, B / 2 - 350, x + 1200, B / 2 + 350, 'view'); for (const y of [B / 2 - 650, B / 2 + 450]) s.box(x, y, x + 1200, y + 200, 'thin'); }
      if (p.gebruik === 'kantoor') for (let x = 700; x + 1500 < d0 - 100; x += 2000) s.box(x, t, x + 1500, t + 800, 'view').circle(x + 750, t + 1150, 250, 'thin');
      if (p.gebruik === 'toilet') for (let x = t; x + 900 < d0 - 100; x += 950) s.line([[x + 900, t], [x + 900, t + 1200]], 'view').line([[x, t + 1200], [x + 150, t + 1200]], 'view').shape(arc(x + 450, t + 380, 170, 250).slice(0, -1), 'thin').box(x + 270, t, x + 630, t + 140, 'thin');
    }
    for (const loop of [outer, inner]) s.shape(loop, 'view');
    const name = CABIN.params[2].options.find((o) => o.value === p.gebruik).label;
    s.text(`${p.nummer}  ${name}`, L / 2, -s.mm(p.maten ? 9.5 : 4), 2.5, { bold: true });
    if (p.lagen > 1) s.text(`${p.lagen} lagen`, L / 2, -s.mm(p.maten ? 13 : 7.5), 1.8);
    if (p.maten) s.size([0, 0], [L, 0], -4).size([0, 0], [0, B], -5);
    return s;
  },
};
const PARKING = {
  params: [pick('soort', E('Soort', 'Kind'), 'gewoon', [['gewoon', 'Gewoon', 'Standard'], ['laad', 'Laadplaats', 'Charging bay'], ['gehandicapt', 'Gehandicapten', 'Accessible']]), num('aantal', E('Aantal vakken', 'Number of bays'), 3, 1, 40, null), num('breedte', E('Breedte vak', 'Bay width'), 2500, 1800, 5000, 'mm', 10), num('lengte', E('Lengte vak', 'Bay length'), 5000, 2000, 8000, 'mm', 10), num('hoek', E('Hoek met de rijbaan', 'Angle with the lane'), 90, 30, 90, '°'), num('eerste', E('Nummer eerste vak', 'Number of first bay'), 1, 0, 100000, null), yes('auto', E('Auto in het eerste vak', 'Car in the first bay'), true), SIZES, COLOUR, scaleOf(100, [50, 100, 200, 500])],
  draw(p) {
    const s = sheet(p.schaal);
    const a = (p.hoek * Math.PI) / 180;
    const wide = p.breedte / Math.sin(a);
    const lean = p.lengte * Math.cos(a); const high = p.lengte * Math.sin(a);
    const at = (x, v) => [x + (v / p.lengte) * lean, -(v / p.lengte) * high];
    const total = p.aantal * wide;
    if (p.kleur) s.area([[at(0, 0), at(total, 0), at(total, p.lengte), at(0, p.lengte)]], { gewoon: [236, 236, 236], laad: [222, 240, 222], gehandicapt: [219, 232, 246] }[p.soort]);
    for (let i = 0; i <= p.aantal; i += 1) s.line([at(i * wide, 0), at(i * wide, p.lengte)], 'cut');
    s.line([at(0, p.lengte), at(total, p.lengte)], 'view');
    for (let i = 0; i < p.aantal; i += 1) {
      const [x, y] = at((i + 0.5) * wide, p.lengte * 0.12);
      s.text(p.eerste + i, x, y, 2);
      const [cx, cy] = at((i + 0.5) * wide, p.lengte * 0.52);
      if (p.auto && i === 0) { const [c, q] = [Math.cos(-a), Math.sin(-a)]; const l = Math.min(4600, p.lengte - 500); const w = Math.min(1800, p.breedte - 500); vehicle(s, ([u, v]) => [cx + (u + l / 2) * c - v * q, cy + (u + l / 2) * q + v * c], l, w); } else if (p.soort === 'laad') {
        const z = s.mm(1.6); s.area([[[cx + 0.3 * z, cy - 2 * z], [cx - z, cy + 0.3 * z], [cx - 0.1 * z, cy + 0.3 * z], [cx - 0.4 * z, cy + 2 * z], [cx + z, cy - 0.4 * z], [cx + 0.1 * z, cy - 0.4 * z]]]);
      } else if (p.soort === 'gehandicapt') {
        const z = s.mm(0.9);
        s.dot(cx - 0.4 * z, cy - 3.2 * z, 0.75 * z).line([[cx - 0.4 * z, cy - 2.2 * z], [cx - 0.2 * z, cy + 0.4 * z], [cx + 1.8 * z, cy + 0.4 * z], [cx + 2.4 * z, cy + 2.6 * z], [cx + 3.2 * z, cy + 2.3 * z]], 'cut').line([[cx - 0.3 * z, cy - 1.1 * z], [cx + 1.4 * z, cy - 1.1 * z]], 'cut').arc(cx - 0.2 * z, cy + 1.2 * z, 2 * z, Math.PI * 0.1, Math.PI * 1.2, 'cut');
      } else s.text('P', cx, cy, 5, { bold: true });
    }
    if (p.maten) { s.size(at(0, 0), at(wide, 0), 5); if (p.hoek === 90) s.size(at(total, p.lengte), at(total, 0), 5); }
    return s;
  },
};

/** Half an egg: straight at the back and round at the front, w wide and d deep from y = 0. */
const pan = (w, y0, y1, straight, power = 2.3) => {
  const [a, b] = [w / 2, y1 - y0 - straight];
  const curve = Array.from({ length: 33 }, (_, i) => { const t = (i * Math.PI) / 32; const f = (v) => Math.sign(v) * Math.abs(v) ** (2 / power); return [a * f(Math.cos(t)), y0 + straight + b * f(Math.sin(t))]; });
  return [[a, y0], ...curve, [-a, y0]];
};
const egg = (cx, cy, a, front, back) => Array.from({ length: 48 }, (_, i) => { const t = (i * Math.PI) / 24; return [cx + a * Math.cos(t), cy + (Math.sin(t) > 0 ? front : back) * Math.sin(t)]; });
const room = (s, w, d) => { const [x, y] = [Math.max(900, w + 400) / 2, d + 600]; return s.line([[-x, 0], [-x, y], [x, y], [x, 0]], 'thin', { dash: 'hidden' }); };
const wallLine = (s, half) => { s.line([[-half, 0], [half, 0]], 'cut'); for (let x = -half + s.mm(1); x <= half; x += s.mm(1.8)) s.line([[x, 0], [x - s.mm(1), -s.mm(1)]], 'thin'); return s; };
const USE = [yes('ruimte', E('Gebruiksruimte', 'Space for use'), true), SIZES, scaleOf(20, [10, 20, 50])];
const toilet = (s, w, d, back) => {
  s.shape(pan(w, back, d, (d - back) * 0.3), 'view').shape(pan(w - 34, back + 40, d - 17, (d - back) * 0.24), 'thin');
  const c = back + (d - back) * 0.52;
  s.shape(egg(0, c, w * 0.3, (d - back) * 0.34, (d - back) * 0.28), 'view').shape(egg(0, c - 20, w * 0.16, (d - back) * 0.14, (d - back) * 0.12), 'thin');
  for (const x of [-75, 75]) s.circle(x, back + 24, 11, 'thin');
};
const WALL_WC = {
  params: [num('breedte', E('Breedte', 'Width'), 360, 280, 500), num('diepte', E('Diepte', 'Depth'), 530, 400, 800), num('voorzet', E('Diepte voorzetwand', 'Depth of the lining wall'), 150, 0, 400), ...USE],
  draw(p) {
    const s = sheet(p.schaal);
    toilet(s, p.breedte, p.diepte, 0);
    const half = Math.max(450, p.breedte / 2 + 200);
    if (p.voorzet) { s.cut([[[-half, -p.voorzet], [half, -p.voorzet], [half, 0], [-half, 0]]], 'gips', { pen: 'view' }).area([[[-123, -14], [123, -14], [123, 0], [-123, 0]]], [255, 255, 255]).box(-123, -14, 123, 0, 'view'); } else wallLine(s, half);
    if (p.ruimte) room(s, p.breedte, p.diepte);
    if (p.maten) s.size([-p.breedte / 2, 0], [-p.breedte / 2, p.diepte], -4).size([-p.breedte / 2, p.diepte], [p.breedte / 2, p.diepte], 5);
    return s;
  },
};
const FLOOR_WC = {
  params: [num('breedte', E('Breedte', 'Width'), 380, 280, 500), num('diepte', E('Diepte', 'Depth'), 680, 500, 900), ...USE],
  draw(p) {
    const s = sheet(p.schaal);
    const w = p.breedte;
    s.shape([[-w / 2, 10], [w / 2, 10], [w / 2 - 12, 185], [-w / 2 + 12, 185]], 'view').shape([[-w / 2 + 14, 24], [w / 2 - 14, 24], [w / 2 - 25, 172], [-w / 2 + 25, 172]], 'thin').circle(0, 98, 26, 'view').line([[0, 72], [0, 124]], 'thin');
    toilet(s, w - 15, p.diepte, 185);
    wallLine(s, Math.max(450, w / 2 + 200));
    if (p.ruimte) room(s, w, p.diepte);
    if (p.maten) s.size([-w / 2, 0], [-w / 2, p.diepte], -4).size([-w / 2, p.diepte], [w / 2, p.diepte], 5);
    return s;
  },
};
const rounded = (x0, y0, x1, y1, r) => [...arc(x1 - r, y0 + r, r, r, -Math.PI / 2, Math.PI / 2), ...arc(x1 - r, y1 - r, r, r, 0, Math.PI / 2), ...arc(x0 + r, y1 - r, r, r, Math.PI / 2, Math.PI / 2), ...arc(x0 + r, y0 + r, r, r, Math.PI, Math.PI / 2)];
const tap = (s, x, y, reach) => s.circle(x, y, 22, 'view').shape([[x - 9, y], [x + 9, y], [x + 7, y + reach], [x - 7, y + reach]], 'view').shape(rounded(x - 40, y - 7, x - 20, y + 7, 5), 'thin');
const drain = (s, x, y) => s.circle(x, y, 22, 'view').circle(x, y, 14, 'thin');
const BASIN = {
  params: [num('breedte', E('Breedte', 'Width'), 600, 250, 1800), num('diepte', E('Diepte', 'Depth'), 460, 180, 700), pick('vorm', E('Vorm bak', 'Bowl shape'), 'rond', [['rond', 'Ovaal', 'Oval'], ['recht', 'Rechthoekig', 'Rectangular']]), pick('kraan', E('Kraan', 'Tap'), 'midden', [['midden', 'Midden', 'Middle'], ['zijkant', 'Zijkant', 'Side']]), ...USE],
  draw(p) {
    const s = sheet(p.schaal);
    const [w, d] = [p.breedte / 2, p.diepte];
    const strip = p.kraan === 'midden' ? Math.min(110, d * 0.28) : 30;
    const side = p.kraan === 'zijkant' ? Math.min(90, w * 0.4) : 0;
    s.shape(rounded(-w, 0, w, d, Math.min(40, d * 0.12)), 'view');
    const [x0, x1, y0, y1] = [-w + 35 + side, w - 35, strip, d - 30];
    if (p.vorm === 'rond') for (const [k, pen] of [[0, 'view'], [14, 'thin']]) s.shape(arc((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - k, (y1 - y0) / 2 - k).slice(0, -1), pen);
    else for (const [k, pen] of [[0, 'view'], [14, 'thin']]) s.shape(rounded(x0 + k, y0 + k, x1 - k, y1 - k, 30), pen);
    const c = [(x0 + x1) / 2, (y0 + y1) / 2];
    drain(s, ...c);
    if (p.kraan === 'midden') tap(s, 0, Math.min(50, strip / 2), Math.min(130, d * 0.3)); else { s.circle(-w + 45, d / 2, 20, 'view').shape([[-w + 45, d / 2 - 8], [-w + 45 + side * 0.9 + 25, d / 2 - 6], [-w + 45 + side * 0.9 + 25, d / 2 + 6], [-w + 45, d / 2 + 8]], 'view'); }
    wallLine(s, w + 150);
    if (p.ruimte) room(s, p.breedte, d);
    if (p.maten) s.size([-w, 0], [-w, d], -4).size([-w, d], [w, d], 5);
    return s;
  },
};
const CORNER = {
  params: [num('maat', E('Breedte en diepte', 'Width and depth'), 330, 250, 700), yes('spiegelen', E('Spiegelen', 'Mirror'), false), SIZES, scaleOf(10, [5, 10, 20])],
  draw(p) {
    const s = sheet(p.schaal);
    const m = p.maat;
    s.shape([[0, 0], [m, 0], [m, m * 0.35], ...arc(m * 0.35, m * 0.35, m * 0.65, m * 0.65, 0, Math.PI / 2), [0, m]], 'view');
    const c = m * 0.5;
    for (const [k, pen] of [[0.32, 'view'], [0.28, 'thin']]) s.circle(c, c, m * k, pen);
    drain(s, c, c);
    const t = m * 0.16;
    s.circle(t, t, 20, 'view').shape([[t + 5, t - 7], [t + m * 0.2 + 5, t + m * 0.2 - 7], [t + m * 0.2 - 5, t + m * 0.2 + 7], [t - 5, t + 7]], 'view');
    const o = m + 80; const h = s.mm(1);
    s.line([[o, 0], [0, 0], [0, o]], 'cut');
    for (let v = s.mm(1.8); v <= o; v += s.mm(1.8)) s.line([[v, 0], [v - h, -h]], 'thin').line([[0, v], [-h, v - h]], 'thin');
    if (p.spiegelen) mirrored(s.marks);
    if (p.maten) { const k = p.spiegelen ? -1 : 1; s.size([k > 0 ? 0 : -m, m], [k > 0 ? m : 0, m], 6).size([k * m, 0], [k * m, m], k * 5); }
    return s;
  },
};

export const OWN = {
  door: DOOR, window: WINDOW, kozijn: FRAME, vliesgevel: CURTAIN, stairs: STAIRS, wandarcering: { ...WALL, name: 'Wandopbouw', nameEn: 'Wall build-up' }, stenenrij: { ...COURSES, name: 'Lagenmaat metselwerk', nameEn: 'Masonry courses' },
  'ifc-space': { ...SPACE, name: 'Ruimte (IfcSpace)', nameEn: 'Space (IfcSpace)' }, 'room-tag': { ...ROOM, name: 'Ruimtestempel', nameEn: 'Room stamp' }, stramien: GRID, peilmaat: LEVEL, north: NORTH,
  beugel: STIRRUP, wapeningVerdeling: BARS, 'hout-balk': TIMBER, 'ronde-doorsnede': ROUND, paalpositie: PILE, paalpuntniveau: TOE, sondering: CPT, oplegging: SUPPORT, puntlast: FORCE, moment: MOMENT,
  bouwkraan: CRANE, draaicirkel: TURNING, bouwkeet: CABIN, parkeervak: PARKING, wandcloset: WALL_WC, 'staand-closet': FLOOR_WC, fontein: { ...BASIN, name: 'Wastafel of fontein', nameEn: 'Basin' }, hoekfontein: CORNER,
};
export const OWN_SOURCE = { source: 'OpenAEC Library', url: 'https://open-aec.com/library/core/components.js', commit: '1.0.0', license: 'CC-BY-4.0' };
/** The template that draws a component: the one of the library when it has one, else that of the collection. */
export const templateOf = (templates, id) => { const plain = templates.getTemplate(id); return OWN[id] ? { id, name: OWN[id].name ?? plain.name, nameEn: OWN[id].nameEn ?? plain.nameEn, params: OWN[id].params, draw: (p) => { const s = OWN[id].draw(p); return { marks: s.marks, scale: s.scale }; } } : plain; };
