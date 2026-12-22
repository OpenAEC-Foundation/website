// Put a floor beam together: a rolled section of the library, whole or cut in
// half, on a plate of a size that steel suppliers sell. Which sections and plates
// can be chosen stands in the family itself.
import { locale, tr } from './i18n.js';

const size = new Intl.NumberFormat(locale, { maximumFractionDigits: 1, useGrouping: false });

export function composerOf({ el, family, type, loadFamily, list, set }) {
  const { composition } = family;
  if (!composition) return null;
  const section = el('select');
  const width = el('select');
  const thickness = el('select');
  const title = el('p', { class: 'message', role: 'status' });
  const rolled = new Map();
  let state = null;

  const option = (value, text, selected) => el('option', { value: String(value), selected }, text);
  const chosen = () => rolled.get(section.value);
  /** The nearest value of a list to the one that was chosen. */
  const nearest = (values, wanted) => values.reduce((best, v) => (Math.abs(v - wanted) < Math.abs(best - wanted) ? v : best), values[0]);

  function plates(bu, tu) {
    // The plate sticks out on both sides, so that the floor can lie on it.
    const wide = composition.plates.filter((p) => p.width > chosen().b);
    const plate = wide.find((p) => p.width === nearest(wide.map((q) => q.width), bu));
    width.replaceChildren(...wide.map((p) => option(p.width, `${p.width} mm`, p === plate)));
    const t = nearest(plate.thicknesses, tu);
    thickness.replaceChildren(...plate.thicknesses.map((v) => option(v, `${size.format(v)} mm`, v === t)));
    return { bu: plate.width, tu: t };
  }
  const name = () => `${composition.name} ${composition.half ? '½ ' : ''}${chosen().name} + ${state.bu}x${state.tu}`;
  function apply() {
    const { h, b, tw, tf, r } = chosen();
    state = plates(Number(width.value), Number(thickness.value));
    set({ h: composition.half ? h / 2 : h, b, tw, tf, r, ...state });
    title.textContent = name();
    save.disabled = false;
  }
  const save = el('button', { type: 'button', disabled: true, onclick: () => {
    const { h, b, tw, tf, r } = chosen();
    const id = name().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
    const path = `${family.path}/types/${id}`;
    const values = { h: composition.half ? h / 2 : h, b, tw, tf, r, ...state };
    const document_ = {
      header: { id: `urn:openaec:composed:${id}`, ifcxVersion: 'ifcx_alpha', dataVersion: family.identity.version, author: '', timestamp: new Date().toISOString() },
      imports: [{ uri: `urn:openaec${family.path.replaceAll('/', ':')}:${family.identity.version}` }],
      schemas: {},
      data: [
        { path: family.path, children: { [id]: path } },
        { path, attributes: { 'openaec::label': name(), 'openaec::library::type': { id, family: family.path, status: 'active', aliases: [], values: Object.entries(values).map(([parameter, number]) => ({ parameter, number })) } } },
      ],
    };
    const url = URL.createObjectURL(new Blob([`${JSON.stringify(document_, null, 1)}\n`], { type: 'application/json' }));
    el('a', { href: url, download: `${id}.ifcx` }).click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } }, 'Download deze ligger (IFCX)');

  async function fill() {
    const groups = await Promise.all(composition.sections.map(async (id) => {
      const source = list.families.find((f) => f.id === id);
      return source && loadFamily(source);
    }));
    section.replaceChildren(...groups.filter(Boolean).map((f) => el('optgroup', { label: f.names.find((n) => n.language === 'nl').text }, ...f.types.map((t) => {
      rolled.set(t.path, { name: t.name, ...t.values });
      return option(t.path, t.name);
    }))));
    // Begin with the size of the page.
    const { h, b, tw, tf } = type.values;
    const same = [...rolled].find(([, v]) => v.h === (composition.half ? 2 * h : h) && v.b === b && v.tw === tw && v.tf === tf);
    if (same) [section.value] = same;
    state = plates(type.values.bu, type.values.tu);
    title.textContent = name();
    save.disabled = false;
  }
  fill().catch((error) => { console.error(error); title.textContent = tr('De profielen konden niet worden geladen.'); });
  for (const select of [section, width, thickness]) select.addEventListener('change', apply);
  const form = el('div', { class: 'composer' },
    el('h2', {}, 'Zelf samenstellen'),
    el('label', {}, el('span', {}, composition.half ? 'Half walsprofiel' : 'Walsprofiel'), section),
    el('div', { class: 'pair' }, el('label', {}, el('span', {}, 'Breedte onderplaat'), width), el('label', {}, el('span', {}, 'Dikte onderplaat'), thickness)),
    title, save,
    el('p', { class: 'small' }, 'Plaatmaten uit de voorraadlijst van een staalleverancier. Vraag de actuele voorraad na.'));
  form.addEventListener('input', (event) => event.stopPropagation());
  return { form };
}
