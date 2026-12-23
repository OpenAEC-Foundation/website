/**
 * build-tutorial-app.js: bouwt de echte schermen van een app voor de tutorials.
 *
 *   node scripts/build-tutorial-app.js [id] [--force]
 *
 * Haalt de broncode van de laatste release op, bouwt alleen de schermen (vite) en zet daar de nagebootste
 * achterkant (content/tutorials/<id>.mock.js) voor. Uitkomst: tutorial-apps/<id>/ en data/tutorials/<id>.json.
 * Is de release dezelfde als de vorige keer, dan gebeurt er niets. Daarna: scripts/check-tutorials.cjs.
 * Voert code uit de app-repository uit (npm, vite): draai dit in een workflow zonder schrijfrechten of sleutels.
 */
'use strict';
const fs = require('fs'), os = require('os'), path = require('path'), crypto = require('crypto');
const { execFileSync, execSync } = require('child_process');
const ROOT = path.resolve(__dirname, '..'), DEFS = path.join(ROOT, 'content/tutorials');
const args = process.argv.slice(2), FORCE = args.includes('--force'), only = args.find((a) => !a.startsWith('--'));
const ids = fs.readdirSync(DEFS).filter((f) => /^[\w-]+\.js$/.test(f)).map((f) => f.slice(0, -3)).filter((i) => !only || i === only);

async function get(url) {
  const h = { 'User-Agent': 'website-build', ...(process.env.GITHUB_TOKEN ? { Authorization: `Bearer ${process.env.GITHUB_TOKEN}` } : {}) };
  const r = await fetch(url, { headers: h });
  if (!r.ok) throw new Error(`${r.status} bij ${url}`);
  return r;
}

(async () => {
  if (!ids.length) throw new Error(`Geen tutorial ${only || ''}`);
  for (const id of ids) {
    const def = require(path.join(DEFS, `${id}.js`)), mockFile = path.join(DEFS, `${id}.mock.js`);
    const data = path.join(ROOT, 'data/tutorials', `${id}.json`), out = path.join(ROOT, 'tutorial-apps', id);
    const rel = await (await get(`https://api.github.com/repos/${def.repo}/releases/latest`)).json();
    const mock = fs.readFileSync(mockFile, 'utf8').replace(/\r\n/g, '\n'), mockHash = crypto.createHash('sha256').update(mock).digest('hex').slice(0, 10);
    const old = fs.existsSync(data) ? JSON.parse(fs.readFileSync(data, 'utf8')) : {};
    if (!FORCE && old.tag === rel.tag_name && old.mock === mockHash && fs.existsSync(out)) { console.log(`${id}: al op ${rel.tag_name}`); continue; }
    if (!/^[\w.-]+$/.test(rel.tag_name)) throw new Error(`Vreemde tag: ${rel.tag_name}`);

    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'tutorial-')), src = path.join(tmp, 'src');
    fs.mkdirSync(src);
    fs.writeFileSync(path.join(tmp, 'src.tgz'), Buffer.from(await (await get(`https://api.github.com/repos/${def.repo}/tarball/${rel.tag_name}`)).arrayBuffer()));
    execFileSync('tar', ['-xzf', 'src.tgz', '-C', 'src', '--strip-components=1'], { cwd: tmp });
    for (const c of def.bouw.controleer || []) {
      const t = fs.existsSync(path.join(src, c.bestand)) ? fs.readFileSync(path.join(src, c.bestand), 'utf8') : '';
      for (const b of c.bevat) if (!t.includes(b)) throw new Error(`${id}: ${b} staat niet meer in ${c.bestand}. Pas de tutorial aan.`);
    }
    const env = { ...process.env }; delete env.GITHUB_TOKEN;
    execSync('npm ci --ignore-scripts --no-audit --no-fund', { cwd: src, env, stdio: ['ignore', 'ignore', 'inherit'] });
    execSync(`npx vite build --base /tutorial-apps/${id}/ --outDir dist-tutorial`, { cwd: src, env, stdio: ['ignore', 'ignore', 'inherit'] });

    const dist = path.join(src, 'dist-tutorial');
    for (const w of def.bouw.weglaten || []) fs.rmSync(path.join(dist, w), { recursive: true, force: true });
    const versie = rel.tag_name.replace(/^v/, '');
    for (const p of def.bouw.paginas) {
      const f = path.join(dist, p), h = fs.readFileSync(f, 'utf8');
      if (!h.includes('<script type="module"')) throw new Error(`${p}: geen module-script`);
      fs.writeFileSync(f, h.replace('<script type="module"', () => `<meta name="robots" content="noindex">
    <script>window.__tutorialVersie=${JSON.stringify(versie)};window.__tutorialSnel=parent!==window&&parent.__tutorialSnel</script>
    <script src="/tutorial-apps/${id}/mock.${mockHash}.js"></script>
    <script type="module"`));
    }
    fs.writeFileSync(path.join(dist, `mock.${mockHash}.js`), mock);
    fs.rmSync(out, { recursive: true, force: true });
    fs.cpSync(dist, out, { recursive: true });
    const win = rel.assets.find((a) => /_x64-setup\.exe$/.test(a.name));
    if (!win) throw new Error(`${id}: geen Windows-installatie in ${rel.tag_name}`);
    fs.mkdirSync(path.dirname(data), { recursive: true });
    fs.writeFileSync(data, `${JSON.stringify({ tag: rel.tag_name, versie, datum: rel.published_at.slice(0, 10), download: win.browser_download_url, mock: mockHash }, null, 2)}\n`);
    fs.rmSync(tmp, { recursive: true, force: true });
    console.log(`${id}: schermen gebouwd uit ${rel.tag_name}`);
  }
})().catch((e) => { console.error(e.message); process.exit(1); });
