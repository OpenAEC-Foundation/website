// Maakt een klein plaatje van elk 3D-model voor de pagina met alle modellen.
//   node scripts/build-boek3d-beelden.cjs [boek ...] [--alles] [--deze=<tekening>,<tekening>]     (heeft playwright nodig)
// Draai na scripts/build-boek3d.cjs. Zonder --alles alleen de plaatjes die nog ontbreken.
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const root = path.join(__dirname, '..'), map = path.join(root, 'data/leesboeken/3d'), alles = process.argv.includes('--alles'), kies = process.argv.slice(2).filter(a => !a.startsWith('--')), deze = (process.argv.find(a => a.startsWith('--deze=')) || '').slice(7).split(',').filter(Boolean);
(async () => {
  const br = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--force_high_performance_gpu'] }); let n = 0, weg = 0;
  for (const f of fs.readdirSync(map).filter(f => /\.json$/.test(f) && !/-stenen/.test(f))) {
    const id = f.slice(0, -5), l = JSON.parse(fs.readFileSync(path.join(map, f), 'utf8')), uit = path.join(map, 'beeld', id), namen = Object.keys(l.figuren).map(k => k.replace(/\.\w+$/, ''));
    if (!namen.length || kies.length && !kies.includes(id)) continue;
    fs.mkdirSync(uit, { recursive: true });
    for (const oud of fs.readdirSync(uit)) if (!namen.includes(oud.slice(0, -5))) { fs.unlinkSync(path.join(uit, oud)); weg++; }
    const doe = namen.filter(k => alles || deze.includes(k) || !fs.existsSync(path.join(uit, k + '.webp'))); if (!doe.length) continue;
    // Zes keer zo groot tekenen en dan verkleinen: een randlijn is altijd een beeldpunt dik en zou een plaat vol huizen anders zwart maken.
    const p = await br.newPage(); await p.setContent('<canvas style="width:1800px;height:1380px"></canvas><canvas width="300" height="230"></canvas>');
    for (const s of ['kern', ...(l.delen || []), l.vormen && id, 'viewer']) if (s) await p.addScriptTag({ path: path.join(root, 'shared/boek3d', s + '.js') });
    if (l.stenen) await p.evaluate(([b, d]) => boek3d.stenen(b, d), [id, JSON.parse(fs.readFileSync(path.join(map, id + '-stenen.json'), 'utf8'))]);
    for (const k of doe) {
      if (l.los && l.los.includes(k)) await p.evaluate(([b, k, d]) => boek3d.stenen(b, { [k]: d }), [id, k, JSON.parse(fs.readFileSync(path.join(map, id, k + '.json'), 'utf8'))]);
      const url = await p.evaluate(([b, k]) => { const [a, c] = document.querySelectorAll('canvas'); window.kijk ??= boek3dViewer.kijker(a); kijk.laad(boek3d.bouw(b, k)); kijk.nu(); const g = c.getContext('2d'); g.fillStyle = '#f6f1e4'; g.fillRect(0, 0, 300, 230); g.imageSmoothingQuality = 'high'; g.drawImage(a, 0, 0, 300, 230); return c.toDataURL('image/webp', .8); }, [id, k]);
      fs.writeFileSync(path.join(uit, k + '.webp'), Buffer.from(url.split(',')[1], 'base64')); n++;
    }
    await p.close();
  }
  await br.close(); console.log(n + ' beelden gemaakt, ' + weg + ' verwijderd');
})();
