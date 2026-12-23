/**
 * build-tutorials.js: schrijft /academy/tutorials/ (nl en en) uit content/tutorials/<id>.js en data/tutorials/<id>.json.
 * Draai het na build-tutorial-app.js. Een tweede keer draaien schrijft 0 bestanden.
 */
'use strict';
const fs = require('fs'), path = require('path');
const { tabsBlock, applyTabs } = require('./academy-tabs');
const ROOT = path.resolve(__dirname, '..'), SITE = 'https://open-aec.com', HUB = '/academy/tutorials/', FROM = '/academy/ai-skills/', V = '20261223a';
const DEFS = path.join(ROOT, 'content/tutorials');
const defs = fs.readdirSync(DEFS).filter((f) => /^[\w-]+\.js$/.test(f)).sort().map((f) => {
  const d = require(path.join(DEFS, f));
  return { ...d, rel: JSON.parse(fs.readFileSync(path.join(ROOT, 'data/tutorials', `${d.id}.json`), 'utf8')) };
});
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const rijk = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, '<mark>$1</mark>').replace(/\[\[(.+?)\]\]/g, '<kbd>$1</kbd>');
const kaal = (s) => s.replace(/\*\*|\[\[|\]\]/g, '');
const beeld = (d, n) => `/shared/assets/tutorials/${d.id}/stap-${n}.jpg?v=${d.rel.versie}`;
let n = 0;
function save(rel, text) {
  const f = path.join(ROOT, rel);
  if (fs.existsSync(f) && fs.readFileSync(f, 'utf8').replace(/\r\n/g, '\n') === text) return;
  fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, text); n++;
}
const must = (s, re, to) => { if (!re.test(s)) throw new Error(`Niet gevonden: ${re}`); return s.replace(re, () => to); };

function page(sub, i, o) {
  const pre = ['', '/en'][i], lang = ['nl', 'en'][i], url = pre + sub, title = `${o.naam} — OpenAEC Academy`;
  let h = fs.readFileSync(path.join(ROOT, `${pre}${FROM}index.html`), 'utf8').replace(/\r\n/g, '\n');
  h = must(h, /<link rel="stylesheet" href="\/academy\/ai-skills\/[^>]*>\n\s*<link rel="alternate" type="application\/json" href="\/api\/skills\.json"[^>]*>/, `<link rel="stylesheet" href="/shared/tutorial.css?v=${V}">`);
  const kruim = [['Home', `${SITE}${pre}/`], ['Academy', `${SITE}${pre}/academy/`], ...(o.sub ? [['Tutorials', `${SITE}${pre}${HUB}`]] : []), [o.naam, SITE + url]];
  const json = { '@context': 'https://schema.org', '@graph': [
    { '@type': 'WebPage', '@id': `${SITE}${url}#webpage`, url: SITE + url, name: o.naam, inLanguage: lang, isPartOf: { '@id': `${SITE}/#website` }, breadcrumb: { '@id': `${SITE}${url}#breadcrumb` } },
    { '@type': 'BreadcrumbList', '@id': `${SITE}${url}#breadcrumb`, itemListElement: kruim.map((c, k) => ({ '@type': 'ListItem', position: k + 1, name: c[0], item: c[1] })) }, ...(o.json || [])] };
  h = must(h, /<!-- schema:start -->[\s\S]*?<!-- schema:end -->/, `<!-- schema:start -->\n  <script type="application/ld+json">\n${JSON.stringify(json, null, 2).replace(/^/gm, '  ')}\n  </script>\n  <!-- schema:end -->`);
  h = must(h, /<main id="main">[\s\S]*?<\/main>/, `<main id="main">\n  ${tabsBlock(lang, 'leren')}\n${o.body}\n  </main>`);
  h = h.split(FROM).join(sub);
  h = must(h, /<title>[^<]*<\/title>/, `<title>${esc(title)}</title>`);
  for (const [k, v] of [['name="description"', o.desc], ['property="og:title"', title], ['property="og:description"', o.desc], ['name="twitter:title"', title], ['name="twitter:description"', o.desc]]) h = must(h, new RegExp(`<meta ${k} content="[^"]*">`), `<meta ${k} content="${esc(v)}">`);
  h = must(h, /<meta name="twitter:card" content="summary">/, `<meta name="twitter:card" content="summary_large_image">\n  <meta name="twitter:image" content="${SITE}${o.beeld}">`);
  h = must(h, /<meta property="og:locale"/, `<meta property="og:image" content="${SITE}${o.beeld}">\n  <meta property="og:locale"`);
  if (o.scripts) h = must(h, /<\/body>/, `${o.scripts}\n</body>`);
  save(`${url}index.html`, applyTabs(h.replace(/[ \t]+$/gm, ''), lang, 'leren'));
}

for (const i of [0, 1]) {
  const pre = ['', '/en'][i], P = (a, b) => [a, b][i];
  const datum = (d) => new Date(`${d}T12:00:00Z`).toLocaleDateString(['nl-NL', 'en-GB'][i], { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
  for (const d of defs) {
    const N = d.stappen.length, speler = { app: d.app, t: { speel: P('Speel volgende stap', 'Play next step'), stop: P('Stop', 'Stop'), opnieuw: P('Opnieuw', 'Play again') },
      stappen: d.stappen.map((s, k) => ({ vensters: s.vensters, acties: s.acties, beeld: beeld(d, k + 1) })) };
    const down = `<a class="btn btn-primary" href="${d.rel.download}" data-gh-download="${d.repo}">${P('Download de app', 'Download the app')}</a>`;
    page(`${HUB}${d.id}/`, i, { sub: true, naam: d.titel[i], desc: d.omschrijving[i], beeld: beeld(d, d.poster || 1),
      json: [{ '@type': 'HowTo', name: `${d.app}: ${d.titel[i]}`, inLanguage: ['nl', 'en'][i], step: d.stappen.map((s, k) => ({ '@type': 'HowToStep', position: k + 1, name: s.titel[i], text: kaal(s.tekst[i]), image: SITE + beeld(d, k + 1) })) }],
      body: `
  <header class="tut-kop">
    <p class="tut-kruimel"><a href="${pre}/academy/">Academy</a> <span aria-hidden="true">/</span> <a href="${pre}${HUB}">Tutorials</a></p>
    <h1>${esc(d.titel[i])}</h1>
    <p>${rijk(d.kort[i])}</p>
  </header>
  <div class="tut">
    <ol class="tut-stappen">
${d.stappen.map((s, k) => `      <li><div class="tut-stap"><span class="nr" aria-hidden="true">${k + 1}</span><button type="button">${esc(s.titel[i])}</button><p>${rijk(s.tekst[i])}</p>${s.download ? `<p>${down}</p>` : ''}</div>
        <noscript><img src="${beeld(d, k + 1)}" alt="${esc(`${d.app}: ${s.titel[i]}`)}" width="1400" height="924" style="width:100%;height:auto"></noscript></li>`).join('\n')}
    </ol>
    <div class="tut-beeld">
      <div class="tut-doek">
        <img class="tut-poster" src="${beeld(d, d.poster || 1)}" alt="${esc(P(`Schermafbeelding van de ${d.app}`, `Screenshot of the ${d.app}`))}" width="1400" height="924">
        <button type="button" class="tut-start"><span><svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 2l14 8-14 8z" fill="currentColor"/></svg>${P('Laat het zien', 'Show me')}</span></button>
      </div>
      <div class="tut-onder"><p>${P(`De echte app, versie ${d.rel.versie}, met voorbeelddata. Klik gerust zelf.`, `The real app (in Dutch), version ${d.rel.versie}, with sample data. Feel free to click around.`)}</p><button type="button" class="tut-speel"><span>${speler.t.speel}</span></button></div>
    </div>
    <script type="application/json">${JSON.stringify(speler).replace(/</g, '\\u003c')}</script>
  </div>
  <div class="tut-na">
    <p>${P(`Bijgewerkt op de release van ${datum(d.rel.datum)}.`, `Matches the release of ${datum(d.rel.datum)}.`)} <a href="${pre}${d.productpagina}">${P(`Alles over de ${d.app}`, `All about the ${d.app}`)}</a></p>
    <p>${P('De installatie, het inloggen in de browser en de Verkenner zijn nagetekend.', 'The installer, the browser login and File Explorer are drawn, not real.')}</p>
  </div>`,
      scripts: `  <script src="/shared/downloads.js?v=${(fs.readFileSync(path.join(ROOT, 'openaec-cloud/index.html'), 'utf8').match(/downloads\.js\?v=(\w+)/) || [, V])[1]}" defer></script>\n  <script src="/shared/tutorial.js?v=${V}" defer></script>` });
  }
  page(HUB, i, { naam: 'Tutorials', beeld: beeld(defs[0], defs[0].poster || 1), desc: P('Korte tutorials per OpenAEC-programma. De echte app doet het voor, stap voor stap, en is altijd bijgewerkt op de laatste release.', 'Short tutorials for each OpenAEC program. The real app shows you, step by step, and always matches the latest release.'),
    body: `
  <header class="tut-kop">
    <p class="tut-kruimel"><a href="${pre}/academy/">Academy</a></p>
    <h1>Tutorials</h1>
    <p>${rijk(P('De **echte app** doet het voor. **Kort** en altijd **actueel**.', 'The **real app** shows you how. **Short** and always **up to date**.'))}</p>
  </header>
  <ul class="tut-lijst">
${defs.map((d) => `    <li><a href="${pre}${HUB}${d.id}/"><img src="${beeld(d, d.poster || 1)}" alt="" width="1400" height="924"><div><h2>${esc(d.titel[i])}</h2><p>${rijk(d.kort[i])}</p><p class="meta">${esc(d.app)}, ${d.stappen.length} ${P('stappen', 'steps')}</p></div></a></li>`).join('\n')}
  </ul>` });
}

const f = path.join(ROOT, 'sitemap.xml'), map = fs.readFileSync(f, 'utf8'), nl = map.includes('\r\n') ? '\r\n' : '\n';
const urls = ['', '/en'].flatMap((p) => [HUB, ...defs.map((d) => `${HUB}${d.id}/`)].map((u) => p + u)).filter((u) => !map.includes(`<loc>${SITE}${u}</loc>`));
if (urls.length) { fs.writeFileSync(f, map.replace('</urlset>', () => urls.map((u) => `  <url><loc>${SITE}${u}</loc><changefreq>weekly</changefreq><priority>0.7</priority></url>${nl}`).join('') + '</urlset>')); n++; }
console.log(`Tutorials: ${defs.length} in 2 talen, ${n} bestanden geschreven`);
