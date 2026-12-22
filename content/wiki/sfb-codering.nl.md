---
title: NL-SfB-codering
description: Wat NL-SfB is, hoe de code is opgebouwd en waar je hem gebruikt, op tekeningen, in lagen, modellen en bibliotheken. Met de tabel van alle hoofdgroepen.
subject: tekenen/codering
authors: [lara-nazari, maarten-vroegindeweij]
updated: 2026-12-22
sources:
  - SFB-Codering | https://bouw.wiki/wiki/SFB-Codering | 665
---

NL-SfB is de Nederlandse codering voor onderdelen van een gebouw. Een buitenwand heeft code 21, een vloer code 23, een dak code 27. Iedereen die de code kent, weet dan meteen waar het over gaat, ook als het onderdeel in elk bureau anders heet.

## Wat is NL-SfB {#wat-is-het}

De codering komt uit Zweden, waar SfB in 1947 begon. Nederland nam hem over en paste hem aan. In 1991 verscheen een versie voor elementenbegrotingen, de Elementenmethode '91. De laatste uitgave in boekvorm is van 2005. Sinds 1 april 2026 is Ketenstandaard Bouw en Techniek eigenaar en beheerder. Er wordt gewerkt aan een nieuwe versie samen met België ([Ketenstandaard, Geschiedenis en beheer](https://ketenstandaard.nl/nlbe-sfb-facts/geschiedenis-en-beheer/)).

NL-SfB heeft vijf tabellen ([White paper NL-SfB](https://www.digigo.nu/wp-content/uploads/2023/11/White_Paper_NL-SfB.pdf)):

| Tabel | Onderwerp |
|---|---|
| 0 | Ruimtelijke voorzieningen |
| 1 | Functionele gebouwelementen |
| 2 | Constructiemethoden |
| 3 | Constructiemiddelen |
| 4 | Activiteiten, kenmerken en eigenschappen |

In de praktijk gebruikt bijna iedereen alleen tabel 1. Zegt iemand "de SfB-code", dan gaat het daarover. Dit artikel ook.

## Zo is de code opgebouwd {#opbouw}

De code wordt van links naar rechts steeds preciezer.

| Deel van de code | Betekenis | Voorbeeld |
|---|---|---|
| Eerste cijfer | De hoofdgroep | `2-` ruwbouw |
| Eerste twee cijfers | Het element | `21` buitenwanden |
| Derde cijfer, na de punt | Een verdeling, bij wanden in niet-constructief en constructief | `21.2` buitenwanden, constructief |
| Vierde cijfer | De uitvoering | `21.21` buitenwanden, constructief, massieve wanden |

Twee cijfers zijn genoeg voor een laag of een lijst. In een BIM-model gebruik je meestal vier cijfers. Let op het verschil tussen `21` en `22`: dezelfde wand krijgt een andere code als hij binnen staat.

## Waar gebruik je de code {#gebruik}

- **Op tekeningen en in lagen.** De code staat in de laagnaam, bijvoorbeeld `A-21-buitenwand`. Zo zet je alle buitenwanden in één keer aan of uit. De opbouw van laagnamen staat in de [Tekeningstandaard](/wiki/tekeningstandaard/#classificatie).
- **In een BIM-model.** De BIM basis ILS vraagt om een NL-SfB-code op elk element ([digiGO](https://www.digigo.nu/ilsen-en-richtlijnen/bim-basis-ils/)). Je kunt het model er dan op filteren en sorteren.
- **In een bibliotheek.** Sorteer details, objecten en productinformatie op code, dan vind je ze terug. De [INB-template](/wiki/inb-template/) heeft de codes als IFC-bestand.
- **In een begroting.** De kosten staan dan per element bij elkaar.

De code zegt wat een onderdeel doet en niet waarvan het is gemaakt. Een dragende buitenwand van beton en een van kalkzandsteen kunnen dezelfde code hebben. Zet het materiaal dus apart in het model.

## Tabel: hoofdgroepen en elementen {#tabel}

Dit zijn de codes van twee cijfers. De namen komen uit een lijst voor bureaugebruik en wijken soms iets af van de officiële tabel. In die tabel heet groep 1 bijvoorbeeld "funderingen" en groep 2 "ruwbouw". Codes op een 0 of een 9, zoals 20 en 39, gebruikt de lijst als verzamelcode. Voor een contract of een model dat je uitwisselt, gebruik je de officiële tabel.

| Code | Omschrijving |
|---|---|
| **1-** | **Onderbouw** |
| 10 | Onderbouw |
| 11 | Bodemvoorzieningen |
| 13 | Vloeren op grondslag |
| 16 | Funderingsconstructie |
| 17 | Paalfundering |
| 19 | Onderbouw algemeen |
| **2-** | **Bovenbouw** |
| 20 | Bovenbouw |
| 21 | Buitenwanden |
| 22 | Binnenwanden |
| 23 | Vloeren, galerijen |
| 24 | Trappen, hellingen |
| 27 | Daken |
| 28 | Hoofddraagconstructies |
| **3-** | **Afbouw** |
| 30 | Afbouw |
| 31 | Wandopeningen, buiten |
| 32 | Wandopeningen, binnen |
| 33 | Vloeropeningen |
| 34 | Balustrades en dergelijke |
| 35 | Plafonds |
| 37 | Dakopeningen |
| 38 | Inbouwpakketten anders dan 31 t/m 37 |
| 39 | Afbouw |
| **4-** | **Afwerkingen** |
| 40 | Afwerkingen |
| 41 | Buitenwandafwerkingen |
| 42 | Binnenwandafwerkingen |
| 43 | Vloerafwerkingen |
| 44 | Trap- en hellingafwerkingen |
| 45 | Plafondafwerkingen |
| 47 | Dakafwerkingen |
| 48 | Afwerkingspakketten |
| 49 | Afwerking algemeen |
| **5-** | **Mechanische installaties** |
| 50 | Mechanische installaties |
| 51 | Warmteopwekkingsinstallaties |
| 52 | Rioleringsinstallaties |
| 53 | Waterinstallaties |
| 54 | Gasinstallaties |
| 55 | Koelinstallaties |
| 56 | Warmtedistributie-installaties |
| 57 | Luchtbehandelingsinstallaties |
| 58 | Klimaatregelingsinstallaties |
| 59 | Mechanische installaties |
| **6-** | **Elektrische installaties** |
| 60 | Elektrische installaties |
| 61 | Centrale elektrotechnische installaties |
| 62 | Krachtstroominstallaties |
| 63 | Verlichtingsinstallaties |
| 64 | Communicatie-installaties |
| 65 | Beveiligingsinstallaties |
| 66 | Transportinstallaties, zoals liften |
| 69 | Elektrische installaties algemeen |
| **7-** | **Vaste inrichtingen** |
| 70 | Vaste inrichtingen |
| 71 | Vaste verkeersvoorzieningen |
| 72 | Vaste gebruikersvoorzieningen |
| 73 | Vaste keukenvoorzieningen |
| 74 | Vaste sanitaire voorzieningen |
| 75 | Vaste onderhoudsvoorzieningen |
| 76 | Vaste opslagvoorzieningen |
| 79 | Vaste inrichtingen |
| **8-** | **Losse inventaris** |
| 80 | Losse inrichting |
| 81 | Losse inventaris voor verkeersruimten |
| 82 | Losse inventaris voor gebruiksruimten |
| 83 | Losse keukeninventaris |
| 84 | Losse sanitaire inventaris |
| 85 | Losse schoonmaakinventaris |
| 86 | Losse opberginventaris |
| 89 | Losse inventaris |
| **9-** | **Terrein** |
| 90 | Terrein |
| 91 | Grondvoorzieningen |
| 92 | Opstallen |
| 93 | Omheiningen |
| 94 | Terreinafwerkingen |
| 95 | Terreininstallaties, werktuigkundig |
| 96 | Terreininstallaties, elektrotechnisch |
| 97 | Terreininrichting standaard |
| 98 | Terreininrichting bijzonder |
| 99 | Terrein algemeen |

## Groep 0: een eigen afspraak {#groep-0}

De bron gebruikt groep 0 voor onderdelen van de tekening zelf, zoals het kader en de noordpijl. Dat is handig voor lagen, maar het is een **eigen bureau-afspraak en geen NL-SfB**. In de officiële tabel staat `0-` voor het project als geheel, met onder meer de indirecte projectvoorzieningen.

| Code | Omschrijving |
|---|---|
| 01 | Algemeen |
| 02 | Kader |
| 03 | Viewports |
| 04 | Onderhoek |
| 05 | Noordpijl |
| 06 | Schaalbalk |
| 07 | Stramien |
| 08 | Hulplijnen |
| 09 | Renvooi |

## Verder lezen {#verder-lezen}

- [Tekeningstandaard: lagen en classificatie](/wiki/tekeningstandaard/#classificatie)
- [Constructietekeningen: namen en afspraken](/wiki/constructietekeningen/)
- [INB-template](/wiki/inb-template/)
