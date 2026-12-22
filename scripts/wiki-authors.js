/**
 * wiki-authors.js
 *
 * De auteurs van de wiki: wie welke artikelen schreef. Eén plek voor
 * scripts/build-wiki-index.js (naam bij elk artikel, auteurspagina's, index) en
 * scripts/build-kennisbank.js (bronvak en JSON-LD van de artikelen uit bouw.wiki).
 *
 * Alle artikelen staan onder wiki/. De bron bepaalt de auteur:
 *
 *   bouwwiki  (overgenomen van bouw.wiki, gebouwd door build-kennisbank.js)  → Lara Nazari
 *   wiki      (pagina's van OpenAEC)                                         → Maarten Vroegindeweij
 *
 * Een samengevoegd artikel (fase 2 van het plan) krijgt beide namen; daarvoor
 * is nog geen veld.
 *
 * Boeken (academy/bibliotheek/) hebben hun eigen auteurs en doen hier niet mee.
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
const AUTHOR_BY_SOURCE = { bouwwiki: 'lara-nazari', wiki: 'maarten-vroegindeweij' };

const AUTHORS_HOME = { nl: '/wiki/auteurs/', en: '/en/wiki/auteurs/' };
function authorUrl(id, lang) { return `${AUTHORS_HOME[lang === 'en' ? 'en' : 'nl']}${id}/`; }

/** Wie hoort bij een artikel? source = 'wiki' of 'bouwwiki'. Geeft { author }. */
function creditFor(source) {
  const id = AUTHOR_BY_SOURCE[source];
  return id ? { author: id } : {};
}

module.exports = { AUTHORS, AUTHOR, AUTHOR_BY_SOURCE, AUTHORS_HOME, authorUrl, creditFor };
