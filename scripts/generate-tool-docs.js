#!/usr/bin/env node
// Bouwt /documentatie/: per tool de versie en de volledige API (REST en MCP).
// De beschrijvingen komen uit de repo's zelf (OpenAPI, mcp-tools.json, markdown of broncode);
// hier staat alleen waar ze te vinden zijn. Versies komen uit data/stats.json en
// data/release-notes/, dus draai dit na die stappen.
//
//   node scripts/generate-tool-docs.js            # ophalen en bouwen
//   node scripts/generate-tool-docs.js --offline  # alleen bouwen uit data/tool-docs/
//
// Faalt een bron, dan blijft de vorige versie van die tool staan.
const fs = require('fs');
const path = require('path');
const ROOT = path.join(__dirname, '..');
const DATA = path.join(ROOT, 'data', 'tool-docs');
const OUT = path.join(ROOT, 'documentatie');
const OFFLINE = process.argv.includes('--offline');

// type: openapi | openapi-yaml | mcp-json | md-rest | md-tools | md-groepen | code | catalogus
const BRONNEN = {
  openCad: { repo: 'HakanSeven12/OpenCADStudio', basis: 'http://127.0.0.1:8090', bronnen: [['openapi', 'src/rest_openapi.json'], ['link', 'docs/automation/API-SPEC.md']] },
  openInfra: { bronnen: [['mcp-json', 'mcp/mcp-tools.json']] },
  openPdf: { bronnen: [['code', 'open-pdf-studio/src-tauri/src/mcp_server.rs']] },
  openCalculations: { basis: 'http://127.0.0.1:3879/api/v1', mcp: 'http://127.0.0.1:3879/mcp', sleutel: true, bronnen: [['mcp-json', 'packages/desktop/public/mcp-tools.json'], ['md-rest', 'docs/api.md'], ['link', 'docs/mcp.md']] },
  openPlanner: { basis: 'http://127.0.0.1:8080', mcp: 'http://127.0.0.1:3878/mcp', sleutel: true, bronnen: [['openapi-yaml', 'headless/server/openapi.yaml'], ['md-groepen', 'docs/headless-mcp.md', 'opdrachten'], ...['reads', 'tasks', 'dependencies', 'calendarsAndProject', 'resources', 'baselines', 'documents', 'files', 'externalLinks', 'guide', 'xerProvenance', 'edit', 'selection', 'view', 'layouts', 'screen', 'taskFieldsView'].map(f => ['uitleg', `src/commands/${f}.ts`]), ['link', 'docs/headless-api.md']] },
  openOffice: { bronnen: [['mcp-json', 'public/mcp-tools.json']] },
  openPointcloud: { bronnen: [['md-rest', 'docs/cloud-api.md'], ['md-tools', 'docs/cloud-api.md'], ['md-tools', 'native/MCP.md'], ['link', 'native/API.md']] },
  openFrame: { bronnen: [['mcp-json', 'ui/src/lib/mcp-tools.json'], ['link', 'docs/API-MCP.md']] },
  openCalc: { basis: 'http://127.0.0.1:9742', bronnen: [['openapi', 'docs/api/openapi.json'], ['md-tools', 'docs/mcp-desktop.md'], ['link', 'docs/API.md']] },
  openBim: { bronnen: [['code', 'automation/mcp/open_bim_studio_mcp.py'], ['link', 'docs/wiki/Automation-API.md']] },
  cptViewer: { basis: 'http://127.0.0.1:8787', bronnen: [['md-rest', 'docs/API.md'], ['code', 'apps/desktop/src-tauri/src/studio_mcp.rs']] },
  openPilePlan: { mcp: 'http://127.0.0.1:46537/mcp', sleutel: true, bronnen: [['md-groepen', 'docs/mcp.md', 'tools'], ['uitleg', 'apps/pile-plan-studio/src/app/mcp/protocol.ts']] },
  openPaint: { basis: 'http://127.0.0.1:47831', sleutel: true, bronnen: [['md-rest', 'docs/API.md'], ['mcp-json', 'src/supercloud/mcp-tools.json'], ['link', 'docs/MCP.md']] },
  openEnergy: { basis: 'http://127.0.0.1:3007', bronnen: [['md-rest', 'docs/nta8800-api.md'], ['link', 'docs/nta8800-mcp.md']] },
  openHeatloss: { bronnen: [['code', 'mcp-server/src/index.ts'], ['link', 'mcp-server/README.md']] },
  openFem: { repo: 'OpenAEC-Foundation/open-fem-studio-mechanics', bronnen: [['mcp-json', 'src-tauri/crates/openaec-mcp-server/assets/api-catalogus.json'], ['link', 'src-tauri/crates/openaec-mcp-server/README.md']] },
  openBimSuite: { repo: 'OpenAEC-Foundation/open-bim-suite', bronnen: [['code', 'src/remote/mcp.rs']] },
};
const HANDLEIDING = { openPdf: '/open-pdf-studio/handleiding/', openPointcloud: '/open-pointcloud-studio/handleiding/' };

const esc = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const kaal = s => String(s || '').replace(/\[([^\]]+)\]\([^)]*\)/g, '$1').replace(/[`*]/g, '').replace(/\s+/g, ' ').trim();
const leesJson = f => { try { return JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8')); } catch (e) { return null; } };

// ---------- lezers ----------
function tekst(s) { try { return JSON.parse('"' + s.replace(/\\\r?\n\s*/g, '').replace(/\r?\n\s*/g, ' ') + '"'); } catch (e) { return s.replace(/\\"/g, '"'); } }
function blok(s, i) { // vanaf de eerste { op of na i, tot de bijbehorende }
  const a = s.indexOf('{', i); if (a < 0) return null;
  let d = 0, q = false;
  for (let k = a; k < s.length && k < a + 30000; k++) {
    const c = s[k];
    if (q) { if (c === '\\') k++; else if (c === '"') q = false; continue; }
    if (c === '"') q = true; else if (c === '{') d++; else if (c === '}' && !--d) return s.slice(a, k + 1);
  }
  return null;
}
function type(p) {
  if (!p || typeof p !== 'object') return '';
  if (p.enum) return p.enum.map(String).join(' | ');
  if (p.$ref) return p.$ref.split('/').pop();
  if (p.oneOf || p.anyOf) return (p.oneOf || p.anyOf).map(type).filter(Boolean).join(' of ');
  const t = Array.isArray(p.type) ? p.type.join(' | ') : p.type || '';
  return t === 'array' && p.items ? 'array van ' + (type(p.items) || 'waarden') : t;
}
function velden(schema) {
  const props = schema && schema.properties; if (!props) return [];
  const moet = schema.required || [];
  return Object.entries(props).filter(([, p]) => p && typeof p === 'object').map(([n, p]) => ({ n, t: type(p), v: moet.includes(n), o: kaal(p.description) }));
}
const rijen = md => md.replace(/```[\s\S]*?```/g, '').split(/\r?\n/).filter(r => /^\s*\|/.test(r)).map(r => r.trim().replace(/^\||\|$/g, '').split(/(?<!\\)\|/).map(c => c.replace(/\\\|/g, '|').trim()));

function openapi(d) {
  const los = o => o && o.$ref ? o.$ref.slice(2).split('/').reduce((x, k) => x && x[k], d) || o : o;
  const uit = [];
  for (const [pad, ops] of Object.entries(d.paths || {})) for (const [m, op] of Object.entries(ops)) {
    if (!/^(get|post|put|patch|delete)$/.test(m)) continue;
    const params = [...(ops.parameters || []), ...(op.parameters || [])].map(los).map(p => ({ n: p.name, t: type(los(p.schema)), v: !!p.required, o: kaal(p.description) }));
    const body = los(op.requestBody); const inhoud = body && body.content && Object.entries(body.content)[0];
    const schema = inhoud && los(inhoud[1].schema);
    uit.push({ m: m.toUpperCase(), p: pad, o: kaal(op.summary || op.description), velden: params.concat(velden(schema)), antwoord: Object.entries(op.responses || {}).map(([c, r]) => [c, kaal((los(r) || {}).description)]) });
  }
  return uit;
}
function openapiYaml(s) {
  const uit = []; let pad = null, op = null;
  const deel = (s.split(/^paths:\s*$/m)[1] || '').split(/^\S/m)[0];
  for (const r of deel.split(/\r?\n/)) {
    let m;
    if ((m = r.match(/^ {2}(\/\S*):\s*$/))) pad = m[1];
    else if ((m = r.match(/^ {4}(get|post|put|patch|delete):\s*$/))) uit.push(op = { m: m[1].toUpperCase(), p: pad, o: '', velden: [], antwoord: [] });
    else if (op && (m = r.match(/^ {6}summary: (.+)$/))) op.o = kaal(m[1].replace(/^['"]|['"]$/g, ''));
    else if (op && (m = r.match(/^ {8}'(\d{3})':/))) op.antwoord.push([m[1], '']);
    else if (op && op.antwoord.length && (m = r.match(/^ {10}description: (.+)$/))) op.antwoord[op.antwoord.length - 1][1] = kaal(m[1].replace(/^['"]|['"]$/g, ''));
  }
  return uit;
}
function mdRest(md) {
  const uit = new Map();
  for (const c of rijen(md)) {
    let m = kaal(c[0]).match(/^(GET|POST|PUT|PATCH|DELETE)\s+(\/\S*)$/), rest = c.slice(1);
    if (!m && /^(GET|POST|PUT|PATCH|DELETE)$/.test(kaal(c[0])) && /^\//.test(kaal(c[1]))) { m = [0, kaal(c[0]), kaal(c[1])]; rest = c.slice(2); }
    if (!m) continue;
    const o = kaal(rest[rest.length - 1]); const naam = rest.length > 1 && /^`[\w.]+`$/.test(rest[0]) ? kaal(rest[0]) : '';
    if (!uit.has(m[1] + m[2])) uit.set(m[1] + m[2], { m: m[1], p: m[2], o: /^[—-]?$/.test(o) ? '' : o, naam, velden: [], antwoord: [] });
  }
  return [...uit.values()];
}
function mdTools(md) {
  const uit = []; let aan = false, kop = [];
  const r = rijen(md);
  r.forEach((c, i) => {
    if (r[i + 1] && r[i + 1].every(x => /^:?-+:?$/.test(x))) { kop = c.map(kaal); aan = /^(tool|command|opdracht)$/i.test(kop[0]); return; }
    const namen = [...(c[0] || '').matchAll(/`([a-z][\w.]*)`/gi)].map(m => m[1]);
    if (!aan || !namen.length) return;
    const pi = kop.findIndex(k => /param|argument|input|invoer/i.test(k)); let oi = kop.findIndex(k => /what|does|doet|wat|description|beschrijving/i.test(k)); if (oi < 0) oi = c.length - 1;
    for (const n of namen) uit.push({ n, o: kaal(c[oi]), velden: [], invoer: pi > 0 && !/^—?$/.test(kaal(c[pi])) ? kaal(c[pi]) : '' });
  });
  return uit;
}
function mdGroepen(md, woord) {
  const uit = []; let aan = false; const r = rijen(md);
  r.forEach((c, i) => {
    if (r[i + 1] && r[i + 1].every(x => /^:?-+:?$/.test(x))) { aan = new RegExp('^' + woord + '$', 'i').test(kaal(c[1])); return; }
    if (aan && c[1]) for (const m of c[1].matchAll(/`([a-z][\w.]*)`/gi)) uit.push({ n: m[1], o: '', g: kaal(c[0]), velden: [] });
  });
  return uit;
}
function code(s) {
  const S = '"((?:[^"\\\\]|\\\\[\\s\\S])*)"', uit = new Map();
  const vormen = [
    new RegExp('"name"\\s*:\\s*"([a-z][a-z0-9_]+)"\\s*,\\s*"description"\\s*:\\s*' + S, 'g'),
    new RegExp('\\btool\\(\\s*"([a-z][a-z0-9_]+)"\\s*,\\s*' + S, 'g'),
    new RegExp('\\(\\s*"(studio_[a-z0-9_]+)"\\s*,\\s*' + S, 'g'),
  ];
  for (const v of vormen) for (const m of s.matchAll(v)) {
    if (uit.has(m[1])) continue;
    let na = m.index + m[0].length, o = tekst(m[2]), j;
    while ((j = s.slice(na).match(/^\s*"((?:[^"\\]|\\[\s\S])*)"/))) { o += tekst(j[1]); na += j[0].length; } // Python: aaneengesloten strings
    let schema = null;
    const venster = s.slice(na, na + 60);
    if (/^\s*,/.test(venster)) try { const b = JSON.parse(blok(s, na)); schema = b.properties ? b : { properties: b }; } catch (e) { /* schema niet los te lezen */ }
    uit.set(m[1], { n: m[1], o: kaal(o), velden: velden(schema) });
  }
  return [...uit.values()];
}

// Alleen namen en beschrijvingen uit TypeScript: { id: 'x', description: 'a' + `b` } of definition("x", "a").
function uitleg(s) {
  const uit = new Map(), los = t => [...t.matchAll(/'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"|`((?:[^`\\]|\\.)*)`/g)].map(m => (m[1] || m[2] || m[3] || '').replace(/\$\{[^}]*\}/g, '').replace(/\\(.)/g, '$1')).join('');
  const L = `(?:'(?:[^'\\\\]|\\\\.)*'|"(?:[^"\\\\]|\\\\.)*"|\`(?:[^\`\\\\]|\\\\.)*\`)`;
  for (const m of s.matchAll(new RegExp(`\\bid: '([\\w.]+)',\\s*description:\\s*(${L}(?:\\s*\\+\\s*${L})*)`, 'g'))) uit.set(m[1], kaal(los(m[2])));
  for (const m of s.matchAll(new RegExp(`\\bdefinition\\(\\s*"(\\w+)",\\s*(${L})`, 'g'))) uit.set(m[1], kaal(los(m[2])));
  return uit;
}

async function haal(repo, pad) {
  const r = await fetch(`https://raw.githubusercontent.com/${repo}/HEAD/${pad}`, { signal: AbortSignal.timeout(40000) });
  if (!r.ok) throw new Error(`${r.status} ${repo}/${pad}`);
  const b = Buffer.from(await r.arrayBuffer());
  const t = b.toString('utf8'); return t.includes('\uFFFD') ? new TextDecoder('windows-1252').decode(b) : t;
}
async function lees(key, tool) {
  const c = BRONNEN[key], repo = c.repo || 'OpenAEC-Foundation/' + tool.repo;
  const d = { rest: [], tools: [], bronnen: [], basis: c.basis || '', mcp: c.mcp || '', sleutel: !!c.sleutel };
  for (const [soort, pad, extra] of c.bronnen) {
    if (soort === 'uitleg') { const u = uitleg(await haal(repo, pad)); for (const t of d.tools) if (!t.o && u.has(t.n)) t.o = u.get(t.n); continue; }
    d.bronnen.push({ url: `https://github.com/${repo}/blob/HEAD/${pad}`, naam: path.basename(pad) });
    if (soort === 'link') continue;
    const s = await haal(repo, pad);
    if (soort === 'openapi') d.rest.push(...openapi(JSON.parse(s)));
    if (soort === 'openapi-yaml') d.rest.push(...openapiYaml(s));
    if (soort === 'md-rest') d.rest.push(...mdRest(s));
    let t = [];
    if (soort === 'mcp-json') { const j = JSON.parse(s); t = (Array.isArray(j) ? j : j.tools || j.commands).map(x => ({ n: x.name, o: kaal(x.description), velden: velden(x.inputSchema || x.parameters) })); }
    if (soort === 'md-tools') t = mdTools(s);
    if (soort === 'md-groepen') t = mdGroepen(s, extra);
    if (soort === 'code') t = code(s);
    for (const x of t) if (!d.tools.some(y => y.n === x.n)) d.tools.push(x);
  }
  // Open CalcSheet Studio: de REST-tabel noemt per route de tool; neem beschrijving en velden daarvan over.
  for (const r of d.rest) if (r.naam) { const t = d.tools.find(x => x.n === r.naam || x.n.endsWith('_' + r.naam)); if (t) { if (!r.o || r.o.length < 40) r.o = t.o; if (!r.velden.length) r.velden = t.velden; } }
  if (!d.rest.length && !d.tools.length) throw new Error('niets gevonden');
  return d;
}

// ---------- tools en versies ----------
function catalogus() {
  const h = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
  const nl = k => { const m = h.match(new RegExp(`\\b${k}: \\{[^}]*?title: "([^"]+)"`)); return m && m[1]; };
  const stats = (leesJson('data/stats.json') || {}).repos || [];
  return [...h.matchAll(/<article class="tool-card[\s\S]*?<\/article>/g)].map(([a]) => {
    const g = re => (a.match(re) || [])[1] || '';
    const key = g(/tools\.items\.(\w+)\.title/), href = g(/href="(\/[^"]*)" class="tool-link"/);
    const repo = g(/data-repo="([^"]*)"/) || g(/github\.com\/[^/"]+\/([^/"]+)/);
    const st = stats.find(s => s.name.toLowerCase() === repo.toLowerCase()) || {};
    const rn = (leesJson(`data/release-notes/${repo}.json`) || {}).latestStable || {};
    const nieuw = (rn.date || '') >= (st.latestReleaseDate || '') && rn.tag ? { v: rn.tag, d: rn.date } : { v: st.latestRelease, d: st.latestReleaseDate };
    return { key, naam: kaal(g(/\.title">([^<]+)</) || nl(key) || key), repo, slug: href ? href.replace(/\//g, '') : key.replace(/[A-Z]/g, c => '-' + c.toLowerCase()),
      icoon: g(/tool-icon" src="([^"]*)"/), pagina: href, demo: g(/href="(https:[^"]*)"[^>]*data-i18n="tools\.liveDemo"/), oms: kaal(g(/\.desc">([\s\S]*?)<\/p>/)),
      github: (a.match(/href="(https:\/\/github\.com\/[^/"]+\/[^/"]+)"/) || [])[1] || st.url || '', versie: nieuw.v || '', datum: nieuw.d ? String(nieuw.d).slice(0, 10) : '', soon: /is-soon/.test(a.slice(0, 80)) };
  });
}

// ---------- pagina's ----------
const dag = d => d ? new Date(d + 'T12:00:00Z').toLocaleDateString('nl-NL', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }) : '';
function pagina({ titel, oms, url, kruimel, main }) {
  return `<!DOCTYPE html>
<html lang="nl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${esc(titel)} — OpenAEC Foundation</title>
  <meta name="description" content="${esc(oms)}">
  <link rel="canonical" href="https://open-aec.com${url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="OpenAEC Foundation">
  <meta property="og:title" content="${esc(titel)}">
  <meta property="og:description" content="${esc(oms)}">
  <meta property="og:url" content="https://open-aec.com${url}">
  <meta property="og:locale" content="nl_NL">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="${esc(titel)}">
  <meta name="twitter:description" content="${esc(oms)}">
  <link rel="alternate" type="text/plain" href="/llms.txt" title="LLM-friendly site overview">
  <link rel="alternate" type="application/json" href="/api/tools.json" title="Machine-readable tools catalog">
  <link rel="icon" href="/favicon.ico?v=20261229" sizes="32x32">
  <link rel="icon" type="image/svg+xml" href="/shared/assets/logo/openaec-symbol-v2-transparent.svg?v=20261225">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png?v=20261229">
  <link rel="stylesheet" href="/shared/style.css?v=20261229">
  <link rel="stylesheet" href="/shared/documentatie.css?v=20261225">
</head>
<body>
<!-- Gemaakt door scripts/generate-tool-docs.js; niet met de hand wijzigen. -->
<div id="shared-nav"></div>
<script src="/shared/nav.js?v=20261230"></script>
<script src="/shared/feedback.js?v=20261225" defer></script>
<main id="main" class="dc">
${kruimel ? `<nav class="dc-kruimel" aria-label="Kruimelpad"><a href="/documentatie/">Documentatie</a><span aria-hidden="true">/</span><span aria-current="page">${esc(kruimel)}</span></nav>` : ''}
${main}
</main>
<div id="shared-footer"><!-- footer:start --><!-- footer:end --></div>
<script src="/shared/documentatie.js" defer></script>
<script src="/shared/i18n.js?v=20261105"></script>
</body>
</html>
`;
}
const tabel = v => v.length ? `<div class="table-scroll"><table class="dc-velden"><thead><tr><th>Veld</th><th>Type</th><th>Uitleg</th></tr></thead><tbody>${v.map(x => `<tr><td><code>${esc(x.n)}</code>${x.v ? '<span class="dc-moet">verplicht</span>' : ''}</td><td>${esc(x.t)}</td><td>${esc(x.o)}</td></tr>`).join('')}</tbody></table></div>` : '';
const anker = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
function item(kop, id, o, binnen) {
  return binnen ? `<details class="dc-item" id="${id}"><summary>${kop}<span class="dc-oms">${esc(o)}</span></summary><div class="dc-in">${binnen}</div></details>` : `<div class="dc-item dc-plat" id="${id}">${kop}<span class="dc-oms">${esc(o)}</span></div>`;
}
const kort = o => { const z = o.length > 170 ? o.slice(0, 170).replace(/\s\S*$/, '') + ' …' : o; return z; };
function groepeer(lijst, van) { const m = new Map(); for (const x of lijst) { const g = van(x); if (!m.has(g)) m.set(g, []); m.get(g).push(x); } return m; }
function restGroep(r) { const d = r.p.split('/').filter(x => x && !/^(api|v\d+)$/.test(x)); return d.length ? d[0].replace(/[{}:]/g, '') : 'algemeen'; }
function toolGroepen(tools) {
  if (tools.some(t => t.g)) return groepeer(tools, t => t.g || 'overig');
  const eerst = tools.map(t => t.n.split(/[_.]/)[0]); const gelijk = eerst.length > 3 && eerst.every(x => x === eerst[0]);
  const m = groepeer(tools, t => t.n.split(/[_.]/)[gelijk ? 1 : 0] || 'overig'); const uit = new Map(), rest = [];
  for (const [g, l] of m) l.length > 1 ? uit.set(g, l) : rest.push(...l);
  if (rest.length) uit.set(uit.size ? 'overig' : 'tools', rest); return uit;
}
function toolPagina(t, d) {
  const url = `/documentatie/${t.slug}/`;
  const rg = d ? groepeer(d.rest, restGroep) : new Map(), tg = d ? toolGroepen(d.tools) : new Map();
  const rest = [...rg].map(([g, l]) => `<h3 id="rest-${anker(g)}">${esc(g)}</h3>` + l.map(r => item(`<code class="dc-m dc-${r.m.toLowerCase()}">${r.m}</code><code class="dc-pad">${esc(r.p)}</code>`, anker('r-' + r.m + r.p), kort(r.o),
    (r.o.length > 170 ? `<p>${esc(r.o)}</p>` : '') + tabel(r.velden) + (r.antwoord.length ? `<p class="dc-antw"><strong>Antwoord</strong> ${r.antwoord.map(([c, o]) => `<span><code>${esc(c)}</code> ${esc(o)}</span>`).join('')}</p>` : ''))).join('')).join('');
  const tools = [...tg].map(([g, l]) => `<h3 id="tool-${anker(g)}">${esc(g)}</h3>` + l.map(x => item(`<code class="dc-pad">${esc(x.n)}</code>`, anker('t-' + x.n), kort(x.o),
    (x.o.length > 170 ? `<p>${esc(x.o)}</p>` : '') + (x.invoer ? `<p><strong>Invoer</strong> ${esc(x.invoer)}</p>` : '') + tabel(x.velden))).join('')).join('');
  const zij = (kop, m, pre) => m.size ? `<p>${kop}</p><ul>${[...m].map(([g, l]) => `<li><a href="#${pre}-${anker(g)}">${esc(g)} <span>${l.length}</span></a></li>`).join('')}</ul>` : '';
  const main = `<header class="dc-kop"><img src="${t.icoon}" alt="" width="72" height="72"><div><h1>${esc(t.naam)}</h1><p>${esc(t.oms)}</p>
<ul class="dc-feiten">${t.versie ? `<li>Versie <strong>${esc(t.versie)}</strong>${t.datum ? ` van ${dag(t.datum)}` : ''}</li>` : ''}${d && d.rest.length ? `<li><strong>${d.rest.length}</strong> endpoints</li>` : ''}${d && d.tools.length ? `<li><strong>${d.tools.length}</strong> tools voor AI-assistenten</li>` : ''}</ul>
<p class="dc-knoppen">${t.pagina ? `<a class="btn btn-primary" href="${t.pagina}">Productpagina</a>` : ''}${HANDLEIDING[t.key] ? `<a class="btn btn-secondary" href="${HANDLEIDING[t.key]}">Handleiding</a>` : ''}${t.github ? `<a class="btn btn-secondary" href="${esc(t.github)}" target="_blank" rel="noopener">GitHub</a>` : ''}</p></div></header>
<div class="dc-blad"><aside class="dc-zij" aria-label="Op deze pagina">${zij('REST-API', rg, 'rest')}${zij('AI-tools', tg, 'tool')}</aside><div class="dc-hoofd">
<label class="dc-zoek"><span>Zoek in deze API</span><input type="search" data-dc-zoek placeholder="Bijvoorbeeld export of project"></label><p class="dc-leeg" hidden>Niets gevonden. Probeer een ander woord.</p>
${d.basis || d.mcp || d.sleutel ? `<section class="dc-start"><h2>Verbinden</h2>${d.basis ? `<p>REST-API <code>${esc(d.basis)}</code></p>` : ''}${d.mcp ? `<p>MCP-server <code>${esc(d.mcp)}</code></p>` : ''}<p>De API draait op je eigen computer.${d.sleutel ? ' Stuur bij elk verzoek de sleutel mee: <code>Authorization: Bearer &lt;sleutel&gt;</code>.' : ''}</p></section>` : ''}
${rest ? `<section><h2 id="rest">REST-API</h2><p>Aanroepen via HTTP, vanuit je eigen script of programma.</p>${rest}</section>` : ''}
${tools ? `<section><h2 id="tools">Tools voor AI-assistenten (MCP)</h2><p>Een AI-assistent die MCP ondersteunt, kan deze opdrachten uitvoeren.</p>${tools}</section>` : ''}
<p class="dc-bron">Overgenomen uit de broncode op GitHub, in de taal van de makers: ${d.bronnen.map(b => `<a href="${esc(b.url)}" target="_blank" rel="noopener">${esc(b.naam)}</a>`).join(', ')}.</p></div></div>`;
  return pagina({ titel: `${t.naam}: documentatie en API`, oms: `Versie, endpoints en AI-tools van ${t.naam}, overgenomen uit de broncode op GitHub.`, url, kruimel: t.naam, main });
}
function overzicht(tools) {
  const met = tools.filter(t => t.d), zonder = tools.filter(t => !t.d);
  const som = k => met.reduce((n, t) => n + t.d[k].length, 0);
  const rij = t => `<li class="dc-rij" data-dc-tekst="${esc((t.naam + ' ' + t.oms).toLowerCase())}"><img src="${t.icoon}" alt="" width="52" height="52" loading="lazy"><div class="dc-naam"><h3>${t.d ? `<a href="/documentatie/${t.slug}/">${esc(t.naam)}</a>` : t.pagina ? `<a href="${t.pagina}">${esc(t.naam)}</a>` : esc(t.naam)}</h3><p>${esc(t.oms)}</p></div>
<div class="dc-versie">${t.versie ? `<strong>${esc(t.versie)}</strong><span>${dag(t.datum)}</span>` : `<span>${t.soon ? 'Binnenkort' : 'Nog geen versie'}</span>`}</div>
<div class="dc-tel">${t.d ? [t.d.rest.length && `<span><strong>${t.d.rest.length}</strong> endpoints</span>`, t.d.tools.length && `<span><strong>${t.d.tools.length}</strong> AI-tools</span>`].filter(Boolean).join('') : ''}</div></li>`;
  const main = `<header class="dc-kop dc-kop-los"><div><h1>Documentatie</h1><p>Van elke tool de nieuwste versie en de volledige API. ${som('rest')} endpoints en ${som('tools')} opdrachten voor AI-assistenten, rechtstreeks uit de broncode op GitHub.</p>
<label class="dc-zoek"><span>Zoek een tool</span><input type="search" data-dc-zoek placeholder="Bijvoorbeeld planning of PDF"></label></div></header>
<p class="dc-leeg" hidden>Geen tool gevonden. Probeer een ander woord.</p>
<section><h2>Tools met een API</h2><ul class="dc-lijst">${met.map(rij).join('\n')}</ul></section>
<section><h2>Overige tools</h2><p>Hiervan staat nog geen API-beschrijving op GitHub.</p><ul class="dc-lijst">${zonder.map(rij).join('\n')}</ul></section>`;
  return pagina({ titel: 'Documentatie van alle tools', oms: 'De nieuwste versie en de volledige API van elke OpenAEC-tool: endpoints, velden en opdrachten voor AI-assistenten.', url: '/documentatie/', main });
}

(async () => {
  fs.mkdirSync(DATA, { recursive: true }); fs.mkdirSync(OUT, { recursive: true });
  const tools = catalogus();
  await Promise.all(tools.filter(t => BRONNEN[t.key]).map(async t => {
    const f = `data/tool-docs/${t.slug}.json`;
    if (!OFFLINE) try { t.d = await lees(t.key, t); fs.writeFileSync(path.join(ROOT, f), JSON.stringify(t.d, null, 1) + '\n'); } catch (e) { console.warn(`  ! ${t.naam}: ${e.message}; vorige versie blijft staan`); }
    if (!t.d) t.d = leesJson(f);
  }));
  for (const t of tools.filter(t => t.d)) { fs.mkdirSync(path.join(OUT, t.slug), { recursive: true }); fs.writeFileSync(path.join(OUT, t.slug, 'index.html'), toolPagina(t, t.d)); console.log(`  ${t.naam.padEnd(28)} ${String(t.versie).padEnd(14)} ${String(t.d.rest.length).padStart(4)} endpoints ${String(t.d.tools.length).padStart(4)} tools, zonder uitleg ${t.d.rest.concat(t.d.tools).filter(x => !x.o).length}`); }
  fs.writeFileSync(path.join(OUT, 'index.html'), overzicht(tools));
  // Vaste adressen in de sitemap.
  const sm = path.join(ROOT, 'sitemap.xml'); let s = fs.readFileSync(sm, 'utf8');
  for (const u of ['/documentatie/', ...tools.filter(t => t.d).map(t => `/documentatie/${t.slug}/`)]) if (!s.includes(`<loc>https://open-aec.com${u}</loc>`)) s = s.replace('</urlset>', `  <url><loc>https://open-aec.com${u}</loc></url>\n</urlset>`);
  fs.writeFileSync(sm, s);
  console.log(`✓ documentatie: ${tools.length} tools, ${tools.filter(t => t.d).length} met API`);
})().catch(e => { console.error(e); process.exit(1); });
