---
title: INB-template
description: De INB-template is een open IFC-template voor de Nederlandse bouw, met bouwdelen en arceringen volgens NEN 47. Wat zit erin en hoe begin je?
subject: bim/bim
authors: [lara-nazari, maarten-vroegindeweij]
updated: 2026-12-22
sources:
  - INB-template | https://bouw.wiki/wiki/INB-template | 2689
---

INB staat voor **I**FC **N**ederlandse **B**ouw. De INB-template is een IFC-bestand waarmee je een Nederlands bouwproject begint, met een kleine bibliotheek van materialen, bouwdelen, arceringen en tekeningen. Je hoeft die dan niet zelf te maken.

De template is open source en nog in ontwikkeling. Zie hem als een goed begin en niet als een vastgestelde norm. Je vindt hem op [GitHub, OpenAEC-Foundation/inb-template](https://github.com/OpenAEC-Foundation/inb-template).

## Waarvoor is de template {#waarvoor}

IFC is de open standaard om bouwmodellen op te slaan en uit te wisselen. De meeste BIM-modelleerprogramma's bewaren een model in een eigen bestandsvorm en exporteren daarna naar IFC. Het kan ook andersom: je werkt rechtstreeks in het IFC-bestand.

Dat doe je met [Bonsai](https://bonsaibim.org/), vroeger BlenderBIM. Bonsai is een open source BIM-programma dat je als uitbreiding installeert in het open source 3D-programma Blender. Een leeg project in Bonsai heeft geen Nederlandse wandtypes, arceringen of titelblokken. Die levert de INB-template. Hij is bedoeld voor bouwkunde en voor constructie.

## Wat zit erin {#inhoud}

De meeste onderdelen zie je bij elkaar op de tekening `ALG_00_totaaloverzicht`. De aantallen zijn een indicatie: de template groeit.

- Meer dan 120 materialen, arceringen en vulvlakken (fill areas), gebaseerd op NEN 47.
- Meer dan 20 stijlen (`IfcStyles`) voor hoe materialen er in 3D uitzien.
- Meer dan 40 basistypes voor wanden (`IfcWallType`).
- Meer dan 30 basistypes voor vloeren (`IfcSlabType`).
- Meer dan 15 basistypes voor kolommen (`IfcColumnType`).
- Meer dan 15 basistypes voor balken (`IfcBeamType`).
- Meer dan 20 tekeningen (drawings) die al zijn ingesteld.
- Meer dan 40 lijntypes en tekstgroottes, die je kunt combineren tot nieuwe types.
- Twee voorbeeldbladen (sheets) met kaders om uit te kiezen.

In de repository staan ook IFC-bestanden met classificaties, waaronder NL-SfB. Wat die codes betekenen, lees je bij [NL-SfB-codering](/wiki/sfb-codering/).

![Kolomtypes en balktypes in de template.](IfcColum_and_Beam_Types.png)

![Vloertypes in de template.](IfcSlabTypes.png)

![Wandtypes in de template.](IfcWallTypes1.png)

### Arceringen {#arceringen}

Een arcering gebruik je op twee manieren: als materiaal van een element, of als los vulvlak op een tekening. Beide staan al in de template. Je kiest dus alleen de arcering die je nodig hebt. Wat elke arcering betekent, staat in de [Tekeningstandaard](/wiki/tekeningstandaard/#arceringen).

![Arceringen volgens NEN 47 in de template.](Arceringen_NEN47.png)

![Dezelfde arceringen met een achtergrondkleur.](Arceringen_kleur.png)

## Namen {#namen}

- Wat in Bonsai standaard Engels is, blijft Engels.
- Typisch Nederlandse onderdelen en materialen houden hun Nederlandse naam. Zo voorkom je vertalingen die niemand begrijpt.
- Materialen volgen de methode naam, kenmerk, toepassing (NAA.K.T.).

De template is in de eerste plaats voor de Nederlandse bouw. Alles naar het Engels vertalen is dus geen doel.

## Aan de slag {#aan-de-slag}

1. Installeer Blender en Bonsai. Volg de [handleiding van Bonsai](https://docs.bonsaibim.org/) en begin met de stabiele versie.
2. Controleer of de standaardinstellingen van Blender goed staan.
3. Download de template van [GitHub](https://github.com/OpenAEC-Foundation/inb-template). Neem het bestand `INB-Template` met het hoogste versienummer en open het in Bonsai.
4. Bekijk de tekening `ALG_00_totaaloverzicht`. Dan weet je wat er al is.
5. Weet je niet hoe je iets maakt? Kijk hoe het in de voorbeelden en de tekeningen van de template is gedaan.

### Een blad maken {#blad-maken}

1. Maak een sheet aan en kies het formaat.
2. Voeg de tekeningen (drawings) toe.
3. Open het blad één keer in [Inkscape](https://inkscape.org/), een open source programma voor SVG-bestanden. Zet daar de tekeningen op hun plaats en vul het kader in.

## Voorbeeld {#voorbeeld}


In de map `03_user example projects` van de repository staan meer voorbeelden, zoals een gebouwdeel van kruislaaghout, een staalconstructie en een houtskeletbouwelement.

## Hulp en meedoen {#hulp}

- Voor vragen over Bonsai: het [OSArch-forum](https://community.osarch.org/) en de [OSArch-chat](https://osarch.org/chat/).
- Voor beginners: de video's op het YouTube-kanaal [IfcArchitect](https://www.youtube.com/@IfcArchitect). Sommige tonen een oudere versie van het scherm, maar de principes zijn gelijk gebleven.
- Voor fouten en wensen in de template: een melding (issue) in de [repository](https://github.com/OpenAEC-Foundation/inb-template/issues). Iedereen kan een verbetering voorstellen.

## Verder lezen {#verder-lezen}

- [NL-SfB-codering](/wiki/sfb-codering/)
- [Tekeningstandaard](/wiki/tekeningstandaard/)
- [GIS](/wiki/gis/)
