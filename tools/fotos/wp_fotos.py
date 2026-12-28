# Zoek bij de Wikipedia-verwijzingen (wp) in huts.json/peaks.json het Wikidata-item met foto (P18).
# Uitvoer: /tmp/w/foto/wp.json {id: {q, c}} en wd_wp.json (zelfde vorm als wd.json)
import json,subprocess,time
R='/home/user/huttenkaart-alpen/';by={}
for f in('huts.json','peaks.json'):
    for x in json.load(open(R+f)):
        if ':' in x.get('wp',''):
            l,t=x['wp'].split(':',1)
            if l.isalpha() and len(l)<4: by.setdefault(l,{}).setdefault(t.replace('_',' ').split('#')[0].strip(),[]).append(x['i'])
out={};B=[]
for l,ts in by.items():
    ks=sorted(ts)
    for i in range(0,len(ks),250):
        v=' '.join(json.dumps(k,ensure_ascii=False)+'@'+l for k in ks[i:i+250])
        q='SELECT ?n ?h ?hLabel ?coord ?img ?ele WHERE { VALUES ?n { %s } ?a schema:name ?n ; schema:isPartOf <https://%s.wikipedia.org/> ; schema:about ?h . ?h wdt:P18 ?img ; wdt:P625 ?coord . OPTIONAL { ?h wdt:P2044 ?ele } SERVICE wikibase:label { bd:serviceParam wikibase:language "%s,de,it,fr,en". } }'%(v,l,l)
        for a in range(4):
            r=subprocess.run(['curl','-s','-m','90','https://query.wikidata.org/sparql','--data-urlencode','query@-','-H','Accept: application/sparql-results+json','-A','hut-map-builder/0.1 (personal project)'],input=q.encode(),capture_output=True).stdout
            try: b=json.loads(r)['results']['bindings'];break
            except Exception: b=[];print('opnieuw',r[:100],flush=True);time.sleep(10)
        for x in b:
            for o in ts.get(x['n']['value'],[]): out[o]=dict(q=x['h']['value'].rsplit('/',1)[1])
        B+=b;print(l,i,len(ks),len(b),flush=True)
json.dump(out,open('/tmp/w/foto/wp.json','w'));json.dump(B,open('/tmp/w/foto/wd_wp.json','w'));print('KLAAR',len(out))
