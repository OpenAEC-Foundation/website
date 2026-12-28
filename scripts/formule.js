// Korte schrijfwijze voor de formules in content/formules/. Een symbool is 'teken|naam|eenheid|omschrijving NL|omschrijving EN';
// het voorbeeld is [invoer op volgorde van de symbolen, uitkomst in het boek].
const fs = require('fs'), path = require('path');
const symbool = s => Array.isArray(s) ? s : s.split('|');
function formule(id, p, nr, o, nl, en, tex, uit, sym, reken, vb, let_) {
  sym = sym.map(symbool);
  const uitleg = t => { const i = t.indexOf(' :: '); return i < 0 ? [t, ''] : [t.slice(0, i), t.slice(i + 4)]; };
  const f = { id, p, nr, o, nl: uitleg(nl), en: uitleg(en), tex, uit: uit.split('|'), sym, reken: reken || null };
  if (vb) { if (!reken) throw new Error('Voorbeeld zonder reken: ' + id); if (vb[0].length !== sym.length) throw new Error('Voorbeeld past niet bij de symbolen: ' + id); f.vb = [Object.fromEntries(sym.map((s, i) => [s[1], vb[0][i]])), vb[1]]; }
  if (let_) f.let = let_;
  return f;
}
// Voegt de delen van een groot boek samen (content/formules/<boek>/*.js, elk met onderwerpen en formules).
const boekdelen = map => { const d = fs.readdirSync(map).filter(f => f.endsWith('.js')).sort().map(f => require(path.join(map, f))); return { onderwerpen: Object.assign({}, ...d.map(x => x.onderwerpen)), formules: d.flatMap(x => x.formules) }; };
module.exports = { formule, boekdelen };
