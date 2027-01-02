// Alle kaartlagen van Dordrecht op een rij. Eigen kaarten komen uit de lijst van de 3D-viewer (viewer/stad/oud/historie.json), de rest rechtstreeks van de bron.
// Coordinaten: Rijksdriehoek (EPSG:28992). De viewer rekent vanaf het nulpunt OORSPRONG.
import { LEGENDA } from './vector.js?v=304900';
export const OORSPRONG = [105300, 424575], GROEPEN = { nu: 'Nu', lucht: 'Luchtfoto’s', topo: 'Topografische kaarten', stad: 'Stadsplattegronden', kadaster: 'Kadaster en HisGIS', blad: 'Kadaster rond 1832, blad voor blad', polder: 'Polders en eiland', water: 'Rivieren en waterstaat', thema: 'Thema’s' };
const PDOK = 'https://service.pdok.nl/', ESRI = 'https://tiles.arcgis.com/tiles/nSZVuSZjHpEZZbRo/arcgis/rest/services/Historische_tijdreis_';
// tegelrasters: linksboven en meters per beeldpunt op niveau 0
export const RASTER = { pdok: { x: -285401.92, y: 903401.92, r: 3440.64 }, esri: { x: -30515500, y: 31112400, r: 1.5875031750063502 * 2048 } };
const wmts = (dienst, laag, max, vorm = 'png') => ({ soort: 'tegel', raster: 'pdok', min: 6, max, url: (z, x, y) => `${PDOK}${dienst}?service=WMTS&request=GetTile&version=1.0.0&layer=${laag}&style=default&tilematrixset=EPSG:28992&tilematrix=${String(z).padStart(2, '0')}&tilecol=${x}&tilerow=${y}&format=image/${vorm}` });
const wms = (dienst, laag, min = 9, stijl = '') => ({ soort: 'tegel', raster: 'pdok', min, max: 18, url: (z, x, y) => { const m = RASTER.pdok.r / 2 ** z * 256, a = RASTER.pdok.x + x * m, b = RASTER.pdok.y - y * m; return `${PDOK}${dienst}?service=WMS&request=GetMap&version=1.3.0&layers=${laag}&styles=${stijl}&crs=EPSG:28992&bbox=${a},${b - m},${a + m},${b}&width=256&height=256&format=image/png&transparent=true`; } });
const FOTO = [[2016, 'ortho25'], [2017, 'ortho25'], [2018, 'ortho25'], [2019, 'ortho25'], [2020, 'ortho25'], [2021, 'orthoHR'], [2022, 'orthoHR'], [2023, 'orthoHR'], [2024, 'orthoHR'], [2025, 'orthoHR'], [2026, 'orthoHR']];

// H: historie.json, K: kaarten.json, T: topotijdreis.json (jaren waarvan de bron tegels heeft)
// E: extra/extra.json, oude kaarten die alleen op deze kaart staan
// B: blad/bladen.json, losse kadasterbladen. Zonder jaar als getal, zodat je er niet een voor een langs hoeft bij het stappen door de tijd
export const maakLagen = (H, K, T, E = [], B = []) => {
  const L = [
    { id: 'brt', groep: 'nu', naam: 'Kaart van nu', bron: 'BRT-achtergrondkaart, Kadaster (PDOK), CC BY 4.0', ...wmts('brt/achtergrondkaart/wmts/v2_0', 'standaard', 14) },
    { id: 'grijs', groep: 'nu', naam: 'Kaart van nu, grijs', bron: 'BRT-achtergrondkaart, Kadaster (PDOK), CC BY 4.0', ...wmts('brt/achtergrondkaart/wmts/v2_0', 'grijs', 14) },
    { id: 'bgt', groep: 'nu', naam: 'Kaart van elk stukje straat (BGT)', bron: 'BGT, Kadaster (PDOK), CC0', ...wmts('lv/bgt/wmts/v1_0', 'standaardvisualisatie', 16), min: 11 }];
  for (const [jaar, maat] of FOTO) L.push({ id: `foto${jaar}`, groep: 'lucht', jaar, naam: `Luchtfoto ${jaar}`, bron: `Beeldmateriaal Nederland (PDOK), CC BY 4.0. ${maat === 'orthoHR' ? '8 of 10' : '25'} cm per beeldpunt`, ...wmts('hwh/luchtfotorgb/wmts/v1_0', `${jaar}_${maat}`, maat === 'orthoHR' ? 16 : 14, 'jpeg') });
  const live = new Set(T.map(t => parseInt(t))), foto = new Set(FOTO.map(f => f[0]));
  for (const t of T) L.push({ id: `tijdreis${t}`, groep: 'topo', jaar: parseInt(t), naam: `Topografische kaart ${t.replace('_', ' tot ')}`, bron: 'Topotijdreis, Kadaster, via Esri Nederland', soort: 'tegel', raster: 'esri', min: 3, max: 11, url: (z, x, y) => `${ESRI}${t}/MapServer/tile/${z}/${y}/${x}` });
  for (const l of H.lagen) { if (l.groep === 'topo' && live.has(l.jaar) || l.groep === 'lucht' && foto.has(l.jaar)) continue; // van de bron is hij scherper
    if (/^kadaster_1832/.test(l.id)) continue; // staat eronder als getekende kaart
    L.push({ id: l.id, groep: l.groep, jaar: l.jaar, naam: l.naam, bron: l.bron + (l.ra ? '. CC BY-SA 4.0' : ''), afwijking: l.afwijking, soort: 'beeld', vak: rd(l.vak), url: `../viewer/stad/oud/${l.id}.webp` }); }
  L.push({ id: 'hisgis_1832_stad', groep: 'kadaster', jaar: 1832, naam: 'Straatnamen van 1832, de binnenstad', bron: 'HisGIS, https://hisgis.nl', soort: 'beeld', vak: rd([-1000, -275, 2200, 2200]), url: 'extra/hisgis_1832_stad.webp' });
  L.push({ id: 'kadaster_1832', groep: 'kadaster', jaar: 1832, naam: 'Kadaster van 1832, elk perceel', bron: 'HisGIS, https://hisgis.nl, via de provincie Zuid-Holland', noot: 'Opnieuw getekend uit de percelen zelf. Klik op een perceel voor het nummer', kleuren: LEGENDA, soort: 'vector', url: '../viewer/stad/oud/kadaster_1832.json' });
  for (const l of E) L.push({ ...l, soort: 'beeld', vak: rd(l.vak), url: l.bestand });
  for (const l of B) if (l.ligging) L.push({ id: `blad_${l.id}`, groep: 'blad', naam: `${l.naam} (${l.jaar || 'rond 1832'})`, bron: `Nationaal Archief, Den Haag, 4.KADOR-R, nummer ${l.id}, publiek domein`, afwijking: l.afwijking, soort: 'beeld', vak: rd(l.vak), ligging: l.ligging, maat: [l.w, l.h], url: `blad/${l.id}.webp` });
  const vak = rd([-3300, -10575, 18500, 12500]); for (const [id, k] of Object.entries(K.kaart)) L.push({ id: `thema_${id}`, groep: 'thema', naam: k.naam, bron: k.bron, noot: k.noot, kleuren: k.kleuren, soort: 'beeld', vak, url: `../viewer/stad/kaart/${id}.webp` });
  L.push({ id: 'ahn', groep: 'thema', naam: 'Hoogte van de grond, elke halve meter', bron: 'AHN, maaiveld (PDOK), CC0', ...wms('rws/ahn/wms/v1_0', 'dtm_05m', 8) }, { id: 'ahn_dsm', groep: 'thema', naam: 'Hoogte met gebouwen en bomen', bron: 'AHN, oppervlak (PDOK), CC0', ...wms('rws/ahn/wms/v1_0', 'dsm_05m', 8) },
    { id: 'bodem', groep: 'thema', naam: 'Bodemkaart', bron: 'BRO Bodemkaart (PDOK)', noot: 'In de stad zelf is de bodem niet in kaart gebracht.', ...wms('bzk/bro-bodemkaart/wms/v1_0', 'soilarea', 6) }, { id: 'geomorfologie', groep: 'thema', naam: 'Vormen van het landschap', bron: 'BRO Geomorfologische kaart (PDOK)', noot: 'In de stad zelf is dit niet in kaart gebracht.', ...wms('bzk/bro-geomorfologischekaart/wms/v2_0', 'geomorphological_area', 6) });
  for (const [id, naam, s] of [['jong', 'Inwoners tot 15 jaar', 'tot_15_jaar'], ['jongeren', 'Inwoners van 15 tot 25 jaar', '15_tot_25_jaar'], ['volwassen', 'Inwoners van 25 tot 45 jaar', '25_tot_45_jaar'], ['midden', 'Inwoners van 45 tot 65 jaar', '45_tot_65_jaar'], ['senior', 'Inwoners van 65 jaar en ouder', '65_jaar_en_ouder']]) { const stijl = `wijkenbuurten_thema_buurten_gemeentewijkbuurt_perc_personen_${s}`; L.push({ id: `leeftijd_${id}`, groep: 'thema', naam, bron: 'CBS, wijken en buurten 2024 (PDOK), CC BY 4.0', noot: 'Deel van de inwoners, per buurt', legenda: `${PDOK}cbs/wijken-en-buurten-2024/wms/v1_0/legend/buurten/${stijl}.png`, ...wms('cbs/wijkenbuurten/2024/wms/v1_0', 'buurten', 5, stijl) }); }
  const volg = Object.keys(GROEPEN); return L.sort((a, b) => volg.indexOf(a.groep) - volg.indexOf(b.groep) || (a.jaar || 0) - (b.jaar || 0));
};
// vak in de viewer: linksonder, breedte en hoogte. Hier: linksonder en rechtsboven
export const rd = ([x, y, b, h]) => [x + OORSPRONG[0], y + OORSPRONG[1], x + b + OORSPRONG[0], y + h + OORSPRONG[1]];
// oude namen van lagen, zodat een bewaarde link blijft werken
export const HERNOEMD = { hisgis_1832: 'kadaster_1832' };
// hoe een laag erbij ligt, als tekst in de link: id:zichtbaarheid, met een streepje ervoor als hij uit staat
export const naarTekst = (id, { dek, aan }) => `${aan ? '' : '-'}${id}:${Math.round(dek * 100)}`;
export const uitTekst = t => { const m = /^(-?)([\w-]+):(\d{1,3})$/.exec(t); return m ? { id: HERNOEMD[m[2]] || m[2], aan: !m[1], dek: Math.min(100, +m[3]) / 100 } : null; };
// wat bovenop elke kaart kan
export const OVER = [
  { id: 'percelen', naam: 'Perceelgrenzen van nu', bron: 'Kadastrale kaart (PDOK), CC BY 4.0', ...wms('kadaster/kadastralekaart/wms/v5_0', 'Kadastralekaart', 11) },
  { id: 'panden', naam: 'Gebouwen van nu', bron: 'BAG, Kadaster (PDOK)', ...wms('lv/bag/wms/v2_0', 'pand', 11) },
  { id: 'beschermd', naam: 'Beschermde stads- en dorpsgezichten, monumenten', bron: 'Rijksdienst voor het Cultureel Erfgoed (PDOK)', ...wms('rce/beschermde-gebieden-cultuurhistorie/wms/v1_0', 'PS.ProtectedSite', 8) },
  { id: 'riool', naam: 'Riool, gemalen, stuwen en waterkering', bron: 'Waterschappen (Het Waterschapshuis), GWSW en BGT, via PDOK, CC0. Buizen van het straatriool staan niet in de open data', soort: 'riool' },
  { id: 'rivieren', naam: 'Oude rivierlopen', bron: 'Archeologische kaart van de gemeente Dordrecht, ligging bij benadering', soort: 'rivieren' },
  { id: 'tekeningen', naam: 'Bouwtekeningen in het archief', bron: 'Regionaal Archief Dordrecht', soort: 'punten' },
  { id: 'ov', naam: 'Bus en trein: lijnen, haltes en stations', bron: 'Dienstregeling van Qbuzz (NDOV), geldig tot en met 17 april 2027', soort: 'ov' },
  { id: 'vergunning', naam: 'Vergunningen van het laatste jaar', bron: 'Officiële bekendmakingen van de gemeente Dordrecht', soort: 'zaken', kleur: '#16794A' },
  { id: 'melding', naam: 'Meldingen van het laatste jaar', bron: 'Officiële bekendmakingen van de gemeente Dordrecht', soort: 'zaken', kleur: '#B45309' },
  { id: 'fotos', naam: 'Oude foto’s, waar de fotograaf stond', bron: 'Beeldbank van het Regionaal Archief Dordrecht, CC BY-SA 4.0. Plek en kijkrichting berekend', soort: 'fotos' }];
// ---- oude foto's: [x, y, richting, klasse, van, tot, inventarisnummer, id] ----
const BANK = 'https://beeldbank.regionaalarchiefdordrecht.nl/search/detail/id/', BEELD_ = 'https://rad-objects.legendo.nl/images/webpics/';
export const leesFotos = d => d.f.map(([x, y, h, klasse, van, tot, nr, id]) => { const n = nr.split('_')[1] || ''; return { x, y, h, klasse, van, tot, nr, link: BANK + id, beeld: /^\d{2}/.test(n) ? `${BEELD_}${n[0]}/${n[1]}/${nr}.jpg` : null }; });
// foto's zonder jaar doen alleen mee als het hele bereik aanstaat
export const inJaren = (F, a, b, heel) => heel ? F : F.filter(f => f.van !== null && f.tot >= a && f.van <= b);
// wie dicht op elkaar staat wordt een groep: m = breedte van een vakje in meters
export const groepen = (F, m) => { const K = new Map(); for (const f of F) { const k = `${Math.floor(f.x / m)},${Math.floor(f.y / m)}`, g = K.get(k); if (g) { g.L.push(f); g.x += f.x; g.y += f.y; } else K.set(k, { L: [f], x: f.x, y: f.y }); } return [...K.values()].map(g => ({ L: g.L, x: g.x / g.L.length, y: g.y / g.L.length })); };
export const jaarVan = f => f.van === null ? 'Jaar onbekend' : f.van === f.tot ? `${f.van}` : `${f.van} tot ${f.tot}`;
export const wind = h => ['noorden', 'noordoosten', 'oosten', 'zuidoosten', 'zuiden', 'zuidwesten', 'westen', 'noordwesten'][Math.round(h / 45) % 8];
// de knoppen bovenaan: een kaart eronder en wat erop ligt. wissel: kaarten waar je dan tussen kiest
export const POPULAIR = [['Openbaar vervoer', 'grijs', ['ov']], ['Bouwvergunningen', 'grijs', ['vergunning']], ['Meldingen', 'grijs', ['melding']], ['Leeftijd', 'leeftijd_senior', [], ['leeftijd_jong', 'leeftijd_jongeren', 'leeftijd_volwassen', 'leeftijd_midden', 'leeftijd_senior']], ['Riool en gemalen', 'grijs', ['riool']], ['Woningwaarde', 'thema_waarde', []], ['Hoogte', 'thema_hoogte', []], ['Geluid', 'thema_geluid', []], ['Warmte', 'thema_hitte', []], ['Oude foto’s', 'grijs', ['fotos']], ['Oorlog, 1944', 'raf_1944_12_stad', [], ['raf_1944_09', 'raf_1944_12_stad', 'raf_1945_03_stad']], ['Stad in 1832', 'kadaster_1832', []], ['Stad in 1550', 'arch_1550_van_deventer', []]];
// welke tegels een vak bedekken op het niveau dat past bij r meter per beeldpunt
export const tegels = (l, [x0, y0, x1, y1], r) => { const R = RASTER[l.raster], z = Math.min(l.max, Math.max(0, Math.round(Math.log2(R.r / r)))); if (z < l.min) return { z, T: [] }; const m = R.r / 2 ** z * 256, T = []; for (let y = Math.floor((R.y - y1) / m); y <= Math.floor((R.y - y0) / m); y++) for (let x = Math.floor((x0 - R.x) / m); x <= Math.floor((x1 - R.x) / m); x++) T.push({ x, y, vak: [R.x + x * m, R.y - (y + 1) * m, R.x + (x + 1) * m, R.y - y * m] }); return { z, T }; };
// dichtstbijzijnde kaart in de tijd, vooruit (1) of terug (-1)
export const buur = (L, l, kant) => { const D = L.filter(q => q.jaar).sort((a, b) => a.jaar - b.jaar || a.id.localeCompare(b.id)), i = D.indexOf(l); return i < 0 ? kant > 0 ? D[0] : D[D.length - 1] : D[i + kant] || null; };
