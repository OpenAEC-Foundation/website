// scripts/check-release-notes-generator.js
// Regression checks for the GitHub release-note generator.
//
// Run with: node scripts/check-release-notes-generator.js
const assert = require('node:assert/strict');
const { fetchChangelog, fetchReleaseNotes, parseChanges } = require('./generate-release-notes.js');

const requestedPaths = [];
const fetchFixture = async (url) => {
  requestedPaths.push(url);
  if (url.endsWith('/RELEASE_NOTES.md')) {
    return { ok: true, text: async () => '# Release notes' };
  }
  return { ok: false };
};

const changes = [...parseChanges('### Added\r\n\r\n- First change\r\n- Second change\r\n')];

assert.deepEqual(
  changes,
  ['First change', 'Second change'],
  'release bullets met CRLF-regeleinden worden niet herkend',
);

const wrappedChanges = [...parseChanges([
  '### Added',
  '',
  '- Minimize pile-plan costs within configurable tip-level, size and configuration',
  '  limits, or minimize differences between neighboring units within a cost budget.',
  '  The default additional-cost budget is 5%; configuration limits default to unlimited.',
  '- Refresh application dependencies.',
].join('\n'))];

assert.deepEqual(
  wrappedChanges,
  [
    'Minimize pile-plan costs within configurable tip-level, size and configuration limits, or minimize differences between neighboring units within a cost budget. The default additional-cost budget is 5%; configuration limits default to unlimited.',
    'Refresh application dependencies.',
  ],
  'doorlopende regels van release bullets worden niet samengevoegd',
);

(async () => {
  const changelog = await fetchChangelog('pile-plan-studio', fetchFixture);
  assert.equal(changelog, '# Release notes', 'RELEASE_NOTES.md wordt niet als changelogbron gebruikt');
  assert.ok(
    requestedPaths.some((url) => url.endsWith('/RELEASE_NOTES.md')),
    'RELEASE_NOTES.md wordt niet opgevraagd',
  );

  const notesFixture = async (url) => (url.endsWith('/docs/release-notes/v2026.1.1.md')
    ? { ok: true, text: async () => '# Notes\n\n- A drawing as PDF\n  ([how](../headless.md), [site](https://open-aec.com)).\n' }
    : { ok: false });
  assert.deepEqual(
    [...parseChanges(await fetchReleaseNotes('open-3d-viewer', 'v2026.1.1', notesFixture))],
    ['A drawing as PDF (how, [site](https://open-aec.com)).'],
    'notities uit het bestand per release worden niet gelezen',
  );
  assert.equal(await fetchReleaseNotes('open-3d-viewer', 'v2026.1.2', notesFixture), null);
  assert.equal(await fetchReleaseNotes('open-pdf-studio', 'v2026.1.1', notesFixture), null);

  console.log('Release-notes generator: OK');
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
