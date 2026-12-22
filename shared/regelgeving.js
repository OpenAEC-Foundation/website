// Regelgeving in de wiki (Bbl en Bouwbesluiten): de knop "Kopieer link" bij een
// artikel, het filter op gebruiksfunctie op de tekstpagina's, en de viewer met
// zoeken en categorieën op /wiki/regelgeving/zoeken/. De pagina's en de
// zoekindex (data/regelgeving/<regeling>.zoek.json) komen uit
// scripts/build-regelgeving.js.
(function () {
  'use strict';

  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };
  var params = function () { return new URLSearchParams(window.location.search); };
  var esc = function (s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };

  // ---- Kopieer link ---------------------------------------------------------
  document.addEventListener('click', function (e) {
    var btn = e.target.closest && e.target.closest('[data-rg-copy]');
    if (!btn) return;
    var url = window.location.origin + window.location.pathname + '#' + btn.getAttribute('data-rg-copy');
    var done = function (ok) {
      var old = btn.getAttribute('data-rg-label') || btn.textContent;
      btn.setAttribute('data-rg-label', old);
      btn.textContent = ok ? 'Link gekopieerd' : 'Kopiëren lukt niet';
      btn.classList.toggle('is-done', ok);
      window.setTimeout(function () { btn.textContent = old; btn.classList.remove('is-done'); }, 1800);
    };
    var fallback = function () {
      var ta = document.createElement('textarea');
      ta.value = url; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (err) { ok = false; }
      document.body.removeChild(ta);
      done(ok);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(function () { done(true); }, fallback);
    else fallback();
  });

  // ---- Smal of breed ----------------------------------------------------------
  // De keuze geldt voor alle regelgevingspagina's. Een regel in de kop van de
  // pagina zet de klasse al voor het tekenen, zodat de tekst niet verspringt.
  var widthBox = document.querySelector('.rg-width');
  if (widthBox) (function () {
    var root = document.documentElement;
    var buttons = widthBox.querySelectorAll('[data-rg-width]');
    var show = function () {
      var wideNow = root.classList.contains('rg-breed');
      each(buttons, function (b) { b.setAttribute('aria-pressed', String((b.getAttribute('data-rg-width') === 'breed') === wideNow)); });
    };
    // Het artikel dat bovenaan in beeld is, blijft op zijn plek als de breedte verandert.
    var anchor = function () {
      var line = widthBox.getBoundingClientRect().bottom, list = document.querySelectorAll('.rg-art');
      for (var i = 0; i < list.length; i++) { var r = list[i].getBoundingClientRect(); if (r.bottom > Math.max(line, 130)) return [list[i], r.top]; }
      return null;
    };
    each(buttons, function (b) {
      b.addEventListener('click', function () {
        var keep = window.scrollY > 0 ? anchor() : null;
        var on = b.getAttribute('data-rg-width') === 'breed';
        root.classList.toggle('rg-breed', on);
        try { localStorage.setItem('openaec-rg-breed', on ? '1' : '0'); } catch (e) { /* zonder opslag geldt de keuze alleen hier */ }
        show();
        if (keep) window.scrollBy(0, keep[0].getBoundingClientRect().top - keep[1]);
      });
    });
    widthBox.hidden = false;
    show();
  })();

  // ---- Inhoudsopgave links ----------------------------------------------------
  // Op een smal scherm dicht; op een breed scherm loopt de markering mee met het
  // artikel dat in beeld is en blijft die regel zichtbaar in de kolom.
  var nav = document.querySelector('[data-rg-nav]');
  if (nav) (function () {
    var side = nav.closest('.rg-side');
    var wide = window.matchMedia('(min-width: 769px)');
    var fold = function () { nav.open = wide.matches; };
    fold();
    if (wide.addEventListener) wide.addEventListener('change', fold);
    var reveal = function (a, center) {
      if (!wide.matches) return;
      var box = side.getBoundingClientRect(), r = a.getBoundingClientRect();
      if (!r.height) return;
      if (center || r.top < box.top + 50 || r.bottom > box.bottom - 30) side.scrollTop += r.top - box.top - box.height / 3;
    };
    var here = nav.querySelector('[aria-current]');
    if (here) reveal(here, true);
    var links = [];
    each(nav.querySelectorAll('.rg-nav-art a'), function (a) {
      var el = document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)));
      if (el) links.push({ a: a, el: el });
    });
    var active = null, waiting = false;
    var spy = function () {
      waiting = false;
      var hit = null;
      for (var i = 0; i < links.length; i++) {
        var r = links[i].el.getBoundingClientRect();
        if (!r.height) continue;
        if (r.top > 190) break;
        hit = links[i];
      }
      if (hit === active) return;
      if (active) active.a.classList.remove('is-active');
      active = hit;
      if (hit) { hit.a.classList.add('is-active'); reveal(hit.a); }
    };
    if (links.length) {
      window.addEventListener('scroll', function () { if (!waiting) { waiting = true; window.requestAnimationFrame(spy); } }, { passive: true });
      spy();
    }
    nav.addEventListener('click', function (e) { if (!wide.matches && e.target.closest('a[href^="#"]')) nav.open = false; });
  })();

  // ---- Filter op gebruiksfunctie op een tekstpagina -------------------------
  var GF = ['woonfunctie', 'bijeenkomstfunctie', 'celfunctie', 'gezondheidszorgfunctie', 'industriefunctie', 'kantoorfunctie', 'logiesfunctie', 'onderwijsfunctie', 'sportfunctie', 'winkelfunctie', 'overige-gebruiksfunctie', 'bouwwerk-geen-gebouw'];
  var text = document.querySelector('[data-rg-text]');
  var select = document.querySelector('[data-rg-gf]');
  var currentGf = '';

  function applyPageFilter(id) {
    currentGf = GF.indexOf(id) >= 0 ? id : '';
    var bit = currentGf ? 1 << GF.indexOf(currentGf) : 0;
    var hiddenArts = 0, hiddenLeden = 0, unknown = 0, shownArts = 0;
    each(text.querySelectorAll('.rg-art'), function (art) {
      var mask = art.getAttribute('data-gf');
      var steering = art.hasAttribute('data-st');
      var hide = bit && mask !== null && !(+mask & bit);
      var unk = bit && mask === null && !steering;
      art.classList.toggle('rg-hide', !!hide);
      art.classList.toggle('rg-unk', !!unk);
      if (unk) art.setAttribute('title', 'Niet aangestuurd: voor dit artikel is niet afgeleid voor welke gebruiksfuncties het geldt.');
      else art.removeAttribute('title');
      if (hide) hiddenArts++; else shownArts++;
      if (unk) unknown++;
      each(art.querySelectorAll('.rg-lid'), function (lid) {
        var lm = lid.getAttribute('data-gf');
        var off = bit && !hide && lm !== null && !(+lm & bit);
        lid.classList.toggle('rg-hide', !!off);
        lid.classList.toggle('rg-unk', !!(bit && !hide && mask !== null && lm === null));
        if (off) hiddenLeden++;
      });
    });
    // Een afdeling of paragraaf waarvan niets overblijft, verdwijnt mee.
    each(text.querySelectorAll('.rg-sec'), function (sec) {
      var arts = sec.querySelectorAll('.rg-art');
      var left = sec.querySelectorAll('.rg-art:not(.rg-hide)');
      sec.classList.toggle('rg-hide', !!bit && arts.length > 0 && left.length === 0);
    });
    each(document.querySelectorAll('.rg-toc a[href^="#"]'), function (a) {
      var target = document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)));
      a.closest('li').classList.toggle('rg-hide', !!(target && target.classList.contains('rg-hide')));
    });
    var note = document.querySelector('[data-rg-gf-note]');
    if (note) {
      note.hidden = !bit;
      if (bit) {
        note.textContent = hiddenArts + (hiddenArts === 1 ? ' artikel en ' : ' artikelen en ') + hiddenLeden + (hiddenLeden === 1 ? ' lid' : ' leden')
          + ' verborgen, volgens ' + (select && select.getAttribute('data-rg-bron') === 'structuur' ? 'de indeling in hoofdstukken van dit besluit.' : 'de aansturingstabellen.')
          + (shownArts === 0 ? ' Op deze pagina geldt niets voor deze gebruiksfunctie.' : '') + (unknown ? ' ' + unknown + (unknown === 1 ? ' artikel staat' : ' artikelen staan') + ' in geen tabel (gemarkeerd met ?): daarvoor is niets afgeleid.' : '');
      }
    }
    if (select && select.value !== currentGf) select.value = currentGf;
    var p = params();
    if (currentGf) p.set('gf', currentGf); else p.delete('gf');
    var qs = p.toString();
    try { window.history.replaceState(null, '', window.location.pathname + (qs ? '?' + qs : '') + window.location.hash); } catch (err) { /* file:// */ }
    // Een artikel waar een link direct naar wijst, blijft altijd zichtbaar.
    var id = '';
    try { id = decodeURIComponent(window.location.hash.slice(1)); } catch (err) { id = ''; }
    var el = id && document.getElementById(id);
    for (var n = el; n && n !== text; n = n.parentNode) if (n.classList) n.classList.remove('rg-hide');
  }

  if (text) {
    var first = (params().get('gf') || '').split(',')[0];
    if (select) select.addEventListener('change', function () { applyPageFilter(select.value); });
    if (first && text.querySelector('[data-gf]')) applyPageFilter(first);
    // De keuze gaat mee naar de volgende pagina van dezelfde regeling.
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href^="/wiki/regelgeving/"]');
      if (!a || !currentGf) return;
      var url = new URL(a.href);
      if (/\/zoeken\/$/.test(url.pathname)) return;
      url.searchParams.set('gf', currentGf);
      a.href = url.pathname + url.search + url.hash;
    });
  }

  // ---- Viewer ---------------------------------------------------------------
  var viewer = document.getElementById('rg-viewer');
  if (!viewer) return;
  var cfg = JSON.parse(document.getElementById('rg-config').textContent);
  var cats = cfg.categorieen;
  var ids = function (list) { return list.map(function (x) { return x.id; }); };
  var KEYS = { gf: ids(cats.gebruiksfunctie), sb: ids(cats.soortBouwen), th: ids(cats.thema) };
  var NAMES = { gf: cats.gebruiksfunctie, sb: cats.soortBouwen, th: cats.thema };
  var PAGE = 40;

  var input = document.getElementById('rg-q');
  var statusEl = document.getElementById('rg-status');
  var listEl = document.getElementById('rg-list');
  var onbEl = document.getElementById('rg-onb');
  var state = { q: '', r: [], gf: [], sb: [], th: [], onb: true, shown: PAGE };
  var indexes = {};       // slug -> index, or a promise while loading
  var failed = {};

  var norm = function (s) {
    var out = '';
    for (var i = 0; i < s.length; i++) {
      var c = s[i].normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
      out += c.length === 1 ? c : (c[0] || ' ');
    }
    return out;
  };

  function readUrl() {
    var p = params();
    var list = function (name, allowed) {
      var out = [];
      p.getAll(name).join(',').split(',').forEach(function (v) { if (allowed.indexOf(v) >= 0 && out.indexOf(v) < 0) out.push(v); });
      return out;
    };
    state.q = p.get('q') || '';
    state.r = list('r', cfg.regelingen.map(function (r) { return r.slug; }));
    if (!state.r.length) state.r = [cfg.regelingen[0].slug];
    state.gf = list('gf', KEYS.gf);
    state.sb = list('sb', KEYS.sb);
    state.th = list('th', KEYS.th);
    state.onb = p.get('onb') !== '0';
  }

  function writeUrl() {
    var p = new URLSearchParams();
    if (state.q.trim()) p.set('q', state.q.trim());
    p.set('r', state.r.join(','));
    ['gf', 'sb', 'th'].forEach(function (k) { if (state[k].length) p.set(k, state[k].join(',')); });
    if (!state.onb) p.set('onb', '0');
    try { window.history.replaceState(null, '', window.location.pathname + '?' + p.toString().replace(/%2C/g, ',')); } catch (err) { /* file:// */ }
  }

  function syncControls() {
    input.value = state.q;
    each(viewer.querySelectorAll('input[name="r"]'), function (box) { box.checked = state.r.indexOf(box.value) >= 0; });
    ['gf', 'sb', 'th'].forEach(function (k) {
      each(viewer.querySelectorAll('[data-rg-' + k + ']'), function (chip) {
        chip.setAttribute('aria-pressed', state[k].indexOf(chip.getAttribute('data-rg-' + k)) >= 0 ? 'true' : 'false');
      });
    });
    onbEl.checked = state.onb;
  }

  function load(slug) {
    if (indexes[slug]) return Promise.resolve(indexes[slug]);
    var reg = cfg.regelingen.filter(function (r) { return r.slug === slug; })[0];
    indexes[slug] = fetch(reg.index).then(function (res) {
      if (!res.ok) throw new Error('HTTP ' + res.status);
      return res.json();
    }).then(function (data) {
      data.items.forEach(function (it) {
        it.nn = norm(it.n);
        it.tn = norm(it.t);
        it.ln = it.l.map(function (l) { return norm(l[1]); });
      });
      indexes[slug] = data;
      return data;
    }).catch(function (err) {
      delete indexes[slug];
      failed[slug] = true;
      throw err;
    });
    return indexes[slug];
  }

  var maskOf = function (key) { return state[key].reduce(function (m, id) { return m | (1 << KEYS[key].indexOf(id)); }, 0); };

  function terms() {
    var out = [];
    var q = norm(state.q).replace(/\bart(ikel)?\.?\s+(?=\d)/g, '');
    q.replace(/"([^"]+)"|(\S+)/g, function (m, phrase, word) {
      var t = (phrase || word || '').replace(/^[.,;:]+|[,;:]+$/g, '').trim();
      if (t) out.push(t);
      return m;
    });
    return out;
  }

  /** Test one item against the filters and the query. Returns null or what to show. */
  function match(it, f, ts) {
    var note = [];
    if (it.k !== 'a') {
      if (f.gf || f.sb || f.th) return null;          // begrippen en bijlagen hebben geen categorie
    } else {
      if (f.sb) { if (!it.s) { if (!state.onb) return null; note.push('soort bouwen niet afgeleid'); } else if (!(it.s & f.sb)) return null; }
      if (f.th) { if (!it.th) { if (!state.onb) return null; note.push('thema niet afgeleid'); } else if (!(it.th & f.th)) return null; }
      if (f.gf && !it.st) { if (it.gf < 0) { if (!state.onb) return null; } else if (!(it.gf & f.gf)) return null; }
    }
    var leden = [];
    var hidden = 0;
    for (var i = 0; i < it.l.length; i++) {
      var m = it.l[i][2];
      if (f.gf && it.k === 'a' && !it.st && it.gf >= 0) {
        if (m >= 0 && !(m & f.gf)) { hidden++; continue; }
      }
      leden.push(i);
    }
    var exact = false;
    if (ts.length) {
      var all = ts.every(function (t) {
        if (it.nn === t) { exact = true; return true; }
        if (it.tn.indexOf(t) >= 0) return true;
        return leden.some(function (i) { return it.ln[i].indexOf(t) >= 0; });
      });
      if (!all) return null;
    }
    return { it: it, leden: leden, hidden: hidden, note: note, exact: exact && ts.length === 1 };
  }

  function highlight(s, ts) {
    if (!ts.length) return esc(s);
    var n = norm(s);
    var marks = [];
    ts.forEach(function (t) {
      var from = 0, at;
      while ((at = n.indexOf(t, from)) >= 0) { marks.push([at, at + t.length]); from = at + t.length; }
    });
    if (!marks.length) return esc(s);
    marks.sort(function (a, b) { return a[0] - b[0]; });
    var out = '', pos = 0;
    marks.forEach(function (m) {
      if (m[0] < pos) { if (m[1] <= pos) return; m[0] = pos; }
      out += esc(s.slice(pos, m[0])) + '<mark>' + esc(s.slice(m[0], m[1])) + '</mark>';
      pos = m[1];
    });
    return out + esc(s.slice(pos));
  }

  function hitHtml(hit, data, f, ts) {
    var it = hit.it;
    var qs = state.gf.length === 1 && it.k === 'a' ? '?gf=' + state.gf[0] : '';
    var href = data.basis + data.paginas[it.p] + '/' + qs + (it.a ? '#' + it.a : '');
    var head = it.k === 'a' ? 'Artikel ' + it.n + (it.t ? ' ' + it.t : '') : it.t;
    var tags = '';
    if (it.k === 'b') tags += '<span class="rg-tag">begrip</span>';
    if (it.x) tags += '<span class="rg-tag rg-tag-q">' + (it.x === 'vervallen' ? 'vervallen' : 'nog niet in werking') + '</span>';
    if (it.st) tags += '<span class="rg-tag">aansturingsartikel</span>';
    if (it.k === 'a') {
      NAMES.sb.forEach(function (s, i) { if (it.s & (1 << i)) tags += '<span class="rg-tag">' + esc(s.naam.toLowerCase()) + '</span>'; });
      NAMES.th.forEach(function (s, i) { if (it.th & (1 << i)) tags += '<span class="rg-tag">' + esc(s.naam.toLowerCase()) + '</span>'; });
      var unkGf = f.gf && !it.st && it.gf < 0;
      if (unkGf || hit.note.length) {
        var why = (unkGf ? ['dit artikel staat in geen aansturingstabel: niet afgeleid voor welke gebruiksfuncties het geldt'] : []).concat(hit.note);
        tags += '<span class="rg-tag rg-tag-q" title="' + esc(why.join('; ')) + '">' + (unkGf ? 'niet aangestuurd' : 'niet ingedeeld') + '</span>';
      }
    }
    var show = hit.leden;
    var more = 0;
    if (ts.length) {
      var hits = show.filter(function (i) { return ts.some(function (t) { return it.ln[i].indexOf(t) >= 0; }); });
      if (hits.length) { more = show.length - hits.length; show = hits; }
      else { more = Math.max(0, show.length - 2); show = show.slice(0, 2); }
    } else if (show.length > 6) { more = show.length - 6; show = show.slice(0, 6); }
    var body = show.map(function (i) {
      var l = it.l[i];
      var txt = l[1];
      if (!ts.length && txt.length > 700) txt = txt.slice(0, 700) + ' …';
      var part = '';
      if (f.gf && it.d) {
        var d = it.d[l[0]] || it.d['*'];
        if (d) d.forEach(function (p) { if (f.gf & (1 << p[0])) part += ' <span class="rg-tag rg-tag-part">' + esc(NAMES.gf[p[0]].naam.toLowerCase() + ' alleen: ' + p[1]) + '</span>'; });
      }
      var unk = f.gf && it.k === 'a' && !it.st && it.gf >= 0 && l[2] < 0 ? ' <span class="rg-tag rg-tag-q">lid niet aangestuurd</span>' : '';
      return '<div class="rg-hit-l"><span>' + esc(l[0]) + '</span><div>' + highlight(txt, ts) + part + unk + '</div></div>';
    }).join('');
    var tail = [];
    if (more) tail.push(more + (more === 1 ? ' ander lid' : ' andere leden') + ' op de pagina');
    if (hit.hidden) tail.push(hit.hidden + (hit.hidden === 1 ? ' lid geldt' : ' leden gelden') + ' niet voor deze gebruiksfunctie');
    return '<article class="rg-hit"><h4 class="rg-hit-h"><a href="' + esc(href) + '">' + highlight(head, ts) + '</a>' + tags + '</h4>'
      + (it.c ? '<p class="rg-hit-c">' + esc(it.c) + (it.br && f.gf ? ' · gebruiksfunctie volgens ' + esc(it.br.replace(/^Tabel/, 'tabel')) : '') + '</p>' : '')
      + body + (tail.length ? '<p class="rg-hit-more">' + esc(tail.join(' · ')) + '</p>' : '') + '</article>';
  }

  var renderSeq = 0;
  function render() {
    var seq = ++renderSeq;
    var pending = state.r.filter(function (s) { return !indexes[s] || typeof indexes[s].then === 'function'; });
    if (pending.length) {
      statusEl.textContent = 'Zoekindex laden…';
      Promise.all(pending.map(function (s) { return load(s).catch(function () { return null; }); })).then(function () { if (seq === renderSeq) draw(); });
      return;
    }
    draw();
  }

  function draw() {
    var f = { gf: maskOf('gf'), sb: maskOf('sb'), th: maskOf('th') };
    var ts = terms();
    var active = ts.length || f.gf || f.sb || f.th;
    var html = '';
    var total = 0, budget = state.shown, cut = false, errors = [];
    cfg.regelingen.forEach(function (reg) {
      if (state.r.indexOf(reg.slug) < 0) return;
      var data = indexes[reg.slug];
      if (!data || typeof data.then === 'function') { if (failed[reg.slug]) errors.push(reg.kort); return; }
      var period = reg.status === 'geldend' ? 'geldend' : reg.van.slice(0, 4) + '–' + (reg.tot || '').slice(0, 4);
      if (!active) {
        html += '<h2 class="rg-reg-h">' + esc(reg.titel) + '<small>' + esc(period) + '</small></h2><ul class="rg-plain">'
          + data.groepen.map(function (g) { return '<li><a href="' + esc(data.basis + data.paginas[g.p] + '/') + '">' + esc(g.t) + '</a></li>'; }).join('') + '</ul>';
        return;
      }
      var hits = [];
      data.items.forEach(function (it) { var h = match(it, f, ts); if (h) hits.push(h); });
      total += hits.length;
      if (!hits.length) return;
      var out = '<h2 class="rg-reg-h">' + esc(reg.titel) + '<small>' + esc(period) + ' · ' + hits.length + (hits.length === 1 ? ' resultaat' : ' resultaten') + '</small></h2>';
      var direct = hits.filter(function (h) { return h.exact; });
      direct.forEach(function (h) { if (budget > 0) { out += hitHtml(h, data, f, ts); budget--; } else cut = true; });
      var group = -2;
      var counts = {};
      hits.forEach(function (h) { if (!h.exact) counts[h.it.g] = (counts[h.it.g] || 0) + 1; });
      hits.forEach(function (h) {
        if (h.exact) return;
        if (budget <= 0) { cut = true; return; }
        if (h.it.g !== group) {
          group = h.it.g;
          var g = data.groepen[group];
          out += '<h3 class="rg-grp-h">' + esc(g ? g.t : 'Overig') + '<small>' + counts[group] + '</small></h3>';
        }
        out += hitHtml(h, data, f, ts);
        budget--;
      });
      html += out;
    });
    if (!active) {
      statusEl.innerHTML = 'Typ een zoekterm of kies een categorie. <small>Hieronder de hoofdstukken van de gekozen regelingen.</small>';
    } else if (!total) {
      statusEl.textContent = 'Geen artikelen gevonden.';
      html = '<p class="rg-empty">Niets gevonden' + (ts.length ? ' voor <strong>' + esc(state.q) + '</strong>' : '') + ' met deze keuze. Zet een categorie uit, vink een andere regeling aan of probeer een ander woord. Zoeken gaat op delen van woorden: <em>brandcomp</em> vindt ook <em>subbrandcompartiment</em>.</p>';
    } else {
      statusEl.innerHTML = total + (total === 1 ? ' resultaat' : ' resultaten') + (cut ? ' <small>de eerste ' + state.shown + ' staan hieronder</small>' : '');
      if (cut) html += '<button type="button" class="rg-more" id="rg-more">Toon meer resultaten</button>';
    }
    if (errors.length) html = '<p class="rg-empty">De zoekindex van ' + esc(errors.join(', ')) + ' kon niet worden geladen. Probeer het opnieuw.</p>' + html;
    listEl.innerHTML = html;
  }

  function changed() { state.shown = PAGE; writeUrl(); render(); }

  var timer = null;
  input.addEventListener('input', function () {
    window.clearTimeout(timer);
    timer = window.setTimeout(function () { state.q = input.value; changed(); }, 180);
  });
  document.getElementById('rg-panel').addEventListener('submit', function (e) {
    e.preventDefault();
    window.clearTimeout(timer);
    state.q = input.value;
    changed();
  });
  viewer.addEventListener('click', function (e) {
    var chip = e.target.closest && e.target.closest('.rg-chip');
    if (chip) {
      ['gf', 'sb', 'th'].forEach(function (k) {
        var v = chip.getAttribute('data-rg-' + k);
        if (!v) return;
        var at = state[k].indexOf(v);
        if (at >= 0) state[k].splice(at, 1); else state[k].push(v);
        state[k].sort(function (a, b) { return KEYS[k].indexOf(a) - KEYS[k].indexOf(b); });
      });
      syncControls();
      changed();
      return;
    }
    if (e.target.id === 'rg-more') { state.shown += PAGE; draw(); }
    if (e.target.id === 'rg-reset') {
      state.gf = []; state.sb = []; state.th = []; state.onb = true; state.q = '';
      syncControls();
      changed();
      input.focus();
    }
  });
  viewer.addEventListener('change', function (e) {
    if (e.target.name === 'r') {
      var picked = [];
      each(viewer.querySelectorAll('input[name="r"]'), function (box) { if (box.checked) picked.push(box.value); });
      if (!picked.length) { e.target.checked = true; return; }
      state.r = picked;
      changed();
    } else if (e.target === onbEl) { state.onb = onbEl.checked; changed(); }
  });

  readUrl();
  syncControls();
  render();
})();
