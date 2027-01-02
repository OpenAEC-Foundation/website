// Hoe de grond en het water buiten het stationsgebied eruitzien. LICHT (licht, mist, schaduw, kern()) komt uit omgeving.js.
// Van dichtbij komt de structuur uit de klassekaart van bouw/stadsgrond.py (grondT) en de kleur van de bestrating uit kleurT; verder weg is het de luchtfoto.
import { FIJN } from './fotofijn.js?v=304700';
export const DICHT = [240, 420]; // m: tot de eerste afstand helemaal de getekende grond, vanaf de tweede alleen de foto
const STRAAT = `
uniform sampler2D grondT, kleurT; uniform float grondA;
vec3 warm(vec3 k){ return pow(k,vec3(2.2))*vec3(1.42,1.3,1.12); }
vec3 zacht4(sampler2D t, vec2 u){ vec2 n=vec2(textureSize(t,0)), p=u*n-.5, f=fract(p), i=floor(p), a=f*f, b=a*f; vec2 w0=(1.-3.*f+3.*a-b)/6., w1=(4.-6.*a+3.*b)/6., w3=b/6., w2=1.-w0-w1-w3, g0=w0+w1, g1=w2+w3, h0=(i-.5+w1/g0)/n, h1=(i+1.5+w3/g1)/n; // vloeiend tussen de beeldpunten van de foto, anders zie je dichtbij vierkantjes
  return g0.y*(g0.x*textureLod(t,vec2(h0.x,h0.y),0.).rgb+g1.x*textureLod(t,vec2(h1.x,h0.y),0.).rgb)+g1.y*(g0.x*textureLod(t,vec2(h0.x,h1.y),0.).rgb+g1.x*textureLod(t,vec2(h1.x,h1.y),0.).rgb); }
float voeg(float f, float b, float w){ return clamp((b+w*.5-f)/w,0.,1.)*min(1.,2.*b/w); } // deel van het beeldpunt dat voeg is: f = afstand tot het hart, b = halve breedte
float korrel(vec2 p, float s, float g0, float z){ float g=g0+log2(s); return g>5.5?.5:fbm(vec3(p*s,z+dot(p,vec2(.237,.391))*s),g); } // schuin door de ruis, anders zie je hem herhalen
// q = plek in de legrichting, v = grootte van een beeldpunt daarin; geeft (tint van de steen, voeg)
vec2 blokken(vec2 q, vec2 v, vec2 m, float half_, float b){ vec2 s=q/m; s.x+=half_*mod(floor(s.y),2.); vec2 c=floor(s), f=fract(s); f=min(f,1.-f)*m; return vec2(mix(.5,h13(vec3(c,4.)),clamp(1.6-max(v.x/m.x,v.y/m.y)*1.6,0.,1.)),max(voeg(f.x,b,v.x),voeg(f.y,b,v.y))); }
vec2 elleboog(vec2 q, vec2 v, float m, float b){ vec2 s=q/m, c=floor(s), f=s-c; float r=mod(c.x-c.y,4.); vec2 a=c; float l=f.x*m, h=(1.-f.x)*m, o=f.y*m, t=(1.-f.y)*m;
  if(r<.5) h=9.; else if(r<1.5){ l=9.; a.x-=1.; } else if(r<2.5){ o=9.; a.y-=1.; } else t=9.; // elke steen is twee hokjes groot
  return vec2(mix(.5,h13(vec3(a,5.)),clamp(1.6-max(v.x,v.y)/m*1.6,0.,1.)),max(voeg(min(l,h),b,v.x),voeg(min(o,t),b,v.y))); }
vec3 gras(vec3 c, vec2 p, float g0, float pix){ float a=korrel(p,.35,g0,1.), b=korrel(p,2.6,g0,2.), z=clamp(1.3-pix/.03,0.,1.); vec2 k=p+(b-.5)*.2; // sprieten: plukken in twee richtingen, met korrel ertussen
  float d=korrel(p,24.,g0,3.)*.55+mix(korrel(k*vec2(1.,.38)*mat2(.87,.5,-.5,.87),34.,g0,4.),korrel(k*vec2(1.,.38)*mat2(.5,-.87,.87,.5),34.,g0,5.),smoothstep(.42,.58,korrel(p,1.7,g0,6.)))*.45;
  c*=mix(.78,1.24,a)*mix(.8,1.2,b)*mix(1.,mix(.5,1.5,smoothstep(.25,.75,d)),z); return c*mix(vec3(1.08,1.,.84),vec3(.93,1.04,.92),smoothstep(.3,.7,korrel(p,.9,g0,5.))); }
int wint=0; // het vlak dat straat() op dit beeldpunt tekent
// F = de foto van 8 cm op deze plek (a: hoeveel die telt), Fb = dezelfde foto over een paar meter gemiddeld
vec3 straat(vec2 u, vec3 foto_, vec4 F, vec3 Fb, float pix, float g0, vec2 dx, vec2 dy){
  vec2 g=vec2(u.x,1.-u.y)*1000.; ivec2 i=ivec2(clamp(floor(g),0.,999.)); vec2 f=clamp(g-vec2(i),0.,1.); vec4 w=vec4((1.-f.x)*(1.-f.y),f.x*(1.-f.y),(1.-f.x)*f.y,f.x*f.y), d; ivec4 k, r;
  for(int n=0;n<4;n++){ ivec3 t=ivec3(texelFetch(grondT,i+ivec2(n&1,n>>1),0).rgb*255.+.5); r[n]=t.r; k[n]=(t.r&128)<<2|(t.r&15)<<5|t.g; /* 512: de straat loopt dwars op de legrichting, zie stadsgrond_richting.py */ d[n]=float(t.b)*.025; }
  // welk vlak wint hier: de afstanden van de vier punten eromheen, positief in het eigen vlak en negatief daarbuiten. Dat geeft een gladde rand
  float best=-9.; int kies=0; vec4 a=d; for(int n=0;n<4;n++){ vec4 q=mix(-d,d,vec4(equal(k,ivec4(k[n])))); float s=dot(w,q); if(s>best){ best=s; kies=k[n]; a=q; } }
  float D=max(best,0.); vec2 n=vec2(mix(a.y-a.x,a.w-a.z,f.y),-mix(a.z-a.x,a.w-a.y,f.x)); n/=max(length(n),1e-3); vec4 eigen=w*vec4(equal(k,ivec4(kies))); float som=max(dot(eigen,vec4(1.)),1e-4); ivec4 rs=(r>>4)&3;
  float stoep=dot(eigen,vec4(equal(rs,ivec4(1))))/som, band=dot(eigen,vec4(equal(rs,ivec4(2))))/som, goot=dot(eigen,vec4(equal(rs,ivec4(3))))/som, wagen=dot(w,vec4(notEqual(r&64,ivec4(0))));
  int soort=(kies>>5)&15; wint=soort; float h=float(kies&31)*${Math.PI / 64}, co=cos(h), si=sin(h); vec2 p=vP.xy, q=vec2(co*p.x+si*p.y,co*p.y-si*p.x), v=vec2(length(vec2(co*dx.x+si*dx.y,co*dy.x+si*dy.y)),length(vec2(co*dx.y-si*dx.x,co*dy.y-si*dy.x)))+1e-4;
  vec2 us=u+n*vec2(1.,1.)*max(.85-D,0.)/500.; us.y=1.-us.y; vec3 b=warm(texture(kleurT,us).rgb), c; float L=dot(b,vec3(.3,.59,.11)), wolk=korrel(p,.3,g0,7.), z=max(v.x,v.y); // kleur een stukje binnen het vlak pakken, dan lopen de kleuren niet over de rand
  vec2 qs=q, vs=v; if((kies&512)==0){ qs=q.yx; vs=v.yx; } // qs.x staat haaks op de straat: zo lopen de doorgaande voegen van tegels en klinkers dwars over de stoep
  bool hard=soort>=1&&soort<=7||soort>=14;
  if(hard){
    if(soort==1||soort==4){ c=mix(b,soort==4?vec3(1.5,.82,.7)*L:vec3(1.,.99,.96)*L,soort==4?.55:.75)*(soort==4?.86:.74); float s=korrel(p,40.,g0,1.), t=korrel(p,3.7,g0,2.), y=h13(vec3(floor(p*90.),8.)); c*=mix(.5,1.5,s)*mix(.92,1.08,t)*mix(.8,1.2,wolk)*(1.+(smoothstep(.86,1.,y)*.55-.035)*clamp(1.6-pix/.008,0.,1.)); } // korrel, met hier en daar een licht steentje
    else if(soort==2){ vec2 e=elleboog(q,v,.105,.0028); c=mix(b,vec3(1.22,.94,.8)*L,.45)*mix(.72,1.28,e.x)*(1.-.5*e.y); c*=mix(vec3(1.05,.98,.94),vec3(.95,1.02,1.05),fract(e.x*7.3))*mix(.82,1.18,wolk)*mix(.8,1.2,korrel(p,16.,g0,1.)); }
    else if(soort==3){ vec2 e=blokken(qs,vs,vec2(.3),.5,.0028); c=mix(b,vec3(1.03,1.,.93)*L,.5)*mix(.86,1.14,e.x)*(1.-.45*e.y)*mix(.84,1.16,wolk)*mix(.88,1.12,korrel(p,26.,g0,1.)); }
    else if(soort==15){ vec2 e=blokken(qs,vs,vec2(.21,.105),.5,.0028); c=b*mix(.76,1.24,e.x)*(1.-.48*e.y)*mix(.84,1.16,wolk)*mix(.86,1.14,korrel(p,24.,g0,1.)); }
    else if(soort==5){ vec2 e=blokken(q,v,vec2(2.),0.,.007); c=mix(b,vec3(1.03,1.,.94)*L,.4)*mix(.94,1.06,e.x)*(1.-.55*e.y)*mix(.82,1.18,wolk)*mix(.86,1.14,korrel(p,13.,g0,1.)); }
    else if(soort==7){ vec2 t=abs(fract(q/vec2(.2,.2))-.5); float gat=smoothstep(.36,.26,max(t.x,t.y)); gat=mix(.45,gat,clamp(1.5-z/.1,0.,1.)); c=mix(b*mix(.85,1.15,wolk),gras(L*vec3(.72,1.08,.45),p,g0,pix),gat); }
    else { float s=soort==14?14.:26.; c=b*mix(.45,1.55,smoothstep(.2,.8,korrel(p,s,g0,1.)))*mix(.8,1.2,korrel(p,3.1,g0,2.))*mix(.85,1.15,wolk); }
    // de echte straat eroverheen: vlekken, reparaties, putten en slijtage uit de foto. Wat veel lichter of donkerder is dan zijn omgeving (strepen, auto's, schaduwranden) telt niet mee
    if(F.a>.01){ float lf=dot(F.rgb,vec3(.3,.59,.11)), lb=dot(Fb,vec3(.3,.59,.11)), r=(lf+.006)/(lb+.006); vec3 kl=mix(vec3(r),(F.rgb+.006)/(Fb+.006),.3*smoothstep(.02,.08,lb)); c*=mix(vec3(1.),clamp(kl,.55,1.6),F.a*.8*(1.-smoothstep(.5,1.,abs(log2(r))))); } // in het donker is de kleur van de foto ruis, daar telt alleen licht en donker
    c*=mix(.8,1.,smoothstep(0.,.12,D+.06*korrel(p,5.,g0,3.)));
  } else { vec3 fo=warm(zacht4(beeld,vec2(u.x,1.-u.y)+vec2(n.x,-n.y)*max(.5-D,0.)/500.)); fo=mix(fo,F.rgb,F.a*.85); float lf=dot(fo,vec3(.3,.59,.11)), groen=smoothstep(-.02,.14,(fo.g-max(fo.r,fo.b))/max(lf,.02)); vec3 st=fo*mix(.7,1.3,korrel(p,21.,g0,1.))*mix(.84,1.16,korrel(p,3.3,g0,2.));
    if(soort==8) c=gras(mix(fo,lf*vec3(.86,1.14,.5),.4),p,g0,pix);
    else if(soort==9) c=mix(fo,lf*vec3(.78,1.18,.46),.6)*.74*mix(.5,1.45,smoothstep(.25,.75,korrel(p,1.9,g0,1.)))*mix(.5,1.5,smoothstep(.2,.8,korrel(p,9.,g0,2.)))*mix(.7,1.3,korrel(p,30.,g0,3.));
    else if(soort==10) c=mix(fo,lf*vec3(1.12,1.,.62),.45)*mix(.5,1.5,smoothstep(.25,.75,korrel(p,15.,g0,1.)))*mix(.7,1.3,korrel(p,1.3,g0,2.));
    else if(soort==12){ vec2 e=blokken(q,v,vec2(.3),.5,.003); float rand=korrel(p,2.3,g0,6.)*.6+korrel(p,9.,g0,8.)*.4-.5, gr=smoothstep(.0,.09,groen-.42+rand*.9), st_=smoothstep(.02,.1,.085-lf+rand*.09); // tuinen: van de foto alleen licht of donker en groen of niet, met een scherpe rand ertussen
      vec3 tegel=mix(fo,vec3(1.04,1.,.92)*lf,.72); tegel*=clamp(lf,.1,.34)/max(lf,.02)*mix(.8,1.2,e.x)*(1.-.45*e.y)*mix(.82,1.18,wolk)*mix(.85,1.15,korrel(p,24.,g0,1.));
      vec3 gz=gras(mix(fo,lf*vec3(.84,1.16,.5),.55)*clamp(lf,.05,.26)/max(lf,.02),p,g0,pix), blad=mix(fo,lf*vec3(.8,1.18,.48),.5)*mix(.35,1.7,smoothstep(.25,.75,korrel(p,3.1,g0,1.)))*mix(.45,1.55,smoothstep(.2,.8,korrel(p,12.,g0,2.))); c=mix(tegel,mix(gz,blad*1.15,st_),gr); }
    else if(soort==11) c=mix(st*mix(.75,1.25,korrel(p,8.,g0,3.)),gras(fo,p,g0,pix),groen);
    else if(soort==13) c=gras(fo,p*vec2(1.,.6),g0,pix)*mix(.6,1.35,korrel(p,4.,g0,1.));
    else c=mix(st,gras(fo,p,g0,pix),groen);
    if(wagen>.01) c=mix(c,b*mix(.75,1.25,korrel(p,24.,g0,1.)),smoothstep(.2,.6,wagen)); }
  // stoeprand: lichte betonband met een donkere streep waar hij boven de rijbaan uitsteekt; opsluitband: smal en vlak
  float la=abs(dot(n,vec2(co,si)))>.707?q.y:q.x, na=voeg(abs(fract(la)-.5),.004,abs(dot(n,vec2(co,si)))>.707?v.y:v.x), a_=max(z,.004); // een voeg per meter
  float kb=stoep*clamp((.15-D)/a_+.5,0.,1.), ob=band*clamp((.06-D)/a_+.5,0.,1.); c=mix(c,vec3(.34,.335,.31)*mix(.8,1.2,korrel(p,19.,g0,1.))*mix(.86,1.12,wolk)*(1.-.5*na),max(kb,ob*.75));
  c*=1.-stoep*.5*clamp((.025-D)/a_+.5,0.,1.)*min(1.,.05/a_); c*=1.-stoep*.35*voeg(abs(D-.155),.004,a_); c*=1.-goot*.42*smoothstep(.2,.0,D); c*=1.-band*.4*voeg(abs(D-.064),.004,a_);
  float ver=smoothstep(.08,.3,pix); return mix(c,mix(c,foto_,hard?.35:1.),ver*(1.-wagen)); }
`;
export const grondVerf = (KOP, LICHT, RINGEN = 2) => {
  const GROND_V = KOP + `layout(location=0) in vec2 q; layout(location=1) in float h; layout(location=2) in vec2 n; uniform mat4 PV; uniform vec4 los; uniform float tij; out vec3 vP; flat out vec3 vN; out vec3 nN;
void main(){ float z=h*.01-30.; if(abs(z-.93)<.006) z+=tij; /* het water gaat mee met het getij, zie getij.js */ vP=vec3(q*los.z+los.xy,z); vN=vec3(0,0,1); nN=vec3(n,sqrt(max(1.-dot(n,n),0.))); gl_Position=PV*vec4(vP,1.); }`;
  const GROND_F = KOP + 'in vec3 nN; uniform sampler2D beeld, waterT; uniform vec4 fv, oudV, oudW; uniform sampler2D oudA, oudB; uniform vec3 oudM; uniform float grof; uniform sampler2D zomT; uniform vec4 zomV;' + LICHT + FIJN(RINGEN) + STRAAT + `
vec4 blad(sampler2D s, vec4 v, float pix){ vec2 k=(vP.xy-v.xy)/v.zw; k.y=1.-k.y; return any(lessThan(k,vec2(0.)))||any(greaterThan(k,vec2(1.)))?vec4(0.):textureLod(s,k,log2(max(pix*float(textureSize(s,0).x)/v.z,1.))); } // oude kaart op zijn eigen plek
void main(){ vec2 dx=dFdx(vP.xy), dy=dFdy(vP.xy); if(kern()) discard; vec2 u=(vP.xy-fv.xy)/fv.zw; float ver=length(oog-vP), pix=ver*beeldpunt, g0=log2(pix*8.), w=smoothstep(.35,.65,texture(waterT,u).r); vec3 N=normalize(nN), c=warm(texture(beeld,vec2(u.x,1.-u.y)).rgb), fb; vec4 F=fijn(vP.xy,pix,fb); F.rgb=warm(F.rgb); fb=warm(fb); c=mix(c,F.rgb,F.a*(1.-w));
  float dicht=grondA*(1.-smoothstep(${DICHT[0]}.,${DICHT[1]}.,ver))*(1.-w); if(oudM.z<.5) dicht*=1.-oudM.y; // onder een oude kaart geen nieuwe bestrating
  vec3 v=c*mix(1.,mix(.8,1.2,fbm(vP*2.3,g0+1.)),clamp(1.4-pix/.12,0.,1.)*(1.-w)); c=dicht>.004?mix(v,straat(u,c,F,fb,pix,g0,dx,dy),dicht):v;
  // zomer: begroeid terrein krijgt de kleur van de zomerfoto (bouw/zomergrond.py), met de details van de gewone foto, die van voor het uitlopen van het blad is
  if(zomV.z>0.&&jaar.x>.01&&w<.99){ vec2 z=(vP.xy-zomV.xy)/zomV.zw; if(z.x>0.&&z.x<1.&&z.y>0.&&z.y<1.){ float zy=clamp((1.-z.y)*.5,.0004,.4996), m=textureLod(zomT,vec2(z.x,zy+.5),0.).r; if(m>.02){
    vec2 uv=vec2(u.x,1.-u.y); vec3 f=texture(beeld,uv).rgb, b=textureLod(beeld,uv,max(log2(zomV.z/float(textureSize(zomT,0).x)*float(textureSize(beeld,0).x)/fv.z),0.)).rgb; float hi=max(f.r,max(f.g,f.b)), g=max(smoothstep(.07,.18,(hi-min(f.r,min(f.g,f.b)))/max(hi,.02)),smoothstep(.7,.95,m)); // grijze paden kleuren niet mee
    if(dicht>.004) g=mix(g,wint==8||wint==9||wint==10||wint==11||wint==13?1.:0.,dicht); // het getekende vlak zelf, met zijn gladde rand; per vakje van een halve meter geeft het tandjes langs schuine wegen
    c*=mix(vec3(1.),clamp(warm(textureLod(zomT,vec2(z.x,zy),0.).rgb)/max(warm(b),vec3(.004)),.04,5.),jaar.x*m*g*(1.-w)); } } }
  if(grof>.5){ if(max(w*2.,1.-dicht)>h13(vec3(gl_FragCoord.xy,9.+zaad))) discard; float s=korrel(vP.xy,3.,g0,1.), k=korrel(vP.xy,24.,g0,2.); c=mix(c,vec3(.62,.61,.57)*mix(.86,1.1,s),mix(1.,smoothstep(.16,.34,k*.6+s*.4),clamp(1.4-pix/.02,0.,1.))); } // verf op de weg, hier en daar gesleten
  if(w>.01){ float e=.25, f=clamp(1.3-length(oog-vP)/500.,.06,1.); vec3 q=vP*vec3(.5,.5,1.); float a=fbm(q,g0); N=normalize(mix(N,vec3((a-fbm(q+vec3(e,0,0),g0))*.7*f,(a-fbm(q+vec3(0,e,0),g0))*.7*f,1.),w)); c=mix(c,c*.22+vec3(.008,.017,.018),w); }
  uit=belicht(c,N,.85,vec3(0),w);
  if(oudM.z>.5){ vec2 k=(vP.xy-oudV.xy)/oudV.zw; k.y=1.-k.y; vec4 q=textureLod(oudA,k,log2(max(pix/5.,1.))); if(all(greaterThan(k,vec2(0.)))&&all(lessThan(k,vec2(1.)))&&q.a>.01) uit.rgb=mix(uit.rgb,q.rgb/q.a*(.34+.9*dot(uit.rgb,vec3(.3,.55,.15))),q.a*oudM.y); } // kaart met waarden, het licht en de vormen van de foto blijven zichtbaar
  else if(oudM.y>0.){ vec4 a=blad(oudA,oudV,pix), b=blad(oudB,oudW,pix), q=(oudM.x>1.5?b+a*(1.-b.a):mix(a,b,oudM.x))*oudM.y; uit.rgb=uit.rgb*(1.-q.a)+q.rgb*vec3(.97,.94,.88); } }`; // oude kaart over het terrein, even licht als het blad bij het station
  return [GROND_V, GROND_F];
};
