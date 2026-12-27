import pickle, json, glob, collections, os
from shapely.geometry import LineString
H={h['i'] for h in json.load(open('/tmp/w/site2/huts.json'))}
P={p['i']:p for p in pickle.load(open('/tmp/w/data/peaks.pkl','rb'))}
R={}
for f in glob.glob('/tmp/w/tiles/pr_*.pkl'):
    for r in pickle.load(open(f,'rb'))['routes']:
        if r['a'] in H: R.setdefault((r['a'],r['b']),r)
by=collections.defaultdict(list)
for r in R.values(): by[r['b']].append(r)
keep=[]
for pid,rs in by.items():
    rs.sort(key=lambda r:r['tab']); keep+=rs[:3]
def enc(x,i):
    co=LineString([(b,a) for a,b in x['g']]).simplify(0.00012).coords
    gg=[];pa=pb=0
    for lo,la in co:
        a=round(la*1e5);b=round(lo*1e5);gg+=[a-pa,b-pb];pa,pb=a,b
    pp=x['p']; n=len(pp); pp=[pp[round(k*(n-1)/39)] for k in range(40)] if n>40 else pp
    e=[];pe=0
    for _,v in pp: v=int(v); e.append(v-pe); pe=v
    return dict(id=1000000+i,a=x['a'],b=x['b'],km=x['km'],up=x['up'],dn=x['dn'],tab=x['tab'],tba=x['tba'],T=x['T'],unk=x['unk'],gl=1 if x['gl'] else 0,vf=1 if x['vf'] else 0,g=gg,e=e)
import math
H2={h['i']:h for h in json.load(open('/tmp/w/site2/huts.json'))}
def sk(h):
    x=int((h['lo']+180)/360*256); r=math.radians(h['la']); y=int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*256); return f'{x}_{y}'
C=[enc(x,i) for i,x in enumerate(keep)]
import shutil; shutil.rmtree('/tmp/w/site2/cg',ignore_errors=True); os.makedirs('/tmp/w/site2/cg')
SH=collections.defaultdict(dict)
for c in C:
    c['s']=sk(H2[c['a']]); SH[c['s']][c['id']]=[c.pop('g'),c.pop('e')]
for k,v in SH.items(): json.dump(v,open(f'/tmp/w/site2/cg/{k}.json','w'),separators=(',',':'))
print('shards',len(SH),max(os.path.getsize(f'/tmp/w/site2/cg/{k}.json') for k in SH))
PK=[]
for pid in by:
    p=P[pid]; o=dict(i=pid,n=p['n'],e=p['e'],la=round(p['la'],5),lo=round(p['lo'],5))
    if p.get('wp'): o['wp']=p['wp']
    PK.append(o)
json.dump(PK,open('/tmp/w/site2/peaks.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(C,open('/tmp/w/site2/climbs.json','w'),separators=(',',':'))
print(len(PK),'peaks',len(C),'climbs',collections.Counter(c['T'] for c in C),{f:os.path.getsize('/tmp/w/site2/'+f) for f in('peaks.json','climbs.json')})
