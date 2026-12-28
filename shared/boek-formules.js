// Pagina met formules uit de boeken: zoeken, filteren en narekenen.
(function () {
  const doos = document.getElementById('fm'); if (!doos) return;
  const en = doos.dataset.lang === 'en', q = document.getElementById('fm-zoek'), kies = document.getElementById('fm-onderwerp'), tel = document.getElementById('fm-tel');
  const kaal = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''), woorden = () => kaal(q.value).split(/\s+/).filter(Boolean);
  const aantal = n => n ? n + (en ? (n === 1 ? ' formula' : ' formulas') : (n === 1 ? ' formule' : ' formules')) : en ? 'No formula found. Try another word.' : 'Geen formule gevonden. Probeer een ander woord.';
  if (doos.dataset.index) { // overzicht: zoekt in de titels van alle boeken
    const lijst = document.getElementById('fm-treffers'), boeken = [...doos.querySelectorAll('.fm-boek')], k = en ? 1 : 0; let data;
    const naam = Object.fromEntries(boeken.map(b => { const a = b.querySelector('h2 a'); return [a.pathname.split('/').slice(-2)[0], a]; }));
    const zoek = async () => {
      const w = woorden(); lijst.hidden = !w.length; for (const b of boeken) b.hidden = !!w.length; tel.textContent = '';
      if (!w.length) return;
      try { data = await (data || (data = fetch(doos.dataset.index).then(r => { if (!r.ok) throw r; return r.json(); }))); } catch (_) { data = null; tel.textContent = en ? 'Search is not available right now.' : 'Zoeken lukt nu niet.'; return; }
      if (w.join() !== woorden().join()) return;
      const raak = data.filter(f => { const x = kaal(f[2 + k] + ' ' + f[4 + k] + ' ' + naam[f[0]].textContent); return w.every(y => x.includes(y)); });
      tel.textContent = aantal(raak.length) + (raak.length > 200 ? (en ? ', first 200 shown' : ', eerste 200 getoond') : '');
      lijst.replaceChildren(...raak.slice(0, 200).map(f => { const li = document.createElement('li'), a = document.createElement('a'), s = document.createElement('span'); a.href = naam[f[0]].getAttribute('href') + '#' + f[0] + '-' + f[1]; a.textContent = f[2 + k]; s.textContent = f[4 + k] + ', ' + naam[f[0]].textContent; li.append(a, s); return li; }));
    };
    q.oninput = zoek; doos.querySelector('.fm-filter').hidden = false; if (q.value) zoek(); return;
  }
  const groepen = [...doos.querySelectorAll('.fm-groep')], kaarten = [...doos.querySelectorAll('.fm-kaart')].map(k => ({ k, tekst: kaal(k.textContent) }));
  function filter() {
    const w = woorden(); let n = 0;
    for (const { k, tekst } of kaarten) { const g = k.closest('.fm-groep'), aan = (!kies.value || g.id === kies.value) && w.every(x => tekst.includes(x)); k.hidden = !aan; if (aan) n++; }
    for (const g of groepen) g.hidden = !g.querySelector('.fm-kaart:not([hidden])');
    tel.textContent = aantal(n);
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
