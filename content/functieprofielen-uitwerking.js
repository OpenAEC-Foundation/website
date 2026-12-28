/**
 * Uitwerking van de tien deelfuncties: werkwijze, voorbeeld, valkuilen, samenwerking en vervolg.
 * Sleutel is de functiecode uit functieprofielen.js. Elke tekst is [nl, en].
 */
module.exports = {
  BBL: {
    stappen: [
      ['Leg vast of het nieuwbouw, verbouw of bestaande bouw is en welke gebruiksfuncties erin zitten. Dat bepaalt welke eisen gelden.', 'Record whether it is new build, alteration or existing, and which use functions it contains. That determines which requirements apply.'],
      ['Teken de verblijfsgebieden, verblijfsruimten en brandcompartimenten in op de plattegrond.', 'Mark the occupancy areas, habitable rooms and fire compartments on the plan.'],
      ['Toets per ruimte hoogte, daglicht, ventilatie en vluchtroute. Noteer bij elke uitkomst het artikel.', 'Check height, daylight, ventilation and escape route per room. Note the article with every result.'],
      ['Meld wat niet voldoet meteen aan de tekenaar, met een voorstel.', 'Report what does not comply to the drafter at once, with a proposal.'],
      ['Verwerk de aangepaste tekening en laat een adviseur het rapport controleren.', 'Process the revised drawing and have an adviser check the report.']],
    voorbeeld: ['Een woonkamer in een nieuwe woning is 20 m². Er is 0,9 dm³/s verse lucht per m² nodig: 20 × 0,9 = 18 dm³/s. Je zoekt daarna of het rooster of de installatie dat levert, en waar de lucht de woning weer verlaat.', 'A living room in a new house is 20 m². It needs 0.9 dm³/s of fresh air per m²: 20 × 0.9 = 18 dm³/s. You then check whether the grille or system supplies this, and where the air leaves the house again.'],
    fouten: [['Rekenen met een oude versie van de tekening', 'Calculating with an old version of the drawing'], ['Eisen voor nieuwbouw gebruiken bij een verbouwing', 'Using new-build requirements for an alteration'], ['Een belemmering voor het raam vergeten bij daglicht', 'Forgetting an obstruction in front of the window for daylight']],
    samen: ['Tekenaar, architect, installatieadviseur en de gemeente of kwaliteitsborger.', 'Drafter, architect, services adviser and the municipality or quality assurer.'],
    groei: ['Adviseur bouwfysica en regelgeving, of vergunningenbegeleider.', 'Building physics and regulations adviser, or permit manager.'] },
  VG: {
    stappen: [
      ['Onderzoek de plek: omgevingsplan, monument, welstand, bomen, water en archeologie.', 'Study the place: environmental plan, listed status, design review, trees, water and archaeology.'],
      ['Splits het plan in activiteiten en bepaal per activiteit of een vergunning, melding of niets nodig is.', 'Split the plan into activities and determine for each whether a permit, a notification or nothing is needed.'],
      ['Overleg vooraf met de gemeente en de buren als het plan van de regels afwijkt.', 'Consult the municipality and neighbours in advance if the plan deviates from the rules.'],
      ['Maak een lijst van stukken met per stuk een naam en een datum.', 'Make a list of documents with a name and a date for each.'],
      ['Dien in, noteer de beslisdatum en bel halverwege om te horen of er iets ontbreekt.', 'Submit, note the decision date and call halfway to ask whether anything is missing.']],
    voorbeeld: ['Een eigenaar wil een aanbouw aan de zijkant. Voor de reguliere procedure staat acht weken, één keer te verlengen met zes. Je rekent terug: wil de aannemer op 1 september beginnen, dan moet de aanvraag ruim voor half mei compleet binnen zijn.', 'An owner wants an extension at the side. The regular procedure takes eight weeks, extendable once by six. You count back: if the contractor wants to start on 1 September, the complete application must be in well before mid-May.'],
    fouten: [['Aannemen dat iets vergunningvrij is zonder het omgevingsplan te lezen', 'Assuming something is permit-free without reading the environmental plan'], ['Stukken indienen die elkaar tegenspreken', 'Submitting documents that contradict each other'], ['De tijd voor bezwaar vergeten in de planning', 'Forgetting the objection period in the schedule']],
    samen: ['Opdrachtgever, architect, constructeur, onderzoeksbureaus en de vergunningverlener.', 'Client, architect, structural engineer, research firms and the permit officer.'],
    groei: ['Projectcoördinator, projectontwikkelaar of adviseur bouwfysica en regelgeving.', 'Project coordinator, property developer or building physics and regulations adviser.'] },
  N: {
    stappen: [
      ['Zoek de natuurgebieden in de omgeving op en bepaal wat er nu op de plek gebeurt.', 'Look up the nature areas nearby and determine what happens on the site now.'],
      ['Vraag de aannemer naar machines, draaiuren, brandstof en vrachtritten.', 'Ask the contractor about machines, running hours, fuel and lorry trips.'],
      ['Splits de invoer in aanleg en gebruik, en leg elke aanname vast.', 'Split the input into construction and use, and record every assumption.'],
      ['Reken met de nieuwste versie van het voorgeschreven programma en controleer eenheden en plaats.', 'Calculate with the latest version of the prescribed program and check units and location.'],
      ['Schrijf op wat de uitkomst betekent en welke maatregel helpt, zoals elektrisch materieel.', 'Write down what the result means and which measure helps, such as electric equipment.']],
    voorbeeld: ['Bij twaalf woningen blijkt de graafmachine de grootste bron. Je rekent een tweede variant door met een elektrische machine en laat de opdrachtgever beide uitkomsten naast elkaar zien.', 'For twelve houses the excavator turns out to be the largest source. You calculate a second option with an electric machine and show the client both results side by side.'],
    fouten: [['Draaiuren schatten zonder de aannemer te vragen', 'Estimating running hours without asking the contractor'], ['Het verkeer van en naar de bouwplaats vergeten', 'Forgetting traffic to and from the site'], ['Een rapport hergebruiken dat met een oude versie is gemaakt', 'Reusing a report made with an old version']],
    samen: ['Aannemer, opdrachtgever, ecoloog en het bevoegd gezag.', 'Contractor, client, ecologist and the competent authority.'],
    groei: ['Vergunningenbegeleider of adviseur bouwfysica en regelgeving.', 'Permit manager or building physics and regulations adviser.'] },
  PC: {
    stappen: [
      ['Schrijf met de opdrachtgever op één bladzijde het doel, budget, einddatum en wie beslist.', 'With the client, write goal, budget, end date and decision-maker on one page.'],
      ['Maak de planning samen met de mensen die het werk doen.', 'Make the schedule together with the people who do the work.'],
      ['Houd een vast weekmoment: wat is klaar, wat zit vast, wat komt eraan?', 'Keep a fixed weekly moment: what is finished, what is stuck, what is coming?'],
      ['Leg elke wijziging vast met gevolg voor tijd en geld, en laat die goedkeuren voordat het werk begint.', 'Record every change with its effect on time and money, and have it approved before work starts.'],
      ['Bereid de oplevering vier weken vooraf voor met een eigen controle.', 'Prepare the handover four weeks in advance with your own check.']],
    voorbeeld: ['De kozijnen komen drie weken later. Je schuift het buitenschilderwerk op, laat de openingen tijdelijk dichtzetten zodat het binnenwerk doorgaat, en meldt dezelfde dag wat dit kost.', 'The window frames arrive three weeks late. You move the outdoor painting, have the openings closed temporarily so indoor work continues, and report the cost the same day.'],
    fouten: [['Een planning maken zonder ruimte voor tegenslag', 'Making a schedule without room for setbacks'], ['Mondeling akkoord geven op meerwerk', 'Agreeing to extra work verbally'], ['Slecht nieuws bewaren tot de volgende vergadering', 'Saving bad news for the next meeting']],
    samen: ['Opdrachtgever, architect, adviseurs, aannemer en leveranciers.', 'Client, architect, advisers, contractor and suppliers.'],
    groei: ['Projectmanager in de leerlijn Manager in de bouw.', 'Project manager in the Manager in construction route.'] },
  KB: {
    stappen: [
      ['Bepaal bij welke fase de raming hoort en hoe nauwkeurig die moet zijn.', 'Determine which phase the estimate belongs to and how accurate it must be.'],
      ['Haal hoeveelheden uit tekening of model en controleer ze met een eigen meting.', 'Take quantities from drawing or model and check them with your own measurement.'],
      ['Zet de kosten op vaste codes, zodat ramingen te vergelijken zijn.', 'Put the costs under fixed codes, so estimates can be compared.'],
      ['Schrijf bij elke post wat erin zit en wat niet.', 'Write with every item what is included and what is not.'],
      ['Vergelijk na de bouw je begroting met de echte kosten en pas je kengetallen aan.', 'After construction, compare your budget with the real cost and adjust your key figures.']],
    voorbeeld: ['Een gevel is 12 meter lang en 6 meter hoog: 72 m². Er zit 14 m² aan kozijnen in, dus 72 − 14 = 58 m² metselwerk. Vergeet je die aftrek, dan begroot je bijna een kwart te veel.', 'A facade is 12 metres long and 6 metres high: 72 m². It contains 14 m² of frames, so 72 − 14 = 58 m² of brickwork. If you forget to subtract, you budget almost a quarter too much.'],
    fouten: [['Een prijs van vorig jaar gebruiken zonder correctie', 'Using last year’s price without correction'], ['Onzekerheid verstoppen in losse posten', 'Hiding uncertainty in separate items'], ['In het bestek iets anders schrijven dan op de tekening staat', 'Writing something in the specification that differs from the drawing']],
    samen: ['Tekenaar, constructeur, inkoper, aannemer en opdrachtgever.', 'Drafter, structural engineer, buyer, contractor and client.'],
    groei: ['Projectcoördinator, projectontwikkelaar of kostendeskundige.', 'Project coordinator, property developer or cost consultant.'] },
  OZ: {
    stappen: [
      ['Lees tekeningen en bestek vooraf en maak een lijst van momenten waarop je moet kijken.', 'Read drawings and specification beforehand and make a list of moments when you must look.'],
      ['Loop een vaste ronde en begin bij werk dat vandaag uit het zicht verdwijnt.', 'Walk a fixed round and start with work that will be covered up today.'],
      ['Meet na in plaats van te schatten, en maak een foto met een duidelijke plek.', 'Measure instead of estimating, and take a photo with a clear location.'],
      ['Bespreek een afwijking direct met de uitvoerder en spreek af wie hem wanneer oplost.', 'Discuss a deviation with the site manager at once and agree who solves it and when.'],
      ['Controleer het herstel en sluit het punt af.', 'Check the repair and close the item.']],
    voorbeeld: ['Morgen wordt een betonvloer gestort. Vandaag controleer je de diameter en afstand van de wapening, de dekking, de sparingen en de ondersteuning. Klopt één sparing niet, dan wordt er pas gestort als die is aangepast.', 'A concrete floor will be poured tomorrow. Today you check the diameter and spacing of the reinforcement, the cover, the openings and the propping. If one opening is wrong, pouring waits until it is corrected.'],
    fouten: [['Pas komen kijken als het werk al dicht is', 'Coming to look after the work has been closed up'], ['Een foto maken zonder te noteren waar', 'Taking a photo without noting where'], ['Zelf opdrachten geven aan mensen van de aannemer', 'Giving instructions directly to the contractor’s workers']],
    samen: ['Uitvoerder, constructeur, architect, kwaliteitsborger en opdrachtgever.', 'Site manager, structural engineer, architect, quality assurer and client.'],
    groei: ['Projectcoördinator, projectmanager of technisch vastgoedbeheerder.', 'Project coordinator, project manager or technical property manager.'] },
  BIM: {
    stappen: [
      ['Spreek af waarvoor het model wordt gebruikt en welke informatie daarvoor nodig is.', 'Agree what the model will be used for and which information that requires.'],
      ['Leg nulpunt, bouwlagen, namen en codes vast en test ze met een klein proefmodel.', 'Fix origin, storeys, names and codes and test them with a small trial model.'],
      ['Verzamel de modellen op vaste dagen en controleer eerst of ze compleet zijn.', 'Collect the models on fixed days and first check whether they are complete.'],
      ['Voeg ze samen, sorteer botsingen op ernst en geef elk punt een eigenaar.', 'Combine them, sort clashes by severity and give each item an owner.'],
      ['Maak van een fout die terugkomt een automatische controle.', 'Turn a recurring error into an automatic check.']],
    voorbeeld: ['Een ventilatiekanaal gaat door een betonbalk. Je zet er een opmerking met een beeld bij, de installateur legt het kanaal lager en de constructeur bevestigt dat er geen sparing nodig is. In het volgende model is het punt gesloten.', 'A ventilation duct passes through a concrete beam. You add a comment with an image, the installer lowers the duct and the structural engineer confirms that no opening is needed. In the next model the item is closed.'],
    fouten: [['Duizend botsingen doorsturen zonder ze te sorteren', 'Forwarding a thousand clashes without sorting them'], ['Meer informatie eisen dan iemand gebruikt', 'Requiring more information than anyone uses'], ['Afspraken maken en ze daarna niet controleren', 'Making agreements and then not checking them']],
    samen: ['Modelleurs van architect, constructeur en installateur, en de aannemer.', 'Modellers of the architect, structural engineer and installer, and the contractor.'],
    groei: ['Ontwikkelaar van bouwsoftware of adviseur in de leerlijn Bouw en ICT.', 'Construction software developer or adviser in the Construction and IT route.'] },
  AR: {
    stappen: [
      ['Zoek het bouwjaar, oude adressen en eerdere eigenaren of namen van het gebouw op.', 'Look up the year of construction, old addresses and earlier owners or names of the building.'],
      ['Bepaal of de gemeente, het streekarchief, een corporatie of een bureau de stukken heeft.', 'Determine whether the municipality, regional archive, housing association or a firm holds the documents.'],
      ['Vraag gericht aan: bouwvergunning, constructietekeningen, berekeningen en verbouwingen.', 'Request specifically: building permit, structural drawings, calculations and alterations.'],
      ['Scan of fotografeer alles leesbaar en noteer het dossiernummer.', 'Scan or photograph everything legibly and note the file number.'],
      ['Schrijf in tien regels wat je vond, wat ontbreekt en wat ter plaatse moet worden gecontroleerd.', 'Write in ten lines what you found, what is missing and what must be checked on site.']],
    voorbeeld: ['Bij een woning uit 1932 vind je een tekening met houten balken van 65 × 165 mm. Een latere vergunning laat een doorbraak zien. Je zet beide bij elkaar en vraagt de constructeur welke balk open moet voor een controle.', 'For a house from 1932 you find a drawing with 65 × 165 mm timber beams. A later permit shows an opening in a wall. You put both together and ask the structural engineer which beam must be exposed for a check.'],
    fouten: [['Ervan uitgaan dat er is gebouwd zoals getekend', 'Assuming it was built as drawn'], ['Alleen op het huidige adres zoeken', 'Searching only by the current address'], ['Niet melden dat iets niet is gevonden', 'Not reporting that something was not found']],
    samen: ['Archiefmedewerker, tekenaar, constructeur en eigenaar.', 'Archivist, drafter, structural engineer and owner.'],
    groei: ['Tekenaar restauratie of assistent vastgoed.', 'Restoration drafter or real estate assistant.'] },
  CD: {
    stappen: [
      ['Controleer of je de juiste versie hebt en of het pakket compleet is.', 'Check that you have the right version and that the package is complete.'],
      ['Vergelijk eerst de uitgangspunten: belasting, materiaal, maten en normen.', 'First compare the starting points: load, material, dimensions and standards.'],
      ['Loop daarna de aansluitingen met andere onderdelen na.', 'Then go through the connections with other parts.'],
      ['Reken de zwaarst belaste onderdelen grof na.', 'Roughly recalculate the most heavily loaded parts.'],
      ['Geef per opmerking aan wat er moet gebeuren en sluit af met een duidelijke status.', 'State for each comment what must be done and finish with a clear status.']],
    voorbeeld: ['Een leverancier rekent een vloer met 1,75 kN/m² veranderlijke belasting, maar in de uitgangspunten staat 2,5 kN/m² voor een kantoor. Je keurt het stuk niet goed en vraagt een nieuwe berekening, ook al zien de tekeningen er netjes uit.', 'A supplier calculates a floor with 1.75 kN/m² variable load, but the starting points state 2.5 kN/m² for an office. You do not approve the document and ask for a new calculation, even though the drawings look neat.'],
    fouten: [['Alleen naar maten kijken en niet naar de uitgangspunten', 'Looking only at dimensions and not at the starting points'], ['Vage opmerkingen schrijven, zoals “graag nakijken”', 'Writing vague comments, such as “please check”'], ['De tweede versie niet meer nalopen', 'Not checking the second version']],
    samen: ['Leverancier, hoofdconstructeur, tekenaar en uitvoerder.', 'Supplier, lead structural engineer, drafter and site manager.'],
    groei: ['Constructeur, detailengineer of coördinerend constructeur.', 'Structural engineer, detail engineer or coordinating engineer.'] },
  LM: {
    stappen: [
      ['Bepaal samen wat iemand al kan en kies één doel voor de komende drie weken.', 'Determine together what someone can already do and choose one goal for the next three weeks.'],
      ['Doe het eerst voor en vertel hardop wat je denkt.', 'Show it first and say out loud what you are thinking.'],
      ['Laat de ander het doen terwijl jij meekijkt, en stel vragen in plaats van het over te nemen.', 'Let the other do it while you watch, and ask questions instead of taking over.'],
      ['Kijk het werk samen na: wat is goed, wat moet anders en waarom?', 'Review the work together: what is good, what must change and why?'],
      ['Leg de afspraak vast en geef daarna iets meer vrijheid.', 'Record the agreement and then give a little more freedom.']],
    voorbeeld: ['Een leerling tekent steeds de isolatie niet door bij de fundering. Je verbetert de tekening niet, maar vraagt: waar gaat de warmte naartoe? De leerling tekent de warmtestroom en vindt de fout zelf.', 'A trainee keeps interrupting the insulation at the foundation. You do not correct the drawing, but ask: where does the heat go? The trainee draws the heat flow and finds the mistake.'],
    fouten: [['Zelf verbeteren omdat dat sneller is', 'Correcting it yourself because it is faster'], ['Alleen zeggen wat fout is', 'Only saying what is wrong'], ['Het gesprek overslaan als het druk is', 'Skipping the talk when it is busy']],
    samen: ['Leerling, school, collega’s en leidinggevende.', 'Trainee, school, colleagues and manager.'],
    groei: ['Teamleider, programmamanager of docent.', 'Team leader, programme manager or teacher.'] },
};
