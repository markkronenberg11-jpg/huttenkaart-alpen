# Schat het T-niveau van de stukken waarvan OpenStreetMap het niet weet, en zet het als 10+T in data.json en parkeren.json (13 = geschat T3).
# Leert van de bekende stukken in dezelfde 18 gebieden: helling van het pad, steilheid van het terrein ernaast, hoogte en het niveau ervoor en erna.
# Draaien vanuit de hoofdmap, na stukken.js, build.py en parkeren.py: python3 tools/schets/schatten.py. Nodig: scikit-learn.
import json,math,os,sys,importlib.util
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold
sp=importlib.util.spec_from_file_location('p','tools/schets/parkeren.py');P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
W='/tmp/w/schets/';D=json.load(open('schets/data.json'));K=json.load(open('schets/parkeren.json'));TR=json.load(open(W+'tours.json'))
R={(r['a'],r['b']):r for r in json.load(open('routes.json'))}
TL={}
def ele(la,lo): # hoogte, tussen de pixels gemiddeld
  n=4096*256;x=(np.asarray(lo)+180)/360*n-.5;y=(1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*n-.5;i=np.floor(x).astype(int);j=np.floor(y).astype(int);u=x-i;v=y-j
  def g(i,j):
    o=np.empty(len(i))
    for k in set(zip(i//256,j//256)):
      if k not in TL:TL[k]=P.dem(int(k[0]),int(k[1]))
      m=(i//256==k[0])&(j//256==k[1]);o[m]=TL[k][j[m]%256,i[m]%256]
    return o
  return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v
def dec(r):
  g=np.array(r['g'],float).reshape(-1,2).cumsum(0)/1e5;return g
def feats(g,s): # per stuk van hooguit 500 m: (T of 0, km, kenmerken)
  g=np.asarray(g,float);kx=111.32*math.cos(math.radians(g[0,0]));d=np.r_[0,np.cumsum(np.hypot(np.diff(g[:,0])*110.54,np.diff(g[:,1])*kx))];tot=sum(s[1::2]) or 1;sc=d[-1]/tot
  n=max(4,int(d[-1]/.02));q=np.linspace(0,d[-1],n);la=np.interp(q,d,g[:,0]);lo=np.interp(q,d,g[:,1]);z=ele(la,lo);h=.03
  dx=(ele(la,lo+h/kx)-ele(la,lo-h/kx))/(2000*h);dy=(ele(la+h/110.54,lo)-ele(la-h/110.54,lo))/(2000*h);sl=np.degrees(np.arctan(np.hypot(dx,dy)))
  w=np.ones(5)/5;zz=np.convolve(np.pad(z,2,'edge'),w,'valid');gr=np.abs(np.gradient(zz,q*1000+np.arange(n)*1e-6))
  o=[];a=0;T=[t%10 if t<10 else 0 for t in s[::2]]
  for k,(t,km) in enumerate(zip(T,s[1::2])):
    pv=next((x for x in T[:k][::-1] if x),0);nx=next((x for x in T[k+1:] if x),0);m=max(1,round(km/.5))
    for c in range(m):
      b=a+km/m;i=(q>=a*sc)&(q<=b*sc)
      if i.sum()<2:i=np.argsort(np.abs(q-(a+b)/2*sc))[:3]
      x0,x1=np.interp([a*sc,b*sc],q,la),np.interp([a*sc,b*sc],q,lo);dr=math.hypot((x0[1]-x0[0])*110.54,(x1[1]-x1[0])*kx)
      o.append((t,km/m,k,[sl[i].mean(),np.percentile(sl[i],90),sl[i].max(),gr[i].mean(),np.percentile(gr[i],90),z[i].mean(),z[i].max(),sl[i].std(),dr/max(km/m*sc,.01),max(pv,nx),min(pv,nx) if pv and nx else pv or nx,km]))
      a=b
  return o
def reg(la,lo):return next((k for k,b in D['bb'].items() if k!='ov' and b[0]-.03<lo<b[2]+.03 and b[1]-.03<la<b[3]+.03),'x')
J=[] # (waar het resultaat heen moet, geometrie, stukken)
for t in D['tours']:
  for x,y in zip(t['L'],TR[t['m']]['L']):J.append((x,y['g']))
for r in D['routes']:J.append((r,dec(R[r['a'],r['b']])))
for k in K.values():J.append((k,np.array(k['g']).reshape(-1,2)))
F=[feats(g,[v if i%2 else(0 if v>10 else v) for i,v in enumerate(x['s'])]) for x,g in J]
X=[];Y=[];G=[];w=[]
for (x,g),f in zip(J,F):
  for t,km,k,v in f:
    if t and km>.12:X.append(v);Y.append(t);G.append(reg(*np.asarray(g)[0]));w.append(km)
X=np.array(X);Y=np.array(Y);G=np.array(G);w=np.array(w);bal=np.array([1/math.sqrt((Y==t).mean()) for t in Y])
M=lambda:RandomForestRegressor(200,min_samples_leaf=8,max_features=.5,n_jobs=4,random_state=1)
pr=np.zeros(len(Y));ff=GroupKFold(6)
for a,b in ff.split(X,Y,G):pr[b]=M().fit(X[a],Y[a],sample_weight=(w*bal)[a]).predict(X[b])
q=np.clip(np.rint(pr+.2),1,6) # iets naar boven: liever te zwaar geschat dan te licht
print('leervoorbeelden',len(Y),'goed %.0f%%, hooguit 1 ernaast %.0f%%, te laag %.0f%%, 2 of meer te laag %.1f%%'%tuple(100*np.average(v,weights=w) for v in(q==Y,abs(q-Y)<=1,q<Y,q<Y-1)))
print('altijd T2: goed %.0f%%'%(100*np.average(Y==2,weights=w)))
for t in range(1,7):print('echt T%d'%t,{int(p):round(float(w[(Y==t)&(q==p)].sum()),1) for p in range(1,7)})
if '-n' in sys.argv:sys.exit()
m=M().fit(X,Y,sample_weight=w*bal);tel={}
for (x,g),f in zip(J,F):
  U=[i for i,v in enumerate(f) if not v[0]]
  if not U:continue
  p=np.clip(np.rint(m.predict(np.array([f[i][3] for i in U]))+.2),1,5);o=[];p=dict(zip(U,p))
  for i,(t,km,k,v) in enumerate(f):
    t=t or 10+int(p[i]);tel[t]=tel.get(t,0)+(km if t>10 else 0)
    if o and o[-2]==t:o[-1]+=km
    else:o+=[t,km]
  x['s']=[v if i%2==0 else round(v,2) for i,v in enumerate(o)]
print('geschat, km per niveau',{k-10:round(v) for k,v in sorted(tel.items()) if k>10})
for f,d in(('schets/data.json',D),('schets/parkeren.json',K)):json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'))
