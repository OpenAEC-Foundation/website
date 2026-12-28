// Alle tekeningen van een boek bij elkaar. Waar een model van is, staan tekening en 3D-beeld naast elkaar.
(function () {
  'use strict';
  const doos = document.getElementById('pl'), v = doos.dataset.version, en = doos.dataset.lang !== 'nl', $ = id => document.getElementById(id);
  const t = (nl, vreemd) => en ? window.boekDuits?.[vreemd] || vreemd : nl; // duits.js: Engels → Duits, alleen op de Duitse pagina
  const kies = $('pl-boek'), zoek = $('pl-zoek'), alleen = $('pl-3d'), tel = $('pl-tel'), rij = $('pl-rij'), start = $('pl-boeken'), root = '/data/leesboeken/';
  const kaal = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  let nu = '', kaarten = [], beurt = 0, vertaal = s => s;
  // Een foto of een nog niet omgezette tekening komt als uitsnede uit het blad.
  const kijk = new IntersectionObserver(rs => { for (const r of rs) if (r.isIntersecting) { kijk.unobserve(r.target); const [id, file] = r.target.dataset.scan.split('|'); boek3dLaden.scan(id, file, v).then(u => { r.target.src = u; }).catch(() => {}); } }, { rootMargin: '400px' });
  function maak(id, [file, w, h, nums, tekst, model, svg]) {
    const nl = [tekst, model]; tekst = vertaal(tekst); model = vertaal(model);
    if (en && model !== nl[1] && tekst === nl[0]) tekst = model; // liever de Engelse naam van het model dan een Nederlands bijschrift
    const k = document.createElement('div'), a = document.createElement('a'), img = new Image(300, 230), s = document.createElement('strong'); k.className = 'm3-kaart pl-kaart';
    a.href = doos.dataset.lezer + id + '&p=' + parseInt(file, 10) + '&zijde=' + file[3]; img.alt = ''; img.loading = 'lazy'; img.decoding = 'async';
    if (svg) img.src = root + 'figuren/' + id + '/' + encodeURIComponent(file) + '?v=' + v; else { img.dataset.scan = id + '|' + file; kijk.observe(img); }
    s.textContent = tekst || model || (nums.length ? 'Fig. ' + nums.join(', ') : t('Blad ', 'Page ') + parseInt(file, 10)); if (en && tekst === nl[0]) s.lang = 'nl';
    if (model) { a.append(img); a.setAttribute('aria-label', s.textContent); k.append(a); } else { a.append(img, s); k.append(a); } k.zoek = kaal([nums.join(' '), tekst, model, ...nl].join(' ')); k.model = !!model; k.vector = svg ? file : '';
    if (svg) { const c = document.createElement('button'); c.type = 'button'; c.className = 'pl-cad'; c.textContent = 'IFCCAD'; c.setAttribute('aria-label', t('Download als IFCCAD: ', 'Download as IFCCAD: ') + s.textContent); c.onclick = () => boekIfccad.bewaar(root, id, file, '?v=' + v).catch(() => { tel.textContent = t('De tekening is niet geladen. Probeer het opnieuw.', 'The drawing did not load. Try again.'); }); k.append(c); }
    if (model) { const b = document.createElement('button'); const m = new Image(300, 230); b.type = 'button'; b.className = 'pl-zij'; k.classList.add('pl-paar'); m.alt = ''; m.loading = 'lazy'; m.decoding = 'async'; m.src = root + '3d/beeld/' + id + '/' + encodeURIComponent(file.replace(/\.\w+$/, '')) + '.webp?v=' + v; b.append(m); b.setAttribute('aria-label', '3D: ' + model); b.onclick = () => open(k); a.after(b, s); k.open = { file, model }; }
    return k;
  }
  async function open(k) {
    const { file, model } = k.open, id = nu; k.classList.add('m3-bezig');
    try {
      await boek3dLaden.boek(id, v, file);
      boek3dViewer.open({ boek: id, file, titel: model, en, scan: boek3dLaden.scan(id, file, v), naam: id + '-' + file.replace(/\.\w+$/, ''), link: [t('Bekijk in het boek', 'Open in the book'), k.querySelector('a').href],
        stap: d => { const z = kaarten.filter(q => !q.hidden && q.model); open(z[(z.indexOf(k) + d + z.length) % z.length]); } });
    } catch (e) { tel.textContent = t('Het model is niet geladen. Probeer het opnieuw.', 'The model did not load. Try again.'); }
    k.classList.remove('m3-bezig');
  }
  function filter() {
    if (!nu) return; const woorden = kaal(zoek.value).split(/\s+/).filter(Boolean); let n = 0, m = 0;
    for (const k of kaarten) { const aan = (!alleen.checked || k.model) && woorden.every(w => k.zoek.includes(w)); k.hidden = !aan; n += aan; m += aan && k.model; }
    tel.textContent = !n ? t('Geen tekening gevonden. Probeer een ander woord.', 'No drawing found. Try another word.') : n + (n > 1 ? t(' tekeningen', ' drawings') : t(' tekening', ' drawing')) + (m ? `, ${m} in 3D` : '');
  }
  async function toon(id) {
    const ik = ++beurt; nu = ''; kaarten = []; rij.replaceChildren(); start.hidden = !!id; $('pl-extra').hidden = !id; if (!id) { tel.textContent = ''; return; }
    tel.textContent = t('Tekeningen laden', 'Loading drawings');
    try {
      const r = await fetch(root + 'platen/' + id + '.json?v=' + v); if (!r.ok) throw Error(r.status); const l = await r.json(); if (en) vertaal = await boek3dLaden.titels(id, v); if (ik !== beurt) return;
      nu = id; kaarten = l.map(p => maak(id, p)); $('pl-alleen').hidden = !kaarten.some(k => k.model); pak.hidden = !kaarten.some(k => k.vector); pak.textContent = pakTekst; if ($('pl-alleen').hidden) alleen.checked = false; rij.replaceChildren(...kaarten); filter();
    } catch (e) { if (ik === beurt) tel.textContent = t('De tekeningen zijn niet geladen. Probeer het opnieuw.', 'The drawings did not load. Try again.'); }
  }
  const pak = $('pl-zip'), pakTekst = pak.textContent;
  pak.onclick = async () => {
    const id = nu, files = kaarten.map(k => k.vector).filter(Boolean); pak.disabled = true;
    try {
      const o = await fetch(root + 'opmaak/' + id + '.json?v=' + v).then(r => r.json());
      const z = await boekIfccad.zip(root, id, files, o.ifccad || [], '?v=' + v, (n, totaal) => { pak.textContent = t('Tekening {n} van {t}', 'Drawing {n} of {t}').replace('{n}', n).replace('{t}', totaal); });
      boekIfccad.opslaan(z, id + t('-tekeningen.zip', '-drawings.zip')); pak.textContent = pakTekst;
    } catch (e) { pak.textContent = t('Niet gelukt. Probeer opnieuw', 'Failed. Try again'); }
    pak.disabled = false;
  };
  zoek.oninput = alleen.onchange = filter;
  kies.onchange = () => { history.replaceState(null, '', kies.value ? '?boek=' + kies.value : location.pathname); zoek.value = ''; toon(kies.value); };
  const q = new URLSearchParams(location.search), boek = q.get('boek'); if ([...kies.options].some(o => o.value === boek)) kies.value = boek; alleen.checked = q.has('3d');
  doos.querySelector('.m3-filter').hidden = false; toon(kies.value);
})();
