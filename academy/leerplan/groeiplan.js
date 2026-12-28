/* Groeiplan: taken en kennis per functie. Alles blijft in localStorage, er wordt niets verstuurd. */
(function () {
  'use strict';
  var root = document.querySelector('.gp');
  if (!root) return;
  var en = document.documentElement.lang === 'en';
  var t = function (nl, e) { return en ? e : nl; };
  var KEY = 'openaec-groeiplan';
  var FIELDS = [
    ['doel', t('Waar wil je naartoe?', 'Where do you want to go?')],
    ['leren', t('Welke drie onderwerpen ga je nu leren, en hoe?', 'Which three subjects will you learn now, and how?')],
    ['wanneer', t('Wanneer is het klaar, en waaraan zie je dat?', 'When will it be done, and how can you tell?')],
    ['nodig', t('Wat heb je nodig van je begeleider?', 'What do you need from your mentor?')],
    ['goed', t('Wat ging goed sinds het vorige gesprek?', 'What went well since the last talk?')],
    ['afspraken', t('Afspraken uit het gesprek', 'Agreements from the talk')]
  ];
  var sel = document.getElementById('gp-role');
  var out = document.getElementById('gp-out');
  var data = null;
  var store = {};
  var canSave = true;
  try { store = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { store = {}; }
  if (!store.plannen || typeof store.plannen !== 'object') store.plannen = {};

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(store)); canSave = true; } catch (e) { canSave = false; } }
  function msg(s) { var m = out.querySelector('.gp-msg'); if (m) m.textContent = s; }
  function plan(code) {
    var p = store.plannen[code];
    if (!p) p = store.plannen[code] = {};
    ['taken', 'kennis', 'tekst'].forEach(function (k) { if (!p[k] || typeof p[k] !== 'object') p[k] = {}; });
    return p;
  }
  function opts(name, list, value, need) {
    return '<div class="gp-opts">' + list.map(function (o, n) {
      return '<label' + (need === n ? ' class="is-need"' : '') + ' title="' + esc(o[1]) + '"><input type="radio" name="' + name + '" value="' + n + '" aria-label="' + esc(o[1]) + '"' + (value === n ? ' checked' : '') + '><span aria-hidden="true">' + esc(o[0]) + '</span></label>';
    }).join('') + '</div>';
  }
  function summary(f, p) {
    var steps = 0, max = 0, filled = 0;
    f.taken.forEach(function (x) { max += 3; if (p.taken[x] !== undefined) { filled++; steps += p.taken[x]; } });
    var gaps = [];
    f.kennis.forEach(function (k) {
      max += k.n;
      var v = p.kennis[k.c];
      if (v !== undefined) { filled++; steps += Math.min(v, k.n); }
      if (v !== undefined && v < k.n) gaps.push([k.n - v, k]);
    });
    gaps.sort(function (a, b) { return b[0] - a[0]; });
    var total = f.taken.length + f.kennis.length;
    var pct = max ? Math.round(100 * steps / max) : 0;
    var ready = filled === total && !gaps.length && f.taken.every(function (x) { return p.taken[x] >= 2; });
    var advice = filled < total ? t('Vul eerst alles in. Dan zie je hier wat het eerst aan de beurt is.', 'Fill in everything first. Then you will see here what comes first.')
      : ready ? t('Je hebt het niveau van deze functie. Leg een product langs de meetpunten en bespreek de volgende stap.', 'You have the level of this role. Hold a product against the measures and discuss the next step.')
      : t('Bespreek dit met je begeleider en kies hooguit drie onderwerpen.', 'Discuss this with your mentor and choose no more than three subjects.');
    return '<div><h2>' + pct + t('% op weg', '% of the way') + '</h2><div class="gp-meter"><i style="width:' + pct + '%"></i></div><p>' + filled + t(' van de ', ' of ') + total + t(' onderdelen ingevuld.', ' items filled in.') + '</p><p>' + advice + '</p></div>' +
      '<div><h3>' + t('Grootste verschil met wat nodig is', 'Largest gap with what is needed') + '</h3>' + (gaps.length ? '<ol>' + gaps.slice(0, 3).map(function (g) {
        return '<li>' + (g[1].u ? '<a href="' + g[1].u + '">' + esc(g[1].t) + '</a>' : esc(g[1].t)) + ' (' + t('je hebt ', 'you have ') + p.kennis[g[1].c] + t(', nodig is ', ', needed is ') + g[1].n + ')</li>';
      }).join('') + '</ol>' : '<p>' + t('Nog geen verschil gevonden.', 'No gap found yet.') + '</p>') + '</div>';
  }
  function render() {
    var f = data && data.functies.filter(function (x) { return x.code === sel.value; })[0];
    if (!f) { out.innerHTML = ''; return; }
    var p = plan(f.code);
    var phase = [[t('Nog niet', 'Not yet'), t('Nog niet gedaan', 'Not done yet')], ['1', t('Fase 1: met hulp', 'Phase 1: with help')], ['2', t('Fase 2: zelfstandig', 'Phase 2: independently')], ['3', t('Fase 3: ook als het lastig wordt', 'Phase 3: even when it gets difficult')]];
    var levels = [['0', t('Ik ken het nog niet', 'I do not know it yet')]].concat(data.niveaus.map(function (n, i) { return [String(i + 1), (i + 1) + '. ' + n]; }));
    out.innerHTML = '<div class="gp-sum"></div>' +
      '<h2>F-' + f.code + ' ' + esc(f.title) + '</h2><p class="lp-text">' + esc(f.doel) + ' <a href="' + f.url + '">' + t('Bekijk het hele profiel', 'See the full profile') + '</a></p>' +
      '<h2>' + t('Je taken', 'Your tasks') + '</h2><p class="lp-text">' + t('1 is met hulp, 2 is zelfstandig, 3 is ook als het lastig wordt.', '1 is with help, 2 is independently, 3 is even when it gets difficult.') + '</p>' +
      f.taken.map(function (x, n) { return '<fieldset class="gp-row" data-kind="taken" data-id="' + esc(x) + '"><legend>' + esc(x) + '</legend>' + opts('t' + n, phase, p.taken[x], -1) + '</fieldset>'; }).join('') +
      '<h2>' + t('Je kennis', 'Your knowledge') + '</h2><p class="lp-text">' + t('Kies je niveau van 0 tot 6. De streep onder een cijfer is het niveau dat deze functie nodig heeft.', 'Choose your level from 0 to 6. The bar under a number is the level this role needs.') + '</p><ol class="lp-text">' + data.niveaus.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ol>' +
      f.kennis.map(function (k, n) { return '<fieldset class="gp-row" data-kind="kennis" data-id="' + k.c + '"><legend><strong>' + esc(k.t) + '</strong><small>' + esc(k.d) + (k.u ? ' <a href="' + k.u + '">' + t('Naar de cursus', 'Go to the course') + '</a>' : '') + ' ' + t('Nodig: niveau ', 'Needed: level ') + k.n + '.</small></legend>' + opts('k' + n, levels, p.kennis[k.c], k.n) + '</fieldset>'; }).join('') +
      '<h2>' + t('Zo laat je het zien', 'How you show it') + '</h2><dl class="gp-meet">' + f.meet.map(function (m) { return '<dt>' + esc(m[0]) + '</dt><dd>' + esc(m[1]) + '</dd>'; }).join('') + '</dl>' +
      '<h2>' + t('Je doelen en het gesprek', 'Your goals and the talk') + '</h2><div class="gp-fields">' + FIELDS.map(function (x) { return '<label>' + x[1] + '<textarea data-field="' + x[0] + '" rows="3">' + esc(p.tekst[x[0]] || '') + '</textarea></label>'; }).join('') + '</div>' +
      '<div class="gp-acts"><button type="button" class="btn btn-primary" data-act="print">' + t('Print of bewaar als pdf', 'Print or save as PDF') + '</button><button type="button" class="btn btn-ghost" data-act="export">' + t('Bewaar als bestand', 'Save as a file') + '</button><button type="button" class="btn btn-ghost" data-act="import">' + t('Open een bestand', 'Open a file') + '</button><button type="button" class="btn btn-ghost" data-act="clear">' + t('Wis dit plan', 'Clear this plan') + '</button><input type="file" accept="application/json,.json" tabindex="-1" aria-hidden="true"></div><p class="gp-msg" role="status"></p>';
    out.querySelector('.gp-sum').innerHTML = summary(f, p);
  }
  function current() { return data.functies.filter(function (x) { return x.code === sel.value; })[0]; }

  out.addEventListener('change', function (e) {
    var row = e.target.closest('.gp-row');
    if (row) {
      plan(sel.value)[row.dataset.kind][row.dataset.id] = Number(e.target.value);
      save();
      out.querySelector('.gp-sum').innerHTML = summary(current(), plan(sel.value));
      msg(canSave ? '' : t('Bewaren in deze browser lukt niet. Bewaar je plan als bestand.', 'Saving in this browser does not work. Save your plan as a file.'));
    } else if (e.target.type === 'file' && e.target.files[0]) {
      var r = new FileReader();
      r.onload = function () {
        var x;
        try { x = JSON.parse(r.result); } catch (err) { x = null; }
        if (!x || x.soort !== KEY || !x.plan || !data.functies.some(function (f) { return f.code === x.functie; })) { msg(t('Dit is geen groeiplan van deze pagina.', 'This is not a growth plan from this page.')); return; }
        if (store.plannen[x.functie] && Object.keys(store.plannen[x.functie].taken || {}).length && !window.confirm(t('Er staat al een plan voor deze functie. Vervangen?', 'There is already a plan for this role. Replace it?'))) return;
        store.plannen[x.functie] = x.plan; store.functie = sel.value = x.functie; save(); render(); msg(t('Je plan is geopend.', 'Your plan has been opened.'));
      };
      r.readAsText(e.target.files[0]);
      e.target.value = '';
    }
  });
  out.addEventListener('input', function (e) {
    if (e.target.dataset.field) { plan(sel.value).tekst[e.target.dataset.field] = e.target.value; save(); }
  });
  out.addEventListener('click', function (e) {
    var b = e.target.closest('[data-act]');
    if (!b) return;
    var act = b.dataset.act;
    if (act === 'print') window.print();
    if (act === 'import') out.querySelector('input[type=file]').click();
    if (act === 'clear' && window.confirm(t('Weet je het zeker? Wat je voor deze functie hebt ingevuld, is dan weg.', 'Are you sure? Everything you filled in for this role will be gone.'))) { delete store.plannen[sel.value]; save(); render(); msg(t('Je plan is gewist.', 'Your plan has been cleared.')); }
    if (act === 'export') {
      var a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([JSON.stringify({ soort: KEY, functie: sel.value, plan: plan(sel.value) }, null, 2)], { type: 'application/json' }));
      a.download = t('groeiplan-', 'growth-plan-') + sel.value.toLowerCase() + '.json';
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
    }
  });
  sel.addEventListener('change', function () { store.functie = sel.value; save(); render(); });

  fetch(root.dataset.src).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) {
    data = d;
    var ask = new URLSearchParams(window.location.search).get('functie');
    ask = (ask || sel.value || store.functie || '').toUpperCase();
    if (d.functies.some(function (f) { return f.code === ask; })) { sel.value = store.functie = ask; save(); }
    render();
  }).catch(function () {
    out.innerHTML = '<p>' + t('De functies konden niet worden geladen. Ververs de pagina om het opnieuw te proberen.', 'The roles could not be loaded. Refresh the page to try again.') + '</p>';
  });
})();
