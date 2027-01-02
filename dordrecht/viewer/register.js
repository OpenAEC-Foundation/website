// Wat er in heel Dordrecht staat: adressen, gebruik en monumenten per gebouw, zoeken, en namen van straten, water en gebieden.
// De bestanden komen uit bouw/register.py. Alles wordt pas opgehaald als het nodig is, en er gaat niets naar een andere server.
export const plat = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[’'`.]/g, '').replace(/[\s-]+/g, ' ').trim();
export const THEMA = {
  bouwjaar: { naam: 'Bouwjaar', bron: 'BAG', kleuren: [['voor 1900', '#8f2630'], ['1900 tot 1945', '#d9623b'], ['1945 tot 1965', '#f0b04a'], ['1965 tot 1980', '#e6dc93'], ['1980 tot 2000', '#6db8b0'], ['2000 en later', '#2f6db3'], ['onbekend', '#9a9a9a']] },
  gebruik: { naam: 'Gebruik', bron: 'BAG; bij gemengd gebruik telt de grootste oppervlakte', kleuren: [['geen adres, zoals een schuur', '#bdbdb6'], ['wonen', '#e6c35a'], ['winkel', '#e0406a'], ['kantoor', '#4a7fd6'], ['industrie', '#8a63c2'], ['bijeenkomst', '#f0873a'], ['gezondheidszorg', '#36b3a4'], ['onderwijs', '#2b8a52'], ['sport', '#9ecb45'], ['logies', '#d987c8'], ['overig', '#8a745f']] },
  monument: { naam: 'Monumenten', bron: 'Rijksdienst voor het Cultureel Erfgoed en gemeente Dordrecht', kleuren: [['rijksmonument', '#e07b00'], ['gemeentelijk monument', '#1f8f86'], ['beeldbepalend pand', '#7fa8d9'], ['ander gebouw', '#cfccc4']] },
};
export const klasse = (thema, jaar, b) => thema === 'gebruik' ? b & 31 : thema === 'monument' ? b & 128 ? 0 : b & 64 ? 1 : b & 32 ? 2 : 3 : !jaar ? 6 : jaar < 1900 ? 0 : jaar < 1945 ? 1 : jaar < 1965 ? 2 : jaar < 1980 ? 3 : jaar < 2000 ? 4 : 5;
const kort = h => { const v = parseInt(h.slice(1), 16); return 32768 | (v >> 19 & 31) << 10 | (v >> 11 & 31) << 5 | v >> 3 & 31; }; // 5 bits per kleur, hoogste bit: gebruik deze kleur

// zoeken in straten, adressen, postcodes en namen; geeft hooguit 'n' treffers als { naam, bij, x, y, d }
export const zoekIn = (Z, vraag, n = 8) => {
  const v = plat(vraag); if (v.length < 2) return []; const uit = [], adres = i => { const s = Z.straten[Z.van(i)]; return { naam: `${s.naam} ${Z.nr[i]}`, bij: `${Z.pc[Z.pp[i]]} ${s.plaats}${Z.nieuw.has(i) ? ', nog in aanbouw' : ''}`.trim(), x: Z.x + Z.px[i], y: Z.y + Z.py[i], d: 150, soort: 'adres' }; };
  const p = v.match(/^(\d{4}) ?([a-z]{2})(?: (\w+))?$/); if (p) { const k = Z.pc.indexOf((p[1] + p[2]).toUpperCase()); if (k < 0) return []; for (let i = 0; i < Z.n && uit.length < n; i++) if (Z.pp[i] === k && (!p[3] || plat(Z.nr[i]).startsWith(p[3]))) uit.push(adres(i)); return uit; }
  const m = v.match(/^(.+?) (\d+ ?\w*)$/), naam = m ? m[1] : v, past = q => q === naam ? 0 : q.startsWith(naam) ? 1 : (' ' + q).includes(' ' + naam) ? 2 : naam.length > 3 && q.includes(naam) ? 3 : 9, S = [];
  for (const s of Z.straten) { const w = past(s.plat); if (w < 9) S.push([w, s]); } S.sort((a, b) => a[0] - b[0] || (b[1].plaats === 'Dordrecht') - (a[1].plaats === 'Dordrecht') || b[1].n - a[1].n);
  if (m) { const nr = m[2].replace(' ', ''), T = []; for (const [w, s] of S.slice(0, 12)) for (let i = s.a; i < s.a + s.n; i++) { const q = plat(Z.nr[i]).replace(' ', ''); if (q.startsWith(nr)) T.push([w, q === nr ? 0 : /^\D/.test(q.slice(nr.length)) ? 1 : 2, i]); } T.sort((a, b) => a[1] - b[1] || a[0] - b[0] || a[2] - b[2]); if (T.length) return T.slice(0, n).map(t => adres(t[2])); }
  const N = []; for (const q of Z.namen) { const w = past(q.plat); if (w < 9) N.push([w, q]); } N.sort((a, b) => a[0] - b[0] || b[1].zicht - a[1].zicht);
  const L = [...S.map(([w, s]) => [w, 1, { naam: s.naam, bij: `straat, ${s.plaats}`, x: s.x, y: s.y, d: 420, soort: 'straat' }]), ...N.map(([w, q]) => [w, 0, { naam: q.naam, bij: { plaats: 'wijk of buurt', water: 'water', gebied: 'gebied', brug: 'brug of tunnel', straat: 'straat' }[q.soort], x: q.x, y: q.y, d: Math.min(5000, Math.max(420, q.zicht * .6)), soort: q.soort }])].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const al = new Set(); for (const [, , t] of L) { const k = t.naam + t.bij; if (al.has(k)) continue; al.add(k); uit.push(t); if (uit.length >= n) break; } return uit;
};
// de zoekindex klaarmaken uit zoek.bin en namen.bin
export const maakIndex = (zoek, namen, lees16) => {
  const { kop: k, B } = zoek, Z = { x: k.x, y: k.y, n: k.n, pc: k.pc, nr: k.nr.split(','), nieuw: new Set(k.nieuw), px: lees16(B, k.px, k.n), py: lees16(B, k.py, k.n), pp: lees16(B, k.pp, k.n) };
  Z.straten = k.s.map(([naam, plaats, a], i) => { const e = i + 1 < k.s.length ? k.s[i + 1][2] : k.n, m = a + (e - a >> 1), X = [...Z.px.subarray(a, e)].sort((p, q) => p - q), Y = [...Z.py.subarray(a, e)].sort((p, q) => p - q); // het adres dat het dichtst bij het midden ligt
    let best = m, bd = 1e9; for (let j = a; j < e; j++) { const d = Math.hypot(Z.px[j] - X[X.length >> 1], Z.py[j] - Y[Y.length >> 1]); if (d < bd) { bd = d; best = j; } } return { naam, plaats, plat: plat(naam), a, n: e - a, x: Z.x + Z.px[best], y: Z.y + Z.py[best] }; });
  Z.van = i => { let a = 0, b = Z.straten.length - 1; while (a < b) { const m = a + b + 1 >> 1; if (Z.straten[m].a <= i) a = m; else b = m - 1; } return a; };
  const S = new Set(Z.straten.map(s => s.plat)), al = new Set(); Z.namen = namen.filter(q => { if (q.soort !== 'straat') return true; if (S.has(q.plat) || al.has(q.plat)) return false; al.add(q.plat); return true; });
  return Z;
};

export const maakRegister = ({ haal, map, lees16 }) => {
  const een = f => { let p; return () => p ||= f().catch(e => { p = null; throw e; }); }, pak = n => haal(`${map}stad/${n}.bin?v=304600`), T = new Map();
  const namen = een(async () => (await pak('namen')).kop.n.map(([naam, x, y, soort, zicht, van]) => ({ naam, x, y, soort, zicht, van, plat: plat(naam) })) /* van: beginjaar, null: alleen op de kaart van nu */);
  const index = een(async () => { const [z, n] = await Promise.all([pak('zoek'), namen()]); return maakIndex(z, n, lees16); });
  const panden = een(() => pak('pand'));
  // wat de gemeente van een monument weet: regels als [kop, naam, tekst], op het nummer van het gebouw in de BAG
  const lijst = een(async () => (await pak('erfgoed')).kop.m), erfgoed = async id => ((await lijst().catch(() => null)) || {})[id]?.map(([s, naam, tekst]) => [['Rijksmonument', 'Gemeentelijk monument', 'Beeldbepalend pand'][s], naam, tekst]) || [];
  // adressen en monumenten van een gebouw
  const gebouw = async (tegel, id) => { if (!T.has(tegel)) T.set(tegel, pak('adres/' + tegel).then(r => r.kop).catch(e => { T.delete(tegel); throw e; })); const k = await T.get(tegel); return { adressen: (k.p[id] || []).map(([s, nr, pc, g, m2]) => ({ straat: k.s[s], nr, pc, gebruik: g.map(c => THEMA.gebruik.kleuren[c][0]), m2 })), monumenten: k.m[id] || [] }; };
  // functie die van een gebouw een kleur maakt, voor omgeving.js
  // het adres dat het dichtst bij een plek ligt, of null als er binnen 120 m geen is
  const naast = async (x, y) => { const Z = await index(); let b = -1, bd = 120 * 120; for (let i = 0; i < Z.n; i++) { const a = Z.x + Z.px[i] - x, c = Z.y + Z.py[i] - y, d = a * a + c * c; if (d < bd) { bd = d; b = i; } } return b < 0 ? null : { naam: `${Z.straten[Z.van(b)].naam} ${Z.nr[b]}`, afstand: Math.sqrt(bd) }; };
  const kleur = async thema => { if (!THEMA[thema]) return null; const { kop, B } = await panden(), K = THEMA[thema].kleuren.map(k => kort(k[1])); return { van: (tegel, i, jaar) => { const q = kop.tegels[tegel]; return K[klasse(thema, jaar, q && i < q[1] ? B[q[0] + i] : 0)]; }, kern: Object.keys(kop.tegels).filter(n => n.startsWith('kern_')) }; };
  return { namen, zoek: async (v, n) => zoekIn(await index(), v, n), gebouw, erfgoed, kleur, naast };
};
