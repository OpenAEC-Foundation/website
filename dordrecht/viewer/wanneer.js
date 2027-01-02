// Alleen laden wat nodig is. Elke stadslaag zegt wanneer hij iets toevoegt: tot welke kijkhoogte (m) je hem ziet, of pas bij een menu of bij zoeken.
// Staat een laag hier niet, dan hoort hij bij het begin. Eenmaal geladen blijft hij; wat hij tekent hangt al van de afstand af.
export const WANNEER = {
  brugwerk: { hoog: 2500, menu: 1 }, stadskade: { hoog: 2000 }, stadsbelijning: { hoog: 900 }, stadsdak: { hoog: 1200 }, regenboog: { hoog: 700 }, straatnamen: { hoog: 250 }, speeltuin: { hoog: 500 }, kunst: { hoog: 900, zoek: 1 }, hoogspanning: { hoog: 4000 },
  stadsverkeer: { hoog: 2600 }, stadsfiles: { hoog: 2000, menu: 1 }, stadsafsluiting: { hoog: 1500, menu: 1 }, instappen: { hoog: 250 }, stadstrein: { hoog: 3000 }, stadsschepen: { hoog: 2600, menu: 1, zoek: 1 }, stadsboten: { hoog: 1500, menu: 1 }, stadsvaren: { hoog: 3000, menu: 1, zoek: 1 }, vaarbakens: { hoog: 900, menu: 1 },
  voorzieningen: { hoog: 600, menu: 1, zoek: 1 }, stadsuithang: { hoog: 600, menu: 1, na: ['voorzieningen'] }, bouwsels: { hoog: 800, menu: 1 }, stadsbgt: { hoog: 300, menu: 1 }, windmolens: { hoog: 6000, menu: 1, zoek: 1 }, stadsevenement: { hoog: 1500, menu: 1, zoek: 1 }, evenementen: { hoog: 1500, menu: 1, zoek: 1, na: ['stadsgemeente'] },
  stadsrijden: { hoog: 400, menu: 1 }, fotogevels: { hoog: 1500, menu: 1, zoek: 1 }, fotopunten: { hoog: 1500, menu: 1, zoek: 1 }, stadsfotos: { menu: 1 },
  buslijnen: { menu: 1 }, stadsgemeente: { menu: 1, zoek: 1 }, stadspanden: { menu: 1, zoek: 1 }, stadsbodem: { menu: 1 }, stadsexport: { menu: 1 }, stadsdeuren: { menu: 1, zoek: 1 }, sensoren: { menu: 1 }, stadsplannen: { menu: 1, zoek: 1 }, rivieren: { menu: 1, zoek: 1 }, riool: { menu: 1, zoek: 1 } };
// nu = { hoog, menu, zoek, alles }
export const nodig = (n, nu) => { const w = WANNEER[n]; return !w || !!nu.alles || w.hoog !== undefined && nu.hoog <= w.hoog || !!(w.menu && nu.menu) || !!(w.zoek && nu.zoek); };
// wat er nu bij moet, in de vaste volgorde, met eerst de laag waar een andere op bouwt
export const kiesNu = (lagen, klaar, nu) => { const uit = []; for (const n of lagen) { if (klaar.has(n) || uit.includes(n) || !nodig(n, nu)) continue; for (const v of WANNEER[n] && WANNEER[n].na || []) if (lagen.includes(v) && !klaar.has(v) && !uit.includes(v)) uit.push(v); uit.push(n); } return uit; };
