import osmium, json, sys, pickle
from osmium.geom import WKBFactory
src=sys.argv[1]; out=sys.argv[2]
REG={'AT-7':'Tirol','AT-5':'Salzburg','AT-2':'Kärnten','AT-6':'Steiermark','CH-VS':'Wallis','CH-TI':'Tessin','CH-GR':'Graubünden'}
HW={'path','footway','track','steps','via_ferrata','bridleway','service','unclassified','residential','tertiary','living_street','pedestrian','secondary'}
class H(osmium.SimpleHandler):
    def __init__(s):
        super().__init__(); s.bounds={}; s.huts=[]; s.ways=[]; s.glac=[]; s.water=[]; s.rivers=[]; s.places=[]; s.peaks=[]; s.roads=[]; s.bound=None
    def node(s,n):
        t=n.tags
        if t.get('tourism') in('alpine_hut',):
            s.huts.append(dict(i='n%d'%n.id,la=n.location.lat,lo=n.location.lon,t=dict(t)))
        elif t.get('place') in('city','town','village') and 'name' in t:
            s.places.append(dict(n=t['name'],p=t['place'],la=n.location.lat,lo=n.location.lon,pop=t.get('population')))
        elif t.get('natural')=='peak' and 'name' in t and 'ele' in t:
            s.peaks.append(dict(n=t['name'],e=t['ele'],la=n.location.lat,lo=n.location.lon))
    def way(s,w):
        t=w.tags
        try: coords=[(nd.lon,nd.lat) for nd in w.nodes]; ids=[nd.ref for nd in w.nodes]
        except osmium.InvalidLocationError: return
        hw=t.get('highway')
        if t.get('tourism')=='alpine_hut':
            la=sum(c[1] for c in coords)/len(coords); lo=sum(c[0] for c in coords)/len(coords)
            s.huts.append(dict(i='w%d'%w.id,la=la,lo=lo,t=dict(t)))
        if hw in HW:
            s.ways.append(dict(id=w.id,hw=hw,sac=t.get('sac_scale'),name=t.get('name'),trail=t.get('trail_visibility'),access=t.get('access'),foot=t.get('foot'),n=ids,c=coords))
        if hw in('motorway','trunk','primary','secondary'):
            s.roads.append(dict(c=coords,k=hw))
        if t.get('natural')=='glacier':
            s.glac.append(coords)
        if t.get('natural')=='water' and t.get('water') in (None,'lake','reservoir'):
            s.water.append(coords)
        if t.get('waterway')=='river':
            s.rivers.append(coords)
    def area(s,a):
        t=a.tags
        if t.get('natural')=='glacier' and a.from_way()==False:
            for o in a.outer_rings():
                s.glac.append([(n.lon,n.lat) for n in o])
        if t.get('admin_level')=='4' and t.get('ISO3166-2') in REG:
            s.bounds[REG[t['ISO3166-2']]]=[[(n.lon,n.lat) for n in o] for o in a.outer_rings()]
        if t.get('natural')=='water' and a.from_way()==False and t.get('water') in (None,'lake','reservoir'):
            for o in a.outer_rings(): s.water.append([(n.lon,n.lat) for n in o])
h=H(); h.apply_file(src,locations=True,idx='flex_mem')
print(len(h.huts),len(h.ways),len(h.glac),len(h.water),len(h.rivers),len(h.places),len(h.peaks),len(h.roads),list(h.bounds))
pickle.dump(h.__dict__ if False else dict(huts=h.huts,ways=h.ways,glac=h.glac,water=h.water,rivers=h.rivers,places=h.places,peaks=h.peaks,roads=h.roads,bounds=h.bounds),open(out,'wb'))
