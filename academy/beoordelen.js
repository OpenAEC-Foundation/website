/*
 * Academy: Beoordelen, voor assessors (rol Academy-assessor op de cloud).
 * #/            de wachtrij: examens en opdrachten die op een oordeel wachten
 * #/cursisten   alle cursisten met hun stand
 * #/examen/<naam>, #/opdracht/<naam>   één stuk beoordelen
 * #/cursist/<id>   de stand van één cursist
 * Op een Engelse pagina (<html lang="en">) is de tekst Engels; wat naar de server gaat blijft gelijk.
 */
(function () {
  'use strict';
  var A = window.Academy;
  var app = document.getElementById('ac-app');
  var OPLEIDING = 'consultant';
  var esc = A.esc;
  var EN = (document.documentElement.lang || '').slice(0, 2) === 'en';
  var PAD = EN ? '/en' : '';
  // Waarden die de server in het Nederlands geeft; op een Engelse pagina alleen anders getoond.
  var WAARDEN = {
    'Akkoord': 'Approved', 'Niet akkoord': 'Not approved', 'Ter plekke': 'In person', 'Op afstand': 'Remote, on camera',
    'Wacht op assessor': 'Waiting for assessor', 'Ingeleverd': 'Handed in', 'Goedgekeurd': 'Approved', 'Opnieuw': 'New version requested',
    'Voldoende': 'Pass', 'Onvoldoende': 'Fail'
  };
  function toon(v) { return EN && Object.prototype.hasOwnProperty.call(WAARDEN, v) ? WAARDEN[v] : v; }

  function zet(html) { app.innerHTML = html; }
  function tabs(actief) {
    return '<nav class="ac-tabs"><a href="#/"' + (actief === 'rij' ? ' aria-current="page"' : '') + '>' + (EN ? 'Queue' : 'Wachtrij') + '</a>' +
      '<a href="#/cursisten"' + (actief === 'cursisten' ? ' aria-current="page"' : '') + '>' + (EN ? 'Candidates' : 'Cursisten') + '</a>' +
      '<span class="ac-tabs-rest"><button type="button" class="btn btn-ghost" data-uitloggen>' + (EN ? 'Log out' : 'Uitloggen') + '</button></span></nav>';
  }
  function koppel() {
    var u = app.querySelector('[data-uitloggen]');
    if (u) u.addEventListener('click', function () { A.logout(); inlog(EN ? 'You are logged out.' : 'Je bent uitgelogd.'); });
  }

  function inlog(melding) {
    zet((melding ? '<p class="ac-melding">' + esc(melding) + '</p>' : '') +
      (EN ? '<div class="ac-kaart"><h2>Log in as assessor</h2><p>Log in with your OpenAEC account. Only accounts with the Academy assessor role see the queue.</p><p data-login></p></div>'
        : '<div class="ac-kaart"><h2>Inloggen als assessor</h2><p>Log in met je OpenAEC-account. Alleen accounts met de rol Academy-assessor zien de wachtrij.</p><p data-login></p></div>'));
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'btn btn-primary'; b.textContent = EN ? 'Log in with your OpenAEC account' : 'Inloggen met je OpenAEC-account';
    b.addEventListener('click', function () { A.login(PAD + '/academy/beoordelen/'); });
    app.querySelector('[data-login]').appendChild(b);
  }

  function fout(e) {
    if (e.status === 401) { inlog(EN ? 'Please log in again.' : 'Log opnieuw in.'); return; }
    if (e.status === 403) {
      zet((EN ? '<p class="ac-melding">Your account is not an assessor. Ask an OpenAEC administrator for the Academy assessor role.</p>' +
          '<p class="ac-knoppen"><button type="button" class="btn btn-primary" data-ander>Log in with another account</button> <a class="btn btn-ghost" href="/en/academy/mijn/">Go to My training</a></p>'
        : '<p class="ac-melding">Je account is geen assessor. Vraag een beheerder van OpenAEC om de rol Academy-assessor.</p>' +
          '<p class="ac-knoppen"><button type="button" class="btn btn-primary" data-ander>Met een ander account inloggen</button> <a class="btn btn-ghost" href="/academy/mijn/">Naar Mijn opleiding</a></p>'));
      app.querySelector('[data-ander]').addEventListener('click', function () { A.logout(); A.login(PAD + '/academy/beoordelen/', true); });
      return;
    }
    zet(tabs('') + '<p class="ac-melding">' + esc(e.message) + '</p>');
    koppel();
  }

  function rij() {
    A.api('te_beoordelen').then(function (d) {
      var ex = d.examens.map(function (e) {
        return '<li><a class="ac-rij" href="#/examen/' + esc(e.naam) + '"><span class="ac-dagnr">' + e.dagnummer + '</span>' +
          '<span><strong>' + esc(e.cursist) + '</strong><br>' + esc(e.titel) + '</span>' +
          '<span class="ac-klein">' + e.score + '/' + e.totaal + (e.incidenten ? ' · ' + e.incidenten + (EN ? '× left full screen' : '× scherm verlaten') : '') +
          (e.toezicht ? '<br>' + (e.verklaring ? (EN ? 'supervision: ' : 'toezicht: ') + esc(toon(e.verklaring).toLowerCase()) : (EN ? 'waiting for supervision declaration' : 'wacht op verklaring toezicht')) : '') +
          '<br>' + esc(A.datum(e.ingeleverd)) + '</span></a></li>';
      }).join('');
      var op = d.opdrachten.map(function (o) {
        return '<li><a class="ac-rij" href="#/opdracht/' + esc(o.naam) + '"><span class="ac-dagnr">' + o.dagnummer + '</span>' +
          '<span><strong>' + esc(o.cursist) + '</strong><br>' + esc(o.titel) + (o.dag === 'eindexamen' ? (EN ? ' · the final project' : ' · de proeve') : '') + '</span>' +
          '<span class="ac-klein">' + esc(A.datum(o.ingeleverd)) + '</span></a></li>';
      }).join('');
      zet(tabs('rij') +
        (EN ? '<p class="ac-assessor">Invigilating or assessing teaching tests? <a class="btn btn-secondary" href="/en/academy/toezicht/">Go to Supervision</a></p>'
          : '<p class="ac-assessor">Toezicht houden of lesproeven beoordelen? <a class="btn btn-secondary" href="/academy/toezicht/">Naar Toezicht</a></p>') +
        '<h2>' + (EN ? 'Exams (' : 'Examens (') + d.examens.length + ')</h2>' + (ex ? '<ul class="ac-rijen">' + ex + '</ul>' : '<p class="ac-leeg">' + (EN ? 'No exams waiting.' : 'Geen examens die wachten.') + '</p>') +
        '<h2>' + (EN ? 'Assignments (' : 'Opdrachten (') + d.opdrachten.length + ')</h2>' + (op ? '<ul class="ac-rijen">' + op + '</ul>' : '<p class="ac-leeg">' + (EN ? 'No assignments waiting.' : 'Geen opdrachten die wachten.') + '</p>'));
      koppel();
    }).catch(fout);
  }

  function cursisten() {
    A.api('cursisten', { opleiding: OPLEIDING }).then(function (lijst) {
      var rijen = lijst.map(function (c) {
        return '<tr><td><a href="#/cursist/' + esc(c.id) + '">' + esc(c.naam) + '</a></td><td>' + c.gehaald + ' / ' + c.totaal + '</td>' +
          '<td>' + (c.bij_dag ? (EN ? 'day ' : 'dag ') + c.bij_dag : (EN ? 'done' : 'klaar')) + '</td><td>' + (c.wacht || '') + '</td>' +
          '<td>' + esc(c.certificaten.join(', ')) + '</td><td>' + esc(A.datum(c.laatste_activiteit)) + '</td></tr>';
      }).join('');
      zet(tabs('cursisten') + '<h2>' + (EN ? 'Candidates (' : 'Cursisten (') + lijst.length + ')</h2>' +
        (rijen ? '<div class="table-wrapper"><table class="ac-tabel"><thead><tr>' +
            (EN ? '<th>Name</th><th>Passed</th><th>At</th><th>Waiting</th><th>Certificates</th><th>Last active</th>' : '<th>Naam</th><th>Gehaald</th><th>Bij</th><th>Wacht</th><th>Certificaten</th><th>Laatst actief</th>') +
            '</tr></thead><tbody>' + rijen + '</tbody></table></div>'
          : '<p class="ac-leeg">' + (EN ? 'No candidates yet.' : 'Nog geen cursisten.') + '</p>'));
      koppel();
    }).catch(fout);
  }

  function cursist(id) {
    A.api('cursist', { opleiding: OPLEIDING, id: id }).then(function (s) {
      var rijen = s.dagen.map(function (d) {
        var l = d.laatste, o = d.ingeleverde_opdracht;
        return '<tr><td>' + d.dag + '</td><td>' + esc(d.titel) + '</td>' +
          '<td>' + (d.gehaald ? (EN ? 'Passed' : 'Gehaald') : d.wacht ? (EN ? 'Waiting' : 'Wacht') : l ? (EN ? 'Retake' : 'Opnieuw') : d.examen_open ? 'Open' : '–') + (l ? ' (' + l.score + '/' + l.totaal + ')' : '') + '</td>' +
          '<td>' + (o ? esc(toon(o.status)) : '–') + '</td></tr>';
      }).join('');
      var behaald = s.certificaten.filter(function (c) { return c.behaald; }).map(function (c) { return c.naam; }).join(', ');
      zet(tabs('cursisten') + '<p><a href="#/cursisten">&larr; ' + (EN ? 'All candidates' : 'Alle cursisten') + '</a></p><h2>' + esc(s.naam) + '</h2>' +
        '<p>' + s.gehaald + (EN ? ' of ' : ' van de ') + s.totaal + (EN ? ' days passed. Certificates: ' : ' dagen gehaald. Certificaten: ') + esc(behaald || (EN ? 'none yet' : 'nog geen')) + '.</p>' +
        '<div class="table-wrapper"><table class="ac-tabel"><thead><tr>' +
        (EN ? '<th>Day</th><th>Lesson</th><th>Exam</th><th>Assignment</th>' : '<th>Dag</th><th>Les</th><th>Examen</th><th>Opdracht</th>') +
        '</tr></thead><tbody>' + rijen + '</tbody></table></div>');
      koppel();
    }).catch(fout);
  }

  function stuk(soort, naam) {
    A.api('stuk', { soort: soort, naam: naam }).then(function (s) {
      var wacht = soort === 'examen' ? s.status === 'Wacht op assessor' : s.status === 'Ingeleverd';
      var kop = '<p><a href="#/">&larr; ' + (EN ? 'Queue' : 'Wachtrij') + '</a></p><h2>' + esc(s.cursist) + (EN ? ' · day ' : ' · dag ') + s.dagnummer + ': ' + esc(s.titel) + '</h2>' +
        '<p class="ac-klein">' + (EN ? 'Handed in on ' : 'Ingeleverd op ') + esc(A.datum(s.ingeleverd)) + '. Status: ' + esc(toon(s.status)) +
        (s.beoordeeld ? (EN ? ', assessed by ' : ', beoordeeld door ') + esc(s.assessor) + (EN ? ' on ' : ' op ') + esc(A.datum(s.beoordeeld)) : '') + '.</p>';
      var inhoud;
      if (soort === 'examen') {
        inhoud = '<div class="ac-kaarten"><div class="ac-kaart"><h3>' + (EN ? 'Multiple choice' : 'Meerkeuze') + '</h3><p><strong>' + s.score + (EN ? ' of ' : ' van de ') + s.totaal + (EN ? ' right.' : ' goed.') + '</strong></p>' +
          '<p>' + (s.incidenten
            ? (EN ? 'Full screen was left ' + s.incidenten + (s.incidenten === 1 ? ' time.' : ' times.') : 'Het volledige scherm is ' + s.incidenten + ' keer verlaten.')
            : (EN ? 'Full screen was not left.' : 'Het volledige scherm is niet verlaten.')) + '</p>' +
          (s.toezicht ? '<p><strong>' + (EN ? 'Supervised' : 'Onder toezicht') + '</strong>' + (EN ? ' by ' : ' van ') + esc(s.toezichthouder) + (s.toezicht_vorm ? ' (' + esc(toon(s.toezicht_vorm).toLowerCase()) + ')' : '') + '. ' +
            (s.verklaring ? (EN ? 'Declaration: ' : 'Verklaring: ') + '<strong>' + esc(toon(s.verklaring)) + '</strong>' + (s.toezicht_opmerking ? ': ' + esc(s.toezicht_opmerking) : '') + '.'
              : (EN ? 'The invigilator\'s declaration is still missing; a pass is only possible after it.' : 'De verklaring van de toezichthouder ontbreekt nog; een voldoende kan pas daarna.')) + '</p>' : '') + '</div>' +
          '<div class="ac-kaart"><h3>' + (EN ? 'Answered wrong' : 'Fout beantwoord') + '</h3>' + (s.fout.length ? '<ul class="ac-lijst">' + s.fout.map(function (f) {
            return '<li>' + esc(f.vraag) + '<br><span class="ac-klein">' + (EN ? 'Chosen: ' : 'Gekozen: ') + esc(f.gekozen || (EN ? 'no answer' : 'geen antwoord')) + (EN ? ' · Correct: ' : ' · Juist: ') + esc(f.juist) + '</span></li>';
          }).join('') + '</ul>' : '<p>' + (EN ? 'All correct.' : 'Alles goed.') + '</p>') + '</div></div>' +
          '<h3>' + (EN ? 'Open questions' : 'Open vragen') + '</h3>' + s.open.map(function (o) {
            return '<div class="ac-open"><p class="ac-vraag">' + esc(o.vraag) + '</p><p class="ac-antwoord">' + esc(o.antwoord) + '</p></div>';
          }).join('');
      } else {
        inhoud = '<div class="ac-kaart"><h3>' + (EN ? 'The assignment' : 'De opdracht') + '</h3><p>' + esc(s.opdracht) + '</p></div>' +
          '<h3>' + (EN ? 'What the candidate handed in' : 'Wat de cursist inleverde') + '</h3><div class="ac-open"><p class="ac-antwoord">' + esc(s.tekst) + '</p>' +
          (s.link ? '<p><a href="' + esc(s.link) + '" target="_blank" rel="noopener noreferrer">' + esc(s.link) + '</a></p>' : '') + '</div>';
      }
      // o[0] is de waarde voor de server, o[2] het opschrift van de knop.
      var oordelen = soort === 'examen'
        ? [['Voldoende', 'btn-primary', EN ? 'Pass' : 'Voldoende'], ['Onvoldoende', 'btn-secondary', EN ? 'Fail' : 'Onvoldoende']]
        : [['Goedgekeurd', 'btn-primary', EN ? 'Approve' : 'Goedgekeurd'], ['Opnieuw', 'btn-secondary', EN ? 'Ask for a new version' : 'Nieuwe versie vragen']];
      var verplicht = EN ? (soort === 'examen' ? 'Feedback for the candidate (required for a fail)' : 'Feedback for the candidate (required when asking for a new version)')
        : 'Feedback voor de cursist (verplicht bij ' + oordelen[1][0].toLowerCase() + ')';
      var formulier = wacht
        ? '<form class="ac-form ac-oordeel"><h3>' + (EN ? 'Your verdict' : 'Je oordeel') + '</h3><label><span>' + verplicht + '</span><textarea name="feedback" rows="5" maxlength="5000"></textarea></label>' +
          '<p>' + oordelen.map(function (o) { return '<button type="submit" class="btn ' + o[1] + '" value="' + o[0] + '">' + o[2] + '</button>'; }).join(' ') +
          ' <span class="ac-klein" data-uitkomst></span></p></form>'
        : (s.feedback ? '<div class="ac-feedback"><strong>Feedback</strong><p>' + esc(s.feedback) + '</p></div>' : '');
      zet(tabs('rij') + kop + inhoud + formulier);
      koppel();
      var f = app.querySelector('form.ac-oordeel');
      if (f) f.addEventListener('submit', function (ev) {
        ev.preventDefault();
        var oordeel = ev.submitter && ev.submitter.value;
        var uit = f.querySelector('[data-uitkomst]');
        f.querySelectorAll('button').forEach(function (b) { b.disabled = true; });
        A.api('beoordeel', { soort: soort, naam: naam, oordeel: oordeel, feedback: f.feedback.value }, true)
          .then(function () { location.hash = '#/'; })
          .catch(function (e) { uit.textContent = e.message; f.querySelectorAll('button').forEach(function (b) { b.disabled = false; }); });
      });
    }).catch(fout);
  }

  function route() {
    if (!A.ingelogd()) { inlog(); return; }
    var h = location.hash.replace(/^#\/?/, '').split('/');
    if (h[0] === 'cursisten') cursisten();
    else if (h[0] === 'cursist' && h[1]) cursist(h[1]);
    else if ((h[0] === 'examen' || h[0] === 'opdracht') && h[1]) stuk(h[0], h[1]);
    else rij();
    window.scrollTo(0, 0);
  }
  window.addEventListener('hashchange', route);
  route();
})();
