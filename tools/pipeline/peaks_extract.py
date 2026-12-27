import osmium, sys, pickle, re
sys.path.insert(0,'/tmp/w/scripts')
from alps_poly import PALPS
from shapely.geometry import Point
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__(); s.p=[]
    def node(s,n):
        t=n.tags
        if t.get('natural') not in('peak','volcano') or 'name' not in t: return
        m=re.match(r'\s*(\d{3,4})',t.get('ele',''))
        if not m: return
        e=int(m.group(1))
        if e<1200 or e>4810: return
        if not PALPS.contains(Point(n.location.lon,n.location.lat)): return
        s.p.append(dict(i='p%d'%n.id,n=t['name'],e=e,la=n.location.lat,lo=n.location.lon,wd=t.get('wikidata'),wp=t.get('wikipedia')))
out={}
for f in sys.argv[1:]:
    h=H(); h.apply_file(f)
    for p in h.p: out[p['i']]=p
    print(f,len(h.p),flush=True)
pickle.dump(list(out.values()),open('/tmp/w/data/peaks.pkl','wb'))
print('total',len(out))
