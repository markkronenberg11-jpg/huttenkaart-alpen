import osmium, sys, json, collections
from shapely import wkb
from shapely.geometry import mapping
from osmium.geom import WKBFactory
F=WKBFactory(); src_=sys.argv[1]
rel={}
class R(osmium.SimpleHandler):
    def relation(s,r):
        if r.tags.get('natural')=='glacier': rel[r.id]=(r.timestamp.year,[m.ref for m in r.members if m.type=='w'])
R().apply_file(src_)
mem={w for v in rel.values() for w in v[1]}
wn={}
class W(osmium.SimpleHandler):
    def way(s,w):
        if w.tags.get('natural')=='glacier' or w.id in mem: wn[w.id]=(w.timestamp.year,[n.ref for n in w.nodes])
W().apply_file(src_)
need={n for v in wn.values() for n in v[1]}
nts={}
class N(osmium.SimpleHandler):
    def node(s,n):
        if n.id in need: nts[n.id]=n.timestamp.year
N().apply_file(src_)
def wy(i):
    y,ns=wn.get(i,(0,[])); return max([y]+[nts.get(n,0) for n in ns])
out=[]
class A(osmium.SimpleHandler):
    def area(s,a):
        t=a.tags
        if t.get('natural')!='glacier': return
        oid=a.orig_id()
        yr=wy(oid) if a.from_way() else max([rel.get(oid,(0,[]))[0]]+[wy(x) for x in rel.get(oid,(0,[]))[1]])
        try: g=wkb.loads(F.create_multipolygon(a),hex=True).simplify(0.0003)
        except Exception: return
        if g.is_empty: return
        out.append({'type':'Feature','properties':{'yr':yr,'n':t.get('name',''),'sd':(t.get('source:date') or t.get('check_date') or '')[:10]},'geometry':mapping(g)})
A().apply_file(src_,locations=True,idx='flex_mem')
def rnd(c):
    if isinstance(c,(list,tuple)):
        if c and isinstance(c[0],(int,float)): return [round(c[0],5),round(c[1],5)]
        return [rnd(x) for x in c]
    return c
for f in out: f['geometry']['coordinates']=rnd(f['geometry']['coordinates'])
print(len(out),collections.Counter(f['properties']['yr'] for f in out).most_common(8))
json.dump({'type':'FeatureCollection','features':out},open(sys.argv[2],'w'),separators=(',',':'),ensure_ascii=False)
