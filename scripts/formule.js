// Korte schrijfwijze voor de formules in content/formules/. Een symbool is 'teken|naam|eenheid|omschrijving NL|omschrijving EN';
// het voorbeeld is [invoer op volgorde van de symbolen, uitkomst in het boek].
const symbool = s => Array.isArray(s) ? s : s.split('|');
function formule(id, p, nr, o, nl, en, tex, uit, sym, reken, vb, let_) {
  sym = sym.map(symbool);
  const uitleg = t => { const i = t.indexOf(' :: '); return i < 0 ? [t, ''] : [t.slice(0, i), t.slice(i + 4)]; };
  const f = { id, p, nr, o, nl: uitleg(nl), en: uitleg(en), tex, uit: uit.split('|'), sym, reken };
  if (vb) { if (vb[0].length !== sym.length) throw new Error('Voorbeeld past niet bij de symbolen: ' + id); f.vb = [Object.fromEntries(sym.map((s, i) => [s[1], vb[0][i]])), vb[1]]; }
  if (let_) f.let = let_;
  return f;
}
module.exports = { formule };
