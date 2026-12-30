# Voegt de uitvoer van parking_extract.py samen tot parking.json. Draaien vanuit de hoofdmap:
# python3 tools/pipeline/build_parking.py /tmp/w/data/park_*.json
# parking.json: d = [dlat,dlon,...] (delta-gecodeerd, x 1e5), f = per plek een cijfer: kosten (0 onbekend, 1 betaald, 2 gratis)
# + 3 als de plek binnen 300 m van een huttenroute ligt; c = {nr: aantal plekken}, n = {nr: naam}.
import json,math,sys
import numpy as np
from scipy.spatial import cKDTree
A={p['i']:p for f in sys.argv[1:] for p in json.load(open(f))}
A=[p for p in A.values() if not(p['o'] and p['o']<60 and not p['n'] and not p['c'])] # een paar vakken bij een huis: weg
xy=lambda la,lo:np.column_stack([np.asarray(lo)*111320*math.cos(math.radians(46.5)),np.asarray(la)*110540])
# dubbele: binnen 40 m blijft de beste over (naam, dan aantal plekken, dan grootte)
A.sort(key=lambda p:(not p['n'],-p['c'],-p['o']))
X=xy([p['la'] for p in A],[p['lo'] for p in A]);weg=set()
for i,nb in enumerate(cKDTree(X).query_ball_point(X,40)):
    if i in weg:continue
    for j in nb:
        if j>i:weg.add(j);A[i]['f']=A[i]['f'] or A[j]['f']
A=[p for i,p in enumerate(A) if i not in weg]
la=[];lo=[]
for r in json.load(open('routes.json')):
    y=np.cumsum(np.array(r['g']).reshape(-1,2),axis=0)/1e5
    for a,b in zip(y,y[1:]): # tussenpunten, zodat lange rechte stukken ook meetellen
        n=max(1,int(np.hypot(*(b-a))/.001));t=np.arange(n)/n;la.extend(a[0]+(b[0]-a[0])*t);lo.extend(a[1]+(b[1]-a[1])*t)
near=cKDTree(xy(la,lo)).query(xy([p['la'] for p in A],[p['lo'] for p in A]),distance_upper_bound=300)[0]<300
for p,k in zip(A,near):p['r']=int(k)
A.sort(key=lambda p:(int(p['la']*20),p['lo']))
d=[];a=b=0;f='';c={};n={}
for i,p in enumerate(A):
    y,x=round(p['la']*1e5),round(p['lo']*1e5);d+=[y-a,x-b];a,b=y,x;f+=str(p['f']+3*p['r'])
    if p['c']:c[i]=p['c']
    if p['n']:n[i]=p['n']
json.dump(dict(d=d,f=f,c=c,n=n),open('parking.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(A),'plekken, bij een route',sum(near))
