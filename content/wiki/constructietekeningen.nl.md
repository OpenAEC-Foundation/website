---
title: "Constructietekeningen: namen en afspraken"
description: Zo schrijf je profielen, vloeren en wanden op een constructietekening, zo teken je plattegronden, details en het palenplan, en zo nummer je tekeningen.
subject: tekenen/tekeningstandaard
authors: [lara-nazari, maarten-vroegindeweij]
updated: 2026-12-22
sources:
  - Constructietekeningen | https://bouw.wiki/wiki/Constructietekeningen | 2627
  - Tekeningcodering | https://bouw.wiki/wiki/Tekeningcodering | 669
merged_from:
  - tekeningcodering#tekeningnummers
---

Een constructietekening laat zien wat draagt en wat belast. Dit artikel is naslag: de afspraken over namen, labels, lijnen en nummers op een rij. De afspraken komen uit de praktijk van een constructiebureau. Het zijn geen normen. Wat wel uit een norm komt, zoals teksthoogte en lijndikte, staat in de [Tekeningstandaard](/wiki/tekeningstandaard/).

Wil je het stap voor stap leren, volg dan de cursus [Constructietekeningen](/academy/constructietekeningen/). Wat er per tekening op moet staan, vind je in de [Checklists per tekening](/wiki/checklists-per-tekening/).

## Tekst en status {#tekst}

| Tekening | Tekstgrootte |
|---|---|
| Schaal 1:100 | 1,8 mm |
| Schaal 1:50 en 1:20 | 2,5 mm |

Op een uitvoeringstekening zet je alles wat nog niet definitief is op HOLD. Zo bouwt of bestelt niemand op een voorlopig gegeven.

## Wat staat er op een constructietekening {#wat-staat-erop}

Je tekent alleen de onderdelen die dragen of belasten. Uitzonderingen kunnen altijd.

- **Wel:** palen, fundering, wapening, de constructievloer, en isolatie als die deel is van een systeemvloer.
- **Niet:** afwerkvloeren, isolatie, lichte scheidingswanden en trappen.

Op een constructieplattegrond kijk je door de vloer heen naar wat eronder zit. Het snijvlak ligt ongeveer 50 mm boven de vloer.

## Namen van onderdelen {#namen}

Schrijf elk onderdeel steeds op dezelfde manier. Dan is de tekening rustig en kun je erin zoeken.

Bij staal schrijf je de profielnaam in hoofdletters en zonder spatie voor de maat: `HEA100`. Fout zijn `HEA 100`, `HE100A`, `hea100` en `hea 100`.

| Onderdeel | Zo schrijf je het |
|---|---|
| Staal | `HEA100`, `IPE100`, `UNP100`, `UPE80`, `K100/5`, `K120/80/5`, `B219/5`, `S50x5`, `Ø25` |
| Zeeg | achter het profiel: `IPE500 (zeeg 25 mm)` |
| Betonkolom, rechthoekig | `BK 400x400` |
| Betonkolom, rond | `BK Ø400` |
| Betonbalk, in het werk gestort | `BB 400x600` |
| Funderingsbalk | `400x600` |
| Betonbalk of funderingsbalk, prefab | `PB 400x600` |
| Houten kolom | `HK 200x200` |
| Houten balk | `HB 71x196` |
| Gelamineerde balk | `GL 125x400` |
| Houten balklaag | `HB 71x271 hoh 610`, `SLS 38x235 hoh 610` |
| Breedplaatvloer | `BPV 240` |
| Kanaalplaatvloer | `KPV 200` |
| Kanaalplaatvloer met druklaag | `KPV 200 + druklaag 50` |
| Geïsoleerde kanaalplaatvloer | `Geïs KPV 200 Rc 3.5` |
| Ribcassettevloer | voluit: `Ribcassettevloer` |
| PS-combinatievloer | voluit: `PS-combinatievloer` |
| In het werk gestorte betonvloer | `TPG 200` |
| Kalkzandsteen | `KZST 100` |
| Metselwerk | `MW 100` |
| Betonwand | `BW 200` |
| Prefab betonwand | `PBW 200` |
| HSB-wand | `HSB-WAND 1`, `HSB-WAND 2` |
| Opstort | `Opstort 200x200` |
| Poer | `Poer 200x200` |
| Verticaal windverband in de plattegrond | `WVB S70/7` |
| Plaatmateriaal | materiaal, dan `D`, de dikte en `mm`: `Multiplex D 18 mm`, `Gipsvezelplaat D 18 mm` |

Let op deze drie:

- Een kanaalplaatvloer met druklaag is niet `Kanaalplaatvloer 260` en ook niet `Kanaalplaat 200, 50 mm druklaag`.
- Een balklaag schrijf je niet als `71X171` of `71 X 171`, en hart op hart niet als `h.o.h.`
- Plaatmateriaal is niet `multiplex 18 mm`, `mplex 18mm` of `multiplex D 18mm`.

Zeeg is de bolling die een ligger vooraf meekrijgt, zodat hij onder belasting recht komt te liggen. In de cursus staat [wat zeeg is](/academy/constructietekeningen/#les-2).

## Constructieplattegronden {#plattegronden}

| Onderdeel | Regel |
|---|---|
| Funderingsbalken | Label boven of links van de balk |
| Kolommen | Label rechtsboven, tenzij daar geen ruimte is |
| Niet-dragend metselwerk | Niet zichtbaar op de plattegrond |
| Liggers onder een systeemvloer, zoals een ribcassettevloer of een kanaalplaatvloer | Niet gestippeld |
| Liggers onder een in het werk gestorte vloer of een breedplaatvloer | Betonliggers gestippeld, stalen liggers niet |
| Stalen liggers op 1:100 en 1:50 | Hartlijn |
| Stalen liggers op 1:20 | Het lijf als stippellijn |
| Arcering van de bestaande situatie | De randen van de arcering zijn onzichtbare lijnen |
| Verticaal windverband | Stippellijn van 0,35 mm met tekst, bijvoorbeeld `WVB S70/7` |

Een kolomlabel heeft een schuine aanwijslijn met een horizontale lijn. Het profiel boven die lijn staat boven de vloer. Het profiel eronder staat onder de vloer.

![Kolom boven de vloer: HEA200 staat boven de lijn van het label.](Kolombovenvloer.png.png)

![Kolom onder de vloer: HEA300 staat onder de lijn van het label.](Kolomondervloer.png)

![Boven de vloer een HEA200 en onder de vloer een HEA300: beide namen in één label.](Kolomonderbovenvloer.png)

![Systeemvloeren: een kanaalplaatvloer (KPV 200) en een ribcassettevloer, elk met de bovenkant (bk. -70) en een pijl voor de overspanningsrichting. De twee bolletjes geven de dikte en de bovenkant van de vloer.](Systeemvloeren.png)

![Stalen ligger op 1:100 en 1:50: de hartlijn, met het profiel en de bovenkant (HEA300 bk. -250).](Ligger_hartlijn.png)

![Stalen ligger op 1:20: links de doorsnede van het profiel, rechts de ligger met het lijf als stippellijn.](Hartlijnstalenligger.png)

![Bestaande situatie op een constructieplattegrond: gearceerd, zonder zichtbare rand om de arcering.](Constructieplattegrond-1.png)

## Constructiedetails {#details}

- **Schaal:** 1:20. Staaldetails zo nodig op 1:10.
- **Afbreeklijn:** op 700 mm uit het hart van het detail.
- **Peilmaten:** als tekst of label, niet als bouwlaag uit het model.
- **Niet-dragend metselwerk:** grijs (halftoon), en alleen in doorsnede zichtbaar, als gevuld vlak.
- **Labels:** liever een label dan losse tekst. Het label staat naast de wand, de vloer of het dak, niet erin.
- **Aanwijslijn:** alleen als het nodig is.

![Voorbeeld van een constructiedetail: funderingsbalk op een paal, met de maten boven en onder en de peilmaten rechts.](Detail2.png)

![Zo niet: het label "Poriso stuc D 100" staat in de wand. Het label van de ribcassettevloer staat goed, naast de vloer.](Constructiedetail.png)

## Palenplan {#palenplan}

| Onderdeel | Regel |
|---|---|
| Paalnummers | Elke paal heeft een nummer. De reeks begint bij 1 en heeft geen gaten. Nummer van linksboven naar rechtsonder. |
| Nummers na de definitieve tekening | Zijn de uitvoeringstekeningen definitief, dan verander je de nummers niet meer. |
| Sonderingen en boringen | Alle sonderingen en boringen die zijn uitgevoerd staan op het palenplan. |
| Puntniveau | In meters ten opzichte van NAP, of ten opzichte van een referentiepunt (REF) |
| Grens tussen puntniveaus | Een eigen lijn, met de naam `16_puntniveau` |
| Afhakhoogte | Aangeven bij prefab palen en bij houten palen met een betonopzetter |
| Peil ten opzichte van NAP | Aangeven op het palenplan |
| Maatvoering | Worden de palen met de hand uitgezet, maatvoer ze dan volledig vanaf één nulpunt. |

![Een paal met zijn nummer: het paalsymbool op de funderingsbalk, met het nummer 12 ernaast.](Paalnummer.png)

Een sondering krijgt een driehoek met haar nummer. Aan de driehoek zie je of de sondering is uitgevoerd.

![Symbool voor een middelzware of lichte sondering met plaatselijke kleefmeting die is uitgevoerd: een half gevulde driehoek, hier bij sondering DKM003.](SonderingKleefMeting.png)

![Symbool voor een sondering met plaatselijke kleefmeting die niet is uitgevoerd: een open driehoek, hier bij sondering DKM005.](SonderingNietUitgevoerd.png)

In een BIM-model gelden voor palen drie afspraken:

- Plaats het paalobject op peil 0 of op de begane grond.
- Plaats een paal op een werkvlak, nooit op een vlak van een ander onderdeel.
- Spiegel en draai palen niet. Dan klopt het paalsymbool niet meer.

Wat een sondering is, lees je in [Sonderingen en grondonderzoek](/wiki/sonderingen-en-grondonderzoek/). De checklist voor het palenplan staat bij de [Checklists per tekening](/wiki/checklists-per-tekening/#palenplan).

## Renvooi {#renvooi}

- Nummer de regels in het constructierenvooi van laag naar hoog.
- Hernummer niet. Een nummer dat er staat, blijft staan.

## Wapeningstekeningen {#wapening}

Op een wapeningstekening laat een driehoekje bij de staaf zien in welke laag de staaf ligt. In het voorbeeld hieronder zijn vier gevallen omcirkeld:

- **A:** tweede laag van onder, of achter;
- **B:** tweede laag van boven, of voor;
- **C:** eerste laag van boven, of voor;
- **D:** eerste laag van onder, of achter.

![Wapeningstekening in bovenaanzicht (landhoofd, schaal 1:20), met omcirkeld de symbolen A tot en met D voor de laag waarin een staaf ligt.](Wapening.png)

![De bijbehorende doorsnede C-C: de wapening in de wanden en de bodem, met per staaf de diameter en de afstand.](Wapeningdoorsnede.png)

De checklist voor wapeningstekeningen staat bij de [Checklists per tekening](/wiki/checklists-per-tekening/#betonwapening).

## Namen van aanzichten en details in het model {#views}

| Wat | Regel | Voorbeeld |
|---|---|---|
| Constructieplattegronden | Elk woord begint met een hoofdletter | Constructie Kelder, Constructie Begane Grond, Constructie 1e Verdieping, Constructie Dak, Palenplan |
| Bestaand en nieuw | Achter de naam | Constructie Begane Grond Bestaand, Constructie Begane Grond Nieuw |
| Constructiedetails | De verdieping, dan een volgnummer. Algemene details beginnen met X. | -101, 001, 002, 101, 102, 201, 202, X01 |
| Bouwkundige details | V (verticaal) of H (horizontaal), dan een volgnummer dat niet bij een verdieping hoort | V01, V02, H01, H02 |

De objecten in het model volgen de Nederlandse naamgevingsafspraken voor je BIM-modelleerprogramma.

## Tekeningnummers {#tekeningnummers}

Een tekeningnummer begint met een afkorting voor de soort tekening. Daarna komt een streepje en een nummer, zoals `PP-21` voor een palenplan. De lijst hieronder is de nummering van één bureau. Het is een voorbeeld en geen norm. Kies binnen een project één systeem en houd je eraan. Waar het tekeningnummer in het stempel staat, lees je in de [algemene regels van de Tekeningstandaard](/wiki/tekeningstandaard/#algemeen).

### Constructie

| Tekening | Afkorting | Voorbeeld | Naam van de tekening |
|---|---|---|---|
| Palenplan | PP | PP-21 | Palenplan |
| Fundering | FN | FN-21 | Constructie Fundering |
| Fundering, wapening | FNW | FNW-21 | Constructie Fundering (wapening) |
| Constructieplattegrond | CP | CP-21 | Constructie Begane Grond |
| Constructieplattegrond, wapening | CPW | CPW-21 | Constructie Begane Grond (wapening) |
| Constructie wanden | CW | CW-21 | |
| Constructie wanden, wapening | CWW | CWW-21 | |
| Constructiedetails | CDT | CDT-21 | Constructiedetails |
| Wapeningsdetails | CDW | CDW-21 | Constructiedetails (wapening) |
| Constructiedoorsneden en -aanzichten | CDS | CDS-21 | Aanzichten Staal |
| Werktekening staal | CS | CS-21 | Werkplaatstekening Staal |
| Sonderingstekening | ST | ST-21 | Sonderingstekening |
| Algemeen | CO | CO-21 | |
| Constructieberekening | CB | CB-21 | Constructierapport |

### Algemeen

| Tekening of document | Afkorting | Voorbeeld |
|---|---|---|
| Situatietekening of terreintekening | SI | SI-21 |
| Tekeningverzendlijst | ATZ | ATZ-21 |
| Hoeveelhedenstaat | AHS | AHS-21 |
| Afwerkstaat | AAS | AAS-21 |
| Berekeningen voor de toets aan het Bbl (in de bron: Bouwbesluitberekeningen) | ABB | ABB-21 |
| Overige rapporten | AR | AR-21 |
| Bestek of technische omschrijving | AW | AW-21 |
| Stikstofdepositieberekening | SD | SD-21 |

### Bouwkundig

| Tekening | Afkorting | Voorbeeld | Naam van de tekening |
|---|---|---|---|
| Ontwerpboekje | OB | OB-21 | |
| Verzameling van verschillende bouwkundige tekeningen | BO | BO-21 | Bouwkundig Overzicht Plattegronden Bestaand/Nieuw |
| Bouwkundige plattegronden | BP | BP-21 | Plattegrond 1e Verdieping |
| Bouwkundige gevels en gevelfragmenten | BG | BG-21 | Gevelaanzichten Bestaand/Nieuw |
| Bouwkundige doorsnede | BDS | BDS-21 | |
| Plafondtekening | BPL | BPL-21 | |
| Bouwkundige details | BDT | BDT-21 | Bouwkundige Details |
| Kozijnstaat | BK | BK-21 | |
| Splitsingstekening | BSP | BSP-21 | |
| Sloop, doorsnede | SDS | SDS-21 | |

### Houtskeletbouw

| Tekening | Afkorting | Voorbeeld | Naam van de tekening |
|---|---|---|---|
| HSB-stelregelplan | HSP | HSP-21 | Stelregelplan 1e Verdieping |
| HSB-elementtekeningen | de code van het element | WE-01, DE-01, VE-01, SP-01 | Wand 1, Dakelement 1, Vloerelement 1, Spant 1 |
| HSB-doorsneden | HDS | HDS-21 | |
| HSB-overzichtsplattegrond | HP | HP-21 | Overzicht Elementen 4e Verdieping |

Een HSB-element krijgt een eigen code, bijvoorbeeld `WE-001(bg)` voor een wandelement op de begane grond.

### Installaties

| Tekening | Afkorting | Voorbeeld |
|---|---|---|
| W-installaties | WP | WP-21 |
| E-installaties | EP | EP-21 |

## Verder lezen {#verder-lezen}

- [Tekeningstandaard](/wiki/tekeningstandaard/#discipline-constructie): welke constructietekeningen je in welke fase maakt.
- [Checklists per tekening](/wiki/checklists-per-tekening/): wat er op een palenplan, funderingsplan, vloerenplan of wapeningstekening hoort.
- [Tekeningen controleren](/wiki/tekeningen-controleren/): waar je op let bij staaltekeningen van een ander.
- [SFB-codering](/wiki/sfb-codering/): codes voor bouwdelen.
- Cursus [Constructietekeningen](/academy/constructietekeningen/), met een [uitgewerkt voorbeeld](/academy/constructietekeningen/voorbeeld/).
