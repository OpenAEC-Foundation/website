// Te koop en te huur: links naar het aanbod op andere sites, per straat. Het aanbod zelf staat niet in dit model: funda heeft geen open koppeling en staat overnemen
// niet toe. Zo schrijft funda een straat (gekeken op 1-1-2027): kleine letters, puntjes weg, en al het andere dat geen letter of cijfer is wordt een streepje.
export const pad = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f.]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
export const funda = (soort, plaats = 'Dordrecht', straat = '') => `https://www.funda.nl/zoeken/${soort}?selected_area=${encodeURIComponent(JSON.stringify([pad(plaats) + (straat ? '/straat-' + pad(straat) : '')]))}`;
export const pararius = (soort, plaats = 'Dordrecht') => `https://www.pararius.nl/${soort}woningen/${pad(plaats)}`;
// de links bij een huis; L zijn de verblijfsobjecten van het pand. Alleen waar iemand woont
export const huisLinks = L => { const u = L.find(q => q.doel.includes('woonfunctie')); if (!u || !u.straat) return []; const p = u.plaats || 'Dordrecht'; return [[`Te koop in de ${u.straat} (funda)`, funda('koop', p, u.straat)], [`Te huur in de ${u.straat} (funda)`, funda('huur', p, u.straat)], [`Koopwoningen in ${p} (Pararius)`, pararius('koop', p)]]; };
