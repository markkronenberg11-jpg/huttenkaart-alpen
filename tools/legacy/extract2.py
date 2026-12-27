import osmium, pickle, sys
from shapely import wkb
from osmium.geom import WKBFactory
F=WKBFactory()
BB=(6.7,45.75,16.3,48.1)
def lc(t):
    n=t.get('natural'); l=t.get('landuse')
    if l=='forest' or n=='wood': return 'forest'
    if n=='glacier': return 'glacier'
    if n in('bare_rock',): return 'rock'
    if n in('scree','shingle'): return 'scree'
    if n=='scrub' or n=='heath': return 'scrub'
    if n=='grassland' or l in('meadow','grass','village_green'): return 'meadow'
    if l in('residential','commercial','retail'): return 'urban'
    if l in('industrial','quarry'): return 'industrial'
    if l in('farmland','orchard','vineyard'): return 'farm'
    if n=='water' or l in('reservoir','basin') or t.get('water'): return 'water'
    if n=='wetland': return 'wetland'
    return None
HW={'motorway':'major','trunk':'major','primary':'major','motorway_link':'major','trunk_link':'major','primary_link':'major','secondary':'secondary','secondary_link':'secondary','tertiary':'tertiary','tertiary_link':'tertiary','unclassified':'minor','residential':'minor','living_street':'minor','service':'service','pedestrian':'minor','track':'track','path':'path','footway':'path','steps':'path','bridleway':'path','via_ferrata':'ferrata','cycleway':'path'}
SAC={'strolling':1,'hiking':1,'mountain_hiking':2,'demanding_mountain_hiking':3,'alpine_hiking':4,'demanding_alpine_hiking':5,'difficult_alpine_hiking':6}
class H(osmium.SimpleHandler):
    def __init__(s):
        super().__init__(); s.L={k:[] for k in('land','water','bld','road','rail','waterway','aerial','place','peak','bound')}
    def node(s,n):
        t=n.tags; lo,la=n.location.lon,n.location.lat
        if t.get('place') in('city','town','village','hamlet','isolated_dwelling','locality') and 'name' in t:
            s.L['place'].append(((lo,la),dict(name=t['name'],kind=t['place'],pop=int(t.get('population','0').split(';')[0]) if t.get('population','').split(';')[0].isdigit() else 0)))
        elif t.get('natural') in('peak','saddle','volcano') and 'name' in t:
            try: e=int(float(t.get('ele','0').replace(',','.').split()[0].rstrip('m')))
            except: e=0
            s.L['peak'].append(((lo,la),dict(name=t['name'],ele=e,kind=t['natural'])))
    def way(s,w):
        t=w.tags
        hw=t.get('highway'); rw=t.get('railway'); ww=t.get('waterway'); aw=t.get('aerialway')
        if not(hw in HW or rw in('rail','narrow_gauge','funicular') or ww in('river','stream','canal') or aw in('cable_car','gondola','chair_lift','mixed_lift','drag_lift','t-bar','platter')): return
        try: g=wkb.loads(F.create_linestring(w),hex=True)
        except Exception: return
        if hw in HW:
            p=dict(cls=HW[hw])
            if hw=='steps': p['steps']=1
            s_=SAC.get(t.get('sac_scale'))
            if s_: p['sac']=s_
            if t.get('bridge')=='yes': p['bridge']=1
            if t.get('tunnel')=='yes': p['tunnel']=1
            if 'name' in t and HW[hw] in('major','secondary','tertiary','minor','path','track'): p['name']=t['name']
            if 'ref' in t and HW[hw] in('major','secondary'): p['ref']=t['ref']
            s.L['road'].append((g,p))
        elif rw: s.L['rail'].append((g,dict(cls=rw)))
        elif ww: s.L['waterway'].append((g,dict(cls=ww,name=t.get('name',''))))
        elif aw: s.L['aerial'].append((g,dict(cls=aw,name=t.get('name',''))))
    def area(s,a):
        t=a.tags
        k=lc(t); b='building' in t and t.get('building')!='no'
        isb=t.get('boundary')=='administrative' and t.get('admin_level') in('2','4')
        if not(k or b or isb): return
        try: g=wkb.loads(F.create_multipolygon(a),hex=True)
        except Exception: return
        if not g.is_valid: g=g.buffer(0)
        if isb: s.L['bound'].append((g.boundary,dict(level=int(t['admin_level']))))
        if k=='water': s.L['water'].append((g,dict(name=t.get('name',''))))
        elif k: s.L['land'].append((g,dict(cls=k)))
        if b: s.L['bld'].append((g,{}))
h=H(); h.apply_file(sys.argv[1],locations=True,idx='flex_mem')
print({k:len(v) for k,v in h.L.items()})
pickle.dump(h.L,open(sys.argv[2],'wb'))
