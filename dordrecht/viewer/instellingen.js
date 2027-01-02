// Het paneel Instellingen: lagen in groepen, onthouden wat iemand kiest, en terug naar de standaard. Alles blijft in deze browser.
export const GROEP = { stadsrecon: 'vroeger', stadsschepen: 'verkeer', stadsboten: 'verkeer', vaarbakens: 'verkeer', buslijnen: 'verkeer', stadsfiles: 'verkeer', brugwerk: 'verkeer', voorzieningen: 'plekken', stadspanden: 'plekken', stadsgemeente: 'plekken', stadsbgt: 'plekken', stadsevenement: 'plekken', windmolens: 'plekken', stadsuithang: 'plekken', stadsfotos: 'vroeger', fotogevels: 'vroeger', fotopunten: 'vroeger', stadsvaren: 'verkeer', stadsdeuren: 'plekken', stadsbodem: 'bodem', stadsexport: 'opslaan' }; // stadslaag -> groep (of `groep` in de laag zelf); niet genoemd: 'overig'. Elke groep staat in een wereld, zie index.html
const NAAM = 'dordrecht-instellingen';
// wat er van een vakje of keuzelijst onthouden wordt; de ondergrond niet, want die verplaatst de camera
export const sleutelVan = e => e.closest('[data-tijdelijk]') ? null : e.dataset.laag ? 'laag:' + e.dataset.laag : e.dataset.stadslaag ? 'stad:' + e.dataset.stadslaag : /^(straatnamen|thema|grondkaart|bordaan)$/.test(e.id) ? e.id : null;
// alleen wat afwijkt van de standaard
export const verschil = (standaard, nu) => Object.fromEntries(Object.entries(nu).filter(([k, v]) => k in standaard && standaard[k] !== v));
const lees = () => { try { const v = JSON.parse(localStorage.getItem(NAAM)); return v && typeof v === 'object' ? v : {}; } catch { return {}; } }, schrijf = v => { try { Object.keys(v).length ? localStorage.setItem(NAAM, JSON.stringify(v)) : localStorage.removeItem(NAAM); } catch { /* dan niet onthouden */ } };

export const maakInstellingen = ({ $ }) => {
  const P = $('lagen'), groepen = [...P.querySelectorAll('details[data-g]')], waarde = e => e.type === 'checkbox' ? e.checked : e.value; let standaard = {}, bezig = false; const LAAT = /^(stad:|thema$|grondkaart$)/; // die werken pas als de stad geladen is
  const velden = () => [...P.querySelectorAll('input[type=checkbox], select')].map(e => [sleutelVan(e), e]).filter(([k]) => k), nu = () => Object.fromEntries(velden().map(([k, e]) => [k, waarde(e)]));
  const zet = (e, v) => { if (waarde(e) === v) return; if (e.type === 'checkbox') { if (typeof v === 'boolean') e.click(); return; } if (![...e.options].some(o => o.value === v)) return; e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); };
  const tel = () => { for (const g of groepen) { const n = [...g.querySelectorAll('input[data-laag], input[data-stadslaag], #straatnamen, #p2000, #bordaan')].filter(e => e.checked && !e.closest('label[hidden]')).length + [...g.querySelectorAll('select')].filter(e => e.value).length, d = g.querySelector('.dd-tel'); d.textContent = n ? `${n} aan` : ''; } };
  P.addEventListener('change', () => { tel(); if (bezig) return; const wacht = Object.entries(lees()).filter(([k]) => !(k in standaard)); schrijf({ ...Object.fromEntries(wacht), ...verschil(standaard, nu()) }); });
  $('herstel').addEventListener('click', () => { bezig = true; for (const e of P.querySelectorAll('[data-tijdelijk] input[type=checkbox], #p2000')) if (e.checked !== e.defaultChecked) e.click(); for (const [k, e] of velden()) if (k in standaard) zet(e, standaard[k]); const w = $('overstroming'); zet(w, ''); bezig = false; schrijf({}); tel(); });
  // de standaard vastleggen en de eigen keuze terugzetten: eerst de vaste vakjes, later de lagen die nog geladen worden
  const terug = welke => { const mijn = lees(), V = velden().filter(([k]) => !(k in standaard) && welke(k)); bezig = true; for (const [k, e] of V) { standaard[k] = waarde(e); if (k in mijn) zet(e, mijn[k]); } bezig = false; tel(); };
  return { start: () => terug(k => !LAAT.test(k)), klaar: () => { terug(() => true); for (const g of groepen) if (g.dataset.g === 'overig') g.hidden = !g.querySelector('label'); tel(); }, tel };
};
