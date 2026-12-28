/* Nagebootste achterkant voor de OpenAEC Desktop App in een tutorial.
   De schermen zijn die van de echte app; alleen de gegevens komen hiervandaan (verzonnen voorbeelden, geen netwerk).
   scripts/build-tutorial-app.js zet dit bestand vóór de scripts van de app. Beginstand via #staat=uit|in|map|sync. */
(function () {
  'use strict';
  var staat = (location.hash.match(/staat=(\w+)/) || [])[1] || 'uit';
  var venster = /versturen/.test(location.pathname) ? 'versturen' : 'main';
  var BASIS = 'https://jouwbedrijf.cloud.open-aec.eu', MAP = 'C:\\Users\\Sam\\OpenAEC';
  var RUIMTES = [
    { name: 'R1', naam: 'Woonhuis De Linde', soort: 'project', rol: 'schrijver' },
    { name: 'R2', naam: 'Kantoor Havenkade', soort: 'project', rol: 'schrijver' },
    { name: 'R3', naam: 'Bureau', soort: 'afdeling', rol: 'lezer' }
  ];
  var s = { in: staat !== 'uit', hoofdmap: staat === 'map' || staat === 'sync' ? MAP : null, koppelingen: [] };
  function koppel(id, naam) { return { ruimte: id, ruimte_naam: naam, lokaal: MAP + '\\' + naam, uitgesloten: [], basis: BASIS }; }
  if (staat === 'sync') s.koppelingen = [koppel('R1', RUIMTES[0].naam)];

  var cb = {}, teller = 1, luister = {}, traag = window.__tutorialSnel ? 0.1 : 1;
  function wacht(ms) { return new Promise(function (ok) { setTimeout(ok, ms * traag); }); }
  function meld(ev, payload) { (luister[ev] || []).forEach(function (id) { if (cb[id]) cb[id]({ event: ev, id: id, payload: payload }); }); }
  function status() {
    return { basis: s.in ? BASIS : null, verbonden: s.in, koppelingen: s.koppelingen,
      omgevingen: s.in ? [{ basis: BASIS, verbonden: true, verlopen: false, koppelingen: s.koppelingen.length }] : [] };
  }
  function hoofdmap() { return { hoofdmap: s.hoofdmap, voorstel: MAP, actief: !!s.hoofdmap, ondersteund: true, fout: null }; }
  function stand(t, tekst) {
    return { toestand: t || 'bijgewerkt', samenvatting: tekst || 'Alles bijgewerkt', gepauzeerd: false, uploaden: 0, downloaden: 0,
      actief: [], recent: [], ronde: null, sessie_verlopen: false, mislukt: [] };
  }
  var dag = function (n) { return new Date(Date.now() + n * 864e5).toISOString().slice(0, 10); };
  var toen = function (n) { return dag(-n) + ' 10:24:00'; };
  function item(pad) {
    var naam = pad.split('\\').pop();
    return { pad: pad, naam: naam, map: !/\.\w+$/.test(naam), grootte: 4823449, bestanden: 1, fout: null, in_opslag: false };
  }
  var wachtrij = venster === 'versturen' ? [MAP + '\\Woonhuis De Linde\\Plattegrond begane grond.pdf'] : [];
  var verstuurd = [];

  var doen = {
    status: status,
    log_in: function () { return new Promise(function (ok) { window.__loginKlaar = function () { s.in = true; ok(RUIMTES); }; }); },
    ruimtes: function () { return RUIMTES; },
    gedeeld_met_mij: function () { return []; },
    hoofdmap_status: hoofdmap,
    zet_hoofdmap: function (a) { return wacht(500).then(function () { s.hoofdmap = a.pad; return hoofdmap(); }); },
    koppel_in_hoofdmap: function (a) { return wacht(500).then(function () { s.koppelingen = s.koppelingen.concat(koppel(a.ruimte, a.ruimteNaam)); return s.koppelingen; }); },
    ontkoppel: function (a) { s.koppelingen = s.koppelingen.filter(function (k) { return k.lokaal !== a.lokaal; }); return s.koppelingen; },
    sync_nu: function () {
      meld('activiteit', stand('bezig', 'Bezig met synchroniseren'));
      return wacht(1400).then(function () {
        meld('activiteit', stand());
        return s.koppelingen.map(function (k) { return { lokaal: k.lokaal, ruimte_naam: k.ruimte_naam, fout: null,
          rapport: { geupload: 0, gedownload: 24, verwijderd: 0, conflicten: 0, fouten: [], overgeslagen: [], meldingen: [] } }; });
      });
    },
    overzicht: function () { return { bezig: false, koppelingen: s.koppelingen.map(function (k) { return { lokaal: k.lokaal, aantal: 24, bestaat: true }; }) }; },
    activiteit_stand: function () { return stand(); },
    quotum: function () { return { gebruikt_bytes: 48 * 1073741824, limiet_bytes: 250 * 1073741824 }; },
    overgeslagen: function () { return []; },
    bladeren: function (a) {
      if (a.map) return { mappen: [], bestanden: [] };
      return { mappen: ['01 Ontwerp', '02 Tekeningen', '03 Berekeningen'].map(function (n, i) { return { id: 'M' + i, naam: n, gewijzigd: toen(i + 2) }; }),
        bestanden: [{ id: 'B1', naam: 'Plattegrond begane grond.pdf', grootte: 4823449, versie: 3, gewijzigd: toen(1), vergrendeld_door: null, vergrendeld_tot: null }] };
    },
    mapsjablonen: function () { return []; },
    versie: function () { return window.__tutorialVersie || ''; },
    'plugin:app|version': function () { return window.__tutorialVersie || ''; },
    controleer_updates: function () { return null; },
    autostart: function () { return true; }, menu_versturen: function () { return true; },
    sync_instellingen: function () { return { gelijktijdig: 8, gereserveerd: 'overslaan' }; },
    tools_geinstalleerd: function () { return []; }, tools_releases: function () { return []; },
    assistent_status: function () { return { ingelogd: false, omgeving: null, gateway: '', cloud: BASIS }; },
    assistent_gesprekken: function () { return []; }, assistent_modellen: function () { return []; },
    kopieer: function () {}, open_map: function () {}, pauzeer: function (a) { var t = stand(a.aan ? 'gepauzeerd' : undefined, a.aan ? 'Gepauzeerd' : undefined); t.gepauzeerd = a.aan; meld('activiteit', t); },
    // Venster Versturen
    versturen_verzoek: function () { var w = wachtrij; wachtrij = []; return w; },
    versturen_items: function (a) { return a.paden.map(item); },
    versturen_grenzen: function () { return { max_bytes: 1e11, standaard_dagen: 7, max_dagen: 30, max_ontvangers: 20, concept_uren: 24, zip_max_bytes: 1e11, quotum: null }; },
    mijn_overdrachten: function () { return verstuurd; },
    onderbroken_versturen: function () { return null; },
    klant_projecten: function () { return { speckle: false, projecten: [], melding: null }; }, klant_mijn: function () { return []; },
    start_versturen: function (a) {
      var o = a.opdracht, d = o.paden.map(function (p) { var i = item(p); return { pad: i.pad, naam: i.naam, map: i.map, grootte: i.grootte, bestand: null, klaar: false }; });
      var tot = d.reduce(function (n, x) { return n + x.grootte; }, 0), k = 0, url = BASIS + '/overdracht/k8Qw2LmZp4Tn';
      (function stap() {
        setTimeout(function () {
          k += 0.2;
          d.forEach(function (x, i) { meld('versturen-stap', { overdracht: 'O1', index: i, status: k >= 1 ? 'klaar' : 'bezig', gedaan: Math.round(x.grootte * Math.min(1, k)), totaal: x.grootte, fout: null }); });
          if (k < 1) return stap();
          verstuurd = [{ overdracht: 'O1', naam: o.naam, status: 'Actief', verloopt_op: dag(7), totale_grootte: tot, aantal_bestanden: d.length, aantal_downloads: 0,
            laatst_gedownload: null, ontvangers: o.ontvangers, beveiligd: !!o.wachtwoord, url: url, gemaakt: toen(0), voltooid_op: toen(0) }];
          meld('versturen-klaar', { overdracht: 'O1', url: url, verloopt_op: dag(7), aantal_bestanden: d.length, totale_grootte: tot, mail: o.ontvangers });
        }, 260 * traag);
      })();
      return { overdracht: 'O1', naam: o.naam, basis: BASIS, onderdelen: d, concept_geldig_tot: null };
    },
    'plugin:dialog|open': function () { return null; }, 'plugin:dialog|ask': function () { return false; },
    'plugin:event|listen': function (a) { (luister[a.event] = luister[a.event] || []).push(a.handler); return a.handler; },
    'plugin:event|unlisten': function () {}, 'plugin:window|is_maximized': function () { return false; }
  };
  // Vensterknoppen en andere vensteropdrachten doen in de tutorial niets.
  var stil = /^plugin:(window|webview)\||^sluit_|^toon_|^open_/;
  window.__onbekend = [];
  window.__TAURI_INTERNALS__ = {
    metadata: { currentWindow: { label: venster }, currentWebview: { windowLabel: venster, label: venster } },
    transformCallback: function (f) { var id = teller++; cb[id] = f; return id; },
    unregisterCallback: function (id) { delete cb[id]; },
    convertFileSrc: function (p) { return p; },
    invoke: function (cmd, a) {
      if (doen[cmd]) { try { return Promise.resolve(doen[cmd](a || {})); } catch (e) { return Promise.reject(String(e)); } }
      if (stil.test(cmd)) return Promise.resolve(null);
      window.__onbekend.push(cmd); // de controle meldt dit: de app vraagt iets nieuws
      return Promise.reject('Niet beschikbaar in deze tutorial');
    }
  };
  window.__TAURI_EVENT_PLUGIN_INTERNALS__ = { unregisterListener: function () {} };
})();
