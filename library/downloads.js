// The buttons that make a file of what is on the page, in the sizes that are filled in: the drawing
// as DWG, DXF, IFCCAD, PDF or SVG and the model as DWG, DXF, IFC, IFCX or as a file that SketchUp opens.
import { colladaOf, drawingCommands, ifccadOf, modelCommands, pdfOf, sheetOf, svgOf } from './core/export.js';
import { dxfOf } from './core/dxf.js';
import { ifcOf } from './core/ifc-step.js';
import { modelIfcxOf } from './core/model-ifcx.js';
import { dwg } from './dwg.js';
import { surfaceOf } from './surface.js';

const KINDS = { dwg: 'image/vnd.dwg', dxf: 'image/vnd.dxf', ifc: 'application/x-step', pdf: 'application/pdf', svg: 'image/svg+xml', ifcx: 'application/json', dae: 'model/vnd.collada+xml' };

/** Hands a file to the browser to keep. */
function keep(name, kind, content) {
  const url = URL.createObjectURL(new Blob([content], { type: KINDS[kind] }));
  const link = document.createElement('a');
  link.href = url;
  link.download = `${name}.${kind}`;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 60000);
}

/**
 * `about()` gives the id, path, name, version, values and changed of what is on the page. For the model as
 * IFC it can also give:
 *   classification  [{ system, code, uri }]; the class comes from the one with the system 'IFC 4.3'
 *   sizes           [{ name, title, unit }] of the parameters: how their values are called in the file
 *   ifc             { class, typeClass, predefined }, for a page that knows itself what it shows, such as
 *                   { class: 'IfcSlab', predefined: 'FLOOR' }; without typeClass it is the class with Type behind it
 * `more` holds files a page makes itself, [text, part, kind, make]; one with the text of a file here takes its place.
 */
export function downloads({ el, tr, number, moving = () => null, solidsOf, materials, drawing, drawn, about, flat = false, more = [] }) {
  const message = el('p', { class: 'small', role: 'status' });
  const figures = (value) => number(value, Number.isInteger(value) ? 0 : 1);
  const fileName = (part) => {
    const { id, path, changed, level } = about();
    return [id.replace(/^nl-/, ''), path.split('/').pop(), changed && 'aangepast', level && `lod${level}`, part].filter(Boolean).join('-');
  };
  const title = () => { const { name, changed } = about(); return name + (changed ? ` (${tr('aangepast')})` : ''); };
  const sheet = () => { const { result, style } = drawing(); return sheetOf(result, style, { number: figures }); };
  const look = () => ({ title: title(), colourOf: (solid) => surfaceOf(solid.material, materials.get(solid.material), solid.finish), materialName: (id) => materials.get(id)?.name ?? id });
  const today = () => new Date().toISOString().slice(0, 10);
  const source = () => { const known = about(); return { page: window.location.href, ...known, name: title(), date: today() }; };
  const page = () => {
    const { id, version } = about();
    return [`OpenAEC Library, ${id}`, `${tr('Versie')} ${version}, CC BY 4.0`, `${tr('Datum')} ${new Date().toLocaleDateString(tr('nl-NL'))}`, 'open-aec.com/library'];
  };
  const files = {
    '2D': [
      ['DWG', '2d', 'dwg', () => dwg(drawingCommands(sheet()))],
      ['DXF', '2d', 'dxf', () => dxfOf(drawingCommands(sheet()))],
      ['IFCCAD', '2d', 'ifcx', () => { const { result, style } = drawing(); return ifccadOf(result, style, { ...about(), date: today() }); }],
      ['PDF', '2d', 'pdf', () => pdfOf(sheet(), { title: title(), rows: page(), scaleText: tr('Schaal'), number: figures })],
      ['SVG', '2d', 'svg', () => svgOf(sheet(), { title: title() })],
    ],
    '3D': [
      ['DWG', '3d', 'dwg', () => dwg(modelCommands(solidsOf(), look()))],
      ['DXF', '3d', 'dxf', () => dxfOf(modelCommands(solidsOf(), look()))],
      ['IFC 4.3', '3d', 'ifc', () => ifcOf(solidsOf(), look(), source())],
      ['IFCX', '3d', 'ifcx', () => modelIfcxOf(solidsOf(), look(), { ...source(), motion: moving() })],
      ['SketchUp (DAE)', '3d', 'dae', () => colladaOf(solidsOf(), look())],
    ],
  };
  for (const own of more) {
    const at = files['3D'].findIndex(([text]) => text === own[0]);
    if (at < 0) files['3D'].push(own); else files['3D'][at] = own;
  }
  const button = ([text, part, kind, make]) => el('button', {
    type: 'button',
    onclick: async ({ currentTarget: pressed }) => {
      if (part === '2d' && !drawn()) { message.textContent = tr('Dit onderdeel komt niet op de tekening.'); return; }
      pressed.disabled = true;
      message.textContent = tr('Het bestand wordt gemaakt…');
      // Let the page show that before the work starts.
      await new Promise((done) => { setTimeout(done, 20); });
      try {
        const content = await make();
        keep(fileName(part), kind, content);
        message.textContent = `${fileName(part)}.${kind}`;
      } catch (error) {
        console.error(error);
        message.textContent = tr('Het bestand kon niet worden gemaakt. Probeer een andere maat of een ander bestand.');
      } finally {
        pressed.disabled = false;
      }
    },
  }, text);
  return el('section', { class: 'downloads', 'aria-label': tr('Downloaden') },
    el('h2', {}, 'Downloaden'),
    // A sign for a drawing has no model.
    ...Object.entries(files).filter(([name]) => !flat || name === '2D').map(([name, list]) => el('div', { class: 'choices', role: 'group', 'aria-label': name === '2D' ? tr('2D-tekening') : tr('3D-model') }, el('span', {}, name === '2D' ? '2D-tekening' : '3D-model'), ...list.map(button))),
    el('p', { class: 'small' }, 'Met de maten die je hebt ingevuld.'), message,
    el('p', { class: 'small' }, el('a', { href: new URL('dwg-notices.txt', import.meta.url).href }, 'Software achter de DWG-bestanden')));
}
