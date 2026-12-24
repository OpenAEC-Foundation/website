/* Speler voor tutorials: opent de echte schermen van een app (tutorial-apps/) en klikt ze zelf door.
   Wat er gebeurt staat in content/tutorials/<id>.js; de pagina geeft het mee in <script type="application/json">.
   scripts/check-tutorials.cjs gebruikt deze zelfde speler (window.tutorialSpeler), dus wat daar slaagt, werkt hier ook. */
(function () {
  'use strict';
  var root = document.querySelector('.tut');
  if (!root) return;
  var D = JSON.parse(root.querySelector('script[type="application/json"]').textContent);
  var B = 1000, H = 660;
  var doek = root.querySelector('.tut-doek'), beeld = root.querySelector('.tut-beeld'), poster = root.querySelector('.tut-poster');
  var knoppen = [].slice.call(root.querySelectorAll('.tut-stap')), speel = root.querySelector('.tut-speel');
  var snel = false, rustig = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var stap = 0, beurt = 0, bezig = false, ramen = {}, muis = { x: 500, y: 600 }, schaal = 1, gezien = '';

  var laag = document.createElement('div'); laag.className = 'tut-laag'; laag.style.width = B + 'px'; laag.style.height = H + 'px';
  var ring = document.createElement('div'); ring.className = 'tut-ring';
  var pijl = document.createElement('div'); pijl.className = 'tut-muis';
  pijl.innerHTML = '<svg viewBox="0 0 24 24" width="34" height="34"><path d="M4 2l15 12.5-7 .8 4 7-3 1.5-3.8-7.2L4 21z" fill="#fff" stroke="#292930" stroke-width="1.6" stroke-linejoin="round"/></svg>';
  laag.append(ring, pijl); doek.append(laag);

  function Gestopt() {}
  function wacht(ms, n) { return new Promise(function (ok, fout) { setTimeout(function () { n === beurt ? ok() : fout(new Gestopt()); }, snel ? Math.min(ms, 25) : ms); }); }

  /* Op een smal scherm blijft de tekst leesbaar: dan schuift het beeld mee met de muis. */
  function kijk(x, y) {
    var b = doek.clientWidth, h = doek.clientHeight;
    schaal = Math.max(b / B, b < 700 ? 0.62 : 0);
    var px = Math.min(0, Math.max(b - B * schaal, b / 2 - x * schaal)), py = Math.min(0, Math.max(h - H * schaal, h / 2 - y * schaal));
    laag.style.transform = 'translate(' + px + 'px,' + py + 'px) scale(' + schaal + ')';
  }

  function open(r, n) {
    return new Promise(function (ok, fout) {
      var f = document.createElement('iframe');
      f.title = D.app; f.className = 'tut-raam';
      f.style.cssText = 'left:' + r.x + 'px;top:' + r.y + 'px;width:' + r.w + 'px;height:' + r.h + 'px';
      var t = setTimeout(function () { fout(new Error('Venster laadt niet: ' + r.url)); }, 15000);
      f.onload = function () {
        clearTimeout(t);
        if (n !== beurt) return fout(new Gestopt());
        f.classList.add('is-open');
        wacht(350, n).then(ok, fout);
      };
      window.__tutorialSnel = snel;
      f.src = r.url; ramen[r.id] = { f: f, r: r };
      laag.insertBefore(f, ring);
    });
  }
  function sluit(id) { if (ramen[id]) { ramen[id].f.remove(); delete ramen[id]; } }
  function leeg() { Object.keys(ramen).forEach(sluit); ring.classList.remove('is-aan'); }

  var norm = function (s) { return (s || '').replace(/\s+/g, ' ').trim(); };
  function zichtbaar(e) { var r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; }
  function tekst(raam) { var d = ramen[raam] && ramen[raam].f.contentDocument; return d && d.body ? norm(d.body.innerText) : ''; }

  /* Element met deze tekst; liefst een knop, en liefst precies gelijk. Voor `op` het invoerveld bij dat label. */
  function zoek(raam, wat, a) {
    var d = ramen[raam] && ramen[raam].f.contentDocument;
    if (!d) return null;
    if (a.op) {
      var l = [].filter.call(d.querySelectorAll('label'), function (e) { return zichtbaar(e) && norm(e.textContent).indexOf(wat) === 0; })[0];
      return l && l.querySelector('input,textarea,select');
    }
    var eigen = function (e) { return norm([].filter.call(e.childNodes, function (n) { return n.nodeType === 3; }).map(function (n) { return n.data; }).join(' ')); };
    var kies = a.wijs || a.rechtsklik ? '.r .n,nav div,button,h2,td' : a.knop ? 'button.' + a.knop : 'button,a,[role=button],[role=radio]';
    var alle = [].filter.call(d.querySelectorAll(kies), zichtbaar), t = function (e) { return norm(e.innerText); };
    return alle.filter(function (e) { return t(e) === wat || eigen(e) === wat; })[(a.nummer || 1) - 1] ||
      alle.filter(function (e) { return t(e).split(/\n| (?=\d+$)/)[0] === wat || t(e).indexOf(wat) === 0; })[0] || null;
  }
  function wachtOp(f, n, wat) {
    var tot = Date.now() + 8000;
    return (function weer() {
      var e = f();
      if (e) return Promise.resolve(e);
      if (Date.now() > tot) return Promise.reject(new Error('Niet gevonden: ' + wat));
      return new Promise(function (ok, fout) { setTimeout(function () { n === beurt ? ok() : fout(new Gestopt()); }, 60); }).then(weer);
    })();
  }

  function naar(raam, e, n) {
    e.scrollIntoView({ block: 'nearest' });
    var k = ramen[raam].r, r = e.getBoundingClientRect();
    var x = k.x + r.left + (r.width > 260 ? 130 : r.width * 0.82), y = k.y + r.top + r.height / 2;
    ring.style.cssText = 'left:' + (k.x + r.left - 7) + 'px;top:' + (k.y + r.top - 7) + 'px;width:' + (r.width + 14) + 'px;height:' + (r.height + 14) + 'px';
    ring.classList.add('is-aan');
    pijl.style.transform = 'translate(' + x + 'px,' + y + 'px)';
    muis = { x: x, y: y }; kijk(x, y);
    return wacht(rustig ? 900 : 1150, n).then(function () { return { x: r.left + Math.min(r.width / 2, 120), y: r.top + r.height / 2 }; });
  }
  function tik() { pijl.classList.remove('is-tik'); void pijl.offsetWidth; pijl.classList.add('is-tik'); }

  function typ(e, s, n) {
    var W = e.ownerDocument.defaultView, zet = Object.getOwnPropertyDescriptor(W.HTMLInputElement.prototype, 'value').set, i = 0;
    e.focus({ preventScroll: true });
    return (function letter() {
      i = snel ? s.length : i + 1;
      zet.call(e, s.slice(0, i)); e.dispatchEvent(new W.Event('input', { bubbles: true }));
      return i < s.length ? wacht(42, n).then(letter) : wacht(450, n);
    })();
  }

  function doe(a, n) {
    var wat = a.klik || a.rechtsklik || a.wijs || a.op;
    if (a.open) return open(a.open, n);
    if (a.sluit) return wacht(700, n).then(function () { sluit(a.sluit); ring.classList.remove('is-aan'); });
    if (a.wacht) return wachtOp(function () { return tekst(a.in).toLowerCase().indexOf(a.wacht.toLowerCase()) >= 0; }, n, a.wacht).then(function () { gezien += ' ' + tekst(a.in); return wacht(900, n); });
    if (a.roep) {
      return wachtOp(function () { return ramen[a.in].f.contentWindow[a.roep]; }, n, a.roep).then(function (f) { f.apply(null, a.met || []); return wacht(500, n); });
    }
    return wachtOp(function () { var e = zoek(a.in, wat, a); return e && !e.disabled && e; }, n, wat).then(function (e) {
      gezien += ' ' + tekst(a.in);
      return naar(a.in, e, n).then(function (p) {
        if (a.wijs) return wacht(a.lang ? 2000 : 700, n);
        tik();
        if (a.op) return typ(e, a.typ, n);
        var W = e.ownerDocument.defaultView;
        if (a.rechtsklik) e.dispatchEvent(new W.MouseEvent('contextmenu', { bubbles: true, cancelable: true, clientX: p.x, clientY: p.y }));
        else e.click();
        ring.classList.remove('is-aan');
        return wacht(750, n);
      });
    });
  }

  function toon(i, s) {
    stap = i;
    knoppen.forEach(function (k, j) { k.classList.toggle('is-nu', j === i); k.classList.toggle('is-klaar', j < i); if (j === i) k.setAttribute('aria-current', 'step'); else k.removeAttribute('aria-current'); });
    root.dataset.staat = s;
    speel.querySelector('span').textContent = s === 'speelt' ? D.t.stop : i === D.stappen.length - 1 && s === 'klaar' ? D.t.opnieuw : D.t.speel;
  }

  /* Speelt één stap af. De speler zet eerst de beginstand klaar, dus elke stap werkt los. */
  function speelStap(i, tot) {
    var n = ++beurt, S = D.stappen[i];
    bezig = true; gezien = ''; poster.hidden = true; beeld.classList.remove('is-fout'); leeg(); toon(i, 'speelt'); kijk(500, 330);
    return S.vensters.reduce(function (p, r) { return p.then(function () { return open(r, n); }); }, Promise.resolve())
      .then(function () { return S.acties.slice(0, tot || undefined).reduce(function (p, a) { return p.then(function () { return doe(a, n); }); }, wacht(300, n)); })
      .then(function () { ring.classList.remove('is-aan'); bezig = false; Object.keys(ramen).forEach(function (k) { gezien += ' ' + tekst(k); }); toon(i, 'klaar'); return true; })
      .catch(function (e) {
        if (e instanceof Gestopt) return false;
        // Lukt het niet, dan een schermafbeelding in plaats van een halve demonstratie.
        leeg(); bezig = false; poster.src = S.beeld; poster.hidden = false; toon(i, 'klaar');
        window.tutorialSpeler.fout = e.message; return false;
      });
  }
  function vanaf(i) {
    volg(i);
    speelStap(i).then(function (goed) {
      if (!goed || i + 1 >= D.stappen.length) return;
      var n = beurt; return wacht(1300, n).then(function () { vanaf(i + 1); }, function () {});
    });
  }
  /* Op een smal scherm staat het beeld boven de tekst: houd de tekst van deze stap eronder in zicht. */
  function volg(i) {
    if (innerWidth > 960) return;
    var top = knoppen[i].getBoundingClientRect().top + scrollY - beeld.offsetHeight - 96;
    scrollTo({ top: Math.max(0, top), behavior: rustig ? 'auto' : 'smooth' });
  }
  function stop() { beurt++; bezig = false; ring.classList.remove('is-aan'); toon(stap, 'klaar'); }

  speel.addEventListener('click', function () { bezig ? stop() : vanaf(root.dataset.staat === 'klaar' ? (stap + 1) % D.stappen.length : stap); });
  root.querySelector('.tut-start').addEventListener('click', function () { vanaf(0); });
  knoppen.forEach(function (k, i) { k.addEventListener('click', function (e) { if (!e.target.closest('a')) { volg(i); speelStap(i); } }); });
  addEventListener('resize', function () { kijk(muis.x, muis.y); });
  kijk(500, 330);

  window.tutorialSpeler = {
    aantal: D.stappen.length, fout: null,
    test: function (i, tot) {
      snel = true; window.tutorialSpeler.fout = null;
      return speelStap(i, tot).then(function (goed) {
        var onbekend = Object.keys(ramen).reduce(function (l, k) { return l.concat(ramen[k].f.contentWindow.__onbekend || []); }, []);
        return { goed: goed, fout: window.tutorialSpeler.fout, gezien: gezien, onbekend: onbekend };
      });
    }
  };
})();
