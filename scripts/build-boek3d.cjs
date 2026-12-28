// Schrijft per boek welke tekeningen een 3D-model hebben (bestand -> naam) voor de lezer en de modellenpagina.
// De modellen zelf: shared/boek3d/<boek>.js (vormen) en data/leesboeken/3d/<boek>-stenen.json (uit de tekening);
// een boek met een map data/leesboeken/3d/<boek>/ heeft per tekening een eigen bestand, dat de lezer pas bij openen haalt.
const fs = require('fs');
const path = require('path');
const root = path.join(__dirname, '..'), map = path.join(root, 'data/leesboeken/3d');
const B = require('../shared/boek3d/kern.js');
const DELEN = ['klassiek', 'timmer', 'profielen', 'staal'];
for (const d of DELEN) require('../shared/boek3d/' + d + '.js');
let totaal = 0;
for (const f of fs.readdirSync(path.join(root, 'data/leesboeken/opmaak')).sort()) {
  const id = f.replace('.json', ''), { figures } = JSON.parse(fs.readFileSync(path.join(root, 'data/leesboeken/opmaak', f), 'utf8'));
  const js = path.join(root, 'shared/boek3d', id + '.js'), st = path.join(map, id + '-stenen.json'), eigen = path.join(map, id);
  const vormen = fs.existsSync(js), stenen = fs.existsSync(st);
  if (stenen) B.stenen(id, JSON.parse(fs.readFileSync(st, 'utf8')));
  if (vormen) require(js);
  const los = fs.existsSync(eigen) ? fs.readdirSync(eigen).filter(f => f.endsWith('.json')).map(f => f.slice(0, -5)).sort() : [];
  for (const k of los) B.stenen(id, { [k]: JSON.parse(fs.readFileSync(path.join(eigen, k + '.json'), 'utf8')) });
  // Gedeelde onderdelen die het boek gebruikt; de lezer laadt ze voor het boek zelf.
  const tekst = vormen ? fs.readFileSync(js, 'utf8') : '', delen = DELEN.filter(d => new RegExp('(\\bB|boek3d\\))\\.' + (d === 'profielen' ? 'staal' : d) + '\\b').test(tekst));
  const namen = B.lijst(id), uit = {};
  // In de volgorde van het boek.
  for (const file of Object.keys(figures).sort((a, b) => a.slice(0, 4).localeCompare(b.slice(0, 4)) || (parseInt(a.slice(5), 10) || 0) - (parseInt(b.slice(5), 10) || 0) || a.localeCompare(b))) {
    const n = file.replace(/\.\w+$/, '');
    if (namen.includes(n)) uit[file] = B.naam(id, n);
  }
  const mist = namen.filter(n => !Object.keys(uit).some(k => k.replace(/\.\w+$/, '') === n));
  if (mist.length) throw new Error(id + ': geen tekening bij model ' + mist.join(', '));
  const leeg = Object.keys(uit).filter(k => !uit[k]);
  if (leeg.length) throw new Error(id + ': model zonder naam ' + leeg.join(', '));
  fs.writeFileSync(path.join(map, id + '.json'), JSON.stringify({ vormen, ...(delen.length ? { delen } : {}), stenen, ...(los.length ? { los } : {}), figuren: uit }, null, 1) + '\n');
  totaal += Object.keys(uit).length; if (namen.length) console.log(id, namen.length);
}
console.log(totaal + ' modellen');
