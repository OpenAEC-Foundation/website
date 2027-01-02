// Film op /dordrecht/film/: springen naar een moment, en reacties zonder account.
// De reacties staan in Open Feedback Studio (app 'dordrecht-film'); die houdt misbruik tegen en maakt er een issue van voor de makers.
(function () {
  'use strict';
  var API = 'https://open-feedback-studio.pages.dev/api/comments', APP = 'dordrecht-film';
  var V = document.getElementById('film'), F = document.getElementById('reageer'), L = document.getElementById('lijst'), uit = document.getElementById('reageer-uit'), M = document.getElementById('moment');
  var t = function (k) { return document.querySelector('#reageer-tekst [data-k=' + k + ']').textContent; };
  var klok = function (s) { s = Math.floor(s); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };
  var naar = function (s) { var ga = function () { V.currentTime = s; }; if (V.readyState) ga(); else { V.addEventListener('loadedmetadata', ga, { once: true }); V.load(); } V.play().catch(function () {}); V.scrollIntoView({ block: 'center' }); };
  document.getElementById('momenten').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) naar(+b.dataset.t); });
  V.addEventListener('timeupdate', function () { if (M) M.textContent = klok(V.currentTime); });
  if (!F) return; // zonder formulier alleen de film en de sprongknoppen

  var R = null, stand = '';
  var mk = function (tag, tekst, klas) { var e = document.createElement(tag); if (tekst) e.textContent = tekst; if (klas) e.className = klas; return e; };
  function toon() {
    if (!R) { L.replaceChildren(stand ? mk('li', t(stand)) : ''); return; }
    if (!R.length) { L.replaceChildren(mk('li', t('none'))); return; }
    L.replaceChildren.apply(L, R.map(function (c) {
      var li = mk('li'), d = new Date(c.created_at.replace(' ', 'T') + 'Z'), tijd = mk('time', d.toLocaleDateString(document.documentElement.lang || 'nl', { day: 'numeric', month: 'long', year: 'numeric' }));
      tijd.dateTime = d.toISOString(); li.append(mk('strong', c.name || t('anon')), ' · ', tijd, mk('p', c.message));
      if (c.moment !== null) { var b = mk('button', '▶ ' + klok(c.moment), 'naar'); b.type = 'button'; b.onclick = function () { naar(c.moment); }; li.append(b); }
      var m = mk('button', c.gemeld ? t('repd') : t('rep')); m.type = 'button'; m.disabled = !!c.gemeld;
      m.onclick = function () { m.disabled = true; post({ report: c.id }).then(function (r) { if (r.ok) { c.gemeld = true; m.textContent = t('repd'); } else m.disabled = false; }, function () { m.disabled = false; }); };
      li.append(m); return li;
    }));
  }
  var post = function (b) { return fetch(API, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(b) }); };
  fetch(API + '?app=' + APP, { cache: 'no-store' }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) { if (!Array.isArray(d.comments)) throw new Error('vorm'); R = d.comments; toon(); }).catch(function () { stand = 'off'; toon(); });
  // andere taal gekozen: de vaste woorden in de lijst gaan mee
  new MutationObserver(function () { setTimeout(toon, 0); }).observe(document.getElementById('reageer-tekst'), { subtree: true, childList: true, characterData: true });

  F.addEventListener('submit', async function (e) {
    e.preventDefault(); var knop = F.querySelector('button'), tekst = F.tekst.value.trim();
    if (tekst.length < 3) { uit.textContent = t('need'); F.tekst.focus(); return; }
    knop.disabled = true; uit.textContent = t('busy');
    try {
      var b = { app: APP, name: F.naam.value.trim(), message: tekst, website: F.website.value }; if (F.bij.checked) b.moment = Math.floor(V.currentTime);
      var r = await post(b); if (r.status === 429) { uit.textContent = t('rate'); return; } if (r.status === 409) { uit.textContent = t('dup'); return; } if (!r.ok) throw new Error(r.status);
      var d = await r.json(); F.tekst.value = ''; F.bij.checked = false; uit.textContent = t(d.held ? 'held' : 'done');
      if (d.comment) { R = [d.comment].concat(R || []); toon(); }
    } catch (x) { uit.textContent = t('fail'); } finally { knop.disabled = false; }
  });
})();
