/*
 * Academy-badges: de schilden die een cursist verdient (openaec_cloud.academy.badges_van).
 * Een weekbadge (amber, met het weeknummer) als alle dagen van die week gehaald zijn, een certificaatschild
 * (donker, met de eerste letter), het gouden schild voor de hele opleiding en Trainer (wit met een amber rand en een
 * bord) voor wie zelf toezicht hield of een lesproeve beoordeelde. Gebruikt door Mijn opleiding
 * en het forum; tekent alleen, haalt zelf niets op.
 */
(function () {
  'use strict';
  var volgnummer = 0;
  var VOLGORDE = { opleiding: 0, trainer: 1, certificaat: 2, week: 3 };
  var SCHILD = 'M12 1.2 21.5 4.6V11c0 5.8-4 10.2-9.5 11.8C6.5 21.2 2.5 16.8 2.5 11V4.6Z';

  function esc(tekst) {
    return String(tekst == null ? '' : tekst).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function naam(b, lang) { return (lang === 'nl' ? b.naam : b.naam_en) || b.naam || ''; }

  function teken(b) {
    var id = 'acb' + (++volgnummer);
    if (b.soort === 'opleiding') {
      return '<defs><linearGradient id="' + id + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F59E0B"/><stop offset="1" stop-color="#EA580C"/></linearGradient></defs>' +
        '<path d="' + SCHILD + '" fill="url(#' + id + ')" stroke="#B45309" stroke-width="1"/>' +
        '<path d="M12 6.2l1.7 3.5 3.8.5-2.8 2.6.7 3.8L12 14.8l-3.4 1.8.7-3.8-2.8-2.6 3.8-.5z" fill="#fff"/>';
    }
    if (b.soort === 'trainer') {
      return '<path d="' + SCHILD + '" fill="#fff" stroke="#D97706" stroke-width="1.6"/>' +
        '<rect x="7" y="7.2" width="10" height="6.6" rx="0.8" fill="none" stroke="#36363E" stroke-width="1.3"/>' +
        '<path d="M9 11.6l2-2 1.6 1.4 2.4-2.6" fill="none" stroke="#D97706" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>' +
        '<path d="M12 13.8v2.4M9.6 17.6 12 16.2l2.4 1.4" fill="none" stroke="#36363E" stroke-width="1.3" stroke-linecap="round"/>';
    }
    if (b.soort === 'certificaat') {
      var letter = String(b.id || '').split('-').pop().charAt(0).toUpperCase() || '★';
      return '<path d="' + SCHILD + '" fill="#36363E" stroke="#D97706" stroke-width="1.4"/>' +
        '<text x="12" y="15.6" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-weight="700" font-size="10" fill="#F59E0B">' + esc(letter) + '</text>';
    }
    return '<path d="' + SCHILD + '" fill="#D97706" stroke="#B45309" stroke-width="1"/>' +
      '<text x="12" y="15.8" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-weight="700" font-size="11" fill="#fff">' + esc(b.week || '') + '</text>';
  }

  function svg(b, px) {
    return '<svg class="acb-schild" viewBox="0 0 24 24" width="' + px + '" height="' + px + '" aria-hidden="true" focusable="false">' + teken(b) + '</svg>';
  }

  function sorteer(badges) {
    return (badges || []).slice().sort(function (a, b) {
      return (VOLGORDE[a.soort] - VOLGORDE[b.soort]) || ((b.week || 0) - (a.week || 0));
    });
  }

  // Klein, achter een naam: hoogstens `max` schilden, de belangrijkste eerst.
  function rij(badges, lang, max) {
    var lijst = sorteer(badges);
    if (!lijst.length) return '';
    var getoond = lijst.slice(0, max || 4);
    var titel = lijst.map(function (b) { return naam(b, lang); }).join(', ');
    return '<span class="acb-rij" title="' + esc(titel) + '" aria-label="' + esc(titel) + '">' +
      getoond.map(function (b) { return svg(b, 16); }).join('') +
      (lijst.length > getoond.length ? '<span class="acb-meer">+' + (lijst.length - getoond.length) + '</span>' : '') + '</span>';
  }

  // Groot, met naam: voor een profiel of Mijn opleiding.
  function kast(badges, lang) {
    return '<ul class="acb-kast">' + sorteer(badges).map(function (b) {
      return '<li class="acb-' + esc(b.soort) + '">' + svg(b, 44) + '<span>' + esc(naam(b, lang)) + '</span></li>';
    }).join('') + '</ul>';
  }

  var stijl = document.createElement('style');
  stijl.textContent =
    '.acb-rij{display:inline-flex;align-items:center;gap:2px;vertical-align:-3px;margin-left:4px}' +
    '.acb-schild{display:block;flex:none}' +
    '.acb-meer{font-size:.68rem;font-weight:600;color:var(--text-on-light,#36363E);margin-left:2px}' +
    '.acb-kast{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:12px}' +
    '.acb-kast li{display:flex;align-items:center;gap:8px;padding:6px 12px 6px 6px;border:1px solid rgba(42,42,50,.12);border-radius:999px;background:#fff;font-size:.88rem;font-weight:600}' +
    '.acb-kast li.acb-opleiding{border-color:#F59E0B;background:#FFFBEB}' +
    '.acb-kast li.acb-trainer{border-color:#D97706}' +
    '.acb-kast .acb-schild{width:32px;height:32px}';
  document.head.appendChild(stijl);

  window.AcademyBadges = { svg: svg, rij: rij, kast: kast, sorteer: sorteer, naam: naam };
})();
