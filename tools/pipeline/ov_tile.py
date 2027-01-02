# Build overlay vector tiles z10-14 per z8 bucket
import pickle, glob, os, sys, math, numpy as np, shapely, shapely.affinity
from shapely import box, STRtree
from shapely.geometry import LineString
import mapbox_vector_tile as mvt
from multiprocessing import Pool
OUT='/tmp/w/ovt'
MZ={'path':lambda p:11 if p['s']>=2 or p['c']=='ferrata' else 12,'aerial':lambda p:11,'glacier':lambda p:10}
def merc(c):
    c=np.asarray(c,dtype=np.float64); x=(c[:,0]+180)/360; la=np.radians(c[:,1])
    return np.c_[x,(1-np.log(np.tan(la)+1/np.cos(la))/np.pi)/2]
def mg(g): return shapely.transform(g,merc)
def bucket(key):
    bx,by=map(int,key.split('_'))
    L={'path':{},'aerial':{},'glacier':{}}
    for f in glob.glob(f'/tmp/w/ov/{key}__*.pkl'):
        d=pickle.load(open(f,'rb'))
        for lay,items in d.items():
            for i,g,p in items: L[lay][i]=(g,p)
    F={}
    for lay,dd in L.items():
        F[lay]=[(MZ[lay](p),(LineString(merc(g)) if lay!='glacier' else mg(g)),p) for g,p in dd.values()]
    n=0
    for z in range(10,14):
        f=2**(z-8); tol=1/2**z/4096*1.5
        G={}
        for lay,items in F.items():
            gs=[];ps=[]
            for m,g,p in items:
                if m>z: continue
                if z<13: g=g.simplify(tol,preserve_topology=lay=='glacier')
                if g.is_empty: continue
                gs.append(g);ps.append(p)
            if gs: G[lay]=(gs,ps,STRtree(gs))
        if not G: continue
        for x in range(bx*f,(bx+1)*f):
            for y in range(by*f,(by+1)*f):
                s=1/2**z; buf=s*64/4096; b=box(x*s-buf,y*s-buf,(x+1)*s+buf,(y+1)*s+buf)
                layers=[]
                for lay,(gs,ps,tr) in G.items():
                    feats=[]
                    for i in tr.query(b):
                        g=shapely.clip_by_rect(gs[i],*b.bounds)
                        if g.is_empty: continue
                        g=shapely.affinity.affine_transform(g,[4096/s,0,0,4096/s,-x*4096,-y*4096])
                        feats.append(dict(geometry=g,properties=ps[i]))
                    if feats: layers.append(dict(name=lay,features=feats))
                if layers:
                    os.makedirs(f'{OUT}/{z}/{x}',exist_ok=True)
                    open(f'{OUT}/{z}/{x}/{y}.pbf','wb').write(mvt.encode(layers,default_options=dict(y_coord_down=True,extents=4096))); n+=1
    return key,n
if __name__=='__main__':
    keys=sorted({os.path.basename(f).split('__')[0] for f in glob.glob('/tmp/w/ov/*.pkl')})
    if len(sys.argv)>1: keys=[k for k in keys if k in sys.argv[1:]] # alleen deze z8-vakken
    print(len(keys),'buckets',flush=True)
    with Pool(3,maxtasksperchild=4) as pool:
        for k,n in pool.imap_unordered(bucket,keys): print(k,n,flush=True)
