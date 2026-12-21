/*
 * Academy: Toezicht, voor toezichthouders (een assessor, of een gecertificeerde OpenAEC Consultant).
 * #/            toezicht houden: een sessie openen, de code geven, zien wie inlevert en per examen verklaren
 * #/lesproeven  lesproeven beoordelen op uitleg, de groep meenemen, enthousiasme en of de deelnemers het zelf kunnen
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
  var CRITERIA = EN ? [
    ['uitleg', 'Explanation', 'Is it clear, in the right order and at the level of the group?'],
    ['groep', 'Taking the group along', 'Does everyone take part, are questions handled well, do the participants get to work themselves?'],
    ['enthousiasme', 'Enthusiasm', 'Does the candidate make people curious and keen to carry on with it?'],
    ['zelf', 'Participants can do it themselves', 'After the lesson, can the participants do the steps that were explained on their own?']
  ] : [
    ['uitleg', 'Uitleg', 'Is het helder, in de goede volgorde en op het niveau van de groep?'],
    ['groep', 'De groep meenemen', 'Doet iedereen mee, worden vragen goed opgepakt, gaan de deelnemers zelf aan de slag?'],
    ['enthousiasme', 'Enthousiasme', 'Maakt de kandidaat mensen nieuwsgierig en zin om ermee verder te gaan?'],
    ['zelf', 'Deelnemers kunnen het zelf', 'Kunnen de deelnemers na de les zelf de stappen doen die zijn uitgelegd?']
  ];
  var NIVEAUS = { onvoldoende: 'insufficient', voldoende: 'sufficient', goed: 'good' };
  // Waarden die de server in het Nederlands geeft; op een Engelse pagina alleen anders getoond.
  var WAARDEN = { 'Akkoord': 'Approved', 'Niet akkoord': 'Not approved', 'Ter plekke': 'In person', 'Op afstand': 'Remote, on camera' };
  function toon(v) { return EN && Object.prototype.hasOwnProperty.call(WAARDEN, v) ? WAARDEN[v] : v; }
  var ververs = null;

  function zet(html) { app.innerHTML = html; }
  function tijd(iso) {
    if (!iso) return '';
    var d = new Date(iso);
    return isNaN(d) ? '' : d.toLocaleTimeString(EN ? 'en-GB' : 'nl-NL', { hour: '2-digit', minute: '2-digit' });
  }
  function tabs(actief) {
    return '<nav class="ac-tabs"><a href="#/"' + (actief === 'toezicht' ? ' aria-current="page"' : '') + '>' + (EN ? 'Supervision' : 'Toezicht houden') + '</a>' +
      '<a href="#/lesproeven"' + (actief === 'lesproeven' ? ' aria-current="page"' : '') + '>' + (EN ? 'Teaching tests' : 'Lesproeven') + '</a>' +
      '<span class="ac-tabs-rest"><button type="button" class="btn btn-ghost" data-uitloggen>' + (EN ? 'Log out' : 'Uitloggen') + '</button></span></nav>';
  }
  function koppel() {
    var u = app.querySelector('[data-uitloggen]');
    if (u) u.addEventListener('click', function () { A.logout(); inlog(EN ? 'You are logged out.' : 'Je bent uitgelogd.'); });
  }

  function inlog(melding) {
    zet((melding ? '<p class="ac-melding">' + esc(melding) + '</p>' : '') +
      (EN ? '<div class="ac-kaart"><h2>Log in as invigilator</h2><p>Log in with your OpenAEC account. An OpenAEC assessor can invigilate, and so can anyone who is a certified OpenAEC Consultant.</p><p data-login></p></div>'
        : '<div class="ac-kaart"><h2>Inloggen als toezichthouder</h2><p>Log in met je OpenAEC-account. Toezicht houden kan een assessor van OpenAEC, of wie zelf gecertificeerd OpenAEC Consultant is.</p><p data-login></p></div>'));
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'btn btn-primary'; b.textContent = EN ? 'Log in with your OpenAEC account' : 'Inloggen met je OpenAEC-account';
    b.addEventListener('click', function () { A.login(PAD + '/academy/toezicht/'); });
    app.querySelector('[data-login]').appendChild(b);
  }

  function fout(e) {
    if (e.status === 401) { inlog(EN ? 'Please log in again.' : 'Log opnieuw in.'); return; }
    if (e.status === 403) {
      zet((EN ? '<p class="ac-melding">An assessor or a certified OpenAEC Consultant can invigilate. This account is not one of those (yet).</p>' +
          '<p class="ac-knoppen"><button type="button" class="btn btn-primary" data-ander>Log in with another account</button> <a class="btn btn-ghost" href="/en/academy/mijn/">Go to My training</a></p>'
        : '<p class="ac-melding">Toezicht houden kan een assessor of een gecertificeerde OpenAEC Consultant. Dat ben je met dit account (nog) niet.</p>' +
          '<p class="ac-knoppen"><button type="button" class="btn btn-primary" data-ander>Met een ander account inloggen</button> <a class="btn btn-ghost" href="/academy/mijn/">Naar Mijn opleiding</a></p>'));
      app.querySelector('[data-ander]').addEventListener('click', function () { A.logout(); A.login(PAD + '/academy/toezicht/', true); });
      return;
    }
    zet(tabs('') + '<p class="ac-melding">' + esc(e.message) + '</p>');
    koppel();
  }

  var UITLEG = EN ? '<details class="ac-kaart"><summary><strong>How to invigilate</strong></summary>' +
    '<ul class="ac-lijst">' +
    '<li><strong>In person:</strong> walk around, phones away, no second screen. Everyone works in full screen.</li>' +
    '<li><strong>Remote:</strong> camera on with face and hands in view, and the screen shared. At the start, ask candidates to briefly show the room.</li>' +
    '<li>Only give the code once everyone is ready. One code applies to the whole group and to all supervised exams, for at most five hours.</li>' +
    '<li>Declare for each exam: <em>Approved</em> if you saw no AI, search engines, notes or help from others. If you did see that, choose <em>Not approved</em> and write down what you saw; the exam then fails and the candidate takes it again.</li>' +
    '<li>After that, an assessor marks the open answers. A pass is only possible after your declaration.</li>' +
    '</ul></details>'
    : '<details class="ac-kaart"><summary><strong>Zo houd je toezicht</strong></summary>' +
    '<ul class="ac-lijst">' +
    '<li><strong>Ter plekke:</strong> loop rond, telefoons weg, geen tweede scherm. Iedereen werkt op volledig scherm.</li>' +
    '<li><strong>Op afstand:</strong> camera aan met het gezicht en de handen in beeld, en het scherm gedeeld. Vraag aan het begin om de kamer kort te laten zien.</li>' +
    '<li>Geef de code pas als iedereen klaar zit. Eén code geldt voor de hele groep en voor alle examens onder toezicht, hoogstens vijf uur.</li>' +
    '<li>Verklaar per examen: <em>Akkoord</em> als je niets zag van AI, zoekmachines, aantekeningen of hulp van anderen. Zag je dat wel, kies <em>Niet akkoord</em> en schrijf op wat je zag; het examen is dan onvoldoende en de kandidaat doet het opnieuw.</li>' +
    '<li>Daarna kijkt een assessor de open antwoorden na. Een voldoende kan pas na jouw verklaring.</li>' +
    '</ul></details>';

  function examenCel(x) {
    var e = x.examen;
    if (!e) return '<td>' + (EN ? 'In progress' : 'Bezig') + '</td><td></td>';
    var stand = e.score + '/' + e.totaal + (e.incidenten ? ' · ' + e.incidenten + (EN ? '× left full screen' : '× scherm verlaten') : '') + '<br><span class="ac-klein">' + (EN ? 'handed in ' : 'ingeleverd ') + esc(tijd(e.ingeleverd)) + '</span>';
    if (e.verklaring) {
      return '<td>' + stand + '</td><td><span class="ac-chip ' + (e.verklaring === 'Akkoord' ? 'is-goed' : 'is-fout') + '">' + esc(toon(e.verklaring)) + '</span>' +
        (e.opmerking ? '<br><span class="ac-klein">' + esc(e.opmerking) + '</span>' : '') + '</td>';
    }
    return '<td>' + stand + '</td><td><form class="ac-form ac-verklaar" data-examen="' + esc(e.naam) + '">' +
      '<button type="submit" class="btn btn-primary" value="Akkoord">' + (EN ? 'Approved' : 'Akkoord') + '</button> ' +
      '<button type="button" class="btn btn-ghost" data-niet>' + (EN ? 'Not approved…' : 'Niet akkoord…') + '</button>' +
      '<div data-opmerking hidden><label><span>' + (EN ? 'What did you see?' : 'Wat zag je?') + '</span><textarea name="opmerking" rows="2" maxlength="5000"></textarea></label>' +
      '<button type="submit" class="btn btn-secondary" value="Niet akkoord">' + (EN ? 'Declare not approved' : 'Niet akkoord verklaren') + '</button></div>' +
      ' <span class="ac-klein" data-uitkomst></span></form></td>';
  }

  function sessieBlok(s) {
    var rijen = s.deelnemers.map(function (x) {
      return '<tr><td><strong>' + esc(x.cursist) + '</strong></td><td>' + (EN ? 'Day ' : 'Dag ') + esc(x.dagnummer || '') + ': ' + esc(x.titel) + '</td>' + examenCel(x) + '</tr>';
    }).join('');
    return '<div class="ac-sessie' + (s.open ? '' : ' is-dicht') + '">' +
      '<p class="ac-klein">' + esc(toon(s.vorm)) + (EN ? ' · opened ' : ' · geopend ') + esc(tijd(s.geopend)) + (s.open ? (EN ? ' · open until ' : ' · open tot ') + esc(tijd(s.sluit)) : (EN ? ' · closed' : ' · gesloten')) + '</p>' +
      (s.open ? '<p>' + (EN ? 'Give the candidates this code:' : 'Geef de kandidaten deze code:') + '</p><p class="ac-code">' + esc(s.code) + '</p>' : '<p class="ac-klein">Code ' + esc(s.code) + '</p>') +
      (rijen ? '<div class="table-wrapper"><table class="ac-tabel"><thead><tr>' +
          (EN ? '<th>Candidate</th><th>Exam</th><th>Multiple-choice result</th><th>Your declaration</th>' : '<th>Kandidaat</th><th>Examen</th><th>Uitslag meerkeuze</th><th>Jouw verklaring</th>') +
          '</tr></thead><tbody>' + rijen + '</tbody></table></div>'
        : '<p class="ac-leeg">' + (EN ? 'Nobody has joined yet. Candidates enter the code on the exam page.' : 'Nog niemand aangemeld. Kandidaten vullen de code in op de examenpagina.') + '</p>') +
      (s.open ? '<p><button type="button" class="btn btn-ghost" data-sluit="' + esc(s.code) + '">' + (EN ? 'Close session' : 'Sessie sluiten') + '</button></p>' : '') +
      '</div>';
  }

  function toezicht() {
    A.api('toezicht', { opleiding: OPLEIDING }).then(function (d) {
      var open = d.sessies.filter(function (s) { return s.open; });
      zet(tabs('toezicht') + UITLEG +
        '<form class="ac-form ac-open-sessie ac-kaart"><h2>' + (EN ? 'Open a session' : 'Een sessie openen') + '</h2>' +
        '<p>' + (EN ? 'For a group taking supervised exams: the days of a certificate and the final exam.' : 'Voor een groep die examens onder toezicht maakt: de dagen van een certificaat en het eindexamen.') + '</p>' +
        '<div class="ac-velden"><label><span>' + (EN ? 'Form' : 'Vorm') + '</span><select name="vorm"><option value="Ter plekke">' + (EN ? 'In person' : 'Ter plekke') + '</option><option value="Op afstand">' + (EN ? 'Remote, on camera' : 'Op afstand, met beeld') + '</option></select></label></div>' +
        '<p><button type="submit" class="btn btn-primary">' + (EN ? 'Open session' : 'Sessie openen') + '</button> <span class="ac-klein" data-uitkomst></span></p></form>' +
        (d.sessies.length ? '<h2>' + (EN ? 'Your sessions of the last 24 hours' : 'Je sessies van het laatste etmaal') + '</h2>' + d.sessies.map(sessieBlok).join('') : ''));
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
          if (!confirm(EN ? 'Close the session? After that, nobody can join or hand in with this code.' : 'Sessie sluiten? Daarna kan niemand zich met deze code meer aanmelden of inleveren.')) return;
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
          '<p class="ac-klein">' + esc(A.datum(p.datum)) + ' · ' + esc(p.deelnemers) + (EN ? ' participants · ' : ' deelnemers · ') + esc(toon(p.vorm)) + (EN ? ' · handed in ' : ' · ingeleverd ') + esc(A.datum(p.ingeleverd)) + '</p>' +
          '<div class="ac-open"><p class="ac-antwoord">' + esc(p.tekst) + '</p>' +
          (p.link ? '<p><a href="' + esc(p.link) + '" target="_blank" rel="noopener noreferrer">' + esc(p.link) + '</a></p>' : '') + '</div>' +
          '<form class="ac-form ac-lp-oordeel" data-naam="' + esc(p.naam) + '"><div class="ac-criteria">' + CRITERIA.map(function (c) {
            return '<div class="ac-criterium" title="' + esc(c[2]) + '"><span>' + c[1] + '</span>' + ['onvoldoende', 'voldoende', 'goed'].map(function (n) {
              return '<label><input type="radio" name="' + c[0] + '" value="' + n + '" required> ' + (EN ? NIVEAUS[n] : n) + '</label>';
            }).join('') + '</div>';
          }).join('') + '</div>' +
          '<label><span>' + (EN ? 'Feedback for the candidate (required if a criterion is insufficient)' : 'Feedback voor de kandidaat (verplicht als een criterium onvoldoende is)') + '</span><textarea name="feedback" rows="3" maxlength="5000"></textarea></label>' +
          '<p><button type="submit" class="btn btn-primary">' + (EN ? 'Give verdict' : 'Oordeel geven') + '</button> <span class="ac-klein" data-uitkomst></span></p></form></div>';
      }).join('');
      zet(tabs('lesproeven') + '<h2>' + (EN ? 'Teaching tests (' : 'Lesproeven (') + lijst.length + ')</h2>' +
        '<p>' + (EN ? 'Only assess a lesson you attended yourself, in person or on camera. Everything at least sufficient: approved. One insufficient: the candidate teaches a new lesson.'
          : 'Beoordeel alleen een les waar je zelf bij was, ter plekke of met beeld. Alles minstens voldoende: goedgekeurd. Eén onvoldoende: de kandidaat geeft een nieuwe les.') + '</p>' +
        (blokken || '<p class="ac-leeg">' + (EN ? 'No teaching tests waiting.' : 'Geen lesproeven die wachten.') + '</p>'));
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
