# Split per-file extracts into overlapping routing tiles: tiles/<tx>_<ty>/<file>.pkl
import pickle, sys, os, numpy as np, glob
sys.path.insert(0,'/tmp/w/scripts')
from alps_poly import PALPS
from shapely.geometry import box
X0,Y0,DX,DY,MX,MY=5.2,43.6,1.0,0.75,0.4,0.3
cells={}
for i in range(12):
    for j in range(7):
        w,s=X0+i*DX,Y0+j*DY
        if PALPS.intersects(box(w,s,w+DX,s+DY)): cells[(i,j)]=(w,s,w+DX,s+DY)
print('cells',len(cells))
def cellsfor(x0,y0,x1,y1):
    i0=int((x0-MX-X0)//DX); i1=int((x1+MX-X0)//DX); j0=int((y0-MY-Y0)//DY); j1=int((y1+MY-Y0)//DY)
    for i in range(i0,i1+1):
        for j in range(j0,j1+1):
            if (i,j) in cells:
                w,s,e,n=cells[(i,j)]
                if x1>=w-MX and x0<=e+MX and y1>=s-MY and y0<=n+MY: yield (i,j)
for f in sorted(glob.glob('/tmp/w/data/ax_*.pkl')):
    name=os.path.basename(f)[3:-4]
    if name=='tirol' and False: pass
    d=pickle.load(open(f,'rb'))
    out={c:dict(huts=[],ways=[],glac=[]) for c in cells}
    for h in d['huts']:
        for c in cellsfor(h['lo'],h['la'],h['lo'],h['la']): out[c]['huts'].append(h)
    for w in d['ways']:
        c_=w['c']
        for c in cellsfor(c_[:,0].min(),c_[:,1].min(),c_[:,0].max(),c_[:,1].max()): out[c]['ways'].append(w)
    for g in d['glac']:
        geoms=getattr(g['g'],'geoms',[g['g']])
        for p in geoms:
            b=p.bounds; co=list(p.exterior.coords)
            for c in cellsfor(*b): out[c]['glac'].append(co)
    for c,v in out.items():
        if v['ways'] or v['huts']:
            os.makedirs(f'/tmp/w/tiles/{c[0]}_{c[1]}',exist_ok=True)
            pickle.dump(v,open(f'/tmp/w/tiles/{c[0]}_{c[1]}/{name}.pkl','wb'),protocol=5)
    print(name,flush=True); del d,out
pickle.dump(cells,open('/tmp/w/tiles/cells.pkl','wb'))
