/*
 * Academy: Beoordelen, voor assessors (rol Academy-assessor op de cloud).
 * #/            de wachtrij: examens en opdrachten die op een oordeel wachten
 * #/cursisten   alle cursisten met hun stand
 * #/examen/<naam>, #/opdracht/<naam>   één stuk beoordelen
 * #/cursist/<id>   de stand van één cursist
 */
(function () {
  'use strict';
  var A = window.Academy;
  var app = document.getElementById('ac-app');
  var OPLEIDING = 'consultant';
  var esc = A.esc;

  function zet(html) { app.innerHTML = html; }
  function tabs(actief) {
    return '<nav class="ac-tabs"><a href="#/"' + (actief === 'rij' ? ' aria-current="page"' : '') + '>Wachtrij</a>' +
      '<a href="#/cursisten"' + (actief === 'cursisten' ? ' aria-current="page"' : '') + '>Cursisten</a>' +
      '<span class="ac-tabs-rest"><button type="button" class="btn btn-ghost" data-uitloggen>Uitloggen</button></span></nav>';
  }
  function koppel() {
    var u = app.querySelector('[data-uitloggen]');
    if (u) u.addEventListener('click', function () { A.logout(); inlog('Je bent uitgelogd.'); });
  }

  function inlog(melding) {
    zet((melding ? '<p class="ac-melding">' + esc(melding) + '</p>' : '') +
      '<div class="ac-kaart"><h2>Inloggen als assessor</h2><p>Log in met je OpenAEC-account. Alleen accounts met de rol Academy-assessor zien de wachtrij.</p><p data-login></p></div>');
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'btn btn-primary'; b.textContent = 'Inloggen met je OpenAEC-account';
    b.addEventListener('click', function () { A.login('/academy/beoordelen/'); });
    app.querySelector('[data-login]').appendChild(b);
  }

  function fout(e) {
    if (e.status === 401) { inlog('Log opnieuw in.'); return; }
    if (e.status === 403) {
      zet('<p class="ac-melding">Je account is geen assessor. Vraag een beheerder van OpenAEC om de rol Academy-assessor.</p>' +
        '<p class="ac-knoppen"><button type="button" class="btn btn-primary" data-ander>Met een ander account inloggen</button> <a class="btn btn-ghost" href="/academy/mijn/">Naar Mijn opleiding</a></p>');
      app.querySelector('[data-ander]').addEventListener('click', function () { A.logout(); A.login('/academy/beoordelen/', true); });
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
          '<span class="ac-klein">' + e.score + '/' + e.totaal + (e.incidenten ? ' · ' + e.incidenten + '× scherm verlaten' : '') +
          (e.toezicht ? '<br>' + (e.verklaring ? 'toezicht: ' + esc(e.verklaring.toLowerCase()) : 'wacht op verklaring toezicht') : '') +
          '<br>' + esc(A.datum(e.ingeleverd)) + '</span></a></li>';
      }).join('');
      var op = d.opdrachten.map(function (o) {
        return '<li><a class="ac-rij" href="#/opdracht/' + esc(o.naam) + '"><span class="ac-dagnr">' + o.dagnummer + '</span>' +
          '<span><strong>' + esc(o.cursist) + '</strong><br>' + esc(o.titel) + (o.dag === 'eindexamen' ? ' · de proeve' : '') + '</span>' +
          '<span class="ac-klein">' + esc(A.datum(o.ingeleverd)) + '</span></a></li>';
      }).join('');
      zet(tabs('rij') +
        '<p class="ac-assessor">Toezicht houden of lesproeven beoordelen? <a class="btn btn-secondary" href="/academy/toezicht/">Naar Toezicht</a></p>' +
        '<h2>Examens (' + d.examens.length + ')</h2>' + (ex ? '<ul class="ac-rijen">' + ex + '</ul>' : '<p class="ac-leeg">Geen examens die wachten.</p>') +
        '<h2>Opdrachten (' + d.opdrachten.length + ')</h2>' + (op ? '<ul class="ac-rijen">' + op + '</ul>' : '<p class="ac-leeg">Geen opdrachten die wachten.</p>'));
      koppel();
    }).catch(fout);
  }

  function cursisten() {
    A.api('cursisten', { opleiding: OPLEIDING }).then(function (lijst) {
      var rijen = lijst.map(function (c) {
        return '<tr><td><a href="#/cursist/' + esc(c.id) + '">' + esc(c.naam) + '</a></td><td>' + c.gehaald + ' / ' + c.totaal + '</td>' +
          '<td>' + (c.bij_dag ? 'dag ' + c.bij_dag : 'klaar') + '</td><td>' + (c.wacht || '') + '</td>' +
          '<td>' + esc(c.certificaten.join(', ')) + '</td><td>' + esc(A.datum(c.laatste_activiteit)) + '</td></tr>';
      }).join('');
      zet(tabs('cursisten') + '<h2>Cursisten (' + lijst.length + ')</h2>' +
        (rijen ? '<div class="table-wrapper"><table class="ac-tabel"><thead><tr><th>Naam</th><th>Gehaald</th><th>Bij</th><th>Wacht</th><th>Certificaten</th><th>Laatst actief</th></tr></thead><tbody>' + rijen + '</tbody></table></div>'
          : '<p class="ac-leeg">Nog geen cursisten.</p>'));
      koppel();
    }).catch(fout);
  }

  function cursist(id) {
    A.api('cursist', { opleiding: OPLEIDING, id: id }).then(function (s) {
      var rijen = s.dagen.map(function (d) {
        var l = d.laatste, o = d.ingeleverde_opdracht;
        return '<tr><td>' + d.dag + '</td><td>' + esc(d.titel) + '</td>' +
          '<td>' + (d.gehaald ? 'Gehaald' : d.wacht ? 'Wacht' : l ? 'Opnieuw' : d.examen_open ? 'Open' : '–') + (l ? ' (' + l.score + '/' + l.totaal + ')' : '') + '</td>' +
          '<td>' + (o ? esc(o.status) : '–') + '</td></tr>';
      }).join('');
      zet(tabs('cursisten') + '<p><a href="#/cursisten">&larr; Alle cursisten</a></p><h2>' + esc(s.naam) + '</h2>' +
        '<p>' + s.gehaald + ' van de ' + s.totaal + ' dagen gehaald. Certificaten: ' + esc(s.certificaten.filter(function (c) { return c.behaald; }).map(function (c) { return c.naam; }).join(', ') || 'nog geen') + '.</p>' +
        '<div class="table-wrapper"><table class="ac-tabel"><thead><tr><th>Dag</th><th>Les</th><th>Examen</th><th>Opdracht</th></tr></thead><tbody>' + rijen + '</tbody></table></div>');
      koppel();
    }).catch(fout);
  }

  function stuk(soort, naam) {
    A.api('stuk', { soort: soort, naam: naam }).then(function (s) {
      var wacht = soort === 'examen' ? s.status === 'Wacht op assessor' : s.status === 'Ingeleverd';
      var kop = '<p><a href="#/">&larr; Wachtrij</a></p><h2>' + esc(s.cursist) + ' · dag ' + s.dagnummer + ': ' + esc(s.titel) + '</h2>' +
        '<p class="ac-klein">Ingeleverd op ' + esc(A.datum(s.ingeleverd)) + '. Status: ' + esc(s.status) +
        (s.beoordeeld ? ', beoordeeld door ' + esc(s.assessor) + ' op ' + esc(A.datum(s.beoordeeld)) : '') + '.</p>';
      var inhoud;
      if (soort === 'examen') {
        inhoud = '<div class="ac-kaarten"><div class="ac-kaart"><h3>Meerkeuze</h3><p><strong>' + s.score + ' van de ' + s.totaal + ' goed.</strong></p>' +
          '<p>' + (s.incidenten ? 'Het volledige scherm is ' + s.incidenten + ' keer verlaten.' : 'Het volledige scherm is niet verlaten.') + '</p>' +
          (s.toezicht ? '<p><strong>Onder toezicht</strong> van ' + esc(s.toezichthouder) + (s.toezicht_vorm ? ' (' + esc(s.toezicht_vorm.toLowerCase()) + ')' : '') + '. ' +
            (s.verklaring ? 'Verklaring: <strong>' + esc(s.verklaring) + '</strong>' + (s.toezicht_opmerking ? ': ' + esc(s.toezicht_opmerking) : '') + '.'
              : 'De verklaring van de toezichthouder ontbreekt nog; een voldoende kan pas daarna.') + '</p>' : '') + '</div>' +
          '<div class="ac-kaart"><h3>Fout beantwoord</h3>' + (s.fout.length ? '<ul class="ac-lijst">' + s.fout.map(function (f) {
            return '<li>' + esc(f.vraag) + '<br><span class="ac-klein">Gekozen: ' + esc(f.gekozen || 'geen antwoord') + ' · Juist: ' + esc(f.juist) + '</span></li>';
          }).join('') + '</ul>' : '<p>Alles goed.</p>') + '</div></div>' +
          '<h3>Open vragen</h3>' + s.open.map(function (o) {
            return '<div class="ac-open"><p class="ac-vraag">' + esc(o.vraag) + '</p><p class="ac-antwoord">' + esc(o.antwoord) + '</p></div>';
          }).join('');
      } else {
        inhoud = '<div class="ac-kaart"><h3>De opdracht</h3><p>' + esc(s.opdracht) + '</p></div>' +
          '<h3>Wat de cursist inleverde</h3><div class="ac-open"><p class="ac-antwoord">' + esc(s.tekst) + '</p>' +
          (s.link ? '<p><a href="' + esc(s.link) + '" target="_blank" rel="noopener noreferrer">' + esc(s.link) + '</a></p>' : '') + '</div>';
      }
      var oordelen = soort === 'examen' ? [['Voldoende', 'btn-primary'], ['Onvoldoende', 'btn-secondary']] : [['Goedgekeurd', 'btn-primary'], ['Opnieuw', 'btn-secondary']];
      var formulier = wacht
        ? '<form class="ac-form ac-oordeel"><h3>Je oordeel</h3><label><span>Feedback voor de cursist (verplicht bij ' + oordelen[1][0].toLowerCase() + ')</span><textarea name="feedback" rows="5" maxlength="5000"></textarea></label>' +
          '<p>' + oordelen.map(function (o) { return '<button type="submit" class="btn ' + o[1] + '" value="' + o[0] + '">' + (o[0] === 'Opnieuw' ? 'Nieuwe versie vragen' : o[0]) + '</button>'; }).join(' ') +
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
