#!/usr/bin/env node
/**
 * Laat het blok met OpenAEC-ontwikkelaars op de structuurpagina en op Over ons
 * de ERP volgen: wie erin staat, in welke volgorde, met welke functietitel,
 * foto en LinkedIn-link.
 *
 *   node scripts/sync-team-from-erp.js           bijwerken
 *   node scripts/sync-team-from-erp.js --check   alleen laten zien wat er verschilt
 *   node scripts/sync-team-from-erp.js --toch    ook doorgaan als de veiligheidsstop ingrijpt
 *
 * In de ERP bepaalt het websitevinkje bij Employee wie er in de lijst zit. Het
 * leespunt website_team?site=foundation geeft alleen gegevens die openbaar op de
 * site staan; er is geen sleutel nodig. OPENAEC_ERP wijst zo nodig naar een
 * ander adres.
 *
 * Titel: "Titel op website" als die is ingevuld, anders alle functies in de
 * volgorde van de ERP. Koppelen gaat op naam: de naam op het kaartje moet
 * gelijk zijn aan die in de ERP.
 *
 * Het zinnetje op een kaartje (.member-desc) blijft handwerk. De ERP levert dat
 * niet, dus een nieuw kaartje krijgt er geen. Verdwijnt iemand, dan gaan ook
 * zijn zinnetje in de vertalingen en zijn foto weg. Wie al bij het bestuur of
 * de community staat, komt niet nog eens in dit blok; die blokken blijven zoals
 * ze zijn.
 *
 * Veiligheidsstop, er verandert dan niets: een leeg antwoord, meer dan de helft
 * van de mensen die verdwijnt, of een ERP die de lijst voor de Studio-site geeft.
 *
 * Daarna: node scripts/build-i18n-pages.js && node scripts/build-schema.js
 * Op werkdagen doet .github/workflows/team-bijwerken.yml dit allemaal zelf.
 */
'use strict';

const { execFileSync } = require('node:child_process');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..');
const ERP = process.env.OPENAEC_ERP || 'https://open-aec-studio-erp.prilk.cloud';
const CHECK = process.argv.includes('--check');
const FORCE = process.argv.includes('--toch');
const PAGES = [
  { html: 'structuur/index.html', slug: 'structuur' },
  { html: 'over-ons.html', slug: 'over-ons' },
];
const STATE = 'data/team-erp.json';
const PHOTO_DIR = 'shared/assets/team';

// Titel zoals hij in de ERP staat -> vertaalsleutel en vertalingen. Een nieuwe
// titel in de ERP moet hier eerst bij; tot die tijd houdt een bestaand kaartje zijn
// titel en toont een nieuw kaartje de ERP-titel onvertaald.
// De ERP-titel staat zo op de Nederlandse pagina; `en` is alleen nodig als hij niet al Engels is.
// Studio-titels staan in de ERP in het Nederlands; met `nl` toont ook de Nederlandse pagina de Engelse titel.
const TITLES = {
  'Commercial Director': { key: 'erpCommercialDirector', fr: 'Directeur commercial', tr: 'Ticari Direktör', es: 'Director comercial', de: 'Kaufmännischer Leiter' },
  'Financieel directeur': { key: 'erpFinancialDirector', nl: 'Financial Director', en: 'Financial Director', fr: 'Directeur financier', tr: 'Finans Direktörü', es: 'Director financiero', de: 'Finanzdirektor' },
  Founder: { key: 'erpFounder', fr: 'Fondateur', tr: 'Kurucu', es: 'Fundador', de: 'Gründer' },
  'Full-Stack Developer': { key: 'erpFullStackDeveloper', fr: 'Développeur full-stack', tr: 'Full-Stack Geliştirici', es: 'Desarrollador full-stack', de: 'Full-Stack-Entwickler' },
  'IFCx Specialist': { key: 'erpIfcxSpecialist', fr: 'Spécialiste IFCx', tr: 'IFCx Uzmanı', es: 'Especialista en IFCx', de: 'IFCx-Spezialist' },
  'Junior Prompt Engineer': { key: 'erpJuniorPromptEngineer', fr: 'Ingénieur prompt junior', tr: 'Junior Prompt Mühendisi', es: 'Ingeniero de prompts júnior', de: 'Junior-Prompt-Ingenieur' },
  'Junior Software Engineer': { key: 'erpJuniorSoftwareEngineer', fr: 'Ingénieur logiciel junior', tr: 'Junior Yazılım Mühendisi', es: 'Ingeniero de software júnior', de: 'Junior-Softwareingenieur' },
  'Junior SuperCloud Consultant': { key: 'erpJuniorSupercloudConsultant', fr: 'Consultant SuperCloud junior', tr: 'Junior SuperCloud Danışmanı', es: 'Consultor júnior de SuperCloud', de: 'Junior-Berater SuperCloud' },
  Locatiemanager: { key: 'erpLocationManager', nl: 'Location Manager', en: 'Location Manager', fr: 'Responsable de site', tr: 'Lokasyon Müdürü', es: 'Responsable de sede', de: 'Standortleiter' },
  'Medior Software Engineer': { key: 'erpMediorSoftwareEngineer', fr: 'Ingénieur logiciel confirmé', tr: 'Orta Düzey Yazılım Mühendisi', es: 'Ingeniero de software de nivel medio', de: 'Softwareingenieur (Medior)' },
  'Operations Manager': { key: 'erpOperationsManager', fr: 'Responsable des opérations', tr: 'Operasyon Müdürü', es: 'Director de operaciones', de: 'Operations Manager' },
  'Quality & Security Manager': { key: 'erpQualitySecurityManager', fr: 'Responsable qualité et sécurité', tr: 'Kalite ve Güvenlik Müdürü', es: 'Responsable de calidad y seguridad', de: 'Qualitäts- und Sicherheitsmanager' },
  'Sales directeur': { key: 'erpSalesDirector', nl: 'Sales Director', en: 'Sales Director', fr: 'Directeur commercial', tr: 'Satış Direktörü', es: 'Director de ventas', de: 'Vertriebsleiter' },
  'Senior Software Engineer': { key: 'erpSeniorSoftwareEngineer', fr: 'Ingénieur logiciel senior', tr: 'Kıdemli Yazılım Mühendisi', es: 'Ingeniero de software sénior', de: 'Senior-Softwareingenieur' },
  'Software Developer': { key: 'erpSoftwareDeveloper', fr: 'Développeur logiciel', tr: 'Yazılım Geliştirici', es: 'Desarrollador de software', de: 'Softwareentwickler' },
  'Software Engineer': { key: 'erpSoftwareEngineer', fr: 'Ingénieur logiciel', tr: 'Yazılım Mühendisi', es: 'Ingeniero de software', de: 'Softwareingenieur' },
  'Strategisch adviseur directie': { key: 'erpStrategicAdvisor', nl: 'Strategic Advisor to the Board', en: 'Strategic Advisor to the Board', fr: 'Conseiller stratégique de la direction', tr: 'Yönetim Stratejik Danışmanı', es: 'Asesor estratégico de la dirección', de: 'Strategischer Berater der Geschäftsleitung' },
  Stagiair: { key: 'erpIntern', en: 'Intern', fr: 'Stagiaire', tr: 'Stajyer', es: 'Becario', de: 'Praktikant' },
};

const read = (rel) => fs.readFileSync(path.join(ROOT, rel), 'utf8');
const readJson = (rel) => JSON.parse(read(rel));
const slugify = (name) => name.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const text = (value) => (typeof value === 'string' ? value.trim() : '');
const unescapeHtml = (s) => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&amp;/g, '&');
const escapeHtml = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

const CARD = /<article class="member-card">[\s\S]*?<\/article>/g;
const cardsIn = (html) => html.match(CARD) || [];
const nameOn = (card) => unescapeHtml(/<h3 class="member-name">([^<]*)<\/h3>/.exec(card)[1]).trim();
const photoOn = (card) => (/<img src="\/(shared\/assets\/team\/[^"]+)"/.exec(card) || [])[1];
const bioKeyOn = (card) => (/data-i18n="bio\.([^"]+)"/.exec(card) || [])[1];

const roleText = (titles, lang) => titles.map((t) => escapeHtml((TITLES[t] || {})[lang || 'nl'] || t)).join(' &amp; ');
const LINKEDIN = /^https:\/\/([a-z]+\.)?linkedin\.com\/[^\s"<>]+$/;
const LINKEDIN_ICON = '<svg class="ico" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 01-2.063-2.065 2.064 2.064 0 112.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg>';

/** Een kaartje met alleen een naam en initialen; functie, foto en link volgen daarna. */
function emptyCard(name) {
  const parts = name.split(/\s+/);
  const initials = (parts[0][0] + (parts.length > 1 ? parts[parts.length - 1][0] : '')).toUpperCase();
  return `<article class="member-card">
          <div class="member-avatar initials" aria-hidden="true">${escapeHtml(initials)}</div>
          <h3 class="member-name">${escapeHtml(name)}</h3>
        </article>`;
}

function imageExtension(buf) {
  if (buf[0] === 0xff && buf[1] === 0xd8) return 'jpg';
  if (buf.subarray(1, 4).toString('latin1') === 'PNG') return 'png';
  if (buf.subarray(8, 12).toString('latin1') === 'WEBP') return 'webp';
  return null;
}

async function erp(pathname) {
  const res = await fetch(new URL(pathname, ERP), { signal: AbortSignal.timeout(30_000) });
  if (!res.ok) throw new Error(`ERP gaf ${res.status} op ${pathname}`);
  return res;
}

async function fetchTeam() {
  const message = (await (await erp('/api/method/website_team?site=foundation')).json()).message || {};
  if (!Array.isArray(message.team) || !message.team.length) throw new Error('de ERP gaf geen teamlijst terug');
  // Een ERP die ?site= niet kent, geeft stil de lijst voor de Studio-site. Noemt het
  // antwoord de site niet zelf, dan verraadt een gelijke lijst dat.
  if (message.site ? message.site !== 'foundation' : !FORCE) {
    const studio = (await (await erp('/api/method/website_team')).json()).message;
    if (message.site || JSON.stringify(studio.team) === JSON.stringify(message.team)) {
      throw new Error('de ERP gaf de lijst voor de Studio-site, niet die voor de Foundation. Klopt het toch, gebruik dan --toch');
    }
  }
  return message.team.map((m) => {
    const name = text(m.naam);
    if (!name) throw new Error('medewerker zonder naam in de ERP');
    const own = text(m.titel).split(',').map((t) => t.trim()).filter(Boolean);
    const titles = own.length ? own : [...new Set((m.functies || []).map(text).filter(Boolean))];
    return { name, titles, linkedin: text(m.linkedin), image: text(m.foto) };
  });
}

/** Andere pagina's dan de teampagina's zelf waar een foto op staat, zoals de presentatie. */
function otherPagesWith(rel) {
  try {
    const own = PAGES.flatMap((p) => [`:!${p.html}`, `:!*/${p.html}`]);
    return execFileSync('git', ['grep', '-lF', rel, '--', '*.html', ...own], { cwd: ROOT, encoding: 'utf8' }).trim().split('\n');
  } catch (err) {
    if (err.status === 1) return []; // niets gevonden
    throw err;
  }
}

async function main() {
  const team = await fetchTeam();
  const state = fs.existsSync(path.join(ROOT, STATE)) ? readJson(STATE) : {};
  const changes = new Set();
  const notes = new Set();
  const writes = []; // pas schrijven als alles gelukt is
  const dropped = new Set(); // foto's die van een kaartje verdwijnen
  const photos = new Map(); // naam -> { hash, buf, rel } of null

  const pages = PAGES.map((page) => {
    const source = read(page.html).replace(/\r\n/g, '\n');
    const start = source.indexOf('data-i18n="team.studio.heading"');
    const end = source.indexOf('data-i18n="team.community.heading"');
    const block = source.slice(start, end);
    const cards = new Map(cardsIn(block).map((card) => [nameOn(card), card]));
    if (start < 0 || end < start || !cards.size) throw new Error(`${page.html}: blok met ontwikkelaars niet gevonden`);
    return { ...page, source, start, end, block, cards };
  });

  const elsewhere = new Set(pages.flatMap((p) => cardsIn(p.source.slice(0, p.start) + p.source.slice(p.end)).map(nameOn)));
  const people = team.filter((p) => !elsewhere.has(p.name));
  for (const p of team) if (elsewhere.has(p.name)) notes.add(`${p.name}: staat al bij het bestuur of de community, dus niet nog eens in dit blok`);

  for (const page of pages) {
    const staying = people.filter((p) => page.cards.has(p.name)).length;
    if (staying < page.cards.size / 2 && !FORCE) {
      throw new Error(`maar ${staying} van de ${page.cards.size} mensen op ${page.html} komen terug; dat lijkt een fout in de ERP. Klopt het toch, gebruik dan --toch`);
    }
  }

  for (const { name, image } of people) {
    photos.set(name, null);
    if (!image) continue;
    if (!image.startsWith('/files/') || image.includes('..')) { notes.add(`${name}: foto overgeslagen, die is niet openbaar`); continue; }
    const buf = Buffer.from(await (await erp(encodeURI(image))).arrayBuffer());
    const ext = imageExtension(buf);
    if (!ext) { notes.add(`${name}: de ERP-foto is geen jpg, png of webp`); continue; }
    const hash = crypto.createHash('sha256').update(buf).digest('hex').slice(0, 8);
    photos.set(name, { hash, buf, rel: `${PHOTO_DIR}/${slugify(name)}-${hash}.${ext}` });
  }

  function cardFor(person, existing) {
    const { name, titles, linkedin } = person;
    let card = existing || emptyCard(name);

    const unknown = titles.filter((t) => !TITLES[t]);
    if (!titles.length) notes.add(`${name}: geen functie ingevuld in de ERP`);
    if (unknown.length) notes.add(`${name}: "${unknown.join('", "')}" staat nog niet in TITLES (vertalingen nodig)${existing ? '' : '; staat nu onvertaald op de site'}`);
    if (titles.length && !(unknown.length && existing)) {
      const key = unknown.length ? '' : ` data-i18n="role.${titles.map((t) => TITLES[t].key).join('_')}"`;
      const role = `<p class="member-role"${key}>${roleText(titles)}</p>`;
      const next = /<p class="member-role"/.test(card)
        ? card.replace(/<p class="member-role"[^>]*>[^<]*<\/p>/, () => role)
        : card.replace('</h3>', () => `</h3>\n          ${role}`);
      if (existing && next !== card) changes.add(`~ ${name}: functie wordt ${titles.join(' & ')}`);
      card = next;
    }

    const photo = photos.get(name);
    if (photo && !(existing && state[name] === photo.hash)) {
      if (existing && photoOn(card) !== photo.rel) dropped.add(photoOn(card));
      card = card.replace(/<div class="member-avatar[^>]*>[\s\S]*?<\/div>/, () => `<div class="member-avatar"><img src="/${photo.rel}" alt="${escapeHtml(name)}" width="112" height="112"></div>`);
      if (existing) changes.add(`~ ${name}: nieuwe foto`);
    }
    if (!photo && !photoOn(card)) notes.add(`${name}: geen foto, de initialen staan er`);

    if (linkedin && !LINKEDIN.test(linkedin)) notes.add(`${name}: LinkedIn-adres overgeslagen (${linkedin})`);
    else if (linkedin) {
      const link = `<a class="member-link" href="${escapeHtml(linkedin)}" target="_blank" rel="noopener">${LINKEDIN_ICON}LinkedIn</a>`;
      const next = /<a class="member-link"/.test(card)
        ? card.replace(/<a class="member-link"[\s\S]*?<\/a>/, () => link)
        : card.replace(/\s*<\/article>$/, () => `\n          ${link}\n        </article>`);
      if (existing && next !== card) changes.add(`~ ${name}: LinkedIn wordt ${linkedin}`);
      card = next;
    }
    return card;
  }

  for (const page of pages) {
    const cards = people.map((p) => cardFor(p, page.cards.get(p.name)));
    for (const p of people) if (!page.cards.has(p.name)) changes.add(`+ ${p.name} (${p.titles.join(' & ') || 'geen functie'})`);
    const gone = [...page.cards].filter(([name]) => !people.some((p) => p.name === name));
    for (const [name, card] of gone) {
      changes.add(`- ${name}`);
      dropped.add(photoOn(card));
    }
    const order = (names) => names.filter((n) => page.cards.has(n) && people.some((p) => p.name === n)).join();
    if (order([...page.cards.keys()]) !== order(people.map((p) => p.name))) changes.add('~ volgorde zoals in de ERP');

    const first = page.block.indexOf('<article class="member-card">');
    const last = page.block.lastIndexOf('</article>') + '</article>'.length;
    const html = page.source.slice(0, page.start) + page.block.slice(0, first) + cards.join('\n        ') + page.block.slice(last) + page.source.slice(page.end);
    writes.push([page.html, html]);

    const goneBios = gone.map(([, card]) => bioKeyOn(card)).filter((key) => key && !html.includes(`data-i18n="bio.${key}"`));
    const roles = new Map(); // vertaalsleutel -> functies
    for (const { titles } of people) if (titles.length && titles.every((t) => TITLES[t])) roles.set(titles.map((t) => TITLES[t].key).join('_'), titles);

    for (const lang of ['', 'fr', 'tr', 'es', 'de']) {
      const rel = `shared/translations/${page.slug}${lang ? `.${lang}` : ''}.json`;
      const json = readJson(rel);
      const old = json.role;
      // Een kaartje met een titel die nog niet in TITLES staat, houdt zijn oude sleutel.
      json.role = Object.fromEntries(Object.entries(old).filter(([key]) => !key.startsWith('erp')));
      const used = Object.keys(old).filter((key) => key.startsWith('erp') && html.includes(`data-i18n="role.${key}"`));
      for (const key of [...new Set([...used, ...roles.keys()])].sort()) json.role[key] = roles.has(key) ? roleText(roles.get(key), lang || 'en') : old[key];
      for (const key of goneBios) if (json.bio) delete json.bio[key];
      writes.push([rel, `${JSON.stringify(json, null, 2)}\n`]);
    }
  }

  const nextState = {};
  for (const { name } of [...people].sort((a, b) => (a.name < b.name ? -1 : 1))) {
    const hash = photos.get(name) ? photos.get(name).hash : state[name];
    if (hash) nextState[name] = hash;
  }
  writes.push([STATE, `${JSON.stringify(nextState, null, 2)}\n`]);

  for (const rel of dropped) {
    if (!rel) continue;
    const others = otherPagesWith(rel);
    if (others.length) notes.add(`${rel} blijft staan, wordt nog gebruikt op ${others.join(', ')}`);
    else if (!CHECK) fs.rmSync(path.join(ROOT, rel), { force: true });
  }
  if (!CHECK) {
    for (const [name, photo] of photos) if (photo && state[name] !== photo.hash) fs.writeFileSync(path.join(ROOT, photo.rel), photo.buf);
    // Alleen schrijven wat echt verandert, met de regeleinden die het bestand al had.
    for (const [rel, next] of writes) {
      const raw = read(rel);
      const out = raw.includes('\r\n') ? next.replace(/\n/g, '\r\n') : next;
      if (out !== raw) fs.writeFileSync(path.join(ROOT, rel), out);
    }
  }

  console.log(changes.size ? `${CHECK ? 'Verschillen' : 'Bijgewerkt'}:\n  ${[...changes].join('\n  ')}` : 'Het team is gelijk aan de ERP.');
  if (notes.size) console.log(`Let op:\n  ${[...notes].join('\n  ')}`);
}

main().catch((err) => { console.error(`Team niet bijgewerkt: ${err.message}`); process.exitCode = 1; });
