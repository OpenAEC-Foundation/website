/*
 * Omslagen van de boeken buiten de reeks van Wattjes, in dezelfde huisstijl: linnen met goudopdruk en een tekening uit het boek zelf.
 *
 *   python scripts/build-boekomslagen.py <map> && node scripts/build-boekomslagen.cjs <map> [boek …]
 *
 * Nodig: playwright. Titels en kleuren staan in boekomslagen.json. Schrijft academy/bibliotheek/omslag/<boek>.jpg (640 x 896).
 */
const fs=require('fs'),{chromium}=require('playwright');const [S,...alleen]=process.argv.slice(2);
const T=Object.fromEntries(Object.entries(JSON.parse(fs.readFileSync(__dirname+'/boekomslagen.json','utf8'))).filter(([b])=>(!alleen.length||alleen.includes(b))&&fs.existsSync(`${S}/g-${b}.png`)));
const goud='linear-gradient(118deg,#b88c45 0%,#efd798 28%,#cfa75c 48%,#f6e5b4 64%,#bd9149 100%)';
const lin=`<svg style="position:absolute;inset:0;mix-blend-mode:overlay;opacity:.42" width="600" height="840"><filter id="m"><feTurbulence type="fractalNoise" baseFrequency=".09 .95" numOctaves="2" seed="4"/><feColorMatrix values="1.5 0 0 0 -.25 1.5 0 0 0 -.25 1.5 0 0 0 -.25 0 0 0 0 .5"/></filter><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".95 .09" numOctaves="2" seed="9"/><feColorMatrix values="1.5 0 0 0 -.25 1.5 0 0 0 -.25 1.5 0 0 0 -.25 0 0 0 0 .5"/></filter><rect width="600" height="840" filter="url(#m)"/><rect width="600" height="840" filter="url(#n)"/></svg>`;
const omslag=([id,b])=>{const u=`url(data:image/png;base64,${fs.readFileSync(`${S}/g-${id}.png`,'base64')})`,a=b.auteur||'',lang=Math.max(...b.titel.split('\n').map(r=>r.length));
return `<div class="b" id="${id}" style="background-color:${b.kleur}">${lin}
<div style="position:absolute;inset:26px;border:1.5px solid #cfab62"></div><div style="position:absolute;inset:32px;border:.6px solid #cfab62"></div>
<div class="g" style="top:64px;font-size:19px;letter-spacing:${a.length>24?'.12em;text-indent:.12em':'.24em;text-indent:.24em'}">${a}</div>
<div style="position:absolute;left:64px;right:64px;top:${a?122:86}px;height:${a?482:518}px;background:${goud};-webkit-mask:${u} center/contain no-repeat"></div>
<div class="g" style="top:612px;height:126px;display:flex;align-items:center;justify-content:center;font-size:${b.titel.split('\n').length>2?31:lang>20?35:lang<14?46:40}px;line-height:1.08;white-space:pre-line">${b.titel}</div>
<div class="g" style="bottom:58px;font-size:${/^[IVX]+$/.test(b.voet||'')?22:18}px;letter-spacing:.16em;text-indent:.16em">${b.voet||''}</div></div>`};
(async()=>{fs.writeFileSync(S+'/omslagen.html',`<meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&display=block"><style>body{margin:0;background:#e9e7e3;display:grid;grid-template-columns:repeat(5,600px);gap:44px;padding:44px;width:3176px}.b{position:relative;width:600px;height:840px;overflow:hidden}.g{position:absolute;width:100%;text-align:center;font-family:'Cormorant Garamond';font-weight:600;font-variant-numeric:lining-nums;background:${goud};-webkit-background-clip:text;color:transparent}</style>`+Object.entries(T).map(omslag).join(''));
const br=await chromium.launch(),p=await br.newPage({viewport:{width:3264,height:1812},deviceScaleFactor:640/600});await p.goto('file:///'+S+'/omslagen.html',{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
for(const n of Object.keys(T))await p.locator('#'+n).screenshot({path:`${__dirname}/../academy/bibliotheek/omslag/${n}.jpg`,type:'jpeg',quality:88});await br.close()})()
