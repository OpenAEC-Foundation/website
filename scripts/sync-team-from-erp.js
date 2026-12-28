#!/usr/bin/env node
/**
 * Neemt functietitel en profielfoto van het OpenAEC Studio-team over uit de ERP
 * (doctype Employee) op de structuurpagina en op Over ons.
 *
 *   node scripts/sync-team-from-erp.js           bijwerken
 *   node scripts/sync-team-from-erp.js --check   alleen laten zien wat er verschilt
 *
 * Nodig in de omgeving: OPENAEC_ERP (adres) en OPENAEC_ERPKEY (key:secret).
 *
 * Wie meer functies heeft (tabel Functies, custom_functies) krijgt ze allemaal op
 * het kaartje, in de volgorde van de ERP. Is die tabel leeg, dan telt Designation.
 *
 * De ERP bepaalt titel en foto; wie er op de site staat en het zinnetje over
 * diegene blijven handwerk. Het script voegt dus niemand toe en haalt niemand
 * weg, het meldt alleen het verschil. Koppelen gaat op naam: de naam op het
 * kaartje moet gelijk zijn aan employee_name.
 *
 * Alleen openbare bestanden (/files/) worden als foto gebruikt; /private/files/
 * bevat onder meer identiteitsbewijzen en wordt altijd overgeslagen.
 *
 * Daarna: node scripts/build-i18n-pages.js && node scripts/build-schema.js
 */
'use strict';

const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..');
const CHECK = process.argv.includes('--check');
const PAGES = [
  { html: 'structuur/index.html', slug: 'structuur' },
  { html: 'over-ons.html', slug: 'over-ons' },
];
const STATE = 'data/team-erp.json';
const PHOTO_DIR = 'shared/assets/team';

// Titel zoals hij in de ERP staat -> vertaalsleutel en vertalingen. Een nieuwe
// titel in de ERP moet hier eerst bij; tot die tijd blijft het kaartje zoals het is.
// De ERP-titel staat zo op de Nederlandse pagina; `en` is alleen nodig als hij niet al Engels is.
// Studio-titels staan in de ERP in het Nederlands; met `nl` toont ook de Nederlandse pagina de Engelse titel.
const TITLES = {
  'Commercial Director': { key: 'erpCommercialDirector', fr: 'Directeur commercial', tr: 'Ticari Direktör', es: 'Director comercial', de: 'Kaufmännischer Leiter' },
  'Full-Stack Developer': { key: 'erpFullStackDeveloper', fr: 'Développeur full-stack', tr: 'Full-Stack Geliştirici', es: 'Desarrollador full-stack', de: 'Full-Stack-Entwickler' },
  'IFCx Specialist': { key: 'erpIfcxSpecialist', fr: 'Spécialiste IFCx', tr: 'IFCx Uzmanı', es: 'Especialista en IFCx', de: 'IFCx-Spezialist' },
  'Junior Prompt Engineer': { key: 'erpJuniorPromptEngineer', fr: 'Ingénieur prompt junior', tr: 'Junior Prompt Mühendisi', es: 'Ingeniero de prompts júnior', de: 'Junior-Prompt-Ingenieur' },
  'Junior Software Engineer': { key: 'erpJuniorSoftwareEngineer', fr: 'Ingénieur logiciel junior', tr: 'Junior Yazılım Mühendisi', es: 'Ingeniero de software júnior', de: 'Junior-Softwareingenieur' },
  'Junior SuperCloud Consultant': { key: 'erpJuniorSupercloudConsultant', fr: 'Consultant SuperCloud junior', tr: 'Junior SuperCloud Danışmanı', es: 'Consultor júnior de SuperCloud', de: 'Junior-Berater SuperCloud' },
  'Medior Software Engineer': { key: 'erpMediorSoftwareEngineer', fr: 'Ingénieur logiciel confirmé', tr: 'Orta Düzey Yazılım Mühendisi', es: 'Ingeniero de software de nivel medio', de: 'Softwareingenieur (Medior)' },
  'Operations Manager': { key: 'erpOperationsManager', fr: 'Responsable des opérations', tr: 'Operasyon Müdürü', es: 'Director de operaciones', de: 'Operations Manager' },
  'Quality & Security Manager': { key: 'erpQualitySecurityManager', fr: 'Responsable qualité et sécurité', tr: 'Kalite ve Güvenlik Müdürü', es: 'Responsable de calidad y seguridad', de: 'Qualitäts- und Sicherheitsmanager' },
  'Sales directeur': { key: 'erpSalesDirector', nl: 'Sales Director', en: 'Sales Director', fr: 'Directeur commercial', tr: 'Satış Direktörü', es: 'Director de ventas', de: 'Vertriebsleiter' },
  'Senior Software Engineer': { key: 'erpSeniorSoftwareEngineer', fr: 'Ingénieur logiciel senior', tr: 'Kıdemli Yazılım Mühendisi', es: 'Ingeniero de software sénior', de: 'Senior-Softwareingenieur' },
  'Software Developer': { key: 'erpSoftwareDeveloper', fr: 'Développeur logiciel', tr: 'Yazılım Geliştirici', es: 'Desarrollador de software', de: 'Softwareentwickler' },
  'Software Engineer': { key: 'erpSoftwareEngineer', fr: 'Ingénieur logiciel', tr: 'Yazılım Mühendisi', es: 'Ingeniero de software', de: 'Softwareingenieur' },
  Stagiair: { key: 'erpIntern', en: 'Intern', fr: 'Stagiaire', tr: 'Stajyer', es: 'Becario', de: 'Praktikant' },
};

const read = (rel) => fs.readFileSync(path.join(ROOT, rel), 'utf8');
const write = (rel, data) => { if (!CHECK) fs.writeFileSync(path.join(ROOT, rel), data); };
const readJson = (rel) => JSON.parse(read(rel));
const slugify = (name) => name.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const unescapeHtml = (s) => s.replace(/&amp;/g, '&');

const roleText = (titles, lang) => titles.map((t) => (TITLES[t][lang || 'nl'] || t).replace(/&/g, '&amp;')).join(' &amp; ');

function imageExtension(buf) {
  if (buf[0] === 0xff && buf[1] === 0xd8) return 'jpg';
  if (buf.subarray(1, 4).toString('latin1') === 'PNG') return 'png';
  if (buf.subarray(8, 12).toString('latin1') === 'WEBP') return 'webp';
  return null;
}

async function erp(pathname) {
  const base = process.env.OPENAEC_ERP;
  const key = process.env.OPENAEC_ERPKEY;
  if (!base || !key) throw new Error('OPENAEC_ERP en OPENAEC_ERPKEY zijn nodig');
  const res = await fetch(new URL(pathname, base), { headers: { Authorization: `token ${key}` } });
  if (!res.ok) throw new Error(`ERP gaf ${res.status} op ${pathname.split('?')[0]}`);
  return res;
}

async function main() {
  const query = new URLSearchParams({
    fields: JSON.stringify(['employee_name', 'designation', 'image', 'custom_functies.functie', 'custom_functies.idx as functie_idx']),
    filters: JSON.stringify([['status', '=', 'Active']]),
    order_by: 'date_of_joining asc',
    limit_page_length: '0',
  });
  const { data } = await (await erp(`/api/resource/Employee?${query}`)).json();
  // De ERP geeft één rij per functie; hier weer samengevoegd tot één medewerker.
  const employees = new Map();
  for (const row of data.sort((a, b) => (a.functie_idx || 0) - (b.functie_idx || 0))) {
    const name = row.employee_name.trim();
    if (!employees.has(name)) employees.set(name, { image: row.image, titles: [], designation: (row.designation || '').trim() });
    const title = (row.functie || '').trim();
    if (title && !employees.get(name).titles.includes(title)) employees.get(name).titles.push(title);
  }
  for (const e of employees.values()) if (!e.titles.length && e.designation) e.titles.push(e.designation);

  const state = fs.existsSync(path.join(ROOT, STATE)) ? readJson(STATE) : {};
  const changes = new Set();
  const notes = new Set();
  const shown = new Set();
  const roles = new Map(); // vertaalsleutel -> functies
  const photos = new Map(); // naam -> { hash, src } of null

  async function photoFor(name, image) {
    if (photos.has(name)) return photos.get(name);
    let result = null;
    if (image && image.startsWith('/files/')) {
      const buf = Buffer.from(await (await erp(encodeURI(image))).arrayBuffer());
      const ext = imageExtension(buf);
      if (ext) {
        const hash = crypto.createHash('sha256').update(buf).digest('hex').slice(0, 8);
        result = { hash, buf, rel: `${PHOTO_DIR}/${slugify(name)}-${hash}.${ext}` };
      } else notes.add(`${name}: de ERP-foto is geen jpg, png of webp`);
    }
    photos.set(name, result);
    return result;
  }

  for (const page of PAGES) {
    const original = read(page.html);
    const start = original.indexOf('data-i18n="team.studio.heading"');
    const end = original.indexOf('data-i18n="team.community.heading"');
    if (start < 0 || end < start) throw new Error(`${page.html}: Studio-blok niet gevonden`);
    let block = original.slice(start, end);

    for (const card of block.match(/<article class="member-card">[\s\S]*?<\/article>/g) || []) {
      const name = unescapeHtml(/<h3 class="member-name">([^<]*)<\/h3>/.exec(card)[1]).trim();
      shown.add(name);
      const employee = employees.get(name);
      if (!employee) { notes.add(`${name}: staat op de site, niet actief in de ERP`); continue; }
      let next = card;

      const unknown = employee.titles.filter((t) => !TITLES[t]);
      if (!employee.titles.length) notes.add(`${name}: geen functie ingevuld in de ERP`);
      else if (unknown.length) notes.add(`${name}: "${unknown.join('", "')}" staat nog niet in TITLES (vertalingen nodig)`);
      else {
        const key = employee.titles.map((t) => TITLES[t].key).join('_');
        roles.set(key, employee.titles);
        next = next.replace(/<p class="member-role"[^>]*>[^<]*<\/p>/, () => `<p class="member-role" data-i18n="role.${key}">${roleText(employee.titles)}</p>`);
        if (next !== card) changes.add(`${name}: functie wordt ${employee.titles.join(' & ')}`);
      }

      const photo = await photoFor(name, employee.image);
      if (photo && state[name] !== photo.hash) {
        next = next.replace(/<div class="member-avatar[^>]*>[\s\S]*?<\/div>/, () => `<div class="member-avatar"><img src="/${photo.rel}" alt="${name}" width="112" height="112"></div>`);
        if (!CHECK) fs.writeFileSync(path.join(ROOT, photo.rel), photo.buf);
        changes.add(`${name}: nieuwe foto`);
      }
      block = block.replace(card, () => next);
    }

    const html = original.slice(0, start) + block + original.slice(end);
    if (html !== original) write(page.html, html);

    for (const lang of ['', 'fr', 'tr', 'es', 'de']) {
      const rel = `shared/translations/${page.slug}${lang ? `.${lang}` : ''}.json`;
      const raw = read(rel);
      const json = JSON.parse(raw);
      for (const key of Object.keys(json.role)) if (key.startsWith('erp')) delete json.role[key];
      for (const key of [...roles.keys()].sort()) json.role[key] = roleText(roles.get(key), lang || 'en');
      let out = `${JSON.stringify(json, null, 2)}\n`;
      if (raw.includes('\r\n')) out = out.replace(/\n/g, '\r\n');
      if (out !== raw) write(rel, out);
    }
  }

  const nextState = {};
  for (const name of [...shown].sort()) if (photos.get(name)) nextState[name] = photos.get(name).hash;
  write(STATE, `${JSON.stringify(nextState, null, 2)}\n`);

  const absent = [...employees.keys()].filter((n) => !shown.has(n));
  console.log(changes.size ? `${CHECK ? 'Verschillen' : 'Bijgewerkt'}:\n  ${[...changes].join('\n  ')}` : 'Titels en foto’s zijn gelijk aan de ERP.');
  if (notes.size) console.log(`Let op:\n  ${[...notes].join('\n  ')}`);
  // Het logboek van een openbare repo is ook openbaar: daar geen namen.
  if (absent.length) console.log(process.env.CI ? `Actief in de ERP, niet in het Studio-blok: ${absent.length}` : `Actief in de ERP, niet in het Studio-blok:\n  ${absent.join('\n  ')}`);
}

main().catch((err) => { console.error(err.message); process.exit(1); });
