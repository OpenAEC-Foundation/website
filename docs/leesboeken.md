# Lezen in de bibliotheek

De Nederlandse bibliotheek staat in `academy/bibliotheek/`. De Engelstalige bediening staat in `en/academy/bibliotheek/`. De boeken behouden hun oorspronkelijke taal.

## Gebruik

- **Inhoud** toont hoofdstukken, paragrafen en bladwijzers. Met `/` zoek je in de tekst van het geopende boek. De pijltjestoetsen gaan naar het vorige of volgende leesblad.
- **Opmaak** regelt de typografie, het papier, de kolommen, de marges en de zetspiegel. Hier kun je een blad, hoofdstuk of boek afdrukken en de tekst als Markdown opslaan.
- **Naast scan** toont het bijbehorende deel van de scan. **Scan** opent de volledige opname met zoom, overzicht en download. **Leesstand** brengt je terug bij de tekst.
- **Bewerk** bewaart je eigen tekst in deze browser. Met **Brontekst** en **Bewaar** verwijder je de eigen versie van dat blad. Een bewerkopdracht kopieert de opdracht en de tekst naar het klembord. De lezer stuurt niets naar een taalmodel. Plak het bewerkte resultaat terug in het tekstvak.
- Op localhost verwijst **Bewerk** ook naar de lokale Codex-redactie en IFCCAD op poort 8765. Bij losse vectortekeningen staat de CAD-koppeling in de vergrote weergave. Deze koppelingen werken alleen als de lokale Open Books-server draait.
- Leespositie, bladwijzers, opmaak en tekstwijzigingen staan in lokale browseropslag. Het delen van een link geeft de vindplaats door. Exporteer Markdown om eigen tekst te bewaren buiten de browser.

## Adressen en bronnen

`/academy/bibliotheek/lezen/?boek=wattjes-1&p=28&zijde=R` verwijst naar de rechterhelft van de 28e opname, gedrukte bladzijde 35 met figuur 53a. Voeg `&scan=1` toe voor de oorspronkelijke foto. Het veld onder de leesuitgave werkt met gedrukte bladzijden waar die beschikbaar zijn. Bij scans met twee helften staat er anders bijvoorbeeld 6L of 6R. Een scan kan meer dan één leesblad bevatten. Bron-ID's zoals `027R` volgen de bestandsnummering van de collectie, die soms bij nul begint.

De site gebruikt een bestand per boek met tekst, uitsneden en inhoudsopgave. De overige bronbeelden komen van de vastgelegde Open Books-versie op GitHub. Van het pdf-bestand van Nazari staan 16 webafbeeldingen bij de site. Bij uitval van een tekstbestand opent de scanlezer.

De editie omvat 24 uitgaven, 5.347 bronbeelden en 8.404 leesbladen. Alle boeken hebben een opgemaakte uitgave: blad voor blad zoals gedrukt, met iedere tekening op haar plaats (zie hieronder). De scan blijft ernaast beschikbaar. OCR kan vooral in formules, maatvoering, tabellen en bijschriften fouten bevatten. Bladzijde 64 en 65 van Wattjes III ontbreken in de bron. Van Vandepitte I is blad 584 afkomstig uit de map van deel III.

## Opgemaakte uitgaven

- Alle boeken staan er blad voor blad zoals ze gedrukt zijn: dezelfde zetspiegel, regelval en paginanummers. Een deel van Wattjes opent met zijn eigen linnen band.
- De tekst bestaat uit echte letters, woord voor woord op de oorspronkelijke plaats. Een woord dat de tekstherkenning niet zeker heeft (en iedere formule) blijft als scan zichtbaar, met daaroverheen onzichtbare tekst om te zoeken en te kopiëren.
- Tekeningen en foto's komen standaard uit de scan. Klik op een tekening en kies **Digitaliseren**: de vectortekening (SVG) komt op dezelfde plaats te staan. **Toon de scan** zet haar terug. Bij **Opmaak** kunnen alle tekeningen in één keer om. Foto's blijven beeld, omdat er in lijnen weinig van overblijft.
- **Vergroten** opent de tekening in een eigen venster: zoom met Ctrl + scrollen (op de muis), knijpen of de knoppen, en verschuif door te slepen. Bij het wisselen tussen scan en vectortekening blijft de uitsnede staan.
- Een vectortekening bestaat uit herkende objecten in eigen groepen: `lijn`, `stippellijn` (één lijn met een streeppatroon), `boog`, `cirkel`, `arcering` (vlak met een patroon) en `vlak`. Wat niet zeker herkend is, zoals letters, houdt in `inkt` de vorm van de scan. Zo valt er niets weg.
- Op een breed scherm staan twee bladen naast elkaar, met de even bladzijde links; met **Twee bladen** zet je dat uit. Op een telefoon vallen de lege marges weg.
- Figuurnummers, paragrafen, bladzijden en verwijzingen naar andere delen zijn links. `?boek=wattjes-4&fig=201` gaat naar een figuur en `&blz=98` naar een gedrukte bladzijde. Begrippen met een eigen artikel verwijzen naar de wiki.
- Handmatige verbeteringen (figuurnummers, bijschriften, een foto die een tekening is, het blad met de band) staan in `scripts/boekopmaak-correcties.json`. Een bijschrift dat de tekstherkenning miste heeft geen eigen nummer; de verwijzing springt dan naar het blad van de vorige of volgende figuur.

In boeken met veel formules (Vandepitte, Potma, Bernoulli en de betonvoorschriften) blijven formules, getallen, symbolen en losse letters altijd het beeld van de scan: een verkeerd herkend cijfer zou ongemerkt fout zijn. Alleen gewone woorden zijn gezet. Aantekeningen in de scan kunnen als vlekjes zichtbaar blijven.

Instellingen per boek in `scripts/boekopmaak-correcties.json`:

| Sleutel | Betekenis |
|---|---|
| `nummers` | figuurnummering: `punt` (13.03.07), `letter` (C-13) of `los` (begint per paragraaf opnieuw); standaard doorlopend |
| `letter` | lettersoort in de lezer: `times`, `modern`, `baskerville`; standaard die van Wattjes |
| `formules` | boek met formules: twijfel blijft scan, geen EPUB |
| `inkt` | grens tussen papier en inkt; hoger houdt dunnere lijnen vast |
| `ruim` | regels en kopjes buiten de zetspiegel horen bij het blad |
| `marge` | extra strook links, boven, rechts, onder naast de zetspiegel, voor artikelnummers in de kantlijn |
| `uitloop` | de zetspiegel groeit mee met brede tabellen, kopregels en bijschriften langs de kant; voor een heel boek of voor één blad |
| `wit` | per blad: vakken `[x0, y0, x1, y1]` in scanpunten die wit worden, voor een schaduw of vouw over het papier |
| `extra` | per blad: tekeningen die de herkenning miste, als `[nummer, [x0, y0, x1, y1]]` in scanpunten |
| `zonder` | per blad: namen van figuren die geen tekening zijn (een tabel, een los stuk) en in de scan blijven |
| `streep` | hoe bleek een min-, is- of breukstreep mag zijn om nog aangezet te worden; laag (0,02) voor een lichte druk |
| `strak` | de scan is al binnen het papier gesneden; geen rand opruimen |
| `heel` | digitaal gemaakt boek: het blad blijft zoals het is, met vindbare tekst eroverheen |
| `voorblad`, `omslag`, `leeg`, `tekst`, `platen` | het blad met de band, een papieren omslag, lege bladen, bladen met alleen tekst, platenboek |

Een dubbele scan wordt in de vouw van het boek geknipt, niet in het midden van het beeld: `box` in `data/leesboeken/<boek>.json` geeft per blad `[x0, y0, x1, y1]`, en de rechterkant van het linkerblad is de linkerkant van het rechterblad. Ligt een boek scheef op de scanner, kies de knip dan op de onderkant van de vouw. Controleer na een nieuwe knip of er geen letters van de bladzijde ernaast op het blad staan en of de laatste letters van de regels er nog zijn; herken daarna de tekst van dat blad opnieuw, want een afgesneden regel blijft anders in de tekst en de zoekfunctie staan. Platen die over de vouw doorlopen blijven twee helften.

Per deel zijn er drie uitvoermappen in `data/leesboeken/`. Pas ze niet met de hand aan:

| Bestand | Inhoud |
|---|---|
| `opmaak/wattjes-<n>.json` | tekst per blad in leesvolgorde (voor zoeken en Markdown), bladmaten, en maat en nummers van iedere figuur |
| `bladen/wattjes-<n>/<blad>.json` | `s` maat, `t` regels `[grondlijn, korps, soort, [[x, breedte, woord, stijl]]]`, `b` plaats van de ondergrond, `f` figuren `[bestand, x, y, breedte, hoogte]`. Stijl 0 romein, 1 cursief, 2 vet; vanaf 4 is het woord onzeker |
| `bladen/wattjes-<n>/<blad>.webp` | de scan zonder de woorden die als letters worden gezet |
| `figuren/wattjes-<n>/*.svg` | de vectortekeningen |

Opnieuw bouwen gaat per deel, met Python 3.12, Pillow, NumPy, SciPy, scikit-image, Shapely en Numba:

```sh
python scripts/build-boekopmaak.py 4 <werkmap>
python scripts/build-boektekeningen.py 4 6 --alles
```

Bij de rekenboeken (`formules` in `scripts/boekopmaak-correcties.json`) blijven getallen, tekens en formules het beeld van de scan. Een teken dat te licht gedrukt is wordt als geheel vakje opgehaald (`ophalen` in `boekblad.py`), nooit alleen de liggende streep: anders leest een plus als een min. Of een woord met s, o, v, w, z, c of u een hoofdletter heeft beslist de hoogte op de scan (`kapitaal`), behalve aan het begin van een zin of alinea. Vaste leesfouten van een boek staan in `woorden`, de ruimte voor artikelnummers in de kantlijn in `marge`. Kijk na een wijziging een paar bladen na naast de scan, vooral de tekens.

Welke tekeningen klaar zijn staat als `vectors` in `opmaak/wattjes-<n>.json`; bij de andere toont de lezer alleen de scan. Het tweede script zet de tekeningen van de bladen om (`scripts/boekherken.py`); het getal is het aantal processen. Zonder `--alles` maakt het alleen wat nog ontbreekt.

Een figuur die is nagetekend staat als korte beschrijving in `data/leesboeken/tekeningen/wattjes-<n>/<figuur>.txt`. `python scripts/build-boekifccad.py 4` maakt daar IFCCAD en SVG van, met echte lagen, maatlijnen, arceringen en teksten. Deze versie gaat voor op de automatische. `python scripts/boektekening-hulp.py` helpt bij het natekenen: `kijk` toont de scan met een maatraster, `pas` schuift lijnen op de inkt en `meet` legt de natekening over de scan en geeft de dekking.

De omslagen van de reeks van Wattjes komen uit `scripts/build-wattjes-omslagen.py` en `.cjs` (nodig: playwright); de oude band staat in de lezer. De andere boeken krijgen hun omslag van `scripts/build-boekomslagen.py <werkmap> [boek…]` (snijdt de tekening uit het opgemaakte blad) en daarna `node scripts/build-boekomslagen.cjs <werkmap> [boek…]` (linnen en goud, 640 × 896). Welke tekening, titel en kleur het zijn staat in `scripts/boekomslagen.json`. Voor Nazari is een beeld van het 3D-model nodig (`gevel.png` in de werkmap).

De werkmap bevat per deel `w<n>/p/<blad>.png` (losse bladen), `w<n>/o/<blad>.json` (herkende regels met plaats) en `svg<n>/<scan>.svg` (de vectorscans uit de release `boeken-2026-12`).

## Tekeningen per boek

`/academy/bibliotheek/tekeningen/?boek=…` (NL en EN) toont alle tekeningen van een boek als raster; een blokje **3D** opent het model. De knop op de tegel van het boek en deze pagina komen uit `build-boeken.js`, de lijst per boek staat in `data/leesboeken/platen/<boek>.json`. `shared/boek3d/platen.js` tekent de pagina.

Elke omgezette tekening is te downloaden als IFCCAD, of alle tekeningen van een boek samen als ZIP. De bestanden worden in de browser gemaakt door `shared/boek-ifccad.js` (IFCCAD-vorm 0.15), dus er staat niets dubbels op de server:

- lijnen die op een haar na recht zijn worden recht, hoeken sluiten en wat rondloopt wordt een gesloten vorm;
- de lagen volgen de tekening: contour, dunne lijn, hartlijn, verborgen lijn, arcering, gevuld vlak, schrift en tekst;
- een plaat met meer tekeningen wordt gesplitst: elk aanzicht, elke doorsnede en elk detail is een eigen blok;
- herkende woorden zijn echte tekst. Ze staan in `data/leesboeken/woorden/<boek>.json`, gemaakt met `python scripts/build-boekwoorden.py <boek> <werkmap>`. Alleen woorden die ook in de lopende tekst voorkomen doen mee; getallen en twijfelgevallen blijven de inkt van de scan.

De maat is die van het blad (geen eenheid), want de schaal staat niet bij elke tekening. Een bestand controleren kan in de [IFCCAD Explorer](https://ifccad-explorer.open-aec.com/). De nagetekende figuren schrijft `build-boekifccad.py` weg via `boekifccad-schrijf.cjs`, met dezelfde schrijver.

## 3D-modellen

Tekeningen van bouwdelen hebben een knop **3D**: in alle delen van Wattjes, in Zwiers, Bosboom, Gugel en Paneeldeuren. `/academy/bibliotheek/modellen/` (NL en EN) toont alle modellen bij elkaar, met een zoekveld en een filter per boek; `?boek=…&model=…` opent er een. Het venster toont links de tekening en rechts het model, even groot (op een telefoon onder elkaar); **2D** en **3D** onderin geven een van beide de hele breedte. Links kies je tussen de 2D-tekening van het model en de tekening uit het boek. Op `/academy/bibliotheek/tekeningen/` staan ze ook in de tegel naast elkaar, met het beeld uit `data/leesboeken/3d/beeld/`. Rechts kun je draaien, doorsnijden, de onderdelen uit elkaar schuiven, een onderdeel aanklikken en verbergen, van onderen kijken, een gravurestijl kiezen en het model als IFCX downloaden (`shared/boek3d/ifcx.js`: elk onderdeel een eigen object met naam, materiaal, kleur en vorm in meters, met alleen begrippen uit de schema's van buildingSMART en OpenUSD). De **2D-tekening** is een werktekening: vooraanzicht, zijaanzicht, bovenaanzicht, doorsnede en isometrie, met alleen de zichtbare lijnen, een arcering per materiaal en de gebruikte staalprofielen. Die is te downloaden als IFCCAD (in millimeters, een blok per aanzicht en daarin een blok per onderdeel) en als SVG.

Alles staat in `shared/boek3d/`, zonder bibliotheek van buiten:

| Bestand | Inhoud |
|---|---|
| `kern.js` | materialen en bouwstenen (blok, profiel, draaiwerk, balk, gewelf, metselverband) in meters |
| `klassiek.js`, `timmer.js`, `staal.js` | gedeelde onderdelen: zuilen en lijsten, kappen/trappen/deuren/ramen, profielen/buizen/bouten |
| `profielen.js` | gewalste profielen uit de bibliotheek (INP, UNP, DIN, Differdinger, hoekstaal, T), gemaakt met `node scripts/build-boekprofielen.js` |
| `aanzicht.js` | de 2D-werktekening van een model |
| `<boek>.js` | de modellen van een boek, met de naam van de tekening als sleutel |
| `viewer.js`, `viewer.css`, `laden.js`, `modellen.js` | tekenen met WebGL2, het venster, laden per boek en de modellenpagina |

In de viewer (`shared/boek3d/viewer.js`) kies je een onderdeel door erop te klikken: naam, buitenmaat, verbergen of alleen dat onderdeel tonen. Elk model heeft het label "Concept, eerste versie" en een feedbackpaneel. Een melding gaat naar Open Feedback Studio (app `website`) en wordt een openbaar issue, met het gekozen onderdeel en een link die het model in dezelfde stand opent (`modellen/?boek=&model=&deel=&stand=`). Het nummer in `deel` kan verschuiven als een model opnieuw wordt gemaakt.

De plattegronden van het metselwerk in deel 1 (per laag) komen uit de tekeningen: `python scripts/build-boekstenen.py wattjes-1 <werkmap>` leest ze (recepten in `scripts/boekstenen-recepten.json`), knipt drieklezoren die tegen elkaar liggen op de getekende lijn en zet alles op baksteenmaat met overal 10 mm voeg (`scripts/boekvoegen.py`). Een tekening die niet te lezen is, staat met de hand overgenomen onder `met de hand` in de recepten. Wat niet op het raster past, zoals een boog, houdt zijn vorm; alleen de zijden schuiven. De werkmap bewaart de herkenning, zodat een tweede keer snel gaat. Opties achter `|` in een recept, zoals `vrij=1` (niet op maat zetten) en `club=15` (minder snippers samenvoegen, voor losse schetsen), staan bovenin het script. Draai daarna `build-boek3d.cjs` en `build-boek3d-beelden.cjs wattjes-1 --alles`. In de viewer gaan bij **Uit elkaar** eerst de lagen omhoog en daarna schuiven de stenen opzij; de mortel verdwijnt dan.

De gevels, bogen, strekken en muurafdekkingen van deel 1 worden niet overgetrokken maar opgebouwd: `python scripts/build-boekgevels.py [figuur …]` legt per figuur het metselwerk in verband (kop 110, strek 220, laag 65 mm, met voeg) om de bogen, natuursteen en kozijnen heen, met de maten van de tekening. Draai het na `build-boekstenen.py`. De bouwstenen staan in `scripts/boekgevels.py`; de vormen in de gegevens (`s: "opbouw"`) tekent `opbouw` in `kern.js`.

De platen van Gugel gebruiken dezelfde vormen: `python scripts/build-gugel3d.py [blad …]` schrijft per plaat `data/leesboeken/3d/gugel-platen/<blad>.json`; de browser haalt alleen de plaat op die opengaat. Elke figuur staat in het model op haar plaats op het blad: één beeldpunt van de plaat is 1 mm. Zonder bladen bouwt het script alles opnieuw, in enkele seconden.

| In `scripts/gugel3d/` | Inhoud |
|---|---|
| `i_01_lijsten.py`, `i_02_kroonlijsten.py`, … | de platen zelf, per deel van het boek: `@blad('<sleutel>', '<titel>', (draai, hoogte), <hoogte van de plaat>)` met per figuur de maten uit de tekening |
| `basis.py` | profielen als tekst (`pad`, `volg`), lijsten in verstek de hoek om, metselwerk in verband |
| `gevel.py` | gevelonderdelen: `Gevel` met kroonlijst, omlijsting, fronton, boog, zuil, pilaster, balusters, raam en deur |
| `snede.py` | doorsneden: afgesneden steen, baksteenlagen, muizentand, klossen, diamantblokken |
| `loof.py` | beeldhouwwerk uit bolle bladen, stelen en krullen: palmet, acanthus, slinger, krans, rankwerk, wijnblad |
| `beeld.py` | koppen, profielkoppen, torso, vleugels en vazen |
| `scan.py` | `beeldwerk` maakt van een getekend figuurreliëf een hoogteveld; gebruik het alleen voor beelden en taferelen die niet uit vormen op te bouwen zijn |
| `inpak.py` | slaat herhaling één keer op en legt de helften van een vlak met een gat als één onderdeel vast |

Een profiel is een tekst met de punten van de plaat. `x,y` is een recht stuk, `Hx,y` en `Vx,y` zijn een kwartrond dat horizontaal of verticaal begint, `Sx,y` en `Rx,y` een ojief, `Th:x,y` een kraal, `^h:x,y` een boog met pijl h, `Acx,cy,x,y,±` een boog om een middelpunt en `Bx1,y1,x2,y2,x,y` een vloeiende kromme. Platen tot en met I.14 volgen de inkt met `~x,y` en `!x,y` (`scripts/boekprofielen.py`). De leden van een lijst in aanzicht zijn letters met `hoogte±sprong`, van onder naar boven: `r` band, `p` schuin, `k` kwartrond, `h` hol, `o` en `z` ojief, `t` kraal, `s` groef. De vormen in de gegevens staan beschreven bij `opbouw` in `kern.js`.

Meet de plaat na, bouw de vorm met de bouwstenen en leg het beeld naast de scan; trek geen inkt over. Met `GUGEL_KIJK=<map>` komt per blad een beeld van de plaat met de gebruikte lijnen in rood; kijk dat na voordat je een blad vastlegt.

Een nieuw model is een regel `zet('<figuur>', '<naam>', m => {…}, [draai, hoogte], as, snede)` in het bestand van het boek. De snede is het deel van de diepte dat bij openen weg is; laat haar weg als er niets doorgesneden hoeft. `staal.js` tekent bij `I`, `U`, `L` en `T` het echte profiel dat bij de maten past, met hellende flenzen en afrondingen; `NP(12)` en `UNP(24)` kiezen het profiel dat in het boek genoemd staat. Een model in een andere maat dan meters krijgt `mm` (millimeters per eenheid). Steenverbanden van Wattjes I komen uit `data/leesboeken/3d/wattjes-1-stenen.json`. Draai daarna:

```sh
node scripts/build-boek3d.cjs
node scripts/build-boek3d-beelden.cjs          # miniaturen, nodig: playwright; --alles na een wijziging in de kern
node scripts/build-boeken.js --offline
```

`build-boek3d.cjs` schrijft per boek `data/leesboeken/3d/<boek>.json` met de namen en de gedeelde onderdelen (`delen`) die de lezer vooraf laadt. De test controleert dat elk model gesloten is, bij een bestaande tekening hoort en een miniatuur heeft.

De verhoudingen zijn van de tekening afgelezen. Waar het boek geen maten geeft, zijn ze aangenomen, net als dikte en baksteenmaat. De modellen laten de vorm en opbouw zien; ze zijn geen maatvaste opmeting en niet geschikt om mee te rekenen.

## Formules

`/academy/bibliotheek/formules/` (NL en EN) is het overzicht dat in alle boeken zoekt (via `data/formules.json`); `formules/<boek>/` toont de formules van één boek met uitleg, eenheden en een rekenveld. Een nieuw boek heeft twee regels in `sitemap.xml` nodig. Het blad (`p`) telt de scans in de volgorde van `files` in `data/boeken.json`; dat is vaak niet het nummer in de bestandsnaam. De bron is `content/formules/<boek>.js` (een groot boek staat per deel in `content/formules/<boek>/` en wordt samengevoegd met `boekdelen`), met de hand van de scan gelezen: de OCR is voor formules onbruikbaar. `build-boeken.js` maakt de pagina en zet de LaTeX met `scripts/mathml.js` om naar MathML; dat script kent alleen een kleine deelverzameling en stopt bij een onbekend teken.

De korte schrijfwijze `f(...)` komt uit `scripts/formule.js`; de volgorde van de velden staat daar.

Velden: `p` (blad, bijvoorbeeld `042L`), `nr` (nummer in het boek), `o` (onderwerp), `nl` en `en` (titel en uitleg, in eigen woorden), `tex`, `uit` (teken en eenheid van de uitkomst), `sym` (teken, naam in `reken`, eenheid, omschrijving NL, omschrijving EN), `reken` (JavaScript met `pi`, `sin`, `cos`, `tan`, `sqrt` en eventueel `Math.exp` en dergelijke; `null` geeft een formule zonder rekenveld), `vb` (invoer en uitkomst van een voorbeeld uit het boek) en `let` (opmerking NL en EN, bijvoorbeeld bij een drukfout). Vul `vb` in zodra het boek een voorbeeld geeft: de test rekent het na en staat 1% verschil toe.

## EPUB

`shared/boeken-epub.js` maakt een opgemaakt boek in de browser tot EPUB 3: doorlopende tekst per hoofdstuk, de tekeningen uit de scan, links naar figuren en de bladzijnummers van de druk. De knop staat op de boekpagina en in de lezer onder Opmaak. Er staan geen EPUB-bestanden in de repository.

## Bouwen en testen

De website werkt met de meegeleverde data. Voor opnieuw exporteren heb je Python 3.10 of hoger, Pillow en een opgebouwde lokale Open Books-collectie nodig met `collectie/`, `wattjes/deel-01/` en `wattjes/reeks/`. Draai in de website-repository

```sh
node scripts/build-boeken.js --offline
python3 scripts/build-leesboeken.py ../open-books
node --test scripts/check-leesboeken.test.cjs
python3 -m http.server 8766 --bind 127.0.0.1
```

Open [de lokale bibliotheek](http://127.0.0.1:8766/academy/bibliotheek/). Test een sprong via de inhoud, een zoekresultaat, de overstap naar de scan en terug, en een wijziging na herladen. Controleer ook een smal scherm en een gedraaide tekening, bijvoorbeeld Wattjes IV, scan 21R.

De twee bibliotheekindexen zijn handmatig onderhouden. De detailpagina’s en beide lezerpagina’s worden gegenereerd. Pas bij wijzigingen aan de bestanden de versie `READER_VERSION` in `scripts/build-boeken.js` aan. De export vergelijkt iedere lokale bron met de catalogus en controleert ook de CAD-paden als de map `ifc-cad` aanwezig is. De test vergelijkt de volgorde met de vastgelegde catalogus, controleert de inhoudsopgaven en zoekt ontbrekende illustraties en links.

## Downloads en OCR

Onder **Opmaak** staan de downloads voor het geopende boek uit [de openbare release](https://github.com/OpenAEC-Foundation/open-books/releases/tag/boeken-2026-12). De knop **Tekeningen: IFCCAD en SVG** gaat naar de pagina met tekeningen; de oudere ZIP-bestanden in de release hebben nog de eerste vorm van IFCCAD. De Wattjes-pdf's hebben een eerdere zoeklaag. Voor de gecorrigeerde versie gebruik je de tekst in de lezer of de Markdown-export.

De OCR-correcties komen uit de Markdown-bronnen in Open Books. Zie het [wijzigingenregister](https://github.com/OpenAEC-Foundation/open-books/blob/boeken-2026-12/correcties-leesuitgave.tsv). Een deels gecorrigeerd blad is geen verklaring dat iedere maat, formule of tekstregel is gecontroleerd.
