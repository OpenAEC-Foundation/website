/**
 * Extra kennisregels per functie voor tekenen, detailleren, bouwfysica en uitvoering.
 * Regel: niveau|onderwerp nl|en|competentie nl|en. Het onderwerp is een naam uit functieprofielen-domeinen.js.
 * Wordt als laatste toegepast door functieprofielen-beroepen.js, zodat ook die functies bestaan.
 */
const raw = {
B1: `
1|Veiligheid|Safety|Je meldt je op een bouwplaats, draagt de juiste kleding en blijft weg onder een last.|You report in on a site, wear the right gear and stay clear of lifted loads.`,
B2: `
2|Houtskeletbouw|Timber frame|Je benoemt de lagen van een houtskeletbouwwand en weet welke kant open is voor damp.|You name the layers of a timber frame wall and know which side is open to vapour.
2|Vastleggen|Recording|Je meet een bestaande ruimte in en legt maat, plek en foto vast.|You survey an existing room and record size, place and photo.`,
B3: `
3|Uitvoering|Workmanship|Je weet in welke volgorde een gevel en dak worden gemaakt en tekent daarnaar.|You know the order in which a facade and roof are made and draw accordingly.
3|Koudebruggen|Thermal bridges|Je ziet in een doorsnede waar de isolatie wordt onderbroken en stelt een oplossing voor.|You see in a section where the insulation is interrupted and propose a solution.
3|Maattoleranties|Tolerances|Je geeft bij kozijnen en prefab onderdelen de stelruimte aan.|You state the fitting space for windows and prefab parts.`,
B4: `
4|Meerdere materialen|Several materials|Je werkt de overgang tussen hout, staal, beton en metselwerk uit, met beweging en speling.|You work out the transition between timber, steel, concrete and masonry, with movement and play.
4|Controle in het werk|Site inspection|Je keurt kozijnen, folies en isolatie voordat ze achter de afwerking verdwijnen.|You inspect windows, membranes and insulation before they disappear behind the finish.
3|Zomercomfort|Summer comfort|Je herkent een kamer die te warm wordt en stelt eerst zonwering voor.|You recognise a room that will overheat and propose shading first.`,
B5: `
4|Opleveren|Handover|Je bereidt een oplevering voor, houdt de restpunten bij en levert een compleet dossier.|You prepare a handover, keep track of remaining items and deliver a complete file.
3|Veiligheid|Safety|Je bespreekt risico's voor de bouwplaats al in het ontwerp.|You discuss site risks as early as the design.`,
R1: `
4|Meten|Measuring|Je meet een scheef gebouw in met diagonalen, hoogten en een vast nulpunt.|You survey a crooked building with diagonals, heights and a fixed zero point.
3|Maatvoering|Dimensioning|Je maatvoert een bestaande toestand zonder scheve muren recht te tekenen.|You dimension an existing state without straightening crooked walls.
2|Veiligheid|Safety|Je herkent plekken waar asbest kan zitten, losse vloeren en instabiele delen en gaat niet verder bij twijfel.|You recognise places that may contain asbestos, loose floors and unstable parts and do not continue when in doubt.`,
R2: `
3|Vocht|Moisture|Je onderscheidt lekkage, optrekkend vocht en condens in een oud gebouw.|You distinguish leaks, rising damp and condensation in an old building.
4|Vastleggen|Recording|Je legt schade vast met plek, maat, foto en vermoedelijke oorzaak.|You record damage with place, size, photo and probable cause.`,
R3: `
4|Bouwfysica|Building physics|Je beoordeelt of isoleren van een monument schade geeft aan balkkoppen of gevel.|You assess whether insulating a listed building harms joist ends or the facade.`,
C1: `
3|Maatvoering|Dimensioning|Je maatvoert vanaf het stramien en zet bij elke hoogte of het ruw of afgewerkt is.|You dimension from the grid and state for each level whether it is structural or finished.`,
C2: `
2|Controle in het werk|Site inspection|Je gaat mee naar een wapeningskeuring en meet diameter, afstand en dekking na.|You join a reinforcement inspection and check diameter, spacing and cover.`,
C3: `
3|Uitvoering|Workmanship|Je weet hoe een vloer wordt gestempeld, gestort en ontkist en wat dat vraagt van je ontwerp.|You know how a floor is propped, poured and struck and what that asks of your design.
2|Veiligheid|Safety|Je blijft weg uit een onbeschutte sleuf en onder een last, en meldt gevaar.|You stay out of an unprotected trench and from under a load, and report danger.`,
C4: `
4|Controle in het werk|Site inspection|Je keurt wapening, staal en opleggingen en legt een afwijking vast met een voorstel.|You inspect reinforcement, steel and supports and record a deviation with a proposal.
4|Maattoleranties|Tolerances|Je geeft speling bij opleggingen en verbindingen zodat staal, hout en beton passen.|You give play at supports and connections so that steel, timber and concrete fit.`,
D1: `
3|Maatvoering|Dimensioning|Je zet productiematen vanaf één nulpunt, zodat afwijkingen niet optellen.|You set production sizes from one zero point, so deviations do not accumulate.
2|Materialen|Materials|Je kent handelsmaten en namen van hout, plaat, staal en bevestiging.|You know trade sizes and names of timber, board, steel and fixings.`,
D2: `
4|Houtskeletbouw|Timber frame|Je deelt een wand in met stijlen, platen, lateien en elementnaden.|You divide a wall into studs, boards, lintels and element joints.
4|Maattoleranties|Tolerances|Je rekent bij een aansluiting de kleinste en grootste voeg uit.|You calculate the smallest and largest gap at a joint.
3|Uitvoering|Workmanship|Je kent de volgorde van monteren en ziet of iemand er met gereedschap bij kan.|You know the order of assembly and see whether someone can reach with tools.`,
D3: `
4|Tekeningen controleren|Checking drawings|Je controleert productietekeningen van anderen op aantal, maat en aansluiting.|You check production drawings by others for number, size and interface.`,
I1: `
2|Tekeningen lezen|Reading drawings|Je vindt schachten, balken en vrije hoogten op de bouwkundige en constructieve tekening.|You find shafts, beams and clear heights on architectural and structural drawings.`,
I2: `
4|Eigen controle|Self-check|Je loopt je tekening na op botsingen, hoogten, afschot en ontbrekende symbolen.|You check your drawing for clashes, heights, falls and missing symbols.`,
I3: `
4|Akoestiek|Acoustics|Je beperkt geluid van units, kanalen en leidingen in de kamer en bij de buren.|You limit noise from units, ducts and pipes in the room and at the neighbours.
4|Controle in het werk|Site inspection|Je keurt leidingen en doorvoeren voordat wand en plafond dichtgaan.|You inspect pipes and penetrations before wall and ceiling are closed.`,
E1: `
3|Tekeningen lezen|Reading drawings|Je haalt oppervlakten, opbouw en oriëntatie uit een tekeningenset.|You take areas, build-up and orientation from a drawing set.
3|Vastleggen|Recording|Je legt bij een opname vast wat je zag, waar en met welk bewijs.|During a survey you record what you saw, where and with what evidence.`,
E3: `
4|Zomercomfort|Summer comfort|Je verlaagt het risico op oververhitting met glas, zonwering en ventilatie en rekent het na.|You lower the overheating risk with glass, shading and ventilation and check it by calculation.`,
E4: `
4|Vocht|Moisture|Je noemt bij elk isolatieadvies het risico op vocht en de ventilatie die erbij hoort.|With every insulation advice you state the moisture risk and the ventilation that goes with it.`,
V2: `
3|Opbouw van een gebouw|How a building is put together|Je weet welk deel draagt, scheidt of water keert en wat dat voor onderhoud betekent.|You know which part carries, separates or keeps out water and what that means for maintenance.
3|Veiligheid|Safety|Je regelt veilig werken op daken en bij asbest voordat onderhoud begint.|You arrange safe work on roofs and with asbestos before maintenance starts.
4|Vastleggen|Recording|Je legt gebreken vast zodat een aannemer er een prijs voor kan geven.|You record defects so that a contractor can price them.`,
V3: `
4|Opleveren|Handover|Je neemt een gebouw over met revisietekeningen, handleidingen en garanties.|You take over a building with as-built drawings, manuals and guarantees.`,
KB: `
4|Tekeningen lezen|Reading drawings|Je haalt hoeveelheden uit een tekeningenset en ziet wat ontbreekt.|You take quantities from a drawing set and see what is missing.
4|Materialen|Materials|Je kent handelsmaten, gewichten en benamingen van gangbare materialen.|You know trade sizes, weights and names of common materials.
4|Uitvoering|Workmanship|Je weet hoe iets gemaakt wordt en rekent hulpmiddelen en volgorde mee.|You know how something is made and include equipment and sequence in the price.`,
OZ: `
4|Tekeningen lezen|Reading drawings|Je vindt op de bouwplaats snel de juiste maat, versie en verwijzing.|On site you quickly find the right size, revision and reference.
4|Materialen|Materials|Je controleert bij levering of merknummer, sterkte en maat kloppen met de tekening.|On delivery you check whether mark, strength and size match the drawing.
4|Maattoleranties|Tolerances|Je weet welke afwijking is afgesproken en wanneer je moet melden.|You know which deviation was agreed and when to report.
4|Opleveren|Handover|Je maakt een restpuntenlijst waar elke vakman mee verder kan.|You make a list of remaining items every tradesperson can act on.`,
CD: `
5|Maattoleranties|Tolerances|Je vergelijkt de speling in jouw detail met de maat van de leverancier.|You compare the play in your detail with the supplier's size.
4|Wapening tekenen|Drawing reinforcement|Je leest een wapeningstekening en buigstaat en vergelijkt ze met de berekening.|You read a reinforcement drawing and bending schedule and compare them with the calculation.`,
BIM: `
5|Modelleren|Modelling|Je beoordeelt of een model is opgebouwd zoals er wordt gebouwd en zonder dubbele onderdelen.|You assess whether a model is built up the way construction happens and without duplicate parts.`,
AR: `
3|Tekeningen lezen|Reading drawings|Je leest oude tekeningen met oude maten, namen en arceringen.|You read old drawings with old sizes, names and hatching.`,
A1: `
3|Modelleren|Modelling|Je zet een ontwerp in een model met bouwlagen, wanden en openingen.|You put a design into a model with storeys, walls and openings.
2|Materialen|Materials|Je kent de maat en het gevoel van baksteen, hout, beton en glas.|You know the size and feel of brick, timber, concrete and glass.`,
A2: `
3|Daglicht|Daylight|Je controleert in het schetsontwerp of elke kamer genoeg daglicht krijgt.|You check in the sketch design whether every room gets enough daylight.
3|Isolatie|Insulation|Je reserveert in plattegrond en doorsnede genoeg dikte voor wand, vloer en dak.|You reserve enough thickness for wall, floor and roof in plan and section.`,
A3: `
4|Zomercomfort|Summer comfort|Je ontwerpt glas, overstek en zonwering zodat een gebouw zonder koelmachine prettig blijft.|You design glass, overhang and shading so that a building stays pleasant without a cooling machine.
4|Opleveren|Handover|Je beoordeelt bij oplevering of het werk klopt met het ontwerp en de afspraken.|At handover you assess whether the work matches the design and the agreements.`,
M1: `
2|Vastleggen|Recording|Je legt afspraken en punten vast met naam, datum en eigenaar.|You record agreements and items with name, date and owner.`,
M2: `
4|Opleveren|Handover|Je plant vooropname, oplevering en herstel en houdt de restpunten bij.|You plan pre-inspection, handover and repair and keep track of remaining items.
3|Veiligheid|Safety|Je zorgt dat risico's, meldingen en afspraken over veiligheid bekend zijn.|You make sure that risks, notifications and safety agreements are known.`,
FM2: `
3|Veiligheid|Safety|Je beoordeelt de risico's van werk aan het gebouw terwijl het in gebruik is.|You assess the risks of work on the building while it is in use.`,
};
module.exports = (kennis) => {
  for (const [role, text] of Object.entries(raw)) for (const line of text.trim().split('\n')) {
    const p = line.split('|');
    if (p.length !== 5 || !/^[1-6]$/.test(p[0]) || !kennis[role]) throw new Error(`Aanvulling klopt niet (${role}): ${line}`);
    if (kennis[role].some((k) => k.t[0] === p[1])) throw new Error(`Onderwerp staat er al (${role}): ${p[1]}`);
    kennis[role].push({ n: Number(p[0]), t: [p[1], p[2]], d: [p[3], p[4]] });
  }
};
