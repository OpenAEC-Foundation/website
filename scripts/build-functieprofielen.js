/**
 * build-functieprofielen.js
 *
 * Bouwt /academy/functieprofielen/ (overzicht), een pagina per route, de kennisdomeinen
 * en de korte cursussen daaronder, in het
 * Nederlands en Engels, uit content/functieprofielen.js en functieprofielen-details.js
 * -kennis.js, -meetpunten.js, -domeinen.js (codes) en -cursussen.js. Kop, menu en voet komen
 * van de pagina /academy/implementatie-supercloud/, zodat ze gelijk blijven.
 * Vult ook sitemap.xml aan. Draai opnieuw na een wijziging in de inhoud.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const data = require('../content/functieprofielen.js');
const { comp, details } = require('../content/functieprofielen-details.js');
const { scale, kennis } = require('../content/functieprofielen-kennis.js');
const { meet } = require('../content/functieprofielen-meetpunten.js');
const { domains, slug: domainSlug, codeOf, addDomain } = require('../content/functieprofielen-domeinen.js');
const { links: courseLinks, cursussen } = require('../content/functieprofielen-cursussen.js');
const { figuren } = require('../content/functieprofielen-figuren.js');
const { stappen, nodig } = require('../content/functieprofielen-cursussen-wiskunde.js');
Object.assign(data.links, courseLinks);
require('../content/functieprofielen-plan.js')({ data, details, meet, kennis });
require('../content/functieprofielen-beroepen.js')({ data, details, meet, kennis }, addDomain);
const uitwerking = require('../content/functieprofielen-uitwerking.js');
const fasen = require('../content/functieprofielen-fasen.js');

const ROOT = path.join(__dirname, '..');
const SITE = 'https://open-aec.com';
const FROM = '/academy/implementatie-supercloud/';
const HUB = '/academy/functieprofielen/';
const DOM = `${HUB}domeinen/`;
const basis = require('../content/leerplan-basis.js');
const AI = require('../content/ai-skills.js');
const CSS = '20261224a';
const EXAM_JS = `\n  <script src="${HUB}wiskunde-examen.js?v=20261222a"></script>`;
const T = {
  profiles: ['Functieprofielen', 'Job profiles'],
  hubTitle: ['Functieprofielen in de bouw — OpenAEC Academy', 'Job profiles in construction — OpenAEC Academy'],
  hubDesc: ['Wat is het doel van een functie in de bouw, wat doe je en wat lever je op? Complete profielen voor bouwkundig, constructief, detailengineering, installatie, energie, vastgoed, bouwfysica, ICT, architect, ontwikkelaar, facility management en manager, van leerling tot directeur.', 'What is the purpose of a role in construction, what do you do and what do you deliver? Full profiles for architectural, structural, detail, services, energy, real estate, building physics and IT roles, from trainee to consulting engineer.'],
  hubLead: ['Iedereen begint met dezelfde bouwkundige basis. Daarna kies je een route en klim je per functie een laag omhoog.', 'Everyone starts with the same building basics. Then you choose a route and climb one layer per role.'],
  draft: ['Voorstel', 'Proposal'],
  buildingLabel: ['De basis en de routes', 'The basics and the routes'],
  learn: ['Leren', 'Learn'],
  dutch: [' (Nederlands)', ' (in Dutch)'],
  how: ['Zo lees je een profiel', 'How to read a profile'],
  howText: ['Lees van onder naar boven. Elke functie bouwt op de vorige: wie op een laag staat, beheerst ook alles daaronder. De lagen verschillen in complexiteit, zelfstandigheid en verantwoordelijkheid. Elke functie is beschreven in dezelfde acht onderdelen, van functie en doelstelling tot kennis en competenties.', 'Read from the bottom up. Each role builds on the one before: at any layer you also master everything below it. The layers differ in complexity, independence and responsibility. Every role is described in the same eight parts, from role and purpose to knowledge and competencies.'],
  switchText: ['Overstappen kan. Omdat de basis gelijk is, begin je in een andere route niet opnieuw. Op veel bureaus doe je ook twee routes tegelijk, zoals bouwkundig en constructief tekenen.', 'You can switch. Because the basics are shared, you do not start over in another route. At many firms you also combine two routes, such as architectural and structural drawing.'],
  roles: ['Deelfuncties', 'Part roles'],
  rolesText: ['Sommige taken lopen dwars door de routes. Je doet ze naast je functie of maakt er je vak van.', 'Some tasks cut across the routes. You do them alongside your role or make them your profession.'],
  source: ['Waar dit vandaan komt', 'Where this comes from'],
  sourceText: ['De basis is het functiegebouw van ingenieursbureau 3BM, met per functie doel, taken, verantwoordelijkheden, eindproducten en meetpunten. Waar 3BM nog niets had vastgelegd, heeft de Academy het aangevuld; dat staat bovenaan elke route. De codes, de niveaus en een deel van de meetpunten zijn ook van de Academy. De opzet en een deel van de deelfuncties zijn vergeleken met het <a href="https://www.sfa-architecten.nl/cao/functie-salaris/" rel="noopener">Functiehuis Architectenbureaus</a>. Voor het indelen van een salaris gebruik je dat functiehuis, niet deze pagina.', 'The basis is the job structure of engineering firm 3BM, with purpose, tasks, responsibilities, deliverables and measures for each role. Where 3BM had not recorded anything yet, the Academy filled the gaps; the top of each route says so. The codes, the levels and some of the measures are also from the Academy. The format and some of the part roles were compared with the <a href="https://www.sfa-architecten.nl/cao/functie-salaris/" rel="noopener" hreflang="nl">job framework for Dutch architecture firms</a>. To set a salary grade, use that framework, not this page.'],
  sourceText2: ['Een profiel is een hulpmiddel om te leren, geen erkend diploma. Mis je iets? Mail <a href="mailto:info@open-aec.com">info@open-aec.com</a>.', 'A profile is a learning aid, not a recognised diploma. Missing something? Email <a href="mailto:info@open-aec.com">info@open-aec.com</a>.'],
  profile: ['Functieprofiel', 'Job profile'],
  start: ['Start', 'Start'],
  startText: ['De onderdelen die elke route nodig heeft.', 'The parts every route needs.'],
  ladder: ['De functies, van begin tot top', 'The roles, from start to top'],
  jump: ['Ga naar een functie', 'Go to a role'],
  list: ['De deelfuncties', 'The part roles'],
  doel: ['Doelstelling', 'Purpose'],
  plek: ['Functie en plek', 'Role and place'],
  tasks: ['Taken', 'Tasks'],
  resp: ['Verantwoordelijkheden', 'Responsibilities'],
  phases: ['De taken in drie fasen', 'The tasks in three phases'],
  phaseNames: [['Fase 1: met hulp', 'Phase 1: with help'], ['Fase 2: zelfstandig', 'Phase 2: independently'], ['Fase 3: ook een moeilijk project', 'Phase 3: a difficult project too']],
  products: ['Waardevol eindproduct', 'Valuable end product'],
  measure: ['Meetpunten', 'Measures'],
  codeName: ['Code', 'Code'],
  routeName: ['Route', 'Route'],
  after: ['Bouwt voort op', 'Builds on'],
  next: ['Volgende stap', 'Next step'],
  basisShort: ['de basis', 'the basics'],
  domains: ['Kennisdomeinen', 'Knowledge domains'],
  domTitle: ['Kennisdomeinen en codes — OpenAEC Academy', 'Knowledge domains and codes — OpenAEC Academy'],
  domDesc: ['Alle kennis uit de functieprofielen, met een code per domein en onderwerp. Je ziet welke functie wat nodig heeft, op welk niveau en welke cursus erbij hoort.', 'All knowledge from the job profiles, with a code per domain and subject. See which role needs what, at which level and which course goes with it.'],
  domLead: ['Elk onderwerp dat je in een functie moet beheersen, heeft een vaste code. Zo zie je wat je al kunt en wat je nog moet leren.', 'Every subject you must master in a role has a fixed code. This shows what you can already do and what you still have to learn.'],
  domHow: ['Zo werken de codes', 'How the codes work'],
  domHowText: ['F-B4 is een functie: route bouwkundig, laag 4. BRA-02 is een onderwerp: domein brand, onderwerp 2. In de tabellen staat achter elk onderwerp welke functies het nodig hebben, met het <a href="#niveaus">niveau</a> van 1 tot 6 ernaast.', 'F-B4 is a role: architectural route, layer 4. BRA-02 is a subject: fire domain, subject 2. The tables show which roles need each subject, with the <a href="#niveaus">level</a> from 1 to 6 beside it.'],
  domHub: ['Alle kennis is verdeeld in domeinen, zoals wiskunde, constructie en brand. Elk onderwerp heeft een code. Onder een onderwerp komt een korte cursus met een meetpunt. Zeven domeinen hebben al cursussen: tekenen, wiskunde, detailleren, constructie, brand, bouwfysica en uitvoering.', 'All knowledge is divided into domains, such as mathematics, structures and fire. Every subject has a code. Each subject gets a short course with a measure. Seven domains already have courses: drawing, mathematics, detailing, structures, fire, building physics and site work.'],
  toDomains: ['Bekijk alle kennisdomeinen', 'See all knowledge domains'],
  neededBy: ['Nodig voor', 'Needed for'],
  course: ['Cursus', 'Course'],
  courses: ['De korte cursussen', 'The short courses'],
  prep: ['Voor dit domein zijn de korte cursussen nog in voorbereiding.', 'The short courses for this domain are still in preparation.'],
  prepLearn: ['Je kunt nu al beginnen met:', 'You can already start with:'],
  toDomain: ['Naar de cursussen van dit domein', 'Go to the courses in this domain'],
  braH1: ['Brand', 'Fire'],
  braTitle: ['Cursussen brandveiligheid — OpenAEC Academy', 'Fire safety courses — OpenAEC Academy'],
  braDesc: ['Zes korte cursussen over brandveiligheid in de bouw: begrippen, brandcompartimenten, vluchtroutes, WBDBO, constructie bij brand en doorvoeren. Elk met voorbeeld, opdracht en meetpunt.', 'Six short courses on fire safety in construction: terms, fire compartments, escape routes, resistance to fire spread, structure in fire and penetrations. Each with an example, assignment and measure.'],
  braLead: ['Zes korte cursussen, van de eerste begrippen tot een detail dat klopt. Doe ze op volgorde of kies wat jouw functie nodig heeft.', 'Six short courses, from the first terms to a detail that is right. Take them in order or choose what your role needs.'],
  braNote: ['De cursussen gaan over nieuwbouw en gebruiken het Bbl zoals dat geldt vanaf 2 december 2026. Ze zijn bedoeld om te leren. Voor een echt project lees je altijd de actuele wettekst en vraag je bij twijfel een brandadviseur.', 'The courses cover new buildings and use the Dutch building decree (Bbl) as in force from 2 December 2026. They are meant for learning. For a real project, always read the current legal text and ask a fire consultant when in doubt.'],
  conH1: ['Constructie', 'Structures'],
  conTitle: ['Cursussen constructie — OpenAEC Academy', 'Structural engineering courses — OpenAEC Academy'],
  conDesc: ['Korte cursussen over krachten, mechanica en stabiliteit in de bouw. Elk met een rekenvoorbeeld, een opdracht en een meetpunt.', 'Short courses on forces, mechanics and stability in construction. Each with a worked example, an assignment and a measure.'],
  conLead: ['Korte cursussen over hoe een gebouw blijft staan. Begin bij krachten en mechanica en kies daarna wat jouw functie nodig heeft.', 'Short courses on how a building stays up. Start with forces and mechanics, then choose what your role needs.'],
  conNote: ['De voorbeelden zijn vereenvoudigd om van te leren. Een echte constructie laat je altijd berekenen en controleren door een bevoegd constructeur, met de norm die voor dat project geldt.', 'The examples are simplified for learning. Always have a real structure calculated and checked by a qualified structural engineer, using the standard that applies to that project.'],
  wisH1: ['Wiskunde', 'Mathematics'],
  wisTitle: ['Wiskunde voor de bouw — OpenAEC Academy', 'Mathematics for construction — OpenAEC Academy'],
  wisDesc: ['Wiskunde voor de bouw in vier stappen: rekenen en maten, vorm en ruimte, formules en grafieken, en wiskunde voor mechanica. Met voorbeelden uit de praktijk en een examen per stap.', 'Mathematics for construction in four steps: arithmetic and sizes, shape and space, formulas and graphs, and mathematics for mechanics. With practical examples and an exam per step.'],
  wisLead: ['Vier stappen, van rekenen met maten tot de wiskunde achter de mechanica. Je leert wat jouw functie nodig heeft en sluit elke stap af met een examen.', 'Four steps, from calculating with sizes to the mathematics behind mechanics. You learn what your role needs and finish each step with an exam.'],
  wisNote: ['Weet je niet waar je moet beginnen? Maak eerst het examen van een stap. Wat je al goed doet, sla je over.', 'Not sure where to start? Take the exam of a step first. Skip what you already do well.'],
  tekH1: ['Tekenen en modelleren', 'Drawing and modelling'],
  tekTitle: ['Cursussen tekenen en modelleren — OpenAEC Academy', 'Drawing and modelling courses — OpenAEC Academy'],
  tekDesc: ['Zeven korte cursussen over bouwtekeningen: lezen, modelleren, maatvoeren, symbolen, je eigen werk en dat van anderen controleren, en wapening tekenen.', 'Seven short courses on construction drawings: reading, modelling, dimensioning, symbols, checking your own and other people’s work, and drawing reinforcement.'],
  tekLead: ['Zeven korte cursussen, van je eerste tekening lezen tot het werk van een ander controleren.', 'Seven short courses, from reading your first drawing to checking someone else’s work.'],
  tekNote: ['Je kunt elke cursus doen met het tekenprogramma dat je al gebruikt. De Tekeningstandaard beschrijft de afspraken over lijnen, schalen en teksten.', 'You can take each course with the drawing program you already use. The drawing standard describes the conventions for lines, scales and texts.'],
  detH1: ['Detailleren en materialen', 'Detailing and materials'],
  detTitle: ['Cursussen detailleren en materialen — OpenAEC Academy', 'Detailing and materials courses — OpenAEC Academy'],
  detDesc: ['Zeven korte cursussen over bouwdetails: opbouw van een gebouw, knooppunten, materialen, houtskeletbouw, standaarddetails, raakvlakken en toleranties.', 'Seven short courses on building details: how a building is put together, junctions, materials, timber frame, standard details, interfaces and tolerances.'],
  detLead: ['Zeven korte cursussen over hoe een gebouw in elkaar zit en waarom een aansluiting wel of niet werkt.', 'Seven short courses on how a building is put together and why a joint does or does not work.'],
  detNote: ['Maten en gewichten in de voorbeelden zijn gangbare waarden om mee te oefenen. Vraag voor een echt project altijd de gegevens van het gekozen product op.', 'Sizes and weights in the examples are common values for practice. For a real project, always ask for the data of the chosen product.'],
  fysH1: ['Bouwfysica', 'Building physics'],
  fysTitle: ['Cursussen bouwfysica — OpenAEC Academy', 'Building physics courses — OpenAEC Academy'],
  fysDesc: ['Acht korte cursussen over warmte, vocht, geluid, daglicht, koudebruggen, na-isoleren, akoestiek en zomercomfort. Elk met een rekenvoorbeeld, opdracht en meetpunt.', 'Eight short courses on heat, moisture, sound, daylight, thermal bridges, retrofitting insulation, acoustics and summer comfort. Each with a worked example, assignment and measure.'],
  fysLead: ['Acht korte cursussen over warmte, vocht, licht, lucht en geluid. Begin bij isolatie en vocht: de rest bouwt daarop voort.', 'Eight short courses on heat, moisture, light, air and sound. Start with insulation and moisture: the rest builds on them.'],
  fysNote: ['De eisen komen uit het Bbl zoals dat geldt vanaf 2 december 2026. De berekeningen zijn vereenvoudigd om van te leren. Voor een aanvraag reken je volgens de norm die het Bbl noemt.', 'The requirements come from the Dutch building decree (Bbl) as in force from 2 December 2026. The calculations are simplified for learning. For an application you calculate to the standard named in the Bbl.'],
  uitH1: ['Uitvoering en kwaliteit', 'Site work and quality'],
  uitTitle: ['Cursussen uitvoering en kwaliteit — OpenAEC Academy', 'Site work and quality courses — OpenAEC Academy'],
  uitDesc: ['Zeven korte cursussen over de bouwplaats: controleren, uitvoeren, meten, vastleggen, veilig werken, kwaliteitsborging en opleveren.', 'Seven short courses on the building site: inspecting, building, measuring, recording, working safely, quality assurance and handover.'],
  uitLead: ['Zeven korte cursussen voor iedereen die op de bouw kijkt, meet of beslist.', 'Seven short courses for everyone who looks, measures or decides on site.'],
  uitNote: ['Deze cursussen vervangen geen verplichte veiligheidsopleiding. Ga pas een bouwplaats op als de uitvoerder dat goedvindt, en volg altijd de regels die daar gelden.', 'These courses do not replace mandatory safety training. Only enter a site with the site manager’s permission, and always follow the rules that apply there.'],
  step: ['Stap', 'Step'],
  exam: ['Examen', 'Exam'],
  toExam: ['Maak het examen van stap', 'Take the exam of step'],
  examTitle: ['Examen wiskunde stap', 'Mathematics exam step'],
  examLead: ['Negen vragen, drie per onderwerp. Bij 7 goed heb je het gehaald.', 'Nine questions, three per subject. You pass with 7 right.'],
  examHow: ['Een rekenmachine mag. Je kunt het examen zo vaak maken als je wilt; de getallen zijn elke keer anders. Je beste score blijft in deze browser bewaard. Dit is een oefenexamen, geen officieel certificaat.', 'You may use a calculator. You can take the exam as often as you like; the numbers differ every time. Your best score is kept in this browser. This is a practice exam, not an official certificate.'],
  examCourses: ['Dit examen gaat over', 'This exam covers'],
  examJs: ['Het examen heeft JavaScript nodig. Zet dat aan in je browser.', 'The exam needs JavaScript. Turn it on in your browser.'],
  notYet: ['Nog niet gemaakt', 'Not taken yet'],
  needMath: ['Wiskunde die je hierbij nodig hebt', 'Mathematics you need for this'],
  comingNote: ['De cursussen voor de andere onderwerpen in dit domein volgen.', 'The courses for the other subjects in this domain will follow.'],
  goal: ['Wat je leert', 'What you learn'],
  explain: ['Uitleg', 'Explanation'],
  example: ['Voorbeeld', 'Example'],
  assignment: ['Opdracht', 'Assignment'],
  check: ['Controleer jezelf', 'Check yourself'],
  checkText: ['Bedenk eerst je eigen antwoord en klap dan open.', 'Think of your own answer first, then open.'],
  done: ['Meetpunt: wanneer beheers je dit?', 'Measure: when have you mastered this?'],
  more: ['Verder lezen', 'Read more'],
  prev: ['Vorige', 'Previous'],
  nextCourse: ['Volgende', 'Next'],
  know: ['Kennis en vaardigheden', 'Knowledge and skills'],
  comp: ['Competenties', 'Competencies'],
  subject: ['Onderwerp', 'Subject'],
  must: ['Wat je moet weten en kunnen', 'What you must know and be able to do'],
  level: ['Niveau', 'Level'],
  scaleTitle: ['Niveaus van kennis', 'Levels of knowledge'],
  scaleText: ['Bij elk onderwerp staat een niveau van 1 tot 6. Dat is het niveau dat een functie nodig heeft.', 'Every subject has a level from 1 to 6. That is the level a role needs.'],
  others: ['Andere routes', 'Other routes'],
  allBase: ['Bekijk alle acht onderdelen', 'View all eight parts'],
  full: ['Meetpunten, kennis en competenties', 'Measures, knowledge and competencies'],
  fullHint: ['Hoe je ziet dat iemand dit beheerst, en wat je ervoor moet leren', 'How to see that someone has mastered this, and what to learn for it'],
  approach: ['Zo pak je het aan', 'How to go about it'],
  practice: ['Voorbeeld uit de praktijk', 'Example from practice'],
  pitfalls: ['Hier gaat het vaak mis', 'Where it often goes wrong'],
  together: ['Je werkt samen met', 'You work with'],
  grow: ['Hierna kun je worden', 'After this you can become'],
  growth: ['Maak je groeiplan voor deze functie', 'Make your growth plan for this role'],
};
const LANGS = ['nl', 'en'];
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const pre = (i) => (i ? '/en' : '');
const aiLine = (code, i) => { const a = AI.bij('rollen', code); return a.length ? `<p>${['AI-skills', 'AI skills'][i]}: ${a.map((s) => `<a href="${pre(i)}/academy/ai-skills/${s.id}/">${esc(s.t[i])}</a>`).join(', ')}</p>` : ''; };

function link(key, i) {
  const l = data.links[key];
  if (!l) throw new Error(`Onbekende link: ${key}`);
  const exists = (p) => {
    const f = path.join(ROOT, p.split('#')[0], 'index.html');
    if (!fs.existsSync(f)) return false;
    const html = fs.readFileSync(f, 'utf8');
    if (/http-equiv="refresh"/i.test(html)) throw new Error(`Link gaat naar een doorverwijzing: ${p}`);
    if (p.includes('#') && !html.includes(`id="${p.split('#')[1]}"`)) throw new Error(`Anker bestaat niet: ${p}`);
    return true;
  };
  if (i && exists('/en' + l[0])) return `<a href="/en${l[0]}">${esc(l[2])}</a>`;
  if (!exists(l[0])) throw new Error(`Pagina bestaat niet: ${l[0]}`);
  return `<a href="${l[0]}"${i ? ' hreflang="nl"' : ''}>${esc(l[1 + i])}</a>${i ? T.dutch[1] : ''}`;
}
const learn = (keys, i) => !keys.length ? '' : `<p class="fp-learn"><strong>${T.learn[i]}:</strong> ${keys.map((k) => link(k, i)).join(', ')}</p>`;

const block = (b, i) => `<div class="fp-block"><h3>${esc(b[0][i])}</h3><p>${esc(b[1][i])}</p>${learn(b[2] || [], i)}</div>`;
const ladders = data.routes.filter((r) => !r.roles);
const roles = data.routes.find((r) => r.roles);
// de leerlijnen op het overzicht, in drie groepen van vier
const GROUPS = [
  [['Ontwerpen en uitwerken', 'Design and development'], ['Van idee naar tekeningen waarmee je kunt bouwen.', 'From idea to drawings you can build from.'], ['architect', 'bouwkundig', 'constructief', 'detailengineering']],
  [['Adviseren en digitaliseren', 'Advice and digitalisation'], ['De techniek, de regels en de gegevens op orde.', 'Getting technology, rules and data right.'], ['installatie', 'bouwfysica-en-regelgeving', 'energieadviseur', 'bouw-en-ict']],
  [['Ontwikkelen, beheren en leiden', 'Development, operation and management'], ['Projecten mogelijk maken en gebouwen goed laten werken.', 'Making projects possible and buildings work well.'], ['projectontwikkelaar', 'vastgoedkunde', 'facility-management', 'manager']],
];
if (GROUPS.flatMap((g) => g[2]).sort().join() !== ladders.map((r) => r.slug).sort().join()) throw new Error('GROUPS en de routes lopen niet gelijk');
const fcode = (c) => `F-${c}`;

// per functie: de route, de laag eronder en de laag erboven
const place = {};
for (const r of data.routes) {
  for (const list of [r.levels, r.side ? r.side.levels : []]) list.forEach((l, n) => {
    place[l[0]] = { r, l, before: r.roles ? null : list[n - 1], after: r.roles ? null : list[n + 1], first: !r.roles && list === r.levels && !n };
  });
}
// per onderwerp: de titel en de functies die het nodig hebben
const subjects = {};
for (const [d, , , list] of domains) list.forEach((s, n) => { subjects[`${d}-${String(n + 1).padStart(2, '0')}`] = { uses: [] }; });
for (const [role, rows] of Object.entries(kennis)) for (const k of rows) {
  const s = subjects[codeOf(role, k.t[0])];
  s.uses.push([role, k.n]);
}
for (const [d, , , list] of domains) list.forEach((s, n) => {
  const nl = s.split('=')[0].replace(/^[A-Z0-9]+:/, '');
  const row = Object.values(kennis).flat().find((k) => k.t[0] === nl);
  subjects[`${d}-${String(n + 1).padStart(2, '0')}`].t = row.t;
});
for (const c of Object.keys(cursussen)) if (!subjects[c]) throw new Error(`Cursus zonder onderwerp: ${c}`);
const roleLink = (c, i) => `<a href="${pre(i)}${HUB}${place[c].r.slug}/#${c.toLowerCase()}" title="${esc(place[c].l[1][i])}">${fcode(c)}</a>`;
const uses = (code, i) => `<ul class="fp-uses">${subjects[code].uses.map(([c, n]) => `<li>${roleLink(c, i)} <span>${n}</span></li>`).join('')}</ul>`;
const courseUrl = (code, i) => `${pre(i)}${DOM}${domainSlug[code.slice(0, 3)]}/${cursussen[code].slug}/`;

function hub(i) {
  const tower = (r) => {
    const url = `${pre(i)}${HUB}${r.slug}/`;
    const floors = [...r.levels].reverse().map((l) => `<li><a href="${url}#${l[0].toLowerCase()}"><b>${fcode(l[0])}</b><span>${esc(l[1][i])}</span></a></li>`).join('\n            ');
    return `<div class="fp-tower${r.draft ? ' is-draft' : ''}">
          <h3><a href="${url}">${esc(r.title[i])}</a>${r.draft ? `<span class="fp-tag">${T.draft[i]}</span>` : ''}</h3>
          <ol class="fp-floors" reversed>
            ${floors}
          </ol>
        </div>`;
  };
  const towers = GROUPS.map(([t, d, list]) => `<div class="fp-group"><h2>${esc(t[i])}</h2><p>${esc(d[i])}</p></div>
        <div class="fp-towers">
        ${list.map((s) => tower(ladders.find((r) => r.slug === s))).join('\n        ')}
        </div>`).join('\n        ');
  return `<section class="fp-building" aria-label="${T.buildingLabel[i]}">
        ${towers}
        <div class="fp-base" id="basis">
          <h2>${esc(data.basis.title[i])}</h2>
          <p>${esc(data.basis.lead[i])} <a href="${pre(i)}${basis.PAD}">${T.allBase[i]}</a></p>
          ${basis.tegels(data.basis.blocks, i)}
        </div>
      </section>

      <h2>${T.how[i]}</h2>
      <p class="fp-text">${T.howText[i]}</p>
      <p class="fp-text">${T.switchText[i]}</p>

      <h2>${esc(data.attitude.title[i])}</h2>
      <p class="fp-text">${esc(data.attitude.lead[i])}</p>
      <div class="fp-blocks">
        ${data.attitude.blocks.map((b) => block(b, i)).join('\n        ')}
      </div>

      <h2>${T.roles[i]}</h2>
      <p class="fp-text">${T.rolesText[i]}</p>
      <div class="fp-blocks">
        ${roles.levels.map((l) => `<div class="fp-block"><h3><a href="${pre(i)}${HUB}${roles.slug}/#${l[0].toLowerCase()}">${fcode(l[0])} ${esc(l[1][i])}</a></h3><p>${esc(details[l[0]].doel[i])}</p></div>`).join('\n        ')}
      </div>

      <h2>${T.domains[i]}</h2>
      <p class="fp-text">${T.domHub[i]}</p>
      <p class="fp-text"><a href="${pre(i)}${DOM}">${T.toDomains[i]}</a></p>

      <h2>${T.source[i]}</h2>
      <p class="fp-text">${T.sourceText[i]}</p>
      <p class="fp-text">${T.sourceText2[i]}</p>`;
}

const subjectLink = (code, i) => `<a class="fp-id" href="${cursussen[code] ? courseUrl(code, i) : `${pre(i)}${DOM}#${code.toLowerCase()}`}">${code}</a>`;

function card(code, i) {
  const p = place[code];
  const row = (k, v) => `<div><dt>${T[k][i]}</dt><dd>${v}</dd></div>`;
  const to = (l) => `<a href="#${l[0].toLowerCase()}">${fcode(l[0])}</a> ${esc(l[1][i])}`;
  return `<dl class="fp-card">${row('codeName', fcode(code))}${row('routeName', esc(p.r.title[i]))}${p.before ? row('after', to(p.before)) : p.first ? row('after', `<a href="${pre(i)}${HUB}#basis">${T.basisShort[i]}</a>`) : ''}${p.after ? row('next', to(p.after)) : ''}</dl>`;
}

function level(l, i) {
  const d = details[l[0]];
  if (!d || l.length !== 6 || !meet[l[0]]) throw new Error(`Profiel niet compleet: ${l[0]}`);
  const know = kennis[l[0]];
  if (!know) throw new Error(`Kennis ontbreekt: ${l[0]}`);
  let no = 0;
  const field = (name, body, cls) => `<div class="fp-field${cls ? ` ${cls}` : ''}"><h4><span>${++no}.</span> ${T[name][i]}</h4>${body}</div>`;
  const table = `<table class="fp-know"><thead><tr><th scope="col">${T.subject[i]}</th><th scope="col">${T.must[i]}</th><th scope="col">${T.level[i]}</th></tr></thead><tbody>${know.map((k) => `<tr><th scope="row">${esc(k.t[i])} ${subjectLink(codeOf(l[0], k.t[0]), i)}</th><td>${esc(k.d[i])}</td><td title="${esc(scale[k.n - 1][i])}"><span class="fp-short">${T.level[i]} </span>${k.n}<span class="fp-bar" style="--n:${k.n}"></span></td></tr>`).join('')}</tbody></table>`;
  const ph = fasen[l[0]];
  if (ph && ph.length !== 3) throw new Error(`Drie fasen nodig: ${l[0]}`);
  const phases = !ph ? '' : `
          <div class="fp-phases"><h4>${T.phases[i]}</h4><ol>${ph.map((x, n) => `<li><strong>${T.phaseNames[n][i]}</strong><span>${esc(x[i])}</span></li>`).join('')}</ol></div>`;
  const list = (a) => `<ul>${a.map((x) => `<li>${esc(x[i])}</li>`).join('')}</ul>`;
  const words = d.comp.split(' ').map((c) => { if (!comp[c]) throw new Error(`Onbekende competentie: ${c}`); return comp[c][i]; }).join(', ');
  const w = uitwerking[l[0]];
  const f = {};
  f.plek = field('plek', `${card(l[0], i)}<p>${esc(d.plek[i])}</p>`);
  f.doel = field('doel', `<p class="fp-goal">${esc(d.doel[i])}</p><p>${esc(meet[l[0]].waarom[i])}</p>`);
  f.tasks = field('tasks', list(l[3]));
  f.resp = field('resp', list(d.resp));
  f.products = field('products', list(l[5]), 'fp-result-box');
  f.measure = field('measure', `<dl class="fp-meet">${meet[l[0]].punten.map((m) => `<div><dt>${esc(m.t[i])}</dt><dd>${esc(m.d[i])}</dd></div>`).join('')}</dl>`);
  f.know = field('know', list(d.know) + table);
  f.comp = field('comp', `<p>${esc(words[0].toUpperCase() + words.slice(1))}.</p>`);
  const work = !w ? '' : `
          <div class="fp-work">
            <div><h4>${T.approach[i]}</h4><ol>${w.stappen.map((x) => `<li>${esc(x[i])}</li>`).join('')}</ol></div>
            <div><h4>${T.practice[i]}</h4><p>${esc(w.voorbeeld[i])}</p><h4>${T.pitfalls[i]}</h4>${list(w.fouten)}
              <h4>${T.together[i]}</h4><p>${esc(w.samen[i])}</p><h4>${T.grow[i]}</h4><p>${esc(w.groei[i])}</p></div>
          </div>`;
  return `<li class="fp-level" id="${l[0].toLowerCase()}">
          <div class="fp-head"><b>${fcode(l[0])}</b><div><h3>${esc(l[1][i])}</h3><p>${esc(l[2][i])}</p></div></div>
          <div class="fp-body">
          <div class="fp-top">${f.plek}${f.doel}</div>
          <div class="fp-three">${f.tasks}${f.resp}${f.products}</div>${phases}${work}
          <details class="fp-more"><summary><strong>${T.full[i]}</strong><span>${T.fullHint[i]}</span></summary>
            ${f.measure}
            ${f.know}
            ${f.comp}
          </details>
          <div class="fp-foot">${learn(l[4], i)}<p><a href="${pre(i)}/academy/leerplan/groeiplan/?functie=${l[0].toLowerCase()}">${T.growth[i]}</a></p>${aiLine(l[0], i)}</div>
        </div></li>`;
}

function route(r, i) {
  const levels = r.levels.map((l) => level(l, i)).join('\n        ');
  const stairs = (ls) => `<ol class="fp-stairs" style="--c:${ls.length}">${ls.map((l, n) => `<li style="--n:${n}"><a href="#${l[0].toLowerCase()}"><b>${fcode(l[0])}</b><span>${esc(l[1][i])}</span></a></li>`).join('')}</ol>`;
  const tiles = `<ul class="fp-tiles">${r.levels.map((l) => `<li><a href="#${l[0].toLowerCase()}"><b>${fcode(l[0])}</b><strong>${esc(l[1][i])}</strong><span>${esc(l[2][i])}</span></a></li>`).join('')}</ul>`;
  const steps = !r.steps ? '' : `
      <h2>${esc(r.steps.title[i])}</h2>
      <p class="fp-text">${esc(r.steps.lead[i])}</p>
      <div class="fp-blocks">
        ${r.steps.items.map((b) => block(b, i)).join('\n        ')}
      </div>`;
  const side = !r.side ? '' : `
      <h2>${esc(r.side.title[i])}</h2>
      <p class="fp-text">${esc(r.side.lead[i])}</p>
      <nav aria-label="${T.jump[i]}">${stairs(r.side.levels)}</nav>
      <ol class="fp-ladder">
        ${r.side.levels.map((l) => level(l, i)).join('\n        ')}
      </ol>`;
  const tracks = !r.tracks ? '' : `
      <h2 id="materiaal">${esc(r.tracks.title[i])}</h2>
      <p class="fp-text">${esc(r.tracks.lead[i])}</p>
      <div class="fp-tracks${r.tracks.items.length === 4 ? ' is-four' : ''}">
        ${r.tracks.items.map((m) => `<div class="fp-block"><h3>${esc(m[0][i])}</h3><p>${esc(m[1][i])}</p><ul class="fp-list">${m[2].map((x) => `<li>${esc(x[i])}</li>`).join('')}</ul>${learn(m[3], i)}</div>`).join('\n        ')}
      </div>`;
  const others = data.routes.filter((o) => o !== r).map((o) => `<li><a href="${pre(i)}${HUB}${o.slug}/">${esc(o.title[i])}</a></li>`).join('');
  return `<p class="fp-note">${esc(r.note[i])}</p>
      <h2 class="fp-first">${r.roles ? T.list[i] : T.ladder[i]}</h2>
      <nav aria-label="${T.jump[i]}">${r.roles ? tiles : `${stairs(r.levels)}<p class="fp-ground"><strong>${T.start[i]}:</strong> <a href="${pre(i)}${basis.PAD}">${esc(data.basis.title[i])}</a>. ${T.startText[i]}</p>`}</nav>
      <ol class="fp-ladder${r.roles ? ' is-roles' : ''}">
        ${levels}
      </ol>${steps}${side}${tracks}
      ${scaleBlock(i)}
      <h2>${T.others[i]}</h2>
      <ul class="fp-others">${others}</ul>`;
}

const scaleBlock = (i) => `<h2 id="niveaus">${T.scaleTitle[i]}</h2>
      <p class="fp-text">${T.scaleText[i]}</p>
      <ol class="fp-scale">${scale.map((x) => `<li>${esc(x[i])}</li>`).join('')}</ol>`;

function domainsPage(i) {
  const nav = domains.map((d) => `<li><a href="#${d[0].toLowerCase()}"><b>${d[0]}</b> ${esc(d[1][i])}</a></li>`).join('');
  const sections = domains.map(([code, title, keys, list]) => {
    const own = domainSlug[code];
    const rows = list.map((s, n) => {
      const c = `${code}-${String(n + 1).padStart(2, '0')}`;
      const name = esc(subjects[c].t[i]);
      return `<tr id="${c.toLowerCase()}"><th scope="row"><b>${c}</b> ${cursussen[c] ? `<a href="${courseUrl(c, i)}">${name}</a>` : name}</th><td>${uses(c, i)}</td></tr>`;
    }).join('\n          ');
    const info = own ? `<p class="fp-text"><a href="${pre(i)}${DOM}${own}/">${T.toDomain[i]}</a></p>`
      : `<p class="fp-text">${T.prep[i]}${keys.length ? ` ${T.prepLearn[i]} ${keys.map((k) => link(k, i)).join(', ')}.` : ''}</p>`;
    return `<h2 id="${code.toLowerCase()}">${esc(title[i])} <span class="fp-id">${code}</span></h2>
      ${info}
      <table class="fp-know fp-domain"><thead><tr><th scope="col">${T.subject[i]}</th><th scope="col">${T.neededBy[i]}</th></tr></thead><tbody>
          ${rows}
      </tbody></table>`;
  }).join('\n\n      ');
  return `<h2>${T.domHow[i]}</h2>
      <p class="fp-text">${T.domHowText[i]}</p>
      <nav class="fp-jump" aria-label="${T.domains[i]}"><ul>${nav}</ul></nav>
      ${sections}

      ${scaleBlock(i)}`;
}

const coursesOf = (d) => Object.keys(cursussen).filter((c) => c.startsWith(`${d}-`));

const courseItem = (c, i) => `<li><div><span class="fp-id">${c}</span><h3><a href="${courseUrl(c, i)}">${esc(subjects[c].t[i])}</a></h3><p>${esc(cursussen[c].doel[i])}</p></div><div><h4>${T.neededBy[i]}</h4>${uses(c, i)}</div></li>`;
const examUrl = (n, i) => `${pre(i)}${DOM}${domainSlug.WIS}/examen-${n}/`;
const examLink = (n, i) => `<p class="fp-text fp-toexam"><a href="${examUrl(n, i)}">${T.toExam[i]} ${n}</a> <span data-wis-stand="${n}">${T.notYet[i]}</span></p>`;

function mathPage(i) {
  return `<p class="fp-note">${T.wisNote[i]}</p>
      ${stappen.map((s, n) => `<h2 id="stap-${n + 1}">${T.step[i]} ${n + 1}: ${esc(s.t[i])}</h2>
      <p class="fp-text">${esc(s.d[i])}</p>
      <ol class="fp-courses">
        ${s.c.map((c) => courseItem(c, i)).join('\n        ')}
      </ol>
      ${examLink(n + 1, i)}`).join('\n      ')}
      ${scaleBlock(i)}
      <p class="fp-text"><a href="${pre(i)}${DOM}">${T.toDomains[i]}</a></p>`;
}

function examPage(n, i) {
  return `<p class="fp-text">${T.examHow[i]}</p>
      <p class="fp-text">${T.examCourses[i]}: ${stappen[n - 1].c.map((c) => `<a data-wis="${c}" href="${courseUrl(c, i)}">${esc(subjects[c].t[i])}</a>`).join(', ')}.</p>
      <p class="fp-text" data-wis-stand="${n}">${T.notYet[i]}</p>
      <div data-wis-examen="${n}"><noscript><p>${T.examJs[i]}</p></noscript></div>
      <nav class="fp-pager"><a href="${pre(i)}${DOM}${domainSlug.WIS}/#stap-${n}"><span>${T.prev[i]}</span> ${T.step[i]} ${n}: ${esc(stappen[n - 1].t[i])}</a>${stappen[n] ? `<a href="${pre(i)}${DOM}${domainSlug.WIS}/#stap-${n + 1}"><span>${T.nextCourse[i]}</span> ${T.step[i]} ${n + 1}: ${esc(stappen[n].t[i])}</a>` : '<span></span>'}</nav>`;
}

function domainPage(d, i) {
  if (d === 'WIS') return mathPage(i);
  const all = domains.find((x) => x[0] === d)[3].length === coursesOf(d).length;
  return `<p class="fp-note">${T[`${d.toLowerCase()}Note`][i]}</p>
      <h2>${T.courses[i]}</h2>
      <ol class="fp-courses">
        ${coursesOf(d).map((c) => courseItem(c, i)).join('\n        ')}
      </ol>${all ? '' : `
      <p class="fp-text">${T.comingNote[i]}</p>`}
      ${scaleBlock(i)}
      <p class="fp-text"><a href="${pre(i)}${DOM}">${T.toDomains[i]}</a></p>`;
}

const figure = (c, i) => {
  if (!figuren[c]) return '';
  const f = figuren[c](i);
  return `\n      <figure class="fp-figure">${f.svg.replace(/\n/g, '')}<figcaption>${esc(f.uitleg[i])}</figcaption></figure>`;
};

function coursePage(c, i) {
  const k = cursussen[c];
  const list = coursesOf(c.slice(0, 3));
  const at = list.indexOf(c);
  const step = (x, name) => x ? `<a href="${courseUrl(x, i)}"><span>${T[name][i]}</span> ${esc(subjects[x].t[i])}</a>` : '<span></span>';
  const stap = stappen.findIndex((s) => s.c.includes(c)) + 1;
  const math = (nodig[c] || []).filter((x) => cursussen[x]);
  return `<p class="fp-note">${stap ? `${T.step[i]} ${stap}: ${esc(stappen[stap - 1].d[i])}` : T[`${c.slice(0, 3).toLowerCase()}Note`][i]}</p>${math.length ? `
      <p class="fp-text"><strong>${T.needMath[i]}:</strong> ${math.map((x) => `<a href="${courseUrl(x, i)}">${esc(subjects[x].t[i])}</a>`).join(', ')}.</p>` : ''}
      <h2>${T.explain[i]}</h2>
      <div class="fp-blocks">
        ${k.uitleg.map((b) => block(b, i)).join('\n        ')}
      </div>${figure(c, i)}
      <h2>${T.example[i]}</h2>
      <p class="fp-text"><strong>${esc(k.voorbeeld[0][i])}</strong></p>
      <ol class="fp-text fp-steps">${k.voorbeeld.slice(1).map((x) => `<li>${esc(x[i])}</li>`).join('')}</ol>
      <h2>${T.assignment[i]}</h2>
      <p class="fp-text">${esc(k.opdracht[i])}</p>
      <h2>${T.check[i]}</h2>
      <p class="fp-text">${T.checkText[i]}</p>
      <div class="fp-check">${k.vragen.map(([q, a]) => `<details><summary>${esc(q[i])}</summary><p>${esc(a[i])}</p></details>`).join('')}</div>
      <h2>${T.done[i]}</h2>
      <p class="fp-text">${esc(k.meet[i])}</p>
      ${stap ? examLink(stap, i) : ''}
      <h3 class="fp-sub">${T.neededBy[i]}</h3>
      ${uses(c, i)}
      <h3 class="fp-sub">${T.more[i]}</h3>
      <ul class="fp-list">${k.links.map((x) => `<li>${link(x, i)}</li>`).join('')}</ul>
      <nav class="fp-pager">${step(list[at - 1], 'prev')}${step(list[at + 1], 'nextCourse')}</nav>`;
}

function schema(url, name, i, parents) {
  const page = SITE + url;
  const crumbs = [['Home', `${SITE}${pre(i)}/`], ['Academy', `${SITE}${pre(i)}/academy/`], ...parents.map((p) => [p[0], `${SITE}${pre(i)}${p[1]}`]), [name, page]];
  const json = {
    '@context': 'https://schema.org',
    '@graph': [
      { '@type': 'WebPage', '@id': `${page}#webpage`, url: page, name, inLanguage: LANGS[i], isPartOf: { '@id': `${SITE}/#website` }, breadcrumb: { '@id': `${page}#breadcrumb` } },
      { '@type': 'BreadcrumbList', '@id': `${page}#breadcrumb`, itemListElement: crumbs.map((c, n) => ({ '@type': 'ListItem', position: n + 1, name: c[0], item: c[1] })) },
    ],
  };
  return `<!-- schema:start -->\n  <script type="application/ld+json">\n${JSON.stringify(json, null, 2).replace(/^/gm, '  ')}\n  </script>\n  <!-- schema:end -->`;
}

function page(sub, i, o) {
  const src = fs.readFileSync(path.join(ROOT, pre(i), FROM, 'index.html'), 'utf8').replace(/\r\n/g, '\n');
  const must = (s, re, to) => { if (!re.test(s)) throw new Error(`Niet gevonden: ${re}`); return s.replace(re, () => to); };
  const url = `${pre(i)}${sub}`;
  let h = must(src, /<link rel="stylesheet" href="\/academy\/implementatie-supercloud\/profiel\.css[^>]*>/, `<link rel="stylesheet" href="${HUB}functieprofielen.css?v=${CSS}">\n  <link rel="stylesheet" href="${basis.CSS}">`);
  h = must(h, /\s*<script src="\/academy\/implementatie-supercloud\/profiel\.js[^>]*><\/script>/, o.script || '');
  h = must(h, /<!-- schema:start -->[\s\S]*?<!-- schema:end -->/, schema(url, o.name, i, o.up || []));
  const tabs = h.match(/<!-- academy-tabs:start -->[\s\S]*?<!-- academy-tabs:end -->/)[0];
  h = must(h, /<main id="main">[\s\S]*?<\/main>/, `<main id="main">
  ${tabs}

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label"><a href="${pre(i)}${o.up ? o.up[o.up.length - 1][1] : '/academy/'}" style="color: inherit; text-decoration: none;">${o.up ? esc(o.up[o.up.length - 1][0]) : 'Academy'}</a></p>
      <h1>${esc(o.h1)}</h1>
      <p class="lead">${esc(o.lead)}</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="fp-wrap">
      ${o.body}
    </div>
  </div></section>
  </main>`);
  h = h.split(FROM).join(sub);
  h = must(h, /<title>[^<]*<\/title>/, `<title>${esc(o.title)}</title>`);
  for (const [re, val] of [[/<meta name="description" content="[^"]*">/, `<meta name="description" content="${esc(o.desc)}">`], [/<meta property="og:title" content="[^"]*">/, `<meta property="og:title" content="${esc(o.title)}">`], [/<meta property="og:description" content="[^"]*">/, `<meta property="og:description" content="${esc(o.desc)}">`], [/<meta name="twitter:title" content="[^"]*">/, `<meta name="twitter:title" content="${esc(o.title)}">`], [/<meta name="twitter:description" content="[^"]*">/, `<meta name="twitter:description" content="${esc(o.desc)}">`]]) h = must(h, re, val);
  const file = path.join(ROOT, url, 'index.html');
  if (fs.existsSync(file) && fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n') === h) return 0;
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, h);
  return 1;
}

let written = 0;
const made = [HUB];
for (const i of [0, 1]) {
  written += page(HUB, i, { title: T.hubTitle[i], desc: T.hubDesc[i], name: T.profiles[i], h1: T.profiles[i], lead: T.hubLead[i], body: hub(i) });
  for (const r of data.routes) {
    const title = `${T.profile[i]} ${r.title[i].toLowerCase().replace(/\b(fm|ict|it)\b/g, (m) => m.toUpperCase())} — OpenAEC Academy`;
    written += page(`${HUB}${r.slug}/`, i, { title, desc: `${r.short[i]} ${r.lead[i]}`, name: r.title[i], h1: r.title[i], lead: r.lead[i], up: [[T.profiles[i], HUB]], body: route(r, i) });
    if (!i) made.push(`${HUB}${r.slug}/`);
  }
  const up = [[T.profiles[i], HUB]];
  written += page(DOM, i, { title: T.domTitle[i], desc: T.domDesc[i], name: T.domains[i], h1: T.domains[i], lead: T.domLead[i], up, body: domainsPage(i) });
  if (!i) made.push(DOM);
  up.push([T.domains[i], DOM]);
  // per domein met cursussen staan titel en tekst in T onder de domeincode in kleine letters
  for (const [d, own] of Object.entries(domainSlug)) {
    const x = (k) => T[d.toLowerCase() + k][i];
    written += page(`${DOM}${own}/`, i, { title: x('Title'), desc: x('Desc'), name: x('H1'), h1: x('H1'), lead: x('Lead'), up, body: domainPage(d, i), script: d === 'WIS' && EXAM_JS });
    if (!i) made.push(`${DOM}${own}/`);
    for (const c of coursesOf(d)) {
      const name = subjects[c].t[i];
      written += page(`${DOM}${own}/${cursussen[c].slug}/`, i, { title: `${c} ${name} — OpenAEC Academy`, desc: cursussen[c].doel[i], name, h1: `${c} ${name}`, lead: cursussen[c].doel[i], up: [...up, [x('H1'), `${DOM}${own}/`]], body: coursePage(c, i), script: d === 'WIS' && EXAM_JS });
      if (!i) made.push(`${DOM}${own}/${cursussen[c].slug}/`);
    }
    if (d === 'WIS') stappen.forEach((s, n) => {
      const h1 = `${T.examTitle[i]} ${n + 1}: ${s.t[i].toLowerCase()}`;
      written += page(`${DOM}${own}/examen-${n + 1}/`, i, { title: `${h1} — OpenAEC Academy`, desc: `${h1}. ${T.examLead[i]}`, name: h1, h1, lead: T.examLead[i], up: [...up, [x('H1'), `${DOM}${own}/`]], body: examPage(n + 1, i), script: EXAM_JS });
      if (!i) made.push(`${DOM}${own}/examen-${n + 1}/`);
    });
  }
}

const mapFile = path.join(ROOT, 'sitemap.xml');
let map = fs.readFileSync(mapFile, 'utf8');
const urls = ['', '/en'].flatMap((p) => made.map((u) => p + u)).filter((u) => !map.includes(`<loc>${SITE}${u}</loc>`));
if (urls.length) {
  const nl = map.includes('\r\n') ? '\r\n' : '\n';
  map = map.replace('</urlset>', () => urls.map((u) => `  <url><loc>${SITE}${u}</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>${nl}`).join('') + '</urlset>');
  fs.writeFileSync(mapFile, map);
}
console.log(`Functieprofielen: ${written} pagina's geschreven, ${urls.length} regels in de sitemap`);
