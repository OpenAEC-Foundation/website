// De lezer voor de gescande boeken van OpenBooks (academy/bibliotheek/lezen/).
//
// Adres:  ?boek=<id>&p=<pagina>   (pagina telt vanaf 1; zonder p: verder waar je was)
// Zonder ?boek toont de pagina de lijst van boeken.
//
// De gegevens komen uit /data/boeken.json (scripts/build-boeken.js). De scans
// staan op raw.githubusercontent.com op een vaste commit. Geen bibliotheken.
(function () {
  'use strict';

  var app = document.getElementById('bl-app');
  if (!app) return;
  var request = new URLSearchParams(location.search);
  if (request.get('boek') && !request.has('scan') && window.leesBoek) {
    window.leesBoek(app).catch(function () {
      // De scanlezer blijft ook bij een ontbrekende teksteditie werken.
      request.set('scan','1');
      location.replace('?' + request);
    });
    return;
  }

  var LANG = app.getAttribute('data-lang');
  var BOOKS_URL = app.getAttribute('data-books');
  var T = {
    nl: {
      loading: 'Pagina {p} laden…', loadingData: 'Boeken laden…',
      error: 'Deze scan kon niet worden geladen.', errorHint: 'Controleer je verbinding en probeer het opnieuw.',
      retry: 'Opnieuw proberen', openGithub: 'Open de scan op GitHub',
      dataError: 'De lijst met boeken kon niet worden geladen. Probeer het later opnieuw of bekijk het <a href="{u}">overzicht van de boeken</a>.',
      unknown: 'Dit boek bestaat niet (meer) in de lezer: “{id}”. Kies hieronder een boek.',
      pageOf: 'Pagina {p} van {n}', pagesOf: 'Pagina {p} en {q} van {n}', of: 'van {n}',
      scan: 'Scan van pagina {p} uit {t}',
      resumed: 'Verder op pagina {p}, waar je was gebleven.', toStart: 'Naar het begin',
      pages: '{n} pagina\'s', resume: 'verder op pagina {p}',
      thumbs: 'Miniaturen tonen', thumbsHeavy: 'Miniaturen tonen (grote scans, ± {mb} MB per pagina)',
      docTitle: '{t}, pagina {p} | OpenAEC Boeken', pick: 'Kies een boek', about: 'Lees meer over de boeken in het <a href="{u}">overzicht</a>.',
      downloadFail: 'Downloaden lukte niet; de scan is in een nieuw tabblad geopend.',
      doubles: 'Deze scans tonen al twee bladzijden naast elkaar',
    },
    en: {
      loading: 'Loading page {p}…', loadingData: 'Loading books…',
      error: 'This scan could not be loaded.', errorHint: 'Check your connection and try again.',
      retry: 'Try again', openGithub: 'Open the scan on GitHub',
      dataError: 'The list of books could not be loaded. Try again later or see the <a href="{u}">list of books</a>.',
      unknown: 'This book is not (or no longer) in the reader: “{id}”. Pick a book below.',
      pageOf: 'Page {p} of {n}', pagesOf: 'Pages {p} and {q} of {n}', of: 'of {n}',
      scan: 'Scan of page {p} from {t}',
      resumed: 'Continuing on page {p}, where you left off.', toStart: 'Go to the start',
      pages: '{n} pages', resume: 'continue on page {p}',
      thumbs: 'Show thumbnails', thumbsHeavy: 'Show thumbnails (large scans, about {mb} MB per page)',
      docTitle: '{t}, page {p} | OpenAEC Books', pick: 'Pick a book', about: 'Read more about the books in the <a href="{u}">overview</a>.',
      downloadFail: 'The download failed; the scan was opened in a new tab.',
      doubles: 'These scans already show two pages side by side',
    },
  }[LANG === 'nl' ? 'nl' : 'en'];
  // Op de Duitse pagina staat shared/boek3d/duits.js klaar: Engelse tekst → Duits.
  if (window.boekDuits) Object.keys(T).forEach(function (k) { T[k] = window.boekDuits[T[k]] || T[k]; });

  function tpl(s, v) { return s.replace(/\{(\w+)\}/g, function (_, k) { return v[k] != null ? v[k] : ''; }); }
  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function clamp(n, lo, hi) { return Math.max(lo, Math.min(hi, n)); }
  function store(key, value) { try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) {} }
  function load(key) { try { return JSON.parse(localStorage.getItem(key) || '{}') || {}; } catch (e) { return {}; } }

  var POS_KEY = 'openaec-boeken-positie';      // { <id>: { p: pagina, t: tijdstip } }
  var PREF_KEY = 'openaec-boeken-lezer';       // { mode: 'h'|'w', spread: bool }
  var HEAVY = 700 * 1024;                      // gemiddelde scan groter dan dit: zuinig met vooruit laden

  var ui = {
    title: $('bl-title'), author: $('bl-author'), tools: $('bl-tools'), bottom: $('bl-bottom'),
    list: $('bl-list'), stage: $('bl-stage'), pages: $('bl-pages'), overview: $('bl-overview'), grid: $('bl-grid'),
    fitP: $('bl-fit-p'), fitW: $('bl-fit-w'), fitH: $('bl-fit-h'), zoomOut: $('bl-zoom-out'), zoomIn: $('bl-zoom-in'), zoom: $('bl-zoom'),
    spread: $('bl-spread'), overviewBtn: $('bl-overview-btn'), overviewClose: $('bl-overview-close'), full: $('bl-full'),
    download: $('bl-download'), folder: $('bl-folder'), info: $('bl-info'),
    prev: $('bl-prev'), next: $('bl-next'), sidePrev: $('bl-side-prev'), sideNext: $('bl-side-next'),
    page: $('bl-page'), total: $('bl-total'), range: $('bl-range'), live: $('bl-live'), toast: $('bl-toast'),
    thumbs: $('bl-thumbs'), thumbsLabel: $('bl-thumbs-label'),
  };

  var wide = window.matchMedia('(min-width: 900px)');
  var prefs = load(PREF_KEY);
  var state = {
    data: null, book: null, page: 1,
    mode: prefs.mode === 'w' || prefs.mode === 'h' || prefs.mode === 'p' ? prefs.mode : (wide.matches ? 'p' : 'w'),
    zoom: 1, spread: !!prefs.spread, token: 0, heavy: false, gridBuilt: false, thumbs: false,
    doubles: false,   // de scans van dit boek zijn liggend: elke scan toont al twee bladzijden
  };
  var keep = [];   // vooruit geladen afbeeldingen, zodat de browser ze niet weggooit

  // ---------- adressen ----------

  function sourcePath(b, i) {
    var name = b.files[i - 1];
    var relative = b.local ? b.folder : (b.sources && b.sources[name]) || b.folder + '/' + name;
    return relative.split('/').map(encodeURIComponent).join('/');
  }
  function fileUrl(i) {
    var b = state.book;
    return b.local ? b.local + b.files[i - 1] : state.data.raw + '/' + sourcePath(b, i);
  }
  function githubPage(i) {
    var b = state.book;
    return 'https://github.com/' + state.data.repo + '/blob/' + state.data.sha + '/' + sourcePath(b, i);
  }
  function readerHref(id) { return BOOKS_URL + 'lezen/?boek=' + encodeURIComponent(id); }

  // ---------- weergave ----------

  function spreadOn() { return state.spread && wide.matches && !state.doubles; }

  // De pagina's die nu in beeld horen. Naast elkaar: het omslag (1) staat
  // alleen, daarna steeds een even pagina links en de oneven rechts.
  function visible() {
    var n = state.book.pages, p = state.page;
    if (!spreadOn() || p === 1) return [p];
    var left = p % 2 === 0 ? p : p - 1;
    return left + 1 <= n ? [left, left + 1] : [left];
  }

  function measure() {
    var h = ui.stage.clientHeight - 16, w = ui.stage.clientWidth - 16;
    if (h > 50) app.style.setProperty('--bl-h', h + 'px');
    if (w > 50) app.style.setProperty('--bl-w', w + 'px');
  }

  function applyMode() {
    app.setAttribute('data-mode', state.mode);
    app.style.setProperty('--bl-zoom', String(state.zoom));
    ui.fitP.setAttribute('aria-pressed', state.mode === 'p' ? 'true' : 'false');
    ui.fitW.setAttribute('aria-pressed', state.mode === 'w' ? 'true' : 'false');
    ui.fitH.setAttribute('aria-pressed', state.mode === 'h' ? 'true' : 'false');
    ui.spread.setAttribute('aria-pressed', spreadOn() ? 'true' : 'false');
    ui.spread.disabled = state.doubles;
    ui.spread.title = state.doubles ? T.doubles : ui.spread.getAttribute('aria-label');
    window.setTimeout(function () {
      var w = ui.stage.clientWidth ? ui.pages.offsetWidth / ui.stage.clientWidth : 1;
      ui.zoom.textContent = Math.round(w * 100) + '%';
      var pan = ui.stage.scrollWidth > ui.stage.clientWidth + 2 || ui.stage.scrollHeight > ui.stage.clientHeight + 2;
      ui.stage.classList.toggle('is-grab', pan);
    });
  }

  function setMode(mode) {
    state.mode = mode;
    if (mode !== 'z') { prefs.mode = mode; store(PREF_KEY, prefs); }
    applyMode();
  }

  function zoomBy(f) {
    var stage = ui.stage;
    var current = stage.clientWidth ? ui.pages.offsetWidth / stage.clientWidth : 1;
    // het midden van het beeld op zijn plaats houden
    var cx = (stage.scrollLeft + stage.clientWidth / 2) / Math.max(1, stage.scrollWidth);
    var cy = (stage.scrollTop + stage.clientHeight / 2) / Math.max(1, stage.scrollHeight);
    state.zoom = clamp(current * f, 0.2, 6);
    state.mode = 'z';
    applyMode();
    window.setTimeout(function () {
      stage.scrollLeft = cx * stage.scrollWidth - stage.clientWidth / 2;
      stage.scrollTop = cy * stage.scrollHeight - stage.clientHeight / 2;
    });
  }

  // ---------- een pagina tonen ----------

  function pageFigure(i, token) {
    var fig = el('figure', 'bl-page is-loading');
    var img = new Image();
    img.alt = tpl(T.scan, { p: i, t: state.book[LANG].title });
    img.decoding = 'async';
    img.draggable = false;
    var box = el('div', 'bl-state');
    box.appendChild(el('span', 'bl-spinner'));
    box.appendChild(el('p', null, tpl(T.loading, { p: i })));
    fig.appendChild(img);
    fig.appendChild(box);

    function start() {
      img.onload = function () {
        if (token !== state.token) return;
        // Een liggende scan is een opengeslagen boek: twee van zulke scans
        // naast elkaar zetten heeft geen zin.
        if (!state.doubles && img.naturalWidth > img.naturalHeight * 1.15) {
          state.doubles = true;
          if (state.spread && wide.matches) { render(); return; }
        }
        // Een grote scan is na het laden nog niet uitgepakt; tot die tijd zou
        // er een wit vlak staan. Wacht dus op het uitpakken.
        var shown = function () {
          if (token !== state.token) return;
          fig.classList.remove('is-loading', 'is-error');
          if (box.parentNode) fig.removeChild(box);
          applyMode();
        };
        if (img.decode) img.decode().then(shown, shown); else shown();
      };
      img.onerror = function () {
        if (token !== state.token) return;
        fig.classList.remove('is-loading');
        fig.classList.add('is-error');
        box.textContent = '';
        if (!box.parentNode) fig.appendChild(box);
        box.setAttribute('role', 'alert');
        var p = el('p');
        p.appendChild(el('strong', null, T.error));
        p.appendChild(document.createTextNode(' ' + T.errorHint));
        var retry = el('button', 'bl-retry', T.retry);
        retry.type = 'button';
        retry.addEventListener('click', function () {
          fig.classList.remove('is-error');
          fig.classList.add('is-loading');
          box.removeAttribute('role');
          box.textContent = '';
          box.appendChild(el('span', 'bl-spinner'));
          box.appendChild(el('p', null, tpl(T.loading, { p: i })));
          // een ander adres, zodat de browser de mislukte poging niet uit de cache haalt
          img.src = fileUrl(i) + '?r=' + Date.now();
        });
        var a = el('a', null, T.openGithub);
        a.href = githubPage(i);
        a.target = '_blank';
        a.rel = 'noopener';
        box.appendChild(p);
        box.appendChild(retry);
        box.appendChild(a);
      };
      img.src = fileUrl(i);
    }
    start();
    return fig;
  }

  function preload(from) {
    var n = state.book.pages, ahead = state.heavy ? 1 : 3;
    keep = [];
    for (var i = from; i < from + ahead && i <= n; i++) {
      var im = new Image();
      im.decoding = 'async';
      im.src = fileUrl(i);
      keep.push(im);
    }
  }

  function updateUrl() {
    var u = new URL(window.location.href);
    u.searchParams.set('boek', state.book.id);
    if (Number(u.searchParams.get('p')) !== state.page) u.searchParams.set('zijde','L');
    u.searchParams.set('p', String(state.page));
    u.searchParams.set('scan','1');
    var read = new URL(u);
    read.searchParams.delete('scan');
    $('bl-read').hidden = false;
    $('bl-read').href = read.pathname + read.search;
    try { window.history.replaceState(null, '', u.pathname + u.search); } catch (e) {}
  }

  function render() {
    var b = state.book, n = b.pages, token = ++state.token;
    var show = visible();
    ui.pages.textContent = '';
    ui.pages.setAttribute('data-n', show.length);
    show.forEach(function (i) { ui.pages.appendChild(pageFigure(i, token)); });
    ui.stage.scrollTop = 0;
    ui.stage.scrollLeft = 0;

    var first = show[0], last = show[show.length - 1];
    ui.page.value = state.page;
    ui.range.value = state.page;
    ui.prev.disabled = ui.sidePrev.disabled = first <= 1;
    ui.next.disabled = ui.sideNext.disabled = last >= n;
    ui.live.textContent = show.length > 1 ? tpl(T.pagesOf, { p: first, q: last, n: n }) : tpl(T.pageOf, { p: first, n: n });
    document.title = tpl(T.docTitle, { t: b[LANG].title, p: state.page });
    updateUrl();

    var pos = load(POS_KEY);
    pos[b.id] = { p: state.page, side: new URLSearchParams(location.search).get('zijde') || 'L', t: Date.now() };
    store(POS_KEY, pos);

    if (state.gridBuilt) markCurrent();
    applyMode();
    preload(last + 1);
  }

  function go(p) {
    if (!state.book) return;
    p = clamp(Math.round(Number(p)) || 1, 1, state.book.pages);
    hideToast();
    if (p === state.page && ui.pages.firstChild) { ui.page.value = p; ui.range.value = p; return; }
    state.page = p;
    render();
  }
  function next() { var v = visible(); go(v[v.length - 1] + 1); }
  function prev() { var v = visible(); go(v[0] - 1); }

  // ---------- overzicht van alle pagina's ----------

  var thumbQueue = [], thumbBusy = 0, thumbWatch = null;

  function pumpThumbs() {
    while (thumbBusy < 3 && thumbQueue.length) {
      var btn = thumbQueue.shift();
      if (!state.thumbs || btn.querySelector('img') || !btn._near) continue;
      thumbBusy++;
      var img = new Image();
      img.alt = '';
      img.decoding = 'async';
      img.onload = img.onerror = function () { thumbBusy--; pumpThumbs(); };
      img.src = fileUrl(Number(btn.getAttribute('data-p')));
      btn.insertBefore(img, btn.firstChild);
    }
  }

  function watchThumbs() {
    if (thumbWatch) thumbWatch.disconnect();
    thumbQueue = [];
    if (!state.thumbs || !('IntersectionObserver' in window)) return;
    thumbWatch = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        e.target._near = e.isIntersecting;
        if (e.isIntersecting && !e.target.querySelector('img')) thumbQueue.push(e.target);
      });
      pumpThumbs();
    }, { root: ui.overview, rootMargin: '150px' });
    Array.prototype.forEach.call(ui.grid.children, function (b) { thumbWatch.observe(b); });
  }

  function setThumbs(on) {
    state.thumbs = on;
    ui.thumbs.checked = on;
    ui.grid.classList.toggle('has-thumbs', on);
    if (!on) Array.prototype.forEach.call(ui.grid.querySelectorAll('img'), function (i) { i.removeAttribute('src'); i.parentNode.removeChild(i); });
    watchThumbs();
  }

  function markCurrent() {
    var old = ui.grid.querySelector('[aria-current]');
    if (old) old.removeAttribute('aria-current');
    var cur = ui.grid.children[state.page - 1];
    if (cur) cur.setAttribute('aria-current', 'page');
    return cur;
  }

  function buildGrid() {
    var frag = document.createDocumentFragment();
    for (var i = 1; i <= state.book.pages; i++) {
      var b = el('button', 'bl-thumb');
      b.type = 'button';
      b.setAttribute('data-p', i);
      b.setAttribute('aria-label', tpl(T.pageOf, { p: i, n: state.book.pages }));
      b.appendChild(el('span', null, String(i)));
      frag.appendChild(b);
    }
    ui.grid.appendChild(frag);
    state.gridBuilt = true;
    var mb = state.book.bytes / state.book.pages / 1048576;
    ui.thumbsLabel.textContent = state.heavy ? tpl(T.thumbsHeavy, { mb: mb.toFixed(1).replace('.', LANG === 'en' ? '.' : ',') }) : T.thumbs;
    setThumbs(!state.heavy);
  }

  function overviewOpen() { return !ui.overview.hidden; }
  function toggleOverview(open) {
    if (!state.book) return;
    if (open == null) open = !overviewOpen();
    ui.overview.hidden = !open;
    ui.overviewBtn.setAttribute('aria-pressed', open ? 'true' : 'false');
    if (open) {
      if (!state.gridBuilt) buildGrid(); else watchThumbs();
      var cur = markCurrent();
      if (cur) { cur.scrollIntoView({ block: 'center' }); cur.focus({ preventScroll: true }); }
    } else {
      if (thumbWatch) thumbWatch.disconnect();
      thumbQueue = [];
      ui.overviewBtn.focus({ preventScroll: true });
    }
  }

  // ---------- melding onderin ----------

  var toastTimer = null;
  function hideToast() { ui.toast.hidden = true; window.clearTimeout(toastTimer); }
  function toast(text, action, fn, ms) {
    ui.toast.textContent = '';
    ui.toast.appendChild(el('span', null, text));
    if (action) {
      var b = el('button', null, action);
      b.type = 'button';
      b.addEventListener('click', function () { hideToast(); fn(); });
      ui.toast.appendChild(b);
    }
    ui.toast.hidden = false;
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(hideToast, ms || 7000);
  }

  // ---------- downloaden ----------

  function download() {
    var v = visible(), i = v.indexOf(state.page) !== -1 ? state.page : v[0];
    var url = fileUrl(i), name = state.book.files[i - 1];
    ui.download.classList.add('is-busy');
    fetch(url).then(function (r) {
      if (!r.ok) throw new Error(String(r.status));
      return r.blob();
    }).then(function (blob) {
      var a = document.createElement('a');
      var obj = URL.createObjectURL(blob);
      a.href = obj;
      a.download = name;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.setTimeout(function () { URL.revokeObjectURL(obj); }, 4000);
    }).catch(function () {
      window.open(url, '_blank', 'noopener');
      toast(T.downloadFail);
    }).then(function () { ui.download.classList.remove('is-busy'); });
  }

  // ---------- boekenlijst ----------

  function showList(message) {
    var d = state.data, pos = load(POS_KEY);
    ui.tools.hidden = true;
    ui.bottom.hidden = true;
    ui.stage.hidden = true;
    ui.sidePrev.hidden = ui.sideNext.hidden = true;
    ui.list.textContent = '';
    var inner = el('div', 'bl-list-inner');
    if (message) inner.appendChild(el('p', 'bl-message', message));
    var about = el('p', 'bl-message');
    about.innerHTML = tpl(T.about, { u: BOOKS_URL });
    if (!message) inner.appendChild(about);
    d.groups.forEach(function (g) {
      inner.appendChild(el('h2', null, g[LANG].title));
      var grid = el('div', 'bl-list-grid');
      d.books.filter(function (b) { return b.group === g.id; }).forEach(function (b) {
        var p = pos[b.id] && pos[b.id].p;
        var a = el('a', 'bl-item');
        a.href = readerHref(b.id);
        var img = new Image();
        img.alt = '';
        img.loading = 'lazy';
        img.width = 64; img.height = 64;
        img.src = b.cover.src;
        var text = el('div');
        text.appendChild(el('strong', null, b[LANG].title));
        text.appendChild(el('span', null, b[LANG].by));
        var meta = el('span', null, tpl(T.pages, { n: b.pages }));
        if (p > 1) { meta.appendChild(document.createTextNode(' · ')); meta.appendChild(el('em', null, tpl(T.resume, { p: p }))); }
        text.appendChild(meta);
        a.appendChild(img);
        a.appendChild(text);
        grid.appendChild(a);
      });
      inner.appendChild(grid);
    });
    ui.list.appendChild(inner);
    ui.list.hidden = false;
  }

  function showMessage(html) {
    ui.list.textContent = '';
    var inner = el('div', 'bl-list-inner');
    var p = el('p', 'bl-message');
    p.innerHTML = html;
    inner.appendChild(p);
    ui.list.appendChild(inner);
    ui.list.hidden = false;
  }

  // ---------- een boek openen ----------

  function openBook(book, wanted) {
    state.book = book;
    state.doubles = false;
    state.heavy = book.bytes / book.pages > HEAVY;
    var x = book[LANG];
    ui.title.textContent = x.title;
    ui.author.textContent = x.by;
    ui.info.href = BOOKS_URL + book.id + '/';
    ui.folder.href = book.local ? githubPage(1) : 'https://github.com/' + state.data.repo + '/tree/main/' + encodeURIComponent(book.folder);
    ui.page.max = ui.range.max = book.pages;
    ui.total.textContent = tpl(T.of, { n: book.pages });
    ui.list.hidden = true;
    ui.tools.hidden = false;
    ui.bottom.hidden = false;
    ui.stage.hidden = false;
    ui.sidePrev.hidden = ui.sideNext.hidden = false;
    if (!document.documentElement.requestFullscreen && !app.requestFullscreen) ui.full.hidden = true;

    var saved = load(POS_KEY)[book.id];
    var resumed = false;
    if (wanted) state.page = clamp(wanted, 1, book.pages);
    else if (saved && saved.p > 1 && saved.p <= book.pages) { state.page = saved.p; resumed = true; }
    else state.page = 1;

    measure();
    render();
    if (resumed) toast(tpl(T.resumed, { p: state.page }), T.toStart, function () { go(1); });
    ui.stage.focus({ preventScroll: true });
  }

  // ---------- bediening ----------

  ui.fitP.addEventListener('click', function () { setMode('p'); });
  ui.fitW.addEventListener('click', function () { setMode('w'); });
  ui.fitH.addEventListener('click', function () { setMode('h'); });
  ui.zoomIn.addEventListener('click', function () { zoomBy(1.25); });
  ui.zoomOut.addEventListener('click', function () { zoomBy(0.8); });
  ui.spread.addEventListener('click', function () {
    state.spread = !spreadOn();
    prefs.spread = state.spread;
    store(PREF_KEY, prefs);
    render();
  });
  ui.overviewBtn.addEventListener('click', function () { toggleOverview(); });
  ui.overviewClose.addEventListener('click', function () { toggleOverview(false); });
  ui.thumbs.addEventListener('change', function () { setThumbs(ui.thumbs.checked); });
  ui.grid.addEventListener('click', function (e) {
    var b = e.target.closest('.bl-thumb');
    if (!b) return;
    toggleOverview(false);
    go(b.getAttribute('data-p'));
    ui.stage.focus({ preventScroll: true });
  });
  ui.download.addEventListener('click', download);
  ui.prev.addEventListener('click', prev);
  ui.next.addEventListener('click', next);
  ui.sidePrev.addEventListener('click', prev);
  ui.sideNext.addEventListener('click', next);
  ui.page.addEventListener('change', function () { go(ui.page.value); });
  ui.page.addEventListener('keydown', function (e) { if (e.key === 'Enter') { go(ui.page.value); ui.page.blur(); } });
  ui.range.addEventListener('input', function () { ui.page.value = ui.range.value; });
  ui.range.addEventListener('change', function () { go(ui.range.value); });

  function fullscreenEl() { return document.fullscreenElement || document.webkitFullscreenElement; }
  ui.full.addEventListener('click', function () {
    if (fullscreenEl()) (document.exitFullscreen || document.webkitExitFullscreen).call(document);
    else {
      var req = app.requestFullscreen || app.webkitRequestFullscreen;
      if (req) { var r = req.call(app); if (r && r.catch) r.catch(function () {}); }
    }
  });
  ['fullscreenchange', 'webkitfullscreenchange'].forEach(function (ev) {
    document.addEventListener(ev, function () {
      ui.full.setAttribute('aria-pressed', fullscreenEl() ? 'true' : 'false');
      window.setTimeout(function () { measure(); applyMode(); }, 60);
    });
  });

  document.addEventListener('keydown', function (e) {
    if (!state.book || e.ctrlKey || e.metaKey || e.altKey) return;
    var tag = (e.target.tagName || '').toLowerCase();
    if (tag === 'input' || tag === 'textarea' || tag === 'select') return;
    if (overviewOpen()) {
      if (e.key === 'Escape') { toggleOverview(false); e.preventDefault(); }
      return;
    }
    switch (e.key) {
      case 'ArrowRight': case 'PageDown': next(); break;
      case 'ArrowLeft': case 'PageUp': prev(); break;
      case 'Home': go(1); break;
      case 'End': go(state.book.pages); break;
      case '+': case '=': zoomBy(1.25); break;
      case '-': case '_': zoomBy(0.8); break;
      case 'p': case 'P': case '0': setMode('p'); break;
      case 'w': case 'W': setMode('w'); break;
      case 'h': case 'H': setMode('h'); break;
      case 'o': case 'O': toggleOverview(true); break;
      case 'f': case 'F': ui.full.click(); break;
      default: return;
    }
    e.preventDefault();
  });

  // vegen op een aanraakscherm: alleen als de pagina niet opzij kan schuiven
  var touch = null;
  ui.stage.addEventListener('touchstart', function (e) {
    touch = e.touches.length === 1 ? { x: e.touches[0].clientX, y: e.touches[0].clientY, t: Date.now() } : null;
  }, { passive: true });
  ui.stage.addEventListener('touchend', function (e) {
    if (!touch || e.changedTouches.length !== 1) return;
    var dx = e.changedTouches[0].clientX - touch.x, dy = e.changedTouches[0].clientY - touch.y, dt = Date.now() - touch.t;
    touch = null;
    if (ui.stage.scrollWidth > ui.stage.clientWidth + 4) return;
    if (Math.abs(dx) < 60 || Math.abs(dx) < 2 * Math.abs(dy) || dt > 800) return;
    if (dx < 0) next(); else prev();
  }, { passive: true });

  // slepen met de muis als de pagina groter is dan het leesvlak
  var drag = null;
  ui.stage.addEventListener('pointerdown', function (e) {
    if (e.pointerType !== 'mouse' || e.button !== 0 || e.target.closest('button, a')) return;
    if (!ui.stage.classList.contains('is-grab')) return;
    drag = { x: e.clientX, y: e.clientY, l: ui.stage.scrollLeft, t: ui.stage.scrollTop };
    ui.stage.classList.add('is-grabbing');
    ui.stage.setPointerCapture(e.pointerId);
  });
  ui.stage.addEventListener('pointermove', function (e) {
    if (!drag) return;
    ui.stage.scrollLeft = drag.l - (e.clientX - drag.x);
    ui.stage.scrollTop = drag.t - (e.clientY - drag.y);
  });
  ['pointerup', 'pointercancel'].forEach(function (ev) {
    ui.stage.addEventListener(ev, function () { drag = null; ui.stage.classList.remove('is-grabbing'); });
  });

  var resizeTimer = null;
  window.addEventListener('resize', function () {
    window.clearTimeout(resizeTimer);
    resizeTimer = window.setTimeout(function () { if (state.book) { measure(); applyMode(); } }, 80);
  });
  if ('ResizeObserver' in window) {
    new ResizeObserver(function () { if (state.book && !ui.stage.hidden) { measure(); applyMode(); } }).observe(ui.stage);
  }
  function wideChanged() { if (state.book && state.spread) render(); }
  if (wide.addEventListener) wide.addEventListener('change', wideChanged); else if (wide.addListener) wide.addListener(wideChanged);

  // ---------- starten ----------

  showMessage(T.loadingData);
  fetch(app.getAttribute('data-data')).then(function (r) {
    if (!r.ok) throw new Error(String(r.status));
    return r.json();
  }).then(function (data) {
    state.data = data;
    var q = new URLSearchParams(window.location.search);
    var id = q.get('boek'), p = parseInt(q.get('p'), 10);
    if (!id) { showList(); return; }
    var book = null;
    data.books.forEach(function (b) { if (b.id === id) book = b; });
    if (!book) { showList(tpl(T.unknown, { id: id })); return; }
    openBook(book, p > 0 ? p : 0);
  }).catch(function () {
    showMessage(tpl(T.dataError, { u: BOOKS_URL }));
  });
})();
