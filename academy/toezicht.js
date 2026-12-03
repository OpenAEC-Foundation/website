/*
 * Academy: Toezicht, voor toezichthouders (een assessor, of een gecertificeerde OpenAEC Consultant).
 * #/            toezicht houden: een sessie openen, de code geven, zien wie inlevert en per examen verklaren
 * #/lesproeven  lesproeven beoordelen op uitleg, de groep meenemen, enthousiasme en of de deelnemers het zelf kunnen
 */
(function () {
  'use strict';
  var A = window.Academy;
  var app = document.getElementById('ac-app');
  var OPLEIDING = 'consultant';
  var esc = A.esc;
  var CRITERIA = [
    ['uitleg', 'Uitleg', 'Is het helder, in de goede volgorde en op het niveau van de groep?'],
    ['groep', 'De groep meenemen', 'Doet iedereen mee, worden vragen goed opgepakt, gaan de deelnemers zelf aan de slag?'],
    ['enthousiasme', 'Enthousiasme', 'Maakt de kandidaat mensen nieuwsgierig en zin om ermee verder te gaan?'],
    ['zelf', 'Deelnemers kunnen het zelf', 'Kunnen de deelnemers na de les zelf de stappen doen die zijn uitgelegd?']
  ];
  var ververs = null;

  function zet(html) { app.innerHTML = html; }
  function tijd(iso) {
    if (!iso) return '';
    var d = new Date(iso);
    return isNaN(d) ? '' : d.toLocaleTimeString('nl-NL', { hour: '2-digit', minute: '2-digit' });
  }
  function tabs(actief) {
    return '<nav class="ac-tabs"><a href="#/"' + (actief === 'toezicht' ? ' aria-current="page"' : '') + '>Toezicht houden</a>' +
      '<a href="#/lesproeven"' + (actief === 'lesproeven' ? ' aria-current="page"' : '') + '>Lesproeven</a>' +
      '<span class="ac-tabs-rest"><button type="button" class="btn btn-ghost" data-uitloggen>Uitloggen</button></span></nav>';
  }
  function koppel() {
    var u = app.querySelector('[data-uitloggen]');
    if (u) u.addEventListener('click', function () { A.logout(); inlog('Je bent uitgelogd.'); });
  }

  function inlog(melding) {
    zet((melding ? '<p class="ac-melding">' + esc(melding) + '</p>' : '') +
      '<div class="ac-kaart"><h2>Inloggen als toezichthouder</h2><p>Log in met je OpenAEC-account. Toezicht houden kan een assessor van OpenAEC, of wie zelf gecertificeerd OpenAEC Consultant is.</p><p data-login></p></div>');
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'btn btn-primary'; b.textContent = 'Inloggen met je OpenAEC-account';
    b.addEventListener('click', function () { A.login('/academy/toezicht/'); });
    app.querySelector('[data-login]').appendChild(b);
  }

  function fout(e) {
    if (e.status === 401) { inlog('Log opnieuw in.'); return; }
    if (e.status === 403) {
      zet('<p class="ac-melding">Toezicht houden kan een assessor of een gecertificeerde OpenAEC Consultant. Dat ben je met dit account (nog) niet.</p>' +
        '<p class="ac-knoppen"><button type="button" class="btn btn-primary" data-ander>Met een ander account inloggen</button> <a class="btn btn-ghost" href="/academy/mijn/">Naar Mijn opleiding</a></p>');
      app.querySelector('[data-ander]').addEventListener('click', function () { A.logout(); A.login('/academy/toezicht/', true); });
      return;
    }
    zet(tabs('') + '<p class="ac-melding">' + esc(e.message) + '</p>');
    koppel();
  }

  var UITLEG = '<details class="ac-kaart"><summary><strong>Zo houd je toezicht</strong></summary>' +
    '<ul class="ac-lijst">' +
    '<li><strong>Ter plekke:</strong> loop rond, telefoons weg, geen tweede scherm. Iedereen werkt op volledig scherm.</li>' +
    '<li><strong>Op afstand:</strong> camera aan met het gezicht en de handen in beeld, en het scherm gedeeld. Vraag aan het begin om de kamer kort te laten zien.</li>' +
    '<li>Geef de code pas als iedereen klaar zit. Eén code geldt voor de hele groep en voor alle examens onder toezicht, hoogstens vijf uur.</li>' +
    '<li>Verklaar per examen: <em>Akkoord</em> als je niets zag van AI, zoekmachines, aantekeningen of hulp van anderen. Zag je dat wel, kies <em>Niet akkoord</em> en schrijf op wat je zag; het examen is dan onvoldoende en de kandidaat doet het opnieuw.</li>' +
    '<li>Daarna kijkt een assessor de open antwoorden na. Een voldoende kan pas na jouw verklaring.</li>' +
    '</ul></details>';

  function examenCel(x) {
    var e = x.examen;
    if (!e) return '<td>Bezig</td><td></td>';
    var stand = e.score + '/' + e.totaal + (e.incidenten ? ' · ' + e.incidenten + '× scherm verlaten' : '') + '<br><span class="ac-klein">ingeleverd ' + esc(tijd(e.ingeleverd)) + '</span>';
    if (e.verklaring) {
      return '<td>' + stand + '</td><td><span class="ac-chip ' + (e.verklaring === 'Akkoord' ? 'is-goed' : 'is-fout') + '">' + esc(e.verklaring) + '</span>' +
        (e.opmerking ? '<br><span class="ac-klein">' + esc(e.opmerking) + '</span>' : '') + '</td>';
    }
    return '<td>' + stand + '</td><td><form class="ac-form ac-verklaar" data-examen="' + esc(e.naam) + '">' +
      '<button type="submit" class="btn btn-primary" value="Akkoord">Akkoord</button> ' +
      '<button type="button" class="btn btn-ghost" data-niet>Niet akkoord…</button>' +
      '<div data-opmerking hidden><label><span>Wat zag je?</span><textarea name="opmerking" rows="2" maxlength="5000"></textarea></label>' +
      '<button type="submit" class="btn btn-secondary" value="Niet akkoord">Niet akkoord verklaren</button></div>' +
      ' <span class="ac-klein" data-uitkomst></span></form></td>';
  }

  function sessieBlok(s) {
    var rijen = s.deelnemers.map(function (x) {
      return '<tr><td><strong>' + esc(x.cursist) + '</strong></td><td>Dag ' + esc(x.dagnummer || '') + ': ' + esc(x.titel) + '</td>' + examenCel(x) + '</tr>';
    }).join('');
    return '<div class="ac-sessie' + (s.open ? '' : ' is-dicht') + '">' +
      '<p class="ac-klein">' + esc(s.vorm) + ' · geopend ' + esc(tijd(s.geopend)) + (s.open ? ' · open tot ' + esc(tijd(s.sluit)) : ' · gesloten') + '</p>' +
      (s.open ? '<p>Geef de kandidaten deze code:</p><p class="ac-code">' + esc(s.code) + '</p>' : '<p class="ac-klein">Code ' + esc(s.code) + '</p>') +
      (rijen ? '<div class="table-wrapper"><table class="ac-tabel"><thead><tr><th>Kandidaat</th><th>Examen</th><th>Uitslag meerkeuze</th><th>Jouw verklaring</th></tr></thead><tbody>' + rijen + '</tbody></table></div>'
        : '<p class="ac-leeg">Nog niemand aangemeld. Kandidaten vullen de code in op de examenpagina.</p>') +
      (s.open ? '<p><button type="button" class="btn btn-ghost" data-sluit="' + esc(s.code) + '">Sessie sluiten</button></p>' : '') +
      '</div>';
  }

  function toezicht() {
    A.api('toezicht', { opleiding: OPLEIDING }).then(function (d) {
      var open = d.sessies.filter(function (s) { return s.open; });
      zet(tabs('toezicht') + UITLEG +
        '<form class="ac-form ac-open-sessie ac-kaart"><h2>Een sessie openen</h2>' +
        '<p>Voor een groep die examens onder toezicht maakt: de dagen van een certificaat en het eindexamen.</p>' +
        '<div class="ac-velden"><label><span>Vorm</span><select name="vorm"><option value="Ter plekke">Ter plekke</option><option value="Op afstand">Op afstand, met beeld</option></select></label></div>' +
        '<p><button type="submit" class="btn btn-primary">Sessie openen</button> <span class="ac-klein" data-uitkomst></span></p></form>' +
        (d.sessies.length ? '<h2>Je sessies van het laatste etmaal</h2>' + d.sessies.map(sessieBlok).join('') : ''));
      koppel();
      var f = app.querySelector('form.ac-open-sessie');
      f.addEventListener('submit', function (ev) {
        ev.preventDefault();
        f.querySelector('button').disabled = true;
        A.api('open_toezicht', { opleiding: OPLEIDING, vorm: f.vorm.value }, true).then(toezicht)
          .catch(function (e) { f.querySelector('[data-uitkomst]').textContent = e.message; f.querySelector('button').disabled = false; });
      });
      app.querySelectorAll('[data-sluit]').forEach(function (b) {
        b.addEventListener('click', function () {
          if (!confirm('Sessie sluiten? Daarna kan niemand zich met deze code meer aanmelden of inleveren.')) return;
          A.api('sluit_toezicht', { opleiding: OPLEIDING, code: b.dataset.sluit }, true).then(toezicht).catch(fout);
        });
      });
      app.querySelectorAll('form.ac-verklaar').forEach(function (vf) {
        var niet = vf.querySelector('[data-niet]');
        niet.addEventListener('click', function () { vf.querySelector('[data-opmerking]').hidden = false; niet.hidden = true; vf.opmerking.focus(); });
        vf.addEventListener('submit', function (ev) {
          ev.preventDefault();
          var oordeel = ev.submitter && ev.submitter.value;
          var uit = vf.querySelector('[data-uitkomst]');
          vf.querySelectorAll('button').forEach(function (b) { b.disabled = true; });
          A.api('verklaar', { examen: vf.dataset.examen, oordeel: oordeel, opmerking: vf.opmerking.value }, true).then(toezicht)
            .catch(function (e) { uit.textContent = e.message; vf.querySelectorAll('button').forEach(function (b) { b.disabled = false; }); });
        });
      });
      // Zolang er een sessie open is, ververst de lijst vanzelf; niet als je net iets typt.
      clearTimeout(ververs);
      if (open.length) ververs = setTimeout(function straks() {
        var bezig = document.activeElement && /^(TEXTAREA|INPUT|SELECT)$/.test(document.activeElement.tagName);
        if (!bezig && !document.hidden && location.hash.replace(/^#\/?/, '') === '') toezicht();
        else ververs = setTimeout(straks, 15000);
      }, 15000);
    }).catch(fout);
  }

  function lesproeven() {
    clearTimeout(ververs);
    A.api('lesproeven', { opleiding: OPLEIDING }).then(function (lijst) {
      var blokken = lijst.map(function (p) {
        return '<div class="ac-kaart"><h3>' + esc(p.cursist) + ': ' + esc(p.onderwerp) + '</h3>' +
          '<p class="ac-klein">' + esc(A.datum(p.datum)) + ' · ' + esc(p.deelnemers) + ' deelnemers · ' + esc(p.vorm) + ' · ingeleverd ' + esc(A.datum(p.ingeleverd)) + '</p>' +
          '<div class="ac-open"><p class="ac-antwoord">' + esc(p.tekst) + '</p>' +
          (p.link ? '<p><a href="' + esc(p.link) + '" target="_blank" rel="noopener noreferrer">' + esc(p.link) + '</a></p>' : '') + '</div>' +
          '<form class="ac-form ac-lp-oordeel" data-naam="' + esc(p.naam) + '"><div class="ac-criteria">' + CRITERIA.map(function (c) {
            return '<div class="ac-criterium" title="' + esc(c[2]) + '"><span>' + c[1] + '</span>' + ['onvoldoende', 'voldoende', 'goed'].map(function (n) {
              return '<label><input type="radio" name="' + c[0] + '" value="' + n + '" required> ' + n + '</label>';
            }).join('') + '</div>';
          }).join('') + '</div>' +
          '<label><span>Feedback voor de kandidaat (verplicht als een criterium onvoldoende is)</span><textarea name="feedback" rows="3" maxlength="5000"></textarea></label>' +
          '<p><button type="submit" class="btn btn-primary">Oordeel geven</button> <span class="ac-klein" data-uitkomst></span></p></form></div>';
      }).join('');
      zet(tabs('lesproeven') + '<h2>Lesproeven (' + lijst.length + ')</h2>' +
        '<p>Beoordeel alleen een les waar je zelf bij was, ter plekke of met beeld. Alles minstens voldoende: goedgekeurd. Eén onvoldoende: de kandidaat geeft een nieuwe les.</p>' +
        (blokken || '<p class="ac-leeg">Geen lesproeven die wachten.</p>'));
      koppel();
      app.querySelectorAll('form.ac-lp-oordeel').forEach(function (f) {
        f.addEventListener('submit', function (ev) {
          ev.preventDefault();
          var criteria = {};
          CRITERIA.forEach(function (c) { var k = f.querySelector('input[name=' + c[0] + ']:checked'); criteria[c[0]] = k ? k.value : ''; });
          var uit = f.querySelector('[data-uitkomst]');
          f.querySelector('button').disabled = true;
          A.api('beoordeel_lesproeve', { naam: f.dataset.naam, criteria: JSON.stringify(criteria), feedback: f.feedback.value }, true).then(lesproeven)
            .catch(function (e) { uit.textContent = e.message; f.querySelector('button').disabled = false; });
        });
      });
    }).catch(fout);
  }

  function route() {
    if (!A.ingelogd()) { inlog(); return; }
    var h = location.hash.replace(/^#\/?/, '').split('/');
    if (h[0] === 'lesproeven') lesproeven();
    else toezicht();
    window.scrollTo(0, 0);
  }
  window.addEventListener('hashchange', route);
  route();
})();
