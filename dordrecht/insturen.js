// Beelden insturen op /dordrecht/. De foto's worden in de browser verkleind (dan is ook de locatie eruit) en gaan naar Open Feedback Studio.
// App 'dordrecht-beeld' heeft daar bewust geen repo: er komt geen openbaar issue, de makers zien de inzending in hun overzicht.
(function () {
  'use strict';
  var API = 'https://open-feedback-studio.pages.dev/api/feedback', MAX = 3, TOTAAL = 1000 * 1024;
  var F = document.getElementById('stuur'), zien = document.getElementById('stuur-zien'), uit = document.getElementById('stuur-uit'); if (!F) return;
  var zeg = function (k) { uit.textContent = k ? document.querySelector('#stuur-tekst [data-k=' + k + ']').textContent : ''; };
  var naarBlob = function (c, q) { return new Promise(function (ok) { c.toBlob(ok, 'image/jpeg', q); }); };
  async function klein(f, grens) {
    var b = await createImageBitmap(f, { imageOrientation: 'from-image' }), m = 2400;
    for (;;) { var s = Math.min(1, m / Math.max(b.width, b.height)), c = document.createElement('canvas'); c.width = Math.round(b.width * s); c.height = Math.round(b.height * s); var x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(b, 0, 0, c.width, c.height);
      for (var q = .86; q > .55; q -= .1) { var o = await naarBlob(c, q); if (o && o.size <= grens) { b.close(); return o; } } m = Math.round(m * .8); if (m < 300) throw new Error('te groot'); }
  }
  F.beeld.addEventListener('change', function () { zien.replaceChildren(); zeg(''); Array.from(F.beeld.files).slice(0, MAX).forEach(function (f) { var i = new Image(); i.alt = f.name; i.onload = function () { URL.revokeObjectURL(i.src); }; i.onerror = function () { i.remove(); zeg('bad'); }; i.src = URL.createObjectURL(f); zien.append(i); }); });
  F.addEventListener('submit', async function (e) {
    e.preventDefault(); var L = Array.from(F.beeld.files), knop = F.querySelector('button'), wat = F.wat.value.trim();
    if (!L.length || L.length > MAX || wat.length < 3 || !F.mag.checked || !F.mail.checkValidity()) { zeg('need'); return; }
    knop.disabled = true; zeg('busy');
    try {
      var d = new FormData(), B = []; try { for (var f of L) B.push(await klein(f, Math.floor(TOTAAL / L.length))); } catch (x) { zeg('bad'); return; }
      d.append('app', 'dordrecht-beeld'); d.append('category', 'general');
      d.append('message', ['Beeld voor Dordrecht: ' + wat, 'Plek: ' + (F.waar.value.trim() || 'niet ingevuld'), 'Van wanneer: ' + (F.jaar.value.trim() || 'niet ingevuld'), 'Maker of bron: ' + (F.maker.value.trim() || 'niet ingevuld'), 'Toestemming: ja, CC BY-SA 4.0'].join('\n'));
      if (F.mail.value.trim()) d.append('email', F.mail.value.trim()); d.append('website', F.website.value);
      B.forEach(function (b, i) { d.append('images', b, 'beeld' + (i + 1) + '.jpg'); });
      var r = await fetch(API, { method: 'POST', body: d }); if (r.status === 429) { zeg('rate'); return; } if (!r.ok) throw new Error(r.status);
      F.reset(); zien.replaceChildren(); zeg('done');
    } catch (x) { zeg('fail'); } finally { knop.disabled = false; }
  });
})();
