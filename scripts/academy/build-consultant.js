#!/usr/bin/env node
/*
 * Bouwt de lespagina's van de opleiding OpenAEC Consultant, in het Nederlands en het Engels.
 *
 * Bron: scripts/academy/consultant/<slug>.html (Nederlands) en scripts/academy/consultant/en/<slug>.html (Engels),
 * een fragment met bovenaan
 *   <!--meta { ...json... } -->
 * daarna de les (een of meer <article class="cu-lesson" id="les-N" data-readable>),
 * dan de regel <!--examen--> en daarna de examenvragen (fieldset.pq-q en div.ex-open).
 *
 * Elk deel (article#les-N) heeft direct onder zijn tijdregel een leskaart:
 *   <!--leskaart {
 *     "doelen": ["na dit deel kun je ..."],          leerdoelen, als werkwoord ("uitleggen wat ...")
 *     "weten": ["begrip", ...],                        de begrippen die je moet kennen
 *     "opdracht": "stap 3",                            (niet verplicht) welk deel van de opdracht hierbij hoort
 *     "check": [{ "vraag": "...", "keuzes": { "a": "...", "b": "...", "c": "...", "d": "..." },
 *                 "juist": "b", "uitleg": "..." }]      3 of 4 vragen, meteen nagekeken
 *   } -->
 * De build zet de leskaart bovenaan het deel en de check onderaan.
 *
 * Uitvoer: academy/consultant/<slug>/index.html en <slug>/examen/index.html, het overzicht en academy/mijn/,
 * en hetzelfde onder en/ voor elke dag die een Engels fragment heeft.
 * Gebruik: node scripts/academy/build-consultant.js [slug ...] [--sleutels <bestand>]
 */
'use strict';
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..', '..');
const SRC = path.join(__dirname, 'consultant');
const V = '20261210a';
// De certificaten en welke examens onder toezicht gaan: de dagen van een certificaat en het eindexamen. De rest maak je
// zelfstandig, zodat de opleiding vaart houdt. De cloud leest dezelfde lijst uit het opleidingsbestand.
const CERTIFICATEN = [
  { id: 'erpnext', naam: 'ERPNext-consultant', naam_en: 'ERPNext consultant', dagen: ['erp-en-erpnext', 'erpnext-inrichten', 'eindexamen'] },
  { id: 'supercloud', naam: 'SuperCloud-consultant', naam_en: 'SuperCloud consultant', dagen: ['openaec-apps-en-supercloud', 'supercloud-inrichten', 'eindexamen'] }
];
const PROEVE = 'eindexamen';
const TOEZICHT = new Set([...CERTIFICATEN.flatMap(c => c.dagen), PROEVE]);
const esc = s => String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
const lees = p => fs.readFileSync(p, 'utf8').replace(/\r\n/g, '\n');

const args = process.argv.slice(2);
// --sleutels <bestand>: schrijf de antwoordsleutels en de vragen voor de cloud (openaec_cloud/academy/consultant.json).
// De sleutels staan niet in de gebouwde examenpagina's: de cloud kijkt de examens na.
const si = args.indexOf('--sleutels');
const sleutelBestand = si >= 0 ? args[si + 1] : '';
const only = si >= 0 ? args.filter((a, i) => i !== si && i !== si + 1) : args;

const PLAN = JSON.parse(lees(path.join(SRC, '_plan.json')));
const DAYS = PLAN.days.map((d, i) => ({ ...d, dayNr: i + 1 }));
const bySlug = Object.fromEntries(DAYS.map(d => [d.slug, d]));

/* ---------- Teksten per taal ---------- */
const T = {
  nl: {
    locale: 'nl_NL',
    opleiding: 'Opleiding OpenAEC Consultant',
    dag: (n, t) => `Dag ${n}: ${t}`,
    weekDag: (w, d) => `week ${w}, dag ${d}`,
    tijd: 'Tijd', leer: 'Je leert', doe: 'Je doet zelf', toets: 'Toetsing',
    toetsTekst: 'Na elk deel een korte check met meteen de uitslag. Aan het eind van de dag het examen: meerkeuzevragen en een paar open vragen, die een assessor nakijkt. En de opdracht van de dag.',
    niveau: 'Niveau', niveauAria: 'Niveau en voorlezen', basis: 'Basis', verdieping: 'Verdieping', expert: 'Expert', voorlezen: 'Lees voor',
    leskaart: n => `Leskaart deel ${n}`,
    doelen: 'Leerdoelen', na: 'Na dit deel kun je:', weten: 'Wat je moet weten', hoeToets: 'Zo toetsen we het',
    lkCheck: q => `De check onderaan dit deel: ${q} vragen, meteen nagekeken`,
    lkExamen: 'Het dagexamen aan het eind van de dag',
    lkOpdracht: 'De opdracht:',
    check: n => `Check: deel ${n}`,
    checkIntro: 'Kijk of je de kern van dit deel te pakken hebt. De check telt niet mee voor je examen; je mag hem zo vaak doen als je wilt.',
    kijkNa: 'Kijk na', opnieuw: 'Opnieuw',
    examen: 'Examen',
    examenKaart: 'Maak het examen aan het eind van de dag, als je alle delen en de checks hebt gedaan. Het examen staat op een eigen pagina, zonder de les erbij. Je hebt 75% van de meerkeuzevragen goed nodig; de open vragen kijkt een assessor na.',
    nogNiet: 'Nog niet gedaan.', naarExamen: 'Naar het examen',
    naarOpleiding: 'Naar de opleiding', naarOverzicht: 'Naar het overzicht',
    examenTitel: (n, t) => `Examen dag ${n}: ${t}`,
    examenDesc: (n, t) => `Examen bij dag ${n} van de opleiding OpenAEC Consultant: ${t}.`,
    terugLes: 'Terug naar de les',
    examenPill: (w, d) => `Examen · week ${w}, dag ${d}`,
    login: base => `Het examen maak je met je OpenAEC-account. Zo komt het bij een assessor terecht en zie je je voortgang op <a href="${base}/academy/mijn/">Mijn opleiding</a>.`,
    dicht: p => `Dit examen gaat open als je het examen van <strong>dag ${p}</strong> hebt ingeleverd. Zo doe je de opleiding in de goede volgorde.`,
    naarVorig: n => `Naar het examen van dag ${n}`,
    regels: 'Je hebt 75% van de meerkeuzevragen goed nodig. De open vragen kijkt een assessor van OpenAEC na; pas na een voldoende van de assessor is de dag gehaald. Het examen van de volgende dag gaat al open zodra je dit examen hebt ingeleverd.',
    regel1: 'Het examen opent op <strong>volledig scherm</strong>. Verlaat je het scherm of wissel je van venster, dan wordt dat genoteerd en ziet de assessor het.',
    regel2: 'Je maakt het examen <strong>zelfstandig</strong>, zonder hulpmiddelen: geen AI, geen zoekmachine, geen aantekeningen.',
    regel2Toezicht: 'Dit examen maak je <strong>onder toezicht</strong> van een toezichthouder van OpenAEC, ter plekke of op afstand met beeld. Geen AI, geen zoekmachine, geen aantekeningen. Na afloop verklaart de toezichthouder dat je het examen zelf hebt gemaakt; pas dan kan een assessor een voldoende geven.',
    toezichtCode: 'Toezichtcode',
    toezichtUitleg: 'Je toezichthouder geeft je de code als het examen begint.',
    regel3: 'Open vragen <strong>typ je zelf</strong>. Plakken kan niet.',
    start: 'Start het examen', inleveren: 'Examen inleveren', feedback: 'Feedback van de assessor',
    naarMijn: 'Naar Mijn opleiding', opnieuwExamen: 'Examen opnieuw doen',
    nogInVoorbereiding: 'In voorbereiding',
  },
  en: {
    locale: 'en_GB',
    opleiding: 'OpenAEC Consultant training',
    dag: (n, t) => `Day ${n}: ${t}`,
    weekDag: (w, d) => `week ${w}, day ${d}`,
    tijd: 'Time', leer: 'You learn', doe: 'You do', toets: 'Assessment',
    toetsTekst: 'After each part a short check with the result straight away. At the end of the day the exam: multiple-choice questions and a few open questions, marked by an assessor. And the assignment of the day.',
    niveau: 'Level', niveauAria: 'Level and reading aloud', basis: 'Basic', verdieping: 'In depth', expert: 'Expert', voorlezen: 'Read aloud',
    leskaart: n => `Lesson card part ${n}`,
    doelen: 'Learning goals', na: 'After this part you can:', weten: 'What you need to know', hoeToets: 'How we test it',
    lkCheck: q => `The check at the end of this part: ${q} questions, marked straight away`,
    lkExamen: 'The day exam at the end of the day',
    lkOpdracht: 'The assignment:',
    check: n => `Check: part ${n}`,
    checkIntro: 'See whether you have grasped the core of this part. The check does not count towards your exam; you can take it as often as you like.',
    kijkNa: 'Check answers', opnieuw: 'Try again',
    examen: 'Exam',
    examenKaart: 'Take the exam at the end of the day, once you have done all parts and the checks. The exam is on a page of its own, without the lesson. You need 75% of the multiple-choice questions right; an assessor marks the open questions.',
    nogNiet: 'Not done yet.', naarExamen: 'Go to the exam',
    naarOpleiding: 'Back to the training', naarOverzicht: 'Back to the overview',
    examenTitel: (n, t) => `Exam day ${n}: ${t}`,
    examenDesc: (n, t) => `Exam for day ${n} of the OpenAEC Consultant training: ${t}.`,
    terugLes: 'Back to the lesson',
    examenPill: (w, d) => `Exam · week ${w}, day ${d}`,
    login: base => `You take the exam with your OpenAEC account. That way it reaches an assessor and you see your progress on <a href="${base}/academy/mijn/">My training</a>.`,
    dicht: p => `This exam opens once you have handed in the exam of <strong>day ${p}</strong>. That way you follow the training in the right order.`,
    naarVorig: n => `Go to the exam of day ${n}`,
    regels: 'You need 75% of the multiple-choice questions right. An OpenAEC assessor marks the open questions; the day only counts as passed after a pass from the assessor. The exam of the next day opens as soon as you have handed in this one.',
    regel1: 'The exam opens in <strong>full screen</strong>. If you leave the screen or switch windows, that is recorded and the assessor sees it.',
    regel2: 'You take the exam <strong>on your own</strong>, without aids: no AI, no search engine, no notes.',
    regel2Toezicht: 'You take this exam <strong>under supervision</strong> of an OpenAEC invigilator, in person or remotely on camera. No AI, no search engine, no notes. Afterwards the invigilator declares that you did the exam yourself; only then can an assessor give a pass.',
    toezichtCode: 'Supervision code',
    toezichtUitleg: 'Your invigilator gives you the code when the exam starts.',
    regel3: 'You <strong>type</strong> open answers yourself. Pasting is not possible.',
    start: 'Start the exam', inleveren: 'Hand in the exam', feedback: 'Feedback from the assessor',
    naarMijn: 'Go to My training', opnieuwExamen: 'Take the exam again',
    nogInVoorbereiding: 'In preparation',
  }
};
const dagTitel = (d, lang) => (lang === 'en' && d.title_en) || d.title;
const dagDesc = (d, lang) => (lang === 'en' && d.desc_en) || d.desc;

/* ---------- Navigatie en voettekst ---------- */
// Nederlands: de vaste delen in scripts/academy/consultant. Engels: de statisch vertaalde navigatie en voettekst van
// een bestaande Engelse pagina, zodat die precies gelijk lopen met de rest van /en/.
const DELEN = {
  nl: { nav: lees(path.join(SRC, '_nav.part')), footer: lees(path.join(SRC, '_footer.part')) },
  en: (() => {
    const bron = lees(path.join(ROOT, 'en', 'academy', 'open-fem-studio', 'index.html'));
    const nav = bron.match(/ *<div id="shared-nav"><!-- nav:start -->[\s\S]*?<!-- nav:end --><\/div>\n<script src="\/shared\/nav\.js[^\n]*\n<script src="\/shared\/feedback\.js[^\n]*\n/);
    const footer = bron.match(/ *<div id="shared-footer"><!-- footer:start -->[\s\S]*?<!-- footer:end --><\/div>\n/);
    if (!nav || !footer) throw new Error('en/academy/open-fem-studio: navigatie of voettekst niet gevonden');
    return { nav: nav[0], footer: footer[0] };
  })()
};
// De taalknoppen: alleen Nederlands en Engels, als links naar dezelfde pagina in de andere taal.
function metTalen(nav, lang, nlPad, enPad) {
  const knop = (l, href) => `        <a class="lang-btn${l === lang ? ' active' : ''}" data-lang="${l}" href="${href}" hreflang="${l}">${l.toUpperCase()}</a>`;
  const talen = `<div class="lang-switcher">\n${knop('nl', nlPad)}${enPad ? '\n' + knop('en', enPad) : ''}\n      </div>`;
  const uit = nav.replace(/<div class="lang-switcher">[\s\S]*?<\/div>/, talen);
  if (uit === nav) throw new Error('geen taalkeuze in de navigatie');
  return uit;
}
// Op een Nederlandse pagina met een Engelse versie: wie Engels (of geen keuze, dan is Engels de standaard van de site)
// heeft, gaat naar de Engelse versie. Een gekozen NL blijft hier.
const naarEngels = enPad => enPad
  ? `\n  <script>try{if((localStorage.getItem('openaec-lang')||'en')!=='nl')location.replace(${JSON.stringify(enPad)}+location.search+location.hash)}catch(e){}</script>`
  : '';
const alternatief = (nlPad, enPad) => enPad
  ? `\n  <link rel="alternate" hreflang="nl" href="https://open-aec.com${nlPad}">\n  <link rel="alternate" hreflang="en" href="https://open-aec.com${enPad}">\n  <link rel="alternate" hreflang="x-default" href="https://open-aec.com${enPad}">`
  : '';

/* ---------- Fragmenten lezen ---------- */
function leesFragmenten(dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir).filter(f => f.endsWith('.html') && !f.startsWith('_')).map(f => {
    const raw = lees(path.join(dir, f));
    const m = raw.match(/^<!--meta\s*([\s\S]*?)-->\n?/);
    if (!m) throw new Error(f + ': geen <!--meta--> bovenaan');
    const meta = JSON.parse(m[1]);
    const body = raw.slice(m[0].length);
    const [lesson, exam] = body.split(/\n?<!--examen-->\n?/);
    if (!exam) throw new Error(f + ': geen <!--examen--> gevonden');
    const d = bySlug[meta.slug];
    if (!d) throw new Error(meta.slug + ': staat niet in _plan.json');
    Object.assign(meta, { week: d.week, dayNr: d.dayNr, day: d.dayNr });
    return { meta, lesson, exam };
  }).sort((a, b) => a.meta.dayNr - b.meta.dayNr);
}
const TALEN = {
  nl: { fragmenten: leesFragmenten(SRC), base: '', out: path.join(ROOT, 'academy', 'consultant') },
  en: { fragmenten: leesFragmenten(path.join(SRC, 'en')), base: '/en', out: path.join(ROOT, 'en', 'academy', 'consultant') }
};
for (const lang of Object.keys(TALEN)) {
  TALEN[lang].built = new Set(TALEN[lang].fragmenten.map(x => x.meta.slug));
}
// Een Engelse dag moet dezelfde examens hebben als de Nederlandse: de cloud kijkt beide na met dezelfde sleutels.
for (const { meta, exam } of TALEN.en.fragmenten) {
  const nl = TALEN.nl.fragmenten.find(x => x.meta.slug === meta.slug);
  if (!nl) throw new Error('en/' + meta.slug + ': geen Nederlandse versie');
  const sleutels = e => [...e.matchAll(/class="pq-q" data-answer="([a-d])"/g)].map(m => m[1]).join('');
  const open = e => (e.match(/class="ex-open"/g) || []).length;
  if (sleutels(exam) !== sleutels(nl.exam) || open(exam) !== open(nl.exam)) {
    throw new Error('en/' + meta.slug + ': de examenvragen lopen niet gelijk met de Nederlandse (sleutels of aantal open vragen)');
  }
}

/* ---------- Leskaart en check per deel ---------- */
function delenVan(lesson, slug, lang) {
  const t = T[lang];
  const delen = [];
  const html = lesson.replace(/<article class="cu-lesson" id="les-(\d+)"([^>]*)>([\s\S]*?)<\/article>/g, (geheel, nr, attr, inhoud) => {
    const m = inhoud.match(/\n?[ \t]*<!--leskaart\s*([\s\S]*?)-->/);
    if (!m) return geheel;
    let lk;
    try { lk = JSON.parse(m[1]); } catch (e) { throw new Error(`${lang}/${slug} deel ${nr}: leskaart is geen geldige JSON (${e.message})`); }
    for (const veld of ['doelen', 'weten', 'check']) {
      if (!Array.isArray(lk[veld]) || !lk[veld].length) throw new Error(`${lang}/${slug} deel ${nr}: leskaart mist "${veld}"`);
    }
    lk.check.forEach((q, i) => {
      if (!q.vraag || !q.keuzes || !q.keuzes[q.juist] || Object.keys(q.keuzes).length < 3) {
        throw new Error(`${lang}/${slug} deel ${nr}: checkvraag ${i + 1} is niet compleet`);
      }
    });
    delen.push({ deel: Number(nr), vragen: lk.check.length, juist: lk.check.map(q => q.juist).join('') });
    const kaart = `
  <aside class="lk" aria-label="${esc(t.leskaart(nr))}">
    <div class="lk-col"><p class="lk-kop">${t.doelen}</p><p class="lk-sub">${t.na}</p><ul>${lk.doelen.map(d => `<li>${d}</li>`).join('')}</ul></div>
    <div class="lk-col"><p class="lk-kop">${t.weten}</p><ul class="lk-begrippen">${lk.weten.map(w => `<li>${w}</li>`).join('')}</ul></div>
    <div class="lk-col"><p class="lk-kop">${t.hoeToets}</p><ul class="lk-toets"><li data-ck-status="${nr}">${t.lkCheck(lk.check.length)}</li><li>${t.lkExamen}</li>${lk.opdracht ? `<li>${t.lkOpdracht} ${lk.opdracht}</li>` : ''}</ul></div>
  </aside>`;
    const vragen = lk.check.map((q, i) => `    <fieldset class="ck-q" data-answer="${q.juist}">
      <legend>${i + 1}. ${q.vraag}</legend>
${Object.entries(q.keuzes).map(([k, v]) => `      <label><input type="radio" name="ck-${nr}-${i + 1}" value="${k}"><span>${v}</span></label>`).join('\n')}
${q.uitleg ? `      <p class="ck-uitleg" hidden>${q.uitleg}</p>\n` : ''}    </fieldset>`).join('\n');
    const check = `
  <section class="ck" data-check="${slug}" data-deel="${nr}" aria-labelledby="ck-${nr}">
    <h3 id="ck-${nr}">${t.check(nr)}</h3>
    <p class="ck-intro">${t.checkIntro}</p>
${vragen}
    <div class="ck-acties"><button type="button" class="btn btn-primary" data-ck-kijk>${t.kijkNa}</button> <button type="button" class="btn btn-ghost" data-ck-opnieuw hidden>${t.opnieuw}</button></div>
    <p class="ck-uitslag" data-ck-uitslag aria-live="polite"></p>
  </section>
`;
    const nieuw = inhoud.replace(m[0], kaart).replace(/\s*$/, '\n') + check;
    return `<article class="cu-lesson" id="les-${nr}"${attr}>${nieuw}</article>`;
  });
  return { html, delen };
}

/* ---------- De verdeling van de vier weken ---------- */
// Waar de aandacht heen gaat: de minuten per deel (uit de tijdregel in de les), opgeteld per onderwerp volgens
// _verdeling.json. Zo blijft de opleiding vier weken, ook als er stof bij komt.
const VERD = JSON.parse(lees(path.join(SRC, '_verdeling.json')));
const SPEED = JSON.parse(lees(path.join(SRC, '_speed.json')));
let VERDELING = null;
function minutenUit(tekst) {
  const m = /(\d+)(?:,(\d))? (minuten|uur)/.exec(tekst || '');
  return m ? (m[3] === 'uur' ? Number(`${m[1]}.${m[2] || 0}`) * 60 : Number(m[1])) : 0;
}
function verdeling(fragmenten) {
  const som = {}, dagen = {};
  const tel = (slug, deel, min) => {
    const ow = (VERD.delen[slug] || {})[deel] || (VERD.delen[slug] || {})['*'];
    if (!VERD.onderwerpen.some(o => o.id === ow)) throw new Error(`_verdeling.json: ${slug} deel ${deel} heeft geen onderwerp`);
    som[ow] = (som[ow] || 0) + min;
    dagen[slug] = (dagen[slug] || 0) + min;
  };
  for (const { meta, lesson } of fragmenten) {
    for (const m of lesson.matchAll(/<article class="cu-lesson" id="(les-(\d+)|opdracht)"[^>]*>([\s\S]*?)<\/article>/g)) {
      const deel = m[2] || 'opdracht';
      const tijd = minutenUit((m[3].match(/<p class="cu-time">([\s\S]*?)<\/p>/) || [])[1]);
      const min = VERD.minuten[`${meta.slug}/${deel}`] || tijd || (deel === 'opdracht' ? VERD.opdracht : 0);
      if (!min) throw new Error(`${meta.slug} deel ${deel}: geen tijd in de regel cu-time`);
      tel(meta.slug, deel, min);
    }
    tel(meta.slug, 'examen', VERD.minuten[`${meta.slug}/examen`] || VERD.examen);
  }
  const totaal = Object.values(som).reduce((a, b) => a + b, 0);
  const rijen = VERD.onderwerpen.map(o => ({ ...o, min: som[o.id] || 0, pct: (som[o.id] || 0) / totaal * 100 }));
  console.log(`Verdeling: ${(totaal / 60).toFixed(1)} van de ${VERD.uren} uur`);
  for (const r of rijen) {
    const af = r.pct - r.doel;
    console.log(`  ${r.nl.padEnd(34)} ${(r.min / 60).toFixed(1).padStart(5)} uur  ${r.pct.toFixed(1).padStart(5)}%  doel ${r.doel}%${Math.abs(af) > VERD.marge ? '  <-- wijkt af' : ''}`);
  }
  for (const [slug, min] of Object.entries(dagen)) if (min > 510 && slug !== 'eindexamen') console.log(`  let op: ${slug} duurt ${(min / 60).toFixed(1)} uur`);
  if (totaal > VERD.uren * 60) throw new Error(`De opleiding duurt ${(totaal / 60).toFixed(1)} uur en past niet meer in vier weken (${VERD.uren} uur). Kort iets in of verschuif het naar een speedcursus.`);
  return { totaal, rijen };
}
function verdelingHtml(lang) {
  const nl = lang === 'nl';
  const uur = m => (Math.round(m / 30) / 2).toLocaleString(nl ? 'nl-NL' : 'en-GB');
  const max = Math.max(...VERDELING.rijen.map(r => r.pct));
  const rijen = [...VERDELING.rijen].sort((a, b) => b.min - a.min).map(r => `        <li><span class="vd-naam">${nl ? r.nl : r.en}</span><span class="vd-balk" aria-hidden="true"><i style="width:${(r.pct / max * 100).toFixed(1)}%"></i></span><span class="vd-uur">${uur(r.min)} ${nl ? 'uur' : 'hours'} · ${Math.max(1, Math.round(r.pct))}%</span></li>`).join('\n');
  return `
      <h2 id="verdeling">${nl ? 'Waar gaan je vier weken heen?' : 'Where do your four weeks go?'}</h2>
      <p>${nl ? `De hele opleiding is ongeveer ${Math.round(VERDELING.totaal / 60)} uur: lessen, opdrachten en examens samen. Dat past in vier weken. Van elk onderwerp leer je de basis; met een speedcursus bouw je later uit.` : `The whole training takes about ${Math.round(VERDELING.totaal / 60)} hours: lessons, assignments and exams together. That fits in four weeks. You learn the basics of every topic; a speed course lets you build on them later.`}</p>
      <ul class="vd-lijst">
${rijen}
      </ul>`;
}

/* ---------- Speedcursussen: snel opfrissen voor een klantbezoek ---------- */
function speedLijstHtml(lang, base) {
  const nl = lang === 'nl';
  return `
      <h2 id="speedcursus">${nl ? 'Speedcursussen' : 'Speed courses'}</h2>
      <p>${nl ? 'Morgen naar een klant? Fris in een kwartier op wat je moet weten: de kern, de vragen die klanten stellen en een demo van vijf stappen.' : 'Seeing a client tomorrow? In fifteen minutes you refresh what you need: the essentials, the questions clients ask and a five-step demo.'}</p>
      <div class="sp-kaarten">
${SPEED.map(x => `        <a class="sp-kaart" href="${base}/academy/consultant/speedcursus/${x.slug}/"><strong>${x[lang].titel}</strong><span>${nl ? 'Ongeveer' : 'About'} ${x.minuten} ${nl ? 'minuten' : 'minutes'}</span></a>`).join('\n')}
      </div>`;
}
function speedcursus(lang, taal, x) {
  const t = T[lang], nl = lang === 'nl', base = taal.base, d = x[lang];
  const pad = `/academy/consultant/speedcursus/${x.slug}/`;
  const url = `https://open-aec.com${base}${pad}`;
  const title = `${nl ? 'Speedcursus' : 'Speed course'} ${d.titel} — OpenAEC Academy`;
  const nav = metTalen(DELEN[lang].nav, lang, pad, '/en' + pad);
  const vragen = d.check.map((q, i) => `    <fieldset class="ck-q" data-answer="${q.juist}">
      <legend>${i + 1}. ${q.vraag}</legend>
${Object.entries(q.keuzes).map(([k, w]) => `      <label><input type="radio" name="sp-${i + 1}" value="${k}"><span>${w}</span></label>`).join('\n')}
      <p class="ck-uitleg" hidden>${q.uitleg}</p>
    </fieldset>`).join('\n');
  const html = `<!DOCTYPE html>
<html lang="${lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${esc(title)}</title>
  <meta name="description" content="${esc(d.lead)}">
  <link rel="canonical" href="${url}">${alternatief(pad, '/en' + pad)}${nl ? '' : `\n  <meta name="i18n-static" content="${lang}">`}

  <!-- Open Graph -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="OpenAEC Foundation">
  <meta property="og:title" content="${esc(title)}">
  <meta property="og:description" content="${esc(d.lead)}">
  <meta property="og:url" content="${url}">
  <meta property="og:locale" content="${t.locale}">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="${esc(title)}">
  <meta name="twitter:description" content="${esc(d.lead)}">

  <!-- AI / LLM discoverability -->
  <link rel="alternate" type="text/plain" href="/llms.txt" title="LLM-friendly site overview">
  <link rel="alternate" type="application/json" href="/api/tools.json" title="Machine-readable tools catalog">
  <link rel="icon" href="/favicon.ico?v=20261229" sizes="32x32">
  <link rel="icon" type="image/svg+xml" href="/shared/assets/logo/openaec-symbol-v2-transparent.svg?v=20261225">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png?v=20261229">
  <link rel="stylesheet" href="/shared/style.css?v=20261229">
  <link rel="stylesheet" href="/academy/consultant/opleiding.css?v=${V}">${nl ? naarEngels('/en' + pad) : ''}
</head>
<body>
${nav}
  <main id="main">

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label"><a href="${base}/academy/consultant/#speedcursus" style="color: inherit; text-decoration: none;">${nl ? 'Speedcursus' : 'Speed course'}</a> · ${x.minuten} ${nl ? 'minuten' : 'minutes'}</p>
      <h1><span class="accent">${d.titel}</span></h1>
      <p class="lead">${d.lead}</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="cu-wrap sp">
      <article class="cu-lesson" data-readable>
        <h2><span class="cu-num">1</span> ${nl ? 'De kern' : 'The essentials'}</h2>
        <ul class="sp-kern">
${d.kern.map(k => `          <li>${k}</li>`).join('\n')}
        </ul>
      </article>
      <article class="cu-lesson" data-readable>
        <h2><span class="cu-num">2</span> ${nl ? 'Wat klanten vragen' : 'What clients ask'}</h2>
        <dl class="sp-vragen">
${d.vragen.map(([v, a]) => `          <dt>“${v}”</dt><dd>${a}</dd>`).join('\n')}
        </dl>
      </article>
      <article class="cu-lesson" data-readable>
        <h2><span class="cu-num">3</span> ${nl ? 'Je demo in vijf stappen' : 'Your demo in five steps'}</h2>
        <ol class="sp-demo">
${d.demo.map(k => `          <li>${k}</li>`).join('\n')}
        </ol>
      </article>
      <article class="cu-lesson">
        <h2><span class="cu-num">4</span> ${nl ? 'Ben je er klaar voor?' : 'Are you ready?'}</h2>
  <section class="ck" data-check="speed-${x.slug}" data-oefen>
${vragen}
    <div class="ck-acties"><button type="button" class="btn btn-primary" data-ck-kijk>${t.kijkNa}</button> <button type="button" class="btn btn-ghost" data-ck-opnieuw hidden>${t.opnieuw}</button></div>
    <p class="ck-uitslag" data-ck-uitslag aria-live="polite"></p>
  </section>
      </article>
      <article class="cu-lesson">
        <h2>${nl ? 'Meer weten?' : 'Want to know more?'}</h2>
        <ul>
${x.verder.map(([s, anker]) => `          <li><a href="${base}/academy/consultant/${s}/${anker}">${t.dag(bySlug[s].dayNr, dagTitel(bySlug[s], lang))}</a></li>`).join('\n')}
        </ul>
      </article>
      <div class="cu-next"><a class="btn btn-ghost" href="${base}/academy/consultant/#speedcursus">&larr; ${nl ? 'Alle speedcursussen' : 'All speed courses'}</a></div>
    </div>
  </div></section>
  </main>

${DELEN[lang].footer}
  <script src="/academy/account.js?v=${V}"></script>
  <script src="/academy/consultant/opleiding.js?v=${V}"></script>
  <script src="/shared/i18n.js?v=20261105"></script>
</body>
</html>
`;
  const dir = path.join(taal.out, 'speedcursus', x.slug);
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, 'index.html'), html.replace(/\n/g, '\r\n'));
  console.log(path.relative(ROOT, path.join(dir, 'index.html')).replace(/\\/g, '/'));
}

/* ---------- Pagina's per taal ---------- */
const DELEN_PER_DAG = {};
for (const [lang, taal] of Object.entries(TALEN)) {
  const t = T[lang];
  const base = taal.base;
  const hoofd = `
  <link rel="icon" href="/favicon.ico?v=20261229" sizes="32x32">
  <link rel="icon" type="image/svg+xml" href="/shared/assets/logo/openaec-symbol-v2-transparent.svg?v=20261225">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png?v=20261229">
  <link rel="stylesheet" href="/shared/style.css?v=20261229">
  <link rel="stylesheet" href="/academy/consultant/opleiding.css?v=${V}">`;
  const statisch = lang === 'nl' ? '' : `\n  <meta name="i18n-static" content="${lang}">`;
  const enPad = (p, slug) => (lang === 'nl' ? (slug === null || TALEN.en.built.has(slug)) : true) ? '/en' + p : '';

  for (const { meta, lesson, exam } of taal.fragmenten) {
    const slug = meta.slug;
    const pad = `/academy/consultant/${slug}/`;
    const heeftEn = TALEN.en.built.has(slug);
    const { html: les, delen } = delenVan(lesson, slug, lang);
    if (lang === 'nl') DELEN_PER_DAG[slug] = delen;
    // De cloud telt de checks per deel met de Nederlandse aantallen; de Engelse checks moeten daar precies op passen.
    else if (JSON.stringify(delen) !== JSON.stringify(DELEN_PER_DAG[slug] || [])) {
      throw new Error(`en/${slug}: de checks per deel lopen niet gelijk met de Nederlandse (delen, aantal vragen of antwoordletters)`);
    }
    if (only.length && !only.includes(slug)) continue;
    const titel = dagTitel(bySlug[slug], lang);
    const url = `https://open-aec.com${base}${pad}`;
    const title = `${t.dag(meta.dayNr, meta.title)} — ${t.opleiding}`;
    const prev = meta.dayNr > 1 ? DAYS[meta.dayNr - 2] : null;
    const prevLive = prev && taal.built.has(prev.slug);
    const nextDag = DAYS[meta.dayNr];
    const next = nextDag && taal.built.has(nextDag.slug) ? nextDag : null;
    const ogImage = meta.ogImage ? `\n  <meta property="og:image" content="https://open-aec.com${meta.ogImage}">` : '';
    const nav = metTalen(DELEN[lang].nav, lang, pad, heeftEn ? '/en' + pad : '');
    const html = `<!DOCTYPE html>
<html lang="${lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${esc(title)}</title>
  <meta name="description" content="${esc(meta.description)}">
  <link rel="canonical" href="${url}">${lang === 'nl' ? alternatief(pad, heeftEn ? '/en' + pad : '') : alternatief(pad, '/en' + pad)}${statisch}

  <!-- Open Graph -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="OpenAEC Foundation">
  <meta property="og:title" content="${esc(title)}">
  <meta property="og:description" content="${esc(meta.description)}">
  <meta property="og:url" content="${url}">
  <meta property="og:locale" content="${t.locale}">${ogImage}

  <!-- Twitter -->
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="${esc(title)}">
  <meta name="twitter:description" content="${esc(meta.description)}">

  <!-- AI / LLM discoverability -->
  <link rel="alternate" type="text/plain" href="/llms.txt" title="LLM-friendly site overview">
  <link rel="alternate" type="application/json" href="/api/tools.json" title="Machine-readable tools catalog">${hoofd}${lang === 'nl' ? naarEngels(heeftEn ? '/en' + pad : '') : ''}
  <!-- schema:start -->
  <!-- schema:end -->
</head>
<body data-lv="1">
${nav}
  <main id="main">

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label"><a href="${base}/academy/consultant/" style="color: inherit; text-decoration: none;">${t.opleiding}</a> · ${t.weekDag(meta.week, meta.dayNr)}</p>
      <h1>${meta.h1}</h1>
      <p class="lead">${meta.lead}</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="cu-wrap">
      <div class="cu-intro">
        <div><strong>${t.tijd}</strong>${meta.time}</div>
        <div><strong>${t.leer}</strong>${meta.learn}</div>
        <div><strong>${t.doe}</strong>${meta.task}</div>
        <div><strong>${t.toets}</strong>${t.toetsTekst}</div>
      </div>

      <div class="lv-bar" role="group" aria-label="${t.niveauAria}">
        <span>${t.niveau}</span>
        <div class="lv-switch">
          <button type="button" data-lv="1" aria-pressed="true">${t.basis}</button>
          <button type="button" data-lv="2" aria-pressed="false">${t.verdieping}</button>
          <button type="button" data-lv="3" aria-pressed="false">${t.expert}</button>
        </div>
        <button type="button" class="rd-btn" data-read aria-pressed="false"><svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M3 9v6h4l5 5V4L7 9H3zm13.5 3A4.5 4.5 0 0 0 14 8v8a4.5 4.5 0 0 0 2.5-4z"/></svg><span>${t.voorlezen}</span></button>
      </div>

${les.trim()}

      <article class="cu-lesson" id="examen">
        <h2><span class="cu-num">${t.examen}</span> ${meta.title}</h2>
        <div class="ex-card" data-exam-card="${slug}"${prevLive ? ` data-prev="${prev.slug}"` : ''}>
          <p>${t.examenKaart}</p>
          <p class="ex-card-status" data-exam-status>${t.nogNiet}</p>
          <a class="btn btn-primary" href="${base}${pad}examen/">${t.naarExamen}</a>
        </div>
      </article>

      <div class="cu-next">
        ${prevLive ? `<a class="btn btn-ghost" href="${base}/academy/consultant/${prev.slug}/">&larr; ${t.dag(prev.dayNr, dagTitel(prev, lang))}</a>` : `<a class="btn btn-ghost" href="${base}/academy/consultant/">&larr; ${t.naarOpleiding}</a>`}
        ${next ? `<a class="btn btn-primary" href="${base}/academy/consultant/${next.slug}/">${t.dag(next.dayNr, dagTitel(next, lang))} &rarr;</a>` : `<a class="btn btn-primary" href="${base}/academy/consultant/">${t.naarOverzicht} &rarr;</a>`}
      </div>
    </div>
  </div></section>
  </main>

${DELEN[lang].footer}
  <script src="/academy/account.js?v=${V}"></script>
  <script src="/academy/consultant/opleiding.js?v=${V}"></script>
  <script src="/shared/i18n.js?v=20261105"></script>
</body>
</html>
`;
    const dir = path.join(taal.out, slug);
    fs.mkdirSync(dir, { recursive: true });
    fs.writeFileSync(path.join(dir, 'index.html'), html.replace(/\n/g, '\r\n'));
    console.log(path.relative(ROOT, path.join(dir, 'index.html')).replace(/\\/g, '/'));

    /* Examenpagina: alleen het examen, zonder les, navigatie of voettekst. */
    const examTitle = `${t.examenTitel(meta.dayNr, meta.title)} — ${t.opleiding}`;
    const examHtml = `<!DOCTYPE html>
<html lang="${lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${esc(examTitle)}</title>
  <meta name="description" content="${esc(t.examenDesc(meta.dayNr, meta.title))}">
  <meta name="robots" content="noindex, nofollow">
  <link rel="canonical" href="${url}examen/">${statisch}${hoofd}${lang === 'nl' ? naarEngels(heeftEn ? '/en' + pad + 'examen/' : '') : ''}
</head>
<body class="ex-page">
  <header class="ex-bar">
    <a class="ex-bar-brand" href="${base}/academy/consultant/"><img src="/shared/assets/logo/openaec-symbol-v2-transparent.svg?v=20261225" alt="" width="22" height="25"><span>${t.opleiding}</span></a>
    <a class="ex-bar-back" href="${base}${pad}">&larr; ${t.terugLes}</a>
  </header>
  <main id="main" class="ex-main">
    <p class="pill-label">${t.examenPill(meta.week, meta.dayNr)}</p>
    <h1>${esc(meta.title)}</h1>
        <div class="ex" data-exam="${slug}">
          <div class="ex-login">
            <p>${t.login(base)}</p>
            <p data-login></p>
            <p class="ex-warn" data-melding aria-live="polite"></p>
          </div>
          <div class="ex-locked" hidden>
            <p>${t.dicht(prev ? prev.dayNr + ': ' + esc(dagTitel(prev, lang)) : '')}</p>
            ${prevLive ? `<a class="btn btn-ghost" href="${base}/academy/consultant/${prev.slug}/examen/">${t.naarVorig(prev.dayNr)}</a>` : ''}
          </div>
          <div class="ex-start" hidden>
            <p>${t.regels}</p>
            <ul class="ex-rules">
              <li>${t.regel1}</li>
              <li>${TOEZICHT.has(slug) ? t.regel2Toezicht : t.regel2}</li>
              <li>${t.regel3}</li>
            </ul>
${TOEZICHT.has(slug) ? `            <div class="ex-toezicht" data-toezicht>
              <label><span>${t.toezichtCode}</span><input name="toezichtcode" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="7" placeholder="ABC234"></label>
              <p class="ex-klein">${t.toezichtUitleg}</p>
              <p class="ex-warn" data-toezicht-melding aria-live="polite"></p>
            </div>
` : ''}            <button type="button" class="btn btn-primary">${t.start}</button>
          </div>
          <form class="ex-form pq" hidden>
            <h2 style="margin-top:0">${t.examen}: ${esc(meta.title)}</h2>
${exam.trim().replace(/ data-answer="[a-d]"/g, '')}
            <p class="ex-warn" aria-live="polite"></p>
            <div class="pq-actions"><button type="submit" class="btn btn-primary">${t.inleveren}</button></div>
          </form>
          <div class="ex-done" hidden>
            <p data-result></p>
            <div class="ex-feedback" data-feedback hidden><strong>${t.feedback}</strong><p></p></div>
            <div class="pq-actions">
              <a class="btn btn-secondary" href="${base}/academy/mijn/">${t.naarMijn}</a>
              <button type="button" class="btn btn-ghost" data-retry hidden>${t.opnieuwExamen}</button>
            </div>
          </div>
        </div>
  </main>
  <script src="/academy/account.js?v=${V}"></script>
  <script src="/academy/consultant/opleiding.js?v=${V}"></script>
</body>
</html>
`;
    fs.mkdirSync(path.join(dir, 'examen'), { recursive: true });
    fs.writeFileSync(path.join(dir, 'examen', 'index.html'), examHtml.replace(/\n/g, '\r\n'));
    console.log(path.relative(ROOT, path.join(dir, 'examen', 'index.html')).replace(/\\/g, '/'));
  }

  if (lang === 'nl') VERDELING = verdeling(taal.fragmenten);
  if (only.length) continue;
  if (lang !== 'nl' && !taal.fragmenten.length) continue;
  for (const sc of SPEED) speedcursus(lang, taal, sc);
  overzicht(lang, taal);
  mijn(lang, taal);
}

/* ---------- Overzichtspagina ---------- */
function overzicht(lang, taal) {
  const t = T[lang];
  const base = taal.base;
  const pad = '/academy/consultant/';
  const nl = lang === 'nl';
  const url = `https://open-aec.com${base}${pad}`;
  const title = nl ? 'Opleiding OpenAEC Consultant — OpenAEC Academy' : 'OpenAEC Consultant training — OpenAEC Academy';
  const desc = nl
    ? 'In vier weken van nul naar consultant: eerst de bouw en IT, dan GitHub, AI en ERP, en pas aan het eind implementeren. Elke dag een les met korte checks en aan het eind van de dag een examen.'
    : 'From zero to consultant in four weeks: first construction and IT, then GitHub, AI and ERP, and only at the end implementation. Every day a lesson with short checks and an exam at the end of the day.';
  const live = DAYS.filter(d => taal.built.has(d.slug)).length;
  const week = w => {
    const days = DAYS.filter(d => d.week === w.nr);
    const items = days.map(d => taal.built.has(d.slug)
      ? `            <li><a class="pr-step" data-step="${d.slug}" href="${base}${pad}${d.slug}/"><div><h3>${nl ? 'Dag' : 'Day'} ${d.dayNr} · ${dagTitel(d, lang)}</h3><p>${dagDesc(d, lang)}</p></div><span class="pr-status">${t.nogNiet.replace(/\.$/, '')}</span></a></li>`
      : `            <li><div class="pr-step is-soon"><div><h3>${nl ? 'Dag' : 'Day'} ${d.dayNr} · ${dagTitel(d, lang)}</h3><p>${dagDesc(d, lang)}</p></div><span class="pr-status">${t.nogInVoorbereiding}</span></div></li>`).join('\n');
    const wt = nl ? w.title : (w.title_en || w.title);
    const wi = nl ? w.intro : (w.intro_en || w.intro);
    const wc = nl ? w.cert : (w.cert_en || w.cert);
    return `        <div class="op-week">
          <h3>Week ${w.nr} · ${wt}${wc ? ' · ' + wc : ''}</h3>
          <p>${wi}</p>
          <ol class="pr-route" style="counter-reset: stap ${days[0].dayNr - 1}">
${items}
          </ol>
        </div>`;
  };
  const heeftEn = TALEN.en.fragmenten.length > 0;
  const nav = metTalen(DELEN[lang].nav, lang, pad, heeftEn ? '/en' + pad : '');
  const tekst = nl ? {
    pill: `<a href="/academy/" style="color: inherit; text-decoration: none;">Academy</a> · opleiding`,
    h1: 'Opleiding OpenAEC <span class="accent">Consultant</span>',
    lead: 'In ongeveer vier weken van nul naar consultant. Je begint bij de basis: wat de bouw is, wie er werken en hoe IT werkt. Daarna leer je het gereedschap kennen, en pas aan het eind ga je zelf implementeren.',
    intro: `        <div><strong>Voor wie</strong>Mensen die consultant willen worden bij een OpenAEC-implementatiepartner. Je hoeft niets van de bouw of van IT te weten.</div>
        <div><strong>Duur</strong>Richtlijn vier weken van vijf lesdagen. Sneller kan, langzamer ook: tussen twee en acht weken.</div>
        <div><strong>Resultaat</strong>Een badge voor elke afgeronde week, en aan het eind de certificaten ERPNext-consultant en SuperCloud-consultant.</div>`,
    fig: '<figure class="cu-fig"><img src="/shared/assets/academy/consultant/opleiding-vier-weken.svg" alt="De opleiding in vier weken: de bouw, samenwerken en IT, gereedschap leren kennen, en toepassen en implementeren" width="1200" height="530"><figcaption><strong>De route.</strong> Twintig lesdagen. Je begint bij de basis; implementeren komt pas in de laatste week.</figcaption></figure>',
    hoe: 'Hoe de opleiding werkt',
    hoeP: 'Elke lesdag bestaat uit een paar delen van ongeveer een uur, met uitleg, schema\'s, tekeningen, screenshots en een opdracht. Elk deel begint met een leskaart: wat je na dat deel kunt, welke begrippen je moet kennen en hoe het getoetst wordt. Elk deel sluit af met een korte check. Aan het eind van de dag maak je het examen over de les. Pas als je dat hebt ingeleverd, gaat het examen van de volgende dag open.',
    punten: `        <li><strong>Leskaart en check.</strong> Bovenaan elk deel staan de leerdoelen; onderaan een check van een paar vragen, die meteen wordt nagekeken. De check telt niet mee, maar je ziet je voortgang op Mijn opleiding.</li>
        <li><strong>Niveaus.</strong> Elke les heeft een basis (de examenstof), verdieping en expertblokken. Kies bovenaan de les hoeveel je wilt zien.</li>
        <li><strong>Voorlezen.</strong> Met de knop Lees voor leest de browser de les hardop voor.</li>
        <li><strong>Examens.</strong> Aan het eind van elke lesdag, op volledig scherm en zonder hulpmiddelen. Meerkeuzevragen worden direct nagekeken; open vragen typ je zelf en kijkt een assessor van OpenAEC na. Het examen staat op een eigen pagina, zonder de les erbij.</li>
        <li><strong>Onder toezicht.</strong> De examens van de certificaatdagen en het eindexamen maak je onder toezicht van een toezichthouder van OpenAEC, ter plekke of op afstand met beeld. De toezichthouder verklaart dat je geen AI of andere hulpmiddelen gebruikte. De andere dagexamens maak je zelfstandig, zodat je in je eigen tempo doorloopt.</li>
        <li><strong>Lesproeve.</strong> Een OpenAEC Consultant kan mensen opleiden en enthousiast maken. Daarom geef je aan het eind een les aan een groep van minstens drie mensen. Een assessor of gecertificeerde consultant beoordeelt je uitleg, hoe je de groep meeneemt, je enthousiasme en of de deelnemers het daarna zelf kunnen.</li>
        <li><strong>Badges en certificaten.</strong> Heb je alle dagen van een week gehaald, dan krijg je de badge van die week. Met de certificaten komen er schilden bij; met de lesproeve erbij het gouden schild OpenAEC Consultant. Elk certificaat heeft een code waarmee iedereen het kan <a href="/academy/certificaat/">controleren</a>. Je badges staan bij je naam op het <a href="/forum/">forum</a>.</li>
        <li><strong>Voortgang.</strong> Met je OpenAEC-account, dat iedereen kan aanmaken. Op <a href="/academy/mijn/">Mijn opleiding</a> zie je hoe ver je bent, welke examens bij een assessor liggen en welke opdrachten je nog moet inleveren.</li>`,
    route: 'De route',
    telling: `0 van de ${live} examens gehaald.`,
    worden: 'OpenAEC Consultant worden',
    wordenP: `      <p>Implementatiepartners van OpenAEC zijn erkend in drie lagen. Hoe meer gecertificeerde consultants een partner heeft, hoe hoger de laag. Met deze opleiding telt je certificaat mee voor de erkenning van je werkgever. Wil je met je bedrijf implementatiepartner worden, mail dan naar <a href="mailto:info@open-aec.com">info@open-aec.com</a>.</p>
      <p>Al ervaring met de SuperCloud? Het korte profiel <a href="/academy/implementatie-supercloud/">Implementatie SuperCloud</a> staat ook open.</p>`
  } : {
    pill: 'Academy · training',
    h1: 'OpenAEC <span class="accent">Consultant</span> training',
    lead: 'From zero to consultant in about four weeks. You start with the basics: what construction is, who works in it and how IT works. Then you get to know the tools, and only at the end do you implement yourself.',
    intro: `        <div><strong>For whom</strong>People who want to become a consultant at an OpenAEC implementation partner. You do not need to know anything about construction or IT.</div>
        <div><strong>Duration</strong>A guideline of four weeks of five lesson days. Faster is fine, slower too: between two and eight weeks.</div>
        <div><strong>Result</strong>A badge for every completed week, and at the end the ERPNext consultant and SuperCloud consultant certificates.</div>`,
    fig: '<figure class="cu-fig"><img src="/shared/assets/academy/consultant/opleiding-vier-weken.svg" alt="The training in four weeks: construction, collaboration and IT, getting to know the tools, and applying and implementing" width="1200" height="530"><figcaption><strong>The route.</strong> Twenty lesson days. You start with the basics; implementation only comes in the last week.</figcaption></figure>',
    hoe: 'How the training works',
    hoeP: 'Each lesson day consists of a few parts of about an hour, with explanations, diagrams, drawings, screenshots and an assignment. Each part starts with a lesson card: what you can do after that part, which terms you need to know and how it is tested. Each part ends with a short check. At the end of the day you take the exam on the lesson. Only once you have handed it in does the exam of the next day open.',
    punten: `        <li><strong>Lesson card and check.</strong> At the top of each part are the learning goals; at the bottom a check of a few questions, marked straight away. The check does not count, but you see your progress on My training.</li>
        <li><strong>Levels.</strong> Each lesson has a basic level (the exam material), in-depth blocks and expert blocks. Choose at the top of the lesson how much you want to see.</li>
        <li><strong>Reading aloud.</strong> With the Read aloud button the browser reads the lesson out loud.</li>
        <li><strong>Exams.</strong> At the end of each lesson day, in full screen and without aids. Multiple-choice questions are marked straight away; you type open answers yourself and an OpenAEC assessor marks them. The exam is on a page of its own, without the lesson.</li>
        <li><strong>Under supervision.</strong> You take the exams of the certificate days and the final exam under supervision of an OpenAEC invigilator, in person or remotely on camera. The invigilator declares that you used no AI or other aids. You take the other day exams on your own, so you can keep your own pace.</li>
        <li><strong>Teaching test.</strong> An OpenAEC Consultant can train people and get them enthusiastic. So at the end you teach a lesson to a group of at least three people. An assessor or certified consultant assesses your explanation, how you take the group along, your enthusiasm and whether the participants can do it themselves afterwards.</li>
        <li><strong>Badges and certificates.</strong> Pass all days of a week and you get the badge for that week. The certificates add shields; with the teaching test you get the gold OpenAEC Consultant shield. Every certificate has a code anyone can use to <a href="/academy/certificaat/">check it</a>. Your badges appear next to your name on the <a href="/forum/">forum</a>.</li>
        <li><strong>Progress.</strong> With your OpenAEC account, which anyone can create. On <a href="/en/academy/mijn/">My training</a> you see how far you are, which exams are with an assessor and which assignments you still need to hand in.</li>`,
    route: 'The route',
    telling: `0 of the ${live} exams passed.`,
    worden: 'Becoming an OpenAEC Consultant',
    wordenP: `      <p>OpenAEC implementation partners are recognised in three tiers. The more certified consultants a partner has, the higher the tier. With this training your certificate counts towards your employer's recognition. Want your company to become an implementation partner? Email <a href="mailto:info@open-aec.com">info@open-aec.com</a>.</p>`
  };
  const html = `<!DOCTYPE html>
<html lang="${lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${title}</title>
  <meta name="description" content="${desc}">
  <link rel="canonical" href="${url}">${heeftEn ? alternatief(pad, '/en' + pad) : ''}${lang === 'nl' ? '' : `\n  <meta name="i18n-static" content="${lang}">`}

  <!-- Open Graph -->
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="OpenAEC Foundation">
  <meta property="og:title" content="${title}">
  <meta property="og:description" content="${desc}">
  <meta property="og:url" content="${url}">
  <meta property="og:locale" content="${t.locale}">

  <!-- Twitter -->
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="${title}">
  <meta name="twitter:description" content="${desc}">

  <!-- AI / LLM discoverability -->
  <link rel="alternate" type="text/plain" href="/llms.txt" title="LLM-friendly site overview">
  <link rel="alternate" type="application/json" href="/api/tools.json" title="Machine-readable tools catalog">
  <link rel="icon" href="/favicon.ico?v=20261229" sizes="32x32">
  <link rel="icon" type="image/svg+xml" href="/shared/assets/logo/openaec-symbol-v2-transparent.svg?v=20261225">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png?v=20261229">
  <link rel="stylesheet" href="/shared/style.css?v=20261229">
  <link rel="stylesheet" href="/academy/consultant/opleiding.css?v=${V}">${lang === 'nl' && heeftEn ? naarEngels('/en' + pad) : ''}
  <!-- schema:start -->
  <!-- schema:end -->
</head>
<body>
${nav}
  <main id="main">

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label">${tekst.pill}</p>
      <h1>${tekst.h1}</h1>
      <p class="lead">${tekst.lead}</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="cu-wrap">
      <div class="cu-intro">
${tekst.intro}
      </div>

      ${tekst.fig}

      <h2>${tekst.hoe}</h2>
      <p>${tekst.hoeP}</p>
      <ul class="pr-goals">
${tekst.punten}
      </ul>

      <h2>${tekst.route}</h2>
      <p class="pr-route-count" data-route-count>${tekst.telling}</p>
      <div class="op-weeks">
${PLAN.weeks.map(week).join('\n')}
      </div>
${verdelingHtml(lang)}
${speedLijstHtml(lang, base)}

      <h2>${tekst.worden}</h2>
${tekst.wordenP}

    </div>
  </div></section>
  </main>

${DELEN[lang].footer}
  <script src="/academy/account.js?v=${V}"></script>
  <script src="/academy/consultant/opleiding.js?v=${V}"></script>
  <script src="/shared/i18n.js?v=20261105"></script>
</body>
</html>
`;
  fs.mkdirSync(taal.out, { recursive: true });
  fs.writeFileSync(path.join(taal.out, 'index.html'), html.replace(/\n/g, '\r\n'));
  console.log(path.relative(ROOT, path.join(taal.out, 'index.html')).replace(/\\/g, '/'));
}

/* ---------- Mijn opleiding ---------- */
function mijn(lang, taal) {
  const nl = lang === 'nl';
  const base = taal.base;
  const pad = '/academy/mijn/';
  const heeftEn = TALEN.en.fragmenten.length > 0;
  const nav = metTalen(DELEN[lang].nav, lang, pad, heeftEn ? '/en' + pad : '');
  const title = nl ? 'Mijn opleiding — OpenAEC Academy' : 'My training — OpenAEC Academy';
  const desc = nl
    ? 'Je voortgang in de opleidingen van de OpenAEC Academy: examens, checks, opdrachten, feedback van de assessor, badges en certificaten.'
    : 'Your progress in the OpenAEC Academy trainings: exams, checks, assignments, feedback from the assessor, badges and certificates.';
  const html = `<!DOCTYPE html>
<html lang="${lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${title}</title>
  <meta name="description" content="${desc}">
  <meta name="robots" content="noindex, nofollow">
  <link rel="canonical" href="https://open-aec.com${base}${pad}">${nl ? '' : `\n  <meta name="i18n-static" content="${lang}">`}
  <link rel="icon" href="/favicon.ico?v=20261229" sizes="32x32">
  <link rel="icon" type="image/svg+xml" href="/shared/assets/logo/openaec-symbol-v2-transparent.svg?v=20261225">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png?v=20261229">
  <link rel="stylesheet" href="/shared/style.css?v=20261229">
  <link rel="stylesheet" href="/academy/consultant/opleiding.css?v=${V}">
  <link rel="stylesheet" href="/academy/academy-account.css?v=${V}">
</head>
<body>
${nav}

  <main id="main">

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label"><a href="${nl ? '/academy/' : '/en/academy/consultant/'}" style="color: inherit; text-decoration: none;">Academy</a> · ${nl ? 'mijn opleiding' : 'my training'}</p>
      <h1>${nl ? 'Mijn <span class="accent">opleiding</span>' : 'My <span class="accent">training</span>'}</h1>
      <p class="lead">${nl ? 'Hoe ver je bent, welke examens bij een assessor liggen, welke opdrachten je nog moet maken, en je badges en certificaten.' : 'How far you are, which exams are with an assessor, which assignments you still need to do, and your badges and certificates.'}</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="cu-wrap">
      <div id="ac-app" aria-live="polite"><p class="ac-leeg">${nl ? 'Laden…' : 'Loading…'}</p></div>
    </div>
  </div></section>
  </main>

${DELEN[lang].footer}
  <script src="/academy/account.js?v=${V}"></script>
  <script src="/academy/badges.js?v=${V}"></script>
  <script src="/academy/mijn.js?v=${V}"></script>
  <script src="/shared/i18n.js?v=20261105"></script>
</body>
</html>
`;
  const dir = path.join(ROOT, base.replace(/^\//, ''), 'academy', 'mijn');
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, 'index.html'), html.replace(/\n/g, '\r\n'));
  console.log(path.relative(ROOT, path.join(dir, 'index.html')).replace(/\\/g, '/'));
}

/* ---------- Antwoordsleutels voor de cloud ---------- */
if (sleutelBestand) {
  const kaal = h => h.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/\s+/g, ' ').trim();
  const dagen = TALEN.nl.fragmenten.map(({ meta, exam }) => {
    const meerkeuze = [...exam.matchAll(/<fieldset class="pq-q" data-answer="([a-d])">\s*<legend>([\s\S]*?)<\/legend>([\s\S]*?)<\/fieldset>/g)].map(m => ({
      vraag: kaal(m[2]),
      juist: m[1],
      keuzes: Object.fromEntries([...m[3].matchAll(/value="([a-d])"><span>([\s\S]*?)<\/span>/g)].map(k => [k[1], kaal(k[2])]))
    }));
    const open = [...exam.matchAll(/<div class="ex-open"><label[^>]*>([\s\S]*?)<\/label>/g)].map(m => kaal(m[1]));
    if (meerkeuze.length !== (exam.match(/class="pq-q"/g) || []).length) throw new Error(meta.slug + ': niet elke meerkeuzevraag gelezen');
    const delen = (DELEN_PER_DAG[meta.slug] || []).map(d => ({ deel: d.deel, vragen: d.vragen }));
    const uit = { slug: meta.slug, dag: meta.dayNr, week: meta.week, titel: meta.title, titel_en: bySlug[meta.slug].title_en || meta.title, opdracht: kaal(meta.task), delen, meerkeuze, open };
    const en = TALEN.en.fragmenten.find(x => x.meta.slug === meta.slug);
    if (en) uit.opdracht_en = kaal(en.meta.task);
    return uit;
  }).sort((a, b) => a.dag - b.dag);
  const data = {
    opleiding: 'consultant',
    titel: 'Opleiding OpenAEC Consultant',
    titel_en: 'OpenAEC Consultant training',
    voldoende: 0.75,
    proeve: PROEVE,
    weken: PLAN.weeks.map(w => ({ week: w.nr, titel: w.title, titel_en: w.title_en || w.title })),
    certificaten: CERTIFICATEN,
    toezicht: dagen.map(d => d.slug).filter(x => TOEZICHT.has(x)),
    dagen
  };
  fs.writeFileSync(sleutelBestand, JSON.stringify(data, null, '\t') + '\n');
  console.log(sleutelBestand + ': ' + dagen.length + ' dagen');
}
