import pickle, json, os, re
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
d=pickle.load(open('/tmp/w/data/ext.pkl','rb')); r=pickle.load(open('/tmp/w/data/routes.pkl','rb'))
keep=pickle.load(open('/tmp/w/data/keep.pkl','rb'))
B=unary_union([Polygon(x) for x in d['bound']])
ph=json.load(open('/tmp/w/data/photos.json')) if os.path.exists('/tmp/w/data/photos.json') else {}
def num(s):
    m=re.match(r'\s*(\d+(?:[.,]\d+)?)',s or ''); return float(m.group(1).replace(',','.')) if m else None
used=set()
for x in keep: used.add(x['a']); used.add(x['b'])
H=[]
for h in r['huts']:
    t=h['t']; inside=B.contains(Point(h['lo'],h['la']))
    c=(t.get('addr:country') or '').upper()
    if inside: c='AT'; reg='Tirol'
    else:
        if c not in('AT','DE','IT','CH'):
            la,lo=h['la'],h['lo']
            if la>47.4 and lo<12.8: c='DE'
            elif lo<10.47 and la<47.0: c='CH'
            elif la<47.15 and lo<12.75: c='IT'
            else: c='AT'
        reg={'AT':'Oostenrijk (buiten Tirol)','DE':'Duitsland','IT':'Italië','CH':'Zwitserland'}[c]
    e=num(t.get('ele')); ele=int(e) if e and 300<e<4000 else h['dem']
    web=t.get('website') or t.get('contact:website') or t.get('url')
    if web and not web.startswith('http'): web='https://'+web
    book=t.get('website:booking') or t.get('reservation:website')
    if book and not book.startswith('http'): book='https://'+book
    o=dict(i=h['i'],n=t['name'],la=round(h['la'],5),lo=round(h['lo'],5),e=ele,c=c,r=reg,
        w=web,bk=book,res=t.get('reservation'),ph=t.get('phone') or t.get('contact:phone'),em=t.get('email') or t.get('contact:email'),
        oh=t.get('opening_hours'),op=t.get('operator'),beds=t.get('beds') or t.get('capacity:overnight') or t.get('capacity'),
        wr=t.get('winter_room'),wp=t.get('wikipedia'))
    if h['i'] in ph:
        p=ph[h['i']]; o['img']=f"img/{h['i']}.jpg"; o['ic']=(p['artist'] or 'Wikimedia Commons')+(' · '+p['lic'] if p['lic'] else ''); o['iu']=p['page']
    H.append({k:v for k,v in o.items() if v not in(None,'')})
R=[]
for i,x in enumerate(keep):
    g=[(y,x) for x,y in x['g']]; g=[[round(b_,5),round(a_,5)] for a_,b_ in LineString(g).simplify(0.00012).coords]
    pp=x['p']; n=len(pp); pp=[pp[round(k*(n-1)/59)] for k in range(60)] if n>60 else pp
    R.append(dict(id=i,a=x['a'],b=x['b'],km=x['km'],up=x['up'],dn=x['dn'],tab=x['tab'],tba=x['tba'],T=x['T'],unk=x['unk'],gl=x['gl'],vf=x['vf'],g=g,p=pp))
L=dict(places=[dict(n=p['n'],t=p['p'],la=round(p['la'],4),lo=round(p['lo'],4)) for p in d['places'] if p['p'] in('city','town') or True],
       peaks=sorted([dict(n=p['n'],e=int(num(p['e'])),la=round(p['la'],4),lo=round(p['lo'],4)) for p in d['peaks'] if num(p['e']) and num(p['e'])>2500],key=lambda p:-p['e']),
       bound=[[[round(y,4),round(x,4)] for x,y in Polygon(ring).simplify(0.002).exterior.coords] for ring in d['bound']])
os.makedirs('/tmp/w/site',exist_ok=True)
json.dump(H,open('/tmp/w/site/huts.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(R,open('/tmp/w/site/routes.json','w'),separators=(',',':'))
json.dump(L,open('/tmp/w/site/labels.json','w'),ensure_ascii=False,separators=(',',':'))
import collections
print(len(H),len(R),collections.Counter(h['r'] for h in H),sum('img' in h for h in H),sum('w' in h for h in H))
print({f:os.path.getsize('/tmp/w/site/'+f) for f in('huts.json','routes.json','labels.json')})
