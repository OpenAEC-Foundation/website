/**
 * build-functieprofielen.js
 *
 * Bouwt /academy/functieprofielen/ (overzicht) en een pagina per route, in het
 * Nederlands en Engels, uit content/functieprofielen.js en functieprofielen-details.js
 * en functieprofielen-kennis.js. Kop, menu en voet komen
 * van de pagina /academy/implementatie-supercloud/, zodat ze gelijk blijven.
 * Vult ook sitemap.xml aan. Draai opnieuw na een wijziging in de inhoud.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const data = require('../content/functieprofielen.js');
const { comp, details } = require('../content/functieprofielen-details.js');
const { scale, kennis } = require('../content/functieprofielen-kennis.js');

const ROOT = path.join(__dirname, '..');
const SITE = 'https://open-aec.com';
const FROM = '/academy/implementatie-supercloud/';
const HUB = '/academy/functieprofielen/';
const CSS = '20261222g';
const T = {
  profiles: ['Functieprofielen', 'Job profiles'],
  hubTitle: ['Functieprofielen in de bouw — OpenAEC Academy', 'Job profiles in construction — OpenAEC Academy'],
  hubDesc: ['Wat is het doel van een functie in de bouw, wat doe je en wat lever je op? Complete profielen voor bouwkundig, constructief, detailengineering, installatie, energie en vastgoed, van leerling tot raadgevend ingenieur.', 'What is the purpose of a role in construction, what do you do and what do you deliver? Full profiles for architectural, structural, detail, services, energy and real estate roles, from trainee to consulting engineer.'],
  hubLead: ['Iedereen begint met dezelfde bouwkundige basis. Daarna kies je een route en klim je per functie een laag omhoog.', 'Everyone starts with the same building basics. Then you choose a route and climb one layer per role.'],
  draft: ['Voorstel', 'Proposal'],
  buildingLabel: ['De basis en de routes', 'The basics and the routes'],
  toBase: ['Acht onderdelen die elke route nodig heeft', 'Eight parts that every route needs'],
  learn: ['Leren', 'Learn'],
  dutch: [' (Nederlands)', ' (in Dutch)'],
  how: ['Zo lees je een profiel', 'How to read a profile'],
  howText: ['Lees van onder naar boven. Elke functie bouwt op de vorige: wie op een laag staat, beheerst ook alles daaronder. De lagen verschillen in complexiteit, zelfstandigheid en verantwoordelijkheid. Elke functie is beschreven in dezelfde acht onderdelen, van functie en doelstelling tot kennis en competenties.', 'Read from the bottom up. Each role builds on the one before: at any layer you also master everything below it. The layers differ in complexity, independence and responsibility. Every role is described in the same eight parts, from role and purpose to knowledge and competencies.'],
  switchText: ['Overstappen kan. Omdat de basis gelijk is, begin je in een andere route niet opnieuw. Op veel bureaus doe je ook twee routes tegelijk, zoals bouwkundig en constructief tekenen.', 'You can switch. Because the basics are shared, you do not start over in another route. At many firms you also combine two routes, such as architectural and structural drawing.'],
  roles: ['Deelfuncties', 'Part roles'],
  rolesText: ['Sommige taken lopen dwars door de routes. Je doet ze naast je functie of maakt er je vak van.', 'Some tasks cut across the routes. You do them alongside your role or make them your profession.'],
  source: ['Waar dit vandaan komt', 'Where this comes from'],
  sourceText: ['De basis is het functiegebouw van ingenieursbureau 3BM, met per functie doel, taken, verantwoordelijkheden, eindproducten en meetpunten. Waar 3BM nog niets had vastgelegd, heeft de Academy het aangevuld; dat staat bovenaan elke route. De opzet en een deel van de deelfuncties zijn vergeleken met het <a href="https://www.sfa-architecten.nl/cao/functie-salaris/" rel="noopener">Functiehuis Architectenbureaus</a>. Voor het indelen van een salaris gebruik je dat functiehuis, niet deze pagina.', 'The basis is the job structure of engineering firm 3BM, with purpose, tasks, responsibilities, deliverables and measures for each role. Where 3BM had not recorded anything yet, the Academy filled the gaps; the top of each route says so. The format and some of the part roles were compared with the <a href="https://www.sfa-architecten.nl/cao/functie-salaris/" rel="noopener" hreflang="nl">job framework for Dutch architecture firms</a>. To set a salary grade, use that framework, not this page.'],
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
  products: ['Waardevol eindproduct', 'Valuable end product'],
  measure: ['Meetpunt', 'Measure'],
  know: ['Kennis en vaardigheden', 'Knowledge and skills'],
  comp: ['Competenties', 'Competencies'],
  subject: ['Onderwerp', 'Subject'],
  must: ['Wat je moet weten en kunnen', 'What you must know and be able to do'],
  level: ['Niveau', 'Level'],
  scaleTitle: ['Niveaus van kennis', 'Levels of knowledge'],
  scaleText: ['Bij elk onderwerp staat een niveau van 1 tot 6. Dat is het niveau dat je op die laag nodig hebt.', 'Every subject has a level from 1 to 6. That is the level you need at that layer.'],
  others: ['Andere routes', 'Other routes'],
};
const LANGS = ['nl', 'en'];
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const pre = (i) => (i ? '/en' : '');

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

function hub(i) {
  const towers = ladders.map((r) => {
    const url = `${pre(i)}${HUB}${r.slug}/`;
    const floors = [...r.levels].reverse().map((l) => `<li><a href="${url}#${l[0].toLowerCase()}"><b>${l[0]}</b><span>${esc(l[1][i])}</span></a></li>`).join('\n            ');
    return `<div class="fp-tower${r.draft ? ' is-draft' : ''}">
          <h3><a href="${url}">${esc(r.title[i])}</a>${r.draft ? `<span class="fp-tag">${T.draft[i]}</span>` : ''}</h3>
          <ol class="fp-floors" reversed>
            ${floors}
          </ol>
        </div>`;
  }).join('\n        ');
  const blocks = data.basis.blocks.map((b) => block(b, i)).join('\n        ');
  return `<section class="fp-building" aria-label="${T.buildingLabel[i]}">
        <div class="fp-towers">
        ${towers}
        </div>
        <a class="fp-base" href="#basis"><strong>${esc(data.basis.title[i])}</strong><span>${T.toBase[i]}</span></a>
      </section>

      <h2>${T.how[i]}</h2>
      <p class="fp-text">${T.howText[i]}</p>
      <p class="fp-text">${T.switchText[i]}</p>

      <h2 id="basis">${esc(data.basis.title[i])}</h2>
      <p class="fp-text">${esc(data.basis.lead[i])}</p>
      <div class="fp-blocks">
        ${blocks}
      </div>

      <h2>${esc(data.attitude.title[i])}</h2>
      <p class="fp-text">${esc(data.attitude.lead[i])}</p>
      <div class="fp-blocks">
        ${data.attitude.blocks.map((b) => block(b, i)).join('\n        ')}
      </div>

      <h2>${T.roles[i]}</h2>
      <p class="fp-text">${T.rolesText[i]}</p>
      <div class="fp-blocks">
        ${roles.levels.map((l) => `<div class="fp-block"><h3><a href="${pre(i)}${HUB}${roles.slug}/#${l[0].toLowerCase()}">${esc(l[1][i])}</a></h3><p>${esc(details[l[0]].doel[i])}</p></div>`).join('\n        ')}
      </div>

      <h2>${T.source[i]}</h2>
      <p class="fp-text">${T.sourceText[i]}</p>
      <p class="fp-text">${T.sourceText2[i]}</p>`;
}

function level(l, i) {
  const d = details[l[0]];
  if (!d || l.length !== 7) throw new Error(`Profiel niet compleet: ${l[0]}`);
  const know = kennis[l[0]];
  if (!know) throw new Error(`Kennis ontbreekt: ${l[0]}`);
  let no = 0;
  const field = (name, body, cls) => `<div class="fp-field${cls ? ` ${cls}` : ''}"><h4><span>${++no}.</span> ${T[name][i]}</h4>${body}</div>`;
  const table = `<table class="fp-know"><thead><tr><th scope="col">${T.subject[i]}</th><th scope="col">${T.must[i]}</th><th scope="col">${T.level[i]}</th></tr></thead><tbody>${know.map((k) => `<tr><th scope="row">${esc(k.t[i])}</th><td>${esc(k.d[i])}</td><td title="${esc(scale[k.n - 1][i])}"><span class="fp-short">${T.level[i]} </span>${k.n}</td></tr>`).join('')}</tbody></table>`;
  const list = (a) => `<ul>${a.map((x) => `<li>${esc(x[i])}</li>`).join('')}</ul>`;
  const words = d.comp.split(' ').map((c) => { if (!comp[c]) throw new Error(`Onbekende competentie: ${c}`); return comp[c][i]; }).join(', ');
  return `<li class="fp-level" id="${l[0].toLowerCase()}"><div class="fp-code"><b>${l[0]}</b></div><div class="fp-body">
          <h3>${esc(l[1][i])}</h3>
          <p>${esc(l[2][i])}</p>
          <div class="fp-form">
            ${field('plek', `<p>${esc(d.plek[i])}</p>`)}
            ${field('doel', `<p>${esc(d.doel[i])}</p>`)}
            ${field('tasks', list(l[3]))}
            ${field('resp', list(d.resp))}
            ${field('products', list(l[5]))}
            ${field('measure', `<p>${esc(l[6][i])}</p>`)}
            ${field('know', list(d.know) + table, 'fp-wide')}
            ${field('comp', `<p>${esc(words[0].toUpperCase() + words.slice(1))}.</p>`, 'fp-wide')}
          </div>
          ${learn(l[4], i)}
        </div></li>`;
}

function route(r, i) {
  const levels = r.levels.map((l) => level(l, i)).join('\n        ');
  const jumpTo = [...r.levels, ...(r.side ? r.side.levels : [])].map((l) => `<li><a href="#${l[0].toLowerCase()}"><b>${l[0]}</b> ${esc(l[1][i])}</a></li>`).join('');
  const steps = !r.steps ? '' : `
      <h2>${esc(r.steps.title[i])}</h2>
      <p class="fp-text">${esc(r.steps.lead[i])}</p>
      <div class="fp-blocks">
        ${r.steps.items.map((b) => block(b, i)).join('\n        ')}
      </div>`;
  const side = !r.side ? '' : `
      <h2>${esc(r.side.title[i])}</h2>
      <p class="fp-text">${esc(r.side.lead[i])}</p>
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
      <nav class="fp-jump" aria-label="${T.jump[i]}"><ul>${jumpTo}</ul></nav>
      <h2 id="niveaus">${T.scaleTitle[i]}</h2>
      <p class="fp-text">${T.scaleText[i]}</p>
      <ol class="fp-scale">${scale.map((x) => `<li>${esc(x[i])}</li>`).join('')}</ol>
      <h2>${r.roles ? T.list[i] : T.ladder[i]}</h2>
      <ol class="fp-ladder${r.roles ? ' is-roles' : ''}">
        ${r.roles ? '' : `<li class="fp-level fp-start"><div class="fp-code"><b>${T.start[i]}</b></div><div class="fp-body">
          <h3><a href="${pre(i)}${HUB}#basis">${esc(data.basis.title[i])}</a></h3>
          <p>${T.startText[i]}</p>
        </div></li>
        `}${levels}
      </ol>${steps}${side}${tracks}
      <h2>${T.others[i]}</h2>
      <ul class="fp-others">${others}</ul>`;
}

function schema(url, name, i, isHub) {
  const page = SITE + url;
  const crumbs = [['Home', `${SITE}${pre(i)}/`], ['Academy', `${SITE}${pre(i)}/academy/`], [T.profiles[i], `${SITE}${pre(i)}${HUB}`]];
  if (!isHub) crumbs.push([name, page]);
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
  let h = must(src, /<link rel="stylesheet" href="\/academy\/implementatie-supercloud\/profiel\.css[^>]*>/, `<link rel="stylesheet" href="${HUB}functieprofielen.css?v=${CSS}">`);
  h = must(h, /\s*<script src="\/academy\/implementatie-supercloud\/profiel\.js[^>]*><\/script>/, '');
  h = must(h, /<!-- schema:start -->[\s\S]*?<!-- schema:end -->/, schema(url, o.name, i, sub === HUB));
  const tabs = h.match(/<!-- academy-tabs:start -->[\s\S]*?<!-- academy-tabs:end -->/)[0];
  h = must(h, /<main id="main">[\s\S]*?<\/main>/, `<main id="main">
  ${tabs}

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label"><a href="${sub === HUB ? `${pre(i)}/academy/` : `${pre(i)}${HUB}`}" style="color: inherit; text-decoration: none;">${sub === HUB ? 'Academy' : T.profiles[i]}</a></p>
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
for (const i of [0, 1]) {
  written += page(HUB, i, { title: T.hubTitle[i], desc: T.hubDesc[i], name: T.profiles[i], h1: T.profiles[i], lead: T.hubLead[i], body: hub(i) });
  for (const r of data.routes) {
    const title = `${T.profile[i]} ${i ? r.title[i].toLowerCase() : r.title[i].toLowerCase()} — OpenAEC Academy`;
    written += page(`${HUB}${r.slug}/`, i, { title, desc: `${r.short[i]} ${r.lead[i]}`, name: r.title[i], h1: r.title[i], lead: r.lead[i], body: route(r, i) });
  }
}

const mapFile = path.join(ROOT, 'sitemap.xml');
let map = fs.readFileSync(mapFile, 'utf8');
const urls = ['', '/en'].flatMap((p) => [HUB, ...data.routes.map((r) => `${HUB}${r.slug}/`)].map((u) => p + u)).filter((u) => !map.includes(`<loc>${SITE}${u}</loc>`));
if (urls.length) {
  const nl = map.includes('\r\n') ? '\r\n' : '\n';
  map = map.replace('</urlset>', () => urls.map((u) => `  <url><loc>${SITE}${u}</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>${nl}`).join('') + '</urlset>');
  fs.writeFileSync(mapFile, map);
}
console.log(`Functieprofielen: ${written} pagina's geschreven, ${urls.length} regels in de sitemap`);
