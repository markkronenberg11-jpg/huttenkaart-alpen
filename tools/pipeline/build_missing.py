# Voegt de toppen uit missing_route.py toe aan peaks.json, climbs.json en cg/. Draaien vanuit de hoofdmap, één keer per nieuwe lijst:
# python3 tools/pipeline/build_missing.py <toppen.json> <routes.json> [ski.json combi.json]
import json,sys,math,os,collections
from shapely.geometry import LineString
P={p['i']:p for p in json.load(open(sys.argv[1]))};R=json.load(open(sys.argv[2]))
PK=json.load(open('peaks.json'));C=json.load(open('climbs.json'));H={h['i']:h for h in json.load(open('huts.json'))}
if {p['i'] for p in PK}&set(P):sys.exit('deze toppen staan al in peaks.json')
by=collections.defaultdict(list)
for r in R:by[r['b']].append(r)
keep=[]
for rs in by.values():
    if any(not r['x'] for r in rs):rs=[r for r in rs if not r['x']] # ligt er een pad tot de top, dan geen stippellijn
    nm=set();rs.sort(key=lambda r:(r['tab'],r['a']));o=[]
    for r in rs:
        n=H[r['a']]['n']
        if n not in nm:nm.add(n);o.append(r)
    keep+=o[:2 if o[0]['x'] else 3] # minder bij een stippellijn: climbs.json laadt bij de start
# skitochten: k = ski-moeilijkheid, u = nummers voor de SAC-link, j = punt in de lijn waar de skilijn begint, ks = meters skilijn, a leeg = begint niet bij een hut
SKI=[]
if len(sys.argv)>4:
    heel=json.load(open(sys.argv[3]));mix=json.load(open(sys.argv[4]));ok={r['b'] for r in R if not r['x']};mb=collections.defaultdict(list)
    for r in sorted(mix,key=lambda r:(r['tab'],r['a'])):
        if r['b'] not in ok and H[r['a']]['n'] not in {H[o['a']]['n'] for o in mb[r['b']]} and len(mb[r['b']])<3:mb[r['b']].append(r)
    # de hele skitocht alleen vanaf een hut zonder pad naar de skilijn, of als geen enkele hut kan
    for b in {r['b'] for r in heel}|set(mb):
        m=mb[b];nm={H[r['a']]['n'] for r in m};h=[dict(r,j=0,ks=round(r['km']*1000)) for r in heel if r['b']==b and (H[r['a']]['n'] not in nm if r['a'] else not m)];SKI+=m+h[:max(0,3-len(m))]
    wel={(r['a'],r['b']) for r in SKI};keep=[r for r in keep if not r['x'] or (r['a'],r['b']) not in wel];keep+=SKI
def enc(x,i):
    g=x['g'];pad=g[:-1] if x['x'] and len(g)>2 else g # het punt waar het pad ophoudt moet blijven staan
    if x.get('j'):
        A_=[(b,a) for a,b in g[:x['j']+1]];B_=[(b,a) for a,b in g[x['j']:]];s1=list(LineString(A_).simplify(.00012).coords);s2=list(LineString(B_).simplify(.0001).coords) if len(B_)>1 else [];x['j']=len(s1)-1;co=s1+s2[1:]
    else:co=list(LineString([(b,a) for a,b in pad]).simplify(.00012).coords)+([tuple(g[-1][::-1])] if pad is not g else [])
    G=[];pa=pb=0
    for lo,la in co:
        a=round(la*1e5);b=round(lo*1e5);G+=[a-pa,b-pb];pa,pb=a,b
    pp=x['p'];n=len(pp);pp=[pp[round(k*(n-1)/39)] for k in range(40)] if n>40 else pp
    e=[];pe=0
    for _,v in pp:e.append(int(v)-pe);pe=int(v)
    o={k:x[k] for k in('a','b','km','up','dn','tab','tba','T','unk','gl','vf')}
    if x['x']:o['x']=x['x']
    if x.get('k'):o['k']=x['k'];o['u']=x['u'];o['j']=x['j'];o['ks']=x['ks']
    return dict(id=i,**o),G,e
def shard(h):
    r=math.radians(h['la']);return f"{int((h['lo']+180)/360*256)}_{int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*256)}"
nid=max(c['id'] for c in C)+1;SH=collections.defaultdict(dict)
for i,x in enumerate(keep):
    c,g,e=enc(x,nid+i);c['s']=shard(H[c['a']] if c['a'] else {'la':x['g'][0][0],'lo':x['g'][0][1]});SH[c['s']][c['id']]=[g,e];C.append(c)
for k,v in SH.items():
    f=f'cg/{k}.json';d=json.load(open(f)) if os.path.exists(f) else {};d.update(v);json.dump(d,open(f,'w'),separators=(',',':'))
for p in P.values():
    o={k:p[k] for k in('i','n','e','la','lo')}
    if p.get('wp'):o['wp']=p['wp']
    PK.append(o)
json.dump(PK,open('peaks.json','w'),ensure_ascii=False,separators=(',',':'));json.dump(C,open('climbs.json','w'),separators=(',',':'))
b=collections.Counter('pad tot de top' if not by[i] or not min(r['x'] for r in by[i]) else 'stippellijn' for i in list(by))
print(len(P),'toppen erbij,',len(keep),'klimmen;',dict(b),'; zonder route',len(set(P)-set(by)-{r['b'] for r in SKI}),'; skitochten',len(SKI),'waarvan eerst pad',sum(r['j']>0 for r in SKI),'; toppen plannen met skilijn',len({r['b'] for r in SKI if r['a']}),'van',len({r['b'] for r in SKI}))
