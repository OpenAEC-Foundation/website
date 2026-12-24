// Zet het 3D-tafereel over het plaatje heen. Zonder WebGL2, bij databesparing of een fout blijft gewoon het plaatje staan.
const vak = document.querySelector('.tafereel'), balk = vak && vak.querySelector('.knoppen');
if (vak && balk && window.WebGL2RenderingContext && window.DecompressionStream) {
  const rustig = matchMedia('(prefers-reduced-motion:reduce)').matches, klein = matchMedia('(max-width:900px),(pointer:coarse)').matches, spaar = navigator.connection && navigator.connection.saveData;
  const $ = n => balk.querySelector('[data-k="' + n + '"]'); let v, laden, geluid; balk.hidden = false;
  balk.addEventListener('pointerover', e => { const b = e.target.closest('button'); if (b) b.title = b.getAttribute('aria-label'); });
  const start = () => laden ||= (async () => {
    vak.classList.add('laadt'); const doek = document.createElement('canvas'); doek.className = 'doek'; doek.tabIndex = 0; doek.setAttribute('role', 'img'); doek.setAttribute('aria-label', vak.dataset.uitleg); vak.querySelector('picture').after(doek);
    try {
      const { start } = await import(new URL('tafereel.js', import.meta.url)); v = await start(doek, { bestand: new URL('tafereel.bin', import.meta.url), labels: vak.querySelector('.ruimte'), bezig: s => { $('begin').hidden = !s.a && !s.h && !s.z; vak.classList.toggle('gedraaid', Math.abs(s.a) > .12 || s.h > .12 || Math.abs(s.z) > 20); }, klaar() { vak.classList.remove('laadt'); vak.classList.add('leeft'); } }); bedien(doek);
    } catch (e) { doek.remove(); vak.classList.remove('laadt'); balk.hidden = true; throw e; }
  })();
  const bedien = doek => {
    const vingers = new Map(); let spreid = 0;
    doek.addEventListener('pointerdown', e => { if (e.pointerType === 'mouse' && e.button) return; vingers.set(e.pointerId, e); doek.setPointerCapture(e.pointerId); vak.classList.add('pakt'); });
    doek.addEventListener('pointermove', e => { const o = vingers.get(e.pointerId); if (!o) return; vingers.set(e.pointerId, e);
      if (vingers.size === 2) { const [a, b] = [...vingers.values()], s = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY); if (spreid) v.zoom((s - spreid) * .35); spreid = s; return; }
      v.draai((e.clientX - o.clientX) * .0052, (e.clientY - o.clientY) * (e.pointerType === 'mouse' ? .0032 : 0)); });
    const los = e => { vingers.delete(e.pointerId); spreid = 0; if (!vingers.size) vak.classList.remove('pakt'); }; doek.addEventListener('pointerup', los); doek.addEventListener('pointercancel', los);
    doek.addEventListener('wheel', e => { if (!e.ctrlKey) return; e.preventDefault(); v.zoom(-e.deltaY * .3); }, { passive: false });
    doek.addEventListener('keydown', e => { const k = { ArrowLeft: [-.2, 0], ArrowRight: [.2, 0], ArrowUp: [0, .1], ArrowDown: [0, -.1] }[e.key]; if (k) v.draai(...k); else if (e.key === '+' || e.key === '=') v.zoom(14); else if (e.key === '-') v.zoom(-14); else if (e.key === 'Home') v.terug(); else return; e.preventDefault(); });
  };
  const doe = (n, f) => $(n) && $(n).addEventListener('click', async () => { try { await start(); await f(); } catch (e) { console.warn('3D-beeld:', e.message); } });
  doe('links', () => v.draai(-Math.PI / 4, v.stand.h < .12 ? .16 : 0)); doe('rechts', () => v.draai(Math.PI / 4, v.stand.h < .12 ? .16 : 0)); doe('in', () => v.zoom(18)); doe('uit', () => v.zoom(-18)); doe('begin', () => v.terug());
  $('muziek').addEventListener('click', async () => { geluid ||= (await import(new URL('muziek.js', import.meta.url))).muziek(); $('muziek').setAttribute('aria-pressed', await geluid.wissel()); });
  document.addEventListener('visibilitychange', () => geluid && geluid.demp(document.hidden));
  // op een computer begint het beeld vanzelf te leven; op een telefoon na een tik op een knop
  if (!rustig && !spaar && !klein) { const later = () => (window.requestIdleCallback || setTimeout)(() => start().catch(e => console.warn('3D-beeld:', e.message)), { timeout: 1500 }); document.readyState === 'complete' ? later() : addEventListener('load', later); }
}
