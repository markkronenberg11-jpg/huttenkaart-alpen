# Routes van hutten naar toppen die nog niet in peaks.json staan, ook als het pad vóór de top ophoudt.
# python3 tools/pipeline/missing_route.py <map met mx_*.npz> <toppen.json> <uit.json>   (vanuit de hoofdmap; hoogte: demA.py 11)
# Het laatste stuk zonder pad (x meter, hoogstens 1 km) is een rechte lijn: de kaart toont dat als stippellijn "geen pad bekend".
# Met SKI=<ski.json.lijnen> (uit ski_routes.py) ervoor: pad volgen zolang het kan en alleen voor het laatste stuk de skilijn. ks = meters skilijn, j = punt waar die begint.
import json,glob,math,sys,os,collections
from multiprocessing import Pool
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from shapely.geometry import LineString,shape,box
from shapely.affinity import affine_transform
from shapely.strtree import STRtree
import mapbox_vector_tile as mvt
D,PF,OUT=sys.argv[1:4]
HF=[1,1,1.1,1.6,1,1.05,1.3,1.4];SF=[1,1,1,1.05,1.15,1.3,1.6];KY=110540
SK=json.load(open(os.environ['SKI'])) if os.environ.get('SKI') else None;RAAK=40 # m: zo dicht moet het pad bij de skilijn komen
GAP=1000;MAXC=16000;MAXKM=14;MAXT=10
def laad():
    f=sorted(glob.glob(D+'/mx_*.npz'));Z=[np.load(x) for x in f];g=lambda k:np.concatenate([z[k] for z in Z])
    ids,i=np.unique(g('ids'),return_index=True);la=g('la')[i];lo=g('lo')[i]
    U=np.searchsorted(ids,g('U')).astype(np.int32);V=np.searchsorted(ids,g('V')).astype(np.int32);K=g('K');S=g('S')
    q=np.unique(np.minimum(U,V).astype(np.int64)*len(ids)+np.maximum(U,V),return_index=True)[1] # grensstukken staan in twee extracten
    return la,lo,U[q],V[q],K[q],S[q]
A=np.load('/tmp/w/dem/demA11.npy',mmap_mode='r');z,x0,y0=map(int,open('/tmp/w/dem/demA11.txt').read().split())
def ele(lo,la):
    lo=np.asarray(lo);r=np.radians(la);px=((lo+180)/360*2**z-x0)*256-.5;py=((1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*2**z-y0)*256-.5
    i=px.astype(int);j=py.astype(int);a=px-i;b=py-j;h=lambda j,i:A[j,i].astype(float)
    return h(j,i)*(1-a)*(1-b)+h(j,i+1)*a*(1-b)+h(j+1,i)*(1-a)*b+h(j+1,i+1)*a*b
def gletsjers(b): # laag glacier uit de eigen tegels
    N=2**12;ty=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*N
    G=[]
    for x in range(int((b[0]+180)/360*N),int((b[2]+180)/360*N)+1):
        for y in range(int(ty(b[3])),int(ty(b[1]))+1):
            f=f'o/12/{x}/{y}.pbf'
            if not os.path.exists(f):continue
            for q in mvt.decode(open(f,'rb').read(),default_options={'y_coord_down':True}).get('glacier',{}).get('features',[]):
                g=shape(q['geometry']);g=g if g.is_valid else g.buffer(0);G.append(affine_transform(g,[1/4096,0,0,1/4096,x,y]))
    return STRtree(G),G,N,ty
def tijd(km,up,dn):
    h=km/4;v=up/300+dn/500;return max(h,v)+min(h,v)/2
def cel(a):
    c,P=a;la,lo,U,V,K,S=W;m=.17;b=(c[1]*.5-m*1.4,c[0]*.5-m,c[1]*.5+.5+m*1.4,c[0]*.5+.5+m)
    ok=(lo>b[0])&(lo<b[2])&(la>b[1])&(la<b[3]);e=ok[U]&ok[V]
    if not e.any():return []
    nr=np.cumsum(ok)-1;u=nr[U[e]];v=nr[V[e]];k=K[e];s=S[e];la=la[ok];lo=lo[ok];n=len(la)
    kx=111320*math.cos(math.radians(c[0]*.5+.25));X=np.c_[lo*kx,la*KY];T=cKDTree(X)
    L=np.hypot(*(X[u]-X[v]).T);C=L*np.array(HF)[k]*np.array(SF)[s]
    H=[h for h in HU if b[0]<h['lo']<b[2] and b[1]<h['la']<b[3]];hx=np.array([[h['lo']*kx,h['la']*KY] for h in H]).reshape(-1,2)
    if not len(H):return []
    eu=[];ev=[];el=[]
    for i,q in enumerate(hx):
        for d,j in zip(*T.query(q,k=4,distance_upper_bound=300)):
            if np.isfinite(d):eu.append(n+i);ev.append(j);el.append(d+5)
    M=n+len(H);a1=np.r_[u,eu].astype(int);a2=np.r_[v,ev].astype(int);cc=np.r_[C,np.array(el)*1.2];cc=np.maximum(cc,.01)
    o=np.argsort(-cc);i=np.r_[a1[o],a2[o]];j=np.r_[a2[o],a1[o]];w=np.r_[cc[o],cc[o]]
    q=np.lexsort((w,i.astype(np.int64)*M+j));key=(i.astype(np.int64)*M+j)[q];f=np.r_[True,key[1:]!=key[:-1]];q=q[f] # kortste bij dubbele stukken
    G=coo_matrix((w[q],(i[q],j[q])),shape=(M,M)).tocsr()
    em={};uu=u.astype(np.int64)*n+v;sk=np.argsort(uu);us=uu[sk]
    def rand(p,q):
        for t in(p*n+q,q*n+p):
            r=np.searchsorted(us,t)
            if r<len(us) and us[r]==t:return sk[r]
    hE=ele(lo,la);HT=cKDTree(hx);gt,gl,N,ty=gletsjers(b);px=np.array([[p['lo']*kx,p['la']*KY] for p in P]);kand=[]
    ski=[]
    for p in P if SK is not None else []:
        s_=[];J=[];r_=[]
        for li,l in enumerate(SK.get(p['i'],[])):
            a_=np.array(l['g']);s_.append(np.c_[a_[:,1]*kx,a_[:,0]*KY]);r_+=l['r'];J+=[(li,i) for i in range(len(a_))]
        if not s_:kand.append((np.array([],int),np.array([]),np.array([])));ski.append(None);continue
        s_=np.vstack(s_);r_=np.array(r_,float);bb=(X[:,0]>s_[:,0].min()-RAAK)&(X[:,0]<s_[:,0].max()+RAAK)&(X[:,1]>s_[:,1].min()-RAAK)&(X[:,1]<s_[:,1].max()+RAAK);nd=np.nonzero(bb)[0]
        near=[];jj=[];rr=[]
        for i,d_ in zip(nd,cKDTree(s_).query_ball_point(X[nd],RAAK) if len(nd) else []):
            if d_:o_=min(d_,key=lambda v:r_[v]);near.append(i);jj.append(J[o_]);rr.append(r_[o_])
        rr=np.array(rr);kand.append((np.array(near,int),rr,rr*3));ski.append(jj) # skilijn telt drie keer: liever zo lang mogelijk het pad
    for p,q in zip(P if SK is None else [],px): # paden in de buurt van de top; steiler dan 45 graden recht omhoog doen we niet
        near=np.array(T.query_ball_point(q,GAP),int);g=np.hypot(*(X[near]-q).T) if len(near) else np.array([])
        if len(near):
            d=np.abs(p['e']-hE[near]);f=(g<=150)|(d<=g+60);near,g,d=near[f],g[f],d[f];g3=np.where(g<=150,0,g*2+d*3);kand.append((near,g,g3))
        else:kand.append((near,g,g))
    out=[]
    for hi in range(len(H)):
        dichtbij=[t for t in np.nonzero(np.hypot(*(px-hx[hi]).T)<10000)[0] if len(kand[t][0])]
        if not dichtbij or not np.isfinite(T.query(hx[hi],distance_upper_bound=300)[0]):continue
        dist,pred=dijkstra(G,indices=n+hi,return_predecessors=True,limit=MAXC)
        for t in dichtbij:
            p=P[t];nd,g,g3=kand[t];tot=dist[nd]+g3;best=int(np.argmin(tot))
            if not np.isfinite(tot[best]):continue
            cur=int(nd[best]);path=[cur]
            while cur<n:cur=int(pred[cur]);path.append(cur)
            if cur!=n+hi:continue # via een andere hut
            path=path[-2::-1];x=float(g[best])
            if len(path)<2:continue
            tail=None
            if SK is not None:
                li,i0=ski[t][best];l_=SK[p['i']][li];tail=l_['g'][i0:]
            # langs een andere hut: dan hoort de klim bij die hut (gebouwen van dezelfde hut, binnen 250 m, tellen niet)
            if any(np.hypot(*(hx[o]-hx[hi]))>250 for l in HT.query_ball_point(X[path],120) for o in l):continue
            ln=0;sl=collections.Counter();vf=False
            for a_,b_ in zip(path,path[1:]):
                r=rand(a_,b_)
                if r is None:continue
                ln+=L[r];sl[int(s[r]) or (0 if k[r] in(0,1,2,3,4) else 1)]+=L[r];vf|=k[r]==3
            if x>150 or tail:ln+=x;sl[0]+=x
            if ln<150 or ln>MAXKM*1000:continue
            ll=np.array([[lo[i],la[i]] for i in path]+([[b_,a_] for a_,b_ in tail] if tail else [[p['lo'],p['la']]]));sg=np.r_[0,np.cumsum(np.hypot(np.diff(ll[:,0])*kx,np.diff(ll[:,1])*KY))]
            sm=np.linspace(0,sg[-1],max(2,min(150,int(sg[-1]/60))));se=ele(np.interp(sm,sg,ll[:,0]),np.interp(sm,sg,ll[:,1]))
            if len(se)>5:se=np.convolve(np.r_[se[0],se[0],se,se[-1],se[-1]],np.ones(5)/5,'valid')
            if abs(se[-1]-p['e'])<250:se[-1]=max(se[-1],p['e'])
            de=np.diff(se);up=float(de[de>0].sum());dn=float(-de[de<0].sum());km=ln/1000
            if tijd(km,up,dn)>MAXT:continue
            tl=LineString([((a_+180)/360*N,ty(b_)) for a_,b_ in ll])
            out.append(dict(a=H[hi]['i'],b=p['i'],km=round(km,2),up=round(up),dn=round(dn),tab=round(tijd(km,up,dn),2),tba=round(tijd(km,dn,up),2),T=max([q for q,l in sl.items() if q and l>=40] or [0]),unk=round(sl[0]/ln,2),
              gl=int(any(gl[i].intersects(tl) for i in gt.query(tl))),vf=int(vf),x=round(x) if x>150 and not tail else 0,**(dict(k=l_['k'],u=l_['u'],ks=round(x),j=len(path)) if tail else {}),g=[[round(b_,5),round(a_,5)] for a_,b_ in ll],p=[[round(float(a_)/1000,2),int(b_)] for a_,b_ in zip(sm,se)]))
    print(c,len(P),len(H),n,len(out),flush=True);return out
HU=json.load(open('huts.json'))
if __name__=='__main__':
    P=json.load(open(PF));C=collections.defaultdict(list)
    for p in P:C[(int(p['la']*2),int(p['lo']*2))].append(p)
    if len(sys.argv)>4:C={k:v for k,v in C.items() if '%d_%d'%k==sys.argv[4]}
    W=laad();print('knopen',len(W[0]),'stukken',len(W[2]),'cellen',len(C),flush=True)
    with Pool(4) as pool:R=[r for o in pool.imap_unordered(cel,sorted(C.items(),key=lambda q:-len(q[1])),1) for r in o]
    json.dump(R,open(OUT,'w'));print(len(R),'routes',len({r['b'] for r in R}),'toppen')
