/*
 * Academy: Mijn opleiding. De stand van de cursist komt van de cloud (openaec_cloud.academy.stand):
 * per dag de checks per deel, het examen (gehaald, bij de assessor, opnieuw) met feedback, de opdracht met een
 * formulier om hem in te leveren, de lesproeve, de badges en de certificaten met hun controlecode. Dit is ook het terugadres na het inloggen.
 * Nederlands op /academy/mijn/, Engels op /en/academy/mijn/.
 */
(function () {
  'use strict';
  var A = window.Academy;
  var B = window.AcademyBadges;
  var app = document.getElementById('ac-app');
  var OPLEIDING = 'consultant';
  var EN = (document.documentElement.lang || '').slice(0, 2) === 'en';
  var BASIS = EN ? '/en/academy/consultant/' : '/academy/consultant/';
  var HIER = EN ? '/en/academy/mijn/' : '/academy/mijn/';
  var esc = A.esc;

  var L = EN ? {
    inloggen: 'Log in', inlogUitleg: 'Log in with your OpenAEC account. With it you take the exams, hand in assignments and see the feedback of the assessor.',
    geenAccount: 'No account yet?', accountUitleg: 'An OpenAEC account is free. After the confirmation email you come back here.',
    inlogKnop: 'Log in with your OpenAEC account', gehaald: 'Passed', bijAssessor: 'With the assessor', opnieuwDoen: 'Do it again',
    aanDeBeurt: 'Your turn now', dicht: 'Not open yet', nietIngeleverd: 'Not handed in yet', goedgekeurd: 'Approved',
    nieuweVersieGevraagd: 'New version requested',
    laatstePoging: function (d, s, t) { return 'Last attempt on ' + d + ': ' + s + ' of ' + t + ' multiple-choice questions right'; },
    schermWeg: function (n) { return ', left the screen ' + n + (n === 1 ? ' time' : ' times'); }, pogingen: 'Attempts: ',
    feedbackVan: 'Feedback from ', deAssessor: 'the assessor', examenOpnieuw: 'Take the exam again', naarExamen: 'Go to the exam',
    proeveToelichting: 'Your final project: short explanation', watGedaan: 'What did you do?', link: 'Link to your work (optional)',
    nieuweVersie: 'Hand in a new version', opdrachtInleveren: 'Hand in assignment', checks: 'Checks', examen: 'Exam', naarLes: 'Go to the lesson',
    proeve: 'The final project', opdracht: 'Assignment',
    checksStand: function (k, n) { return k + ' of ' + n + ' parts checked'; }, nogGeenCheck: 'no check yet',
    deel: 'Part ', ingelogdAls: 'Logged in as ', uitloggen: 'Log out', assessor: 'You are an assessor.', naarBeoordelen: 'Go to Assessing',
    dagenGehaald: function (g, t) { return g + ' of ' + t + ' days passed.'; },
    wachten: function (n) { return ' ' + n + (n > 1 ? ' exams are' : ' exam is') + ' with an assessor.'; },
    leesLes: 'Read the lesson', maakExamen: 'Take the exam', dag: 'Day ', certificaten: 'Certificates',
    proeveGoed: 'The final project, approved by an assessor', behaald: 'Achieved.', nietBehaald: 'Not achieved yet.',
    dagVoorDag: 'Day by day', week: 'Week ', bezig: 'Busy…', uitgelogd: 'You are logged out.', opnieuwInloggen: 'Please log in again.',
    inlogMislukt: 'Logging in did not work. Please try again.', badges: 'Your badges',
    geenBadges: 'Finish all days of a week, approved by an assessor, and you get your first badge. It also shows next to your name on the forum.',
    onderToezicht: 'Under supervision', wachtVerklaring: 'Waiting for the declaration of your invigilator.',
    toezichthouder: 'Invigilator: ', toezichtHouden: 'You can invigilate exams and assess teaching tests.', naarToezicht: 'Go to Supervision',
    controleer: 'Check this certificate', code: 'Code: ',
    lesproeve: 'Teaching test', lesproeveUitleg: 'An OpenAEC Consultant can train people and get them enthusiastic. Teach a lesson of about 45 minutes to a group of at least three people, about a part of the Academy or an OpenAEC app, and let them work with it themselves. An assessor or certified consultant attends, in person or on camera, and assesses four criteria.',
    criteria: { uitleg: 'Explanation', groep: 'Taking the group along', enthousiasme: 'Enthusiasm', zelf: 'Participants can do it themselves' },
    niveaus: { onvoldoende: 'insufficient', voldoende: 'sufficient', goed: 'good' },
    onderwerp: 'Topic of the lesson', datum: 'Date of the lesson', deelnemers: 'Number of participants', vorm: 'Form',
    vormen: { 'Ter plekke': 'In person', 'Op afstand': 'Remote, on camera' }, hoeGing: 'How did it go? Who attended as assessor?',
    lesproeveInleveren: 'Hand in teaching test', beoordeeldDoor: 'Assessed by ',
    gouden: 'OpenAEC Consultant (gold shield)', goudenUitleg: 'All days passed, the final project approved and the teaching test approved.'
  } : {
    inloggen: 'Inloggen', inlogUitleg: 'Log in met je OpenAEC-account. Daarmee maak je de examens, lever je opdrachten in en zie je de feedback van de assessor.',
    geenAccount: 'Nog geen account?', accountUitleg: 'Een OpenAEC-account is gratis. Na de bevestigingsmail kom je hier terug.',
    inlogKnop: 'Inloggen met je OpenAEC-account', gehaald: 'Gehaald', bijAssessor: 'Bij de assessor', opnieuwDoen: 'Opnieuw doen',
    aanDeBeurt: 'Nu aan de beurt', dicht: 'Nog dicht', nietIngeleverd: 'Nog niet ingeleverd', goedgekeurd: 'Goedgekeurd',
    nieuweVersieGevraagd: 'Nieuwe versie gevraagd',
    laatstePoging: function (d, s, t) { return 'Laatste poging op ' + d + ': ' + s + ' van de ' + t + ' meerkeuzevragen goed'; },
    schermWeg: function (n) { return ', ' + n + ' keer het scherm verlaten'; }, pogingen: 'Pogingen: ',
    feedbackVan: 'Feedback van ', deAssessor: 'de assessor', examenOpnieuw: 'Examen opnieuw doen', naarExamen: 'Naar het examen',
    proeveToelichting: 'Je proeve: korte toelichting', watGedaan: 'Wat heb je gedaan?', link: 'Link naar je werk (niet verplicht)',
    nieuweVersie: 'Nieuwe versie inleveren', opdrachtInleveren: 'Opdracht inleveren', checks: 'Checks', examen: 'Examen', naarLes: 'Naar de les',
    proeve: 'De proeve', opdracht: 'Opdracht',
    checksStand: function (k, n) { return k + ' van de ' + n + ' delen gecheckt'; }, nogGeenCheck: 'nog geen check',
    deel: 'Deel ', ingelogdAls: 'Ingelogd als ', uitloggen: 'Uitloggen', assessor: 'Je bent assessor.', naarBeoordelen: 'Naar Beoordelen',
    dagenGehaald: function (g, t) { return g + ' van de ' + t + ' dagen gehaald.'; },
    wachten: function (n) { return ' ' + n + ' examen' + (n > 1 ? 's liggen' : ' ligt') + ' bij een assessor.'; },
    leesLes: 'Lees de les', maakExamen: 'Maak het examen', dag: 'Dag ', certificaten: 'Certificaten',
    proeveGoed: 'De proeve, goedgekeurd door een assessor', behaald: 'Behaald.', nietBehaald: 'Nog niet behaald.',
    dagVoorDag: 'Dag voor dag', week: 'Week ', bezig: 'Bezig…', uitgelogd: 'Je bent uitgelogd.', opnieuwInloggen: 'Log opnieuw in.',
    inlogMislukt: 'Inloggen lukte niet. Probeer het opnieuw.', badges: 'Je badges',
    geenBadges: 'Haal alle dagen van een week, goedgekeurd door een assessor, en je krijgt je eerste badge. Die staat ook bij je naam op het forum.',
    onderToezicht: 'Onder toezicht', wachtVerklaring: 'Wacht op de verklaring van je toezichthouder.',
    toezichthouder: 'Toezicht: ', toezichtHouden: 'Je kunt toezicht houden op examens en lesproeven beoordelen.', naarToezicht: 'Naar Toezicht',
    controleer: 'Controleer dit certificaat', code: 'Code: ',
    lesproeve: 'Lesproeve', lesproeveUitleg: 'Een OpenAEC Consultant kan mensen opleiden en enthousiast maken. Geef een les van ongeveer 45 minuten aan een groep van minstens drie mensen, over een deel van de Academy of een app van OpenAEC, en laat ze er zelf mee werken. Een assessor of gecertificeerde consultant is erbij, ter plekke of met beeld, en beoordeelt vier criteria.',
    criteria: { uitleg: 'Uitleg', groep: 'De groep meenemen', enthousiasme: 'Enthousiasme', zelf: 'Deelnemers kunnen het zelf' },
    niveaus: { onvoldoende: 'onvoldoende', voldoende: 'voldoende', goed: 'goed' },
    onderwerp: 'Onderwerp van de les', datum: 'Datum van de les', deelnemers: 'Aantal deelnemers', vorm: 'Vorm',
    vormen: { 'Ter plekke': 'Ter plekke', 'Op afstand': 'Op afstand, met beeld' }, hoeGing: 'Hoe ging het? Wie was erbij als beoordelaar?',
    lesproeveInleveren: 'Lesproeve inleveren', beoordeeldDoor: 'Beoordeeld door ',
    gouden: 'OpenAEC Consultant (gouden schild)', goudenUitleg: 'Alle dagen gehaald, de proeve goedgekeurd en de lesproeve goedgekeurd.'
  };

  var CERT = EN ? '/en/academy/certificaat/' : '/academy/certificaat/';
  function codeRegel(code) {
    return code ? '<p class="ac-klein">' + L.code + '<code>' + esc(code) + '</code> · <a href="' + CERT + '#' + encodeURIComponent(code) + '">' + L.controleer + '</a></p>' : '';
  }

  function lesproeveBlok(lp) {
    var html = '<h2>' + L.lesproeve + ' ' + opdrachtChip(lp) + '</h2><p>' + L.lesproeveUitleg + '</p>';
    if (lp && lp.beoordeeld) {
      var c = lp.criteria || {};
      html += '<ul class="ac-lijst">' + Object.keys(L.criteria).map(function (k) {
        return c[k] ? '<li class="' + (c[k] === 'onvoldoende' ? '' : 'is-goed') + '">' + L.criteria[k] + ': ' + esc(L.niveaus[c[k]] || c[k]) + '</li>' : '';
      }).join('') + '</ul>';
      if (lp.feedback || lp.beoordelaar) html += '<div class="ac-feedback"><strong>' + L.beoordeeldDoor + esc(lp.beoordelaar || '') + '</strong>' + (lp.feedback ? '<p>' + esc(lp.feedback) + '</p>' : '') + '</div>';
    }
    if (lp && lp.status === 'Goedgekeurd') return html;
    var vandaag = new Date().toISOString().slice(0, 10);
    html += '<form class="ac-form ac-lesproeve">' +
      '<label><span>' + L.onderwerp + '</span><input name="onderwerp" required minlength="3" maxlength="200" value="' + esc(lp ? lp.onderwerp : '') + '"></label>' +
      '<div class="ac-velden"><label><span>' + L.datum + '</span><input name="datum" type="date" required max="' + vandaag + '" value="' + esc(lp && lp.datum ? lp.datum : '') + '"></label>' +
      '<label><span>' + L.deelnemers + '</span><input name="deelnemers" type="number" required min="3" max="500" value="' + esc(lp ? lp.deelnemers : '') + '"></label>' +
      '<label><span>' + L.vorm + '</span><select name="vorm">' + Object.keys(L.vormen).map(function (k) {
        return '<option value="' + esc(k) + '"' + (lp && lp.vorm === k ? ' selected' : '') + '>' + esc(L.vormen[k]) + '</option>';
      }).join('') + '</select></label></div>' +
      '<label><span>' + L.hoeGing + '</span><textarea name="tekst" required minlength="10" maxlength="20000" rows="4">' + esc(lp ? lp.tekst : '') + '</textarea></label>' +
      '<label><span>' + L.link + '</span><input name="link" type="url" placeholder="https://" maxlength="500" value="' + esc(lp ? lp.link : '') + '"></label>' +
      '<p><button class="btn btn-secondary" type="submit">' + (lp ? L.nieuweVersie : L.lesproeveInleveren) + '</button> <span class="ac-klein" data-uitkomst></span></p></form>';
    return html;
  }

  function vertaald(o, veld) { return (EN && o[veld + '_en']) || o[veld]; }
  function zet(html) { app.innerHTML = html; }

  function inlogScherm(melding) {
    zet((melding ? '<p class="ac-melding">' + esc(melding) + '</p>' : '') +
      '<div class="ac-kaarten">' +
      '<div class="ac-kaart"><h2>' + L.inloggen + '</h2><p>' + L.inlogUitleg + '</p><p data-login></p></div>' +
      '<div class="ac-kaart"><h2>' + L.geenAccount + '</h2><p>' + L.accountUitleg + '</p>' + A.aanmeldFormulier() + '</div>' +
      '</div>');
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'btn btn-primary'; b.textContent = L.inlogKnop;
    b.addEventListener('click', function () { A.login(HIER); });
    app.querySelector('[data-login]').appendChild(b);
  }

  function chip(d) {
    if (d.gehaald) return '<span class="ac-chip is-goed">' + L.gehaald + '</span>';
    if (d.wacht) return '<span class="ac-chip is-wacht">' + L.bijAssessor + '</span>';
    if (d.laatste) return '<span class="ac-chip is-fout">' + L.opnieuwDoen + '</span>';
    if (d.examen_open) return '<span class="ac-chip is-open">' + L.aanDeBeurt + '</span>';
    return '<span class="ac-chip">' + L.dicht + '</span>';
  }

  function opdrachtChip(o) {
    if (!o) return '<span class="ac-chip">' + L.nietIngeleverd + '</span>';
    if (o.status === 'Goedgekeurd') return '<span class="ac-chip is-goed">' + L.goedgekeurd + '</span>';
    if (o.status === 'Opnieuw') return '<span class="ac-chip is-fout">' + L.nieuweVersieGevraagd + '</span>';
    return '<span class="ac-chip is-wacht">' + L.bijAssessor + '</span>';
  }

  // De checks per deel: oefenen, telt niet voor het examen. Per deel de laatste en de beste uitslag.
  function checkBlok(d) {
    if (!d.delen) return '';
    var checks = d.checks || {}, gedaan = 0, regels = '';
    for (var n = 1; n <= d.delen; n++) {
      var c = checks[String(n)];
      if (c) gedaan++;
      regels += '<li class="' + (c && c.beste === c.totaal ? 'is-goed' : '') + '"><a href="' + BASIS + d.slug + '/#les-' + n + '">' + L.deel + n + '</a>: ' +
        (c ? c.score + '/' + c.totaal + (c.beste > c.score ? ' (' + (EN ? 'best ' : 'beste ') + c.beste + ')' : '') : L.nogGeenCheck) + '</li>';
    }
    return '<div class="ac-deel"><h4>' + L.checks + ' <span class="ac-klein">' + L.checksStand(gedaan, d.delen) + '</span></h4><ul class="ac-lijst ac-checks">' + regels + '</ul></div>';
  }

  function dagBlok(d, proeve) {
    var l = d.laatste, o = d.ingeleverde_opdracht;
    var examen = l
      ? '<p>' + L.laatstePoging(esc(A.datum(l.ingeleverd)), l.score, l.totaal) +
        (l.incidenten ? L.schermWeg(l.incidenten) : '') + '.' + (d.pogingen > 1 ? ' ' + L.pogingen + d.pogingen + '.' : '') + '</p>'
      : '';
    if (d.toezicht) {
      examen += '<p class="ac-klein"><span class="ac-chip">' + L.onderToezicht + '</span>' +
        (l && l.toezichthouder ? ' ' + L.toezichthouder + esc(l.toezichthouder) + '.' : '') +
        (l && l.status === 'Wacht op assessor' && !l.verklaring ? ' ' + L.wachtVerklaring : '') + '</p>';
    }
    var fb = l && l.feedback ? '<div class="ac-feedback"><strong>' + L.feedbackVan + esc(l.assessor || L.deAssessor) + '</strong><p>' + esc(l.feedback) + '</p></div>' : '';
    var ofb = o && o.feedback ? '<div class="ac-feedback"><strong>' + L.feedbackVan + esc(o.assessor || L.deAssessor) + '</strong><p>' + esc(o.feedback) + '</p></div>' : '';
    var examenKnop = d.examen_open
      ? '<a class="btn btn-primary" href="' + BASIS + d.slug + '/examen/">' + (l ? L.examenOpnieuw : L.naarExamen) + '</a>'
      : '';
    var formulier = o && o.status === 'Goedgekeurd' ? '' :
      '<form class="ac-form ac-opdracht" data-dag="' + esc(d.slug) + '">' +
      '<label><span>' + (proeve ? L.proeveToelichting : L.watGedaan) + '</span><textarea name="tekst" required minlength="10" maxlength="20000" rows="4">' + esc(o ? o.tekst : '') + '</textarea></label>' +
      '<label><span>' + L.link + '</span><input name="link" type="url" placeholder="https://" maxlength="500" value="' + esc(o ? o.link : '') + '"></label>' +
      '<p><button class="btn btn-secondary" type="submit">' + (o ? L.nieuweVersie : L.opdrachtInleveren) + '</button> <span class="ac-klein" data-uitkomst></span></p></form>';
    return '<details class="ac-dag' + (d.gehaald ? ' is-goed' : '') + '"' + (d.examen_open || d.wacht ? ' open' : '') + '>' +
      '<summary><span class="ac-dagnr">' + d.dag + '</span><span class="ac-dagtitel">' + esc(vertaald(d, 'titel')) + '</span>' + chip(d) + '</summary>' +
      '<div class="ac-dag-in">' + checkBlok(d) +
      '<div class="ac-deel"><h4>' + L.examen + '</h4>' + examen + fb + '<p class="ac-knoppen"><a class="btn btn-ghost" href="' + BASIS + d.slug + '/">' + L.naarLes + '</a> ' + examenKnop + '</p></div>' +
      '<div class="ac-deel"><h4>' + (proeve ? L.proeve : L.opdracht) + ' ' + opdrachtChip(o) + '</h4><p>' + esc(vertaald(d, 'opdracht')) + '</p>' + ofb + formulier + '</div>' +
      '</div></details>';
  }

  function teken(stand) {
    var pct = Math.round(stand.gehaald / stand.totaal * 100);
    var volgende = stand.dagen.filter(function (d) { return d.examen_open; })[0];
    var wachten = stand.dagen.filter(function (d) { return d.wacht; }).length;
    var html = '<div class="ac-kop"><p>' + L.ingelogdAls + '<strong>' + esc(stand.naam) + '</strong></p><p><button type="button" class="btn btn-ghost" data-uitloggen>' + L.uitloggen + '</button></p></div>';
    if (stand.assessor) html += '<p class="ac-assessor">' + L.assessor + ' <a class="btn btn-secondary" href="/academy/beoordelen/">' + L.naarBeoordelen + '</a></p>';
    if (stand.mag_toezicht) html += '<p class="ac-assessor">' + L.toezichtHouden + ' <a class="btn btn-secondary" href="/academy/toezicht/">' + L.naarToezicht + '</a></p>';
    html += '<h2>' + esc(vertaald(stand, 'titel')) + '</h2>' +
      '<div class="ac-voortgang"><div class="ac-balk"><span style="width:' + pct + '%"></span></div>' +
      '<p><strong>' + L.dagenGehaald(stand.gehaald, stand.totaal) + '</strong>' + (wachten ? L.wachten(wachten) : '') + '</p></div>';
    if (volgende) {
      html += '<div class="ac-volgende"><p class="ac-klein">' + L.aanDeBeurt + '</p><h3>' + L.dag + volgende.dag + ': ' + esc(vertaald(volgende, 'titel')) + '</h3>' +
        '<p><a class="btn btn-ghost" href="' + BASIS + volgende.slug + '/">' + L.leesLes + '</a> <a class="btn btn-primary" href="' + BASIS + volgende.slug + '/examen/">' + L.maakExamen + '</a></p></div>';
    }
    html += '<h2>' + L.badges + '</h2>' + (B && (stand.badges || []).length ? B.kast(stand.badges, EN ? 'en' : 'nl') : '<p class="ac-klein">' + L.geenBadges + '</p>');
    html += '<h2>' + L.certificaten + '</h2><div class="ac-kaarten">' + stand.certificaten.map(function (c) {
      return '<div class="ac-kaart' + (c.behaald ? ' is-goed' : '') + '"><h3>' + esc(vertaald(c, 'naam')) + '</h3><ul class="ac-lijst">' +
        c.dagen.map(function (d) { return '<li class="' + (d.gehaald ? 'is-goed' : '') + '">' + L.dag + d.dag + ': ' + esc(vertaald(d, 'titel')) + '</li>'; }).join('') +
        '<li class="' + (c.proeve_goedgekeurd ? 'is-goed' : '') + '">' + L.proeveGoed + '</li></ul>' +
        '<p><strong>' + (c.behaald ? L.behaald : L.nietBehaald) + '</strong></p>' + codeRegel(c.code) + '</div>';
    }).join('') + '<div class="ac-kaart' + (stand.afgerond && stand.afgerond.behaald ? ' is-goed' : '') + '"><h3>' + L.gouden + '</h3><p>' + L.goudenUitleg + '</p>' +
      '<p><strong>' + (stand.afgerond && stand.afgerond.behaald ? L.behaald : L.nietBehaald) + '</strong></p>' + codeRegel(stand.afgerond && stand.afgerond.code) + '</div></div>';
    html += lesproeveBlok(stand.lesproeve);
    html += '<h2>' + L.dagVoorDag + '</h2>';
    var weken = {};
    (stand.weken || []).forEach(function (w) { weken[w.week] = vertaald(w, 'titel'); });
    [1, 2, 3, 4].forEach(function (w) {
      var dagen = stand.dagen.filter(function (d) { return d.week === w; });
      if (!dagen.length) return;
      var badge = (stand.badges || []).filter(function (b) { return b.soort === 'week' && b.week === w; })[0];
      html += '<h3 class="ac-week">' + (badge && B ? B.svg(badge, 22) + ' ' : '') + L.week + w + (weken[w] ? ' · ' + esc(weken[w]) : '') + '</h3>' +
        dagen.map(function (d) { return dagBlok(d, d.slug === 'eindexamen'); }).join('');
    });
    zet(html);
    app.querySelector('[data-uitloggen]').addEventListener('click', function () { A.logout(); inlogScherm(L.uitgelogd); });
    app.querySelectorAll('form.ac-opdracht').forEach(function (f) {
      f.addEventListener('submit', function (ev) {
        ev.preventDefault();
        var uit = f.querySelector('[data-uitkomst]'), knop = f.querySelector('button');
        knop.disabled = true; uit.textContent = L.bezig;
        A.api('lever_opdracht_in', { opleiding: OPLEIDING, dag: f.dataset.dag, tekst: f.tekst.value, link: f.link.value }, true)
          .then(function () { laad(); })
          .catch(function (e) { uit.textContent = e.message; knop.disabled = false; });
      });
    });
    var lpf = app.querySelector('form.ac-lesproeve');
    if (lpf) lpf.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var uit = lpf.querySelector('[data-uitkomst]'), knop = lpf.querySelector('button');
      knop.disabled = true; uit.textContent = L.bezig;
      A.api('lever_lesproeve_in', {
        opleiding: OPLEIDING, onderwerp: lpf.onderwerp.value, datum: lpf.datum.value, deelnemers: lpf.deelnemers.value,
        vorm: lpf.vorm.value, tekst: lpf.tekst.value, link: lpf.link.value
      }, true).then(function () { laad(); }).catch(function (e) { uit.textContent = e.message; knop.disabled = false; });
    });
  }

  function laad() {
    if (!A.ingelogd()) { inlogScherm(); return; }
    A.api('stand', { opleiding: OPLEIDING }).then(teken).catch(function (e) {
      if (e.status === 401) inlogScherm(L.opnieuwInloggen);
      else zet('<p class="ac-melding">' + esc(e.message) + '</p>');
    });
  }

  A.verwerkTerugkeer().then(function (uitkomst) {
    if (uitkomst !== 'weg') laad();
  }).catch(function () { inlogScherm(L.inlogMislukt); });
})();
