// Laadt de 3D-modellen van een boek (kern, vormen, stenen en viewer) en knipt de tekening uit de scan.
// Gebruikt door de lezer en door de pagina met alle modellen.
(function () {
  'use strict';
  const root = '/data/leesboeken/', klaar = new Map(), bladen = new Map();
  const get = async url => { const r = await fetch(url); if (!r.ok) throw Error(url + ' ' + r.status); return r.json(); };
  const eens = (map, key, maak) => { if (!map.has(key)) map.set(key, maak().catch(e => { map.delete(key); throw e; })); return map.get(key); };
  const script = (naam, v) => eens(klaar, naam, () => new Promise((ok, fout) => { const s = document.createElement('script'); s.src = '/shared/boek3d/' + naam + '.js?v=' + v; s.onload = ok; s.onerror = () => { s.remove(); fout(Error(naam)); }; document.head.append(s); }));
  // De 2D-tekening van een model: pas laden als iemand erom vraagt.
  let versie = '';
  const tekening = () => Promise.all([script('aanzicht', versie), window.boekIfccad || script('../boek-ifccad', versie)]);
  const ifcx = () => script('ifcx', versie);
  const lijst = (id, v) => eens(klaar, 'lijst ' + id, () => get(root + '3d/' + id + '.json?v=' + v));
  const laad = (id, v) => eens(klaar, 'boek ' + id, async () => {
    versie = v;
    const l = await lijst(id, v); await script('kern', v);
    await Promise.all([script('viewer', v), ...(l.delen || []).map(d => script(d, v)), l.stenen && get(root + '3d/' + id + '-stenen.json?v=' + v).then(d => boek3d.stenen(id, d))]);
    if (l.vormen) await script(id, v);
    return l;
  });
  // Een tekening uit `los` heeft een eigen bestand; dat komt pas binnen als het model opengaat.
  const boek = async (id, v, file) => {
    const l = await laad(id, v), k = file && file.replace(/\.\w+$/, '');
    if (l.los && l.los.includes(k)) await eens(klaar, 'model ' + id + k, () => get(root + '3d/' + id + '/' + k + '.json?v=' + v).then(d => boek3d.stenen(id, { [k]: d })));
    return l;
  };
  async function scan(id, file, v) {
    const p = file.slice(0, 4), map = root + 'bladen/' + id + '/' + p, d = await eens(bladen, id + p, () => get(map + '.json?v=' + v));
    const img = new Image(); img.src = map + '.webp?v=' + v; await img.decode();
    const [, x, y, w, h] = d.f.find(f => f[0] === file), c = document.createElement('canvas'), g = c.getContext('2d');
    c.width = Math.ceil(w); c.height = Math.ceil(h); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(img, d.b[0] - x, d.b[1] - y);
    return c.toDataURL();
  }
  // Vertaalde titels: data/leesboeken/vertaling/titels.en.json, voor de platen van Gugel een eigen bestand; op de Nederlandse titel. 'Plaat V · 6 · Deuren' wordt 'Plate V · 6 · Doors'.
  // Op een Duitse pagina (duits.js) eerst de Duitse lijst; wat daar niet in staat, blijft Engels.
  const titels = async (id, v) => {
    const f = id === 'gugel-platen' ? id : 'titels', lijsten = await Promise.all([...(window.boekDuits ? [['de', 'Tafel ']] : []), ['en', 'Plate ']].map(async ([taal, plaat]) => [await eens(klaar, 'titels ' + f + taal, () => get(root + 'vertaling/' + f + '.' + taal + '.json?v=' + v)).catch(() => ({})), plaat]));
    return s => { const d = String(s || '').split(' · '), k = d.pop(); for (const [l, plaat] of lijsten) { if (l[s]) return l[s]; if (l[k]) return [...d.map(x => x.replace(/^Plaat /, plaat)), l[k]].join(' · '); } return s; };
  };
  window.boek3dLaden = { titels, lijst, boek, scan, tekening, ifcx, versie: () => versie };
})();
