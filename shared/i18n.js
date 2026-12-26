// Shared i18n for all OpenAEC subpages
(function() {
  const STORAGE_KEY = 'openaec-lang';
  // De titel in de HTML is de Nederlandse. Vastleggen bij het laden, zodat we
  // hem kunnen terugzetten als de bezoeker naar Nederlands schakelt.
  const ORIGINAL_TITLE = document.title;

  // Statisch vertaalde pagina's (en/, fr/, tr/, es/, de/ — zie scripts/build-i18n-pages.js)
  // dragen hun taal in de URL en in de HTML. Daar mag JavaScript niets meer
  // omzetten: de taal hoort bij het adres, niet bij een voorkeur in localStorage.
  const STATIC_LANG = (document.querySelector('meta[name="i18n-static"]') || {}).content || null;

  // The server lets a browser keep a translation file for a week without
  // asking again. The requests therefore carry the ?v= of this script's own
  // address: a page that loads i18n.js under a new value gets its texts fresh,
  // and not the ones the browser kept from before the page changed.
  const VERSION = (function () {
    try {
      const src = document.currentScript && document.currentScript.src;
      return (src && new URL(src, document.baseURI).searchParams.get('v')) || '';
    } catch (e) {
      return '';
    }
  })();
  const VERSION_QUERY = VERSION ? '?v=' + encodeURIComponent(VERSION) : '';

  // URL-taal > ?lang= > stored preference > English. De browsertaal telt bewust niet mee: de standaard is Engels.
  // Een link met ?lang=nl (bijvoorbeeld vanaf een Nederlandse partnersite) houdt de bezoeker in die taal; alleen
  // bij het laden vastleggen, anders wint de link later van de taalknop.
  const ASKED_LANG = (/[?&]lang=(nl|en|fr|tr|es|de)(?:&|$)/.exec((window.location || {}).search || '') || [])[1];
  if (ASKED_LANG && !STATIC_LANG) localStorage.setItem(STORAGE_KEY, ASKED_LANG);

  function getCurrentLang() {
    if (STATIC_LANG) return STATIC_LANG;
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) return stored;
    return 'en';
  }

  // De kop-snippet (build-i18n-pages.js) verbergt de pagina zolang de tekst nog
  // Nederlands is terwijl de bezoeker een andere taal wil. Hier gaat hij weer open.
  function reveal() {
    document.documentElement.classList.remove('lang-pending');
  }

  function setLanguage(lang) {
    localStorage.setItem(STORAGE_KEY, lang);
    document.documentElement.lang = lang;
    applyTranslations(lang);
    updateButtons(lang);
  }

  function updateButtons(lang) {
    document.querySelectorAll('.lang-btn').forEach(btn => {
      btn.classList.toggle('active', btn.getAttribute('data-lang') === lang);
    });
  }

  // Set innerHTML / attribute only when it actually differs — keeps the DOM
  // quiet so we don't poke anything that's watching mutations.
  function setHtmlIfChanged(el, html) {
    if (el.innerHTML !== html) el.innerHTML = html;
  }
  function setAttrIfChanged(el, attr, value) {
    if (el.getAttribute(attr) !== value) el.setAttribute(attr, value);
  }

  function applyTranslations(lang) {
    if (STATIC_LANG) { reveal(); return; }   // de HTML is al vertaald
    if (lang === 'nl') {
      // Dutch is the default — restore original content from data-i18n-nl
      document.title = ORIGINAL_TITLE;
      document.querySelectorAll('[data-i18n]').forEach(el => {
        const original = el.getAttribute('data-i18n-nl');
        if (original != null) setHtmlIfChanged(el, original);
      });
      applyInlineTranslations(lang);
      reveal();
      return;
    }

    // For non-NL languages, find the page's translation data.
    // EN  → /shared/translations/<page>.json   (legacy default, always exists)
    // FR  → /shared/translations/<page>.fr.json (with EN fallback)
    // TR  → /shared/translations/<page>.tr.json (with EN fallback)
    //
    // The EN file is always loaded as the base and the language file is merged
    // over it, key by key. Taking only the first file that loads would leave
    // any key it happens to miss untranslated — the element then keeps its
    // Dutch markup, which is worse than showing English.
    const pageId = document.querySelector('meta[name="i18n-page"]')?.content;
    if (!pageId) {
      applyInlineTranslations(lang);
      reveal();
      return;
    }

    const urls = [`/shared/translations/${pageId}.json${VERSION_QUERY}`];
    if (lang !== 'en') urls.push(`/shared/translations/${pageId}.${lang}.json${VERSION_QUERY}`);

    function loadJson(url) {
      return fetch(url)
        .then(r => r.ok ? r.json() : null)
        .catch(() => null);
    }

    // Later sources win; nested objects are merged rather than replaced.
    function mergeInto(target, source) {
      Object.keys(source).forEach(key => {
        const value = source[key];
        if (value && typeof value === 'object' && !Array.isArray(value)) {
          if (!target[key] || typeof target[key] !== 'object') target[key] = {};
          mergeInto(target[key], value);
        } else {
          target[key] = value;
        }
      });
      return target;
    }

    Promise.all(urls.map(loadJson))
      .then(sources => {
        const found = sources.filter(Boolean);
        if (!found.length) { applyInlineTranslations(lang); reveal(); return; }
        const translations = found.reduce(mergeInto, {});
        document.querySelectorAll('[data-i18n]').forEach(el => {
          const key = el.getAttribute('data-i18n');
          if (!el.getAttribute('data-i18n-nl')) {
            el.setAttribute('data-i18n-nl', el.innerHTML);
          }
          const translation = key.split('.').reduce((obj, k) => obj?.[k], translations);
          if (translation) {
            const attr = el.getAttribute('data-i18n-attr');
            if (attr) setAttrIfChanged(el, attr, translation);
            else setHtmlIfChanged(el, translation);
          }
        });
        // De paginatitel staat niet in de body en heeft dus geen data-i18n;
        // hij komt uit de sleutel meta.title. Ontbreekt die, dan blijft de
        // Nederlandse titel staan — beter dan een lege tab.
        document.title = (translations.meta && translations.meta.title) || ORIGINAL_TITLE;

        applyInlineTranslations(lang);
        reveal();
      })
      .catch(() => { applyInlineTranslations(lang); reveal(); });
  }

  function applyInlineTranslations(lang) {
    // Apply translations from data-i18n-<lang> attributes (used by nav links).
    // Non-EN, non-NL languages fall back to EN if their own attribute is missing.
    document.querySelectorAll('[data-i18n-en], [data-i18n-fr], [data-i18n-tr], [data-i18n-es], [data-i18n-de]').forEach(el => {
      if (!el.getAttribute('data-i18n-nl')) {
        el.setAttribute('data-i18n-nl', el.innerHTML);
      }
      if (lang === 'nl') {
        const original = el.getAttribute('data-i18n-nl');
        if (original != null) setHtmlIfChanged(el, original);
        return;
      }
      const own = el.getAttribute('data-i18n-' + lang);
      const en  = el.getAttribute('data-i18n-en');
      const newHtml = own || en;
      if (newHtml) setHtmlIfChanged(el, newHtml);
    });
  }

  // ───────────────────────────────────────────────────────────────────────
  // Wire-up — no MutationObserver. Language buttons are bound via event
  // delegation on `document`, so any .lang-btn (also those injected later
  // by nav.js) works without polling or watching DOM mutations. nav.js
  // dispatches a 'nav:loaded' CustomEvent after it injects the navbar; we
  // listen for that to apply translations + activate the right button.
  // ───────────────────────────────────────────────────────────────────────
  document.addEventListener('click', (e) => {
    const btn = e.target.closest && e.target.closest('.lang-btn');
    if (!btn) return;
    // De keuze altijd onthouden, ook als de knop een link is: de Nederlandse
    // pagina's passen bij het laden de opgeslagen taal toe, dus zonder dit
    // brengt NL je vanaf /tr/ terug op een pagina die zich weer Turks maakt.
    try { localStorage.setItem(STORAGE_KEY, btn.getAttribute('data-lang')); } catch (err) {}
    // Op statische pagina's is de schakelaar een gewone link naar de andere
    // taalversie; die laten we het werk doen.
    if (STATIC_LANG || btn.tagName === 'A') return;
    setLanguage(btn.getAttribute('data-lang'));
  });

  document.addEventListener('nav:loaded', () => {
    if (STATIC_LANG) { updateButtons(STATIC_LANG); return; }
    const lang = getCurrentLang();
    if (lang !== 'nl') applyInlineTranslations(lang);
    updateButtons(lang);
  });

  function init() {
    // Op een statisch vertaalde pagina bepaalt de URL de taal, niet de
    // opgeslagen voorkeur. Anders zou een bezoeker met 'nl' in localStorage
    // op /fr/over-ons.html een pagina krijgen die zichzelf Nederlands noemt.
    if (STATIC_LANG) {
      document.documentElement.lang = STATIC_LANG;
      updateButtons(STATIC_LANG);
      reveal();
      return;
    }
    const lang = getCurrentLang();
    document.documentElement.lang = lang;
    if (lang !== 'nl') applyTranslations(lang);
    else reveal();
    updateButtons(lang);
  }

  // Expose globally
  window.setLanguage = setLanguage;
  window.getCurrentLang = getCurrentLang;

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
