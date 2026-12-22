---
title: Sonderingen en grondonderzoek
description: Wat een sondering meet, hoe je de grafiek leest, hoeveel sonderingen je nodig hebt, hoe diep ze gaan en welk ander grondonderzoek erbij hoort.
subject: geotechniek/grondonderzoek
authors: [lara-nazari, maarten-vroegindeweij]
updated: 2026-12-22
sources:
  - Sonderingen en grondonderzoek | https://bouw.wiki/wiki/Sonderingen_en_grondonderzoek | 2606
---

Een gebouw staat op de grond, en die grond zie je niet. Met grondonderzoek kom je te weten welke lagen er zitten, hoe sterk ze zijn en hoe hoog het grondwater staat. In Nederland begint dat bijna altijd met een sondering.

Dit artikel legt uit hoe je het onderzoek opzet en een sondering leest. Het funderingsadvies zelf maakt een geotechnisch adviseur.

## Wat is een sondering? {#sondering}

Bij een sondering duwt een zware wagen een stalen staaf met een kegel aan de punt de grond in. Dat gaat met een vaste snelheid van ongeveer 20 mm per seconde. De kegel, de conus, meet onderweg hoeveel kracht dat kost. Zo krijg je per diepte een getal, zonder dat er grond omhoog komt. De internationale afkorting is CPT, van cone penetration test. De norm voor elektrisch sonderen is NEN-EN-ISO 22476-1.

| Meting | Symbool | Eenheid | Wat het zegt |
|---|---|---|---|
| Conusweerstand | q<sub>c</sub> | MPa (N/mm²) | De weerstand aan de punt. Hoog in vast zand, laag in klei en veen |
| Plaatselijke wrijving | f<sub>s</sub> | MPa | De wrijving langs een mantel vlak boven de punt. Ook wel kleef genoemd |
| Wrijvingsgetal | R<sub>f</sub> | % | f<sub>s</sub> gedeeld door q<sub>c</sub>. Helpt om de grondsoort te herkennen |
| Waterspanning | u<sub>2</sub> | MPa | De druk van het water vlak achter de punt. Alleen bij een conus met waterspanningsmeter |

De letters bij het nummer vertellen welk type het is. **D** is een sondering zonder kleefmeting, **DKM** een sondering met kleefmeting. In oude archiefstukken is niet elke sondering met kleef gemeten. Zonder kleef is de grondsoort veel lastiger te bepalen.

![Een sondeerwagen van de Amerikaanse geologische dienst](/shared/assets/wiki-fotos/sondeerwagen.jpg)

## Een sondering lezen {#lezen}

De grafiek loopt van boven naar beneden, zoals de grond zelf. Verticaal staat de diepte, meestal in meters ten opzichte van NAP. Horizontaal staan de conusweerstand en het wrijvingsgetal.

Lees in deze volgorde:

1. **Het maaiveld.** Op welke hoogte ten opzichte van NAP begint de sondering? Vergelijk dat met het peil van je gebouw.
2. **De bovenste meters.** Vaak zijn die voorgeboord of geroerd. De meting zegt daar weinig.
3. **De slappe lagen.** Een lage conusweerstand met een hoog wrijvingsgetal wijst op klei of veen. Die lagen zakken in als je ze belast.
4. **De draagkrachtige laag.** Zoek waar de conusweerstand sterk oploopt en het wrijvingsgetal laag is. Dat is meestal zand.
5. **De dikte van die laag.** Een dunne zandlaag met klei eronder draagt minder dan de piek in de grafiek doet denken.
6. **Alle sonderingen naast elkaar.** Begint de zandlaag overal even diep? Verschillen zijn belangrijker dan het gemiddelde.

### Grondsoort uit het wrijvingsgetal

| Grondsoort | Wrijvingsgetal R<sub>f</sub> |
|---|---|
| Grind en grof zand | 0,2 – 0,6 % |
| Zand | 0,6 – 1,2 % |
| Silt, leem en löss | 1,2 – 4,0 % |
| Klei | 3,0 – 5,0 % |
| Potklei | 5,0 – 7,0 % |
| Veen | 5,0 – 10,0 % |

Deze waarden komen uit de toelichting van een sondeerbedrijf in een [openbaar onderzoeksrapport](https://repository.officiele-overheidspublicaties.nl/externebijlagen/exb-2016-8965/currentItem). Ze zijn een richtlijn. Ze gelden voor een elektrische conus, in ongeroerde grond onder het grondwater. De gebieden overlappen, en andere rapporten leggen de grenzen net iets anders. Controleer de grondsoort daarom met een boring of met ervaring uit de buurt.

## Ander grondonderzoek {#ander-onderzoek}

Een sondering geeft weerstanden, geen grond in je hand. Soms is er meer nodig.

| Onderzoek | Wat je krijgt | Wanneer |
|---|---|---|
| Handboring | Grondsoort van de bovenste meters | Bij een fundering op staal, of om de toplaag te bekijken |
| Mechanische boring met monsters | Grond uit elke laag, voor onderzoek in het laboratorium | Als zettingen, ophogingen of een bouwkuip belangrijk zijn |
| Laboratoriumproeven | Gewicht, sterkte en samendrukbaarheid | Voor een zettings- of stabiliteitsberekening |
| Peilbuis | De grondwaterstand, over een langere tijd | Bij een kelder, een bemaling of een fundering op staal |

Een grondwaterstand die één keer in een boorgat is gemeten, is een momentopname. De stand verandert met het seizoen en de neerslag. Reken je op water, bijvoorbeeld bij [opdrijven](/wiki/drijfvermogen-en-diepgang/), dan heb je metingen over een langere periode nodig.

Grondonderzoek voor de fundering is iets anders dan milieukundig bodemonderzoek. Dat laatste gaat over vervuiling. Voor een bouwplan zijn vaak allebei nodig.

## Hoeveel sonderingen? {#aantal}

De regels staan in Eurocode 7: NEN-EN 1997-1 en NEN-EN 1997-2, met de Nederlandse nationale bijlage. Deel 1 is met de bijlage samengevoegd in [NEN 9997-1](/wiki/normen/#eurocodes). Artikel 3.2.3 gaat over de onderzoekspunten.

De kern: de afstand hangt af van hoe sterk de grond wisselt. De [gemeente Almere](https://www.almere.nl/fileadmin/files/almere/wonen/Bouwen/Richtlijnen_Constructie_Gem._Almere_vanaf_01-01-2024__versie_3.21_.pdf) vat dat artikel zo samen:

| Verschil in draagkracht van een paal tussen de sonderingen | Gemiddelde afstand |
|---|---|
| tot 30 % van het gemiddelde | hooguit 25 m |
| tot 40 % van het gemiddelde | hooguit 20 m |
| tot 50 % van het gemiddelde | hooguit 15 m |

Je weet dat verschil pas na het onderzoek. Begin je met 25 m en blijken de verschillen groter, dan moet je sonderingen bijmaken. Dat kost tijd, want de wagen moet terugkomen.

### Aantallen uit de praktijk

Deze aantallen komen uit het bronartikel, van een constructiebureau. Het zijn praktijkwaarden voor een eerste offerte, geen eis uit de norm.

| Gebouw | Aantal sonderingen |
|---|---|
| Vrijstaande woning | 2: midden voor de voorgevel en midden achter de achtergevel |
| Twee of meer woningen onder een kap | minstens 4, rond het gebouw, hooguit 25 m uit elkaar |
| Gebouw van 10 × 25 m | 4 |
| Gebouw van 10 × 35 m | 6 |
| Gebouw van 25 × 25 m | 4. Dat is krap: het midden van het gebouw blijft ononderzocht |
| Gebouw van 30 × 30 m | 9 |

![Voorbeeld: een woning met sondering 1 aan de voorkant en sondering 2 aan de achterkant. De driehoek is het teken voor een sondering.](Sondering_1.png)

### Een gemeente kan meer vragen

In Almere wisselt de grond sterk. De gemeente adviseert daar om uit te gaan van een raster van 15 × 15 m. Voor een woning die groter is dan 9 × 9 m kom je dan al gauw op 4 sonderingen. In gebieden met een zeer wisselende ondergrond is het advies 10 × 10 m. Het is een advies, geen wet. Vraag dus vooraf aan je gemeente of er plaatselijke richtlijnen zijn.

### Praktische punten

- **Afstand tot bestaande bouw:** reken op ongeveer 2 m. De sondeerwagen heeft die ruimte nodig. Dit is een praktijkwaarde uit de bron.
- **Bereikbaarheid:** kan de wagen op het terrein komen? Voor een achtertuin bestaan kleinere machines.
- **Kabels en leidingen:** laat ze opzoeken voordat er wordt gesondeerd.
- **Vastleggen:** noteer van elk punt de RD-coördinaten en de hoogte van het maaiveld in NAP.

## Hoe diep? {#diepte}

De sondering moet dieper gaan dan de fundering, want ook de grond onder de paalpunt of de strook draagt mee. NEN-EN 1997-2 geeft in bijlage B.3 richtwaarden. Voor palen ga je onder het paalpuntniveau door tot minstens de grootste van deze drie:

- 5 m;
- 3 maal de diameter van de paalpunt;
- de kleinste zijde van de rechthoek om de paalgroep.

Je kiest de diepte dus pas goed als je weet op welke laag je wilt funderen. Kijk daarom eerst naar bestaande sonderingen in de buurt. We hebben deze waarden uit een openbare weergave van de bijlage, niet uit de norm zelf. Bepaal de definitieve diepte samen met de geotechnisch adviseur en controleer de Nederlandse regels in NEN 9997-1.

## Eerst kijken wat er al is {#bestaande-gegevens}

Veel sonderingen zijn openbaar. Ze staan in de [Basisregistratie Ondergrond (BRO)](https://www.pdok.nl/introductie/-/article/bro-geotechnisch-sondeeronderzoek-cpt-) en in het archief van DINOloket. Bij een bestaand gebouw zitten er soms ook sonderingen in het bouwdossier. Zie [archiefonderzoek](/wiki/bestaande-bouw/#archief).

Met [Open Geotechniek Studio](/open-geotechniek-studio/) haal je de sonderingen en boringen in een gebied op uit de BRO. Je zet ze naast elkaar, tekent een situatietekening op schaal en maakt een rapport. Het programma is gratis en open source. De paalberekeningen erin zijn conceptberekeningen: ze vervangen geen gecontroleerd advies.

Een sondering van de buren vervangt je eigen onderzoek niet. Ze helpt wel om te bepalen hoe diep en hoe dicht op elkaar je moet sonderen.

## Van sondering naar funderingsadvies {#advies}

1. **Bodemopbouw.** De adviseur deelt de grond in lagen in en bepaalt per laag de eigenschappen.
2. **Fundering op staal of op palen?** Zit er draagkrachtige grond vlak onder het gebouw, dan kan een strook of plaat genoeg zijn. Zitten er slappe lagen, dan zijn palen nodig.
3. **Paalpuntniveau.** Het niveau ligt in de draagkrachtige laag, met genoeg vaste grond eronder. Het kan per sondering verschillen.
4. **Draagkracht.** De paal ontleent kracht aan de punt en aan de schacht. Zakt een slappe laag langs de paal naar beneden, dan hangt die grond juist aan de paal. Dat heet negatieve kleef, en die komt bij de belasting.
5. **Aantal sonderingen telt mee.** De berekening bevat correlatiefactoren die afhangen van het aantal sonderingen en van de stijfheid van het gebouw. Meer sonderingen kunnen een gunstiger factor geven.
6. **Uitvoering.** Het advies noemt ook het paaltype, de risico's voor de buren en de controle tijdens het heien.

De constructeur levert voor dat advies de belastingen aan: de kracht per strook of per paal. Hoe je die bepaalt, lees je bij [verticale belastingafdracht](/wiki/verticale-belastingafdracht/#fundering). Het resultaat komt op het palenplan. Wat daarop hoort, staat in de [checklist palenplan](/wiki/checklists-per-tekening/#palenplan).

## Veelgemaakte fouten {#fouten}

- **Te laat bestellen.** Zonder sonderingen kan de adviseur niet beginnen, en zonder advies de constructeur niet verder.
- **Alleen het gemiddelde bekijken.** De slechtste sondering is vaak maatgevend.
- **Niet diep genoeg.** Als de sondering net in het zand stopt, weet je niet of er een slappe laag onder zit.
- **Diepte en NAP door elkaar halen.** Een diepte onder maaiveld is iets anders dan een niveau in NAP.
- **De sonderingen niet op de situatietekening zetten.** Dan weet niemand welke grafiek bij welke hoek hoort.
- **Bij een [verbouwing](/wiki/bestaande-bouw/) de bestaande fundering vergeten.** Krijgt die meer last, dan heb je ook daar grondgegevens nodig.

## Verder lezen {#verder}

- [Vuistregels voor de woningbouw](/wiki/vuistregels-woningbouw/#fundering): eerste maten voor funderingsbalken en stroken.
- [Het normenstelsel](/wiki/normen/): wat NEN 9997-1 en NEN-EN 1997 zijn.
- [Constructietekeningen](/academy/constructietekeningen/): de cursus waarin je leert hoe je een palenplan tekent.
