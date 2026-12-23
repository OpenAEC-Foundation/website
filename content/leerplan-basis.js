/**
 * De acht onderdelen van de bouwkundige basis: tekening, subonderdelen, oefening en controlevraag.
 * Titel, uitleg en leslinks staan in functieprofielen.js (basis.blocks), in dezelfde volgorde.
 * tegels() geeft de tegels voor de Academy-voorpagina, het leerplan en de functieprofielen.
 * Elke tekst is [nl, en].
 */
const L = 'class="l"', T = 'class="t"', A = 'class="a"', F = 'class="f"';
const delen = [
  { id: 'tekeningen-lezen', kort: ['Plattegrond, doorsnede, gevel en detail', 'Plan, section, elevation and detail'],
    icoon: 'tekening',
    punten: [['Plattegrond: een snede op ongeveer een meter boven de vloer', 'Plan: a cut about one metre above the floor'], ['Doorsnede: hoogtes, vloeren en dak', 'Section: heights, floors and roof'], ['Schaal: op 1:100 is één centimeter een meter', 'Scale: at 1:100 one centimetre is one metre'], ['Symbolen, peilen en verwijzingen naar details', 'Symbols, levels and references to details']],
    doe: ['Pak een plattegrond en loop met je vinger van de voordeur naar elke kamer. Zoek daarna elke deur terug in de doorsnede of gevel.', 'Take a plan and walk with your finger from the front door to every room. Then find each door in the section or elevation.'],
    vraag: ['Op een tekening van 1:50 meet je 84 mm. Hoe lang is dat in het echt?', 'On a 1:50 drawing you measure 84 mm. How long is that in reality?'], antwoord: ['84 × 50 = 4.200 mm, dus 4,20 meter.', '84 × 50 = 4,200 mm, so 4.20 metres.'] },
  { id: 'detail-tekenen', kort: ['Lagen, maten en benamingen', 'Layers, dimensions and names'],
    icoon: 'detail',
    punten: [['Van buiten naar binnen: gevel, spouw, isolatie, draagconstructie en afwerking', 'From outside to inside: facade, cavity, insulation, structure and finish'], ['Water buiten houden en isolatie laten doorlopen', 'Keeping water out and letting insulation continue'], ['Maatvoeren: losse maten en de totaalmaat', 'Dimensioning: separate sizes and the overall size'], ['Lijndikte: wat je doorsnijdt, teken je dikker', 'Line weight: draw what you cut thicker']],
    doe: ['Teken de aansluiting van een gevel op de fundering, schaal 1:5. Benoem elk onderdeel en zet de maten erbij.', 'Draw the junction of a facade and the foundation at 1:5. Name every part and add the dimensions.'],
    vraag: ['Een gevel heeft 100 mm metselwerk, 40 mm spouw, 160 mm isolatie en 100 mm kalkzandsteen. Hoe dik is hij?', 'A facade has 100 mm brickwork, 40 mm cavity, 160 mm insulation and 100 mm sand-lime brick. How thick is it?'], antwoord: ['400 mm. Tel de lagen altijd op en vergelijk ze met de totaalmaat.', '400 mm. Always add up the layers and compare them with the overall size.'] },
  { id: 'bouwmethoden', kort: ['Hout, beton, staal en steen; woning tot hal', 'Timber, concrete, steel and brick; house to hall'],
    icoon: 'bouwmethoden',
    punten: [['Houtskeletbouw: stijlen, regels en platen', 'Timber frame: studs, rails and boards'], ['Prefab beton en kalkzandsteen: zwaar en snel te stapelen', 'Precast concrete and sand-lime brick: heavy and quick to stack'], ['Staalbouw: grote overspanningen met slanke delen', 'Steel construction: large spans with slender parts'], ['Gebouwtypen: seriematige woningen, villa’s, utiliteit, industrie en drijvend', 'Building types: serial housing, villas, commercial, industrial and floating']],
    doe: ['Kies drie gebouwen in je straat. Schrijf per gebouw op waar het waarschijnlijk van is gemaakt en waaraan je dat ziet.', 'Choose three buildings in your street. For each, write down what it is probably made of and how you can tell.'],
    vraag: ['Waarom is een tekenfout bij seriematige woningbouw zo duur?', 'Why is a drawing mistake so expensive in serial housing?'], antwoord: ['Dezelfde fout komt in elke woning terug.', 'The same mistake is repeated in every house.'], extra: [['/wiki/sectoren/', 'Soorten bouw', 'Types of construction']] },
  { id: 'materialen', kort: ['Gewicht, sterkte en handelsmaten', 'Weight, strength and standard sizes'],
    icoon: 'materialen',
    punten: [['Beton: C20/25, gewapend ongeveer 25 kN per m³', 'Concrete: C20/25, reinforced about 25 kN per m³'], ['Staal: S235 en S355, 78,5 kN per m³', 'Steel: S235 and S355, 78.5 kN per m³'], ['Naaldhout: C18 en C24, ongeveer 4 tot 5 kN per m³', 'Softwood: C18 and C24, about 4 to 5 kN per m³'], ['Handelsmaten van balken, platen en stalen profielen', 'Standard sizes of beams, boards and steel sections']],
    doe: ['Meet een balk, een plaat en een steen op. Zoek van elk de handelsmaat en het gewicht op.', 'Measure a beam, a board and a brick. Look up the standard size and weight of each.'],
    vraag: ['Hoeveel weegt een betonvloer van 200 mm per vierkante meter?', 'What is the weight of a 200 mm concrete floor per square metre?'], antwoord: ['0,20 × 25 = 5 kN per m². Dat is ongeveer 500 kilo.', '0.20 × 25 = 5 kN per m². That is about 500 kilos.'] },
  { id: 'constructief-gevoel', kort: ['Van dak naar grond, en hoe hoog een balk is', 'From roof to ground, and how deep a beam is'],
    icoon: 'kracht',
    punten: [['De weg van de belasting: vloer, balk, wand, fundering, grond', 'The path of the load: floor, beam, wall, foundation, soil'], ['Eigen gewicht en veranderlijke belasting', 'Self-weight and variable load'], ['Trek, druk en buiging', 'Tension, compression and bending'], ['Stabiliteit: wat houdt het gebouw recht bij wind?', 'Stability: what keeps the building upright in wind?']],
    doe: ['Wijs in een doorsnede aan hoe het gewicht van een persoon op zolder in de grond komt. Noem elk onderdeel dat meedoet.', 'Show in a section how the weight of a person in the attic reaches the ground. Name every part involved.'],
    vraag: ['Een houten vloerbalk overspant 4 meter. Hoe hoog wordt hij ongeveer?', 'A timber floor beam spans 4 metres. Roughly how deep will it be?'], antwoord: ['Ongeveer 1/20 van de overspanning, dus 200 mm. Dat is een eerste schatting; de berekening beslist.', 'About 1/20 of the span, so 200 mm. That is a first estimate; the calculation decides.'] },
  { id: 'regels', kort: ['Bbl, gebruiksfunctie en Rc-waarde', 'Bbl, use function and Rc value'],
    icoon: 'regels',
    punten: [['Het Bbl: hoofdstuk, artikel, lid en tabel', 'The Bbl: chapter, article, paragraph and table'], ['Gebruiksfunctie: wonen, kantoor, school en meer', 'Use function: housing, office, school and more'], ['Verblijfsgebied en verblijfsruimte', 'Occupancy area and habitable room'], ['Rc-waarde: hoe goed een wand, vloer of dak isoleert', 'Rc value: how well a wall, floor or roof insulates']],
    doe: ['Zoek in het Bbl op hoe hoog een verblijfsruimte in een nieuwe woning minimaal moet zijn. Schrijf het artikel erbij.', 'Look up in the Bbl the minimum height of a habitable room in a new house. Note the article.'],
    vraag: ['Telt een badkamer mee als verblijfsruimte?', 'Does a bathroom count as a habitable room?'], antwoord: ['Nee. Een badkamer is een badruimte en heeft eigen eisen.', 'No. A bathroom has its own category and its own requirements.'], extra: [['/wiki/regelgeving/praktijk/', 'Het Bbl in de praktijk', 'The Bbl in practice']] },
  { id: 'bouwproces', kort: ['Van schets tot oplevering, met een model', 'From sketch to handover, with a model'],
    icoon: 'proces',
    punten: [['Fasen: schetsontwerp, voorlopig, definitief, technisch, uitvoering', 'Phases: sketch, preliminary, final and technical design, construction'], ['Wie doet wat: opdrachtgever, architect, constructeur en aannemer', 'Who does what: client, architect, structural engineer and contractor'], ['Mappen, namen en versies van bestanden', 'Folders, names and versions of files'], ['Een BIM-model met bouwlagen, materialen en codes', 'A BIM model with storeys, materials and codes']],
    doe: ['Maak een BIM-model van een schuur: één bouwlaag, vier wanden, een dak en een deur. Geef elk onderdeel de juiste code.', 'Make a BIM model of a shed: one storey, four walls, a roof and a door. Give every part the right code.'],
    vraag: ['Wanneer is een wijziging het goedkoopst?', 'When is a change cheapest?'], antwoord: ['In de schetsfase. Daarna moeten steeds meer tekeningen, berekeningen en afspraken mee veranderen.', 'In the sketch phase. After that, more and more drawings, calculations and agreements have to change too.'] },
  { id: 'communiceren', kort: ['Mailen, verslag maken en hulp vragen', 'Emailing, minutes and asking for help'],
    icoon: 'overleg',
    punten: [['Een mail met één duidelijke vraag', 'An email with one clear question'], ['Een verslag met besluiten, namen en datums', 'Minutes with decisions, names and dates'], ['Op tijd hulp vragen en laten zien wat je hebt geprobeerd', 'Asking for help in time and showing what you tried'], ['Je eigen werk controleren', 'Checking your own work']],
    doe: ['Schrijf je volgende vraag eerst in drie zinnen op: wat je wilt, wat je hebt geprobeerd en waar je vastloopt.', 'Write your next question in three sentences first: what you want, what you tried and where you are stuck.'],
    vraag: ['Je zoekt al een half uur zonder resultaat. Wat doe je?', 'You have been searching for half an hour without result. What do you do?'], antwoord: ['Hulp vragen, en intussen aan iets anders werken.', 'Ask for help, and work on something else meanwhile.'], extra: [['/academy/leerplan/algemene-vaardigheden/', 'Algemene vaardigheden', 'General skills']] },
];
const { img } = require('../scripts/build-academy-iconen.js');
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const PAD = '/academy/leerplan/basis/';
const CSS = '/academy/leerplan/basis.css?v=20261223b';
const tekening = (d) => img(d.icoon);
function tegels(blocks, i) {
  if (blocks.length !== delen.length) throw new Error('leerplan-basis.js en basis.blocks lopen niet gelijk');
  const base = `${i ? '/en' : ''}${PAD}`;
  return `<ul class="bb-grid">${delen.map((d, n) => `
        <li><a href="${base}#${d.id}">${tekening(d)}<strong>${esc(blocks[n][0][i])}</strong><span>${esc(d.kort[i])}</span></a></li>`).join('')}
      </ul>`;
}
module.exports = { delen, tegels, tekening, PAD, CSS };
