# Haltes, stations, buslijnen, plaatsnamen en doorgaande wegen uit een OSM-extract, binnen de Alpen-polygoon.
# python3 tools/tochtplanner/ov_extract.py <regio.osm.pbf> <uit.pkl>     (daarna haltes.py)
import os,pickle,sys,array
import osmium
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','pipeline'))
from alps_poly import PALPS
from shapely.geometry import Point
WEG={'motorway','trunk','primary','secondary','tertiary','unclassified','motorway_link','trunk_link','primary_link','secondary_link','tertiary_link'}
PL={'city':1,'town':1,'village':1,'hamlet':1,'suburb':1}
f=sys.argv[1];halte=[];plaats=[];lijn={};lid={}
for o in osmium.FileProcessor(f,osmium.osm.NODE|osmium.osm.RELATION).with_filter(osmium.filter.KeyFilter('highway','railway','place','public_transport','route')):
    t=o.tags
    if o.is_relation():
        if t.get('type')=='route' and t.get('route') in('bus','train','tram','light_rail','trolleybus','share_taxi'):
            m=[x.ref for x in o.members if x.type=='n'];lijn[o.id]=(t.get('ref') or t.get('name',''),m)
            for n in m:lid.setdefault(n,[]).append(o.id)
        continue
    bus=t.get('highway')=='bus_stop' or (t.get('public_transport')=='platform' and t.get('bus')=='yes')
    trein=t.get('railway') in('station','halt') and t.get('station') not in('subway','funicular') and t.get('usage')!='tourism' and not t.get('aerialway')
    if not(bus or trein or t.get('place') in PL):continue
    la,lo=o.location.lat,o.location.lon
    if not PALPS.contains(Point(lo,la)):continue
    if bus or trein:halte.append((o.id,t.get('name','') or '',la,lo,int(trein)))
    elif t.get('name'):plaats.append((t['name'],la,lo,t['place']))
# plek van alle punten die bij een lijn horen, en de wegen (met lengte tussen kruispunten en bochten)
lp={};need=set();ways=[]
for o in osmium.FileProcessor(f,osmium.osm.WAY).with_filter(osmium.filter.KeyFilter('highway')):
    if o.tags['highway'] in WEG and o.tags.get('access') not in('private','no'):
        r=array.array('q',(n.ref for n in o.nodes));ways.append(r);need.update(r)
need.update(lid);P={}
for o in osmium.FileProcessor(f,osmium.osm.NODE).with_filter(osmium.filter.IdFilter(need)):
    la,lo=o.location.lat,o.location.lon
    if 43.3<la<48.6 and 4.9<lo<16.7:P[o.id]=(la,lo)
lp={n:(P[n],v) for n,v in lid.items() if n in P}
ways=[[n for n in w if n in P] for w in ways];ways=[w for w in ways if len(w)>1]
pickle.dump(dict(halte=halte,plaats=plaats,lijn={k:v[0] for k,v in lijn.items()},lid=lp,weg=ways,P={n:P[n] for w in ways for n in w}),open(sys.argv[2],'wb'))
print(os.path.basename(f),len(halte),'haltes',len(plaats),'plaatsen',len(lijn),'lijnen',len(ways),'wegen',flush=True)
