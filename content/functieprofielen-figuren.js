/**
 * Tekeningen bij de korte cursussen, als SVG in de pagina zelf. Eigen tekenwerk, passend bij het
 * rekenvoorbeeld van de cursus. Stijl: kleurvlak met arcering per materiaal en maatlijnen met rondjes.
 * figuren[code](i) geeft { svg, uitleg } in het Nederlands (i = 0) of Engels (i = 1).
 */
'use strict';
const INK = '#2A2A32', ROOD = '#C2410C', BLAUW = '#1D6FA5', GROEN = '#2F7D4F';
const DEFS = `<defs>
<pattern id="m-baksteen" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#C98A6B"/><path d="M0 0V8" stroke="#8F4A2B" stroke-width="1.6"/></pattern>
<pattern id="m-steen" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="10" height="10" fill="#DDE0E2"/><path d="M0 0V10" stroke="#7C8288" stroke-width="1"/></pattern>
<pattern id="m-beton" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="9" height="9" fill="#B4BABF"/><path d="M0 0V9M3 0V9" stroke="#6B7177" stroke-width="0.9"/></pattern>
<pattern id="m-wol" width="12" height="14" patternUnits="userSpaceOnUse"><rect width="12" height="14" fill="#F7E08A"/><path d="M0 12L6 2L12 12" fill="none" stroke="#B08A12" stroke-width="1"/></pattern>
<pattern id="m-hout" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#E6C08C"/><path d="M0 3H6" stroke="#B98847" stroke-width="0.8"/></pattern>
</defs>`;
const R = (x, y, w, h, m, extra = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${m.startsWith('#') || m === 'none' ? m : `url(#m-${m})`}" stroke="${INK}" stroke-width="1.4"${extra}/>`;
const L = (d, c = INK, w = 1.2, dash = '') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}"${dash ? ` stroke-dasharray="${dash}"` : ''}/>`;
const X = (x, y, s, o = {}) => `<text x="${x}" y="${y}" text-anchor="${o.a || 'middle'}"${o.c ? ` fill="${o.c}"` : ''}${o.b ? ' font-weight="600"' : ''}${o.h ? ` stroke="${o.h}" stroke-width="5" paint-order="stroke"` : ''}${o.r ? ` transform="rotate(${o.r} ${x} ${y})"` : ''}>${s}</text>`;
const dot = (x, y) => `<circle cx="${x}" cy="${y}" r="2.6" fill="#fff" stroke="${INK}" stroke-width="1.2"/>`;
const DH = (a, b, y, s) => L(`M${a} ${y}H${b}`) + dot(a, y) + dot(b, y) + X((a + b) / 2, y - 6, s);
const DV = (x, a, b, s) => L(`M${x} ${a}V${b}`) + dot(x, a) + dot(x, b) + X(x - 6, (a + b) / 2, s, { r: -90 });
const pijl = (x, y, dx, dy, c = INK) => {
  const l = Math.hypot(dx, dy), u = dx / l, v = dy / l, ex = x + dx, ey = y + dy;
  return L(`M${x} ${y}L${ex} ${ey}M${ex - 8 * u - 4 * v} ${ey - 8 * v + 4 * u}L${ex} ${ey}L${ex - 8 * u + 4 * v} ${ey - 8 * v - 4 * u}`, c, 2);
};
// getal in de schrijfwijze van de taal
const N = (n, i) => String(n).replace('.', i ? '.' : ',').replace(/^(\d+)(\d{3})(?=\D|$)/, i ? '$1,$2' : '$1.$2');
const wrap = (h, titel, body) => `<svg viewBox="0 0 480 ${h}" role="img" aria-label="${titel}">${DEFS}${body}</svg>`;

const figuren = {
  'TEK-01': (i) => ({
    svg: wrap(262, ['Eén wand met raam in gevel, doorsnede en plattegrond', 'One wall with a window in elevation, section and plan'][i],
      R(40, 34, 210, 116, '#F4EDE6') + R(110, 58, 80, 50, '#CFE3EE')
      + R(330, 34, 22, 24, 'baksteen') + R(330, 108, 22, 42, 'baksteen') + L('M341 58V108', BLAUW, 3) + L('M300 150H420', INK, 2)
      + R(40, 200, 70, 22, 'baksteen') + R(190, 200, 60, 22, 'baksteen') + L('M110 211H190', BLAUW, 3)
      + L('M110 108V200M190 108V200M190 58H330M190 108H330', ROOD, 1.1, '5 4')
      + X(145, 24, ['gevel', 'elevation'][i], { b: 1 }) + X(341, 24, ['doorsnede', 'section'][i], { b: 1 }) + X(145, 244, ['plattegrond', 'plan'][i], { b: 1 })
      + X(268, 190, ['zelfde breedte', 'same width'][i], { a: 'start', c: ROOD }) + X(364, 88, ['zelfde hoogte', 'same height'][i], { a: 'start', c: ROOD })),
    uitleg: ['Hetzelfde raam op drie tekeningen. De breedte vind je terug in de plattegrond, de hoogte in de doorsnede.', 'The same window on three drawings. You find the width again in the plan and the height in the section.'],
  }),
  'TEK-03': (i) => {
    const m = [1250, 2400, 1650, 900, 1600], s = 0.05;
    let x = 45, d = '';
    m.forEach((v, n) => { const b = x + v * s; if (n % 2) d += R(x, 70, v * s, 62, '#CFE3EE'); d += DH(x, b, 186, N(v, i)); x = b; });
    return {
      svg: wrap(240, ['Gevel met twee maatlijnen', 'Facade with two dimension lines'][i],
        R(45, 36, 390, 118, '#F4EDE6') + d + DH(45, 435, 222, N(7800, i))),
      uitleg: ['De losse maten zijn samen precies de totaalmaat. Staat er buitenop een ander getal, dan is er een maat overschreven.', 'The separate dimensions add up to the overall size exactly. If the outer line shows another number, a dimension was overwritten.'],
    };
  },
  'TEK-07': (i) => {
    const bar = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${INK}"/>`;
    let links = '';
    for (let n = 0; n < 27; n++) links += `M${228 + n * 8.6} 118V152`;
    return {
      svg: wrap(300, ['Doorsnede en aanzicht van een balk met beugels', 'Section and elevation of a beam with links'][i],
        R(50, 46, 120, 200, '#D5D9DC') + `<rect x="62" y="58" width="96" height="176" rx="8" fill="none" stroke="${ROOD}" stroke-width="3.4"/>`
        + [71, 97, 123, 149].map((x) => bar(x, 225, 4.6)).join('') + bar(70, 66, 3.6) + bar(150, 66, 3.6)
        + DH(62, 158, 32, N(240, i)) + DV(190, 58, 234, N(440, i)) + DH(50, 170, 274, N(300, i)) + DV(32, 46, 246, N(500, i))
        + R(222, 112, 236, 46, '#D5D9DC') + L(links, ROOD, 1.6) + L('M226 150H454M226 120H454', INK, 2.2)
        + DH(222, 458, 184, N(4000, i)) + X(340, 98, ['27 beugels Ø8-150', '27 links Ø8-150'][i], { c: ROOD, b: 1 }) + X(340, 216, ['dekking op de beugel: 30', 'cover on the link: 30'][i])),
      uitleg: ['De beugel ligt 30 mm binnen de buitenkant. De hoofdstaven liggen binnen de beugel. De maten zijn in millimeters.', 'The link lies 30 mm inside the face. The main bars lie inside the link. Sizes are in millimetres.'],
    };
  },
  'DET-01': (i) => ({
    svg: wrap(270, ['Horizontale doorsnede van een spouwmuur', 'Horizontal section of a cavity wall'][i],
      R(70, 76, 90, 120, 'baksteen') + R(160, 76, 36, 120, '#FFFFFF') + R(196, 76, 126, 120, 'wol') + R(322, 76, 90, 120, 'steen')
      + L('M130 134H352', '#55606A', 3)
      + X(115, 64, ['buitenblad', 'outer leaf'][i]) + X(178, 40, ['luchtspouw', 'air cavity'][i]) + L('M178 46V74') + X(259, 64, ['isolatie', 'insulation'][i]) + X(367, 64, ['binnenblad', 'inner leaf'][i])
      + X(38, 140, ['buiten', 'outside'][i], { b: 1 }) + X(445, 140, ['binnen', 'inside'][i], { b: 1 })
      + DH(70, 160, 222, '100') + DH(160, 196, 222, '40') + DH(196, 322, 222, '140') + DH(322, 412, 222, '100') + DH(70, 412, 256, '380')),
    uitleg: ['De grijze lijn is het spouwanker: het houdt beide bladen bij elkaar en gaat dwars door de isolatie.', 'The grey line is the wall tie: it holds both leaves together and passes right through the insulation.'],
  }),
  'DET-02': (i) => ({
    svg: wrap(330, ['Bovenkant van een kozijn met de doorgaande lijnen', 'Head of a window with the continuous lines'][i],
      R(60, 30, 60, 176, 'baksteen') + R(120, 30, 24, 180, '#FFFFFF') + R(144, 30, 84, 180, 'wol') + R(228, 30, 60, 110, 'steen') + R(228, 140, 60, 70, 'beton')
      + L('M64 209H124V178', '#55606A', 5) + R(154, 214, 68, 46, 'hout') + R(184, 260, 9, 56, '#CFE3EE')
      + L('M228 100L144 160L120 194L50 202', BLAUW, 3.4) + pijl(62, 201, -30, 3, BLAUW)
      + L('M188 34V312', ROOD, 3, '9 5') + L('M293 30V214H224V256', GROEN, 3.4)
      + pijl(258, 44, 0, 74) + pijl(90, 120, 0, 70)
      + [[BLAUW, ['water naar buiten', 'water to the outside']], [ROOD, ['warmteschil', 'thermal shell']], [GROEN, ['lucht en damp', 'air and vapour']], [INK, ['krachten', 'forces']]]
        .map(([c, t], n) => L(`M316 ${70 + n * 30}H340`, c, 4) + X(348, 75 + n * 30, t[i], { a: 'start' })).join('')
      + X(30, 60, ['buiten', 'outside'][i], { b: 1, r: -90 }) + X(400, 236, ['binnen', 'inside'][i], { b: 1 })),
    uitleg: ['Elke lijn loopt door zonder onderbreking. De blauwe lijn is de slabbe: water in de spouw komt boven het kozijn weer buiten.', 'Each line continues without a break. The blue line is the cavity tray: water in the cavity gets out again above the window.'],
  }),
  'DET-04': (i) => {
    const s = 390 / 4880, x0 = 45;
    let studs = '', joints = '';
    for (let n = 0; n < 9; n++) studs += R(x0 + n * 610 * s - 2, 46, 4, 204, 'hout');
    for (let n = 1; n < 4; n++) joints += L(`M${x0 + n * 1220 * s} 32V264`, ROOD, 1.6, '6 4');
    return {
      svg: wrap(346, ['Aanzicht van een houtskeletbouwwand met negen stijlen', 'Elevation of a timber frame wall with nine studs'][i],
        R(x0 - 2, 40, 394, 6, 'hout') + R(x0 - 2, 250, 394, 6, 'hout') + studs + joints
        + X(240, 22, ['plaatnaad, altijd op een stijl', 'board joint, always on a stud'][i], { c: ROOD })
        + DH(x0, x0 + 610 * s, 286, '610') + DH(x0, x0 + 1220 * s, 310, N(1220, i)) + DH(x0, x0 + 390, 334, N(4880, i)) + DV(26, 40, 256, N(2700, i))),
      uitleg: ['Acht vakken van 610 mm geven negen stijlen. De platen van 1.220 mm eindigen precies op een stijl.', 'Eight bays of 610 mm give nine studs. The 1,220 mm boards end exactly on a stud.'],
    };
  },
  'DET-07': (i) => {
    const row = (y, gap, t, g, o, k) => R(30, y, 50 - gap / 2, 56, 'steen') + R(400 + gap / 2, y, 50 - gap / 2, 56, 'steen')
      + R(80 + gap / 2, y + 8, 320 - gap, 40, 'hout') + X(240, y + 33, `${['kozijn', 'frame'][i]} ${N(k, i)}`, { b: 1 }) + X(240, y - 12, `${t}: ${['sparing', 'opening'][i]} ${N(o, i)}`)
      + X(80, y + 76, N(g, i), { c: ROOD, b: 1 }) + X(400, y + 76, N(g, i), { c: ROOD, b: 1 });
    return {
      svg: wrap(256, ['Kleinste en grootste voeg rond een kozijn', 'Smallest and largest gap around a frame'][i],
        row(40, 12, ['krapst', 'tightest'][i], 4.5, 2412, 2403) + row(164, 38, ['ruimst', 'widest'][i], 15.5, 2428, 2397)),
      uitleg: ['Hetzelfde detail op zijn krapst en op zijn ruimst. De voegen zijn overdreven getekend. De afdichting moet bij beide werken.', 'The same detail at its tightest and its widest. The gaps are drawn exaggerated. The seal must work for both.'],
    };
  },
  'FYS-02': (i) => {
    const y = (t) => 220 - t * 8;
    return {
      svg: wrap(282, ['Temperatuurverloop door een houten gevelelement', 'Temperature through a timber facade element'][i],
        R(90, 40, 14, 190, 'hout') + R(104, 40, 226, 190, 'wol') + R(332, 40, 12, 190, '#EDEDEB')
        + `<rect x="104" y="40" width="106" height="190" fill="${BLAUW}" opacity="0.28"/>`
        + L('M331 36V234', ROOD, 4) + L(`M50 ${y(9.3)}H400`, BLAUW, 1.8, '7 5')
        + L(`M44 ${y(0)}H84L104 ${y(0.6)}L330 ${y(19.2)}L356 ${y(20)}H410`, INK, 3)
        + X(66, y(0) - 10, '0 °C') + X(384, y(20) - 10, '20 °C') + X(404, y(9.3) + 5, '9,3 °C'.replace(',', i ? '.' : ','), { a: 'start', c: BLAUW })
        + X(157, 254, ['kouder dan het dauwpunt', 'colder than the dew point'][i], { c: BLAUW }) + X(331, 26, ['dampremmer', 'vapour control'][i], { c: ROOD, b: 1 })
        + X(50, 274, ['buiten', 'outside'][i], { b: 1 }) + X(400, 274, ['binnen', 'inside'][i], { b: 1 })),
      uitleg: ['De zwarte lijn is de temperatuur in de wand. In het blauwe deel slaat damp neer als hij daar kan komen. De dampremmer houdt hem aan de warme kant tegen.', 'The black line is the temperature in the wall. In the blue part vapour condenses if it can get there. The vapour control layer stops it on the warm side.'],
    };
  },
  'FYS-04': (i) => ({
    svg: wrap(280, ['Doorsnede van een kamer met raam, overstek en belemmering', 'Section of a room with window, overhang and obstruction'][i],
      R(200, 74, 14, 32, 'baksteen') + R(214, 74, 226, 12, 'beton') + R(200, 236, 240, 12, 'beton') + L('M440 86V236') + L('M10 240H200', INK, 2)
      + R(203, 106, 8, 96, '#8CC3E0') + R(203, 202, 8, 34, '#FFFFFF') + R(150, 88, 50, 8, 'hout') + R(52, 178, 50, 62, '#E7E2DA')
      + L('M203 154H40', INK, 1, '4 4') + L('M203 154L40 95', ROOD, 2.4) + X(112, 146, '20°', { c: ROOD, b: 1 })
      + X(77, 170, ['eigen schuur', 'own shed'][i]) + X(150, 74, ['overstek', 'overhang'][i]) + X(222, 152, ['telt mee', 'counts'][i], { a: 'start', c: BLAUW, b: 1 }) + X(222, 224, ['lager dan 0,6 m telt niet mee', 'below 0.6 m does not count'][i], { a: 'start' })
      + X(80, 268, ['buiten', 'outside'][i], { b: 1 }) + X(320, 268, ['verblijfsruimte', 'occupied room'][i], { b: 1 })),
    uitleg: ['Je rekent altijd met minstens 20 graden belemmering. Je eigen schuur en overstek maken het minder, het glas onderin telt niet mee. De tekening laat het principe zien; de meetpunten staan in NEN 2057.', 'You always calculate with at least 20 degrees of obstruction. Your own shed and overhang reduce it further, the glass at the bottom does not count. The drawing shows the principle; the measuring points are in NEN 2057.'],
  }),
  'FYS-05': (i) => {
    const deel = (x, goed) => R(x + 84, 40, 40, 170, 'wol') + R(x + 124, 40, 28, 170, 'steen') + R(x + 14, 112, 190, 26, 'beton')
      + (goed ? R(x + 84, 112, 40, 26, 'wol') + L(`M${x + 104} 40V210`, GROEN, 4) : L(`M${x + 104} 40V108M${x + 104} 142V210`, GROEN, 4) + pijl(x + 196, 125, -170, 0, ROOD))
      + X(x + 110, 28, goed ? ['met onderbreking', 'with thermal break'][i] : ['plaat loopt door', 'slab continues'][i], { b: 1, c: goed ? GROEN : ROOD })
      + X(x + 44, 234, ['buiten', 'outside'][i]) + X(x + 180, 234, ['binnen', 'inside'][i]);
    return {
      svg: wrap(246, ['Balkonplaat zonder en met onderbreking van de koudebrug', 'Balcony slab without and with a thermal break'][i], deel(8, false) + deel(252, true)),
      uitleg: ['Links stopt de isolatielijn bij de balkonplaat en stroomt warmte door het beton naar buiten. Rechts loopt de lijn door.', 'On the left the insulation line stops at the balcony slab and heat flows out through the concrete. On the right the line continues.'],
    };
  },
  'UIT-03': (i) => ({
    svg: wrap(250, ['Diagonalen meten en hoogte aflezen', 'Measuring diagonals and reading heights'][i],
      `<path d="M34 188H180L200 78H54Z" fill="#F4EDE6" stroke="${INK}" stroke-width="2"/>` + L('M34 188L200 78', ROOD, 1.8, '6 4') + L('M180 188L54 78', BLAUW, 1.8, '6 4')
      + X(106, 62, ['scheef uitgezet', 'set out askew'][i], { b: 1 }) + X(107, 208, '8 m') + X(208, 138, '6 m', { a: 'start' })
      + X(160, 110, N(10012, i), { c: ROOD, b: 1, h: '#F4EDE6' }) + X(148, 168, N(9988, i), { c: BLAUW, b: 1, h: '#F4EDE6' })
      + `<path d="M256 148H346V200H446V228H256Z" fill="#E5D3B3" stroke="${INK}" stroke-width="1.6"/>` + L('M256 60H456', ROOD, 2, '8 4') + X(356, 50, ['laserlijn', 'laser line'][i], { c: ROOD })
      + DV(300, 60, 148, N(1420, i)) + DV(384, 60, 200, N(2270, i)) + L('M390 148H436', INK, 1, '4 4') + DV(436, 148, 200, '850') + X(282, 168, ['peil', 'datum'][i])
      + X(396, 220, ['bodem sleuf', 'trench bottom'][i])),
    uitleg: ['Links: ongelijke diagonalen betekenen dat de hoeken niet recht zijn. Rechts: het verschil tussen twee aflezingen is het hoogteverschil. Een grotere aflezing ligt lager.', 'Left: unequal diagonals mean the corners are not square. Right: the difference between two readings is the height difference. A larger reading lies lower.'],
  }),
};
module.exports = { figuren };
