// Direct downloads: download buttons point at the installer file itself, never
// at a GitHub release page.
//
//   <a href="<direct installer URL>" data-gh-download="owner/repo">            -> installer for the visitor's OS
//   <a href="<direct installer URL>" data-gh-download="owner/repo" data-platform="windows">  -> always that format
//   <a ... data-gh-download="owner/repo" data-gh-prefix="app_">  -> only the files whose name starts so,
//                                                                    for a release that holds several apps
//   <a ... data-gh-prefix="new_ old_">  -> an app whose files had another name in earlier releases; the
//                                          first name with a file for the platform gives it
//
// The href in the HTML is a working direct link (the Windows installer of a
// known release), so the button works without JavaScript or when the GitHub
// API is rate limited. This script only swaps in the newest release and, for
// buttons without data-platform, the file that matches the visitor's OS.
(function () {
  'use strict';

  const formats = {
    windows: /(_x64-setup|-windows-setup)\.exe$/i,
    'windows-msi': /\.msi$/i,
    'windows-zip': /(-windows|_windows-x64)\.zip$/i,
    macos: /\.dmg$/i,
    'macos-tar': /(-macos|_macos-universal)\.tar\.gz$/i,
    'linux-appimage': /\.appimage$/i,
    'linux-deb': /_amd64\.deb$/i,
    'linux-rpm': /\.rpm$/i,
    'linux-tar': /(-linux|_linux-amd64)\.tar\.gz$/i,
    android: /\.apk$/i,
  };

  // Linux packages for 64-bit ARM have keys of their own. A file with such a
  // name is offered under its ARM key only, so a button for x86-64 never ends
  // up on an ARM file, nor the other way round, whatever the order in which
  // the API lists the files. No preference list holds these keys: a button
  // gets an ARM file only when its data-platform asks for one.
  const armFormats = {
    'linux-arm64-appimage': /[_.-](arm64|aarch64)\.appimage$/i,
    'linux-arm64-deb': /[_.-](arm64|aarch64)\.deb$/i,
    'linux-arm64-tar': /[_-]linux-(arm64|aarch64)\.tar\.gz$/i,
  };

  // A plugin for Open CAD Studio ships as one native library per platform plus
  // a manifest, not as an installer. Like the ARM keys, these are in no
  // preference list: a button gets such a file only when its data-platform
  // asks for it, so an ordinary download button never lands on a plugin.
  // The Civiel plugin of Open Infra Studio comes in the same release as one
  // zip per platform, holding its library and its own manifest.
  const pluginFormats = {
    'plugin-windows': /-windows-x86_64\.dll$/i,
    'plugin-linux': /-linux-x86_64\.so$/i,
    'plugin-macos': /-macos-aarch64\.dylib$/i,
    'plugin-manifest': /^plugin\.toml$/i,
    'plugin-civiel-windows': /-civiel-windows-x86_64\.zip$/i,
    'plugin-civiel-linux': /-civiel-linux-x86_64\.zip$/i,
    'plugin-civiel-macos': /-civiel-macos-aarch64\.zip$/i,
  };

  // Per detected OS: the formats to try, in order.
  const preference = {
    windows: ['windows', 'windows-msi', 'windows-zip'],
    macos: ['macos', 'macos-tar'],
    linux: ['linux-appimage', 'linux-deb', 'linux-rpm', 'linux-tar'],
    android: ['android'],
  };

  // The one key a file name belongs to, or null for a file that is no
  // download: a checksum, a signature, an updater manifest.
  function platformFor(name) {
    const matching = table => Object.keys(table).find(key => table[key].test(name));
    return matching(armFormats) || matching(pluginFormats) || matching(formats) || null;
  }

  function downloadsForRelease(release, repo, prefix = '') {
    const assetPath = '/' + repo + '/releases/download/';
    const result = {};
    for (const start of prefix.trim().split(/\s+/)) {
      for (const asset of release?.assets || []) {
        if (typeof asset.name !== 'string' || typeof asset.browser_download_url !== 'string') continue;
        if (!asset.name.startsWith(start)) continue;
        let url;
        try { url = new URL(asset.browser_download_url); } catch (_) { continue; }
        if (url.protocol !== 'https:' || url.hostname !== 'github.com' ||
            !url.pathname.toLowerCase().startsWith(assetPath.toLowerCase())) continue;
        const platform = platformFor(asset.name);
        if (platform && !result[platform]) {
          result[platform] = { url: url.href, name: asset.name, size: asset.size };
        }
      }
    }
    return result;
  }

  // Newest stable release with an installer; a pre-release only when the
  // project has no stable one yet.
  function selectLatestRelease(releases, repo) {
    if (!Array.isArray(releases)) return null;
    const usable = releases
      .filter(release => !release.draft && release.tag_name &&
        Number.isFinite(Date.parse(release.published_at)) &&
        Object.keys(downloadsForRelease(release, repo)).length > 0)
      .sort((a, b) => Date.parse(b.published_at) - Date.parse(a.published_at));
    return usable.find(release => !release.prerelease) || usable[0] || null;
  }

  function detectOS(nav) {
    const ua = String(nav?.userAgent || '');
    const platform = String(nav?.userAgentData?.platform || nav?.platform || '');
    if (/android/i.test(ua)) return 'android';
    if (/iphone|ipad|ipod/i.test(ua)) return null;
    if (/win/i.test(platform) || /windows/i.test(ua)) return 'windows';
    if (/mac/i.test(platform) || /mac os x/i.test(ua)) return 'macos';
    if (/linux|x11|cros/i.test(platform + ' ' + ua)) return 'linux';
    return null;
  }

  // The asset a button should point at, or null to keep the baked-in href.
  function pickAsset(available, platform, os) {
    if (platform) return available[platform] || null;
    for (const key of (preference[os] || []).concat(preference.windows)) {
      if (available[key]) return available[key];
    }
    return null;
  }

  async function start() {
    const links = document.querySelectorAll('a[data-gh-download]');
    // one request per repository; each prefix picks its own files from it
    const repos = new Set();
    links.forEach(a => repos.add(a.getAttribute('data-gh-download')));
    const os = detectOS(navigator);

    for (const repo of repos) {
      if (!/^[\w.-]+\/[\w.-]+$/.test(repo)) continue;
      try {
        const response = await fetch('https://api.github.com/repos/' + repo + '/releases?per_page=15');
        if (!response.ok) continue;
        const release = selectLatestRelease(await response.json(), repo);
        if (!release) continue;
        links.forEach(a => {
          if (a.getAttribute('data-gh-download') !== repo) return;
          const available = downloadsForRelease(release, repo, a.getAttribute('data-gh-prefix') || '');
          const asset = pickAsset(available, a.getAttribute('data-platform'), os);
          if (!asset) return;
          a.href = asset.url;
          a.title = asset.name;
        });
      } catch (_) {
        // Keep the direct installer URL baked into the HTML.
      }
    }
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { platformFor, downloadsForRelease, selectLatestRelease, detectOS, pickAsset };
  }
  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
    else start();
  }
})();
