"""Voegt nieuwe hutten met hun routes en beklimmingen toe aan huts.json, routes.json, climbs.json, peaks.json en cg/.
  python3 voegtoe.py <map van de site>      leest /tmp/w/nh/nieuw.json en r_*.pkl. Bestaande routes en id's blijven zoals ze zijn.
Een route valt weg als het via een andere hut bijna net zo snel is (zelfde regel als build_data3.py)."""
import json,glob,math,pickle,re,sys,collections
from shapely.geometry import LineString
S=sys.argv[1]+'/';W='/tmp/w/nh/'
def lees(n): return json.load(open(S+n,encoding='utf-8'))
def schrijf(n,d): json.dump(d,open(S+n,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
N=json.load(open(W+'nieuw.json'));H=lees('huts.json');R=lees('routes.json');C=lees('climbs.json');P=lees('peaks.json')
oud={h['i'] for h in H};N=[n for n in N if n['i'] not in oud];D={}
for f in glob.glob(W+'r_*.pkl'): D.update(pickle.load(open(f,'rb')))
def web(u): return u if not u or u.startswith('http') else 'https://'+u
for n in N:
    t=n['t'];o=dict(i=n['i'],n=n['n'],la=round(n['la'],5),lo=round(n['lo'],5),e=n['ele'] or D[n['i']]['dem'],c='AT',r=n['prov'],w=web(t.get('website') or t.get('contact:website')),
        ph=t.get('phone') or t.get('contact:phone'),em=t.get('email'),oh=t.get('opening_hours'),op=t.get('operator'),beds=t.get('beds') or t.get('capacity'),wp=t.get('wikipedia'))
    H.append({k:v for k,v in o.items() if v not in(None,'')})
def delta(x,tol=.00012):
    g=[];pa=pb=0
    for lo,la in LineString([(b,a) for a,b in x['g']]).simplify(tol).coords:
        a=round(la*1e5);b=round(lo*1e5);g+=[a-pa,b-pb];pa,pb=a,b
    return g
def prof(p,m):
    n=len(p);p=[p[round(k*(n-1)/(m-1))] for k in range(m)] if n>m else p;e=[];q=0
    for _,v in p: e.append(int(v)-q);q=int(v)
    return e
def kern(x): return dict(a=x['a'],b=x['b'],km=float(x['km']),up=int(x['up']),dn=int(x['dn']),tab=float(x['tab']),tba=float(x['tba']),T=x['T'],unk=float(x['unk']),gl=int(bool(x['gl'])),vf=int(bool(x['vf'])))
t={}
for r in R: t[r['a'],r['b']]=t[r['b'],r['a']]=min(r['tab'],r['tba'])
for d in D.values():
    for a,b,q in d['hulp']: t.setdefault((a,b),q);t.setdefault((b,a),q)
    for r in d['R']: t[r['a'],r['b']]=t[r['b'],r['a']]=float(min(r['tab'],r['tba']))
adj=collections.defaultdict(set)
for a,b in t: adj[a].add(b)
rid=max(r['id'] for r in R)+1;gezien=set();tel={}
for n in N:
    for x in D[n['i']]['R']:
        k=tuple(sorted((x['a'],x['b'])));q=min(x['tab'],x['tba'])
        if k in gezien or q>9 or any(max(t[x['a'],c],t[c,x['b']])<q*.85 for c in adj[x['a']]&adj[x['b']]): continue
        gezien.add(k);R.append(dict(id=rid,**kern(x),g=delta(x),e=prof(x['p'],60)));rid+=1
        for i in k: tel[i]=tel.get(i,0)+1
# beklimmingen: per top hoogstens de drie snelste hutten; wat er al stond blijft staan
per=collections.defaultdict(list)
for c in C: per[c['b']].append(c['tab'])
nieuw=collections.defaultdict(list);TOP={}
for n in N:
    for p,x in D[n['i']]['T']: nieuw[p['i']].append(x);TOP[p['i']]=p
cid=max(c['id'] for c in C)+1;bekend={p['i'] for p in P};SH=collections.defaultdict(dict);HH={h['i']:h for h in H};nt=0;tc={}
def schijf(h):
    r=math.radians(h['la']);return f"{int((h['lo']+180)/360*256)}_{int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*256)}"
for pid,xs in nieuw.items():
    for x in sorted(xs,key=lambda x:x['tab']):
        if sum(q<=x['tab'] for q in per[pid])>=3: continue
        per[pid].append(float(x['tab']));s=schijf(HH[x['a']]);C.append(dict(id=cid,**kern(x),s=s));SH[s][str(cid)]=[delta(x),prof(x['p'],40)];cid+=1;tc[x['a']]=tc.get(x['a'],0)+1
        if pid not in bekend:
            bekend.add(pid);p=TOP[pid];P.append({k:v for k,v in dict(i=pid,n=p['n'],e=p['e'],la=round(p['la'],5),lo=round(p['lo'],5),wp=p['wp']).items() if v});nt+=1
for s,v in SH.items():
    try: o=lees(f'cg/{s}.json')
    except FileNotFoundError: o={}
    schrijf(f'cg/{s}.json',{**o,**v})
schrijf('huts.json',H);schrijf('routes.json',R);schrijf('climbs.json',C);schrijf('peaks.json',P)
print(len(N),'hutten',len(gezien),'routes',sum(tc.values()),'beklimmingen',nt,'nieuwe toppen')
for n in N: print(' ',n['n'],tel.get(n['i'],0),'routes',tc.get(n['i'],0),'beklimmingen')
