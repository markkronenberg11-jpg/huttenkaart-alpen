# Bucket overlay features (paths with SAC, aerialways, glaciers) by z8 tile
import pickle, glob, os, sys, math, numpy as np, collections
SAC={'strolling':1,'hiking':1,'mountain_hiking':2,'demanding_mountain_hiking':3,'alpine_hiking':4,'demanding_alpine_hiking':5,'difficult_alpine_hiking':6}
PC={'path':'path','footway':'path','bridleway':'path','steps':'steps','via_ferrata':'ferrata','track':'track'}
def tx(lon): return int((lon+180)/360*256)
def ty(lat): r=math.radians(lat); return int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*256)
B=0.02
def keys(x0,y0,x1,y1):
    for x in range(tx(x0-B),tx(x1+B)+1):
        for y in range(ty(y1+B),ty(y0-B)+1): yield (x,y)
os.makedirs('/tmp/w/ov',exist_ok=True)
for f in sorted(glob.glob('/tmp/w/data/ax_*.pkl')):
    name=os.path.basename(f)[3:-4]
    d=pickle.load(open(f,'rb'))
    if not isinstance(d['ways'],list): print('skip old',name); continue
    out=collections.defaultdict(lambda: dict(path=[],aerial=[],glacier=[]))
    for w in d['ways']:
        c=PC.get(w['hw'])
        if not c: continue
        p={'c':c,'s':SAC.get(w['sac'],0)}
        if w['name']: p['n']=w['name']
        co=w['c'].astype(np.float32)
        for k in keys(co[:,0].min(),co[:,1].min(),co[:,0].max(),co[:,1].max()): out[k]['path'].append((w['id'],co,p))
    for a in d['aer']:
        p={'c':a['cls']}
        if a['name']: p['n']=a['name']
        co=a['c']
        for k in keys(co[:,0].min(),co[:,1].min(),co[:,0].max(),co[:,1].max()): out[k]['aerial'].append((a['id'],co,p))
    for g in d['glac']:
        p={'y':g['y']}
        if g['name']: p['n']=g['name']
        geom=g['g'].simplify(0.00005,preserve_topology=True)
        for k in keys(*geom.bounds): out[k]['glacier'].append((g['id'],geom,p))
    for k,v in out.items(): pickle.dump(v,open(f'/tmp/w/ov/{k[0]}_{k[1]}__{name}.pkl','wb'),protocol=5)
    print(name,len(out),flush=True); del d,out
