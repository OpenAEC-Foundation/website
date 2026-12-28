/**
 * boek-auteurs.js
 *
 * De schrijvers van de boeken in de bibliotheek (academy/bibliotheek/): wie ze
 * waren en welke boeken van hen online staan. scripts/build-wiki-index.js maakt er
 * de pagina's wiki/auteurs/<id>/ (+ en/) van; scripts/build-boeken.js linkt vanaf
 * elk boek naar de schrijver.
 *
 * Regels voor de tekst: alleen feiten met een bron (sources), of van het titelblad
 * van het boek zelf. Spreken bronnen elkaar tegen, laat het weg of zeg het erbij.
 * Van een schrijver zonder vindbare gegevens komt geen pagina.
 *
 *   books     boek-ids uit data/boeken.json, in leesvolgorde
 *   articles  wiki-artikelen die over deze schrijver of zijn werk gaan
 */

'use strict';

const BOOK_AUTHORS = [
  {
    id: 'jg-wattjes', name: 'J.G. Wattjes', fullName: 'Jannes Gerhardus Wattjes', birth: '1879-04-13', death: '1944-03-06', life: '1879–1944',
    books: ['wattjes-1', 'wattjes-2', 'wattjes-3', 'wattjes-4', 'wattjes-5', 'wattjes-6', 'wattjes-7', 'wattjes-8', 'wattjes-9', 'wattjes-10'],
    articles: ['beknopte-uitleg-over-de-essentie-van-constructies-prof-j-g-wattjes'],
    nl: {
      role: 'Architect en hoogleraar bouwkunde in Delft, schrijver van Constructie van gebouwen',
      bio: [
        'Jannes Gerhardus Wattjes werd op 13 april 1879 geboren in Amsterdam. Hij werkte als opzichter en tekenaar, had van 1904 tot 1908 een eigen praktijk als architect, gaf les aan de Academie Minerva in Groningen en was daarna ingenieur bij de Hollandsche IJzeren Spoorweg-Maatschappij. In 1918 werd hij hoogleraar bouwkunde aan de Technische Hoogeschool in Delft. Hij overleed op 6 maart 1944 in Rijswijk.',
        'Zijn tiendelige Constructie van gebouwen behandelt het hele gebouw, van muren, funderingen en kelders tot kappen, torens en koepeldaken. Alleen al deel 1 heeft 527 afbeeldingen. Daarmee is de reeks nog altijd bruikbaar bij onderzoek aan bestaande gebouwen: je ziet hoe men toen bouwde.',
        'Wattjes schreef ook over architectuur, onder meer Constructie en architectuur van winkelpuien (1926) en Moderne kerken in Europa en Amerika (1931).',
      ],
    },
    en: {
      role: 'Architect and professor of building in Delft, author of Constructie van gebouwen',
      bio: [
        'Jannes Gerhardus Wattjes was born in Amsterdam on 13 April 1879. He worked as a supervisor and draughtsman, ran his own architectural practice from 1904 to 1908, taught at the Academie Minerva in Groningen and then worked as an engineer for the railway company Hollandsche IJzeren Spoorweg-Maatschappij. In 1918 he became professor of building at the Technische Hoogeschool in Delft. He died in Rijswijk on 6 March 1944.',
        'His ten-volume Constructie van gebouwen (Construction of buildings) covers the whole building, from walls, foundations and basements to roofs, towers and domes. Volume 1 alone has 527 illustrations. The series is still useful when you investigate existing buildings: it shows how people built at the time.',
        'Wattjes also wrote on architecture, including Constructie en architectuur van winkelpuien (1926, on shop fronts) and Moderne kerken in Europa en Amerika (1931, on modern churches).',
      ],
    },
    sources: [['Wikipedia: J.G. Wattjes', 'https://nl.wikipedia.org/wiki/J.G._Wattjes']],
  },
  {
    id: 'eugen-gugel', name: 'Prof. E.H. Gugel', fullName: 'Eugen Heinrich Gugel', birth: '1832-03-26', death: '1905', life: '1832–1905',
    books: ['gugel-tekst', 'gugel-platen'],
    articles: ['1870-1915-neorenaissance'],
    nl: {
      role: 'Architect en de eerste hoogleraar bouwkunde in Delft',
      bio: [
        'Eugen Heinrich Gugel werd op 26 maart 1832 geboren in Bergzabern, in Duitsland. Hij studeerde in München en werkte daar aan stations, gerechtsgebouwen en paleizen. In 1864 werd hij de eerste hoogleraar bouwkunde aan de nieuwe Polytechnische School in Delft. Dat bleef hij bijna veertig jaar, tot 1902. Hij overleed in 1905 in Den Haag.',
        'Prof. Gugel bouwde het bouwkundeonderwijs in Delft vanaf de grond op. Onder zijn leerlingen waren de architecten J.J. Weve en C. Muysken. Zijn boeken werden tientallen jaren in het onderwijs gebruikt.',
        'De Architectonische Vormleer laat in platen met beschrijving zien hoe je gebouwen ontwerpt en vormgeeft: trappen, daglicht, plattegronden en gevels, tot en met musea, kerken en raadhuizen.',
      ],
    },
    en: {
      role: 'Architect and the first professor of architecture in Delft',
      bio: [
        'Eugen Heinrich Gugel was born in Bergzabern, Germany, on 26 March 1832. He studied in Munich and worked there on railway stations, courthouses and palaces. In 1864 he became the first professor of architecture at the new Polytechnic School in Delft. He held the post for almost forty years, until 1902. He died in The Hague in 1905.',
        'Prof. Gugel built up architectural education in Delft from scratch. His students included the architects J.J. Weve and C. Muysken. His books were used in teaching for decades.',
        'The Architectonische Vormleer (Architectural form) uses plates with descriptions to show how to design buildings: stairs, daylight, floor plans and façades, up to museums, churches and town halls.',
      ],
    },
    sources: [['Wikipedia: Eugen Gugel', 'https://nl.wikipedia.org/wiki/Eugen_Gugel'], ['TU Delft: An Album for Gugel', 'https://repository.tudelft.nl/record/uuid:db9eb722-dc66-47d1-b8ff-3efbf7a787c1']],
  },
  {
    id: 'daniel-vandepitte', name: 'Daniël Vandepitte', birth: '1922-05-29', death: '2016-06-21', life: '1922–2016',
    books: ['vandepitte-1', 'vandepitte-2', 'vandepitte-3'], articles: [],
    nl: {
      role: 'Bruggenbouwer en hoogleraar in Gent, schrijver van Berekening van constructies',
      bio: [
        'Daniël Vandepitte werd op 29 mei 1922 geboren in Poperinge, in België. Tot 1956 werkte hij als ingenieur bij Bruggen en Wegen. Daar ontwierp hij 19 wegbruggen en 6 spoorbruggen over de Ringvaart in Gent. In 1960 werd hij gewoon hoogleraar aan de Universiteit Gent, waar hij vanaf 1969 ook rector was. Hij overleed op 21 juni 2016 in Gent.',
        'Zijn driedelige Berekening van constructies verscheen tussen 1979 en 1981. Het werk loopt van arbeids- en energiemethoden, wringing en windbelasting tot staalconstructies en balkloze vloeren.',
      ],
    },
    en: {
      role: 'Bridge designer and professor in Ghent, author of Berekening van constructies',
      bio: [
        'Daniël Vandepitte was born in Poperinge, Belgium, on 29 May 1922. Until 1956 he was an engineer with the Belgian roads and bridges authority, where he designed 19 road bridges and 6 railway bridges across the Ringvaart canal in Ghent. In 1960 he became full professor at Ghent University, where he was also rector from 1969. He died in Ghent on 21 June 2016.',
        'His three-volume Berekening van constructies (Analysis of structures) appeared between 1979 and 1981. It ranges from work and energy methods, torsion and wind loading to steel structures and flat slabs.',
      ],
    },
    sources: [['Universiteit Gent: Laboratorium Magnel-Vandepitte', 'https://www.ugent.be/ea/structural-engineering/nl/onderzoek/magnel-vandepitte'], ['Wikipedia: Daniël Vandepitte', 'https://nl.wikipedia.org/wiki/Dani%C3%ABl_Vandepitte']],
  },
  {
    id: 'symon-bosboom', name: 'Symon Bosboom', fullName: 'Simon Bosboom', birth: '1614', death: '1662', life: '1614–1662',
    books: ['bosboom'], articles: [],
    nl: {
      role: 'Beeldhouwer, architect en stadssteenhouwer van Amsterdam in de 17de eeuw',
      bio: [
        'Symon Bosboom werd in 1614 geboren in Emden. Hij werkte onder Jacob van Campen mee aan het stadhuis van Amsterdam, nu het Paleis op de Dam. In 1651 kwam hij in dienst van de stad en in 1653 volgde hij Willem de Keyser op als meester-steenhouwer. Hij overleed in Amsterdam; de meeste bronnen noemen 1662.',
        'Zijn Cort onderwys vande vyf colommen legt de vijf klassieke zuilenorden uit voor leerlingen, naar het werk van de Italiaanse architect Vincenzo Scamozzi. Het boekje is vaak herdrukt en gold lang als handboek. De uitgave in de bibliotheek is van 1694.',
      ],
    },
    en: {
      role: 'Sculptor, architect and city stonemason of Amsterdam in the 17th century',
      bio: [
        'Symon Bosboom was born in Emden in 1614. Under Jacob van Campen he worked on the Amsterdam town hall, now the Royal Palace on Dam Square. The city employed him from 1651, and in 1653 he succeeded Willem de Keyser as master stonemason. He died in Amsterdam; most sources give 1662.',
        'His Cort onderwys vande vyf colommen (Short lesson on the five columns) explains the five classical orders to students, after the work of the Italian architect Vincenzo Scamozzi. It was reprinted many times and long served as a handbook. The edition in the library dates from 1694.',
      ],
    },
    sources: [['Wikipedia: Simon Bosboom', 'https://nl.wikipedia.org/wiki/Simon_Bosboom']],
  },
  {
    id: 'l-zwiers', name: 'L. Zwiers', books: ['zwiers'], articles: [],
    nl: {
      role: 'Architect en waterbouwkundige, schrijver van Houtconstructies',
      bio: [
        'Op het titelblad noemt L. Zwiers zich architect en waterbouwkundige. Houtconstructies is het eerste deel van het Handboek der burgerlijke bouwkunde en verscheen in 1907 bij Van Mantgem en De Does in Amsterdam. Zwiers schreef het voor ambachtslieden, onderbazen, opzichters en aankomende architecten.',
        'Over het leven van Zwiers hebben we nog geen betrouwbare gegevens. Weet je meer? Mail naar info@open-aec.com.',
      ],
    },
    en: {
      role: 'Architect and hydraulic engineer, author of Houtconstructies',
      bio: [
        'On the title page L. Zwiers is described as an architect and hydraulic engineer. Houtconstructies (Timber structures) is the first volume of the Handboek der burgerlijke bouwkunde and was published in 1907 by Van Mantgem en De Does in Amsterdam. Zwiers wrote it for craftsmen, foremen, site supervisors and future architects.',
        'We do not yet have reliable information about the life of Zwiers. Do you know more? Email info@open-aec.com.',
      ],
    },
    sources: [['Google Books: Houtconstructies', 'https://books.google.nl/books/about/Houtconstructies.html?id=iaFkPAAACAAJ']],
  },
];

// Boeken van iemand die ook wiki-artikelen schreef (scripts/wiki-authors.js).
const BOOKS_BY_WIKI_AUTHOR = { 'lara-nazari': ['nazari'] };

// Boek → id van de auteurspagina.
const AUTHOR_BY_BOOK = {};
for (const a of BOOK_AUTHORS) for (const b of a.books) AUTHOR_BY_BOOK[b] = a.id;
for (const [id, list] of Object.entries(BOOKS_BY_WIKI_AUTHOR)) for (const b of list) AUTHOR_BY_BOOK[b] = id;

module.exports = { BOOK_AUTHORS, BOOKS_BY_WIKI_AUTHOR, AUTHOR_BY_BOOK };
