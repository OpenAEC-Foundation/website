# Bewerkte wiki-artikelen

In deze map staan de wiki-artikelen die de OpenAEC Academy heeft samengevoegd of herschreven. De andere artikelen uit bouw.wiki komen ongewijzigd uit de import (de repository `master-builder-library`). Een bewerkt artikel kan daar niet staan, dus het staat hier.

Per artikel twee bestanden:

- `<slug>.nl.md`: het artikel in het Nederlands. De kop van dit bestand geldt voor beide talen.
- `<slug>.en.md`: hetzelfde artikel in het Engels. In de kop alleen `title` en `description`.

`scripts/build-kennisbank.js` bouwt er `wiki/<slug>/index.html` en `en/wiki/<slug>/index.html` van, met hetzelfde sjabloon als de overgenomen artikelen. De HTML is gegenereerd: pas altijd het Markdown-bestand aan, nooit de HTML.

## Hoe het werkt

1. **Vervangen.** Heeft een bestand hier dezelfde slug als een overgenomen artikel, dan vervangt het dat artikel. Het adres blijft gelijk.
2. **Samenvoegen.** Elke oude slug in `merged_from` wordt niet meer gebouwd. Links ernaartoe uit andere artikelen gaan vanzelf naar het nieuwe artikel.
3. **Doorverwijzen.** `scripts/build-wiki-redirects.js` zet op `/wiki/<oud>/` en `/en/wiki/<oud>/` een doorverwijzing naar het nieuwe artikel, met het anker dat je in `merged_from` opgeeft, en schrijft de nginx-regels. De oude adressen onder `/kennisbank/` gaan dan ook in één stap naar het nieuwe artikel. Je hoeft `data/wiki-redirects.json` hiervoor niet aan te passen.
4. **Auteurs.** De kop noemt de auteurs. Ze staan boven het artikel ("Door Lara Nazari en Maarten Vroegindeweij"), in de voet, in de JSON-LD en op de pagina van elke auteur.
5. **Bron.** Onder het artikel staat een bronvak met links naar de oorspronkelijke pagina's op bouw.wiki, de naam van de oorspronkelijke auteur en de datum van bewerking.
6. **Datum.** "Laatst bijgewerkt" is `updated` uit de kop.

Gaat een artikel op in een eigen wikipagina die niet uit deze map komt (zoals `wiki/bestaande-bouw/`), dan is er geen bestand hier. Zet dan in `data/wiki-redirects.json` een regel met `"from": "/wiki/<oud>/"` en `"kind": "samengevoegd"` (en een voor `/en/wiki/<oud>/`), en zet in de kop van die pagina `<meta name="wiki-authors" content="lara-nazari,maarten-vroegindeweij">`.

## De kop

```
---
title: Checklists per tekening
description: Eén zin voor zoekmachines en de index, hooguit 160 tekens.
subject: tekenen/checklists
authors: [lara-nazari, maarten-vroegindeweij]
updated: 2026-12-22
sources:
  - Voorschriften palenplan | https://bouw.wiki/wiki/Voorschriften_palenplan | 2286
merged_from:
  - voorschriften-palenplan#palenplan
---
```

| Veld | Verplicht | Wat |
|---|---|---|
| `title` | ja | De titel van het artikel. Met een dubbele punt erin: tussen aanhalingstekens. |
| `description` | ja | Eén zin, hooguit 160 tekens. Staat in zoekmachines en in de index. |
| `subject` | ja | De groep waarin het artikel staat: een sleutel uit `GROUPS` in `scripts/wiki-structure.js`, bijvoorbeeld `tekenen/checklists`. Bestaat de groep nog niet, voeg hem daar toe. Wil je de volgorde binnen de groep bepalen, zet de slug dan ook in de lijst in dat script. |
| `authors` | ja | Ids uit `scripts/wiki-authors.js`. Eerst de oorspronkelijke auteur, dan de bewerker. Voor een samengevoegd of herschreven artikel uit bouw.wiki altijd `[lara-nazari, maarten-vroegindeweij]`. |
| `updated` | ja | De datum van de laatste inhoudelijke bewerking, als `jjjj-mm-dd`. Pas hem aan als je de tekst wijzigt. |
| `sources` | bij bouw.wiki | Per oorspronkelijke pagina één regel: titel, adres en revisie, gescheiden door een rechte streep (zie het voorbeeld hierboven). De revisie is `wiki_revision` uit de import. |
| `merged_from` | bij samenvoegen | De oude slugs die in dit artikel zijn opgegaan, elk met het anker van het hoofdstuk waar de tekst nu staat: `oude-slug#anker`. Zonder anker gaat het oude adres naar het begin van het artikel. Niet de slug van het artikel zelf. |

In het Engelse bestand staan alleen `title` en `description`.

Begin een nieuw artikel met het hulpscript. Het vult de bronnen in vanuit de import:

```
node scripts/wiki-content-new.js <nieuwe-slug> <groep> <oude-slug> [<oude-slug> …]
```

## Markdown

Gewone Markdown, met deze afspraken:

- **Koppen.** `##` voor een hoofdstuk (komt in de inhoudsopgave links), `###` daaronder. De titel van de pagina komt uit de kop van het bestand; gebruik geen `#`.
- **Ankers.** `## Palenplan {#palenplan}` geeft de kop een vast anker. Gebruik in het Nederlandse en het Engelse bestand dezelfde ankers. Dan werken `merged_from` en de links vanuit de cursussen in beide talen.
- **Links.** Altijd het volledige pad: `[Tekeningstandaard](/wiki/tekeningstandaard/)`, `[les 5](/academy/bouwtekeningen/#les-5)`, in het Engelse bestand `/en/wiki/…` en `/en/academy/…`. Binnen het artikel: `[details](#details)`. Extern: de volledige `https://`-link. Een pagina die alleen in het Nederlands bestaat (zoals de Tekeningstandaard) link je in het Engels met "(in Dutch)" erachter.
- **Afbeeldingen.** `![Bijschrift.](Bestandsnaam.png)` met de bestandsnaam uit `assets/` van de import; een spatie in de naam schrijf je als `_`. Het bijschrift staat onder het beeld en is ook de alt-tekst. Een beeld uit deze repo geef je met het volledige pad: `![Bijschrift.](/shared/assets/…/beeld.png)`. Zet een afbeelding op een eigen regel. Afbeeldingen die direct op elkaar volgen, komen naast elkaar.
- **Foto's van anderen.** Alleen met een vrije licentie. Zet het bestand (hooguit 1000 px) in `shared/assets/wiki-fotos/` en de maker, licentie en bron in `data/wiki-fotos.json`. De bouw zet ze onder de foto en stopt als er iets ontbreekt.
- **Tabellen.** Gewone Markdown-tabellen. `:-:` in de scheidingsregel centreert een kolom. Een cel kan niet over meer kolommen lopen.
- **Code.** Namen zoals ze op een tekening staan tussen backticks: `` `HEA100` ``.
- HTML in de tekst wordt niet uitgevoerd, behalve `<br>`, `<sub>` en `<sup>`.

Een fout in de kop, een onbekende auteur, een afbeelding die niet bestaat of een link zonder volledig pad stopt de bouw met een melding.

## Schrijfregels

1. **Eerst Nederlands, dan Engels.** Het Engelse bestand is hetzelfde artikel, met dezelfde hoofdstukken, tabellen, afbeeldingen en ankers.
2. **Korte, gewone zinnen.** Spreek de lezer aan met "je". Koppen in gewone zinsvorm: alleen de eerste letter een hoofdletter.
3. **Houd wat klopt.** Alle juiste inhoud van de bronartikelen blijft staan, en alle afbeeldingen met hun bijschrift. Een afbeelding mag alleen weg als ze bij tekst hoorde die is vervallen.
4. **Haal weg wat geen inhoud is.** Plaatshouders, lege koppen, lege tabelrijen en opmerkingen die alleen binnen één bureau of opleiding iets betekenen.
5. **Werk regelgeving bij.** Bouwbesluit 2012 is sinds 1 januari 2024 het Besluit bouwwerken leefomgeving (Bbl). De Wabo en de oude omgevingsvergunning zijn opgegaan in de Omgevingswet. Controleer elke juridische uitspraak bij een officiële bron (wetten.overheid.nl, iplo.nl, rijksoverheid.nl) en link die bron in de tekst. Kun je iets niet controleren, zeg dat dan in de tekst of laat het weg.
6. **Geen namen van commerciële software.** Noem geen reken- of tekenpakketten en geen concurrenten. Staat zo'n naam in tekst die blijft, vervang hem dan door een algemeen woord: "BIM-modelleerprogramma", "rekenblad", "pdf-programma". Uitzondering: een artikel dat over open software gaat.
7. **Link.** Naar verwante wiki-artikelen, naar de cursus waar het onderwerp wordt geleerd (`/academy/…`) en naar het juiste hoofdstuk van de Tekeningstandaard.
8. **Verzin niets.** Geen feiten, getallen of voorbeelden die niet in de bron staan of die je niet hebt nagezocht. Is de bron onduidelijk of onvolledig, zeg dat dan.
9. **Zeg wat het is.** Een afspraak van één bureau is geen norm. Schrijf dat erbij.

## Volgorde van de generatoren

Na elke wijziging in deze map, in deze volgorde, tot een tweede ronde niets meer schrijft:

```
node scripts/build-kennisbank.js
node scripts/build-boeken.js --offline
node scripts/build-wiki-index.js
node scripts/build-wiki-redirects.js
node scripts/build-academy-tabs.js
```

`build-kennisbank.js` heeft de import nodig (`C:/Users/rickd/Documents/GitHub/master-builder-library`, of een ander pad als eerste argument).

Daarna met de hand:

- `sitemap.xml`: de regels van de oude slugs eruit, de nieuwe erin (`/wiki/<slug>/` en `/en/wiki/<slug>/`). `build-wiki-redirects.js` meldt oude adressen die er nog in staan.
- Links naar de oude slugs in handgeschreven pagina's (cursussen, eigen wikipagina's) omzetten naar het nieuwe adres.
- `git add -A` en dan `node --test scripts/check-seo-basics.test.js`.

Op een Windows-checkout zet `build-boeken.js` regeleinden om zonder dat de inhoud verandert. Laat die bestanden buiten de commit.
