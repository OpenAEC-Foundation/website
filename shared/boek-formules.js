// Pagina met formules uit de boeken: zoeken, filteren en narekenen.
(function () {
  const doos = document.getElementById('fm'); if (!doos) return;
  const en = doos.dataset.lang === 'en', q = document.getElementById('fm-zoek'), kies = document.getElementById('fm-onderwerp'), tel = document.getElementById('fm-tel');
  const kaal = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''), groepen = [...doos.querySelectorAll('.fm-groep')], kaarten = [...doos.querySelectorAll('.fm-kaart')].map(k => ({ k, tekst: kaal(k.textContent) }));
  function filter() {
    const w = kaal(q.value).split(/\s+/).filter(Boolean); let n = 0;
    for (const { k, tekst } of kaarten) { const g = k.closest('.fm-groep'), aan = (!kies.value || g.id === kies.value || (kies.value.endsWith('-') && g.id.startsWith(kies.value))) && w.every(x => tekst.includes(x)); k.hidden = !aan; if (aan) n++; }
    for (const g of groepen) g.hidden = !g.querySelector('.fm-kaart:not([hidden])');
    tel.textContent = n ? n + (en ? (n === 1 ? ' formula' : ' formulas') : (n === 1 ? ' formule' : ' formules')) : en ? 'No formula found. Try another word.' : 'Geen formule gevonden. Probeer een ander woord.';
  }
  const getal = v => { if (!Number.isFinite(v)) return '–'; const a = Math.abs(v); return a && (a < 1e-4 || a >= 1e9) ? v.toExponential(3) : v.toLocaleString(en ? 'en-GB' : 'nl-NL', { maximumSignificantDigits: a >= 1000 ? Math.ceil(Math.log10(a)) : 4 }); };
  const wis = ['pi', 'sin', 'cos', 'tan', 'sqrt'];
  for (const f of doos.querySelectorAll('form[data-reken]')) {
    const velden = [...f.querySelectorAll('input')], uit = f.querySelector('output'), som = new Function(...wis, ...velden.map(v => v.name), 'return ' + f.dataset.reken);
    const reken = () => { const x = velden.map(v => v.value.trim() ? Number(v.value.trim().replace(',', '.')) : NaN); uit.textContent = x.every(Number.isFinite) ? getal(som(Math.PI, Math.sin, Math.cos, Math.tan, Math.sqrt, ...x)) + (f.dataset.eenheid ? ' ' + f.dataset.eenheid : '') : '–'; };
    f.addEventListener('input', reken); f.addEventListener('submit', e => e.preventDefault()); reken();
  }
  doos.addEventListener('click', async e => {
    const b = e.target.closest('[data-tex]'); if (!b) return;
    try { await navigator.clipboard.writeText(b.dataset.tex); const oud = b.textContent; b.textContent = en ? 'Copied' : 'Gekopieerd'; setTimeout(() => { b.textContent = oud; }, 1500); } catch (_) { prompt('LaTeX', b.dataset.tex); }
  });
  q.oninput = kies.onchange = filter; doos.querySelector('.fm-filter').hidden = false; filter();
})();
