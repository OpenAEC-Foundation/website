// What an opening asks of the system it is made in: whether the slab can leave the factory with it, or
// which trimmer, lintel or stud has to come beside it. It is a first check for somebody who draws; the
// maker of the system and the structural engineer decide. The numbers were read in the sources below
// on 28 December 2026 and are facts in words of our own; what no source gives is said to be assumed.
import { areaOf, spansAt, without } from './contour.js';

const READ = '2026-12-28';
export const SOURCES = {
  voids160: { name: 'Productblad Kanaalplaatvloer 200, VBI', url: 'https://vbi.nl/wp-content/uploads/2024/03/PDB07-014-Kanaalplaatvloer_200.pdf', date: READ },
  voids100: { name: 'Productblad Leidingvloer 200, VBI', url: 'https://vbi.nl/wp-content/uploads/2024/03/PDB09-014-Leidingvloer_200_Groen.pdf', date: READ },
  voids220: { name: 'Productblad Kanaalplaatvloer 320, VBI', url: 'https://vbi.nl/wp-content/uploads/2024/03/PDB05-016-Kanaalplaatvloer_320.pdf', date: READ },
  hatch: { name: 'Productblad Isolatieplaatvloer 200, VBI', url: 'https://vbi.nl/wp-content/uploads/PDB02-018-Isolatieplaatvloer_200.pdf', date: READ },
  laying: { name: 'Verwerkingsvoorschrift kanaalplaatvloeren, VBI', url: 'https://vbi.nl/wp-content/uploads/2024/03/H26-021-Verwerkingsvoorschrift_kanaalplaatvloeren.pdf', date: READ },
  brick: { name: 'Draagconstructies boven gevelopeningen, KNB', url: 'https://www.knb-keramiek.nl/media/266007/draagconstructies-boven-gevelopeningen.pdf', date: READ },
  steel: { name: 'Infoblad 47 over stalen lateien, KNB', url: 'https://www.knb-keramiek.nl/media/183544/knb_infoblad_47_stalen_latei__risico_op_scheurvorming.pdf', date: READ },
  lintel: { name: 'Latei, Joost de Vree', url: 'https://www.joostdevree.nl/shtmls/latei.shtml', date: READ },
  trimming: { name: 'Raveling, Joost de Vree', url: 'https://www.joostdevree.nl/shtmls/raveling.shtml', date: READ },
};

// Openings that a slab of 1200 mm can have from the factory. Along the slab `l` is the most, `end` the
// least distance to its head. `first` + n × `step` is the distance to the long side, `b` the width:
// an opening lies over whole voids, so it takes the first width and place in which it fits.
const SHEETS = {
  voids160: {
    middle: [{ b: [240], first: 80, l: 250, end: 300 }, { b: [240, 400], first: 240, step: 160, l: 1200, end: 300 }],
    head: [{ b: [240], first: 80, l: 250 }, { b: [240, 400], first: 240, step: 160, l: 1200 }],
    side: [{ b: [170], l: 1200, end: 600 }, { b: [330], l: 1200, end: 900 }],
    corner: [{ b: [170, 330], l: 1200 }],
    drill: { 60: [260, 280, 300], 80: [280], step: 160 },
  },
  voids100: {
    middle: [{ b: [140, 240, 340, 440], first: 180, l: 250, end: 300 }, { b: [140, 240, 340, 440], first: 280, step: 100, l: 800, end: 300 }],
    head: [{ b: [140, 240, 340, 440], first: 180, l: 180 }, { b: [140, 240, 340, 440], first: 280, l: 280 }, { b: [140, 240, 340, 440], first: 380, step: 100, l: 800 }],
    side: [{ b: [120, 220], l: 800, end: 660 }],
    corner: [{ b: [120, 220, 320], l: 1000 }],
    drill: { 60: [200], 80: [200], step: 100 },
  },
  voids220: {
    middle: [{ b: [120, 340], first: 320, step: 220, l: 1200, end: 300 }],
    head: [{ b: [120, 340], first: 320, step: 220, l: 750 }],
    side: [{ b: [220], l: 750, end: 900 }, { b: [440], l: 750, end: 1500 }],
    corner: [{ b: [220, 440], l: 750 }],
    drill: { 60: [350, 380, 410], 80: [380], step: 220 },
  },
};
/** The longest trimmer angle that is taken here, in slabs of 1200 mm. */
const TRIMMER = 3600;
/** A strip beside the slabs that may be cast without reinforcement. */
const STRIP = 300;
const mm = (v) => String(Math.round(v));

const HOLLOW = /^nl-(kanaalplaatvloer|appartementenvloer|leidingplaatvloer|isolatieplaatvloer|vbi-(kanaalplaat|appartementen|leiding|isolatieplaat)vloer|van-nieuwpoort-(installatie|kanaalplaat|geisoleerde-kanaalplaat)vloer)$/;
const sheetOf = (id, thickness) => (/appartement|leiding|installatie/.test(id) || thickness < 180 ? 'voids100' : thickness < 300 ? 'voids160' : 'voids220');

/** The opening from the factory in which a cut from `from` to `to` over a slab fits, or null. */
export function fromFactory(sheet, { from, to, length, start, end, pitch }) {
  const [low, high] = [from <= 1, to >= pitch - 5];
  if (low && high) return null;
  const place = start <= 1 || end <= 1 ? (low || high ? 'corner' : 'head') : low || high ? 'side' : 'middle';
  if (start <= 1 && end <= 1) return null;
  // From the long side it touches, or else from the side with the lowest number.
  const [a, b] = high ? [pitch - to, pitch - from] : [from, to];
  for (const row of SHEETS[sheet][place]) {
    if (length > row.l + 1 || (row.end && Math.min(start, end) < row.end - 1)) continue;
    for (const width of row.b) {
      if (place === 'side' || place === 'corner') { if (b <= width + 1) return { place, width, at: 0 }; continue; }
      for (let at = row.first; pitch - at - width >= row.first - 5; at += row.step) {
        if (at <= a + 1 && at + width >= b - 1) return { place, width, at };
        if (!row.step) break;
      }
    }
  }
  return null;
}

const box = (id, material, u, v, w, more) => ({ id, material, box: [...u, ...v, ...w], ...more });
const cut = (u, v, w) => [...u, ...v, ...w];

function hollowCore(o, s) {
  const { id, pitch, width, outline } = s;
  const [a, c, b, d] = o.box;
  const concrete = s.bars.filter((bar) => bar.material === 'beton-prefab');
  const [low, high] = [Math.min(...concrete.map((bar) => bar.box[4])), Math.max(...concrete.map((bar) => bar.box[5]))];
  const sheet = sheetOf(id, high - low);
  if (o.round && o.width <= 25) return { level: 'ok', text: ['Een gat tot 25 mm boor je op de bouw in het hart van een kanaal, nooit in een dam.'], source: sheet };
  const rows = [];
  for (let k = Math.max(0, Math.floor(c / pitch)); k * pitch < Math.min(d, width); k += 1) {
    const [from, to] = [Math.max(c, k * pitch), Math.min(d, (k + 1) * pitch)];
    const span = to - from < 1 ? null : spansAt(outline, (from + to) / 2).find(([x0, x1]) => x0 < b && x1 > a);
    if (span) rows.push({ k, from: from - k * pitch, to: to - k * pitch, length: Math.min(b, span[1]) - Math.max(a, span[0]), start: a - span[0], end: span[1] - b });
  }
  if (!rows.length) return null;
  if (o.round && rows.length === 1 && pitch === 1200) {
    const middle = rows[0].from + o.width / 2;
    // On the line of a void, counted from the nearest long side.
    const near = (lines, step) => { const all = lines.flatMap((first) => Array.from({ length: 7 }, (_, n) => first + n * step)).filter((x) => x <= 1200 - lines[0]).flatMap((x) => [x, 1200 - x]); return all.sort((x, y) => Math.abs(x - middle) - Math.abs(y - middle))[0]; };
    const { drill } = SHEETS[sheet];
    const size = o.width <= 60 ? 60 : o.width <= 80 ? 80 : 0;
    if (size) {
      const best = near(drill[size], drill.step);
      return Math.abs(best - middle) <= 5 ? { level: 'ok', text: [`Een gat van ${size} mm kan hier uit de fabriek.`], source: sheet } : { level: 'ask', text: [`Een gat van ${size} mm kan uit de fabriek op de lijn van een kanaal.`, `Zet het hart op ${mm(best)} mm uit de rand van de plaat, nu is dat ${mm(middle)} mm.`], source: sheet, move: { sill: Math.round(o.sill + best - middle) } };
    }
    if (o.width <= 540 && o.width > 440 && /isol/.test(id)) {
      const best = near([520, 680], 2000);
      return Math.abs(best - middle) <= 5 && Math.min(rows[0].start, rows[0].end) >= 300 ? { level: 'ok', text: ['Dit past bij een kruipgat van 540 mm uit de fabriek.'], source: 'hatch' } : { level: 'ask', text: ['Een kruipgat van 540 mm kan uit de fabriek, met minstens 300 mm tot de kop van de plaat.', `Zet het hart op ${mm(best)} mm uit de rand van de plaat, nu is dat ${mm(middle)} mm.`], source: 'hatch', ...(Math.abs(best - middle) > 5 ? { move: { sill: Math.round(o.sill + best - middle) } } : {}) };
    }
  }
  const found = rows.map((row) => fromFactory(sheet, { ...row, pitch }));
  if (found.every(Boolean)) {
    const [one] = found;
    return { level: 'ok', source: sheet, text: rows.length > 1 ? [`Deze sparing kan uit de fabriek, verdeeld over ${rows.length} platen.`]
      : [one.at ? `Deze sparing kan uit de fabriek. Op deze plaats, ${one.at} mm uit de rand van de plaat, mag hij tot ${one.width} mm breed zijn.` : `Deze sparing kan uit de fabriek. Aan de rand van de plaat mag hij tot ${one.width} mm breed zijn.`] };
  }
  // The slabs that are cut through, from the first to the last one that cannot have it.
  const cutThrough = rows.filter((_, i) => !found[i]);
  const [first, last] = [cutThrough[0].k, cutThrough.at(-1).k];
  const [k0, k1] = [first * pitch, (last + 1) * pitch];
  const length = k1 - k0;
  const [before, after] = [cutThrough.some((r) => r.start > 1), cutThrough.some((r) => r.end > 1)];
  const sides = Number(before) + Number(after);
  const slabs = last - first + 1;
  if (!sides) return { level: 'ok', text: ['Hier vervallen de platen over de hele lengte.'], source: 'laying' };
  const text = [slabs === 1 ? 'De sparing is te groot voor de fabriek en onderbreekt 1 plaat.' : `De sparing is te groot voor de fabriek en onderbreekt ${slabs} platen.`];
  const heavy = length > TRIMMER + 1;
  const lonely = k0 < 5 || k1 > width - 5;
  const parts = [];
  if (heavy) text.push(`Dat is ${mm(length)} mm breed, te veel voor een raveelijzer: hier komt een ligger of een dragende wand.`);
  else {
    text.push(sides === 1 ? `Vang ze op met 1 raveelijzer van ${mm(length)} mm. Aan de kop is er 1 genoeg.` : `Vang ze op met 2 raveelijzers van ${mm(length)} mm.`);
    parts.push({ component: 'nl-raveelijzer', name: 'Raveelijzer', count: sides, size: `${mm(length)} mm` });
    if (lonely) text.push('Aan de rand van de vloer ligt geen plaat om aan te hangen: daar hoort een wand of ligger onder.');
  }
  const strips = [Math.max(0, c - k0), Math.max(0, k1 - d)].filter((w) => w > 5);
  if (strips.length) {
    const most = Math.max(...strips);
    text.push(most <= STRIP ? `Naast de sparing blijft een strook van ${mm(most)} mm over. Die stort je op de bouw, tot 300 mm kan dat zonder wapening.` : `Naast de sparing blijft een strook van ${mm(most)} mm over. Breder dan 300 mm vraagt die om wapening of een pasplaat.`);
  }
  if (!heavy) text.push('De platen ernaast dragen nu meer; de fabrikant rekent dat na.');
  const [u0, u1] = [before ? a - 10 : a, after ? b + 10 : b];
  const added = strips.length ? [box('stortstrook', 'beton', [a, b], [k0, k1], [low, high], { open: true })] : [];
  if (!heavy) {
    // An angle under the end of the slabs, with a web up to the top and a lip on the slab at each side.
    const angle = (at, way, n) => {
      const web = way < 0 ? [at - 10, at] : [at, at + 10];
      const under = way < 0 ? [at - 115, at] : [at, at + 115];
      const lip = way < 0 ? [at - 160, at] : [at, at + 160];
      const steel = (part, u, v, w) => box(`raveelijzer-${n}-${part}`, 'staal-thermisch-verzinkt', u, v, w);
      return [steel('lijf', web, [k0, k1], [low, high]), steel('flens', under, [k0, k1], [low - 15, low]), ...(k0 > 5 ? [steel('oplegging-1', lip, [k0 - 90, k0], [high, high + 10])] : []), ...(k1 < width - 5 ? [steel('oplegging-2', lip, [k1, k1 + 90], [high, high + 10])] : [])];
    };
    if (before) added.push(...angle(a, -1, 1));
    if (after) added.push(...angle(b, 1, 2));
  }
  return { level: heavy || lonely ? 'ask' : 'add', text, parts, added, cuts: [cut([u0, u1], [k0, k1], [low, high])], source: sheet, also: strips.length ? 'laying' : undefined };
}

function joists(o, s) {
  const [a, c, b, d] = o.box;
  // The joists run across the length; the boards on them and under them do not count.
  const depth = (bar) => bar.box[5] - bar.box[4];
  const wood = s.bars.filter((bar) => bar.material.startsWith('hout-') && bar.box[1] - bar.box[0] < 200);
  const deep = Math.max(...wood.map(depth));
  const beams = wood.filter((bar) => depth(bar) > deep - 1).map((bar) => bar.box).sort((p, q) => p[0] - q[0]);
  const hit = beams.filter((q) => q[1] > a + 1 && q[0] < b - 1);
  if (!hit.length) return { level: 'ok', text: ['De sparing past tussen twee balken. Een raveling is niet nodig.'], source: 'trimming' };
  const [left, right] = [beams.filter((q) => q[1] <= a + 1).at(-1), beams.find((q) => q[0] >= b - 1)];
  const text = [hit.length === 1 ? 'De sparing onderbreekt 1 balk.' : `De sparing onderbreekt ${hit.length} balken.`];
  if (!left || !right) return { level: 'ask', text: [...text, 'Aan de rand ligt geen doorgaande balk. Zorg daar voor een wand of een extra balk.'], source: 'trimming' };
  const [span] = spansAt(s.outline.map(([x, y]) => [y, x]), (a + b) / 2).filter(([y0, y1]) => y0 < d && y1 > c);
  const [before, after] = [span && c > span[0] + 1, span && d < span[1] - 1];
  const sides = Number(Boolean(before)) + Number(Boolean(after));
  if (!sides) return { level: 'ok', text: [...text, 'Ze vervallen hier over de hele lengte.'], source: 'trimming' };
  const [thick, z] = [hit[0][1] - hit[0][0], [hit[0][4], hit[0][5]]];
  const length = right[0] - left[1];
  const beam = (n, y) => box(`raveelbalk-${n}`, s.bars.find((bar) => bar.box === hit[0]).material, [left[1], right[0]], y, z);
  return {
    level: 'add', source: 'trimming',
    text: [...text, sides === 1 ? 'Leg 1 raveelbalk tussen de doorgaande balken en hang de afgekorte balken eraan.' : 'Leg 2 raveelbalken tussen de doorgaande balken en hang de afgekorte balken eraan.', 'De raveelbalk en de balken ernaast dragen meer; vaak zijn ze zwaarder of dubbel. De constructeur kiest de maat.'],
    parts: [{ component: 'nl-balk-vuren-geschaafd', name: 'Raveelbalk', count: sides, size: `${mm(thick)} × ${mm(z[1] - z[0])} × ${mm(length)} mm` }, { component: 'nl-balkschoen', name: 'Balkschoen', count: sides * (hit.length + 2), size: `${mm(thick)} × ${mm(z[1] - z[0])} mm` }],
    added: [...(before ? [beam(1, [c - thick, c])] : []), ...(after ? [beam(2, [d, d + thick])] : [])],
    cuts: [cut([left[1], right[0]], [before ? c - thick : c, after ? d + thick : d], z)],
  };
}

function studs(o, s) {
  const [a, c, b, d] = o.box;
  const standing = s.bars.filter((bar) => /^(hout-vuren|staal)/.test(bar.material) && bar.box[3] - bar.box[2] > s.width * 0.6 && bar.box[1] - bar.box[0] < 110);
  const deep = Math.max(...standing.map((bar) => bar.box[5] - bar.box[4]));
  const frame = standing.filter((bar) => bar.box[5] - bar.box[4] > deep - 2);
  if (!frame.length) return null;
  const [{ material, box: one }] = frame;
  const [thick, w, timber] = [one[1] - one[0], [one[4], one[5]], material.startsWith('hout-')];
  const hit = frame.filter(({ box: q }) => q[1] > a + 1 && q[0] < b - 1).length;
  const sheet = s.steel ?? 0.6;
  const [added, cuts] = [[], []];
  const put = (id, u, v, side) => {
    cuts.push(cut(u, v, w));
    if (timber) { added.push(box(id, material, u, v, w)); return; }
    // A channel: a web and two flanges of thin steel; `side` says where the web is.
    const [at, i] = [['left', 'right'].includes(side) ? u : v, ['left', 'right'].includes(side) ? 0 : 1];
    const web = ['left', 'bottom'].includes(side) ? [at[0], at[0] + sheet] : [at[1] - sheet, at[1]];
    const at_ = (range) => (i ? [u, range] : [range, v]);
    added.push(box(`${id}-lijf`, material, ...at_(web), w), box(`${id}-flens-1`, material, u, v, [w[0], w[0] + sheet]), box(`${id}-flens-2`, material, u, v, [w[1] - sheet, w[1]]));
  };
  const [bottom, top] = [c > 1, d < s.width - 1];
  // Over a wide opening the lintel is a joist on its side; its height is assumed.
  const lintel = timber ? (hit && b - a > 600 ? 184 : thick) : 40;
  if (hit) { put('extra-stijl-1', [a - thick, a], [0, s.width], 'right'); put('extra-stijl-2', [b, b + thick], [0, s.width], 'left'); }
  if (top) put('latei', [a, b], [d, d + lintel], 'bottom');
  if (bottom) put('onderregel', [a, b], [c - (timber ? thick : 40), c], 'top');
  const name = timber ? 'Stijl' : 'C-profiel';
  const size = `${mm(thick)} × ${mm(w[1] - w[0])}`;
  const rails = Number(top) + Number(bottom);
  return {
    level: 'add', added, cuts,
    text: hit ? [hit === 1 ? 'De opening onderbreekt 1 stijl.' : `De opening onderbreekt ${hit} stijlen.`, bottom ? 'Zet aan beide kanten een extra stijl, met een latei erboven en een regel eronder.' : 'Zet aan beide kanten een extra stijl, met een latei erboven.', ...(timber && top ? [`De latei is hier ${mm(lintel)} mm hoog aangenomen; de constructeur kiest de maat.`] : ['Is het een dragende wand, dan kiest de constructeur de latei.'])]
      : ['De opening past tussen twee stijlen. Alleen de regels rondom zijn nodig.'],
    parts: [...(hit ? [{ name, count: 2, size: `${size} × ${mm(s.width)} mm` }] : []), ...(rails ? [timber && lintel !== thick && top ? { name: 'Latei', count: 1, size: `${mm(lintel)} × ${mm(w[1] - w[0])} × ${mm(b - a)} mm` } : { name: timber ? 'Regel' : 'U-profiel', count: rails, size: `${size} × ${mm(b - a)} mm` }] : []), ...(rails > 1 && timber && lintel !== thick ? [{ name: 'Regel', count: 1, size: `${size} × ${mm(b - a)} mm` }] : [])],
  };
}

function masonry(o, s) {
  const [a, , b, d] = o.box;
  const wide = b - a;
  const [above] = spansAt(s.outline.map(([x, y]) => [y, x]), (a + b) / 2).filter(([, z1]) => z1 > d + 1);
  if (!above) return { level: 'ok', text: ['Boven de opening zit geen metselwerk, dus er is geen latei nodig.'] };
  if (wide <= 800) return { level: 'ok', text: [`Tot 800 mm kan het metselwerk zelf over de opening dragen, hier is die ${mm(wide)} mm.`], source: 'steel' };
  if (o.round) return { level: 'ask', text: ['Een ronde opening draagt met een gemetselde boog rondom, of met een latei erboven.', 'De constructeur kiest de oplossing.'], source: 'brick' };
  // Each leaf of brick or blocks on its own: the mortar stands in the same place as its units.
  const leaves = new Map(s.bars.filter((bar) => bar.unit).map((bar) => [`${bar.box[4]}`, bar]));
  const rest = wide < 2000 ? 150 : 200;
  const length = wide + 2 * rest;
  const [added, cuts, parts, text] = [[], [], [], []];
  let sources = 'lintel';
  for (const { material, box: q } of leaves.values()) {
    const w = [q[4], q[5]];
    if (material.startsWith('metselwerk')) {
      // An angle in the lowest joint: one leg under the bricks, the other up behind them.
      added.push(box('stalen-latei-1', 'staal-thermisch-verzinkt', [a - rest, b + rest], [d, d + 10], [w[0] + 10, w[1]]), box('stalen-latei-2', 'staal-thermisch-verzinkt', [a - rest, b + rest], [d, d + 100], [w[1], w[1] + 10]));
      cuts.push(cut([a - rest, b + rest], [d, d + 10], w), cut([a - rest, b + rest], [d, d + 100], [w[1], w[1] + 10]));
      parts.push({ component: 'nl-stalen-latei', name: 'Stalen latei', count: 1, size: `100 × 100 × 10 × ${mm(length)} mm` });
      text.push(wide <= 1800 ? 'Boven baksteen komt een stalen latei. Een gemetselde strek kan ook: een steen hoog tot 1,50 m, anderhalve steen tot 1,80 m.' : wide <= 3000 ? 'Boven baksteen komt een stalen latei.' : 'Boven baksteen is deze opening te breed voor een gewone stalen latei. Neem een geveldrager of gewapend metselwerk.');
      sources = 'brick';
    } else {
      const high = 150;
      added.push(box('betonlatei', 'beton-prefab', [a - rest, b + rest], [d, d + high], w));
      cuts.push(cut([a - rest, b + rest], [d, d + high], w));
      parts.push({ component: 'nl-latei-vuilwerk', name: 'Betonlatei', count: 1, size: `${mm(w[1] - w[0])} × ${high} × ${mm(length)} mm` });
      text.push(`Het binnenblad krijgt een betonlatei, hier ${high} mm hoog aangenomen.`);
    }
  }
  text.push(`De latei ligt aan elke kant ${rest} mm op.`, 'De constructeur kiest de zwaarte.');
  return { level: wide > 3000 ? 'ask' : 'add', text, parts, added, cuts, source: sources, also: sources === 'brick' ? 'lintel' : undefined };
}

/** Whether an opening lies within one tile, or keeps to the lines of a grid of p by q. */
const inTile = ([a, c, b, d], p, q) => Math.floor(a / p + 1e-3) === Math.floor(b / p - 1e-3) && Math.floor(c / q + 1e-3) === Math.floor(d / q - 1e-3);
const onGrid = ([a, c, b, d], p, q) => [[a, p], [b, p], [c, q], [d, q]].every(([x, step]) => Math.abs(x / step - Math.round(x / step)) * step < 5);

function glazed(o, s) {
  const [p, q] = [s.values.bx, s.values.hz];
  return onGrid(o.box, p, q) ? { level: 'ok', text: ['De opening is precies een of meer vakken van de gevel.'] }
    : { level: 'ask', text: ['De opening snijdt door stijlen of regels.', `Laat hem samenvallen met de vakken van ${mm(p)} × ${mm(q)} mm, of pas de vakken aan.`] };
}
function gridded(o, s) {
  const [p, q] = [s.values.a, s.values.c];
  if (!(p > 0 && q > 0)) return { level: 'ask', text: ['Maak rondom de sparing een raveling van profielen en hang het plafond daar extra op.'] };
  return inTile(o.box, p, q) ? { level: 'ok', text: ['De sparing valt in één tegel. Het raster blijft heel.'] }
    : { level: 'ask', text: ['De sparing snijdt door het raster.', 'Ravel het raster rondom met extra profielen en hang het daar extra op.'] };
}
const says = (level, ...text) => () => ({ level, text });

const RULES = [
  [HOLLOW, hollowCore],
  [/^nl-houten-balklaag$/, joists],
  [/^nl-(hsb-(buiten|binnen)wand|staalframewand|metalstudwand(-gyproc)?)$/, studs],
  [/^nl-(spouwmuur|metselverband)$/, masonry],
  [/^nl-vliesgevel-/, glazed],
  [/^nl-(breedplaatvloer|bollenplaatvloer|van-nieuwpoort-(breedplaat|polyplaat)vloer)$/, says('ask', 'De sparing zit al in de plaat uit de fabriek.', 'Rondom komt extra wapening in de druklaag; hoeveel bepaalt de constructeur.')],
  [/^nl-massieve-plaatvloer$/, says('ask', 'Rondom de sparing komt extra wapening; hoeveel bepaalt de constructeur.')],
  [/^nl-staalplaatbetonvloer$/, says('ask', 'Zet de sparing af voor het storten en zaag de staalplaat pas daarna.', 'Extra wapening of een raveling bepaalt de constructeur.')],
  [/^nl-(ribbenvloer|tt-plaatvloer|combinatievloer|ps-isolatievloer|vbi-ps-isolatievloer|van-nieuwpoort-ribcassettevloer|siegwartvloer)$/, says('ask', 'Houd de sparing tussen de ribben of balken.', 'Onderbreekt hij er een, dan is een raveling nodig die de fabrikant of constructeur berekent.')],
  [/^nl-clt-/, says('ask', 'De fabriek zaagt de opening in het paneel.', 'De constructeur controleert de strook die ernaast en erboven overblijft.')],
  [/^nl-(gevelbekleding|zweeds-rabat|bevelsiding|rabatdeel|rhombusdeel)$/, says('ask', 'Zet rondom de opening extra regels, zodat elk afgezaagd deel vastzit.')],
  [/^nl-sandwichpaneel-/, says('ask', 'Zet rondom de opening een raveling van regels of gordingen waar de panelen op vastzitten.')],
  [/^nl-verhoogde-vloer$/, (o, s) => (inTile(o.box, s.values.m, s.values.m) ? { level: 'ok', text: ['De sparing valt in één tegel. De vijzels blijven staan.'] } : { level: 'ask', text: ['Zet extra vijzels onder de rand van elke gezaagde tegel.'] })],
  [/^nl-(plafond-(gips|spanfolie)|plafond-(houten-latten|kunststof-schroten))/, says('ask', 'Maak rondom de sparing een raveling van profielen en hang het plafond daar extra op.')],
  [/^nl-(systeemplafond|plafond-|inteco-)/, gridded],
  [/^nl-(dakpannen|betondakpannen|leien-dakvlak)$/, says('ask', 'Ravel de sporen of gordingen naast de sparing en zet panlatten rondom.', 'Werk de rand af met een gootstuk of met lood.')],
  [/^nl-(felsplaat|roevenbekleding)-zink$/, says('ask', 'Ravel het dakbeschot en zet het zink rondom op, met een bredere goot aan de bovenkant.')],
  [/^nl-verharding-/, says('ok', 'Zaag de verharding tegen de rand en sluit de sparing rondom op.')],
];

/**
 * What every opening of a system asks for, and the parts that come with it.
 *   s: { id, length, width, outline, pitch, last, values, steel, bars }
 * `bars` are the boxes of the parts before they are sawn: { material, unit, box: [u0, u1, v0, v1, w0, w1] }.
 * Gives { advice: [{ opening, level, text, parts, source }], added: [boxes], cuts: [boxes] }.
 */
export function openingRules(openings, s) {
  const [added, cuts, advice] = [[], [], []];
  const rule = RULES.find(([name]) => name.test(s.id))?.[1];
  openings.forEach((o, i) => {
    const shape = o.outline;
    const taken = areaOf(s.outline) - without(s.cells, [shape]).reduce((sum, p) => sum + areaOf(p), 0);
    if (taken < 1) { advice.push({ opening: i, level: 'ask', text: ['Deze sparing ligt buiten het vlak.'], parts: [] }); return; }
    const found = rule?.({ ...o, box: [o.at, o.sill, o.at + o.width, o.sill + (o.round ? o.width : o.height)] }, s);
    if (!found) return;
    const { added: more = [], cuts: some = [], parts = [], also, ...rest } = found;
    advice.push({ opening: i, ...rest, parts, sources: [rest.source, also].filter(Boolean) });
    added.push(...more.map((b) => ({ ...b, id: `sparing-${i + 1}-${b.id}` })));
    cuts.push(...some);
  });
  if (HOLLOW.test(s.id)) {
    // Slabs that do not end square: every part of the end needs something to lie on.
    const slanted = s.outline.some(([x, y], i) => { const [p, q] = s.outline[(i + 1) % s.outline.length]; return Math.abs(p - x) > 5 && Math.abs(q - y) > 5; });
    if (slanted) advice.push({ level: 'ask', text: ['Platen met een schuine of ronde kop liggen over die hele zaagsnede op een wand of ligger.'], parts: [], sources: [] });
    if (s.last && s.last < s.pitch - 5) advice.push({ level: 'ok', text: [s.last <= STRIP ? `De laatste strook is ${mm(s.last)} mm breed. Tot 300 mm kun je die op de bouw storten, zonder wapening.` : `De laatste plaat is ${mm(s.last)} mm breed: een pasplaat, of een gestorte strook met wapening.`], parts: [], sources: ['laying'] });
  }
  return { advice, added, cuts };
}
