import pickle, json, os, re, zlib
PSN=24
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
d=pickle.load(open('/tmp/w/data/ext_alps.pkl','rb')); r=pickle.load(open('/tmp/w/data/routes_alps.pkl','rb'))
keep=pickle.load(open('/tmp/w/data/keep_alps.pkl','rb'))
RB={k:unary_union([Polygon(x).buffer(0) for x in v]) for k,v in d['bounds'].items()}
RC={'Tirol':'AT','Salzburg':'AT','Kärnten':'AT','Steiermark':'AT','Wallis':'CH','Tessin':'CH','Graubünden':'CH'}
ph=json.load(open('/tmp/w/data/photos_alps.json' if os.path.exists('/tmp/w/data/photos_alps.json') else '/tmp/w/data/photos.json'))
def num(s):
    m=re.match(r'\s*(\d+(?:[.,]\d+)?)',s or ''); return float(m.group(1).replace(',','.')) if m else None
used=set()
for x in keep: used.add(x['a']); used.add(x['b'])
H=[]
for h in r['huts']:
    t=h['t']; pt=Point(h['lo'],h['la']); reg=next((k for k,v in RB.items() if v.contains(pt)),None)
    c=(t.get('addr:country') or '').upper()
    if reg: c=RC[reg]
    else:
        if c not in('AT','DE','IT','CH','FR','SI','LI'):
            la,lo=h['la'],h['lo']
            if lo<7.05: c='FR'
            elif lo>13.6 and la<46.65: c='SI'
            elif la>47.42 and 9.6<lo<13.1: c='DE'
            elif lo<10.5 and la>46.9 and lo>9.45: c='CH'
            elif lo<9.6 and la>46.9: c='CH'
            elif la<46.75 or (lo<10.5 and la<46.9) : c='IT'
            else: c='AT'
        reg={'AT':'Oostenrijk','DE':'Duitsland','IT':'Italië','CH':'Zwitserland','FR':'Frankrijk','SI':'Slovenië','LI':'Liechtenstein'}[c]+' (rand)'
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
        p=ph[h['i']]; o['img']=zlib.crc32(h['i'].encode())%PSN; o['ic']=(p['artist'] or 'Wikimedia Commons')+(' · '+p['lic'] if p['lic'] else ''); o['iu']=p['page']
    H.append({k:v for k,v in o.items() if v not in(None,'')})
R=[]
for i,x in enumerate(keep):
    g=[(y,x) for x,y in x['g']]; g=[[round(b_,5),round(a_,5)] for a_,b_ in LineString(g).simplify(0.00012).coords]
    pp=x['p']; n=len(pp); pp=[pp[round(k*(n-1)/59)] for k in range(60)] if n>60 else pp
    R.append(dict(id=i,a=x['a'],b=x['b'],km=x['km'],up=x['up'],dn=x['dn'],tab=x['tab'],tba=x['tba'],T=x['T'],unk=x['unk'],gl=x['gl'],vf=x['vf'],g=g,p=pp))
L0=dict(places=[dict(n=p['n'],t=p['p'],la=round(p['la'],4),lo=round(p['lo'],4)) for p in d['places'] if p['p'] in('city','town') or True],
       peaks=sorted([dict(n=p['n'],e=int(num(p['e'])),la=round(p['la'],4),lo=round(p['lo'],4)) for p in d['peaks'] if num(p['e']) and num(p['e'])>2500],key=lambda p:-p['e']),
       bound=[])
os.makedirs('/tmp/w/out3',exist_ok=True)
json.dump(H,open('/tmp/w/out3/huts.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(R,open('/tmp/w/out3/routes.json','w'),separators=(',',':'))

import collections
print(len(H),len(R),collections.Counter(h['r'] for h in H),sum('img' in h for h in H),sum('w' in h for h in H))
print({f:os.path.getsize('/tmp/w/out3/'+f) for f in('huts.json','routes.json')})
