#!/usr/bin/env node
// Houdt bij op welke dag iets voor het eerst in de Library, de Knowledge Base of de Academy staat:
// data/collection-log.json. build-news-weeks.js telt daarmee wat er per week is bijgekomen.
// Een component telt één keer, hoeveel maten hij ook heeft. Wat al in het logboek staat, houdt zijn dag.
// --seed bouwt het logboek opnieuw op uit de git-historie (eenmalig; heeft de volledige historie nodig).
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const ROOT = path.join(__dirname, '..'), UIT = path.join(ROOT, 'data', 'collection-log.json');
const git = (...a) => execFileSync('git', a, { cwd: ROOT, maxBuffer: 1e9 }).toString();
const PAD = {
  boeken: /^data\/leesboeken\/([^/]+)\.json$/,
  lessen: /^academy\/(?:consultant|implementatie-supercloud|functieprofielen\/domeinen\/[^/]+)\/((?!examen|eindexamen|eindtoets)[^/]+)\/index\.html$/,
  skills: /^academy\/ai-skills\/([^/]+)\/index\.html$/,
  artikelen: /^content\/wiki\/(.+)\.nl\.md$/,
};
function inhoud(paden, lees) {
  const uit = { componenten: {}, details: {}, formules: {}, boeken: {}, lessen: {}, skills: {}, artikelen: {} };
  for (const p of paden) for (const [s, re] of Object.entries(PAD)) { const m = p.match(re); if (m) uit[s][m[1]] = ''; }
  if (paden.has('library/api/v1/nl/index.json')) {
    const n = JSON.parse(lees('library/api/v1/nl/index.json'));
    for (const f of n.families || []) uit.componenten[f.id] = f.category || '';
    for (const d of n.details || []) uit.details[d.id] = d.subject || '';
  }
  if (paden.has('data/formules.json')) for (const f of JSON.parse(lees('data/formules.json'))) uit.formules[f[0] + '/' + f[1]] = f[0];
  return uit;
}
const log = process.argv.includes('--seed') || !fs.existsSync(UIT) ? {} : JSON.parse(fs.readFileSync(UIT, 'utf8'));
let nieuw = 0;
function schrijf(dag, stand) {
  for (const [s, items] of Object.entries(stand)) {
    log[s] = log[s] || {};
    const bekend = new Set(Object.values(log[s]).flatMap(g => Object.values(g).flat()));
    for (const [id, groep] of Object.entries(items)) if (!bekend.has(id)) { ((log[s][dag] = log[s][dag] || {})[groep] = log[s][dag][groep] || []).push(id); nieuw++; }
  }
}
if (process.argv.includes('--seed')) {
  const dagen = new Map();
  for (const r of git('log', 'HEAD', '--reverse', '--first-parent', '--date=format-local:%Y-%m-%d', '--format=%H %cd').trim().split('\n')) { const [h, d] = r.split(' '); dagen.set(d, h); }
  for (const [d, h] of dagen) schrijf(d, inhoud(new Set(git('ls-tree', '-r', '--name-only', h, 'library/api/v1/nl', 'data', 'academy', 'content').trim().split('\n')), p => git('show', `${h}:${p}`)));
} else {
  const paden = new Set(git('ls-files', '--cached', '--others', '--exclude-standard', 'library/api/v1/nl', 'data', 'academy', 'content').trim().split('\n').filter(p => fs.existsSync(path.join(ROOT, p))));
  schrijf(new Date().toISOString().slice(0, 10), inhoud(paden, p => fs.readFileSync(path.join(ROOT, p), 'utf8')));
}
fs.writeFileSync(UIT, JSON.stringify(log, null, 1).replace(/\[\s+((?:"[^"]*",?\s*)+)\]/g, (m, b) => '[' + b.trim().replace(/\s*\n\s*/g, ' ') + ']') + '\n');
console.log(`✓ collection-log.json: ${nieuw} nieuw`);
