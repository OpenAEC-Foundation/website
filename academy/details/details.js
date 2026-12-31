// Detailviewer van de Academy. Een detail is een lijst verwijzingen naar
// onderdelen van de bibliotheek (/library/); vorm, materiaal en maten komen
// daar bij het openen vandaan. Tekst komt alleen als tekst op de pagina.
import { readFamily } from '/library/core/engine.js';
import { behindOf, buildUp, castPieces, compose, crossOf, defaultsOf, DEPTH, fireOf, foilsAlong, forView, hiddenOf, insulating, jointsOf, offered, rangesOf, readDetail, settled, shownAs, solidsOf, vary, weightOf } from '/library/core/detail.js';
import { framesOf, heatOfBuildUp, leakOf, studsOf, uwOf } from '/library/core/thermal.js';
import { flatten } from '/library/core/geometry.js';
import { bareName, breakLines, cutLine, frameOf, HALL_PARTS, labelOf, levelsOf, measuresOf, SYSTEM_NAMES, FLOOR_NAMES, systemNameOf, textsOf, textWords, wordsOf } from '/library/core/sheet.js';
import { viewer } from '/library/viewer.js?v=20261228b';
import { building, facadeAt, HALL_PLACES, MIXED, placesIn } from '/academy/details/gebouw.js?v=20261231a';
import { boxButtons, navigation } from '/academy/details/ruimte.js?v=20261228a';
import { feedbackOn } from '/academy/details/feedback.js?v=20261224zg';
import { familiesFor, hatchOf, linesOver, marksOver, sectionStyle } from '/library/core/hatch.js';

const EN = document.documentElement.lang === 'en';
const lang = EN ? 'en' : 'nl';
const t = (nl, en) => (EN ? en : nl);
const API = '/library/api/v1/';
const app = document.getElementById('details-app');
const named = (list) => list?.find((n) => n.language === lang)?.text ?? list?.[0]?.text ?? '';
const number = (v, digits = 2, least = 0) => new Intl.NumberFormat(EN ? 'en-GB' : 'nl-NL', { maximumFractionDigits: digits, minimumFractionDigits: least }).format(v);

const SUBJECTS = { foundation: t('Fundering', 'Foundation'), floor: t('Vloer', 'Floor'), opening: t('Kozijnen & vliesgevels', 'Windows, doors & curtain walls'), corner: t('Gevelhoek', 'Facade corner'), separation: t('Woningscheiding', 'Separation'), roof: t('Dak', 'Roof'), facade: t('Gevel', 'Facade'), frame: t('Draagconstructie', 'Main structure'), 'inner-wall': t('Binnenwand', 'Inner wall') };
const GROUPS = {
  structure: t('Constructie', 'Structure'), timber: t('Houtskelet', 'Timber frame'), board: t('Beplating', 'Boards'), insulation: t('Isolatie', 'Insulation'), finish: t('Afwerking', 'Finishes'), frame: t('Kozijn', 'Frame'), glass: t('Glas', 'Glass'),
  core: t('Kanalen van de vloer', 'Cores of the floor'), nib: t('Oplegnokken', 'Bearing nibs'), pile: t('Paal of strook', 'Pile or strip'), rebar: t('Wapening', 'Reinforcement'), foil: t('Folies', 'Foils'), seal: t('Luchtdichte tape', 'Airtight tape'),
  cladding: t('Gevelbekleding', 'Cladding'), membrane: t('Waterkering en banden', 'Damp-proofing and strips'), connector: t('Ankers en schroeven', 'Brackets and screws'), ground: t('Grond en kruipruimte', 'Ground and crawl space'),
};
const FIRE = [
  { test: (c) => /^A/.test(c ?? ''), colour: '#C9D3D8', text: t('A1 of A2, niet of nauwelijks brandbaar', 'A1 or A2, not or hardly combustible') },
  { test: (c) => /^D/.test(c ?? ''), colour: '#E9A23B', text: t('D, zoals hout', 'D, such as wood') },
  { test: () => true, colour: '#FFFFFF', text: t('Hangt af van het product', 'Depends on the product') },
];

function el(tag, attributes = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (name.startsWith('on')) element.addEventListener(name.slice(2), value);
    else if (value !== null && value !== undefined) element.setAttribute(name, value);
  }
  element.append(...children.flat().filter((c) => c !== null && c !== undefined));
  return element;
}
const svg = (tag, attributes = {}, ...children) => {
  const element = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
  element.append(...children);
  return element;
};

const cache = new Map();
const load = (url) => {
  if (!cache.has(url)) cache.set(url, fetch(API + url, { cache: 'no-cache' }).then((r) => { if (!r.ok) throw new Error(`${url}: ${r.status}`); return r.json(); }));
  return cache.get(url);
};

/** Alles wat elk detail nodig heeft: lijst, materialen, eigenschappen, arceringen, aanzichten. */
const shared = (async () => {
  const list = await load('nl/index.json');
  const nodes = async (files) => (await Promise.all(files.map((f) => load(f.url)))).flatMap((d) => d.data);
  const [materialNodes, standards, viewNodes, windowNodes, junctionNodes] = await Promise.all([nodes(list.materials), nodes(list.standards), nodes([list.detailViews]), nodes(list.materialValues.filter((f) => f.kind === 'windows')), nodes(list.materialValues.filter((f) => f.kind === 'junctions'))]);
  const pick = (from, attribute, key) => new Map(from.filter((n) => n.attributes?.[attribute]).map((n) => [n.attributes[attribute][key], { ...n.attributes[attribute], names: n.attributes[attribute].names ?? n.attributes['openaec::library::names'], text: n.attributes['openaec::library::descriptions'] }]));
  return {
    list,
    materials: pick(materialNodes, 'openaec::library::material', 'id'),
    properties: pick(materialNodes, 'openaec::library::properties', 'material'),
    hatches: pick(standards, 'openaec::library::hatch', 'key'),
    windows: new Map(windowNodes.map((n) => n.attributes['openaec::window::value']).map((w) => [`${w.kind}/${w.id}`, w])),
    junctions: new Map(junctionNodes.map((n) => n.attributes['openaec::junction::default']).map((j) => [j.id, j])),
    views: [...pick(viewNodes, 'openaec::detail::view', 'id').values()],
  };
})();

/**
 * De keuze die voor alle details van een gebouw tegelijk geldt: het bouwsysteem van de seriematige
 * woningbouw, of de bestaande vloer bij verbouw. Een plek heeft per keuze een detail, en soms legt
 * de keuze in dat detail ook een optie vast.
 */
const FAMILIES = {
  rijwoningen: { systems: [...Object.keys(SYSTEM_NAMES.nl), 'staalframe'], label: t('Bouwsysteem', 'Building system') },
  villa: { systems: [...Object.keys(SYSTEM_NAMES.nl), 'staalframe'], label: t('Bouwsysteem', 'Building system') },
  verbouw: { systems: Object.keys(FLOOR_NAMES.nl), label: t('Bestaande vloer', 'Existing floor') },
  restauratie: { systems: ['monument'], label: t('Gebouw', 'Building') },
  appartementen: { systems: ['stapelbouw', 'houtbouw'], label: t('Bouwsysteem', 'Building system') },
  hal: { systems: ['staal', 'hout', 'beton'], label: t('Draagconstructie', 'Main structure') },
  ziekenhuis: { systems: ['ziekenhuis'], label: t('Gebouw', 'Building') },
};
/** Plekken waar een appartementengebouw hetzelfde detail heeft als de seriematige woningbouw. */
const LENT = { stapelbouw: { system: 'kalkzandsteen', places: ['fundering-langsgevel', 'kozijn-onderdorpel', 'kozijn-bovendorpel', 'kozijn-stijl', 'gevelhoek'] } };
/** De systemen die nog geen eigen details in de bibliotheek hebben. */
const NEW_SYSTEMS = { staalframe: t('staalframe', 'light steel frame'), staal: t('staal', 'steel'), hout: t('hout', 'timber'), beton: t('prefab beton', 'precast concrete') };
const nameOfSystem = (system, language = lang) => NEW_SYSTEMS[system] ?? systemNameOf(system, language);
const systemName = (system) => { const name = nameOfSystem(system); return name[0].toUpperCase() + name.slice(1); };
/** De keuzes van een hal: het dak, de gevel en een kraanbaan. In het voorbeeld kan elke gevel een andere opbouw hebben; een betonnen hal heeft altijd wanden van beton. */
const HALL = { roof: { label: t('Dak', 'Roof'), options: ['hellend', 'plat'] }, facade: { label: t('Gevel', 'Facade'), options: [MIXED, 'sandwich', 'binnendoos', 'gevelplaat', 'beton'] }, crane: { label: t('Kraanbaan', 'Crane runway'), options: ['zonder', 'met'] } };
const CRANE = { zonder: t('zonder', 'without'), met: t('met', 'with') };
const hallPart = (option) => { const name = option === MIXED ? t('elke gevel anders', 'a different one on each side') : CRANE[option] ?? HALL_PARTS[lang][option]; return name[0].toUpperCase() + name.slice(1); };
/** Het dak, de gevel of de kraanbaan waar een detail aan vastzit; anders niets. */
const boundTo = (item, key) => item[key] ?? (key === 'crane' ? HALL_PLACES[item.place]?.[3]?.crane : undefined);
/** Of een detail bij deze hal hoort. Een detail zonder eigen dak of gevel geldt voor beide. */
const suits = (item, hall = settings.hall) => Object.keys(HALL).every((key) => !boundTo(item, key) || boundTo(item, key) === (key === 'facade' ? facadeAt(item.place, hall.facade) : hall[key]));
/** In een villa ligt een breedplaatvloer als verdiepingsvloer, waar het detail die keuze heeft. */
const PLANK = 3;
const villaOf = (detail) => (settings.building === 'villa' && detail.parameters?.some((p) => p.name === 'vloersoort') ? { vloersoort: PLANK } : {});
/** De knoppen voor het dak, de gevel en de kraanbaan van een hal; `offered` zegt welke standen er zijn. */
const hallPickers = (pick, offered = () => true, now = settings.hall) => Object.entries(HALL).map(([key, { label, options }]) => [key, label, options.filter((o) => offered(key, o))]).filter(([, , options]) => options.length > 1).map(([key, label, options]) => el('div', { class: 'dt-system' }, el('span', { class: 'dt-system-name', id: `dt-hal-${key}` }, label),
  el('div', { class: 'dt-modes', role: 'group', 'aria-labelledby': `dt-hal-${key}` }, options.map((o) => el('button', { type: 'button', 'data-choice': key, 'data-system': o, 'aria-pressed': String(o === now[key]), onclick: () => { if (o !== now[key]) pick(key, o); } }, hallPart(o))))));

/** Bij welk gebouw een detail hoort. */
const buildingOf = (item) => Object.keys(FAMILIES).find((id) => FAMILIES[id].systems.includes(item.systems[0].system));
/** De gekozen stand van een gebouw; null bij een gebouw zonder keuze. */
const systemIn = (building) => settings.systems[building] ?? null;
const drawnFor = (item, system) => item.systems?.some((s) => s.system === system) ?? false;
/** Een detail dat in elk bouwsysteem hetzelfde is, zoals de nok, geldt ook voor staalframe. */
const fits = (item, system) => drawnFor(item, system) || (system === 'staalframe' && buildingOf(item) === 'rijwoningen' && item.systems.length === Object.keys(SYSTEM_NAMES.nl).length && !item.id.includes('-ks-'));
/** Het bouwsysteem waarin het gekozen appartementengebouw dit detail leent; null als het dat niet doet. */
const lentTo = (item) => { const from = settings.building === 'appartementen' && LENT[systemIn('appartementen')]; return from && from.places.includes(item.place) && drawnFor(item, from.system) ? from.system : null; };
/** De opties die het systeem in dit detail vastlegt. */
const fixedBy = (item, system) => Object.fromEntries((item.systems?.find((s) => s.system === system)?.values ?? []).map((v) => [v.parameter, v.number]));
/** Het adres van een detail, met het systeem erbij als er meer dan één kan. */
const linkTo = (item, system, view = 'bouwkundig') => `#/${item.id}/${view}${item.systems?.length > 1 ? `/${system}` : ''}`;
/** De knoppen voor het bouwsysteem of de bestaande vloer. */
const systemPicker = (building, pick, offered = FAMILIES[building].systems) => el('div', { class: 'dt-system' }, el('span', { class: 'dt-system-name', id: 'dt-systeem' }, FAMILIES[building].label),
  el('div', { class: 'dt-modes', role: 'group', 'aria-labelledby': 'dt-systeem' }, offered.map((s) => el('button', { type: 'button', 'data-system': s, 'aria-pressed': String(s === systemIn(building)), onclick: () => { if (s !== systemIn(building)) pick(s); } }, systemName(s)))));

const made = new Map();
/** Het detail met de keuzes van de lezer. De stand uit de bibliotheek is `open`. */
function chosen(d, values) {
  if (!Object.keys(values).length) return d;
  const key = JSON.stringify(values);
  d.variants ??= new Map();
  if (!d.variants.has(key)) {
    const detail = vary(d.detail, values);
    const parts = compose(detail, d.families);
    d.variants.set(key, { ...d, detail, parts, behind: behindOf(detail, d.families, parts), frames: null, values });
  }
  return d.variants.get(key);
}

/** Eén detail met zijn onderdelen, opgebouwd uit de families in de bibliotheek. */
function open(item) {
  if (!made.has(item.id)) {
    made.set(item.id, (async () => {
      const { list } = await shared;
      const source = await load(item.files.detail.url);
      const documents = await Promise.all(item.families.map((path) => {
        const family = list.families.find((f) => f.path === path);
        if (!family) throw new Error(`${path} ${t('staat niet in de bibliotheek', 'is not in the library')}`);
        return load(family.files.family.url);
      }));
      const families = new Map(documents.map((d) => { const f = readFamily(d); return [f.path, f]; }));
      const names = new Map(documents.flatMap((d) => d.data).map((n) => [n.path, n.attributes['openaec::library::names']]));
      const detail = readDetail(source);
      const parts = compose(detail, families);
      return { source, documents, families, detail, parts, behind: behindOf(detail, families, parts), nameOf: (type) => named(names.get(type)) };
    })());
  }
  return made.get(item.id);
}

let worker = null;
/** De som die nu loopt; er loopt er steeds maar een. */
let job = null;
const heats = new Map();
/** Zo lang mag een som duren voordat de pagina hem als mislukt meldt. */
const PATIENCE = 60_000;

/** Ruim de worker en zijn som op. Een som zonder antwoord wordt niet onthouden, zodat hij later opnieuw kan. */
function halt(error) {
  worker?.terminate();
  worker = null;
  if (!job) return;
  const { key, reject, timer } = job;
  clearTimeout(timer);
  job = null;
  heats.delete(key);
  reject(error);
}

/**
 * Haal de rekenbestanden een keer per bezoek vers op. Anders kan een browser na een update van de
 * site een nieuwe pagina met een oude rekenkern uit zijn cache gebruiken.
 */
const HEAT_WORKER = '/academy/details/heat-worker.js';
let fresh = null;
const renew = () => {
  const seen = new Set();
  const visit = async (url) => {
    if (seen.has(url)) return;
    seen.add(url);
    const text = await (await fetch(url, { cache: 'no-cache' })).text();
    await Promise.all([...text.matchAll(/^import [^;']*? from '([^']+)'/gm)].map(([, path]) => visit(new URL(path, new URL(url, location.href)).pathname)));
  };
  fresh ??= visit(HEAT_WORKER).catch(() => { fresh = null; });
  return fresh;
};

/**
 * Warmteverlies van een detail; één keer gerekend per bezoek. Een nieuwe keuze breekt de som van
 * de vorige af, zodat het antwoord niet achter een rij oude sommen hoeft te wachten.
 */
function heat(item, made1, properties) {
  const key = `${item.id} ${JSON.stringify(made1.values ?? {})}`;
  if (!heats.has(key)) {
    halt(new Error('superseded'));
    heats.set(key, new Promise((resolve, reject) => {
      const mine = { key, resolve, reject, timer: setTimeout(() => { if (job === mine) halt(new Error('timeout')); }, PATIENCE) };
      job = mine;
      renew().then(() => {
        if (job !== mine) return;
        if (!worker) {
          worker = new Worker(HEAT_WORKER, { type: 'module' });
          worker.onmessage = ({ data }) => {
            if (data.key !== job?.key) return;
            if (data.error) { halt(new Error(data.error)); return; }
            clearTimeout(job.timer);
            job.resolve(data.result);
            job = null;
          };
          worker.onerror = (event) => halt(new Error(event.message || 'worker'));
        }
        worker.postMessage({ key, values: made1.values ?? {}, detail: made1.source, families: made1.documents, properties: [...properties].map(([id, { conductivity }]) => [id, { conductivity }]) });
      });
    }));
  }
  return heats.get(key);
}

const pathOf = (loops) => loops.map((loop) => `M${flatten(loop, 24).map(([x, y]) => `${x},${-y}`).join('L')}Z`).join('');
const boxOf = (loops) => {
  const p = loops.flat();
  return { x0: Math.min(...p.map((q) => q[0])), y0: Math.min(...p.map((q) => q[1])), x1: Math.max(...p.map((q) => q[0])), y1: Math.max(...p.map((q) => q[1])) };
};
/** Een kleur voor de helft naar lichtgrijs, voor wat er al staat. */
const paler = (colour) => { const c = colour.startsWith('#') ? [1, 3, 5].map((i) => parseInt(colour.slice(i, i + 2), 16)) : colour.match(/\d+/g).map(Number); const grey = c.reduce((a, b) => a + b) / 3; return `rgb(${c.map((v) => Math.round((0.3 * v + 0.7 * grey) * 0.5 + 121)).join(',')})`; };
const tint = (colour, keep) => `rgb(${colour.map((c) => Math.round(255 * (1 - keep + keep * c))).join(',')})`;
let serial = 0;

/** Blauw is koud, geel is warm. */
const RAMP = [[35, 72, 140], [66, 134, 190], [150, 196, 214], [246, 232, 190], [246, 190, 92], [217, 119, 6]];
function heatColour(f) {
  const at = Math.min(0.9999, Math.max(0, f)) * (RAMP.length - 1);
  const k = Math.floor(at);
  return RAMP[k].map((v, i) => Math.round(v + (RAMP[k + 1][i] - v) * (at - k)));
}

/** Het temperatuurveld als vlakken en lijnen per 2 graden, binnen het kader van het detail. */
function heatLayer({ field }, [x0, y0, x1, y1], range) {
  const { xs, ys, nx, ny, temperature, conductivity } = field;
  const step = Math.max(x1 - x0, y1 - y0) / 700;
  const [w, h] = [Math.round((x1 - x0) / step), Math.round((y1 - y0) / step)];
  const cells = (lines, from, n, down) => { let i = 0; return Array.from({ length: n }, (_, k) => k).map((k) => { const v = from + (k + 0.5) * step; if (!k) i = 0; while (i < lines.length - 2 && lines[i + 1] < v) i += 1; return v < lines[0] || v > lines.at(-1) ? -1 : i; }); };
  const [cx, cy] = [cells(xs, x0, w), cells(ys, y0, h)];
  const canvas = el('canvas', { width: w, height: h });
  const context = canvas.getContext('2d');
  const image = context.createImageData(w, h);
  for (let j = 0; j < h; j += 1) {
    for (let i = 0; i < w; i += 1) {
      if (cx[i] < 0 || cy[j] < 0) continue;
      const n = cy[j] * nx + cx[i];
      if (!conductivity[n]) continue;
      const [r, g, b] = heatColour((temperature[n] - range[0]) / (range[1] - range[0]));
      image.data.set([r, g, b, 255], ((h - 1 - j) * w + i) * 4);
    }
  }
  context.putImageData(image, 0, 0);
  // Lijnen van gelijke temperatuur door de middens van de cellen.
  const mid = (lines, i) => (lines[i] + lines[i + 1]) / 2;
  let d = '';
  for (let j = 0; j + 1 < ny; j += 1) {
    if (ys[j + 1] < y0 || ys[j] > y1) continue;
    for (let i = 0; i + 1 < nx; i += 1) {
      if (xs[i + 1] < x0 || xs[i] > x1) continue;
      const at = [j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i];
      if (at.some((n) => !conductivity[n])) continue;
      const v = at.map((n) => temperature[n]);
      const p = [[mid(xs, i), mid(ys, j)], [mid(xs, i + 1), mid(ys, j)], [mid(xs, i + 1), mid(ys, j + 1)], [mid(xs, i), mid(ys, j + 1)]];
      for (let level = Math.ceil(Math.min(...v) / 2) * 2; level <= Math.max(...v); level += 2) {
        const hit = [];
        for (let k = 0; k < 4; k += 1) {
          const m = (k + 1) % 4;
          if ((v[k] < level) !== (v[m] < level)) { const f = (level - v[k]) / (v[m] - v[k]); hit.push([p[k][0] + f * (p[m][0] - p[k][0]), p[k][1] + f * (p[m][1] - p[k][1])]); }
        }
        for (let k = 0; k + 1 < hit.length; k += 2) d += `M${hit[k][0].toFixed(1)},${(-hit[k][1]).toFixed(1)}L${hit[k + 1][0].toFixed(1)},${(-hit[k + 1][1]).toFixed(1)}`;
      }
    }
  }
  return [svg('image', { href: canvas.toDataURL(), x: x0, y: -y1, width: x1 - x0, height: y1 - y0, preserveAspectRatio: 'none' }), svg('path', { class: 'dt-isotherm', d })];
}

const fireColour = (material, properties) => FIRE.find((f) => f.test(properties.get(material)?.reactionToFire)).colour;

/** De onderdelen van een detail in één aanzicht, binnen het kader van het detail. */
function partsLayer({ detail, parts, behind }, view, { materials, properties, hatches }, { warm, pick, small = false, colour = true }) {
  const [x0, y0, x1, y1] = detail.frame;
  // Beton dat in één keer gestort wordt, krijgt één omtrek zonder naden.
  const pieces = castPieces(parts);
  // Op een constructietekening is beton effen grijs en de rest wit met een lichte arcering.
  const structural = view.style === 'structural';
  if (structural) colour = false;
  serial += 1;
  const frame = `dt-frame-${serial}`;
  const area = svg('g', { 'clip-path': `url(#${frame})` });
  // In een klein plaatje liggen de lijnen van de arcering verder uit elkaar.
  const scale = small ? detail.scale * 2.2 : detail.scale;
  if (warm) area.append(...heatLayer(warm, detail.frame, [detail.heat.outside, detail.heat.inside]));
  // Wat achter de doorsnede zichtbaar is: een licht vlak met dunne aanzichtslijnen.
  for (const b of behind) {
    const how = shownAs(view, b);
    if (!how) continue;
    const full = how === 'full';
    const paint = view.paint === 'temperature' ? '#F4F3F0' : view.paint === 'fire' ? fireColour(b.material, properties) : view.paint === 'plain' ? '#FFFFFF' : !colour ? '#FFFFFF' : tint(materials.get(b.material)?.colour ?? [0.8, 0.8, 0.8], 0.22);
    area.append(svg('path', { class: 'dt-behind', d: pathOf([b.loop]), fill: full ? paint : '#F8F7F5', ...(view.paint === 'fire' && full ? { 'fill-opacity': 0.35 } : {}) }),
      ...b.lines.map((l) => cutLine(l, detail)).filter(Boolean).map((l) => svg('polyline', { class: `dt-view${full ? '' : ' dt-pale'}${b.component.state === 'existing' ? ' dt-old-line' : ''}`, points: points(l) })));
  }
  const outlined = new Set();
  for (const part of parts) {
    const { group, id } = part.component;
    const piece = pieces.find((p) => p.parts.includes(part));
    const how = shownAs(view, part);
    if (!how) continue;
    const full = how === 'full';
    const old = part.component.state === 'existing';
    const g = svg('g', { class: `${old ? 'dt-old ' : ''}${full ? `dt-part dt-g-${group}` : 'dt-part dt-faint'}${piece ? ' dt-cast' : ''}${part.component.type.includes('/kruipruimte/') ? ' dt-room' : ''}`, 'data-part': id });
    // Een tochtprofiel heeft een eigen vorm en blijft zoals het is.
    if (full && LINED.has(group) && part.profiles.length === 1 && part.profiles[0].loops[0].length === 4) {
      // Een folie is te dun om te tekenen: zij krijgt een gekleurde lijn door haar midden.
      // Het midden van de twee korte kanten, zodat een folie op een helling meeloopt.
      const [p, q, r, u] = part.profiles[0].loops[0];
      const half = (m, n) => [(m[0] + n[0]) / 2, (m[1] + n[1]) / 2];
      const middle = Math.hypot(q[0] - p[0], q[1] - p[1]) > Math.hypot(r[0] - q[0], r[1] - q[1]) ? [half(p, u), half(q, r)] : [half(p, q), half(r, u)];
      g.style.setProperty('--own', colour ? tint(materials.get(part.values.material)?.colour ?? [0, 0, 0], 1) : '#1C1917');
      g.append(svg('polyline', { class: 'dt-line-hit', points: points(middle) }), svg('polyline', { class: `dt-line${part.component.type.endsWith('/dampopen') ? ' dt-dashed' : ''}`, points: points(middle) }));
      if (pick) g.addEventListener('click', () => pick(id));
      area.append(g);
      continue;
    }
    // Wat achter de doorsnede ligt, zoals een oplegnok: alleen gestippelde lijnen.
    const hidden = hiddenOf(part);
    if (hidden) {
      const { x0: a, y0: b, x1: c, y1: e } = boxOf(part.profiles.flatMap((p) => p.loops));
      g.classList.add('dt-hidden-part');
      // De isolatie loopt voor de nok langs; haar arcering stopt aan de rand, zodat alleen het kruis overblijft.
      const clear = full && part.component.type.includes('/oplegnok/') && !warm;
      // Zo ook de arcering van de plaat in de zone van de kanalen: anders lezen de stippellijnen als arcering.
      const slab = full && view.paint === 'hatch' && !structural && part.component.type.includes('/kanaal/') && parts.find((o) => o.component.type.includes('/betonlaag/types/kanaalplaat-') && ((q) => q.x0 < c - 1 && q.x1 > a + 1 && q.y0 < b && q.y1 > e)(boxOf(o.profiles.flatMap((q) => q.loops))));
      const plain = slab && (colour ? tint(materials.get(slab.values.material)?.colour ?? [0.8, 0.8, 0.8], 0.6) : '#FFFFFF');
      if (plain) { const [from, to] = ((q) => [Math.max(a, q.x0), Math.min(c, q.x1)])(boxOf(slab.profiles.flatMap((q) => q.loops))); g.append(svg('rect', { x: from, y: -e, width: to - from, height: e - b, fill: old ? paler(plain) : plain })); }
      g.append(svg('rect', { class: `dt-hidden-hit${clear ? ' dt-hidden-clear' : ''}`, x: a, y: -e, width: c - a, height: e - b }), ...hidden.map((l) => cutLine(l, detail)).filter(Boolean).map((l) => svg('polyline', { class: 'dt-hidden', points: points(l) })));
      if (pick) g.addEventListener('click', () => pick(id));
      area.append(g);
      continue;
    }
    // Een rollaag krijgt een kruis in plaats van een arcering.
    const crossed = full && !structural ? crossOf(part) : [];
    // De golf naast een doorgesneden dakpan is aanzicht: een leeg vlak met een dunne lijn, achter de scherf.
    const beside = part.component.type.includes('/dakpan/') ? part.profiles.filter((p) => p.open) : [];
    g.append(...beside.map((p) => svg('path', { class: `dt-view dt-roll${full ? '' : ' dt-pale'}`, d: pathOf(p.loops) })));
    for (const p of part.profiles.filter((q) => !beside.includes(q))) {
      const material = materials.get(p.material);
      const d = pathOf(p.loops);
      const concrete = structural && material?.category === 'concrete' && !/_aanzicht$/.test(material.pattern ?? '');
      const style = concrete ? {} : sectionStyle(part.family, { material: p.material, grain: p.grain }, materials, hatches);
      // Gewapend beton uit het werk is in NEN 47 zelf een grijze toon.
      let fill = colour ? tint(material?.colour ?? [0.8, 0.8, 0.8], 0.6) : /^NEN47_5_/.test(material?.pattern ?? '') ? '#D4D4D4' : '#FFFFFF';
      if (view.paint === 'temperature') fill = warm && (full || group === 'nib' || (group === 'cladding' && insulating([part]).length)) ? 'transparent' : '#F4F3F0';
      else if (view.paint === 'fire') fill = fireColour(p.material, properties);
      else if (view.paint === 'plain') fill = full ? '#FFFFFF' : '#D9D6D0';
      else if (concrete) fill = /prefab/.test(p.material) ? '#A6A6A6' : /kanaalplaat|appartementenvloer|leidingplaatvloer/.test(p.material) ? '#BABABA' : '#CFCFCF';
      else if (style.solid) fill = '#1C1917';
      // Een paal in aanzicht is alleen een omtrek.
      else if (/_aanzicht$/.test(material?.pattern ?? '') && !(colour && material.category === 'stone')) fill = '#FFFFFF';
      // Wat er al staat is lichter dan wat nieuw is.
      if (old && full && ['hatch', 'plain'].includes(view.paint) && /^(rgb|#)/.test(fill)) fill = paler(fill);
      if (view.paint === 'temperature' && group === 'pile') fill = 'none';
      if (!full && (view.paint === 'hatch' || view.paint === 'air')) fill = '#F4F3F0';
      g.append(svg('path', { class: 'dt-area', d, fill, 'fill-rule': 'evenodd' }));
      // Zand, split en dekvloer hebben een arcering van losse tekens.
      const tiled = full && view.paint === 'hatch' && !concrete && !style.hatch && !style.solid && hatchOf(material, hatches);
      if (tiled) {
        serial += 1;
        const clip = `dt-hatch-${serial}`;
        const lines = marksOver(tiled, boxOf(p.loops), scale);
        g.append(svg('clipPath', { id: clip }, svg('path', { d, 'clip-rule': 'evenodd' })),
          svg('path', { class: `dt-hatching${lines[0]?.length === 1 ? ' dt-dots' : ''}`, 'clip-path': `url(#${clip})`, d: lines.map((l) => (l.length === 1 ? `M${l[0][0].toFixed(1)},${(-l[0][1]).toFixed(1)}h0.01` : `M${l.map(([a, b]) => `${a.toFixed(1)},${(-b).toFixed(1)}`).join('L')}`)).join('') }));
      }
      if (full && view.paint === 'hatch' && style.hatch && !crossed.length) {
        serial += 1;
        const clip = `dt-hatch-${serial}`;
        // Op een helling loopt de arcering met het onderdeel mee.
        const slant = part.component.rotation % 90 ? (part.component.rotation * Math.PI) / 180 : 0;
        const spin = ([a, b], angle) => (angle ? [a * Math.cos(angle) - b * Math.sin(angle), a * Math.sin(angle) + b * Math.cos(angle)] : [a, b]);
        const box = boxOf(slant ? p.loops.map((l) => l.map((q) => spin(q, -slant))) : p.loops);
        g.append(svg('clipPath', { id: clip }, svg('path', { d, 'clip-rule': 'evenodd' })),
          svg('path', { class: 'dt-hatching', 'clip-path': `url(#${clip})`, d: linesOver(familiesFor(style.hatch, box, scale), box).map((l) => l.map((q) => spin(q, slant))).map(([[a, b], [c, e]]) => `M${a.toFixed(1)},${(-b).toFixed(1)}L${c.toFixed(1)},${(-e).toFixed(1)}`).join('') }));
      }
    }
    // Metselwerk: elke steen apart, met de voegen ertussen.
    const joints = full && !structural && ['hatch', 'plain'].includes(view.paint) ? jointsOf(part, detail) : [];
    if (joints.length) g.append(svg('path', { class: 'dt-joint', d: joints.map(([a, b, c, e]) => `M${a.toFixed(1)},${(-b).toFixed(1)}H${c.toFixed(1)}V${(-e).toFixed(1)}H${a.toFixed(1)}Z`).join('') }));
    g.append(...crossed.map((l) => cutLine(l, detail)).filter(Boolean).map((l) => svg('polyline', { class: 'dt-cross', points: points(l) })));
    // Een paneel uit lamellen krijgt één dikke omtrek; de lijnen tussen de lamellen zijn dun.
    if (full && group === 'structure' && part.profiles.length > 1 && part.profiles.every((p) => p.loops.length === 1 && p.loops[0].length === 4 && p.loops[0].every(([x, y], i, l) => { const [u, v] = l[(i + 1) % 4]; return Math.abs(x - u) < 0.01 || Math.abs(y - v) < 0.01; }))) {
      g.classList.add('dt-lamellae');
      // Losse stenen in metselwerk hebben geen omtrek samen.
      const bricks = /\/(metselwerkvlak|buitenschil)\//.test(part.component.type);
      const { x0: a, y0: b, x1: c, y1: e } = boxOf(part.profiles.flatMap((p) => p.loops));
      if (!bricks) g.append(svg('rect', { class: 'dt-outline', x: a, y: -e, width: c - a, height: e - b }));
    }
    if (pick) g.addEventListener('click', () => pick(id));
    area.append(g);
    if (piece) {
      outlined.add(part);
      if (piece.parts.every((p) => outlined.has(p))) area.append(svg('path', { class: `dt-outline${full ? '' : ' dt-pale'}${old ? ' dt-old-line' : ''}`, d: pathOf(piece.loops) }));
    }
  }
  return [svg('defs', {}, svg('clipPath', { id: frame }, svg('rect', { x: x0, y: -y1, width: x1 - x0, height: y1 - y0 }))), area];
}

/** Het ronde einde en de gestippelde kop van een paal in aanzicht. */
const pileMarks = (breaks) => breaks.filter((b) => b.pile).flatMap((b) => [svg('polygon', { class: `dt-break${b.open ? '' : ' dt-filled'}`, points: points(b.lens) }), svg('polyline', { class: 'dt-break dt-dashed', points: points(b.head) })]);

/** Klein plaatje voor de tegels. */
function thumb(d, view, base) {
  const [x0, y0, x1, y1] = d.detail.frame;
  // De afbreeklijn steekt iets buiten het detail uit.
  const edge = 4 * d.detail.scale;
  const root = svg('svg', { viewBox: `${x0 - edge} ${-y1 - edge} ${x1 - x0 + 2 * edge} ${y1 - y0 + 2 * edge}`, class: `dt-drawing dt-${view.paint}`, 'aria-hidden': 'true' }, ...partsLayer(d, view, base, { small: true, colour: settings.colour }));
  const breaks = breakLines(d.detail, d.parts.filter((p) => shownAs(view, p) === 'full'), d.behind);
  root.append(...breaks.map((b) => svg('polygon', { class: 'dt-beyond', points: points(b.beyond) })), ...breaks.map((b) => svg('polyline', { class: 'dt-break', points: points(b.points) })), ...pileMarks(breaks));
  return root;
}

/** Groepen die als gekleurde lijn getekend worden. */
const LINED = new Set(['foil', 'seal']);
const points = (list) => list.map(([x, y]) => `${x.toFixed(1)},${(-y).toFixed(1)}`).join(' ');
/** Tekst op papier: `height` is de hoogte van een hoofdletter. */
const lettering = ({ text, at: [x, y], height, bold, align, muted, turned, kind, tone, heading }) => svg('text', { x, y: -y, ...(turned ? { transform: `rotate(-90 ${x} ${-y})` } : {}), 'font-size': height / 0.727, ...(bold ? { 'font-weight': 600 } : {}), ...(align ? { 'text-anchor': align } : {}), class: `${muted ? 'dt-caption' : 'dt-letter'}${kind ? ` dt-text-${kind}` : ''}${tone ? ` dt-on-${tone}` : ''}${heading ? ' dt-heading' : ''}` }, text);

/** De isolatie in een onderdeel dat zelf van een ander materiaal is, zoals de kern van een betonsandwich. */
const coreOf = (part, properties) => (/^isolatie/.test(part.values.material ?? '') ? null : properties.get(part.profiles.find((q) => /^isolatie/.test(q.material ?? ''))?.material) ?? null);

/** Tweede regel van een tekst: wat in dit aanzicht telt. */
function extraFor(part, view, properties) {
  const p = properties.get(part.values.material);
  const core = coreOf(part, properties);
  if (view.paint === 'temperature' && p) return [`λ = ${number(p.conductivity, 4)} W/(m·K)`, ...(core ? [t(`kern λ = ${number(core.conductivity, 4)} W/(m·K)`, `core λ = ${number(core.conductivity, 4)} W/(m·K)`)] : [])];
  if (view.paint === 'fire' && p?.reactionToFire) return [t(`Brandklasse ${p.reactionToFire}`, `Class ${p.reactionToFire}`), ...(core?.reactionToFire ? [t(`kern: brandklasse ${core.reactionToFire}`, `core: class ${core.reactionToFire}`)] : [])];
  return [];
}

/** Het hele blad: detail, afbreeklijnen, teksten bij de onderdelen, kader en titelblok. */
function sheetOf(d, view, base, { system, label, warm, pick, over, datum, level, size }) {
  const { parts } = d.drawn;
  const detail = { ...d.drawn.detail, datumAt: datum };
  const s = detail.scale;
  const block = wordsOf(detail, named(view.names), lang, system);
  if (view.id === 'constructief') block.discipline = [block.discipline[0], t('Constructie', 'Structure')];
  const paper = frameOf(detail, parts, block);
  const [fx0, fy0, fx1, fy1] = paper.frame;
  const margin = 3 * s;
  const root = svg('svg', { viewBox: [fx0 - margin, -fy1 - margin, fx1 - fx0 + 2 * margin, fy1 - fy0 + 2 * margin].join(' '), class: `dt-drawing dt-${view.paint}${view.style === 'structural' ? ' dt-structural' : ''}`, 'data-paper': `${paper.width}mm ${paper.height}mm`, role: 'group', 'aria-label': label });
  root.style.setProperty('--paper', `${s}px`);
  root.append(...partsLayer({ ...d, detail, parts }, view, base, { warm, pick, colour: settings.colour }));
  const seen = (p) => shownAs(view, p) !== null;
  const full = (p) => shownAs(view, p) === 'full';
  const behind = d.behind.filter((b) => seen(b));
  const breaks = breakLines(detail, parts.filter(seen), behind);
  for (const b of breaks) root.append(svg('polygon', { class: 'dt-beyond', points: points(b.beyond) }));
  for (const b of breaks) root.append(svg('polyline', { class: 'dt-break', points: points(b.points) }));
  root.append(...pileMarks(breaks));
  const measures = measuresOf(detail, parts, seen, lang, full);
  root.append(svg('g', { class: 'dt-measures' },
    ...measures.lines.map((l) => svg(l.closed ? 'polygon' : 'polyline', { class: `dt-${l.kind}${l.filled ? ' dt-filled' : ''}${l.ring ? ' dt-ring' : ''}${l.heavy ? ' dt-heavy' : ''}`, points: points(l.points) })),
    ...measures.texts.map(lettering)));
  root.append(...level(measures, levelsOf(detail, parts, lang)), ...size(measures));
  const words = textWords(lang, (part) => (view.style === 'structural' ? labelOf(part, d.nameOf(part.component.type), lang) : d.nameOf(part.component.type)), (part) => extraFor(part, view, base.properties));
  const { lists, notes: loose, legend: codes } = textsOf(detail, parts, { behind, shown: full, marked: seen, words, language: lang });
  const notes = svg('g', { class: 'dt-notes' });
  /** Een tekst die bij een onderdeel hoort: aanwijzen licht het op, aanklikken kiest het. */
  const linked = (type, component, ...children) => {
    const g = svg('g', { class: 'dt-note', 'data-note': type, role: 'button', tabindex: '0' }, ...children);
    g.addEventListener('click', () => pick(component));
    g.addEventListener('keydown', (event) => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); pick(component); } });
    for (const [name, value] of [['pointerenter', type], ['pointerleave', null]]) g.addEventListener(name, () => over(value));
    return g;
  };
  for (const l of lists) {
    const text = (value, at, more = {}) => lettering({ text: value, at, height: l.height, ...more });
    notes.append(...l.lines.map((line) => svg('polyline', { class: 'dt-leader', points: points(line) })),
      ...l.dots.map(([x, y]) => svg('circle', { class: 'dt-dot', cx: x, cy: -y, r: 0.6 * s })),
      text(l.title.text, l.title.at, { bold: true }));
    for (const r of l.rows) {
      const texts = [text(r.name, r.at), text(r.size, r.end, { align: 'end' })];
      if (r.component) notes.append(linked(r.type, r.component, ...texts)); else notes.append(...texts);
    }
    if (l.total) notes.append(svg('polyline', { class: 'dt-leader', points: points(l.total.rule) }), text(l.total.name, l.total.at), text(l.total.size, l.total.end, { align: 'end' }));
  }
  for (const n of loose) {
    const end = n.leader[2];
    const lines = n.lines.map((line, i) => lettering({ text: line, at: [n.at[0], n.at[1] + ((n.lines.length - 1) / 2 - i) * n.line - n.height / 2], height: n.height, align: n.side === 'left' ? 'end' : null }));
    // Bij een laag wapening wijst een kort lijntje elke staaf aan.
    const drawn = [svg('polyline', { class: 'dt-leader', points: points(n.leader) }), ...(n.legs ? n.legs.map((l) => svg('polyline', { class: 'dt-leader', points: points(l) })) : [svg('circle', { class: 'dt-dot', cx: end[0], cy: -end[1], r: 0.6 * s })]), ...lines];
    if (n.behind) notes.append(...drawn); else notes.append(linked(n.type, n.component, svg('polyline', { class: 'dt-leader-hit', points: points(n.leader) }), ...drawn));
  }
  // De codes van een constructietekening, met hun betekenis.
  for (const c of codes.filter((x) => x.sample)) notes.append(svg(c.sample === 'demolished' ? 'polyline' : 'rect', { class: `dt-sample dt-sample-${c.sample}`, ...(c.sample === 'demolished' ? { points: points([[c.at[0], c.at[1] + c.height / 2], [c.at[0] + 12 * s, c.at[1] + c.height / 2]]) } : { x: c.at[0], y: -c.at[1] - c.height, width: 12 * s, height: c.height }) }), lettering({ text: c.meaning, at: c.end, height: c.height }));
  for (const c of codes.filter((x) => !x.sample)) notes.append(lettering({ text: c.code, at: c.at, height: c.height, bold: true }), lettering({ text: c.meaning, at: c.end, height: c.height }));
  root.append(notes);
  root.append(titleBlock(paper), svg('rect', { class: 'dt-border', x: fx0, y: -fy1, width: fx1 - fx0, height: fy1 - fy0 }));
  root.append(...legend(d, view, warm, [fx0 + 5 * s, fy0 + 6 * s], s));
  return root;
}

/** Het titelblok in de huisstijl: het logo op zwart, het bladnummer op oranje en een schaalbalk. */
function titleBlock({ fills, lines, rules, texts, logo, bar }) {
  const area = ([x0, y0, x1, y1]) => ({ x: x0, y: -y1, width: x1 - x0, height: y1 - y0 });
  const [bx0, by0, bx1, by1] = bar.box;
  const step = (bx1 - bx0) / bar.parts;
  return svg('g', { class: 'dt-corner' },
    ...fills.map((f) => svg('rect', { class: `dt-fill-${f.tone}`, ...area(f.box), ...(f.round ? { rx: f.round } : {}) })),
    ...rules.map((line) => svg('polyline', { class: 'dt-rule', points: points(line) })),
    ...lines.map((line) => svg('polyline', { class: 'dt-block', points: points(line) })),
    svg('image', { href: '/shared/assets/logo/openaec-logo-liggend-donker.svg', 'aria-label': logo.name, ...area(logo.box) }),
    ...Array.from({ length: bar.parts }, (_, i) => svg('rect', { class: `dt-bar-part${i % 2 ? '' : ' dt-filled'}`, ...area([bx0 + i * step, by0, bx0 + (i + 1) * step, by1]) })),
    ...[...texts, bar.text].map(lettering));
}

/** Verklaring linksonder op het blad, voor warmte en brand. */
function legend({ detail }, view, warm, [x, y], s) {
  const say = (text, dx, dy) => lettering({ text, at: [x + dx * s, y + dy * s], height: 2.5 * s });
  if (view.paint === 'fire') {
    return FIRE.flatMap((f, i) => [svg('rect', { class: 'dt-block', x, y: -(y + (16 - i * 7) * s) - 4 * s, width: 8 * s, height: 4 * s, style: `fill:${f.colour}` }), say(f.text, 11, 16.7 - i * 7)]);
  }
  if (view.paint !== 'temperature' || !warm) return [];
  serial += 1;
  const { psi } = warm;
  return [
    svg('defs', {}, svg('linearGradient', { id: `dt-ramp-${serial}` }, ...RAMP.map((c, i) => svg('stop', { offset: i / (RAMP.length - 1), 'stop-color': `rgb(${c.join(',')})` })))),
    svg('rect', { class: 'dt-block', x, y: -(y + 4 * s), width: 70 * s, height: 4 * s, style: `fill:url(#dt-ramp-${serial})` }),
    say(`${detail.heat.outside} °C`, 0, 6.5), lettering({ text: `${detail.heat.inside} °C`, at: [x + 70 * s, y + 6.5 * s], height: 2.5 * s, align: 'end' }),
    say([t(`Psi volgens NTA 8800: ${number(warm.nta.psi, 3, 3)} W/(m·K)`, `Psi by NTA 8800: ${number(warm.nta.psi, 3, 3)} W/(m·K)`), detail.heat.alone || psi.outer === null ? null : t(`buitenmaten: ${number(psi.outer, 3, 3)} W/(m·K)`, `outer sizes: ${number(psi.outer, 3, 3)} W/(m·K)`)].filter(Boolean).join('; '), 0, 14),
  ];
}

/**
 * De balken die in de tekening alleen als aanzichtslijn achter de doorsnede staan. In 3D horen ze
 * er echt te zijn, anders zweeft de vloer: om de 600 mm een balk, de eerste vlak achter de doorsnede.
 */
function joistsOf(d) {
  if (d.detail.plane === 'horizontal') return [];
  // Van een doorgesneden stalen kolom staan de flenzen aan weerszijden van het lijf.
  const flanges = d.behind.filter((b) => b.component.type.endsWith('/staalprofiel/types/hea300') && b.component.along === 'y').flatMap((b) => {
    const { x0, y0, x1, y1 } = boxOf([b.loop]);
    return [-145, 131].map((at, i) => ({ kind: 'extrusion', id: `${b.component.id}-flens-${i + 1}`, part: b.component.id, material: b.material, x0: DEPTH - 285 + at, length: 14, outline: [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], holes: [] }));
  });
  // De zijkant van een balkkas: het metselwerk aan weerszijden van de balk.
  const pockets = d.behind.filter((b) => b.component.type.endsWith('/wandvlak/types/metselwerk')).flatMap((b) => {
    const { x0, y0, x1, y1 } = boxOf([b.loop]);
    return [[0, DEPTH - 405], [DEPTH - 165, DEPTH]].map(([from, to], i) => ({ kind: 'extrusion', id: `${b.component.id}-kas-${i + 1}`, part: b.component.id, material: b.material, x0: from, length: to - from, outline: [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], holes: [] }));
  });
  return [...flanges, ...pockets, ...d.behind.filter((b) => b.component.type.includes('/houten-deel/') && b.component.along === 'x' && !b.component.rotation).flatMap((b) => {
    const wide = Number(b.component.type.split('/').at(-1).split('x')[0]);
    const [xs, ys] = [0, 1].map((k) => b.loop.map((q) => q[k]));
    const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
    return [DEPTH - 220, DEPTH - 820].map((at, i) => ({ kind: 'extrusion', id: `${b.component.id}-balk-${i + 1}`, part: b.component.id, material: b.material, x0: at, length: wide, outline: [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], holes: [] }));
  })];
}

/** Het detail als 3D-model. Kleuren volgen het aanzicht; wat het aanzicht verbergt blijft weg. */
function model(d, view, { materials, properties }, { chosen, opened }) {
  const looks = new Map();
  const old = {};
  const partOf = new Map([...d.parts, ...d.behind].map((p) => [p.component.id, p]));
  const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
  const solids = [...solidsOf(d.detail, d.parts, { opened }), ...joistsOf(d)].flatMap((solid) => {
    const { component } = partOf.get(solid.part);
    const { group } = component;
    const how = shownAs(view, { component });
    if (!how) return [];
    const full = how === 'full';
    const own = materials.get(solid.material);
    const metal = Math.max(...(own?.colour ?? [1])) === 0;
    let colour = metal ? (/staal|metaal/.test(solid.material) ? [0.55, 0.57, 0.62] : [0.3, 0.3, 0.33]) : own?.colour ?? [0.78, 0.77, 0.75];
    if (view.paint === 'fire') colour = rgb(fireColour(solid.material, properties));
    if (component.state === 'existing' && view.paint !== 'fire') { const grey = (colour[0] + colour[1] + colour[2]) / 3; colour = colour.map((c) => 0.25 * c + 0.45 * grey + 0.24); }
    if (!full) colour = [0.86, 0.85, 0.82];
    if (solid.part === chosen) colour = [0.85, 0.47, 0.02];
    // Een schroef of isolatie in een onderdeel dat naar beton heet, is zelf geen beton: dan staat het materiaal voorop.
    // Aan de naam herkent de tekenaar het materiaal en geeft het de volle kleur; wat er al staat blijft daarom naamloos.
    const key = component.state === 'existing' ? `bestaand/${old[`${solid.part}/${solid.material}`] ??= Object.keys(old).length}` : /^beton/.test(solid.part) && !/^beton/.test(solid.material) ? `${solid.material}/${solid.part}` : `${solid.part}/${solid.material}`;
    looks.set(key, { colour, opacity: group === 'glass' ? 0.5 : full || view.paint === 'temperature' ? 1 : 0.35 });
    return [{ ...solid, material: key }];
  });
  return [solids, looks];
}

const libraryUrl = (part) => `/library/#/${part.family.identity.id}/${part.type.id}`;
const materialName = (id, materials) => { const m = materials.get(id); const n = m?.names; return Array.isArray(n) ? named(n) : n?.[lang] ?? id; };

async function overview(current) {
  // Het gebouw en de lijst staan er meteen; de tekeningen komen erbij zodra ze geladen zijn.
  const all = [...((await load('nl/index.json')).details ?? [])];
  if (!current()) return;
  const order = Object.keys(SUBJECTS);
  all.sort((a, b) => a.number.localeCompare(b.number, 'nl', { numeric: true }));
  const housing = () => settings.building in FAMILIES;
  const system = () => systemIn(settings.building);
  /** De details van het gekozen gebouw, in het gekozen systeem. */
  const shown = () => all.filter((item) => lentTo(item) || (settings.building === 'villa' ? buildingOf(item) === 'rijwoningen' && placesIn('villa').includes(item.place) : buildingOf(item) === settings.building) && (!housing() || (fits(item, system()) && suits(item)))).sort((a, b) => (housing() ? 0 : order.indexOf(a.subject) - order.indexOf(b.subject)));
  const linkOf = (item) => (housing() ? linkTo(item, lentTo(item) ?? system()) : `#/${item.id}`);
  const tiles = el('ul', { class: 'dt-tiles' });
  const count = el('p', { class: 'dt-count' });
  let round = 0;
  const picture = async () => {
    round += 1;
    const [mine, list] = [round, shown()];
    const thumbs = tiles.querySelectorAll('.dt-thumb');
    const base = await shared;
    for (const [i, item] of list.entries()) {
      const own = await open(item);
      const d = chosen(own, housing() ? { ...fixedBy(item, lentTo(item) ?? system()), ...villaOf(own.detail) } : {});
      if (!current() || mine !== round) return;
      thumbs[i].replaceChildren(thumb(d, base.views[0], base));
    }
  };
  const fill = () => {
    const list = shown();
    tiles.replaceChildren(...list.map((item) => el('li', {}, el('a', { class: 'dt-tile', href: linkOf(item) },
      el('span', { class: 'dt-stamped' }, DRAFT(), el('span', { class: 'dt-thumb' })),
      el('span', { class: 'dt-subject' }, el('b', { class: 'dt-number' }, item.number), ` ${SUBJECTS[item.subject]}`),
      el('strong', {}, item.names[lang]),
      el('span', {}, item.descriptions[lang])))));
    const where = housing() ? (settings.building === 'verbouw' ? t(` bij een ${systemNameOf(system(), 'nl')}`, ` for ${systemNameOf(system(), 'en')}`) : settings.building === 'restauratie' ? t(' voor oude gebouwen', ' for old buildings') : settings.building === 'ziekenhuis' ? t(' voor binnenwanden, deuren en puien in ziekenhuizen', ' for inner walls, doors and screens in hospitals') : ` in ${nameOfSystem(system())}`) : '';
    if (!list.length) { count.replaceChildren(t('Voor deze hal zijn nog geen details getekend. De nummers wijzen aan welke er komen.', 'No details have been drawn for this hall yet. The numbers show which ones are to come.')); return; }
    count.replaceChildren(t(`${list.length} details${where}. Elk detail is opgebouwd uit onderdelen van de `, `${list.length} details${where}. Every detail is put together from components of the `), el('a', { href: '/library/' }, t('bibliotheek met bouwonderdelen', 'library of building components')), '.');
    // Een tekening die niet laadt laat alleen haar eigen vak leeg.
    picture().catch((error) => console.error(error));
  };
  const stage = el('div', { class: 'dt-stage' });
  /** Het detail op een plek in het gebouw. Zonder adres is het voor dit systeem nog niet getekend. */
  const find = (key) => {
    const item = shown().find((d) => (d.place ?? d.id) === key);
    if (item) return { number: item.number, name: item.names[lang], href: linkOf(item) };
    // De twee appartementengebouwen hebben elk hun eigen plekken.
    if (settings.building === 'appartementen') return null;
    // Een betonnen hal staat stijf door zijn ingeklemde kolommen, zonder windverband.
    if (key === 'windverband' && system() === 'beton') return null;
    // Sommige plekken bestaan maar bij één dak of gevel, of alleen met een kraanbaan.
    const only = HALL_PLACES[key]?.[3] ?? {};
    if (Object.keys(only).some((k) => only[k] !== (k === 'facade' ? (system() === 'beton' ? 'beton' : facadeAt(key, settings.hall.facade)) : settings.hall[k]))) return null;
    const other = all.find((d) => d.place === key && suits(d));
    if (other) return { number: other.number, name: other.names[lang] };
    const hall = HALL_PLACES[key];
    return hall ? { number: hall[0], name: t(hall[1], hall[2]) } : null;
  };
  const KINDS = [['rijwoningen', t('Seriematige woningbouw', 'Serial housing')], ['villa', t('Villabouw', 'Detached houses')], ['verbouw', t('Verbouw', 'Renovation')], ['restauratie', t('Restauratie', 'Restoration')], ['appartementen', t('Appartementen', 'Apartments')], ['hal', t('Hallenbouw', 'Halls')], ['ziekenhuis', t('Utiliteitsbouw: ziekenhuizen', 'Non-residential: hospitals')]];
  let made = null;
  const boxed = boxButtons(EN, () => made);
  const todo = el('details', { class: 'dt-todo' });
  const choose = () => {
    for (const b of kinds.children) b.setAttribute('aria-pressed', String(b.dataset.kind === settings.building));
    const name = KINDS.find(([id]) => id === settings.building)[1];
    made = building(stage, settings.building, t(`${name}, opengesneden. Draai met de pijltoetsen, zoom met + en −.`, `${name}, cut open. Turn with the arrow keys, zoom with + and −.`), find, system(), { gable: settings.gable, ...settings.hall, english: EN });
    boxed.sync();
    systems.replaceChildren(...(housing() && FAMILIES[settings.building].systems.length > 1 ? [picker()] : []), ...parts());
    more.hidden = settings.building !== 'restauratie';
    gabled.hidden = !['rijwoningen', 'villa', 'hal'].includes(settings.building);
    fill();
    list();
    if (!made) stage.replaceChildren(el('p', {}, t('Deze browser kan het 3D-model niet tonen. Kies een detail in de lijst.', 'This browser cannot show the 3D model. Choose a detail in the list.')));
  };
  /** Waar de restauratiedetails op steunen, met de artikelen erover. */
  const wiki = lang === 'en' ? '/en/wiki' : '/wiki';
  const more = el('p', { class: 'dt-small' }, t('Licht is het oude werk, kleur is wat is hersteld. De oplossingen volgen de uitvoeringsrichtlijnen van ', 'Light is the old work, colour is what has been repaired. The solutions follow the guidelines of '), el('a', { href: 'https://stichtingerm.nl/kennis-richtlijnen' }, 'Stichting ERM'), t('; de tekeningen zijn van onszelf. Lees ook ', '; the drawings are our own. See also '), el('a', { href: `${wiki}/restauratie/` }, t('Restauratie', 'Restoration')), t(' en ', ' and '), el('a', { href: `${wiki}/dordtse-gevels/` }, t('Dordtse gevels', 'Dordrecht facades')), t(' in de wiki.', ' in the wiki.'));
  /** Welke nummers nog getekend moeten worden. */
  const list = () => {
    const places = placesIn(settings.building).map(find).filter(Boolean);
    const planned = places.filter((p) => !p.href).sort((a, b) => a.number.localeCompare(b.number, 'nl', { numeric: true }));
    const drawn = places.length - planned.length;
    todo.replaceChildren(...(planned.length ? [el('summary', {}, t(`${drawn} van de ${drawn + planned.length} details zijn getekend; de lichte nummers volgen nog.`, `${drawn} of ${drawn + planned.length} details have been drawn; the light numbers are still to come.`)), el('ul', {}, planned.map((p) => el('li', {}, el('b', {}, p.number), ` ${p.name}`)))] : []));
    todo.hidden = !planned.length;
  };
  const gabled = tick('gable', t('Kopgevel', 'End gable'), () => made?.change({ gable: settings.gable }));
  const marked = tick('pins', t('Nummers', 'Numbers'), () => stage.classList.toggle('dt-bare', !settings.pins));
  stage.classList.toggle('dt-bare', !settings.pins);
  /** Een ander systeem: het gebouw, de nummers en alle details gaan mee; de kijkhoek blijft. */
  const systems = el('div', { class: 'dt-choices' });
  const picker = () => systemPicker(settings.building, (next) => {
    settings.systems[settings.building] = next;
    systems.replaceChildren(picker(), ...parts());
    systems.querySelector(`[data-system="${next}"]`)?.focus({ preventScroll: true });
    made?.change({ system: next });
    fill();
    list();
  });
  /** Het dak, de gevel en de kraanbaan van de hal. */
  const parts = () => (settings.building !== 'hal' ? [] : hallPickers((key, next) => {
    settings.hall[key] = next;
    systems.replaceChildren(picker(), ...parts());
    systems.querySelector(`[data-choice="${key}"][data-system="${next}"]`)?.focus({ preventScroll: true });
    made?.change(settings.hall);
    fill();
    list();
  }, (key) => key !== 'facade' || system() !== 'beton'));
  const kinds = el('div', { class: 'dt-kinds', role: 'group', 'aria-label': t('Gebouw', 'Building') }, KINDS.map(([id, name]) => el('button', { type: 'button', 'data-kind': id, onclick: () => { settings.building = id; choose(); } }, name)));
  app.replaceChildren(
    el('section', { class: 'dt-building' }, el('h2', {}, t('Waar zit welk detail?', 'Where does each detail belong?')),
      kinds, systems,
      el('div', { class: 'dt-bar' }, el('button', { type: 'button', onclick: () => made?.home() }, t('Beginstand', 'Reset view')), ...boxed.nodes, marked, gabled),
      stage, todo, more, el('p', { class: 'dt-small' }, t('Sleep om te draaien of klik een kant van de kubus aan, zoom met Ctrl en het scrollwiel, en klik op een nummer om het detail te openen. Met de sectionbox snijd je het gebouw door: sleep de oranje pijlen. Het gebouw is een schema; de maten kloppen niet.', 'Drag to turn or click a side of the cube, zoom with Ctrl and the scroll wheel, and click a number to open the detail. The section box cuts the building open: drag the orange arrows. The building is a diagram; its sizes are not real.')),
      el('p', {}, el('a', { href: '/library/generator/' }, t('Kies een baksteen met een verband, of een dakpan, en zie de maten en de speling', 'Choose a brick and a bond, or a roof tile, and see the sizes and the play')))),
    el('div', { class: 'dt-bar' }, tick('colour', t('Kleur', 'Colour'), picture)),
    count,
    tiles,
  );
  choose();
  document.title = t('Bouwkundige details | OpenAEC Academy', 'Building details | OpenAEC Academy');
}

/** Een vinkje dat een keuze voor alle details aan of uit zet. */
function tick(key, text, then) {
  const box = el('input', { type: 'checkbox', onchange: () => { settings[key] = box.checked; then(); } });
  box.checked = settings[key];
  return el('label', { class: 'dt-tick' }, box, text);
}

const row = (name, value) => el('tr', {}, el('th', { scope: 'row' }, name), el('td', {}, value));

/** Bij een vloer met ribben of liggers zegt één lijn niets over de Rc: dan geldt de waarde van het vloertype. */
const declared = (layers) => { const m = layers.map((l) => /\/grondvloerisolatie\/types\/[a-z]+(\d)(\d)-/.exec(l.part?.component.type ?? '')).find(Boolean); return m ? Number(`${m[1]}.${m[2]}`) : null; };
/** Het beton van zo'n vloer weegt gemiddeld over de breedte iets anders dan op de lijn, in kg/m². Uitgerekend uit de doorsnede, met 2400 kg/m³. */
function averaged(made) {
  const id = (r) => r.part?.component.type.split('/types/').map((x) => x.split('/').pop()).join('/') ?? '';
  const beams = made.rows.some((r) => id(r) === 'grondvloer/combi-kop');
  const mass = (r) => (id(r).startsWith('grondvloer/rib') ? 191 : id(r) === 'grondvloer/combi-kop' ? 49 : id(r) === 'grondvloerdruklaag/combi-zij' ? 201 : beams && id(r) === 'betonlaag/druklaag-50' ? 152 : r.mass);
  const rows = made.rows.map((r) => ({ ...r, mass: mass(r) }));
  return { ...made, rows, mass: rows.reduce((sum, r) => sum + r.mass, 0) };
}

function buildUpCards(d, { properties, materials }) {
  const counted = insulating(d.parts);
  return d.detail.buildUps.map((b) => {
    const layers = buildUp(d.detail, d.parts, b.id);
    const own = declared(layers);
    const heat = own ? null : heatOfBuildUp(b.use, buildUp(d.detail, counted, b.id), d.parts, properties);
    const resistance = (l) => { const r = heat?.rows.find((x) => (l.part ? x.part === l.part && x.material === l.material : !x.part && Math.abs(x.thickness - l.thickness) < 0.5)); return r ? number(r.resistance, 2, 2) : '–'; };
    const inner = b.use.startsWith('inner');
    const cells = (tag, ...texts) => el('tr', {}, texts.map((x, i) => el(i ? 'td' : tag, i ? {} : { scope: 'row' }, x)));
    return el('section', { class: 'dt-card' }, el('h3', {}, named(b.names)),
      el('table', { class: 'dt-layers' },
        el('thead', {}, el('tr', {}, [t('Laag', 'Layer'), 'mm', 'R'].map((x) => el('th', { scope: 'col' }, x)))),
        el('tbody', {}, layers.map((l) => cells('th', l.part ? el('a', { href: libraryUrl(l.part) }, layers.filter((o) => o.part === l.part).length > 1 ? `${bareName(d.nameOf(l.part.component.type))}: ${materialName(l.material, materials)}` : bareName(d.nameOf(l.part.component.type))) : t('Luchtspouw', 'Cavity'), number(l.thickness, 1), resistance(l))),
          foilsAlong(d.parts, b.from, b.to).map((f) => cells('th', el('a', { href: libraryUrl(f.part) }, bareName(d.nameOf(f.part.component.type))), number(f.thickness, 1), '–')),
          cells('th', t('Totaal', 'Total'), number(layers.reduce((s, l) => s + l.thickness, 0), 1), ''),
          own ? el('tr', { class: 'dt-rc' }, el('th', { scope: 'row', colspan: '2' }, t('Rc van het vloertype', 'Rc of the floor type')), el('td', {}, el('strong', {}, number(own, 1, 1)))) : null,
          heat ? el('tr', { class: 'dt-rc' }, el('th', { scope: 'row', colspan: '2' }, inner ? t('Warmteweerstand Rc', 'Thermal resistance Rc') : heat.share ? t('Rc met stijlen', 'Rc with studs') : 'Rc'), el('td', {}, el('strong', {}, number(heat.rc, 2, 2)))) : null)),
      own ? el('p', { class: 'dt-small' }, t('In m²K/W, voor de vloer zonder afwerkvloer. De isolatie ligt hier tussen ribben of liggers, dus de lagen op één lijn zijn niet bij elkaar op te tellen.', 'In m²K/W, for the floor without its screed. The insulation lies between ribs or beams here, so the layers on one line cannot be added up.')) : null,
      heat ? el('p', { class: 'dt-small' }, rcText(heat, inner, layers.length > heat.rows.length)) : null,
      el('p', { class: 'dt-small' }, { verdiepingsvloer: t('Van boven naar onder.', 'From top to bottom.'), 'woningscheidende-wand': t('Van woning naar woning.', 'From dwelling to dwelling.'), galerijvloer: t('Van boven naar onder.', 'From top to bottom.'), trappenhuiswand: t('Van woning naar trappenhuis.', 'From dwelling to stairwell.'), voorzetwand: d.detail.number.startsWith('Z-') ? t('Van de gang naar de betonwand.', 'From the corridor to the concrete wall.') : t('Van woning naar betonwand.', 'From dwelling to concrete wall.'), binnenwand: t('Van de ene ruimte naar de andere.', 'From one room to the other.'), 'dubbele-wand': t('Van de ene ruimte naar de andere.', 'From one room to the other.') }[b.id] ?? t('Van binnen naar buiten.', 'From inside to outside.')));
  });
}
/** Wat bij de Rc hoort: de eenheid, de eis en waar mee gerekend is. */
function rcText({ rc, asked, share, plain }, inner, outside) {
  return [
    t('R en Rc in m²K/W.', 'R and Rc in m²K/W.'),
    asked ? (Number(rc.toFixed(2)) >= asked ? t(`Voldoet aan de eis voor nieuwbouw in het Bbl: ${number(asked, 1)}.`, `Meets the Dutch requirement for new buildings: ${number(asked, 1)}.`) : t(`Haalt de eis voor nieuwbouw in het Bbl niet: ${number(asked, 1)}.`, `Falls short of the Dutch requirement for new buildings: ${number(asked, 1)}.`)) : null,
    outside ? t('Lagen met een streepje liggen buiten de isolatie en tellen niet mee.', 'Layers with a dash lie outside the insulation and do not count.') : null,
    share ? t(`Gerekend met stijlen van 38 mm hart op hart 600 mm; zonder stijlen is het ${number(plain, 2, 2)}.`, `Worked out with 38 mm studs at 600 mm centres; without studs it is ${number(plain, 2, 2)}.`) : null,
  ].filter(Boolean).join(' ');
}
/** U-waarden van glas en kozijn, de afdichting en een schatting van het luchtlek. */
function windowCards(d, { properties, windows }) {
  const w = d.detail.window;
  if (!w) return [];
  d.frames ??= framesOf(d.detail, d.families, properties);
  // Driedubbel glas heeft een eigen U-waarde.
  const triple = d.parts.some((p) => p.component.type.endsWith('/drievoudig-36'));
  const glass = windows.get(`glazing/${(triple && w.glazings?.[1]) || w.glazing}`);
  const spacer = windows.get(`spacer/${w.spacer}`);
  const joints = w.joints.map((id) => windows.get(`joint/${id}`));
  const U = 'W/(m²·K)';
  const size = `${number(w.width / 1000, 2, 2)} × ${number(w.height / 1000, 2, 2)} m`;
  const place = (f) => { const [a, b] = [d.parts.find((p) => p.component.id === f.pane), d.parts.find((p) => p.component.id === f.parts[0])].map((p) => boxOf(p.profiles.flatMap((q) => q.loops))); return d.detail.plane === 'horizontal' ? t('stijl', 'jamb') : a.y0 > b.y0 ? t('onderdorpel', 'sill') : t('bovendorpel', 'head'); };
  const cards = d.frames.map((f) => {
    const { Uw } = uwOf({ width: w.width, height: w.height, frame: f.width, Ug: glass.U, Uf: f.Uf, psi: spacer.psi });
    return el('section', { class: 'dt-card' }, el('h3', {}, t(`Kozijn, ${place(f)}`, `Window, ${place(f)}`)),
      el('table', {}, el('tbody', {},
        row(t('U-glas', 'U of the glass'), `${number(glass.U, 1, 1)} ${U}`), row(t('U-kozijn', 'U of the frame'), `${number(f.Uf, 2, 2)} ${U}`),
        row(t('Rand van het glas', 'Edge of the glass'), `${number(spacer.psi, 2, 2)} W/(m·K)`), row(t('U-raam', 'U of the window'), el('strong', {}, `${number(Uw, 2, 2)} ${U}`)))),
      el('p', { class: 'dt-small' }, t(`${named(glass.names)}, ${named(spacer.names).toLowerCase()}. U-kozijn is uitgerekend uit deze doorsnede (${number(f.width)} mm in zicht), volgens de methode van NEN-EN-ISO 10077-2. U-raam geldt voor een vast raam van ${size} met dit profiel rondom.`, `${named(glass.names)}, ${named(spacer.names).toLowerCase()}. The U value of the frame is worked out from this section (${number(f.width)} mm in view), by the method of ISO 10077-2. The U value of the window is for a fixed window of ${size} with this profile all round.`)));
  });
  const around = (2 * (w.width + w.height)) / 1000;
  const leak = joints.reduce((sum, j) => sum + leakOf(j.leak, around), 0);
  return [...cards, el('section', { class: 'dt-card' }, el('h3', {}, t('Afdichting en luchtdichtheid', 'Sealing and air tightness')),
    el('dl', { class: 'dt-joints' }, joints.flatMap((j) => [el('dt', {}, named(j.names)), el('dd', {}, named(j.descriptions))])),
    el('table', {}, el('tbody', {}, row(t('Luchtlek van het raam bij 10 Pa', 'Leak of the window at 10 Pa'), t(`ca. ${number(leak, 1, 1)} dm³/s`, `about ${number(leak, 1, 1)} dm³/s`)))),
    el('p', { class: 'dt-small' }, t(`Een inschatting voor een vast raam van ${size}, met ${number(joints[0].leak.rate, 1)} m³ lucht per uur door elke meter naad. Dat is een aanname voor zorgvuldig werk, geen normwaarde. De afdichting staat nog niet in de tekening.`, `An estimate for a fixed window of ${size}, with ${number(joints[0].leak.rate, 1)} m³ of air per hour through each metre of joint. That is an assumption for careful work, not a value from a standard. The sealing is not in the drawing yet.`)),
    el('p', { class: 'dt-small' }, el('a', { href: '/library/values/#kozijnen' }, t('Alle waarden van glas, kozijn en voegen', 'All values of glass, frames and joints'))))];
}

const BEARING = new Set(['structure', 'timber']);
/** Wat elke vloer en wand weegt: het dragende deel en het geheel. */
function weightCard(d, { properties }) {
  if (!d.detail.buildUps.length) return null;
  const rows = d.detail.buildUps.map((b) => {
    const layers = buildUp(d.detail, d.parts, b.id);
    const made = averaged(weightOf(layers, properties, studsOf(layers, d.parts, properties)));
    const studs = weightOf(layers.filter((l) => l.part?.component.group === 'insulation'), properties, studsOf(layers, d.parts, properties)).mass - weightOf(layers.filter((l) => l.part?.component.group === 'insulation'), properties).mass;
    return { b, ...made, bearing: made.rows.reduce((sum, r) => sum + (BEARING.has(r.part?.component.group) ? r.mass : 0), 0) + Math.max(0, studs) };
  });
  const head = (...texts) => el('thead', {}, el('tr', {}, texts.map((x) => el('th', { scope: 'col' }, x))));
  const line = (name, a, b) => el('tr', {}, el('th', { scope: 'row' }, name), el('td', {}, a), el('td', {}, b));
  return el('section', { class: 'dt-card' }, el('h3', {}, t('Gewicht per bouwdeel', 'Weight of each part')),
    el('table', { class: 'dt-layers' }, head('kg/m²', t('dragend', 'bearing'), t('totaal', 'total')),
      el('tbody', {}, rows.map((r) => line(named(r.b.names), number(r.bearing, 0), el('strong', {}, number(r.mass, 0)))))),
    rows.map((r) => el('details', { class: 'dt-more' }, el('summary', {}, t(`${named(r.b.names)} per laag, samen ${number((r.mass * 9.81) / 1000, 2, 2)} kN/m²`, `${named(r.b.names)} by layer, ${number((r.mass * 9.81) / 1000, 2, 2)} kN/m² in all`)),
      el('table', { class: 'dt-layers' }, head(t('Laag', 'Layer'), 'mm', 'kg/m²'), el('tbody', {}, r.rows.filter((l) => l.part).map((l) => line(bareName(d.nameOf(l.part.component.type)), number(l.thickness, 1), number(l.mass, 1))))))),
    el('p', { class: 'dt-small' }, t('Gemiddeld eigen gewicht, met stijlen hart op hart 600 mm. Gevelregels, folies en schroeven tellen niet mee. Neem voor een constructieberekening de waarden van de norm of het product.', 'Mean self-weight, with studs at 600 mm centres. Cladding rails, foils and screws are left out. For a structural calculation, use the values of the standard or the product.')));
}

/** Wat een voorziening doet, naar haar soort in de bibliotheek. */
const AIR = {
  dampremmend: t('De luchtdichte laag, aan de warme kant. Houdt ook vocht uit de woning tegen.', 'The airtight layer, on the warm side. It also keeps moisture from the dwelling out of the wall.'),
  dampopen: t('De winddichte en waterkerende laag, aan de buitenkant. Vocht uit de wand kan er wel door.', 'The windproof and water-shedding layer, on the outside. Moisture from the wall can pass through it.'),
  tape: t('Sluit de folie en de naden luchtdicht aan op het CLT, het beton of het kozijn.', 'Seals the foil and the joints to the CLT, the concrete or the window.'),
  'geluidsband-5': t('Ontkoppelt de aansluiting en drukt de naad dicht. Reken hem niet als enige luchtdichting.', 'Decouples the connection and closes the joint. Do not count on it as the only air seal.'),
  'epdm-2': t('Houdt water tegen en sluit de naad aan de buitenkant.', 'Keeps water out and closes the joint on the outside.'),
  'bitumen-5': t('Dakbedekking: houdt water en wind tegen.', 'Roofing: keeps out water and wind.'),
};
function airCard(d, view, materials, pick) {
  const kinds = [...new Map(d.parts.filter((p) => shownAs(view, p) === 'full').map((p) => [p.component.type, p])).values()];
  const inner = kinds.some((p) => p.type.id === 'dampremmend');
  return el('section', { class: 'dt-card' }, el('h3', {}, t('Voorzieningen voor luchtdichtheid', 'Provisions for air tightness')),
    el('ul', { class: 'dt-air' }, kinds.map((p) => el('li', {},
      el('i', { style: `background:${tint(materials.get(p.values.material)?.colour ?? [0, 0, 0], 1)}` }),
      el('div', {}, el('button', { type: 'button', 'data-part': p.component.id, 'data-type': p.component.type, 'aria-pressed': 'false', onclick: () => pick(p.component.id) }, bareName(d.nameOf(p.component.type))), el('p', {}, AIR[p.type.id] ?? ''))))),
    inner ? null : el('p', { class: 'dt-small' }, t('Hier is geen folie aan de binnenkant getekend. Het CLT of het beton is dan de luchtdichte laag en de naden worden getapet. Of het CLT zelf dicht genoeg is, hangt af van het product.', 'No foil is drawn on the inside here. The CLT or the concrete is then the airtight layer and its joints are taped. Whether the CLT itself is tight enough depends on the product.')),
    el('p', { class: 'dt-small' }, t('De luchtdichte laag moet rondom doorlopen. Kijk dus vooral naar de overgangen tussen wand, vloer en kozijn.', 'The airtight layer has to be continuous. So look above all at the transitions between wall, floor and window.')));
}

/** De grenzen van een vrije maat in woorden: "30 tot 80 of 110 tot 125 mm". */
const limitsOf = (p, now) => `${rangesOf(p, now).map(({ min, max }) => (min === max ? number(min) : t(`${number(min)} tot ${number(max)}`, `${number(min)} to ${number(max)}`))).join(t(' of ', ' or '))} mm`;
/** Een getal zoals de lezer het typt, met een komma of een punt; NaN als het geen getal is. */
const typed = (input) => (input.value.trim() === '' ? NaN : Number(input.value.trim().replace('−', '-').replace(',', '.')));
/** Een maat die vrij in te vullen is, met de gangbare maten als voorstel. */
function numberField(p, id, now, change) {
  const input = el('input', { id, type: 'number', list: `${id}-lijst`, step: 'any', value: now[p.name], 'aria-describedby': `${id}-uitleg`, onchange: () => change(p.name, typed(input)) });
  return el('div', { class: 'dt-size dt-free' }, el('label', { for: id }, named(p.names), el('span', { class: 'dt-small', id: `${id}-uitleg` }, limitsOf(p, now))), el('span', {}, input, ' mm'),
    el('datalist', { id: `${id}-lijst` }, offered(p, now).map((c) => el('option', { value: c.value }))));
}

/** De keuzes van dit detail: onderdelen aan of uit, en maten. */
function optionsCard(d, item, system, values, change, start = {}) {
  // Wat het systeem vastlegt is geen optie meer, en wat bij een ander systeem hoort ook niet.
  const [fixed, others] = [fixedBy(item, system), (item.systems ?? []).filter((s) => s.system !== system).map((s) => fixedBy(item, s.system))];
  const free = (p, now) => offered(p, now).filter((c) => !others.some((o) => o[p.name] === c.value));
  const parameters = (d.detail.parameters ?? []).filter((p) => !(p.name in fixed));
  if (!parameters.length) return null;
  const now = settled(d.detail, { ...fixed, ...start, ...values });
  const flag = (p) => p.choices.length === 2 && p.choices.every((c) => c.value === 0 || c.value === 1) && p.choices.some((c) => c.names[0].text === 'aan');
  const sizes = parameters.filter((p) => !flag(p) && (!['paaltype', 'paalmaat'].includes(p.name) || now.fundering === 1) && (p.range ? rangesOf(p, now) : free(p, now).slice(1)).length > 0);
  return el('section', { class: 'dt-card dt-options' }, el('h3', {}, t('Opties', 'Options')),
    sizes.map((p) => { const id = `dt-optie-${p.name}`; if (p.range) return numberField(p, id, now, change); const select = el('select', { id, onchange: () => change(p.name, Number(select.value)) }, free(p, now).map((c) => el('option', { value: c.value, selected: c.value === now[p.name] ? '' : null }, named(c.names)))); return el('div', { class: 'dt-size' }, el('label', { for: id }, named(p.names)), select); }),
    el('div', { class: 'dt-ticks' }, parameters.filter(flag).map((p) => { const box = el('input', { type: 'checkbox', id: `dt-optie-${p.name}`, onchange: () => change(p.name, box.checked ? 1 : 0) }); box.checked = now[p.name] === 1; return el('label', { class: 'dt-tick' }, box, named(p.names)); })),
    Object.keys(values).length ? el('button', { type: 'button', class: 'dt-reset', onclick: () => change(null) }, t('Terug naar het detail uit de bibliotheek', 'Back to the detail in the library')) : null);
}

/** Het detail als bestand, met de keuzes van de lezer als uitgangspunt. */
function documentWith(d) {
  const copy = structuredClone(d.source);
  const now = settled(d.detail.source ?? d.detail, d.values ?? {});
  for (const node of copy.data) for (const p of node.attributes?.['openaec::detail']?.parameters ?? []) p.default = now[p.name];
  return copy;
}

/** Het detail meenemen naar een model. De rechtstreekse koppeling volgt nog; het bestand is er al. */
function applyBox(item, now) {
  const say = el('div', { class: 'dt-apply-text', role: 'status' });
  const save = () => {
    const link = el('a', { href: URL.createObjectURL(new Blob([JSON.stringify(documentWith(now()), null, 1)], { type: 'application/json' })), download: `${item.id}.ifcx` });
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 10000);
  };
  const button = el('button', { type: 'button', class: 'dt-apply-button', onclick: () => say.replaceChildren(
    el('p', {}, t('De koppeling met Open BIM Platform is nog in de maak. Je kunt het detail wel al meenemen als IFCX-bestand, met de opties die je hier hebt gekozen.', 'The link with Open BIM Platform is still being built. You can already take the detail with you as an IFCX file, with the options you chose here.')),
    el('button', { type: 'button', class: 'dt-reset', onclick: save }, t('Download dit detail (IFCX)', 'Download this detail (IFCX)'))) }, t('Pas toe in Open BIM Platform', 'Apply in Open BIM Platform'));
  return el('section', { class: 'dt-apply' }, button, say);
}

/** Vaste psi-waarden uit bijlage I van NTA 8800 voor de aansluitingen in dit detail. */
function junctionCard({ detail }, { junctions }) {
  const list = (detail.junctions ?? []).map(({ position, met }) => ({ ...junctions.get(position), met }));
  if (!list.length) return null;
  const known = (j) => j.id !== 'geen';
  const value = (j) => (j.met ? j.psi : j.psiOtherwise);
  const column = (j) => (known(j) && j.descriptions ? t(`, kolom ${j.met ? 'A' : 'B'}`, `, column ${j.met ? 'A' : 'B'}`) : '');
  return el('section', { class: 'dt-card' }, el('h3', {}, t('Vaste waarde uit NTA 8800', 'Default value of NTA 8800')),
    el('table', {}, el('tbody', {},
      list.map((j) => row(`${named(j.names)}${known(j) ? ` (${j.id})` : ''}`, `${number(value(j), 2, 2)}${column(j)}`)),
      list.length > 1 ? row(t('Samen', 'Together'), el('strong', {}, `${number(list.reduce((sum, j) => sum + value(j), 0), 2, 2)} W/(m·K)`)) : null)),
    list.filter((j) => j.descriptions).map((j) => el('p', { class: 'dt-small' }, t(`Positie ${j.id}: kolom A (${number(j.psi, 2, 2)}) geldt als ${named(j.descriptions)}. ${j.met ? 'Dat klopt hier.' : 'Dat is hier niet zo, dus geldt kolom B.'}`, `Position ${j.id}: column A (${number(j.psi, 2, 2)}) holds when ${named(j.descriptions)}. ${j.met ? 'That is so here.' : 'That is not so here, so column B holds.'}`))),
    el('p', { class: 'dt-small' }, t('Deze waarde mag je gebruiken zonder te rekenen, als alle bouwdelen de Rc- en U-waarden voor nieuwbouw halen. Bron: ', 'You may use this value without a calculation, when all parts reach the Rc and U values for new buildings. Source: '), el('a', { href: list[0].url }, t('bijlage I, wijziging van 1 juli 2021', 'annex I, change of 1 July 2021')), '.'));
}

function heatCard(d, state) {
  const { detail } = d;
  if (!detail.heat) {
    // Sommige details horen geen psi-waarde te hebben; de toelichting zegt dan waarom.
    const why = detail.notes.find((n) => n.some(({ language, text }) => language === 'nl' && /geen psi-waarde/i.test(text)));
    return el('section', { class: 'dt-card' }, el('h3', {}, t('Psi-waarde', 'Psi value')),
      detail.source?.heat ? el('p', {}, t('Voor deze vloer is geen psi-waarde uitgerekend: ribben en liggers vragen een berekening in drie dimensies. Kies de geïsoleerde kanaalplaatvloer om de psi-waarde te zien.', 'No psi value was worked out for this floor: ribs and beams need a calculation in three dimensions. Choose the insulated hollow-core slab to see the psi value.')) : [
        el('p', {}, why ? named(why) : el('strong', {}, t('Dit detail heeft nog geen psi-berekening.', 'This detail has no psi calculation yet.')), detail.junctions?.length ? t(' Hieronder staat wel de vaste waarde uit NTA 8800.', ' The default value of NTA 8800 is given below.') : null)]);
  }
  if (state.error) return el('section', { class: 'dt-card' }, el('h3', {}, t('Psi-waarde', 'Psi value')), el('p', { role: 'status' }, t('De berekening is niet gelukt.', 'The calculation failed.')), el('button', { type: 'button', class: 'dt-reset', onclick: state.again }, t('Opnieuw rekenen', 'Calculate again')));
  if (!state.result) return el('section', { class: 'dt-card' }, el('h3', {}, t('Psi-waarde', 'Psi value')), el('p', { role: 'status' }, t('Bezig met rekenen…', 'Calculating…')));
  const { psi, nta, f, lowest, flanks, L2D, alone } = state.result;
  const W = 'W/(m·K)';
  const same = detail.heat.alone;
  const seen = new Set();
  const name = (id) => named(detail.buildUps.find((b) => b.id === id).names);
  return el('section', { class: 'dt-card' }, el('h3', {}, t('Psi-waarde', 'Psi value')),
    el('table', {}, el('tbody', {},
      row(t('Psi volgens NTA 8800', 'Psi by NTA 8800'), el('strong', {}, `${number(nta.psi, 3, 3)} ${W}`)),
      same ? psi.outer === null ? null : row(t('Psi, maten van het kozijn', 'Psi, sizes of the frame'), `${number(psi.outer, 3, 3)} ${W}`) : [
        psi.outer === null ? null : row(t('Psi, buitenmaten', 'Psi, outer sizes'), `${number(psi.outer, 3, 3)} ${W}`),
        row(t('Psi, binnenmaten', 'Psi, inner sizes'), `${number(psi.inner, 3, 3)} ${W}`)],
      row(t('Temperatuurfactor f', 'Temperature factor f'), number(f, 2, 2)),
      row(t('Koudste plek binnen', 'Coldest spot inside'), `${number(lowest, 1, 1)} °C`),
      flanks.filter((x) => !seen.has(x.id) && seen.add(x.id)).map((x) => row(`U ${name(x.id).toLowerCase()}`, `${number(x.U, 3, 3)} W/(m²·K)`)),
      row(t('Warmteverlies van het model (L2D)', 'Heat loss of the model (L2D)'), `${number(L2D, 3, 3)} ${W}`),
      same ? row(t('Waarvan kozijn en glas', 'Of which frame and glass'), `${number(alone, 3, 3)} ${W}`) : null)),
    el('p', { class: 'dt-small' }, t(`Gerekend in je browser volgens de methode van NEN-EN-ISO 10211, met ${detail.heat.inside} °C binnen en ${detail.heat.outside} °C buiten. De temperatuurfactor is bepaald met 0,25 m²K/W aan de binnenkant.`, `Calculated in your browser by the method of ISO 10211, with ${detail.heat.inside} °C inside and ${detail.heat.outside} °C outside. The temperature factor uses 0.25 m²K/W on the inside.`)),
    el('p', { class: 'dt-small' }, t('Voor NTA 8800 gelden vaste meetregels. De gevel telt binnenwerks, met de dikte van de verdiepingsvloeren erbij. Bij een woningscheiding telt het hart. Een kozijn telt tussen de dagkanten binnen. De begane grond rekent met een vloer van 8 m breed op zand. Deze regels komen uit openbare uitleg van de norm, niet uit de normtekst zelf. Laat ze controleren voor een officiële energieberekening.', 'NTA 8800 has fixed measuring rules. The facade counts on the inside, with the thickness of the storey floors added. At a wall between dwellings the middle counts. A window counts between its reveals inside. The ground floor assumes a floor 8 m wide on sand. These rules come from public guidance on the standard, not from its own text. Have them checked for an official energy calculation.')),
    el('ul', { class: 'dt-small' }, detail.notes.map((n) => el('li', {}, named(n)))));
}

function fireCards(d, { properties }) {
  const rows = d.detail.buildUps.map((b) => [b, fireOf(buildUp(d.detail, d.parts, b.id), properties)]).filter(([, f]) => f.charringStart !== null);
  return [
    el('section', { class: 'dt-card' }, el('h3', {}, t('Brandklasse', 'Reaction to fire')),
      el('ul', { class: 'dt-key' }, FIRE.map((f) => el('li', {}, el('i', { style: `background:${f.colour}` }), f.text)))),
    rows.length ? el('section', { class: 'dt-card' }, el('h3', {}, t('Begin van verkoling', 'Start of charring')),
      el('table', {}, el('tbody', {}, rows.map(([b, f]) => row(named(b.names), `${number(f.charringStart, 0)} min`)))),
      el('p', { class: 'dt-small' }, t(`Achter ${rows[0][1].boards.length} gipsplaten van ${number(rows[0][1].boards[0], 1)} mm, type A, volgens NEN-EN 1995-1-2, 3.4.3.3.`, `Behind ${rows[0][1].boards.length} gypsum boards of ${number(rows[0][1].boards[0], 1)} mm, type A, by EN 1995-1-2, 3.4.3.3.`))) : null,
    el('p', { class: 'dt-small' }, t('Dit is geen brandwerendheid van de hele wand of vloer. Die volgt uit een beproeving of een berekening van het hele bouwdeel.', 'This is not the fire resistance of the whole wall or floor. That needs a test or a calculation of the whole element.')),
  ];
}

/** Met de muis het vergrote blad verschuiven; een klik zonder slepen kiest een onderdeel. */
function drag(paper, grab) {
  let from = null;
  let moved = false;
  // Een onderdeel met een vrije maat verschuift zelf, in plaats van het blad.
  let held = null;
  paper.addEventListener('pointerdown', (e) => {
    moved = false;
    if (e.pointerType === 'touch' || e.button !== 0) return;
    const move = grab(e.target);
    if (move) held = { move, at: [e.clientX, e.clientY], id: e.pointerId };
    else if (e.pointerType === 'mouse') from = [e.clientX + paper.scrollLeft, e.clientY + paper.scrollTop];
  });
  const drop = () => { const { move } = held ?? {}; held = null; if (move && moved) move(null); };
  paper.addEventListener('pointerup', drop);
  paper.addEventListener('pointercancel', drop);
  paper.addEventListener('pointermove', (e) => {
    if (held) {
      if (!(e.buttons & 1)) { drop(); return; }
      const [x, y] = [e.clientX - held.at[0], e.clientY - held.at[1]];
      if (!moved && Math.hypot(x, y) < 4) return;
      if (!moved) paper.setPointerCapture(held.id);
      moved = true;
      held.move([x, y]);
      return;
    }
    if (!from || !(e.buttons & 1)) { from = null; return; }
    const [x, y] = [from[0] - e.clientX, from[1] - e.clientY];
    if (!moved && Math.hypot(x - paper.scrollLeft, y - paper.scrollTop) < 5) return;
    moved = true;
    paper.scrollTo(x, y);
  });
  paper.addEventListener('click', (e) => { from = null; if (moved) { e.stopPropagation(); moved = false; } }, true);
}

/** Elk detail is nog een concept; dat staat bij de titel, op de tegels, boven elke tekening en in het titelblok. */
const DRAFT = () => el('span', { class: 'dt-draft' }, t('Concept, nog in bewerking', 'Draft, still in progress'));
/** Schetsen bij een detail, per aanzicht, zolang de pagina openstaat. */
const sketches = {};

/** Keuzes die blijven staan als je naar een ander aanzicht of detail gaat. */
/** Hoe het 3D-model van een detail erbij stond: de kijkhoek en de sectionbox blijven bij een andere keuze. */
let look = {};
const settings = { space: false, notes: true, measures: true, opened: true, zoom: 1, colour: true, pins: true, gable: true, values: {}, datum: {}, building: 'rijwoningen', systems: { rijwoningen: 'kalkzandsteen', villa: 'kalkzandsteen', verbouw: 'balklaag', restauratie: 'monument', appartementen: 'stapelbouw', hal: 'staal', ziekenhuis: 'ziekenhuis' }, hall: { roof: 'hellend', facade: MIXED, crane: 'zonder' } };
const ZOOM = [1, 1.5, 2, 3, 4];
let turn = 0;
let before = null;

async function page(item, viewId, wanted, current) {
  const base = await shared;
  const library = await open(item);
  if (!current()) return;
  const housing = Boolean(item.systems);
  const lent = lentTo(item);
  if (!lent && !(settings.building === 'villa' && buildingOf(item) === 'rijwoningen')) settings.building = buildingOf(item);
  // Een detail dat bij de gekozen stand niet bestaat, bepaalt zelf de stand.
  const system = !housing ? null : lent ? lent : wanted && drawnFor(item, wanted) ? wanted : drawnFor(item, systemIn(settings.building)) ? systemIn(settings.building) : item.systems[0].system;
  // Via staalframe geopend: die keuze blijft staan voor het gebouw.
  if (housing && !lent && !(wanted === 'staalframe' && fits(item, wanted))) settings.systems[settings.building] = system;
  // Een detail van een hal zet het dak, de gevel en de kraanbaan in zijn eigen stand.
  // In het voorbeeld met vier gevels blijft die keuze staan voor het gebouw.
  const hallNow = { ...settings.hall };
  for (const key of Object.keys(HALL)) { const own = boundTo(item, key); if (own) { hallNow[key] = own; if (settings.hall[key] !== MIXED) settings.hall[key] = own; } }
  const start = villaOf(library.detail);
  const fixed = { ...fixedBy(item, system), ...start };
  const own = housing ? `${item.id}/${system}${settings.building === 'villa' ? '/villa' : ''}` : item.id;
  settings.values[own] ??= {};
  const { materials, properties } = base;
  // Het HSB-aanzicht hoort alleen bij details met hout in de constructie.
  const wooden = !['hal', 'ziekenhuis'].includes(buildingOf(item)) && library.parts.some((p) => ['structure', 'timber'].includes(p.component.group) && /\/(clt-paneel|houten-deel)\//.test(p.component.type));
  // Bij restauratie staat het constructieve aanzicht er alleen als er een nieuw dragend deel in zit.
  // Bij de ziekenhuisdetails staat geen bron.
  const sourced = buildingOf(item) !== 'ziekenhuis';
  const bears = (v) => forView(library.detail, library.parts, v).parts.some((p) => p.component.state !== 'existing' && (p.component.group === 'structure' || (p.component.group === 'timber' && buildingOf(item) !== 'ziekenhuis')));
  const views = base.views.filter((v) => (v.id !== 'hsb' || wooden) && (v.style !== 'structural' || !['restauratie', 'ziekenhuis'].includes(buildingOf(item)) || bears(v)));
  const view = views.find((v) => v.id === viewId) ?? views[0];
  // Het constructieve aanzicht heeft een eigen schaal en laat alleen zien wat draagt of belast.
  const scaled = (now) => { const drawn = forView(now.detail, now.parts, view); return { ...now, drawn, ...(view.style === 'structural' ? { behind: behindOf(drawn.detail, library.families, drawn.parts) } : {}), detail: { ...now.detail, scale: drawn.detail.scale } }; };
  let d = scaled(chosen(library, { ...fixed, ...settings.values[own] }));
  const state = { chosen: null };
  const choices = settings;
  const sheet = el('div', { class: 'dt-sheet' });
  const side = el('div', { class: 'dt-side' });
  const card = el('div', { class: 'dt-chosen', 'aria-live': 'polite' });

  const typeOf = (id) => d.parts.find((p) => p.component.id === id)?.component.type;
  const over = (type) => { for (const g of sheet.querySelectorAll('.dt-part')) g.classList.toggle('dt-over', type !== null && typeOf(g.dataset.part) === type); };
  const mark = () => {
    const type = typeOf(state.chosen);
    for (const g of sheet.querySelectorAll('.dt-part')) g.classList.toggle('dt-on', g.dataset.part === state.chosen);
    for (const g of sheet.querySelectorAll('.dt-note')) g.classList.toggle('dt-on', g.dataset.note === type);
    for (const b of side.querySelectorAll('button[data-part]')) b.setAttribute('aria-pressed', String(b.dataset.type === type));
    if (state.space) state.space.show(...model(d, view, base, { chosen: state.chosen, opened: choices.opened }));
    const part = d.parts.find((p) => p.component.id === state.chosen);
    if (!part) { card.replaceChildren(el('p', { class: 'dt-small' }, t('Klik een onderdeel in de tekening aan om te zien wat het is.', 'Click a part in the drawing to see what it is.'))); return; }
    const material = part.values.material;
    const p = properties.get(material);
    const core = coreOf(part, properties);
    card.replaceChildren(el('h3', {}, d.nameOf(part.component.type)), el('table', {}, el('tbody', {},
      row(t('Soort', 'Kind'), GROUPS[part.component.group]),
      row(t('Materiaal', 'Material'), materialName(material, materials)),
      part.component.values.L ? row(t('Lengte in dit detail', 'Length in this detail'), `${number(part.component.values.L)} mm`) : null,
      p ? row(t('Warmtegeleiding', 'Conductivity'), `${number(p.conductivity, 3)} W/(m·K)${p.assumed ? t(', aanname', ', assumed') : ''}`) : null,
      core ? row(t('Warmtegeleiding van de kern', 'Conductivity of the core'), `${number(core.conductivity, 3)} W/(m·K)${core.assumed ? t(', aanname', ', assumed') : ''}`) : null,
      p?.reactionToFire ? row(t('Brandklasse', 'Reaction to fire'), p.reactionToFire) : null,
      p?.charringRate ? row(t('Inbrandsnelheid', 'Charring rate'), `${number(p.charringRate, 2)} mm/min`) : null)),
      el('p', {}, el('a', { href: libraryUrl(part) }, t('Bekijk dit onderdeel in de bibliotheek', 'See this component in the library'))));
  };
  const pick = (id) => { state.chosen = state.chosen === id ? null : id; mark(); };

  /** Een andere keuze: het detail opnieuw opbouwen, en de warmte opnieuw rekenen. */
  const put = (name, value) => {
    const values = settings.values[own];
    const standard = { ...defaultsOf(library.detail), ...fixed };
    // Een vrije maat buiten zijn grenzen wordt de dichtstbijzijnde die kan.
    if (Number.isFinite(value) && library.detail.parameters.find((p) => p.name === name)?.range) value = settled(library.detail, { ...fixed, ...values, [name]: value })[name];
    if (name === null) settings.values[own] = {}; else if (value === standard[name]) delete values[name]; else if (Number.isFinite(value)) values[name] = value;
    d = scaled(chosen(library, { ...fixed, ...settings.values[own] }));
  };
  const change = (name, value) => {
    put(name, value);
    if (!d.parts.some((p) => p.component.id === state.chosen)) state.chosen = null;
    state.result = null;
    state.error = null;
    draw();
    side.querySelector(name ? `#dt-optie-${name}` : '.dt-options select, .dt-options input')?.focus({ preventScroll: true });
    warm();
  };
  let asked = 0;
  state.again = () => { state.error = null; draw(); warm(); };
  const warm = async () => {
    if (view.paint !== 'temperature' || !d.detail.heat) return;
    asked += 1;
    const mine = asked;
    let answer = {};
    try { answer = { result: await heat(item, d, properties) }; } catch (error) { answer = { error }; }
    if (current() && mine === asked) { Object.assign(state, answer); draw(); }
  };

  /** De vrije maten van dit detail, met de onderdelen waaraan je ze kunt verslepen. */
  const loose = (library.detail.parameters ?? []).filter((p) => p.range && !(p.name in fixed));
  const gripsOf = (component) => { const now = settled(library.detail, { ...fixed, ...settings.values[own] }); return loose.filter((p) => rangesOf(p, now).some((r) => r.min < r.max)).flatMap((p) => (p.grips ?? []).filter((g) => g.component === component).map((g) => ({ ...g, name: p.name, value: now[p.name] }))); };
  /** Laat zien wat te verslepen is. */
  const gripped = (flat) => {
    for (const g of flat.querySelectorAll('.dt-part')) {
      const ways = new Set(gripsOf(g.dataset.part).map((q) => q.along));
      if (ways.size) { g.classList.add('dt-grip'); g.style.cursor = ways.size > 1 ? 'move' : ways.has('x') ? 'ew-resize' : 'ns-resize'; }
    }
    return flat;
  };
  /** Begin met slepen: geeft een functie die de verschuiving op het scherm krijgt, en niets als je loslaat. */
  const grab = (target) => {
    const g = target.closest?.('.dt-grip');
    if (!g) return null;
    const grips = gripsOf(g.dataset.part);
    const mm = 1 / g.ownerSVGElement.getScreenCTM().a;
    let next = null;
    return (by) => {
      if (!by) { cancelAnimationFrame(next?.frame); if (next) for (const [name, value] of next.values) put(name, value); change(grips[0].name, settled(library.detail, { ...fixed, ...settings.values[own] })[grips[0].name]); return; }
      const values = grips.map(({ name, along, sign, value }) => [name, Math.round(value + sign * mm * (along === 'x' ? by[0] : -by[1]))]);
      if (next) { next.values = values; return; }
      next = { values, frame: requestAnimationFrame(() => {
        for (const [name, value] of next.values) put(name, value);
        next = null;
        sheet.querySelector('.dt-paper svg').replaceWith(flatOf());
        // De velden ernaast lopen mee.
        const now = settled(library.detail, { ...fixed, ...settings.values[own] });
        for (const { name } of grips) { const input = side.querySelector(`#dt-optie-${name}`); if (input) input.value = now[name]; }
      }) };
    };
  };

  /** Hoe hoog het peil van dit detail ligt: zelf ingevuld, of de hoogte van zijn plek in het gebouw. */
  const height = () => settings.datum[item.id] ?? d.detail.datumAt ?? 0;
  /** Elke peilmaat is aan te klikken om hem in te vullen; de andere peilen lopen mee. */
  const level = (measures, levels) => levels.map((own) => [own, measures.lines.find((l) => !l.closed && l.link === own.component && l.points.length === 2 && Math.abs(l.points[0][1] - own.y) < 0.5)]).filter(([, l]) => l).map(([own, l]) => {
    const [[x0, y], [x1]] = l.points;
    const s = d.detail.scale;
    const hit = svg('rect', { class: 'dt-level-hit', x: x0 - s, y: -(y + 5 * s), width: x1 - x0 + 2 * s, height: 7 * s, rx: s, role: 'button', tabindex: '0', 'data-level': own.component, 'aria-label': t(`Peilmaat aanpassen: ${own.text}`, `Change the level: ${own.text}`) }, svg('title', {}, t('Klik om deze peilmaat in te vullen', 'Click to fill in this level')));
    hit.addEventListener('click', (event) => { event.stopPropagation(); askLevel(own); });
    hit.addEventListener('keydown', (event) => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); askLevel(own); } });
    return hit;
  });
  /** Boven de tekening een maat invullen. `set` krijgt het getal, of null voor het begin; `back` is wat daarna de focus krijgt. */
  const ask = ({ label, value, hint, valid, set, back }) => {
    sheet.querySelector('.dt-ask')?.remove();
    const input = el('input', { id: 'dt-peil', type: 'text', inputmode: 'decimal', value, 'aria-describedby': 'dt-peil-uitleg' });
    const close = () => { form.remove(); sheet.querySelector(back)?.focus({ preventScroll: true }); };
    const done = (next) => { set(next); close(); };
    const form = el('form', { class: 'dt-ask', onsubmit: (event) => {
      event.preventDefault();
      if (!valid(typed(input))) { input.setAttribute('aria-invalid', 'true'); input.focus(); return; }
      done(typed(input));
    }, onkeydown: (event) => { if (event.key === 'Escape') close(); } },
    el('label', { for: 'dt-peil' }, label), input,
    el('button', { type: 'submit' }, t('Toepassen', 'Apply')), el('button', { type: 'button', onclick: () => done(null) }, t('Terug naar begin', 'Back to start')), el('button', { type: 'button', onclick: close }, t('Sluiten', 'Close')),
    el('p', { class: 'dt-small', id: 'dt-peil-uitleg' }, hint));
    sheet.prepend(form);
    input.focus({ preventScroll: true });
    input.select();
  };
  const askLevel = (own) => ask({
    label: t('Hoogte van deze peilmaat in meters', 'Height of this level in metres'), value: number(own.value, 3, 3), back: `.dt-level-hit[data-level="${own.component}"]`, valid: (value) => Math.abs(value) < 1000,
    hint: t('Bijvoorbeeld 3,120. De andere peilen in het detail lopen mee.', 'For example 3.120. The other levels in the detail move along.'),
    set: (value) => { if (value === null) delete settings.datum[item.id]; else settings.datum[item.id] = height() + Math.round((value - own.value) * 1000); draw(); },
  });
  /** Een vrije maat is in de tekening aan te klikken om hem in te vullen. */
  const size = (measures) => measures.texts.filter((x) => loose.some((p) => p.name === x.parameter)).map(({ text, at: [x, y], height: h, turned, parameter }) => {
    const p = loose.find((q) => q.name === parameter);
    const [long, high] = [h * (0.8 * text.length + 2.4), 2.6 * h];
    const [w, v] = turned ? [high, long] : [long, high];
    const [mx, my] = turned ? [x - h / 2, y] : [x, y + h / 2];
    const open = () => askSize(p);
    const hit = svg('rect', { class: 'dt-level-hit dt-size-hit', x: mx - w / 2, y: -my - v / 2, width: w, height: v, rx: h / 2, role: 'button', tabindex: '0', 'data-size': parameter, 'aria-label': t(`Maat aanpassen: ${named(p.names)}, ${text} mm`, `Change the size: ${named(p.names)}, ${text} mm`) }, svg('title', {}, t('Klik om deze maat in te vullen', 'Click to fill in this size')));
    hit.addEventListener('click', (event) => { event.stopPropagation(); open(); });
    hit.addEventListener('keydown', (event) => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); open(); } });
    return hit;
  });
  const askSize = (p) => {
    const now = settled(library.detail, { ...fixed, ...settings.values[own] });
    ask({
      label: `${named(p.names)}, mm`, value: number(now[p.name], 1), back: `.dt-size-hit[data-size="${p.name}"]`, valid: (value) => rangesOf(p, now).some((r) => r.min <= value && value <= r.max),
      hint: t(`Vul ${limitsOf(p, now)} in. Je kunt het onderdeel ook in de tekening verslepen.`, `Fill in ${limitsOf(p, now)}. You can also drag the part in the drawing.`),
      set: (value) => change(p.name, value ?? { ...defaultsOf(library.detail), ...fixed }[p.name]),
    });
  };

  const label = `${item.names[lang]}${housing ? `, ${systemNameOf(system, lang)}` : ''}, ${named(view.names)}`;
  const flatOf = () => {
    const flat = gripped(sheetOf(d, view, base, { system, label, warm: view.paint === 'temperature' ? state.result : null, pick, over, datum: height(), level, size }));
    flat.classList.toggle('dt-bare', !choices.notes);
    flat.classList.toggle('dt-unmeasured', !choices.measures);
    return flat;
  };
  const draw = () => {
    state.space = null;
    state.room = null;
    const flat = flatOf();
    const paper = el('div', { class: 'dt-paper', hidden: choices.space ? '' : null }, flat);
    const kept = sheet.querySelector('.dt-paper');
    const [left, top] = kept ? [kept.scrollLeft, kept.scrollTop] : [null, 0];
    // Het blad wordt op ware grootte afgedrukt, op het papier uit het titelblok.
    const { paper: format } = flat.dataset;
    const [, , wide, high] = flat.getAttribute('viewBox').split(' ').map((v) => Number(v) / d.detail.scale);
    const page = el('style', {}, `@media print { @page { size: ${format}; margin: 5mm; } .dt-paper { height: ${high + 1}mm; } .dt-sheet svg.dt-drawing { width: ${wide}mm; height: ${high}mm; margin: 0 auto; } }`);
    const hint = !choices.space && flat.querySelector('.dt-grip') ? el('p', { class: 'dt-small dt-hint' }, loose.some((p) => p.name === 'latei_hoogte') ? t('Sleep het kozijn of de latei om de maat te veranderen, of klik op de maat en vul hem in.', 'Drag the frame or the lintel to change its size, or click the size and fill it in.') : t('Sleep het kozijn om de negge te veranderen, of klik op de maat en vul hem in.', 'Drag the frame to change the reveal, or click the size and fill it in.')) : '';
    sheet.replaceChildren(page, el('p', { class: 'dt-stamp' }, DRAFT()), paper, hint);
    paper.style.setProperty('--zoom', choices.zoom);
    drag(paper, grab);
    // Op een smal scherm schuift het blad: begin bij het detail, niet bij de witte rand.
    paper.scrollTo(left ?? (paper.scrollWidth - paper.clientWidth) / 2, top);
    if (choices.space) {
      const canvas = el('canvas', { class: 'dt-space', tabindex: '0', 'aria-label': t(`3D-model van ${label}. Draai met de pijltoetsen, zoom met + en −.`, `3D model of ${label}. Turn with the arrow keys, zoom with + and −.`) });
      const room = el('div', { class: 'dt-room' }, canvas);
      sheet.append(room, el('p', { class: 'dt-small dt-hint' }, t('Sleep om te draaien of klik een kant van de kubus aan, scrol om te zoomen, klik een onderdeel aan. Met de sectionbox snijd je het model door: sleep de oranje pijlen. De diepte van 1 meter is gekozen voor de weergave.', 'Drag to turn or click a side of the cube, scroll to zoom, click a part. The section box cuts the model open: drag the orange arrows. The depth of 1 metre was chosen for the display.')));
      state.space = viewer(canvas, [0, 0], [-1.05, -0.32]);
      if (!state.space) canvas.replaceWith(el('p', {}, t('Deze browser kan het 3D-model niet tonen.', 'This browser cannot show the 3D model.')));
      else {
        if (look.own !== own) look = { own, camera: null, box: null };
        if (look.camera) state.space.aim(look.camera);
        // De voorkant is de kant van de tekening; een horizontale doorsnede zie je van boven.
        state.room = navigation(room, state.space, { english: EN, front: d.detail.plane === 'horizontal' ? 0 : Math.PI / 2, sizes: true, box: look.box, changed: (box) => { look.box = box; } });
        state.space.follow(() => { look.camera = state.space?.camera() ?? look.camera; });
      }
      let down = null;
      canvas.addEventListener('pointerdown', (e) => { down = [e.offsetX, e.offsetY]; });
      canvas.addEventListener('click', (e) => {
        if (!down || Math.hypot(e.offsetX - down[0], e.offsetY - down[1]) > 4) return;
        const hit = state.space?.at(e.offsetX, e.offsetY);
        if (hit && d.parts.some((p) => p.component.id === hit.part)) pick(hit.part);
      });
    }
    const shown = d.parts.filter((p) => shownAs(view, p) === 'full');
    const kinds = [...new Map(shown.map((p) => [p.component.type, p])).values()];
    const list = el('section', { class: 'dt-card' }, el('h3', {}, t('Onderdelen in dit aanzicht', 'Parts in this view')),
      Object.keys(GROUPS).filter((g) => kinds.some((p) => p.component.group === g)).map((g) => el('div', { class: 'dt-group' }, el('h4', {}, GROUPS[g]),
        el('ul', {}, kinds.filter((p) => p.component.group === g).map((p) => {
          const count = shown.filter((q) => q.component.type === p.component.type).length;
          return el('li', {}, el('button', { type: 'button', 'data-part': p.component.id, 'data-type': p.component.type, 'aria-pressed': 'false', onclick: () => pick(p.component.id) }, d.nameOf(p.component.type)), count > 1 ? el('span', {}, ` ${count}×`) : null);
        })))));
    const cards = { hatch: view.id === 'bouwkundig' ? [...buildUpCards(d, base), weightCard(d, base), ...windowCards(d, base)] : [weightCard(d, base)], air: [airCard(d, view, materials, pick), ...windowCards(d, base).slice(-1)], plain: [], temperature: [heatCard(d, state), junctionCard(d, base), ...buildUpCards(d, base), ...windowCards(d, base)], fire: fireCards(d, base) }[view.paint];
    side.replaceChildren(feedback.form, ...[el('p', { class: 'dt-about' }, named(view.text)), optionsCard(library, item, system, settings.values[own], change, start), card].filter(Boolean), ...cards.filter(Boolean), ...(['temperature', 'air'].includes(view.paint) ? [] : [list]));
    mark();
    boxed.sync();
    feedback.attach();
  };

  /** Groter of kleiner, met het midden van wat je ziet op zijn plek. */
  const zoom = (step) => {
    const at = ZOOM.indexOf(choices.zoom);
    choices.zoom = step === 0 ? 1 : ZOOM[Math.min(ZOOM.length - 1, Math.max(0, at + step))];
    const paper = sheet.querySelector('.dt-paper');
    const [u, v] = [(paper.scrollLeft + paper.clientWidth / 2) / paper.scrollWidth, (paper.scrollTop + paper.clientHeight / 2) / paper.scrollHeight];
    paper.style.setProperty('--zoom', choices.zoom);
    paper.scrollTo(u * paper.scrollWidth - paper.clientWidth / 2, v * paper.scrollHeight - paper.clientHeight / 2);
  };
  const toggle = (key, text, only) => {
    const button = el('button', { type: 'button', 'aria-pressed': String(choices[key]), 'data-only': only, onclick: () => { choices[key] = !choices[key]; button.setAttribute('aria-pressed', String(choices[key])); draw(); } }, text);
    return button;
  };
  const boxed = boxButtons(EN, () => state.room, { 'data-only': 'space' });
  const bench = el('div', { class: 'dt-bench' }, sheet, side);
  const mode = () => { bar.dataset.mode = choices.space ? 'space' : 'flat'; for (const b of bar.querySelectorAll('[data-mode]')) b.setAttribute('aria-pressed', String((b.dataset.mode === 'space') === choices.space)); };
  const bar = el('div', { class: 'dt-bar' },
    el('div', { class: 'dt-modes', role: 'group', 'aria-label': t('Weergave', 'Display') }, [['flat', t('Tekening', 'Drawing')], ['space', '3D']].map(([id, text]) => el('button', { type: 'button', 'data-mode': id, onclick: () => { choices.space = id === 'space'; mode(); draw(); } }, text))),
    toggle('notes', t('Teksten', 'Notes'), 'flat'), toggle('measures', t('Maten en peilen', 'Dimensions and levels'), 'flat'), tick('colour', t('Kleur', 'Colour'), () => draw()), toggle('opened', t('Lagen opengewerkt', 'Layers stepped back'), 'space'), ...boxed.nodes,
    el('div', { class: 'dt-modes', role: 'group', 'data-only': 'flat', 'aria-label': t('Grootte', 'Size') },
      el('button', { type: 'button', 'aria-label': t('Kleiner', 'Smaller'), onclick: () => zoom(-1) }, '−'),
      el('button', { type: 'button', onclick: () => zoom(0) }, t('Heel blad', 'Whole sheet')),
      el('button', { type: 'button', 'aria-label': t('Groter', 'Larger'), onclick: () => zoom(1) }, '+')),
    el('button', { type: 'button', 'data-only': 'flat', onclick: () => window.print() }, t('Afdrukken of PDF', 'Print or PDF')),
    document.fullscreenEnabled ? el('button', { type: 'button', onclick: () => (document.fullscreenElement ? document.exitFullscreen() : sheet.requestFullscreen()) }, t('Volledig scherm', 'Full screen')) : null);
  mode();

  const feedback = feedbackOn({
    el, svg, t, sheet,
    shapes: () => (sketches[`${own}/${view.id}`] ??= []),
    flat: () => { if (choices.space) { choices.space = false; mode(); draw(); } },
    about: () => ({
      title: `${item.number} ${item.names[lang]}${housing ? `, ${systemNameOf(system, lang)}` : ''}, ${named(view.names)}, ${t('versie', 'version')} ${item.version}`,
      url: window.location.href,
      choices: Object.entries(settings.values[own]).map(([name, value]) => { const p = library.detail.parameters.find((q) => q.name === name); return p ? `${named(p.names)}: ${named(p.choices.find((c) => c.value === value)?.names) || `${value}${p.unit ? ` ${p.unit}` : ''}`}` : `${name}: ${value}`; }).join('; '),
    }),
  });

  /** Hetzelfde detail bij een ander dak of een andere gevel. */
  const hallAt = (key, next) => base.list.details.find((o) => o.place === item.place && drawnFor(o, system) && o[key] === next && suits(o, { ...hallNow, [key]: next }));
  app.replaceChildren(
    el('p', {}, el('a', { href: '#/' }, t('← Alle details', '← All details'))),
    housing && settings.building !== 'appartementen' && FAMILIES[settings.building].systems.length > 1 ? systemPicker(settings.building, (next) => { const other = base.list.details.find((o) => o.place === item.place && drawnFor(o, next) && suits(o)); settings.focus = `[data-system="${next}"]`; window.location.hash = linkTo(other, next, view.id); }, FAMILIES[settings.building].systems.filter((s) => base.list.details.some((o) => o.place === item.place && drawnFor(o, s)))) : '',
    ...(settings.building !== 'hal' ? [] : [el('div', { class: 'dt-choices' }, hallPickers((key, next) => { settings.focus = `[data-choice="${key}"][data-system="${next}"]`; window.location.hash = linkTo(hallAt(key, next), system, view.id); }, hallAt, hallNow))]),
    el('h2', { class: 'dt-title', tabindex: '-1' }, housing ? el('span', { class: 'dt-number' }, item.number) : null, housing ? ' ' : null, item.names[lang]), el('div', { class: 'dt-state' }, feedback.button), el('p', { class: 'dt-intro' }, item.descriptions[lang]),
    el('nav', { class: 'dt-views', 'aria-label': t('Aanzichten', 'Views') }, views.map((v) => el('a', { href: housing ? linkTo(item, system, v.id) : `#/${item.id}/${v.id}`, 'aria-current': v === view ? 'true' : null }, named(v.names)))),
    bar, feedback.bar, bench, applyBox(item, () => d),
    el('section', { class: 'dt-foot' }, el('h3', {}, t('Bestanden en herkomst', 'Files and origin')),
      el('ul', {},
        el('li', {}, el('a', { href: `${API}${item.files['2d'].url}`, download: `${item.id}-2d.ifcx` }, t('Tekening met kader en teksten (IFCCAD)', 'Drawing with frame and notes, in Dutch (IFCCAD)'))),
        el('li', {}, el('a', { href: `${API}${item.files.detail.url}`, download: `${item.id}.ifcx` }, t('Detail met verwijzingen naar de bibliotheek (IFCX)', 'Detail with its references to the library (IFCX)')))),
      el('p', { class: 'dt-small' }, t(`${sourced ? `Bron: ${d.detail.provenance.source}. ` : ''}Licentie CC BY 4.0. Versie ${item.version}, concept, nog in bewerking: controleer een detail altijd voor je eigen project.`, `${sourced ? `Source: ${/^Eigen/.test(d.detail.provenance.source) ? `own principle details for ${{ verbouw: 'renovation', restauratie: 'restoration', hal: 'halls', appartementen: 'apartments', ziekenhuis: 'hospitals' }[buildingOf(item)] ?? 'serial housing'}` : 'principle details of 3BM for apartments in CLT and timber frame'}. ` : ''}Licence CC BY 4.0. Version ${item.version}, draft, still in progress: always check a detail for your own project.`))),
  );
  document.title = `${housing ? `${item.number} ` : ''}${item.names[lang]}${housing ? `, ${systemNameOf(system, lang)}` : ''} | OpenAEC Academy`;
  draw();
  warm();
}


async function route() {
  turn += 1;
  const mine = turn;
  const current = () => mine === turn;
  const [, id, view, system] = window.location.hash.split('/');
  try {
    const { list } = await shared;
    const item = (list.details ?? []).find((d) => d.id === id);
    if (item) await page(item, view, system, current); else await overview(current);
    // Wie van systeem wisselt blijft op dezelfde plek op de pagina.
    const swapped = settings.focus;
    delete settings.focus;
    if (current() && swapped) app.querySelector(swapped)?.focus({ preventScroll: true });
    else if (current() && before !== null && before !== (id ?? '')) (app.querySelector('.dt-title') ?? app).scrollIntoView({ block: 'center' });
    before = id ?? '';
  } catch (error) {
    console.error(error);
    if (current()) app.replaceChildren(el('p', { class: 'dt-small' }, t('De details kunnen nu niet geladen worden. Probeer het later opnieuw.', 'The details cannot be loaded now. Try again later.')));
  }
}
window.addEventListener('hashchange', route);
route();

/**
 * Een tabblad dat lang openstaat, tekent met een oude versie. Wie terugkomt op zo'n tabblad krijgt de
 * nieuwe pagina, zodat niemand naar een oud detail kijkt. Zijn er keuzes gemaakt, dan vraagt de pagina het eerst.
 */
const OWN = new URL(import.meta.url).searchParams.get('v');
let checked = Date.now();
async function refresh() {
  if (document.visibilityState !== 'visible' || Date.now() - checked < 60000) return;
  checked = Date.now();
  try {
    const page = await (await fetch(window.location.pathname, { cache: 'no-store' })).text();
    const next = page.match(/details\.js\?v=([\w-]+)/)?.[1];
    if (!next || !OWN || next === OWN || document.querySelector('.dt-newer')) return;
    const touched = Object.values(settings.values).some((v) => Object.keys(v).length) || Object.keys(settings.datum).length;
    if (!touched && sessionStorage.getItem('dt-version') !== next) { sessionStorage.setItem('dt-version', next); window.location.reload(); return; }
    app.before(el('p', { class: 'dt-newer', role: 'status' }, t('Er is een nieuwere versie van deze details. ', 'There is a newer version of these details. '), el('button', { type: 'button', class: 'dt-reset', onclick: () => window.location.reload() }, t('Ververs de pagina', 'Reload the page'))));
  } catch { /* Zonder verbinding blijft de pagina zoals zij is. */ }
}
document.addEventListener('visibilitychange', refresh);
window.addEventListener('focus', refresh);
window.addEventListener('hashchange', refresh);
