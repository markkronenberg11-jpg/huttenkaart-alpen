import json,re,math,io,os,urllib.request
from concurrent.futures import ThreadPoolExecutor as TP
from PIL import Image
O=json.load(open('osm.json'));H=json.load(open('/home/user/huttenkaart-alpen/huts.json'))
d=lambda a,b,c,e:math.hypot((a-c)*111200,(b-e)*111200*.68)
RX=re.compile(r'hütte|hutte|schutzhaus|tauernhaus|jochhaus|alpenhaus|berghaus|berggast|berghotel|almhaus|naturfreunde|alpengast|schihaus|skihaus|biwak|bergheim|alm\b|haus$',re.I)
L=[x for x in O if x['t'].get('tourism') in('hotel','guest_house','hostel','chalet') and RX.search(x['t']['name'])]
from collections import defaultdict
G=defaultdict(list);HG=defaultdict(list)
for x in O:G[int(x['la']*100),int(x['lo']*100)].append(x)
for h in H:HG[int(h['la']*100),int(h['lo']*100)].append(h)
def near(D,x,r):return [y for i in(-1,0,1) for j in(-1,0,1) for y in D[int(x['la']*100)+i,int(x['lo']*100)+j] if d(x['la'],x['lo'],y['la'],y['lo'])<r]
R=[]
for x in L:
    if near(HG,x,150):continue
    x['bu']=len({y['t']['name'] for y in near(G,x,500)})-1
    if x['bu']<=5:R.append(x)
Z=11;os.makedirs('dem',exist_ok=True)
def px(x):
    n=2**Z*256;return (x['lo']+180)/360*n,(1-math.asinh(math.tan(math.radians(x['la'])))/math.pi)/2*n
def tile(t):
    p='dem/%d_%d.png'%t
    if not os.path.exists(p):open(p,'wb').write(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{t[0]}/{t[1]}.png',timeout=20).read())
    return t,Image.open(p).convert('RGB').load()
T=dict(TP(12).map(tile,{(int(px(x)[0]//256),int(px(x)[1]//256)) for x in R}))
for x in R:
    a,b=px(x);r,g,bb=T[int(a//256),int(b//256)][int(a%256),int(b%256)];x['hm']=round(r*256+g+bb/256-32768)
R=[x for x in R if x['hm']>=1100];R.sort(key=lambda x:-x['hm']);json.dump(R,open('kand.json','w'),ensure_ascii=False);print(len(L),len(R))
for x in R:
    t=x['t'];print(x['i'],x['hm'],t['name'],t['tourism'],x['bu'],t.get('operator',''),(t.get('website') or t.get('contact:website') or '')[:50],'WD' if 'wikidata' in t else '')
