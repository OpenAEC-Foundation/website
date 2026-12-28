/**
 * Codes van de kennis: domein (3 letters) en onderwerp (2 cijfers), bijvoorbeeld BRA-02.
 * Een functie heeft de code F-<code>, bijvoorbeeld F-B3.
 * Codes zijn vast: hernummer niet en hergebruik geen nummer, nieuwe onderwerpen komen achteraan.
 * Per onderwerp: de titel zoals in functieprofielen-kennis.js, met '=' ertussen voor titels
 * die hetzelfde onderwerp zijn. '<functie>:<titel>' geldt alleen voor die functie en gaat voor.
 */
const domains = [
  ['TEK', ['Tekenen en modelleren', 'Drawing and modelling'], ['bwt', 'cst', 'std'], ['Tekeningen lezen=Constructietekening lezen=Ontwerptekening lezen', 'Tekenprogramma=Modelleren', 'Maatvoering', 'Symbolen', 'Eigen controle=Nauwkeurig werken=Dubbelcheck=Aansluiten op de berekening', 'Tekeningen controleren=Maten en aansluiting', 'Wapening tekenen']],
  ['WIS', ['Wiskunde', 'Mathematics'], [], ['Rekenen en afronden', 'Eenheden', 'Schaal en procenten', 'Oppervlakte en inhoud', 'Pythagoras', 'Hoeken en helling', 'Formules', 'Machten en wortels', 'Grafieken', 'Vectoren', 'Differentiëren en integreren', 'Schatten en spreiding']],
  ['DET', ['Detailleren en materialen', 'Detailing and materials'], ['details'], ['Opbouw van een gebouw', 'Knooppunten=Detailleren=Aansluitingen=Knelpunten', 'Materialen', 'Houtskeletbouw', 'Standaarddetails', 'Meerdere materialen=Eén materiaal door en door', 'Maattoleranties']],
  ['CON', ['Constructie', 'Structures'], ['cst', 'stab', 'vert', 'rap', 'gk'], ['Krachten=Constructie', 'Belastingen', 'Mechanica', 'Stabiliteit', 'Staal', 'Hout', 'Staal, hout en beton', 'Beton', 'Metselwerk', 'Verbindingen', 'Portalen en raamwerken', 'Rekenrapport=Berekening', 'Normen=Normen en achtergrond', 'Tweede orde en trillingen', 'Gevolgklassen', 'Robuustheid', 'Constructieve samenhang=Uitgangspunten', 'Taakverdeling', 'C6:Risico’s', 'Second opinion']],
  ['GEO', ['Fundering en grond', 'Foundations and soil'], ['sond'], ['Fundering=Fundering op staal en palen', 'Geotechniek']],
  ['BRA', ['Brand', 'Fire'], ['brand', 'bbl'], ['Brand en begrippen', 'Brandcompartimenten', 'Vluchtroutes', 'WBDBO', 'Constructie bij brand', 'Doorvoeren en aansluitingen']],
  ['FYS', ['Bouwfysica', 'Building physics'], ['warmte'], ['Isolatie=Rc-waarden', 'Vocht=Rc en dampspanning', 'Geluid=Geluid en vocht', 'Daglicht', 'Koudebruggen', 'Bouwfysica', 'Akoestiek', 'Zomercomfort']],
  ['REG', ['Regels en vergunningen', 'Regulations and permits'], ['bblcursus', 'bbl', 'verg'], ['Bouwregels=Het Bbl lezen', 'Vrije hoogte, trap en deur', 'Energie en milieu', 'Vergunning=Soorten toestemming', 'Omgevingsplan=Omgevingsrecht', 'Overheden', 'Termijnen', 'Onderzoeken', 'Slopen en saneren', 'Verplichte keuringen', 'Gelijkwaardigheid']],
  ['INS', ['Installaties', 'Building services'], [], ['Soorten installaties=Installaties herkennen', 'Installatieconcepten=Installatieconcept=Installatieadvies', 'Ventilatiesystemen', 'Ventilatiebalans=Ventilatie', 'Riolering', 'Water en elektra', 'Sparingen=Afstemming installaties', 'Technische ruimte', 'Warmteverlies', 'Warmtepomp', 'Kanalen en leidingen', 'Koeling en comfort', 'Regeling', 'Integraal ontwerp', 'Inregelen']],
  ['ENE', ['Energieprestatie', 'Energy performance'], ['warmte'], ['Begrippen', 'Schil meten=Meettekening', 'Kozijnen', 'Leidinglengtes', 'BENG-indicatoren', 'Sturen op BENG', 'Afwijkende gebouwen', 'NTA 8800 en protocol', 'Opnamedossier=Bewijs', 'Registreren', 'Maatwerk', 'Routekaart=Verduurzamen=Verduurzamingsplan', 'Berekend en werkelijk']],
  ['MIL', ['Milieu en natuur', 'Environment and nature'], ['gis'], ['Soorten uitstoot', 'Coördinaten', 'Invoer verzamelen', 'Aanleg en gebruik', 'Natuurgebieden']],
  ['BES', ['Bestaande bouw en erfgoed', 'Existing buildings and heritage'], ['bestaand', 'archief', 'stijlen', 'histnorm'], ['Renovatie=Bestaande bouw', 'Opnemen', 'Oude verbindingen', 'Bouwstijlen', 'Restauratietechniek', 'Oude bouwmethoden', 'Bouwhistorisch onderzoek', 'Herbestemming=Herbestemmen', 'Monumentenregels', 'Archief=Archieven kennen', 'Zoeken', 'Stukken herkennen', 'AR:Beoordelen', 'AR:Vastleggen', 'Gebreken herkennen', 'Schadeonderzoek=Onderzoek']],
  ['PRD', ['Productie en montage', 'Production and assembly'], ['montage', 'details'], ['Productie', 'Productietekening', 'Uittrekstaat', 'Montagetekening', 'Transport en hijsen', 'Gegevens', 'Planning met de fabriek', 'Vroeg meedenken', 'Vrijgeven']],
  ['UIT', ['Uitvoering en kwaliteit', 'Construction and quality'], ['werk', 'controle'], ['Keuringsmomenten=Controle in het werk', 'Uitvoering', 'Meten', 'Vastleggen', 'Veiligheid', 'Kwaliteitsborging', 'Opleveren']],
  ['KOS', ['Kosten', 'Cost'], ['calc'], ['Hoeveelheden', 'Kostenopbouw', 'Begroten=Kosten', 'Prijspeil', 'Onzekerheid', 'Kosten en subsidie', 'Offertes']],
  ['PRO', ['Project en contract', 'Project and contract'], ['proces', 'dnr'], ['Plannen=Planning en budget', 'Budget', 'Contract=Contracten', 'Vergaderen=Regie', 'Fasering', 'Aanbesteden', 'Eisen omschrijven=Technische omschrijving', 'Status', 'Haalbaarheid']],
  ['INF', ['Informatie en BIM', 'Information and BIM'], ['sfb', 'std', 'zelfbouwen'], ['IFC', 'Informatieafspraken', 'Botsingen=Samenwerken in modellen', 'Codering', 'Programmeren', 'Gegevens opschonen', 'Versiebeheer', 'Werken met AI', 'Koppelingen', 'Beveiliging en privacy', 'Software invoeren']],
  ['VAS', ['Vastgoed', 'Real estate'], [], ['Vastgoedtermen', 'Oppervlakten', 'Openbare bronnen', 'Gebouwdossier', 'Conditiemeting', 'Onderhoudsplan', 'Exploitatie', 'Rendement', 'Huurrecht', 'V3:Contracten', 'Residueel rekenen', 'V4:Risico’s', 'Scenario’s', 'Portefeuillestrategie', 'Financiering', 'Waardering', 'Huurderscontact']],
  ['ADV', ['Advies en communicatie', 'Advice and communication'], [], ['Toelichten', 'Schrijven en spreken=Rapporteren=Rapport=Opmerkingen', 'Overleg', 'Belangen=Onderhandelen', 'Onafhankelijkheid', 'Deskundigenrol=Recht', 'Breed vakinzicht=Vakgebied', 'Besturen']],
  ['LER', ['Leren en begeleiden', 'Learning and guiding'], ['leer', 'focus', 'lesgeven'], ['Manier van werken=Actiecyclus', 'Uitleggen=Begeleiden', 'Leren begrijpen', 'LM:Beoordelen', 'Gesprek', 'Leidinggeven=Team', 'Vakinhoud', 'Kennis delen']],
];
const slug = { TEK: 'tekenen', WIS: 'wiskunde', DET: 'detailleren', CON: 'constructie', BRA: 'brand', FYS: 'bouwfysica', UIT: 'uitvoering' };
const lookup = {};
const index = ([code, , , subjects]) => subjects.forEach((s, n) => s.split('=').forEach((t) => {
  if (lookup[t]) throw new Error(`Onderwerp staat er twee keer in: ${t}`);
  lookup[t] = `${code}-${String(n + 1).padStart(2, '0')}`;
}));
domains.forEach(index);
// nieuwe domeinen uit een ander bestand komen altijd achteraan, zodat bestaande codes gelijk blijven
const addDomain = (d) => { if (domains.some((x) => x[0] === d[0])) return; domains.push(d); index(d); };
const codeOf = (role, title) => {
  const c = lookup[`${role}:${title}`] || lookup[title];
  if (!c) throw new Error(`Geen code voor onderwerp: ${role} ${title}`);
  return c;
};
module.exports = { domains, slug, codeOf, addDomain };
