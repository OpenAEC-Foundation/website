// Doorlopende boekuitgave. De scanlezer blijft apart bereikbaar via &scan=1.
window.leesBoek = async function (app) {
  'use strict';
  const query = new URLSearchParams(location.search);
  const id = query.get('boek');
  if (!/^[a-z0-9-]+$/.test(id)) throw Error('boek');
  const lang = app.dataset.lang, en = lang !== 'nl';
  // Op de Duitse pagina staat shared/boek3d/duits.js klaar: Engelse tekst → Duits.
  const t = (nl, english) => en ? window.boekDuits?.[english] || english : nl;
  const root = '/data/leesboeken/';
  const get = async url => {
    const response = await fetch(url);
    if (!response.ok) throw Error(response.status);
    return response.json();
  };
  // Nagebouwd boek: elk blad met echte tekst op de oorspronkelijke plaats (scripts/build-boekopmaak.py).
  const [catalog, edition, setting] = await Promise.all([
    get(app.dataset.data), get(root+id+'.json?v='+app.dataset.edition),
    get(root+'opmaak/'+id+'.json?v='+app.dataset.edition).catch(()=>null)
  ]);
  // Tekeningen met een 3D-model (scripts/build-boek3d.cjs).
  const shapes = setting ? await get(root+'3d/'+id+'.json?v='+app.dataset.edition).catch(()=>({})) : {};
  const english3d = en && window.boek3dLaden ? await boek3dLaden.titels(id,app.dataset.edition) : s=>s;
  const models = new Map(Object.entries(shapes.figuren||{}).map(([file,title])=>[file,english3d(title)]));
  const book = catalog.books.find(b=>b.id===id);
  if (!book || edition.id!==id || !edition.pages.length) throw Error('uitgave');
  const meta = book[lang];
  const {pages,toc} = edition;
  // Bladzijnummers die bij het nabouwen op het blad zelf zijn gevonden.
  for(const p of pages)if(setting?.folio?.[p.id])p.folio=setting.folio[p.id];
  const wattjes = /^wattjes-/.test(id);
  // Boeken met een vertaling naast het blad: data/leesboeken/vertaling/<boek>.en.json en .de.json, per bladzijde.
  const hasEnglish = ['gugel-tekst'].includes(id);
  let english = null;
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
  const positionKey='openaec-boeken-positie', prefsKey=setting?'openaec-leesstijl-boek':'openaec-leesstijl', editsKey='openaec-redactie-'+id;
  const last = read(positionKey)[id];
  const prefs = read(prefsKey);
  const edits = read(editsKey);
  const blocksOf = p => setting && typeof edits[p.id]!=='string' ? setting.pages[p.id] : null;
  const plain = new Map();
  function textOf(p){
    if(typeof edits[p.id]==='string')return edits[p.id];
    const blocks=blocksOf(p);
    if(!blocks?.length)return p.text;
    if(!plain.has(p.id))plain.set(p.id,blocks.map(b=>b[b.length-1]).filter(Boolean).join('\n\n'));
    return plain.get(p.id);
  }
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
  if(query.get('blz')){
    const i=pages.findIndex(p=>p.folio===Number(query.get('blz')));
    if(i>=0)current=i;
  }
  // Het boek begint bij zijn eigen band; sommige scans hebben daarvoor nog een leeg beeld.
  const first=setting?Math.max(0,pages.findIndex(p=>p.id===setting.cover)):0;
  if(current<0) current=setting?first:edition.start;
  current=Math.max(first,current);
  const icons = {
    back:'M19 12H5m7-7-7 7 7 7', left:'m15 6-6 6 6 6', right:'m9 6 6 6-6 6',
    list:'M4 5h16M4 12h16M4 19h16', close:'M6 6l12 12M6 18 18 6',
    find:'M16 16l5 5M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0',
    copy:'M9 15l6-6m-5-2 2-2a5 5 0 0 1 7 7l-2 2m-3 3-2 2a5 5 0 0 1-7-7l2-2',
    scan:'M3 4h18v16H3zM3 15l6-6 5 5 3-3 4 4', mark:'M6 3h12v18l-6-4-6 4z',
    split:'M3 4h18v16H3zM12 4v16M6 8h3m-3 4h3m-3 4h3',
    spread:'M12 5v15M12 5c-3-2-6-2-9-1v15c3-1 6-1 9 1 3-2 6-2 9-1V4c-3-1-6-1-9 1z',
    print:'M6 9V3h12v6M6 18H3V9h18v9h-3M6 14h12v7H6z',
    edit:'m4 16 13-13 4 4-13 13-5 1zM14 6l4 4',
    language:'M3 6h11M8.5 3.5V6M12 6c-1 4-4 7-8 9M5 9c1 3 4 5 7 6m0 6 4.5-11L21 21m-7.6-3.5h6.2'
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
      ${setting?btn('spread','spread',t('Twee bladen','Two pages')):''}
      ${hasEnglish?btn('translate','language',t('Engels','English')):''}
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
          ${setting?range('zoomed',t('Grootte van het blad','Page size'),60,260,10,100)+`<label${setting.vectors?.length?'':' hidden'}><input id="lr-vector" type="checkbox"> ${t('Alle tekeningen gedigitaliseerd tonen','Show all drawings digitised')}</label>`:''}
          <label>${t('Lettertype','Typeface')}<select id="lr-font"><option value="book">Georgia</option><option value="classic">Times New Roman</option><option value="sans">Arial</option></select></label>
          ${range('size',t('Lettergrootte','Type size'),13,32,1,20)}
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
      <section id="lr-english" lang="en" tabindex="0" aria-label="${t('Engelse vertaling','English translation')}" hidden></section>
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
    <dialog id="lr-zoom"><form method="dialog"><button aria-label="${t('Sluiten','Close')}">${icon('close')}</button><button type="button" id="lr-digital" hidden></button><button type="button" id="lr-3d" hidden>${t('Bekijk in 3D','View in 3D')}</button><button type="button" id="lr-place" hidden>${t('Ga naar de plaats in het boek','Go to its place in the book')}</button><a id="lr-detail" target="_blank" rel="noopener" hidden>IFCCAD ↗</a><a id="lr-file" target="_blank" rel="noopener">${t('Volledige afbeelding','Full image')} ↗</a></form><p id="lr-zoom-text"></p><div id="lr-zoom-view" tabindex="0"><img alt="" draggable="false"></div><div class="lr-zoom-bar"><button type="button" id="lr-smaller" aria-label="${t('Uitzoomen','Zoom out')}">−</button><output id="lr-scale">100%</output><button type="button" id="lr-larger" aria-label="${t('Inzoomen','Zoom in')}">+</button><button type="button" id="lr-fit">${t('Passend','Fit')}</button><span>${t('Ctrl + scrollen om te zoomen, slepen om te verschuiven','Ctrl + scroll to zoom, drag to move')}</span></div></dialog>`;
  function extraFile(file,label){
    const a=node('a','',label);
    a.href=download(file);
    $('downloads').append(a);
  }
  if(setting&&window.boekEpub){
    const b=node('button','','↓ '+t('Boek als EPUB','Book as EPUB'));
    Object.assign(b.dataset,{epub:id,version:app.dataset.edition,busy:t('EPUB maken','Making EPUB'),fail:t('Niet gelukt, probeer opnieuw','Failed, try again')});
    b.type='button';$('downloads').append(b);boekEpub.bind($('downloads'));
  }
  if(setting){
    const a=node('a','',t('Tekeningen: IFCCAD en SVG','Drawings: IFCCAD and SVG'));
    a.href=library+'tekeningen/?boek='+id;
    $('downloads').append(a);
  }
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
  narrow.addEventListener('change',()=>{togglePanel(activePanel,!narrow.matches);if(setting)go(current)});
  const fields=setting?['paper','zoomed','vector']:['size','margin','line','cols','paper','font','justify','rules'];
  const defaults=setting?{paper:'white',zoomed:100,vector:false}
    :{size:20,margin:11,line:1.55,cols:'1',paper:'ivory',font:'book',justify:false,rules:false};
  function layout(){
    const anchor=sheets.querySelector('[data-i="'+current+'"]');
    const before=anchor?.getBoundingClientRect().top;
    for(const k of fields){
      const input=$(k);
      prefs[k]=input.type==='checkbox'?input.checked:input.value;
    }
    app.dataset.paper=prefs.paper;
    if(setting){
      app.style.setProperty('--zoom',prefs.zoomed/100);
      $('zoomedout').value=prefs.zoomed+'%';
      if(anchor)view.scrollTop+=anchor.getBoundingClientRect().top-before;
      save(prefsKey,prefs);
      return;
    }
    const fonts={book:'Georgia, "Liberation Serif", serif',classic:'"Times New Roman",serif',sans:'Arial,sans-serif'};
    app.style.setProperty('--reading-font',fonts[prefs.font]);
    app.style.setProperty('--reading-size',prefs.size+'px');
    app.style.setProperty('--leading',prefs.line);
    app.style.setProperty('--edge',prefs.margin+'%');
    app.style.setProperty('--columns',prefs.cols);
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
  configure(setting?{...defaults,...prefs}:prefs);
  app.classList.toggle('lr-set',!!setting);
  if(setting){
    // Letters die het dichtst bij het zetsel van het boek liggen.
    const fonts=node('link');fonts.rel='stylesheet';
    const zetsel={
      modern:['Old+Standard+TT:ital,wght@0,400;0,700;1,400','"Old Standard TT","Century Schoolbook",Georgia,serif'],
      times:['Tinos:ital,wght@0,400;0,700;1,400','"Times New Roman",Tinos,"Liberation Serif",serif'],
      baskerville:['Baskervville:ital,wght@0,400;0,700;1,400','Baskervville,Baskerville,Georgia,serif'],
      garamond:['EB+Garamond:ital,wght@0,500;0,700;1,500','"EB Garamond",Garamond,Georgia,serif'],
      schreefloos:['Carlito:ital,wght@0,400;0,700;1,400','Calibri,Carlito,sans-serif']}[setting.letter];
    fonts.href='https://fonts.googleapis.com/css2?family='+(zetsel?zetsel[0]:'Goudy+Bookletter+1911&family=Sorts+Mill+Goudy:ital@0;1')+'&display=swap';
    if(zetsel){app.style.setProperty('--zetsel',zetsel[1]);app.style.setProperty('--zetsel-cijfer',zetsel[1]);app.style.setProperty('--zetsel-dik',{modern:'.016em',baskerville:'.02em'}[setting.letter]||'0')}
    document.head.append(fonts);
    for(const k of ['size','line','margin','cols','font','justify','rules'])$(k).closest('label').hidden=true;
    app.style.setProperty('--reading-font','Georgia, "Liberation Serif", serif');
    $('vector').addEventListener('change',()=>{digital.clear();shown.clear();for(const box of sheets.querySelectorAll('.lr-figure'))paint(box)});
  }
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
        const txt=[textOf(p),english?.pages[p.id]||''].find(x=>x.toLowerCase().includes(term));
        if(!txt)return;
        const at=txt.toLowerCase().indexOf(term);
        item(i,(at>45?'…':'')+txt.slice(Math.max(at-45,0),at+term.length+74)+'…','lr-hit');
        hits++;
      });
      $('result').textContent=hits+t(' leesbladen gevonden',' pages found');
    }else{
      $('result').textContent='';
      pages.forEach((p,i)=>{if(marked(i))item(i,'◆ '+pageName(p),'lr-flag')});
      item(first,(setting?t('Voorblad','Cover'):t('Eerste scan','First scan')),'lr-special');
      for(const [n,[i,title,level]] of toc.entries()) item(i,en&&english?.toc[n]||english3d(title),level?'lr-sub':'lr-heading');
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
  // Het venster met één tekening: zoomen op de muis, verschuiven door te slepen.
  const lens={scale:1,fit:1,shown:null};
  function resize(scale,x,y){
    const view=$('zoom-view'), img=view.firstElementChild, box=view.getBoundingClientRect();
    if(!img.naturalWidth)return;
    x=(x??box.left+box.width/2)-box.left;y=(y??box.top+box.height/2)-box.top;
    const old=img.getBoundingClientRect(), px=(x+box.left-old.left)/(old.width||1), py=(y+box.top-old.top)/(old.height||1);
    lens.scale=Math.min(16,Math.max(1,scale));
    img.style.width=img.naturalWidth*lens.fit*lens.scale+'px';
    img.style.height=img.naturalHeight*lens.fit*lens.scale+'px';
    const now=img.getBoundingClientRect();
    view.scrollLeft+=now.left+px*now.width-box.left-x;
    view.scrollTop+=now.top+py*now.height-box.top-y;
    $('scale').textContent=Math.round(lens.scale*100)+'%';
    view.classList.toggle('lr-big',lens.scale>1);
  }
  function fitZoom(){
    const view=$('zoom-view'), img=view.firstElementChild;
    if(!img.naturalWidth||!$('zoom').open)return;
    lens.fit=Math.min(view.clientWidth/img.naturalWidth,view.clientHeight/img.naturalHeight);
    resize(lens.scale);
  }
  {
    const view=$('zoom-view'), touches=new Map();
    let drag=null, pinch=0;
    view.firstElementChild.onload=fitZoom;
    addEventListener('resize',fitZoom);
    $('larger').onclick=()=>resize(lens.scale*1.4);
    $('smaller').onclick=()=>resize(lens.scale/1.4);
    $('fit').onclick=()=>resize(1);
    // Ook naast de tekening mag Ctrl+scrollen niet de hele pagina vergroten.
    $('zoom').addEventListener('wheel',e=>{
      if(!e.ctrlKey&&!e.metaKey)return;
      e.preventDefault();
      const step=e.deltaMode===1?e.deltaY*33:e.deltaY;
      resize(lens.scale*Math.exp(-Math.max(-150,Math.min(150,step))*.0025),e.clientX,e.clientY);
    },{passive:false});
    view.ondblclick=e=>resize(lens.scale>1?1:3,e.clientX,e.clientY);
    view.onkeydown=e=>{
      const to={'+':1.4,'=':1.4,'-':1/1.4,'0':0}[e.key];
      if(to===undefined||e.ctrlKey||e.metaKey)return;
      e.preventDefault();resize(to?lens.scale*to:1);
    };
    const spread=()=>{const [a,b]=[...touches.values()];return [Math.hypot(a.x-b.x,a.y-b.y),(a.x+b.x)/2,(a.y+b.y)/2]};
    view.onpointerdown=e=>{
      if(e.button)return;
      touches.set(e.pointerId,{x:e.clientX,y:e.clientY});view.setPointerCapture(e.pointerId);
      if(touches.size===2)pinch=spread()[0];
      drag={x:e.clientX,y:e.clientY};view.classList.add('lr-drag');
    };
    view.onpointermove=e=>{
      if(!touches.has(e.pointerId))return;
      touches.set(e.pointerId,{x:e.clientX,y:e.clientY});
      if(touches.size===2){const [d,x,y]=spread();if(pinch)resize(lens.scale*d/pinch,x,y);pinch=d;return}
      if(!drag)return;
      view.scrollLeft-=e.clientX-drag.x;view.scrollTop-=e.clientY-drag.y;drag={x:e.clientX,y:e.clientY};
    };
    view.onpointerup=view.onpointercancel=e=>{touches.delete(e.pointerId);pinch=0;drag=null;view.classList.remove('lr-drag')};
  }
  // De scan van een tekening, uitgeknipt uit de ondergrond van het blad.
  async function scanOf(file){
    const pid=file.slice(0,4), ground=new Image();
    ground.src=folder+pid+'.webp'+stamp;
    const [data]=await Promise.all([plate(pid),ground.decode()]);
    const [,x,y,w,h]=data.f.find(f=>f[0]===file), c=node('canvas');
    c.width=Math.ceil(w);c.height=Math.ceil(h);
    const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);
    g.drawImage(ground,data.b[0]-x,data.b[1]-y);
    return c.toDataURL();
  }
  // 3D-model bij een tekening; de viewer wordt pas geladen als iemand hem opent.
  const has3d=file=>models.has(file);
  function open3d(file){
    const name=file.replace(/\.\w+$/,'');
    boek3dLaden.boek(id,app.dataset.edition,file).then(()=>{if($('zoom').open)$('zoom').close();boek3dViewer.open({boek:id,file,titel:(setting.figures[file][1].length?'Fig. '+setting.figures[file][1].join(', ')+'. ':'')+models.get(file),en,scan:scanOf(file),naam:id+'-'+name,link:[t('Alle 3D-modellen','All 3D models'),library+'modellen/?boek='+id],stap:d=>{const all=[...models.keys()];open3d(all[(all.indexOf(file)+d+all.length)%all.length])}})})
      .catch(()=>message(t('3D niet geladen. Probeer het opnieuw.','3D unavailable. Try again.')));
  }
  function zoom(src,caption){
    const img=$('zoom').querySelector('img');
    const file=setting?.figures[src]?src:null;
    const vector=file?isDigital(file)&&drawingUrl(file)+stamp:src;
    // Bij het wisselen tussen scan en tekening blijft de uitsnede staan.
    if(lens.shown!==src){lens.shown=src;lens.scale=1}
    $('zoom-text').textContent=img.alt=file?captionOf(file):caption;
    $('digital').hidden=!file||scanOnly(file);
    $('place').hidden=!file;
    $('3d').hidden=!file||!has3d(file);$('3d').onclick=()=>open3d(file);
    if(file){
      $('digital').textContent=vector?t('Toon de scan','Show the scan'):t('Digitaliseren','Digitise');
      $('digital').onclick=()=>{setDigital(file,!vector);zoom(file)};
      $('place').onclick=()=>{$('zoom').close();showDrawing(file)};
    }
    if(vector){img.src=vector;$('file').href=vector}
    else{
      // De scan van deze tekening: knip haar uit de ondergrond van het blad.
      img.removeAttribute('src');$('file').removeAttribute('href');
      scanOf(file).then(url=>{if($('zoom-text').textContent===captionOf(file)&&!isDigital(file))img.src=url}).catch(()=>message(t('Beeld niet geladen.','Image unavailable.')));
    }
    $('file').hidden=!vector;
    const own=!file&&src.match(/\/figuren\/([0-9a-z-]+)\.svg$/);
    $('detail').hidden=!own;
    if(own){
      $('detail').href=src;$('detail').textContent='↓ IFCCAD';
      $('detail').onclick=e=>{e.preventDefault();boekIfccad.bewaar(root,id,own[1]+'.svg','?v='+app.dataset.edition,'').catch(()=>message(t('Niet gelukt, probeer opnieuw.','Failed, try again.')))};
    }
    if(!$('zoom').open){lens.scale=1;$('zoom').showModal();fitZoom()}
  }
  function showDrawing(file){
    const i=pageOfDrawing(file);
    if(i<0)return;
    go(i);
    const page=sheets.querySelector('[data-i="'+i+'"]');
    page?.ready?.then(()=>{
      const fig=[...page.querySelectorAll('.lr-figure')].find(f=>f.dataset.file===file);
      if(fig){fig.scrollIntoView({block:'center'});choose(fig)}
    });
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
  const drawings=new Map();
  if(setting){
    for(const [file,[,nums]] of Object.entries(setting.figures))for(const n of nums)if(!drawings.has(n))drawings.set(n,file);
  }
  const findDrawing=n=>drawings.get(n)||drawings.get(n.replace(/[a-z]$/,''))||drawings.get(n+'a');
  const drawingUrl=file=>root+'figuren/'+id+'/'+file;
  const pageOfDrawing=file=>pages.findIndex(p=>p.id===file.slice(0,4));
  const captions=new Map();
  if(setting)for(const blocks of Object.values(setting.pages))for(const b of blocks)if(b[0]==='f')captions.set(b[1],english3d(b[2]));
  const roman={I:1,II:2,III:3,IV:4,V:5,VI:6,VII:7,VIII:8,IX:9,X:10};
  const volumeOf=s=>roman[s.replace(/l/g,'I')]||Number(s)||0;
  const wiki=en?'/en/wiki/':'/wiki/';
  // Begrippen met een eigen artikel in de wiki; per blad één keer gelinkt.
  const terms=setting?[
    [/\b(?:Prof\. )?(?:Ir\. )?J\. ?G\. Wattjes\b/,'auteurs/jg-wattjes/'],[/\bstabiliteit\b/i,'stabiliteit/'],
    [/\bwinddruk(?:king)?\b|\bwindbelasting\b/i,'windbelasting/'],[/\bsneeuw(?:last|belasting|druk)\b/i,'sneeuwbelasting/'],
    [/\bbrandvrij(?:e|heid)?\b|\bbrandwerend(?:e|heid)?\b/i,'brandwerendheid/'],[/\bgrondonderzoek\b|\bsondeeringen?\b|\bgrondboringen?\b/i,'sonderingen-en-grondonderzoek/'],
    [/\btrapgevels?\b/i,'oud-hollandse-trapgevels/'],[/\bgoth?iek(?:e)?\b|\bgothische?\b/i,'1230-1560-gotiek/'],[/\brenaissance\b/i,'1525-1630-renaissance/'],
    [/\bRomaansche?\b/,'romaans-950-1250/'],[/\bbarok\b/i,'1600-1750-barok/'],[/\btrillingen\b/i,'trillingen/'],[/\bdoorbuiging\b/i,'vervormingseisen/']
  ]:[];
  const REF=/\b(?:Deel\s+([IVXl]{1,4}|\d{1,2})\b(?:,?\s*\(?(?:zie\s+)?fig\.\s*(\d{1,3}\s?[a-z]?)\b)?|figg?\.\s*(\d{1,3}\s?[a-z]?\b(?:(?:\s*(?:—|–|-|,|\ben\b)\s*)(?:\d{1,3}\s?[a-z]?|[a-z])\b(?!\s*(?:mm|cm|m)\b))*)|blz?\.\s*(\d{1,3})\b|§\s*(\d{1,2})\b)/gi;
  function anchor(href,run,title){
    const a=vec('a',{class:'lr-reference',href});
    if(title){const label=vec('title',{});label.textContent=title;a.append(label)}
    if(run)a.onclick=e=>{if(e.ctrlKey||e.metaKey||e.shiftKey)return;e.preventDefault();run()};
    return a;
  }
  // Begint het boek per paragraaf opnieuw te tellen, dan is de dichtstbijzijnde figuur met dat nummer bedoeld.
  const los=setting?.nummers==='los', byNumber=new Map();
  if(los)for(const [file,[,nums]] of Object.entries(setting.figures))for(const n of nums)byNumber.set(n,[...byNumber.get(n)||[],file]);
  function nearest(n,at){
    const row=(byNumber.get(n)||[]).map(f=>[Math.abs(pageOfDrawing(f)-at),f]).sort((a,b)=>a[0]-b[0])[0];
    return row&&row[0]<=8?anchor(link(pages[pageOfDrawing(row[1])]),()=>zoom(row[1]),captionOf(row[1])):null;
  }
  // Eigen nummering: 13.03.07 of A-12.
  const EIGEN={punt:/\b(?:figg?(?:uur|uren|\.)?\s*)?(\d{1,2}\.\d\d\.\d\d)\b/gi,letter:/\bfig(?:uur|uren|\.)\s*([A-H]-\d{1,3}[a-z]?)\b/g}[setting?.nummers];
  function figureLink(n){
    const file=findDrawing(n.toLowerCase().replace(/\s/g,''));
    if(!file){
      // Bijschrift niet herkend: spring naar het blad waar de vorige of volgende figuur staat.
      const base=parseInt(n,10), near=[1,-1,2,-2,3,-3].map(d=>findDrawing(String(base-d))).find(Boolean);
      const i=near?pageOfDrawing(near):-1;
      return i<0?null:anchor(link(pages[i]),()=>go(i),t('Op of bij ','On or near ')+pageName(pages[i]));
    }
    return anchor(link(pages[pageOfDrawing(file)]),()=>zoom(file),captionOf(file));
  }
  // Verwijzingen in de tekst van een blad: [van, tot, maak], waarbij maak(tekst) de link geeft.
  function references(text,at0=0){
    const spots=[], seen=new Set(), found=[], punt=Boolean(EIGEN);
    if(punt)for(const m of text.matchAll(EIGEN))if(findDrawing(m[1]))found.push([m.index,m.index+m[0].length,()=>anchor(link(pages[pageOfDrawing(findDrawing(m[1]))]),()=>zoom(findDrawing(m[1])),captionOf(findDrawing(m[1])))]);
    for(const m of text.matchAll(REF))if(!punt||!m[3])spots.push([m.index,m.index+m[0].length,m]);
    for(const [re,to] of terms){
      if(seen.has(to))continue;
      const m=text.match(re);
      if(!m||spots.some(s=>m.index<s[1]&&m.index+m[0].length>s[0]))continue;
      seen.add(to);spots.push([m.index,m.index+m[0].length,null,to]);
    }
    spots.sort((a,b)=>a[0]-b[0]);
    let at=0, other=0;
    for(const [from,to,m,page] of spots){
      if(from<at)continue;
      const str=text.slice(from,to);
      // 'Deel IX, fig. 650, blz. 235': ook de bladzijde hoort bij dat andere deel.
      if(!/^[\s,;()]*(?:en |blz?\.)?\s*$/.test(text.slice(at,from)))other=0;
      at=to;
      const add=make=>found.push([from,to,make]);
      if(other&&m&&(m[3]||m[4])){
        const n=(m[3]||m[4]).match(/\d+\s?[a-z]?/)[0].replace(/\s/g,''), v=other;
        add(()=>anchor('?boek=wattjes-'+v+(m[3]?'&fig=':'&blz=')+n,null,t('Open deel ','Open volume ')+v));
      }else if(page){
        add(()=>anchor(wiki+page,null,t('Lees meer in de wiki','Read more in the wiki')));
      }else if(m[1]){
        const v=volumeOf(m[1]);
        other=wattjes&&v>=1&&v<=10&&v!==edition.volume?v:0;
        if(other)add(()=>anchor('?boek=wattjes-'+v+(m[2]?'&fig='+m[2].replace(/\s/g,''):''),null,t('Open deel ','Open volume ')+v));
      }else if(m[3]){
        // Elk nummer in 'fig. 54, 55 en 57b' is een eigen link; het eerste neemt 'fig.' mee.
        let first=true;
        for(const part of str.matchAll(/\d{1,3}\s?[a-z]?\b/g)){
          found.push([first?from:from+part.index,from+part.index+part[0].length,()=>los?nearest(part[0].toLowerCase().replace(/\s/g,''),at0):figureLink(part[0])]);
          first=false;
        }
      }else if(m[4]){
        const i=pages.findIndex(p=>p.folio===Number(m[4]));
        if(i>=0)add(()=>anchor(link(pages[i]),()=>go(i),pageName(pages[i])));
      }else{
        const row=toc.find(x=>new RegExp('^§\\s*'+m[5]+'\\b').test(x[1]));
        if(row)add(()=>anchor(link(pages[row[0]]),()=>go(row[0]),row[1]));
      }
    }
    return found;
  }

  // ---- Het blad zoals het in het boek staat ----
  const NS='http://www.w3.org/2000/svg';
  const vec=(tag,attributes)=>{const n=document.createElementNS(NS,tag);for(const k in attributes)n.setAttribute(k,attributes[k]);return n};
  const folder=root+'bladen/'+id+'/', stamp='?v='+app.dataset.edition;
  const plates=new Map(), digital=new Set(), shown=new Set();
  const plate=pid=>{
    if(!plates.has(pid))plates.set(pid,setting.sizes[pid]?get(folder+pid+'.json'+stamp).catch(e=>{plates.delete(pid);throw e}):Promise.resolve(null));
    return plates.get(pid);
  };
  const isPhoto=file=>file.endsWith('.webp');
  const captionOf=file=>captions.get(file)||(setting.figures[file][1].length?'Fig. '+setting.figures[file][1].join(', '):t('Tekening','Drawing'));
  // Een foto, of een tekening die nog niet gedigitaliseerd is, blijft scan.
  const scanOnly=file=>isPhoto(file)||!setting.vectors?.includes(file);
  const isDigital=file=>!scanOnly(file)&&(prefs.vector?!shown.has(file):digital.has(file));
  function setDigital(file,on){
    if(prefs.vector)shown[on?'delete':'add'](file);
    else digital[on?'add':'delete'](file);
    for(const box of sheets.querySelectorAll('.lr-figure'))if(box.dataset.file===file)paint(box);
  }
  function paint(box){
    const file=box.dataset.file, on=isDigital(file);
    let img=box.querySelector('img');
    if(on&&!img){
      img=new Image();img.alt='';img.src=drawingUrl(file)+stamp;
      img.onload=()=>box.classList.add('lr-vector');
      img.onerror=()=>{img.remove();message(t('Tekening niet geladen. Probeer het opnieuw.','Drawing unavailable. Try again.'))};
      box.querySelector('button').prepend(img);
    }
    if(!on){img?.remove();box.classList.remove('lr-vector')}
    if(box.classList.contains('lr-chosen'))choose(box);
  }
  // Menu bij de gekozen tekening.
  const menu=node('div','lr-menu');
  function choose(box){
    unchoose();
    const file=box.dataset.file, on=isDigital(file);
    box.classList.add('lr-chosen');
    const add=(label,run,cls='')=>{const b=node('button',cls,label);b.type='button';b.onclick=e=>{e.stopPropagation();run()};menu.append(b)};
    menu.replaceChildren();
    if(isPhoto(file))menu.append(node('span','',t('Foto','Photo')));
    else if(!scanOnly(file))add(on?t('Toon de scan','Show the scan'):t('Digitaliseren','Digitise'),()=>setDigital(file,!on),'lr-main');
    if(has3d(file))add(t('Bekijk in 3D','View in 3D'),()=>open3d(file),scanOnly(file)?'lr-main':'');
    add(t('Vergroten','Enlarge'),()=>zoom(file));
    if(on){const a=node('a','',t('Download SVG','Download SVG'));a.href=drawingUrl(file);a.download=id+'-'+file;menu.append(a);
      if(setting.ifccad?.includes(file)){const c=node('a','','IFCCAD');c.href=a.href.replace(/svg$/,'ifccad');c.download=a.download.replace(/svg$/,'ifccad');menu.append(c)}
      else if(window.boekIfccad)add('IFCCAD',()=>boekIfccad.bewaar(root,id,file,stamp).catch(()=>message(t('Tekening niet geladen.','Drawing unavailable.'))))}
    menu.classList.toggle('lr-below',parseFloat(box.style.top)<6);
    menu.classList.toggle('lr-right',parseFloat(box.style.left)>55);
    box.append(menu);
  }
  function unchoose(){
    menu.remove();
    for(const b of sheets.querySelectorAll('.lr-chosen'))b.classList.remove('lr-chosen');
  }
  view.addEventListener('click',e=>{if(!e.target.closest('.lr-figure'))unchoose()});
  function words(svg,data,at0){
    // Eén doorlopende tekst met de plaats van elk woord, voor verwijzingen en zoeken.
    let text='';
    const at=[];
    data.t.forEach(([y,size,kind,row],n)=>row.forEach(([x,width,str,style],k)=>{
      const broken=k===row.length-1&&/[a-zà-ÿ]-$/.test(str)&&n<data.t.length-1;
      const part=broken?str.slice(0,-1):str;
      at.push({from:text.length,to:text.length+part.length,x,y,width,size,str,style,line:n,last:k===row.length-1});
      text+=part+(broken?'':' ');
    }));
    if(term){
      const lower=text.toLowerCase();
      for(let i=lower.indexOf(term);i>=0;i=lower.indexOf(term,i+term.length)){
        for(const w of at)if(w.from<i+term.length&&w.to>i){
          const n=Math.max(1,w.to-w.from), a=Math.max(0,i-w.from)/n, b=Math.min(1,(i+term.length-w.from)/n);
          svg.append(vec('rect',{class:'lr-hitmark',x:w.x+a*w.width-1,y:w.y-w.size*.75,width:(b-a)*w.width+2,height:w.size}));
        }
      }
    }
    const links=references(text,at0);
    let line,group;
    for(const w of at){
      if(line!==w.line){line=w.line;group=vec('g',{});svg.append(group)}
      const el=vec('text',{x:w.x,y:w.y,'font-size':w.size,textLength:w.width,lengthAdjust:'spacingAndGlyphs'});
      const style=['','lr-i','lr-b','','lr-off','lr-off','lr-off','lr-off'][w.style]||'';
      const cls=[style,/\d/.test(w.str)?'lr-d':''].filter(Boolean).join(' ');
      if(cls)el.setAttribute('class',cls);
      el.textContent=w.str;
      const ref=links.find(l=>l[0]<w.to&&l[1]>w.from);
      const a=ref?.[2]();
      if(a){a.append(el);group.append(a);if(w.style>3)a.append(vec('path',{class:'lr-line',d:'M'+w.x+' '+(w.y+3)+'h'+w.width}))}
      else group.append(el);
    }
  }
  function setSheet(i,p){
    const article=node('article','lr-sheet lr-page '+((p.folio?p.folio%2===0:side(p)==='L')?'lr-verso':'lr-recto'));
    article.lang=book.lang;article.dataset.i=i;
    article.setAttribute('aria-label',pageName(p));
    const size=setting.sizes[p.id]||setting.sizes[pages[edition.start].id];
    const band=p.id===setting.cover||!setting.pages[p.id].length&&i>pages.length-4;
    if(p.id===setting.cover)article.classList.add('lr-cover');
    // Op een telefoon vallen de lege marges weg, zodat de letters zo groot mogelijk zijn.
    const tight=narrow.matches&&!band?[size[0]*.075,size[1]*.05]:[0,0];
    const w=size[0]-2*tight[0], h=size[1]-2*tight[1];
    const face=node('div','lr-face');
    face.style.aspectRatio=w+'/'+h;
    article.append(face);
    const place=(el,[x,y,ww,hh])=>Object.assign(el.style,{left:100*(x-tight[0])/w+'%',top:100*(y-tight[1])/h+'%',width:100*ww/w+'%',height:100*hh/h+'%'});
    article.ready=plate(p.id).then(data=>{
      if(!data)return;
      if(data.b){
        const img=new Image();img.alt=data.t.length?'':pageName(p);img.className='lr-ground';img.src=folder+p.id+'.webp'+stamp;
        img.onerror=()=>face.append(node('span','lr-fail',t('Beeld niet geladen. Open de scan of probeer het opnieuw.','Image unavailable. Open the scan or try again.')));
        place(img,data.b);face.append(img);
      }
      const svg=vec('svg',{viewBox:[tight[0],tight[1],w,h].join(' '),class:'lr-type'});
      words(svg,data,i);
      face.append(svg);
      for(const [file,...box] of data.f){
        const fig=node('div','lr-figure');fig.dataset.file=file;
        place(fig,box);
        const b=node('button','lr-pick');b.type='button';
        b.setAttribute('aria-label',captionOf(file));b.title=scanOnly(file)?captionOf(file):t('Klik om te digitaliseren','Click to digitise');
        b.onclick=()=>fig.classList.contains('lr-chosen')?unchoose():choose(fig);
        fig.append(b);face.append(fig);
        if(has3d(file)){const d=node('button','lr-3d','3D');d.type='button';d.setAttribute('aria-label',t('Bekijk in 3D: ','View in 3D: ')+captionOf(file));d.onclick=e=>{e.stopPropagation();open3d(file)};fig.append(d)}
        if(isDigital(file))paint(fig);
      }
    }).catch(()=>{
      const again=node('button','lr-fail',t('Blad niet geladen. Probeer opnieuw.','Page not loaded. Try again.'));
      again.onclick=()=>go(i);face.append(again);
    });
    if(p.duplicate)article.append(node('p','lr-note',t('Tweede opname van dit blad.','Second scan of this page.')));
    if(id==='wattjes-3'&&p.folio===63)article.append(node('p','lr-note',t('Bladzijden 64 en 65 ontbreken in de bron.','Pages 64 and 65 are missing in the source.')));
    return article;
  }
  // Kopieer geselecteerde woorden als gewone tekst met spaties en regeleinden.
  sheets.addEventListener('copy',e=>{
    const selection=getSelection();
    if(!selection.rangeCount)return;
    const part=selection.getRangeAt(0).cloneContents();
    if(!part.querySelector?.('text'))return;
    const groups=[...part.querySelectorAll('g')];
    const row=g=>[...g.querySelectorAll('text')].map(x=>x.textContent).join(' ');
    e.clipboardData.setData('text/plain',groups.length?groups.map(row).filter(Boolean).join('\n'):row(part));
    e.preventDefault();
  });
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
    const p=pages[i];
    if(blocksOf(p))return setSheet(i,p);
    const article=node('article','lr-sheet');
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
    $('prev').disabled=current===first;$('next').disabled=current===pages.length-1;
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
    showEnglish();
    const position=read(positionKey);
    position[id]={p:p.scan,side:side(p),t:Date.now()};
    save(positionKey,position);
    history.replaceState(null,'',link(p));
    markLink();
  }
  const wide=matchMedia('(min-width: 1180px)');
  const spreadOn=()=>setting&&prefs.spread!==false&&wide.matches&&$('original').hidden&&$('english').hidden;
  function spread(){
    if(!setting)return;
    app.classList.toggle('lr-spread',spreadOn());
    $('spread').setAttribute('aria-pressed',String(spreadOn()));
    $('spread').hidden=!wide.matches;
  }
  if(setting){
    $('spread').onclick=()=>{prefs.spread=!spreadOn();save(prefsKey,prefs);if(prefs.spread){if(!$('original').hidden)setCompare(false);if(!$('english').hidden)setEnglish(false)}spread();go(current)};
    wide.addEventListener('change',()=>{spread();go(current)});
  }
  function go(i,match=false){
    if(!pages[i])return;
    i=Math.max(first,i);
    spread();
    current=count=i;
    // Begin bij het linkerblad van het paar.
    if(spreadOn()&&i>1&&pages[i].folio%2===1&&pages[i-1].folio===pages[i].folio-1)count=i-1;
    const from=count;
    view.scrollTop=0;sheets.replaceChildren();
    extend();
    update();
    if(match&&term){
      const page=sheets.children[i-from];
      const jump=()=>page.querySelector('mark,.lr-hitmark')?.scrollIntoView({block:'center'});
      page.ready?page.ready.then(jump):jump();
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
      if(sheet && current!==Number(sheet.dataset.i) && !(spreadOn()&&current===Number(sheet.dataset.i)+1)){
        current=Number(sheet.dataset.i);update();
      }
      if(view.scrollHeight-view.scrollTop-view.clientHeight<1100&&count<pages.length)extend();
    });
  },{passive:true});
  const turn=way=>{
    const pair=spreadOn()&&current>1&&pages[current].folio;
    const at=pair&&pages[current].folio%2===1?current-1:current;
    go(Math.max(first,Math.min(pages.length-1,pair?at+2*way:current+way)));
  };
  $('next').onclick=()=>turn(1);
  $('prev').onclick=()=>turn(-1);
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
  // De vertaling van het blad dat in beeld is. Een regel in hoofdletters is een kop.
  function showEnglish(){
    const box=$('english');
    if(box.hidden||!english||box.dataset.shows===pages[current].id+' '+term)return;
    const p=pages[current], text=english.pages[p.id];
    box.dataset.shows=p.id+' '+term;
    const label=english.lang===lang||!en?t('Engelse vertaling','English translation'):t('Engelse vertaling, de Duitse volgt','English translation, German will follow');
    box.lang=english.lang;
    box.replaceChildren(node('p','lr-kind',label+' · '+pageName(p)));
    for(const part of (text||'').split(/\n\s*\n/).filter(Boolean)){
      const head=part.length<120&&part===part.toUpperCase()&&/[A-Z]{3}/.test(part);
      const el=node(head?'h3':'p');highlight(el,part);box.append(el);
    }
    if(!text)box.append(node('p','lr-kind',t('Op dit blad staat geen tekst.','There is no text on this page.')));
    box.append(node('p','lr-kind',t('Vertaald uit het Nederlands met hulp van AI. Zie je een fout? Meld hem via Feedback.','Translated from the Dutch with the help of AI. Found a mistake? Tell us through Feedback.')));
    box.scrollTop=0;
  }
  async function setEnglish(on,keep=true){
    if(on&&!english){
      const load=name=>get(root+'vertaling/'+id+'.'+name+'.json?v='+app.dataset.edition);
      try{english=lang==='de'&&await load('de').catch(()=>null)||await load('en')}
      catch{return message(t('Vertaling niet geladen. Controleer je verbinding.','Unable to load the translation. Check your connection.'))}
      contentsList();
    }
    if(on&&!$('original').hidden)setCompare(false);
    $('english').hidden=!on;
    $('translate').setAttribute('aria-pressed',String(on));
    app.classList.toggle('lr-comparing',on);
    if(keep){prefs.english=on;save(prefsKey,prefs)}
    if(setting&&app.classList.contains('lr-spread')!==!!spreadOn()){spread();go(current)}
    update();
  }
  if(hasEnglish)$('translate').onclick=()=>setEnglish($('english').hidden);
  function setCompare(on){
    if(on&&!$('english').hidden)setEnglish(false,false);
    $('original').hidden=!on;
    $('compare').setAttribute('aria-pressed',String(on));
    app.classList.toggle('lr-comparing',on);
    if(on)togglePanel(activePanel,false);
    if(setting&&app.classList.contains('lr-spread')!==!!spreadOn()){spread();go(current)}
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
  function sourceText(p){
    const kept=edits[p.id];
    delete edits[p.id];
    const text=textOf(p);
    if(kept!==undefined)edits[p.id]=kept;
    return text;
  }
  $('undo').onclick=()=>{$('draft').value=sourceText(pages[editing])};
  editor.querySelector('form').onsubmit=e=>{
    if(e.submitter!==$('save'))return;
    const p=pages[editing],draft=$('draft').value.trim();
    const saved={...edits};
    if(!draft||draft===sourceText(p).trim())delete saved[p.id];else saved[p.id]=draft;
    if(!save(editsKey,saved)){e.preventDefault();alert(t('Geen opslagruimte. Kopieer eerst de tekst.','Storage full. Copy your text before closing.'));return}
    delete edits[p.id];Object.assign(edits,saved);
    go(editing);contentsList();
  };
  $('print').onclick=async()=>{
    if(printing)return;
    const old=current, range=$('range').value;
    const chapters=toc.filter(row=>!row[2]);
    const start=range==='page'?current:range==='all'?first:chapters.findLast(row=>row[0]<=current)?.[0]??first;
    const end=range==='page'?current+1:range==='all'?pages.length:chapters.find(row=>row[0]>current)?.[0]??pages.length;
    const printSheets=pages.slice(start,end).map((_,i)=>sheet(start+i));
    await Promise.all(printSheets.map(el=>el.ready));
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
    if(e.key==='ArrowRight')turn(1);
    if(e.key==='ArrowLeft')turn(-1);
    if(e.key==='Escape')togglePanel(activePanel,false);
    if(e.key==='/'){e.preventDefault();togglePanel('index');$('search').focus()}
  });
  contentsList();
  go(current);
  // In de Engelse en de Duitse lezer staat de vertaling vanzelf aan, op een telefoon na een tik op de knop.
  if(hasEnglish&&(prefs.english??(en&&wide.matches)))setEnglish(true,false);
  const wanted=query.get('fig');
  if(wanted&&setting){
    const file=findDrawing(wanted)||findDrawing(wanted.toLowerCase());
    if(file)showDrawing(file)
  }
};
