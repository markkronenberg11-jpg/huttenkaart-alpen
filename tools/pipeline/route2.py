import pickle, numpy as np, math, json, sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, LineString, Point
from shapely.strtree import STRtree
from shapely.ops import unary_union
import sys
d=pickle.load(open(sys.argv[1],'rb'))
SAC={'strolling':1,'hiking':1,'mountain_hiking':2,'demanding_mountain_hiking':3,'alpine_hiking':4,'demanding_alpine_hiking':5,'difficult_alpine_hiking':6}
# node index
nid={}; coords=[]
def idx(n,c):
    i=nid.get(n)
    if i is None: i=nid[n]=len(coords); coords.append(c)
    return i
U=[];V=[];L=[];C=[];WI=[]
ways=d['ways']
for wi,w in enumerate(ways):
    if w['access'] in('private','no') and w['foot'] not in('yes','designated','permissive'): continue
    if w['foot']=='no': continue
    hw=w['hw']; s=SAC.get(w['sac'])
    f={'path':1.0,'footway':1.0,'steps':1.1,'via_ferrata':1.6,'bridleway':1.0,'track':1.05,'service':1.3,'unclassified':1.4,'residential':1.5,'living_street':1.3,'pedestrian':1.2,'tertiary':2.5,'secondary':4}[hw]
    if s: f*= {1:1,2:1,3:1.05,4:1.15,5:1.3,6:1.6}[s]
    for k in range(len(w['n'])-1):
        a=idx(w['n'][k],w['c'][k]); b=idx(w['n'][k+1],w['c'][k+1])
        (x1,y1),(x2,y2)=w['c'][k],w['c'][k+1]
        dx=(x2-x1)*math.cos(math.radians((y1+y2)/2))*111320; dy=(y2-y1)*110540
        l=math.hypot(dx,dy)
        U.append(a);V.append(b);L.append(l);C.append(l*f);WI.append(wi)
P=np.array(coords); N=len(P); print('nodes',N,'edges',len(U))
del coords, nid
for w in ways: w.pop('n',None); w.pop('c',None)
for k in ('water','rivers','roads','places','peaks','glac_'):
    d.pop(k,None)
import gc; gc.collect()
U=np.array(U);V=np.array(V);L=np.array(L);C=np.array(C);WI=np.array(WI)
# DEM
import os
A=np.load('/tmp/w/dem/demA11.npy',mmap_mode='r'); z,x0,y0=map(int,open('/tmp/w/dem/demA11.txt').read().split())
CW,CS,CE,CN=map(float,os.environ['CORE'].split(','))
def ele(lon,lat):
    lon=np.asarray(lon); lat=np.asarray(lat)
    px=((lon+180)/360*2**z-x0)*256
    r=np.radians(lat); py=((1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*2**z-y0)*256
    i=np.clip(px.astype(int),0,A.shape[1]-2); j=np.clip(py.astype(int),0,A.shape[0]-2)
    fx=px-i; fy=py-j
    return np.clip(A[j,i],0,4900)*(1-fx)*(1-fy)+np.clip(A[j,i+1],0,4900)*fx*(1-fy)+np.clip(A[j+1,i],0,4900)*(1-fx)*fy+np.clip(A[j+1,i+1],0,4900)*fx*fy
# huts
huts=[h for h in d['huts'] if 'name' in h['t']]
lat0=47.2; sx=math.cos(math.radians(lat0))*111320; sy=110540
XY=np.c_[P[:,0]*sx,P[:,1]*sy]; tree=cKDTree(XY)
H=len(huts); hxy=np.array([[h['lo']*sx,h['la']*sy] for h in huts])
extraU=[];extraV=[];extraL=[]
hnode=np.arange(N,N+H)
for k,(x,y) in enumerate(hxy):
    dd,ii=tree.query([x,y],k=4,distance_upper_bound=300)
    for dist,i in zip(dd,ii):
        if np.isfinite(dist): extraU.append(N+k);extraV.append(i);extraL.append(dist+5)
snapped=set(extraU)
print('huts',H,'snapped',len(snapped))
allU=np.r_[U,extraU];allV=np.r_[V,extraV];allC=np.r_[C,np.array(extraL)*1.2]
M=N+H
G=coo_matrix((np.r_[allC,allC],(np.r_[allU,allV],np.r_[allV,allU])),shape=(M,M)).tocsr()
# edge lookup for length / way
from collections import defaultdict
KK=np.r_[U.astype(np.int64)*M+V,V.astype(np.int64)*M+U]; EE=np.r_[np.arange(len(U)),np.arange(len(U))]
o=np.lexsort((C[EE],KK)); KK=KK[o]; EE=EE[o]
class _E:
    def get(self,k):
        q=int(k[0])*M+int(k[1]); i=np.searchsorted(KK,q)
        return int(EE[i]) if i<len(KK) and KK[i]==q else None
emap=_E()
htree=cKDTree(hxy)
# hutten vlak bij een hut (winterruimte, bijgebouw, dubbele invoer) tellen niet als "een andere hut" onderweg;
# anders valt elke route van die hut weg (zo had de Dresdner Hütte door de Zollhütte op 91 m geen enkele route)
BUUR=150
buren=[set(htree.query_ball_point(hxy[k],BUUR)) for k in range(H)]
glac=[Polygon(g) for g in d['glac'] if len(g)>=4]
glac=[g if g.is_valid else g.buffer(0) for g in glac]
gtree=STRtree(glac)
routes=[]; seen=set()
src=[k for k in range(H) if N+k in snapped]
B=8
for bi in range(0,len(src),B):
    batch=src[bi:bi+B]
    dist,pred=dijkstra(G,indices=[N+k for k in batch],return_predecessors=True,limit=30000)
    for r,k in enumerate(batch):
        near=htree.query_ball_point(hxy[k],18000)
        for m in near:
            if m==k or (min(k,m),max(k,m)) in seen: continue
            mlo=(huts[k]['lo']+huts[m]['lo'])/2; mla=(huts[k]['la']+huts[m]['la'])/2
            if not (CW<=mlo<CE and CS<=mla<CN): continue
            if not np.isfinite(dist[r,N+m]): continue
            # path
            path=[N+m]; cur=N+m
            while cur!=N+k:
                cur=pred[r,cur]
                if cur<0: break
                path.append(cur)
            if cur!=N+k: continue
            path=path[::-1]; inner=path[1:-1]
            if len(inner)<1: continue
            if max(inner)>=N: continue
            # passes another hut?
            pts=XY[inner]
            bad=False
            for q in htree.query_ball_point(pts[::max(1,len(pts)//400)] if False else pts, 120):
                if any(o not in(k,m) and o not in buren[k] and o not in buren[m] for o in q): bad=True;break
            if bad: continue
            seen.add((min(k,m),max(k,m)))
            # stats
            length=0; sacl=defaultdict(float); hwl=defaultdict(float); vf=False; names=set()
            for a,b in zip(inner[:-1],inner[1:]):
                e=emap.get((a,b))
                if e is None: continue
                w=ways[WI[e]]; length+=L[e]
                s=SAC.get(w['sac'])
                key=s if s else (1 if w['hw'] in('track','service','unclassified','residential','tertiary','secondary','living_street','pedestrian') else 0)
                sacl[key]+=L[e]; hwl[w['hw']]+=L[e]
                if w['hw']=='via_ferrata': vf=True
                if w['name']: names.add(w['name'])
            if length<200 or length>26000: continue
            road=sum(hwl[x] for x in('tertiary','secondary','residential','unclassified','living_street'))
            if road/length>0.5: continue
            ll=P[inner]
            line=LineString(ll)
            simp=line.simplify(0.00008)
            # profile
            seg=np.r_[0,np.cumsum(np.hypot(np.diff(ll[:,0])*sx,np.diff(ll[:,1])*sy))]
            samp=np.linspace(0,seg[-1],max(2,min(150,int(seg[-1]/60))))
            slo=np.interp(samp,seg,ll[:,0]); sla=np.interp(samp,seg,ll[:,1]); se=ele(slo,sla)
            # smoothing
            if len(se)>5: se=np.convolve(np.r_[se[0],se[0],se,se[-1],se[-1]],np.ones(5)/5,'valid')
            de=np.diff(se); up=float(de[de>0].sum()); dn=float(-de[de<0].sum())
            km=length/1000
            def t(up,dn):
                h=km/4; v=up/300+dn/500
                return max(h,v)+min(h,v)/2
            gl=False
            for gi in gtree.query(line):
                if glac[gi].intersects(line): gl=True;break
            mx=max([s for s,l in sacl.items() if s>0 and l>=40] or [0])
            unk=sacl.get(0,0)/length
            routes.append(dict(a=huts[k]['i'],b=huts[m]['i'],km=round(km,2),up=round(up),dn=round(dn),tab=round(t(up,dn),2),tba=round(t(dn,up),2),
                T=mx,unk=round(unk,2),sh={str(s):round(l/length,3) for s,l in sacl.items()},gl=gl,vf=vf,
                g=[[round(y,5),round(x,5)] for x,y in simp.coords],
                p=[[round(float(a)/1000,2),int(b)] for a,b in zip(samp,se)]))
    print(bi,len(routes),flush=True)
# hut elevation from DEM if missing
for h in huts: h['dem']=int(ele(h['lo'],h['la']))
pickle.dump(dict(routes=routes,huts=huts),open(sys.argv[2],'wb'))
print('routes',len(routes))
