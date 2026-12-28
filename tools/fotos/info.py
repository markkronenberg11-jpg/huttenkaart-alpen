# Haal per gekozen foto maker, licentie, afmeting en miniatuur-URL op (Commons-API, 50 per verzoek).
# Uitvoer: /tmp/w/foto/info.json {titel: {...}}. Hervatbaar.
import sys,json,re,os,html
sys.path.insert(0,'/home/user/huttenkaart-alpen/tools/fotos')
from wm_api import get
F='/tmp/w/foto/info.json'
info=json.load(open(F)) if os.path.exists(F) else {}
w=[]
if os.path.exists('/tmp/w/foto/k1.json'): w+=[v['f'] for v in json.load(open('/tmp/w/foto/k1.json')).values()]
if os.path.exists('/tmp/w/foto/k2.json'):
    k2=json.load(open('/tmp/w/foto/k2.json'))
    for r in range(4): w+=[v[r][0] for v in k2.values() if len(v)>r and r<int(sys.argv[1] if len(sys.argv)>1 else 2)]
w=[x for x in dict.fromkeys(x.replace('_',' ') for x in w) if x not in info]
print('te doen',len(w),flush=True)
sch=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',s))).strip()
for i in range(0,len(w),50):
    b=w[i:i+50]
    q=get('commons.wikimedia.org',action='query',titles='|'.join('File:'+x for x in b),redirects='1',prop='imageinfo',iiprop='url|size|mime|extmetadata',iiurlwidth='500',iiextmetadatafilter='Artist|Attribution|LicenseShortName|LicenseUrl|ImageDescription',iiextmetadatalanguage='de')['query']
    m={'File:'+x:'File:'+x for x in b}
    for key in('normalized','redirects'):
        d={x['from']:x['to'] for x in q.get(key,[])}; m={k:d.get(v,v) for k,v in m.items()}
    P={p['title']:p for p in q['pages']}
    for k,v in m.items():
        p=P.get(v,{}); 
        if 'imageinfo' not in p: info[k[5:]]=None; continue
        ii=p['imageinfo'][0]; md=ii.get('extmetadata',{}); g=lambda n:sch(str(md.get(n,{}).get('value','')))
        info[k[5:]]=dict(t=v[5:],th=ii.get('thumburl','').split('?')[0],pg=ii['descriptionurl'],w=ii['width'],h=ii['height'],mime=ii['mime'],
            a=(g('Attribution') or g('Artist'))[:120],l=g('LicenseShortName'),lu=g('LicenseUrl'),d=g('ImageDescription')[:300])
    json.dump(info,open(F+'~','w'),ensure_ascii=False); os.replace(F+'~',F)
    print(i,len(info),flush=True)
print('KLAAR')
