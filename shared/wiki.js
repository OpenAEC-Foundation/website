// Wiki: zoeken over alle wiki- en kennisbankartikelen (uit data/wiki-index*.json),
// de hoogte van nav en wikibalk voor de sticky inhoudsopgave, de actieve kop in
// de inhoudsopgave, en op de startpagina de tabs van de uitgelichte artikelen, het
// feit van de dag, de rij recent bijgewerkte artikelen en het willekeurige artikel.
// De markup komt van scripts/build-wiki-index.js.
(function () {
  'use strict';

  var TEXT = {
    nl: {
      none: 'Geen artikelen gevonden voor', count: function (n) { return n === 1 ? '1 artikel gevonden' : n + ' artikelen gevonden'; },
      more: function (n) { return 'en nog ' + n + ' — verfijn je zoekopdracht'; }, loading: 'Index laden…',
      error: 'De zoekindex kon niet worden geladen.', dutch: '', heading: '§ ', law: function (q) { return 'Zoek “' + q + '” in de volledige wetstekst'; }
    },
    en: {
      none: 'No articles found for', count: function (n) { return n === 1 ? '1 article found' : n + ' articles found'; },
      more: function (n) { return 'and ' + n + ' more — refine your search'; }, loading: 'Loading index…',
      error: 'The search index could not be loaded.', dutch: ' (Dutch)', heading: '§ ', law: function (q) { return 'Search “' + q + '” in the full legal text (Dutch)'; }
    }
  };

  // ---- Hoogtes voor sticky elementen -----------------------------------------
  var root = document.documentElement;
  function measure() {
    var nav = document.getElementById('shared-nav') || document.querySelector('.navbar');
    var bar = document.querySelector('.wiki-bar');
    if (nav) root.style.setProperty('--wk-nav-h', Math.round(nav.getBoundingClientRect().height) + 'px');
    root.style.setProperty('--wk-bar-h', (bar && getComputedStyle(bar).position === 'sticky' ? Math.round(bar.getBoundingClientRect().height) : 0) + 'px');
  }
  measure();
  window.addEventListener('resize', measure);
  document.addEventListener('nav:loaded', measure);
  // Bij een adres met #anker springt de browser voordat nav, balk en figuren hun
  // hoogte hebben; na het laden nog één keer goed uitlijnen.
  window.addEventListener('load', function () {
    measure();
    var id = '';
    try { id = decodeURIComponent(window.location.hash.slice(1)); } catch (e) { /* ongeldig anker */ }
    var el = id && document.getElementById(id);
    if (el) el.scrollIntoView({ block: 'start' });
  });

  // ---- Index laden (één keer per URL) -----------------------------------------
  var cache = {};
  function loadIndex(url) {
    if (!cache[url]) {
      cache[url] = fetch(url, { credentials: 'same-origin' }).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        return r.json();
      }).then(function (data) {
        data.articles.forEach(function (a) {
          a._t = norm(a.title);
          a._s = norm(a.summary);
          a._h = a.headings.map(norm);
          a._c = norm(a.category + ' ' + (a.group || ''));
        });
        return data;
      });
      cache[url].catch(function () { delete cache[url]; });
    }
    return cache[url];
  }

  function norm(s) {
    return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  }
  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function wordStart(hay, w) {
    var i = hay.indexOf(w);
    while (i !== -1) {
      if (i === 0 || /[^a-z0-9]/.test(hay.charAt(i - 1))) return true;
      i = hay.indexOf(w, i + 1);
    }
    return false;
  }

  // Zoekwoorden; een artikelnummer als 4.51 of 2.10a blijft heel.
  function terms(q) {
    return norm(q).split(/[^a-z0-9.]+/).reduce(function (out, w) {
      w = w.replace(/^\.+|\.+$/g, '');
      return out.concat(/^\d+\.\d+[a-z]*$/.test(w) ? [w] : w.split('.'));
    }, []).filter(Boolean);
  }
  // Wetstekst telt minder mee dan een uitleg. Een vervallen Bouwbesluit komt onderaan,
  // tenzij het jaartal in de zoekvraag staat.
  function weight(a, words) {
    if (a.source !== 'regelgeving') return 1;
    if (!a.old) return 0.5;
    return words.some(function (w) { return /^\d{4}$/.test(w) && a._c.indexOf(w) !== -1; }) ? 0.7 : 0.1;
  }
  // Bij wetstekst: het artikel waarin de meeste zoekwoorden staan.
  function bestHeading(a, words) {
    var best = -1, top = 0;
    a._h.forEach(function (h, i) {
      var n = 0;
      words.forEach(function (w) {
        if (/^\d/.test(w)) { if ((' ' + h + ' ').indexOf(' ' + w + ' ') !== -1) n += 3; }
        else if (h.indexOf(w) !== -1) n += w === 'artikel' || w === 'art' ? 0.1 : 1;
      });
      if (n > top) { top = n; best = i; }
    });
    return top >= 1 ? { i: best, exact: top >= 3 } : null;
  }

  // Elk woord moet ergens voorkomen; titel weegt het zwaarst.
  function search(data, q) {
    var words = terms(q);
    if (!words.length) return [];
    var out = [];
    data.articles.forEach(function (a) {
      var score = 0, hit = null;
      for (var k = 0; k < words.length; k++) {
        var w = words[k], s = 0;
        if (a._t.indexOf(w) === 0) s += 100;
        else if (wordStart(a._t, w)) s += 60;
        else if (a._t.indexOf(w) !== -1) s += 30;
        for (var j = 0; j < a._h.length; j++) {
          if (a._h[j].indexOf(w) !== -1) { s += wordStart(a._h[j], w) ? 18 : 10; if (!hit) hit = a.headings[j]; break; }
        }
        if (a._s.indexOf(w) !== -1) s += wordStart(a._s, w) ? 9 : 5;
        if (a._c.indexOf(w) !== -1) s += 6;
        if (!s) return;
        score += s;
      }
      if (a.source === 'wiki') score += 3;
      score *= weight(a, words);
      var url = a.url;
      if (a.anchors) {
        var b = bestHeading(a, words);
        hit = b ? a.headings[b.i] : null;
        if (b) { url += '#' + a.anchors[b.i]; if (b.exact) score += 200; }
      }
      out.push({ a: a, score: score, hit: hit, url: url });
    });
    out.sort(function (x, y) { return y.score - x.score || x.a.title.localeCompare(y.a.title, 'nl', { numeric: true }); });
    return out;
  }

  // Markeer de zoekwoorden in de (al ge-escapete) tekst, ongevoelig voor accenten.
  function mark(text, q) {
    var words = terms(q).filter(function (w) { return w.length > 1; });
    var n = norm(text);
    if (!words.length || n.length !== text.length) return esc(text);
    var hits = [];
    words.forEach(function (w) {
      var i = n.indexOf(w);
      while (i !== -1) { hits.push([i, i + w.length]); i = n.indexOf(w, i + w.length); }
    });
    if (!hits.length) return esc(text);
    hits.sort(function (x, y) { return x[0] - y[0]; });
    var html = '', pos = 0;
    hits.forEach(function (h) {
      if (h[0] < pos) return;
      html += esc(text.slice(pos, h[0])) + '<mark>' + esc(text.slice(h[0], h[1])) + '</mark>';
      pos = h[1];
    });
    return html + esc(text.slice(pos));
  }

  // ---- Combobox ---------------------------------------------------------------
  var uid = 0;
  function setupSearch(form) {
    var input = form.querySelector('.wiki-q');
    if (!input) return;
    var holder = form.closest('[data-wiki-index]') || form;
    var url = form.getAttribute('data-wiki-index') || holder.getAttribute('data-wiki-index');
    var lang = form.getAttribute('data-wiki-lang') || holder.getAttribute('data-wiki-lang') || 'nl';
    var max = parseInt(form.getAttribute('data-wiki-results') || '8', 10);
    var t = TEXT[lang] || TEXT.nl;
    var id = 'wiki-results-' + (++uid);

    var list = document.createElement('ul');
    list.className = 'wiki-results';
    list.id = id;
    list.setAttribute('role', 'listbox');
    list.setAttribute('aria-label', input.labels && input.labels[0] ? input.labels[0].textContent : 'Results');
    list.hidden = true;
    form.appendChild(list);

    var status = document.createElement('p');
    status.className = 'wiki-sr';
    status.setAttribute('role', 'status');
    status.setAttribute('aria-live', 'polite');
    form.appendChild(status);

    input.setAttribute('role', 'combobox');
    input.setAttribute('aria-autocomplete', 'list');
    input.setAttribute('aria-expanded', 'false');
    input.setAttribute('aria-controls', id);

    var results = [], active = -1, timer = null, lastQ = null;

    function open(on) {
      list.hidden = !on;
      input.setAttribute('aria-expanded', on ? 'true' : 'false');
      if (!on) { active = -1; input.removeAttribute('aria-activedescendant'); }
    }
    function setActive(i) {
      var opts = list.querySelectorAll('[role="option"]');
      if (!opts.length) return;
      active = (i + opts.length) % opts.length;
      for (var k = 0; k < opts.length; k++) opts[k].setAttribute('aria-selected', k === active ? 'true' : 'false');
      input.setAttribute('aria-activedescendant', opts[active].id);
      opts[active].scrollIntoView({ block: 'nearest' });
    }
    // Laatste regel: dezelfde zoekvraag in de volledige tekst van Bbl en Bouwbesluiten.
    function lawRow(q) {
      var u = '/wiki/regelgeving/zoeken/?q=' + encodeURIComponent(q);
      return '<li role="option" class="wiki-r-text" id="' + id + '-law" aria-selected="false" data-url="' + esc(u) + '"><a href="' + esc(u) + '" tabindex="-1">' + esc(t.law(q)) + '</a></li>';
    }
    function render(q) {
      var shown = results.slice(0, max);
      if (!shown.length) {
        list.innerHTML = '<li class="wiki-r-empty">' + esc(t.none) + ' “' + esc(q) + '”</li>' + lawRow(q);
        status.textContent = t.none + ' ' + q;
        open(true);
        return;
      }
      list.innerHTML = shown.map(function (r, i) {
        var a = r.a;
        var snip = r.hit && norm(a.title).indexOf(norm(q).split(/\s+/)[0]) === -1
          ? t.heading + mark(r.hit, q) : mark(a.summary, q);
        return '<li role="option" id="' + id + '-' + i + '" aria-selected="false" data-url="' + esc(r.url) + '">' +
          '<a href="' + esc(r.url) + '" tabindex="-1">' + mark(a.title, q) + (a.lang === 'nl' && lang !== 'nl' ? '<span class="wiki-lang">' + t.dutch + '</span>' : '') + '</a>' +
          '<span class="wiki-r-meta">' + esc(a.group || a.category) + '</span>' +
          '<span class="wiki-r-snip">' + snip + '</span></li>';
      }).join('') + (results.length > max ? '<li class="wiki-r-all" aria-hidden="true">' + esc(t.more(results.length - max)) + '</li>' : '') + lawRow(q);
      status.textContent = t.count(results.length);
      open(true);
      active = -1;
      input.removeAttribute('aria-activedescendant');
    }
    function run() {
      var q = input.value.trim();
      if (!q) { results = []; lastQ = null; open(false); list.innerHTML = ''; return; }
      if (q === lastQ && list.innerHTML) { open(true); return; }
      loadIndex(url).then(function (data) {
        if (input.value.trim() !== q) return;
        lastQ = q;
        results = search(data, q);
        render(q);
      }, function () {
        list.innerHTML = '<li class="wiki-r-empty">' + esc(t.error) + '</li>';
        open(true);
      });
    }
    function go(i) {
      var li = list.querySelectorAll('[role="option"]')[i < 0 ? 0 : i];
      if (li) window.location.href = li.getAttribute('data-url');
    }

    input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(run, 60); });
    input.addEventListener('focus', function () { loadIndex(url); if (input.value.trim()) run(); });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { e.preventDefault(); if (list.hidden) run(); else setActive(active + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); if (!list.hidden) setActive(active - 1); }
      else if (e.key === 'Escape') { if (!list.hidden) { e.preventDefault(); open(false); } else if (input.value) { input.value = ''; } }
      else if (e.key === 'Enter') {
        if (results.length || active >= 0) { e.preventDefault(); go(active); }
      }
    });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (results.length && input.value.trim()) go(active);
      else run();
    });
    list.addEventListener('mousedown', function (e) { e.preventDefault(); });
    list.addEventListener('click', function (e) {
      var li = e.target.closest('[role="option"]');
      if (li) { e.preventDefault(); window.location.href = li.getAttribute('data-url'); }
    });
    list.addEventListener('mousemove', function (e) {
      var li = e.target.closest('[role="option"]');
      if (!li) return;
      var opts = Array.prototype.indexOf.call(list.querySelectorAll('[role="option"]'), li);
      if (opts !== active) setActive(opts);
    });
    document.addEventListener('click', function (e) { if (!form.contains(e.target)) open(false); });
    form.addEventListener('focusout', function (e) { if (!form.contains(e.relatedTarget)) setTimeout(function () { if (!form.contains(document.activeElement)) open(false); }, 0); });

    return { input: input, run: run, url: url, lang: lang };
  }

  var searches = [];
  Array.prototype.forEach.call(document.querySelectorAll('form.wiki-search'), function (f) {
    var s = setupSearch(f);
    if (s) searches.push(s);
  });

  // "/" springt naar het zoekveld, zoals in de meeste wiki's.
  document.addEventListener('keydown', function (e) {
    if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey) return;
    var tag = (document.activeElement && document.activeElement.tagName) || '';
    if (/INPUT|TEXTAREA|SELECT/.test(tag) || (document.activeElement && document.activeElement.isContentEditable)) return;
    if (searches[0]) { e.preventDefault(); searches[0].input.focus(); }
  });

  // ---- Actieve kop in de inhoudsopgave -----------------------------------------
  var toc = document.querySelector('.wk-toc');
  if (toc && 'IntersectionObserver' in window) {
    var links = {};
    Array.prototype.forEach.call(toc.querySelectorAll('a[href^="#"]'), function (a) {
      try { links[decodeURIComponent(a.getAttribute('href').slice(1))] = a; } catch (e) { /* ongeldig anker */ }
    });
    var targets = Object.keys(links).map(function (k) { return document.getElementById(k); }).filter(Boolean);
    var visible = {};
    var current = null;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { visible[en.target.id] = en.isIntersecting; });
      var first = null;
      for (var i = 0; i < targets.length; i++) { if (visible[targets[i].id]) { first = targets[i].id; break; } }
      if (!first) return;
      if (current) current.removeAttribute('aria-current');
      current = links[first];
      current.setAttribute('aria-current', 'true');
    }, { rootMargin: '-120px 0px -55% 0px' });
    targets.forEach(function (el) { io.observe(el); });
  }

  // ---- Startpagina: tabs, feit van de dag, rij recent ---------------------------
  var each = function (sel, fn, ctx) { Array.prototype.forEach.call((ctx || document).querySelectorAll(sel), fn); };

  // Uitgelicht: zonder JavaScript staat alleen het eerste artikel er; met JavaScript
  // komen de tabs erbij (pijltjes, Home en End wisselen, Tab gaat naar het paneel).
  each('[data-wiki-feat]', function (box) {
    var list = box.querySelector('[role="tablist"]');
    if (!list) return;
    var tabs = Array.prototype.slice.call(list.querySelectorAll('[role="tab"]'));
    var panels = tabs.map(function (t) { return document.getElementById(t.getAttribute('aria-controls')); });
    if (tabs.length < 2 || panels.some(function (p) { return !p; })) return;
    panels.forEach(function (p, i) { p.setAttribute('role', 'tabpanel'); p.setAttribute('aria-labelledby', tabs[i].id); });
    function select(i, focus) {
      tabs.forEach(function (t, k) {
        t.setAttribute('aria-selected', k === i ? 'true' : 'false');
        t.tabIndex = k === i ? 0 : -1;
        panels[k].hidden = k !== i;
      });
      if (focus) tabs[i].focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(i); });
      t.addEventListener('keydown', function (e) {
        var n = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
        if (n === undefined) return;
        e.preventDefault();
        select((n + tabs.length) % tabs.length, true);
      });
    });
    list.hidden = false;
  });

  // Wist je dat: elke dag het volgende feit.
  each('[data-wiki-facts]', function (box) {
    var facts = box.querySelectorAll('p');
    if (facts.length < 2) return;
    var d = new Date();
    var day = Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000);
    Array.prototype.forEach.call(facts, function (p, i) { p.hidden = i !== day % facts.length; });
  });

  // Recent bijgewerkt: knoppen vorige en volgende voor de rij.
  each('[data-wiki-row]', function (box) {
    var row = box.querySelector('ol, ul');
    var nav = box.querySelector('.wiki-row-nav');
    if (!row || !nav) return;
    var btns = nav.querySelectorAll('button');
    function state() {
      var max = row.scrollWidth - row.clientWidth;
      nav.hidden = max <= 4;
      Array.prototype.forEach.call(btns, function (b) {
        b.disabled = +b.getAttribute('data-dir') < 0 ? row.scrollLeft <= 2 : row.scrollLeft >= max - 2;
      });
    }
    Array.prototype.forEach.call(btns, function (b) {
      b.addEventListener('click', function () { row.scrollLeft += +b.getAttribute('data-dir') * row.clientWidth * 0.9; });
    });
    row.addEventListener('scroll', state, { passive: true });
    window.addEventListener('resize', state);
    state();
  });

  // ---- Startpagina -----------------------------------------------------------------
  var home = document.querySelector('.wiki-search-lg');
  if (!home || !searches.length) return;
  var hs = searches[0];

  // ?q=… (zoekveld in de balk zonder JavaScript, of een gedeelde link)
  try {
    var q = new URLSearchParams(window.location.search).get('q');
    if (q) { hs.input.value = q; hs.input.focus(); hs.run(); }
  } catch (e) { /* oude browser */ }

  loadIndex(hs.url).then(function (data) {
    // Willekeurig artikel
    Array.prototype.forEach.call(document.querySelectorAll('[data-wiki-random]'), function (a) {
      a.addEventListener('click', function (e) {
        e.preventDefault();
        var pool = data.articles.filter(function (a) { return a.source === 'wiki' || a.source === 'bouwwiki'; });
        window.location.href = pool[Math.floor(Math.random() * pool.length)].url;
      });
    });
  }, function () { /* zonder index blijft de statische versie staan */ });
})();
