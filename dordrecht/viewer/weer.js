// Paneel 'Zon en weer': tijd van de dag, datum en het weer (van nu, of zelf gekozen).
import { WEER, WEERBRON, weerOp, omschrijf, opOnder, metWind, streek, bft } from './licht.js?v=304900';
const DAG = 864e5, twee = n => String(n).padStart(2, '0'), uur = ms => { const d = new Date(ms); return twee(d.getUTCHours()) + ':' + twee(d.getUTCMinutes()); };

export const maakWeer = (M, $, bij) => {
  const paneel = $('weer'), schuif = $('weertijd'), datum = $('weerdag'), keuzes = paneel.querySelector('.dd-weerkeuze');
  let gegevens = null, mislukt = false, keuze = 'nu', // gekozen weer
     wacht = 0, sleept = false;
  const dagVan = lok => Math.floor(lok / DAG) * DAG, basis = utc => keuze !== 'nu' ? WEER[keuze] : weerOp(gegevens, utc) || WEER.helder, bron = utc => metWind(basis(utc), zelf);
  // de wind: molens, water, wolken, bomen en neerslag volgen hem. Zolang je niets kiest is het de wind van het weer
  const wr = $('windrichting'), wk = $('windkracht'), wn = $('windnu'), naald = $('windnaald'); let zelf = null;
  const toonWind = w => { const u = Math.round(w.uit), b = bft(w.wind); if (document.activeElement !== wr) wr.value = u; if (document.activeElement !== wk) wk.value = b; naald.style.transform = `rotate(${u}deg)`; wr.setAttribute('aria-valuetext', `uit het ${streek(u)}en, ${u} graden`); const t = `Wind uit het ${streek(u)}en, kracht ${b}${zelf ? ', zelf gekozen' : ''}`; if ($('windtekst').textContent !== t) $('windtekst').textContent = t; wn.hidden = !zelf; };
  const toon = () => { const lok = M.nu(), d0 = dagVan(lok), min = Math.floor((lok - d0) / 6e4), utc = M.naarUtc(lok), af = lok - utc; if (!sleept) schuif.value = min; schuif.setAttribute('aria-valuetext', uur(lok)); $('weeruur').textContent = uur(lok); if (document.activeElement !== datum) datum.value = new Date(d0).toISOString().slice(0, 10);
    const z = opOnder(d0 - af), w = keuze === 'nu' ? weerOp(gegevens, utc) : null; $('weerzon').textContent = `Zon op ${uur(z.op + af)}, onder ${uur(z.onder + af)}`;
    const tekst = keuze !== 'nu' ? 'Zelf gekozen weer.' : w ? omschrijf(w).replace(/^./, c => c.toUpperCase()) + '.' : gegevens ? 'Voor deze dag zijn er geen weergegevens; je ziet helder weer.' : mislukt ? 'Het weer van nu is niet op te halen; je ziet helder weer.' : 'Weer ophalen…'; if ($('weertekst').textContent !== tekst) $('weertekst').textContent = tekst; toonWind(bron(utc)); };
  const zetTijd = lok => { M.zetTijd(lok, 1); bij(); toon(); };
  const haal = async () => { try { const r = await fetch(WEERBRON, { referrerPolicy: 'no-referrer', credentials: 'omit' }); if (!r.ok) throw new Error(r.status); const d = await r.json(); if (!weerOp(d, M.naarUtc(M.echt()))) throw new Error('geen uurwaarden'); gegevens = d; mislukt = false; } catch { mislukt = !gegevens; } if (keuze === 'nu') M.zetWeer(bron); toon(); };
  keuzes.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; keuze = b.dataset.w; keuzes.querySelectorAll('button').forEach(q => q.setAttribute('aria-pressed', q === b)); M.zetWeer(bron); toon(); });
  const schuifNu = () => { wacht = 0; zetTijd(dagVan(M.nu()) + schuif.value * 6e4); };
  schuif.addEventListener('input', () => { sleept = true; $('weeruur').textContent = uur(schuif.value * 6e4); if (!wacht) wacht = requestAnimationFrame(schuifNu); }); // hooguit één keer per beeld, want elke stand vraagt nieuwe schaduwen
  schuif.addEventListener('change', () => { if (wacht) { cancelAnimationFrame(wacht); schuifNu(); } sleept = false; toon(); });
  datum.addEventListener('change', () => { const t = Date.parse(datum.value + 'T00:00Z'); if (t) zetTijd(t + M.nu() % DAG); });
  $('weernu').addEventListener('click', () => { M.zetTijd(M.echt(), 1); bij(true); toon(); });
  const kiesWind = () => { zelf = { uit: +wr.value, bft: +wk.value }; M.zetWeer(bron); toon(); }; for (const e of [wr, wk]) e.addEventListener('input', kiesWind); wn.addEventListener('click', () => { zelf = null; wr.blur(); wk.blur(); M.zetWeer(bron); toon(); });
  let zicht = false; const open = a => { zicht = a; if (a) toon(); };
  setInterval(() => { if (zicht && !sleept) toon(); }, 1000); setInterval(haal, 36e5); haal();
  return { open, dicht: () => open(false), kies: w => keuzes.querySelector(`[data-w=${w}]`).click() }; };
