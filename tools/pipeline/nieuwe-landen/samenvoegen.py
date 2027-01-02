"""Stap 3: nieuwe hutten, routes, toppen, beklimmingen en parkeerplaatsen in één land achter de bestaande zetten.
  python3 -I samenvoegen.py <map van de site> <DE|SI>     (één keer per land, na elkaar)
Wat er al staat blijft zoals het is, met hetzelfde id. Snoeien zoals build_data3.py, hoogstens drie hutten per top zoals build_peaks.py."""
import json,glob,math,pickle,re,sys,collections,os
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import LineString,Point
from shapely.prepared import prep
S=sys.argv[1]+'/';W=f'/tmp/w/nl/{sys.argv[2]}/';REG={'DE':'Beieren','SI':'Slovenië','LI':'Liechtenstein'}
def lees(n): return json.load(open(S+n,encoding='utf-8'))
def schrijf(n,d): json.dump(d,open(S+n,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
N=pickle.load(open(W+'nieuw.pkl','rb'));LAND={k:prep(v.buffer(-.002)) for k,v in pickle.load(open(W+'land.pkl','rb')).items()}
H=lees('huts.json');R=lees('routes.json');C=lees('climbs.json');P=lees('peaks.json')
if {h['i'] for h in H}&set(N['huts']):sys.exit('deze hutten staan er al in')
NR=[];NC=[];DEM={}
for f in sorted(glob.glob(W+'r_*.pkl')):
    d=pickle.load(open(f,'rb'));NR+=d['routes'];DEM.update({h['i']:h['dem'] for h in d['huts']})
for f in sorted(glob.glob(W+'pr_*.pkl')):NC+=pickle.load(open(f,'rb'))['routes']
def num(s):
    m=re.match(r'\s*(\d+(?:[.,]\d+)?)',s or '');return float(m.group(1).replace(',','.')) if m else None
def web(u): return u if not u or u.startswith('http') else 'https://'+u
for h in N['huts'].values():
    t=h['t'];e=num(t.get('ele'));g=lambda *k:next((t[x] for x in k if t.get(x)),None)
    o=dict(i=h['i'],n=t['name'],la=round(h['la'],5),lo=round(h['lo'],5),e=int(e) if e and 300<e<4900 else DEM[h['i']],c=h['land'],r=REG[h['land']],k='b' if t.get('tourism')=='wilderness_hut' else None,
        w=web(g('website','contact:website','url')),bk=web(g('website:booking','reservation:website')),res=t.get('reservation'),ph=g('phone','contact:phone'),em=g('email','contact:email'),
        oh=t.get('opening_hours'),op=t.get('operator'),beds=g('beds','capacity:overnight','capacity'),wr=t.get('winter_room'),wp=t.get('wikipedia'))
    H.append({k:v for k,v in o.items() if v not in(None,'')})
def delta(x,tol=.00012):
    g=[];pa=pb=0
    for lo,la in LineString([(b,a) for a,b in x['g']]).simplify(tol).coords:
        a=round(la*1e5);b=round(lo*1e5);g+=[a-pa,b-pb];pa,pb=a,b
    return g
def prof(p,m):
    n=len(p);p=[p[round(k*(n-1)/(m-1))] for k in range(m)] if n>m else p;e=[];q=0
    for _,v in p:e.append(int(v)-q);q=int(v)
    return e
def kern(x): return dict(a=x['a'],b=x['b'],km=float(x['km']),up=int(x['up']),dn=int(x['dn']),tab=float(x['tab']),tba=float(x['tba']),T=x['T'],unk=float(x['unk']),gl=int(bool(x['gl'])),vf=int(bool(x['vf'])))
def langs(x): # loopt minstens een kwart van de lijn door het nieuwe land
    p=x['g'][::max(1,len(x['g'])//24)];return sum(any(v.contains(Point(b,a)) for v in LAND.values()) for a,b in p)*4>=len(p)
L=N['landen'];HM={h['i']:h for h in H};t={};staat=set()
for r in NR:
    q=float(min(r['tab'],r['tba']))
    for k in((r['a'],r['b']),(r['b'],r['a'])):t[k]=min(q,t.get(k,99))
for r in R:t[r['a'],r['b']]=t[r['b'],r['a']]=min(r['tab'],r['tba']);staat.add(tuple(sorted((r['a'],r['b']))))
adj=collections.defaultdict(set)
for a,b in t:adj[a].add(b)
rid=max(r['id'] for r in R)+1;oudR=len(R);tel=collections.Counter()
for x in NR:
    k=tuple(sorted((x['a'],x['b'])));q=min(x['tab'],x['tba'])
    if k in staat or not(L[x['a']] or L[x['b']] or langs(x)):continue
    if q>9 or any(max(t[x['a'],c],t[c,x['b']])<q*.85 for c in adj[x['a']]&adj[x['b']]):continue
    staat.add(k);R.append(dict(id=rid,**kern(x),g=delta(x),e=prof(x['p'],60)));rid+=1;tel.update(k)
per=collections.defaultdict(list);paar=set()
for c in C:
    if c.get('k') or c.get('x'):continue # skitocht of pad dat eerder stopt
    per[c['b']].append(c['tab']);paar.add((c['a'],c['b']))
nw=collections.defaultdict(dict)
for x in NC:
    if (x['a'],x['b']) not in paar and(L[x['a']] or N['plan'][x['b']]):nw[x['b']].setdefault(x['a'],x)
cid=max(c['id'] for c in C)+1;bekend={p['i'] for p in P};SH=collections.defaultdict(dict);oudC=len(C);oudP=len(P);zonder=0
def schijf(h):
    r=math.radians(h['la']);return f"{int((h['lo']+180)/360*256)}_{int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*256)}"
def top(p):
    bekend.add(p['i']);P.append({k:v for k,v in dict(i=p['i'],n=p['n'],e=p['e'],la=round(p['la'],5),lo=round(p['lo'],5),wp=p.get('wp')).items() if v})
for pid,xs in nw.items():
    for x in sorted(xs.values(),key=lambda x:x['tab']):
        if len(per[pid])>=3 and sum(q<=x['tab'] for q in per[pid])>=3:continue
        if pid not in bekend:top(N['peaks'][pid])
        per[pid].append(float(x['tab']));s=schijf(HM[x['a']]);C.append(dict(id=cid,**kern(x),s=s));SH[s][str(cid)]=[delta(x),prof(x['p'],40)];cid+=1
for p in N['peaks'].values(): # boven 2500 m ook zonder route op de kaart, zoals in de andere landen
    if p['e']>=2500 and p['i'] not in bekend:top(p);zonder+=1
for s,v in SH.items():schrijf(f'cg/{s}.json',{**(lees(f'cg/{s}.json') if os.path.exists(S+f'cg/{s}.json') else {}),**v})
schrijf('huts.json',H);schrijf('routes.json',R);schrijf('climbs.json',C);schrijf('peaks.json',P)
# parkeerplaatsen: bestaande blijven, nieuwe in dit land erbij (regels en opmaak van build_parking.py)
K=lees('parking.json');y=np.cumsum(np.array(K['d']).reshape(-1,2),axis=0)
A=[dict(la=a/1e5,lo=b/1e5,f=int(K['f'][i])%3,r=int(K['f'][i])//3,c=K['c'].get(str(i),0),n=K['n'].get(str(i),'')) for i,(a,b) in enumerate(y.tolist())]
M={p['i']:p for f in sorted(glob.glob('/tmp/w/data/park_*.json')) for p in json.load(open(f))}
M=[p for p in M.values() if not(p['o'] and p['o']<60 and not p['n'] and not p['c']) and any(v.contains(Point(p['lo'],p['la'])) for v in LAND.values())]
M.sort(key=lambda p:(not p['n'],-p['c'],-p['o']))
xy=lambda la,lo:np.column_stack([np.asarray(lo)*111320*math.cos(math.radians(46.5)),np.asarray(la)*110540])
nA=len(A);AL=A+M;X=xy([p['la'] for p in AL],[p['lo'] for p in AL]);weg=set()
for i,nb in enumerate(cKDTree(X).query_ball_point(X,40)):
    if i not in weg:weg.update(j for j in nb if j>i and j>=nA)
AL=[p for i,p in enumerate(AL) if i not in weg];la=[];lo=[]
for r in R[oudR:]:
    q=np.cumsum(np.array(r['g']).reshape(-1,2),axis=0)/1e5
    for a,b in zip(q,q[1:]):
        n=max(1,int(np.hypot(*(b-a))/.001));z=np.arange(n)/n;la.extend(a[0]+(b[0]-a[0])*z);lo.extend(a[1]+(b[1]-a[1])*z)
near=cKDTree(xy(la,lo)).query(xy([p['la'] for p in AL],[p['lo'] for p in AL]),distance_upper_bound=300)[0]<300
AL=[dict(p,r=int(bool(p.get('r') or k))) for p,k in zip(AL,near)];AL.sort(key=lambda p:(int(p['la']*20),p['lo']))
d=[];a=b=0;f='';c={};n={}
for i,p in enumerate(AL):
    u,v=round(p['la']*1e5),round(p['lo']*1e5);d+=[u-a,v-b];a,b=u,v;f+=str(p['f']+3*p['r'])
    if p['c']:c[i]=p['c']
    if p['n']:n[i]=p['n']
schrijf('parking.json',dict(d=d,f=f,c=c,n=n))
NH=list(N['huts'].values());z=[h for h in NH if not tel[h['i']]]
print(len(NH),'hutten',collections.Counter(h['land'] for h in NH),'waarvan zonder route',len(z));print(len(R)-oudR,'routes,',len(C)-oudC,'beklimmingen,',len(P)-oudP,'toppen waarvan',zonder,'zonder route,',len(AL)-nA,'parkeerplaatsen')
