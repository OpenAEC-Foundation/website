// Doorlopende boekuitgave. De scanlezer blijft apart bereikbaar via &scan=1.
window.leesBoek = async function (app) {
  'use strict';
  const query = new URLSearchParams(location.search);
  const id = query.get('boek');
  if (!/^[a-z0-9-]+$/.test(id)) throw Error('boek');
  const en = app.dataset.lang === 'en';
  const t = (nl, english) => en ? english : nl;
  const root = '/data/leesboeken/';
  const get = async url => {
    const response = await fetch(url);
    if (!response.ok) throw Error(response.status);
    return response.json();
  };
  const [catalog, edition] = await Promise.all([get(app.dataset.data), get(root+id+'.json?v='+app.dataset.edition)]);
  const book = catalog.books.find(b=>b.id===id);
  if (!book || edition.id!==id || !edition.pages.length) throw Error('uitgave');
  const meta = book[en?'en':'nl'];
  const {pages,toc} = edition;
  const library = app.dataset.books;
  const releases = 'https://github.com/OpenAEC-Foundation/open-books/releases/';
  const tag = 'boeken-2026-12';
  const download = file => releases+'download/'+tag+'/'+file;
  const local = ['localhost','127.0.0.1'].includes(location.hostname);
  const localServer = 'http://127.0.0.1:8765';
  const cadUrl = path => localServer+'/ifc-cad/blad.html?blad='+path+'&boek='+edition.volume;
  const $ = name => document.getElementById('lr-'+name);
  const node = (tag,cls,text) => {
    const n=document.createElement(tag);
    if (cls) n.className=cls;
    if (text!==undefined) n.textContent=text;
    return n;
  };
  const read = key => { try {return JSON.parse(localStorage.getItem(key)) || {}} catch {return {}} };
  const save = (key,value) => { try {localStorage.setItem(key,JSON.stringify(value));return true} catch {return false} };
  const positionKey='openaec-boeken-positie', prefsKey='openaec-leesstijl', editsKey='openaec-redactie-'+id;
  const last = read(positionKey)[id];
  const prefs = read(prefsKey);
  const edits = read(editsKey);
  const textOf = p => typeof edits[p.id]==='string' ? edits[p.id] : p.text;
  const side = p => p.id.slice(-1);
  const folio = p => p.folio ? String(p.folio) : String(p.scan)+(p.box?side(p):'');
  const pageName = p => (p.folio?t('Blz. ','Page '):t('Scan ','Scan '))+folio(p);
  const link = (p,scan=false) => '?boek='+id+'&p='+p.scan+'&zijde='+side(p)+(scan?'&scan=1':'');
  function source(p){
    const file=book.files[p.scan-1];
    if(book.local) return book.local+file;
    const path=book.sources?.[file] || book.folder+'/'+file;
    return catalog.raw+'/'+path.split('/').map(encodeURIComponent).join('/');
  }
  const scale = (key,lo,hi,init) => Math.min(hi,Math.max(lo,Number(prefs[key])||init));
  const supplied = Number(query.get('p'));
  let scan = supplied || last?.p;
  const which = supplied ? query.get('zijde') : last?.side;
  // Oudere links telden de overzichtsbladen en het teruggevonden blad niet mee.
  if(scan && !which && ((id==='vandepitte-1'&&scan>=579)||['vandepitte-2','vandepitte-3'].includes(id))) scan++;
  let current = pages.findIndex(p=>p.scan===scan && side(p)===(which==='R'?'R':'L'));
  if(current<0) current=pages.findIndex(p=>p.scan===scan);
  if(current<0) current=edition.start;
  const icons = {
    back:'M19 12H5m7-7-7 7 7 7', left:'m15 6-6 6 6 6', right:'m9 6 6 6-6 6',
    list:'M4 5h16M4 12h16M4 19h16', close:'M6 6l12 12M6 18 18 6',
    find:'M16 16l5 5M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0',
    copy:'M9 15l6-6m-5-2 2-2a5 5 0 0 1 7 7l-2 2m-3 3-2 2a5 5 0 0 1-7-7l2-2',
    scan:'M3 4h18v16H3zM3 15l6-6 5 5 3-3 4 4', mark:'M6 3h12v18l-6-4-6 4z',
    split:'M3 4h18v16H3zM12 4v16M6 8h3m-3 4h3m-3 4h3',
    print:'M6 9V3h12v6M6 18H3V9h18v9h-3M6 14h12v7H6z',
    edit:'m4 16 13-13 4 4-13 13-5 1zM14 6l4 4'
  };
  const icon = key => '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+icons[key]+'"/></svg>';
  const btn = (key,ic,label,show=true) => '<button type="button" id="lr-'+key+'" title="'+label+'" aria-label="'+label+'">'+icon(ic)+(show?'<span>'+label+'</span>':'')+'</button>';
  const range = (key,label,min,max,step,value) => '<label>'+label+'<output id="lr-'+key+'out" for="lr-'+key+'"></output><input type="range" id="lr-'+key+'" min="'+min+'" max="'+max+'" step="'+step+'" value="'+scale(key,min,max,value)+'"></label>';
  const contents=t('Inhoud','Contents'), style=t('Opmaak','Layout');
  const compare=t('Naast scan','Compare'), original=t('Scan','Scan');
  const back=t('Bibliotheek','Library');
  const previous=t('Vorige bladzijde','Previous page'), next=t('Volgende bladzijde','Next page');
  app.className='lr';
  app.innerHTML=`
    <header class="lr-top">
      <a class="lr-back" id="lr-back" aria-label="${back}">${icon('back')}<span>${back}</span></a>
      <a id="lr-book"><b id="lr-title"></b><small id="lr-by"></small></a>
      ${btn('menu','list',contents)}
      <button id="lr-layout" aria-label="${style}"><b>Aa</b><span>${style}</span></button>
      ${btn('compare','split',compare)}
      <a id="lr-scan" aria-label="${original}">${icon('scan')}<span>${original}</span></a>
    </header>
    <div class="lr-work">
      <aside id="lr-panel" aria-label="${t('Boekmenu','Book menu')}">
        <div class="lr-tabs"><button id="lr-index">${contents}</button><button id="lr-settings">${style}</button>${btn('close','close',t('Sluiten','Close'),false)}</div>
        <div id="lr-contents">
          <label class="lr-filter">${icon('find')}<input type="search" id="lr-search" autocomplete="off" placeholder="${t('Zoek in dit boek…','Search this book…')}" aria-label="${t('Zoek in dit boek','Search this book')}"></label>
          <div id="lr-result" role="status"></div>
          <nav id="lr-links" aria-label="${contents}"></nav>
        </div>
        <div id="lr-style" hidden>
          <label>${t('Lettertype','Typeface')}<select id="lr-font"><option value="book">Georgia</option><option value="classic">Times New Roman</option><option value="sans">Arial</option></select></label>
          ${range('size',t('Lettergrootte','Type size'),15,32,1,20)}
          ${range('line',t('Regelafstand','Line spacing'),1.2,2.1,.05,1.55)}
          ${range('margin',t('Marges','Margins'),4,19,1,11)}
          <label>${t('Kolommen','Columns')}<select id="lr-cols"><option value="1">1</option><option value="2">2</option></select></label>
          <label>${t('Papier','Paper')}<select id="lr-paper"><option value="ivory">${t('Ivoor','Ivory')}</option><option value="white">${t('Wit','White')}</option><option value="night">${t('Nacht','Night')}</option></select></label>
          <label><input id="lr-justify" type="checkbox"> ${t('Tekst uitvullen','Justify text')}</label>
          <label><input id="lr-rules" type="checkbox"> ${t('Zetspiegel tonen','Show type area')}</label>
          <button id="lr-reset">${t('Standaard herstellen','Reset layout')}</button>
          <hr>
          <label>${t('Afdrukbereik','Print range')}<select id="lr-range"><option value="page">${t('Dit blad','This page')}</option><option value="chapter">${t('Dit hoofdstuk','This chapter')}</option><option value="all">${t('Hele boek','Whole book')}</option></select></label>
          ${btn('print','print',t('Afdrukken','Print'))}
          <button id="lr-export">↓ Markdown</button>
          <div id="lr-downloads"></div>
        </div>
      </aside>
      <main id="lr-viewport" tabindex="0" aria-label="${t('Boektekst','Book text')}">
        <div id="lr-sheets"></div>
      </main>
      <section id="lr-original" hidden><a id="lr-open"><span></span><div id="lr-crop"><img id="lr-img" alt=""></div></a></section>
    </div>
    <footer class="lr-bottom">
      ${btn('prev','left',previous,false)}
      <form id="lr-go"><label for="lr-page" id="lr-unit"></label><input id="lr-page" aria-label="${t('Ga naar bladzijde','Go to page')}" inputmode="numeric" maxlength="5"><span id="lr-of"></span></form>
      ${btn('next','right',next,false)}
      <input id="lr-progress" type="range" aria-label="${t('Bladeren','Browse')}" min="0" max="${pages.length-1}">
      ${btn('bookmark','mark',t('Bladwijzer','Bookmark'),false)}
      ${btn('share','copy',t('Link kopiëren','Copy link'),false)}
      ${btn('edit','edit',t('Bewerk','Edit'))}
    </footer>
    <div id="lr-notice" hidden role="status"></div>
    <dialog id="lr-editor"><form method="dialog">
      <h2 id="lr-edit-title"></h2>
      <p>${t('Je wijzigingen blijven in deze browser. Download je versie bij Opmaak.','Changes stay in this browser. Download your version under Layout.')}</p>
      <textarea id="lr-draft" aria-label="${t('Boektekst','Book text')}"></textarea>
      <details id="lr-prompt">
        <summary>${t('Bewerkopdracht maken','Prepare an editing prompt')}</summary>
        <label for="lr-instruction">${t('Opdracht voor deze bladzijde','Instruction for this page')}</label>
        <input id="lr-instruction" type="text">
        <button type="button" id="lr-copy">${t('Kopieer opdracht en tekst','Copy prompt and text')}</button>
        <small role="status" id="lr-copied"></small>
      </details>
      <div class="lr-actions"><button value="cancel">${t('Annuleren','Cancel')}</button><button type="button" id="lr-undo">${t('Brontekst','Source text')}</button><button id="lr-save" value="save">${t('Bewaar','Save')}</button></div>
      <a id="lr-cad" target="_blank" rel="noopener" hidden>${t('Open dit blad in IFCCAD ↗','Open this page in IFCCAD ↗')}</a>
      <a id="lr-local" hidden>${t('Open in de lokale Codex-redactie ↗','Open in the local Codex editor ↗')}</a>
    </form></dialog>
    <dialog id="lr-zoom"><form method="dialog"><button aria-label="${t('Sluiten','Close')}">${icon('close')}</button><a id="lr-detail" target="_blank" rel="noopener" hidden>IFCCAD ↗</a><a id="lr-file" target="_blank" rel="noopener">${t('Volledige afbeelding','Full image')} ↗</a></form><img alt=""></dialog>`;
  function extraFile(file,label){
    const a=node('a','',label);
    a.href=download(file);
    $('downloads').append(a);
  }
  extraFile(edition.cad+'.zip','↓ IFCCAD + SVG (ZIP)');
  if(edition.volume<=10){
    extraFile('Wattjes-'+String(edition.volume).padStart(2,'0')+'.pdf','↓ '+t('Boek als PDF','Book as PDF'));
  }
  if(id==='wattjes-1')extraFile('wattjes-01-figuren.zip','↓ '+t('Losse tekeningen (ZIP)','Individual drawings (ZIP)'));
  if(id==='wattjes-10')extraFile('wattjes-10-platen.zip','↓ '+t('Uitvouwplaten (ZIP)','Foldouts (ZIP)'));
  const all=node('a','',t('Alle downloads ↗','All downloads ↗'));
  all.href=releases+'tag/'+tag;
  all.target='_blank';all.rel='noopener';
  $('downloads').append(all);
  $('back').href=library;
  $('book').href=library+id+'/';
  $('title').textContent=meta.title;
  $('by').textContent=meta.by;
  document.title=meta.title+' · Open Books';
  const narrow=matchMedia('(max-width: 930px)');
  const view=$('viewport'), sheets=$('sheets');
  let toastTimer, activePanel='index', term='', delayed, count=0;
  const marksKey='openaec-bladwijzers';
  const marks=read(marksKey);
  const marked=i=>marks[id]?.includes(pages[i].id);
  function message(s){
    $('notice').textContent=s;
    $('notice').hidden=false;
    clearTimeout(toastTimer);
    toastTimer=setTimeout(()=>$('notice').hidden=true,3200);
  }
  function togglePanel(name,open=true){
    activePanel=name;
    $('panel').hidden=!open;
    $('contents').hidden=name!=='index';
    $('style').hidden=name==='index';
    for (const [tab,button] of [['index','menu'],['settings','layout']]){
      $(tab).setAttribute('aria-pressed',String(name===tab));
      $(button).setAttribute('aria-expanded',String(open&&name===tab));
    }
  }
  $('menu').onclick=()=>togglePanel('index',$('panel').hidden||activePanel!=='index');
  $('layout').onclick=()=>togglePanel('settings',$('panel').hidden||activePanel!=='settings');
  $('index').onclick=()=>togglePanel('index');
  $('settings').onclick=()=>togglePanel('settings');
  $('close').onclick=()=>togglePanel(activePanel,false);
  togglePanel('index',!narrow.matches);
  narrow.addEventListener('change',()=>togglePanel(activePanel,!narrow.matches));
  const fields=['size','margin','line','cols','paper','font','justify','rules'];
  const defaults={size:20,margin:11,line:1.55,cols:'1',paper:'ivory',font:'book',justify:false,rules:false};
  function layout(){
    const anchor=sheets.querySelector('[data-i="'+current+'"]');
    const before=anchor?.getBoundingClientRect().top;
    for(const k of fields){
      const input=$(k);
      prefs[k]=input.type==='checkbox'?input.checked:input.value;
    }
    const fonts={book:'Georgia, "Liberation Serif", serif',classic:'"Times New Roman",serif',sans:'Arial,sans-serif'};
    app.style.setProperty('--reading-font',fonts[prefs.font]);
    app.style.setProperty('--reading-size',prefs.size+'px');
    app.style.setProperty('--leading',prefs.line);
    app.style.setProperty('--edge',prefs.margin+'%');
    app.style.setProperty('--columns',prefs.cols);
    app.dataset.paper=prefs.paper;
    app.classList.toggle('lr-guides',prefs.rules);
    app.classList.toggle('lr-justify',prefs.justify);
    for(const k of ['size','line','margin']) $(k+'out').value=prefs[k]+({size:' px',line:'',margin:'%'}[k]);
    if(anchor)view.scrollTop+=anchor.getBoundingClientRect().top-before;
    save(prefsKey,prefs);
  }
  function configure(values){
    for(const k of fields){
      const input=$(k);
      if(input.type==='checkbox')input.checked=!!values[k];
      else if(values[k]!=null && (input.type==='range'||[...input.options].some(o=>o.value===values[k])))input.value=values[k];
      input.oninput=layout;
    }
    layout();
  }
  $('reset').onclick=()=>configure(defaults);
  configure(prefs);
  function highlight(element,text){
    let start=0,at;
    const lower=text.toLowerCase();
    while(term && (at=lower.indexOf(term,start))!==-1){
      element.append(text.slice(start,at),node('mark','',text.slice(at,at+term.length)));
      start=at+term.length;
    }
    element.append(text.slice(start));
  }
  function contentsList(){
    const links=$('links');
    links.replaceChildren();
    function item(i,title,cls=''){
      const a=node('a',cls);
      a.href=link(pages[i]);a.dataset.i=i;
      const label=node('span');
      highlight(label,title);
      a.append(label,node('small','',folio(pages[i])));
      a.onclick=e=>{
        if(e.ctrlKey||e.metaKey||e.shiftKey)return;
        e.preventDefault();go(i,true);
        if(narrow.matches)togglePanel('index',false);
      };
      links.append(a);
    }
    if(term){
      let hits=0;
      pages.forEach((p,i)=>{
        const txt=textOf(p),at=txt.toLowerCase().indexOf(term);
        if(at<0)return;
        item(i,(at>45?'…':'')+txt.slice(Math.max(at-45,0),at+term.length+74)+'…','lr-hit');
        hits++;
      });
      $('result').textContent=hits+t(' leesbladen gevonden',' pages found');
    }else{
      $('result').textContent='';
      pages.forEach((p,i)=>{if(marked(i))item(i,'◆ '+pageName(p),'lr-flag')});
      item(0,t('Eerste scan','First scan'),'lr-special');
      for(const [i,title,level] of toc) item(i,title,level?'lr-sub':'lr-heading');
      item(pages.length-1,t('Laatste scan','Last scan'),'lr-special');
    }
    markLink();
  }
  function markLink(){
    const links=[...$('links').children];
    let best;
    for(const a of links){
      a.removeAttribute('aria-current');
      const i=Number(a.dataset.i);
      if((term?i===current:i<=current)&&(!best||i>=Number(best.dataset.i)))best=a;
    }
    if(best)best.setAttribute('aria-current','page');
  }
  $('search').oninput=()=>{
    clearTimeout(delayed);
    delayed=setTimeout(()=>{
      term=$('search').value.trim().toLowerCase();
      contentsList();
      go(current,false);
      $('search').focus();
    },160);
  };
  $('search').onkeydown=e=>{if(e.key==='Enter')$('links').firstElementChild?.click()};
  function zoom(src,caption){
    const img=$('zoom').querySelector('img');
    img.src=src;img.alt=caption;
    $('file').href=src;
    const vector=src.match(/\/figuren\/([0-9a-z-]+)\.svg$/);
    $('detail').hidden=!vector;
    if(vector){
      const folder=id==='wattjes-10'?'wattjes-10-platen':'wattjes-01-figuren';
      $('detail').href=local?cadUrl(folder+'/'+vector[1]):download(folder+'.zip');
      $('detail').textContent=local?'IFCCAD ↗':'↓ IFCCAD (ZIP)';
    }
    $('zoom').showModal();
  }
  function illustration(url,label,cls=''){
    const fig=node('figure',cls);
    const button=node('button','lr-enlarge');
    button.setAttribute('aria-label',t('Vergroot ','Enlarge ')+label);
    const img=new Image();
    img.loading='lazy';img.alt=label;img.src=url;
    img.onerror=()=>{
      button.replaceWith(node('span','lr-fail',t('Beeld niet geladen. Open de scan of probeer het opnieuw.','Image unavailable. Open the scan or try again.')));
    };
    button.onclick=()=>zoom(url,label);
    button.append(img);
    fig.append(button);
    if(cls==='lr-drawing')fig.append(node('figcaption','',label));
    return fig;
  }
  function crop(img,p){
    const frame=img.parentElement;
    img.removeAttribute('style');
    frame.removeAttribute('style');
    if(!p.box)return;
    const [x,y,r,b]=p.box,[w,h]=p.size;
    // Bij GBV ligt het kader op het rechtgezette beeld. Bij Wattjes draait
    // alleen het uitgesneden blad. Plaats de oorsprong vóór de rotatie.
    let width=r-x, height=b-y, full=w, left=-x, top=-y;
    if(p.rotate===90){full=h;left=w-x}
    if(p.rotate===180){left=w-x;top=h-y}
    if(p.turn===90){width=b-y;height=r-x;left=b;top=-x}
    Object.assign(img.style,{
      position:'absolute',maxWidth:'none',maxHeight:'none',margin:'0',
      width:(100*full/width)+'%',left:(100*left/width)+'%',top:(100*top/height)+'%',
      transformOrigin:'0 0',transform:'rotate('+(p.rotate||p.turn||0)+'deg)'
    });
    frame.style.aspectRatio=width+'/'+height;
    frame.style.maxWidth='calc(var(--scan-height, 76dvh) * '+(width/height)+')';
  }
  const figureFiles=new Map();
  for(const p of pages){
    for(const file of p.figures||[])figureFiles.set(file.split(/[.-]/)[0],file);
  }
  function paragraph(para,text){
    if(term||!figureFiles.size){highlight(para,text);return}
    let offset=0;
    for(const match of text.matchAll(/\bfig\.\s*(\d+[ab]?)\b/gi)){
      const file=figureFiles.get(match[1].toLowerCase());
      if(!file)continue;
      const ref=node('a','lr-reference',match[0]);
      ref.href=root+'figuren/'+file;
      ref.onclick=e=>{
        if(e.ctrlKey||e.metaKey||e.shiftKey)return;
        e.preventDefault();zoom(ref.getAttribute('href'),match[0]);
      };
      para.append(text.slice(offset,match.index),ref);
      offset=match.index+match[0].length;
    }
    para.append(text.slice(offset));
  }
  function sheet(i){
    const p=pages[i], article=node('article','lr-sheet');
    article.lang=book.lang;article.dataset.i=i;
    const running=node('header','lr-running');
    const scanLink=node('a','',pageName(p)+' ↗');
    scanLink.href=link(p,true);
    running.append(node('span','',meta.title),scanLink);
    article.append(running);
    const chapter=toc.find(x=>x[0]===i&&!x[2]);
    const start=i===edition.start;
    const title=book.id.startsWith('wattjes-')?meta.desc.replace(/\.$/,''):meta.title;
    if(start){
      const cover=node('div','lr-intro');
      cover.append(node('small','',meta.by), node('h1','',title));
      if(!['gugel-platen','bosboom'].includes(id)){
        const vignette=node('img');vignette.alt='';vignette.src=root+'vignet/'+id+'.png';
        cover.append(vignette);
      }
      article.append(cover);
    }
    const body=node('div','lr-copy');
    const txt=textOf(p);
    const hasPlate=p.plate&&book.id==='wattjes-10';
    const imagePage=!txt || id==='gugel-platen'||id==='bosboom'||p.turn||p.plate||
      (id==='nazari' && p.scan>=13)||(!p.figures && txt.length<80);
    if(imagePage && !p.figures){
      const url=hasPlate?root+'figuren/10-'+p.plate+'.svg':source(p);
      const fig=illustration(url,pageName(p),'lr-plate');
      if(!hasPlate)crop(fig.querySelector('img'),p);
      article.append(fig);
    }
    const gallery=node('div','lr-gallery');
    const pending=new Map();
    for(const name of p.figures||[]){
      const num=name.split(/[.-]/)[0];
      pending.set(num,illustration(root+'figuren/'+name,'Fig. '+num,'lr-drawing'));
    }
    let blocks=txt.split(/\n+/).map(s=>s.trim()).filter(Boolean);
    const firstHeading=blocks[0]?.match(/^(.{1,20} HOOFDSTUK\.)\s+(.+)/i);
    if(firstHeading && chapter && !term && !edits[p.id]){
      blocks.shift();
      body.append(node('div','lr-kicker',firstHeading[1]),node('h2','',chapter[1]));
    }
    for(const str of blocks){
      const heading=str.length<140&&(/^(?:§\s*\d|Hoofdstuk\s+\d|[IVX]+\. )/i.test(str)||
        (str.length>4&&str===str.toUpperCase()&&/[A-Z]{4}/.test(str)));
      const caption=/^(Fig\.|Afb\.|Plaat\s|Abb\.)/i.test(str);
      if(caption){
        const group=node('div','lr-gallery');
        for(const [num,fig] of pending){
          if(new RegExp('(^|[^0-9])'+num+'(?![0-9a-z])','i').test(str)){
            group.append(fig);pending.delete(num);
          }
        }
        if(group.childElementCount){
          for(const label of group.querySelectorAll('figcaption'))label.remove();
          body.append(group);
        }
      }
      const para=node(heading?'h3':'p',caption?'lr-caption':'');
      if(caption||heading)highlight(para,str);
      else paragraph(para,str);
      if(/^[¹²³]\)/.test(str))para.classList.add('lr-footnote');
      body.append(para);
    }
    if(pending.size){
      gallery.append(...pending.values());
      body.append(gallery);
    }
    if(id==='vandepitte-1'&&p.id==='579L')body.prepend(node('p','lr-note',t('Teruggevonden blad 584 uit de map van deel III.','Recovered page 584 from the folder of volume III.')));
    if(id==='wattjes-3'&&p.folio===63)body.append(node('p','lr-note',t('Bladzijden 64 en 65 ontbreken in de bron.','Pages 64 and 65 are missing in the source.')));
    if(p.duplicate)body.prepend(node('p','lr-note',t('Tweede opname van dit blad.','Second scan of this page.')));
    article.append(body);
    if(!imagePage&&!p.figures&&!body.querySelector('.lr-reference')&&/\b(?:fig(?:uur)?|afb|abb)\.?\s*\d/i.test(txt)){
      const drawings=node('button','lr-details',t('Bekijk de tekeningen op de scan','View drawings on the scan'));
      drawings.onclick=()=>{go(i);setCompare(true)};
      article.append(drawings);
    }
    const foot=node('footer','lr-folio');
    const origin=node('a','',t('Scan ','Scan ')+p.scan+' ↗');origin.href=link(p,true);
    const status=edits[p.id]?t('Eigen versie','Your copy'):p.reviewed?t('Redactietekst','Edited text'):p.revised?t('Deels gecorrigeerde OCR','Partly corrected OCR'):txt?t('Automatische tekstherkenning','Automatic transcription'):t('Afbeelding','Image');
    foot.append(node('small','',status),node('b','',folio(p)),origin);
    article.append(foot);
    return article;
  }
  const visiblePages=()=>[...sheets.children];
  let tracking=false, printing=false;
  function extend(){
    const frag=document.createDocumentFragment();
    const end=Math.min(pages.length,count+5);
    while(count<end)frag.append(sheet(count++));
    sheets.append(frag);
  }
  function update(){
    const p=pages[current];
    $('prev').disabled=current===0;$('next').disabled=current===pages.length-1;
    $('progress').value=current;
    if(document.activeElement!==$('page'))$('page').value=folio(p);
    $('unit').textContent=p.folio?t('Blz.','Page'):'Scan';
    $('of').textContent='/ '+(p.folio?pages.findLast(q=>q.folio).folio:book.pages);
    $('bookmark').setAttribute('aria-pressed',String(!!marked(current)));
    $('scan').href=link(p,true);
    if(!$('original').hidden){
      $('open').href=link(p,true);
      $('open').querySelector('span').textContent=t('Vergroot scan ','Enlarge scan ')+p.scan+' ↗';
      const img=$('img');
      img.alt=pageName(p);
      const src=new URL(source(p),location.href).href;
      if(img.src!==src)img.src=src;
      crop(img,p);
    }
    const position=read(positionKey);
    position[id]={p:p.scan,side:side(p),t:Date.now()};
    save(positionKey,position);
    history.replaceState(null,'',link(p));
    markLink();
  }
  function go(i,match=false){
    if(!pages[i])return;
    current=count=i;
    view.scrollTop=0;sheets.replaceChildren();
    extend();
    update();
    if(match&&term){
      const hit=sheets.firstElementChild.querySelector('mark');
      if(hit)hit.scrollIntoView({block:'center'});
    }
  }
  view.addEventListener('scroll',()=>{
    if(tracking||printing)return;
    tracking=true;
    requestAnimationFrame(()=>{
      tracking=false;
      if(printing)return;
      const top=view.getBoundingClientRect().top+Math.min(130,view.clientHeight*.25);
      const sheet=visiblePages().find(s=>s.getBoundingClientRect().bottom>=top);
      if(sheet && current!==Number(sheet.dataset.i)){
        current=Number(sheet.dataset.i);update();
      }
      if(view.scrollHeight-view.scrollTop-view.clientHeight<1100&&count<pages.length)extend();
    });
  },{passive:true});
  $('next').onclick=()=>go(current+1);
  $('prev').onclick=()=>go(current-1);
  $('progress').onchange=()=>go(Number($('progress').value));
  $('progress').oninput=()=>{$('page').value=folio(pages[Number($('progress').value)])};
  $('page').onfocus=()=>$('page').select();
  $('go').onsubmit=e=>{
    e.preventDefault();
    const value=$('page').value.trim().toUpperCase();
    const n=parseInt(value,10);
    const number=pages[current].folio && /^\d+$/.test(value);
    const i=pages.findIndex(p=>number?p.folio===n:p.scan===n&&side(p)===(value.endsWith('R')?'R':'L'));
    if(i<0){message(t('Dit blad ontbreekt.','Page unavailable.'));return}
    $('page').blur();go(i);
  };
  function setCompare(on){
    $('original').hidden=!on;
    $('compare').setAttribute('aria-pressed',String(on));
    app.classList.toggle('lr-comparing',on);
    if(on)togglePanel(activePanel,false);
    update();
  }
  $('img').onerror=()=>message(t('Scan niet geladen. Controleer je verbinding.','Unable to load scan. Check your connection.'));
  $('compare').onclick=()=>setCompare($('original').hidden);
  $('share').onclick=async()=>{
    try{await navigator.clipboard.writeText(location.href);message(t('Link gekopieerd','Link copied'))}
    catch{window.prompt(t('Kopieer deze link','Copy this link'),location.href)}
  };
  $('bookmark').onclick=()=>{
    const key=pages[current].id;
    const remove=marked(current);
    marks[id]=remove?marks[id].filter(k=>k!==key):[...(marks[id]||[]),key];
    if(!save(marksKey,marks))return message(t('Opslaan mislukt','Unable to save'));
    update();contentsList();
    message(remove?t('Bladwijzer verwijderd','Bookmark removed'):t('Bladwijzer bij Inhoud gezet','Bookmark added to Contents'));
  };
  $('export').onclick=()=>{
    const md=['# '+meta.title,meta.by];
    for(const p of pages){
      md.push('## '+pageName(p),'['+t('Origineel','Source')+']('+new URL(source(p),location.href).href+')',textOf(p));
    }
    const a=node('a');a.download=id+'.md';a.href=URL.createObjectURL(new Blob([md.join('\n\n')],{type:'text/markdown;charset=utf-8'}));
    a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000);
  };
  const editor=$('editor');
  let editing;
  $('edit').onclick=()=>{
    editing=current;
    const p=pages[editing];
    $('edit-title').textContent=t('Bewerk ','Edit ')+pageName(p);
    $('draft').value=textOf(p);
    $('prompt').open=false;
    $('copied').textContent='';
    $('instruction').value=t('Corrigeer OCR-fouten. Behoud de oorspronkelijke spelling en alinea’s.','Correct OCR errors. Preserve the original spelling and paragraphs.');
    if(local && edition.volume){
      $('cad').href=cadUrl(edition.cad+'/'+p.id.slice(0,-1));
      $('cad').hidden=false;
      $('local').href=localServer+'/wattjes/reeks/#'+edition.volume+'/'+p.id;
      $('local').target='_blank';$('local').rel='noopener';$('local').hidden=false;
    }
    editor.showModal();
  };
  $('copy').onclick=async()=>{
    const prompt=[
      meta.title+' · '+pageName(pages[editing]), $('instruction').value,
      t('Geef alleen de herziene boektekst terug.','Return only the edited book text.'),
      $('draft').value
    ].join('\n\n');
    try{
      await navigator.clipboard.writeText(prompt);
      $('copied').textContent=t('Gekopieerd. Plak in je chat en zet de uitkomst terug in het tekstvak.','Copied. Paste into your chat and put the result back in the text box.');
    }catch{
      $('copied').textContent=t('Het klembord is niet beschikbaar. Selecteer de tekst hierboven.','Clipboard unavailable. Select the text above.');
    }
  };
  $('instruction').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();$('copy').click()}};
  $('undo').onclick=()=>{$('draft').value=pages[editing].text};
  editor.querySelector('form').onsubmit=e=>{
    if(e.submitter!==$('save'))return;
    const p=pages[editing],draft=$('draft').value.trim();
    const saved={...edits};
    if(!draft||draft===p.text)delete saved[p.id];else saved[p.id]=draft;
    if(!save(editsKey,saved)){e.preventDefault();alert(t('Geen opslagruimte. Kopieer eerst de tekst.','Storage full. Copy your text before closing.'));return}
    delete edits[p.id];Object.assign(edits,saved);
    go(editing);contentsList();
  };
  $('print').onclick=async()=>{
    if(printing)return;
    const old=current, range=$('range').value;
    const chapters=toc.filter(row=>!row[2]);
    const start=range==='page'?current:range==='all'?0:chapters.findLast(row=>row[0]<=current)?.[0]??0;
    const end=range==='page'?current+1:range==='all'?pages.length:chapters.find(row=>row[0]>current)?.[0]??pages.length;
    const printSheets=pages.slice(start,end).map((_,i)=>sheet(start+i));
    const images=printSheets.flatMap(el=>[...el.querySelectorAll('img')]);
    if(images.filter(img=>img.src.startsWith(catalog.raw)).length>50&&!confirm(t('Laad alle afbeeldingen om af te drukken? Dit kan veel data kosten.','Load all images for printing? This can use a lot of data.')))return;
    printing=true;
    $('print').disabled=true;
    const restore=()=>{
      printing=false;
      $('print').disabled=false;
      go(old);
    };
    try{
      sheets.replaceChildren(...printSheets);
      for(let i=0;i<images.length;i+=6){
        message(t('Afbeeldingen laden… ','Loading images… ')+i+' / '+images.length);
        await Promise.all(images.slice(i,i+6).map(img=>{
          img.loading='eager';
          if(img.complete)return;
          return new Promise(done=>{img.addEventListener('load',done);img.addEventListener('error',done)});
        }));
      }
      $('notice').hidden=true;
      if(sheets.querySelector('.lr-fail')&&!confirm(t('Enkele afbeeldingen ontbreken. Toch afdrukken?','Some images are missing. Print anyway?')))return;
      window.print();
    }finally{restore()}
  };
  document.addEventListener('keydown',e=>{
    if(editor.open||$('zoom').open||e.metaKey||e.ctrlKey||e.altKey||e.target.matches('input,textarea,select'))return;
    if(e.key==='ArrowRight')go(current+1);
    if(e.key==='ArrowLeft')go(current-1);
    if(e.key==='Escape')togglePanel(activePanel,false);
    if(e.key==='/'){e.preventDefault();togglePanel('index');$('search').focus()}
  });
  contentsList();
  go(current);
};
