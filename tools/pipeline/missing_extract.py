# Paden rond toppen die nog niet in peaks.json staan. python3 tools/pipeline/missing_extract.py <regio.osm.pbf> <uit.npz> <toppen.json>
# Uitvoer: knooppunten (osm-id, lat, lon) en stukken pad (van, naar, soort weg, SAC), plus gletsjers als punten-lijsten.
import json,sys,pickle
import numpy as np, osmium
SAC={'strolling':1,'hiking':1,'mountain_hiking':2,'demanding_mountain_hiking':3,'alpine_hiking':4,'demanding_alpine_hiking':5,'difficult_alpine_hiking':6}
HW=['path','footway','steps','via_ferrata','bridleway','track','service','unclassified']
near=set()
for p in json.load(open(sys.argv[3])):
    y,x=int(p['la']*20),int(p['lo']*20) # vakken van 0,05 graad; ruim 10 km om elke top
    near.update((a,b) for a in range(y-2,y+3) for b in range(x-3,x+4))
ids=[];la=[];lo=[];U=[];V=[];K=[];S=[];G=[]
fp=osmium.FileProcessor(sys.argv[1],osmium.osm.NODE|osmium.osm.WAY).with_locations().with_filter(osmium.filter.EntityFilter(osmium.osm.WAY)).with_filter(osmium.filter.TagFilter(*[('highway',h) for h in HW],('natural','glacier')))
for w in fp:
    n=w.nodes
    try:
        a=n[0].location
        if (int(a.lat*20),int(a.lon*20)) not in near:continue
        t=w.tags
        if t.get('natural')=='glacier':
            G.append([(x.lon,x.lat) for x in n]);continue
        foot=t.get('foot')
        if foot=='no' or t.get('access') in('private','no') and foot not in('yes','designated','permissive'):continue
        r=[(x.ref,x.lat,x.lon) for x in n]
    except osmium.InvalidLocationError:continue
    k=HW.index(t.get('highway'));s=SAC.get(t.get('sac_scale'),0)
    for q in r:ids.append(q[0]);la.append(q[1]);lo.append(q[2])
    for q,z in zip(r,r[1:]):U.append(q[0]);V.append(z[0]);K.append(k);S.append(s)
np.savez(sys.argv[2],ids=np.array(ids,np.int64),la=np.array(la),lo=np.array(lo),U=np.array(U,np.int64),V=np.array(V,np.int64),K=np.array(K,np.int8),S=np.array(S,np.int8))
pickle.dump(G,open(sys.argv[2]+'.gl','wb'));print(sys.argv[1],len(U),len(G),flush=True)
