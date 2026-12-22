---
title: "Formuleblad constructieleer: vergeet-me-nietjes, doorsneden en spanningen"
description: Oplegreacties, momenten, dwarskracht en doorbuiging van veelgebruikte liggers, met doorsnedegrootheden, spanningen, eenheden en een uitgewerkt voorbeeld.
subject: ontwerp/vuistregels
authors: [lara-nazari, maarten-vroegindeweij]
updated: 2026-12-22
sources:
  - Constructieleer formules A | https://bouw.wiki/wiki/Constructieleer_formules_A | 615
---

Dit blad zet de formules bij elkaar die je bij bijna elke handberekening nodig hebt: de krachten in een ligger, de doorbuiging, de eigenschappen van een doorsnede en de spanning in het materiaal. De formules voor liggers heten in de constructieleer de vergeet-me-nietjes.

Het blad is een geheugensteun. Wil je leren hoe je er een compleet rapport mee maakt, volg dan de cursus [Een constructief rekenrapport maken](/academy/rekenrapport/). Voor een eerste schatting van een afmeting kijk je bij de [vuistregels voor de woningbouw](/wiki/vuistregels-woningbouw/).

## Zo gebruik je dit blad {#gebruik}

1. Teken het schema van de ligger: hoe ligt hij op, en waar grijpt de belasting aan?
2. Zoek het schema in de tabellen hieronder.
3. Reken in één stelsel van eenheden. N en mm is het veiligst, want dan komt de spanning vanzelf uit in N/mm².
4. Reken de sterkte met belastingfactoren en de doorbuiging zonder.

De formules gelden voor rechte liggers met overal dezelfde doorsnede, van materiaal dat lineair elastisch is, bij kleine vervormingen. De doorbuiging door dwarskracht zit er niet in. Die is klein bij slanke liggers, maar telt mee bij korte, hoge liggers.

## Eenheden en gewichten {#eenheden}

| Gegeven | Waarde |
|---|---|
| 1 kN | 1000 N, ongeveer het gewicht van 100 kg |
| 10 kN | ongeveer het gewicht van 1 ton (1000 kg) |
| 1 kN/m | 1 N/mm |
| 1 kN/m² | 0,001 N/mm² |
| 1 kNm | 1 000 000 Nmm (10<sup>6</sup> Nmm) |
| 1 N/mm² | 1 MPa |
| 1 m³ water | 1 ton, ongeveer 10 kN |
| 1 m³ vurenhout | ongeveer 400 kg, ongeveer 4 kN |

Een kilogram is een massa, een newton is een kracht. Precies gerekend weegt 100 kg 0,981 kN. Voor handberekeningen rond je dat af op 1 kN. De gewichten van andere materialen staan bij [blijvende belastingen](/wiki/blijvende-belastingen/#gewichten).

## Grootheden {#grootheden}

| Grootheid | Symbool | Eenheid |
|---|---|---|
| Overspanning of lengte | L of l | m of mm |
| Puntlast | F | kN |
| Lijnlast | q | kN/m |
| Oppervlaktebelasting | q | kN/m² |
| Blijvende belasting | G of g | kN, kN/m of kN/m² |
| Veranderlijke belasting | Q of q | kN, kN/m of kN/m² |
| Oplegreactie | R | kN |
| Dwarskracht | V | kN |
| Normaalkracht | N | kN |
| Buigend moment | M, M<sub>y</sub>, M<sub>z</sub> | kNm |
| Wringend moment | T of M<sub>wr</sub> | kNm |
| Doorbuiging | w (in rapporten ook u) | mm |
| Breedte, hoogte | b, h | mm |
| Oppervlakte van de doorsnede | A | mm² |
| Statisch moment | S | mm³ |
| Weerstandsmoment | W | mm³ |
| Traagheidsmoment | I | mm⁴ |
| Elasticiteitsmodulus | E | N/mm² |
| Buigspanning, normaalspanning | σ | N/mm² |
| Schuifspanning | τ | N/mm² |
| Excentriciteit | e | mm |
| Wapeningsoppervlakte | A<sub>s</sub> | mm² |
| Aantal, bijvoorbeeld staven | n | – |
| Som van | Σ | – |
| Unity check | UC | – |

De letters achter een symbool vertellen waar het om gaat:

- **Ed**: de optredende waarde, met belastingfactoren. M<sub>y,Ed</sub> is het optredende moment om de y-as.
- **Rd**: de opneembare waarde, de weerstand. M<sub>y,Rd</sub> is het moment dat de doorsnede kan opnemen.
- **k**: karakteristiek, dus vóór de veiligheidsfactoren.
- **rep**: representatief, de waarde waarmee je de combinatie opbouwt.

De unity check is de optredende waarde gedeeld door de opneembare: UC = E<sub>d</sub> / R<sub>d</sub>. Bij UC ≤ 1,0 voldoet het onderdeel.

## Liggers op twee steunpunten {#twee-steunpunten}

L is de overspanning en EI de buigstijfheid. V is de grootste dwarskracht, M het grootste moment en w de grootste doorbuiging, tenzij er iets anders staat.

| Belasting | Oplegreacties | V | M | w |
|---|---|---|---|---|
| Gelijkmatige lijnlast q | R<sub>A</sub> = R<sub>B</sub> = qL/2 | qL/2 | qL²/8, in het midden | 5qL⁴/(384EI) |
| Puntlast F in het midden | R<sub>A</sub> = R<sub>B</sub> = F/2 | F/2 | FL/4, onder de last | FL³/(48EI) |
| Puntlast F op afstand a van A en b van B | R<sub>A</sub> = Fb/L en R<sub>B</sub> = Fa/L | de grootste van de twee | Fab/L, onder de last | in het midden, voor a ≤ b: Fa(3L² − 4a²)/(48EI) |
| Twee puntlasten F, elk op afstand a van een steunpunt | R<sub>A</sub> = R<sub>B</sub> = F | F | Fa, overal tussen de lasten | Fa(3L² − 4a²)/(24EI) |
| Driehoekslast, 0 bij A en q bij B | R<sub>A</sub> = qL/6 en R<sub>B</sub> = qL/3 | qL/3 | qL²/(9√3) ≈ 0,064qL², op 0,577L van A | ≈ 0,00652qL⁴/(EI) |
| Moment M<sub>0</sub> op steunpunt A | even groot en tegengesteld: M<sub>0</sub>/L | M<sub>0</sub>/L | M<sub>0</sub>, bij A | M<sub>0</sub>L²/(9√3EI) ≈ 0,064M<sub>0</sub>L²/(EI) |

Bij een puntlast buiten het midden ligt de grootste doorbuiging vlak naast het midden. De waarde in het midden is dan een goede benadering.

De hoekverdraaiing bij het steunpunt is qL³/(24EI) bij een lijnlast en FL²/(16EI) bij een puntlast in het midden.

## Uitkragende liggers {#uitkraging}

L is de lengte van de uitkraging. Het grootste moment en de dwarskracht zitten bij de inklemming, de grootste doorbuiging zit aan het vrije einde. Het moment geeft trek aan de bovenkant.

| Belasting | R en V | M | w aan het einde |
|---|---|---|---|
| Gelijkmatige lijnlast q | qL | qL²/2 | qL⁴/(8EI) |
| Puntlast F aan het vrije einde | F | FL | FL³/(3EI) |
| Moment M<sub>0</sub> aan het vrije einde | 0 | M<sub>0</sub> | M<sub>0</sub>L²/(2EI) |

Deze formules gaan uit van een volledig stijve inklemming. Kan de inklemming iets draaien, dan komt er doorbuiging bij: de hoekverdraaiing maal L. Een moment door een puntlast is altijd kracht maal arm: M = F · a.

## Ingeklemde en doorgaande liggers {#ingeklemd}

Deze liggers zijn statisch onbepaald: de verdeling van het moment hangt af van de stijfheid.

| Schema en belasting | Oplegreacties | Moment bij de inklemming | Grootste veldmoment | w |
|---|---|---|---|---|
| Eén kant ingeklemd (A), één kant scharnierend (B), lijnlast q | R<sub>A</sub> = 5qL/8 en R<sub>B</sub> = 3qL/8 | qL²/8 | 9qL²/128 | ≈ qL⁴/(185EI) |
| Eén kant ingeklemd (A), één kant scharnierend (B), puntlast F in het midden | R<sub>A</sub> = 11F/16 en R<sub>B</sub> = 5F/16 | 3FL/16 | 5FL/32 | FL³/(48√5EI) ≈ FL³/(107EI) |
| Twee kanten ingeklemd, lijnlast q | R<sub>A</sub> = R<sub>B</sub> = qL/2 | qL²/12 | qL²/24 | qL⁴/(384EI) |
| Twee kanten ingeklemd, puntlast F in het midden | R<sub>A</sub> = R<sub>B</sub> = F/2 | FL/8 | FL/8 | FL³/(192EI) |

**Doorgaande ligger over twee gelijke velden, met lijnlast q op beide velden.** Door de symmetrie draait de ligger niet boven het middensteunpunt. Elk veld gedraagt zich dus als de eerste regel van de tabel. Het steunpuntsmoment is qL²/8, de eindsteunpunten krijgen elk 3qL/8 en het middensteunpunt krijgt 10qL/8 = 1,25qL. Dat is een kwart meer dan je met losse liggers zou rekenen. Staat de veranderlijke belasting maar op één veld, dan is het veldmoment groter. Reken dat geval apart uit.

## Belastingen optellen {#optellen}

Zolang het materiaal elastisch blijft, mag je belastinggevallen los uitrekenen en de uitkomsten optellen. Dat heet superpositie. Let op twee dingen:

- Tel momenten alleen op als ze op dezelfde plaats zitten. De grootste waarde van geval 1 en die van geval 2 vallen niet altijd samen.
- Houd blijvende en veranderlijke belasting gescheiden. Ze krijgen andere factoren, en bij de doorbuiging telt de kruip anders mee.

## Eigenschappen van een doorsnede {#doorsnede}

| Grootheid | Rechthoek b × h | Massieve ronde staaf, diameter d | Ronde buis, buiten D en binnen d |
|---|---|---|---|
| A | bh | πd²/4 | π(D² − d²)/4 |
| I | bh³/12 | πd⁴/64 | π(D⁴ − d⁴)/64 |
| W, elastisch | bh²/6 | πd³/32 | π(D⁴ − d⁴)/(32D) |
| W<sub>pl</sub>, plastisch | bh²/4 | d³/6 | (D³ − d³)/6 |

Hierin is h de hoogte in de richting van de belasting. Een balk op zijn kant is dus veel stijver dan een balk die plat ligt: verdubbel je de hoogte, dan wordt I acht keer zo groot.

Verder geldt voor elke doorsnede:

- **Weerstandsmoment:** W = I / z. Hierin is z de afstand van de neutrale lijn tot de uiterste vezel.
- **Verschuivingsregel (Steiner):** I = I<sub>eigen</sub> + A · a². Hierin is a de afstand tussen het zwaartepunt van het deel en dat van de hele doorsnede.
- **Zwaartepunt:** z<sub>s</sub> = Σ(A · z) / ΣA.
- **Statisch moment:** S = A · a, voor het deel van de doorsnede dat wil afschuiven. Bij een rechthoek is de grootste waarde bh²/8.
- **Traagheidsstraal:** i = √(I / A).

Voor staalprofielen neem je de waarden uit de profieltabel van de leverancier.

## Spanningen en vervorming {#spanningen}

| Omschrijving | Formule |
|---|---|
| Trek of druk | σ = N / A |
| Buiging | σ = M / W |
| Buiging met normaalkracht | σ = N / A ± M / W |
| Excentrische normaalkracht | M = N · e |
| Schuifspanning | τ = V · S / (b · I) |
| Grootste schuifspanning in een rechthoek | τ = 1,5 · V / A |
| Wet van Hooke | σ = E · ε |
| Verlenging of verkorting | ΔL = N · L / (E · A) |
| Knikkracht volgens Euler | N<sub>cr</sub> = π² · E · I / L<sub>cr</sub>² |
| Benodigd weerstandsmoment | W = M<sub>Ed</sub> / f<sub>d</sub> |

- Bij een rechthoek blijft de hele doorsnede gedrukt zolang e ≤ h/6. Dat gebied heet de kern.
- L<sub>cr</sub> is de kniklengte. Die is L bij twee scharnieren, 2L bij een kolom die onderaan is ingeklemd en bovenaan vrij is, en in theorie 0,5L bij twee volledige inklemmingen.
- De Eulerse knikkracht is geen toets. De Eurocodes rekenen ook met scheefstand en eigenspanningen, en komen daardoor lager uit.

**Benodigde wapening, als eerste schatting:** A<sub>s</sub> ≈ M<sub>Ed</sub> / (0,9 · d · f<sub>yd</sub>). Hierin is d de nuttige hoogte: van de gedrukte rand tot het hart van de trekwapening. De factor 0,9 is een aanname voor de inwendige hefboomsarm. Controleer daarna de betondrukzone, de minimale wapening, de dwarskracht en de scheurwijdte volgens NEN-EN 1992-1-1.

## Belastingfactoren {#belastingfactoren}

Deze afgeronde factoren gelden voor ongunstige belasting op nieuwe gebouwen. In 6.10a en 6.10b krijgt de blijvende belasting een andere factor. Je rekent ze allebei uit; de ongunstigste telt.

| Gevolgklasse | 6.10a (sterkte) | 6.10b (sterkte) | 6.14b (bruikbaarheid) |
|---|---|---|---|
| CC1 | 1,22G + 1,35ψ<sub>0</sub>Q | 1,08G + 1,35Q | 1,0G + 1,0Q |
| CC2 | 1,35G + 1,5ψ<sub>0</sub>Q | 1,2G + 1,5Q | 1,0G + 1,0Q |
| CC3 | 1,5G + 1,65ψ<sub>0</sub>Q | 1,3G + 1,65Q | 1,0G + 1,0Q |

De tabel gaat uit van één veranderlijke belasting. Zijn er meer, dan krijgen de andere hun ψ<sub>0</sub>. Voor CC3 zijn 1,5 en 1,3 afgerond. Neem voor je rapport de waarden uit de nationale bijlage. Waar de factoren vandaan komen, lees je bij [gevolgklasse en betrouwbaarheid](/wiki/gevolgklasse-en-betrouwbaarheid/#kfi).

## Veelgebruikte veranderlijke belastingen {#belastingen}

| Gebruik | q<sub>k</sub> [kN/m²] | Q<sub>k</sub> [kN] |
|---|---|---|
| A: woning, vloer | 1,75 | 3 |
| A: woning, trap | 2,0 | 3 |
| A: woning, balkon | 2,5 | 3 |
| B: kantoor | 2,5 | 3 |
| C1: bijeenkomst, met tafels | 4,0 | 7 |
| C5: bijeenkomst, grote mensenmassa's | 5,0 | 7 |
| D1: winkel | 4,0 | 7 |
| H: plat dak, alleen voor onderhoud | 1,0 op hooguit 10 m² | 1,5 |
| Sneeuw op een plat dak, zonder ophoping | 0,56 | – |

Tel bij verplaatsbare lichte scheidingswanden een toeslag op. Welke dat is, en wat de ψ-factoren zijn, staat bij [veranderlijke belastingen](/wiki/veranderlijke-belastingen/). Over ophoping lees je bij [sneeuwbelasting](/wiki/sneeuwbelasting/). Controleer de waarde altijd in de nationale bijlage die voor je project geldt.

## Materiaalwaarden voor een ontwerpberekening {#materialen}

| Materiaal | Sterkte voor de berekening | Stijfheid E |
|---|---|---|
| Staal S235, S275, S355 | f<sub>y</sub> = 235, 275, 355 N/mm² (dikte tot en met 40 mm) | 210 000 N/mm² |
| Betonstaal B500 | f<sub>yd</sub> = 500 / 1,15 = 435 N/mm² | 200 000 N/mm² |
| Hout C18 | f<sub>m,d</sub> = 18 · 0,8 / 1,3 = 11,1 N/mm² | 9 000 N/mm² |
| Hout C24 | f<sub>m,d</sub> = 24 · 0,8 / 1,3 = 14,8 N/mm² | 11 000 N/mm² |
| Beton C25/30 | f<sub>cd</sub> = 25 / 1,5 = 16,7 N/mm² | zie hieronder |

- **Hout.** De waarden gelden voor massief hout met k<sub>mod</sub> = 0,8: binnen (klimaatklasse 1) en belasting van middellange duur, zoals een woonvloer. Bij een andere duur of een vochtige omgeving hoort een andere k<sub>mod</sub>.
- **Beton.** De bron van dit blad gebruikt voor C25/30 een E van 6 000 N/mm². Dat is geen materiaaleigenschap. Het is een sterk verlaagde rekenwaarde, zoals je die kiest om scheuren en kruip in één getal mee te nemen. De bron geeft geen onderbouwing. Gebruik hem alleen voor een eerste schatting en reken daarna volgens NEN-EN 1992-1-1, artikel 7.4.
- **Dekking.** De bron gaat uit van 35 mm betondekking. De echte dekking volgt uit de milieuklasse en de levensduur.
- **Betonstaal** heette vroeger FeB 500. In oude stukken kom je die naam nog tegen.

Wat de codes betekenen en welke klasse je kiest, staat bij [materialen in de constructie](/wiki/materialen-in-de-constructie/).

## Uitgewerkt voorbeeld: een houten vloerbalk {#voorbeeld}

Een houten vloerbalk van 71 × 221 mm in C24, hart op hart 610 mm, overspant 4,0 m in een woning in gevolgklasse CC1. De blijvende belasting is 0,60 kN/m². De veranderlijke belasting is 1,75 + 0,8 = 2,55 kN/m², met een toeslag voor lichte scheidingswanden.

| Stap | Berekening | Uitkomst |
|---|---|---|
| Belasting per balk | 0,60 · 0,61 en 2,55 · 0,61 | g = 0,37 en q = 1,56 kN/m |
| Rekenbelasting (6.10b) | 1,08 · 0,37 + 1,35 · 1,56 | 2,50 kN/m |
| Dwarskracht | 2,50 · 4,0 / 2 | 5,0 kN |
| Moment | 2,50 · 4,0² / 8 | 5,0 kNm |
| Weerstandsmoment | 71 · 221² / 6 | 578 · 10<sup>3</sup> mm³ |
| Buigspanning | 5,0 · 10<sup>6</sup> / 578 · 10<sup>3</sup> | 8,6 N/mm², UC = 8,6 / 14,8 = 0,58 |
| Traagheidsmoment | 71 · 221³ / 12 | 63,9 · 10<sup>6</sup> mm⁴ |
| Directe doorbuiging | 5qL⁴/(384EI), apart voor g en q | 1,7 mm en 7,4 mm |
| Bijkomende doorbuiging | 0,6 · 1,7 + 7,4 · (1 + 0,3 · 0,6) | 9,8 mm |
| Eis | 0,003 · 4000 | 12 mm, UC = 0,81 |

De doorbuiging bepaalt hier de maat, niet de sterkte. Dat is bij hout vaak zo. Een volledige berekening bevat ook 6.10a, de puntlast van 3 kN, de schuifspanning, de oplegdruk, de einddoorbuiging en de [trillingen](/wiki/trillingen/). De opbouw van de doorbuiging lees je bij [vervormingseisen](/wiki/vervormingseisen/).

## Waar de formules vandaan komen {#herkomst}

De ligger-, doorsnede- en spanningsformules zijn algemene mechanica. Ze staan in elk leerboek constructieleer. De liggerformules zijn voor dit blad nagerekend met een numeriek liggermodel. In de [Bibliotheek](/academy/bibliotheek/) staat [Berekening van Constructies, boekdeel I](/academy/bibliotheek/vandepitte-1/), als je de achtergrond wilt lezen.
