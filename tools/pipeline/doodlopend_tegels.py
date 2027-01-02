"""Stap 3: haal die stukken uit de vectortegels.  python3 -I doodlopend_tegels.py <weg.pkl> <map van de site>
Herschrijft alleen tegels waar zo'n pad in zit; de andere lagen en paden daarin blijven gelijk."""
import collections,math,os,pickle,sys
from multiprocessing import Pool
import numpy as np,mapbox_vector_tile as mvt,shapely
from shapely.geometry import LineString,MultiLineString,mapping,shape,box
SAC={'strolling':1,'hiking':1,'mountain_hiking':2,'demanding_mountain_hiking':3,'alpine_hiking':4,'demanding_alpine_hiking':5,'difficult_alpine_hiking':6}
S=sys.argv[2];U=pickle.load(open(sys.argv[1],'rb'))
def merc(c):
    la=np.radians(c[:,1]);return np.c_[(c[:,0]+180)/360,(1-np.log(np.tan(la)+1/np.cos(la))/np.pi)/2]
V={i:(('steps' if h=='steps' else 'path'),SAC.get(s,0),n,merc(c),k) for i,(h,s,n,c,k) in U.items()}
def knip(c,z,x,y):
    g=LineString(c)
    if z<13: g=g.simplify(1/2**z/4096*1.5,preserve_topology=False)
    s=1/2**z;b=s*64/4096
    g=shapely.clip_by_rect(g,x*s-b,y*s-b,(x+1)*s+b,(y+1)*s+b)
    return None if g.is_empty else shapely.affinity.affine_transform(g,[4096/s,0,0,4096/s,-x*4096,-y*4096])
import shapely.affinity
def tegel(a):
    (z,x,y),ids=a;p=f'{S}/o/{z}/{x}/{y}.pbf'
    if not os.path.exists(p): return 0,0,0,0
    oud=open(p,'rb').read();d=mvt.decode(oud,default_options={'y_coord_down':True})
    F=[[shape(f['geometry']),f['properties']] for f in d.get('path',{}).get('features',[])];n=mis=0
    for i in ids:
        c,s,naam,m,k=V[i];g=knip(m,z,x,y)
        if g is None or g.length<3: continue
        best=None
        for j,(q,pr) in enumerate(F):
            if pr['c']!=c or pr['s']!=s or pr.get('n')!=naam: continue
            if abs(q.length-g.length)>.03*g.length+8: continue
            if q.hausdorff_distance(g)<4: best=j;break
        if best is None: mis+=1;continue
        r=knip(m[k[0]:k[1]+1],z,x,y) if k else None
        if r is None: F.pop(best)
        else: F[best][0]=r
        n+=1
    if not n: return 0,mis,0,0
    L=[]
    for lay in d:
        fs=[dict(geometry=g,properties=pr) for g,pr in F] if lay=='path' else [dict(geometry=shape(f['geometry']),properties=f['properties']) for f in d[lay]['features']]
        if fs: L.append(dict(name=lay,features=fs))
    nieuw=mvt.encode(L,default_options=dict(y_coord_down=True,extents=4096)) if L else b''
    e=mvt.decode(nieuw,default_options={'y_coord_down':True})
    for lay in d:                                       # controle: verder niets kwijt
        if lay!='path': assert len(e[lay]['features'])==len(d[lay]['features']),(p,lay)
    assert len(e.get('path',{}).get('features',[]))==len(F),p
    open(p,'wb').write(nieuw);return n,mis,len(nieuw),len(oud)
if __name__=='__main__':
    T=collections.defaultdict(list)
    for i,v in V.items():
        m=v[3]
        for z in(11,12,13):
            if z==11 and v[1]<2: continue
            f=2**z;b=.02;lo=np.floor(m.min(0)*f-b).astype(int);hi=np.floor(m.max(0)*f+b).astype(int)
            for x in range(lo[0],hi[0]+1):
                for y in range(lo[1],hi[1]+1): T[z,x,y].append(i)
    with Pool(4) as P: R=np.array(P.map(tegel,T.items(),chunksize=20))
    print('tegels bekeken',len(T),'herschreven',int((R[:,0]>0).sum()),'stukken weg',R[:,0].sum(),'niet gevonden',R[:,1].sum(),'MB nieuw',round(R[:,2].sum()/1e6,1),'MB oud',round(R[:,3].sum()/1e6,1))
