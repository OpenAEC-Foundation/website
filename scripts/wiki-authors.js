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
 * Een artikel kan meer dan één auteur hebben. Een samengevoegd of herschreven
 * artikel uit bouw.wiki (content/wiki/<slug>.nl.md) noemt in zijn kop beide:
 * "authors: [lara-nazari, maarten-vroegindeweij]", eerst de oorspronkelijke
 * auteur, dan de bewerker. build-kennisbank.js zet die ids in de pagina
 * (<meta name="wiki-authors">) en build-wiki-index.js leest ze daar. Een eigen
 * wikipagina kan dezelfde meta-regel dragen. Zonder die regel bepaalt de bron
 * de auteur.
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

/**
 * Wie hoort bij een artikel? source = 'wiki' of 'bouwwiki'; ids = de auteurs die
 * de pagina zelf noemt (mag leeg zijn). Geeft { author, authors }: author is de
 * eerste auteur, authors de hele lijst.
 */
function creditFor(source, ids) {
  const list = (ids && ids.length ? ids : [AUTHOR_BY_SOURCE[source]]).filter(Boolean);
  for (const id of list) if (!AUTHOR[id]) throw new Error(`wiki-authors: auteur "${id}" bestaat niet`);
  return list.length ? { author: list[0], authors: list } : { authors: [] };
}

/** "A", "A en B", "A, B en C". */
function joinNames(names, and) {
  if (names.length < 2) return names.join('');
  return `${names.slice(0, -1).join(', ')} ${and} ${names[names.length - 1]}`;
}

module.exports = { AUTHORS, AUTHOR, AUTHOR_BY_SOURCE, AUTHORS_HOME, authorUrl, creditFor, joinNames };
