"""Een land erbij (Duitsland, Slovenië), stap 1: per routecel de invoer voor route2.py en peak_route.py klaarzetten.
  python3 -I voorbereiden.py <map van de site> <DE|SI>
Leest /tmp/w/data/ax_*.pkl (alps_extract.py), /tmp/w/data/peaks.pkl (peaks_extract.py) en de grenzen uit /tmp/w/data/si/grens_*.osm.
Bestaande hutten komen uit huts.json (zelfde id's en plaatsen); nieuw zijn alleen hutten en toppen in dat land."""
import json,pickle,glob,os,sys,collections
import osmium
from shapely.geometry import LineString,Point,box
from shapely.ops import polygonize,unary_union
from shapely.prepared import prep
S=sys.argv[1]+'/';W=f'/tmp/w/nl/{sys.argv[2]}/';sys.path.insert(0,'/tmp/w/scripts')
from alps_poly import ALPS,PALPS
import shutil;shutil.rmtree(W,ignore_errors=True);os.makedirs(W)
def grens(f):
    return unary_union(list(polygonize(unary_union([LineString([(n.lon,n.lat) for n in w.nodes]) for w in osmium.FileProcessor(f,osmium.osm.NODE|osmium.osm.WAY).with_locations() if w.is_way()]))))
LAND={k:grens(f'/tmp/w/data/si/grens_{k}.osm').intersection(ALPS.buffer(.1)) for k in[sys.argv[2]]}
pickle.dump(LAND,open(W+'land.pkl','wb'));PL={k:prep(v) for k,v in LAND.items()};print({k:round(v.area,3) for k,v in LAND.items()})
def land(lo,la):
    p=Point(lo,la);return next((k for k,v in PL.items() if v.contains(p)),None)
X0,Y0,DX,DY,MX,MY=5.2,43.6,1.0,0.75,0.4,0.3 # zelfde cellen als tile_split.py
Z=unary_union(list(LAND.values())).intersection(ALPS).buffer(.15)
cells={(i,j):c for i in range(12) for j in range(7) for c in[(X0+i*DX,Y0+j*DY,X0+(i+1)*DX,Y0+(j+1)*DY)] if PALPS.intersects(box(*c)) and Z.intersects(box(*c))}
H=json.load(open(S+'huts.json'));oud={h['i']:h for h in H};AL={};nieuw={};weg=[];out={c:dict(ways={},glac=[]) for c in cells}
def cellen(x0,y0,x1,y1): return [c for c,(w,s,e,n) in cells.items() if x1>=w-MX and x0<=e+MX and y1>=s-MY and y0<=n+MY]
for f in sorted(glob.glob('/tmp/w/data/ax_*.pkl')):
    d=pickle.load(open(f,'rb'))
    for h in d['huts']:
        if h['i'] in oud or h['i'] in nieuw or 'name' not in h['t']:continue
        k=land(h['lo'],h['la'])
        if not k:continue
        # dezelfde hut als punt én als gebouw: één keer
        if any(o['n'].lower()==h['t']['name'].lower() and abs(o['la']-h['la'])<.0015 and abs(o['lo']-h['lo'])<.002 for o in H)or any(o['t']['name'].lower()==h['t']['name'].lower() and abs(o['la']-h['la'])<.0015 and abs(o['lo']-h['lo'])<.002 for o in nieuw.values()):weg.append(h['t']['name']);continue
        h['land']=k;nieuw[h['i']]=h
    for w in d['ways']:
        c=w['c']
        for q in cellen(c[:,0].min(),c[:,1].min(),c[:,0].max(),c[:,1].max()):out[q]['ways'].setdefault(w['id'],w)
    for g in d['glac']:
        for p in getattr(g['g'],'geoms',[g['g']]):
            for q in cellen(*p.bounds):out[q]['glac'].append(list(p.exterior.coords))
    print(os.path.basename(f),flush=True)
AH=[dict(i=h['i'],la=h['la'],lo=h['lo'],t={'name':h['n']}) for h in H]+list(nieuw.values())
PO={p['i']:p for p in json.load(open(S+'peaks.json'))};PN={p['i']:p for p in pickle.load(open('/tmp/w/data/peaks.pkl','rb')) if p['i'] not in PO and land(p['lo'],p['la'])}
AP=list(PO.values())+list(PN.values())
pickle.dump(dict(huts=nieuw,peaks=PN,landen={h['i']:land(h['lo'],h['la']) for h in AH},plan={p['i']:land(p['lo'],p['la']) for p in AP}),open(W+'nieuw.pkl','wb'))
for c,(w,s,e,n) in cells.items():
    v=out[c];huts=[h for h in AH if w-MX<=h['lo']<=e+MX and s-MY<=h['la']<=n+MY]
    if not v['ways'] or not huts:continue
    for x in huts:x.setdefault('t',{})
    pickle.dump(dict(huts=huts,ways=list(v['ways'].values()),glac=v['glac'],peaks=[p for p in AP if w<=p['lo']<e and s<=p['la']<n]),open(f'{W}in_{c[0]}_{c[1]}.pkl','wb'),protocol=5)
    open(f'{W}core_{c[0]}_{c[1]}','w').write(f'{w},{s},{e},{n}');print(c,len(huts),len(v['ways']),flush=True)
print('nieuwe hutten',collections.Counter(h['land'] for h in nieuw.values()),'dubbel',weg,'nieuwe toppen in OSM',len(PN))
