# Sneeuwbelasting

Bron: https://open-aec.com/wiki/sneeuwbelasting/ (bijgewerkt 2026-12-21)

## Waarom sneeuw ertoe doet

Op een plat dak in Nederland reken je met ruim een halve kilonewton per vierkante meter sneeuw. Dat is minder dan de gebruiksbelasting van een dak. Daarom denken veel starters dat sneeuw nooit maatgevend is. Dat klopt voor een vrij liggend plat dak vaak ook.

Maar sneeuw blijft niet netjes verdeeld liggen. Wind blaast hem van een hoger dak af en legt hem neer in de luwte, tegen een hogere gevel of achter een dakrand. Van een hellend dak kan sneeuw afglijden op een lager dak. Op die plekken kan de belasting drie tot vier keer zo groot worden als op een vrij plat dak. En juist daar liggen vaak de liggers en balkkoppen die het dak dragen.

Bij een aanbouw tegen een bestaande woning is dat precies het geval. Het lage dak ligt tegen een hoge gevel. De ophoping tegen die gevel is dan vaak de grootste veranderlijke belasting op de ligger in die gevel.

## De basisformule

De sneeuwbelasting op een dak in een normale situatie is:

s = μ_i × C_e × C_t × s_k

- **s_k** is de karakteristieke sneeuwbelasting op de grond. Voor heel Nederland is dat **0,7 kN/m²**. Er zijn geen sneeuwzones en je hoeft niet te corrigeren voor de hoogte boven zeeniveau.
- **C_e** is de blootstellingsfactor. Hoeveel waait de sneeuw weg? In Nederland is die **1,0**.
- **C_t** is de thermische factor. Een slecht geïsoleerd glazen dak smelt sneeuw sneller weg. In Nederland reken je normaal met **1,0**.
- **μ_i** is de vormfactor. Die zet de sneeuw op de grond om in sneeuw op het dak. Hier zit al het werk: hij hangt af van de dakhelling en van wat er om het dak heen staat.

Omdat C_e en C_t allebei 1,0 zijn, wordt de formule in Nederland simpelweg **s = μ × 0,7 kN/m²**.

#### Uitzonderlijke sneeuw

De Eurocode kent ook uitzonderlijke sneeuwval en uitzonderlijke ophoping, als bijzondere belasting. Die zijn bedoeld voor landen met zware sneeuwstormen. Volgens de Nederlandse nationale bijlage hoef je die in Nederland niet te beschouwen. Je rekent alleen met de normale situatie. Ophoping door wind en afglijden reken je wel, maar als gewone veranderlijke belasting.

De sneeuwbelasting werkt verticaal, per vierkante meter **horizontaal grondvlak** van het dak. Bij een hellend dak reken je dus met de horizontale projectie, niet met de lengte langs het dakvlak.

## De vormfactor per dakvorm

### Plat dak en flauw hellend dak

Voor een dak met een helling tot 30° is de vormfactor **μ_1 = 0,8**. Een plat dak krijgt dus s = 0,8 × 0,7 = **0,56 kN/m²**. Die 0,8 is lager dan 1,0 omdat er op een dak gemiddeld wat minder sneeuw blijft liggen dan op de grond.

### Steiler dak

Hoe steiler het dak, hoe meer sneeuw eraf glijdt. Tussen 30° en 60° loopt de vormfactor recht af van 0,8 naar 0. Vanaf 60° blijft er geen sneeuw liggen. Bij 45° is μ_1 = 0,8 × (60 − 45) / 30 = 0,4. Dat geldt alleen als de sneeuw ook echt vrij kan afglijden. Zit er een sneeuwkering, een opstaande rand of een dakgoot met een hoge rand onderaan, dan gebruik je minstens 0,8.

### Zadeldak: ook halfbelast

Bij een zadeldak blaast de wind de sneeuw van de ene helft naar de andere. Daarom reken je naast het volledig belaste dak ook met een halfbelast dak: op de ene kant de volle waarde, op de andere kant de helft. Voor een kapconstructie of een gordingenkap kan dat ongunstiger zijn dan overal sneeuw, omdat de kap dan scheef belast wordt.

### Meerdere dakvlakken naast elkaar

Bij een sheddak of een dak met meerdere zadels hoopt sneeuw zich op in de kilgoot tussen twee dakvlakken. De norm geeft daarvoor een aparte vormfactor μ_2, die afhangt van de gemiddelde helling van de twee vlakken. Ook hier geldt: waar de goot ligt, ligt meestal ook een ligger.

## Ophoping: waar het misgaat

### Tegen een hogere gevel

Ligt een laag dak tegen een hoger gebouw, dan krijgt het lage dak er sneeuw bij. Dat komt op twee manieren:

- **Door de wind**: wind blaast sneeuw van het hoge dak en legt die in de luwte tegen de gevel. Dat is de factor **μ_w**.
- **Door afglijden**: sneeuw glijdt van een hellend hoger dak naar beneden op het lage dak. Dat is de factor **μ_s**. Bij een hoog dak met een helling tot 15° is die nul. Bij een steiler hoog dak tel je de helft van de sneeuw op het aangrenzende dakvlak erbij.

Tegen de gevel is de vormfactor dan **μ_2 = μ_s + μ_w**. Die waarde loopt over een lengte l_s recht af naar de gewone waarde μ_1 = 0,8.

- μ_w = (b_1 + b_2) / (2h). Hierin zijn b_1 en b_2 de breedtes van het hoge en het lage gebouw en h het hoogteverschil tussen de twee daken. Hoe breder het hoge dak, hoe meer sneeuw er af kan waaien.
- μ_w mag niet groter zijn dan γh / s_k, met γ = 2 kN/m³ het gewicht van sneeuw. Er kan niet meer sneeuw liggen dan er tot de bovenkant van de gevel past.
- De Eurocode beveelt aan dat μ_w tussen 0,8 en 4,0 blijft.
- De lengte van de ophoping is l_s = 2h, met een aanbevolen minimum van 5 m en maximum van 15 m.

Is het lage dak korter dan l_s, dan wordt de driehoek afgekapt bij de rand van het dak. De sneeuw die er voorbij zou liggen, valt eraf.

### Achter een dakrand, borstwering of opbouw

Een opstaande dakrand, een borstwering, een installatiekast of een dakopbouw vangt ook sneeuw. Ervoor ligt dan een kleine ophoping. Voor zo'n obstakel met hoogte h geldt μ_2 = γh / s_k, maar minstens 0,8 en hoogstens 2,0, over een lengte l_s = 2h, met een aanbevolen minimum van 5 m en een maximum van 15 m. Bij een lage dakrand van 0,3 m is μ_2 = 2 × 0,3 / 0,7 = 0,86. Dat is nauwelijks meer dan 0,8. Bij een borstwering van 1,0 m wordt het al 2,0 en gaat het wel tellen.

## Stappenplan

1. **Leg de basis vast.** s_k = 0,7 kN/m², C_e = 1,0, C_t = 1,0. Dat is voor elk Nederlands project hetzelfde.
2. **Bepaal per dakvlak de helling** en lees μ_1 af. Plat dak: 0,8.
3. **Zoek de plekken waar sneeuw zich ophoopt.** Loop het dak rond op de tekening. Grenst het aan een hoger dak of een hogere gevel? Staat er een dakrand, borstwering, opbouw of installatie op? Liggen er kilgoten? Kan er sneeuw van een hoger hellend dak afglijden?
4. **Reken per plek de ophoping uit**: μ_2, de lengte l_s en of de driehoek wordt afgekapt.
5. **Stel de belastinggevallen op.** Gelijkmatig belast, halfbelast bij een zadeldak, en met ophoping. Elk geval is een aparte sneeuwbelasting; je telt ze niet bij elkaar op. De ophoping komt in plaats van de gelijkmatige laag op dat deel van het dak.
6. **Vertaal naar de onderdelen** die je rekent: de balklaag, de ligger, de oplegging. Een driehoekige belasting op een balk geeft andere reacties dan een gelijkmatige.
7. **Combineer** met de andere belastingen, met de ψ-factoren van sneeuw (zie verderop).

## Uitgewerkt voorbeeld: de aanbouw van Lindelaan 14

De aanbouw is 3,0 m diep en 5,4 m breed en heeft een plat dak. De houten balken (71×221 hoh 610) overspannen 3,0 m, van de nieuwe stalen ligger in de achtergevel van de woning naar de nieuwe achterwand. Voor de woning nemen we aan dat hij 9,0 m diep is, met een kap van 45° en de nok evenwijdig aan de gevel. De goot van de woning ligt 3,0 m boven het dak van de aanbouw. Die maten haal je in een echt project uit de archieftekening en meet je na.

### 1. Het vrije platte dak

s = μ₁ × s_k = 0,8 × 0,7 = 0,56 kN/m²

### 2. Ophoping door wind tegen de woning

μ_w = (b₁ + b₂) / (2h) = (9,0 + 3,0) / (2 × 3,0) = 2,0 grens: γh / s_k = 2 × 3,0 / 0,7 = 8,6 → geen beperking aanbevolen grenzen 0,8 tot 4,0 → 2,0 blijft l_s = 2h = 6,0 m (tussen 5 en 15 m)

### 3. Afglijdende sneeuw van de kap

De kap van de woning is 45°, dus steiler dan 15°. Er kan sneeuw van het achterste dakvlak op de aanbouw glijden. Je telt de helft van de sneeuw op dat dakvlak erbij.

sneeuw op het achterdakvlak: μ₁(45°) × s_k = 0,4 × 0,7 = 0,28 kN/m² over 4,5 m horizontaal: 0,28 × 4,5 = 1,26 kN/m de helft glijdt af: 0,63 kN/m, verdeeld als driehoek over l_s = 6,0 m piek tegen de gevel: 2 × 0,63 / 6,0 = 0,21 kN/m² → μ_s = 0,21 / 0,7 = 0,30

### 4. Samen

μ₂ = μ_s + μ_w = 0,30 + 2,0 = 2,3 tegen de gevel: s = 2,3 × 0,7 = 1,61 kN/m² op 3,0 m (achterwand): μ = 2,3 − (2,3 − 0,8) × 3,0 / 6,0 = 1,55 → s = 1,09 kN/m²

Tegen de gevel ligt dus bijna drie keer zoveel sneeuw als op een vrij plat dak.

### 5. Naar de balken en de ligger

De sneeuw loopt over de balk af van 1,61 naar 1,09 kN/m². De balk ligt met zijn zware kant op de stalen ligger. Een trapeziumvormige belasting p₀ (bij de ligger) naar p₁ (bij de achterwand) over een overspanning L geeft bij de ligger een oplegreactie van L × (2p₀ + p₁) / 6:

op de ligger: 3,0 × (2 × 1,61 + 1,09) / 6 = 2,15 kN/m (sneeuw, karakteristiek) op de balk (hoh 0,61 m): 1,61 × 0,61 = 0,98 kN/m bij de ligger, 1,09 × 0,61 = 0,66 kN/m bij de achterwand

Ter vergelijking: zonder ophoping zou de ligger 0,56 × 3,0 / 2 = 0,84 kN/m krijgen. De ophoping maakt de sneeuw op de ligger dus ruim twee keer zo groot. Het voorbeeldrapport van de cursus schrijft het als gemiddeld 1,43 kN/m² over de halve dakdiepte van 1,5 m: 1,43 × 1,5 = 2,15, afgerond 2,2 kN/m. Dat is dezelfde oplegreactie. Wie de afglijdende sneeuw weglaat, komt op 1,40 kN/m² tegen de gevel en ongeveer 1,9 kN/m op de ligger. Laat in je rapport zien welke delen je meeneemt.

### 6. Is sneeuw hier maatgevend?

Voor het dak in het algemeen niet: de gebruiksbelasting op een niet-beloopbaar dak (categorie H) is 1,0 kN/m², meer dan 0,56. Maar sneeuw en dakbelasting werken niet tegelijk; je rekent ze als aparte gevallen. Tegen de gevel is de sneeuw met 1,61 kN/m² juist wel het grootst. Voor de ligger en de balkkoppen bij de woning is sneeuw met ophoping daarom het maatgevende veranderlijke geval. Ook het regenwater tot de noodoverloop (0,80 kN/m², 1,2 kN/m op de ligger) is kleiner. In het voorbeeldrapport is de ligger daardoor een HEA 220 geworden: een HEA 200 voldoet met deze ophoping niet meer op doorbuiging (UC ≈ 1,06), met alleen de dakbelasting van 1,5 kN/m wel (UC 0,98).

## ψ-factoren en combinaties

Sneeuw is een veranderlijke belasting. Volgens de Nederlandse bijlage bij NEN-EN 1990 gelden voor sneeuw:

| Factor | Waarde | Wat het betekent |
| --- | --- | --- |
| ψ_0 | 0 | Sneeuw telt niet mee als hij als ‘begeleidende’ belasting naast een andere veranderlijke belasting staat. |
| ψ_1 | 0,2 | Frequente waarde, gebruikt bij bijzondere belastingen zoals brand. |
| ψ_2 | 0 | Quasi-blijvend deel: sneeuw blijft niet lang liggen, dus geen kruip of blijvende doorbuiging door sneeuw. |

Door ψ_0 = 0 combineer je sneeuw in Nederland in de praktijk niet met wind of met de gebruiksbelasting. Je rekent een combinatie met sneeuw als hoofdbelasting en een combinatie met wind als hoofdbelasting, en neemt de ongunstigste. In uiterste grenstoestand vermenigvuldig je sneeuw met de factor voor veranderlijke belasting van je gevolgklasse. Zie de pagina over [gevolgklasse en betrouwbaarheid](https://open-aec.com/wiki/gevolgklasse-en-betrouwbaarheid/).

Voor houtconstructies is sneeuw een belasting van korte duur. Dat bepaalt de factor k_mod waarmee je de sterkte van het hout rekent.

## Wat schrijf je in het rapport?

In het hoofdstuk belastingen zet je de sneeuw één keer op een rij. Noem de norm, de waarde op de grond, de vormfactoren en de ophoping met de maten die je gebruikt hebt. In de berekening van de ligger verwijs je ernaar.

#### Voorbeeldtekst

5.1 Sneeuwbelasting (NEN-EN 1991-1-3 met nationale bijlage) s_k = 0,7 kN/m²; C_e = C_t = 1,0. Uitzonderlijke sneeuw is in Nederland niet van toepassing. Plat dak aanbouw: μ₁ = 0,8 → s = 0,56 kN/m². Ophoping tegen de achtergevel van de woning: h = 3,0 m, b₁ = 9,0 m, b₂ = 3,0 m → μ_w = 2,0; afglijdende sneeuw van de kap (45°) μ_s = 0,30; μ₂ = 2,3 → s = 1,61 kN/m² tegen de gevel, lineair aflopend over l_s = 6,0 m (bij de achterwand 1,09 kN/m²). Op de ligger HEA 220: q_k;sneeuw = 2,15 kN/m (afgerond 2,2 kN/m). ψ_0 = 0; ψ_1 = 0,2; ψ_2 = 0.

Zet er een kleine schets bij van de doorsnede met de ophoping, zoals de figuur hierboven. Een toetser ziet dan in één oogopslag welke situatie je bedoelt. In het voorbeeldrekenblad staat bij sneeuw de zin dat ophoping per onderdeel wordt berekend als het van toepassing is. Doe dat dan ook echt, en verwijs per onderdeel naar die berekening.

## Veelgemaakte fouten

- **Alleen 0,56 kN/m² gebruiken** bij een aanbouw tegen een hogere woning. De ophoping is daar juist het belangrijkste geval.
- **Afglijdende sneeuw vergeten** als het hogere dak steiler is dan 15°.
- **De sneeuw langs het dakvlak rekenen** in plaats van per vierkante meter horizontale projectie.
- **Ophoping en gelijkmatige sneeuw optellen.** De ophoping is een eigen verdeling; de 0,8 zit er al in.
- **Sneeuw en wind of dakbelasting tegelijk volledig meenemen.** Met ψ_0 = 0 is dat te zwaar, en het vertroebelt je berekening.
- **Een steil dak op μ = 0 zetten** terwijl er een sneeuwkering of hoge goot op zit die de sneeuw vasthoudt.
- **Dakopbouwen vergeten**, zoals een dakkapel, een liftopbouw of een installatieplatform, waar achter sneeuw blijft liggen.
- **De maten niet opschrijven.** Zonder h, b₁ en b₂ kan niemand je ophoping controleren.

## Bronnen en verder lezen

- NEN-EN 1991-1-3 (Eurocode 1, sneeuwbelasting) met de Nederlandse nationale bijlage. Te koop bij NEN; veel bureaus en onderwijsinstellingen hebben een abonnement.
- NEN-EN 1990 met de Nederlandse nationale bijlage: de ψ-factoren en de belastingcombinaties.
- Besluit bouwwerken leefomgeving (Bbl): de eis dat een bouwwerk constructief veilig is, met verwijzing naar de Eurocodes.
- Het voorbeeldrekenblad bij de cursus: [Een constructief rekenrapport maken](https://open-aec.com/academy/rekenrapport/).
- [Windbelasting](https://open-aec.com/wiki/windbelasting/) en [regenwateraccumulatie](https://open-aec.com/wiki/regenwateraccumulatie/): de andere belastingen op een dak.

Deze pagina legt uit in eigen woorden en vervangt de norm niet. Controleer waarden en voorwaarden altijd in de geldende versie van de norm en de nationale bijlage.
