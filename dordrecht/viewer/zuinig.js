// Zuinig met geheugen op telefoons en tablets: een telefoon sluit een pagina af die rond een gigabyte vraagt.
// LICHT: telefoon of tablet, dan blijven de zware stadslagen weg tot je erom vraagt (?alles=1). ZUINIG: de vorige keer is de pagina
// midden in het gebruik weggevallen, dan nog een stap minder. Dat is te zien aan een merkje dat bij gewoon weggaan wordt gewist.
const SLEUTEL = 'dordrecht-open', LANG = 15 * 60e3;
export const aanraak = (mm = q => matchMedia(q).matches) => mm('(pointer:coarse) and (hover:none)') || mm('(pointer:coarse) and (max-width:900px)') || mm('(pointer:coarse) and (max-height:500px)');
export const gevallen = (merk, nu) => { const t = Number(merk); return t > 0 && nu - t >= 0 && nu - t < LANG; };
// de zwaarste lagen, gemeten: samen ruim 300 MB. Het model, water, bruggen, bomen, bussen en treinen blijven
export const ZWAAR = ['overkant', 'stadsbelijning', 'stadsverkeer', 'stadsrijden', 'stadsfiles', 'instappen', 'straatnamen', 'voorzieningen', 'vaarbakens', 'speeltuin', 'stadsuithang', 'stadsbgt', 'bouwsels', 'hoogspanning', 'fotogevels', 'fotopunten', 'stadsdeuren', 'stadsafsluiting'];
// alleen bij ZUINIG ook weg
export const EXTRA = ['stadsdak', 'stadsbag', 'stadsschepen', 'stadsboten', 'kunst', 'windmolens', 'stadsevenement', 'evenementen', 'stadsplannen', 'stadslicht', 'stadsexport'];
export const kiesLagen = (L, licht, zuinig, alles) => !licht || alles ? L : L.filter(n => !ZWAAR.includes(n) && !(zuinig && EXTRA.includes(n)));
const inBrowser = typeof document !== 'undefined', lees = () => { try { return localStorage.getItem(SLEUTEL); } catch { return null; } }, zet = aan => { try { if (aan) localStorage.setItem(SLEUTEL, Date.now()); else localStorage.removeItem(SLEUTEL); } catch { /* zonder opslag geen vangnet */ } };
export const LICHT = inBrowser && aanraak(), ALLES = inBrowser && new URLSearchParams(location.search).get('alles') === '1', ZUINIG = LICHT && gevallen(lees(), Date.now());
if (LICHT) { zet(true); setInterval(() => { if (!document.hidden) zet(true); }, 20e3); addEventListener('pagehide', () => zet(false)); document.addEventListener('visibilitychange', () => zet(!document.hidden)); }
