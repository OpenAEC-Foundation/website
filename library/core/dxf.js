// The drawing or the model of a component as DXF, from the same commands as the module that writes DWG
// (see dwg/src/lib.rs for their form), so that both files hold the same layers, colours and shapes.
// The file is that of 2004, the first edition with colours of red, green and blue, in plain signs only.

/** Text in plain signs: another one is written by its number. */
const plain = (text) => [...String(text)].map((c) => {
  const code = c.codePointAt(0);
  if (code >= 32 && code < 127) return c;
  return code < 32 ? ' ' : [...c].length === 1 && code < 65536 ? `\\U+${code.toString(16).toUpperCase().padStart(4, '0')}` : '?';
}).join('');
const real = (value) => { const v = Number(value.toFixed(9)) + 0; return Number.isInteger(v) ? `${v}.0` : String(v).includes('e') ? v.toFixed(9) : String(v); };

// The numbered colours of old programs that lie between black, the plain colours and white.
const NUMBERED = [[1, 255, 0, 0], [2, 255, 255, 0], [3, 0, 255, 0], [4, 0, 255, 255], [5, 0, 0, 255], [6, 255, 0, 255], [30, 255, 127, 0], [34, 153, 76, 0], [38, 76, 38, 0], [40, 255, 191, 0], [54, 153, 153, 0], [94, 0, 153, 0], [140, 0, 191, 255], [174, 0, 0, 153], [250, 51, 51, 51], [251, 80, 80, 80], [252, 105, 105, 105], [253, 130, 130, 130], [254, 190, 190, 190], [255, 255, 255, 255]];
const numbered = (rgb) => NUMBERED.reduce((best, [n, ...c]) => { const far = c.reduce((s, v, i) => s + (v - rgb[i]) ** 2, 0); return far < best[1] ? [n, far] : best; }, [7, Infinity])[0];
const whole = (rgb) => rgb[0] * 65536 + rgb[1] * 256 + rgb[2];
const coloured = (rgb) => [62, numbered(rgb), 420, whole(rgb)];

/** Reads the words of one command one by one. */
function reader(line) {
  const words = line.split(' ');
  let at = 0;
  const number = () => { const v = Number(words[at]); if (words[at] === undefined || words[at] === '' || !Number.isFinite(v)) throw new Error(`'${words[at]}' is no number`); at += 1; return v; };
  const colour = () => [0, 0, 0].map(() => Math.max(0, Math.min(255, Math.round(number()))));
  const corners = () => Array.from({ length: number() }, () => [number(), number(), number()]);
  return { word: () => words[at++], number, colour, corners, loops: () => Array.from({ length: number() }, corners), rest: () => words.slice(at).join(' ') };
}

/** `commands` as made by drawingCommands() or modelCommands() of export.mjs; the answer is the text of the file. */
export function dxfOf(commands) {
  const out = [];
  let last = 0;
  const handle = () => { last += 1; return last.toString(16).toUpperCase(); };
  const put = (...pairs) => { for (let i = 0; i < pairs.length; i += 2) out.push(pairs[i], pairs[i + 1]); };

  // The fixed parts of the file name each other, so their handles come first.
  const H = Object.fromEntries(['VPORT', 'LTYPE', 'LAYER', 'STYLE', 'VIEW', 'UCS', 'APPID', 'DIMSTYLE', 'BLOCK_RECORD', 'model', 'paper', 'modelLayout', 'paperLayout', 'root', 'groups', 'layouts', 'lines', 'line', 'plots', 'plot', 'textstyle'].map((key) => [key, handle()]));

  const kinds = [];
  const layers = [];
  const shapes = [];
  let deep = false;
  for (const line of commands.split('\n').filter(Boolean)) {
    const read = reader(line);
    const command = read.word();
    if (command === 'Y') {
      const lengths = Array.from({ length: read.number() }, read.number);
      kinds.push({ name: read.rest(), lengths });
    } else if (command === 'L') {
      const rgb = read.colour();
      const weight = read.number();
      const kind = read.word().replaceAll('_', ' ');
      layers.push({ rgb, weight, kind, name: plain(read.rest()) || 'Onderdeel' });
    } else {
      if (command === 'M') deep = true;
      shapes.push([command, read]);
    }
  }

  // What is drawn. It is read into rows of its own, for the header needs the size of it.
  const low = [Infinity, Infinity, Infinity];
  const high = [-Infinity, -Infinity, -Infinity];
  const seen = (...point) => point.forEach((v, i) => { low[i] = Math.min(low[i], v); high[i] = Math.max(high[i], v); });
  const entity = (kind, layer, colour = []) => { const id = handle(); put(0, kind, 5, id, 330, H.model, 100, 'AcDbEntity', 8, layer.name, ...colour); return id; };
  const edges = (loops) => {
    put(91, loops.length);
    for (const loop of loops) {
      put(92, 3, 72, loop.some((c) => c[2]) ? 1 : 0, 73, 1, 93, loop.length);
      const bent = loop.some((c) => c[2]);
      for (const [x, y, bulge] of loop) { seen(x, y, 0); put(10, real(x), 20, real(y), ...(bent ? [42, real(bulge)] : [])); }
      put(97, 0);
    }
  };
  const area = (name, solid) => put(100, 'AcDbHatch', 10, '0.0', 20, '0.0', 30, '0.0', 210, '0.0', 220, '0.0', 230, '1.0', 2, name, 70, solid ? 1 : 0, 71, 0);
  let hatches = 0;
  const DRAW = {
    P(layer, read) {
      const closed = read.number() === 1;
      const corners = read.corners();
      if (corners.length < 2) return;
      entity('LWPOLYLINE', layer);
      put(100, 'AcDbPolyline', 90, corners.length, 70, closed ? 1 : 0, 43, '0.0');
      for (const [x, y, bulge] of corners) { seen(x, y, 0); put(10, real(x), 20, real(y), ...(bulge ? [42, real(bulge)] : [])); }
    },
    F(layer, read) {
      entity('HATCH', layer, coloured(read.colour()));
      area('SOLID', true);
      edges(read.loops());
      put(75, 0, 76, 1, 98, 0);
    },
    H(layer, read) {
      const families = Array.from({ length: read.number() }, () => [read.number(), read.number(), read.number(), read.number()]);
      const loops = read.loops();
      if (!families.length) return;
      hatches += 1;
      entity('HATCH', layer);
      area(`OPENAEC${hatches}`, false);
      edges(loops);
      put(75, 0, 76, 2, 52, '0.0', 41, '1.0', 77, 0, 78, families.length);
      // The step from one line to the next is square to the lines.
      for (const [angle, x, y, spacing] of families) put(53, real((angle * 180) / Math.PI), 43, real(x), 44, real(y), 45, real(-Math.sin(angle) * spacing), 46, real(Math.cos(angle) * spacing), 79, 0);
      put(98, 0);
    },
    T(layer, read) {
      const [x, y, height, turned] = [read.number(), read.number(), read.number(), read.number()];
      const text = plain(read.rest());
      if (!text) return;
      seen(x, y, 0);
      entity('TEXT', layer);
      put(100, 'AcDbText', 10, real(x), 20, real(y), 30, '0.0', 40, real(height), 1, text, 50, turned ? '90.0' : '0.0', 7, 'Standard', 72, 1, 11, real(x), 21, real(y), 31, '0.0', 100, 'AcDbText');
    },
    M(layer, read) {
      const own = read.number() === 1;
      const colour = read.colour();
      const [points, faces] = [read.number(), read.number()];
      // A side with the colour of its layer needs none of its own.
      const colours = own && whole(colour) !== whole(layer.rgb) ? coloured(colour) : [];
      const id = entity('POLYLINE', layer, own ? coloured(colour) : []);
      put(100, 'AcDbPolyFaceMesh', 66, 1, 10, '0.0', 20, '0.0', 30, '0.0', 70, 64, 71, points, 72, faces);
      for (let i = 0; i < points; i += 1) {
        const [x, y, z] = [read.number(), read.number(), read.number()];
        seen(x, y, z);
        put(0, 'VERTEX', 5, handle(), 330, id, 100, 'AcDbEntity', 8, layer.name, ...colours, 100, 'AcDbVertex', 100, 'AcDbPolyFaceMeshVertex', 10, real(x), 20, real(y), 30, real(z), 70, 192);
      }
      for (let i = 0; i < faces; i += 1) put(0, 'VERTEX', 5, handle(), 330, id, 100, 'AcDbEntity', 8, layer.name, ...colours, 100, 'AcDbFaceRecord', 10, '0.0', 20, '0.0', 30, '0.0', 70, 128, 71, read.number(), 72, read.number(), 73, read.number());
      put(0, 'SEQEND', 5, handle(), 330, id, 100, 'AcDbEntity', 8, layer.name);
    },
  };
  for (const [command, read] of shapes) {
    if (!DRAW[command]) throw new Error(`command '${command}' is not known`);
    const at = read.number();
    if (!layers[at]) throw new Error(`layer ${at} is not there`);
    DRAW[command](layers[at], read);
  }
  const entities = out.splice(0);
  if (!Number.isFinite(low[0])) { low.fill(0); high.fill(1); }

  // --- The tables ---
  const table = (name, records) => {
    put(0, 'TABLE', 2, name, 5, H[name], 330, 0, 100, 'AcDbSymbolTable', 70, records.length);
    if (name === 'DIMSTYLE') put(100, 'AcDbDimStyleTable');
    for (const { kind, id = handle(), rows } of records) put(0, name, name === 'DIMSTYLE' ? 105 : 5, id, 330, H[name], 100, 'AcDbSymbolTableRecord', 100, kind, ...rows);
    put(0, 'ENDTAB');
  };
  const size = high.map((v, i) => v - low[i]);
  const middle = high.map((v, i) => (v + low[i]) / 2);
  // A drawing is looked at from above, a model from the front, the left and above.
  const reach = Math.max(1, deep ? Math.hypot(...size) : Math.max(size[1], size[0] / 1.5)) * 1.1;
  const look = deep ? [[0, 0], [-1, -1.4, 0.9], middle] : [middle, [0, 0, 1], [0, 0, 0]];
  put(0, 'SECTION', 2, 'TABLES');
  table('VPORT', [{ kind: 'AcDbViewportTableRecord', rows: [2, '*Active', 70, 0, 10, '0.0', 20, '0.0', 11, '1.0', 21, '1.0', 12, real(look[0][0]), 22, real(look[0][1]), 13, '0.0', 23, '0.0', 14, '10.0', 24, '10.0', 15, '10.0', 25, '10.0', 16, real(look[1][0]), 26, real(look[1][1]), 36, real(look[1][2]), 17, real(look[2][0]), 27, real(look[2][1]), 37, real(look[2][2]), 40, real(reach), 41, '1.5', 42, '50.0', 43, '0.0', 44, '0.0', 50, '0.0', 51, '0.0', 71, 0, 72, 1000, 73, 1, 74, 3, 75, 0, 76, 0, 77, 0, 78, 0, 281, 0, 65, 1, 146, '0.0'] }]);
  const lineType = (name, about, lengths) => ({ kind: 'AcDbLinetypeTableRecord', rows: [2, name, 70, 0, 3, about, 72, 65, 73, lengths.length, 40, real(lengths.reduce((s, l) => s + Math.abs(l), 0)), ...lengths.flatMap((l) => [49, real(l), 74, 0])] });
  table('LTYPE', [lineType('ByBlock', '', []), lineType('ByLayer', '', []), lineType('Continuous', '', []), ...kinds.map((k) => lineType(plain(k.name), plain(k.name), k.lengths))]);
  // Two materials can have one name; programs do not tell capitals apart.
  const once = new Map(layers.map((l) => [l.name.toLowerCase(), l]));
  table('LAYER', [['0', 7, null, 'Continuous', -3], ...[...once.values()].map((l) => [l.name, numbered(l.rgb), whole(l.rgb), l.kind, l.weight])].map(([name, colour, exact, kind, weight]) => ({ kind: 'AcDbLayerTableRecord', rows: [2, name, 70, 0, 62, colour, ...(exact === null ? [] : [420, exact]), 6, kind, 370, weight, 390, H.plot] })));
  table('STYLE', [{ kind: 'AcDbTextStyleTableRecord', id: H.textstyle, rows: [2, 'Standard', 70, 0, 40, '0.0', 41, '1.0', 50, '0.0', 71, 0, 42, '2.5', 3, 'arial.ttf', 4, ''] }]);
  table('VIEW', []);
  table('UCS', []);
  table('APPID', [{ kind: 'AcDbRegAppTableRecord', rows: [2, 'ACAD', 70, 0] }]);
  table('DIMSTYLE', [{ kind: 'AcDbDimStyleTableRecord', rows: [2, 'Standard', 70, 0, 41, '2.5', 42, '0.625', 43, '3.75', 44, '1.25', 73, 0, 74, 0, 77, 1, 78, 8, 140, '2.5', 141, '2.5', 143, '0.03937007874', 147, '0.625', 171, 3, 172, 1, 271, 2, 272, 2, 274, 3, 278, 44, 283, 0, 284, 8, 340, H.textstyle] }]);
  table('BLOCK_RECORD', [['*Model_Space', H.model, H.modelLayout], ['*Paper_Space', H.paper, H.paperLayout]].map(([name, id, layout]) => ({ kind: 'AcDbBlockTableRecord', id, rows: [2, name, 340, layout] })));
  put(0, 'ENDSEC', 0, 'SECTION', 2, 'BLOCKS');
  for (const [name, owner] of [['*Model_Space', H.model], ['*Paper_Space', H.paper]]) {
    const paper = name === '*Paper_Space' ? [67, 1] : [];
    put(0, 'BLOCK', 5, handle(), 330, owner, 100, 'AcDbEntity', ...paper, 8, '0', 100, 'AcDbBlockBegin', 2, name, 70, 0, 10, '0.0', 20, '0.0', 30, '0.0', 3, name, 1, '');
    put(0, 'ENDBLK', 5, handle(), 330, owner, 100, 'AcDbEntity', ...paper, 8, '0', 100, 'AcDbBlockEnd');
  }
  put(0, 'ENDSEC');
  const tables = out.splice(0);

  // --- The objects ---
  const book = (id, owner, rows) => put(0, 'DICTIONARY', 5, id, 330, owner, 100, 'AcDbDictionary', 281, 1, ...rows.flatMap(([name, item]) => [3, name, 350, item]));
  put(0, 'SECTION', 2, 'OBJECTS');
  book(H.root, 0, [['ACAD_GROUP', H.groups], ['ACAD_LAYOUT', H.layouts], ['ACAD_MLINESTYLE', H.lines], ['ACAD_PLOTSTYLENAME', H.plots]]);
  book(H.groups, H.root, []);
  book(H.layouts, H.root, [['Model', H.modelLayout], ['Layout1', H.paperLayout]]);
  book(H.lines, H.root, [['Standard', H.line]]);
  put(0, 'ACDBDICTIONARYWDFLT', 5, H.plots, 330, H.root, 100, 'AcDbDictionary', 281, 1, 3, 'Normal', 350, H.plot, 100, 'AcDbDictionaryWithDefault', 340, H.plot);
  put(0, 'ACDBPLACEHOLDER', 5, H.plot, 330, H.plots);
  put(0, 'MLINESTYLE', 5, H.line, 330, H.lines, 100, 'AcDbMlineStyle', 2, 'Standard', 70, 0, 3, '', 62, 256, 51, '90.0', 52, '90.0', 71, 2, 49, '0.5', 62, 256, 6, 'BYLAYER', 49, '-0.5', 62, 256, 6, 'BYLAYER');
  [['Model', H.modelLayout, H.model, 1024], ['Layout1', H.paperLayout, H.paper, 0]].forEach(([name, id, space, flags], order) => put(0, 'LAYOUT', 5, id, 330, H.layouts, 100, 'AcDbPlotSettings', 1, '', 4, 'A3', 6, '', 40, '7.5', 41, '20.0', 42, '7.5', 43, '20.0', 44, '420.0', 45, '297.0', 46, '0.0', 47, '0.0', 48, '0.0', 49, '0.0', 140, '0.0', 141, '0.0', 142, '1.0', 143, '1.0', 70, flags, 72, 1, 73, 0, 74, 5, 7, '', 75, 16, 76, 0, 77, 2, 78, 300, 147, '1.0', 148, '0.0', 149, '0.0', 100, 'AcDbLayout', 1, name, 70, 1, 71, order, 10, '0.0', 20, '0.0', 11, '420.0', 21, '297.0', 12, '0.0', 22, '0.0', 32, '0.0', 14, '1e+20', 24, '1e+20', 34, '1e+20', 15, '-1e+20', 25, '-1e+20', 35, '-1e+20', 146, '0.0', 13, '0.0', 23, '0.0', 33, '0.0', 16, '1.0', 26, '0.0', 36, '0.0', 17, '0.0', 27, '1.0', 37, '0.0', 76, 1, 330, space));
  put(0, 'ENDSEC', 0, 'EOF');
  const objects = out.splice(0);

  put(0, 'SECTION', 2, 'HEADER', 9, '$ACADVER', 1, 'AC1018', 9, '$DWGCODEPAGE', 3, 'ANSI_1252', 9, '$INSBASE', 10, '0.0', 20, '0.0', 30, '0.0',
    9, '$EXTMIN', 10, real(low[0]), 20, real(low[1]), 30, real(low[2]), 9, '$EXTMAX', 10, real(high[0]), 20, real(high[1]), 30, real(high[2]),
    9, '$LTSCALE', 40, '1.0', 9, '$TEXTSTYLE', 7, 'Standard', 9, '$CLAYER', 8, '0', 9, '$CELTYPE', 6, 'ByLayer', 9, '$CECOLOR', 62, 256, 9, '$DIMSTYLE', 2, 'Standard',
    9, '$LUNITS', 70, 2, 9, '$LUPREC', 70, 2, 9, '$HANDSEED', 5, (last + 1).toString(16).toUpperCase(), 9, '$MEASUREMENT', 70, 1, 9, '$LWDISPLAY', 290, 1, 9, '$INSUNITS', 70, 4, 9, '$PSTYLEMODE', 290, 1, 0, 'ENDSEC',
    0, 'SECTION', 2, 'CLASSES', 0, 'CLASS', 1, 'ACDBDICTIONARYWDFLT', 2, 'AcDbDictionaryWithDefault', 3, 'ObjectDBX Classes', 90, 0, 91, 1, 280, 0, 281, 0, 0, 'CLASS', 1, 'ACDBPLACEHOLDER', 2, 'AcDbPlaceHolder', 3, 'ObjectDBX Classes', 90, 0, 91, 1, 280, 0, 281, 0, 0, 'CLASS', 1, 'LAYOUT', 2, 'AcDbLayout', 3, 'ObjectDBX Classes', 90, 0, 91, 2, 280, 0, 281, 0, 0, 'ENDSEC');
  return `${[out, tables, [0, 'SECTION', 2, 'ENTITIES'], entities, [0, 'ENDSEC'], objects].map((rows) => rows.join('\n')).join('\n')}\n`;
}
