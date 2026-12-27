# Zoekt per hut de parkeerplek die te voet het snelst is, met de looproute van parkeerplek naar hut. Uitvoer: schets/parkeren.json
# Bronnen: OpenFreeMap-tegels z14 (parkeerplekken en wegen), o/ z13 (paden met SAC-niveau), AWS Terrarium z12 (hoogte).
# Draaien vanuit de hoofdmap, na build.py: python3 tools/schets/parkeren.py. Nodig: mapbox-vector-tile, scipy, shapely.
import json,math,os,sys,gzip,urllib.request,time,pickle
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
import mapbox_vector_tile as mvt
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from scipy.spatial import cKDTree
import shapely
UA={'User-Agent':'hut-map-builder/0.1 (personal project)'};C='/tmp/w/ofm/';DEM='/tmp/w/dem/'
N=2**14;E=4096;KM=6 # zoekgebied rond elke hut
CAR={'motorway','trunk','primary','secondary','tertiary','minor','service'}
F={'motorway':9,'trunk':6,'primary':3,'secondary':2.4,'tertiary':1.7,'minor':1.25,'service':1.2,'track':1.05}
SF=[1,1,1,1.05,1.3,1.8,2.5]
D=json.load(open('schets/data.json'))
def get(u):
  for k in range(4):
    try:return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
    except Exception as e:
      if getattr(e,'code',0)==404:return b''
      time.sleep(1+k*2);err=e
  raise err
def xy(la,lo):return (lo+180)/360*N*E,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*N*E
def ll(x,y):return math.degrees(math.atan(math.sinh(math.pi*(1-2*y/N/E)))),x/N/E*360-180
def layers(b,want): # alleen de lagen die nodig zijn uitlezen
  p=0;o=b''
  def vi(p):
    r=s=0
    while 1:
      c=b[p];p+=1;r|=(c&127)<<s;s+=7
      if c<128:return r,p
  while p<len(b):
    s=p;k,p=vi(p);n,p=vi(p);e=p+n;q=p
    while q<e:
      kk,q=vi(q)
      if kk==10:
        m,q=vi(q)
        if b[q:q+m].decode() in want:o+=b[s:e]
        break
      if kk&7==0:_,q=vi(q)
      elif kk&7==2:m,q=vi(q);q+=m
      else:break
    p=e
  return mvt.decode(o,default_options={'y_coord_down':True}) if o else {}
def lines(g):return [g['coordinates']] if g['type']=='LineString' else g['coordinates'] if g['type']=='MultiLineString' else []
def clip(l,m): # knip op de tegelrand, zodat buurtegels op hetzelfde punt aansluiten
  o=[];cur=[]
  for (x0,y0),(x1,y1) in zip(l,l[1:]):
    a,b=0.,1.;dx,dy=x1-x0,y1-y0;ok=True
    for p,q in((-dx,x0),(dx,m-x0),(-dy,y0),(dy,m-y0)):
      if p==0:ok&=q>=0
      elif p<0:a=max(a,q/p)
      else:b=min(b,q/p)
    if not ok or a>=b:
      if cur:o.append(cur);cur=[]
      continue
    if not cur or a>0:
      if cur:o.append(cur)
      cur=[(x0+a*dx,y0+a*dy)]
    cur.append((x0+b*dx,y0+b*dy))
    if b<1:o.append(cur);cur=[]
  if cur:o.append(cur)
  return o
def one(k): # wegen en parkeerplekken van een z14-tegel
  x,y=k;f=f'{C}{x}_{y}.pkl'
  if os.path.exists(f):return
  b=open(f'{C}{x}_{y}.pbf','rb').read()
  if b[:2]==b'\x1f\x8b':b=gzip.decompress(b)
  d=layers(b,('poi','transportation'));R=[];P=[]
  for q in d.get('transportation',{}).get('features',[]):
    p=q['properties'];c=p.get('class')
    if c not in F and c!='path' or p.get('brunnel')=='tunnel' and c not in('path','track'):continue
    for l in lines(q['geometry']):
      for z in clip(l,E):R.append((c,1 if p.get('access') in('no','private') else 0,[(x*E+u,y*E+v) for u,v in z]))
  for q in d.get('poi',{}).get('features',[]):
    p=q['properties'];g=q['geometry']
    if p.get('class')=='parking' and p.get('subclass')=='parking' and g['type']=='Point' and 0<=g['coordinates'][0]<E and 0<=g['coordinates'][1]<E:P.append((x*E+g['coordinates'][0],y*E+g['coordinates'][1],p.get('name') or ''))
  pickle.dump((R,P),open(f+'.t','wb'));os.replace(f+'.t',f);os.remove(f'{C}{x}_{y}.pbf')
def tiles(I):
  S=set()
  for i in I:
    h=D['huts'][i];x,y=xy(h['la'],h['lo']);x/=E;y/=E;r=KM/(40075*math.cos(math.radians(h['la']))/N)
    S|={(a,b) for a in range(int(x-r),int(x+r)+1) for b in range(int(y-r),int(y+r)+1)}
  return S
def dem(x,y):
  f=f'{DEM}12_{x}_{y}.png'
  if not os.path.exists(f):
    open(f'{f}.{os.getpid()}','wb').write(get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/{x}/{y}.png'));os.replace(f'{f}.{os.getpid()}',f)
  a=np.asarray(Image.open(f).convert('RGB'),dtype=np.float32);return a[...,0]*256+a[...,1]+a[...,2]/256-32768
def region(I):
  S=tiles(I);o={};PX=[];nodes=[];ea=[];eb=[];ef=[];es=[];ec=[];ends=[];n=0;park=[]
  def add(l,f,s,c):
    nonlocal n
    nodes.extend(l);k=len(l);ea.extend(range(n,n+k-1));eb.extend(range(n+1,n+k));ef.extend([f]*(k-1));es.extend([s]*(k-1));ec.extend([c]*(k-1));ends.extend((n,n+k-1));n+=k
  for x,y in S:
    R,P=pickle.load(open(f'{C}{x}_{y}.pkl','rb'));park+=P
    for c,a,l in R:add(l,F.get(c,1),0,(3 if c in('motorway','trunk','primary','secondary','tertiary') else 2) if c in CAR and not a else 1 if c in CAR else 0)
  for x,y in {(a//2,b//2) for a,b in S}:
    f=f'o/13/{x}/{y}.pbf'
    if not os.path.exists(f):continue
    b=open(f,'rb').read();d=layers(b,('path',)).get('path')
    for q in d['features'] if d else []:
      p=q['properties'];s=int(p.get('s') or 0);c=p.get('c')
      for l in lines(q['geometry']):
        for z in clip(l,E):add([((x*E+u)*2,(y*E+v)*2) for u,v in z],(1.8 if c=='ferrata' else 1)*SF[s]*.97,s or(1 if c=='track' else 0),0)
  V=np.array(nodes,float);m=40075016.7*math.cos(math.radians(D['huts'][I[0]]['la']))/N/E
  A=np.array(ea);B=np.array(eb);W=np.array(ef,float);SS=np.array(es);CC=np.array(ec);L=np.hypot(*(V[A]-V[B]).T)*m
  # uiteinden aan de weg of het pad ernaast koppelen
  T=shapely.STRtree(shapely.linestrings(np.stack([V[A],V[B]],1)));en=np.array(ends);q=T.query(shapely.points(V[en]),predicate='dwithin',distance=9/m)
  pa=en[q[0]];g=q[1];xa=np.concatenate([pa,pa]);xb=np.concatenate([A[g],B[g]]);k=xa!=xb;xa,xb=xa[k],xb[k];xl=np.hypot(*(V[xa]-V[xb]).T)*m
  pr=cKDTree(V).query_pairs(7/m,output_type='ndarray');pl=np.hypot(*(V[pr[:,0]]-V[pr[:,1]]).T)*m
  g2=np.concatenate([g,g])[k]
  FA=np.concatenate([A,xa,pr[:,0]]);FB=np.concatenate([B,xb,pr[:,1]]);FL=np.concatenate([L,xl,pl]);FW=np.concatenate([W,W[g2],np.ones(len(pr))]);FS=np.concatenate([SS,SS[g2],np.full(len(pr),-1)])
  cost=FL*FW+.05;o_=np.lexsort((cost,FB,FA));key=FA[o_]*(n+1)+FB[o_];u=o_[np.unique(key,return_index=True)[1]] # beste lijn per paar
  G=coo_matrix((cost[u],(FA[u],FB[u])),shape=(n,n)).tocsr();G=G.maximum(G.T)
  look={}
  for j in u:look[int(FA[j]),int(FB[j])]=(FL[j],FS[j])
  # met de auto bereikbaar: verbonden met een doorgaande weg over wegen zonder verbod
  car=CC>=2;isc=np.zeros(n,bool);isc[A[car]]=isc[B[car]]=True
  c1=np.concatenate([car,car[g2]&isc[xa],isc[pr[:,0]]&isc[pr[:,1]]]);_,lab=connected_components(coo_matrix((np.ones(c1.sum()),(FA[c1],FB[c1])),shape=(n,n)),directed=False)
  big=set(lab[A[CC==3]]);kc=np.flatnonzero(isc);ct=cKDTree(V[kc]);at=cKDTree(V);PK=[]
  for x,y,nm in park:
    dd,j=ct.query((x,y))
    if dd*m<150 and lab[kc[j]] in big:PK.append((x,y,nm,at.query((x,y))[1]))
  res={};pn=np.array([p[3] for p in PK],int)
  for i in I:
    h=D['huts'][i];hx,hy=xy(h['la'],h['lo']);d0,s=at.query((hx,hy))
    if d0*m>300 or not PK:continue
    ds,pv=dijkstra(G,indices=s,return_predecessors=True,limit=22000)
    best=None
    for j in np.argsort(ds[pn])[:6]:
      if not np.isfinite(ds[pn[j]]):break
      v=int(pn[j]);P=[v];
      while v!=s:v=int(pv[v]);P.append(v)
      g=[(PK[j][0],PK[j][1])]+[tuple(V[v]) for v in P]+[(hx,hy)]
      seg=[(math.dist(a,b)*m,s_) for a,b,s_ in zip(g,g[1:],[-1]+[look.get((a,b),look.get((b,a),(0,0)))[1] for a,b in zip(P,P[1:])]+[-1])]
      cum=np.concatenate([[0],np.cumsum([q[0] for q in seg])]);K=cum[-1];k=max(2,int(K/50)+1);t=np.linspace(0,K,k);X=np.interp(t,cum,[a[0] for a in g]);Y=np.interp(t,cum,[a[1] for a in g])
      z=[]
      for a,b in zip(X/4*256/E,Y/4*256/E):
        c=(int(a//256),int(b//256))
        if c not in o:o[c]=dem(*c)
        z.append(float(o[c][int(b)%256,int(a)%256]))
      z=np.array(z);z=np.convolve(np.pad(z,2,'edge'),np.ones(5)/5,'valid');dz=np.diff(z);up=dz[dz>0].sum();dn=-dz[dz<0].sum()
      th=K/4000;tv=up/300+dn/500;tm=max(th,tv)+min(th,tv)/2;up2,dn2=up,dn;tb=max(th,dn/300+up/500)+min(th,dn/300+up/500)/2
      sl={}
      for l,s_ in seg:sl[s_]=sl.get(s_,0)+l
      TT=max([s_ for s_,l in sl.items() if s_>0 and l>=40],default=0);score=tm*(1+max(0,TT-3)*.5)
      if best is None or score<best[0]:
        runs=[]
        for l,s_ in seg:
          s_=runs[-1][0] if s_<0 and runs else max(0,min(TT,s_))
          if runs and runs[-1][0]==s_:runs[-1][1]+=l
          else:runs.append([s_,l])
        while len(runs)>1: # heel korte stukjes bij de buur
          q=min(range(len(runs)),key=lambda q:runs[q][1])
          if runs[q][1]>=120:break
          r=runs.pop(q);runs[max(0,q-1)][1]+=r[1];w=[]
          for a in runs:
            if w and w[-1][0]==a[0]:w[-1][1]+=a[1]
            else:w.append(a)
          runs=w
        ls=shapely.simplify(shapely.LineString(g),8/m).coords;st=max(1,len(z)//24);ix=list(range(0,len(z)-1,st))+[len(z)-1]
        best=(score,dict(n=PK[j][2],km=round(float(K)/1000,1),up=round(float(up)),dn=round(float(dn)),t=round(float(tm),2),u=round(float(tb),2),T=int(TT),g=[round(float(q),4) for a in ls for q in ll(*a)],p=[q for a in ix for q in(round(float(t[a])/1000,2),round(float(z[a])))],s=[q for a,b in runs for q in(int(a),round(float(b)/1000,2))]))
    if best:res[i]=best[1]
  return res
if __name__=='__main__':
  os.makedirs(C,exist_ok=True);ver=json.loads(get('https://tiles.openfreemap.org/planet'))['tiles'][0]
  bb={k:v for k,v in D['bb'].items() if k!='ov'};GR={}
  for i,h in D['huts'].items():
    k=next((k for k,b in bb.items() if b[0]-.01<h['lo']<b[2]+.01 and b[1]-.01<h['la']<b[3]+.01),None)
    if k is not None:GR.setdefault(k,[]).append(i)
  I=[i for k in GR for i in GR[k]];S=[k for k in tiles(I) if not os.path.exists(f'{C}{k[0]}_{k[1]}.pkl')];t0=time.time()
  def dl(k):
    f=f'{C}{k[0]}_{k[1]}.pbf'
    if os.path.exists(f) or time.time()-t0>45:return
    b=get(ver.replace('{z}','14').replace('{x}',str(k[0])).replace('{y}',str(k[1])));open(f+'.t','wb').write(b);os.replace(f+'.t',f)
  with ThreadPoolExecutor(12) as e:list(e.map(dl,S))
  S=[k for k in S if os.path.exists(f'{C}{k[0]}_{k[1]}.pbf')]
  with Pool(4) as p:p.map(one,S,16)
  left=sum(not os.path.exists(f'{C}{a}_{b}.pkl') for a,b in tiles(I));print('hutten',len(I),'tegels nog te halen',left,round(time.time()-t0),'s')
  if left:sys.exit('nog niet klaar, draai opnieuw')
  U=C+'uit.json';out=json.load(open(U)) if os.path.exists(U) else {} # per gebied bewaard, dus herstartbaar
  todo=[k for k in GR if k not in out and (len(sys.argv)<2 or k in sys.argv[1:])]
  with Pool(3) as p:
    for k,r in zip(todo,p.imap(region,[GR[k] for k in todo])):out[k]=r;json.dump(out,open(U,'w'));print(k,len(GR[k]),len(r),round(time.time()-t0),'s',flush=True)
  if all(k in out for k in GR):json.dump({i:v for r in out.values() for i,v in r.items()},open('schets/parkeren.json','w'),ensure_ascii=False,separators=(',',':'));print('klaar',os.path.getsize('schets/parkeren.json'))
