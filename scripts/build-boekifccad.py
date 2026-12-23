"""Zet nagetekende figuren om naar IFCCAD en SVG, uit een en dezelfde bron.

    python scripts/build-boekifccad.py <deel>

Bron: data/leesboeken/tekeningen/wattjes-<n>/<figuur>.txt. De eerste regel is
`maat <breedte> <hoogte> [vergroting=5]`: het blad, in beeldpunten van de scan maal de vergroting.
Een regel met een laagnaam kiest de laag:
    zwaar | contour | dun | verborgen | afbreek | maatlijn | vlak
    arcering <hoek> <afstand>    (graden, linksom; ook kruisarcering door er twee te geven)
    tekst <hoogte> [hoek]
Daarna de objecten, met punten x y (y naar beneden):
    l lijn door punten, v gesloten vlak, r rechthoek x0 y0 x1 y1, c cirkel x y straal,
    b boog door drie punten, s vloeiende lijn door punten, p pijlpunt x y hoek (kijkrichting),
    t tekst: midden onder x y, daarna de woorden.
In de lagen arcering en vlak zijn v, r en c gevulde vlakken; `/` tussen punten van v begint een gat.
Na de regel `buiten` volgt wat in het vak valt maar niet bij de figuur hoort (gedrukte tekst, een
buurfiguur): dat komt wel in de SVG, zodat het blad heel blijft, maar niet in de IFCCAD.
"""
import json
import math
import sys
from html import escape
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent/'data'/'leesboeken'
LAAG = {'zwaar':(.8,[]),'dun':(.25,[]),'vlak':(.18,[]),'contour':(.5,[]),'verborgen':(.35,[12,6]),'afbreek':(.35,[60,14,5,14]),'maatlijn':(.25,[]),'arcering':(.18,[]),'tekst':(.25,[])}


def boog(p,q,r):
    """Middelpunt, straal, beginhoek en draaiing van de boog door drie punten."""
    (ax,ay),(bx,by),(cx,cy)=p,q,r; d=2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
    ux=((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d; uy=((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
    s=[math.atan2(y-uy,x-ux) for x,y in (p,q,r)]; t=2*math.pi; w=(s[2]-s[0])%t
    return (ux,uy),math.hypot(ax-ux,ay-uy),s[0],w if (s[1]-s[0])%t<w else w-t


def vloeiend(p, n=8):
    """Punten op een vloeiende lijn (Catmull-Rom) door de gegeven punten."""
    q=[p[0],*p,p[-1]]; uit=[]
    for a,b,c,d in zip(q,q[1:],q[2:],q[3:]):
        for i in range(n):
            t=i/n; uit.append([round(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3),2) for k in (0,1)])
    return uit+[p[-1]]


def lees(src):
    """Bronbestand -> (breedte, hoogte, vergroting, objecten)."""
    W=H=0; K=5; items=[]; laag=None; par=[]; buiten=False
    for nr,r in enumerate(open(src,encoding='utf-8'),1):
        w=r.split()
        if not w or w[0][0]=='#': continue
        try:
            if w[0]=='maat': W,H=float(w[1]),float(w[2]); K=float(w[3]) if len(w)>3 else 5; continue
            if w[0]=='buiten': buiten=True; continue
            if w[0] in LAAG: laag,par=w[0],[float(x) for x in w[1:]]; continue
            k=w[0]
            if k=='t': items.append((laag,'t',[float(w[1]),float(w[2])],' '.join(w[3:]),par,buiten)); continue
            gaten=[[float(x) for x in g.split()] for g in ' '.join(w[1:]).split('/')]; n=gaten[0]
            if k=='r': a,b,c,d=n; n=[a,b,c,b,c,d,a,d]; gaten=[n]; k='v'
            if k not in 'lvcbsp' or len(n)<(3 if k in 'cp' else 4) or k=='b' and len(n)!=6: raise ValueError('onbekend of te kort object')
            if k in 'cp': items.append((laag,k,n[:3],None,par,buiten)); continue
            rond=[[g[i:i+2] for i in range(0,len(g)-1,2)] for g in gaten]; p=rond[0]
            if k=='s': p=vloeiend(p); k='l'
            items.append((laag,k,p,rond[1:],par,buiten))
        except (ValueError,IndexError) as fout: raise SystemExit(f'{src} regel {nr}: {r.strip()} ({fout})')
    return W,H,K,items


def maak(src, uit, boek, naam):
    W,H,K,items=lees(src)
    R=f'/boek/{boek}/{naam}'; e=[]; y=lambda p:[round(p[0]/K,2),round((H-p[1])/K,2)]
    A='ifccad::'; svg=[]; defs=''; pats={}
    for laag,k,p,txt,par,buiten in items:
        at={A+'entity':{'layer':f'{R}/layer/{list(LAAG).index(laag)}'}}; dik=LAAG[laag][0]*1.6*K; ds=[v*K/5 for v in LAAG[laag][1]]; st=f'stroke-width="{dik:g}"'+(f' stroke-dasharray="{" ".join(f"{v:g}" for v in ds)}"' if ds else '')
        if laag in ('arcering','vlak') and k in 'vc':
            if k=='c': rand=[{'boundary':{'kind':'circle','center':y(p[:2]),'radius':round(p[2]/K,2)}}]; d=f'M{p[0]-p[2]:g} {p[1]:g}a{p[2]:g} {p[2]:g} 0 1 0 {2*p[2]:g} 0a{p[2]:g} {p[2]:g} 0 1 0 {-2*p[2]:g} 0z'
            else: rand=[{'boundary':{'kind':'polyline','vertices':[y(q) for q in g]}} for g in [p,*txt]]; d=''.join('M'+'L'.join(f'{a:g} {b:g}' for a,b in g)+'z' for g in [p,*txt])
            if laag=='vlak': vul={'kind':'solid'}; kleur='#000'
            else:
                ang,step=par; vul={'kind':'linePattern','name':'arcering','families':[{'angle':round(math.radians(ang),5),'basePoint':[0,0],'offset':[0,round(step/K,3)],'dashes':[]}]}; kleur=f'url(#a{pats.setdefault((ang,step),len(pats))})'
            at[A+'hatch']={'areaRule':'normal','fill':vul,'loops':rand}; svg.append(f'<path fill="{kleur}" fill-rule="evenodd" d="{d}"/>')
        elif k=='c':
            at[A+'geom::placement']={'origin':y(p[:2])+[0],'xAxis':[1,0,0],'yAxis':[0,1,0]}; at[A+'geom::circle']={'radius':round(p[2]/K,3)}; svg.append(f'<circle fill="none" stroke="#000" {st} cx="{p[0]:g}" cy="{p[1]:g}" r="{p[2]:g}"/>')
        elif k in 'lv':
            at[A+'geom::planarPolyline']={'vertices':[y(q) for q in p],'closed':k=='v'}; svg.append(f'<path fill="none" stroke="#000" stroke-linejoin="round" {st} d="M'+'L'.join(f'{a:g} {b:g}' for a,b in p)+('z' if k=='v' else '')+'"/>')
        elif k=='b':
            c,r,s,w=boog(*p); cc=y(c); at[A+'geom::placement']={'origin':cc+[0],'xAxis':[1,0,0],'yAxis':[0,1,0]}; at[A+'geom::arc']={'radius':round(r/K,3),'startParameter':-s,'sweepParameter':-w}
            svg.append(f'<path fill="none" stroke="#000" {st} d="M{p[0][0]:g} {p[0][1]:g}A{r:.1f} {r:.1f} 0 {int(abs(w)>math.pi)} {int(w>0)} {p[2][0]:g} {p[2][1]:g}"/>')
        elif k=='p':
            x0,y0,h=p; t=math.radians(h); q=[(x0,y0)]+[(x0-K*(3.4*math.cos(t)-s*math.sin(t)),y0+K*(3.4*math.sin(t)+s*math.cos(t))) for s in(1,-1)]
            at[A+'hatch']={'areaRule':'normal','fill':{'kind':'solid'},'loops':[{'boundary':{'kind':'polyline','vertices':[y(z) for z in q]}}]}; svg.append('<path d="M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in q)+'z"/>')
        else:
            t=math.radians(par[1] if len(par)>1 else 0); c,z=round(math.cos(t),5),round(math.sin(t),5)
            at[A+'geom::placement']={'origin':y(p)+[0],'xAxis':[c,z,0],'yAxis':[-z,c,0]}; at[A+'mText']={'height':par[0]/K,'attachment':'bottomCenter','content':[{'inlines':[{'kind':'run','text':txt}]}]}
            svg.append(f'<text x="{p[0]:g}" y="{p[1]:g}" font-size="{par[0]:g}" text-anchor="middle"{f' transform="rotate({-par[1]:g} {p[0]:g} {p[1]:g})"' if t else ''} font-family="{"Georgia,serif" if buiten else "Inter,Arial,sans-serif"}">{escape(txt)}</text>')
        if not buiten: e.append({'path':f'{R}/e{len(e)+1}','attributes':at})
    for (ang,step),i in pats.items(): defs+=f'<pattern id="a{i}" width="{step:g}" height="{step:g}" patternUnits="userSpaceOnUse" patternTransform="rotate({-ang:g})"><path d="M0 {step/2:g}H{step:g}" stroke="#000" stroke-width="{.36*K:g}"/></pattern>'
    lp=[{'path':f'{R}/linePattern/{i}','attributes':{A+'linePattern':{'name':n if d else 'Continuous','pattern':[v/5*(1 if j%2==0 else -1) for j,v in enumerate(d)]}}} for i,(n,(_,d)) in enumerate(LAAG.items())]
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
