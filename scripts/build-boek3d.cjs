// Schrijft welke tekeningen van Wattjes deel VII een 3D-model hebben (bestand -> naam) voor de boekenlezer.
// De modellen zelf staan als vormen in shared/gewelf-vormen.js.
const fs = require('fs');
const path = require('path');
const root = path.join(__dirname, '..');
const vormen = require('../shared/gewelf-vormen.js');
const { figures } = JSON.parse(fs.readFileSync(path.join(root, 'data/leesboeken/opmaak/wattjes-7.json'), 'utf8'));
const uit = {};
// In de volgorde van het boek.
for (const file of Object.keys(figures).sort((a, b) => a.slice(0, 4).localeCompare(b.slice(0, 4)) || parseInt(a.slice(5), 10) - parseInt(b.slice(5), 10))) {
  const id = file.replace(/\.\w+$/, '');
  if (vormen.lijst.includes(id)) uit[file] = vormen.naam(id);
}
const mist = vormen.lijst.filter(id => !uit[id + '.svg']);
if (mist.length) throw new Error('Geen tekening bij model: ' + mist.join(', '));
const doel = path.join(root, 'data/leesboeken/3d/wattjes-7.json');
fs.mkdirSync(path.dirname(doel), { recursive: true });
fs.writeFileSync(doel, JSON.stringify(uit, null, 1) + '\n');
console.log(Object.keys(uit).length + ' modellen');
