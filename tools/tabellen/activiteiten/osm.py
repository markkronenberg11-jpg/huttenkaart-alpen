"""Klimgebieden, meren, watervallen, rodelbanen, grotten en klettersteigen uit een OSM-extract: osm.py <regio.osm.pbf> /tmp/w/act/<regio>.json"""
import osmium,sys,json
src,out=sys.argv[1:]
W={'water','reservoir'}
uit=[]
def soort(t):
    n=t.get('name')
    if t.get('sport') and 'climbing' in t['sport'].split(';') and t.get('building') is None and t.get('indoor')!='yes' and t.get('leisure')!='sports_centre' : return 'klimgebied'
    if t.get('climbing') in('crag','area','boulder','sector'): return 'klimgebied'
    if t.get('piste:type')=='sled' or 'sled' in (t.get('piste:type') or '').split(';'): return 'rodelbaan'
    if t.get('natural')=='water' and n and t.get('water') not in('river','canal','stream','wastewater','basin','pond','reservoir_covered'): return 'meer'
    if t.get('tourism')=='attraction' and t.get('natural')=='cave_entrance' or t.get('natural')=='cave_entrance' and t.get('fee')=='yes': return 'grot'
    if t.get('waterway')=='waterfall' and n: return 'waterval'
    if t.get('highway')=='via_ferrata' or t.get('climbing')=='via_ferrata' or 'via_ferrata_scale' in t: return 'klettersteig'
F=osmium.filter.KeyFilter('sport','climbing','piste:type','natural','waterway','highway','via_ferrata_scale')
rels=[]
fp=osmium.FileProcessor(src).with_locations().with_filter(F)
for o in fp:
    t=dict(o.tags);s=soort(t)
    if not s: continue
    if o.is_node(): g=[(o.location.lon,o.location.lat)]
    elif o.is_way():
        g=[(n.lon,n.lat) for n in o.nodes if n.location.valid()]
        if not g: continue
    else:
        rels.append((s,t,[m.ref for m in o.members if m.type=='w']));continue
    uit.append((o.type_str()+str(o.id),s,t.get('name',''),t.get('via_ferrata_scale',''),g))
# relaties: geometrie van de leden
need={i for _,_,l in rels for i in l}
geo={}
if need:
    for o in osmium.FileProcessor(src,osmium.osm.NODE|osmium.osm.WAY).with_locations().with_filter(osmium.filter.IdFilter(need).enable_for(osmium.osm.WAY)).with_filter(osmium.filter.EntityFilter(osmium.osm.WAY)):
        if o.id in need: geo[o.id]=[(n.lon,n.lat) for n in o.nodes if n.location.valid()]
for k,(s,t,l) in enumerate(rels):
    g=[p for i in l for p in geo.get(i,[])]
    if g: uit.append((f'r{k}',s,t.get('name',''),t.get('via_ferrata_scale',''),g))
json.dump(uit,open(out,'w'))
from collections import Counter
print(src[-25:],Counter(u[1] for u in uit),len(rels),flush=True)
