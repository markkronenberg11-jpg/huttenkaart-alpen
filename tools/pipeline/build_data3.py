# Merge tile routes, prune, and write compact huts.json / routes.json for the whole-Alps site
import pickle, json, os, re, zlib, glob, collections, subprocess, sys
from shapely.geometry import LineString
OUT=sys_out='/tmp/w/site2'
FILES={'tirol':('AT','Tirol'),'salzburg':('AT','Salzburg'),'karnten':('AT','Karinthië'),'steiermark':('AT','Stiermarken'),'vorarlberg':('AT','Vorarlberg'),
 'oberosterreich':('AT','Opper-Oostenrijk'),'niederosterreich':('AT','Neder-Oostenrijk'),'switzerland':('CH','Zwitserland'),'piemonte':('IT','Piëmont'),
 'valle_aosta':('IT',"Valle d'Aosta"),'lombardia':('IT','Lombardije'),'trentino_alto_adige':('IT','Trentino-Zuid-Tirol'),'veneto':('IT','Veneto'),
 'friuli_venezia_giulia':('IT','Friuli-Venezia Giulia'),'rhone_alpes':('FR','Auvergne-Rhône-Alpes'),'provence_alpes_cote_d_azur':('FR',"Provence-Alpes-Côte d'Azur")}
src={}
for n in FILES:
    d=pickle.load(open(f'/tmp/w/data/ax_{n}.pkl','rb'))
    for h in d['huts']: src.setdefault(h['i'],n)
    del d
HU={};R=[]
for f in sorted(glob.glob('/tmp/w/tiles/r_*.pkl')):
    d=pickle.load(open(f,'rb'))
    for h in d['huts']: HU.setdefault(h['i'],h)
    R+=d['routes']
seen=set();R2=[]
for r in R:
    k=tuple(sorted((r['a'],r['b'])))
    if k in seen: continue
    seen.add(k);R2.append(r)
R=R2
t={}
for r in R: t[(r['a'],r['b'])]=t[(r['b'],r['a'])]=min(r['tab'],r['tba'])
adj=collections.defaultdict(set)
for r in R: adj[r['a']].add(r['b']); adj[r['b']].add(r['a'])
keep=[r for r in R if min(r['tab'],r['tba'])<=9 and not any(max(t[(r['a'],c)],t[(c,r['b'])])<min(r['tab'],r['tba'])*0.85 for c in adj[r['a']]&adj[r['b']])]
print('routes',len(R),'kept',len(keep),collections.Counter(r['T'] for r in keep))
ph=json.load(open('/tmp/w/data/photos_alps.json' if os.path.exists('/tmp/w/data/photos_alps.json') else '/tmp/w/data/photos.json'))
def num(s):
    m=re.match(r'\s*(\d+(?:[.,]\d+)?)',s or ''); return float(m.group(1).replace(',','.')) if m else None
H=[]
for h in HU.values():
    t_=h['t']; c,reg=FILES.get(src.get(h['i']),('AT','Alpen'))
    e=num(t_.get('ele')); ele=int(e) if e and 300<e<4900 else h['dem']
    web=t_.get('website') or t_.get('contact:website') or t_.get('url')
    if web and not web.startswith('http'): web='https://'+web
    book=t_.get('website:booking') or t_.get('reservation:website')
    if book and not book.startswith('http'): book='https://'+book
    o=dict(i=h['i'],n=t_['name'],la=round(h['la'],5),lo=round(h['lo'],5),e=ele,c=c,r=reg,k='b' if t_.get('tourism')=='wilderness_hut' else None,
        w=web,bk=book,res=t_.get('reservation'),ph=t_.get('phone') or t_.get('contact:phone'),em=t_.get('email') or t_.get('contact:email'),
        oh=t_.get('opening_hours'),op=t_.get('operator'),beds=t_.get('beds') or t_.get('capacity:overnight') or t_.get('capacity'),
        wr=t_.get('winter_room'),wp=t_.get('wikipedia'))
    if h['i'] in ph and os.path.exists(f"/tmp/w/pages/img/{h['i']}.jpg"):
        p=ph[h['i']]; o['img']=1; o['ic']=(p['artist'] or 'Wikimedia Commons')+(' · '+p['lic'] if p['lic'] else ''); o['iu']=p['page']
    H.append({k:v for k,v in o.items() if v not in(None,'')})
def enc(x,i):
    g=[(b,a) for a,b in x['g']]; co=LineString(g).simplify(0.00012).coords
    gg=[];pa=pb=0
    for lo,la in co:
        a=round(la*1e5);b=round(lo*1e5);gg+=[a-pa,b-pb];pa,pb=a,b
    pp=x['p']; n=len(pp); pp=[pp[round(k*(n-1)/59)] for k in range(60)] if n>60 else pp
    e=[];pe=0
    for _,v in pp: v=int(v); e.append(v-pe); pe=v
    return dict(id=i,a=x['a'],b=x['b'],km=x['km'],up=x['up'],dn=x['dn'],tab=x['tab'],tba=x['tba'],T=x['T'],unk=x['unk'],gl=1 if x['gl'] else 0,vf=1 if x['vf'] else 0,g=gg,e=e)
RR=[enc(x,i) for i,x in enumerate(keep)]
json.dump(H,open(f'{OUT}/huts.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(RR,open(f'{OUT}/routes.json','w'),separators=(',',':'))
subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','correcties.py'),OUT],check=True) # hutten bij een grens: juiste land
print(len(H),'huts',collections.Counter(h['c'] for h in H),sum(h.get('k')=='b' for h in H),'bivak',sum('img' in h for h in H),'img',sum('w' in h for h in H),'web')
print({f:os.path.getsize(f'{OUT}/{f}') for f in('huts.json','routes.json')})
