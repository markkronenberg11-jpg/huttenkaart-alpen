import json,glob,math,re,sys
sys.path.insert(0,'/home/user/huttenkaart-alpen/tools/pipeline')
from alps_poly import PALPS
from shapely.geometry import Point
H=json.load(open('/home/user/huttenkaart-alpen/huts.json'));ids={h['i'] for h in H}
from collections import defaultdict
G=defaultdict(list)
for h in H:G[int(h['la']*50),int(h['lo']*50)].append(h)
def d(a,b,c,e):return math.hypot((a-c)*111200,(b-e)*111200*math.cos(math.radians(a)))
def nb(la,lo):
    m=[(d(la,lo,h['la'],h['lo']),h['n']) for i in(-1,0,1) for j in(-1,0,1) for h in G[int(la*50)+i,int(lo*50)+j]]
    return min(m,default=(9999,''))
O={}
for f in ('tirol','salzburg','karnten','steiermark','vorarlberg','oberosterreich','niederosterreich'):
    for x in json.load(open(f+'.json')):O[x['i']]=x
O=[x for x in O.values() if PALPS.contains(Point(x['lo'],x['la']))]
k=lambda s:re.sub(r'(schutzhaus|haus|huette|hutte|berggasthof|alpengasthof|gasthof|berghotel|hotel|alpenhotel|dr|prof|neue|der|naturfreunde)','',re.sub('[^a-z]','',s.lower().replace('ü','u').replace('ö','o').replace('ä','a').replace('ß','ss').replace('é','e')))
json.dump(O,open('osm.json','w'),ensure_ascii=False)
print('in alpen',len(O),'alpine_hut nieuw',[(x['i'],x['t']['name'],nb(x['la'],x['lo'])) for x in O if x['t'].get('tourism') in('alpine_hut','wilderness_hut') and x['i'] not in ids])
W=json.load(open('wd.json'));print('\n== WD')
def os_nb(la,lo,r):return sorted((round(d(la,lo,x['la'],x['lo'])),x['i'],x['t']['name'],x['t'].get('tourism') or x['t'].get('amenity')) for x in O if abs(x['la']-la)<.01 and abs(x['lo']-lo)<.015 and d(la,lo,x['la'],x['lo'])<r)
def zelfde(n,la,lo,r=3000):
    return [h['n'] for h in H if abs(h['la']-la)<.03 and abs(h['lo']-lo)<.04 and k(h['n'])[:6] and k(h['n'])[:6]==k(n)[:6]]
wd=[]
for q,w in W.items():
    if not PALPS.contains(Point(w['lo'],w['la'])):continue
    a=nb(w['la'],w['lo'])
    if a[0]>250 and not zelfde(w['n'],w['la'],w['lo']):wd.append((q,w['n'],w['e'],round(w['la'],4),round(w['lo'],4),(round(a[0]),a[1]),os_nb(w['la'],w['lo'],300)[:3]))
print(len(wd));[print(*x) for x in wd]
A=json.load(open('/tmp/w/oeav.json'));N={k(h['n']) for h in H if h['c'] in('AT','DE','IT','CH')};print('\n== AV')
for i,v in A.items():
    if k(v[0]) not in N and not any(len(k(v[0]))>4 and (k(v[0]) in n or (len(n)>4 and n in k(v[0]))) for n in N):print(i,v[0],v[1],v[2],v[5],[(x['i'],x['t']['name'],x['t'].get('tourism') or x['t'].get('amenity')) for x in O if k(x['t']['name'])==k(v[0])][:3])
