/**
 * wiki-structure.js
 *
 * De indeling van de Wiki: tien onderwerpen, en per artikel het onderwerp en de
 * groep waarin het staat. Eén plek voor scripts/build-kennisbank.js (label boven
 * het artikel) en scripts/build-wiki-index.js (startpagina, kruimelpad, index).
 *
 * De indeling volgt docs/superpowers/specs/2026-12-22-academy-een-geheel-voorstel.md,
 * hoofdstuk 3. Een artikel dat hier niet staat komt onder "Overig" en het
 * script build-wiki-index.js meldt het; zet het dan hier in een onderwerp.
 *
 * LESSTOF is geen onderwerp. Het is de tijdelijke plek voor artikelen uit
 * bouw.wiki die volgens het plan lesstof worden onder Leren (/academy/). Ze
 * staan in de zoekfunctie en de A-Z-lijst, maar krijgen geen tegel.
 */

'use strict';

const { readContent } = require('./wiki-content');

// De tien onderwerpen, op volgorde.
const SUBJECTS = [
  { id: 'sectoren', sectors: true,
    nl: 'Soorten bouw per sector', en: 'Construction by sector',
    dnl: 'Aandachtspunten per soort bouw, van restauratie tot waterschappen.',
    den: 'Points of attention for each type of construction, from restoration to water authorities.' },
  { id: 'uitgangspunten',
    nl: 'Constructie: uitgangspunten en normen', en: 'Structure: basis of design and standards',
    dnl: 'Gevolgklasse, levensduur, materialen en het normenstelsel.',
    den: 'Consequence class, design life, materials and the system of standards.' },
  { id: 'belastingen',
    nl: 'Constructie: belastingen', en: 'Structure: loads',
    dnl: 'Eigen gewicht, vloerbelasting, wind, sneeuw en regenwater.',
    den: 'Self-weight, imposed loads, wind, snow and rainwater.' },
  { id: 'ontwerp',
    nl: 'Constructie: ontwerp en vuistregels', en: 'Structure: design and rules of thumb',
    dnl: 'Stabiliteit, belastingafdracht, vervorming, brand en vuistregels.',
    den: 'Stability, load paths, deflection, fire and rules of thumb.' },
  { id: 'geotechniek',
    nl: 'Geotechniek en funderen', en: 'Geotechnics and foundations',
    dnl: 'Grondonderzoek, sonderingen en funderen.',
    den: 'Site investigation, cone penetration tests and foundations.' },
  { id: 'tekenen',
    nl: 'Tekenen en tekeningstandaard', en: 'Drawing and the drawing standard',
    dnl: 'Wat er op een bouwtekening hoort, per fase en per discipline.',
    den: 'What belongs on a construction drawing, by stage and by discipline.' },
  { id: 'bouwkunde',
    nl: 'Bouwkunde, detailleren en bouwfysica', en: 'Building technology, detailing and building physics',
    dnl: 'Details, aansluitingen en veelgemaakte fouten.',
    den: 'Details, junctions and common mistakes.' },
  { id: 'regelgeving',
    nl: 'Regelgeving en vergunningen', en: 'Regulations and permits',
    dnl: 'Vergunningen, bestaande bouw en archiefonderzoek.',
    den: 'Permits, existing buildings and archive research.' },
  { id: 'bouwstijlen',
    nl: 'Bouwstijlen in Nederland', en: 'Architectural styles in the Netherlands',
    dnl: 'Van romaans tot de 20e eeuw, met gevels en lokale bouwtradities.',
    den: 'From Romanesque to the 20th century, with facades and local building traditions.' },
  { id: 'architectuurtheorie',
    nl: 'Architectuurtheorie', en: 'Architectural theory',
    dnl: 'Vitruvius, verhoudingen en de essentie van constructies.',
    den: 'Vitruvius, proportions and the essence of structures.' },
  { id: 'bim',
    nl: 'BIM, GIS en open standaarden', en: 'BIM, GIS and open standards',
    dnl: 'IFC-template, GIS-begrippen en open uitwisseling.',
    den: 'IFC template, GIS concepts and open exchange.' },
];

const LESSTOF = { id: 'lesstof', temporary: true,
  nl: 'Lesstof', en: 'Course material',
  dnl: 'Deze artikelen uit bouw.wiki worden lessen in de Academy. Tot die tijd staan ze hier.',
  den: 'These bouw.wiki articles will become lessons in the Academy. Until then they are kept here.' };

const OVERIG = { id: 'overig', temporary: true, nl: 'Overig', en: 'Other', dnl: '', den: '' };

// Tegels op de wiki-startpagina (scripts/build-wiki-index.js). De tekeningen staan
// in shared/assets/wiki/tegels/ (scripts/build-wiki-tegels.py). TILES: korte titel en beeld per
// onderwerp, plus de artikelen die op de tegel staan (de eerste drie die bestaan).
// breed: true = dubbel zo breed; TILE_ORDER is de volgorde op de muur, vier vakken per rij.
// SECTOR_TILES: de sectoren, in de volgorde van de tegels, met een 3D-beeld uit
// shared/assets/academy/gebouwen/ (scripts/build-gebouwbeelden.cjs).
const TILES = {
  uitgangspunten: { img: 'uitgangspunten.webp', nl: 'Uitgangspunten en normen', en: 'Basis of design and standards', top: ['gevolgklasse-en-betrouwbaarheid', 'normen', 'dnr-2025'] },
  belastingen: { img: 'belastingen.webp', nl: 'Belastingen', en: 'Loads', top: ['windbelasting', 'sneeuwbelasting', 'veranderlijke-belastingen'] },
  ontwerp: { img: 'ontwerp.webp', breed: true, nl: 'Constructief ontwerp', en: 'Structural design', top: ['stabiliteit', 'verticale-belastingafdracht', 'brandwerendheid'] },
  geotechniek: { img: 'geotechniek.webp', nl: 'Geotechniek en funderen', en: 'Geotechnics and foundations', top: ['sonderingen-en-grondonderzoek'] },
  tekenen: { img: 'tekenen.webp', nl: 'Tekenen', en: 'Drawing', top: ['tekeningstandaard', 'checklists-per-tekening', 'tekeningen-controleren'] },
  bouwkunde: { img: 'bouwkunde.webp', breed: true, nl: 'Bouwkunde en details', en: 'Building technology and details', top: ['bouwkundig-detailleren', 'veelgemaakte-teken-en-rekenfouten'] },
  regelgeving: { img: 'vergunningen.webp', nl: 'Vergunningen en bestaande bouw', en: 'Permits and existing buildings', top: ['vergunningen-omgevingswet', 'bestaande-bouw'] },
  bouwstijlen: { img: 'bouwstijlen.webp', breed: true, nl: 'Bouwstijlen in Nederland', en: 'Architectural styles in the Netherlands', top: ['1230-1560-gotiek', 'art-nouveau', 'dordtse-gevels'] },
  architectuurtheorie: { img: 'architectuurtheorie.webp', nl: 'Architectuurtheorie', en: 'Architectural theory', top: ['architectuurtheorie-van-vitruvius', 'verhoudingen-deel-i-introductie'] },
  bim: { img: 'bim.webp', nl: 'BIM en GIS', en: 'BIM and GIS', top: ['inb-template', 'gis'] },
};
// 'regels' (wetstekst) en 'boeken' (bibliotheek) zijn geen onderwerp maar staan wel op de muur.
const TILE_ORDER = ['ontwerp', 'belastingen', 'uitgangspunten', 'geotechniek', 'tekenen', 'bouwkunde', 'regels', 'regelgeving', 'bim', 'architectuurtheorie', 'boeken', 'bouwstijlen'];
const SECTOR_TILES = [
  { slug: 'seriematige-woningbouw', img: 'rijwoningen.webp', nl: 'Seriematige woningbouw', en: 'Serial housing', dnl: 'Herhaling, woningscheidende wanden en maatvoering.', den: 'Repetition, party walls and dimensions.' },
  { slug: 'villabouw', img: 'villa.webp', nl: 'Villabouw', en: 'Villas', dnl: 'Veel glas, overstekken en slanke details.', den: 'Large glazing, cantilevers and slender details.' },
  { slug: 'utiliteitsbouw', img: 'kantoor.webp', nl: 'Utiliteitsbouw', en: 'Non-residential buildings', dnl: 'Veel mensen, brandveiligheid en installaties.', den: 'Many people, fire safety and services.' },
  { slug: 'lichte-industrie', img: 'hal.webp', nl: 'Lichte industrie', en: 'Light industry', dnl: 'Vloeren, kraanbanen en water op het dak.', den: 'Floors, crane runways and water on the roof.' },
  { slug: 'agrarische-bouw', img: 'stal.webp', nl: 'Agrarische bouw', en: 'Agricultural buildings', dnl: 'Stalklimaat, mestkelders en grote overspanningen.', den: 'Barn climate, manure basements and long spans.' },
  { slug: 'restauratie', img: 'gevel.webp', nl: 'Restauratie', en: 'Restoration', dnl: 'Monumenten, houtrot, vocht en behoud.', den: 'Monuments, timber decay, moisture and conservation.' },
  { slug: 'transformatie', img: 'verbouw.webp', nl: 'Transformatie en optoppen', en: 'Conversion and adding storeys', dnl: 'Nieuwe functie of extra lagen op een oud gebouw.', den: 'A new function or extra storeys on an old building.' },
  { slug: 'waterschappen', img: 'gemaal.webp', nl: 'Waterschappen', en: 'Water authorities', dnl: 'Dijken, gemalen, grondwater en opdrijven.', den: 'Dikes, pumping stations, groundwater and uplift.' },
  { slug: 'infra-en-kunstwerken', img: 'brug.webp', nl: 'Infra en kunstwerken', en: 'Infrastructure', dnl: 'Bruggen, verkeer, vermoeiing en fasering.', den: 'Bridges, traffic, fatigue and phasing.' },
];

// Groepen binnen een onderwerp, op volgorde. Sleutel = "<onderwerp>/<groep>".
const GROUPS = {
  'sectoren/overzicht': { nl: 'Overzicht', en: 'Overview' },
  'sectoren/nieuwbouw': { nl: 'Nieuwe gebouwen', en: 'New buildings' },
  'sectoren/bestaand': { nl: 'Bestaande gebouwen', en: 'Existing buildings' },
  'sectoren/water-en-infra': { nl: 'Water en infra', en: 'Water and infrastructure' },
  'uitgangspunten/uitgangspunten': { nl: 'Uitgangspunten', en: 'Basis of design' },
  'uitgangspunten/normen': { nl: 'Normen', en: 'Standards' },
  'uitgangspunten/contract': { nl: 'Contract', en: 'Contract' },
  'belastingen/belastingen': { nl: 'Belastingen', en: 'Loads' },
  'ontwerp/ontwerp': { nl: 'Ontwerp en bruikbaarheid', en: 'Design and serviceability' },
  'ontwerp/uitvoering': { nl: 'Uitvoering en bijzondere bouwwerken', en: 'Construction stage and special structures' },
  'ontwerp/vuistregels': { nl: 'Formules en vuistregels', en: 'Formulas and rules of thumb' },
  'geotechniek/grondonderzoek': { nl: 'Grondonderzoek', en: 'Site investigation' },
  'tekenen/tekeningstandaard': { nl: 'Tekeningstandaard', en: 'Drawing standard' },
  'tekenen/checklists': { nl: 'Checklists per tekening', en: 'Checklists per drawing' },
  'tekenen/controleren': { nl: 'Tekeningen controleren', en: 'Checking drawings' },
  'tekenen/codering': { nl: 'Codering', en: 'Coding' },
  'bouwkunde/detailleren': { nl: 'Detailleren', en: 'Detailing' },
  'bouwkunde/fouten': { nl: 'Fouten voorkomen', en: 'Preventing mistakes' },
  'regelgeving/bestaande-bouw': { nl: 'Bestaande bouw', en: 'Existing buildings' },
  'regelgeving/vergunningen': { nl: 'Vergunningen', en: 'Permits' },
  'bouwstijlen/overzicht': { nl: 'Overzicht', en: 'Overview' },
  'bouwstijlen/middeleeuwen': { nl: 'Middeleeuwen', en: 'Middle Ages' },
  'bouwstijlen/renaissance': { nl: 'Renaissance tot classicisme', en: 'Renaissance to Classicism' },
  'bouwstijlen/neostijlen': { nl: 'Neostijlen (19e eeuw)', en: 'Revival styles (19th century)' },
  'bouwstijlen/20e-eeuw': { nl: '20e eeuw', en: '20th century' },
  'bouwstijlen/gevels': { nl: 'Gevels en lokale bouwtradities', en: 'Facades and local building traditions' },
  'architectuurtheorie/theorie': { nl: 'Theorie', en: 'Theory' },
  'architectuurtheorie/verhoudingen': { nl: 'Verhoudingen', en: 'Proportions' },
  'bim/bim': { nl: 'BIM en GIS', en: 'BIM and GIS' },
  'lesstof/constructieleer': { nl: 'Constructieleer', en: 'Structural mechanics' },
  'lesstof/geotechniek': { nl: 'Geotechniek', en: 'Geotechnics' },
  'lesstof/detailleren': { nl: 'Detailleren', en: 'Detailing' },
  'lesstof/rekenrapport': { nl: 'Rekenrapport', en: 'Calculation report' },
  'lesstof/basis-bouwkunde': { nl: 'Basis bouwkunde', en: 'Building basics' },
  'lesstof/leren': { nl: 'Leren en werkhouding', en: 'Learning and work attitude' },
  'overig/overig': { nl: 'Overig', en: 'Other' },
};

// Artikel (slug onder /wiki/) → "<onderwerp>/<groep>".
const PLACE = {};
function place(key, slugs) {
  if (!GROUPS[key]) throw new Error(`wiki-structure: groep ${key} bestaat niet`);
  for (const s of slugs) {
    if (PLACE[s]) throw new Error(`wiki-structure: ${s} staat twee keer in de indeling`);
    PLACE[s] = key;
  }
}

// 0. Soorten bouw per sector (content/wiki/)
place('sectoren/overzicht', ['sectoren']);
place('sectoren/nieuwbouw', ['seriematige-woningbouw', 'villabouw', 'utiliteitsbouw', 'lichte-industrie', 'agrarische-bouw']);
place('sectoren/bestaand', ['restauratie', 'transformatie']);
place('sectoren/water-en-infra', ['waterschappen', 'infra-en-kunstwerken']);
// 1. Constructie: uitgangspunten en normen
place('uitgangspunten/uitgangspunten', ['gevolgklasse-en-betrouwbaarheid', 'ontwerplevensduur', 'materialen-in-de-constructie']);
place('uitgangspunten/normen', ['historische-normen', 'normen']);
place('uitgangspunten/contract', ['dnr-2025']);
// 2. Constructie: belastingen
place('belastingen/belastingen', ['blijvende-belastingen', 'veranderlijke-belastingen', 'windbelasting', 'sneeuwbelasting', 'regenwateraccumulatie']);
// 3. Constructie: ontwerp en vuistregels
place('ontwerp/ontwerp', ['stabiliteit', 'verticale-belastingafdracht', 'vervormingseisen', 'trillingen', 'brandwerendheid', 'conservering-staal']);
place('ontwerp/uitvoering', ['montage-en-bouwfase', 'drijfvermogen-en-diepgang']);
place('ontwerp/vuistregels', ['constructieleer-formules-a', 'handboek-voor-de-constructeur']);
// 4. Geotechniek en funderen
place('geotechniek/grondonderzoek', ['sonderingen-en-grondonderzoek']);
// 5. Tekenen en tekeningstandaard
place('tekenen/tekeningstandaard', ['tekeningstandaard', 'constructietekeningen']);
place('tekenen/checklists', ['checklists-per-tekening']);
place('tekenen/controleren', ['tekeningen-controleren']);
place('tekenen/codering', ['sfb-codering']);
// 6. Bouwkunde, detailleren en bouwfysica
place('bouwkunde/detailleren', ['bouwkundige-details', 'bouwkunde']);
place('bouwkunde/fouten', ['bouwfouten']);
// 7. Regelgeving en vergunningen
place('regelgeving/bestaande-bouw', ['bestaande-bouw', 'archiefonderzoek']);
place('regelgeving/vergunningen', ['vergunningen-en-regelgeving-a', 'bestemmingsplan']);
// 8. Bouwstijlen in Nederland
place('bouwstijlen/overzicht', ['bouwstijlen', 'bouwstijlen-in-nederland-950-heden']);
place('bouwstijlen/middeleeuwen', ['romaans-950-1250', '1230-1560-gotiek']);
place('bouwstijlen/renaissance', ['1525-1630-renaissance', '1600-1750-barok', '1630-1700-classicisme', '1700-1810-lodewijkstijlen']);
place('bouwstijlen/neostijlen', [
  '1800-1915-neostijlen', 'overzicht-alle-internationale-neostijlen', 'neobarok', '1740-1880-neogotiek',
  '1770-1880-neoclassicisme', '1800-1820-empirestijl', '1870-1915-neorenaissance',
]);
place('bouwstijlen/20e-eeuw', [
  'art-nouveau', '1915-1965-functionalisme', 'nederlandse-architectuurbewegingen-van-de-20ste-eeuw',
  'nederlandse-lokale-stijlontwikkelingen-in-de-20ste-eeuw', '19de-en-20ste-eeuw-sociale-woningbouw',
]);
place('bouwstijlen/gevels', ['dordtse-gevels', 'oud-hollandse-trapgevels']);
// 9. Architectuurtheorie
place('architectuurtheorie/theorie', ['architectuurtheorie-van-vitruvius', 'beknopte-uitleg-over-de-essentie-van-constructies-prof-j-g-wattjes']);
place('architectuurtheorie/verhoudingen', [
  'verhoudingen-deel-i-introductie', 'verhoudingen-deel-ii-een-rationele-benadering', 'verhoudingen-deel-iii-mysticisme-en-theosofie',
]);
// 10. BIM, GIS en open standaarden
place('bim/bim', ['inb-template', 'gis']);
// Lesstof: wordt in fase 2 en 3 lessen onder Leren.
place('lesstof/constructieleer', ['constructieleer-1', 'constructieleer-2', 'ontwerpberekeningen-deel-a-en-b', 'ontwerpberekeningen-deel-b']);
place('lesstof/geotechniek', ['geotechniek-b', 'geotechniek-c']);
place('lesstof/detailleren', ['details-door-de-opleiding-heen']);
place('lesstof/rekenrapport', ['constructie-afdeling']);
place('lesstof/basis-bouwkunde', ['kennisniveau-student-hbo-bouwkunde-jaar-1']);
place('lesstof/leren', ['principe-van-leren', 'leerprincipes', 'kennisniveaus', 'geconcentreerd-werken', 'verantwoordelijkheid']);

// Bewerkte artikelen (content/wiki/, scripts/wiki-content.js): de kop van het
// bestand noemt de groep ("subject"). Staat de slug ook hierboven, dan moet de
// groep gelijk zijn; de plek in de lijst hierboven bepaalt dan de volgorde.
// Een slug die in een bewerkt artikel is opgegaan (merged_from) heeft geen plek meer.
for (const a of readContent()) {
  if (!GROUPS[a.subject]) throw new Error(`wiki-structure: ${a.nl.rel} noemt subject "${a.subject}", maar die groep bestaat niet`);
  if (PLACE[a.slug] && PLACE[a.slug] !== a.subject) throw new Error(`wiki-structure: ${a.slug} staat hier onder ${PLACE[a.slug]} en in ${a.nl.rel} onder ${a.subject}`);
  PLACE[a.slug] = a.subject;
  for (const m of a.merged) delete PLACE[m.slug];
}

const ALL_SUBJECTS = [...SUBJECTS, LESSTOF, OVERIG];
const SUBJECT = Object.fromEntries(ALL_SUBJECTS.map(s => [s.id, s]));
const GROUP_ORDER = Object.keys(GROUPS);
const SLUG_ORDER = Object.keys(PLACE);

/** Onderwerp en groep van een artikel: { subject, key, nl, en, order }. */
function placeOf(slug) {
  const key = PLACE[slug] || 'overig/overig';
  const g = GROUPS[key];
  return { subject: key.split('/')[0], key, nl: g.nl, en: g.en, order: GROUP_ORDER.indexOf(key), known: !!PLACE[slug] };
}

module.exports = { TILES, TILE_ORDER, SECTOR_TILES, SUBJECTS, LESSTOF, OVERIG, ALL_SUBJECTS, SUBJECT, GROUPS, PLACE, GROUP_ORDER, SLUG_ORDER, placeOf };
