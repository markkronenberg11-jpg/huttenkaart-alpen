"""Routes en beklimmingen voor nieuwe hutten; zelfde rekenregels als tools/pipeline/route2.py en peak_route.py.
  python3 route.py <nr van 4>   leest u_*.pkl en nieuw.json, schrijft r_<nr>.pkl"""
import pickle,json,glob,math,sys,re,collections,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from shapely.geometry import Polygon,LineString
from shapely.strtree import STRtree
W='/tmp/w/nh/';part=int(sys.argv[1]);SITE=sys.argv[2]
NEW=json.load(open(W+'nieuw.json'));OLD=json.load(open(SITE+'/huts.json'));nid_=set(h['i'] for h in NEW)
ALLH=[h for h in OLD if h['i'] not in nid_]+NEW
SAC={'strolling':1,'hiking':1,'mountain_hiking':2,'demanding_mountain_hiking':3,'alpine_hiking':4,'demanding_alpine_hiking':5,'difficult_alpine_hiking':6}
HF={'path':1.0,'footway':1.0,'steps':1.1,'via_ferrata':1.6,'bridleway':1.0,'track':1.05,'service':1.3,'unclassified':1.4,'residential':1.5,'living_street':1.3,'pedestrian':1.2,'tertiary':2.5,'secondary':4}
SF={1:1,2:1,3:1.05,4:1.15,5:1.3,6:1.6}
ROADS=('track','service','unclassified','residential','tertiary','secondary','living_street','pedestrian')
WY={};GL=[];PK={}
mine=[h for k,h in enumerate(sorted(NEW,key=lambda h:h['lo'])) if k*4//len(NEW)==part]
def box(h): return h['lo']-.27,h['la']-.18,h['lo']+.27,h['la']+.18
BB=[box(h) for h in mine]
for f in glob.glob(W+'u_*.pkl'):
    d=pickle.load(open(f,'rb'))
    for w in d['ways']:
        c=w['c'];b=(c[:,0].min(),c[:,1].min(),c[:,0].max(),c[:,1].max())
        if any(b[2]>=x[0] and b[0]<=x[2] and b[3]>=x[1] and b[1]<=x[3] for x in BB): w['b']=b;WY[w['id']]=w
    GL+=d['glac']
    for p in d['peaks']:
        m=re.match(r'\s*(\d{3,4})',p['t'].get('ele',''))
        if m and 1200<=int(m[1])<=4810: PK['p%d'%p['i']]=dict(i='p%d'%p['i'],n=p['t']['name'],e=int(m[1]),la=p['la'],lo=p['lo'],wp=p['t'].get('wikipedia'))
    del d
glac=[Polygon(g) for g in GL if len(g)>=4];glac=[g if g.is_valid else g.buffer(0) for g in glac];gtree=STRtree(glac)
A=np.load('/tmp/w/dem/demA11.npy',mmap_mode='r');z,x0,y0=map(int,open('/tmp/w/dem/demA11.txt').read().split())
def ele(lon,lat):
    lon=np.asarray(lon);lat=np.asarray(lat);px=((lon+180)/360*2**z-x0)*256
    r=np.radians(lat);py=((1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*2**z-y0)*256
    i=np.clip(px.astype(int),0,A.shape[1]-2);j=np.clip(py.astype(int),0,A.shape[0]-2);fx=px-i;fy=py-j;q=lambda a,b:np.clip(A[a,b].astype(float),0,4900)
    return q(j,i)*(1-fx)*(1-fy)+q(j,i+1)*fx*(1-fy)+q(j+1,i)*(1-fx)*fy+q(j+1,i+1)*fx*fy
sx=math.cos(math.radians(47.2))*111320;sy=110540
def tijd(km,up,dn):
    h=km/4;v=up/300+dn/500;return max(h,v)+min(h,v)/2
def doe(new):
    X=box(new);nid={};co=[];U=[];V=[];L=[];C=[];WI=[]
    ways=[w for w in WY.values() if w['b'][2]>=X[0] and w['b'][0]<=X[2] and w['b'][3]>=X[1] and w['b'][1]<=X[3]]
    for wi,w in enumerate(ways):
        if w['foot']=='no' or (w['access'] in('private','no') and w['foot'] not in('yes','designated','permissive')): continue
        s=SAC.get(w['sac']);f=HF[w['hw']]*(SF[s] if s else 1);ids=[]
        for n,c in zip(w['n'].tolist(),w['c'].tolist()):
            i=nid.get(n)
            if i is None: i=nid[n]=len(co);co.append(c)
            ids.append(i)
        c=w['c'];l=np.hypot(np.diff(c[:,0])*np.cos(np.radians((c[1:,1]+c[:-1,1])/2))*111320,np.diff(c[:,1])*110540).tolist()
        U+=ids[:-1];V+=ids[1:];L+=l;C+=[q*f for q in l];WI+=[wi]*len(l)
    P=np.array(co);N=len(P);XY=P*[sx,sy];tree=cKDTree(XY)
    huts=[h for h in ALLH if X[0]<=h['lo']<=X[2] and X[1]<=h['la']<=X[3]];H=len(huts);hxy=np.array([[h['lo']*sx,h['la']*sy] for h in huts]);htree=cKDTree(hxy)
    eU=[];eV=[];eL=[]
    for k in range(H):
        for dist,i in zip(*tree.query(hxy[k],k=4,distance_upper_bound=300)):
            if np.isfinite(dist): eU.append(N+k);eV.append(i);eL.append(dist+5)
    snapped=set(eU);U=np.array(U);V=np.array(V);L=np.array(L);C=np.array(C)
    aU=np.r_[U,eU].astype(int);aV=np.r_[V,eV].astype(int);aC=np.r_[C,np.array(eL)*1.2];M=N+H
    # dubbele randen: neem de goedkoopste (coo telt ze anders op)
    lo_=np.minimum(aU,aV);hi=np.maximum(aU,aV);o=np.lexsort((aC,hi,lo_));lo_,hi,aC2=lo_[o],hi[o],aC[o];eerste=np.r_[True,(np.diff(lo_)!=0)|(np.diff(hi)!=0)]&(lo_!=hi)
    lo_,hi,aC2=lo_[eerste],hi[eerste],aC2[eerste]
    G=coo_matrix((np.r_[aC2,aC2],(np.r_[lo_,hi],np.r_[hi,lo_])),shape=(M,M)).tocsr()
    em={}
    for e in np.argsort(-C): em[(U[e],V[e])]=em[(V[e],U[e])]=e
    K=next(k for k,h in enumerate(huts) if h['i']==new['i'])
    if N+K not in snapped: print('NIET AAN PAD',new['n']);return [],[],[]
    def pad(pred,start,end):
        p=[end];cur=end
        while cur!=start:
            cur=pred[cur]
            if cur<0: return None
            p.append(cur)
        return p[::-1]
    def stat(inner):
        length=0;sl=collections.defaultdict(float);hl=collections.defaultdict(float);vf=False
        for a,b in zip(inner[:-1],inner[1:]):
            e=em.get((a,b))
            if e is None: continue
            w=ways[WI[e]];length+=L[e];s=SAC.get(w['sac']);sl[s if s else(1 if w['hw'] in ROADS else 0)]+=L[e];hl[w['hw']]+=L[e];vf|=w['hw']=='via_ferrata'
        return length,sl,hl,vf
    def prof(ll,top=None):
        seg=np.r_[0,np.cumsum(np.hypot(np.diff(ll[:,0])*sx,np.diff(ll[:,1])*sy))];sa=np.linspace(0,seg[-1],max(2,min(150,int(seg[-1]/60))))
        se=ele(np.interp(sa,seg,ll[:,0]),np.interp(sa,seg,ll[:,1]))
        if len(se)>5: se=np.convolve(np.r_[se[0],se[0],se,se[-1],se[-1]],np.ones(5)/5,'valid')
        if top and abs(se[-1]-top)<250: se[-1]=max(se[-1],top)
        de=np.diff(se);return sa,se,float(de[de>0].sum()),float(-de[de<0].sum())
    def rij(a,b,length,sl,vf,ll,sa,se,up,dn):
        line=LineString(ll);km=length/1000
        return dict(a=a,b=b,km=round(km,2),up=round(up),dn=round(dn),tab=round(tijd(km,up,dn),2),tba=round(tijd(km,dn,up),2),T=max([s for s,l in sl.items() if s>0 and l>=40] or [0]),unk=round(sl.get(0,0)/length,2),
            gl=any(glac[g].intersects(line) for g in gtree.query(line)),vf=vf,g=[[round(y,5),round(x,5)] for x,y in line.simplify(.00008).coords],p=[[round(float(q)/1000,2),int(v)] for q,v in zip(sa,se)])
    def van(k,doel):
        dist,pred=dijkstra(G,indices=N+k,return_predecessors=True,limit=30000);R=[]
        for m in doel:
            if m==k or not np.isfinite(dist[N+m]): continue
            p=pad(pred,N+k,N+m)
            if not p: continue
            inner=p[1:-1]
            if len(inner)<1 or max(inner)>=N: continue
            if any(o not in(k,m) for q in htree.query_ball_point(XY[inner],120) for o in q): continue
            length,sl,hl,vf=stat(inner)
            if length<200 or length>26000: continue
            if sum(hl[x] for x in('tertiary','secondary','residential','unclassified','living_street'))/length>.5: continue
            ll=P[inner];R.append(rij(huts[k]['i'],huts[m]['i'],length,sl,vf,ll,*prof(ll)))
        return R,dist,pred
    near=htree.query_ball_point(hxy[K],18000);R,dist,pred=van(K,near)
    hx={h['i']:k for k,h in enumerate(huts)};B=[hx[r['b']] for r in R];hulp=[]
    for q,k in enumerate(B): hulp+=[(r['a'],r['b'],min(r['tab'],r['tba'])) for r in van(k,B[q+1:])[0]]
    # toppen
    pk=[p for p in PK.values() if math.hypot((p['lo']-new['lo'])*sx,(p['la']-new['la'])*sy)<10000];T=[]
    for p in pk:
        dd,ii=tree.query([p['lo']*sx,p['la']*sy],distance_upper_bound=150)
        if not np.isfinite(dd) or not dist[ii]<=16000: continue
        q=pad(pred,N+K,int(ii))
        if not q: continue
        inner=q[1:]
        if len(inner)<2 or max(inner)>=N or any(o!=K for y in htree.query_ball_point(XY[inner],120) for o in y): continue
        length,sl,hl,vf=stat(inner)
        if length<150 or length>14000: continue
        ll=np.r_[P[inner],[[p['lo'],p['la']]]];sa,se,up,dn=prof(ll,p['e'])
        if tijd(length/1000,up,dn)>7: continue
        T.append((p,rij(new['i'],p['i'],length,sl,vf,ll,sa,se,up,dn)))
    return R,hulp,T
uit={}
for h in mine:
    R,hu,T=doe(h);uit[h['i']]=dict(R=R,hulp=hu,T=T,dem=int(ele(h['lo'],h['la'])));print(h['n'],h['ele'],uit[h['i']]['dem'],'routes',len(R),'toppen',len(T),flush=True)
pickle.dump(uit,open(f'{W}r_{part}.pkl','wb'))
