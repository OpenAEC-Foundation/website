# Veranderlijke belastingen

Bron: https://open-aec.com/wiki/veranderlijke-belastingen/ (bijgewerkt 2026-12-21)

## Wat zijn veranderlijke belastingen?

Een belasting is **veranderlijk** als hij in de tijd komt en gaat, of groter en kleiner wordt. Het tegenovergestelde is een **blijvende** belasting: het eigen gewicht van vloeren, wanden en daken. Dat is er altijd en verandert nauwelijks.

Veranderlijke belastingen zijn er in soorten. Sneeuw, wind en regenwater hebben elk een eigen deel van de Eurocode en een eigen wikipagina. Deze pagina gaat over de **gebruiksbelasting**, in de norm *opgelegde belasting* genoemd. Dat is alles wat er door het gebruik van een ruimte op een vloer of dak komt:

- mensen die er lopen, zitten of samenkomen;
- meubels, apparaten, boeken en voorraad;
- lichte binnenwanden die je later kunt verplaatsen;
- op een dak: een monteur met gereedschap die het dak onderhoudt.

De norm hiervoor is **NEN-EN 1991-1-1**, met de **Nederlandse nationale bijlage**. De Eurocode laat bij veel getallen een keuze open. De nationale bijlage legt die keuze voor Nederland vast. Reken dus altijd met de waarden uit de nationale bijlage, niet met de aanbevolen waarden uit de Europese tekst. Via het Besluit bouwwerken leefomgeving (Bbl) zijn deze normen in Nederland verplicht.

## Waarom het ertoe doet

De gebruiksbelasting is bij vloeren vaak de grootste veranderlijke belasting. Kies je een te lage waarde, dan kan een vloer te veel doorbuigen, gaan trillen of in het ergste geval bezwijken. Kies je een te hoge waarde, dan wordt alles zwaarder en duurder dan nodig.

Bovendien hangt er veel aan vast. Uit de categorie volgen ook de **ψ-factoren** waarmee je de belasting combineert met andere belastingen, de doorbuiging op lange termijn berekent en de belasting bij brand bepaalt. Eén keuze in hoofdstuk 5 van je rapport werkt dus door in alle berekeningen daarna.

## Gebruikscategorieën

De norm deelt ruimten in naar hun gebruik. Elke categorie heeft een letter. Je kiest de categorie bij de **functie van de ruimte**, niet bij de functie van het hele gebouw. Een kantoorgebouw kan een archief hebben, een woongebouw een fietsenberging.

| Categorie | Gebruik | Voorbeelden |
| --- | --- | --- |
| **A** | Wonen en huiselijk gebruik | Woning, appartement, kamers in een hotel of zorggebouw |
| **B** | Kantoor | Kantoorruimte, spreekkamer |
| **C** | Bijeenkomst | Klaslokaal, restaurant, kerk, sporthal, theater. Onderverdeeld in C1 tot en met C5, van tafels en stoelen tot grote mensenmassa's. |
| **D** | Winkel | Winkel en warenhuis (D1 en D2) |
| **E** | Opslag en industrie | Magazijn, archief, bibliotheek, werkplaats |
| **F en G** | Verkeer en parkeren | Parkeergarage voor lichte voertuigen (F), zwaardere voertuigen (G) |
| **H** | Daken, niet toegankelijk | Daken waar je alleen komt voor onderhoud en herstel |
| **I** | Daken, toegankelijk | Dakterras of daktuin: je rekent met de categorie van het gebruik (A tot en met G) |
| **K** | Daken voor bijzonder gebruik | Landingsplaats voor een helikopter |

De waarden per categorie staan in de tabellen van hoofdstuk 6 van NEN-EN 1991-1-1 en de bijbehorende tabellen in de nationale bijlage. Ze lopen op van wonen, via kantoor, naar bijeenkomst, winkel en opslag. Een kantoorvloer krijgt bijvoorbeeld q_k = 2,5 kN/m², tegen 1,75 kN/m² voor een woonvloer. Zoek de waarde voor je eigen project altijd op in de nationale bijlage.

#### Twijfel tussen twee categorieën?

Wordt een ruimte op meer manieren gebruikt, dan reken je met de categorie die de grootste belasting geeft. Zo wil de norm het ook. Een kantoor met een vergaderzaal voor veel mensen rekent die zaal als bijeenkomstruimte. Een zolder die later een slaapkamer kan worden, reken je als woonvloer, niet als een licht belaste bergzolder.

## Twee getallen: q_k en Q_k

Elke categorie heeft twee waarden. Het subscript k staat voor **karakteristiek**: de waarde vóór je er een veiligheidsfactor op zet.

- **q_k** in kN/m² is een **gelijkmatig verdeelde belasting**. Die gebruik je voor het gedrag van het geheel: het moment in een balk, de kracht op een kolom, de doorbuiging.
- **Q_k** in kN is een **geconcentreerde belasting** op een klein vierkant oppervlak. Die gebruik je voor lokale effecten: kan een dunne plaat, een trede of één balk een zware kast of een piano dragen? Q_k werkt **alleen**, dus niet tegelijk met q_k.

Je controleert dus twee gevallen en neemt het ongunstigste. Bij een balklaag met een dun beschot is Q_k vaak maatgevend voor het beschot. Voor de balken zelf is meestal q_k maatgevend, maar niet altijd.

## Woningen: vloeren, trappen en balkons

Voor de meeste startende constructeurs is categorie A het begin. De nationale bijlage geeft voor woningen drie situaties:

| Categorie A | q_k [kN/m²] | Q_k [kN] |
| --- | --- | --- |
| Vloeren | 1,75 | 3,0 |
| Trappen | 2,0 | 3,0 |
| Balkons | 2,5 | 3,0 |

Trappen en balkons krijgen meer dan een gewone vloer. Op een trap lopen mensen dicht op elkaar en zwaar met spullen, bijvoorbeeld bij een verhuizing. Op een balkon staan mensen soms dicht bij elkaar, plus bloembakken en meubels. Bovendien is een balkon vaak uitkragend: als het bezwijkt, is er geen tweede weg voor de krachten.

Let op **gemeenschappelijke ruimten**. Een galerij, trappenhuis of gang in een appartementengebouw is een ontsluitingsweg. Daarvoor geeft de nationale bijlage hogere waarden dan voor de vloer in een woning. Reken een galerij dus niet als woonvloer.

Bij een balkon of galerij komt er ook een **horizontale belasting** op de balustrade, want mensen leunen ertegen. Die staat in een apart artikel over borstweringen en scheidingswanden (paragraaf 6.4 van de norm). Vergeet hem niet bij de bevestiging van een hekwerk.

## Lichte scheidingswanden

Lichte binnenwanden, zoals metal-stud- of gipsblokwanden, kunnen later worden verplaatst. Je weet bij het ontwerp dus niet waar ze komen. De norm lost dat op met een **toeslag op de gebruiksbelasting**: een gelijkmatig verdeelde belasting die je bij q_k optelt. Hoe groot die toeslag is, hangt af van het gewicht van de wand per meter wandlengte (NEN-EN 1991-1-1, 6.3.1.2(8)):

| Eigen gewicht wand | Toeslag q_k [kN/m²] |
| --- | --- |
| tot en met 1,0 kN/m wandlengte | 0,5 |
| meer dan 1,0 tot en met 2,0 kN/m | 0,8 |
| meer dan 2,0 tot en met 3,0 kN/m | 1,2 |

Reken het gewicht per meter wand uit: gewicht per m² wand maal de hoogte. Een metal-stud-wand met aan elke kant twee lagen gipsplaat weegt ongeveer 0,5 kN/m². Bij 2,6 m hoogte is dat 1,3 kN/m. Dat valt in de middelste klasse: 0,8 kN/m². Daarom zie je in rekenrapporten voor woningen vaak **1,75 + 0,8 = 2,55 kN/m²**.

Twee voorwaarden:

- De vloer moet de belasting **zijdelings kunnen verdelen**. Een betonvloer of een balklaag met een stijf beschot kan dat. Een losse plank op twee balken niet.
- Zwaardere wanden, zoals kalkzandsteen of metselwerk, vallen er niet onder. Die reken je als blijvende belasting op hun echte plaats. Zie [blijvende belastingen](https://open-aec.com/wiki/blijvende-belastingen/).

Op een dak dat geen binnenwanden draagt, hoort deze toeslag niet.

## Daken: categorie H

Een dak waar je alleen voor onderhoud en herstel komt, valt in categorie H. De belasting stelt een monteur voor met zijn gereedschap en materiaal. De nationale bijlage koppelt de waarde aan de **dakhelling** α:

- helling kleiner dan 15°: q_k = 1,0 kN/m²;
- helling van 15° tot 20°: q_k loopt recht af van 1,0 naar 0;
- helling van 20° en meer: q_k = 0.

De gelijkmatige belasting werkt op een oppervlak tot **10 m²**, op de ongunstigste plek. Het is dus geen belasting op het hele dak tegelijk. Daarnaast is er een **puntlast** Q_k van **1,5 kN** op een vierkant van 0,1 × 0,1 m. Die is vaak maatgevend voor dunne dakplaten en het beschot, en kan het ook zijn voor één losse dakbalk.

#### Waarom 1,0 kN/m² en geen sneeuw erbij?

Een monteur gaat niet het dak op als er een pak sneeuw ligt of als het stormt. Daarom hoef je de dakbelasting van categorie H niet te combineren met sneeuw of wind (NEN-EN 1991-1-1, 3.3.2(1)). Je rekent de dakbelasting en de sneeuw elk als overheersende belasting, en neemt de ongunstigste. Op een plat dak in Nederland is 1,0 kN/m² meestal meer dan de sneeuw van 0,56 kN/m², behalve waar sneeuw ophoopt, zoals tegen een hogere gevel.

Wordt een dak **wél gebruikt**, als dakterras, daktuin of vluchtweg, dan is het geen categorie H meer. Dan reken je met de categorie van het gebruik, bijvoorbeeld A voor een dakterras bij een woning, plus het gewicht van tegels, grond en beplanting als blijvende belasting.

#### Controleer de puntlast in je eigen bijlage

Voor de puntlast op een dak in categorie H kom je in rekenrapporten zowel 1,5 kN als 2,0 kN tegen. Sommige opdrachtgevers schrijven zelf een hogere waarde voor, en ook het voorbeeldrapport van de cursus rekent met 2,0 kN. Een hogere waarde is altijd veilig. Kijk in de versie van de nationale bijlage waarmee je werkt, en schrijf op welke waarde je gebruikt en waarom.

## De ψ-factoren: hoeveel is er tegelijk?

Het is onwaarschijnlijk dat alle belastingen tegelijk hun maximum bereiken. Een volle vergaderzaal tijdens een zware storm met een pak sneeuw op het dak: dat gebeurt bijna nooit. De **ψ-factoren** (spreek uit: psi) zeggen welk deel van een belasting je meeneemt in een bepaalde situatie. Ze staan in NEN-EN 1990, bijlage A1, tabel A1.1, met de Nederlandse waarden in de nationale bijlage.

#### ψ_0 · combinatiewaarde

Het deel dat je meeneemt als de belasting **meekomt** met een andere, overheersende belasting. Voor de sterkte (uiterste grenstoestand) en de karakteristieke doorbuiging.

#### ψ_1 · frequente waarde

Het deel dat er **vaak** is. Voor de belasting bij brand en voor sommige controles van de bruikbaarheid, zoals scheurwijdte en trillingen.

#### ψ_2 · quasi-blijvende waarde

Het deel dat er **bijna altijd** is. Voor effecten op lange termijn: kruip van beton en hout, en de doorbuiging op de lange duur.

#### Overheersend

De belasting waar je het geval om opbouwt, neem je **volledig** mee. Je probeert elke veranderlijke belasting een keer als overheersende uit.

Een paar waarden uit de Nederlandse bijlage die je vaak nodig hebt:

| Belasting | ψ_0 | ψ_1 | ψ_2 |
| --- | --- | --- | --- |
| Categorie A, wonen | 0,4 | 0,5 | 0,3 |
| Categorie B, kantoor | 0,5 | 0,5 | 0,3 |
| Categorie E, opslag | 1,0 | 0,9 | 0,8 |
| Categorie H, daken | 0 | 0 | 0 |
| Sneeuw | 0 | 0,2 | 0 |
| Wind | 0 | 0,2 | 0 |

Wat zie je hieraan?

- **Opslag** heeft ψ-factoren dicht bij 1: een volle stelling blijft vol. Daar reken je dus bijna altijd met de volle belasting.
- **Wonen** heeft ψ_2 = 0,3: op lange termijn ligt er gemiddeld maar een klein deel van de 1,75 kN/m² op de vloer. Voor de kruip van een houten balklaag tel je dus 0,3 × q_k mee.
- **Daken in categorie H** hebben overal 0. De monteur is er alleen als hij de overheersende belasting is. Hij komt nooit mee met sneeuw of wind, en hij veroorzaakt geen kruip.
- Nederland zet ψ_0 voor **sneeuw en wind** op 0. Ze komen in de combinaties dus alleen voor als overheersende belasting.

Zo gebruik je ze in de combinaties voor de sterkte (uiterste grenstoestand, vergelijking 6.10a en 6.10b met de Nederlandse factoren):

- **6.10a**: de blijvende belasting met de hoge factor, en *alle* veranderlijke belastingen met hun ψ_0-deel.
- **6.10b**: de blijvende belasting met een lagere factor, *één* veranderlijke belasting volledig (de overheersende), de andere met hun ψ_0-deel.

De belastingfactoren zelf hangen af van de gevolgklasse. In gevolgklasse CC1 is dat in 6.10b 1,08 voor de blijvende en 1,35 voor de veranderlijke belasting. Zie [gevolgklasse en betrouwbaarheid](https://open-aec.com/wiki/gevolgklasse-en-betrouwbaarheid/).

## Reductie bij meerdere verdiepingen

Een kolom of wand onderin een flat draagt de vloeren van alle verdiepingen erboven. De kans dat al die vloeren tegelijk hun volle gebruiksbelasting hebben, is klein. De norm laat je daarom de gebruiksbelasting op kolommen en wanden verlagen met een factor **α_n** (NEN-EN 1991-1-1, 6.3.1.2(11)). Dat geldt voor de categorieën A tot en met D, voor vloeren uit dezelfde categorie:

α_n = (2 + (n − 2) · ψ_0) / n

Hierin is n het aantal verdiepingen boven het element (meer dan 2) en ψ_0 de combinatiefactor van de categorie. De gedachte erachter is eenvoudig: **twee vloeren volledig belast, de rest met ψ_0**. Zo staat het ook in de Nederlandse bijlage: zijn er meer dan twee vloeren en is de gebruiksbelasting overheersend, dan reken je de twee vloeren met het grootste effect volledig en de overige met ψ_0.

Drie regels om te onthouden:

- Bij **twee verdiepingen of minder** is er geen reductie. Bij een eengezinswoning met een eerste verdieping en een zolder levert α_n dus niets op.
- Gebruik α_n **niet tegelijk** met ψ_0 op dezelfde gebruiksbelasting. Is de gebruiksbelasting een meekomende belasting, dan kies je één van de twee (NEN-EN 1991-1-1, 3.3.2(2)).
- De reductie is voor kolommen en wanden. Voor de vloer zelf en de balk direct eronder reken je met de volle q_k.

De norm kent ook een reductie voor een groot belast oppervlak, α_A, voor balken die een groot vloerveld dragen (6.3.1.2(10)). De nationale bijlage mag daarvoor een eigen methode geven. Controleer in je bijlage of en hoe je hem mag toepassen voordat je hem gebruikt. Voor woningbouw doe je het meestal niet: de winst is klein.

## Stap voor stap

1. **Maak een lijst van alle vloeren en daken** in je project, ook die van het bestaande gebouw waar je op aansluit.
2. **Bepaal per ruimte het gebruik** uit de tekeningen van de architect: woonkamer, badkamer, berging, galerij, plat dak, dakterras. Twijfel je, vraag het na.
3. **Kies de categorie**, en bij een dak de helling. Neem bij meer gebruik de zwaarste.
4. **Zoek q_k en Q_k op** in de nationale bijlage bij NEN-EN 1991-1-1.
5. **Tel de toeslag voor lichte scheidingswanden** op, als de vloer verplaatsbare binnenwanden kan dragen.
6. **Zoek ψ_0, ψ_1 en ψ_2 op** in de nationale bijlage bij NEN-EN 1990.
7. **Bekijk of α_n zin heeft** voor kolommen en wanden onder meer dan twee verdiepingen.
8. **Leg het vast** in hoofdstuk 5 van het rapport, met de bron. Gebruik daarna in de berekeningen alleen nog deze waarden.

## Uitgewerkt voorbeeld: de aanbouw

Het voorbeeldproject uit de cursus: een aanbouw van één bouwlaag aan de achterkant van een tussenwoning uit 1994. De aanbouw is 3,0 m diep en 5,4 m breed. Het dak is plat, met houten balken `71x221 hoh 610` in C24 en een overspanning van 3,0 m.

### Het dak van de aanbouw

- Gebruik: plat dak, alleen voor onderhoud. Helling kleiner dan 15°. **Categorie H.**
- q_k = 1,0 kN/m², Q_k = 1,5 kN op 0,1 × 0,1 m.
- ψ_0 = ψ_1 = ψ_2 = 0.
- Geen toeslag voor scheidingswanden: het dak draagt geen binnenwanden.

Per balk, met een hart-op-hartafstand van 0,61 m:

- Gelijkmatig: q = 1,0 × 0,61 = **0,61 kN/m**.
- Blijvend, uit de opbouw van het dak: 0,45 kN/m² in het voorbeeldrapport (zie [blijvende belastingen](https://open-aec.com/wiki/blijvende-belastingen/#voorbeeld)): g = 0,45 × 0,61 = **0,27 kN/m**.

Rekenwaarden in gevolgklasse CC1:

| Geval | Berekening | Uitkomst |
| --- | --- | --- |
| 6.10a | 1,22 × 0,27 + 1,35 × 0 × 0,61 | 0,33 kN/m |
| 6.10b, q_k overheersend | 1,08 × 0,27 + 1,35 × 0,61 | 1,12 kN/m |
| Moment uit q | 1,12 × 3,0² / 8 | 1,26 kNm |
| Moment uit Q_k in het midden | 1,08 × 0,27 × 3,0² / 8 + 1,35 × 1,5 × 3,0 / 4 | 1,85 kNm |

Kijk naar de laatste regel. Als je aanneemt dat één balk de hele puntlast krijgt, geeft Q_k hier een groter moment dan q_k. In werkelijkheid spreidt het dakbeschot de last over meer balken, maar dat moet je dan wel onderbouwen. Daarom controleer je altijd allebei. Met de toetsing van de balk (in de cursus les 7) blijkt de balklaag ruim te voldoen.

Voor de doorbuiging op lange termijn telt de dakbelasting niet mee, want ψ_2 = 0. Alleen het eigen gewicht kruipt.

Let op de balkkoppen tegen de woning: daar ligt door [sneeuwophoping](https://open-aec.com/wiki/sneeuwbelasting/) 1,61 kN/m², meer dan q_k. In het voorbeeldrapport bepaalt de puntlast de sterkte (UC 0,25) en de sneeuwophoping de doorbuiging (UC 0,18).

### De vloer van de bestaande woning

De verdiepingsvloer van de woning is een kanaalplaatvloer. Wil je die vloer meenemen, bijvoorbeeld omdat je een wand verandert die hem draagt, dan is het categorie A: q_k = 1,75 + 0,8 = **2,55 kN/m²** met lichte scheidingswanden, Q_k = 3,0 kN, en ψ_0 = 0,4, ψ_1 = 0,5, ψ_2 = 0,3.

Voor de nieuwe stalen ligger in de achtergevel is die vloer niet nodig. De kanaalplaten spannen van bouwmuur naar bouwmuur, evenwijdig aan de gevel. Ze leggen dus niet op de ligger op. Dat haal je uit de archieftekening; zie [verticale belastingafdracht](https://open-aec.com/wiki/verticale-belastingafdracht/).

### Reductie over verdiepingen

De woning heeft boven de begane grond twee vloeren: de verdieping en de zoldervloer. Twee of minder, dus α_n = 1,0. Hier levert de reductie niets op.

## Wat schrijf je in het rapport?

In hoofdstuk 5 van het rapport zet je de veranderlijke belastingen één keer op een rij, met hun bron. Per vloer en dak noem je de categorie, q_k, Q_k, een eventuele toeslag en de ψ-factoren. De berekeningen in hoofdstuk 6 verwijzen ernaar.

#### Voorbeeldtekst

5.4 Overige veranderlijke belastingen De opgelegde belastingen zijn bepaald volgens NEN-EN 1991-1-1 met de Nederlandse nationale bijlage. De ψ-factoren volgen uit NEN-EN 1990, tabel A1.1, met de nationale bijlage. Dak aanbouw: categorie H, niet toegankelijk, helling kleiner dan 15°. q_k = 1,0 kN/m² op een oppervlak tot 10 m²; Q_k = 1,5 kN op 0,1 × 0,1 m, niet gelijktijdig met q_k. De dakbelasting wordt niet gecombineerd met sneeuw of wind. Verdiepingsvloer bestaande woning: categorie A, vloeren. q_k = 1,75 kN/m² plus 0,8 kN/m² voor verplaatsbare scheidingswanden, totaal 2,55 kN/m²; Q_k = 3,0 kN.

| Onderdeel | Categorie | q_k [kN/m²] | Q_k [kN] | ψ_0 | ψ_1 | ψ_2 |
| --- | --- | --- | --- | --- | --- | --- |
| Dak aanbouw | H, < 15° | 1,0 | 1,5 | 0 | 0 | 0 |
| Verdiepingsvloer woning | A, vloer + scheidingswanden | 1,75 + 0,8 | 3,0 | 0,4 | 0,5 | 0,3 |

Wijk je bewust af van de tabel, bijvoorbeeld omdat de opdrachtgever een hogere belasting wil voor een archiefkast of een zware boekenwand, schrijf dat dan op met de reden. Een waarde zonder bron is voor een toetser een vraagteken.

## Veelgemaakte fouten

- **De Europese waarde gebruiken in plaats van de Nederlandse.** De Europese tekst geeft vaak een bereik of een aanbevolen waarde. In Nederland geldt de nationale bijlage, ook voor de ψ-factoren.
- **De categorie van het gebouw nemen in plaats van die van de ruimte.** Een galerij, archief of technische ruimte in een woongebouw is geen woonvloer.
- **Q_k vergeten.** Een dun beschot, een trede of een losse balk kan op de puntlast bezwijken terwijl hij de verdeelde last makkelijk draagt.
- **q_k en Q_k bij elkaar optellen.** Het zijn twee aparte gevallen.
- **De toeslag voor scheidingswanden vergeten**, of hem juist toepassen op zware wanden van steen. Die reken je als blijvende belasting op hun plaats.
- **Dakbelasting en sneeuw bij elkaar optellen.** Bij categorie H hoeft dat niet. Reken ze elk als overheersende belasting.
- **Een dakterras als categorie H rekenen.** Een dak waar mensen op komen, krijgt de belasting van het gebruik.
- **α_n en ψ_0 tegelijk toepassen**, of α_n gebruiken bij twee verdiepingen of minder.
- **De belasting niet terugvinden in het rapport.** Een getal dat in hoofdstuk 6 opduikt zonder bron in hoofdstuk 5, kost de toetser tijd en jou een vraag.

## Bronnen en verder lezen

- NEN-EN 1991-1-1, Eurocode 1, belastingen op constructies, deel 1-1: volumieke gewichten, eigen gewicht en opgelegde belastingen voor gebouwen. Hoofdstuk 6 en de artikelen 3.3.2, 6.3.1.2(8), (10) en (11).
- De Nederlandse nationale bijlage bij NEN-EN 1991-1-1: de waarden van q_k en Q_k per categorie, de dakbelasting en de regel voor meerdere verdiepingen.
- NEN-EN 1990, Eurocode 0, grondslagen van het constructief ontwerp, bijlage A1 met de nationale bijlage: de ψ-factoren (tabel A1.1) en de belastingcombinaties.
- Besluit bouwwerken leefomgeving (Bbl): de wettelijke basis voor het gebruik van de Eurocodes in Nederland.
- [Blijvende belastingen](https://open-aec.com/wiki/blijvende-belastingen/): het eigen gewicht van daken, vloeren en wanden per opbouw.
- [Gevolgklasse en betrouwbaarheid](https://open-aec.com/wiki/gevolgklasse-en-betrouwbaarheid/): waar de belastingfactoren 1,08 en 1,35 vandaan komen.
- [Cursus Een constructief rekenrapport maken](https://open-aec.com/academy/rekenrapport/), les 6 en 7.

Deze pagina legt uit; hij vervangt de norm niet. Controleer de waarden in de versie van de norm en de nationale bijlage die voor jouw project geldt.
