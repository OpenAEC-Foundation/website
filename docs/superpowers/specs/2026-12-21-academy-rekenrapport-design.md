# Academy: cursus "Een constructief rekenrapport maken"

Datum: 21 december 2026. Status: akkoord gegeven, in uitvoering.

## Doel

Startende constructeurs leren een constructief rekenrapport op te bouwen dat
een lezer (toetser, aannemer, opdrachtgever, collega) meteen kan volgen. De
norm schrijft geen indeling voor: de cursus laat één logische, vaste opbouw
zien en zegt dat andere indelingen ook kunnen, zolang ze logisch en
opbouwend zijn.

Deze cursus is de algemene basis. Cursussen voor woningbouw en woonarken
volgen later en bouwen erop voort.

## Opbouw

Cursus op `/academy/rekenrapport/`, in de vorm en stijl van
`/academy/bouwtekeningen/` en `/academy/constructietekeningen/`. Eén
verzonnen voorbeeld loopt erdoorheen: een aanbouw aan een woning. Elke les
laat zien hoe het gaat in een rekenblad (een groot LibreOffice
Calc-bestand met voorblad, inhoud en tabbladen per hoofdstuk) en in Open
CalcSheet Studio.

1. Waarvoor een rapport: lezers, hoofd- tegenover detailberekening, de rol
   van de hoofdconstructeur.
2. Voorblad, inhoud en inleiding: project, opdrachtgever, adviseur,
   verantwoordelijke, datum, fase, status, kenmerk, toegepaste normen;
   inleiding kort en krachtig (wat is dit, wat omvat het, wat berekenen
   derden nog, onder welke voorwaarden: DNR 2025).
3. Projectgegevens en rol: omschrijving, rol (hoofdconstructeur), architect,
   onderleggers met datum.
4. Toelichting op de constructie: bestaande situatie alleen bij verbouw; bij
   nieuwbouw het bouwsysteem (kanaalplaatvloer, CLT, beton, ...), de
   verticale belastingafdracht naar de fundering en de stabiliteit
   (schijven, windverbanden, schoren, portalen); aandachtspunten voor de
   uitvoering.
5. Uitgangspunten: gevolgklasse, betrouwbaarheid, ontwerplevensduur,
   supervisie en inspectie, brandwerendheid, materialen,
   belastingfactoren en -combinaties.
6. Belastingen: sneeuw, wind, regenwateraccumulatie, veranderlijke
   belastingen, bestaande bouw, blijvende belastingen per opbouw.
7. Berekeningen en bijlagen: per onderdeel van belasting naar toets en
   conclusie, unity checks, bijlagen, controle en versies.

Daarna een toets en een eindopdracht.

## Verdiepingspagina's

Losse uitlegpagina's in de wiki, waar de cursus naar linkt en die latere
cursussen kunnen hergebruiken:

- `/wiki/stabiliteit/`
- `/wiki/verticale-belastingafdracht/`
- `/wiki/dnr-2025/`: in eigen woorden, zonder de tekst van de regeling over
  te nemen.

Elke keuze in de uitgangspunten en belastingen krijgt een eigen
verdiepingspagina. De opleiding mag langzaam en grondig zijn: begrip gaat
voor snelheid. Pagina's (slug onder `/wiki/`):

| Onderwerp | Slug |
|---|---|
| Soort bouwwerk, gevolgklasse, betrouwbaarheidsklasse, β, K_FI, DSL, IL | `gevolgklasse-en-betrouwbaarheid` |
| Ontwerplevensduur en ontwerplevensduurklasse | `ontwerplevensduur` |
| Brandwerendheid: hoofddraagconstructie, brandscheidingen, vluchtroutes | `brandwerendheid` |
| Materialen en standaardkeuzes per sector | `materialen-in-de-constructie` |
| Conservering van staalconstructies | `conservering-staal` |
| Historische normen (1912 tot de Eurocodes) | `historische-normen` |
| Een bestaand bouwwerk beoordelen | `bestaande-bouw` |
| Vervormingseisen | `vervormingseisen` |
| Trillingen | `trillingen` |
| Montage en bouwfase | `montage-en-bouwfase` |
| Sneeuwbelasting | `sneeuwbelasting` |
| Windbelasting | `windbelasting` |
| Regenwateraccumulatie | `regenwateraccumulatie` |
| Veranderlijke belastingen (gebruiksbelasting) | `veranderlijke-belastingen` |
| Blijvende belastingen en opbouwen | `blijvende-belastingen` |
| Drijfvermogen en diepgang (voor de woonarkcursus) | `drijfvermogen-en-diepgang` |

Later: belastingcombinaties, unity check.

## Voorbeeldrapport

`/academy/rekenrapport/voorbeeld/rekenrapport-voorbeeld.xlsx` en `.pdf`: een
verzonnen project (2699 Aanbouw Lindelaan 14, Voorbeeldstad), gemaakt uit de
tabbladen C1 tot en met C3 van het bureausjabloon, zonder herleidbare
gegevens. In het blad Uitgangspunten kies je de invoervelden; gevolgklasse,
betrouwbaarheidsklasse, β, K_FI, DSL, IL, belastingfactoren en windwaarden
rekenen mee.

## Afspraken voor de verdiepingspagina's

- Vorm, kop, navigatie en voettekst zoals `wiki/stabiliteit/index.html`.
- Nederlands, eenvoudig, korte zinnen, "je". Uitgaan van de Eurocodes met de
  Nederlandse nationale bijlagen en het Besluit bouwwerken leefomgeving (Bbl).
- In eigen woorden. Geen normtekst of hele tabellen overnemen; noem de norm
  en het tabel- of artikelnummer alleen als je dat hebt gecontroleerd.
  Losse waarden die je nodig hebt (zoals β = 3,3 voor RC1) mogen.
- Elke pagina: waarom het ertoe doet, hoe je de keuze maakt (stappen), een
  uitgewerkt voorbeeld met het voorbeeldproject, wat je in het rapport
  schrijft, veelgemaakte fouten, bronnen.
- Geen namen van commerciële reken- of concurrentiesoftware.

## Talen

Nederlands en Engels, zoals de rest van de Academy.
