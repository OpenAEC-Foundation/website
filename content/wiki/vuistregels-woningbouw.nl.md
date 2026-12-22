---
title: Vuistregels voor de woningbouw
description: Eerste maten voor houten balken, stalen liggers, betonvloeren, wanden, opleggingen en funderingen in de woningbouw, met de herkomst van elke regel.
subject: ontwerp/vuistregels
authors: [lara-nazari, maarten-vroegindeweij]
updated: 2026-12-22
sources:
  - Handboek voor de constructeur | https://bouw.wiki/wiki/Handboek_voor_de_constructeur | 2693
merged_from:
  - handboek-voor-de-constructeur#eerst-lezen
---

Met een vuistregel schat je in een minuut hoe hoog een balk of hoe dik een vloer ongeveer wordt. Dat helpt bij een schetsontwerp en bij het controleren van een uitkomst. Dit artikel zet de regels voor woningen op een rij.

## Eerst lezen: een vuistregel is geen berekening {#eerst-lezen}

> Gebruik deze regels alleen voor een eerste schatting. Ze vervangen nooit een berekening. Vergunning, bestelling en uitvoering vragen een berekening volgens de Eurocodes met de Nederlandse nationale bijlagen.

Een vuistregel kent jouw belasting, opleggingen en eisen niet. Een zware wand op de vloer, een grote opening of sneeuwophoping maakt een onderdeel al snel te licht. Hoe je van schatting naar berekening komt, leer je in de cursus [Een constructief rekenrapport maken](/academy/rekenrapport/). De formules staan op het [formuleblad](/wiki/constructieleer-formules-a/).

Bij elke regel staat waar hij vandaan komt:

- **Praktijkwaarde uit de bron:** komt uit het handboek van een constructiebureau op bouw.wiki. We vonden er geen norm of andere openbare bron bij.
- **Nagerekend:** zelf berekend voor dit artikel, met de aannames erbij.
- Bij de andere regels staat een link naar de bron.

## Hoogte uit de overspanning {#overspanning}

Deze verhoudingen staan in de [zakgids voor constructies van de Universiteit Gent](https://www.ugent.be/ea/architectuur/nl/onderzoek/onderzoeksprojecten/overzicht/tijd-voor-een-traagheidsmoment/260427_structural-pocket-guide_v4-nl_tilke-devriese.pdf), die ze overneemt uit een leerboek voor architecten. L is de overspanning.

| Onderdeel | Hoogte | Voorbeeld bij 5 m |
|---|---|---|
| Ligger of balk, licht belast | L/20 | 250 mm |
| Ligger of balk, zwaar belast | L/18 | 280 mm |
| Vloerplaat op twee steunpunten | L/30 | 170 mm |
| Vakwerkligger op twee steunpunten | L/14 | 360 mm |

Bij een uitkraging deel je de lengte van de uitkraging door 7. Een uitkraging van 1,5 m wordt dan ongeveer 210 mm hoog.

De regel geldt voor alle materialen samen en is dus grof. Hij zegt niets over de breedte, de hart-op-hartafstand of het profiel.

## Houten balken {#hout}

### Overspanning per balkhoogte

Deze tabel is nagerekend voor vuren balken van 71 mm breed in C24, hart op hart 610 mm, op twee steunpunten, in gevolgklasse CC1 en klimaatklasse 1.

| Balk | Vloer in een woning | Plat dak |
|---|---|---|
| 71 × 171 mm | 3,3 m | 4,5 m |
| 71 × 196 mm | 3,8 m | 5,2 m |
| 71 × 221 mm | 4,2 m | 5,8 m |
| 71 × 246 mm | 4,7 m | 6,5 m |
| 71 × 271 mm | 5,2 m | 7,2 m |

De aannames:

- **Vloer:** blijvend 0,60 kN/m², veranderlijk 1,75 + 0,8 kN/m² voor [lichte scheidingswanden](/wiki/veranderlijke-belastingen/#scheidingswanden), en apart de puntlast van 3 kN op één balk.
- **Dak:** blijvend 0,46 kN/m², onderhoudsbelasting 1,0 kN/m², en apart de puntlast van 1,5 kN op één balk.
- **Getoetst:** buiging en doorbuiging, met de [vervormingseisen](/wiki/vervormingseisen/#grenswaarden) voor gewone vloeren en daken.
- **Niet getoetst:** trillingen, dwarskracht, oplegdruk, brand, steenachtige wanden op de vloer, sneeuwophoping, wind, waterophoping, grind of een groendak.

Als verhouding komt dat neer op ongeveer L/19 voor de vloer en L/26 voor het dak. De regel L/20 is voor een woonvloer met lichte scheidingswanden dus net te krap. Reken bij een vloer altijd ook de [trillingen](/wiki/trillingen/) na: die kunnen een hogere balk vragen.

### Maten en hart-op-hartafstand

| Onderwerp | Regel | Herkomst |
|---|---|---|
| Vuren balken | Sterkteklasse C24 | Praktijkwaarde uit de bron, gelijk aan [de standaardset](/wiki/materialen-in-de-constructie/#hout) |
| Balklaag of wand met beplating | hoh 610 of 407 mm | Volgt uit de plaatlengte van 2440 mm: 2440 / 4 = 610 en 2440 / 6 = 407 |
| Hardhout met planken | hoh 500 of 600 mm kan ook | Praktijkwaarde uit de bron: planken hebben geen vaste plaatmaat |
| Azobé | Sterkteklasse D70 | Praktijkwaarde uit de bron; neem de klasse over van de leverancier |
| Gangbare balkmaten azobé | 80 × 200 en 40 × 140 mm | Praktijkwaarde uit de bron |

## Stalen liggers en kolommen {#staal}

- **Eerste hoogte:** L/20, of L/18 bij een zware belasting. Zie de [tabel hierboven](#overspanning).
- **Ligger:** kies liever een grotere HEA dan een HEB. Een hoger profiel is stijver per kilo staal, en bij liggers bepaalt de doorbuiging vaak de maat. Praktijkwaarde uit de bron.
- **Kolom:** kies liever een HEB dan een HEA van dezelfde maat. De HEB heeft dikkere flenzen en is daardoor ook in de zwakke richting sterker en stijver. Dat telt bij een kolom, want die kan naar twee kanten uitknikken. Praktijkwaarde uit de bron.

Een voorbeeld laat zien hoe grof de regel is. In het artikel over [vervormingseisen](/wiki/vervormingseisen/#voorbeeld) draagt een HEA 220 over 5,3 m een gevel. Die ligger is 210 mm hoog, dus L/25. L/20 had 265 mm gegeven. Een breed profiel kan lager zijn dan de regel zegt, een smal profiel niet.

Sterker staal helpt niet tegen doorbuiging: S355 is even stijf als S235.

## Betonvloeren {#beton}

![Kanaalplaten op een bouwplaats](/shared/assets/wiki-fotos/kanaalplaatvloer.jpg)

### In het werk gestorte vloer

Begin met een dikte van L/30 voor een plaat op twee steunpunten. Bij 5 m is dat ongeveer 170 mm. Controleer daarna de slankheid volgens NEN-EN 1992-1-1, artikel 7.4.2. Die toets kijkt naar de nuttige hoogte, de hoeveelheid wapening en het schema: een doorgaande vloer mag slanker zijn dan een vloer op twee steunpunten, een uitkraging juist veel minder. Hoe dat werkt, legt [The Concrete Centre](https://concretecentre.com/Codes/Eurocode-2/Deflection.aspx) uit.

In een woning bepaalt vaak iets anders de dikte: geluid tussen woningen, leidingen in de vloer of brandwerendheid.

### Kanaalplaatvloer

Voor kanaalplaten geven we geen verhouding. De overspanning hangt af van de voorspanning, de belasting en de afwerking, en verschilt per leverancier. Gebruik de grafiek of tabel van de leverancier. Let op drie dingen:

- De plaat draagt in één richting. Zie [vloeren](/wiki/verticale-belastingafdracht/#vloeren).
- Een plaat van 200 mm weegt met gevulde voegen ongeveer 3,1 kN/m². Zie [blijvende belastingen](/wiki/blijvende-belastingen/#bronnen-waarden).
- De benodigde oplegging staat [hieronder](#opleggingen).

## Dragende wanden {#wanden}

Voor eengezinswoningen geeft de praktijkrichtlijn NPR 9096-1-1 eenvoudige regels. Volgens een [openbare berekening](https://repository.officiele-overheidspublicaties.nl/Bijlagen/TerInzageLegging/2024/til-2024-34358/1/bijlage/4.1_230282-b01_-_Stat_berek_bovenbouw_-_r0.pdf) die artikel 5.4 van de uitgave uit 2012 aanhaalt, mag de stabiliteitsberekening achterwege blijven als aan een reeks voorwaarden is voldaan. Deze horen erbij:

| Onderwerp | Voorwaarde |
|---|---|
| Diepte van de woning | hooguit 10 m |
| Bouwlagen | hooguit twee, plus een verdieping in de kap |
| Vrije verdiepingshoogte | hooguit 2,7 m |
| Blijvende vloerbelasting | minstens 4,0 kN/m² |
| Dikte van de bouwmuur | minstens 120 mm |
| Dikte van de penanten | minstens 100 mm |
| Breedte van een penant | minstens 300 mm |
| Funderingsbalken | minstens 350 × 470 mm |

Dit is niet de volledige lijst. Er zijn ook eisen aan de koppeling van de vloeren en aan de totale breedte van de penanten. Lees de richtlijn zelf voordat je hem gebruikt.

Als eerste schatting voor een steenachtige bouwmuur is 120 mm dus een ondergrens. Een muur tussen twee woningen wordt vaak dikker door de eis aan het geluid. Hoe een gebouw stabiel wordt, lees je bij [stabiliteit](/wiki/stabiliteit/).

## Lateien {#lateien}

Voor de hoogte van een betonnen of stalen latei vonden we geen algemene regel die we konden controleren. Bereken hem, of gebruik de tabel van de leverancier. Wel bekend:

- Een rollaag kan zelf bijna geen kracht opnemen. Volgens de [baksteenindustrie](https://www.knb-keramiek.nl/media/266007/draagconstructies-boven-gevelopeningen.pdf) volstaat hij alleen bij kleine openingen tot ongeveer 800 mm, zonder puntlast of dilatatievoeg vlak boven de opening.
- Een strek, met wigvormig gemetselde stenen, kan volgens dezelfde bron tot 1,50 m overspannen als hij één steen hoog is, en tot 1,80 m als hij anderhalve steen hoog is. Het metselwerk ernaast moet de zijwaartse druk kunnen opnemen, anders wijkt het en verzakt de strek.
- Een ligger die metselwerk draagt, mag bijkomend maar 0,002 maal de overspanning doorbuigen. Dat is 1/500. Zie [vervormingseisen](/wiki/vervormingseisen/#grenswaarden).
- De penanten naast de opening krijgen de last van de latei erbij. Toets ze ook.

## Opleglengten {#opleggingen}

| Ligger | Op | Lengte | Herkomst |
|---|---|---|---|
| Hout | Metselwerk | 100 mm | Praktijkwaarde uit de bron |
| Hout | Beton | 100 mm | Praktijkwaarde uit de bron |
| Stalen ligger | Metselwerk | 100 mm | Praktijkwaarde uit de bron |
| Stalen ligger | Staal | 25 mm | Praktijkwaarde uit de bron |
| Kanaalplaat | Metselwerk | 90 mm | [Eis van één leverancier](https://nbd-online.nl/download/35312-Waardo-betonnen-kanaalplaatvloeren-technische-specificaties), in het ontwerp |
| Kanaalplaat | Beton | 80 mm | Dezelfde leverancier |
| Kanaalplaat | Staal | 70 mm | Dezelfde leverancier |

Voor hout op hout, hout op een houtskeletbouwwand, hout op staal, staal op beton en een prefab betonlatei geeft de bron geen lengte. Die reken je uit.

De druk op het oplegvlak bepaalt of de lengte genoeg is. Hout is haaks op de vezel zwak. De bron rekent met ongeveer 2 N/mm² voor hout en 5 N/mm² voor metselwerk. Een balk van 71 mm breed op 100 mm oplegging kan dan 71 · 100 · 2 = 14 200 N opnemen, ongeveer 14 kN. Voor een stalen ligger op metselwerk is die 100 mm vaak te weinig: dan is een oplegplaat of een betonnen oplegblok nodig.

## Fundering {#fundering}

### Funderingsbalken

| Balk (b × h) | Wapening onder en boven | Nagerekend: minimale wapening |
|---|---|---|
| 350 × 500 mm | 3 staven ø12 (339 mm²) | 203 mm² |
| 350 × 400 mm | 3 staven ø10 (236 mm²) | 158 mm² |

De maten en de staven zijn praktijkwaarden uit de bron. De laatste kolom is de minimale wapening volgens de basisformule van NEN-EN 1992-1-1, artikel 9.2.1.1, voor C20/25 en B500, met 40 mm dekking en beugels ø8. De staven zitten daar ruim boven. Of ze ook genoeg zijn voor jouw belasting en paalafstand, weet je pas na een berekening.

| Onderwerp | Praktijkwaarde uit de bron |
|---|---|
| Betonkwaliteit | C20/25 |
| Betonstaal | B500 |
| Milieuklassen | XC4 en XF1 |
| Dekking onder | 40 mm |
| Dekking boven en opzij | 35 mm |
| Beugels | minstens ø8 als de wapening op de bouw wordt gevlochten, zodat je erop kunt lopen |

Let op de milieuklasse. XC4 en XF1 horen bij beton dat afwisselend nat en droog is en kan bevriezen, zoals het deel van de balk dat boven de grond uitkomt. Een fundering die helemaal in de grond zit, onder de vorstgrens, is XC2. Zie [materialen in de constructie](/wiki/materialen-in-de-constructie/#beton). Bij een zwaardere klasse kan een hogere betonkwaliteit nodig zijn dan C20/25. Controleer dat per project.

### Fundering op staal

- **Diepte:** funderingsadviezen houden ongeveer 0,8 m onder het toekomstige maaiveld aan om onder de vorst te blijven.
- **Breedte:** hetzelfde soort advies noemt 0,3 m als ondergrens voor een strook.

Beide getallen staan in [dit openbare funderingsadvies](https://www.ruimtelijkeplannen.nl/documents/NL.IMRO.0971.BPStationsstr172-VA01/b_NL.IMRO.0971.BPStationsstr172-VA01_tb8.pdf). Ze gelden voor dat project. De echte breedte en diepte volgen uit de belasting en de grond. Of je op staal kunt funderen, zie je aan het [grondonderzoek](/wiki/sonderingen-en-grondonderzoek/).

## Houtskeletbouw {#houtskeletbouw}

De nagel van 2,8 × 40 mm of 2,8 × 50 mm wordt veel gebruikt om platen op stijlen en regels vast te zetten. De bron rekent met 0,42 kN afschuifcapaciteit per nagel. Dat is een praktijkwaarde. De bron zegt niet of het een karakteristieke waarde of een rekenwaarde is, en voor welke plaat hij geldt. Reken de capaciteit daarom zelf na volgens NEN-EN 1995-1-1.

## Letters op tekeningen en in berekeningen {#letters}

Gebruik de letters i en l niet als aanduiding, ook niet als hoofdletter. Ze lijken te veel op elkaar en op het cijfer 1. Dit is een afspraak uit de bron, geen norm.

## Archiefstukken lezen {#archief}

- **Sonderingen:** staat er een D bij het nummer, dan is er zonder kleefmeting gesondeerd. DKM betekent met kleefmeting. Oude sonderingen hebben niet altijd een kleefmeting. Zie [sonderingen en grondonderzoek](/wiki/sonderingen-en-grondonderzoek/#lezen).
- **Dekvloeren:** voor een verdiepingsvloer in een oudere woning gaat de bron uit van 50 mm dekvloer, omdat vloerverwarming toen nog weinig voorkwam. Dat is een aanname. Meet het na als het gewicht ertoe doet.

Meer hierover staat bij [archiefonderzoek](/wiki/bestaande-bouw/#archief) en [bestaande bouw](/wiki/bestaande-bouw/).

## Van schatting naar berekening {#verder}

1. Schat de maat met een vuistregel en teken hem in.
2. Bepaal de belastingen: [blijvend](/wiki/blijvende-belastingen/) en [veranderlijk](/wiki/veranderlijke-belastingen/).
3. Reken sterkte en doorbuiging uit met het [formuleblad](/wiki/constructieleer-formules-a/).
4. Wijkt de uitkomst sterk af van de vuistregel? Zoek uit waarom. Vaak zit er een fout in de belasting of in de eenheden.
5. Leg de berekening vast in een rapport. Dat leer je in de cursus [Een constructief rekenrapport maken](/academy/rekenrapport/).
