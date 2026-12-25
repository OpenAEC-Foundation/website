#!/usr/bin/env node
// Vat het nieuws per week samen voor de schuifbalk op de homepage: data/news-weeks.json.
// Leest data/news.json (releases, nieuwe repo's), data/manual-news.json (redactie) en de
// kaarten in index.html (naam, pictogram, schermafbeelding). Draai het na die stappen.
// De verbeteringen komen uit data/release-notes/<repo>.json. Veel tools herhalen in elke release hun
// hele lijst; daarom telt een regel alleen mee in de release waarin hij voor het eerst staat. Hier
// staan alleen verwijzingen (tag en regelnummers).
// De tekst staat per week en per taal in data/week-notes/<week>.<taal>.json. De vertalingen komen uit
// data/release-notes-i18n/<taal>.json, met een sleutel per regel (bron + tekst zonder versienummers).
// Een week krijgt alleen teksten als hij in alle talen (vrijwel) helemaal vertaald is.
// data/collection-log.json levert wat er in de Library, Knowledge Base en Academy bijkwam,
// data/commit-weeks.json het aantal wijzigingen in de openbare broncode.
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const ROOT = path.join(__dirname, '..'), lees = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
const AANTAL = 10, TALEN = ['en', 'fr', 'tr', 'es', 'de'];
const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const tools = {};
for (const [a] of html.matchAll(/<article class="tool-card[\s\S]*?<\/article>/g)) {
  const g = re => (a.match(re) || [])[1] || '';
  const repo = g(/data-repo="([^"]*)"/).toLowerCase(), key = g(/tools\.items\.(\w+)\.title/);
  const naam = g(/\.title">([^<]+)</) || (html.match(new RegExp(`\\b${key}: \\{[^}]*?title: "([^"]+)"`)) || [])[1];
  if (repo && !tools[repo]) tools[repo] = { naam: (naam || repo).trim(), icoon: g(/tool-icon" src="([^"]*)"/), beeld: g(/tool-thumb" src="([^"]*)"/), pagina: g(/href="(\/[^"]*)" class="tool-link"/) };
}
// Repo's zonder eigen kaart op de homepage.
const S = '/shared/assets/screenshots/';
tools['openaec-installer'] = { naam: 'OpenAEC Installer', icoon: '', beeld: S + 'openaec-installer-status.jpg', pagina: '/openaec-installer/' };
tools['ifcx-schema'] = { naam: 'IFCX', icoon: '/shared/assets/app-icons/ifcx.svg', beeld: S + 'ifcx-explorer.png', pagina: '/ifcx/' };
// Dezelfde tool onder twee namen: de oude reponaam telt.
const ALIAS = { 'open-bim-suite': 'open-3d-viewer' };
function week(d) { // ISO-week, met de maandag
  const t = new Date(d + 'T00:00:00Z'), ma = new Date(t); ma.setUTCDate(t.getUTCDate() - (t.getUTCDay() + 6) % 7);
  const don = new Date(ma); don.setUTCDate(ma.getUTCDate() + 3);
  const nr = 1 + Math.floor((don - Date.UTC(don.getUTCFullYear(), 0, 1)) / 6048e5), zo = new Date(ma); zo.setUTCDate(ma.getUTCDate() + 6);
  return { id: `${don.getUTCFullYear()}-${String(nr).padStart(2, '0')}`, nr, van: ma.toISOString().slice(0, 10), tot: zo.toISOString().slice(0, 10) };
}
const weken = new Map();
const pak = d => { const w = week(d); if (!weken.has(w.id)) weken.set(w.id, { ...w, berichten: [], releases: {}, nieuw: [] }); return weken.get(w.id); };
for (const m of lees('data/manual-news.json')) pak(m.date).berichten.push(m);
for (const n of lees('data/news.json')) {
  n.repo = ALIAS[n.repo.toLowerCase()] || n.repo;
  if (/nightly/i.test(n.title)) continue;
  const w = pak(n.date), t = tools[n.repo.toLowerCase()];
  if (n.type === 'new_repo') { w.nieuw.push({ naam: n.repo, url: n.url }); continue; }
  const v = (n.title.match(/v?\d+\.\d+[\w.-]*/g) || []).pop() || '';
  const r = w.releases[n.repo] = w.releases[n.repo] || { naam: t ? t.naam : n.repo, icoon: t ? t.icoon : '', beeld: t ? t.beeld : '', url: t && t.pagina || n.url, versie: v, aantal: 0 };
  r.aantal += n.count || 1;
}
// Regels die over de levering gaan en niet over de tool zelf.
const GEEN = /^(\W*(signed with|requires|vereist|checksums?|sha-?256|full changelog|volledige changelog|download)\b|`?ghcr\.io)/i;
const sleutel = s => s.toLowerCase().replace(/v?\d+(\.\d+)+/g, '').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
for (const f of fs.readdirSync(path.join(ROOT, 'data/release-notes')).sort()) {
  const d = lees('data/release-notes/' + f);
  if (!d.groups) continue;
  const t = tools[d.repo.toLowerCase()], gezien = new Set();
  const lijst = d.groups.flatMap(g => g.releases).filter(r => r.date).sort((a, b) => a.date.localeCompare(b.date) || a.tag.localeCompare(b.tag, undefined, { numeric: true }));
  const perWeek = new Map();
  lijst.forEach((r, i) => {
    const nieuw = [];
    r.changes.forEach((c, k) => { const s = sleutel(c); if (!s || gezien.has(s)) return; gezien.add(s); if (!GEEN.test(c)) nieuw.push(k); });
    const w = pak(r.date);
    if (!perWeek.has(w)) perWeek.set(w, { aantal: 0, noten: [], versie: '' });
    const p = perWeek.get(w); p.aantal++; p.versie = r.tag.replace(/^v(?=\d)/, '');
    // De eerste release beschrijft de hele tool; dat zijn geen verbeteringen van die week.
    if (nieuw.length && i > 0) p.noten.unshift([r.tag, nieuw]);
  });
  for (const [w, p] of perWeek) {
    const naam = Object.keys(w.releases).find(n => n.toLowerCase() === d.repo.toLowerCase()) || d.repo;
    const r = w.releases[naam] = w.releases[naam] || { naam: t ? t.naam : d.repo, icoon: t ? t.icoon : '', beeld: t ? t.beeld : '', url: t && t.pagina || `https://github.com/${d.owner || 'OpenAEC-Foundation'}/${d.repo}/releases`, versie: p.versie, aantal: p.aantal };
    r.verbeteringen = p.noten.reduce((n, x) => n + x[1].length, 0);
    if (p.noten.length) { r.bron = f.slice(0, -5); r.noten = p.noten; }
  }
}
const logboek = lees('data/collection-log.json'), commits = lees('data/commit-weeks.json');
const gebruikt = new Set();
const uit = [...weken.values()].sort((a, b) => b.id.localeCompare(a.id)).slice(0, AANTAL).map(w => {
  const releases = Object.values(w.releases).sort((a, b) => (b.verbeteringen || 0) - (a.verbeteringen || 0) || !!b.icoon - !!a.icoon || b.aantal - a.aantal);
  const vooral = w.berichten.find(b => b.image) || w.berichten[0];
  // Geen redactioneel beeld: de tool met de meeste releases, maar niet twee weken achter elkaar dezelfde.
  const vrij = releases.filter(r => r.beeld);
  const beeld = vooral && vooral.image || (vrij.find(r => !gebruikt.has(r.beeld)) || vrij[0] || {}).beeld || '';
  gebruikt.add(beeld);
  const berichten = w.berichten.map(b => { const o = { titel: b.title, tekst: b.description, url: b.url, beeld: b.image || '' }; for (const l of TALEN) { if (b['title_' + l]) o['titel_' + l] = b['title_' + l]; if (b['description_' + l]) o['tekst_' + l] = b['description_' + l]; } return o; });
  const collectie = {};
  for (const [soort, dagen] of Object.entries(logboek)) for (const [dag, groepen] of Object.entries(dagen)) if (dag >= w.van && dag <= w.tot)
    for (const [g, ids] of Object.entries(groepen)) { const c = collectie[soort] = collectie[soort] || { aantal: 0, groepen: {} }; c.aantal += ids.length; if (g) c.groepen[g] = (c.groepen[g] || 0) + ids.length; }
  const verbeteringen = releases.reduce((n, r) => n + (r.verbeteringen || 0), 0);
  return { id: w.id, nr: w.nr, van: w.van, tot: w.tot, totaal: verbeteringen + Object.values(collectie).reduce((n, c) => n + c.aantal, 0), verbeteringen, wijzigingen: commits[w.van] || 0, collectie, beeld, berichten, releases, nieuw: w.nieuw };
});
// Teksten per week en per taal
const MAP = path.join(ROOT, 'data', 'week-notes'), vertaald = {};
for (const l of ['nl', ...TALEN]) { const f = path.join(ROOT, 'data', 'release-notes-i18n', l + '.json'); vertaald[l] = fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : {}; }
fs.rmSync(MAP, { recursive: true, force: true }); fs.mkdirSync(MAP, { recursive: true });
const open = {};
for (const w of uit) {
  const regels = [];
  for (const r of w.releases) if (r.noten) {
    const op = Object.fromEntries(lees(`data/release-notes/${r.bron}.json`).groups.flatMap(g => g.releases).map(q => [q.tag, q.changes]));
    for (const [tag, ks] of r.noten) for (const k of ks) { const s = op[tag][k]; regels.push({ bron: r.bron, naam: r.naam, tag, s, id: crypto.createHash('sha1').update(r.bron + '|' + sleutel(s)).digest('hex').slice(0, 10) }); }
  }
  const mist = l => regels.filter(x => !vertaald[l][x.id]);
  w.notities = regels.length > 0 && Object.keys(vertaald).every(l => mist(l).length <= regels.length * 0.1);
  // Ook als de nieuwste week nog niet volledig is, laat --open zien wat er ontbreekt.
  if (w.notities || w === uit[0]) for (const l of Object.keys(vertaald)) for (const x of mist(l)) (open[l] = open[l] || {})[x.id] = `${x.naam}: ${x.s}`;
  if (!w.notities) continue;
  for (const l of Object.keys(vertaald)) {
    const o = {};
    for (const x of regels) { const v = o[x.bron] = o[x.bron] || []; let b = v[v.length - 1]; if (!b || b[0] !== x.tag) v.push(b = [x.tag, []]); b[1].push(vertaald[l][x.id] || x.s); }
    fs.writeFileSync(path.join(MAP, `${w.id}.${l}.json`), JSON.stringify(o) + '\n');
  }
}
for (const w of uit) for (const r of w.releases) delete r.noten;
if (process.argv.includes('--open')) console.log(JSON.stringify(open, null, 1));
else for (const [l, o] of Object.entries(open)) console.log(`  nog te vertalen (${l}): ${Object.keys(o).length}`);
fs.writeFileSync(path.join(ROOT, 'data', 'news-weeks.json'), JSON.stringify(uit, null, 1).replace(/\[[\s\d,]+\]/g, m => m.replace(/\s+/g, '')) + '\n');
console.log(`✓ news-weeks.json: ${uit.length} weken`);
