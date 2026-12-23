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
