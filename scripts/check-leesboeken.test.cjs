'use strict';

const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { createHash } = require('node:crypto');
const catalog = require('../data/boeken.json');
const tree = require('../data/open-books-tree.json');
const files = new Set(tree.files.map(([file])=>file));
const base = path.resolve(__dirname, '..');
const html = dir => fs.readFileSync(path.join(base,dir,'index.html'),'utf8');
const asset = file => assert.ok(fs.statSync(path.join(base,file)).size>0,file);
const edition = id => require('../data/leesboeken/'+id+'.json');

test('Alle bronbeelden zijn precies eenmaal in de catalogus opgenomen',()=>{
  assert.equal(catalog.sha,tree.sha);
  assert.equal(catalog.books.length,24);
  assert.equal(new Set(catalog.books.map(b=>b.id)).size,24);
  const used = new Set();
  for(const book of catalog.books){
    assert.equal(book.pages,book.files.length);
    asset(book.cover.src);
    if(book.local)assert.ok(files.has(book.folder));
    for(const name of book.files){
      const file = book.local ? book.local+name : book.sources?.[name] || book.folder+'/'+name;
      if(book.local)asset(file);
      else assert.ok(files.has(file),file);
      assert.ok(!used.has(file),file);
      used.add(file);
    }
  }
  for(const f of files){
    if(catalog.books.some(b=>f.startsWith(b.folder+'/'))&&/\.(jpe?g|png|webp|gif)$/i.test(f))assert.ok(used.has(f),f);
  }
  assert.equal(used.size,catalog.totalPages);
  assert.equal(used.size,5347);
  assert.equal(catalog.books.reduce((n,b)=>n+edition(b.id).pages.length,0),8404);
});

for (const b of catalog.books) test(b.id+' • leesvolgorde, uitsneden, inhoud en afbeeldingen',()=>{
  const {id,start,pages,toc,signature,cad}=edition(b.id);
  assert.equal(id,b.id);
  assert.equal(signature,createHash('sha256').update(JSON.stringify(b.files)).digest('hex'));
  assert.ok(pages[start] && toc.length && cad);
  assert.equal(new Set(pages.map(p=>p.id)).size,pages.length);
  asset('data/leesboeken/vignet/'+id+'.png');
  let scan=0, last;
  for(const p of pages){
    assert.match(p.id,/^\d{3}[LR]$/);
    assert.equal(typeof p.text,'string');
    if(scan===p.scan){
      assert.equal(last.id.slice(-1),'L');
      assert.equal(p.id,last.id.slice(0,-1)+'R');
    }else assert.equal(p.scan,scan+1,p.id);
    scan=p.scan;
    last=p;
    if(p.box){
      const [x,y,r,d]=p.box, [w,h]=p.size;
      assert.ok(0<=x&&x<r&&r<=w&&0<=y&&y<d&&d<=h,p.id);
    }
    for(const file of p.figures||[])asset('data/leesboeken/figuren/'+file);
    if(p.plate)asset('data/leesboeken/figuren/10-'+p.plate+'.svg');
  }
  assert.equal(scan,b.pages);
  let prev=-1;
  for(const [index,title,level] of toc){
    assert.ok(pages[index]&&index>=prev&&title.trim()&&[0,1].includes(level),title);
    prev=index;
  }
});

test('Wattjes deel I bevat de aparte afbeeldingen van hoofdstuk I en II',()=>{
  const ed=edition('wattjes-1');
  const chapter=ed.pages.filter(p=>p.folio>=34&&p.folio<83);
  assert.equal(chapter.length,49);
  assert.deepEqual(ed.toc.filter(row=>row[2]).slice(0,2).map(row=>row[1]),['§ 1  Het matenplan','§ 2  Halfsteensverband']);
  const figs=chapter.flatMap(p=>p.figures||[]);
  assert.equal(new Set(figs).size,150);
  assert.equal(figs.filter(f=>f.endsWith('.svg')).length,143);
  assert.equal(ed.pages.filter(p=>p.folio<34).flatMap(p=>p.figures||[]).length,37);
  assert.equal(chapter[0].scan,28);
  assert.deepEqual(chapter[1].figures,['53a.svg']);
});

for(let volume=1;volume<=10;volume++)test('Wattjes '+volume+' • nagebouwde bladen: tekst, ondergrond en tekeningen',()=>{
  const id='wattjes-'+volume, dir='data/leesboeken/figuren/'+id+'/';
  const set=require('../data/leesboeken/opmaak/'+id+'.json'), {pages,toc}=edition(id);
  assert.equal(set.id,id);
  assert.deepEqual(Object.keys(set.pages).sort(),pages.map(p=>p.id).sort());
  const placed=[];
  for(const [page,blocks] of Object.entries(set.pages))for(const [kind,...rest] of blocks){
    assert.ok(['h','p','n','f'].includes(kind),page);
    if(kind==='f')placed.push(rest[0]);
    else assert.ok(rest[0].trim(),page);
  }
  assert.equal(new Set(placed).size,placed.length);
  const known=Object.keys(set.figures);
  assert.deepEqual(placed.sort(),[...known].sort());
  // Een foto blijft scan; elke tekening die klaar is heeft een vectorbestand.
  for(const file of set.vectors||[])assert.ok(known.includes(file)&&fs.readFileSync(path.join(base,dir,file),'utf8').trimEnd().endsWith('</svg>'),file);
  for(const file of set.ifccad||[])assert.ok(set.vectors.includes(file)&&JSON.parse(fs.readFileSync(path.join(base,dir,file.replace(/svg$/,'ifccad')),'utf8')).data.length>5,file);
  for(const [file,[[w,h]]] of Object.entries(set.figures))assert.ok(w>0&&h>0,file);
  assert.ok(set.sizes[set.cover],'band '+set.cover);
  // Elk blad heeft zijn woorden, ondergrond en figuren binnen het papier.
  const sheets='data/leesboeken/bladen/'+id+'/', files=new Set(fs.readdirSync(path.join(base,sheets))), found=[];
  let words=0, sure=0;
  for(const [page,size] of Object.entries(set.sizes)){
    assert.ok(files.delete(page+'.json'),page);
    const {s,t,b,f}=JSON.parse(fs.readFileSync(path.join(base,sheets+page+'.json'),'utf8'));
    assert.deepEqual(s,size,page);
    if(b)assert.ok(files.delete(page+'.webp'),page+' ondergrond');
    for(const [,korps,,row] of t){
      assert.ok(korps>5&&korps<90,page+' korps '+korps);
      for(const [x,width,word,style] of row){
        assert.ok(word&&width>0&&x>-40&&x<s[0]+40,page+' '+word);
        words++;if(style<4)sure++;
      }
    }
    for(const [file,x,y,w,h] of f){assert.ok(x>-30&&y>-30&&x+w<s[0]+30&&y+h<s[1]+30,file);found.push(file)}
  }
  assert.equal(files.size,0,[...files].slice(0,5).join());
  assert.deepEqual(found.sort(),[...known].sort());
  assert.ok(sure/words>.85,'zeker gelezen: '+sure+' van '+words);
  // Elke kop uit de inhoud staat op het blad waar de inhoud naar wijst.
  for(const [index,title] of toc){
    const text=title.replace(/\s+/g,' ').trim();
    assert.ok(set.pages[pages[index].id].some(b=>b[0]==='h'&&b[1]===text),pages[index].id+' '+text);
  }
});

for(const lang of ['nl','en'])test(lang+' • catalogus, boekinformatie, lezer en productpagina',()=>{
  const prefix=lang==='en'?'/en':'';
  const lib=prefix+'/academy/bibliotheek/';
  const index=html(lib);
  const sitemap=fs.readFileSync(path.join(base,'sitemap.xml'),'utf8');
  assert.ok(html(prefix).includes('href="'+lib+'"'));
  const reader=html(lib+'lezen');
  assert.ok(reader.includes('/shared/boeken-tekst.js')&&reader.includes('/shared/boeken-tekst.css'));
  assert.ok(html(prefix+'/open-books').includes('href="'+lib+'"'));
  assert.equal((index.match(/<article class="card-lift bi-book"/g)||[]).length,catalog.books.length);
  for(const b of catalog.books){
    const href='href="'+lib+'lezen/?boek='+b.id;
    assert.ok(index.includes(href+'"'),b.id);
    const info=html(lib+b.id);
    assert.ok(sitemap.includes('https://open-aec.com'+lib+b.id+'/</loc>'),b.id);
    assert.ok(info.includes(href+'"')&&info.includes(href+'&amp;scan=1"'),b.id);
    for(const match of info.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g))JSON.parse(match[1]);
  }
});

test('De leesstand heeft een eigen stijlblad voor scherm, scan, mobiel en druk',()=>{
  const css=fs.readFileSync(path.join(base,'shared/boeken-tekst.css'),'utf8');
  assert.doesNotMatch(css,/window\.leesBoek|<html/);
  for(const rule of ['.lr-sheet{','#lr-viewport{','#lr-crop{','@media(max-width:','@media print{']){
    assert.ok(css.includes(rule),rule);
  }
  assert.equal(css.split('{').length,css.split('}').length);
});

test('Het voorwoord, titelbladen en de historische spelling blijven behouden',()=>{
  const text=(id,key)=>edition(id).pages.find(p=>p.id===key).text;
  assert.match(text('wattjes-2','005L'),/Bij de nieuwe uitgave is Constructie van Gebouwen gesplitst in tien deelen/);
  assert.match(text('wattjes-1','051R'),/§ 10\. Toepassing en bewerking van natuursteen\./);
  assert.match(text('vb-1974','001R'),/NEN 3880/);
  assert.match(text('gugel-tekst','005R'),/E\. GUGEL/);
  assert.match(text('bosboom','004R'),/Gesongen ter eeren van haren MEESTER/);
  assert.match(text('vandepitte-3','002L'),/STORY-SCIENTIA/);
});

test('Elk opgemaakt boek geeft een EPUB met kloppende links en unieke ankers',()=>{
  const {compose}=require('../shared/boeken-epub.js');
  for(const id of fs.readdirSync(path.join(__dirname,'../data/leesboeken/opmaak')).map(f=>f.replace('.json',''))){
    const meta=catalog.books.find(b=>b.id===id).nl;
    const {files,figures}=compose(edition(id),require('../data/leesboeken/opmaak/'+id+'.json'),meta,'2026-01-01T00:00:00Z');
    assert.equal(files[0][0],'mimetype',id);
    assert.ok(figures.length>10,id+': tekeningen');
    const ids=new Map(files.map(([name,text])=>[name.replace('OEBPS/',''),[...text.matchAll(/ id="([^"]+)"/g)].map(m=>m[1])]));
    for(const [name,list] of ids)assert.equal(new Set(list).size,list.length,id+' '+name+': dubbel anker');
    for(const [name,text] of files)for(const [,link] of text.matchAll(/href="([^":]+\.xhtml(?:#[^"]+)?)"/g)){
      const [file,anchor]=link.split('#');
      assert.ok(ids.has(file)&&(!anchor||ids.get(file).includes(anchor)),id+' '+name+' -> '+link);
    }
  }
});

test('De 3D-modellen bij de boeken zijn gesloten vormen bij bestaande tekeningen',()=>{
  const B=require('../shared/boek3d/kern.js'), map=path.join(__dirname,'../data/leesboeken/3d');
  for(const f of fs.readdirSync(map).filter(f=>f.endsWith('.json')&&!f.includes('-stenen'))){
  const boek=f.replace('.json',''), lijst=JSON.parse(fs.readFileSync(path.join(map,f),'utf8'));
  const {figures}=require('../data/leesboeken/opmaak/'+f);
  if(lijst.stenen)B.stenen(boek,require('../data/leesboeken/3d/'+boek+'-stenen.json'));
  for(const deel of lijst.delen||[])require('../shared/boek3d/'+deel+'.js');
  if(lijst.vormen)require('../shared/boek3d/'+boek+'.js');
  assert.deepEqual(Object.keys(lijst.figuren).map(f=>f.replace(/\.\w+$/,'')).sort(),B.lijst(boek).sort(),boek+': draai scripts/build-boek3d.cjs');
  for(const [naam,name] of Object.entries(lijst.figuren)){
    const id=naam.replace(/\.\w+$/,''), m=B.bouw(boek,id), file=boek+' '+naam;
    assert.ok(figures[naam],file);
    assert.ok(fs.existsSync(path.join(map,'beeld',boek,id+'.webp')),file+': draai scripts/build-boek3d-beelden.cjs');
    assert.equal(name,B.naam(boek,id),file);
    assert.ok(m.pos.length>=108&&m.pos.length===m.nor.length&&m.pos.length/3===m.mat.length&&m.tex.length===m.mat.length*2,file);
    // Een gesloten vorm met alle vlakken naar buiten: de oppervlaktevectoren heffen elkaar op en de inhoud is positief.
    let inhoud=0, som=[0,0,0], opp=0;
    for(let i=0;i<m.pos.length;i+=9){
      const [a,b,c]=[0,3,6].map(k=>[m.pos[i+k],m.pos[i+k+1],m.pos[i+k+2]]);
      const u=b.map((v,k)=>v-a[k]), w=c.map((v,k)=>v-a[k]);
      const n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];
      assert.ok(n.every(Number.isFinite),file);
      som=som.map((v,k)=>v+n[k]);opp+=Math.hypot(...n);
      inhoud+=(a[0]*n[0]+a[1]*n[1]+a[2]*n[2])/6;
    }
    assert.ok(Math.hypot(...som)<opp*2e-3,file+': niet gesloten');
    assert.ok(inhoud>0,file+': binnenstebuiten');
  }
  }
});

test('De formules zijn leesbaar, horen bij een blad en kloppen met de rekenvoorbeelden uit het boek',()=>{
  const {mathml}=require('./mathml.js'), map=path.join(__dirname,'../content/formules');
  for(const f of fs.readdirSync(map).filter(f=>f.endsWith('.js'))){
    const {boek,onderwerpen,formules}=require(path.join(map,f)), bladen=new Set(edition(boek).pages.map(p=>p.id)), ids=new Set();
    for(const x of formules){
      const naam=boek+' '+x.id;
      assert.ok(!ids.has(x.id),naam+': dubbel');ids.add(x.id);
      assert.ok(onderwerpen[x.o]&&bladen.has(x.p),naam+': onderwerp of blad');
      for(const tex of [x.tex,x.uit[0],...x.sym.map(s=>s[0])])assert.match(mathml(tex),/^<math/);
      assert.ok(x.nl[0]&&x.en[0]&&x.nl.length===2&&x.en.length===2&&x.sym.every(s=>s.length===5&&s[3]&&s[4]),naam+': tekst');
      if(!x.reken){assert.ok(!x.vb,naam+': voorbeeld zonder reken');continue;}
      const namen=x.sym.map(s=>s[1]), som=new Function('pi','sin','cos','tan','sqrt',...namen,'return '+x.reken), reken=v=>som(Math.PI,Math.sin,Math.cos,Math.tan,Math.sqrt,...v);
      assert.ok(Number.isFinite(reken(namen.map((_,i)=>2+i))),naam+': rekent niet');
      if(x.vb){
        assert.deepEqual(Object.keys(x.vb[0]).sort(),[...namen].sort(),naam+': invoer');
        const uit=reken(namen.map(n=>x.vb[0][n]));
        assert.ok(Math.abs(uit-x.vb[1])<=Math.abs(x.vb[1])*.01,naam+': '+uit+' in plaats van '+x.vb[1]);
      }
    }
  }
});
