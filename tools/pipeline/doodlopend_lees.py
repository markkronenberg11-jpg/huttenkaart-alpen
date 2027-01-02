"""Doodlopende, onzichtbare paden, stap 1: per OSM-extract.  python3 -I doodlopend_lees.py <extract.osm.pbf> <uit.pkl>
Bewaart de paden met trail_visibility horrible/no, de wegen daaromheen (twee stappen ver, om te zien waar ze op aansluiten)
en de punten in de buurt waar een pad wél mag eindigen (toppen, gebouwen, bronnen, uitzichtpunten, ...)."""
import collections,math,pickle,sys
import numpy as np,osmium
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
PAD={'path','footway','steps','bridleway'}
SLECHT={'horrible','no'}
BB=(4.9,43.4,17.3,48.5)
F=osmium.filter
SX,SY=math.cos(math.radians(46.8))*111320,110540
W={};kern=set()
for w in osmium.FileProcessor(sys.argv[1]).with_locations().with_filter(F.EntityFilter(osmium.osm.WAY)).with_filter(F.KeyFilter('highway')):
    n=w.nodes
    if len(n)<2 or not n[0].location.valid(): continue
    if not(BB[0]<n[0].lon<BB[2] and BB[1]<n[0].lat<BB[3]): continue
    t=w.tags; h=t['highway']; v=t.get('trail_visibility')
    try: a=np.array([(x.ref,round(x.lon*1e7),round(x.lat*1e7)) for x in n],dtype=np.int64)
    except osmium.InvalidLocationError: continue
    W[w.id]=(h,t.get('sac_scale'),v,t.get('name'),a)
    if h in PAD and v in SLECHT: kern.add(w.id)
ids=np.array(list(W));L=np.array([len(W[i][4]) for i in ids])
ref=np.concatenate([W[i][4][:,0] for i in ids]);eig=np.repeat(ids,L)
# eilandjes: losse stukjes pad (samen korter dan 300 m) die nergens op aansluiten
u,nr=np.unique(ref,return_inverse=True);beg=np.r_[0,np.cumsum(L)];los=np.ones(len(ref),bool);los[beg[1:]-1]=False
k=np.flatnonzero(los)
comp=connected_components(coo_matrix((np.ones(len(k),np.int8),(nr[k],nr[k+1])),shape=(len(u),len(u))),directed=False)[1]
wc=comp[nr[beg[:-1]]];lengte=collections.defaultdict(float);ok={}
for i,c in zip(ids.tolist(),wc.tolist()):
    a=W[i][4];lengte[c]+=np.hypot(*(np.diff(a[:,1:]/1e7,axis=0)*[SX,SY]).T).sum();ok[c]=ok.get(c,True) and W[i][0] in PAD
eiland=collections.defaultdict(list)
for i,c in zip(ids.tolist(),wc.tolist()):
    if ok[c] and lengte[c]<300: eiland[c].append(i)
eiland=list(eiland.values())
del u,nr,los,k,comp,wc
sel=set(kern)
for _ in range(2):
    k=np.unique(np.concatenate([W[i][4][:,0] for i in sel])) if sel else np.array([],dtype=np.int64)
    sel|=set(eig[np.isin(ref,k)].tolist())
sel|={i for e in eiland for i in e}
out={i:W[i] for i in sel}
T=cKDTree(np.concatenate([W[i][4][:,1:] for i in sel])/1e7*[SX,SY]) if sel else None
# alle andere wegen vlak bij: daar sluit een pad in het echt misschien op aan
alle=np.concatenate([W[i][4][:,1:] for i in ids])/1e7
na=T.query(alle*[SX,SY],distance_upper_bound=60,workers=1)[0]<60
weg=np.c_[alle[na],eig[na]]
del W,ref,alle
P=[]
K=('natural','tourism','amenity','man_made','historic','building','aerialway','leisure','climbing','information','ruins','ford','railway','waterway','place')
for o in osmium.FileProcessor(sys.argv[1]).with_locations().with_filter(F.EntityFilter(osmium.osm.NODE|osmium.osm.WAY)).with_filter(F.KeyFilter(*K)):
    t=o.tags
    if o.is_node(): p=[(o.lon,o.lat)];s=t.get('natural')
    elif 'building' in t or t.get('natural')=='water' or 'tourism' in t or 'leisure' in t or 'historic' in t or 'ruins' in t:
        p=[(x.lon,x.lat) for x in o.nodes if x.location.valid()];s='vlak'
    else: continue
    if s in('tree','tree_row','stone','rock','shrub','scree','cliff') or t.get('waterway'): continue
    for x,y in p:
        if BB[0]<x<BB[2] and BB[1]<y<BB[3]: P.append((x,y,1 if s in('peak','volcano','saddle') else 0))
P=np.array(P) if P else np.zeros((0,3))
if len(P) and T is not None: P=P[T.query(P[:,:2]*[SX,SY],distance_upper_bound=300)[0]<300]
pickle.dump(dict(wegen=out,kern=kern,eiland=eiland,weg=weg,punten=P),open(sys.argv[2],'wb'))
print(sys.argv[1],'wegen',len(ids),'slecht zichtbaar',len(kern),'eilandjes',len(eiland),'eromheen',len(out),'punten',len(P),flush=True)
