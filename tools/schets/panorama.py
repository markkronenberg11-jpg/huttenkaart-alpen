# Tekent per tocht het uitzicht van 420 m boven het hoogste punt van de route, in de mooiste richting, uit de hoogtetegels (AWS Terrarium).
# Draaien vanuit de hoofdmap, na build.py: python3 tools/schets/panorama.py [tochtnummers]
import json,math,os,sys,urllib.request
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
C='/tmp/w/dem/';O='schets/uitzicht/';os.makedirs(C,exist_ok=True);os.makedirs(O,exist_ok=True)
D=json.load(open('schets/data.json'))
def tile(z,x,y):
  f=f'{C}{z}_{x}_{y}.png'
  if not os.path.exists(f):
    b=urllib.request.urlopen(urllib.request.Request(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',headers={'User-Agent':'hut-map-builder/0.1 (personal project)'}),timeout=40).read()
    open(f+'.t','wb').write(b);os.replace(f+'.t',f)
  a=np.asarray(Image.open(f).convert('RGB'),dtype=np.float32);return a[...,0]*256+a[...,1]+a[...,2]/256-32768
def grid(la,lo,z,km):
  n=2**z;fx=(lo+180)/360*n;fy=(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
  r=km/(40075*math.cos(math.radians(la))/n);x0,x1,y0,y1=int(fx-r),int(fx+r),int(fy-r),int(fy+r)
  K=[(x,y) for y in range(y0,y1+1) for x in range(x0,x1+1)]
  with ThreadPoolExecutor(12) as e:T=list(e.map(lambda k:tile(z,*k),K))
  w=x1-x0+1;A=np.vstack([np.hstack(T[i:i+w]) for i in range(0,len(T),w)])
  m=40075016*math.cos(math.radians(la))/n/256
  B=np.max([np.roll(A,q,ax) for q in(4,-4) for ax in(0,1)],0);A=np.where(A>B+(200 if z>10 else 700),B,A) # losse pieken in de data weg
  return A,(fx-x0)*256,(fy-y0)*256,m
def smp(G,e,n):
  A,cx,cy,m=G;x=np.clip(cx+e/m-.5,0,A.shape[1]-2.01);y=np.clip(cy-n/m-.5,0,A.shape[0]-2.01)
  i=x.astype(int);j=y.astype(int);u=(x-i).astype(np.float32);v=(y-j).astype(np.float32)
  return (A[j,i]*(1-u)+A[j,i+1]*u)*(1-v)+(A[j+1,i]*(1-u)+A[j+1,i+1]*u)*v
hx=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],np.float32)
def mix(a,b,t):return a+(b-a)*t[...,None]
def top(t):
  b=(-1,)
  for x in t['L']:
    p=x['p'];g=x['g'];k=max(range(0,len(p),2),key=lambda i:p[i+1])
    if p[k+1]>b[0]:
      f=p[k]/p[-2] if p[-2] else 0;q=[(g[i],g[i+1]) for i in range(0,len(g),2)];d=[0]
      for a,c in zip(q,q[1:]):d.append(d[-1]+math.hypot(c[0]-a[0],(c[1]-a[1])*.69))
      j=min(range(len(q)),key=lambda i:abs(d[i]-f*d[-1]));b=(p[k+1],*q[j])
  return b
LK=[('4d86b8','f7d9b4','ffdcae','3f5f86'),('6f9fc4','fbe6cf','ffe9c9','4a6a8c'),('5a6fa6','f6b99a','ffc394','43517f'),('3f8bb5','d9edf0','fff3d6','466e88')]
def render(k,t,W=2000,HH=900,fov=62,naam=None):
  e0,la,lo=top(t);N=grid(la,lo,12,15);M=grid(la,lo,11,30);F=grid(la,lo,9,80)
  eye=max(e0,float(smp(M,np.array([0.]),np.array([0.]))[0]))+420
  dist=np.geomspace(900,76000,2000)
  def ray(az):
    s,c=np.sin(az)[:,None],np.cos(az)[:,None];E=s*dist;Nn=c*dist;h=np.empty(E.shape,np.float32)
    a=dist<14000;b=(dist>=14000)&(dist<28500);f=dist>=28500
    for G,q in((N,a),(M,b),(F,f)):h[:,q]=smp(G,E[:,q],Nn[:,q])
    return E,Nn,h,(h-eye-dist**2*.87/12742000)/dist
  az=np.radians(np.arange(0,360,1.));AN=ray(az)[3];hor=AN.max(1);nab=AN[:,dist<3500].max(1);best=max(range(0,360,4),key=lambda a:(lambda w,v:np.abs(np.diff(w)).mean()*7+min(w.max(),.16)*.8-max(0,w.max()-.17)*4-abs(w[:31].mean()-w[31:].mean())*2-np.clip(v-(w.max()-.21),0,1).mean()*9)(hor[[(a+i)%360 for i in range(-31,31)]],nab[[(a+i)%360 for i in range(-31,31)]]))
  z=math.radians(best);A=z+np.radians(np.linspace(-fov/2,fov/2,W));E,Nn,h,an=ray(A)
  cm=np.maximum.accumulate(an,1);sc=W/math.radians(fov)*1.45;hi=cm[:,-1].max();topy=HH*.30
  rows=hi-(np.arange(HH)-topy)/sc
  ix=np.stack([np.searchsorted(cm[c],rows) for c in range(W)],1);sky=ix>=len(dist);ix=np.minimum(ix,len(dist)-1);cc=np.arange(W)[None,:].repeat(HH,0)
  d=dist[ix];e=E[cc,ix];n=Nn[cc,ix];H=h[cc,ix]
  def nor(G,st):return (smp(G,e+st,n)-smp(G,e-st,n))/(2*st),(smp(G,e,n+st)-smp(G,e,n-st))/(2*st)
  gx,gy=nor(N,45);g2=nor(M,70);g3=nor(F,220);nr=d<14000;md=(d>=14000)&(d<28500)
  gx=np.where(nr,gx,np.where(md,g2[0],g3[0]));gy=np.where(nr,gy,np.where(md,g2[1],g3[1]))
  la_=z-1.15;L=np.array([math.sin(la_)*.86,math.cos(la_)*.86,.5]);q=np.sqrt(gx**2+gy**2+1);lam=np.clip((-gx*L[0]-gy*L[1]+L[2])/q,0,1);lit=np.clip((lam-.22)/.55,0,1);lit=lit*lit*(3-2*lit)
  sl=np.hypot(gx,gy);s0,s1,warm,shade=[hx(x) for x in LK[k%4]]
  gr=np.clip((H-1750)/500,0,1);sn=np.clip((H-2650)/350,0,1)*np.clip((1.25-sl)/.5,0,1)
  L1=mix(mix(np.broadcast_to(hx('93a45e'),(HH,W,3)),hx('c9ab87'),gr),hx('fff6ea'),sn);S1=mix(mix(np.broadcast_to(hx('2f5550'),(HH,W,3)),hx('566a80'),gr),hx('93b0d0'),sn)
  col=mix(S1,L1*.82+warm*.18,lit);hz=1-np.exp(-(d-3000)/26000);col=mix(col,(s0*.35+s1*.65)[None,None],np.clip(hz,0,.88))
  yy=np.clip(np.arange(HH)/(HH*.52),0,1)[:,None].repeat(W,1);sk=mix(np.broadcast_to(s0,(HH,W,3)),s1,yy**1.1)
  im=np.where(sky[...,None],sk,col);Image.fromarray(np.clip(im,0,255).astype(np.uint8)).resize((W*4//5,HH*4//5),Image.LANCZOS).save(f'{O}{naam or t["m"]}.webp',quality=80,method=4)
  print(t['n'],round(eye),round(la,3),round(lo,3),'richting',best,flush=True);return dict(m=t['m'],e=round(e0),az=best)
if __name__=='__main__':
  if sys.argv[1:]==['kop']:render(2,D['tours'][0],2900,1200,78,'kop');sys.exit()
  s=[int(x) for x in sys.argv[1:]]
  for k,t in enumerate(D['tours']):
    if not s or t['m'] in s:render(k,t)
