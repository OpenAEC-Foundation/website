// De versietabel op de productpagina van Open Infra Studio moet overeenkomen met de releases.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { hostFromManifest } = require('./generate-infra-compat.js');
const { groupRows, renderRows, updatePage, START, END, PAGES } = require('./build-infra-versions.js');

const root = path.join(__dirname, '..');
const data = JSON.parse(fs.readFileSync(path.join(root, 'data', 'infra-compat.json'), 'utf8'));

test('Open CAD Studio volgt de API-revisie, ook bij een geannoteerde tag', () => {
  const refs = [
    'b6fbac39ffc74398ba5d283ce2bc1dc07a8fd8f0\trefs/tags/v2026.42^{}',
    '3b627a174a7688e17dab9d9b26955133941201b0\trefs/tags/v2026.48',
    'fe7adfcef1475a785961500cdce7965ce2fb0a2a\trefs/tags/v2026.48^{}',
  ].join('\n');
  const dep = 'ocs_plugin_api = { rev = "fe7adfcef1475a785961500cdce7965ce2fb0a2a" }';
  assert.equal(hostFromManifest(dep, refs), 'v2026.48');
  const tagRev = '3b627a174a7688e17dab9d9b26955133941201b0';
  assert.equal(hostFromManifest(`ocs_plugin_api = { rev = "${tagRev}" }`, refs), 'v2026.48');
  assert.equal(hostFromManifest(dep.replace('ocs_plugin_api', 'other'), refs), null);
  assert.equal(hostFromManifest(dep, ''), null);
});

test('de tabel volgt de gebouwde plugins bij hergebruikte of doorlopende releasenotities', () => {
  for (const [tag, ocs, api] of [
    ['v2026.46.1', 'v2026.45', 16],
    ['v2026.48.0', 'v2026.47', 28],
    ['v2026.49.0', 'v2026.48', 33],
  ]) {
    const row = data.releases.find(r => r.tag === tag);
    assert.deepEqual([row.ocs, row.api], [ocs, api], tag);
  }
});

test('opeenvolgende releases voor dezelfde versie worden één regel, nieuwste bovenaan', () => {
  const rows = groupRows({ releases: [
    { tag: 'v1', ocs: 'v2026.42', api: 10 },
    { tag: 'v2', ocs: 'v2026.42', api: 10 },
    { tag: 'v3', ocs: 'v2026.43', api: 13 },
  ] });
  assert.deepEqual(rows, [
    { ocs: 'v2026.43', api: 13, from: 'v3', to: 'v3' },
    { ocs: 'v2026.42', api: 10, from: 'v1', to: 'v2' },
  ]);
});

for (const [lang, rel] of Object.entries(PAGES)) {
  test(`${lang}: de pagina toont de actuele versietabel en de nieuwste release`, () => {
    const html = fs.readFileSync(path.join(root, rel), 'utf8').replace(/\r\n/g, '\n');
    const a = html.indexOf(START), b = html.indexOf(END);
    assert.ok(a > 0 && b > a, 'markeringen van de versietabel ontbreken');
    assert.equal(html.slice(a + START.length, b).trim(), renderRows(data, lang).trim());
    const installLink = version => `href="https://github.com/${data.ocsRepo}/releases/tag/${version}"`;
    assert.ok(html.slice(0, a).includes(installLink(data.latest.ocs)), 'installatiestap verwijst naar de bijpassende CAD-versie');
    const next = { ...data, latest: { ...data.latest, ocs: 'v2099.12' } };
    assert.ok(updatePage(html, next, lang).split(START)[0].includes(installLink(next.latest.ocs)), 'CAD-link na een nieuwe release');
    assert.ok(html.includes(`/releases/download/${data.latest.tag}/`), 'downloadlinks wijzen niet naar de nieuwste release');
    assert.ok(html.includes(`Open CAD Studio ${data.latest.ocs} (plugin API ${data.latest.api})`), 'softwareRequirements klopt niet');
  });
}
