// Regelen bij de gemeente: wat je moet aanvragen of doorgeven, met een link naar de goede pagina, en iets op straat aanwijzen om te melden.
// De adressen zijn op 1-1-2027 nagelopen op de site van de gemeente. Er gaat vanuit het model niets naar de gemeente: dat doet de bezoeker daar zelf.
import { plat } from './register.js?v=304600';
import { funda, pararius } from './tekoop.js?v=304600';
const SITE = 'https://cms.dordrecht.nl/Inwoners/Overzicht_Inwoners/', BALIE = 'Dordthuis, Spuiboulevard 200';
export const FIXI = 'https://www.fixi.nl/#/issue/new+map';
// [naam, pagina, andere woorden, aan de balie?, hoort bij een adres?]
export const DIENST = [
  ['Paspoort of ID-kaart aanvragen', 'Paspoort_en_ID_kaart/Afspraak_maken_paspoort_of_ID_kaart', 'nieuw paspoort identiteitskaart idkaart id-kaart', 1],
  ['Paspoort of ID-kaart kwijt', 'Paspoort_en_ID_kaart/Paspoort_of_identiteitskaart_kwijt_of_gestolen', 'verloren gestolen', 1],
  ['Rijbewijs aanvragen of verlengen', 'Rijbewijs/Afspraak_maken_rijbewijs', 'nieuw rijbewijs', 1],
  ['Verhuizing doorgeven', 'Verhuizen_of_inschrijven/Verhuizen_binnen_of_naar_Dordrecht', 'verhuizen inschrijven nieuw adres', 0, 1],
  ['Uittreksel basisregistratie', 'Uittreksels_akten_en_verklaringen/Uittreksel_basisregistratie_personen', 'brp bewijs van inschrijving', 1],
  ['Geboorte aangeven', 'Geboorte_overlijden_en_geslacht_veranderen/Geboorteaangifte_doen', 'aangifte kind baby', 1],
  ['Overlijden aangeven', 'Geboorte_overlijden_en_geslacht_veranderen/Aangifte_van_overlijden', 'aangifte', 1],
  ['Trouwen of partnerschap', 'Trouwen_partnerschap_achternaam_en_echtscheiding', 'bruiloft huwelijk trouwambtenaar', 0],
  ['Parkeervergunning aanvragen', 'Parkeren_verkeer_en_vervoer/Vergunningen_parkeren/Parkeervergunning', 'auto parkeren bewoner', 0, 1],
  ['Parkeren voor bezoek', 'Parkeren_verkeer_en_vervoer/Betaald_parkeren/Parkeren_bezoek', 'bezoekers parkeren', 0, 1],
  ['Omgevingsvergunning aanvragen', 'Bouwen_en_verbouwen_voor_inwoners/Omgevingsvergunning_aanvragen', 'bouwvergunning bouwen verbouwen dakkapel aanbouw kappen slopen', 0, 1],
  ['Omgevingsplan bekijken', 'Bouwen_en_verbouwen_voor_inwoners/Omgevingsplan', 'bestemmingsplan wat mag ik bouwen', 0, 1],
  ['Grof afval laten ophalen', 'https://www.hvcgroep.nl/zelf-regelen/grofafval-afspraak', 'grofvuil milieustraat hvc', 0, 1],
  ['WOZ-waarde en aanslag', 'Belastingen_inwoners/Aanslag_gemeentelijke_belastingen_WOZ_beschikking', 'ozb belasting bezwaar', 0, 1],
  ['Gemeentelijke belastingen betalen', 'Belastingen_inwoners/Gemeentelijke_belastingen_betalen', 'belasting', 0],
  ['Huis te koop in Dordrecht (funda)', funda('koop'), 'kopen koophuis koopwoning makelaar woning wonen verkoop', 0],
  ['Huis te huur in Dordrecht (funda)', funda('huur'), 'huren huurhuis huurwoning makelaar woning wonen verhuur', 0],
  ['Kopen of huren via Pararius', pararius('koop'), 'huis woning makelaar huurwoning koopwoning wonen', 0],
  ['Iets melden op straat', FIXI, 'melding losse tegel stoep lantaarn lantaarnpaal kapot stuk gat in de weg zwerfvuil afval overlast fixi', 0]
].map(([naam, pad, ook, balie, adres]) => ({ naam, url: pad.startsWith('http') ? pad : SITE + pad, ook, balie: !!balie, adres: !!adres, melding: pad === FIXI }));
const RUIS = new Set(['een', 'de', 'het', 'mijn', 'ik', 'wil', 'voor', 'van', 'bij', 'doen', 'maken', 'aan']);
// zoeken op dienst: elk woord dat telt moet ergens in voorkomen
export const zoekDienst = vraag => { const w = plat(vraag).split(' ').filter(q => q && !RUIS.has(q)); return !w.length || w.join('').length < 4 ? [] : DIENST.filter(d => { const T = plat(`${d.naam} ${d.ook}`).split(' '); return w.every(q => T.some(t => t.startsWith(q))); }); };
// tekst om in een melding te plakken; x en y zijn meters in het model
export const plekTekst = (x, y, adres) => `${adres ? `Bij ${adres}, ` : ''}RD ${Math.round(x + 105300)}, ${Math.round(y + 424575)}`;

// een titel als 'Voorstraat 181A' is een adres, 'Gebouw uit 1900' niet
export const isAdres = t => /^(?!Bouwjaar|Gebouw|Rijksmonument|Pand )\p{L}.*\s\d{1,4}\s?[a-zA-Z]?([ -]\w{1,4})?$/u.test(t) && !/\b(uit|van|in) \d{4}$|\b(19|20)\d\d$/.test(t);

export const maakLaag = async (G, U) => {
  const { $, mk, uit, M } = U, H = $('main'), vak = mk('div', '', 'dd-regelen'), melding = mk('p', '', 'dd-noot'); let wijst = false; melding.setAttribute('role', 'status');
  const knop = (t, f, k = 'dd-knop') => { const b = mk('button', t, k); b.type = 'button'; b.addEventListener('click', f); return b; }, link = d => { const a = uit(d.naam, d.url); a.className = 'dd-regel'; return a; };
  const kopie = tekst => { const b = knop('Kopieer de plek', async () => { try { await navigator.clipboard.writeText(tekst); b.textContent = 'Gekopieerd'; } catch { b.textContent = tekst; } }); return b; };
  const zetWijs = a => { wijst = a; H.classList.toggle('is-wijs', a); wijs.setAttribute('aria-pressed', a); melding.textContent = a ? 'Klik in het beeld op wat je wilt melden. Met Escape stop je.' : ''; };
  const wijs = knop('Iets aanwijzen en melden', () => { zetWijs(!wijst); if (wijst && matchMedia('(max-width:768px)').matches) H.dispatchEvent(new CustomEvent('wereld', { detail: null })); }); wijs.setAttribute('aria-pressed', 'false');
  const lijst = mk('div', '', 'dd-regels'); for (const d of DIENST) if (!d.melding) lijst.append(link(d)); vak.append(wijs, melding, lijst, mk('p', 'De links gaan naar de site van de gemeente, HVC, Fixi, funda of Pararius. Dit model is niet van de gemeente en verstuurt zelf niets.', 'dd-noot')); $('regelen').append(vak); $('regelen').closest('details').hidden = false;
  addEventListener('keydown', e => { if (e.key === 'Escape' && wijst) zetWijs(false); });
  const balie = () => M.haken().filter(l => l.zoek).flatMap(l => l.zoek('Dordthuis')).find(t => t.naam === 'Dordthuis');
  const kaart = d => { const t = []; if (d.balie) t.push(`Aan de balie in het ${BALIE}, op afspraak.`); else t.push(d.melding ? 'Wijs in het model aan wat er stuk is, of ga meteen naar Fixi.' : 'Dit regel je op de site.'); const delen = [link({ ...d, naam: d.melding ? 'Naar Fixi' : 'Naar de pagina' })]; if (d.melding) delen.unshift(knop('Aanwijzen in het model', () => { $('kaartweg').click(); zetWijs(true); })); U.toon({ titel: d.naam, tekst: t.join(' '), delen }); };
  const zoek = tekst => zoekDienst(tekst).slice(0, 4).map(d => { const b = d.balie && balie(), D = M.doel; return { naam: d.naam, bij: d.balie ? `regelen, ${BALIE}` : 'regelen', x: b ? b.x : D.x, y: b ? b.y : D.y, d: b ? 190 : D.d, el: b ? 30 : D.el, az: b ? undefined : D.az, soort: 'dienst', na: () => kaart(d) }; });
  // aanwijzen: de eerste klik na de knop is de plek
  const kies = (oog, r, tot) => { if (!wijst) return null; let t = tot; if (r[2] < -.01) { let h = 1; for (let i = 0; i < 6; i++) { const s = (h - oog[2]) / r[2]; h = M.grondH(oog[0] + r[0] * s, oog[1] + r[1] * s); } t = Math.min(t, (h - oog[2]) / r[2]); } if (!(t < 3000)) { melding.textContent = 'Dat is te ver weg. Zoom eerst in.'; return null; } const x = oog[0] + r[0] * t, y = oog[1] + r[1] * t; zetWijs(false);
    const plek = mk('p', 'Adres zoeken…'), vakje = mk('div', ''); vakje.append(plek); U.eiland.naast(x, y).catch(() => null).then(a => { const s = plekTekst(x, y, a && a.naam); plek.textContent = s + '.'; vakje.append(kopie(s)); });
    const naar = uit('Melden bij Fixi', FIXI); naar.className = 'dd-regel'; return { t: .01, titel: 'Melden op deze plek', tekst: 'Kopieer de plek en plak hem in je melding. Fixi opent in een nieuw venster.', delen: [vakje, naar] }; };
  // op de kaart van een gebouw: wat je voor dat adres kunt regelen
  const K = $('kaart'), inh = $('inhoud'); new MutationObserver(() => { if (K.hidden || inh.hidden || inh.querySelector('.dd-adresregelen') || !isAdres(K.querySelector('h2').textContent)) return; const d = mk('details', '', 'dd-adresregelen'), s = mk('summary', 'Regelen voor dit adres'); d.append(s, ...DIENST.filter(q => q.adres).map(link)); inh.append(d); }).observe(K, { childList: true, subtree: true, attributes: true, attributeFilter: ['hidden'] });
  return { zoek, kies };
};
