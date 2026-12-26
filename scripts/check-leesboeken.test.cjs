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
  // Een boek zonder eigen band begint gewoon met de eerste bladzijde.
  if(set.cover)assert.ok(set.sizes[set.cover],'band '+set.cover);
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
  // Rekenboeken krijgen geen EPUB: hun formules staan als beeld op het blad.
  const epub=new RegExp(fs.readFileSync(path.join(__dirname,'build-boeken.js'),'utf8').match(/const EPUB = \/(.+)\/;/)[1]);
  for(const id of fs.readdirSync(path.join(__dirname,'../data/leesboeken/opmaak')).map(f=>f.replace('.json','')).filter(id=>epub.test(id))){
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

// In vier delen, zodat ze naast elkaar kunnen draaien: node --test --test-name-pattern="deel 1 van 4" …
for(const deel4 of [0,1,2,3])test('De 3D-modellen bij de boeken zijn gesloten vormen bij bestaande tekeningen, deel '+(deel4+1)+' van 4',()=>{
  let teller=0;
  const B=require('../shared/boek3d/kern.js'), map=path.join(__dirname,'../data/leesboeken/3d');
  for(const f of fs.readdirSync(map).filter(f=>f.endsWith('.json')&&!f.includes('-stenen'))){
  const boek=f.replace('.json',''), lijst=JSON.parse(fs.readFileSync(path.join(map,f),'utf8'));
  const {figures}=require('../data/leesboeken/opmaak/'+f);
  if(lijst.stenen)B.stenen(boek,require('../data/leesboeken/3d/'+boek+'-stenen.json'));
  for(const deel of lijst.delen||[])require('../shared/boek3d/'+deel+'.js');
  if(lijst.vormen)require('../shared/boek3d/'+boek+'.js');
  for(const k of lijst.los||[])B.stenen(boek,{[k]:JSON.parse(fs.readFileSync(path.join(map,boek,k+'.json'),'utf8'))});
  assert.deepEqual(Object.keys(lijst.figuren).map(f=>f.replace(/\.\w+$/,'')).sort(),B.lijst(boek).sort(),boek+': draai scripts/build-boek3d.cjs');
  for(const [naam,name] of Object.entries(lijst.figuren)){
    if(teller++%4!==deel4)continue;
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

// Loopt het IFCCAD-bestand na: elke verwijzing bestaat, de laag klopt en er staan geen onmogelijke getallen in.
function keurIfccad(tekst,wat){
  assert.doesNotMatch(tekst,/NaN|Infinity/,wat);
  const d=JSON.parse(tekst),paden=new Map(d.data.map(x=>[x.path,x])),A='ifccad::';
  assert.equal(d.imports[0].uri,'urn:example:ifccad:0.15.0',wat);
  assert.equal(paden.size,d.data.length,wat+': dubbel pad');
  const blokken=[],lagen=new Set();
  for(const x of d.data){
    for(const k of Object.values(x.children||{}))assert.ok(paden.has(k),`${wat}: ${k}`);
    const laag=x.attributes[A+'entity']?.layer;if(laag)lagen.add(paden.get(laag).attributes[A+'layer'].name);
    if(x.attributes[A+'blockDefinition'])blokken.push(x.attributes[A+'blockDefinition'].name);
    const b=x.attributes[A+'blockInstance'];if(b)assert.ok(paden.has(b.definition),wat);
  }
  assert.equal(new Set(blokken).size,blokken.length,wat+': dubbele bloknaam');
  return {blokken,lagen,tekst:[...tekst.matchAll(/"text":"([^"]*)"/g)].map(m=>m[1])};
}
const cad=require('../shared/boek-ifccad.js');
test('Een tekening uit een boek wordt IFCCAD met lagen, aanzichten en tekst',()=>{
  const lees=(boek,naam)=>{
    const woorden=JSON.parse(fs.readFileSync(path.join(__dirname,'../data/leesboeken/woorden',boek+'.json'),'utf8'))[naam];
    return keurIfccad(cad(fs.readFileSync(path.join(__dirname,'../data/leesboeken/figuren',boek,naam+'.svg'),'utf8'),boek,naam,woorden),boek+' '+naam);
  };
  const plaat=lees('wattjes-6','072R-369a');
  assert.ok(plaat.blokken.length>=8,'de plaat valt uiteen in losse aanzichten');
  assert.ok(plaat.blokken.some(b=>/^Doorsnede/.test(b))&&plaat.blokken.some(b=>/^Isometrie/.test(b)));
  for(const l of ['Arcering','Hartlijn','Verborgen lijn','Tekst'])assert.ok(plaat.lagen.has(l),l);
  assert.ok(plaat.tekst.includes('Buitenkant'));
  assert.ok(lees('wattjes-3','157R-580').blokken.length>=4);
  for(const f of fs.readdirSync(path.join(__dirname,'../data/leesboeken/figuren/wattjes-4')).filter(f=>/\.ifccad$/.test(f)))
    keurIfccad(fs.readFileSync(path.join(__dirname,'../data/leesboeken/figuren/wattjes-4',f),'utf8'),f);
});
test('Van elk 3D-model is een 2D-tekening te maken, met de echte profielen',()=>{
  const boek3d=require('../shared/boek3d/kern.js');
  for(const d of ['klassiek','timmer','profielen','staal','wattjes-6','zwiers'])require(`../shared/boek3d/${d}.js`);
  const aanzicht=require('../shared/boek3d/aanzicht.js');
  const maak=(boek,naam,en)=>{const b=aanzicht.blad(boek3d.bouw(boek,naam),en);return {b,svg:aanzicht.svg(b),...keurIfccad(aanzicht.ifccad(b,'urn:test'),naam)}};
  const g=maak('wattjes-6','012R-14');
  for(const v of ['Vooraanzicht','Linkerzijaanzicht','Bovenaanzicht','Doorsnede','Isometrie'])assert.ok(g.blokken.includes(v),v);
  assert.ok(g.blokken.includes('Doorsnede - INP 160 1'),'het profiel is een benoemd onderdeel');
  assert.match(g.svg,/Staalprofielen: 3 × INP 160/);
  assert.ok(g.lagen.has('Beton arcering')||g.lagen.has('Metselwerk arcering')||g.lagen.has('Vulling arcering'));
  const t=maak('zwiers','027R-90a',true);
  assert.match(t.svg,/Steel sections: 4 × INP 120/);assert.ok(t.blokken.includes('Section'));
  // Beslag is in centimeters gemodelleerd: de knop is op de tekening geen meters breed.
  const k=maak('zwiers','125L-473');assert.ok(k.b.kader[2]*k.b.mm<900);
});
test('Elk 3D-model heeft een beeld voor de tegel met 2D en 3D naast elkaar',()=>{
  const map=path.join(__dirname,'../data/leesboeken/3d');
  for(const f of fs.readdirSync(map).filter(f=>f.endsWith('.json')&&!f.endsWith('-stenen.json')))
    for(const file of Object.keys(JSON.parse(fs.readFileSync(path.join(map,f),'utf8')).figuren)){
      const beeld=path.join('beeld',f.slice(0,-5),file.replace(/\.\w+$/,'')+'.webp');assert.ok(fs.existsSync(path.join(map,beeld)),beeld);
    }
});

test('Elk 3D-model heeft een conceptlabel en een feedbackpaneel met een link terug naar het model',()=>{
  const lees=f=>fs.readFileSync(path.join(__dirname,'..',f),'utf8'), viewer=lees('shared/boek3d/viewer.js');
  for(const deel of ['Concept, eerste versie','Draft, first version','open-feedback-studio.pages.dev/api/feedback','openbaar op GitHub','public on GitHub'])assert.ok(viewer.includes(deel),'viewer.js mist: '+deel);
  assert.match(viewer,/q\.set\('stand'/);assert.match(lees('shared/boek3d/modellen.js'),/stand: url\.get\('stand'\)/);
  // De schuifregelaars mogen de velden van het formulier niet meenemen.
  assert.doesNotMatch(viewer,/querySelectorAll\('input'\)/);
  for(const p of ['','en/'])assert.ok(lees(p+'academy/bibliotheek/modellen/index.html').includes('m3-nota'),p+'modellen: conceptmelding ontbreekt');
});

test('Elk 3D-materiaal heeft een kleur, een Nederlandse en Engelse naam en een arcering',()=>{
  const lees=f=>fs.readFileSync(path.join(__dirname,'../shared/boek3d',f+'.js'),'utf8'), rij=(t,van,tot)=>{const i=t.indexOf(van);assert.ok(i>=0,van);return eval(t.slice(i+van.length,t.indexOf(tot,i)+(tot===', VUL'?0:tot===']];'?2:1)));};
  const kern=lees('kern'),aantal=1+Math.max(...[...kern.match(/const STEEN = 0,.*/)[0].matchAll(/[A-Z]+ = (\d+)/g)].map(m=>+m[1]));
  assert.equal(aantal,40);
  for(const [naam,l] of Object.entries({verf:rij(lees('ifcx'),'const VERF = ',']]'+';'),NAMEN:rij(lees('viewer'),'const NAMEN = ',']'),NAMES:rij(lees('viewer'),'const NAMES = ',']'),nl:rij(lees('aanzicht'),'nl: ',']'),en:rij(lees('aanzicht'),'en: ',']')}))assert.equal(l.length,aantal,naam);
  assert.equal(rij(lees('aanzicht'),'const ARCEER = ',', VUL').length,aantal,'arcering');
  for(const k of ['m==17)','m==18)','m>18)','m>22)','m==23?','m==19?','m==20?','m==21?','m>24&&m<31','m>30','m>32'])assert.ok(lees('viewer').includes(k),k+': kleur in de viewer');
});

test('Een vlak met een haarlijn wordt niet groter dan zijn omtrek',()=>{
  // Een raam waarvan de onderkant een eindje over zichzelf terugloopt.
  const boek3d=require('../shared/boek3d/kern.js'),P=[-92.3,401.6,-84.7,398.51,-81.4,406.66,-63.6,399.42,-66.9,391.27,-75.8,394.89,-59.3,388.18,-53.4,402.54,-86.4,415.96],n=P.length/2;
  let vlak=0;for(let i=0;i<n;i++){const j=(i+1)%n;vlak+=(P[2*i]*P[2*j+1]-P[2*j]*P[2*i+1])/2}
  boek3d.stenen('proef',{haarlijn:{n:'',s:'opbouw',d:[[16,0,0,10,P]]}});const {pos}=boek3d.bouw('proef','haarlijn');let som=0;
  for(let i=0;i<pos.length;i+=9){const y=[pos[i+1],pos[i+4],pos[i+7]];if(Math.max(...y)-Math.min(...y)<1e-6)som+=Math.abs((pos[i+3]-pos[i])*(pos[i+8]-pos[i+2])-(pos[i+5]-pos[i+2])*(pos[i+6]-pos[i]))/2*1e6}
  assert.ok(Math.abs(som/2-Math.abs(vlak))<1,`${som/2} in plaats van ${Math.abs(vlak)}`);
});

test('In een vlak zonder naden blijft de grens tussen twee kleuren staan',()=>{
  // Twee vierkanten naast elkaar: van één materiaal zijn ze samen één vlak, van twee kleuren niet.
  const boek3d=require('../shared/boek3d/kern.js'),vak=(m,x)=>[m,0,0,10,[x,0,x+50,0,x+50,50,x,50]];
  const midden=m=>{boek3d.stenen('proef',{grens:{n:'',s:'opbouw',d:[{g:[vak(33,0),vak(m,50)],n:1}]}});const {lines}=boek3d.bouw('proef','grens');let n=0;
    for(let i=0;i<lines.length;i+=6)n+=Math.abs(lines[i]-.05)<1e-6&&Math.abs(lines[i+3]-.05)<1e-6&&Math.abs(lines[i+1]-lines[i+4])<1e-6;return n};
  assert.equal(midden(33),0,'de naad binnen één kleur valt weg');assert.equal(midden(34),2,'de kleurgrens staat er voor en achter één keer');
});

test('Een 3D-model wordt geldige IFCX met elk onderdeel als eigen object',()=>{
  const boek3d=require('../shared/boek3d/kern.js');for(const d of ['klassiek','timmer','profielen','staal','wattjes-6'])require(`../shared/boek3d/${d}.js`);
  const X=require('../shared/boek3d/ifcx.js'), mag=new Set(['bsi::ifc::class','bsi::ifc::prop::Name','bsi::ifc::prop::Description','bsi::ifc::material','bsi::ifc::presentation::diffuseColor','bsi::ifc::presentation::opacity','usd::usdgeom::mesh']);
  for(const id of boek3d.lijst('wattjes-6')){
    const m=boek3d.bouw('wattjes-6',id),d=JSON.parse(X.schrijf(m,{id:'urn:test',titel:id,bron:'x',en:false,naam:(nr,k)=>m.heet?.[nr]||'stof '+k,stof:k=>'stof '+k}));
    assert.equal(d.header.ifcxVersion,'ifcx_alpha');assert.deepEqual(d.imports.map(i=>i.uri),['ifc','prop','usd']);
    const paden=new Map(d.data.map(x=>[x.path,x]));assert.equal(paden.size,d.data.length,id+': dubbel pad');
    assert.equal(Object.keys(paden.get('/model').children).length,new Set(m.nr).size,id+': onderdeel ontbreekt');
    for(const x of d.data){
      for(const k of Object.values(x.children||{}))assert.ok(paden.has(k),id+' '+k);
      for(const k of Object.keys(x.attributes))assert.ok(mag.has(k),id+': '+k);
      const g=x.attributes['usd::usdgeom::mesh'];if(g){assert.ok(g.points.flat().every(Number.isFinite),id);assert.ok(g.faceVertexIndices.every(i=>i>=0&&i<g.points.length),id)}
    }
  }
});

test('gevels van Wattjes I zijn opgebouwd uit rechte lagen, natuursteen en een kozijn', () => {
  const d = JSON.parse(fs.readFileSync(path.join(__dirname, '../data/leesboeken/3d/wattjes-1-stenen.json'), 'utf8')), vlak = k => d[k].d.flatMap(v => v.g || [v]);
  assert.ok(!Object.values(d).some(v => v.s === 'gevel'), 'er staan nog overgetrokken gevels in de gegevens');
  const g = vlak('068L-271'), soort = m => g.filter(v => v[0] === m).length;
  assert.ok(soort(16) > 20 && soort(5) >= 5 && soort(6) === 1, 'figuur 271 mist natuursteen, raamhout of glas');
  // Alle hele stenen liggen op lagen van 65 mm: de onderkant is een veelvoud van de laag plus een halve voeg.
  const heel = g.filter(v => v[0] === 7 && v[1] === 0 && v[4].length === 4 && v[4][3] - v[4][1] === 55);
  assert.ok(heel.length > 400, 'te weinig hele stenen in figuur 271');
  for (const v of heel) assert.equal((v[4][1] - 5) % 65, 0, 'steen ligt niet in een laag: ' + v[4]);
});

test('platen van Gugel (deel I, plaat 1 tot 64, en deel V) staan met alle figuren en echte rondingen in 3D', () => {
  const map = path.join(__dirname, '../data/leesboeken/3d/gugel-platen'), d = Object.fromEntries(fs.readdirSync(map).map(f => [f.slice(0, -5), JSON.parse(fs.readFileSync(path.join(map, f), 'utf8'))]));
  // Het aantal losse onderdelen na het uitpakken van de herhalingen (scripts/gugel3d/inpak.py).
  const tel = l => l.reduce((n, v) => n + (v.l ? tel(v.l) * ((v.z ? 0 : (v.h || [0, 0]).length / 2) + (v.e || []).length / 12) : 1), 0), vormen = l => l.flatMap(v => v.l ? vormen(v.l) : v.g ? vormen(v.g) : [v]);
  const minstens = { '003L': 16, '004L': 12, '005L': 47, '006L': 47, '007L': 540, '008L': 350, '009L': 110, '010L': 150, '011L': 150, '012L': 160, '013L': 190, '014L': 1270, '015L': 34, '016L': 1170, '017L': 1140, '018L': 3500, '019L': 540, '020L': 390, '021L': 230, '022L': 220, '023L': 1030, '024L': 1350, '025L': 1400, '026L': 455, '027L': 1060, '028L': 300, '029L': 220, '030L': 1110, '031L': 360, '032L': 260, '033L': 520, '034L': 590, '035L': 1310, '036L': 905, '037L': 1580, '038L': 7100, '039L': 13800, '040L': 1790, '041L': 6230, '042L': 990, '043L': 3630, '044L': 2710, '045L': 2190, '046L': 2570, '047L': 1815, '048L': 3150, '049L': 1500, '050L': 1635, '051L': 1725, '052L': 2570, '053L': 2200, '054L': 1200, '055L': 855, '056L': 4100, '057L': 320, '058L': 550, '059L': 12035, '060L': 670, '061L': 6585, '062L': 615, '063L': 415, '064L': 3060, '065L': 3425, '066L': 1465, '067L': 1270, '069L': 3380, '070L': 2495, '071L': 1480, '072L': 1390, '073L': 1540, '074L': 4380, '075L': 3410, '076L': 4100, '077L': 4040, '078L': 960, '079L': 6745, '080L': 17145, '081L': 980, '082L': 1310, '083L': 2165, '084L': 3290, '085L': 1345, '086L': 1270, '087L': 2565, '088L': 1260, '090L': 10100, '091L': 4165, '092L': 3345, '093L': 5390, '097L': 770, '098L': 965, '101L': 860, '102L': 600, '112L': 9040, '113L': 7085, '114L': 3640, '115L': 4055, '119L': 4590, '120L': 2575, '130L': 2190, '131L': 3150, '132L': 2720, '173L': 335, '174L': 175, '178L': 480, '179L': 490, '184L': 555, '185L': 930, '099L': 1800, '109L': 595, '180L': 115, '232L': 7940, '233L': 5610, '094L': 1460, '095L': 600, '100L': 1495, '103L': 1695, '105L': 3160, '116L': 3565, '117L': 1035, '121L': 4210, '133L': 1695, '134L': 1630, '136L': 2915, '141L': 3255, '152L': 3000, '175L': 685, '193L': 2530, '197L': 4755, '198L': 330, '107L': 1660, '110L': 500, '111L': 1305, '118L': 1195, '124L': 2490, '127L': 2350, '137L': 3750, '138L': 3825, '146L': 2000, '147L': 3650, '148L': 3545, '154L': 4265, '176L': 815, '177L': 625, '186L': 235, '190L': 3555, '191L': 255, '192L': 1890, '195L': 14205, '196L': 4060, '199L': 10930, '201L': 4420, '203L': 14590, '204L': 4260, '221L': 6135, '096L': 795, '129L': 3880, '181L': 25, '200L': 6505, '202L': 2775, '205L': 21185, '208L': 1550, '209L': 5445, '211L': 625, '212L': 1045, '222L': 1610, '104L': 1350, '108L': 35, '122L': 2190, '139L': 2555, '149L': 5875, '150L': 3350, '151L': 3400, '158L': 4030, '159L': 3755, '160L': 5500, '161L': 4690, '163L': 2650, '169L': 19330, '187L': 325, '188L': 340, '189L': 1045, '194L': 3430, '206L': 7975, '210L': 1380, '217L': 3965, '218L': 5530, '220L': 4215, '223L': 6385, '227L': 2165, '228L': 2015, '229L': 4245, '236L': 5840, '237L': 6830, '238L': 10075, '241L': 5200, '123L': 435, '128L': 10015, '140L': 2300, '142L': 2530, '182L': 15, '207L': 13725, '213L': 3330, '215L': 3945, '216L': 2300, '219L': 1320, '224L': 4800, '226L': 7055, '230L': 6325, '231L': 6480, '234L': 4490, '239L': 300, '240L': 5160, '243L': 17485, '106L': 1125, '135L': 6515, '143L': 4155, '144L': 2790, '145L': 4945, '153L': 4130, '155L': 5560, '156L': 4720, '157L': 5685, '162L': 2335, '164L': 3530, '165L': 3590, '167L': 4525, '168L': 2685, '170L': 22690, '183L': 415, '214L': 16545, '225L': 5695, '235L': 5520, '242L': 11535 };
  for (const [k, n] of Object.entries(minstens)) {
    assert.ok(d[k] && d[k].s === 'opbouw', 'blad ' + k + ' ontbreekt');
    assert.ok(tel(d[k].d) >= n, 'blad ' + k + ' mist onderdelen: ' + tel(d[k].d));
    const vorm = vormen(d[k].d);
    assert.ok(vorm.some(v => v[1] > 3 || v[4].length > 24), 'blad ' + k + ' heeft geen afgeronde profielen');
    // Bij een gegroefde schacht (12) mag het begin of eind van de groeven leeg zijn: dan lopen ze door.
    for (const v of vorm) assert.ok(v[1] <= 12 && v.flatMap((w, i) => v[1] === 12 && i === 5 ? w.filter((e, j) => e !== null || j < 3 || j > 4) : w).every(w => typeof w === 'string' || Number.isFinite(w)), 'ongeldige maat op blad ' + k);
  }
});

test('elk boek met 3D-modellen laadt in de browser met alleen de onderdelen die het noemt', () => {
  const vm = require('node:vm');
  const js = n => fs.readFileSync(path.join(base, 'shared/boek3d', n + '.js'), 'utf8');
  for (const f of fs.readdirSync(path.join(base, 'data/leesboeken/3d')).filter(f => f.endsWith('.json') && !f.endsWith('-stenen.json'))) {
    const id = f.slice(0, -5), l = JSON.parse(fs.readFileSync(path.join(base, 'data/leesboeken/3d', f), 'utf8'));
    if (!l.vormen) continue;
    // Net als shared/boek3d/laden.js: eerst de kern, dan de gedeelde onderdelen, dan het boek zelf.
    const c = { console }; c.window = c; vm.createContext(c);
    assert.doesNotThrow(() => { for (const n of ['kern', ...(l.delen || []), id]) vm.runInContext(js(n), c, { filename: n + '.js' }); }, `${id}: een gedeeld onderdeel ontbreekt in "delen"`);
  }
});
