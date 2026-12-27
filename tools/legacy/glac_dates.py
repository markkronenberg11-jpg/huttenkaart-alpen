import osmium, sys, json, collections
from shapely import wkb
from osmium.geom import WKBFactory
F=WKBFactory()
# pass 1: node timestamps for all nodes (only those in glacier ways later) -> collect glacier way node ids first
class W(osmium.SimpleHandler):
    def __init__(s): super().__init__(); s.wn={}; s.rel={}
    def way(s,w):
        if w.tags.get('natural')=='glacier' or True: s.wn[w.id]=(w.timestamp.year,[n.ref for n in w.nodes])
    def relation(s,r):
        if r.tags.get('natural')=='glacier':
            s.rel[r.id]=(r.timestamp.year,[m.ref for m in r.members if m.type=='w'])
w=W(); w.apply_file(sys.argv[1])
need=set()
gw=set()
class G(osmium.SimpleHandler):
    def __init__(s): super().__init__(); s.ids=set()
    def way(s,x):
        if x.tags.get('natural')=='glacier': s.ids.add(x.id)
g=G(); g.apply_file(sys.argv[1])
for wid in g.ids: gw.add(wid)
for r in w.rel.values(): gw.update(r[1])
for wid in gw:
    if wid in w.wn: need.update(w.wn[wid][1])
nts={}
class N(osmium.SimpleHandler):
    def node(s,n):
        if n.id in need: nts[n.id]=n.timestamp.year
N().apply_file(sys.argv[1])
def wyear(wid):
    y,ns=w.wn.get(wid,(0,[])); return max([y]+[nts.get(n,0) for n in ns])
out=[]
class A(osmium.SimpleHandler):
    def area(s,a):
        if a.tags.get('natural')!='glacier': return
        oid=a.orig_id()
        if a.from_way(): yr=wyear(oid); src=f'way/{oid}'
        else:
            ry,ws=w.rel.get(oid,(0,[])); yr=max([ry]+[wyear(x) for x in ws]); src=f'relation/{oid}'
        try: geom=wkb.loads(F.create_multipolygon(a),hex=True)
        except Exception: return
        b=geom.bounds
        if b[2]<10.05 or b[0]>13.0 or b[3]<46.6 or b[1]>47.8: return
        t=a.tags
        out.append(dict(g=geom.simplify(0.0003),yr=yr,n=t.get('name',''),src=src,sd=t.get('source:date') or t.get('check_date') or '',s=t.get('source','')))
A().apply_file(sys.argv[1],locations=True,idx='flex_mem')
print(len(out),collections.Counter(o['yr'] for o in out).most_common())
from shapely.geometry import mapping
fc={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'yr':o['yr'],'n':o['n'],'src':o['src'],'sd':o['sd'][:10],'s':o['s'][:60]},'geometry':mapping(o['g'])} for o in out if not o['g'].is_empty]}
def rnd(c):
    if isinstance(c,(list,tuple)):
        if c and isinstance(c[0],(int,float)): return [round(c[0],5),round(c[1],5)]
        return [rnd(x) for x in c]
    return c
for f in fc['features']: f['geometry']['coordinates']=rnd(f['geometry']['coordinates'])
json.dump(fc,open('/home/user/hk2/glaciers.json','w'),separators=(',',':'),ensure_ascii=False)
