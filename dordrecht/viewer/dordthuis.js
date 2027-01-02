// Het Dordthuis, het nieuwe stadskantoor, om aan te passen. stadsiconen.js tekent het gebouw; pas als het paneel opengaat of als er iets is aangepast neemt
// deze laag het over, met hetzelfde model in losse onderdelen (bouw/dordthuis.py). Het paneel komt uit gemeentehuis.js.
import { maakGebouw } from './gemeentehuis.js?v=304500';
export const DEF = { id: 'dordthuis', naam: 'Dordthuis', het: 'het Dordthuis', bord: 'Dordthuis', bordZ: 45, sinds: 2023, eigen: 'stadskantoor', lui: true, sleutel: 'dordrecht-dordthuis-1', tabs: ['Gebouw', 'Mensen', 'Toevoegen'], gelijk: ['Gevels'], info: { bronnen: {}, partijen: [], mensen: [] },
  voor: [12, 0, 13, 18, 105], mid: [22, 32], vak: [22, 32, 42], straal: 100, zoek: [['Dordthuis', 'nieuw stadskantoor met bibliotheek en VVV, Spuiboulevard 200']],
  kaart: (i, mk, U) => { const p = mk('p', ''); p.append(U.uit('Website van het Dordthuis', 'https://www.dordthuis.nl/nl/')); return { titel: 'Dordthuis', tekst: `Spuiboulevard 200. Gebouwd: ${i.bouw}\n${i.tekst}`, delen: [p, mk('p', 'Nagetekend van foto’s, de BAG en de luchtfoto; enkele gevels, trappen en deuren zijn geschat.', 'dd-noot')] }; } };
export const maakLaag = (G, U) => maakGebouw(G, U, DEF);
