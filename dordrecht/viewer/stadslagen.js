// Lagen voor heel Dordrecht die elk in een eigen module staan. De afspraken staan in STADSLAGEN.md.
// Een laag die niet laadt houdt de rest niet tegen.
import { GROEP } from './instellingen.js?v=304300';
export const LAGEN = ['stadswater', 'overkant', 'stadsgroen', 'stadsbrug', 'brugwerk', 'stadskade', 'stadsbelijning', 'stadslicht', 'stadsiconen', 'brugopen', 'stadsrecon', 'gemeentehuis', 'stadskantoor', 'dordthuis', 'stadsdak', 'stadsverblijf', 'stadsbag', 'stadsspoor', 'stadstrein', 'stadsbus', 'stadsverkeer', 'stadsrijden', 'stadsvaren', 'stadsschepen', 'straatnamen', 'voorzieningen', 'stadsuithang', 'buslijnen', 'stadsgemeente', 'stadspanden', 'stadsbodem', 'stadsexport', 'stadsbgt', 'speeltuin', 'kunst', 'stadsboten', 'stadsfiles', 'stadsafsluiting', 'stadsevenement', 'bouwsels', 'windmolens', 'hoogspanning', 'vaarbakens', 'stadsfotos', 'fotogevels', 'fotopunten', 'stadsdeuren', 'regelen', 'sensoren', 'stadsplannen', 'actueel', 'app', 'instappen', 'evenementen', 'diensten', 'ontwerp', 'rivieren'];
export async function laadStadslagen(M, U) {
  const wil = new URLSearchParams(location.search).get('laag'), namen = wil ? wil.split(',') : LAGEN; // ?laag=stadsbus laadt alleen die, om te testen
  await Promise.all(namen.filter(n => /^[a-z0-9]+$/.test(n)).map(async n => { try {
    const l = await (await import(`./${n}.js?v=304300`)).maakLaag(M.gereedschap, { ...U, M }); if (!l) return; l.naam ||= n; M.hang(l);
    if (l.knop) { const vak = U.mk('div', ''), groep = document.querySelector(`#lagen [data-groep=${l.groep || GROEP[n] || 'overig'}]`) || U.$('stadslagen'); vak.style.order = LAGEN.indexOf(n) + 1; groep.append(vak); const e = document.createElement('label'), i = document.createElement('input'); i.type = 'checkbox'; i.dataset.stadslaag = l.laag; i.checked = l.aan !== false; e.append(i, ' ' + l.knop); vak.append(e); const zet = () => { if (l.paneel) l.paneel.hidden = !i.checked; M.zetLaag(l.laag, i.checked); if (l.schakel) l.schakel(i.checked); if (l.legenda) U.eiland.extraLegenda(l.naam, i.checked ? l.legenda : null); M.opnieuw(); }; i.addEventListener('change', zet); if (i.checked && l.legenda) U.eiland.extraLegenda(l.naam, l.legenda); if (l.paneel) { l.paneel.hidden = !i.checked; vak.append(l.paneel); } }
    if (l.namen) U.eiland.extraNamen(l.naam, l.namen);
  } catch (e) { console.warn('stadslaag', n, e); } }));
}
