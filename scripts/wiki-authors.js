/**
 * wiki-authors.js
 *
 * De auteurs van de wiki: wie welke artikelen schreef. Eén plek voor
 * scripts/build-wiki-index.js (naam bij elk artikel, auteurspagina's, index) en
 * scripts/build-kennisbank.js (bronvak en JSON-LD van de kennisbankartikelen).
 *
 *   kennisbank/**  (overgenomen van bouw.wiki)  → Lara Nazari
 *   wiki/**        (pagina's van OpenAEC)       → Maarten Vroegindeweij
 *
 * Uitzondering: de groep "Berekening van Constructies" bestaat uit gescande
 * pagina's van het boek van Prof. D. Vandepitte. Daar is Vandepitte de auteur
 * van het boek en heeft Lara de pagina's op de wiki gezet.
 *
 * Boeken (kennisbank/boeken/) hebben hun eigen auteurs en doen hier niet mee.
 * Op een auteurspagina staan alleen naam, rol en artikelen: geen foto, geen
 * e-mailadres, geen andere persoonsgegevens.
 */

'use strict';

const AUTHORS = [
  {
    id: 'lara-nazari',
    name: 'Lara Nazari',
    nl: { role: 'Schreef de artikelen van bouw.wiki' },
    en: { role: 'Wrote the bouw.wiki articles' },
  },
  {
    id: 'maarten-vroegindeweij',
    name: 'Maarten Vroegindeweij',
    nl: {
      role: 'Initiatiefnemer van de OpenAEC Foundation; schrijft de wiki-pagina\'s over constructief rekenen en tekenen',
      more: { text: 'Over de OpenAEC Foundation', url: '/over-ons.html' },
    },
    en: {
      role: 'Initiator of the OpenAEC Foundation; writes the wiki pages on structural design and drawing',
      more: { text: 'About the OpenAEC Foundation', url: '/en/over-ons.html' },
    },
  },
];
const AUTHOR = Object.fromEntries(AUTHORS.map(a => [a.id, a]));

// Bron van het artikel → auteur.
const AUTHOR_BY_SOURCE = { kennisbank: 'lara-nazari', wiki: 'maarten-vroegindeweij' };

// Gescande boekpagina's: de groep (Nederlandse naam van de kennisbankgroep), de
// auteur van het boek en wie de pagina's op de wiki zette.
const SCANS = {
  group: 'Berekening van Constructies (gescande boekpagina\'s)',
  groupId: 'berekening-van-constructies',
  bookAuthor: 'Prof. D. Vandepitte',
  addedBy: 'lara-nazari',
};

const AUTHORS_HOME = { nl: '/wiki/auteurs/', en: '/en/wiki/auteurs/' };
function authorUrl(id, lang) { return `${AUTHORS_HOME[lang === 'en' ? 'en' : 'nl']}${id}/`; }

/**
 * Wie hoort bij een artikel? source = 'wiki' of 'kennisbank'; groupNl = de
 * Nederlandse groepsnaam (alleen nodig voor de kennisbank).
 * Geeft { author } of, voor de gescande boekpagina's, { bookAuthor, addedBy }.
 */
function creditFor(source, groupNl) {
  if (source === 'kennisbank' && groupNl === SCANS.group) return { bookAuthor: SCANS.bookAuthor, addedBy: SCANS.addedBy };
  const id = AUTHOR_BY_SOURCE[source];
  return id ? { author: id } : {};
}

module.exports = { AUTHORS, AUTHOR, AUTHOR_BY_SOURCE, SCANS, AUTHORS_HOME, authorUrl, creditFor };
