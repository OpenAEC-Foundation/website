/**
 * Leest de korte cursussen. Per cursus: code: [adres, linksleutels, regels]. Elke regel is een onderdeel:
 * doel nl|en, u kop nl|en|tekst nl|en, v voorbeeld (eerste regel = situatie) nl|en,
 * o opdracht nl|en, q vraag nl|en|antwoord nl|en, m meetpunt nl|en.
 */
function lees(raw) {
  const cursussen = {};
  for (const [code, [slug, links, text]] of Object.entries(raw)) {
    const c = { slug, uitleg: [], voorbeeld: [], vragen: [], links: links.split(' ') };
    for (const line of text.trim().split('\n')) {
      const at = line.indexOf(' ');
      const key = line.slice(0, at);
      const p = line.slice(at + 1).split('|');
      if (p.length !== (key === 'u' || key === 'q' ? 4 : 2) || p.some((x) => !x.trim())) throw new Error(`Regel klopt niet (${code}): ${line}`);
      if (key === 'u') c.uitleg.push([[p[0], p[1]], [p[2], p[3]]]);
      else if (key === 'q') c.vragen.push([[p[0], p[1]], [p[2], p[3]]]);
      else if (key === 'v') c.voorbeeld.push(p);
      else if (key === 'doel') c.doel = p;
      else if (key === 'o') c.opdracht = p;
      else if (key === 'm') c.meet = p;
      else throw new Error(`Onbekend onderdeel (${code}): ${key}`);
    }
    if (!c.doel || !c.opdracht || !c.meet || c.uitleg.length < 4 || c.voorbeeld.length < 3 || c.vragen.length < 3) throw new Error(`Cursus niet compleet: ${code}`);
    cursussen[code] = c;
  }
  return cursussen;
}
module.exports = { lees };
