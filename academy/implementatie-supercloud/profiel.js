/*
 * Academy-profiel Implementatie SuperCloud.
 * Houdt de voortgang bij in localStorage (alleen in deze browser), beoordeelt
 * de toetsen en maakt na de eindtoets een certificaat om te printen.
 * Er gaat niets naar een server: het certificaat is een eigen verklaring.
 */
(function () {
  'use strict';
  var KEY = 'academy-supercloud';
  var STEPS = ['basis', 'omgeving-inrichten', 'erp-inrichten', 'hosting-en-beheer'];

  function load() {
    try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; }
  }
  function save(state) {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
  }
  function today() {
    return new Date().toLocaleDateString('nl-NL', { day: 'numeric', month: 'long', year: 'numeric' });
  }
  function allStepsDone(state) {
    return STEPS.every(function (s) { return state[s] && state[s].passed; });
  }

  // Toetsen: <form class="pq" data-quiz="<stap>" data-pass="0.75">
  document.querySelectorAll('form.pq').forEach(function (form) {
    var id = form.dataset.quiz;
    var pass = parseFloat(form.dataset.pass || '0.75');
    var questions = Array.prototype.slice.call(form.querySelectorAll('.pq-q'));
    var result = form.querySelector('.pq-result');
    var state = load();
    if (state[id] && result) {
      result.textContent = 'Eerder gemaakt op ' + state[id].date + ': ' + state[id].score + ' van de ' + state[id].total + (state[id].passed ? ' goed, gehaald.' : ' goed, nog niet gehaald.');
      result.classList.toggle('is-pass', !!state[id].passed);
    }

    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var good = 0, open = 0;
      questions.forEach(function (q) {
        var picked = q.querySelector('input:checked');
        var right = q.dataset.answer;
        q.classList.remove('is-right', 'is-wrong');
        q.querySelectorAll('label').forEach(function (l) {
          var inp = l.querySelector('input');
          l.classList.toggle('is-answer', !!inp && inp.value === right);
        });
        if (!picked) { open++; q.classList.add('is-wrong'); return; }
        if (picked.value === right) { good++; q.classList.add('is-right'); } else { q.classList.add('is-wrong'); }
      });
      form.classList.add('pq-done');
      var total = questions.length;
      var passed = good / total >= pass;
      var needed = Math.ceil(pass * total);
      var s = load();
      var prev = s[id];
      // Een eerder gehaalde toets blijft gehaald; de beste score telt.
      if (!prev || good >= prev.score || passed) {
        s[id] = { score: good, total: total, passed: passed || !!(prev && prev.passed), date: today() };
        save(s);
      }
      if (result) {
        result.textContent = good + ' van de ' + total + ' goed. ' +
          (passed ? 'Gehaald.' : 'Nog niet gehaald: je hebt er ' + needed + ' nodig.') +
          (open ? ' (' + open + (open === 1 ? ' vraag' : ' vragen') + ' niet beantwoord.)' : '');
        result.classList.toggle('is-pass', passed);
      }
      document.dispatchEvent(new CustomEvent('profiel:update'));
    });

    form.addEventListener('reset', function () {
      form.classList.remove('pq-done');
      questions.forEach(function (q) {
        q.classList.remove('is-right', 'is-wrong');
        q.querySelectorAll('label').forEach(function (l) { l.classList.remove('is-answer'); });
      });
      if (result) { result.textContent = ''; result.classList.remove('is-pass'); }
    });
  });

  // Afvinklijsten in een les: <div class="cu-check" data-check="<sleutel>">
  document.querySelectorAll('.cu-check[data-check]').forEach(function (box) {
    var key = 'academy-' + box.dataset.check;
    var inputs = Array.prototype.slice.call(box.querySelectorAll('input[type=checkbox]'));
    var score = box.querySelector('.cu-check-score');
    var saved = [];
    try { saved = JSON.parse(localStorage.getItem(key) || '[]'); } catch (e) {}
    inputs.forEach(function (inp, i) { inp.checked = saved.indexOf(i) !== -1; });
    function update() {
      var on = inputs.map(function (inp, i) { return inp.checked ? i : -1; }).filter(function (i) { return i >= 0; });
      try { localStorage.setItem(key, JSON.stringify(on)); } catch (e) {}
      if (score) score.textContent = on.length === inputs.length
        ? 'Alles afgevinkt.'
        : on.length + ' van de ' + inputs.length + ' punten afgevinkt.';
    }
    inputs.forEach(function (inp) { inp.addEventListener('change', update); });
    update();
  });

  // Route op de profielpagina: <a class="pr-step" data-step="<stap>">
  function renderRoute() {
    var s = load();
    document.querySelectorAll('.pr-step[data-step]').forEach(function (el) {
      var st = s[el.dataset.step];
      var label = el.querySelector('.pr-status');
      el.classList.toggle('is-done', !!(st && st.passed));
      if (!label) return;
      if (st && st.passed) label.textContent = 'Gehaald · ' + st.score + '/' + st.total;
      else if (st) label.textContent = 'Toets: ' + st.score + '/' + st.total;
      else label.textContent = 'Nog niet gedaan';
    });
    var count = document.querySelector('[data-route-count]');
    if (count) {
      var n = STEPS.filter(function (x) { return s[x] && s[x].passed; }).length;
      count.textContent = n + ' van de ' + STEPS.length + ' onderdelen gehaald' + (s.eindtoets && s.eindtoets.passed ? ', eindtoets gehaald.' : '.');
    }
  }
  renderRoute();
  document.addEventListener('profiel:update', renderRoute);

  var reset = document.querySelector('[data-route-reset]');
  if (reset) reset.addEventListener('click', function () {
    if (!window.confirm('Je voortgang in dit profiel wissen? Dit kan niet ongedaan worden gemaakt.')) return;
    try { localStorage.removeItem(KEY); } catch (e) {}
    renderRoute();
    renderCert();
  });

  // Certificaat: alleen na de vier onderdelen en de eindtoets.
  function code(name, date) {
    var str = name.toLowerCase() + '|' + date + '|supercloud';
    var h = 2166136261;
    for (var i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
    var hex = ('00000000' + (h >>> 0).toString(16).toUpperCase()).slice(-8);
    return 'SC-' + hex.slice(0, 4) + '-' + hex.slice(4);
  }
  function renderCert() {
    var box = document.querySelector('[data-cert]');
    if (!box) return;
    var s = load();
    var locked = box.querySelector('[data-cert-locked]');
    var open = box.querySelector('[data-cert-open]');
    var ready = allStepsDone(s) && s.eindtoets && s.eindtoets.passed;
    if (locked) {
      locked.hidden = !!ready;
      var missing = STEPS.filter(function (x) { return !(s[x] && s[x].passed); });
      var list = locked.querySelector('[data-cert-missing]');
      if (list) {
        var parts = missing.map(function (x) { return x.replace(/-/g, ' '); });
        if (!(s.eindtoets && s.eindtoets.passed)) parts.push('de eindtoets');
        list.textContent = parts.join(', ');
      }
    }
    if (open) open.hidden = !ready;
    if (!ready) return;
    var input = box.querySelector('#pr-cert-naam');
    if (input && s.naam && !input.value) input.value = s.naam;
    fill();
  }
  function fill() {
    var box = document.querySelector('[data-cert]');
    var s = load();
    var input = box.querySelector('#pr-cert-naam');
    var name = (input && input.value.trim()) || '';
    var date = s.eindtoets ? s.eindtoets.date : today();
    box.querySelector('[data-cert-name]').textContent = name || 'Je naam';
    box.querySelector('[data-cert-date]').textContent = date;
    box.querySelector('[data-cert-score]').textContent = s.eindtoets ? s.eindtoets.score + ' / ' + s.eindtoets.total : '';
    box.querySelector('[data-cert-code]').textContent = name ? code(name, date) : '';
  }
  var certBox = document.querySelector('[data-cert]');
  if (certBox) {
    var nameInput = certBox.querySelector('#pr-cert-naam');
    if (nameInput) nameInput.addEventListener('input', function () {
      var s = load(); s.naam = nameInput.value.trim(); save(s); fill();
    });
    var printBtn = certBox.querySelector('[data-cert-print]');
    if (printBtn) printBtn.addEventListener('click', function () {
      if (!nameInput.value.trim()) { nameInput.focus(); return; }
      document.body.classList.add('pr-printing');
      window.print();
    });
    window.addEventListener('afterprint', function () { document.body.classList.remove('pr-printing'); });
    renderCert();
    document.addEventListener('profiel:update', renderCert);
  }
})();
