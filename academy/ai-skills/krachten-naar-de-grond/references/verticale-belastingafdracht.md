# Verticale belastingafdracht

Bron: https://open-aec.com/wiki/verticale-belastingafdracht/ (bijgewerkt 2026-12-21)

## Wat is verticale belastingafdracht?

Alles in een gebouw weegt iets: de vloeren, de wanden, het dak, de mensen en de meubels, de sneeuw op het dak. Dat gewicht moet ergens heen. De **verticale belastingafdracht** is de route die het gewicht aflegt, van de plek waar het aangrijpt tot in de grond.

Je onderscheidt twee soorten belasting:

- **Blijvende belasting** (g): het eigen gewicht van de constructie, plus alles wat er altijd is, zoals afwerkvloeren, plafonds, installaties, dakbedekking en lichte scheidingswanden.
- **Veranderlijke belasting** (q): wat komt en gaat, zoals personen en inrichting, sneeuw, regenwater op het dak en onderhoud.

Houd die twee in je hele berekening gescheiden. Ze krijgen verschillende belastingfactoren, en de fundering wordt vaak beoordeeld op een andere combinatie dan een vloer.

De basisregel is eenvoudig: **volg de last**. Elk onderdeel geeft zijn belasting door aan het onderdeel waar het op rust. Als je die keten zonder onderbreking kunt volgen tot in de grond, klopt de verticale afdracht. Zit er ergens een gat in, dan heb je een probleem gevonden.

## De route van dak tot grond

1. **Dak en vloeren** dragen de belasting op hun oppervlak. Ze overspannen tussen hun steunpunten.
2. **Balken en lateien** vangen vloeren op waar geen wand staat, en overbruggen openingen.
3. **Wanden en kolommen** brengen de belasting verticaal omlaag, verdieping voor verdieping. Onderin is de kracht het grootst.
4. **De fundering** verdeelt de kracht: een strook of plaat spreidt hem over de grond, een funderingsbalk brengt hem naar de palen.
5. **De grond** neemt het uiteindelijk op, direct onder een fundering op staal of via de palen in een draagkrachtige laag.

Merk op dat de middenwand de meeste belasting krijgt. Hij draagt de vloeren aan beide kanten. De buitenwanden dragen maar aan één kant. Ook dat lees je direct af als je de last volgt.

## Eenzijdig en tweezijdig dragende vloeren

Hoe een vloer zijn last afgeeft, hangt af van de manier waarop hij is opgelegd en van het vloertype.

### Eenzijdig dragend

Een eenzijdig dragende vloer overspant in één richting, van steunpunt naar steunpunt. Kanaalplaten, houten balklagen, staalplaatbetonvloeren en de meeste systeemvloeren werken zo. Ze zijn gemaakt om in één richting te dragen, ook als er aan vier kanten een wand staat.

Wat een wand krijgt, reken je met de **belastingbreedte**: de helft van de overspanning aan de ene kant plus de helft aan de andere kant. Een middenwand met aan beide kanten een vloer van 5,4 m heeft een belastingbreedte van 2,7 + 2,7 = 5,4 m. Loopt de vloer als één doorgaand geheel over de middenwand heen, dan krijgt die middenwand meer, bij twee gelijke velden ongeveer 1,25 keer zoveel. Kanaalplaten liggen meestal als losse velden op de wand en gedragen zich dan als twee aparte velden.

De wanden evenwijdig aan de overspanning krijgen vrijwel niets van de vloer. Ze dragen alleen hun eigen gewicht en wat erop staat. Dat zijn vaak precies de gevels met veel openingen, en de kopgevels die je voor de [stabiliteit](https://open-aec.com/wiki/stabiliteit/) nodig hebt. Weinig verticale belasting is voor een stabiliteitswand overigens nadelig: er is minder gewicht om trekkrachten tegen te houden.

### Tweezijdig dragend

Een in het werk gestorte betonvloer die aan vier kanten is opgelegd, draagt in twee richtingen. De korte richting is stijver en krijgt het meeste. Is de lange zijde meer dan ongeveer twee keer de korte, dan gedraagt hij zich in de praktijk als eenzijdig dragend in de korte richting.

Voor de lastafdracht naar de wanden gebruik je de verdeling uit de figuur: driehoeken naar de korte zijden, trapezia naar de lange. Een betonvloer op losse kolommen, zonder balken, is een speciaal geval: de vloer draagt naar de kolommen en daar komt de pons-toets bij.

## Een lastafdracht per verdieping

Om de belasting op de fundering te vinden maak je een **lastafdracht**, ook wel lastendaling genoemd. Je begint bovenaan en telt naar beneden op. Per verdieping komt er het eigen gewicht van de wand bij en de belasting van de vloer die erop rust.

Een voorbeeld: een dragende middenwand van kalkzandsteen in een woning met drie bouwlagen. Aan beide kanten ligt een vloer van 5,4 m, opgelegd als losse velden. De waarden zijn aangenomen voor dit voorbeeld; in een echt project haal je ze uit het hoofdstuk belastingen van je rapport.

- Vloer: g = 4,0 kN/m², q = 1,75 kN/m². Dak: g = 4,5 kN/m², q = 1,0 kN/m² (aangenomen).
- Belastingbreedte: 5,4 m.
- Wand: 150 mm kalkzandsteen, 2,7 m hoog per verdieping, ongeveer 7,7 kN/m per verdieping.

| niveau | wat komt erbij | g erbij | q erbij | Σ g | Σ q |
| --- | --- | --- | --- | --- | --- |
| dak | dak, 4,5 × 5,4 en 1,0 × 5,4 | 24,3 | 5,4 | 24,3 | 5,4 |
| 2e verdieping | wand | 7,7 | – | 32,0 | 5,4 |
|  | vloer, 4,0 × 5,4 en 1,75 × 5,4 | 21,6 | 9,45 | 53,6 | 14,85 |
| 1e verdieping | wand | 7,7 | – | 61,3 | 14,85 |
|  | vloer | 21,6 | 9,45 | 82,9 | 24,3 |
| begane grond | wand | 7,7 | – | 90,6 | 24,3 |
| op de funderingsbalk, karakteristiek (kN/m) |  |  |  | 90,6 | 24,3 |

Daarna combineer je g en q met de belastingfactoren uit de uitgangspunten van je rapport. Met de totalen per meter wand toets je de wand onderin en bereken je de funderingsbalk en de palen. De begane grondvloer draagt meestal rechtstreeks af op de funderingsbalken en komt er daar nog bij.

#### Tips voor een lastafdracht die klopt

- Houd g en q gescheiden tot de laatste stap.
- Geef elke wand, kolom en ligger een code die ook op de tekening staat, zodat de lezer de route kan volgen.
- Schrijf bij elk getal waar het vandaan komt: oppervlak maal belasting, of de reactie uit een berekening elders in het rapport.
- Voor veranderlijke belasting over meerdere verdiepingen staat de Eurocode onder voorwaarden een reductie toe. Gebruik die alleen als je weet wanneer het mag, en vermeld het.
- Doe een controle: de som van alle reacties op de fundering moet gelijk zijn aan het totale gewicht van het gebouw plus de totale veranderlijke belasting.

## Voorbeelden per bouwsysteem

### Kanaalplaatvloer op metselwerk of kalkzandsteen

Kanaalplaten zijn eenzijdig dragend. Ze liggen op de dragende wanden, meestal de woningscheidende wanden, met een opleglengte volgens de leverancier. De wanden brengen de last naar de funderingsbalk. Let op de **oplegging**: de druk direct onder de plaat is hoog, en een wand met een opening of een smalle penant vlak onder de oplegging verdient een eigen toets. De leverancier van de vloer levert de berekening van de platen zelf; jij levert de belasting en controleert de opleggingen en de wanden.

### Massief hout (CLT)

CLT-vloeren kunnen in één of in twee richtingen dragen, afhankelijk van de opbouw van de lagen en de oplegging. Meestal worden ze als eenzijdig dragend gerekend, op CLT-wanden of op houten of stalen liggers. Bij hout is **druk loodrecht op de vezel** een aandachtspunt: waar een wand op een vloer staat, wordt het hout van de vloer samengedrukt. Bij gebouwen met meerdere lagen telt dat op, en het hout krimpt en kruipt ook in de tijd. Het eigen gewicht is laag, en daardoor wegen de veranderlijke belasting en trillingen relatief zwaar.

### In het werk gestort beton

Een gestorte vloer is doorgaand over de steunpunten en kan in twee richtingen dragen. Dat geeft een gunstigere verdeling, maar je moet hem wel zo rekenen: met de verdeling over de randen en de grotere reactie op middensteunpunten. Wanden en kolommen van beton nemen grote lasten op, en een vloer op kolommen vraagt een pons-toets rond de kolom.

### Houten balklaag

Houten vloerbalken liggen meestal om de 400 tot 600 mm en dragen eenzijdig. Ze liggen op muren, in balkdragers of op een stalen of houten ligger. Per balk is de belastingbreedte de hart-op-hartafstand. Bij een raveling, een opening voor een trap, vangt een raveelbalk de onderbroken balken op en geeft hij zijn last door aan de balken ernaast. Die worden dus zwaarder belast.

### Stalen liggers op kolommen

In een staalskelet dragen de vloeren af op **secundaire liggers**, die op **hoofdliggers**, die op **kolommen**. Elke stap geeft de reacties door als puntlast op het volgende onderdeel. Volg de reacties nauwkeurig: een kolom in het midden van het stramien krijgt vier keer zoveel vloer als een hoekkolom. Onderin staat de kolom op een voetplaat op een poer, die de puntlast naar de palen brengt.

## Opvangconstructies en puntlasten

Idealiter staan wanden en kolommen recht boven elkaar. Dan gaat de last in een rechte lijn naar beneden. In de praktijk gebeurt dat niet altijd: op de begane grond wil men een open ruimte, of een bovenwand staat net naast de wand eronder. Dan heb je een **opvangconstructie** nodig.

Een opvangconstructie is altijd een zwaar en belangrijk onderdeel. Er rust soms de last van een aantal verdiepingen op. Let op drie dingen:

- **Sterkte**: de ligger krijgt een groot moment en een grote dwarskracht. De kolommen eronder krijgen er een flinke puntlast bij.
- **Doorbuiging**: zakt de opvangligger door, dan zakt alles erboven mee. Wanden en gevels erboven kunnen scheuren. Stel strenge eisen aan de doorbuiging.
- **Gevolgen bij bezwijken**: valt de opvangligger uit, dan valt meer weg dan alleen die ligger. Denk aan robuustheid.

Ook zonder opvangligger heb je overal **puntlasten**: een stalen ligger die op een metselwerkwand ligt, een kolom op een vloer, een latei boven een kozijn. Direct onder zo'n oplegging is de druk hoog. Controleer de oplegdruk en gebruik zo nodig een oplegplaat of een betonnen oplegblok om de last te spreiden. Een latei boven een opening geeft zijn last aan de penanten naast de opening; die penanten krijgen daardoor meer dan de rest van de wand.

## Naar de grond

De laatste stap is de fundering. In grote delen van Nederland is de bovenste grond slap en staat een gebouw op **palen**. De wanden staan dan op **funderingsbalken** die de lijnlast van de wand naar de palen brengen. Elke paal krijgt de last van een stuk balk; onder zwaar belaste plekken, zoals de einden van een opvangligger, staan de palen dichter op elkaar.

Waar de grond draagkrachtig genoeg is, kan een **fundering op staal**: een strook of plaat direct op de grond. Dan spreidt de fundering de last over een groter grondoppervlak, zodat de grond het kan dragen.

De funderingsadviseur of geotechnisch adviseur heeft van jou de belastingen per paal of per strekkende meter nodig. Geef die duidelijk op: karakteristiek, met g en q apart, en zeg welke combinaties gelden. Zo kan de adviseur het draagvermogen en de zettingen controleren.

## Hoe beschrijf je het in het rapport?

In het hoofdstuk over de constructie beschrijf je de verticale afdracht in gewone taal. De lezer moet het gebouw voor zich zien. Noem:

- het **vloertype** per verdieping en de overspanningsrichting;
- welke **wanden, liggers en kolommen dragend** zijn;
- bijzonderheden zoals **opvangconstructies**, raveelingen en zware puntlasten;
- het **funderingstype** en wie de fundering berekent.

#### Voorbeeldtekst

De verdiepingsvloeren en het dak bestaan uit kanaalplaten van 200 mm, die overspannen van woningscheidende wand naar woningscheidende wand. Deze wanden van kalkzandsteen brengen de belasting naar de funderingsbalken. De gevels evenwijdig aan de overspanning dragen alleen hun eigen gewicht. Boven de pui in de achtergevel ligt een stalen latei (L1) die zijn last afgeeft aan de penanten naast de pui. De funderingsbalken liggen op prefab betonpalen. De paalbelastingen staan in bijlage B.

Bij de berekeningen in het rapport volgt de lastafdracht dezelfde route als de beschrijving: van boven naar beneden, met per element een verwijzing naar de tekening. Op de **tekening** staan de overspanningspijlen van de vloeren, de codes van de liggers en kolommen en de dragende wanden. Zie ook de cursus [Constructietekeningen](https://open-aec.com/academy/constructietekeningen/).

## Veelgemaakte fouten

- **Een gat in de route.** Een ligger die nergens op ligt, een kolom die op een vloer staat zonder dat de vloer dat kan dragen, of een wand die op de begane grond ontbreekt.
- **De verkeerde overspanningsrichting.** De belasting van een kanaalplaatvloer toegekend aan de gevel die er evenwijdig aan loopt.
- **De middenwand onderschat.** Vergeten dat een middenwand van twee kanten belasting krijgt, of dat een doorgaande vloer daar meer afgeeft.
- **Eigen gewicht van wanden vergeten**, vooral bij zware materialen en hoge gebouwen.
- **Puntlasten niet doorgerekend.** De reactie van een ligger valt als puntlast op de wand eronder, maar die wand wordt alleen voor de gelijkmatige last getoetst.
- **Doorbuiging van opvangconstructies onderschat**, met scheuren in de wanden erboven als gevolg.
- **Bij een verbouwing de bestaande route niet gecheckt.** Een nieuwe last op een oude vloer of wand moet ook via de bestaande constructie naar de bestaande fundering. Die moet het kunnen dragen.
