// Hoe de gebouwen buiten het stationsgebied eruitzien. LICHT (licht, mist, schaduw, kern()) komt uit omgeving.js.
// Een dak heeft per vlak een kleur uit de luchtfoto en een materiaal (MATERIAAL hieronder); de pannen, leien, banen en ribben tekent de shader zelf, langs de goot van dat vlak.
// De gevels zijn een schatting uit gebruik, bouwjaar en maat, want gevelfoto's zijn er niet.
// Zie bouw/huisverf.py. Zonder die gegevens (het stationsgebied, of een tegel die opnieuw gebouwd is) blijft het simpele raamraster over.
import { perPand } from './stadsdeuren.js?v=304400';
export const SOORT = ['onbekend', 'binnenstad', 'arbeiderswoning', 'jaren 30', 'naoorlogs rijtje', 'nieuwer rijtje', 'flat', 'kantoor', 'hal', 'schuur', 'kerk', 'school of zorg'];
// kleuren van de gevels: 0-13 baksteen, 16-19 pleister of verf, 22-24 beton en panelen, 26-31 plaat; bouw/huisverf.py kiest per rijtje
export const STEEN = [[162, 104, 78], [148, 92, 72], [132, 89, 72], [108, 77, 66], [124, 96, 78], [97, 78, 66], [152, 123, 93], [182, 155, 118], [195, 177, 147], [166, 122, 99], [131, 118, 104], [146, 140, 131], [80, 78, 78], [201, 196, 184], [152, 108, 84], [170, 136, 106],
  [218, 215, 207], [210, 201, 180], [186, 185, 180], [208, 189, 148], [190, 152, 128], [160, 156, 148], [178, 174, 165], [146, 144, 138], [74, 76, 80], [110, 112, 114], [170, 172, 173], [205, 205, 200], [90, 94, 98], [84, 104, 133], [88, 106, 92], [182, 172, 150]];
export const MATERIAAL = ['onbekend', 'keramische pan', 'betonpan', 'leien', 'bitumen', 'grind', 'metaal', 'sedum', 'golfplaat'];
const FOTOMAAT = 2.5; // beeldpunten per meter in de dakfoto, zie PD in bouw/huisverf.py
export const huisVerf = (KOP, LICHT) => {
  // vE: bij een muur meters langs de gevel en de lengte, bij een dak meters langs de goot en helling op, of de plek in de dakfoto in meters. vX en vY: zie 'gegevens' hieronder
  const HUIS_V = KOP + `layout(location=0) in vec3 q; layout(location=1) in uint k; layout(location=2) in vec2 g; layout(location=3) in vec3 n; layout(location=4) in uint th; layout(location=5) in vec2 e; layout(location=6) in uint x; layout(location=7) in uint y;
const vec3 STEEN[32]=vec3[32](${STEEN.map(k => `vec3(${k.map(v => (v / 255).toFixed(3))})`)});
uniform mat4 PV; uniform vec4 los; out vec3 vP; out vec2 vE; flat out uint vX, vY; flat out vec4 tk; flat out vec3 vN, kl; flat out vec3 mt;
void main(){ bool wand=(k>>15&1u)>0u; vP=q*los.w+los.xyz; vN=n; vX=x; vY=y; vE=e*655.35; kl=x==0u||wand&&(y>>15&1u)==0u?vec3(k>>10&31u,k>>5&31u,k&31u)/31.:wand?STEEN[y&31u]*(.91+.026*float(y>>5&7u)):vec3(y&255u,y>>8&255u,y>>16&255u)/255.; tk=vec4(vec3(th>>10&31u,th>>5&31u,th&31u)/31.,th>>15&1u); mt=vec3(wand,g.x*los.w+los.z,g.y*.01); gl_Position=PV*vec4(vP,1.); }`;
  const HUIS_F = KOP + 'flat in vec3 kl, mt; flat in vec4 tk; in vec2 vE; flat in uint vX, vY; uniform sampler2D dakT; uniform vec3 dakM;' + LICHT + `
// deel van een beeldpunt van p meter dat bedekt is door [a,b], en door [a,b] in elke periode B; zo flikkert er niets, ook niet heel ver weg
float balk(float x, float a, float b, float p){ return b<=a?0.:clamp((min(x+p*.5,b)-max(x-p*.5,a))/p,0.,1.); }
float som(float x, float B, float a, float w){ return floor(x/B)*w+clamp(mod(x,B)-a,0.,w); }
float rij(float x, float B, float a, float b, float p){ return b<=a?0.:(som(x+p*.5,B,a,b-a)-som(x-p*.5,B,a,b-a))/p; }
float een(float x, float B, float p, float w){ return rij(x+w*.5,B,0.,w,p); } // een lijn van w breed op elke B
struct Vak { float B; vec4 x; vec2 y; }; // twee ramen (x van tot, van tot) in elk vak van B breed, y onder en boven
float gat(Vak v, vec2 q, vec2 p, float m){ return (rij(q.x,v.B,v.x.x-m,v.x.y+m,p.x)+(v.x.w>v.x.z?rij(q.x,v.B,v.x.z-m,v.x.w+m,p.x):0.))*balk(q.y,v.y.x-m,v.y.y+m,p.y); }
vec3 steen(vec3 c, vec2 q, vec2 p, float st){ float z=clamp(1.5-max(p.x/.21,p.y/.0625)*1.7,0.,1.); vec2 s=vec2(q.x/.21,q.y/.0625); s.x+=.5*mod(floor(s.y),2.); float v=max(een(q.y,.0625,p.y,.011),een(q.x+.105*mod(floor(s.y),2.),.21,p.x,.011)), r=h13(vec3(floor(s),st*37.));
  return c*mix(1.,mix(.78,1.2,r)*(1.03-.02*sin(q.y*9.)),z)*mix(vec3(1.),vec3(.8,.83,.86),v*z); }
// ---- dak: vE is meters langs de goot en helling op; elk patroon is gemiddeld 1 en vervaagt als het kleiner wordt dan een beeldpunt, dan flikkert er van ver niets ----
void dak(inout vec3 N, inout vec3 c, inout float spiegel, inout float vis, float pix, float g0){
  uint m=vX>>5&15u; vec2 q=vE, dx=dFdx(q), dy=dFdy(q), p=max(vec2(length(vec2(dx.x,dy.x)),length(vec2(dx.y,dy.y))),vec2(1e-3)); float zd=float(vX>>13&255u)/255., oud=float(vX>>9&15u)/15., ho=float(vY>>24)*.25, dt=dx.x*dy.y-dx.y*dy.x;
  vec3 X=dFdx(vP), Y=dFdy(vP), T=normalize(X*dy.y-Y*dx.y)*sign(dt), D=normalize(Y*dx.x-X*dy.x)*sign(dt); // T: langs de goot, D: helling op
  c=max(mix(vec3(dot(c,vec3(.3,.55,.15))),c,m==1u?1.3:1.1),0.)*(m==1u?vec3(.86,.79,.72):vec3(.725,.715,.7)); float wolk=fbm(vec3(q*vec2(.55,.3),zd*40.),g0);
  if(m==1u||m==2u){ // pannen: een golf per pan (keramisch) of twee (beton); de onderrand van elke rij golft mee en valt over de rij eronder
    float w=m==1u?.215:.3, l=m==1u?.32:.34, zx=clamp(1.5-p.x/w*2.6,0.,1.), zy=clamp(1.5-p.y/l*2.2,0.,1.), a=q.x/w*6.2832*(m==1u?1.:2.), bol=m==1u?cos(a)*.8+cos(a*2.)*.2:cos(a), hel=m==1u?-(sin(a)*.8+sin(a*2.)*.4)*.75:-sin(a)*.5;
    float y=q.y+(m==1u?.024:.014)*bol*zx; vec2 ce=floor(vec2(q.x/w,y/l)); float f=fract(y/l), r=h13(vec3(ce,zd*91.)), r2=h13(vec3(ce.yx,zd*53.)); N=normalize(N-T*hel*zx-D*.16*zy*smoothstep(.0,.12,f)*smoothstep(.3,.12,f)); c*=1.+.17*bol*zx;
    c*=1.-.62*rij(y,l,l*.9,l,p.y)+.062; c*=1.+.16*zy*(smoothstep(.0,.05,f)*smoothstep(.16,.05,f)-.06); c*=1.+(r-.5)*mix(.18,.4,oud)*zx*zy; c*=mix(vec3(1.),mix(vec3(1.08,.98,.88),vec3(.92,1.01,1.1),r2),(m==1u?.8:.4)*zx*zy);
    float vuil=smoothstep(.42,.75,wolk)*oud; c*=1.-.2*vuil+.07*oud; c=mix(c,vec3(.12,.125,.06),.4*oud*smoothstep(.55,.8,fbm(vec3(q*vec2(1.7,2.6),zd*17.),g0+1.6))*clamp(1.3-p.y*1.3,0.,1.)); } // donkere aanslag en wat mos
  else if(m==3u){ // leien in halfsteens verband, elk net iets anders van kleur en stand
    float w=.2, l=.155, ry=floor(q.y/l), qx=q.x+w*.5*mod(ry,2.), z=clamp(1.5-max(p.x/w,p.y/l)*2.2,0.,1.); vec2 ce=vec2(floor(qx/w),ry); float r=h13(vec3(ce,zd*91.)), r2=fract(r*37.); c*=1.+(r-.5)*.42*z; N=normalize(N+(T*(r2-.5)*.09+D*(fract(r2*17.)-.5)*.07)*z);
    c*=1.-.5*max(een(q.y,l,p.y,.014),.7*een(qx,w,p.x,.008))+.035; spiegel=.07; c*=mix(.93,1.07,wolk); }
  else if(m==4u){ // bitumen: banen van een meter met een naad, hier en daar een plek waar water blijft staan
    float ry=floor(q.y), qx=q.x+h13(vec3(ry,zd*31.,2.))*7.5; c*=1.-.24*een(q.y,1.,p.y,.035)-.16*een(qx,7.5,p.x,.035)+.012; c*=mix(.95,1.05,h13(vec3(ry,floor(qx/7.5),zd*61.))*clamp(1.5-p.y,0.,1.)+.5*(1.-clamp(1.5-p.y,0.,1.)));
    float plas=fbm(vec3(q*.22,zd*23.),g0); c*=1.-.06*smoothstep(.5,.62,plas)+.05*smoothstep(.44,.5,plas)*smoothstep(.56,.5,plas); float z=clamp(1.4-pix/.05,0.,1.); c*=1.+(fbm(vP*11.,g0+3.4)-.5)*.5*z; c*=mix(.94,1.06,wolk); }
  else if(m==5u){ // grind
    float z=clamp(1.4-pix/.035,0.,1.), z1=clamp(1.3-pix/.3,0.,1.); vec3 k=floor(vP*26.); float r=h13(k); c*=1.+(r-.5)*.75*z; c*=mix(vec3(1.),mix(vec3(1.1,1.,.86),vec3(.9,.98,1.1),fract(r*43.)),.6*z); c*=1.+(fbm(vP*3.1,g0+1.6)-.5)*.5*z1; c*=mix(.9,1.1,fbm(vec3(q*.3,zd*23.),g0)); }
  else if(m==6u||m==8u){ // staalplaat of zink met ribben, en golfplaat
    float B=m==8u?.177:zd<.3?.5:.3, zx=clamp(1.5-p.x/B*2.4,0.,1.), f=fract(q.x/B); if(m==8u){ N=normalize(N+T*sin(f*6.2832)*.6*zx); c*=1.+.12*cos(f*6.2832)*zx; c*=1.-.3*een(q.y,1.45,p.y,.03)+.006; c*=mix(.84,1.12,fbm(vec3(q*vec2(1.3,.35),zd*17.),g0)); }
    else { float br=zd<.3?.05:.085; N=normalize(N+T*(smoothstep(0.,.03/B,f)*smoothstep(.06/B,.03/B,f)*-.9+smoothstep((br+.03)/B,(br+.06)/B,f)*smoothstep((br+.09)/B,(br+.06)/B,f)*.9)*zx); c*=1.-.3*een(q.x-br-.09,B,p.x,.03)+.3*.03/B; c*=1.-.2*een(q.y,6.,p.y,.03); c*=mix(.93,1.06,wolk); spiegel=.12; } }
  else if(m==7u){ float a=fbm(vec3(q*1.1,zd*19.),g0+.8), b=fbm(vec3(q*4.3,zd*7.),g0+2.); c*=mix(vec3(.8,1.05,.6),mix(vec3(1.45,.95,.75),vec3(1.2,1.2,.62),b),smoothstep(.42,.6,a))*(.75+.5*b); } // sedum
  else c*=mix(.86,1.14,fbm(vP*.8,g0));
  if(m<4u&&ho>1.5) c*=1.-.1*smoothstep(1.1,0.,q.y)+.05*smoothstep(ho-1.,ho,q.y); // onderaan blijft het langer nat en wordt het vuiler
  c*=mix(.95,1.05,fbm(vP*.21,g0)); }
// ---- bedrijfshal: staalplaat of panelen op een plint, met per vak van 6 tot 7 meter een overheaddeur, een raam of niets ----
void hal(inout vec3 N, inout vec3 c, inout vec3 gloei, inout float spiegel, float h, vec2 p, float L, float top, int fu, float jr, float zd, float z2, float z3, float basis, float g0, int stof){
  bool laag0=basis<.4; float x=vE.x, z4=fract(zd*51.7+.27), z5=fract(zd*77.1+.63); vec3 T=vec3(-N.y,N.x,0.); bool steen_=jr<1990.&&z4<.7, liggend=jr>1994.&&z2>.45; // onderaan metselwerk bij oudere hallen; liggende panelen bij nieuwere
  if(!laag0&&top-basis<2.8&&L>5.){ float ro=max(een(x,1.,p.x,.06),1.-balk(h,basis+.35,top-.25,p.y)); c=mix(vec3(.12,.15,.16)*(.8+.4*z3),vec3(.5,.51,.5),ro); spiegel=.35*(1.-ro); return; } // opstaande lichtkap op het dak
  vec3 k=z3<.34?vec3(.4,.41,.41):z3<.47?vec3(.095,.103,.115):z3<.68?vec3(.58,.58,.55):z3<.75?vec3(.11,.155,.235):z3<.87?vec3(.46,.42,.34):z3<.92?vec3(.13,.18,.14):vec3(.5,.52,.54); if(top>15.&&k.b>k.r*1.4||top>15.&&k.g>k.r*1.25) k=vec3(.5,.5,.48); k*=.88+.24*z5; if(stof>=0) k=c; // kleur gemeten, of anders geschat
  vec3 ac=z5<.24?vec3(.08,.13,.24):z5<.31?vec3(.23,.05,.04):z5<.68?vec3(.1,.105,.115):vec3(.6,.6,.58); // tweede kleur: rand, deuren
  float hp=stof==0?99.:!laag0?-9.:steen_?z2<.55?1.1:min(2.7,top*.45):.45; vec3 w=k; float vak=floor(x/6.);
  if(liggend){ float r=mod(h,1.), z=clamp(1.5-p.y/.5,0.,1.); w*=1.-.34*een(h,1.,p.y,.035)-.22*een(x,6.,p.x,.04)+.013; w*=mix(1.,.95+.1*h13(vec3(vak,floor(h),zd*13.)),z); }
  else { float B=z2<.5?.25:.333, r=fract(x/B), z=clamp(1.5-p.x/B*2.2,0.,1.); w*=mix(1.,.8+.3*smoothstep(.0,.14,r)*smoothstep(.64,.5,r)+.09*step(.64,r),z)*mix(1.,1.04,z); N=normalize(N+T*.5*z*(smoothstep(.14,.0,r)-smoothstep(.5,.57,r)*smoothstep(.7,.62,r))); w*=1.-.25*een(x,6.,p.x,.03)-.2*een(h,6.,p.y,.03); w*=.965+.07*h13(vec3(vak,2.,zd*13.)); }
  w*=1.-.13*smoothstep(1.5,0.,h-max(hp,0.))*(.4+.6*fbm(vec3(x*.6,h*.3,zd*9.),g0)); // opspattend vuil
  float st=balk(h,-3.,hp,p.y); if(st>0.){ vec3 b=stof==0?steen(c,vec2(x,h),p,zd):steen_?steen(mix(vec3(.2,.085,.05),vec3(.33,.21,.12),step(.5,z5))*(.8+.4*z3),vec2(x,h),p,zd):vec3(.27,.265,.25)*(.85+.3*fbm(vP*.9,g0)); w=mix(w,b,st); w=mix(w,vec3(.36,.36,.35),balk(h,hp-.02,hp+.06,p.y)); if(steen_||stof==0) N=mix(N,normalize(vN),st); }
  w=mix(w,mix(k*.55,ac,step(.45,z4)),balk(h,top-(z4>.8?.7:.32),top+9.,p.y)); // dakrand
  w=mix(w,vec3(.42,.43,.44),.8*rij(x+zd*7.,min(13.,max(L*.5,5.)),.0,.11,p.x)*balk(h,0.,top-.3,p.y)); c=w; // regenpijpen
  if(!laag0||fu>2||top<2.8) return;
  float B=L/max(1.,floor(L/(6.2+z4)+.5)), v=floor(x/B), xx=x-v*B, r=h13(vec3(v,zd*63.,4.)), kd=fu==0?.42:fu==1?.36:.2, kr=fu==0?.3:.12, hd=min(z2<.6?4.2:3.4,top-.55), bd=min(3.9,B-1.5); if(B<3.4) return; float ver=smoothstep(.5,1.6,p.x/B);
  // overheaddeur, met een loopdeur ernaast
  bool deur_=(r<kd||fu<2&&v==floor(fract(zd*33.3+float(fu)*.37)*floor(L/B+.5)))&&hd>2.3; vec2 y0=vec2(.02,hd); float x0=(B-bd)*.5+.35, d=deur_?balk(xx,x0,x0+bd,p.x)*balk(h,y0.x,y0.y,p.y):0., d1=deur_?balk(xx,x0-.14,x0+bd+.14,p.x)*balk(h,0.,hd+.16,p.y):0.;
  if(d1>0.){ vec3 dk=z5<.35?vec3(.56,.56,.54):z5<.6?ac:z5<.8?vec3(.33,.35,.36):vec3(.5,.52,.53); float ru=z4>.4?balk(h,1.45,1.85,p.y)*rij(xx-x0-.25,.9,0.,.62,p.x)*balk(xx,x0+.2,x0+bd-.2,p.x):0.; c=mix(c,vec3(.05,.052,.055),d1); c=mix(c,dk*(1.-.3*een(h,.52,p.y,.025)),d); c=mix(c,vec3(.03,.035,.04),ru*d); spiegel=.3*ru*d; gloei+=vec3(.9,.8,.6)*.2*avond.y*ru*d*step(1.-avond.z*.6,fract(r*91.)); N=mix(N,normalize(vN),d1);
    gloei+=vec3(1.,.8,.5)*.22*avond.x*smoothstep(1.5,0.,length(vec2(xx-x0-bd*.5,(h-hd-.45)*1.2)))*step(.55,fract(r*37.)); } // lamp boven de deur
  float lx=x0-1.45, e=deur_&&lx>.1&&fract(r*53.)<.7?balk(xx,lx,lx+.95,p.x)*balk(h,.02,2.1,p.y):0.; if(e>0.){ c=mix(c,mix(ac,vec3(.4,.41,.42),step(.5,fract(r*71.))),e); c=mix(c,vec3(.03,.035,.04),e*balk(xx,lx+.25,lx+.7,p.x)*balk(h,1.3,1.85,p.y)); N=mix(N,normalize(vN),e); }
  // raamstrook: laag bij een kantoortje, anders hoog in de wand
  if(!deur_&&r<kd+kr){ bool hoog=top>5.5&&fract(r*29.)<.5; vec2 yr=hoog?vec2(top-1.75,top-.75):vec2(1.,2.3); float om=balk(xx,.7,B-.7,p.x)*balk(h,yr.x-.06,yr.y+.06,p.y), glas=balk(xx,.76,B-.76,p.x)*balk(h,yr.x,yr.y,p.y)*(1.-een(xx-.7,1.2,p.x,.06)); c=mix(c,vec3(.55,.55,.53),om); c=mix(c,hoog?vec3(.17,.2,.21):vec3(.028,.034,.04),glas); spiegel=max(spiegel,(hoog?.2:.4)*glas); gloei+=vec3(.95,.9,.78)*.36*avond.y*glas*step(1.-avond.z*.7,fract(r*61.)); N=mix(N,normalize(vN),om); } }
void main(){ if(kern()) discard; vec3 N=normalize(vN), c=pow(kl,vec3(2.2)), gloei=vec3(0); float pix=length(oog-vP)*beeldpunt, g0=log2(pix*8.), spiegel=0., vis=.85;
  if(tk.a>.5){ c=pow(tk.rgb,vec3(2.2))*(mt.x>.5?.8:1.); gloei=c*.1; vis=mt.x>.5?mix(.5,.85,smoothstep(0.,7.,vP.z-mt.y)):.85; } // kaartkleur: bouwjaar, gebruik of monument
  else if(mt.x>.5&&vX==0u){ float h=vP.z-mt.y, x=dot(vP.xy,vec2(-N.y,N.x)); vis=mix(.5,.85,smoothstep(0.,7.,h));
    { vec2 s=vec2(x/.22,h/.075); s.x+=.5*mod(floor(s.y),2.); float z=clamp(1.4-pix/.075*1.6,0.,1.); vec2 f=fract(s); c*=mix(1.,mix(.8,1.2,h13(vec3(floor(s),1.)))*(1.-.25*step(f.y,.16)),z); } c*=mix(.86,1.1,fbm(vP*.5,g0));
    if(mt.z>2.1&&h<mt.z&&h>0.){ float n=max(1.,floor(mt.z/2.95+.35)), H=mt.z/n, w=2.6; vec2 q=vec2(x/w,h/H), ce=floor(q), f=fract(q)-.5; float r=h13(vec3(ce,floor(mt.y*7.)+floor(dot(vP.xy,N.xy)*.2))), per=pix/w, zi=clamp(1.5-per*3.,0.,1.);
      vec2 e=vec2(.27,.27)-abs(f-vec2(0.,.05)); float d=min(e.x*w,e.y*H), ko=smoothstep(-.08-pix,-.08+pix,d), gla=smoothstep(-pix,pix+.01,d)*(1.-.8*zi*smoothstep(.05+pix,.03,abs(f.x)*w)*step(.4,r));
      c=mix(c,vec3(.52,.5,.46),ko*mix(.25,.9,zi)); c=mix(c,vec3(.03,.038,.045),gla*mix(.5,1.,zi)); if(r>1.-avond.z) gloei=vec3(1.,.6,.27)*.42*(.4+.6*fract(r*41.))*avond.y*gla; else if(gla*zi>.6) spiegel=.3; } }
  else if(mt.x>.5){ // ---- gevel naar soort ----
    int so=int(vX&15u), fu=int(vX>>10&3u); float hv=float(vX>>4&63u), H=2.2+hv*.05, zd=float(vX>>13&255u)/255., z2=fract(zd*7.31+.13), z3=fract(zd*23.7+.41), basis=float(vX>>22&15u)*.8, goot=float(vY>>16&255u)*.25, nok=float(vY>>24&15u), L=vE.y, h=vP.z-mt.y;
    uint dc=basis>.4?0u:vX>>26; bool echt=dc>0u&&dc<63u, om_=z2>.5&&!echt; float x=om_?L-vE.x:vE.x, dm=(float(dc)-1.)/61.*L; // dc: plek van de voordeur uit een bouwtekening (stadsdeuren.js), 63 = in deze gevel zit hij niet
    if(fu==2&&(so==6||so==7||so==11)&&L>9.) fu=1; bool punt=(vX>>12&1u)>0u, win=(vX>>21&1u)>0u, straat=fu==0; vec2 p=max(vec2(length(vec2(dFdx(vE.x),dFdy(vE.x))),length(vec2(dFdx(vP.z),dFdy(vP.z)))),vec2(1e-3)); float dicht=clamp(1.6-max(p.x,p.y)/.09,0.,1.); // dicht: fijne delen zichtbaar
    vis=mix(.5,.85,smoothstep(0.,7.,h)); float laag=floor(h/H), y=h-laag*H, nl=max(floor((goot+.4)/H),0.); bool bg=laag<.5;
    // muur
    bool gem=(vY>>15&1u)>0u, pleister=so==1&&z3>.76||so==3&&z3>.93||so==11&&z3>.8, hout=so==9&&z3<.35, paneel=so==7&&z3>.45||so==6&&z3>.6; int stof=gem?int(vY>>8&7u):-1; if(gem){ pleister=stof==1; paneel=stof==2; } // gem: de kleur is gemeten of per rijtje gekozen
    if(so==8) hal(N,c,gloei,spiegel,h,p,L,goot,fu,1900.+hv*2.,zd,z2,z3,basis,g0,stof);
    else if(hout){ c=mix(vec3(.16,.09,.045),vec3(.05,.065,.045),step(.5,z2))*(.8+.5*z3); float b=floor(h/.16); c*=mix(1.,.8+.4*h13(vec3(b,floor(vE.x/2.7),zd)),dicht)*(1.-.5*een(h,.16,p.y,.014)); }
    else if(pleister){ if(!gem) c=mix(vec3(.62,.59,.52),vec3(.72,.71,.68),z2); c*=mix(1.,.93+.1*fbm(vP*vec3(3.,3.,.7),g0),1.); }
    else if(paneel){ if(!gem) c=mix(c,vec3(.42,.41,.38),.75); c*=1.-.35*max(een(vE.x,3.,p.x,.025),een(h,H,p.y,.025))*clamp(1.5-p.x*4.,0.,1.); }
    else { c=steen(c,vec2(vE.x,h),p,zd); if(so<4) c*=1.-.28*balk(h,-2.,.35,p.y); }
    c*=mix(.86,1.1,fbm(vP*.5,g0)); if(pix<.25) c*=mix(1.,.93+.14*fbm(vP*vec3(1.,1.,.22)*2.1,g0+1.),1.-pix*4.); // vlekken en strepen
    vec3 kz=so==7||so==5&&z3>.4||so==11&&z3>.5||so==6&&z3>.8?vec3(.05,.055,.06):so==1&&z3<.3?vec3(.03,.07,.045):z3>.7?vec3(.62,.58,.46):vec3(.68,.68,.65);
    vec3 dk=z2<.2?vec3(.02,.06,.035):z2<.4?vec3(.02,.035,.09):z2<.55?vec3(.17,.02,.018):z2<.7?vec3(.045):z2<.85?vec3(.2,.1,.045):vec3(.55,.55,.52);
    // openingen in deze verdieping
    Vak v=Vak(L,vec4(0),vec2(0)); vec4 deur=vec4(0); float mul=9., bl=0., raamkans=1., diep=0., wand2=0., balkon=0., pui=0., rol=0.; bool kan=fu<3&&L>1.3&&laag<nl&&so!=8;
    if(kan){
      float B0=so==1?1.75+z3*.5:so==6?6.4+z3:so==7?3.2+z3:so==11?4.:so==9?30.:5.6;
      if(fu==2&&so<6) B0=so==1?3.4:4.6; float B=L/max(1.,floor(L/B0+.5)), m=B*.5; v.B=B;
      if(so==9){ v.B=L+1.; if(goot<4.6&&bg&&fu!=2){ if(straat&&L>2.2&&L<4.6) rol=1.; else if(L>1.5) deur=vec4(.35,1.2,0.,2.05); if(!straat&&L>2.8) v=Vak(L+1.,vec4(1.6,min(2.5,L-.3),0.,0.),vec2(1.1,1.9)); } }
      else if(so==1){ v.x=vec4(m-min(.52,m-.22),m+min(.52,m-.22),0.,0.); v.y=vec2(bg?.75:.65,H-.55-.12*laag); mul=.52; bl=.62; raamkans=straat?1.:.55;
        if(bg&&straat){ if(win){ pui=1.; v=Vak(L+1.,vec4(.22,L-.22,0.,0.),vec2(.45,H-.72)); mul=1.55; bl=0.; raamkans=1.; } else if(L>2.4) deur=vec4(m-.5,m+.5,0.,H-.5); } }
      else if(so==6){ bool gal=z3<.6; if(fu==2){ v=Vak(max(L*.5,4.),vec4(max(L*.5,4.)*.5-.4,max(L*.5,4.)*.5+.4,0.,0.),vec2(.95,2.2)); raamkans=.8; }
        else if(straat&&gal){ v=Vak(B,vec4(2.1,min(4.6,B-1.),0.,0.),vec2(.95,2.3)); deur=vec4(.8,1.7,0.,2.25); diep=1.4; balkon=bg?0.:1.; mul=1.2; }
        else if(straat){ v=Vak(B,vec4(.5,m-.5,m+.5,B-.5),vec2(.75,2.3)); mul=1.05; if(bg) deur=vec4(m-.45,m+.45,0.,2.3); }
        else { v=Vak(B,vec4(.4,B*.62,B*.7,B-.35),vec2(.12,2.35)); diep=1.3; balkon=bg?0.:2.; mul=1.25; }
        if(win&&bg&&straat){ pui=1.; diep=0.; balkon=0.; deur=vec4(0); v=Vak(L+1.,vec4(.25,L-.25,0.,0.),vec2(.35,2.4)); mul=1.8; } }
      else if(so==7){ if(z3>.86) v=Vak(L+1.,vec4(.12,L-.12,0.,0.),vec2(.1,H-.12)); else if(z3>.45) v=Vak(B,vec4(.3,B-.3,0.,0.),vec2(.8,H-.5)); else v=Vak(L+1.,vec4(.35,L-.35,0.,0.),vec2(.95,H-.65)); mul=1.35;
        if(win&&bg&&fu<2){ pui=1.; v=Vak(L+1.,vec4(.25,L-.25,0.,0.),vec2(.3,H-.75)); mul=1.9; } }
      else if(so==11){ v=Vak(B,vec4(.4,B-.4,0.,0.),vec2(.85,H-.5)); mul=1.05; bl=.55; }
      else if(fu==2){ float w=so==3?.42:.38; v=Vak(B,vec4(m-w,m+w,0.,0.),vec2(bg?1.1:.95,2.15)); raamkans=.38; }
      else if(straat){ // rijtjeshuis aan de straat: per woning een deur en een raam
        if(bg){ deur=vec4(.35,1.3,0.,so==4?2.1:2.5); float w=B-1.95; v.x=vec4(1.65,B-.35,0.,0.); if(so==2) v.x.xy=vec2(1.65+.5*w-min(.6,w*.4),1.65+.5*w+min(.6,w*.4)); if(w<.7) v.x=vec4(0); v.y=so==2?vec2(.6,2.5):so==5?vec2(.35,2.4):vec2(.55,2.45); mul=so==2?.6:so==3?.72:1.5; bl=so<4?.5:0.; }
        else { float w=so==2?.45:so==3?.35:.62; if(so==4&&z3>.45) v.x=vec4(.45,B-.45,0.,0.); else if(so==3) v.x=vec4(.45,1.2,min(1.75,m),B-.45); else v.x=vec4(B*.26-w,B*.26+w,B*.74-w,B*.74+w); v.y=so==5?vec2(z2>.6?.12:.75,2.25):vec2(so==2?.6:.85,2.25); mul=so==3?.7:so==4?1.2:.62; bl=so==2||so==3?.42:0.; } }
      else { if(bg){ deur=vec4(.4,1.3,0.,2.15); v.x=vec4(1.45,max(B-.5,1.5),0.,0.); v.y=vec2(so<4?.6:.12,2.3); mul=1.15; } else { v.x=vec4(B*.26-.55,B*.26+.55,B*.74-.55,B*.74+.55); v.y=vec2(.85,2.2); mul=.6; } }
      if(laag*H+v.y.x<basis-.25) v.x=vec4(0); if(basis>.4) deur=vec4(0), rol=0., pui=0.;
      if(bg&&dc==63u&&so!=8){ deur=vec4(0); if(straat&&so>1&&so<6) v.x=vec4(m-min(.95,m-.35),m+min(.95,m-.35),0.,0.); }
      if(bg&&echt){ float a=dm-.47, b=dm+.47; deur=vec4(a,b,0.,so==1?min(2.8,H-.45):so==4||so==5||so==9?2.1:2.45); rol=0.; diep=0.; balkon=0.; // ramen links en rechts van de deur; bij een brede gevel blijft het gewone ritme
        if(so<6&&pui<.5&&L<9.){ float wl=min(1.9,a-.65), wr=min(1.9,L-b-.65), ml=(a+.05)*.5, mr=(b+L-.05)*.5; vec4 w=vec4(0); if(wl>.55) w.xy=vec2(ml-wl*.5,ml+wl*.5); if(wr>.55){ if(w.y>0.) w.zw=vec2(mr-wr*.5,mr+wr*.5); else w.xy=vec2(mr-wr*.5,mr+wr*.5); } v=Vak(L+1.,w,v.y.y>0.?v.y:vec2(.6,2.4)); } }
    }
    else if(nok>2.4&&h>goot&&fu<3&&so<8&&so>0&&fract(zd*57.3)<.72){ float ax=L*float(vY>>28)/15., b=so==1?.42:.52; if(om_) ax=L-ax; if((1.-1.75/nok)*min(ax,L-ax)>b+.12){ y=h-goot; laag=40.; bg=false; v=Vak(L+1.,vec4(ax-b,ax+b,0.,0.),vec2(.4,1.6)); mul=.55; } } // zolderraam in de punt van de gevel
    // galerij en balkon: de gevel ligt terug, met de vloer erboven
    float licht=1., schaduw=0.; float nz=max(dot(N,zon),.05); vec2 scheef=om_?vec2(-1,1):vec2(1,1); vec2 zs=vec2(dot(zon.xy,vec2(-N.y,N.x)),zon.z)/nz*scheef; // waar de zon het gevelvlak kruist, per meter diepte
    if(diep>0.){ float bx=balkon==1.||laag<.5&&deur.w>0.?1.:rij(x,v.B,.2,v.B*.65,p.x); vis*=mix(1.,.55,bx); schaduw=bx*(1.-balk(y+zs.y*diep,bg?-9.:1.,H-.18,max(p.y,.05))); c*=mix(1.,.9,bx); wand2=bx; }
    // ramen
    vec2 q=vec2(x,y); float vk=floor(x/v.B), r=h13(vec3(vk+(v.x.w>v.x.z&&x-vk*v.B>v.x.z-.1?.5:0.),laag,zd*91.)), r2=fract(r*41.), ver=smoothstep(.35,1.1,p.x/v.B); if(pui>0.||so==7||so==11) r=h13(vec3(floor(x/3.),laag,zd*77.)), r2=fract(r*41.);
    if(echt){ if(bg&&pui<.5&&v.B<L+.5&&abs((vk+.5)*v.B-dm)<v.B*.5+.5) v.x=vec4(0); } else if(so==1&&pui<.5&&deur.w>0.&&x<v.B) v.x=vec4(0); // geen raam in het vak van de deur; een geraden deur staat in het eerste vak
    float is_=mix(step(fract(r*17.3),raamkans),raamkans,raamkans<1.?ver:0.), o=gat(v,q,p,0.)*is_;
    if(o>0.||v.x.y>v.x.x){ float om=gat(v,q,p,.055)*is_;
      bool fijn=p.y<.35; if(fijn&&so<7&&diep==0.&&pui<.5) c=mix(c,pleister||so>3?c*.72:vec3(.4,.38,.34),(rij(x,v.B,v.x.x-.1,v.x.y+.1,p.x)+(v.x.w>v.x.z?rij(x,v.B,v.x.z-.1,v.x.w+.1,p.x):0.))*balk(y,v.y.x-.15,v.y.x-.05,p.y)*is_*.8); // dorpel
      if(fijn&&so<3&&!pleister) c*=1.+.22*gat(Vak(v.B,v.x,vec2(v.y.y+.05,v.y.y+.26)),q,p,.06)*is_*(1.-.5*een(x,.065,p.x,.012)*dicht); // rollaag
      if(so==4&&!bg&&z2>.4&&z2<.8) c=mix(c,z3>.7?vec3(.12,.2,.26):vec3(.55,.54,.5),gat(Vak(v.B,v.x,vec2(.02,v.y.x-.05)),q,p,0.)*is_); // borstwering
      float dun=so==7?.05:.07, roe=een(x-v.x.x-(v.x.w>v.x.z&&x-vk*v.B>v.x.z-.1?v.x.z-v.x.x:0.)-floor(x/v.B)*v.B,mul,p.x,dun); if(bl>0.) roe=max(roe,balk(y,v.y.y-bl-.035,v.y.y-bl+.035,p.y)); if(so==1&&z2<.6&&pui<.5) roe=max(roe,.8*balk(y,mix(v.y.x,v.y.y-bl,.5)-.02,mix(v.y.x,v.y.y-bl,.5)+.02,p.y));
      float glas_=max(gat(v,q,p,-.06)*is_*(1.-roe),0.); c=mix(c,kz,clamp(om,0.,1.));
      // kamer achter het glas: gordijnen opzij, vitrage of lamellen
      vec3 ka=vec3(.022,.027,.031)*(.6+.8*smoothstep(v.y.x,v.y.y,y)); if(pui<.5){ float gx=abs(fract((x-v.x.x)/max(v.x.y-v.x.x,.1))-.5); ka=mix(ka,mix(vec3(.3,.28,.25),vec3(.2,.13,.09),step(.6,r2))*.55,smoothstep(.33,.36,gx)*step(.3,r2)*(1.-ver)*.8); ka=mix(ka,vec3(.3,.3,.28)*(.75+.25*dicht*sin(x*60.)),(r2<.24?.75:0.)*step(y,mix(v.y.x,v.y.y,r2<.1?1.:.55))*(1.-ver)); }
      else ka=mix(ka,vec3(.16,.12,.08)*(.4+1.2*fbm(vec3(x*1.7,h*2.3,zd*50.),g0)),.7*(1.-ver));
      float zo=p.x<.2&&diep==0.?clamp(gat(v,q+zs*.12,p,0.),0.,1.):1.; c*=mix(1.,mix(.5,1.,zo),clamp(om,0.,1.)*step(.06,nz));
      c=mix(c,ka,glas_); float az=pui>0.?min(1.,avond.z*1.7):avond.z, aan=mix(smoothstep(-.01,.01,r-1.+az),az,ver); /* winkels laten vaker licht branden dan woonkamers */ gloei=mix(vec3(1.,.6,.27),vec3(.9,.85,.75),so==7||so==11||pui>0.?.7:0.)*.42*(pui>0.?1.3:.4+.6*r2)*avond.y*glas_*aan; spiegel=.42*glas_*(1.-aan*avond.y);
      if(p.x<.25) N=normalize(N+(vec3(r,r2,fract(r2*37.))-.5)*.035*glas_); }
    // deuren
    if(deur.w>0.&&bg){ float B=so==1||echt?1e4:v.B, w=balk(y,deur.z,deur.w,p.y)*rij(x,B,deur.x,deur.y,p.x), w1=balk(y,deur.z,deur.w-.07,p.y)*rij(x,B,deur.x+.07,deur.y-.07,p.x), xx=mod(x,B)-deur.x, br=deur.y-deur.x; vec3 dv=dk; if(so<6) dv=mix(dk,dk.brg,step(.5,h13(vec3(floor(x/B),zd,3.)))*.7);
      float ruit=so==9?0.:(balk(xx,.22,br-.22,p.x)*balk(y,so<4?1.25:1.1,1.95,p.y)+(deur.w>2.3?balk(xx,.1,br-.1,p.x)*balk(y,2.12,deur.w-.1,p.y):0.)); dv*=1.-.35*dicht*(balk(xx,.18,br-.18,p.x)*balk(y,.2,.95,p.y)-balk(xx,.21,br-.21,p.x)*balk(y,.23,.92,p.y));
      c=mix(c,kz,w); c=mix(c,dv,w1); c=mix(c,vec3(.03,.035,.04),ruit*w1); spiegel=mix(spiegel,.3*ruit,w1); gloei=mix(gloei,vec3(1.,.6,.27)*.25*avond.y*ruit,w1); if(so<6) c=mix(c,vec3(.3,.29,.27),balk(y,-.05,.09,p.y)*rij(x,B,deur.x-.12,deur.y+.12,p.x)*.9);
      if((so==3||so==4)&&straat) c=mix(c,vec3(.6,.59,.55),balk(y,deur.w+.08,deur.w+.24,p.y)*rij(x,B,deur.x-.25,deur.y+.35,p.x)); } // luifel
    if(rol>0.&&kan){ float w=balk(h,0.,2.15,p.y)*balk(x,.28,L-.28,p.x); vec3 rk=mix(dk,vec3(.5,.49,.46),step(.5,z3)); c=mix(c,rk*(1.-.3*een(h,.32,p.y,.03)),w); spiegel*=1.-w; gloei*=1.-w; } // garagedeur
    if(pui>0.&&bg){ vec3 rk=mix(dk,vec3(h13(vec3(zd,1.,2.)),h13(vec3(zd,3.,2.)),h13(vec3(zd,5.,2.)))*.35,.6); float w=balk(y,v.y.y+.08,min(v.y.y+.62,H-.06),p.y); c=mix(c,rk,w); gloei+=rk*w*avond.y*.5; c=mix(c,vec3(.06),balk(y,-1.,.32,p.y)*balk(x,.2,L-.2,p.x)*.8); }
    // borstwering van galerij of balkon, en de rand van de vloer
    if(balkon>0.){ float bx=balkon==1.?1.:rij(x,v.B,.2,v.B*.65,p.x), w=bx*balk(y,-.01,1.02,p.y), dek=bx*max(balk(y,H-.2,H+.1,p.y),balk(y,-.1,.06,p.y)); vec3 bk=z2<.35?vec3(.5,.49,.45):z2<.6?vec3(.16,.2,.24):z2<.8?mix(c,vec3(.36,.22,.15),.8):vec3(.3,.38,.36); bk*=1.-.3*een(x,balkon==1.?v.B*.5:v.B,p.x,.05)-.3*balk(y,.96,1.02,p.y); c=mix(c,bk,w); c=mix(c,vec3(.47,.46,.43),dek); w=max(w,dek); spiegel*=1.-w; gloei*=1.-w; schaduw*=1.-w; vis=mix(vis,.85,w); }
    // daklijst of goot
    if(!punt&&goot>2.&&so!=8&&so!=10){ float bh=so==1?.3:so==9?.12:.2, w=balk(h,goot-bh,goot+.3,p.y); c=mix(c,so<4?vec3(.62,.6,.54):so<6?vec3(.3,.31,.32):vec3(.12,.125,.13),w*.92); if(so<4) c*=1.-.45*balk(h,goot-bh-.07,goot-bh,p.y); spiegel*=1.-w; gloei*=1.-w; }
    c*=1.-.6*schaduw*step(.06,dot(N,zon));
  }
  else if(vX>0u){ dak(N,c,spiegel,vis,pix,g0); // ---- dak ----
    // een groot plat dak: op middenafstand de foto, daar zie je wat er echt op ligt
    float fo=(vX&1u)>0u?dakM.z*smoothstep(.13,.34,pix)*(1.-smoothstep(1.1,3.,pix)):0.; if(fo>0.){ vec3 f=pow(texture(dakT,vE*${FOTOMAAT.toFixed(2)}/dakM.xy).rgb,vec3(2.2)); f=max(mix(vec3(dot(f,vec3(.3,.55,.15))),f,1.1),0.)*vec3(.725,.715,.7); c=mix(c,f,fo); spiegel*=1.-fo; } }
  else c*=vec3(1.12,1.05,.97)*mix(.82,1.16,fbm(vP*.8,g0));
  uit=belicht(c,N,vis,gloei,spiegel); }`;
  return [HUIS_V, HUIS_F];
};

// ---- gegevens per hoekpunt, 12 bytes: 2 x 16 bits plek, en twee keer 32 bits eigenschappen, vX en vY ----
// muur: soort 0-3, verdiepingshoogte 4-9 (hal: bouwjaar, in stappen van 2 jaar vanaf 1900), functie 10-11 (straat, achter, zij, tegen de buren), puntgevel 12, toeval 13-20, winkel 21, onderkant 22-25
// vY bij een muur: steen uit het palet 0-4, iets lichter of donkerder 5-7, stof 8-10 (baksteen, pleister, paneel, hout, plaat), 1 op 15, tot welke hoogte er ramen passen 16-23 (kwart meters), hoe ver een punt daarbovenuit steekt 24-27 (m), en waar langs de gevel die punt zit 28-31
// en bij een muur op de grond in 26-31 de plek van de voordeur uit een bouwtekening: 1-62 van links naar rechts, 63 = de deur zit in een andere gevel, 0 = niet bekend
// dak: op de foto 0, soort gebouw 1-4, materiaal 5-8, hoe verweerd 9-12, toeval 13-20, altijd 1 op 21. vY bij een dak: kleur 0-23, lengte van de helling in kwart meters 24-31
export const gegevens = (d, { kop: k, B }, lees16, deuren = null) => { // deuren: pand -> [[x, y, richting], ...] in meters en graden, de belangrijkste eerst
  const N = d.x.length; if (k.v !== 2 || k.n !== N || k.t > d.ix.length) return null; const s = d.los[3], uit = new DataView(new ArrayBuffer(N * 12)), T = lees16(B, k.tel, k.nv), V = lees16(B, k.van, k.nv), G = lees16(B, k.ng, d.pand.length), R = k.dak.map(p => lees16(B, p, d.pand.length));
  const eerste = new Uint32Array(k.nv + 1), vlak = new Uint32Array(N), van = new Int32Array(k.nv).fill(-1); for (let i = 0, o = 0; i < k.nv; i++) { eerste[i] = o; vlak.fill(i, o, o + T[i]); o += T[i]; eerste[i + 1] = o; } if (eerste[k.nv] !== N) return null;
  // een gebouw dat stadsiconen.js heeft nagetekend staat in omgeving.js met lege driehoeken (alles nul): dat telt hier niet mee
  d.pand.forEach(([, , , a, n], i) => { if (d.ix[a] === d.ix[a + 1]) return; for (let q = a; q < a + n; q += 3) van[vlak[d.ix[q]]] = i; });
  // kleur en materiaal horen bij het zoveelste dakvlak van de hele tegel, ook als er gebouwen leeg zijn
  const dakNr = new Uint32Array(k.nv), M = richtingen(d, van, vlak, k.nv); let nd = 0, f = 0, g0 = 0; for (let i = 0; i < k.nv; i++) dakNr[i] = d.wand(eerste[i]) ? 0 : nd++; if (nd !== k.nd) return null;
  const zet = (i, a, b, x, y = 0) => { const o = i * 12; uit.setUint16(o, a, true); uit.setUint16(o + 2, b, true); uit.setUint32(o + 4, x >>> 0, true); uit.setUint32(o + 8, y >>> 0, true); }, klem = v => Math.min(65535, Math.max(0, Math.round(v)));
  for (let p = 0; p < d.pand.length; p++) { while (f < k.nv && van[f] < p) f++; let e = f; while (e < k.nv && van[e] === p) e++; const id = +String(d.pand[p][0]).slice(-8), zaad = Math.imul(id, 2654435761) >>> 24, win = B[k.soort + p] >> 7; let so = B[k.soort + p] & 15;
    // gevels: richting uit de verste twee punten, dan is hij preciezer dan de normaal
    const ge = Array.from({ length: G[p] }, () => null); for (let q = f; q < e; q++) if (d.wand(eerste[q])) { const g = ge[V[q]] ||= { v: [] }; g.v.push(q); }
    for (const g of ge) { if (!g) continue; const ver = o => { let b = o, m = -1; for (const q of g.v) for (let i = eerste[q]; i < eerste[q + 1]; i++) { const l = (d.x[i] - d.x[o]) ** 2 + (d.y[i] - d.y[o]) ** 2; if (l > m) { m = l; b = i; } } return b; }, a = ver(eerste[g.v[0]]), b = ver(a); let tx = d.x[b] - d.x[a], ty = d.y[b] - d.y[a]; const L = Math.hypot(tx, ty) || 1; tx /= L; ty /= L; const i = eerste[g.v[0]]; if (-d.nn[i * 3 + 1] * tx + d.nn[i * 3] * ty < 0) { tx = -tx; ty = -ty; g.o = b; } else g.o = a; g.tx = tx; g.ty = ty; g.L = L * s * 100; }
    const DD = deuren && deuren.get(String(d.pand[p][0])); if (DD) { let raak = 0; for (const [X, Y, r] of DD) { let best = null, bw = .9; const nx = Math.sin(r * Math.PI / 180), ny = Math.cos(r * Math.PI / 180); ge.forEach((g, i) => { if (!g || g.L < 70 || (B[k.fu + g0 + i] & 3) === 3 || g.ty * nx - g.tx * ny < .7) return; const x = (X - d.los[0]) / s - d.x[g.o], y = (Y - d.los[1]) / s - d.y[g.o], l = (x * g.tx + y * g.ty) * s, w = Math.abs(y * g.tx - x * g.ty) * s + Math.max(0, -l, l - g.L / 100); if (w < bw) { bw = w; best = [g, l / (g.L / 100)]; } }); if (best && !best[0].dc) { best[0].dc = 1 + Math.round(Math.min(1, Math.max(0, best[1])) * 61); raak++; } } if (raak) ge.forEach((g, i) => { if (g && !g.dc && !(B[k.fu + g0 + i] & 3)) g.dc = 63; }); }
    const [foto, hoek, ox, oy, pu, pv] = R.map(r => r[p]), c = Math.cos(hoek * Math.PI / 32768), sn = Math.sin(hoek * Math.PI / 32768);
    // per muurvlak tot waar er ramen passen; daaruit de verdiepingshoogte van het pand, het zwaarst op de straatgevel
    const top = new Map(), H_ = []; for (let q = f; q < e; q++) if (d.wand(eerste[q])) { const g = ge[V[q]], t = wandTop(d, eerste[q], eerste[q + 1], g), fu = B[k.fu + g0 + V[q]] & 3; top.set(q, t); H_.push([t.goot * s, t.opp * [6, 1, 1, .2][fu]]); (g.H ||= []).push([t.goot * s, t.opp]); }
    const goot = middelste(H_); if (goot > 9.5 && so > 1 && so < 6) so = 6; const laagH = h => Math.min(5.3, Math.max(2.2, h / Math.max(1, Math.round(h / VERD[so])))), H0 = laagH(goot), jr = Math.min(63, Math.max(0, Math.round(((d.pand[p][1] || 1975) - 1900) / 2)));
    for (const g of ge) if (g && g.H) { const h = middelste(g.H), n = Math.max(1, Math.round(h / H0)); g.verd = so === 8 ? jr : Math.round((Math.abs(h / n / H0 - 1) < .16 ? Math.min(5.3, Math.max(2.2, h / n)) : H0) * 20 - 44); } // een vleugel met een andere hoogte: laat de bovenste verdieping onder de rand uitkomen
    for (let q = f; q < e; q++) { const a = eerste[q], b = eerste[q + 1]; if (d.wand(a)) { const g = ge[V[q]], { lo, hi, goot, punt } = top.get(q), x = so | g.verd << 4 | B[k.fu + g0 + V[q]] << 10 | ((hi - d.zg[a]) * s > goot * s + .5 ? 1 : 0) << 12 | zaad << 13 | win << 21 | Math.min(15, Math.max(0, Math.round((lo - d.zg[a]) * s / .8))) << 22 | (lo - d.zg[a] > .4 / s ? 0 : (g.dc || 0) << 26);
        const y = B[k.steen + p] | B[k.stof + p] << 8 | 32768 | Math.min(255, Math.round(goot * s * 4)) << 16 | Math.min(15, Math.floor((hi - d.zg[a] - goot) * s)) << 24 | Math.round(Math.min(1, Math.max(0, punt / (g.L / s / 100))) * 15) << 28; for (let i = a; i < b; i++) zet(i, klem(((d.x[i] - d.x[g.o]) * g.tx + (d.y[i] - d.y[g.o]) * g.ty) * s * 100), klem(g.L), x, y); }
      else { const n = dakNr[q], fv = foto && M[q * 3 + 2] > .985 * Math.hypot(M[q * 3], M[q * 3 + 1], M[q * 3 + 2]) ? 1 : 0, m = B[k.mat + n], x = 1 << 21 | so << 1 | fv | (m & 15) << 5 | (m >> 4) << 9 | zaad << 13, [tx, ty, ux, uy, uz] = vlakAssen(d, M, eerste, q); let u0 = 1e9, v0 = 1e9, v1 = -1e9; const U = [];
        for (let i = a; i < b; i++) { const u = (d.x[i] - d.x[a]) * tx + (d.y[i] - d.y[a]) * ty, v = (d.x[i] - d.x[a]) * ux + (d.y[i] - d.y[a]) * uy + (d.z[i] - d.z[a]) * uz; U.push(u, v); u0 = Math.min(u0, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); }
        const y = B[k.kl[0] + n] | B[k.kl[1] + n] << 8 | B[k.kl[2] + n] << 16 | Math.min(255, Math.round((v1 - v0) * s * 4)) << 24; for (let i = a; i < b; i++) { const X = (d.x[i] - ox) * s, Y = (d.y[i] - oy) * s; if (fv) zet(i, klem(((pu + 2) / k.px + c * X + sn * Y) * 100), klem(((pv + 2) / k.px + c * Y - sn * X) * 100), x, y); else zet(i, klem((U[(i - a) * 2] - u0) * s * 100), klem((U[(i - a) * 2 + 1] - v0) * s * 100), x, y); } } }
    f = e; g0 += G[p]; }
  return uit;
};

const VERD = [2.95, 3.4, 2.95, 2.95, 2.75, 2.8, 2.85, 3.4, 4, 2.6, 4, 3.5]; // gebruikelijke verdiepingshoogte per soort, zoals in bouw/huisverf.py
// gewogen middelste van [[waarde, gewicht], ...]
export const middelste = L => { L.sort((a, b) => a[0] - b[0]); let w = L.reduce((s, q) => s + q[1], 0) / 2; for (const [v, g] of L) if ((w -= g) <= 0) return v; return L.length ? L.at(-1)[0] : 0; };
// hoogtes van een muurvlak boven de grond, in stappen van het net: tot waar er ramen passen (een schuine bovenrand begint daar), waar de punt zit, en het oppervlak.
// De bovenrand loopt van buiten gezien van rechts naar links, tegen de richting van de gevel in; een sprong in de hoogte telt niet als schuin
export const wandTop = (d, a, b, g) => { let lo = 65535, hi = 0, goot = 1e9, punt = 0, opp = 0; const l = i => (d.x[i] - d.x[g.o]) * g.tx + (d.y[i] - d.y[g.o]) * g.ty; for (let i = a; i < b; i++) { const j = i + 1 < b ? i + 1 : a, p = l(i), q = l(j), z = d.z[i], w = d.z[j]; lo = Math.min(lo, z); if (z > hi) { hi = z; punt = p; } opp += (p - q) * (z + w) / 2; if (p - q > 8 && Math.abs(w - z) > .12 * (p - q)) goot = Math.min(goot, z, w); } return { lo, hi, goot: Math.min(goot, hi) - d.zg[a], punt, opp: Math.abs(opp) }; };

// normaal van elk vlak, uit alle driehoeken samen: preciezer dan de bytes in de tegel
const richtingen = (d, van, vlak, nv) => { const M = new Float64Array(nv * 3); for (let q = 0; q + 2 < d.ix.length; q += 3) { const a = d.ix[q], b = d.ix[q + 1], c = d.ix[q + 2], v = vlak[a]; if (a === b || van[v] < 0) continue; const ux = d.x[b] - d.x[a], uy = d.y[b] - d.y[a], uz = d.z[b] - d.z[a], wx = d.x[c] - d.x[a], wy = d.y[c] - d.y[a], wz = d.z[c] - d.z[a]; M[v * 3] += uy * wz - uz * wy; M[v * 3 + 1] += uz * wx - ux * wz; M[v * 3 + 2] += ux * wy - uy * wx; } return M; };
// assen van een dakvlak: langs de goot (x, y) en helling op (x, y, z). De goot is de laagste rand die vlak ligt; bij een plat dak telt de langste rand
const vlakAssen = (d, M, eerste, q) => { const L = Math.hypot(M[q * 3], M[q * 3 + 1], M[q * 3 + 2]) || 1, nx = M[q * 3] / L, ny = M[q * 3 + 1] / L, nz = M[q * 3 + 2] / L, h = Math.hypot(nx, ny), plat = nz > .985 || h < 1e-6, a = eerste[q], b = eerste[q + 1]; let tx = plat ? 1 : -ny / h, ty = plat ? 0 : nx / h, best = -1e9, as = null;
  for (let i = a; i < b; i++) { const j = i + 1 < b ? i + 1 : a, x = d.x[j] - d.x[i], y = d.y[j] - d.y[i], l = Math.hypot(x, y); if (l < 20) continue; const c = (x * tx + y * ty) / l, punt = plat ? l : Math.abs(d.z[j] - d.z[i]) < .1 * l && Math.abs(c) > .985 ? Math.min(l, 80) - d.z[i] - d.z[j] : -1e9; if (punt > best) { best = punt; const k = plat || c > 0 ? l : -l; as = [x / k, y / k]; } }
  if (as) [tx, ty] = as; return plat ? [tx, ty, -ty, tx, 0] : [tx, ty, -nz * ty, nz * tx, nx * ty - ny * tx]; };

// ---- randen van daken als vormen voor stadsdak.js: nok, goot, windveer, daktrim en zink, 14 getallen per stuk ----
// soort rand per hoekpunt (bouw/huisverf.py): 1 nok, 2 hoekkeper, 3 kilgoot, 4 goot, 5 vrije schuine rand, 6 rand van een plat dak, 7 knik; + 128 waar de ring sluit
export const RAND = { nok: 7, goot: 8, veer: 9, trim: 10, zink: 11 };
export const dakranden = (d, { kop: k, B }, lees16) => {
  if (!d || k.v !== 2) return new Float32Array(0); const s = d.los[3], T = lees16(B, k.tel, k.nv), uit = [], ix = d.ix, pandVan = new Int32Array(d.x.length).fill(-1); d.pand.forEach(([, , , a, n], i) => { if (ix[a] === ix[a + 1]) return; for (let q = a; q < a + n; q++) pandVan[ix[q]] = i; });
  let o = 0, r = 0, nd = 0; const P = i => [d.x[i] * s + d.los[0], d.y[i] * s + d.los[1], d.z[i] * s + d.los[2]], tint = (a, f) => a.map(v => v * f);
  for (let v = 0; v < k.nv; v++) { const a = o; o += T[v]; if (d.wand(a)) continue; const n = nd++, m = B[k.mat + n] & 15, kl = [0, 1, 2].map(q => B[k.kl[q] + n] / 255), van = r; r += T[v]; let begin = a;
    for (let i = a; i < o; i++) { const b = B[k.rand + van + i - a], w = b & 7, e = b > 127, j = e ? begin : i + 1; if (e) begin = i + 1; const p = pandVan[i]; if (!w || p < 0 || j >= o || j === i) continue; const A = P(i), Z = P(j), dx = Z[0] - A[0], dy = Z[1] - A[1], dz = Z[2] - A[2], L = Math.hypot(dx, dy); if (L < .3) continue;
      const id = +String(d.pand[p][0]).slice(-8), zd = (Math.imul(id, 2654435761) >>> 24) / 255, so = B[k.soort + p] & 15, jaar = d.pand[p][1] || 1970, az = Math.atan2(dy, dx), hel = Math.atan2(-dz, L), D = Math.hypot(L, dz), ox = dy / L, oy = -dx / L, pan = m === 1 || m === 2 || m === 3;
      // x, y, z, richting, lengte, breedte, hoogte, helling, kleur, soort; dx: uit de rand naar buiten, dz: omhoog, haaks op de helling
      const zet = (w, l, b, h, uit_, op, c) => { const sh = Math.sin(hel), ch = Math.cos(hel); uit.push((A[0] + Z[0]) / 2 + ox * uit_ + Math.cos(az) * sh * op, (A[1] + Z[1]) / 2 + oy * uit_ + Math.sin(az) * sh * op, (A[2] + Z[2]) / 2 + ch * op, az, l, b, h, hel, ...c, w, 0, 0); };
      const zink = [.5, .52, .53], wit = [.8, .79, .75], donker = [.2, .21, .22];
      if (w <= 2) { if (pan) zet(RAND.nok, D + .04, m === 3 ? .2 : .24, m === 3 ? .05 : .1, 0, m === 3 ? -.02 : -.035, m === 3 ? zink : tint(kl, .93)); else zet(RAND.zink, D, .22, .03, 0, -.01, m === 6 || m === 8 ? kl : tint(zink, .9)); }
      else if (w === 3) zet(RAND.zink, D, .24, .025, 0, 0, tint(zink, .8));
      else if (w === 4) zet(RAND.goot, D + .06, so === 9 ? .09 : .14, so === 9 ? .08 : .12, so === 9 ? .045 : .07, -.1, so === 9 || so === 8 ? zink : so < 4 && so > 0 ? wit : jaar > 1990 && zd < .4 ? donker : [.58, .6, .61]);
      else if (w === 5) zet(RAND.veer, D + .03, .04, so === 9 ? .12 : .2, .02, so === 9 ? -.09 : -.165, so === 8 ? zink : zd < .5 ? wit : zd < .72 ? donker : zd < .86 ? [.36, .27, .2] : tint(wit, .8));
      else if (w === 6) zet(RAND.trim, D + .06, so === 9 ? .08 : .12, .05, 0, -.012, so < 4 && so > 0 ? [.42, .44, .46] : zd < .62 ? [.67, .68, .69] : zd < .86 ? [.27, .28, .3] : wit);
      else zet(RAND.zink, D, .18, .03, 0, -.008, zink); } }
  return new Float32Array(uit);
};

// ---- laden en tekenen, voor omgeving.js ----
export const maakHuis = ({ gl, map, haal, klein, lees16, buffer, foto, beeldVan, vuil }) => {
  const EENHEID = 19, met = new Set(), VER = klein ? 450 : 1500; let bezig = 0, leeg = null, DR = null;
  const deuren = () => DR ||= fetch(map + 'stad/deuren.json?v=304400').then(r => r.ok ? r.json() : null).then(j => j && perPand(j)).catch(() => null); // voordeuren uit bouwtekeningen; zonder dat bestand blijven het gissingen
  // na het inlezen van een tegel: de extra gegevens erbij halen; lukt dat niet, dan blijft de tegel zoals hij is
  const vul = (d, naam, r) => { if (!d.vao || !d.pand.length || naam.startsWith('kern_')) return; Promise.all([haal(`${map}stad/huis/${naam}.bin?v=304400`), deuren()]).then(([h, D]) => { if (d.weg) return; const wand = i => r.kl[i] > 32767, q = gegevens({ ...d, ix: d.ixv || d.ix, ...r, wand }, h, lees16, D); if (!q) { console.warn('huis', naam, 'past niet bij de tegel; draai bouw/huisverf.py opnieuw'); return; }
    d.hb = buffer(q.buffer); d.dak = h.kop.foto; gl.bindVertexArray(d.vao); gl.bindBuffer(gl.ARRAY_BUFFER, d.hb); gl.enableVertexAttribArray(5); gl.vertexAttribPointer(5, 2, gl.UNSIGNED_SHORT, true, 12, 0); for (const [l, o] of [[6, 4], [7, 8]]) { gl.enableVertexAttribArray(l); gl.vertexAttribIPointer(l, 1, gl.UNSIGNED_INT, 12, o); } gl.bindVertexArray(null); d.naam = naam; TEGEL.set(naam, { d, maak: () => dakranden({ ...d, wand }, h, lees16) }); vuil(); }).catch(e => console.warn('huis', naam, e)); };
  const los = d => { if (d.dakT) { gl.deleteTexture(d.dakT); d.dakT = null; met.delete(d); } };
  const weg = d => { d.weg = true; los(d); if (d.hb) gl.deleteBuffer(d.hb); const t = TEGEL.get(d.naam); if (t && t.d === d) TEGEL.delete(d.naam); };
  const begin = p => { gl.vertexAttribI4ui(6, 0, 0, 0, 0); gl.vertexAttribI4ui(7, 0, 0, 0, 0); if (!p.u.dakT) return; leeg ||= beeldVan(new ImageData(1, 1)); gl.uniform1i(p.u.dakT, EENHEID); for (const d of met) if (d.v > VER * 1.8) los(d); };
  // de dakfoto's van de grote platte daken van een tegel, alleen dichtbij
  const zet = (p, t) => { const d = t.d; if (!p.u.dakM) return; d.v = t.v; if (d.dak && !d.dakT && !d.dakL && t.v < VER && bezig < 4) { d.dakL = true; bezig++; foto(`huis/${t.naam}.webp`, 0).then(async b => { if (klein) b = await createImageBitmap(b, { resizeWidth: b.width >> 1, resizeHeight: b.height >> 1 }); if (!d.weg) { d.dakT = beeldVan(b); gl.texParameterf(gl.TEXTURE_2D, gl.TEXTURE_MAX_LOD, 3); met.add(d); vuil(); } b.close(); d.dakL = false; }).catch(e => console.warn('dakfoto', t.naam, e)).finally(() => { bezig--; }); }
    gl.activeTexture(gl.TEXTURE0 + EENHEID); gl.bindTexture(gl.TEXTURE_2D, d.dakT || leeg); gl.activeTexture(gl.TEXTURE4); gl.uniform3f(p.u.dakM, d.dak ? d.dak[0] : 1, d.dak ? d.dak[1] : 1, d.dakT ? 1 : 0); };
  return { vul, weg, begin, zet };
};
// de randen van de daken van een geladen tegel, voor stadsdak.js; null als de tegel er (nog) niet is
const TEGEL = new Map(); export const randenVan = naam => { const t = TEGEL.get(naam); return t ? t.maak() : null; };
