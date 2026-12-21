# Plan: de Academy naar een eigen repository (gefaseerd)

Datum: 21 december 2026. Status: richting akkoord, uitvoering later.

## Besluit van de eigenaar

Project Ocondat (`OpenAEC-Foundation/project-ocondat`) wordt hernoemd tot
OpenAEC Academy en wordt de basis van alle Academy-pagina's, de wiki, de
kennisbank en de bibliotheken. De hele Academy verhuist daarheen. Dat mag
gefaseerd: eerst het lopende werk afmaken in de huidige opzet.

## Opzet

1. Hernoemen naar `openaec-academy`. GitHub stuurt oude links door. Eerst
   afstemmen met concept-PR #6 (centrale bouwbibliotheek).
2. Indeling: `site/` met de pagina's op hun webpad (`academy/`, `wiki/`,
   `kennisbank/`, `en/...`, eigen scripts en afbeeldingen); daarnaast
   `library/`, `sources/`, `tools/` voor de bouwbibliotheek.
3. Uitrol: de website-repo blijft de enige uitrol. De workflow haalt met een
   sparse checkout alleen `site/` op en zet die in de site voordat rsync
   draait. Menu, opmaak en lettertypen blijven in de website-repo.
4. Een wijziging in de Academy start de uitrol van de website via
   `repository_dispatch`. Daarvoor is een token als secret nodig, in te
   stellen door een beheerder. Tot dan: handmatig of dagelijks uitrollen.
5. De controles van de website (sitemap, SEO, i18n-generators) worden
   aangepast zodat ze de opgehaalde pagina's meenemen.
6. Volgorde: hernoemen, repo vullen (met geschiedenis waar dat kan), uitrol
   aanpassen, controleren dat alle adressen gelijk blijven, pas dan de oude
   mappen uit de website-repo weghalen.
