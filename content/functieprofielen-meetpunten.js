/**
 * Onderdeel 2 en 6 van elk functieprofiel.
 * waarom: de tweede zin van de doelstelling (nl|en).
 * meet: meetpunten; '@sleutel' verwijst naar shared, anders wat nl|what en|hoe nl|how en.
 */
const shared = {
  tek: 'Foutloze bouwkundige tekening vóór verificatie|Error-free architectural drawing before verification|De controleur vindt geen fout in maat, peil, verwijzing of onderhoek.|The checker finds no error in size, level, reference or title block.',
  ctek: 'Foutloze constructietekening vóór verificatie|Error-free structural drawing before verification|Elk profiel, elke staaf en elke maat klopt met de berekening.|Every section, bar and size matches the calculation.',
  hsb: 'Foutloos houtskeletbouwtekenwerk vóór verificatie|Error-free timber frame drawings before verification|De controleur vindt geen fout in stijlen, sparingen, beplating of merken.|The checker finds no error in studs, openings, sheathing or marks.',
  ber: 'Foutloze berekening vóór verificatie|Error-free calculation before verification|De controleur vindt geen fout in uitgangspunten, invoer of uitkomst.|The checker finds no error in assumptions, input or result.',
  rap: 'Foutloos rapport vóór verificatie|Error-free report before verification|Geen fout in inhoud of taal, en elke conclusie heeft een bron of berekening.|No error in content or language, and every conclusion has a source or calculation.',
  adv: 'Foutloos advies vóór verificatie|Error-free advice before verification|Een ervaren collega komt op dezelfde stukken tot hetzelfde advies.|An experienced colleague reaches the same advice from the same documents.',
  beg: 'Foutloze begroting vóór verificatie|Error-free estimate before verification|Hoeveelheden zijn na te rekenen en er ontbreekt geen post.|Quantities can be recalculated and no item is missing.',
  com: 'Communicatie zonder problemen|Communication without problems|Geen vraag blijft langer dan een werkdag liggen, en elke afspraak is schriftelijk bevestigd.|No question waits longer than one working day, and every agreement is confirmed in writing.',
  tijd: 'Op tijd klaar|Ready on time|Vergelijk de afgesproken datum met de dag waarop het werk echt klaar was.|Compare the agreed date with the day the work was really finished.',
  uren: 'Binnen de afgesproken uren|Within the agreed hours|Vergelijk begrote en geschreven uren, per fase.|Compare budgeted and recorded hours, per phase.',
  mond: 'Mondelinge toelichting|Oral explanation|Je legt in tien minuten zonder spiekbriefje uit hoe het werkt, en beantwoordt drie vragen goed.|In ten minutes, without notes, you explain how it works and answer three questions correctly.',
  groei: 'Een stijgende lijn|A rising line|Bespreek elke drie weken dezelfde lijst met vaardigheden en vergelijk de scores.|Discuss the same list of skills every three weeks and compare the scores.',
};
const raw = {
  B1: `Zo ontdek je of het vak bij je past en krijg je het fundament waar elke volgende functie op bouwt.|This way you find out whether the profession suits you and get the foundation for every next role.
Vergunningsset kopiëren|Copying a permit set|Je tekent een bestaande set exact na in twee weken; elke afwijking telt.|You copy an existing set exactly in two weeks; every deviation counts.
Tekensnelheid|Drawing speed|Je tekent dezelfde set opnieuw in twee dagen, weer exact gelijk.|You draw the same set again in two days, exactly the same.
Aanvraag klaarzetten|Preparing an application|Je zet in één dag een complete aanvraag klaar; de begeleider controleert.|You prepare a complete application in one day; your mentor checks.
Detailleren|Detailing|Je werkt drie standaardknooppunten uit in twee dagen; de begeleider controleert.|You work out three standard junctions in two days; your mentor checks.
@groei`,
  B2: `Een bureau moet blind kunnen vertrouwen op wat er op papier staat, want de aannemer bouwt precies wat jij tekent.|A firm must be able to rely fully on what is on paper, because the contractor builds exactly what you draw.
@tek
Correctierondes|Correction rounds|Tel de rondes per tekening; na één ronde is hij goed.|Count the rounds per drawing; after one round it is right.
@tijd
@groei`,
  B3: `Zo krijgt de opdrachtgever een gebouw dat klopt, en houden ervaren collega’s tijd over voor de moeilijke vragen.|This gives the client a building that is right and leaves experienced colleagues time for the difficult questions.
@tek
@ctek
@hsb
@com`,
  B4: `De opdrachtgever heeft één vast aanspreekpunt dat de techniek overziet en fouten voorkomt voordat ze geld kosten.|The client has one point of contact who oversees the engineering and prevents errors before they cost money.
@tek
@ctek
@hsb
@adv
Foutloze en heldere communicatie|Error-free and clear communication|De ontvanger begrijpt je mail of verslag in één keer en hoeft niet terug te vragen.|The recipient understands your email or report at once and need not ask again.`,
  B5: `Iedereen weet wat er moet gebeuren en wanneer, zodat het team kan doorwerken en de opdrachtgever niet voor verrassingen staat.|Everyone knows what must be done and when, so the team can keep working and the client faces no surprises.
@tijd
@uren
Meerwerk vooraf gemeld|Extra work reported in advance|Elk meerwerk heeft een akkoord met een datum van vóór de uitvoering.|Every item of extra work has approval dated before it was carried out.
Tevreden opdrachtgever|Satisfied client|Vraag na afloop om een cijfer en of de klant weer zou komen.|Afterwards, ask for a score and whether the client would return.`,
  B6: `De opdrachtgever kiest met open ogen: hij kent de mogelijkheden, de kosten en de risico’s.|The client chooses with open eyes, knowing the options, costs and risks.
@adv
Bruikbaar advies|Useful advice|De opdrachtgever neemt een besluit zonder een tweede advies te vragen.|The client decides without asking for a second opinion.
Raming die klopt|Accurate estimate|Vergelijk je raming met de aanneemsom en verklaar het verschil.|Compare your estimate with the contract sum and explain the difference.
@com`,
  B7: `Partijen kunnen verder na een geschil of schade, en het vak leert ervan.|Parties can move on after a dispute or damage, and the profession learns from it.
Oordeel houdt stand|Judgement stands|Een vakgenoot rekent of redeneert het na en komt op hetzelfde uit.|A peer checks the calculation or reasoning and reaches the same outcome.
Bronnen kloppen|Sources are right|Elke stelling in het rapport is terug te vinden in een bron of meting.|Every claim in the report can be traced to a source or measurement.
Kennis overgedragen|Knowledge passed on|Tel hoeveel mensen door jouw begeleiding een laag hoger zijn gekomen.|Count how many people moved up a layer through your guidance.`,
  R1: `Zonder een goede opname weet niemand wat er behouden moet blijven.|Without a proper survey nobody knows what must be preserved.
@tek
Opname klopt met het gebouw|Survey matches the building|Een ander meet tien willekeurige maten na; ze vallen binnen de afgesproken marge.|Someone else checks ten random dimensions; they are within the agreed margin.
@com`,
  R2: `Een eigenaar weet daardoor wat er mis is, wat het herstel kost en welke waarde het gebouw heeft.|The owner then knows what is wrong, what repair costs and what value the building has.
@tek
@adv
@beg
@com`,
  R3: `Een monument blijft alleen bestaan als het weer gebruikt wordt; jij verbindt die twee.|A listed building only survives if it is used again; you connect the two.
@tek
@adv
@beg
Plan akkoord|Plan approved|De monumentencommissie keurt het plan goed na hooguit één aanpassing.|The heritage committee approves the plan after one revision at most.`,
  C1: `Je leert dat elke lijn op een constructietekening een kracht of een maat betekent.|You learn that every line on a structural drawing stands for a force or a size.
Correcties volledig verwerkt|Corrections fully processed|De begeleider telt de opmerkingen die zijn blijven liggen: nul.|Your mentor counts the comments left open: zero.
Overzichtstekening|General drawing|Je tekent een eenvoudig balkenplan na dat exact klopt.|You copy a simple beam layout exactly.
@groei`,
  C2: `De aannemer kan zo bouwen wat de constructeur heeft berekend, zonder te gissen.|The contractor can then build what the engineer calculated, without guessing.
@ctek
Tekening en berekening gelijk|Drawing and calculation match|Loop alle onderdelen naast het rapport na; er is geen enkel verschil.|Go through all parts beside the report; there is not a single difference.
@tijd`,
  C3: `Je leert verantwoordelijkheid dragen terwijl een ervaren constructeur meekijkt.|You learn to carry responsibility while an experienced engineer watches.
@ber
@ctek
@mond
@com`,
  C4: `Je zorgt dat een gebouw veilig is, ook als je op de bouwplaats iets anders aantreft dan verwacht.|You make sure a building is safe, even when the site turns out different from expected.
@ber
@ctek
@com
Vragen van de gemeente|Questions from the municipality|Tel de inhoudelijke vragen op je stukken; na één antwoord is het akkoord.|Count the substantive questions on your documents; after one answer they are approved.`,
  C5: `Bij complexe gebouwen moet iemand het geheel overzien en fouten van anderen vinden.|In complex buildings someone must see the whole and find other people’s errors.
@ber
@ctek
Foutloos funderingsadvies vóór verificatie|Error-free foundation advice before verification|Draagvermogen, zetting en paalpunt zijn na te rekenen vanuit de sondering.|Bearing capacity, settlement and pile tip level can be recalculated from the soundings.
@adv
Parate kennis|Ready knowledge|Je schrijft de belangrijkste norm- en mechanicaformules op zonder ze op te zoeken.|You write down the main code and mechanics formulas without looking them up.
@com`,
  C6: `De meeste grote constructiefouten ontstaan tussen partijen in; daar houd jij toezicht op.|Most major structural errors arise between parties; that is what you oversee.
Geen gat in de verantwoordelijkheid|No gap in responsibility|Wijs tien onderdelen aan; van elk staat vast wie het berekent en controleert.|Point at ten parts; for each it is recorded who calculates and checks it.
Zelfde uitgangspunten|Same assumptions|Vergelijk belasting, stijfheid en brandeis in alle deelberekeningen.|Compare loads, stiffness and fire requirement in all sub-calculations.
Actueel risicodossier|Current risk file|Elk risico heeft een eigenaar, een maatregel en een datum.|Every risk has an owner, a measure and a date.`,
  C7: `Jouw oordeel geeft zekerheid over schade, veiligheid of een geschil.|Your judgement gives certainty about damage, safety or a dispute.
Oordeel houdt stand|Judgement stands|Een andere constructeur komt met een eigen methode op dezelfde conclusie.|Another engineer reaches the same conclusion by a different method.
Oorzaak bewezen|Cause proven|Andere oorzaken zijn stuk voor stuk uitgesloten, met reden.|Other causes are ruled out one by one, with reasons.
@mond`,
  D1: `In de fabriek wordt gemaakt wat er staat, dus een fout van een centimeter komt vanzelf op de bouwplaats terecht.|The factory makes what is drawn, so an error of one centimetre ends up on site.
Aantallen kloppen|Quantities match|Tel de merken in model, staat en tekening; de drie zijn gelijk.|Count the marks in model, schedule and drawing; all three are equal.
Wijziging overal doorgevoerd|Change carried through|Zoek een gewijzigde maat op in elk blad; de oude maat komt nergens meer voor.|Look up a changed size on every sheet; the old one appears nowhere.
@groei`,
  D2: `De fabriek kan aan de slag zonder te bellen en de montageploeg zonder te zagen.|The factory can start without calling and the assembly crew without sawing.
Productietekening zonder vragen|Production drawing without questions|Tel de vragen van de fabriek per project; streef naar nul.|Count the factory’s questions per project; aim for zero.
Foutloos opgeleverd per fase|Delivered without errors per phase|Tel de tekeningen die zonder correctie zijn vrijgegeven; de lijn stijgt.|Count the drawings released without correction; the line rises.
@tijd
@com`,
  D3: `Eén persoon kent het product van tekening tot montage en lost knelpunten op voordat ze vastlopen.|One person knows the product from drawing to assembly and resolves problems before they jam.
Past in één keer|Fits first time|Tel de onderdelen die op de bouw zijn aangepast of teruggestuurd.|Count the parts altered on site or sent back.
Uittrekstaat klopt|Take-off is right|Vergelijk besteld en gebruikt materiaal.|Compare ordered and used material.
@tijd
@com`,
  D4: `Een bureau wordt pas beter als een fout maar één keer wordt gemaakt.|A firm only improves when a mistake is made only once.
Fouten komen niet terug|Errors do not return|Houd een foutenlijst bij; geen fout staat er twee keer op.|Keep an error list; no error appears twice.
Productie zonder stilstand|Production without stoppage|Tel de uren dat de fabriek op een tekening wachtte.|Count the hours the factory waited for a drawing.
Team groeit|Team grows|Kijk hoeveel tekeningen je team vrijgeeft zonder jouw correctie.|See how many drawings your team releases without your correction.`,
  I1: `Je leert een gebouw zien als iets dat werkt: met lucht, warmte, water en stroom.|You learn to see a building as something that works: with air, heat, water and power.
Volledige aansluitpunten|Complete connection points|Kies tien punten; elk heeft een symbool, plek en hoogte.|Pick ten points; each has a symbol, position and height.
Schone modellen|Clean models|De controleur vindt geen dubbele of zwevende leidingen.|The checker finds no duplicate or floating pipes.
@groei`,
  I2: `Wat vooraf op tekening past, hoeft op de bouw niet te worden opgelost met een boor en een slijptol.|What fits on the drawing need not be solved on site with a drill and grinder.
Foutloze installatietekening vóór verificatie|Error-free services drawing before verification|De controleur vindt geen fout in plek, maat, afschot of symbool.|The checker finds no error in position, size, fall or symbol.
Geen botsingen|No clashes|Leg het model over dat van de constructeur; er zijn geen open botsingen.|Overlay the model on the engineer’s; there are no open clashes.
Geen gat achteraf|No holes afterwards|Tel de sparingen die op de bouw zijn geboord en niet op tekening staan.|Count the openings drilled on site that are not on the drawing.`,
  I3: `Een goede keuze aan het begin bepaalt jarenlang comfort en energierekening.|A good choice at the start determines comfort and energy bills for years.
@ber
@adv
@mond
Comfort na oplevering|Comfort after handover|Meet temperatuur en luchthoeveelheid in drie ruimten en vergelijk met het ontwerp.|Measure temperature and air volume in three rooms and compare with the design.`,
  I4: `Je zorgt dat alle techniek samen één werkend gebouw wordt.|You make sure all systems together become one working building.
Prestatie gehaald|Performance met|Vergelijk het gemeten verbruik na een jaar met de belofte vooraf.|Compare measured use after one year with the promise.
Volledig ingeregeld|Fully commissioned|Van elke ruimte is er een meetrapport dat klopt met het ontwerp.|There is a measurement report for every room that matches the design.
@adv`,
  E1: `Elke berekening is zo goed als de opname eronder.|Every calculation is as good as the survey beneath it.
Volledige opname|Complete survey|Een ander rekent ermee zonder je te bellen of terug te gaan.|Someone else calculates with it without calling you or going back.
Bewijs bij elke waarde|Evidence for every value|Kies tien waarden; bij elk zit een foto, factuur of tekening.|Pick ten values; each has a photo, invoice or drawing.
@com`,
  E2: `De opdrachtgever weet daardoor of het ontwerp aan de energie-eisen voldoet.|The client then knows whether the design meets the energy requirements.
Foutloze meettekening vóór verificatie|Error-free measurement drawing before verification|De controleur meet drie vlakken en drie kozijnen na; alles klopt.|The checker measures three surfaces and three windows; all are right.
@ber
@mond
@com`,
  E3: `Je stuurt het ontwerp bij als het nog goedkoop kan, in plaats van achteraf te repareren.|You adjust the design while it is still cheap, instead of repairing it afterwards.
Foutloze meettekening vóór verificatie|Error-free measurement drawing before verification|De controleur meet drie vlakken en drie kozijnen na; alles klopt.|The checker measures three surfaces and three windows; all are right.
@ber
@rap
@com`,
  E4: `Kopers, huurders en overheid moeten op het label kunnen vertrouwen.|Buyers, tenants and authorities must be able to rely on the label.
Dossier doorstaat de controle|File passes the audit|De controleur vraagt geen aanvulling en het label verandert niet.|The auditor asks for nothing extra and the label does not change.
@tijd
@com`,
  E5: `Een eigenaar kan maar één keer investeren; jij zorgt dat het in de goede volgorde gebeurt.|An owner can invest only once; you make sure it happens in the right order.
@adv
Besparing gehaald|Savings achieved|Vergelijk het verbruik van een jaar vóór en een jaar na de maatregel.|Compare use one year before and one year after the measure.
Geen schade door isolatie|No damage from insulation|Bekijk na de eerste winter of er vocht of schimmel is.|After the first winter, check for damp or mould.`,
  V1: `Verkeerde meters of ontbrekende stukken kosten later geld bij verhuur, verkoop en onderhoud.|Wrong areas or missing documents cost money later in letting, sale and maintenance.
Oppervlakte klopt|Area is right|Een ander meet een verdieping na en vindt hetzelfde binnen de afgesproken marge.|Someone else measures a floor and finds the same within the agreed margin.
Dossier compleet|File complete|Zoek vijf stukken op; elk staat binnen een minuut op je scherm.|Look up five documents; each is on your screen within a minute.
@com`,
  V2: `Op tijd onderhouden is goedkoper dan herstellen, en houdt een gebouw veilig.|Timely maintenance is cheaper than repair and keeps a building safe.
Klachten op tijd opgelost|Complaints resolved on time|Vergelijk per klacht de beloofde en de echte dag van herstel.|For each complaint, compare the promised and actual day of repair.
Keuringen geldig|Inspections valid|Geen enkele verplichte keuring is verlopen.|No mandatory inspection has expired.
Onderhoud binnen budget|Maintenance within budget|Vergelijk plan en uitgave per jaar en verklaar het verschil.|Compare plan and spending per year and explain the difference.`,
  V3: `Een gebouw is pas gezond als de cijfers, de techniek en de huurders alle drie in orde zijn.|A building is only healthy when the figures, the technology and the tenants are all in order.
Leegstand|Vacancy|Meet het deel van de vierkante meters dat leeg staat, per kwartaal.|Measure the share of floor area that is empty, per quarter.
Exploitatie volgens begroting|Operations on budget|Verklaar elke afwijking van meer dan vijf procent.|Explain every deviation of more than five percent.
Tevreden huurders|Satisfied tenants|Vraag jaarlijks een cijfer en bespreek de laagste drie punten.|Ask for a score each year and discuss the lowest three points.`,
  V4: `Een verkeerde aankoop of herbestemming is moeilijk terug te draaien; jij laat vooraf zien wat er kan gebeuren.|A wrong purchase or conversion is hard to reverse; you show in advance what can happen.
@adv
Aannames controleerbaar|Assumptions can be checked|Bij elke prijs, huur en termijn staat een bron en datum.|Every price, rent and term has a source and date.
Raming tegen werkelijkheid|Estimate against reality|Vergelijk na afloop je kosten en opbrengst met de werkelijke.|Afterwards, compare your cost and revenue with the actual ones.`,
  V5: `Zo gaat het geld naar de gebouwen waar het voor eigenaar en gebruiker het meeste oplevert.|This sends the money to the buildings where it brings owner and user the most.
Rendement en risico|Return and risk|Leg de cijfers elk jaar naast het doel van het bestuur.|Compare the figures with the board’s goal every year.
Besluiten met alternatieven|Decisions with alternatives|Elk voorstel bevat minstens twee opties met gevolgen.|Every proposal contains at least two options with consequences.
Voortgang verduurzaming|Sustainability progress|Tel hoeveel gebouwen het afgesproken energieniveau hebben.|Count how many buildings have the agreed energy level.`,
  BBL: `Zo komt een fout in het plan aan het licht voordat de gemeente of de aannemer hem vindt.|This brings an error in the design to light before the municipality or contractor finds it.
Foutloos toetsingsrapport vóór verificatie|Error-free compliance report before verification|De controleur toetst vijf eisen na; artikel, waarde en conclusie kloppen.|The checker re-checks five requirements; article, value and conclusion are right.
Foutloze NEN 2580-plattegrond|Error-free NEN 2580 floor plan|De som van de ruimten sluit aan op het totaal.|The sum of the rooms matches the total.
@mond
@com`,
  VG: `Een bouwplan zonder vergunning staat stil; jij houdt het in beweging.|A building plan without a permit stands still; you keep it moving.
Aanvraag in één keer compleet|Application complete first time|Tel de verzoeken om aanvulling: nul.|Count the requests for additional documents: zero.
Geen termijn gemist|No deadline missed|Elke lopende aanvraag heeft een datum in je overzicht en een actie ervoor.|Every running application has a date in your overview and an action before it.
@com`,
  N: `Zonder onderbouwing van de uitstoot kan een vergunning vastlopen.|Without substantiated emissions a permit can get stuck.
@ber
@mond
@rap`,
  PC: `Bij veel partijen moet één iemand de afspraken bij elkaar houden.|With many parties, one person must hold the agreements together.
@tijd
Binnen budget|Within budget|Vergelijk de eindkosten met het budget en de goedgekeurde wijzigingen.|Compare final cost with the budget and approved changes.
Weinig restpunten|Few snags|Tel de restpunten bij oplevering en de dagen tot de laatste is opgelost.|Count the snags at handover and the days until the last is resolved.
@com`,
  KB: `Een opdrachtgever kan pas beslissen als hij weet wat hij krijgt en wat het kost.|A client can only decide when it is clear what they get and what it costs.
@beg
Dicht bij de inschrijving|Close to the bids|Vergelijk je begroting met het gemiddelde van de offertes.|Compare your estimate with the average of the quotes.
Bestek zonder vragen|Specification without questions|Tel de vragen van inschrijvers over onduidelijke tekst.|Count bidders’ questions about unclear text.`,
  OZ: `Wat achter een wand verdwijnt, is later niet meer te zien; jij bent de ogen van de opdrachtgever.|What disappears behind a wall cannot be seen later; you are the client’s eyes.
Elk keuringsmoment vastgelegd|Every inspection point recorded|Leg het keuringsplan naast de rapporten; er ontbreekt geen moment.|Compare the inspection plan with the reports; no point is missing.
Afwijkingen opgelost|Deviations resolved|Elke afwijking heeft een foto van vóór en na het herstel.|Every deviation has a photo from before and after repair.
@com`,
  BIM: `Als modellen niet op elkaar passen, past het gebouw ook niet.|If the models do not fit together, neither will the building.
Model voldoet aan de afspraken|Model meets the agreements|Controleer het model tegen de ILS; er zijn geen open punten.|Check the model against the information specification; there are no open points.
Botsingen opgelost|Clashes resolved|Tel open botsingen per week; bij het einde van de fase is het nul.|Count open clashes per week; at the end of the phase it is zero.
Tijd bespaard|Time saved|Meet hoelang een taak duurde voor en na het automatiseren.|Measure how long a task took before and after automating it.`,
  AR: `Wat je in het archief vindt, hoeft niet te worden opengebroken of nagemeten.|What you find in the archive need not be opened up or measured.
Compleet dossier|Complete file|Van elk gevraagd stuk staat er: gevonden, niet gevonden of niet openbaar.|For every requested document it says: found, not found or not public.
Goed vindbaar|Easy to find|Een collega vindt een stuk binnen een minuut.|A colleague finds a document within a minute.
@tijd`,
  CD: `Een fout op papier kost een uur, dezelfde fout in beton kost weken.|An error on paper costs an hour, the same error in concrete costs weeks.
Geen gemiste fout|No missed error|Tel de fouten die pas in de fabriek of op de bouw bleken.|Count the errors that only surfaced in the factory or on site.
@tijd
Opmerkingen begrepen|Comments understood|De leverancier verwerkt alles in één ronde.|The supplier processes everything in one round.`,
  LM: `Vakmensen worden niet gevonden maar gemaakt, en dat kost aandacht.|Professionals are not found but made, and that takes attention.
Leerling haalt de meetpunten|Trainee meets the measures|Kijk hoeveel meetpunten van de volgende laag gehaald zijn.|See how many measures of the next layer have been met.
Gesprekken gevoerd|Conversations held|Elke drie weken is er een kort verslag met één nieuw doel.|Every three weeks there is a short record with one new goal.
Leerling zelfstandig|Trainee independent|Tel de vragen over hetzelfde onderwerp; het worden er minder.|Count the questions on the same subject; they decrease.`,
};
const meet = {};
for (const [code, text] of Object.entries(raw)) {
  const [w, ...rows] = text.trim().split('\n').map((x) => x.trim());
  const split = (line, n) => { const p = line.split('|'); if (p.length !== n) throw new Error(`Regel klopt niet (${code}): ${line}`); return p; };
  meet[code] = {
    waarom: split(w, 2),
    punten: rows.map((x) => {
      const line = x[0] === '@' ? shared[x.slice(1)] : x;
      if (!line) throw new Error(`Onbekend meetpunt: ${x}`);
      const p = split(line, 4);
      return { t: [p[0], p[1]], d: [p[2], p[3]] };
    }),
  };
}
module.exports = { meet };
