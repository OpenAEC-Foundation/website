// Maakt van een nagebouwd boek een EPUB 3, in de browser: doorlopende tekst met hoofdstukken,
// de tekeningen uit de scan, werkende figuurverwijzingen en de bladzijnummers van het gedrukte boek.
(function (root) {
  'use strict';
  const XML = '<?xml version="1.0" encoding="utf-8"?>\n';
  // Stuurtekens uit de tekstherkenning zijn in XML niet toegestaan.
  const esc = s => String(s).replace(/[^\t\n\r\x20-\uD7FF\uE000-\uFFFD\u{10000}-\u{10FFFF}]/gu, '')
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const html = (title, body, extra = '') => XML + '<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="nl" xml:lang="nl">\n<head><title>' + esc(title) + '</title><link rel="stylesheet" type="text/css" href="boek.css"/></head>\n<body' + extra + '>\n' + body + '\n</body>\n</html>\n';
  const CSS = `body{font-family:Georgia,serif;line-height:1.5;margin:0 5%}
h1,h2{font-weight:normal;line-height:1.2;text-align:left;page-break-after:avoid;break-after:avoid}
h1{font-size:1.7em;margin:2em 0 1em}h2{font-size:1.2em;font-style:italic;margin:1.6em 0 .6em}
p{margin:0;text-indent:1.2em}h1+p,h2+p,figure+p{text-indent:0}
figure{margin:1.2em 0;text-align:center;page-break-inside:avoid;break-inside:avoid}
figure img{max-width:100%;max-height:85vh}
figcaption{font-size:.82em;line-height:1.35;margin-top:.4em}
p.noot{font-size:.85em;margin:.6em 0 .6em 1.2em;text-indent:0}
.omslag{margin:0;text-align:center}.omslag img{max-width:100%;height:auto}
.titel{text-align:center}.titel h1{text-align:center;margin-top:20%}.titel p{text-indent:0;margin:.6em 0}
`;

  // ---- ZIP zonder compressie; 'mimetype' moet vooraan en onverpakt staan ----
  const TABLE = Uint32Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  function crc(bytes) { let c = 0xFFFFFFFF; for (const b of bytes) c = TABLE[(c ^ b) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }
  function zip(files) {
    const enc = new TextEncoder(), parts = [], central = [];
    let at = 0, size = 0;
    for (const [name, content] of files) {
      const data = typeof content === 'string' ? enc.encode(content) : content, label = enc.encode(name), sum = crc(data);
      const head = (sig, bytes) => { const v = new DataView(new ArrayBuffer(bytes)); v.setUint32(0, sig, true); return v; };
      const common = (v, o) => { v.setUint16(o, 20, true); v.setUint16(o + 2, 0x0800, true); v.setUint16(o + 8, 0x21, true); v.setUint32(o + 10, sum, true); v.setUint32(o + 14, data.length, true); v.setUint32(o + 18, data.length, true); v.setUint16(o + 22, label.length, true); };
      const local = head(0x04034b50, 30); common(local, 4);
      const entry = head(0x02014b50, 46); entry.setUint16(4, 20, true); common(entry, 6); entry.setUint32(42, at, true);
      parts.push(new Uint8Array(local.buffer), label, data);
      central.push(new Uint8Array(entry.buffer), label);
      at += 30 + label.length + data.length; size += 46 + label.length;
    }
    const end = new DataView(new ArrayBuffer(22));
    end.setUint32(0, 0x06054b50, true); end.setUint16(8, files.length, true); end.setUint16(10, files.length, true); end.setUint32(12, size, true); end.setUint32(16, at, true);
    return [...parts, ...central, new Uint8Array(end.buffer)];
  }

  // ---- Van bladen naar hoofdstukken ----
  const kaal = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
  function chapters(edition, setting) {
    const pages = edition.pages, starts = new Map();
    for (const [i, title, level] of edition.toc) { if (!starts.has(i)) starts.set(i, []); starts.get(i).push([title.replace(/\s+/g, ' ').trim(), level]); }
    const list = [];
    let chapter = null, serial = 0;
    for (let i = edition.start; i < pages.length; i++) {
      const p = pages[i], blocks = setting.pages[p.id] || [], heads = starts.get(i) || [];
      const main = heads.find(h => !h[1]);
      if (main || !chapter) { chapter = { title: main ? main[0] : 'Boek', blocks: [] }; list.push(chapter); }
      const subs = heads.filter(h => h[1]);
      if (p.folio) chapter.blocks.push({ kind: 'page', folio: p.folio });
      for (const [kind, a, b] of blocks) {
        if (kind === 'f') { chapter.blocks.push({ kind: 'figure', file: a, caption: b || '' }); continue; }
        if (kind === 'h' || a.length < 90) {
          const key = kaal(a);
          // De titel van het hoofdstuk staat er al boven; 'EERSTE HOOFDSTUK.' ook.
          if (main && (key === kaal(main[0]) || /hoofdstuk$/.test(key))) continue;
          const k = subs.findIndex(s => { const t = kaal(s[0]); return key && (t === key || t.replace(/^\d+/, '') === key.replace(/^\d+/, '')); });
          if (k >= 0) { chapter.blocks.push({ kind: 'section', title: subs.splice(k, 1)[0][0], id: 's' + (++serial) }); continue; }
        }
        chapter.blocks.push({ kind: kind === 'h' ? 'head' : kind === 'n' ? 'note' : 'text', text: a });
      }
      // Een paragraaf waarvan de kop niet herkend is, begint bovenaan haar blad.
      if (subs.length) {
        let from = chapter.blocks.length; while (from && chapter.blocks[from - 1].kind !== 'page') from--;
        chapter.blocks.splice(from, 0, ...subs.map(s => ({ kind: 'section', title: s[0], id: 's' + (++serial) })));
      }
    }
    // Een alinea die over de bladrand doorloopt wordt weer één alinea, met het bladnummer erin.
    for (const c of list) {
      const out = [];
      for (const b of c.blocks) {
        if (b.kind === 'text') {
          let k = out.length - 1; const between = [];
          while (k >= 0 && ['page', 'figure', 'note'].includes(out[k].kind)) between.unshift(out[k--]);
          const last = out[k];
          if (between.some(x => x.kind === 'page') && last?.kind === 'text' && !/[.:;!?]["'”’)]*\s*$/.test(last.runs.at(-1)) && /^[a-zà-ÿ(]/.test(b.text)) {
            const folio = between.find(x => x.kind === 'page');
            const cut = /[a-zà-ÿ]-$/.test(last.runs.at(-1));
            if (cut) last.runs.push(last.runs.pop().slice(0, -1)); else last.runs.push(last.runs.pop() + ' ');
            last.runs.push(folio, b.text);
            out.splice(out.indexOf(folio), 1);
            continue;
          }
          out.push({ kind: 'text', runs: [b.text] });
        } else out.push(b);
      }
      c.blocks = out;
    }
    return list;
  }

  const image = file => 'beeld/' + file.replace(/\.\w+$/, '') + '.jpg';
  const anchorOf = file => 'f-' + file.replace(/\.\w+$/, '');
  // Alle bestanden van het boek, behalve de beelden zelf.
  function compose(edition, setting, meta, stamp) {
    const list = chapters(edition, setting), where = new Map(), numbers = new Map(), seen = new Set();
    list.forEach((c, n) => { c.file = 'h' + String(n + 1).padStart(2, '0') + '.xhtml'; for (const b of c.blocks) if (b.kind === 'figure') where.set(b.file, c.file); });
    for (const [file, [, nums]] of Object.entries(setting.figures)) if (where.has(file)) for (const n of nums) if (!numbers.has(n)) numbers.set(n, file);
    const find = n => numbers.get(n) || numbers.get(n.replace(/[a-z]$/, '')) || numbers.get(n + 'a');
    const linked = text => {
      let out = '', at = 0, elsewhere = false;
      for (const m of text.matchAll(/\bDeel\s+[IVXl\d]+|\bfigg?\.\s*(\d{1,3}\s?[a-z]?)\b/gi)) {
        if (!m[1]) { elsewhere = true; continue; }
        const file = !(elsewhere && m.index - at < 400 && /Deel\s+[IVXl\d]+[^.]{0,12}$/i.test(text.slice(0, m.index))) && find(m[1].toLowerCase().replace(/\s/g, ''));
        if (!file) continue;
        out += esc(text.slice(at, m.index)) + '<a href="' + where.get(file) + '#' + anchorOf(file) + '">' + esc(m[0]) + '</a>';
        at = m.index + m[0].length;
      }
      return out + esc(text.slice(at));
    };
    const pageList = [];
    const mark = (b, c) => {
      const id = 'b' + b.folio;
      if (seen.has(id)) return '';
      seen.add(id); pageList.push([c.file, id, b.folio]);
      return '<span epub:type="pagebreak" role="doc-pagebreak" id="' + id + '" aria-label="' + b.folio + '"></span>';
    };
    const figures = [], nav = [];
    const texts = list.map(c => {
      const subs = [];
      const body = c.blocks.map(b => {
        if (b.kind === 'page') { const m = mark(b, c); return m && '<div>' + m + '</div>'; }
        if (b.kind === 'section') { subs.push([b.id, b.title]); return '<h2 id="' + b.id + '">' + esc(b.title) + '</h2>'; }
        if (b.kind === 'head') return '<h2>' + esc(b.text) + '</h2>';
        if (b.kind === 'note') return '<p class="noot">' + linked(b.text) + '</p>';
        if (b.kind === 'figure') {
          figures.push(b.file);
          const label = b.caption || (setting.figures[b.file]?.[1].length ? 'Fig. ' + setting.figures[b.file][1].join(', ') : '');
          return '<figure id="' + anchorOf(b.file) + '"><img src="' + image(b.file) + '" alt="' + esc(label || 'Tekening') + '"/>' + (label ? '<figcaption>' + esc(label) + '</figcaption>' : '') + '</figure>';
        }
        return '<p>' + b.runs.map(r => typeof r === 'string' ? linked(r) : mark(r, c)).join('') + '</p>';
      }).filter(Boolean).join('\n');
      nav.push([c.file, c.title, subs]);
      return [c.file, html(c.title, '<h1>' + esc(c.title) + '</h1>\n' + body)];
    });
    const id = 'https://open-aec.com/academy/bibliotheek/' + edition.id + '/';
    const title = html(meta.title, '<h1>' + esc(meta.title) + '</h1>\n<p>' + esc(meta.desc) + '</p>\n<p>' + esc(meta.author) + '</p>\n<p>Digitale uitgave van de OpenAEC Foundation, naar de gescande druk. De tekst komt uit tekstherkenning: controleer maten en formules aan de hand van de scan.</p>\n<p><a href="' + id + '">' + id + '</a></p>', ' class="titel"');
    const cover = html(meta.title, '<div class="omslag" epub:type="cover"><img src="omslag.jpg" alt="' + esc('Omslag van ' + meta.title) + '"/></div>');
    const toc = html('Inhoud', '<nav epub:type="toc" id="toc"><h1>Inhoud</h1><ol>\n' + nav.map(([f, t, subs]) => '<li><a href="' + f + '">' + esc(t) + '</a>' + (subs.length ? '<ol>' + subs.map(([s, n]) => '<li><a href="' + f + '#' + s + '">' + esc(n) + '</a></li>').join('') + '</ol>' : '') + '</li>').join('\n') + '\n</ol></nav>\n' +
      (pageList.length ? '<nav epub:type="page-list" hidden="hidden"><ol>' + pageList.map(([f, a, n]) => '<li><a href="' + f + '#' + a + '">' + n + '</a></li>').join('') + '</ol></nav>' : ''));
    const items = [['omslagblad', 'omslag.xhtml'], ['titel', 'titel.xhtml'], ['inhoud', 'inhoud.xhtml', ' properties="nav"'], ...texts.map(([f]) => [f.slice(0, 3), f])];
    const opf = XML + '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id" xml:lang="nl">\n<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n<dc:identifier id="id">' + id + '</dc:identifier>\n<dc:title>' + esc(meta.title + ': ' + meta.desc.replace(/\.$/, '')) + '</dc:title>\n<dc:creator>' + esc(meta.author) + '</dc:creator>\n<dc:publisher>OpenAEC Foundation</dc:publisher>\n<dc:language>nl</dc:language>\n<meta property="dcterms:modified">' + stamp + '</meta>\n<meta name="cover" content="omslagbeeld"/>\n</metadata>\n<manifest>\n' +
      items.map(([k, f, x = '']) => '<item id="' + k + '" href="' + f + '" media-type="application/xhtml+xml"' + x + '/>').join('\n') + '\n<item id="css" href="boek.css" media-type="text/css"/>\n<item id="omslagbeeld" href="omslag.jpg" media-type="image/jpeg" properties="cover-image"/>\n' +
      figures.map((f, n) => '<item id="beeld' + (n + 1) + '" href="' + image(f) + '" media-type="image/jpeg"/>').join('\n') + '\n</manifest>\n<spine>\n' + items.map(([k]) => '<itemref idref="' + k + '"/>').join('\n') + '\n</spine>\n</package>\n';
    return {
      figures,
      files: [['mimetype', 'application/epub+zip'], ['META-INF/container.xml', XML + '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/boek.opf" media-type="application/oebps-package+xml"/></rootfiles></container>\n'],
        ['OEBPS/boek.opf', opf], ['OEBPS/boek.css', CSS], ['OEBPS/omslag.xhtml', cover], ['OEBPS/titel.xhtml', title], ['OEBPS/inhoud.xhtml', toc], ...texts.map(([f, t]) => ['OEBPS/' + f, t])]
    };
  }

  async function make(id, version, progress = () => {}) {
    const stamp = '?v=' + version, base = '/data/leesboeken/';
    const get = async (url, as = 'json') => { const r = await fetch(url); if (!r.ok) throw Error(url + ' ' + r.status); return r[as](); };
    const [catalog, edition, setting, cover] = await Promise.all([get('/data/boeken.json' + stamp), get(base + id + '.json' + stamp), get(base + 'opmaak/' + id + '.json' + stamp), get('/academy/bibliotheek/omslag/' + id + '.jpg' + stamp, 'arrayBuffer')]);
    for (const p of edition.pages) if (setting.folio?.[p.id]) p.folio = setting.folio[p.id];
    const book = compose(edition, setting, catalog.books.find(b => b.id === id).nl, new Date().toISOString().replace(/\.\d+Z$/, 'Z'));
    const byPage = new Map();
    for (const f of book.figures) { const p = f.slice(0, 4); if (!byPage.has(p)) byPage.set(p, []); byPage.get(p).push(f); }
    const pictures = new Map(), queue = [...byPage];
    let done = 0;
    const work = async () => {
      for (let job; (job = queue.shift());) {
        const [pid, files] = job;
        const [data, blob] = await Promise.all([get(base + 'bladen/' + id + '/' + pid + '.json' + stamp), get(base + 'bladen/' + id + '/' + pid + '.webp' + stamp, 'blob')]);
        const ground = await createImageBitmap(blob);
        for (const file of files) {
          const spot = data.f.find(f => f[0] === file);
          const [, x, y, w, h] = spot || [file, 0, 0, 1, 1];
          const c = document.createElement('canvas'); c.width = Math.ceil(w); c.height = Math.ceil(h);
          const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(ground, data.b[0] - x, data.b[1] - y);
          const jpg = await new Promise(ok => c.toBlob(ok, 'image/jpeg', .85));
          pictures.set(file, new Uint8Array(await jpg.arrayBuffer()));
        }
        ground.close();
        progress(++done / byPage.size);
      }
    };
    await Promise.all(Array.from({ length: 6 }, work));
    return new Blob(zip([...book.files, ['OEBPS/omslag.jpg', new Uint8Array(cover)], ...book.figures.map(f => ['OEBPS/' + image(f), pictures.get(f)])]), { type: 'application/epub+zip' });
  }

  // Knoppen: <button data-epub="wattjes-7" data-version="…" data-busy="EPUB maken" data-fail="…">
  function bind(scope) {
    for (const b of scope.querySelectorAll('[data-epub]')) {
      if (b.dataset.bound) continue;
      b.dataset.bound = '1';
      b.addEventListener('click', async () => {
        const label = b.textContent;
        b.disabled = true;
        try {
          const blob = await make(b.dataset.epub, b.dataset.version, part => { b.textContent = b.dataset.busy + ' ' + Math.round(part * 100) + '%'; });
          const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = b.dataset.epub + '.epub'; a.click();
          setTimeout(() => URL.revokeObjectURL(a.href), 60000);
          b.textContent = label;
        } catch { b.textContent = b.dataset.fail; }
        b.disabled = false;
      });
    }
  }
  if (typeof module === 'object') module.exports = { chapters, compose, zip };
  else { root.boekEpub = { make, bind }; if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => bind(document)); else bind(document); }
})(typeof window === 'undefined' ? globalThis : window);
