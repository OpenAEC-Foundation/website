// Schrijft een model uit een boek als IFCX (IFC5): elk onderdeel is een eigen object met naam, materiaal, kleur en
// vorm. In meters, z omhoog. Alleen begrippen uit de schema's van buildingSMART (ifc, prop) en OpenUSD (usd).
(function (g) {
  'use strict';
  // Kleur per materiaalnummer uit kern.js.
  const VERF = [[.72, .39, .27], [.86, .79, .66], [.80, .74, .64], [.70, .71, .71], [.86, .78, .60], [.70, .52, .33], [.7, .85, .9], [.74, .41, .28], [.80, .77, .70], [.42, .46, .50], [.62, .66, .69], [.78, .40, .24], [.36, .40, .46], [.62, .53, .40], [.96, .95, .91], [.76, .60, .42], [.86, .79, .66], [.87, .72, .45], [.27, .24, .25], [.70, .24, .21], [.38, .60, .45], [.27, .43, .66], [.93, .74, .36], [.80, .62, .28], [.52, .38, .24], [.93, .91, .87], [.19, .19, .21], [.60, .29, .23], [.27, .41, .34], [.86, .70, .44], [.63, .65, .67], [.47, .31, .20], [.88, .75, .54], [.92, .89, .82], [.16, .15, .16], [.67, .30, .20], [.87, .70, .40], [.40, .25, .18], [.53, .66, .75], [.34, .47, .37]];
  // De schema's van buildingSMART en OpenUSD met hun volledige adres, zodat elk programma ze vindt.
  const SCHEMAS = ['@standards.buildingsmart.org/ifc/core/ifc@v5a', '@standards.buildingsmart.org/ifc/core/prop@v5a', '@openusd.org/usd@v1'].map(s => ({ uri: 'https://ifcx.dev/' + s + '.ifcx' }));
  const GLAS = 6, KOPS = 15, HOUT = 5, IFC = 'bsi::ifc::', PROP = IFC + 'prop::';
  const klasse = code => ({ code, uri: 'https://identifier.buildingsmart.org/uri/buildingsmart/ifc/5/class/' + code });
  // Driehoeken als net: hoekpunten die op 0,1 mm samenvallen staan er één keer in.
  function net(m, ids) {
    const s = m.mm / 1000, nr = new Map(), points = [], hoek = [];
    for (const i of ids) { const p = [0, 1, 2].map(j => Math.round(m.pos[3 * i + j] * s * 1e4) / 1e4 + 0), k = p.join(); let n = nr.get(k); if (n === undefined) { nr.set(k, n = points.length); points.push(p); } hoek.push(n); }
    const faceVertexIndices = []; for (let i = 0; i < hoek.length; i += 3) { const [a, b, c] = [hoek[i], hoek[i + 1], hoek[i + 2]]; if (a !== b && b !== c && a !== c) faceVertexIndices.push(a, b, c); }
    return { points, faceVertexIndices };
  }
  // o: {id, titel, bron, en, plaat, naam(nr, materiaal), stof(materiaal)}; plaat: het model heeft de maten van de gedrukte plaat
  function schrijf(m, o) {
    const per = new Map(); for (let i = 0; i < m.mat.length; i += 3) { let k = Math.round(m.mat[i]); if (k === KOPS) k = HOUT; const id = m.nr[i]; if (!per.has(id)) per.set(id, new Map()); const d = per.get(id); if (!d.has(k)) d.set(k, []); d.get(k).push(i, i + 1, i + 2); }
    const teller = {}, delen = {}, data = [], stof = k => ({ [IFC + 'material']: { code: o.stof(k), uri: 'urn:openaec:boeken:materiaal:' + k }, [IFC + 'presentation::diffuseColor']: VERF[k], ...((k === GLAS || k > 18 && k < 23) && { [IFC + 'presentation::opacity']: .4 }) });
    for (const [id, soorten] of per) {
      const vormen = [...soorten].map(([k, ids]) => [k, net(m, ids)]).filter(v => v[1].faceVertexIndices.length); if (!vormen.length) continue;
      const n = o.naam(id, vormen[0][0]), naam = n + ' ' + (teller[n] = (teller[n] || 0) + 1), path = '/onderdeel/' + id, attributes = { [IFC + 'class']: klasse('IfcBuildingElementPart'), [PROP + 'Name']: naam };
      delen[naam] = path;
      if (vormen.length === 1) { const [k, mesh] = vormen[0]; data.push({ path, attributes: { ...attributes, ...stof(k), 'usd::usdgeom::mesh': mesh } }); }
      else { data.push({ path, children: Object.fromEntries(vormen.map(([k]) => [o.stof(k), path + '/' + k])), attributes }); for (const [k, mesh] of vormen) data.push({ path: path + '/' + k, attributes: { ...stof(k), 'usd::usdgeom::mesh': mesh } }); }
    }
    const t = (nl, en) => o.en ? g.boekDuits?.[en] || en : nl; // duits.js: Engels → Duits, alleen op een Duitse pagina
    const status = t('Concept, eerste versie. Nagebouwd naar de tekening in het boek; ', 'Draft, first version. Rebuilt from the drawing in the book; ') + (o.plaat ? t('het model heeft de schaal van de gedrukte plaat, niet de ware grootte', 'the model has the scale of the printed plate, not real size') : t('maten bij benadering', 'dimensions are approximate')) + t('. Bron: ', '. Source: ');
    data.unshift(
      { path: '/project', children: { Model: '/model' }, attributes: { [IFC + 'class']: klasse('IfcProject'), [PROP + 'Name']: o.titel, [PROP + 'Description']: status + o.bron } },
      { path: '/model', children: delen, attributes: { [IFC + 'class']: klasse('IfcElementAssembly'), [PROP + 'Name']: o.titel } });
    return JSON.stringify({ header: { id: o.id, ifcxVersion: 'ifcx_alpha', dataVersion: '0.1.0', author: 'OpenAEC Foundation', timestamp: new Date().toISOString().slice(0, 19) + 'Z' }, imports: SCHEMAS, schemas: {}, data });
  }
  g.boek3dIfcx = { schrijf };
  if (typeof module !== 'undefined') module.exports = g.boek3dIfcx;
})(typeof window !== 'undefined' ? window : globalThis);
