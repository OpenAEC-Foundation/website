/*
 * Academy: opleiding OpenAEC Consultant.
 * - Niveaus (basis, verdieping, expert) per les, onthouden in deze browser.
 * - Voorlezen van de les met de spraak van de browser.
 * - Examen (eigen pagina): met het OpenAEC-account, op volledig scherm. Open
 *   antwoorden zijn met de hand getypt (plakken staat uit). De cloud kijkt de
 *   meerkeuzevragen na; een assessor beoordeelt de open antwoorden.
 * - Check onderaan elk deel: meteen nagekeken; met een account komt de uitslag op de cloud (voortgang, geen cijfer).
 * De stand van de cursist staat op de cloud (academy/account.js). Teksten in het Nederlands of Engels, naar <html lang>.
 */
(function () {
  'use strict';
  var LV_KEY = 'academy-consultant-niveau';
  var EN = (document.documentElement.lang || '').slice(0, 2) === 'en';
  var BASE = EN ? '/en' : '';
  var L = EN ? {
    lees: 'Read aloud', stopLees: 'Stop reading',
    alles: 'All ticked.', stappen: function (a, b) { return a + ' of the ' + b + ' steps ticked.'; },
    ingeleverd: function (d, s, t) { return 'Handed in on ' + d + ': ' + s + ' of the ' + t + ' multiple-choice questions right.'; },
    wacht: ' An assessor is now marking your open answers.',
    wachtVerklaring: ' Your invigilator still has to declare that you did the exam without aids; then an assessor marks it.',
    codeNodig: 'Enter the code your invigilator gave you.', codeBezig: 'Checking the code…',
    gehaald: function (a) { return ' Passed' + (a ? ', marked by ' + a : '') + '.'; },
    nietGehaald: ' Not passed yet.',
    inloggen: 'Sign in with your OpenAEC account',
    plakken: 'Pasting is not possible in the exam: type your answer yourself.',
    verlaten: function (n) { return 'You left the exam screen (' + n + 'x). The assessor sees this.'; },
    openKort: 'Answer every open question in a few sentences.',
    bezig: 'Handing in…',
    mislukt: function (m) { return 'Handing in failed: ' + m + ' Your answers are still here; please try again.'; },
    logInExamen: 'Sign in with your OpenAEC account to take the exam.',
    gaatOpen: 'Opens once you have handed in the exam of the previous day.',
    nogNiet: 'Not done yet.', geenStand: 'Your progress could not be loaded.',
    logInVoortgang: '<a href="/en/academy/mijn/">Sign in</a> to see your progress.',
    status: { gehaald: 'Passed', wacht: 'With the assessor', opnieuw: 'Redo', nog: 'Not done yet' },
    telling: function (g, t) { return g + ' of the ' + t + ' days passed. <a href="/en/academy/mijn/">Go to My training</a>'; },
    kiesAlles: 'Answer every question first.',
    ckUitslag: function (g, t) { return g + ' of the ' + t + ' right.' + (g === t ? ' Well done: this part is complete.' : ' Read the explanation, look back at the lesson and try again.'); },
    ckBewaard: ' Saved in My training.', ckLogin: ' Sign in to keep your progress.',
    ckGedaan: function (g, t) { return 'Check done: ' + g + ' of ' + t + ' right'; }
  } : {
    lees: 'Lees voor', stopLees: 'Stop met voorlezen',
    alles: 'Alles afgevinkt.', stappen: function (a, b) { return a + ' van de ' + b + ' stappen afgevinkt.'; },
    ingeleverd: function (d, s, t) { return 'Ingeleverd op ' + d + ': ' + s + ' van de ' + t + ' meerkeuzevragen goed.'; },
    wacht: ' Een assessor kijkt nu je open antwoorden na.',
    wachtVerklaring: ' Je toezichthouder moet nog verklaren dat je het examen zonder hulpmiddelen maakte; daarna kijkt een assessor het na.',
    codeNodig: 'Vul de code in die je van je toezichthouder kreeg.', codeBezig: 'De code wordt gecontroleerd…',
    gehaald: function (a) { return ' Gehaald' + (a ? ', beoordeeld door ' + a : '') + '.'; },
    nietGehaald: ' Nog niet gehaald.',
    inloggen: 'Inloggen met je OpenAEC-account',
    plakken: 'Plakken kan niet in het examen: typ je antwoord zelf.',
    verlaten: function (n) { return 'Je hebt het examenscherm verlaten (' + n + 'x). Dit ziet de assessor.'; },
    openKort: 'Beantwoord elke open vraag in een paar zinnen.',
    bezig: 'Bezig met inleveren…',
    mislukt: function (m) { return 'Inleveren lukte niet: ' + m + ' Je antwoorden staan er nog; probeer het opnieuw.'; },
    logInExamen: 'Log in met je OpenAEC-account om het examen te maken.',
    gaatOpen: 'Gaat open als je het examen van de vorige dag hebt ingeleverd.',
    nogNiet: 'Nog niet gedaan.', geenStand: 'Je stand kon niet worden opgehaald.',
    logInVoortgang: '<a href="/academy/mijn/">Log in</a> om je voortgang te zien.',
    status: { gehaald: 'Gehaald', wacht: 'Bij de assessor', opnieuw: 'Opnieuw doen', nog: 'Nog niet gedaan' },
    telling: function (g, t) { return g + ' van de ' + t + ' dagen gehaald. <a href="/academy/mijn/">Naar Mijn opleiding</a>'; },
    kiesAlles: 'Beantwoord eerst elke vraag.',
    ckUitslag: function (g, t) { return g + ' van de ' + t + ' goed.' + (g === t ? ' Mooi: dit deel is af.' : ' Lees de uitleg, kijk terug in de les en probeer het opnieuw.'); },
    ckBewaard: ' Bewaard in Mijn opleiding.', ckLogin: ' Log in om je voortgang te bewaren.',
    ckGedaan: function (g, t) { return 'Check gedaan: ' + g + ' van de ' + t + ' goed'; }
  };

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
      voice = vs.filter(function (v) { return (EN ? /^en(-|_)/i : /^nl(-|_)/i).test(v.lang); })[0] || null;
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
    var SAY = EN ? [] : [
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
      readBtn.querySelector('span').textContent = L.lees;
    }
    function next() {
      if (!reading || idx >= queue.length) { stop(); return; }
      var el = queue[idx++];
      clearMark(); el.classList.add('rd-now');
      if (el.getBoundingClientRect().top > window.innerHeight * 0.75 || el.getBoundingClientRect().top < 80) {
        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
      var u = new SpeechSynthesisUtterance(speakable(el.textContent));
      u.lang = EN ? 'en-GB' : 'nl-NL'; if (voice) u.voice = voice; u.rate = 1;
      u.onend = next; u.onerror = next;
      synth.speak(u);
    }
    // Begin bij de geselecteerde tekst, anders bij de eerste alinea die in beeld staat.
    function startIndex(list) {
      var sel = window.getSelection && window.getSelection();
      if (sel && !sel.isCollapsed && sel.anchorNode) {
        for (var i = 0; i < list.length; i++) if (list[i].contains(sel.anchorNode)) return i;
      }
      for (var j = 0; j < list.length; j++) {
        var r = list[j].getBoundingClientRect();
        if (r.bottom > 80 && r.top < window.innerHeight) return j;
      }
      return 0;
    }
    readBtn.addEventListener('click', function () {
      if (reading) { stop(); return; }
      queue = collect(); idx = startIndex(queue); reading = true;
      readBtn.setAttribute('aria-pressed', 'true');
      readBtn.querySelector('span').textContent = L.stopLees;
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
      if (score) score.textContent = on.length === inputs.length ? L.alles : L.stappen(on.length, inputs.length);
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

  /* ---------- Stand van de cursist (op de cloud, via het OpenAEC-account) ---------- */
  var OPLEIDING = 'consultant';
  var A = window.Academy;
  var standBelofte = null;
  function haalStand() {
    if (!A || !A.ingelogd()) return Promise.resolve(null);
    standBelofte = standBelofte || A.api('stand', { opleiding: OPLEIDING }).catch(function (e) {
      if (e.status === 401) return null;
      throw e;
    });
    return standBelofte;
  }
  function dagUit(stand, slug) {
    return stand ? stand.dagen.filter(function (d) { return d.slug === slug; })[0] || null : null;
  }
  function uitslag(d) {
    var l = d && d.laatste;
    if (!l) return '';
    var basis = L.ingeleverd(A.datum(l.ingeleverd), l.score, l.totaal);
    if (l.status === 'Wacht op assessor') return basis + (d.toezicht && !l.verklaring ? L.wachtVerklaring : L.wacht);
    if (l.status === 'Voldoende') return basis + L.gehaald(l.assessor);
    return basis + L.nietGehaald;
  }
  function knopInloggen(tekst) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'btn btn-primary';
    b.textContent = tekst || L.inloggen;
    b.addEventListener('click', function () { A.login(location.pathname); });
    return b;
  }

  /* ---------- Examen ---------- */
  document.querySelectorAll('.ex[data-exam]').forEach(function (ex) {
    var id = ex.dataset.exam;
    var login = ex.querySelector('.ex-login');
    var lock = ex.querySelector('.ex-locked');
    var start = ex.querySelector('.ex-start');
    var form = ex.querySelector('form.ex-form');
    var done = ex.querySelector('.ex-done');
    var warn = ex.querySelector('.ex-warn');
    var result = done && done.querySelector('[data-result]');
    var feedback = done && done.querySelector('[data-feedback]');
    var retry = ex.querySelector('[data-retry]');
    var incidents = 0, running = false, gestart = null;
    // Examens onder toezicht: eerst aanmelden met de code van de toezichthouder (meld_aan), dan pas starten.
    var toezicht = ex.querySelector('[data-toezicht]');
    var toezichtCode = '';

    ex.querySelectorAll('.pq-q').forEach(shuffle);
    ex.querySelectorAll('textarea').forEach(function (ta) {
      ta.setAttribute('autocomplete', 'off'); ta.setAttribute('spellcheck', 'false');
      ['paste', 'drop'].forEach(function (evName) {
        ta.addEventListener(evName, function (e) { e.preventDefault(); if (warn) warn.textContent = L.plakken; });
      });
    });

    function toonAlleen(el) {
      [login, lock, start, form, done].forEach(function (x) { if (x) x.hidden = x !== el; });
    }

    function render(stand) {
      if (!A || !A.ingelogd() || !stand) { toonAlleen(login); return; }
      var d = dagUit(stand, id);
      if (!d) { toonAlleen(lock); return; }
      if (d.gehaald || d.wacht || (d.laatste && !d.examen_open)) {
        toonAlleen(done);
        result.textContent = uitslag(d);
        feedback.hidden = !(d.laatste && d.laatste.feedback);
        if (d.laatste && d.laatste.feedback) feedback.querySelector('p').textContent = d.laatste.feedback;
        if (retry) retry.hidden = !d.examen_open;
        return;
      }
      if (!d.examen_open) { toonAlleen(lock); return; }
      if (d.laatste) {
        toonAlleen(done);
        result.textContent = uitslag(d);
        feedback.hidden = !d.laatste.feedback;
        if (d.laatste.feedback) feedback.querySelector('p').textContent = d.laatste.feedback;
        if (retry) retry.hidden = false;
        return;
      }
      toonAlleen(start);
    }

    function laad() {
      standBelofte = null;
      haalStand().then(render).catch(function (e) {
        toonAlleen(login);
        var m = login && login.querySelector('[data-melding]');
        if (m) m.textContent = e.message;
      });
    }

    if (login) {
      var plek = login.querySelector('[data-login]');
      if (plek && A) plek.appendChild(knopInloggen());
    }

    function onLeave() {
      if (!running) return;
      if (!document.fullscreenElement || document.hidden) {
        incidents++;
        if (warn) warn.textContent = L.verlaten(incidents);
      }
    }
    document.addEventListener('fullscreenchange', onLeave);
    document.addEventListener('visibilitychange', onLeave);

    var startBtn = start && start.querySelector('button');
    function begin() {
      running = true; incidents = 0; gestart = new Date().toISOString();
      toonAlleen(form);
      form.reset();
      if (warn) warn.textContent = '';
      if (ex.requestFullscreen) ex.requestFullscreen().catch(function () {});
      ex.scrollTop = 0;
    }
    if (startBtn) startBtn.addEventListener('click', function () {
      if (!toezicht) { begin(); return; }
      var veld = toezicht.querySelector('input'), melding = toezicht.querySelector('[data-toezicht-melding]');
      var code = veld.value.replace(/[\s-]/g, '').toUpperCase();
      if (code.length !== 6) { melding.textContent = L.codeNodig; veld.focus(); return; }
      startBtn.disabled = true; melding.textContent = L.codeBezig;
      A.api('meld_aan', { opleiding: OPLEIDING, dag: id, code: code }, true).then(function () {
        toezichtCode = code; melding.textContent = '';
        begin();
      }).catch(function (e) { melding.textContent = e.message; }).finally(function () { startBtn.disabled = false; });
    });

    if (form) form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var empty = Array.prototype.slice.call(form.querySelectorAll('.ex-open textarea')).filter(function (t) { return t.value.trim().length < 20; });
      if (empty.length) { empty[0].focus(); if (warn) warn.textContent = L.openKort; return; }
      var keuzes = Array.prototype.map.call(form.querySelectorAll('.pq-q'), function (q) {
        var p = q.querySelector('input:checked'); return p ? p.value : '';
      });
      var open = Array.prototype.map.call(form.querySelectorAll('.ex-open textarea'), function (t) { return t.value.trim(); });
      var knop = form.querySelector('button[type=submit]');
      knop.disabled = true;
      if (warn) warn.textContent = L.bezig;
      A.api('lever_in', {
        opleiding: OPLEIDING, dag: id, meerkeuze: JSON.stringify(keuzes), open: JSON.stringify(open),
        incidenten: incidents, gestart: gestart, toezicht: toezichtCode
      }, true).then(function () {
        running = false;
        if (warn) warn.textContent = '';
        if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(function () {});
        laad();
        if (done) done.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }).catch(function (e) {
        // Inleveren mislukt: het examen blijft staan, zodat niets verloren gaat.
        if (warn) warn.textContent = L.mislukt(e.message);
      }).finally(function () { knop.disabled = false; });
    });

    if (retry) retry.addEventListener('click', function () {
      toonAlleen(start);
      start.scrollIntoView({ behavior: 'smooth', block: 'center' });
    });

    laad();
  });

  /* ---------- Check onderaan elk deel ---------- */
  // Meteen nagekeken in de browser: de check is om te oefenen, niet om te beoordelen. Met een account gaat de uitslag
  // naar de cloud (check_af), zodat Mijn opleiding laat zien welke delen af zijn.
  var checks = document.querySelectorAll('.ck[data-check]');
  function zetCheckStatus(deel, tekst) {
    var li = document.querySelector('.lk-toets [data-ck-status="' + deel + '"]');
    if (li) { li.textContent = tekst; li.classList.add('is-goed'); }
  }
  checks.forEach(function (ck) {
    var vragen = Array.prototype.slice.call(ck.querySelectorAll('.ck-q'));
    var kijk = ck.querySelector('[data-ck-kijk]'), opnieuw = ck.querySelector('[data-ck-opnieuw]');
    var uit = ck.querySelector('[data-ck-uitslag]');
    vragen.forEach(shuffle);
    function wis() {
      vragen.forEach(function (q) {
        q.classList.remove('is-right', 'is-wrong');
        q.querySelectorAll('label').forEach(function (l) { l.classList.remove('is-answer'); });
        q.querySelectorAll('input').forEach(function (i) { i.checked = false; i.disabled = false; });
        var u = q.querySelector('.ck-uitleg'); if (u) u.hidden = true;
      });
      uit.textContent = ''; uit.classList.remove('is-pass');
      kijk.hidden = false; opnieuw.hidden = true;
    }
    kijk.addEventListener('click', function () {
      var leeg = vragen.filter(function (q) { return !q.querySelector('input:checked'); });
      if (leeg.length) { uit.textContent = L.kiesAlles; leeg[0].querySelector('input').focus(); return; }
      var goed = 0;
      vragen.forEach(function (q) {
        var keuze = q.querySelector('input:checked').value, juist = q.dataset.answer;
        var ok = keuze === juist; if (ok) goed++;
        q.classList.add(ok ? 'is-right' : 'is-wrong');
        q.querySelectorAll('input').forEach(function (i) {
          i.disabled = true;
          if (i.value === juist) i.closest('label').classList.add('is-answer');
        });
        var u = q.querySelector('.ck-uitleg'); if (u) u.hidden = false;
      });
      uit.textContent = L.ckUitslag(goed, vragen.length);
      uit.classList.toggle('is-pass', goed === vragen.length);
      kijk.hidden = true; opnieuw.hidden = false;
      if (ck.hasAttribute('data-oefen')) return; // speedcursus: alleen oefenen, niets bewaren
      zetCheckStatus(ck.dataset.deel, L.ckGedaan(goed, vragen.length));
      if (A && A.ingelogd()) {
        A.api('check_af', { opleiding: OPLEIDING, dag: ck.dataset.check, deel: ck.dataset.deel, score: goed, totaal: vragen.length }, true)
          .then(function () { uit.textContent += L.ckBewaard; })
          .catch(function () {});
      } else {
        uit.textContent += L.ckLogin;
      }
    });
    opnieuw.addEventListener('click', wis);
  });
  // Eerder gedane checks: de leskaart laat zien dat de check van dat deel al gedaan is.
  if (checks.length) {
    haalStand().then(function (stand) {
      var d = dagUit(stand, checks[0].dataset.check);
      if (!d || !d.checks) return;
      Object.keys(d.checks).forEach(function (deel) {
        var c = d.checks[deel];
        zetCheckStatus(deel, L.ckGedaan(c.score, c.totaal));
      });
    }).catch(function () {});
  }

  /* ---------- Lespagina: stand van het examen ---------- */
  document.querySelectorAll('[data-exam-card]').forEach(function (card) {
    var st = card.querySelector('[data-exam-status]');
    if (!st) return;
    if (!A || !A.ingelogd()) { st.textContent = L.logInExamen; return; }
    haalStand().then(function (stand) {
      var d = dagUit(stand, card.dataset.examCard);
      if (!d) { st.textContent = L.logInExamen; return; }
      card.classList.toggle('is-done', d.gehaald);
      if (d.laatste) st.textContent = uitslag(d);
      else if (!d.examen_open) st.textContent = L.gaatOpen;
      else st.textContent = L.nogNiet;
    }).catch(function () { st.textContent = L.geenStand; });
  });

  /* ---------- Opleidingspagina: status per dag ---------- */
  var count = document.querySelector('[data-route-count]');
  if (document.querySelector('.pr-step[data-step]')) {
    haalStand().then(function (stand) {
      if (!stand) {
        if (count) count.innerHTML = L.logInVoortgang;
        return;
      }
      document.querySelectorAll('.pr-step[data-step]').forEach(function (el) {
        var d = dagUit(stand, el.dataset.step), lab = el.querySelector('.pr-status');
        el.classList.toggle('is-done', !!(d && d.gehaald));
        if (!lab || el.classList.contains('is-soon') || !d) return;
        lab.textContent = d.gehaald ? L.status.gehaald : d.wacht ? L.status.wacht : d.laatste ? L.status.opnieuw : L.status.nog;
      });
      if (count) count.innerHTML = L.telling(stand.gehaald, stand.totaal);
    }).catch(function () {});
  }
})();
