/**
 * build-toolcursussen.js
 *
 * Bouwt /academy/tools/ (overzicht) en een cursuspagina per programma, in het Nederlands
 * en Engels, uit content/toolcursussen.js en de tegels op de homepage. Zet ook de lijst
 * met programma's op /academy/leren/ tussen <!-- toolcursussen:start --> en :end. Kop, menu en
 * voet komen van /academy/implementatie-supercloud/.
 *
 * Een cursus in opbouw is noindex en staat niet in sitemap.xml; het overzicht wel.
 * Draai opnieuw na een wijziging in de inhoud of een nieuwe tegel op de homepage.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { groups, tools, skip, lessons } = require('../content/toolcursussen.js');

const ROOT = path.join(__dirname, '..');
const SITE = 'https://open-aec.com';
const FROM = '/academy/implementatie-supercloud/';
const HUB = '/academy/tools/';
const CSS = '20261222a';
const CHANNEL = 'https://www.youtube.com/@openaecfoundation';
const LANGS = ['nl', 'en'];
const T = {
  hub: ['Cursussen per programma', 'Courses per program'],
  hubDesc: ['Voor elk programma van OpenAEC een cursus: kennismaken, je eerste project, een opdracht uit de praktijk en een toets. Met video’s waar die er al zijn.', 'A course for every OpenAEC program: getting to know it, your first project, an assignment from practice and a test. With videos where available.'],
  hubLead: ['Voor elk programma komt er een cursus. De meeste zijn nog in opbouw; de video’s die er al zijn, kun je nu bekijken.', 'Every program gets a course. Most are still being built; you can watch the available videos now.'],
  course: ['Cursus', 'Course'],
  draft: ['In opbouw', 'Being built'],
  video: ['Video', 'Video'], videos: ['Video’s', 'Videos'],
  noVideo: ['Video volgt', 'Video to follow'],
  noVideoText: ['Nieuwe video’s verschijnen op ons <a href="%">YouTube-kanaal</a>.', 'New videos appear on our <a href="%">YouTube channel</a>.'],
  plan: ['Wat je gaat leren', 'What you will learn'],
  planText: ['Dit is de voorlopige opzet. De lessen zelf volgen.', 'This is the provisional outline. The lessons themselves will follow.'],
  now: ['Nu al beginnen', 'Start now'],
  about: ['Over', 'About'],
  soon: ['Dit programma is nog niet uit.', 'This program has not been released yet.'],
  help: ['Gebruik je dit programma al en wil je meeschrijven aan de cursus? Mail <a href="mailto:info@open-aec.com">info@open-aec.com</a>.', 'Do you already use this program and want to help write the course? Email <a href="mailto:info@open-aec.com">info@open-aec.com</a>.'],
  others: ['Meer in', 'More in'],
  dutch: ['', ' (in Dutch)'],
};
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const text = (s) => s.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&#39;|&rsquo;/g, '’').replace(/&quot;/g, '"').replace(/\s+/g, ' ').trim();
const pre = (i) => (i ? '/en' : '');
const read = (p) => fs.readFileSync(path.join(ROOT, p), 'utf8').replace(/\r\n/g, '\n');
const write = (p, html) => {
  const file = path.join(ROOT, p);
  if (fs.existsSync(file) && read(p) === html) return 0;
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, html);
  return 1;
};

/** De tegels van de homepage: naam, omschrijving, productpagina en of het programma al uit is. */
function cards(i) {
  const out = {};
  for (const [card] of read(`${pre(i).slice(1)}${i ? '/' : ''}index.html`).matchAll(/<article class="tool-card[\s\S]*?<\/article>/g)) {
    const pick = (re) => (card.match(re) || [])[1] || '';
    const key = pick(/data-i18n="tools\.items\.(\w+)\.title"/);
    if (!key) throw new Error('Tegel zonder sleutel op de homepage');
    const pages = [...card.matchAll(/href="(?:\/en)?(\/[a-z0-9-]+\/)"/g)].map((m) => m[1]);
    out[key] = { name: text(pick(/<h3[^>]*>([\s\S]*?)<\/h3>/)), desc: text(pick(/\.desc"[^>]*>([\s\S]*?)<\/p>/)), page: pages[0] || '', soon: /^<article class="[^"]*\bis-soon\b/.test(card) };
    if (!out[key].name || !out[key].desc) throw new Error(`Tegel niet compleet: ${key}`);
  }
  return out;
}
const CARDS = [cards(0), cards(1)];
for (const key of Object.keys(CARDS[0])) if (!tools[key] && !skip.includes(key)) throw new Error(`Programma zonder cursus in content/toolcursussen.js: ${key}`);
for (const key of Object.keys(tools)) if (!CARDS[0][key] || !CARDS[1][key]) throw new Error(`Cursus zonder tegel op de homepage: ${key}`);
const inGroup = (g) => Object.keys(tools).filter((k) => tools[k].group === g);
const url = (key, i) => `${pre(i)}${HUB}${tools[key].slug}/`;

function courseLink(p, i) {
  const own = i && fs.existsSync(path.join(ROOT, 'en', p, 'index.html'));
  if (!fs.existsSync(path.join(ROOT, p, 'index.html'))) throw new Error(`Cursus bestaat niet: ${p}`);
  const target = own ? `/en${p}` : p;
  const title = text(read(`${target.slice(1)}index.html`).match(/<h1[^>]*>([\s\S]*?)<\/h1>/)[1]);
  return `<li><a href="${target}"${i && !own ? ' hreflang="nl"' : ''}>${esc(title)}</a>${i && !own ? T.dutch[1] : ''}</li>`;
}

function hub(i) {
  return Object.entries(groups).map(([g, title]) => `<h2 id="${g}">${title[i]}</h2>
      <ul class="tc-list">
        ${inGroup(g).map((k) => {
    const n = (tools[k].videos || []).length;
    return `<li><a href="${url(k, i)}"><strong>${esc(CARDS[i][k].name)}</strong><span>${esc(CARDS[i][k].desc)}</span><em${n ? ' class="has-video"' : ''}>${n ? `${n} ${(n === 1 ? T.video : T.videos)[i].toLowerCase()}` : T.draft[i]}</em></a></li>`;
  }).join('\n        ')}
      </ul>`).join('\n\n      ');
}

function course(key, i) {
  const t = tools[key];
  const c = CARDS[i][key];
  const videos = t.videos || [];
  const media = videos.length
    ? `<div class="tc-videos${videos.length > 1 ? ' is-more' : ''}">
        ${videos.map((x) => `<figure><div class="tc-frame"><iframe src="https://www.youtube-nocookie.com/embed/${x[0]}" title="${esc(x[1 + i])}" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div><figcaption>${esc(x[1 + i])}</figcaption></figure>`).join('\n        ')}
      </div>`
    : `<div class="tc-videos"><div class="tc-frame is-empty"><p><strong>${T.noVideo[i]}</strong>${T.noVideoText[i].replace('%', CHANNEL)}</p></div></div>`;
  const now = [...(t.courses || []).map((p) => courseLink(p, i)), c.page ? `<li><a href="${pre(i)}${c.page}">${T.about[i]} ${esc(c.name)}</a></li>` : ''].filter(Boolean);
  const others = inGroup(t.group).filter((k) => k !== key).map((k) => `<li><a href="${url(k, i)}">${esc(CARDS[i][k].name)}</a></li>`).join('');
  return `<p class="tc-status">${T.draft[i]}</p>${c.soon ? `
      <p>${T.soon[i]}</p>` : ''}
      <h2>${(videos.length > 1 ? T.videos : T.video)[i]}</h2>
      ${media}

      <h2>${T.plan[i]}</h2>
      <p>${T.planText[i]}</p>
      <ol class="tc-lessons">
        ${lessons.map((l) => `<li><strong>${l[0][i]}</strong><span>${esc(l[1][i].replace('{n}', c.name))}</span></li>`).join('\n        ')}
      </ol>
${now.length ? `
      <h2>${T.now[i]}</h2>
      <ul class="tc-now">${now.join('')}</ul>` : ''}
      <p>${T.help[i]}</p>

      <h2>${T.others[i]} ${groups[t.group][i].toLowerCase().replace('bim', 'BIM')}</h2>
      <ul class="tc-chips">${others}</ul>`;
}

function schema(page, name, i, isHub) {
  const crumbs = [['Home', `${SITE}${pre(i)}/`], ['Academy', `${SITE}${pre(i)}/academy/`], [T.hub[i], `${SITE}${pre(i)}${HUB}`]];
  if (!isHub) crumbs.push([name, page]);
  const json = { '@context': 'https://schema.org', '@graph': [
    { '@type': 'WebPage', '@id': `${page}#webpage`, url: page, name, inLanguage: LANGS[i], isPartOf: { '@id': `${SITE}/#website` }, breadcrumb: { '@id': `${page}#breadcrumb` } },
    { '@type': 'BreadcrumbList', '@id': `${page}#breadcrumb`, itemListElement: crumbs.map((c, n) => ({ '@type': 'ListItem', position: n + 1, name: c[0], item: c[1] })) },
  ] };
  return `<!-- schema:start -->\n  <script type="application/ld+json">\n${JSON.stringify(json, null, 2).replace(/^/gm, '  ')}\n  </script>\n  <!-- schema:end -->`;
}

function page(sub, i, o) {
  const isHub = sub === HUB;
  const must = (s, re, to) => { if (!re.test(s)) throw new Error(`Niet gevonden: ${re}`); return s.replace(re, () => to); };
  let h = read(`${pre(i).slice(1)}${i ? '/' : ''}${FROM.slice(1)}index.html`);
  h = must(h, /<link rel="stylesheet" href="\/academy\/implementatie-supercloud\/profiel\.css[^>]*>/, `<link rel="stylesheet" href="${HUB}tools.css?v=${CSS}">`);
  h = must(h, /\s*<script src="\/academy\/implementatie-supercloud\/profiel\.js[^>]*><\/script>/, '');
  h = must(h, /<!-- schema:start -->[\s\S]*?<!-- schema:end -->/, schema(`${SITE}${pre(i)}${sub}`, o.name, i, isHub));
  const tabs = h.match(/<!-- academy-tabs:start -->[\s\S]*?<!-- academy-tabs:end -->/)[0];
  h = must(h, /<main id="main">[\s\S]*?<\/main>/, `<main id="main">
  ${tabs}

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label"><a href="${pre(i)}${isHub ? '/academy/' : HUB}" style="color: inherit; text-decoration: none;">${isHub ? 'Academy' : T.hub[i]}</a></p>
      <h1>${esc(o.name)}</h1>
      <p class="lead">${esc(o.lead)}</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="tc-wrap">
      ${o.body}
    </div>
  </div></section>
  </main>`);
  h = h.split(FROM).join(sub);
  const title = `${o.name} — OpenAEC Academy`;
  h = must(h, /<title>[^<]*<\/title>/, `<title>${esc(title)}</title>`);
  for (const [attr, val] of [['name="description"', o.desc], ['property="og:title"', title], ['property="og:description"', o.desc], ['name="twitter:title"', title], ['name="twitter:description"', o.desc]]) {
    h = must(h, new RegExp(`<meta ${attr} content="[^"]*">`), `<meta ${attr} content="${esc(val)}">`);
  }
  if (!isHub) h = must(h, /<meta name="description"[^>]*>/, `${h.match(/<meta name="description"[^>]*>/)[0]}\n  <meta name="robots" content="noindex, follow">`);
  return write(`${pre(i).slice(1)}${i ? '/' : ''}${sub.slice(1)}index.html`, h);
}

let written = 0;
for (const i of [0, 1]) {
  written += page(HUB, i, { name: T.hub[i], lead: T.hubLead[i], desc: T.hubDesc[i], body: hub(i) });
  for (const key of Object.keys(tools)) {
    const c = CARDS[i][key];
    written += page(`${HUB}${tools[key].slug}/`, i, { name: `${T.course[i]} ${c.name}`, lead: c.desc, desc: c.desc, body: course(key, i) });
  }
  const front = `${pre(i).slice(1)}${i ? '/' : ''}academy/leren/index.html`;
  const html = read(front);
  const re = /<!-- toolcursussen:start -->[\s\S]*?<!-- toolcursussen:end -->/;
  if (!re.test(html)) throw new Error(`Markeringen toolcursussen ontbreken in ${front}`);
  const list = Object.entries(groups).map(([g, title]) => `
        <div><h4><a href="${pre(i)}${HUB}#${g}">${title[i]}</a></h4><ul>${inGroup(g).map((k) => `<li><a href="${url(k, i)}"${(tools[k].videos || []).length ? ' class="has-video"' : ''}>${esc(CARDS[i][k].name)}</a></li>`).join('')}</ul></div>`).join('');
  written += write(front, html.replace(re, () => `<!-- toolcursussen:start -->${list}\n        <!-- toolcursussen:end -->`));
}

let map = fs.readFileSync(path.join(ROOT, 'sitemap.xml'), 'utf8');
const nl = map.includes('\r\n') ? '\r\n' : '\n';
const missing = [HUB, `/en${HUB}`].filter((u) => !map.includes(`<loc>${SITE}${u}</loc>`));
if (missing.length) fs.writeFileSync(path.join(ROOT, 'sitemap.xml'), map.replace('</urlset>', () => `${missing.map((u) => `  <url><loc>${SITE}${u}</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>${nl}`).join('')}</urlset>`));
console.log(`Toolcursussen: ${Object.keys(tools).length} programma's, ${written} pagina's geschreven`);
