#!/usr/bin/env node
// scripts/update-website.js
// One-command full website refresh.
// Runs all GitHub-data generators in the exact same order as
// the daily GitHub Action (.github/workflows/update-stats.yml).
//
// Usage:
//   node scripts/update-website.js              # run all steps
//   node scripts/update-website.js --no-commit  # skip git commit/push
//
// Required env: GITHUB_TOKEN (personal access token with public_repo scope)

const { execSync } = require('child_process');
const path = require('path');

const ROOT = path.join(__dirname, '..');

const STEPS = [
  { name: 'Generate statistics (stars, commits, contributors, releases)', cmd: 'node scripts/generate-stats.js' },
  { name: 'Generate release notes',                                       cmd: 'node scripts/generate-release-notes.js' },
  // Vertalingen van release-regels per repo en taal, voor de widget in de browser.
  { name: 'Release note translations per repo',                           cmd: 'node scripts/build-release-notes-i18n.js' },
  // Redactionele hoogtepunten per release, opgehaald bij het product zelf
  // (release-highlights.json). Voedt de releasetijdlijn op de productpagina.
  // Faalt nooit hard: bij netwerkproblemen blijft de vorige file staan.
  { name: 'Generate release highlights (product timeline copy)',          cmd: 'node scripts/generate-release-highlights.js' },
  { name: 'Refresh other open source AEC projects (/aec-open-source/)', cmd: 'node scripts/generate-aec-landscape.js' },
  { name: 'Generate downloads stats (+ daily snapshot)',                  cmd: 'node scripts/generate-downloads.js' },
  { name: 'Compute download trends (weekly deltas)',                      cmd: 'node scripts/compute-download-trends.js' },
  { name: 'Update homepage tool stats (static HTML injection)',           cmd: 'node scripts/build-homepage-stats.js' },
  // Na stats, release-notes en downloads: sorteert de kaarten in de sectie
  // #ecosysteem op volwassenheid en activiteit. Draait vóór build-i18n-pages,
  // zodat de taalversies de nieuwe volgorde overnemen; het script schrijft ze
  // ook zelf, zodat het los van de pijplijn gedraaid kan worden.
  { name: 'Order the #ecosysteem cards by maturity and activity',        cmd: 'node scripts/build-ecosystem-order.js' },
  // Na generate-release-notes: leest data/release-notes/*.json en schrijft de
  // changelog van de nieuwste versie als statische HTML in de productpagina's,
  // plus softwareVersion in de JSON-LD. Zonder deze stap is die tekst alleen
  // via JavaScript zichtbaar en dus niet voor crawlers.
  { name: 'Fetch Open Infra Studio versions per Open CAD Studio version',    cmd: 'node scripts/generate-infra-compat.js' },
  { name: 'Write the Open Infra Studio version table and versions',          cmd: 'node scripts/build-infra-versions.js' },
  { name: 'Render latest changelog + softwareVersion into product pages',  cmd: 'node scripts/build-release-notes-static.js' },
  { name: 'Build /api/tools.json machine-readable catalog',               cmd: 'node scripts/build-tools-api.js' },
  { name: 'Build markdown mirrors for AI assistants',                     cmd: 'node scripts/build-markdown-mirrors.js' },
  // Na tools-api: vult de losse getallen in lopende tekst (downloadaantallen,
  // versienummers, aantal tools) die eerder met de hand werden ingetypt en
  // daardoor achterliepen op de rest van de site.
  { name: 'Fill in-text figures (downloads, versions, tool count)',       cmd: 'node scripts/build-figures.js' },
  { name: 'Build /documentatie/ from the API descriptions on GitHub',    cmd: 'node scripts/generate-tool-docs.js' },
  { name: 'Log new library, book and Academy items',                      cmd: 'node scripts/update-collection-log.js' },
  { name: 'Count the public commits per week',                            cmd: 'node scripts/generate-commit-weeks.js' },
  { name: 'Group the news per week for the homepage slider',              cmd: 'node scripts/build-news-weeks.js' },
  // Vindbaarheid. Deze drie moeten ná alle inhoudelijke stappen draaien:
  // ze bakken de uitkomst daarvan in de HTML en in llms.txt.
  { name: 'Rebuild AI skills from the wiki',                              cmd: 'node scripts/build-ai-skills.js' },
  { name: 'Refresh the generated key facts in llms.txt',                  cmd: 'node scripts/build-llms-txt.js' },
  { name: 'Write the shared nav statically into every page',              cmd: 'node scripts/build-nav-static.js' },
  { name: 'Generate /en/, /fr/, /tr/, /es/, /de/ pages + hreflang + sitemap entries',  cmd: 'node scripts/build-i18n-pages.js' },
  // Nogmaals, nu de taalversies bestaan: build-i18n-pages kopieert de
  // Nederlandse pagina en vertaalt alleen data-i18n-elementen, dus het
  // gegenereerde release-blok zou anders in elke taal Nederlands blijven.
  // Het script leest <meta name="i18n-static"> en schrijft per pagina in de
  // eigen taal; een tweede run is idempotent.
  { name: 'Re-render the release block per language version',            cmd: 'node scripts/build-release-notes-static.js' },
  // Als laatste: zet WebSite, BreadcrumbList en dateModified op elke pagina,
  // inclusief de zojuist gegenereerde taalversies, met hun eigen URL en taal.
  // Na de taalpagina's: die worden steeds opnieuw uit de Nederlandse pagina gemaakt.
  { name: 'Weekly changelog of OpenAEC Origin',                         cmd: 'node scripts/build-origin-changelog.js' },
  { name: 'Extension cards on /extensions/',                            cmd: 'node scripts/build-extensions.js' },
  { name: 'Inject WebSite + BreadcrumbList + dateModified schema',        cmd: 'node scripts/build-schema.js' },
  // Als laatste: pas nu staat de inhoud van elke pagina vast.
  { name: 'Set lastmod in sitemap.xml',                                   cmd: 'node scripts/build-sitemap-lastmod.js' },
];

const args = process.argv.slice(2);
const noCommit = args.includes('--no-commit');

function run(cmd, label) {
  console.log(`\n→ ${label}`);
  console.log(`  $ ${cmd}`);
  try {
    execSync(cmd, { cwd: ROOT, stdio: 'inherit', env: process.env });
  } catch (err) {
    console.error(`\n❌ FAILED: ${label}`);
    process.exit(1);
  }
}

console.log('=== OpenAEC website full refresh ===');
console.log(`Root: ${ROOT}`);
if (!process.env.GITHUB_TOKEN) {
  console.warn('⚠  GITHUB_TOKEN not set — API calls will be heavily rate-limited or fail.');
}

const t0 = Date.now();
for (const step of STEPS) {
  run(step.cmd, step.name);
}
const seconds = ((Date.now() - t0) / 1000).toFixed(1);
console.log(`\n✅ All steps completed in ${seconds}s`);

if (noCommit) {
  console.log('\n(skipped commit — --no-commit)');
  process.exit(0);
}

// Stage & commit changes (if any)
const today = new Date().toISOString().slice(0, 10);
try {
  execSync('git add data/ index.html api/ md/ sitemap.xml 2>nul || git add data/ index.html api/ md/ sitemap.xml', { cwd: ROOT, stdio: 'inherit', shell: true });
  const diff = execSync('git diff --staged --name-only', { cwd: ROOT, encoding: 'utf8' });
  if (!diff.trim()) {
    console.log('\nNo data changes — nothing to commit.');
    process.exit(0);
  }
  console.log('\nStaged files:\n' + diff);
  execSync(`git commit -m "chore: update statistics ${today}"`, { cwd: ROOT, stdio: 'inherit' });
  console.log('\n✅ Committed. Run `git push` when ready.');
} catch (err) {
  console.error('\n⚠  Commit step failed (you may need to commit manually):', err.message);
}
