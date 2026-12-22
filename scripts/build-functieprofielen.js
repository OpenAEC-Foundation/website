/**
 * build-functieprofielen.js
 *
 * Bouwt /academy/functieprofielen/ (overzicht) en een pagina per route, in het
 * Nederlands en Engels, uit content/functieprofielen.js. Kop, menu en voet komen
 * van de pagina /academy/implementatie-supercloud/, zodat ze gelijk blijven.
 * Vult ook sitemap.xml aan. Draai opnieuw na een wijziging in de inhoud.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const data = require('../content/functieprofielen.js');

const ROOT = path.join(__dirname, '..');
const SITE = 'https://open-aec.com';
const FROM = '/academy/implementatie-supercloud/';
const HUB = '/academy/functieprofielen/';
const CSS = '20261222c';
const T = {
  profiles: ['Functieprofielen', 'Job profiles'],
  hubTitle: ['Functieprofielen in de bouw — OpenAEC Academy', 'Job profiles in construction — OpenAEC Academy'],
  hubDesc: ['Wat moet je kennen en kunnen als tekenaar, constructeur, detailengineer, installatieadviseur of energieadviseur? Eén bouwkundige basis met vijf routes erboven, van leerling tot raadgevend ingenieur.', 'What do you need to know and do as a drafter, structural engineer, detail engineer, services adviser or energy adviser? One shared foundation with five routes above it, from trainee to consulting engineer.'],
  hubLead: ['Iedereen begint met dezelfde bouwkundige basis. Daarna kies je een route en klim je per functie een laag omhoog.', 'Everyone starts with the same building basics. Then you choose a route and climb one layer per role.'],
  draft: ['Voorstel', 'Proposal'],
  buildingLabel: ['De basis en de routes', 'The basics and the routes'],
  toBase: ['Acht onderdelen die elke route nodig heeft', 'Eight parts that every route needs'],
  learn: ['Leren', 'Learn'],
  dutch: [' (Nederlands)', ' (in Dutch)'],
  how: ['Zo lees je een profiel', 'How to read a profile'],
  howText: ['Lees van onder naar boven. Elke functie bouwt op de vorige: wie op een laag staat, beheerst ook alles daaronder. De lagen verschillen in complexiteit, zelfstandigheid en verantwoordelijkheid.', 'Read from the bottom up. Each role builds on the one before: at any layer you also master everything below it. The layers differ in complexity, independence and responsibility.'],
  switchText: ['Overstappen kan. Omdat de basis gelijk is, begin je in een andere route niet opnieuw. Op veel bureaus doe je ook twee routes tegelijk, zoals bouwkundig en constructief tekenen.', 'You can switch. Because the basics are shared, you do not start over in another route. At many firms you also combine two routes, such as architectural and structural drawing.'],
  extras: ['Taken die in elke route kunnen', 'Tasks that fit any route'],
  extrasText: ['Sommige mensen worden goed in iets dat dwars door de routes loopt.', 'Some people become good at something that cuts across the routes.'],
  source: ['Waar dit vandaan komt', 'Where this comes from'],
  sourceText: ['De routes bouwkundig en constructief volgen de functie-indeling van ingenieursbureau 3BM. Detailengineering, installatie en energieadviseur zijn een voorstel. Een profiel is een hulpmiddel om te leren, geen erkend diploma. Mis je iets? Mail <a href="mailto:info@open-aec.com">info@open-aec.com</a>.', 'The architectural and structural routes follow the job structure at engineering firm 3BM. Detail engineering, building services and energy adviser are proposals. A profile is a learning aid, not a recognised diploma. Missing something? Email <a href="mailto:info@open-aec.com">info@open-aec.com</a>.'],
  profile: ['Functieprofiel', 'Job profile'],
  start: ['Start', 'Start'],
  startText: ['De onderdelen die elke route nodig heeft.', 'The parts every route needs.'],
  ladder: ['De functies, van begin tot top', 'The roles, from start to top'],
  can: ['Je kunt:', 'You can do this:'],
  others: ['Andere routes', 'Other routes'],
};
const LANGS = ['nl', 'en'];
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const pre = (i) => (i ? '/en' : '');

function link(key, i) {
  const l = data.links[key];
  if (!l) throw new Error(`Onbekende link: ${key}`);
  const exists = (p) => fs.existsSync(path.join(ROOT, p, 'index.html'));
  if (i && exists('/en' + l[0])) return `<a href="/en${l[0]}">${esc(l[2])}</a>`;
  if (!exists(l[0])) throw new Error(`Pagina bestaat niet: ${l[0]}`);
  return `<a href="${l[0]}"${i ? ' hreflang="nl"' : ''}>${esc(l[1 + i])}</a>${i ? T.dutch[1] : ''}`;
}
const learn = (keys, i) => `<p class="fp-learn"><strong>${T.learn[i]}:</strong> ${keys.map((k) => link(k, i)).join(', ')}</p>`;

function hub(i) {
  const towers = data.routes.map((r) => {
    const url = `${pre(i)}${HUB}${r.slug}/`;
    const floors = [...r.levels].reverse().map((l) => `<li><a href="${url}#${l[0].toLowerCase()}"><b>${l[0]}</b><span>${esc(l[1][i])}</span></a></li>`).join('\n            ');
    return `<div class="fp-tower${r.draft ? ' is-draft' : ''}">
          <h3><a href="${url}">${esc(r.title[i])}</a>${r.draft ? `<span class="fp-tag">${T.draft[i]}</span>` : ''}</h3>
          <ol class="fp-floors" reversed>
            ${floors}
          </ol>
        </div>`;
  }).join('\n        ');
  const blocks = data.basis.blocks.map((b) => `<div class="fp-block"><h3>${esc(b[0][i])}</h3><p>${esc(b[1][i])}</p>${learn(b[2], i)}</div>`).join('\n        ');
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

      <h2>${T.extras[i]}</h2>
      <p class="fp-text">${T.extrasText[i]}</p>
      <div class="fp-blocks">
        ${data.extras.map((e) => `<div class="fp-block"><h3>${esc(e[0][i])}</h3><p>${esc(e[1][i])}</p></div>`).join('\n        ')}
      </div>

      <h2>${T.source[i]}</h2>
      <p class="fp-text">${T.sourceText[i]}</p>`;
}

function route(r, i) {
  const levels = r.levels.map((l) => `<li class="fp-level" id="${l[0].toLowerCase()}"><div class="fp-code"><b>${l[0]}</b></div><div class="fp-body">
          <h3>${esc(l[1][i])}</h3>
          <p>${esc(l[2][i])}</p>
          <p><strong>${T.can[i]}</strong></p>
          <ul>${l[3].map((s) => `<li>${esc(s[i])}</li>`).join('')}</ul>
          ${learn(l[4], i)}
        </div></li>`).join('\n        ');
  const tracks = !r.tracks ? '' : `
      <h2 id="materiaal">${esc(r.tracks.title[i])}</h2>
      <p class="fp-text">${esc(r.tracks.lead[i])}</p>
      <div class="fp-tracks">
        ${r.tracks.items.map((m) => `<div class="fp-block"><h3>${esc(m[0][i])}</h3><p>${esc(m[1][i])}</p><ul class="fp-list">${m[2].map((x) => `<li>${esc(x[i])}</li>`).join('')}</ul>${learn(m[3], i)}</div>`).join('\n        ')}
      </div>`;
  const others = data.routes.filter((o) => o !== r).map((o) => `<li><a href="${pre(i)}${HUB}${o.slug}/">${esc(o.title[i])}</a></li>`).join('');
  return `<p class="fp-note">${esc(r.note[i])}</p>
      <h2>${T.ladder[i]}</h2>
      <ol class="fp-ladder">
        <li class="fp-level fp-start"><div class="fp-code"><b>${T.start[i]}</b></div><div class="fp-body">
          <h3><a href="${pre(i)}${HUB}#basis">${esc(data.basis.title[i])}</a></h3>
          <p>${T.startText[i]}</p>
        </div></li>
        ${levels}
      </ol>${tracks}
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
