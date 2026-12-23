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

De editie omvat 24 uitgaven, 5.347 bronbeelden en 8.404 leesbladen. Voor Wattjes I staan de foto's van hoofdstuk I en de 150 figuren van hoofdstuk II in de lopende tekst. Voor andere illustraties en de oorspronkelijke zetspiegel is de scan beschikbaar. OCR kan vooral in formules, maatvoering, tabellen en bijschriften fouten bevatten. Bladzijde 64 en 65 van Wattjes III ontbreken in de bron. Van Vandepitte I is blad 584 afkomstig uit de map van deel III.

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

Onder **Opmaak** staan de downloads voor het geopende boek uit [de openbare release](https://github.com/OpenAEC-Foundation/open-books/releases/tag/boeken-2026-12). De ZIP-bestanden combineren IFCCAD en SVG. De Wattjes-pdf's hebben een eerdere zoeklaag. Voor de gecorrigeerde versie gebruik je de tekst in de lezer of de Markdown-export.

De OCR-correcties komen uit de Markdown-bronnen in Open Books. Zie het [wijzigingenregister](https://github.com/OpenAEC-Foundation/open-books/blob/boeken-2026-12/correcties-leesuitgave.tsv). Een deels gecorrigeerd blad is geen verklaring dat iedere maat, formule of tekstregel is gecontroleerd.
