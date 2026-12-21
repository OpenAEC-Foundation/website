// A swatch of a hatch: its tile, scaled and turned, laid side by side, on the
// colour of the material. Sizes are those of a drawing on paper.
const NS = 'http://www.w3.org/2000/svg';
// One millimetre on paper is shown this many pixels wide.
export const MM = 3.78;
let patterns = 0;

function svg(name, attributes = {}, ...children) {
  const element = document.createElementNS(NS, name);
  for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
  element.append(...children);
  return element;
}
const rgb = (colour) => `rgb(${colour.join(',')})`;

/** `fill` is the colour behind the hatch, as a CSS colour; `hatch` may be missing. */
export function swatch(hatch, { fill = '#FFFFFF', label = '', width = 120, height = 72 } = {}) {
  const frame = { x: 1, y: 1, width: width - 2, height: height - 2 };
  const parts = [svg('rect', { ...frame, fill })];
  if (hatch) {
    patterns += 1;
    const id = `tile-${patterns}`;
    const [w, h] = hatch.tile;
    const marks = hatch.marks.map((mark) => {
      const colour = rgb(mark.colour);
      if (mark.kind === 'line') return svg('polyline', { points: mark.points.map((p) => p.join(',')).join(' '), fill: 'none', stroke: colour, 'stroke-width': mark.width, 'stroke-linecap': 'square' });
      if (mark.kind === 'area') return svg('polygon', { points: mark.points.map((p) => p.join(',')).join(' '), fill: colour });
      return svg('g', { fill: colour }, ...mark.points.map(([x, y]) => svg('circle', { cx: x, cy: y, r: (mark.width ?? 0.3) / 2 })));
    });
    parts.unshift(svg('defs', {}, svg('pattern', {
      id, width: w, height: h, patternUnits: 'userSpaceOnUse',
      patternTransform: `scale(${MM}) rotate(${hatch.angle}) scale(${hatch.scale[0]} ${hatch.scale[1]})`,
    }, ...marks)));
    parts.push(svg('rect', { ...frame, fill: `url(#${id})` }));
  }
  parts.push(svg('rect', { ...frame, fill: 'none', stroke: '#2A2A32', 'stroke-width': 1 }));
  return svg('svg', { class: 'swatch', viewBox: `0 0 ${width} ${height}`, ...(label ? { role: 'img', 'aria-label': label } : { 'aria-hidden': 'true' }) }, ...parts);
}
