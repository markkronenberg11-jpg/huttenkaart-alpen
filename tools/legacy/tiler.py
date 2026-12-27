import pickle, math, numpy as np, os, sys, shapely
from shapely import box, STRtree
from shapely.geometry import Point
import mapbox_vector_tile as mvt
from multiprocessing import Pool
GRP=sys.argv[2]
L={'contour':pickle.load(open('/tmp/w/data/contours_alps.pkl','rb'))} if GRP=='E' else pickle.load(open(f'/tmp/w/data/lay_{GRP}.pkl','rb'))
from shapely.geometry import Polygon as _P
from shapely.ops import unary_union as _U
_b=pickle.load(open('/tmp/w/data/ext_alps.pkl','rb'))['bounds']
MASK=_U([_P(r).buffer(0) for rings in _b.values() for r in rings]).buffer(0.06).simplify(0.01)
pickle.dump(MASK,open('/tmp/w/data/mask.pkl','wb'))
from shapely.prepared import prep as _prep
PM=_prep(MASK)
W,S,E,N=MASK.bounds
ZMIN,ZMAX=int(sys.argv[1]),13
def mz(layer,p,g):
    if layer=='land':
        return 8 if p['cls'] in('forest','glacier','rock','scree') else 10
    if layer=='water': return 8
    if layer=='bld': return 13
    if layer=='road':
        return {'major':8,'secondary':9,'tertiary':10,'minor':12,'service':13,'track':12,'path':12,'ferrata':12}[p['cls']]-(1 if p['cls'] in('path','track') and p.get('sac') else 0)
    if layer=='rail': return 9
    if layer=='waterway': return {'river':9,'canal':11,'stream':12}[p['cls']]
    if layer=='aerial': return 12
    if layer=='place': return {'city':8,'town':8,'village':10,'hamlet':12,'isolated_dwelling':13,'locality':13}[p['kind']]
    if layer=='peak': return 9 if p['ele']>=3300 else 10 if p['ele']>=2800 else 11 if p['ele']>=2000 else 12
    if layer=='contour': return {3:10,2:11,1:13}[p['k']]
    if layer=='bound': return 8
def merc(g):
    def f(c):
        x=(c[:,0]+180)/360; la=np.radians(np.clip(c[:,1],-85,85))
        y=(1-np.log(np.tan(la)+1/np.cos(la))/np.pi)/2
        return np.c_[x,y]
    return shapely.transform(g,f)
FEAT={}
for layer,items in L.items():
    out=[]
    for g,p in items:
        if isinstance(g,tuple): g=Point(g)
        b=g.bounds
        if b[2]<W or b[0]>E or b[3]<S or b[1]>N: continue
        if not PM.intersects(box(*b)): continue
        out.append((mz(layer,p,g),merc(g),p))
    FEAT[layer]=out
    L[layer]=None
    print(layer,len(out),flush=True)
def tx(lon,z): return int((lon+180)/360*2**z)
def ty(lat,z): r=math.radians(lat); return int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*2**z)
G=None
def prep(z):
    global G
    tol=1/2**z/4096*1.5; minA=(1/2**z/4096*6)**2
    G={}
    for layer,items in FEAT.items():
        gs=[];ps=[]
        for m,g,p in items:
            if m>z: continue
            if g.geom_type in('Polygon','MultiPolygon') and g.area<minA: continue
            if z<ZMAX and g.geom_type!='Point': g=g.simplify(tol,preserve_topology=g.geom_type in('Polygon','MultiPolygon'))
            if g.is_empty: continue
            gs.append(g);ps.append(p)
        if gs: G[layer]=(gs,ps,STRtree(gs))
def work(args):
    z,x,y=args; s=1/2**z; buf=s*64/4096
    bx=box(x*s-buf,y*s-buf,(x+1)*s+buf,(y+1)*s+buf)
    layers=[]
    for layer,(gs,ps,tr) in G.items():
        feats=[]
        for i in tr.query(bx):
            g=gs[i]
            if g.geom_type!='Point':
                g=shapely.clip_by_rect(g,*bx.bounds)
                if g.is_empty: continue
            elif not bx.contains(g): continue
            g=shapely.affinity.affine_transform(g,[4096/s,0,0,4096/s,-x*4096,-y*4096])
            feats.append(dict(geometry=g,properties=ps[i]))
        if feats: layers.append(dict(name=layer,features=feats))
    if not layers: return (z,x,y,None)
    return (z,x,y,mvt.encode(layers,default_options=dict(y_coord_down=True,extents=4096)))
import shapely.affinity
if __name__=='__main__':
    os.makedirs(f'/tmp/w/vt2/{GRP}',exist_ok=True)
    tot=0
    for z in range(ZMIN,ZMAX+1):
        prep(z)
        def tb(x,y):
            n=2**z; lo0=x/n*360-180; lo1=(x+1)/n*360-180
            la0=math.degrees(math.atan(math.sinh(math.pi*(1-2*(y+1)/n)))); la1=math.degrees(math.atan(math.sinh(math.pi*(1-2*y/n))))
            return box(lo0,la0,lo1,la1)
        jobs=[(z,x,y) for x in range(tx(W,z),tx(E,z)+1) for y in range(ty(N,z),ty(S,z)+1) if PM.intersects(tb(x,y))]
        import gc; gc.collect(); gc.freeze()
        with Pool(3) as pool:
            for z_,x,y,data in pool.imap_unordered(work,jobs,chunksize=8):
                if data:
                    os.makedirs(f'/tmp/w/vt2/{GRP}/{z_}/{x}',exist_ok=True); open(f'/tmp/w/vt2/{GRP}/{z_}/{x}/{y}.pbf','wb').write(data); tot+=len(data)
        print('z',z,len(jobs),tot//1048576,'MB',flush=True)
