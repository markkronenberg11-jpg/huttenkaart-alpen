"""Zet de gevonden stukken van gaten_officieel.py in de vectortegels.  python3 -I gaten_tegels.py <map van de site> <gat.json>...
Alleen toevoegen: alles wat al in een tegel staat blijft. Moeilijkheid onbekend (s=0). Nog een keer draaien voegt niets dubbel toe."""
import collections,json,math,os,sys
import mapbox_vector_tile as mvt,shapely,shapely.affinity
from shapely.geometry import LineString,shape
S=sys.argv[1];T=collections.defaultdict(list)
def px(lo,la): return (lo+180)/360,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2
for f in sys.argv[2:]:
    for u in json.load(open(f)):
        g=LineString([px(*p) for p in u['g']])
        for z in(12,13):
            n=2**z;b=g.bounds;m=.016
            h=g.simplify(1/n/4096*1.5) if z<13 else g
            for x in range(int(b[0]*n-m),int(b[2]*n+m)+1):
                for y in range(int(b[1]*n-m),int(b[3]*n+m)+1):
                    q=shapely.clip_by_rect(h,(x-m)/n,(y-m)/n,(x+1+m)/n,(y+1+m)/n)
                    if not q.is_empty: T[z,x,y].append(shapely.affinity.affine_transform(q,[4096*n,0,0,4096*n,-x*4096,-y*4096]))
erbij=al=0
for (z,x,y),L in sorted(T.items()):
    p=f'{S}/o/{z}/{x}/{y}.pbf'
    d=mvt.decode(open(p,'rb').read(),default_options={'y_coord_down':True}) if os.path.exists(p) else {}
    F={l:[dict(geometry=shape(f['geometry']),properties=f['properties']) for f in v['features']] for l,v in d.items()}
    P=F.setdefault('path',[]);k0=len(P)
    for g in L:
        if any(f['properties']=={'c':'path','s':0} and f['geometry'].hausdorff_distance(g)<2 for f in P): al+=1;continue
        P.append(dict(geometry=g,properties={'c':'path','s':0}))
    if len(P)==k0: continue
    b=mvt.encode([dict(name=l,features=f) for l,f in F.items()],default_options=dict(y_coord_down=True,extents=4096))
    e=mvt.decode(b)
    for l in F: assert len(e[l]['features'])==len(F[l]),(p,l)
    os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(b);erbij+=len(P)-k0
print('tegels',len(T),'stukken erbij',erbij,'stond er al',al)
