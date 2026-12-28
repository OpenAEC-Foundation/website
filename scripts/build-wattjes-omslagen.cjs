/*
 * Omslagen van de reeks van Wattjes: linnen met goudopdruk, met een tekening uit het boek zelf.
 *
 *   python scripts/build-wattjes-omslagen.py <map> && node scripts/build-wattjes-omslagen.cjs <map>
 *
 * Nodig: playwright. Schrijft academy/bibliotheek/omslag/wattjes-<n>.jpg (640 x 896).
 */
const fs=require('fs'),{chromium}=require('playwright');const S=process.argv[2];
const T={1:['Muren en\nschoorsteenen','I','#5a2a20'],2:['Schoorsteenen,\nhaarden en smidsen','II','#2b2b2e'],3:['Funderingen,\nkelders, rioleeringen','III','#4a3b2a'],4:['Ramen, deuren,\nkozijnen','IV','#1d3a35'],5:['Betimmeringen\nen leidingen','V','#3f4428'],6:['Vloeren, kolommen\nen skeletbouw','VI','#2d4250'],7:['Gewelven','VII','#1c2b45'],8:['Trappen\nen liften','VIII','#3b2740'],9:['Dakconstructies en\ndakbedekkingen','IX','#1f4148'],10:['Kapconstructies,\ntorens en koepels','X','#4a1f22']};
const goud='linear-gradient(118deg,#b88c45 0%,#efd798 28%,#cfa75c 48%,#f6e5b4 64%,#bd9149 100%)';
const lin=`<svg style="position:absolute;inset:0;mix-blend-mode:overlay;opacity:.42" width="600" height="840"><filter id="m"><feTurbulence type="fractalNoise" baseFrequency=".09 .95" numOctaves="2" seed="4"/><feColorMatrix values="1.5 0 0 0 -.25 1.5 0 0 0 -.25 1.5 0 0 0 -.25 0 0 0 0 .5"/></filter><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".95 .09" numOctaves="2" seed="9"/><feColorMatrix values="1.5 0 0 0 -.25 1.5 0 0 0 -.25 1.5 0 0 0 -.25 0 0 0 0 .5"/></filter><rect width="600" height="840" filter="url(#m)"/><rect width="600" height="840" filter="url(#n)"/></svg>`;
const b=n=>{const[t,r,k]=T[n],u=`url(data:image/png;base64,${fs.readFileSync(`${S}/g${n}.png`,'base64')})`;return `<div class="b" id="b${n}" style="background-color:${k}">${lin}
<div style="position:absolute;inset:26px;border:1.5px solid #cfab62"></div><div style="position:absolute;inset:32px;border:.6px solid #cfab62"></div>
<div class="g" style="top:64px;font-size:19px;letter-spacing:.24em;text-indent:.24em">J.G. WATTJES</div>
<div style="position:absolute;left:64px;right:64px;top:122px;height:482px;background:${goud};-webkit-mask:${u} center/contain no-repeat"></div>
<div class="g" style="top:634px;height:88px;display:flex;align-items:center;justify-content:center;font-size:39px;line-height:1.1;white-space:pre-line">${t}</div>
<div class="g" style="bottom:58px;font-size:22px;letter-spacing:.12em;text-indent:.12em">${r}</div></div>`};
(async()=>{fs.writeFileSync(S+'/goud.html',`<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&display=block"><style>body{margin:0;background:#e9e7e3;display:grid;grid-template-columns:repeat(5,600px);gap:44px;padding:44px;width:3176px}.b{position:relative;width:600px;height:840px;overflow:hidden}.g{position:absolute;width:100%;text-align:center;font-family:'Cormorant Garamond';font-weight:600;background:${goud};-webkit-background-clip:text;color:transparent}</style>`+Object.keys(T).map(b).join(''));
const br=await chromium.launch(),p=await br.newPage({viewport:{width:3264,height:1812},deviceScaleFactor:640/600});await p.goto('file:///'+S+'/goud.html',{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
for(const n of Object.keys(T))await p.locator('#b'+n).screenshot({path:`${__dirname}/../academy/bibliotheek/omslag/wattjes-${n}.jpg`,type:'jpeg',quality:88});await br.close()})()
