/**
 * Examens wiskunde (WIS). Vier stappen van drie onderwerpen, per onderwerp drie vragen.
 * Elke vraag maakt bij elke poging nieuwe getallen en rekent zelf het goede antwoord uit.
 * v(r) geeft [vraag nl, vraag en, antwoord, eenheid, marge, uitleg nl, uitleg en].
 * f() schrijft een getal in de taal van de pagina; {..} in een tekst wordt een getal.
 * De uitslag blijft in deze browser (localStorage 'academy-wiskunde').
 * Getest met: node --test scripts/check-wiskunde-examen.test.js
 */
(function (root) {
  'use strict';
  var PASS = 7;
  var rad = Math.PI / 180;
  var round = function (n, d) { var k = Math.pow(10, d || 0); return Math.round((n + 1e-9) * k) / k; };
  var pick = function (r, a) { return a[Math.floor(r() * a.length)]; };
  // geheel getal van a tot en met b, in stappen van s
  var num = function (r, a, b, s) { s = s || 1; return round(a + s * Math.floor(r() * (Math.round((b - a) / s) + 1)), 4); };

  var VRAGEN = {
    'WIS-01': [
      function (r) { var a = num(r, 5, 30), b = num(r, 3, 9), c = num(r, 3, 9); return ['Hoeveel is {' + a + '} + {' + b + '} × {' + c + '}?', 'What is {' + a + '} + {' + b + '} × {' + c + '}?', a + b * c, '', 0, 'Eerst keer: {' + b * c + '}. Dan plus {' + a + '}.', 'Multiply first: {' + b * c + '}. Then add {' + a + '}.']; },
      function (r) { var b = pick(r, [[2, 3], [3, 4], [2, 5], [3, 8], [5, 8]]), l = 120 * num(r, 10, 40); return ['Hoeveel is {' + b[0] + '}/{' + b[1] + '} deel van {' + l + '} mm?', 'What is {' + b[0] + '}/{' + b[1] + '} of {' + l + '} mm?', l / b[1] * b[0], 'mm', 0, 'Deel door {' + b[1] + '} en doe keer {' + b[0] + '}.', 'Divide by {' + b[1] + '} and multiply by {' + b[0] + '}.']; },
      function (r) { var n = num(r, 4, 12), l = round(n * 1.2 + pick(r, [0.2, 0.3, 0.5, 0.7, 0.9]), 1); return ['Een wand is {' + l + '} m lang. Platen zijn {1.2} m breed. Hoeveel hele platen moet je kopen?', 'A wall is {' + l + '} m long. Boards are {1.2} m wide. How many whole boards must you buy?', n + 1, '', 0, '{' + l + '} / {1.2} is ongeveer {' + round(l / 1.2, 2) + '}. Rond naar boven af.', '{' + l + '} / {1.2} is about {' + round(l / 1.2, 2) + '}. Round up.']; }
    ],
    'WIS-02': [
      function (r) { var a = num(r, 2, 95); return ['Hoeveel mm² is {' + a + '} cm²?', 'How many mm² is {' + a + '} cm²?', a * 100, 'mm²', 0, 'Een cm² is {10} bij {10} mm, dus keer {100}.', 'One cm² is {10} by {10} mm, so times {100}.']; },
      function (r) { var a = num(r, 0.2, 4.8, 0.2); return ['Hoeveel liter is {' + a + '} m³?', 'How many litres is {' + a + '} m³?', round(a * 1000), 'l', 0, 'Een m³ is {1000} liter.', 'One m³ is {1000} litres.']; },
      function (r) { var m = num(r, 150, 3000, 50); return ['Een pallet weegt {' + m + '} kg. Hoeveel kN is dat? Reken met {10} N per kg.', 'A pallet weighs {' + m + '} kg. How many kN is that? Use {10} N per kg.', m / 100, 'kN', 0.01, '{' + m + '} × {10} is {' + m * 10 + '} N. Deel door {1000}.', '{' + m + '} × {10} is {' + m * 10 + '} N. Divide by {1000}.']; }
    ],
    'WIS-03': [
      function (r) { var s = pick(r, [20, 50, 100, 200]), p = num(r, 24, 160); return ['Op een tekening met schaal 1:' + s + ' meet je {' + p + '} mm. Hoeveel meter is dat in het echt?', 'On a drawing at scale 1:' + s + ' you measure {' + p + '} mm. How many metres is that in reality?', p * s / 1000, 'm', 0.01, '{' + p + '} × {' + s + '} is {' + p * s + '} mm. Deel door {1000}.', '{' + p + '} × {' + s + '} is {' + p * s + '} mm. Divide by {1000}.']; },
      function (r) { var a = num(r, 40, 400, 20), p = pick(r, [5, 10, 15]); return ['Je hebt netto {' + a + '} m² tegels nodig. Bestel {' + p + '}% extra. Hoeveel m² bestel je?', 'You need {' + a + '} m² of tiles net. Order {' + p + '}% extra. How many m² do you order?', round(a * (1 + p / 100), 2), 'm²', 0.1, '{' + a + '} × {' + (1 + p / 100) + '}.', '{' + a + '} × {' + (1 + p / 100) + '}.']; },
      function (r) { var a = num(r, 200, 5000, 100); return ['Een factuur is € {' + round(a * 1.21, 2) + '} inclusief {21}% btw. Wat is het bedrag zonder btw?', 'An invoice is € {' + round(a * 1.21, 2) + '} including {21}% VAT. What is the amount without VAT?', a, 'euro', 1, 'Deel door {1.21}.', 'Divide by {1.21}.']; }
    ],
    'WIS-04': [
      function (r) { var b = num(r, 6, 14), h = num(r, 3, 7), w = num(r, 4, 12); return ['Een gevel is {' + b + '} m breed en {' + h + '} m hoog. De ramen zijn samen {' + w + '} m². Wat is de netto oppervlakte?', 'A façade is {' + b + '} m wide and {' + h + '} m high. The windows are {' + w + '} m² in total. What is the net area?', b * h - w, 'm²', 0, '{' + b + '} × {' + h + '} − {' + w + '}.', '{' + b + '} × {' + h + '} − {' + w + '}.']; },
      function (r) { var l = num(r, 4, 12), b = num(r, 3, 8), d = num(r, 160, 300, 20); return ['Een betonvloer is {' + l + '} bij {' + b + '} m en {' + d + '} mm dik. Hoeveel m³ beton is dat? Rond af op {1} cijfer achter de komma.', 'A concrete floor is {' + l + '} by {' + b + '} m and {' + d + '} mm thick. How many m³ of concrete is that? Round to {1} decimal.', round(l * b * d / 1000, 2), 'm³', 0.1, '{' + l + '} × {' + b + '} × {' + d / 1000 + '}.', '{' + l + '} × {' + b + '} × {' + d / 1000 + '}.']; },
      function (r) { var b = 2 * num(r, 3, 7), h = num(r, 2, 5), t = num(r, 2, 5); return ['Een topgevel is {' + b + '} m breed: een rechthoek van {' + h + '} m hoog met daarop een driehoek van {' + t + '} m hoog. Wat is de oppervlakte?', 'A gable wall is {' + b + '} m wide: a rectangle {' + h + '} m high with a triangle {' + t + '} m high on top. What is the area?', b * h + b * t / 2, 'm²', 0, 'Rechthoek {' + b * h + '} m² plus driehoek {' + b * t / 2 + '} m².', 'Rectangle {' + b * h + '} m² plus triangle {' + b * t / 2 + '} m².']; }
    ],
    'WIS-05': [
      function (r) { var a = num(r, 3, 11), b = num(r, 3, 11); return ['Een ruimte is {' + a + '} bij {' + b + '} m. Hoe lang is de diagonaal? Rond af op {2} cijfers achter de komma.', 'A room is {' + a + '} by {' + b + '} m. How long is the diagonal? Round to {2} decimals.', round(Math.hypot(a, b), 2), 'm', 0.02, 'De wortel uit {' + a * a + '} + {' + b * b + '}.', 'The root of {' + a * a + '} + {' + b * b + '}.']; },
      function (r) { var l = num(r, 4, 8), v = num(r, 1, 2, 0.2); return ['Een ladder van {' + l + '} m staat met de voet {' + v + '} m van de muur. Hoe hoog komt hij? Rond af op {2} cijfers achter de komma.', 'A {' + l + '} m ladder stands with its foot {' + v + '} m from the wall. How high does it reach? Round to {2} decimals.', round(Math.sqrt(l * l - v * v), 2), 'm', 0.02, 'De wortel uit {' + l * l + '} − {' + round(v * v, 2) + '}.', 'The root of {' + l * l + '} − {' + round(v * v, 2) + '}.']; },
      function (r) { var k = num(r, 2, 6); return ['Je zet een rechte hoek uit met zijden van {' + 3 * k + '} en {' + 4 * k + '} m. Hoe lang moet de schuine maat zijn?', 'You set out a right angle with sides of {' + 3 * k + '} and {' + 4 * k + '} m. How long must the sloping size be?', 5 * k, 'm', 0.01, 'Dit is {' + k + '} keer de driehoek {3}, {4}, {5}.', 'This is {' + k + '} times the triangle {3}, {4}, {5}.']; }
    ],
    'WIS-06': [
      function (r) { var l = num(r, 4, 24), a = pick(r, [5, 10, 15, 20]); return ['Een leiding van {' + l + '} m krijgt een afschot van {' + a + '} mm per meter. Hoeveel mm zakt hij in totaal?', 'A {' + l + '} m pipe gets a fall of {' + a + '} mm per metre. How many mm does it drop in total?', l * a, 'mm', 0, '{' + l + '} × {' + a + '}.', '{' + l + '} × {' + a + '}.']; },
      function (r) { var b = num(r, 3, 6), h = pick(r, [30, 35, 40, 45, 50]); return ['Een dakvlak heeft een helling van {' + h + '}° en een horizontale lengte van {' + b + '} m. Hoeveel meter ligt de nok boven de goot? Rond af op {2} cijfers achter de komma.', 'A roof slope has an angle of {' + h + '}° and a horizontal length of {' + b + '} m. How many metres is the ridge above the eaves? Round to {2} decimals.', round(b * Math.tan(h * rad), 2), 'm', 0.02, '{' + b + '} × tan {' + h + '}°.', '{' + b + '} × tan {' + h + '}°.']; },
      function (r) { var l = num(r, 4, 12), p = num(r, 3, 12), h = round(l * p / 100, 2); return ['Een hellingbaan stijgt {' + h + '} m over een horizontale lengte van {' + l + '} m. Hoeveel procent is de helling?', 'A ramp rises {' + h + '} m over a horizontal length of {' + l + '} m. What is the slope in percent?', p, '%', 0.1, '{' + h + '} / {' + l + '} × {100}.', '{' + h + '} / {' + l + '} × {100}.']; }
    ],
    'WIS-07': [
      function (r) { var a = num(r, 2, 9), x = num(r, 2, 12), b = num(r, 3, 20); return ['Los op: {' + a + '}x + {' + b + '} = {' + (a * x + b) + '}. Wat is x?', 'Solve: {' + a + '}x + {' + b + '} = {' + (a * x + b) + '}. What is x?', x, '', 0, 'Haal {' + b + '} weg en deel door {' + a + '}.', 'Take away {' + b + '} and divide by {' + a + '}.']; },
      function (r) { var p = pick(r, [100, 120, 150, 200]), a = num(r, 1, 3, 0.5); return ['Druk is kracht gedeeld door oppervlakte. Een poer draagt {' + p * a + '} kN en de druk mag {' + p + '} kN/m² zijn. Hoeveel m² is minstens nodig?', 'Pressure is force divided by area. A footing carries {' + p * a + '} kN and the pressure may be {' + p + '} kN/m². How many m² is needed at least?', a, 'm²', 0.01, '{' + p * a + '} / {' + p + '}.', '{' + p * a + '} / {' + p + '}.']; },
      function (r) { var l = pick(r, [0.03, 0.035, 0.04]), R = num(r, 3, 7); return ['R = d / λ. Isolatie heeft λ = {' + l + '} W/(m·K) en je wilt R = {' + R + '} m²·K/W. Hoeveel mm dik moet de isolatie zijn?', 'R = d / λ. Insulation has λ = {' + l + '} W/(m·K) and you want R = {' + R + '} m²·K/W. How many mm thick must the insulation be?', round(R * l * 1000), 'mm', 0.5, 'd = R × λ, dus {' + R + '} × {' + l + '} m. Reken om naar mm.', 'd = R × λ, so {' + R + '} × {' + l + '} m. Convert to mm.']; }
    ],
    'WIS-08': [
      function (r) { var k = num(r, 2, 5); return ['Een rechthoekige balk wordt {' + k + '} keer zo hoog, de breedte blijft gelijk. Hoeveel keer zo stijf wordt hij?', 'A rectangular beam becomes {' + k + '} times as deep, the width stays the same. How many times as stiff does it become?', k * k * k, '', 0, 'De hoogte telt tot de derde macht: {' + k + '} × {' + k + '} × {' + k + '}.', 'The depth counts cubed: {' + k + '} × {' + k + '} × {' + k + '}.']; },
      function (r) { var z = num(r, 200, 600, 50); return ['Een vierkante kolom heeft een doorsnede van {' + z * z + '} mm². Hoe lang is een zijde?', 'A square column has a section of {' + z * z + '} mm². How long is one side?', z, 'mm', 0, 'De wortel uit {' + z * z + '}.', 'The root of {' + z * z + '}.']; },
      function (r) { var b = num(r, 60, 120, 10), h = num(r, 150, 300, 30); return ['Bereken b × h² / {6} voor een balk met b = {' + b + '} mm en h = {' + h + '} mm. Geef het antwoord in mm³.', 'Calculate b × h² / {6} for a beam with b = {' + b + '} mm and h = {' + h + '} mm. Give the answer in mm³.', b * h * h / 6, 'mm³', 1, 'Eerst het kwadraat: {' + h * h + '}. Dan keer {' + b + '} en gedeeld door {6}.', 'Square first: {' + h * h + '}. Then times {' + b + '} and divided by {6}.']; }
    ],
    'WIS-09': [
      function (r) { var a = num(r, 2, 9), b = num(r, 0, 12), x = num(r, 2, 8); return ['Een rechte lijn gaat door (0, {' + b + '}) en ({' + x + '}, {' + (b + a * x) + '}). Wat is de helling?', 'A straight line passes through (0, {' + b + '}) and ({' + x + '}, {' + (b + a * x) + '}). What is the slope?', a, '', 0, '({' + (b + a * x) + '} − {' + b + '}) / {' + x + '}.', '({' + (b + a * x) + '} − {' + b + '}) / {' + x + '}.']; },
      function (r) { var s = num(r, 50, 200, 10), k = num(r, 15, 60, 5), x = num(r, 3, 12); return ['Een lijn begint bij {' + s + '} euro en stijgt {' + k + '} euro per dag. Welke waarde hoort bij dag {' + x + '}?', 'A line starts at {' + s + '} euros and rises {' + k + '} euros per day. What value belongs to day {' + x + '}?', s + k * x, 'euro', 0, '{' + s + '} + {' + k + '} × {' + x + '}.', '{' + s + '} + {' + k + '} × {' + x + '}.']; },
      function (r) { var d = num(r, 8, 30), k = num(r, 5, 20, 5), v = num(r, 20, 60, 10); return ['Huren kost {' + (k + v) + '} euro per dag. Kopen kost {' + d * v + '} euro plus {' + k + '} euro per dag. Na hoeveel dagen zijn de kosten gelijk?', 'Renting costs {' + (k + v) + '} euros per day. Buying costs {' + d * v + '} euros plus {' + k + '} euros per day. After how many days are the costs equal?', d, '', 0, 'Per dag scheelt het {' + v + '} euro: {' + d * v + '} / {' + v + '}.', 'The difference is {' + v + '} euros per day: {' + d * v + '} / {' + v + '}.']; }
    ],
    'WIS-10': [
      function (r) { var a = num(r, 3, 20), b = num(r, 3, 20); return ['Een kracht van {' + a + '} kN werkt naar rechts en een van {' + b + '} kN naar beneden. Hoe groot is de som? Rond af op {1} cijfer achter de komma.', 'A force of {' + a + '} kN acts to the right and one of {' + b + '} kN downwards. How large is the sum? Round to {1} decimal.', round(Math.hypot(a, b), 1), 'kN', 0.1, 'De wortel uit {' + a * a + '} + {' + b * b + '}.', 'The root of {' + a * a + '} + {' + b * b + '}.']; },
      function (r) { var f = num(r, 10, 60, 5), h = pick(r, [30, 40, 45, 50, 60]); return ['Een kracht van {' + f + '} kN maakt een hoek van {' + h + '}° met de horizontaal. Hoe groot is het horizontale deel? Rond af op {1} cijfer achter de komma.', 'A force of {' + f + '} kN makes an angle of {' + h + '}° with the horizontal. How large is the horizontal part? Round to {1} decimal.', round(f * Math.cos(h * rad), 1), 'kN', 0.1, '{' + f + '} × cos {' + h + '}°.', '{' + f + '} × cos {' + h + '}°.']; },
      function (r) { var g = num(r, 10, 60, 5), h = pick(r, [30, 40, 45, 50, 60]); return ['Een last van {' + g + '} kN hangt aan twee gelijke kabels, elk onder {' + h + '}° met de horizontaal. Hoe groot is de kracht in één kabel? Rond af op {1} cijfer achter de komma.', 'A load of {' + g + '} kN hangs from two equal cables, each at {' + h + '}° to the horizontal. How large is the force in one cable? Round to {1} decimal.', round(g / 2 / Math.sin(h * rad), 1), 'kN', 0.1, 'Elke kabel draagt {' + g / 2 + '} kN verticaal. Deel door sin {' + h + '}°.', 'Each cable carries {' + g / 2 + '} kN vertically. Divide by sin {' + h + '}°.']; }
    ],
    'WIS-11': [
      function (r) { var a = num(r, 2, 6), x = num(r, 2, 7); return ['Wat is de helling van {' + a + '}x² bij x = {' + x + '}?', 'What is the slope of {' + a + '}x² at x = {' + x + '}?', 2 * a * x, '', 0, 'De afgeleide is {' + 2 * a + '}x.', 'The derivative is {' + 2 * a + '}x.']; },
      function (r) { var q = num(r, 2, 10), x = num(r, 1.5, 5, 0.5); return ['De dwarskracht begint bij {' + round(q * x, 1) + '} kN en zakt {' + q + '} kN per meter. Na hoeveel meter is het moment het grootst?', 'The shear starts at {' + round(q * x, 1) + '} kN and drops {' + q + '} kN per metre. After how many metres is the moment largest?', x, 'm', 0.01, 'Waar de dwarskracht nul is: {' + round(q * x, 1) + '} / {' + q + '}.', 'Where the shear is zero: {' + round(q * x, 1) + '} / {' + q + '}.']; },
      function (r) { var x = num(r, 2, 5), v = num(r, 6, 40, 2); return ['De dwarskracht loopt in {' + x + '} m recht af van {' + v + '} kN naar nul. Hoe groot is het moment daar, als het bij de oplegging nul is?', 'The shear falls in a straight line from {' + v + '} kN to zero over {' + x + '} m. How large is the moment there, if it is zero at the support?', x * v / 2, 'kNm', 0.05, 'De oppervlakte van de driehoek: ½ × {' + x + '} × {' + v + '}.', 'The area of the triangle: ½ × {' + x + '} × {' + v + '}.']; }
    ],
    'WIS-12': [
      function (r) { var m = num(r, 800, 1200, 10), d = pick(r, [[-3, 1, 0, 2], [-4, -1, 2, 3], [5, -2, -2, -1], [-6, 4, 3, -1]]); return ['Je meet {' + (m + d[0]) + '}, {' + (m + d[1]) + '}, {' + (m + d[2]) + '} en {' + (m + d[3]) + '} mm. Wat is het gemiddelde?', 'You measure {' + (m + d[0]) + '}, {' + (m + d[1]) + '}, {' + (m + d[2]) + '} and {' + (m + d[3]) + '} mm. What is the average?', m, 'mm', 0, 'Tel op en deel door {4}.', 'Add up and divide by {4}.']; },
      function (r) { var m = num(r, 600, 1200, 10), a = num(r, 2, 9), b = num(r, 3, 12), c = num(r, -1, 1); return ['Je meet {' + (m + b) + '}, {' + (m - a) + '} en {' + (m + c) + '} mm. Wat is grootste min kleinste?', 'You measure {' + (m + b) + '}, {' + (m - a) + '} and {' + (m + c) + '} mm. What is largest minus smallest?', a + b, 'mm', 0, '{' + (m + b) + '} − {' + (m - a) + '}.', '{' + (m + b) + '} − {' + (m - a) + '}.']; },
      function (r) { var e = num(r, 20, 80, 10), p = pick(r, [5, 10, 15, 20]), s = round(e * (1 + p / 100), 1); return ['Met de hand vind je {' + e + '} kNm, het rekenprogramma geeft {' + s + '} kNm. Hoeveel procent ligt het programma hoger dan jouw handberekening?', 'By hand you find {' + e + '} kNm, the program gives {' + s + '} kNm. By what percentage is the program higher than your hand calculation?', p, '%', 0.2, '({' + s + '} − {' + e + '}) / {' + e + '} × {100}.', '({' + s + '} − {' + e + '}) / {' + e + '} × {100}.']; }
    ]
  };
  var STAPPEN = [['WIS-01', 'WIS-02', 'WIS-03'], ['WIS-04', 'WIS-05', 'WIS-06'], ['WIS-07', 'WIS-08', 'WIS-09'], ['WIS-10', 'WIS-11', 'WIS-12']];

  // 1.234,5 in het Nederlands, 1,234.5 in het Engels
  function schrijf(n, en) {
    var p = String(round(n, 4)).split('.');
    p[0] = p[0].replace(/\B(?=(\d{3})+(?!\d))/g, en ? ',' : '.');
    return p.join(en ? '.' : ',').replace('-', '−');
  }
  function tekst(s, en) { return s.replace(/\{(-?[\d.]+)\}/g, function (_, n) { return schrijf(Number(n), en); }); }
  // Alle lezingen van wat iemand typt: 1.500 kan 1500 zijn, 1.5 en 1,5 zijn anderhalf
  function lees(s) {
    var t = String(s).replace(/[\s€%]/g, '').replace('−', '-');
    var uit = [];
    if (/^-?\d+([.,]\d+)?$/.test(t)) uit.push(Number(t.replace(',', '.')));
    if (/^-?[1-9]\d{0,2}(\.\d{3})+(,\d+)?$/.test(t)) uit.push(Number(t.replace(/\./g, '').replace(',', '.')));
    if (/^-?[1-9]\d{0,2}(,\d{3})+(\.\d+)?$/.test(t)) uit.push(Number(t.replace(/,/g, '')));
    return uit;
  }
  function goed(s, vraag) { return lees(s).some(function (n) { return Math.abs(n - vraag[2]) <= vraag[4] + 1e-6; }); }
  function maak(stap, r) {
    var uit = [];
    STAPPEN[stap - 1].forEach(function (c) { VRAGEN[c].forEach(function (v) { uit.push({ c: c, v: v(r) }); }); });
    return uit;
  }
  if (typeof module !== 'undefined' && module.exports) { module.exports = { PASS: PASS, STAPPEN: STAPPEN, VRAGEN: VRAGEN, maak: maak, goed: goed, lees: lees, schrijf: schrijf, tekst: tekst }; return; }

  var en = document.documentElement.lang === 'en';
  var KEY = 'academy-wiskunde';
  var L = en ? {
    answer: 'Your answer', check: 'Check my answers', again: 'New attempt with other numbers', empty: function (n) { return n + (n === 1 ? ' question is' : ' questions are') + ' not filled in with a number. Fill in everything first.'; },
    right: 'Right.', wrong: 'Not right. The answer is ', pass: 'Passed', fail: 'Not passed yet', score: function (n, t) { return n + ' of ' + t + ' right.'; },
    redo: 'Practise again: ', best: function (b) { return (b.goed >= PASS ? 'Passed' : 'Not passed yet') + ', best score ' + b.goed + ' of ' + b.totaal; }
  } : {
    answer: 'Jouw antwoord', check: 'Kijk mijn antwoorden na', again: 'Nieuwe poging met andere getallen', empty: function (n) { return n + (n === 1 ? ' vraag is' : ' vragen zijn') + ' niet met een getal ingevuld. Vul eerst alles in.'; },
    right: 'Goed.', wrong: 'Niet goed. Het antwoord is ', pass: 'Gehaald', fail: 'Nog niet gehaald', score: function (n, t) { return n + ' van de ' + t + ' goed.'; },
    redo: 'Oefen nog eens: ', best: function (b) { return (b.goed >= PASS ? 'Gehaald' : 'Nog niet gehaald') + ', beste score ' + b.goed + ' van de ' + b.totaal; }
  };
  function stand() { try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; } }
  function toonStand() {
    var s = stand();
    document.querySelectorAll('[data-wis-stand]').forEach(function (el) { var b = s[el.dataset.wisStand]; if (b) el.textContent = L.best(b); });
  }
  toonStand();
  var box = document.querySelector('[data-wis-examen]');
  if (!box) return;
  var stap = Number(box.dataset.wisExamen);
  var el = function (tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt) e.textContent = txt; return e; };

  function start() {
    var vragen = maak(stap, Math.random);
    box.textContent = '';
    var form = el('form', 'fp-exam'); form.noValidate = true;
    var lijst = el('ol');
    vragen.forEach(function (x, n) {
      var li = el('li'), id = 'wis-' + n;
      var label = el('label', '', tekst(x.v[en ? 1 : 0], en)); label.htmlFor = id;
      var rij = el('div', 'fp-answer');
      var inp = el('input'); inp.id = id; inp.type = 'text'; inp.inputMode = 'decimal'; inp.autocomplete = 'off'; inp.setAttribute('aria-describedby', id + '-uit');
      rij.appendChild(inp); if (x.v[3]) rij.appendChild(el('span', '', en && x.v[3] === 'euro' ? 'euros' : x.v[3]));
      var uit = el('p', 'fp-why'); uit.id = id + '-uit';
      li.appendChild(label); li.appendChild(rij); li.appendChild(uit); lijst.appendChild(li);
      x.li = li; x.inp = inp; x.uit = uit;
    });
    var knop = el('button', 'btn btn-primary', L.check); knop.type = 'submit';
    var uitslag = el('div', 'fp-result'); uitslag.setAttribute('role', 'status');
    form.appendChild(lijst); form.appendChild(knop); form.appendChild(uitslag); box.appendChild(form);
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      if (form.dataset.klaar) { start(); box.querySelector('input').focus(); box.scrollIntoView(); return; }
      var leeg = vragen.filter(function (x) { return !lees(x.inp.value).length; });
      if (leeg.length) { uitslag.textContent = L.empty(leeg.length); leeg[0].inp.focus(); return; }
      form.dataset.klaar = '1';
      var n = 0, fout = [];
      vragen.forEach(function (x) {
        var ok = goed(x.inp.value, x.v);
        if (ok) n++; else if (fout.indexOf(x.c) < 0) fout.push(x.c);
        x.inp.readOnly = true;
        x.li.className = ok ? 'is-right' : 'is-wrong';
        x.uit.textContent = (ok ? L.right : L.wrong + schrijf(x.v[2], en) + (x.v[3] ? ' ' + (en && x.v[3] === 'euro' ? 'euros' : x.v[3]) : '') + '.') + ' ' + tekst(x.v[en ? 6 : 5], en);
      });
      uitslag.textContent = '';
      uitslag.appendChild(el('strong', '', n >= PASS ? L.pass : L.fail));
      uitslag.appendChild(el('span', '', ' ' + L.score(n, vragen.length)));
      if (fout.length) {
        var p = el('p', '', L.redo);
        fout.forEach(function (c, k) {
          var bron = document.querySelector('a[data-wis="' + c + '"]');
          if (k) p.appendChild(document.createTextNode(', '));
          var a = el('a', '', bron.textContent); a.href = bron.getAttribute('href'); p.appendChild(a);
        });
        uitslag.appendChild(p);
      }
      knop.textContent = L.again;
      var s = stand();
      if (!s[stap] || n > s[stap].goed) { s[stap] = { goed: n, totaal: vragen.length, datum: new Date().toISOString().slice(0, 10) }; try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }
      toonStand();
    });
  }
  start();
})(this);
