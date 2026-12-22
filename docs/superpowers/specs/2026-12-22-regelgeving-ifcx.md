# Regelgeving in de wiki: bron, opbouw en IFCX-schema

Datum: 22 december 2026 · Issue: OpenAEC-Foundation/website#128

De wiki bevat de volledige tekst van het Besluit bouwwerken leefomgeving (Bbl)
en zijn voorgangers: Bouwbesluit 2012, Bouwbesluit 2003 en het eerste
Bouwbesluit (1992). Dit document legt vast waar de tekst vandaan komt, hoe de
generator werkt, hoe de categorieën van de viewer worden afgeleid en hoe de
IFCX-bestanden zijn opgebouwd.

## Bron

Wetten en besluiten zijn vrij van auteursrecht (Auteurswet, artikel 11). De
tekst komt uit het Basiswettenbestand (BWB), de bron achter
wetten.overheid.nl:

    https://repository.officiele-overheidspublicaties.nl/bwb/<BWB-id>/manifest.xml
    https://repository.officiele-overheidspublicaties.nl/bwb/<BWB-id>/<datum>_0/xml/<BWB-id>_<datum>_0.xml

| Regeling | BWB-id | Geldig | Versie in de wiki |
|---|---|---|---|
| Besluit bouwwerken leefomgeving | BWBR0041297 | vanaf 1 januari 2024 | de versie die geldt op de dag van ophalen (nu 2 december 2026) |
| Bouwbesluit 2012 | BWBR0030461 | 1 april 2012 t/m 31 december 2023 | 7 september 2023, de laatste |
| Bouwbesluit 2003 | BWBR0012727 | 1 januari 2003 t/m 31 maart 2012 | 1 januari 2011, de laatste volledige |
| Bouwbesluit (1992) | BWBR0005321 | 1 oktober 1992 t/m 31 december 2002 | 1 januari 2000, de enige in het BWB |

Van het Bouwbesluit 2003 staat in het BWB ook een versie van 1 april 2012: daarin
zijn 486 van de 490 artikelen vervallen. Die versie is niet gebruikt.

De XML zelf (ongeveer 22 MB voor de vier teksten) staat niet in de repo. Wat
bewaard wordt is de ontlede tekst in `data/regelgeving/<slug>.json`. Elke
pagina en elk databestand noemt de bron, het BWB-id en de versiedatum, en zegt
dat de officiële publicatie de gezaghebbende tekst is.

Niet opgenomen: de ministeriële regelingen bij deze besluiten (Omgevingsregeling,
Regeling Bouwbesluit 2012 BWBR0031022, Regeling Bouwbesluit 2003 BWBR0014319) en
de nota's van toelichting.

## Generator

`node scripts/build-regelgeving.js` bouwt alles opnieuw uit de bewaarde JSON.
Met `--fetch` wordt de XML opnieuw opgehaald (`--cache <map>` bewaart haar
buiten de repo, `--refresh` haalt ook op wat er al staat). `--check` schrijft
niets en eindigt met code 1 als er bestanden zouden wijzigen. Een tweede run
zonder nieuwe brongegevens schrijft 0 bestanden.

| Bestand | Inhoud |
|---|---|
| `scripts/regelgeving/xml.js` | kleine XML-lezer zonder afhankelijkheden |
| `scripts/regelgeving/model.js` | XML naar het tekstmodel (structuur, artikelen, leden, lijsten, tabellen, afbeeldingen, verwijzingen) |
| `scripts/regelgeving/afleiding.js` | de categorieën: gebruiksfunctie, soort bouwen, thema |
| `scripts/regelgeving/paginas.js` | HTML van de pagina's; navigatie, footer en versienummers komen van `wiki/stabiliteit/index.html` |
| `scripts/regelgeving/ifcx.js` | het IFCX-document |

Uitvoer: `data/regelgeving/<slug>.json`, `.ifcx` en `.zoek.json`,
`data/regelgeving/index.json` (catalogus), `wiki/regelgeving/**`,
`en/wiki/regelgeving/index.html` en de regels in `sitemap.xml`.

Een tekstpagina is een hoofdstuk. Is dat groter dan ongeveer 230 kB aan
inhoud, dan wordt het gesplitst in afdelingen, en een te grote afdeling in
paragrafen.

## Categorieën

Niets is per artikel met de hand toegekend.

**Gebruiksfunctie.** Het Bbl, het Bouwbesluit 2012 en het Bouwbesluit 2003
hebben aansturingstabellen: per gebruiksfunctie een rij, per lid van een
artikel een kolom, en in de cel het lidnummer (geldt) of een streepje (geldt
niet). De generator herkent zo'n tabel aan de kop `gebruiksfunctie` met de
rijen `artikel` en `lid`, en leest per kolom welke gebruiksfuncties het lid
aanwijst. Een gebruiksfunctie telt als aangewezen zodra één van haar
onderverdelingen (bijvoorbeeld "woonfunctie in een woongebouw") het lid
aanwijst; welke onderverdelingen dat zijn wordt bewaard en getoond. Een rij
"alle niet hierboven genoemde gebruiksfuncties" geldt voor de functies die de
tabel niet eerder noemt.

Controle: een markering herhaalt het lidnummer van haar kolom. Past een
markering niet bij de kolomkop, dan wordt die kolom niet gebruikt; geldt dat
voor meer dan een derde van de kolommen, dan is de tabel in de bron
verschoven en wordt ze helemaal niet gebruikt. Wat niet gelezen kon worden
staat in `meta.afleiding` van de JSON.

Artikelen die in geen tabel staan (algemene bepalingen, aansturingsartikelen,
procedures, overgangsrecht) krijgen geen gebruiksfunctie. De viewer toont ze
als "niet aangestuurd" en raadt niet.

Het Bouwbesluit van 1992 kent geen gebruiksfuncties. Daar volgt het filter de
hoofdstukken: woningen en woongebouwen en woonwagens (woonfunctie), niet tot
bewoning bestemde gebouwen (de tien gebruiksfuncties voor gebouwen behalve de
woonfunctie), de titels voor kantoorgebouwen en logiesgebouwen, en bouwwerken
geen gebouw zijnde. De afleiding heet dan `structuur`.

**Soort bouwen** (nieuwbouw, bestaande bouw, verbouw, gebruik, bouw- en
sloopwerkzaamheden) en **thema** (veiligheid, gezondheid, duurzaamheid,
bruikbaarheid, toegankelijkheid, installaties, gebruik) volgen uit de koppen
boven het artikel. Voor soort bouwen telt de dichtstbijzijnde kop met een
trefwoord; een artikel met de titel "Verbouw" (Bouwbesluit 2012) is verbouw.
Voor thema tellen hoofdstuk, afdeling en titel samen. Energiezuinigheid en
milieu vallen onder duurzaamheid.

## IFCX

Elke regeling is één IFCX-document (`ifcx_alpha`): `header`, `imports` (leeg),
`schemas` en een platte lijst `data` met één node per regeling, hoofdstuk,
afdeling, paragraaf, bijlage, artikel en lid. Het bestand heeft één node per
regel en is geldige JSON.

    header.id        urn:openaec:regelgeving:<slug>
    header.dataVersion, header.timestamp   de versiedatum van de tekst
    header.openaecProfile                  openaec-regulation:0.1

### Paden

    /regelgeving/<slug>                          de regeling
    /regelgeving/<slug>/hoofdstuk-4              hoofdstuk, afdeling, paragraaf, bijlage
    /regelgeving/<slug>/art-4.17                 artikel
    /regelgeving/<slug>/art-4.17/lid-2           lid

De sleutel van een structuurdeel is `<soort>-<nummer>` (`afdeling-4-2`,
`paragraaf-4-2-2`, `bijlage-i`). Komt een nummer vaker voor, zoals de
afdelingen van het Bouwbesluit 1992 die per hoofdstuk opnieuw tellen, dan
staat de sleutel van de ouder ervoor (`hoofdstuk-ii-afdeling-1`). De sleutel
van een artikel is `art-<nummer>`. Dezelfde sleutels zijn de ankers op de
pagina's. `children` volgt de structuur van de tekst: een regeling heeft
hoofdstukken, een hoofdstuk afdelingen of artikelen, een artikel leden.

### Attributen

Alle attributen staan in `schemas`, zodat een lezer ze kan controleren.

| Attribuut | Op | Velden |
|---|---|---|
| `openaec::label` | elke node | leesbare naam |
| `openaec::regulation::document` | regeling | `title`, `officialTitle`, `identifier` (BWB-id), `kind`, `language`, `jurisdiction`, `versionDate`, `validFrom`, `validTo`?, `status` (`geldend` of `vervallen`), `replaces`?, `replacedBy`?, `sourceUrl`, `sourceXml`, `notice` |
| `openaec::regulation::section` | hoofdstuk, afdeling, paragraaf, titel, bijlage | `kind`, `label`, `number`, `title`, `status`, `sourceUrl`? |
| `openaec::regulation::article` | artikel | `number`, `title`, `status` (`goed`, `vervallen`, `nogniet`), `sourceUrl`, `versionDate`, `page` |
| `openaec::regulation::paragraph` | lid | `number`, `status`? |
| `openaec::regulation::text` | lid, artikel zonder leden, structuurdeel met eigen tekst, regeling (aanhef en slot) | `text` (platte tekst, onderdelen op eigen regels), `tables`?, `images`? |
| `openaec::regulation::appliesTo` | artikel en lid | `derivation` (`aansturingstabel`, `structuur` of `none`), `source`?, `gebruiksfuncties`?, `partial`?, `soortBouwen`, `themas`, `steeringArticle`? |
| `openaec::regulation::references` | artikel, structuurdeel | lijst van `{ label, target? , document?, path?, url? }` |
| `openaec::links` | artikel | `{ relation: "references", target }` voor verwijzingen binnen hetzelfde document |

Een tabel in `text.tables` heeft `title`?, `columns`, `steering`? (waar voor
een aansturingstabel), `header` en `rows`; een cel is `{ text, colSpan?,
rowSpan? }`.

`appliesTo.gebruiksfuncties` ontbreekt als er niets is afgeleid; `derivation`
is dan `none`. Een lege lijst betekent: afgeleid, en voor geen enkele
gebruiksfunctie aangewezen. `partial` noemt per gebruiksfunctie de
onderverdelingen waarvoor het lid geldt, als dat niet alle zijn.

Een verwijzing naar een artikel in dezelfde regeling heeft `target` (een pad
dat bestaat; de lader controleert dat). Een verwijzing naar een van de andere
drie regelingen heeft `document` en `path`. Een verwijzing naar een andere wet
heeft `url`.

### Controle

De vier bestanden zijn gecontroleerd met `ifcx-reference validate` uit de
repo ifcx-explorer, elk als pakket met één document en profiel `ifcx-alpha`:
geen fouten, geen waarschuwingen, alle attributen door het schema gedekt en
alle verwijzingen (`children`, `target`) bestaand.

## Aansluiting op de wiki

`scripts/build-wiki-index.js` loopt alle `wiki/**/index.html` af. De
regelgevingspagina's zijn geen wikiartikelen en moeten daar worden
overgeslagen, zoals de boeken en de auteurspagina's. Voor de zoekindex en een
tegel op de startpagina van de wiki is `data/regelgeving/index.json` bedoeld:
per regeling de titel, de samenvatting, de URL, de periode en de aantallen.
