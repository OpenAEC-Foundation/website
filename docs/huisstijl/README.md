# Huisstijl OpenAEC Foundation

Vastgesteld op 24 december 2026. De homepage op https://open-aec.com is het voorbeeld.
Het overzicht in beeld staat in [huisstijl.html](huisstijl.html). De logobestanden staan in [logo/](logo/).

**In één zin:** warm, helder en van de bouw. Zwart en oranje op wit en zand, grote koppen, ronde knoppen en echte beelden van gebouwen, tekeningen en software.

## Logo: het open huis

Een kubus als gebouw: oranje dak, zwarte gevel met vier verlichte ramen, en rechts een open kant waar je naar binnen kijkt. Daarnaast "OpenAEC" met "AEC" in oranje, en "Foundation" eronder op dezelfde breedte.

| Bestand | Gebruik |
|---|---|
| `openaec-logo-liggend-licht` | Standaard, op wit of zand |
| `openaec-logo-liggend-donker` | Op zwart; de gevel en de letters zijn dan wit |
| `openaec-logo-liggend-oranje` | Op een oranje vlak |
| `openaec-logo-liggend-zwart` | Eén kleur: stempel, gravure, zwart-witdruk |
| `openaec-logo-staand-*` | Smalle of vierkante plek |
| `openaec-symbool-*` | Alleen de kubus: profielfoto, app-icoon |
| `openaec-symbool-klein.svg` | Tot 34 pixels breed, zoals het favicon |

SVG voor web en drukwerk, PNG voor Word en social media.

- Houd rondom vrij: minstens een kwart van de breedte van de kubus.
- Niet kantelen, uitrekken, van kleur veranderen of een schaduw geven.
- Zet het logo niet op een drukke foto. Leg er een effen zwart of wit vlak onder.
- Schrijf in lopende tekst "OpenAEC Foundation". OpenAEC Studio is een apart bedrijf en gebruikt niet het woord Foundation.

## Kleuren

| Naam | Hex | RGB | Waarvoor |
|---|---|---|---|
| Oranje | `#F08C0A` | 240, 140, 10 | Knoppen en grote vlakken, altijd met zwarte tekst |
| Logo-oranje | `#D97706` | 217, 119, 6 | "AEC" in het logo, iconen en accenten |
| Tekstoranje | `#B45309` | 180, 83, 9 | Links en kleine tekst op wit of zand |
| Licht oranje | `#FFB547` | 255, 181, 71 | Links en kleine tekst op zwart |
| Kop-oranje | `#FF9F1C` | 255, 159, 28 | Accent in grote koppen en cijfers op zwart |
| Zwart | `#1C1917` | 28, 25, 23 | Menu, voet, donkere vlakken en koppen |
| Tekst | `#4A423B` | 74, 66, 59 | Lopende tekst op wit en zand |
| Tekst op zwart | `#EDE4D8` | 237, 228, 216 | Lopende tekst op zwart |
| Zand | `#FAF4EA` | 250, 244, 234 | Rustig vlak naast wit |
| Lijn | `#EFE4D3` | 239, 228, 211 | Randen en scheidingslijnen |
| Wit | `#FFFFFF` | 255, 255, 255 | Achtergrond |

Leesbaarheid (contrast, minimaal 4,5): zwart op oranje 7,0; tekstoranje op wit 5,0 en op zand 4,6; tekst op wit 9,8; licht oranje op zwart 10. **Witte tekst op oranje haalt 2,5 en is dus niet toegestaan.** Gebruik `#D97706` niet voor kleine tekst op wit (3,2).

Groen, rood en blauw alleen voor meldingen: gelukt `#16A34A`, fout `#DC2626`, informatie `#2563EB`.

## Letters

| Letter | Waarvoor |
|---|---|
| **Space Grotesk** 700 (500 voor "Foundation" en de slogan) | Koppen, grote cijfers |
| **Inter** 400, 500, 600 | Lopende tekst, knoppen, menu, labels |
| **JetBrains Mono** 400, 500 | Alleen echte code, bestandsnamen en versies in technische tekst |

Beide hoofdletters zijn vrij te gebruiken (SIL Open Font License) en staan op Google Fonts. In Word mag Arial als vervanger.

- Koppen staan links, groot en strak: spatiëring -0,03 em, regelhoogte 1,1.
- Lopende tekst 16 tot 18 pixels, regelhoogte 1,55 tot 1,6, hooguit 75 tekens per regel.
- Labels zijn gewone zinnen. Geen woorden in hoofdletters met extra spatiëring.

## Vormen

- Knoppen, filters en labels zijn volledig rond.
- Kaarten hebben een ronding van 20 pixels, grote panelen 28 en beelden in een kaart 12.
- Kaarten zijn wit met een dunne lijn, zonder schaduw. Een zachte warme schaduw verschijnt pas bij aanwijzen.
- Vlakken zijn effen: wit, zand, zwart of oranje. Geen kleurverloop, geen gloed.
- Op een pagina staan veel wit en zand, enkele zwarte vlakken en hooguit één groot oranje vlak.

## Beeld

- Toon het echte: schermen van de software, tekeningen, 3D-modellen, bouwplaatsen en mensen aan het werk.
- Ons hoofdbeeld is de 3D-doorsnede met een open huis, trapgevels, bouwplaats en de grondlagen met palen (`shared/assets/home/doorsnede.webp`).
- Avondlicht: warme ramen tegen een donkere lucht.
- Geen losse decoratie, standaard-iconen als illustratie of beelden met zichtbare AI-fouten.

## Toon

Kort en gewoon Nederlands, met "je". Zeg wat iets doet, in feiten en aantallen. Geen reclametaal en geen vaktaal waar een gewoon woord bestaat. In het Duits gebruiken we "Sie".

Slogan, in alle talen gelijk: **Build free. Build together.**

## In code

De waarden staan als variabelen boven in `shared/style.css`. Gebruik die, geen losse kleurcodes.

## LinkedIn

Logo (profielfoto) en banners voor de bedrijfspagina en een persoonlijk profiel, in het Nederlands en Engels, staan in `linkedin/`.
