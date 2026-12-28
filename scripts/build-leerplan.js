/**
 * build-leerplan.js
 *
 * Bouwt /academy/leerplan/ (overzicht, groeiplan, algemene vaardigheden, voor je bureau) in het
 * Nederlands en Engels uit content/leerplan.js. Functies, onderwerpen en cursussen komen uit
 * content/functieprofielen*.js; draai dit script dus na build-functieprofielen.js.
 * Kop, menu en voet komen van /academy/implementatie-supercloud/. Vult sitemap.xml aan.
 * Het Word-sjabloon maakt scripts/build-leerplan-docx.py uit dezelfde inhoud.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const plan = require('../content/leerplan.js');
const data = require('../content/functieprofielen.js');
const { details } = require('../content/functieprofielen-details.js');
const { scale, kennis } = require('../content/functieprofielen-kennis.js');
const { meet } = require('../content/functieprofielen-meetpunten.js');
const { domains, slug: domainSlug, codeOf, addDomain } = require('../content/functieprofielen-domeinen.js');
const { links: courseLinks, cursussen } = require('../content/functieprofielen-cursussen.js');
Object.assign(data.links, courseLinks);
require('../content/functieprofielen-plan.js')({ data, details, meet, kennis });
require('../content/functieprofielen-beroepen.js')({ data, details, meet, kennis }, addDomain);

const basis = require('../content/leerplan-basis.js');

const ROOT = path.join(__dirname, '..');
const SITE = 'https://open-aec.com';
const FROM = '/academy/implementatie-supercloud/';
const HUB = '/academy/leerplan/';
const FP = '/academy/functieprofielen/';
const V = '20261222c';
const LANGS = ['nl', 'en'];
const pre = (i) => (i ? '/en' : '');
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const ico = (n) => `<svg class="ico" aria-hidden="true" focusable="false"><use href="/shared/icons.svg?v=20261016#i-${n}"/></svg>`;
const T = {
  plan: ['Leerplan', 'Learning plan'],
  groei: ['Groeiplan', 'Growth plan'],
  basis: data.basis.title,
  skills: ['Algemene vaardigheden', 'General skills'],
  bureau: ['Leerplan voor je bureau', 'Learning plan for your firm'],
};
const exists = (p) => fs.existsSync(path.join(ROOT, p.split('#')[0], 'index.html'));
function link([url, nl, en], i) {
  if (!exists(url) && !url.startsWith(HUB)) throw new Error(`Pagina bestaat niet: ${url}`);
  if (!i) return `<a href="${url}">${esc(nl)}</a>`;
  return exists('/en' + url) || url.startsWith(HUB) ? `<a href="/en${url}">${esc(en)}</a>` : `<a href="${url}" hreflang="nl">${esc(en)}</a> (in Dutch)`;
}
const routeOf = (slug) => { const r = data.routes.find((x) => x.slug === slug); if (!r) throw new Error(`Onbekende route: ${slug}`); return r; };
const roles = data.routes.flatMap((r) => [...r.levels, ...(r.side ? r.side.levels : [])].map((l) => ({ r, l, side: !r.levels.includes(l) })));
const nDraft = roles.filter((x) => x.r.draft).length;
const nSubjects = domains.reduce((n, d) => n + d[3].length, 0);
const nCourses = Object.keys(cursussen).length;
const items = (a, i) => `<ul>${a.map((x) => `<li>${esc(x[i])}</li>`).join('')}</ul>`;
const btn = (url, label, cls) => `<a class="btn ${cls}" href="${url}">${label}</a>`;

function hub(i) {
  const P = (nl, en) => [nl, en][i];
  const u = (s) => `${pre(i)}${HUB}${s}`;
  const groups = plan.groepen.map((g) => {
    const r = routeOf(g.route);
    const levels = g.side ? r.side.levels : r.levels;
    const base = `${pre(i)}${FP}${r.slug}/`;
    return `<li class="lp-group">
          <h3>${esc(g.t[i])}</h3>
          <p>${esc(g.d[i])}</p>
          <ol class="lp-steps" aria-label="${P('Functies, van begin tot top', 'Roles, from start to top')}">${levels.map((l) => `<li><a href="${base}#${l[0].toLowerCase()}"><b>${l[0]}</b> ${esc(l[1][i])}</a></li>`).join('')}</ol>
          <p class="lp-start">${P('Begin met', 'Start with')}: ${g.extra.map((e) => link(e, i)).join(', ')}</p>
          ${r.draft ? `<p class="lp-draft">${P('Voorstel, nog niet vastgesteld', 'Proposal, not yet adopted')}</p>` : ''}
        </li>`;
  }).join('\n        ');
  const others = ['installatie', 'energieadviseur', 'vastgoedkunde', 'deelfuncties'].map((s) => `<a href="${pre(i)}${FP}${s}/">${esc(routeOf(s).title[i])}</a>`).join(', ');
  const state = [
    [P('Functies per vakgroep', 'Roles per discipline'), P(`${roles.length} functies met doel, taken, verantwoordelijkheden, eindproducten en meetpunten; ${nDraft} daarvan zijn nog een voorstel`, `${roles.length} roles with purpose, tasks, responsibilities, deliverables and measures; ${nDraft} of these are still a proposal`), 0, `${pre(i)}${FP}`, P('Functieprofielen', 'Job profiles')],
    [P('Taken in drie fasen en persoonlijke ontwikkeling', 'Tasks in three phases and personal development'), P('Voor elke functie in te vullen en te bewaren', 'To fill in and save for every role'), 1, u('groeiplan/'), T.groei[i]],
    [P('Kennis per functie', 'Knowledge per role'), P(`${nSubjects} onderwerpen met een code en een niveau`, `${nSubjects} subjects with a code and a level`), 1, `${pre(i)}${FP}domeinen/`, P('Kennisdomeinen', 'Knowledge domains')],
    [P('Cursussen per onderwerp', 'Courses per subject'), P(`${nCourses} korte cursussen klaar; de andere onderwerpen volgen`, `${nCourses} short courses ready; the other subjects will follow`), 0, `${pre(i)}/academy/leren/#cursussen`, P('Cursussen', 'Courses')],
    [P('Algemene vaardigheden', 'General skills'), P(`${plan.modules.length} modules met opdracht en meetpunt`, `${plan.modules.length} modules with assignment and measure`), 1, u('algemene-vaardigheden/'), T.skills[i]],
    [P('Kennis van het eigen bureau', 'Knowledge of your own firm'), P('Een opzet die elk bureau zelf invult', 'An outline that every firm fills in itself'), 1, u('je-bureau/#eigen'), T.bureau[i]],
    [P('Toetsen', 'Tests'), P('Vragen of opdrachten bij elke cursus; een certificaat alleen bij de opleidingen', 'Questions or assignments with every course; a certificate only with the training programmes'), 0, `${pre(i)}/academy/leren/#opleidingen`, P('Opleidingen', 'Training')],
    [P('Evaluatie', 'Evaluation'), P('Vragen voor na een cursus, elk kwartaal en elk jaar', 'Questions for after a course, every quarter and every year'), 1, u('je-bureau/#evaluatie'), P('Evaluatievragen', 'Evaluation questions')],
  ];
  return `<ul class="lp-doors">
        <li><h2><a href="${u('groeiplan/')}">${T.groei[i]}</a></h2><p>${P('Kies je functie, vul in waar je staat en zie wat je nog moet leren.', 'Choose your role, fill in where you stand and see what you still have to learn.')}</p></li>
        <li><h2><a href="${u('algemene-vaardigheden/')}">${T.skills[i]}</a></h2><p>${P('Schrijven, plannen, controleren, samenwerken, overleggen en adviseren.', 'Writing, planning, checking, working together, meetings and advising.')}</p></li>
        <li><h2><a href="${u('je-bureau/')}">${T.bureau[i]}</a></h2><p>${P('Maak een eigen opleidings- en ontwikkelplan, met een sjabloon.', 'Make your own training and development plan, with a template.')}</p></li>
      </ul>

      <h2 id="basis">${T.basis[i]}</h2>
      <p class="lp-text">${esc(data.basis.lead[i])} <a href="${u('basis/')}">${P('Bekijk alle acht onderdelen', 'View all eight parts')}</a></p>
      ${basis.tegels(data.basis.blocks, i)}

      <h2>${P('Hoe wij naar leren kijken', 'How we see learning')}</h2>
      <div class="lp-four">
        ${plan.visie.map((v) => `<div><h3>${esc(v[0][i])}</h3><p>${esc(v[1][i])}</p></div>`).join('\n        ')}
      </div>

      <h2>${P('Zo groei je naar een volgende functie', 'How you grow to the next role')}</h2>
      <ol class="lp-route">
        ${plan.stappen.map((s) => `<li><h3>${esc(s[0][i])}</h3><p>${esc(s[1][i])}</p></li>`).join('\n        ')}
      </ol>

      <h2>${P('Tien leerlijnen', 'Ten learning routes')}</h2>
      <p class="lp-text">${P('Elke leerlijn heeft een eigen ladder. Klik op een functie voor het hele profiel.', 'Every route has its own ladder. Click a role for the full profile.')}</p>
      <ul class="lp-groups">
        ${groups}
      </ul>
      <p class="lp-text">${P('Ook uitgewerkt', 'Also available')}: ${others}.</p>

      <h2 id="fasen">${P('Elke taak in drie fasen', 'Every task in three phases')}</h2>
      <p class="lp-text">${P('Een taak kun je niet in één keer. In je groeiplan geef je per taak aan in welke fase je zit.', 'You do not master a task all at once. In your growth plan you mark the phase for each task.')}</p>
      <ol class="lp-phases">
        ${plan.fasen.map((f) => `<li><h3>${esc(f[0][i])}</h3><p>${esc(f[1][i])}</p></li>`).join('\n        ')}
      </ol>

      <h2>${P('Manieren om te leren', 'Ways of learning')}</h2>
      <div class="table-wrapper"><table class="lp-table"><thead><tr><th scope="col">${P('Leervorm', 'Form')}</th><th scope="col">${P('Kies dit voor', 'Choose this for')}</th><th scope="col">${P('Wat je doet', 'What you do')}</th><th scope="col">${P('Waar', 'Where')}</th></tr></thead><tbody>
        ${plan.vormen.map((v) => `<tr><th scope="row">${esc(v[0][i])}</th><td>${esc(v[1][i])}</td><td>${esc(v[2][i])}</td><td>${link(v[3][0], i)}</td></tr>`).join('\n        ')}
      </tbody></table></div>

      <h2>${P('Wat klaar is en wat nog komt', 'What is ready and what is still to come')}</h2>
      <div class="table-wrapper"><table class="lp-table"><thead><tr><th scope="col">${P('Onderdeel', 'Part')}</th><th scope="col">${P('Inhoud', 'Content')}</th><th scope="col">${P('Stand', 'Status')}</th><th scope="col">${P('Bekijk', 'View')}</th></tr></thead><tbody>
        ${state.map((s) => `<tr><th scope="row">${s[0]}</th><td>${s[1]}</td><td><span class="lp-state${s[2] ? ' is-done' : ''}">${s[2] ? P('Klaar', 'Ready') : P('Deels klaar', 'Partly ready')}</span></td><td><a href="${s[3]}">${s[4]}</a></td></tr>`).join('\n        ')}
      </tbody></table></div>

      <h2>${P('Waar dit vandaan komt', 'Where this comes from')}</h2>
      <p class="lp-text">${P('De opzet komt van ingenieursbureau 3BM: zes vakgroepen, functies met een doel en een meetpunt, en cursussen die daarbij horen. De Academy heeft hem uitgewerkt en er de leerlijnen architect, projectontwikkelaar, facility management en manager aan toegevoegd, zodat elk bureau en elke school hem kan gebruiken. Mis je iets? Mail', 'The structure comes from engineering firm 3BM: six disciplines, roles with a purpose and a measure, and courses to match. The Academy developed it and added the routes architect, property developer, facility management and manager, so that every firm and school can use it. Missing something? Email')} <a href="mailto:info@open-aec.com">info@open-aec.com</a>.</p>`;
}

function basisPage(i) {
  const P = (nl, en) => [nl, en][i];
  return `${basis.tegels(data.basis.blocks, i)}
      <p class="lp-text" style="margin-top: var(--sp-6)">${P('Kun je alle acht oefeningen zonder hulp, dan ben je klaar voor een route. Welke onderdelen je eerst doet, maakt niet uit.', 'When you can do all eight exercises without help, you are ready for a route. The order of the parts does not matter.')}</p>
      ${basis.delen.map((d, n) => {
    const [t, uitleg, keys] = data.basis.blocks[n];
    const links = [...(keys || []).map((k) => data.links[k]), ...(d.extra || [])];
    return `<section class="bb-part" id="${d.id}">
        ${basis.tekening(d)}
        <div>
          <h2>${esc(t[i])}</h2>
          <p class="bb-goal">${esc(uitleg[i])}</p>
          <div class="bb-cols">
            <div><h3>${P('Dit hoort erbij', 'What it includes')}</h3>${items(d.punten, i)}</div>
            <div><h3>${P('Oefening', 'Exercise')}</h3><p>${esc(d.doe[i])}</p>
              <details><summary>${esc(d.vraag[i])}</summary><p>${esc(d.antwoord[i])}</p></details></div>
          </div>
          <p class="bb-learn"><strong>${P('Leer het hier', 'Learn it here')}:</strong> ${links.map((l) => link(l, i)).join(', ')}</p>
        </div>
      </section>`;
  }).join('\n      ')}
      <h2>${P('Klaar met de basis?', 'Finished with the basics?')}</h2>
      <p class="lp-text">${P('Kies dan een route bij de', 'Then choose a route in the')} <a href="${pre(i)}${FP}">${P('functieprofielen', 'job profiles')}</a> ${P('en maak je', 'and make your')} <a href="${pre(i)}${HUB}groeiplan/">${T.groei[i].toLowerCase()}</a>.</p>`;
}

function skills(i) {
  const P = (nl, en) => [nl, en][i];
  return `<nav class="lp-jump" aria-label="${P('Modules', 'Modules')}"><ul>${plan.modules.map((m) => `<li><a href="#${m.id}">${esc(m.t[i])}</a></li>`).join('')}</ul></nav>
      ${plan.modules.map((m) => `<section class="lp-module" id="${m.id}">
        <h2>${esc(m.t[i])}</h2>
        <p class="lp-goal">${esc(m.doel[i])}</p>
        <div class="lp-two"><div>
          <h3>${P('Zo doe je het', 'How to do it')}</h3>
          ${items(m.uitleg, i)}
          <h3>${P('Voorbeeld', 'Example')}</h3>
          <p>${esc(m.voorbeeld[i])}</p>
        </div><div>
          <h3>${P('Opdracht', 'Assignment')}</h3>
          <p>${esc(m.opdracht[i])}</p>
          <h3>${P('Controleer jezelf', 'Check yourself')}</h3>
          ${m.vragen.map(([q, a]) => `<details><summary>${esc(q[i])}</summary><p>${esc(a[i])}</p></details>`).join('')}
          <h3>${P('Je beheerst het als', 'You have mastered it when')}</h3>
          <p>${esc(m.meet[i])}</p>
          ${m.links.length ? `<p class="lp-start">${P('Verder lezen', 'Read more')}: ${m.links.map((l) => link(l, i)).join(', ')}</p>` : ''}
        </div></div>
      </section>`).join('\n      ')}
      <p class="lp-text">${P('Zet de module waar je aan werkt als doel in je', 'Add the module you are working on as a goal in your')} <a href="${pre(i)}${HUB}groeiplan/">${T.groei[i].toLowerCase()}</a>.</p>`;
}

function bureau(i) {
  const P = (nl, en) => [nl, en][i];
  const doc = `${HUB}${P('sjabloon-ontwikkelplan.docx', 'template-development-plan.docx')}`;
  const b = plan.bureau;
  const three = (list) => `<div class="lp-three">${list.map((x) => `<div><h3>${esc(x[0][i])}</h3>${items(x[1], i)}</div>`).join('')}</div>`;
  return `<div class="lp-cta"><p>${P('Alle vragen van deze pagina staan ook in een Word-bestand dat je kunt invullen.', 'All questions on this page are also in a Word file that you can fill in.')}</p>${btn(doc, P('Download het sjabloon (Word)', 'Download the template (Word)'), 'btn-primary')}</div>

      <h2>${P('In vijf stappen naar een plan', 'Five steps to a plan')}</h2>
      <ol class="lp-route">
        ${b.stappen.map((s) => `<li><h3>${esc(s[0][i])}</h3><p>${esc(s[1][i])}</p></li>`).join('\n        ')}
      </ol>

      <h2 id="hoofdstukken">${P('De acht hoofdstukken van het plan', 'The eight chapters of the plan')}</h2>
      <ol class="lp-chapters">
        ${b.hoofdstukken.map((x) => `<li><h3>${esc(x[0][i])}</h3>${items(x[1], i)}</li>`).join('\n        ')}
      </ol>
      <p class="lp-text">${P('Vraag je er subsidie voor aan? Kijk dan altijd wat de regeling van het plan vraagt.', 'Are you applying for a grant? Then always check what the scheme requires of the plan.')}</p>

      <h2 id="eigen">${P('Een module over je eigen bureau', 'A module about your own firm')}</h2>
      <p class="lp-text">${P('Hoe jullie werken, kan geen cursus van buiten uitleggen. Beantwoord deze vragen en je hebt de eerste les voor nieuwe collega’s. Bewaar het in je eigen omgeving, niet hier.', 'No outside course can explain how you work. Answer these questions and you have the first lesson for new colleagues. Keep it in your own environment, not here.')}</p>
      ${three(b.eigen)}

      <h2 id="evaluatie">${P('Werkt het? Vragen om te evalueren', 'Does it work? Evaluation questions')}</h2>
      ${three(b.evaluatie)}`;
}

function growth(i) {
  const P = (nl, en) => [nl, en][i];
  const groups = data.routes.map((r) => `<optgroup label="${esc(r.title[i])}">${roles.filter((x) => x.r === r).map((x) => `<option value="${x.l[0]}">F-${x.l[0]} ${esc(x.l[1][i])}</option>`).join('')}</optgroup>`).join('');
  return `<div class="gp" data-src="${HUB}functies.${LANGS[i]}.json">
        <div class="gp-bar">
          <label for="gp-role">${P('Voor welke functie maak je een groeiplan?', 'For which role are you making a growth plan?')}</label>
          <select id="gp-role"><option value="">${P('Kies een functie', 'Choose a role')}</option>${groups}</select>
          <p class="gp-note">${P('Wat je invult blijft in deze browser. Er gaat niets naar ons toe. Op een gedeelde computer: bewaar een bestand en wis daarna je plan.', 'What you fill in stays in this browser. Nothing is sent to us. On a shared computer: save a file and then clear your plan.')}</p>
        </div>
        <noscript><p>${P('Voor het groeiplan is JavaScript nodig. Zonder JavaScript kun je de functieprofielen printen.', 'The growth plan needs JavaScript. Without it you can print the job profiles.')}</p></noscript>
        <div id="gp-out" aria-live="polite"></div>
      </div>
      <h2>${P('Zo gebruik je het', 'How to use it')}</h2>
      <ol class="lp-route">
        ${plan.stappen.map((s) => `<li><h3>${esc(s[0][i])}</h3><p>${esc(s[1][i])}</p></li>`).join('\n        ')}
      </ol>`;
}

function rolesJson(i) {
  return roles.map(({ r, l }) => ({
    code: l[0], title: l[1][i], route: r.title[i], url: `${pre(i)}${FP}${r.slug}/#${l[0].toLowerCase()}`,
    doel: details[l[0]].doel[i], taken: l[3].map((x) => x[i]), eind: l[5].map((x) => x[i]),
    meet: meet[l[0]].punten.map((m) => [m.t[i], m.d[i]]),
    kennis: kennis[l[0]].map((k) => {
      const c = codeOf(l[0], k.t[0]); const d = c.slice(0, 3);
      return { c, t: k.t[i], d: k.d[i], n: k.n, u: cursussen[c] ? `${pre(i)}${FP}domeinen/${domainSlug[d]}/${cursussen[c].slug}/` : '' };
    }),
  }));
}

function schema(url, name, i, up) {
  const page = SITE + url;
  const crumbs = [['Home', `${SITE}${pre(i)}/`], ['Academy', `${SITE}${pre(i)}/academy/`], ...(up ? [[T.plan[i], `${SITE}${pre(i)}${HUB}`]] : []), [name, page]];
  const json = { '@context': 'https://schema.org', '@graph': [
    { '@type': 'WebPage', '@id': `${page}#webpage`, url: page, name, inLanguage: LANGS[i], isPartOf: { '@id': `${SITE}/#website` }, breadcrumb: { '@id': `${page}#breadcrumb` } },
    { '@type': 'BreadcrumbList', '@id': `${page}#breadcrumb`, itemListElement: crumbs.map((c, n) => ({ '@type': 'ListItem', position: n + 1, name: c[0], item: c[1] })) },
  ] };
  return `<!-- schema:start -->\n  <script type="application/ld+json">\n${JSON.stringify(json, null, 2).replace(/^/gm, '  ')}\n  </script>\n  <!-- schema:end -->`;
}

let written = 0;
function save(rel, text) {
  const file = path.join(ROOT, rel);
  if (fs.existsSync(file) && fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n') === text) return;
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, text);
  written++;
}
function page(sub, i, o) {
  const src = fs.readFileSync(path.join(ROOT, pre(i), FROM, 'index.html'), 'utf8').replace(/\r\n/g, '\n');
  const must = (s, re, to) => { if (!re.test(s)) throw new Error(`Niet gevonden: ${re}`); return s.replace(re, () => to); };
  const url = `${pre(i)}${sub}`;
  let h = must(src, /<link rel="stylesheet" href="\/academy\/implementatie-supercloud\/profiel\.css[^>]*>/, `<link rel="stylesheet" href="${HUB}leerplan.css?v=${V}">\n  <link rel="stylesheet" href="${basis.CSS}">`);
  h = must(h, /<script src="\/academy\/implementatie-supercloud\/profiel\.js[^>]*><\/script>/, o.js ? `<script src="${HUB}groeiplan.js?v=${V}"></script>` : '');
  h = must(h, /<!-- schema:start -->[\s\S]*?<!-- schema:end -->/, schema(url, o.name, i, o.up));
  const tabs = h.match(/<!-- academy-tabs:start -->[\s\S]*?<!-- academy-tabs:end -->/)[0];
  h = must(h, /<main id="main">[\s\S]*?<\/main>/, `<main id="main">
  ${tabs}

  <header class="product-head surface-spot lp-head">
    <div class="product-head-inner">
      <p class="lp-crumb"><a href="${pre(i)}/academy/">Academy</a>${o.up ? ` <span aria-hidden="true">/</span> <a href="${pre(i)}${HUB}">${T.plan[i]}</a>` : ''}</p>
      <h1>${esc(o.name)}</h1>
      <p class="lead">${esc(o.lead)}</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="lp-wrap">
      ${o.body}
    </div>
  </div></section>
  </main>`);
  h = h.split(FROM).join(sub);
  const title = `${o.name} — OpenAEC Academy`;
  h = must(h, /<title>[^<]*<\/title>/, `<title>${esc(title)}</title>`);
  for (const [k, v] of [['name="description"', o.desc], ['property="og:title"', title], ['property="og:description"', o.desc], ['name="twitter:title"', title], ['name="twitter:description"', o.desc]]) h = must(h, new RegExp(`<meta ${k} content="[^"]*">`), `<meta ${k} content="${esc(v)}">`);
  save(`${url}index.html`, h.replace(/[ \t]+$/gm, ''));
}

const PAGES = [
  ['', T.plan, hub, ['Van leerling naar raadgevend ingenieur: wat je leert, hoe je groeit en hoe je laat zien dat je het kunt.', 'From trainee to consulting engineer: what you learn, how you grow and how you show that you can do it.'], ['Het leerplan van de OpenAEC Academy: tien leerlijnen in de bouw, van leerling tot adviseur, architect of manager, leren in drie fasen en een groeiplan om zelf in te vullen.', 'The OpenAEC Academy learning plan: ten routes in construction, from trainee to adviser, architect or manager, learning in three phases and a growth plan to fill in.']],
  ['basis/', T.basis, basisPage, ['Acht onderdelen die iedereen in de bouw nodig heeft, welke route je ook kiest.', 'Eight parts everyone in construction needs, whichever route you choose.'], ['De bouwkundige basis in acht onderdelen: tekeningen lezen, details, bouwmethoden, materialen, constructie, regels, bouwproces en communiceren. Met oefening en vraag.', 'The building basics in eight parts: reading drawings, details, building methods, materials, structures, rules, process and communication. With exercise and question.']],
  ['groeiplan/', T.groei, growth, ['Zie per taak en onderwerp hoe ver je bent, kies wat je gaat leren en bereid je ontwikkelgesprek voor.', 'See how far you are for each task and subject, choose what to learn and prepare your development talk.'], ['Vul per functie in de bouw in welke taken en kennis je beheerst. Je ziet wat je nog moet leren en print je plan voor een ontwikkelgesprek.', 'For each role in construction, fill in which tasks and knowledge you master. See what you still have to learn and print your plan for a development talk.']],
  ['algemene-vaardigheden/', T.skills, skills, ['Zes korte modules voor iedereen in de bouw, welke functie je ook hebt.', 'Six short modules for everyone in construction, whatever your role.'], ['Zes korte modules: duidelijk schrijven, plannen, je werk controleren, samenwerken, overleggen en adviseren. Elk met voorbeeld, opdracht en meetpunt.', 'Six short modules: writing clearly, planning, checking your work, working together, meetings and advising. Each with example, assignment and measure.']],
  ['je-bureau/', T.bureau, bureau, ['Maak een opleidings- en ontwikkelplan dat past bij jullie mensen en jullie werk.', 'Make a training and development plan that fits your people and your work.'], ['Zo maak je een opleidings- en ontwikkelplan voor een bureau in de bouw: vijf stappen, acht hoofdstukken, een eigen bedrijfsmodule en vragen voor de evaluatie.', 'How to make a training and development plan for a construction firm: five steps, eight chapters, a company module and evaluation questions.']],
];
for (const i of [0, 1]) {
  for (const [sub, name, body, lead, desc] of PAGES) page(HUB + sub, i, { name: name[i], lead: lead[i], desc: desc[i], up: !!sub, js: sub === 'groeiplan/', body: body(i) });
  save(`${HUB}functies.${LANGS[i]}.json`, JSON.stringify({ niveaus: scale.map((x) => x[i]), functies: rolesJson(i) }) + '\n');
}

// de tegels op de met de hand geschreven pagina Leren
for (const i of [0, 1]) {
  const f = `${pre(i)}/academy/leren/index.html`;
  const old = fs.readFileSync(path.join(ROOT, f), 'utf8').replace(/\r\n/g, '\n');
  const re = /<!-- basis:start -->[\s\S]*?<!-- basis:end -->/;
  if (!re.test(old)) throw new Error(`Geen plek voor de basis in ${f}`);
  save(f, old.replace(re, () => `<!-- basis:start -->${basis.tegels(data.basis.blocks, i)}<!-- basis:end -->`));
}

const mapFile = path.join(ROOT, 'sitemap.xml');
let map = fs.readFileSync(mapFile, 'utf8');
const urls = ['', '/en'].flatMap((p) => PAGES.map(([s]) => p + HUB + s)).filter((u) => !map.includes(`<loc>${SITE}${u}</loc>`));
if (urls.length) {
  const nl = map.includes('\r\n') ? '\r\n' : '\n';
  map = map.replace('</urlset>', () => urls.map((u) => `  <url><loc>${SITE}${u}</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>${nl}`).join('') + '</urlset>');
  fs.writeFileSync(mapFile, map);
}
console.log(`Leerplan: ${written} bestanden geschreven, ${urls.length} regels in de sitemap; ${roles.length} functies, ${nSubjects} onderwerpen, ${nCourses} korte cursussen`);
