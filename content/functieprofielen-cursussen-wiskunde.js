/**
 * Domein wiskunde (WIS): twaalf korte cursussen in vier stappen, met per stap een examen.
 * Regelopbouw: zie functieprofielen-cursus-lezen.js. De examenvragen staan in
 * academy/functieprofielen/wiskunde-examen.js.
 * onderwerpen: code: titel nl|en|competentie nl|en
 * functies: per functie het onderwerp en het niveau (1-6) dat er nieuw bij komt.
 */
const { lees } = require('./functieprofielen-cursus-lezen.js');
const onderwerpen = {
  'WIS-01': 'Rekenen en afronden|Arithmetic and rounding|Je rekent in de goede volgorde, werkt met breuken en rondt pas aan het eind af.|You calculate in the right order, work with fractions and round only at the end.',
  'WIS-02': 'Eenheden|Units|Je rekent lengte, oppervlakte, inhoud en kracht om zonder een nul te verliezen.|You convert length, area, volume and force without losing a zero.',
  'WIS-03': 'Schaal en procenten|Scale and percentages|Je rekent met schaal, verhoudingen, toeslagen en btw, ook terug.|You calculate with scale, ratios, allowances and VAT, also backwards.',
  'WIS-04': 'Oppervlakte en inhoud|Area and volume|Je bepaalt oppervlakte en inhoud van samengestelde vormen en trekt openingen af.|You determine area and volume of composite shapes and deduct openings.',
  'WIS-05': 'Pythagoras|Pythagoras|Je berekent een schuine zijde en controleert of een hoek haaks is.|You calculate a sloping side and check whether a corner is square.',
  'WIS-06': 'Hoeken en helling|Angles and slope|Je rekent met graden, procenten en afschot en gebruikt sinus, cosinus en tangens.|You calculate with degrees, percentages and falls and use sine, cosine and tangent.',
  'WIS-07': 'Formules|Formulas|Je vult een formule goed in en schrijft hem om naar de onbekende.|You fill in a formula correctly and rearrange it for the unknown.',
  'WIS-08': 'Machten en wortels|Powers and roots|Je voorspelt wat er gebeurt als een maat twee keer zo groot wordt.|You predict what happens when a size doubles.',
  'WIS-09': 'Grafieken|Graphs|Je leest een grafiek af, bepaalt de helling en vindt een snijpunt.|You read a graph, determine the slope and find an intersection.',
  'WIS-10': 'Vectoren|Vectors|Je telt krachten met een richting op en ontbindt een schuine kracht.|You add forces that have a direction and resolve a sloping force.',
  'WIS-11': 'Differentiëren en integreren|Differentiation and integration|Je vindt een grootste waarde met de helling en een totaal met de oppervlakte onder een lijn.|You find a largest value from the slope and a total from the area under a line.',
  'WIS-12': 'Schatten en spreiding|Estimating and spread|Je schat vooraf de uitkomst en beoordeelt of een verschil in metingen normaal is.|You estimate the result beforehand and judge whether a difference in measurements is normal.',
};
const functies = {
  B1: '01:3 02:3 03:3', B2: '04:3 05:3', B3: '04:4 05:4 06:4', B4: '12:4', R1: '05:4 06:3',
  C1: '01:3 02:3 03:3 05:3', C2: '04:4 06:3', C3: '06:4 07:4 08:4 09:3', C4: '09:4 10:4 11:3 12:4', C5: '11:4',
  D1: '01:3 02:3 04:3 05:3', D2: '05:4 06:4', D3: '07:4 12:4',
  I1: '01:3 02:3 03:3', I2: '04:4 06:4', I3: '07:4 08:3 09:4',
  E1: '01:3 02:3 04:3', E2: '03:4 07:3', E3: '09:3 12:4',
  V1: '02:3 04:3', V3: '03:4 07:3', V4: '08:4 09:4',
  N: '02:4', PC: '03:4', KB: '03:5 04:5 12:4', OZ: '05:4 06:4 12:3', CD: '02:5 12:5',
};
const stappen = [
  { t: ['Rekenen en maten', 'Arithmetic and sizes'], d: ['Hier begint iedereen. Na deze stap reken je maten, schaal en toeslagen uit zonder fouten in nullen of afronding.', 'Everyone starts here. After this step you calculate sizes, scale and allowances without errors in zeros or rounding.'], c: ['WIS-01', 'WIS-02', 'WIS-03'] },
  { t: ['Vorm en ruimte', 'Shape and space'], d: ['Voor wie tekent, uitzet of hoeveelheden bepaalt. Na deze stap reken je aan gevels, daken en afschot.', 'For anyone who draws, sets out or measures quantities. After this step you calculate façades, roofs and falls.'], c: ['WIS-04', 'WIS-05', 'WIS-06'] },
  { t: ['Formules en grafieken', 'Formulas and graphs'], d: ['Voor wie gaat rekenen of adviseren. Na deze stap begrijp je wat een formule doet en kun je hem omschrijven.', 'For anyone who will calculate or advise. After this step you understand what a formula does and can rearrange it.'], c: ['WIS-07', 'WIS-08', 'WIS-09'] },
  { t: ['Wiskunde voor mechanica', 'Mathematics for mechanics'], d: ['Voor de constructeur en iedereen die berekeningen controleert. Na deze stap begrijp je waar de formules uit de mechanica vandaan komen.', 'For the structural engineer and anyone who checks calculations. After this step you understand where the formulas in mechanics come from.'], c: ['WIS-10', 'WIS-11', 'WIS-12'] },
];
// wiskunde die een andere cursus nodig heeft
const nodig = { 'CON-01': ['WIS-02', 'WIS-10'], 'CON-03': ['WIS-07', 'WIS-08', 'WIS-09', 'WIS-11'], 'CON-04': ['WIS-04', 'WIS-10'], 'CON-02': ['WIS-03', 'WIS-04'], 'CON-05': ['WIS-07', 'WIS-08'], 'CON-06': ['WIS-07', 'WIS-08'], 'CON-07': ['WIS-07', 'WIS-08'], 'CON-14': ['WIS-08', 'WIS-09'],
  'TEK-01': ['WIS-02', 'WIS-03'], 'TEK-03': ['WIS-01', 'WIS-02'], 'TEK-04': ['WIS-02', 'WIS-04'], 'TEK-07': ['WIS-04'], 'DET-01': ['WIS-01'], 'DET-03': ['WIS-04'], 'DET-06': ['WIS-03'], 'DET-07': ['WIS-08', 'WIS-12'],
  'FYS-01': ['WIS-02', 'WIS-07'], 'FYS-02': ['WIS-07'], 'FYS-04': ['WIS-04'], 'FYS-05': ['WIS-07'], 'FYS-06': ['WIS-07'], 'FYS-07': ['WIS-04', 'WIS-07'], 'FYS-08': ['WIS-07'], 'UIT-01': ['WIS-04'], 'UIT-02': ['WIS-04'], 'UIT-03': ['WIS-05'] };

const cursussen = lees({
'WIS-01': ['rekenen-en-afronden', 'fouten', `
doel Je rekent in de goede volgorde, werkt met breuken en rondt pas aan het eind af.|You calculate in the right order, work with fractions and round only at the end.
u De volgorde|The order|Eerst wat tussen haakjes staat, dan machten en wortels, dan keer en gedeeld door, en als laatste plus en min. Zo geeft 2 + 3 × 4 = 14 en (2 + 3) × 4 = 20.|First what is in brackets, then powers and roots, then multiplication and division, and finally plus and minus. So 2 + 3 × 4 = 14 and (2 + 3) × 4 = 20.
u Breuken|Fractions|Een breuk is een deling. Driekwart van een maat krijg je door te delen door 4 en keer 3 te doen: 2400 / 4 × 3 = 1800.|A fraction is a division. You get three quarters of a size by dividing by 4 and multiplying by 3: 2400 / 4 × 3 = 1800.
u Afronden|Rounding|Reken door met alle cijfers en rond pas de einduitkomst af. Rond je tussendoor af, dan stapelen de fouten zich op.|Keep all digits while calculating and round only the final result. If you round in between, the errors add up.
u Welke kant op?|Which way?|Aantallen platen of stenen rond je naar boven af. Een sterkte die een balk aankan rond je naar beneden af. Kies altijd de veilige kant.|Round numbers of boards or bricks up. Round the strength a beam can take down. Always choose the safe side.
v Een wand van 5,00 m krijgt platen van 1,20 m breed. Hoeveel platen heb je nodig?|A 5.00 m wall gets boards 1.20 m wide. How many boards do you need?
v Deel de lengte door de breedte: 5 / 1,2 = 4,17.|Divide the length by the width: 5 / 1.2 = 4.17.
v Rond naar boven af: 5 platen. Met 4 platen kom je maar tot 4 × 1,2 = 4,8 m.|Round up: 5 boards. With 4 boards you only reach 4 × 1.2 = 4.8 m.
o Meet een wand in huis. Verdeel hem in vakken van 60 cm en bereken hoeveel hele vakken er passen en hoe breed het reststuk is.|Measure a wall at home. Divide it into bays of 60 cm and calculate how many full bays fit and how wide the remainder is.
q Hoeveel is 10 − 2 × 3?|What is 10 − 2 × 3?|Eerst keer, dan min: 10 − 6 = 4.|Multiply first, then subtract: 10 − 6 = 4.
q Een trap overbrugt 2.800 mm met 15 gelijke treden. Hoe hoog is een optrede?|A stair rises 2,800 mm with 15 equal risers. How high is one riser?|2.800 / 15 = 186,7 mm. Reken met de hele uitkomst door, anders klopt de bovenste trede niet.|2,800 / 15 = 186.7 mm. Continue with the full result, otherwise the top step is wrong.
q Waarom rond je een aantal platen nooit naar beneden af?|Why do you never round a number of boards down?|Dan kom je materiaal tekort.|Then you run out of material.
m Maak tien sommen uit je eigen werk zonder rekenmachine en controleer ze daarna. Minstens negen zijn goed.|Do ten sums from your own work without a calculator and then check them. At least nine are right.`],
'WIS-02': ['eenheden', 'fouten vert', `
doel Je rekent lengte, oppervlakte, inhoud en kracht om zonder een nul te verliezen.|You convert length, area, volume and force without losing a zero.
u Lengte|Length|Een meter is 100 cm en 1.000 mm. In de bouw staan maten op tekening meestal in millimeters en peilen vaak ook.|A metre is 100 cm and 1,000 mm. In construction, sizes on drawings are usually in millimetres and levels often too.
u Oppervlakte telt dubbel|Area counts twice|Een vierkante meter is 100 bij 100 cm, dus 10.000 cm², en 1.000 bij 1.000 mm, dus 1.000.000 mm².|A square metre is 100 by 100 cm, so 10,000 cm², and 1,000 by 1,000 mm, so 1,000,000 mm².
u Inhoud telt driedubbel|Volume counts three times|Een kubieke meter is 1.000 liter. Een liter is een blokje van 10 bij 10 bij 10 cm.|A cubic metre is 1,000 litres. A litre is a cube of 10 by 10 by 10 cm.
u Massa en kracht|Mass and force|Een massa geef je in kg, een kracht in newton. Voor een schatting is 1 kg ongeveer 10 N en 100 kg ongeveer 1 kN.|Mass is given in kg, force in newtons. For an estimate, 1 kg is about 10 N and 100 kg about 1 kN.
u Reken de eenheid mee|Carry the unit along|Schrijf bij elke stap de eenheid op. Kilonewton per vierkante meter keer meter geeft kilonewton per meter. Klopt de eenheid niet, dan klopt de som niet.|Write the unit at every step. Kilonewtons per square metre times metres gives kilonewtons per metre. If the unit is wrong, the sum is wrong.
v Een betonvloer is 6 m lang, 4 m breed en 200 mm dik. Beton weegt ongeveer 25 kN/m³.|A concrete floor is 6 m long, 4 m wide and 200 mm thick. Concrete weighs about 25 kN/m³.
v Zet eerst alles in meters: 200 / 1.000 = 0,2 m.|First convert everything to metres: 200 / 1,000 = 0.2 m.
v Inhoud: 6 × 4 × 0,2 = 4,8 m³.|Volume: 6 × 4 × 0.2 = 4.8 m³.
v Gewicht: 4,8 × 25 = 120 kN, ongeveer 12.000 kg.|Weight: 4.8 × 25 = 120 kN, about 12,000 kg.
o Kies een tafelblad. Bereken de oppervlakte in m², cm² en mm², en de inhoud in liters.|Choose a table top. Calculate the area in m², cm² and mm², and the volume in litres.
q Hoeveel mm² is 25 cm²?|How many mm² is 25 cm²?|Een cm² is 10 bij 10 mm: 25 × 100 = 2.500 mm².|One cm² is 10 by 10 mm: 25 × 100 = 2,500 mm².
q Een balk krijgt 3 kN/m² over een breedte van 2 m. Wat is de lijnlast?|A beam gets 3 kN/m² over a width of 2 m. What is the line load?|3 × 2 = 6 kN/m.|3 × 2 = 6 kN/m.
q Hoeveel weegt 80 liter water, en welke kracht geeft dat?|How much does 80 litres of water weigh, and what force does that give?|Ongeveer 80 kg, dus ongeveer 0,8 kN.|About 80 kg, so about 0.8 kN.
m Reken tien waarden om, met lengte, oppervlakte, inhoud en kracht door elkaar. Alle tien zijn goed; een nul te veel is een fout.|Convert ten values, mixing length, area, volume and force. All ten are right; one zero too many is an error.`],
'WIS-03': ['schaal-en-procenten', 'bwt calc', `
doel Je rekent met schaal, verhoudingen, toeslagen en btw, ook terug.|You calculate with scale, ratios, allowances and VAT, also backwards.
u Schaal|Scale|Bij schaal 1:50 is elke millimeter op papier in het echt 50 mm. Van papier naar echt doe je keer, van echt naar papier gedeeld door.|At scale 1:50 every millimetre on paper is 50 mm in reality. From paper to reality you multiply, from reality to paper you divide.
u Procent is per honderd|Percent means per hundred|Een toeslag van 8% is keer 1,08. Een korting van 8% is keer 0,92.|An allowance of 8% is times 1.08. A discount of 8% is times 0.92.
u Terugrekenen|Calculating back|Is een bedrag inclusief 21% btw, deel dan door 1,21. Haal er dus niet 21% van af, want die 21% ging over het lagere bedrag.|If an amount includes 21% VAT, divide by 1.21. So do not take 21% off, because that 21% applied to the lower amount.
u Verhoudingen|Ratios|Een mengsel van 1 deel cement op 4 delen zand heeft 5 delen. Van 100 liter is dan 20 liter cement.|A mix of 1 part cement to 4 parts sand has 5 parts. Of 100 litres, 20 litres is cement.
v Op een tekening met schaal 1:100 meet je een gevel van 84 mm. De begroting rekent 5% zaagverlies op de gevelplint.|On a drawing at scale 1:100 you measure a façade of 84 mm. The estimate allows 5% cutting waste on the plinth.
v Echte lengte: 84 × 100 = 8.400 mm, dus 8,4 m.|Real length: 84 × 100 = 8,400 mm, so 8.4 m.
v Met zaagverlies: 8,4 × 1,05 = 8,82 m.|With cutting waste: 8.4 × 1.05 = 8.82 m.
v Staat er een maat op de tekening, gebruik dan die. Een print kan iets verkleind zijn.|If the drawing gives a dimension, use that. A print may be slightly reduced.
o Meet een kamer op en teken hem op schaal 1:50. Laat een ander de echte maten uit je tekening halen.|Measure a room and draw it at scale 1:50. Let someone else derive the real sizes from your drawing.
q Een wand is 3,6 m. Hoe lang teken je hem op schaal 1:20?|A wall is 3.6 m. How long do you draw it at scale 1:20?|3.600 / 20 = 180 mm.|3,600 / 20 = 180 mm.
q Een offerte is € 1.210 inclusief 21% btw. Wat is het bedrag zonder btw?|A quote is € 1,210 including 21% VAT. What is the amount without VAT?|1.210 / 1,21 = 1.000 euro.|1,210 / 1.21 = 1,000 euros.
q Een prijs stijgt eerst 10% en daalt dan 10%. Ben je terug bij het begin?|A price first rises 10% and then falls 10%. Are you back at the start?|Nee. 1,1 × 0,9 = 0,99, dus je zit 1% lager.|No. 1.1 × 0.9 = 0.99, so you are 1% lower.
m Haal vijf maten uit een tekening op schaal en reken drie bedragen om van met naar zonder btw. Alles klopt op 1% na.|Take five sizes from a scale drawing and convert three amounts from with to without VAT. Everything is right within 1%.`],
'WIS-04': ['oppervlakte-en-inhoud', 'calc bwt', `
doel Je bepaalt oppervlakte en inhoud van samengestelde vormen en trekt openingen af.|You determine area and volume of composite shapes and deduct openings.
u Knip in stukken|Cut into pieces|Bijna elke vorm bestaat uit rechthoeken en driehoeken. Reken elk stuk apart uit en tel op.|Almost every shape consists of rectangles and triangles. Calculate each piece and add them up.
u Driehoek en cirkel|Triangle and circle|Een driehoek is de helft van breedte keer hoogte. Een cirkel is π keer de straal in het kwadraat. De straal is de halve diameter.|A triangle is half of width times height. A circle is π times the radius squared. The radius is half the diameter.
u Bruto en netto|Gross and net|Bruto is de hele gevel, netto is zonder ramen en deuren. Schrijf er altijd bij welke je bedoelt.|Gross is the whole façade, net is without windows and doors. Always state which one you mean.
u Inhoud|Volume|Bij een vorm die overal dezelfde doorsnede heeft, is de inhoud de doorsnede keer de lengte. Dat geldt voor een balk, een sleuf en een buis.|For a shape with the same section everywhere, the volume is the section times the length. That applies to a beam, a trench and a pipe.
v Een topgevel is 8 m breed. Tot de goot is hij 3 m hoog, daarboven zit een driehoek van 4 m hoog. Er zitten ramen in van samen 6 m².|A gable wall is 8 m wide. It is 3 m high to the eaves, with a 4 m high triangle above. It has windows of 6 m² in total.
v Rechthoek: 8 × 3 = 24 m².|Rectangle: 8 × 3 = 24 m².
v Driehoek: ½ × 8 × 4 = 16 m².|Triangle: ½ × 8 × 4 = 16 m².
v Netto metselwerk: 24 + 16 − 6 = 34 m².|Net masonry: 24 + 16 − 6 = 34 m².
o Bereken van een gevel in je straat de bruto en netto oppervlakte. Schat de hoogte met het aantal lagen steen.|For a façade in your street, calculate gross and net area. Estimate the height from the number of brick courses.
q Een fundering is 12 m lang, 0,5 m breed en 0,4 m hoog. Hoeveel beton?|A foundation is 12 m long, 0.5 m wide and 0.4 m high. How much concrete?|12 × 0,5 × 0,4 = 2,4 m³, zonder verlies.|12 × 0.5 × 0.4 = 2.4 m³, without waste.
q Een ronde kolom heeft een diameter van 300 mm. Wat vul je in bij de straal?|A round column has a diameter of 300 mm. What do you enter for the radius?|De helft: 150 mm. De oppervlakte is dan ongeveer 70.700 mm².|Half: 150 mm. The area is then about 70,700 mm².
q Wat gaat er mis als je bruto en netto door elkaar haalt?|What goes wrong if you mix up gross and net?|Je bestelt te veel of te weinig, of vergelijkt twee offertes die niet over hetzelfde gaan.|You order too much or too little, or compare two quotes that do not cover the same thing.
m Bepaal van één woning de netto gevel, het dak en het beton van de fundering. Een ander komt met dezelfde tekening binnen 3% van jouw uitkomst.|For one house, determine the net façade, the roof and the foundation concrete. Someone else with the same drawing comes within 3% of your result.`],
'WIS-05': ['pythagoras', 'bwt werk', `
doel Je berekent een schuine zijde en controleert of een hoek haaks is.|You calculate a sloping side and check whether a corner is square.
u De regel|The rule|In een driehoek met een rechte hoek geldt: de twee korte zijden in het kwadraat zijn samen de lange zijde in het kwadraat. De lange zijde ligt altijd tegenover de rechte hoek.|In a triangle with a right angle: the squares of the two short sides together equal the square of the long side. The long side is always opposite the right angle.
u De lange zijde zoeken|Finding the long side|Tel de kwadraten op en neem de wortel: √(3² + 4²) = 5.|Add the squares and take the root: √(3² + 4²) = 5.
u Een korte zijde zoeken|Finding a short side|Trek de kwadraten van elkaar af en neem de wortel: √(5² − 4²) = 3.|Subtract the squares and take the root: √(5² − 4²) = 3.
u Haaks uitzetten|Setting out square|Zet langs de ene lijn 3 m uit en langs de andere 4 m. Is de schuine afstand precies 5 m, dan is de hoek recht. Een groter veelvoud, zoals 6, 8 en 10 m, is nauwkeuriger.|Mark 3 m along one line and 4 m along the other. If the sloping distance is exactly 5 m, the corner is square. A larger multiple, such as 6, 8 and 10 m, is more accurate.
v Een zadeldak zit op een huis van 8 m breed. De nok ligt 3 m boven de goot. Hoe lang is een dakvlak langs de helling, zonder overstek?|A pitched roof sits on a house 8 m wide. The ridge is 3 m above the eaves. How long is one roof slope, without overhang?
v Horizontaal is het de halve breedte: 8 / 2 = 4 m.|Horizontally it is half the width: 8 / 2 = 4 m.
v Langs de helling: √(4² + 3²) = 5 m.|Along the slope: √(4² + 3²) = 5 m.
v Controle: de schuine zijde is langer dan 4 m, maar korter dan 4 + 3 = 7 m. Dat klopt.|Check: the sloping side is longer than 4 m but shorter than 4 + 3 = 7 m. That is right.
o Controleer met een rolmaat of een hoek in een kamer haaks is. Meet 1,2 m en 1,6 m uit en kijk of de schuine maat 2 m is.|Use a tape measure to check whether a corner in a room is square. Mark 1.2 m and 1.6 m and see whether the sloping size is 2 m.
q Een ruimte is 6 bij 8 m. Hoe lang is de diagonaal?|A room is 6 by 8 m. How long is the diagonal?|√(6² + 8²) = 10 m.|√(6² + 8²) = 10 m.
q Een ladder van 5 m staat met de voet 1,4 m van de muur. Hoe hoog komt hij?|A 5 m ladder stands with its foot 1.4 m from the wall. How high does it reach?|√(5² − 1,4²) = 4,8 m.|√(5² − 1.4²) = 4.8 m.
q Je meet beide diagonalen van een rechthoekige bouwput en ze verschillen 60 mm. Wat betekent dat?|You measure both diagonals of a rectangular excavation and they differ by 60 mm. What does that mean?|De hoeken zijn niet haaks. Bij een echte rechthoek zijn de diagonalen gelijk.|The corners are not square. In a true rectangle the diagonals are equal.
m Zet een rechthoek van minstens 3 bij 4 m uit. De twee diagonalen verschillen hooguit 5 mm.|Set out a rectangle of at least 3 by 4 m. The two diagonals differ by no more than 5 mm.`],
'WIS-06': ['hoeken-en-helling', 'regen details', `
doel Je rekent met graden, procenten en afschot en gebruikt sinus, cosinus en tangens.|You calculate with degrees, percentages and falls and use sine, cosine and tangent.
u Drie manieren om een helling te noemen|Three ways to state a slope|In graden, in procenten of als millimeters per meter. Een helling van 45° is 100%, want je gaat evenveel omhoog als opzij.|In degrees, in percent or as millimetres per metre. A slope of 45° is 100%, because you go up as much as sideways.
u Tangens|Tangent|De tangens is hoogte gedeeld door horizontale lengte. Bij 30° is dat ongeveer 0,577, dus per meter ga je 577 mm omhoog.|The tangent is height divided by horizontal length. At 30° it is about 0.577, so you rise 577 mm per metre.
u Sinus en cosinus|Sine and cosine|De sinus is hoogte gedeeld door schuine lengte. De cosinus is horizontale lengte gedeeld door schuine lengte. Je gebruikt ze als je de schuine lengte kent of zoekt.|The sine is height divided by sloping length. The cosine is horizontal length divided by sloping length. Use them when you know or need the sloping length.
u Van helling naar hoek|From slope to angle|Met de knop tan⁻¹ of atan op je rekenmachine ga je terug van verhouding naar hoek. Zet de rekenmachine op graden.|The tan⁻¹ or atan key on your calculator takes you back from ratio to angle. Set the calculator to degrees.
u Afschot|Fall|Afschot is een kleine helling om water weg te laten lopen. Bij 10 mm per meter zakt een leiding van 6 m in totaal 60 mm.|A fall is a small slope that lets water run off. At 10 mm per metre, a 6 m pipe drops 60 mm in total.
v Een dak heeft een helling van 40° en een horizontale lengte van 4 m. Gebruik tan 40° ≈ 0,839 en cos 40° ≈ 0,766.|A roof has a slope of 40° and a horizontal length of 4 m. Use tan 40° ≈ 0.839 and cos 40° ≈ 0.766.
v Hoogte van de nok boven de goot: 4 × 0,839 = 3,36 m.|Height of the ridge above the eaves: 4 × 0.839 = 3.36 m.
v Lengte langs de helling: 4 / 0,766 = 5,22 m.|Length along the slope: 4 / 0.766 = 5.22 m.
v Controle met Pythagoras: √(4² + 3,36²) = 5,22 m.|Check with Pythagoras: √(4² + 3.36²) = 5.22 m.
o Meet van een helling bij jou in de buurt de hoogte en de horizontale lengte. Geef de helling in graden, procenten en millimeters per meter.|Measure the height and horizontal length of a slope near you. Give the slope in degrees, percent and millimetres per metre.
q Een hellingbaan stijgt 0,25 m over 5 m. Hoeveel procent is dat?|A ramp rises 0.25 m over 5 m. What percentage is that?|0,25 / 5 = 0,05, dus 5%.|0.25 / 5 = 0.05, so 5%.
q Een riool van 14 m krijgt een afschot van 5 mm per meter. Hoeveel zakt het?|A 14 m drain gets a fall of 5 mm per metre. How much does it drop?|14 × 5 = 70 mm.|14 × 5 = 70 mm.
q Je rekenmachine geeft voor tan 45 geen 1. Wat is er aan de hand?|Your calculator does not give 1 for tan 45. What is wrong?|Hij staat niet op graden, maar bijvoorbeeld op radialen.|It is not set to degrees, but to radians for example.
m Bepaal van één dak de hoek, de nokhoogte en de lengte langs de helling. Controleer met Pythagoras; het verschil is hooguit 1%.|For one roof, determine the angle, the ridge height and the length along the slope. Check with Pythagoras; the difference is at most 1%.`],
'WIS-07': ['formules', 'rap vert', `
doel Je vult een formule goed in en schrijft hem om naar de onbekende.|You fill in a formula correctly and rearrange it for the unknown.
u Een formule is een recept|A formula is a recipe|Elke letter staat voor een getal met een eenheid. Schrijf eerst op wat elke letter is, vul dan pas in.|Every letter stands for a number with a unit. First write down what each letter is, then fill it in.
u Links en rechts gelijk houden|Keep left and right equal|Wat je links van het isgelijkteken doet, doe je ook rechts. Zo haal je de onbekende stap voor stap vrij.|What you do on the left of the equals sign, you also do on the right. That way you free the unknown step by step.
u Omschrijven|Rearranging|Uit F = p × A volgt p = F / A en A = F / p. Een deling maak je ongedaan met keer, en andersom.|From F = p × A it follows that p = F / A and A = F / p. You undo a division with a multiplication, and vice versa.
u Controleer met de eenheid|Check with the unit|Komt er bij een lengte vierkante meters uit, dan heb je verkeerd omgeschreven.|If a length comes out in square metres, you rearranged incorrectly.
v Een poer draagt 180 kN. De grond kan in dit voorbeeld 120 kN/m² aan. Hoe groot moet een vierkante poer zijn?|A pad footing carries 180 kN. In this example the soil can take 120 kN/m². How large must a square footing be?
v Formule: druk is kracht gedeeld door oppervlakte. Omgeschreven: oppervlakte is kracht gedeeld door druk.|Formula: pressure is force divided by area. Rearranged: area is force divided by pressure.
v Invullen: 180 / 120 = 1,5 m².|Fill in: 180 / 120 = 1.5 m².
v Zijde van het vierkant: √1,5 = 1,22 m. Maak hem bijvoorbeeld 1,3 m.|Side of the square: √1.5 = 1.22 m. Make it 1.3 m, for example.
v Controle: 180 / (1,3 × 1,3) = 106,5 kN/m². Dat is minder dan 120.|Check: 180 / (1.3 × 1.3) = 106.5 kN/m². That is less than 120.
o Schrijf de formule voor de inhoud van een betonvloer op. Schrijf hem om, zodat je de dikte vindt bij een gegeven inhoud en oppervlakte. Controleer met eigen getallen.|Write the formula for the volume of a concrete floor. Rearrange it so that you find the thickness for a given volume and area. Check with your own numbers.
q Los op: 3x + 6 = 21.|Solve: 3x + 6 = 21.|Haal links en rechts 6 weg: 3x is 15. Deel door 3: x is 5.|Take 6 from both sides: 3x is 15. Divide by 3: x is 5.
q Uit R = d / λ zoek je de dikte d. Hoe schrijf je dat?|From R = d / λ you need the thickness d. How do you write that?|Keer λ aan beide kanten: d = R × λ.|Multiply both sides by λ: d = R × λ.
q Isolatie heeft λ = 0,035 en je wilt R = 4. Hoe dik?|Insulation has λ = 0.035 and you want R = 4. How thick?|4 × 0,035 = 0,14 m, dus 140 mm.|4 × 0.035 = 0.14 m, so 140 mm.
m Schrijf vijf formules uit je eigen vak om naar een andere letter en controleer elke met getallen. Alle vijf kloppen.|Rearrange five formulas from your own field for another letter and check each with numbers. All five are right.`],
'WIS-08': ['machten-en-wortels', 'vert verv', `
doel Je voorspelt wat er gebeurt als een maat twee keer zo groot wordt.|You predict what happens when a size doubles.
u Kwadraat en derde macht|Square and cube|Oppervlakte groeit met het kwadraat, inhoud met de derde macht. Twee keer zo groot in elke richting geeft 2² = 4 keer de oppervlakte en 2³ = 8 keer de inhoud.|Area grows with the square, volume with the cube. Twice as large in every direction gives 2² = 4 times the area and 2³ = 8 times the volume.
u De wortel is de weg terug|The root is the way back|Welk getal keer zichzelf geeft 49? Dat is √49 = 7.|Which number times itself gives 49? That is √49 = 7.
u Tienmachten|Powers of ten|Grote getallen schrijf je korter met een tienmacht: 19.400.000 is 19,4 × 10⁶. Je leest dan in één keer hoe groot het is.|You write large numbers shorter with a power of ten: 19,400,000 is 19.4 × 10⁶. You then see at a glance how large it is.
u Waarom hoog beter is dan breed|Why deep is better than wide|De stijfheid van een rechthoekige balk hangt af van breedte keer hoogte tot de derde macht, gedeeld door 12. Dubbel zo breed is 2 keer zo stijf, dubbel zo hoog 8 keer.|The stiffness of a rectangular beam depends on width times depth cubed, divided by 12. Twice as wide is 2 times as stiff, twice as deep 8 times.
u Rente op rente|Compound interest|Ook geld groeit met een macht. Tien jaar 3% erbij is niet 30%, maar 1,03 tot de tiende macht: ongeveer 34%.|Money also grows with a power. Ten years of adding 3% is not 30%, but 1.03 to the tenth power: about 34%.
v Een balk is 100 mm breed en 200 mm hoog. Je mag er evenveel hout bij doen: in de breedte of in de hoogte.|A beam is 100 mm wide and 200 mm deep. You may add the same amount of timber: in the width or in the depth.
v Nu: 100 × 200³ / 12 = 66.666.667 mm⁴.|Now: 100 × 200³ / 12 = 66,666,667 mm⁴.
v Dubbel zo breed: 200 × 200³ / 12 = 133.333.333 mm⁴, 2 keer zo stijf.|Twice as wide: 200 × 200³ / 12 = 133,333,333 mm⁴, 2 times as stiff.
v Dubbel zo hoog: 100 × 400³ / 12 = 533.333.333 mm⁴, 8 keer zo stijf.|Twice as deep: 100 × 400³ / 12 = 533,333,333 mm⁴, 8 times as stiff.
o Leg een liniaal plat over de rand van een tafel en duw op het uiteinde. Zet hem daarna op zijn kant. Bereken hoeveel keer zo stijf hij dan is.|Lay a ruler flat over the edge of a table and push on the end. Then turn it on its edge. Calculate how many times stiffer it is.
q Een balk wordt 3 keer zo hoog. Hoeveel keer zo stijf wordt hij?|A beam becomes 3 times as deep. How many times as stiff does it become?|3³ = 27 keer.|3³ = 27 times.
q Een vierkante kolom moet 90.000 mm² groot zijn. Wat is de zijde?|A square column must have an area of 90,000 mm². What is the side?|√90.000 = 300 mm.|√90,000 = 300 mm.
q De diameter van een buis verdubbelt. Hoeveel keer zo groot is de doorsnede?|The diameter of a pipe doubles. How many times as large is the section?|4 keer, want de straal telt in het kwadraat.|4 times, because the radius counts squared.
m Voorspel bij vijf vragen van het soort “wat als deze maat verdubbelt” de uitkomst zonder te rekenen. Reken daarna na; alle vijf zijn goed.|For five questions of the kind “what if this size doubles”, predict the result without calculating. Then check; all five are right.`],
'WIS-09': ['grafieken', 'calc warmte', `
doel Je leest een grafiek af, bepaalt de helling en vindt een snijpunt.|You read a graph, determine the slope and find an intersection.
u Lees eerst de assen|Read the axes first|Wat staat er horizontaal, wat verticaal en in welke eenheid? Kijk of de as bij nul begint. Zo niet, dan lijkt een verschil groter dan het is.|What is horizontal, what is vertical and in which unit? See whether the axis starts at zero. If not, a difference looks larger than it is.
u Een rechte lijn|A straight line|Een rechte lijn heeft een beginwaarde en een helling. De helling is hoeveel je omhoog gaat per stap opzij.|A straight line has a starting value and a slope. The slope is how much you go up per step sideways.
u Een kromme lijn|A curved line|Bij een kromme verandert de helling steeds. Een parabool, zoals de momentenlijn van een ligger met een gelijkmatige last, is boven even vlak. Daar zit de grootste waarde.|On a curve the slope keeps changing. A parabola, such as the moment diagram of a beam with a uniform load, is briefly flat at the top. That is where the largest value is.
u Snijpunt|Intersection|Waar twee lijnen elkaar snijden, zijn de uitkomsten gelijk. Zo vind je het omslagpunt tussen twee keuzes.|Where two lines cross, the results are equal. That is how you find the break-even point between two options.
v Een aannemer kan een machine huren voor € 60 per dag of kopen voor € 900, met daarna € 10 per dag aan kosten. Vanaf wanneer is kopen voordeliger?|A contractor can rent a machine for € 60 per day or buy it for € 900, with costs of € 10 per day after that. From when is buying cheaper?
v Per gebruiksdag is huren 60 − 10 = 50 euro duurder dan de eigen machine.|Per day of use, renting is 60 − 10 = 50 euros more than your own machine.
v Het verschil van 900 euro is dan ingelopen na 900 / 50 = 18 dagen.|The difference of 900 euros is recovered after 900 / 50 = 18 days.
v Controle: huren kost 18 × 60 = 1.080 euro en kopen 900 + 18 × 10 = 1.080 euro.|Check: renting costs 18 × 60 = 1,080 euros and buying 900 + 18 × 10 = 1,080 euros.
o Teken de twee lijnen uit het voorbeeld op ruitjespapier. Lees het snijpunt af en vergelijk met de berekening.|Draw the two lines from the example on squared paper. Read the intersection and compare with the calculation.
q Een lijn gaat door (0, 4) en (5, 14). Wat is de helling?|A line passes through (0, 4) and (5, 14). What is the slope?|(14 − 4) / 5 = 2.|(14 − 4) / 5 = 2.
q Welke waarde heeft die lijn bij 8?|What value does that line have at 8?|4 + 2 × 8 = 20.|4 + 2 × 8 = 20.
q Een staafdiagram begint bij 95 in plaats van 0. Waar let je op?|A bar chart starts at 95 instead of 0. What do you watch for?|Een verschil lijkt dan veel groter dan het is. Lees de getallen, niet de lengte van de staven.|A difference then looks much larger than it is. Read the numbers, not the length of the bars.
m Maak van een keuze in je eigen werk een grafiek met twee lijnen. Het afgelezen snijpunt ligt binnen 5% van de berekening.|Turn a choice in your own work into a graph with two lines. The intersection you read is within 5% of the calculation.`],
'WIS-10': ['vectoren', 'stab vert', `
doel Je telt krachten met een richting op en ontbindt een schuine kracht.|You add forces that have a direction and resolve a sloping force.
u Een vector heeft een richting|A vector has a direction|Een kracht is een pijl: de lengte zegt hoe groot, de punt zegt waarheen. Twee krachten van 10 kN zijn samen alleen 20 kN als ze dezelfde kant op gaan.|A force is an arrow: the length says how large, the tip says where to. Two forces of 10 kN only add up to 20 kN if they go the same way.
u Optellen|Adding|Leg de pijlen kop aan staart. De pijl van begin naar eind is de som. Staan twee krachten haaks op elkaar, dan gebruik je Pythagoras.|Place the arrows tip to tail. The arrow from start to end is the sum. If two forces are at right angles, use Pythagoras.
u Ontbinden|Resolving|Een schuine kracht verdeel je in een horizontaal en een verticaal deel. Met de hoek ten opzichte van de horizontaal is horizontaal de kracht keer cosinus en verticaal de kracht keer sinus.|You split a sloping force into a horizontal and a vertical part. With the angle to the horizontal, horizontal is the force times cosine and vertical the force times sine.
u Evenwicht|Equilibrium|Een punt staat stil als alle horizontale delen samen nul zijn en alle verticale delen ook. Met die twee regels vind je twee onbekende krachten.|A point stands still when all horizontal parts add up to zero and all vertical parts too. With those two rules you find two unknown forces.
v Een last van 20 kN hangt aan twee gelijke kabels. Elke kabel maakt een hoek van 30° met de horizontaal (sin 30° is 0,5 en cos 30° ongeveer 0,866).|A load of 20 kN hangs from two equal cables. Each cable makes an angle of 30° with the horizontal (sin 30° is 0.5 and cos 30° about 0.866).
v Verticaal draagt elke kabel de helft: 20 / 2 = 10 kN.|Vertically each cable carries half: 20 / 2 = 10 kN.
v Dat is de kabelkracht keer 0,5, dus de kabelkracht is 10 / 0,5 = 20 kN.|That is the cable force times 0.5, so the cable force is 10 / 0.5 = 20 kN.
v Horizontaal trekt elke kabel met 20 × 0,866 = 17,3 kN. Links en rechts heffen elkaar op.|Horizontally each cable pulls with 20 × 0.866 = 17.3 kN. Left and right cancel out.
o Hang een tas aan een touw tussen twee stoelen. Trek het touw steeds strakker en let op hoeveel kracht dat kost. Leg uit waarom een recht touw niet kan.|Hang a bag from a rope between two chairs. Pull the rope tighter and tighter and notice how much force it takes. Explain why a straight rope is impossible.
q Er werkt 6 kN naar rechts en 8 kN naar beneden. Hoe groot is de som?|There is 6 kN to the right and 8 kN down. How large is the sum?|√(6² + 8²) = 10 kN, schuin naar rechtsonder.|√(6² + 8²) = 10 kN, sloping down to the right.
q Waarom trekt een kabel harder als hij platter hangt?|Why does a cable pull harder when it hangs flatter?|Het verticale deel wordt kleiner, terwijl de last gelijk blijft. De hele kracht moet dus groter worden.|The vertical part becomes smaller while the load stays the same. So the whole force must become larger.
q Een schoor onder 45° krijgt 14,1 kN druk. Hoeveel is dat horizontaal, met cos 45° ≈ 0,707?|A brace at 45° gets 14.1 kN of compression. How much is that horizontally, with cos 45° ≈ 0.707?|14,1 × 0,707 = 10 kN.|14.1 × 0.707 = 10 kN.
m Ontbind drie schuine krachten met een tekening op schaal en met een berekening. Het verschil is hooguit 5%.|Resolve three sloping forces with a scale drawing and with a calculation. The difference is at most 5%.`],
'WIS-11': ['differentieren-en-integreren', 'vert verv', `
doel Je vindt een grootste waarde met de helling en een totaal met de oppervlakte onder een lijn.|You find a largest value from the slope and a total from the area under a line.
u Differentiëren is de helling zoeken|Differentiating is finding the slope|De afgeleide zegt hoe snel iets verandert. Bij de top van een kromme is de helling nul. Daar zit de grootste of kleinste waarde.|The derivative says how fast something changes. At the top of a curve the slope is zero. That is where the largest or smallest value is.
u De basisregel|The basic rule|De afgeleide van x² is 2x en die van x³ is 3x². De macht gaat ervoor staan en wordt daarna één lager. Een los getal verdwijnt, want dat verandert niet.|The derivative of x² is 2x and that of x³ is 3x². The power moves to the front and then drops by one. A single number disappears, because it does not change.
u Integreren is optellen|Integrating is adding up|Met een integraal tel je oneindig veel smalle strookjes op. Je krijgt de oppervlakte onder een lijn. Het is het omgekeerde van differentiëren.|With an integral you add up infinitely many narrow strips. You get the area under a line. It is the reverse of differentiating.
u Van belasting naar moment|From load to moment|De belasting optellen geeft de dwarskracht. De dwarskracht optellen geeft het moment. Terug is de helling van de momentenlijn de dwarskracht. Daarom is het moment het grootst waar de dwarskracht nul is.|Adding up the load gives the shear. Adding up the shear gives the moment. The other way round, the slope of the moment diagram is the shear. That is why the moment is largest where the shear is zero.
v Een ligger van 6 m op twee steunpunten draagt 4 kN/m. Waar komt het grootste moment vandaan?|A 6 m beam on two supports carries 4 kN/m. Where does the largest moment come from?
v Reactie: ½ × 4 × 6 = 12 kN. De dwarskracht begint dus bij 12 kN en zakt elke meter met 4 kN.|Reaction: ½ × 4 × 6 = 12 kN. So the shear starts at 12 kN and drops 4 kN every metre.
v De dwarskracht is nul na 12 / 4 = 3 m, precies in het midden.|The shear is zero after 12 / 4 = 3 m, exactly in the middle.
v Het moment is de oppervlakte onder de dwarskrachtenlijn tot dat punt, een driehoek: ½ × 3 × 12 = 18 kNm.|The moment is the area under the shear diagram up to that point, a triangle: ½ × 3 × 12 = 18 kNm.
v Controle met de bekende formule: ⅛ × 4 × 6² = 18 kNm.|Check with the known formula: ⅛ × 4 × 6² = 18 kNm.
o Je hebt 20 m hekwerk voor een rechthoekig terrein. Zet de oppervlakte uit tegen de breedte in een grafiek. Zoek de top en controleer hem met de afgeleide.|You have 20 m of fencing for a rectangular site. Plot the area against the width in a graph. Find the top and check it with the derivative.
q Wat is de helling van x² bij x = 3?|What is the slope of x² at x = 3?|De afgeleide is 2x, dus 2 × 3 = 6.|The derivative is 2x, so 2 × 3 = 6.
q De dwarskracht is over 2 m overal 5 kN. Hoeveel neemt het moment toe?|The shear is 5 kN everywhere over 2 m. How much does the moment increase?|De oppervlakte is een rechthoek: 2 × 5 = 10 kNm.|The area is a rectangle: 2 × 5 = 10 kNm.
q Een kromme heeft ergens helling nul. Is dat altijd de grootste waarde?|A curve has zero slope somewhere. Is that always the largest value?|Nee, het kan ook de kleinste zijn. Kijk ook naar de uiteinden en de vorm.|No, it can also be the smallest. Also look at the ends and the shape.
m Leid voor een ligger met een gelijkmatige last het grootste moment af uit de dwarskrachtenlijn, zonder de formule op te zoeken. Je kunt elke stap uitleggen.|For a beam with a uniform load, derive the largest moment from the shear diagram without looking up the formula. You can explain every step.`],
'WIS-12': ['schatten-en-spreiding', 'controle fouten', `
doel Je schat vooraf de uitkomst en beoordeelt of een verschil in metingen normaal is.|You estimate the result beforehand and judge whether a difference in measurements is normal.
u Eerst de orde van grootte|Order of magnitude first|Rond alles grof af en reken uit je hoofd. Komt de computer op tien keer zoveel, dan zoek je de fout voordat je verdergaat.|Round everything roughly and calculate in your head. If the computer gives ten times as much, find the error before you continue.
u Gemiddelde|Average|Tel alle metingen op en deel door het aantal. Eén rare meting trekt het gemiddelde scheef, dus kijk ook naar de losse waarden.|Add all measurements and divide by the number. One odd measurement skews the average, so look at the individual values too.
u Spreiding|Spread|De eenvoudigste maat is grootste min kleinste. De standaardafwijking zegt hoe ver metingen gemiddeld ongeveer van het midden liggen.|The simplest measure is largest minus smallest. The standard deviation says roughly how far measurements typically lie from the middle.
u Afwijking in procenten|Deviation in percent|Deel het verschil door de waarde waarmee je vergelijkt. Schrijf erbij welke dat is.|Divide the difference by the value you compare with. State which one that is.
u Schijnnauwkeurigheid|False precision|Een schatting van de belasting met drie cijfers achter de komma is niet beter dan een ronde waarde. Geef niet meer cijfers dan je weet.|A load estimate with three decimals is no better than a round value. Do not give more digits than you know.
v Je meet een sparing van 900 mm op vier plekken: 898, 902, 901 en 911 mm.|You measure a 900 mm opening in four places: 898, 902, 901 and 911 mm.
v Gemiddelde: (898 + 902 + 901 + 911) / 4 = 903 mm.|Average: (898 + 902 + 901 + 911) / 4 = 903 mm.
v Spreiding: 911 − 898 = 13 mm.|Spread: 911 − 898 = 13 mm.
v Het gemiddelde lijkt goed, maar 911 valt op. Meet die plek opnieuw. Is hij echt zo breed, dan past de aansluiting daar misschien niet.|The average looks fine, but 911 stands out. Measure that place again. If it really is that wide, the junction may not fit there.
o Schat van vijf dingen om je heen de lengte. Meet ze daarna en bereken per schatting de afwijking in procenten.|Estimate the length of five things around you. Then measure them and calculate the deviation of each estimate in percent.
q Je schat 25 kNm en de computer geeft 26,3 kNm. Hoeveel wijkt je schatting af van de computer?|You estimate 25 kNm and the computer gives 26.3 kNm. How far is your estimate from the computer?|(26,3 − 25) / 26,3 = 0,05, dus ongeveer 5%. De orde van grootte klopt.|(26.3 − 25) / 26.3 = 0.05, so about 5%. The order of magnitude is right.
q Twee reeksen hebben hetzelfde gemiddelde. Zijn ze even goed?|Two series have the same average. Are they equally good?|Niet per se. De reeks met de kleinste spreiding is betrouwbaarder.|Not necessarily. The series with the smallest spread is more reliable.
q Klopt een uitkomst als hij overeenkomt met je schatting?|Is a result correct if it matches your estimate?|Dat bewijst alleen dat de orde van grootte klopt. Een kleinere fout kan er nog in zitten.|That only proves that the order of magnitude is right. A smaller error may still be there.
m Schat bij tien berekeningen vooraf de uitkomst. Minstens acht schattingen liggen binnen 25% van de echte waarde.|For ten calculations, estimate the result beforehand. At least eight estimates are within 25% of the real value.`],
});
module.exports = { cursussen, onderwerpen, functies, stappen, nodig };
