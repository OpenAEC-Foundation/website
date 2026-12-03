/*
 * Academy: een certificaat controleren (openbaar, zonder inloggen). De code staat in het adres (#CODE) of wordt
 * ingevuld; de cloud (openaec_cloud.academy.certificaat) zegt van wie het is, wanneer het behaald is en hoe.
 * Nederlands op /academy/certificaat/, Engels op /en/academy/certificaat/.
 */
(function () {
  'use strict';
  var A = window.Academy;
  var B = window.AcademyBadges;
  var app = document.getElementById('ac-app');
  var EN = (document.documentElement.lang || '').slice(0, 2) === 'en';
  var esc = A.esc;
  var L = EN ? {
    code: 'Certificate code', controleer: 'Check', bezig: 'Checking…',
    echt: 'This certificate is genuine.', houder: 'Holder', certificaat: 'Certificate', opleiding: 'Training', behaald: 'Achieved on',
    hoe: 'How it was achieved',
    examens: function (n, t) { return 'All ' + n + ' exams passed, marked by an OpenAEC assessor; ' + t + ' of them under supervision of an invigilator, without AI or other aids.'; },
    proeve: 'The final project: an advice and plan for a construction company, presented and approved.',
    lesproeve: 'The teaching test: a lesson to a group, assessed on explanation, taking the group along, enthusiasm and whether the participants can do it themselves.',
    uitleg: 'The code is on the certificate, in the form ABCDE-FGH23.',
    onbekend: 'We do not know this certificate. Check the code and try again.'
  } : {
    code: 'Code van het certificaat', controleer: 'Controleren', bezig: 'Bezig met controleren…',
    echt: 'Dit certificaat is echt.', houder: 'Houder', certificaat: 'Certificaat', opleiding: 'Opleiding', behaald: 'Behaald op',
    hoe: 'Zo is het behaald',
    examens: function (n, t) { return 'Alle ' + n + ' examens gehaald, nagekeken door een assessor van OpenAEC; ' + t + ' daarvan onder toezicht van een toezichthouder, zonder AI of andere hulpmiddelen.'; },
    proeve: 'De proeve: een advies en plan van aanpak voor een bouwbedrijf, gepresenteerd en goedgekeurd.',
    lesproeve: 'De lesproeve: een les aan een groep, beoordeeld op uitleg, de groep meenemen, enthousiasme en of de deelnemers het daarna zelf kunnen.',
    uitleg: 'De code staat op het certificaat, in de vorm ABCDE-FGH23.',
    onbekend: 'Dit certificaat kennen we niet. Controleer de code en probeer het opnieuw.'
  };

  function formulier(waarde) {
    return '<form class="ac-form ac-cert-zoek"><label><span>' + L.code + '</span><input name="code" required maxlength="11" autocomplete="off" spellcheck="false" value="' + esc(waarde || '') + '" placeholder="ABCDE-FGH23"></label>' +
      '<button type="submit" class="btn btn-primary">' + L.controleer + '</button></form><p class="ac-klein">' + L.uitleg + '</p><div data-uitslag aria-live="polite"></div>';
  }

  function toon(c) {
    var naam = EN ? c.certificaat_en : c.certificaat;
    var schild = B ? B.svg({ soort: c.lesproeve ? 'opleiding' : 'certificaat', id: 'x-' + String(naam).split(/[-\s]/)[0] }, 64) : '';
    return '<div class="ac-cert"><div style="display:flex;gap:16px;align-items:center">' + schild +
      '<div><p class="ac-klein">' + L.echt + '</p><h2>' + esc(naam) + '</h2></div></div>' +
      '<dl class="ac-lijst"><dt>' + L.houder + '</dt><dd><strong>' + esc(c.houder) + '</strong></dd>' +
      '<dt>' + L.opleiding + '</dt><dd>' + esc(EN ? c.opleiding_en : c.opleiding) + '</dd>' +
      '<dt>' + L.behaald + '</dt><dd>' + esc(A.datum(c.behaald)) + '</dd>' +
      '<dt>' + L.code + '</dt><dd><code>' + esc(c.code) + '</code></dd></dl>' +
      '<h3>' + L.hoe + '</h3><ul class="ac-lijst"><li class="is-goed">' + L.examens(c.examens, c.onder_toezicht) + '</li><li class="is-goed">' + L.proeve + '</li>' +
      (c.lesproeve ? '<li class="is-goed">' + L.lesproeve + '</li>' : '') + '</ul></div>';
  }

  function controleer(code) {
    var uit = app.querySelector('[data-uitslag]');
    uit.innerHTML = '<p class="ac-klein">' + L.bezig + '</p>';
    A.publiek('certificaat', { code: code }).then(function (c) { uit.innerHTML = toon(c); })
      .catch(function (e) { uit.innerHTML = '<p class="ac-melding">' + esc(e.status === 404 ? L.onbekend : e.message) + '</p>'; });
  }

  function start() {
    var code = decodeURIComponent(location.hash.replace(/^#\/?/, '')).trim().toUpperCase();
    app.innerHTML = formulier(code);
    var f = app.querySelector('form');
    f.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var c = f.code.value.replace(/\s/g, '').toUpperCase();
      if (location.hash.slice(1) !== c) history.replaceState(null, '', '#' + c);
      controleer(c);
    });
    if (code) controleer(code);
  }
  window.addEventListener('hashchange', start);
  start();
})();
