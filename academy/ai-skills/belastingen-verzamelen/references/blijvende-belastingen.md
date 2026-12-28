# Blijvende belastingen

Bron: https://open-aec.com/wiki/blijvende-belastingen/ (bijgewerkt 2026-12-21)

## Wat zijn blijvende belastingen?

Een **blijvende belasting** is er altijd en verandert nauwelijks. In de Eurocode heet hij *permanente belasting*, met het symbool **G**. Het belangrijkste deel is het **eigen gewicht**: het gewicht van alles wat vast in het gebouw zit.

- de dragende constructie: vloeren, balken, kolommen, wanden, fundering;
- de afwerking: dekvloer, tegels, dakbedekking, isolatie, plafonds;
- vaste niet-dragende delen: gevels, zware binnenwanden van steen, balustrades;
- vaste installaties: leidingen, kanalen en apparaten, zonder hun inhoud;
- ballast op een dak, zoals grind of tegels, en grond op een dak (NEN-EN 1991-1-1, 2.1).

Lichte binnenwanden die je later kunt verplaatsen, horen hier **niet** bij. Die reken je als toeslag op de gebruiksbelasting. Zie [lichte scheidingswanden](https://open-aec.com/wiki/veranderlijke-belastingen/#scheidingswanden).

## Waarom het ertoe doet

Bij steenachtige gebouwen is het eigen gewicht vaak het grootste deel van de belasting. Een kanaalplaatvloer met dekvloer weegt al snel 4,5 kN/m², terwijl de gebruiksbelasting van een woning 1,75 kN/m² is. Een fout in het eigen gewicht werkt dus hard door, tot in de fundering.

Bij lichte gebouwen van hout of staal is het juist andersom. Daar is het eigen gewicht klein en houdt het de constructie op zijn plek tegen wind die het dak omhoog zuigt. Wie het gewicht daar **te hoog** schat, rekent onveilig. Je moet het eigen gewicht dus niet ruim schatten, maar **goed**.

Daarom leg je bij het begin van de berekening de **opbouwen** vast: wat zit er in het dak, de vloeren en de wanden, laag voor laag. Op hoofdniveau, voor de onderdelen die in het gebouw vaak terugkomen. Alle berekeningen daarna gebruiken die opbouwen.

## De methode: dikte maal volumiek gewicht

Elke laag in een opbouw is een plaat met een dikte. Het gewicht per vierkante meter is:

gewicht [kN/m²] = dikte [m] × volumiek gewicht [kN/m³]

Tel je alle lagen op, dan heb je het gewicht van de opbouw in kN/m². Twee dingen om op te letten:

- **Reken de dikte in meters.** 70 mm dekvloer is 0,07 m. Wie 70 invult, heeft een vloer van 1400 kN/m².
- **Balken en stijlen zijn geen volle laag.** Een balklaag bestaat uit balken met lucht ertussen. Reken het hout per m² uit: breedte × hoogte gedeeld door de hart-op-hartafstand, maal het volumiek gewicht.

balklaag [kN/m²] = b × h / hoh × volumiek gewicht 71x221 hoh 610 in C24: 0,071 × 0,221 / 0,61 × 4,2 = 0,11 kN/m²

Voor lagen die je niet in dikte opgeeft, zoals dakpannen of een geprefabriceerde vloer, neem je het gewicht per m² rechtstreeks uit de gegevens van de fabrikant.

#### Gevoel voor de getallen

1 kN is ongeveer het gewicht van 100 kg. Een volumiek gewicht van 20 kN/m³ betekent dus ongeveer 2000 kg per kubieke meter. Water weegt 1000 kg per m³, ongeveer 10 kN/m³. Beton is zo'n tweeënhalf keer zwaarder dan water, hout ongeveer de helft van water. Kom je op een getal dat daar niet bij past, reken het dan na.

## Veelgebruikte volumieke gewichten

Bijlage A van NEN-EN 1991-1-1 geeft tabellen met **nominale** volumieke gewichten van bouwmaterialen. Die bijlage is informatief: je mag haar gebruiken, maar gegevens van de fabrikant of metingen gaan voor. Voor metselstenen en kalkzandsteen geeft de bijlage zelf geen getal; ze verwijst naar de productnormen. Daar gebruik je dus gegevens van de fabrikant of gangbare waarden.

| Materiaal | kN/m³ | Toelichting |
| --- | --- | --- |
| Beton, ongewapend | 24 | Bijlage A: normaal beton. |
| Gewapend beton | 25 | Bijlage A: 1 kN/m³ erbij voor een gewone hoeveelheid wapening. |
| Zandcement (dekvloer, mortel) | 20 | Bijlage A geeft voor cementmortel 19 tot 23. In de praktijk vaak 20 voor een dekvloer. |
| Metselwerk van baksteen | 19–20 | Geen waarde in bijlage A. Hangt af van steen en voeg; 20 is gangbaar en ruim. |
| Kalkzandsteen | 18–20 | Geen waarde in bijlage A. Kalkzandsteen bestaat in verschillende dichtheidsklassen; kijk op het productblad. |
| Naaldhout C24 | 4,2 | Bijlage A. Veel constructeurs rekenen met 5,0 om vocht en verbindingsmiddelen mee te nemen. |
| Multiplex van naaldhout | 5,0 | Bijlage A. |
| OSB | 7,0 | Bijlage A. |
| Gipsplaat | ca. 9 | Niet in bijlage A. Gipskarton is lichter, gipsvezelplaat zwaarder; kijk op het productblad. |
| Staal | 77–78,5 | Bijlage A. Bij profielen gebruik je het gewicht per meter uit de profieltabel. |
| Glas | 25 | Bijlage A. |

Isolatiematerialen zijn licht. Mineraal wol en EPS wegen per m² zo weinig dat een kleine vaste waarde, bijvoorbeeld 0,05 kN/m², ruim volstaat. Zware isolatie zoals cellulair glas of steenwol met een hoge dichtheid reken je uit met het productblad.

## Waar de waarden vandaan komen

1. **De tekeningen.** De norm zegt dat je rekent met de nominale afmetingen van de tekening (NEN-EN 1991-1-1, 5.2.1). Haal de opbouwen uit de bouwkundige tekeningen en details van de architect: welke dakbedekking, hoe dik de dekvloer, welk plafond.
2. **Gegevens van de fabrikant.** Voor geprefabriceerde producten zoals kanaalplaten, dakelementen, gevelpanelen en plafonds mag je de gegevens van de fabrikant gebruiken (5.2.2). Een kanaalplaatvloer van 200 mm weegt volgens het productblad van een fabrikant bijvoorbeeld zo'n 3,1 kN/m², inclusief het vullen van de voegen.
3. **Bijlage A van de norm**, voor gewone materialen zoals beton, hout en staal.
4. **Gangbare waarden** uit eerdere projecten van je bureau. Prima als startpunt, maar controleer ze bij elk project. Een sjabloon dat altijd 0,15 kN/m² voor dakbedekking en isolatie neemt, klopt niet bij een groendak of een dak met grind.

### Plafonds en installaties

Een gipsplafond of verlaagd plafond hoort bij de opbouw. Bij woningen zijn de installaties meestal licht: een paar leidingen en een afzuigkanaal. Veel constructeurs nemen daar geen aparte post voor of een kleine toeslag. In kantoren, scholen en zorggebouwen hangen zware luchtkanalen, kabelgoten en soms apparaten aan de vloer. Vraag de installateur dan om een opgave en leg die vast als blijvende belasting. Zware apparaten op een dak, zoals een warmtepomp of luchtbehandelingskast, reken je apart, op hun plek.

## Uitgewerkte opbouwen

Hieronder een aantal gangbare opbouwen in de woningbouw. De getallen zijn voorbeelden. Voor je eigen project neem je de lagen van de tekening en de gewichten van de producten die echt worden toegepast.

### Plat dak met houten balklaag

| Laag | d [m] | γ [kN/m³] | g_k [kN/m²] |
| --- | --- | --- | --- |
| Dakbedekking (bitumen) en isolatie |  |  | 0,15 |
| Dakbeschot multiplex | 0,018 | 5,0 | 0,09 |
| Balklaag 71x221 hoh 610, C24 |  | 4,2 | 0,11 |
| Gipsplafond | 0,0125 | 9,0 | 0,11 |
| Totaal |  |  | 0,46 |

Komt er grind op het dak, dan tel je dat erbij: 50 mm grind weegt al snel 0,8 tot 0,9 kN/m², bijna twee keer het hele dak. Een groendak hangt af van het systeem en of het water vasthoudt; vraag het gewicht in verzadigde toestand op.

### Kanaalplaatvloer 200 mm met dekvloer

| Laag | d [m] | γ [kN/m³] | g_k [kN/m²] |
| --- | --- | --- | --- |
| Zandcement dekvloer | 0,070 | 20 | 1,40 |
| Kanaalplaat 200 mm, inclusief voegvulling (productblad) |  |  | 3,08 |
| Plafond: spuitwerk |  |  | – |
| Totaal |  |  | 4,48 |

De dekvloer is bijna een derde van het totaal. Een dekvloer die 20 mm dikker wordt om leidingen weg te werken, geeft 0,4 kN/m² extra. Vraag naar de dikte, want die verandert nogal eens tijdens het ontwerp.

### Houten verdiepingsvloer

| Laag | d [m] | γ [kN/m³] | g_k [kN/m²] |
| --- | --- | --- | --- |
| Droge dekvloer van gipsvezelplaten (productblad) |  |  | 0,30 |
| Vloerbeschot multiplex | 0,018 | 5,0 | 0,09 |
| Balklaag 71x196 hoh 610, C24 |  | 4,2 | 0,10 |
| Gipsplafond | 0,0125 | 9,0 | 0,11 |
| Totaal |  |  | 0,60 |

### Spouwmuur met kalkzandsteen binnenblad

| Laag | d [m] | γ [kN/m³] | g_k [kN/m²] |
| --- | --- | --- | --- |
| Buitenblad metselwerk | 0,100 | 20 | 2,00 |
| Isolatie en spouwankers |  |  | 0,05 |
| Binnenblad kalkzandsteen | 0,100 | 18 | 1,80 |
| Totaal per m² wand |  |  | 3,85 |

Let op: het buitenblad draagt vaak niet mee in de verticale afdracht. Het staat op een eigen strook van de fundering of hangt aan een geveldrager. Splits de opbouw dan in een binnen- en buitenblad, zodat je elk blad naar zijn eigen oplegging kunt brengen.

### Houtskeletbouw buitenwand

| Laag | d [m] | γ [kN/m³] | g_k [kN/m²] |
| --- | --- | --- | --- |
| Houten gevelbekleding en regels | 0,025 | 5,0 | 0,13 |
| Stijlen 184 mm, ongeveer 9% hout in het vlak | 0,184 | 5,0 × 0,09 | 0,08 |
| Isolatie |  |  | 0,05 |
| OSB | 0,012 | 7,0 | 0,08 |
| Gipsplaat | 0,0125 | 9,0 | 0,11 |
| Totaal per m² wand |  |  | 0,45 |

Een houtskeletwand is bijna negen keer lichter dan een spouwmuur. Dat is goed voor de fundering, maar het betekent ook dat het eigen gewicht weinig tegenwicht geeft tegen wind. Zie [stabiliteit van houtskeletbouw](https://open-aec.com/wiki/stabiliteit/#bouwsystemen).

## Hellende daken: per m² dakvlak of per m² plattegrond?

Bij een hellend dak geef je het gewicht van de lagen op per m² **dakvlak**, want zo liggen ze: schuin. Sneeuw en de gebruiksbelasting geef je juist op per m² **horizontale projectie**, de plattegrond. Wil je ze bij elkaar optellen of op een gording zetten, reken dan om:

g per m² plattegrond = g per m² dakvlak / cos α

### Pannendak op geïsoleerde dakplaten

| Laag, per m² dakvlak | g_k [kN/m²] |
| --- | --- |
| Dakpannen (productblad; beton- en keramische pannen liggen meestal rond 0,40 tot 0,55) | 0,48 |
| Panlatten en tengels | 0,04 |
| Geïsoleerde dakplaten (productblad) | 0,10 |
| Totaal per m² dakvlak | 0,62 |
| Per m² plattegrond bij 45°: 0,62 / 0,71 | 0,88 |

De gordingen die de dakplaten dragen, reken je apart als lijnlast uit de profieltabel of de afmetingen van het hout, of je smeert ze uit over het dakvlak. Schrijf op wat je doet, zodat je ze niet twee keer of helemaal niet meeneemt.

## Van wand naar lijnlast

Een wand weegt per m², maar op een balk of fundering werkt hij als **lijnlast** in kN/m. Vermenigvuldig het gewicht per m² met de hoogte van de wand. Zitten er ramen en deuren in, dan mag je daar rekening mee houden met een **vullingsfactor**: het deel van de wand dat dicht is. Kozijnen en glas wegen veel minder dan steen, maar niet niets.

Wees voorzichtig met de vullingsfactor bij een ligger onder een gevel. Het gewicht van de wand naast een raam komt via de penanten op de ligger, niet gelijkmatig. En is de wand boven de ligger hoger dan de ligger lang is, dan spreidt het metselwerk de last via boogwerking. Dat mag je soms benutten, maar alleen als je het onderbouwt.

## Onzekere opbouwen in bestaande gebouwen

Bij een verbouwing weet je vaak niet precies wat er in een vloer of dak zit. Archieftekeningen tonen wat er bedacht was, niet altijd wat er gebouwd is. En in de loop van de jaren komt er van alles bij.

- **Ga kijken.** Til een vloerluik op, kijk op zolder, maak een klein gat in een plafond of laat een proefopening maken. Meet dikten en hart-op-hartafstanden.
- **Let op wat erbij is gekomen**: een nieuwe dakbedekking over de oude heen, tegels in een dekvloer, een extra dekvloer voor vloerverwarming, een plafond onder een oud plafond. In oude woningen ligt soms zand of puin tussen de balken als geluidsisolatie.
- **Schat aan de veilige kant**, en dan bedoel je de kant waar het gewicht ongunstig is. Draagt het gewicht juist bij aan de veiligheid, zoals tegen opwaartse wind of kantelen, schat dan laag.
- **Schrijf de onzekerheid op.** Noem wat je gezien hebt en wat je hebt aangenomen, en vraag de aannemer om dat bij het slopen te controleren.

De beoordeling van bestaande constructies gebeurt met NEN 8700. Zie ook [bestaande bouw](https://open-aec.com/wiki/bestaande-bouw/) en [historische normen](https://open-aec.com/wiki/historische-normen/).

## Uitgewerkt voorbeeld: de aanbouw

Het voorbeeldproject uit de cursus: een aanbouw van één bouwlaag aan een tussenwoning uit 1994. Het platte dak heeft houten balken `71x221 hoh 610` in C24. De bestaande achtergevel is een spouwmuur met een buitenblad van metselwerk en een binnenblad van kalkzandsteen. Daarin komt een verbrede opening met een stalen ligger.

Je legt op hoofdniveau twee opbouwen vast:

1. **Dak aanbouw**: de tabel bij plat dak met houten balklaag geeft 0,46 kN/m².
2. **Achtergevel bestaand**: de spouwmuur geeft 3,85 kN/m² wand.

#### Vergelijk met het voorbeeldrapport

Het voorbeeldrapport van de cursus rekent voor het dak met 0,45 kN/m². Hier kom je op 0,46. Het verschil zit in de aannames voor het beschot en het hout. Reken je de balken met 5,0 kN/m³ en het multiplex met 6,0 kN/m³, dan kom je op 0,50. Alle drie zijn verdedigbaar. Waar het om gaat: je schrijft per laag op wat je aanneemt, zodat de toetser het kan nalopen. En bij twijfel rond je naar boven af, behalve als het gewicht gunstig werkt.

Wat doe je met deze getallen?

- **Per dakbalk**: 0,46 × 0,61 = 0,28 kN/m. Zie het vervolg op [veranderlijke belastingen](https://open-aec.com/wiki/veranderlijke-belastingen/#voorbeeld).
- **Op de stalen ligger**: het dak geeft de halve overspanning van de balken als belastingbreedte, 1,5 m: 0,46 × 1,5 = 0,7 kN/m. De gevel boven de opening, 2,8 m hoog en voor 80% dicht: 3,85 × 2,8 × 0,8 = 8,6 kN/m. Plus het eigen gewicht van het profiel uit de profieltabel, voor een HEA 220 ongeveer 0,5 kN/m.
- **Let op, verschil met het voorbeeldrapport**: daar draagt de HEA 220 alleen het metselwerk van het buitenblad boven de opening (0,10 m × 20 kN/m³ = 2,0 kN/m², 2,6 m hoog: 5,2 kN/m); het binnenblad krijgt een eigen latei. Draagt één ligger de hele spouwmuur, zoals hierboven, dan reken je met 3,85 kN/m² en wordt de last op de ligger 8,6 kN/m. Leg in het rapport altijd vast welke bladen de ligger draagt.

Het dak is in dit voorbeeld klein tegenover de gevel. Een fout in de dakopbouw maakt voor de ligger weinig uit. Een fout in de gevel wel: neem je het binnenblad 120 mm in plaats van 100 mm, dan wordt de last op de ligger ongeveer 0,8 kN/m groter. Meet het dus na in het bestaande gebouw.

## Wat schrijf je in het rapport?

In hoofdstuk 5 van het rapport staat per opbouw een kleine tabel: laag, dikte, volumiek gewicht en gewicht per m², met een optelling. Geef elke opbouw een duidelijke naam, zodat de berekeningen er kort naar kunnen verwijzen: "dak aanbouw, zie 5.6".

#### Voorbeeldtekst

5.6 Blijvende belastingen De eigen gewichten zijn bepaald met de nominale afmetingen van de tekeningen en de volumieke gewichten van NEN-EN 1991-1-1, bijlage A, tenzij hieronder een productblad wordt genoemd. De opbouw van de bestaande achtergevel is ter plaatse gecontroleerd. Lichte scheidingswanden zijn opgenomen in de veranderlijke belasting (5.4).

| Dak aanbouw | d [m] | γ [kN/m³] | g_k [kN/m²] | Bron |
| --- | --- | --- | --- | --- |
| Dakbedekking en isolatie |  |  | 0,15 | Aanname, bestek |
| Dakbeschot multiplex | 0,018 | 5,0 | 0,09 | Bijlage A |
| Balklaag 71x221 hoh 610 |  | 4,2 | 0,11 | Bijlage A, C24 |
| Gipsplafond | 0,0125 | 9,0 | 0,11 | Productblad |
| Totaal |  |  | 0,46 |  |

De kolom met de bron is niet verplicht, maar wel handig. Een toetser ziet in één oogopslag welke getallen uit de norm komen en welke een aanname zijn.

## Veelgemaakte fouten

- **Millimeters en meters door elkaar.** Controleer elk getal op orde van grootte: een woonvloer van 50 kN/m² bestaat niet.
- **Een balklaag als volle laag hout rekenen**, of de hart-op-hartafstand vergeten.
- **Gewicht per m² dakvlak gebruiken als gewicht per m² plattegrond** bij een hellend dak.
- **Een oude sjabloonwaarde overnemen** zonder te kijken naar de echte opbouw: grind, een groendak, een dikkere dekvloer, zonnepanelen met ballast.
- **Lagen dubbel tellen**, bijvoorbeeld een kanaalplaat met de voegvulling apart erbij terwijl die al in het productblad zit, of gordingen in de opbouw én als aparte last.
- **Het eigen gewicht ruim schatten waar het gunstig werkt**, zoals bij opwaartse wind op een licht dak. Daar is te zwaar onveilig.
- **Lichte scheidingswanden als blijvende belasting rekenen**, of zware stenen binnenwanden juist als toeslag.
- **Het buitenblad naar de verkeerde oplegging brengen.** Weet waar elk blad van een spouwmuur op staat.
- **Bij bestaande bouw de archieftekening blind volgen.** Ga kijken.

## Bronnen en verder lezen

- NEN-EN 1991-1-1, Eurocode 1, belastingen op constructies, deel 1-1: volumieke gewichten, eigen gewicht en opgelegde belastingen voor gebouwen. Hoofdstuk 2 (indeling), hoofdstuk 5 (eigen gewicht) en bijlage A (volumieke gewichten van bouwmaterialen), met de Nederlandse nationale bijlage.
- NEN-EN 1990, Eurocode 0, met de nationale bijlage: de factoren voor gunstige en ongunstige blijvende belasting in de combinaties.
- NEN 8700: beoordeling van de constructieve veiligheid van een bestaand bouwwerk.
- Productbladen van de fabrikanten van vloeren, dakelementen, dakpannen, plafonds en dekvloeren.
- [Veranderlijke belastingen](https://open-aec.com/wiki/veranderlijke-belastingen/) en [verticale belastingafdracht](https://open-aec.com/wiki/verticale-belastingafdracht/).
- [Cursus Een constructief rekenrapport maken](https://open-aec.com/academy/rekenrapport/), les 6 en 7.

Deze pagina legt uit; hij vervangt de norm en de productgegevens niet. Controleer de waarden voor je eigen project.
