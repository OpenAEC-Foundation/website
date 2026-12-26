// Pagina met alle 3D-modellen uit de boeken: filteren op boek, zoeken en openen in de viewer.
(function () {
  'use strict';
  const doos = document.getElementById('m3'), v = doos.dataset.version, en = doos.dataset.lang !== 'nl', t = (nl, en) => doos.dataset.lang === 'nl' ? nl : window.boekDuits?.[en] || en; // duits.js: Engels → Duits, alleen op de Duitse pagina
  const kaarten = [...doos.querySelectorAll('.m3-kaart')], groepen = [...doos.querySelectorAll('.m3-boek')];
  const zoek = document.getElementById('m3-zoek'), kies = document.getElementById('m3-boek'), tel = document.getElementById('m3-tel'), url = new URLSearchParams(location.search);
  const kaal = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  const tekst = new Map(kaarten.map(k => [k, kaal(k.textContent + ' ' + (k.dataset.nl || '') + ' ' + k.closest('.m3-boek').dataset.titel)]));
  function filter() {
    const woorden = kaal(zoek.value).split(/\s+/).filter(Boolean); let n = 0;
    for (const g of groepen) { let hier = 0; for (const k of g.querySelectorAll('.m3-kaart')) { const aan = (!kies.value || kies.value === g.dataset.boek) && woorden.every(w => tekst.get(k).includes(w)); k.hidden = !aan; hier += aan; } g.hidden = !hier; n += hier; }
    tel.textContent = n ? n + (n === 1 ? t(' model', ' model') : t(' modellen', ' models')) : t('Geen model gevonden. Probeer een ander woord.', 'No model found. Try another word.');
  }
  async function open(kaart, stil, extra) {
    const id = kaart.closest('.m3-boek').dataset.boek, file = kaart.dataset.file; kaart.classList.add('m3-bezig');
    try {
      await boek3dLaden.boek(id, v, file);
      boek3dViewer.open({ boek: id, file, titel: kaart.querySelector('strong').textContent, en, scan: boek3dLaden.scan(id, file, v), naam: id + '-' + file.replace(/\.\w+$/, ''), link: [t('Bekijk in het boek', 'Open in the book'), kaart.href], ...extra,
        stap: d => { const zicht = kaarten.filter(k => !k.hidden), i = zicht.indexOf(kaart); open(zicht[(i + d + zicht.length) % zicht.length]); } });
      if (!stil) history.replaceState(null, '', '?boek=' + id + '&model=' + file.replace(/\.\w+$/, ''));
    } catch (e) { tel.textContent = t('Het model is niet geladen. Probeer het opnieuw.', 'The model did not load. Try again.'); }
    kaart.classList.remove('m3-bezig');
  }
  doos.addEventListener('click', e => { const k = e.target.closest('.m3-kaart'); if (!k || e.ctrlKey || e.metaKey || e.shiftKey || e.button) return; e.preventDefault(); open(k); });
  zoek.oninput = kies.onchange = filter; doos.querySelector('.m3-filter').hidden = false;
  const boek = url.get('boek'); if (boek && groepen.some(g => g.dataset.boek === boek)) kies.value = boek; filter();
  const model = url.get('model'), start = model && kaarten.find(k => k.closest('.m3-boek').dataset.boek === boek && k.dataset.file.replace(/\.\w+$/, '') === model); if (start) open(start, true, { deel: url.get('deel'), stand: url.get('stand') }); // uit de link in een melding
})();
