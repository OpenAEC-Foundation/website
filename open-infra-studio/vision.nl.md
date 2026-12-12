# De visie voor Open Infra Studio

[English](vision.md)

**Wij willen de beste civieltechnische ontwerpsoftware ter wereld bouwen. Op werkelijk ieder vlak.**

Vakinhoudelijk, technisch, gebruiksvriendelijk, betrouwbaar, snel, flexibel en toekomstbestendig. Die ambitie geldt voor de volledige applicatie, inclusief de onderdelen die we vandaag nog niet bedacht hebben.

De kwaliteit van de architectuur achter het programma is daarbij even belangrijk als de kwaliteit die de gebruiker ervaart. Wat we vandaag ontwikkelen, moet ons over vijf, tien en twintig jaar nog steeds tijd en geld besparen.

## 1. Eén volledig geïntegreerde applicatie

Alle onderdelen van Open Infra Studio moeten met elkaar samenwerken.

- GIS en databronnen
- Landmeten en puntenwolken
- Terreinmodellen en grondwerk
- Wegen, spoor en kruispunten
- Riolering, kabels en leidingen
- Hydrologie en waterbeheer
- Geotechniek en ondergrond
- Groen en inrichting
- Materialen en objectbibliotheken
- Hoeveelheden en kostenramingen
- Tekeningen en opleveringen
- Automatisering en AI
- Alle toekomstige functionaliteit

Een gegeven dat ergens beschikbaar is, moet overal gebruikt kunnen worden waar het relevant is. Een gebruiker moet zo min mogelijk informatie opnieuw hoeven invoeren, omzetten of kopiëren.

Van het volledige gebiedsmodel tot het kleinste constructiedetail moet de ontwerper aan hetzelfde project kunnen doorwerken. Weg- en tunnelprofielen, prefab betonelementen en staalconstructies moeten we tot en met de wapening, verbindingen en productietekeningen kunnen uitwerken. Dat kan binnen Open Infra Studio of in gespecialiseerde software. In beide gevallen blijft duidelijk waar elk onderdeel thuishoort, welke versie is gebruikt en wat er bij een wijziging geraakt wordt.

## 2. Wereldwijd bruikbaar vanaf de basis

Iemand in Nederland, de Verenigde Staten, Frankrijk of Kazachstan moet met dezelfde applicatie dezelfde soort werkzaamheden kunnen uitvoeren.

De beschikbare gegevens, plaatselijke voorschriften en projectafspraken bepalen wat er mogelijk is. De architectuur moet daar zo min mogelijk beperkingen aan opleggen.

Daarom gelden de volgende uitgangspunten.

- De gebruikersinterface blijft wereldwijd herkenbaar.
- De taal is onafhankelijk van het land waarin iemand ontwerpt.
- De projectlocatie wordt per project opgeslagen.
- Verschillende coördinatenstelsels, hoogtebases en eenheden worden volwaardig ondersteund.
- Lokale tekenstandaarden, voorschriften en werkprocessen kunnen worden toegevoegd zonder de rest van het programma te verbouwen.

Een nieuw land ondersteunen moet hoofdzakelijk bestaan uit het beschikbaar maken van de juiste gegevens en lokale afspraken.

## 3. Databronnen toevoegen moet buitengewoon eenvoudig zijn

Het uiteindelijke doel is om alle bruikbare openbare databronnen ter wereld te kunnen integreren.

Ons team moet een nieuwe databron van een bekende soort kunnen toevoegen door de eigenschappen ervan in te vullen, de betekenis van de gegevens vast te leggen en het resultaat te controleren.

Daarna moet die bron automatisch geïntegreerd zijn met alle relevante functionaliteit van Open Infra Studio.

**De honderdste vergelijkbare databron toevoegen moet net zo eenvoudig zijn als de tiende, het liefst nog eenvoudiger.**

Wanneer een werkelijk nieuwe techniek nodig is, ontwikkelen we daarvoor één herbruikbare oplossing waar alle toekomstige bronnen en functies van kunnen profiteren.

## 4. Een uitzonderlijk goede architectuur

Een uitzonderlijk goede architectuur is een van onze belangrijkste eisen. Hier willen we serieus tijd in investeren.

| Eigenschap | Wat we daarmee bedoelen |
|---|---|
| **Toekomstbestendig** | Ook toepassingen die we vandaag nog niet kunnen voorzien, moeten later een natuurlijke plek kunnen krijgen. |
| **Flexibel** | Onderdelen, technieken en werkwijzen kunnen veranderen zonder dat grote delen van de applicatie opnieuw ontwikkeld moeten worden. |
| **Generiek** | Problemen die op meerdere plaatsen voorkomen, lossen we één keer goed op. |
| **Modulair** | Onderdelen hebben duidelijke verantwoordelijkheden en kunnen onafhankelijk worden verbeterd of vervangen. |
| **Elegant** | De oplossing is logisch, overzichtelijk en zo eenvoudig mogelijk, ook wanneer de onderliggende materie ingewikkeld is. |
| **Uitbreidbaar** | Nieuwe functionaliteit kan voortbouwen op wat er al is. |
| **Onderhoudbaar** | Een toekomstige ontwikkelaar moet kunnen begrijpen hoe het geheel werkt en waar een wijziging thuishoort. |
| **Schaalbaar** | De architectuur moet geschikt zijn voor zowel een kleine tekening als een enorm infrastructuurproject. |
| **Betrouwbaar** | Gegevens blijven correct, herleidbaar en herstelbaar, ook wanneer iets misgaat. |
| **Efficiënt** | De applicatie doet zo min mogelijk dubbel werk en gebruikt computerkracht en geheugen verstandig. |

Daarbij willen we ook voorkomen dat we uit enthousiasme een onnodig ingewikkeld systeem bouwen. Een eenvoudige oplossing die dezelfde mogelijkheden en kwaliteit biedt, heeft de voorkeur.

## 5. Uitbreidbaarheid moet in beide richtingen werken

Dit is misschien wel de belangrijkste praktische toets voor de hele architectuur.

**Een nieuwe databron moet direct kunnen samenwerken met bestaande functionaliteit. Een nieuwe functie moet direct kunnen samenwerken met bestaande databronnen en projecten.**

Stel dat we over vijf jaar een volledig nieuwe functie ontwikkelen voor het berekenen van de milieubelasting van een ontwerp.

Dan moet die functie gebruik kunnen maken van alle relevante informatie die we al hebben over materialen, hoeveelheden, grondverzet, transport, ontwerpvarianten en bestaande objecten.

We moeten daarvoor geen aparte integratie hoeven bouwen met iedere databron, ieder land en ieder bestaand onderdeel van de applicatie.

Uiteraard kan een nieuwe functie aanvullende gegevens nodig hebben. Dan vragen we uitsluitend om de informatie die daadwerkelijk ontbreekt.

## 6. De beste gebruikerservaring in de sector

Een nieuwe gebruiker moet snel begrijpen hoe het programma werkt. Een ervaren civieltechnisch ontwerper moet er uitzonderlijk efficiënt mee kunnen werken.

Civil 3D is onze belangrijkste referentie. Uiteindelijk moet iedere Civil 3D-gebruiker kunnen overstappen zonder functionaliteit te verliezen.

Tegelijkertijd willen we iedere bestaande werkwijze kritisch beoordelen.

- Kunnen we handelingen wegnemen?
- Kunnen we fouten voorkomen?
- Kunnen we informatie automatisch beschikbaar maken?
- Kunnen we ingewikkelde werkzaamheden begrijpelijker maken?
- Kunnen we de gebruiker sneller een beter resultaat laten bereiken?
- Kunnen we de gebruiker meer vrijheid en controle geven?

We mogen vertrouwde vaktermen, commando's en bedieningsprincipes gebruiken. Waar bestaande software omslachtig werkt, hebben wij de vrijheid om het fundamenteel beter te doen.

## 7. De gebruiker houdt controle over zijn project

De applicatie moet maximaal ondersteunen en automatiseren, terwijl de gebruiker altijd kan begrijpen wat er gebeurt.

Daarom moet de gebruiker de volgende gegevens en situaties uit elkaar kunnen houden.

- De oorspronkelijke brongegevens.
- De daadwerkelijk ingemeten of gecorrigeerde bestaande situatie.
- Verschillende ontwerpvarianten.
- Eerdere versies van een ontwerp.
- Officieel afgegeven tekeningen en bestanden.
- De uiteindelijk gerealiseerde situatie.

Bij nieuwe gegevens moet de gebruiker vooraf kunnen zien wat de gevolgen zijn voor zijn ontwerpen, berekeningen, hoeveelheden en tekeningen. Hij bepaalt wat wordt bijgewerkt en kan eerdere keuzes herstellen.

Een automatisch proces mag nooit ongemerkt het werk van de gebruiker tenietdoen.

## 8. Professionele nauwkeurigheid en betrouwbaarheid

De gebruiker moet de resultaten kunnen vertrouwen.

Een ontbrekende hoogte mag bijvoorbeeld nooit ongemerkt veranderen in een gemeten hoogte. Een buitenlandse leiding mag niet uit een doorsnede verdwijnen omdat zij een andere laagnaam heeft. Een object dat op vijf tekenbladen verschijnt, mag daardoor niet vijf keer worden besteld.

We moeten altijd kunnen achterhalen waar belangrijke gegevens en berekeningen vandaan komen, welke aannames zijn gedaan en welke onzekerheden er nog zijn.

Dit geldt voor de volledige route van het binnenhalen van gegevens tot het opleveren van een project.

## 9. Snelheid en schaal

De applicatie moet uiteindelijk prettig blijven werken bij projecten met honderdduizenden objecten en grote hoeveelheden geografische informatie.

We bouwen eerst een correcte, volledige oplossing. Vervolgens meten we waar de knelpunten zitten en optimaliseren we gericht.

Bij het ontwerpen van de architectuur houden we vanaf het begin rekening met die toekomstige schaal, zodat we onszelf later niet vastzetten.

Ook het ontwikkelen zelf moet efficiënt blijven. De automatische controles bij een gewone wijziging zijn bij voorkeur binnen tien minuten klaar. Uitgebreide controles kunnen afzonderlijk plaatsvinden.

## 10. Geen halfslachtige oplossingen

We zijn bereid om bestaande onderdelen grondig te herzien of volledig te herschrijven wanneer dat aantoonbaar een betere basis oplevert.

Dat een bepaalde aanpak al bestaat, is op zichzelf geen reden om die te behouden.

We willen problemen bij de oorzaak oplossen. Iedere tijdelijke uitzondering die we vandaag toevoegen, kan ons in de toekomst opnieuw tijd en geld kosten.

Ondertussen moeten gebruikers gewoon kunnen blijven werken. De samenwerking met Open CAD Studio, bestaande tekeningen, huidige functionaliteit en reguliere releases moeten behouden blijven tijdens de overgang.

---

## De uiteindelijke maatstaf

Dit is onze opdracht aan iedereen die aan Open Infra Studio werkt, nu en in de toekomst.

> **Bouw de beste civieltechnische ontwerpsoftware ter wereld, met een architectuur die net zo ambitieus is als het product zelf.**
>
> Zorg dat alle onderdelen volledig samenwerken, dat de applicatie wereldwijd bruikbaar is en dat nieuwe gegevens, technieken en functionaliteit zo eenvoudig mogelijk geïntegreerd kunnen worden.
>
> Ontwerp iedere oplossing met aandacht voor de gebruiker van vandaag, de ontwikkelaar van morgen en de mogelijkheden die we over tien jaar nog willen kunnen toevoegen.
>
> Investeer nu in fundamentele kwaliteit wanneer dat ons later tijd, geld en beperkingen bespaart. Wees bereid bestaande keuzes opnieuw te beoordelen. Kies voor eenvoud waar dat kan en voor grondigheid waar dat nodig is.
>
> **Iedere uitbreiding moet het geheel sterker maken en de basis voor toekomstige uitbreidingen verbeteren.**
