'use strict';
// Shared by build-release-notes-i18n.js and build-release-notes-static.js.
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const LANGS = ['en', 'fr', 'tr', 'es', 'de'];

// Same key as build-news-weeks.js: the text without version numbers.
const norm = (s) => String(s).toLowerCase().replace(/v?\d+(\.\d+)+/g, '').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
const storeId = (repo, line) => crypto.createHash('sha1').update(repo + '|' + norm(line)).digest('hex').slice(0, 10);

// Key for the browser: FNV-1a over the exact trimmed line, plus its length.
// Keep in step with lineKey() in shared/release-notes.js.
function lineKey(line) {
  const s = String(line).trim();
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); }
  return (h >>> 0).toString(36) + '-' + s.length.toString(36);
}

function loadStore(root, lang) {
  const f = path.join(root, 'data', 'release-notes-i18n', lang + '.json');
  return fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : {};
}

module.exports = { LANGS, storeId, lineKey, loadStore };
