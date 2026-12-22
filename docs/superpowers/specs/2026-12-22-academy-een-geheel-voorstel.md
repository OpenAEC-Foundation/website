# Voorstel: één Academy in plaats van vier losse hoeken

Beoordeeld op 21 december 2026. Basis: de 133 artikelen uit bouw.wiki (`kennisbank/<slug>/`), de 20 eigen wikipagina's, de Academy-pagina's en de boekenpagina's. De beoordeling per artikel staat in `artikelen.csv`. De problemen per soort staan in `problemen.md`.

Hoe is gelezen: alle artikelen tot ongeveer 1.000 woorden zijn helemaal gelezen. Van de 20 lange artikelen (bouwstijlen, verhoudingen, Wattjes) zijn alle koppen, het begin, een stuk uit het midden en het eind gelezen. Dubbele tekst is met een script zin voor zin vergeleken. Feiten in de artikelen zijn niet nagerekend of nagezocht.

## 1. Wat er nu mis is

- Er zijn vier ingangen voor hetzelfde: `/wiki/`, `/kennisbank/`, `/kennisbank/boeken/` en `/academy/bibliotheek/`. De laatste twee tonen dezelfde 23 boeken.
- Het menu zegt "Kennisbank". De cursussen zeggen "lees de wiki". De wiki-startpagina toont alle 153 artikelen, ook die van de kennisbank.
- Van de 133 artikelen zijn er maar 11 goed, en daarvan zijn er 3 een kopie van een ander artikel. 28 artikelen zijn leeg. 20 zijn intern materiaal van een bureau of een opleiding.
- De indeling is die van bouw.wiki. "Opleiding", "Overzichtspagina's" en "Software" zijn geen onderwerpen voor een lezer.
- De vier cursussen linken wel naar de eigen wikipagina's, maar geen enkele cursus linkt naar een van de 133 artikelen.

Cijfers per kwaliteit (133 artikelen, samen ruim 90.000 woorden):

| Kwaliteit | Aantal |
|---|---|
| goed | 11 (8 unieke) |
| bruikbaar | 43 |
| mager | 27 |
| stub (leeg) | 28 |
| intern | 20 |
| verouderd | 4 |

## 2. De nieuwe opbouw: drie delen onder één naam

Alles heet **OpenAEC Academy**. Daaronder drie delen:

1. **Leren** (`/academy/`): profielen en cursussen. Hier doe je iets: lessen, opdrachten, toetsen, certificaat.
2. **Wiki** (`/wiki/`): naslag. Eén artikel per onderwerp, gegroepeerd in tien onderwerpen. Hier zoek je iets op.
3. **Bibliotheek** (`/academy/bibliotheek/`): de 23 gescande boeken met de lezer.

Elke pagina toont bovenaan in welk deel je bent en heeft dezelfde drie tabs: Leren, Wiki, Bibliotheek. Het hoofdmenu krijgt één item "Academy" met die drie eronder.

Onder de titel van de Academy en van de Wiki staat de regel "Nederlandse bouwkennis: Bbl, NEN en Eurocodes met Nederlandse bijlage". Die regel staat er nu al en blijft.

### Eén naam en één adres

Advies: de naam wordt **Wiki** en het adres `/wiki/<slug>/`. De naam "Kennisbank" verdwijnt.

Waarom Wiki en niet Kennisbank:

- De 20 beste pagina's staan al op `/wiki/`. De cursussen en de rekenrapport-cursus linken daarheen.
- De startpagina `/wiki/` is al de ene, doorzoekbare ingang voor alles.
- De adressen onder `/kennisbank/` zijn jong. Die omzetten kost het minst.

De slugs blijven gelijk. Alleen het voorvoegsel verandert: `/kennisbank/dordtse-gevels/` wordt `/wiki/dordtse-gevels/`. De Engelse pagina's gaan mee: `/en/kennisbank/...` wordt `/en/wiki/...`.

De auteur staat op elke pagina: de artikelen uit bouw.wiki op naam van Lara, de eigen pagina's op naam van Maarten Vroegindeweij. Bij een samengevoegd artikel staan beide namen. De regel "overgenomen van bouw.wiki, revisie ..." blijft staan.

### Oude adressen laten werken (de site is statisch)

Twee lagen, uit één lijst:

1. Eén bestand `data/wiki-redirects.json` met per oud adres het nieuwe adres. Dat is de enige plek waar je een verhuizing vastlegt.
2. Een script maakt daaruit:
   - `deploy/wiki-redirects.conf` voor nginx, met een echte 301 per adres. Dit bestand moet één keer in de serverconfiguratie worden opgenomen, net als `canonical-host.conf`. Dat gebeurt buiten de repo.
   - een stubpagina op elk oud adres, voor zolang nginx nog niet is aangepast: `noindex`, een `canonical` naar het nieuwe adres, `<meta http-equiv="refresh" content="0; url=...">` en een zichtbare link. Dit is hetzelfde patroon als `open-calculations-studio/`.
3. De stubs komen niet in `sitemap.xml` en krijgen geen `data-i18n`, zodat de bouwscripts ze overslaan. De map `kennisbank` komt in de `SKIP_DIRS` van de scripts die pagina's scannen.
4. `sitemap.xml` bevat nu 316 regels met `kennisbank`. Die gaan eruit en de nieuwe `/wiki/`-adressen erin.
5. `/kennisbank/` zelf verwijst naar `/wiki/`. `/kennisbank/boeken/` en alles eronder verwijst naar `/academy/bibliotheek/`.

## 3. De onderwerpenboom van de Wiki

Tien onderwerpen. Achter elk artikel staat wat ermee gebeurt. **Vet** is een bestaande eigen wikipagina. "Gat" is een artikel dat nog niet bestaat en dat de moeite waard is.

### 1. Constructie: uitgangspunten en normen
- **gevolgklasse-en-betrouwbaarheid**, **ontwerplevensduur**, **materialen-in-de-constructie**, **historische-normen**
- `normen` → herschrijven tot "Het normenstelsel: zo lees je een normcode"
- Contract: **dnr-2025**

### 2. Constructie: belastingen
- **blijvende-belastingen**, **veranderlijke-belastingen**, **windbelasting**, **sneeuwbelasting**, **regenwateraccumulatie**
- Geen artikelen uit bouw.wiki. Dit onderwerp is af.

### 3. Constructie: ontwerp en vuistregels
- **stabiliteit**, **verticale-belastingafdracht**, **vervormingseisen**, **trillingen**, **brandwerendheid**, **conservering-staal**, **montage-en-bouwfase**, **drijfvermogen-en-diepgang**
- `constructieleer-formules-a` → herschrijven tot formuleblad, getallen gelijk trekken met de wikipagina's
- `handboek-voor-de-constructeur` → herschrijven tot "Vuistregels woningbouw"

### 4. Geotechniek en funderen
- `sonderingen-en-grondonderzoek` → herschrijven
- Gat: funderen op staal. Gat: paalfunderingen en het funderingsadvies.
- `geotechniek-b` en `geotechniek-c` worden lesstof (zie 4).

### 5. Tekenen en tekeningstandaard
- **tekeningstandaard** blijft de hoofdpagina. Erin opnemen: `constructietekeningen` (naamgeving, wat de cursus nog niet heeft) en `tekeningcodering` (tekeningnummers).
- Checklists per tekening: de 15 `voorschriften-*`-tabellen, `situatietekening` en `bouwkundige-tekeningen` worden één pagina. Het artikel `voorschriften-tekeningen-klas-1-2-en-3-4` wordt die pagina. "Klas 1, 2, 3" wordt "niveau 1, 2, 3" met uitleg.
- Tekeningen controleren: `controle-stukken-van-derden` + `kwaliteit-tekenwerk` → één artikel.
- Codering: `sfb-codering` blijft, met een inleiding.

### 6. Bouwkunde, detailleren en bouwfysica
- `bouwkundige-details` + `bouwkunde` → één artikel "Bouwkundig detailleren"
- `bouwfouten` → herschrijven tot "Veelgemaakte teken- en rekenfouten", zonder schuldkolom
- Gat: bouwfysica bij de vergunning (Rc en dauwpunt, daglicht, ventilatie, BENG). Hier stonden 5 lege pagina's. Eén goed artikel is genoeg om mee te beginnen.

### 7. Regelgeving en vergunningen
- **bestaande-bouw**, met `archiefonderzoek` erin
- `vergunningen-en-regelgeving-a` + `bestemmingsplan` → herschrijven tot "Vergunningen onder de Omgevingswet: begrippen, loket en rapporten"
- Gat: NEN 2580, oppervlakten meten. Hier stonden 2 lege pagina's.

### 8. Bouwstijlen in Nederland
- Onderwerppagina met tijdlijn: `bouwstijlen`, met de unieke stukken uit `bouwstijlen-in-nederland-950-heden`
- Middeleeuwen: `romaans-950-1250`, `1230-1560-gotiek`
- Renaissance tot classicisme: `1525-1630-renaissance`, `1600-1750-barok`, `1630-1700-classicisme`, `1700-1810-lodewijkstijlen`
- Neostijlen: `1800-1915-neostijlen` (inleiding, met `overzicht-alle-internationale-neostijlen` en `neobarok` erin), `1740-1880-neogotiek`, `1770-1880-neoclassicisme` (met `1800-1820-empirestijl` erin), `1870-1915-neorenaissance`
- 20e eeuw: `art-nouveau`, `1915-1965-functionalisme`, `nederlandse-architectuurbewegingen-van-de-20ste-eeuw`, `nederlandse-lokale-stijlontwikkelingen-in-de-20ste-eeuw` (met `19de-en-20ste-eeuw-sociale-woningbouw` erin)
- Gevels en lokale bouwtradities: `dordtse-gevels`, `oud-hollandse-trapgevels`
- Gaten: rationalisme (Berlage), de bouw na 1945 (wederopbouw, brutalisme, hedendaags). De 7 lege stijlpagina's vervallen tot die artikelen er zijn.

### 9. Architectuurtheorie
- `architectuurtheorie-van-vitruvius`
- Verhoudingen: `verhoudingen-deel-i-introductie` (met deel II erin), `verhoudingen-deel-iii-mysticisme-en-theosofie` (herschrijven: zeg dat het een opvatting is en noem de bron)
- `beknopte-uitleg-over-de-essentie-van-constructies-prof-j-g-wattjes` → koppen erin, link naar het boek in de bibliotheek

### 10. BIM, GIS en open standaarden
- `inb-template` → bijwerken (de tekst kijkt vooruit naar 2025)
- `gis` → herschrijven tot "GIS-begrippen voor de bouw" (RD, BAG, kadaster, WFS en WMS), los van één softwarepakket
- Gat: IFC in het kort. Sluit aan op de cursus "Van tekening naar BIM" die in voorbereiding is.

Na de opschoning telt de Wiki 20 eigen pagina's plus 33 artikelen uit bouw.wiki: 53 artikelen in 10 onderwerpen. Nu zijn het er 153.

## 4. Wat lesstof wordt

Deze clusters zijn geen naslag maar lessen. Ze verhuizen naar Leren.

| Nieuw onder Leren | Komt uit | Opmerking |
|---|---|---|
| Cursus **Bouwstijlen herkennen** | de 16 stijlartikelen uit onderwerp 8 | De artikelen blijven in de Wiki. De cursus is een leesroute per tijdvak met een herkenopdracht aan foto's. Architectuurtheorie is een keuzedeel. |
| Cursus **Constructieleer basis** | `constructieleer-1`, `constructieleer-2`, `ontwerpberekeningen-deel-a-en-b` (+ deel B) | Leerdoelen en de tabel "wat is maatgevend" zijn bruikbaar. De lessen zelf moeten nog geschreven worden. Leest uit onderwerp 2 en 3. |
| Cursus **Geotechniek basis** | `geotechniek-b` (+ C) | Eén les bestaat: grondeigenschappen met een rekenvoorbeeld. Palen ontbreekt. |
| Cursus **Detailleren** | `details-door-de-opleiding-heen`, het artikel over detailleren, de checklist details | De reeks van 19 details is een goede oefenreeks. |
| Cursus **Locatie en vergunning** | `vergunningen-en-regelgeving-a-o1` (+ `opdracht-se-2-1-2`) | De opdracht is goed, maar moet om naar het Omgevingsloket. |
| Profiel **Basis bouwkunde** | `kennisniveau-student-hbo-bouwkunde-jaar-1`, de drie `ibm-semester-*`-pagina's als invoer | De eindtermen zijn een bruikbare lat. De semesterpagina's zelf vervallen. |
| Pagina **Zo werkt de Academy** | `principe-van-leren`, `leerprincipes`, `kennisniveaus` | De opbouw van een les (doel, nut, begrippen, demonstratie, stappenplan, toets) is precies hoe de cursussen al werken. De indeling van studenten in "glad" en "dom" gaat eruit. |
| Keuzeles **Werkhouding** | `geconcentreerd-werken`, `verantwoordelijkheid` | Alleen als de eigenaar dit wil houden. Anders vervalt het. |
| Bestaande cursus **Rekenrapport** | `constructie-afdeling` | Wordt de controlelijst bij les 7. |

De tekencursussen krijgen bij elke les een link naar de bijbehorende checklist uit onderwerp 5:
- Bouwtekeningen les 1 → schetsontwerp, voorlopig en definitief ontwerp
- Bouwtekeningen les 5 → bestektekening
- Bouwtekeningen les 6 → werktekening
- Constructietekeningen → palenplan, funderingsplan, vloerenplan, kapplan, betonwapening

## 5. Samenvoegen, laten vervallen en naar de bibliotheek

Aantallen per actie (133 artikelen):

| Actie | Aantal | Wat het is |
|---|---|---|
| behouden | 16 | blijft een artikel, met kleine correcties |
| herschrijven | 18 | blijft een artikel, maar wordt echt bewerkt |
| samenvoegen | 35 | gaat op in een ander artikel, oud adres verwijst door |
| omzetten naar les | 9 | wordt lesstof onder Leren |
| naar boeken | 12 | hoort bij de bibliotheek |
| verwijderen met redirect | 43 | vervalt, oud adres verwijst door |

Samenvoegen, de grote groepen:
- 17 pagina's met checklists per tekening → 1 pagina
- 3 kopieën: `1584-1795-dordtse-gevels`, `1895-1915-art-nouveau` en `oud-hollandse-trapgevels-1200-1750` vervallen. De versie zonder jaartal in het adres blijft.
- `bouwstijlen-in-nederland-950-heden` herhaalt 10 artikelen. Ongeveer 1.170 van de 12.900 woorden zijn uniek (Romaans, Lodewijkstijlen, Amsterdamse School, Nieuwe Haagse School, Bossche School). Die stukken eerst overzetten, dan laten vervallen.
- `de-essentie-van-constructies-dr-j-g-wattjes` zit geheel in de langere versie.
- `geotechniek-c`, `ontwerpberekeningen-deel-b` en `opdracht-se-2-1-2` zijn bijna-kopieën van hun buurman.

Vervallen, de grote groepen:
- 28 lege pagina's (een zin of alleen koppen)
- 3 kopieën
- 6 pagina's van een externe hbo-opleiding (semesters, portfolio, wiskunde)
- 3 pagina's met afspraken voor één commercieel softwarepakket
- 1 pagina die niet op een openbare site hoort (`integriteit`)
- 1 kortere versie van een ander artikel (`de-essentie-van-constructies-dr-j-g-wattjes`)
- 1 pagina die al in de Tekeningstandaard staat (`tekeningen-en-modellen-per-fase`)

Naar de bibliotheek:
- De 10 losse OCR-pagina's van "Berekening van Constructies" verwijzen naar de lezer van dat boek. Het hele boek staat er al.
- `openbooks` wordt het blok "Over deze collectie", met de zin over rechten.
- `bronnen` wordt het blok "Verder lezen".

## 6. Plan in drie fasen

### Fase 1: structuur, navigatie en opruimen (69 artikelen geraakt)

- Naam en adres kiezen, redirectlijst en script maken.
- Menu: Academy met Leren, Wiki, Bibliotheek. Eén boekenpagina.
- 43 artikelen laten vervallen met redirect.
- 12 artikelen naar de bibliotheek.
- 6 kopieën en bijna-kopieën samenvoegen (`bestemmingsplan`, `bouwstijlen-in-nederland-950-heden`, `constructietekeningen`, `geotechniek-c`, `ontwerpberekeningen-deel-b`, `opdracht-se-2-1-2`).
- 4 dringende herschrijvingen: `vergunningen-en-regelgeving-a` (verouderd recht), `principe-van-leren` (toon), `sonderingen-en-grondonderzoek` (cursus linkt ernaar), `bouwstijlen` (startpagina van het grootste onderwerp).
- 4 artikelen met veel afbeeldingen: rechten nalopen (`art-nouveau`, `dordtse-gevels`, `oud-hollandse-trapgevels`, `verhoudingen-deel-i-introductie`).
- De 20 eigen wikipagina's in de tien onderwerpen hangen. Dat is alleen een label per pagina.

Werk: veel artikelen, weinig schrijfwerk. Het meeste is een script en een lijst.

### Fase 2: per onderwerp samenvoegen en herschrijven (54 artikelen)

- 28 samenvoegingen, die uitkomen op 10 doelpagina's. De grootste is de pagina met checklists per tekening.
- 13 herschrijvingen.
- 12 artikelen blijven met kleine correcties: lege koppen weg, plaatshouders weg, foute koppen goed, jaartallen gelijk.
- 1 artikel wordt de controlelijst in de cursus Rekenrapport.
- In de cursussen Bouwtekeningen en Constructietekeningen de links naar de checklists zetten.

Volgorde per onderwerp: eerst 5 (tekenen, raakt twee cursussen), dan 8 (bouwstijlen, het meeste volume), dan 7, 6, 3, 9, 10.

### Fase 3: nieuwe cursussen (10 artikelen)

- 5 nieuwe cursussen en 1 profiel uit de tabel in hoofdstuk 4. Daar gaan 9 artikelen in op.
- 1 artikel (`gis`) wordt een nieuw wikiartikel.
- De artikelen leveren leerdoelen, één uitgewerkte les en een paar opdrachten. Het meeste lesmateriaal moet nieuw geschreven worden.
- Ongeveer 8 nieuwe wikiartikelen voor de gaten uit hoofdstuk 3.
- Begin met Bouwstijlen herkennen. Daar is het materiaal bijna compleet: 16 artikelen, ruim 30.000 woorden.

## 7. Wat de eigenaar moet beslissen

1. **Naam.** Wiki (advies) of Kennisbank. Eén van de twee verdwijnt uit menu, titels en adressen.
2. **Rechten op beeld en boeken.** Vier artikelen hebben samen 163 afbeeldingen zonder bron. Enkele zijn vrijwel zeker beschermd. Weghalen tot de bron bekend is, of laten staan? Zie `problemen.md` onder f.
3. **De pagina's over werkhouding en leren.** Herschrijven tot één pagina en één keuzeles (advies), of helemaal weg. `integriteit` gaat in beide gevallen weg.
4. **De hbo-leerlijn.** De pagina's van de externe opleiding vervallen. Wil de Academy zelf een profiel "Basis bouwkunde" met die eindtermen, of blijft het bij losse cursussen?
5. **Licentie van de overgenomen tekst.** Op de pagina's staat alleen dat tekst en beeld van de oorspronkelijke auteurs zijn. Onder welke licentie mag de Academy ze bewerken en samenvoegen, en hoe staat de auteur (Lara) op een samengevoegd artikel?
