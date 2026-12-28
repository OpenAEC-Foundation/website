#!/usr/bin/env python3
"""Haalt per deel van Wattjes een tekening uit de scan voor de omslag en maakt daar een masker van.

    python scripts/build-wattjes-omslagen.py <map> && node scripts/build-wattjes-omslagen.cjs <map>

K geeft per deel het figuur en de uitsnede; losse teksten en buurfiguren gaan eruit. Bij deel 4 is
de rechterhelft in de scan te vaag en daarom de spiegeling van de linkerhelft.
"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

S = sys.argv[1]


def fig(d,n):
    p=Path(f'data/leesboeken/bladen/wattjes-{d}/{n[:4]}.json'); j=json.loads(p.read_text(encoding='utf-8')); im=Image.new('L',j['s'],255); im.paste(Image.open(p.with_suffix('.webp')).convert('L'),tuple(j['b'][:2]))
    x,y,w,h=next(f[1:] for f in j['f'] if f[0]==n+'.svg'); return im.crop([round(v) for v in (x,y,x+w,y+h)])


K={1:('094L-366a',(28,125,812,808)),2:('038R-91',(316,794,703,1185)),3:('117R-401',(445,15,872,415)),4:('143R-426a',(28,616,430,1075)),5:('041L-64',(425,420,1046,945)),6:('111L-547',(0,168,918,958)),7:('046R-225',(72,16,645,752)),8:('083L-219',(0,0,895,932)),9:('148R-752',(50,362,880,1208)),10:('139R-445',(20,0,462,1141))}
for d,(n,b) in K.items():
    im=fig(d,n).crop(b); w,h=im.size; D=ImageDraw.Draw(im)
    if d==10: D.rectangle((0,0,165,215),fill=255); D.rectangle((262,0,w,300),fill=255)
    if d==2:
        m=Image.new('L',im.size,0); R=192/math.cos(math.pi/12); ImageDraw.Draw(m).polygon([(190+R*math.cos(math.pi*(i/6+1/12)),200+R*math.sin(math.pi*(i/6+1/12))) for i in range(12)],fill=255); im=Image.composite(im,Image.new('L',im.size,255),m)
    if d==2: D=ImageDraw.Draw(im); D.polygon([(0,0),(w,0),(w,11),(240,11),(135,11),(45,64),(0,140)],fill=255)
    if d==5: D.polygon([(0,0),(262,0),(28,250),(0,285)],fill=255); D.polygon([(332,0),(w,0),(w,262),(580,262)],fill=255)
    if d==9: [D.rectangle(q,fill=255) for q in ((0,0,260,85),(775,20,830,95),(125,265,185,315))]
    if d==4:
        a=int(w*.493); L=im.crop((0,0,a,h)); im=Image.new('L',(2*a,h),255); im.paste(L,(0,0)); im.paste(ImageOps.mirror(L),(a,0))
    z=max(2,round(1700/max(im.size))); im=im.resize((im.width*z,im.height*z),Image.LANCZOS).filter(ImageFilter.GaussianBlur(z*.35))
    a=np.asarray(im).astype(float); donker=np.percentile(a[a<215],20); wit=228; a=np.clip((wit-a)/(wit-donker)*1.25,0,1)
    v=np.zeros((*a.shape,4),'uint8'); v[...,3]=(a*255).astype('uint8'); Image.fromarray(v).save(f'{S}/g{d}.png'); print(d,im.size,round(donker))
