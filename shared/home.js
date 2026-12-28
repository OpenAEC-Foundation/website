// Homepage: nieuws per week, toolwissel, downloadteller, sondering en contactvenster.
// window.renderNews(taal) wordt door de taalwissel in index.html aangeroepen.
(function () {
  'use strict';
  var rustig = matchMedia('(prefers-reduced-motion:reduce)').matches, taal = function () { return (document.documentElement.lang || 'nl').slice(0, 2); };
  var opTaal = [];
  window.renderNews = function () { opTaal.forEach(function (f) { f(); }); setTimeout(function () { opTaal.forEach(function (f) { f(); }); }, 0); };

  // ── downloadteller ──
  (function () {
    var g = document.querySelector('[data-dl]'), n = g && +g.textContent.replace(/\D/g, ''); if (!g) return;
    function zet() {
      g.textContent = n.toLocaleString(taal()); document.querySelector('[data-dl-balk]').style.width = Math.min(100, n / 5000) + '%';
      document.querySelector('[data-dl-goal]').hidden = n >= 500000; document.querySelector('[data-dl-done]').hidden = n < 500000;
    }
    opTaal.push(zet); zet();
    fetch('/data/downloads.json').then(function (r) { return r.json(); }).then(function (d) { if (d.grandTotal) { n = d.grandTotal; zet(); } }).catch(function () {});
  })();

  // ── toolwissel: de lijst komt uit de toolkaarten verderop op de pagina ──
  (function () {
    var w = document.querySelector('.wissel'); if (!w) return;
    var K = [].filter.call(document.querySelectorAll('.tools-grid .tool-card'), function (k) {
      return !k.classList.contains('is-soon') && !k.querySelector('[data-i18n="tools.tags.paused"]') && !/STD/.test(k.dataset.categories) && k.querySelector('.tool-thumb') && k.querySelector('.tool-icon') && k.querySelector('.tool-links a[href^="/"]');
    });
    var a = w.querySelector('.toon'), rail = w.querySelector('.rail'), p = w.querySelector('.pauze'), nu = 0, stil = false, stop = rustig, zicht = false;
    function t(k) { var c = K[k], q = function (s) { return c.querySelector(s); }; return { naam: q('h3').textContent.trim(), tekst: q('p[data-i18n]').textContent, icoon: q('.tool-icon').getAttribute('src'), beeld: q('.tool-thumb').getAttribute('src'), url: q('.tool-links a[href^="/"]').getAttribute('href') }; }
    rail.innerHTML = K.map(function (c, i) { var x = t(i); return '<button type="button" data-k="' + i + '" aria-label="' + x.naam + '" title="' + x.naam + '"><img src="' + x.icoon + '" alt=""></button>'; }).join('');
    var b = rail.querySelectorAll('button');
    function vul() { var x = t(nu); a.href = x.url; a.querySelector('img').src = x.beeld; a.querySelector('.bij img').src = x.icoon; a.querySelector('strong').textContent = x.naam; a.querySelector('em').textContent = x.tekst; }
    function toon(k) {
      nu = k; var i = new Image();
      i.onload = i.onerror = function () { if (nu !== k) return; a.classList.add('weg'); setTimeout(function () { vul(); a.classList.remove('weg'); }, 220); };
      i.src = t(k).beeld; b.forEach(function (x, j) { x.classList.toggle('aan', j === k); });
    }
    function knop() { p.querySelector('[data-pause]').hidden = stop; p.querySelector('[data-play]').hidden = !stop; }
    knop(); vul(); b[0].classList.add('aan'); opTaal.push(vul);
    b.forEach(function (x) { x.onclick = function () { stop = true; knop(); toon(+x.dataset.k); }; });
    p.onclick = function () { stop = !stop; knop(); };
    w.addEventListener('pointerenter', function () { stil = true; }); w.addEventListener('pointerleave', function () { stil = false; });
    w.addEventListener('focusin', function (e) { stil = e.target.matches(':focus-visible'); }); w.addEventListener('focusout', function () { stil = false; });
    new IntersectionObserver(function (e) { zicht = e[e.length - 1].isIntersecting; }, { threshold: .3 }).observe(w);
    setInterval(function () { if (!stop && !stil && zicht && !document.hidden) toon((nu + 1) % K.length); }, 3600);
  })();

  // ── lopende sondering bij de doorsnede ──
  (function(){var g=document.querySelector('.sond');if(!g||rustig)return;var q=[2.7, 5.6, 6.9, 6.8, 6.1, 4.4, 3.0, 2.7, 3.8, 5.4, 2.8, 1.7, 1.2, 0.9, 0.8, 0.8, 0.8, 0.8, 0.9, 0.9, 0.9, 0.8, 0.9, 0.9, 1.0, 0.9, 0.9, 0.8, 0.6, 0.6, 0.6, 0.6, 0.6, 0.5, 0.6, 0.6, 0.6, 0.6, 0.6, 0.8, 1.0, 1.0, 1.0, 1.1, 2.8, 1.8, 1.5, 1.2, 1.1, 1.1, 1.1, 1.2, 3.2, 3.8, 2.4, 1.6, 1.4, 1.2, 1.2, 1.1, 1.0, 2.9, 3.7, 15.1, 18.3, 18.9, 20.2, 20.2, 20.3, 17.3, 16.7, 15.5, 16.0, 16.0, 18.0, 18.8, 18.3, 18.3, 21.2, 20.6, 22.3, 22.6, 21.7, 23.3, 23.4, 23.0, 20.7, 20.5, 18.5, 18.3],B=-1.14,O=-14.5;
var k=g.querySelector('.kromme'),s=g.querySelector('.stang'),t=g.querySelector('.stand'),n=function(v){return v.toLocaleString(taal(),{minimumFractionDigits:1,maximumFractionDigits:1})};
function zet(p){k.style.clipPath='inset(0 0 '+(100-p*100)+'% 0)';s.style.height=p*100+'%';t.style.top=Math.min(84,Math.max(3,p*100))+'%';t.firstChild.textContent='NAP '+n(B+(O-B)*p)+' m';t.lastChild.textContent=n(q[Math.round(p*(q.length-1))])+' MPa'}
var bezig=0;zet(0);function start(){if(bezig)return;bezig=1;var b;requestAnimationFrame(function f(x){b=b||x;var p=Math.min(1,(x-b)/6000);zet(p);if(p<1)requestAnimationFrame(f);else bezig=0})}
new IntersectionObserver(function(e){if(e[e.length-1].isIntersecting)start()},{threshold:.3}).observe(g)})();

  // ── nieuws per week ──
  (function(){
  var baan=document.querySelector('.baan'),dlg=document.querySelector('dialog.wk'),inh=dlg.querySelector('.wk-in'),weken=[],nu=0,terug;
  function e(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  var TAAL=taal(),notities={};
  // Per taal: week, t/m, verbeteringen, in N tools, versie, kop release notes, ook nieuw, nieuwe projecten, lees verder, naar, nieuw en verbeterd, wijzigingen in de code, laden, fout, waarvan
  var T={nl:['Week','t/m','verbeteringen','in de tools','Versie','Release notes per tool','Ook een nieuwe versie','Nieuwe projecten','Lees verder','Naar','nieuw en verbeterd','wijzigingen in de openbare broncode','Laden...','De release notes laden niet.','Nieuw in Library, Knowledge Base en Academy','Speel de video af'],
  en:['Week','to','improvements','in the tools','Version','Release notes per tool','Also a new version','New projects','Read more','Go to','new and improved','changes in the public source code','Loading...','The release notes do not load.','New in Library, Knowledge Base and Academy','Play the video'],
  fr:['Semaine','au','améliorations','dans les outils','Version','Notes de version par outil','Également une nouvelle version','Nouveaux projets','Lire la suite','Vers','nouveautés et améliorations','modifications du code source public','Chargement...','Les notes de version ne se chargent pas.','Nouveau dans Library, Knowledge Base et Academy','Lire la vidéo'],
  tr:['Hafta','–','iyileştirme','araçlarda','Sürüm','Araç başına sürüm notları','Yeni sürümü çıkan diğer araçlar','Yeni projeler','Devamını okuyun','Git:','yeni ve iyileştirilmiş öğe','açık kaynak kodunda değişiklik','Yükleniyor...','Sürüm notları yüklenemiyor.','Library, Knowledge Base ve Academy’de yeni','Videoyu oynat'],
  es:['Semana','al','mejoras','en las herramientas','Versión','Notas de versión por herramienta','También con nueva versión','Proyectos nuevos','Leer más','Ir a','novedades y mejoras','cambios en el código fuente público','Cargando...','Las notas de versión no se cargan.','Nuevo en Library, Knowledge Base y Academy','Reproducir el vídeo'],
  de:['Woche','bis','Verbesserungen','in den Tools','Version','Versionshinweise je Tool','Ebenfalls neue Version','Neue Projekte','Weiterlesen','Zu','Neuerungen und Verbesserungen','Änderungen am öffentlichen Quellcode','Wird geladen...','Die Versionshinweise lassen sich nicht laden.','Neu in Library, Knowledge Base und Academy','Video abspielen']};
  var NAAM={nl:'Nederlands',en:'English',fr:'Français',tr:'Türkçe',es:'Español',de:'Deutsch'},V=['nl','en','fr','tr','es','de'];
  // soort: [link, namen in de volgorde van V]
  var SOORT={componenten:['/library/','componenten|components|composants|bileşen|componentes|Bauteile'],details:['/academy/details/','bouwdetails|building details|détails de construction|yapı detayı|detalles constructivos|Baudetails'],formules:['/academy/bibliotheek/formules/','formules|formulas|formules|formül|fórmulas|Formeln'],boeken:['/academy/bibliotheek/','boeken om online te lezen|books to read online|livres à lire en ligne|çevrimiçi okunabilir kitap|libros para leer en línea|Bücher zum Online-Lesen'],lessen:['/academy/','cursussen en lessen|courses and lessons|cours et leçons|kurs ve ders|cursos y lecciones|Kurse und Lektionen'],artikelen:['/wiki/','artikelen in de wiki|wiki articles|articles du wiki|wiki makalesi|artículos en la wiki|Wiki-Artikel'],skills:['/academy/ai-skills/','AI-skills|AI skills|compétences IA|yapay zekâ becerisi|habilidades de IA|KI-Skills']};
  var GROEP={walls:'wanden|walls|murs|duvar|muros|Wände',floors:'vloeren|floors|planchers|döşeme|forjados|Decken',profiles:'staalprofielen|steel sections|profilés acier|çelik profil|perfiles de acero|Stahlprofile',worldprofiles:'profielen uit andere landen|sections from other countries|profilés d’autres pays|diğer ülkelerin profilleri|perfiles de otros países|Profile aus anderen Ländern',reinforcement:'wapening|reinforcement|armatures|donatı|armaduras|Bewehrung',beams:'liggers|beams|poutres|kiriş|vigas|Träger',columns:'kolommen|columns|poteaux|kolon|pilares|Stützen',windows:'kozijnen en ramen|windows and frames|fenêtres et châssis|pencere ve kasa|ventanas y marcos|Fenster und Rahmen',timber:'hout|timber|bois|ahşap|madera|Holz',roofs:'daken|roofs|toitures|çatı|cubiertas|Dächer',foundations:'funderingen|foundations|fondations|temel|cimentaciones|Fundamente',precast:'prefab beton|precast concrete|béton préfabriqué|prefabrik beton|hormigón prefabricado|Betonfertigteile',parts:'onderdelen|parts|pièces|parça|piezas|Einzelteile',ventilation:'ventilatie|ventilation|ventilation|havalandırma|ventilación|Lüftung',plumbing:'leidingen en sanitair|pipes and sanitary ware|tuyauterie et sanitaires|boru ve vitrifiye|tuberías y sanitarios|Rohre und Sanitär',electrical:'elektra|electrical|électricité|elektrik|electricidad|Elektro',furniture:'meubels|furniture|mobilier|mobilya|mobiliario|Möbel',track:'spoor|railway track|voie ferrée|demiryolu|vía férrea|Gleis',sheetpiles:'damwanden|sheet piles|palplanches|palplanş|tablestacas|Spundwände',paving:'bestrating|paving|pavage|kaplama taşı|pavimento|Pflaster',fasteners:'bevestigingen|fasteners|fixations|bağlantı elemanı|fijaciones|Befestigungsmittel',stairs:'trappen|stairs|escaliers|merdiven|escaleras|Treppen',masonry:'metselwerk|masonry|maçonnerie|kâgir|albañilería|Mauerwerk',services:'installaties|building services|équipements techniques|tesisat|instalaciones|Haustechnik',connections:'verbindingen|connections|assemblages|birleşim|uniones|Verbindungen',systems:'bouwsystemen|building systems|systèmes constructifs|yapı sistemi|sistemas constructivos|Bausysteme',site:'terrein en bouwplaats|site and construction site|terrain et chantier|arazi ve şantiye|terreno y obra|Gelände und Baustelle',roof:'dak|roof|toit|çatı|cubierta|Dach',corner:'gevelhoek|facade corner|angle de façade|cephe köşesi|esquina de fachada|Fassadenecke',separation:'woningscheiding|party wall|mur mitoyen|konut ayırıcı duvar|medianera|Wohnungstrennung',opening:'gevelopeningen en doorbraken|openings|ouvertures|boşluk|huecos|Öffnungen',foundation:'fundering|foundation|fondation|temel|cimentación|Fundament',floor:'vloer|floor|plancher|döşeme|forjado|Decke',facade:'gevel|facade|façade|cephe|fachada|Fassade',frame:'spant|frame|portique|çerçeve|pórtico|Rahmen',bernoulli:'Bernoulli',potma:'Potma','vandepitte-1':'Vandepitte I','vandepitte-2':'Vandepitte II','vandepitte-3':'Vandepitte III'};
  function wd(s){var d=s.split('|');return d[V.indexOf(TAAL)]||d[0]}
  function x(i){return T[TAAL][i]}
  function g(n){return n.toLocaleString(TAAL)}
  function yt(b){return b&&(/youtube\.com\/watch\?v=([\w-]{11})/.exec(b.url)||[])[1]} // een bericht met een film
  function dag(d,j){var o={day:'numeric',month:'long',timeZone:'UTC'};if(j)o.year='numeric';return new Date(d+'T12:00:00Z').toLocaleDateString(TAAL,o)}
  function ber(b,k){return (TAAL!=='nl'&&b[k+'_'+TAAL])||(TAAL!=='nl'&&b[k+'_en'])||b[k]}
  function titel(w){return w.berichten[0]?ber(w.berichten[0],'titel'):g(w.totaal)+' '+x(10)}
  function md(s){return e(s).replace(/!?\[([^\]]*)\]\([^)]*\)/g,'$1').replace(/`([^`]+)`/g,'<code>$1</code>').replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/(^|[\s(])\*([^*]+)\*/g,'$1$2')}
  function laad(d){ // de regels pas ophalen als iemand een tool opent
    var w=weken[+d.dataset.w],r=w.releases[+d.dataset.r],v=d.querySelector('.regels'),s=w.id+'.'+TAAL;if(v.dataset.ok)return;v.dataset.ok=1;
    (notities[s]=notities[s]||fetch('/data/week-notes/'+s+'.json').then(function(y){if(!y.ok)throw 0;return y.json()})).then(function(y){
      v.innerHTML=y[r.bron].map(function(n){return '<p class="vs">'+x(4)+' '+e(n[0].replace(/^v/,''))+'</p><ul>'+n[1].map(function(q){return '<li>'+md(q)+'</li>'}).join('')+'</ul>'}).join('')+'<p class="naar"><a href="'+e(r.url)+'">'+x(9)+' '+e(r.naam)+'</a></p>'
    }).catch(function(){delete notities[s];delete v.dataset.ok;v.innerHTML='<p>'+x(13)+' <a href="'+e(r.url)+'">'+e(r.naam)+'</a></p>'})}
  function kaarten(){baan.innerHTML=weken.map(function(w,i){var red=w.berichten.length>0;
      return '<button type="button" class="week'+(red?'':' rel')+'" data-i="'+i+'"><span class="beeld">'+(w.beeld?'<img src="'+e(w.beeld)+'" alt="" loading="lazy">':'')+(yt(w.berichten[0])?'<i class="film-knop"></i>':'')+'</span><span class="onder"><span class="wn">'+x(0)+' '+w.nr+'<small>'+dag(w.van)+' '+x(1)+' '+dag(w.tot)+'</small></span><strong>'+e(titel(w))+'</strong><span class="ics">'+w.releases.filter(function(r){return r.icoon}).slice(0,6).map(function(r){return '<img src="'+e(r.icoon)+'" alt="" loading="lazy">'}).join('')+'<em>'+(red?g(w.totaal)+' '+x(10):g(w.verbeteringen)+' '+x(2))+'</em></span></span></button>'}).join('');stand()}
  fetch('/data/news-weeks.json').then(function(r){return r.json()}).then(function(d){weken=d;kaarten()}).catch(function(){});
  opTaal.push(function(){if(TAAL===taal())return;TAAL=taal();if(weken.length)kaarten()});
  function plaat(r){return r.beeld?'<img class="sb" src="'+e(r.beeld)+'" alt="" loading="lazy">':r.icoon?'<img src="'+e(r.icoon)+'" alt="">':'<i></i>'}
  function toon(i){nu=i;var w=weken[i],c=Object.keys(SOORT).filter(function(k){return w.collectie[k]});
    inh.lang=TAAL;
    inh.innerHTML='<p class="wd">'+x(0)+' '+w.nr+', '+dag(w.van)+' '+x(1)+' '+dag(w.tot,1)+'</p><h2 id="wk-kop">'+e(titel(w))+'</h2>'+
      '<p class="tl">'+V.map(function(l){return '<button type="button" data-l="'+l+'" lang="'+l+'" aria-label="'+NAAM[l]+'" aria-pressed="'+(l===TAAL)+'">'+l.toUpperCase()+'</button>'}).join('')+'</p>'+
      w.berichten.map(function(b,k){var v=!k&&yt(b);return (v?'<a class="film" data-yt="'+v+'" href="'+e(b.url)+'" aria-label="'+x(15)+': '+e(ber(b,'titel'))+'"><img src="'+e(b.beeld)+'" alt=""><i class="film-knop"></i></a>':'')+'<a class="ber'+(k?'':' eerst')+'" href="'+e(b.url)+'">'+(!v&&(b.beeld||(!k&&w.beeld))?'<img src="'+e(b.beeld||w.beeld)+'" alt="">':'')+'<span>'+(k?'<strong>'+e(ber(b,'titel'))+'</strong>':'')+e(ber(b,'tekst'))+' <u>'+(v?'YouTube':x(8))+'</u></span></a>'}).join('')+
      (w.berichten.length?'<h3 class="tot"><strong>'+g(w.totaal)+'</strong> '+x(10)+'</h3>':'')+(w.wijzigingen?'<p class="cw">'+g(w.wijzigingen)+' '+x(11)+'</p>':'')+
      (c.length?'<h3>'+x(14)+'</h3><div class="aw">'+c.map(function(k){var q=w.collectie[k],s=Object.keys(q.groepen).sort(function(a,b){return q.groepen[b]-q.groepen[a]});return '<a href="'+SOORT[k][0]+'"><b>'+g(q.aantal)+'</b><span><strong>'+wd(SOORT[k][1])+'</strong>'+s.slice(0,6).map(function(z){return GROEP[z]?g(q.groepen[z])+' '+wd(GROEP[z]):''}).filter(Boolean).join(', ')+'</span></a>'}).join('')+'</div>':'')+
      (w.verbeteringen?'<h3>'+g(w.verbeteringen)+' '+x(2)+' '+x(3)+'</h3><div class="rn">'+w.releases.map(function(r,k){if(!r.verbeteringen)return '';var kop=plaat(r)+'<span>'+e(r.naam)+'<small>'+x(4)+' '+e(r.versie.replace(/^v/,''))+'</small></span><em>'+g(r.verbeteringen)+'</em>';
        return w.notities?'<details data-w="'+i+'" data-r="'+k+'"><summary>'+kop+'</summary><div class="regels"><p>'+x(12)+'</p></div></details>':'<a class="rk" href="'+e(r.url)+'">'+kop+'</a>'}).join('')+'</div>':'')+
      (function(o){var m=o.filter(function(r){return r.beeld}),z=o.filter(function(r){return !r.beeld});return o.length?'<h3>'+x(6)+'</h3>'+(m.length?'<div class="rn">'+m.map(function(r){return '<a class="rk" href="'+e(r.url)+'">'+plaat(r)+'<span>'+e(r.naam)+(/^v?\d/.test(r.versie)?'<small>'+x(4)+' '+e(r.versie.replace(/^v/,''))+'</small>':'')+'</span></a>'}).join('')+'</div>':'')+(z.length?'<p class="np">'+z.map(function(r){return '<a href="'+e(r.url)+'">'+e(r.naam)+'</a>'}).join(', ')+'</p>':''):''})(w.releases.filter(function(r){return !r.verbeteringen}))+
      (w.nieuw.length?'<h3>'+x(7)+'</h3><p class="np">'+w.nieuw.map(function(n){return '<a href="'+e(n.url)+'">'+e(n.naam)+'</a>'}).join(', ')+'</p>':'')+
      '<p class="blader">'+(i<weken.length-1?'<button type="button" data-n="1">&#8592; '+x(0)+' '+weken[i+1].nr+'</button>':'<span></span>')+(i>0?'<button type="button" data-n="-1">'+x(0)+' '+weken[i-1].nr+' &#8594;</button>':'')+'</p>';dlg.scrollTop=0;inh.querySelectorAll('details').forEach(function(d){d.addEventListener('toggle',function(){if(d.open)laad(d)})})}
  baan.addEventListener('click',function(ev){var b=ev.target.closest('.week');if(!b)return;toon(+b.dataset.i);dlg.showModal();var f=ev.target.closest('.beeld')&&inh.querySelector('a.film');if(f)f.click()});
  dlg.addEventListener('close',function(){var f=inh.querySelector('iframe');if(f)f.remove()});
  inh.addEventListener('click',function(ev){var b=ev.target.closest('[data-n]');if(b){toon(nu+ +b.dataset.n);dlg.querySelector('.dicht').focus();return}b=ev.target.closest('[data-l]');if(b){TAAL=b.dataset.l;kaarten();toon(nu);inh.querySelector('[data-l="'+TAAL+'"]').focus()}});
  var p=document.querySelectorAll('.pijlen button');
  function stand(){p[0].disabled=baan.scrollLeft<8;p[1].disabled=baan.scrollLeft+baan.clientWidth>baan.scrollWidth-8}
  p.forEach(function(b){b.onclick=function(){baan.scrollBy({left:+b.dataset.w*Math.max(320,baan.clientWidth*.75),behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}});
  baan.addEventListener('scroll',stand,{passive:true});addEventListener('resize',stand);
  // ── contactvenster ──
  var ct=document.querySelector('dialog.ct');
  function open(){if(!ct.open)ct.showModal()}
  addEventListener('hashchange',function(){if(location.hash==='#contact')open()});
  document.querySelector('.ct-knop').onclick=open;
  document.addEventListener('click',function(ev){if(ev.target.closest('a[href="#contact"],a[href="/#contact"]')){ev.preventDefault();open()}});
  if(location.hash==='#contact')open();
  document.querySelectorAll('dialog.wk,dialog.ct').forEach(function(d){d.querySelector('.dicht').onclick=function(){d.close()};d.addEventListener('click',function(ev){if(ev.target===d)d.close()})});
})();
})();
