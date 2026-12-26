// Shared release notes component for OpenAEC product pages
// Usage: <div data-release-notes="repo-name"></div>
//        <script src="/shared/release-notes.js"></script>
(function() {
  const STORAGE_KEY = 'openaec-lang';

  // Private repos: their GitHub release pages give visitors a 404, so release-notes links into
  // them are hidden (also in groups that are expanded later). Remove a repo once it goes public.
  const PRIVATE_REPOS = ['Y-app', 'open-safety-studio', 'open-3d-viewer', 'open-2d-studio'];
  (function hidePrivateRepoLinks() {
    const style = document.createElement('style');
    style.textContent = PRIVATE_REPOS
      .map((r) => `[data-release-notes] a[href*="/OpenAEC-Foundation/${r}/" i], [data-release-notes] a[href$="/OpenAEC-Foundation/${r}" i] { display: none !important; }`)
      .join('\n');
    document.head.appendChild(style);
  })();

  const I18N = {
    nl: {
      title: 'Release notes',
      desc: (n) => `${n} wijzigingen, gegroepeerd per minor versie. Live opgehaald van GitHub.`,
      loading: 'Releases laden...',
      latest: 'Laatste',
      nightly: 'Nightly',
      version: 'Versie',
      versions: 'Versies',
      releases: 'releases',
      changes: 'wijzigingen',
      change: 'wijziging',
      release: 'release',
      from: 'van',
      until: 'tot',
      viewGitHub: 'Bekijk op GitHub →',
      viewAll: 'Bekijk alle releases op GitHub →',
      error: 'Kon release notes niet laden.',
      noReleases: 'Nog geen releases beschikbaar.',
      published: 'Uitgebracht',
      totalReleases: 'releases in totaal',
      totalChanges: 'wijzigingen in totaal',
      showMore: 'Toon meer',
      showLess: 'Toon minder',
      tlDesc: 'De hoofdpunten per versie. Klik op Meer voor de volledige notities.',
      tlDays: (n) => `${n} ${n === '1' ? 'dag' : 'dagen'}`,
      tlCommits: (n) => `${n} commits`,
      tlLines: (n) => `+${n} regels code`,
      more: 'Meer',
      less: 'Minder',
      showAllVersions: 'Toon alle versies',
      showFewerVersions: 'Toon minder',
      noNotes: 'Geen notities beschikbaar voor deze versie.',
    },
    en: {
      title: 'Release notes',
      desc: (n) => `${n} changes, grouped by minor version. Fetched live from GitHub.`,
      loading: 'Loading releases...',
      latest: 'Latest',
      nightly: 'Nightly',
      version: 'Version',
      versions: 'Versions',
      releases: 'releases',
      changes: 'changes',
      change: 'change',
      release: 'release',
      from: 'from',
      until: 'to',
      viewGitHub: 'View on GitHub →',
      viewAll: 'View all releases on GitHub →',
      error: 'Could not load release notes.',
      noReleases: 'No releases available yet.',
      published: 'Published',
      totalReleases: 'total releases',
      totalChanges: 'total changes',
      showMore: 'Show more',
      showLess: 'Show less',
      tlDesc: 'The headlines per version. Use More for the full notes.',
      tlDays: (n) => `${n} ${n === '1' ? 'day' : 'days'}`,
      tlCommits: (n) => `${n} commits`,
      tlLines: (n) => `+${n} lines of code`,
      more: 'More',
      less: 'Less',
      showAllVersions: 'Show all versions',
      showFewerVersions: 'Show less',
      noNotes: 'No notes available for this version.',
    },
    fr: {
      title: 'Notes de version',
      desc: (n) => `${n} modifications, regroupées par version mineure. Récupérées en direct depuis GitHub.`,
      loading: 'Chargement des versions...',
      latest: 'Dernière',
      nightly: 'Nightly',
      version: 'Version',
      versions: 'Versions',
      releases: 'versions',
      changes: 'modifications',
      change: 'modification',
      release: 'version',
      from: 'de',
      until: 'à',
      viewGitHub: 'Voir sur GitHub →',
      viewAll: 'Voir toutes les versions sur GitHub →',
      error: 'Impossible de charger les notes de version.',
      noReleases: 'Aucune version disponible pour le moment.',
      published: 'Publiée',
      totalReleases: 'versions au total',
      totalChanges: 'modifications au total',
      showMore: 'Afficher plus',
      showLess: 'Afficher moins',
      tlDesc: 'Les points forts par version. Cliquez sur Plus pour les notes complètes.',
      tlDays: (n) => `${n} ${n === '1' ? 'jour' : 'jours'}`,
      tlCommits: (n) => `${n} commits`,
      tlLines: (n) => `+${n} lignes de code`,
      more: 'Plus',
      less: 'Moins',
      showAllVersions: 'Afficher toutes les versions',
      showFewerVersions: 'Afficher moins',
      noNotes: 'Aucune note disponible pour cette version.',
    },
    tr: {
      title: 'Sürüm notları',
      desc: (n) => `${n} değişiklik, küçük sürümlere göre gruplandırılmış. GitHub'dan canlı olarak alınır.`,
      loading: 'Sürümler yükleniyor...',
      latest: 'En son',
      nightly: 'Nightly',
      version: 'Sürüm',
      versions: 'Sürümler',
      releases: 'sürüm',
      changes: 'değişiklik',
      change: 'değişiklik',
      release: 'sürüm',
      from: 'başlangıç',
      until: 'kadar',
      viewGitHub: "GitHub'da görüntüle →",
      viewAll: "Tüm sürümleri GitHub'da görüntüle →",
      error: 'Sürüm notları yüklenemedi.',
      noReleases: 'Henüz sürüm mevcut değil.',
      published: 'Yayımlandı',
      totalReleases: 'toplam sürüm',
      totalChanges: 'toplam değişiklik',
      showMore: 'Daha fazla göster',
      showLess: 'Daha az göster',
      tlDesc: 'Sürüm başına öne çıkanlar. Tüm notlar için Daha fazla\'ya tıklayın.',
      tlDays: (n) => `${n} gün`,
      tlCommits: (n) => `${n} commit`,
      tlLines: (n) => `+${n} kod satırı`,
      more: 'Daha fazla',
      less: 'Daha az',
      showAllVersions: 'Tüm sürümleri göster',
      showFewerVersions: 'Daha az göster',
      noNotes: 'Bu sürüm için not bulunmuyor.',
    },
    es: {
      title: 'Notas de la versión',
      desc: (n) => `${n} cambios, agrupados por versión menor. Obtenidos en directo desde GitHub.`,
      loading: 'Cargando versiones...',
      latest: 'Última',
      nightly: 'Nightly',
      version: 'Versión',
      versions: 'Versiones',
      releases: 'versiones',
      changes: 'cambios',
      change: 'cambio',
      release: 'versión',
      from: 'de',
      until: 'a',
      viewGitHub: 'Ver en GitHub →',
      viewAll: 'Ver todas las versiones en GitHub →',
      error: 'No se pudieron cargar las notas de la versión.',
      noReleases: 'Todavía no hay versiones disponibles.',
      published: 'Publicada',
      totalReleases: 'versiones en total',
      totalChanges: 'cambios en total',
      showMore: 'Mostrar más',
      showLess: 'Mostrar menos',
      tlDesc: 'Los puntos clave por versión. Pulse Más para ver las notas completas.',
      tlDays: (n) => `${n} ${n === '1' ? 'día' : 'días'}`,
      tlCommits: (n) => `${n} commits`,
      tlLines: (n) => `+${n} líneas de código`,
      more: 'Más',
      less: 'Menos',
      showAllVersions: 'Mostrar todas las versiones',
      showFewerVersions: 'Mostrar menos',
      noNotes: 'No hay notas disponibles para esta versión.',
    },
    de: {
      title: 'Versionshinweise',
      desc: (n) => `${n} Änderungen, gruppiert nach Minor-Version. Live von GitHub abgerufen.`,
      loading: 'Versionen werden geladen...',
      latest: 'Aktuell',
      nightly: 'Nightly',
      version: 'Version',
      versions: 'Versionen',
      releases: 'Versionen',
      changes: 'Änderungen',
      change: 'Änderung',
      release: 'Version',
      from: 'von',
      until: 'bis',
      viewGitHub: 'Auf GitHub ansehen →',
      viewAll: 'Alle Versionen auf GitHub ansehen →',
      error: 'Die Versionshinweise konnten nicht geladen werden.',
      noReleases: 'Noch keine Versionen verfügbar.',
      published: 'Veröffentlicht',
      totalReleases: 'Versionen insgesamt',
      totalChanges: 'Änderungen insgesamt',
      showMore: 'Mehr anzeigen',
      showLess: 'Weniger anzeigen',
      tlDesc: 'Das Wichtigste je Version. Klicken Sie auf Mehr für die vollständigen Hinweise.',
      tlDays: (n) => `${n} ${n === '1' ? 'Tag' : 'Tage'}`,
      tlCommits: (n) => `${n} Commits`,
      tlLines: (n) => `+${n} Zeilen Code`,
      more: 'Mehr',
      less: 'Weniger',
      showAllVersions: 'Alle Versionen anzeigen',
      showFewerVersions: 'Weniger anzeigen',
      noNotes: 'Für diese Version liegen keine Hinweise vor.',
    },
  };

  function getLang() {
    const staticLang = (document.querySelector('meta[name="i18n-static"]') || {}).content;
    if (staticLang) return staticLang;
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) return stored;
    return 'en';
  }

  function t(key) {
    const lang = getLang();
    return I18N[lang]?.[key] || I18N.en[key] || key;
  }

  function injectStyles() {
    if (document.getElementById('release-notes-styles')) return;
    const style = document.createElement('style');
    style.id = 'release-notes-styles';
    style.textContent = `
      .rn-section { background: white; padding: 3rem 1.5rem; }
      .rn-container { max-width: 900px; margin: 0 auto; }
      .rn-header-block { margin-bottom: var(--sp-6); }
      .rn-title { font-family: var(--font-heading); font-weight: 700; font-size: 1.75rem; color: var(--deep-forge); margin-bottom: var(--sp-2); }
      .rn-desc { color: var(--text-on-light); font-size: 0.95rem; }

      .rn-stats { display: flex; gap: var(--sp-4); flex-wrap: wrap; margin-top: var(--sp-4); }
      .rn-stat-card {
        background: var(--blueprint-white);
        border: 1px solid #EFE4D3;
        border-radius: var(--radius-md);
        padding: var(--sp-3) var(--sp-4);
        flex: 1;
        min-width: 140px;
      }
      .rn-stat-num { font-family: var(--font-heading); font-weight: 700; font-size: 1.5rem; color: var(--amber); }
      .rn-stat-label { font-size: 0.8rem; color: var(--text-on-light); }

      .rn-groups { display: flex; flex-direction: column; gap: var(--sp-5); }
      .rn-group {
        border: 1px solid #EFE4D3;
        border-radius: var(--radius-lg);
        overflow: hidden;
      }
      .rn-group.latest { border-color: var(--amber); }
      .rn-group-header {
        background: var(--blueprint-white);
        padding: var(--sp-4) var(--sp-5);
        border-bottom: 1px solid transparent;
        display: flex; align-items: center; gap: var(--sp-3);
        flex-wrap: wrap;
        cursor: pointer;
        user-select: none;
      }
      .rn-group.expanded .rn-group-header { border-bottom-color: #EFE4D3; }
      .rn-group-header:hover { background: #FAF4EA; }
      .rn-group.latest .rn-group-header { background: #FFFBEB; }
      .rn-group.latest .rn-group-header:hover { background: #FEF3C7; }
      .rn-group-toggle {
        margin-left: auto;
        font-family: var(--font-code);
        font-size: 0.75rem;
        color: var(--orange-text);
        display: inline-flex;
        transform: rotate(-90deg);
        transition: transform 0.2s ease;
      }
      .rn-group-toggle .ico { width: 18px; height: 18px; }
      .rn-group.expanded .rn-group-toggle { transform: none; }
      .rn-group-body { display: none; }
      .rn-group.expanded .rn-group-body { display: block; }
      .rn-group-version {
        font-family: var(--font-code);
        font-weight: 700;
        font-size: 1.25rem;
        color: var(--deep-forge);
      }
      .rn-group-meta {
        font-size: 0.8125rem;
        color: var(--scaffold-gray);
      }
      .rn-group-badge {
        font-family: var(--font-body); font-size: 0.8rem;
        font-weight: 600;
        padding: 2px 8px; border-radius: var(--radius-full);
        background: #FED7AA; color: #9A3412;
      }
      .rn-group.expanded .rn-group-body { padding: var(--sp-4) var(--sp-5); background: white; }

      .rn-changes-list {
        list-style: none;
        padding: 0;
        margin: 0;
        counter-reset: change-counter;
      }
      .rn-changes-list li {
        counter-increment: change-counter;
        position: relative;
        padding: var(--sp-2) 0 var(--sp-2) var(--sp-8);
        font-size: 0.875rem;
        color: var(--deep-forge);
        line-height: 1.6;
        border-bottom: 1px solid #FAF4EA;
      }
      .rn-changes-list li:last-child { border-bottom: none; }
      /* Uitgebreide changelog-sectie (docs/CHANGELOG.md) */
      .rn-changelog { color: var(--deep-forge); font-size: 0.95rem; line-height: 1.7; }
      .rn-changelog h4 {
        font-family: var(--font-heading);
        font-size: 0.8rem;
        color: var(--orange-text);
        margin: var(--sp-6) 0 var(--sp-3);
        padding-bottom: var(--sp-2);
        border-bottom: 1px solid #EFE4D3;
      }
      .rn-changelog h4:first-child { margin-top: 0; }
      .rn-changelog p { margin: 0 0 var(--sp-3); max-width: 78ch; }
      .rn-changelog ul { margin: 0 0 var(--sp-4); padding-left: var(--sp-5); max-width: 78ch; }
      .rn-changelog li { margin-bottom: var(--sp-3); }
      .rn-changelog li::marker { color: var(--amber); }
      .rn-changelog code {
        font-family: var(--font-code);
        font-size: 0.85em;
        background: var(--concrete);
        padding: 1px 5px;
        border-radius: var(--radius-sm);
      }
      .rn-changelog a { color: var(--info); }
      .rn-changes-list li::before {
        content: counter(change-counter, decimal-leading-zero);
        position: absolute;
        left: 0;
        top: var(--sp-2);
        font-family: var(--font-code);
        font-size: 0.7rem;
        font-weight: 700;
        color: var(--amber);
        background: #FFFBEB;
        padding: 2px 6px;
        border-radius: 3px;
        min-width: 32px;
        text-align: center;
      }

      .rn-releases-detail {
        margin-top: var(--sp-4);
        padding-top: var(--sp-4);
        border-top: 1px dashed #EFE4D3;
      }
      .rn-release-row {
        display: flex; gap: var(--sp-3); align-items: baseline;
        font-size: 0.75rem;
        padding: var(--sp-1) 0;
      }
      .rn-release-tag {
        font-family: var(--font-code); font-weight: 700;
        color: var(--deep-forge);
        min-width: 80px;
      }
      .rn-release-date { color: var(--text-on-light); }
      .rn-release-link { color: var(--orange-text); text-decoration: none; margin-left: auto; }

      .rn-toggle {
        background: none;
        border: 1px solid var(--amber);
        color: var(--orange-text);
        font-family: var(--font-body);
        font-size: 0.8125rem;
        padding: 6px 14px;
        border-radius: var(--radius-md);
        cursor: pointer;
        margin-top: var(--sp-3);
      }
      .rn-toggle:hover { background: var(--orange); color: var(--ink); }

      .rn-viewall {
        margin-top: var(--sp-6); font-size: 0.8125rem;
        text-align: center;
      }
      .rn-viewall a { color: var(--orange-text); text-decoration: none; }
      .rn-viewall a:hover { text-decoration: underline; }
      .rn-loading, .rn-error { color: var(--text-on-light); font-size: 0.875rem; }
    `;
    document.head.appendChild(style);
  }

  function escapeHtml(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
  }

  const CACHE_TTL = 30 * 60 * 1000; // 30 minutes

  async function fetchData(repo) {
    // Try localStorage cache first
    const cacheKey = `rn-${repo}`;
    try {
      const cached = sessionStorage.getItem(cacheKey);
      if (cached) {
        const { data, ts } = JSON.parse(cached);
        if (Date.now() - ts < CACHE_TTL) return data;
      }
    } catch (e) {}

    const res = await fetch(`/data/release-notes/${repo}.json`);
    if (!res.ok) throw new Error('No data file');
    const data = await res.json();
    try {
      sessionStorage.setItem(cacheKey, JSON.stringify({ data, ts: Date.now() }));
    } catch (e) {}
    return data;
  }

  function renderGroup(group, isLatest) {
    const showAllId = `rn-showall-${group.minorVersion.replace('.', '-')}`;
    const dateRange = group.firstDate === group.lastDate
      ? group.firstDate
      : `${group.firstDate} ${t('until')} ${group.lastDate}`;

    // Use EN version of changes if available and language is EN
    const lang = getLang();
    const changes = dedupe((lang === 'en' && Array.isArray(group.allChangesEn))
      ? group.allChangesEn
      : group.allChanges);

    return `
      <div class="rn-group ${isLatest ? 'latest expanded' : ''}" data-group-index="${group._idx}">
        <div class="rn-group-header" data-toggle-group>
          <span class="rn-group-version">v${group.minorVersion}</span>
          <span class="rn-group-meta">
            ${group.releaseCount} ${group.releaseCount === 1 ? t('release') : t('releases')}
            · ${group.changeCount} ${group.changeCount === 1 ? t('change') : t('changes')}
            · ${dateRange}
          </span>
          ${isLatest ? `<span class="rn-group-badge">${t('latest')}</span>` : ''}
          <span class="rn-group-toggle"><svg class="ico" aria-hidden="true"><use href="/shared/icons.svg?v=20261016#i-chevron-down"/></svg></span>
        </div>
        <div class="rn-group-body"></div>
      </div>
    `;
  }

  // Lazy render group body content on first expand
  function renderGroupBody(group) {
    const lang = getLang();
    const changes = dedupe((lang === 'en' && Array.isArray(group.allChangesEn))
      ? group.allChangesEn
      : group.allChanges);
    const changesList = changes.map(c => `<li>${inline(c)}</li>`).join('');
    const releaseRows = group.releases.map(r => `
      <div class="rn-release-row">
        <span class="rn-release-tag">${escapeHtml(r.tag)}</span>
        <span class="rn-release-date">${r.date}</span>
        <span class="rn-release-date">·</span>
        <span class="rn-release-date">${r.changes.length} ${r.changes.length === 1 ? t('change') : t('changes')}</span>
        <a href="${r.url}" target="_blank" rel="noopener" class="rn-release-link">${t('viewGitHub')}</a>
      </div>
    `).join('');

    return `
      ${changes.length > 0
        ? `<ol class="rn-changes-list">${changesList}</ol>`
        : `<p class="rn-loading">${({en: 'No changelog parsed — see release on GitHub below.', fr: 'Aucun changelog disponible — voir la version sur GitHub ci-dessous.', tr: "Değişiklik günlüğü mevcut değil — sürümü aşağıdaki GitHub bağlantısından inceleyin.", de: 'Kein Änderungsprotokoll verfügbar — siehe die Version auf GitHub unten.', nl: 'Geen changelog beschikbaar — bekijk de release op GitHub hieronder.'})[getLang()] || 'Geen changelog beschikbaar — bekijk de release op GitHub hieronder.'}</p>`}
      <div class="rn-releases-detail">
        ${releaseRows}
      </div>
    `;
  }

  // Opeenvolgende patch-releases herhalen vaak letterlijk dezelfde changelogregels.
  // Die stapelden op in de groepstelling; hier houden we de eerste van elke regel.
  // Vertalingen van losse release-regels: /data/release-notes-i18n/repo/<repo>.<taal>.json,
  // geschreven door scripts/build-release-notes-i18n.js. De sleutel is een korte
  // hash van de regel zelf; houd lineKey gelijk aan die in scripts/lib/release-notes-i18n.js.
  const TR = {};        // taal -> { sleutel: vertaling }, van alle blokken op de pagina samen
  const TR_LOADS = {};  // "repo.taal" -> Promise
  function lineKey(line) {
    const str = String(line).trim();
    let h = 0x811c9dc5;
    for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 0x01000193); }
    return (h >>> 0).toString(36) + '-' + str.length.toString(36);
  }
  function loadTranslations(repo) {
    const lang = getLang();
    if (lang === 'nl') return Promise.resolve();
    const id = repo + '.' + lang;
    if (!TR_LOADS[id]) {
      // index.json zegt welke bestanden er zijn; zo vraagt de pagina nooit een ontbrekend bestand op.
      if (!TR_LOADS.index) {
        TR_LOADS.index = fetch('/data/release-notes-i18n/repo/index.json')
          .then(res => (res.ok ? res.json() : []))
          .catch(() => []);
      }
      TR_LOADS[id] = TR_LOADS.index
        .then(list => (list.indexOf(id) === -1 ? {} : fetch('/data/release-notes-i18n/repo/' + id + '.json').then(res => (res.ok ? res.json() : {}))))
        .then(map => { TR[lang] = Object.assign(TR[lang] || {}, map); })
        .catch(() => {});
    }
    return TR_LOADS[id];
  }
  function loc(c) {
    const map = TR[getLang()];
    return (map && map[lineKey(c)]) || c;
  }
  function hasTranslation(release) {
    const map = TR[getLang()];
    return !!map && (release.changes || []).some(c => map[lineKey(c)]);
  }

  function dedupe(list) {
    if (!Array.isArray(list)) return [];
    const seen = new Set();
    return list.filter(c => {
      const k = String(c).trim();
      if (!k || seen.has(k)) return false;
      seen.add(k);
      return true;
    }).map(loc);
  }

  // Inline markdown binnen één regel: eerst alles escapen, daarna alleen code,
  // vet en links toestaan. Geen ruimte voor injectie. Staat los van
  // renderMarkdown omdat de losse changelog-regels hem ook nodig hebben — die
  // komen als kale markdown uit de release-JSON.
  function inline(s) {
    return escapeHtml(s)
      .replace(/`([^`]+)`/g, '<code>$1</code>')
      .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
      .replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
  }

  // Minimale markdown-renderer voor de changelog-sectie. Bewust klein: we
  // escapen eerst alles en staan daarna alleen koppen, lijsten, vet, code en
  // links toe. Genoeg voor docs/CHANGELOG.md, geen ruimte voor injectie.
  function renderMarkdown(md) {
    const out = [];
    let list = null;      // opgebouwde <li>-teksten
    let para = [];        // opgebouwde alinea-regels

    const flushList = () => {
      if (list && list.length) out.push(`<ul>${list.map(i => `<li>${inline(i)}</li>`).join('')}</ul>`);
      list = null;
    };
    const flushPara = () => {
      if (para.length) out.push(`<p>${inline(para.join(' '))}</p>`);
      para = [];
    };

    for (const raw of md.split('\n')) {
      const line = raw.replace(/\s+$/, '');
      const heading = line.match(/^(#{3,4})\s+(.*)$/);
      const bullet = line.match(/^\s*[-*]\s+(.*)$/);

      if (heading) {
        flushList(); flushPara();
        out.push(`<h4>${inline(heading[2])}</h4>`);
      } else if (bullet) {
        flushPara();
        if (!list) list = [];
        list.push(bullet[1]);
      } else if (!line.trim()) {
        flushList(); flushPara();
      } else if (list) {
        // Doorlopende regel van het vorige opsommingsteken (hangende inspringing).
        list[list.length - 1] += ' ' + line.trim();
      } else {
        para.push(line.trim());
      }
    }
    flushList(); flushPara();
    return out.join('\n');
  }

  // Alleen de nieuwste release tonen. Opt-in per pagina via
  // <div data-release-notes="repo" data-release-notes-latest>, zodat pagina's
  // die het volledige archief willen tonen ongemoeid blijven.
  function renderLatestOnly(container, data) {
    const group = data.groups && data.groups[0];
    const release = group && group.releases && group.releases[0];
    if (!release) {
      container.innerHTML = `<p class="rn-loading">${t('noReleases')}</p>`;
      return;
    }
    const lang = getLang();
    const changes = ((lang === 'en' && Array.isArray(release.changesEn) && release.changesEn.length)
      ? release.changesEn
      : (release.changes || [])).map(loc);
    // De changelog staat in de taal van de ontwikkelaar; met vertaalde regels
    // krijgt een anderstalige bezoeker die lijst.
    const changelog = hasTranslation(release) ? '' : data.latestChangelog;

    container.innerHTML = `
      <div class="rn-header-block">
        <h2 class="rn-title" data-rn-title>${t('title')}</h2>
        <p class="rn-desc" data-rn-desc>
          <strong>${escapeHtml(release.tag)}</strong> · ${release.date}${changelog
            ? ''
            : ` · ${changes.length} ${changes.length === 1 ? t('change') : t('changes')}`}
        </p>
      </div>
      <div class="rn-groups">
        <div class="rn-group latest expanded">
          <div class="rn-group-body">
            ${changelog
              ? `<div class="rn-changelog">${renderMarkdown(changelog)}</div>`
              : changes.length
                ? `<ol class="rn-changes-list">${changes.map(c => `<li>${inline(c)}</li>`).join('')}</ol>`
                : `<p class="rn-loading">${t('noReleases')}</p>`}
            <div class="rn-releases-detail">
              <div class="rn-release-row">
                <span class="rn-release-tag">${escapeHtml(release.tag)}</span>
                <span class="rn-release-date">${release.date}</span>
                <a href="${release.url}" target="_blank" rel="noopener" class="rn-release-link">${t('viewGitHub')}</a>
              </div>
            </div>
          </div>
        </div>
      </div>
      <p class="rn-viewall">
        <a href="https://github.com/${data.owner || 'OpenAEC-Foundation'}/${data.repo}/releases" target="_blank" rel="noopener">${t('viewAll')}</a>
      </p>
    `;
  }

  // ── Tijdlijn-modus ────────────────────────────────────────────────────────
  // Opt-in per pagina via <div data-release-notes="repo" data-release-notes-timeline>.
  // Toont per release één kaartje met de redactionele koppen uit
  // /data/release-highlights/<repo>.json (dezelfde bron als de "Wat is er
  // nieuw"-dialoog in de app). Releases van vóór die catalogus krijgen een
  // compacte regel. De volledige notities zitten achter "Meer".

  async function fetchHighlights(repo) {
    const cacheKey = `rh-${repo}`;
    try {
      const cached = sessionStorage.getItem(cacheKey);
      if (cached) {
        const { data, ts } = JSON.parse(cached);
        if (Date.now() - ts < CACHE_TTL) return data;
      }
    } catch (e) {}

    const res = await fetch(`/data/release-highlights/${repo}.json`);
    if (!res.ok) throw new Error('No highlights file');
    const data = await res.json();
    try {
      sessionStorage.setItem(cacheKey, JSON.stringify({ data, ts: Date.now() }));
    } catch (e) {}
    return data;
  }

  // Kleine, vaste iconenset — dezelfde namen als de app gebruikt. Onbekende
  // naam valt terug op een neutrale stip, zodat een nieuwe icoonnaam in de
  // bron nooit een leeg gat oplevert.
  const ICON_PATHS = {
    tasks: '<path d="M4 6h10M4 12h10M4 18h10"/><path d="M18 5l2 2 3-3"/>',
    import: '<path d="M12 3v11"/><path d="M8 10l4 4 4-4"/><path d="M4 17v3h16v-3"/>',
    library: '<path d="M4 4h4v16H4z"/><path d="M10 4h4v16h-4z"/><path d="M16.5 5l3.5 1-3 15-3.5-1z"/>',
    relations: '<circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M8.5 6H14a2 2 0 0 1 2 2v7.5"/>',
    examples: '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/><path d="M9 13h6M9 17h4"/>',
  };

  function iconSvg(name) {
    const body = ICON_PATHS[name] || '<circle cx="12" cy="12" r="4"/>';
    return `<svg class="rn-tl-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${body}</svg>`;
  }

  function formatNumber(n) {
    try { return new Intl.NumberFormat(getLang()).format(n); } catch (e) { return String(n); }
  }

  function slug(s) {
    return String(s).replace(/[^a-zA-Z0-9]+/g, '-').replace(/^-|-$/g, '');
  }

  // De copy staat per locale in de bron. De site kent vijf talen, de app
  // veertien; wat de bron niet heeft valt terug op Engels.
  function highlightCopy(release) {
    if (!release || !release.highlights) return null;
    return release.highlights[getLang()] || release.highlights.en || null;
  }

  // De volledige notities van één release: voor de nieuwste versie de
  // uitgebreide changelog uit de repo, anders de losse regels uit de
  // release-body op GitHub.
  function releaseNotesBody(data, release) {
    const lang = getLang();
    const isLatest = data.latestStable && data.latestStable.tag === release.tag;
    if (isLatest && data.latestChangelog && !hasTranslation(release)) {
      return `<div class="rn-changelog">${renderMarkdown(data.latestChangelog)}</div>`;
    }
    const changes = dedupe((lang === 'en' && Array.isArray(release.changesEn) && release.changesEn.length)
      ? release.changesEn
      : release.changes);
    if (!changes.length) return `<p class="rn-loading">${t('noNotes')}</p>`;
    return `<ol class="rn-changes-list">${changes.map(c => `<li>${inline(c)}</li>`).join('')}</ol>`;
  }

  function statsLine(stats) {
    if (!stats) return '';
    const parts = [];
    if (typeof stats.daysSincePrevious === 'number') parts.push(t('tlDays')(formatNumber(stats.daysSincePrevious)));
    if (typeof stats.commitsSincePrevious === 'number') parts.push(t('tlCommits')(formatNumber(stats.commitsSincePrevious)));
    if (typeof stats.addedCodeLines === 'number') parts.push(t('tlLines')(formatNumber(stats.addedCodeLines)));
    if (!parts.length) return '';
    return `<p class="rn-tl-stats">${parts.map(escapeHtml).join(' &middot; ')}</p>`;
  }

  function renderTimelineCard(release, copy, isLatest) {
    const id = `rn-more-${slug(release.tag)}`;
    const secondary = (copy.secondary || []).slice(0, 4).map(h => `
      <li class="rn-tl-sec">
        ${iconSvg(h.icon)}
        <span>
          <span class="rn-tl-cat">${escapeHtml(h.category)}</span>
          <span class="rn-tl-sec-title">${escapeHtml(h.title)}</span>
        </span>
      </li>`).join('');

    return `
      <li class="rn-tl-item${isLatest ? ' latest' : ''}">
        <article class="rn-tl-card">
          <header class="rn-tl-head">
            <h3 class="rn-tl-version">${escapeHtml(release.tag)}</h3>
            <span class="rn-tl-date"><time datetime="${escapeHtml(release.date || '')}">${escapeHtml(release.date || '')}</time></span>
            ${isLatest ? `<span class="rn-group-badge">${t('latest')}</span>` : ''}
          </header>
          ${statsLine(release.stats)}
          <div class="rn-tl-primary">
            <span class="rn-tl-cat">${escapeHtml(copy.primary.category)}</span>
            <h4 class="rn-tl-primary-title">${escapeHtml(copy.primary.title)}</h4>
            <p class="rn-tl-primary-desc">${escapeHtml(copy.primary.description)}</p>
          </div>
          <ul class="rn-tl-secondary">${secondary}</ul>
          <div class="rn-tl-actions">
            <button type="button" class="rn-toggle" data-rn-more aria-expanded="false" aria-controls="${id}">${t('more')}</button>
            <a class="rn-tl-gh" href="${escapeHtml(release.url || '')}" target="_blank" rel="noopener">${t('viewGitHub')}</a>
          </div>
          <div class="rn-tl-more" id="${id}" hidden></div>
        </article>
      </li>
    `;
  }

  // Releases van vóór de hoogtepunten-catalogus hebben geen redactionele
  // koppen, maar wél de bullets uit de GitHub-releasebody. Die tonen we als
  // platte tekst: de eerste vijf, de rest achter "Meer". Bewust geen kaartje —
  // dat is voorbehouden aan releases met redactionele koppen.
  const PLAIN_MAX = 5;
  const PLAIN_CHARS = 160;

  // De bron heeft een Nederlandse en (soms) een Engelse lijst. De vier
  // niet-Nederlandse sitetalen lezen liever Engels dan Nederlands.
  function plainChanges(release) {
    const useEn = getLang() !== 'nl' && Array.isArray(release.changesEn) && release.changesEn.length;
    return dedupe(useEn ? release.changesEn : (release.changes || []));
  }

  // Afkappen op een heel woord. Markdown-vet mag niet halverwege afgebroken
  // worden, anders blijft er een los "**" in de tekst staan; een oneven aantal
  // sluiten we daarom alsnog.
  function truncateChange(s, max) {
    const str = String(s).trim().replace(/\s+/g, ' ');
    if (str.length <= max) return str;
    let cut = str.slice(0, max);
    const sp = cut.lastIndexOf(' ');
    if (sp > max * 0.6) cut = cut.slice(0, sp);
    cut = cut.replace(/[\s.,;:\u2013\u2014-]+$/, '');
    if ((cut.match(/\*\*/g) || []).length % 2 === 1) cut += '**';
    return cut + '\u2026';
  }

  function renderTimelineRow(release) {
    const head = `
          <div class="rn-tl-row">
            <span class="rn-tl-version">${escapeHtml(release.tag)}</span>
            <span class="rn-tl-date">${escapeHtml(release.date || '')}</span>
          </div>`;
    const changes = plainChanges(release);

    // Zonder bullets blijft het bij de bestaande compacte regel.
    if (!changes.length) {
      return `
      <li class="rn-tl-item">
        <div class="rn-tl-row">
          <span class="rn-tl-version">${escapeHtml(release.tag)}</span>
          <span class="rn-tl-date">${escapeHtml(release.date || '')}</span>
          <a href="${escapeHtml(release.url || '')}" target="_blank" rel="noopener">${t('viewGitHub')}</a>
        </div>
      </li>
    `;
    }

    const shown = changes.slice(0, PLAIN_MAX);
    const rest = changes.slice(PLAIN_MAX);
    const id = `rn-more-${slug(release.tag)}`;
    // De rest staat er meteen in (het zijn hooguit een stuk of twintig regels),
    // zodat de knop alleen nog hoeft te tonen en te verbergen.
    const more = rest.length
      ? `
          <button type="button" class="rn-toggle" data-rn-more aria-expanded="false" aria-controls="${id}">${t('more')}</button>`
      : '';

    return `
      <li class="rn-tl-item">
        <div class="rn-tl-plain">${head}
          <ul class="rn-tl-plain-list">${shown.map(c => `<li>${inline(truncateChange(c, PLAIN_CHARS))}</li>`).join('')}</ul>
          <div class="rn-tl-actions">${more}
            <a class="rn-tl-gh" href="${escapeHtml(release.url || '')}" target="_blank" rel="noopener">${t('viewGitHub')}</a>
          </div>
          ${rest.length ? `<div class="rn-tl-more" id="${id}" hidden><ol class="rn-changes-list">${rest.map(c => `<li>${inline(c)}</li>`).join('')}</ol></div>` : ''}
        </div>
      </li>
    `;
  }

  // Alle releases uit de release-notes-data, nieuwste eerst. De groepering per
  // minor versie is hier niet interessant: de tijdlijn is chronologisch.
  function flattenReleases(data) {
    const all = [];
    (data.groups || []).forEach(g => (g.releases || []).forEach(r => all.push(r)));
    return all.sort((a, b) => String(b.date || '').localeCompare(String(a.date || '')));
  }

  function renderTimeline(container, data, highlights) {
    const releases = flattenReleases(data);
    if (!releases.length) {
      container.innerHTML = `<p class="rn-loading">${t('noReleases')}</p>`;
      return;
    }

    const byTag = {};
    ((highlights && highlights.releases) || []).forEach(r => { byTag[r.tag] = r; });

    let latestSeen = false;
    const items = releases.map(rel => {
      const hl = byTag[rel.tag];
      const copy = highlightCopy(hl);
      if (!copy) return renderTimelineRow(rel);
      const isLatest = !latestSeen;
      latestSeen = true;
      return renderTimelineCard({ ...rel, stats: hl.stats }, copy, isLatest);
    }).join('');

    const latest = data.latestStable || releases[0];

    container.innerHTML = `
      ${headerBlock(data)}
      <ol class="rn-timeline">${items}</ol>
      <p class="more-row">
        ${releases.length > RN_VISIBLE ? `<button type="button" class="btn btn-secondary btn-lg more-btn rn-groups-toggle" aria-expanded="false"><span class="more-label">${t('showAllVersions')}</span> <span class="more-count">(${releases.length})</span><svg class="ico" aria-hidden="true"><use href="/shared/icons.svg?v=20261016#i-chevron-down"/></svg></button>` : ''}
        <a class="more-link" href="https://github.com/${data.owner || 'OpenAEC-Foundation'}/${data.repo}/releases" target="_blank" rel="noopener">${t('viewAll').replace(/s*→s*$/, '')}<svg class="ico" aria-hidden="true"><use href="/shared/icons.svg?v=20261016#i-external"/></svg></a>
      </p>
    `;

    // Alleen de nieuwste versies tonen; de rest achter "Toon alle versies".
    const tlItems = Array.from(container.querySelectorAll('.rn-timeline > .rn-tl-item'));
    const tlMore = container.querySelector('.rn-groups-toggle');
    const tlFold = (open) => {
      tlItems.forEach((el, i) => { el.hidden = !open && i >= RN_VISIBLE; });
      if (tlMore) {
        tlMore.querySelector('.more-label').textContent = open ? t('showFewerVersions') : t('showAllVersions');
        tlMore.querySelector('.more-count').hidden = open;
        tlMore.setAttribute('aria-expanded', open ? 'true' : 'false');
      }
    };
    tlFold(false);
    if (tlMore) tlMore.addEventListener('click', () => {
      const open = tlMore.getAttribute('aria-expanded') !== 'true';
      tlFold(open);
      if (!open) container.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });

    // "Meer" klapt de volledige notities uit; de inhoud wordt pas bij de
    // eerste klik opgebouwd.
    container.querySelectorAll('[data-rn-more]').forEach(btn => {
      btn.addEventListener('click', () => {
        const panel = container.querySelector(`#${CSS.escape(btn.getAttribute('aria-controls'))}`);
        if (!panel) return;
        const open = btn.getAttribute('aria-expanded') === 'true';
        // Bij een kaartje wordt de inhoud pas bij de eerste klik opgebouwd.
        // Bij een platte regel staat de rest er al in, dan slaan we dit over.
        const card = btn.closest('.rn-tl-card');
        if (!open && card && !panel.innerHTML.trim()) {
          const tag = card.querySelector('.rn-tl-version').textContent.trim();
          const rel = releases.find(r => r.tag === tag);
          if (rel) panel.innerHTML = releaseNotesBody(data, rel);
        }
        btn.setAttribute('aria-expanded', open ? 'false' : 'true');
        btn.textContent = open ? t('more') : t('less');
        panel.hidden = open;
      });
    });
  }

  // Eén kop voor elke weergave: titel, beschrijving en drie tellers.
  function headerBlock(data) {
    const groups = (data.groups || []).length;
    return `
      <div class="rn-header-block">
        <h2 class="rn-title" data-rn-title>${t('title')}</h2>
        <p class="rn-desc" data-rn-desc>${t('desc')(data.totalChanges)}</p>
        <div class="rn-stats">
          <div class="rn-stat-card">
            <div class="rn-stat-num">${data.totalChanges}</div>
            <div class="rn-stat-label">${t('totalChanges')}</div>
          </div>
          <div class="rn-stat-card">
            <div class="rn-stat-num">${data.totalReleases}</div>
            <div class="rn-stat-label">${t('totalReleases')}</div>
          </div>
          <div class="rn-stat-card">
            <div class="rn-stat-num">${groups}</div>
            <div class="rn-stat-label">${t('versions')}</div>
          </div>
        </div>
      </div>`;
  }

  // Aantal versies dat zichtbaar is voordat "Toon alle versies" komt.
  const RN_VISIBLE = 5;

  function renderAll(container, data, latestOnly, timeline, highlights) {
    if (timeline && highlights) return renderTimeline(container, data, highlights);
    if (latestOnly || timeline) return renderLatestOnly(container, data);
    const totalChanges = data.totalChanges;
    const totalReleases = data.totalReleases;

    // Assign indices for lazy lookup
    data.groups.forEach((g, i) => { g._idx = i; });

    container.innerHTML = `
      ${headerBlock(data)}
      <div class="rn-groups">
        ${data.groups.map((g, i) => renderGroup(g, i === 0)).join('')}
      </div>
      <p class="more-row">
        ${data.groups.length > RN_VISIBLE ? `<button type="button" class="btn btn-secondary btn-lg more-btn rn-groups-toggle" aria-expanded="false"><span class="more-label">${t('showAllVersions')}</span> <span class="more-count">(${data.groups.length})</span><svg class="ico" aria-hidden="true"><use href="/shared/icons.svg?v=20261016#i-chevron-down"/></svg></button>` : ''}
        <a class="more-link" href="https://github.com/${data.owner || 'OpenAEC-Foundation'}/${data.repo}/releases" target="_blank" rel="noopener">${t('viewAll').replace(/\s*→\s*$/, '')}<svg class="ico" aria-hidden="true"><use href="/shared/icons.svg?v=20261016#i-external"/></svg></a>
      </p>
    `;

    // Alleen de nieuwste versies tonen; de rest achter "Toon alle versies".
    const groupEls = Array.from(container.querySelectorAll('.rn-groups > .rn-group'));
    const moreBtn = container.querySelector('.rn-groups-toggle');
    const fold = (open) => {
      groupEls.forEach((el, i) => { el.hidden = !open && i >= RN_VISIBLE; });
      if (moreBtn) {
        moreBtn.querySelector('.more-label').textContent = open ? t('showFewerVersions') : t('showAllVersions');
        moreBtn.querySelector('.more-count').hidden = open;
        moreBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      }
    };
    fold(false);
    if (moreBtn) moreBtn.addEventListener('click', () => {
      const open = moreBtn.getAttribute('aria-expanded') !== 'true';
      fold(open);
      if (!open) container.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });

    // Render the first (latest) group's body immediately
    const firstGroup = container.querySelector('.rn-group.expanded');
    if (firstGroup && data.groups[0]) {
      const body = firstGroup.querySelector('.rn-group-body');
      if (body) body.innerHTML = renderGroupBody(data.groups[0]);
    }

    // Click handler for collapsible groups (event delegation)
    container.querySelectorAll('[data-toggle-group]').forEach(header => {
      header.addEventListener('click', () => {
        const group = header.parentElement;
        const idx = parseInt(group.getAttribute('data-group-index'), 10);
        const wasExpanded = group.classList.contains('expanded');

        if (!wasExpanded) {
          // Lazy-render body on first expand
          const body = group.querySelector('.rn-group-body');
          if (body && !body.innerHTML.trim() && data.groups[idx]) {
            body.innerHTML = renderGroupBody(data.groups[idx]);
          }
        }
        group.classList.toggle('expanded');
      });
    });
  }

  async function init() {
    injectStyles();
    const placeholders = document.querySelectorAll('[data-release-notes]');

    for (const placeholder of placeholders) {
      const repo = placeholder.getAttribute('data-release-notes');
      const latestOnly = placeholder.hasAttribute('data-release-notes-latest');
      const timeline = placeholder.hasAttribute('data-release-notes-timeline');

      placeholder.innerHTML = `
        <section class="rn-section">
          <div class="rn-container">
            <p class="rn-loading">${t('loading')}</p>
          </div>
        </section>
      `;

      const container = placeholder.querySelector('.rn-container');

      try {
        const data = await fetchData(repo);
        // Een tool zonder releases levert een blok op met "0 wijzigingen / 0 releases
        // / 0 versies". Dat leest als kapot terwijl er simpelweg nog niets is; dan
        // verbergen we het hele blok liever.
        if (!data || !(data.totalReleases > 0) && !(data.groups && data.groups.length)) {
          placeholder.style.display = 'none';
          return;
        }
        // Ontbreken de hoogtepunten (nog), dan valt de tijdlijn terug op het
        // bestaande blok met alleen de nieuwste release — liever dat dan een
        // kale lijst tags.
        let highlights = null;
        if (timeline) {
          try { highlights = await fetchHighlights(repo); } catch (e) { highlights = null; }
        }
        await loadTranslations(repo);
        renderAll(container, data, latestOnly, timeline, highlights);
        placeholder._rnData = data;
        placeholder._rnHighlights = highlights;
      } catch (err) {
        // De data ontbreekt (nog). Een foutmelding tonen aan bezoekers helpt niemand.
        placeholder.style.display = 'none';
      }
    }

    // Re-render when language changes
    document.querySelectorAll('.lang-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        setTimeout(() => {
          document.querySelectorAll('[data-release-notes]').forEach(p => {
            const container = p.querySelector('.rn-container');
            if (p._rnData && container) {
              loadTranslations(p.getAttribute('data-release-notes')).then(() => renderAll(
                container,
                p._rnData,
                p.hasAttribute('data-release-notes-latest'),
                p.hasAttribute('data-release-notes-timeline'),
                p._rnHighlights
              ));
            }
          });
        }, 50);
      });
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
