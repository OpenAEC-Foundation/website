/**
 * Onderdeel 7 van elk functieprofiel: wat iemand precies moet weten en kunnen.
 * Per regel: niveau|onderwerp nl|onderwerp en|omschrijving nl|omschrijving en
 * Een laag noemt alleen wat er nieuw bij komt; alles van de lagen eronder geldt ook.
 * De schaal 1-6 is die van het 3BM-functiegebouw; de omschrijving per niveau staat in scale.
 */
const scale = [
  ['Je herkent het', 'You recognise it'],
  ['Je kunt het uitleggen', 'You can explain it'],
  ['Je past het toe met hulp', 'You apply it with help'],
  ['Je past het zelfstandig toe', 'You apply it independently'],
  ['Je controleert het bij anderen', 'You check it for others'],
  ['Je leert het anderen', 'You teach it to others'],
];
const raw = {
B1: `
3|Tekeningen lezen|Reading drawings|Je kent plattegrond, gevel, doorsnede en detail en weet hoe ze naar elkaar verwijzen. Je leest schaal, peil en stramien.|You know plan, elevation, section and detail and how they refer to each other. You read scale, level and grid.
3|Tekenprogramma|Drawing software|Je tekent wanden, vloeren, kozijnen en daken in 3D en zet ze op een blad met onderhoek.|You model walls, floors, windows and roofs in 3D and place them on a sheet with a title block.
2|Opbouw van een gebouw|How a building is put together|Je benoemt fundering, begane grond, spouwmuur, verdiepingsvloer en kap, en legt uit wat elk deel doet.|You name foundation, ground floor, cavity wall, upper floor and roof, and explain what each part does.
2|Knooppunten|Junctions|Je tekent drie standaardknooppunten uit: fundering, kozijn en dakvoet.|You work out three standard junctions: foundation, window and eaves.
2|Vergunning|Permits|Je weet welke tekeningen bij een aanvraag horen en zet ze klaar.|You know which drawings go with an application and prepare them.
3|Manier van werken|Way of working|Je werkt geconcentreerd, maakt één taak af voor je aan de volgende begint en vraagt door tot je het snapt.|You work with focus, finish one task before starting the next and keep asking until you understand.`,
B2: `
4|Tekenprogramma|Drawing software|Je werkt met groepen, filters, bouwfasen en een gedeeld model, en maakt zelf eenvoudige onderdelen.|You work with groups, filters, phases and a shared model, and make simple components yourself.
4|Maatvoering|Dimensioning|Je maatvoert zo dat de aannemer niets hoeft uit te rekenen: stramien, dagmaat, peil en sparing.|You dimension so the contractor has nothing to work out: grid, clear size, level and opening.
3|Materialen|Materials|Je kent gangbare maten van baksteen, kalkzandsteen, isolatie, balkhout en plaatmateriaal.|You know common sizes of brick, calcium silicate, insulation, timber joists and board material.
3|Isolatie|Insulation|Je legt het verschil uit tussen lambda-, Rd-, Rc- en U-waarde en weet bij welke een lage waarde goed is.|You explain the difference between lambda, Rd, Rc and U value and know for which a low value is good.
2|Bouwregels|Building regulations|Je zoekt een eis op in het Bbl en kent gebruiksfunctie, verblijfsgebied en verblijfsruimte.|You look up a requirement in the Bbl and know use function, occupancy area and occupancy room.
4|Eigen controle|Self-check|Je loopt elke tekening na op maten, verwijzingen, onderhoek, lijndiktes en uitlijning voordat je hem inlevert.|You check every drawing for dimensions, references, title block, line weights and alignment before handing it in.`,
B3: `
4|Rc-waarden|Rc values|Je kent de eisen voor nieuwbouw uit het hoofd: vloer 3,7, gevel 4,7 en dak 6,3 m²K/W.|You know the Dutch requirements for new buildings by heart: floor 3.7, wall 4.7 and roof 6.3 m²K/W.
4|Vocht|Moisture|Je maakt een Rc- en dauwpuntberekening en weet waar de dampremmer hoort en waarom.|You make an Rc and dew point calculation and know where the vapour barrier goes and why.
4|Detailleren|Detailing|Je ontwerpt een detail dat waterdicht, luchtdicht, zonder koudebrug en maakbaar is, en legt de volgorde van maken uit.|You design a detail that is watertight, airtight, free of thermal bridges and buildable, and explain the order of assembly.
4|Houtskeletbouw|Timber frame|Je tekent stijlen, regels, lateien, beplating en folies en deelt de elementen in.|You draw studs, rails, lintels, sheathing and membranes and divide the elements.
3|Constructie|Structures|Je volgt de krachten van dak naar fundering en ziet wanneer je een constructeur nodig hebt.|You follow the loads from roof to foundation and see when you need a structural engineer.
3|Bouwregels|Building regulations|Je leest, begrijpt en past het Bbl toe op vrije hoogte, trap, daglicht, ventilatie en vluchtroute.|You read, understand and apply the Bbl to headroom, stairs, daylight, ventilation and escape routes.
6|Tekenprogramma|Drawing software|Je beheerst groepen, filters, gedeelde modellen en samengestelde onderdelen zo goed dat je het een ander leert.|You master groups, filters, shared models and assemblies well enough to teach others.
2|Brand en begrippen|Fire and its terms|Je kent de begrippen en herkent een brandscheiding op tekening.|You know the terms and recognise a fire separation on a drawing.`,
B4: `
5|Tekeningen controleren|Checking drawings|Je controleert het werk van junioren en legt uit waarom iets fout is, niet alleen dat het fout is.|You check juniors’ work and explain why something is wrong, not just that it is.
4|Renovatie|Renovation|Je beoordeelt een bestaand gebouw, kent oude bouwwijzen en weet welke eis geldt bij verbouw.|You assess an existing building, know old building methods and know which requirement applies to alterations.
4|Brandcompartimenten|Fire compartments|Je deelt een gebouw in brandcompartimenten in en geeft ze aan op tekening.|You divide a building into fire compartments and show them on the drawing.
4|WBDBO|Fire resistance between spaces|Je bepaalt hoeveel minuten er tussen twee ruimten nodig is en kiest een wand of vloer die dat haalt.|You determine how many minutes are needed between two spaces and choose a wall or floor that achieves it.
4|Doorvoeren en aansluitingen|Penetrations and junctions|Je detailleert aansluitingen en doorvoeren zo dat de scheiding heel blijft.|You detail junctions and penetrations so that the separation stays intact.
4|Geluid|Acoustics|Je kent het verschil tussen lucht- en contactgeluid en voorkomt geluidslekken in een detail.|You know the difference between airborne and impact sound and prevent sound leaks in a detail.
4|Samenwerken in modellen|Working with models|Je legt modellen van constructeur en installateur over het jouwe en lost botsingen op.|You overlay the engineer’s and installer’s models on yours and resolve clashes.
5|Schrijven en spreken|Writing and speaking|Je schrijft een helder advies zonder fouten en legt het uit aan iemand die geen vakman is.|You write clear, error-free advice and explain it to someone outside the trade.
4|Vluchtroutes|Escape routes|Je ontwerpt de routes naar buiten en controleert afstand, breedte en aantal personen.|You design the routes to the outside and check distance, width and number of people.`,
B5: `
4|Plannen|Planning|Je maakt een planning per fase, met wie wat wanneer nodig heeft, en stuurt op tijd bij.|You make a schedule per phase, with who needs what and when, and adjust in time.
4|Budget|Budget|Je begroot uren, volgt ze per week en ziet meerwerk voordat het is uitgevoerd.|You estimate hours, follow them weekly and spot extra work before it is done.
4|Contract|Contract|Je kent de DNR op hoofdlijnen: opdracht, wijziging, aansprakelijkheid en betaling.|You know the main points of the DNR terms: commission, change, liability and payment.
4|Vergaderen|Meetings|Je leidt een ontwerp- of bouwvergadering en legt besluiten vast met naam en datum.|You chair a design or site meeting and record decisions with a name and date.
5|Leidinggeven|Leading people|Je verdeelt werk naar niveau, bespreekt fouten eerlijk en helpt mensen een laag hoger.|You divide work by level, discuss mistakes honestly and help people move up a layer.
4|Kwaliteitsborging|Quality assurance|Je weet wat de Wkb vraagt en zorgt dat bewijs tijdens het werk wordt verzameld.|You know what the Dutch quality assurance act asks and make sure evidence is collected during the work.`,
B6: `
5|Haalbaarheid|Feasibility|Je weegt techniek, regels, kosten en tijd en geeft per variant aan wat het grootste risico is.|You weigh engineering, rules, cost and time and name the biggest risk of each option.
5|Omgevingsrecht|Planning law|Je leest een omgevingsplan en ziet waar een plan past, afwijkt of vastloopt.|You read a local plan and see where a design fits, deviates or gets stuck.
5|Kosten|Cost|Je maakt een raming op hoofdlijnen en herkent een offerte die niet klopt.|You make an outline estimate and recognise a quote that is not right.
5|Belangen|Interests|Je kent het doel van elke partij en vindt een oplossing waar iedereen mee verder kan.|You know every party’s goal and find a solution they can all work with.
5|Breed vakinzicht|Broad insight|Je kent genoeg van constructie, installatie en bouwfysica om de juiste vraag aan de specialist te stellen.|You know enough about structures, services and physics to ask the specialist the right question.`,
B7: `
6|Vakgebied|The field|Je kent de geschiedenis, normen en nieuwste ontwikkelingen van je vak en kunt ze op waarde schatten.|You know the history, standards and latest developments of your field and can judge their worth.
6|Onderzoek|Investigation|Je zoekt de oorzaak van schade uit met metingen en bronnen, en scheidt feit van mening.|You find the cause of damage using measurements and sources, and separate fact from opinion.
5|Recht|Law|Je kent de rol van een deskundige, zorgplicht en aansprakelijkheid.|You know the role of an expert, duty of care and liability.
6|Kennis delen|Sharing knowledge|Je schrijft, geeft les en zet een werkwijze op die zonder jou blijft bestaan.|You write, teach and set up a method that lasts without you.`,
R1: `
4|Opnemen|Surveying|Je meet een scheef gebouw in, met vaste meetlijnen en diagonalen, en legt schade vast.|You measure an irregular building using fixed lines and diagonals, and record damage.
3|Oude verbindingen|Traditional joints|Je herkent pen-en-gat, kapspanten, balkankers en metselverbanden en tekent ze correct.|You recognise mortise and tenon joints, roof trusses, wall anchors and brick bonds and draw them correctly.
3|Archief|Archives|Je zoekt oude bouwtekeningen op en vergelijkt ze met wat er staat.|You find old building drawings and compare them with what is there.
2|Bouwstijlen|Building styles|Je plaatst een gevel op hoofdlijnen in de tijd.|You broadly place a facade in its period.`,
R2: `
3|Bouwstijlen|Building styles|Je herkent stijlen aan gevel, venster, lijst en kap en noemt de periode.|You recognise styles by facade, window, cornice and roof and name the period.
3|Restauratietechniek|Restoration techniques|Je kent herstel van hout, voegwerk, natuursteen en stucwerk en weet welke mortel bij oud metselwerk past.|You know repairs to timber, pointing, stone and plaster and which mortar suits old brickwork.
3|Fundering op staal en palen|Foundations|Je beoordeelt een inspectie van fundering en palen en ziet wanneer een constructeur nodig is.|You assess an inspection of foundations and piles and see when an engineer is needed.
3|Monumentenregels|Heritage rules|Je weet wanneer een vergunning nodig is en wat een commissie wil zien.|You know when a permit is needed and what a committee wants to see.
3|Begroten|Estimating|Je maakt een begroting per onderdeel met een post voor wat je nog niet kunt zien.|You make an estimate per part with an allowance for what cannot be seen yet.`,
R3: `
5|Bouwstijlen|Building styles|Je hebt parate kennis van Nederlandse bouwstijlen vanaf de vijftiende eeuw.|You have ready knowledge of Dutch building styles from the fifteenth century onwards.
5|Oude bouwmethoden|Historic methods|Je weet hoe er per periode werd gebouwd en welke gebreken daarbij horen.|You know how buildings were made in each period and which defects go with it.
5|Restauratietechniek|Restoration techniques|Je kiest tussen behouden, herstellen en vernieuwen en onderbouwt die keuze.|You choose between keeping, repairing and renewing and substantiate the choice.
5|Bouwhistorisch onderzoek|Building history research|Je leest bouwsporen, dateert onderdelen en waardeert ze in een rapport.|You read traces in the building, date parts and value them in a report.
4|Herbestemming|Conversion|Je past nieuw gebruik, isolatie en brandveiligheid in zonder de waarde te verliezen.|You fit in new use, insulation and fire safety without losing the heritage value.`,
C1: `
2|Krachten|Forces|Je legt trek, druk, buiging en dwarskracht uit met een voorbeeld uit een gebouw.|You explain tension, compression, bending and shear with an example from a building.
2|Materialen|Materials|Je kent de namen op een tekening, zoals C20/25, B500B, S235 en C24, en weet wat ze betekenen.|You know the names on a drawing, such as C20/25, B500B, S235 and C24, and what they mean.
3|Constructietekening lezen|Reading structural drawings|Je leest balkenplan, funderingsplan, palenplan en wapeningstekening.|You read beam layout, foundation plan, pile plan and reinforcement drawing.
3|Tekenprogramma|Drawing software|Je modelleert kolommen, balken, vloeren en funderingsstroken en labelt ze.|You model columns, beams, floors and strip foundations and tag them.
3|Nauwkeurig werken|Working accurately|Je verwerkt rode correcties volledig en vinkt ze af.|You process all red-pen corrections and tick them off.`,
C2: `
4|Wapening tekenen|Drawing reinforcement|Je tekent staven, beugels, dekking, laslengte en buigvorm, en maakt een buigstaat.|You draw bars, stirrups, cover, lap length and bend shape, and make a bar schedule.
4|Staal|Steel|Je kent IPE, HEA, HEB en kokers, en tekent kopplaat, voetplaat en bouten.|You know IPE, HEA, HEB and hollow sections, and draw end plate, base plate and bolts.
4|Hout|Timber|Je kent handelsmaten, balkafstanden en raveling, en tekent balkdragers en ankers.|You know standard sizes, joist spacing and trimming, and draw joist hangers and anchors.
4|Fundering|Foundations|Je tekent stroken, balken, poeren en palen met peilmaten en paalnummers.|You draw strips, beams, pile caps and piles with levels and pile numbers.
3|Stabiliteit|Stability|Je wijst aan welke wanden, verbanden en vloerschijven het gebouw recht houden.|You point out which walls, bracing and floor diaphragms keep the building upright.
4|Aansluiten op de berekening|Matching the calculation|Je controleert profiel, wapening en sterkteklasse op de tekening met het rapport ernaast.|You check section, reinforcement and strength class on the drawing against the report.`,
C3: `
3|Belastingen|Loads|Je bepaalt eigen gewicht, vloerbelasting, wind en sneeuw en maakt de combinaties voor sterkte en vervorming.|You determine self-weight, floor load, wind and snow and make the combinations for strength and deflection.
4|Mechanica|Mechanics|Je rekent een ligger op twee steunpunten met de hand: reacties, dwarskracht, M = ⅛ql² en doorbuiging.|You calculate a simply supported beam by hand: reactions, shear, M = ⅛ql² and deflection.
3|Staal, hout en beton|Steel, timber and concrete|Je toetst een ligger en kolom volgens NEN-EN 1992, 1993 en 1995 met nationale bijlage.|You check a beam and column to NEN-EN 1992, 1993 and 1995 with the Dutch annex.
3|Metselwerk|Masonry|Je toetst een penant en de oplegging van een latei volgens NEN-EN 1996.|You check a pier and a lintel bearing to NEN-EN 1996.
3|Fundering|Foundations|Je leest een sondering, kiest tussen staal en palen en toetst een strook.|You read a cone penetration test, choose between shallow and piled and check a strip.
3|Rekenrapport|Calculation report|Je schrijft uitgangspunten, schema, belasting, uitkomst en conclusie zo op dat een ander het kan narekenen.|You record assumptions, model, loads, result and conclusion so that others can recalculate it.
2|Constructie bij brand|Structure in fire|Je weet welke onderdelen bij brand moeten blijven staan en vraagt het aantal minuten op.|You know which parts must stay standing in a fire and ask for the number of minutes.`,
C4: `
4|Portalen en raamwerken|Frames|Je kiest een rekenmodel, controleert het met een handberekening en verklaart het verschil.|You choose a calculation model, check it by hand and explain the difference.
4|Stabiliteit|Stability|Je berekent wind op het gebouw en brengt die via vloeren en wanden naar de fundering.|You calculate wind on the building and carry it through floors and walls to the foundation.
4|Beton|Concrete|Je berekent wapening op buiging, dwarskracht, pons en scheurwijdte en kiest de dekking.|You calculate reinforcement for bending, shear, punching and crack width and choose the cover.
4|Verbindingen|Connections|Je berekent bouten, lassen, ankers en stiftverbindingen.|You calculate bolts, welds, anchors and dowelled connections.
4|Bestaande bouw|Existing buildings|Je beoordeelt een bestaande constructie met NEN 8700 en kent oude vloeren en staalsoorten.|You assess an existing structure with NEN 8700 and know old floors and steel grades.
4|Constructie bij brand|Structure in fire|Je bepaalt de vereiste brandwerendheid van de hoofddraagconstructie en toetst of beschermt haar.|You determine the fire resistance required for the main structure and check or protect it.`,
C5: `
5|Normen|Standards|Je kent een groot deel van de normformules uit het hoofd en weet waar ze ophouden te gelden.|You know most code formulas by heart and know where they stop being valid.
5|Mechanica|Mechanics|Je kent de belangrijkste mechanicaformules uit het hoofd en schat een uitkomst voordat je rekent.|You know the main mechanics formulas by heart and estimate a result before calculating.
5|Geotechniek|Geotechnics|Je geeft een funderingsadvies met draagvermogen, zetting en negatieve kleef volgens NEN 9997-1.|You give foundation advice with bearing capacity, settlement and negative skin friction to NEN 9997-1.
5|Tweede orde en trillingen|Second order and vibrations|Je weet wanneer vervorming de krachten vergroot en wanneer een vloer hinderlijk trilt.|You know when deformation increases forces and when a floor vibrates annoyingly.
5|Controle in het werk|Site inspection|Je keurt wapening en staal op de bouwplaats en beslist of het beton erin mag.|You inspect reinforcement and steel on site and decide whether concrete can be poured.
5|Regie|Direction|Je leidt het constructieve deel van een bouwvergadering en verdedigt je keuze met argumenten.|You lead the structural part of a site meeting and defend your choice with arguments.`,
C6: `
5|Constructieve samenhang|Structural coherence|Je controleert of alle deelconstructeurs dezelfde uitgangspunten, belastingen en stabiliteit gebruiken.|You check that all sub-engineers use the same assumptions, loads and stability system.
5|Gevolgklassen|Consequence classes|Je bepaalt de gevolgklasse en betrouwbaarheid en weet welke controle daarbij hoort.|You determine consequence class and reliability and know what checking goes with it.
5|Robuustheid|Robustness|Je bedenkt wat er gebeurt als een kolom of wand wegvalt en ontwerpt een tweede draagweg.|You consider what happens when a column or wall is lost and design an alternative load path.
5|Taakverdeling|Division of tasks|Je legt vast wie ontwerpt, berekent, controleert en vrijgeeft.|You record who designs, calculates, checks and releases.
5|Risico’s|Risks|Je maakt een constructief risicodossier en houdt het bij tot de oplevering.|You make a structural risk file and maintain it until handover.`,
C7: `
6|Schadeonderzoek|Damage investigation|Je herleidt scheuren, vervorming of bezwijken tot een oorzaak en sluit andere oorzaken uit.|You trace cracks, deformation or collapse to a cause and rule out others.
6|Normen en achtergrond|Standards and background|Je kent de achtergrond van de norm en onderbouwt een oplossing waar de norm zwijgt.|You know the background of the code and substantiate a solution where the code is silent.
6|Second opinion|Second opinion|Je rekent onafhankelijk na met een andere methode dan de eerste constructeur.|You recalculate independently using a different method from the first engineer.
5|Deskundigenrol|Expert role|Je beantwoordt precies de gestelde vraag, met bron en onzekerheid erbij.|You answer exactly the question asked, with source and uncertainty stated.`,
D1: `
3|Ontwerptekening lezen|Reading design drawings|Je haalt maten, materiaal en afwerking uit tekeningen van architect en constructeur en meldt wat ontbreekt.|You take sizes, material and finish from the architect’s and engineer’s drawings and report what is missing.
3|Tekenprogramma|Drawing software|Je modelleert losse onderdelen met een eigen merk en maakt er een staat van.|You model separate parts with their own mark and make a schedule of them.
2|Maattoleranties|Tolerances|Je legt uit waarom een onderdeel nooit precies past en waar je speling geeft.|You explain why a part never fits exactly and where you allow for play.
2|Productie|Production|Je weet hoe een plaat, balk of profiel wordt gezaagd, gefreesd en geboord.|You know how a panel, beam or section is sawn, milled and drilled.
3|Dubbelcheck|Double check|Je vergelijkt aantallen in model, staat en tekening.|You compare the quantities in model, schedule and drawing.`,
D2: `
4|Productietekening|Production drawing|Je tekent elk onderdeel met maat, merk, bewerking, materiaal en aantal, zonder dat de fabriek hoeft te bellen.|You draw every part with size, mark, machining, material and quantity, so the factory need not call.
4|Uittrekstaat|Take-off|Je maakt een staat van platen, balken, ijzerwaren en bevestigers die klopt met het model.|You make a schedule of panels, beams, hardware and fasteners that matches the model.
4|Montagetekening|Assembly drawing|Je tekent de volgorde van monteren, de hijspunten en de tijdelijke schoren.|You draw the assembly order, lifting points and temporary props.
3|Knelpunten|Problem areas|Je vindt aansluitingen waar materialen of partijen elkaar raken en werkt ze uit in een detail.|You find junctions where materials or parties meet and work them out in a detail.
4|Gegevens|Data|Je leest en controleert exportbestanden voor de fabriek.|You read and check export files for the factory.
4|Actiecyclus|Cycle of action|Je begint, werkt door en rondt een taak volledig af voordat je wisselt.|You start, carry on and fully complete a task before switching.`,
D3: `
5|Eén materiaal door en door|One material inside out|Je kent van hout, staal of CLT de maximale maten, bewerkingen, verbindingen, het krimpen en de levertijd.|For timber, steel or CLT you know the maximum sizes, machining, connections, shrinkage and lead time.
4|Transport en hijsen|Transport and lifting|Je deelt elementen in op vrachtmaat, gewicht en kraanbereik.|You divide elements by truck size, weight and crane reach.
4|Afstemming installaties|Coordination with services|Je verwerkt sparingen en leidingen voordat de productie begint.|You include openings and pipes before production starts.
4|Aansluitingen|Junctions|Je lost brand, geluid, luchtdichtheid en vocht op in één detail.|You solve fire, sound, airtightness and moisture in a single detail.
4|Kosten|Cost|Je vergelijkt twee uitwerkingen op materiaal, bewerking en montagetijd.|You compare two solutions on material, machining and assembly time.
5|Overleg|Consultation|Je legt een knelpunt met een schets voor en komt met een voorstel.|You present a problem with a sketch and bring a proposal.
4|Doorvoeren en aansluitingen|Penetrations and junctions|Je werkt een aansluiting in een brandscheiding uit volgens het testrapport van het product.|You detail a junction in a fire separation according to the product’s test report.`,
D4: `
5|Vrijgeven|Releasing|Je controleert een compleet pakket en zet je naam eronder.|You check a complete package and put your name to it.
6|Standaarddetails|Standard details|Je bouwt een bibliotheek van details die bewezen werken en houdt die bij.|You build and maintain a library of proven details.
5|Planning met de fabriek|Planning with the factory|Je plant terug vanaf de montagedatum, via productie en inkoop, naar de laatste ontwerpbeslissing.|You plan back from the assembly date, through production and purchasing, to the last design decision.
5|Vroeg meedenken|Early involvement|Je ziet in een schetsontwerp al wat straks niet te maken of te vervoeren is.|You see in a sketch design what cannot be made or transported later.
5|Meerdere materialen|Several materials|Je kent de raakvlakken tussen hout, staal, CLT en beton, zoals zakking en toleranties.|You know the interfaces between timber, steel, CLT and concrete, such as settlement and tolerances.`,
I1: `
2|Soorten installaties|Types of services|Je legt uit wat verwarming, ventilatie, water, riolering en elektra doen en waar ze in huis zitten.|You explain what heating, ventilation, water, drainage and electrics do and where they are in a house.
3|Symbolen|Symbols|Je leest en tekent de symbolen voor kanalen, leidingen, ventielen en wandcontactdozen.|You read and draw symbols for ducts, pipes, valves and sockets.
2|Ventilatiesystemen|Ventilation systems|Je kent systeem A tot en met D en het verschil tussen natuurlijk en mechanisch.|You know systems A to D and the difference between natural and mechanical.
3|Modelleren|Modelling|Je tekent leidingen op de juiste hoogte in een gedeeld model.|You draw pipes at the right height in a shared model.`,
I2: `
4|Ventilatiebalans|Ventilation balance|Je rekent met 0,9 dm³/s per m² verblijfsgebied (minimaal 7) en afvoer van 21 in de keuken, 14 in de badkamer en 7 in het toilet.|You calculate with 0.9 dm³/s per m² of occupancy area (at least 7) and extract of 21 in the kitchen, 14 in the bathroom and 7 in the toilet.
4|Riolering|Drainage|Je tekent afschot, ontluchting en standleidingen en voorkomt een te lange liggende leiding.|You draw falls, venting and stacks and avoid overlong horizontal runs.
4|Water en elektra|Water and electrics|Je houdt drinkwater koel, tekent groepen en kiest de plek van de meterkast.|You keep drinking water cool, draw circuits and choose the meter cupboard location.
4|Sparingen|Openings|Je geeft maat, plek en brandeis van elke doorvoer door aan de constructeur.|You give the engineer the size, place and fire requirement of every penetration.
3|Technische ruimte|Plant room|Je reserveert plek voor warmtepomp, boiler en unit, met ruimte om erbij te kunnen.|You reserve space for heat pump, cylinder and unit, with room for access.
3|Doorvoeren en aansluitingen|Penetrations and junctions|Je tekent bij elke leiding door een brandscheiding de juiste manchet, klep of afdichting.|You draw the right collar, damper or seal for every pipe through a fire separation.`,
I3: `
4|Warmteverlies|Heat loss|Je berekent transmissie, ventilatie en infiltratie per ruimte en kiest het vermogen.|You calculate transmission, ventilation and infiltration per room and choose the capacity.
4|Warmtepomp|Heat pump|Je kiest bron en afgifte en legt uit waarom een lage watertemperatuur zuiniger is.|You choose source and emitters and explain why a low water temperature is more efficient.
4|Kanalen en leidingen|Ducts and pipes|Je bepaalt de maat op luchtsnelheid, drukverlies en geluid.|You size on air speed, pressure loss and noise.
4|Koeling en comfort|Cooling and comfort|Je beperkt oververhitting eerst met zonwering en ventilatie, dan pas met koeling.|You limit overheating first with shading and ventilation, only then with cooling.
4|Regeling|Controls|Je beschrijft wat de installatie doet bij kou, warmte, afwezigheid en storing.|You describe what the system does in cold, heat, absence and failure.`,
I4: `
5|Installatieconcept|Services concept|Je vergelijkt concepten op energie, comfort, ruimte, onderhoud en kosten over de levensduur.|You compare concepts on energy, comfort, space, maintenance and whole-life cost.
5|Integraal ontwerp|Integrated design|Je legt schachten en hoofdroutes vast voordat het ontwerp van de constructie af is.|You fix shafts and main routes before the structural design is finished.
5|Doorvoeren en aansluitingen|Penetrations and junctions|Je stemt brandkleppen, rookafvoer en doorvoeren af op de compartimenten.|You coordinate fire dampers, smoke extraction and penetrations with the compartments.
5|Inregelen|Commissioning|Je controleert meetrapporten en vraagt door als gemeten en berekend verschillen.|You check measurement reports and ask questions when measured and calculated differ.
5|Technische omschrijving|Technical specification|Je schrijft eisen op prestatie, zodat aanbieders te vergelijken zijn.|You write performance requirements so bidders can be compared.`,
E1: `
3|Begrippen|Terms|Je kent thermische schil, gebruiksoppervlakte, aangrenzende onverwarmde ruimte, Rc-, U- en ZTA-waarde.|You know thermal envelope, usable floor area, adjacent unheated space, Rc, U and solar factor (g value).
3|Schil meten|Measuring the envelope|Je meet aan de binnenkant van de schil en rekent een onverwarmde kelder niet mee.|You measure along the inside of the envelope and leave out an unheated basement.
3|Installaties herkennen|Recognising services|Je leest typeplaten van ketel, warmtepomp, ventilatie en zonnepanelen en fotografeert ze.|You read type plates of boiler, heat pump, ventilation and solar panels and photograph them.
3|Kozijnen|Windows|Je geeft elk kozijn een merk en legt maat, glassoort, kozijnmateriaal en richting vast.|You give every window a mark and record size, glazing, frame material and orientation.
4|Bewijs|Evidence|Je legt bij elke waarde een foto, factuur of tekening vast.|You attach a photo, invoice or drawing to every value.`,
E2: `
3|BENG-indicatoren|BENG indicators|Je legt BENG 1 (energiebehoefte), BENG 2 (primair fossiel energiegebruik), BENG 3 (aandeel hernieuwbaar) en TOjuli uit.|You explain BENG 1 (energy need), BENG 2 (primary fossil energy use), BENG 3 (renewable share) and TOjuli.
4|Meettekening|Measurement drawing|Je levert een foutloze tekening met vlakken, kozijnen, oriëntatie en Rc-grenzen.|You deliver an error-free drawing with surfaces, windows, orientation and Rc boundaries.
4|Rc en dampspanning|Rc and vapour pressure|Je berekent Rc-waarden en controleert op inwendige condensatie.|You calculate Rc values and check for interstitial condensation.
3|Installatieconcepten|Services concepts|Je kent de belangrijkste combinaties van warmtepomp, warmtenet, ventilatie en zonnepanelen.|You know the main combinations of heat pump, district heating, ventilation and solar panels.
4|Leidinglengtes|Pipe lengths|Je meet de afstand van boiler naar keuken- en douchekraan, inclusief de hoogte.|You measure the distance from cylinder to kitchen and shower tap, including height.
3|Toelichten|Explaining|Je legt mondeling uit hoe een BENG-berekening in elkaar zit.|You explain out loud how a BENG calculation is put together.`,
E3: `
5|Sturen op BENG|Steering on BENG|Je weet wat vorm, glas, zonwering, luchtdichtheid, Rc en oriëntatie met BENG 1 doen.|You know what shape, glazing, shading, airtightness, Rc and orientation do to BENG 1.
5|Installatieadvies|Services advice|Je adviseert uit ervaring welk concept bij welk soort gebouw past.|You advise from experience which concept suits which type of building.
4|Koudebruggen|Thermal bridges|Je beoordeelt aansluitingen en kiest tussen een vaste toeslag en een berekende waarde.|You assess junctions and choose between a fixed allowance and a calculated value.
4|Afwijkende gebouwen|Unusual buildings|Je deelt een gebouw met meerdere functies goed in rekenzones in.|You divide a building with several functions into the right calculation zones.
5|Rapporteren|Reporting|Je schrijft een foutloos, zakelijk en goed leesbaar advies.|You write error-free, businesslike and readable advice.`,
E4: `
5|NTA 8800 en protocol|NTA 8800 and protocol|Je past de bepalingsmethode en het opnameprotocol toe en weet wat je bij ontbrekend bewijs moet aannemen.|You apply the method and survey protocol and know what to assume when evidence is missing.
5|Opnamedossier|Survey file|Je bouwt een dossier op dat een controleur zonder uitleg kan volgen.|You build a file that an auditor can follow without explanation.
4|Registreren|Registering|Je registreert het label en kent de geldigheidsduur van tien jaar.|You register the label and know its ten-year validity.
4|Maatwerk|Tailored advice|Je vertaalt het label naar maatregelen die bij het huis en de bewoner passen.|You turn the label into measures that suit the house and its resident.
5|Onafhankelijkheid|Independence|Je blijft bij de gemeten waarde, ook als de klant op een beter label hoopt.|You stand by the measured value, even if the client hopes for a better label.`,
E5: `
5|Routekaart|Roadmap|Je plant maatregelen op natuurlijke momenten, zoals dakonderhoud en vervanging van de ketel.|You plan measures at natural moments, such as roof maintenance and boiler replacement.
5|Bouwfysica|Building physics|Je voorkomt vocht, schimmel en oververhitting bij na-isolatie.|You prevent damp, mould and overheating when adding insulation.
5|Kosten en subsidie|Cost and subsidy|Je rekent de investering, besparing en onderhoudskosten door en kent de regelingen die lopen.|You work out investment, savings and maintenance cost and know the current schemes.
5|Berekend en werkelijk|Calculated and actual|Je verklaart waarom een gebouw meer of minder gebruikt dan berekend.|You explain why a building uses more or less than calculated.
6|Team|Team|Je controleert berekeningen van anderen en traint adviseurs.|You check others’ calculations and train advisers.`,
V1: `
3|Oppervlakten|Floor areas|Je kent BVO, GO en VVO volgens NEN 2580 en weet wat wel en niet meetelt.|You know gross, usable and lettable floor area to NEN 2580 and what counts and what does not.
3|Openbare bronnen|Public sources|Je zoekt gegevens op in het kadaster, de basisregistratie van adressen en gebouwen en het omgevingsplan.|You look up data in the land registry, the address and building register and the local plan.
3|Gebouwdossier|Building file|Je houdt tekeningen, contracten, keuringen en foto’s vindbaar en actueel.|You keep drawings, contracts, inspections and photos findable and current.
3|Gebreken herkennen|Recognising defects|Je herkent houtrot, scheuren, lekkage en optrekkend vocht en maakt er een goede foto van.|You recognise timber rot, cracks, leaks and rising damp and take a proper photo.
2|Vastgoedtermen|Property terms|Je legt huur, servicekosten, leegstand en exploitatie uit.|You explain rent, service charges, vacancy and operations.`,
V2: `
4|Conditiemeting|Condition survey|Je beoordeelt bouwdelen op ernst, omvang en intensiteit volgens NEN 2767.|You assess building parts on severity, extent and intensity to NEN 2767.
4|Onderhoudsplan|Maintenance plan|Je zet maatregelen, cyclus en kosten per jaar in een meerjarenplan.|You put measures, cycles and yearly cost in a long-term plan.
4|Verplichte keuringen|Mandatory inspections|Je bewaakt keuringen van onder meer lift, brandmeldinstallatie, stookinstallatie en legionella.|You track inspections of lifts, fire alarm, heating plant, legionella and more.
4|Offertes|Quotes|Je schrijft een duidelijke werkomschrijving en vergelijkt offertes op dezelfde inhoud.|You write a clear scope of work and compare quotes on the same content.
4|Huurderscontact|Tenant contact|Je bevestigt een klacht, geeft een termijn en meldt wanneer het klaar is.|You confirm a complaint, give a term and report when it is done.`,
V3: `
4|Exploitatie|Operations|Je maakt een begroting van huur, leegstand, onderhoud, belasting en beheer en verklaart de afwijking.|You budget rent, vacancy, maintenance, tax and management and explain deviations.
4|Rendement|Return|Je legt bruto en netto aanvangsrendement uit en rekent ze uit.|You explain and calculate gross and net initial yield.
4|Huurrecht|Tenancy law|Je kent het verschil tussen woonruimte, winkelruimte en kantoor en schakelt op tijd een jurist in.|You know the difference between residential, retail and office lettings and call in a lawyer in time.
4|Contracten|Contracts|Je maakt afspraken over termijn, indexering, onderhoud en oplevering.|You agree on term, indexation, maintenance and handover.
4|Verduurzamen|Making buildings sustainable|Je koppelt energiemaatregelen aan het onderhoudsplan.|You link energy measures to the maintenance plan.`,
V4: `
5|Residueel rekenen|Residual calculation|Je rekent van opbrengst terug via bouwkosten en bijkomende kosten naar de waarde van de grond.|You calculate back from revenue, through building and additional cost, to the value of the land.
4|Omgevingsplan|Local plan|Je leest functie, bouwvlak, hoogte en parkeernorm en schat de kans op medewerking in.|You read use, building zone, height and parking standard and estimate the chance of approval.
5|Risico’s|Risks|Je onderzoekt bodem, asbest, fundering, monument en erfdienstbaarheid voordat er getekend wordt.|You investigate soil, asbestos, foundation, heritage and easements before anything is signed.
4|Herbestemmen|Conversion|Je beoordeelt daglicht, vloerhoogte, constructie en vluchtroutes van een leeg gebouw.|You assess daylight, floor height, structure and escape routes of an empty building.
5|Scenario’s|Scenarios|Je laat zien wat er gebeurt als rente, bouwkosten of verkoopprijs verandert.|You show what happens when interest, building cost or selling price changes.`,
V5: `
5|Portefeuillestrategie|Portfolio strategy|Je deelt gebouwen in op aanhouden, verbeteren, herbestemmen of verkopen.|You sort buildings into keep, improve, convert or sell.
5|Financiering|Finance|Je begrijpt kasstroom, contante waarde, schuldgraad en rentegevoeligheid.|You understand cash flow, present value, loan-to-value and interest sensitivity.
5|Waardering|Valuation|Je beoordeelt een taxatierapport op uitgangspunten en vergelijkingen.|You assess a valuation report on its assumptions and comparables.
5|Verduurzamingsplan|Sustainability plan|Je verdeelt budget over het bezit waar het de meeste winst geeft.|You spread the budget across the portfolio where it yields most.
5|Besturen|Governance|Je legt een besluit voor met alternatieven, gevolgen en risico.|You present a decision with alternatives, consequences and risk.`,
BBL: `
3|Het Bbl lezen|Reading the Bbl|Je vindt via gebruiksfunctie en tabel het juiste artikel en legt uit of nieuwbouw, verbouw of bestaande bouw geldt.|You find the right article through use function and table and explain whether new build, alteration or existing applies.
4|Oppervlakten|Floor areas|Je tekent BVO, GO, verblijfsgebied en verblijfsruimte in met elk een eigen kleur en maakt er een tabel van.|You mark gross and usable floor area, occupancy area and rooms in separate colours and put them in a table.
4|Daglicht|Daylight|Je berekent de equivalente daglichtoppervlakte volgens NEN 2057, met belemmering en overstek. Voor een nieuwe woning is dat minstens 10% van het verblijfsgebied.|You calculate the equivalent daylight area to NEN 2057, with obstruction and overhang. For a new home it is at least 10% of the occupancy area.
4|Ventilatie|Ventilation|Je maakt een balans met 0,9 dm³/s per m² verblijfsgebied (minimaal 7), en afvoer van 21 (keuken), 14 (bad) en 7 (toilet).|You make a balance with 0.9 dm³/s per m² of occupancy area (at least 7), and extract of 21 (kitchen), 14 (bathroom) and 7 (toilet).
3|Vrije hoogte, trap en deur|Headroom, stairs and doors|Je toetst vrije hoogte (2,6 m in een nieuwe woning), trapmaten, doorgangen en hekwerken.|You check headroom (2.6 m in a new home), stair sizes, clear openings and balustrades.
2|Brand en begrippen|Fire and its terms|Je legt uit wat brandcompartiment, WBDBO, brandwerendheid en R, E en I betekenen.|You explain fire compartment, resistance between spaces, fire resistance and R, E and I.
3|Brandcompartimenten|Fire compartments|Je tekent de compartimenten in en toetst hun grootte.|You mark the compartments and check their size.
3|Vluchtroutes|Escape routes|Je toetst loopafstand, doorgang en het aantal personen per uitgang.|You check walking distance, clear passage and the number of people per exit.
3|WBDBO|Fire resistance between spaces|Je zoekt per scheiding de eis op en controleert of de gekozen opbouw die haalt.|You look up the requirement per separation and check whether the chosen build-up achieves it.
2|Geluid en vocht|Sound and moisture|Je weet welke eisen gelden tussen woningen en van buiten, en wanneer een specialist moet rekenen.|You know the requirements between homes and from outside, and when a specialist must calculate.
2|Energie en milieu|Energy and environment|Je weet wanneer een BENG-berekening en milieuprestatieberekening nodig zijn.|You know when a BENG calculation and an environmental performance calculation are needed.
3|Rapport|Report|Je noemt per eis het artikel, de waarde in het plan en de conclusie, en legt je berekening mondeling uit.|For each requirement you give the article, the value in the design and the conclusion, and explain your calculation out loud.`,
VG: `
4|Soorten toestemming|Types of consent|Je kent het verschil tussen de omgevingsplanactiviteit, de technische bouwactiviteit, een melding en vergunningsvrij bouwen.|You know the difference between the planning activity, the technical building activity, a notification and permit-free building.
4|Overheden|Authorities|Je weet wanneer je bij gemeente, provincie, waterschap, omgevingsdienst of Rijkswaterstaat moet zijn.|You know when to go to municipality, province, water board, environmental service or the national water authority.
4|Omgevingsplan|Local plan|Je leest bouwvlak, hoogte, functie en welstandsregels voor een adres.|You read building zone, height, use and design rules for an address.
4|Termijnen|Deadlines|Je kent de gewone procedure van 8 weken, de verlenging van 6 weken en de bezwaartermijn van 6 weken.|You know the regular procedure of 8 weeks, the 6-week extension and the 6-week objection period.
4|Onderzoeken|Studies|Je bepaalt welke onderzoeken nodig zijn, zoals bodem, flora en fauna, geluid, archeologie en stikstof.|You determine which studies are needed, such as soil, ecology, noise, archaeology and nitrogen.
3|Kwaliteitsborging|Quality assurance|Je weet wanneer een kwaliteitsborger nodig is, en wanneer je de bouw- en gereedmelding doet.|You know when a quality assurer is needed and when to file the start and completion notifications.
3|Slopen en saneren|Demolition and remediation|Je weet wanneer een sloopmelding en asbestonderzoek nodig zijn.|You know when a demolition notification and asbestos survey are needed.`,
N: `
3|Soorten uitstoot|Types of emission|Je legt NOx en NH₃ uit en weet waar ze op een bouwplaats vandaan komen.|You explain NOx and NH₃ and know where they come from on a building site.
3|Coördinaten|Coordinates|Je werkt met RD-coördinaten en plaatst bouwplaats, rijroute en bron op de juiste plek.|You work with Dutch RD coordinates and place site, route and source correctly.
4|Invoer verzamelen|Collecting input|Je vraagt per machine bouwjaar, vermogen, draaiuren en brandstof op, en het aantal ritten.|For every machine you ask for year, power, hours and fuel, and the number of trips.
3|Aanleg en gebruik|Construction and use|Je berekent de bouwfase en de gebruiksfase apart.|You calculate the construction phase and the use phase separately.
2|Natuurgebieden|Nature areas|Je weet wat een Natura 2000-gebied en een kritische depositiewaarde zijn.|You know what a Natura 2000 site and a critical load are.
3|Toelichten|Explaining|Je kent de handleiding, legt mondeling uit hoe de berekening werkt en noemt de aannames in het rapport.|You know the manual, explain out loud how the calculation works and state the assumptions in the report.`,
PC: `
5|Fasering|Phasing|Je kent de producten van elke ontwerpfase en laat een fase pas ingaan als de vorige akkoord is.|You know the output of every design phase and start one only when the previous is approved.
5|Planning en budget|Schedule and budget|Je bewaakt het kritieke pad, uren en kosten en meldt afwijkingen voordat ze een probleem zijn.|You track critical path, hours and cost and report deviations before they become a problem.
4|Aanbesteden|Tendering|Je stelt de stukken samen, beantwoordt vragen gelijk voor iedereen en vergelijkt inschrijvingen.|You compile the documents, answer questions equally for everyone and compare bids.
4|Contracten|Contracts|Je kent de rolverdeling bij traditioneel bouwen, bouwteam en design and build.|You know the division of roles in traditional contracts, construction teams and design and build.
5|Onderhandelen|Negotiating|Je kent je grens, zoekt het belang achter het standpunt en legt de afspraak vast.|You know your limit, look for the interest behind the position and record the agreement.
4|Opleveren|Handover|Je regelt vooropname, restpunten, revisie en overdracht van het dossier.|You arrange pre-inspection, snags, as-built drawings and transfer of the file.`,
KB: `
4|Hoeveelheden|Quantities|Je haalt hoeveelheden uit model en tekening en controleert ze met een tweede methode.|You take quantities from model and drawing and check them with a second method.
4|Kostenopbouw|Cost build-up|Je onderscheidt arbeid, materiaal, materieel, onderaanneming en de staartkosten.|You distinguish labour, material, equipment, subcontracting and overheads.
4|Codering|Classification|Je ordent een raming met NL-SfB en een bestek volgens de STABU-indeling.|You organise an estimate by NL-SfB and a specification by the Dutch STABU structure.
4|Eisen omschrijven|Specifying|Je schrijft per onderdeel materiaal, prestatie, uitvoering en controle op, zonder dubbelzinnigheid.|For each part you describe material, performance, workmanship and checking, without ambiguity.
4|Prijspeil|Price level|Je noemt de datum en bron van prijzen en rekent oude prijzen om.|You state date and source of prices and convert old ones.
4|Onzekerheid|Uncertainty|Je geeft een bandbreedte die past bij de ontwerpfase.|You give a range that suits the design phase.`,
OZ: `
4|Keuringsmomenten|Inspection points|Je weet wat je moet zien voordat het dicht gaat: wapening, isolatie, folies, doorvoeren en ankers.|You know what to see before it is closed up: reinforcement, insulation, membranes, penetrations and anchors.
4|Doorvoeren en aansluitingen|Penetrations and junctions|Je keurt brandmanchetten, kleppen en afdichtingen voordat het plafond dichtgaat.|You inspect fire collars, dampers and seals before the ceiling is closed.
4|Uitvoering|Workmanship|Je kent de juiste werkwijze en toleranties van metselwerk, beton, hout en dakwerk.|You know the right method and tolerances for brickwork, concrete, timber and roofing.
4|Meten|Measuring|Je controleert peil, maat en haaksheid zelf met waterpas, laser en meetband.|You check level, size and squareness yourself with level, laser and tape.
4|Vastleggen|Recording|Je noteert datum, plek, foto, afwijking en afspraak, zodat het later als bewijs telt.|You record date, place, photo, deviation and agreement so it counts as evidence later.
4|Veiligheid|Safety|Je herkent gevaar bij hoogte, hijsen, sleuven en asbest en weet wanneer het werk stil moet.|You recognise danger from height, lifting, trenches and asbestos and know when work must stop.
4|Kwaliteitsborging|Quality assurance|Je kent het borgingsplan en levert de bewijzen voor het dossier.|You know the assurance plan and supply the evidence for the file.`,
BIM: `
5|IFC|IFC|Je kent klassen, eigenschappen en de opbouw van een IFC-model en controleert een export.|You know the classes, properties and structure of an IFC model and check an export.
5|Informatieafspraken|Information agreements|Je maakt een ILS en BIM-protocol en controleert modellen daarop.|You write an information delivery specification and BIM protocol and check models against them.
5|Botsingen|Clashes|Je stelt een zinvolle controle in, scheidt echte botsingen van ruis en deelt ze via BCF.|You set up a useful check, separate real clashes from noise and share them through BCF.
4|Codering|Classification|Je past NL-SfB toe en houdt namen, merken en nulpunt gelijk in alle modellen.|You apply NL-SfB and keep names, marks and origin the same in all models.
4|Programmeren|Programming|Je schrijft een script met variabelen, lussen en foutafhandeling, en legt vast wat het doet.|You write a script with variables, loops and error handling, and document what it does.
5|Begeleiden|Coaching|Je helpt collega’s bij hun eigen model en maakt korte instructies.|You help colleagues in their own model and write short instructions.`,
AR: `
3|Archieven kennen|Knowing the archives|Je weet of je bij de gemeente, een regionaal archief of een digitaal loket moet zijn.|You know whether to go to the municipality, a regional archive or an online desk.
3|Zoeken|Searching|Je zoekt op oud adres, kadastraal nummer, jaar en dossiernummer.|You search by former address, cadastral number, year and file number.
3|Stukken herkennen|Recognising documents|Je onderscheidt bouwtekening, constructieberekening, palenplan en vergunning en ziet welke versie geldt.|You tell building drawing, structural calculation, pile plan and permit apart and see which version applies.
3|Beoordelen|Judging|Je vergelijkt de tekening met foto’s en het gebouw, want niet alles is gebouwd zoals getekend.|You compare the drawing with photos and the building, as not everything was built as drawn.
4|Vastleggen|Recording|Je bewaart een scan met bron, datum en dossiernummer op de vaste plek.|You store a scan with source, date and file number in the fixed place.`,
CD: `
5|Uitgangspunten|Assumptions|Je controleert of de leverancier dezelfde belasting, maten, milieuklasse en brandeis gebruikt.|You check that the supplier uses the same loads, sizes, exposure class and fire requirement.
5|Maten en aansluiting|Sizes and interfaces|Je legt de tekening over die van jou en controleert stramien, peil, sparing en oplegging.|You overlay the drawing on yours and check grid, level, opening and bearing.
5|Berekening|Calculation|Je controleert de belangrijkste uitkomst met een eigen schatting.|You check the main result with your own estimate.
4|Opmerkingen|Comments|Je schrijft per opmerking wat er niet klopt, waarom en wat je verwacht.|For each comment you write what is wrong, why and what you expect.
4|Status|Status|Je houdt versie, datum en akkoord bij en weet dat controle de verantwoordelijkheid van de maker niet overneemt.|You track version, date and approval and know that checking does not take over the maker’s responsibility.`,
LM: `
6|Vakinhoud|Subject matter|Je beheerst wat je uitlegt een laag hoger dan je leerling.|You master what you explain one layer above your trainee.
5|Uitleggen|Explaining|Je doet het voor, laat het nadoen en laat het daarna zelfstandig doen.|You demonstrate, let them copy it and then let them do it alone.
5|Leren begrijpen|Understanding learning|Je herkent een onbegrepen begrip, een te grote stap en het gemis van een echt voorbeeld.|You recognise a misunderstood word, too steep a step and the lack of a real example.
5|Beoordelen|Assessing|Je toetst aan het meetpunt en niet aan je gevoel, en legt de uitkomst uit.|You assess against the measure, not your feeling, and explain the result.
5|Gesprek|Conversation|Je bespreekt elke drie weken wat beter ging en kiest samen het volgende doel.|Every three weeks you discuss what improved and choose the next goal together.`,
};
const kennis = {};
for (const [code, text] of Object.entries(raw)) {
  kennis[code] = text.trim().split('\n').map((line) => {
    const p = line.split('|');
    if (p.length !== 5 || !/^[1-6]$/.test(p[0])) throw new Error(`Kennisregel klopt niet (${code}): ${line}`);
    return { n: Number(p[0]), t: [p[1], p[2]], d: [p[3], p[4]] };
  });
}
// wiskunde: onderwerp en competentie staan één keer in functieprofielen-cursussen-wiskunde.js
const wis = require('./functieprofielen-cursussen-wiskunde.js');
for (const [role, list] of Object.entries(wis.functies)) for (const x of list.split(' ')) {
  const [nr, n] = x.split(':');
  const p = wis.onderwerpen[`WIS-${nr}`].split('|');
  if (!kennis[role]) throw new Error(`Onbekende functie bij wiskunde: ${role}`);
  kennis[role].push({ n: Number(n), t: [p[0], p[1]], d: [p[2], p[3]] });
}
module.exports = { scale, kennis };
