# Maakt schets/data.json, kaart/ en foto/ uit de sitedata en de uitvoer van cap.js. Draaien vanuit de hoofdmap.
import json,re,os,sys,math
from PIL import Image
B='./';O='schets/';W='/tmp/w/schets/';os.makedirs(O+'kaart',exist_ok=True);os.makedirs(O+'foto',exist_ok=True)
H={h['i']:h for h in json.load(open(B+'huts.json'))};R=json.load(open(B+'routes.json'));P=json.load(open(B+'prices.json'));E=json.load(open(B+'est.json'))
T=json.load(open(W+'tours.json'))
bb={0:[10.939901691930032,46.940506614806,11.493705973779754,47.19198931274951],1:[11.586461663246638,46.958581497489234,12.052522301674372,47.17022726302986],2:[12.268353234476706,47.04110528198663,12.491846765519085,47.142545283257505],3:[10.158956767057816,47.098214501934734,10.52404617613584,47.2636449575902],4:[10.684090968228986,46.74290334960256,11.026899031768608,46.89928735361559],5:[12.641185581123779,47.01259901620253,12.808504418874179,47.08860103753341],6:[11.323929199454824,46.087907458455334,12.871849519261957,46.798976718190886],7:[7.2408096432500315,45.98822999433884,7.498080356749256,46.107270566462205],8:[9.696622916262868,46.9856822448624,9.948897083739524,47.10029024664911]}
for f in ('A','B','C','C2'):
  try:
    for k,v in json.load(open(W+f'cap{f}.json')).items(): bb['ov' if k=='ov' else int(k)]=v
  except FileNotFoundError: pass
def rd(p,tol):# Douglas-Peucker
  if len(p)<3:return p
  k=math.cos(math.radians(p[0][0]));keep=[False]*len(p);keep[0]=keep[-1]=True;st=[(0,len(p)-1)]
  while st:
    a,b=st.pop();ax,ay=p[a][1]*k,p[a][0];dx,dy=p[b][1]*k-ax,p[b][0]-ay;L=math.hypot(dx,dy);m=0;mi=0
    for i in range(a+1,b):
      x,y=p[i][1]*k-ax,p[i][0]-ay;d=abs(x*dy-y*dx)/L if L>1e-9 else math.hypot(x,y)
      if d>m:m,mi=d,i
    if m>tol:keep[mi]=True;st+=[(a,mi),(mi,b)]
  return [q for q,z in zip(p,keep) if z]
flat=lambda p:[v for q in p for v in(round(q[0],4),round(q[1],4))]
def dec(r):
  g=[];a=b=0
  for i in range(0,len(r['g']),2):a+=r['g'][i];b+=r['g'][i+1];g.append([a/1e5,b/1e5])
  return g
# alleen eenduidig af te lezen prijzen: [lid, niet-lid]
PL={'w84547654':(16.5,40.5),'w149548194':(18,38),'n7884886401':(18,38),'w124262161':(14,26),'w297173189':(14,26),'w111825720':(32,32)}
AV=re.compile(r'Alpenverein|DAV|ÖAV|OeAV|AVS',re.I)
def price(h):
  c='CHF' if h['c']=='CH' else 'EUR';i=h['i'];o=h.get('op','') or ''
  if i in PL:return ['p',c,PL[i][0],PL[i][0],PL[i][1],PL[i][1]]
  if re.search(r'\bCAI\b|Club Alpino Italiano|\bSAT\b|Alpinisti Tridentini',o,re.I):return ['r',c,24,31,30,39]
  if re.search(r'\bSAC\b|\bCAS\b|Schweizer Alpen|Club Alpin Suisse',o,re.I):return ['r',c,25,50,25,50]
  if AV.search(o) and not re.search('ÖTK|Touristenklub|Naturfreunde',o,re.I):return ['r',c,15,15,27,27]
  e=(E['r'].get(h['r'])or{}).get('lager') or (E['c'].get(h['c'])or{}).get('lager')
  return ['s',c,e[0],e[1],e[0],e[1]] if e else None
SG=json.load(open(W+'stukken.json')) if os.path.exists(W+'stukken.json') else None # uit stukken.js
use=set();tours=[]
for i,t in enumerate(T):
  if i not in bb: print('geen kaart',i);continue
  L=[]
  for n,x in enumerate(t['L']):
    use|={x['a'],x['b']};p=x['p'];s=max(1,len(p)//40);pp=p[::s]
    if pp[-1]!=p[-1]:pp.append(p[-1])
    L.append(dict(a=x['a'],b=x['b'],km=round(x['km'],1),up=round(x['up']),dn=round(x['dn']),t=round(x['t'],2),T=x['T'],gl=x['gl'],vf=x['vf'],g=flat(rd(x['g'],.00015)),p=[v for q in pp for v in(round(q[0],2),round(q[1]))],s=SG['t'][i][n] if SG else [x['T'],round(x['km'],2)]))
  tours.append(dict(id=re.sub(r'[^a-z0-9]+','-',t['n'].lower().replace('ö','o').replace('ä','a')).strip('-'),n=t['n'],d=t['d'],cl=t['cl'],m=i,k=t['t'],L=L))
  Image.open(W+f'd{i}.png').convert('RGB').save(O+f'kaart/{i}.webp',quality=72,method=4)
Image.open(W+'ov.png').convert('RGB').save(O+'kaart/alpen.webp',quality=74,method=4)
inb=lambda la,lo:any(k!='ov' and b[0]<lo<b[2] and b[1]<la<b[3] for k,b in bb.items())
rs=[]
for r in R:
  a,b=H[r['a']],H[r['b']]
  if inb(a['la'],a['lo']) and inb(b['la'],b['lo']) and a.get('k')!='b' and b.get('k')!='b':
    use|={r['a'],r['b']};g=dec(r);e=0;p=[]
    for v in r['e']:e+=v;p.append(e)
    n=len(p);st=max(1,n//16);ix=list(range(0,n,st));ix+=[] if ix[-1]==n-1 else [n-1]
    pr=[v for j in ix for v in(round(r['km']*j/max(1,n-1),2),p[j])]
    rs.append(dict(a=r['a'],b=r['b'],km=round(r['km'],1),up=r['up'],dn=r['dn'],t=r['tab'],u=r['tba'],T=r['T'],gl=1 if r['gl'] else 0,vf=1 if r['vf'] else 0,g=flat(rd(g,.0004)),p=pr,s=SG['r'].get(r['a']+r['b']) if SG else [r['T'],r['km']]))
huts={}
for i in use:
  h=H[i];o=dict(n=h['n'],la=round(h['la'],5),lo=round(h['lo'],5),e=h['e'],c=h['c'],r=h['r'],p=price(h))
  for k in('beds','oh','w','bk','ph','em','op','wr'):
    if h.get(k):o[k]=h[k]
  if i in P:o['pu']=P[i]['u']
  huts[i]=o
tid={x[k] for t in T for x in t['L'] for k in 'ab'}
ph={}
for t in tours:
  for x in t['L']:
    for i in(x['a'],x['b']):
      h=H[i]
      if h.get('img') is not None and i not in ph and os.path.exists(B+f'img/{i}.jpg'):
        im=Image.open(B+f'img/{i}.jpg').convert('RGB');im.thumbnail((900,900));im.save(O+f'foto/{i}.webp',quality=74);ph[i]=1;huts[i]['ic']=h.get('ic');huts[i]['iu']=h.get('iu');huts[i]['f']=1
dots=[v for h in H.values() if h.get('k')!='b' and h['i'] not in use for v in(round(h['la'],3),round(h['lo'],3))]
json.dump(dict(bb={str(k):[round(x,6) for x in v] for k,v in bb.items()},tours=tours,huts=huts,routes=rs,dots=dots),open(O+'data.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(tours),len(rs),len(huts),len(ph),os.path.getsize(O+'data.json'))
