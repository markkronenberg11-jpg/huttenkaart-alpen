# Per-file extract for the whole-Alps build: huts, routable ways (route.py format), glaciers (with year), aerialways
import osmium, sys, pickle, numpy as np
sys.path.insert(0,'/tmp/w/scripts')
from alps_poly import PALPS
from shapely.geometry import box, Point
from osmium.geom import WKBFactory
from shapely import wkb
F=WKBFactory()
HW={'path','footway','steps','via_ferrata','bridleway','track','service','unclassified','residential','tertiary','living_street','pedestrian','secondary'}
AER={'cable_car','gondola','chair_lift','mixed_lift','drag_lift','t-bar','platter','j-bar','rope_tow','zip_line','goods'}
HUT=('alpine_hut','wilderness_hut')
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__(); s.huts=[]; s.ways=[]; s.aer=[]; s.glac=[]
    def node(s,n):
        t=n.tags
        if t.get('tourism') in HUT and PALPS.contains(Point(n.location.lon,n.location.lat)):
            s.huts.append(dict(i='n%d'%n.id,la=n.location.lat,lo=n.location.lon,t=dict(t)))
    def way(s,w):
        t=w.tags; hw=t.get('highway'); tu=t.get('tourism'); aw=t.get('aerialway')
        if hw not in HW and tu not in HUT and aw not in AER: return
        try: c=np.array([(nd.lon,nd.lat) for nd in w.nodes],dtype=np.float64)
        except osmium.InvalidLocationError: return
        if len(c)<1: return
        if not PALPS.intersects(box(c[:,0].min(),c[:,1].min(),c[:,0].max(),c[:,1].max())): return
        if tu in HUT:
            s.huts.append(dict(i='w%d'%w.id,la=float(c[:,1].mean()),lo=float(c[:,0].mean()),t=dict(t))); return
        if len(c)<2: return
        if aw in AER:
            s.aer.append(dict(id=w.id,cls=aw,name=t.get('name'),c=c.astype(np.float32))); return
        s.ways.append(dict(id=w.id,hw=hw,sac=t.get('sac_scale'),name=t.get('name'),trail=t.get('trail_visibility'),access=t.get('access'),foot=t.get('foot'),
            n=np.array([nd.ref for nd in w.nodes],dtype=np.int64),c=c))
    def area(s,a):
        if a.tags.get('natural')!='glacier': return
        try: g=wkb.loads(F.create_multipolygon(a),hex=True)
        except Exception: return
        if not PALPS.intersects(box(*g.bounds)): return
        s.glac.append(dict(id=('w' if a.from_way() else 'r')+str(a.orig_id()),name=a.tags.get('name'),y=a.timestamp.year,g=g))
h=H(); h.apply_file(sys.argv[1],locations=True,idx='flex_mem')
print(sys.argv[1],'huts',len(h.huts),'ways',len(h.ways),'aer',len(h.aer),'glac',len(h.glac),flush=True)
pickle.dump(dict(huts=h.huts,ways=h.ways,aer=h.aer,glac=h.glac),open(sys.argv[2],'wb'),protocol=5)
