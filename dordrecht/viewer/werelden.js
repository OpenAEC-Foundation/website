// De zijbalk: vijf vaste werelden met elk hun functies. Nieuwe functies komen in een van de vijf, dus de balk zelf verandert niet.
// Een wereld is een blok met data-wereld in index.html; data-bij zegt onder welke knop een blok zonder eigen knop hoort.
const plat = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
// welke functies passen: elk woord moet voorkomen in de naam, de groep of de wereld
export const past = (zoek, ...teksten) => { const T = plat(teksten.join(' ')); return plat(zoek).split(/\s+/).filter(Boolean).every(w => T.includes(w)); };
export const maakWerelden = ({ $, telefoon = () => false, opent = () => {}, sluit = () => {} }) => {
  const main = $('main'), blad = $('lagen'), rail = [...$('rail').querySelectorAll('[data-w]')], W = [...blad.querySelectorAll('[data-wereld]')], veld = $('wereldzoek'); let nu = null, laatste = 'kijken';
  const knopVan = w => { const b = W.find(q => q.dataset.wereld === w); return b && b.dataset.bij || w; };
  const toon = () => { for (const b of W) b.hidden = b.dataset.wereld !== nu; const b = W.find(q => q.dataset.wereld === nu); $('wereldnaam').textContent = b.dataset.naam; $('wereldtekst').textContent = b.dataset.tekst; $('wereldtekst').hidden = !b.dataset.tekst; veld.hidden = !!b.dataset.bij; $('wereldleeg').hidden = true; };
  const schoon = () => { veld.value = ''; blad.classList.remove('is-zoek'); blad.querySelectorAll('.dw-weg').forEach(e => e.classList.remove('dw-weg')); };
  const zet = () => { rail.forEach(b => { const a = nu !== null && b.dataset.w === knopVan(nu); b.setAttribute('aria-expanded', a); }); blad.hidden = nu === null; main.classList.toggle('is-blad', nu !== null); };
  const open = w => { if (!W.some(b => b.dataset.wereld === w)) return; if (nu && nu !== w) sluit(nu); nu = w; laatste = w; schoon(); toon(); zet(); blad.scrollTop = 0; opent(w); }, dicht = () => { if (nu === null) return; const w = nu; nu = null; schoon(); zet(); sluit(w); };
  rail.forEach(b => b.addEventListener('click', () => nu !== null && knopVan(nu) === b.dataset.w && nu === b.dataset.w ? dicht() : open(b.dataset.w)));
  $('bladweg').addEventListener('click', () => { const k = rail.find(b => b.dataset.w === knopVan(nu)); dicht(); if (k) k.focus(); });
  blad.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); if (veld.value) { schoon(); toon(); } else $('bladweg').click(); } });
  // zoeken over alle werelden heen: wat niet past gaat weg, en boven elke wereld komt zijn naam
  const functies = b => [...b.querySelectorAll('label, .dd-plekken button, .dd-knop')].filter(e => !e.parentElement.closest('label') && !e.hidden && !e.closest('#weer, [hidden]:not([data-wereld])'));
  veld.addEventListener('input', () => { const q = veld.value.trim(); if (!q) { schoon(); toon(); return; } blad.classList.add('is-zoek'); $('wereldnaam').textContent = 'Zoeken'; let n = 0; for (const b of W) { if (b.dataset.bij) { b.hidden = true; continue; } b.hidden = false; let hier = 0; const weer = b.querySelector('#weer'); if (weer) { const p = past(q, 'tijd weer datum regen sneeuw mist zon klok avond nacht', b.dataset.naam); weer.classList.toggle('dw-weg', !p); if (p) hier++; }
      b.hidden = false; for (const e of functies(b)) { const d = e.closest('details'), p = past(q, e.textContent, d ? d.querySelector('summary').firstChild.textContent : '', b.dataset.naam); e.classList.toggle('dw-weg', !p); if (p) hier++; } for (const d of b.querySelectorAll('details')) { const vol = [...d.querySelectorAll('label, .dd-knop')].some(e => !e.classList.contains('dw-weg') && !e.hidden); d.classList.toggle('dw-weg', !vol); if (vol) d.open = true; } b.hidden = !hier; n += hier; } $('wereldleeg').hidden = n > 0; });
  main.addEventListener('wereld', e => e.detail ? open(e.detail) : dicht());
  return { open, dicht, nu: () => nu, laatste: () => laatste };
};
