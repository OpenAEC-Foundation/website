/**
 * Cursussen per programma. Naam en omschrijving komen van de tegels op de homepage
 * (index.html en en/index.html); hier staat alleen wat de cursus zelf nodig heeft.
 *
 * tools: sleutel van de tegel op de homepage (tools.items.<sleutel>)
 *   slug    map onder /academy/tools/
 *   group   sleutel uit groups
 *   videos  [YouTube-id, titel nl, titel en]
 *   courses paden van cursussen die er al zijn en waarin je dit programma gebruikt
 *
 * Een homepagetegel zonder regel hier (en zonder vermelding in skip) stopt de build.
 */
'use strict';

const groups = {
  tekenen: ['Tekenen en ontwerpen', 'Drawing and design'],
  bim: ['Modellen en BIM', 'Models and BIM'],
  rekenen: ['Rekenen en toetsen', 'Calculating and checking'],
  uitvoering: ['Kosten, planning en uitvoering', 'Costs, planning and construction'],
  bureau: ['Op kantoor en samenwerken', 'Office and collaboration'],
};

const intro = (name) => [`Video: ${name}`, `Video: ${name}`];
const v = (id, name) => [id, ...intro(name)];

const tools = {
  openCad: { slug: 'open-cad-studio', group: 'tekenen', videos: [
    ['uflcKu-efoE', '2D-tekenen voor beginners (Engels)', '2D CAD drafting tutorial for beginners'],
    ['EysvwaNya9Y', 'Object snap tracking (Engels)', 'Object snap tracking explained'],
    ['1lU_OaIwgrM', 'Thema en achtergrondkleur aanpassen (Engels)', 'Change theme and background color'],
  ] },
  openInfra: { slug: 'open-infra-studio', group: 'tekenen', videos: [v('XM0yHp4r6yA', 'Open Infra Studio')] },
  openFrame: { slug: 'open-frame-studio', group: 'tekenen', videos: [v('2gSE_D0ifmU', 'Open Frame Studio'), ['z-l_aVzRgxw', 'Demofilm Open Frame Studio', 'Demo film Open Frame Studio']] },
  openStair: { slug: 'open-stair-studio', group: 'tekenen', videos: [v('atEtJZdQaVw', 'Open Stair Studio')] },
  openPaint: { slug: 'open-paint-studio', group: 'tekenen' },
  openBimSuite: { slug: 'open-bim-suite', group: 'bim', videos: [v('KsgCNw1XFow', 'Open BIM Suite')] },
  open3dViewer: { slug: 'open-3d-viewer-studio', group: 'bim', videos: [v('EMRJEpYeKBk', 'Open 3D Viewer Studio')] },
  openBim: { slug: 'open-bim-studio', group: 'bim' },
  openBimModeller: { slug: 'open-bim-modeller', group: 'bim' },
  openBimValidator: { slug: 'open-bim-validator', group: 'bim', videos: [v('gyOZBgcq3MI', 'Open BIM Validator')] },
  bimPlatform: { slug: 'open-bim-platform', group: 'bim' },
  montyIfc: { slug: 'monty-ifc-viewer', group: 'bim' },
  bcfManager: { slug: 'bcf-manager-studio', group: 'bim' },
  openPointcloud: { slug: 'open-pointcloud-studio', group: 'bim', videos: [v('DFX09lcVqu4', 'Open Pointcloud Studio')] },
  openCalculations: { slug: 'open-calcsheet-studio', group: 'rekenen', videos: [v('-1suWprVB7o', 'Open CalcSheet Studio')], courses: ['/academy/rekenrapport/'] },
  openFem: { slug: 'open-fem-studio', group: 'rekenen', courses: ['/academy/open-fem-studio/'] },
  cptViewer: { slug: 'open-geotechniek-studio', group: 'rekenen', videos: [v('M4Y-j4W2Bj8', 'Open Geotechniek Studio')] },
  openPilePlan: { slug: 'open-pile-plan-studio', group: 'rekenen' },
  openEnergy: { slug: 'open-energy-studio', group: 'rekenen' },
  openHeatloss: { slug: 'open-heatloss-studio', group: 'rekenen' },
  openRequirements: { slug: 'open-requirements-studio', group: 'rekenen' },
  openCalc: { slug: 'open-calc-studio', group: 'uitvoering', videos: [v('KDHuVRwcgQQ', 'Open Calc Studio')] },
  openPlanner: { slug: 'open-planner-studio', group: 'uitvoering', videos: [v('8FSzS-fXIt8', 'Open Planner Studio')] },
  openField: { slug: 'open-field-studio', group: 'uitvoering' },
  openFm: { slug: 'open-fm-studio', group: 'uitvoering' },
  openPdf: { slug: 'open-pdf-studio', group: 'bureau', videos: [v('jTFWn7JcUb0', 'Open PDF Studio'), ['djkRzLeJqDY', 'De verbeteringen van november', 'The November improvements']] },
  openOffice: { slug: 'open-office-studio', group: 'bureau' },
  origin: { slug: 'openaec-origin', group: 'bureau' },
  superCloud: { slug: 'openaec-supercloud', group: 'bureau', courses: ['/academy/implementatie-supercloud/', '/academy/consultant/'] },
  openDocs: { slug: 'openaec-docs', group: 'bureau' },
  browser: { slug: 'openaec-browser', group: 'bureau' },
  openSpeech: { slug: 'open-speech-studio', group: 'bureau' },
  openBooks: { slug: 'open-books-studio', group: 'bureau' },
};

/** Bestandsformaten: geen programma, dus geen cursus. */
const skip = ['ifccad', 'ifcx'];

/** Voorlopige opzet, voor elk programma gelijk. {n} is de naam. */
const lessons = [
  [['Kennismaken', 'Getting to know it'], ['Wat {n} doet, voor wie het is en wanneer je het inzet.', 'What {n} does, who it is for and when to use it.']],
  [['Beginnen', 'Getting started'], ['Installeren of openen, de indeling van het scherm en je eerste bestand.', 'Installing or opening it, the layout of the screen and your first file.']],
  [['Je eerste project', 'Your first project'], ['Een klein voorbeeld van begin tot eind, stap voor stap mee te doen.', 'A small example from start to finish, to follow step by step.']],
  [['Werken zoals in de praktijk', 'Working as in practice'], ['Een opdracht zoals je die op een bureau of op de bouw krijgt, met een lijst om je werk na te lopen.', 'An assignment as you would get it in a firm or on site, with a list to check your work.']],
  [['Uitwisselen', 'Exchanging data'], ['Je werk doorgeven aan anderen en gebruiken in de andere programma’s.', 'Passing your work on to others and using it in the other programs.']],
  [['Toets', 'Test'], ['Een korte toets en een eindopdracht.', 'A short test and a final assignment.']],
];

module.exports = { groups, tools, skip, lessons };
