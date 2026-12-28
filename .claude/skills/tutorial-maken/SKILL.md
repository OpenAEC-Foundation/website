---
name: tutorial-maken
description: Maak of wijzig een korte tutorial voor een OpenAEC-programma op open-aec.com/academy/tutorials/. De tutorial draait de echte schermen van de app met voorbeelddata, een cursor klikt de stappen voor en een workflow houdt hem gelijk met de laatste release. Gebruik deze skill bij "maak een tutorial voor X", "leg uit hoe X werkt", "instructie voor X", "de tutorial klopt niet meer" of een issue "Tutorials kloppen niet meer".
---

# Tutorial maken

Eén tutorial leert **één ding**. De lezer kijkt, klikt mee en is binnen twee minuten klaar.

## Tekst

- Hoogstens **7 stappen**, elke stap hoogstens **25 woorden**. De titel van een stap is een opdracht: "Log in", "Kies je map".
- Begin met wat de lezer **doet**, daarna pas wat hij krijgt. Geen inleiding, geen uitleg over de techniek, geen "in deze tutorial".
- `**woord**` markeert het belangrijke woord: hoogstens 3 per stap, 1 tot 4 woorden per keer. Alles markeren is niets markeren.
- `[[Knop]]` is de tekst van een knop, letterlijk zoals in de app. De controle zoekt hem op in het scherm.
- Nederlands én Engels. Is de app alleen Nederlands, houd dan de Nederlandse knoptekst en zet de vertaling erachter tussen haakjes.
- Gebruik alleen verzonnen namen, projecten en adressen. Nooit gegevens van een klant of een echt project.

## Werkwijze

1. **Zoek op hoe de app echt werkt**: README en broncode van de laatste release. Neem knopteksten over, verzin niets. Wijkt het af van wat de gebruiker beschreef, volg de app en zeg dat.
2. **Schrijf `content/tutorials/<id>.js`**, met `openaec-desktop.js` als voorbeeld: per stap de titel, de tekst, de beginvensters en de acties.
3. **Schrijf `content/tutorials/<id>.mock.js`**: de achterkant met voorbeelddata. Elke stap begint in een vaste stand (`#staat=…`), zodat hij los werkt. Bij een Tauri-app vang je `invoke` en de events af. Bij een web-app vang je `fetch` af.
4. **Bouw en controleer:**

   ```bash
   node scripts/build-tutorial-app.js <id> && node scripts/build-tutorials.js
   node scripts/check-tutorials.cjs --beelden   # playwright nodig
   node --test scripts/check-tutorials.test.js
   ```

5. **Kijk zelf** op een breed scherm en op een telefoon, in beide talen.
6. Vraag de gebruiker voordat het online gaat.

## Acties

| Actie | Wat hij doet |
|---|---|
| `{ klik: 'Tekst', in: 'app' }` | klikt op de knop met die tekst (`knop: 'primair'` of `nummer: 2` als er meer zijn) |
| `{ typ: 'tekst', op: 'Label', in: 'app' }` | typt in het veld bij dat label |
| `{ rechtsklik: 'Tekst', in }` / `{ wijs: 'Tekst', in }` | rechtsklik / alleen aanwijzen |
| `{ wacht: 'Tekst', in }` | wacht tot die tekst in beeld staat; kies tekst die er eerst nog niet stond |
| `{ open: {…} }` / `{ sluit: 'id' }` | opent of sluit een venster |
| `{ roep: 'functie', met: […], in }` | roept een functie in het venster aan |

Vensters buiten de app (installatie, browser, Verkenner) zijn nagetekend in `tutorial-apps/vensters/`. Laat daarvan de teksten die uit de app komen nakijken met `bouw.controleer`.

## Klopt een tutorial niet meer?

De workflow `update-tutorials.yml` maakt dan een issue met de stap en de tekst die weg is; de oude tutorial blijft staan. Zoek de nieuwe knoptekst in de broncode van de release, pas de stap én de tekst in beide talen aan en draai de controle opnieuw. Vraagt de app iets dat de achterkant niet kent, voeg dat toe aan de mock.
