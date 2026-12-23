# Vervormingseisen

Bron: https://open-aec.com/wiki/vervormingseisen/ (bijgewerkt 2026-12-21)

## Waarom vervorming ertoe doet

Elke constructie vervormt onder belasting. Een balk buigt door, een gebouw buigt een beetje opzij in de wind. Dat is niet erg, zolang het binnen grenzen blijft. Bij de sterkte kijk je of iets bezwijkt. Bij de vervorming kijk je of het gebouw **goed blijft werken**. Dat heet de **bruikbaarheidsgrenstoestand** (BGT).

Te veel vervorming geeft problemen zoals:

- **Schade aan wat op of onder de constructie zit.** Scheuren in metselwerk en kalkzandsteen, losse tegels, gescheurde stucplafonds.
- **Dingen die niet meer werken.** Deuren en schuifpuien die klemmen, glas dat breekt omdat het kozijn wordt ingedrukt.
- **Water op het dak.** Een plat dak dat doorbuigt, vangt water. Dat water maakt het dak zwaarder, het dak buigt verder door, en zo verder. Zie ook de regenwateraccumulatie in [les 6 van de cursus](https://open-aec.com/academy/rekenrapport/#les-6).
- **Een slecht gevoel.** Een vloer die zichtbaar doorhangt, of een gebouw dat merkbaar beweegt. Mensen vertrouwen het dan niet meer, ook als het veilig is.

Een balk die net sterk genoeg is, is vaak te slap. Zeker bij hout en staal is de doorbuiging daarom regelmatig de toets die het profiel bepaalt. Reken dus altijd allebei.

## Bijkomende en uiteindelijke doorbuiging

De doorbuiging van een balk ontstaat niet in één keer. NEN-EN 1990 deelt hem op in stukjes (bijlage A1, figuur A1.1). In Nederland gebruik je die stukjes om twee grootheden te maken: **u_bij** en **u_eind**. In de Eurocode heten de doorbuigingen w; in Nederlandse rapporten zie je vaak u. Het gaat om hetzelfde.

- **w_c**: de zeeg. Een balk die je bewust iets bol maakt, zodat hij na belasten recht hangt. Meestal is er geen zeeg en is w_c = 0.
- **w_1**: de directe doorbuiging door de blijvende belasting, zoals het eigen gewicht en de afwerking.
- **w_2**: het deel dat er in de loop van de tijd bij komt door die blijvende belasting. Dat is **kruip**.
- **w_3**: de doorbuiging door de veranderlijke belasting, zoals mensen, meubels en sneeuw.

### u_bij: wat de afbouw merkt

De **bijkomende doorbuiging** u_bij is de doorbuiging die optreedt *nadat* de afbouw is aangebracht: wanden, tegels, plafonds, kozijnen. Het directe deel w_1 is dan al gebeurd. De aannemer metselt of stelt de afbouw op een balk die al doorgebogen is, en werkt die doorbuiging weg. Wat daarna nog komt, w_2 en w_3, moet de afbouw volgen. Daarom zegt u_bij iets over **schade**.

### u_eind: wat je ziet

De **uiteindelijke doorbuiging** u_eind is de totale doorbuiging aan het einde van de levensduur, ten opzichte van de lijn tussen de steunpunten. Een eventuele zeeg trek je eraf. Deze zegt iets over het **uiterlijk** en over de werking, zoals water dat op een dak blijft staan.

#### Let op bij verbouw

‘Nadat de afbouw er is’ hangt af van de volgorde van bouwen. Bij nieuwbouw metsel je een gevel op een ligger die al doorgebogen is. Bij een verbouw schuif je een ligger onder een gevel die er al staat en hard is. Haal je daarna de stempels weg, dan buigt de ligger door onder het gewicht van dat bestaande metselwerk, en het metselwerk moet die beweging volgen. Bij een nieuwe opening in een bestaande muur reken je dus de **hele** doorbuiging als bijkomend: ook w_1.

## Kruip: doorbuiging die blijft groeien

Hout en beton buigen onder een blijvende belasting langzaam verder door, jaren lang. Dat heet kruip. Staal kruipt bij normale temperaturen niet. Hoe je kruip meeneemt, verschilt per materiaal.

### Hout: k_def

NEN-EN 1995-1-1 werkt met de factor **k_def** (artikel 2.2.3, waarden in tabel 3.2). Je rekent eerst de directe doorbuiging u_inst uit, met de gewone elasticiteitsmodulus. De uiteindelijke doorbuiging is dan:

- voor de blijvende belasting: u_fin,G = u_inst,G · (1 + k_def);
- voor de veranderlijke belasting: u_fin,Q = u_inst,Q · (1 + ψ_2 · k_def).

Bij de veranderlijke belasting kruipt alleen het deel dat lang aanwezig is, en dat is ψ_2 keer de belasting. Bij een woonvloer is ψ_2 = 0,3. Bij een dak dat niet betreden wordt en bij sneeuw is ψ_2 in Nederland 0, dus daar kruipt de veranderlijke belasting niet.

k_def hangt af van de **klimaatklasse**: hoe vochtig het hout wordt. Voor massief hout is k_def 0,6 in klimaatklasse 1 (binnen, verwarmd), 0,8 in klasse 2 (overdekt, onverwarmd) en 2,0 in klasse 3 (buiten, nat). In klimaatklasse 3 wordt de kruip dus groter dan de directe doorbuiging zelf. Voor plaatmateriaal zoals multiplex en OSB is k_def hoger dan voor massief hout.

### Beton: kruipcoëfficiënt φ

Voor beton gebruik je de **kruipcoëfficiënt φ**. Een eenvoudige manier is rekenen met een verlaagde elasticiteitsmodulus: E_c,eff = E_cm / (1 + φ) (NEN-EN 1992-1-1, artikel 7.4.3). Voor een binnenvloer die vroeg belast wordt, ligt φ vaak in de orde van 2 tot 3. De doorbuiging door de blijvende belasting wordt dan op termijn drie tot vier keer zo groot als direct na het ontkisten. Daarbovenop komen **scheurvorming**, die de stijfheid verder verlaagt, en **krimp**. Een betonvloer met de hand op doorbuiging rekenen is daarom bewerkelijk. Voor gewone vloeren mag je in plaats daarvan de slankheid (overspanning gedeeld door nuttige hoogte) toetsen aan de grenzen in artikel 7.4.2.

### Staal en metselwerk

Staal kruipt niet: u_fin = u_inst. Maar let op wat er op de stalen ligger staat. Metselwerk, beton en hout daarop kunnen zelf wel kruipen en krimpen. En bij een staal-betonvloer kruipt het beton, dus daar telt kruip wel.

## De grenswaarden en waar ze vandaan komen

NEN-EN 1990 zelf geeft geen getallen. Volgens bijlage A1 (artikel A1.4.2) spreek je de eisen per project af met de opdrachtgever, en mag een land ze in zijn nationale bijlage vastleggen. Nederland doet dat: de **Nederlandse nationale bijlage bij NEN-EN 1990** geeft bij artikel A1.4.3 grenswaarden voor de doorbuiging van vloeren en daken en voor de horizontale verplaatsing van gebouwen. De getallen zijn grotendeels overgenomen uit de oude Nederlandse norm NEN 6702 (TGB 1990). De Eurocodes voor beton, staal en hout noemen ook grenswaarden, maar in Nederland ga je uit van de nationale bijlage bij NEN-EN 1990.

De waarden die je in Nederlandse rapporten het vaakst ziet, en die ook in het voorbeeldrapport staan:

| Onderdeel | u_bij | u_eind |
| --- | --- | --- |
| Daken | 0,004 · l_rep | 0,004 · l_rep |
| Vloeren | 0,003 · l_rep | 0,004 · l_rep |
| Vloeren en liggers die steenachtige (scheurgevoelige) wanden dragen | 0,002 · l_rep | 0,004 · l_rep |

Ter vergelijking: 0,004 · l is l/250, 0,003 · l is ongeveer l/333 en 0,002 · l is l/500. Bij een overspanning van 5 m mag een vloer met steenachtige wanden dus 10 mm bijkomend doorbuigen.

Voor de **horizontale verplaatsing** van het gebouw, onder wind, gelden in dezelfde nationale bijlage deze grenzen, met h de hoogte van de bouwlaag en H de hoogte van het hele gebouw:

| Gebouw | Grens |
| --- | --- |
| Eén bouwlaag, industriegebouw (hal) | h/150 |
| Eén bouwlaag, overige gebouwen | h/300 |
| Meer bouwlagen, per bouwlaag | h/300 |
| Meer bouwlagen, het hele gebouw | H/500 |

Het voorbeeldrapport noemt ook een eis voor de horizontale verplaatsing van een **afscheiding** van minder dan 20 mm. Meestal bedoelt men daarmee een vloerafscheiding, zoals een balustrade of hekwerk, onder de horizontale belasting op de leuning. Die 20 mm is in het voorbeeld een afspraak van het bureau. Wij hebben hem niet in de nationale bijlage teruggevonden. Gebruik je zo'n eis, schrijf dan op wat je met ‘afscheiding’ bedoelt en waar de eis vandaan komt.

#### Controleer je eigen exemplaar

Normen worden aangepast. Kijk in de versie van de nationale bijlage die in je project geldt (het Bbl en de projectafspraken bepalen welke) welke waarden er precies staan, en of er naast de verhouding ook een maximum in millimeters geldt. Sommige bureaus hanteren bijvoorbeeld een maximum voor vloeren met scheurgevoelige wanden. Neem geen getallen over uit een oud sjabloon zonder ze na te lopen.

## Welke belastingcombinatie voor welke toets?

Voor de bruikbaarheid gebruik je geen belastingfactoren: alle γ zijn 1,0. Wel kies je de combinatie die past bij wat je wilt voorkomen (NEN-EN 1990, artikel 6.5.3 en A1.4.1):

- **Karakteristieke combinatie** (vergelijking 6.14b): G + Q_1 + ψ_0 · Q_overige. Voor gevolgen die **niet terug te draaien** zijn, zoals een scheur in een wand. Die combinatie gebruik je voor het deel w_3 in u_bij, en voor de horizontale verplaatsing.
- **Frequente combinatie** (6.15b): voor gevolgen die terug te draaien zijn, zoals een deur die even klemt. In Nederlandse woning- en utiliteitsbouw zie je hem weinig.
- **Quasi-blijvende combinatie** (6.16b): G + ψ_2 · Q. Voor **langeduureffecten** en het uiterlijk: daarmee reken je de kruip, dus het deel w_2.

In de praktijk komt het hierop neer:

- u_bij = de kruip door de quasi-blijvende belasting G + ψ_2 · Q, plus de directe doorbuiging door de veranderlijke belasting Q (karakteristiek);
- u_eind = de directe doorbuiging door G, plus alles van u_bij, min een eventuele zeeg.

Zo staat het ook in de cursus: voor de doorbuiging gebruik je 6.14b of 6.16b, afhankelijk van wat je toetst.

## Uitkragingen: l_rep = 2 · l

De grenswaarden staan als factor maal **l_rep**, de representatieve lengte. Bij een balk op twee steunpunten of een doorgaande balk is dat de overspanning tussen de steunpunten. Bij een **uitkraging**, zoals een balkon of een overstek, is l_rep twee keer de lengte van de uitkraging.

Waarom twee keer? Een uitkraging gedraagt zich als de helft van een balk op twee steunpunten die twee keer zo lang is: het ingeklemde einde is het midden van die balk. Als je de uitkraging met zijn eigen lengte zou toetsen, zou je hem veel te veel doorbuiging toestaan.

Voorbeeld: een balkon kraagt 1,5 m uit en draagt een gemetselde borstwering. Dan is l_rep = 3,0 m en mag het uiteinde 0,002 · 3000 = 6 mm bijkomend doorbuigen.

## Strengere eisen afspreken

De grenswaarden uit de nationale bijlage zijn een ondergrens voor gewone situaties. Ze garanderen niet dat elke afwerking het houdt. Soms is een strengere eis nodig. Spreek die af met de opdrachtgever en de architect, en zet hem in de uitgangspunten. Voorbeelden:

- **Schuifpuien en grote glaspuien** onder een ligger. Een pui kan maar een paar millimeter beweging opnemen voordat hij klemt. Vraag de leverancier hoeveel, en toets de ligger daaraan.
- **Grote tegels en natuursteen** op een houten of stalen vloer.
- **Gevoelige installaties**, zoals een lift, een kraanbaan of apparatuur die waterpas moet staan.
- **Glazen balustrades en gevels** met strakke voegen.
- **Platte daken met weinig afschot**, waar doorbuiging water vasthoudt.

Andersom kan ook: bij een schuur of een eenvoudige overkapping kun je met de opdrachtgever een minder strenge eis afspreken. Schrijf dan in het rapport dat het een afspraak is, en met wie.

## Zo toets je de vervorming

1. **Kies per onderdeel de eis.** Dak, vloer of vloer met steenachtige wanden? Draagt het een pui? Is het een uitkraging (l_rep = 2 · l)? Gelden er afspraken met de opdrachtgever?
2. **Bepaal de volgorde van bouwen.** Wat staat er al op de constructie voordat de afbouw komt? Bij verbouw onder bestaand metselwerk telt alles mee.
3. **Reken de directe doorbuigingen** apart uit voor de blijvende belasting en voor elke veranderlijke belasting, met γ = 1,0.
4. **Voeg de kruip toe**: k_def voor hout, φ voor beton, niets voor staal.
5. **Stel u_bij en u_eind samen** en vergelijk ze met de eisen. De unity check is de doorbuiging gedeeld door de grenswaarde.
6. **Controleer de horizontale verplaatsing** van het gebouw onder wind, als onderdeel van de [stabiliteit](https://open-aec.com/wiki/stabiliteit/).

## Uitgewerkt voorbeeld: Aanbouw Lindelaan 14

Het verzonnen project uit de cursus: een aanbouw van één bouwlaag aan een tussenwoning uit 1994. Er zijn twee onderdelen met een doorbuigingstoets: de houten balklaag van het platte dak en de stalen ligger boven de nieuwe opening in de achtergevel.

### Houten dakbalken 71x221 hoh 610, overspanning 3,0 m

- Hout C24: E_0,mean = 11 000 N/mm². I = 71 · 221³ / 12 = 63,9 · 10^6 mm⁴.
- Belasting per balk (belastingbreedte 0,61 m): blijvend G = 0,50 kN/m² · 0,61 = 0,31 kN/m; veranderlijk: de sneeuwophoping tegen de gevel, 1,61 kN/m² aan de gevel. Voor de doorbuiging rekenen we die veilig over de hele balk: Q = 1,61 kN/m² · 0,61 = 0,98 kN/m. De dakbelasting (1,0 kN/m²) en de sneeuw tellen niet samen; voor de doorbuiging is de ophoping hier groter.
- Directe doorbuiging met 5 · q · l⁴ / (384 · E · I): per kN/m is dat 1,50 mm. Dus u_inst,G = 0,46 mm en u_inst,Q = 1,47 mm. De vervorming door dwarskracht laten we hier weg; die is bij deze slankheid klein.
- Kruip: een warm dak (isolatie boven het dakbeschot) valt in klimaatklasse 1, dus k_def = 0,6. Voor sneeuw is ψ_2 = 0.
- u_bij = 0,6 · 0,46 + 1,47 = **1,7 mm**. Eis dak: 0,004 · 3000 = 12 mm. UC = 0,15.
- u_eind = 1,6 · 0,46 + 1,47 = **2,2 mm**. Eis: 12 mm. UC = 0,18.

Ruim voldoende. Deze balken zijn gekozen om andere redenen (een gangbare maat, ruimte voor isolatie, de oplegging). Dat mag; schrijf het er dan bij.

### Stalen ligger HEA 220 in de achtergevel, overspanning 5,3 m

- HEA 220, S235: I_y = 5410 · 10⁴ mm⁴, E = 210 000 N/mm².
- Belasting (uit het voorbeeldrapport): blijvend G = 6,4 kN/m (gevel boven de opening, dak van de aanbouw, eigen gewicht); veranderlijk Q = 2,2 kN/m (sneeuwophoping tegen de woning).
- Directe doorbuiging per kN/m: 5 · 5300⁴ / (384 · 210 000 · 5410 · 10⁴) = 0,90 mm. Dus u_G = 5,8 mm en u_Q = 2,0 mm. Staal kruipt niet.
- Op de ligger staat **bestaand metselwerk**. Volgens de waarschuwing hierboven is de hele doorbuiging bijkomend: u_bij = 5,8 + 2,0 = **7,8 mm**.
- Eis ligger onder steenachtige wand: 0,002 · 5300 = 10,6 mm. UC = 0,73.
- u_eind = 7,8 mm. Eis: 0,004 · 5300 = 21,2 mm. UC = 0,37.

Hier is de doorbuiging de toets die bepaalt (de sterkte geeft UC = 0,26). Een HEA 200 (I_y = 3692 · 10⁴ mm⁴, 1,33 mm per kN/m) had met alleen de dakbelasting van 1,5 kN/m nog net voldaan: 10,3 mm, UC = 0,98. Met de sneeuwophoping van 2,2 kN/m wordt het 11,3 mm, UC ≈ 1,06: dat voldoet niet. Daarom is het een HEA 220 geworden. Les: een ophoping tegen een hogere gevel kan een krappe ligger net over de grens duwen. Komt er een schuifpui onder de ligger, dan kan ook 7,8 mm nog te veel zijn en heb je een zwaarder profiel nodig (een HEB 220 of een HEA 260). Overleg met de architect en de puienleverancier voordat je de ligger vastlegt. En zie hoe groot het verschil is met nieuwbouw: daar zou alleen de 2,0 mm van de veranderlijke belasting bijkomend zijn.

### Horizontale verplaatsing

De aanbouw heeft één bouwlaag van 3,0 m en is geen industriegebouw. De grens is h/300 = 10 mm. De zijwanden en het dakbeschot zorgen voor de stabiliteit en zijn in hun eigen vlak stijf. Bij een aanbouw als deze blijft de verplaatsing daardoor klein. Reken het na als de zijwanden veel openingen hebben.

## Wat schrijf je in het rapport?

In hoofdstuk 4, de uitgangspunten, zet je een tabel met de eisen die je in dit project gebruikt, met de bron. Bij elk onderdeel in de berekeningen noem je de eis, de berekende doorbuiging en de unity check.

#### Voorbeeldtekst · 4.8 Vervormingen en horizontale verplaatsingen

De vervormingseisen zijn ontleend aan de Nederlandse nationale bijlage bij NEN-EN 1990, artikel A1.4.3. Daken: u_bij ≤ 0,004 l_rep en u_eind ≤ 0,004 l_rep. Vloeren: u_bij ≤ 0,003 l_rep en u_eind ≤ 0,004 l_rep. Vloeren en liggers die steenachtige wanden dragen: u_bij ≤ 0,002 l_rep. Bij uitkragingen is l_rep twee maal de lengte van de uitkraging. De ligger boven de nieuwe opening in de bestaande achtergevel wordt getoetst met de volledige doorbuiging als bijkomende doorbuiging, omdat het metselwerk al aanwezig is. Horizontale verplaatsing van het bouwwerk: h/300. Strengere eisen van leveranciers van puien zijn niet bekend; deze worden vóór uitvoering bij de constructeur aangeleverd.

#### Voorbeeld van een conclusie bij een onderdeel

Doorbuiging (karakteristiek, volledige doorbuiging bijkomend): u_bij = 7,8 mm ≤ 0,002 · 5300 = 10,6 mm. UC = 0,73.

## Veelgemaakte fouten

- **Alleen de sterkte toetsen.** Bij hout en staal is de doorbuiging vaak maatgevend.
- **Belastingfactoren gebruiken in de doorbuiging.** In de bruikbaarheidsgrenstoestand zijn alle γ gelijk aan 1,0.
- **Kruip vergeten** bij hout en beton, of de verkeerde klimaatklasse kiezen voor hout buiten of in een koude kruipruimte.
- **Bij een verbouw alleen de veranderlijke belasting als bijkomend rekenen.** Onder bestaand metselwerk telt alles.
- **Een uitkraging toetsen met zijn eigen lengte** in plaats van 2 · l.
- **De eis voor een gewone vloer gebruiken** voor een ligger die metselwerk of kalkzandsteen draagt.
- **Geen rekening houden met de pui** die onder een ligger komt. De norm is dan niet streng genoeg.
- **Het gewicht van de wand vergeten** die later op een houten vloer komt te staan.

## Bronnen en verder lezen

- NEN-EN 1990 met de Nederlandse nationale bijlage: bijlage A1, artikel A1.4 (bruikbaarheidsgrenstoestanden, figuur A1.1 voor de opdeling van de doorbuiging) en hoofdstuk 6.5 (combinaties 6.14b, 6.15b en 6.16b).
- NEN-EN 1995-1-1 (hout): artikel 2.2.3 en tabel 3.2 voor k_def, hoofdstuk 7 voor de bruikbaarheid.
- NEN-EN 1992-1-1 (beton): artikel 7.4 voor doorbuiging, kruip en slankheid.
- NEN-EN 1993-1-1 (staal): hoofdstuk 7, bruikbaarheid.
- TU Delft, Vademecum Constructieleer, [Bruikbaarheidscriteria](https://teachbooks.io/vademecum/main/basis_gegevens/belastingen/bruikbaarheidscriteria.html): een overzicht van de doorbuigings- en verplaatsingseisen.
- Cement, [Doorbuiging in de GTB](https://www.cementonline.nl/artikelen/doorbuiging-in-de-gtb): achtergrond over doorbuiging van betonvloeren en de herkomst uit NEN 6702.
- [Stabiliteit van gebouwen](https://open-aec.com/wiki/stabiliteit/): de horizontale verplaatsing hoort bij de stabiliteitsberekening.
- [Cursus Een constructief rekenrapport maken](https://open-aec.com/academy/rekenrapport/).

Deze pagina is een uitleg, geen vervanging van de norm. Controleer de getallen in de versie van de norm en de nationale bijlage die voor je project geldt.
