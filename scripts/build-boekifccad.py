"""Zet nagetekende figuren om naar IFCCAD en SVG, uit een en dezelfde bron.

    python scripts/build-boekifccad.py <deel>

Bron: data/leesboeken/tekeningen/wattjes-<n>/<figuur>.txt, in beeldpunten van de vijf
keer vergrote scan. Eerst een regel `maat <breedte> <hoogte>`. Een regel met een laagnaam
kiest de laag (contour, verborgen, afbreek, maatlijn, arcering <hoek> <afstand>, tekst <hoogte>).
Daarna: l lijn, v gesloten vlak, r rechthoek, b boog door drie punten, p pijlpunt <x y hoek>,
t tekst <x y woorden>.
"""
import json
import math
import sys
from html import escape
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent/'data'/'leesboeken'
K = 5  # vergroting van de scan
LAAG = {'contour':(.5,[]),'verborgen':(.35,[12,6]),'afbreek':(.35,[60,14,5,14]),'maatlijn':(.25,[]),'arcering':(.18,[]),'tekst':(.25,[])}


def boog(p,q,r):
    """Middelpunt, straal, beginhoek en draaiing van de boog door drie punten."""
    (ax,ay),(bx,by),(cx,cy)=p,q,r; d=2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
    ux=((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d; uy=((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
    s=[math.atan2(y-uy,x-ux) for x,y in (p,q,r)]; t=2*math.pi; w=(s[2]-s[0])%t
    return (ux,uy),math.hypot(ax-ux,ay-uy),s[0],w if (s[1]-s[0])%t<w else w-t


def maak(src, uit, boek, naam):
    items=[]; laag=None; par=[]
    for r in open(src,encoding='utf-8'):
        r=r.strip()
        if not r or r[0]=='#': continue
        w=r.split()
        if w[0]=='maat': W,H=float(w[1]),float(w[2]); continue
        if w[0] in LAAG: laag,par=w[0],[float(x) for x in w[1:]]; continue
        if w[0]=='t': items.append((laag,'t',[float(w[1]),float(w[2])],' '.join(w[3:]),par)); continue
        n=[float(x) for x in w[1:]]; k=w[0]
        if k=='r': a,b,c,d=n; n=[a,b,c,b,c,d,a,d]; k='v'
        items.append((laag,k,[n[i:i+2] for i in range(0,len(n)-1,2)] if k!='p' else n,None,par))
    R=f'/boek/{boek}/{naam}'; e=[]; y=lambda p:[round(p[0]/K,2),round((H-p[1])/K,2)]
    A='ifccad::'; svg=[]; defs=''; pats={}
    for laag,k,p,txt,par in items:
        at={A+'entity':{'layer':f'{R}/layer/{list(LAAG).index(laag)}'}}; dik=LAAG[laag][0]*8; ds=LAAG[laag][1]; st=f'stroke-width="{dik:g}"'+(f' stroke-dasharray="{" ".join(map(str,ds))}"' if ds else '')
        if laag=='arcering':
            ang,step=par; at[A+'hatch']={'areaRule':'normal','fill':{'kind':'linePattern','name':'hout','families':[{'angle':round(math.radians(ang),5),'basePoint':[0,0],'offset':[0,step/K],'dashes':[]}]},'loops':[{'boundary':{'kind':'polyline','vertices':[y(q) for q in p]}}]}
            i=pats.setdefault((ang,step),len(pats)); svg.append(f'<path fill="url(#a{i})" d="M'+'L'.join(f'{a:g} {b:g}' for a,b in p)+'z"/>')
        elif k in 'lv':
            at[A+'geom::planarPolyline']={'vertices':[y(q) for q in p],'closed':k=='v'}; svg.append(f'<path fill="none" stroke="#000" stroke-linejoin="round" {st} d="M'+'L'.join(f'{a:g} {b:g}' for a,b in p)+('z' if k=='v' else '')+'"/>')
        elif k=='b':
            c,r,s,w=boog(*p); cc=y(c); at[A+'geom::placement']={'origin':cc+[0],'xAxis':[1,0,0],'yAxis':[0,1,0]}; at[A+'geom::arc']={'radius':round(r/K,3),'startParameter':-s,'sweepParameter':-w}
            svg.append(f'<path fill="none" stroke="#000" {st} d="M{p[0][0]:g} {p[0][1]:g}A{r:.1f} {r:.1f} 0 {int(abs(w)>math.pi)} {int(w>0)} {p[2][0]:g} {p[2][1]:g}"/>')
        elif k=='p':
            x0,y0,h=p; t=math.radians(h); q=[(x0,y0)]+[(x0+ -17*math.cos(t)+s*5*math.sin(t),y0+17*math.sin(t)+s*5*math.cos(t)) for s in(1,-1)]
            at[A+'hatch']={'areaRule':'normal','fill':{'kind':'solid'},'loops':[{'boundary':{'kind':'polyline','vertices':[y(z) for z in q]}}]}; svg.append('<path d="M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in q)+'z"/>')
        else:
            at[A+'geom::placement']={'origin':y(p)+[0],'xAxis':[1,0,0],'yAxis':[0,1,0]}; at[A+'mText']={'height':par[0]/K,'attachment':'bottomCenter','content':[{'inlines':[{'kind':'run','text':txt}]}]}
            svg.append(f'<text x="{p[0]:g}" y="{p[1]:g}" font-size="{par[0]:g}" text-anchor="middle" font-family="Inter,Arial,sans-serif">{escape(txt)}</text>')
        e.append({'path':f'{R}/e{len(e)+1}','attributes':at})
    for (ang,step),i in pats.items(): defs+=f'<pattern id="a{i}" width="{step:g}" height="{step:g}" patternUnits="userSpaceOnUse" patternTransform="rotate({-ang:g})"><path d="M0 {step/2:g}H{step:g}" stroke="#000" stroke-width="1.8"/></pattern>'
    lp=[{'path':f'{R}/linePattern/{i}','attributes':{A+'linePattern':{'name':n if d else 'Continuous','pattern':[v/K*(1 if j%2==0 else -1) for j,v in enumerate(d)]}}} for i,(n,(_,d)) in enumerate(LAAG.items())]
    la=[{'path':f'{R}/layer/{i}','attributes':{A+'layer':{'name':n,'appearance':{'color':{'rgb':[0,0,0]},'linePattern':f'{R}/linePattern/{i}','lineWeight':w,'opacity':1}}}} for i,(n,(w,_)) in enumerate(LAAG.items())]
    kids={'model':R+'/layout/1',**{f'linePattern{i}':n['path'] for i,n in enumerate(lp)},**{f'layer{i}':n['path'] for i,n in enumerate(la)}}
    data=[{'path':R,'children':kids,'attributes':{A+'drawing':{},'openaec::label':naam}},{'path':R+'/layout/1','children':{str(i):n['path'] for i,n in enumerate(e)},'attributes':{A+'layout':{'kind':'Model','name':'Model','tabIndex':0}}},*lp,*la,*e]
    json.dump({'header':{'id':'urn:openaec:boeken:'+boek+':'+naam,'ifcxVersion':'ifcx_alpha','dataVersion':'0.1.0','author':'OpenAEC Foundation','timestamp':'2026-12-23T00:00:00Z'},'imports':[{'uri':'urn:example:ifccad:0.1.0'}],'schemas':{},'data':data},open(f'{uit}.ifccad','w',encoding='utf-8',newline='\n'),ensure_ascii=False,separators=(',',':'))
    open(f'{uit}.svg','w',encoding='utf-8',newline='\n').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:g} {H:g}" width="{W/K:g}" height="{H/K:g}"><defs>{defs}</defs>'+''.join(svg)+'</svg>'); print(naam,len(e),'objecten')


if __name__ == '__main__':
    boek = 'wattjes-'+sys.argv[1]; uit = DATA/'figuren'/boek; uit.mkdir(parents=True, exist_ok=True)
    for bron in sorted((DATA/'tekeningen'/boek).glob('*.txt')):
        maak(bron, uit/bron.stem, boek, bron.stem)
    vorm = DATA/'opmaak'/f'{boek}.json'; data = json.loads(vorm.read_text(encoding='utf-8'))
    data['ifccad'] = sorted(p.stem+'.svg' for p in uit.glob('*.ifccad')); data['vectors'] = sorted({p.name for p in uit.glob('*.svg')} & set(data['figures']))
    vorm.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
