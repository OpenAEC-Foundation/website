#!/usr/bin/env node
/*
 * Bouwt de lespagina's van de opleiding OpenAEC Consultant.
 * Bron: scripts/academy/consultant/<slug>.html, een fragment met bovenaan
 *   <!--meta { ...json... } -->
 * daarna de les (een of meer <article class="cu-lesson" data-readable>),
 * dan de regel <!--examen--> en daarna de examenvragen (fieldset.pq-q en div.ex-open).
 * Uitvoer: academy/consultant/<slug>/index.html
 * Gebruik: node scripts/academy/build-consultant.js [slug ...]
 */
'use strict';
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..', '..');
const SRC = path.join(__dirname, 'consultant');
const OUT = path.join(ROOT, 'academy', 'consultant');
const V = '20261203b';
const nav = fs.readFileSync(path.join(SRC, '_nav.part'), 'utf8').replace(/\r\n/g, '\n');
const footer = fs.readFileSync(path.join(SRC, '_footer.part'), 'utf8').replace(/\r\n/g, '\n');
const esc = s => String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');

const only = process.argv.slice(2);
const files = fs.readdirSync(SRC).filter(f => f.endsWith('.html') && !f.startsWith('_'));
const metas = files.map(f => {
  const raw = fs.readFileSync(path.join(SRC, f), 'utf8').replace(/\r\n/g, '\n');
  const m = raw.match(/^<!--meta\s*([\s\S]*?)-->\n?/);
  if (!m) throw new Error(f + ': geen <!--meta--> bovenaan');
  const meta = JSON.parse(m[1]);
  const body = raw.slice(m[0].length);
  const [lesson, exam] = body.split(/\n?<!--examen-->\n?/);
  if (!exam) throw new Error(f + ': geen <!--examen--> gevonden');
  return { meta, lesson, exam };
}).sort((a, b) => a.meta.week - b.meta.week || a.meta.day - b.meta.day);
const PLAN = JSON.parse(fs.readFileSync(path.join(SRC, '_plan.json'), 'utf8'));
const DAYS = PLAN.days.map((d, i) => ({ ...d, dayNr: i + 1 }));
const bySlug = Object.fromEntries(DAYS.map(d => [d.slug, d]));
const built = new Set(metas.map(x => x.meta.slug));
for (const x of metas) {
  const d = bySlug[x.meta.slug];
  if (!d) throw new Error(x.meta.slug + ': staat niet in _plan.json');
  Object.assign(x.meta, { week: d.week, dayNr: d.dayNr, day: d.dayNr, title: x.meta.title || d.title });
  const i = d.dayNr - 1;
  x.meta.prev = i > 0 ? DAYS[i - 1].slug : '';
  x.meta.next = i < DAYS.length - 1 ? DAYS[i + 1].slug : '';
}

for (const { meta, lesson, exam } of metas) {
  if (only.length && !only.includes(meta.slug)) continue;
  const url = `https://open-aec.com/academy/consultant/${meta.slug}/`;
  const title = `Dag ${meta.dayNr}: ${meta.title} — Opleiding OpenAEC Consultant`;
  const prev = meta.prev ? bySlug[meta.prev] : null;
  const prevLive = prev && built.has(prev.slug);
  const next = meta.next && built.has(meta.next) ? bySlug[meta.next] : null;
  const ogImage = meta.ogImage ? `\n  <meta property="og:image" content="https://open-aec.com${meta.ogImage}">` : '';
  const html = `<!DOCTYPE html>
<html lang="nl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${esc(title)}</title>
  <meta name="description" content="${esc(meta.description)}">
  <link rel="canonical" href="${url}">

  <!-- Open Graph -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="OpenAEC Foundation">
  <meta property="og:title" content="${esc(title)}">
  <meta property="og:description" content="${esc(meta.description)}">
  <meta property="og:url" content="${url}">
  <meta property="og:locale" content="nl_NL">${ogImage}

  <!-- Twitter -->
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="${esc(title)}">
  <meta name="twitter:description" content="${esc(meta.description)}">

  <!-- AI / LLM discoverability -->
  <link rel="alternate" type="text/plain" href="/llms.txt" title="LLM-friendly site overview">
  <link rel="alternate" type="application/json" href="/api/tools.json" title="Machine-readable tools catalog">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/svg+xml" href="/shared/assets/logo/openaec-symbol-v2-transparent.svg">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="stylesheet" href="/shared/style.css?v=20261111">
  <link rel="stylesheet" href="/academy/consultant/opleiding.css?v=${V}">
  <!-- schema:start -->
  <!-- schema:end -->
</head>
<body data-lv="1">
${nav}
  <main id="main">

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label"><a href="/academy/consultant/" style="color: inherit; text-decoration: none;">Opleiding OpenAEC Consultant</a> · week ${meta.week}, dag ${meta.dayNr}</p>
      <h1>${meta.h1}</h1>
      <p class="lead">${meta.lead}</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="cu-wrap">
      <div class="cu-intro">
        <div><strong>Tijd</strong>${meta.time}</div>
        <div><strong>Je leert</strong>${meta.learn}</div>
        <div><strong>Je doet zelf</strong>${meta.task}</div>
      </div>

      <div class="lv-bar" role="group" aria-label="Niveau en voorlezen">
        <span>Niveau</span>
        <div class="lv-switch">
          <button type="button" data-lv="1" aria-pressed="true">Basis</button>
          <button type="button" data-lv="2" aria-pressed="false">Verdieping</button>
          <button type="button" data-lv="3" aria-pressed="false">Expert</button>
        </div>
        <button type="button" class="rd-btn" data-read aria-pressed="false"><svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M3 9v6h4l5 5V4L7 9H3zm13.5 3A4.5 4.5 0 0 0 14 8v8a4.5 4.5 0 0 0 2.5-4z"/></svg><span>Lees voor</span></button>
      </div>

${lesson.trim()}

      <article class="cu-lesson" id="examen">
        <h2><span class="cu-num">Examen</span> ${meta.title}</h2>
        <div class="ex" data-exam="${meta.slug}"${prevLive ? ` data-prev="${prev.slug}"` : ''} data-pass="0.75">
          <div class="ex-locked" hidden>
            <p>Dit examen gaat open als je het examen van <strong>dag ${prev ? prev.dayNr + ': ' + esc(prev.title) : ''}</strong> hebt gehaald. Zo doe je de opleiding in de goede volgorde.</p>
            ${prevLive ? `<a class="btn btn-ghost" href="/academy/consultant/${prev.slug}/#examen">Naar het examen van dag ${prev.dayNr}</a>` : ''}
          </div>
          <div class="ex-start">
            <p>Doe het examen de dag na de les, als je de stof hebt laten bezinken. Je hebt 75% van de meerkeuzevragen goed nodig. De open vragen kijkt je begeleider na.</p>
            <ul class="ex-rules">
              <li>Het examen opent op <strong>volledig scherm</strong>. Verlaat je het scherm of wissel je van venster, dan wordt dat genoteerd.</li>
              <li>Je doet het examen <strong>onder toezicht</strong> van je begeleider, zonder andere hulpmiddelen: geen AI, geen zoekmachine, geen aantekeningen.</li>
              <li>Open vragen <strong>typ je zelf</strong>. Plakken kan niet.</li>
            </ul>
            <label>Je naam (zoals op je OpenAEC-account)<input type="text" autocomplete="name"></label>
            <button type="button" class="btn btn-primary">Start het examen</button>
          </div>
          <form class="ex-form pq" hidden>
            <h3 style="margin-top:0">Examen: ${esc(meta.title)}</h3>
${exam.trim()}
            <p class="ex-warn" aria-live="polite"></p>
            <div class="pq-actions"><button type="submit" class="btn btn-primary">Examen inleveren</button></div>
          </form>
          <div class="ex-done" hidden>
            <p data-result></p>
            <div class="pq-actions">
              <button type="button" class="btn btn-secondary" data-download>Download je antwoorden voor de begeleider</button>
              <button type="button" class="btn btn-ghost" data-retry>Examen opnieuw doen</button>
            </div>
          </div>
        </div>
      </article>

      <div class="cu-next">
        ${prevLive ? `<a class="btn btn-ghost" href="/academy/consultant/${prev.slug}/">&larr; Dag ${prev.dayNr}: ${prev.title}</a>` : `<a class="btn btn-ghost" href="/academy/consultant/">&larr; Naar de opleiding</a>`}
        ${next ? `<a class="btn btn-primary" href="/academy/consultant/${next.slug}/">Dag ${next.dayNr}: ${next.title} &rarr;</a>` : `<a class="btn btn-primary" href="/academy/consultant/">Naar het overzicht &rarr;</a>`}
      </div>
    </div>
  </div></section>
  </main>

${footer}
  <script src="/academy/consultant/opleiding.js?v=${V}"></script>
  <script src="/shared/i18n.js?v=20261105"></script>
</body>
</html>
`;
  const dir = path.join(OUT, meta.slug);
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, 'index.html'), html.replace(/\n/g, '\r\n'));
  console.log('academy/consultant/' + meta.slug + '/index.html');
}

/* ---------- Overzichtspagina ---------- */
{
  const url = 'https://open-aec.com/academy/consultant/';
  const title = 'Opleiding OpenAEC Consultant — OpenAEC Academy';
  const desc = 'In vier weken van nul naar consultant: eerst de bouw en IT, dan GitHub, AI en ERP, en pas aan het eind implementeren. Elke dag een les, daarna een examen.';
  const live = DAYS.filter(d => built.has(d.slug)).length;
  const week = w => {
    const days = DAYS.filter(d => d.week === w.nr);
    const items = days.map(d => built.has(d.slug)
      ? `            <li><a class="pr-step" data-step="${d.slug}" href="/academy/consultant/${d.slug}/"><div><h3>Dag ${d.dayNr} · ${d.title}</h3><p>${d.desc}</p></div><span class="pr-status">Nog niet gedaan</span></a></li>`
      : `            <li><div class="pr-step is-soon"><div><h3>Dag ${d.dayNr} · ${d.title}</h3><p>${d.desc}</p></div><span class="pr-status">In voorbereiding</span></div></li>`).join('\n');
    return `        <div class="op-week">
          <h3>Week ${w.nr} · ${w.title}${w.cert ? ' · ' + w.cert : ''}</h3>
          <p>${w.intro}</p>
          <ol class="pr-route" style="counter-reset: stap ${days[0].dayNr - 1}">
${items}
          </ol>
        </div>`;
  };
  const html = `<!DOCTYPE html>
<html lang="nl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${title}</title>
  <meta name="description" content="${desc}">
  <link rel="canonical" href="${url}">

  <!-- Open Graph -->
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="OpenAEC Foundation">
  <meta property="og:title" content="${title}">
  <meta property="og:description" content="${desc}">
  <meta property="og:url" content="${url}">
  <meta property="og:locale" content="nl_NL">

  <!-- Twitter -->
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="${title}">
  <meta name="twitter:description" content="${desc}">

  <!-- AI / LLM discoverability -->
  <link rel="alternate" type="text/plain" href="/llms.txt" title="LLM-friendly site overview">
  <link rel="alternate" type="application/json" href="/api/tools.json" title="Machine-readable tools catalog">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/svg+xml" href="/shared/assets/logo/openaec-symbol-v2-transparent.svg">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="stylesheet" href="/shared/style.css?v=20261111">
  <link rel="stylesheet" href="/academy/consultant/opleiding.css?v=${V}">
  <!-- schema:start -->
  <!-- schema:end -->
</head>
<body>
${nav}
  <main id="main">

  <header class="product-head surface-spot">
    <div class="product-head-inner">
      <p class="pill-label"><a href="/academy/" style="color: inherit; text-decoration: none;">Academy</a> · opleiding</p>
      <h1>Opleiding OpenAEC <span class="accent">Consultant</span></h1>
      <p class="lead">In ongeveer vier weken van nul naar consultant. Je begint bij de basis: wat de bouw is, wie er werken en hoe IT werkt. Daarna leer je het gereedschap kennen, en pas aan het eind ga je zelf implementeren.</p>
    </div>
  </header>

  <section class="section"><div class="container">
    <div class="cu-wrap">
      <div class="cu-intro">
        <div><strong>Voor wie</strong>Mensen die consultant willen worden bij een OpenAEC-implementatiepartner. Je hoeft niets van de bouw of van IT te weten.</div>
        <div><strong>Duur</strong>Richtlijn vier weken van vijf lesdagen. Sneller kan, langzamer ook: tussen twee en acht weken.</div>
        <div><strong>Resultaat</strong>Aan het eind de certificaten ERPNext-consultant en SuperCloud-consultant.</div>
      </div>

      <figure class="cu-fig"><img src="/shared/assets/academy/consultant/opleiding-vier-weken.svg" alt="De opleiding in vier weken: de bouw, samenwerken en IT, gereedschap leren kennen, en toepassen en implementeren" width="1200" height="530"><figcaption><strong>De route.</strong> Twintig lesdagen. Je begint bij de basis; implementeren komt pas in de laatste week.</figcaption></figure>

      <h2>Hoe de opleiding werkt</h2>
      <p>Elke lesdag bestaat uit een lange les met uitleg, schema's, tekeningen, screenshots en opdrachten. De volgende dag begin je met het examen over die les. Pas als je dat hebt gehaald, gaat het examen van de volgende les open. Zo bouw je de kennis stap voor stap op, vanaf de basis.</p>
      <ul class="pr-goals">
        <li><strong>Niveaus.</strong> Elke les heeft een basis (de examenstof), verdieping en expertblokken. Kies bovenaan de les hoeveel je wilt zien.</li>
        <li><strong>Voorlezen.</strong> Met de knop Lees voor leest de browser de les hardop voor.</li>
        <li><strong>Examens.</strong> Op volledig scherm, onder toezicht en zonder hulpmiddelen. Meerkeuzevragen worden direct nagekeken; open vragen typ je zelf en kijkt je begeleider na.</li>
        <li><strong>Voortgang.</strong> Die wordt voorlopig in je browser bewaard. Later komt hij bij je OpenAEC-account, dat iedereen kan aanmaken.</li>
      </ul>

      <h2>De route</h2>
      <p class="pr-route-count" data-route-count>0 van de ${live} examens gehaald.</p>
      <div class="op-weeks">
${PLAN.weeks.map(week).join('\n')}
      </div>

      <h2>OpenAEC Consultant worden</h2>
      <p>Implementatiepartners van OpenAEC zijn erkend in drie lagen. Hoe meer gecertificeerde consultants een partner heeft, hoe hoger de laag. Met deze opleiding telt je certificaat mee voor de erkenning van je werkgever. Wil je partner worden, neem dan contact op via <a href="mailto:info@open-aec.com">info@open-aec.com</a>.</p>
      <p>Al ervaring met de SuperCloud? Het korte profiel <a href="/academy/implementatie-supercloud/">Implementatie SuperCloud</a> staat ook open.</p>

      <p><button type="button" class="pr-reset" data-route-reset>Mijn voortgang in deze opleiding wissen</button></p>
    </div>
  </div></section>
  </main>

${footer}
  <script src="/academy/consultant/opleiding.js?v=${V}"></script>
  <script src="/shared/i18n.js?v=20261105"></script>
</body>
</html>
`;
  if (!only.length) {
    fs.writeFileSync(path.join(OUT, 'index.html'), html.replace(/\n/g, '\r\n'));
    console.log('academy/consultant/index.html');
  }
}
