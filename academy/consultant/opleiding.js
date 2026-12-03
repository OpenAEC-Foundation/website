/*
 * Academy: opleiding OpenAEC Consultant.
 * - Niveaus (basis, verdieping, expert) per les, onthouden in deze browser.
 * - Voorlezen van de les met de spraak van de browser.
 * - Examen: pas open als het vorige examen gehaald is, op volledig scherm,
 *   meerkeuzevragen worden nagekeken, open antwoorden zijn met de hand getypt
 *   (plakken staat uit) en gaan naar de begeleider.
 * De voortgang staat voorlopig alleen in deze browser (localStorage); later
 * komt die bij het OpenAEC-account.
 */
(function () {
  'use strict';
  var KEY = 'academy-consultant';
  var LV_KEY = 'academy-consultant-niveau';

  function load() { try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; } }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }
  function today() { return new Date().toLocaleDateString('nl-NL', { day: 'numeric', month: 'long', year: 'numeric' }); }

  /* ---------- Niveaus ---------- */
  var bar = document.querySelector('.lv-bar');
  function setLevel(n) {
    document.body.setAttribute('data-lv', String(n));
    try { localStorage.setItem(LV_KEY, String(n)); } catch (e) {}
    document.querySelectorAll('.lv-switch button').forEach(function (b) {
      b.setAttribute('aria-pressed', b.dataset.lv === String(n) ? 'true' : 'false');
    });
  }
  if (bar) {
    var saved = '1';
    try { saved = localStorage.getItem(LV_KEY) || '1'; } catch (e) {}
    setLevel(saved);
    bar.querySelectorAll('.lv-switch button').forEach(function (b) {
      b.addEventListener('click', function () { setLevel(b.dataset.lv); });
    });
  }

  /* ---------- Voorlezen ---------- */
  var readBtn = document.querySelector('[data-read]');
  var synth = window.speechSynthesis;
  if (readBtn && !synth) readBtn.hidden = true;
  if (readBtn && synth) {
    var queue = [], idx = 0, reading = false, voice = null;
    function pickVoice() {
      var vs = synth.getVoices();
      voice = vs.filter(function (v) { return /^nl(-|_)/i.test(v.lang); })[0] || null;
    }
    pickVoice();
    if (synth.onvoiceschanged !== undefined) synth.onvoiceschanged = pickVoice;
    function visible(el) { return !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length); }
    function collect() {
      var nodes = document.querySelectorAll('.cu-lesson[data-readable] h2, .cu-lesson[data-readable] h3, .cu-lesson[data-readable] h4, .cu-lesson[data-readable] p, .cu-lesson[data-readable] li, .cu-lesson[data-readable] dt, .cu-lesson[data-readable] dd, .cu-lesson[data-readable] figcaption');
      return Array.prototype.filter.call(nodes, function (n) {
        return visible(n) && n.textContent.trim() && !n.closest('li li') && !(n.tagName === 'P' && n.closest('li'));
      });
    }
    // Uitspraak: afkortingen zo schrijven dat de Nederlandse stem ze goed zegt.
    var SAY = [
      [/OpenAEC/g, 'Open A EE Cee'],
      [/\bAEC\b/g, 'A EE Cee'],
      [/\bIT\b/g, 'Itee']
    ];
    function speakable(text) {
      var t = text.replace(/\s+/g, ' ').trim();
      SAY.forEach(function (r) { t = t.replace(r[0], r[1]); });
      return t;
    }
    function clearMark() { document.querySelectorAll('.rd-now').forEach(function (n) { n.classList.remove('rd-now'); }); }
    function stop() {
      reading = false; synth.cancel(); clearMark();
      readBtn.setAttribute('aria-pressed', 'false');
      readBtn.querySelector('span').textContent = 'Lees voor';
    }
    function next() {
      if (!reading || idx >= queue.length) { stop(); return; }
      var el = queue[idx++];
      clearMark(); el.classList.add('rd-now');
      if (el.getBoundingClientRect().top > window.innerHeight * 0.75 || el.getBoundingClientRect().top < 80) {
        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
      var u = new SpeechSynthesisUtterance(speakable(el.textContent));
      u.lang = 'nl-NL'; if (voice) u.voice = voice; u.rate = 1;
      u.onend = next; u.onerror = next;
      synth.speak(u);
    }
    readBtn.addEventListener('click', function () {
      if (reading) { stop(); return; }
      queue = collect(); idx = 0; reading = true;
      readBtn.setAttribute('aria-pressed', 'true');
      readBtn.querySelector('span').textContent = 'Stop met voorlezen';
      next();
    });
    window.addEventListener('beforeunload', function () { synth.cancel(); });
  }

  /* ---------- Afvinklijsten ---------- */
  document.querySelectorAll('.cu-check[data-check]').forEach(function (box) {
    var key = 'academy-' + box.dataset.check;
    var inputs = Array.prototype.slice.call(box.querySelectorAll('input[type=checkbox]'));
    var score = box.querySelector('.cu-check-score');
    var got = [];
    try { got = JSON.parse(localStorage.getItem(key) || '[]'); } catch (e) {}
    inputs.forEach(function (inp, i) { inp.checked = got.indexOf(i) !== -1; });
    function update() {
      var on = inputs.map(function (inp, i) { return inp.checked ? i : -1; }).filter(function (i) { return i >= 0; });
      try { localStorage.setItem(key, JSON.stringify(on)); } catch (e) {}
      if (score) score.textContent = on.length === inputs.length ? 'Alles afgevinkt.' : on.length + ' van de ' + inputs.length + ' stappen afgevinkt.';
    }
    inputs.forEach(function (inp) { inp.addEventListener('change', update); });
    update();
  });

  /* ---------- Antwoordvolgorde schudden ---------- */
  function shuffle(fs) {
    var labels = Array.prototype.slice.call(fs.querySelectorAll(':scope > label'));
    if (labels.length < 2) return;
    var anchor = labels[labels.length - 1].nextSibling;
    for (var i = labels.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = labels[i]; labels[i] = labels[j]; labels[j] = t; }
    labels.forEach(function (l) { fs.insertBefore(l, anchor); });
  }

  /* ---------- Examen ---------- */
  document.querySelectorAll('.ex[data-exam]').forEach(function (ex) {
    var id = ex.dataset.exam;
    var prev = ex.dataset.prev || '';
    var pass = parseFloat(ex.dataset.pass || '0.75');
    var lock = ex.querySelector('.ex-locked');
    var start = ex.querySelector('.ex-start');
    var form = ex.querySelector('form.ex-form');
    var done = ex.querySelector('.ex-done');
    var warn = ex.querySelector('.ex-warn');
    var nameIn = ex.querySelector('.ex-start input');
    var incidents = 0, running = false;

    ex.querySelectorAll('.pq-q').forEach(shuffle);
    ex.querySelectorAll('textarea').forEach(function (ta) {
      ta.setAttribute('autocomplete', 'off'); ta.setAttribute('spellcheck', 'false');
      ['paste', 'drop'].forEach(function (evName) {
        ta.addEventListener(evName, function (e) { e.preventDefault(); if (warn) warn.textContent = 'Plakken kan niet in het examen: typ je antwoord zelf.'; });
      });
    });

    function render() {
      var s = load();
      var open = !prev || (s[prev] && s[prev].passed);
      if (lock) {
        lock.hidden = !!open;
      }
      if (start) start.hidden = !open || running;
      if (nameIn && s.naam && !nameIn.value) nameIn.value = s.naam;
      if (done && s[id] && !running) {
        done.hidden = false;
        done.querySelector('[data-result]').textContent = 'Gemaakt op ' + s[id].date + ': ' + s[id].score + ' van de ' + s[id].total + ' meerkeuzevragen goed. ' +
          (s[id].passed ? 'Gehaald.' : 'Nog niet gehaald: lees de les nog eens en doe het examen opnieuw.') +
          (s[id].incidents ? ' Tijdens het examen is ' + s[id].incidents + ' keer het volledige scherm verlaten.' : '');
      }
    }

    function onLeave() {
      if (!running) return;
      if (!document.fullscreenElement || document.hidden) {
        incidents++;
        if (warn) warn.textContent = 'Je hebt het examenscherm verlaten (' + incidents + 'x). Dit wordt gemeld aan de begeleider.';
      }
    }
    document.addEventListener('fullscreenchange', onLeave);
    document.addEventListener('visibilitychange', onLeave);

    var startBtn = start && start.querySelector('button');
    if (startBtn) startBtn.addEventListener('click', function () {
      var name = nameIn ? nameIn.value.trim() : '';
      if (!name) { nameIn.focus(); return; }
      var s = load(); s.naam = name; save(s);
      running = true; incidents = 0;
      start.hidden = true; if (done) done.hidden = true;
      form.hidden = false; form.reset();
      if (warn) warn.textContent = '';
      if (ex.requestFullscreen) ex.requestFullscreen().catch(function () {});
      ex.scrollTop = 0;
    });

    if (form) form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var qs = Array.prototype.slice.call(form.querySelectorAll('.pq-q'));
      var empty = Array.prototype.slice.call(form.querySelectorAll('.ex-open textarea')).filter(function (t) { return t.value.trim().length < 20; });
      if (empty.length) { empty[0].focus(); if (warn) warn.textContent = 'Beantwoord elke open vraag in een paar zinnen.'; return; }
      var good = 0;
      qs.forEach(function (q) { var p = q.querySelector('input:checked'); if (p && p.value === q.dataset.answer) good++; });
      var passed = good / qs.length >= pass;
      var open = Array.prototype.slice.call(form.querySelectorAll('.ex-open')).map(function (o) {
        return { vraag: o.querySelector('label').textContent.trim(), antwoord: o.querySelector('textarea').value.trim() };
      });
      var s = load();
      var keep = s[id] && s[id].passed;
      s[id] = { score: good, total: qs.length, passed: passed || !!keep, date: today(), incidents: incidents, open: open };
      save(s);
      running = false;
      form.hidden = true;
      if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(function () {});
      render();
      document.dispatchEvent(new CustomEvent('opleiding:update'));
      if (done) done.scrollIntoView({ behavior: 'smooth', block: 'center' });
    });

    var dl = ex.querySelector('[data-download]');
    if (dl) dl.addEventListener('click', function () {
      var s = load(), r = s[id]; if (!r) return;
      var txt = 'Examen ' + (document.title.split(' — ')[0]) + '\nNaam: ' + (s.naam || '') + '\nDatum: ' + r.date + '\nMeerkeuze: ' + r.score + ' van ' + r.total + '\nScherm verlaten: ' + (r.incidents || 0) + 'x\n\n';
      (r.open || []).forEach(function (o, i) { txt += (i + 1) + '. ' + o.vraag + '\n' + o.antwoord + '\n\n'; });
      var a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([txt], { type: 'text/plain;charset=utf-8' }));
      a.download = 'examen-' + id + '-' + (s.naam || 'cursist').toLowerCase().replace(/[^a-z0-9]+/g, '-') + '.txt';
      a.click();
    });

    var retry = ex.querySelector('[data-retry]');
    if (retry) retry.addEventListener('click', function () {
      if (done) done.hidden = true;
      if (start) { start.hidden = false; start.scrollIntoView({ behavior: 'smooth', block: 'center' }); }
    });

    if (form) form.hidden = true;
    render();
    if (done && !done.hidden && start) start.hidden = true;
  });

  /* ---------- Opleidingspagina: status per dag ---------- */
  function renderRoute() {
    var s = load();
    document.querySelectorAll('.pr-step[data-step]').forEach(function (el) {
      var st = s[el.dataset.step], lab = el.querySelector('.pr-status');
      el.classList.toggle('is-done', !!(st && st.passed));
      if (!lab || el.classList.contains('is-soon')) return;
      lab.textContent = st ? (st.passed ? 'Gehaald · ' + st.score + '/' + st.total : 'Examen: ' + st.score + '/' + st.total) : 'Nog niet gedaan';
    });
    var count = document.querySelector('[data-route-count]');
    if (count) {
      var ids = Array.prototype.map.call(document.querySelectorAll('.pr-step[data-step]'), function (el) { return el.dataset.step; });
      var n = ids.filter(function (x) { return s[x] && s[x].passed; }).length;
      count.textContent = n + ' van de ' + ids.length + ' examens gehaald.';
    }
  }
  renderRoute();
  document.addEventListener('opleiding:update', renderRoute);

  var reset = document.querySelector('[data-route-reset]');
  if (reset) reset.addEventListener('click', function () {
    if (!window.confirm('Je voortgang in deze opleiding wissen? Dit kan niet ongedaan worden gemaakt.')) return;
    try { localStorage.removeItem(KEY); } catch (e) {}
    renderRoute();
  });
})();
