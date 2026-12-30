# Paden, gletsjers en toppen binnen ~20 km van de nieuwe hutten
import osmium,sys,json,pickle,numpy as np
from osmium.geom import WKBFactory
from shapely import wkb
F=WKBFactory();N=json.load(open('/tmp/w/nh/nieuw.json'))
BB=[(h['lo']-.27,h['la']-.18,h['lo']+.27,h['la']+.18) for h in N]
def near(x0,y0,x1,y1): return any(x1>=a and x0<=c and y1>=b and y0<=d for a,b,c,d in BB)
HW={'path','footway','steps','via_ferrata','bridleway','track','service','unclassified','residential','tertiary','living_street','pedestrian','secondary'}
ways=[];gl=[];pk=[]
f=sys.argv[1]
for o in osmium.FileProcessor(f).with_locations().with_areas(osmium.filter.TagFilter(('natural','glacier'))).with_filter(osmium.filter.KeyFilter('highway','natural')):
    t=o.tags
    if o.is_node():
        if t.get('natural') in('peak','volcano') and t.get('name') and near(o.location.lon,o.location.lat,o.location.lon,o.location.lat):
            pk.append(dict(i=o.id,la=o.location.lat,lo=o.location.lon,t=dict(t)))
    elif o.is_way():
        if t.get('highway') not in HW: continue
        try: c=np.array([(n.lon,n.lat) for n in o.nodes])
        except osmium.InvalidLocationError: continue
        if len(c)<2 or not near(c[:,0].min(),c[:,1].min(),c[:,0].max(),c[:,1].max()): continue
        ways.append(dict(id=o.id,hw=t.get('highway'),sac=t.get('sac_scale'),name=t.get('name'),access=t.get('access'),foot=t.get('foot'),n=np.array([n.ref for n in o.nodes],dtype=np.int64),c=c))
    elif o.is_area() and t.get('natural')=='glacier':
        try: g=wkb.loads(F.create_multipolygon(o),hex=True)
        except Exception: continue
        if near(*g.bounds): gl+=[list(p.exterior.coords) for p in getattr(g,'geoms',[g])]
pickle.dump(dict(ways=ways,glac=gl,peaks=pk),open(sys.argv[2],'wb'),protocol=5);print(f,len(ways),len(gl),len(pk),flush=True)
