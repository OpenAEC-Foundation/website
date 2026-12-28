// Schrijft de nagetekende figuren van build-boekifccad.py weg als IFCCAD, met een blok per aanzicht.
// Leest op stdin een JSON-lijst van tekeningen; de schrijver zelf staat in shared/boek-ifccad.js.
const fs = require('fs'), path = require('path');
const cad = require(path.join(__dirname, '../shared/boek-ifccad.js'));
const LAAG = { zwaar: ['Contour zwaar', .5], contour: ['Contour', .35], dun: ['Lijn', .18], verborgen: ['Verborgen lijn', .18, [2.4, 1.2]], afbreek: ['Afbreeklijn', .18, [12, 2.8, 1, 2.8]], maatlijn: ['Maatlijn', .13], vlak: ['Gevuld vlak', .13], arcering: ['Arcering', .13], tekst: ['Tekst', .13] };
for (const { uit, id, naam, maat: [W, H], items } of JSON.parse(fs.readFileSync(0, 'utf8'))) {
  const T = new cad.Tekening(id, naam), op = p => [p[0], H - p[1]], lengte = p => p.reduce((s, q, i) => i ? s + Math.hypot(q[0] - p[i - 1][0], q[1] - p[i - 1][1]) : 0, 0);
  const rond = ([c, r, a = 0, w = 2 * Math.PI]) => Array.from({ length: 25 }, (_, i) => [c[0] + r * Math.cos(a + w * i / 24), c[1] + r * Math.sin(a + w * i / 24)]);
  const L = items.map(o => {
    const laag = () => T.laag(...LAAG[o.laag]), spoor = o.vlak ? o.vlak.map(p => [...p, p[0]]) : o.lijn ? [o.dicht ? [...o.lijn, o.lijn[0]] : o.lijn] : o.cirkel || o.boog ? [rond(o.cirkel || o.boog)] : [[o.plek]];
    const zet = () => o.vlak ? T.vlak(laag(), o.vlak, ...(o.vul || [null])) : o.lijn ? T.lijn(laag(), o.lijn, o.dicht) : o.cirkel ? T.cirkel(laag(), ...o.cirkel) : o.boog ? T.boog(laag(), ...o.boog) : T.tekst(laag(), o.plek, o.hoog, o.tekst, true, 1, o.hoek);
    return { zet, spoor: spoor.map(p => p.map(op)), lengte: o.tekst ? 0 : lengte(spoor[0]), arcering: o.laag === 'arcering', lijn: o.lijn?.length === 2 && o.lijn.map(op) };
  });
  cad.samenstel(T, L, W, H, items.filter(o => o.tekst).map(o => [o.tekst, ...op(o.plek)]));
  fs.writeFileSync(uit, T.json([0, 0, W, H]) + '\n');
}
