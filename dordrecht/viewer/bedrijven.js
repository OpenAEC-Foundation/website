// Zoeken in bedrijven en voorzieningen, en de gids: een lijst met zoekveld, soort, 'nu open' en volgorde. Gegevens: voorzieningen.js.
import { plat } from './register.js?v=304700';

// ---- zoeken ----
const STOP = new Set('in aan de het een en of bij van op te naar met voor rond omgeving buurt dichtbij dichtstbijzijnde waar is zijn'.split(' '));
// aantal tikfouten tussen twee woorden (letter fout, te veel, te weinig of verwisseld); boven 'max' geeft het max + 1
export const scheelt = (a, b, max) => {
  if (Math.abs(a.length - b.length) > max) return max + 1; let p = [], q = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) { const r = [i]; let laag = i; for (let j = 1; j <= b.length; j++) { r[j] = Math.min(q[j] + 1, r[j - 1] + 1, q[j - 1] + (a[i - 1] !== b[j - 1])); if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) r[j] = Math.min(r[j], p[j - 2] + 1); laag = Math.min(laag, r[j]); } if (laag > max) return max + 1; p = q; q = r; }
  return q[b.length];
};
// Een telefoonnummer (vanaf zes cijfers) of het adres van een website of e-mail: { tel } of { site }, anders null
export const directeVraag = vraag => {
  const v = String(vraag).trim().toLowerCase(), n = v.replace(/\(0\)/, '').replace(/\D/g, '').replace(/^(0031|31(?=\d{9}$))/, '0'); if (n.length >= 6 && /^[+\d][\d\s().-]*$/.test(v)) return { tel: n };
  const m = /^(?:https?:\/\/)?(?:[\w.+-]+@)?(?:www\.)?([a-z0-9-]+(?:\.[a-z0-9-]+)+)(?:\/\S*)?$/.exec(v); return m ? { site: m[1] } : null;
};
const direct = (L, d) => L.filter(q => d.tel ? q.tel && q.tel.includes(d.tel) : q.url && q.url.toLowerCase().replace(/^https?:\/\/(www\.)?/, '').startsWith(d.site) || q.mail && q.mail.endsWith('@' + d.site));
// Haalt uit een vraag de woorden, 'nu open' en een wijk: 'supermarkt sterrenburg nu open'. plekken = [{ plat, x, y, naam }]
export const ontleed = (vraag, plekken = []) => {
  let v = plat(vraag).replace(/[,;:()"]/g, ' ').replace(/\s+/g, ' ').trim(); const open = /(^| )(nu open|open nu|nu geopend)( |$)/.test(v) || / open$/.test(v); if (open) v = v.replace(/(^| )(nu open|open nu|nu geopend)( |$)/, ' ').replace(/ open$/, '').trim();
  let plek = null; for (const p of plekken) if (p.plat.length > 3 && (' ' + v + ' ').includes(` ${p.plat} `) && v !== p.plat && (!plek || p.plat.length > plek.plat.length)) plek = p;
  const rest = plek ? (' ' + v + ' ').replace(` ${plek.plat} `, ' ').trim() : v, W = s => s.split(' ').filter(w => w && !STOP.has(w)); return { tekst: v, woorden: W(rest).length ? W(rest) : v.split(' ').filter(Boolean), alles: W(v), open, plek: W(rest).length ? plek : null, direct: directeVraag(vraag) };
};
// hoe goed past een woord bij een plek: 0 is precies, 9 is niet
const past = (q, w, fout) => {
  if (q.wp.includes(w) || q.nt.includes(w)) return 0; const n = w.length; if (n < 2) return /^\d/.test(w) && q.ap.includes(w) ? 2 : 9; if (n > 2 && q.nt.some(t => t.startsWith(w))) return 1; if (n > 2 && q.wp.some(t => t.startsWith(w))) return 1; if (q.ot.some(t => t === w || n > 2 && t.startsWith(w))) return 1.5; if (n > 3 && q.plat.replace(/ /g, '').includes(w)) return 2;
  if (q.ap.some(t => t === w || n > 2 && !/^\d/.test(w) && t.startsWith(w)) || n > 3 && q.pc && q.pc.startsWith(w)) return 2; if (n > 3 && q.dt.some(t => t.startsWith(w))) return 3;
  if (fout && n > 3) { const max = n > 7 ? 2 : 1; let b = 9; for (const [T, extra] of [[q.nt, 0], [q.wp, 0], [q.ap, 9]]) for (const t of T) { if (t.length < 4 || /^\d/.test(t)) continue; const d = Math.min(scheelt(w, t, max), t.length > n ? scheelt(w, t.slice(0, n), max) : 9); if (d <= max) b = Math.min(b, extra ? 7 : 4 + d); } return b; } return 9;
};
// Alle treffers, beste eerst en dan de dichtstbijzijnde: [{ w, m, q }]. adres: ook plekken die alleen op straatnaam passen.
export const zoekPlekken = (L, vraag, { x = 0, y = 0, plekken = [], adres = true } = {}) => {
  const o = typeof vraag === 'string' ? ontleed(vraag, plekken) : vraag, zoek = (W, fout) => { const uit = []; for (const q of L) { let som = 0, eigen = 0; for (const w of W) { const s = past(q, w, fout); if (s > 8) { som = 99; break; } if (s < 2 || s === 3 || s === 2 && q.plat.replace(/ /g, '').includes(w) || s >= 4 && s < 7) eigen++; som += s; } if (som > 98 || !eigen && !adres) continue;
      let s = som / W.length; if (s > 0 || !W.every(w => q.wp.includes(w))) s = q.plat === o.tekst ? 0 : s + (q.plat.startsWith(o.tekst) ? 0 : .2); uit.push({ w: Math.round(s * 2) / 2, m: Math.hypot(q.x - mx, q.y - my), q }); } return uit; };
  if (o.direct) { const u = direct(L, o.direct); if (u.length || o.direct.tel) return u.map(q => ({ w: 0, m: Math.hypot(q.x - x, q.y - y), q })).sort((a, b) => a.m - b.m); }
  if (!o.woorden.length) return []; let mx = o.plek ? o.plek.x : x, my = o.plek ? o.plek.y : y, u = zoek(o.woorden, false); if (o.plek) { u = u.filter(t => t.m < 1600); const heel = zoek(o.alles, false), al = new Set(heel.map(t => t.q)); u = [...heel, ...u.filter(t => !al.has(t.q)).map(t => ({ ...t, w: t.w + .5 }))]; }
  if (!u.length) u = zoek(o.woorden, true); return u.sort((a, b) => a.w - b.w || a.m - b.m);
};

// ---- gids ----
export const afstand = m => m < 950 ? `${Math.max(10, Math.round(m / 10) * 10)} m` : `${(m / 1000).toFixed(1).replace('.', ',')} km`;
export const ZAAK = ['winkel', 'horeca', 'zorg', 'bedrijf']; // samen 'alle bedrijven'
// kies: { tekst, soort: 'zaak' | 'alles' | nummer, wat: precies soort zaak of leeg, open, volgorde: 'beste' | 'dichtbij' | 'naam' }; isOpen(q) geeft true, false of null (niet bekend)
const inSoort = (S, q, soort) => soort === 'alles' || (soort === 'zaak' ? ZAAK.includes(S[q.s][0]) : q.s === +soort), basis = q => q.wat.split(',')[0]; // 'restaurant, Grieks' telt bij restaurant
// de precieze soorten binnen een keuze, met aantal, op alfabet
export const precies = (L, S, soort) => { const T = new Map(); for (const q of L) if (inSoort(S, q, soort)) T.set(basis(q), (T.get(basis(q)) || 0) + 1); return [...T].sort((a, b) => a[0].localeCompare(b[0], 'nl')); };
export const kiesLijst = (L, S, kies, { x, y, plekken, isOpen }) => {
  const o = ontleed(kies.tekst || '', plekken), goed = q => (!kies.wat || basis(q) === kies.wat) && inSoort(S, q, kies.soort), P = L.filter(goed); let u = o.woorden.length ? zoekPlekken(P, o, { x, y }) : P.map(q => ({ w: 0, m: Math.hypot(q.x - x, q.y - y), q }));
  if (kies.open || o.open) u = u.filter(t => isOpen(t.q)); return kies.volgorde === 'naam' ? u.sort((a, b) => a.q.naam.localeCompare(b.q.naam, 'nl')) : kies.volgorde === 'dichtbij' || !o.woorden.length ? u.sort((a, b) => a.m - b.m) : u;
};
const PER = 40;
export const maakGids = ({ L, S, $, mk, M, teken, open, status, plekken, vlieg, toonAlleen, laagAan, laagUit }) => {
  const vak = $('gids'), veld = $('gidszoek'), soort = $('gidssoort'), fijn = $('gidswat'), volg = $('gidsvolgorde'), nu = $('gidsopen'), telt = $('gidstel'), lijst = $('gidslijst'), meer = $('gidsmeer'), leeg = $('gidsleeg'); let T = [], n = PER, plek = null;
  const aantal = f => L.filter(f).length.toLocaleString('nl-NL'), optie = (v, t, f) => soort.append(new Option(`${t} (${aantal(f)})`, v)); optie('zaak', 'Alle bedrijven', q => ZAAK.includes(S[q.s][0])); optie('alles', 'Alles, ook scholen en speelplekken', () => true); S.forEach(([, naam], s) => optie(s, naam, q => q.s === s));
  const vulFijn = () => { const T = precies(L, S, soort.value); fijn.replaceChildren(new Option(soort.value === 'zaak' || soort.value === 'alles' ? 'Elk soort zaak' : 'Alles in deze soort', ''), ...T.map(([w, k]) => new Option(`${w[0].toUpperCase() + w.slice(1)} (${k})`, w))); fijn.hidden = T.length < 2; }; vulFijn(); soort.addEventListener('change', vulFijn); // voor 'doe', zodat de lijst meteen klopt
  const rij = ({ q, m }) => { const li = mk('li', ''), b = mk('button', ''), t = mk('span', '', 'dd-gidstekst'), st = status(q), k = mk('span', '', 'dd-gidskant'), i = teken(q.s); i.style.setProperty('--k', S[q.s][2]); b.type = 'button'; t.append(mk('b', q.naam), mk('small', [q.wat, q.adres].filter(Boolean).join(', '))); k.append(mk('small', afstand(m))); if (st) k.append(mk('small', st.open ? 'open' : 'dicht', st.open ? 'is-open' : 'is-dicht')); b.append(i, t, k); b.addEventListener('click', () => { vlieg(q); open(q); }); li.append(b); return li; };
  const vul = () => { lijst.replaceChildren(...T.slice(0, n).map(rij)); meer.hidden = T.length <= n; meer.textContent = `Toon er meer (nog ${(T.length - n).toLocaleString('nl-NL')})`; };
  const doe = () => { plek ||= [M.doel.x, M.doel.y]; const kies = { tekst: veld.value, soort: soort.value, wat: fijn.value, open: nu.checked, volgorde: volg.value }; T = kiesLijst(L, S, kies, { x: plek[0], y: plek[1], plekken: plekken(), isOpen: q => { const s = status(q); return s ? s.open : null; } }); n = PER; vul(); lijst.scrollTop = 0; const o = kies.open || ontleed(kies.tekst).open;
    telt.textContent = `${T.length.toLocaleString('nl-NL')} gevonden${o ? '; alleen plekken met bekende openingstijden' : ''}`; leeg.hidden = T.length > 0; toonAlleen(veld.value.trim() || soort.value !== 'alles' || fijn.value || nu.checked ? new Set(T.map(t => t.q)) : null); };
  veld.addEventListener('input', doe); veld.addEventListener('keydown', e => { if (e.key !== 'Escape' || veld.value) e.stopPropagation(); if (e.key === 'Enter' && T.length) { vlieg(T[0].q); open(T[0].q); } if (e.key === 'Escape' && veld.value) { veld.value = ''; doe(); } }); veld.addEventListener('keyup', e => e.stopPropagation()); for (const e of [soort, fijn, volg, nu]) e.addEventListener('change', doe); meer.addEventListener('click', () => { n += PER; vul(); });
  return { toon: tekst => { plek = [M.doel.x, M.doel.y]; if (tekst !== undefined) { veld.value = tekst; soort.value = 'alles'; vulFijn(); nu.checked = false; } laagAan(); doe(); }, dicht: () => { toonAlleen(null); laagUit(); }, zichtbaar: () => !vak.hidden };
};
