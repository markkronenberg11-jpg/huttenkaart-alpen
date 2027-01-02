"""Gaten in paden aanvullen met de officiële kaart van een land.
python3 -I gaten_officieel.py <weg.pkl van doodlopend_kies.py> <extract.osm.pbf> <uit.json> [at|ch|de|fr|<lijnen.json>] [W,Z,O,N]
Bronnen: at = GIP via basemap.at (CC BY 4.0), ch = swisstopo (ook Liechtenstein), de = basemap.de (CC BY 4.0), fr = IGN BD TOPO (Licence Ouverte 2.0);
<lijnen.json> = eigen bestand met paden, voor de Italiaanse regio's (zie gaten_italie.py).
Zoekt bij paden die in OpenStreetMap niet doorlopen het officiële pad op. Alleen het ontbrekende stuk komt erbij, en alleen als
het aan beide kanten op een bekend pad aansluit en minstens één kant nu doodloopt."""
import collections,json,math,os,pickle,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
import numpy as np,osmium,shapely,mapbox_vector_tile as mvt
from scipy.spatial import cKDTree
from shapely.geometry import shape,LineString,box
from shapely.ops import linemerge,transform
SX,SY=math.cos(math.radians(47.2))*111320,110540
Z=14;n=2**Z;D='/tmp/w/gip';os.makedirs(D,exist_ok=True)
PAD={'path','footway','steps','bridleway','via_ferrata'}
def px(lo,la): return (lo+180)/360*n,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
def ll(x,y): return x/n*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*y/n))))
LAND=sys.argv[4] if len(sys.argv)>4 else 'at'
VEC={ # tegelkaart, lagen, en wat daarin een voetpad is
 'at':('https://mapsneu.wien.gv.at/basemapv/bmapv/3857/tile/{z}/{y}/{x}.pbf',('GIP_L_GIP_144','GIP_BAUWERK_L_BRÜCKE'),lambda p:p.get('_symbol')==7),
 'ch':('https://vectortiles.geo.admin.ch/tiles/ch.swisstopo.base.vt/v1.0.0/{z}/{x}/{y}.pbf',('transportation',),lambda p:p.get('class') in('path','footway','via_ferrata')),
 'de':('https://sgx.geodatenzentrum.de/gdz_basemapde_vektor/tiles/v2/bm_web_de_3857/{z}/{x}/{y}.pbf',('Verkehrslinie',),lambda p:p.get('klasse') in('Fußweg','Rad- und Fußweg','(Kletter-)Steig im Gebirge')),
}
FR='https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAMES=BDTOPO_V3:troncon_de_route&OUTPUTFORMAT=application/json&SRSNAME=EPSG:4326&COUNT=3000&PROPERTYNAME=nature,fictif,geometrie&CQL_FILTER=BBOX(geometrie,{b},%27EPSG:4326%27)%20AND%20nature=%27Sentier%27'
def lijnen(q): return [c for c in getattr(q,'geoms',[q]) if c.geom_type=='LineString' and c.length>0]
BESTAND=None
if LAND.endswith('.json'):                              # eigen bestand: lijst van lijnen [[lon,lat],...]
    _L=[LineString([(a*SX,b*SY) for a,b in l]) for l in json.load(open(LAND)) if len(l)>1];BESTAND=(_L,shapely.STRtree(_L))
def haal(t):
    x,y=t;w,no=ll(x,y);o_,zu=ll(x+1,y+1);vak=box(w*SX,zu*SY,o_*SX,no*SY)
    if BESTAND: return t,[c for i in BESTAND[1].query(vak) for c in lijnen(BESTAND[0][i].intersection(vak))]
    f=f'{D}/{LAND}_{x}_{y}'
    u=FR.format(b=f'{w},{zu},{o_},{no}') if LAND=='fr' else VEC[LAND][0].format(z=Z,x=x,y=y)
    if not os.path.exists(f):
        subprocess.run(['curl','-sf','--compressed','-m','25','--retry','2','-A','hut-map-builder/0.1 (personal project)','-o',f,u])
    try:
        if LAND=='fr':
            L=json.load(open(f))['features'];assert len(L)<3000
            return t,[c for g in L if g['geometry'] for h in lijnen(shape(g['geometry'])) for c in lijnen(LineString([(a[0]*SX,a[1]*SY) for a in h.coords]).intersection(vak))]
        d=mvt.decode(open(f,'rb').read(),default_options={'y_coord_down':True})
    except Exception: return t,None
    o=[]
    for l in VEC[LAND][1]:
        if l not in d: continue
        e=d[l]['extent']
        for g in d[l]['features']:
            if not VEC[LAND][2](g['properties']): continue
            for c in lijnen(shape(g['geometry']).intersection(box(0,0,e,e))):
                o.append(LineString([(a*SX,b*SY) for a,b in (ll(x+u/e,y+v/e) for u,v in c.coords)]))
    return t,o
U=pickle.load(open(sys.argv[1],'rb'));vak=list(map(float,sys.argv[5].split(','))) if len(sys.argv)>5 else None
L=[];ids=[];soort=[];deg=collections.Counter()
for w in osmium.FileProcessor(sys.argv[2]).with_locations().with_filter(osmium.filter.KeyFilter('highway')):
    if not w.is_way() or len(w.nodes)<2: continue
    try: c=[(x.ref,x.lon,x.lat) for x in w.nodes]
    except osmium.InvalidLocationError: continue
    for i,q in enumerate(c): deg[q[0]]+=1 if i in(0,len(c)-1) else 2
    L.append(c);ids.append(w.id);soort.append((w.tags['highway'],w.tags.get('sac_scale')))
G=[LineString([(x*SX,y*SY) for _,x,y in c]) for c in L];ST=shapely.STRtree(G)
V=np.array([(x*SX,y*SY,deg[r]==1 and soort[k][0] in PAD) for k,c in enumerate(L) for r,x,y in c]);VT=cKDTree(V[:,:2]);VW=[k for k,c in enumerate(L) for _ in c]
los=V[V[:,2]==1];LT=cKDTree(los[:,:2]);LW=[k for k,v in zip(VW,V[:,2]) if v==1]
here=set(ids);zaad=[p for i,u in U.items() if i in here for p in(u[3][0],u[3][-1]) if vak is None or(vak[0]<p[0]<vak[2] and vak[1]<p[1]<vak[3])]
T={};nieuw=set()
for lo,la in zaad:
    for a in(-.004,0,.004):
        for b in(-.0027,0,.0027): nieuw.add(tuple(map(int,px(lo+a,la+b))))
print('paden die niet doorlopen',len(zaad)//2,'vakken',len(nieuw),flush=True)
def stukken():
    R=[l for r in T.values() if r for l in r]
    if not R: return []
    m=linemerge(shapely.unary_union(shapely.set_precision(shapely.MultiLineString(R),1.0)))
    o=[]
    for g in getattr(m,'geoms',[m]):
        near=ST.query(g,predicate='dwithin',distance=25)
        r=g.difference(shapely.unary_union([G[i] for i in near]).buffer(25)) if len(near) else g
        o+=[q for q in getattr(r,'geoms',[r]) if q.geom_type=='LineString' and q.length>10]
    m=linemerge(o) if len(o)>1 else shapely.MultiLineString(o)
    return list(getattr(m,'geoms',[m]))
def hecht(p):
    d,i=LT.query(p[:2])
    if d<60: return True,los[i][:2],LW[i]
    d,i=VT.query(p[:2])
    return (False,V[i][:2],VW[i]) if d<45 else None
for ronde in range(4):
    with ThreadPoolExecutor(4) as P: T.update(P.map(haal,sorted(nieuw-set(T))))
    S=stukken();nieuw=set()
    for s in S:                                         # loopt een aangehecht stuk een leeg vak in, haal dat er dan bij
        e=[s.coords[0],s.coords[-1]];h=[hecht(p) for p in e]
        if not any(h): continue
        for p,q in zip(e,h):
            if q is None:
                for a in(-.0001,.0001):
                    for b in(-.0001,.0001):
                        t=tuple(map(int,px(p[0]/SX+a,p[1]/SY+b)))
                        if t not in T: nieuw.add(t)
    if not nieuw: break
uit=[];tel=collections.Counter()
for s in S:
    a,b=hecht(s.coords[0]),hecht(s.coords[-1])
    if not a or not b: tel['één kant los' if a or b else 'helemaal los']+=1;continue
    if not(a[0] or b[0]): tel['geen dood einde']+=1;continue
    if tuple(a[1])==tuple(b[1]): tel['zelfde punt']+=1;continue
    c=LineString([tuple(a[1]),*s.simplify(1.5).coords,tuple(b[1])])
    sac=[soort[q[2]][1] for q in(a,b)]
    uit.append(dict(g=[[round(x/SX,5),round(y/SY,5)] for x,y in c.coords],m=round(c.length),sac=sac,w=[ids[a[2]],ids[b[2]]]));tel['gevuld']+=1
# korte gaatjes: twee doodlopende uiteinden tot 60 m van elkaar, met het officiële pad ertussen
al={tuple(sorted((tuple(u['g'][0]),tuple(u['g'][-1])))) for u in uit}
GL=[l for r in T.values() if r for l in r];GT=shapely.STRtree(GL)
zx=cKDTree(np.array(zaad)*[SX,SY])
for i,j in LT.query_pairs(60):
    p,q=los[i][:2],los[j][:2]
    if LW[i]==LW[j] or zx.query((p+q)/2)[0]>100: continue
    k=LineString([p,q])
    if k.length<1 or not len(GT.query(k.centroid,predicate='dwithin',distance=25)): continue
    g=[[round(x/SX,5),round(y/SY,5)] for x,y in(p,q)]
    if tuple(sorted(map(tuple,g))) in al: continue
    if any(ids[x] not in(ids[LW[i]],ids[LW[j]]) for x in ST.query(k,predicate='crosses')): continue
    uit.append(dict(g=g,m=round(k.length),sac=[soort[LW[i]][1],soort[LW[j]][1]],w=[ids[LW[i]],ids[LW[j]]]));tel['kort']+=1
json.dump(uit,open(sys.argv[3],'w'))
print('vakken',len(T),'mislukt',sum(v is None for v in T.values()),dict(tel),'km',round(sum(u['m'] for u in uit)/1000,1))
