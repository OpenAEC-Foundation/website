// Zoeken op /documentatie/ en op de pagina per tool, en een gelinkt onderdeel openklappen.
(function () {
  var veld = document.querySelector('[data-dc-zoek]'); if (!veld) return;
  var rijen = [].slice.call(document.querySelectorAll('.dc-rij, .dc-item')), leeg = document.querySelector('.dc-leeg');
  var tekst = rijen.map(function (r) { return r.dataset.dcTekst || r.textContent.toLowerCase(); });
  veld.addEventListener('input', function () {
    var w = veld.value.trim().toLowerCase().split(/\s+/), n = 0;
    rijen.forEach(function (r, i) { var ja = w.every(function (x) { return tekst[i].indexOf(x) > -1; }); r.hidden = !ja; if (ja) n++; });
    // Koppen zonder resultaat vallen weg.
    document.querySelectorAll('.dc-hoofd h3').forEach(function (h) { var e = h.nextElementSibling, ja = false; while (e && e.classList.contains('dc-item')) { if (!e.hidden) ja = true; e = e.nextElementSibling; } h.hidden = !ja; });
    leeg.hidden = n > 0;
  });
  function open() { var e = location.hash && document.getElementById(location.hash.slice(1)); if (e && e.tagName === 'DETAILS') e.open = true; }
  addEventListener('hashchange', open); open();
})();
