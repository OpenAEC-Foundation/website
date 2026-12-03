/*
 * Academy: inloggen met het OpenAEC-account en de Academy-API op de cloud (openaec_cloud.academy).
 * Inloggen via de cloud (OAuth met PKCE, publieke client `academy`). De cloud kent één terugadres:
 * /academy/mijn/. Daar wisselt dit script de code in en gaat het terug naar de pagina waar de cursist was.
 * Een token met de scope `academy` kan alleen de Academy-API aanroepen, niets anders op de cloud.
 * Gebruik: window.Academy.api('stand', { opleiding: 'consultant' }).then(...)
 */
(function () {
  'use strict';

  // De cloud kent alleen https://open-aec.com/academy/mijn/ als terugadres: op www zou inloggen een 400 geven.
  if (location.hostname === 'www.open-aec.com') {
    location.replace('https://open-aec.com' + location.pathname + location.search + location.hash);
    return;
  }

  var LOKAAL = /^(localhost|127\.0\.0\.1)$/.test(location.hostname);
  // Lokaal (npx serve) de ontwikkelbench; met `openaec-academy-cloud` in localStorage een andere.
  var CLOUD = 'https://cloud.open-aec.eu';
  if (LOKAAL) {
    try { CLOUD = localStorage.getItem('openaec-academy-cloud') || 'http://cloud.open-aec.localhost:8000'; } catch (e) { CLOUD = 'http://cloud.open-aec.localhost:8000'; }
  }
  var API = CLOUD + '/api/method/openaec_cloud.academy.';
  var OAUTH = CLOUD + '/api/method/frappe.integrations.oauth2.';
  var CLIENT = 'academy';
  var SCOPE = 'openid email profile academy';
  var EN = (document.documentElement.lang || '').slice(0, 2) === 'en';
  var TERUG = location.origin + '/academy/mijn/';
  var SESSIE = 'openaec-academy-sessie';
  var PKCE = 'openaec-academy-pkce';

  function willekeurig(n) {
    var a = new Uint8Array(n);
    crypto.getRandomValues(a);
    return b64url(a);
  }
  function b64url(bytes) {
    var s = '';
    bytes.forEach(function (b) { s += String.fromCharCode(b); });
    return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }
  function leesSessie() {
    try { return JSON.parse(localStorage.getItem(SESSIE) || 'null'); } catch (e) { return null; }
  }
  function bewaarSessie(s) {
    try { if (s) localStorage.setItem(SESSIE, JSON.stringify(s)); else localStorage.removeItem(SESSIE); } catch (e) {}
  }

  // Na uitloggen blijft de sessie op de cloud bestaan; de volgende keer vraagt de cloud dan welk account.
  var ANDER = 'openaec-academy-ander-account';

  async function login(terug, anderAccount) {
    var verifier = willekeurig(48);
    var state = willekeurig(16);
    var hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(verifier));
    var plek = terug || (location.pathname + location.hash);
    if (!/^\/(en\/)?academy\//.test(plek)) plek = (EN ? '/en' : '') + '/academy/mijn/';
    sessionStorage.setItem(PKCE, JSON.stringify({ verifier: verifier, state: state, terug: plek }));
    var q = new URLSearchParams({
      client_id: CLIENT, response_type: 'code', redirect_uri: TERUG, scope: SCOPE, state: state,
      code_challenge: b64url(new Uint8Array(hash)), code_challenge_method: 'S256'
    });
    if (anderAccount || localStorage.getItem(ANDER)) q.set('prompt', 'select_account');
    localStorage.removeItem(ANDER);
    location.assign(CLOUD + '/api/method/frappe.integrations.oauth2.authorize?' + q.toString());
  }

  // Een account maken op de cloud: een gewone formulier-POST zoals op het forum (bron=forum: een account zonder
  // omgeving). Na de bevestigingsmail komt de cursist terug op Mijn opleiding.
  function aanmeldFormulier() {
    return '<form class="ac-form" method="post" action="' + esc(CLOUD) + '/aanmelden/start">' +
      '<input type="hidden" name="taal" value="' + (EN ? 'en' : 'nl') + '"><input type="hidden" name="bron" value="forum">' +
      '<input type="hidden" name="terug" value="' + esc(TERUG) + '">' +
      '<label><span>' + (EN ? 'Name' : 'Naam') + '</span><input name="naam" autocomplete="name" required maxlength="140"></label>' +
      '<label><span>' + (EN ? 'Email address' : 'E-mailadres') + '</span><input type="email" name="email" autocomplete="email" required maxlength="254"></label>' +
      '<label class="ac-honing" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>' +
      '<label class="ac-akkoord"><input type="checkbox" name="akkoord" value="1" required> <span>' + (EN ? 'I agree to the <a href="/supercloud/privacy/">privacy statement</a>.' : 'Ik ga akkoord met de <a href="/supercloud/privacy/">privacyverklaring</a>.') + '</span></label>' +
      '<p><button class="btn btn-secondary" type="submit">' + (EN ? 'Create account' : 'Account maken') + '</button></p></form>';
  }

  async function tokenAanvraag(velden) {
    var antwoord = await fetch(OAUTH + 'get_token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams(velden).toString()
    });
    if (!antwoord.ok) throw new Error('token ' + antwoord.status);
    var data = await antwoord.json();
    return {
      toegang: data.access_token,
      verversen: data.refresh_token,
      verloopt: Date.now() + ((data.expires_in || 900) - 30) * 1000
    };
  }

  // Terug van de cloud met ?code=…&state=… (alleen op /academy/mijn/): inwisselen en terug naar de pagina.
  async function verwerkTerugkeer() {
    var q = new URLSearchParams(location.search);
    if (!q.has('code') && !q.has('error')) return null;
    var opgeslagen = null;
    try { opgeslagen = JSON.parse(sessionStorage.getItem(PKCE) || 'null'); } catch (e) {}
    sessionStorage.removeItem(PKCE);
    history.replaceState(null, '', location.pathname);
    if (!opgeslagen || q.get('state') !== opgeslagen.state || !q.has('code')) return null;
    var s = await tokenAanvraag({
      grant_type: 'authorization_code', code: q.get('code'), redirect_uri: TERUG,
      client_id: CLIENT, code_verifier: opgeslagen.verifier
    });
    bewaarSessie(s);
    if (opgeslagen.terug && opgeslagen.terug !== location.pathname) {
      location.replace(opgeslagen.terug);
      return 'weg';
    }
    return 'ingelogd';
  }

  var verversBezig = null;
  async function toegangstoken() {
    var s = leesSessie();
    if (!s) return null;
    if (Date.now() < s.verloopt) return s.toegang;
    if (!s.verversen) { bewaarSessie(null); return null; }
    verversBezig = verversBezig || tokenAanvraag({ grant_type: 'refresh_token', refresh_token: s.verversen, client_id: CLIENT })
      .then(function (nieuw) { if (!nieuw.verversen) nieuw.verversen = s.verversen; bewaarSessie(nieuw); return nieuw.toegang; })
      .catch(function () { bewaarSessie(null); return null; })
      .finally(function () { verversBezig = null; });
    return verversBezig;
  }

  function logout() {
    var s = leesSessie();
    bewaarSessie(null);
    localStorage.setItem(ANDER, '1');
    if (s && s.verversen) {
      fetch(OAUTH + 'revoke_token', {
        method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({ token: s.verversen, client_id: CLIENT }).toString()
      }).catch(function () {});
    }
  }

  function foutmelding(data) {
    try {
      var berichten = JSON.parse(data._server_messages || '[]');
      if (berichten.length) {
        var m = JSON.parse(berichten[0]).message;
        if (m) return String(m).replace(/<[^>]*>/g, '');
      }
    } catch (e) {}
    return EN ? 'Something went wrong. Please try again later.' : 'Er ging iets mis. Probeer het later opnieuw.';
  }

  async function api(methode, velden, post, opnieuw) {
    var token = await toegangstoken();
    if (!token) { var geen = new Error(EN ? 'Sign in with your OpenAEC account.' : 'Log in met je OpenAEC-account.'); geen.status = 401; throw geen; }
    var koppen = { Accept: 'application/json', Authorization: 'Bearer ' + token };
    var url = API + methode;
    var opties = { method: post ? 'POST' : 'GET', headers: koppen };
    var q = new URLSearchParams(velden || {}).toString();
    if (post) { koppen['Content-Type'] = 'application/x-www-form-urlencoded'; opties.body = q; }
    else if (q) url += '?' + q;
    var antwoord;
    try { antwoord = await fetch(url, opties); } catch (e) {
      var net = new Error(EN ? 'The cloud cannot be reached. Check your connection and try again.' : 'De cloud is niet bereikbaar. Controleer je verbinding en probeer het opnieuw.');
      net.status = 0; throw net;
    }
    var data = {};
    try { data = await antwoord.json(); } catch (e) {}
    if (antwoord.status === 401 && !opnieuw) {
      var s = leesSessie();
      if (s) { s.verloopt = 0; bewaarSessie(s); }
      return api(methode, velden, post, true);
    }
    if (!antwoord.ok) {
      var fout = new Error(foutmelding(data));
      fout.status = antwoord.status;
      fout.soort = data.exc_type;
      if (antwoord.status === 401) bewaarSessie(null);
      throw fout;
    }
    return data.message;
  }

  // Zonder inloggen (alleen voor openbare methodes, zoals een certificaat controleren).
  async function publiek(methode, velden) {
    var url = API + methode + (velden ? '?' + new URLSearchParams(velden).toString() : '');
    var antwoord;
    try { antwoord = await fetch(url, { headers: { Accept: 'application/json' } }); } catch (e) {
      var net = new Error(EN ? 'The cloud cannot be reached. Check your connection and try again.' : 'De cloud is niet bereikbaar. Controleer je verbinding en probeer het opnieuw.');
      net.status = 0; throw net;
    }
    var data = {};
    try { data = await antwoord.json(); } catch (e) {}
    if (!antwoord.ok) { var fout = new Error(foutmelding(data)); fout.status = antwoord.status; throw fout; }
    return data.message;
  }

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function datum(iso) {
    if (!iso) return '';
    var d = new Date(iso);
    return isNaN(d) ? '' : d.toLocaleDateString(EN ? 'en-GB' : 'nl-NL', { day: 'numeric', month: 'long', year: 'numeric' });
  }

  window.Academy = {
    CLOUD: CLOUD,
    ingelogd: function () { return !!leesSessie(); },
    login: login,
    logout: logout,
    aanmeldFormulier: aanmeldFormulier,
    verwerkTerugkeer: verwerkTerugkeer,
    api: api,
    publiek: publiek,
    esc: esc,
    datum: datum
  };
})();
